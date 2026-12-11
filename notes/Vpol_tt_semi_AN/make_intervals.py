"""Confidence and credible intervals for the hadronic-W density matrix within the physical region (bvana.intervals), per
W charge, at generator level with the selection of make_precision.py (hard-process truth, W pT 200-450 GeV, |eta| < 2.4,
soft-drop mass window) and the expected yield per ttcommon.LUMI.

Configurations: the five even parameters from the seven energy-flow E1C estimators (odd fixed), and all eight from the
energy- and charge-flow (kappa 0.5) estimators. For each:
- the Gaussian sigma of make_precision (debiased information; inf where unconstrained), for comparison;
- expected frequentist intervals (68.27%, 95%): profile likelihood ratio in the physical region with a Neyman
  construction (bvana.intervals; interval ends interpolated between grid values); the toys draw pseudo-data from the
  response of all events and fit each with a Poisson replica of it, so the template noise widens the critical values;
  the 'observed' value is the Asimov dataset (the expected means at the generated rho), with nuisances profiled at it;
- Bayesian central credible intervals (flat prior on the physical region; likelihood covariance = data + template
  covariance at the generated rho), on the Asimov dataset and on pseudo-experiments for their coverage;
- the physical range of each parameter.
The Gaussian sigma of the table is the debiased one of make_precision (inf where unconstrained); the grid is sized
with the total sigma including the template covariance (projected at the generated rho).

Environment: coffea container or mambaforge dev (scipy; PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this
directory>); run on condor (submit_an.py), one job per (charge, configuration, parameter) for the frequentist part
and one per (charge, configuration) for the Bayesian part:
    python3 make_intervals.py --ch plus|minus --conf Even|All --part fc --poi rho_00 [--points I ...] [--toys N] [samples...]
    python3 make_intervals.py --ch plus|minus --conf Even|All --part bayes [--pe N] [samples...]
    python3 make_intervals.py --ch plus|minus --conf Even|All --part coverage --poi P [--pe N] [--offset K] [samples...]
    python3 make_intervals.py --combine          (locally, from the diag files returned by the jobs)
Inputs: records of the samples (make_precision; default the 4M-event nominal). Outputs: diag_intervals_<ch>_<conf>_
fc_<poi>.npz and diag_intervals_<ch>_<conf>_bayes.npz (jobs); intervals_table.tex, numbers_intervals.tex (combine).
"""
import argparse
import os

import numpy as np

import anNumbers
import make_precision as mp
import records as rec
import ttcommon as tc
from bvana import intervals, polar

NAMES = dict(zip(polar.THETA, ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$',
                               '$\\Delta$', '$\\Re S$', '$\\Im S$']))
TAGS = dict(zip(polar.THETA, ['RhoZero', 'RePM', 'ImPM', 'ReD', 'ImD', 'Delta', 'ReS', 'ImS']))
NGRID = 21
NREP = 300
COLUMNS = mp.COLUMNS          # record columns of data(), a subset of make_precision's (records.setColumns)


def stage(what, t0=[]):
    """Progress line with the CPU time since the first call (where a slow job spends its time)."""
    import time
    t0.append(time.process_time())
    print('[%7.0f s] %s' % (t0[-1] - t0[0], what), flush=True)


def gridFor(poi, t0, sigma):
    lo, hi = intervals.physicalRange(poi)
    c = t0[polar.THETA.index(poi)]
    s = sigma if np.isfinite(sigma) else (hi - lo)
    return np.linspace(max(lo, c - 4 * s), min(hi, c + 4 * s), NGRID)


def setup(g, th, ph, w, r0, free, rng):
    """One template set: the response of all events (the best estimate of the truth, from which the toys draw their
    data), its Poisson replicas (the fits of the toys: the template noise about it), the covariance of the means at the
    data yield and the template covariance at the generated rho; the likelihood covariance is their sum."""
    t0 = polar.paramsToTheta(r0)
    one = np.ones(len(th))
    resp = polar.responseMatrix(g, th, ph, one, r0, w)
    reps = polar.responseReplicas(g, th, ph, one, r0, w, nboot=NREP, rng=rng)
    cData = mp.covOfMeans(g, w)
    cTempl = intervals.templateCovariance(g, th, ph, one, r0, t0, w)
    fixed = {p: t0[polar.THETA.index(p)] for p in polar.THETA if p not in free}
    sGauss = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t0, cData, free))
    sTot = np.sqrt(np.diag(polar.projectedCov(resp, t0, cData + cTempl, free)))
    return dict(t0=t0, fixed=fixed, sGauss=dict(zip(free, sGauss)), sTot=dict(zip(free, sTot)), cData=cData,
                cTempl=cTempl, reps=reps, model=intervals.Model(resp, cData + cTempl),
                toyModels=[intervals.Model(r, cData + cTempl) for r in reps], asimov=resp.mean(t0))


