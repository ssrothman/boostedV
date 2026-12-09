"""The fully merged regime: the hadronic W inside a merged top jet, against resolved W jets, in tt l+jets with top
pT > 450 GeV at generator level.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_pt450_merged.npz
(analysis/studies/vpol/make_merged.py), TTsemi_pt450_jets.npz, _variants.npz, _tt.npz, _truth.npz, _meta.json.
Categories per hadronic top (|eta_W| < 2.4): 'merged' (an AK8 jet holds the b and both W quarks: the W candidate is a
pair of its three exclusive kT subjets, chosen by the pair mass closest to M_W, or as the two subjets away from the
true b: an ideal subjet b tag) and 'resolved' (an AK8 W jet with the b outside, vpolcommon.bosonJets).
Per category and W charge: the fraction of tops, the purity of the W candidate (both subjets on the W quarks), the
correlation of the estimators with their true harmonics, and the statistical precision of the even parameters (odd fixed)
(linear moments, response by reweighting the hard-process decay angles (ttcommon.hpByEvent) with the charge's production
rho of all hadronic W with |eta| < 2.4 as reference; debiased information of bvana.polar) per ttcommon.LUMI.
Outputs: merged_table.tex, numbers_merged.tex, <figures>/merged_fraction.pdf/png (fraction of hadronic tops per
category against the top pT; binomial errors).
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
from bvana import polar

SAMPLE = 'TTsemi_pt450'
TOP_BINS = [450, 550, 700, 1000, 1500]
EVEN = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
NAMES = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
         '$\\Im S$']


def loadMerged():
    with np.load(vc.fetch(SAMPLE + '_merged.npz')) as f:
        d = {k: f[k] for k in f.files}
    m = vc.meta(SAMPLE)
    d['w'] = np.full(len(d['event']), m['sigma_pb'] * 1e3 * vc.LUMI / m['nEvents'])
    return d


def precision(g, th, ph, w, rgen, event, rng=np.random.default_rng(31)):
    """Debiased precision (bvana.polar) of the even parameters, odd ones fixed, at the yield per ttcommon.LUMI; response
    from all candidates. Returns 8 values, nan for the odd parameters (not fitted)."""
    free = polar.EVEN
    ok = np.all(np.isfinite(g), axis=0) & np.isfinite(th) & np.isfinite(ph)
    g, th, ph, w = g[:, ok], th[ok], ph[ok], w[ok]
    one = np.ones(len(w))
    resp = polar.responseMatrix(g, th, ph, one, rgen, w)
    reps = polar.responseReplicas(g, th, ph, one, rgen, w, nboot=30, rng=rng)
    dg = g - np.average(g, axis=1, weights=w)[:, None]
    cov = (dg * w) @ dg.T / w.sum() / w.sum()
    sig = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, polar.paramsToTheta(rgen), cov, free))
    return np.concatenate([sig, np.full(8 - len(sig), np.nan)])


def main():
    cmsplot.style()
    m = loadMerged()
    tt = tc.loadTT(SAMPLE)
    jets = vc.loadSample(SAMPLE)
    v = vc.loadSample(SAMPLE, 'variants')
    jets.update({k: x for k, x in v.items() if k not in ('event', 'jetIdx', 'w')})
    numbers, rows = {}, []
    # fractions per top pT (all hadronic tops with |eta_W| < 2.4)
    inAcc = np.abs(tt['Wh_eta']) < 2.4
    mergedEv = np.isin(tt['event'], m['event'])
    res = vc.bosonJets('TTsemi', jets) & (np.abs(jets['V_eta']) < 2.4) & (jets['jet_pt'] > 200)
    resolvedEv = np.isin(tt['event'], jets['event'][res]) & ~mergedEv
    fig, ax = plt.subplots()
    ctr = (np.array(TOP_BINS[1:]) + TOP_BINS[:-1]) / 2
    for lab, sel, col in (('fully merged top jet', mergedEv, '#3f90da'), ('boosted W jet ($b$ outside)', resolvedEv, '#ffa90e')):
        f, e = [], []
        for lo, hi in zip(TOP_BINS[:-1], TOP_BINS[1:]):
            k = inAcc & (tt['th_pt'] >= lo) & (tt['th_pt'] < hi)
            p = sel[k].mean()
            f.append(p)
            e.append(np.sqrt(p * (1 - p) / k.sum()))
        ax.errorbar(ctr, f, e, xerr=np.diff(TOP_BINS) / 2, fmt='o', color=col, label=lab)
    ax.set_xlabel(r'hadronic top $p_T$ [GeV]')
    ax.set_ylabel('Fraction of hadronic tops')
    ax.set_ylim(0, 1)
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'merged_fraction'))
    numbers['mergedFracAll'] = '%.0f' % (100 * mergedEv[inAcc].mean())
    numbers['mergedFracResolved'] = '%.0f' % (100 * resolvedEv[inAcc].mean())
    for charge, sgn in (('plus', 1), ('minus', -1)):
        lab = '$W^+$' if sgn > 0 else '$W^-$'
        rgen = tc._hpRho(SAMPLE, sgn)
        cats = []
        km = (np.sign(m['tt_Wh_id']) == sgn) & (np.abs(m['tt_Wh_eta']) < 2.4)
        thM, phM = tc.hpByEvent(SAMPLE, m['event'][km])
        for choice, name in (('mass', 'merged, $m_{jj}$ closest to $M_W$'), ('bTruth', 'merged, ideal subjet $b$ tag')):
            g = np.concatenate([np.array([m['%s__%s' % (choice, e)][km] for e in EVEN]),
                                np.array([m['%s__Q_%s' % (choice, e)][km] for e in polar.CHARGE_ESTIMATORS])])
            c = np.cos(thM)
            okc = np.isfinite(c) & np.isfinite(g[0])
            r = np.corrcoef((3 * c[okc] ** 2 - 1) / 2, g[0][okc])[0, 1]
            cats.append((name, g, thM, phM, m['w'][km], m['event'][km], m['%s_correct' % choice][km].mean(), r,
                         km.sum()))
        kr = res & (np.sign(jets['V_id']) == sgn) & ~np.isin(jets['event'], m['event'])
        gR = np.concatenate([me.cols(jets, 'E3d', me.EVEN_EST, kr), me.cols(jets, 'Qk0.5', polar.CHARGE_ESTIMATORS,
                                                                            kr)])
        thR, phR = tc.hpByEvent(SAMPLE, jets['event'][kr])
        c = np.cos(thR)
        okc = np.isfinite(c) & np.isfinite(gR[0])
        rR = np.corrcoef((3 * c[okc] ** 2 - 1) / 2, gR[0][okc])[0, 1]
        cats.append(('boosted $W$ jet', gR, thR, phR, jets['w'][kr],
                     jets['event'][kr], np.nan, rR, kr.sum()))
        ideal = []
        for name, g, th, ph, w, ev, pur, r, n in cats[1:]:
            c, p = np.cos(th), ph
            sn = np.sqrt(1 - c * c)
            tr = np.array([(3 * c * c - 1) / 2, np.cos(2 * p), np.sin(2 * p), sn * c * np.cos(p), sn * c * np.sin(p),
                           c, sn * np.cos(p), sn * np.sin(p)])
            ideal.append(('%s: true angles' % ('merged' if name.startswith('merged') else 'boosted $W$'), tr, th, ph, w,
                          ev, np.nan, 1.0, n))
        cats = cats + ideal
        for name, g, th, ph, w, ev, pur, r, n in cats:
            # every row like for like: the energy-flow observables (E1C rows) or the even harmonics (true angles)
            g = g[:5] if name.endswith('true angles') else g[:-len(polar.CHARGE_ESTIMATORS)]
            s = precision(g, th, ph, w, rgen, ev)
            rows.append('%s & %s & %d & %s & %.2f & %s \\\\' % (lab, name, n, '--' if np.isnan(pur) else
                                                               '%.0f\\%%' % (100 * pur), r, ' & '.join(
                                                                   '$%.3f$' % x if np.isfinite(x) else ('--' if np.isnan(x) else 'unconstr.') for x in s)))
            key = {'merged, $m_{jj}$ closest to $M_W$': 'Mass', 'merged, ideal subjet $b$ tag': 'Btag',
                   'boosted $W$ jet': 'Resolved', 'merged: true angles': 'MergedTrue',
                   'boosted $W$: true angles': 'ResolvedTrue'}[name]
            numbers['merged%sSigRhoZero%s' % (key, charge)] = '%.3f' % s[0]
            numbers['merged%sSigSqrtN%s' % (key, charge)] = '%.1f' % (s[0] * np.sqrt(n))    # per-event precision
            numbers['merged%sSigReD%s' % (key, charge)] = '%.3f' % s[3]
            if not np.isnan(pur):
                numbers['merged%sPurity%s' % (key, charge)] = '%.0f' % (100 * pur)
            numbers['merged%sCorrPTwo%s' % (key, charge)] = '%.2f' % r
        rows.append('\\addlinespace')
    with open('merged_table.tex', 'w') as f:
        f.write('%% Generated by make_merged_an.py; do not edit.\n\\resizebox{\\textwidth}{!}{\\begin{tabular}{llrcc' +
                'c' * 8 + '}\n\\toprule\n')
        f.write('$W_h$ & category & jets & purity & $r(\\hat P_2)$ & \\multicolumn{8}{c}{$\\sigma$ (%g fb$^{-1}$)} '
                '\\\\\n & & & & & %s \\\\\n\\midrule\n' % (tc.LUMI, ' & '.join(NAMES)))
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}}\n')
    anNumbers.writeNumbers('numbers_merged.tex', numbers, __file__)


if __name__ == '__main__':
    main()
