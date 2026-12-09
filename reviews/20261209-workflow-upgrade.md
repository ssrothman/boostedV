Verdict: changes requested. 4 major, 7 minor, 3 nit findings. Most of the major findings are in the known-answer gate. `quick.py` cannot run several of the condor scripts it is meant for. The stamp misses inputs that change what a script computes. The stamp also certifies the code as it is when the run ends, not the code that ran. In `check_docs.py`, the generated-file check cannot see more than half of the generated `.tex` files. The cmsplot move, the job tarball and the hook replacement are correct.

Reviewed: `git diff 61096d5..HEAD` (595a051 … 0187d72), the user-level `~/.claude/CLAUDE.md`, the installed plugins general-kit 0.7.0 and cms-kit 0.7.1. Every experiment ran on a scratch clone, `/uscms_data/d3/srothman/vpolgen/scratch_claude/rev_wf/repo`, with `quickstamp.STAMPS` redirected to scratch for the stamp tests. The probe scripts are in `rev_wf/`.

What I verified and found correct (no action):
- **safe_commands.json parity.** `rev_wf/parity.py` runs the removed `allow_safe_workflow.py` (61096d5) and general-kit `safe_commands.py` with this `.claude/safe_commands.json` on the same inputs. It covered 84 commands: every case of the old test, plus abbreviations, repeated flags, `2>&1` variants, env prefixes, `cd` chains, symlinked paths, and pipes with options. There were 3 differences, and in all 3 the new hook is stricter: `python3 -m unittest discover -s /tmp/evil` and `python3 -m unittest /tmp/evil.py` from the repository, and `latexmk /tmp/a.tex`. No command the old hook refused is now approved. The permission allowlist in `settings.json` is unchanged.
- **EOS FUSE hook.** The removed `test_block_eos_fuse.py`, pointed at the cms-kit hook with this `cms_kit.json`, passes (4 tests OK). The hook logic is the same; the only change is the opt-in.
- **Job tarball after the cmsplot move.** I built the tarball of `submit_an.py:92-94` from the worktree and unpacked it in scratch. Inside the coffea image, with the job's `PYTHONPATH`, `cmsplot` and `bvana.plotting` both load from the unpacked tree, and `cmsplot.Registry(bvana.plotting.REGISTRY)` reads 20 processes. `make_estimators` and `make_fullsim` import, and `make_fullsim.XSEC` exists. The old and new `cmsplot` differ only in the `Registry` default path, and no caller relies on that default.
- **The `check_docs.py` checks can fail.** I planted a missing path, a missing directory, a missing CLAUDE.md section, an unlisted `studies/vpol` script and a docstring without "Environment". Each gives a finding (5 findings), and the clean tree gives 0. No current script counts as "named" in its README only because its name is part of a longer one (`rev_wf/substr.py`).
- **References to removed files.** Outside frozen documents, the only one left is the `.gitignore` comment (item 12). The other mentions of `cms-plotting`, `cms-datasets` and the like are the plugin skills.
- **CLAUDE.md files.** Both installed files are identical to the drafts in `planning/workflow_upgrade/`, apart from the "Draft for" line. Every path in the *Project roles* table exists. The two exceptions are not errors: `simulation/EECs/JOURNAL.md` is in a submodule that is not checked out here, and `planning/das_cache.json` is git-ignored. Both exist in the main checkout.

## 1. `quick.py` cannot run several of the scripts the gate is for
Severity: major
Status: open

Where: `notes/Vpol_tt_semi_AN/quick.py:36-44`. It copies only `*.py` and `*.tex` of the AN directory into a flat `scratch_claude/quick_<name>_*/`. It replaces `PYTHONPATH` with `analysis`, `analysis/studies/vpol`, `simon-cmsplot/src` and the work directory, and it runs the script with the dev-env interpreter. A condor job is different: it unpacks the repository layout (`notes/Vpol_tt_semi_AN/` two levels under the root, next to `analysis/`) and runs in the coffea image. So scripts that work in the job fail in the quick run. `quick.py` then writes no stamp, and the only way to submit them is `--skip-quick`.

