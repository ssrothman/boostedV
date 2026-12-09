---
name: cmssw-dev
description: Use when changing, building or testing the boostedV CMSSW packages (simulation/EECs, EECDataFormats, JetSetup, EventSelection) or the cmsRun configs in simulation/configs — scram builds and unit tests, mutation checks of C++ tests, validation on MiniAOD, wiring a new parameter through the analysis YAML, rebuilding the EEC Python module, and committing submodule changes with the boostedV bump. Batch production is the cms-production skill.
---

# CMSSW package development

Package docs (build, modules, tests, validation scripts) are in each package's `README.md`; they stay self-contained
because the packages are published separately. This skill is the boostedV-specific workflow around them.

## Layout
- Dev area `/uscms_data/d3/srothman/eecdev/CMSSW_15_0_22` (el9_amd64_gcc12). `src/SRothman/<Pkg>` are symlinks into
  boostedV: `EECs` → `simulation/EECs`, `DataFormats` → `simulation/EECDataFormats`, `JetSetup`, `EventSelection`,
  `configs` → `simulation/configs`.
- The packages are submodules of boostedV (`ssrothman/{newEECs,EECDataFormats,JetSetup,EventSelection}`), on branch `main`.
- Dev MiniAOD (git-ignored `testdata/` at the repo root): Summer22EE DY MLM, 2000 inclusive and 1000 PTLL-400to600
  events, and a 2000-event Run2022F Muon skim. `checkEndToEnd.py` needs ≥ 20 jets per level: use the high-pT file.

## Build and test
```
cd /uscms_data/d3/srothman/eecdev/CMSSW_15_0_22/src && eval $(scramv1 runtime -sh)
scram b -j8 && scram b runtests          # from $CMSSW_BASE/src, never via a symlinked package dir
```
- EECs also builds standalone (its README); still `cmsenv` first, or the ctest compile-fail cases die on libisl.
- Config-level tests (inside cmsenv, `simulation/configs/`): `python3 -m unittest -v test_analysisConfig`.
  `simulation/`: `python3 -m unittest test_generate` (any Python with PyYAML).
- After an EECs change that the analysis uses: `analysis/build_eecs_py.sh` (pybind module into `bvana/_ext/`, for the
  dev env and the coffea container).
- A change that alters physics output: run the package's validation recipe (README `Tests`) on the dev MiniAOD, and
  `configs/checkEndToEnd.py` / `checkLevels.py` when the workflow changes.

## Traps
- scram compiles with `-Werror=missing-braces` (`std::array` needs `{{...}}`) and turns unused variables into errors.
- **Stale binaries:** a build that fails leaves the previous test binary in place, and `scram b runtests` runs it.
  Always check the build succeeded before reading test results.
- **mtime:** restoring a file with `cp -p`/`mv` of an older copy gives it an older mtime than the build, so scram does
  not rebuild and the old binary stays. `touch` restored sources before `scram b`.
- `TestProcessor` needs `JobReportService` for `TFileService`; calling `testBeginRun` after `test()` crashed in
  `clearPrincipal`, so test run-level products first.

## Mutation checks (C++)
Tests must be shown to discriminate (CLAUDE.md). Per mutation: edit the source, `scram b` from `src/`, **confirm it
compiled** (a mutant that leaves a variable unused or breaks braces fails to build, and the stale binary would pass),
run the test, restore with an edit (or `touch` the restored file), rebuild, rerun. Report each mutation and the failing
test. Compile-fail ctest cases: check that a compiling mutant matches no expected-error regex.

## Adding a configurable parameter
Every tracked module parameter is set from the analysis YAML (no `fillDescriptions` default may be relied on;
`test_analysisConfig` checks this). A new parameter needs:
1. the module (`fillDescriptions` + use), with a unit test if what it does with the value is nontrivial;
2. `configs/analysis.schema.yaml` (closed objects, every key required); the module gets the value in its package's
   python cff (e.g. `JetSetup/python/eecJets_cff.py`, `EventSelection/python/eventSelection_cff.py`);
   `configs/analysisConfig.py` `crossCheck` if it refers to other keys;
3. the value in `default.yaml` and the study's base configuration, then `python3 generate.py --what configs` from
   `simulation/` (it derives the study's configs from the base; CLAUDE.md, *Current study*) and `--check`; a new NANO table or column also goes in `simulation/NANO.md`;
4. a run of `test_analysisConfig` (it checks that every tracked parameter is set from the YAML); a parameter passed
   through unchanged needs no test of its own.

## Review
A nontrivial change is closed by a `reviewer` pass run as a file dialogue (CLAUDE.md, workflow step 6; procedure and
file names in the an-writing skill, *Reviews*): findings in a review file, inline `> Claude:` replies, follow-ups by the
same agent until it marks every item resolved.

## Commits
A requested commit that touches a package covers both repos: commit in the submodule (conventional commit, author
simon.rothman@cern.ch, `Assisted-by` trailer), then the boostedV pointer bump (`chore: bump <Pkg> (<what>)`, or inside
the boostedV commit that needs it). Push only when asked, submodule first, then boostedV, so the bump never points to an
unpushed commit. Check `git -C simulation/<Pkg> status` and branch `main` before committing; never commit on a detached
HEAD.
