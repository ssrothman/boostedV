"""The read of a production LHE sample (pilot_lhe.md, "4M production: results") as LPC HTCondor jobs: each job copies
the sample's records from EOS to the worker, runs the read there and returns only small outputs.

Environment: system python3 on an LPC interactive node (the jobs source the LCG_109 view). Usage:
    python3 submit_read.py <logs dir> sample <tag> <counts dir> [--rule] [--ptmin GEV] [--chunks A-B]
    python3 submit_read.py <logs dir> compare <tag> <counts dir> <nominal tag> <nominal counts dir> --hyp ID
    python3 submit_read.py <logs dir> criterion <tag> <counts dir> [--chunks A-B]
    python3 submit_read.py <logs dir> readback <tag> <counts dir> <chunk>...
    common options: [--eos root://...] [--memory MB] [--disk GB] [--proxy-hours H] [--dry-run]
<counts dir> is the sample's <cards>/condor/<tag> of submit_vg.py; its <tag>_<C>_lhe.json and <tag>_<C>.log are packed
at submission (with the analysis code) into <logs dir>/<name>_inputs.tgz, and the records <tag>_<C>_lhe.npz are
copied from <eos>/<tag>/ in the job (all chunks with counts, or --chunks). Outputs, into <logs dir>:
- sample: <tag>_summary.json (lhePilotReport.py summary), <tag>_singleW.npz and <tag>_singleW.txt (singleW.py sums
  per chunk and its report, groups '<tag>' and its two halves of chunks), <tag>_legendre.json (legendreCheck.py
  report on the sample alone, 50 bootstraps); with --rule also <tag>_rule.json (cpoddNull.py --rule) and
  <tag>_cross.npz (cpoddNull.py --cross-vectors at 180 GeV);
- compare: <tag>_vs_<nominal tag>.json (lhePilotReport.py compare);
- criterion: <tag>_flow_criterion.json and .txt (colourFlowCheck.py production: the flow-correction weight's
  reliability tests on the sample, its records joined to the side records <tag>F_<C>_ids.npz of submit_flow.py);
- readback: <tag>_readback.jsonl (lhePilotReport.py readback of each chunk's LHE file);
and <name>.log (time and peak memory of each step), .out, .err. Nothing is written to EOS.
"""
import argparse
import glob
import os
import re
import sys
import tarfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
from utilities.condor import condorSubmit, proxyPath  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EOS = 'root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-lhe'
EXCLUDE = 'requirements = (Machine =!= "cmswn2269.fnal.gov")'

JOB = r'''#!/bin/bash
# args: name mode eos tag chunks... [-- nominal tag, its chunks] ; the steps follow the mode
set -e
name=$1; mode=$2; eos=$3; shift 3
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
tar xzf ${name}_inputs.tgz
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol:$PYTHONPATH
V=$PWD/analysis/studies/vpol
log=$PWD/$name.log
step() { local s=$1; shift; /usr/bin/time -a -o $log -f "$s %U s user %e s wall %M kB" "$@"; }
fetch() {  # tag dir chunks...: records of the chunks into dir
  local t=$1 d=$2; shift 2
  for c in "$@"; do
    xrdcp -s $eos/$t/${t}_${c}_lhe.npz $d/ || xrdcp -s -f $eos/$t/${t}_${c}_lhe.npz $d/
  done
  echo "fetched $# records of $t: $(du -sh $d | cut -f1)" >> $log
}
recs() { ls $1/$2_*_lhe.npz | sort -t_ -k2 -n; }
cpu() { grep -m1 "model name" /proc/cpuinfo | cut -d: -f2 >> $log; }
cpu
case $mode in
sample)
  tag=$1; rule=$2; ptmin=$3; shift 3
  pm=; [ $ptmin = none ] || pm="--ptmin $ptmin"
  fetch $tag rec "$@"
  step summary python3 $V/lhePilotReport.py summary rec $tag $pm > ${tag}_summary.json
  step singleW python3 $V/singleW.py ${tag}_singleW.npz $(recs rec $tag)
  half=$(( ($# + 1) / 2 ))
  step singleW_report python3 $V/singleW.py --report ${tag}_singleW.npz --group "$tag=^${tag}_" \
    --group "${tag}_a=^${tag}_($(printf '%s|' "${@:1:$half}" | sed 's/|$//'))_" \
    --group "${tag}_b=^${tag}_($(printf '%s|' "${@:$((half + 1))}" | sed 's/|$//'))_" > ${tag}_singleW.txt
  step legendre_events python3 $V/legendreCheck.py events le.npz $(recs rec $tag)
  step legendre_report python3 $V/legendreCheck.py report ${tag}_legendre.json $tag=le.npz --boot 50
  rm -f le.npz
  if [ $rule = rule ]; then
    step events python3 $V/cpoddNull.py --events ev.npz $(recs rec $tag)
    rm -rf rec
    step rule python3 $V/cpoddNull.py --rule ev.npz ${tag}_rule.json --scale 1 > ${tag}_rule.txt
    step cross_vectors python3 $V/cpoddNull.py --cross-vectors ev.npz ${tag}_cross.npz
    rm -f ev.npz
  fi ;;
compare)
  tag=$1; hyp=$2; ntag=$3; shift 3
  chunks=(); while [ "$1" != -- ]; do chunks+=($1); shift; done; shift
  mkdir -p nom; mv counts_$ntag/* nom/
  fetch $tag rec "${chunks[@]}"
  fetch $ntag nom "$@"
  step compare python3 $V/lhePilotReport.py compare rec $tag nom $ntag --hyp $hyp > ${tag}_vs_${ntag}.json ;;
criterion)
  tag=$1; shift
  fetch $tag rec "$@"
  for c in "$@"; do xrdcp -s $eos/$tag/${tag}F_${c}_ids.npz rec/; done
  step criterion python3 $V/colourFlowCheck.py production ${tag}_flow_criterion.json $tag rec rec \
    > ${tag}_flow_criterion.txt ;;
readback)
  tag=$1; shift
  for c in "$@"; do
    xrdcp -s $eos/$tag/${tag}_${c}.lhe.gz .
    step readback_$c python3 $V/lhePilotReport.py readback ${tag}_${c}.lhe.gz rec/${tag}_${c}_lhe.json \
      | sed "s/^{/{\"chunk\": $c, /" >> ${tag}_readback.jsonl
    rm -f ${tag}_${c}.lhe.gz
  done ;;
esac
rm -rf rec nom analysis
'''


