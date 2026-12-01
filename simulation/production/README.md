# Batch production

Runs `../configs/eecNano_cfg.py` (or, per sample with `cmsswConfig: lheNano_cfg.py`, the unselected LHE NANO of
`../configs/lheNano_cfg.py`) over whole datasets on CRAB or LPC HTCondor, then merges the outputs per sample.

| File | Role |
|---|---|
| `samples.yaml` | manifest: one entry per sample (dataset or file list, MC/data, GlobalTag, analysis YAML, lumi mask, backend, splitting; optional `cmsswConfig`, `writeConstituents` (default false: cmsRun `writeConstituents=1`) and `lheVptMax`) |
| `samples_ZX_careful_<step>.yaml` | ZX_careful productions. Step 1 is hand-written (not submitted); the others are written by `make_step<N>_samples.py`, run in order by `../generate.py --what manifests` (`--check` compares them with the committed files; step 6 needs the deleted step-4 merge registry and is skipped). `_step6_recover.yaml` reruns the failed step-6 CRAB jobs on condor from `recover_step6/`; `_step6b.yaml` is the step-6 reprocessing |
| `samples_zxb2b_bkg.yaml` | ZX_test production (background completion) |
| `samples_zxall.yaml`, `samples_lhe.yaml` | prepared, never submitted: all 30 ZX_test samples; unselected LHE NANO of ZZ/WZ -> 2l2q and DY PTLL-200to400/400to600/600 (truth rho) |
| `samples.schema.yaml`, `manifest.py` | schema and loader; the loader also validates every referenced analysis YAML |
| `submit.py` | submits samples under a tag; records provenance |
| `crabBackend.py` | one CRAB task per sample |
| `condorBackend.py`, `job.sh` | DAS file list in chunks, CMSSW tarball on EOS, one condor job per chunk (LPC helpers shared with the analysis: `../../utilities/condor.py`) |
| `status.py` | progress; `--resubmit` resubmits failed jobs |
| `merge.py` | hadd of the histogram files, NANO bookkeeping (`sample.json`), processed lumis for data |
| `compareOutputs.py` | object-by-object comparison of two NANO or histogram files |
| `test_production.py`, `test_merge.py` | tests |

## Workflow
```
cd /uscms_data/d3/srothman/eecdev/CMSSW_15_0_22/src && cmsenv
source /cvmfs/cms.cern.ch/common/crab-setup.sh       # for CRAB samples
voms-proxy-init -voms cms -valid 192:00               # submit.py needs >= 24 h left
crab createmyproxy --days 30                          # CRAB only; asks for the grid pass phrase, so run it interactively
cd .../simulation/production
./submit.py samples.yaml --tag 20261112_dyMLM [--only NAME ...] [--dryrun]
./status.py --tag 20261112_dyMLM [--resubmit]
./merge.py --tag 20261112_dyMLM NAME ... [--stage] [--allow-missing] [--recover-tag R]
```
`status.py` (CRAB) needs `cmsenv` and then `crab-setup.sh` in the same shell. Without `cmsenv` the system `/usr/bin/python3` is used and CRABAPI fails with `ModuleNotFoundError: No module named 'past'`; a bare `crab status` fails with `CMSSW is missing. You must do cmsenv first`. Non-interactive: `cd /uscms_data/d3/srothman/eecdev/CMSSW_15_0_22/src && eval $(scramv1 runtime -sh) && source /cvmfs/cms.cern.ch/common/crab-setup.sh`.
- **Tag** is `YYYYMMDD_<desc>`. Outputs go to `<outputBase>/<tag>/<sample>/` on EOS (CRAB adds `<primary dataset>/<tag>/<timestamp>/0000/`), and local bookkeeping to `work/<tag>/` (git-ignored). A sample is submitted at most once per tag. A failed submission's directory is moved to `<sample>.failed<k>`.
- **Provenance** (`work/<tag>/provenance/`): the git hashes of boostedV and its submodules, the manifest, and each sample's analysis YAML. `submit.py` refuses a dirty tree unless `--allow-dirty`, in which case the diff is recorded.
- **Dry runs** go to `work/dryrun/<tag>/` and never block the real submission. condor: builds the tarball and the job list without uploading or submitting. CRAB: `crab submit --dryrun`.
- **Each job** writes `nano_<i>.root` and `hists_<i>.root`. A job counts as done only when both exist.
- **condor tarball**: `work/<tag>/cmssw.tgz` (copied to `<outputBase>/<tag>/`) is built at the first condor submission of a tag and reused, so rebuilt CMSSW libraries need a new tag. The code state it was built from (commits plus any uncommitted diff) is kept in `cmssw.tgz.state`. A later submission under the tag is refused if that state differs from the current one, or if the EOS copy's adler32 differs from the local tarball. Each sample's `condor.json` records the tarball's adler32. The cfg, analysis YAML and lumi mask are shipped per job and are always current.
- **condor clusters** are recorded in `condor.json` as `{cluster, schedd}`, because cluster ids are unique only per LPC schedd.

