"""Generates the vibegraph SMEFT samples (vg_cards.py) as LPC HTCondor jobs, one seed per job, and merges the records;
integrates their grids.

Environment: system python3 on an LPC interactive node (the jobs source the LCG_109 view for numpy). Usage:
    python3 submit_vg.py <cards dir> <tag> --integrate [--cpus 4] [--target 0.002] [--memory MB] [--dry-run]
    python3 submit_vg.py <cards dir> <tag> --jobs N --nevents M [--seed0 S] [--dry-run]                      (WP6)
    python3 submit_vg.py <cards dir> <tag> --production --jobs N --nevents M [--chunk0 C] [--seed0 S] [--ptmin GEV]
                         [--outdir DIR|root://...] [--memory MB] [--dry-run]
    python3 submit_vg.py <cards dir> <tag> --merge [--production]
--integrate: vibegraph integrate of the cards on one node (--cpus threads) to the relative target; writes
<cards dir>/grid/grid.bin.zst and <cards dir>/integrate.log (logs in <cards dir>/condor/integrate).
Generation inputs: <cards dir>/grid/grid.bin.zst, reweight_card.dat, systematics.txt if present (the --systematics
argument), and the vibegraph binary (--binary). The weights are evaluated hypothesis by hypothesis (--reweight-exact:
cheaper than the joint polynomial for this card, 0.23 against 0.36 CPU s per event). Without --production each job
writes <cards dir>/condor/<tag>/vg_<seed>.npz (lheTruth.py records with the 'rw_<id>' weight ratios; the LHE file is
not kept) and --merge concatenates them in seed order into /uscms_data/d3/srothman/vpolgen/records/<tag>_lhe.npz with a
'seed' column. With --production job k writes LHE chunk C = chunk0 + k from seed seed0 + C: the vibegraph file passed
through lheChain.py (filter pT(W_had) > ptmin, W-first check, event ids), as <tag>_<C>.lhe.gz into --outdir (default
<cards dir>/condor/<tag>; root:// URLs are written with xrdcp and need a grid proxy), and into <cards dir>/condor/<tag>
its lheChain counts <tag>_<C>_lhe.json and ids <tag>_<C>_ids.npz, its lheTruth record <tag>_<C>_lhe.npz and its
generation log <tag>_<C>.log (CPU model, time and peak memory of each step); --merge --production concatenates the
records in chunk order into RECORDS/<tag>_lhe.npz (with 'chunk') and sums the counts into RECORDS/<tag>_lhe.json.
"""
import argparse
import glob
import json
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
from utilities.condor import condorSubmit, proxyPath  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RECORDS = '/uscms_data/d3/srothman/vpolgen/records'
EXCLUDE = 'requirements = (Machine =!= "cmswn2269.fnal.gov")'

JOB = '''#!/bin/bash
# args: seed nevents
set -e
chmod +x vibegraph
./vibegraph generate grid.bin.zst --nevents "$2" --seed "$1" -o ev.lhe --no-network --no-tui -y -j 1 \\
  --reweight-card reweight_card.dat --reweight-exact 2>&1 | grep -v 'INFO enumerate\\|diagrams for\\|INFO compile'
gzip ev.lhe
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
python3 lheTruth.py vg_"$1".npz ev.lhe.gz
'''

PRODUCTION_JOB = '''#!/bin/bash
# args: chunk seed nevents tag ptmin outdir
set -e
chunk=$1; seed=$2; n=$3; tag=$4; ptmin=$5; out=$6
log=${tag}_${chunk}.log
grep -m1 'model name' /proc/cpuinfo > $log
chmod +x vibegraph
sys=(); [ -f systematics.txt ] && sys=(--systematics "$(cat systematics.txt)")
/usr/bin/time -o time.txt -f 'generate %U s user %S s sys %e s wall %M kB' ./vibegraph generate grid.bin.zst \\
  --nevents "$n" --seed "$seed" -o ev.lhe --no-network --no-tui -y -j 1 --reweight-card reweight_card.dat \\
  --reweight-exact "${sys[@]}" > gen.log 2>&1 || { tail -30 gen.log; exit 1; }
grep -v 'INFO enumerate\\|diagrams for\\|INFO compile' gen.log | tail -15 >> $log
cat time.txt >> $log
echo "lhe bytes $(stat -c %s ev.lhe)" >> $log
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
cut=(); [ "$ptmin" != none ] && cut=(--ptmin "$ptmin")
/usr/bin/time -o time.txt -f 'lheChain %U s user %e s wall %M kB' python3 lheChain.py ev.lhe ${tag}_${chunk}.lhe.gz \\
  --chunk "$chunk" "${cut[@]}" >> $log
cat time.txt >> $log
rm ev.lhe
echo "lhe.gz bytes $(stat -c %s ${tag}_${chunk}.lhe.gz)" >> $log
/usr/bin/time -o time.txt -f 'lheTruth %U s user %e s wall %M kB' python3 lheTruth.py ${tag}_${chunk}_lhe.npz \\
  ${tag}_${chunk}.lhe.gz
cat time.txt >> $log
if [[ "$out" == root://* ]]; then
  xrdcp -f -s -p ${tag}_${chunk}.lhe.gz "$out/${tag}_${chunk}.lhe.gz"
  rm ${tag}_${chunk}.lhe.gz
fi
'''

