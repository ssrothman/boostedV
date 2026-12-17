"""Generator-level records of the Vpol studies (make_records.py, slim_records.py, lheTruth.py) as the AN scripts read
them: loading with event weights, the join of per-jet rows with per-event tables on `event`, pooling of statistically
equivalent samples, the generator-level selection of tt l+jets with its hard-process truth, the estimator columns, and
the constants the scripts share.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Inputs: RECORDS/<sample>_<kind>.npz and <sample>_meta.json (env VPOL_RECORDS); a record missing in RECORDS is read
from the first of the xrootd directories EOS_DIRS (env VPOL_EOS, comma-separated; empty: none) that has it: directly
with fsspec-xrootd, only the columns asked for, or without that package copied with xrdcp and deleted after reading.
The large records are kept on EOS only.
Subsample mode (env VPOL_QUICK set and not '0', as in quick.py): every record with an `event` column keeps only the
events of quickKeep (about 1 in QUICK_STRIDE, by a hash of the event number), so that the record kinds of one sample
stay joinable, and its weights are scaled by QUICK_STRIDE so that yields stay those of the full sample (up to the
binomial fluctuation of the kept fraction); LHE records (no event number) are read whole.
Column selection (setColumns, memory): the loaders then read only the declared columns of the kinds in KIND_PREFIX.
"""
import fnmatch
import functools
import json
import os
import shutil
import subprocess

import numpy as np

import lheTruth

try:
    import fsspec
    import fsspec_xrootd  # noqa: F401  (registers root://)
except ImportError:
    fsspec = None
from bvana import kinematics, polar, spin
from vpolconst import (EL_PT, EOS_RECORD_DIRS, EVEN_EST, LUMI, MT, MU_PT, MW, NOMINAL_4M, PT_RANGE,  # noqa: F401
                       RECORDS_NFS, THETA_TEX, WINDOW)

RECORDS = os.environ.get('VPOL_RECORDS', RECORDS_NFS)
EOS_DIRS = [u for u in os.environ.get('VPOL_EOS', ','.join(EOS_RECORD_DIRS)).split(',') if u]
QUICK_STRIDE = 10


def quickStride():
    """Event stride of the subsample mode: QUICK_STRIDE when VPOL_QUICK is set (and not '0'), else 1."""
    return QUICK_STRIDE if os.environ.get('VPOL_QUICK', '0') not in ('', '0') else 1


def quickKeep(event, s):
    """Rows of the events kept in the subsample mode with stride s: about 1/s of the events, chosen by a hash of the
    event number (the splitmix64 finalizer) so that the subsample is independent of the event-number residues by which
    the scripts split samples (event % 2, event % N): a residue class event % s == 0 would empty those splits."""
    z = np.asarray(event).astype(np.uint64)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xbf58476d1ce4e5b9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94d049bb133111eb)
    return (z ^ (z >> np.uint64(31))) % np.uint64(s) == 0


def partOf(lheId, k):
    """A part 0..k-1 per LHE id (the splitmix64 finaliser of the id offset by a constant, so that the parts are
    independent of quickKeep's): disjoint pseudo-samples."""
    z = np.asarray(lheId).astype(np.uint64) + np.uint64(0x632BE59BD9B4E019)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return ((z ^ (z >> np.uint64(31))) % np.uint64(k)).astype(int)


_FETCHED = set()


_URL = {}


def remote(name):
    """URL of the record file `name` when it is read directly from EOS (not in RECORDS, fsspec-xrootd present, in one
    of EOS_DIRS), else None."""
    if fsspec is None or os.path.exists(os.path.join(RECORDS, name)):
        return None
    if name not in _URL:
        _URL[name] = None
        for u in EOS_DIRS:
            fs, path = fsspec.core.url_to_fs(u + '/' + name)
            if fs.exists(path):
                _URL[name] = u + '/' + name
                break
    return _URL[name]


