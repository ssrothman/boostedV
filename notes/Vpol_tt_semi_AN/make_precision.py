"""Projected statistical precision of the three targets, per W charge, at generator level with the selection that mirrors
the detector-level one (ttcommon.genSelection: leading candidate jet, soft-drop mass window), hard-process truth
(ttcommon.loadHP), W pT 200-450 GeV and |eta| < 2.4 of the hadronic W:
(a) the hadronic W: the five even parameters with the seven energy-flow E1C estimators (odd parameters fixed), and with
    the energy-flow and the five charge-flow (kappa = 0.5) estimators the even parameters (odd fixed) and the odd ones
    (all eight free); no-information control: the
    charge-flow estimators permuted across jets; ideal references: the even harmonics of the true decay angles
    (flavour-blind) and all eight harmonics (the quark known);
(b) the leptonic W: the eight dual functions of its decay angles with the neutrino p_z from the W-mass constraint (true
    neutrino p_T): the smaller |p_z| (ttcommon.leptonicAngles 'small'), the top-mass choice ('top'), the solution closer
    to the true p_z (an ideal choice); ideal: the true angles;
(c) the 80 parameters of the joint matrix: the products of the hadronic observables (energy and charge flow, and 1)
    with the leptonic dual functions (and 1), bvana.joint ratio templates; no-information control for the correlations:
    the hadronic and leptonic observables of different events paired (the leptonic rows permuted).
Every precision is from the debiased Fisher information (bvana.polar.debiasedInformation, bvana.joint.
debiasedInformation; 30 Poisson replicas of the templates): unconstrained directions are reported as such. Covariance of
the means: per-jet covariance over the expected yield per ttcommon.LUMI. Templates: the samples of TEMPLATES (yields:
each sample's sigma L / N, divided by the number of samples).
All precisions are the total of the debiased data term and the template term (the spread of the fits of the expected
means with the template replicas), in quadrature.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: vpolcommon.RECORDS/<sample>_{jets,variants,tt,lhe}.npz for the samples of TEMPLATES.
Outputs: precision_table_single.tex, precision_table_joint.tex, numbers_precision.tex.
"""
import os
import sys

import numpy as np

import anNumbers
import records as rec
import ttcommon as tc
from bvana import joint, polar, spin

RUN3 = float(anNumbers.readNumbers(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'numbers_lumi.tex'))
             ['lumiTotal'])   # fb^-1: the full Run 3 luminosity of the projection

TEMPLATES = sys.argv[1:] or ['TTsemi_chain']
# record columns read here besides the loaders' own (records.setColumns)
COLUMNS = ['V_id'] + ['E3d__' + e for e in rec.EVEN_EST] + ['Qk0.5__' + e for e in polar.CHARGE_ESTIMATORS]
NBOOT = 30
NAMES = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
         '$\\Im S$']


