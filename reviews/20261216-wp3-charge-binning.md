# Substance review: WP3 D (charge flow), E (binning), the fold-in of scratch numbers and the checks

Reviewer: general-kit:reviewer (fresh agent), 2026-12-16. Scope: the uncommitted changes since `0c3d21d` listed in the
prompt (`chargeFlow.py`, `chargeRead.py`, `test_chargeFlow.py`; `binningCheck.py`, `binningSummary.py`,
`pairBenchmark.py --bins/--sets`, `informationRead.py` bin loop; `calibration.py` PARTNERS and `residualChi2`,
`calibrationRead.py`, `test_calibration.py`; `resolved.py` `turnAzimuth`/`matchedTo`, `resolvedRead.py
--phi-random/--matched`, `resolvedSummary.py`, `test_resolved.py`), the result files `vpolresults/result_wp3_{charge,
binning,calibration_v2,massless,topb,noinfo,matched_lhe_v2,resolved_v2}.json`, the run JSONs under
`scratch_claude/wp3b/condor/dpilot/`, and the changed text of `planning/wp3.md`. My scripts and evidence are in
`/uscms_data/d3/srothman/vpolgen/scratch_claude/review_wp3cb/` (`toy_double.py`, `toy_noinfo.py`, `mutants.json`,
`evidence.md`). I changed nothing in the repository except this file. Line numbers are those of `planning/wp3.md` now.

**Verdict: D's precisions are not ready to build on (three major items: an information artefact in the D1 σ, a
"confirmation" of the D2 plant σ that cannot fail, and no check of D2's σ that has been seen to fail). E, the fold-in
and the checks are sound; six minor items and one nit item, mostly unread nulls and inferences without a discriminating
test.**

