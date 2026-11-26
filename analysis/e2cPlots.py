#!/usr/bin/env python3
"""Plots of the step-7 E2C histograms (ZX_careful_step7_plan.md) from `run.py configs/ZX_careful_step7.yaml ... --lumi PB`.

    python3 e2cPlots.py OUT.coffea --out OUTDIR

Groups: signal = boson jets (jets.isBoson) of the signal samples (ZZ->2l2q, WZ->2l2q, ZH and ggZH with H->bb, cc, gg); DY;
other = every other jet (tt, single top, ZZ->4l, WZ->3l, WW and the non-boson jets of the signal samples). The stack plots
(e2c_stack*) show the xsec x lumi weighted E2C sum of each process (PROCESSES) with a signal / background ratio pad. Both channels summed; inclusive and per pT(jet) bin. y = E2C per jet, per unit
ln x (histograms E2C_*, log x) or per GeV (E2Clin_*, linear x from 50 to 500 GeV), x = pT(jet) dR. Errors: Sum w^2 of the
entries, which ignores the correlation of a jet's entries.
"""
import argparse
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from coffea.util import load as loadCoffea

SIGNAL = ('ZZto2L2Q', 'WZto2L2Q', 'ZH_', 'ggZH_')
SETS = ['jet_ch', 'jet_all', 'hemi_ch', 'hemi_all', 'evt_ch', 'evt_all']
COL = {'signal': '#0072B2', 'DY': '#D55E00', 'other': '#6b6b6b'}
LAB = {'signal': 'signal (boson jet)', 'DY': 'DY', 'other': 'other'}
SETNAME = {'jet': 'AK8 jet constituents', 'hemi': 'hemisphere opposite the Z', 'evt': 'whole event'}
KIND = {'ch': 'charged', 'all': 'charged + neutral'}


# (label, colour), bottom of the stack first; colours: dataviz reference palette, validated in this order (legend = relief)
PROCESSES = [('DY', '#2a78d6'), ('tt, tW', '#eb6834'), ('WW, WZ->3l, ZZ->4l', '#1baf7a'),
             ('VV, VH samples: not the boson jet', '#eda100'), ('VV->2l2q: boson jet', '#e87ba4'), ('ZH, ggZH: boson jet', '#6250d6')]
SIGNAL_PROCESSES = {'VV->2l2q: boson jet', 'ZH, ggZH: boson jet'}


def process(sample, isBoson):
    if sample.startswith(SIGNAL):
        if not isBoson:
            return 'VV, VH samples: not the boson jet'
        return 'VV->2l2q: boson jet' if sample.startswith(('ZZto2L2Q', 'WZto2L2Q')) else 'ZH, ggZH: boson jet'
    if sample.startswith('DYto2L'):
        return 'DY'
    return 'tt, tW' if sample.startswith(('TTto', 'TWminus', 'TbarWplus')) else 'WW, WZ->3l, ZZ->4l'


def group(sample, isBoson):
    if sample.startswith(SIGNAL):
        return 'signal' if isBoson else 'other'
    return 'DY' if sample.startswith('DYto2L') else 'other'


class Family:
    """One histogram family (prefix E2C_ or E2Clin_): per group and set, [values (pT bin, x), variances, jets (pT bin)]."""

    def __init__(self, out, prefix):
        self.log = prefix == 'E2C_'
        h0 = next(iter(next(iter(out['hists'][prefix + SETS[0]].values())).values()))
        self.x = h0.axes['x'].edges
        self.ptEdges = h0.axes['jetPt'].edges
        self.width = np.log(self.x[1:] / self.x[:-1]) if self.log else np.diff(self.x)
        nP, nX = len(self.ptEdges) - 1, len(self.x) - 1
        self.g = {k: {s: [np.zeros((nP, nX)), np.zeros((nP, nX)), np.zeros(nP)] for s in SETS} for k in COL}
        self.p = {k: {s: [np.zeros((nP, nX)), np.zeros((nP, nX)), np.zeros(nP)] for s in SETS} for k, _ in PROCESSES}
        for region, bySample in out['hists']['jets'].items():
            for sample, hj in bySample.items():
                for b in (0, 1):
                    for d, key in ((self.g, group(sample, b)), (self.p, process(sample, b))):
                        for s in SETS:
                            h = out['hists'][prefix + s][region][sample]
                            d[key][s][0] += h.values()[:, :, b].T
                            d[key][s][1] += h.variances()[:, :, b].T
                            d[key][s][2] += hj.values()[:, b]

    def select(self, pb, processes=False):
        """{group (or process): {set: [values (x), variances, jets]}} for pT(jet) bin pb, or all bins summed (None)."""
        sl = slice(None) if pb is None else slice(pb, pb + 1)
        return {k: {v: [x[sl].sum(axis=0) for x in val] for v, val in d.items()}
                for k, d in (self.p if processes else self.g).items()}


