"""Runs wwState.py over the hard-process records of the given samples as one LPC HTCondor job.

Environment: system python3 on an LPC interactive node (job: coffea container). Usage:
    python3 submit_wwState.py <name> <sample> [...] [--dir DIR] [--dry-run]
Inputs: DIR/records/<sample>_lhe.npz. Output: DIR/records/wwState_<name>.npz. Logs: DIR/condor/wwstate/.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ANALYSIS, '..'))
sys.path.insert(0, ANALYSIS)
from condor import IMAGE  # noqa: E402
from utilities.condor import condorSubmit  # noqa: E402

JOB = '''#!/bin/bash
# args: out.npz records...
set -e
export PYTHONPATH=$PWD
python3 wwState.py "$@"
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('samples', nargs='+')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    logs = os.path.join(a.dir, 'condor', 'wwstate')
    os.makedirs(logs, exist_ok=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    records = [os.path.join(a.dir, 'records', '%s_lhe.npz' % s) for s in a.samples]
    missing = [r for r in records if not os.path.exists(r)]
    if missing:
        raise SystemExit('missing: ' + ' '.join(missing))
    out = 'wwState_%s.npz' % a.name
    code = [os.path.join(ANALYSIS, 'bvana'), os.path.join(HERE, 'wwState.py'), os.path.join(HERE, 'lheTruth.py')]
    jdl = os.path.join(logs, 'submit_%s.jdl' % a.name)
    with open(jdl, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job,
            'arguments = %s %s' % (out, ' '.join(os.path.basename(r) for r in records)),
            '+ApptainerImage = "%s"' % IMAGE,
            'transfer_input_files = %s' % ', '.join(code + records),
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT', 'transfer_output_files = %s' % out,
            'transfer_output_remaps = "%s = %s/records/%s"' % (out, a.dir, out),
            'request_memory = 6000', 'request_cpus = 1', 'request_disk = 4000000',
            'output = %s/%s.out' % (logs, a.name), 'error = %s/%s.err' % (logs, a.name),
            'log = %s/condor.log' % logs, 'queue', '']))
    print('%d samples, jdl %s' % (len(records), jdl))
    if not a.dry_run:
        print(condorSubmit(jdl))


if __name__ == '__main__':
    main()
