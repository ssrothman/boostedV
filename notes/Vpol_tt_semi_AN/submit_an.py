"""Runs an AN script (make_*.py) as an LPC HTCondor job in the coffea container, for scripts too long for the login node.

Environment: system python3 on an LPC interactive node. Usage:
    python3 submit_an.py <make_script.py> --samples S1 [S2 ...] [--args ...] [--memory MB]
The record files <sample>_*.npz and _meta.json of the listed samples (symlinks resolved) are staged to EOSDIR with xrdcp
(skipped when EOS has a file of the same size); the job receives the code (analysis/bvana, analysis/studies/vpol,
notes/Vpol_tt_semi_AN, cmsplot), copies the records from EOS with the grid proxy, runs the script with
VPOL_RECORDS and AN_FIGURES pointing into the job directory, and returns the generated *.tex and the figures in
condor/an/<script>_<cluster>/out.tar; unpack with tar -xf into this directory (figures go to anPaths.FIGURES).
"""
import argparse
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, 'analysis'))
from condor import IMAGE  # noqa: E402
from utilities.condor import condorSubmit, proxyPath  # noqa: E402

RECORDS = '/uscms_data/d3/srothman/vpolgen/records'
EOS = 'root://cmseos.fnal.gov/'
EOSDIR = '/store/user/srothman/vpolrecords'
JOB = '''#!/bin/bash
# args: file-list script extra-args...   (file-list: records to copy from EOS)
set -e
tar -xzf code.tgz
mkdir -p records figures out
list=$1; shift
while read f; do xrdcp -s %s%s/$f records/$f; done < "$list"
export VPOL_RECORDS=$PWD/records AN_FIGURES=$PWD/figures
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol:$PWD/.claude/skills/cms-plotting:$PWD/notes/Vpol_tt_semi_AN
cd notes/Vpol_tt_semi_AN
python3 "$@"
cd ../..
cp notes/Vpol_tt_semi_AN/*.tex out/ 2>/dev/null || true
cp -r figures out/
tar -cf out.tar -C out .
''' % (EOS, EOSDIR)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--samples', nargs='+', required=True)
    ap.add_argument('--args', nargs=argparse.REMAINDER, default=[])
    ap.add_argument('--memory', type=int, default=16000)
    a = ap.parse_args()
    name = os.path.splitext(os.path.basename(a.script))[0]
    logs = os.path.join('/uscms_data/d3/srothman/vpolgen/condor/an', name)
    os.makedirs(logs, exist_ok=True)
    code = os.path.join(logs, 'code.tgz')
    subprocess.run(['tar', '-czf', code, '-C', REPO, '--exclude=__pycache__', '--exclude=*.pdf', '--exclude=.latex-build',
                    'analysis/bvana', 'analysis/condor.py', 'analysis/studies/vpol', '.claude/skills/cms-plotting/cmsplot',
                    'notes/Vpol_tt_semi_AN'], check=True)
    files = []
    for smp in a.samples:
        files += glob.glob(os.path.join(RECORDS, smp + '_*.npz')) + glob.glob(os.path.join(RECORDS, smp + '_meta.json'))
    subprocess.run(['xrdfs', EOS, 'mkdir', '-p', EOSDIR], check=True)
    have = {}
    ls = subprocess.run(['xrdfs', EOS, 'ls', '-l', EOSDIR], capture_output=True, text=True).stdout.split('\n')
    for line in ls:
        parts = line.split()
        if len(parts) >= 7:              # perms owner group size date time path
            have[os.path.basename(parts[-1])] = int(parts[3])
    for f in files:                       # stage records (symlinks resolved) unless EOS has the same size
        if have.get(os.path.basename(f)) != os.path.getsize(os.path.realpath(f)):
            subprocess.run(['xrdcp', '-f', '-s', os.path.realpath(f), EOS + EOSDIR + '/' + os.path.basename(f)], check=True)
    listFile = os.path.join(logs, 'records.txt')
    with open(listFile, 'w') as f:
        f.write('\n'.join(sorted(set(os.path.basename(x) for x in files))) + '\n')
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    jdl = os.path.join(logs, 'submit.jdl')
    with open(jdl, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job,
            'arguments = records.txt %s %s' % (os.path.basename(a.script), ' '.join(a.args)),
            '+ApptainerImage = "%s"' % IMAGE, 'transfer_input_files = %s, %s' % (code, listFile),
            'x509userproxy = %s' % proxyPath(6),
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT', 'transfer_output_files = out.tar',
            'transfer_output_remaps = "out.tar = %s/out.tar"' % logs,
            'request_memory = %d' % a.memory, 'request_cpus = 1', 'request_disk = 20000000',
            'output = %s/job.out' % logs, 'error = %s/job.err' % logs, 'log = %s/condor.log' % logs, 'queue', '']))
    print(condorSubmit(jdl))
    print('outputs: %s/out.tar' % logs)


if __name__ == '__main__':
    main()
