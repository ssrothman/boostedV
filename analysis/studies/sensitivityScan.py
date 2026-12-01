#!/usr/bin/env python3
"""Cut scans for the signal sensitivity of the jet E2C (SENSITIVITY_JOURNAL.md).

  python3 studies/sensitivityScan.py TABLES.coffea -o outdir [--obs e2cn1 e2cn2 both] [--lumi-pb PB --table-lumi-pb PB]

TABLES.coffea: run.py output of ../archive/analysis/configs/sensitivity.yaml with --lumi (the weights are expected yields). Both channels
are combined. For each signal definition (VV = the WZ + ZZ jets matched to the boson, truthStatus 0; ZH = the ZH jets
matched to the boson; everything else, including the other signal jets (groups VVother, ZHother), is background) and each cut,
relative to the baseline (Z pT > 200, jet pT > 200, |eta| < 2.0, medium muon ID), it writes to outdir/scan.md and
scan.json: efficiencies, the peak-window S/B, Z_tot and Z_shape (bvana/sensitivity.py; "mc": with the MC statistical
covariance added) and the DY shape distortion against the baseline, each jet-pT slice normalised on its own (chi2/ndf
at the luminosity, and the largest |ratio - 1| over bins with MC relative error < 5%). Thresholds of continuous variables are set at fixed baseline DY
efficiencies.
"""
import argparse
import itertools
import json
import os

import numpy as np