def fetch(name):
    """Path of the record file `name` in RECORDS, copied from EOS first when missing there (lazy jobs without
    fsspec-xrootd)."""
    p = os.path.join(RECORDS, name)
    if not os.path.exists(p) and shutil.which('xrdcp'):
        part = '%s.part%d' % (p, os.getpid())      # an interrupted copy must not leave a file under the record's name
        for u in EOS_DIRS:
            if subprocess.run(['xrdcp', '-s', '-f', u + '/' + name, part], check=False).returncode == 0:
                os.replace(part, p)
                _FETCHED.add(p)
                break
        if os.path.exists(part):
            os.remove(part)
    return p


def release(p):
    """Deletes a .npz that fetch copied, after it has been read."""
    if p in _FETCHED and p.endswith('.npz') and os.path.exists(p):
        os.remove(p)
        _FETCHED.discard(p)


def exists(name):
    """Whether the record file `name` is in RECORDS or (lazily) on EOS."""
    return remote(name) is not None or os.path.exists(fetch(name))


def meta(sample):
    u = remote(sample + '_meta.json')
    with (fsspec.open(u, 'r') if u else open(fetch(sample + '_meta.json'))) as f:
        return json.load(f)


# record kind -> prefix of its columns in the joined table of loadAllJets; only these kinds are column-selected
KIND_PREFIX = {'jets': '', 'variants': '', 'wide': '', 'top3': 'top3_', 'tt': 'tt_'}
JOIN_KEYS = ('event', 'jetIdx')       # read from every kind under setColumns (joins, alignment, subsample mode)
_COLUMNS = None


def setColumns(patterns):
    """From now on readNpz (and so every loader) reads, of the record kinds in KIND_PREFIX, only JOIN_KEYS and the
    columns whose joined name (KIND_PREFIX + column) matches one of the fnmatch `patterns` or LOADER_COLUMNS; None: all
    columns (the default). A script declares every column it reads, including those that optional-feature checks
    (`in`, hasCols, the column intersection of pool) look for."""
    global _COLUMNS
    _COLUMNS = None if patterns is None else tuple(patterns) + LOADER_COLUMNS


def selectedColumns(name, files):
    """The columns of the record file `name` (columns `files`) that readNpz reads under setColumns."""
    kind = name[:-len('.npz')].rsplit('_', 1)[-1]
    if _COLUMNS is None or kind not in KIND_PREFIX:
        return list(files)
    return [k for k in files if k in JOIN_KEYS or
            any(fnmatch.fnmatchcase(KIND_PREFIX[kind] + k, p) for p in _COLUMNS)]


def readNpz(name, columns=None, skip=()):
    """dict of the arrays (`columns`, else those of selectedColumns, less those starting with a prefix in `skip`) of
    the record file `name`, subsampled in the subsample mode when it has an `event` column (then `columns` must
    include it for the record kinds to stay joinable)."""
    u = remote(name)
    p = None if u else fetch(name)
    with (fsspec.open(u, 'rb') if u else open(p, 'rb')) as fh, np.load(fh) as f:
        d = {k: f[k] for k in (selectedColumns(name, f.files) if columns is None else columns)
             if not k.startswith(tuple(skip))}
    if p:
        release(p)
    s = quickStride()
    if s > 1 and 'event' in d:
        k = quickKeep(d['event'], s)
        d = {key: x[k] for key, x in d.items()}
    return d


def npzColumns(name):
    """The column names of the record file `name`."""
    u = remote(name)
    p = None if u else fetch(name)
    with (fsspec.open(u, 'rb') if u else open(p, 'rb')) as fh, np.load(fh) as f:
        files = list(f.files)
    if p:
        release(p)
    return files


def weights(sample, n, eventWeight=None):
    """Per-row weight (events per LUMI) of `sample` for n rows (times the stride in the subsample mode): sigma L / N,
    or, for records whose meta has eventWeights (the shower production: 'weight' is the LHE event weight),
    sigma L eventWeight / weightSum."""
    m = meta(sample)
    if m.get('eventWeights'):
        if eventWeight is None:
            raise ValueError(sample + ': event-weighted records read without their weight column')
        w = m['sigma_pb'] * 1e3 * LUMI * np.asarray(eventWeight, dtype=np.float64) / m['weightSum']
    else:
        w = np.full(n, m['sigma_pb'] * 1e3 * LUMI / m['nEvents'])
    s = quickStride()
    return w * s if s > 1 else w