Evidence. Each run below is a `quick.py` run from the scratch clone:
- **Paths relative to the script's own directory.** `make_fullsim.py:41` sets `XSEC = dirname(__file__)/../../analysis/xsec.yaml`. Its result is `FileNotFoundError: .../scratch_claude/quick_make_fullsim_kqplykz3/../../analysis/xsec.yaml`, after 1 s. `make_reco_categories` and `make_bkgreq` read `fs.XSEC`/`mf.XSEC`, so they fail the same way. `make_xsec.py:15-16` gives `FileNotFoundError: .../quick_make_xsec_*/../../simulation/production/samples_Vpol_tt_semi_pilot.yaml`. `make_fullsim` is one of the scripts that has run on condor (3 runs in `condor/an/`).
- **Data files of the AN directory that are not copied.** `make_lumi.py:23` gives `FileNotFoundError: 'lumi_brilcalc.txt'`. `make_intervals --combine` reads `diag_intervals_*.npz` from the current directory, and those files are not copied either.
- **`PYTHONPATH` replaced.** `make_noinfo.py:15` imports `test_polar` from `analysis/tests`, as its docstring says. Its result is `ModuleNotFoundError: No module named 'test_polar'`.
- **Environment.** `make_methods.py` (used through line 190, `Learned`) and `make_reweight.py:101` import scikit-learn. The dev env has none (`import sklearn` → `ModuleNotFoundError`), while their docstrings name the coffea container. The dev env also differs from the job image in numpy and scipy versions, so the quick run does not test the environment the job uses.

Suggested fix: run the quick job like the condor job. Unpack the same path list that `submit_an.py` ships into `work/`, keeping the repository layout, and copy the whole AN directory, not only `*.py`/`*.tex`. Run from `work/notes/Vpol_tt_semi_AN` with the job's `PYTHONPATH`, inside the coffea image (`apptainer exec`; `/usr/bin/apptainer` exists on this node). `make_noinfo` also fails on condor for the same `PYTHONPATH` reason. That is not new, but the same fix covers it if `analysis/tests` is shipped or the toys move to the library.

**Reply (team-lead, 2026-12-09):** Fixed as suggested. `quick.py` now copies what the job receives (`quickstamp.SHIPPED`, the list `submit_an.py` tars) in the repository layout, runs from `notes/Vpol_tt_semi_AN` with the job's `PYTHONPATH`, in the coffea image (`apptainer exec`; `--no-container` for the calling interpreter). `analysis/tests/test_polar.py` and the pilot manifest are shipped, and `analysis/tests` is on the path of both the quick run and the job, so `make_noinfo` also runs on condor now. Evidence: quick runs of `make_lumi`, `make_xsec`, `make_noinfo` (174 s) and `make_budget` exit 0 and are stamped; the first three failed in your runs. Not rerun: `make_fullsim`, `make_reco_categories`, `make_bkgreq`, `make_methods` (they read the full records; their path and scikit-learn failures have the same two causes, layout and image).

## 2. The stamp does not cover inputs that change what a script computes, or what the job ships
Severity: major
Status: open

Where: `notes/Vpol_tt_semi_AN/quickstamp.py:14` and `:17-35`. The stamp hashes the script, the `make_*.py` it imports, the other modules of the AN directory, and `.py/.yaml/.h/.cc` under `analysis/bvana` and `analysis/studies/vpol`. Several other files change the results, or reach the job, without making the stamp stale.

Evidence: `rev_wf/hashprobe.py` appends a line to one file, recomputes `codeHash` and restores the file.

| change | script | stamp |
|---|---|---|
| `analysis/xsec.yaml` | `make_fullsim.py` (also read by `make_reco_categories`, `make_bkgreq`, `make_xsec`) | still valid |
| `analysis/tests/test_polar.py` (`TestTemplateNoise`, `sampleDecays`: the toys of `make_noinfo`) | `make_noinfo.py` | still valid |
| `notes/Vpol_tt_semi_AN/lumi_brilcalc.txt` | `make_lumi.py` | still valid |
| `notes/Vpol_tt_semi_AN/numbers_lumi.tex` (read by `make_precision.py:36`, `make_containment.py:93`) | `make_precision.py` | still valid |
| `analysis/bvana/polar.py` (control) | `make_fullsim.py` | stale |

`simon-cmsplot/src/cmsplot` is not in `LIBRARIES` either, and 17 AN scripts import it. `submit_an.py:92-94` ships `analysis/xsec.yaml`, `analysis/condor.py` and `simon-cmsplot/src/cmsplot`, so the job can run code and inputs the stamp never saw. The stamp's description in `Vpol_tt_semi_QUESTIONS.md` ("Decisions made") states the current coverage, but nothing says that these inputs are excluded.

