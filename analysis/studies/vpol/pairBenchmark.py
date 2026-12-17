"""Benchmark of the pair correlators and the declustering estimators (plan WP3a) against the one-point estimators:
the projected statistical precision of the even density-matrix parameters per estimator set, for the candidate jets
of the generator-level selection of one showered sample, with the response from the hard-process decay angles.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Inputs: the records <sample>_{jets,variants,wide,tt,lhe,pairs}.npz and _meta.json (records.py; VPOL_EOS to read them
from EOS); a sample without pair records gives the one-point and two-subjet rows only.
Usage: python3 pairBenchmark.py <sample> [--variations <sample> ...] [--controls <sample> ...] [--nboot N]
[--tol T] [--lhe-chunks LO HI] [--keep-ids IDS.npz] [--bins VAR E0 E1 ...] [--sets PATTERN ...] [--plant DELTA
[--plant-params P ...] [--plant-modes hp permuted phi90]] [--weights NAME ...] [--out benchmark.json]; or, for the
summary of runs with one variation each (the same --nboot: their replicas share the counts), python3
pairBenchmark.py --combine <out.json> ... --variations ... --controls ...
Only the W jets of baseSelection are read (the columns sets() uses; the pair records one column at a time), with
--lhe-chunks those of LHE chunks LO..HI in every sample, with --keep-ids those of the LHE ids in the file's 'lheId'
array. With --bins (VAR hp_pt, hp_absy or hp_mtt of the LHE event), every number per bin and for the whole range,
keyed '<VAR> <lo>-<hi> | <set>', with r_gen of the bin (binsOf); --sets keeps the sets matching the patterns.
Events present in one sample only (tt rows by LHE id) are dropped from both and counted ('_events'). The
replicas also resample the nominal's response. With --plant, each
variation is also run reweighted by its hard-process angles to each parameter of --plant-params + DELTA (label
<variation>@<param><DELTA>[_<mode>]; modes permuted and phi90 are planted defects, plantWeights): the injected-truth
check of every set. With --weights, the nominal is also run reweighted by each named shower weight (label
<sample>@<name>; the loader of compute must give ps_<name>; the default loader does not). Two truth sets (truthSets: the harmonics of the hard-process and of the level-ii angles, fitted
like estimators) come with every run.
Output: a table on stdout (sigma per 100 fb^-1 and its ratio to the nominal one-point set fitted for the same free
parameters); with --variations, for each variation sample (showered from the same LHE events) the shift of the
parameters fitted to its estimator means with the response of <sample>, minus the same fit of <sample> itself, with
its statistical uncertainty (records.shiftWithError, events paired by LHE event through records.lheMap, nboot
replicas whose counts every set and variation shares); then, for rho_00 over the variations that are not
--controls, each set's largest |shift|, the significance of its excess over T per variation, and the difference of
the largest shifts to the set with the smallest one with its uncertainty from the replicas; for the --controls
(variations without a physics change) the pull statistics with their null range from the correlation of the
replicas. With --out, the same numbers as JSON with the replicas, and the difference of each set's shift to that of
the first set with its uncertainty (the sets share events). Two truth rows come with every variation: the shift of
the even parameters of the hard-process angles and of the level-ii (shower) angles of the selected W jets
(records.truthEven, the same bootstrap counts); they are left out of the stability summary.
"""
import argparse
import fnmatch
import json

import numpy as np

import lheTruth
import records as rec
import showerio
from bvana import kinematics, polar

EXACT_EST = ('P2x', 'cos2phi', 'sin2phi', 'sDx_cos', 'sDx_sin', 'Dx_cos', 'Dx_sin')
DECL_EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
ALIGN = ('rho_00', 'Re_rho_pm', 'Im_rho_pm')     # what a pair correlator can constrain (the D-type ones fixed)
RHO00 = ('rho_00',)                              # the separation spectrum alone has no information on Im rho_+-
FREE_SETS = (tuple(polar.EVEN), ALIGN, RHO00)