def psWeightRatios(ps, names, which=None):
    """{name: (n,)} of the shower weights `which` (default all) of the PSWeight array ps (n, len(names)), relative to
    the column 'Baseline' when the meta's psWeightNames have it (the nominal shower), else as stored."""
    base = ps[:, names.index('Baseline')] if 'Baseline' in names else 1.0
    return {nm: ps[:, names.index(nm)] / base for nm in (names if which is None else which)}


def load(sample, kind, weighted=True, columns=None):
    """Arrays (all, or `columns`) of <sample>_<kind>.npz, plus 'w' = sigma L / N per row when weighted."""
    d = readNpz('%s_%s.npz' % (sample, kind), columns)
    if weighted:
        d['w'] = weights(sample, len(d['event']), d.get('weight'))
    return d


def loadSample(sample, kind='jets'):
    """load(sample, kind), or None when the record does not exist."""
    return load(sample, kind) if exists('%s_%s.npz' % (sample, kind)) else None


def loadTT(sample):
    """Event-level tt truth (vpolio.ttRecords) with 'w', or None."""
    return loadSample(sample, 'tt')


def loadLHE(sample, reweighting=False):
    """Hard-process record of lheTruth (one row per LHE event; no weights added); the per-event reweighting columns
    rw_* (EFT and systematics, 297 per event in the production) only with `reweighting`."""
    return readNpz(sample + '_lhe.npz', skip=() if reweighting else ('rw_',))


def joinOnEvent(rows, table, prefix, skip=('event', 'w')):
    """rows (dict of arrays with 'event') restricted to the events present in table (dict of arrays, one row per event,
    ascending 'event'), with the columns of table other than skip added under prefix."""
    ev = table['event']
    if np.any(np.diff(ev) <= 0):
        raise ValueError('table not in ascending event order')
    pos = np.searchsorted(ev, rows['event'])
    ok = (pos < len(ev)) & (ev[np.minimum(pos, len(ev) - 1)] == rows['event'])
    out = {k: x[ok] for k, x in rows.items()}
    for k, x in table.items():
        if k not in skip:
            out[prefix + k] = x[pos[ok]]
    return out


def mergeAligned(d, sample):
    """Adds the row-aligned records of the jets to d: the estimator variants, and where they exist (generator records
    v2) the wide-region/two-subjet variants (_wide) and the three-subjet records (_top3, keys prefixed top3_)."""
    for kind in ('variants', 'wide', 'top3'):
        prefix = KIND_PREFIX[kind]
        v = load(sample, kind, weighted=False) if exists('%s_%s.npz' % (sample, kind)) else None
        if v is None:
            if kind == 'variants':
                raise FileNotFoundError('%s: no variants records' % sample)
            continue
        if not (np.array_equal(v['event'], d['event']) and np.array_equal(v['jetIdx'], d['jetIdx'])):
            raise ValueError('%s: %s rows not aligned with the jets' % (sample, kind))
        d.update({prefix + k: x for k, x in v.items() if k not in ('event', 'jetIdx', 'w')})


def loadAllJets(sample, variants=True):
    """All recorded jets (the two leading AK8 jets with pT > vpolio.PT_MIN) joined with the event-level truth (prefix
    tt_) and, optionally, the estimator variants; events without tt truth are dropped."""
    d = loadSample(sample)
    if variants:
        mergeAligned(d, sample)
    return joinOnEvent(d, loadTT(sample), KIND_PREFIX['tt'])


def pool(parts):
    """One record from the records `parts` of statistically equivalent samples: the columns all parts have,
    concatenated, with each part's weights 'w' divided by the number of parts. Each column is removed from the parts
    as it is concatenated, so that the pooled record does not exist twice."""
    n = len(parts)
    keys = set.intersection(*(set(p) for p in parts))
    return {k: np.concatenate([p.pop(k) / n if k == 'w' else p.pop(k) for p in parts]) for k in keys}


def chargeMask(d, charge):
    """Rows whose hadronic W has the sign `charge` of V_id (+1, -1; None: all rows)."""
    return np.ones(len(d['V_id']), bool) if charge is None else np.sign(d['V_id']) == charge