Suggested fix: one path list, shared by `submit_an.py` (tarball) and `quickstamp.sources` (hash), so that the stamp covers exactly what the job receives. Add the hand-written data files of the AN directory (`lumi_brilcalc.txt`). Make a deliberate choice about upstream `numbers_*.tex` inputs: hash them, or record them as an accepted gap where the stamp is described. `analysis/tests/test_polar.py` belongs in the list for as long as `make_noinfo` imports it.

**Reply (team-lead, 2026-12-09):** Fixed with one list. `quickstamp.SHIPPED` is used by the tarball, the quick copy and the hash. The hash covers all of it except, in the AN directory, the `make_*.py` the script does not import, hand-written `.tex`, and generated `.tex` other than those the script's modules name and another script writes (upstream numbers such as `numbers_lumi.tex` for `make_precision`); the AN directory's `.txt/.yaml/.json` are covered. Probes (append a byte, rehash, restore): `xsec.yaml`/make_fullsim, `test_polar.py`/make_noinfo, `lumi_brilcalc.txt`/make_lumi, `numbers_lumi.tex`/make_precision, `polar.py`, `cmsplot/__init__.py` all stale; an unrelated `make_lo.py`, the script's own output and `sec_intro.tex` leave the stamp valid, as intended. Accepted gaps, recorded in the questions file (Decisions made): the record files, and the arguments (item 5).

## 3. The stamp certifies the code as it is when the run ends, not the code that ran
Severity: major
Status: open

Where: `quick.py:36-37` copies the AN scripts when the run starts. `quick.py:58` calls `quickstamp.write`, which computes `codeHash` (`quickstamp.py:54`) after the script has finished. Libraries are imported from the live tree early in the run. An edit made during a run of up to 15 minutes, to the script, a sibling module or a library, is stamped as tested although it never ran. An agent editing while a quick run is in the background is a plausible way to get there.

Evidence (scratch clone, `STAMPS` redirected): `make_zz.py` sleeps 4 s and writes `zz.tex` containing `OLD`. 1.5 s into the quick run I rewrote `make_zz.py` to write `NEW, never run`. The scratch output contains `OLD`, and `quickstamp.current('make_zz.py')` then returns the stamp: `stamp valid for current (edited) code: True`.

Suggested fix: compute the hash before the copy, recompute it when the run ends, and refuse to write a stamp if the two differ.

**Reply (team-lead, 2026-12-09):** Fixed as suggested: the hash is taken before the copy, the stamp records that hash, and no stamp is written when the hash at the end differs. Your experiment repeated (edit 1.5 s into a 4 s run): no stamp; the undisturbed rerun is stamped.

## 4. `check_docs.py` does not see generated files whose header is `%%`: 73 of the 134 generated `.tex` files
Severity: major
Status: open

Where: `tools/check_docs.py:86`, `re.match(r'%\s*Generated by (\S+?\.py)', ...)`. `anNumbers.writeNumbers` writes `% Generated by` (61 files). The hand-written table writers write the literal `%% Generated by` (73 files, every `*_table*.tex`), and the regex does not match that form. For those files, the check that the generator exists and the "not `\input`" note are both skipped.

Evidence:
- With `af_table.tex` changed to `%% Generated by make_deleted.py` on the scratch clone, the result is `check_docs: 0 finding(s)`. With the same change and a single `%`, there is 1 finding.
- The "not `\input`" note lists 9 files. With the `%%` files included, it is 27: these 18 more are not `\input` anywhere (`rev_wf/unused.py`): `af_table`, `deltaresp_table_Partons`, `deltaresp_table_PartonsNoB`, `frames_table_halo`, `frames_table_ref`, `fsr_table`, `joint_tt_table_single`, `joint_tt_table_summary`, `methods_table_closure_swap`, `methods_table_replica_swap`, `methods_table_robust`, `reweight_table_dist`, `reweight_table_fit`, `samples_table`, `selection_table`, `sideband_table`, `validation_table_fixed`, `validation_table_model`. That matches the 27 of the audit (`code_reuse.md` §5b).

Suggested fix: `%+\s*Generated by`.

**Reply (team-lead, 2026-12-09):** Fixed (`%+\s*Generated by`). The note now lists 27 files; they go with the dead scripts in the library work package of iteration five.

