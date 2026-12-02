"""Runs make_records.py and make_variants.py for vpolgen samples as LPC HTCondor jobs (one job per sample).

Environment: system python3 on an LPC interactive node; the jobs run in the coffea container (analysis/condor.py
IMAGE). Usage: python3 submit_records.py <sample> [...] [--dir DIR] [--dry-run]
Each job receives the code (analysis/bvana, this directory) and DIR/ntuples/<sample>/*.root, writes
<sample>_{jets,truth,variants}.npz (+ _tt.npz for TTsemi*, + _merged.npz with --merged) and _meta.json, and
returns them to DIR/records/.
Logs: DIR/condor/records/.
"""
import argparse
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ANALYSIS, '..'))
from utilities.condor import condorSubmit  # noqa: E402

IMAGE = '/cvmfs/unpacked.cern.ch/registry.hub.docker.com/coffeateam/coffea-almalinux9:2026.11.0-py3.13'

JOB = '''#!/bin/bash
# args: sample [merged]
set -e
tar -xzf code.tgz
mkdir -p vpolgen/ntuples/"$1" vpolgen/records
mv *.root vpolgen/ntuples/"$1"/
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol
python3 analysis/studies/vpol/make_records.py "$1" --dir vpolgen
python3 analysis/studies/vpol/make_variants.py "$1" --dir vpolgen
if [ "$2" = merged ]; then python3 analysis/studies/vpol/make_merged.py "$1" --dir vpolgen; fi
tar -cf "$1"_records.tar -C vpolgen/records .
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('samples', nargs='+')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--memory', type=int, default=8000)
    ap.add_argument('--merged', action='store_true', help='also make_merged.py (fully merged top jets)')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    logs = os.path.join(a.dir, 'condor', 'records')
    os.makedirs(logs, exist_ok=True)
    code = os.path.join(logs, 'code.tgz')
    subprocess.run(['tar', '-czf', code, '-C', os.path.join(ANALYSIS, '..'), '--exclude=__pycache__',
                    'analysis/bvana', 'analysis/studies/vpol/make_records.py', 'analysis/studies/vpol/make_variants.py',
                    'analysis/studies/vpol/vpolio.py', 'analysis/studies/vpol/make_merged.py'], check=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    for s in a.samples:
        files = sorted(glob.glob(os.path.join(a.dir, 'ntuples', s, '*.root')))
        if not files:
            raise SystemExit('no ntuples for ' + s)
        jdl = os.path.join(logs, 'submit_%s.jdl' % s)
        with open(jdl, 'w') as f:
            f.write('\n'.join([
                'universe = vanilla', 'executable = %s' % job, 'arguments = %s%s' % (s, ' merged' if a.merged else ''),
                '+ApptainerImage = "%s"' % IMAGE,
                'transfer_input_files = %s, %s' % (code, ', '.join(files)),
                'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
                'transfer_output_files = %s_records.tar' % s,
                'transfer_output_remaps = "%s_records.tar = %s/%s_records.tar"' % (s, logs, s),
                'request_memory = %d' % a.memory, 'request_cpus = 1', 'request_disk = 10000000',
                'output = %s/%s.out' % (logs, s), 'error = %s/%s.err' % (logs, s), 'log = %s/condor.log' % logs,
                'queue', '']))
        print('%s: %d ntuple files, jdl %s' % (s, len(files), jdl))
        if not a.dry_run:
            print(condorSubmit(jdl))
    print('unpack with: tar -xf %s/<sample>_records.tar -C %s/records' % (logs, a.dir))


if __name__ == '__main__':
    main()
