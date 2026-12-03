"""Validation of the decay-angle reweighting (review item 2.1) with polarized tt l+jets samples.

Environment: coffea container (analysis/condor.py IMAGE; scikit-learn), PYTHONPATH=<repo>/analysis:
<repo>/.claude/skills/cms-plotting:<this directory>; minutes on an interactive node.
Inputs: vpolcommon.RECORDS/<sample>_tt.npz, _jets.npz, _variants.npz, _truth.npz of TTsemi_chain (unpolarized decay
chain), TTsemi_W0 (hadronic W longitudinal), TTsemi_WT (hadronic W transverse); same process, cuts (hadronic-W pT > 180
GeV from its quarks) and generator, MadGraph helicities defined in the tt rest frame ('frame F').
Per hadronic-W charge:
A. Event level (truth). rho_F of each sample from the frame-F angles. The chain is reweighted to each polarized
   sample (i) uniformly: u = W_{rho_pol}(Omega_F) / W_{rho_chain}(Omega_F) with the samples' inclusive rho_F; (ii)
   locally (W0 only): v = rho^F_00(Phi) W_{00}(Omega_F) / W_top(Omega), the ratio |M_0|^2 / |M|^2 of the narrow-width
   factorisation for the W of an unpolarized top: W_top is the decay density with rho = diag(F+, F0, F-) about the W
   direction in the top rest frame (F of the chain, per charge), rho^F_00 = F0 cos^2 alpha + (F+ + F-) sin^2 alpha / 2
   its longitudinal fraction about the frame-F axis (alpha: angle between the two axes in the W rest frame). It
   neglects the top polarization given the rest of the event (tt spin correlations), which the leptonic angles test.
   The reweighted chain is compared
   with the polarized sample in decay angles (frame F, lab, top frame, leptonic W) and production variables:
   chi^2 / ndf of the unit-area histograms (both samples' statistical errors).
B. Jet level: the same comparison for the hadronic-W E1C estimators of matched W jets (true W pT 200-450 GeV,
   |eta| < 2.4), and a classifier two-sample test: area under the ROC curve of gradient-boosted trees separating the
   polarized sample from the reweighted chain on (Phi, lab angles, estimators), on held-out events (0.5 if the
   reweighting reproduces the sample; the error from the held-out size).
C. Extraction bias: the polarized samples fitted as pseudo-data (all eight parameters, lab helicity frame, linear
   moments) with the response of the chain (inclusive in the window, and as four W pT bins); bias against the
   pseudo-data's own truth, in units of the fit uncertainty (pseudo-data and template statistics).
Outputs: reweight_table_dist.tex, reweight_table_fit.tex, numbers_reweight.tex,
<figures>/reweight_<var>_<charge>.pdf/png (W0, chain reweighted uniformly and locally; ratio to W0).
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import make_estimators as me
import ttcommon as tc
import vpolcommon as vc
from bvana import joint, polar, spin

CHAIN, POL = 'TTsemi_chain', {'W0': 'TTsemi_W0', 'WT': 'TTsemi_WT'}
MACRO = {'W0': 'Long', 'WT': 'Trans'}                 # macro names are letters only
NBOOT = 20
NB = 20
PT_BINS = [200, 250, 300, 360, 450]


def p4(d, prefix):
    return spin.p4(d[prefix + 'pt'], d[prefix + 'eta'], d[prefix + 'phi'], d[prefix + 'mass'])


def eventVars(t):
    """Production features Phi and the observables compared, per event."""
    th, tl, Wh = p4(t, 'th_'), p4(t, 'tl_'), p4(t, 'Wh_')
    tt = th + tl
    bf = tt[1:] / tt[0]
    thT = spin.boost(th, bf)
    cosTop = thT[3] / np.linalg.norm(thT[1:], axis=0)               # top scattering angle in the tt frame
    mtt = np.sqrt(np.clip(tt[0] ** 2 - np.sum(tt[1:] ** 2, axis=0), 0, None))
    WinT = spin.boost(Wh, th[1:] / th[0])                            # W in its top's rest frame
    topDir = th[1:] / np.linalg.norm(th[1:], axis=0)
    cosWtop = np.sum(WinT[1:] * topDir, axis=0) / np.linalg.norm(WinT[1:], axis=0)
    dphi = (t['Wh_phi'] - t['Wl_phi'] + np.pi) % (2 * np.pi) - np.pi
    phi = np.array([t['Wh_pt'], t['Wh_eta'], t['th_pt'], t['th_eta'], t['tl_pt'], t['tl_eta'], cosTop, mtt, cosWtop,
                    dphi])
    obs = {'cos_F': t['Wh_cosThetaTT'], 'phi_F': t['Wh_phiTT'], 'cos_lab': t['Wh_cosTheta'], 'phi_lab': t['Wh_phiStar'],
           'cos_top': t['Wh_cosThetaTop'], 'cos_lep': t['Wl_cosTheta'], 'W_pt': t['Wh_pt'], 'W_eta': t['Wh_eta'],
           'top_pt': t['th_pt'], 'm_tt': mtt, 'cosWtop': cosWtop, 'dphi_WW': dphi}
    return phi, obs


LABELS = {'cos_F': r'$\cos\theta$ (frame F)', 'phi_F': r'$\phi$ (frame F)', 'cos_lab': r'$\cos\theta$ (lab)',
          'phi_lab': r'$\phi$ (lab)', 'cos_top': r'$\cos\theta$ (top frame)', 'cos_lep': r'$\cos\theta_\ell$ (lab)',
          'W_pt': r'$p_T^W$ [GeV]', 'W_eta': r'$\eta^W$', 'top_pt': r'$p_T^t$ [GeV]', 'm_tt': r'$m_{t\bar t}$ [GeV]',
          'cosWtop': r'$\cos(W, t)$ in the top frame', 'dphi_WW': r'$\Delta\phi(W_h, W_\ell)$',
          'P2': r'$\hat P_2$', 'cos2phi': r'$\widehat{\cos2\phi}$', 'D_cos': r'$\hat D_{\cos}$', 'Qz': r'$Q_z$'}


def hist(x, w, edges):
    h = np.histogram(x, edges, weights=w)[0]
    v = np.histogram(x, edges, weights=w * w)[0]
    s = w.sum()
    return h / s, np.sqrt(v) / s


def chi2(a, b, edges):
    ha, ea = hist(*a, edges)
    hb, eb = hist(*b, edges)
    e2 = ea ** 2 + eb ** 2
    ok = e2 > 0
    return np.sum((ha - hb)[ok] ** 2 / e2[ok]), ok.sum() - 1


def edgesFor(x):
    return np.quantile(x, np.linspace(0, 1, NB + 1))


def auc(xA, wA, xB, wB):
    """Held-out ROC AUC of a classifier separating A from B, with its statistical error (Hanley-McNeil)."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    rng = np.random.default_rng(3)
    X = np.concatenate([xA, xB], axis=1).T
    y = np.concatenate([np.ones(xA.shape[1]), np.zeros(xB.shape[1])])
    w = np.concatenate([wA / wA.sum(), wB / wB.sum()])
    train = rng.random(len(y)) < 0.5
    clf = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, early_stopping=True, random_state=1)
    clf.fit(X[train], y[train], sample_weight=w[train])
    s = clf.predict_proba(X[~train])[:, 1]
    A = roc_auc_score(y[~train], s, sample_weight=w[~train])
    nA, nB = (y[~train] == 1).sum(), (y[~train] == 0).sum()
    q1, q2 = A / (2 - A), 2 * A * A / (1 + A)
    err = np.sqrt((A * (1 - A) + (nA - 1) * (q1 - A * A) + (nB - 1) * (q2 - A * A)) / (nA * nB))
    return A, err


