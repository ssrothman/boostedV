# Design check: method card of the step-1 read (`planning/shower_production/step1_read.md` §1)

**Verdict: changes requested before any condor job. The definitions, frame, response convention and paired bootstrap
are sound and match the predictions they are compared with. The one validation that tests the estimators, the
injected truth (1.3 item 1), cannot work as written: its two planted defects would not make it fail, and its σ is
not the σ of the quantity tested (2 major, 6 minor).**

**Round 2 (2026-12-15): all 8 items resolved; the revised card may go to condor. Before any number from the read is
used, the quick-mode or 4M plant run must show `hp` passing `plantControl` and `permuted` and the two `phi90`
defects failing it, at their stated expected values.**

What I checked and found sound (no item):
- **Response convention.** "v fitted with P0's response, minus P0" is how the predictions were made. WP3a
  (journal 2026-12-11, "both with the nominal response") and the AN's +0.016 ± 0.004 (`make_recoil.py`: E3d with
  `rec.EVEN_EST`, `records.selection`, `rec.halves`, "Fitted with the nominal response") both use it. The AN number
  is "RF recoil option 1" minus the option-0 nominal, which has the sign of P2 − P0. This shift is the right
  systematic: the bias of the analysis when the templates are P0 and the data follow v. With the ratio-form
  response, fit(P0) = rGen exactly, so E = fit(v) − rGen.
- **Frame and parameters.** The lab helicity frame and the hard-process angles are those of `loadHP` and of the
  benchmark. Swapping the fermion (θ → π − θ, φ → φ + π) leaves ρ₀₀, ρ₊₋ and D unchanged and flips Δ and S, so the
  choice of fermion indeed does not matter for `polar.EVEN`.
- **Bootstrap.** The resampling unit is the LHE event; selected rows that differ between v and P0 are handled by the
  per-id counts. A fresh `default_rng(23)` with `nIds` = 3 998 419 gives every set, truth row and variation the same
  counts, so differences between them have errors. 200 replicas give σ to 5% (1/√398), so a pull of 3.0 is
  3.0 ± 0.15: enough. The null bands are right: 1 ± 0.07 for 100 groups (1/√200) and 1 ± 0.22 for 10 groups (1/√20).
  `pullControl` already simulates the rms and the largest |pull| under the replica correlation.
- **Cost.** WP3a needed 190–210 s per 400k pair, so 10× gives 0.6 h per 4M pair before the truth rows: the
  0.7–1.2 CPU-h per job are plausible. The total of 25–32 CPU-h is plausible too.

## 1. The planted defects of the injected-truth test would not make it fail
Severity: major
Status: resolved

Location: 1.3 item 1.
- **The level-(ii) defect.** It reweights by W_{r'}/W_r of the level-(ii) angles instead of the hard-process angles.
  For a Pythia hadronic W the two levels differ by a median |Δcos θ*| of 0.0050, with a 99% quantile of 0.14
  (`numbers_truthdef.tex`: `tdDcosMedianChain`, `tdDcosQChain`; same Pythia, template LHE). Weighting with the
  level-(ii) angles therefore plants nearly the same shift of the hard-process ρ₀₀: 0.020 × (1 − ε), with ε of
  order ⟨Δcos²⟩, i.e. 10⁻³–10⁻². The miss is then at most about 2 × 10⁻⁴, and probably much less.
  - The σ of the planted-minus-unplanted difference is not stated. My estimate is σ_single(ρ₀₀) × δ ×
    rms(f/W) ≈ 0.0025 × 0.02 × 1.5 ≈ 10⁻⁴ (an inference).
  - So the defect moves the result by about the test's σ or less. The card's expectation that "the fits must then
    miss 0.020 on the sets whose response differs" has no basis: every set's response is built on the
    hard-process angles, and the reweighting barely changes them.
- **The φ* + π/2 defect.** r' − r changes only ρ₀₀ and ρ±± (−δ/2 each, `plantWeights`), so W_{r'} − W_r = δ f(θ)
  does not depend on φ. The defect therefore changes the weight only through the φ-dependence of the denominator
  W_r, i.e. through r's own Re ρ₊₋ and D. The Re ρ₊₋ it plants is second order: about 2δ × |Re ρ₊₋(r)| × (a
  geometric factor), around 10⁻³ if |Re ρ₊₋(r)| ≈ 0.03. It may be visible, but the card neither predicts it nor
  compares it with σ.
