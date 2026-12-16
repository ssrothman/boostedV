"""Comparison of extraction methods for the hadronic-W density matrix and their closure (Section "Extraction methods"),
tt l+jets at generator level, per W charge.

Samples (independent MadGraph runs of the same unpolarized decay chain): TEMPLATES give the response, PSEUDO the
pseudo-data, TRAIN the training of the learned observables. Selection: ttcommon.genSelection (leading jet, mass window)
through ttcommon.loadHP (hard-process truth), W pT 200-450 GeV, |eta_W| < 2.4, all candidates of the selection (W jets
and others: the response contains them, the pseudo-data have the same composition).
Methods (all with the response of bvana.polar from the TEMPLATES reweighted with the hard-process decay angles, reference
= the production rho; all eight parameters free when charge observables are used, else the odd ones fixed):
  'linear moments': the seven energy-flow (E3d) and five charge-flow (kappa = 0.5) E1C observables;
  'quadratic moments': the same and the products of each charge-flow with each energy-flow observable (without the
  four sQdip x D products, which equal Qdip x sD);
  'binned (energy flow)': indicators of NBIN_P2 quantile bins of P2 hat x NBIN_Q2 bins of the azimuth of Q2 x NBIN_D bins
      of the azimuth of D (one bin left out); the moments of bin indicators have the expected precision of a Poisson
      likelihood of the bin counts with templates linear in rho;
  'learned observables': gradient-boosted regressions t_a(x) of the per-jet score w_a(Omega)/W_gen(Omega) (bvana.joint
      basis densities) on the jet features x (the observables above, kappa = 0.3 and 1 charge flows, jet pT, eta, mass,
      soft-drop mass, M2), trained on TRAIN; their moments are fitted.
Precision: debiased Fisher information at the expected yield per ttcommon.LUMI (30 template replicas); no-information
controls: the charge observables permuted across jets (odd parameters) and all observables of a jet paired with the decay
angles of another jet (all parameters).
Closure, with the pseudo-data pool PSEUDO (events independent of TEMPLATES; its size relative to the data yield,
methPoolRatio, sets the resolution of (1)):
  (1) the whole pool fitted at the production rho: fit - target in units of the data sigma, with the pool and template
      uncertainties (methPoolBias*);
  (2) the fit procedure: NTOYS Gaussian pseudo-experiments at the data yield about the TEMPLATES prediction itself, at
      targets with every even parameter shifted by a random amount in [-0.05, 0.05]; fitted with the TEMPLATES response,
      pulls with the fit sigma (must have mean 0 and width 1); fitted with a template replica, pulls with the fit and
      template sigma (the template noise);
  (3) NPSEUDO disjoint subsamples of the pool (no Gaussian assumption), chi^2 probability of their pulls; a subsample
      whose fit (or one of its template-replica fits) does not converge is left out and counted (methSubFailed).
Residual scan: the pool reweighted to rho_00, Re rho_+-, Re D shifted by s in [-0.15, 0.25]: fit - target absolute and in
units of the data sigma, with the template-replica band and the pool band (NPOOL Poisson replicas; points correlated),
and the slope of the residual against the shift with its uncertainty from the pool and template replicas (flatness).
Generalisation of the learned observables: trained on TRAIN, the precision with the response from TEMPLATES (independent
events) and the closure on PSEUDO (independent events).

Two steps:
    python3 make_methods.py --compute [--swap]   analysis: records and fits (condor with submit_an.py --lazy; quick.py)
    python3 make_methods.py                      report: tables, macros and figures from each result found (seconds)
--swap: templates and pool exchanged (result methods_swap, outputs with the suffix _swap, macro prefix methSwap instead
of meth).
Environment: coffea container (analysis/condor.py IMAGE; scikit-learn) or mambaforge dev with scikit-learn,
PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<repo>/simon-cmsplot/src:<this directory>; the report reads
no records and fits nothing.
Inputs: analysis: vpolcommon.RECORDS/<sample>_{jets,variants,tt,lhe}.npz of TEMPLATES, PSEUDO, TRAIN; report:
result_methods[_swap].json and .npz (anResults.readResult, readArrays: env VPOL_RESULTS, else anResults.RESULTS).
Outputs: analysis: result_methods[_swap].json and .npz (anResults.writeResult; contents in compute()); report:
methods_table_sigma[_swap].tex, methods_table_closure[_swap].tex, methods_table_replica[_swap].tex,
numbers_methods[_swap].tex, <figures>/methods_residuals[_swap].pdf/png, methods_residuals_abs[_swap].pdf/png,
methods_pulls[_swap].pdf/png.
"""
import argparse
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import chi2

import anNumbers
import anPaths
import anResults
import cmsplot
from bvana import intervals, joint, polar, spin
from vpolconst import EVEN_EST
# record modules load when the analysis step first uses them (reportguard.py)
rec = anResults.lazyImport('records')
tc = anResults.lazyImport('ttcommon')

# independent hard-process events in each role (TTsemi_tmpl2 repeats TTsemi_chain's MadGraph seed and is not used)
TEMPLATES = ['TTsemi_tmpl%d_r4' % k for k in range(5)]
PSEUDO = ['TTsemi_tmpl%d_r4' % k for k in range(5, 10)]
SWAP = '--swap' in sys.argv          # templates and pool exchanged (analysis step): result methods_swap
if SWAP:
    TEMPLATES, PSEUDO = PSEUDO, TEMPLATES