def joinPairs(d, sample):
    """(d, p): the jets of d that have pair records and the rows of the pair records of `sample` for them (matched on
    event and jetIdx), read one column at a time and kept for those rows only (memory). A production with chunks left
    out has pair records for fewer jets."""
    name = sample + '_pairs.npz'
    keys = rec.readNpz(name, ['event', 'jetIdx'])
    key = keys['event'].astype(np.int64) * 2 + keys['jetIdx']
    if np.any(np.diff(key) <= 0):
        raise ValueError('pair records not in ascending (event, jetIdx) order')
    want = d['event'].astype(np.int64) * 2 + d['jetIdx']
    pos = np.minimum(np.searchsorted(key, want), len(key) - 1)
    has = key[pos] == want
    if not has.all():
        print('%d of %d jets without pair records: left out' % ((~has).sum(), len(has)))
        d = {k: v[has] for k, v in d.items()}
    p = {}
    for c in rec.npzColumns(name):
        if c not in ('event', 'jetIdx'):
            # with 'event' so that the subsample mode keeps the same rows as for the keys
            col = rec.readNpz(name, ['event', c])
            if not np.array_equal(col['event'], keys['event']):
                raise ValueError('%s: column %s read with other rows' % (name, c))
            p[c] = col[c][pos[has]]
    return d, p


def spectrum(p, power, st, align=True, drop=None):
    """Estimators (K, n) of the separation spectrum (bins but `drop`) and, with align, Re and Im of the alignment
    per bin."""
    e = p['e2c%s_%s_E2C' % (power, st)].astype(float)
    keep = [i for i in range(e.shape[1]) if i != drop]
    g = [e[:, i] for i in keep]
    if align:
        a = p['e2c%s_%s_A' % (power, st)]
        g += [a[:, i].real.astype(float) for i in range(a.shape[1])] + [a[:, i].imag.astype(float)
                                                                         for i in range(a.shape[1])]
    return np.array(g)


def sets(d, p):
    """(label, estimators (K, n) for all rows of d, the parameters fitted)."""
    one = lambda prefix, names: np.array([d['%s__%s' % (prefix, e)] for e in names], dtype=float)
    dec = lambda st: np.array([p['decl_%s_%s' % (st, e)] for e in DECL_EST], dtype=float)
    mom = lambda st: np.array([2 * p['e2c1_%s_S1' % st] ** 2 / p['e2c1_%s_S2' % st], p['e2c1_%s_A2' % st].real,
                               p['e2c1_%s_A2' % st].imag], dtype=float)
    even = tuple(polar.EVEN)
    out = [('one-point, jet axis (nominal)', one('E3d', rec.EVEN_EST), even),
           ('one-point, finite-boost form', one('E3d', EXACT_EST), even),
           ('one-point, charged only', one('E3dch', rec.EVEN_EST), even),
           ('two subjets as axes (round 4)', one('decl2', rec.EVEN_EST), even)]
    if p is None:
        return out + truthSets(d)
    out += [('declustering, pair frame', dec('all'), even),
           ('declustering, soft-drop constituents', dec('sd'), even),
           ('pair moments n=1 (s2, A)', mom('all'), ALIGN),
           ('pair moments n=1, charged', mom('charged'), ALIGN)]
    # the n = 1 spectrum sums to one per jet: one bin is dropped
    for power, drop in (('1', 0), ('0.5', None), ('2', None)):
        for st in ('all', 'charged'):
            out.append(('E2C n=%s %s: spectrum' % (power, st), spectrum(p, power, st, align=False, drop=drop), RHO00))
            out.append(('E2C n=%s %s: spectrum + alignment' % (power, st), spectrum(p, power, st, drop=drop), ALIGN))
    out.append(('one-point nominal + E2C n=1 spectrum', np.vstack([one('E3d', rec.EVEN_EST),
                                                                    spectrum(p, '1', 'all', align=False, drop=0)]), even))
    out.append(('one-point nominal + declustering', np.vstack([one('E3d', rec.EVEN_EST), dec('all')]), even))
    return out + truthSets(d)


def harmonics(th, ph):
    """The five even l = 2 harmonics of the decay angles (P2, sin^2 cos/sin 2phi, sin 2theta cos/sin phi)."""
    s2 = np.sin(th) ** 2
    return np.array([1.5 * np.cos(th) ** 2 - 0.5, s2 * np.cos(2 * ph), s2 * np.sin(2 * ph),
                     np.sin(2 * th) * np.cos(ph), np.sin(2 * th) * np.sin(ph)])


