"""Truth (production) spin-density matrix of the hadronic W in tt l+jets, per W charge and W pT bin, from the generator
hard-process decay angles (vpolcommon.productionRho: |eta_W| < 2.4, nothing that depends on the decays). Rows 'both' pool
the two charges; their q/qbar-odd parameters (Delta, Re S) average opposite-sign values (W+ from t, W- from tbar).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Inputs:
vpolcommon.RECORDS/TTsemi_ext1_lhe.npz (hard-process truth) and _meta.json.
Outputs: truth_table.tex, numbers_truth.tex, <figures>/truth_rho.pdf/png (rho_00 per charge with the ratio W-/W+, and
Delta per charge with the sum W+ + W-, zero under CP; error bars: statistical, from the sample size).
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import vpolcommon as vc
from bvana import polar, spin

FMT = '%.3f'
CH = 'TTsemi'
SAMPLE = 'TTsemi_ext1'
EDGES = vc.PT_BINS + [np.inf]
XMAX = 1300                      # plotted upper edge of the overflow bin (not drawn while it has < 200 W)
COLS = ['rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D', 'Delta', 'Re_S', 'Im_S']
COLTEX = [r'$\rho_{00}$', r'$\Re\rho_{+-}$', r'$\Im\rho_{+-}$', r'$\Re D$', r'$\Im D$', r'$\Delta$', r'$\Re S$',
          r'$\Im S$']
J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)


def hardProcess(sample):
    """Truth rows of the hadronic W from the hard process (lheTruth): laboratory helicity angles of the fermion, W pT,
    eta and charge, in the layout vpolcommon.productionRho reads."""
    import lheTruth as L
    t = dict(np.load(os.path.join(vc.RECORDS, sample + '_lhe.npz')))
    W, f = L.p4(t, 'Wh'), L.p4(t, 'Wh_f')
    th, ph = spin.helicityAnglesP4(W, f)
    pt = np.hypot(W[1], W[2])
    n = len(pt)
    m = vc.meta(sample)
    return {'V_pt': pt, 'V_eta': np.arcsinh(W[3] / pt), 'V_id': t['Wh_id'], 'thetaStar': th, 'phiStar': ph,
            'pMinus': np.ones(n), 'rec_kind': np.zeros(n), 'w': np.full(n, m['sigma_pb'] * 1e3 * vc.LUMI / m['nEvents'])}


def truthTheta(d, lo, hi, charge):
    r, cov = vc.productionRho(CH, d, lo, hi, charge=charge)
    return J9 @ r, J9 @ cov @ J9.T


def main():
    cmsplot.style()
    d = hardProcess(SAMPLE)
    base = np.abs(d['V_eta']) < 2.4
    rows, numbers, vals = [], {}, {}
    for charge, lab, key in [(c[0], c[1], c[2]) for c in vc.CHARGES] + [(None, 'both', '')]:
        vals[charge] = []
        for lo, hi in zip(EDGES[:-1], EDGES[1:]):
            sel = base & (d['V_pt'] >= lo) & (d['V_pt'] < hi) & vc.chargeMask(d, charge)
            if sel.sum() < 200:
                vals[charge].append(None)
                continue
            t, V = truthTheta(d, lo, hi, charge)
            e = np.sqrt(np.diag(V))
            vals[charge].append((t, e))
            cells = ['%s \\pm %s' % (FMT % t[polar.THETA.index(c)], FMT % e[polar.THETA.index(c)]) for c in COLS]
            rows.append('%s & %s & %d & %s \\\\' % (lab, vc.ptBinLabel(lo, hi), sel.sum(),
                                                     ' & '.join('$%s$' % c for c in cells)))
        rows.append('\\addlinespace')
        first = vals[charge][0][0]
        numbers['truthRhoFirstBin' + (key or CH)] = FMT % first[0]
        numbers['truthDeltaFirstBin' + (key or CH)] = FMT % first[polar.THETA.index('Delta')]

    x = np.array([0.5 * (lo + min(hi, XMAX)) for lo, hi in zip(EDGES[:-1], EDGES[1:])])
    xe = np.array([0.5 * (min(hi, XMAX) - lo) for lo, hi in zip(EDGES[:-1], EDGES[1:])])
    fig, axs = plt.subplots(2, 2, figsize=(20, 9), sharex='col',
                            gridspec_kw={'height_ratios': [3, 1], 'hspace': 0.05, 'wspace': 0.3})
    ok = [i for i in range(len(x)) if all(vals[c][i] is not None for c, *_ in vc.CHARGES)]
    for col, p in enumerate(('rho_00', 'Delta')):
        i = polar.THETA.index(p)
        ax, rax = axs[0, col], axs[1, col]
        for c, lab, _, color in vc.CHARGES:
            ax.errorbar(x[ok], [vals[c][j][0][i] for j in ok], yerr=[vals[c][j][1][i] for j in ok], xerr=xe[ok],
                        fmt='o', color=color, label=lab)
        a = np.array([vals[1][j][0][i] for j in ok])
        b = np.array([vals[-1][j][0][i] for j in ok])
        ea = np.array([vals[1][j][1][i] for j in ok])
        eb = np.array([vals[-1][j][1][i] for j in ok])
        if p == 'rho_00':   # independent W+ and W- samples: uncorrelated ratio
            rax.errorbar(x[ok], b / a, yerr=np.abs(b / a) * np.hypot(ea / a, eb / b), xerr=xe[ok], fmt='o', color='k')
            rax.axhline(1, color='gray', lw=0.8)
            rax.set_ylabel(r'$W^-/W^+$')
            ax.set_ylabel(r'$\rho_{00}$ (lab helicity frame, truth)')
        else:
            rax.errorbar(x[ok], a + b, yerr=np.hypot(ea, eb), xerr=xe[ok], fmt='o', color='k')
            rax.axhline(0, color='gray', lw=0.8)
            rax.set_ylabel(r'$W^+ + W^-$')
            ax.axhline(0, color='gray', lw=0.8)
            ax.set_ylabel(r'$\Delta$ (lab helicity frame, truth)')
        rax.set_xlabel(r'$p_{T}^{W}$ [GeV]')
        cmsplot.label(ax)
        cmsplot.legend(ax)
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'truth_rho'))
    with open('truth_table.tex', 'w') as f:
        f.write('%% Generated by make_truth.py; do not edit.\n')
        f.write('\\begin{tabular}{llr%s}\n\\toprule\n' % ('c' * len(COLS)))
        f.write('$W$ charge & $p_{\\mathrm{T}}^W$ [GeV] & Bosons & %s \\\\\n\\midrule\n' % ' & '.join(COLTEX))
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_truth.tex', numbers, __file__)


if __name__ == '__main__':
    main()
