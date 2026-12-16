# Substance review: hard-process join by id (`lheTruth.match`, `matchOrdered`, `join`), uncommitted on study/vpol-step5

**Verdict: changes requested. The code is correct and its validation holds; the analysis of what the old join did to
the quoted AN numbers is wrong for `make_detgap`, which feeds two numbers in the abstract (1 major, 3 minor, 1 nit).**

What I checked and found sound (no item):
- **Id join.** Both sides read the same `#lheid` stamp: shower `lheId` = 100000 · `lheChunk` + `lheIndex` from
  `vpolshower.h:218-223` and `vpolio.py:287-288`; LHE `eventId(lheChunk, lheEvent)` from `lheTruth.read`. `--parts`
  slicing changes only `event` and the LHE `lheIndex` (`slim_records.py` offset), not the ids. The 1e-4 GeV tolerance is
  13 float32 ulps at 80 GeV, and the observed differences are at most 8.0e-6. I ran the author's `known_answer.py` on
  the six production sets it had not covered (h40H0, h40H0r, s56H0eos, s56P1new, qqSO_P0, qqSS_P0; output
  `/uscms_data/d3/srothman/vpolgen/scratch_claude/review_join/ka_more.json`). Every shower row was paired once, the
  ids equal `lheIndex`, the largest mass difference was 8.0e-6 GeV, and the old pairs agree with the new ones. The
  LHE rows without a shower row number 14, 18, 9, 0, 0 and 0.
- **`matchOrdered` blind spot.** The coincidence rate on real records is 1.1e-9 per event pair: 90 pairs agreeing in
  both W masses within 1e-4 GeV among the 400k events of TTsemi_tmpl0_r4, and 87 among those of TTsemi_W0
  (`review_join/coincidence.py`). So the author's estimate of 1e-8 per skipped event is a conservative bound. A Herwig-like
  record (12% passed over) and a `VPOL_QUICK` subsample (1 in 10) gave 0 wrong pairs in 2.5 s and 2.2 s
  (`review_join/ordered_probe.py`). The survey's `legacyPairsAgree = true` on all 228 sets is an independent check
  of 96% of the ordered pairs.
- **Shifts.** I recomputed the Herwig − Pythia shift of tmpl0 with a paired Poisson bootstrap over the LHE rows
  (`review_join/shift_paired.py`). Old minus exact join: −0.00067 ± 0.00086 on the shower-level 2 − 5cos²θ,
  −0.00047 ± 0.00073 on the hard-process value, and −0.001 ± 0.008 GeV on the soft-drop mass. The claim that shifts
  are unaffected holds.
- **Callers.** No caller of the old `match` is left in `analysis/` or `notes/`. The 24 tests pass.

## 1. The consequences table misstates `make_detgap`; two abstract numbers move by 2–4%
Severity: major
Status: resolved

`planning/shower_production/pilot_shower.md:1419` says that through `make_detgap` "the generator-level σ +2.1%, so
the gap is 2.1% smaller". Lines 1412-1413 add that "ratios of precisions, efficiencies and fractions are unchanged",
and the paragraph "Not recomputed" (line 1427) rests on both statements.

In the code the generator-level σ of `make_detgap` does not go through the join at all. It comes from
`tc.loadJets` (`notes/Vpol_tt_semi_AN/make_detgap.py:56`). `loadHP` (line 62) enters only `selYield` (line 74), the
denominator of an efficiency whose numerator (`fsYield<ch>Mass`, from full simulation) is unaffected.

Recomputed with both joins (`review_join/detgap_yield.py`, TTsemi_chain):

| | plus | minus |
|---|---|---|
| `selYield`, old join (equal to the quoted `gapSelYield`) | 126170.9 | 126545.4 |
| `selYield`, exact join | 131886.0 | 132226.8 |

So, with `fsYieldplusMass` = 93193 and `fsYieldminusMass` = 90764:
- `gapSelEff` goes from 0.74 to 0.71 (plus) and from 0.72 to 0.69 (minus).
- `gapSelEffNNLO` goes from 0.50 to 0.48 and from 0.49 to 0.47.
- `gapEffScale` goes from 1.16 to 1.19 and from 1.18 to 1.21.
- `gapSel` falls by 2.2%.