def truthSets(d):
    """'Estimator sets' made of the true angles' harmonics, fitted with the response like any set: the shift of the
    hard-process one is the selection effect in the units of the estimator shifts (acceptance-corrected), that of the
    level-ii one the truth after the shower in those units. Left out of the stability summary."""
    out = [('truth set: hard-process harmonics', harmonics(d['thetaStar'], d['phiStar']), tuple(polar.EVEN))]
    if 'thetaStar_shower' in d:
        out.append(('truth set: shower harmonics', harmonics(d['thetaStar_shower'], d['phiStar_shower']),
                    tuple(polar.EVEN)))
    return out


def baseSelection(d):
    """W jets away from the b quark in the pT range of the measurement."""
    return d['matched'] & (d['dRb'] > 0.8) & (d['V_pt'] >= rec.PT_RANGE[0]) & (d['V_pt'] < rec.PT_RANGE[1]) & \
        (np.abs(d['V_eta']) < 2.4)


# the columns of the jet-level kinds that sets() and the callers of loadSet read (records.setColumns)
COLUMNS = ('E3d__*', 'E3dch__*', 'decl2__*', 'matched', 'pMinus')
KEEP = ('event', 'jetIdx', 'w', 'lheRow', 'thetaStar', 'phiStar', 'thetaStar_shower', 'phiStar_shower', 'pMinus',
        'matched', 'dRb', 'V_pt', 'V_eta', 'tt_lheId')


def loadSet(sample, lheChunks=None, keepIds=None):
    """The W jets of baseSelection with the hard-process truth (only the columns sets() and the callers read), and
    their pair records (None when the sample has none); lheChunks (lo, hi): only the rows of LHE chunks lo..hi;
    keepIds: only the rows of these LHE ids."""
    rec.setColumns(COLUMNS)
    try:
        d = rec.withVariantsOne(sample, hp=True)
    finally:
        rec.setColumns(None)
    k = baseSelection(d)
    if lheChunks is not None:
        chunk = rec.readNpz(sample + '_lhe.npz', ['lheChunk'])['lheChunk'][d['lheRow']]
        k &= (chunk >= lheChunks[0]) & (chunk <= lheChunks[1])
    if keepIds is not None:
        k &= np.isin(d['tt_lheId'], keepIds)
    d = {c: v[k] for c, v in d.items() if c in KEEP or '__' in c}
    if not rec.exists(sample + '_pairs.npz'):
        return d, None
    return joinPairs(d, sample)


BIN_VARS = ('hp_pt', 'hp_absy', 'hp_mtt')


def lheBinValues(sample, var):
    """The LHE `var` per row of the sample's LHE record: pT or |y| of the hadronic W, or m(tt) (BIN_VARS)."""
    parts = ('th', 'tl') if var == 'hp_mtt' else ('Wh',)
    lhe = rec.readNpz(sample + '_lhe.npz', ['%s_%s' % (p, c) for p in parts for c in ('E', 'px', 'py', 'pz')])
    if var == 'hp_pt':
        return kinematics.ptEtaPhiM(lheTruth.p4(lhe, 'Wh'))[0]
    if var == 'hp_absy':
        return np.abs(kinematics.rapidity(lheTruth.p4(lhe, 'Wh')))
    return kinematics.mass(lheTruth.p4(lhe, 'th') + lheTruth.p4(lhe, 'tl'))


def binsOf(sample, d, spec, rho=True):
    """[(key prefix, mask of the rows of d, r_gen)] of each bin [E_i, E_i+1) of the LHE variable of spec = (VAR, E0,
    E1, ...) and of the whole range [E0, E_last); r_gen (rho=True) is the production rho of the LHE events of the bin
    in PT_RANGE with |eta| < 2.4, both charges averaged (as records.halves). spec None: the whole PT_RANGE, prefix ''.
    Edges that are not strictly increasing (overlapping bins) are refused."""
    if spec is None:
        return [('', np.ones(len(d['w']), bool), rec.halves(nominal=[sample])[0] if rho else None)]
    var, edges = spec[0], [float(x) for x in spec[1:]]
    if var not in BIN_VARS or len(edges) < 2 or np.any(np.diff(edges) <= 0):
        raise ValueError('bins: VAR one of %s and strictly increasing edges, got %s' % (BIN_VARS, spec))
    if not np.allclose(lheBinValues(sample, 'hp_pt')[d['lheRow']], d['V_pt'], rtol=1e-6):
        raise ValueError(sample + ': lheRow does not name the rows of the LHE record')
    x = lheBinValues(sample, var)
    w = rec.readNpz(sample + '_lhe.npz', ['weight'])['weight']
    out = []
    # with one bin the whole range is that bin (one key, computed once)
    for lo, hi in list(zip(edges[:-1], edges[1:])) + ([(edges[0], edges[-1])] if len(edges) > 2 else []):
        inBin = (x >= lo) & (x < hi)
        r = 0.5 * sum(rec.productionRhoHP(sample, c, weights=w * inBin) for c in (1, -1)) if rho else None
        out.append(('%s %g-%g | ' % (var, lo, hi), inBin[d['lheRow']], r))
    return out


