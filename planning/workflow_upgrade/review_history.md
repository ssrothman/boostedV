# Review-history mining: boostedV, Vpol / Vpol_tt_semi (rounds 1–4)

Read-only analysis by review-history-miner, 2026-12-09, worktree `.claude/worktrees/step5` (HEAD 4e77b41).
Item references use the form `file#item`. Short file names: code2 = `agent-review-4-code2.md`, code3,
final-read (fr), final-read2 (fr2), reader, records, results, stats (all `notes/Vpol_tt_semi_AN/agent-review-4-*.md`);
HR3/HR4 = `notes/Vpol_tt_semi_AN/human-review-{3,4}.md`; HR1/HR2 = `notes/Vpol_AN/human-review-{1,2}.md`;
DM = `reviews/20261206-dressed-matching.md`; J = `Vpol_tt_semi_JOURNAL.md`; VJ = `Vpol_JOURNAL.md`;
SJ = `simulation/JOURNAL.md`. **[inf]** marks my inference or judgement, not something the record states.

## 0. What the record contains (and does not)

- Only **round 4** agent reviews exist as files (8 files, 123 items, all in `notes/Vpol_tt_semi_AN`). The file-dialogue
  format started in round 4 (HR4 "Workflow", commit e4b8bd7). Round 2 and 3 agent reviews (at least 1 + 4 passes,
  J lines 59–67, 114–176) survive only as journal summaries. No other `agent-review-*` files exist in git history.
- ZX_careful/zxtest human reviews were deleted in 9d136c1/767170f; I extracted them from history (16 kB total); they
  are short and contain no recurring-complaint material worth tabulating.
- Condor bookkeeping of the AN jobs is on disk at `/uscms_data/d3/srothman/vpolgen/condor/an/` (281 submission
  directories, Dec 3–8). I parsed their `condor.log` / `job.err` (Section 2.1). No EOS access was used.

## 1. Classification of all 123 round-4 agent-review findings

Classes as specified: (a) conceptual/physics, (b) implementation bug, (c) statistics/uncertainty handling,
(d) text/number inconsistency, (e) presentation/structure, (f) documentation drift, (g) test quality,
(h) process/rule. One class per item, by root cause **[inf: judgement; borderline items listed in Appendix A]**.
"Top severity" = items the reviewer itself labelled major/blocking/P1, or named in its verdict line.

| class | count | share | top-severity | items needing ≥1 follow-up round |
|---|---|---|---|---|
| (a) conceptual / physics | 20 | 16% | 6 | 10 (50%) |
| (b) implementation bug | 13 | 11% | 3 | 5 (38%) |
| (c) statistics / uncertainty | 42 | 34% | 16 | 16 (38%) |
| (d) text–number inconsistency | 21 | 17% | 2 | 4 (19%) |
| (e) presentation / structure | 21 | 17% | 1 | 6 (29%) |
| (f) documentation drift | 1 | 1% | 0 | 1 |
| (g) test quality | 2 | 2% | 0 | 2 (100%) |
| (h) process / rule | 3 | 2% | 0 | 0 |
| **total** | **123** | | **28** | **44 (36%)** |

(a)+(b)+(c) = 75 items (61%) and 25 of the 28 top-severity items. (c) alone is 16/28 of the top-severity items.

Per file:

| file | items | a | b | c | d | e | f | g | h | top-severity (class) |
|---|---|---|---|---|---|---|---|---|---|---|
| code2 | 14 | 4 | 2 | 5 | 2 | – | – | – | 1 | #1 c, #2 c ("change what the AN can claim"); #3 a, #5 c, #6 a "wrong or unsupported" |
| code3 | 14 | 3 | 2 | 6 | 3 | – | – | – | – | #1 b, #2 c, #3 d (change abstract/budget numbers) |
| final-read | 23 | 4 | – | 9 | 4 | 6 | – | – | – | P1: #1–9 (a 3, c 6) |
| final-read2 | 22 | 3 | – | 6 | 4 | 9 | – | – | – | P1: #1 a, #2 c |
| reader | 20 | 4 | – | 6 | 4 | 6 | – | – | – | verdict (i)–(iv): #2 c, #3 c, #4 a, #1 e |
| records | 9 | 2 | 3 | – | – | – | 1 | 1 | 2 | blocking: #1 a, #2 b |
| results | 7 | – | 3 | 2 | 2 | – | – | – | – | blocking: #1 d |
| stats | 14 | – | 3 | 8 | 2 | – | – | 1 | – | blocking: #1 b, #2–#5 c |
| **sum** | **123** | 20 | 13 | 42 | 21 | 21 | 1 | 2 | 3 | 28 |

