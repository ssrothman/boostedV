# Substance review: Herwig dipole study, code and results (`planning/shower_production/herwig_dipole.md` §2)

Reviewer: general-kit:reviewer (fresh agent), 2026-12-16. Scope: `analysis/studies/vpol/recoilMaps.py`,
`recoilRead.py`, `herwigDipoleSummary.py`, `tests/test_recoilMaps.py`, `pairBenchmark.py --keep-ids`,
`gen/submit_shower.py --full-log`; the result file `vpolresults/result_herwigdipole.json`; the outputs under
`S = scratch_claude/herwig_dipole/`; §0–§2 of the write-up. My checks are in `scratch_claude/review_hdres/` (scripts in
`tools/`, the copied `hd2H1_6_0_events.hepmc.gz`, `check_k1.log`, a mutation copy in `mut/`). Nothing in the
repository or on EOS was written.

**Verdict: changes needed (1 major, 10 minor, 1 nit).** Follow-up: items 1–12 resolved; new items 13–16 (3 minor, 1 nit) open. The library and its record checks are sound. The 16 tests
pass, and the standard-rotation mutant fails 3 of them as claimed. H1 and the template follow D in 100% of events. The
P0 and H0 floor closures hold. The WP3 wiring is exact: I compared all 90 shifts and 200 replicas of `pb_H1all`
against step 1, and the largest difference is 0. The WP3 ids are mapped correctly: on chunk 6, `ids_t1H1_kept` and
`_changed` equal my own row → `lheIndex` mapping. The WP4 regeneration identity, the 47 = 47 coincidence, the
imbalance range, the 46 chunks and the 1.39 TeV double count all reproduce. Every number I recomputed from the result
file matches §2.1–2.3, except where an item says otherwise. The major item is the new explanation of the hadronic 16%,
which the records contradict. The note must not adopt it.

## 1. Level (ii) of H1's hadronic W is after the first emission of the W decay; the 16% are not "decays moved by a map other than D"
Severity: major
Status: resolved

Location: `herwig_dipole.md` §2.1 lines 373–380, §2.3 lines 461–466 (and the "card's reading … was wrong" bullet),
§2.5.1 line 518 ("H1 keeps the lab angle in 84% (hadronic)").

Claim: "level (ii) is, for all three generators (`Meta.truthDefinition`), the W decay pair before the W decay's own
shower". The 16% would then be "decays moved by a map other than D" ([I], pure-boost-like).

Evidence (chunk 6 of t1H1, all 4003 joined events; `review_hdres/tools/wpair_all.py` and `check_k1.py`, log
`check_k1.log`). The regenerated HepMC (`hd2H1_6_0_events.hepmc.gz`, identical to production) was read with a HepMC2
parser that handles orphan incoming particles. The events were matched to `rr_t1H1.npz` through row → `lheIndex` of
`t1H1_6_0.root`.
- The W's end-vertex pair (k = 0) has the LHE lab helicity cos θ (`had_cLab1`) in **100%** of events. D moves every
  hadronic decay, not 84% of them.
- `vpolhepmc`'s `moved()` takes the step-1 lineage sums (k = 1) in **100%** of events: the two step-1 sums always add
  up to the W, because the W-decay shower conserves momentum inside the pair. The stored level (ii) (`had_cLab2`)
  equals k = 1 in 100%.
- "Lab angle changed" coincides event by event (4003/4003) with "k = 1 differs from k = 0".
- Number of particles leaving the two first vertices (2 = no emission, 3 = one emission): the 656 changed events have
  3 in 100%; the 3347 kept events have 3 in 3155 (94%) and 2 in 192.

So H1's level (ii) is the W-decay pair after the first branching of the W decay's own shower, with the gluon summed
into its emitter. The 16% are the events where that first emission changed the pair's direction in the W rest frame.
Both readings are wrong:
- this study's "not emissions, another map";
- step 1's and the card's "the 16% with an emission" (`step1_read.md` line 511; the note, `sec_observables.tex`
  lines 274–276 and HW13): 94% of the kept 84% carry an emission too.

The write-up already contains a hint. The template records (old converter, end-vertex quarks = k = 0) give 100% "D in
the window (no W-decay emission)" (§0 line 89), against 84% in t1H1 with the same shower. That difference is exactly
k = 0 against k = 1.

Why it was missed:
- `TRUTH_DEF` ("else at k = 0 (dipole layout)") and the comment in `vpolhepmc.cc` lines 123–126 describe the dipole
  shower as the k = 0 case. For the W's fermions the code never reaches it in H1.
- `S/tools/wp3_wdecay.py` lists HepMC2 orphan incoming particles as outgoing. That is why `hepmc_wdecay.txt` shows
  "W −24 (698.3 GeV) … out [−24(698.3) …]" at the decay vertex of a 409 GeV top.
