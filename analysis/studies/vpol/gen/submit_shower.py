"""Shower production on LPC HTCondor (plan Vpol_shower_production_plan.md 4.1, 4.3): each job showers one part of one
LHE chunk with one tier-1 card (P0-P8 Pythia through vpolgen, H0/H1 Herwig through vpolhepmc) and writes the
particle-level file of vpolshower.h; with --records also the slim records of the record chain (vpolrecluster, then
slim_records.py). An event over the time limit ends its segment cleanly and the job goes on after it with a new
seed (segments are merged with hadd; Meta keeps one entry per segment).

Environment: system python3 on an LPC interactive node (submission; jobs run in the LCG_109 view).
Usage:
    python3 submit_shower.py <card> --lhe <chunk_C.lhe.gz ...> --name NAME [--parts K] [--stamp] [--ptmin GEV]
        [--partons] [--raw] [--full-log] [--records] [--nevents N] [--chunk-events N] [--seed-offset S]
        [--seed-replica R] [--memory MB] [--bin DIR] [--dest EOSDIR [--no-shower-file] | --out NFSDIR] [--dry-run]
    python3 submit_shower.py <card> ... --local DIR          # runs the first job in DIR, here (known-answer runs)
    python3 submit_shower.py <card> --name NAME --merge records[_<source>] --dest EOSDIR --sigma PB
        [--merge-chunks C ...] [--merge-as SAMPLE] [--records-eos EOSDIR] [--memory MB]
        # one condor job reads the records tars of --dest one at a time and writes the merged records
        # <SAMPLE>[_<source>]_<kind>.npz to --records-eos (default the group records area read by records.py), never
        # over existing files; --sigma, required, is their cross section (the LHE pass's sigma_pb: on collapsed LHE
        # files the generator's mean weight is not the cross section)
<card>: P0-P8, H0, H1; for pilot 5.3 H0w (H0 with the shower-scale weights of cards/H0weights.in) and H0mu2,
H0mu05 (H0 with the shower scales set explicitly); for review item 8 H0nohardmec (H0 without the hard matrix-element
corrections); for review item 13 H1offshellb (H1 with the tune's b mass and the LHE b off shell). H1 is set for the
b mass of the production LHE (4.18 GeV; cards/H1.in). LHE files are local paths (transferred) or root:// URLs
(copied by the job with xrdcp; needs --dest for the proxy). The chunk number C is read from
the file name (last integer). --stamp: the LHE files have no #lheid lines yet (template LHE): the job runs
lheChain.py on them first (--ptmin passed on), whose cross section Herwig's file records unless --sigma is given;
Herwig without --stamp needs --sigma (the job also stops without a cross section). --parts: each chunk is split into K parts (one job each).
--bin: directory of vpolgen, vpolhepmc, vpolrecluster (default this directory). Outputs: <name>_<C>_<p>.root and with
--records <name>_<C>_<p>_records.tar (and with --sources, for the format validation, records of the same events
from the Raw tree, raw@STEP re-quantised to STEP in eta and phi, or indep from the independent packing of
validate_shower.py: <name>_<C>_<p>_records_<source>.tar; with --guard (Herwig, EOS only) the HepMC file
<name>_<C>_<p>_events.hepmc.gz and its hepmcTruth.py truth <name>_<C>_<p>_hepmcTruth.npz), in EOS dir --dest (xrootd, needs a grid proxy; with --no-shower-file the tars only) or NFS dir --out; logs in
/uscms_data/d3/srothman/vpolgen/scratch_claude/prod_shower/condor/<name>/ (DIR/condor/<name>/ with --logs DIR).
Seeds: 1000 (crc32(card) % 900) + --seed-offset + 100 C + p: distinct within a card, different between two cards on
the same chunk (P0 and P1 differ), and a resubmitted job repeats its events; two cards can share a seed on different
chunks (different events, never paired). --seed-replica R (Pythia): every event reseeded from its LHE id and R (vpolgen); the two files of a
colour-singlet pair need the same R and the same job seed. Memory request: --memory, else the program's default or,
with --records, 2 (425 + 0.10 n) MB for n events per job (--chunk-events / --parts), whichever is larger.
"""
import argparse
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
VPOL = os.path.normpath(os.path.join(HERE, '..'))
ANALYSIS = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
EOS = 'root://cmseos.fnal.gov/'
# group EOS areas, named <date>_<tag> as the other productions of boostedV
PILOT_EOS = '/store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-pilot'
PROD_EOS = '/store/group/lpcpfnano/srothman/boostedV/<YYYYMMDD>_vpolshower'
LOGS = '/uscms_data/d3/srothman/vpolgen/scratch_claude/prod_shower'
RECORDS_EOS = '/store/group/lpcpfnano/srothman/boostedV/vpolrecords'     # one of records.EOS_DIRS
CARDS = ['P%d' % i for i in range(9)] + ['H0', 'H1', 'H0w', 'H0mu2', 'H0mu05', 'H0nohardmec', 'H1offshellb']
MAX_SECONDS = {'pythia': 120, 'herwig': 300}
# measured peak RSS x 2 (pilot 5.2; MB); with --records the peak is slim_records': 425 MB + 0.10 MB per event
MEMORY = {'pythia': 1000, 'herwig': 2000}
RECORDS_MEMORY_MB = lambda nEvents: int(2 * (425 + 0.10 * nEvents))
CHUNK_EVENTS = 10000      # default of --chunk-events