Outside the study: DM (EventSelection dressed-lepton matching) has 5 items: b 1 (major, #1 triggerMatched on the
dressed direction), f 2 (#2 false docstring, #4 NANO.md not updated; still open), g 1 (#3 untested index; mutant
`ptrAt(0)` passed all tests), h 1.

### 1.1 Recurring sub-patterns inside the classes (counted across files)

1. **Validation test that cannot fail by construction** (identity, shared offset, tautology): code2#1 (test 2 pull
   width is 1 by construction; a 30% underestimate of the template term passes), code2#4 (4×-yield test excludes an
   alternative that cannot occur; draws unpaired), stats#2 (all toys share the pool offset: "would read as a 40σ
   non-closure"), stats#13 (FC coverage measures one pool–template offset), reader#3 / stats#7 (swap mean is
   first-order zero by construction). Earlier: VJ 12-02 "split-half closures were tautological (at t = t_gen all
   reweighting factors are 1, so any reference passes)". **6 instances, 4 of them top-severity.**
2. **An uncertainty term omitted or double counted**: code2#2 (resolved precision without template term, 2.4× too
   small at 100–180 GeV), code3#6 ("template noise costs nothing": template term 2.7× the data term), code3#2
   (uncontained rate counted twice in the budget), code3#7 (Poisson term of N), reader#15 (joint precision without
   template term), fr2#2 (43% backgrounds in no projection), fr2#20 (production-model coefficient from a bootstrap the
   note itself calls understated: 0.10 → 0.18). **7 instances.**
3. **A 2–3σ residual dismissed or called "consistent"**: code2#5 (2.2σ "consistent with linear"), fr#21 (3.0σ
   dismissed by look-elsewhere; true χ² 49/18), results#5 (2.6σ FSR residual dropped), reader#9 (coverage 62/78% at
   2–3.3σ "summarised as fine"), fr2#5 (spin-1 test W⁻ p = 0.01 found only after moving to the right sample), fr2#17
   ("more than chance" unquantified), code3#9 (2.5σ mismatch documented as "not understood" instead of rerun).
   **7 instances**, despite the explicit HR3 rule (Section 4).
4. **Selection / truth / reference re-implemented inconsistently in a new script** (reuse failure): records#1
   (make_reco_categories uses the apparent ρ as response reference; make_fullsim and make_categories do it right),
   results#3 (make_categories lacks genSelection's lepton requirement: yields ×1.31, σ 13% optimistic), code2#7
   (make_truth fiducial ≠ genSelection), code3#1 (make_detgap selected yield without the W pT/η range of loadJets),
   code3#4 (make_bkgreq response without `kall`, "as make_fullsim" in the docstring). **5 instances in one round.**
5. **Text left stale after a regeneration**: results#1 (5 bullets false against the regenerated table, typed 0.34),
   stats#7/#10 (AN describes the old closure), reader#2 (typed 0.34), fr#10 (stale Section 8 intro), records#2 (committed
   outputs predate the stitching code), code3#11 (installed genselection table not from the current script), fr#15
   (typed section number in a generated table), stats#11 ("the repository intervals_table.tex is not the output of
   the current make_intervals.py"). **≥ 9 instances.**
6. **The lead's own reply was wrong and had to be corrected by the reviewer**: code2#11, code3#4 (explanation of
   0.0122 vs 0.0133), code3#7 (first Cb formula wrong), results#1 ("never both CP mirrors"), results#6 (causal claim
   about installed outputs), fr#21 ("fluctuation of the simulated W⁻"), fr2#1 (0.64 efficiency mixed LO and NNLO
   normalisations), fr2#16 (new caption contradicted Table 33), reader#3 (swap mean as bias test; condor job launched
   then cancelled), reader#10 (false sentence about what Table 22 tests), reader#20 (QED argument reversed). **11.**
7. **Reviewer wrong** (lead right): code3#5 (reviewer's "at least as large" assumed the same model), fr2#10 ("Figure 2
   does use squares … my error"), reader#20 (reviewer's QED hypothesis; fr#7 then showed the asymmetry is a
   hard-process effect, and the QED-off production was withdrawn, J 2026-12-08). **3.**
8. **Resolved by a reader pass (no code access), overturned later by a code pass**: fr#6 resolution "test-1 bias is
   the estimator's curvature (4× yield)" → code2#4 (unpaired draws; the −0.07 is not reproduced); fr#6 "template term
   right for odd parameters" → code2#1 (identity); fr#5 "consistent with linear at 1.5σ" → code2#5 (2.2σ); fr2#1
   "template noise contributes nothing" → code3#6 (2.7× data term); fr#5 coefficient "a tenth" → fr2#20 (0.18).
   **5 instances.**