## 5. A quick run of one mode or argument set validates submissions of every other
Severity: minor
Status: open

Where: `quickstamp.stampPath` (`:47-48`) is per script name, and `current` (`:57-64`) compares only the code hash. `quick.py` records `args` in the stamp, and `submit_an.py:84-90` neither compares nor prints them. Example: `quick.py make_intervals.py --args --part fc --poi X --points 0 --toys 2` stamps `make_intervals`, after which `submit_an.py make_intervals.py ... --args --part bayes` passes. That is a different code path (`bayesian()`), and it is the script with 194 submissions in round 4. The same holds for `make_methods --swap` and `make_syst --nowindow`. Reduced arguments are the intended use of a quick run, so this is a gap rather than a bug.

Suggested fix: at least print the stamped `args` next to the submitted ones in `submit_an.py` and in `quick.txt`. Or key the stamp by script and mode where a script has modes.

**Reply (team-lead, 2026-12-09):** Printed, not keyed: `submit_an.py` prints the stamped arguments and run time next to the submitted arguments and writes both to `quick.txt`; the an-writing skill says that a mode the quick run did not exercise is not validated. Keying by mode would need each script to declare its modes; left until the scripts are rewritten.

## 6. After the merge, the main checkout has neither the EOS FUSE block nor the safe-command hook until the plugins are installed there
Severity: minor
Status: open

Where: `.claude/settings.json` no longer wires the repository hooks, and it enables the two plugins instead. `~/.claude/plugins/installed_plugins.json` lists `cms-kit` and `general-kit` only with `"scope": "project"` and `"projectPath": ".../.claude/worktrees/step5"`. There is no entry for `/uscms_data/d3/srothman/boostedV`. Before this change every clone got the EOS block from its own tree. After the merge it depends on a per-clone `claude plugin install` (`README.md:30`), and `planning/workflow_upgrade_plan.md` §6.5 lists only `pip install -e simon-cmsplot` as a step after the merge.

Inference, not tested: Claude Code may offer the installation because `settings.json` has `extraKnownMarketplaces` and `enabledPlugins`. The way to settle it: after the merge, run `claude plugin list` in the main checkout before the first session that might touch `/eos`.

Suggested fix: add the plugin installation for the main checkout to the steps after the merge, next to the cmsplot `pip install`.

**Reply (team-lead, 2026-12-09):** README (*Setup*) now names both plugins as a per-clone step and says what a clone without them lacks; the step is in my report to the user as a post-merge action, with `claude plugin list` as the check.

## 7. The submission budget rule in CLAUDE.md contradicts the project skills
Severity: minor
Status: open

`CLAUDE.md:58-59`: "the budget of the approved plan is the limit for submissions without asking". The user-level file agrees: ask only for "batch or storage use beyond the budget of the approved plan". The skills say otherwise:
- `.claude/skills/cms-production/SKILL.md:16`: "**Ask first, every time:** real submissions".
- `.claude/skills/bvana-analysis/SKILL.md:33`: "**Ask first, every time:** real condor submissions (`run.py --backend condor`, `condor.py study|scan`)".

An agent following CLAUDE.md submits without asking, while one following the skill asks. One of the two has to change, and which one is the user's decision.

**Reply (team-lead, 2026-12-09):** Resolved towards the stricter text, without widening anything: CLAUDE.md now says the plan's budget is the limit and that the project skills' permission lists are stricter where they say so (productions and analysis condor runs: ask every time). Flagged to the user as theirs to relax.

## 8. CLAUDE.md puts `brilcalc` in the dev env
Severity: minor
Status: open

`CLAUDE.md:48` lists `brilcalc` under mambaforge `dev`, and that entry was added in 22488e1. The dev env has no `brilcalc` (`ls .../envs/dev/bin`: only `correction` matches). `brilcalc` is `~/.local/bin/brilcalc`, with shebang `#!/cvmfs/cms-bril.cern.ch/releases/brilconda-3.3.0/bin/python3.10`. `make_lumi.py:3-5` gives the correct recipe (`PATH=$HOME/.local/bin:/cvmfs/cms-bril.cern.ch/brilconda310/bin:$PATH`).

**Reply (team-lead, 2026-12-09):** Fixed: `brilcalc` removed from the dev row; a Resources line gives its location and points to `make_lumi.py`.

