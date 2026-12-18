"""Runs ttRecoRecords.py (or --script wp4Records.py) over the NANO files of a Vpol_tt_semi production on LPC HTCondor
(one job per sample).

Environment: system python3 on an LPC interactive node; the jobs run in the coffea container (analysis/condor.py
IMAGE) and read the files over xrootd with the grid proxy. Usage:
    python3 submit_ttreco.py <tag> <sample> [...] [--out DIR] [--bveto] [--script wp4Records.py] [--merged] [--dry-run]
Inputs: /store/user/srothman/boostedV/<tag>/<sample>/nano_*.root (listed with xrdfs), or with --merged the nanoFiles
of the production's merged sample.json (simulation/production/work/<tag>/<sample>/merged/). Output: DIR/<tag>/<sample>.tar
with one npz per file (DIR default /uscms_data/d3/srothman/vpolgen/reco); unpack with tar -xf into DIR/<tag>/<sample>/.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ANALYSIS, '..'))
sys.path.insert(0, ANALYSIS)
from condor import IMAGE  # noqa: E402
from utilities.condor import condorSubmit, proxyPath  # noqa: E402

EOS = 'root://cmseos.fnal.gov/'
# the production work directories are not in git: the main checkout's
WORK = '/uscms_data/d3/srothman/boostedV/simulation/production/work'
JOB = '''#!/bin/bash
# args: sample opt script files...
set -e
tar -xzf code.tgz
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol
s=$1; opt=$2; script=$3; shift 3
mkdir -p out
i=0
for f in "$@"; do python3 analysis/studies/vpol/$script "$f" out/$(basename "$f" .root).npz $opt; i=$((i+1)); done
tar -cf "$s".tar -C out .
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tag')
    ap.add_argument('samples', nargs='+')
    ap.add_argument('--out', default='/uscms_data/d3/srothman/vpolgen/reco')
    ap.add_argument('--memory', type=int, default=6000, help='request_memory in MB')
    ap.add_argument('--bveto', action='store_true', help='candidate: leading AK8 jet without a b tag (outputs <tag>_bveto)')
    ap.add_argument('--script', default='ttRecoRecords.py', choices=['ttRecoRecords.py', 'wp4Records.py'])
    ap.add_argument('--merged', action='store_true', help='files from the merged sample.json (any output area)')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if a.script != 'ttRecoRecords.py' and a.out == ap.get_default('out'):
        raise SystemExit('--script %s needs its own --out (the default holds the round-4 records)' % a.script)
    outTag = a.tag + ('_bveto' if a.bveto else '')
    logs = os.path.join(a.out, outTag, 'condor')
    os.makedirs(logs, exist_ok=True)
    code = os.path.join(logs, 'code.tgz')
    subprocess.run(['tar', '-czf', code, '-C', os.path.join(ANALYSIS, '..'), '--exclude=__pycache__', 'analysis/bvana',
                    'analysis/studies/vpol/ttRecoRecords.py', 'analysis/studies/vpol/wp4Records.py', 'analysis/studies/vpol/recoRecords.py',
                    'analysis/studies/vpol/make_merged.py', 'analysis/studies/vpol/make_variants.py',
                    'analysis/studies/vpol/vpolio.py'], check=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    proxy = proxyPath(6)
    for s in a.samples:
        if a.merged:
            with open(os.path.join(WORK, a.tag, s, 'merged', 'sample.json')) as f:
                meta = json.load(f)
            if meta['missing']:
                raise SystemExit('%s: missing jobs %s' % (s, meta['missing']))
            files = meta['nanoFiles']
        else:
            d = '/store/user/srothman/boostedV/%s/%s' % (a.tag, s)
            ls = subprocess.run(['xrdfs', EOS, 'ls', d], check=True, capture_output=True, text=True).stdout.split()
            files = [EOS + x for x in ls if os.path.basename(x).startswith('nano_') and x.endswith('.root')]
        jdl = os.path.join(logs, 'submit_%s.jdl' % s)
        with open(jdl, 'w') as f:
            f.write('\n'.join([
                'universe = vanilla', 'executable = %s' % job, 'arguments = %s %s %s %s' % (s, '--bveto' if a.bveto else '-', a.script, ' '.join(files)),
                '+ApptainerImage = "%s"' % IMAGE, 'transfer_input_files = %s' % code,
                'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
                'transfer_output_files = %s.tar' % s,
                'transfer_output_remaps = "%s.tar = %s/%s.tar"' % (s, os.path.join(a.out, outTag), s),
                'x509userproxy = %s' % proxy, 'request_memory = %d' % a.memory, 'request_cpus = 1',
                'output = %s/%s.out' % (logs, s), 'error = %s/%s.err' % (logs, s), 'log = %s/condor.log' % logs,
                'queue', '']))
        print('%s: %d files, jdl %s' % (s, len(files), jdl))
        if not a.dry_run:
            print(condorSubmit(jdl))


if __name__ == '__main__':
    main()
