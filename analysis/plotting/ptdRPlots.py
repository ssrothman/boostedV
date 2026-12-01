#!/usr/bin/env python3
"""AK8-jet E2C vs jet pT x Delta R: stacked processes with a (DY + X) / DY ratio pad, for jets with pT > 600 GeV,
without a tagger cut and with a cut on the GloParT Xqq or Xbb score that keeps FRACTION of the DY jets.

  python3 run.py ../archive/analysis/configs/jetfree_ptdR_plots.yaml --tag ... --lumi 326030 -o out.coffea
  python3 plotting/ptdRPlots.py out.coffea -o outdir [--fraction 0.01]

Both channels are summed. Groups by sample-name prefix (GROUPS); the plots with the 'ZH two-prong' group are written
besides the ones without it (suffix _zh). The cut is the score bin edge whose DY pass fraction (jets, weighted, flow
bins included) is closest to FRACTION; the achieved fractions are printed and written to cuts.json.
"""
import argparse
import json
import os
import sys

import hist
import numpy as np
from coffea.util import load

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # analysis/: bvana
from bvana import plotting  # noqa: E402

REGIONS = ('ZmumuReco', 'ZeeReco')
GROUPS = {'DY': ('DYto2L',), 'ZZ': ('ZZto',), 'ZW': ('WZto',), 'background (ttbar)': ('TTto',),
          'ZH two-prong': ('ZH_Hto2B', 'ZH_Hto2C', 'ZH_Hto2Glu', 'ggZH_Hto2B', 'ggZH_Hto2C', 'ggZH_Hto2Glu')}
TAGGERS = {'Xqq': 'GloParT $V\\to qq$ score', 'Xbb': 'GloParT $V\\to bb$ score'}


def summed(out, name, prefixes):
    """Sum of hists[name] over both channels and the samples starting with any prefix; None if no sample."""
    tot = None
    for r in REGIONS:
        for s, h in out['hists'][name][r].items():
            if s.startswith(prefixes):
                tot = h.copy() if tot is None else tot + h
    return tot


def cutEdge(jets, fraction):
    """Score edge keeping the jets above it as close to `fraction` of the total as possible, and that fraction."""
    v = jets.values(flow=True)
    tot = v.sum()
    edges = jets.axes[0].edges
    # flow array index i + 1 is bin i; the cut at edges[k] keeps bins k..n-1 and the overflow
    frac = np.array([v[k + 1:].sum() / tot for k in range(len(edges))])
    k = int(np.argmin(np.abs(frac - fraction)))
    return edges[k], frac[k]


def e2c(out, name, prefixes, tagger=None, cut=None):
    h = summed(out, name if tagger is None else 'E2Cn1_' + tagger, prefixes)
    if h is None:
        return None
    if tagger is None:
        return h
    k = int(np.searchsorted(h.axes['score'].edges, cut))   # bins k.. and the overflow; flow index of bin k is k + 1
    v = h.values(flow=True)[1:-1, k + 1:].sum(axis=1)
    var = h.variances(flow=True)[1:-1, k + 1:].sum(axis=1)
    out = hist.Hist(h.axes['x'], storage=hist.storage.Weight())
    out.view(flow=False)['value'] = v
    out.view(flow=False)['variance'] = var
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('input')
    ap.add_argument('-o', '--output', required=True)
    ap.add_argument('--fraction', type=float, default=0.01)
    ap.add_argument('--lumi', type=float, default=326.03, help='label, fb^-1')
    a = ap.parse_args()
    out = load(a.input)
    os.makedirs(a.output, exist_ok=True)
    cuts = {}
    for tag in TAGGERS:
        jets = summed(out, 'jet' + tag, GROUPS['DY'])
        cuts[tag] = cutEdge(jets, a.fraction)
        print('%s: cut >= %.5f keeps %.4f of the DY jets (yield %.4g)' % (tag, cuts[tag][0], cuts[tag][1],
                                                                     jets.values(flow=True).sum()))
    with open(os.path.join(a.output, 'cuts.json'), 'w') as f:
        json.dump({k: {'cut': float(c), 'dyFraction': float(fr)} for k, (c, fr) in cuts.items()}, f, indent=1)
    for sel in (None, 'Xqq', 'Xbb'):
        curves = {}
        for g, prefixes in GROUPS.items():
            h = e2c(out, 'E2Cn1', prefixes, sel, cuts[sel][0] if sel else None)
            if h is not None:
                curves[g] = h
        yields = {g: h.values().sum() for g, h in curves.items()}
        print(sel or 'no tagger cut', {g: float('%.4g' % y) for g, y in yields.items()})
        for zh in (False, True):
            use = {g: h for g, h in curves.items() if zh or g != 'ZH two-prong'}
            order = sorted(use, key=lambda g: yields[g])         # smallest yield at the bottom of the stack
            if 'DY' in order:
                order.remove('DY')
                order.append('DY')                                # DY is the denominator: top of the stack
            fig = plotting.plot1d({g: use[g] for g in order}, stack=True, logx=True, logy=True,
                                  ratioSum=('DY', ['DY']), xlabel=r'$p_T^{jet}\,\Delta R$ [GeV]',
                                  ylabel='Weighted E2C entries / bin')
            ax = fig.axes[0]
            ax.set_xlim(50, 500)
            lo, hi = ax.get_ylim()
            ax.set_ylim(lo, hi * 5)                              # headroom for the legend
            ax.legend(ncol=2, loc='upper left', fontsize=14, frameon=False)
            note = '$p_T^{jet}$ > 600 GeV, %.0f fb$^{-1}$' % a.lumi
            if sel:
                note += '\n%s $\\geq$ %.4f (%.2f%% of DY jets)' % (TAGGERS[sel], cuts[sel][0], 100 * cuts[sel][1])
            ax.text(0.03, 0.03, note, transform=ax.transAxes, fontsize=14, va='bottom')
            base = os.path.join(a.output, 'e2c_ptdR_%s%s' % (sel or 'nocut', '_zh' if zh else ''))
            for ext in ('pdf', 'png'):
                fig.savefig('%s.%s' % (base, ext), bbox_inches='tight')
            plotting.plt.close(fig)
            print('wrote', base)


if __name__ == '__main__':
    np.seterr(divide='ignore', invalid='ignore')
    main()
