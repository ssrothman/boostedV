"""Known-answer run of an AN script before it goes to condor: runs make_X.py locally to the end, in a scratch copy of
this directory so that no generated file of the AN is overwritten, and stamps the code state (quickstamp) so that
submit_an.py accepts the script.

Environment: mambaforge dev, on an interactive node. Usage:
    python3 quick.py make_X.py [--limit SECONDS] [--args <script arguments>]
The script runs with VPOL_QUICK=1 (scripts and loaders may use it to read a subsample), VPOL_RECORDS as it is set, and
AN_FIGURES in the scratch directory. Outputs: the .tex and diag_*.npz files the script wrote, listed with their scratch
paths, to be read against the prediction of the method card; a stamp in quickstamp.STAMPS when the script exits 0
within the limit. A script that cannot finish within the limit is not ready for a quick run: give it a subsample mode,
or submit with `submit_an.py --skip-quick "<reason>"`.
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

SCRATCH = '/uscms_data/d3/srothman/vpolgen/scratch_claude'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--limit', type=int, default=900, help='wall-time limit in seconds')
    ap.add_argument('--args', nargs=argparse.REMAINDER, default=[])
    a = ap.parse_args()
    here, repo = quickstamp.HERE, quickstamp.REPO
    os.makedirs(SCRATCH, exist_ok=True)
    work = tempfile.mkdtemp(prefix='quick_%s_' % os.path.splitext(os.path.basename(a.script))[0], dir=SCRATCH)
    for f in glob.glob(os.path.join(here, '*.py')) + glob.glob(os.path.join(here, '*.tex')):
        shutil.copy(f, work)
    env = dict(os.environ, VPOL_QUICK='1', AN_FIGURES=os.path.join(work, 'figures'),
               PYTHONPATH=os.pathsep.join([os.path.join(repo, 'analysis'), os.path.join(repo, 'analysis/studies/vpol'),
                                           os.path.join(repo, 'simon-cmsplot/src'), work]))
    os.makedirs(env['AN_FIGURES'])
    start = time.time()
    try:
        status = subprocess.run([sys.executable, os.path.basename(a.script)] + a.args, cwd=work, env=env,
                                timeout=a.limit).returncode
    except subprocess.TimeoutExpired:
        raise SystemExit('quick run exceeded %d s: no stamp written (%s)' % (a.limit, work))
    seconds = time.time() - start
    outputs = sorted(f for f in glob.glob(os.path.join(work, '*.tex')) + glob.glob(os.path.join(work, 'diag_*.npz'))
                     if os.path.getmtime(f) >= start)
    print('exit %d after %.0f s; outputs:' % (status, seconds))
    for f in outputs:
        print('  ' + f)
    if status:
        raise SystemExit('quick run failed: no stamp written')
    if not outputs:
        raise SystemExit('quick run wrote no .tex or diag_*.npz: no stamp written')
    quickstamp.write(a.script, a.args, round(seconds), outputs)
    print('stamp: ' + quickstamp.stampPath(a.script))


if __name__ == '__main__':
    main()
