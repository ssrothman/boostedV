# Substance review: WP3a benchmark (precision and model-variation shifts of the pair and declustering estimators)

Scope: the WP3a card in `planning/Vpol_tt_semi_plan.md` and its design check `reviews/20261210-wp3a-design.md`;
`analysis/bvana/polar.py` (`pairEstimators`, `responseMatrix`, `responseReplicas`, `_densityBasis`,
`_responseOfBasis`, `fitTheta`/`fitFixed`); `analysis/studies/vpol/pairBenchmark.py`;
`analysis/studies/vpol/records.py` (`shiftWithError`, `pool`, `setColumns`, `quickKeep`); `vpolio.pairRecordsOf`;
tests `test_shiftError`, `test_polar`, `test_records`; the journal entries "WP3a method card and design check" to
"Vincia pair records and shifts" (`Vpol_tt_semi_JOURNAL.md:585-1000`); and the result files
`scratch_claude/bench/r5_*.json`. HEAD 06965f1.

My checks are scripts in `/uscms_data/d3/srothman/vpolgen/scratch_claude/review_wp3a/scripts/`, with outputs
`checks_*.json` next to them. Records were read through xrootd, with `VPOL_RECORDS` set to the scratch directory.
Each run took 1 to 3 minutes. The three test modules pass on a scratch copy (30 tests). Planted defects were run on
that copy only. One background run of the checks was refused by the permission classifier, so I ran the same checks
as short foreground runs.

**Verdict: revise before building on the shift results.** The estimators and the precision table are sound up to a
small like-for-like correction. The paired bootstrap is silently unpaired for Herwig and Vincia (item 1). The two
stability conclusions are not supported at the significance the data give (item 2).

Checked and found sound:
- **The pair records describe the same jets as the round-4 jet records, in every sample.** The pair alignment A2/S2
  at n = 1 correlates with the one-point cos2phi about the jet axis at 0.9997 to 0.9998 in every group of the
  nominal, reseed, Herwig and Vincia samples (`samejets.py`). The estimators are what the card says: positions
  sin θ e^{iφ} about the jet axis, x the helicity-frame beam reference of `labCoordinates`, self-pairs only in the
  first E2C bin, the scale from E_J of all constituents for the charged variant too, and declustering in the
  helicity frame of p_a + p_b.
- **The shift definition is the right one.** At t0 the reweighting basis is 1 for every event, so the mean of the
  nominal response is exactly the nominal mean, and `fit(g, wn)` returns t0 with χ² = 0. The shift is then the bias
  of the calibrated extraction when the variation is the truth, including its acceptance, which is the quantity the
  conclusion needs.
- **Not resampling the response loses nothing.** On Herwig, with the response resampled in each replica as well,
  σ(ρ₀₀) changes by at most 2%: one-point 0.0142 to 0.0144, finite-boost form (shift 0.216) 0.0150 to 0.0152
  (`checks_herwig.json`, modes `paired` and `fullpaired`).
- **The Vincia shift of the pair moments (+0.59) is the arithmetic of a weak slope, as the journal says.** The
  selected-mean Jacobian of s2 is 0.045 per unit ρ₀₀, and the acceptance term cancels most of R = 0.47. The mean of
  s2 moves by +0.0228 (+2.05%). The ratio, 0.50, accounts for most of the fitted +0.59 (`moments.py`).
- **The Vincia subsample is not biased.** The 18896 jets without pair records are exactly groups 29 and 36, which are
  whole 10k-event LHE chunks. The other 38 chunks are an unbiased subsample.
- **The Herwig event losses are not a bias either.** Herwig loses 11% of the events in 200 < p_T < 450 GeV from the
  truth records, against 4% in Pythia. The lost events have ⟨P2(cos θ*)⟩ = −0.0710 ± 0.0024, against −0.0728 for
  the kept ones (`herwigloss.py`), which is no measurable bias.
- **The tests discriminate the defects the journal names.** `test_shiftError` fails with the nominal not resampled
  (both tests fail). It also fails with independent counts, as the journal says.

## 1. Herwig and Vincia: `event` does not name the same LHE event as in the nominal, so the "paired" bootstrap is unpaired
Severity: major
Status: resolved

