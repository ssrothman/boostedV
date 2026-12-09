#!/usr/bin/env python3
"""Plots of the step-7 E2C histograms (ZX_careful.md step 7) from `run.py configs/ZX_careful_step7.yaml ... --lumi PB`.

    python3 plotting/e2cPlots.py OUT.coffea --out OUTDIR

Categories: the cmsplot registry groupings over (sample, jet-truth class) keys, the class from jets.isBoson:
e2cGroup (signal boson jets of ZZ/WZ->2l2q, ZH and ggZH; DY; Other = every other jet), e2cStack and e2cFine (finer
splits; boson lines at 2 M_Z, 2 M_W, 2 M_H on the linear-x shapes). Both channels summed; inclusive and per pT(jet) bin.
y = E2C per jet, per unit ln x (histograms E2C_*, log x) or per GeV (E2Clin_*, linear x), x = pT(jet) dR. Each figure is
a 2 x 3 grid (particle set x charged / charged + neutral), every panel with a ratio pad:
  e2c_by_group*, e2c_by_process*: the shapes per category, ratio to DY;
  e2c_charged_vs_all*: charged scaled to the charged + neutral total over the x range, ratio charged / all;
  e2c_stack*: the xsec x lumi weighted E2C sum per process (e2cStack), S / B below (each signal over every non-signal
  process); e2c_signal_over_background_{ZV,ZH}*: S / B per set (itself a ratio plot, no pad).
Errors: Sum w^2 of the entries, which ignores the correlation of a jet's entries; the jet count dividing the per-jet
curves and the charged/all scale factor are taken as exact.
"""
import argparse
import os

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import mplhep as hep  # noqa: E402
import numpy as np  # noqa: E402
from coffea.util import load as loadCoffea  # noqa: E402

import cmsplot  # noqa: E402
from bvana import plotting  # noqa: E402
from bvana.samples import PROJECTED_LUMI_PB  # noqa: E402

SETS = ['jet_ch', 'jet_all', 'hemi_ch', 'hemi_all', 'evt_ch', 'evt_all']
SETNAME = {'jet': 'AK8 jet constituents', 'hemi': 'hemisphere opposite the Z', 'evt': 'whole event'}
KIND = {'ch': 'charged', 'all': 'charged + neutral'}
GROUPINGS = ('e2cGroup', 'e2cStack', 'e2cFine')
TAG = ('otherJet', 'bosonJet')                 # isBoson bin -> registry tag
REGISTRY = cmsplot.Registry(plotting.REGISTRY)
# PDG 2024 masses [GeV], drawn in the colour of the matching e2cFine process
BOSON_LINES = (('Z', 91.1876, 'ZZBosonJet'), ('W', 80.3692, 'WZBosonJet'), ('H', 125.20, 'ZHBosonJet'))
SB = (('ZV', 'VBosonJet'), ('ZH', 'ZHBosonJet'))
LUMI = PROJECTED_LUMI_PB / 1000


class Family:
    """One histogram family (prefix E2C_ or E2Clin_): per grouping, process and set, [values (pT bin, x), variances,
    jets (pT bin)]."""

    def __init__(self, out, prefix):
        self.log = prefix == 'E2C_'
        self.width = 'log' if self.log else 'linear'
        h0 = next(iter(next(iter(out['hists'][prefix + SETS[0]].values())).values()))
        self.axis = h0.axes['x']
        self.x = h0.axes['x'].edges
        self.ptEdges = h0.axes['jetPt'].edges
        nP, nX = len(self.ptEdges) - 1, len(self.x) - 1
        self.data = {g: {p: {s: [np.zeros((nP, nX)), np.zeros((nP, nX)), np.zeros(nP)] for s in SETS}
                         for p in REGISTRY.order(g)} for g in GROUPINGS}
        for region, bySample in out['hists']['jets'].items():
            for sample, hj in bySample.items():
                for b, tag in enumerate(TAG):
                    for g in GROUPINGS:
                        d = self.data[g][REGISTRY.assign((sample, tag), g)]
                        for s in SETS:
                            h = out['hists'][prefix + s][region][sample]
                            d[s][0] += h.values()[:, :, b].T
                            d[s][1] += h.variances()[:, :, b].T
                            d[s][2] += hj.values()[:, b]

    def select(self, pb, grouping):
        """{process: {set: [values (x), variances, jets]}} for pT(jet) bin pb, or all bins summed (None); processes
        without jets are left out."""
        sl = slice(None) if pb is None else slice(pb, pb + 1)
        out = {p: {v: [x[sl].sum(axis=0) for x in val] for v, val in d.items()}
               for p, d in self.data[grouping].items()}
        return {p: d for p, d in out.items() if d[SETS[0]][2] > 0}

    def h(self, y, var):
        return cmsplot.weighted(y, var, self.axis)


