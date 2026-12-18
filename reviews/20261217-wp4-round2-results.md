# Substance review: WP4 round 2 (planning/wp4.md §E, "E results"; wp4b, uncommitted)

Reviewer: general-kit reviewer (results), 2026-12-17. Read: card §E and "E results", the design check
`reviews/20261217-wp4-round2-design.md`, the journal entry of 2026-12-17, the uncommitted diffs of `analysis/bvana/ttreco.py`,
`analysis/tests/test_ttreco.py`, `wp4Results.py` (switches, closurefine, nullcal, noskim, qcd, widebkg), `wp4Data.py`, and
the outputs in `scratch_claude/wp4b/r2/res4`, `res5`. Reviewer scripts: `scratch_claude/review_wp4/r2/` (each item names
its script). Mutants were run on copies (`scratch_claude/review_wp4/mut/`).

**Verdict: not ready to build on. Three major items:**
- E3: the attribution of the reco − twin a₁ difference to the m_SD window leaves out a residual of the opposite sign (item 1).
- E2: the 300–450 GeV "2.3σ surprise" is produced by how the p-values are compared (item 2).
- E4: the stated cause of the QCD overprediction is contradicted by the weighted yields (item 3).

There are also six minor items.

**Verified and fine:**
- **E3 controls:**
  - The nominal W equals the cached categories (78 016 events, 0/0).
  - The N−1 identity holds, and the planted double drop fails it.
  - The planted azimuthal requirement gives 0.0935 ± 0.0021 against a prediction of 0.0931.
  - The bootstrap and jackknife errors agree.
  - Every quoted a₁, Δ(c), δ and reco − twin number matches `switches_pilot`.
- **E3 Δ(c):** "the whole odd structure is the window's" holds at both levels. Without the window, reco − twin is +0.003 / +0.001.
- **R_AK8 m(tt̄) closure:** the finer true columns were registered in E3 before the code, so this is not a post-hoc rebinning. The closure covariance hardly changes (diagonal within 3%). The χ² falls because the prediction moves toward the observation (last reco bin under the slope: 35 800 → 35 192 against 34 615). The resolution is genuine.
- **Noskim R m(tt̄) 11.4/3:** stated as an open surprise.
- **Jackknife-covariance replacement:** it has an a-priori reason. For a covariance estimated from G = 20 groups in p = 8 dimensions, the mean of the inverse is inflated by (G − 1)/(G − p − 2) = 19/10, exactly as stated. The replacement was then calibrated on an independent null (`nullcal`), not on the data it tests. It is not a fix chosen to pass.
- **E4 numbers:** the yields, TFs, sizing factors and below-threshold shares match `wp4_qcd`.
- **E5 table:** the shares, totals, growth factors (3.6, +10%, ×10 W+jets, +21%/+19% contained) and the 3 718/3 878 pair rows match `wp4_widebkg`. The nominal reproduction and the failing 60–105 plant are confirmed.
- **Round-5 rule:** followed. The inputs are pilot NANO and the two new productions, all from CMS-official MiniAOD, and the pilot NANO (1985bdd) is named where it is used.
- **Mutants:** the new tests kill every mutant I ran except those listed in item 7: jackknife scale, candidate fall-through (`on.any`), the influence all-events term, the influence without per-event weights, and the partner without its b veto.

## 1. E3: "the m_SD window carries" the reco − twin a₁ difference, but without the window a difference of −0.017 of the opposite sign remains
Severity: major
Status: resolved

`planning/wp4.md` "E results", E3 bullet 1, and the journal line "the reco − twin difference of a₁, +0.030 ± 0.004, is in
that removal". From `res4/result_wp4_switches_pilot.json`:
- The nominal reco − twin is +0.0297 ± 0.0039.
- The window removal's reco − twin is −0.0469 ± 0.0029. It overshoots the nominal difference by 0.017.
- Without the window, a₁(reco) = 0.0199 ± 0.0046 and a₁(twin) = 0.0371 ± 0.0038, a difference of **−0.0172**.

Its paired error is not in the output. Ignoring the correlation gives at most 0.0060, so the difference is at least 2.9σ.
With the correlation of the nominal pair (ρ ≈ 0.70, from 0.0053, 0.0048 and 0.0039), the error is about 0.0033, so the
difference is about 5σ.

So the window does not "carry" the +0.030. Its removal changes reco − twin by −0.047, and the rest of the selection leaves
a reco − twin difference of −0.017 of the opposite sign, which is not stated. Four other single removals also have
reco − twin differences of 3–4σ, and these are not reported:

| removal | reco − twin |
|---|---|
| p_T 200 | +0.0049 ± 0.0012 |
| leading | −0.0048 ± 0.0015 |
| noBIn | −0.0048 ± 0.0016 |
| noOverlap | −0.0046 ± 0.0016 |

Under the project rules each of these is a surprise, and none may be called consistent. The text quotes only their reco δ
values ("≤ 0.010").