def p4(d, prefix):
    """(E, px, py, pz) of the object `prefix` from its pt, eta, phi, mass columns (either capitalisation)."""
    return spin.p4(d[prefix + 'pt'], d[prefix + 'eta'], d[prefix + 'phi'], d[prefix + 'mass']) if prefix + 'pt' in d \
        else spin.p4(d[prefix + 'Pt'], d[prefix + 'Eta'], d[prefix + 'Phi'], d[prefix + 'Mass'])


def leptonicSide(d, prefix='tt_'):
    """Lepton, neutrino and b four-vectors (4, n) of the leptonic top, and whether the fermion (d1) is the neutrino."""
    nuIsF = np.isin(np.abs(d[prefix + 'Wl_d1Id']), (12, 14, 16))
    f, fb = p4(d, prefix + 'Wl_d1'), p4(d, prefix + 'Wl_d2')
    nu, lep = np.where(nuIsF, f, fb), np.where(nuIsF, fb, f)
    return lep, nu, p4(d, prefix + 'tl_d1'), nuIsF


# joined columns that the loaders read themselves (genSelection with leptonicSide, loadHP with lheTruth.join,
# withVariantsOne): always read under setColumns
LOADER_COLUMNS = ('jet_pt', 'jet_eta', 'jet_phi', 'jet_sdMass', 'dRb', 'tt_Wl_d1*', 'tt_Wl_d2*', 'tt_tl_d1*',
                  'tt_th_d1*', 'thetaStar', 'phiStar', 'cosTheta', 'tt_Wh_mass', 'tt_Wl_mass', 'tt_lheId', 'V_pt',
                  'V_eta', 'V_phi', 'weight', 'tt_weight')


def truthLepton(d, prefix='tt_'):
    """(passes, eta, phi) of the truth charged lepton of the rows of d (tt columns with `prefix`): muon pT > MU_PT,
    |eta| < 2.4; electron pT > EL_PT, |eta| < 2.5 outside 1.4442-1.566."""
    lpt, leta, lphi, _ = kinematics.ptEtaPhiM(leptonicSide(d, prefix)[0])
    lid = np.where(np.isin(np.abs(d[prefix + 'Wl_d1Id']), (11, 13)), np.abs(d[prefix + 'Wl_d1Id']),
                   np.abs(d[prefix + 'Wl_d2Id']))
    aeta = np.abs(leta)
    ok = np.where(lid == 13, (lpt > MU_PT) & (aeta < 2.4),
                  (lpt > EL_PT) & (aeta < 2.5) & ((aeta < 1.4442) | (aeta > 1.566)))
    return ok, leta, lphi


def genSelection(d, choice='leading', window=True):
    """Generator-level selection mirroring the detector-level one (rows of loadAllJets): one charged lepton (muon
    pT > MU_PT, |eta| < 2.4; electron pT > EL_PT, |eta| < 2.5 outside 1.4442-1.566); the candidate AK8 jet with
    pT > 200 GeV, |eta| < 2.4, Delta R > 0.8 from the lepton: the leading such jet ('leading') or the leading one with
    no top-decay b quark within Delta R 0.8 ('bveto'); a top-decay b quark with pT > 30 GeV, |eta| < 2.5 outside the jet
    (the b tag, efficiency not modelled), and none inside; optionally the soft-drop mass WINDOW. Returns the row mask
    (at most one row per event)."""
    lepOk, leta, lphi = truthLepton(d)
    jetOk = (d['jet_pt'] > 200) & (np.abs(d['jet_eta']) < 2.4) & \
        (kinematics.deltaR(d['jet_eta'], d['jet_phi'], leta, lphi) > 0.8)
    if choice == 'bveto':
        jetOk &= d['dRb'] > 0.8
    # the first qualifying jet of each event (rows are ordered by event, then jetIdx)
    cand = np.zeros(len(jetOk), bool)
    idx = np.flatnonzero(lepOk & jetOk)
    first = np.unique(d['event'][idx], return_index=True)[1]
    cand[idx[first]] = True
    bOut = np.zeros(len(cand), bool)
    for top in ('th', 'tl'):
        bpt, beta, bphi = d['tt_%s_d1Pt' % top], d['tt_%s_d1Eta' % top], d['tt_%s_d1Phi' % top]
        bOut |= (bpt > 30) & (np.abs(beta) < 2.5) & (kinematics.deltaR(beta, bphi, d['jet_eta'], d['jet_phi']) > 0.8)
    sel = cand & bOut & (d['dRb'] > 0.8)
    if window:
        sel &= (d['jet_sdMass'] > WINDOW[0]) & (d['jet_sdMass'] < WINDOW[1])
    return sel