def perJet(fam, g, proc, v):
    """E2C per jet per unit ln x (or per GeV) of a process in set v."""
    y, v2, n = g[proc][v]
    return cmsplot.transform(fam.h(y / n, v2 / n ** 2), width=fam.width)


def grid():
    """(fig, [[(ax, rax)] * 3] * 2): main pad over a ratio pad per panel."""
    fig = plt.figure(figsize=(30, 20))
    outer = fig.add_gridspec(2, 3, hspace=0.25, wspace=0.3)
    pads = []
    for r in range(2):
        row = []
        for c in range(3):
            inner = outer[r, c].subgridspec(2, 1, height_ratios=[3, 1], hspace=0.05)
            ax = fig.add_subplot(inner[0])
            row.append((ax, fig.add_subplot(inner[1], sharex=ax)))
        pads.append(row)
    return fig, pads


def axes(fam, ax, rax, ylabel, rlabel, logy=None):
    ax.set_xscale('log' if fam.log else 'linear')
    if logy if logy is not None else fam.log:
        ax.set_yscale('log')
    ax.set_xlim(2 if fam.log else fam.x[0], fam.x[-1] if not fam.log else 1000)
    ax.set_ylabel(ylabel)
    ax.tick_params(labelbottom=False)
    rax.set_xlabel(r'$p_T^{jet}\,\Delta R$ [GeV]')
    rax.set_ylabel(rlabel)


def draw(fam, ax, h, **kw):
    hep.histplot(h.values(), fam.x, yerr=np.sqrt(h.variances()), ax=ax, **kw)


def ratioPad(fam, rax, points, colors, **kw):
    for (r, e), c in zip(points, colors):
        hep.histplot(r, fam.x, yerr=e, ax=rax, color=c, **kw)
    rax.axhline(1, color='gray', lw=1)
    rax.set_ylim(*cmsplot.ratioLimits(points))


def finish(fig, pads, selection, path):
    """The CMS label above the grid, one legend below it, the panel names (the first also the selection) as
    handle-free legends, PDF + PNG."""
    first = pads[0][0][0]
    cmsplot.figureLabel(fig, [ax for ax, _ in pads[0]], lumi=LUMI)
    cmsplot.figureLegend(fig, first)
    for r, kind in enumerate(('ch', 'all')):
        for c, s in enumerate(('jet', 'hemi', 'evt')):
            ax = pads[r][c][0]
            name = '%s, %s' % (SETNAME[s], KIND[kind])
            cmsplot.legend(ax, handles=[], title=selection + ', ' + name if ax is first else name,
                           title_fontsize='small')
    cmsplot.save(fig, path)


def shapes(fam, g, grouping, selection, path, bosonLines=False):
    fig, pads = grid()
    procs = [p for p in REGISTRY.order(grouping) if p in g]
    for r, kind in enumerate(('ch', 'all')):
        for c, s in enumerate(('jet', 'hemi', 'evt')):
            ax, rax = pads[r][c]
            v = '%s_%s' % (s, kind)
            curves = {p: perJet(fam, g, p, v) for p in procs}
            for p in procs:
                lab, col, _ = REGISTRY.describe(p, grouping)
                draw(fam, ax, curves[p], color=col, label=lab)
            others = [p for p in procs if p != 'DY']
            ratioPad(fam, rax, [cmsplot.ratio(curves[p], curves['DY']) for p in others],
                     [REGISTRY.describe(p, grouping)[1] for p in others])
            if bosonLines:
                for _, m, p in BOSON_LINES:
                    for a in (ax, rax):
                        a.axvline(2 * m, ls='--', lw=1.5, color=REGISTRY.describe(p, grouping)[1])
            axes(fam, ax, rax, 'E2C / jet / ' + ('d ln x' if fam.log else 'GeV'), 'ratio to DY')
    finish(fig, pads, selection, path)


def chargedVsAll(fam, g, selection, path):
    fig = plt.figure(figsize=(30, 20))
    outer = fig.add_gridspec(2, 3, hspace=0.25, wspace=0.3)
    top = []
    for r, proc in enumerate(('SignalBosonJet', 'DY')):
        lab, col, _ = REGISTRY.describe(proc, 'e2cGroup')
        for c, s in enumerate(('jet', 'hemi', 'evt')):
            inner = outer[r, c].subgridspec(2, 1, height_ratios=[3, 1], hspace=0.05)
            ax = fig.add_subplot(inner[0])
            rax = fig.add_subplot(inner[1], sharex=ax)
            hAll, hCh = perJet(fam, g, proc, s + '_all'), perJet(fam, g, proc, s + '_ch')
            k = g[proc][s + '_all'][0].sum() / g[proc][s + '_ch'][0].sum()
            draw(fam, ax, hAll, color=col, label=KIND['all'])
            draw(fam, ax, fam.h(k * hCh.values(), k ** 2 * hCh.variances()), color=col, ls='--',
                 label=KIND['ch'] + ' (scaled to the same total)')
            rr, ee = cmsplot.ratio(hCh, hAll, 'subset')         # charged pairs are a subset of all pairs
            ratioPad(fam, rax, [(k * rr, k * ee)], [col])
            axes(fam, ax, rax, 'E2C / jet / ' + ('d ln x' if fam.log else 'GeV'), 'charged / all')
            if r == 0:
                top.append(ax)
            name = '%s: %s' % (lab, SETNAME[s])
            cmsplot.legend(ax, title=selection + '\n' + name if r == c == 0 else name, fontsize='x-small',
                           title_fontsize='x-small')
    cmsplot.figureLabel(fig, top, lumi=LUMI)
    cmsplot.save(fig, path)


