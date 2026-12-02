"""Runs vpolgen on LPC HTCondor over the LHE of make_lhe.py samples, in chunks of --chunk events.

Environment: system python3 on an LPC interactive node (the jobs source the LCG_109 view). Usage:
    python3 submit_vpolgen.py <sample> [<sample> ...] [--dir DIR] [--chunk N] [--dry-run]
Splits DIR/<sample>/Events/<last decayed run>/unweighted_events.lhe.gz into DIR/<sample>/chunks/chunk_<k>.lhe.gz;
outputs DIR/ntuples/<sample>/<sample>_<k>.root (transferred back by condor). Logs in DIR/condor/<sample>/.
"""
import argparse
import glob
import gzip
import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
from utilities.condor import condorSubmit  # noqa: E402
from make_lhe import FILTER  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

JOB = '''#!/bin/bash
# args: chunk output seed nHadV nLepV
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
chmod +x vpolgen
./vpolgen "$1" "$2" -1 "$3" "$4" "$5"
'''


def lheFile(d):
    runs = sorted(glob.glob(os.path.join(d, 'Events', 'run_*', 'unweighted_events.lhe.gz')))
    decayed = [r for r in runs if '_decayed_' in r]
    if not (decayed or runs):
        raise SystemExit('no LHE in ' + d)
    return (decayed or runs)[-1]


def split(lhe, outDir, chunk):
    """Writes chunk files of at most `chunk` events, each with the full LHE header; returns their paths."""
    os.makedirs(outDir, exist_ok=True)
    header, paths, buf, n = [], [], [], 0
    inEvents = False

    def flush():
        p = os.path.join(outDir, 'chunk_%d.lhe.gz' % len(paths))
        with gzip.open(p, 'wt') as f:
            f.writelines(header)
            f.writelines(buf)
            f.write('</LesHouchesEvents>\n')
        paths.append(p)

    with gzip.open(lhe, 'rt') as f:
        for line in f:
            if line.startswith('<event'):
                inEvents = True
            if not inEvents:
                header.append(line)
                continue
            if line.startswith('</LesHouchesEvents'):
                break
            buf.append(line)
            if line.startswith('</event'):
                n += 1
                if n % chunk == 0:
                    flush()
                    buf = []
    if buf:
        flush()
    return paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('samples', nargs='+')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    ap.add_argument('--chunk', type=int, default=10000)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    exe = os.path.join(HERE, 'vpolgen')
    if not os.path.exists(exe):
        raise SystemExit('build vpolgen first (build.sh)')
    for s in a.samples:
        d = os.path.join(a.dir, s)
        chunks = split(lheFile(d), os.path.join(d, 'chunks'), a.chunk)
        out = os.path.join(a.dir, 'ntuples', s)
        logs = os.path.join(a.dir, 'condor', s)
        os.makedirs(out, exist_ok=True)
        os.makedirs(logs, exist_ok=True)
        job = os.path.join(logs, 'job.sh')
        with open(job, 'w') as f:
            f.write(JOB)
        nHad, nLep = FILTER.get(s, (-1, -1))
        queue = '\n'.join('%s, %s_%d.root, %d' % (c, s, k, 1000 * (zlib.crc32(s.encode()) % 900) + k + 1)
                          for k, c in enumerate(chunks))
        jdl = os.path.join(logs, 'submit.jdl')
        with open(jdl, 'w') as f:
            f.write('\n'.join([
                'universe = vanilla', 'executable = %s' % job,
                'arguments = $Fnx(chunk) $(out) $(seed) %d %d' % (nHad, nLep),
                'transfer_input_files = %s, $(chunk)' % exe, 'should_transfer_files = YES',
                'when_to_transfer_output = ON_EXIT', 'transfer_output_files = $(out)',
                'transfer_output_remaps = "$(out) = %s/$(out)"' % out,
                'output = %s/$(out).out' % logs, 'error = %s/$(out).err' % logs, 'log = %s/condor.log' % logs,
                'request_memory = 2000', 'request_cpus = 1', '',
                'queue chunk, out, seed from (', queue, ')']) + '\n')
        print('%s: %d jobs, filter nHadV=%d nLepV=%d, jdl %s' % (s, len(chunks), nHad, nLep, jdl))
        if not a.dry_run:
            print(condorSubmit(jdl))


if __name__ == '__main__':
    main()