def frequentist(S, poi, nToys, rng, points=None, values=None):
    """Neyman construction for one parameter: grid of +-4 total sigma (clipped to the physical range) about the
    generated value, observed q on the Asimov data, toy q per grid value (profiled nuisances at that value); with
    `points` (grid indices) the toys of the other values are nan (one job per value, merged by combine); `values`
    replaces the grid (extra values, e.g. near a physical wall inside a grid step)."""
    import time
    model, fixed = S['model'], S['fixed']
    grid = np.asarray(values, dtype=float) if values is not None else gridFor(poi, S['t0'], S['sTot'][poi])
    qObs, tBest = model.profileQ(S['asimov'], poi, grid, fixed)
    stage('observed q on the Asimov data; fits %s' % dict(intervals.STATS))
    toyQ = []
    for i, v in enumerate(grid):
        if points is not None and i not in points:
            toyQ.append(np.full(nToys, np.nan))
            continue
        start = time.time()
        try:
            tv = model.fit(S['asimov'], dict(fixed, **{poi: v}), starts=[tBest])[0]
        except RuntimeError:                   # no physical fit at this value: the value is left untested
            toyQ.append(np.full(nToys, np.nan))
            continue
        stage('%s grid %d/%d: fit at the value; fits %s' % (poi, i + 1, len(grid), dict(intervals.STATS)))
        toyQ.append(intervals.profileToys(model, S['toyModels'], tv, poi, v, nToys, rng, S['cData'], fixed))
        print('%s grid %d/%d: %.1f s for %d toys; fits %s' % (poi, i + 1, len(grid), time.time() - start, nToys,
                                                               dict(intervals.STATS)), flush=True)
    done = range(len(grid)) if points is None else points
    return {'grid': grid, 'qObs': qObs, 'toyQ': np.array(toyQ), 'points': np.array(sorted(done), dtype=int)}


def coverage(S, poi, nPE, rng, offset):
    """Test of the Neyman construction (grid, interpolation, hull): nPE pseudo-experiments at the true value vTrue =
    generated value + offset grid steps (nuisances profiled there on the Asimov data), drawn and fitted exactly as the
    grid toys (data covariance about the response of all events; each fitted with the next template replica), with
    q(v) on the whole grid. combine builds each pseudo-experiment's interval with the toys of the fc files and counts
    those containing vTrue. The pseudo-data and the toys share one truth, so the template-vs-pool offset (tested by the
    closure of make_methods.py) does not enter."""
    model, fixed = S['model'], S['fixed']
    grid = gridFor(poi, S['t0'], S['sTot'][poi])
    vTrue = S['t0'][polar.THETA.index(poi)] + offset * (grid[1] - grid[0])
    tv = model.fit(S['asimov'], dict(fixed, **{poi: vTrue}))[0]
    mu = model.resp.mean(tv)
    Lc = np.linalg.cholesky(S['cData'])
    q = np.full((nPE, len(grid)), np.nan)
    for k in range(nPE):
        m = S['toyModels'][k % len(S['toyModels'])]
        try:
            q[k] = m.profileQ(mu + Lc @ rng.normal(size=len(mu)), poi, grid, fixed)[0]
        except RuntimeError:                   # the unconstrained fit failed: the pseudo-experiment is left out
            pass
    return {'grid': grid, 'vTrue': np.array(vTrue), 'q': q}


def bayesian(S, free, nPE, rng):
    """Credible intervals on the Asimov data and their coverage over nPE pseudo-experiments."""
    t0, fixed = S['t0'], S['fixed']
    post = _posterior(S['model'], S['asimov'], free, fixed, t0, rng)
    out = {}
    for p in free:
        for cl in (0.6827, 0.95):
            out['bayes_%s_%g' % (p, cl)] = np.array(intervals.credibleInterval(post[:, polar.THETA.index(p)], cl))
    Lc = np.linalg.cholesky(S['cData'])
    cover = {p: [] for p in free}
    for k in range(nPE):
        gbar = S['asimov'] + Lc @ rng.normal(size=len(S['asimov']))
        m = S['toyModels'][k % len(S['toyModels'])]
        smp = _posterior(m, gbar, free, fixed, t0, rng, n=4000)
        for p in free:
            lo, hi = intervals.credibleInterval(smp[:, polar.THETA.index(p)], 0.6827)
            cover[p].append(lo <= t0[polar.THETA.index(p)] <= hi)
    for p in free:
        out['cover_' + p] = np.array(cover[p], dtype=float)
    return out