def curve(fam, g, grp, v):
    y, v2, n = g[grp][v]
    return y / n / fam.width, np.sqrt(v2) / n / fam.width


def axes(fam, ax, ylabel):
    if fam.log:
        ax.set_xscale('log')
        ax.set_yscale('log')
        ax.set_xlim(2, 1000)
    else:
        ax.set_xlim(fam.x[0], fam.x[-1])
    ax.set_xlabel(r'$p_T^{jet}\,\Delta R$ [GeV]')
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.25, lw=0.5)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)


def step(fam, ax, y, e=None, **kw):
    ax.step(fam.x[:-1], y, where='post', lw=1.4, **kw)
    if e is not None:
        ax.fill_between(fam.x[:-1], y - e, y + e, step='post', alpha=0.2, color=kw.get('color'), lw=0)


def finish(fig, axs, title, path):
    axs.flat[0].legend(frameon=False, fontsize=9)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def shapes(fam, g, title, path):
    fig, axs = plt.subplots(2, 3, figsize=(13, 7.5), sharex=True, sharey='row')
    for r, kind in enumerate(('ch', 'all')):
        for c, s in enumerate(('jet', 'hemi', 'evt')):
            for grp in COL:
                y, e = curve(fam, g, grp, '%s_%s' % (s, kind))
                step(fam, axs[r, c], y, e, color=COL[grp], label=LAB[grp])
            axes(fam, axs[r, c], 'E2C / jet / ' + ('d ln x' if fam.log else 'GeV'))
            axs[r, c].set_title('%s, %s' % (SETNAME[s], KIND[kind]), fontsize=10)
    finish(fig, axs, title, path)


def chargedVsAll(fam, g, title, path):
    fig, axs = plt.subplots(2, 3, figsize=(13, 7.5), sharex=True)
    for r, grp in enumerate(('signal', 'DY')):
        for c, s in enumerate(('jet', 'hemi', 'evt')):
            for kind, ls in (('all', '-'), ('ch', '--')):
                y, _ = curve(fam, g, grp, '%s_%s' % (s, kind))
                step(fam, axs[r, c], y, ls=ls, color=COL[grp], label=KIND[kind])
            axes(fam, axs[r, c], 'E2C / jet / ' + ('d ln x' if fam.log else 'GeV'))
            axs[r, c].set_title('%s: %s' % (LAB[grp], SETNAME[s]), fontsize=10)
    finish(fig, axs, title, path)


def sOverB(fam, g, title, path):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    ls = {'jet': '-', 'hemi': '--', 'evt': ':'}
    for ax, kind in zip(axs, ('ch', 'all')):
        for s in ('jet', 'hemi', 'evt'):
            v = '%s_%s' % (s, kind)
            S, S2 = g['signal'][v][0], g['signal'][v][1]
            B, B2 = g['DY'][v][0] + g['other'][v][0], g['DY'][v][1] + g['other'][v][1]
            ratio = np.divide(S, B, out=np.full_like(S, np.nan), where=B > 0)
            rel = np.divide(S2, S ** 2, out=np.zeros_like(S), where=S > 0) + np.divide(B2, B ** 2, out=np.zeros_like(B), where=B > 0)
            step(fam, ax, ratio, ratio * np.sqrt(rel), ls=ls[s], color='#0072B2', label=SETNAME[s])
        axes(fam, ax, 'S / B per x bin')
        if not fam.log:
            ax.set_ylim(bottom=0)
        ax.set_title(KIND[kind], fontsize=10)
    finish(fig, axs, title, path)


