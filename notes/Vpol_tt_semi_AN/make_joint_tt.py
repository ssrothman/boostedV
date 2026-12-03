"""All 80 parameters of the joint WW density matrix in tt l+jets at generator level: truth, and the statistical
precision of their extraction from the hadronic-W E1C estimators and the leptonic-W angles.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_ext1_jets.npz,
_variants.npz, _tt.npz (ttcommon.loadJets). Per configuration of the W charges (hadronic W+ or W-):
- production window: true hadronic-W pT 200-450 GeV, |eta| < 2.4; lepton pT > 30 GeV, |eta| < 2.4 (depends on the
  leptonic decay angles: handled by the acceptance ratio of bvana.joint);
- truth Theta (bvana.joint.truthTheta) over the production window, the generator density of the reweighting;
- observables: hadronic W either the dual functions of the true angles ('true') or the seven energy-flow and five
  charge-flow (kappa = 0.5) E1C estimators ('E1C'); leptonic W the dual functions of the true angles ('true') or of
  the angles with the neutrino p_z from the W-mass constraint and the top-mass choice ('reco nu', true neutrino pT);
  the observable vector holds both sets and all their products;
- precision: templates from even events, covariance from odd events, expected yield per ttcommon.LUMI (LO cross
  section, no efficiencies), bvana.joint.projectedCov of the 80 free parameters; for the odd hadronic parameters also the
  no-information reference (charge-flow estimators permuted across jets);
- significance of the connected correlations against the projected sigma and the MC uncertainty of the truth, with the
  number expected from MC noise alone if all were zero.
Outputs: joint_tt_table_single.tex (sigma of the 8 + 8 single-W parameters), joint_tt_table_summary.tex (correlation
block), numbers_jointtt.tex, <figures>/joint_tt_connected_<config>.pdf/png (significance of the connected
correlations Theta_ab - Theta_a0 Theta_0b at the expected yield, E1C and reco nu).
"""
import os

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm

import anNumbers
import anPaths
import cmsplot
import make_estimators as me
import ttcommon as tc
from bvana import joint, polar

NAMES = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
         '$\\Im S$']
PLOT_NAMES = [r'$\rho_{00}$', r'Re$\rho_{+-}$', r'Im$\rho_{+-}$', 'Re$D$', 'Im$D$', r'$\Delta$', 'Re$S$', 'Im$S$']
CONFIGS = [('true', 'true'), ('E1C', 'true'), ('true', 'reco nu'), ('E1C', 'reco nu')]


def withLepAngles(d):
    lep = tc.leptonicSide(d)[0]
    pt = np.hypot(lep[1], lep[2])
    d['lep_pt'], d['lep_eta'] = pt, np.arcsinh(lep[3] / pt)
    d['thL_true'], d['phL_true'] = d['tt_Wl_cosTheta'] * 0 + np.arccos(d['tt_Wl_cosTheta']), d['tt_Wl_phiStar']
    d['thL_reco'], d['phL_reco'] = tc.leptonicAngles(d, 'top')
    return d


def observables(d, k, had, lep):
    if had == 'E1C, no info':
        # charge-flow estimators permuted across the selected jets: the no-information reference of the odd hadronic
        # parameters (template noise alone)
        q = me.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, k)
        h = np.concatenate([me.cols(d, 'E3d', me.EVEN_EST, k), q[:, np.random.default_rng(4).permutation(q.shape[1])]])
    elif had == 'true':
        h = tc.dual(np.arccos(d['tt_Wh_cosTheta'][k]), d['tt_Wh_phiStar'][k])[1:]
    else:
        h = np.concatenate([me.cols(d, 'E3d', me.EVEN_EST, k), me.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, k)])
    tag = 'true' if lep == 'true' else 'reco'
    l = tc.dual(d['thL_' + tag][k], d['phL_' + tag][k])[1:]
    h1 = np.vstack([np.ones(h.shape[1]), h])
    l1 = np.vstack([np.ones(l.shape[1]), l])
    return (h1[:, None] * l1[None, :]).reshape(h1.shape[0] * l1.shape[0], -1)[1:]


