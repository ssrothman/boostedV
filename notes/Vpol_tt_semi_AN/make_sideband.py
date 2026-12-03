"""Mass sidebands for the background estimator means in tt l+jets, at generator level: mean E1C estimators of
background jets against the soft-drop mass, and the bias of a linear interpolation from the sidebands into the signal
window, propagated to rho_00 (an even parameter: both W charges pooled).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_jets.npz, _truth.npz,
Wj_jets.npz. Leading jets in the channel selection (vpolcommon.channelSelection), 200 < pT < 450 GeV: hadronic-W jets
of TTsemi (signal, true W pT), the other leading jets of TTsemi (non-W: b, top and ISR jets) and W(l nu)+jet leading
jets (backgrounds, jet pT). Window 65-105 GeV, sidebands 40-65 and 105-140 GeV; the interpolation is a weighted
straight-line fit of the per-bin means in the sidebands, evaluated as the mean over the window jets' masses. The rho_00
shift of a background b is (B_b/S) times its bias divided by the signal response dP2/drho_00, with the yields of the
window selection.
Outputs: sideband_table.tex, numbers_sideband.tex, <figures>/sideband_means.pdf/png (error bars: standard error of
the weighted mean per bin).
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import vpolcommon as vc
from bvana import polar

EST = (('P2', r'$\langle\hat P_2\rangle$'), ('cos2phi', r'$\langle\cos2\phi\rangle$ estimator'),
       ('D_cos', r'$\langle\mathcal{D}\cos\rangle$'))
EDGES = np.arange(30, 185, 10.0)
PT = (200, 450)
CH = 'TTsemi'
GEST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
MSD = lambda d: (d['jet_sdMass'] >= WIN[0]) & (d['jet_sdMass'] < WIN[1])
WIN, SB = (65, 105), ((40, 65), (105, 140))


def means(x, m, w):
    out, err = [], []
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        k = (m >= lo) & (m < hi) & np.isfinite(x)
        if w[k].sum() <= 0:
            out.append(np.nan), err.append(np.nan)
            continue
        mu = np.average(x[k], weights=w[k])
        out.append(mu)
        err.append(np.sqrt(np.average((x[k] - mu) ** 2, weights=w[k]) * np.sum(w[k] ** 2)) / w[k].sum())
    return np.array(out), np.array(err)


def interpolationBias(x, m, w):
    """(predicted - true) mean in the window from a straight line through the sideband bin means."""
    mu, e = means(x, m, w)
    c = 0.5 * (EDGES[1:] + EDGES[:-1])
    sb = ((c > SB[0][0]) & (c < SB[0][1])) | ((c > SB[1][0]) & (c < SB[1][1]))
    sb &= np.isfinite(mu) & (e > 0)
    p = np.polyfit(c[sb], mu[sb], 1, w=1 / e[sb])
    kw = (m >= WIN[0]) & (m < WIN[1]) & np.isfinite(x)
    pred = np.average(np.polyval(p, m[kw]), weights=w[kw])
    true = np.average(x[kw], weights=w[kw])
    errTrue = np.sqrt(np.average((x[kw] - true) ** 2, weights=w[kw]) * np.sum(w[kw] ** 2)) / w[kw].sum()
    return pred - true, errTrue


def leading(d, ptKey):
    return vc.channelSelection(CH, d) & (d['jetIdx'] == 0) & (d[ptKey] >= PT[0]) & (d[ptKey] < PT[1])


def main():
    cmsplot.style()
    numbers = {}
    tt = vc.load(CH, 'jets')
    wj = vc.load('Wj', 'jets')
    sig = leading(tt, 'V_pt') & vc.bosonJets(CH, tt)
    non = leading(tt, 'jet_pt') & ~vc.bosonJets(CH, tt)
    sets = [(vc.BKG_LABEL['Wj'], 'Wj', wj, leading(wj, 'jet_pt')),
            (r'$t\bar t$, non-$W$ jets', 'TTnon', tt, non),
            (r'$t\bar t$, $W$ jets', 'Sig', tt, sig)]
    # signal response of <P2> to rho_00 and the window S
    g = np.array([tt['jet_all_' + e] for e in GEST])
    ks = sig & MSD(tt) & np.all(np.isfinite(g), axis=0)
    rGen = vc.productionRho(CH, vc.load(CH, 'truth'), *PT)[0]
    resp = polar.responseMatrix(g[:, ks], tt['thetaStar'][ks], tt['phiStar'][ks], tt['pMinus'][ks], rGen, tt['w'][ks])
    J = resp.jacobian(polar.paramsToTheta(rGen))
    S = tt['w'][ks].sum()
    numbers['sbBoverS'] = '%.2f' % sum(d['w'][k & MSD(d)].sum() / S for _, key, d, k in sets if key != 'Sig')
    fig, axs = plt.subplots(1, 3, figsize=(24, 8))
    fig.subplots_adjust(wspace=0.3)
    rows = []
    for lab, key, d, k in sets:
        m = d['jet_sdMass'][k]
        BoverS = d['w'][k & MSD(d)].sum() / S
        cells = []
        for i, (e, ylab) in enumerate(EST):
            x = d['jet_all_' + e][k]
            mu, err = means(x, m, d['w'][k])
            axs[i].errorbar(0.5 * (EDGES[1:] + EDGES[:-1]), mu, yerr=err, xerr=5, fmt='o', label=lab)
            if key != 'Sig':
                b, eb = interpolationBias(x, m, d['w'][k])
                cells.append('$%+.4f \\pm %.4f$' % (b, eb))
                if e == 'P2':
                    j = GEST.index(e)
                    shift = BoverS * b / J[j, 0]
                    numbers['sbBiasPTwo' + key] = '%.4f' % abs(b)
                    numbers['sbRhoShift' + key] = '%.3f' % abs(shift)
                    numbers['sbRhoShiftErr' + key] = '%.3f' % abs(BoverS * eb / J[j, 0])
                    tail = ['%.2f' % BoverS, '$%+.3f \\pm %.3f$' % (shift, abs(BoverS * eb / J[j, 0]))]
        if cells:
            rows.append('%s & %s \\\\' % (lab, ' & '.join(cells + tail)))
    for i, (e, ylab) in enumerate(EST):
        for lo, hi in SB:
            axs[i].axvspan(lo, hi, color='gray', alpha=0.15)
        axs[i].axvspan(*WIN, color='orange', alpha=0.1)
        axs[i].set_xlabel(r'$m_{\mathrm{SD}}$ [GeV]')
        axs[i].set_ylabel(ylab)
    axs[0].text(0.03, 0.03, r'leading jet, $%d<p_{T}<%d$ GeV' % PT, transform=axs[0].transAxes, fontsize=16)
    cmsplot.figureLabel(fig, list(axs))
    cmsplot.legend(axs[0])
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'sideband_means'))
    with open('sideband_table.tex', 'w') as f:
        f.write('%% Generated by make_sideband.py; do not edit.\n\\begin{tabular}{lccccc}\n\\toprule\n')
        f.write('Background & \\multicolumn{3}{c}{interpolated $-$ true mean in the window} & $B/S$ & '
                '$\\delta\\rhoz$ \\\\\n & $\\hat P_2$ & $\\cos2\\phi$ & $\\mathcal{D}\\cos$ & window & from $\\hat P_2$ '
                '\\\\\n\\midrule\n' + '\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_sideband.tex', numbers, __file__)


if __name__ == '__main__':
    main()
