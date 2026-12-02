"""Extraction of the hadronic V's spin-density matrix from E1C estimators at generator level: closure and projected
statistical precision per channel and jet pT bin, compared with an ideal polarimeter (the true decay angles).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/<sample>_jets.npz.
Method (AN Section "Extraction"): bins of true V pT; events with even event number give the response
(bvana.polar.responseMatrix, reweighted from their production rho, vpolcommon.productionRho), odd ones the pseudo-data,
whose production rho is the truth; the fit is bvana.polar.fitTheta. Precision is scaled
from the pseudo-data size to the expected yield at vpolcommon.LUMI (LO cross sections, channel acceptance proxies).
Outputs: extraction_table_even.tex, extraction_table_odd.tex, extraction_table_kappa.tex, numbers_extraction.tex,
<figures>/extraction_sigma_rho00.pdf/png.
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
EVEN_SHOW = ['rho_00', 'Re_rho_pm', 'Re_D']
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


def fit(d, w, sel, kind, free, rGenA, rGenB, kappa=KAPPA):
    """(values, cov, truth of the pseudo-data as THETA, N pseudo-data) for the parameters `free`: response from the
    even-numbered events (reweighted from their production rho rGenA), pseudo-data from the odd ones, whose production
    rho rGenB is the truth."""
    A = sel & (d['event'] % 2 == 0)
    B = sel & (d['event'] % 2 == 1)
    gA = estimators(d, A, kind, kappa)
    gB = estimators(d, B, kind, kappa)
    okA = np.all(np.isfinite(gA), axis=0)
    okB = np.all(np.isfinite(gB), axis=0)
    resp = polar.responseMatrix(gA[:, okA], d['thetaStar'][A][okA], d['phiStar'][A][okA], d['pMinus'][A][okA], rGenA,
                                w[A][okA])
    gbar, cov = polar.meanAndCov(gB[:, okB], w[B][okB])
    tA = polar.paramsToTheta(rGenA)
    fixed = {p: tA[polar.THETA.index(p)] for p in polar.THETA if p not in free}
    val, V = polar.fitTheta(gbar, cov, resp, free, fixed)
    return val, V, polar.paramsToTheta(rGenB), okB.sum()


def main():
    cmsplot.style()
    numbers = {}
    evenRows, oddRows, kapRows = [], [], []
    fig, ax = plt.subplots()
    pulls = []
    for ch in vc.available('jets'):
        d = vc.loadChannel(ch, 'jets')
        t = vc.loadChannel(ch, 'truth')
        w = d['w']
        base = vc.channelSelection(ch, d) & vc.bosonJets(ch, d)
        xs, ys, yi = [], [], []
        for lo, hi in zip(EDGES[:-1], EDGES[1:]):
            sel = base & (d['V_pt'] >= lo) & (d['V_pt'] < hi)
            nL = w[sel].sum()
            if sel.sum() < 2000:
                continue
            rA, rB = (vc.productionRho(ch, t, lo, hi, parity)[0] for parity in (0, 1))
            scale = lambda V, n: np.sqrt(np.diag(V) * n / nL)
            val, V, tB, nB = fit(d, w, sel, 'even', polar.EVEN, rA, rB)
            ival, iV, _, _ = fit(d, w, sel, 'idealEven', polar.EVEN, rA, rB)
            s, si = scale(V, nB), scale(iV, nB)
            pulls += list((val - tB[:5]) / np.sqrt(np.diag(V)))
            idx = [polar.EVEN.index(p) for p in EVEN_SHOW]
            evenRows.append('%s & %s & %.0f & %s \\\\' % (
                vc.CHANNELS[ch][0], vc.ptBinLabel(lo, hi), nL,
                ' & '.join('%.3f & %.3f' % (s[i], si[i]) for i in idx)))
            xs.append(0.5 * (lo + min(hi, 1300)))
            ys.append(s[0])
            yi.append(si[0])
            vO, VO, tBO, nBO = fit(d, w, sel, 'both', polar.THETA, rA, rB)
            iO, iVO, _, _ = fit(d, w, sel, 'idealOdd', polar.ODD, rA, rB)
            so, sio = scale(VO, nBO), scale(iVO, nBO)
            oddRows.append('%s & %s & %s \\\\' % (
                vc.CHANNELS[ch][0], vc.ptBinLabel(lo, hi),
                ' & '.join('%.3f & %.3f' % (so[polar.THETA.index(p)], sio[polar.ODD.index(p)]) for p in ODD_SHOW)))
            if lo == 300 or (lo == 450 and ch in ('JV', 'TThad')):
                cells = []
                for kap in (0.0, 0.5, 1.0):
                    vk, Vk, _, nk = fit(d, w, sel, 'both', polar.THETA, rA, rB, kappa=kap)
                    cells.append('%.3f' % scale(Vk, nk)[polar.THETA.index('Delta')])
                kapRows.append('%s & %s & %s \\\\' % (vc.CHANNELS[ch][0], vc.ptBinLabel(lo, hi), ' & '.join(cells)))
            if lo == 300:
                numbers['extrSigRhoZeroThreeHundred' + ch] = '%.3f' % s[0]
                numbers['extrSigRhoZeroIdealThreeHundred' + ch] = '%.3f' % si[0]
        if xs:
            ax.plot(xs, ys, 'o-', color=vc.CHANNELS[ch][3], label=vc.CHANNELS[ch][1])
            ax.plot(xs, yi, 'o--', color=vc.CHANNELS[ch][3], alpha=0.6)
    pulls = np.array(pulls)
    numbers['extrPullRms'] = '%.2f' % np.sqrt(np.mean(pulls ** 2))
    numbers['extrNPulls'] = '%d' % len(pulls)
    ax.set_yscale('log')
    ax.set_xlabel(r'$p_{T}^{V}$ [GeV] (last bin: $>1000$)')
    ax.set_ylabel(r'$\sigma(\rho_{00})$ (stat.)')
    ax.plot([], [], 'k-', label='E1C estimators')
    ax.plot([], [], 'k--', alpha=0.6, label='true decay angles')
    cmsplot.label(ax, lumi=int(vc.LUMI))
    cmsplot.legend(ax)
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'extraction_sigma_rho00'))

    def table(name, header, rows, cols):
        with open(name, 'w') as f:
            f.write('%% Generated by make_extraction.py; do not edit.\n\\begin{tabular}{%s}\n\\toprule\n' % cols)
            f.write(header + '\n\\midrule\n' + '\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    table('extraction_table_even.tex',
          r'Channel & $p_{\mathrm T}^V$ [GeV] & Jets & \multicolumn{2}{c}{$\sigma(\rho_{00})$} & '
          r'\multicolumn{2}{c}{$\sigma(\Re\rho_{+-})$} & \multicolumn{2}{c}{$\sigma(\Re D)$} \\'
          '\n' r' & & & E1C & ideal & E1C & ideal & E1C & ideal \\', evenRows, 'llrcccccc')
    table('extraction_table_odd.tex',
          r'Channel & $p_{\mathrm T}^V$ [GeV] & \multicolumn{2}{c}{$\sigma(\Delta)$} & '
          r'\multicolumn{2}{c}{$\sigma(\Re S)$} \\' '\n' r' & & charge & ideal & charge & ideal \\', oddRows,
          'llcccc')
    table('extraction_table_kappa.tex', r'Channel & $p_{\mathrm T}^V$ [GeV] & $\kappa=0$ & $\kappa=0.5$ & $\kappa=1$ \\',
          kapRows, 'llccc')
    anNumbers.writeNumbers('numbers_extraction.tex', numbers, __file__)


if __name__ == '__main__':
    main()