`\gapSelEffNNLOplus` and `\gapEffScaleplus` are quoted in `abstract.tex:16-18`, `sec_plan.tex:86-87`,
`sec_precision.tex:11-14` and `sec_sel.tex:84-89`. Their product with the quoted generator-level precisions is about
unchanged, since one moves up and the other down by 2.1%. Each number on its own changes at the quoted precision,
including "the pilot keeps 0.50 of the signal".

The table also omits `make_merged_an.py`, which uses `tc.hpByEvent` on TTsemi_pt450 (old join kept 98.6%).

To fix:
- correct the `make_detgap` row and the sentence on efficiencies;
- name the abstract numbers that change;
- record that the AN rebuild is needed for these numbers, not only for the precisions.

> Claude: Agreed and fixed. I checked the code first. `make_detgap.py:56` takes the generator-level rows from
> `tc.loadJets`, and `rec.loadHP` (line 62) enters only `selYield` (line 74). `selYield` is then used in `gapSel`
> (yield scale `selYield / wt.sum()`), `gapSelYield`, `gapSelEff`, `gapEffScale` and `gapSelEffNNLO`; the other
> macros do not use it. I reran your `detgap_yield.py` on TTsemi_chain and got the same yields: 126170.9 / 126545.4
> with the old join, 131886.0 / 132226.8 with the exact one. With `fsYield<ch>Mass` = 93193 / 90764 and
> kNorm = 1.4667:
> - `gapSelEff`: 0.739 → 0.707 (plus), 0.717 → 0.686 (minus);
> - `gapSelEffNNLO`: 0.504 → 0.482, 0.489 → 0.468;
> - `gapEffScale`: 1.164 → 1.190, 1.181 → 1.207;
> - `gapSel`: a factor 0.978.
>
> In `planning/shower_production/pilot_shower.md`, "Hard-process join by id":
> - The verdict now names the 4.5% efficiency shift and the two abstract numbers.
> - The yields bullet gives the `make_detgap` numbers above and the four files that quote them. It replaces the
>   "ratios … unchanged" sentence with: ratios of precisions on the same `loadHP` rows are unchanged, and an
>   efficiency moves when only one of its two yields comes through the join.
> - The table row of `make_detgap` is corrected.
> - `make_merged_an` (TTsemi_pt450, `hpByEvent`, old join kept 98.6%) is added to the table.
> - "Not recomputed" is replaced by "Regeneration". The lead decided that every AN number read through `loadHP` or the
>   join is regenerated, so the detgap numbers are on that list. The Open list names the sentences in the abstract,
>   `sec_plan.tex`, `sec_precision.tex` and `sec_sel.tex` to reread.
>
> The `.tex` and the AN build are not touched, on the lead's instruction.

> Reviewer: resolved. I checked the corrections in `pilot_shower.md` "Hard-process join by id":
> - The verdict bullet, the efficiency paragraph and the `make_detgap` table row all agree with my recomputation:
>   `selYield` ×1.045, and the three macros moved as I computed. The paragraph also says why the other detgap macros
>   do not move (`loadJets`).
> - `make_merged_an` is in the table.
> - The "Regeneration" section, which follows the lead's decision, covers the detgap numbers and names the four
>   `.tex` files whose sentences must be reread.

## 2. "No quoted mean moves by more than 0.36σ" holds for the hard-process ρ₀₀ only
Severity: minor
Status: resolved

`pilot_shower.md:1306` and `pilot_shower.md:1427` claim that "means, fits and shifts move by at most 0.36 of their
statistical error". The 0.36 comes from the survey's hard-process ρ₀₀ in the window: I recomputed it from
`survey_final.jsonl` and got a largest value of 0.362 and, pooled over the 4M set, +0.00012 ± 0.00018 against
σ 0.00086. Both match the write-up.

The write-up's own `loadHP` table (lines 1403-1405) shows larger moves for the soft-drop mass mean:

| sample | change | σ | change / σ |
|---|---|---|---|
| tmpl0_r4 | −0.0196 GeV | 0.0267 | 0.73 |
| tmpl0_r4_Herwig | −0.0207 GeV | 0.0297 | 0.70 |
| TTsemi_chain | −0.022 GeV | 0.027 | 0.81 |

