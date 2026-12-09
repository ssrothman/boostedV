"""Runs make_lhe.py samples as LPC HTCondor jobs (one job per sample, the whole MG5 run on the worker).

Environment: system python3 on an LPC interactive node (the jobs source the LCG_109 view). Usage:
    python3 submit_lhe.py <sample>:<nevents>:<seed> [...] [--dir DIR] [--cores C] [--dry-run]
Each job returns <sample>_lhe.tar (the sample's Events/ directory and MG5 log) to DIR/condor/lhe/; unpack with
    tar -xf DIR/condor/lhe/<sample>_lhe.tar -C DIR
which gives the DIR/<sample>/Events/run_*/unweighted_events.lhe.gz layout that submit_vpolgen.py reads.
"""
import argparse
import glob
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
from utilities.condor import condorSubmit  # noqa: E402
from make_lhe import SAMPLES  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

JOB = '''#!/bin/bash
# args: sample nevents seed cores
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
mkdir -p work
if [[ "$1" == *_notrunc* ]]; then
  # a MadGraph copy without the weight truncation of the unweighting (test of its bias on decay angles)
  MG=$(dirname $(dirname $(readlink -f $(which mg5_aMC))))
  cp -r "$MG" mg && chmod -R u+w mg
  sed -i 's/trunc_error=1e-2/trunc_error=0/g' mg/madgraph/interface/madevent_interface.py
  sed -i 's/trunc_error=0\.005/trunc_error=0/; s/trunc_error=0\.01/trunc_error=0/' mg/madgraph/madevent/gen_ximprove.py
  sed -i 's/        trunc_max = 0\.10/        trunc_max = 0.0/' mg/madgraph/madevent/combine_grid.py
  sed -i 's/parameter (trunc_max=0\.01)/parameter (trunc_max=0d0)/' mg/madgraph/iolibs/template_files/madevent_run_config.inc
  grep -c 'trunc_error=0[,)]' mg/madgraph/interface/madevent_interface.py mg/madgraph/madevent/gen_ximprove.py
  export PATH=$PWD/mg/bin:$PATH
fi
python3 make_lhe.py "$1" --nevents "$2" --seed "$3" --cores "$4" --out "$PWD/work"
tar -cf "$1"_lhe.tar -C work "$1"/Events "$1".log
'''


def usedSeeds(d):
    """{seed: sample} of every MadGraph run in DIR (from the run banners)."""
    used = {}
    for banner in glob.glob(os.path.join(d, '*', 'Events', 'run_*', '*_banner.txt')):
        for line in open(banner):
            if line.strip().endswith('! rnd seed (0=assigned automatically=default))') or '= iseed' in line:
                used[int(line.split('=')[0])] = banner.split(os.sep)[-4]
                break
    return used


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('specs', nargs='+', help='sample:nevents:seed')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--cores', type=int, default=8)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    specs = [s.split(':') for s in a.specs]
    used = usedSeeds(a.dir)
    seeds = [int(s[2]) for s in specs]
    if len(set(seeds)) != len(seeds) or any(x in used for x in seeds):
        raise SystemExit('seed reused (same seed and process give identical events): %s; used: %s' % (
            seeds, {x: used[x] for x in seeds if x in used}))
    for name, n, seed in specs:
        if name not in SAMPLES:
            raise SystemExit('unknown sample ' + name)
        if os.path.exists(os.path.join(a.dir, name)):
            raise SystemExit('%s exists already in %s' % (name, a.dir))
    logs = os.path.join(a.dir, 'condor', 'lhe')
    os.makedirs(logs, exist_ok=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    jdl = os.path.join(logs, 'submit_%s.jdl' % '_'.join(s[0] for s in specs))
    with open(jdl, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job,
            'arguments = $(sample) $(nevents) $(seed) %d' % a.cores,
            'transfer_input_files = %s' % os.path.join(HERE, 'make_lhe.py'),
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
            'transfer_output_files = $(sample)_lhe.tar',
            'transfer_output_remaps = "$(sample)_lhe.tar = %s/$(sample)_lhe.tar"' % logs,
            'output = %s/$(sample).out' % logs, 'error = %s/$(sample).err' % logs, 'log = %s/condor.log' % logs,
            'request_memory = %d' % (2000 * a.cores), 'request_cpus = %d' % a.cores, 'request_disk = 20000000', '',
            'queue sample, nevents, seed from (', '\n'.join('%s, %s, %s' % tuple(s) for s in specs), ')']) + '\n')
    print('%d jobs, jdl %s' % (len(specs), jdl))
    if not a.dry_run:
        print(condorSubmit(jdl))


if __name__ == '__main__':
    main()