def load():
    parts = [tc.loadHP(s) for s in TEMPLATES]
    for i, p in enumerate(parts):
        p['half'] = np.full(len(p['w']), int(i >= len(parts) // 2))   # independent halves (jointHalves)
        p['sample'] = np.full(len(p['w']), i)
    d = rec.pool(parts)
    k = (d['hp_Wh_pt'] >= tc.PT_RANGE[0]) & (d['hp_Wh_pt'] < tc.PT_RANGE[1]) & (np.abs(d['hp_Wh_eta']) < 2.4)
    return {key: x[k] for key, x in d.items()}


def covOfMeans(g, w):
    dg = g - np.average(g, axis=1, weights=w)[:, None]
    return (dg * w) @ dg.T / w.sum() / w.sum()


def evenOdd(g, th, ph, w, r0, rng):
    """single() of the even parameters with the odd ones fixed (the configuration of every quoted even precision),
    and of the odd parameters from the fit with all eight free."""
    ev, odd = single(g, th, ph, w, r0, polar.EVEN, rng), single(g, th, ph, w, r0, polar.THETA, rng)
    return tuple(np.concatenate([e, o[len(polar.EVEN):]]) for e, o in zip(ev, odd))


BIN_PT = [200, 250, 300, 360, 450]      # the binning of the response studies (make_polsim FIT_PT, FIT_ETA)
BIN_ETA = [0.0, 0.8, 1.6, 2.4]


def perBin(rows, numbers, ch, sgn, E, d, k, rng):
    """sigma(rho_00), sigma(Re D) (total, and the template term) of the energy-flow fit (even parameters, odd fixed) per
    bin of the hard-process W pT (all |eta| < 2.4) and of |eta| (all 200-450 GeV), each with its own production rho."""
    pt, aeta = d['hp_Wh_pt'], np.abs(d['hp_Wh_eta'])
    bins = [('pt', lo, hi, (pt >= lo) & (pt < hi), (lo, hi), (0.0, 2.4)) for lo, hi in zip(BIN_PT[:-1], BIN_PT[1:])]
    bins += [('eta', lo, hi, (aeta >= lo) & (aeta < hi), tuple(tc.PT_RANGE), (lo, hi))
             for lo, hi in zip(BIN_ETA[:-1], BIN_ETA[1:])]
    iRD = polar.EVEN.index('Re_D')
    for kind, lo, hi, sel, ptR, etaR in bins:
        kb = k & sel
        r0 = tc.productionRhoHP(TEMPLATES[0], sgn, ptRange=ptR, etaRange=etaR)
        s, sT = single(E[:, kb], d['thetaStar'][kb], d['phiStar'][kb], d['w'][kb], r0, polar.EVEN, rng)
        lab = ('$%d$--$%d\\GeV$' % (lo, hi)) if kind == 'pt' else ('$%.1f$--$%.1f$' % (lo, hi))
        rows.append('%s & %s & %s & %.0f & $%.4f$ ($%.4f$) & $%.4f$ ($%.4f$) \\\\' % (
            '$W^%s$' % '+-'[sgn < 0] if (kind, lo) == ('pt', BIN_PT[0]) else '',
            '$\\ptW$' if kind == 'pt' else '$|\\eta_W|$', lab, d['w'][kb].sum(), s[0], sT[0], s[iRD], sT[iRD]))
        tag = '%s%s%s' % ('Pt' if kind == 'pt' else 'Eta', 'ABCD'[bins.index((kind, lo, hi, sel, ptR, etaR)) % 4], ch)
        numbers['precBin%sRhoZero' % tag] = '%.4f' % s[0]
        numbers['precBin%sReD' % tag] = '%.4f' % s[iRD]


def templateCheck(numbers, ch, g, th, ph, w, sample, r0, free, rng, tag='', pars=('rho_00', 'Re_D')):
    """The bootstrap template term against independent template sets: the expected means of the full response (data
    covariance) fitted with the response of each single sample; the spread of these fits is the template term of a
    one-sample response, compared with the rms over the samples of its bootstrap estimate (spread of the replica fits)."""
    t0 = polar.paramsToTheta(r0)
    resp = polar.responseMatrix(g, th, ph, np.ones(len(th)), r0, w)
    cov = covOfMeans(g, w)
    gbar = resp.mean(t0)
    fixed = {p: t0[polar.THETA.index(p)] for p in polar.THETA if p not in free}
    def fitOrNan(r):
        try:
            return polar.fitTheta(gbar, cov, r, free, fixed)[0]
        except (RuntimeError, np.linalg.LinAlgError):
            return np.full(len(free), np.nan)

    fits, boot = [], []
    for i in np.unique(sample):
        k = sample == i
        ri = polar.responseMatrix(g[:, k], th[k], ph[k], np.ones(k.sum()), r0, w[k])
        fits.append(fitOrNan(ri))
        reps = polar.responseReplicas(g[:, k], th[k], ph[k], np.ones(k.sum()), r0, w[k], nboot=NBOOT, rng=rng)
        boot.append(np.nanstd([fitOrNan(r) for r in reps], axis=0, ddof=1))
    n = int(np.sum(np.all(np.isfinite(fits), axis=1)))
    spread, rms = np.nanstd(fits, axis=0, ddof=1), np.sqrt(np.nanmean(np.square(boot), axis=0))
    key = {'rho_00': 'RhoZero', 'Re_D': 'ReD', 'Re_S': 'ReS', 'Im_S': 'ImS', 'Delta': 'Delta'}
    for p in pars:
        j = free.index(p)
        numbers['precTemplCheck%s%sRatio%s' % (tag, key[p], ch)] = '%.2f' % (spread[j] / rms[j])
    numbers['precTemplCheck%sN%s' % (tag, ch)] = '%d' % n
    # a standard deviation from n values scatters by about 1/sqrt(2(n-1))
    numbers['precTemplCheckRatioErr'] = '%.2f' % (1 / np.sqrt(2 * (n - 1)))


def jointHalves(numbers, ch, obs, w1, w2, wGen, w, half, sgn, sData, rng):
    """Closure of the joint fit with independent events: the response from the first half of the samples, the means of
    the second half fitted (the entries with information free), pulls against the second half's own truth with the fit
    and the template uncertainty (spread of the fits with the first half's replicas)."""
    free = joint.freeIndex()
    con = free[np.isfinite(sData)]
    A, B = half == 0, half == 1
    G, Nn = joint.ratioTemplates(obs[:, A], w1[:, A], w2[:, A], wGen[A], w[A])
    reps = joint.ratioTemplateReplicas(obs[:, A], w1[:, A], w2[:, A], wGen[A], w[A], nboot=NBOOT, rng=rng)
    nh = len(TEMPLATES) // 2
    thA = np.mean([tc.productionJointHP(s_, sgn) for s_ in TEMPLATES[:nh]], axis=0)
    thB = np.mean([tc.productionJointHP(s_, sgn) for s_ in TEMPLATES[nh:]], axis=0)
    gbar, cov = polar.meanAndCov(obs[:, B], w[B])
    try:
        T, C = joint.fitRatio(gbar, cov, G, Nn, free=con, start=thA)
    except (RuntimeError, np.linalg.LinAlgError):
        numbers['precJointHalfMean' + ch] = numbers['precJointHalfWidth' + ch] = 'failed'
        return
    alt = []
    for g, n in reps:
        try:
            alt.append(joint.fitRatio(gbar, cov, g, n, free=con, start=thA)[0].ravel()[con])
        except (RuntimeError, np.linalg.LinAlgError):
            pass
    if len(alt) < NBOOT // 2:
        raise RuntimeError('jointHalves: %d of %d replica fits converged' % (len(alt), NBOOT))
    sT = np.std(alt, axis=0, ddof=1)
    # the pulls are correlated (common fit and templates), so only their mean and width are quoted
    pull = (T.ravel()[con] - thB.ravel()[con]) / np.sqrt(np.diag(C) + sT ** 2)
    numbers['precJointHalfMean' + ch], numbers['precJointHalfWidth' + ch] = '%+.2f' % pull.mean(), '%.2f' % pull.std(ddof=1)
    numbers['precJointHalfN' + ch] = '%d' % len(pull)


def jointClosure(numbers, ch, G, Nn, reps, Theta, cov, sData, sTempl, rng, n=300):
    """Closure of the joint fit (the constrained entries free, the others fixed at Theta), as tests 1 and 2 of
    make_methods.py: pseudo-experiments drawn about the template prediction with the data covariance, fitted with the
    template response (pulls with the fit sigma) and with a template replica (pulls with the fit and template sigma).
    Mean and width of all pulls of the free entries."""
    free = joint.freeIndex()
    con = free[np.isfinite(sData)]
    mu = joint.ratioMean(G, Nn, Theta)
    lam, V = np.linalg.eigh(cov)
    Lc = V * np.sqrt(np.clip(lam, 0, None))
    tT = sTempl[np.isfinite(sData)]
    p1, p2 = [], []
    for i in range(n):
        gbar = mu + Lc @ rng.normal(size=len(mu))
        try:
            T1, C1 = joint.fitRatio(gbar, cov, G, Nn, free=con, start=Theta)
            g, nn = reps[i % len(reps)]
            T2, C2 = joint.fitRatio(gbar, cov, g, nn, free=con, start=Theta)
        except (RuntimeError, np.linalg.LinAlgError):
            continue
        p1.append((T1.ravel()[con] - Theta.ravel()[con]) / np.sqrt(np.diag(C1)))
        p2.append((T2.ravel()[con] - Theta.ravel()[con]) / np.sqrt(np.diag(C2) + tT ** 2))
    p1, p2 = np.concatenate(p1), np.concatenate(p2)
    numbers['precJointClosMean' + ch], numbers['precJointClosWidth' + ch] = '%+.2f' % p1.mean(), '%.2f' % p1.std(ddof=1)
    numbers['precJointClosRepMean' + ch] = '%+.2f' % p2.mean()
    numbers['precJointClosRepWidth' + ch] = '%.2f' % p2.std(ddof=1)
    numbers['precJointClosN' + ch] = '%d' % (len(p1) // len(con))


def jointFigure(conn, cor, cor310, ch):
    """The 64 connected correlations of the simulation with their expected uncertainty per 100 fb^-1 and for the full
    Run 3 luminosity (entries without information not drawn)."""
    import matplotlib.pyplot as plt
    import anPaths
    import cmsplot
    cmsplot.style()
    fig, ax = plt.subplots(figsize=(14, 7))
    x = np.arange(64)
    ax.axhline(0, color='gray', lw=1)
    ok = np.isfinite(cor.ravel())
    ax.errorbar(x[ok] - 0.15, conn.ravel()[ok], yerr=cor.ravel()[ok], fmt='o', ms=4, label=r'uncertainty per 100 fb$^{-1}$')
    ax.errorbar(x[ok] + 0.15, conn.ravel()[ok], yerr=cor310.ravel()[ok], fmt='s', ms=4,
                label=r'uncertainty for %.0f fb$^{-1}$' % RUN3)
    ax.set_xlabel(r'correlation index $8(a-1)+(b-1)$ (hadronic $a$, leptonic $b$)')
    ax.set_ylabel(r'connected correlation $\Theta_{ab}-\Theta_{a0}\Theta_{0b}$')
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'precision_joint_' + ch))


def jointTemplateTerm(G, Nn, reps, Theta, cov, sData):
    """Template term of the joint fit, as in single(): the spread of the fits of the expected means with the replica
    responses, the entries without information (inf in sData) fixed at Theta; inf for those."""
    free = joint.freeIndex()
    con = free[np.isfinite(sData)]
    gbar = joint.ratioMean(G, Nn, Theta)
    fits = []
    for g, n in reps:
        try:
            fits.append(joint.fitRatio(gbar, cov, g, n, free=con, start=Theta)[0].ravel()[con])
        except (RuntimeError, np.linalg.LinAlgError):
            fits.append(np.full(len(con), np.nan))
    fits = np.array(fits)
    nOk = np.sum(np.all(np.isfinite(fits), axis=1))
    if nOk < len(reps) // 2:              # a template term from a few replicas would look like (or hide) no information
        raise RuntimeError('jointTemplateTerm: only %d of %d replica fits converged' % (nOk, len(reps)))
    out = np.full(len(free), np.inf)
    out[np.isfinite(sData)] = np.nanstd(fits, axis=0, ddof=1)
    return out, len(reps) - nOk


def single(g, th, ph, w, r0, free, rng):
    """Total precision per ttcommon.LUMI: the debiased data term and, in quadrature, the template term (spread of the
    fits of the expected means with the replica responses); inf where the observables do not constrain a parameter."""
    t0 = polar.paramsToTheta(r0)
    resp = polar.responseMatrix(g, th, ph, np.ones(len(th)), r0, w)
    reps = polar.responseReplicas(g, th, ph, np.ones(len(th)), r0, w, nboot=NBOOT, rng=rng)
    cov = covOfMeans(g, w)
    sData = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t0, cov, free))
    # the replica fits free only the constrained parameters, as precisionFromInformation does for the data term
    con = [p for p, x in zip(free, sData) if np.isfinite(x)]
    fixed = {p: t0[polar.THETA.index(p)] for p in polar.THETA if p not in con}
    gbar = resp.mean(t0)
    fits = np.array([polar.fitTheta(gbar, cov, r, con, fixed)[0] for r in reps])
    sTempl = np.full(len(free), np.inf)
    sTempl[[free.index(p) for p in con]] = fits.std(axis=0, ddof=1)
    return np.where(np.isfinite(sData), np.hypot(sData, sTempl), np.inf), sTempl