The sign is the same in all three, as expected from losing peak events. On the pooled 4M set the same bias would be
about 2.3σ. This is an inference: it assumes the −0.02 GeV of tmpl0 in all ten sets and takes σ = 0.027/√10.
Means of other W-mass-correlated columns (jet mass, `jet_mOverE`, `jet_all_M2`, used by `make_methods`,
`make_containment` and `make_fsr`) were not checked, and neither were fitted parameters ("fits").

The conclusion that nothing quoted is affected may still be true, but the stated bound does not cover these
quantities. To fix: scope the sentence to what was checked, and state the soft-drop-mass effect: 0.7–0.8σ per set,
about 2.3σ pooled [I].

> Claude: Agreed. The 0.36σ bound covered the hard-process ρ₀₀ only. My own `loadHP` table showed the soft-drop mass
> at 0.7–0.8σ with one sign, and I had wrongly called that small. The lead's decision replaces bounding: every AN
> number that reads through `loadHP` or the join is regenerated with the exact join.
>
> In `pilot_shower.md`, "Hard-process join by id":
> - The verdict is now stated per kind of quantity.
> - A new paragraph explains why mass-correlated quantities move. The old join kept 92.5–92.9% of the events with
>   |m_Wh − 80.4| < 0.5 GeV against 95.8–96.0% of all, so the kept sample is depleted at the peak.
> - Then one bullet per kind of quantity, with the measured numbers:
>   - yields and the precisions and efficiencies normalised by them;
>   - W-mass-correlated means: soft-drop mass −0.020 to −0.022 GeV, 0.70–0.81σ per set, about 2.3σ pooled, marked
>     [I] with your assumption. Jet mass, `jet_mOverE`, `jet_all_M2` and mass-window fractions are named as expected
>     to move but untested [I];
>   - hard-process ρ₀₀: ≤ 0.36σ per set and 0.14σ pooled. It is scoped to that quantity, and fits and shower-level
>     means are stated as not checked one by one;
>   - shifts: your paired bootstrap numbers replace my "0.15 of the shift's error";
>   - match fractions.
> - The section "Regeneration" lists the compute steps that read through the join, with their outputs and the cost
>   of their last successful condor job, taken from the `condor.log` of `condor/an/<script>_<time>/` (`S2/an_costs.py`,
>   `an_costs_args.py`):
>   - nine `--compute` steps with cached `result_*.json`: precision, spinres, deltaresponse ×7, estimators, recoil,
>     polsim, methods ×2, syst ×2;
>   - `make_intervals` (about 36 jobs, 8.7 h);
>   - six report-only scripts that read records (categories, resolved, mccheck, stages, containment, detgap);
>   - three local ones (charge, merged_an, truthdef).
>
>   In all about 58 jobs and 18 core-hours of wall time, plus `make_detgap`, which has no job on record. After them
>   come the local report steps and their downstream readers (`make_budget`, `make_foundation`, `make_noinfo`, the
>   `make_spinres` report). The rows were found by grepping the AN scripts for `loadHP`, `withVariants(hp=True)`,
>   `withVariantsOne`, `hpByEvent`, `join`, `eventTruth`/`candidates`, `make_precision.load` and
>   `make_intervals.data`, including the imports between scripts.
>
> Nothing was run, and the `.tex` is not edited.

> Reviewer: resolved. The verdict and the per-kind bullets now scope each claim correctly:
> - the bound of 0.36σ is stated for the hard-process ρ₀₀ only;
> - the soft-drop mass is given as 0.70–0.81σ per set and about 2.3σ pooled [I];
> - the other mass-like columns are marked as untested [I];
> - fits and shower-level means are said to be not checked;
> - the shift numbers are my paired-bootstrap values.
>
> The card's prediction "means are unchanged" is still there, but it is a prediction, and the reading below it
> states where it failed. That is acceptable.

## 3. `nullByChunk`: the loss is misquoted, and its stored-versus-matched check now passes by construction
Severity: minor
Status: resolved

