"""Generates the vibegraph SMEFT samples (vg_cards.py) as LPC HTCondor jobs, one seed per job, and merges the records;
integrates their grids.

Environment: system python3 on an LPC interactive node (the jobs source the LCG_109 view for numpy). Usage:
    python3 submit_vg.py <cards dir> <tag> --integrate [--cpus 4] [--target 0.002] [--memory MB] [--dry-run]
    python3 submit_vg.py <cards dir> <tag> --jobs N --nevents M [--seed0 S] [--dry-run]                      (WP6)
    python3 submit_vg.py <cards dir> <tag> --production --jobs N --nevents M --ptmin GEV|none --outdir root://...|DIR
                         [--chunk0 C] [--seed0 S] [--proxy-hours H] [--memory MB] [--no-reweight] [--dry-run]
    python3 submit_vg.py <cards dir> <tag> --production --resubmit C [C ...] [--proxy-hours H] [--memory MB]
                         [--dry-run]
    python3 submit_vg.py <cards dir> <tag> --merge
    python3 submit_vg.py <cards dir> <tag> --merge --production --outdir root://...|DIR    (LCG view: xrdfs, xrdcp)
--integrate: vibegraph integrate of the cards on one node (--cpus threads) to the relative target; writes
<cards dir>/grid/grid.bin.zst and <cards dir>/integrate.log (logs in <cards dir>/condor/integrate).
Generation inputs: <cards dir>/grid/grid.bin.zst, reweight_card.dat, systematics.txt if present (the --systematics
argument), and the vibegraph binary (--binary). The weights are evaluated hypothesis by hypothesis (--reweight-exact:
cheaper than the joint polynomial for this card, 0.23 against 0.36 CPU s per event). With --production --no-reweight
the events carry no EFT weights: only for cards without a reweight card whose process card admits no EFT diagram
(NP=0, the SM control of planning/mg8_control.md); a production without the card and without the flag, with the flag
on EFT cards, or with a reweight card on NP=0 cards (every weight 1) is refused (reweightProblem). Without
--production each job writes <cards dir>/condor/<tag>/vg_<seed>.npz (lheTruth.py records with the 'rw_<id>' weight
ratios; the LHE file is not kept) and --merge concatenates them in seed order into
/uscms_data/d3/srothman/vpolgen/records/<tag>_lhe.npz with a
'seed' column. With --production job k writes LHE chunk C = chunk0 + k from seed seed0 + C: the vibegraph file passed
through lheChain.py (filter pT(W_had) > ptmin, or none: given explicitly; W-first check; event ids; the provenance:
sha256 of the grid, cards, binary and pass scripts, vibegraph's version), as <tag>_<C>.lhe.gz with its lheTruth record
<tag>_<C>_lhe.npz into --outdir. A root:// outdir is written from the job with a checksum-verified xrdcp that refuses
an existing file (the job checks both names before generating; the jdl carries a grid proxy with --proxy-hours left).
Back into <cards dir>/condor/<tag> come only the lheChain counts <tag>_<C>_lhe.json (named so only after the copies
succeeded), the ids <tag>_<C>_ids.npz and the log <tag>_<C>.log (CPU model, time and peak memory of each step, the
sizes of the files). The inputs are frozen at submission: the pass scripts and the job script are copied into
<cards dir>/condor/<tag>/inputs_<chunk0>/, the sha256 of every input is written there (sha256.txt, which each job
verifies before it starts) and appended with the submission's arguments to <cards dir>/condor/<tag>/submitted.json.
A chunk is submitted once; --resubmit runs named chunks of earlier submissions again (a job removed from the queue,
whose files are not in --outdir and whose log was removed) with their submission's frozen inputs, seeds, nevents,
ptmin and outdir, after checking the inputs against its sha256.txt, and records them in that submission's
'resubmitted' list.
--merge --production refuses unless every submitted chunk has its counts, its two files in --outdir (the LHE file of
the logged size) and a provenance equal to its submission's (inputs, ptmin, nevents, seed = seed0 + C); it writes the
summed counts <tag>_lhe.json there; the records stay per chunk.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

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
sha256sum -c --quiet sha256.txt >> $log 2>&1 || { echo "inputs differ from the submission" | tee -a $log; exit 1; }
chmod +x vibegraph
LCG=/cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
files=(${tag}_${chunk}.lhe.gz ${tag}_${chunk}_lhe.npz)
if [[ "$out" == root://* ]]; then
  host=${out%%//store*}; path=/store${out#*//store}
  for f in "${files[@]}"; do
    if (source $LCG; xrdfs $host stat $path/$f > /dev/null 2>&1); then echo "$out/$f exists" | tee -a $log; exit 1; fi
  done
fi
sys=(); [ -f systematics.txt ] && sys=(--systematics "$(cat systematics.txt)")
rw=(); [ -f reweight_card.dat ] && rw=(--reweight-card reweight_card.dat --reweight-exact)
{ echo "vibegraph $(./vibegraph --version | head -1)"; echo "seed $seed"; echo "nevents $n"; echo "ptmin $ptmin"
  for f in vibegraph grid.bin.zst reweight_card.dat systematics.txt lheChain.py lheTruth.py; do
    if [ -f $f ]; then echo "sha256_$f $(sha256sum $f | cut -d' ' -f1)"; fi
  done; [ -f notes.txt ] && cat notes.txt; true; } > provenance.txt
/usr/bin/time -o time.txt -f 'generate %U s user %S s sys %e s wall %M kB' ./vibegraph generate grid.bin.zst \\
  --nevents "$n" --seed "$seed" -o ev.lhe --no-network --no-tui -y -j 1 "${rw[@]}" "${sys[@]}" > gen.log 2>&1 || \\
  { tail -30 gen.log; exit 1; }
grep -v 'INFO enumerate\\|diagrams for\\|INFO compile' gen.log | tail -15 >> $log
cat time.txt >> $log
echo "lhe bytes $(stat -c %s ev.lhe)" >> $log
source $LCG
cut=(); [ "$ptmin" != none ] && cut=(--ptmin "$ptmin")
/usr/bin/time -o time.txt -f 'lheChain %U s user %e s wall %M kB' python3 lheChain.py ev.lhe ${tag}_${chunk}.lhe.gz \\
  --chunk "$chunk" "${cut[@]}" --provenance provenance.txt >> $log
cat time.txt >> $log
mv ${tag}_${chunk}_lhe.json counts.json
rm ev.lhe
echo "lhe.gz bytes $(stat -c %s ${tag}_${chunk}.lhe.gz)" >> $log
/usr/bin/time -o time.txt -f 'lheTruth %U s user %e s wall %M kB' python3 lheTruth.py ${tag}_${chunk}_lhe.npz \\
  ${tag}_${chunk}.lhe.gz
cat time.txt >> $log
echo "lhe.npz bytes $(stat -c %s ${tag}_${chunk}_lhe.npz)" >> $log
if [[ "$out" == root://* ]]; then
  for f in "${files[@]}"; do
    xrdcp -s -p --posc --cksum adler32 $f "$out/$f"
    rm $f
  done
  echo "copied with verified adler32 to $out" >> $log
fi
mv counts.json ${tag}_${chunk}_lhe.json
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


def admitsNP(proc):
    """Whether the process-card text can produce EFT (NP > 0) diagrams: true if any NP order bound allows a positive
    value, or if the card sets no NP order at all."""
    bounds = re.findall(r'\bNP\s*(<=|==|>=|=|<|>)\s*(\d+)', proc)
    if not bounds:
        return True
    return any(op in ('>', '>=') or (op in ('<=', '=', '==') and int(v) >= 1) or (op == '<' and int(v) >= 2)
               for op, v in bounds)


def reweightProblem(cards, noReweight):
    """Why a production of `cards` must not be submitted as asked about its EFT weights, or None."""
    card = os.path.exists(os.path.join(cards, 'reweight_card.dat'))
    with open(os.path.join(cards, 'proc_card.dat')) as f:
        eft = admitsNP(f.read())
    if noReweight and card:
        return '--no-reweight with %s/reweight_card.dat present' % cards
    if noReweight and eft:
        return '--no-reweight, but the process card admits EFT diagrams (NP > 0): its events need the reweight card'
    if not noReweight and not card:
        return 'no %s/reweight_card.dat (SM-diagram cards without weights: --no-reweight)' % cards
    if card and not eft:
        return 'a reweight card with NP=0 cards: every EFT weight would be written as 1'
    return None


def remoteSize(url):
    """Size in bytes of a file at a root:// url or a local path, None if absent."""
    if not url.startswith('root://'):
        return os.path.getsize(url) if os.path.exists(url) else None
    host, path = url.split('//store', 1)
    r = subprocess.run(['xrdfs', host, 'stat', '/store' + path], capture_output=True, text=True)
    m = [line.split()[1] for line in r.stdout.splitlines() if line.startswith('Size:')]
    return int(m[0]) if r.returncode == 0 and m else None


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def provenanceProblems(counts, submissions):
    """What disagrees between the chunks' counts and the submissions that made them: missing or unsubmitted chunks,
    and per chunk every provenance entry other than the notes that differs from its submission (inputs' sha256,
    ptmin, nevents, seed = seed0 + chunk). Empty when the production is complete and uniform."""
    problems, expect = [], {}
    for sub in submissions:
        for c in range(sub['chunk0'], sub['chunk0'] + sub['jobs']):
            want = {'sha256_' + k: v for k, v in sub['sha256'].items()}
            want.update(seed=str(sub['seed0'] + c), nevents=str(sub['nevents']), ptmin=str(sub['ptmin']))
            expect[c] = want
    if len({json.dumps(s['sha256'], sort_keys=True) for s in submissions}) > 1:
        problems.append('submissions with different inputs')
    have = {c['chunk']: c for c in counts}
    missing = sorted(set(expect) - set(have))
    if missing:
        problems.append('missing chunks: %s' % missing)
    extra = sorted(set(have) - set(expect))
    if extra:
        problems.append('chunks not in any submission: %s' % extra)
    for c in sorted(set(have) & set(expect)):
        prov = have[c].get('provenance', {})
        wrong = sorted(k for k, v in expect[c].items() if prov.get(k) != v)
        if wrong:
            problems.append('chunk %d: %s' % (c, ', '.join('%s %s (submitted %s)' % (k, prov.get(k), expect[c][k])
                                                           for k in wrong)))
    return problems


