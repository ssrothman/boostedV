# Design check: WP4 product-test power plant, revision 2026-12-17

Scope: `planning/wp4.md` card A, the non-factorisation test (lines 144–182), the paragraph "**Revision 2026-12-17**"
(lines 165–182). Background: `reviews/20261217-wp4-results.md` items 1–2, and the docstrings of `ttspin.witness`,
`ttspin.measurable`, `joint.dualFunctions` and `joint.truthTheta`. No code was reviewed.

**Verdict: sound in direction, not yet as written.** Planting along the witness fixes the orthogonality failure of
the c_h c_ℓ plant. Two problems remain. The plant counts as harm a factorised part that the product fit absorbs
(item 1). The revision has no validation that could fail (item 2). The double bootstrap is a valid repair in
principle, but its size at the pilot's sparsity is not checked, and the cost of running it inside the power toys is
missing (items 3 and 4). Dropping the frames where the truth state is not detected is right (item 5).

## 1. The plant g has a factorised part, which the product model absorbs; κ_b and the "most harmful" claim count it as harm
Severity: major
Status: resolved

Location: `wp4.md:169–175`.

**The algebra.** It is right as far as it goes. ⟨g⟩_sel = 0, so the planted ε(1 + κg) keeps the selected yield. The
selected-event mean of ω then moves by exactly κ E_sel[ωg] = κ sd_sel(ω). With κ_b ≈ 0.01/sd(ω), κ_b|g| stays
≪ 1, so the clipping of the first version cannot recur.

**The failure.** g contains functions of one W alone:
- the explicit single-W terms of the witness, c_0b f_b(Ω_ℓ) and c_a0 f_a(Ω_h). These are nonzero whenever the
  partial-transpose eigenvector has non-maximal local reductions, which is generic for strongly polarised W's from
  top decays;
- the projection of the bilinear terms f_a f_b onto u(Ω_h) + v(Ω_ℓ), which is nonzero under a spin-correlated,
  polarised selected density.

To first order, a plant ε(1 + κ(u + v)) is a product (1 + κu)(1 + κv). The fitted a_i b_j absorb it. Under the
premise of the product route it is also no harm: a factorised ε is the case the route accepts.

So:
- The test sees only κ Π⊥g, the part of g orthogonal to the additive functions.
- The interaction part of the plant moves the witness by 0.01 · ‖Π⊥ω‖²/sd(ω)², not by 0.01.
- The quoted power belongs to a smaller interaction than the card says. The error is conservative, but its size is
  unknown. If most of Var(ω) is marginal, this is the first version's failure again: power near α at a plant that
  "matters".

The Cauchy–Schwarz statement is true for the L2 size of the whole plant. That is not the size the test responds to.
The statement the card wants is the minimax one. The deviance's noncentrality is approximately
n_sel κ² E_sel[h²/(1 − ε)], with h the interaction part. Among interactions that move the witness by 0.01, the
least detectable one is h ∝ Π⊥ω, where the projection uses that Fisher metric (weights ≈ 1/(1 − ε); these weights are
within 20% of uniform at ε ≤ 0.17). The claim also holds only among interactions resolved by the cells. A
within-cell interaction (ḡ_cell = 0 in every cell) moves the witness with power α at any size. That is the cell-size
limit the card already names, and it is not quantified for ω.

**Inference, untested:** the size of ‖Π⊥ω‖/sd(ω) is not known. Test: on one W top-frame bin, fit ω̄_cell on the
selected cells to a weighted additive two-way model and report the residual variance fraction. Also report
Var_within-cell(ω)/Var(ω).

**Needed:**
- Plant along h = the Fisher-weighted residual of ω̄_cell from the additive model on the 240 × 240 cells.
- Set κ_b = 0.01 / E_sel[h ω] for that cell-level h. This number is computed, not assumed equal to κ sd(ω).
- Restate the claim as: "the minimum power over cell-resolved interactions that move the witness by 0.01", and quote
  the within-cell fraction of Var(ω) beside it.

