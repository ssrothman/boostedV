"""The Standard Model states at the hard process (section "The Standard Model states at the hard process"; WP2 and WP2b of
planning/Vpol_tt_semi_plan.md): the W helicity fractions at LO, the single-W spin parameters of each generation route
against LO, the event-dependent entanglement witness of the W pair, its null controls, the smallest partial-transpose
eigenvalue of the bin-averaged W pair state and the chi2 of the 80 parameters against the LO prediction.
(a) LO: F0 = mt^2/(mt^2 + 2 mW^2) and the exact fractions with a massive b (ttspin.wHelicityFractions) at
    vpolconst.MT/MW and the b masses of MB (in the report step).
(b) Single W, hard process, all events: the eight parameters (polar.THETA) of the W+ and the W- in the top frame (z
    along the W in its top's rest frame) and in the laboratory helicity frame, the Legendre moments l = 3..8 of cos
    theta (top frame), against LO with each event's top, W and b masses (singleW.loTheta; also with a massless b); in
    the top frame per W charge (W+, W-, by role for the samples with a hadronic-W pT requirement); sums by
    singleW.frameSums per group. Derived (singleW.derived): rho_00, the wrong-helicity population, 2<cos theta>, per W
    and for both; the CP-odd Delta(W+) + Delta(W-) and rho_00(W+) - rho_00(W-). Errors: per event (weighted, the
    default) and from the scatter of the per-group means (groups: files, the 'sample' column of the merged MadSpin
    record, the 'seed' of the vibegraph record). The terms of the 'selected' statistic of singleW.ruleChi2 (role
    frame, diagonal pulls). Events: rows read; N_eff = (sum w)^2 / sum w^2 beside them. Samples SINGLE; the tier-1
    boosted vibegraph LHE from its existing singleW.py sums file (VGB_SUMS; hadronic-W pT requirement, so only rho_00
    and Delta of each W, the Legendre moments and the CP-odd combinations are nulls against unpolarised-top LO).
(c) From the wwState.py outputs WWSTATE (per frame of ttspin.FRAMES and bin of wwState.BINS: the mean measured Theta
    and its covariance, the mean predicted state; per initial state, mode and bin the witness sums; per control, mode
    and bin the control sums): the witness (E[lambda], unweighted mean, weighted mean and its prediction, distance
    from zero), the null controls (a)-(d) with their exact expectations and the shift of the planted 5% defect, the
    smallest partial-transpose eigenvalue lambda of the mean measured and predicted states (the minimum eigenvalue
    under noise is biased low wherever the gap to the next one is small, not only on the boundary lambda = 0: NTOY
    toys per cell (NTOY_TABLE in the cells of the decay-chain table), the predicted Theta plus Gaussian noise of the
    stored 'cov', give the bias and the spread; the report quotes measured minus bias, with the spread as its error, and as its significance against the prediction
    the one-sided toy p-value as a normal quantile; the first-order error from 'cov' is kept in the result), and the
    chi2 of the 80 measured parameters against the prediction (all 80; the 16 single-W ones; rho_00 and Delta of both
    W; the 64 two-W ones), and the single-W parameters per bin against the LO of the prediction (massless b).
    Validation of the toy model: the significances of every cell of MadSpin and vibegraph, which follow LO, must have
    mean 0 and rms 1; with the toy errors scaled by WIDE (ptToyWide) they must not (macros st<T>PTCorrPull*,
    st<T>PTWide*). The planted check (plantedCheck, decay chain, every table cell) shows only that the bias taken at
    the prediction also corrects a truth whose eigenvalue is shifted by +-3 first-order errors (the prediction mixed
    with, or away from, the maximally mixed state): its pseudo-data come from the same toy model, so it cannot detect
    a wrong noise model; macros stPTPlant*.

Two steps:
    python3 make_states.py --compute    analysis: records and wwState outputs (locally, about 25 CPU minutes; quick.py)
    python3 make_states.py              report: tables and macros from the result (seconds)
Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:
<this directory>; fsspec-xrootd for the records on EOS); the report reads no records.
Inputs: analysis: records.readNpz of the _lhe.npz records of SINGLE (VPOL_RECORDS, else EOS: records.EOS_DIRS), the
files WWSTATE in VPOL_RECORDS, and VGB_SUMS (env VPOL_VGB_SUMS, else the durable copy in vpolinputs/); in the
subsample mode (VPOL_QUICK) every QUICK_STRIDE-th row of the LHE records; report: result_states.json
(anResults.readResult: env VPOL_RESULTS, else anResults.RESULTS).
Outputs: analysis: result_states.json (anResults.writeResult; contents in compute()); report: numbers_states.tex,
states_table_singlew.tex, states_table_lab.tex, states_table_witness.tex, states_table_witness_samples.tex,
states_table_nulls.tex, states_table_pt.tex.
"""
import argparse
import hashlib
import os
import statistics
import time
import zlib

import numpy as np

import anNumbers
import anResults
from bvana import joint, ttspin
from vpolconst import MT, MW
# record modules load when the analysis step first uses them (reportguard.py)
rec = anResults.lazyImport('records')
sw = anResults.lazyImport('singleW')
ww = anResults.lazyImport('wwState')

MB = {'Pole': 4.7, 'MSbar': 4.18}
# single-W samples: tag -> (label, record files, group column or None for one group per file)
SINGLE = {
    'MG': ('MadGraph decay chain', ['TTsemi_incl%d_lhe.npz' % i for i in range(10)], None),
    'Notrunc': ('MadGraph, untruncated', ['TTsemi_incl_notrunc%d_lhe.npz' % i for i in range(5)], None),
    'MS': ('MadSpin', ['TTsemi_incl_ms0to39_lhe.npz'], 'sample'),
    'VG': ('vibegraph', ['TTsemi_vg_lhe.npz'], 'seed'),
    'Tmpl': ('MadGraph, $\\pt(W_\\mathrm{had})$ requirement', ['TTsemi_tmpl%d_lhe.npz' % i for i in range(6)], None),
}
# singleW.py sums of the tier-1 boosted vibegraph LHE: the durable copy (vpolinputs/MANIFEST.md) unless overridden
VGB_SUMS = os.environ.get('VPOL_VGB_SUMS',
                          '/uscms_data/d3/srothman/vpolgen/vpolinputs/prod_lhe/physics/vgBoosted_singleW.npz')
# wwState outputs: tag -> file in VPOL_RECORDS
WWSTATE = {'MG': 'wwState_incl_v8.npz', 'Notrunc': 'wwState_notrunc_v8.npz', 'MS': 'wwState_ms40_v8.npz',
           'VG': 'wwState_vg.npz'}
MAIN_BINS = ['all', 'mtt<400', '400<mtt<500', '500<mtt<800', 'mtt>800', 'mtt>800,|cosT|<0.4']
MODES = ('full', 'leptonic', 'none')
LHE_COLUMNS = ['%s_%s' % (p, c) for p in ('Wh', 'Wl', 'th', 'tl', 'Wh_f', 'Wl_f') for c in ('E', 'px', 'py', 'pz')] + \
    ['Wh_id', 'weight']
COLUMNS = LHE_COLUMNS + ['in1_id', 'in2_id', 'sample', 'seed']
OFFDIAG = [1, 2, 3, 4, 6, 7]       # polar.THETA indices of the parameters that vanish in the top frame
NTOY = 1000            # toys per frame x bin cell of the smallest partial-transpose eigenvalue
NTOY_TABLE = 10000     # toys per cell of the decay-chain table, whose p-values are quoted cell by cell
WIDE = 1.5             # noise-model check: toys with the errors scaled by this factor must fail the corrected pulls
TOY_SEED = 20261216
PLANT = 3.0            # planted shift of the smallest eigenvalue, in first-order errors (plantedCheck)


