#!/usr/bin/env python3
"""LPC HTCondor for the analysis. One work directory per submission, work/<name>/: inputs/ (code snapshot, per-job JSON,
job script, queue), parts/ (one output per job), logs/, state.json. Every job runs in the cvmfs coffea container. Kinds:
  run    run.py over a fileset, K files per job (python3 run.py CONFIG ... --backend condor); collect accumulates the
         part_<i>.coffea into the -o path given at submission
  study  studies/jetSelectionStudy.py (--study jet) or bkgRejectionStudy.py (bkg), K NANO files per job of a merged
         production; collect sums the counts and concatenates the columns per sample
  scan   studies/sensitivityScan.py, one job per (tagger pair or signal, observable) of a scan file; collect writes
         <outBase>/<scan>/ as a local run would (scan.md, scan.json, run.log)

  python3 condor.py study -n NAME --tag TAG [--study jet|bkg] [--samples S ...] [--files-per-job 10] [--memory 3000] [--dryrun]
  python3 condor.py scan SCANS.yaml -n NAME [--memory 12000] [--dryrun]
  python3 condor.py status   work/NAME
  python3 condor.py resubmit work/NAME [--memory MB] [--chunksize N] [--dryrun]   jobs that ended without an output
  python3 condor.py collect  work/NAME [--allow-missing] [--out DIR]

study output per sample in DIR (default work/step3_results; work/step4_results for bkg): jet: <sample>_counts.npz,
<sample>_cols.npz, <sample>_variants.json; bkg: <sample>_cols.npz, <sample>_meta.json; both: <sample>_sample.json.
SCANS.yaml: {outBase: dir relative to the file, tables: {key: xrootd URL}, scans: {name: {tables: key, args:
[sensitivityScan.py options], split: {taggers: [...] | signals: [...], obs: [...]}}}}; a job runs args + --taggers T
(or --signals S) + --obs O.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tarfile
import time

ANALYSIS = os.path.dirname(os.path.abspath(__file__))
STUDIES_DIR = os.path.join(ANALYSIS, 'studies')
WORK = os.path.join(ANALYSIS, 'work')
# The schedd writes parts over NFS; the submit host may see them only after a delay.
OUTPUT_GRACE_S = 600
IMAGE = '/cvmfs/unpacked.cern.ch/registry.hub.docker.com/coffeateam/coffea-almalinux9:2026.11.0-py3.13'
sys.path.insert(0, os.path.join(os.path.dirname(ANALYSIS), 'simulation', 'production'))
from condorBackend import condorCommand, parseSubmit  # noqa: E402
CONDOR_BACKEND = os.path.join(os.path.dirname(ANALYSIS), 'simulation', 'production', 'condorBackend.py')

PART = {'run': 'part_%d.coffea', 'study': 'out_%d.tgz', 'scan': 'out_%d.tgz'}
# study -> (script run by the job, scripts it needs, output stems of the job)
STUDIES = {'jet': ('jetSelectionStudy.py', ('jetSelectionStudy.py',), ('counts.npz', 'cols.npz', 'variants.json')),
           'bkg': ('bkgRejectionStudy.py', ('bkgRejectionStudy.py', 'jetSelectionStudy.py'), ('cols.npz', 'meta.json'))}

JOB_SH = """#!/bin/bash
# Condor job of condor.py (%s), run in the coffea container. Arg: job index.
set -e
echo "job $1 on $(hostname) at $(date)"
tar -xzf analysis.tgz
python3 condor.py job %s job_$1.json out_$1.tgz
echo "done at $(date)"
"""


# ---- work directories, job state and submission (all kinds) ----

def kindOf(state):
    """The kind of a work directory; a state.json without 'kind' is recognised by its keys."""
    return state.get('kind') or ('scan' if 'scans' in state else 'study' if 'study' in state else 'run')


def proxyPath(minHours=24):
    left = int(subprocess.run(['voms-proxy-info', '-timeleft'], capture_output=True, text=True).stdout.strip() or 0)
    if left < minHours * 3600:
        raise SystemExit('grid proxy has %.1f h left; run voms-proxy-init -voms cms -valid 192:00' % (left / 3600))
    return subprocess.run(['voms-proxy-info', '-path'], check=True, capture_output=True, text=True).stdout.strip()


def codeState():
    git = lambda *a: subprocess.run(['git', '-C', ANALYSIS] + list(a), capture_output=True, text=True).stdout.strip()
    return {'commit': git('rev-parse', 'HEAD'), 'dirty': git('status', '--porcelain', '--', '.')}


def newWorkDir(name, jobs):
    """work/<name>/ with inputs/job_<k>.json for each job."""
    workDir = os.path.join(WORK, name)
    if os.path.exists(workDir):
        raise SystemExit('%s exists; pick another name' % workDir)
    for sub in ('inputs', 'parts', 'logs'):
        os.makedirs(os.path.join(workDir, sub))
    for k, j in enumerate(jobs):
        with open(os.path.join(workDir, 'inputs', 'job_%d.json' % k), 'w') as f:
            json.dump(j, f)
    return workDir


def snapshot(workDir, files, skipExt):
    """inputs/analysis.tgz with (source, name in the job directory) pairs, flat: condor transfers inputs only when a job
    starts, so the code must be frozen now. skipExt leaves out the compiled bvana/_ext bindings."""
    path = os.path.join(workDir, 'inputs', 'analysis.tgz')
    skip = lambda info: None if '__pycache__' in info.name or (skipExt and '/_ext' in info.name) else info
    with tarfile.open(path, 'w:gz') as tar:
        for src, arc in files:
            tar.add(src, arcname=arc, filter=skip)
    return path


def writeJobScript(workDir, kind):
    """inputs/<executable>; run jobs use condor_job.sh, the others re-enter this file inside the job."""
    if kind == 'run':
        with open(os.path.join(ANALYSIS, 'condor_job.sh')) as f:
            text = f.read()
        sh = os.path.join(workDir, 'inputs', 'condor_job.sh')
    else:
        text, sh = JOB_SH % (kind, kind), os.path.join(workDir, 'inputs', 'job.sh')
    with open(sh, 'w') as f:
        f.write(text)
    os.chmod(sh, 0o755)


def jdl(workDir, state):
    d, kind = workDir, kindOf(state)
    part = PART[kind].replace('%d', '$(idx)')
    run = kind == 'run'
    return '\n'.join([
        'universe = vanilla',
        'executable = %s/inputs/%s' % (d, 'condor_job.sh' if run else 'job.sh'),
        'arguments = ' + ('$(idx) %d $(chunksize)' % state['cpus'] if run else '$(idx)'),
        '+ApptainerImage = "%s"' % IMAGE,
        'transfer_input_files = %s/inputs/analysis.tgz, %s/inputs/job_$(idx).json' % (d, d),
        'should_transfer_files = YES',
        'when_to_transfer_output = ON_EXIT',
        'transfer_output_files = %s' % part,
        'transfer_output_remaps = "%s = %s/parts/%s"' % (part, d, part),
        'x509userproxy = %s' % state['proxy'],
        'request_cpus = %d' % state.get('cpus', 1),
        'request_memory = %d' % state['memory'],
        'output = %s/logs/job_$(idx)_$(Cluster).out' % d,
        'error = %s/logs/job_$(idx)_$(Cluster).err' % d,
        'log = %s/logs/condor.log' % d,
        'queue %s from %s/inputs/queue.txt' % ('idx, chunksize' if run else 'idx', d),
        ''])


def queue(workDir, state, jobs, dryrun):
    """Writes the queue and the JDL for these jobs and submits them unless dryrun; state.json records the cluster."""
    run = kindOf(state) == 'run'
    with open(os.path.join(workDir, 'inputs', 'queue.txt'), 'w') as f:
        f.write(''.join(('%d %d\n' % (j, state['chunksize'])) if run else '%d\n' % j for j in jobs))
    with open(os.path.join(workDir, 'submit.jdl'), 'w') as f:
        f.write(jdl(workDir, state))
    if not dryrun:
        c = parseSubmit(condorCommand('condor_submit', os.path.join(workDir, 'submit.jdl')))
        c['jobs'], c['memory'] = list(jobs), state['memory']   # process k of the cluster runs job jobs[k]
        if run:
            c['chunksize'] = state['chunksize']
        state['clusters'].append(c)
    with open(os.path.join(workDir, 'state.json'), 'w') as f:
        json.dump(state, f, indent=1)


def start(workDir, state, files, skipExt, dryrun):
    snapshot(workDir, files, skipExt)
    writeJobScript(workDir, state['kind'])
    queue(workDir, state, range(state['nJobs']), dryrun)
    print('%s: %d jobs %s' % (workDir, state['nJobs'], '(dry run)' if dryrun else 'submitted'))
    return workDir


def removeFromQueue(state, jobs):
    """condor_rm every recorded process of these jobs; held jobs stay queued otherwise and would run twice."""
    for c in state['clusters']:
        procs = ['%d.%d' % (c['cluster'], p) for p, j in enumerate(c['jobs']) if j in jobs]
        if procs:   # processes that already left the queue make condor_rm fail, which is fine here
            subprocess.run(['sh', '-c', '"$0" "$@"', 'condor_rm', '-name', c['schedd']] + procs, capture_output=True)


def load(workDir):
    with open(os.path.join(workDir, 'state.json')) as f:
        return json.load(f)


def logStatus(workDir, state):
    """{job: (state, event time in s since the epoch)}, state 'done' | 'failed' | 'running' | 'idle', from the condor user
    log (last event per job wins)."""
    jobOf = {(c['cluster'], p): j for c in state['clusters'] for p, j in enumerate(c['jobs'])}
    out = {}
    path = os.path.join(workDir, 'logs', 'condor.log')
    if not os.path.exists(path):
        return out
    with open(path) as f:
        text = f.read()
    for m in re.finditer(r'^(\d{3}) \((\d+)\.(\d+)\.\d+\) (\S+ \S+)[^\n]*\n(.*?)^\.\.\.', text, re.M | re.S):
        code, key = m.group(1), (int(m.group(2)), int(m.group(3)))
        if key not in jobOf:
            continue
        t = time.mktime(time.strptime(m.group(4), '%Y-%m-%d %H:%M:%S'))   # the log is in local time
        if code == '005':
            rv = re.search(r'return value (\d+)', m.group(5))
            out[jobOf[key]] = ('done' if rv and rv.group(1) == '0' else 'failed', t)
        elif code in ('009', '012'):      # aborted, held
            out[jobOf[key]] = ('failed', t)
        elif code == '001':
            out[jobOf[key]] = ('running', t)
        elif code == '000':
            out[jobOf[key]] = ('idle', t)
    return out


def jobStates(workDir, state, partName, now=None):
    """{job: state}; 'complete' only when parts/<partName % job> exists, whatever the log says. A job that ended with 0
    but whose part is not visible is 'finishing' for OUTPUT_GRACE_S after it ended, then 'failed'."""
    log = logStatus(workDir, state)
    partsDir = os.path.join(workDir, 'parts')
    parts = set(os.listdir(partsDir)) if os.path.isdir(partsDir) else set()
    now = time.time() if now is None else now
    out = {}
    for j in range(state['nJobs']):
        s, t = log.get(j, (None, None))
        if partName % j in parts:
            out[j] = 'complete'
        elif s == 'done':
            out[j] = 'finishing' if now - t < OUTPUT_GRACE_S else 'failed'
        else:
            out[j] = s or 'unsubmitted'
    return out


def status(workDir):
    state = load(workDir)
    return jobStates(workDir, state, PART[kindOf(state)])


def incomplete(workDir, allowMissing):
    missing = [j for j, s in status(workDir).items() if s != 'complete']
    if missing and not allowMissing:
        raise SystemExit('jobs not complete: %s (use --allow-missing)' % ' '.join(map(str, missing)))
    return missing


# ---- run: run.py over a fileset ----

def split(fileset, filesPerJob):
    """[(sample, {sample: entry with K of its files})] in file order; a job never mixes samples."""
    jobs = []
    for name, entry in fileset.items():
        files = list(entry['files'].items())
        for i in range(0, len(files), filesPerJob):
            jobs.append({name: {'files': dict(files[i:i + filesPerJob]), 'metadata': entry['metadata']}})
    return jobs


def submit(fileset, args):
    """run.py --backend condor: writes work/<name>/ and submits (unless --dryrun); returns the work directory."""
    jobs = split(fileset, args.files_per_job)
    workDir = newWorkDir(args.condor_name or os.path.splitext(os.path.basename(args.output))[0], jobs)
    state = {'kind': 'run', 'config': args.config, 'output': os.path.abspath(args.output), 'tag': args.tag,
             'lumi': args.lumi, 'nJobs': len(jobs), 'filesPerJob': args.files_per_job, 'cpus': args.cpus,
             'memory': args.memory, 'chunksize': args.chunksize, 'proxy': proxyPath(), 'image': IMAGE,
             'code': codeState(), 'clusters': []}
    files = [(os.path.join(ANALYSIS, 'bvana'), 'bvana'), (os.path.join(ANALYSIS, 'run.py'), 'run.py'),
             (args.config, 'config.yaml')]
    return start(workDir, state, files, False, args.dryrun)


def collect(parts, allowMissing=False):
    """Accumulated output of the part files; refuses missing parts unless allowMissing."""
    from coffea.processor import accumulate
    from coffea.util import load as loadCoffea
    present = [p for p in parts if os.path.exists(p)]
    missing = [p for p in parts if not os.path.exists(p)]
    if missing and not allowMissing:
        raise SystemExit('%d of %d parts missing, e.g. %s (use --allow-missing)' % (len(missing), len(parts), missing[0]))
    out = accumulate(loadCoffea(p) for p in present)
    return out, missing


def collectRun(workDir, state, allowMissing):
    from coffea.util import save
    parts = [os.path.join(workDir, 'parts', PART['run'] % j) for j in range(state['nJobs'])]
    out, missing = collect(parts, allowMissing)
    out['config'] = state['config']
    out['condor'] = {'workdir': os.path.abspath(workDir), 'missingJobs': [parts.index(p) for p in missing],
                     'code': state['code']}
    save(out, state['output'])
    print('wrote %s from %d/%d parts' % (state['output'], len(parts) - len(missing), len(parts)))


# ---- study: jetSelectionStudy.py / bkgRejectionStudy.py over the NANO of a merged production ----

def mergeMeta(a, b):
    """Sum of two bkgRejectionStudy meta dicts: the numeric entries (and lists of them) add, the descriptive ones must agree."""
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


def submitStudy(args):
    from bvana.samples import WORK as PRODUCTION
    base = os.path.join(PRODUCTION, args.tag)
    samples = args.samples or sorted(d for d in os.listdir(base) if os.path.exists(os.path.join(base, d, 'merged', 'sample.json')))
    jobs = []
    for s in samples:
        with open(os.path.join(base, s, 'merged', 'sample.json')) as f:
            files = json.load(f)['nanoFiles']
        for i in range(0, len(files), args.files_per_job):
            jobs.append({'sample': s, 'files': files[i:i + args.files_per_job], 'study': args.study})
    workDir = newWorkDir(args.name, jobs)
    state = {'kind': 'study', 'tag': args.tag, 'study': args.study, 'samples': samples, 'nJobs': len(jobs),
             'memory': args.memory, 'proxy': proxyPath(), 'image': IMAGE, 'code': codeState(), 'clusters': []}
    files = [(os.path.join(ANALYSIS, 'bvana'), 'bvana'), (os.path.abspath(__file__), 'condor.py'), (CONDOR_BACKEND, 'condorBackend.py')]
    files += [(os.path.join(STUDIES_DIR, p), p) for p in STUDIES[args.study][1]]
    return start(workDir, state, files, True, args.dryrun)


def runStudyJob(jobFile, outTgz):
    with open(jobFile) as f:
        job = json.load(f)
    local = []
    for i, url in enumerate(job['files']):
        dst = 'in_%d.root' % i
        subprocess.run(['xrdcp', '-s', '-f', url, dst], check=True)
        local.append(dst)
    script, _, outs = STUDIES[job.get('study', 'jet')]
    subprocess.run([sys.executable, script, '--sample', job['sample'], '--out', 'res'] + local, check=True)
    with tarfile.open(outTgz, 'w:gz') as tar:
        for s in outs:
            tar.add('res_' + s, arcname=s)


def collectStudy(workDir, state, allowMissing, outDir):
    import numpy as np
    from bvana.samples import WORK as PRODUCTION
    study = state.get('study', 'jet')
    outDir = outDir or os.path.join(WORK, 'step3_results' if study == 'jet' else 'step4_results')
    missing = incomplete(workDir, allowMissing)
    os.makedirs(outDir, exist_ok=True)
    acc, cols, meta = {}, {}, {}
    for j in range(state['nJobs']):
        if j in missing:
            continue
        with open(os.path.join(workDir, 'inputs', 'job_%d.json' % j)) as f:
            s = json.load(f)['sample']
        with tarfile.open(os.path.join(workDir, 'parts', PART['study'] % j)) as tar:
            tar.extractall(os.path.join(workDir, 'tmp'), filter='data')
        d = os.path.join(workDir, 'tmp')
        z = np.load(os.path.join(d, 'cols.npz'))
        for k in z.files:
            cols.setdefault(s, {}).setdefault(k, []).append(z[k])
        if study == 'jet':
            c = np.load(os.path.join(d, 'counts.npz'))
            a = acc.setdefault(s, {})
            for k in c.files:
                a[k] = a[k] + c[k] if k in a else c[k]
            with open(os.path.join(d, 'variants.json')) as f:
                meta[s] = json.load(f)
        else:
            with open(os.path.join(d, 'meta.json')) as f:
                m = json.load(f)
            meta[s] = mergeMeta(meta[s], m) if s in meta else m
    for s in meta:
        cs = cols.get(s, {})
        np.savez_compressed(os.path.join(outDir, s + '_cols.npz'), **{k: np.concatenate(v) for k, v in cs.items()})
        if study == 'jet':
            np.savez_compressed(os.path.join(outDir, s + '_counts.npz'), **acc[s])
            with open(os.path.join(outDir, s + '_variants.json'), 'w') as f:
                json.dump(meta[s], f)
        else:
            with open(os.path.join(outDir, s + '_meta.json'), 'w') as f:
                json.dump(meta[s], f)
        with open(os.path.join(PRODUCTION, state['tag'], s, 'merged', 'sample.json')) as f:
            info = json.load(f)
        with open(os.path.join(outDir, s + '_sample.json'), 'w') as f:
            json.dump({k: info[k] for k in ('sample', 'tag', 'genEventCount', 'genEventSumw', 'genEventSumw2', 'eventsWritten', 'missing')}, f)
        print('%s: %d events read' % (s, int(acc[s]['meta|nread'][0]) if study == 'jet' else meta[s]['nread']))


# ---- scan: sensitivityScan.py scans of a scan file ----

def jobsOf(spec):
    """[(scan, sensitivityScan.py argv without the tables and -o)] in the order a local run writes its sections."""
    out = []
    for name, s in spec['scans'].items():
        split = s['split']
        (key, values), = [(k, split[k]) for k in ('taggers', 'signals') if k in split]
        for v in values:
            for o in split['obs']:
                out.append({'scan': name, 'tables': spec['tables'][s['tables']],
                            'args': list(map(str, s['args'])) + ['--' + key, v, '--obs', o]})
    return out


def submitScan(args):
    import yaml
    with open(args.scans) as f:
        spec = yaml.safe_load(f)
    jobs = jobsOf(spec)
    workDir = newWorkDir(args.name, jobs)
    state = {'kind': 'scan', 'scans': os.path.abspath(args.scans),
             'outBase': os.path.abspath(os.path.join(os.path.dirname(args.scans), spec['outBase'])),
             'order': list(spec['scans']), 'nJobs': len(jobs), 'memory': args.memory, 'proxy': proxyPath(),
             'image': IMAGE, 'code': codeState(), 'clusters': []}
    files = [(os.path.join(ANALYSIS, 'bvana'), 'bvana'), (os.path.abspath(__file__), 'condor.py'), (CONDOR_BACKEND, 'condorBackend.py'),
             (os.path.join(STUDIES_DIR, 'sensitivityScan.py'), 'sensitivityScan.py')]
    return start(workDir, state, files, True, args.dryrun)


def runScanJob(jobFile, outTgz):
    """Inside the job: fetch the tables, run sensitivityScan.py, pack its outdir and log."""
    with open(jobFile) as f:
        job = json.load(f)
    subprocess.run(['xrdcp', '-s', job['tables'], 'tables.coffea'], check=True)
    with open('scan.log', 'w') as log:
        rc = subprocess.run([sys.executable, 'sensitivityScan.py', 'tables.coffea', '-o', 'out'] + job['args'],
                            stdout=log, stderr=subprocess.STDOUT).returncode
    if rc:
        sys.stdout.write(open('scan.log').read()[-5000:])
        raise SystemExit('sensitivityScan.py exit %d' % rc)
    with tarfile.open(outTgz, 'w:gz') as tar:
        tar.add('out/scan.md', arcname='scan.md')
        tar.add('out/scan.json', arcname='scan.json')
        tar.add('scan.log', arcname='run.log')
    os.remove('tables.coffea')


def merge(a, b, where=''):
    """Recursive union of two result dicts; a key present in both must hold dicts."""
    for k, v in b.items():
        if k in a:
            if not (isinstance(a[k], dict) and isinstance(v, dict)):
                raise ValueError('result %s/%s produced by two jobs' % (where, k))
            merge(a[k], v, where + '/' + k)
        else:
            a[k] = v
    return a


def splitMarkdown(text):
    """(header lines, [section texts]) of a scan.md; sections start at '## '."""
    head, secs = [], []
    for line in text.split('\n'):
        if line.startswith('## '):
            secs.append([line])
        elif secs:
            secs[-1].append(line)
        else:
            head.append(line)
    return head, ['\n'.join(s).rstrip('\n') for s in secs]


def collectScan(parts):
    """(scan.md, scan.json dict, run.log) of one scan from its jobs' (md, json, log) in job order. Full scans write the
    binning sections after all cut sections, as a local run does."""
    head, secs, res, logs = None, [], {}, []
    for md, js, log in parts:
        h, s = splitMarkdown(md)
        head = head if head is not None else h
        secs += s
        merge(res, js)
        logs.append(log)
    secs.sort(key=lambda s: s.startswith('## Binning'))   # stable
    return '\n'.join(head).rstrip('\n') + '\n\n' + '\n\n'.join(secs) + '\n', res, ''.join(logs)


def collectScans(workDir, state, allowMissing):
    missing = incomplete(workDir, allowMissing)
    byScan = {}
    for j in range(state['nJobs']):
        if j in missing:
            continue
        with open(os.path.join(workDir, 'inputs', 'job_%d.json' % j)) as f:
            scan = json.load(f)['scan']
        with tarfile.open(os.path.join(workDir, 'parts', PART['scan'] % j)) as tar:
            md, js, log = (tar.extractfile(n).read().decode() for n in ('scan.md', 'scan.json', 'run.log'))
        byScan.setdefault(scan, []).append((md, json.loads(js), log))
    for scan in state['order']:
        if scan not in byScan:
            continue
        md, res, log = collectScan(byScan[scan])
        out = os.path.join(state['outBase'], scan)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'scan.md'), 'w') as f:
            f.write(md)
        with open(os.path.join(out, 'scan.json'), 'w') as f:
            json.dump(res, f, indent=1)
        with open(os.path.join(out, 'run.log'), 'w') as f:
            f.write(log)
        print('wrote %s from %d jobs' % (out, len(byScan[scan])))


# ---- command line ----

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('study')
    s.add_argument('-n', '--name', required=True)
    s.add_argument('--tag', required=True)
    s.add_argument('--study', choices=sorted(STUDIES), default='jet')
    s.add_argument('--samples', nargs='*')
    s.add_argument('--files-per-job', type=int, default=10)
    s.add_argument('--memory', type=int, default=3000)
    s.add_argument('--dryrun', action='store_true')
    s = sub.add_parser('scan')
    s.add_argument('scans')
    s.add_argument('-n', '--name', required=True)
    s.add_argument('--memory', type=int, default=12000)
    s.add_argument('--dryrun', action='store_true')
    for c in ('status', 'resubmit', 'collect'):
        p = sub.add_parser(c)
        p.add_argument('workdir')
        if c == 'resubmit':
            p.add_argument('--memory', type=int, help='new request_memory in MB')
            p.add_argument('--chunksize', type=int, help='run: new chunk size (events)')
            p.add_argument('--dryrun', action='store_true', help='write the JDL, submit nothing')
        if c == 'collect':
            p.add_argument('--allow-missing', action='store_true')
            p.add_argument('--out', help='study: output directory (default work/step3_results or work/step4_results)')
    j = sub.add_parser('job', help='inside a condor job')
    j.add_argument('kind', choices=['study', 'scan'])
    j.add_argument('jobfile')
    j.add_argument('out')
    a = ap.parse_args()
    if a.cmd == 'study':
        submitStudy(a)
    elif a.cmd == 'scan':
        submitScan(a)
    elif a.cmd == 'job':
        (runStudyJob if a.kind == 'study' else runScanJob)(a.jobfile, a.out)
    elif a.cmd == 'status':
        st = status(a.workdir)
        counts = {}
        for v in st.values():
            counts[v] = counts.get(v, 0) + 1
        print(', '.join('%s %d' % kv for kv in sorted(counts.items())))
        bad = sorted(j for j, v in st.items() if v == 'failed')
        if bad:
            print('failed jobs:', ' '.join(map(str, bad)))
    elif a.cmd == 'resubmit':
        state = load(a.workdir)
        jobs = sorted(j for j, v in status(a.workdir).items() if v in ('failed', 'unsubmitted'))
        if not jobs:
            raise SystemExit('nothing to resubmit')
        state['proxy'] = proxyPath()
        state['memory'] = a.memory or state['memory']
        if a.chunksize:
            if kindOf(state) != 'run':
                raise SystemExit('--chunksize applies to run jobs only')
            state['chunksize'] = a.chunksize
        if not a.dryrun:
            removeFromQueue(state, jobs)
        queue(a.workdir, state, jobs, a.dryrun)
        print('resubmitted %d jobs: %s' % (len(jobs), ' '.join(map(str, jobs))))
    else:
        state = load(a.workdir)
        kind = kindOf(state)
        if a.out and kind != 'study':
            raise SystemExit('--out applies to study work directories only')
        if kind == 'run':
            collectRun(a.workdir, state, a.allow_missing)
        elif kind == 'study':
            collectStudy(a.workdir, state, a.allow_missing, a.out)
        else:
            collectScans(a.workdir, state, a.allow_missing)


if __name__ == '__main__':
    main()
