"""Runs lheTruth.py over the LHE chunks of vpolgen samples as LPC HTCondor jobs (one job per sample).

Environment: system python3 on an LPC interactive node; the jobs run in the coffea container (analysis/condor.py IMAGE).
Usage: python3 submit_lheTruth.py <sample> [...] [--dir DIR] [--dry-run]
Inputs: DIR/<sample>/chunks/chunk_<k>.lhe.gz, in k order (the order vpolgen showers them). Output:
DIR/records/<sample>_lhe.npz. Logs: DIR/condor/lhetruth/.
"""
import argparse
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ANALYSIS, '..'))
sys.path.insert(0, ANALYSIS)
from condor import IMAGE  # noqa: E402
from utilities.condor import condorSubmit  # noqa: E402

JOB = '''#!/bin/bash
# args: out.npz chunks...
set -e
out=$1; shift
python3 lheTruth.py "$out" "$@"
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('samples', nargs='+')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    logs = os.path.join(a.dir, 'condor', 'lhetruth')
    os.makedirs(logs, exist_ok=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    for s in a.samples:
        chunks = sorted(glob.glob(os.path.join(a.dir, s, 'chunks', 'chunk_*.lhe.gz')),
                        key=lambda c: int(c.split('_')[-1].split('.')[0]))
        if not chunks:
            raise SystemExit('no chunks for ' + s)
        out = '%s_lhe.npz' % s
        jdl = os.path.join(logs, 'submit_%s.jdl' % s)
        with open(jdl, 'w') as f:
            f.write('\n'.join([
                'universe = vanilla', 'executable = %s' % job,
                'arguments = %s %s' % (out, ' '.join(os.path.basename(c) for c in chunks)),
                '+ApptainerImage = "%s"' % IMAGE,
                'transfer_input_files = %s, %s' % (os.path.join(HERE, 'lheTruth.py'), ', '.join(chunks)),
                'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT', 'transfer_output_files = %s' % out,
                'transfer_output_remaps = "%s = %s/records/%s"' % (out, a.dir, out),
                'request_memory = 4000', 'request_cpus = 1', 'request_disk = 4000000',
                'output = %s/%s.out' % (logs, s), 'error = %s/%s.err' % (logs, s), 'log = %s/condor.log' % logs,
                'queue', '']))
        print('%s: %d chunks, jdl %s' % (s, len(chunks), jdl))
        if not a.dry_run:
            print(condorSubmit(jdl))


if __name__ == '__main__':
    main()
