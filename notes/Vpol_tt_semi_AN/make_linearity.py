"""Linearity of the hadronic-W E1C estimators in their true harmonics (review item 6.3), tt l+jets at generator level.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_jets.npz, _variants.npz,
_tt.npz (ttcommon.loadJets: hadronic-W jets, true W pT 200-450 GeV, |eta| < 2.4).
Per estimator g and its leading-order target harmonic h: correlation r, correlation ratio eta (eta^2 = Var(E[g|h]) /
Var(g), from 40 quantile bins of h, corrected for the bin-mean noise), linearity r^2/eta^2 (1 when E[g|h] is a line),
least-squares slope and intercept of g on h, and the slope expected at leading order (1).
Outputs: linearity_table.tex, numbers_linearity.tex, <figures>/linearity_profiles.pdf/png (profiles E[g|h] with
their fitted line, error bars: standard error of the bin mean).
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import ttcommon as tc

NBINS = 40
# (label, column, target)
EST = [
    (r'$\hat P_2$', 'jet_all_P2', 'P2'),
    (r'$\hat P_2$ (finite boost)', 'E3d__P2x', 'P2'),
    (r'$g_{\cos2\phi}$', 'jet_all_cos2phi', 'cos2'),
    (r'$g_{\sin2\phi}$', 'jet_all_sin2phi', 'sin2'),
    (r'$g_{sc\cos\phi}$', 'jet_all_sDcos', 'scc'),
    (r'$g_{sc\sin\phi}$', 'jet_all_sDsin', 'scs'),
    (r'$g_{sc\cos\phi}$ (finite boost)', 'E3d__sDx_cos', 'scc'),
    (r'$g_{c\cos\phi}$', 'jet_all_D_cos', 'cc'),
    (r'$g_{c\sin\phi}$', 'jet_all_D_sin', 'cs'),
    (r'$g_{c\cos\phi}$ (finite boost)', 'E3d__Dx_cos', 'cc'),
]
SHORT = {'jet_all_P2': r'$\hat P_2$', 'E3d__P2x': r'$\hat P_2^{x}$', 'jet_all_cos2phi': r'$g_{\cos2\phi}$',
         'jet_all_sin2phi': r'$g_{\sin2\phi}$', 'jet_all_sDcos': r'$g_{sc\cos\phi}$',
         'jet_all_sDsin': r'$g_{sc\sin\phi}$', 'E3d__sDx_cos': r'$g_{sc\cos\phi}^{x}$',
         'jet_all_D_cos': r'$g_{c\cos\phi}$', 'jet_all_D_sin': r'$g_{c\sin\phi}$',
         'E3d__Dx_cos': r'$g_{c\cos\phi}^{x}$'}
TARGET = {'P2': r'$P_2(\cos\theta)$', 'cos2': r'$\cos2\phi$', 'sin2': r'$\sin2\phi$',
          'scc': r'$\sin\theta\cos\theta\cos\phi$', 'scs': r'$\sin\theta\cos\theta\sin\phi$',
          'cc': r'$\cos\theta\cos\phi$', 'cs': r'$\cos\theta\sin\phi$'}


def targets(d):
    c, p = d['cosTheta'], d['phiStar']
    s = np.sqrt(1 - c * c)
    return {'P2': (3 * c * c - 1) / 2, 'cos2': np.cos(2 * p), 'sin2': np.sin(2 * p), 'scc': s * c * np.cos(p),
            'scs': s * c * np.sin(p), 'cc': c * np.cos(p), 'cs': c * np.sin(p)}


def profile(h, g):
    """Quantile-binned means of h and g, standard errors of the g means, and the bin index of each entry."""
    edges = np.quantile(h, np.linspace(0, 1, NBINS + 1))
    edges[-1] += 1e-12
    b = np.clip(np.searchsorted(edges, h, side='right') - 1, 0, NBINS - 1)
    n = np.bincount(b, minlength=NBINS)
    hm = np.bincount(b, h, NBINS) / n
    gm = np.bincount(b, g, NBINS) / n
    gv = np.bincount(b, g * g, NBINS) / n - gm ** 2
    return hm, gm, np.sqrt(gv / n), n, b


def measures(h, g):
    ok = np.isfinite(h) & np.isfinite(g)
    h, g = h[ok], g[ok]
    r = np.corrcoef(h, g)[0, 1]
    slope, icpt = np.polyfit(h, g, 1)
    hm, gm, ge, n, b = profile(h, g)
    # eta^2 = between-bin variance of E[g|h] / Var(g); the expected noise of the bin means is subtracted
    vg = g.var()
    between = np.sum(n * (gm - g.mean()) ** 2) / len(g)
    noise = np.sum(n * ge ** 2) / len(g)
    eta2 = max(between - noise, 0) / vg
    line = icpt + slope * hm
    chi2 = np.sum(((gm - line) / ge) ** 2)
    return {'r': r, 'eta': np.sqrt(eta2), 'lin': r * r / eta2 if eta2 > 0 else np.nan, 'slope': slope, 'icpt': icpt,
            'chi2': chi2, 'ndf': NBINS - 2, 'prof': (hm, gm, ge), 'n': len(g)}


def main():
    cmsplot.style()
    d = tc.loadJets('TTsemi')
    tgt = targets(d)
    rows, res = [], {}
    for lab, col, t in EST:
        m = measures(tgt[t], d[col])
        res[col] = m
        rows.append('%s & %s & $%.3f$ & $%.3f$ & $%.3f$ & $%.3f$ & $%+.3f$ & $%.0f/%d$ \\\\' % (
            lab, TARGET[t], m['r'], m['eta'], m['lin'], m['slope'], m['icpt'], m['chi2'], m['ndf']))
    anNumbers.writeTable('linearity_table.tex', 'llcccccc',
                         'Estimator $g$ & Target $h$ & $r$ & $\\eta$ & $r^2/\\eta^2$ & slope & intercept & '
                         '$\\chi^2/\\mathrm{ndf}$ (line) \\\\', rows, __file__)

    fig, axs = plt.subplots(2, 5, figsize=(26, 10))
    for ax, (lab, col, t) in zip(axs.ravel(), EST):
        m = res[col]
        hm, gm, ge = m['prof']
        ax.errorbar(hm, gm, ge, fmt='o', ms=3, color='k', label='profile')
        x = np.linspace(hm.min(), hm.max(), 2)
        ax.plot(x, m['icpt'] + m['slope'] * x, color='#3f90da', label='least-squares line')
        ax.plot(x, x, color='#94a4a2', ls='--', label='slope 1')
        ax.set_xlabel(TARGET[t])
        ax.set_ylabel(r'$\langle g \mid h\rangle$')
        cmsplot.legend(ax, handles=[], title=SHORT[col])
    fig.subplots_adjust(wspace=0.35, hspace=0.3)
    cmsplot.figureLabel(fig, list(axs[0]))
    cmsplot.figureLegend(fig, axs[0, 0], 3, 0.04)
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'linearity_profiles'))

    lins = [res[c]['lin'] for _, c, _ in EST]
    anNumbers.writeNumbers('numbers_linearity.tex', {
        'linNJets': '%d' % res['jet_all_P2']['n'],
        'linMinLinearity': '%.2f' % min(lins),
        'linPTwoSlope': '%.2f' % res['jet_all_P2']['slope'],
        'linPTwoXSlope': '%.2f' % res['E3d__P2x']['slope'],
        'linCosTwoSlope': '%.2f' % res['jet_all_cos2phi']['slope'],
        'linDcosSlope': '%.2f' % res['jet_all_D_cos']['slope'],
        'linDxcosSlope': '%.2f' % res['E3d__Dx_cos']['slope'],
        'linPTwoLin': '%.3f' % res['jet_all_P2']['lin'],
        'linCosTwoLin': '%.3f' % res['jet_all_cos2phi']['lin'],
    }, __file__)


if __name__ == '__main__':
    main()