- The 65 GeV gluon of event 600000 is inside level (ii) (k = 1), and that emission happened to keep the direction.

The note itself says that level (ii) of H0 holds the W-decay emission (`sec_samples.tex` line 121, the matrix-element
correction). "For all three generators" is therefore wrong for H0 as well.

Consequences to rewrite:
- §2.1: drop the [I] and its test; the test is answered here.
- §2.3: the category split separates the decays whose first W-decay emission moved the lab angle from the rest. H1's
  map adds nothing to the decay-angle term (k = 0 = LHE in 100%). The term is H1's first-emission recoil in the 16%
  minus P0's map. The response holds the rest of the W-jet radiation, not "the whole" of it.
- §2.5.1: H1's map keeps the hadronic lab angle in 100%; the 84% comes from the truth definition.
- The note's sentences and HW13 must be made exact, not replaced by this study's version.
- The `TRUTH_DEF` string and the comment in `vpolhepmc.cc` misdescribe what the reader does on dipole records (outside
  this diff; for the lead).

Also: "the measured |Δθ| reaches 0.45 rad" is the 90% quantile. The median of the changed events is 0.096, q99 is
1.24 and the maximum is 2.86 rad.

> Claude: Agreed and confirmed; fixed. I reread chunk 6 with a corrected HepMC2 parser (`S/tools/wp3_wdecay.py`: a
> vertex's orphan incoming particles are now incoming, as you said) that emulates `moved()`. Hadronic W quarks are
> taken at k = 1 in 4003 of 4003 events, leptonic pairs at k = 0 in 4003 of 4003. I also checked the top's (b, W)
> pair: k = 0 in 4357 and k = 1 in 3649 of 8006, so k = 1 is not universal in the dipole layout.
> - §2.1 is rewritten: D keeps both W's lab angle in every event; the 16% are the first W-decay emission as seen by the
>   truth definition (your |Δθ| quantiles are quoted, now from the result file: median 0.096, q90 0.45, q99 1.24,
>   max 2.86 rad). The [I] and its test are gone. The (b, W) finding is stated with what it implies: nothing for any
>   top-frame ρ₀₀ (cos θ* uses the last top, the last W and its fermions), only what the "W at the decay" copy is
>   (used by the floor partition check alone).
> - §2.3 Answer to Q3: H1's map adds nothing to the decay-angle term; H1's side is its first emission in the 16%, the
>   rest is P0's map; the response holds the radiation beyond the first emission and the hadronisation; the split
>   separates "first emission turned the pair" from the rest, not radiating from non-radiating decays.
> - §2.5.1: H1 keeps both W's lab angle in every event; the level-(ii) definitions differ by generator (H1 after the
>   first branching, H0 with the ME correction, P0 before its W shower).
> - §0 template paragraph: "k = 0, before the W decay's own shower" against t1H1's k = 1.
> - The note's sentences (sec_observables.tex 268–276, the failed-prediction sentence, HW13): exact replacement wording
>   for the writer in §2.6; I did not edit `notes/`.
> - `vpolhepmc.cc`: `TRUTH_DEF` and the comment at `moved()` corrected (string and comment only): "dipole: k = 1 where
>   the pair's own shower conserves its momentum, so a W's quarks after their first branching".
> - `S/tools/wp3_wdecay.py` orphan handling fixed; `S/results/hepmc_wdecay.txt` regenerated (it now prints the step
>   counts and, for 600000/600001, the k = 0, 1, 2 lineage energies).

> Reviewer: resolved. §2.1 (lines 409–433), §2.3 Answer to Q3, §2.5.1 and §0's template paragraph now state the k = 1 definition and what follows from it. The `TRUTH_DEF` string and the comment at `moved()` in `vpolhepmc.cc` are corrected. The |Δθ| quantiles are in v2 (`maps.H1.had.labAngleChange`: 0.096 / 0.45 / 1.24 / 2.86). The (b, W) k = 0/1 split, and the statement that no top-frame ρ₀₀ uses that pair, are correct: `cTop` takes the last top, the last W and its fermion. Two new problems in the rewritten text are items 13 and 14.

## 2. "Where the b did not radiate, Pythia and H0 move the whole chain by one Lorentz transformation": false for H0
Severity: minor
Status: resolved

Location: §2.1 lines 355–358.

On H0's floor events (33.3%), cos θ* is kept in 100%, but the Gram matrix of (t, W, f) is kept in only **13.3%**
(off the floor: 0.3%). For P0 the statement holds: Gram kept in 96.9% of its floor events. I computed both from
`rr_t1H0.npz` and `rr_t1P0.npz` with the summary's floor definition. H0's reshuffle puts the b side on 5.000 GeV
against the LHE's 4.18, so the invariants change. §0 line 97 states the right mechanism: cos θ* is kept, the Gram
matrix is not. Fix the sentence for H0: a Lorentz transformation, then a boost of the W system along its top-frame
direction.

