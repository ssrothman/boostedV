"""Known-answer run of an AN script before it goes to condor: runs make_X.py locally to the end as the condor job of
submit_an.py would (a scratch copy of what the job receives, in the repository layout; the coffea image; the job's
PYTHONPATH), so that no generated file of the AN is overwritten, and stamps the code state (quickstamp) so that
submit_an.py accepts the script.

Environment: system python3 on an LPC interactive node (apptainer). Usage (from the AN directory or its scripts/):
    python3 [scripts/]quick.py make_X.py [--limit SECONDS] [--no-container] [--args <script arguments>]
The script runs with VPOL_QUICK=1 (scripts and loaders may use it to read a subsample), VPOL_RECORDS and VPOL_RECO as
they are set (default: the NFS records), AN_FIGURES in the scratch directory and VPOL_RESULTS in its copy of the AN
directory, in the copy's scripts/; --no-container uses the calling interpreter instead of the image. A script run with --compute (the analysis
step of a script with two steps) is followed by its report step (the script without arguments) on the result just
written, through reportguard.py: a report step that loads a record module or opens a record file fails the run.
Outputs: the generated .tex (generated/), diag_*.npz and result_* files the script wrote, listed with their scratch paths, to be read against
the prediction of the method card; a stamp in quickstamp.STAMPS, with the arguments of the run, when the script exits 0
within the limit and no source changed during the run. A script that cannot finish within the limit is not ready for a
quick run: give it a subsample mode or reduced arguments, or submit with `submit_an.py --skip-quick "<reason>"`.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import time

import quickstamp

sys.path[:0] = [quickstamp.REPO, os.path.join(quickstamp.REPO, 'analysis')]
from condor import IMAGE  # noqa: E402

SCRATCH = '/uscms_data/d3/srothman/vpolgen/scratch_claude'
RECORDS = '/uscms_data/d3/srothman/vpolgen/records'
RECO = '/uscms_data/d3/srothman/vpolgen/reco'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--limit', type=int, default=900, help='wall-time limit in seconds')
    ap.add_argument('--no-container', action='store_true', help='run with this interpreter, not in the coffea image')
    ap.add_argument('--args', nargs=argparse.REMAINDER, default=[])
    a = ap.parse_args()
    repo, name = quickstamp.REPO, os.path.basename(a.script)
    code = quickstamp.codeHash(name)
    os.makedirs(SCRATCH, exist_ok=True)
    work = tempfile.mkdtemp(prefix='quick_%s_' % os.path.splitext(name)[0], dir=SCRATCH)
    for path in quickstamp.SHIPPED:
        for f in quickstamp.shippedFiles(path):
            os.makedirs(os.path.dirname(os.path.join(work, f)), exist_ok=True)
            shutil.copy2(os.path.join(repo, f), os.path.join(work, f))
    an = os.path.join(work, quickstamp.AN)
    scripts = os.path.join(work, quickstamp.SCRIPTS)
    env = dict(os.environ, VPOL_QUICK='1', AN_FIGURES=os.path.join(work, 'figures'),
               VPOL_RECORDS=os.environ.get('VPOL_RECORDS', RECORDS), VPOL_RECO=os.environ.get('VPOL_RECO', RECO),
               VPOL_RESULTS=an, VPOL_CODE_VERSION=quickstamp.codeVersion(),
               PYTHONPATH=os.pathsep.join(os.path.join(work, p) for p in quickstamp.PYTHONPATH))
    os.makedirs(env['AN_FIGURES'])
    cmd = [sys.executable] if a.no_container else ['apptainer', 'exec', '-B', '/uscms_data', '-B', '/cvmfs', IMAGE,
                                                   'python3']
    start = time.time()
    try:
        status = subprocess.run(cmd + [name] + a.args, cwd=scripts, env=env, timeout=a.limit).returncode
        if status == 0 and '--compute' in a.args:
            status = subprocess.run(cmd + ['reportguard.py', name], cwd=scripts, env=env, timeout=a.limit).returncode
    except subprocess.TimeoutExpired:
        raise SystemExit('quick run exceeded %d s: no stamp written (%s)' % (a.limit, work))
    seconds = time.time() - start
    patterns = [os.path.join(an, 'generated', '*.tex')] + [os.path.join(d, x) for d in (an, scripts)
                                                           for x in ('diag_*.npz', 'result_*.json', 'result_*.npz')]
    outputs = sorted(f for x in patterns for f in glob.glob(x) if os.path.getmtime(f) >= start - 1)
    print('exit %d after %.0f s; outputs:' % (status, seconds))
    for f in outputs:
        print('  ' + f)
    if status:
        raise SystemExit('quick run failed: no stamp written')
    if not outputs:
        raise SystemExit('quick run wrote no .tex, diag_*.npz or result_*: no stamp written')
    if quickstamp.codeHash(name) != code:
        raise SystemExit('a source of %s changed during the run: no stamp written, run again' % name)
    quickstamp.write(name, code, a.args, round(seconds), outputs)
    print('stamp: ' + quickstamp.stampPath(name))


if __name__ == '__main__':
    main()
