---
name: cms-production
description: Use for any batch production of the boostedV CMSSW workflow (CRAB or LPC HTCondor) in simulation/production — its tools (submit.py, status.py, merge.py), manifests, tags, permissions, the registry of merged samples, measured job sizes, and recording the production. Adds the boostedV specifics to cms-kit cms-grid-production and general-kit batch-jobs. Not for building or testing the CMSSW packages themselves.
---

# CMS batch production

Load `cms-kit:cms-grid-production` (proxies, CRAB and LPC condor field knowledge, exit codes, input efficiency) and
`general-kit:batch-jobs` (job shape, sizing, monitoring, triage, recording). Tools: `simulation/production/` (reference:
its `README.md` — file roles, tag layout, provenance, manifest fields, merge semantics, tests). This skill is the
boostedV procedure.

## Permissions
- **Without asking:** `submit.py --dryrun`, `status.py` (no `--resubmit`), reading logs and triaging, `merge.py` when
  no job is missing, then `merge.py --stage`; and, within the batch and storage budget of the plan the user approved
  (CLAUDE.md, *Resources*): real submissions of the samples that plan names, after the known-answer run and a pilot
  job whose output was inspected, and one `status.py --resubmit` / `crab resubmit` of failed jobs per tag.
- **Ask first:** a submission the approved plan does not cover or that would exceed its budget, a second
  resubmission of the same jobs, `merge.py --allow-missing`, `--recover-tag`, `submit.py --allow-dirty`, a recovery
  manifest, anything that deletes or moves files on EOS or in `production/work/`. Past answers do not carry over to
  a new tag.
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
   every test job must exit 0; its runtime estimates come from a tiny test and mean nothing. Report, and ask to submit where
   *Permissions* requires it.
3. **Submit** (a pilot job first, its output inspected): the same without `--dryrun`.
4. **Monitor:** `./status.py --tag TAG [SAMPLE ...]`, and the batch-jobs monitoring of running jobs (the schedd is in
   the tag's `condor.json`). Triage every failure (below) before proposing a resubmit.
5. **Merge:** `./merge.py --tag TAG NAME ... --stage` once complete. CRAB needs a `status.py` run first (it saves the
   job list). Missing jobs: report counts and causes, then ask about `--allow-missing` or a recovery tag.
6. **Record:** commit the new `merged/sample.json` files (when the user asks for commits); in `simulation/JOURNAL.md` (newest at the end, with an anchored line in its contents list): tag, manifest, boostedV and
   submodule commits, jobs per sample, failures with exit codes and causes, the user's decisions, merged counts
   (`eventsWritten`, genEventSumw vs DAS), and the EOS location. Update the study file for a step production.

## Failure triage
Logs: condor `work/<tag>/<sample>/logs/job_<cluster>_<proc>.{out,err}`; CRAB `crab status --verboseErrors -d <task dir>`.
Exit codes, held jobs and the CSCS/FNAL site problems: `cms-kit:cms-grid-production` (its CRAB and LPC condor
references). Here:
- memory: `maxMemoryMB` is 2500 (crabBackend) and condor `request_memory` 2500;
- held or failed condor jobs are resubmitted with `status.py --resubmit` (once without asking, *Permissions*).

**Recovery of CRAB failures on condor:** a file list of the failed jobs' inputs (as `recover_step6/`), a
`samples_..._recover.yaml` with `input: {fileList: ...}`, `backend: condor` and one file per job (as
`samples_ZX_careful_step6_recover.yaml`), submitted under a new tag R, then
`merge.py --tag TAG --recover-tag R NAME` (it refuses overlapping lumis).

## Job sizing
Measured with `configs/default.yaml` (re-measure when the configuration changes much, e.g. constituents stored):
- MC: ~35 s per 1000 events on DY PTLL-400to600 (high-pT jets; inclusive is cheaper). A Summer22EE DY MLM file holds
  ~20k events on average, but sizes vary (731 and 2279 seen), so 5 files ≈ 1 h.
- Data: 9.4 ms per event on an LPC worker (Run2022F Muon), ~67k events per file, so 8 files ≈ 1.5 h.
- Start-up ~2.5 min per job (GlobalTag from Frontier, tarball). Histogram output ~55–60 MB per job; NANO ~1 kB per
  input event with constituents. Max RSS 2.3 GB seen with constituents (TT job 176: 4.7 GB).
- Sizing rules, `/loop` monitoring (`jobstat.py`) and idle jobs: `general-kit:batch-jobs`. `maxJobs: N` in a manifest
  runs only the first N jobs (a pilot).
- Inputs not at FNAL stream over xrootd at a few % CPU efficiency. Check `rucio replica list file` for the first files;
  without a US disk replica use one file per job (2024 pilot: 15 files of `TWminustoLNu2Q`, only at RAL/RWTH, in one job
  ran 3.6% CPU-efficient and was killed after 39 h).