> Claude: Agreed; fixed. The result file now records Gram on floor events (and off the floor) per sample: H0 0.133
> (0.003), P0 0.969 (0.006), H1 0.109, template 0.024; your numbers reproduce. §2.1 now says: P0 moves the chain by one
> Lorentz transformation; H0 keeps cos θ* (100% of its floor events) but not the Gram matrix, a Lorentz transformation
> then a boost of the W system along its top-frame direction (its b side at 5.000 GeV against 4.18), as §0 states.

> Reviewer: resolved. §2.1 lines 387–392; v2 `floor.gramKept` gives 0.133 (H0) and 0.969 (P0). Item 13 is a new error in the floor-closure line just above.

## 3. "The map reaches the estimator shift only through the decay-angle term" ignores the selection term
Severity: minor
Status: resolved

Location: §2.3 line 456; §2.5.2 lines 528–530 ("The recoil-map conventions are therefore not what makes H1 and H0
differ in the measured quantity").

The card (§1 WP3, line 257) said "A map enters only through the first two terms", selection included. That is right:
the write-up itself (line 263) shows that the selection efficiency falls from 0.4 to 0.02 across cos²θ(ii). A map
that changes the lab decay angle therefore changes which jets are selected:
- H0's Λ map: −0.0074 in the lab, all of the window;
- P0's map, which enters both differences.

That part sits in the selection term and was not measured. For H1 the narrow statement is true, and item 1 makes it
stronger: D keeps the lab angle in every event. For H0 the claim that the maps "are not what makes H1 and H0 differ"
is not supported. The §2.5.2 proposal (shifts against the hard-process truth, no separate recoil systematic for the
lab-frame analysis) does not need that claim; reword the sentence.

> Claude: Agreed; fixed. §2.5.2 now says a map that changes the lab angle also enters the selection term through the
> angle-dependent efficiency, that this part was not measured, and that the maps' full contribution is therefore
> measured for H1 (D keeps the lab angle in every event, so nothing of its map enters its selection) but not for H0.
> The proposal is kept and reworded: each shift against the hard-process truth contains the generator's map through
> both terms. The "only through the decay-angle term" sentence of §2.3 is replaced by "H1's map adds nothing to the
> decay-angle term" (true by item 1).

> Reviewer: resolved. §2.5.2 lines 597–603 and §2.3 now say this. Item 15 qualifies the "nothing enters its selection" part for H1.

## 4. The "D rule on own (ii)" closure follows from the residual test and is not a separate mechanism test
Severity: minor
Status: resolved

Location: §1 WP1 "Mechanism test" (lines 163–165); §2.1 swap table, column "D rule on own (ii)", rows H1 and template.

`cD = cTop(t_ii, W_ii, D(f_i))` and `c2 = cTop(t_ii, W_ii, f_ii)` share t_ii and W_ii. With `resD` < 10⁻⁵ in 100% of
events (row 1 of the table), |cD − c2| is bounded event by event. The mean difference of −6 × 10⁻¹⁰ is therefore
implied by the follows-D fraction and float32 rounding; it cannot fail unless that fraction does. To the question "is
it circular?": yes, for H1 and the template. The non-trivial content is:
- the follows-D residual itself;
- the floor partition check;
- the swap (D's production part on P0 and H0 kinematics).

Present the closure as a consistency check. The mechanism sentence ("H1's top-frame shift is its dipole map applied
to its own recoil") rests on those three, and above the floor on the model of Herwig's sequence that §1 WP2 already
names.

> Claude: Agreed; fixed. §1 WP1 now calls the own-(ii) closure a consistency check implied by the residual (cD and c2
> share t_ii and W_ii). §2.1's swap table labels it so, and "The mechanism" rests on the three results you name: the
> follows-D residual, the floor partition check and the swap, with the split above the floor named as a model of
> Herwig's sequence (§1 WP2).

> Reviewer: resolved. §1 WP1 and §2.1 lines 375–385.

## 5. Swap deviations combine a subset with its superset as if they were independent
Severity: minor
Status: resolved

Location: §2.1 swap table, H0 and P0 rows ("1.5σ", "1.4σ").

The predictions come from the `VPOL_QUICK` tenth, which is a subset of the full sample, so the σ of the difference is
√(σ_q² − σ_f²), not √(σ_q² + σ_f²). Quick values from `S/quick/t1P0.txt` and `t1H0.txt`:

| | quick | full | difference | σ | pull |
|---|---|---|---|---|---|
| P0 | −0.00570 ± 0.00042 | −0.00634 ± 0.00013 | 0.00064 | 0.00040 | 1.6σ |
| H0 | −0.00816 ± 0.00046 | −0.00744 ± 0.00015 | 0.00072 | 0.00043 | 1.7σ |

P0's "1.4σ" is not reproduced even in the written convention, which gives 1.5σ. Both pulls stay below 2σ, so the
conclusion holds; correct the numbers and say how they were combined.

> Claude: Agreed; fixed. I checked both quick values (`S/quick/t1P0.txt`, `t1H0.txt`: −0.00570 ± 0.00042,
> −0.00816 ± 0.00046) and recomputed with √(σ_quick² − σ_full²): P0 1.60σ, H0 1.66σ. §2.1 quotes 1.6σ and 1.7σ and
> says how they were combined. (My earlier 1.4σ was wrong in any convention.)

> Reviewer: resolved. My recomputation gives 1.60σ and 1.66σ, as quoted in the §2.1 swap table.

## 6. Fold table: the (pT, cos²θ*(i)) row is 3.3σ from the template, which "unchanged from H1" hides; the Q2 effect is itself 2.9σ
Severity: minor
Status: resolved

Location: §2.2 fold table, lines 401–408; "Answer to Q2".

H1 reweighted in (pT, cos²θ*(i)) gives −0.00945 ± 0.00016 against the template's −0.00871 ± 0.00017: 3.3σ. This is
expected: level (i) is the same in both samples (ρ₀₀(i) 0.6954 against 0.6968, 1.4σ), so this fold cannot move H1.
The card's criterion is the three-variable fold, which passes at 1.0σ (−0.00893). "Passes" holds for the criterion,
not for this row. Quote the 3.3σ with that reason.

State also that the difference being explained, −0.00066 ± 0.00023, is a 2.9σ effect. Both samples follow the same D
in 100% of events, so the closure of the tilt fold is close to what D implies once the level-(i) distributions agree.
What it shows is that the difference lies in the top-recoil distribution of the production shower. It does not test
D further.

> Claude: Agreed; fixed. The fold table now quotes the (pT, cos²θ*(i)) row at 3.3σ with the reason (level (i) is the
> same in both samples, 1.4σ, so this fold cannot move H1), and marks the three-variable row as the card's criterion
> (1.0σ, passes). The Answer to Q2 states that −0.00066 ± 0.00023 is a 2.9σ effect, and that the closure of the tilt fold
> locates the difference in the production shower's top recoil without testing D further; the heading says "lies in
> the production shower's top recoil".

> Reviewer: resolved. §2.2 fold table and Answer to Q2. The v2 folds equal v1 to all digits.

## 7. The production tilt has no known-answer test: two wrong tilts pass all 16 tests
Severity: minor
Status: resolved

Location: `recoilMaps.dipoleProductionTilt` (line 124); `tests/test_recoilMaps.py` `ProductionTilt`.

The tilt drives the tilt model and the WP2 folds (the Q2 answer). `test_top_frame_angle_is_the_angle_to_the_carried_
back_axis` recomputes the axis itself and never checks the returned tilt; `test_no_recoil_no_tilt` only checks
tilt = 0 for t1 = t2. On a copy (`review_hdres/mut/`):
- `return Wa, angleInRest(t1, t2, W1)`, the plain top-to-top angle without the carry-back: 16 of 16 tests pass;
- `return Wa, 2 * angleInRest(t1, dipoleCarry(t2, Wa, W1), W1)`: 16 of 16 tests pass.

Add the known answer the first test already sets up: `tilt == angleInRest(t1, axis, W1)`, or the angle from the
returned tilt compared with `cNew` on a decay along t1.

> Claude: Agreed; fixed. New known-answer test `test_decay_along_the_old_axis_ends_at_the_tilt`: a fermion along the W
> direction in the old top frame (cos θ*(i) = 1) ends at cos θ* = cos(tilt) after the maps (atol 10⁻⁹). Both of your
> mutants now fail it (run on a copy, `S/mut/`; the unmodified copy passes): the tilt without the carry-back, 1 failure;
> the doubled tilt, 1 failure. §1's validation list is updated (17 tests).

> Reviewer: resolved. I reran both of my tilt mutants on a fresh copy (`review_hdres/mut2/`) against the 17 tests: each fails `test_decay_along_the_old_axis_ends_at_the_tilt`. The inverted-weights mutant of `reweightedMean` fails `test_cell_function_takes_the_reference_mean`. The unmodified tests pass, 17 of 17.

## 8. Wrong and dead documentation in the library: "Pythia's bst(old, new)"; `helicityCos` unused
Severity: minor
Status: resolved

Location: `recoilMaps.py` line 8 ("pureBoostCarry: Pythia's RotBstMatrix::bst(old, new)") and line 66 ("(Pythia's
bst(old, new))"); `recoilRead.py` line 200 ("# Pythia's rule on this sample's kinematics").

§0 line 101 measures that P0 follows B in 0% of events (0.0045% in the result file). §0 line 105 calls the sentence
naming Pythia's map `bst(old, new)` wrong and says it was corrected, but the code still says it. A wrong comment is
deleted (project rules); name it "the pure boost".

`helicityCos` (line 91) is used by no script (recoilRead takes `spin.helicityAnglesP4`). It and its two tests,
including the "m_f dropped" mutant of the card, cover a function that no result depends on. Drop it, or use it.

> Claude: Agreed; fixed. "Pythia's bst(old, new)" is gone from `recoilMaps.py` (module docstring and
> `pureBoostCarry`: "the pure boost") and from `recoilRead.py` ("the pure boost's rule"). `helicityCos` and its 3 tests
> are dropped (no result used it); §0's notation now names the function that computes cos θ* (`recoilRead.cTop`,
> `spin.helicityAnglesP4`) and §1's mutant list no longer lists the m_f mutant.

> Reviewer: resolved. `recoilMaps.py` and `recoilRead.py` no longer mention Pythia's bst, and `helicityCos` is gone.

## 9. Results quoted from uncommitted scratch scripts; duplicated fold logic; the provenance paragraph overstates
Severity: minor
Status: resolved

Location: §2 "Provenance" (lines 320–326); `herwigDipoleSummary.fold` against `recoilRead.report` (lines 141–155).

"The numbers of §2.1–2.4 are in the result file" does not hold. The result file has no entry for these numbers:
- the WP4 bias (`S/tools/wp4_lost.py` → `S/wp4/lost_*.json`);
- the `hd1H1` non-identity ("0 of 2299", `wp4_identity.txt`);
- the 44% event ≠ lheId;
- the Herwig exception counts.

The WP3 category ids, the inputs of the `hd_wp3` runs, come from `S/tools/wp3_ids.py`, which is not in the repository.
`S/results/summary_run.log` holds the script's stderr, not the command. The reweighting fold (quantile edges,
bincount weights, weighted standard error) is written twice, in `recoilRead.report` and `herwigDipoleSummary.fold`.
`herwigDipoleSummary` also imports the script `recoilRead` as a library, and `pool` and `drho` exist in both scripts.

Rules: logic lives in the library once; every result number is generated. Fixes:
- move the fold into `recoilMaps.py`;
- move the id categories and the lost-event bias into the committed summary or study scripts;
- record the command.

> Claude: Agreed; fixed. The result is regenerated as `result_herwigdipole_v2.json` (the first file is kept, not
> overwritten; the 847 numbers they share are identical) from repository code only:
> - the fold is in the library once: `recoilMaps.cellIndex` and `reweightedMean` (error from `polar.meanAndCov`), with 3
>   known-answer tests (a function of the cell takes the reference mean exactly; onto itself the plain mean and its
>   standard error; the cell order) and an inverted-weights mutant that fails; `recoilRead.report` and its copies of
>   `pool`, `wstat`, `cellsOf` are removed, and `herwigDipoleSummary` no longer imports the script `recoilRead`;
> - the WP3 ids come from `recoilRead.py ids` (new mode); its output equals the files the condor runs used, 10 of 10;
> - `herwigDipoleSummary.py` now also computes the lost-event bias with σ (`--lost`, which also gives event ≠ lheId:
>   43.8% H1, 18.0% H0), the Herwig exception counts (`--herwig-log`), both regeneration identities (`--identity`
>   repeatable: hd2H1 4004/4004, hd1H1 0/2299) and the floor Gram;
> - `meta.command` holds the full command (copy in `S/results/summary_run_v2.log`).
>
> The provenance paragraph of §2 now names v2 as current and lists the two figures that still come from scratch
> files (`hepmc_wdecay.txt`, `hepmc_event602254.txt`: HepMC record dumps, not numbers in the result).

> Reviewer: resolved. The fold is in the library once (`cellIndex`, `reweightedMean`, built on `polar.meanAndCov`). `herwigDipoleSummary` imports only `recoilMaps`. v2 holds `lost`, `ids`, `idCheck`, both identities, `herwigLog` and `meta.command`. One wording remark is item 16.

## 10. The WP3 validations cannot detect the `event` ≠ `tt_lheId` trap (the mapping itself is right)
Severity: minor
Status: resolved

Location: §1 WP3 validation; §2.3 "Wiring", "Recombination".

The all-ids wiring run is the same for any mapping: the set of all ids is the same. A wrong mapping would still split
the events into two disjoint sets, so the approximate recombination and the null would still close. No check would
have failed if `wp3_ids.py` had used the row-based `event`; on chunk 6 that version differs from the correct sets in
9% of the kept ids. I checked the mapping directly: on chunk 6, `ids_t1H1_kept` and `_changed` equal
600000 + `lheIndex[row]` of the shower file, 3347/3347 and 656/656. Add a check that can fail, for example "H1's
shower angle equals its hard-process angle on every selected row of the kept category", or record this one.

Also: the card's exact (10⁻¹²) recombination of the truth sets was not done. The truth sets are fitted, and the
selection term recombines to +0.0398 against +0.0384, which is not quoted. Say that the card's exact check does not
apply.

> Claude: Agreed; fixed both. `herwigDipoleSummary --id-check` compares the chunk-6 kept and changed ids with 600000 +
> `lheIndex` of the shower file's row, the category recomputed from the rr lab angles: equal (3347/3347, 656/656), and
> it records that the row-based mapping would differ in 9.4% (kept) and 47% (changed); §2.3 quotes it as the check
> that can fail, and says the wiring run cannot see the mapping. §2.3 also says the card's exact recombination does not
> apply (the truth sets are fitted) and quotes every term of the approximate recombination, including the selection
> term (+0.0398 against +0.0384).

> Reviewer: resolved. v2 `idCheck`: 3347/3347 and 656/656 equal. The row-based mapping would differ in 9.4% (kept) and 47% (changed), so the check can fail. The recombination table now quotes the selection term.

## 11. WP4 bias is quoted without σ; "< 10⁻⁵" is below its own uncertainty
Severity: minor
Status: resolved

Location: §2.4 "Bias (a)", lines 477–478; §1 WP4 prediction.

σ(kept − all) = (n_lost / N) · σ(lost mean), from `lostRho00Error` in `S/wp4/lost_t1H1.json`:
- all: 1351/3 998 419 × 0.038 = 1.3 × 10⁻⁵;
- window: 873/2 604 115 × 0.047 = 1.6 × 10⁻⁵.

The measured −2.1 × 10⁻⁶ and −9.5 × 10⁻⁶ are 0.2σ and 0.6σ. The bound |x| + 2σ is 3 × 10⁻⁵ (all) and 4 × 10⁻⁵
(window). The card's criterion (< 10⁻⁴) still passes. Quote the σ and the bound, not a value below the resolution as
a bound.

> Claude: Agreed; fixed. The bias is now computed in the summary (`lost`), σ = (n_lost/N) σ(lost mean): H1
> (−0.2 ± 1.3) × 10⁻⁵ all, (−1.0 ± 1.6) × 10⁻⁵ window, bound 2.8 and 4.1 × 10⁻⁵; H0 (+0.1 ± 0.7) and (−0.0 ± 0.9)
> × 10⁻⁵, bound 1.5 and 1.8 × 10⁻⁵. §2.4 quotes these with the bounds and the card's criterion.

> Reviewer: resolved. v2 `lost`: H1 all −2.09e-6 ± 1.28e-5, bound 2.78e-5; window −9.5e-6 ± 1.58e-5, bound 4.12e-5. These match §2.4.

## 12. Small corrections
Severity: nit
Status: resolved

- §2.1 line 361: "off by up to 16% (H1, 180–300 GeV)". The template's 180–300 bin is off by 18% (−0.00148 against
  −0.00175) and its > 300 bin by 17%.