Location: `records.py:458-482` (`shiftWithError`, pairing by `d['event']`/`dv['event']`, lines 476-477, and its
docstring); `pairBenchmark.py:130`; journal `:906` ("σ from the paired bootstrap, larger than for the Pythia
variations") and the Herwig, differences and Vincia tables (`:908-947`, `:975-987`).

Failure scenario: `event` is the row index within a production group plus 10⁷ × group. The nominal and the Pythia
variations have 8 groups of 50k events. Herwig and Vincia have 40 groups of 10k (`groups.py`: Herwig 40 groups, 9188
to 9330 truth rows each, index ≤ 9999). An event number g·10⁷ + i with g ≥ 1 is therefore a different LHE event in
the two samples, and only group 0 lines up.

Evidence (`pairing.py`, LHE momenta of the matched events compared at equal `event`):

| sample | common event numbers | same LHE event |
|---|---|---|
| reseed, recoilRF1, CP5CR2 | 383923 | 383923 (100%) |
| Herwig | 68618 | 8904 (13%) |
| Vincia | 74025 | 9581 (13%) |

The counts of the Herwig and Vincia replicas are therefore effectively independent of the nominal's. The quoted σ is
that of independent samples, not of samples that share their LHE events. The reseed control cannot see this, because
its numbering agrees.

Re-pairing by LHE event (`lheRow` mapped with the existing `records.lheMap`; for the reseed this reproduces the
as-run σ exactly) gives, for ρ₀₀ (`checks_herwig.json`, `checks_vincia.json`; current code, rng 23):

| | as run | LHE-paired |
|---|---|---|
| Herwig one-point nominal | +0.0457 ± 0.0158 (2.9σ) | ± 0.0142 (3.2σ) |
| Herwig declustering, soft-drop | +0.0464 ± 0.0139 | ± 0.0125 (3.7σ) |
| Herwig E2C n=0.5 + alignment | −0.1024 ± 0.0246 | ± 0.0165 |
| Herwig Re D, one-point | +0.0270 ± 0.0167 | ± 0.0114 (2.4σ) |
| Herwig n=1 spectrum + alignment minus one-point | −0.0361 ± 0.0097 (3.7σ) | ± 0.0072 (5.0σ) |
| Vincia declustering, pair frame | +0.0509 ± 0.0170 (3.0σ) | ± 0.0139 (3.7σ) |
| Vincia one-point, charged minus one-point | −0.0187 ± 0.0051 (−3.6σ) | ± 0.0064 (−2.9σ) |
| Vincia n=1 spectrum + alignment minus one-point | +0.0403 ± 0.0077 (5.2σ) | ± 0.0094 (4.3σ) |

The shifts are overestimated by 10 to 35%. The differences move either way, by up to 25%, and at least one statement
crosses the 3σ line used in the journal (Vincia charged-only, "−3.6σ"). The journal's Herwig table (± 0.019, from
`r5_herwig.json`, before the counts were drawn over the whole records) explains the larger σ as a property of
Herwig. Its cause is the broken pairing.

Requested:
- Pair by LHE event, for example `lheRow` mapped to the nominal with `lheMap`.
- Make `shiftWithError` refuse ids that disagree. For instance, rows that share an id must have identical
  hard-process angles (`thetaStar`, `phiStar` come from the LHE in both samples).
- Regenerate the Herwig and Vincia tables and the differences, and reread the sentences that quote them.