TRAIN = 'TTsemi_ext1'
NBOOT = 30
NPSEUDO = 20          # disjoint subsamples of the pseudo-data pool
NTOYS = 2000          # Gaussian pseudo-experiments about the template prediction, at the data yield
NPOOL = 20            # Poisson replicas of the pool (its statistical band in the residual scan)
NBIN_P2, NBIN_Q2, NBIN_D = 5, 6, 4
METHODS = ['linear moments', 'quadratic moments', 'binned (energy flow)', 'learned observables']
TAG = ['RhoZero', 'RePM', 'ImPM', 'ReD', 'ImD', 'Delta', 'ReS', 'ImS']
NAMES = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
         '$\\Im S$']
# record columns read here besides the loaders' own (records.setColumns)
COLUMNS = ['V_id', 'jet_mass', 'jet_all_M2'] + ['E3d__' + e for e in EVEN_EST] + \
    ['Qk%s__%s' % (k, e) for k in ('0.3', '0.5', '1') for e in polar.CHARGE_ESTIMATORS]


def load(samples):
    d = rec.pool([tc.loadHP(s) for s in samples])
    k = (d['hp_Wh_pt'] >= tc.PT_RANGE[0]) & (d['hp_Wh_pt'] < tc.PT_RANGE[1]) & (np.abs(d['hp_Wh_eta']) < 2.4)
    k &= np.all(np.isfinite(features(d)), axis=0)
    return {key: x[k] for key, x in d.items()}


def linear(d):
    return np.concatenate([rec.cols(d, 'E3d', rec.EVEN_EST, slice(None)),
                           rec.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))])


def quadratic(g):
    e, q = g[:7], g[7:12]
    # sQdip x D equals Qdip x sD event by event (the same factor sqrt(M1^2/M2) on either side): with both, the covariance of
    # the observables is singular
    keep = np.ones((5, 7), dtype=bool)
    keep[3:, 5:] = False
    return np.concatenate([g, (q[:, None] * e[None])[keep]])


def features(d):
    extra = [rec.cols(d, 'Qk%g' % k, polar.CHARGE_ESTIMATORS, slice(None)) for k in (0.3, 1.0)]
    kin = np.array([d['jet_pt'], d['jet_eta'], d['jet_mass'], d['jet_sdMass'], d['jet_all_M2']], dtype=float)
    return np.concatenate([linear(d)] + extra + [kin])


class Binning:
    def __init__(self, g):
        self.p2 = np.quantile(g[0], np.linspace(0, 1, NBIN_P2 + 1)[1:-1])

    def __call__(self, g):
        a = np.digitize(g[0], self.p2)
        b = np.clip(((np.arctan2(g[2], g[1]) + np.pi) / (2 * np.pi / NBIN_Q2)).astype(int), 0, NBIN_Q2 - 1)
        c = np.clip(((np.arctan2(g[6], g[5]) + np.pi) / (2 * np.pi / NBIN_D)).astype(int), 0, NBIN_D - 1)
        idx = (a * NBIN_Q2 + b) * NBIN_D + c
        n = NBIN_P2 * NBIN_Q2 * NBIN_D
        return (idx[None, :] == np.arange(1, n)[:, None]).astype(float)


class Learned:
    """Gradient-boosted regressions of the eight scores on the jet features."""

    def __init__(self, x, score, w):
        from sklearn.ensemble import HistGradientBoostingRegressor
        self.models = []
        for s in score:
            m = HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05, max_leaf_nodes=31,
                                              early_stopping=True, random_state=1)
            m.fit(x.T, s, sample_weight=w)
            self.models.append(m)

    def __call__(self, x):
        return np.array([m.predict(x.T) for m in self.models])


FIT_FAILURES = [0]


def fit(gbar, cov, resp, free, fixed):
    """polar.fitTheta, with nan values and covariance where the fit does not converge (a degenerate template replica or
    subsample), counted in FIT_FAILURES; the spreads and means below ignore nan."""
    try:
        return polar.fitTheta(gbar, cov, resp, free, fixed)
    except (RuntimeError, np.linalg.LinAlgError):
        FIT_FAILURES[0] += 1
        return np.full(len(free), np.nan), np.full((len(free), len(free)), np.nan)


def covOfMeans(g, w):
    dg = g - np.average(g, axis=1, weights=w)[:, None]
    return (dg * w) @ dg.T / w.sum() / w.sum()


def precision(g, d, r0, free, rng):
    th, ph, w = d['thetaStar'], d['phiStar'], d['w']
    one = np.ones(len(w))
    resp = polar.responseMatrix(g, th, ph, one, r0, w)
    reps = polar.responseReplicas(g, th, ph, one, r0, w, nboot=NBOOT, rng=rng)
    return sigma(resp, reps, g, w, r0, free), resp, reps


def sigma(resp, reps, g, w, r0, free):
    return polar.precisionFromInformation(polar.debiasedInformation(resp, reps, polar.paramsToTheta(r0), covOfMeans(g, w),
                                                                    free))


def fitTotal(gP, wP, resp, reps, free, fixed, gT, wT):
    """Fit and its total variance: the fit covariance plus the spread over the template replicas. The covariance of the
    pseudo-data means is the expected one: the per-jet covariance of the templates (wT: weighted to the same target)
    scaled by the effective size of the pseudo-data, so that sparse bins of a small pseudo-experiment do not make it
    singular."""
    gbar = np.average(gP, axis=1, weights=wP)
    dg = gT - np.average(gT, axis=1, weights=wT)[:, None]
    cov = (dg * wT) @ dg.T / wT.sum() * (wP ** 2).sum() / wP.sum() ** 2
    val, V = fit(gbar, cov, resp, free, fixed)
    alt = np.array([fit(gbar, cov, r, free, fixed)[0] for r in reps])
    return val, np.diag(V) + np.nanvar(alt, axis=0, ddof=1)