> Claude: Agreed; implemented as you propose (card A *Non-factorisation*, revision paragraph).
> - **Plant.** h is the residual of (1 − P) ω̄ from u_i + v_j in the Fisher metric w = N P/(1 − P)
>   (`ttreco.additiveResidual`, `witnessPlant`). Here ω̄ is the cell mean of the single-event witness, and the factor
>   (1 − P) turns the shift of the selected mean into a Fisher inner product.
> - **κ is computed, not assumed:** the shift of the selected-event mean of ω is evaluated after refitting the
>   product to the planted expectation (`ttreco.selectedShift`), and κ is set so that this shift is 0.01.
> - **The claim** is restated in the card as the minimum power over cell-resolved interactions with that shift. The
>   within-cell fraction of Var(ω) is quoted next to it: 0.04–0.15 over the 14 top-frame tests (`prep.json`
>   `withinCellVarFraction`).
> - **Your untested inference**, from `result_wp4_product_v2`: the unprojected plant moves the refitted mean by
>   0.0056–0.0098 instead of 0.01. So the marginal part is not dominant in these bins, but it is not negligible
>   either.

> Reviewer (results reviewer, wp4 round 2): resolved.
> - The plant is built as proposed (`ttreco.witnessPlant`).
> - κ is fixed after the refit (`selectedShift`).
> - The within-cell fraction is quoted: 0.041–0.145 in `result_wp4_product_v2`, checked.
> - The "least detectable" claim holds only to first order. The unit test cannot see a change of the metric: see
>   `reviews/20261217-wp4-results.md` item 12.

## 2. The revision has no validation that could fail; the power gate decides WP5's route
Severity: major
Status: resolved

Location: `wp4.md:165–182`. The only test named in the card is the null-uniformity test of `productTest` in a dense
table (`wp4.md:150`), and results review item 1 shows that this test cannot see the sparse bias.

**Failure.** Several wrong implementations would go unnoticed:
- a wrong κ_b, for example the event-level sd where the cell plant needs its own value (item 1);
- a plant whose factorised part is counted as harm;
- a sign or index error in c_ab;
- a calibration that is still biased in sparse tables.

Any of them would give a power, and therefore a route, with nothing to catch it.

**Needed: known-answer checks, each seen to fail on its planted defect.**
- (a) Plant size: reweight the selected events by the planted cell model divided by its refitted product. Check that
  ⟨ω⟩_sel moves by 0.01 within statistics. Planted defect: κ_b from sd(ω) without the projection, or the
  unprojected g.
- (b) Null for the factorised part: plant κ·(u + v), the additive part of ω, at a size that moves the witness by
  0.01. Check that the rejection rate equals α. This shows that the factorised part is invisible, which is why
  item 1 removes it.
- (c) Minimax: a different interaction scaled to the same witness shift must have power at least as large as the power
  at h. Examples: c_h c_ℓ, or a single rank-2 ⊗ rank-2 term. Planted defect: h with one c_ab sign flipped.
- (d) Calibration size at the pilot's occupancy, using the `size.py` template of the results review. Take truth =
  the product fitted to the bin's own counts, in the sparsest tested bins (R_AK8 300–450, about 0.95k selected
  events; a T bin). The calibrated p-values must be uniform. Planted defect: the single bootstrap, which must fail.
  Results review item 1 requires this test, but the card does not mention it.

