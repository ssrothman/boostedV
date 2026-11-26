#!/usr/bin/env python3
"""Demo plots of the step-7 E2C histograms of e2cStudy.py (ZX_careful_step7_plan.md).

    python3 e2cPlots.py --dir DIR --out OUTDIR [--lumi 300000]

DIR holds <sample>.npz and <sample>_meta.json for every sample. Weights: xsec x lumi / genEventSumw of the files read (so a subset of files
is normalised to its own luminosity share). Groups: signal = boson jets of the signal samples; DY; other = every other jet (tt, single top, ZZ->4l, WZ->3l, WW and the
non-boson jets of the signal samples). Both channels summed. y = E2C per jet, per unit ln x, x = pT(jet) dR.
"""
import argparse
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import yaml

import e2cStudy as e2c

SIGNAL = ('ZZto2L2Q', 'WZto2L2Q', 'ZH_', 'ggZH_')
COL = {'signal': '#0072B2', 'DY': '#D55E00', 'other': '#6b6b6b'}
LAB = {'signal': 'signal (boson jet)', 'DY': 'DY', 'other': 'other'}
SETNAME = {'jet': 'AK8 jet constituents', 'hemi': 'hemisphere opposite the Z', 'evt': 'whole event'}
KIND = {'ch': 'charged', 'all': 'charged + neutral'}
TAG, SUFFIX = '', ''
X = e2c.X_EDGES
XC = np.sqrt(X[1:] * X[:-1])
DLN = np.log(X[1:] / X[:-1])


def load(d, lumi):
    xs = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'xsec.yaml')))
    g = {k: {s: [np.zeros((e2c.NP, e2c.NX)), np.zeros((e2c.NP, e2c.NX)), np.zeros(e2c.NP)] for s in e2c.SETS} for k in COL}
    for f in sorted(os.listdir(d)):
        if not f.endswith('.npz'):
            continue
        name = f[:-4]
        meta = json.load(open(os.path.join(d, name + '_meta.json')))
        scale = xs[name]['xsec'] * lumi / meta['genEventSumw']
        z = np.load(os.path.join(d, f))
        isSig = name.startswith(SIGNAL)
        jets = z['jets'][..., 0].sum(axis=0)                 # (class, pT bin)
        for cls in (0, 1):
            # isBoson (class 1) defines the signal only in the signal samples; background samples count every jet
            if isSig:
                grp = 'signal' if cls == 1 else 'other'
            else:
                grp = 'DY' if name.startswith('DYto2L') else 'other'
            for v in e2c.SETS:
                g[grp][v][0] += scale * z['x_' + v][:, cls, :, 1:-1].sum(axis=0)
                g[grp][v][1] += scale ** 2 * z['x2_' + v][:, cls, :, 1:-1].sum(axis=0)
                g[grp][v][2] += scale * jets[cls]
    return g


def select(g, pb):
    """g restricted to pT(jet) bin pb (None: all bins summed)."""
    sl = slice(None) if pb is None else slice(pb, pb + 1)
    return {k: {v: [x[sl].sum(axis=0) for x in val] for v, val in d.items()} for k, d in g.items()}


def curve(g, grp, v):
    """E2C per jet and per unit ln x, and its statistical error."""
    y, v2, n = g[grp][v]
    return y / n / DLN, np.sqrt(v2) / n / DLN


def axes(ax, ylabel):
    ax.set_xscale('log')
    ax.set_xlim(2, 1000)
    ax.set_xlabel(r'$p_T^{jet}\,\Delta R$ [GeV]')
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.25, lw=0.5)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)


def draw(ax, x, y, e, **kw):
    ax.step(X[:-1], y, where='post', lw=1.4, **kw)
    ax.fill_between(X[:-1], y - e, y + e, step='post', alpha=0.2, color=kw.get('color'), lw=0)