## 2. Reruns and expensive incidents (classes a–c)

### 2.1 AN condor jobs, Dec 3–8 (parsed from `/uscms_data/d3/srothman/vpolgen/condor/an/*/condor.log`)

- **281 submissions**; 168 returned 0, **9 returned 1**, **104 were aborted** (88 removed before starting, 16 after).
- Per script: make_intervals 194 (93 aborted, 3 failed), make_methods 19 (3 failed, 1 aborted), make_precision 15
  (3 aborted, 1 failed), make_polsim 9, make_stages 9, make_syst 6, make_deltaresponse 5, make_estimators 4 (1 failed,
  1 aborted), others ≤ 3.
- CPU is small (≈ 100 CPU-h logged in total; aborted jobs log none). The cost is wall-clock turnaround (0.1–5.3 h per
  submission) and the lead/reviewer cycles around each rerun **[inf]**.
- The 9 failures (job.err): make_estimators_20261207_004033 died **after 5.0 h** on `macro names must be letters only:
  estHadvincia1RePM` (a naming bug in the last step; the rerun took 4.2 h; the an-writing skill now has a rule for it,
  `.claude/skills/an-writing/SKILL.md:43`); make_methods 3× (LinAlgError, Gauss–Newton non-convergence ×2, Dec 6);
  make_intervals 3× ("no physical solution" for pinned Δ); make_polsim (missing `/srv/records/TTsemi_chain_lhe.npz`);
  make_precision (missing EOS file, then `UnboundLocalError`).
- Jobs running with code that a review was simultaneously finding wrong: the stats review was written while the
  first 4M interval batch (30 removed + 28 run, 12-06 15:1x) ran with 40 replicas, 1.5× template noise and the hull
  bias (stats#3, #4, #9: "the earlier 40-replica jobs were removed"); 25 FC-coverage jobs were removed after stats#13;
  `planning/Vpol_tt_semi_round4_review_plan.md` item 10: "make_precision: rerun after 1 (job submitted 14:32 with the
  old criterion; replace it)"; make_swapboot_20261207_174057 cancelled (reader#3).
- Of the 123 items, **47 replies cite a condor run or "rerun/regenerated"** (lower bound; class a 5, b 7, c 18, d 7,
  e 8, f 1, g 1). For classes a–c: **30 of 75**.

### 2.2 Generator / full-sim production incidents

- Full-sim pilot (SJ 2026-12-02): submitted with `dressing: fsr`; job 3 of DY PTLL-600 failed in 10 min on a muon-SF
  matching bug (dressed lepton matched by ΔR 0.5 to a 1.4 GeV tracker muon); the tag was killed and resubmitted with
  dressing off. Two one-job samples then ran **39.5 h at 12% and 3.6% CPU efficiency** (remote reads) until the user
  asked to kill them (SJ 2026-12-04); rule "parallel short jobs" added afterwards.
- Herwig template jobs requested 8 GB while 1.2 GB was used; 815 idle jobs had to be edited (J 2026-12-07).
- Seed reuse: `TTsemi_tmpl2` had `TTsemi_chain`'s MadGraph seed → identical events, a whole template sample (63 condor
  dirs `templates_TTsemi_tmpl2`) was a duplicate and was being treated as independent (J round 3, found by reviewer).
- Superseded `TTsemi_tmpl*_r4_vincia` samples (10 × 27 dirs, 2.7 GB deleted; J 2026-12-07) **[inf: cause not recorded]**.

### 2.3 The most expensive incidents (rerun cost × result impact), with a cheap earlier check