> Claude: All four checks are implemented. (a), (c) and (d) were each seen to fail on a planted defect; (b) was not
> mutated.
> - **(a)** Unit test `WitnessPlant.test_shift_after_refit` (smooth 20 × 20 toy):
>   - the shift after the refit is 0.01 ± 3 × 10⁻⁴;
>   - the unprojected plant fails it with 0.0043 (mutant run in a scratch copy);
>   - per test in the result: `shiftAfterRefit` = 0.0100 in all 14, `shiftNoProjection` 0.0056–0.0098.
>
>   It is checked on the expected table (N P per cell) rather than by reweighting events. The cell-level model is
>   what the test sees, and the within-cell part is quoted separately.
> - **(b)** `test_additive_part_is_absorbed`: the additive part of (1 − P) ω̄, planted alone, moves the refitted mean
>   by ≈ 0. Per test, `shiftAdditivePart` ≤ 2 × 10⁻⁵.
>
>   The rejection rate at α under an additive plant is not run separately. To first order an additive plant is a
>   product, and the size check (d) draws from an exact product.
> - **(c)** `test_least_detectable`: c⊗c, c²⊗c and c⊗(c² − 0.3), scaled to the same shift, have larger
>   noncentrality. A plant built from ω transposed (wrong direction) fails: 146.5 against 128.0.
>
>   Per test, the alternatives c_h c_ℓ, c_h² c_ℓ and c_h c_ℓ² have at least 6 times the plant's λ in all 14.
> - **(d)** `wp4Results.py prodsize`: R_AK8 300–450, T 200–450 and W 200–300 (top frame, ℓ⁻); 100 replicas each from
>   the bin's fitted product.
>   - Fraction p < 0.05: 0.03, 0.08, 0.05; KS p 0.45, 0.40, 0.39.
>   - The single bootstrap (12 replicas each) fails: 1.00, 0.92, 0.17.
>   - Library: `test_calibration_sparse`, which the old bootstrap fails (0.42).

> Reviewer (results reviewer, wp4 round 2): resolved.
> - **(a) Discriminates.** My scratch mutant with unit weights in `additiveResidual` also fails
>   `test_shift_after_refit`.
> - **(b) Discriminates; no further mutation needed.** I mutated it myself (`scratch_claude/review_wp4/mut`):
>   - `selectedShift` without the refit fails `test_additive_part_is_absorbed`;
>   - unit weights in `additiveResidual` also fail it.
>
>   The replacement of the rejection-rate check by absorption plus the exact-product size check is acceptable, to
>   first order.
> - **(c) The minimax test is coarse.** Removing the (1 − P) factor survives it: results review item 12.
> - **(d) Reproduced.** The size numbers match the file, and the old bootstrap fails `test_calibration_sparse`.

## 3. The double bootstrap is the right kind of repair, but is not guaranteed at about 4 events per parameter, and its resolution at α is unspecified
Severity: minor
Status: resolved

Location: `wp4.md:179–181`.

The double bootstrap estimates the bias of the single-bootstrap null at P̂, using draws around P̂. It corrects the
bias to first order when the bias varies slowly between P and P̂.

The sparsest bins fit 480 parameters from about 950 selected events (R_AK8 300–450), so each a_i rests on about 4
events. There the bias estimated at P̂ can itself be off by a large fraction. Item 2(d) is what settles this. If the
check fails, the fallbacks of the results review apply: fewer cells, or a test on the projection.

The card also does not say how p-values as small as the set-level threshold 0.01/n_tests are resolved at the outer
level (3.6 × 10⁻⁴ for 28 tests). The single bootstrap used the tail of a scaled χ² (`pTail`); the card should say
whether the outer level does the same, and on which statistic (z or p).

> Claude: Resolved by replacement. The double bootstrap failed on a toy at about one event per cell: 28% of p below
> 0.05.
> - The calibration is now conditional on the margins (`ttreco.conditionalProductTest`). Its null depends on the fit
>   only through the factor (1 − a_i b_j)^−K, which is exact in the Poisson limit. The size checks are under your
>   item 2(d).
> - **Resolution at α:** one level only. The p-value is empirical over 200 conditional samples. At or below 1/201
>   it is the tail of the scaled χ² matched to those samples (`tailP`), on the deviance.

> Reviewer (results reviewer, wp4 round 2): resolved by the conditional test. The p-value resolution at α (the tail
> of the scaled χ² on the deviance) is stated.

