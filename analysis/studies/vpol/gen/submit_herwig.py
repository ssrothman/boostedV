"""Runs Herwig 7 (default tune, cluster hadronisation) on the LHE chunks of a make_lhe.py sample on LPC HTCondor and
converts its HepMC output (through a FIFO) into the Vpol ntuple with vpolhepmc: the hadronisation-model variation.

Environment: system python3 on an LPC interactive node (jobs source LCG_109). Usage:
    python3 submit_herwig.py <sample> [--dir DIR] [--dry-run]
Inputs: DIR/<sample>/chunks/chunk_<k>.lhe.gz (from submit_vpolgen.py), the cross section from DIR/records/<sample>_meta.json.
Outputs: DIR/ntuples/<sample>_Herwig/<sample>_Herwig_<k>.root; logs in DIR/condor/<sample>_Herwig/.
"""
import argparse
import glob
import json
import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
from utilities.condor import condorSubmit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
JOB = '''#!/bin/bash
# args: chunk output seed sigma_pb
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
chmod +x vpolhepmc
H=$(dirname $(readlink -f $(which Herwig)))/../share/Herwig
ln -sf "$1" events.lhe.gz
Herwig read --repo=$H/HerwigDefaults.rpo -I $H herwigLHE.in > herwig_read.log 2>&1
mkfifo events.hepmc
./vpolhepmc events.hepmc "$2" "$4" &
# Herwig exits with 1 when the LHE file is exhausted (after writing the full HepMC listing)
Herwig run LHE.run -N 100000000 -s "$3" > herwig_run.log 2>&1 || true
wait
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sample')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    chunks = sorted(glob.glob(os.path.join(a.dir, a.sample, 'chunks', '*.lhe.gz')),
                    key=lambda c: int(c.split('_')[-1].split('.')[0]))
    sigma = json.load(open(os.path.join(a.dir, 'records', a.sample + '_meta.json')))['sigma_pb']
    name = a.sample + '_Herwig'
    out, logs = os.path.join(a.dir, 'ntuples', name), os.path.join(a.dir, 'condor', name)
    os.makedirs(out, exist_ok=True)
    os.makedirs(logs, exist_ok=True)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    queue = '\n'.join('%s, %s_%d.root, %d' % (c, name, k, 1000 * (zlib.crc32(name.encode()) % 900) + k + 1)
                      for k, c in enumerate(chunks))
    jdl = os.path.join(logs, 'submit.jdl')
    with open(jdl, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job, 'arguments = $Fnx(chunk) $(out) $(seed) %.6g' % sigma,
            'transfer_input_files = %s, %s, $(chunk)' % (os.path.join(HERE, 'vpolhepmc'), os.path.join(HERE, 'herwigLHE.in')),
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT', 'transfer_output_files = $(out)',
            'transfer_output_remaps = "$(out) = %s/$(out)"' % out,
            'output = %s/$(out).out' % logs, 'error = %s/$(out).err' % logs, 'log = %s/condor.log' % logs,
            'request_memory = 2500', 'request_cpus = 1', '', 'queue chunk, out, seed from (', queue, ')']) + '\n')
    print('%s: %d jobs, jdl %s' % (name, len(chunks), jdl))
    if not a.dry_run:
        print(condorSubmit(jdl))


if __name__ == '__main__':
    main()