def worstShifts(res, variations, par='rho_00', tol=0.01):
    """Per set with `par` free: the largest |shift| of `par` over `variations`, its replicas (the largest |shift| of
    each replica, the replicas sharing their counts), and per variation (|shift| - tol) / sigma; then the difference
    of each set's largest shift to the smallest one (the sets share events: sigma from the replica differences),
    the fraction of replicas in which each set has the smallest, and the bootstrap estimate of the bias of the
    minimum over sets (mean over replicas of the replica minimum, minus the observed minimum)."""
    out = {}
    for lab, r in res.items():
        if par not in r['free'] or lab.split(' | ')[-1].startswith('truth'):
            continue
        i = r['free'].index(par)
        x = np.array([r['shift'][v][par] for v in variations])
        s = np.array([r['shiftSigma'][v][par] for v in variations])
        reps = np.array([np.array(r['replicas'][v])[:, i] for v in variations])
        out[lab] = {'worst': float(np.abs(x).max()), 'worstVariation': variations[int(np.abs(x).argmax())],
                    'excess': dict(zip(variations, ((np.abs(x) - tol) / s).tolist())),
                    'worstReplicas': np.abs(reps).max(axis=0)}
    labs = list(out)
    W = np.array([out[lab]['worstReplicas'] for lab in labs])
    best = labs[int(np.argmin([out[lab]['worst'] for lab in labs]))]
    wins = np.bincount(np.argmin(W, axis=0), minlength=len(labs)) / W.shape[1]
    for j, lab in enumerate(labs):
        o = out[lab]
        o['minusBest'] = o['worst'] - out[best]['worst']
        o['minusBestSigma'] = float(np.std(o['worstReplicas'] - out[best]['worstReplicas'], ddof=1))
        o['winFraction'] = float(wins[j])
    for o in out.values():
        del o['worstReplicas']
    bias = float(W.min(axis=0).mean() - out[best]['worst'])
    return {'best': best, 'minimumBias': bias, 'sets': out}


def pullControl(res, v, nsim=20000):
    """Pulls shift / sigma of every set and free parameter for the control variation v: rms, largest |pull|, the
    effective number of independent pulls from their correlation over the replicas, and the 16-84% and 2.5-97.5%
    ranges of the rms and the probability of the largest |pull| under the null (Gaussian pulls of that correlation)."""
    pull, R = [], []
    for r in res.values():
        if v not in r['shift']:
            continue
        reps = np.array(r['replicas'][v])
        for i, f in enumerate(r['free']):
            pull.append(r['shift'][v][f] / r['shiftSigma'][v][f])
            R.append(reps[:, i])
    return nullOfPulls(np.array(pull), np.array(R), nsim)


def plantControl(res, v, base, param, delta, nsim=20000):
    """Pulls (shift[v] - shift[base] - expected) / sigma of every set (not the truth rows) that fits `param`, over its
    free parameters, for v = base reweighted to param + delta: expected delta for `param`, 0 for the others (the
    correct answer, whatever the planting mode); sigma from the replica differences. Null distribution as
    pullControl."""
    pull, R = [], []
    for r in res.values():
        if r.get('truth') or param not in r['free'] or v not in r['shift']:
            continue
        reps = np.array(r['replicas'][v]) - np.array(r['replicas'][base])
        for i, f in enumerate(r['free']):
            pull.append((r['shift'][v][f] - r['shift'][base][f] - (delta if f == param else 0)) /
                        np.std(reps[:, i], ddof=1))
            R.append(reps[:, i])
    return nullOfPulls(np.array(pull), np.array(R), nsim)