# ---------------------------------------------------------------- analysis step

def sha256(path):
    h = hashlib.sha256()
    if path.startswith('root://'):
        import fsspec
        import fsspec_xrootd  # noqa: F401
        opener = fsspec.open(path, 'rb')
    else:
        opener = open(path, 'rb')
    with opener as f:
        for block in iter(lambda: f.read(1 << 26), b''):
            h.update(block)
    return h.hexdigest()


def inputMeta(name):
    """{path, size, sha256} of a record file (local path or the EOS URL it is read from)."""
    url = rec.remote(name)
    if url:
        import fsspec
        import fsspec_xrootd  # noqa: F401
        fs, p = fsspec.core.url_to_fs(url)
        return dict(path=url, size=int(fs.size(p)), sha256=sha256(url))
    p = os.path.realpath(os.path.join(rec.RECORDS, name))
    return dict(path=p, size=os.path.getsize(p), sha256=sha256(p))


class Sums(dict):
    """dict of singleW sums keys '<group>|<frame>|<key>' with the .files of an NpzFile (singleW.pooled reads it)."""
    @property
    def files(self):
        return list(self)


def sampleSums(files, group, stride):
    """(singleW.frameSums of every group of the records `files`, the number of rows read)."""
    sums, rows = Sums(), 0
    for name in files:
        d = rec.readNpz(name, columns=[c for c in COLUMNS if c in rec.npzColumns(name)])
        if stride > 1:
            d = {k: x[::stride] for k, x in d.items()}
        for k in ('in1_id', 'in2_id'):            # not used here; absent in the records with the W pT requirement
            d.setdefault(k, np.zeros(len(d['weight']), int))
        labels = d[group] if group else np.zeros(len(d['weight']), int)
        for g in np.unique(labels):
            k = labels == g
            tag = '%s_%s' % (name.replace('_lhe.npz', ''), g) if group else name.replace('_lhe.npz', '')
            sums.update(sw.frameSums({c: x[k] for c, x in d.items()}, tag))
        rows += len(d['weight'])
        print('summed %s: %d rows, %.0f CPU s so far' % (name, len(d['weight']), time.process_time()), flush=True)
    return sums, rows


def chi2(x, C):
    c, dof, p = sw.chi2(x, C)
    return dict(chi2=c, dof=dof, p=p)


def singleResult(sums, rows):
    """Pooled single-W numbers of a sums file with `rows` events: per frame the means, LO, errors and the derived
    quantities; in the top frame also both covariances, in the role frame the indices of the 'selected' statistic."""
    groups = sorted({k.split('|')[0] for k in sums.files if k.count('|') == 2})
    names, L, const = sw.derived()
    const = np.asarray(const, float)
    out = dict(groups=len(groups), rows=int(rows))
    for frame in ('top', 'lab', 'role'):
        if not all('%s|%s|n' % (g, frame) in sums.files for g in groups):
            continue
        N, v, lo, lo0, cov, per, n = sw.pooled(sums, groups, frame)
        sc = sw.scatterCov(per, n) if len(groups) > 2 else cov
        n2 = sum(float(sums['%s|%s|n2' % (g, frame)]) for g in groups)
        r = dict(sumw=N, nEff=N * N / n2, v=v, lo=lo, lo0=lo0, err=np.sqrt(np.diag(cov)),
                 errScatter=np.sqrt(np.diag(sc)))
        if frame != 'role':
            d = dict(names=names, value=const + L @ v[:16], lo=const + L @ lo[:16], lo0=const + L @ lo0[:16],
                     err=np.sqrt(np.einsum('ij,jk,ik->i', L, cov[:16, :16], L)),
                     errScatter=np.sqrt(np.einsum('ij,jk,ik->i', L, sc[:16, :16], L)))
            r['derived'] = d
            r['chi2LO'] = chi2(v[:16] - lo[:16], cov[:16, :16])
            r['chi2LO0'] = chi2(v[:16] - lo0[:16], cov[:16, :16])
        if frame == 'top':
            off = np.r_[OFFDIAG, [8 + i for i in OFFDIAG]]
            r['chi2Off'] = chi2(v[off], cov[np.ix_(off, off)])
            k = 2 * (sw.LMAX - 2)
            r['chi2Leg'] = chi2(v[16:16 + k], cov[16:16 + k, 16:16 + k])
            r['rule'] = {k_: dict(chi2=c[0], dof=c[1], p=c[2]) for k_, c in sw.ruleChi2(sums, groups).items()}
            r['cov'], r['covScatter'] = cov, sc
        if frame == 'role':
            # as singleW.ruleChi2 'selected'
            r['selIdx'] = np.r_[np.arange(8), [8 + sw.IDX['rho_00'], 8 + sw.IDX['Delta']], np.arange(16, len(v))]
        out[frame] = r
    return out


def basisKron():
    """(9, 9, 9, 9): B_a (x) B_b as 9x9 matrices (W+ the outer index), as joint.rho12 builds them."""
    B = joint.basis()
    return np.einsum('aij,bkl->abikjl', B, B).reshape(9, 9, 9, 9)


def partialT(r):
    """Partial transpose on the second W of (..., 9, 9) (ttspin.minPartialTranspose's convention)."""
    s = r.shape[:-2]
    return r.reshape(s + (3, 3, 3, 3)).swapaxes(-3, -1).reshape(s + (9, 9))


def ptGrad(theta, KPT):
    """Smallest eigenvalue of the partial transpose of rho12(theta) and its gradient (81,) in theta."""
    pt = partialT(joint.rho12(theta))
    lam, vec = np.linalg.eigh((pt + pt.conj().T) / 2)
    v = vec[:, 0]
    return float(lam[0]), np.real(np.einsum('i,abij,j->ab', v.conj(), KPT, v)).ravel()


def minPT(theta, cov, KPT):
    """Smallest eigenvalue of the partial transpose of rho12(theta) and its first-order error from cov (81, 81)."""
    lam, g = ptGrad(theta, KPT)
    return lam, float(np.sqrt(max(g @ cov @ g, 0.0))) if cov is not None else None


def ptToys(theta, cov, KPT, key, nToy=NTOY):
    """Smallest partial-transpose eigenvalues (nToy,) of theta (9, 9) plus Gaussian noise of covariance cov (81, 81)
    on its 80 free entries (theta_00 = 1); the random stream is seeded by the string key. rho12 is linear in theta, so
    the partial transpose is the contraction with KPT, as in minPT."""
    rng = np.random.default_rng([TOY_SEED, zlib.crc32(key.encode())])
    s, U = np.linalg.eigh(cov[1:, 1:])
    t = np.repeat(np.reshape(theta, (1, 81)), nToy, axis=0)
    t[:, 1:] += rng.standard_normal((nToy, 80)) @ (U * np.sqrt(np.clip(s, 0, None))).T
    pt = np.einsum('nab,abij->nij', t.reshape(nToy, 9, 9), KPT)
    return np.linalg.eigvalsh((pt + np.conj(np.swapaxes(pt, -1, -2))) / 2)[:, 0]


