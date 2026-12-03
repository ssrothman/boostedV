"""Validation of the extraction (AN Section "Extraction"): linearity, pull distributions of pseudo-experiments,
dependence on the parameters fixed in the fit, and the production-model assumption.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_jets.npz, _truth.npz.
tt l+jets, hadronic-W jets with the channel selection, 200 < pT_W < 450 GeV, E1C estimators about the jet axis (all
constituents), with and without the mass window 65 < m_SD < 105 GeV (decay-dependent acceptance). Only the even
(energy-flow) parameters are fitted. Steps 1, 2 and 4 pool the two W charges, which is exact for these estimators (they
do not distinguish q from qbar); step 3 moves the odd parameters and is done per W charge (truth, response and jets of
that charge).
1. Linearity: response from the even-numbered events; the odd ones reweighted (true decay angles) to targets on a line
   in (rho_00, Re rho_+-, Re D) and fitted, with the ratio model and the linear model (a = 0).
2. Pulls: the odd events, reweighted to one target, split at random into 50 pseudo-experiments.
3. Fixed parameters: the even fit with the odd parameters fixed away from their true values.
4. Production model: the events reweighted in their kinematics (20% tilts in pT_W or |eta_W| across the bin, truth
   records and jets alike), fitted with the nominal response, against the production rho of the reweighted truth; one
   200-450 GeV bin or four bins (largest bias of rho_00 and Re D; cells: rho_00 / Re D).
Pull histograms: Poisson errors on the counts.
Outputs: validation_table_fixed.tex, validation_table_model.tex, numbers_validation.tex,
<figures>/validation_linearity.pdf/png, <figures>/validation_pulls.pdf/png.
"""
import os

import matplotlib.pyplot as plt
import mplhep as hep
import numpy as np

import anNumbers
import anPaths
import cmsplot
import vpolcommon as vc
from bvana import polar, spin

EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
PT = (200, 450)
SHOW = ('rho_00', 'Re_rho_pm', 'Re_D')
TEX = {'rho_00': r'$\rho_{00}$', 'Re_rho_pm': r'$\mathrm{Re}\,\rho_{+-}$', 'Re_D': r'$\mathrm{Re}\,D$'}
DIRECTION = np.array([1.0, 0.5, 0, 0.5, 0, 0, 0, 0])     # target = production + s * DIRECTION
STEPS = np.linspace(-0.15, 0.25, 9)
CHANNELS = ('TTsemi',)
MSD = lambda d: (d['jet_sdMass'] >= 65) & (d['jet_sdMass'] < 105)


def g(d, k):
    return np.array([d['jet_all_' + e][k] for e in EST])


def setup(ch, window, pt=PT, charge=None):
    d = vc.loadChannel(ch, 'jets')
    t = vc.loadChannel(ch, 'truth')
    k = vc.channelSelection(ch, d) & vc.bosonJets(ch, d, charge) & (d['V_pt'] >= pt[0]) & (d['V_pt'] < pt[1])
    if window:
        k &= MSD(d)
    k &= np.all(np.isfinite(g(d, slice(None))), axis=0)
    return d, t, k


def reweight(d, k, tTarget, rGen):
    th, ph, pm = d['thetaStar'][k], d['phiStar'][k], d['pMinus'][k]
    return polar.decayDensity(th, ph, polar.thetaToParams(tTarget), pm) / polar.decayDensity(th, ph, rGen, pm)


