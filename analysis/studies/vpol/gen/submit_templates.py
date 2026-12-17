"""Template production on LPC HTCondor without storing ntuples: each job showers a group of LHE chunks with vpolgen and
makes the slim records on the worker (slim_records.py); only the records come back. --merge concatenates the groups into
the records layout of make_records.py.

Environment: system python3 on an LPC interactive node (jobs: LCG_109 view); --merge: mambaforge dev or LCG_109.
Usage:
    python3 submit_templates.py <sample> [--group N] [--dir DIR] [--dry-run]     # after submit_lhe.py and unpacking
    python3 submit_templates.py <sample> --settings variations/CP5CR2.cmnd --tag CP5CR2   # a Pythia model variation
    python3 submit_templates.py <sample> --herwig --tag Herwig                            # Herwig 7 (needs the merged
                                                                                          # nominal meta for sigma)
    python3 submit_templates.py <sample> [--tag TAG] --merge
    python3 submit_templates.py <sample> --tag NEW --seeds-of <sample>_<OLD> --group <as OLD> [--settings as OLD]
        --kinds pairs     # further record kinds of the events of an earlier production (row-aligned with its _jets)
    python3 submit_templates.py <sample> --tag TAG [--settings ...] --eos [--group 4]   # group archives to EOS
    python3 submit_templates.py <sample> --tag TAG --eos --merge                       # merge on condor, records to EOS
Inputs: DIR/<sample>/Events/<run>/unweighted_events.lhe.gz (split into DIR/<sample>/chunks/, 10000 events each).
Outputs: DIR/templates/<sample>/g<k>_<kind>.npz (kinds: slim_records.py) and g<k>_meta.json; after --merge
DIR/records/<sample>_<kind>.npz and <sample>_meta.json. With --eos: the group archives in EOS_TEMPLATES/<name>/ and the
merged records in EOS_RECORDS (xrootd; the jobs need a grid proxy). Logs: DIR/condor/templates_<name>/.
Seeds depend only on the chunk (seed0 + chunk + 1), so a group whose job hangs or fails can be rerun one chunk per job
with the same seeds (`--group 1 --only <chunks>`) to find the bad chunk; --merge takes whatever group files exist, so a
chunk that hangs every time (a Pythia CR1 event did) is left out and the weights follow the merged event count.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import zipfile
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VPOL = os.path.normpath(os.path.join(HERE, '..'))
ANALYSIS = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ANALYSIS, '..'))
from utilities.condor import condorSubmit, proxyPath  # noqa: E402
from make_lhe import FILTER  # noqa: E402
from submit_vpolgen import lheFile, split  # noqa: E402

OFFSET = 10 ** 7          # event-index offset per group (a group holds far fewer events)
JOB = '''#!/bin/bash
# args: group seed nHadV nLepV mode extra chunks...   (mode: pythia | herwig; extra: settings file or sigma in pb, or -)
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
tar -xzf code.tgz
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol:$PYTHONPATH
chmod +x vpolgen vpolrecluster
[ ! -f vpolhepmc ] || chmod +x vpolhepmc
g=$1; seed=$2; nh=$3; nl=$4; mode=$5; extra=$6; shift 6
roots=""
i=0
for c in "$@"; do
  # the particle-level file of vpolshower.h, then the jet ntuple of the record chain (vpolrecluster)
  if [ "$mode" = herwig ]; then
    H=$(dirname $(readlink -f $(which Herwig)))/../share/Herwig
    rm -f events.lhe.gz events.hepmc
    ln -sf "$c" events.lhe.gz
    Herwig read --repo=$H/HerwigDefaults.rpo -I $H herwigLHE.in > herwig_read_$i.log 2>&1
    mkfifo events.hepmc
    ./vpolhepmc --hepmc events.hepmc --lhe "$c" --out shower_$i.root --sigma "$extra" --seed $((seed + i)) \\
      --settings herwigLHE.in > vpolhepmc_$i.log 2>&1 &
    # Herwig exits with 1 when the LHE file is exhausted (after writing the full HepMC listing)
    Herwig run LHE.run -N 100000000 -s $((seed + i)) > herwig_run_$i.log 2>&1 || true
    wait
  elif [ "$extra" = - ]; then
    ./vpolgen --lhe "$c" --out shower_$i.root --seed $((seed + i)) --nhad $nh --nlep $nl --settings legacy.cmnd \\
      > vpolgen_$i.log 2>&1
  else
    ./vpolgen --lhe "$c" --out shower_$i.root --seed $((seed + i)) --nhad $nh --nlep $nl --settings legacy.cmnd \\
      --settings "$extra" > vpolgen_$i.log 2>&1
  fi
  ./vpolrecluster --in shower_$i.root --out nt_$i.root > vpolrecluster_$i.log 2>&1
  rm shower_$i.root
  roots="$roots nt_$i.root"
  i=$((i+1))
done
python3 analysis/studies/vpol/slim_records.py g$g $((g * %d)) --lhe "$@" --ntuples $roots ${KINDS:+--kinds $KINDS}
tar -cf g$g.tar g${g}_*.npz g${g}_meta.json
if [ -n "$DEST" ]; then xrdcp -f -s g$g.tar "$DEST/g$g.tar"; rm g$g.tar; touch g$g.tar; fi
''' % OFFSET
EOS = 'root://cmseos.fnal.gov/'
EOS_TEMPLATES = '/store/user/srothman/vpoltemplates'     # group archives of --eos productions
EOS_RECORDS = '/store/user/srothman/vpolrecords'         # merged records (read by notes/<AN>/scripts/submit_an.py)
MERGE_JOB = '''#!/bin/bash
# args: name   (merges the group archives on EOS into records on EOS)
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
tar -xzf code_merge.tgz
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol:$PWD/analysis/studies/vpol/gen:$PYTHONPATH
mkdir -p groups records
for f in $(xrdfs %s ls %s/$1 | grep '/g[0-9]*\.tar$'); do xrdcp -s %s$f groups/; done
for t in groups/*.tar; do tar -xf $t -C groups; done
python3 analysis/studies/vpol/gen/submit_templates.py $1 --merge-local groups records
for f in records/*; do xrdcp -f -s $f %s%s/$(basename $f); done
''' % (EOS, EOS_TEMPLATES, EOS, EOS, EOS_RECORDS)


def submit(a):
    d = os.path.join(a.dir, a.sample)
    cdir = os.path.join(d, 'chunks')
    chunks = sorted(glob.glob(os.path.join(cdir, '*.lhe.gz')), key=lambda c: int(c.split('_')[-1].split('.')[0])) \
        if os.path.isdir(cdir) else split(lheFile(d), cdir, 10000)
    groups = [chunks[i:i + a.group] for i in range(0, len(chunks), a.group)]
    name = a.sample + ('_' + a.tag if a.tag else '')
    logs = os.path.join(a.dir, 'condor', 'templates_' + name)
    out = os.path.join(a.dir, 'templates', name)
    os.makedirs(logs, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    code = os.path.join(logs, 'code.tgz')
    subprocess.run(['tar', '-czf', code, '-C', os.path.join(ANALYSIS, '..'), '--exclude=__pycache__', 'analysis/bvana',
                    'analysis/studies/vpol/vpolio.py', 'analysis/studies/vpol/make_variants.py',
                    'analysis/studies/vpol/lheTruth.py', 'analysis/studies/vpol/slim_records.py',
                    'analysis/studies/vpol/eventRecords.py'], check=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    nHad, nLep = FILTER.get(a.sample, (-1, -1))
    seed0 = 1000 * (zlib.crc32((a.seeds_of or name).encode()) % 900)
    mode = 'herwig' if a.herwig else 'pythia'
    if a.herwig:
        extra = '%.6g' % (a.sigma or json.load(open(os.path.join(a.dir, 'records', a.sample + '_meta.json')))['sigma_pb'])
        herwigIn = os.path.join(HERE, 'herwigLHE.in')
        if a.settings:          # a Herwig variation: the snippet is read before the run is saved
            herwigIn = os.path.join(logs, 'herwigLHE.in')
            base = open(os.path.join(HERE, 'herwigLHE.in')).read()
            anchor = 'cd /Herwig/Generators\n'
            if base.count(anchor) != 1:
                raise SystemExit('herwigLHE.in: expected one "%s"' % anchor.strip())
            with open(herwigIn, 'w') as f:
                f.write(base.replace(anchor, open(a.settings).read() + anchor))
        inputs = [os.path.join(HERE, 'vpolhepmc'), herwigIn]
    elif a.settings:
        extra = os.path.basename(a.settings)
        inputs = [os.path.abspath(a.settings)]
    else:
        extra, inputs = '-', []
    env, variables = [], []
    if a.kinds:
        variables.append('KINDS=' + ','.join(a.kinds))
    if a.eos:
        subprocess.run(['xrdfs', EOS, 'mkdir', '-p', '%s/%s' % (EOS_TEMPLATES, name)], check=True)
        variables.append('DEST=%s%s/%s' % (EOS, EOS_TEMPLATES, name))
        env = ['x509userproxy = %s' % proxyPath(24)]
    if variables:
        env.append('environment = "%s"' % ' '.join(variables))
    for g, grp in enumerate(groups):
        if a.only is not None and g not in a.only:
            continue
        jdl = os.path.join(logs, 'submit_g%d.jdl' % g)
        with open(jdl, 'w') as f:
            f.write('\n'.join([
                'universe = vanilla', 'executable = %s' % job,
                'arguments = %d %d %d %d %s %s %s' % (g, seed0 + g * a.group + 1, nHad, nLep, mode, extra,
                                                      ' '.join(os.path.basename(c) for c in grp)),
                'transfer_input_files = %s' % ', '.join([os.path.join(HERE, x) for x in (
                    'vpolgen', 'vpolrecluster', 'cards/legacy.cmnd')] + [code] + inputs + grp),
                'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
                'transfer_output_files = g%d.tar' % g, 'transfer_output_remaps = "g%d.tar = %s/g%d.tar"' % (g, out, g),
                'request_memory = %d' % (2000 if a.herwig else 6000), 'request_cpus = 1', 'request_disk = %d' % (3000000 if a.herwig else 8000000),
                'output = %s/g%d.out' % (logs, g), 'error = %s/g%d.err' % (logs, g), 'log = %s/condor.log' % logs]
                + env + ['queue', '']))
        if not a.dry_run:
            condorSubmit(jdl)
    print('%s: %d chunks in %d jobs%s; outputs in %s' % (name, len(chunks), len(groups),
                                                         ' (dry run)' if a.dry_run else '', out))


def mergeDir(out, rec, consume=False):
    """Concatenates the group outputs g<k>_<kind>.npz in `out` into <rec>_<kind>.npz (the format of
    np.savez_compressed, written one column at a time, so memory holds one merged column) and <rec>_meta.json;
    consume: each kind's group files are deleted once its merged file is written (disk holds about one copy)."""
    metas = sorted(glob.glob(os.path.join(out, 'g*_meta.json')), key=lambda p: int(os.path.basename(p)[1:].split('_')[0]))
    groups = [os.path.basename(p).split('_')[0] for p in metas]
    kinds = sorted({os.path.basename(p)[len(groups[0]) + 1:-4] for p in glob.glob(os.path.join(out, groups[0] + '_*.npz'))})
    for kind in kinds:
        paths = [os.path.join(out, '%s_%s.npz' % (g, kind)) for g in groups]
        parts = [np.load(p) for p in paths]
        keys = sorted(set.intersection(*(set(p.files) for p in parts)))
        with zipfile.ZipFile('%s_%s.npz' % (rec, kind), 'w', zipfile.ZIP_DEFLATED, allowZip64=True) as z:
            for k in keys:
                with z.open(k + '.npy', 'w', force_zip64=True) as f:
                    np.lib.format.write_array(f, np.concatenate([p[k] for p in parts]), allow_pickle=False)
        for p in parts:
            p.close()
        if consume:
            for p in paths:
                os.remove(p)
    m = [json.load(open(p)) for p in metas]
    n = sum(x['nEvents'] for x in m)
    meta = {'files': sum(x['files'] for x in m), 'nEvents': n, 'weightSum': sum(x['weightSum'] for x in m),
            'sigma_pb': sum(x['sigma_pb'] * x['nEvents'] for x in m) / n, 'psWeightNames': m[0]['psWeightNames'],
            'groups': len(m)}
    if all(x.get('eventWeights') for x in m):
        meta['eventWeights'] = True
    with open(rec + '_meta.json', 'w') as f:
        json.dump(meta, f, indent=1)
    print('%s: %d groups, %d events, kinds %s' % (rec, len(m), n, ', '.join(kinds)))