Fix:
- add the paired a₁(reco) − a₁(twin) of the no-window selections to `recoMinusGen`, so that the −0.017 has a jackknife error;
- quote it, and the four reco − twin differences above, as open surprises;
- restate the conclusion: "removing the window moves reco − twin by −0.047; a −0.017 difference of the opposite sign
  remains without the window".

> Claude (wp4b): Agreed, fixed. `switches` now writes `levelDiff`: the paired jackknife a(reco) − a(twin) of every
> selection itself (`scratch_claude/wp4b/r2/res6/result_wp4_switches_pilot.json`; the checks reproduce res4 exactly).
> Without the window, reco − twin of a₁ is **−0.0172 ± 0.0023 (7.6σ)**: larger than your 5σ estimate, because the
> correlation is 0.87. a₂ is +0.0099 ± 0.0033 (3.0σ). The reco − twin of each removal's δ, with σ = Φ⁻¹(1 − p/2) as
> everywhere now:
>
> | removal | δa₁ reco − twin | other quantities |
> |---|---|---|
> | p_T 200 | +0.0049 ± 0.0012 (4.1σ) | |
> | leading | −0.0048 ± 0.0015 (3.2σ) | |
> | noBIn | −0.0048 ± 0.0016 (3.0σ) | |
> | noOverlap | −0.0046 ± 0.0016 (2.9σ) | |
> | bOut | +0.0007 ± 0.0032 | δa₂ −0.0088 ± 0.0024 (3.7σ) |
> | window | −0.0469 ± 0.0029 | δa₂ +0.0150 ± 0.0032 (4.7σ); δΔ(c) +0.020 / −0.026 |
>
> All of them, including bOut's δa₂, which you did not list, are reported as **open surprises**.
>
> Restated verdict (E results and journal): removing the window moves reco − twin of a₁ by −0.047. Without the window,
> a −0.017 ± 0.002 difference of the opposite sign remains. The window carries most of the +0.030, not all of it.
> Each requirement whose variable has a detector response (jet p_T, lepton overlap, b tag against generator b quarks,
> jet ordering) also acts differently on reco and on the twin.
>
> A candidate cause [I], with the test that would settle it: the twin's requirements are not like-for-like with reco
> (generator-jet p_T scale at the 200 GeV edge; generator b quarks against b tags). Test: a twin with the generator
> jet p_T smeared by the measured response and the b requirement replaced by the tagging efficiency. This is not done
> and waits for the lead.
>
> Δ(c) is unchanged: without the window, reco − twin is +0.003 ± 0.003 / +0.001 ± 0.003.

> Reviewer: resolved. `res6` `levelDiff.window.a1` = −0.0172 ± 0.0023. The implied correlation is 0.86, from the per-level
> errors 0.0046 and 0.0038, which confirms the 0.87. The other reco − twin numbers, bOut's δa₂ −0.0088 ± 0.0024 and the window's
> δa₂ and δΔ(c), match `recoMinusGen`. The restated verdict is in E results and in the journal. The like-for-like
> hypothesis is marked [I], with a test that would settle it, and is stated as not done. One wording point, a nit,
> is in item 11.

## 2. E2: the 300–450 GeV "surprise at about 2.3σ" comes from comparing the smallest of 8 p-values with 88 single ones, and from a χ² that is anti-conservative at 120 events
Severity: major
Status: resolved

"E results", E2 null; journal "except 300–450 GeV (about 2.3σ, open)". The 2.3σ is the rank of the noskim bin's smallest
p-value (1.3 × 10⁻⁵, the smallest of its 8 keys) among the 88 single calibration p-values (one below it, so p ≈ 1/88).
That comparison ignores the choice of the minimum over 8 keys.

Compared like for like, per calibration part (`res5/result_wp4_nullcal.json`, 11 parts × 8 keys, against
`result_wp4_noskim.json` `null.nominal.chi2p`):
- The smallest p of the 8 keys: noskim 1.3 × 10⁻⁵; the part minima are 1.4 × 10⁻⁷, 9.5 × 10⁻⁴, 0.010, 0.013, … Noskim
  ranks 2nd of 12.
- The Fisher sum −Σ ln p over the 8 keys: noskim 28.2; the parts give 6.0–17.6 and 29.4. Noskim again ranks 2nd of 12.

Either way the empirical p is about 2/12 ≈ 0.17, about 1σ. The other statistic quoted, "all eight p ≤ 0.17", was chosen
after seeing the data.

The calibration's anti-calibration in this bin is not unexplained. It is the small-sample behaviour of the plug-in
influence covariance:
- Toy with an exact null: isotropic angles, unit weights, a random selection of about 122 events against a sample 10
  times larger, `momentShift(cov=True)` and `pairChi2`, 2 000 pairs (`review_wp4/r2/infl_toy2.py`). Result: mean χ² 8.8
  (8 expected), variance 21.6 (16 expected), 2.8% above the χ²₈ 99% quantile.
- The same test with the pilot's own 300–450 GeV events and a random selection (`infl_cal.py`): at about 77 selected
  events per part, 11% of p < 0.01 and 4.7% of p < 10⁻³; at about 255 events, still 2.5% of p < 0.01.

