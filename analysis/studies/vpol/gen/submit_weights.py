"""Plan 4.5's per-chunk weight checks of a production sample (lhe_validation.sh weights: checkLheWeights.py eft --n 5
and, for the nominal samples, syst --n 5 on each chunk) as LPC HTCondor jobs, and their summary.

Environment: system python3 on an LPC interactive node (the jobs source the LCG_109 view). Usage:
    python3 submit_weights.py <logs dir> <outdir root://...> <tag> <reweight card> <first chunk> <last chunk>
                              [--per-job K] [--point c=v] [--proxy-hours H] [--dry-run]
    python3 submit_weights.py <logs dir> --summary <tag> <first chunk> <last chunk> [--point c=v]
The scripts (checkLheWeights.py, lheWeights.py, smeftStandalone.py, gen/lhe_validation.sh, the standalone's base card)
and the MadGraph standalone directory are packed at submission into <logs dir>/weights_inputs.tgz, so the jobs use
them as they were then. Job k checks chunks first + k K .. first + (k + 1) K - 1, copying each from the outdir, and
returns <logs dir>/<tag>_weights_<chunk>.jsonl (one JSON line per check). --summary reads them: the chunks checked
by each check, those missing, the largest deviation, and every line whose 'worst' is above 1e-6; it exits 1 unless
every chunk passed every check.
"""
import argparse
import glob
import json
import os
import sys
import tarfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
from utilities.condor import condorSubmit, proxyPath  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
VPOL = os.path.dirname(HERE)
EXCLUDE = 'requirements = (Machine =!= "cmswn2269.fnal.gov")'
LIMIT = 1e-6
SCRIPTS = ('checkLheWeights.py', 'lheWeights.py', 'smeftStandalone.py', 'gen/lhe_validation.sh',
           'gen/cards/smeft_base_card.dat')

JOB = '''#!/bin/bash
# args: outdir tag first last [--point c=v]
set -e
tar xzf weights_inputs.tgz
export SMEFT_STANDALONE=$PWD/standalone
out=$2_weights_$3.jsonl
bash vpol/gen/lhe_validation.sh weights "$1" "$2" reweight_card.dat "$3" "$4" "$PWD/$out" "${@:5}"
'''


def pack(path, standalone):
    with tarfile.open(path, 'w:gz') as t:
        for s in SCRIPTS:
            t.add(os.path.join(VPOL, s), arcname=os.path.join('vpol', s))
        t.add(standalone, arcname='standalone', filter=lambda i: None if i.name.endswith('.o') else i)


def summary(logs, tag, first, last, nominal):
    """{check: {'chunks', 'missing', 'max_worst', 'failed'}} over the returned lines."""
    lines = []
    for fn in glob.glob(os.path.join(logs, '%s_weights_*.jsonl' % tag)):
        with open(fn) as f:
            lines += [json.loads(x) for x in f if x.strip()]
    out = {}
    for check in ('eft', 'syst') if nominal else ('eft',):
        rows = [x for x in lines if x['check'] == check]
        have = {x['chunk'] for x in rows}
        out[check] = {'chunks': len(have), 'missing': sorted(set(range(first, last + 1)) - have),
                      'max_worst': max((x['out']['worst'] for x in rows), default=None),
                      'failed': sorted({x['chunk'] for x in rows if not x['out']['worst'] <= LIMIT})}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('logs')
    ap.add_argument('args', nargs='+')
    ap.add_argument('--summary', action='store_true')
    ap.add_argument('--per-job', type=int, default=20)
    ap.add_argument('--point')
    ap.add_argument('--proxy-hours', type=int, default=24)
    ap.add_argument('--standalone', default='/uscms_data/d3/srothman/vpolgen/standalone/TTsemi_smeftsim')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    logs = os.path.abspath(a.logs)
    if a.summary:
        tag, first, last = a.args[0], int(a.args[1]), int(a.args[2])
        res = summary(logs, tag, first, last, a.point is None)
        print(json.dumps(res, indent=1))
        ok = all(not r['missing'] and not r['failed'] for r in res.values())
        print('every chunk passed every check' if ok else 'NOT every chunk passed')
        raise SystemExit(0 if ok else 1)
    outdir, tag, card, first, last = a.args[0], a.args[1], os.path.abspath(a.args[2]), int(a.args[3]), int(a.args[4])
    os.makedirs(logs, exist_ok=True)
    packed = os.path.join(logs, 'weights_inputs.tgz')
    if os.path.exists(packed):
        raise SystemExit('%s exists: one submission per logs directory' % packed)
    pack(packed, a.standalone)
    job = os.path.join(logs, 'weights.sh')
    with open(job, 'w') as f:
        f.write(JOB)
    point = ' --point %s' % a.point if a.point else ''
    starts = range(first, last + 1, a.per_job)
    path = os.path.join(logs, 'weights.jdl')
    with open(path, 'w') as f:
        f.write('\n'.join([
            'universe = vanilla', 'executable = %s' % job,
            'arguments = %s %s $(c0) $(c1)%s' % (outdir, tag, point),
            'transfer_input_files = %s,%s' % (packed, card),
            'should_transfer_files = YES', 'when_to_transfer_output = ON_EXIT',
            'transfer_output_files = %s_weights_$(c0).jsonl' % tag,
            'transfer_output_remaps = "%s_weights_$(c0).jsonl = %s/%s_weights_$(c0).jsonl"' % (tag, logs, tag),
            'output = %s/weights_$(c0).out' % logs, 'error = %s/weights_$(c0).err' % logs,
            'log = %s/condor.log' % logs, 'x509userproxy = %s' % proxyPath(a.proxy_hours),
            'request_memory = 1000', 'request_cpus = 1', 'request_disk = 1000000', EXCLUDE, '',
            'queue c0, c1 from (', '\n'.join('%d, %d' % (c, min(c + a.per_job - 1, last)) for c in starts), ')'])
                + '\n')
    print('%d jobs over chunks %d..%d, jdl %s' % (len(starts), first, last, path))
    if not a.dry_run:
        print(condorSubmit(path))


if __name__ == '__main__':
    main()