def merge(a):
    name = a.sample + ('_' + a.tag if a.tag else '')
    if a.eos:
        logs = os.path.join(a.dir, 'condor', 'templates_' + name)
        code = os.path.join(logs, 'code_merge.tgz')
        subprocess.run(['tar', '-czf', code, '-C', os.path.join(ANALYSIS, '..'), '--exclude=__pycache__',
                        'analysis/studies/vpol/gen/submit_templates.py', 'analysis/studies/vpol/gen/submit_vpolgen.py',
                        'analysis/studies/vpol/gen/make_lhe.py', 'utilities'], check=True)
        job = os.path.join(logs, 'merge.sh')
        with open(job, 'w') as f:
            f.write(MERGE_JOB)
        jdl = os.path.join(logs, 'merge.jdl')
        with open(jdl, 'w') as f:
            f.write('\n'.join([
                'universe = vanilla', 'executable = %s' % job, 'arguments = %s' % name,
                'transfer_input_files = %s' % code, 'x509userproxy = %s' % proxyPath(6),
                'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
                'request_memory = 6000', 'request_cpus = 1', 'request_disk = 15000000',
                'output = %s/merge.out' % logs, 'error = %s/merge.err' % logs, 'log = %s/merge.log' % logs, 'queue', '']))
        print(condorSubmit(jdl))
        return
    out = os.path.join(a.dir, 'templates', name)
    for t in sorted(glob.glob(os.path.join(out, 'g*.tar'))):
        subprocess.run(['tar', '-xf', t, '-C', out], check=True)
    mergeDir(out, os.path.join(a.dir, 'records', name))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sample')
    ap.add_argument('--group', type=int, default=2, help='LHE chunks (10000 events each) per job')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--merge', action='store_true')
    ap.add_argument('--settings', help='Pythia settings file of a model variation (with --tag)')
    ap.add_argument('--herwig', action='store_true', help='shower with Herwig 7 (herwigLHE.in, vpolhepmc; with --tag)')
    ap.add_argument('--tag', help='name of the variation: outputs <sample>_<tag>')
    ap.add_argument('--eos', action='store_true', help='group archives to EOS (%s/<name>); with --merge, merge on '
                    'condor into %s' % (EOS_TEMPLATES, EOS_RECORDS))
    ap.add_argument('--sigma', type=float, help='Herwig: cross section in pb (default: the nominal meta on NFS)')
    ap.add_argument('--only', type=int, nargs='+', help='submit only these groups (resubmission)')
    ap.add_argument('--seeds-of', metavar='NAME', help='use the seeds of the production NAME (<sample>[_<tag>]): '
                    'with its settings and --group, the same events')
    ap.add_argument('--kinds', nargs='+', help='keep only these record kinds (slim_records.py --kinds)')
    ap.add_argument('--merge-local', nargs=2, metavar=('GROUPDIR', 'OUTDIR'), help=argparse.SUPPRESS)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if a.merge_local:
        name = a.sample
        return mergeDir(a.merge_local[0], os.path.join(a.merge_local[1], name))
    if (a.settings or a.herwig) and not a.tag:
        raise SystemExit('a variation needs --tag')
    (merge if a.merge else submit)(a)


if __name__ == '__main__':
    main()