- **What the plant covers.** Only the ρ₀₀ column of the response is planted. A wrong column for Re ρ₊₋, Re D or
  Im D, or a φ sign convention flipped in the angles of v, is invisible.
- **A defect that matters is missing.** The failure this test should catch is estimator rows misaligned with
  their hard-process angles in v: the join that commit bcfbf80 just fixed. It is not among the planted defects.

Fix:
- Plant each even parameter in turn, at least ρ₀₀, Re ρ₊₋ and Re D. The φ defect then fails at first order: a Re ρ₊₋
  plant comes back as −0.020, and a Re D plant moves to Im D.
- Replace the level-(ii) defect with v's angles permuted among its rows. The planted truth is then 0, and every
  set must return 0, not 0.020.
- Before running, state each defect's expected value and check that it is more than 3σ from the correct value.
  The level-(ii) case costs nothing to check: compute A level (i) of all events with the defect's weights. Its
  departure from 0.020 is the most the fits can miss.

> Claude: Agreed on all four points; checked against `plantWeights`: r' − r touches only ρ₀₀ and ρ±±, so the
> φ + π/2 defect is second order for a ρ₀₀ plant, and the level-(ii) defect plants nearly the same truth. Changes
> (`pairBenchmark.py`):
> - `--plant DELTA --plant-params rho_00 Re_rho_pm Re_D`: each even parameter in turn (`plantWeights(dv, r, param,
>   delta, mode)`, r' = r + δ on that THETA parameter).
> - `--plant-modes hp permuted phi90`: `hp` the injected truth; `permuted`, the variation's hard-process angles
>   permuted among its rows (injected truth 0: weights uncorrelated with the decays, which is also the failure of a
>   misaligned join, as before bcfbf80); `phi90`, φ* + π/2. The level-(ii) defect is dropped.
> - Expected values, stated in the card before the run, with the separation required: `hp`, the planted parameter
>   δ = 0.020 and every other fitted parameter 0, in every set that fits it; `permuted`, every parameter 0 (0.020
>   from the correct value); `phi90` on Re ρ₊₋, −0.020 (0.040 away); `phi90` on Re D, |Im D| = 0.020 and Re D 0;
>   `phi90` on ρ₀₀, unchanged at first order (not a defect test, run only as a control). The σ of (planted −
>   unplanted) is measured in the quick run and at 4M; a defect counts only if its expected value is more than 3σ
>   from the correct one, which the card checks with the measured σ before the 4M run is read.
> The quick-mode run (a tenth of the events, P0 against P1 with the 9 plants, 50 replicas) is running locally; its
> numbers go into the card before any condor job.

> Reviewer: resolved as a design item. Checked against the code:
> - `plantWeights(dv, r, param, delta, mode)` adds δ to the named THETA parameter. `permuted` uses a fixed
>   permutation of the rows' angles, so the weights do not depend on a row's own decay and the expected shift is 0.
>   `phi90` adds π/2 to φ.
> - Expected values. For a Re ρ₊₋ plant, W_{r'} − W_r ∝ sin²θ cos 2φ, which becomes −cos 2φ at φ + π/2: −δ at
>   first order. A Re D plant (cos φ → −sin φ) moves to Im D. Both match card 1.3 item 1.
> - `plantControl` scores every mode against the correct expectation (δ on the planted parameter, 0 elsewhere), so
>   a defect fails it by about δ/σ.
> - Selected rows have pMinus = 1 (`matched`, `asymmetryParameter` = 1 for a W), so the plant's density and the
>   response's density (pMinus = 1) agree.
>
> The validation counts once the quick-mode or 4M run shows `hp` passing and the three defects failing with their
> expected values; that belongs to the substance review of the results. A cost remark, not an item: 9 plants plus
> the unplanted P1 at 100 replicas is about 5 times an E job at 200 replicas, so the 3–5 CPU-h of that row may be
> closer to 4–7. That is still well within the budget.

## 2. The σ of the injected-truth test is not the σ of its deviation from 0.020
Severity: major
Status: resolved

Location: 1.3 item 1: "within its σ of that difference".
- **Why.** `shiftWithError` keeps the response fixed: the docstring says it is "common to both fits and not
  resampled". The replicas of (P1 planted − P1) therefore resample only P1's Δḡ. The recovered value is about
  δ × R̂₀⁻¹ R̂₁, where R̂₀ comes from P0's showers and R̂₁ is what the reweighting of P1 effectively measures.
  - The hard-process part of their noise is shared (same LHE events) and cancels.
  - The shower part is independent between P0 and P1 and does not cancel.
  - The bootstrap σ counts the first and omits the second.
- **Size.** The estimators' per-event noise is mostly shower noise: σ(ρ₀₀) per 100 fb⁻¹ is 0.006 for the one-point
  set (journal WP3a), about twice what the hard-process angles alone would give. So the deviation from 0.020
  over the bootstrap σ has an rms of about 1.2–1.4 for a correct implementation (an inference).
- **Consequence.** "Within its σ" (1σ) over 22 sets × up to 5 parameters would then fail for roughly 40% of the
  entries. Either the test is loosened after the fact, or it fails and is explained away. Neither is a validation.

Fix: take σ from replicas that also resample P0's response with the same counts (`responseMatrix` with
`d['w'][k] * c[en]`). A cheaper check that settles the size: fit the plant with P1's own response as well; the
difference is the omitted term. Then fix the criterion, e.g. |pull| < 3 for each entry and pull rms in the
`pullControl` band, before the run. Two smaller points:
- "T_hp of all events … exactly +0.020" holds only in the population. The finite sample needs a tolerance, and r
  must be the yield-weighted mean of those events (`halves` weights the two charges equally).
- For the selected rows, the plant moves T_hp by (∂ρ_apparent/∂ρ_production) × 0.020, not 0.020. Say so, so
  that nobody checks T_hp against 0.020 there.

> Claude: Agreed on the omission; the sign in the toy is the other way, which does not change the fix. Done:
> `records.shiftWithError(..., resampleResponse=True)` rebuilds the nominal's response in every replica from the
> nominal rows with that replica's counts (the density basis is computed once, `polar._densityBasis`, then
> `_responseOfBasis` per replica). `pairBenchmark` now uses it for every estimator set (not only the plants), since
> the response noise is part of any shift's MC error. Toy check before the test (`S/tools/size_resample.py`, the toy
> of `test_shiftError`, 60 pseudo-experiments, planted ρ₀₀ + 0.3 on a variation with independent estimator noise,
> σ of (planted − unplanted) from the replica differences): spread of ρ₀₀ 0.0079; bootstrap σ with the fixed
> response 0.0101 (1.28 × the spread), with the resampled response 0.0073 (0.92 ×). In this toy the fixed response
> overestimates ([I] the response noise partly cancels against the same rows' estimator noise when both are
> resampled; untested), so the direction of the error is not general; either way the fixed σ is wrong and the resampled one matches. New test
> `TruthShift.test_injected_estimator_shift_with_response_noise` (120 pseudo-experiments: σ = spread within 20%,
> mean = 0.3 within 3.5σ); the mutant "response not resampled" fails it (`S/tools/mutate_truthshift.py`).
> Criterion fixed before the run (card 1.3 item 1, new `pairBenchmark.plantControl`): per plant, over the sets that
> fit the planted parameter (truth rows excluded), the pulls (Δ − expected)/σ, σ from the replica differences,
> have an rms within the 95% band of their null simulation (`pullControl`'s, with the replicas' correlation) and a
> largest |pull| with null probability above 0.01. A defect run is scored against the correct expectation and must
> fail it.
> On the two smaller points: the check "T_hp of all events exactly +0.020" is withdrawn (the plant is checked on the
> sets only). The reweighting uses r = `halves` (charges averaged); the recovery does not need r to be the true
> production ρ of either charge, because the response reweights from the same rGen = r: the fit's model mean at
> r' is by construction Σ g W_{r'}/W_r, which is exactly what the plant produces. The card now says that the plant
> moves T_hp of the selected rows by (∂ρ_app/∂ρ_prod) × δ, not δ, and T_hp is not checked against δ.

