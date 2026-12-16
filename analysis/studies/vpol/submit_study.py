"""Runs scripts of analysis/studies/vpol as LPC HTCondor jobs in the coffea container, one job per line of a jobs file,
for reads of the merged records or shower files on EOS that are too large for the login node.

Environment: system python3 on an LPC interactive node; the jobs run in the coffea container (analysis/condor.py
IMAGE), read records and shower files over xrootd with the grid proxy (VPOL_RECORDS is an empty directory in the job, so
records.py reads every record from EOS) and write nothing on EOS. Usage:
    python3 submit_study.py <name> <jobs.txt> [--dir DIR] [--memory MB] [--disk MB] [--input FILE ...] [--dry-run]
jobs.txt: one job per line, `<job name> <script.py> <arguments...>`; in the arguments `OUT/` names the job's output
directory and an argument starting with `IN/` a file of --input (sent with every job). Each job runs
`python3 <script.py> <arguments>` in analysis/studies/vpol (PYTHONPATH analysis and
analysis/studies/vpol) and returns its output directory, with its stdout and stderr, as DIR/<name>/<job>.tar
(DIR default /uscms_data/d3/srothman/vpolgen/scratch_claude/studies); condor logs in DIR/<name>/logs/. The code is
the snapshot of analysis/bvana and analysis/studies/vpol/*.py at submission. Slow or faulty nodes
(utilities.condor.BAD_NODES) are excluded.
"""
import argparse
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ANALYSIS, '..'))
sys.path.insert(0, ANALYSIS)
from condor import IMAGE  # noqa: E402
from utilities.condor import condorSubmit, proxyPath, requirements  # noqa: E402

JOB = '''#!/bin/bash
# args: job-name script arguments...
set -e
job=$1; shift
echo "job $job on $(hostname) at $(date)"
tar -xzf code.tgz
mkdir -p norecords out
top=$PWD
export PYTHONPATH=$top/analysis:$top/analysis/studies/vpol VPOL_RECORDS=$top/norecords PYTHONUNBUFFERED=1
status=0
args=("${@//OUT\\//$top/out/}")
(cd analysis/studies/vpol && python3 "${args[@]/#IN\\//$top/}") > out/stdout.txt 2> out/stderr.txt || status=$?
echo "exit $status at $(date)" >> out/stdout.txt
tar -cf "$job".tar -C out .
exit $status
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('jobs')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen/scratch_claude/studies')
    ap.add_argument('--memory', type=int, default=4000, help='request_memory in MB')
    ap.add_argument('--disk', type=int, default=2000, help='request_disk in MB')
    ap.add_argument('--input', nargs='+', default=[], help='files sent with every job; IN/<file name> in the '
                    'arguments names them')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    with open(a.jobs) as f:
        jobs = [line.split() for line in f if line.strip() and not line.startswith('#')]
    names = [j[0] for j in jobs]
    if len(set(names)) != len(names):
        raise SystemExit('repeated job names')
    work = os.path.join(a.dir, a.name)
    logs = os.path.join(work, 'logs')
    if os.path.exists(work):
        raise SystemExit('%s exists; pick another name' % work)
    os.makedirs(logs)
    code = os.path.join(logs, 'code.tgz')
    files = ['analysis/bvana'] + [os.path.relpath(p, os.path.join(ANALYSIS, '..'))
                                  for p in sorted(glob.glob(os.path.join(HERE, '*.py')))]
    subprocess.run(['tar', '-czf', code, '-C', os.path.join(ANALYSIS, '..'), '--exclude=__pycache__',
                    '--exclude=_ext'] + files, check=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    os.chmod(job, 0o755)
    proxy = proxyPath(12)
    lines = ['universe = vanilla', 'executable = %s' % job, '+ApptainerImage = "%s"' % IMAGE,
             'transfer_input_files = %s' % ', '.join([code] + [os.path.abspath(f) for f in a.input]),
             'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
             'x509userproxy = %s' % proxy, 'request_memory = %d' % a.memory, 'request_disk = %d' % (a.disk * 1024),
             'request_cpus = 1', 'log = %s/condor.log' % logs,
             requirements()]
    for j in jobs:
        lines += ['arguments = "%s"' % ' '.join(j[:1] + j[1:]), 'transfer_output_files = %s.tar' % j[0],
                  'transfer_output_remaps = "%s.tar = %s/%s.tar"' % (j[0], work, j[0]),
                  'output = %s/%s.out' % (logs, j[0]), 'error = %s/%s.err' % (logs, j[0]), 'queue']
    jdl = os.path.join(logs, 'submit.jdl')
    with open(jdl, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print('%d jobs, jdl %s' % (len(jobs), jdl))
    if not a.dry_run:
        print(condorSubmit(jdl))


if __name__ == '__main__':
    main()