INTEGRATE_JOB = '''#!/bin/bash
# args: cards directory name, threads, relative target
set -e
chmod +x vibegraph
cd "$1"
grep -m1 'model name' /proc/cpuinfo > ../integrate.log
/usr/bin/time -o ../time.txt -f 'integrate %U s user %S s sys %e s wall %M kB' ../vibegraph integrate proc_card.dat \\
  --run-card run_card.dat --param-card param_card.dat --ufo-dir models --out grid --target-rel "$3" --no-network \\
  --no-tui -y -j "$2" >> ../integrate.log 2>&1 || true
cat ../time.txt >> ../integrate.log
mv grid/grid.bin.zst ..
'''


def merge(logs, out):
    files = sorted(glob.glob(os.path.join(logs, 'vg_*.npz')), key=lambda f: int(f.split('_')[-1][:-4]))
    parts = [dict(np.load(f)) for f in files]
    seeds = [int(f.split('_')[-1][:-4]) for f in files]
    cols = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    cols['seed'] = np.concatenate([np.full(len(p['weight']), s) for p, s in zip(parts, seeds)])
    np.savez_compressed(out, **cols)
    print('%d files, %d events -> %s' % (len(files), len(cols['seed']), out))


def mergeProduction(logs, tag, out):
    """Records of the chunks in chunk order with a 'chunk' column, and the summed lheChain counts."""
    counts = sorted((json.load(open(f)) for f in glob.glob(os.path.join(logs, '%s_*_lhe.json' % tag))),
                    key=lambda c: c['chunk'])
    parts = [dict(np.load(os.path.join(logs, '%s_%d_lhe.npz' % (tag, c['chunk'])))) for c in counts]
    cols = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    cols['chunk'] = np.concatenate([np.full(len(p['weight']), c['chunk']) for p, c in zip(parts, counts)])
    np.savez_compressed(out + '_lhe.npz', **cols)
    tot = {k: sum(c[k] for c in counts) for k in ('records_in', 'groups_in', 'records_out', 'events_out', 'sum_w',
                                                   'sum_w2')}
    tot.update(chunks=[c['chunk'] for c in counts], xwgtup_values=sorted({c['xwgtup'] for c in counts}),
               sigma_pb=tot['sum_w'] / tot['records_in'], neff=tot['sum_w'] ** 2 / tot['sum_w2'])
    json.dump(tot, open(out + '_lhe.json', 'w'), indent=1)
    print('%d chunks, %d records -> %s_lhe.npz; %s' % (len(counts), len(cols['chunk']), out, json.dumps(tot)))


