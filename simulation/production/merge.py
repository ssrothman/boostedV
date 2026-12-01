#!/usr/bin/env python3
"""Merges one sample's job outputs (run inside cmsenv).

Usage: merge.py --tag T SAMPLE [SAMPLE ...] [--recover-tag R] [--allow-missing] [--stage]
       merge.py --dir OUTDIR --out LOCALDIR [--data]          (any directory of job outputs)

Writes into <work>/<tag>/<sample>/merged/ (or --out):
  hists.root          hadd of every complete job's histogram file
  sample.json         jobs used and missing, NANO file list, Events written, and for MC the Runs-tree sums
                      genEventCount/genEventSumw/genEventSumw2 over the same jobs
  processedLumis.json (data) run -> lumi ranges from the NANO LuminosityBlocks trees
--stage copies merged/ to <outDir>/merged/ on EOS.
--recover-tag R: for samples that also exist under tag R, the jobs of T that are missing are taken to be redone
by the jobs of R (a rerun of exactly their inputs); R's jobs are listed in sample.json as RECOVER_OFFSET + index.
Every job of R must be complete, T must have missing jobs, and no lumi section may appear both in R and in the kept jobs of T
(or twice in R): that would mean R reran input that T had processed.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import outputs  # noqa: E402

WORK = os.path.join(HERE, 'work')
RECOVER_OFFSET = 100000
GEN_SUMS = ('genEventCount', 'genEventSumw', 'genEventSumw2')


def lumiRanges(pairs):
    """{run: [[first, last], ...]} from (run, lumi) pairs, in certification-JSON form."""
    out = {}
    for run, lumi in sorted(set(pairs)):
        r = out.setdefault(str(run), [])
        if r and r[-1][1] == lumi - 1:
            r[-1][1] = lumi
        else:
            r.append([lumi, lumi])
    return out


def nanoSummary(nanoFiles, isMC):
    """(summary dict, processed lumi ranges for data or None, [set of (run, lumi)] per file)."""
    import uproot
    summary = {'eventsWritten': 0}
    if isMC:
        summary.update({k: 0 for k in GEN_SUMS})
    perFile = []
    for f in nanoFiles:
        # CMSSW's uproot has no fsspec-xrootd, so remote files go through the XRootD bindings directly.
        kw = {'handler': uproot.source.xrootd.XRootDSource} if f.startswith('root://') else {}
        with uproot.open(f, **kw) as nano:
            summary['eventsWritten'] += nano['Events'].num_entries
            if isMC:
                runs = nano['Runs'].arrays(list(GEN_SUMS), library='np')
                for k in GEN_SUMS:
                    summary[k] += runs[k].sum().item()
            lb = nano['LuminosityBlocks'].arrays(['run', 'luminosityBlock'], library='np')
            perFile.append(set(zip(lb['run'].tolist(), lb['luminosityBlock'].tolist())))
    lumis = lumiRanges(set().union(*perFile)) if not isMC else None
    return summary, lumis, perFile


def sharedLumis(groupA, groupB):
    """Sorted (run, lumi) pairs processed in both groups of files (each a list of per-file sets), or twice within groupB."""
    seenB, twice = set(), set()
    for s in groupB:
        twice |= seenB & s
        seenB |= s
    return sorted((set().union(*groupA) & seenB) | twice)


def merge(outDir, localOut, isMC, expected=None, allowMissing=False, meta=None, recover=None):
    """Merges the complete jobs under outDir into localOut; returns the sample.json dict.
    recover = (outDir, expected) of a rerun whose jobs replace the missing jobs of outDir."""
    jobs, incomplete = outputs.pairJobs(outputs.listRoot(outDir))
    if not jobs:
        raise RuntimeError('no complete jobs under %s' % outDir)
    missing = sorted(set(expected) - set(jobs)) if expected is not None else incomplete
    unexpected = sorted(set(jobs) - set(expected)) if expected is not None else []
    if unexpected:
        raise RuntimeError('outputs of jobs that were not submitted: %s' % unexpected)
    replaced = []
    if recover is not None:
        rDir, rExpected = recover
        rJobs, rIncomplete = outputs.pairJobs(outputs.listRoot(rDir))
        if not missing:
            raise RuntimeError('recovery jobs given but no job of %s is missing' % outDir)
        if sorted(rJobs) != sorted(rExpected) or rIncomplete:
            raise RuntimeError('recovery jobs incomplete: missing %s, incomplete %s'
                               % (sorted(set(rExpected) - set(rJobs)), rIncomplete))
        jobs = {**jobs, **{RECOVER_OFFSET + i: j for i, j in rJobs.items()}}
        replaced, missing = missing, []
    if missing and not allowMissing:
        raise RuntimeError('%d jobs missing (%s); rerun after resubmission or pass --allow-missing'
                           % (len(missing), missing[:20]))
    idx = sorted(jobs)
    nano = [jobs[i]['nano'] for i in idx]
    summary, lumis, perFile = nanoSummary(nano, isMC)
    if replaced:
        # Assumes each input lumi section lies in a single input file, so a lumi in two jobs means rerun input.
        rec = [k for k, i in enumerate(idx) if i >= RECOVER_OFFSET]
        shared = sharedLumis([perFile[k] for k in range(len(idx)) if k not in rec], [perFile[k] for k in rec])
        if shared:
            raise RuntimeError('recovery jobs share %d lumi sections with the kept jobs or each other, e.g. %s'
                               % (len(shared), shared[:5]))
    os.makedirs(localOut, exist_ok=True)
    hists = os.path.join(localOut, 'hists.root')
    subprocess.run(['hadd', '-f', hists] + [jobs[i]['hists'] for i in idx], check=True,
                   stdout=subprocess.DEVNULL)
    info = dict(meta or {}, isMC=isMC, jobs=idx, missing=missing, replacedJobs=replaced, nanoFiles=nano, **summary)
    with open(os.path.join(localOut, 'sample.json'), 'w') as f:
        json.dump(info, f, indent=1)
    if lumis is not None:
        with open(os.path.join(localOut, 'processedLumis.json'), 'w') as f:
            json.dump(lumis, f)
    return info


def expectedOrFail(workDir):
    """The submitted job indices; without them a job that wrote nothing would go unnoticed."""
    expected = outputs.expectedJobs(workDir)
    if expected is None:
        raise RuntimeError('%s: no job list (CRAB: run status.py first)' % workDir)
    return expected


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('samples', nargs='*')
    ap.add_argument('--tag')
    ap.add_argument('--recover-tag', help='tag of a rerun of the failed jobs, see above')
    ap.add_argument('--dir', help='merge an arbitrary output directory (with --out)')
    ap.add_argument('--out')
    ap.add_argument('--data', action='store_true', help='with --dir: the outputs are data')
    ap.add_argument('--allow-missing', action='store_true')
    ap.add_argument('--stage', action='store_true', help='copy merged/ next to the job outputs on EOS')
    args = ap.parse_args()
    if args.dir:
        if not args.out or args.samples or args.tag:
            ap.error('--dir needs --out and no samples or --tag')
        info = merge(args.dir, args.out, not args.data, allowMissing=True)
        print('%d jobs merged into %s' % (len(info['jobs']), args.out))
        return
    if not args.tag or not args.samples:
        ap.error('give --tag and samples')
    for name in args.samples:
        workDir = os.path.join(WORK, args.tag, name)
        sub = outputs.submission(workDir)
        outDir = sub['outDir']
        localOut = os.path.join(workDir, 'merged')
        recover = None
        if args.recover_tag:
            rWork = os.path.join(WORK, args.recover_tag, name)
            if os.path.isdir(rWork):
                recover = (outputs.submission(rWork)['outDir'], expectedOrFail(rWork))
        info = merge(outDir, localOut, sub['isMC'], expectedOrFail(workDir), args.allow_missing,
                     meta={'sample': name, 'tag': args.tag, 'outDir': outDir}, recover=recover)
        print('%s: %d jobs merged (%d replaced by recovery), %d missing -> %s'
              % (name, len(info['jobs']), len(info['replacedJobs']), len(info['missing']), localOut))
        if args.stage:
            for f in sorted(os.listdir(localOut)):
                subprocess.run(['xrdcp', '-f', os.path.join(localOut, f), '%s/merged/%s' % (outDir, f)], check=True)


if __name__ == '__main__':
    main()