def toyCell(lam, key, theta, cov, KPT, nToy=NTOY):
    """Toys of the smallest eigenvalue under the state theta: mean bias against lam (the eigenvalue of theta), spread,
    and the toy values themselves."""
    t = ptToys(theta, cov, KPT, key, nToy)
    return float(t.mean() - lam), float(t.std(ddof=1)), t


def plantedTheta(theta, lam, shift):
    """theta (smallest partial-transpose eigenvalue lam) mixed with the maximally mixed state I/9, whose partial
    transpose is I/9: the mixture (1 - p) rho + p I/9 whose smallest eigenvalue is lam + shift (p < 0 moves away)."""
    p = shift / (1.0 / 9 - lam)
    return (1 - p) * np.asarray(theta) + p * ttspin.theta(np.eye(9) / 9)


def plantedCheck(d, KPT):
    """Known-answer check of the toy correction on the decay-chain wwState output d, per cell of the table (FRAMES x
    PT_BINS): toys of an independent stream under the prediction (closure) and under the prediction mixed with or away
    from the maximally mixed state so that its smallest eigenvalue shifts by +-PLANT first-order errors (the planted
    defect, plantedTheta), each corrected with the bias and spread of the nominal toys: mean and rms of the corrected
    pulls, the expected mean (shift reached / spread) and the mean of the uncorrected first-order pulls."""
    out = {}
    for f in FRAMES:
        for b in PT_BINS:
            th, cov, rho = d['%s|%s|theta' % (f, b)], d['%s|%s|cov' % (f, b)], d['%s|%s|rho' % (f, b)]
            pred = ttspin.theta(rho)
            lam, e1 = minPT(pred, cov, KPT)
            bias, spread, _ = toyCell(lam, 'MG|%s|%s' % (f, b), pred, cov, KPT)
            r = dict(lam=lam, err1=e1, bias=bias, spread=spread)
            for nm, sh in (('closure', 0.0), ('up', PLANT * e1), ('down', -PLANT * e1)):
                truth = plantedTheta(pred, lam, sh)
                reached = minPT(truth, None, KPT)[0] - lam
                t = ptToys(truth, cov, KPT, 'plant|%s|%s|%s' % (nm, f, b))
                z = (t - bias - lam) / spread
                r[nm] = dict(mean=float(z.mean()), rms=float(z.std()), expected=reached / spread,
                             reachedSigma=reached / e1, uncorrected=float(((t - lam) / e1).mean()))
            out['%s|%s' % (f, b)] = r
    return out


def wwResult(path, tag):
    """Witness, controls, partial transposes (with their toys), chi2 and binned single-W numbers of one wwState
    output."""
    d = np.load(path)
    KPT = partialT(basisKron())
    bins = list(ww.BINS)
    out = dict(bins=bins, witness={}, control={}, frames={})
    for ini in ('truth', 'mix'):
        for mode in MODES:
            for b in bins:
                n, sl, s_w, sww, sh, shl, shw, shw2 = d['witness|%s|%s|%s' % (ini, mode, b)]
                if n == 0:
                    continue
                m = s_w / n
                out['witness']['%s|%s|%s' % (ini, mode, b)] = dict(
                    n=n, Elam=sl / n, mean=m, err=np.sqrt(max(sww / n - m * m, 0) / n),
                    wPred=shl / sh if sh else 0.0, wMean=shw / sh if sh else 0.0,
                    wErr=np.sqrt(shw2) / sh if sh else np.inf)
    for kind in 'abcd':
        for mode in MODES:
            for b in MAIN_BINS:
                n, s_w, sww, ss, sss, se, sde = d['control|%s|%s|%s' % (kind, mode, b)]
                m, e = s_w / n, se / n
                out['control']['%s|%s|%s' % (kind, mode, b)] = dict(
                    n=n, mean=m, err=np.sqrt(max(sww / n - m * m, 0) / n), exp=e if kind != 'd' else None,
                    errDiff=np.sqrt(max(sde / n - (m - e) ** 2, 0) / n), shift=ss / n,
                    shiftErr=np.sqrt(max(sss / n - (ss / n) ** 2, 0) / n))
    rank2 = np.zeros((9, 9), bool)
    rank2[1:, 1:] = True
    single = np.zeros((9, 9), bool)
    single[1:, 0] = single[0, 1:] = True
    rd = np.zeros((9, 9), bool)
    for a in (1, 6):                                    # rho_00 and Delta of each W
        rd[a, 0] = rd[0, a] = True
    for f in ttspin.FRAMES:
        for b in bins:
            n = int(d['%s|%s|n' % (f, b)])
            if n < 100:
                continue
            th, cov, rho = d['%s|%s|theta' % (f, b)], d['%s|%s|cov' % (f, b)], d['%s|%s|rho' % (f, b)]
            pred = ttspin.theta(rho)
            x = (th - pred).ravel()
            r = dict(n=n)
            r['ptMeas'], r['ptMeasErr'] = minPT(th, cov, KPT)
            r['ptPred'] = float(ttspin.minPartialTranspose(rho))
            lam0 = minPT(pred, None, KPT)[0]
            nToy = NTOY_TABLE if tag == 'MG' and f in FRAMES and b in PT_BINS else NTOY
            bias, spread, t = toyCell(lam0, '%s|%s|%s' % (tag, f, b), pred, cov, KPT, nToy)
            r['ptToy'] = dict(bias=bias, spread=spread, n=len(t), pBelow=float(np.mean(t <= r['ptMeas'])))
            bias, spread, t = toyCell(lam0, 'wide|%s|%s|%s' % (tag, f, b), pred, cov * WIDE ** 2, KPT)
            r['ptToyWide'] = dict(bias=bias, spread=spread, n=len(t), pBelow=float(np.mean(t <= r['ptMeas'])))
            for name, mask in (('all', np.ones((9, 9), bool)), ('single', single), ('two', rank2),
                               ('rhoDelta', rd)):
                m = mask.ravel().copy()
                m[0] = False
                r['chi2' + name.capitalize()] = chi2(x[m], cov[np.ix_(m, m)])
            if b in MAIN_BINS:
                e = np.sqrt(np.diag(cov)).reshape(9, 9)
                r['plus'] = dict(v=th[1:, 0], lo=pred[1:, 0], err=e[1:, 0])
                r['minus'] = dict(v=th[0, 1:], lo=pred[0, 1:], err=e[0, 1:])
            out['frames']['%s|%s' % (f, b)] = r
    if tag == 'MG':
        out['ptPlanted'] = plantedCheck(d, KPT)
    return out


def compute():
    """Result dict: 'single' (per sample of SINGLE and 'VGB': singleResult), 'ww' (per
    file of WWSTATE: wwResult), 'meta'."""
    rec.setColumns(COLUMNS)
    stride = rec.quickStride()
    R = dict(single={}, ww={}, labels={k: v[0] for k, v in SINGLE.items()})
    R['labels']['VGB'] = 'vibegraph, boosted (tier 1)'
    samples = []
    for tag, (_, files, group) in SINGLE.items():
        R['single'][tag] = singleResult(*sampleSums(files, group, stride))
        samples += [dict(name=f, **inputMeta(f)) for f in files]
    sums = np.load(VGB_SUMS)
    R['single']['VGB'] = singleResult(sums, sum(len(sums[k]) for k in sums.files if k.endswith('|dupkey')))
    samples.append(dict(name=os.path.basename(VGB_SUMS), path=VGB_SUMS, size=os.path.getsize(VGB_SUMS),
                        sha256=sha256(VGB_SUMS)))
    for tag, name in WWSTATE.items():
        R['ww'][tag] = wwResult(os.path.realpath(os.path.join(rec.RECORDS, name)), tag)
        print('read %s, %.0f CPU s so far' % (name, time.process_time()), flush=True)
        samples.append(dict(name=name, **inputMeta(name)))
    R['meta'] = dict(script=os.path.basename(__file__), samples=samples, quickStride=stride)
    return R