from bvana.samples import PROJECTED_LUMI_PB
from bvana.scan import SIGNALS, SLICINGS, TAGGER_PAIRS, Evaluator, derive, fmt, loadTables, lrScore, scans, taggerScans


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tables')
    ap.add_argument('-o', '--outdir', required=True)
    ap.add_argument('--obs', nargs='+', default=['e2cn1'],
                    help="e2cn1, e2cn2, both, e2cn1ptdR, e2cn2ptdR, bothptdR, e2cn1ptlldR, e2cn2ptlldR, bothptlldR, msd, "
                         "or '+'-joined (vectors)")
    ap.add_argument('--signals', nargs='+', default=list(SIGNALS), choices=list(SIGNALS))
    ap.add_argument('--lumi-pb', type=float, default=PROJECTED_LUMI_PB, help='target luminosity')
    ap.add_argument('--table-lumi-pb', type=float, default=PROJECTED_LUMI_PB, help='--lumi given to run.py for the tables')
    ap.add_argument('--taggers', nargs='+', default=list(TAGGER_PAIRS), help='tagger mode: SIGNAL:variable pairs')
    ap.add_argument('--scan', default='full', choices=['full', 'tagger'],
                    help='full: all cuts and binnings; tagger: the signal tagger (taggerScans) per binning')
    ap.add_argument('--rebin', nargs='+', type=int, default=[1], help='tagger mode: Delta R bin merging factors')
    ap.add_argument('--nslices', nargs='+', type=int, default=[5, 10], choices=sorted(SLICINGS),
                    help='tagger mode: jet-pT slicings')
    ap.add_argument('--eta-slices', nargs='+', type=float, default=[0.0, np.inf],
                    help='tagger mode: |eta| slice edges, crossed with the pT slices')
    ap.add_argument('--slice-var', default='pt', choices=['pt', 'zPt'],
                    help='tagger mode: the pT of the --nslices slices (jet or Z); tagger thresholds stay per jet pT')
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    edges = np.geomspace(1e-3, 1.6, 41)   # ../archive/analysis/configs/sensitivity.yaml dRTable
    centers = np.sqrt(edges[:-1] * edges[1:])
    t = loadTables(a.tables)
    if t['e2cn1'].shape[1] != len(edges) + 1:
        raise SystemExit('E2C rows do not match the dRTable binning')
    derive(t, centers)
    base = (t['zPt'] > 200) & (t['pt'] > 200) & (t['absEta'] < 2.0) & (t['allMediumId'] > 0)
    for s, (names, _) in SIGNALS.items():
        t['lr' + s] = lrScore(t, base, np.isin(t['group'], names), centers)
    results = {}
    lines = ['# Sensitivity scans', '', 'Luminosity %.0f pb^-1; tables %s.' % (a.lumi_pb, a.tables), '',
             'Columns: eff sig | eff DY | eff bkg | S/B peak window | Z_tot | Z_shape | Z_tot, Z_shape (+MC stat cov.) | '
             'DY chi2/ndf vs baseline | DY max |ratio - 1|', '']
    if a.scan == 'tagger':
        lines += ['Tagger tables add Z_shape (no MC term) from each random half of the MC and the first-order corrected',
                  'Z_corr = sqrt(2 Z_shape^2 - mean Z_half^2); a stable point has Z_half ~ Z_shape.', '']
        for pair in a.taggers:
            signal, var = pair.split(':')
            cuts = taggerScans(t, base, t['weight'], var)
            for obs in a.obs:
                for rebin, nS in itertools.product(a.rebin, a.nslices):
                    ev = Evaluator(t, base, obs, centers, a.lumi_pb / a.table_lumi_pb, rebin=rebin, slices=SLICINGS[nS],
                                   etaSlices=a.eta_slices, sliceVar=a.slice_var)
                    nE = len(a.eta_slices) - 1
                    key = '%s/%d' % (obs, nS) + ('/%d' % ((len(edges) - 1) // rebin) if rebin > 1 else '') \
                        + ('/eta%d' % nE if nE > 1 else '') + ('/zPt' if a.slice_var == 'zPt' else '')
                    lines += ['## Tagger, %s, %s, %s, %d %s slices x %d |eta| slices (%s), E2C rebin %d'
                              % (signal, var, obs, nS, 'jet pT' if a.slice_var == 'pt' else 'Z pT', nE,
                                 ' '.join('%g' % e for e in a.eta_slices), rebin), '',
                              '| cut | eff sig | eff DY | eff bkg | S/B peak | Z_tot | Z_shape | Z_tot MC | Z_shape MC | DY chi2/ndf | DY max dev | Z_half A, B | Z_corr |',
                              '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
                    for label, mask in cuts:
                        r = ev.evaluate(mask, signal)
                        za, zb = ev.halfSampleZ(mask, signal)
                        r.update(ZhalfA=za, ZhalfB=zb, Zcorr=float(np.sqrt(max(2 * r['Zshape'] ** 2 - (za ** 2 + zb ** 2) / 2, 0))))
                        results.setdefault(pair, {}).setdefault(key, {})[label] = r
                        extra = '%.1f, %.1f | %.1f' % (za, zb, r['Zcorr'])
                        lines.append('| %s | %s | %s |' % (label, fmt(r), extra))
                        print(pair, key, label, fmt(r), extra, flush=True)
                    lines.append('')
        with open(os.path.join(a.outdir, 'scan.md'), 'w') as f:
            f.write('\n'.join(lines) + '\n')
        with open(os.path.join(a.outdir, 'scan.json'), 'w') as f:
            json.dump(results, f, indent=1)
        return
    for signal in a.signals:
        cuts = scans(t, base, t['weight'], signal)
        for obs in a.obs:
            ev = Evaluator(t, base, obs, centers, a.lumi_pb / a.table_lumi_pb)
            lines += ['## %s, %s' % (signal, obs), '',
                      '| cut | eff sig | eff DY | eff bkg | S/B peak | Z_tot | Z_shape | Z_tot MC | Z_shape MC | DY chi2/ndf | DY max dev |',
                      '|---|---|---|---|---|---|---|---|---|---|---|']
            for label, mask in cuts:
                r = ev.evaluate(mask, signal)
                results.setdefault(signal, {}).setdefault(obs, {})[label] = r
                lines.append('| %s | %s |' % (label, fmt(r)))
                print(signal, obs, label, fmt(r), flush=True)
            lines.append('')
    # E2C binning at the baseline: Delta R bin merging, jet-pT slicing, low-Delta R cut
    binnings = [('40 dR bins, 5 pT slices', {}), ('20 dR bins', {'rebin': 2}), ('10 dR bins', {'rebin': 4}),
                ('5 dR bins', {'rebin': 8}), ('1 pT slice', {'slices': np.array([200.0, np.inf])}),
                ('10 pT slices', {'slices': np.array([200, 250, 300, 350, 400, 500, 600, 800, 1000, 1500, np.inf])}),
                ('dR > 0.01', {'dRMin': 0.01}), ('dR > 0.1', {'dRMin': 0.1})]
    for signal in a.signals:
        for obs in a.obs:
            lines += ['## Binning, %s, %s (baseline cuts)' % (signal, obs), '',
                      '| binning | eff sig | eff DY | eff bkg | S/B peak | Z_tot | Z_shape | Z_tot MC | Z_shape MC | DY chi2/ndf | DY max dev |',
                      '|---|---|---|---|---|---|---|---|---|---|---|']
            for label, kw in binnings:
                r = Evaluator(t, base, obs, centers, a.lumi_pb / a.table_lumi_pb, **kw).evaluate(base, signal)
                results.setdefault('binning', {}).setdefault(signal, {}).setdefault(obs, {})[label] = r
                lines.append('| %s | %s |' % (label, fmt(r)))
                print('binning', signal, obs, label, fmt(r), flush=True)
            lines.append('')
    with open(os.path.join(a.outdir, 'scan.md'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    with open(os.path.join(a.outdir, 'scan.json'), 'w') as f:
        json.dump(results, f, indent=1)


if __name__ == '__main__':
    main()