def shapes(g, out):
    fig, axs = plt.subplots(2, 3, figsize=(13, 7.5), sharex=True, sharey='row')
    for r, kind in enumerate(('ch', 'all')):
        for c, s in enumerate(('jet', 'hemi', 'evt')):
            ax = axs[r, c]
            for grp in COL:
                y, e = curve(g, grp, '%s_%s' % (s, kind))
                draw(ax, XC, y, e, color=COL[grp], label=LAB[grp])
            axes(ax, 'E2C / jet / d ln x')
            ax.set_title('%s, %s' % (SETNAME[s], KIND[kind]), fontsize=10)
            ax.set_yscale('log')
    axs[0, 0].legend(frameon=False, fontsize=9)
    fig.suptitle(TAG, fontsize=11)
    fig.tight_layout()
    fig.savefig(out + '/e2c_by_group' + SUFFIX + '.png', dpi=140)
    plt.close(fig)


def chargedVsAll(g, out):
    fig, axs = plt.subplots(2, 3, figsize=(13, 7.5), sharex=True)
    for r, grp in enumerate(('signal', 'DY')):
        for c, s in enumerate(('jet', 'hemi', 'evt')):
            ax = axs[r, c]
            for kind, ls in (('all', '-'), ('ch', '--')):
                y, e = curve(g, grp, '%s_%s' % (s, kind))
                ax.step(X[:-1], y, where='post', lw=1.4, ls=ls, color=COL[grp], label=KIND[kind])
            axes(ax, 'E2C / jet / d ln x')
            ax.set_yscale('log')
            ax.set_title('%s: %s' % (LAB[grp], SETNAME[s]), fontsize=10)
    axs[0, 0].legend(frameon=False, fontsize=9)
    fig.suptitle(TAG, fontsize=11)
    fig.tight_layout()
    fig.savefig(out + '/e2c_charged_vs_all' + SUFFIX + '.png', dpi=140)
    plt.close(fig)


def sOverB(g, out):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    ls = {'jet': '-', 'hemi': '--', 'evt': ':'}
    for ax, kind in zip(axs, ('ch', 'all')):
        for s in ('jet', 'hemi', 'evt'):
            v = '%s_%s' % (s, kind)
            S, S2 = g['signal'][v][0], g['signal'][v][1]
            B = g['DY'][v][0] + g['other'][v][0]
            B2 = g['DY'][v][1] + g['other'][v][1]
            ratio = np.divide(S, B, out=np.full_like(S, np.nan), where=B > 0)
            err = ratio * np.sqrt(np.divide(S2, S ** 2, out=np.zeros_like(S), where=S > 0) + np.divide(B2, B ** 2, out=np.zeros_like(B), where=B > 0))
            ax.step(X[:-1], ratio, where='post', lw=1.4, ls=ls[s], color='#0072B2', label=SETNAME[s])
            ax.fill_between(X[:-1], ratio - err, ratio + err, step='post', alpha=0.15, color='#0072B2', lw=0)
        axes(ax, 'S / B per x bin')
        ax.set_yscale('log')
        ax.set_title(KIND[kind], fontsize=10)
    axs[0].legend(frameon=False, fontsize=9)
    fig.suptitle(TAG, fontsize=11)
    fig.tight_layout()
    fig.savefig(out + '/e2c_signal_over_background' + SUFFIX + '.png', dpi=140)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dir', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--lumi', type=float, default=300000.0)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    gAll = load(args.dir, args.lumi)
    global TAG, SUFFIX
    edges = e2c.PT_EDGES
    for pb in [None] + list(range(e2c.NP)):
        g = select(gAll, pb)
        if pb is None:
            TAG, SUFFIX = r'$p_T^{jet} > 200$ GeV', ''
        elif pb == e2c.NP - 1:
            TAG, SUFFIX = r'$p_T^{jet} > %g$ GeV' % edges[pb], '_pt%g' % edges[pb]
        else:
            TAG, SUFFIX = r'$%g < p_T^{jet} < %g$ GeV' % (edges[pb], edges[pb + 1]), '_pt%gto%g' % (edges[pb], edges[pb + 1])
        print(TAG, {grp: round(g[grp]['jet_all'][2], 1) for grp in COL})
        shapes(g, args.out)
        chargedVsAll(g, args.out)
        sOverB(g, args.out)


if __name__ == '__main__':
    main()