def nullOfPulls(pull, R, nsim=20000):
    """rms and largest |pull| of `pull`, and their distribution under the null: Gaussian pulls with the correlation of
    the replicas R (one row per pull)."""
    C = np.corrcoef(R)
    lam, V = np.linalg.eigh(C)
    lam = np.clip(lam, 0, None)
    sim = np.random.default_rng(1).normal(size=(nsim, len(lam))) @ (V * np.sqrt(lam)).T
    rms = np.sqrt(np.mean(sim ** 2, axis=1))
    obs = float(np.sqrt(np.mean(pull ** 2)))
    return {'values': len(pull), 'rms': obs, 'maxAbs': float(np.abs(pull).max()),
            'effective': float(lam.sum() ** 2 / (lam ** 2).sum()),
            'nullRms68': np.percentile(rms, [16, 84]).tolist(), 'nullRms95': np.percentile(rms, [2.5, 97.5]).tolist(),
            'pMaxAbs': float(np.mean(np.abs(sim).max(axis=1) >= np.abs(pull).max())),
            'pRmsAtMostObservedIfSigmaTimes': {f: float(np.mean(f * rms <= obs)) for f in (1.15, 1.3, 1.5)}}


def plantWeights(dv, r, param, delta, mode='hp'):
    """dv with its weights times W_r'/W_r of its hard-process decay angles, r' = r with the THETA parameter `param`
    + delta (rho_00: rho_++ and rho_-- each - delta/2): an injected truth whose shift every set must recover, since
    the response reweights the same way. Planted defects (mode): 'permuted', the angles of other rows (injected truth
    0); 'phi90', phi + pi/2 (a Re rho_+- plant comes back as -delta, a Re D plant as Im D)."""
    th, ph = dv['thetaStar'], dv['phiStar']
    if mode == 'permuted':
        perm = np.random.default_rng(99).permutation(len(th))
        th, ph = th[perm], ph[perm]
    elif mode == 'phi90':
        ph = ph + np.pi / 2
    r1 = polar.thetaToParams(polar.paramsToTheta(r) + delta * np.eye(8)[polar.THETA.index(param)])
    pm = dv['pMinus'] if 'pMinus' in dv else np.ones(len(th))
    return dict(dv, w=dv['w'] * polar.decayDensity(th, ph, r1, pm) / polar.decayDensity(th, ph, r, pm))


# truth rows: the even parameters of the true angles of the same rows (records.truthEven), shifted like the sets
TRUTH = (('truth: hard process, selected rows', 'thetaStar', 'phiStar'),
         ('truth: after the shower, selected rows', 'thetaStar_shower', 'phiStar_shower'))


def variants(a):
    """(label, sample, plant) of each variation and control: the sample as it is and, with --plant, reweighted; then
    the nominal reweighted by each shower weight of --weights (plant ('ps', name): the loader's column ps_<name>)."""
    out = [('%s@%s' % (a.sample, nm), a.sample, ('ps', nm)) for nm in getattr(a, 'weights', None) or []]
    for v in a.variations + a.controls:
        out.append((v, v, None))
        if a.plant is None:
            continue
        for par in a.plant_params:
            for mode in a.plant_modes:
                out.append(('%s@%s%+g%s' % (v, par, a.plant, '' if mode == 'hp' else '_' + mode), v,
                            (par, a.plant, mode)))
    return out


def commonEvents(nominal, sample):
    """LHE ids of the l+jets events (tt rows) present in both samples, and the counts of those present in one only
    (plan 4.5, lost events: dropped from both)."""
    a, b = (rec.readNpz(s + '_tt.npz', ['event', 'lheId'])['lheId'] for s in (nominal, sample))
    kn, _, c = showerio.commonEvents(a, b)
    return a[kn], {'nominalOnly': c['onlyNominal'], 'variationOnly': c['onlyVariation'], 'common': c['common']}


def baseSelections(d):
    """The default selection of compute: baseSelection, unlabelled, every set."""
    return [('', baseSelection(d), None)]


