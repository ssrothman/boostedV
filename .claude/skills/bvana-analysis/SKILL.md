---
name: bvana-analysis
description: Use when running or changing the columnar analysis in analysis/ (bvana) — writing a bvana YAML config, run.py over production tags or local NANO, cross-section normalisation (--lumi, rescale.py, xsec.yaml), analysis HTCondor jobs (condor.py run/study/scan), the studies/ scripts (including the generator-level studies/vpol), and the analysis unit tests. Plots: cms-kit cms-plotting with the entry points named here; producing the NANO: cms-production.
---

# bvana analysis

Reference: `analysis/README.md` (entry points, config keys, expression levels, output structure, scripts table) and
each module's / script's docstring (`--help`). This skill is the operating procedure. Check the scripts table before
writing a new script.

## Library
Logic lives in `analysis/bvana/` once; scripts (here and in `notes/<AN>/scripts/`) parse arguments, call it and
write outputs.
Search it before writing a function (`grep -n '^def ' analysis/bvana/<module>.py`; each module's docstring states its
conventions):
| Need | Module |
|---|---|
| spin-density matrix from decay angles; from E1C moments; joint matrix of two bosons | `spin.py`; `polar.py`; `joint.py` |
| intervals in the physical region | `intervals.py` |
| boosts into a jet-axis rest frame, angular helpers, neutrino pz | `frames.py`, `kinematics.py`, `neutrino.py` |
| EEC tables of the NANO, correlators from stored constituents | `eec.py`, `ceec.py`, `eecext.py` |
| truth matching; jet and lepton selections of ZX_careful | `truth.py`; `settledjet.py`, `jetstudy.py`, `b2bselect.py`, `bkgstudy.py` |
| configuration, expressions, regions, histograms, per-jet tables, the processor | `config.py`, `expr.py`, `region.py`, `histograms.py`, `tables.py`, `processor.py` |
| sample registry and normalisation, plotting | `samples.py`, `plotting.py` (`processes.yaml`) |
| condor submission | `utilities/condor.py` |

The second script that needs a piece of logic moves it here with a known-answer test; a new function is named in the
method card (*reuse*) before it is written.

## Permissions
- **Without asking:** local `run.py` (on `--files` or a `--tag`), `rescale.py`, studies and plotting scripts writing to
  scratch or `plots/`, unit tests; condor with `--dryrun`, `condor.py status`, `condor.py collect` with no job missing;
  and, within the budget of the plan the user approved (CLAUDE.md, *Resources*): real condor submissions
  (`run.py --backend condor`, `condor.py study|scan`) after a local smoke test and an inspected pilot job, and one
  `condor.py resubmit` of failed jobs.
- **Ask first:** condor submissions the approved plan does not cover or that would exceed its budget, a second
  resubmission of the same jobs, `collect --allow-missing`, editing `xsec.yaml` values, deleting anything under
  `analysis/work/` or `plots/`.
- **Generator-level study and AN jobs** (`studies/vpol/gen/submit_lhe.py`, `submit_templates.py`,
  `studies/vpol/submit_ttreco.py`, `notes/<AN>/scripts/submit_an.py`):
  - without asking: `submit_an.py` jobs; submissions and merges of samples in a plan the user approved; one
    resubmission of a failed or hung chunk; `condor_qedit` of requests and priorities; `condor_rm` of hung, duplicate
    or superseded jobs; merging a sample that misses at most 2.5% of its chunks (1 in 40), reported afterwards with
    the missing chunks and the cause;
  - ask first: productions outside an approved plan, a second resubmission of the same chunk, merging with more
    chunks missing, deleting or overwriting anything on EOS or in `vpolgen/`.
- **Never:** delete the production registry `simulation/production/work/<tag>/<sample>/merged/sample.json` (the inputs of
  `--tag`).

## Environment
```
source /uscms/home/srothman/nobackup/mambaforge/bin/activate dev      # coffea, awkward, hist, mplhep
cd /uscms_data/d3/srothman/boostedV/analysis
pip install --no-deps -e ..    # once per environment, and after pyproject.toml changes (bvana, utilities)
pip install --no-deps -e ../simon-cmsplot    # once per environment (cmsplot; submodule)
./build_eecs_py.sh             # once, and after changing simulation/EECs (pybind module in bvana/_ext/)
```
uproot's XRootD reads can fail in this env (`TypeError: integer argument expected for offset`): `xrdcp` the file to
scratch, or use the CMSSW python with `handler=uproot.source.xrootd.XRootDSource`.