def compute():
    """The result, unrounded, and the arrays of the figures. Result: swap, nTempl, nPseudo, and per W charge (charges:
    plus, minus) t0 (the production parameters), poolRatio and templRatio (events over the yield per ttcommon.LUMI)
    and methods, per method of METHODS: s and sA (precision over polar.EVEN, and of the control with the angles of
    another jet), sAll and sQ (over polar.THETA, all free, and of the charge-permuted control; None for the binned
    method); replicaStdOverRobust, replicaOutliers, replicaFailed (template-replica fits of the pool); closure (1):
    valPool, varPool (fit of the pool and its variance), sData, sTempl over polar.EVEN; closure (2): mu, muErr, sd
    (pulls with the template response), muT, muTErr, sdT (with a template replica), meanChi ([chi2, ndf] of the pull
    means); closure (3): prob, subAll (mean, width, chi2 probability of all pulls) and nFail; for the linear moments
    extra (extraClosure) and residuals (per scanned parameter a: x, rows (fit - target, template and pool band, data
    sigma per shift), b0 and sb (slope and its uncertainty)). fitFailures; meta: samples, toys, replicas, quick stride.
    Arrays: pulls_<charge>_<method index> (NTOYS x 5 pulls of closure (2))."""
    rec.setColumns(COLUMNS)
    T, P, R = load(TEMPLATES), load(PSEUDO), load([TRAIN])
    out = {'meta': {'script': os.path.basename(__file__), 'templates': TEMPLATES, 'pseudo': PSEUDO, 'train': TRAIN,
                    'nboot': NBOOT, 'ntoys': NTOYS, 'npseudo': NPSEUDO, 'npool': NPOOL,
                    'quickStride': rec.quickStride()},
           'swap': SWAP, 'nTempl': len(T['w']), 'nPseudo': len(P['w']), 'charges': {}}
    arrays = {}
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        sel = lambda d: {k: v[np.sign(d['V_id']) == sgn] for k, v in d.items()}
        t, p, r = sel(T), sel(P), sel(R)
        r0 = tc.productionRhoHP(TEMPLATES[0], sgn)
        t0 = polar.paramsToTheta(r0)
        C = out['charges'][ch] = {'t0': t0, 'methods': []}
        scoreR = joint.basisDensities(r['thetaStar'], r['phiStar'], 1.0)[1:] / \
            polar.decayDensity(r['thetaStar'], r['phiStar'], r0, np.ones(len(r['w'])))
        learned = Learned(features(r), scoreR, r['w'])
        binning = Binning(linear(t))
        obs = {'linear moments': (linear, polar.THETA), 'quadratic moments': (lambda d: quadratic(linear(d)), polar.THETA),
               'binned (energy flow)': (lambda d: binning(linear(d)), polar.EVEN),
               'learned observables': (lambda d: learned(features(d)), polar.THETA)}
        rng = np.random.default_rng([5, sgn + 1])
        permQ = rng.permutation(len(t['w']))
        tq = dict(t)
        for e in polar.CHARGE_ESTIMATORS:
            for kap in ('0.3', '0.5', '1'):                  # every charge flow, also those of the learned features
                tq['Qk%s__%s' % (kap, e)] = t['Qk%s__%s' % (kap, e)][permQ]
        permA = rng.permutation(len(t['w']))
        ta = dict(t)
        ta['thetaStar'], ta['phiStar'] = t['thetaStar'][permA], t['phiStar'][permA]
        for m in METHODS:
            fn, free = obs[m]
            gT = fn(t)
            rng = np.random.default_rng([5, sgn + 1, METHODS.index(m)])   # a change of one method leaves the others
            # even parameters with the odd ones fixed for every method (one configuration for both charges); the odd
            # parameters from the fit with all free, shown with their charge-permuted control
            s, resp, reps = precision(gT, t, r0, polar.EVEN, rng)
            sAll = sigma(resp, reps, gT, t['w'], r0, polar.THETA) if free is polar.THETA else None
            sQ = precision(fn(tq), t, r0, polar.THETA, rng)[0] if free is polar.THETA else None
            sA = precision(gT, ta, r0, polar.EVEN, rng)[0]
            free = list(polar.EVEN)
            fixed = {q: t0[polar.THETA.index(q)] for q in polar.ODD}
            E = {'method': m, 's': s, 'sA': sA, 'sAll': sAll, 'sQ': sQ}
            C['methods'].append(E)
            # closure (1): the pool of independent events fitted at the generated rho: its deviation from the target
            # in units of the data sigma, with the pool and template statistical uncertainties; its resolution is set
            # by the pool and template sizes relative to the data yield (methPoolRatio).
            gP = fn(p)
            idx = [polar.THETA.index(q) for q in polar.EVEN]
            dens0 = polar.decayDensity(p['thetaStar'], p['phiStar'], r0, np.ones(len(p['w'])))
            densT0 = polar.decayDensity(t['thetaStar'], t['phiStar'], r0, np.ones(len(t['w'])))
            gbarPool, covPool = polar.meanAndCov(gP, p['w'])
            covData = covOfMeans(gT, t['w'])          # covariance of the means at the data yield (weights sigma L / N)
            valPool, Vpool = fit(gbarPool, covPool, resp, free, fixed)
            altPool = np.array([fit(gbarPool, covPool, rr, free, fixed)[0] for rr in reps])
            _, Vdata = fit(gbarPool, covData, resp, free, fixed)
            sData = np.sqrt(np.diag(Vdata))
            sTempl = np.nanstd(altPool, axis=0, ddof=1)
            # diagnostic: replica fits far from the others (outliers) inflate the standard deviation but not a robust spread
            med = np.nanmedian(altPool, axis=0)
            robust = 1.4826 * np.nanmedian(np.abs(altPool - med), axis=0)
            E['replicaStdOverRobust'] = np.nanmax(sTempl / robust)
            E['replicaOutliers'] = int(np.sum(np.any(np.abs(altPool - med) > 5 * robust, axis=1)))
            E['replicaFailed'] = int(np.sum(~np.all(np.isfinite(altPool), axis=1)))
            C['poolRatio'] = len(p['w']) / p['w'].sum()
            C['templRatio'] = len(t['w']) / t['w'].sum()
            E.update(valPool=valPool, varPool=np.diag(Vpool), sData=sData, sTempl=sTempl)
            # closure (2): the fit procedure. NTOYS Gaussian pseudo-experiments at the data yield about the template
            # prediction itself at random targets (every even parameter shifted by up to 0.05): fitted with the
            # template response, pulls with the fit sigma (nonlinearity and coverage of the fit; must close exactly);
            # fitted with the next template replica, pulls with the fit and template sigma (the template noise).
            lam, V = np.linalg.eigh(covData)          # a square root that tolerates rounding-level negative eigenvalues
            Lc = V * np.sqrt(np.clip(lam, 0, None))
            pulls, pullsT = [], []
            for i in range(NTOYS):
                target = t0.copy()
                target[:5] += rng.uniform(-0.05, 0.05, 5)
                gbar = resp.mean(target) + Lc @ rng.normal(size=len(gbarPool))
                val, V = fit(gbar, covData, resp, free, fixed)
                valT, VT = fit(gbar, covData, reps[i % len(reps)], free, fixed)
                tot = np.sqrt(np.diag(VT) + sTempl ** 2)
                pulls.append([(val[free.index(polar.THETA[a])] - target[a]) / np.sqrt(V[free.index(polar.THETA[a]),
                                                                                         free.index(polar.THETA[a])])
                              for a in idx])
                pullsT.append([(valT[free.index(polar.THETA[a])] - target[a]) / tot[free.index(polar.THETA[a])]
                               for a in idx])
            pulls, pullsT = np.array(pulls), np.array(pullsT)
            if m == 'linear moments':
                C['extra'] = extraClosure(resp, covData, Lc, t0, gbarPool, np.random.default_rng([97, sgn + 1]), reps,
                                          covPool)
            # closure (3): NPSEUDO disjoint subsamples of the pool (no Gaussian assumption)
            part = p['event'] % NPSEUDO
            sub, nFail = [], 0
            for i in range(NPSEUDO):
                ki = part == i
                if not ki.any():
                    raise ValueError('closure (3): subsample %d of %d of the pool is empty' % (i, NPSEUDO))
                target = t0.copy()
                target[:5] += rng.uniform(-0.05, 0.05, 5)
                rw = polar.decayDensity(p['thetaStar'][ki], p['phiStar'][ki], polar.thetaToParams(target),
                                        np.ones(ki.sum())) / dens0[ki]
                rwT = polar.decayDensity(t['thetaStar'], t['phiStar'], polar.thetaToParams(target),
                                         np.ones(len(t['w']))) / densT0
                try:
                    val, var = fitTotal(gP[:, ki], p['w'][ki] * rw, resp, reps, free, fixed, gT, t['w'] * rwT)
                except (RuntimeError, np.linalg.LinAlgError):
                    nFail += 1
                    continue
                if not np.all(np.isfinite(val)):
                    nFail += 1
                    continue
                sub.append([(val[free.index(polar.THETA[a])] - target[a]) / np.sqrt(var[free.index(polar.THETA[a])])
                            for a in idx])
            sub = np.array(sub)
            mu, sd = np.nanmean(pulls, axis=0), np.nanstd(pulls, axis=0, ddof=1)
            # chi2 of the five pull means against zero with their covariance (the parameters share the toys; the
            # methods draw their own)
            okp = np.all(np.isfinite(pulls), axis=1)
            Cm = np.cov(pulls[okp].T) / okp.sum()
            E['meanChi'] = (float(mu @ np.linalg.solve(Cm, mu)), len(mu))
            muErr = sd / np.sqrt(np.sum(np.isfinite(pulls), axis=0))
            muT, sdT = np.nanmean(pullsT, axis=0), np.nanstd(pullsT, axis=0, ddof=1)
            # the replica pulls share each replica's template error: the error of their mean from the per-replica means
            perRep = np.array([np.nanmean(pullsT[np.arange(NTOYS) % len(reps) == r], axis=0) for r in range(len(reps))])
            muTErr = np.nanstd(perRep, axis=0, ddof=1) / np.sqrt(len(reps))
            prob = chi2.sf(np.nansum(sub ** 2, axis=0), np.sum(np.isfinite(sub), axis=0))
            flat = sub[np.isfinite(sub)]
            E.update(mu=mu, muErr=muErr, sd=sd, muT=muT, muTErr=muTErr, sdT=sdT, prob=prob, nFail=nFail,
                     subAll=(flat.mean(), flat.std(ddof=1), chi2.sf(np.sum(flat ** 2), len(flat))))
            arrays['pulls_%s_%d' % (ch, METHODS.index(m))] = pulls
            if m == 'linear moments':
                C['residuals'] = [{'a': a_, 'x': x_, 'rows': rows_, 'b0': b0, 'sb': sb} for a_, (x_, rows_, b0, sb) in
                                  residuals(gP, p, resp, reps, free, t0, dens0, covData, rng).items()]
    out['fitFailures'] = FIT_FAILURES[0]
    return out, arrays