def chunksOf(counts, tag):
    rx = re.compile(r'%s_(\d+)_lhe\.json$' % re.escape(tag))
    return sorted(int(rx.search(f).group(1)) for f in glob.glob(os.path.join(counts, '%s_*_lhe.json' % tag))
                  if rx.search(f))


def pack(path, samples):
    """The analysis code and, per (tag, counts dir, directory name in the job, chunks), the counts and logs of those
    chunks."""
    with tarfile.open(path, 'w:gz') as t:
        for sub in ('bvana', os.path.join('studies', 'vpol')):
            t.add(os.path.join(ANALYSIS, sub), arcname=os.path.join('analysis', sub),
                  filter=lambda i: None if '__pycache__' in i.name or i.name.endswith(('.o', '.so', '.root')) or
                  (i.isfile() and i.size > 5e6) else i)
        for tag, counts, into, chunks in samples:
            for c in chunks:
                for f in ('%s_%d_lhe.json' % (tag, c), '%s_%d.log' % (tag, c)):
                    t.add(os.path.join(counts, f), arcname=os.path.join(into, f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('logs')
    ap.add_argument('mode', choices=('sample', 'compare', 'criterion', 'readback'))
    ap.add_argument('args', nargs='+')
    ap.add_argument('--rule', action='store_true')
    ap.add_argument('--ptmin')
    ap.add_argument('--chunks')
    ap.add_argument('--hyp')
    ap.add_argument('--eos', default=EOS)
    ap.add_argument('--memory', type=int, default=4000)
    ap.add_argument('--disk', type=float, default=10)
    ap.add_argument('--proxy-hours', type=int, default=24)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    logs = os.path.abspath(a.logs)
    os.makedirs(logs, exist_ok=True)
    tag, counts = a.args[0], os.path.abspath(a.args[1])
    chunks = chunksOf(counts, tag)
    if a.chunks:
        lo, hi = (int(x) for x in a.chunks.split('-'))
        chunks = [c for c in chunks if lo <= c <= hi]
    if a.mode == 'sample':
        name = '%s_sample' % tag
        samples = [(tag, counts, 'rec', chunks)]
        args = [tag, 'rule' if a.rule else 'norule', a.ptmin or 'none'] + chunks
        outs = ['%s_%s' % (tag, x) for x in ('summary.json', 'singleW.npz', 'singleW.txt', 'legendre.json')]
        outs += ['%s_%s' % (tag, x) for x in ('rule.json', 'rule.txt', 'cross.npz')] if a.rule else []
    elif a.mode == 'compare':
        if not a.hyp:
            raise SystemExit('compare needs --hyp')
        ntag, ncounts = a.args[2], os.path.abspath(a.args[3])
        name = '%s_vs_%s' % (tag, ntag)
        samples = [(tag, counts, 'rec', chunks), (ntag, ncounts, 'counts_' + ntag, chunksOf(ncounts, ntag))]
        args = [tag, a.hyp, ntag] + chunks + ['--'] + chunksOf(ncounts, ntag)
        outs = [name + '.json']
    elif a.mode == 'criterion':
        name = '%s_criterion' % tag
        samples = [(tag, counts, 'rec', chunks)]
        args = [tag] + chunks
        outs = ['%s_flow_criterion.%s' % (tag, x) for x in ('json', 'txt')]
    else:
        name = '%s_readback' % tag
        want = [int(c) for c in a.args[2:]]
        missing = sorted(set(want) - set(chunks))
        if missing:
            raise SystemExit('no counts for chunks %s' % missing)
        samples = [(tag, counts, 'rec', want)]
        args = [tag] + want
        outs = [name + '.jsonl']
    packed = os.path.join(logs, '%s_inputs.tgz' % name)
    if os.path.exists(packed):
        raise SystemExit('%s exists: one submission per name and logs directory' % packed)
    pack(packed, samples)
    job = os.path.join(logs, 'read.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    outs.append(name + '.log')
    path = os.path.join(logs, name + '.jdl')
    with open(path, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job,
            'arguments = %s %s %s %s' % (name, a.mode, a.eos, ' '.join(str(x) for x in args)),
            'transfer_input_files = %s' % packed,
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
            'transfer_output_files = %s' % ','.join(outs),
            'transfer_output_remaps = "%s"' % '; '.join('%s = %s/%s' % (o, logs, o) for o in outs),
            'output = %s/%s.out' % (logs, name), 'error = %s/%s.err' % (logs, name),
            'log = %s/condor.log' % logs, 'x509userproxy = %s' % proxyPath(a.proxy_hours),
            'request_memory = %d' % a.memory, 'request_cpus = 1', 'request_disk = %d' % (a.disk * 1e6), EXCLUDE,
            '', 'queue']) + '\n')
    print('%s: %d chunks of %s, jdl %s' % (name, len(chunks), tag, path))
    if not a.dry_run:
        print(condorSubmit(path))


if __name__ == '__main__':
    main()
