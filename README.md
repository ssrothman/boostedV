# boostedV

Energy correlators of boosted hadronic bosons in CMS Run 3: earlier studies of jets recoiling against a Z→ℓℓ boson, now
the spin-density matrix of the hadronic W in semileptonic tt̄. A CMSSW workflow that writes a custom NANO with
energy-correlator tables and histograms, a columnar analysis of it, generator-level studies, and the analysis notes.

## Layout
| Path | Content |
|---|---|
| `simulation/` | CMSSW packages (submodules `EECs`, `EECDataFormats`, `JetSetup`, `EventSelection`), cmsRun configs (`configs/`), batch production (`production/`), `generate.py` (regenerates the ZX_careful configs and manifests), `NANO.md`, `JOURNAL.md` |
| `analysis/` | the columnar analysis `bvana` (`README.md`), studies (`studies/vpol/`: the W-polarization generator production and records), plotting scripts, `xsec.yaml`, `SENSITIVITY_JOURNAL.md` |
| `notes/` | analysis notes, each with the `make_*.py` scripts that generate its tables, numbers and figures |
| `literature/` | the HEP literature pipeline: INSPIRE/HEPData tools, prompts, corpus, verified per-paper notes, syntheses |
| `planning/` | plans of work in progress (`<topic>_plan.md`, deleted when done), `plan.tex`, the samples table |
| `reviews/` | review dialogues of changes outside a study (an-writing skill, *Reviews*) |
| `utilities/` | Python shared by production and analysis (LPC condor helpers) |
| `archive/` | configs of productions that no longer exist, kept for provenance |
| `plots/`, `testdata/` | git-ignored: every plot and figure; local MiniAOD copies for development |

The current study, its AN, configurations and journals: CLAUDE.md, *Current study* (the one list of those names).
Status and plans: the study's status file, `TODO.md` (our work list), `OPEN_QUESTIONS.md` (questions for
POGs and decisions).

## Setup
`pip install --no-deps -e .` in the mambaforge `dev` env makes `bvana`, `utilities` and `cmsplot` importable; which
environment each part needs: CLAUDE.md, *Environments*.

## Tooling
Procedures live in Claude Code skills (`.claude/skills/<name>/SKILL.md`), readable by people too:
| Skill | For |
|---|---|
| `cmssw-dev` | building and testing the CMSSW packages, new configuration parameters, submodule commits |
| `cms-production` | batch production on CRAB/condor: manifests, submission, failure triage, merging, staging |
| `cms-datasets` | DAS, rucio, McM, GlobalTags, certification JSONs and luminosity |
| `bvana-analysis` | running the columnar analysis, normalisation, analysis condor jobs, tests |
| `cms-plotting` | every plot: mplhep CMS style, process registry, ratio pads, uncertainties; helper package `cmsplot` |
| `an-writing` | the analysis note: review cycles (`human-review-N.md`, agent reviews as `agent-review-N-*.md` dialogues), build, generated numbers (`anNumbers.py`), figures, style |
| `pog-recommendations` | POG recommendations, the local doc mirrors, correction-file versions, POG questions |
| `literature` | literature searches, extraction and verification, citations |

Also in `.claude/`: `settings.json` (the generic `dataviz` skill turned off, read-only command allowlist, hooks) and
two hooks: `hooks/block_eos_fuse.py` blocks any access to the EOS FUSE mount (EOS is read via xrootd only), and
`hooks/allow_safe_workflow.py` approves the commands the skills allow without asking (dry runs, status, tests). Sub-agent
definitions in `.claude/agents/`: `lit-extractor`, `lit-verifier` (literature pipeline), `reviewer` (adversarial
review of a change and its results) and `an-reader` (reader review of the analysis note); both write their findings to a
review file and follow up on the replies until every item is resolved. LaTeX builds use `.vscode/latexmkrc` (intermediates in `.latex-build/`).
