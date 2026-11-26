#!/usr/bin/env python3
"""jetStudy.py (default), bkgStudy.py (--study bkg) or e2cStudy.py (--study e2c) on LPC HTCondor: one job per K NANO files of a merged production sample, run in the cvmfs coffea container, then a local
collect step that sums the counts and concatenates the resolution columns per sample.

  python3 jetStudyCondor.py submit -n NAME --tag TAG [--study jet|bkg|e2c] [--samples S ...] [--files-per-job 10] [--memory 3000] [--dryrun]
  python3 jetStudyCondor.py status work/NAME
  python3 jetStudyCondor.py resubmit work/NAME [--memory MB]
  python3 jetStudyCondor.py collect work/NAME [--allow-missing] [--out DIR]

Input: simulation/production/work/<TAG>/<sample>/merged/sample.json (the NANO file list and the Runs-tree sums). Output per sample in
DIR (default work/step3_results; work/step4_results for bkg): jet: <sample>_counts.npz (sums), <sample>_cols.npz (columns), <sample>_variants.json; bkg: <sample>_cols.npz,
<sample>_meta.json (counts summed); both: <sample>_sample.json. e2c (e2cStudy.py, default DIR work/step7_results): <sample>.npz (histograms summed),
<sample>_meta.json.
"""
import argparse
import json
import os
import subprocess
import sys
import tarfile

import numpy as np

ANALYSIS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ANALYSIS)
from condor import IMAGE, WORK, codeState, condorCommand, jobStates, load, parseSubmit, proxyPath, removeFromQueue  # noqa: E402

# study -> (script, files it needs besides bvana, output stems of the job)
STUDIES = {'jet': ('jetStudy.py', ('jetStudy.py',), ('counts.npz', 'cols.npz', 'variants.json')),
           'bkg': ('bkgStudy.py', ('bkgStudy.py', 'jetStudy.py'), ('cols.npz', 'meta.json')),
           'e2c': ('e2cStudy.py', ('e2cStudy.py', 'bkgStudy.py', 'jetStudy.py'), ('.npz', '_meta.json'))}
NEEDS_EXT = {'e2c'}   # studies that call the compiled EEC module bvana/_ext (built for the container by build_eecs_py.sh)


def mergeMeta(a, b):
    """Sum of two bkgStudy meta dicts: the numeric entries (and lists of them) add, the descriptive ones must agree."""
    out = {}
    for k, v in a.items():
        if isinstance(v, list) and v and isinstance(v[0], (int, float)):
            out[k] = [x + y for x, y in zip(v, b[k])]
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            out[k] = v + b[k]
        else:
            if k != 'sample' and v != b[k]:
                raise ValueError('meta %s differs between jobs' % k)
            out[k] = v
    return out


PRODUCTION = os.path.join(os.path.dirname(ANALYSIS), 'simulation', 'production', 'work')

JOB_SH = """#!/bin/bash
# Condor job of jetStudyCondor.py, run in the coffea container. Arg: job index.
set -e
echo "job $1 on $(hostname) at $(date)"
tar -xzf analysis.tgz
python3 jetStudyCondor.py job job_$1.json out_$1.tgz
echo "done at $(date)"
"""


def jdl(workDir, proxy, memory):
    d = workDir
    return '\n'.join([
        'universe = vanilla', 'executable = %s/inputs/job.sh' % d, 'arguments = $(idx)', '+ApptainerImage = "%s"' % IMAGE,
        'transfer_input_files = %s/inputs/analysis.tgz, %s/inputs/job_$(idx).json' % (d, d),
        'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT', 'transfer_output_files = out_$(idx).tgz',
        'transfer_output_remaps = "out_$(idx).tgz = %s/parts/out_$(idx).tgz"' % d, 'x509userproxy = %s' % proxy,
        'request_cpus = 1', 'request_memory = %d' % memory, 'output = %s/logs/job_$(idx)_$(Cluster).out' % d,
        'error = %s/logs/job_$(idx)_$(Cluster).err' % d, 'log = %s/logs/condor.log' % d, 'queue idx from %s/inputs/queue.txt' % d, ''])