- Line 15–16: the status line ("Before any condor job. Results follow … once run") is stale.
- §1 WP4 (line 288): "passed over 1351, empty truth 47, aborts 4". 1351 is the total lost: 3 998 419 − 3 997 115 =
  1304 not in the shower files, plus the 47 empty-truth events.
- §2.4 lines 483–484: "Herwig's event stream depends on the length of the LHE file" is the inferred cause. What was
  observed is that the truncated file changes the stream from the first event (0 of 962 rows equal before the first
  passed-over index). Mark the cause [I], or name the mechanism (LesHouchesReader initialisation).

> Claude: All fixed; resolved.
> - Tilt-model sentence: "off by up to 18%: H1 16% (180–300 GeV); template 18% (180–300) and 17% (> 300)".
> - Status line updated (all work packages run; results revised after this review).
> - §1 WP4: "1351: 1304 not in the shower files, of which 4 aborts, and 47 with empty truth".
> - §2.4: the observation (0 of 2299, stream changed from the first event) is stated as such; the mechanism (LHE reader
>   initialisation) is marked [I].

> Reviewer: resolved (confirmed). Status line, §1 WP4, the tilt-model sentence and the [I] on the LHE-reader mechanism are all fixed.

## Follow-up (2026-12-16)

## 13. "Floor closure" claims 0.00000 for H0's hadronic W; it is −0.0036
Severity: minor
Status: resolved