def precision(d, sel, had, lep, thGen):
    """Projected covariance (80, 80) at the expected yield of the selection."""
    g = observables(d, sel, had, lep)
    ok = np.all(np.isfinite(g), axis=0)
    idx = np.flatnonzero(sel)[ok]
    g = g[:, ok]
    th1, ph1 = np.arccos(d['tt_Wh_cosTheta'][idx]), d['tt_Wh_phiStar'][idx]
    th2, ph2 = d['thL_true'][idx], d['phL_true'][idx]
    w1, w2 = joint.basisDensities(th1, ph1, 1.0), joint.basisDensities(th2, ph2, 1.0)
    wGen = joint.generatorDensity(w1, w2, thGen)
    even = d['event'][idx] % 2 == 0
    w = d['w'][idx]
    G, Nn = joint.ratioTemplates(g[:, even], w1[:, even], w2[:, even], wGen[even], w[even])
    gO, wO = g[:, ~even], w[~even]
    dg = gO - np.average(gO, axis=1, weights=wO)[:, None]
    cov = (dg * wO) @ dg.T / wO.sum() / w.sum()
    return joint.projectedCov(G, Nn, thGen, cov)


def connected(Th):
    return Th[1:, 1:] - np.outer(Th[1:, 0], Th[0, 1:])


