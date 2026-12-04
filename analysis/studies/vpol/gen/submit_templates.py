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
Inputs: DIR/<sample>/Events/<run>/unweighted_events.lhe.gz (split into DIR/<sample>/chunks/, 10000 events each).
Outputs: DIR/templates/<sample>/g<k>_{jets,variants,tt,lhe}.npz and g<k>_meta.json; after --merge
DIR/records/<sample>_{jets,variants,tt,lhe}.npz and <sample>_meta.json. Logs: DIR/condor/templates_<sample>/.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VPOL = os.path.normpath(os.path.join(HERE, '..'))
ANALYSIS = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ANALYSIS, '..'))
from utilities.condor import condorSubmit  # noqa: E402
from make_lhe import FILTER  # noqa: E402
from submit_vpolgen import lheFile, split  # noqa: E402

OFFSET = 10 ** 7          # event-index offset per group (a group holds far fewer events)
JOB = '''#!/bin/bash
# args: group seed nHadV nLepV mode extra chunks...   (mode: pythia | herwig; extra: settings file or sigma in pb, or -)
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
tar -xzf code.tgz
export PYTHONPATH=$PWD/analysis:$PWD/analysis/studies/vpol:$PYTHONPATH
chmod +x vpolgen
[ ! -f vpolhepmc ] || chmod +x vpolhepmc
g=$1; seed=$2; nh=$3; nl=$4; mode=$5; extra=$6; shift 6
roots=""
i=0
for c in "$@"; do
  if [ "$mode" = herwig ]; then
    H=$(dirname $(readlink -f $(which Herwig)))/../share/Herwig
    rm -f events.lhe.gz events.hepmc
    ln -sf "$c" events.lhe.gz
    Herwig read --repo=$H/HerwigDefaults.rpo -I $H herwigLHE.in > herwig_read_$i.log 2>&1
    mkfifo events.hepmc
    ./vpolhepmc events.hepmc nt_$i.root "$extra" > vpolhepmc_$i.log 2>&1 &
    # Herwig exits with 1 when the LHE file is exhausted (after writing the full HepMC listing)
    Herwig run LHE.run -N 100000000 -s $((seed + i)) > herwig_run_$i.log 2>&1 || true
    wait
  elif [ "$extra" = - ]; then
    ./vpolgen "$c" nt_$i.root -1 $((seed + i)) $nh $nl > vpolgen_$i.log 2>&1
  else
    ./vpolgen "$c" nt_$i.root -1 $((seed + i)) $nh $nl "$extra" > vpolgen_$i.log 2>&1
  fi
  roots="$roots nt_$i.root"
  i=$((i+1))
done
python3 analysis/studies/vpol/slim_records.py g$g $((g * %d)) --lhe "$@" --ntuples $roots
tar -cf g$g.tar g${g}_*.npz g${g}_meta.json
''' % OFFSET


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
                    'analysis/studies/vpol/lheTruth.py', 'analysis/studies/vpol/slim_records.py'], check=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    nHad, nLep = FILTER.get(a.sample, (-1, -1))
    seed0 = 1000 * (zlib.crc32(name.encode()) % 900)
    mode = 'herwig' if a.herwig else 'pythia'
    if a.herwig:
        extra = '%.6g' % json.load(open(os.path.join(a.dir, 'records', a.sample + '_meta.json')))['sigma_pb']
        inputs = [os.path.join(HERE, 'vpolhepmc'), os.path.join(HERE, 'herwigLHE.in')]
    elif a.settings:
        extra = os.path.basename(a.settings)
        inputs = [os.path.abspath(a.settings)]
    else:
        extra, inputs = '-', []
    for g, grp in enumerate(groups):
        jdl = os.path.join(logs, 'submit_g%d.jdl' % g)
        with open(jdl, 'w') as f:
            f.write('\n'.join([
                'universe = vanilla', 'executable = %s' % job,
                'arguments = %d %d %d %d %s %s %s' % (g, seed0 + g * a.group + 1, nHad, nLep, mode, extra,
                                                      ' '.join(os.path.basename(c) for c in grp)),
                'transfer_input_files = %s' % ', '.join([os.path.join(HERE, 'vpolgen'), code] + inputs + grp),
                'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
                'transfer_output_files = g%d.tar' % g, 'transfer_output_remaps = "g%d.tar = %s/g%d.tar"' % (g, out, g),
                'request_memory = %d' % (6000 if a.herwig else 4000), 'request_cpus = 1', 'request_disk = 8000000',
                'output = %s/g%d.out' % (logs, g), 'error = %s/g%d.err' % (logs, g), 'log = %s/condor.log' % logs,
                'queue', '']))
        if not a.dry_run:
            condorSubmit(jdl)
    print('%s: %d chunks in %d jobs%s; outputs in %s' % (name, len(chunks), len(groups),
                                                         ' (dry run)' if a.dry_run else '', out))


def merge(a):
    name = a.sample + ('_' + a.tag if a.tag else '')
    out = os.path.join(a.dir, 'templates', name)
    for t in sorted(glob.glob(os.path.join(out, 'g*.tar'))):
        subprocess.run(['tar', '-xf', t, '-C', out], check=True)
    metas = sorted(glob.glob(os.path.join(out, 'g*_meta.json')), key=lambda p: int(os.path.basename(p)[1:].split('_')[0]))
    groups = [os.path.basename(p).split('_')[0] for p in metas]
    rec = os.path.join(a.dir, 'records', name)
    for kind in ('jets', 'variants', 'tt', 'lhe'):
        parts = [dict(np.load(os.path.join(out, '%s_%s.npz' % (g, kind)))) for g in groups]
        keys = set.intersection(*(set(p) for p in parts))
        np.savez_compressed('%s_%s.npz' % (rec, kind), **{k: np.concatenate([p[k] for p in parts]) for k in keys})
    m = [json.load(open(p)) for p in metas]
    n = sum(x['nEvents'] for x in m)
    meta = {'files': sum(x['files'] for x in m), 'nEvents': n, 'weightSum': sum(x['weightSum'] for x in m),
            'sigma_pb': sum(x['sigma_pb'] * x['nEvents'] for x in m) / n, 'psWeightNames': m[0]['psWeightNames'],
            'groups': len(m)}
    with open(rec + '_meta.json', 'w') as f:
        json.dump(meta, f, indent=1)
    print('%s: %d groups, %d events -> %s_*.npz' % (name, len(m), n, rec))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sample')
    ap.add_argument('--group', type=int, default=2, help='LHE chunks (10000 events each) per job')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--merge', action='store_true')
    ap.add_argument('--settings', help='Pythia settings file of a model variation (with --tag)')
    ap.add_argument('--herwig', action='store_true', help='shower with Herwig 7 (herwigLHE.in, vpolhepmc; with --tag)')
    ap.add_argument('--tag', help='name of the variation: outputs <sample>_<tag>')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if (a.settings or a.herwig) and not a.tag:
        raise SystemExit('a variation needs --tag')
    (merge if a.merge else submit)(a)


if __name__ == '__main__':
    main()