# ---------------------------------------------------------------- report step

CH = (('Plus', 0, '$W^+$'), ('Minus', 8, '$W^-$'))       # macro suffix, offset in the 16 single-W parameters, label
MODE_TAGS = (('full', 'Both', 'both $W$'), ('leptonic', 'Lep', 'leptonic $W$'), ('none', 'Neither', 'neither'))
ORDER = ['MG', 'Notrunc', 'MS', 'VG', 'VGB', 'Tmpl']
CUT = ('VGB', 'Tmpl')       # hadronic-W pT requirement: the charge-ordered chi2 are no nulls (singleW.ruleChi2)
LAB_PARAMS = (('RhoZero', 0), ('RePM', 1), ('ReD', 3), ('ReS', 6))
THETA_TEX = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
             '$\\Im S$']
BIN_TEX = {'all': 'all', 'mtt<400': '$m_{t\\bar t} < 400$', '400<mtt<500': '$400$--$500$',
           '500<mtt<800': '$500$--$800$', 'mtt>800': '$> 800$', 'mtt>800,|cosT|<0.4': '$> 800$, $|\\cos\\Theta| < 0.4$'}
BIN_TEX.update({'mtt<400,cos(W,W) bin %d' % i: '$< 400$, $\\cos\\theta_{WW} \\in [%.1f, %.1f)$' % (-1 + 0.5 * i,
                                                                                                   -0.5 + 0.5 * i)
                for i in range(4)})
FRAMES = ['lab', 'tt', 'top', 'topBeam', 'fixed', 'pair']
FRAME_TEX = {'lab': 'laboratory', 'tt': '$t\\bar t$', 'top': 'top', 'topBeam': 'top ($x$ to beam)', 'fixed': 'fixed',
             'pair': 'pair'}
FRAME_MACRO = {'lab': 'Lab', 'tt': 'TT', 'top': 'Top', 'topBeam': 'TopBeam', 'fixed': 'Fixed', 'pair': 'Pair'}
PT_ZERO = 1e-6          # a predicted eigenvalue within this of 0 is on the boundary of the separable set
PT_BINS = MAIN_BINS + ['mtt<400,cos(W,W) bin %d' % i for i in range(4)]
ENT_SIG = 3.0           # corrected smallest eigenvalue this many toy errors below 0: entangled


def decOf(e):
    """Decimals that show e with two significant digits when its leading digit is 1-3, else one."""
    p = int(np.floor(np.log10(e)))
    return max(-p + (1 if int(e / 10 ** p + 1e-9) <= 3 else 0), 0)


def num(x, dec=4, sign=False):
    x = 0.0 if abs(x) < 0.5 * 10 ** -dec else x      # no "-0.0000"
    return ('%+.*f' if sign else '%.*f') % (dec, x)


def pm(x, e, sign=False):
    """x +- e (math mode content) to four decimals, or more where e needs them."""
    if e is None or not np.isfinite(e) or e <= 0:
        return num(x, 4, sign)
    dec = max(decOf(e), 4)
    return '%s \\pm %.*f' % (num(x, dec, sign), dec, e)


def pval(p):
    return '%.2f' % p if p >= 0.01 else '%.1g' % p if p >= 1e-4 else '$<10^{-4}$'


def pull(x, ref, e):
    return '%+.1f' % ((x - ref) / e)


def ptPred(r):
    """Predicted smallest partial-transpose eigenvalue as text; 0 on the boundary of the separable set."""
    return '0' if abs(r['ptPred']) < PT_ZERO else num(r['ptPred'], 3, True)


def ptCorr(r, toy='ptToy'):
    """Bias-corrected smallest partial-transpose eigenvalue (measured minus the toy bias), its toy error and its
    significance against the prediction: the one-sided toy p-value P(toy <= measured) as a signed normal quantile
    (negative below the prediction), the p-value bounded by 1/(2 n) at the ends."""
    t = r[toy]
    c, e = r['ptMeas'] - t['bias'], t['spread']
    p = min(max(t['pBelow'], 0.5 / t['n']), 1 - 0.5 / t['n'])
    return c, e, statistics.NormalDist().inv_cdf(p)


def onBoundary(r):
    return abs(r['ptPred']) < PT_ZERO


def binList(bins):
    """Text of a set of PT_BINS."""
    if set(bins) == set(PT_BINS):
        return 'every bin'
    rest = [b for b in PT_BINS if b not in bins]
    if len(rest) < len(bins):
        return 'every bin except %s' % '; '.join(BIN_TEX[b] for b in rest)
    return '; '.join(BIN_TEX[b] for b in PT_BINS if b in bins)


def cellName(key):
    kind, mode, b = key.split('|')
    return '(%s), %s, %s' % (kind, dict((m, l) for m, _, l in MODE_TAGS)[mode], BIN_TEX[b])


def reportLO(R, N):
    lo = {'massless': ttspin.wHelicityFractions(MT, MW), 'masses': dict(mt=MT, mW=MW)}
    for k, mb in MB.items():
        lo[k] = ttspin.wHelicityFractions(MT, MW, mb)
        lo['masses']['mb' + k] = mb
    N['stMt'], N['stMw'] = '%.1f' % lo['masses']['mt'], '%g' % lo['masses']['mW']
    N['stFzeroMassless'], N['stFminusMassless'] = '%.4f' % lo['massless'][1], '%.4f' % lo['massless'][2]
    for k in MB:
        N['stMb' + k] = '%.2f' % lo['masses']['mb' + k]
        N['stFplusMassive' + k] = '%.6f' % lo[k][0]
        N['stFzeroMassive' + k] = '%.4f' % lo[k][1]
        N['stFminusMassive' + k] = '%.4f' % lo[k][2]


