"""Benchmark of the pair correlators and the declustering estimators (plan WP3a) against the one-point estimators:
the projected statistical precision of the even density-matrix parameters per estimator set, for the candidate jets
of the generator-level selection of one showered sample, with the response from the hard-process decay angles.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Inputs: the records <sample>_{jets,variants,wide,tt,lhe,pairs}.npz and _meta.json (records.py; VPOL_EOS to read them
from EOS); a sample without pair records gives the one-point and two-subjet rows only.
Usage: python3 pairBenchmark.py <sample> [--variations <sample> ...] [--controls <sample> ...] [--nboot N]
[--tol T] [--out benchmark.json]; or, for the summary of runs with one variation each (the same --nboot: their
replicas share the counts), python3 pairBenchmark.py --combine <out.json> ... --variations ... --controls ...
Output: a table on stdout (sigma per 100 fb^-1 and its ratio to the nominal one-point set fitted for the same free
parameters); with --variations, for each variation sample (showered from the same LHE events) the shift of the
parameters fitted to its estimator means with the response of <sample>, minus the same fit of <sample> itself, with
its statistical uncertainty (records.shiftWithError, events paired by LHE event through records.lheMap, nboot
replicas whose counts every set and variation shares); then, for rho_00 over the variations that are not
--controls, each set's largest |shift|, the significance of its excess over T per variation, and the difference of
the largest shifts to the set with the smallest one with its uncertainty from the replicas; for the --controls
(variations without a physics change) the pull statistics with their null range from the correlation of the
replicas. With --out, the same numbers as JSON with the replicas, and the difference of each set's shift to that of
the first set with its uncertainty (the sets share events).
"""
import argparse
import json

import numpy as np

import records as rec
from bvana import polar

EXACT_EST = ('P2x', 'cos2phi', 'sin2phi', 'sDx_cos', 'sDx_sin', 'Dx_cos', 'Dx_sin')
DECL_EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
ALIGN = ('rho_00', 'Re_rho_pm', 'Im_rho_pm')     # what a pair correlator can constrain (the D-type ones fixed)
RHO00 = ('rho_00',)                              # the separation spectrum alone has no information on Im rho_+-
FREE_SETS = (tuple(polar.EVEN), ALIGN, RHO00)


def joinPairs(d, pairs):
    """(d, p): the jets of d that have pair records and the rows of the pair records for them (matched on event and
    jetIdx). A production with chunks left out has pair records for fewer jets."""
    key = pairs['event'].astype(np.int64) * 2 + pairs['jetIdx']
    if np.any(np.diff(key) <= 0):
        raise ValueError('pair records not in ascending (event, jetIdx) order')
    want = d['event'].astype(np.int64) * 2 + d['jetIdx']
    pos = np.minimum(np.searchsorted(key, want), len(key) - 1)
    has = key[pos] == want
    if not has.all():
        print('%d of %d jets without pair records: left out' % ((~has).sum(), len(has)))
        d = {k: v[has] for k, v in d.items()}
    return d, {k: v[pos[has]] for k, v in pairs.items() if k not in ('event', 'jetIdx')}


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
        return out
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
    return out


def loadSet(sample):
    """Candidate jets with the hard-process truth, and their pair records (None when the sample has none)."""
    d = rec.withVariantsOne(sample, hp=True)
    if not rec.exists(sample + '_pairs.npz'):
        return d, None
    return joinPairs(d, rec.load(sample, 'pairs', weighted=False))


def baseSelection(d):
    """W jets away from the b quark in the pT range of the measurement."""
    return d['matched'] & (d['dRb'] > 0.8) & (d['V_pt'] >= rec.PT_RANGE[0]) & (d['V_pt'] < rec.PT_RANGE[1]) & \
        (np.abs(d['V_eta']) < 2.4)


def worstShifts(res, variations, par='rho_00', tol=0.01):
    """Per set with `par` free: the largest |shift| of `par` over `variations`, its replicas (the largest |shift| of
    each replica, the replicas sharing their counts), and per variation (|shift| - tol) / sigma; then the difference
    of each set's largest shift to the smallest one (the sets share events: sigma from the replica differences),
    the fraction of replicas in which each set has the smallest, and the bootstrap estimate of the bias of the
    minimum over sets (mean over replicas of the replica minimum, minus the observed minimum)."""
    out = {}
    for lab, r in res.items():
        if par not in r['free']:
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
    pull, R = np.array(pull), np.array(R)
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