def compute(a, load=loadSet, select=baseSelections, setsOf=sets):
    """Precision table and the shifts of the variations of a.sample (the JSON record of main), per selection and bin
    of a.bins (binsOf; keys '[<selection> | ]<bin> | <set>'). load(sample, lheChunks, keepIds) -> (d, p); select(d) ->
    [(label, mask, set patterns or None)], the same labels for every sample; setsOf(d, p) -> [(label, g, free)]."""
    keep = np.load(a.keep_ids)['lheId'] if a.keep_ids else None
    d, p = load(a.sample, a.lhe_chunks, keep)
    bins = binsOf(a.sample, d, a.bins)
    allSets = selectSets(setsOf(d, p), a.sets)
    sels = select(d)
    res, nom = {}, {}
    res['_reference'] = {}
    for (sl, ks, pats), (prefix, kb, rA) in ((x, b) for x in sels for b in bins):
        nomSets = selectSets(allSets, pats)
        prefix = (sl + ' | ' if sl else '') + prefix
        base = ks & kb
        ref = {}
        print('\n%s%s: %d candidate jets, %d W jets in the pT range' % (prefix, a.sample, len(base), base.sum()))
        print('%-40s %8s %5s | %s' % ('estimators', 'jets', 'K', '  '.join('%-16s' % x for x in polar.EVEN)))
        for lab, g, free in nomSets:
            k = base & np.all(np.isfinite(g), axis=0)
            free = list(free)
            if not ref:
                # the reference for every set: the first set fitted for the same free parameters
                for fr in FREE_SETS:
                    s = rec.projectedSigma(d, k, g[:, k], rA, rA, list(fr), rng=np.random.default_rng(17))
                    ref[fr] = dict(zip(fr, (float(x) for x in s)))
                print('%-40s %8s %5s | %s' % ('  (first set, D-type fixed)', '', '', '  '.join(
                    ('%.5f' % ref[ALIGN][x]).ljust(16) if x in ALIGN else ' ' * 16 for x in polar.EVEN)))
                print('%-40s %8s %5s | %.5f' % ('  (first set, rho_00 alone)', '', '', ref[RHO00]['rho_00']))
            s = rec.projectedSigma(d, k, g[:, k], rA, rA, free, rng=np.random.default_rng(17))
            s = dict(zip(free, (float(x) for x in s)))
            r0 = ref[tuple(free)]
            res[prefix + lab] = {'jets': int(k.sum()), 'K': int(g.shape[0]), 'free': free, 'sigma': s,
                                 'ratioSameFree': {x: s[x] / r0[x] for x in free}, 'shift': {}, 'shiftSigma': {},
                                 'replicas': {}, 'shiftVsFirst': {}, 'shiftVsFirstSigma': {}}
            res[prefix + lab].update(rGen=rA.tolist(), yieldPer100fb=float(d['w'][k].sum()))
            nom[prefix + lab] = (k, g[:, k], free)
            print('%-40s %8d %5d | %s' % (lab, k.sum(), g.shape[0], '  '.join(
                ('%.5f (%4.2f)' % (s[x], s[x] / r0[x])).ljust(16) if x in s else ' ' * 16 for x in polar.EVEN)))
        res['_reference'].update({'%s%d free' % (prefix, len(fr)): v for fr, v in ref.items()})
    nIds = len(rec.readNpz(a.sample + '_lhe.npz', ['weight'])['weight'])
    even = list(polar.EVEN)
    for prefix in ((sl + ' | ' if sl else '') + b[0] for sl, _, _ in sels for b in bins):
        for lab, _, _ in TRUTH:
            res[prefix + lab] = {'truth': True, 'free': even, 'shift': {}, 'shiftSigma': {}, 'replicas': {},
                                 'shiftVsFirst': {}, 'shiftVsFirstSigma': {}}
    res['_events'] = {}
    loaded = (None,) * 6
    for v, sample, plant in variants(a):
        if loaded[0] != sample:
            loaded = (None,) * 6
            both, counts = commonEvents(a.sample, sample)
            dp = (d, p) if sample == a.sample else load(sample, a.lhe_chunks, keep)
            loaded = (sample,) + dp + (both, counts, rec.lheMap(sample, a.sample))
            del dp
            selsV = select(loaded[1])
            if [x[0] for x in selsV] != [x[0] for x in sels]:
                raise ValueError('%s: selections %s, nominal %s' % (sample, [x[0] for x in selsV],
                                                                     [x[0] for x in sels]))
        dv0, pv, both, counts, m = loaded[1:]
        # events present in one sample only are dropped from both (plan 4.5)
        inN, inV = np.isin(d['tt_lheId'], both), np.isin(dv0['tt_lheId'], both)
        res['_events'][v] = dict(counts, nominalRowsDropped=int((~inN).sum()), variationRowsDropped=int((~inV).sum()))
        ids = (d['lheRow'], dv0['lheRow'] if m is None else m[dv0['lheRow']])
        varSets = [(lab, gv, free, None) for lab, gv, free in selectSets(setsOf(dv0, pv), a.sets)]
        truth = [(lab, np.array([d[t], d[f]]), np.array([dv0[t], dv0[f]]), even, rec.truthEven)
                 for lab, t, f in TRUTH]
        binsV = binsOf(sample, dv0, a.bins, rho=False)
        for ((sl, ks, _), (_, ksv, _)), ((prefix, kb, rA), (_, kbv, _)) in (
                (x, b) for x in zip(sels, selsV) for b in zip(bins, binsV)):
            prefix = (sl + ' | ' if sl else '') + prefix
            if plant is None:
                dv = dv0
            elif plant[0] == 'ps':
                dv = dict(dv0, w=dv0['w'] * dv0['ps_' + plant[1]])
            else:
                dv = plantWeights(dv0, rA, *plant)
            bv = ksv & inV & kbv
            print('\nshift for %s%s (%d W jets; LHE map %s; events %s)' % (
                prefix, v, bv.sum(), 'identity' if m is None else 'permuted', res['_events'][v]))
            first = None
            for lab, gv, free, fit in varSets + [(lab, gv, free, fit) for lab, _, gv, free, fit in truth]:
                key = prefix + lab
                if key not in nom and fit is None:
                    continue
                if fit is None:
                    k, g, free = nom[key]
                    g = g[:, inN[k]]
                    k = k & inN
                else:
                    g = [t[1] for t in truth if t[0] == lab][0]
                    k = np.all(np.isfinite(g), axis=0) & inN & kb & ks
                    g = g[:, k]
                kv = bv & np.all(np.isfinite(gv), axis=0)
                # one seed for every call: every set and variation sees the same counts per LHE event; the response
                # is resampled with them (its noise enters a large shift, e.g. a plant, at first order)
                sh, er, reps = rec.shiftWithError(d, k, g, rA, dv, kv, gv[:, kv], free=free, nboot=a.nboot,
                                                  rng=np.random.default_rng(23), ids=ids, nIds=nIds, fit=fit,
                                                  resampleResponse=fit is None)
                if first is None:
                    first = (dict(zip(free, sh)), dict(zip(free, reps.T)))
                # against the first (nominal one-point) set: the difference of the shifts and its uncertainty
                res[key]['shiftVsFirst'][v] = {x: float(sh[i] - first[0][x]) for i, x in enumerate(free)
                                               if x in first[0]}
                res[key]['shiftVsFirstSigma'][v] = {x: float(np.std(reps[:, i] - first[1][x], ddof=1))
                                                    for i, x in enumerate(free) if x in first[0]}
                sh, er = dict(zip(free, (float(x) for x in sh))), dict(zip(free, (float(x) for x in er)))
                res[key]['shift'][v], res[key]['shiftSigma'][v], res[key]['replicas'][v] = sh, er, reps.tolist()
                print('%-40s %8d       | %s' % (lab, kv.sum(), '  '.join(
                    ('%+.4f +- %.4f' % (sh[x], er[x])).ljust(18) if x in sh else ' ' * 18 for x in polar.EVEN)))
        del dv, dv0, pv, varSets
    return res