def resubmission(submissions, chunks):
    """{index of the submission: its chunks among `chunks`}; SystemExit for a chunk of no submission."""
    out = {}
    for c in chunks:
        k = [i for i, s in enumerate(submissions) if s['chunk0'] <= c < s['chunk0'] + s['jobs']]
        if not k:
            raise SystemExit('chunk %d is in no submission: submit it with --chunk0' % c)
        out.setdefault(k[0], []).append(c)
    return out


def frozenInputs(cards, frozen, binary):
    """The paths of the inputs named in <frozen>/sha256.txt; SystemExit unless each has its recorded sha256."""
    where = {'vibegraph': binary, 'grid.bin.zst': os.path.join(cards, 'grid', 'grid.bin.zst'),
             'lheChain.py': os.path.join(frozen, 'lheChain.py'), 'lheTruth.py': os.path.join(frozen, 'lheTruth.py')}
    paths = []
    with open(os.path.join(frozen, 'sha256.txt')) as f:
        for line in f:
            h, name = line.split()
            path = where.get(name, os.path.join(cards, name))
            if sha256(path) != h:
                raise SystemExit('%s differs from the submission (%s)' % (path, os.path.join(frozen, 'sha256.txt')))
            paths.append(path)
    return paths + [os.path.join(frozen, 'sha256.txt')]


