"""Projected statistical precision of the three targets, per W charge, at generator level with the selection that mirrors
the detector-level one (ttcommon.genSelection: leading candidate jet, soft-drop mass window), hard-process truth
(ttcommon.loadHP), W pT 200-450 GeV and |eta| < 2.4 of the hadronic W:
(a) the hadronic W: the five even parameters with the seven energy-flow E1C estimators (odd parameters fixed), and all
    eight with the energy-flow and the five charge-flow (kappa = 0.5) estimators; no-information control: the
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
Single-W precisions ((a), (b)) are the total of the debiased data term and the template term (the spread of the fits
of the expected means with the template replicas), in quadrature; joint precisions (c) are the data term only.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: vpolcommon.RECORDS/<sample>_{jets,variants,tt,lhe}.npz for the samples of TEMPLATES.
Outputs: precision_table_single.tex, precision_table_joint.tex, numbers_precision.tex.
"""
import sys

import numpy as np

import anNumbers
import make_estimators as me
import ttcommon as tc
from bvana import joint, polar, spin

TEMPLATES = sys.argv[1:] or ['TTsemi_chain']
NBOOT = 30
NAMES = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
         '$\\Im S$']


def load():
    parts = [tc.loadHP(s) for s in TEMPLATES]
    for p in parts:
        p['w'] = p['w'] / len(parts)
    keys = set.intersection(*(set(p) for p in parts))
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    k = (d['hp_Wh_pt'] >= tc.PT_RANGE[0]) & (d['hp_Wh_pt'] < tc.PT_RANGE[1]) & (np.abs(d['hp_Wh_eta']) < 2.4)
    return {key: x[k] for key, x in d.items()}


def covOfMeans(g, w):
    dg = g - np.average(g, axis=1, weights=w)[:, None]
    return (dg * w) @ dg.T / w.sum() / w.sum()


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
    numbers, rows, jrows, oddAll = {}, [], [], []
    d = load()
    numbers['precNTempl'] = '%d' % len(d['w'])
    E = me.cols(d, 'E3d', me.EVEN_EST, slice(None))
    Q = me.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))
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
            'E1C energy + charge flow, all eight free': single(np.vstack([E[:, k], Q[:, k]]), th, ph, w, r0, polar.THETA, rng),
            '\\quad control: charge flow permuted': single(np.vstack([E[:, k], Qp]), th, ph, w, r0, polar.THETA, rng),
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
        templ = {name: v[1] for name, v in res.items()}
        res = {name: v[0] for name, v in res.items()}
        numbers['precTemplFracRhoZero' + ch] = '%.0f' % (100 * (templ['E1C energy flow (odd fixed)'][0] /
                                                                res['E1C energy flow (odd fixed)'][0]) ** 2)
        for name, s in res.items():
            cells = ['$%.4f$' % x if np.isfinite(x) else 'unconstr.' for x in s]
            cells += [''] * (8 - len(cells))
            rows.append('%s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if name.startswith('E1C energy flow') else '',
                                               name, ' & '.join(cells)))
        tag = {'E1C energy flow (odd fixed)': 'Even', 'E1C energy + charge flow, all eight free': 'All',
               '\\quad control: charge flow permuted': 'Perm', 'ideal, quark not known (even harmonics)': 'IdealEven',
               'ideal, quark known (all harmonics)': 'IdealAll', 'leptonic $W$, smaller $|p_z^\\nu|$': 'Lep',
               'leptonic $W$, top-mass choice of $p_z^\\nu$': 'LepTop', 'leptonic $W$, solution closer to the truth': 'LepBest',
               'leptonic $W$, ideal (true $\\nu$)': 'LepIdeal'}
        oddAll += [x for x in res['E1C energy + charge flow, all eight free'][5:] if np.isfinite(x)]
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
            info = joint.debiasedInformation(G, Nn, reps, lhe, covOfMeans(obs, w))
            s = polar.precisionFromInformation(info).reshape(-1)
            full = np.full(81, np.nan)
            full[joint.freeIndex()] = s
            S = full.reshape(9, 9)
            conn = lhe[1:, 1:] - np.outer(lhe[1:, 0], lhe[0, 1:])
            had, lep, cor = S[1:, 0], S[0, 1:], S[1:, 1:]
            nSig = int(np.sum(np.abs(conn) > 3 * cor))
            key = 'E' if jname == 'E1C' else 'Ctrl'
            numbers['precJoint%sNSig%s' % (key, ch)] = '%d' % nSig
            numbers['precJoint%sCorMedian%s' % (key, ch)] = '%.3f' % np.nanmedian(np.where(np.isfinite(cor), cor, np.nan))
            numbers['precJoint%sNUnc%s' % (key, ch)] = '%d' % int(np.sum(~np.isfinite(cor)))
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
    anNumbers.writeNumbers('numbers_precision.tex', numbers, __file__)


def closerAngles(d):
    """Leptonic-W helicity angles with the neutrino p_z solution closer to the true one (an ideal choice)."""
    from bvana import neutrino
    lep, nu, _, nuIsF = tc.leptonicSide(d)
    pz1, pz2, _ = neutrino.solutions(lep, nu[1], nu[2], tc.MW)
    nr = neutrino.p4(nu[1], nu[2], np.where(np.abs(pz1 - nu[3]) < np.abs(pz2 - nu[3]), pz1, pz2))
    return tc.anglesOf(lep + nr, np.where(nuIsF, nr, lep))


def fmtRange(x):
    x = np.ravel(x)
    x = x[np.isfinite(x)]
    return '--' if not len(x) else '%.3f--%.3f' % (x.min(), x.max())


if __name__ == '__main__':
    main()