def runJob(jobFile, outTgz):
    job = json.load(open(jobFile))
    local = []
    for i, url in enumerate(job['files']):
        dst = 'in_%d.root' % i
        subprocess.run(['xrdcp', '-s', '-f', url, dst], check=True)
        local.append(dst)
    script, _, outs = STUDIES[job.get('study', 'jet')]
    subprocess.run([sys.executable, script, '--sample', job['sample'], '--out', 'res'] + local, check=True)
    with tarfile.open(outTgz, 'w:gz') as tar:
        for s in outs:
            tar.add('res' + (s if s.startswith(('.', '_')) else '_' + s), arcname=s.lstrip('_.') if s.startswith(('.', '_')) else s)


def queue(workDir, state, jobs, dryrun):
    with open(os.path.join(workDir, 'inputs', 'queue.txt'), 'w') as f:
        f.write(''.join('%d\n' % j for j in jobs))
    with open(os.path.join(workDir, 'submit.jdl'), 'w') as f:
        f.write(jdl(workDir, state['proxy'], state['memory']))
    if not dryrun:
        c = parseSubmit(condorCommand('condor_submit', os.path.join(workDir, 'submit.jdl')))
        c['jobs'] = list(jobs)
        state['clusters'].append(c)
    with open(os.path.join(workDir, 'state.json'), 'w') as f:
        json.dump(state, f, indent=1)


def submit(args):
    workDir = os.path.join(WORK, args.name)
    if os.path.exists(workDir):
        raise SystemExit('%s exists; pick another -n' % workDir)
    base = os.path.join(PRODUCTION, args.tag)
    samples = args.samples or sorted(d for d in os.listdir(base) if os.path.exists(os.path.join(base, d, 'merged', 'sample.json')))
    for sub in ('inputs', 'parts', 'logs'):
        os.makedirs(os.path.join(workDir, sub))
    jobs = []
    for s in samples:
        info = json.load(open(os.path.join(base, s, 'merged', 'sample.json')))
        files = info['nanoFiles']
        for i in range(0, len(files), args.files_per_job):
            jobs.append({'sample': s, 'files': files[i:i + args.files_per_job], 'study': args.study})
    for k, j in enumerate(jobs):
        json.dump(j, open(os.path.join(workDir, 'inputs', 'job_%d.json' % k), 'w'))
    keepExt = args.study in NEEDS_EXT
    skip = lambda info: None if '__pycache__' in info.name or ('/_ext' in info.name and not keepExt) else info
    with tarfile.open(os.path.join(workDir, 'inputs', 'analysis.tgz'), 'w:gz') as tar:
        for p in ('bvana', 'jetStudyCondor.py', 'condor.py') + STUDIES[args.study][1]:
            tar.add(os.path.join(ANALYSIS, p), arcname=p, filter=skip)
        tar.add(os.path.join(os.path.dirname(ANALYSIS), 'simulation', 'production', 'condorBackend.py'), arcname='condorBackend.py')
    sh = os.path.join(workDir, 'inputs', 'job.sh')
    open(sh, 'w').write(JOB_SH)
    os.chmod(sh, 0o755)
    state = {'tag': args.tag, 'study': args.study, 'samples': samples, 'nJobs': len(jobs), 'memory': args.memory, 'proxy': proxyPath(), 'image': IMAGE,
             'code': codeState(), 'clusters': []}
    queue(workDir, state, range(len(jobs)), args.dryrun)
    print('%s: %d jobs %s' % (workDir, len(jobs), '(dry run)' if args.dryrun else 'submitted'))