def compute(a):
    """Precision table and the shifts of the variations of a.sample (the JSON record of main)."""
    d, p = loadSet(a.sample)
    rA, rB = rec.halves(nominal=[a.sample])
    base = baseSelection(d)
    res, ref, nom = {}, {}, {}
    print('%s: %d candidate jets, %d W jets in the pT range' % (a.sample, len(base), base.sum()))
    print('%-40s %8s %5s | %s' % ('estimators', 'jets', 'K', '  '.join('%-16s' % x for x in polar.EVEN)))
    for lab, g, free in sets(d, p):
        k = base & np.all(np.isfinite(g), axis=0)
        free = list(free)
        if not ref:
            # the reference for every set: the first set fitted for the same free parameters
            for fr in FREE_SETS:
                s = rec.projectedSigma(d, k, g[:, k], rA, rB, list(fr), rng=np.random.default_rng(17))
                ref[fr] = dict(zip(fr, (float(x) for x in s)))
            print('%-40s %8s %5s | %s' % ('  (first set, D-type fixed)', '', '', '  '.join(
                ('%.5f' % ref[ALIGN][x]).ljust(16) if x in ALIGN else ' ' * 16 for x in polar.EVEN)))
            print('%-40s %8s %5s | %.5f' % ('  (first set, rho_00 alone)', '', '', ref[RHO00]['rho_00']))
        s = rec.projectedSigma(d, k, g[:, k], rA, rB, free, rng=np.random.default_rng(17))
        s = dict(zip(free, (float(x) for x in s)))
        r0 = ref[tuple(free)]
        res[lab] = {'jets': int(k.sum()), 'K': int(g.shape[0]), 'free': free, 'sigma': s,
                    'ratioSameFree': {x: s[x] / r0[x] for x in free}, 'shift': {}, 'shiftSigma': {}, 'replicas': {},
                    'shiftVsFirst': {}, 'shiftVsFirstSigma': {}}
        nom[lab] = (k, g[:, k], free)
        print('%-40s %8d %5d | %s' % (lab, k.sum(), g.shape[0], '  '.join(
            ('%.5f (%4.2f)' % (s[x], s[x] / r0[x])).ljust(16) if x in s else ' ' * 16 for x in polar.EVEN)))
    res['_reference'] = {'%d free' % len(fr): v for fr, v in ref.items()}
    nIds = len(rec.readNpz(a.sample + '_lhe.npz', ['weight'])['weight'])
    for v in a.variations + a.controls:
        dv, pv = loadSet(v)
        m = rec.lheMap(v, a.sample)
        ids = (d['lheRow'], dv['lheRow'] if m is None else m[dv['lheRow']])
        bv = baseSelection(dv)
        print('\nshift for %s (%d W jets; LHE map %s)' % (v, bv.sum(), 'identity' if m is None else 'permuted'))
        first = None
        for lab, gv, free in sets(dv, pv):
            if lab not in nom:
                continue
            k, g, free = nom[lab]
            kv = bv & np.all(np.isfinite(gv), axis=0)
            # one seed for every call: every set and variation sees the same counts per LHE event
            sh, er, reps = rec.shiftWithError(d, k, g, rA, dv, kv, gv[:, kv], free=free, nboot=a.nboot,
                                              rng=np.random.default_rng(23), ids=ids, nIds=nIds)
            if first is None:
                first = (dict(zip(free, sh)), dict(zip(free, reps.T)))
            # against the first (nominal one-point) set: the difference of the shifts and its uncertainty
            res[lab]['shiftVsFirst'][v] = {x: float(sh[i] - first[0][x]) for i, x in enumerate(free)}
            res[lab]['shiftVsFirstSigma'][v] = {x: float(np.std(reps[:, i] - first[1][x], ddof=1))
                                                for i, x in enumerate(free)}
            sh, er = dict(zip(free, (float(x) for x in sh))), dict(zip(free, (float(x) for x in er)))
            res[lab]['shift'][v], res[lab]['shiftSigma'][v], res[lab]['replicas'][v] = sh, er, reps.tolist()
            print('%-40s %8d       | %s' % (lab, kv.sum(), '  '.join(
                ('%+.4f +- %.4f' % (sh[x], er[x])).ljust(18) if x in sh else ' ' * 18 for x in polar.EVEN)))
        del dv, pv
    return res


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
            if lab.startswith('_'):
                continue
            for key in ('shift', 'shiftSigma', 'replicas', 'shiftVsFirst', 'shiftVsFirstSigma'):
                res[lab][key].update(x[key])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sample', nargs='?')
    ap.add_argument('--variations', nargs='+', default=[])
    ap.add_argument('--controls', nargs='+', default=[], help='variations without a physics change (null tests)')
    ap.add_argument('--nboot', type=int, default=50)
    ap.add_argument('--tol', type=float, default=0.01, help='stability target of the rho_00 shift')
    ap.add_argument('--combine', nargs='+', help='--out files of earlier runs: only the summary, from their shifts')
    ap.add_argument('--out')
    a = ap.parse_args()
    res = combine(a.combine) if a.combine else compute(a)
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
    res['_summary'] = summary
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(res, f)


if __name__ == '__main__':
    main()
