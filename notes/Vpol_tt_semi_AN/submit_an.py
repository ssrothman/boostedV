"""Runs an AN script (make_*.py) as an LPC HTCondor job in the coffea container, for scripts too long for the login node.

Environment: system python3 on an LPC interactive node. Usage:
    python3 submit_an.py <make_script.py> --samples S1 [S2 ...] [--args ...] [--memory MB]
    [--reco TAG ...] [--kinds jets variants ...] [--lazy] [--no-publish] [--skip-quick REASON]
A script is submitted only after a local known-answer run with the current code (python3 quick.py <make_script.py>,
which writes the stamp checked here); the arguments of that run are printed next to the submitted ones, and
--skip-quick records a reason in the job directory instead.
The record files <sample>_*.npz and _meta.json of the listed samples (symlinks resolved; samples without records on
NFS are taken from EOSDIR as they are, e.g. submit_templates.py --eos productions) and, with --reco, the
detector-level records RECO/<tag>/<sample>/nano_*.npz (as reco/<tag>/..., VPOL_RECO in the job) are staged to EOSDIR with xrdcp
(skipped when EOS has a file of the same size that is not older; an .npz on EOS is never replaced: a local one of another size is an error); the job receives the code (quickstamp.SHIPPED), copies the records from EOS with the grid proxy, runs the script with
VPOL_RECORDS and AN_FIGURES pointing into the job directory, and returns the *.tex, diag_*.npz and result_* files the
script wrote (newer than the job start) and the figures in condor/an/<script>_<submission time>/out.tar; when the script
exits 0, its result_* files (anResults) are also copied to anResults.EOSDIR (not with --no-publish, which also refuses
to stage any record and writes nothing on EOS), with VPOL_CODE_VERSION (the git commit,
+dirty if a shipped file differs from it) and VPOL_JOB (the job directory name) in their meta. Unpack with
    tar -xf out.tar -C <tmp>; cp <tmp>/*.tex <this directory>; cp <tmp>/figures/* <anPaths.FIGURES>
    cp <tmp>/result_* <anResults.RESULTS>       (the results the report steps read)
(only the script's outputs are in the archive, so no source is overwritten).
With --lazy only the _meta.json files are copied at the start; the job sets VPOL_EOS, and the loaders of vpolcommon
copy each .npz from EOS when it is read and delete it afterwards, so the job needs disk for one sample at a time (for
scripts that read many large samples in turn).
"""
import argparse
import calendar
import time
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, 'analysis'))
from condor import IMAGE  # noqa: E402
from utilities.condor import condorSubmit, proxyPath  # noqa: E402
import anResults  # noqa: E402
import quickstamp  # noqa: E402

RECORDS = '/uscms_data/d3/srothman/vpolgen/records'
RECO = '/uscms_data/d3/srothman/vpolgen/reco'
KINDS = ('jets', 'variants', 'tt', 'lhe', 'me', 'truth', 'merged', 'ak4', 'wide', 'top3', 'pairs')
EOS = 'root://cmseos.fnal.gov/'
EOSDIR = '/store/user/srothman/vpolrecords'
JOB = r'''#!/bin/bash
# args: file-list script extra-args...   (file-list: records to copy from EOS)
set -e
tar -xzf code.tgz
mkdir -p records figures out
list=$1; shift
while read f; do
    if [ -n "$LAZY" ] && [[ $f == *.npz && $f != */* ]]; then continue; fi
    mkdir -p records/$(dirname $f); xrdcp -s %s%s/$f records/$f
done < "$list"
if [ -n "$LAZY" ]; then export VPOL_EOS=%s%s; fi
export VPOL_RECORDS=$PWD/records AN_FIGURES=$PWD/figures VPOL_RECO=$PWD/records/reco
export PYTHONPATH=%s
cd %s
touch .start
# out.tar is written even when the script fails: without it condor holds the job instead of ending it with the error.
status=0
python3 "$@" || status=$?
find . -maxdepth 1 \( -name '*.tex' -o -name 'diag_*.npz' -o -name 'result_*.json' -o -name 'result_*.npz' \) \
    -newer .start -exec cp {} ../../out/ \;
cd ../..
cp -r figures out/
tar -cf out.tar -C out .
if [ $status = 0 ] && [ -z "$NOPUBLISH" ]; then
    for f in out/result_*; do
        if [ -e "$f" ]; then xrdcp -f -s "$f" %s%s/$(basename "$f") || status=$?; fi
    done
fi
exit $status
''' % (EOS, EOSDIR, EOS, EOSDIR, ':'.join('$PWD/' + p for p in quickstamp.PYTHONPATH), quickstamp.AN,
       anResults.EOS, anResults.EOSDIR)


