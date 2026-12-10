"""Runs wwState.py over the hard-process records of the given samples as LPC HTCondor jobs, one per sample.

Environment: system python3 on an LPC interactive node (job: coffea container). Usage:
    python3 submit_wwState.py <name> <sample> [...] [--dir DIR] [--dry-run]
Inputs: DIR/records/<sample>_lhe.npz (--records: another directory) and the gluon-fusion counts
DIR/records/wwState_ggcounts.npz (python3 wwState.py <that file> --counts DIR/records/TTsemi_incl?_lhe.npz). Outputs: DIR/condor/wwstate/<name>/<sample>.npz (sums), to be merged with
    python3 wwState.py DIR/records/wwState_<name>.npz --merge DIR/condor/wwstate/<name>/*.npz
Logs: DIR/condor/wwstate/<name>/.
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
export PYTHONPATH=$PWD OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 wwState.py "$@" --sums --table wwState_ggcounts.npz
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('samples', nargs='+')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--records', default=None)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    logs = os.path.join(a.dir, 'condor', 'wwstate', a.name)
    os.makedirs(logs, exist_ok=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    rdir = a.records or os.path.join(a.dir, 'records')
    table = os.path.join(a.dir, 'records', 'wwState_ggcounts.npz')
    records = [os.path.join(rdir, '%s_lhe.npz' % s) for s in a.samples] + [table]
    missing = [r for r in records if not os.path.exists(r)]
    if missing:
        raise SystemExit('missing: ' + ' '.join(missing))
    code = [os.path.join(ANALYSIS, 'bvana'), os.path.join(HERE, 'wwState.py'), os.path.join(HERE, 'lheTruth.py')]
    jdl = os.path.join(logs, 'submit.jdl')
    with open(jdl, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job, 'arguments = $(sample).npz $(sample)_lhe.npz',
            '+ApptainerImage = "%s"' % IMAGE,
            'transfer_input_files = %s, %s/$(sample)_lhe.npz, %s' % (', '.join(code), rdir, table),
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
            'transfer_output_files = $(sample).npz',
            'transfer_output_remaps = "$(sample).npz = %s/$(sample).npz"' % logs,
            'request_memory = 4000', 'request_cpus = 1', 'request_disk = 2000000',
            'output = %s/$(sample).out' % logs, 'error = %s/$(sample).err' % logs,
            'log = %s/condor.log' % logs, 'queue sample in (%s)' % ' '.join(a.samples), '']))
    print('%d samples, jdl %s' % (len(a.samples), jdl))
    if not a.dry_run:
        print(condorSubmit(jdl))


if __name__ == '__main__':
    main()