def loadHP(sample, variants=True, selection=('leading', True)):
    """Candidate jets (genSelection with `selection` = (choice, window); None: all jets) joined with the hard-process
    truth: thetaStar, phiStar, cosTheta of the hadronic W and hp_Wl_theta, hp_Wl_phi of the leptonic W are the
    laboratory helicity angles of the LHE W and fermion (lheTruth; the shower-level values are kept with suffix
    _shower); hp_Wh_pt, hp_Wh_eta the LHE W kinematics; me_T, me_L the ME weights when <sample>_me.npz exists. Every
    shower event is paired with its LHE event (lheTruth.join), or ValueError."""
    d = loadAllJets(sample, variants)
    if selection is not None:
        k = genSelection(d, *selection)
        d = {key: x[k] for key, x in d.items()}
    lhe = loadLHE(sample)
    if exists(sample + '_me.npz'):
        m = readNpz(sample + '_me.npz')
        mass = lambda P: np.sqrt(np.maximum(P[0] ** 2 - (P[1:] ** 2).sum(axis=0), 0))
        if len(m['all']) != len(lhe['weight']) or \
                not np.allclose(m['Wh_mass'], mass(lheTruth.p4(lhe, 'Wh')), atol=1e-6):
            raise ValueError(sample + ': ME weights not aligned with the LHE truth')
        lhe['me_T'], lhe['me_L'] = m['T'] / m['all'], m['L'] / m['all']
    tt = loadTT(sample)
    iL, iT = lheTruth.join(lhe, tt)
    rowOf = np.full(len(tt['event']), -1)
    rowOf[iT] = iL
    pos = np.searchsorted(tt['event'], d['event'])
    li = rowOf[pos]
    d = {key: x[li >= 0] for key, x in d.items()}
    li = li[li >= 0]
    for key in ('thetaStar', 'phiStar', 'cosTheta'):
        d[key + '_shower'] = d[key]
    th, ph = spin.helicityAnglesP4(lheTruth.p4(lhe, 'Wh')[:, li], lheTruth.p4(lhe, 'Wh_f')[:, li])
    d['thetaStar'], d['phiStar'], d['cosTheta'] = th, ph, np.cos(th)
    th, ph = spin.helicityAnglesP4(lheTruth.p4(lhe, 'Wl')[:, li], lheTruth.p4(lhe, 'Wl_f')[:, li])
    d['hp_Wl_theta'], d['hp_Wl_phi'] = th, ph
    d['hp_Wh_pt'], d['hp_Wh_eta'], d['hp_Wh_phi'], _ = kinematics.ptEtaPhiM(lheTruth.p4(lhe, 'Wh')[:, li])
    for key in ('me_T', 'me_L'):
        if key in lhe:
            d[key] = lhe[key][li]
    d['lheRow'] = li
    return d


def productionRhoHP(sample, sgn, ptRange=PT_RANGE, etaRange=(0.0, 2.4), weights=None):
    """Spin params (9,) of the production density matrix of the hadronic W of charge sgn from the hard-process truth
    of all events of the sample (lab helicity frame), in a pT and |eta| range; weights: per-LHE-event weights (e.g. the
    ME weights of a polarized hypothesis)."""
    lhe = loadLHE(sample)
    W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
    pt, eta, _, _ = kinematics.ptEtaPhiM(W)
    aeta = np.abs(eta)
    k = (np.sign(lhe['Wh_id']) == sgn) & (pt >= ptRange[0]) & (pt < ptRange[1]) & (aeta >= etaRange[0]) & \
        (aeta < etaRange[1])
    th, ph = spin.helicityAnglesP4(W[:, k], f[:, k])
    w = lhe['weight'][k] if weights is None else weights[k]
    return spin.extract(th, ph, 1.0, w)[0]