def _posterior(model, gbar, free, fixed, t0, rng, n=20000):
    return intervals.posteriorSample(model, gbar, n, rng, start=model.fit(gbar, fixed)[0], fixed=fixed)


CONFS = {'Even': polar.EVEN, 'All': polar.THETA}


def data(samples, ch):
    mp.TEMPLATES = samples
    d = mp.load()
    E = rec.cols(d, 'E3d', rec.EVEN_EST, slice(None))
    Q = rec.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))
    ok = np.all(np.isfinite(E), axis=0) & np.all(np.isfinite(Q), axis=0)
    sgn = 1 if ch == 'plus' else -1
    k = ok & (np.sign(d['V_id']) == sgn)
    r0 = np.mean([tc.productionRhoHP(s, sgn) for s in samples], axis=0)
    return {'Even': E[:, k], 'All': np.vstack([E[:, k], Q[:, k]])}, d['thetaStar'][k], d['phiStar'][k], d['w'][k], r0


def loadFC(ch, conf, p):
    """The fc diag file of one parameter or the merge of its per-point files (_p<i>: the grid indices listed in
    their 'points'; every grid index must be covered), with its extra-value files (_x<value>: all their values), sorted by
    value; None if neither exists."""
    import glob
    f = 'diag_intervals_%s_%s_fc_%s.npz' % (ch, conf, p)
    parts = [f] if os.path.exists(f) else sorted(glob.glob(f[:-4] + '_p*.npz'))
    if not parts:
        return None
    files = [dict(np.load(q)) for q in parts]
    for q, P in zip(parts, files):
        if 'points' not in P:                        # files written before 'points' was saved
            P['points'] = np.arange(len(P['grid'])) if q == f else np.array([int(q.rsplit('_p', 1)[1][:-4])])
    have = set().union(*(set(P['points'].tolist()) for P in files))
    missing = sorted(set(range(len(files[0]['grid']))) - have)
    if missing:
        raise SystemExit('make_intervals: no per-point file for grid indices %s of %s' % (missing, f))
    extra = [dict(np.load(q)) for q in sorted(glob.glob(f[:-4] + '_x*.npz'))]
    rows = {}
    for P in files + extra:
        for i in P['points']:
            rows[float(P['grid'][i])] = (float(P['qObs'][i]), P['toyQ'][i])
    grid = np.array(sorted(rows))
    F = {'grid': grid, 'qObs': np.array([rows[v][0] for v in grid]), 'toyQ': np.array([rows[v][1] for v in grid]),
         'sTot': files[0]['sTot'],
         'sGauss': np.array(np.mean([float(P['sGauss']) for P in files + extra]))}   # each job's own replicas
    return F