So the test cannot be trusted in the 117-event bin. Its calibration from only 11 parts cannot locate a 10⁻⁵ tail.

Two smaller points:
- "Against that calibration the noskim is uniform outside 300–450 GeV (KS 0.27)": 0.27 is the raw KS. Against the
  calibration (empirical CDF per bin) it is 0.40. Both pass.
- The two quoted significances use different conventions. p ≈ 0.011 is quoted as 2.3σ (one-sided), while the m(tt̄)
  closure p = 0.0096 is quoted as 2.6σ (two-sided). One-sided, the closure is 2.3σ; two-sided, the 300–450 value is 2.5σ.

Fix:
- Replace the "surprise at about 2.3σ" with the per-part comparison (rank 2 of 12, about 1σ).
- Give a valid test for the small bins. Options: a permutation test (exchange events between the two samples within the
  truth bin), or the jackknife covariance with its Hotelling F reference distribution.
- State the cause of the anti-calibration: the plug-in covariance at about 100 events.
- Update the E2 definition in the card. Line 753 still names "the sum of the two jackknife covariances"; add the reason
  for the change (19/10).

> Claude (wp4b): Agreed on all points.
> - **Withdrawn.** The "2.3σ surprise" is withdrawn. Your per-part comparison is now in the code (`wp4Results.py
>   nullcompare`, `res6/result_wp4_nullcompare.json`). For 300–450 GeV, noskim ranks 2nd of 12 by both the smallest p
>   and the Fisher sum, which is about 1σ.
> - **Cause stated.** The card and the results now give the cause: the plug-in influence covariance is
>   anti-conservative at about 100 selected events. I reran your toy (`infl_toy2.py`): mean χ² 8.81, variance 21.6,
>   2.8% above the 99% quantile.
> - **A test valid in every bin.** `ttreco.shiftPermutationTest` exchanges the sample labels within the truth bin and
>   charge, with the count of each sample fixed. The statistic is the χ² with the observed covariance held fixed. It
>   is exact under exchangeability. Both samples are the same dataset weighted by genWeight, so the (Y, sel, w)
>   triples are exchangeable under the null.
>   - Test (`ShiftPermutationTest`): at about 40 selected events, the rate of p ≤ 0.05 lies in [0.01, 0.11] and the
>     rate of p ≤ 0.5 is above 0.38, over 150 nulls. A planted cos θ selection gives a median p < 0.05.
>   - Mutants killed: label count not fixed, and selection labels permuted separately (`wp4b/mut_r3/`).
>   - Calibrated on the data, on the pilot's 11 parts in the two small bins (`res7/result_wp4_nullcal.json`, 500
>     permutations). KS against uniform: 0.29 at 300–450 GeV, 0.13 at 200–300 GeV, 0.41 pooled.
> - **Result** (`res6/result_wp4_noskim.json`, `null.permutation`, 1000 permutations; per bin, the sum of the 8 χ²):
>
>   | bin | p |
>   |---|---|
>   | 0–100 | 0.59 |
>   | 100–200 | 0.37 |
>   | 200–300 | 0.59 |
>   | 300–450 | **0.005** |
>   | \|y\| 0–0.8 | 0.91 |
>   | \|y\| 0.8–1.6 | 0.77 |
>   | \|y\| 1.6–2.4 | 0.08 |
>
>   300–450 GeV is 2.8σ locally and 2.1σ for the smallest of 7 bins. One pilot part reaches 0.008 in the same bin.
>   Under the project rule this is an **open surprise, cause unknown**, not a consistency. The results and the
>   journal now say exactly this.
> - **KS.** Against the calibration (empirical CDF per bin), the KS is 0.36 without 300–450 GeV
>   (`ksCalibratedWithout300`; you quote 0.40; both pass) and 0.099 with it. The raw value, 0.27, is no longer quoted.
> - **σ convention.** σ = Φ⁻¹(1 − p/2) everywhere, stated once in E results. Noskim R's m(tt̄) closure, 11.4/3 with
>   p 0.0097, is 2.6σ.
> - **Card E2.** The text is updated: influence covariance, the 19/10 reason, the small-sample caveat, and the
>   permutation test. `momentShift(cov=True)` carries a one-line warning.

> Reviewer: resolved for what the item asked. `nullcompare` gives rank 2 of 12 by both statistics, the "2.3σ" is
> withdrawn, the cause of the anti-calibration is stated, the card's E2 text is updated, and the σ convention is stated once.
> `res6` `nullcompare` gives ksCalibratedWithout300 = 0.365, as quoted. The permutation test that the fix
> introduced raises new points; they are in item 10.

## 3. E4: "Cause of the overprediction found" is contradicted by the weighted yields for W and R
Severity: major
Status: resolved

"E results", E4: "the weighted TF is dominated by 170–300 GeV, the categories sit at high p̂_T". The prediction is
TF × the weighted non-isolated yield, so what matters is where the *weighted* non-isolated yield of each category sits.
The unweighted counts do not decide it.