def productionJdl(path, common, job, logs, inputs, tag, nevents, ptmin, outdir, chunkSeeds, proxyHours):
    outputs = ['$(tag)_$(chunk)%s' % s for s in ('_lhe.json', '_ids.npz', '.log')]
    if not outdir.startswith('root://'):
        outputs += ['$(tag)_$(chunk).lhe.gz', '$(tag)_$(chunk)_lhe.npz']
    remaps = ['%s = %s/%s' % (o, outdir if o.endswith(('.lhe.gz', '_lhe.npz')) else logs, o) for o in outputs]
    extra = ['x509userproxy = %s' % proxyPath(proxyHours)] if outdir.startswith('root://') else []
    jdl(path, common + extra + [
        'executable = %s' % job,
        'arguments = $(chunk) $(seed) %d %s %s %s' % (nevents, tag, ptmin, outdir),
        'transfer_input_files = %s' % ','.join(os.path.abspath(x) for x in inputs),
        'transfer_output_files = %s' % ','.join(outputs).replace('$(tag)', tag),
        'transfer_output_remaps = "%s"' % '; '.join(remaps).replace('$(tag)', tag),
        'output = %s/$(chunk).out' % logs, 'error = %s/$(chunk).err' % logs,
        'request_cpus = 1', 'request_disk = 3000000'],
        ['queue chunk, seed from (', '\n'.join('%d, %d' % cs for cs in chunkSeeds), ')'])