JOB = r'''#!/bin/bash
# args: card chunk part parts seed nevents file
# environment: NAME, MAXSEC, STAMP, PTMIN, SIGMA, FLAGS, RECORDS, SOURCES, GUARD, DEST, FULLLOG, NOSHOWER
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
tar -xzf code.tgz
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol:$PYTHONPATH
G=analysis/studies/vpol/gen
chmod +x vpolgen vpolhepmc vpolrecluster
card=$1; C=$2; p=$3; K=$4; seed=$5; nev=$6; lhe=$7
case $lhe in root://*) xrdcp -s $lhe . && lhe=$(basename $lhe) ;; esac
name=${NAME}_${C}_${p}
if [ -n "$STAMP" ]; then
  python3 analysis/studies/vpol/lheChain.py $lhe stamped.lhe.gz --chunk $C ${PTMIN:+--ptmin $PTMIN}
else
  ln -sf $lhe stamped.lhe.gz
fi
first=$(python3 $G/submit_shower.py --slice stamped.lhe.gz part.lhe.gz $p $K $nev)
k=0; cur=part.lhe.gz; segs=""
t0=$(date +%s.%N)
while true; do
  out=seg_$k.root
  if [ "${card:0:1}" = P ]; then
    set +e
    ./vpolgen --lhe $cur --out $out --chunk $C --seed $((seed + 7919 * k)) --nhad 1 --nlep 1 \
      --settings $G/cards/nominal.cmnd --settings $G/cards/$card.cmnd --max-event-seconds $MAXSEC $FLAGS \
      > vpolgen_$k.log 2>&1
    rc=$?
    set -e
  else
    rm -f events.lhe.gz events.hepmc LHE.run
    ln -sf $cur events.lhe.gz
    python3 $G/submit_shower.py --herwig-card $card > run.in
    H=$(dirname $(readlink -f $(which Herwig)))/../share/Herwig
    Herwig read --repo=$H/HerwigDefaults.rpo -I $H run.in > herwig_read_$k.log 2>&1
    [ -n "$GUARD" ] || mkfifo events.hepmc
    [ -z "$GUARD" ] || Herwig run LHE.run -N 100000000 -s $((seed + 7919 * k)) > herwig_run_$k.log 2>&1 || true
    sigma=$SIGMA
    [ -n "$sigma" ] || [ ! -f stamped_lhe.json ] || \
      sigma=$(python3 -c "import json; print(json.load(open('stamped_lhe.json'))['sigma_pb'])")
    [ -n "$sigma" ] || { echo "no cross section for Herwig: submit with --sigma"; exit 3; }
    set +e
    ./vpolhepmc --hepmc events.hepmc --lhe $cur --out $out --chunk $C --seed $((seed + 7919 * k)) \
      --sigma $sigma --settings run.in --program "Herwig $(readlink -f $(which Herwig) | sed -n 's|.*/herwig++/\([^/-]*\)-.*|\1|p') ($card)" --lhe-numbering \
      --max-event-seconds $MAXSEC $FLAGS \
      > vpolhepmc_$k.log 2>&1 &
    vp=$!
    if [ -z "$GUARD" ]; then
      Herwig run LHE.run -N 100000000 -s $((seed + 7919 * k)) > herwig_run_$k.log 2>&1 &
      hw=$!
    fi
    wait $vp; rc=$?
    [ -n "$GUARD" ] || { kill $hw 2>/dev/null; wait $hw 2>/dev/null; }
    set -e
    if [ -n "$GUARD" ]; then    # the guard: the independent reader on the same HepMC file
      python3 analysis/studies/vpol/hepmcTruth.py events.hepmc ${name}_hepmcTruth.npz
      gzip -c events.hepmc > ${name}_events.hepmc.gz
      extraG="${name}_hepmcTruth.npz ${name}_events.hepmc.gz"
    fi
  fi
  segs="$segs $out"
  next=$(python3 $G/submit_shower.py --resume $out $cur $rc)
  [ "$next" = done ] && break
  k=$((k + 1))
  [ $k -gt 5 ] && { echo "more than 5 restarts"; exit 5; }
  python3 $G/submit_shower.py --slice-from $cur next_$k.lhe.gz $next
  cur=next_$k.lhe.gz
done
t1=$(date +%s.%N)
if [ $k -eq 0 ]; then mv seg_0.root $name.root; else hadd -f $name.root $segs > hadd.log; fi
if [ -n "$FULLLOG" ]; then cat vpol*_*.log; else tail -n 3 vpol*_*.log; fi
# Herwig's own logs (errors, discarded events; the run log is named after the seed) of the last segment
if [ -n "$FULLLOG" ]; then
  for f in LHE*.log herwig_run_*.log; do if [ -f "$f" ]; then echo "== $f"; cat "$f"; fi; done
fi
echo "TIMING generator $(python3 -c "print($t1 - $t0)") s for $(python3 -c "import uproot; print(uproot.open('$name.root')['Events'].num_entries)") events"
if [ -n "$RECORDS" ]; then
  ./vpolrecluster --in $name.root --out nt.root > recluster.log 2>&1
  g=g$((100 * C + p))
  python3 analysis/studies/vpol/slim_records.py $g $((100000 * C + first)) --lhe part.lhe.gz --ntuples nt.root
  tar -cf ${name}_records.tar ${g}_*.npz ${g}_meta.json
  echo "TIMING records $(python3 -c "print($(date +%s.%N) - $t1)") s"
  extra=""
  for src in $SOURCES; do    # format validation: records from the Raw tree (raw, raw@STEP) or the independent packing
    tag=$(echo $src | tr '@.' 'sp')
    rm -f ${g}_*.npz ${g}_meta.json
    if [ "$src" = indep ]; then
      python3 analysis/studies/vpol/validate_shower.py indep-copy $name.root indep.root
      rootcp $name.root:Meta indep.root
      ./vpolrecluster --in indep.root --out nt_$tag.root >> recluster.log 2>&1
    else
      st=${src#*@}; [ "$st" = "$src" ] && st=""
      ./vpolrecluster --in $name.root --out nt_$tag.root --source raw ${st:+--step $st} >> recluster.log 2>&1
    fi
    python3 analysis/studies/vpol/slim_records.py $g $((100000 * C + first)) --lhe part.lhe.gz --ntuples nt_$tag.root
    tar -cf ${name}_records_$tag.tar ${g}_*.npz ${g}_meta.json
    extra="$extra ${name}_records_$tag.tar"
  done
fi
if [ -n "$DEST" ]; then
  mv $name.root upload.root    # condor returns $name.root as the marker: it must not exist before the end
  [ -n "$NOSHOWER" ] || xrdcp -f -s upload.root "$DEST/$name.root"
  rm upload.root
  for f in ${RECORDS:+${name}_records.tar} $extra $extraG; do xrdcp -f -s $f "$DEST/$f"; rm $f; touch $f; done
  touch $name.root    # the marker, only once every upload has succeeded
fi
'''


