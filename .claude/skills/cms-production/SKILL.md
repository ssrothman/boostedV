---
name: cms-production
description: Use for any batch production of the boostedV CMSSW workflow (CRAB or LPC HTCondor) in simulation/production — writing or regenerating a sample manifest, dry runs, submitting under a tag, checking status, triaging failed jobs, resubmitting or recovering, merging, staging to EOS, and recording the production. Not for building or testing the CMSSW packages themselves.
---

# CMS batch production

Tools: `simulation/production/` (reference: its `README.md` — file roles, tag layout, provenance, manifest fields,
merge semantics, tests). This skill is the operating procedure.

## Permissions
- **Without asking:** `submit.py --dryrun`, `status.py` (no `--resubmit`), reading logs and triaging, `merge.py` when
  no job is missing, then `merge.py --stage`.
- **Ask first, every time:** real submissions, `status.py --resubmit` / `crab resubmit`, `merge.py --allow-missing`,
  `--recover-tag`, `submit.py --allow-dirty`, a recovery manifest, anything that deletes or moves files on EOS or in
  `production/work/`. Past answers do not carry over to a new tag.
- **Never** delete `production/work/`: `work/<tag>/<sample>/merged/sample.json` is the sample registry `analysis/run.py
  --tag` and `analysis/condor.py study` read; it is the only part of `work/` in git (commit it after each merge). Only `--stage`d tags have a copy on EOS (`<outDir>/<sample>/merged/`;
  steps 6 and 6b as of 2026-12-01); others are rebuilt with `merge.merge(outDir, ...)` under cmsenv.

## Environment
```
cd /uscms_data/d3/srothman/eecdev/CMSSW_15_0_22/src && eval $(scramv1 runtime -sh)   # cmsenv
source /cvmfs/cms.cern.ch/common/crab-setup.sh                                       # same shell, after cmsenv
cd /uscms_data/d3/srothman/boostedV/simulation/production
```
- `status.py` and `merge.py` need both, in that order. Without cmsenv, CRABAPI fails (`No module named 'past'`) and
  `crab status` says `CMSSW is missing`.
- Proxy: `voms-proxy-init -voms cms -valid 192:00` (submit.py needs ≥ 24 h left); CRAB also needs
  `crab createmyproxy --days 30`. Both ask for the grid pass phrase: ask the user to run them as `! <command>`.
- The CMSSW libraries must be built from the commits being produced (scram in the eecdev area; cmssw-dev skill). A condor tag reuses its
  first tarball, so rebuilt libraries need a new tag (submit.py refuses a changed code state).

## Procedure
1. **Manifest.** Generated chains (ZX_careful): write `make_step<N>_samples.py`, add it to `manifestSteps` in
   `simulation/generate.py`, run `python3 generate.py --what manifests`, then `--check` (also `--what configs` if the
   analysis YAML changed) and `python3 -m unittest test_generate`. Hand-written manifests (Vpol_tt_semi): follow the
   README's manifest fields. Size jobs with
   *Job sizing* below. Commit everything first: submissions record provenance and refuse a dirty tree.
2. **Dry run:** `./submit.py MANIFEST --tag YYYYMMDD_<desc> --dryrun [--only NAME ...]` (goes to `work/dryrun/`). CRAB:
   every test job must exit 0; its runtime estimates come from a tiny test and mean nothing. Report and ask to submit.
