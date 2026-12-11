"""Writes per-jet records (vpolio.records) and per-boson truth records (vpolio.truthRecords) of every vpolgen sample.

Environment: mambaforge dev (PYTHONPATH=analysis). Usage: python make_records.py [samples...] [--dir DIR]
Inputs DIR/ntuples/<sample>/*.root; outputs DIR/records/<sample>_jets.npz, <sample>_truth.npz, <sample>_meta.json
(cross section in pb, sum of weights, number of events, shower-weight names); for TTsemi* samples also
<sample>_tt.npz (vpolio.ttRecords). --tt-only writes only the latter.
"""
import argparse
import glob
import json
import os

import numpy as np
import uproot

import vpolio


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('samples', nargs='*')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--tt-only', action='store_true')
    a = ap.parse_args()
    samples = a.samples or sorted(os.listdir(os.path.join(a.dir, 'ntuples')))
    os.makedirs(os.path.join(a.dir, 'records'), exist_ok=True)
    for s in samples:
        files = sorted(glob.glob(os.path.join(a.dir, 'ntuples', s, '*.root')))
        if not files:
            print('no files for', s)
            continue
        if a.tt_only:
            np.savez_compressed(os.path.join(a.dir, 'records', s + '_tt.npz'), **vpolio.ttRecords(files))
            print(s, 'tt records')
            continue
        meta = {'files': len(files), 'sigma_pb': 0.0, 'weightSum': 0.0, 'nEvents': 0}
        sig = []
        for f in files:
            m = uproot.open(f)['Meta'].arrays(library='np')
            sig.append((float(m['sigmaGen_mb'][0]) * 1e9, int(m['nEvents'][0])))
            meta['weightSum'] += float(m['weightSum'][0])
            meta['psWeightNames'] = [str(x) for x in m['psWeightNames'][0]]
        meta['nEvents'] = sum(n for _, n in sig)
        meta['sigma_pb'] = sum(x * n for x, n in sig) / meta['nEvents']   # chunks of one LHE: same sigma up to stat
        out = os.path.join(a.dir, 'records', s)
        np.savez_compressed(out + '_jets.npz', **vpolio.records(files))
        np.savez_compressed(out + '_truth.npz', **vpolio.truthRecords(files))
        if s.startswith('TTsemi'):
            np.savez_compressed(out + '_tt.npz', **vpolio.ttRecords(files))
        with open(out + '_meta.json', 'w') as f:
            json.dump(meta, f, indent=1)
        print(s, meta['nEvents'], 'events, sigma %.4g pb' % meta['sigma_pb'])


if __name__ == '__main__':
    main()