def codeVersion():
    """The git commit of the repository, with +dirty if a shipped file differs from it (or is untracked)."""
    git = ['git', '--no-optional-locks']
    head = subprocess.run(git + ['rev-parse', 'HEAD'], cwd=REPO, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(git + ['status', '--porcelain', '--'] + list(quickstamp.SHIPPED), cwd=REPO,
                           capture_output=True, text=True).stdout.strip()
    return (head or 'unknown') + ('+dirty' if dirty else '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--samples', nargs='*', default=[])
    ap.add_argument('--args', nargs=argparse.REMAINDER, default=[])
    ap.add_argument('--memory', type=int, default=16000)
    ap.add_argument('--reco', nargs='+', default=[], help='detector-level record tags (RECO/<tag>/<sample>/nano_*.npz)')
    ap.add_argument('--kinds', nargs='+', default=list(KINDS), help='record kinds to stage (default: all)')
    ap.add_argument('--lazy', action='store_true', help='copy each record from EOS when it is read (vpolcommon.fetch)')
    ap.add_argument('--no-publish', action='store_true',
                    help='write nothing on EOS: no result copy, and refuse instead of staging a record')
    ap.add_argument('--skip-quick', metavar='REASON', help='submit without a current quick.py stamp, for this reason')
    a = ap.parse_args()
    own = [x for x in a.args if x in ('--samples', '--memory', '--reco', '--kinds', '--lazy', '--no-publish',
                                             '--skip-quick')]
    if own:
        ap.error('%s after --args would be passed to the script: give it before --args' % ', '.join(own))
    name = os.path.splitext(os.path.basename(a.script))[0]
    logs = os.path.join('/uscms_data/d3/srothman/vpolgen/condor/an', '%s_%s' % (name, time.strftime('%Y%m%d_%H%M%S')))
    stamp = quickstamp.current(a.script)
    if stamp is None and not a.skip_quick:
        raise SystemExit('no quick.py stamp of %s for the current code: run `python3 quick.py %s` and read '
                         'its outputs, or give --skip-quick "<reason>"' % (name, os.path.basename(a.script)))
    os.makedirs(logs, exist_ok=True)
    quick = 'quick run with arguments %s (%d s)' % (stamp['args'], stamp['seconds']) if stamp else \
        'quick run skipped: ' + a.skip_quick
    print('%s; submitted arguments %s' % (quick, a.args))
    with open(os.path.join(logs, 'quick.txt'), 'w') as f:
        f.write('%s\nsubmitted arguments %s\n%s\n' % (quick, a.args, stamp or ''))
    code = os.path.join(logs, 'code.tgz')
    subprocess.run(['tar', '-czf', code, '-C', REPO] + ['--exclude=' + x for x in quickstamp.EXCLUDE] +
                   ['--exclude=*' + x for x in quickstamp.EXCLUDE_EXT] + list(quickstamp.SHIPPED), check=True)
    files, eosOnly, staged = [], [], 0
    for smp in a.samples:
        local = [f for kind in a.kinds for f in glob.glob(os.path.join(RECORDS, '%s_%s.npz' % (smp, kind)))]
        files += local + glob.glob(os.path.join(RECORDS, smp + '_meta.json'))
        if not local:
            eosOnly.append(smp)
    # published paths relative to EOSDIR (and to the job's records/): <file> or reco/<tag>/<sample>/<file>
    rel = {os.path.basename(f): f for f in files}
    if eosOnly:             # samples whose records exist only on EOS (large productions, submit_templates.py --eos)
        ls = subprocess.run(['xrdfs', EOS, 'ls', '-l', EOSDIR], capture_output=True, text=True, check=True).stdout
        eosSize = {os.path.basename(p[-1]): int(p[3]) for p in (x.split() for x in ls.split('\n')) if len(p) >= 7}
        names = set(eosSize)
        for smp in eosOnly:
            found = sorted(n for n in names if n == smp + '_meta.json' or
                           any(n == '%s_%s.npz' % (smp, k) for k in a.kinds))
            if not found:
                raise SystemExit('no records of %s on NFS or EOS' % smp)
            rel.update({n: None for n in found})
            staged += sum(eosSize[n] for n in found)
    for tag in a.reco:
        for f in glob.glob(os.path.join(RECO, tag, '*', 'nano_*.npz')):
            rel[os.path.relpath(f, os.path.dirname(RECO))] = f
    if not a.no_publish:
        subprocess.run(['xrdfs', EOS, 'mkdir', '-p', anResults.EOSDIR], check=True)
    have, toStage = {}, []
    for d in sorted({os.path.dirname(r) for r in rel}):
        if not a.no_publish:
            subprocess.run(['xrdfs', EOS, 'mkdir', '-p', os.path.join(EOSDIR, d)], check=True)
        ls = subprocess.run(['xrdfs', EOS, 'ls', '-l', os.path.join(EOSDIR, d)], capture_output=True, text=True).stdout
        for line in ls.split('\n'):
            parts = line.split()
            if len(parts) >= 7:              # perms owner group size date time(UTC) path
                mtime = calendar.timegm(time.strptime(parts[4] + ' ' + parts[5], '%Y-%m-%d %H:%M:%S'))
                have[os.path.join(d, os.path.basename(parts[-1]))] = (int(parts[3]), mtime)
    for r, f in rel.items():              # stage (symlinks resolved) unless EOS has the same size and is not older
        if f is None:
            continue
        src = os.path.realpath(f)
        size, mtime = have.get(r, (None, 0))
        local = os.path.getsize(src)
        # EOS is the primary copy of the records: staging never replaces one (an interrupted download once left an
        # empty local file that did)
        if src.endswith('.npz') and local == 0:
            print('submit_an: empty local record %s ignored (the job reads the EOS copy)' % src)
            continue
        if src.endswith('.npz') and size is not None and size != local:
            raise SystemExit('submit_an: local record %s (%d bytes) differs from the EOS copy (%s bytes); remove the '
                             'local file, or the EOS copy to stage the local one' % (src, local, size))
        if size != local or os.path.getmtime(src) > mtime:
            toStage.append((src, r))
    if a.no_publish and toStage:
        raise SystemExit('submit_an --no-publish: these records would be staged to EOS: %s' %
                         ', '.join(src for src, _ in toStage))
    for src, r in toStage:
        subprocess.run(['xrdcp', '-f', '-s', src, EOS + os.path.join(EOSDIR, r)], check=True)
    staged += sum(os.path.getsize(os.path.realpath(f)) for f in rel.values() if f is not None)
    diskKB = max(40000000 if a.reco else 20000000, 3 * staged // 1024)     # the records with room for the outputs
    if a.lazy:                  # one record file at a time, plus the reco records when staged
        diskKB = 40000000 if a.reco else 15000000
    listFile = os.path.join(logs, 'records.txt')
    with open(listFile, 'w') as f:
        f.write('\n'.join(sorted(rel)) + '\n')
    job = os.path.join(logs, 'job.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    jdl = os.path.join(logs, 'submit.jdl')
    with open(jdl, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job,
            'arguments = records.txt %s %s' % (os.path.basename(a.script), ' '.join(a.args)),
            '+ApptainerImage = "%s"' % IMAGE, 'transfer_input_files = %s, %s' % (code, listFile),
            'x509userproxy = %s' % proxyPath(6),
            'environment = "LAZY=%s NOPUBLISH=%s VPOL_CODE_VERSION=%s VPOL_JOB=%s"' % (
                '1' if a.lazy else '', '1' if a.no_publish else '', codeVersion(), os.path.basename(logs)),
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT', 'transfer_output_files = out.tar',
            'transfer_output_remaps = "out.tar = %s/out.tar"' % logs,
            'request_memory = %d' % a.memory, 'request_cpus = 1', 'request_disk = %d' % diskKB,
            'output = %s/job.out' % logs, 'error = %s/job.err' % logs, 'log = %s/condor.log' % logs, 'queue', '']))
    print(condorSubmit(jdl))
    print('outputs: %s/out.tar' % logs)


if __name__ == '__main__':
    main()
