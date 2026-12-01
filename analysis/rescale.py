#!/usr/bin/env python3
"""Applies xsec * lumi / genEventSumw to an unnormalised run.py output (as run.py --lumi would), without rerunning.

  python3 rescale.py out.coffea --tag 20261116_zxb2b --lumi 1 -o out_xsec.coffea
Histograms have Weight storage, so values scale by s and variances by s^2; cutflow sumw, sumw and the tables' `weight`
column scale by s. The output records `lumi`; an output that already has one (run.py --lumi, or a previous rescale) is refused.
"""
import argparse

from coffea.processor import column_accumulator
from coffea.util import load, save

from bvana import samples


def rescale(out, scales, lumi):
    if out.get('lumi') is not None:
        raise ValueError('output is already normalised to %g pb^-1' % out['lumi'])
    for byRegion in out['hists'].values():
        for bySample in byRegion.values():
            for name, h in bySample.items():
                v = h.view(flow=True)
                v['value'] *= scales[name]
                v['variance'] *= scales[name] ** 2
    for bySample in out['cutflow'].values():
        for name, flow in bySample.items():
            for c in flow.values():
                c['sumw'] *= scales[name]
    for name in out['sumw']:
        out['sumw'][name] *= scales[name]
    for byRegion in out.get('tables', {}).values():
        for bySample in byRegion.values():
            for name, cols in bySample.items():
                cols['weight'] = column_accumulator(cols['weight'].value * scales[name])
    out['lumi'] = lumi
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('input')
    ap.add_argument('--tag', required=True)
    ap.add_argument('--lumi', type=float, required=True, help='pb^-1')
    ap.add_argument('-o', '--output', required=True)
    a = ap.parse_args()
    out = load(a.input)
    scales = {n: s.lumiScale(a.lumi) for n, s in samples.load(a.tag, list(out['sumw'])).items()}
    try:
        save(rescale(out, scales, a.lumi), a.output)
    except ValueError as e:
        raise SystemExit(str(e))


if __name__ == '__main__':
    main()