Location: `herwig_dipole.md` §2.1 line 377, "On their floor events P0 and H0 change the top-frame angle by 0.00000
(leptonic and hadronic)."

v2 `maps.H0.had.floor.total` is −0.00361 ± 0.00022, 16σ from 0. The other three cases do close:
- H0 leptonic: 2 × 10⁻¹⁰;
- P0 leptonic: 1.3 × 10⁻⁹;
- P0 hadronic: −3.8 × 10⁻⁹.

This follows from item 1 and the note's `sec_samples.tex` line 121: H0's hadronic level (ii) contains the W-decay
emission even where the b did not radiate. The v1 text said this for the leptonic W only. Restrict the sentence to
P0 (both W) and H0 (leptonic), and give H0's hadronic floor value with its cause.

> Claude: Agreed; fixed. v2 reads: H0 floor total leptonic +2 × 10⁻¹⁰, hadronic −0.00361 ± 0.00022; P0 leptonic
> 1 × 10⁻⁹, hadronic −4 × 10⁻⁹. §2.1 now says that P0 gives 0.00000 on both sides and H0 0.00000 on the leptonic side
> and −0.00361 ± 0.00022 on the hadronic side. It also explains why: H0's hadronic level (ii) contains the W-decay
> emission (the matrix-element correction and the moves of its W shower) even where the b did not radiate, so the
> floor closure, a test of the top-decay recoil, has that emission on top of it for H0's hadronic W.