3. **Submit** (after the user's OK): the same without `--dryrun`.
4. **Monitor:** `./status.py --tag TAG [SAMPLE ...]`. Triage every failure (below) before proposing a resubmit. Running
   jobs are checked too: `condor_q -name <schedd> <cluster> -af JobCurrentStartDate RemoteUserCpu` gives the wall and CPU
   time. A job past 2× its expected time (*Job sizing*) or below 50% CPU efficiency is investigated (inputs, logs via
   `condor_tail`), not waited on.
5. **Merge:** `./merge.py --tag TAG NAME ... --stage` once complete. CRAB needs a `status.py` run first (it saves the
   job list). Missing jobs: report counts and causes, then ask about `--allow-missing` or a recovery tag.
6. **Record:** commit the new `merged/sample.json` files (when the user asks for commits); in `simulation/JOURNAL.md` (newest at the end, with an anchored line in its contents list): tag, manifest, boostedV and
   submodule commits, jobs per sample, failures with exit codes and causes, the user's decisions, merged counts
   (`eventsWritten`, genEventSumw vs DAS), and the EOS location. Update the study file for a step production.

## Failure triage
Logs: condor `work/<tag>/<sample>/logs/job_<cluster>_<proc>.{out,err}`; CRAB `crab status --verboseErrors -d <task dir>`.
| Exit / symptom | Meaning | Action |
|---|---|---|
| 8001 in an SRothman producer, same job every attempt | a deterministic code exception on one event | resubmitting is useless: reproduce locally on that event, fix, then a recovery tag or `--allow-missing` (ask) |
| 8028 at `cmsdcadisk.fnal.gov` on every retry | an unreadable input file at FNAL | blacklisting T1_US_FNAL pushes jobs to CSCS (below); ask |
| 60328 / FTS HTTP 500 from T2_CH_CSCS | stage-out CSCS → T3_US_FNALLPC never succeeds | do not let jobs run at CSCS; rerun those inputs on condor (`--recover-tag`) |
| 50664 at T3_US_FNALLPC | wall limit (18–21 h at ~45% CPU there, ~2 h at T1) | smaller jobs, or avoid the T3 |
| 50660 / memory kill | above `maxMemoryMB` 2500 (crabBackend) | `crab resubmit --maxmemory 5000 -d <task>` (CRAB caps 5000 MB/core; ask); condor `request_memory` is also 2500 |
| HTTP 500 on `crab resubmit` | a second resubmit while one is still processed | wait, then retry once |
| condor job held | see `condor_q -name <schedd> -af HoldReason` | fix the cause, then `status.py --resubmit` (ask) |

**Recovery of CRAB failures on condor:** a file list of the failed jobs' inputs (as `recover_step6/`), a
`samples_..._recover.yaml` with `input: {fileList: ...}`, `backend: condor` and one file per job (as
`samples_ZX_careful_step6_recover.yaml`), submitted under a new tag R, then
`merge.py --tag TAG --recover-tag R NAME` (it refuses overlapping lumis).

## LPC condor quirks
`condor_*` wrappers have no shebang (run via `sh`); cluster ids are unique only per schedd, so `condor_q`/`condor_rm`
need `-name <schedd>` (recorded in `condor.json`) and the cluster id goes before `-af`; schedds do not mount
`/cvmfs/cms-griddata` and transfer inputs only at job start, which is why submit.py snapshots job inputs. The CMSSW
python's uproot needs `handler=uproot.source.xrootd.XRootDSource` for EOS. `xrdfs ls -l`/`stat` print EOS times in UTC
(CST + 6 h). `JobPrio` orders jobs only within one schedd. `condor.log` contains binary bytes: `grep -a`. A job can upload
its output and then never exit (seen: 7 h at 7% CPU): check whether its output is already on EOS before treating it as
slow, and `condor_rm` it if so.

## Job sizing
Measured with `configs/default.yaml` (re-measure when the configuration changes much, e.g. constituents stored):
- MC: ~35 s per 1000 events on DY PTLL-400to600 (high-pT jets; inclusive is cheaper). A Summer22EE DY MLM file holds
  ~20k events on average, but sizes vary (731 and 2279 seen), so 5 files ≈ 1 h.
- Data: 9.4 ms per event on an LPC worker (Run2022F Muon), ~67k events per file, so 8 files ≈ 1.5 h.
- Start-up ~2.5 min per job (GlobalTag from Frontier, tarball). Histogram output ~55–60 MB per job; NANO ~1 kB per
  input event with constituents. Max RSS 2.3 GB seen with constituents (TT job 176: 4.7 GB).
- **Large submissions:**
  - Start a self-paced `/loop` (loop skill) right after submitting. Each tick checks progress, idle and held jobs, run
    time and CPU efficiency against the expectation, and the outputs; merge or collect as units complete.
  - Request the minimum resources, sized from measured use: the peak memory and disk of a test job or of finished jobs
    (condor.log `MemoryUsage`, `Disk (KB)`) with a margin of about 2×, never a round guess. An out-of-memory job costs
    more than the margin.
  - When many jobs stay idle, run `condor_q -better-analyze` on one. If they match only slots that would have to be
    drained, or few slots pass the memory or disk step, lower the request toward measured use × 2
    (`condor_qedit ... RequestMemory|RequestDisk`) and fix the default where it is set. If the pool is simply full, order
    the queue with `JobPrio` so that complete units (samples, tags) finish first.
- Aim for 1–2 h jobs, and always split into several parallel short jobs rather than one long job, also for a small
  pilot (`maxJobs: N` runs only the first N jobs): a long job loses everything to one failure and hides slow input.
- Inputs not at FNAL stream over xrootd at a few % CPU efficiency. Check `rucio replica list file` for the first files;
  without a US disk replica use one file per job (2024 pilot: 15 files of `TWminustoLNu2Q`, only at RAL/RWTH, in one job
  ran 3.6% CPU-efficient and was killed after 39 h).
