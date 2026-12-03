"""Extraction of the hadronic W's spin-density matrix in tt l+jets from E1C estimators at generator level: closure
and projected statistical precision per W pT bin, compared with an ideal polarimeter (the true decay angles).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_jets.npz, _truth.npz.
Method (AN Section "Extraction"): bins of true W pT; events with even event number give the response
(bvana.polar.responseMatrix, reweighted from their production rho, vpolcommon.productionRho), odd ones the pseudo-data,
whose production rho is the truth; the fit is bvana.polar.fitTheta. Precision is scaled from the pseudo-data size to
the expected yield per vpolcommon.LUMI = 100 fb^-1 (LO cross section, generator level, no acceptance cut on the
lepton).
- Even parameters (energy-flow estimators, odd parameters fixed): both W charges pooled, exact because the energy flow
  does not distinguish q from qbar; closure with the pseudo-data reweighted to a shifted target.
- Odd parameters (all eight fitted, energy-flow and charge-flow estimators): per W charge (truth, response and jets of
  one charge), since Delta and Re S have opposite signs for W+ and W- and the charge-flow estimators depend on the
  charge, so a pooled reweighting would change the W+/W- mixture with the parameters.
Outputs: extraction_table_even.tex, extraction_table_odd.tex, extraction_table_kappa.tex, numbers_extraction.tex,
<figures>/extraction_sigma.pdf/png (left: sigma(rho_00), both charges; right: sigma(Delta) per charge; lower pads: E1C
over ideal; projections, no error bars).
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import vpolcommon as vc
from bvana import polar

AXIS, SET = 'jet', 'all'
EVEN_EST = ['P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin']
ODD_EST = ['Qz', 'Qdip_cos', 'Qdip_sin', 'sQdip_cos', 'sQdip_sin']
KAPPA = 0.5
EDGES = vc.PT_BINS + [np.inf]
SHIFT = np.array([0.1, 0.05, 0.0, 0.05, 0.0, 0.0, 0.0, 0.0])   # closure target minus production rho (THETA)
EVEN_SHOW = ['rho_00', 'Re_rho_pm', 'Re_D']


CH = 'TTsemi'
NUM = {200: 'TwoHundred', 300: 'ThreeHundred', 450: 'FourFifty', 700: 'SevenHundred', 1000: 'Thousand'}


def fmt(x):
    """Three decimals, four below 0.01."""
    return '%.3f' % x if x >= 0.01 else '%.4f' % x


ODD_SHOW = ['Delta', 'Re_S']


def estimators(d, k, kind, kappa=KAPPA):
    if kind == 'even':
        return np.array([d['%s_%s_%s' % (AXIS, SET, e)][k] for e in EVEN_EST])
    if kind == 'both':   # energy- and charge-weighted estimators together: all eight parameters
        return np.concatenate([estimators(d, k, 'even'),
                               np.array([d['%s_%s_k%g_%s' % (AXIS, SET, kappa, e)][k] for e in ODD_EST])])
    c, s, p = d['cosTheta'][k], np.sin(d['thetaStar'][k]), d['phiStar'][k]
    if kind == 'idealEven':
        return np.array([(3 * c * c - 1) / 2, np.cos(2 * p), np.sin(2 * p), s * c * np.cos(p), s * c * np.sin(p)])
    if kind == 'idealOdd':
        return np.array([c, s * np.cos(p), s * np.sin(p)])
    raise KeyError(kind)


def fit(d, w, sel, kind, free, rGenA, rGenB, kappa=KAPPA, nL=None, shift=None):
    """(values, cov, truth of the pseudo-data as THETA, sigma at nL) for the parameters `free`: response from the
    even-numbered events (reweighted from their production rho rGenA), pseudo-data from the odd ones, whose production
    rho rGenB is the truth. sigma: projected standard deviations for nL unweighted events, from the weighted per-jet
    covariance of the pseudo-data (None without nL). With shift (8, THETA), the pseudo-data are reweighted with their
    true decay angles to the target rho_B + shift, which is then the truth (a closure that the response cannot pass
    by construction)."""
    A = sel & (d['event'] % 2 == 0)
    B = sel & (d['event'] % 2 == 1)
    gA = estimators(d, A, kind, kappa)
    gB = estimators(d, B, kind, kappa)
    okA = np.all(np.isfinite(gA), axis=0)
    okB = np.all(np.isfinite(gB), axis=0)
    resp = polar.responseMatrix(gA[:, okA], d['thetaStar'][A][okA], d['phiStar'][A][okA], d['pMinus'][A][okA], rGenA,
                                w[A][okA])
    wB = w[B][okB]
    tB = polar.paramsToTheta(rGenB)
    if shift is not None:
        tB = tB + shift
        th, ph, pm = d['thetaStar'][B][okB], d['phiStar'][B][okB], d['pMinus'][B][okB]
        wB = wB * polar.decayDensity(th, ph, polar.thetaToParams(tB), pm) / polar.decayDensity(th, ph, rGenB, pm)
    gbar, cov = polar.meanAndCov(gB[:, okB], wB)
    tA = polar.paramsToTheta(rGenA)
    fixed = {p: tA[polar.THETA.index(p)] for p in polar.THETA if p not in free}
    if shift is not None:
        fixed = {p: tB[polar.THETA.index(p)] for p in fixed}
    val, V = polar.fitTheta(gbar, cov, resp, free, fixed)
    sig = None
    if nL is not None:
        dg = gB[:, okB] - gbar[:, None]
        perJet = (dg * wB) @ dg.T / wB.sum()
        t = tB.copy()
        t[[polar.THETA.index(p) for p in fixed]] = list(fixed.values())
        sig = np.sqrt(np.diag(polar.projectedCov(resp, t, perJet / nL, free)))
    return val, V, tB, sig


def main():
    cmsplot.style()
    numbers = {}
    evenRows, oddRows, kapRows = [], [], []
    fig, axs = plt.subplots(2, 2, figsize=(20, 10), sharex='col',
                            gridspec_kw={'height_ratios': [3, 1], 'hspace': 0.05, 'wspace': 0.3})
    pulls = []
    d = vc.load(CH, 'jets')
    t = vc.load(CH, 'truth')
    w = d['w']
    base = vc.channelSelection(CH, d) & vc.bosonJets(CH, d)
    xs, ys, yi = [], [], []
    oddCurves = {c: ([], [], []) for c, *_ in vc.CHARGES}
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        sel = base & (d['V_pt'] >= lo) & (d['V_pt'] < hi)
        nL = w[sel].sum()
        if sel.sum() < 2000:
            continue
        rA, rB = (vc.productionRho(CH, t, lo, hi, parity)[0] for parity in (0, 1))
        _, _, _, s = fit(d, w, sel, 'even', polar.EVEN, rA, rB, nL=nL)
        _, _, _, si = fit(d, w, sel, 'idealEven', polar.EVEN, rA, rB, nL=nL)
        val, V, tB, _ = fit(d, w, sel, 'even', polar.EVEN, rA, rB, shift=SHIFT)
        pulls += list((val - tB[:5]) / np.sqrt(np.diag(V)))
        idx = [polar.EVEN.index(p) for p in EVEN_SHOW]
        evenRows.append('%s & %.0f & %s \\\\' % (vc.ptBinLabel(lo, hi), nL,
                                                  ' & '.join('%s & %s' % (fmt(s[i]), fmt(si[i])) for i in idx)))
        x = 0.5 * (lo + min(hi, 1300))
        xs.append(x)
        ys.append(s[0])
        yi.append(si[0])
        if lo in (200, 300):
            numbers['extrSigRhoZero%s%s' % (NUM[lo], CH)] = '%.4f' % s[0]
            numbers['extrSigRhoZeroIdeal%s%s' % (NUM[lo], CH)] = '%.4f' % si[0]
        for c, clab, ckey, _ in vc.CHARGES:
            selQ = sel & vc.chargeMask(d, c)
            nQ = w[selQ].sum()
            if selQ.sum() < 2000:
                continue
            qA, qB = (vc.productionRho(CH, t, lo, hi, parity, charge=c)[0] for parity in (0, 1))
            so = fit(d, w, selQ, 'both', polar.THETA, qA, qB, nL=nQ)[3]
            sio = fit(d, w, selQ, 'idealOdd', polar.ODD, qA, qB, nL=nQ)[3]
            oddRows.append('%s & %s & %.0f & %s \\\\' % (
                clab, vc.ptBinLabel(lo, hi), nQ,
                ' & '.join('%s & %s' % (fmt(so[polar.THETA.index(p)]), fmt(sio[polar.ODD.index(p)])) for p in ODD_SHOW)))
            oddCurves[c][0].append(x)
            oddCurves[c][1].append(so[polar.THETA.index('Delta')])
            oddCurves[c][2].append(sio[polar.ODD.index('Delta')])
            if lo == 200:
                numbers['extrSigDelta%s' % ckey] = '%.3f' % so[polar.THETA.index('Delta')]
                numbers['extrSigReS%s' % ckey] = '%.3f' % so[polar.THETA.index('Re_S')]
                numbers['extrSigDeltaIdeal%s' % ckey] = '%.4f' % sio[polar.ODD.index('Delta')]
                numbers['extrSigReSIdeal%s' % ckey] = '%.4f' % sio[polar.ODD.index('Re_S')]
            if lo in (200, 300):
                cells = []
                for kap in (0.0, 0.5, 1.0):
                    sk = fit(d, w, selQ, 'both', polar.THETA, qA, qB, kappa=kap, nL=nQ)[3]
                    cells.append('%.3f' % sk[polar.THETA.index('Delta')])
                kapRows.append('%s & %s & %s \\\\' % (clab, vc.ptBinLabel(lo, hi), ' & '.join(cells)))
    pulls = np.array(pulls)
    numbers['extrPullRms'] = '%.2f' % np.sqrt(np.mean(pulls ** 2))
    numbers['extrNPulls'] = '%d' % len(pulls)

    color = vc.CHANNELS[CH][3]
    (ax, axo), (rax, raxo) = axs
    ax.plot(xs, ys, 'o-', color=color, label='E1C estimators')
    ax.plot(xs, yi, 'o--', color=color, alpha=0.6, label='true decay angles')
    rax.plot(xs, np.array(ys) / np.array(yi), 'o-', color=color)
    ax.set_ylabel(r'$\sigma(\rho_{00})$ (stat., both $W$ charges)')
    for c, clab, _, ccol in vc.CHARGES:
        x, so, sio = oddCurves[c]
        axo.plot(x, so, 'o-', color=ccol, label=clab + ', E1C + charge flow')
        axo.plot(x, sio, 'o--', color=ccol, alpha=0.6, label=clab + ', true decay angles')
        raxo.plot(x, np.array(so) / np.array(sio), 'o-', color=ccol)
    axo.set_ylabel(r'$\sigma(\Delta)$ (stat.)')
    raxo.set_yscale('log')
    for a, r_ in ((ax, rax), (axo, raxo)):
        a.set_yscale('log')
        r_.set_ylabel('E1C / ideal')
        r_.axhline(1, color='gray', lw=0.8)
        r_.set_xlabel(r'$p_{T}^{W}$ [GeV]' + (r' (last bin: $>1000$)' if max(xs) > 1000 else ''))
        cmsplot.label(a, lumi=int(vc.LUMI))
        cmsplot.legend(a)
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'extraction_sigma'))

    def table(name, header, rows, cols):
        with open(name, 'w') as f:
            f.write('%% Generated by make_extraction.py; do not edit.\n\\begin{tabular}{%s}\n\\toprule\n' % cols)
            f.write(header + '\n\\midrule\n' + '\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    table('extraction_table_even.tex',
          r'$p_{\mathrm T}^W$ [GeV] & Jets & \multicolumn{2}{c}{$\sigma(\rho_{00})$} & '
          r'\multicolumn{2}{c}{$\sigma(\Re\rho_{+-})$} & \multicolumn{2}{c}{$\sigma(\Re D)$} \\'
          '\n' r' & & E1C & ideal & E1C & ideal & E1C & ideal \\', evenRows, 'lrcccccc')
    table('extraction_table_odd.tex',
          r'$W$ & $p_{\mathrm T}^W$ [GeV] & Jets & \multicolumn{2}{c}{$\sigma(\Delta)$} & '
          r'\multicolumn{2}{c}{$\sigma(\Re S)$} \\' '\n' r' & & & charge & ideal & charge & ideal \\', oddRows,
          'llrcccc')
    table('extraction_table_kappa.tex', r'$W$ & $p_{\mathrm T}^W$ [GeV] & $\kappa=0$ & $\kappa=0.5$ & $\kappa=1$ \\',
          kapRows, 'llccc')
    anNumbers.writeNumbers('numbers_extraction.tex', numbers, __file__)


if __name__ == '__main__':
    main()