def chunkOf(path):
    return int(re.findall(r'\d+', os.path.basename(path))[-1])


def program(card):
    return 'pythia' if card.startswith('P') else 'herwig'


def seed0(card):
    return 1000 * (zlib.crc32(card.encode()) % 900)


# ---- helpers run inside the job

def events(path):
    """(header lines, list of event blocks) of an LHE file."""
    head, blocks, cur = [], [], None
    with gzip.open(path, 'rt') if path.endswith('.gz') else open(path) as f:
        for line in f:
            if cur is None:
                if line.lstrip().startswith('<event'):
                    cur = [line]
                elif not line.startswith('</LesHouchesEvents'):
                    head.append(line)
            else:
                cur.append(line)
                if '</event>' in line:
                    blocks.append(cur)
                    cur = None
    return head, blocks


def writeLhe(path, head, blocks):
    with gzip.open(path, 'wt') as f:
        f.writelines(head)
        for b in blocks:
            f.writelines(b)
        f.write('</LesHouchesEvents>\n')


def slicePart(src, dst, part, parts, nevents):
    """Part `part` of `parts` equal slices of the events of src (the first nevents only, if >= 0); returns the index
    of its first event in src."""
    head, blocks = events(src)
    if nevents >= 0:
        blocks = blocks[:nevents]
    n = len(blocks)
    a, b = n * part // parts, n * (part + 1) // parts
    writeLhe(dst, head, blocks[a:b])
    return a


