---
name: cmssw-dev
description: Use when changing, building or testing the boostedV CMSSW packages (simulation/EECs, EECDataFormats, JetSetup, EventSelection) or the cmsRun configs in simulation/configs — the dev area and its symlinks, test data, config-level tests, validation recipes, wiring a new parameter through the analysis YAML, rebuilding the EEC Python module, POG correction pins. Adds the boostedV specifics to cms-kit cmssw-dev; batch production is the cms-production skill.
---

# CMSSW package development (boostedV)

Load `cms-kit:cmssw-dev` (scram build and tests, gotchas, C++ mutation checks, submodule commits). Package docs (build,
modules, tests, validation scripts) are in each package's `README.md`; they stay self-contained because the packages
are published separately. This skill is the boostedV workflow around them.

## Layout
- Dev area `/uscms_data/d3/srothman/eecdev/CMSSW_15_0_22` (el9_amd64_gcc12). `src/SRothman/<Pkg>` are symlinks into
  the main boostedV checkout: `EECs` → `simulation/EECs`, `DataFormats` → `simulation/EECDataFormats`, `JetSetup`,
  `EventSelection`, `configs` → `simulation/configs`. A git worktree is not what scram builds.
- The packages are submodules of boostedV (`ssrothman/{newEECs,EECDataFormats,JetSetup,EventSelection}`), on branch
  `main`; commits are authored as simon.rothman@cern.ch with the `Assisted-by` trailer.
- Dev MiniAOD (git-ignored `testdata/` at the repo root): Summer22EE DY MLM, 2000 inclusive and 1000 PTLL-400to600
  events, and a 2000-event Run2022F Muon skim. `checkEndToEnd.py` needs ≥ 20 jets per level: use the high-pT file.

## Build and test
- EECs also builds standalone (its README).
- Config-level tests (inside cmsenv, `simulation/configs/`): `python3 -m unittest -v test_analysisConfig`.
  `simulation/`: `python3 -m unittest test_generate` (any Python with PyYAML).
- After an EECs change that the analysis uses: `analysis/build_eecs_py.sh` (pybind module into `bvana/_ext/`, for the
  dev env and the coffea container).
- A change that alters physics output: run the package's validation recipe (README `Tests`) on the dev MiniAOD, and
  `configs/checkEndToEnd.py` / `checkLevels.py` when the workflow changes.

## Adding a configurable parameter
Every tracked module parameter is set from the analysis YAML (no `fillDescriptions` default may be relied on;
`test_analysisConfig` checks this). A new parameter needs:
1. the module (`fillDescriptions` + use), with a unit test if what it does with the value is nontrivial;
2. `configs/analysis.schema.yaml` (closed objects, every key required); the module gets the value in its package's
   python cff (e.g. `JetSetup/python/eecJets_cff.py`, `EventSelection/python/eventSelection_cff.py`);
   `configs/analysisConfig.py` `crossCheck` if it refers to other keys;
3. the value in `default.yaml` and the study's base configuration, then `python3 generate.py --what configs` from
   `simulation/` (it regenerates the ZX_careful configs only; the current study's configs, CLAUDE.md, *Project roles*, are
   edited by hand) and `--check`; a new NANO table or column also goes in `simulation/NANO.md`;
4. a run of `test_analysisConfig`; a parameter passed through unchanged needs no test of its own.

## POG corrections
`cms-kit:pog-recommendations`. The pinned correction files are in `simulation/configs/*.yaml` (the `--scan` input of
its `pinned_corrections.py`). Ported tables and code are checked against their source, as
`EventSelection/test/validation/checkHighPtTables.py` (MUO wiki), `JetSetup/test/validation/compareCentralJER.py`
(central JER) and `checkMuonCorrections.py` (vs `MuonScaRe.py`) do. Long POG questions get their own file, like
`simulation/pog_question_ak8_corrupt_pt.md`.

## Review
`general-kit:review-dialogue`; review file `reviews/<YYYYMMDD>-<topic>.md`.