def selectSets(allSets, patterns):
    """The sets whose label matches one of the fnmatch patterns (None: all)."""
    return allSets if not patterns else [s for s in allSets if any(fnmatch.fnmatchcase(s[0], q) for q in patterns)]


def combine(files):
    """One record from the --out files of runs of the same sample with other variations: their shifts merged."""
    res = None
    for fn in files:
        with open(fn) as f:
            r = json.load(f)
        if res is None:
            res = r
            continue
        for lab, x in r.items():
            if lab == '_events':
                res.setdefault(lab, {}).update(x)
            if lab.startswith('_'):
                continue
            for key in ('shift', 'shiftSigma', 'replicas', 'shiftVsFirst', 'shiftVsFirstSigma'):
                res[lab][key].update(x[key])
    return res


def main(load=loadSet, select=baseSelections, setsOf=sets):
    """The command line; load, select, setsOf as compute (other studies' loaders, selections and sets)."""
    ap = argparse.ArgumentParser()
    ap.add_argument('sample', nargs='?')
    ap.add_argument('--variations', nargs='+', default=[])
    ap.add_argument('--controls', nargs='+', default=[], help='variations without a physics change (null tests)')
    ap.add_argument('--nboot', type=int, default=50)
    ap.add_argument('--tol', type=float, default=0.01, help='stability target of the rho_00 shift')
    ap.add_argument('--combine', nargs='+', help='--out files of earlier runs: only the summary, from their shifts')
    ap.add_argument('--out')
    ap.add_argument('--lhe-chunks', nargs=2, type=int, metavar=('LO', 'HI'),
                    help='only the rows of LHE chunks LO..HI, in every sample')
    ap.add_argument('--keep-ids', help='npz with lheId: only the rows of these LHE events, in every sample')
    ap.add_argument('--bins', nargs='+', metavar='VAR E0 E1', help='per bin of the LHE VAR (%s) and the whole '
                    'range [E0, E_last) (binsOf)' % ', '.join(BIN_VARS))
    ap.add_argument('--sets', nargs='+', help='only the estimator sets whose label matches one of these fnmatch '
                    'patterns')
    ap.add_argument('--weights', nargs='+', default=[], help='also the nominal reweighted by these shower weights '
                    '(names of psWeightNames; needs a loader that provides ps_<name>)')
    ap.add_argument('--plant', type=float, help='also each variation reweighted to parameter + PLANT (plantWeights)')
    ap.add_argument('--plant-params', nargs='+', default=['rho_00'], choices=polar.EVEN)
    ap.add_argument('--plant-modes', nargs='+', default=['hp'], choices=('hp', 'permuted', 'phi90'),
                    help='hp: the injected truth; permuted, phi90: planted defects of it (plantWeights)')
    a = ap.parse_args()
    res = combine(a.combine) if a.combine else compute(a, load, select, setsOf)
    sets_ = {lab: r for lab, r in res.items() if not lab.startswith('_')}
    summary = {}
    if a.variations:
        w = worstShifts(sets_, a.variations, tol=a.tol)
        summary['worst'] = w
        print('\nrho_00 over %s: largest |shift|, (|shift| - %.3f) / sigma per variation, difference to the set with '
              'the smallest largest shift (%s)' % (', '.join(a.variations), a.tol, w['best']))
        for lab, o in w['sets'].items():
            print('%-40s %.4f %-26s | %s | %+.4f +- %.4f  wins %.2f' % (
                lab, o['worst'], o['worstVariation'], '  '.join('%+5.1f' % o['excess'][v] for v in a.variations),
                o['minusBest'], o['minusBestSigma'], o['winFraction']))
        print('bootstrap bias of the minimum over sets: %+.4f' % w['minimumBias'])
    for v in a.controls:
        c = pullControl(sets_, v)
        summary['control ' + v] = c
        print('\ncontrol %s: %d pulls, rms %.3f (null 68%% [%.2f, %.2f], 95%% [%.2f, %.2f]; %.1f effective), largest '
              '|pull| %.2f (null p %.2f); P(rms <= observed) if sigma is 1.15, 1.3, 1.5 times the quoted: %s' % (
                  v, c['values'], c['rms'], *c['nullRms68'], *c['nullRms95'], c['effective'], c['maxAbs'],
                  c['pMaxAbs'], ', '.join('%.2f' % x for x in c['pRmsAtMostObservedIfSigmaTimes'].values())))
    for v, sample, plant in ([] if a.combine else variants(a)):
        if plant is None or plant[0] == 'ps':
            continue
        c = plantControl(sets_, v, sample, *plant[:2])
        summary['plant ' + v] = c
        print('plant %-36s %d pulls against the injected truth, rms %.2f (null 95%% [%.2f, %.2f]), largest |pull| '
              '%.1f (null p %.3f)' % (v, c['values'], c['rms'], *c['nullRms95'], c['maxAbs'], c['pMaxAbs']))
    res['_summary'] = summary
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(res, f)


if __name__ == '__main__':
    main()