def sliceFrom(src, dst, first):
    head, blocks = events(src)
    writeLhe(dst, head, blocks[first:])


def resume(out, lhe, rc):
    """'done' or the position in `lhe` to go on from after a segment: after a timeout (exit 3) past the stuck event,
    and after a Herwig segment that ended early (a crash) past the event that followed the last one written."""
    import uproot
    if rc not in (0, 3):
        raise SystemExit('generator exited with %d' % rc)
    m = uproot.open(out)['Meta'].arrays(library='np')
    n = len(events(lhe)[1])
    if rc == 3:
        pos = int(m['timeoutLhePos'][0]) if int(m['timeoutLhePos'][0]) >= 0 else int(m['lheLastPos'][0]) + 1
        nxt = pos + 1
    else:
        last = int(m['lheLastPos'][0])
        # Herwig drops about 1 event in 2000 and reads the next: a gap of more than 10 at the end is a crash
        if last >= n - 11 or str(m['program'][0]).startswith('Pythia'):
            return 'done'
        nxt = last + 2
    return 'done' if nxt >= n else str(nxt)


def herwigCard(card):
    """herwigLHE.in with the card inserted before the run is saved, and the LHE event numbering (the HepMC event
    number is the LHE id N of the #lheid line)."""
    base = open(os.path.join(HERE, 'herwigLHE.in')).read()
    anchor = 'cd /Herwig/Generators\n'
    if base.count(anchor) != 1:
        raise SystemExit('herwigLHE.in: expected one "%s"' % anchor.strip())
    names = {'H0w': ['H0.in', 'H0weights.in'], 'H0mu2': ['H0.in', 'H0mu2.in'],
             'H0mu05': ['H0.in', 'H0mu05.in'], 'H0nohardmec': ['H0.in', 'H0nohardmec.in']}.get(card, [card + '.in'])
    extra = ''.join(open(os.path.join(HERE, 'cards', n)).read() for n in names)
    extra += 'set /Herwig/EventHandlers/LesHouchesHandler:EventNumbering LHE\n'
    return base.replace(anchor, extra + anchor)


# ---- submission

def codeTar(path):
    subprocess.run(['tar', '-czf', path, '-C', os.path.join(ANALYSIS, '..'), '--exclude=__pycache__', 'analysis/bvana',
                    'analysis/studies/vpol/vpolio.py', 'analysis/studies/vpol/make_variants.py',
                    'analysis/studies/vpol/lheTruth.py', 'analysis/studies/vpol/lheChain.py',
                    'analysis/studies/vpol/slim_records.py', 'analysis/studies/vpol/eventRecords.py',
                    'analysis/studies/vpol/showerio.py', 'analysis/studies/vpol/showerval.py',
                    'analysis/studies/vpol/validate_shower.py', 'analysis/studies/vpol/hepmcTruth.py',
                    'analysis/studies/vpol/gen/submit_shower.py',
                    'analysis/studies/vpol/gen/herwigLHE.in', 'analysis/studies/vpol/gen/cards'], check=True)