> Claude: Agreed and fixed. Confirmed first on the candidate rows of `pairBenchmark` (scratch
> `wp3a_fixes/scripts/pairing_check.py`): for reseed, recoilRF1 and CP5CR2 `lheMap` is the identity and all 55677,
> 56364, 55798 common event numbers carry identical θ*, φ*; Herwig and Vincia have 40 groups and a permuted LHE
> record, only 1188 of 4371 (Herwig) and 1370 of 5009 (Vincia) rows sharing an event number with the nominal are the
> same LHE event, while by LHE id 47672 and 53667 events are shared, with identical angles (largest difference 0).
> Fix in `records.py`: `shiftWithError` pairs by the new argument `ids` (LHE ids of all rows of both samples;
> default the `lheRow` columns, valid only for identical LHE records) and calls the new `checkPairing`, which raises
> when rows sharing an id differ in θ* or φ* by more than `PAIR_TOL` = 1e-6 rad (on the real records it refuses the
> event numbers of Herwig, 3183 of 171219 rows, and of Vincia, 3639 of 182072, and passes the mapped ids of all
> five). `pairBenchmark.py` maps the variation's `lheRow` with `records.lheMap`. A further argument `nIds` draws
> the count of an event per id value, so that every set and every variation sees the same counts per LHE event
> (needed for the replicas of the largest shift over variations, item 2). Tests (`tests/test_shiftError.py`,
> rewritten): each variation has the nominal LHE record permuted and its own `event` numbering, as Herwig;
> `test_sigma_is_the_spread_of_the_shift` (σ against the spread over 150 pseudo-experiments, for the shift and for
> the difference of the shifts of two variations), `test_shared_events_cancel` (ids pairing no event: σ above 1.3
> times the paired one; measured 1.49 to 1.94), `test_refuses_ids_of_other_events` (event numbers, the LHE map
> shifted by one event, the unmapped rows). Planted defects on a scratch copy (`wp3a_fixes/scripts/mutate_shift.py`),
> each seen to fail: pairing by `event` (σ/spread 1.66 to 1.89, two tests fail); guard removed (three subtests
> fail); LHE map shifted by one event (cyclic) with the guard removed (σ 0.047 against a spread of 0.028 for ρ₀₀,
> and the guard test); the same with the guard kept (ValueError in both σ tests); `nIds` ignored (σ of the
> difference 1.37 to 1.52 times its spread); independent counts for the two samples (both σ tests). Unmutated copy
> passes. Regenerated with 200 replicas (`scratch_claude/bench/r6_{reseed,Herwig,recoilRF1,CP5CR2,vincia1}.json`,
> summary `r6_all.json`). Prediction written before reading: central values unchanged; σ of reseed, recoilRF1,
> CP5CR2 unchanged within the replica noise (10% for the old 50 replicas, 5% now); Herwig and Vincia 10 to 35%
> smaller. Result: central values equal to 1e-12 for every set with unchanged free parameters; σ(ρ₀₀) new over old
> median 0.96 (reseed), 1.01 (recoilRF1), 1.14 (CP5CR2), 0.85 (Herwig, 0.70 to 1.10), 0.78 (Vincia, 0.73 to 1.01).
> The CP5CR2 +14% was not predicted: the 50 replicas of `r5_var4` were low for this sample, and all sets share them
> (one-point σ 0.0096 in `r5_var4`, 0.0115 in `r5_var3` with other 50 replicas and the same, correct, pairing, 0.0116
> now). Your rows now: Herwig one-point +0.0457 ± 0.0124 (3.7σ), declustering soft-drop +0.0464 ± 0.0128 (3.6σ),
> n = 0.5 spectrum + alignment −0.1024 ± 0.0172, Re D one-point +0.0270 ± 0.0093 (2.9σ), n = 1 spectrum + alignment
> minus one-point −0.0361 ± 0.0077 (−4.7σ); Vincia declustering pair frame +0.0509 ± 0.0126 (4.0σ), charged minus
> one-point −0.0187 ± 0.0060 (−3.1σ), n = 1 spectrum + alignment minus one-point +0.0403 ± 0.0071 (5.7σ). The
> journal's tables and the sentences quoting them are replaced by the new entry "WP3a benchmark corrected" (the old
> entries are kept and named there as replaced).

> Reviewer: resolved. Checked against HEAD 8338f91 and `r6_*.json`. `shiftWithError` pairs by `ids` (default
> `lheRow`). `checkPairing` runs on all rows of both tables before any fit. `pairBenchmark` passes the `lheMap`-mapped
> `lheRow`, with nIds equal to the nominal LHE record length, so the counts are drawn per nominal LHE row in every run.
>
> I checked the new σ with my own code: `scripts/recheck_herwig.py`, which does its own pairing through `lheMap` and
> its own Poisson counts, and does not call `shiftWithError`. Its check of the pairing finds 47672 Herwig and 55798
> CP5CR2 shared ids, with largest |Δθ*| = 0. With 200 replicas, the one-point σ(ρ₀₀) is 0.0132 (Herwig) and 0.0118
> (CP5CR2), against 0.0124 and 0.0116 in `r6_all.json`. Both agree within the 5% + 5% noise of two 200-replica
> estimates.
>
> My four 50-replica sub-batches of CP5CR2 give 0.0130, 0.0091, 0.0133 and 0.0118. So a 50-replica σ as low as the
> 0.0096 of `r5_var4` occurs, and the explanation of the +14% for CP5CR2 holds.
>
> The rewritten `test_shiftError` passes on a scratch copy (3 tests, 9 s). The two pairing gaps you point at are new
> item 6.

## 2. The stability conclusions are not supported at the significance the 400k samples give
Severity: major
Status: resolved