## Manifest fields
- `input`: `{dataset: <DAS name>}` or `{fileList: <file of LFNs/URLs>}` (condor only).
- `globalTag`:
  - central MC: the GT in the dataset name (`submit.py` warns on a mismatch);
  - data: the GT of the MiniAOD processing, from `edmProvDump`. For `Muon/Run2022F-22Sep2023-v2` that is `130X_dataRun3_PromptAnalysis_v1`.
- `lumiMask`: certification JSON for data (required), `''` for MC. Pin a dated directory under `/cvmfs/cms-griddata.cern.ch/cat/metadata/DC/`, not `latest/`.
- `splitting`: `files` (both backends) or `events` (CRAB `EventAwareLumiBased`), with `unitsPerJob`.
- `maxJobs`: `-1` for everything, N for a test run of the first N jobs.
- `lheVptMax` (optional, MC with `eecNano_cfg.py` or `leptonStudy_cfg.py`): passed to cmsRun; only events with LHE V pT below it
  are written, which makes an inclusive sample exclusive (the inclusive DY below the PTLL bins). `genEventSumw` still counts every event.

## Merging
`merge.py` uses exactly the complete jobs. It refuses if any expected job is missing (condor: `jobs.txt`; CRAB: the job list saved by the last `status.py`), unless `--allow-missing` is given. With `--tag`, it also refuses if there is no job list at all, which for CRAB means `status.py` has not been run yet.
`--recover-tag R` replaces the missing jobs of `--tag` by the jobs of tag R for the samples that exist there (a rerun of those jobs' inputs, e.g. CRAB failures redone on condor); it refuses if R has an incomplete job, if the sample has no missing job, or if a lumi section appears both in R and in the kept
jobs (or twice in R), which would mean R reran input that was already processed (assumes no input lumi spans two files: none
of the 28.5k lumis of 99 step-6b job outputs did). R's jobs appear in `sample.json` as 100000 + index, the replaced ones as `replacedJobs`.
- **`merged/hists.root`**: `hadd` of the histogram files.
  - Values and covariance (sums of w·h and w²·hhᵀ), `sumW`, `sumW2` and `nEvents` add.
  - The axis histograms and `axisTypes` are identical in every job and survive unchanged.
  - The test reproduces a single job to 1e-12.
- **`merged/sample.json`**: the jobs used and missing, the NANO files, the number of events written, and for MC the Runs-tree `genEventCount`/`genEventSumw`/`genEventSumw2` over the same jobs. Normalise with these sums, not with DAS event counts, so that missing jobs stay consistent.
- **`merged/processedLumis.json`** (data): the lumisections processed by the jobs used (from the NANO LuminosityBlocks trees), for brilcalc.
- `--stage` copies `merged/` next to the job outputs.

## Job sizing
Measured with `default.yaml`:
- **MC**: about 35 s per 1000 events locally on PTLL-400to600 (high-pT jets; inclusive events are cheaper). A Summer22EE DY MLM file holds about 20k events on average, but sizes vary (731 and 2279 seen), so 5 files make a job of about 1 h.
- **Data**: 9.4 ms per event on an LPC worker for Run2022F Muon, at about 67k events per file, so 8 files make a job of about 1.5 h.
- **Start-up**: about 2.5 min per job (GlobalTag from Frontier, tarball unpacking).
- **Output**: each job's histogram file is about 55–60 MB; the NANO depends on the selected events.

## Tests
```
python3 -m unittest -v test_production      # with crab-setup.sh sourced; seconds
python3 -m unittest -v test_merge           # about 5 min; set MERGE_TEST_DIR to cache the cmsRun outputs
```
`test_merge` splits `testdata/` files (DY PTLL-400to600 MC, and a 2000-event skim of 8 Run2022F lumis) into two jobs. It checks that the merge equals a single job over both halves (histograms, Runs sums, Events, processed lumis), and that merging only one half does not.