## Procedure
1. **Config:** start from the closest file in `analysis/configs/` (settled selections of earlier studies: the paragraph under CLAUDE.md, *Project roles*);
   expression levels decide what a region cut drops (README table).
2. **Smoke test** on one local NANO: `python3 run.py CONFIG --files NAME=nano.root -o scratch.coffea` (xrdcp a merged
   file first); check the cutflow and a histogram before a full run.
3. **Full run** over tags: `python3 run.py CONFIG --tag TAG [...] --lumi PB -o OUT.coffea`. Large inputs: the same with
   `--backend condor [--files-per-job N --memory MB] --dryrun`, then (asking where *Permissions* requires it) without
   `--dryrun`, one job first whose output is inspected; `condor.py status
   work/NAME`, then `collect` (writes the `-o` path).
4. **Plots:** `cms-kit:cms-plotting`. Entry points that already follow it: `plot.py` (`--help`), `bvana/plotting.py`
   (`plot1d`, `plot2d`), `plotting/`. The process registry is `bvana/processes.yaml` (`cmsplot.Registry(
   bvana.plotting.REGISTRY)`); √s = 13.6 TeV; plots go under `plots/<name>/`.
5. **Record:** step results in the study file (and the AN when it is a step deliverable), other work in the matching
   journal (CLAUDE.md, *Project roles*): the config, input tags, lumi, command, output location, and the numbers. Outputs live under
   `plots/<name>/` (git-ignored).

## Normalisation
- `--lumi` (pb⁻¹) weights MC by σ·L / genEventSumw; every sample needs a cross section in `analysis/xsec.yaml` (13.6 TeV,
  with a cited `source`; `null` blocks normalisation on purpose: never fill a value without a source).
- Without `--lumi` the weight is genWeight alone; `rescale.py OUT --tag TAG --lumi PB -o OUT_lumi` normalises later and
  refuses an already-normalised output.
- ZX projections use `bvana.samples.PROJECTED_LUMI_PB` (300 fb⁻¹); the Vpol_tt_semi AN quotes per 100 fb⁻¹
  (`records.LUMI`, analysis/studies/vpol/records.py). Plot labels take fb⁻¹.

## Analysis condor (`condor.py`)
- Needs a valid proxy (`voms-proxy-init -voms cms`; ask the user to run it as `! ...`).
- The code is snapshotted at submission (bvana and the script; `run` jobs also ship `bvana/_ext`, `study`/`scan` jobs do
  not): finish edits, and for `run` rebuild the pybind module first; later edits do not reach submitted jobs.
- A finished job's output can take up to 10 min (NFS) to appear on the submit host: `status` may list it as missing
  meanwhile. Resubmit options: `--memory`, `--chunksize` (peak memory grows with the chunk size).
- Sizing, `/loop` monitoring and idle jobs: `general-kit:batch-jobs`.

## Tests
- Tests are for library numerics and algorithms, each against a known answer (an analytic value, an injected truth, an
  independent implementation); none for configuration, wiring, formatting or scripts.
- Run the affected test modules: `python3 -m unittest tests.test_<module>` (from `analysis/`). Real-file checks:
  `ANALYSIS_TEST_NANO`, `ANALYSIS_TEST_EECNANO`, `ANALYSIS_TEST_STEP6NANO`.
- The full suite (`python3 -m unittest discover -s tests`) peaks at ~4.8 GB and is OOM-killed on a loaded LPC node:
  exit 137, output stops mid-dots, no `Ran N tests` line. Capture the output to a file and check the exit code; on 137
  check `free -g` and rerun before suspecting the code.
- Mutation checks only when a specific test is in doubt: `general-kit:mutation-testing` (`mutate.py` on a scratch copy).

## Review
`general-kit:review-dialogue`; review file `reviews/<YYYYMMDD>-<topic>.md`, or
`<AN>/reviews/agent-review-<N>-<topic>.md` for AN work packages.