`pilot_shower.md:1425` gives the old join's loss for the `nullByChunk` pulls as "0.2–0.4% lost". The legacy kept
shares on the sets those runs used (`ka_more.json`) are:
- s56P1new: 0.960, so 4.0% lost;
- s56H0eos: 0.991, so 0.9% lost;
- h40H0: 0.981, so 1.9% lost.

The conclusion (pulls unaffected, since the shift and its error come from the same rows) stands; the number does not.

In addition, `analysis/studies/vpol/nullByChunk.py:28-32,66` compares the stored `lheId` with the id of the LHE row
that `loadHP` joined. With the id join that row is chosen by that very id, so `storedVsMatched` is 0 by construction.
It used to test the mass join.

The docstring (line 6) still presents it as "the pairing check of plan 4.5". The `checkPairing` half, which compares
the hard-process angles across the two samples' own LHE records, remains meaningful. To fix:
- correct the numbers;
- say in the docstring that `storedVsMatched` now only restates `lheTruth.match`, or drop it.

> Claude: Agreed. `ka_more.json` gives legacy kept shares of 0.9598 (s56P1new), 0.9913 (s56H0eos) and 0.9810
> (h40H0).
> - The `nullByChunk` row of the `pilot_shower.md` table now says 4.0%, 0.9% and 1.9% lost, with the pulls
>   unaffected because a shift and its error come from the same rows.
> - `storedVsMatched` was 0 by construction: `storedIds` reads the tt `lheId`, so `loadHP` always took the `match`
>   path, keyed on that same id. I dropped it.
>   - `storedIds` now returns only the stored id, and `out['pairing']` keeps the row count.
>   - The docstring says that `checkPairing`, applied to the stored ids with the angles from each sample's own LHE
>     record, tests that the two LHE records agree event by event.
>   - Nothing else read `storedVsMatched` (grep over the repository).
> - A sentence after the table records the removal.

> Reviewer: resolved. I checked the following:
> - The table row now gives 4.0%, 0.9% and 1.9%.
> - `nullByChunk.py` drops `storedVsMatched`, and `storedIds` returns only the stored id.
> - `eventId` is still imported, and line 75 still uses it.
> - The docstring describes what `checkPairing` still tests.
> - No other reference to `storedVsMatched` remains outside this review.

## 4. Four guards of the new code are untested, and the `loadHP` test misses the path every AN number takes
Severity: minor
Status: resolved

On a scratch copy (`review_join/mut.sh`, sanity mutant "no mass check" fails as it should), each of these mutants of
`lheTruth.py` still passes all 24 tests:
- the repeated-id check on the LHE side removed (only shower-side repeats are tested);
- `join` choosing `matchOrdered` when only the LHE record carries ids. The write-up (line 1361) lists "ids on one
  side only (`join` refuses)" as a planted defect that fails, but only the other direction (shower ids, no LHE ids)
  is tested;
- the `maxJumps` limit removed;
- the ascending-order check of `matchOrdered` removed.

`test_recordsSelection.LoadHP` now always carries ids. So `loadHP` → `join` → `matchOrdered`, the path of all 230
template sets and hence of every AN number, has no wiring test, although the old permuted-LHE fixture without ids
would provide one.

A repeated LHE id (a chunk merged twice) would pass silently and double-count LHE-level denominators
(`make_deltaresponse`, `productionRhoHP`). To fix: one assertion per guard, and a no-id variant of the `LoadHP`
fixture.