def reportSingle(R, N):
    """Macros of the single-W numbers and the tables states_table_singlew.tex, states_table_lab.tex."""
    rows, lrows = [], []
    for tag in ORDER:
        s = R['single'][tag]
        t, dv = s['top'], s['top']['derived']
        T = 'st' + tag
        N[T + 'Events'] = N[T + 'Rows'] = '%d' % s['rows']
        N[T + 'Neff'] = '%.0f' % t['nEff']
        N[T + 'Groups'] = '%d' % s['groups']
        for i, q in ((6, 'Rho'), (7, 'Wrong'), (8, 'TwoCos')):          # rows 'both ...' of singleW.derived
            x, e, es = dv['value'][i], dv['err'][i], dv['errScatter'][i]
            N[T + 'Both' + q] = pm(x, e, q == 'Wrong')
            N[T + 'Both' + q + 'Scat'] = pm(x, es, q == 'Wrong')
            N[T + 'Both' + q + 'LO'] = num(dv['lo'][i], 5, q == 'Wrong')
            N[T + 'Both' + q + 'LOzero'] = num(dv['lo0'][i], 5, q == 'Wrong')
            N[T + 'Both' + q + 'Pull'] = pull(x, dv['lo'][i], e)
        for ch, o, _ in CH:
            for q, i in (('Rho', 0), ('Delta', 5)):
                N[T + ch + q] = pm(t['v'][o + i], t['err'][o + i], q == 'Delta')
                N[T + ch + q + 'LO'] = num(t['lo'][o + i], 5, q == 'Delta')
        for k, key in (('chi2LO', 'ChiLO'), ('chi2Off', 'ChiOff'), ('chi2Leg', 'ChiLeg')):
            N[T + key], N[T + key + 'P'] = '%.1f' % t[k]['chi2'], pval(t[k]['p'])
        N[T + 'ChiLab'], N[T + 'ChiLabP'] = '%.1f' % s['lab']['chi2LO']['chi2'], pval(s['lab']['chi2LO']['p'])
        _, o, i = max((abs(t['v'][o + i]) / t['err'][o + i], o, i) for o in (0, 8) for i in OFFDIAG)
        N[T + 'OffMaxName'] = '%s of the %s' % (THETA_TEX[i], '$W^+$' if o == 0 else '$W^-$')
        N[T + 'OffMax'] = pm(t['v'][o + i], t['err'][o + i], True)
        if 'selected' in t['rule']:
            N[T + 'ChiSel'], N[T + 'ChiSelP'] = '%.1f' % t['rule']['selected']['chi2'], pval(t['rule']['selected']['p'])
            N[T + 'ChiSelDof'] = '%d' % t['rule']['selected']['dof']
        chis = ['%.1f' % t[k]['chi2'] if tag not in CUT or k == 'chi2Leg' else '--'
                for k in ('chi2Off', 'chi2LO', 'chi2Leg')]
        for j, (ch, o, lab) in enumerate(CH):
            r00, wr = 3 * j, 3 * j + 1
            rows.append('%s & %s & %s & $%s$ & $%s$ & $%s$ & $%s$ & $%s$ & $%s$ & %s & %s & %s \\\\' % (
                R['labels'][tag] if j == 0 else '', lab, N[T + 'Events'] if j == 0 else '',
                pm(dv['value'][r00], dv['err'][r00]), num(dv['lo'][r00], 4), pm(t['v'][o + 5], t['err'][o + 5], True),
                num(t['lo'][o + 5], 4, True), pm(dv['value'][wr], dv['err'][wr], True), num(dv['lo'][wr], 5, True),
                *(chis if j == 0 else ['', '', ''])))
            lab_ = s['lab']
            lrows.append('%s & %s & %s \\\\' % (R['labels'][tag] if j == 0 else '', lab, ' & '.join(
                '$%s$ [$%s$]' % (pm(lab_['v'][o + i], lab_['err'][o + i], True), num(lab_['lo'][o + i], 4, True))
                for i in range(8))))
    anNumbers.writeTable('states_table_singlew.tex', 'llrccccccccc',
                         'sample & $W$ & events & $\\rho_{00}$ & LO & $\\Delta$ & LO & $\\rho_\\mathrm{wrong}$ & LO & '
                         '$\\chi^2_\\mathrm{off}/12$ & $\\chi^2_\\mathrm{LO}/16$ & $\\chi^2_{\\ell=3..8}/12$ \\\\',
                         rows, __file__, resize=True)
    anNumbers.writeTable('states_table_lab.tex', 'll' + 'c' * 8, 'sample & $W$ & %s \\\\' % ' & '.join(THETA_TEX),
                         lrows, __file__, resize=True)
    lab = R['single']['MG']['lab']
    for p, i in LAB_PARAMS:
        for ch, o, _ in CH:
            N['stMGLab%s%s' % (p, ch)] = pm(lab['v'][o + i], lab['err'][o + i], True)
            N['stMGLab%s%sLO' % (p, ch)] = num(lab['lo'][o + i], 4, True)
            N['stMGLab%s%sLOzero' % (p, ch)] = num(lab['lo0'][o + i], 4, True)
    lab, i = R['single']['MS']['lab'], 8 + 1           # Re rho_{+-} of the W-
    N['stMSLabRePMMinus'] = pm(lab['v'][i], lab['err'][i], True)
    N['stMSLabRePMMinusScat'] = pm(lab['v'][i], lab['errScatter'][i], True)
    N['stMSLabRePMMinusLO'] = num(lab['lo'][i], 4, True)
    N['stMSLabRePMMinusPull'] = pull(lab['v'][i], lab['lo'][i], lab['errScatter'][i])
    r = R['single']['Tmpl']['role']
    for nm, i in (('Had', 0), ('Lep', 8)):
        N['stTmplRho' + nm] = pm(r['v'][i], r['err'][i])
        N['stTmplRho%sLO' % nm] = num(r['lo'][i], 4)
        N['stTmplRho%sLOzero' % nm] = num(r['lo0'][i], 4)
        N['stTmplRho%sPull' % nm] = pull(r['v'][i], r['lo'][i], r['err'][i])