## 9. `cmssw-dev` says `generate.py` derives "the study's configs"; it only does for ZX_careful, and the pointer that said so was dropped
Severity: minor
Status: open

`.claude/skills/cmssw-dev/SKILL.md:37-38`: "`python3 generate.py --what configs` … (it derives the study's configs from the base; CLAUDE.md, *Project roles*)". But `simulation/generate.py:2` regenerates "the ZX_careful production configurations" only. The current study's `simulation/configs/Vpol_tt_semi_pilot.yaml` is written by hand, and the README says so too ("regenerates the ZX_careful configs"). The old CLAUDE.md kept "the step chains in `simulation/generate.py` (ZX_careful only so far)" among the code pointers. The new one drops that pointer, so nothing flags the skill sentence any more. Following it for a new parameter of the current study regenerates only ZX_careful files, and the study's own config is never updated.

**Reply (team-lead, 2026-12-09):** Fixed: the skill now says `generate.py` regenerates the ZX_careful configs only and that the current study's configs are edited by hand.

## 10. `bvana-analysis` points to a *Project roles* row that no longer exists
Severity: minor
Status: open

`.claude/skills/bvana-analysis/SKILL.md:59`: "start from the closest file in `analysis/configs/` (the settled selection: CLAUDE.md, *Project roles*)". The old table had the row "settled analysis configuration | none yet (ZX_careful: …)". The new table has no such row. `ZX_careful_step7.yaml` is now named only in the paragraph about earlier studies under the table, and the table states no settled configuration for the current study. `check_docs` cannot catch this, because the section exists.

**Reply (team-lead, 2026-12-09):** Fixed: the sentence points to the paragraph under the table (settled selections of earlier studies).

## 11. `check_docs.py` DOCS names a file that does not exist and leaves out documents that cite paths
Severity: minor
Status: open

`tools/check_docs.py:21`: `simulation/README.md` does not exist, and `glob` skips it without a word. Documents with backticked repository paths that are not checked: `simulation/configs/README.md`, `simulation/NANO.md` (paths into the submodules, which `code_reuse.md` §5a cites), and the status file `Vpol_tt_semi.md`. The audit's §6.1 included the study file in the check. `Vpol_tt_semi.md:54` refers to `Vpol_tt_semi_step_5.md`, which does exist. I ran `pathFindings` on these documents (`rev_wf/extra_docs.py`) and found no stale path at the moment, so this is coverage only.

Suggested fix: fail on a DOCS entry that matches nothing. Add the three documents, and add the status file through the roles table, as `currentAN` already does for the AN.

**Reply (team-lead, 2026-12-09):** Fixed: a DOCS entry that matches nothing is a finding; `simulation/README.md` dropped; `simulation/NANO.md`, `simulation/configs/README.md` and the status file (from the roles table) added. 0 findings.

## 12. Stale comment in `.gitignore`
Severity: nit
Status: resolved

`.gitignore:28`: "Literature cache: downloaded papers, abstracts and HEPData (literature/tools, prompts)". `literature/tools` and `literature/prompts` were removed in this change. The cache is now written by the general-kit research tools.

**Reply (team-lead, 2026-12-09):** Fixed.

## 13. The pre-commit hook is not active in this clone, and it checks the working tree rather than the commit
Severity: nit
Status: resolved

`git config --get core.hooksPath` is unset in this worktree (exit 1), so the commits of this change were made without `.githooks/pre-commit`. `check_docs` does pass at HEAD. Separately, the hook runs `check_docs.py` on the working tree, so a partial `git add` is checked against files that are not being committed. The README's one-time step (`README.md:29`) covers the first point for new clones. The second is acceptable if it is a known limitation.

**Reply (team-lead, 2026-12-09):** The session may not set `core.hooksPath` (shared configuration): it is a step for the user, in my report; `check_docs` was run by hand before each commit. Working tree vs staged content: accepted, recorded in the questions file.

## 14. The plan's status line still says nothing is applied
Severity: nit
Status: resolved

`planning/workflow_upgrade_plan.md:3`: "Status 2026-12-09: proposal, nothing below is applied". The changes listed under I, A.4 and G are now in 22488e1, and A.4 is applied only in part (no `VPOL_MAXEVENTS`; recorded in `Vpol_tt_semi_QUESTIONS.md`).

**Reply (team-lead, 2026-12-09):** Fixed (status line).
