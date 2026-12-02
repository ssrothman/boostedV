# boostedV

Energy correlators of boosted jets recoiling against a Z→ℓℓ boson in CMS Run 3: a CMSSW workflow that writes a custom
NANO with energy-correlator tables and histograms, a columnar analysis of it, and the analysis note.

## Layout
| Path | Content |
|---|---|
| `simulation/` | CMSSW packages (submodules `EECs`, `EECDataFormats`, `JetSetup`, `EventSelection`), cmsRun configs (`configs/`), batch production (`production/`), `generate.py` (regenerates the ZX_careful configs and manifests), `NANO.md`, `JOURNAL.md` |
| `analysis/` | the columnar analysis `bvana` (`README.md`), studies, plotting scripts, `xsec.yaml`, `SENSITIVITY_JOURNAL.md` |
| `notes/ZX_careful_AN/` | the analysis note and the `make_*.py` scripts that generate its tables, numbers and figures |
| `literature/` | the HEP literature pipeline: INSPIRE/HEPData tools, prompts, corpus, verified per-paper notes, syntheses |
| `planning/` | the study plan (`plan.tex`) and the samples table |
| `utilities/` | Python shared by production and analysis (LPC condor helpers) |
| `archive/` | configs of productions that no longer exist, kept for provenance |
| `plots/`, `testdata/` | git-ignored: every plot and figure; local MiniAOD copies for development |

Status and plans: `ZX_careful.md` (the current study), `TODO.md` (our work list), `OPEN_QUESTIONS.md` (questions for
POGs and decisions).

## Setup
`pip install --no-deps -e .` in the mambaforge `dev` env makes `bvana`, `utilities` and `cmsplot` importable; the
CMSSW dev area and the analysis environment are described in the skills below.

## Tooling
Procedures live in Claude Code skills (`.claude/skills/<name>/SKILL.md`), readable by people too:
| Skill | For |
|---|---|
| `cmssw-dev` | building and testing the CMSSW packages, new configuration parameters, submodule commits |
| `cms-production` | batch production on CRAB/condor: manifests, submission, failure triage, merging, staging |
| `cms-datasets` | DAS, rucio, McM, GlobalTags, certification JSONs and luminosity |
| `bvana-analysis` | running the columnar analysis, normalisation, analysis condor jobs, tests |
| `cms-plotting` | every plot: mplhep CMS style, process registry, ratio pads, uncertainties; helper package `cmsplot` |
| `an-writing` | the analysis note: build, generated numbers (`anNumbers.py`), figures, style |
| `pog-recommendations` | POG recommendations, the local doc mirrors, correction-file versions, POG questions |
| `literature` | literature searches, extraction and verification, citations |

Also in `.claude/`: `settings.json` (the generic `dataviz` skill turned off, read-only command allowlist, hooks) and
`hooks/block_eos_fuse.py`, which blocks any access to the EOS FUSE mount (EOS is read via xrootd only). LaTeX builds
use `.vscode/latexmkrc` (intermediates in `.latex-build/`).