def lheMap(smp, nominal):
    """Row of the nominal sample's LHE record for each row of `smp`'s (the same LHE events; the order differs when a
    sample was merged with other groups or without some chunks): matched on hard-process momenta."""
    a, b = loadLHE(nominal), loadLHE(smp)
    if len(a['lheIndex']) == len(b['lheIndex']) and np.array_equal(a['lheIndex'], b['lheIndex']):
        return None
    momenta = ('th_px', 'Wh_px', 'tl_py', 'Wl_pz')
    key = lambda d: [tuple(r) for r in np.round(np.stack([d[c] for c in momenta], axis=1), 3)]
    pos = {k: i for i, k in enumerate(key(a))}
    out = np.array([pos.get(k, -1) for k in key(b)])
    if np.any(out < 0):
        raise RuntimeError('%d LHE events of %s not in %s' % (np.sum(out < 0), smp, nominal))
    return out


# ---- estimator columns and the generator-level candidates of the 4M-event set (the estimator studies)

def sampleSet(tag, nominal=None):
    """The samples of a variation of the nominal set (default NOMINAL_4M; tag '' = the nominal)."""
    return [n + ('_' + tag if tag else '') for n in (NOMINAL_4M if nominal is None else nominal)]


def hasCols(d, prefix, names):
    return all('%s__%s' % (prefix, e) in d for e in names)


def cols(d, prefix, names, k):
    """Estimator array (len(names), n) of the variant `prefix` (columns <prefix>__<name>) at rows k."""
    return np.array([d['%s__%s' % (prefix, e)][k] for e in names], dtype=float)


def withVariantsOne(sample, hp=False):
    """Candidate jets of the generator-level selection (genSelection: leading jet, mass window) with the estimator
    variants; hp: joined with the hard-process truth (loadHP), else with the shower-level angles (enough for samples
    that only provide observables, e.g. variations showered from the nominal LHE events). None without variants."""
    if not exists(sample + '_variants.npz'):
        return None
    if hp:
        d = loadHP(sample)
        d['V_pt_shower'], d['V_eta_shower'], d['V_phi_shower'] = d['V_pt'], d['V_eta'], d['V_phi']
        d['V_pt'], d['V_eta'] = d['hp_Wh_pt'], d['hp_Wh_eta']
        return d
    d = loadAllJets(sample)
    k = genSelection(d)
    return {key: x[k] for key, x in d.items()}


def withVariants(tag, hp=False, keep=None):
    """withVariantsOne pooled over the sample set of a variation (tag '' = nominal), with each sample's yield divided by
    the number of samples and lheRow offset per sample (unique, and the same for the nominal and its variations); keep:
    the variant prefixes whose columns are kept (None: all). None if a sample has no variants."""
    names = sampleSet(tag)
    parts = []
    for i, n in enumerate(names):
        d = withVariantsOne(n, hp)
        if d is None:
            return None
        if keep is not None:
            d = {k: v for k, v in d.items() if '__' not in k or k.split('__')[0] in keep}
        if 'lheRow' in d:
            m = lheMap(n, sampleSet('')[i]) if tag else None
            d['lheRow'] = (d['lheRow'] if m is None else m[d['lheRow']]) + i * 10 ** 7
        parts.append(d)
    return pool(parts)


def selection(d, prefix, names, charge=None, ptRange=PT_RANGE):
    """Contained-or-not W jets of one charge (None: both) in ptRange, |eta| < 2.4, with finite estimators (the
    candidates are already selected; non-W candidates are excluded)."""
    k = d['matched'] & (d['dRb'] > 0.8) & chargeMask(d, charge) & (d['V_pt'] >= ptRange[0]) & \
        (d['V_pt'] < ptRange[1]) & (np.abs(d['V_eta']) < 2.4)
    return k & np.all(np.isfinite(cols(d, prefix, names, slice(None))), axis=0)


