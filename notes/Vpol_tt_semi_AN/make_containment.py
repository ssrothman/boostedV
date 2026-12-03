"""W jets with incompletely contained decays (one decay quark farther than Delta R = 0.8 from the jet axis), tt l+jets at
generator level: their fraction against the true W pT, with and without the soft-drop mass window; their decay-angle
distribution; the precision of the even parameters with all W jets and with contained ones only; and the bias of the
extraction when the rate of uncontained jets in the pseudo-data differs from the simulation by +-20% (a proxy for a
mismodelling of this category), in units of the statistical uncertainty.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/.claude/skills/cms-plotting:<this directory>).
Inputs: vpolcommon.RECORDS/TTsemi_chain_{jets,tt}.npz (ttcommon.loadJets; W jets = matched to the hadronic W, b quark
outside the jet, true W pT 200-450 GeV, |eta_W| < 2.4). Response from even event numbers, pseudo-data from odd ones
(debiased information of bvana.polar for the precision).
Outputs: containment_table.tex, numbers_containment.tex, <figures>/containment_fraction, containment_costheta (.pdf/.png).
"""
import os

import hist
import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import ttcommon as tc
from bvana import polar, spin

SAMPLE = 'TTsemi_chain'
EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
PT_EDGES = np.array([200, 225, 250, 280, 320, 370, 450])
WINDOW = (65.0, 105.0)


def frac(k, sub, w):
    n, m = w[k].sum(), w[k & sub].sum()
    f = m / n
    return f, np.sqrt(f * (1 - f) * (w[k] ** 2).sum()) / n


