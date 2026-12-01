#!/usr/bin/env python3
"""How well the jet pT and the Z pT measure the true pT of the jet's truth particle (SENSITIVITY_JOURNAL.md).

  python3 studies/ptResolution.py TABLES.coffea -o outdir

TABLES.coffea: run.py output of ../archive/analysis/configs/sensitivityScan.yaml with the `truth` columns. Jets at the sensitivity baseline
(sensitivityScan.py), both channels. Truth: the hadronic boson (truthStatus 0) for VV (WZ + ZZ) and ZH, the recoiling
hard-process parton (truthStatus 3) for DY. Residual r = (pT_true - pT_reco) / pT_true for pT_reco = jet pT and Z pT,
in bins of pT_true. Writes outdir/resolution.md (weighted median, half-width of the central 68%, fraction with |r| > 0.3)
and one figure per sample group and pT_true bin (PDF + PNG): both residuals as fractions of jets with Sum w^2 errors,
and their ratio Z / jet (errors as for independent samples, although both come from the same jets).
"""
import argparse
import os

import hist
import matplotlib

matplotlib.use('Agg')
import mplhep as hep  # noqa: E402
import numpy as np  # noqa: E402

import cmsplot  # noqa: E402
from bvana import scan  # noqa: E402

GROUPS = (('VV', ('WZ', 'ZZ'), 0), ('ZH', ('ZH',), 0), ('DY', ('DY',), 3))
TRUTH_BINS = (0.0, 200.0, 300.0, 400.0, 600.0, np.inf)
R_EDGES = np.linspace(-1.0, 1.0, 101)


def quantiles(x, w, qs):
    """Weighted quantiles, each point at the middle of its weight in the cumulative sum (equal weights: the median of
    an odd sample is its middle value)."""
    o = np.argsort(x)
    c = np.cumsum(w[o]) - w[o] / 2
    return np.interp(np.asarray(qs) * w.sum(), c, x[o])


def summary(r, w):
    """(median, half-width of the central 68%, weighted fraction with |r| > 0.3)."""
    q16, q50, q84 = quantiles(r, w, (0.16, 0.5, 0.84))
    return q50, (q84 - q16) / 2, w[np.abs(r) > 0.3].sum() / w.sum()


def residualFigure(curves, title):
    """curves: [(label, residuals, weights)], the first the ratio denominator; under/overflow go to the edge bins."""
    axis = hist.axis.Variable(R_EDGES)
    fig, ax, rax = cmsplot.figure()
    colors = matplotlib.rcParams['axes.prop_cycle'].by_key()['color']
    hs = []
    for name, r, w in curves:
        rc = np.clip(r, R_EDGES[0], R_EDGES[-1] - 1e-9)
        h = cmsplot.weighted(np.histogram(rc, R_EDGES, weights=w)[0], np.histogram(rc, R_EDGES, weights=w ** 2)[0], axis)
        hs.append(cmsplot.transform(h, area=True))
        med, hw, _ = summary(r, w)
        hep.histplot(hs[-1].values(), R_EDGES, yerr=np.sqrt(hs[-1].variances()), ax=ax, color=colors[len(hs) - 1],
                     label='%s (median %.3f, 68%% half-width %.3f)' % (name, med, hw))
    points = [cmsplot.ratio(h, hs[0]) for h in hs[1:]]
    for (rr, ee), c in zip(points, colors[1:]):
        hep.histplot(rr, R_EDGES, yerr=ee, ax=rax, color=c)
    rax.axhline(1, color='gray', lw=1)
    rax.set_ylim(*cmsplot.ratioLimits(points))
    rax.set_ylabel('ratio to ' + curves[0][0])
    rax.set_xlabel('$(p_T^{true} - p_T^{reco}) / p_T^{true}$')
    ax.set_ylabel('Fraction of jets')
    cmsplot.label(ax)
    cmsplot.legend(ax, title=title, fontsize='x-small', title_fontsize='x-small')
    return fig


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tables')
    ap.add_argument('-o', '--outdir', required=True)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    t = scan.loadTables(a.tables)
    t['absEta'] = np.abs(t['eta'])
    base = (t['zPt'] > 200) & (t['pt'] > 200) & (t['absEta'] < 2.0) & (t['allMediumId'] > 0)
    lines = ['# Jet pT and Z pT vs the true pT', '', 'Tables %s; sensitivity baseline; r = (pT_true - pT_reco) / pT_true.'
             % a.tables, '', 'Matched fraction: weighted fraction of the baseline jets of the group with the given truth'
             ' status.', '',
             '| group | pT_true | matched fraction | jets | jet: median, 68% half-width, f(abs r > 0.3) | '
             'Z: median, 68% half-width, f(abs r > 0.3) |', '|---|---|---|---|---|---|']
    cmsplot.style()
    for name, groups, status in GROUPS:
        g = base & np.isin(t['group'], groups)
        m = g & (t['truthStatus'] == status)
        frac = t['weight'][m].sum() / t['weight'][g].sum()
        for lo, hi in zip(TRUTH_BINS[:-1], TRUTH_BINS[1:]):
            b = m & (t['truthPt'] >= lo) & (t['truthPt'] < hi)
            if b.sum() < 10:
                continue
            w = t['weight'][b]
            curves, cells = [], []
            for reco, name_ in (('pt', 'jet $p_T$'), ('zPt', '$p_T^{\\ell\\ell}$')):
                r = (t['truthPt'][b] - t[reco][b]) / t['truthPt'][b]
                cells.append('%.3f, %.3f, %.3f' % summary(r, w))
                curves.append((name_, r, w))
            fig = residualFigure(curves, '%s, $%g \\leq p_T^{true} < %g$ GeV' % (name, lo, hi))
            cmsplot.save(fig, os.path.join(a.outdir, 'resolution_%s_%g_%g' % (name, lo, hi)))
            lines.append('| %s | %g-%g | %.3f | %d | %s | %s |' % (name, lo, hi, frac, b.sum(), cells[0], cells[1]))
    with open(os.path.join(a.outdir, 'resolution.md'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
