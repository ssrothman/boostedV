"""Mass sidebands for the background estimator means: mean E1C estimators of background jets against the soft-drop
mass, and the bias of a linear interpolation from the sidebands into the signal window, propagated to rho_00.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/reco_<sample>_jets.npz
(full-simulation Drell-Yan and ZZ/WZ, make_reco.py samples) and <sample>_jets.npz (generator-level multijet QCDjj).
Leading jets 200 < pT < 450 GeV (multijet: 450 < pT < 700 GeV). Window 65-105 GeV, sidebands 40-65 and 105-140 GeV;
the interpolation is a weighted straight-line fit of the per-bin means in the sidebands, evaluated as the mean over the
window jets' masses. The rho_00 shift is (B/S) times the bias divided by the signal response dP2/drho_00, with B/S of the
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
import make_reco as mr
import vpolcommon as vc
from bvana import polar

EST = (('P2', r'$\langle\hat P_2\rangle$'), ('cos2phi', r'$\langle\cos2\phi\rangle$ estimator'),
       ('D_cos', r'$\langle\mathcal{D}\cos\rangle$'))
EDGES = np.arange(30, 185, 10.0)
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


def main():
    cmsplot.style()
    numbers = {}
    sig = mr.cat([mr.load(x) for x in mr.SIG])
    dy = mr.cat([mr.load(x) for x in mr.DY])
    qcd = vc.loadSample('QCDjj')
    sets = [('Drell\u2013Yan (full sim.)', 'DY', dy, (dy['jet_pt'] >= 200) & (dy['jet_pt'] < 450), 'jet_msoftdrop'),
            ('multijet (gen.)', 'QCD', qcd, (qcd['jet_pt'] >= 450) & (qcd['jet_pt'] < 700) &
             (np.abs(qcd['jet_eta']) < 2.4) & (qcd['jetIdx'] == 0), 'jet_sdMass'),
            ('$V$ jets, $ZZ/WZ$ (full sim.)', 'Sig', sig, sig['matched'].astype(bool) & (sig['jet_pt'] >= 200) &
             (sig['jet_pt'] < 450), 'jet_msoftdrop')]
    # signal response of <P2> to rho_00 and the window S, B (full simulation)
    rGen = mr.productionRho(mr.cat([mr.load(x, 'truth') for x in mr.SIG]), *mr.PT)
    ks = sig['matched'].astype(bool) & (sig['V_pt'] >= 200) & (sig['V_pt'] < 450) & mr.MSD(sig) & \
        np.all(np.isfinite(mr.g(sig, slice(None))), axis=0)
    resp = polar.responseMatrix(mr.g(sig, ks), sig['thetaStar'][ks], sig['phiStar'][ks], sig['pMinus'][ks], rGen,
                                sig['w'][ks])
    J = resp.jacobian(polar.paramsToTheta(rGen))
    kb = (dy['jet_pt'] >= 200) & (dy['jet_pt'] < 450) & mr.MSD(dy)
    BoverS = dy['w'][kb].sum() / sig['w'][ks].sum()
    numbers['sbBoverS'] = '%.0f' % BoverS
    fig, axs = plt.subplots(1, 3, figsize=(24, 8))
    fig.subplots_adjust(wspace=0.3)
    rows = []
    for lab, key, d, k, mk in sets:
        m = d[mk][k]
        cells = []
        for i, (e, ylab) in enumerate(EST):
            x = d['jet_all_' + e][k]
            mu, err = means(x, m, d['w'][k])
            axs[i].errorbar(0.5 * (EDGES[1:] + EDGES[:-1]), mu, yerr=err, xerr=5, fmt='o', label=lab)
            if key != 'Sig':
                b, eb = interpolationBias(x, m, d['w'][k])
                j = mr.EST.index(e)
                cells.append('$%+.4f \\pm %.4f$' % (b, eb))
                if e == 'P2':
                    numbers['sbBiasPTwo' + key] = '%.4f' % abs(b)
                    if key == 'DY':
                        shift = BoverS * b / J[j, 0]
                        numbers['sbRhoShiftDY'] = '%.2f' % abs(shift)
                        numbers['sbRhoShiftErrDY'] = '%.2f' % abs(BoverS * eb / J[j, 0])
        if cells:
            rows.append('%s & %s \\\\' % (lab.replace('\u2013', '--'), ' & '.join(cells)))
    for i, (e, ylab) in enumerate(EST):
        for lo, hi in SB:
            axs[i].axvspan(lo, hi, color='gray', alpha=0.15)
        axs[i].axvspan(*WIN, color='orange', alpha=0.1)
        axs[i].set_xlabel(r'$m_{\mathrm{SD}}$ [GeV]')
        axs[i].set_ylabel(ylab)
    cmsplot.figureLabel(fig, list(axs))
    cmsplot.legend(axs[0])
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'sideband_means'))
    with open('sideband_table.tex', 'w') as f:
        f.write('%% Generated by make_sideband.py; do not edit.\n\\begin{tabular}{lccc}\n\\toprule\n')
        f.write('Background & \\multicolumn{3}{c}{interpolated $-$ true mean in the window} \\\\\n & $\\hat P_2$ & '
                '$\\cos2\\phi$ & $\\mathcal{D}\\cos$ \\\\\n\\midrule\n' + '\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_sideband.tex', numbers, __file__)


if __name__ == '__main__':
    main()