def jobs(a):
    out = []
    for lhe in a.lhe:
        c = chunkOf(lhe)
        for p in range(a.parts):
            out.append((c, p, seed0(a.card) + a.seed_offset + 100 * c + p, lhe))
    return out


def environment(a, dest):
    flags = ' '.join(f for f, on in (('--partons', a.partons), ('--raw', a.raw)) if on)
    if a.seed_replica is not None:
        flags = (flags + ' --seed-replica %d' % a.seed_replica).strip()
    env = {'NAME': a.name, 'MAXSEC': str(MAX_SECONDS[program(a.card)])}
    if a.stamp:
        env['STAMP'] = '1'
    if a.ptmin:
        env['PTMIN'] = str(a.ptmin)
    if a.sigma:
        env['SIGMA'] = str(a.sigma)
    if flags:
        env['FLAGS'] = flags
    if a.records:
        env['RECORDS'] = '1'
    if a.sources:
        env['SOURCES'] = ' '.join(a.sources)
    if a.guard:
        env['GUARD'] = '1'
    if a.full_log:
        env['FULLLOG'] = '1'
    if a.no_shower_file:
        env['NOSHOWER'] = '1'
    if dest:
        env['DEST'] = dest
    return env


def submit(a):
    from utilities.condor import condorSubmit, proxyPath, requirements
    logs = os.path.join(a.logs, 'condor', a.name)
    os.makedirs(logs, exist_ok=True)
    code = os.path.join(logs, 'code.tgz')
    codeTar(code)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    dest = None
    extra = []
    if a.dest:
        dest = EOS + a.dest
        if not a.dry_run:
            subprocess.run(['xrdfs', EOS, 'mkdir', '-p', a.dest], check=True)
        extra.append('x509userproxy = %s' % proxyPath(a.proxy_hours))
    else:
        os.makedirs(a.out, exist_ok=True)
    env = environment(a, dest)
    binaries = [os.path.join(a.bin, b) for b in ('vpolgen', 'vpolhepmc', 'vpolrecluster')]
    prog = program(a.card)
    for c, p, seed, lhe in jobs(a):
        tag = '%d_%d' % (c, p)
        outputs = [] if dest else ['%s_%s.root' % (a.name, tag)] + (['%s_%s_records.tar' % (a.name, tag)]
                                                                     if a.records else []) + \
            ['%s_%s_records_%s.tar' % (a.name, tag, x.replace('@', 's').replace('.', 'p')) for x in a.sources or []]
        jdl = os.path.join(logs, 'submit_%s.jdl' % tag)
        remote = lhe.startswith('root://')     # read by the job with xrdcp
        lines = ['universe = vanilla', 'executable = %s' % job,
                 'arguments = %s %d %d %d %d %d %s' % (a.card, c, p, a.parts, seed, a.nevents,
                                                       lhe if remote else os.path.basename(lhe)),
                 'environment = "%s"' % ' '.join("%s='%s'" % kv for kv in env.items()),
                 'transfer_input_files = %s' % ', '.join(binaries + [code] + ([] if remote else [os.path.abspath(lhe)])),
                 'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
                 'request_memory = %d' % (a.memory or max(MEMORY[prog], RECORDS_MEMORY_MB(
                     (a.nevents if a.nevents > 0 else a.chunk_events) / a.parts) if a.records else 0)),
                 'request_cpus = 1',
                 'request_disk = 3000000', requirements(),
                 'output = %s/%s.out' % (logs, tag), 'error = %s/%s.err' % (logs, tag), 'log = %s/condor.log' % logs]
        # without a list condor brings every file of the sandbox back to initialdir
        lines.append('initialdir = %s' % logs)
        if outputs:
            lines += ['transfer_output_files = %s' % ', '.join(outputs),
                      'transfer_output_remaps = "%s"' % '; '.join('%s = %s/%s' % (o, a.out, o) for o in outputs)]
        else:   # outputs on EOS: only the emptied output file comes back, as a marker
            marker = '%s_%d_%d.root' % (a.name, c, p)
            lines += ['transfer_output_files = %s' % marker,
                      'transfer_output_remaps = "%s = %s/%s.done"' % (marker, logs, tag)]
        with open(jdl, 'w') as f:
            f.write('\n'.join(lines + extra + ['queue', '']))
        if not a.dry_run:
            print(tag, condorSubmit(jdl))
    print('%s: %d jobs%s; logs in %s' % (a.name, len(jobs(a)), ' (dry run)' if a.dry_run else '', logs))