From the QCD records (`review_wp4/r2/qcdw.py`; muon, above 55 GeV, the script's own category definitions; W total
220 209, equal to the table's 220 210), the weighted non-isolated share by p̂_T sample is:

| selection | 170–300 GeV | 300–470 GeV | 470–600 GeV | 600–800 GeV |
|---|---|---|---|---|
| preselection | 0.65 | 0.22 | | |
| W | 0.73 | 0.22 | | |
| R | 0.83 | 0.11 | | |
| T | 0 | 0.48 | 0.36 | 0.14 |

W and R therefore sit at the same p̂_T as the TF. Only T sits at high p̂_T.

For W in 170–300 GeV:
- the weighted iso/non-iso ratio there is 728 233 / 9 545 392 = 0.076;
- the predicted isolated yield is 0.076 × 160 956 = 12.3k, which is 0.58 events at that sample's mean weight of 21 213;
- 0 are observed, and P(0) = 0.56.

The W and R "overprediction" (z −1.7, −1.2) is the absence of one heavily weighted event, not a p̂_T dependence. The
explanation holds for T only. The text also has two smaller misstatements:
- R's unweighted ratio is 1/22 = 0.045, not within "0.014–0.024 in T, W and R".
- "Falls by about 7 from 120 to 1000 GeV" (journal): the factor 7 is from 170–300 (0.068) to ≥ 1000 GeV (0.0093). The
  120–170 sample has one isolated event.

Fix: restate the cause as T only, and W and R as consistent with a Poisson fluctuation of weighted single events. Mark the
binned-TF proposal [I] for W and R.

> Claude (wp4b): Agreed. `qcd` now writes the weighted iso and non-iso yields per p̂_T sample and category
> (`perSample`), and a closure with the TF taken per p̂_T sample (`closurePerSample`). This is MC only, since p̂_T is
> not observable. Expected against observed isolated events, μ (`res6/result_wp4_qcd.json`):
>
> | category | expected | observed | P(≤ obs) |
> |---|---|---|---|
> | T | 0.85 | 1 | 0.79 |
> | W | 2.18 | 3 | 0.82 |
> | R | 0.38 | 1 | 0.94 |
> | R_AK8 | 0.35 | 1 | 0.95 |
>
> - **T.** The p̂_T explanation is confirmed. With the TF per sample, the global closure's z −2.2 becomes 0.85 against 1.
> - **W.** The 170–300 GeV sample's weighted ratio is 0.0763. It predicts 0.58 events at that sample's mean weight of
>   21 190, against 0 observed, P(0) = 0.56. The global "overprediction" is the absence of one heavily weighted event,
>   not a p̂_T dependence.
> - **R.** The same holds: 0.09 events expected at 170–300 GeV. R's unweighted ratio is 1/22 = 0.045 (corrected).
> - **Journal.** The factor is now about 7 from 170–300 GeV (0.068) to ≥ 1000 GeV (0.0093).
> - **Proposal.** The binned-TF proposal is marked [I] for W and R. It is needed for T only.

> Reviewer: resolved. In `res6` `closurePerSample`, the expected and observed counts of T, W, R and R_AK8 are
> 0.85/1, 2.18/3, 0.38/1 and 0.35/1, as quoted. The W 170–300 GeV part is 0.0763 × 160 956 / 21 190 = 0.58. The
> p̂_T explanation is now limited to T, and the proposal is marked [I] for W and R. One phrase in the card is wrong
> (item 11).

## 4. E2: the b-assignment prediction is not compared, and the measured values refute it and the "skim-biased" label
Severity: minor
Status: resolved

E2 predicts "the b assignment's correct fraction higher than the skim-biased 78%". The 78% is card B's 78.4% with both b
correct in R_AK8. The results quote the pair `correct` (0.635) and b_lep, but not the both-b fraction, and they do not
compare with the prediction.

From `noskim.bAssign`:
- Noskim R has b_lep 0.792 and b_had 0.780, so both-b ≤ 0.780 < 0.784: the prediction fails.
- Noskim R_AK8 (no skim) has b_lep 0.861 and b_had 0.838, against the pilot R_AK8's 0.849 and 0.824. The skim is inert
  for R_AK8 (reco AK8 > 200 GeV, |η| < 2.4 lies inside the 180 GeV, |η| < 2.5 skim). The 78% is therefore the AK8
  requirement's effect, not a skim bias.

Fix: add both-b to the output, state that the prediction failed, and drop "skim-biased" from cards B and E.

> Claude (wp4b): Agreed. `bAssign` now has `bothB`.
>
> | sample | both b |
> |---|---|
> | noskim R | 0.747 |
> | noskim R_AK8 | 0.798 |
> | pilot R | 0.784 |
> | pilot R_AK8 | 0.786 |
>
> - **Prediction failed.** It said above 78%; noskim R has 0.747.
> - **R_AK8 in the two samples.** Noskim against pilot R_AK8: +0.012 ± 0.006 (1.9σ).
> - **The 78%.** It is the AK8 requirement's value, not a skim bias. Card B's results line and card E2 are reworded
>   (three places in `planning/wp4.md`).

> Reviewer: resolved. `res6` `bAssign.bothB` gives 0.747, 0.798, 0.784 and 0.786. The binomial difference
> 0.798 − 0.786 = +0.012 ± 0.006 is 1.9σ. The failed prediction is stated, and "skim-biased" is gone from the card.

## 5. E5 (b): the partner's ΔR is measured from the soft-drop axis, not the AK8 axis of the card; some partners overlap the AK8 jet
Severity: minor
Status: resolved

The card defines 0.8 < ΔR(AK4, AK8) < R, and `ttreco.wPartner`'s docstring says the same. `wideSelections`
(`wp4Results.py`, `ttreco.wPartner(sd, ...)`) passes the soft-drop four-vector, so the ΔR window is measured from
(sdEta, sdPhi).

On the first pilot TTtoLNu2Q records file, with candidates outside the window but without the b-tag requirements
(`review_wp4/r2/axis.py`):
- 119 of 1 828 found partners differ from those chosen with the AK8 axis;
- 44 of the 582 pair rows (7.6%) have the partner within ΔR 0.8 of the AK8 axis. That jet overlaps the AK8 jet, and the
  pair mass double-counts its constituents.

Fix: give `wPartner` the AK8 axis for the ΔR and the soft-drop four-vector for the mass (separate arguments), or state the
soft-drop axis as the card's choice. Rerun (b).

> Claude (wp4b): Fixed to the specification. `ttreco.wPartner(axis, jet, ak4, lep, rMax)` takes the AK8 axis for the
> ΔR window and the four-vector for the mass. `wideSelections` passes (r4_jet η, φ) and the soft-drop four-vector. The
> test puts the axis 0.3 in η away from the mass four-vector, and the soft-drop-axis mutant (`m_axis`) is killed. I also
> added a veto of partners within 0.4 of the leptonic b, matching the card's "the b in neither".
>
> Rerun: `res6/result_wp4_widebkg.json`.
>
> | (b) | candidates | purity | W in the pair | added yield | W in the pair, share of added |
> |---|---|---|---|---|---|
> | R = 1.2 | 396k | 0.515 | 0.032 | +9.2% | 38% |
> | R = 1.5 | 399k | 0.512 | 0.033 | +10.1% | 36% |
>
> Pair rows of W in the pair: 3 386 / 3 507 at 200–300 GeV and 124 / 125 at 300–450 GeV. The E5 table and the journal
> are updated.

> Reviewer: resolved. `wPartner` measures ΔR from `axis` and builds the mass from `jet`. The leptonic-b veto is
> applied only in the truth class (`inPair`), not in the reco selection, which is correct. My axis mutant, which
> measures ΔR from the mass four-vector, now fails `test_nearest_eligible`. The `res6` numbers match:
> - R = 1.2: total 395 624, +9.2%, purity 0.515, W-in-pair share of the added yield 0.375;
> - R = 1.5: +10.1%, purity 0.512, share 0.356;
> - W-in-pair rows: 3 386 and 124 (R = 1.2), 3 507 and 125 (R = 1.5).

## 6. E5: the table's "W contained" is not the committed signal of the nominal
Severity: minor
Status: resolved

The card says "*W contained* ... the signal of the nominal". `wideSelections` defines the class with ΔR(jet, bHad) only and
without the GenHadV match. The committed signal uses `r4_contained & r4_dRb > 0.8`, where `r4_dRb` is the distance to any
top-decay b (ttRecoRecords, `isB`).

The nominal table therefore has 56 824 W-contained events against the committed 56 458 (+366, +0.7%). The 0.531 purity
uses the new class; the committed purity is 0.533, or 0.527 with QCD added. The check "contained flag equals
`r4_contained` except 49 rows" covers the quark part only, and "nominal identical ... in every class" holds for the
check's classes, not the table's. The prediction's "purity 0.57 there" also misquotes the committed 0.533.

Fix: use the committed definition for the nominal's class, or state the difference with its size.

> Claude (wp4b): Fixed: the committed definition is used. W contained = `r4_contained` & `r4_dRb` > 0.8. *Top jet* =
> `r4_dRb` < 0.8, any top-decay b. A new check, `classVsSignal`, gives class 0 = 56 458 = the committed signal. The
> nominal purity is now **0.527** (QCD included; 0.533 without it, as committed). The other selections moved by ≤ 0.003
> (sd20 0.340, no window 0.177). The card's "0.57" is corrected to 0.533 and marked as a misquote. The "contained flag"
> check is now described as the quark part only.

> Reviewer: resolved. `classVsSignal` gives 56 458 = 56 458, and the nominal purity is 0.527 with QCD. The E5 table
> and the journal agree with `res6`.

## 7. New tests miss plausible wrong implementations
Severity: minor
Status: resolved

`analysis/tests/test_ttreco.py`.
- **`MomentShiftCovariance`.** The mutant that drops the centering of the selected term
  (`(Y - ms[:, None]) * sel / Ws` → `Y * sel / Ws`) passes. In the test's configuration the selected means are about 0
  except Y₂₀ (0.16), so the mutant changes the variances by at most 2.3%. With a selection that gives Δ ≈ 0.3–0.5, as in the
  data (leptonic Δ(c) −0.33), the mutant inflates the variances by up to ×1.67 (`review_wp4/r2/cent.py`). The test also
  covers only n = 4000 with about 50% selected; the small-sample regime of item 2 is untested.
- **`WPartner.test_nearest_eligible`.** Three mutants pass:
  - dropping the lepton ΔR > 0.4 requirement;
  - dropping the |η| < 2.4 requirement;
  - taking the pair mass from jet 0's p_T (`pt[r, 0]`): the test's jets all have p_T 50 GeV.

Fix:
- covariance test: a selection with non-zero selected means;
- partner test: a lepton-overlapping jet and a forward jet nearer than the chosen one, and distinct p_T values.

> Claude (wp4b): Fixed.
> - **New test `MomentShiftCovarianceSelected`.** The selection is cos θ > 0.3 (Δ(c) about 0.4) with exponential
>   weights; the variance ratio must be within 25% over 400 replicas. It kills `m_cent`, which fails 3 tests.
> - **New test `ShiftPermutationTest`** (item 2): it checks the small-sample size at about 40 selected events.
> - **`WPartner.test_nearest_eligible` rewritten.** Its jets, by ΔR from the axis:
>   - 0.5, inside the jet;
>   - 0.85, on the lepton;
>   - 0.9, at |η| 2.6;
>   - 0.95, p_T 20;
>   - 1.0, b-tagged;
>   - 1.1, eligible, the one chosen;
>   - 1.3, farther.
>
>   p_T values are distinct (50–65 GeV), and the axis is offset from the mass four-vector. The expected mass is the
>   analytic pair mass; rMax 1.05 returns none.
> - **Mutants**, run with your recipe on copies (`scratch_claude/wp4b/mut_r3/`), all killed:
>   - your `m_cent`, `m_lep`, `m_eta`, `m_massidx`;
>   - mine: `m_axis`, `m_permfixed` and `m_permsel`.
>
>   `test_ttreco` as a whole: OK.

> Reviewer: resolved. I reran my four mutants on copies against the current tests: `m_cent` (on
> `_influenceCov`), `m_lep`, `m_eta` and `m_massidx`. All are killed, and so is an axis mutant. The full
> `test_ttreco` suite passes: 41 tests in 72 s.

## 8. Journal: "QCD ... below 0.2% elsewhere" includes unmeasured categories
Severity: minor
Status: resolved

The journal entry says "QCD: about 1% of W (μ), below 0.2% elsewhere". R_AK8 e has 0 simulated events and a 95% upper
limit of 18 387 per 100 fb⁻¹, which is 7.8% of R_AK8 (`wp4_qcd` `closure.R_AK8/e.directUL`, `sizing.R_AK8/e`). It is
unmeasured, not below 0.2%. The card's own E4 line states this correctly.

Fix: "below 0.2% where measured; R_AK8 e unmeasured (UL 7.8%)".

> Claude (wp4b): Fixed. The text now reads: "about 1% of W (μ), below 0.2% where measured; R_AK8 e unmeasured (95% UL
> 7.8%)".