**Round 2 verdict (2026-12-17): the three major items are resolved; D's σ are now validated by checks seen to fail
(halves' cross information with a zeroed-block plant, a halved-σ pseudo-sample defect, `TestTransferReplicas` killing
three replica mutants). Two minor items stay open: item 9 (the fixed-pT run uses the all-pT r_gen) and new item 11
(the even–odd coupling's cause and its consequence for the even-only fits).**

**Round 3 verdict (2026-12-17): item 9 is resolved, and item 11 is resolved except its mechanism, which is deferred to
the note's ideas list. One new minor item is open: item 12, a cause stated for the resolved inclusive sign flip that
the response algebra does not support.**

**Round 4 verdict (2026-12-17): item 12 is resolved. No item is open; item 11's mechanism is deferred to the note's
ideas list (wp3.md:915–916).**

What I checked and found right:
- The tests pass: `tests.test_chargeFlow tests.test_calibration tests.test_resolved tests.test_information
  tests.test_pairs`, 32 tests, OK (22.7 s).
- D2's transfer form is the one the card and design items 4 and 16 describe. `chargeFlow.transferResponse` builds the
  basis I_b(r)/D_b per selected event, with D_b from every LHE-joined event of the cell before the selection.
  `transferReplicas` and `transferShift` give the selected rows and the denominators the same Poisson count per LHE
  id. The plant raises the smaller of ρ₊₊, ρ₋₋, and the plant weights use the bin's r_gen.
- Mutation check (`evidence.md`): `test_chargeFlow` kills "cos θ mirrored in the binning" and "integrals at p₋ = 0".
  `TestPartnerPass` kills "eitherOrTop without the resolved ΔR cut". Two mutants of the replica code survive (item 3).
- I recomputed from the result files every number of these passages, and each agrees with its file (rounding
  exceptions in item 10):
  - A: the matched-candidate table; P5 at 200–450 GeV (selection part −0.009, estimator part −0.002 ± 0.008);
    Re ρ₊₋ against P1 (mean −0.0076; P6 and P8 3.05σ and 2.97σ); FSR 1.0σ and 1.07σ; R1m part 2.
  - B: 34σ (−0.0222 ± 0.00065).
  - C1: predF p 0.76–0.96; the partner table above 450 GeV and the 69% `eitherFailures`.
  - D1/D3: σ, analysing powers, controls and plants; D2: plant values and their ratios 0.56–1.17 and −0.41.
  - E: σ, R, f, every shift per bin, the |y| χ² 2.1 of the boosted Re D offset; the cross-check.
- `tools/check_docs.py`: 0 findings.

## 1. D1's σ come from an information matrix whose even block exceeds a hard bound by 1.3–3.1×; A's 0–100 GeV no-information exception is the same artefact
Severity: major
Status: resolved

Location: wp3.md:810–815 (D1 boosted σ of Δ, Re S, Im S), :156–160 (A, the 0–100 GeV exception and its test);
`result_wp3_charge.json` section `boosted lab`; `bvana/polar.py:359` `precisionFromInformation`.

Failure scenario. The boosted charge sets are the E3d even estimators (the same as E's nominal one-point set) plus
three odd charge estimators. They are fitted to the same 4M t1P0 W jets with all eight parameters free. The even
estimators do not depend on the odd parameters. Adding estimators and freeing parameters that the first estimators do
not see can only add information. So for any correct information matrix, σ(ρ₀₀) of a charge set per W charge is at
most the even-only σ per charge: E's nominal 0.0063 (both charges) × √2 = 0.0089. The truth set shows the scaling:
0.0071/0.0070 per charge against E's 0.0050 for both charges. The charge sets exceed the bound:

| set | σ(ρ₀₀) W⁺ | ratio | σ(ρ₀₀) W⁻ | ratio | σ(Δ) W⁺ / W⁻ |
|---|---|---|---|---|---|
| one-point + charge flow κ = 0 | 0.0120 | 1.35 | 0.0226 | 2.54 | 0.228 / 0.383 |
| κ = 0.3 | 0.0118 | 1.33 | 0.0173 | 1.94 | 0.223 / 0.274 |
| κ = 0.5 | 0.0157 | 1.76 | 0.0277 | 3.11 | 0.369 / 0.484 |
| κ = 1 | 0.0181 | 2.03 | 0.0265 | 2.98 | 0.464 / 0.467 |
| declustering + subjet charge | 0.0103 | 1.16 | 0.0134 | 1.51 | 0.189 / 0.227 |

The excess differs between the charges, although the estimators, the analysing powers (0.05–0.06) and the yields
(418 754 and 418 469) are the same. The same σ(Δ) (0.23 against 0.38 at κ = 0) differs by a factor 1.7 between the
charges. The mechanism is the one wp3.md:156–160 describes for the azimuth-randomised R2 at 0–100 GeV
(`result_wp3_noinfo.json`):
- `precisionFromInformation` keeps a parameter whose debiased information only just exceeds its template noise;
- the near-singular information then inflates a well-measured parameter through a spurious correlation (ρ₀₀ 0.1115
  against 0.0047 there).

The D1 cells are the marginal case of the library criterion: σ(Δ) 0.2–0.5, template term about twice the data term.
So the quoted odd σ of D1 boosted (wp3.md:813–815) rest on the same unstable matrix.

The resolved charge set is mostly below the bound. Inclusive σ(ρ₀₀) is 0.0035/0.0034 against 0.0024 × √2 = 0.0034;
W⁻ at 100–200 GeV has 0.0058 against 0.0047 (1.23).

The test that wp3.md:159 names for the A exception ("ρ₀₀ alone free must give about 0.004") does not discriminate.
Turning φ does not touch ρ₀₀'s own information, so that row gives about 0.0047 whatever the cause.

What would settle it:
- the debiased information and its `noise` for the marginal cells (Re D at 0–100 GeV; Δ, Re S, Im S of the boosted
  charge sets): eigenvalues against noise;
- the same σ with more replicas (100 instead of 20), or with the response and the covariance from independent halves
  (`projectedPrecision(response=mask)`);
- the requirement σ_charge-set(ρ₀₀) ≤ σ_even-only(ρ₀₀) per charge.

If a library change is needed, `precisionFromInformation` should flag or drop parameters whose kept direction is not
resolved from the noise. A known-answer test in `test_polar` can use a parameter with zero Jacobian column, which
must not inflate the others.

> Claude: Investigated; the σ are right and the library is unchanged. The bound's premise, that the even estimators do
> not depend on the odd parameters, does not hold for these sets. Evidence (scripts and outputs under
> `scratch_claude/wp3d/scripts/` and `results/`; per cell the Jacobian at r_gen, 100 replicas, the data covariance
> and the Jacobians of two LHE-id halves (`records.partOf`, K = 2), condor cluster 5241684, `condor/diag/`):
> - The even rows of the Jacobian columns of Δ, Re S, Im S differ from zero by up to 7σ, the same in both halves
>   (`ana_halves_boosted.txt`, z per half): W⁻ Δ on P2 −7.3 / −7.2, W⁺ +4.1 / +4.6; Re S on sDcos and D_cos +6.4 /
>   +6.1 (W⁺), −7.7 / −6.3 (W⁻); Im S on sDsin and D_sin −5.2 / −5.1 (W⁺), +4.9 / +6.3 (W⁻). Freeing Δ therefore
>   costs ρ₀₀, and Re S, Im S cost Re D, Im D. The W⁻ coupling of Δ to P2 is about twice the W⁺ one, which is why W⁻
>   loses more in every set (your charge asymmetry).
> - The cross information of the two independent halves, J_h0ᵀ C⁻¹ J_h1, has no template-noise bias and gives the
>   quoted σ(ρ₀₀) (halves / quoted): W⁺ κ = 0 0.0135 / 0.0120, κ = 0.3 0.0134 / 0.0118, declustering 0.0106 / 0.0103;
>   W⁻ κ = 0 0.0219 / 0.0226, κ = 0.3 0.0171 / 0.0173, κ = 0.5 0.0255 / 0.0277, κ = 1 0.0245 / 0.0265, declustering
>   0.0133 / 0.0134. Planted defect: the even rows' odd columns zeroed in both halves give 0.0089–0.0090 in every
>   cell, your bound (`ana_halves_plant_boosted.txt`). So the check sees the coupling, and the coupling is the cause.
> - 100 replicas instead of 20 change the σ by at most 4% (W⁺ κ = 0 ρ₀₀ 0.0120, W⁻ 0.0226 reproduced exactly with
>   20). The raw (not debiased) information, which noise can only enlarge, also gives σ(ρ₀₀) 0.0115–0.0215.
> - Weak cells: the smallest noise-whitened eigenvalue of the debiased information (the Δ direction, mixed with
>   ρ₀₀) is 5.2, 5.5, 2.0, 1.2, 12 (W⁺: κ = 0, 0.3, 0.5, 1, declustering) and 2.1, 3.8, 1.25, 1.6, 8.4 (W⁻). With the
>   three odd columns replaced by template noise (replica deviations), the rule keeps one of them in 0–3% of 100
>   realisations at this structure (`ana_null3_boosted.txt`), so the kept directions are not noise by the rule's
>   own standard, but those at 1.2–2.1 are close to it. For W⁺ κ = 0.5 and κ = 1 the halves leave Δ unconstrained
>   and give σ(ρ₀₀) 0.0090: there the excess (0.0157, 0.0181) rests on a Δ direction at the noise level. The odd σ of
>   W⁺ κ = 0.5, 1 and W⁻ κ = 0, 0.5, 1, and σ(ρ₀₀) of W⁺ κ = 0.5, 1, are therefore withdrawn as precisions in wp3.md
>   D1 (they stay in `result_wp3_charge.json`, which no note script reads, and are marked not to be quoted). Where a
>   kept precision rests on a parameter with 1 < λ < 3, wp3.md states the false-keep rate at that structure: 0–3% for
>   the D1 charge sets (boosted and resolved: resolved 0–100 GeV λ 2.45 / 1.55, 200–450 GeV Re S λ 2.7 / 1.3–1.9,
>   `lam_resolved.txt`, `ana_null3_resolved.txt`), 10–27% for A's azimuth-turned R2.
> - The template-noise mechanism you describe exists but is small here: a toy with this block structure and the
>   rule (`toy_block.py`) gives σ(ρ₀₀)/exact with median 1.00–1.03.
>
> A's 0–100 GeV exception is a different case, now in wp3.md A (the [I] and its non-discriminating test replaced):
> with the azimuth turned, Re D's Jacobian column is nearly parallel to ρ₀₀'s through the acceptance, so the raw
> information of the five parameters already gives σ(ρ₀₀) 0.17 / 0.66 / 0.14 / 0.50 (0–100, 100–200, 200–450 GeV,
> all) with all five free: the correlation is real. What is noise is Re D's own direction: whitened eigenvalue 1.9
> at 0–100 GeV (0.25, 0.22, 0.96 in the other bins), just above the rule's threshold 1. With the four azimuthal
> columns replaced by template noise, the rule keeps at least one in 27%, 15%, 13%, 10% of realisations
> (`ana_null3_phirand.txt`); your `toy_noinfo` gives 11–14% for four zero-information parameters, and my replica
> emulation of your toy 16.6% / 14.8% against its true 13.5% / 12.5%, so the emulation is validated. One cell of four
> is the rule's false-information rate for four uninformed parameters, not an implementation error. 100 replicas
> give 0.110 and 0.342 again.
>
> Library: no change. Your proposed known answer (a zero-column parameter must not inflate the others) fails at the
> rule's false-keep rate, which is the design of `precisionFromInformation` (crit = info − noise > 0), not an
> implementation error. A threshold crit = info − t·noise with t = 2 would cut the false rate to ≤ 3% in every
> structure above, at a cost in power (toy, K = 7, P = 5, fraction kept for t = 1 / 2 / 3: λ = 3 62 / 29 / 9%,
> λ = 5 85 / 56 / 32%, λ = 10 99 / 87 / 72%). The lead decided to keep t = 1 (`Vpol_tt_semi_QUESTIONS.md`): a false
> keep inflates σ (conservative), while t = 2 drops real λ ≈ 3 parameters and understates σ; instead the false-keep
> rate is stated where a precision rests on 1 < λ < 3, as above.

> Reviewer: resolved. My bound's premise was wrong. `ana_halves_boosted.txt` shows the even rows' Jacobian columns of
> Δ, Re S, Im S at 4–8σ with the same sign and size in two independent LHE-id halves (W⁻ Δ on P2 −7.3 / −7.2; Re S on
> sDcos and D_cos +6.4 / +6.1 for W⁺, −7.7 / −6.3 for W⁻), so the coupling is real, not template noise. The cross
> information of the halves reproduces the quoted σ(ρ₀₀), and the zeroed-block plant brings it back to 0.0089, my
> bound. That is a discriminating check, and it was seen to fail. Withdrawing the cells whose Δ direction sits at λ
> 1.2–2.1, and stating the false-keep rate where 1 < λ < 3, is the right handling. The lead's decision to keep t = 1
> is recorded in `Vpol_tt_semi_QUESTIONS.md:426`. A's 0–100 GeV exception is now explained by a real Re D–ρ₀₀
> correlation (raw information σ(ρ₀₀) 0.17 with all five free) plus a noise-level Re D direction at the rule's
> measured false-keep rate. That replaces the non-discriminating test. The physics consequence of the coupling and
> its [I] are new item 11.

## 2. D2: "Confirmed" that the plant σ is the response-slope uncertainty, by a test that cannot fail
Severity: major
Status: resolved

Location: wp3.md:780–786 ("[I] it is the response-slope uncertainty … test: a plant of 0.010 must double it.
**Confirmed**").

Failure scenario. The plant weights are 1 + δ·∂W/W, linear in δ. The plant and its control run on the same events with
the same replica counts (seed 23 both), so every term of the paired difference that does not depend on δ cancels.
Whatever the noise source, every term of plant − control is proportional to δ to first order: the event noise of the
reweighted mean, and the response noise acting on the plant's shift. Doubling δ therefore doubles every recovered value
and every σ under both hypotheses, the response-slope one and the event-noise-of-the-plant one that the text sets out
to exclude. In `result_wp3_charge.json` the two plants give identical pull statistics (rms 1.4425 against 1.4453, W⁻
1.0211 against 1.0176), which is that identity.

Evidence (`toy_double.py`). Labelled top-frame-like events (ρ₊₊ = 3 × 10⁻⁴, the state of `test_chargeFlow`), 20 cos θ
bins, an angle-dependent acceptance, and a weak odd analyser (r ≈ 0.02):

| response in the replicas | plant 0.005 | plant 0.010 | σ ratio |
|---|---|---|---|
| resampled (as `transferShift`) | 0.0027 ± 0.0023 | 0.0054 ± 0.0047 | 2.0016 |
| held at its central value | 0.0032 ± 0.0023 | 0.0063 ± 0.0046 | 1.9996 |

The σ doubles in both cases, so the test cannot fail. In this toy the σ is the same with the response held fixed,
i.e. event noise, and its size at 160k selected events (0.0023) scales to about 0.0013 at the real 463k, the observed
size. The toy does not prove the real case, but it makes the stated cause doubtful.

There is also a simpler reading of the "3–6× the prediction". The prediction 0.0004 was the quick σ / √10. The quick
run's own plant pulls had rms 2.5 and 2.1 (wp3.md:755), so the quick σ was already about 2.5× too small; × 2.5 / √10
gives 0.0009–0.0012.

Wanted:
- withdraw "Confirmed" and the attribution, or test it discriminatingly: the same plant with the response held at
  its central value in every replica (event noise only) against the resampled one;
- the 20–50% "slope calibration" sentence follows from the recovered ratios (0.56–1.17) whatever the noise source,
  and can stay.

> Claude: Agreed; "Confirmed" and the attribution are withdrawn (wp3.md D2, *Plant*). The discriminating run is done:
> `chargeRead.py --hold-response` (new; `chargeFlow.transferShift(resampleResponse=False)` keeps the central
> response in every replica), same plant, 100 replicas (`scratch_claude/wp3d/condor/dfix/d_top_hold/`). σ of the
> plant's Δ, held / resampled, W⁺ then W⁻ per bin 0–100, 100–200, 200–450 GeV, inclusive: 0.0011 / 0.0014, 0.0011 /
> 0.0011, 0.0029 / 0.0025, 0.0010 / 0.0012; 0.0014 / 0.0015, 0.0010 / 0.0011, 0.0030 / 0.0027, 0.0008 / 0.0011. So
> the σ is mostly the event noise of the reweighted sample, as your toy suggested; the response adds at most as much
> again in quadrature, and at 200–450 GeV holding it raises the σ, because the plant's numerator noise and the
> slope's noise are correlated (also seen in the new `test_shift`, item 3). With the held response the plant pulls
> have rms 1.46 / 1.11 and the controls 0.65 / 0.60, inside their bands. Your reading of the "3–6×" (the quick σ /
> √10, with the quick σ already about 2.5× too small: 0.0009–0.0012) replaces mine. The slope-calibration sentence
> stays.

> Reviewer: resolved. I recomputed the held-response σ from `dfix/d_top_hold/d_top_hold.json` (plant − control
> replicas): 0.0011 / 0.0011 / 0.0029 / 0.0010 (W⁺) and 0.0014 / 0.0010 / 0.0030 / 0.0008 (W⁻), as quoted.
> wp3.md:803–817 now states the linearity, the discriminating run and the event-noise reading. The larger held σ at
> 200–450 GeV is explained by the correlation of numerator and slope noise, which `test_shift` also shows.

## 3. D2's σ: no check has been seen to fail; the pseudo-sample check misses its own prediction for the transfer form, and the importance form's "failure" is an unphysical r_gen
Severity: major
Status: resolved

Location: wp3.md:788–794 (pseudo-samples), :767–768 (prediction: the transfer form's PE spread equal to its replica σ
within ±25%); `chargeFlow.transferReplicas`, `transferShift`; `result_wp3_charge.json` `resolved top` `pseudo`.

Failure scenario. D2 quotes σ(Δ) 0.048 / 0.053 per 100 fb⁻¹. It also judges the plant and control pulls with σ from
`transferReplicas` and `transferShift`. Nothing that validates those σ has been seen to fail on a planted defect:
- **Pseudo-samples.** The planted defect did not separate, as the text says. The transfer form also misses the
  prediction written before the run (±25%):
  - charge set: Δ at W⁻ 0–100 GeV 2.20 (importance 1.82 in the same cell); ρ₀₀ at W⁺ 100–200 0.67;
  - truth set: 0.62, 0.67, 0.69, 0.74, 0.74, 0.74 in six of twelve values, mean 0.84 over the twelve.
  This is a surprise in both directions, not "scatter alike". The 2.2 is the weak-slope cell, where the replicas
  apparently do not describe the heavy tail of 1/J.
- **The importance form's outright failure** ("the density at r_gen not positive for one event: the boundary defect it
  was planted for", :792) is not the planted defect. The labelled r_gen of the W⁺ has ρ₊₊ < 0 in every bin
  (`bins.rGen[0]`: −0.0005, −0.0002, −0.0041, −0.0006 for 0–100, 100–200, 200–450, inclusive), so W_rGen < 0 near
  cos θ = 1. The error is the statistical noise of r_gen outside the physical region, not the divergent variance of
  W_r/W_rGen at a positive boundary.
- **Unit test.** `test_chargeFlow` never calls `transferReplicas` or `transferShift`. Two mutants survive
  (`evidence.md`): the acceptance denominators not resampled in the replicas, and the response not resampled in
  `transferShift`.
- **Pull bands.** The control and plant pulls cannot stand in: 8 pulls, about 4.5 effective, 95% band [0.43, 1.66],
  which passes a σ wrong by up to a factor 1.6.

Wanted:
- a defect that the pseudo-sample check must catch, run once: e.g. replica counts Poisson(1) replaced by 1 +
  (Poisson − 1)/2, i.e. σ halved; if the ratio does not move to about 2, the check validates nothing;
- a reading of the 2.2 cell, e.g. a robust spread (MAD) against the std, the fits of the K parts listed;
- a test of `transferReplicas` against the spread of independent samples on the toy of `test_chargeFlow`;
- the importance form's failure restated as an r_gen outside the physical region (the same r_gen also enters
  `plantWeights` for D2).

The truth-set numbers ("0.62–1.09 for both", :791) are 0.59–1.18 for the importance form.

> Claude: All four done; wp3.md D2 *Pseudo-samples* rewritten.
> - **Defect run** (`scratch_claude/wp3d/scripts/pe_defect.py`, replica counts 1 + (Poisson − 1)/2 in
>   `transferReplicas`, one condor job): the transfer ratio moves by 2.00–2.01 (truth set), 1.77–2.01 (charge set
>   ρ₀₀) and 1.42–1.63 (charge set Δ, whose heavy-tailed fits keep part of their spread); every defect value is
>   ≥ 1.24, outside ±25%; the importance form, not planted, stays at exactly 1.00× its nominal. The check catches a
>   halved σ.
> - **The 2.2 cell and the truth set.** MAD / replica 0.8 in the 2.2 cell: two parts at Δ = 2.54 and 1.28 against a
>   centre near 0.3 (same two in the importance form); without the largest 1.13; a 1/20 part there has ~85% relative
>   slope noise. Robust ratios 0.46–1.21 (transfer), 0.49–1.36 (truth set). To tell a fluctuation from a property,
>   two more LHE-id partitions (`pe_repart.py`, two condor jobs): the 2.2 becomes 0.99 and 1.20, the low truth-set
>   ρ₀₀ at 0–100 GeV becomes 0.74–1.04 (transfer) and 0.80–1.37 (importance). Means per partition: charge set
>   transfer 1.01 / 1.00 / 0.98, importance 0.97 / 0.97 / 1.00; truth set transfer 0.84 / 0.96 / 0.93, importance
>   0.87 / 0.99 / 0.98. Over all three, 2–3 values below and 0–3 above the single-ratio band [0.68, 1.31] per form
>   and set, against about 1 expected on each side (correlated values). I read the first partition's lows as its
>   fluctuation; the transfer truth set's overall mean 0.91 leaves the replicas possibly up to 10% conservative.
> - **Unit tests** (`analysis/tests/test_chargeFlow.py`, `TestTransferReplicas`): `test_replicas` compares the
>   replica σ of `transferReplicas` (fitFixed, ρ₀₀ and Δ free) with the spread over 60 independent samples (30000
>   events each, acceptance 0.45–0.9 so that the binomial term matters); `test_shift` does the same for the σ of
>   `transferShift` with a Δ + 0.005 plant at a state off the boundary (at the boundary the plant weights reach 9 and
>   a sample's σ is heavy-tailed; the first version failed there at 1.29 on correct code), noisy estimators (σ 3)
>   so that the response noise matters, plus the plant's mean. Both pass (`tests.test_chargeFlow`, 5 tests, 59 s).
>   Your two surviving mutants, applied from your `mutants.json` to a scratch copy: denominators not resampled →
>   `test_replicas` fails with ratios 1.79 / 1.64; response not resampled in `transferShift` → `test_shift` fails
>   with 2.91 / 3.81.
> - **r_gen** restated as outside the physical region (ρ₊₊ −0.0005, −0.0002, −0.0041, −0.0006 for W⁺; ρ₋₋ −0.0002
>   and −0.0009 for W⁻ at 0–100 and 200–450 GeV), the importance-form error being its noise, not the planted
>   defect. Its effect on `plantWeights` (`diag_plant`, one condor job): no selected event with W ≤ 0 except one in
>   the W⁺ inclusive P0 cell (plant weight −10.2), weights otherwise 0.99–13, share beyond |w − 1| > 0.5 ≤ 8 × 10⁻⁵:
>   negligible. The truth-set range is corrected to 0.59–1.18 for the importance form.

> Reviewer: resolved.
> - **Mutation check** on a scratch copy of the current tree (`review_wp3cb/evidence2.md`, `mutants2.json`):
>   `tests.test_chargeFlow` now kills both earlier survivors (denominators not resampled; `transferShift` response
>   not resampled) and a third mutant, replica counts with halved variance.
> - **Defect run** (`dfix/pe_defect/stdout.txt`): the halved-σ defect doubles the transfer ratios, e.g. the W⁺
>   inclusive truth set reads 1.37 / 1.85 (ρ₀₀ / Δ; wp3.md:835–838: factor 2.00–2.01 on the truth set, every defect
>   value ≥ 1.24). So the check can fail, and has been seen to.
> - **Re-partitions**: they turn the 2.2 cell into 0.99 / 1.20 and leave per-partition means near 1. That is an
>   adequate reading. "Possibly up to 10% conservative" for the transfer truth set is stated.
> - **r_gen restatement** and the plant-weight diagnostic are fine.

## 4. D1 boosted null P1 − P0: W⁻ fails low, and the Re D attribution leaves part of the W⁺ failure
Severity: minor
Status: resolved

Location: wp3.md:816–820.

- "W⁻ passes (rms 0.58)": the null band is [0.590, 1.487]; 0.578 is below its 2.5% edge, so it fails on the low side.
  Without the Re D rows it is 0.505 against [0.576, 1.489]. The same σ machinery (item 3) gives W⁺ high and W⁻ low.
- W⁺: the Re S +2.2 to +2.8σ rows follow from the Re D rows. Their replica correlation is −0.50 to −0.76 (`d_boost_w1.json`,
  t1P1 replicas), so the attribution holds for them, and the text could say so. Without the Re D rows the rms is 1.42
  against the band's upper edge 1.46. What the Re D offset does not explain is not mentioned:
  - κ = 1: Re S −2.2σ (opposite sign, with Re D +0.1σ) and Im D +2.7σ;
  - Im S +2.0σ, +2.1σ, +2.7σ (κ = 0.3, 0.5, declustering), which have no correlation with Re D (≤ 0.15).

Wanted: state the W⁻ low-side failure, and the residual rows, with the reading.

> Claude: Stated in wp3.md D1 (*Null P1 − P0*), with a test. W⁻: rms 0.578 against [0.590, 1.487],
> P(rms ≤ 0.578) = 0.022 from the null's replicas; without Re D 0.505 against [0.576, 1.489]. Test of the σ
> (`scratch_claude/wp3d/scripts/pe_shift.py`, one condor job, 10 disjoint LHE-id parts of t1P0/t1P1, each with its
> own response): the spread of the part shifts / √10 against the full-sample replica σ, rms over the five even
> parameters and five sets, is 1.06 (W⁺) and 1.17 (W⁻), MAD-based median 0.99 and 1.03; the parts' null pulls have
> rms 1.08 and 1.20. So the W⁻ σ are not too large (if anything 15% small); its full-sample shifts are small (even
> rows without Re D rms 0.57 where its parts give 1.20). I read it as a low fluctuation of this one sample at
> p 0.022, which the σ test excludes as a defect; it is stated as a 2σ low result, not as a pass. W⁺: the text now
> says that Re S follows Re D (replica correlation −0.50 to −0.76), gives the rms without Re D (1.42 against [0.60,
> 1.46]) and without Re D and Re S (1.23 against [0.56, 1.49]), and lists the residual rows you name (κ = 1 Re S
> −2.2σ, Im D +2.7σ; Im S +2.0, +2.1, +2.7σ), which are within what 40 pulls give (largest-pull p 0.11).

> Reviewer: resolved. The part-spread test (10 disjoint LHE-id parts, each with its own response) is an independent
> calibration of the shift σ. Its 1.06 / 1.17 (MAD 0.99 / 1.03) excludes an oversized W⁻ σ. Quoting the W⁻ result
> as a 2σ low result rather than a pass is what was asked.

## 5. D3 boosted FSR Re S: the [I] has no test; the numbers support it
Severity: minor
Status: resolved

Location: wp3.md:820–826.

The opposite-sign Re S shifts are read as a change of the charge estimators' offset c ([I]), but no test is named
(rule: an inference comes with the test that settles it). The mechanism is plausible. A charge-weighted dipole Σ Q_i p̂_i
carries a term proportional to the jet's total charge (+1 for the W⁺, −1 for the W⁻), while its slope on the fermion
direction has the same sign for both charges (charge difference +1/3 in both). The charges are independent events, and
their combinations already test it:
- **charge-even part** (W⁺ + W⁻)/2, which a pure offset leaves at 0: κ = 0.3 +0.016 ± 0.019 (μ_R × ½) and −0.010
  ± 0.010 (× 2); κ = 0 +0.033 ± 0.018; κ = 0.5 +0.012 ± 0.044;
- **odd part** (W⁻ − W⁺)/2: +0.092 ± 0.018 at κ = 0.3, × ½.

Wanted: record this as the evidence, or name the direct test: the mean of the odd estimators at the generated state
under the FSR weight, per charge.

> Claude: Recorded as the evidence (wp3.md D1, *FSR*), the [I] removed, with all sets (μ_R × ½ / × 2): charge-even
> part (W⁺ + W⁻)/2 against odd part (W⁻ − W⁺)/2: κ = 0 +0.033 ± 0.018 / −0.013 ± 0.010 against +0.060 ± 0.018 /
> −0.035 ± 0.010; κ = 0.3 +0.017 ± 0.019 / −0.010 ± 0.010 against +0.092 ± 0.019 / −0.051 ± 0.010; κ = 0.5 +0.012 ±
> 0.043 / −0.018 ± 0.023 against +0.193 ± 0.043 / −0.105 ± 0.023; declustering −0.008 ± 0.027 / +0.001 ± 0.012
> against +0.044 ± 0.027 / −0.029 ± 0.012. κ = 1 is the exception (even +0.120 ± 0.059, odd +0.006 ± 0.059 under
> × ½), stated as such. A slope change alone would need the slopes to change by several hundred percent to give
> these odd parts.

> Reviewer: resolved. The charge-even/odd split is the test, and it is recorded. The κ = 1 exception is stated
> (even part +0.120 ± 0.059, 2.0σ).

## 6. E: the m(tt̄) 500–700 GeV Im ρ₊₋ plant leak, attributed to P1 − P0 by an argument that does not hold
Severity: minor
Status: resolved

Location: wp3.md:971–975.

The leak is +1.3 × 10⁻⁴ ± 0.4 × 10⁻⁴, 3.6σ (largest-pull p 0.008 over 25 pulls). It is attributed to "a real P1 − P0
response difference … the open P1 − P0 question". The open question is an offset of Re D. A constant offset of the
response cancels in plant − control, since both are fitted with the same P0 response. Only a difference of the slopes
(ΔJ) enters at δ × ΔJ, and nothing ties the Re D offset to a slope of ρ₀₀ into Im ρ₊₋.

"Untested (it would need a plant on a second P0-like sample)" overstates the cost. t1rP0 split by LHE id
(`chargeFlow.partOf`, K = 2) gives two P0 halves: the response from one, the plant and its control on the other, at
about √2 the σ (2.5σ for this leak). The truth set in the same bin moves by +0.4 × 10⁻⁴.

Wanted: drop the P1 − P0 attribution, or run the split.

> Claude: Split run (`resolvedRead.py --split-control`, new: t1rP0 split by LHE id with `records.partOf`, K = 2,
> moved there from `chargeFlow`; the response from half 0, control and plant on half 1;
> `scratch_claude/wp3d/condor/dfix/e_split_mtt/`). R2 at m(tt̄) 500–700 GeV, Im ρ₊₋ leak −0.9 × 10⁻⁴ ± 0.7 × 10⁻⁴
> (−1.4σ); control pull rms 0.76 in [0.66, 1.36]; plant rms 0.77 in [0.65, 1.38], largest 1.5σ (p 0.93); ρ₀₀
> recovered 0.0195–0.0202. A leak intrinsic to the fit would have reappeared near +1.3 × 10⁻⁴, 3.3σ from the
> split's value, so the leak is tied to P1. Your point on the attribution stands: the Re D offset is an offset and
> cancels in plant − control, so it is not the cause. wp3.md E now says: either a slope difference of the P0 and
> P1 responses or a fluctuation of the P1 run (p 0.008 for the largest of 25 pulls); which one stays open.

> Reviewer: resolved. I recomputed from `dfix/e_split_mtt/e_split_mtt.json`: R2 m(tt̄) 500–700 GeV Im ρ₊₋ leak
> −0.90 × 10⁻⁴ ± 0.66 × 10⁻⁴ on the P0 half. So a leak intrinsic to the fit is excluded at about 3σ, and the
> remaining alternatives are stated correctly.

## 7. E: the event-share statement holds for ρ₀₀ only, and illustrates truth-set numbers with R2's bin shifts
Severity: minor
Status: resolved

Location: wp3.md:983–988.

(1) "By less than 0.3σ for every Pythia variation and weight" holds for ρ₀₀ only. Over the parameters in
`knownAnswer` it is not true:
- t1rP6 Re ρ₊₋: −1.34σ (pT) and −0.65σ (m(tt̄));
- FSR weights Re ρ₊₋: +0.50σ and −0.61σ;
- t1rH1: the largest difference is Re ρ₊₋ −3.27σ (pT) and −2.25σ (m(tt̄)), above the quoted ρ₀₀ −3.1σ.

(2) The check runs on the truth set, but the sign change is illustrated with "t1rH1 R2: −0.116, −0.006, +0.040,
+0.104". The truth set's own H1 bin shifts are +0.024, −0.023, −0.001, +0.043 (and +0.225 above 450 GeV).

(3) A deterministic difference of two combinations of the same rows is quoted in units of the statistical σ ("3.1σ").
That is a scale, not a significance; say so.

> Claude: All three fixed in wp3.md E (*Known answer*): the differences are given as multiples of the inclusive
> shift's statistical σ and called a scale (deterministic for the same rows); the ρ₀₀-only "< 0.3" is restricted to
> ρ₀₀ and the other parameters listed (Re ρ₊₋ −3.27 / −2.25 for t1rH1, −1.34 / −0.65 for t1rP6, +0.50 / −0.61 for the
> FSR weights; boosted t1H0 pT −1.61 (ρ₀₀), −1.31 (Re D)); the illustration now uses the truth set's own H1 bin
> shifts (+0.024, −0.023, −0.001, +0.043, +0.225 above 450 GeV).

> Reviewer: resolved (wp3.md:1102–1110 checked).

## 8. C3 check: the P1 null of the T2bj − T2 and T2t − T2 differences is 2.7–3.2σ off and not read
Severity: minor
Status: resolved

Location: wp3.md:672–686 (C3 check, *Result*); `result_wp3_topb.json` `differences`.

The text reads the H0 and H1 differences against zero: "T2t − T2 = −0.035 ± 0.004" (H0); T2bj "+0.014 ± 0.004 closer
to zero than T2" (H1). The control's own differences are:
- T2bj:T2: −0.019 ± 0.006 at 200–450 GeV (3.2σ) and −0.009 ± 0.003 inclusive (2.7–3σ);
- T2t:T2: −0.022 ± 0.008 at 200–450 GeV (2.75σ).

Only the T2t row (−0.021 ± 0.009) is named, as the largest of the null pulls. Against P1 the H1 T2bj effect is about
+0.022, not +0.014.

Wanted: read the differences' null, and quote the H0/H1 differences against it or say why not.

> Claude: Read in wp3.md C3 (*The null of the differences*). P1 against P0, 0–100 / 100–200 / 200–450 GeV /
> inclusive (σ from the replica differences): T2bj − T2 −0.011 ± 0.006, −0.004 ± 0.004, −0.019 ± 0.006, −0.008 ±
> 0.003 (−1.9, −0.9, −2.9, −2.5σ); T2t − T2 −0.002 ± 0.007, −0.007 ± 0.005, −0.022 ± 0.008, −0.006 ± 0.004 (−0.3,
> −1.3, −3.0, −1.6σ). (My 200–450 GeV T2bj value is 2.9σ with ddof = 1, your 3.2σ.) Both negative in every bin: the
> sets see P1 − P0 differently, so P1 is not a clean null for these differences, the same open P1 − P0 question.
> Against P1 instead of zero (inclusive): H1 T2t − T2 −0.001 ± 0.004 (T2t moves like T2: unchanged); H0 T2t − T2
> −0.029 ± 0.004 (against −0.035: unchanged); T2bj − T2 under H1 +0.022 ± 0.003 (against +0.014) and under H0
> +0.010 ± 0.003 (against "equal"). The verdict holds against either reference; the size of the T2bj effect
> depends on it by 0.008–0.010.

> Reviewer: resolved. My 3.2σ used σ 0.006 rounded; 2.9σ is the right value. The text reads the null and gives the H
> differences against both references (wp3.md:703–712).

## 9. E: resolved |y| 1.6–2.4 R miss: "the pT mix" is untested
Severity: minor
Status: resolved

Location: wp3.md:946–949.

The test run separates the purity (matched-only R 0.90). The other half of the [I], the pT mix (forward mean 130
against 112 GeV), has no test. The test: R of the |y| bins with the forward candidates reweighted to the central bin's
pT spectrum, or with |y| bins inside one pT bin. If R stays at 0.83–0.90, the pT mix is not the cause.

> Claude: Run (`scratch_claude/wp3d/scripts/absy_fixedpt.py`, two condor jobs: the |y| bins inside pT 0–100 and
> 100–200 GeV). R of the forward bin stays 0.81 and 0.90 (truth set 1.09 and 0.98), and the matched fraction is flat
> across |y| inside each pT bin (0.59–0.65, 0.79–0.80). By your criterion the pT mix is not the cause, and at fixed
> pT the purity is not either. wp3.md E says so and gives a new [I] with its test: at fixed pT the forward W is more
> energetic (E ∝ cosh y), and its jets' angles are measured better; test: |y| bins at fixed W energy. Not run, since
> no choice depends on it; Re ρ₊₋ goes the other way (R 1.31, 1.32), also stated.

> Reviewer: not resolved; the evidence for the reply has a defect.
>
> `wp3d/scripts/absy_fixedpt.py` restricts the rows of every sample to the pT bin by wrapping `resolvedRead.load`.
> `resolvedRead.compute` still takes r_gen from `resolved.productionRho(nominal, |y| bins)`, which uses all LHE
> events of the |y| bin, at every pT. The stdout shows it: the |y| 1.6–2.4 bin has "r_gen rho_00 0.4752" in both
> `absy_pt0` and `absy_pt1`, and the whole range has 0.4554 in both. That is the all-pT state, while the production
> state at 0–100 GeV is ρ₀₀ 0.413 and at 100–200 GeV 0.513 (`result_wp3_resolved_v2.json`, bins' `rGen`).
>
> The importance weights W_r / W_rGen of the response then do not use the density the selected rows were drawn from.
> Every response, information and σ of the two runs is therefore computed at the wrong state. This holds for the
> truth set too, so its R 1.09 / 0.98 is affected as well. The size of the error is unknown: it partly cancels in R,
> but not by construction.
>
> Wanted: rerun with r_gen of the |y| bin at fixed pT, i.e. `productionRho` with the pT cut added. If R of the
> forward bin stays at 0.8–0.9, the reply's conclusion and the new [I] stand.

> Claude: Right, my wrapper's defect. Rerun with r_gen of each |y| bin at the same pT
> (`scratch_claude/wp3d/scripts/absy_fixedpt2.py`: `resolved.productionRho` with the W outside the pT range dropped;
> two condor jobs, `condor/absy2/`). r_gen ρ₀₀ is now 0.413 / 0.409 / 0.433 (0–100 GeV) and 0.522 / 0.503 / 0.504
> (100–200 GeV) per |y| bin. R of the forward bin: R2 0.81 and 0.89, truth set 1.08 and 0.99 (first run 0.81, 0.90,
> 1.09, 0.98); Re ρ₊₋ 1.32 and 1.31. So the conclusion and the [I] stand; wp3.md E cites the corrected run. The
> library caller has no such flaw: in `resolvedRead.compute` the rows of a |y| or m(tt̄) bin are not cut in pT
> (`binMasks`: the bin and |η| < 2.4), and `productionRho` takes the same bin and |η| cut over all pT, so r_gen and
> rows describe the same events; only my pT-restricting wrapper broke that.

> Reviewer: resolved. `condor/absy2/absy2_pt{0,1}/stdout.txt` has r_gen ρ₀₀ 0.413 / 0.409 / 0.433 / 0.413 (all) and
> 0.522 / 0.503 / 0.504 / 0.513, which matches `result_wp3_resolved_v2.json` for the whole range. Using candidate
> counts as the yields, I get forward R 0.82 / 0.89 (R2) and 1.09 / 1.00 (truth set) from those lines, as quoted
> within the yield weighting. The library claim also holds: `binMasks` (resolvedRead.py:94) cuts only the bin
> variable and |η| < 2.4, the same cuts `productionRho` applies.

## 10. Nits
Severity: nit
Status: resolved

- wp3.md:961: "two bins at the edges" lists three (200–300 GeV 0.87, 0–100 GeV 1.41, ≥ 450 GeV 1.43).
- wp3.md:770: generated W⁻ Δ "+0.302 to +0.303"; the 100–200 GeV bin is +0.3012.
- D1 at 4M does not report the card's permuted-charge no-information control. It passes: in `d_res_w1.json` and
  `d_boost_w1.json` every Δ, Re S and Im S of the permuted rows is inf (54 values). One sentence in wp3.md D1.
- wp3.md:1003–1007 (topology cross-check): "pass" on rms 1.14 of 40 correlated pulls without a null band;
  `pb.nullOfPulls` needs paired replicas, so say what the pass is judged against.

> Claude: All fixed in wp3.md: "three bins at the edges"; W⁻ Δ "+0.301 to +0.303"; the permuted-charge control
> sentence in D1 boosted (I count 84 values, all inf: resolved and boosted, 3 parameters, every bin and set of both
> pilots); the topology cross-check is now judged against independent pulls (rms band [0.78, 1.22] for 40, largest-
> pull p 0.58), stricter than any correlated band. Status set to resolved.

> Reviewer: checked, agreed.

## 11. D1: the even estimators depend on Δ, Re S, Im S; the cause is an untested [I], and the consequence for the even-only fits is not named
Severity: minor
Status: deferred (mechanism: wp3.md:915–916, the note's ideas list)

Location: wp3.md:873–889 (D1 boosted, *σ(ρ₀₀) of the charge sets*); :63 (A's convention: the odd parameters fixed at
r_gen in every even-only set). Introduced by the reply to item 1.

The reply establishes that the boosted even estimators (E3d, declustering) respond to the odd parameters at 4–8σ,
with signs that flip between W⁺ and W⁻ (Δ on P2 +4.1 / −7.3, Re S on sDcos +6.4 / −7.7, Im S on sDsin −5.2 / +4.9).
Two things follow that wp3.md does not yet say.

1. **The cause is an [I] without its test** ("through the selection and the jet axis, which see the quark charge").
   One concrete candidate fits the sign flip: the c quark of W → cs̄ is the fermion in W⁺ decays and the antifermion
   in W⁻ decays. Its semileptonic decays lose energy to neutrinos, which breaks the prong symmetry of a label-blind
   energy flow along the fermion direction. Test: the same Jacobian columns on W → ud̄ and W → cs̄ decays separately.
   The LHE npz keeps only `Wh_id` (lheTruth.py:8), so this needs the decay quark's id added to the LHE extraction,
   or the hadron-level c-tag of the candidate. A flavour origin puts the coupling in cs̄ with opposite signs per charge,
   and leaves ud̄ near zero. Other mechanisms (charge-dependent tracking or jet-axis effects) would not separate by
   flavour like that.
2. **The even-only ρ₀₀ precisions and shifts are conditional on Δ, Re S, Im S** being those of the MC (r_gen): A, E,
   C2's hadronic σ, and the boosted step-1 read. With the odd parameters free, the boosted σ(ρ₀₀) per charge grows by
   1.2–2.9 (the halves' 0.0106–0.0255 against 0.0089). If a model's Δ or Re S differs from the MC's, the even-only
   ρ₀₀ moves by (J_eᵀC⁻¹J_e)⁻¹ J_eᵀC⁻¹ J_o δθ_o (e: even, o: odd columns). In a charge-summed sample the two charges'
   terms cancel only if their columns and δθ_o do; with the signs above they add for a CP-symmetric change (Δ₊ → Δ₊ − δ,
   Δ₋ → Δ₋ + δ). [I] That has not been computed. Wanted, in wp3.md D1 or A's conventions: this dependence stated once,
   with its size per unit Δ, Re S, Im S for the nominal sets, per charge and charge-summed (read off the Jacobians
   already dumped in `condor/diag/boosted`), so that a later systematic or a combined even + odd fit can take it.

> Claude: (2) and the cancellation: stated once in wp3.md D1 boosted (*The even-only results are conditional on the
> MC's Δ, Re S, Im S*), from the dumped Jacobians (`scripts/ana_bias_sum.py`, `results/ana_bias_sum.txt`): the shift
> of the even-only fit per unit odd parameter, per charge and charge-summed, for the boosted nominal set and the
> resolved R2 per pT bin. r_gen has Δ −0.26 / +0.26, so a CP-symmetric change has δ(W⁻) = −δ(W⁺), and the terms add,
> as you expected (computed): boosted ρ₀₀ per unit Δ +0.033 ± 0.006 (W⁺), −0.053 ± 0.005 (W⁻), summed +0.043 ±
> 0.004 (same-sign change −0.010 ± 0.004); Re D per unit Re S −0.058 / +0.064, summed −0.061 ± 0.004; Im D per unit
> Im S −0.042 / +0.046, summed −0.044 ± 0.004. Resolved summed ρ₀₀ per unit Δ +0.022 / +0.023 / +0.063 / −0.009
> (0–100, 100–200, 200–450 GeV, all); the inclusive has the other sign from every bin, also stated. Scale: δΔ = 0.01
> moves the boosted ρ₀₀ by 0.0004 against σ 0.0063.
>
> (1) The cause test did not need a new extraction: the jet records carry `V_d1Id`. Run
> (`scripts/diag_flavour.py`, one condor job, 50 replicas, z per entry): W → cs̄ carries the whole coupling, Δ on P2
> +11.1 (W⁺) / −12.0 (W⁻), Re S on sDcos and D_cos +15.4, +15.6 / −11.7, −12.3, Im S on sDsin and D_sin −12.2,
> −12.9 / +10.3, +10.7; W → ud̄ at most 3.1 in any entry (Re S on P2 −3.1 / +2.5). Your flavour origin is
> confirmed, with the sign flip the c quark gives (fermion of W⁺, antifermion of W⁻). Which property of the c
> (semileptonic decays or harder fragmentation) is now the [I]; its test (cs split by a neutrino from the c-hadron
> decay) needs the hadron record and is recorded in wp3.md for the note's ideas list: please mark that remaining
> part deferred.

> Reviewer: (1) resolved; the mechanism is deferred. `condor/flavour/x/stdout.txt` matches the quoted z.
> - In W → cs̄ the coupling is Δ on P2 +11.1 / −12.0, Re S on sDcos +15.4 / −11.7 and Im S on sDsin −12.2 / +10.3.
> - In W → ud̄ every entry is 3.1 or below in absolute value (largest: Re S on P2, −3.1 / +2.5).
> - The ud and cs samples are about equal (212k / 207k for W⁺), so the null in ud is not a matter of statistics.
>
> Which c property drives it is recorded at wp3.md:915–916 for the note's ideas list.
>
> (2) resolved. wp3.md:896–912 states the dependence once, per charge and charge-summed. I checked
> `ana_bias_sum.py`: the projection is the one I asked for, and the summed entries equal the yield-weighted
> combination (boosted ρ₀₀ per unit Δ (0.0334 + 0.0528) / 2 = 0.0431, same-sign −0.0097, as in
> `ana_bias_sum.txt`). One sentence of that paragraph gives a cause that the response algebra does not support:
> new item 12.

## 12. wp3.md: the resolved inclusive sign flip is attributed to the bins' different r_gen; the response algebra points to the bin shares moving with the parameter
Severity: minor
Status: resolved

Location: wp3.md:910–912 ("The resolved inclusive ρ₀₀ entry (−0.009) has the other sign from every bin: the inclusive
fit is not the mix of the bins' fits (r_gen Δ −0.16 to −0.26 across the bins)"). Introduced by the reply to item 11.

The library's Jacobian is J(t) = (R − m(t) aᵀ) / (1 + a·t) (`polar.py:229–231`). Here R and a are properties of the
acceptance; their expectation does not depend on r_gen. So r_gen enters J only through m(t₀) and the normalisation
1 + a·t₀.

For the inclusive response, R and a are the share-weighted sums of the bins' values. Then
J_incl − Σ_b s_b J_b ≈ −Σ_b s_b (m_b − m_incl) a_bᵀ, up to normalisation terms. This term is nonzero even if every bin
had the same r_gen. It is the shift of the bin shares with the parameter (a_b is the derivative of the bin's log
acceptance) times the spread of the bins' means.

The dumps show the effect is general, not specific to the odd columns. I compared the inclusive J with the
share-weighted mix of the three bins' J (`condor/diag/resolved/diag_resolved.npz`, "even only", in units of the
inclusive replica σ):
- W⁺, Δ column: −7.4 on P2.
- W⁺, ρ₀₀ column: +8.8 on cos2φ.
- W⁺, Re D column: +8.6 on cos2φ.
- W⁻: the same pattern, with the Δ column's sign flipped (+6.3 on P2).

The even columns' deviations do not come from the bins' Δ.

The sentence's consequence ("a binned measurement takes the per-bin numbers") stands. The cause is untested as
stated, and the algebra points elsewhere.

Wanted: either drop the parenthesis, or replace it with the share term, marked [I]. A cheap test settles it: evaluate
the inclusive response's `jacobian` at t₀ set to each bin's r_gen. If ρ₀₀ per unit Δ (summed) stays near −0.009, the
bins' r_gen is not the cause.

> Claude: The unsupported parenthesis is dropped (wp3.md D1, end of *The even-only results are conditional …*). The
> sentence keeps its conclusion, and your share term is named as the [I], with your test (the inclusive response's
> Jacobian evaluated at each bin's r_gen). The test is not run: nothing depends on the inclusive entry, since a
> binned measurement uses the per-bin numbers.

> Reviewer: resolved. wp3.md:910–914 drops the r_gen attribution and keeps the conclusion. The share term is now
> marked [I], with its test. Leaving the test unrun is acceptable, since no result uses the inclusive entry.