def main():
    cmsplot.style()
    d = withLepAngles(tc.loadJets('TTsemi_ext1'))
    tt = tc.loadTT('TTsemi_ext1')
    numbers, single, summary = {}, [], []
    for charge, sgn in (('plus', 1), ('minus', -1)):
        label = '$W^+_{\\mathrm{had}}$' if sgn > 0 else '$W^-_{\\mathrm{had}}$'
        # truth over the production window (no decay-dependent cut), from the event records
        kt = (np.sign(tt['Wh_id']) == sgn) & (tt['Wh_pt'] >= tc.PT_RANGE[0]) & (tt['Wh_pt'] < tc.PT_RANGE[1]) & \
            (np.abs(tt['Wh_eta']) < 2.4)
        thGen, covGen = joint.truthTheta(tc.dual(np.arccos(tt['Wh_cosTheta'][kt]), tt['Wh_phiStar'][kt]),
                                         tc.dual(np.arccos(tt['Wl_cosTheta'][kt]), tt['Wl_phiStar'][kt]),
                                         tt['w'][kt])
        eGen = np.sqrt(np.diag(covGen)).reshape(9, 9)
        sel = (np.sign(d['V_id']) == sgn) & (d['lep_pt'] > 30) & (np.abs(d['lep_eta']) < 2.4)
        numbers['jointTTN' + charge] = '%d' % sel.sum()
        numbers['jointTTYield' + charge] = '%.0f' % d['w'][sel].sum()
        cells = {}
        for had, lep in CONFIGS:
            V = precision(d, sel, had, lep, thGen)
            s = np.sqrt(np.diag(V))
            S = np.zeros((9, 9))
            S.ravel()[joint.freeIndex()] = s
            cells[(had, lep)] = S
        for a in range(8):
            single.append('%s & had & %s & $%.3f \\pm %.3f$ & %s \\\\' % (
                label if a == 0 else '', NAMES[a], thGen[a + 1, 0], eGen[a + 1, 0],
                ' & '.join('$%.3f$' % cells[c][a + 1, 0] for c in CONFIGS)))
        for a in range(8):
            single.append(' & lep & %s & $%.3f \\pm %.3f$ & %s \\\\' % (
                NAMES[a], thGen[0, a + 1], eGen[0, a + 1], ' & '.join('$%.3f$' % cells[c][0, a + 1] for c in CONFIGS)))
        single.append('\\addlinespace')
        conn = connected(thGen)
        econn = eGen[1:, 1:]
        from scipy.stats import norm
        for c in CONFIGS:
            sc = cells[c][1:, 1:]
            # the truth itself has MC uncertainty econn: significance against both, and the count that MC noise alone
            # would give if every connected correlation were zero
            tot = np.hypot(sc, econn)
            sig = np.abs(conn) / tot
            null3 = np.sum(2 * norm.sf(3 * tot / econn))
            summary.append('%s & %s, %s & $%.3f$ & $%.3f$ & %d & %.1f & %d \\\\' % (
                label if c == CONFIGS[0] else '', c[0], c[1], np.median(sc), sc.max(), np.sum(sig > 3), null3,
                np.sum(sig > 5)))
        summary.append('\\addlinespace')
        numbers['jointTTMedianSigCorrE' + charge] = '%.3f' % np.median(cells[('E1C', 'reco nu')][1:, 1:])
        numbers['jointTTNThreeSigma' + charge] = '%d' % np.sum(
            np.abs(conn) / np.hypot(cells[('E1C', 'reco nu')][1:, 1:], econn) > 3)
        numbers['jointTTNThreeSigmaTrue' + charge] = '%d' % np.sum(
            np.abs(conn) / np.hypot(cells[('true', 'true')][1:, 1:], econn) > 3)
        Vn = precision(d, sel, 'E1C, no info', 'reco nu', thGen)
        floor = np.sqrt(np.diag(Vn))[[a * 9 - 1 for a in range(6, 9)]]
        numbers['jointTTFloorDelta' + charge] = '%.3f' % floor[0]
        single.append(' & had & \\multicolumn{2}{l}{no information: $\\Delta$, $\\Re S$, $\\Im S$} & '
                      '\\multicolumn{4}{l}{$%.3f$, $%.3f$, $%.3f$ (E1C charge flow permuted, reco $\\nu$)} \\\\' %
                      tuple(floor))
        numbers['jointTTNTruthNonzero' + charge] = '%d' % np.sum(np.abs(conn) / econn > 5)
        if charge == 'plus':
            numbers['jointTTSigRhoZeroHadE'] = '%.3f' % cells[('E1C', 'reco nu')][1, 0]
            numbers['jointTTSigRhoZeroLep'] = '%.3f' % cells[('E1C', 'reco nu')][0, 1]
            numbers['jointTTSigDeltaLep'] = '%.3f' % cells[('E1C', 'reco nu')][0, 6]
            numbers['jointTTSigDeltaHadE'] = '%.3f' % cells[('E1C', 'reco nu')][6, 0]
        for tag, cfg in (('true', ('true', 'true')), ('E1C', ('E1C', 'reco nu'))):
            fig, ax = plt.subplots(figsize=(9, 8))
            z = conn / cells[cfg][1:, 1:]
            lim = max(np.abs(z).max(), 1)
            m = ax.imshow(z, cmap='RdBu_r', norm=TwoSlopeNorm(0, -lim, lim))
            ax.set_xticks(range(8), PLOT_NAMES, rotation=60)
            ax.set_yticks(range(8), PLOT_NAMES)
            ax.set_xlabel(r'leptonic $W$')
            ax.set_ylabel(r'hadronic $W$')
            fig.colorbar(m, ax=ax, label=r'connected correlation / $\sigma$ (%g fb$^{-1}$)' % tc.LUMI)
            cmsplot.label(ax, lumi=tc.LUMI)
            cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'joint_tt_connected_%s_%s' % (tag, charge)))
    hdr = ' & '.join('%s / %s' % c for c in CONFIGS)
    with open('joint_tt_table_single.tex', 'w') as f:
        f.write('%% Generated by make_joint_tt.py; do not edit.\n\\begin{tabular}{lllc' + 'c' * len(CONFIGS) +
                '}\n\\toprule\n & & & & \\multicolumn{%d}{c}{$\\sigma$ (%g fb$^{-1}$), hadronic / leptonic $W$ '
                'observables} \\\\\nConfig. & $W$ & Parameter & truth & %s \\\\\n\\midrule\n' %
                (len(CONFIGS), tc.LUMI, hdr))
        f.write('\n'.join(single[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('joint_tt_table_summary.tex', 'w') as f:
        f.write('%% Generated by make_joint_tt.py; do not edit.\n\\begin{tabular}{llccccc}\n\\toprule\n'
                'Config. & Observables (had, lep) & median $\\sigma$ & max $\\sigma$ & $N(>3\\sigma)$ & '
                'expected from MC noise & $N(>5\\sigma)$ \\\\\n\\midrule\n')
        f.write('\n'.join(summary[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_jointtt.tex', numbers, __file__)


if __name__ == '__main__':
    main()