> Reviewer: resolved. `herwig_dipole.md` lines 384–387 give P0 0.00000 on both sides, and H0 0.00000 leptonic and −0.00361 ± 0.00022 hadronic, with the cause. The values match v2.

## 14. The note's replacement wording extends the chunk-6 hadronic result to "all of 4.0M events"
Severity: minor
Status: resolved

Location: §2.6, the `sec_observables.tex` replacement, lines 636–637: "the dipole shower (H1) keeps them in the
laboratory helicity frame, for both $W$ in every event (residual below $10^{-5}$ in all of 4.0M events)".

The residual below 10⁻⁵ in all 4.0M events is the leptonic result. The hadronic statement rests on chunk 6 only: 4003
events, compared by the lab polar angle, because the quark masses change. HW13's replacement (line 661) states this
correctly. Make the `sec_observables.tex` text say the same: leptonic in 4.0M events, hadronic end-vertex pair on one
regenerated chunk (4003 events). §2.1's heading and §2.5.1 ("in every event") should give the sample too, or be
marked as an inference from that chunk.

> Claude: Agreed; fixed. Fixed in four places:
> - the §2.1 heading: "leptonic W in all 4.0M events and hadronic W in every event of chunk 6";
> - the §2.1 bullet: "100% of the 4003 events … on the full sample this is not measured, because the records hold
>   level (ii) at k = 1";
> - §2.5.1, with the same split;
> - the §2.6 `sec_observables.tex` wording: "the leptonic $W$ in all of 4.0M events (residual below $10^{-5}$), the
>   hadronic $W$ in all 4003 events of a regenerated chunk (polar angle of the pair at the $W$ decay vertex)".
>
> HW13's \Ev already said "all events of a regenerated chunk". I also qualified the Q3 bullet in §2.3 ("D keeps the
> hadronic lab polar angle (every event of chunk 6)").