def projectedSigma(d, k, g, rA, rB, free, nboot=20, rng=None):
    """Projected sigma of the parameters `free` at the expected yield for the estimators g (K, n) of the rows k of d
    (debiased information; response at rA and covariance from all selected jets, precision at the truth rB)."""
    th, ph, pm, w = d['thetaStar'][k], d['phiStar'][k], d['pMinus'][k] if 'pMinus' in d else np.ones(k.sum()), d['w'][k]
    resp = polar.responseMatrix(g, th, ph, pm, rA, w)
    reps = polar.responseReplicas(g, th, ph, pm, rA, w, nboot=nboot, rng=rng)
    return polar.precisionFromInformation(polar.debiasedInformation(resp, reps, polar.paramsToTheta(rB),
                                                                    polar.dataCov(g, w), free))


def halves(charge=None, ptRange=PT_RANGE, nominal=None):
    """Production rho of the hadronic W (hard process, all events in ptRange; charge None: both pooled) averaged over
    the nominal set (default NOMINAL_4M), twice (the response reference and the truth, which are the same
    production)."""
    nominal = NOMINAL_4M if nominal is None else nominal
    if charge is None:
        rs = [np.mean([productionRhoHP(n, c, ptRange) for n in nominal], axis=0) for c in (1, -1)]
        r = 0.5 * (rs[0] + rs[1])
    else:
        r = np.mean([productionRhoHP(n, charge, ptRange) for n in nominal], axis=0)
    return r, r


def fitShift(d, k, g, w, wResp, r, dv=None, kv=None, gv=None, free=polar.EVEN):
    """Parameters `free` (default the even ones; the others fixed at r) fitted with the response of rows k of d (weights wResp, hard-process
    angles) to the mean of g with weights w, or of the pseudo-data gv of rows kv of dv when given."""
    resp = polar.responseMatrix(g, d['thetaStar'][k], d['phiStar'][k], np.ones(k.sum()), r, wResp)
    gbar, cov = polar.meanAndCov(g, w) if dv is None else polar.meanAndCov(gv, dv['w'][kv])
    return polar.fitFixed(gbar, cov, resp, free, polar.paramsToTheta(r))[0]


def pairedPull(x, ix, y, iy, wx=None):
    """(mean, naive error, pull, pairs, correlation of x and y) of y - x over the ids present once in both (ix, iy: the
    ids of the rows), weighted by the event weights wx of the x rows (the LHE weight, the same in both; default 1):
    mean sum(w d) / sum(w), error sqrt(sum(w^2 (d - mean)^2)) / sum(w); the correlation is that of two showers of the
    same hard event (unweighted)."""
    ux, cx = np.unique(ix, return_counts=True)
    uy, cy = np.unique(iy, return_counts=True)
    both = np.intersect1d(ux[cx == 1], uy[cy == 1])
    mx, my = np.isin(ix, both), np.isin(iy, both)
    ox = np.argsort(ix[mx])
    xs, ys = x[mx][ox], y[my][np.argsort(iy[my])]
    w = np.ones(len(xs)) if wx is None else np.asarray(wx, float)[mx][ox]
    diff = ys - xs
    m = (w * diff).sum() / w.sum()
    e = np.sqrt((w ** 2 * (diff - m) ** 2).sum()) / w.sum()
    return float(m), float(e), float(m / e), len(diff), float(np.corrcoef(xs, ys)[0, 1])


def truthEven(x, w):
    """The even parameters (polar.EVEN) of the density matrix of the true decay angles x = (theta, phi) (2, n) with
    weights w (spin.extract with pMinus 1: the even parameters do not depend on it). A `fit` for shiftWithError."""
    return polar.paramsToTheta(spin.extract(x[0], x[1], 1.0, w)[0])[:len(polar.EVEN)]


@functools.lru_cache(maxsize=1)
def _momentInverse():
    return np.linalg.inv(spin.momentMatrix(1.0))


def truthEvenOfMoments(g, w):
    """truthEven from g = spin.testFunctions of the angles (9, n): linear in the weighted means of g, so a bootstrap
    replica costs one matrix-vector product instead of the trigonometry of every row."""
    return polar.paramsToTheta(_momentInverse() @ (g @ w / w.sum()))[:len(polar.EVEN)]


PAIR_TOL = 1e-6      # rad: rows paired as one LHE event must agree in their hard-process angles to this