def selectTars(names, name, kind, chunks=None):
    """The records tars to merge among the paths `names`: per (C, p) the job's <name>_<C>_<p>_<kind>.tar or, when the
    records were remade, the highest-N <name>_<C>_<p>_<kind>.r<N>.tar (only chunks C in `chunks` if given). Returns
    (selected, superseded), both sorted by (C, p); superseded lists the other tars of a selected (C, p)."""
    pattern = re.compile(r'(?:^|/)%s_(\d+)_(\d+)_%s(?:\.r(\d+))?\.tar$' % (re.escape(name), re.escape(kind)))
    found = {}
    for n in names:
        m = pattern.search(n)
        if m and (chunks is None or int(m.group(1)) in chunks):
            found.setdefault((int(m.group(1)), int(m.group(2))), []).append((int(m.group(3) or 0), n))
    selected, superseded = [], []
    for key in sorted(found):
        tars = sorted(found[key])
        selected.append(tars[-1][1])
        superseded += [n for _, n in tars[:-1]]
    return selected, superseded


def mergeJob(dest, kind, name, out, sigma, recordsEos, chunks=None):
    """In the condor merge job: the records tars of EOS dir `dest` chosen by selectTars copied and unpacked one at a
    time, merged by submit_templates.mergeDir (consuming the groups) into records/<out>, sigma_pb set to `sigma`, the
    basenames of the merged tars in the meta (sourceTars, and supersededTars, the tars of the same chunks not used),
    and every file copied to EOS dir `recordsEos`; refuses to overwrite merged records."""
    from submit_templates import mergeDir
    names = subprocess.run(['xrdfs', EOS, 'ls', dest], check=True, capture_output=True, text=True).stdout.split()
    tars, superseded = selectTars(names, name, kind, chunks)
    for t in superseded:
        print('superseded by a remade tar, not merged: %s' % os.path.basename(t))
    if not tars:
        raise SystemExit('no %s tars of %s in %s' % (kind, name, dest))
    have = subprocess.run(['xrdfs', EOS, 'ls', recordsEos], capture_output=True, text=True).stdout.split()
    if any(os.path.basename(h).startswith(out + '_') for h in have):
        raise SystemExit('%s/%s_* exists: merged records are not overwritten (use --merge-as)' % (recordsEos, out))
    os.makedirs('groups'), os.makedirs('records')
    for t in tars:
        subprocess.run(['xrdcp', '-s', EOS + t, 'groups/'], check=True)
        local = os.path.join('groups', os.path.basename(t))
        subprocess.run(['tar', '-xf', local, '-C', 'groups'], check=True)
        os.remove(local)
    rec = os.path.join('records', out)
    mergeDir('groups', rec, consume=True)
    with open(rec + '_meta.json') as f:
        m = json.load(f)
    m['sigma_pb'], m['sigmaSource'] = sigma, '--sigma'
    m['sourceTars'] = [os.path.basename(t) for t in tars]
    m['supersededTars'] = [os.path.basename(t) for t in superseded]
    with open(rec + '_meta.json', 'w') as f:
        json.dump(m, f, indent=1)
    subprocess.run(['xrdfs', EOS, 'mkdir', '-p', recordsEos], check=True)
    for f in sorted(os.listdir('records')):
        subprocess.run(['xrdcp', '-s', os.path.join('records', f), EOS + recordsEos + '/' + f], check=True)
    print('%s: %d tars merged into %s/%s_*' % (name, len(tars), recordsEos, out))


MERGE_JOB = r'''#!/bin/bash
# args: the arguments of submit_shower.py --merge-job
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
tar -xzf code_merge.tgz
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol:$PWD/analysis/studies/vpol/gen:$PYTHONPATH
python3 analysis/studies/vpol/gen/submit_shower.py --merge-job "$@"
touch merge.done     # the only file returned
'''