> Reviewer: resolved.
> - **Code.** `resampleResponse` rebuilds the response from the nominal rows with each replica's counts
>   (`_responseOfBasis(g, basis, wn * c[en])`). It is used for both fits of the replica, so the P0 term cancels and
>   the response noise enters the planted − unplanted difference.
> - **Tests.** On a scratch copy (`scratch_claude/review_step1design/analysis`), `tests.test_shiftError.TruthShift`
>   passes: 4 tests, 42 s.
> - **Mutant.** I replaced the per-replica response by the fixed one (`rc = resp`). The test
>   `test_injected_estimator_shift_with_response_noise` then fails on ρ₀₀: σ 0.0103 against a spread of 0.0068
>   (ratio 1.52, bound 1.2). The test discriminates.
> - **Direction.** My direction (σ too small) was a guess. The toy shows the fixed σ too large. As you say, either
>   way it was wrong.
> - **The other points.** Your argument that r need not be the true production ρ for the recovery is right: the
>   model mean at r' and the planted mean are the same reweighting of statistically equivalent rows. Withdrawing
>   the all-event "exactly 0.020" check settles my other point.

## 3. E − T_hp subtracts two quantities with different units
Severity: minor
Status: resolved

Location: 1.1, "T_hp" and "E − T_hp".
- **The mismatch.** E is a fit with the ratio-form response (`polar.Response`, rGen = production ρ "before any
  selection that depends on the decay"). It is therefore an acceptance-corrected, production-level ρ. T_hp is
  `spin.extract` on the selected rows: the apparent ρ of the selected sample.
- **Consequence.** A pure selection change (the estimator's conditional response unchanged, the acceptance changed)
  gives E ≈ (∂ρ_prod/∂ρ_app) × T_hp, not T_hp. E − T_hp therefore keeps a part (k − 1) × T_hp, with k ≠ 1 wherever
  the mass window and the containment cut sculpt cos θ*. The card's reading, "the part of the estimator shift that is
  not a change of the selected sample's true ρ", is then wrong by that amount.
- **Size.** Small if T_hp is small, as predicted [I]. It is not small for a variation that moves the jet mass
  (Herwig, recoil).
- **Fix.** Add a "truth set": the angular moments of the hard-process angles used as estimators and fitted with P0's
  response like any set. Its shift is the selection effect in E's units. Keep T_hp as the raw diagnostic, or state
  k.

> Claude: Agreed (the ratio-form response does correct the acceptance, `polar.Response`). Done:
> `pairBenchmark.truthSets` adds two sets, the five even l = 2 harmonics of the hard-process angles and of the
> level-(ii) angles of the same rows, fitted with P0's response like any set; they are left out of the stability
> summary (`worstShifts` skips labels starting with "truth"). The card's E − T_hp becomes E − (truth set:
> hard-process harmonics), σ from the replica differences (the same counts), and T_hp/T_sh (`spin.extract`) stay as
> raw diagnostics of the apparent ρ of the selected rows.

> Reviewer: resolved.
> - `truthSets` fits the five even l = 2 harmonics with the nominal's response.
> - `worstShifts` skips both kinds of truth label.
> - `pullControl` and `plantControl` include the truth sets, which is correct: they are sets, and the card says so.
> - Card 1.1 now defines E − truth set (hard process) and calls T_hp and T_sh raw diagnostics.

## 4. "A 2–3σ deviation is a surprise" over hundreds of numbers, and the σ of the comparison with a prediction
Severity: minor
Status: resolved

Location: 1.2, last sentence; prediction rows P1, H0r, P2, nch.
- **Many numbers.** P1 alone has 22 sets × 1–5 parameters plus the truth rows per set, about 250 numbers.
  Element-wise, about 12 lie beyond 2σ by chance. The card names `pullControl` (rms and largest |pull| under the
  replica correlation) for P1, which is the right decision rule. It should say that this, not the element-wise
  2–3σ, decides the nulls.
  - With about 150 values and 200 replicas, the sample correlation adds about N²/n_rep to tr(C²). That widens the
    simulated rms band by roughly 5% here; it is worth knowing, not a problem.
- **H0r.** Plan 4.5 sets "zero shift of every parameter of the nominal set": Re D at 2σ, with no trial factor
  because it was named in advance, and the others at 3σ. The card's row reads "0 for every parameter" without
  restricting it to the nominal set. Applied to Re D of all 22 sets at 2σ, the rule gives about one false alarm.
  State that the named thresholds apply to the nominal set, and that `pullControl` covers the others.
- **Comparison σ.**
  - P2: the prediction +0.016 ± 0.004 comes from the template 4M set (other LHE, other b mass and PDF). It is
    independent of the production shift (σ ≈ 0.0035), so the comparison σ is about 0.0053, plus any change from
    the LHE.
  - nch: the FSR-weight predictions (+0.80 ± 0.05, −0.45 ± 0.02) are statistical errors on template events. The card
    marks the nominal nch "only roughly" for that reason, but not these.
  - State the σ used for each comparison, so that a 2–3σ "surprise" means the same thing everywhere.

> Claude: Agreed. Card 1.2 now says: (a) the nulls (P1 − P0 and H0r − H0) are decided by `pullControl` (rms within
> its simulated 95% band, largest |pull| with p > 0.01 under the replica correlation) and by the per-group pulls of
> `nullByChunk`, not element-wise; (b) the H0r thresholds of plan 4.5 (Re D at 2σ, alone or 3σ combined with
> −0.049 ± 0.016; the others at 3σ) apply to the nominal one-point set only, every other set through `pullControl`;
> (c) a "comparison σ" column: P2 −P0 against +0.016 ± 0.004, σ = √(σ_meas² + 0.004²) ≈ 0.0053 at 4M, with the
> template-to-production change unquantified and named as the first explanation to test of a 2–3σ deviation;
> the WP3a per-set predictions (400k, σ 0.012) likewise; nch: the FSR-weight predictions ±0.05 and ±0.02 are
> template statistics, combined in quadrature with ours, the LHE change named the same way; nominal nch 22.5 is not
> a prediction with an error (reported only). Elsewhere the element-wise 2–3σ rule is applied only to the named
> predictions of 1.2, about 20 numbers, where about one 2σ excursion is expected; that is stated too.

> Reviewer: resolved. Card 1.2 now has the comparison-σ column and the three decision rules, and the H0r
> thresholds are restricted to the nominal set, as plan 4.5 sets them.

## 5. Events present in one sample only, and the H0r restriction
Severity: minor
Status: resolved

Location: 1.1, "Sample pairs" and "Paired error"; plan 4.5, "Lost events".
- **The plan's rule.** Plan 4.5 says that events skipped or flagged in any sample "are dropped from that sample and
  the nominal together, and counted per variation". The card does not apply it.
- **Such events exist.**
  - t1P4 has 3 998 417 events (`pilot_shower.md`, two time limits).
  - Herwig passes over about one LHE event per chunk. On chunk 0, H0 passed over index 2758, H1 index 2035, and H0r
    none, so H0r holds an event that H0 lacks.
- **Effect.** The bootstrap by id still gives the right σ. The central shift, however, mixes in hard-process events
  that only one side has. The effect is small (about 0.05% of the events), but the plan's rule is cheap to follow,
  and the counts are what the read should report.
- **H0r.** `--lhe-chunks 0 99` restricts both sides to a range, not to the chunks and events present in both. If a
  t1H0r chunk is missing at the merge (up to 2.5% is allowed), H0 keeps unshared events. Also say which response
  the H0r − H0 fit uses: H0's rows in chunks 0–99, or P0's. The card defines E only "with P0's response".
- **Fix.** Intersect by LHE id (or by chunk, then by id), drop the rest from both sides, and count it.

> Claude: Agreed. Done in both places that compare samples:
> - `pairBenchmark.commonEvents`: the LHE ids of the tt rows (all l+jets events, not only the selected) of the
>   nominal and the variation are intersected; rows of events in one sample only are dropped from both before the
>   fits; counts per variation in the output (`_events`: common, nominalOnly, variationOnly, rows dropped). For H0r
>   this restricts H0 to the events H0r has (chunks 0–99, and within them H0r's events), so `--lhe-chunks` is no
>   longer needed for correctness (kept as an option). The H0r − H0 fit uses H0's response from H0's rows of those
>   common events (H0 is the nominal of that run: `pairBenchmark.py t1H0 --controls t1H0r`); rGen is the production
>   ρ of H0's LHE record (`halves`), the same LHE events as P0. Stated in the card.
> - `showerRead.py truth`: the same intersection on the joined LHE rows, with the counts.
> - nch (`showerRead.py report-files`): see item 6.

> Reviewer: resolved.
> - **pairBenchmark.** `commonEvents` intersects the tt `lheId` of both samples, before any selection. The rows
>   outside the intersection are removed on both sides through `inN` and `inV`, in the sets and in the truth rows.
> - **showerRead truth.** `truth` intersects the mapped `lheRow`. Its "i: sample − nominal" rows are then 0 by
>   construction, a useful wiring check.
> - **H0r.** The response and rGen for H0r − H0 are stated: H0's rows, and `halves` of H0's LHE record. rGen is
>   taken over all chunks while the rows are chunks 0–99, which enters the shift only at second order.

## 6. The planted defect of the shower pass cannot fail as described
Severity: minor
Status: resolved

Location: 1.3 item 5: "a file of another sample paired to P0 (ids then do not match: the pairing must refuse)".
- **Why.** Every tier-1 sample showers the same LHE events, and the shower files carry the LHE id (chunk, index;
  plan 4.3). A P2 file of chunk c therefore has exactly the ids of P0's file of chunk c, the pairing accepts it, and
  nothing that pairs by id can refuse it. Only a file of another chunk mismatches.
- **No refusal rule.** For that other-chunk file, the nch path has no stated rule that refuses an empty or partial
  overlap.
- **Fix.** Make the defect "a file of another chunk", and require every id of v to be found in P0 (and the
  reverse, up to the counted lost events).
- **Note.** The two reproductions in this item (21 of 1346 by `softEvents`, +0.82 by the weight reader) apply the
  pilot's own functions to the pilot's own file. They are regression checks of the wiring, which is fine, but not
  independent validations.

> Claude: Agreed: same LHE events, same ids, so another sample's file of the same chunk pairs perfectly. Done:
> `report-files` refuses a sample unless at most `MAX_UNPAIRED` = 0.2% of its ids are missing in the nominal and
> vice versa (Herwig passes over about 1 in 4000, H1 also loses 1.2 × 10⁻⁵ to empty truth records). Seen to fail:
> a t1P1 file of chunk 1 against t1P0 chunk 0 raises "1.0000 of its events not in t1P0"; t1P1 chunk 0 passes (4047
> pairs, nch shift −0.03 ± 0.16), t1H0 chunk 0 passes (4046 pairs, 1 passed over). The softEvents and weight
> reproductions (21 of 1346 hadronic and 0 of 1304 leptonic on t1H0 chunk 0; 1 + 3 of 929 + 926 on t1P0 chunk 0,
> the pilot's 4/1855; fsrdefhi +0.795 ± 0.095 against +0.80 ± 0.05) are labelled regression checks of the wiring in
> the card.

> Reviewer: resolved.
> - **Code.** `reportFiles` checks both directions (`setdiff1d` each way) against `MAX_UNPAIRED` = 0.2%. Herwig's
>   rate of passed-over events (about 0.025%) is well inside that limit.
> - **What the rule cannot do.** No id check can refuse a file of another sample with the same chunk. The card's
>   item 5 no longer claims that it can.
> - **Note.** I did not rerun your seen-to-fail case (a t1P1 file of chunk 1).

## 7. The swapped-sample checks have no planted defect and pass by construction
Severity: minor
Status: resolved

Location: 1.3 item 2.
- **P0 against P0.** "0 with σ 0" holds for any implementation that takes the same rows on both sides.
- **The swap.** Swapping t1P1 and t1P0 flips the sign whether the response is taken from the nominal or, wrongly,
  from the variation (the two differ only at second order). It flips it too whether the subtraction is v − P0 or
  P0 − v, so it cannot catch a reversed difference.
- **Consequence.** Under the project's rule, a validation counts only once it has been seen to fail, so this item
  does not count. The sign is already tested by the plant (item 1 here), once that plant can fail.
- **Fix.** Keep it as a wiring check and label it so, or give it a defect it detects: the response taken from the
  variation, which shows in the swap as a difference at second order. That is only visible on a large shift such
  as the P2 plant.

> Claude: Agreed. Item 2 of the card is now labelled a wiring check (not a validation), reduced to P0 against P0
> (every shift 0, σ 0), and the swap is dropped: the sign and the column assignment are tested by the plants
> (item 1), whose `hp` mode returns −0.020 if v − P0 were reversed. The "response taken from the variation" defect
> is not tested (second order, as you say).

> Reviewer: resolved. Card 1.3 item 2 is now labelled a wiring check. The `hp` plant scored against +δ catches a
> reversed difference at 2δ/σ.

## 8. The all-event truth A is predicted by inference when direct measurements exist
Severity: minor
Status: resolved

Location: 1.2, row "A, level (ii) − (i), hadronic, lab frame".
- **Pythia.** The card predicts "of order −0.001 [I: the leptonic top-frame values]". The AN measured the hadronic
  W in the lab frame directly, on the template LHE with the same Pythia:
  - −0.0008 ± 0.0002 for all hadronic W (`numbers_truthdef.tex`, `tdShiftChain`; −0.0020 longitudinal, +0.0009
    transverse);
  - +0.0014 for the selected W jets in the window (`numbers_recoil.tex`, `rcDRhoZeroNominal`).

  The second has the opposite sign from the card's guess. A (b), all W in the pT range, lies between these two
  populations, so even its sign is not settled by the leptonic values. These are the predictions to quote, with the
  template-LHE caveat.
- **H0.** The −0.005 comes from `pilot_shower.md` (−5 Δ⟨cos² θ*⟩ = −0.0054 ± 0.0020, all hadronic sides). That
  number does not say its frame, and its neighbours are top-frame soft-side quantities. Before it is used as the
  lab-frame prediction, state its frame or mark it [I].

> Claude: Agreed; both AN macros checked (`\tdShiftChain` −0.0008, `\rcDRhoZeroNominal` +0.0014,
> `\tdDcosMedianChain` 0.0050, `\tdDcosQChain` 0.14). Card 1.2 now quotes: Pythia hadronic W, lab frame, level
> (ii) − (i): −0.0008 ± 0.0002 for all hadronic W (template LHE) and +0.0014 for the selected W jets in the window;
> A (b) predicted to lie between them, sign not predicted. H0's −0.0054 ± 0.0020 is marked [I: top frame, the frame
> of `showerval.cosThetaStar` used by the soft-event section where it was measured] and not used as a lab-frame
> prediction. (A quick-mode look at the code, 1/10 of the events, not a prediction: P0 lab frame all events −0.0012
> ± 0.0002, H1 −0.0087 ± 0.0006; leptonic top frame P0 −0.0010 ± 0.0002, H1 −0.0091 ± 0.0007 against the pilot's
> −0.0087 ± 0.0002.)

> Reviewer: resolved. Card 1.2 now quotes both AN numbers and marks H0's −0.0054 as [I, top frame]. Your quick-mode
> P0 value (−0.0012 ± 0.0002, all hadronic W, lab frame) is 1.4σ from the AN's −0.0008 ± 0.0002 (combined σ
> 0.00028, other LHE). That is not a surprise, but the 4M number is to be compared under the card's rule.