def roleNames(K):
    """Names of the K role-frame parameters: theta of the hadronic W, of the leptonic W, then their Legendre moments."""
    ls = range(3, 3 + (K - 16) // 2)
    return ['%s-$W$ %s' % (r, x) for r in ('hadronic', 'leptonic') for x in THETA_TEX] + \
        ['%s-$W$ $P_%d$' % (r, l) for r in ('hadronic', 'leptonic') for l in ls]


def reportSelected(R, N):
    """The terms of the 'selected' statistic: diagonal pulls in the role frame (per-event errors), the three largest."""
    for tag in ORDER:
        r = R['single'][tag].get('role')
        if r is None:
            continue
        v, lo, e, idx = (np.asarray(r[k]) for k in ('v', 'lo', 'err', 'selIdx'))
        names = roleNames(len(v))
        z = sorted((((v[i] - lo[i]) / e[i], names[i]) for i in idx), key=lambda x: -abs(x[0]))
        T = 'st%sSel' % tag
        N[T + 'DiagSum'] = '%.1f' % sum(x * x for x, _ in z)
        N[T + 'TwoSigma'] = '%d' % sum(abs(x) >= 2 for x, _ in z)
        for k, (x, nm) in zip(('One', 'Two', 'Three'), z[:3]):
            N[T + k + 'Name'], N[T + k] = nm, '%+.1f' % x


def reportLegendre(R, N):
    """Legendre moments P_3, P_5 of the samples with a hadronic-W pT requirement, by charge and by role."""
    for tag in CUT:
        s = R['single'][tag]
        t = s['top']
        for l, nm in ((3, 'Three'), (5, 'Five')):
            for ch, o in (('Plus', 16), ('Minus', 22)):
                i = o + l - 3
                N['st%sLegP%s%s' % (tag, nm, ch)] = pm(t['v'][i], t['err'][i], True)
                N['st%sLegP%s%sPull' % (tag, nm, ch)] = pull(t['v'][i], 0, t['err'][i])
            if 'role' in s:
                r = s['role']
                for rl, o in (('Had', 16), ('Lep', 22)):
                    i = o + l - 3
                    N['st%sLegP%s%sPull' % (tag, nm, rl)] = pull(r['v'][i], 0, r['err'][i])


def reportCP(R, N):
    """CP-odd combinations of the top-frame parameters, Delta(W+) + Delta(W-) and rho_00(W+) - rho_00(W-), against LO,
    with the per-event and the scatter covariance (W+ and W- of the same events: the full covariance)."""
    big = []
    for tag in ORDER:
        t = R['single'][tag]['top']
        v, lo = np.asarray(t['v']), np.asarray(t['lo'])
        C, Cs = np.asarray(t['cov']), np.asarray(t['covScatter'])
        for nm, (i, j, sg) in (('DeltaSum', (5, 13, 1)), ('RhoDiff', (0, 8, -1))):
            a = np.zeros(len(v))
            a[i], a[j] = 1, sg
            x, ref, e, es = a @ v, a @ lo, np.sqrt(a @ C @ a), np.sqrt(a @ Cs @ a)
            T = 'st%sCP%s' % (tag, nm)
            N[T], N[T + 'LO'], N[T + 'Pull'] = pm(x, e, True), num(ref, 5, True), pull(x, ref, e)
            N[T + 'Scat'], N[T + 'ScatPull'] = pm(x, es, True), pull(x, ref, es)
            if tag in ('MG', 'MS'):
                big.append(abs(x - ref) / e)
    N['stCPMGMSMaxPull'] = '%.1f' % max(big)


QTEX = {'rho_00': '$\\rho_{00}$', 'rho_wrong': '$\\rho_\\mathrm{wrong}$', '2<cos>': '$2\\langle\\cos\\theta\\rangle$'}
WTEX = {'W+': '$W^+$', 'W-': '$W^-$', 'both': 'both $W$'}


def reportDof(R, N):
    """Degrees of freedom of the chi2 as computed, the range of the scatter-to-per-event error ratio of the quoted
    single-W quantities and of the number of groups."""
    dof = {}
    for tag in ORDER:
        t = R['single'][tag]['top']
        for k, mk in (('chi2LO', 'LO'), ('chi2Off', 'Off'), ('chi2Leg', 'Leg')):
            dof.setdefault(mk, set()).add(t[k]['dof'])
        dof.setdefault('LO', set()).add(R['single'][tag]['lab']['chi2LO']['dof'])
        if 'selected' in t['rule']:
            dof.setdefault('Sel', set()).add(t['rule']['selected']['dof'])
    for w in R['ww'].values():
        for r in w['frames'].values():
            for k, mk in (('chi2All', 'All'), ('chi2Two', 'Two'), ('chi2Rhodelta', 'RhoDelta'),
                          ('chi2Single', 'Single')):
                dof.setdefault(mk, set()).add(r[k]['dof'])
    for mk, d in dof.items():
        assert len(d) == 1, (mk, d)
        N['stDof' + mk] = '%d' % d.pop()
    ratios = []
    for tag in ORDER:
        s = R['single'][tag]
        dv, t = s['top']['derived'], s['top']
        for nm, e, es in zip(dv['names'], dv['err'], dv['errScatter']):
            w, q = nm.split(' ')
            ratios.append((es / e, '%s, %s %s' % (R['labels'][tag], WTEX[w], QTEX[q])))
        for ch, o, lab in CH:
            ratios.append((t['errScatter'][o + 5] / t['err'][o + 5],
                           '%s, %s %s' % (R['labels'][tag], lab, THETA_TEX[5])))
    lo, hi = min(ratios), max(ratios)
    N['stScatRatioMin'], N['stScatRatioMinName'] = '%.2f' % lo[0], lo[1]
    N['stScatRatioMax'], N['stScatRatioMaxName'] = '%.2f' % hi[0], hi[1]
    g = [R['single'][tag]['groups'] for tag in ORDER]
    N['stGroupsMin'], N['stGroupsMax'] = '%d' % min(g), '%d' % max(g)


def reportWitness(R, N):
    W = R['ww']
    for tag, w in W.items():
        for mode, mk, _ in MODE_TAGS:
            x = w['witness']['mix|%s|all' % mode]
            T = 'st%sWit%s' % (tag, mk)
            N[T + 'Pred'] = num(x['wPred'], 4, True)
            N[T] = pm(x['wMean'], x['wErr'], True)
            N[T + 'Sig'] = '%.0f' % (-x['wMean'] / x['wErr'])
            N[T + 'Pull'] = pull(x['wMean'], x['wPred'], x['wErr'])
        x = w['witness']['mix|full|all']
        N['st%sWitBothUnwPred' % tag] = num(x['Elam'], 4, True)
        N['st%sWitBothUnw' % tag] = pm(x['mean'], x['err'], True)
    # the pre-stated statistic of the mode without rank-1 parameters on the two decay-chain sets together
    a, b = W['MG']['witness']['mix|none|all'], W['Notrunc']['witness']['mix|none|all']
    wa, wb = a['wErr'] ** -2, b['wErr'] ** -2
    d = (wa * (a['wMean'] - a['wPred']) + wb * (b['wMean'] - b['wPred'])) / (wa + wb)
    N['stNeitherChainDiff'] = pm(d, (wa + wb) ** -0.5, True)
    N['stNeitherChainPull'] = '%+.1f' % (d * np.sqrt(wa + wb))
    rows = []
    for b in MAIN_BINS:
        for mode, _, ml in MODE_TAGS:
            t, m = W['MG']['witness']['truth|%s|%s' % (mode, b)], W['MG']['witness']['mix|%s|%s' % (mode, b)]
            rows.append('%s & %s & $%s$ & $%s$ & $%s$ & $%s$ & $%s$ & $%s$ & %.0f \\\\' % (
                BIN_TEX[b] if mode == 'full' else '', ml, num(t['Elam'], 4, True), pm(t['mean'], t['err'], True),
                num(m['Elam'], 4, True), pm(m['mean'], m['err'], True), num(m['wPred'], 4, True),
                pm(m['wMean'], m['wErr'], True), -m['wMean'] / m['wErr']))
    anNumbers.writeTable('states_table_witness.tex', 'llcccccccr',
                         'region & rank 1 of & \\multicolumn{2}{c}{truth: $E[\\lambda]$, measured} & '
                         '\\multicolumn{2}{c}{mixture: $E[\\lambda]$, measured} & '
                         '\\multicolumn{3}{c}{mixture, weighted: predicted, measured, $\\sigma$ from 0} \\\\',
                         rows, __file__, resize=True)
    rows = []
    for tag in W:
        for mode, _, ml in MODE_TAGS:
            m = W[tag]['witness']['mix|%s|all' % mode]
            rows.append('%s & %s & %.0f & $%s$ & $%s$ & $%s$ & $%s$ & $%s$ & %.0f \\\\' % (
                R['labels'][tag] if mode == 'full' else '', ml, m['n'], num(m['Elam'], 4, True),
                pm(m['mean'], m['err'], True), num(m['wPred'], 4, True), pm(m['wMean'], m['wErr'], True),
                pull(m['wMean'], m['wPred'], m['wErr']), -m['wMean'] / m['wErr']))
    anNumbers.writeTable('states_table_witness_samples.tex', 'llrcccccr',
                         'sample & rank 1 of & events & $E[\\lambda]$ & measured & weighted: predicted & measured & '
                         'pull & $\\sigma$ from 0 \\\\', rows, __file__, resize=True)


def reportNulls(R, N):
    W = R['ww']
    for tag in W:
        cs = W[tag]['control']
        pp = [((cs[k]['mean'] - cs[k]['exp']) / cs[k]['errDiff'], k) for k in cs if not k.startswith('d')]
        big = max(pp, key=lambda z: abs(z[0]))
        N['st%sNullMaxPull' % tag] = '%.1f' % abs(big[0])
        N['st%sNullMaxCell' % tag] = cellName(big[1])
        N['st%sNullTwoSigma' % tag] = '%d' % sum(round(abs(z[0]), 1) >= 2 for z in pp)     # as displayed
    N['stNullCells'] = '%d' % len(pp)
    cs = W['MG']['control']
    rows = []
    for b in MAIN_BINS:
        for mode, _, ml in MODE_TAGS:
            cells = []
            for kind in 'abc':
                c = cs['%s|%s|%s' % (kind, mode, b)]
                cells.append('$%s$ [$%s$] (%s)' % (pm(c['mean'], c['errDiff'], True), num(c['exp'], 4, True),
                                                   pull(c['mean'], c['exp'], c['errDiff'])))
            c = cs['d|%s|%s' % (mode, b)]
            cells.append('$%s$' % pm(c['mean'], c['err'], True))
            cells.append('$%+.4f$' % cs['a|%s|%s' % (mode, b)]['shift'])
            rows.append('%s & %s & %s \\\\' % (BIN_TEX[b] if mode == 'full' else '', ml, ' & '.join(cells)))
    anNumbers.writeTable('states_table_nulls.tex', 'llccccc',
                         'region & rank 1 of & (a) [expected] (pull) & (b) [expected] (pull) & (c) [expected] (pull) & '
                         '(d) & (a): shift, 5\\% defect \\\\', rows, __file__, resize=True)
    for kind in 'abc':
        c = cs['%s|full|all' % kind]
        N['stNull' + kind.upper()] = pm(c['mean'], c['errDiff'], True)
        N['stNull%sExp' % kind.upper()] = num(c['exp'], 4, True)
        N['stNull%sPull' % kind.upper()] = pull(c['mean'], c['exp'], c['errDiff'])
    c = cs['d|full|all']
    N['stNullD'] = pm(c['mean'], c['err'], True)
    for mode, mk, _ in MODE_TAGS:
        c = cs['a|%s|all' % mode]
        N['stNullShift' + mk] = '%+.4f' % c['shift']
        N['stNullShift%sErr' % mk] = '%.5f' % c['shiftErr']
        N['stNullShift%sFrac' % mk] = '%.0f' % (100 * abs(c['shift'] / W['MG']['witness']['mix|%s|all' % mode]['Elam']))
        N['stNullShift%sRatio' % mk] = '%.1f' % abs(c['shift'] / c['errDiff'])


def reportFrames(R, N):
    W = R['ww']
    F = W['MG']['frames']
    rows = []
    for b in PT_BINS:
        cells = []
        for f in FRAMES:
            r = F['%s|%s' % (f, b)]
            c, e, z = ptCorr(r)
            cells.append('$%s$ [$%s$] (%+.1f)' % (pm(c, e, True), ptPred(r), z))
        rows.append('%s & %s \\\\' % (BIN_TEX[b], ' & '.join(cells)))
    anNumbers.writeTable('states_table_pt.tex', 'l' + 'c' * len(FRAMES),
                         'region & %s \\\\' % ' & '.join(FRAME_TEX[f] for f in FRAMES), rows, __file__, resize=True)
    neg = [(f, b) for f in FRAMES for b in MAIN_BINS[:5] if F['%s|%s' % (f, b)]['ptPred'] < -PT_ZERO]
    N['stPTInclCells'] = '%d' % (len(FRAMES) * 5)
    N['stPTInclNeg'] = '%d' % len(neg)
    N['stPTInclNegList'] = '; '.join('%s, %s' % (FRAME_TEX[f], BIN_TEX[b]) for f, b in neg)
    N['stPTZeroFrames'] = ' and '.join(FRAME_TEX[f] for f in FRAMES
                                       if all(abs(F['%s|%s' % (f, b)]['ptPred']) < PT_ZERO for b in MAIN_BINS[:5]))
    N['stPTBins'] = '%d' % len(F)
    N['stPTNegBins'] = '%d' % sum(r['ptPred'] < -PT_ZERO for r in F.values())
    for f in FRAMES:
        r = F['%s|mtt<400' % f]
        N['stPT%sThrPred' % FRAME_MACRO[f]] = ptPred(r)
        N['stPT%sThrMeas' % FRAME_MACRO[f]] = pm(r['ptMeas'], r['ptMeasErr'], True)
        c, e, z = ptCorr(r)
        N['stPT%sThrCorr' % FRAME_MACRO[f]], N['stPT%sThrCorrPull' % FRAME_MACRO[f]] = pm(c, e, True), '%+.1f' % z
        if r['ptPred'] < -PT_ZERO:
            N['stPT%sThrCorrSig' % FRAME_MACRO[f]] = '%.0f' % (-c / e)
        r = F['%s|all' % f]
        c, e, z = ptCorr(r)
        N['stPT%sAllMeas' % FRAME_MACRO[f]] = pm(r['ptMeas'], r['ptMeasErr'], True)
        N['stPT%sAllPred' % FRAME_MACRO[f]] = ptPred(r)
        N['stPT%sAllCorr' % FRAME_MACRO[f]], N['stPT%sAllCorrPull' % FRAME_MACRO[f]] = pm(c, e, True), '%+.1f' % z
    for f in ('lab', 'tt'):
        r = F['%s|mtt>800,|cosT|<0.4' % f]
        N['stPT%sHighPred' % FRAME_MACRO[f]] = ptPred(r)
        N['stPT%sHighMeas' % FRAME_MACRO[f]] = pm(r['ptMeas'], r['ptMeasErr'], True)
    reportPT(R, N)
    for f in FRAMES:
        r = F['%s|all' % f]
        for k, mk in (('chi2All', 'All'), ('chi2Two', 'Two'), ('chi2Rhodelta', 'RhoDelta')):
            N['stChi%s%s' % (FRAME_MACRO[f], mk)] = '%.1f' % r[k]['chi2']
            N['stChi%s%sP' % (FRAME_MACRO[f], mk)] = pval(r[k]['p'])
    ps = [F['%s|all' % f]['chi2Two']['p'] for f in FRAMES if f != 'pair']
    N['stChiTwoPmin'], N['stChiTwoPmax'] = '%.2f' % min(ps), '%.2f' % max(ps)
    # parameters odd under the reflection in the production plane (Im rho+-, Im D, Im S), all events, every frame
    odd = [abs(F['%s|all' % f][ch]['v'][i] - F['%s|all' % f][ch]['lo'][i]) / F['%s|all' % f][ch]['err'][i]
           for f in FRAMES for ch in ('plus', 'minus') for i in (2, 4, 7)]
    N['stOddMaxPull'], N['stOddN'] = '%.1f' % max(odd), '%d' % len(odd)
    N['stOddMaxPullSample'] = R['labels']['MG']
    odd = []
    for tag, w in W.items():
        for f in FRAMES:
            for ch, lab in (('plus', '$W^+$'), ('minus', '$W^-$')):
                r = w['frames']['%s|all' % f][ch]
                odd += [(abs(r['v'][i] - r['lo'][i]) / r['err'][i], '%s, %s frame, %s of the %s' % (
                    R['labels'][tag], FRAME_TEX[f], THETA_TEX[i], lab)) for i in (2, 4, 7)]
    big = max(odd)
    N['stOddAllMaxPull'], N['stOddAllMaxPullName'], N['stOddAllN'] = '%.1f' % big[0], big[1], '%d' % len(odd)
    for tag in ('VG', 'MG'):
        for nm, b, i in (('EthreeHigh', 'mtt>800', 2), ('EtwoThr', 'mtt<400', 1), ('ReSThr', 'mtt<400', 6)):
            r = W[tag]['frames']['top|%s' % b]['plus']
            N['st%sBin%s' % (tag, nm)] = pm(r['v'][i], r['err'][i], True)
            N['st%sBin%sLO' % (tag, nm)] = num(r['lo'][i], 4, True)
    r = W['VG']['frames']['top|all']
    for ch, key in (('Plus', 'plus'), ('Minus', 'minus')):
        N['stVGWwRho' + ch] = pm(r[key]['v'][0], r[key]['err'][0])
        N['stVGWwRho%sLO' % ch] = num(r[key]['lo'][0], 5)


def reportPT(R, N):
    """Macros of the toy-corrected smallest partial-transpose eigenvalue: biases, pulls, boundary and entangled cells
    of the table (decay chain, FRAMES x PT_BINS), per-sample summaries over every cell, and the planted-defect check."""
    F = R['ww']['MG']['frames']
    cells = [(f, b, F['%s|%s' % (f, b)]) for f in FRAMES for b in PT_BINS]
    off = [x for x in cells if not onBoundary(x[2])]
    N['stPTCells'], N['stPTNonzeroCells'] = '%d' % len(cells), '%d' % len(off)
    N['stPTToyN'] = '%d' % off[0][2]['ptToy']['n']
    N['stPTToyNAll'] = '%d' % R['ww']['MS']['frames']['top|all']['ptToy']['n']
    N['stPTToyBias'] = '%+.2f' % np.mean([r['ptToy']['bias'] / r['ptMeasErr'] for _, _, r in off])
    N['stPTToySpreadRatio'] = '%.2f' % np.mean([r['ptToy']['spread'] / r['ptMeasErr'] for _, _, r in off])
    z0 = np.array([(r['ptMeas'] - r['ptPred']) / r['ptMeasErr'] for _, _, r in off])
    z = np.array([ptCorr(r)[2] for _, _, r in off])
    N['stPTPullMean'], N['stPTPullRms'] = '%+.2f' % z0.mean(), '%.2f' % np.sqrt(np.mean(z0 ** 2))
    N['stPTBeyondTwo'] = '%d' % np.sum(np.round(np.abs(z0), 1) >= 2)
    N['stPTCorrPullMean'], N['stPTCorrPullRms'] = '%+.2f' % z.mean(), '%.2f' % np.sqrt(np.mean(z ** 2))
    big = [(f, b, ptCorr(r)[2]) for f, b, r in cells if round(abs(ptCorr(r)[2]), 1) >= 2]
    N['stPTCorrBeyondTwo'] = '%d' % len(big)
    N['stPTCorrMaxPull'] = '%+.1f' % max((ptCorr(r)[2] for _, _, r in cells), key=abs)
    N['stPTCorrBeyondTwoList'] = '; '.join('%s, %s (%+.1f)' % (FRAME_TEX[f], BIN_TEX[b], x)
                                           for f, b, x in big) or 'none'
    for key, nm in (('mtt>800,|cosT|<0.4', 'High'), ('mtt<400,cos(W,W) bin 2', 'ThrCosTwo')):
        r = F['fixed|' + key]
        c, e, zc = ptCorr(r)
        T = 'stPTFixed' + nm
        N[T + 'Meas'], N[T + 'Pred'] = pm(r['ptMeas'], r['ptMeasErr'], True), ptPred(r)
        N[T + 'Pull'] = pull(r['ptMeas'], r['ptPred'], r['ptMeasErr'])
        N[T + 'Corr'], N[T + 'CorrPull'] = pm(c, e, True), '%+.1f' % zc
    bdy = [f for f in FRAMES if any(onBoundary(F['%s|%s' % (f, b)]) for b in PT_BINS)]
    N['stPTBoundaryN'] = '%d' % (len(cells) - len(off))
    for f in bdy:
        N['stPTBoundary' + FRAME_MACRO[f]] = binList([b for b in PT_BINS if onBoundary(F['%s|%s' % (f, b)])])
    N['stPTBoundaryList'] = '; '.join('%s (%s)' % (FRAME_TEX[f], N['stPTBoundary' + FRAME_MACRO[f]]) for f in bdy)
    N['stPTTablePredNeg'] = '%d' % sum(r['ptPred'] < -PT_ZERO for _, _, r in cells)
    ent = [(f, b, -ptCorr(r)[0] / ptCorr(r)[1]) for f, b, r in cells
           if r['ptPred'] < -PT_ZERO and ptCorr(r)[0] < -ENT_SIG * ptCorr(r)[1]]
    N['stPTEntSig'] = '%.0f' % ENT_SIG
    N['stPTEntangledN'] = '%d' % len(ent)
    N['stPTEntangledList'] = '; '.join('%s, %s (%.0f$\\sigma$)' % (FRAME_TEX[f], BIN_TEX[b], x) for f, b, x in ent)
    for tag, w in R['ww'].items():
        rs = [r for r in w['frames'].values() if not onBoundary(r)]
        z0 = np.array([(r['ptMeas'] - r['ptPred']) / r['ptMeasErr'] for r in rs])
        z = np.array([ptCorr(r)[2] for r in rs])
        T = 'st%sPT' % tag
        N[T + 'Cells'] = '%d' % len(rs)
        N[T + 'ToyBias'] = '%+.2f' % np.mean([r['ptToy']['bias'] / r['ptMeasErr'] for r in rs])
        N[T + 'PullMean'], N[T + 'Below'] = '%+.2f' % z0.mean(), '%.0f' % (100 * np.mean(z0 < 0))
        N[T + 'CorrPullMean'], N[T + 'CorrPullRms'] = '%+.2f' % z.mean(), '%.2f' % np.sqrt(np.mean(z ** 2))
        z = np.array([ptCorr(r, 'ptToyWide')[2] for r in rs])
        N[T + 'WideMean'], N[T + 'WideRms'] = '%+.2f' % z.mean(), '%.2f' % np.sqrt(np.mean(z ** 2))
    N['stPTWide'] = '%.1f' % WIDE
    P = R['ww']['MG']['ptPlanted']
    N['stPTPlantSigma'] = '%.0f' % np.mean([x['up']['reachedSigma'] for x in P.values()])
    for nm, sel in (('', lambda x: abs(x['lam']) >= PT_ZERO), ('Bdy', lambda x: abs(x['lam']) < PT_ZERO)):
        xs = [x for x in P.values() if sel(x)]
        N['stPTPlant%sCells' % nm] = '%d' % len(xs)
        for k, mk in (('closure', 'Closure'), ('up', 'Up'), ('down', 'Down')):
            T = 'stPTPlant%s%s' % (nm, mk)
            N[T] = '%+.2f' % np.mean([x[k]['mean'] for x in xs])
            N[T + 'Rms'] = '%.2f' % np.mean([x[k]['rms'] for x in xs])
            N[T + 'Exp'] = '%+.2f' % np.mean([x[k]['expected'] for x in xs])
            N[T + 'Uncorr'] = '%+.2f' % np.mean([x[k]['uncorrected'] for x in xs])


def report(R):
    N = {}
    reportLO(R, N)
    reportSingle(R, N)
    reportSelected(R, N)
    reportLegendre(R, N)
    reportCP(R, N)
    reportDof(R, N)
    reportWitness(R, N)
    reportNulls(R, N)
    reportFrames(R, N)
    anNumbers.writeNumbers('numbers_states.tex', N, __file__)


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='read the records and wwState outputs, write result_states')
    a = ap.parse_args()
    if a.compute:
        print('wrote ' + anResults.writeResult('states', compute()))
        return
    R = anResults.readResult('states')
    print('read %s: %s' % (anResults.location('result_states.json'), {k: v for k, v in R['meta'].items()
                                                                       if k != 'samples'}))
    report(R)


if __name__ == '__main__':
    main()