| # | where | what was wrong | how found | cost | cheap earlier check |
|---|---|---|---|---|---|
| 1 | J r2 (l. 68–73), HR3 "Decisions" | Herwig truth record broken (`vpolhepmc` decay-quark convention; W ≠ d1+d2 by 20–270 GeV). Herwig ρ00 "shift" 0.07–0.15 in make_methods was this artefact. First fix wrong (Wigner rotation). | lead in r2 while checking shifts, but only documented; fixed in r3 after the user: "we should never just accept bugs"; first fix's error caught by reviewer | Herwig samples reshowered (TTsemi_Herwig, TTsemi_ext1_Herwig 203 dirs); a round of wrong Herwig conclusions | Four-momentum closure assert W = d1+d2 in the record writer (now added); Pythia vs Herwig truth on the same LHE events must be identical |
| 2 | J r3 l. 148–153 | `bvana.polar.fitTheta` errors-in-variables bias, −0.6σ per fit at K = 119 observables; caused the binned/quadratic non-closure | second substance review r3 | "All fit-dependent AN scripts rerun on condor" | Toy closure with many observables and acceptance a ≠ 0 (now `TestFitBias`); existing TestClosure used few observables |
| 3 | HR3 #7.3/#7.4; J r3 l. 96–98 | Template noise biased the Fisher information up: parameters without information got σ ≈ 0.04–0.06 | **the user** ("This stinks of a bug"); r2 reviewer had seen the "floor" and called it a floor | debiasedInformation; all precisions recomputed; the constraint criterion then went through 3 more redesigns (J r3, reader#2, results#1, stats#10) | Run a no-information control (permuted angles) next to every quoted precision; must give ∞ |
| 4 | stats#2, #3, #4, #9, #11, #13; reader#3; code2#1 | Closure and interval machinery: shared-offset toys, 1.5× template noise, hull without interpolation, 40 replicas, Δ wall, coverage of one offset, identities | stats review (before/while jobs ran), then code2 | make_intervals: 194 submissions for one table (93 aborted); make_methods 19 submissions; swapboot cancelled; closure text rewritten 3× | Inject a known defect (duplicate template events, a biased response) and require the test to fail; compare toy q with χ²₁ on one grid point locally (the reviewer did it in minutes on TTsemi_chain) |
| 5 | J 2026-12-07 l. 251–259; HR4 reply l. 318 | Stage table "two partons" row was hadrons about the true W axis (`truth_*` names an axis). AN said the parton stage had P2 correlation 0.89 and hadronisation was "not a loss of information" | lead, while building a table the user asked for in HR4 | Conclusion flipped (parton level 1.00; the shower causes the main loss); make_stages 9 submissions; sec_est rewritten | Limiting case: two massless partons must give correlation ≈ 1 for P2, cos2φ (exact LO relation) |
| 6 | fr2#1, code3#1 | Detector vs generator precision: first explanation mixed LO (184.4 pb) and NNLO (270 pb) normalisations; selected yield lacked the W window (subset 145195 > superset 133469) | fr2 reviewer, then code3 | Abstract numbers changed: efficiency 0.64 → 0.50, gapEffScale 1.25 → 1.16, budDetFactor 1.9 → 1.8 | Unit/normalisation consistency check of yields; assert subset yield ≤ superset yield |
| 7 | code2#2 | Resolved-category precision without template term: 0.0050 → 0.0134 (100–180 GeV), template 86% of variance | code2 | make_resolved rerun; claims "carries most of the information" withdrawn | Checklist: every quoted σ includes the template term (an-writing evidence standard already required it) |
| 8 | records#1 | make_reco_categories response reference = apparent ρ of the selected signal → σ infinite or 40% optimistic. Third occurrence of the same error: VJ 12-02 ("reweighting denominator must be the production ρ"), HR3 reply ("wrong reweighting reference in two scripts") | records review | records rerun on condor, make_reco_categories rerun | Reuse one `productionRho` helper; guard in `polar.responseMatrix` refusing an rGen with W_r0 < 0 |
| 9 | results#3, code2#7, code3#1, code3#4 | Four scripts with their own selection/fiducial definitions diverging from `ttcommon.genSelection` | three different reviews | make_categories, make_truth, make_detgap, make_bkgreq reruns; fiducial definition changed 3× in one round (fr#4: +0.0050 → +0.031; code2#7 → +0.0297) | One shared selection function; cross-check yields against `precYield` |
| 10 | make_estimators_20261207_004033 | 5-h job crashed at the macro-writing step on a tag with a digit | condor failure | 5.0 h + 4.2 h rerun turnaround | End-to-end local run on ~1% of events (including writing macros) before submitting |
| 11 | fr#6 → code2#1, #4 | All-free closure and the curvature explanation accepted by the reader pass on numbers from tests that were identities/unpaired | code2 | make_methods ×5 more submissions on Dec 8; text rewritten again | Same as #4 |
| 12 | fr2#20 | Production-model coefficient taken from the shared-event bootstrap: 0.10 → 0.18; foundation total 0.0110 → 0.0114–0.0230 | fr2 | make_foundation, budget, 5 sections | Validate MC uncertainties on independent halves before quoting (the note had this test in hand) |

Also notable (smaller cost): results#6 / code2#11 (LHE rows permuted when a chunk was missing; fixed in make_syst,
then found unfixed in 4 other scripts); records#2 (stitching by replacement discarded 18% of the tt̄ signal); records#8
(11 stale record files on EOS because `submit_an.py` restaged on size only); stats#1 (float equality
`shifts == 0` would have crashed make_methods after the first charge; caught before the run).

