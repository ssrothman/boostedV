# CLAUDE.md

How to work (principles, work packages, code, documents, reviews, plans, git) is in
the user-level `~/.claude/CLAUDE.md`; this file holds only what is specific to boostedV.

## Project overview
boostedV: energy correlators of boosted hadronic bosons in CMS Run 3. A CMSSW workflow (`simulation/`) writes a custom
NANO with energy-correlator tables, the columnar analysis `bvana` (`analysis/`) reads it, generator-level studies
(`analysis/studies/`) produce their own samples, and the results go into an analysis note (`notes/`). Layout:
`README.md`. Work list: `TODO.md`.

## Project roles
Every pointer to the current study, and every path the plugin skills need, is in this table. Skills and READMEs refer
to the roles, not to the names. A new study, or a study that changes shape, changes this table and the code pointers
under it, and nothing else in this file.
| Role | Now |
|---|---|
| status file (objectives, scope, conventions, steps) | `Vpol_tt_semi.md` |
| plan of the current iteration | `planning/Vpol_tt_semi_plan.md` |
| plans directory | `planning/` |
| questions for the user, and decisions made | `Vpol_tt_semi_QUESTIONS.md` |
| open questions for others (POGs) | `OPEN_QUESTIONS.md` |
| journals | `Vpol_tt_semi_JOURNAL.md` (the study), `simulation/JOURNAL.md` (productions, CMSSW), `simulation/EECs/JOURNAL.md` |
| document (directory, main file) | `notes/Vpol_tt_semi_AN/`, `Vpol_tt_semi_AN.tex` |
| document figures (only those the document includes; PDFs tracked) | `notes/Vpol_tt_semi_AN/figures/` |
| bibliography of the document | `notes/Vpol_tt_semi_AN/bib/references.bib` |
| plots directory (git-ignored; the document's other figures: `plots/Vpol_tt_semi_AN/figures/`) | `plots/` |
| reviews directory (reviews outside a document) | `reviews/` |
| library (tested backbone code) | `analysis/bvana/` |
| production configurations | `simulation/configs/Vpol_tt_semi_<step>.yaml` |
| sample manifests | `simulation/production/samples_Vpol_tt_semi_<step>.yaml` |
| literature directory | `literature/` (`corpus.md`, `notes/`, `reports/`, `surveys/`, `refs.bib`, cache `.cache/`) |
| claims index | `~/nobackup/simon-claims-index/` |
| process registry (cmsplot) | `analysis/bvana/processes.yaml` |
| safe-command rules | `.claude/safe_commands.json` |
| cms-kit options | `.claude/cms_kit.json` |
| POG documentation mirrors | `~/nobackup/cms-wikis/` (git mirrors `muo-wiki`, `egmdocs`, `gen_documentation`, `cms-ppd`, `cms-analysis-corrections`; `jme-docs/` is a crawl; SSO pages with `sso_login.py` there) |
| DAS cache for scripts | `planning/das_cache.json` |
| documentation check | `python3 tools/check_docs.py` |

Code pointers to the same: `notes/Vpol_tt_semi_AN/scripts/anPaths.py` (`FIGURES`, `PLOTS`; the AN's layout:
`GENERATED`, `DATA`), the figures comment and exception in the root `.gitignore`. Earlier studies (frozen): Vpol (`Vpol.md`, `notes/Vpol_AN/`), ZX_careful
(`ZX_careful.md`, `notes/ZX_careful_AN/`, settled configuration `analysis/configs/ZX_careful_step7.yaml`).

## Environments
| Environment | Setup | For |
|---|---|---|
| mambaforge `dev` | `source /uscms/home/srothman/nobackup/mambaforge/bin/activate dev` | `bvana`, `cmsplot`, analysis and plotting scripts and tests, `correction summary` |
| cmsenv | `cd /uscms_data/d3/srothman/eecdev/CMSSW_15_0_22/src && eval $(scramv1 runtime -sh)` | scram, cmsRun, `test_analysisConfig`, `edmProvDump`; with `source /cvmfs/cms.cern.ch/common/crab-setup.sh` after it: `status.py`, `merge.py`, crab |
| coffea container | `/cvmfs/unpacked.cern.ch/registry.hub.docker.com/coffeateam/coffea-almalinux9:2026.11.0-py3.13` (`IMAGE` in `analysis/condor.py`) | every analysis condor job |
| LCG view | `source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh` | generator jobs (`analysis/studies/vpol/gen/`) |
| system `python3` | none | plugin hooks and tools, `tools/check_docs.py`, `test_generate` |

The dev env lives in `~/nobackup` and is not on the workers: code that runs on condor must work in the coffea
container or an LCG view.

## Resources
- Batch work follows `general-kit:batch-jobs`; the budget of the approved plan is the limit for submissions without
  asking (productions and analysis condor runs included; the project skills list what still needs asking).
- `brilcalc` is `~/.local/bin/brilcalc` on the brilconda Python of cvmfs (recipe: `make_lumi.py` of the AN).
- EOS is read only through xrootd (`root://cmseos.fnal.gov//store/...`), never through the FUSE mount (a hook
  enforces it). Check `eosquota` (and `eosquota -g lpcpfnano`) before a production; never fill a quota.
- The home area has a 3 GB quota: scratch and downloads go to `/uscms_data/d3/srothman/vpolgen/scratch_claude/`.
- Long processes run on condor, never on the login node.

## Tooling
Plugins from `simon-claude-marketplace` (each clone: `claude plugin install cms-kit@simon-claude-marketplace --scope
project`): `general-kit` (research, bibliography, review-dialogue, technical-note, mutation-testing, batch-jobs,
project-scaffold; agents reviewer, skeptical-reader, source-extractor, source-verifier; safe-command hook) and
`cms-kit` (cms-plotting, cms-datasets, pog-recommendations, cms-grid-production, eos-xrootd, cmssw-dev, hep-sources,
hepdata, nanoaod-skimming, awkward; EOS FUSE hook).

Project skills in `.claude/skills/` add the boostedV specifics and name the plugin skills to load with them:
`an-writing`, `bvana-analysis`, `cms-production`, `cmssw-dev`. A failure met while using a plugin skill is recorded
in that skill's *Gotchas* in the marketplace repository (`~/nobackup/simon-claude-marketplace`). A change to a
skill's permission list needs the same change in `.claude/safe_commands.json`.