def merge(a):
    """Submits the condor job that merges the records tars of production a.name (a.merge_kind: records,
    records_<source>) from EOS (--dest) into merged records <a.name>[_<source>] (or --merge-as) in EOS dir
    --records-eos; --sigma is required (the generator's mean weight is not the cross section on collapsed files)."""
    from utilities.condor import condorSubmit, proxyPath, requirements
    if not a.dest:
        raise SystemExit('--merge reads the tars from EOS: give --dest')
    if not a.sigma:
        raise SystemExit('--merge needs --sigma (pb): the LHE pass\'s sigma_pb')
    suffix = '' if a.merge_kind == 'records' else '_' + a.merge_kind[len('records_'):]
    out = a.merge_as or a.name + suffix
    sizes = subprocess.run(['xrdfs', EOS, 'ls', '-l', a.dest], check=True, capture_output=True, text=True).stdout
    tarBytes = sum(int(l.split()[3]) for l in sizes.splitlines() if l.endswith('_%s.tar' % a.merge_kind))
    logs = os.path.join(a.logs, 'condor', 'merge_' + out)
    os.makedirs(logs, exist_ok=True)
    code = os.path.join(logs, 'code_merge.tgz')
    subprocess.run(['tar', '-czf', code, '-C', os.path.join(ANALYSIS, '..'), '--exclude=__pycache__', 'utilities',
                    'analysis/studies/vpol/gen/submit_shower.py', 'analysis/studies/vpol/gen/submit_templates.py',
                    'analysis/studies/vpol/gen/submit_vpolgen.py', 'analysis/studies/vpol/gen/make_lhe.py'], check=True)
    job = os.path.join(logs, 'merge.sh')
    with open(job, 'w') as f:
        f.write(MERGE_JOB)
    args = [a.dest, a.merge_kind, a.name, out, repr(a.sigma), a.records_eos] + [str(c) for c in a.merge_chunks or []]
    jdl = os.path.join(logs, 'merge.jdl')
    with open(jdl, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job, 'arguments = %s' % ' '.join(args),
            'transfer_input_files = %s' % code, 'x509userproxy = %s' % proxyPath(a.proxy_hours),
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT', 'initialdir = %s' % logs,
            'transfer_output_files = merge.done',
            'request_memory = %d' % (a.memory or 2000), 'request_cpus = 1',
            # unpacked groups plus one merged kind: peaks of 1.26 x the tars (boosted t1P1) and 1.48 x (resolved t1rP*,
            # whose LHE records dominate); condor only samples disk use
            'request_disk = %d' % (2 * tarBytes / 1024 + 1000000),
            requirements(),
            'output = %s/merge.out' % logs, 'error = %s/merge.err' % logs, 'log = %s/merge.log' % logs, 'queue', '']))
    if a.dry_run:
        return print('merge of %s (%.2f GB of tars) into %s/%s_* (dry run): %s' % (a.name, tarBytes / 1e9,
                                                                               a.records_eos, out, jdl))
    print(condorSubmit(jdl))