## 3. Unit tests and mutation testing

### 3.1 Did tests catch what mattered?

- **Caught by a unit test before review:** I found **no** journal or review entry in the Vpol / Vpol_tt_semi era
  where a unit test failed on a real bug before a review found it. The one such entry in the repository is ZX-era
  (`analysis/SENSITIVITY_JOURNAL.md` 2026-11-20: the Angle3D plugin test found 21 of 36 repeated-index triples).
  **[inf: absence in the record, not proof of absence]**
- **Bugs in code that had passing unit tests** (8):
  1. `bvana.polar.fitTheta` bias (J r3 l. 148; test_polar TestClosure passed; found by review).
  2. `bvana.polar` Fisher information with noisy templates (no-information floor; found by the user, HR3#7.3).
  3. `precisionFromInformation` dropped a well-measured parameter coupled to an unconstrained one (J r3 l. 152).
  4. `bvana.intervals.neymanInterval`: TestNeyman (FC Table X) passed, but the hull biased widths low by up to one
     grid step (stats#4); after TestNeymanCoarse was added, linear interpolation across the Δ wall still put the ends
     0.02–0.05 inside (stats#11).
  5. `intervals.templateCovariance` / `profileToys`: mutants `wt` for `wt**2`, no reweighting, `dataCov` ignored all
     survived (stats#6).
  6. Vpol acceptance bug in `bvana.polar` (VJ 12-02: σ(ρ00) 0.010 < ideal 0.072; tests closed only at a = 0).
  7. Vpol split-half closures tautological; five surviving mutants (VJ 12-02).
  8. `bvana.joint` "vacuous neutrino 'small' test" (J r2 l. 66); DM#3 (`ptrAt(0)` mutant passed all tests).
- None of the conceptual (a) or statistics (c) findings of round 4 would have been caught by a unit test of the
  kind written here: they are about what a script computes relative to what the text claims, or about the design of a
  validation **[inf]**.

### 3.2 Mutation effort

- Mutants named in the record for the current study era (Dec 2–9): VJ ≈ 10 (3 acceptance + 6 for the five surviving
  mutants + 1), J ≈ 4 (neutrino, TestFitBias, test_stationary ×2), records ≈ 14 (C++ 3 + 4 by reviewer + pdgId 1,
  Python 3, stitch 3), stats ≈ 25 (5 caught + 5 survived initially, then templateCovariance 2, dataCov 1, interpolation 3,
  profileQ 1, feasibleStart 2, nanquantile 2, random starts 3, √q 1), code3#11 1, DM M1–M8 8, SJ 2026-12-06 ≈ 12.
  **≈ 75 mutants over ≈ 10 test files in one week.** SJ (ZX era) names ≈ 65 more.
- The single most expensive review item by follow-ups is about test coverage: **stats#6, 4 reviewer rounds and 5
  lead replies** (feasibleStart removed, then 4M jobs failed, restored, random starts added, untested, a first test
  that "did not discriminate", then a mock test). Records#4 (no tests for new logic) needed 2 rounds; DM#3 1.
- Test code is a small share of the code: since c215219 (Dec 2) 1480 lines added in test files against 16943 in
  other .py/.cc/.h files (8%).

### 3.3 Nontrivial vs trivial tests (function count, by test name; spot-checked bodies) **[inf: classification]**

| scope | test functions | nontrivial numerics | nontrivial logic (selection, parsing, merging) | trivial (config, wiring, formatting, error messages) |
|---|---|---|---|---|
| `analysis/tests/` | 238 | ≈ 86 (36%) | ≈ 101 (43%) | ≈ 48 (20%) |
| `analysis/studies/vpol/test_*.py` | 5 | 1 | 4 | 0 |
| `notes/Vpol_tt_semi_AN/test_*.py` | 7 | 2 (stitch) | 1 (readNumbers) | 4 (macro formatting, power10) |
| current-study backends (test_polar, test_spin, test_joint, test_intervals, test_neutrino + the two above) | 67 | 58 (87%) | 5 | 4 |

So the **current study's** tests are overwhelmingly numerical; the trivial tests sit in ZX-era framework code and
in files outside the requested scope:
- `simulation/configs/test_analysisConfig.py`: 51 tests, 1131 lines, mostly schema and wiring
  (`test_yaml_values_reach_modules`, `test_wiring` ×2, `test_default_matches_previous_hardcoded_setup`,
  `test_unknown_keys`, `test_missing_keys`); SJ records "3 wiring mutations caught", "5/5 mutations … table name
  without channel" — wiring that CLAUDE.md says needs no test.
- `planning/test_make_samples_table.py`: 32 tests for a table generator (e.g. `TestRender.test_midrule_between_processes_only`,
  `TestCache.test_hit_skips_fetch`).
- Examples in scope: `analysis/tests/test_framework.py::Plotting.test_ten_curves_have_distinct_colours`,
  `::Plotting.test_ratio_lines_keep_the_curve_colours`, `test_condorKinds.py::Kinds.test_shipped_scripts_import_in_the_job_layout`,
  `test_e2cPlots.py::Fine.test_refines_processes`, `test_jetstudy.py::test_variants_are_unique_and_nominal_first`,
  `test_bkgstudy.py::Veto.test_definitions_unique`, `notes/Vpol_tt_semi_AN/test_anNumbers.py::TestPower10.test_format`.
- `anNumbers.py` and `test_anNumbers.py` exist as three diverging copies (notes/Vpol_AN, Vpol_tt_semi_AN,
  ZX_careful_AN; different md5) — duplicated tests of duplicated code.

## 4. Human reviews: recurring complaints

HR1 (Vpol, 9 sections), HR2 (Vpol, short; redirects the study), HR3 (9 sections + 15 general points), HR4 (10 sections
+ follow-ups + answers to questions).

1. **Structure / dependency order** (every round): HR1 "this section may need to be moved to after #3", "This section
   is misleadingly named"; HR3 "Forward references (ie to later in the text) for critical facts are never
   acceptable", "#6 This section belongs a lot earlier", "why is it so much later in the text? This is not
   acceptable", "Again with the forward-references :(", "Oh here is the information about selections: why is this
   section 10?????", "Why are we repeating ourselves? :("; HR4 "Sec 7.5: oh here is the discussion fo the charge-flow
   observables … the structure needs to be made more clear". HR4 also says "the structure and style are greatly
   improved", yet round-4 agents still found 4 structure items (fr#15, reader#6, fr2#14, fr2#15) and the reorder in
   fr#15 created the converse dependency (3 reviewer rounds).
2. **Terse writing**: HR3 "Bullet four is written as though you are being charged money for each word", "no reason to
   be using incomplete sentences and terse language", "it is not a sin to use more words".
3. **Conservatism / closure standard**: HR3 "closure being within 3 sigma is not nearly convincing enough", "#4 I am
   again worried that reproducing results within 3 sigma is not good enough", "Closing within 3 sigma is simply not
   good enough. And failing to close within 3 sigma is completely unacceptable"; HR4 "#8 … I do not think this
   demonstrates sufficient closure", "I am again concerned that these responses are not flat". Round 4 still has 7
   items of the "2–3σ called consistent" pattern (Section 1.1 #3).
4. **Asked twice or more**:
   - event selection before results: HR1 general and #7 ("I was expecting a description of the event selection"),
     HR3 ("We are also missing a discussion of the event selection") — 3 requests over 2 rounds;
   - MadGraph polarized samples: HR3#2 "concerned and alarmed", HR4 "I am still very concerned" (the HR3 answer had
     said "mechanism inside MadGraph not identified"; solved in r4 as weight truncation);
   - spurious precision without information: HR3#7.3, #7.4 ("stinks of a bug"), HR4#8 "I am still a bit nervous about
     this spurrious constraint", answer 6 "We need to do something more robust";
   - closure: HR3 (three places) and HR4#8;
   - duplicated studies: HR3 "Why are we repeating ourselves? :(" then HR4#11 "Who cares about the identical study on
     a smaller sample? … Drop the studies on the smaller sample";
   - finish before returning: HR3 "should not mark a step as completed while there are still outstanding pieces that
     can be easily fixed (eg the Herwig bug …)", and "we should never just accept bugs";
   - plots read by the user, not by the agent: HR3#7.2 "The residuals seem to be very much NOT flag … Do we need to add
     an additional 'verification' step to the workflow?"; HR4#8 "huge noise in the histograms".
5. **A user-caught bug that agents had passed**: HR3#7.3/7.4 (template-noise information, incident #3 above).
6. **Earlier conclusions not holding**: HR4 "I thought we saw earlier that pT weights dramatically reduced the
   hadronization/color reconnection uncertainties. Was this incorrect? What changed?" (answer: the earlier result
   came from a sample whose MC uncertainty exceeded the differences).
7. **Positive**: HR3 "I liked that you had a separate agent perform a comprehensive review and find bugs: that seems to
   have been highly effective."
8. **Claims in replies to the user later found wrong by agent reviews** **[inf: matched by content]**: HR3#6.2 bias
   "removed by iterating the templates" (reader#4: contradicts the AN's own argument); HR3 "the simulated decays
   contain exactly the l ≤ 2 harmonics" (fr2#5: tested on the wrong sample, W⁻ p = 0.01 on the right one); HR3#5.1
   "The story does not change" at detector level (fr2#1: 1.6× worse, unexplained); HR4#8 replica widths 0.84–1.03
   called adequate (stats#7, code2#1); HR4#11 "the FSR hint without the window is not confirmed" (results#5: 2.6σ
   residual); HR4#8 Bayesian coverage "62–78% (expected 68 ± 3%)" (reader#9: 2σ and 3.3σ).

## 5. Review cost (follow-up rounds)

Counted from `> Reviewer:` lines per item; "follow-up" = first reviewer reply did not say resolved.

| file | items | reviewer replies | items with ≥ 1 follow-up | most rounds |
|---|---|---|---|---|
| code2 | 14 | 17 | 3 | #11 (2 + a correction) |
| code3 | 14 | 17 | 3 | #4, #5, #9 (2) |
| final-read | 23 | 40 | 12 | #6 (4, incl. a reopening) |
| final-read2 | 22 | 28 | 5 | #5 (3) |
| reader | 20 | 31 | 8 | #3, #9, #10 (3) |
| records | 9 | 16 | 5 | #2, #6 (3) |
| results | 7 | 9 | 2 | #1, #5 (2) |
| stats | 14 | 27 | 6 | #7 (6), #6 (4) |
| **total** | **123** | **185** | **44 (36%)** | |
| DM | 5 | 5 | 1 (open) | |

- 62 extra reviewer turns beyond one per item; 205 `> Claude:` replies in the 8 files.
- Follow-up rate by class: (a) 10/20, (g) 2/2, (c) 16/42, (b) 5/13, (e) 6/21, (d) 4/21, (h) 0/3.
- Passes per round: round 4 had **8 agent review passes** on one AN (reader, results, stats, records, final-read,
  final-read2, code2, code3; Dec 5–9) plus DM. Round 3 had ≥ 5 (substance, reader, second substance, re-review, reader
  after fit fixes; J l. 114–176). Round 2 had 1 (J l. 59).

## 6. Results that changed materially because of a bug or a wrong definition

| result | introduced | caught | by | change |
|---|---|---|---|---|
| Herwig ρ00 shift (make_methods) | Vpol / r2 (vpolhepmc) | r2 (found), fixed r3 | lead, then user insisted | 0.07–0.15 was an artefact; fit-difference shift 0.011 (J r2) |
| odd-parameter precisions without information | r2 | r3 | user (HR3#7.3) | σ 0.04–0.06 → unconstrained |
| fit bias of `fitTheta` | Vpol 12-02 | r3 | 2nd substance review | −0.6σ per fit; non-closure of binned/quadratic explained; all fits rerun |
| joint correlations "7–9 > 3σ" | r2 | r2 | reviewer | MC noise of the truth → 1–2 |
| make_estimators variation shifts | r3 | r3 | reviewer | shower-level window gave a +0.025 ρ00 artefact |
| "two partons" stage row | r3 | r4 | lead (building a user-requested table) | was hadron level; parton correlation 0.89 → 1.00; conclusion on where information is lost flipped |
| W⁺/W⁻ "charge tension" (Herwig 3.2σ, CR2 2.6σ) | r3 | r4 | 4M samples | fluctuation of the 400k sample |
| pT weights remove CR/Herwig shifts | Vpol r1 | r4 | user question | partly; small-sample result |
| σ(ρ00) of W⁻ linear moments | r4 regeneration | r4 | results#1, stats#10 | 0.0197 vs 0.0090 (noise-level Δ verdict); odd fixed → 0.0085 both |
| truth ρ00 in 200–300 GeV | r3 (TTsemi_ext1, top pT > 200) | r4 | reader#1 | 0.546 vs 0.559 → 0.566 on the 4M set |
| fiducial − inclusive ρ00 | r4 | r4 | fr#4, code2#7 | +0.0050 → +0.031 → +0.0297 |
| detector-level efficiency / factor | r4 | r4 | fr2#1, code3#1 | 0.64 → 0.50; 1.25 → 1.16 (abstract) |
| resolved precision 100–180 GeV | r4 | r4 | code2#2 | 0.0050 → 0.0134 |
| production-model coefficient | r4 | r4 | fr2#20 | 0.10 → 0.18 |
| reco-category σ | r4 | r4 | records#1 | infinite / 40% optimistic → finite, equal charges |
| category yields | r4 | r4 | results#3 | ×1.31 too high, σ 13% optimistic |
| sideband interpolation effect | Vpol | r4 | reader#14 | "several hundredths" → 0.85 ± 0.03 |
| FC Δ interval ends | r4 | r4 | stats#11 | 0.02–0.05 too narrow |
| polarized-sample purity | r2/r3 | r4 | user twice (HR3#2, HR4) | MadGraph weight truncation; ME-weighted samples used instead |
| Vpol acceptance (σ 0.010 < ideal 0.072); pileup weight silently 1 | Vpol | Vpol | lead (symptom), rerun | bvana.polar ratio model; reco rerun |

## 7. What check, placed where, would have caught each class (data-driven list, not a workflow proposal)

- **"Test the test" before any validation job** (would have caught pattern 1.1#1, incidents #4, #11; 6 instances, 4
  top-severity): run the validation on an input with a planted defect and require failure; state the analytic
  expectation of the pull width/coverage first.
- **Local end-to-end smoke run on ~1% of the events, through macro writing, before condor** (incident #10, the 9
  rv=1 failures, stats#1, records#2 OOM): one command per script.
- **Shared single-source helpers + asserts** for selection, production-ρ reference, LHE pairing, luminosity
  (pattern 1.1#4, incidents #8, #9, code2#11, code2#12; ≥ 9 instances): grep for an existing helper before writing;
  asserts such as subset yield ≤ superset yield, W = d1 + d2, W_r0 ≥ 0, row identity.
- **Limiting-case / known-answer checks** for any new stage or definition (incident #5, polarized samples, Herwig
  truth): partons give correlation 1; polarized samples give 0/1; no-information control gives ∞.
- **Precision checklist enforced in code, not prose**: every σ returned with its template term and its
  no-information control, MC uncertainty validated on independent samples (pattern 1.1#2; 7 instances; incidents #3,
  #7, #12).
- **2–3σ trigger**: any quoted residual between 2σ and 3σ blocks "consistent" wording until investigated (pattern
  1.1#3; 7 instances, despite HR3).
- **Stale-output lint at build time**: typed numbers in .tex, generated tables older than their script or than the
  last run, text bullets not backed by macros (pattern 1.1#5; ≥ 9 instances, mostly class d).
- **Order of passes**: reader passes accepted numbers that code passes later overturned (pattern 1.1#8; 5 instances)
  — a code/statistics pass before the reader pass would avoid re-opening resolved items.

## Appendix A. Per-item classification (round 4)

code2: 1 c (major), 2 c (major), 3 a, 4 c, 5 c, 6 a, 7 a, 8 a, 9 c (with b: unguarded fit), 10 b, 11 b, 12 d, 13 h, 14 d.
code3: 1 b (major), 2 c (major), 3 d (major), 4 b, 5 a (reviewer wrong), 6 c, 7 c, 8 c, 9 c, 10 d, 11 d (bundle: typed
number, units, memory leak, stale table, comment, docstring, parser), 12 c, 13 a, 14 a.
final-read: 1 c, 2 c, 3 a, 4 a, 5 c, 6 c, 7 a, 8 c, 9 c, 10 d, 11 d, 12 d, 13 d, 14 e (scope; led to the whole
resolved-category WP), 15 e, 16 e, 17 e, 18 a, 19 c, 20 c, 21 c, 22 e, 23 e.
final-read2: 1 a, 2 c, 3 c, 4 c, 5 c, 6 e, 7 d, 8 e, 9 e, 10 e, 11 e, 12 e, 13 d, 14 e, 15 e, 16 d, 17 c, 18 a, 19 e,
20 c, 21 d, 22 a.
reader: 1 e (also exposed an (a): ext1 truth bias), 2 c, 3 c, 4 a, 5 d, 6 e, 7 d, 8 c, 9 c, 10 a, 11 e, 12 a, 13 d, 14 d,
15 c, 16 c, 17 e, 18 e, 19 e (questions), 20 a.
records: 1 a (blocking), 2 b (blocking), 3 a, 4 g, 5 b, 6 f, 7 h, 8 b, 9 h.
results: 1 d (blocking; with a c component), 2 b, 3 b, 4 c, 5 c, 6 b, 7 d.
stats: 1 b, 2 c, 3 c, 4 c, 5 c (all blocking), 6 g (also reuse: script reimplemented library functions), 7 d, 8 c,
9 c, 10 d, 11 c, 12 b, 13 c, 14 b.
Borderline choices: code2#14, fr2#16, reader#14 (d vs a); stats#4, #11 (c vs b); fr#14 (e vs scope); reader#12 (a, open).
