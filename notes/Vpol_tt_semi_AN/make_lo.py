"""Leading-order accuracy of the E1C observables against the boost: mean |estimator - true harmonic| for exactly boosted
two-parton W decays (make_estimators.loGamma), for the small-angle forms and the finite-boost forms.
Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>; no records).
Outputs: <figures>/estimators_lo_gamma.pdf/png, numbers_lo.tex.
"""
import os

import matplotlib.pyplot as plt

import anNumbers
import anPaths
import cmsplot
from make_estimators import loGamma


def main():
    numbers = {}
    cmsplot.style()
    gammas, dev = loGamma()
    fig, ax = plt.subplots()
    for k, lab, ls in (('P2', r'$\hat P_2$', 'o-'), ('D', r'$\mathcal{D}$', 's-')):
        ax.plot(gammas, dev[k], ls, label=lab + ' (small-angle form)')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.set_xticks([2, 5, 10, 20, 50], ['2', '5', '10', '20', '50'])
    ax.text(0.04, 0.12, 'finite-boost forms: deviation < $%s$' % anNumbers.power10(max(dev['P2x'].max(), dev['Dx'].max(), 1e-12))[12:-1],
            transform=ax.transAxes, fontsize=14)
    ax.set_xlabel(r'Boost $\gamma = E_W/m_W$')
    ax.set_ylabel('Mean |estimator - true harmonic|')
    ax.text(0.04, 0.05, r"$W\to q\bar q'$ partons, exact kinematics, $m=80.4$ GeV", transform=ax.transAxes,
            fontsize=14)
    cmsplot.label(ax)
    cmsplot.legend(ax)
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'estimators_lo_gamma'))
    for gam in (2.5, 5.0):
        i = list(gammas).index(gam)
        tag = {2.5: 'TwoHalf', 5.0: 'Five'}[gam]
        numbers['loDevPtwo' + tag] = '%.3f' % dev['P2'][i]
        numbers['loDevD' + tag] = '%.3f' % dev['D'][i]
    numbers['loMaxExact'] = anNumbers.power10(max(dev['P2x'].max(), dev['Dx'].max(), 1e-12))
    anNumbers.writeNumbers('numbers_lo.tex', numbers, __file__)


if __name__ == '__main__':
    main()