def mergeProduction(logs, tag, outdir):
    """The summed lheChain counts of the chunks (one grid), after checking that every submitted chunk has its counts
    with the submission's provenance and its LHE file and record in outdir with the LHE file's logged size; written
    as <tag>_lhe.json into outdir (xrdcp for root://, never over an existing file)."""
    counts = []
    for fn in glob.glob(os.path.join(logs, '%s_*_lhe.json' % tag)):
        with open(fn) as f:
            counts.append(json.load(f))
    counts.sort(key=lambda c: c['chunk'])
    with open(os.path.join(logs, 'submitted.json')) as f:
        problems = provenanceProblems(counts, json.load(f))
    if problems:
        raise SystemExit('the production is not complete and uniform:\n' + '\n'.join(problems))
    bad = []
    for c in counts:
        name = '%s_%d' % (tag, c['chunk'])
        with open(os.path.join(logs, name + '.log')) as f:
            logged = [int(line.split()[-1]) for line in f if line.startswith('lhe.gz bytes')]
        if not logged or remoteSize('%s/%s.lhe.gz' % (outdir, name)) != logged[-1] or remoteSize(
                '%s/%s_lhe.npz' % (outdir, name)) is None:
            bad.append(c['chunk'])
    if bad:
        raise SystemExit('chunks without their files in %s (or of another size than logged): %s' % (outdir, bad))
    grids = {(c.get('sigma_int_pb'), c.get('sigma_int_err_pb')) for c in counts}
    if len(grids) != 1:
        raise SystemExit('chunks of different grids: %s' % sorted(grids, key=str))
    tot = {k: sum(c[k] for c in counts) for k in ('records_in', 'groups_in', 'records_out', 'events_out', 'sum_w',
                                                   'sum_w2')}
    tot.update(chunks=[c['chunk'] for c in counts], xwgtup_values=sorted({c['xwgtup'] for c in counts}),
               sigma_pb=tot['sum_w'] / tot['records_in'], neff=tot['sum_w'] ** 2 / tot['sum_w2'],
               sigma_int_pb=counts[0].get('sigma_int_pb'), sigma_int_err_pb=counts[0].get('sigma_int_err_pb'))
    dest = '%s/%s_lhe.json' % (outdir, tag)
    if remoteSize(dest) is not None:
        raise SystemExit('%s exists' % dest)
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, os.path.basename(dest))
        with open(f, 'w') as fo:
            json.dump(tot, fo, indent=1)
        if dest.startswith('root://'):
            subprocess.run(['xrdcp', '-s', '--posc', f, dest], check=True)
        else:
            shutil.copy(f, dest)
    print('%d chunks -> %s; %s' % (len(counts), dest, json.dumps(tot)))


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
    ap.add_argument('--ptmin', help="GeV, or 'none' for no filter; required with --production")
    ap.add_argument('--outdir')
    ap.add_argument('--memory', type=int, default=2000)
    ap.add_argument('--cpus', type=int, default=4)
    ap.add_argument('--proxy-hours', type=int, default=72)
    ap.add_argument('--target', type=float, default=0.002)
    ap.add_argument('--binary', default='/uscms_data/d3/srothman/vpolgen/tools/bin/vibegraph')
    ap.add_argument('--integrate', action='store_true')
    ap.add_argument('--production', action='store_true')
    ap.add_argument('--merge', action='store_true')
    ap.add_argument('--resubmit', type=int, nargs='+', metavar='C')
    ap.add_argument('--no-reweight', action='store_true', help='production of NP=0 cards without EFT weights')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    cards = os.path.abspath(a.cards)
    logs = os.path.join(cards, 'condor', 'integrate' if a.integrate else a.tag)
    if a.merge:
        if a.production:
            if not a.outdir:
                raise SystemExit('--merge --production needs the --outdir of the production')
            return mergeProduction(logs, a.tag, a.outdir)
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
    elif a.production and a.resubmit:
        done = [c for c in a.resubmit if any(os.path.exists(os.path.join(logs, '%s_%d%s' % (a.tag, c, x)))
                                             for x in ('_lhe.json', '.log'))]
        if done:
            raise SystemExit('chunks with counts or a log (remove the log of a failed chunk first): %s' % done)
        record = os.path.join(logs, 'submitted.json')
        with open(record) as f:
            subs = json.load(f)
        plan = resubmission(subs, sorted(set(a.resubmit)))
        for k, chunks in plan.items():
            sub = subs[k]
            frozen = os.path.join(logs, 'inputs_%d' % sub['chunk0'])
            job = os.path.join(frozen, 'job.sh')
            job = job if os.path.exists(job) else os.path.join(logs, 'job.sh')
            n = len(sub.get('resubmitted', []))
            path = os.path.join(logs, 'resubmit_%d_%d.jdl' % (sub['chunk0'], n))
            productionJdl(path, common, job, logs, frozenInputs(cards, frozen, a.binary), a.tag, sub['nevents'],
                          sub['ptmin'], sub['outdir'], [(c, sub['seed0'] + c) for c in chunks], a.proxy_hours)
            print('chunks %s again with the inputs of submission %d (seeds %s), jdl %s' % (
                chunks, sub['chunk0'], [sub['seed0'] + c for c in chunks], path))
            if not a.dry_run:
                print(condorSubmit(path))
                sub.setdefault('resubmitted', []).append(chunks)
                with open(record, 'w') as f:
                    json.dump(subs, f, indent=1)
    elif a.production:
        if a.ptmin is None or a.outdir is None:
            raise SystemExit("--production needs --ptmin (GeV, or 'none') and --outdir")
        problem = reweightProblem(cards, a.no_reweight)
        if problem:
            raise SystemExit(problem)
        if a.ptmin != 'none':
            a.ptmin = float(a.ptmin)
        chunks = range(a.chunk0, a.chunk0 + a.jobs)
        done = [c for c in chunks if any(os.path.exists(os.path.join(logs, '%s_%d%s' % (a.tag, c, x)))
                                         for x in ('_lhe.json', '.log'))]
        if done:
            raise SystemExit('chunks with counts or a log already (a failed chunk: check its files in the outdir, '
                             'then remove its log): %s' % done)
        outdir = a.outdir
        record = os.path.join(logs, 'submitted.json')
        subs = []
        if os.path.exists(record):
            with open(record) as f:
                subs = json.load(f)
        if any(set(range(s['chunk0'], s['chunk0'] + s['jobs'])) & set(chunks) for s in subs):
            raise SystemExit('chunks %d..%d overlap an earlier submission (%s)' % (chunks[0], chunks[-1], record))
        frozen = os.path.join(logs, 'inputs_%d' % a.chunk0)
        os.makedirs(frozen, exist_ok=True)
        for script in ('lheChain.py', 'lheTruth.py'):
            shutil.copy(os.path.join(HERE, '..', script), frozen)
        job = os.path.join(frozen, 'job.sh')
        with open(job, 'w') as f:
            f.write(PRODUCTION_JOB)
        inputs = [a.binary, os.path.join(cards, 'grid', 'grid.bin.zst'),
                  os.path.join(frozen, 'lheChain.py'), os.path.join(frozen, 'lheTruth.py')]
        for extra in ('reweight_card.dat', 'systematics.txt', 'notes.txt'):
            if os.path.exists(os.path.join(cards, extra)):
                inputs.append(os.path.join(cards, extra))
        sums = {os.path.basename(x): sha256(x) for x in inputs}
        with open(os.path.join(frozen, 'sha256.txt'), 'w') as f:
            f.write(''.join('%s  %s\n' % (v, k) for k, v in sums.items()))
        inputs.append(os.path.join(frozen, 'sha256.txt'))
        subs.append(dict(chunk0=a.chunk0, jobs=a.jobs, seed0=a.seed0, nevents=a.nevents, ptmin=a.ptmin,
                         outdir=outdir, sha256={k: v for k, v in sums.items() if k != 'notes.txt'}))
        path = os.path.join(logs, 'submit_%d.jdl' % a.chunk0)
        productionJdl(path, common, job, logs, inputs, a.tag, a.nevents, a.ptmin, outdir,
                      [(c, a.seed0 + c) for c in chunks], a.proxy_hours)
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
    if not a.dry_run and not (a.production and a.resubmit):
        print(condorSubmit(path))
        if a.production:
            with open(record, 'w') as f:
                json.dump(subs, f, indent=1)


if __name__ == '__main__':
    main()