def fitWithTemplateStat(gC, dC, okC, rgen, gbar, cov):
    """Fit and its covariance including the template statistics (Poisson bootstrap of the response sample)."""
    def fit(w):
        resp = polar.responseMatrix(gC[:, okC], dC['thetaStar'][okC], dC['phiStar'][okC], np.ones(okC.sum()), rgen, w)
        return polar.fitTheta(gbar, cov, resp, polar.THETA)
    val, vcov = fit(dC['w'][okC])
    rng = np.random.default_rng(9)
    boots = np.array([fit(dC['w'][okC] * rng.poisson(1.0, okC.sum()))[0] for _ in range(NBOOT)])
    return val, np.diag(vcov) + boots.var(axis=0, ddof=1)


def jetData(sample, sgn):
    d = tc.loadJets(sample)
    return {k: v[np.sign(d['V_id']) == sgn] for k, v in d.items()}


def jetPhi(d):
    t = {k[3:]: v for k, v in d.items() if k.startswith('tt_')}
    return eventVars(t)


def main():
    cmsplot.style()
    numbers, distRows, fitRows = {}, [], []
    lo, hi = tc.PT_RANGE
    for charge, sgn in (('plus', 1), ('minus', -1)):
        lab = '$W^+$' if sgn > 0 else '$W^-$'
        tC = tc.loadTT(CHAIN)
        tC = {k: v[np.sign(tC['Wh_id']) == sgn] for k, v in tC.items()}
        phiC, obsC = eventVars(tC)
        thF, phF = np.arccos(tC['Wh_cosThetaTT']), tC['Wh_phiTT']
        rC = spin.extract(thF, phF, 1.0, tC['w'])[0]
        # local production density of the W from an unpolarized top: diagonal (F+, F0, F-) about the W direction in
        # the top frame; its longitudinal fraction about the frame-F axis follows from the angle alpha between the two
        # axes in the W rest frame
        Fchain = spin.extract(np.arccos(tC['Wh_cosThetaTop']), tC['Wh_phiTop'], 1.0, tC['w'])[0]
        Fchain = np.where(np.arange(9) < 3, Fchain, 0.0)
        Wh, th_, tl_ = p4(tC, 'Wh_'), p4(tC, 'th_'), p4(tC, 'tl_')
        bW = Wh[1:] / Wh[0]
        uTop, uTT = spin.boost(th_, bW)[1:], spin.boost(th_ + tl_, bW)[1:]
        cosA = np.sum(uTop * uTT, 0) / np.linalg.norm(uTop, axis=0) / np.linalg.norm(uTT, axis=0)
        rho00F = Fchain[1] * cosA ** 2 + (Fchain[0] + Fchain[2]) * (1 - cosA ** 2) / 2
        numbers['rwFzeroChain%s' % charge] = '%.3f' % Fchain[1]
        for tag, smp in POL.items():
            tP = tc.loadTT(smp)
            tP = {k: v[np.sign(tP['Wh_id']) == sgn] for k, v in tP.items()}
            _, obsP = eventVars(tP)
            rP, cP = spin.extract(np.arccos(tP['Wh_cosThetaTT']), tP['Wh_phiTT'], 1.0, tP['w'])
            tPth = polar.paramsToTheta(rP)
            eP = np.sqrt(np.diag(np.stack([polar.paramsToTheta(np.eye(9)[a]) - polar.paramsToTheta(np.zeros(9))
                                           for a in range(9)], 1) @ cP @ np.stack(
                [polar.paramsToTheta(np.eye(9)[a]) - polar.paramsToTheta(np.zeros(9)) for a in range(9)], 1).T))
            numbers['rwRhoF%s%s' % (MACRO[tag], charge)] = '%.4f' % tPth[0]
            numbers['rwRhoFErr%s%s' % (MACRO[tag], charge)] = '%.4f' % eP[0]
            numbers['rwMaxOffF%s%s' % (MACRO[tag], charge)] = '%.1f' % np.max(np.abs(tPth[1:] / eP[1:]))
            target = rP if tag == 'WT' else polar.thetaToParams(np.eye(8)[0])
            u = tC['w'] * polar.decayDensity(thF, phF, target, 1.0) / polar.decayDensity(thF, phF, rC, 1.0)
            weights = {'uniform': (u, np.ones(len(u), bool))}
            if tag == 'W0':
                k = np.ones(len(u), bool)
                Wtop = polar.decayDensity(np.arccos(tC['Wh_cosThetaTop']), tC['Wh_phiTop'], Fchain, 1.0)
                v = tC['w'] * rho00F * polar.decayDensity(thF, phF, target, 1.0) / Wtop
                weights['local'] = (v, k)
            for wname, (wt, k) in weights.items():
                ess = wt[k].sum() ** 2 / (wt[k] ** 2).sum() / k.sum()
                cells = []
                for var in ('cos_F', 'phi_F', 'cos_lab', 'phi_lab', 'cos_top', 'cos_lep', 'W_pt', 'top_pt', 'm_tt',
                            'cosWtop'):
                    e = edgesFor(obsP[var])
                    c2, ndf = chi2((obsP[var], tP['w']), (obsC[var][k], wt[k]), e)
                    cells.append('%.0f' % c2)
                    numbers['rwChi%s%s%s%s' % (MACRO[tag], wname.capitalize(), var.replace('_', '').replace('cos', 'Cos')
                                               .replace('phi', 'Phi').replace('pt', 'Pt').replace('mtt', 'Mtt'),
                                               charge)] = '%.0f' % c2
                distRows.append('%s & %s & %s & %.2f & %s \\\\' % (lab, tag, wname, ess, ' & '.join(cells)))
                if charge == 'plus':
                    for var in ('cos_F', 'cos_lab', 'W_pt', 'cosWtop'):
                        fig, ax, rax = cmsplot.figure(ratio=True)
                        e = edgesFor(obsP[var])
                        hP, eP_ = hist(obsP[var], tP['w'], e)
                        hR, eR = hist(obsC[var][k], wt[k], e)
                        ctr = (e[1:] + e[:-1]) / 2
                        ax.errorbar(ctr, hP, eP_, fmt='o', color='k', label='%s sample' % tag)
                        ax.errorbar(ctr, hR, eR, fmt='s', mfc='none', color='#3f90da',
                                    label='chain reweighted (%s)' % wname)
                        ax.set_ylabel('Fraction / bin')
                        cmsplot.label(ax)
                        cmsplot.legend(ax)
                        rax.errorbar(ctr, hR / hP, np.hypot(eR / hP, hR * eP_ / hP ** 2), fmt='s', color='#3f90da')
                        rax.axhline(1, color='k', lw=1)
                        rax.set_ylabel('Ratio to %s' % tag)
                        rax.set_xlabel(LABELS[var])
                        cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'reweight_%s_%s_%s' % (tag, wname, var)))
        # B. jet level, and C. extraction bias
        dC = jetData(CHAIN, sgn)
        phiJC, _ = jetPhi(dC)
        tCh = vc.load(CHAIN, 'truth')
        tCh = {k: v[np.sign(tCh['V_id']) == sgn] for k, v in tCh.items()}
        rgen = vc.productionRho('TTsemi', tCh, lo, hi)[0]
        g0 = me.cols(dC, 'E3d', me.EVEN_EST, slice(None))
        gq = me.cols(dC, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))
        gC = np.concatenate([g0, gq])
        okC = np.all(np.isfinite(gC), axis=0)
        thF_C, phF_C = np.arccos(dC['tt_Wh_cosThetaTT']), dC['tt_Wh_phiTT']
        rCF = spin.extract(np.arccos(tC['Wh_cosThetaTT']), tC['Wh_phiTT'], 1.0, tC['w'])[0]
        for tag, smp in POL.items():
            dP = jetData(smp, sgn)
            gP = np.concatenate([me.cols(dP, 'E3d', me.EVEN_EST, slice(None)),
                                 me.cols(dP, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))])
            okP = np.all(np.isfinite(gP), axis=0)
            tP = tc.loadTT(smp)
            tP = {k: v[np.sign(tP['Wh_id']) == sgn] for k, v in tP.items()}
            rPF = spin.extract(np.arccos(tP['Wh_cosThetaTT']), tP['Wh_phiTT'], 1.0, tP['w'])[0]
            target = rPF if tag == 'WT' else polar.thetaToParams(np.eye(8)[0])
            u = dC['w'] * polar.decayDensity(thF_C, phF_C, target, 1.0) / polar.decayDensity(thF_C, phF_C, rCF, 1.0)
            phiJP, _ = jetPhi(dP)
            xP = np.concatenate([phiJP, [dP['cosTheta'], dP['phiStar']], gP])[:, okP]
            xC = np.concatenate([phiJC, [dC['cosTheta'], dC['phiStar']], gC])[:, okC]
            A, Ae = auc(xP, dP['w'][okP], xC, u[okC])
            Ad, Ade = auc(np.concatenate([[dP['cosTheta'], dP['phiStar']], gP])[:, okP], dP['w'][okP],
                          np.concatenate([[dC['cosTheta'], dC['phiStar']], gC])[:, okC], u[okC])
            numbers['rwAUC%s%s' % (MACRO[tag], charge)] = '%.3f' % A
            numbers['rwAUCDecay%s%s' % (MACRO[tag], charge)] = '%.3f' % Ad
            jc = []
            for name, row in (('P2', 0), ('cos2phi', 1), ('D_cos', 5), ('Qz', 7)):
                e = edgesFor(gP[row][okP])
                c2, ndf = chi2((gP[row][okP], dP['w'][okP]), (gC[row][okC], u[okC]), e)
                jc.append('%.0f' % c2)
            # C. fit of the polarized jets with the chain response (lab frame), inclusive and in pT bins
            tPt = vc.load(smp, 'truth')
            tPt = {k: v[np.sign(tPt['V_id']) == sgn] for k, v in tPt.items()}
            truthP, covP = vc.productionRho('TTsemi', tPt, lo, hi)
            tTruth = polar.paramsToTheta(truthP)
            gbar, cov = polar.meanAndCov(gP[:, okP], dP['w'][okP])
            val, var = fitWithTemplateStat(gC, dC, okC, rgen, gbar, cov)
            pullIncl = (val - tTruth) / np.sqrt(var)
            # binned: per W pT bin response and fit, combined by inverse variance
            vals, ivs = [], []
            for blo, bhi in zip(PT_BINS[:-1], PT_BINS[1:]):
                kc = okC & (dC['V_pt'] >= blo) & (dC['V_pt'] < bhi)
                kp = okP & (dP['V_pt'] >= blo) & (dP['V_pt'] < bhi)
                rb = vc.productionRho('TTsemi', tCh, blo, bhi)[0]
                gb, cv = polar.meanAndCov(gP[:, kp], dP['w'][kp])
                v_, var_ = fitWithTemplateStat(gC, dC, kc, rb, gb, cv)
                vals.append(v_ - polar.paramsToTheta(vc.productionRho('TTsemi', tPt, blo, bhi)[0]))
                ivs.append(1 / var_)
            vals, ivs = np.array(vals), np.array(ivs)
            pullBin = (vals * ivs).sum(0) / ivs.sum(0) / np.sqrt(1 / ivs.sum(0))    # combined bias over its error
            fitRows.append('%s & %s & %s & %s & %s \\\\' % (
                lab, tag, ' & '.join('$%+.1f$' % p for p in pullIncl), ' & '.join('$%+.1f$' % p for p in pullBin),
                '$%.3f \\pm %.3f$ / $%.3f \\pm %.3f$' % (A, Ae, Ad, Ade)))
            numbers['rwMaxPullIncl%s%s' % (MACRO[tag], charge)] = '%.1f' % np.max(np.abs(pullIncl))
            numbers['rwMaxPullBin%s%s' % (MACRO[tag], charge)] = '%.1f' % np.max(np.abs(pullBin))
            numbers['rwBiasRhoZero%s%s' % (MACRO[tag], charge)] = '%+.3f' % (val[0] - tTruth[0])
            numbers['rwTruthRhoZero%s%s' % (MACRO[tag], charge)] = '%.3f' % tTruth[0]
            numbers['rwChainRhoZero%s' % charge] = '%.3f' % polar.paramsToTheta(rgen)[0]
            distRows.append('%s & %s & jets: uniform & -- & \\multicolumn{10}{l}{$\\chi^2$: $\\hat P_2$ %s, '
                            '$\\widehat{\\cos2\\phi}$ %s, $\\hat D_{\\cos}$ %s, $Q_z$ %s (ndf %d)} \\\\' %
                            (lab, tag, *jc, NB - 1))
        distRows.append('\\addlinespace')
    with open('reweight_table_dist.tex', 'w') as f:
        f.write('%% Generated by make_reweight.py; do not edit.\n\\begin{tabular}{lllc' + 'c' * 10 + '}\n\\toprule\n')
        f.write('$W_h$ & sample & reweighting & ESS & \\multicolumn{10}{c}{$\\chi^2$ (ndf %d): '
                '$\\cos\\theta_F$, $\\phi_F$, $\\cos\\theta_{\\mathrm{lab}}$, $\\phi_{\\mathrm{lab}}$, '
                '$\\cos\\theta_{\\mathrm{top}}$, $\\cos\\theta_\\ell$, $\\pt^W$, $\\pt^t$, $m_{t\\bar t}$, '
                '$\\cos(W,t)$} \\\\\n\\midrule\n' % (NB - 1))
        f.write('\n'.join(distRows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('reweight_table_fit.tex', 'w') as f:
        f.write('%% Generated by make_reweight.py; do not edit.\n\\resizebox{\\textwidth}{!}{\\begin{tabular}{ll' +
                'c' * 17 + '}\n\\toprule\n')
        f.write('$W_h$ & sample & \\multicolumn{8}{c}{pull, inclusive response} & '
                '\\multicolumn{8}{c}{pull, four $\\pt^W$ bins} & AUC: all / decay only \\\\\n'
                ' & & ' + ' & '.join(['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$',
                                      '$\\Delta$', '$\\Re S$', '$\\Im S$'] * 2) + ' & \\\\\n\\midrule\n')
        f.write('\n'.join(fitRows) + '\n\\bottomrule\n\\end{tabular}}\n')
    anNumbers.writeNumbers('numbers_reweight.tex', numbers, __file__)


if __name__ == '__main__':
    main()