def main():
    cmsplot.style()
    numbers, rows = {}, []
    d = tc.loadJets(SAMPLE, variants=False)
    g = np.array([d['jet_all_' + e] for e in EST], dtype=float)
    ok = np.all(np.isfinite(g), axis=0)
    d = {k: v[ok] for k, v in d.items()}
    g = g[:, ok]
    unc = ~d['contained']
    win = (d['jet_sdMass'] > WINDOW[0]) & (d['jet_sdMass'] < WINDOW[1])
    w = np.ones(len(unc))
    # fraction against pT
    cen = (PT_EDGES[1:] + PT_EDGES[:-1]) / 2
    fig, ax = plt.subplots(figsize=(10, 8))
    for name, sel, fmt in (('all W jets', np.ones(len(w), bool), 'o'), ('soft-drop mass window', win, 's')):
        f = [frac(sel & (d['V_pt'] >= a) & (d['V_pt'] < b), unc, w) for a, b in zip(PT_EDGES[:-1], PT_EDGES[1:])]
        ax.errorbar(cen, [100 * x for x, _ in f], yerr=[100 * e for _, e in f], xerr=np.diff(PT_EDGES) / 2, fmt=fmt,
                    label=name)
    ax.set_xlabel(r'true $p_T^W$ [GeV]')
    ax.set_ylabel('Uncontained W jets [%]')
    ax.set_ylim(0, None)
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'containment_fraction'))
    for name, sel in (('All', np.ones(len(w), bool)), ('Window', win)):
        numbers['contUncFrac' + name] = '%.0f' % (100 * frac(sel, unc, w)[0])
        lo = frac(sel & (d['V_pt'] < 250), unc, w)[0]
        hi = frac(sel & (d['V_pt'] >= 370), unc, w)[0]
        numbers['contUncFracLow' + name] = '%.0f' % (100 * lo)
        numbers['contUncFracHigh' + name] = '%.0f' % (100 * hi)
    numbers['contWindowEffUnc'] = '%.0f' % (100 * frac(unc, win, w)[0])
    numbers['contWindowEffCont'] = '%.0f' % (100 * frac(~unc, win, w)[0])
    # decay angle of contained and uncontained jets
    edges = np.linspace(-1, 1, 21)
    ax_ = hist.axis.Regular(20, -1, 1)
    fig, ax, rax = cmsplot.figure(figsize=(10, 9))
    hs = {}
    for name, sel in (('contained', ~unc), ('uncontained', unc)):
        v = np.histogram(d['cosTheta'][sel], edges)[0].astype(float)
        hs[name] = cmsplot.transform(cmsplot.weighted(v, v, ax_), area=True)
        ax.errorbar((edges[1:] + edges[:-1]) / 2, hs[name].values(), yerr=np.sqrt(hs[name].variances()), fmt='o',
                    label=name + ' W jets')
    r, e = cmsplot.ratio(hs['uncontained'], hs['contained'])
    rax.errorbar((edges[1:] + edges[:-1]) / 2, r, yerr=e, fmt='o', color='k')
    rax.axhline(1, color='gray', lw=1)
    rax.set_ylim(*cmsplot.ratioLimits([(r, e)]))
    rax.set_xlabel(r'true $\cos\theta$ of the fermion')
    rax.set_ylabel('Unc. / cont.')
    ax.set_ylabel('Fraction / bin')
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'containment_costheta'))
    # precision and the bias from a mismodelled uncontained rate, per charge, with and without the mass window
    rng = np.random.default_rng(3)
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        for selName, sel in (('all', np.ones(len(w), bool)), ('window', win)):
            for subName, sub in (('all', np.ones(len(w), bool)), ('contained', ~unc)):
                k = sel & sub & (np.sign(d['V_id']) == sgn)
                th, ph, wt = d['thetaStar'][k], d['phiStar'][k], d['w'][k]
                kp = (np.sign(d['V_id']) == sgn)
                r0 = spin.extract(d['thetaStar'][kp], d['phiStar'][kp], 1.0, d['w'][kp])[0]
                t0 = polar.paramsToTheta(r0)
                A = d['event'][k] % 2 == 0
                gk = g[:, k]
                resp = polar.responseMatrix(gk[:, A], th[A], ph[A], np.ones(A.sum()), r0, wt[A])
                gB, wB = gk[:, ~A], wt[~A]
                dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
                cov = (dg * wB) @ dg.T / wB.sum() / wt.sum()
                reps = polar.responseReplicas(gk[:, A], th[A], ph[A], np.ones(A.sum()), r0, wt[A], nboot=30, rng=rng)
                sig = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t0, cov, polar.EVEN))
                cells = ['$%.4f$' % sig[0], '$%.4f$' % sig[3]]
                if subName == 'all':
                    uB = unc[k][~A]
                    base = polar.fitTheta(*polar.meanAndCov(gB, wB), resp, polar.EVEN,
                                          fixed=dict(zip(polar.ODD, t0[5:])))[0]
                    for scale in (1.2, 0.8):
                        val = polar.fitTheta(*polar.meanAndCov(gB, wB * np.where(uB, scale, 1.0)), resp, polar.EVEN,
                                             fixed=dict(zip(polar.ODD, t0[5:])))[0]
                        cells.append('$%+.2f$ / $%+.2f$' % ((val[0] - base[0]) / sig[0], (val[3] - base[3]) / sig[3]))
                        if scale == 1.2:
                            numbers['contBiasRhoZero%s%s' % (selName.capitalize(), ch)] = '%+.1f' % (
                                (val[0] - base[0]) / sig[0])
                else:
                    cells += ['--', '--']
                numbers['contSigRhoZero%s%s%s' % (selName.capitalize(), subName.capitalize(), ch)] = '%.4f' % sig[0]
                rows.append('%s & %s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if selName == 'all' and
                                                       subName == 'all' else '',
                                                       {'all': 'no window', 'window': '$m_{\\mathrm{SD}}$ window'}[selName],
                                                       {'all': 'all', 'contained': 'contained only'}[subName],
                                                       ' & '.join(cells)))
        rows.append('\\addlinespace')
    with open('containment_table.tex', 'w') as f:
        f.write('%% Generated by make_containment.py; do not edit.\n\\begin{tabular}{llllllll}\n\\toprule\n')
        f.write('$W$ & selection & $W$ jets & $\\sigma(\\rhoz)$ & $\\sigma(\\Re D)$ & '
                'uncontained $\\times1.2$ & uncontained $\\times0.8$ \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_containment.tex', numbers, __file__)


if __name__ == '__main__':
    main()
