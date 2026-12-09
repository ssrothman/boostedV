#!/usr/bin/env python3
"""AK8-jet E2C vs jet pT x Delta R: stacked processes with a (DY + X) / DY ratio pad, for jets with pT > 600 GeV,
without a tagger cut and with a cut on the GloParT Xqq or Xbb score that keeps FRACTION of the DY jets.

  python3 run.py ../archive/analysis/configs/jetfree_ptdR_plots.yaml --tag ... --lumi 300000 -o out.coffea
  python3 plotting/ptdRPlots.py out.coffea -o outdir [--fraction 0.01]

Both channels are summed. Processes, stack order and colours: the cmsplot registry grouping GROUPING; the plots with
the ZH samples are written besides the ones without them (suffix _zh). The cut is the score bin edge whose DY pass fraction (jets, weighted, flow
bins included) is closest to FRACTION; the achieved fractions are printed and written to cuts.json.
"""
import argparse
import json
import os

import hist
import numpy as np
from coffea.util import load

import cmsplot
from bvana import plotting
from bvana.samples import PROJECTED_LUMI_PB

REGIONS = ('ZmumuReco', 'ZeeReco')
GROUPING = 'default'
REGISTRY = cmsplot.Registry(plotting.REGISTRY)
DY = tuple(REGISTRY.processes['DY']['samples'])
ZH = tuple(REGISTRY.processes['ZH']['samples'])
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


def perSample(out, name, tagger=None, cut=None):
    """{sample: hists[name] summed over both channels}; with a tagger, E2Cn1_<tagger> with the score cut applied."""
    res = {}
    for r in REGIONS:
        for s, h in out['hists'][name if tagger is None else 'E2Cn1_' + tagger][r].items():
            res[s] = h.copy() if s not in res else res[s] + h
    return res if tagger is None else {s: passing(h, cut) for s, h in res.items()}


def passing(h, cut):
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
    ap.add_argument('--lumi', type=float, default=PROJECTED_LUMI_PB / 1000, help='label, fb^-1')
    a = ap.parse_args()
    out = load(a.input)
    os.makedirs(a.output, exist_ok=True)
    cuts = {}
    for tag in TAGGERS:
        jets = summed(out, 'jet' + tag, DY)
        cuts[tag] = cutEdge(jets, a.fraction)
        print('%s: cut >= %.5f keeps %.4f of the DY jets (yield %.4g)' % (tag, cuts[tag][0], cuts[tag][1],
                                                                     jets.values(flow=True).sum()))
    with open(os.path.join(a.output, 'cuts.json'), 'w') as f:
        json.dump({k: {'cut': float(c), 'dyFraction': float(fr)} for k, (c, fr) in cuts.items()}, f, indent=1)
    for sel in (None, 'Xqq', 'Xbb'):
        samples = perSample(out, 'E2Cn1', sel, cuts[sel][0] if sel else None)
        print(sel or 'no tagger cut', {p.label: float('%.4g' % p.hist.values().sum())
                                       for p in REGISTRY.group(samples, GROUPING)})
        for zh in (False, True):
            procs = REGISTRY.group({s: h for s, h in samples.items() if zh or not s.startswith(ZH)}, GROUPING)
            dy = REGISTRY.processes['DY']['label']
            fig = plotting.plot1d({p.label: p.hist for p in procs}, stack=True, logx=True, logy=True,
                                  colors=[p.color for p in procs], ratioSum=(dy, [dy]),
                                  xlabel=r'$p_T^{jet}\,\Delta R$ [GeV]', ylabel='Weighted E2C entries / bin')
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