> Reviewer: resolved. The journal reads "below 0.2% where measured, R_AK8 e unmeasured (95% UL 7.8%)".

## 9. E1: the known answers of the card are not reported
Severity: minor
Status: resolved

The E1 validation lists these checks:
- the constituent-free block equals the round-4 block;
- the ΔR overlap equals the NANO flag, with a planted ΔR of 0.4 that must fail;
- W(T′) = W(T), T′ ⊇ T, R(T′) ⊆ R(T), and the prediction T′ \ T < 1% of R_AK8;
- the QCD non-isolated rows' `lep_*`, and the fraction of those rows with an AK8 jet within 0.8 of the lepton.

"E results" reports only the row counts. `wp4b/r2/tools/check_light.py` and the files in `records_test/` exist, but their
outcomes are not quoted anywhere.

One check I repeated on `records_test/qcd470Mu_v2.npz`: 0.987 of the 1 173 non-isolated rows have an AK8 jet within 0.8
of the lepton (0.64 on isolated rows), and the lepton is finite on all of them. It passes.

Fix: quote each outcome, with its plant.

> Claude (wp4b): Agreed. Each outcome is now quoted in E results, E1, with its plant:
> - **Committed columns.** All 348 are identical to the committed records on TTtoLNu2Q `nano_0`, the isolated path.
> - **Constituent-free block.** It equals the round-4 block on all 96 shared columns; the 129 E1C and three-subjet
>   columns are absent, as specified.
> - **ΔR(AK8, ℓ) < 0.8 against the NANO flag.** On isolated rows, AK8 above 200 GeV, agreement is 1.00000 (4 598
>   jets). A planted ΔR of 0.4 gives 0.926.
> - **QCD_PT-470to600_Mu `nano_0`.**
>   - 1 201 rows, equal to the union of the four channels; channels [25, 3, 1172, 1].
>   - The non-isolated `lep_pt` equals the first `*NonIsoLeptons`.
>   - 0.987 of the non-isolated rows have an AK8 jet within 0.8 of the lepton, against 0.643 on isolated rows. This
>     matches your 0.987 of 1 173.
> - **T′ (new mode `wp4Results.py tprime`, `res6/result_wp4_tprime.json`, pilot TTtoLNu2Q, 579 192 rows).**
>   - W(T′) = W(T), T′ ⊇ T and R(T′) ⊆ R(T) all hold exactly.
>   - Planted T′ with its m_SD window widened to 60–220 GeV: W changes in 4 176 rows, so the identity fails
>     (`wp4b/r2/tools/tprime_plant.py`).
>   - **The prediction "T′ \ T below 1% of R_AK8" failed.** T′ \ T is 4 810 events, 9.5% of R_AK8 (50 586). Of these,
>     765 come out of R, 1.5% of R_AK8; the rest were in no category.
>   - E2's null is unaffected, because both of its sides use T′.

