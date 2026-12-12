"""Records of one group of vpolgen ntuples, made on the condor worker of a template production (gen/submit_templates.py):
the jet records (vpolio.records) without the soft-drop, WTA and charged-only estimator sets, the estimator variants of
KEEP_VARIANTS (make_variants), both in float32, the tt truth (vpolio.ttRecords), the hard-process truth of the LHE chunks (lheTruth.read),
and (eventRecords) the AK4 jets, the wide-region, two-subjet and nearby-jet variants and the merged-top (three-subjet) records of the
AK8 rows (row-aligned with _jets).

Environment: LCG_109 view or coffea container (uproot, awkward, numpy; PYTHONPATH with analysis and this directory).
Usage: python3 slim_records.py <prefix> <offset> --lhe <chunk.lhe.gz ...> --ntuples <ntuple.root ...>
'event' (and 'lheIndex') are the indices within this group plus <offset>, so that groups merge into unique indices.
Outputs <prefix>_{jets,variants,tt,lhe,ak4,wide,top3,pairs}.npz and <prefix>_meta.json ('pairs': vpolio.pairRecords,
the two-point and declustering estimators, row-aligned with _jets).
"""
import argparse
import json

import numpy as np
import uproot

import lheTruth
import eventRecords
import make_variants
import vpolio

DROP = ('sd_', 'wta_', 'jet_sd_', 'jet_charged_', 'truth_charged_', 'truth_sd_')
# variant sets kept: nominal, pT weights, particle thresholds, charged only, (eta, phi) angles, charge-weight exponents
# and charge thresholds
KEEP_VARIANTS = ('E3d', 'pt3d', 'E3dpt1', 'E3dpt2', 'E3dch', 'Eetaphi', 'ptetaphi', 'Qk0', 'Qk0.3', 'Qk0.5', 'Qk1',
                 'Qk0.5pt1', 'Qk0.5pt2', 'Qk0.5pt4', 'Qk0pt1', 'Qk0pt2', 'Qk0pt4', 'halo', 'jet_beta', 'jet_mOverE')


def single(d):
    return {k: v.astype(np.float32) if v.dtype == np.float64 else v for k, v in d.items()}


def groupMeta(files):
    meta = {'files': len(files), 'weightSum': 0.0, 'nEvents': 0}
    sig = []
    for f in files:
        m = uproot.open(f)['Meta'].arrays(library='np')
        sig.append((float(m['sigmaGen_mb'][0]) * 1e9, int(m['nEvents'][0])))
        meta['weightSum'] += float(m['weightSum'][0])
        meta['psWeightNames'] = [str(x) for x in m['psWeightNames'][0]]
        if 'eventWeights' in m:     # vpolrecluster: 'weight' is the LHE event weight, weightSum their sum
            meta['eventWeights'] = True
    meta['nEvents'] = sum(n for _, n in sig)
    meta['sigma_pb'] = sum(x * n for x, n in sig) / meta['nEvents']
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('prefix')
    ap.add_argument('offset', type=int)
    ap.add_argument('--lhe', nargs='+', required=True)
    ap.add_argument('--ntuples', nargs='+', required=True)
    ap.add_argument('--kinds', help='comma-separated record kinds to write (default: all)')
    a = ap.parse_args()
    files = a.ntuples
    jets = {k: v for k, v in vpolio.records(files).items() if not k.startswith(DROP)}
    if a.kinds == 'pairs':     # nothing else is computed: the other kinds exist
        pairs = vpolio.pairRecords(files)
        if not (np.array_equal(jets['event'], pairs['event']) and np.array_equal(jets['jetIdx'], pairs['jetIdx'])):
            raise SystemExit('pair rows differ from the jet records')
        pairs['event'] = pairs['event'].astype(np.int64) + a.offset
        np.savez_compressed(a.prefix + '_pairs.npz', **pairs)
        with open(a.prefix + '_meta.json', 'w') as f:
            json.dump(groupMeta(files), f, indent=1)
        print(a.prefix, len(pairs['event']), 'jet rows (pairs only)')
        return
    rows, c = make_variants.jetConstituents(files)
    if not (np.array_equal(jets['event'], rows['event']) and np.array_equal(jets['jetIdx'], rows['jetIdx'])):
        raise SystemExit('variant rows differ from the jet records')
    var = make_variants.variants(rows, c)
    var = {k: v for k, v in var.items() if k.split('__')[0] in KEEP_VARIANTS}
    var['event'], var['jetIdx'] = rows['event'], rows['jetIdx']
    tt = vpolio.ttRecords(files)
    lhe = lheTruth.read(a.lhe)
    ak4 = eventRecords.ak4Records(files)
    wide = eventRecords.ak8Variants(files, rows, c, ak4)
    merged = eventRecords.mergedVariants(files, rows, c, tt)
    for d in (wide, merged):
        d['event'], d['jetIdx'] = rows['event'].copy(), rows['jetIdx']
    pairs = vpolio.pairRecords(files)
    if not (np.array_equal(jets['event'], pairs['event']) and np.array_equal(jets['jetIdx'], pairs['jetIdx'])):
        raise SystemExit('pair rows differ from the jet records')
    for d, key in ((jets, 'event'), (var, 'event'), (tt, 'event'), (lhe, 'lheIndex'), (ak4, 'event'), (wide, 'event'),
                   (merged, 'event'), (pairs, 'event')):
        d[key] = d[key].astype(np.int64) + a.offset
    meta = groupMeta(files)
    for name, d in (('jets', single(jets)), ('variants', single(var)), ('tt', tt), ('lhe', lhe), ('ak4', single(ak4)),
                    ('wide', single(wide)), ('top3', single(merged)), ('pairs', pairs)):
        if a.kinds is None or name in a.kinds.split(','):
            np.savez_compressed('%s_%s.npz' % (a.prefix, name), **d)
    with open(a.prefix + '_meta.json', 'w') as f:
        json.dump(meta, f, indent=1)
    print(a.prefix, meta['nEvents'], 'events,', len(jets['event']), 'jet rows')


if __name__ == '__main__':
    main()
