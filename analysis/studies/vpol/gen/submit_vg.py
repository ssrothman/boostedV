"""Generates the vibegraph SMEFT sample (vg_cards.py) as LPC HTCondor jobs, one seed per job, and merges the records.

Environment: system python3 on an LPC interactive node (the jobs source the LCG_109 view for numpy). Usage:
    python3 submit_vg.py <cards dir> <tag> --jobs N --nevents M [--seed0 S] [--dry-run]
    python3 submit_vg.py <cards dir> <tag> --merge
Inputs: <cards dir>/grid/grid.bin.zst (vibegraph integrate), reweight_card.dat and the vibegraph binary (--binary).
The weights are evaluated hypothesis by hypothesis (--reweight-exact: cheaper than the joint polynomial for this
card, 0.23 against 0.36 CPU s per event). Each job writes <cards dir>/condor/<tag>/vg_<seed>.npz (lheTruth.py records with the 'rw_<id>'
weight ratios; the LHE file is not kept). --merge concatenates them in seed order into
/uscms_data/d3/srothman/vpolgen/records/<tag>_lhe.npz with a 'seed' column.
"""
import argparse
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
from utilities.condor import condorSubmit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RECORDS = '/uscms_data/d3/srothman/vpolgen/records'

JOB = '''#!/bin/bash
# args: seed nevents
set -e
chmod +x vibegraph
./vibegraph generate grid.bin.zst --nevents "$2" --seed "$1" -o ev.lhe --no-network --no-tui -y -j 1 \\
  --reweight-card reweight_card.dat --reweight-exact 2>&1 | grep -v 'INFO enumerate\\|diagrams for\\|INFO compile'
gzip ev.lhe
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
python3 lheTruth.py vg_"$1".npz ev.lhe.gz
'''


def merge(logs, out):
    files = sorted(glob.glob(os.path.join(logs, 'vg_*.npz')), key=lambda f: int(f.split('_')[-1][:-4]))
    parts = [dict(np.load(f)) for f in files]
    seeds = [int(f.split('_')[-1][:-4]) for f in files]
    cols = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    cols['seed'] = np.concatenate([np.full(len(p['weight']), s) for p, s in zip(parts, seeds)])
    np.savez_compressed(out, **cols)
    print('%d files, %d events -> %s' % (len(files), len(cols['seed']), out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cards')
    ap.add_argument('tag')
    ap.add_argument('--jobs', type=int)
    ap.add_argument('--nevents', type=int)
    ap.add_argument('--seed0', type=int, default=1001)
    ap.add_argument('--binary', default='/uscms_data/d3/srothman/vpolgen/tools/bin/vibegraph')
    ap.add_argument('--merge', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    logs = os.path.join(a.cards, 'condor', a.tag)
    if a.merge:
        return merge(logs, os.path.join(RECORDS, a.tag + '_lhe.npz'))
    seeds = range(a.seed0, a.seed0 + a.jobs)
    done = [s for s in seeds if os.path.exists(os.path.join(logs, 'vg_%d.npz' % s))]
    if done:
        raise SystemExit('seeds with a record already (the same seed gives the same events): %s' % done)
    os.makedirs(logs, exist_ok=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    inputs = [a.binary, os.path.join(a.cards, 'grid', 'grid.bin.zst'), os.path.join(a.cards, 'reweight_card.dat'),
              os.path.join(HERE, '..', 'lheTruth.py')]
    jdl = os.path.join(logs, 'submit_%d.jdl' % a.seed0)
    with open(jdl, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job, 'arguments = $(seed) %d' % a.nevents,
            'transfer_input_files = %s' % ','.join(os.path.abspath(x) for x in inputs),
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
            'transfer_output_files = vg_$(seed).npz',
            'transfer_output_remaps = "vg_$(seed).npz = %s/vg_$(seed).npz"' % logs,
            'output = %s/$(seed).out' % logs, 'error = %s/$(seed).err' % logs, 'log = %s/condor.log' % logs,
            'request_memory = 2000', 'request_cpus = 1', 'request_disk = 2000000', '',
            'queue seed from (', '\n'.join(str(s) for s in seeds), ')']) + '\n')
    print('%d jobs of %d events, jdl %s' % (a.jobs, a.nevents, jdl))
    if not a.dry_run:
        print(condorSubmit(jdl))


if __name__ == '__main__':
    main()