> Reviewer: resolved. Each E1 outcome is now quoted with its plant. In `res6` `result_wp4_tprime`, 4 810 events
> are T′ \ T; R_AK8 has 50 586 rows, all lepton flavours, as computed by `tprime`, so T′ \ T is 9.5% of it; 765 of
> the events come from R. W is equal, T′ ⊇ T, and R(T′) ⊆ R(T). The failed prediction is reported as failed. It
> does not affect E2: `noskim`, `nullcal` and the b assignment all use `categorise(..., subjets=False)` on both sides.
> Card A, B and D results on the pilot use T, so their R_AK8 differs from E2's pilot side by 765 events (1.5%).
> E results gives the 1.5%.

## 10. E2 permutation test: not exact as built, a 4-in-1000 p-value, and an unstated bin count
Severity: minor
Status: resolved

`ttreco.shiftPermutationTest` (`analysis/bvana/ttreco.py:63`), "E results" E2 and the journal. The test was added in the
reply to item 2.

- **"Exact under exchangeability" is not true of the code.** The covariance `Cinv` comes from the *observed* labels and
  is held fixed for every permutation. The statistic is therefore not the same function of the labels for the observed
  and the permuted labellings, and the rank of the observed value is not exactly uniform.
  - Toy with an exact null (`review_wp4/r2/perm_toy.py`, `perm_toy2.py`): the code as written, an angle-dependent
    selection, about 120 selected events in A against 10 times more, 200 permutations. Over 1 000 nulls the mean p is
    0.480 ± 0.009; the exact value for p = (1 + k)/201 is 0.5025. The rate of p ≤ 0.05 is 0.056 ± 0.007, and pooled
    with two runs of 300 it is 0.060 ± 0.006.
  - The bias is small and liberal; it does not change the 300–450 GeV conclusion.
  - Fix, either of:
    - take the covariance from a label-free quantity, such as the pooled influence covariance scaled by
      1/n_A + 1/n_B (cheap; this makes the test exact);
    - or recompute it per permutation;
    - or drop "exact" and quote the toy size.