def stack(fam, p, title, path):
    """Per set: the processes stacked (E2C sum per unit ln x or per GeV) and S / B below."""
    fig = plt.figure(figsize=(14, 9))
    outer = fig.add_gridspec(2, 3, hspace=0.35, wspace=0.28)
    for r, kind in enumerate(('ch', 'all')):
        for c, s in enumerate(('jet', 'hemi', 'evt')):
            v = '%s_%s' % (s, kind)
            inner = outer[r, c].subgridspec(2, 1, height_ratios=[3, 1], hspace=0.05)
            ax, rx = fig.add_subplot(inner[0]), fig.add_subplot(inner[1])
            base = np.zeros(len(fam.x) - 1)
            for name, col in PROCESSES:
                y = p[name][v][0] / fam.width
                ax.stairs(base + y, fam.x, baseline=base, fill=True, color=col, edgecolor='white', lw=0.4, label=name)
                base = base + y
            S = sum(p[k][v][0] for k in SIGNAL_PROCESSES)
            S2 = sum(p[k][v][1] for k in SIGNAL_PROCESSES)
            B = sum(p[k][v][0] for k, _ in PROCESSES if k not in SIGNAL_PROCESSES)
            B2 = sum(p[k][v][1] for k, _ in PROCESSES if k not in SIGNAL_PROCESSES)
            ratio = np.divide(S, B, out=np.full_like(S, np.nan), where=B > 0)
            rel = np.divide(S2, S ** 2, out=np.zeros_like(S), where=S > 0) + np.divide(B2, B ** 2, out=np.zeros_like(B), where=B > 0)
            step(fam, rx, ratio, ratio * np.sqrt(rel), color='#222222')
            for a in (ax, rx):
                axes(fam, a, '')
            ax.set_ylabel('E2C sum / ' + ('d ln x' if fam.log else 'GeV'))
            ax.set_xlabel('')
            ax.tick_params(labelbottom=False)
            rx.set_ylabel('S / B')
            rx.set_yscale('linear')
            rx.set_ylim(bottom=0)
            ax.set_title('%s, %s' % (SETNAME[s], KIND[kind]), fontsize=10)
            if r == 0 and c == 0:
                ax.legend(frameon=False, fontsize=7.5, loc='lower left' if fam.log else 'upper right')
    fig.suptitle(title + r',  $300\,\mathrm{fb^{-1}}$ (projection)', fontsize=11)
    fig.savefig(path, dpi=140, bbox_inches='tight')
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('coffea')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    out = loadCoffea(args.coffea)
    for prefix, tag in (('E2C_', ''), ('E2Clin_', '_lin')):
        fam = Family(out, prefix)
        e = fam.ptEdges
        for pb in [None] + list(range(len(e) - 1)):
            g = fam.select(pb)
            if pb is None:
                title, suffix = r'$p_T^{jet} > %g$ GeV' % e[0], ''
            elif pb == len(e) - 2:
                title, suffix = r'$p_T^{jet} > %g$ GeV' % e[pb], '_pt%g' % e[pb]
            else:
                title, suffix = r'$%g < p_T^{jet} < %g$ GeV' % (e[pb], e[pb + 1]), '_pt%gto%g' % (e[pb], e[pb + 1])
            if fam.log:
                print(title, {grp: round(float(g[grp]['jet_all'][2]), 1) for grp in COL})
            for fn, name in ((shapes, 'e2c_by_group'), (chargedVsAll, 'e2c_charged_vs_all'), (sOverB, 'e2c_signal_over_background')):
                fn(fam, g, title, os.path.join(args.out, name + tag + suffix + '.png'))
            stack(fam, fam.select(pb, processes=True), title, os.path.join(args.out, 'e2c_stack' + tag + suffix + '.png'))


if __name__ == '__main__':
    main()
