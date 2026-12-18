"""WP4 LHE pass: the hard process of every generated event of the Vpol_tt_semi pilot's MiniAOD files (the efficiency
denominators of planning/wp4.md), read with FWLite from LHEEventProduct and GenEventInfoProduct only.

Per event: run, lumi, event, genWeight (GenEventInfoProduct weight, the NANO's genWeight), and the outgoing LHE particles
(incoming partons dropped) in LHE order: pdgId, status, mother (index among the stored particles of the event, -1 if
none stored), px, py, pz, E (float32). Flat arrays with per-event counts `n`.

  read    (inside CMSSW_15_0_22: cmsenv)   python3 wp4Lhe.py read OUT.npz FILE [FILE ...] [--max N]
  submit  (system python3, LPC node)       python3 wp4Lhe.py submit --tag TAG --out ROOT [--only SAMPLE ...] [--max-jobs N] [--skip SAMPLE:JOB ...]
          [--source PRODUCTION_TAG] [--dry-run]
submit runs one condor job per job of the pilot production (or of --source, e.g. 20261217_vpolttsemi-wp4noskim) (work/<tag>/<sample>/jobs.txt, the same file groups), each
setting up CMSSW_15_0_22 from cvmfs on the worker and copying lhe_<job>.npz to ROOT/<sample>/ with xrdcp (ROOT a
root:// directory that must not exist yet). Logs: /uscms_data/d3/srothman/vpolgen/scratch_claude/wp4/lhepass/<tag>/.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = '/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4/lhepass'
# the job lists of the productions are not in git: the main checkout's work directory
PRODUCTION = '/uscms_data/d3/srothman/boostedV/simulation/production/work'
RELEASE = 'CMSSW_15_0_22'
# the merged production of each sample (simulation/JOURNAL.md 2026-12-02, 2026-12-04)
SOURCES = {'TTtoLNu2Q': '20261202_vpolttsemi-pilot2', 'TTtoLNu2Q_Mtt-700to1000': '20261204_vpolttsemi-pilot3'}

JOB = '''#!/bin/bash
# args: sample job files out
set -e
source /cvmfs/cms.cern.ch/cmsset_default.sh
export SCRAM_ARCH=el9_amd64_gcc12
scram project %s > /dev/null
(cd %s/src && eval $(scramv1 runtime -sh) && cd ../.. && python3 wp4Lhe.py read lhe_$2.npz ${3//,/ })
xrdcp -s -p lhe_$2.npz "$4/$1/lhe_$2.npz"
rm lhe_$2.npz
''' % (RELEASE, RELEASE)


def read(out, files, maxEvents=-1):
    import numpy as np
    from DataFormats.FWLite import Events, Handle
    cols = {k: [] for k in ('run', 'lumi', 'event', 'genWeight', 'n')}
    parts = {k: [] for k in ('pdgId', 'status', 'mother', 'px', 'py', 'pz', 'E')}
    i = 0
    for path in files:
        # one Events and fresh handles per file, explicit indexing: reusing handles or iterating `for e in Events(...)`
        # across files segfaulted (TIsAProxy in the cppyy binding of the product)
        e, lhe, gen = Events(path), Handle('LHEEventProduct'), Handle('GenEventInfoProduct')
        for ie in range(e.size()):
            if 0 <= maxEvents <= i:
                break
            e.to(ie)
            i += 1
            aux = e.eventAuxiliary()
            if not (e.getByLabel('externalLHEProducer', lhe) and e.getByLabel('generator', gen)):
                raise RuntimeError('%s: no LHEEventProduct or GenEventInfoProduct in %d:%d:%d'
                                   % (path, aux.run(), aux.luminosityBlock(), aux.event()))
            h = lhe.product().hepeup()
            keep = [j for j in range(h.NUP) if h.ISTUP[j] != -1]
            index = {j: k for k, j in enumerate(keep)}
            cols['run'].append(aux.run())
            cols['lumi'].append(aux.luminosityBlock())
            cols['event'].append(aux.event())
            cols['genWeight'].append(gen.product().weight())
            cols['n'].append(len(keep))
            for j in keep:
                p = h.PUP[j]
                parts['pdgId'].append(h.IDUP[j])
                parts['status'].append(h.ISTUP[j])
                parts['mother'].append(index.get(h.MOTHUP[j].first - 1, -1))
                for k, c in enumerate(('px', 'py', 'pz', 'E')):
                    parts[c].append(p[k])
        del e, lhe, gen
        print('%s done, %d events so far' % (path, i), flush=True)
    types = {'run': np.uint32, 'lumi': np.uint32, 'event': np.uint64, 'genWeight': np.float64, 'n': np.uint8,
             'pdgId': np.int8, 'status': np.int8, 'mother': np.int8}
    np.savez_compressed(out, **{k: np.asarray(v, dtype=types.get(k, np.float32)) for k, v in {**cols, **parts}.items()})
    print('%s: %d events' % (out, len(cols['run'])))


def submit(tag, outRoot, only, maxJobs, dryRun, skip=(), source=None):
    sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
    from utilities.condor import condorSubmit, jdl, proxyPath
    samples = only or list(SOURCES)
    logs = os.path.join(LOGS, tag)
    if os.path.exists(logs):
        raise SystemExit(logs + ' exists: choose a new tag')
    rows = []
    for s in samples:
        with open(os.path.join(PRODUCTION, source or SOURCES[s], s, 'jobs.txt')) as f:
            rows += [(s, *line.split()[:2]) for line in f if line.strip()]   # job index, comma-separated inputs
    rows = [r for r in rows if '%s:%s' % r[:2] not in skip]
    if maxJobs:
        rows = rows[:maxJobs]
    os.makedirs(logs)
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    os.chmod(job, 0o755)
    with open(os.path.join(logs, 'queue.txt'), 'w') as f:
        f.write(''.join('%s %s %s\n' % r for r in rows))
    path = os.path.join(logs, 'submit.jdl')
    with open(path, 'w') as f:
        f.write(jdl(executable=job, arguments='$(sample) $(job) $(files) ' + outRoot,
                    inputs=[os.path.abspath(__file__)], outputs=[], out=logs + '/$(sample)_$(job).out',
                    err=logs + '/$(sample)_$(job).err', log=logs + '/condor.log', memory=2000, disk=4000000,
                    proxy=proxyPath(), queue='queue sample, job, files from %s/queue.txt' % logs))
    print('%d jobs, %s' % (len(rows), path))
    if not dryRun:
        print(condorSubmit(path))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('read')
    r.add_argument('out')
    r.add_argument('files', nargs='+')
    r.add_argument('--max', type=int, default=-1)
    s = sub.add_parser('submit')
    s.add_argument('--tag', required=True)
    s.add_argument('--out', required=True)
    s.add_argument('--only', nargs='*')
    s.add_argument('--max-jobs', type=int)
    s.add_argument('--skip', nargs='*', default=[], help='SAMPLE:JOB already done (e.g. under the pilot tag)')
    s.add_argument('--source', help='production tag whose jobs.txt gives the files (default: SOURCES)')
    s.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'read':
        read(a.out, a.files, a.max)
    else:
        submit(a.tag, a.out, a.only, a.max_jobs, a.dry_run, a.skip, a.source)


if __name__ == '__main__':
    main()