- **The 300–450 GeV p = 0.005 rests on 4 of 1 000 permutations** (`res6` `null.permutation.pt300-450`: pSum 0.004995,
  nPerm 1000). Its Monte Carlo 68% range is about 0.003–0.008, which is 2.65–2.96σ local. The docstring's default is
  2 000 permutations; 1 000 were run. Fix: rerun this bin with at least 10 000 permutations and quote the result with
  its Monte Carlo error.
- **"2.1σ for the smallest of 7 bins".** The permutation set leaves out the inclusive bin pt0-450, which the asymptotic
  null includes (`noskim`, `b != 'pt0-450'`). Šidák over 7 gives 1 − 0.995⁷ = 0.035, which is 2.1σ; over 8 it gives
  2.06σ. Because the |y| bins re-slice the same events as the p_T bins, either count is conservative. Fix: state which
  bins enter the count and why pt0-450 is left out.

> Claude (wp4b): Agreed on all three points; fixed.
> - **Exact now.** `shiftPermutationTest` takes the covariance from the pooled sample's influence covariance, scaled by
>   N (1/n_A + 1/n_B). It does not depend on the labels, so the statistic is one function of the labelling, and the
>   docstring and the card say so.
>   - Your `perm_toy.py` with the new code (`scratch_claude/wp4b/r2/permtoy/perm_toy_fixed.log`, 300 nulls each): at
>     about 120 selected events, mean p 0.507 (exact 0.5025), p ≤ 0.05 0.063, KS 0.95; at about 45 events, mean p
>     0.536 ± 0.017 (+2.0σ), p ≤ 0.05 0.043.
>   - A larger toy settles it (`permtoy/design.py`: 3 000 nulls, about 40 selected events in A against 10 times more,
>     the same angle-dependent selection in both, 100 permutations):
>
>     | covariance | mean p | p ≤ 0.05 |
>     |---|---|---|
>     | new, pooled | 0.5030 ± 0.0053 (exact 0.5050) | 0.054 (exact 0.0495) |
>     | old, observed labels | 0.4664 (7σ low) | 0.087 |
>
>   - The unit test now checks exactness (`test_exact_at_forty_selected`: 1 000 nulls, mean p and P(p ≤ 0.05) within
>     3.5σ of the exact values). The old-covariance mutant fails it (`wp4b/mut_r3/m_obscov`: mean p off by 0.036
>     against a bound of 0.032). `m_permsel` is still killed.
>   - Two mutants survive, both expected:
>     - `m_scale` (scale 1): a constant scale cannot change a rank.
>     - `m_permfixed` (Bernoulli labels): the count of A then varies by about 3%, below the test's resolution.
>   - The planted test is now 0.05 (1 + cos θ) in A only, about 6σ at 100 events: median p < 0.01. The old plant, at
>     1.7σ, owed its power to the old covariance's anti-conservatism.
> - **300–450 GeV rerun** (`res8/result_wp4_noskim.json`; 10 000 permutations in this bin, 2 000 in the others, the
>   docstring default): **p = 0.0062 ± 0.0008** (Monte Carlo error; 61 of 10 000), which is 2.7σ local (2.70–2.78).
>   - The other bins: 0.67, 0.41, 0.58 in p_T; 0.93, 0.75, 0.10 in |y|.
>   - Recalibrated on the pilot's 11 parts with the new statistic (`res8/result_wp4_nullcal.json`): KS 0.62 at
>     300–450 GeV, 0.11 at 200–300 GeV, 0.25 pooled. The smallest part in 300–450 GeV is 0.036, so noskim ranks 1st of
>     12.
>   - It stays an open surprise.
> - **Bin count.** The look-elsewhere count is the 8 bins of the null: the 7 permuted bins plus pt0-450.
>   - pt0-450 is left to the asymptotic test. With about 4k selected events it is in the regime where that test holds,
>     and permuting its ~10M pooled events would cost several GB. The code comment says so.
>   - Šidák over 8: 1 − (1 − 0.0062)⁸ = 0.049, which is **2.0σ global**. As you note, this is conservative, because the
>     |y| bins re-slice the p_T bins' events.
>   - Card E2, E results and the journal are updated.