def local(a):
    """Runs the first job in a.local with the job script, as on a worker."""
    os.makedirs(a.local, exist_ok=True)
    codeTar(os.path.join(a.local, 'code.tgz'))
    with open(os.path.join(a.local, 'job.sh'), 'w') as f:
        f.write(JOB)
    for b in ('vpolgen', 'vpolhepmc', 'vpolrecluster'):
        shutil.copy(os.path.join(a.bin, b), a.local)
    c, p, seed, lhe = jobs(a)[0]
    shutil.copy(lhe, a.local)
    env = dict(os.environ, **environment(a, None))
    with open(os.path.join(a.local, 'job.out'), 'w') as f:
        rc = subprocess.run(['bash', 'job.sh', a.card, str(c), str(p), str(a.parts), str(seed), str(a.nevents),
                             os.path.basename(lhe)], cwd=a.local, env=env, stdout=f, stderr=subprocess.STDOUT).returncode
    print('local job exit code', rc, '; output in', a.local)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--slice':
        return print(slicePart(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])))
    if len(sys.argv) > 1 and sys.argv[1] == '--slice-from':
        return sliceFrom(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    if len(sys.argv) > 1 and sys.argv[1] == '--resume':
        return print(resume(sys.argv[2], sys.argv[3], int(sys.argv[4])))
    if len(sys.argv) > 1 and sys.argv[1] == '--merge-job':
        x = sys.argv[2:]
        return mergeJob(x[0], x[1], x[2], x[3], float(x[4]), x[5], [int(c) for c in x[6:]] or None)
    if len(sys.argv) > 1 and sys.argv[1] == '--herwig-card':
        return print(herwigCard(sys.argv[2]), end='')
    ap = argparse.ArgumentParser()
    ap.add_argument('card', choices=CARDS)
    ap.add_argument('--lhe', nargs='+', default=[])
    ap.add_argument('--name', required=True)
    ap.add_argument('--parts', type=int, default=1)
    ap.add_argument('--nevents', type=int, default=-1, help='events of each chunk used (default all)')
    ap.add_argument('--stamp', action='store_true')
    ap.add_argument('--ptmin', type=float)
    ap.add_argument('--sigma', type=float, help='Herwig: cross section in pb (default: from the stamping pass); with '
                    '--merge: the sigma_pb of the merged meta (collapsed LHE files: sigma_pb of the LHE pass json)')
    ap.add_argument('--partons', action='store_true')
    ap.add_argument('--seed-offset', type=int, default=0, help='added to every seed (a reseed of the same card)')
    ap.add_argument('--seed-replica', type=int, metavar='R',
                    help='Pythia: every event reseeded from its LHE id and replica R (vpolgen --seed-replica); a '
                         'pair showered alike also needs the same job seed (same card, chunk, part, --seed-offset)')
    ap.add_argument('--raw', action='store_true')
    ap.add_argument('--full-log', action='store_true', help='the whole generator log in the job output (Pythia::stat '
                    'with its warning counts; Herwig: also its run logs), not its last 3 lines')
    ap.add_argument('--records', action='store_true')
    ap.add_argument('--no-shower-file', action='store_true', help='with --records and --dest: only the records tars go '
                    'to EOS, not the particle-level file (a job that did not restart, one segment, can regenerate it from its '
                    'seed with the same binaries and LHE file)')
    ap.add_argument('--guard', action='store_true', help='Herwig: HepMC to a file, read also by hepmcTruth.py')
    ap.add_argument('--sources', nargs='+', help='with --records and --raw: records also from raw, raw@STEP, indep')
    ap.add_argument('--bin', default=HERE)
    ap.add_argument('--dest', help='EOS directory (e.g. %s/<name>)' % PILOT_EOS)
    ap.add_argument('--out', help='NFS directory of the outputs (without --dest)')
    ap.add_argument('--logs', default=LOGS)
    ap.add_argument('--memory', type=int)
    ap.add_argument('--chunk-events', type=int, default=CHUNK_EVENTS,
                    help='largest number of events of an LHE chunk, for the memory request with --records')
    ap.add_argument('--proxy-hours', type=int, default=12)
    ap.add_argument('--local')
    ap.add_argument('--merge', dest='merge_kind', metavar='KIND', help='merge the records tars of --name (KIND: records '
                    'or records_<source>) on condor into --records-eos')
    ap.add_argument('--merge-chunks', type=int, nargs='+')
    ap.add_argument('--merge-as')
    ap.add_argument('--records-eos', default=RECORDS_EOS, help='EOS dir of the merged records (default %(default)s, '
                    'read by records.py)')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if a.seed_replica is not None and program(a.card) != 'pythia':
        raise SystemExit('--seed-replica: Pythia cards only')
    sys.path.insert(0, os.path.join(ANALYSIS, '..'))
    if not a.merge_kind and program(a.card) == 'herwig' and not (a.stamp or a.sigma):
        raise SystemExit('Herwig needs the cross section: --sigma <pb> (the LHE pass\'s sigma_pb)')
    if a.local:
        return local(a)
    if a.merge_kind:
        return merge(a)
    if not (a.dest or a.out):
        raise SystemExit('give --dest or --out')
    if a.no_shower_file and not (a.records and a.dest):
        raise SystemExit('--no-shower-file needs --records and --dest')
    submit(a)


if __name__ == '__main__':
    main()