def combine(chs=('plus', 'minus')):
    """Table and macros from the diag_intervals_<ch>_<conf>_<part>.npz files of the jobs."""
    nPE, errs, nToys, lowest = [], [], [], None
    import glob
    numbers, rows = {}, []
    for ch in chs:
        for conf, free in CONFS.items():
            B = dict(np.load('diag_intervals_%s_%s_bayes.npz' % (ch, conf)))
            for p in free:
                F = loadFC(ch, conf, p)
                if F is None:
                    continue
                n68 = intervals.neymanInterval(F['grid'], F['qObs'], F['toyQ'], 0.6827)
                n95 = intervals.neymanInterval(F['grid'], F['qObs'], F['toyQ'], 0.95)
                fc68, fc95 = n68[:2], n95[:2]
                if n68[3] or n95[3]:
                    print('make_intervals: %s %s %s reaches the grid edge' % (ch, conf, p))
                b68 = B['bayes_%s_0.6827' % p]
                cov = B['cover_' + p]
                c, ec = cov.mean(), np.sqrt(cov.mean() * (1 - cov.mean()) / len(cov))
                s = float(F['sGauss'])
                lo, hi = intervals.physicalRange(p)
                fcCov = '--'
                cfiles = sorted(glob.glob('diag_coverage_%s_%s_%s_o*.npz' % (ch, conf, p)))
                if sum(not f_.endswith('_o0.npz') for f_ in cfiles) > 1:
                    raise SystemExit('make_intervals: more than one non-zero coverage offset for %s %s %s' % (ch, conf, p))
                for cfile in cfiles:
                    C = dict(np.load(cfile))
                    if len(C['grid']) != len(F['grid']) or not np.allclose(C['grid'], F['grid']):
                        raise SystemExit('make_intervals: %s has another grid than the fc files' % cfile)
                    qs = [qk for qk in C['q'] if np.isfinite(qk).any()]
                    cover = lambda toyQ: np.mean([intervals.neymanInterval(F['grid'], qk, toyQ, 0.6827)[0] <=
                                                  float(C['vTrue']) <= intervals.neymanInterval(F['grid'], qk, toyQ,
                                                                                                0.6827)[1] for qk in qs])
                    cf, n = cover(F['toyQ']), len(qs)
                    nPE.append(n)
                    # the critical value is the 68% quantile of nT toys from the distribution the pseudo-experiments come
                    # from, so the fraction accepted at it has the spread of an order statistic, whatever the distribution
                    nT = int(np.min(np.sum(np.isfinite(F['toyQ']), axis=1)))
                    eToy = np.sqrt(0.6827 * (1 - 0.6827) / nT)
                    key = cfile.rsplit('_o', 1)[1][:-4]
                    numbers['int%s%s%sFCCover%s' % (conf, TAGS[p], ch, 'Mid' if key != '0' else '')] = '%.0f' % (100 * cf)
                    eBin = np.sqrt(cf * (1 - cf) / n)
                    numbers['int%s%s%sFCCover%sErr' % (conf, TAGS[p], ch, 'Mid' if key != '0' else '')] = \
                        '%.0f' % (100 * np.hypot(eBin, eToy))
                    errs.append(np.hypot(eBin, eToy))
                    nToys.append(nT)
                    if key == '0' and (lowest is None or cf < lowest[0]):
                        # the critical value (68% quantile of the toys) at the grid value next to the truth and the
                        # mean of its two neighbours
                        j = int(np.argmin(np.abs(F['grid'] - float(C['vTrue']))))
                        crit = lambda i: np.quantile(F['toyQ'][i][np.isfinite(F['toyQ'][i])], 0.6827)
                        nb = [crit(i) for i in (j - 1, j + 1) if 0 <= i < len(F['grid'])]
                        lowest = (cf, crit(j), np.mean(nb))
                    if key == '0':
                        fcCov = '%.0f $\\pm$ %.0f' % (100 * cf, 100 * np.hypot(eBin, eToy))
                rows.append('%s & %s & %s & [%.3f, %.3f] & [%.3f, %.3f] & %s & [%.3f, %.3f] & %.0f $\\pm$ %.0f & '
                            '[%.2f, %.2f] \\\\' % (('$W^%s$, ' % '+-'[ch == 'minus']) + (
                                'energy flow' if conf == 'Even' else 'energy + charge flow') if p == free[0] else '',
                                NAMES[p], '%.4f' % s if np.isfinite(s) else 'no inf.', fc68[0], fc68[1], fc95[0],
                                fc95[1], fcCov, b68[0], b68[1], 100 * c, 100 * ec, lo, hi))
                tag = '%s%s%s' % (conf, TAGS[p], ch)
                numbers['int%sFCHalf' % tag] = '%.4f' % ((fc68[1] - fc68[0]) / 2)
                numbers['int%sBayesHalf' % tag] = '%.4f' % ((b68[1] - b68[0]) / 2)
                numbers['int%sCover' % tag] = '%.0f' % (100 * c)
                numbers['int%sGauss' % tag] = '%.4f' % s if np.isfinite(s) else '--'
            rows.append('\\addlinespace')
    with open('intervals_table.tex', 'w') as f:
        f.write('%% Generated by make_intervals.py; do not edit.\n\\begin{tabular}{llccccccc}\n\\toprule\n')
        f.write('$W$, observables & parameter & Gaussian $\\sigma$ & FC 68\\% & FC 95\\% & FC 68\\% coverage [\\%] & '
                'Bayes 68\\% & Bayes coverage [\\%] & physical range \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    if nPE:
        numbers['intFCCoverNPE'], numbers['intFCCoverToys'] = '%d' % min(nPE), '%d' % min(nToys)
        numbers['intFCCoverErrTyp'] = '%.0f' % (100 * np.median(errs))
        numbers['intFCCoverToyErr'] = '%.1f' % (100 * np.sqrt(0.6827 * (1 - 0.6827) / min(nToys)))
        numbers['intFCCoverLowCrit'], numbers['intFCCoverLowCritNbr'] = '%.2f' % lowest[1], '%.2f' % lowest[2]
    cover = [int(v) for k, v in numbers.items() if k.endswith('Cover') and not k.endswith('FCCover')]
    numbers['intCoverMin'], numbers['intCoverMax'] = '%d' % min(cover), '%d' % max(cover)
    numbers['intCoverMean'], numbers['intCoverSpread'] = '%.1f' % np.mean(cover), '%.1f' % np.std(cover, ddof=1)
    numbers['intCoverN'] = '%d' % len(cover)
    for suffix in ('FCCover', 'FCCoverMid'):
        fcCover = [int(v) for k, v in numbers.items() if k.endswith(suffix)]
        if fcCover:
            numbers['int%sMin' % suffix], numbers['int%sMax' % suffix] = '%d' % min(fcCover), '%d' % max(fcCover)
            numbers['int%sMean' % suffix] = '%.1f' % np.mean(fcCover)
            numbers['int%sN' % suffix] = '%d' % len(fcCover)
    anNumbers.writeNumbers('numbers_intervals.tex', numbers, __file__)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('samples', nargs='*', default=['TTsemi_tmpl%d_r4' % k for k in range(10)])
    ap.add_argument('--toys', type=int, default=200)
    ap.add_argument('--pe', type=int, default=200)
    ap.add_argument('--ch', choices=('plus', 'minus'), default='plus')
    ap.add_argument('--conf', choices=tuple(CONFS), default='Even')
    ap.add_argument('--part', choices=('fc', 'bayes', 'coverage'), default='fc')
    ap.add_argument('--offset', type=float, default=0.0,
                    help='coverage: the true value in grid steps from the generated one (output _o<offset>)')
    ap.add_argument('--poi', help='fc: the parameter (polar.THETA name)')
    ap.add_argument('--points', type=int, nargs='+', help='fc: only these grid indices (output _p<first index>)')
    ap.add_argument('--values', type=float, nargs='+', help='fc: these values instead of the grid (output _x<first value>)')
    ap.add_argument('--combine', action='store_true', help='make the table from the diag files in this directory')
    a = ap.parse_args()
    if a.combine:
        return combine()
    seed = 23 + polar.THETA.index(a.poi) if a.poi else 23
    if a.part == 'coverage':                         # its own stream, independent of the fc toys and per offset
        k = 10 * a.offset
        if abs(k - round(k)) > 1e-9:
            raise SystemExit('make_intervals: --offset must be a multiple of 0.1 (one seed per offset)')
        rng = np.random.default_rng([seed, 2000, abs(int(round(k)))] + ([1] if k < 0 else []))
    else:
        rng = np.random.default_rng([seed, a.points[0]] if a.points else [
            seed, 1000 + int(round(1000 * abs(a.values[0]))), int(a.values[0] < 0)] if a.values else seed)
    rec.setColumns(COLUMNS)
    stage('start')
    G, th, ph, w, r0 = data(a.samples, a.ch)
    stage('records read')
    free = CONFS[a.conf]
    S = setup(G[a.conf], th, ph, w, r0, free, rng)
    stage('responses and replicas')
    if a.part == 'fc':
        out = frequentist(S, a.poi, a.toys, rng, a.points, a.values)
        out['sGauss'] = np.array(S['sGauss'][a.poi])
        out['sTot'] = np.array(S['sTot'][a.poi])
        tag = '_p%d' % a.points[0] if a.points else '_x%+.3f' % a.values[0] if a.values else ''
        np.savez('diag_intervals_%s_%s_fc_%s%s.npz' % (a.ch, a.conf, a.poi, tag), **out)
    elif a.part == 'coverage':
        np.savez('diag_coverage_%s_%s_%s_o%g.npz' % (a.ch, a.conf, a.poi, a.offset),
                 **coverage(S, a.poi, a.pe, rng, a.offset))
    else:
        np.savez('diag_intervals_%s_%s_bayes.npz' % (a.ch, a.conf), **bayesian(S, free, a.pe, rng))


if __name__ == '__main__':
    main()
