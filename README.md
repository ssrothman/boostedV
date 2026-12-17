# boostedV

Energy correlators of boosted hadronic bosons in CMS Run 3: earlier studies of jets recoiling against a Z→ℓℓ boson, now
the spin-density matrix of the hadronic W in semileptonic tt̄. A CMSSW workflow that writes a custom NANO with
energy-correlator tables and histograms, a columnar analysis of it, generator-level studies, and the analysis notes.

## Layout
| Path | Content |
|---|---|
| `simulation/` | CMSSW packages (submodules `EECs`, `EECDataFormats`, `JetSetup`, `EventSelection`), cmsRun configs (`configs/`), batch production (`production/`), `generate.py` (regenerates the ZX_careful configs and manifests), `NANO.md`, `JOURNAL.md` |
| `analysis/` | the columnar analysis `bvana` (`README.md`), studies (`studies/vpol/`: the W-polarization generator production and records), plotting scripts, `xsec.yaml`, `SENSITIVITY_JOURNAL.md` |
| `notes/` | analysis notes; the current one keeps only its main `.tex` at the top, the other hand-written `.tex` in `sections/`, the bibliography in `bib/`, the `make_*.py` scripts that generate its tables, numbers and figures in `scripts/`, their `.tex` outputs in `generated/`, hand-written inputs in `data/` and its reviews in `reviews/` (earlier notes keep everything at the top) |
| `literature/` | literature data of the `general-kit:research` skill: corpus, verified per-paper notes, reports, syntheses |
| `simon-cmsplot/` | submodule: the `cmsplot` plotting package |
| `tools/` | `check_docs.py` (documentation check, pre-commit) |
| `planning/` | plans of work in progress (`<topic>_plan.md`, deleted when done), `plan.tex`, the samples table |
| `reviews/` | review dialogues of changes outside a study (`general-kit:review-dialogue`) |
| `utilities/` | Python shared by production and analysis (LPC condor helpers) |
| `archive/` | configs of productions that no longer exist, kept for provenance |
| `plots/`, `testdata/` | git-ignored: every plot and figure; local MiniAOD copies for development |

The current study, its AN, configurations and journals: CLAUDE.md, *Project roles* (the one list of those names).
Status and plans: the study's status file, `TODO.md` (our work list), `OPEN_QUESTIONS.md` (questions for
POGs and decisions).

## Setup
In the mambaforge `dev` env, `pip install --no-deps -e .` makes `bvana` and `utilities` importable and
`pip install --no-deps -e simon-cmsplot` (a submodule) makes `cmsplot` importable; which environment each part needs:
CLAUDE.md, *Environments*. Once per clone: `git submodule update --init`, `git config core.hooksPath .githooks` (the
pre-commit hook runs `tools/check_docs.py`), and `claude plugin install cms-kit@simon-claude-marketplace --scope
project` and the same for `general-kit` (the EOS FUSE block and the safe-command approvals are plugin hooks: a clone
without the plugins has neither; check with `claude plugin list`).

## Tooling
How to work is in the user-level `~/.claude/CLAUDE.md`; the project facts are in `CLAUDE.md`. Procedures live in
Claude Code skills, readable by people too. The generic ones come from the plugins `general-kit` and `cms-kit` of
`simon-claude-marketplace` (listed in CLAUDE.md, *Tooling*); the project skills in `.claude/skills/<name>/SKILL.md` add
what is specific to boostedV:
| Skill | For |
|---|---|
| `cmssw-dev` | the CMSSW dev area and packages, configuration parameters, validation recipes, correction pins |
| `cms-production` | batch production on CRAB/condor with `simulation/production/`: manifests, permissions, job sizes, registry |
| `bvana-analysis` | running the columnar analysis, normalisation, analysis condor jobs, tests, plotting entry points |
| `an-writing` | the analysis note: layout, generated numbers (`anNumbers.py`), known-answer runs (`quick.py`) and condor jobs (`submit_an.py`), reviews |

Also in `.claude/`: `settings.json` (the plugins, the generic `dataviz` skill turned off, a read-only command
allowlist), `safe_commands.json` (commands the general-kit hook approves without asking: dry runs, status, tests) and
`cms_kit.json` (the cms-kit hook that blocks the EOS FUSE mount; EOS is read via xrootd only). `tools/check_docs.py`
checks that the documentation matches the repository. LaTeX builds use `.vscode/latexmkrc` (intermediates in
`.latex-build/`).