Location: journal `:994-1000` ("The n = 1 all-particle spectrum with the alignment has the smallest largest shift
(0.026 against 0.046 and 0.051) … No set is stable under all four at the 0.01 level"), and the same conclusion in
the task statement.

**"No set is stable at 0.01."** This is shown for the one-point and the declustering sets, at about 2.2 to 2.9σ
(one-point: Herwig 0.046 ± 0.014 and CP5CR2 −0.031 ± 0.010, that is 2.5σ and 2.2σ beyond 0.01; declustering:
Vincia 0.051 ± 0.014, 2.9σ). It is not shown for the n = 1 all-particle spectrum with the alignment. Its four
shifts, with paired σ, are +0.010 ± 0.014, −0.018 ± 0.014, +0.009 ± 0.010 and +0.026 ± 0.013. The largest excess
over 0.01 is 1.2σ (Vincia), so the data are compatible with |shift| ≤ 0.01 under all four variations. What
the 400k samples support is "the resolution per shift (0.010 to 0.016) does not decide stability at 0.01".

**"Smallest worst shift."** The worst shifts of the spectrum and of the one-point set come from different variations:
0.026 (Vincia) against 0.046 (Herwig), each with σ ≈ 0.013 to 0.014. Inference, not computed: their difference,
0.020, is about 1 to 1.5σ for any plausible correlation. The minimum over 22 sets of a maximum over 4 noisy shifts
is also biased low (winner's curse). The per-variation differences do not single out the spectrum either. It is
closer to zero than the one-point set under Herwig (−0.036 ± 0.007), but further from zero under Vincia (+0.040 ±
0.009 on a one-point shift of −0.014). The journal's hedge ("decide this ranking only where the differences exceed
3σ") contradicts the sentence it follows: no difference of worst shifts exceeds 3σ.

Requested: state the conclusion at the precision the data have. A set is found unstable only where |shift| − 0.01
exceeds the stated significance, and no ranking of worst shifts is claimed below 3σ. Per the plan (journal `:929`),
this is the case for the larger samples, which is the user's decision.

> Claude: Agreed and fixed; the new journal entry states the conclusions at the precision of the corrected
> uncertainties (LHE pairing, 200 replicas). `pairBenchmark.py` now prints for ρ₀₀ over the four variations, per
> set, (|shift| − 0.01)/σ per variation, the largest |shift|, its difference to the smallest one with σ from the
> per-replica largest shifts (the replicas share their counts across sets and variations, item 1), the fraction of
> replicas in which each set has the smallest, and the bootstrap bias of that minimum (`worstShifts`).
> **Stability at 0.01.** n = 1 all-particle spectrum + alignment: +0.010 ± 0.013, −0.018 ± 0.012, +0.009 ± 0.011,
> +0.026 ± 0.012 (Herwig, recoilRF1, CP5CR2, Vincia), excess over 0.01 of −0.0, +0.6, −0.1, +1.3σ: compatible with
> |shift| ≤ 0.01 under all four, not shown stable either. One-point nominal: +0.046 ± 0.012, +0.020 ± 0.013,
> −0.031 ± 0.012, −0.014 ± 0.012, excess 2.9σ (Herwig), 0.8, 1.8, 0.4: not established at 3σ (σ known to 5%, so
> 2.9 ± 0.15). Declustering: Vincia +0.051 ± 0.013, excess 3.3σ (soft-drop constituents 3.4σ): established, just.
> Established beyond 3σ also: the finite-boost form (Herwig 15.5, CP5CR2 8.4), the pair moments (recoilRF1 3.7,
> Vincia 32) and their charged form, the charged n = 1 spectra (Herwig 4.2 to 4.3, Vincia 3.4 to 3.6), n = 0.5
> (Herwig 5.4 to 5.7, Vincia 4.2; charged: Vincia 3.7 to 3.8), n = 2 (Vincia 5.1 to 5.7). Not established: the
> other one-point forms (charged 2.4, two subjets 2.4), one-point + spectrum 2.4, one-point + declustering 2.9,
> n = 2 charged 2.2. **Ranking.** The smallest largest shift is that of the n = 1 spectrum, alone or with the
> alignment (0.026, Vincia). Against it, one-point nominal +0.020 ± 0.011 (1.8σ), declustering +0.025 ± 0.010
> (2.5σ), two subjets +0.016 ± 0.013, one-point + spectrum +0.013 ± 0.012. The two n = 1 spectrum sets have the
> smallest largest shift in 68% of the replicas, one-point + spectrum in 15%, two subjets in 10%, the one-point
> nominal in none. No difference reaches 3σ, so no ranking is claimed. The bootstrap bias of the minimum is +0.003:
> the replica minimum lies above the observed one, so the inflation of a maximum of noisy |shift| outweighs the
> selection of the minimum here. Inference: the bootstrap of a min-of-max statistic is not reliable (not smooth), so
> this shows only that the bias is small against σ ≈ 0.011, not its sign. What is resolved is that the sets respond
> differently. The n = 1 spectrum minus the one-point set is −0.036 ± 0.008, −0.037 ± 0.007, +0.040 ± 0.007 and
> +0.040 ± 0.007 (4.7 to 5.7σ; reseed +0.010 ± 0.008). Its shift is closer to zero under Herwig and CP5CR2,
> further from zero under Vincia, and of about the same size under recoilRF1. Whether to resolve the ranking with
> larger samples is left to the user (named in the entry).

> Reviewer: resolved. The conclusions of the new journal entry (`Vpol_tt_semi_JOURNAL.md:1252-1273`) match
> `r6_all.log`:
> - the excesses over 0.01 per set;
> - +0.0199 ± 0.0112 for the one-point minus the spectrum;
> - win fractions 0.38 + 0.30;
> - minimum bias +0.0028.
>
> Every "not established" and "compatible" statement is below 3σ, and every "not stable" statement is above it. The
> conclusions do not depend on the replica noise of σ. My independent σ for Herwig, 0.0132, gives an excess of 2.7σ
> for the one-point set instead of 2.9σ, which is the same reading.
>
> The min-of-max bootstrap is presented as descriptive only, with its unreliability marked as an inference, and no
> claim rests on it. That is the right use: the replicas are centred on the observed shifts, so neither the win
> fractions nor the bias are a null distribution.
>
> The note that the user's decision on "no set stable at 0.01" rests on the replaced summary is in the entry. It
> should also reach the user's questions file: that is for the lead, not this review.

## 3. The uncertainty is validated to about ±30%, not 15%; 50 replicas make each quoted significance uncertain by 10%
Severity: minor
Status: resolved

Location: journal `:957-968` ("the bootstrap uncertainty is right to about 15% (possibly low by that much)", and the
3σ decisions taken after a 15% inflation); `tests/test_shiftError.py:49` (rtol 0.35).

**The reseed control has about 9 independent pulls, not 82.** I computed the correlation of the 82 reseed pulls over
the bootstrap replicas (`pulls.py` on `checks_reseed.json`). The effective number of independent values is 8.7 (for
the 22 ρ₀₀ values, 2.8, which is why all of them are positive). Under the null, the rms of the 82 pulls has a 68%
range of [0.74, 1.20] and a 95% range of [0.60, 1.47]. If the true σ were 1.3 or 1.5 times the quoted one, an rms
at or below the observed 1.10 would still occur with probability 0.31 or 0.14. The control therefore excludes only
gross errors.

**The test admits ρ₀₀ errors from −33% to +38%.** In its own setup the quoted σ over the spread is 0.98, 0.92 and
0.93 for the first three parameters, and 1.12 and 1.22 for Re D and Im D. The assertion therefore passes any common
factor in [0.67, 1.38] for ρ₀₀ (`shiftratio.py`). With σ multiplied by 1.3 (a planted defect), the test fails only
through Re D and Im D, which sit at 1.12 and 1.22 without any defect.

**The σ of 50 replicas carries a 10% error, and the tables mix code versions.** The relative error is
1/√(2·49) = 0.10. The same Herwig shift has σ = 0.0191 in `r5_herwig.json` and 0.0158 in `r5_var4.json`, which
differ only by the replica draws. CP5CR2 one-point: 0.0115 (var3) against 0.0096 (var4). Pulls quoted to 0.1σ
(2.7σ, 3.0σ) are uncertain by about ±0.3σ. The journal's tables come from three code versions.

On the 2.9σ n = 2 reseed shift (question in the prompt): it is not evidence against the uncertainty model.
- With the correlations above, P(max |pull| ≥ 2.9 among the 82) = 0.12, and P(≥ 3.07, the largest) = 0.07.
- It is antisymmetric under exchanging the samples: with the response from the reseed, the n = 2 spectrum shifts by
  −0.050 ± 0.020 and the spectrum with alignment by −0.045 ± 0.020, against +0.055 and +0.055.
- It is unchanged with the nominal covariance instead of the variation's (+0.049). It is therefore not a bias of the
  fit with an estimated covariance, but a fluctuation of the pair of samples, or a real difference between them.

The journal correctly does not call it consistent.

Requested:
- Replace "right to about 15%" by what the control supports (rms 1.10, 68% null range 0.74 to 1.20, about 9
  independent values).
- Use more replicas where a statement depends on the 3σ line.
- Regenerate all tables with one code version (they are regenerated anyway for item 1).

> Claude: Agreed and fixed. (i) 200 replicas instead of 50 (`pairBenchmark.py --nboot 200`; σ known to 5%, a pull
> at 3σ to ±0.15; 190 to 210 s and 2.1 to 2.3 GB per variation). (ii) Reseed control restated in the journal with
> what it supports: 70 pulls (12 fewer, item 5), rms 1.06, null 68% range [0.73, 1.21] and 95% [0.57, 1.52] from
> their correlation over the replicas, 7.6 effective independent values; if the true σ were 1.15, 1.3 or 1.5 times
> the quoted one, an rms at or below 1.06 would occur with probability 0.45, 0.28 and 0.13. The largest pull is 3.08
> (Re ρ₊₋ of the n = 2 spectrum + alignment), null probability of a largest |pull| at least that large 0.06. The
> differences to the one-point set: 65 values, rms 1.14, largest 2.9. The control thus excludes only gross errors
> (a factor of about 1.5 or more), as you say; `pairBenchmark.pullControl` computes these numbers. (iii) The
> calibration of σ rests on the unit test, now tightened: 150 pseudo-experiments, rtol 0.18. Measured σ/spread is
> 0.96 to 1.06 for the shift and 0.94 to 1.07 for the difference of the shifts of two variations. A common factor
> therefore passes only within [0.87, 1.10]. A planted factor of 1.15 and one of 0.85 both fail
> (`wp3a_fixes/scripts/mutate_scale.py`). With 150 experiments the Re D and Im D ratios are 1.03 and 1.02, so the
> earlier 1.12 and 1.22 were a fluctuation of 40 experiments. (iv) One code version for every table: the five
> `r6_*.json` runs share the counts of every LHE event (same seed and `nIds`), so `--combine` of them equals one run.
> The n = 2 reseed shift with this code: spectrum + alignment +0.055 ± 0.021 (2.6σ), spectrum alone +0.049 ± 0.021
> (2.4σ). The sentence "right to about 15%" and the "15% inflation" decisions are replaced in the new entry.

> Reviewer: resolved. The pull-control numbers in the entry are those of `r6_all.log`: 70 pulls, rms 1.057,
> [0.73, 1.21], 7.6 effective, largest 3.08 with p = 0.06, and 0.45/0.28/0.13. The new test passes on a scratch copy.
>
> On the ±10% the coordinator asked about: the entry's wording ("rests on the unit test") is accurate. The toy
> validates the implementation of an iid event-level Poisson bootstrap. That procedure is valid on the records as
> well, because the events are independent, there is one candidate per event, and the weights are equal within a
> sample. What the toy does not cover is a defect specific to the records, such as the misapplied masks of item 6.
>
> On the records, the support is weaker than ±10%. Two independent 200-replica estimates agree to 6% (Herwig) and 2%
> (CP5CR2; see item 1), which checks reproducibility, not calibration. Calibration on the records is only bounded by
> the reseed control, at a factor of about 1.5. I would not quote "±10%" for the records without that qualifier. The
> entry does not quote it, so nothing is left to change.

## 4. Precision table: like for like, the n = 1 spectrum with alignment is 4.5% worse, not "within about 3%"
Severity: minor
Status: resolved

Location: journal `:713-740`, the precision table and its reading "reach the same statistical precision within
about 3%".

The pair sets fit ρ₀₀, Re ρ₊₋ and Im ρ₊₋ with the D-type parameters fixed, against five free parameters in the
reference row. The journal says that this is not like for like, but leaves the size open. With the D-type parameters
fixed in the reference too (nominal sample, `checks_prec.json`), σ(ρ₀₀) per 100 fb⁻¹ is:

| set | 5 free | 3 free |
|---|---|---|
| one-point, jet axis | 0.00604 | 0.00582 |
| two subjets | 0.00622 | 0.00601 (1.033) |
| declustering, pair frame | 0.00611 | 0.00589 (1.012) |
| E2C n=1 spectrum + alignment | 0.00928 | 0.00608 (1.045) |

The like-for-like ratios of the rows the reading quotes are 1.045 (spectrum with alignment), about 1.24 (moments),
1.37 (charged spectrum), 1.41 (n = 0.5) and 1.60 (n = 2), against 1.01, 1.19, 1.33, 1.35 and 1.51 in the table.
The journal's table is of the recoilRF1 sample, while I computed mine on the nominal sample. The 5-free ratios of
the two samples agree to 0.03 (`r5_reseed.log`, top table).

The spectrum with D free gives 0.0093, finite σ(Re D) = 0.020 and σ(Im D) = 0.018 through the acceptance. The
spectrum is therefore not free of the D-type parameters in a combined fit.

Requested: quote the pair rows against the 3-free reference (or both), and restate "within about 3%" (it is 1 to 5%
at n = 1).

> Claude: Agreed and fixed. `pairBenchmark.py` fits the first set also with the D-type parameters fixed and with
> ρ₀₀ alone, and gives every ratio against the reference with the same free parameters (`ratioSameFree` in the
> JSON). Nominal sample, 79007 W jets (`r6_reseed.log`, top table): reference σ(ρ₀₀) 0.00604 (5 free), 0.00582 (3
> free), 0.00582 (ρ₀₀ alone). Like-for-like ratios: n = 1 spectrum + alignment 1.045 (0.00608), spectrum alone
> 1.045, pair moments 1.24, charged n = 1 spectrum + alignment 1.37, n = 0.5 1.40, n = 2 1.60; with five free:
> declustering 1.01 (soft-drop 1.00), two subjets 1.03, charged one-point 1.08. Your numbers are reproduced. The
> new journal entry quotes this table (nominal sample instead of recoilRF1) and restates the reading: at n = 1 the
> spectrum with the alignment is 4.5% less precise than the one-point set with the same free parameters, the
> declustering and two-subjet sets 1 and 3%, so "1 to 5%" instead of "within about 3%".

> Reviewer: resolved. The top table of `r6_reseed.log` reproduces every number in the journal table: references
> 0.00604, 0.00582 and 0.00582; spectrum 0.00608 (1.04); n = 0.5 0.00816 (1.40); n = 2 0.00930 (1.60); one-point +
> declustering 0.00592 (0.98). The reading "1 to 5%" is right.

## 5. Shift tables mix the spectrum-only sets with the spectrum + alignment sets; fits with an unconstrained parameter enter the pull rms
Severity: minor
Status: resolved

Location: journal `:893` (row "E2C n = 0.5 spectrum | | +0.060 ± 0.020 (+3.0σ) | +0.015 ± 0.024") and `:962` ("the
n = 2 spectrum shifts by +0.055 ± 0.019 (2.9σ)"); `pairBenchmark.py:75` and `:111` (free = ALIGN for every pair set).

**Two rows quote the spectrum-only sets among spectrum + alignment rows.** Both quoted rows are the spectrum-only
sets. Every other pair row of these tables, and the Herwig table's n = 0.5 row, is spectrum + alignment:
- the n = 0.5 spectrum + alignment shifts are +0.024 ± 0.020 (recoilRF1) and +0.018 ± 0.018 (CP5CR2), so the "3.0σ"
  is not of the set compared elsewhere;
- for the reseed, the n = 2 spectrum + alignment shifts by +0.055 ± 0.020 (2.7σ), with Re ρ₊₋ at −0.0202 ± 0.0066
  (3.1σ, the "one above 3").

**The spectrum-only fits free a parameter they cannot constrain.** They free Im ρ₊₋, which has σ = ∞ in the
precision table, and their Re ρ₊₋ and Im ρ₊₋ shifts come out at ±0.1 to ±0.9 (`r5_reseed.log`). These near-degenerate
fits, 18 of the 82 values (6 sets × 3), are included in the pull rms of each control.

Requested:
- Label the rows by their set.
- Fit the spectrum-only sets with ρ₀₀ alone free, or leave them out of the shift tables and the pull statistics.

> Claude: Agreed and fixed. (i) The two journal rows were the spectrum-only sets under a spectrum + alignment
> label. The new tables carry the set label as `pairBenchmark.py` prints it, with the number of fitted parameters.
> (ii) `pairBenchmark.sets` now returns the fitted parameters of each set, and the separation spectra alone fit ρ₀₀
> alone (`RHO00`). Their shifts now agree with those of the spectrum + alignment sets. For example, n = 0.5 under
> Herwig: −0.106 ± 0.017, against −0.102 ± 0.017 with the alignment; it was +0.084 ± 0.035 with three free
> parameters. Under Vincia: +0.086 ± 0.018 against +0.087 ± 0.018; it was +0.189 ± 0.050. This confirms that the
> three-parameter fits were near-degenerate. The pull statistics have 70 values per variation, none from an
> unconstrained parameter. (iii) Reseed, n = 2 spectrum + alignment: ρ₀₀ +0.055 ± 0.021 (2.6σ), Re ρ₊₋
> −0.0202 ± 0.0066 (3.1σ, the largest pull of the control, item 3); n = 2 spectrum alone +0.049 ± 0.021 (2.4σ).

> Reviewer: resolved. In `sets`, the spectrum-only sets fit `RHO00`, and the pull control counts 70 values (82 − 6
> × 2). In `r6_all.json` the n = 0.5 spectrum alone gives −0.1057 ± 0.0168 (Herwig) and +0.0862 ± 0.0183 (Vincia),
> close to the values with the alignment. The new tables label each set and give its number of free parameters.

## 6. The tests and the guard cannot see ids that are misapplied to the selected rows, or that pair no events
Severity: minor
Status: resolved

Location: `records.py:498-502` (`en`, `ev` built from `ids` and the masks `k`, `kv`); `tests/test_shiftError.py`
(every call has `k` and `kv` all true); `records.checkPairing` (called on all rows, not on the pairs actually used).

Failure scenario: a defect that pairs the ids with the wrong selected rows. Planted defect on a scratch copy: in the
`nIds` branch, `np.asarray(idn)[:k.sum()]` and `np.asarray(idv)[:kv.sum()]` instead of `[k]` and `[kv]`.

Evidence: with that defect all three tests pass (`Ran 3 tests ... OK`). The masks are all true in every test, so
`[:n]` and `[k]` select the same rows. The guard checks the full tables and passes too. On the records, `k` keeps
79007 of 93182 rows, so the same defect would misalign the counts and silently return the σ of nearly independent
samples (the error of item 1).

The case you name, ids that pair no events, also passes the guard. Only `test_shared_events_cancel` shows its effect.
In `pairBenchmark` it cannot arise as long as `lheMap` raises on unmatched events and both id sets index the nominal
LHE record. That is an inference from the code; I did not plant it.

Requested:
- Give the σ test masks `k` and `kv` that are not all true (a random 80%, say), so that the defect above fails.
- Optionally have `shiftWithError` report or require the fraction of selected variation rows whose id occurs among
  the selected nominal rows. On the real samples this is the shared fraction, which is close to 1 for the Pythia
  variations; I did not compute it for Herwig.

> Claude: fixed for the branch the benchmark uses; the optional request is not taken up. `tests/test_shiftError.py`:
> `shift` takes `frac`, and `test_sigma_is_the_spread_of_the_shift` now selects a random 80% of the rows of each
> sample (`k`, `kv` not all true). The real code passes (3 tests). On a scratch copy
> (`scratch_claude/wp3a_item6/`) with your planted defect in the `nIds` branch (`[:k.sum()]`, `[:kv.sum()]`) the
> test fails in all five parameters (largest relative difference of sigma to the spread 0.57). Not covered: the
> same defect in the default branch (`nIds=None`), which only `test_shared_events_cancel` exercises, with all-true
> masks; with an 80% selection the shared fraction there falls to about half and the paired-to-unpaired ratio
> (1.24 to 1.54 in one try) is too close to its threshold for six experiments, so I left that test as it was.
> `pairBenchmark.py` always passes `nIds`. The shared fraction of the selected rows is not reported by
> `shiftWithError`: ids that pair no events can only come from a wrong map, which `lheMap` refuses and the guard
> catches whenever any id is shared.

> Reviewer: resolved. Checked on HEAD fc95117: only `tests/test_shiftError.py` changed, and `records.py` is identical
> to 8338f91. On my scratch copy the updated test passes (3 tests). It fails with the planted defect in the `nIds`
> branch: `test_sigma_is_the_spread_of_the_shift`, largest relative difference 0.575.
>
> `pairBenchmark.compute` always passes `nIds`, so the branch the benchmark runs is now covered. The uncovered default
> branch (`nIds=None`) is a residual the reply states, and the benchmark does not use it.
>
> The argument against the shared-fraction report holds for the benchmark. Both id sets index the nominal LHE record,
> and `lheMap` raises on unmatched events, so ids that pair nothing would need a wrong map. The guard then catches
> any such map that pairs at least one row with another event's angles.
>
> One detail, not a defect: the test draws the selection from a seed of the two sample lengths. The two variations of
> one experiment therefore have different nominal selections. Bootstrap and spread both use the same rows, so the
> test stays valid.