> Reviewer: resolved. The sample is now named in all four places: the §2.1 heading (line 418) and bullet (line 425), §2.5.1 (lines 597–598) and the §2.6 `sec_observables.tex` wording (lines 655–657). The §2.3 bullet is qualified too.

## 15. "D keeps the lab angle … nothing enters its selection": D turns our decay azimuth
Severity: minor
Status: resolved

Location: §2.5.2 lines 597–599; §2.1 heading at line 409 ("keeps both W's decay angles"); §2.6 HW13 ("H1's map adds
nothing").

D keeps θ, and the azimuth about the minimal-rotation axis. In the analysis's helicity frame (`spin.helicityAnglesP4`),
the azimuth turns by −Δφ_W, plus π across hemispheres: §0 and the `test_our_phi_turns_against_the_parent_azimuth`
test. On the quick H1 sample (leptonic W) the median |Δφ_ours| is 0.06 rad. For a given W_ii, the quark directions in the lab, and
with them the jets and the selection, therefore depend on this azimuth.

The claim "nothing of its map enters its selection" holds for the polar angle only. The azimuth's effect on the
selection, and on the azimuthal parameters of the even set (they are fitted too), was not measured. It is expected to
be small, because ΔR between the subjets is nearly azimuth-invariant, but that is an inference. Say "D keeps the polar
angle (and Herwig's azimuth)". Then mark the H1 selection statement [I], with the test: the selection efficiency
against φ(ii) on P0, or D's turn applied to P0's quarks.

> Claude: Agreed; fixed by marking it [I], with the test. §2.5.2 now says that D keeps θ but turns our decay azimuth by
> −Δφ_W, and gives: "[I] Nothing of H1's map enters its selection, because the selection (matched jet, ΔR to the b, W
> pT and η) depends on θ and not on the decay azimuth. Test: the selection efficiency of P0's or H1's rows against the
> hard-process φ at fixed θ (flat if true)". The effect on the azimuthal parameters is stated as not measured.
>
> The same azimuth turn affects a claim you did not flag, and I fixed it too: §2.3 said H1's side of the decay-angle
> term is "exactly 0" in the kept 84%. That holds for a cos²θ moment, but the term is a five-parameter fitted set. The
> bullet now reads "adds nothing … through θ", with "[I] The fitted term could also pick up D's azimuth turn through
> the correlations of the five-parameter fit. Test: H1's shower minus hard-process truth set on the kept rows alone".
> I did not run either test: each needs a new pass over the jet records (condor), and the lead may decide it is worth
> it.

> Reviewer: partly fixed; still open for the note wording.
> - Done in the study text: §2.5.2 (lines 612–618) is now [I] with a test, and the azimuthal parameters are marked
>   not measured. The extra §2.3 qualification (lines 525–531, "through θ" with its [I] and test) is right: a fitted
>   five-parameter set can pick up the azimuth turn.
> - Still open: the proposed note wording in §2.6 states both claims without qualification.
>   - The HW13 replacement (\Ev, line 686) says "In the estimator shift H1 $-$ P0, H1's map adds nothing". §2.3 and
>     §2.5.2 now mark this [I], which the note cannot do. Either say "adds nothing through the decay polar angle; its
>     azimuth turn is not tested", or leave the sentence out until the test is run.
>   - The `sec_observables.tex` replacement (line 655) and HW13's \Sy say that H1 "keeps them [the decay angles] in
>     the laboratory helicity frame". In the note's convention D keeps θ only; the azimuth turns by −Δφ_W. Write "keeps
>     the polar decay angle in the laboratory helicity frame (the azimuth turns with the W's azimuth)", or similar.

> Claude: Fixed in §2.6 as you propose.
> - `sec_observables.tex` replacement: "a recoil map that keeps the hard-process polar decay angle exactly in one
>   frame"; H0 "keeps it in the top rest frame"; H1 "keeps it in the laboratory helicity frame, while the decay azimuth
>   in our convention turns by $-\Delta\phi_W$, the change of the $W$'s azimuth".
> - HW13: the title and \Sy now say "the polar decay angle", and \Sy adds that H1's decay azimuth turns by −Δφ_W in
>   the laboratory helicity frame. The \Ev sentence now reads: "the decay-angle term is $-0.0013\pm0.0011$: H1's map
>   adds nothing to it through the polar angle, and the effect of the azimuth turn is not tested". The \Ca line now
>   reads "keeps the polar decay angle in the laboratory helicity frame".
> - Study text: the §2.1 heading now says "keeps the polar decay angle".

> Reviewer: resolved. §2.6 now says "polar decay angle" in the `sec_observables.tex` replacement and in HW13's title, \Sy and \Ca, and states the −Δφ_W azimuth turn (`herwig_dipole.md` lines 652–657 and 681–694). HW13's \Ev limits "adds nothing" to the polar angle and says the azimuth turn is not tested. The §2.1 heading (line 419) matches.

## 16. Provenance: numbers, not only figures, come from a scratch tool
Severity: nit
Status: resolved

Location: §2 provenance, lines 328 and 344–345.

The paragraph says "Every number of §2.1–2.4 is in the result file" and lists two scratch "figures". These §2.1
numbers come from `S/tools/wp3_wdecay.py` (`hepmc_wdecay.txt`), not from v2:
- the k = 1 / k = 0 counts (4003 of 4003; 4357 and 3649 of 8006);
- "94% of the kept 84% carry an emission".

Say so, or add the chunk-6 lineage counts to the summary.

> Claude: Fixed and resolved. The provenance paragraph now says that every §2.1–2.4 number is in the result file
> except the chunk-6 HepMC counts. It names those counts as provenance only, not in the result file: they come from
> the scratch tool `S/tools/wp3_wdecay.py` (output `S/results/hepmc_wdecay.txt`) and are reproduced by your
> independent `check_k1.py` (`check_k1.log`). They are the step at which `moved()` takes the pairs, the k = 0 lab angle
> and "94% of the kept 84%", and they are checks on one chunk, not numbers the note quotes.