def jdl(path, lines, queue):
    with open(path, 'w') as f:
        f.write('\n'.join(lines + [EXCLUDE, ''] + queue) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cards')
    ap.add_argument('tag')
    ap.add_argument('--jobs', type=int)
    ap.add_argument('--nevents', type=int)
    ap.add_argument('--seed0', type=int, default=1001)
    ap.add_argument('--chunk0', type=int, default=0)
    ap.add_argument('--ptmin', type=float)
    ap.add_argument('--outdir')
    ap.add_argument('--memory', type=int, default=2000)
    ap.add_argument('--cpus', type=int, default=4)
    ap.add_argument('--target', type=float, default=0.002)
    ap.add_argument('--binary', default='/uscms_data/d3/srothman/vpolgen/tools/bin/vibegraph')
    ap.add_argument('--integrate', action='store_true')
    ap.add_argument('--production', action='store_true')
    ap.add_argument('--merge', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    cards = os.path.abspath(a.cards)
    logs = os.path.join(cards, 'condor', 'integrate' if a.integrate else a.tag)
    if a.merge:
        if a.production:
            return mergeProduction(logs, a.tag, os.path.join(RECORDS, a.tag))
        return merge(logs, os.path.join(RECORDS, a.tag + '_lhe.npz'))
    os.makedirs(logs, exist_ok=True)
    common = ['universe = vanilla', 'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
              'log = %s/condor.log' % logs, 'request_memory = %d' % a.memory]
    if a.integrate:
        if os.path.exists(os.path.join(cards, 'grid', 'grid.bin.zst')):
            raise SystemExit('%s/grid/grid.bin.zst exists' % cards)
        os.makedirs(os.path.join(cards, 'grid'), exist_ok=True)
        job = os.path.join(logs, 'integrate.sh')
        open(job, 'w').write(INTEGRATE_JOB)
        name = os.path.basename(cards)
        inputs = [a.binary] + [os.path.join(cards, f) for f in ('models', 'proc_card.dat', 'run_card.dat',
                                                                 'param_card.dat')]
        # the cards are staged into a directory of their own name in the sandbox
        stage = os.path.join(logs, name)
        if os.path.exists(stage):
            shutil.rmtree(stage)
        os.makedirs(stage)
        for f in inputs[1:]:
            (shutil.copytree if os.path.isdir(f) else shutil.copy)(f, os.path.join(stage, os.path.basename(f)))
        path = os.path.join(logs, 'integrate.jdl')
        jdl(path, common + [
            'executable = %s' % job, 'arguments = %s %d %g' % (name, a.cpus, a.target),
            'transfer_input_files = %s,%s' % (a.binary, stage),
            'transfer_output_files = grid.bin.zst,integrate.log',
            'transfer_output_remaps = "grid.bin.zst = %s/grid/grid.bin.zst; integrate.log = %s/integrate.log"' % (
                cards, cards),
            'output = %s/integrate.out' % logs, 'error = %s/integrate.err' % logs,
            'request_cpus = %d' % a.cpus, 'request_disk = 2000000'], ['queue'])
        print('integration of %s on %d cores to %g, jdl %s' % (cards, a.cpus, a.target, path))
    elif a.production:
        chunks = range(a.chunk0, a.chunk0 + a.jobs)
        done = [c for c in chunks if os.path.exists(os.path.join(logs, '%s_%d_lhe.json' % (a.tag, c)))]
        if done:
            raise SystemExit('chunks with a record already (the same seed gives the same events): %s' % done)
        outdir = a.outdir or logs
        job = os.path.join(logs, 'job.sh')
        open(job, 'w').write(PRODUCTION_JOB)
        inputs = [a.binary, os.path.join(cards, 'grid', 'grid.bin.zst'), os.path.join(cards, 'reweight_card.dat'),
                  os.path.join(HERE, '..', 'lheChain.py'), os.path.join(HERE, '..', 'lheTruth.py')]
        if os.path.exists(os.path.join(cards, 'systematics.txt')):
            inputs.append(os.path.join(cards, 'systematics.txt'))
        outputs = ['$(tag)_$(chunk)%s' % s for s in ('_lhe.json', '_ids.npz', '_lhe.npz', '.log')]
        if not outdir.startswith('root://'):
            outputs.append('$(tag)_$(chunk).lhe.gz')
        remaps = ['%s = %s/%s' % (o, outdir if o.endswith('.lhe.gz') else logs, o) for o in outputs]
        extra = ['x509userproxy = %s' % proxyPath(12)] if outdir.startswith('root://') else []
        path = os.path.join(logs, 'submit_%d.jdl' % a.chunk0)
        jdl(path, common + extra + [
            'executable = %s' % job,
            'arguments = $(chunk) $(seed) %d %s %s %s' % (a.nevents, a.tag, 'none' if a.ptmin is None else a.ptmin,
                                                          outdir),
            'transfer_input_files = %s' % ','.join(os.path.abspath(x) for x in inputs),
            'transfer_output_files = %s' % ','.join(outputs).replace('$(tag)', a.tag),
            'transfer_output_remaps = "%s"' % '; '.join(remaps).replace('$(tag)', a.tag),
            'output = %s/$(chunk).out' % logs, 'error = %s/$(chunk).err' % logs,
            'request_cpus = 1', 'request_disk = 3000000'],
            ['queue chunk, seed from (', '\n'.join('%d, %d' % (c, a.seed0 + c) for c in chunks), ')'])
        print('%d jobs of %d events (chunks %d..%d, seeds %d..), jdl %s' % (a.jobs, a.nevents, chunks[0], chunks[-1],
                                                                           a.seed0 + chunks[0], path))
    else:
        seeds = range(a.seed0, a.seed0 + a.jobs)
        done = [s for s in seeds if os.path.exists(os.path.join(logs, 'vg_%d.npz' % s))]
        if done:
            raise SystemExit('seeds with a record already (the same seed gives the same events): %s' % done)
        job = os.path.join(logs, 'job.sh')
        with open(job, 'w') as f:
            f.write(JOB)
        inputs = [a.binary, os.path.join(cards, 'grid', 'grid.bin.zst'), os.path.join(cards, 'reweight_card.dat'),
                  os.path.join(HERE, '..', 'lheTruth.py')]
        path = os.path.join(logs, 'submit_%d.jdl' % a.seed0)
        with open(path, 'w') as f:
            f.write('\n'.join([
                'universe = vanilla', 'executable = %s' % job, 'arguments = $(seed) %d' % a.nevents,
                'transfer_input_files = %s' % ','.join(os.path.abspath(x) for x in inputs),
                'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
                'transfer_output_files = vg_$(seed).npz',
                'transfer_output_remaps = "vg_$(seed).npz = %s/vg_$(seed).npz"' % logs,
                'output = %s/$(seed).out' % logs, 'error = %s/$(seed).err' % logs, 'log = %s/condor.log' % logs,
                'request_memory = 2000', 'request_cpus = 1', 'request_disk = 2000000', '',
                'queue seed from (', '\n'.join(str(s) for s in seeds), ')']) + '\n')
        print('%d jobs of %d events, jdl %s' % (a.jobs, a.nevents, path))
    if not a.dry_run:
        print(condorSubmit(path))


if __name__ == '__main__':
    main()