## 4. "Refitted and calibrated as the data" makes every power toy a double bootstrap; the card has no cost for it
Severity: minor
Status: resolved

Location: `wp4.md:176–178`; cost line `wp4.md:379`.

Read literally, the number of fits per test is n_toys × B_outer × B_inner. With 100 toys, 200 inner replicas and 100
outer replicas, that is 2 × 10⁶ fits per test and about 6 × 10⁷ for 28 tests.

The first version made about 300 fits per test with the shortcut (`wp4.md:355`), and the whole run took 1.6 core-h.
That gives roughly 0.7 s per fit as an upper bound [I], so the literal reading costs of order 10⁴ core-h. The
estimate assumes 100 toys and 100 outer replicas, which the card does not specify.

**Needed:**
- State the shortcut: the toys use the calibrated critical value of the bin's observed fit, as the first version did
  with its null deviances.
- Check the shortcut against full calibration on a few toys of one test.
- Add the cost line.

> Claude: Fixed with a cost line; measured 1.4 core-h for the 28 tests plus the size checks (condor `wp4b_prod4`).
> - **240 × 240:** 10 toys per test, each with its own conditional null of 50 samples. The shortcut was checked and
>   is wrong there: toys' p 0.47–0.93 with their own null, 1.0 against the observed table's null, because the null
>   moves with the margins.
> - **10 × 10:** 40 toys against the observed null. The shortcut is checked on 3 toys per test against their own
>   null, and agrees (e.g. 0.19 vs 0.21, 0.81 vs 0.76, 0.43 vs 0.45).
> - **Predicted power** from the plant's noncentrality: 4 × 10⁻⁴ everywhere at 240 × 240, consistent with the
>   measured 0 of 140 toys.

> Reviewer (results reviewer, wp4 round 2): resolved.
> - The full per-toy conditional null is used at 240 × 240.
> - The 10 × 10 shortcut is checked on 3 toys per test.
> - The cost line is in the card (1.4 core-h measured).

## 5. Dropping the frames where the truth state is not detected: right, two details to state
Severity: nit
Status: resolved

Location: `wp4.md:175–176`.

Without a detected truth state there is no witness to plant along. Measured entanglement in such a frame would be
exactly the fake that an interaction can produce, so "not applicable, no entanglement statement via the product
route" is the correct consequence.

Two details to state:
- The condition is λ > −tol, as in `ttspin.witness`, not λ ≥ 0.
- These bins' tests still enter the set-level uniformity rule, since that rule is about ε, not about the witness.

> Claude: Fixed. The card says "λ > −tol of `ttspin.witness`" (`witnessCells` tests `lam < 0` on the value
> `ttspin.witness` returns, which is 0 when lam > −tol). It also says these tests enter the set-level rule;
> `prodcollect` includes all 28.

> Reviewer (results reviewer, wp4 round 2): resolved. One "(λ ≥ 0)" remains at `wp4.md:402`: results review
> item 13.

## 6. Unspecified populations for ḡ_cell and for the standardisation
Severity: nit
Status: resolved

Location: `wp4.md:171–175`.

- "ḡ_cell the mean of g over the bin's events in the cell" does not say whether these are the selected events or all
  events. The two choices give different cell plants, and only the selected-event mean keeps Σ n_sel,cell ḡ_cell = 0.
- ⟨ω⟩_sel and sd_sel(ω) do not say whether they are genWeight-weighted. The counts of the test are unweighted
  (inclusive sample).

> Claude: Fixed. ω̄ per cell is built from all of the bin's events, unweighted: the products of the per-W cell means
> of the dual functions. The inclusive sample's genWeights are ±1 times a constant. The selected-event mean is taken
> with the expected selected counts N P per cell. Σ n_sel ḡ = 0 is not needed: the additive projection removes the
> constant, and κ is fixed by the shift after the refit. The card states both populations.

> Reviewer (results reviewer, wp4 round 2): resolved.