def main():
    cmsplot.style()
    numbers = {}

    # 1. linearity and 2. pulls
    figL, axL = plt.subplots(1, 3, figsize=(24, 8))
    figL.subplots_adjust(wspace=0.3)
    figP, axP = plt.subplots(1, 3, figsize=(24, 8))
    figP.subplots_adjust(wspace=0.3)
    rng = np.random.default_rng(9)
    styles = {('TTsemi', False): 'o-', ('TTsemi', True): 's--'}
    pullStats = []
    for ch in CHANNELS:
        for window in (False, True):
            d, t, k = setup(ch, window)
            rA, rB = (vc.productionRho(ch, t, *PT, par)[0] for par in (0, 1))
            A, B = k & (d['event'] % 2 == 0), k & (d['event'] % 2 == 1)
            resp = polar.responseMatrix(g(d, A), d['thetaStar'][A], d['phiStar'][A], d['pMinus'][A], rA, d['w'][A])
            lin = polar.Response(resp.c, resp.R, np.zeros(8))
            tB = polar.paramsToTheta(rB)
            fits = {'ratio': [], 'linear': []}
            for s in STEPS:
                tT = tB + s * DIRECTION
                gb, cv = polar.meanAndCov(g(d, B), d['w'][B] * reweight(d, B, tT, rB))
                for name, rr in (('ratio', resp), ('linear', lin)):
                    v, V = polar.fitTheta(gb, cv, rr, polar.EVEN, dict(zip(polar.ODD, tT[5:])))
                    fits[name].append((v, np.sqrt(np.diag(V))))
            lab = '%s%s' % (vc.CHANNELS[ch][1], ', $m_{SD}$ window' if window else '')
            for i, p in enumerate(SHOW):
                j = polar.EVEN.index(p)
                x = tB[polar.THETA.index(p)] + STEPS * DIRECTION[polar.THETA.index(p)]
                if DIRECTION[polar.THETA.index(p)] == 0:
                    continue
                y = np.array([f[0][j] for f in fits['ratio']]) - x
                e = np.array([f[1][j] for f in fits['ratio']])
                axL[i].errorbar(STEPS, y / e, fmt=styles[(ch, window)], label=lab)
                if window:
                    yl = (np.array([f[0][j] for f in fits['linear']]) - x) / e
                    axL[i].plot(STEPS, yl, ':', color=axL[i].lines[-1].get_color(), alpha=0.7)
            # pseudo-experiments at the target s = 0.1
            tT = tB + 0.1 * DIRECTION
            idx = np.flatnonzero(B)
            part = rng.integers(0, 50, len(idx))
            pulls = []
            for m in range(50):
                sub = np.zeros(len(d['event']), bool)
                sub[idx[part == m]] = True
                gb, cv = polar.meanAndCov(g(d, sub), d['w'][sub] * reweight(d, sub, tT, rB))
                v, V = polar.fitTheta(gb, cv, resp, polar.EVEN, dict(zip(polar.ODD, tT[5:])))
                pulls.append((v - tT[:5]) / np.sqrt(np.diag(V)))
            pulls = np.array(pulls)
            for i, p in enumerate(SHOW):
                j = polar.EVEN.index(p)
                edges = np.linspace(-4, 4, 17)
                n = np.histogram(pulls[:, j], edges)[0]
                hep.histplot(n, edges, yerr=np.sqrt(n), ax=axP[i], lw=2, label=lab)
            pullStats.append((ch, window, pulls.mean(axis=0), pulls.std(axis=0, ddof=1)))
    for i, p in enumerate(SHOW):
        axL[i].axhline(0, color='gray', lw=0.8)
        axL[i].set_xlabel(r'target shift $s$')
        axL[i].set_ylabel('(fit - target) / $\\sigma$, ' + TEX[p])
        axP[i].set_xlabel('pull, ' + TEX[p])
        axP[i].set_ylabel('Pseudo-experiments / bin')
    axL[0].text(0.03, 0.03, 'dotted: linear model', transform=axL[0].transAxes, fontsize=14)
    for fig, axs, name in ((figL, axL, 'validation_linearity'), (figP, axP, 'validation_pulls')):
        cmsplot.figureLabel(fig, list(axs))
        cmsplot.legend(axs[0])
        os.makedirs(anPaths.FIGURES, exist_ok=True)
        cmsplot.save(fig, os.path.join(anPaths.FIGURES, name))
    means = np.array([m for *_, m, _ in pullStats])
    widths = np.array([w for *_, w in pullStats])
    numbers['valPullMeanMax'] = '%.2f' % np.max(np.abs(means[:, :5]))
    numbers['valPullWidthMin'] = '%.2f' % np.min(widths[:, :5])
    numbers['valPullWidthMax'] = '%.2f' % np.max(widths[:, :5])

    # 3. fixed odd parameters
    frows = []
    for ch, (charge, clab, *_) in [(c, q) for c in CHANNELS for q in vc.CHARGES]:
        for window in (False, True):
            d, t, k = setup(ch, window, charge=charge)
            r = vc.productionRho(ch, t, *PT, charge=charge)[0]
            tt = polar.paramsToTheta(r)
            resp = polar.responseMatrix(g(d, k), d['thetaStar'][k], d['phiStar'][k], d['pMinus'][k], r, d['w'][k])
            gb, cv = polar.meanAndCov(g(d, k), d['w'][k])
            v0 = polar.fitTheta(gb, cv, resp, polar.EVEN, dict(zip(polar.ODD, tt[5:])))[0]
            cells = []
            for p, delta in (('Delta', 0.3), ('Re_S', 0.2)):
                fx = dict(zip(polar.ODD, tt[5:]))
                fx[p] += delta
                sh = polar.fitTheta(gb, cv, resp, polar.EVEN, fx)[0] - v0
                cells.append(' / '.join('%+.4f' % sh[polar.EVEN.index(q)] for q in SHOW))
            frows.append('%s & %s & %s \\\\' % (clab, 'yes' if window else 'no', ' & '.join(cells)))
    with open('validation_table_fixed.tex', 'w') as f:
        f.write('%% Generated by make_validation.py; do not edit.\n\\begin{tabular}{llcc}\n\\toprule\n')
        f.write('$W$ & $m_{\\mathrm{SD}}$ window & $\\Delta+0.3$ & $\\Re S+0.2$ \\\\\n & & \\multicolumn{2}{c}{'
                'shift of $\\rhoz$ / $\\Re\\rho_{+-}$ / $\\Re D$} \\\\\n\\midrule\n')
        f.write('\n'.join(frows) + '\n\\bottomrule\n\\end{tabular}\n')

    # 4. production model: kinematics of the template differ from the data's. The events (truth records and jets) are
    # reweighted by a tilt of 20% across the bin in pT_V or |eta_V| and fitted with the nominal response; the bias is
    # the fit minus the reweighted production rho, relative to the unweighted fit. One 200-450 GeV bin, or four bins.
    TILTS = (('pT', lambda x: 1 + 0.2 * (x['V_pt'] - 325) / 125), ('eta', lambda x: 1 + 0.2 * (np.abs(x['V_eta']) - 1.2) / 1.2))
    FINE = ((200, 250), (250, 300), (300, 375), (375, 450))
    mrows = []
    for ch in CHANNELS:
        for window in (False, True):
            cells = []
            for tname, f in TILTS:
                for bins in ((PT,), FINE):
                    worst = np.zeros(3)
                    for lo, hi in bins:
                        d, t, k = setup(ch, window, (lo, hi))
                        r = vc.productionRho(ch, t, lo, hi)[0]
                        tt = polar.paramsToTheta(r)
                        resp = polar.responseMatrix(g(d, k), d['thetaStar'][k], d['phiStar'][k], d['pMinus'][k], r,
                                                    d['w'][k])
                        tk = vc.tagSelection(ch, t) & (np.abs(t['V_eta']) < 2.4) & (t['V_pt'] >= lo) & (t['V_pt'] < hi)
                        rT = polar.paramsToTheta(spin.extract(t['thetaStar'][tk], t['phiStar'][tk], t['pMinus'][tk],
                                                              weights=t['w'][tk] * f(t)[tk])[0])
                        v = polar.fitTheta(*polar.meanAndCov(g(d, k), d['w'][k] * f(d)[k]), resp, polar.EVEN,
                                           dict(zip(polar.ODD, rT[5:])))[0]
                        v0 = polar.fitTheta(*polar.meanAndCov(g(d, k), d['w'][k]), resp, polar.EVEN,
                                            dict(zip(polar.ODD, tt[5:])))[0]
                        bias = np.array([(v[polar.EVEN.index(q)] - rT[polar.THETA.index(q)]) -
                                         (v0[polar.EVEN.index(q)] - tt[polar.THETA.index(q)]) for q in SHOW])
                        worst = np.where(np.abs(bias) > np.abs(worst), bias, worst)
                    cells.append('$%+.3f$ / $%+.3f$' % (worst[0], worst[2]))
                    key = 'valTilt%s%s%s%s' % (tname.capitalize(), 'Fine' if len(bins) > 1 else 'Coarse', ch,
                                               'Win' if window else 'NoWin')
                    numbers[key] = '%.3f' % abs(worst[0])
            mrows.append('%s & %s \\\\' % ('yes' if window else 'no', ' & '.join(cells)))
    with open('validation_table_model.tex', 'w') as f:
        f.write('%% Generated by make_validation.py; do not edit.\n\\begin{tabular}{lcccc}\n\\toprule\n')
        f.write('$m_{\\mathrm{SD}}$ & \\multicolumn{2}{c}{$\\pt^W$ tilt 20\\%} & '
                '\\multicolumn{2}{c}{$|\\eta_W|$ tilt 20\\%} \\\\\n window & one bin & four bins & one bin & four bins '
                '\\\\\n\\midrule\n')
        f.write('\n'.join(mrows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_validation.tex', numbers, __file__)


if __name__ == '__main__':
    main()