def background(p, v):
    """Weighted Hist of the summed non-signal e2cStack processes in set v (raw E2C sum)."""
    bkg = [k for k in p if not REGISTRY.describe(k, 'e2cStack')[2]]
    return sum(p[k][v][0] for k in bkg), sum(p[k][v][1] for k in bkg)


def sOverB(fam, p, sig, selection, path):
    fig, axs = plt.subplots(1, 2, figsize=(20, 9), sharey=True)
    lab, col, _ = REGISTRY.describe(sig, 'e2cStack')
    ls = {'jet': '-', 'hemi': '--', 'evt': ':'}
    for ax, kind in zip(axs, ('ch', 'all')):
        for s in ('jet', 'hemi', 'evt'):
            v = '%s_%s' % (s, kind)
            r, e = cmsplot.ratio(fam.h(*p[sig][v][:2]), fam.h(*background(p, v)))
            hep.histplot(r, fam.x, yerr=e, ax=ax, color=col, ls=ls[s], label=SETNAME[s])
        ax.set_xscale('log' if fam.log else 'linear')
        ax.set_xlim(2 if fam.log else fam.x[0], 1000 if fam.log else fam.x[-1])
        ax.set_xlabel(r'$p_T^{jet}\,\Delta R$ [GeV]')
        if not fam.log:
            ax.set_ylim(bottom=0)
    axs[0].set_ylabel('S / B per x bin')
    cmsplot.figureLabel(fig, list(axs), lumi=LUMI)
    for ax, kind in zip(axs, ('ch', 'all')):
        cmsplot.legend(ax, title=('S = %s\n%s\n' % (lab, selection) if ax is axs[0] else '') + KIND[kind],
                       fontsize='x-small', title_fontsize='x-small')
    cmsplot.save(fig, path)


def stack(fam, p, selection, path):
    """Per set: the e2cStack processes stacked (E2C sum per unit ln x or per GeV) with S / B below."""
    fig, pads = grid()
    for r, kind in enumerate(('ch', 'all')):
        for c, s in enumerate(('jet', 'hemi', 'evt')):
            ax, rax = pads[r][c]
            v = '%s_%s' % (s, kind)
            procs = [cmsplot.Process(k, *REGISTRY.describe(k, 'e2cStack'), fam.h(*p[k][v][:2]))
                     for k in REGISTRY.order('e2cStack') if k in p]
            cmsplot.stack(ax, procs, width=fam.width)
            cmsplot.signalOverBackground(rax, procs)
            rax.set_yscale('log')
            axes(fam, ax, rax, 'E2C sum / ' + ('d ln x' if fam.log else 'GeV'), 'S / B')
    finish(fig, pads, selection, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('coffea')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    cmsplot.style()
    out = loadCoffea(args.coffea)
    for prefix, tag in (('E2C_', ''), ('E2Clin_', '_lin')):
        fam = Family(out, prefix)
        e = fam.ptEdges
        for pb in [None] + list(range(len(e) - 1)):
            g = fam.select(pb, 'e2cGroup')
            if pb is None:
                selection, suffix = r'$p_T^{jet} > %g$ GeV' % e[0], ''
            elif pb == len(e) - 2:
                selection, suffix = r'$p_T^{jet} > %g$ GeV' % e[pb], '_pt%g' % e[pb]
            else:
                selection, suffix = (r'$%g < p_T^{jet} < %g$ GeV' % (e[pb], e[pb + 1]),
                                     '_pt%gto%g' % (e[pb], e[pb + 1]))
            if fam.log:
                print(selection, {k: round(float(d['jet_all'][2]), 1) for k, d in g.items()})
            path = lambda name: os.path.join(args.out, name + tag + suffix)
            p = fam.select(pb, 'e2cStack')
            shapes(fam, g, 'e2cGroup', selection, path('e2c_by_group'))
            shapes(fam, fam.select(pb, 'e2cFine'), 'e2cFine', selection, path('e2c_by_process'),
                   bosonLines=not fam.log)
            chargedVsAll(fam, g, selection, path('e2c_charged_vs_all'))
            for key, sig in SB:
                sOverB(fam, p, sig, selection, path('e2c_signal_over_background_' + key))
            stack(fam, p, selection, path('e2c_stack'))


if __name__ == '__main__':
    np.seterr(divide='ignore', invalid='ignore')
    main()
