---
name: cms-datasets
description: Use when finding or inspecting CMS datasets — DAS queries with dasgoclient (dataset names, events, files, size, status, release, parents, configs, runs and lumis), where a dataset is on disk (rucio), the McM request behind an MC sample, the GlobalTag of a MiniAOD, certification JSONs and luminosity (brilcalc), and copying single files for local tests.
---

# CMS datasets

## Access
- Grid proxy: `voms-proxy-info -timeleft` (seconds); if short, ask the user to run `! voms-proxy-init -voms cms -valid
  192:00` (it asks for the pass phrase).
- `dasgoclient` is `/cvmfs/cms.cern.ch/common/dasgoclient` (on PATH). Add `-json` for structured output.
- Scripts read `planning/das_cache.json` first (keys are the query strings; `make_samples_table.py` fills it); ad-hoc
  questions query DAS directly. Quote dataset names in queries and reports exactly.

## DAS queries
| Question | Query |
|---|---|
| datasets matching a pattern | `dataset=/TTto2L2Nu*/Run3Summer22EEMiniAODv4*/MINIAODSIM` (only VALID; `status=*` for all) |
| events, files, lumis, bytes | `summary dataset=<ds>` (`nevents`, `nfiles`, `nlumis`, `file_size`) |
| file list | `file dataset=<ds>` (LFNs); one file's events: `file file=<lfn> | grep file.nevents` |
| CMSSW release, request names | `release dataset=<ds>`, `config dataset=<ds>` (task names carry the McM prepid) |
| parent / child | `parent dataset=<ds>`, `child dataset=<ds>` (premix AODSIM often has no recorded parent) |
| sites with replicas | `site dataset=<ds>` (includes tape: use rucio for disk) |
| data runs and lumis | `run dataset=<ds>`; `file,run,lumi dataset=<ds> run=<r>` (file, run, lumi list); `lumi file=<lfn>` (`lumi dataset=... run=...` fails with a DAS parser error) |
| datasets of a run range | `dataset dataset=/Muon*/Run2022F*/MINIAOD` then `run` per dataset |

Normalisation never uses DAS event counts: production merges record genEventSumw over the jobs actually used
(cms-production).

## Disk availability (rucio)
```
source /cvmfs/cms.cern.ch/rucio/setup-py3.sh; export RUCIO_ACCOUNT=$USER
rucio replica list dataset cms:<ds>          # per block: RSE, files found / total; *_Tape RSEs are not readable by jobs
rucio rule list --did cms:<ds>               # who keeps it where, and until when
```
A dataset only on tape (or only at sites whose stage-out fails, see cms-production) needs a disk rule: creating one
(`rucio rule add`) uses quota and is visible to others — ask first.

## MC request provenance (McM, public REST, no login)
- The request that produced a dataset: `curl -s https://cms-pdmv-prod.web.cern.ch/mcm/public/restapi/requests/produces<ds>`
  (prepid, campaign, `input_dataset`, `member_of_chain`, `generator_parameters`, `fragment`); by prepid:
  `.../requests/get/<prepid>`.
- Walking `input_dataset` upwards stops at the DRPremix request (no recorded input), so the generator-level
  (wmLHEGS/GS) request — the generator cross section and filter efficiency in `generator_parameters` — is not reachable
  through the public API; McM search, XSDB and chained requests need CERN SSO: ask the user, or use the GEN group
  cross-section pages in the local mirror `~/nobackup/cms-wikis/gen_documentation/`. Generator cross sections are LO/NLO generator values, not the
  normalisation (`analysis/xsec.yaml` cites its sources).

## GlobalTag and provenance
- Central MC: the GT is in the dataset name (`130X_mcRun3_2022_realistic_postEE_v6`).
- Data: from the MiniAOD file itself, inside cmsenv: `edmProvDump root://cmsxrootd.fnal.gov/<lfn> | grep "globaltag:"`.
  Every process of the history (HLT, RECO, PAT) has its own; they are listed in processing order, and the MiniAOD GT is
  the PAT one, the last non-empty (`/Muon/Run2022F-22Sep2023-v2`: HLT `124X_dataRun3_HLT_v4`, RECO
  `124X_dataRun3_Prompt_v4`, PAT `130X_dataRun3_PromptAnalysis_v1`). `edmProvDump` also shows the processing history
  (`Processing History:`) and a collection's producing modules and their parameters.

## Certification and luminosity
- Golden JSONs: `/cvmfs/cms-griddata.cern.ch/cat/metadata/DC/Collisions<YY>/<date>/` — pin a dated directory, never
  `latest/`.
- brilcalc: brilws 3.9.4 is installed in `~/.local`; set up with `export PATH=$HOME/.local/bin:/cvmfs/cms-bril.cern.ch/brilconda310/bin:$PATH`.
  Then `brilcalc lumi -c web -u /fb --normtag /cvmfs/cms-bril.cern.ch/cms-lumi-pog/Normtags/normtag_PHYSICS.json -i <json>`,
  with `-i` the golden JSON or a production's `merged/processedLumis.json`.
- A year that `normtag_PHYSICS` does not cover yet (2025 and 2026 as of 2026-12-04) fails with "Failed to find data
  table". PPD's per-year Run 3 slides, linked from the PdmV Run 3 analysis TWiki, then recommend brilcalc without
  `--normtag` (online luminosity), and the AN says so. Public deck text can be read with
  `curl -sL https://docs.google.com/presentation/d/<id>/export/txt`.

## Copying files
`xrdcp root://cmsxrootd.fnal.gov/<lfn> <scratch or testdata/>` (any site via the redirector; `root://cmseos.fnal.gov/`
for EOS). Copies for development go in the git-ignored `testdata/`.