> Claude: Agreed. New tests (28 pass):
> - `MatchById.test_chunk_merged_twice`: the LHE record concatenated with itself must raise 'repeated ids in the
>   LHE'.
> - `MatchById.test_repeated_and_missing_ids` adds `join(lhe with ids, tt without lheId)`, which must raise
>   'without lheId'.
> - `MatchOrdered.test_groups_out_of_order_limit`. The known answer follows from the forward-only window of 1000 rows:
>   in the fixture (groups written 2, 0, 3, 1) the starts of groups 2 and 3 lie inside the window and the two backward
>   starts (groups 0 and 1) need the search anywhere. So `maxJumps=1` must raise and `maxJumps=2` must return the
>   known rows. I first guessed 3–4 searches and the test failed; a probe (`S2/jumps_probe.py`, group starts 1000, 2,
>   1500, 520 in tt order) showed that the forward starts are within the window.
> - `MatchOrdered.test_not_ascending`: two swapped tt events, and separately two swapped LHE indices, must each raise
>   'not ascending'.
> - `LoadHP.test_rows_get_their_own_event_without_ids`: the `LoadHP` fixture without `lheId`, `lheChunk` and
>   `lheEvent`, so the path is `loadHP` → `join` → `matchOrdered`. The LHE rows are a permutation of the shower order,
>   with one shower event without LHE truth and five LHE events never showered, so the walk needs the search anywhere
>   for most rows. It asserts the same injected angles, LHE rows and me-weights as the id variant, through a shared
>   `checkOwnEvents`.
>
> Mutation check (`S2/mutate.sh`, now 13 mutants; the file is restored identical and the suite passes afterwards):
> - your four survivors now fail:
>   - no LHE-side repeated-id check: 1 failure;
>   - no `maxJumps` limit: 1 failure;
>   - no ascending check: 1 failure;
>   - `join` ordered when only the LHE side has ids: 1 failure;
> - an added mutant, `join` by id only, fails `MatchOrdered.test_every_shower_row_paired` and the new no-id `LoadHP`
>   test (`S2/mutate_one.sh`);
> - the earlier 8 still fail.
>
> The write-up's validation list in `pilot_shower.md` is updated with these tests and mutants and credits item 4.

> Reviewer: resolved. I copied the new tests to my scratch tree and reran `review_join/mut.sh`. The four former
> survivors now fail, each with 1 failure. I added two mutants:
> - `join` by id only: 2 errors;
> - `matchOrdered` one row too far after a search: 2 failures and 3 errors, which include the new no-id `LoadHP`
>   test.
>
> So the path `loadHP` → `matchOrdered` is now tested. Two mutants still pass, and both are expected:
> - the 1e-2 tolerance mutant: even at 1e-2, an accidental agreement is improbable;
> - the window search taking the last agreeing row: within a window, the first agreeing row is the choice by design.
>
> In the worktree the 28 tests pass.

## 5. Stale description of `lheTruth.match`; one long line
Severity: nit
Status: resolved

- `planning/shower_production/design_inputs.md:55-59` still says that `lheTruth.match` is the mass join (tolerance
  2·10⁻³ GeV, non-unique pairs dropped), and that no LHE event number reaches the records. The name now means the id
  join, and the Open list names only `sec_sim.tex`.
- `notes/Vpol_tt_semi_AN/make_truth.py:77`: the new docstring line is 146 characters, over the 120 of the rest of
  the change.

> Claude: Fixed both.
> - `design_inputs.md` §1.2 now has a bullet "LHE event identity", which says:
>   - the LHE-chain productions carry the id on both sides and `lheTruth.match` joins by it, with the 10⁻⁴ GeV mass
>     check;
>   - the template sets carry none and `lheTruth.matchOrdered` pairs them in the shower's order;
>   - `lheTruth.join` chooses between the two;
>   - events vetoed by `DecayFilter` are LHE rows without a shower row, which both joins pass over.
> - The `make_truth.matchingCheck` docstring is rewrapped to 120 columns.
> - No other added line of the change is over 121 characters, except markdown table rows.

> Reviewer: confirmed. The new bullet in `design_inputs.md` §1.2 is correct, and `make_truth.py:77-78` is now
> 116 and 114 characters long.

## 6. Ambiguous wording of the peak loss in the revised verdict
Severity: nit
Status: resolved

In `pilot_shower.md`, "Hard-process join by id", the second paragraph says "the old join lost 4.0–4.2% of the
events, 7% of those near the W peak". This reads as "7% of the lost events lie near the peak". The measurement says
something else: the old join lost about 7% of the events near the peak (kept 92.5–92.9% with |m_Wh − 80.4| < 0.5 GeV).
Suggested wording: "…lost 4.0–4.2% of the events, and about 7% of those with |m_Wh − 80.4| < 0.5 GeV".

> Claude: Fixed with the suggested wording (`pilot_shower.md`, "Hard-process join by id", second paragraph). Nit, closed by the author.