def checkPairing(ids, theta, phi, tol=PAIR_TOL):
    """Raises ValueError unless all rows with the same LHE id have the same hard-process decay angles (theta, phi
    within tol), i.e. unless the ids name the LHE events."""
    _, first, inv = np.unique(ids, return_index=True, return_inverse=True)
    dphi = np.angle(np.exp(1j * (phi - phi[first][inv])))
    bad = (np.abs(theta - theta[first][inv]) > tol) | (np.abs(dphi) > tol)
    if bad.any():
        raise ValueError('%d of %d rows share an LHE id with a row of other hard-process angles' % (bad.sum(),
                                                                                                    len(bad)))


def shiftWithError(d, k, g, r, dv, kv, gv, free=polar.EVEN, nboot=50, rng=None, ids=None, nIds=None, fit=None,
                   resampleResponse=False):
    """Shift of the parameters `free` fitted to the estimator means of a variation (rows kv of dv, estimators gv
    (K, kv.sum())) with respect to the nominal (rows k of d, estimators g (K, k.sum())), both with the response of
    the nominal rows (as fitShift), and its statistical uncertainty: (shift, sigma, replicas (nboot, len(free))).
    sigma is the spread over Poisson bootstrap replicas in which an LHE event has the same count in both samples, so
    that what the two share cancels as in the shift. The response is common to both fits; it is the same in every
    replica unless resampleResponse.
    ids: (ids of all rows of d, of all rows of dv) naming the LHE event, the same id for the same event in both
    (default the columns 'lheRow', which pair only when both samples have the same LHE record in the same order; else
    map them with lheMap); checkPairing on thetaStar, phiStar refuses ids that do not name the same events.
    nIds: with integer ids in [0, nIds), the count of an event is drawn for its id value, so that calls with the same
    rng seed and nIds share the counts of every event (across variations too); default: one count per distinct id
    of the two samples.
    fit: callable(x, w) -> values, used in place of the response fit for any statistic of per-row arrays x (columns
    = rows) with weights w (e.g. the density matrix of true angles), with the same counts per LHE event.
    resampleResponse: each replica also rebuilds the response from the nominal rows with that replica's counts (the
    response noise, which a shift that is not small, e.g. an injected truth, carries at first order)."""
    rng = np.random.default_rng(0) if rng is None else rng
    idn, idv = (d['lheRow'], dv['lheRow']) if ids is None else ids
    checkPairing(np.concatenate([idn, idv]), np.concatenate([d['thetaStar'], dv['thetaStar']]),
                 np.concatenate([d['phiStar'], dv['phiStar']]))
    basis = None
    if fit is None:
        t0 = polar.paramsToTheta(r)
        basis = polar._densityBasis(d['thetaStar'][k], d['phiStar'][k], np.ones(k.sum()), r)
        resp = polar._responseOfBasis(g, basis, d['w'][k])

        def fit(x, w, resp=resp):
            return polar.fitFixed(*polar.meanAndCov(x, w), resp, free, t0)[0]
    elif resampleResponse:
        raise ValueError('resampleResponse applies to the response fit only')

    wn, wv = d['w'][k], dv['w'][kv]
    central = fit(gv, wv) - fit(g, wn)
    # counts per event of the whole records, not of the selected rows: the same rng gives every estimator set the
    # same replicas, so that the replicas of two sets can be subtracted
    if nIds is None:
        u, inv = np.unique(np.concatenate([idn, idv]), return_inverse=True)
        n, en, ev = len(u), inv[:len(idn)][k], inv[len(idn):][kv]
    else:
        n, en, ev = nIds, np.asarray(idn)[k], np.asarray(idv)[kv]
    reps = []
    for _ in range(nboot):
        c = rng.poisson(1.0, n)
        if resampleResponse:
            rc = polar._responseOfBasis(g, basis, wn * c[en])
            reps.append(fit(gv, wv * c[ev], rc) - fit(g, wn * c[en], rc))
        else:
            reps.append(fit(gv, wv * c[ev]) - fit(g, wn * c[en]))
    return central, np.std(reps, axis=0, ddof=1), np.array(reps)