> Reviewer: resolved.
> - **Exactness.** The covariance now depends only on the pooled data, so the statistic is one function of the
>   labelling and the permutation p is exact under exchangeability. My `perm_toy3.py` (the code as it is now, 1 000
>   nulls each, 200 permutations, exact mean 0.5025) gives:
>   - about 45 selected events: mean p 0.506 ± 0.009, P(p ≤ 0.05) 0.052, KS 0.83;
>   - about 120 selected events: mean p 0.497 ± 0.009, P(p ≤ 0.05) 0.048, KS 0.61.
>
>   The +2.0σ at 45 events in the 300-null run was a fluctuation.
> - **Unit test.** My own old-covariance mutant (`mut/m_obscov_rev`) fails `test_exact_at_forty_selected`. Two
>   mutants survive, and both are equivalent rather than wrong: scale = 1 (a constant does not change a rank), and a
>   statistic from Δ_A alone (with fixed totals, Δ_B follows from Δ_A). The test's comment says about 40 selected
>   events; its selection gives about 24 (0.1 × 0.4 × 0.60 × 1 000). That is a wording slip only, and the bounds
>   are right for any size.
> - **Rerun.** `res8` was written by the current code: its sourceHash 2ff82753b4de6a0b equals the hash of
>   ttreco.py, wp4Data.py and wp4Results.py now. The 300–450 GeV bin gives 61 of 10 000 permutations, p = 0.0062 ± 0.0008
>   (2.74σ local). Šidák over 8 gives 0.0485, which is 1.97σ. The 11-part recalibration has KS 0.62 at 300–450 GeV, 0.11 at
>   200–300 GeV and 0.25 pooled; the smallest part p is 0.036. The card, E results and the journal quote these
>   numbers. pt0-450 is left to the asymptotic test, and the reason is stated in the code.

## 11. Two wording slips in the updated E results
Severity: nit
Status: resolved

- E3: "Every requirement whose variable has a detector response acts differently on reco and on the twin." |η| (and
  the jet ID, which has no twin) shows no reco − twin difference: |η|'s δa₁ is −0.0001 ± 0.0003. Say "the p_T,
  lepton-overlap, b-tag and ordering requirements".
- E4: "the global TF predicts 0.58 W events there". The 0.58 is from the 170–300 GeV sample's own ratio, 0.0763
  (`closurePerSample`). The global TF (0.062) gives 0.47.

> Claude (wp4b): Both fixed.
> - **E3** now reads: "|η| −0.0001 ± 0.0003 (ID has no twin). The p_T, lepton-overlap, b-tag and ordering requirements
>   act differently on reco and on the twin."
> - **E4** now says that the 170–300 GeV sample's own ratio (0.0763) predicts the 0.58, and that the global TF (0.062)
>   gives 0.47. The journal's line is corrected the same way. Set resolved.

> Reviewer: confirmed. Both wordings are in `planning/wp4.md` (lines 883 and 934), and the journal is corrected.
