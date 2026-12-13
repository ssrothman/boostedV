"""The flow-correction weight's production steps 1-3 (pilot_lhe.md, flow-correction weight card) on the chunks of a
production LHE sample as LPC HTCondor jobs, and step 4 locally.

Environment: system python3 on an LPC interactive node (the jobs source the LCG_109 view). Usage:
    python3 submit_flow.py <logs dir> <tag> <counts dir> <param card> <point boosted|E1|E3> [--nominal]
                           [--chunks A-B] [--per-job K] [--eos root://...] [--standalones DIR] [--memory MB]
                           [--proxy-hours H] [--dry-run]
    python3 submit_flow.py <logs dir> --neff <tag> <first> <last>      step 4 (colourFlow.py neff), local
Per chunk C of <tag> (its LHE file on <eos>/<tag>/ and its side record <counts dir>/<tag>_<C>_ids.npz) a job runs:
1. colourFlow.py m2 with flow_<point>_{full,g,a,z} (E1, E3: --set ctGRe=1, ctWRe=1);
2. colourFlow.py weight: the LHE file with flow_ew;
3. with --nominal colourFlow.py hyp with the five group standalones proj_<group>, then colourFlow.py side ... --hyp;
   without, side alone.
The new files go next to the existing ones under the new tag <tag>F: <eos>/<tag>/<tag>F_<C>.lhe.gz and its final side
record <tag>F_<C>_ids.npz (xrdcp refuses an existing file); the chunk's N_eff sums <tag>F_<C>_sums.json return into
<logs dir>, with <tag>F_<C0>.log (time, peak memory of each step) per job. --neff then writes
<logs dir>/<tag>F_flow_neff.json from the sums of chunks first..last, refusing a missing one. The code and the
standalones are packed at submission (<logs dir>/flow_inputs.tgz).
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import tarfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
from utilities.condor import condorSubmit, proxyPath  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EOS = 'root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-lhe'
EXCLUDE = 'requirements = (Machine =!= "cmswn2269.fnal.gov")'
GROUPS = ('ctWG', 'fourq', 'cbW', 'cHtb', 'cHQ3')
SET = {'boosted': '', 'E1': '--set ctGRe=1', 'E3': '--set ctWRe=1'}

JOB = r'''#!/bin/bash
# args: eos tag point nominal(0|1) chunks...
set -e
eos=$1; tag=$2; point=$3; nominal=$4; shift 4
case $point in E1) set="--set ctGRe=1";; E3) set="--set ctWRe=1";; *) set="";; esac
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
tar xzf flow_inputs.tgz
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol:$PYTHONPATH
CF="python3 -B $PWD/analysis/studies/vpol/colourFlow.py"
new=${tag}F
log=$PWD/${new}_$1.log
step() { local s=$1; shift; /usr/bin/time -a -o $log -f "$s %U s user %e s wall %M kB" "$@"; }
grep -m1 "model name" /proc/cpuinfo | cut -d: -f2 >> $log
for c in "$@"; do
  n=${new}_$c
  for f in $n.lhe.gz ${n}_ids.npz; do
    if xrdfs ${eos%%//store*} stat /store${eos#*//store}/$tag/$f > /dev/null 2>&1; then
      echo "$f exists on EOS" >> $log; exit 1
    fi
  done
  xrdcp -s $eos/$tag/${tag}_$c.lhe.gz in.lhe.gz
  for k in full g a z; do
    step m2${k}_$c $CF m2 in.lhe.gz $PWD/sa/flow_${point}_$k $PWD/param_card.dat m2$k.npz $set
  done
  mkdir -p w
  step weight_$c $CF weight in.lhe.gz ${tag}_${c}_ids.npz w/$n.lhe.gz --full m2full.npz --g m2g.npz --a m2a.npz \
    --z m2z.npz >> $log
  hyp=()
  if [ $nominal = 1 ]; then
    for g in ctWG fourq cbW cHtb cHQ3; do
      step hyp_${g}_$c $CF hyp w/$n.lhe.gz $PWD/sa/proj_$g $PWD/param_card.dat hyp_$g.npz; hyp+=(hyp_$g.npz)
    done
    step side_$c $CF side w/$n.lhe.gz w/${n}_ids.npz ${n}_ids.npz ${n}_sums.json --hyp "${hyp[@]}" >> $log
  else
    step side_$c $CF side w/$n.lhe.gz w/${n}_ids.npz ${n}_ids.npz ${n}_sums.json >> $log
  fi
  xrdcp -s --posc w/$n.lhe.gz $eos/$tag/$n.lhe.gz
  xrdcp -s --posc ${n}_ids.npz $eos/$tag/${n}_ids.npz
  echo "$n: $(stat -c %s w/$n.lhe.gz) bytes copied" >> $log
  rm -rf w in.lhe.gz m2*.npz hyp_*.npz ${n}_ids.npz ${tag}_${c}_ids.npz
done
tar czf ${new}_sums_$1.tgz ${new}_*_sums.json
rm -rf analysis sa
'''


def pack(path, standalones, point, nominal):
    with tarfile.open(path, 'w:gz') as t:
        for sub in ('bvana', os.path.join('studies', 'vpol')):
            t.add(os.path.join(ANALYSIS, sub), arcname=os.path.join('analysis', sub),
                  filter=lambda i: None if '__pycache__' in i.name or i.name.endswith(('.root',)) or
                  (i.isfile() and i.size > 5e6) else i)
        names = ['flow_%s_%s' % (point, k) for k in ('full', 'g', 'a', 'z')]
        names += ['proj_%s' % g for g in GROUPS] if nominal else []
        for n in names:
            t.add(os.path.join(standalones, n), arcname=os.path.join('sa', n),
                  filter=lambda i: None if i.name.endswith('.o') else i)


def neff(logs, tag, first, last):
    import tempfile
    new = tag + 'F'
    with tempfile.TemporaryDirectory() as tmp:
        for f in glob.glob(os.path.join(logs, '%s_sums_*.tgz' % new)):
            with tarfile.open(f) as t:
                t.extractall(tmp)
        have = {int(re.search(r'_(\d+)_sums\.json$', f).group(1)): f
                for f in glob.glob(os.path.join(tmp, '%s_*_sums.json' % new))}
        missing = sorted(set(range(first, last + 1)) - set(have))
        if missing:
            raise SystemExit('chunks without N_eff sums: %s' % missing)
        out = os.path.join(logs, '%s_flow_neff.json' % new)
        subprocess.run([sys.executable, os.path.join(HERE, '..', 'colourFlow.py'), 'neff', out] +
                       [have[c] for c in range(first, last + 1)], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('logs')
    ap.add_argument('args', nargs='+')
    ap.add_argument('--neff', action='store_true')
    ap.add_argument('--nominal', action='store_true')
    ap.add_argument('--chunks')
    ap.add_argument('--per-job', type=int, default=10)
    ap.add_argument('--eos', default=EOS)
    ap.add_argument('--standalones', default='/uscms_data/d3/srothman/vpolgen/standalone')
    ap.add_argument('--memory', type=int, default=2000)
    ap.add_argument('--proxy-hours', type=int, default=24)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    logs = os.path.abspath(a.logs)
    if a.neff:
        return neff(logs, a.args[0], int(a.args[1]), int(a.args[2]))
    tag, counts, card, point = a.args[0], os.path.abspath(a.args[1]), os.path.abspath(a.args[2]), a.args[3]
    if point not in SET:
        raise SystemExit('point is one of %s' % sorted(SET))
    rx = re.compile(r'%s_(\d+)_ids\.npz$' % re.escape(tag))
    chunks = sorted(int(rx.search(f).group(1)) for f in glob.glob(os.path.join(counts, '%s_*_ids.npz' % tag))
                    if rx.search(f))
    if a.chunks:
        lo, hi = (int(x) for x in a.chunks.split('-'))
        chunks = [c for c in chunks if lo <= c <= hi]
    os.makedirs(logs, exist_ok=True)
    jobs = [chunks[i:i + a.per_job] for i in range(0, len(chunks), a.per_job)]
    done = [js[0] for js in jobs if os.path.exists(os.path.join(logs, '%sF_%d.log' % (tag, js[0])))]
    if done:
        raise SystemExit('jobs with a log already (first chunks %s); the jobs also refuse outputs on EOS' % done)
    packed = os.path.join(logs, 'flow_inputs.tgz')
    if not os.path.exists(packed):
        pack(packed, a.standalones, point, a.nominal)
    job = os.path.join(logs, 'flow.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    path = os.path.join(logs, 'flow_%d.jdl' % chunks[0])
    lines = ['universe = vanilla', 'executable = %s' % job,
             'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
             'log = %s/condor.log' % logs, 'x509userproxy = %s' % proxyPath(a.proxy_hours),
             'request_memory = %d' % a.memory, 'request_cpus = 1', 'request_disk = 4000000', EXCLUDE, '']
    for js in jobs:
        c0 = js[0]
        outs = ['%sF_sums_%d.tgz' % (tag, c0), '%sF_%d.log' % (tag, c0)]
        lines += ['arguments = %s %s %s %d %s' % (a.eos, tag, point, int(a.nominal), ' '.join(map(str, js))),
                  'transfer_input_files = %s' % ','.join([packed, card] + [os.path.join(counts, '%s_%d_ids.npz' % (
                      tag, c)) for c in js]),
                  'transfer_output_files = %s' % ','.join(outs),
                  'transfer_output_remaps = "%s"' % '; '.join('%s = %s/%s' % (o, logs, o) for o in outs),
                  'output = %s/flow_%d.out' % (logs, c0), 'error = %s/flow_%d.err' % (logs, c0), 'queue', '']
    with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print('%d jobs over %d chunks of %s (point %s%s), jdl %s' % (len(jobs), len(chunks), tag, point,
                                                                  ', nominal' if a.nominal else '', path))
    if not a.dry_run:
        print(condorSubmit(path))


if __name__ == '__main__':
    main()