def collect(workDir, allowMissing, outDir):
    state = load(workDir)
    study = state.get('study', 'jet')
    outDir = outDir or os.path.join(WORK, {'jet': 'step3_results', 'bkg': 'step4_results', 'e2c': 'step7_results'}[study])
    st = jobStates(workDir, state, 'out_%d.tgz')
    missing = [j for j, s in st.items() if s != 'complete']
    if missing and not allowMissing:
        raise SystemExit('jobs not complete: %s' % ' '.join(map(str, missing)))
    os.makedirs(outDir, exist_ok=True)
    acc, cols, meta = {}, {}, {}
    for j in range(state['nJobs']):
        if j in missing:
            continue
        s = json.load(open(os.path.join(workDir, 'inputs', 'job_%d.json' % j)))['sample']
        with tarfile.open(os.path.join(workDir, 'parts', 'out_%d.tgz' % j)) as tar:
            tar.extractall(os.path.join(workDir, 'tmp'), filter='data')
        d = os.path.join(workDir, 'tmp')
        if study == 'e2c':
            z = np.load(os.path.join(d, 'npz'))
            a = acc.setdefault(s, {})
            for k in z.files:
                a[k] = z[k] if k not in a else (a[k] if k.endswith('Edges') else a[k] + z[k])
            m = json.load(open(os.path.join(d, 'meta.json')))
            meta[s] = mergeMeta(meta[s], m) if s in meta else m
            continue
        z = np.load(os.path.join(d, 'cols.npz'))
        for k in z.files:
            cols.setdefault(s, {}).setdefault(k, []).append(z[k])
        if study == 'jet':
            c = np.load(os.path.join(d, 'counts.npz'))
            a = acc.setdefault(s, {})
            for k in c.files:
                a[k] = a[k] + c[k] if k in a else c[k]
            meta[s] = json.load(open(os.path.join(d, 'variants.json')))
        else:
            m = json.load(open(os.path.join(d, 'meta.json')))
            meta[s] = mergeMeta(meta[s], m) if s in meta else m
    for s in meta:
        if study == 'e2c':
            np.savez_compressed(os.path.join(outDir, s + '.npz'), **acc[s])
            json.dump(meta[s], open(os.path.join(outDir, s + '_meta.json'), 'w'))
            print('%s: %d events read' % (s, meta[s]['nread']))
            continue
        cs = cols.get(s, {})
        np.savez_compressed(os.path.join(outDir, s + '_cols.npz'), **{k: np.concatenate(v) for k, v in cs.items()})
        if study == 'jet':
            np.savez_compressed(os.path.join(outDir, s + '_counts.npz'), **acc[s])
            json.dump(meta[s], open(os.path.join(outDir, s + '_variants.json'), 'w'))
        else:
            json.dump(meta[s], open(os.path.join(outDir, s + '_meta.json'), 'w'))
        info = json.load(open(os.path.join(PRODUCTION, state['tag'], s, 'merged', 'sample.json')))
        json.dump({k: info[k] for k in ('sample', 'tag', 'genEventCount', 'genEventSumw', 'genEventSumw2', 'eventsWritten', 'missing')},
                  open(os.path.join(outDir, s + '_sample.json'), 'w'))
        print('%s: %d events read' % (s, int(acc[s]['meta|nread'][0]) if study == 'jet' else meta[s]['nread']))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('submit')
    s.add_argument('-n', '--name', required=True)
    s.add_argument('--tag', required=True)
    s.add_argument('--study', choices=sorted(STUDIES), default='jet')
    s.add_argument('--samples', nargs='*')
    s.add_argument('--files-per-job', type=int, default=10)
    s.add_argument('--memory', type=int, default=3000)
    s.add_argument('--dryrun', action='store_true')
    for c in ('status', 'resubmit', 'collect'):
        p = sub.add_parser(c)
        p.add_argument('workdir')
        if c == 'resubmit':
            p.add_argument('--memory', type=int)
        if c == 'collect':
            p.add_argument('--allow-missing', action='store_true')
            p.add_argument('--out', default=None, help='default work/step3_results (jet) or work/step4_results (bkg)')
    j = sub.add_parser('job')
    j.add_argument('jobfile')
    j.add_argument('out')
    a = ap.parse_args()
    if a.cmd == 'submit':
        submit(a)
    elif a.cmd == 'job':
        runJob(a.jobfile, a.out)
    elif a.cmd == 'status':
        st = jobStates(a.workdir, load(a.workdir), 'out_%d.tgz')
        counts = {}
        for v in st.values():
            counts[v] = counts.get(v, 0) + 1
        print(', '.join('%s %d' % kv for kv in sorted(counts.items())))
        bad = sorted(j for j, v in st.items() if v == 'failed')
        if bad:
            print('failed jobs:', ' '.join(map(str, bad)))
    elif a.cmd == 'resubmit':
        state = load(a.workdir)
        jobs = sorted(j for j, v in jobStates(a.workdir, state, 'out_%d.tgz').items() if v in ('failed', 'unsubmitted'))
        if a.memory:
            state['memory'] = a.memory
        removeFromQueue(state, jobs)
        if jobs:
            queue(a.workdir, state, jobs, False)
        print('resubmitted %d jobs' % len(jobs))
    else:
        collect(a.workdir, a.allow_missing, a.out)


if __name__ == '__main__':
    main()