def report(R, arrays):
    """The tables, macros and figures from the result and the arrays of compute()."""
    cmsplot.style()
    suffix = '_swap' if R['swap'] else ''
    numbers, srows, crows, trows = {}, [], [], []
    numbers['methNTempl'] = '%d' % R['nTempl']
    numbers['methNPseudo'] = '%d' % R['nPseudo']
    resid, allPulls, oddSig, meanChi, ctrlRatio = {}, {}, [], [], []
    free = list(polar.EVEN)
    idx = [polar.THETA.index(q) for q in polar.EVEN]
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        C = R['charges'][ch]
        t0 = np.asarray(C['t0'], float)
        for E in C['methods']:
            m = E['method']
            s, sA = np.asarray(E['s'], float), np.asarray(E['sA'], float)
            sAll = None if E['sAll'] is None else np.asarray(E['sAll'], float)
            sQ = None if E['sQ'] is None else np.asarray(E['sQ'], float)
            fmt = lambda x: '$%.4f$' % x if np.isfinite(x) else 'no inf.'
            odd = lambda i: '--' if sAll is None else '$%s$ ($%s$)' % tuple(
                '%.3f' % x if np.isfinite(x) else '\\infty' for x in (sAll[i], sQ[i]))
            srows.append('%s & %s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if m == METHODS[0] else '', m,
                                                   ' & '.join(fmt(x) for x in s), ' & '.join(odd(i) for i in (5, 6, 7))))
            srows.append(' & \\quad control: angles of another jet & %s & & & \\\\' % ' & '.join(fmt(x) for x in sA))
            key = ''.join(w_.capitalize() for w_ in m.replace('(', '').replace(')', '').split())
            numbers['methSig%sRhoZero%s' % (key, ch)] = '%.4f' % s[0]
            numbers['methSig%sReD%s' % (key, ch)] = '%.4f' % s[3]
            numbers['methCtrlUnc%s%s' % (key, ch)] = '%d' % int(np.sum(~np.isfinite(sA)))
            ctrlRatio += [x / y for x, y in zip(sA, s) if np.isfinite(x)]
            if m in ('linear moments', 'quadratic moments'):
                oddSig += [x for x in sAll[5:] if np.isfinite(x)]
            numbers['methReplicaStdOverRobust%s%s' % (key, ch)] = '%.1f' % E['replicaStdOverRobust']
            numbers['methReplicaOutliers%s%s' % (key, ch)] = '%d' % E['replicaOutliers']
            numbers['methReplicaFailed%s%s' % (key, ch)] = '%d' % E['replicaFailed']
            numbers['methPoolRatio%s' % ch] = '%.1f' % C['poolRatio']
            numbers['methTemplRatio%s' % ch] = '%.1f' % C['templRatio']
            valPool, varPool = np.asarray(E['valPool'], float), np.asarray(E['varPool'], float)
            sData, sTempl = np.asarray(E['sData'], float), np.asarray(E['sTempl'], float)
            for a in idx:
                j = free.index(polar.THETA[a])
                bias = (valPool[j] - t0[a]) / sData[j]
                err = np.hypot(np.sqrt(varPool[j]), sTempl[j]) / sData[j]
                lo, hi = intervals.physicalRange(polar.THETA[a])
                ok = np.isfinite(bias) and np.isfinite(err) and err < 10 and lo <= valPool[j] <= hi
                numbers['methPoolBias%s%s%s' % (key, TAG[a], ch)] = '%+.2f' % bias if ok else '--'
                numbers['methPoolBiasErr%s%s%s' % (key, TAG[a], ch)] = '%.2f' % err if ok else '--'
            mu, muErr, sd = (np.asarray(E[k], float) for k in ('mu', 'muErr', 'sd'))
            muT, muTErr, sdT = (np.asarray(E[k], float) for k in ('muT', 'muTErr', 'sdT'))
            meanChi.append(E['meanChi'])
            numbers['methToyTMaxMean%s%s' % (key, ch)] = '%.2f' % np.max(np.abs(muT))
            numbers['methToyTMeanErr%s%s' % (key, ch)] = '%.2f' % muTErr[np.argmax(np.abs(muT))]
            numbers['methToyTMinWidth%s%s' % (key, ch)] = '%.2f' % sdT.min()
            numbers['methToyTMaxWidth%s%s' % (key, ch)] = '%.2f' % sdT.max()
            def poolCell(q):
                j = free.index(polar.THETA[q])
                b = (valPool[j] - t0[q]) / sData[j]
                e = np.hypot(np.sqrt(varPool[j]), sTempl[j]) / sData[j]
                lo, hi = intervals.physicalRange(polar.THETA[q])
                if not (np.isfinite(valPool[j]) and lo <= valPool[j] <= hi):
                    return 'outside phys.\\ range'
                if not (np.isfinite(e) and e < 10):          # template-replica fits scattered over many data sigma
                    return 'replica spread'
                return '$%+.2f\\pm%.2f$' % (b, e)
            crows.append('%s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if m == METHODS[0] else '', m, ' & '.join(
                '$%+.2f\\pm%.2f$ / $%.2f$ & %s' % (a, e, b, poolCell(q)) for a, e, b, q in zip(mu, muErr, sd, idx))))
            numbers['methPullMaxMean%s%s' % (key, ch)] = '%.2f' % np.max(np.abs(mu))
            numbers['methPullMinWidth%s%s' % (key, ch)] = '%.2f' % sd.min()
            numbers['methPullMaxWidth%s%s' % (key, ch)] = '%.2f' % sd.max()
            numbers['methSubMinProb%s%s' % (key, ch)] = '%.2f' % np.min(E['prob'])
            trows.append('%s & %s & %s & $%+.2f$ / $%.2f$ / $%.2f$ \\\\' % (
                '$W^%s$' % '+-'[sgn < 0] if m == METHODS[0] else '', m,
                ' & '.join('$%+.2f$ / $%.2f$' % (a, b) for a, b in zip(muT, sdT)), *E['subAll']))
            numbers['methSubFailed%s%s' % (key, ch)] = '%d' % E['nFail']
            pulls = arrays['pulls_%s_%d' % (ch, METHODS.index(m))]
            allPulls.setdefault(key, []).append(pulls.ravel())
            if m == 'linear moments':
                extraClosureReport(numbers, ch, C['extra'])
                resid[ch] = {D['a']: (np.asarray(D['x'], float), np.asarray(D['rows'], float), D['b0'], D['sb'])
                             for D in C['residuals']}
                for a_, (_, _, b0, sb) in resid[ch].items():
                    numbers['methSlope%s%s' % (TAG[a_], ch)] = '%+.3f' % b0
                    numbers['methSlopeErr%s%s' % (TAG[a_], ch)] = '%.3f' % sb
                resid[ch + 'pulls'] = pulls
    numbers['methOddMin'], numbers['methOddMax'] = '%.2f' % min(oddSig), '%.2f' % max(oddSig)
    c2, nd = map(sum, zip(*meanChi))
    numbers['methPullMeanChi'], numbers['methPullMeanNdf'] = '%.0f' % c2, '%d' % nd
    numbers['methPullMeanProb'] = '%.2f' % chi2.sf(c2, nd)
    for key, v in allPulls.items():
        v = np.concatenate(v)
        numbers['methPullAllMean' + key] = '%+.2f' % v.mean()
        numbers['methPullAllMeanErr' + key] = '%.2f' % (v.std(ddof=1) / np.sqrt(len(v)))
        numbers['methPullAllWidth' + key] = '%.2f' % v.std(ddof=1)
        numbers['methPullAllN' + key] = '%d' % len(v)
    with open('methods_table_sigma%s.tex' % suffix, 'w') as f:
        f.write('%% Generated by make_methods.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 8 + '}\n\\toprule\n')
        f.write('$W$ & method & %s \\\\\n\\midrule\n' % ' & '.join(NAMES))
        f.write('\n'.join(srows) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('methods_table_replica%s.tex' % suffix, 'w') as f:
        f.write('%% Generated by make_methods.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 6 + '}\n\\toprule\n')
        f.write('$W$ & method & %s & subsamples \\\\\n\\midrule\n' % ' & '.join(NAMES[:5]))
        f.write('\n'.join(trows) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('methods_table_closure%s.tex' % suffix, 'w') as f:
        f.write('%% Generated by make_methods.py; do not edit.\n\\begin{tabular}{ll' + 'cc' * 5 + '}\n\\toprule\n')
        f.write('$W$ & method & %s \\\\\n' % ' & '.join('\\multicolumn{2}{c}{%s}' % n for n in NAMES[:5]))
        f.write(' & & %s \\\\\n\\midrule\n' % ' & '.join(['pulls: mean / width & pool bias'] * 5))
        f.write('\n'.join(crows) + '\n\\bottomrule\n\\end{tabular}\n')
    plotResiduals(resid, suffix)
    numbers['methFitFailures'] = '%d' % R['fitFailures']
    numbers['methCtrlFinite'] = '%d' % len(ctrlRatio)
    numbers['methCtrlMinRatio'] = '%.0f' % min(ctrlRatio) if ctrlRatio else '--'
    if R['swap']:
        numbers = {'methSwap' + k[4:]: v for k, v in numbers.items()}
    anNumbers.writeNumbers('numbers_methods%s.tex' % suffix, numbers, __file__)


def extraClosure(resp, covData, Lc, t0, gbarPool, rng, reps, covPool, n=NTOYS):
    """Closure test 1 for the fit with all eight parameters free (pulls of every parameter, the odd ones included), and
    the nominal fit at the data yield and at four times it with the same draw (z and z/2): in the linear regime the two
    pulls are equal, so their difference isolates the bias from the nonlinearity of the ratio model. Returns, over
    polar.THETA, the mean and width of the all-free pulls (allFreeMean, allFreeWidth) and of the pulls with a template
    replica (replicaMean, replicaWidth, replicaMeanErr), the number of toys n, and over polar.EVEN the mean pulls at
    the data yield and at four times it (mean1, mean4) and the mean and error of their paired difference (md, ed)."""
    pullsAll, pulls1, pulls4, pullsAllT = [], [], [], []
    # test 2 for the all-free fit: the template term from the spread of the replica fits of the pool, as in compute()
    alt = np.array([fit(gbarPool, covPool, rr, list(polar.THETA), {})[0] for rr in reps])
    sTemplAll = np.nanstd(alt, axis=0, ddof=1)
    for i in range(n):
        target = t0.copy()
        target[:5] += rng.uniform(-0.05, 0.05, 5)
        z = Lc @ rng.normal(size=len(gbarPool))
        val, V = fit(resp.mean(target) + z, covData, resp, list(polar.THETA), {})
        pullsAll.append((val - target) / np.sqrt(np.diag(V)))
        valT, VT = fit(resp.mean(target) + z, covData, reps[i % len(reps)], list(polar.THETA), {})
        pullsAllT.append((valT - target) / np.sqrt(np.diag(VT) + sTemplAll ** 2))
        odd = {q: t0[polar.THETA.index(q)] for q in polar.ODD}
        for zz, cc, out in ((z, covData, pulls1), (z / 2, covData / 4, pulls4)):
            val, V = fit(resp.mean(target) + zz, cc, resp, list(polar.EVEN), odd)
            out.append((val - target[:5]) / np.sqrt(np.diag(V)))
    pa, p1, p4 = np.array(pullsAll), np.array(pulls1), np.array(pulls4)
    X = {'n': n, 'allFreeMean': [], 'allFreeWidth': [], 'replicaMean': [], 'replicaWidth': [], 'replicaMeanErr': []}
    for a in range(len(TAG)):
        x = pa[:, a][np.isfinite(pa[:, a])]
        X['allFreeMean'].append(x.mean())
        X['allFreeWidth'].append(x.std(ddof=1))
    pt = np.array(pullsAllT)
    rep = np.arange(n) % len(reps)
    for a in range(len(TAG)):
        ok = np.isfinite(pt[:, a])
        x = pt[ok, a]
        X['replicaMean'].append(x.mean())
        X['replicaWidth'].append(x.std(ddof=1))
        # the toys share len(reps) replicas, so the mean's error is the scatter of the per-replica means
        perRep = [pt[ok & (rep == r), a].mean() for r in range(len(reps)) if np.any(ok & (rep == r))]
        X['replicaMeanErr'].append(np.std(perRep, ddof=1) / np.sqrt(len(perRep)))
    diff = p1 - p4
    ok = np.all(np.isfinite(diff), axis=1)
    X.update(mean1=p1[ok].mean(axis=0), mean4=p4[ok].mean(axis=0), md=diff[ok].mean(axis=0),
             ed=diff[ok].std(axis=0, ddof=1) / np.sqrt(ok.sum()))
    return X


def extraClosureReport(numbers, ch, X):
    """The macros of the result of extraClosure()."""
    for a, tag in enumerate(TAG):
        numbers['methAllFreePullMean%s%s' % (tag, ch)] = '%+.2f' % X['allFreeMean'][a]
        numbers['methAllFreePullWidth%s%s' % (tag, ch)] = '%.2f' % X['allFreeWidth'][a]
    numbers['methAllFreePullErr%s' % ch] = '%.2f' % (1 / np.sqrt(X['n']))
    for a, tag in enumerate(TAG):
        numbers['methAllFreeReplicaMean%s%s' % (tag, ch)] = '%+.2f' % X['replicaMean'][a]
        numbers['methAllFreeReplicaWidth%s%s' % (tag, ch)] = '%.2f' % X['replicaWidth'][a]
        numbers['methAllFreeReplicaMeanErr%s%s' % (tag, ch)] = '%.2f' % X['replicaMeanErr'][a]
    mean1, mean4, md, ed = (np.asarray(X[k], float) for k in ('mean1', 'mean4', 'md', 'ed'))
    numbers['methFourYieldMaxMean%s' % ch] = '%.2f' % np.max(np.abs(mean4))
    numbers['methFourYieldMeanRhoZero%s' % ch] = '%+.2f' % mean4[0]
    numbers['methFourYieldNomMeanRhoZero%s' % ch] = '%+.2f' % mean1[0]
    numbers['methFourYieldDiffRhoZero%s' % ch] = '%+.4f' % md[0]
    numbers['methFourYieldDiffErrRhoZero%s' % ch] = '%.5f' % ed[0]
    # bias from curvature scales as sigma^2, i.e. as sigma in units of sigma: the paired difference is half the
    # curvature bias at the data yield
    numbers['methFourYieldCurvRhoZero%s' % ch] = '%+.4f' % (2 * md[0])
    numbers['methFourYieldMaxDiffSig%s' % ch] = '%.1f' % np.max(np.abs(md / ed))


def residuals(gP, p, resp, reps, free, t0, dens0, covData, rng):
    """Fit - target against the shift s of rho_00, Re rho_+- (s/2), Re D (s/2) of the reweighted pool: absolute, in units
    of the data sigma, with the template-replica band and the pool band (NPOOL Poisson replicas of the pool; the same
    events at every shift, so the points are correlated). Flatness: the slope of a straight line through the
    residuals, with its uncertainty from the spread of the slopes of the pool replicas and of the template replicas (each
    replica the same at every shift), in quadrature."""
    out = {}
    shifts = np.linspace(-0.15, 0.25, 9)
    fixed = {q: t0[polar.THETA.index(q)] for q in polar.THETA if q not in free}
    boots = [rng.poisson(1.0, len(p['w'])) for _ in range(NPOOL)]
    slope = lambda x, y: np.polyfit(x, y, 1)[0]
    for a, scale in ((0, 1.0), (1, 0.5), (3, 0.5)):
        i = free.index(polar.THETA[a])
        rows, poolRows, templRows = [], [], []
        for s in shifts:
            target = t0.copy()
            target[a] += scale * s
            rw = p['w'] * polar.decayDensity(p['thetaStar'], p['phiStar'], polar.thetaToParams(target),
                                             np.ones(len(p['w']))) / dens0
            gbar, cov = polar.meanAndCov(gP, rw)
            val = fit(gbar, cov, resp, free, fixed)[0][i]
            alt = np.array([fit(gbar, cov, r, free, fixed)[0][i] for r in reps]) - target[a]
            sig = np.sqrt(fit(gbar, covData, resp, free, fixed)[1][i, i])
            pool = np.array([fit(np.average(gP, axis=1, weights=rw * b), cov, resp, free, fixed)[0][i]
                             for b in boots]) - target[a]
            rows.append((val - target[a], np.nanstd(alt, ddof=1), np.nanstd(pool, ddof=1), sig))
            poolRows.append(pool)
            templRows.append(alt)
        rows, poolRows, templRows = np.array(rows), np.array(poolRows), np.array(templRows)
        x = shifts * scale
        b0 = slope(x, rows[:, 0])
        ok = lambda R: [k for k in range(R.shape[1]) if np.all(np.isfinite(R[:, k]))]
        sb = np.hypot(np.std([slope(x, poolRows[:, k]) for k in ok(poolRows)], ddof=1),
                      np.std([slope(x, templRows[:, k]) for k in ok(templRows)], ddof=1))
        out[a] = (x, rows, b0, sb)
    return out


def plotResiduals(resid, suffix):
    for absolute in (False, True):
        fig, axes = plt.subplots(1, 3, figsize=(24, 7))
        for j, (a, lab) in enumerate(((0, r'$\rho_{00}$'), (1, r'$\Re\rho_{+-}$'), (3, r'$\Re D$'))):
            ax = axes[j]
            for ch, color, name in (('plus', 'C0', r'$W^+$'), ('minus', 'C1', r'$W^-$')):
                s, r, b0, sb = resid[ch][a]
                unit = 1.0 if absolute else r[:, 3]
                y, eT, eP = r[:, 0] / unit, r[:, 1] / unit, r[:, 2] / unit
                ax.fill_between(s, y - np.hypot(eT, eP), y + np.hypot(eT, eP), color=color, alpha=0.25)
                ax.errorbar(s, y, yerr=eP, fmt='o-', color=color,
                            label='%s (slope %.3f $\\pm$ %.3f)' % (name, b0, sb))
            ax.axhline(0, color='gray', lw=1)
            ax.set_xlabel('shift of ' + lab + ' from the template')
            ax.set_ylabel(('fit $-$ target, ' if absolute else '(fit $-$ target) / $\\sigma_{\\mathrm{data}}$, ') + lab)
            if j == 0:
                cmsplot.label(ax)
            ax.legend(loc='upper right', fontsize=13)
        cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'methods_residuals' + ('_abs' if absolute else '') + suffix))
    fig, axes = plt.subplots(2, 3, figsize=(24, 14), sharex=True)
    axes = axes.ravel()
    axes[5].axis('off')
    for a in range(5):
        ax = axes[a]
        for ch, color in (('plus', 'C0'), ('minus', 'C1')):
            ax.hist(resid[ch + 'pulls'][:, a], bins=np.linspace(-4, 4, 41), histtype='step', color=color, lw=2,
                    label=r'$W^%s$' % ('+' if ch == 'plus' else '-'))
        x = np.linspace(-4, 4, 200)
        ax.plot(x, NTOYS * 0.2 * np.exp(-x * x / 2) / np.sqrt(2 * np.pi), 'k--', lw=1, label='unit Gaussian')
        ax.set_xlabel('pull, ' + NAMES[a])
        ax.xaxis.set_tick_params(labelbottom=True)
        if a % 3 == 0:
            ax.set_ylabel('Pseudo-experiments / 0.2')
        ax.set_ylim(0, ax.get_ylim()[1] * 1.25)          # headroom for the CMS label
        if a == 0:
            cmsplot.label(ax)
    axes[5].legend(*axes[0].get_legend_handles_labels(), loc='center', fontsize=28, frameon=False)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'methods_pulls' + suffix))


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='fit the records and write the result')
    ap.add_argument('--swap', action='store_true', help='templates and pool exchanged (result methods_swap)')
    a = ap.parse_args()
    if a.compute:
        R, arrays = compute()
        print('wrote ' + anResults.writeResult('methods_swap' if SWAP else 'methods', R, arrays))
        return
    if a.swap:
        ap.error('--swap selects the analysis step: the report step writes the outputs of every result found')
    found = 0
    for name in ('methods', 'methods_swap'):
        where = anResults.location('result_%s.json' % name)
        try:
            R = anResults.readResult(name)
        except OSError as e:
            if not isinstance(e, FileNotFoundError) and '[3011]' not in str(e):   # 3011: no such file (xrootd)
                raise
            print('no %s: its outputs not written' % where)
            continue
        print('read %s: %s' % (where, R['meta']))
        report(R, anResults.readArrays(name))
        found += 1
    if not found:
        raise SystemExit('no result of make_methods.py found')


if __name__ == '__main__':
    main()