def harm(th, ph, even=True):
    c, s = np.cos(th), np.sin(th)
    h = [(3 * c * c - 1) / 2, s * s * np.cos(2 * ph), s * s * np.sin(2 * ph), s * c * np.cos(ph), s * c * np.sin(ph)]
    return np.array(h if even else h + [c, s * np.cos(ph), s * np.sin(ph)])


def main():
    rng = np.random.default_rng(11)
    numbers, rows, jrows, oddAll, binRows = {}, [], [], [], []
    rec.setColumns(COLUMNS)
    d = load()
    numbers['precNTempl'] = '%d' % len(d['w'])
    E = rec.cols(d, 'E3d', rec.EVEN_EST, slice(None))
    Q = rec.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))
    thl, phl = tc.leptonicAngles(d, 'small')
    ok = np.all(np.isfinite(E), axis=0) & np.all(np.isfinite(Q), axis=0) & np.isfinite(thl) & np.isfinite(phl)
    d = {k: v[ok] for k, v in d.items()}
    E, Q, thl, phl = E[:, ok], Q[:, ok], thl[ok], phl[ok]
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        k = np.sign(d['V_id']) == sgn
        th, ph, w = d['thetaStar'][k], d['phiStar'][k], d['w'][k]
        dk = {key: x[k] for key, x in d.items()}
        r0 = tc.productionRhoHP(TEMPLATES[0], sgn)
        numbers['precYield' + ch] = '%.0f' % w.sum()
        numbers['precNTempl' + ch] = '%d' % k.sum()
        numbers['precTemplRatio' + ch] = '%.1f' % (k.sum() / w.sum())
        Qp = Q[:, k][:, rng.permutation(k.sum())]
        res = {
            'E1C energy flow (odd fixed)': single(E[:, k], th, ph, w, r0, polar.EVEN, rng),
            'E1C energy + charge flow': evenOdd(np.vstack([E[:, k], Q[:, k]]), th, ph, w, r0, rng),
            '\\quad control: charge flow permuted': evenOdd(np.vstack([E[:, k], Qp]), th, ph, w, r0, rng),
            'ideal, quark not known (even harmonics)': single(harm(th, ph), th, ph, w, r0, polar.EVEN, rng),
            'ideal, quark known (all harmonics)': single(harm(th, ph, False), th, ph, w, r0, polar.THETA, rng)}
        # leptonic W: response by reweighting its own (hard-process) decay angles
        thL, phL = d['hp_Wl_theta'][k], d['hp_Wl_phi'][k]
        r0l = tc.productionRhoLepHP(TEMPLATES[0], sgn)     # before the lepton requirements, which depend on its decay
        res['leptonic $W$, smaller $|p_z^\\nu|$'] = single(tc.dual(thl[k], phl[k])[1:], thL, phL, w, r0l, polar.THETA,
                                                           rng)
        thT, phT = tc.leptonicAngles(dk, 'top')
        okT = np.isfinite(thT) & np.isfinite(phT)
        res['leptonic $W$, top-mass choice of $p_z^\\nu$'] = single(tc.dual(thT[okT], phT[okT])[1:], thL[okT], phL[okT],
                                                                      w[okT], r0l, polar.THETA, rng)
        thC, phC = closerAngles(dk)
        res['leptonic $W$, solution closer to the truth'] = single(tc.dual(thC, phC)[1:], thL, phL, w, r0l, polar.THETA,
                                                                   rng)
        res['leptonic $W$, ideal (true $\\nu$)'] = single(tc.dual(thL, phL)[1:], thL, phL, w, r0l, polar.THETA, rng)
        if len(TEMPLATES) > 2:
            templateCheck(numbers, ch, E[:, k], th, ph, w, d['sample'][k], r0, polar.EVEN,
                          np.random.default_rng([29, sgn + 1]))     # own stream: the other results keep theirs
            templateCheck(numbers, ch, np.vstack([E[:, k], Q[:, k]]), th, ph, w, d['sample'][k], r0,
                          list(polar.THETA), np.random.default_rng([31, sgn + 1]), 'All',
                          ('rho_00', 'Re_D', 'Re_S', 'Im_S'))
        perBin(binRows, numbers, ch, sgn, E, d, k, np.random.default_rng([37, sgn + 1]))   # own stream
        tl = res['leptonic $W$, smaller $|p_z^\\nu|$']
        numbers['precLepDataRhoZero' + ch] = '%.4f' % np.sqrt(tl[0][0] ** 2 - tl[1][0] ** 2)
        templ = {name: v[1] for name, v in res.items()}
        res = {name: v[0] for name, v in res.items()}
        numbers['precTemplFracRhoZero' + ch] = '%.0f' % (100 * (templ['E1C energy flow (odd fixed)'][0] /
                                                                res['E1C energy flow (odd fixed)'][0]) ** 2)
        for name, s in res.items():
            cells = ['$%.4f$' % x if np.isfinite(x) else 'no inf.' for x in s]
            cells += [''] * (8 - len(cells))
            rows.append('%s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if name.startswith('E1C energy flow') else '',
                                               name, ' & '.join(cells)))
        tag = {'E1C energy flow (odd fixed)': 'Even', 'E1C energy + charge flow': 'All',
               '\\quad control: charge flow permuted': 'Perm', 'ideal, quark not known (even harmonics)': 'IdealEven',
               'ideal, quark known (all harmonics)': 'IdealAll', 'leptonic $W$, smaller $|p_z^\\nu|$': 'Lep',
               'leptonic $W$, top-mass choice of $p_z^\\nu$': 'LepTop', 'leptonic $W$, solution closer to the truth': 'LepBest',
               'leptonic $W$, ideal (true $\\nu$)': 'LepIdeal'}
        oddAll += [x for x in res['E1C energy + charge flow'][5:] if np.isfinite(x)]
        for name, s in res.items():
            for a, pn in ((0, 'RhoZero'), (1, 'RePM'), (2, 'ImPM'), (3, 'ReD'), (4, 'ImD'), (5, 'Delta'), (6, 'ReS')):
                if a < len(s):
                    numbers['prec%s%s%s' % (tag[name], pn, ch)] = '%.4f' % s[a] if np.isfinite(s[a]) else '--'
        rows.append('\\addlinespace')
        # (c) joint matrix
        lhe = tc.productionJointHP(TEMPLATES[0], sgn)
        w1, w2 = joint.basisDensities(th, ph, 1.0), joint.basisDensities(thL, phL, 1.0)
        wGen = joint.generatorDensity(w1, w2, lhe)
        hadObs = np.vstack([E[:, k], Q[:, k], np.ones(k.sum())])
        lepObs = np.vstack([tc.dual(thl[k], phl[k])[1:], np.ones(k.sum())])
        for jname, lo in (('E1C', lepObs), ('control: events paired at random', lepObs[:, rng.permutation(k.sum())])):
            obs = (hadObs[:, None, :] * lo[None, :, :]).reshape(-1, k.sum())[:-1]
            G, Nn = joint.ratioTemplates(obs, w1, w2, wGen, w)
            reps = joint.ratioTemplateReplicas(obs, w1, w2, wGen, w, nboot=NBOOT, rng=rng)
            cov = covOfMeans(obs, w)
            info = joint.debiasedInformation(G, Nn, reps, lhe, cov)
            sData = polar.precisionFromInformation(info).reshape(-1)
            sTempl, nFail = jointTemplateTerm(G, Nn, reps, lhe, cov, sData)
            s = np.hypot(sData, sTempl)
            full = np.full(81, np.nan)
            full[joint.freeIndex()] = s
            S = full.reshape(9, 9)
            conn = lhe[1:, 1:] - np.outer(lhe[1:, 0], lhe[0, 1:])
            had, lep, cor = S[1:, 0], S[0, 1:], S[1:, 1:]
            nSig = int(np.sum(np.abs(conn) > 3 * cor))
            key = 'E' if jname == 'E1C' else 'Ctrl'
            numbers['precJoint%sNSig%s' % (key, ch)] = '%d' % nSig
            numbers['precJoint%sTemplFail%s' % (key, ch)] = '%d' % nFail
            numbers['precJoint%sCorMedian%s' % (key, ch)] = '%.3f' % np.nanmedian(np.where(np.isfinite(cor), cor, np.nan))
            numbers['precJoint%sNUnc%s' % (key, ch)] = '%d' % int(np.sum(~np.isfinite(cor)))
            if key == 'E':
                # the single-W entries (Theta_0j leptonic, Theta_i0 hadronic) with the 64 correlations fixed: positions
                # in the free list (Theta.ravel() index - 1)
                oneW = np.array(list(range(8)) + [9 * i - 1 for i in range(1, 9)])
                sub = polar.Information(np.asarray(info)[np.ix_(oneW, oneW)], info.noise[np.ix_(oneW, oneW)])
                sFix = polar.precisionFromInformation(sub)
                # only the eight leptonic entries free (the hadronic single-W entries fixed as well)
                lepW = np.arange(8)
                sLep = polar.precisionFromInformation(polar.Information(np.asarray(info)[np.ix_(lepW, lepW)],
                                                                        info.noise[np.ix_(lepW, lepW)]))
                # the joint machinery with the leptonic observables alone must reproduce the single-W data term
                obsL = lepObs[:-1]
                GL, NL = joint.ratioTemplates(obsL, w1, w2, wGen, w)
                repsL = joint.ratioTemplateReplicas(obsL, w1, w2, wGen, w, nboot=NBOOT, rng=np.random.default_rng([79, sgn + 1]))
                infoL = joint.debiasedInformation(GL, NL, repsL, lhe, covOfMeans(obsL, w))
                sLepObs = polar.precisionFromInformation(polar.Information(np.asarray(infoL)[np.ix_(lepW, lepW)],
                                                                           infoL.noise[np.ix_(lepW, lepW)]))
                numbers['precJointLepObsRhoZero' + ch] = '%.4f' % sLepObs[0] if np.isfinite(sLepObs[0]) else '--'
                for nm, j in (('RhoZero', 0), ('ReD', 3)):
                    numbers['precJointLepOnly%s%s' % (nm, ch)] = '%.4f' % sLep[j] if np.isfinite(sLep[j]) else '--'
                    numbers['precJointLepFix%s%s' % (nm, ch)] = '%.4f' % sFix[j] if np.isfinite(sFix[j]) else '--'
                    numbers['precJointLepFree%s%s' % (nm, ch)] = '%.4f' % sData[j] if np.isfinite(sData[j]) else '--'
                # the full Run 3 luminosity: the data term shrinks as 1/sqrt(L), the template term does not
                s310 = np.hypot(sData / np.sqrt(RUN3 / tc.LUMI), sTempl)
                f310 = np.full(81, np.nan)
                f310[joint.freeIndex()] = s310
                cor310 = f310.reshape(9, 9)[1:, 1:]
                numbers['precJointENSigRun' + ch] = '%d' % int(np.sum(np.abs(conn) > 3 * cor310))
                jointClosure(numbers, ch, G, Nn, reps, lhe, cov, sData, sTempl, np.random.default_rng([71, sgn + 1]))
                jointHalves(numbers, ch, obs, w1, w2, wGen, w, d['half'][k], sgn, sData, np.random.default_rng([73, sgn + 1]))
                unc = [(a, b) for a in range(8) for b in range(8) if not np.isfinite(cor[a, b])]
                numbers['precJointUncList' + ch] = ', '.join('(%s, %s)' % (NAMES[a], NAMES[b]) for a, b in unc)
                jointFigure(conn, cor, cor310, ch)
            jrows.append('%s & %s & %s & %s & %s & %d & %d \\\\' % (
                '$W^%s_{\\mathrm{had}}$' % '+-'[sgn < 0] if jname == 'E1C' else '', jname,
                fmtRange(had[:5]), fmtRange(lep), fmtRange(cor), int(np.sum(~np.isfinite(cor))), nSig))
    if oddAll:
        numbers['precOddMin'], numbers['precOddMax'] = '%.2f' % min(oddAll), '%.2f' % max(oddAll)
    with open('precision_table_single.tex', 'w') as f:
        f.write('%% Generated by make_precision.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 8 + '}\n\\toprule\n')
        f.write('$W$ & observables & %s \\\\\n\\midrule\n' % ' & '.join(NAMES))
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('precision_table_joint.tex', 'w') as f:
        f.write('%% Generated by make_precision.py; do not edit.\n\\begin{tabular}{llccccc}\n\\toprule\n')
        f.write('Configuration & observables & $\\sigma(\\Theta_{a0})$, even & $\\sigma(\\Theta_{0b})$ & '
                '$\\sigma(\\Theta_{ab})$, $a,b\\geq1$ & unconstrained & connected $>3\\sigma$ \\\\\n\\midrule\n')
        f.write('\n'.join(jrows) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('precision_table_bins.tex', 'w') as f:
        f.write('%% Generated by make_precision.py; do not edit.\n\\begin{tabular}{lllrcc}\n\\toprule\n')
        f.write('$W$ & bin of & range & events / $100\\fbinv$ & $\\sigma(\\rhoz)$ (template) & $\\sigma(\\Re D)$ (template) '
                '\\\\\n\\midrule\n')
        f.write('\n'.join(binRows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_precision.tex', numbers, __file__)


def closerAngles(d):
    """Leptonic-W helicity angles with the neutrino p_z solution closer to the true one (an ideal choice)."""
    from bvana import neutrino
    lep, nu, _, nuIsF = tc.leptonicSide(d)
    pz1, pz2, _ = neutrino.solutions(lep, nu[1], nu[2], tc.MW)
    nr = neutrino.p4(nu[1], nu[2], np.where(np.abs(pz1 - nu[3]) < np.abs(pz2 - nu[3]), pz1, pz2))
    return spin.helicityAnglesP4(lep + nr, np.where(nuIsF, nr, lep))


def fmtRange(x):
    x = np.ravel(x)
    x = x[np.isfinite(x)]
    return '--' if not len(x) else '%.3f--%.3f' % (x.min(), x.max())


if __name__ == '__main__':
    main()
