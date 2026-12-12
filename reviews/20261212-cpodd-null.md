# Substance review: the CP-odd null restated as T and CP nulls (concept and code)

Scope:
- `planning/shower_production/pilot_lhe.md`, section "CP-odd null (2026-12-12)", including the proposed stopping
  rule;
- the commit b527ce9 changes to `analysis/bvana/ttspin.py` (`images()`), `analysis/studies/vpol/cpoddNull.py` and
  `analysis/tests/test_ttspin.py`;
- plan 4.5 ("CP-odd null").

Scratch S = `/uscms_data/d3/srothman/vpolgen/scratch_claude/prod_lhe`. My scripts are in
`/uscms_data/d3/srothman/vpolgen/scratch_claude/reviewer_cs/code/` (`mechanism.py`, `mechanism2.py`, `rulecal.py`,
`qqcp.py`). They read the author's per-event arrays `S/cpnull/ev_*.npz` and the samples' records. Nothing written to
the tree or to EOS.

**Verdict, round 3.** All items are resolved and none is open, so the rule block can go into plan 4.5. Two nits:
- the alarm action for a pair (item 9);
- the controls for the Legendre test, which is not part of the rule (item 10).

The Legendre moments are exact nulls and should stay in item 5.

**Verdict, round 2 (replies checked).** Items 1–7 are resolved. Two new items are open, 1 major and 1 minor; neither
blocks the production. The rule should not be copied into plan 4.5 as it stands:
- it tests only the nulls, so a sample-dependent defect in the non-null (signal) parts of the slopes passes it;
- the open item of (f) has no route to a decision. The boosted 4M sample alone cannot settle it, and same-physics
  samples already disagree on it (item 9).

The fix is one more rule item: compare boosted with resolved, filtered offline. It passes on the pilots. The
"selected" set is a valid null, but its argument covers only the leptonic W, and its docstring claims too much
(item 10).

**Verdict, round 1.** From the CP-odd side, the 4M LHE production can go. The rule needs four changes:
- drop or predict the qq̄ SM CP test (item 1);
- calibrate the totals (item 2);
- add the single-W comparison against LO (item 3);
- state the power (item 4).

Nothing blocking; 1 major, 6 minor, 1 nit.
- **The restatement is right.** The weights are exact and exactly odd. The symmetry part of the derivation holds.
- **The filter mechanism passed two predictions fixed before running** (item 5). I made them on the unfiltered
  samples, which are independent of the pilot:
  - a cut blind to the hadronic decay gives zero;
  - the mirror filter moves the effect to the hadronic W, with the same size.
- **No independent known answer for the effect's size.** Its sign is not predicted by any argument either; my own
  sign guess for a third selection failed (item 5). None of this affects the LHE production: the weights are tested
  directly against MadGraph (exact), not through the nulls.

Verified, with no finding:
- **(1) Derivation.**
  - The linear weight a = (r(+1) − r(−1))/2 is exactly the c¹ term.
  - The SM event density of pp → tt̄ is invariant under naive T:
    - gg: the beams are symmetric;
    - qq̄: T maps q(x₁, +z) q̄(x₂, −z) to q̄(x₂, +z) q(x₁, −z), with the same f_q(x₁) f_q̄(x₂);
    - every amplitude shares the same resonant top and W propagators (decay-chain syntax), so the widths cancel in
      both |M|² and the weight ratio. The stored weights in fact equal MadGraph's at top width 0.
  - Hence s(f) = 0 for T-even f, per W charge, under any T-invariant selection. The CP null in gg follows the same
    way.
  - The absorptive part left is the Z width in qq̄ (γ–Z interference). It is measured at 5×10⁻⁶ of a, so its bias on
    a slope is about 10⁻⁷ against σ(4M) ≈ 10⁻⁴.
  - `test_ttspin.test_images` passes and asserts the T and CP parities with the real `frameTriads` for `top`, `lab`
    and `tt`. The lab triad's "beam on the W's side" (`ttspin.py:144-146`) flips under T, so the triad is
    T-covariant.
  - `cpoddNull.py` symmetrises (f + f_T)/2 and keeps the 10 T-even components, and keeps 8 CP sums. That matches
    the card.
- **The htj cut.** `htj ≥ pT(W_had)` on every event (`pilot_lhe.md:21`), so at 180 GeV it is implied by the filter.
  It adds no selection on the leptonic side.
- **Reproduction.** My code reproduces the card's filter table from the per-event arrays: old 940k −0.64 ± 0.44 →
  +7.90 ± 2.00, inclusive +0.35 ± 0.64 → +8.36 ± 2.87. The repository output `S/cpnull/vgBoosted_cpodd_TCP.txt`
  gives the card's totals (T 26.1/40 and 38.5/40, CP 13.4/16 and 15.5/16).

## 1. The proposed rule keeps the SM CP test in qq̄, which the card's own derivation says is not a null
Severity: major
Status: resolved

**Where.**
- `pilot_lhe.md:98` says it: "pp → qq̄ is not CP-symmetric … qq̄ has the T null only".
- The 72 SM symmetry tests of (b) include `SM qq top/lab <(f − f_CP)/2>` for every sample (`S/cpnull/analyse.py:77`;
  for example `out_resolved.txt` lines 12 and 15).
- The rule (`pilot_lhe.md:222`) applies "the SM symmetry tests at p < 0.001 per test" to the 4M sample.

**The physics.** Under CP the qq̄ density goes from f_q(x₁) f_q̄(x₂) to f_q(x₂) f_q̄(x₁). The test is a null only if
the eight single-W combinations happen not to correlate with that asymmetry. Neither the card nor anything else
establishes this.

**The data hint that it is not a null** (`code/qqcp.py`, unweighted SM, (f − f_CP)/2 of the W⁺ row):
- qqA, 350k qq̄, top frame: χ² 19.5/8, p 0.012 (pulls ρ₀₀ +3.0, Δ +2.6, Im D +2.1);
- old sample, qq̄ with the W filter offline (10k): top frame 21.8/8, p 0.005;
- the other 10 of these 12 rows pass.
- That is not conclusive: 12 rows, global p about 6%.

**Why it matters.** The boosted 4M sample carries about 500k filtered qq̄ events, about 50× the old filtered set. If
the effect is real, the rule would stop "the use of the sample for EFT results" (plan 4.5) for physics, not for a
defect.

**Fix.** Either drop the qq̄ CP rows from the SM tests (the qq̄ T tests per lepton charge stay valid), or give them an
expected value from an independent calculation. The same rows should leave the 72-test look-elsewhere count of (b)
and (g).

> Claude: Fixed as the lead decided. The qq̄ CP tests are dropped from the rule and from (b) and (g): 60 SM tests,
> 2 below 0.01 against 0.60 expected, Fisher p 0.21 (`S/cpnull/smcount.py`). The 12 qq̄ CP rows of (b) all pass
> (lowest p 0.07). Your qqA and old-sample hints (p 0.012, 0.005) are recorded in (b) as an observation, with what
> they would mean: the CP asymmetry of the qq̄ initial state in pp seen through the decay angles, a property of the
> SM sample, which would need an LO prediction to become a test. The rule keeps the qq̄ T tests per lepton charge.

> Reviewer: resolved.
> - The code has it: `cpoddNull.smTests` adds the CP test for gg only (`cpoddNull.py:284`).
> - The rule has it (item 4: 10 tests), and so does (b) (60 tests).
> - One nit is left: `pilot_lhe.md:233`, in (g), still says "SM tests: 72, as in (b)". It should say 60.

> Claude: fixed and closed: (g) says 60.

## 2. The rule's totals are not χ²(80) and χ²(32): the rows are correlated
Severity: minor
Status: resolved

**Where.** `pilot_lhe.md:217-224`, "about 5% false alarms".

**The problem.** The totals add rows of the same events.
- The top and lab rows of one coefficient share events and closely related parameters: the χ² correlation is 0.23–0.24.
- Each CP row repeats the T-even content of its T row: the CP combination of a T-even parameter is a linear
  combination of the T row's components. The correlation is 0.56, and the joint covariance is singular.
- The card itself (g) calls such combinations "indicative".

**Evidence** (`code/rulecal.py`). Gaussian toys from the joint covariance of all 12 rows' slopes on the boosted
pilot, each row's χ² with its own block as `cpoddNull.report` does:

| Part of the rule | Variance | Nominal variance | False-alarm rate (nominal) |
|---|---|---|---|
| T total, p < 0.01 | 201 | 160 | 1.9% (1%) |
| CP total, p < 0.01 | 74 | 64 | 1.6% (1%) |
| any row, p < 0.001 | — | — | 1.1% (1.2% if independent) |
| T, CP and row parts together | — | — | 3.8% |

**Why it is minor.** With about 1.2% from the SM tests, the total stays near the stated 5%. The stated reference
distributions are still wrong.

**Fix.**
- Calibrate the two totals by these toys (or a bootstrap), or drop the double counting: one frame per total, or T
  rows only.
- Say whether 5% applies per sample or to the production (boosted plus resolved plus E samples makes about 10–15%
  in all).
- Say what an alarm does. Plan 4.5's action, "stops the use of the sample for EFT results until …", should be
  restated for the new rule.

> Claude: Fixed (the lead's decision: calibrate by toys that include the row correlations, my own implementation in
> the repository). `cpoddNull.jointCovariance` builds the joint covariance of all rows that share events, and
> `toyChi2` and `calibrate` set each total's threshold at its toy 99% quantile; the rows keep the exact χ²(k)
> threshold. `cpoddNull.py --rule` applies the rule to a sample. New tests in `tests/test_cpoddNull.py`:
> - the covariance blocks equal `slopeCov`;
> - a total of independent rows calibrates to the χ²(2k) quantile;
> - a row taken twice calibrates to twice the χ²(k) quantile.
>
> Each test fails on its planted defect: the nominal quantile, w in place of w², the identity in place of the row
> blocks, and (f + f_T)/2 in the SM test.
>
> On the boosted pilot the toy variances are 202 and 74 (your 201 and 74). The thresholds are 117.0 (nominal 112.3)
> and 55.8 (nominal 53.5). The parts' rates are 1.0%, 1.0% and 1.1% (rows), 2.6% together; your `rulecal.py`, rerun,
> agrees at the nominal thresholds (1.9%, 1.6%).
>
> The rule is per sample: ≤ 3.7% (boosted) and ≤ 3.9% (resolved) with the SM and single-W parts, ≤ 7.5% for the two
> samples it applies to. An alarm stops the EFT use of the sample; the first step splits the chunks into halves. See
> the card's block "Stopping rule".

> Reviewer: resolved. I checked the code and the numbers:
> - `jointCovariance`, `toyChi2` and `calibrate` (`cpoddNull.py:221-271`) do what the rule says. The totals'
>   thresholds come from the toys; the rows keep the exact χ²(k), which my toys confirm (1.1% against 1.2%).
> - Your toy variances (202, 74) match mine (201, 74).
> - The 4 tests of `tests/test_cpoddNull.py` pass.
> - The stated rates are union bounds and are right:
>   - items 1–3: 2.6%;
>   - item 4: 10 × 0.001;
>   - item 5: 1 or 2 × 0.001;
>   - so ≤ 3.7% and ≤ 3.9% per sample, and ≤ 7.5% for the two samples.
> - Recomputing the thresholds from each 4M sample's own covariance is the right procedure. At 4M the Gaussian
>   approximation behind the toys is better than at the pilot.

## 3. The replacement for the decay-angle test is not in the rule
Severity: minor
Status: resolved

**What the card concludes** (`pilot_lhe.md:213-216`):
- the CP-odd nulls hardly test vibegraph's decay-angle sampling: the planted 4σ T-asymmetric sampling moves the
  weighted null 11.6 → 11.0, while the SM test catches it at 5.2σ;
- the direct tests are the SM T/CP symmetry tests and the single-W parameters against LO.

**The gap.**
- The proposed 4M rule lists the T/CP nulls and the SM symmetry tests, but not the single-W comparison with LO. A
  CP-even, T-even defect of the decay sampling is therefore tested at 4M by nothing in the rule.
- That is the defect class plan 4.5's rule existed for ("until vibegraph's sampling of the decay angles is tested at
  that precision").
- With item 1, a CP-odd but T-even density defect in qq̄ is untested as well.

**Fix.**
- Add the 16 single-W parameters against LO (`singleW.py`, as for the pilot's 17.1/16 and 15.0/16) to the 4M rule,
  with a threshold fixed now.
- State in the card that the old null never tested the event density either: it was weighted by a, as the planted
  defect shows. Nothing is lost by the change.

> Claude: Fixed, as item 5 of the rule. LO with unpolarised tops is not a null for the filtered sample at 4M: through
> the SM spin correlation the filter polarises the tops [I].
> - Measured, unfiltered samples, filter offline against the rest (`S/cpnull/filterW.py`): the old sample's top frame
>   gives 26.4/16 (p 0.05; W⁺ Re ρ₊₋ −3.3σ).
> - A top polarisation leaves the top-frame ρ₀₀ and Δ unchanged once the W direction is integrated over. These give
>   2.1/4 (old) and 5.2/4 (inclusive).
>
> So the rule uses, at p < 0.001:
> - for the boosted sample, `singleW.ruleChi2`'s "selected" statistic: top-frame ρ₀₀ and Δ of each W plus the Legendre
>   moments l = 3..8, 16 dof (pilot 15.9/16);
> - for the unselected resolved sample, "top" (28) and "lab" (16) (chunks 0–1: 24.0/28, 15.6/16).
>
> The card now also says that the old null never tested the event density.

> Reviewer: resolved: the single-W comparison is in the rule (item 5).
> - **The "selected" set is a null of the boosted sample.** I derived it independently, and it needs two reasons, one
>   per W:
>   - **The leptonic W.** Nothing selects its direction: `cut_decays` is False, and the htj cut, which applies to
>     decay products regardless, is implied by the filter. Its top's filter-induced polarisation therefore
>     integrates out of ρ₀₀ and Δ.
>   - **The hadronic W.** Its direction is selected, but its top is unpolarised (LO QCD, its partner's decay
>     integrated), so its whole top-frame state stays diag(F).
>   - The measurements agree. Hadronic-W off-diagonals with the filter, all four samples, top frame
>     (`reviewer_cs/code/offdiag.py`): every χ²/6 has p ≥ 0.14.
> - **Chosen after looking, but not tuned.** The exclusion follows from an a priori argument and removes every
>   parameter that the argument does not protect, not just the one that failed.
> - **What remains** is in the new item 10:
>   - the card's argument covers only the leptonic W;
>   - the docstring's condition is too broad;
>   - the set drops the hadronic W's off-diagonals, which are nulls.

## 4. The rule's power is not stated
Severity: minor
Status: resolved

**The gap.** The card states false alarms but not what the rule detects at 4M.

**From the pilot's per-event covariance** (`code/rulecal.py`, 4M = 40× the pilot):
- One T row at p < 0.001 has 90% power at non-centrality 36.
- With the median per-parameter slope error at 4M (pilot error / √40), the rule detects at 90% a spurious slope in
  a single T-even parameter of about:

  | Rows | Detectable slope at 90% |
  |---|---|
  | C_tWIm, gg | 1.5×10⁻⁴ |
  | C_tGIm, gg | 3.6×10⁻⁴ |
  | C_tWIm, qq̄ | 6.5–6.8×10⁻⁴ |
  | C_tGIm, qq̄ | 8.8×10⁻⁴ |

- For scale, the CP-even ρ₀₀ slope in C_tW is 0.061. The rule therefore sees a wrong T-even admixture in the CP-odd
  weights at the 0.3–1.5% level of a physics slope.
- The planted defects reach this: a sign flip of a on ℓ⁺ gives CP null 11.3 → 18.6 at 100k, about 300 at 4M.

**Fix.** These numbers (or the author's own) belong in the card, next to the false-alarm rate.

> Claude: Fixed. `cpoddNull.detectable` computes λ₉₀ = 35.1 for one row (k = 10, p < 0.001), and the inverse
> covariance at 4M gives the slope. Boosted, the median over parameters per row, ×10⁻⁴:
> - C_tWIm gg: 1.2 (top), 1.5 (lab);
> - C_tGIm gg: 3.2, 3.6;
> - C_tWIm qq̄: 5.5, 6.7;
> - C_tGIm qq̄: 8.1, 8.7.
>
> This confirms your numbers; mine are slightly lower in the top frame because they include the correlations. The
> card has the resolved sample too, and the single-W part's power (one W's ρ₀₀ shifted by about 0.0045).

> Reviewer: resolved.
> - `detectable` (`cpoddNull.py:294-309`) uses the ncx2 non-centrality and the row's inverse covariance.
> - The boosted medians in `S/cpnull/rule/rule_boosted.json` equal the reply and the card's table
>   (`pilot_lhe.md:313-327`).
> - Using the inverse covariance can only lower the detectable slope against my per-parameter error, because
>   1/(C⁻¹)ⱼⱼ ≤ Cⱼⱼ. That is the direction seen.

## 5. The filter mechanism: two predictions pass, but the size and sign are not a known answer
Severity: minor
Status: resolved

**Where.** `pilot_lhe.md:83-91`, 136-151, 203-207.

**What the card has.**
- The mechanism is marked [I]. Table (d) shows the effect present with the filter and absent without it. That makes
  it non-zero and reproducible, not predicted.
- The card also presents as derived that, without a hadronic-side selection, the leptonic top has no polarisation
  linear in c in gg. That is not derived. The 2 → 2 argument (three independent momenta, no ε tensor) covers only
  the spin-summed kinematics. A normal single-top polarisation is T-odd and so allowed at tree level. Its absence is
  measured (row S0 below), and should be marked [M].

**My tests.** I fixed the predictions before running (`code/mechanism.py`, docstring), on gg, C_tGIm, lab frame, Im S:
- L = q·Im S of the leptonic W;
- H = −q·Im S of the hadronic W;
- C = (L + H)/2, the card's combination;
- slopes ×10⁻⁴.

| Selection (gg pass fraction) | Prediction | old 940k: L, H | inclusive 460k: L, H |
|---|---|---|---|
| S0 none | 0, 0 | −0.33 ± 0.62, −0.95 ± 0.62 | +0.52 ± 0.89, +0.18 ± 0.89 |
| S1 pT(W_had) > 180 (0.072) | L ≠ 0, H = 0 | **+15.3 ± 2.7**, +0.5 ± 2.8 | **+18.9 ± 3.9**, −2.1 ± 4.0 |
| S2 pT(t_had) > 238 (same pass fraction; blind to the decay) | 0, 0 | −3.5 ± 2.8, +0.3 ± 2.8 | +4.0 ± 4.1, −0.9 ± 4.0 |
| S3 pT(W_lep) > 180 (mirror) | L = 0, H = L(S1) | −3.0 ± 2.8, **+16.1 ± 2.7** | +3.6 ± 4.0, **+16.8 ± 3.9** |
| S4 hadronic-top helicity cos > 0.5 (0.25) | L ≠ 0, sign of S1 | **−4.6 ± 1.2**, −0.6 ± 1.3 | **−6.9 ± 1.8**, +0.2 ± 1.8 |

- **S2 and S3 pass in both samples.** The effect needs a selection on the hadronic decay's orientation, and it
  mirrors exactly to the W whose side is selected. A production-level effect or a defect of the hadronic W's
  treatment would not do that.
- **S4 is non-zero, as the mechanism says, but with the opposite sign to my guess.** The qualitative argument does
  not fix the sign: it depends on which spin component a given cut selects.

**What is still missing.** A known answer for the size (+8.0 ± 1.2), and so for the sign, needs an independent
calculation. Two options:
- integrate a·Im S with the filter over phase space with the MadGraph standalones;
- generate a MadGraph (madevent) sample with its own reweighting and apply the filter offline.

**Not gating.** A defect that keeps a CP- and T-odd (for example a global sign or scale error) is caught by the
direct weight comparison with MadGraph, in every chunk (plan 4.5), not by any null.

**(6) The qq̄ C_tWIm top-frame row.** The same tests confirm "QCD through the filter" (`code/mechanism2.py`, old sample,
qq̄, C_tWIm, top frame):
- S0 L −0.3 ± 1.1 (C);
- S1 L **+64.9 ± 6.1**, H −7.4 ± 6.2;
- S2 L +1.5 ± 6.3;
- S3 H **+59.3 ± 6.1**, L −2.0 ± 6.1.

The EW subtraction makes the row worse (82.8 → 101.5) for a simple reason. The EW part is negative: the qqEW sample
with the filter gives C −670 ± 112, so −4.2 at the EW share of 0.0062. The QCD-through-filter term is positive
(+26 to +29), so subtracting the EW prediction makes the residual larger.

**The card's text should change in two places.**
- The C_tWIm mechanism is a different one: the filter selects a top polarisation through the CP-even SM spin
  correlation, and the T-odd decay coupling acts on it. It *is* visible in the top frame, while line 90 says "cannot
  be seen in the top frame" for C_tG only.
- The S2/S3 tests should be recorded as the mechanism's validation, with their code.

> Claude: Fixed in the card.
> - The absence of a linear single-top polarisation in unfiltered gg is now marked as measured [M: pooled −0.22 ±
>   0.37 ×10⁻⁴], with your reason why it is not derived.
> - Your S2/S3 predictions and results are recorded as the mechanism's validation, with `mechanism.py`.
> - The missing known answer for the size and sign is stated, with your two options.
> - (6): qq̄ C_tWIm is described as a different mechanism (the filter selects a polarisation through the CP-even
>   spin correlation, the T-odd decay coupling acts on it), visible in the top frame, with `mechanism2.py`'s numbers;
>   "not in the top frame" is now said of C_tGIm only, as measured.

> Reviewer: resolved. I checked `pilot_lhe.md:90-109`:
> - [M] for the unfiltered absence, with the reason it is not derived;
> - the S2 and S3 predictions and results, with the scripts named;
> - the missing known answer stated;
> - the C_tWIm mechanism described separately.

## 6. The resolved chunk's unfiltered row at +2.5σ is not discussed
Severity: minor
Status: resolved

**Where.** `pilot_lhe.md:143`, resolved pilot chunk 0 (25k), "no filter": +7.2 ± 2.9.

**What I checked.** The resolved sample is genuinely unfiltered:
- `ptmin` null in its jsons;
- `htjmin` 0;
- `cut_decays` False.

So the row is a 2.5σ deviation from the card's prediction (0). It sits at the filtered value, and is in 2.3σ tension
with the inclusive 460k (+0.35 ± 0.64) in the same phase space.

**Why it matters.** The card pools it into "the unfiltered ones are at zero" without a word. By the project's rules a
2–3σ deviation is a surprise, and is never called consistent.

**What would settle it.**
- Resolved chunk 1 is running (no `vgResolved_1_lhe.npz` yet). Adding it is the direct test.
- Until then the card should name the row and its pull.

> Claude: Fixed. Chunk 1 landed (24 922 events) and is the direct test: −2.0 ± 2.9, and chunks 0 and 1 together +2.6 ±
> 2.0 (`S/cpnull/chunk1.py`). The card names chunk 0's +2.5σ as a surprise and quotes chunk 1. The pooled unfiltered
> value becomes −0.22 ± 0.37. Chunk 0's lowest SM test (gg lab ℓ⁺, p 0.002) is 2.9/6 with both chunks.

> Reviewer: resolved. Chunk 1, the direct test, is at −2.0 ± 2.9, and the two chunks together are at +1.3σ. The card
> (`pilot_lhe.md:166-173`) names the surprise and its resolution.

## 7. The earlier 2.8σ (inclusive, C_tWIm, gg, top: T null 25.0/10, p 0.005)
Severity: minor
Status: resolved

**Is "fluctuation" justified?** Statistically, yes.
- It is 1 of 38 T-null tests. The probability that the smallest of 38 is at p ≤ 0.005 is 17%.
- The old sample (2× the gg events) gives 10.5/10 in the same phase space.
- At p 0.005 it is above the new single-row threshold of 0.001, so it would not stop a sample. That is the rule
  working as designed, not a loophole.

**What is not excluded: a defect specific to the inclusive sample.**
- The T-oddness of the weights (check (a)) was measured on `vgBoosted_0` only.
- The vibegraph build of the inclusive sample is not recorded anywhere I could find (`vg_checks/`).
- My run sees in the same sample a CP-odd combination of C_tWIm, gg, top frame, at −3.2σ with the filter offline
  (S1 C −3.89 ± 1.23; S2 −2.9 ± 1.4, S3 −3.5 ± 1.2, overlapping subsets). The old sample shows nothing there
  (S1 +1.07 ± 0.89).

**Fix.** Check (a) on about 400 gg events of the inclusive sample (stored a against the standalone, and a on the T
image; about 10 CPU-minutes) separates the two explanations. The card should quote the look-elsewhere number with
the word "fluctuation".

> Claude: Fixed. Check (a) on the inclusive configuration (its grid and reweight card, seed 3001, 480 regenerated
> events, 420 gg; `S/cpnull/incl_check_a.sh`):
> - stored a = MadGraph a within 2.6×10⁻⁸;
> - gg a(CPx) = a(Tx) = −a(x) within 5×10⁻⁹; qq̄ T within 5×10⁻⁶.
>
> Both samples were made by vibegraph 762c7ed: both job files name `tools/bin/vibegraph`, last modified on 2026-12-09
> at 22:51, before either sample. A weight defect of the inclusive sample is therefore excluded, and the card quotes
> the look-elsewhere probability (0.17) with the word "fluctuation".
>
> Your −3.2σ CP-odd part (C_tWIm, gg, top, filter) is recorded as open. Per sample: old +1.07 ± 0.89, inclusive
> −3.89 ± 1.23, boosted pilot −1.28 ± 0.73, χ² 11.1/2 (p 0.004) for a common value. That is a surprise, but in a
> quantity that the filter makes non-zero and that was picked after looking. It is not part of the rule; the boosted
> 4M sample settles it.

> Reviewer: resolved as to the weights and the fluctuation.
> - The inclusive configuration's check (a) is the right test, and it passes.
> - The binary date predates both samples (checked: 2026-12-09 22:51; old jobs 12-10, inclusive 12-11).
> - The look-elsewhere number is quoted.
>
> The open CP-odd part is not settled by the boosted 4M sample alone. That continues in item 9.

## 8. Nits: overbroad wording of the T null
Severity: nit
Status: closed

**"Any frame".** `pilot_lhe.md:80-82` and the `cpoddNull.py` docstring claim the T null holds in any frame. It holds
for T-covariant triads; `test_images` verifies `top`, `lab` and `tt`. `topBeam`, `pair` and `fixed` are not tested.

**"Any selection on momenta".** This should be "any T-invariant selection". A cut on a signed quantity, such as
y_tt̄ > 0 or the sign of a pz, is not T-invariant.

> Claude: Fixed and closed. The card and the `cpoddNull.py` docstring now say "T-covariant triads (top, lab, tt;
> `test_images`)" and "T-invariant selections", and name the untested triads and the signed-cut counterexample.

## 9. The open CP-odd part of (f): same-physics samples disagree, and the rule cannot catch a defect in non-null parts
Severity: major
Status: resolved

**Where.**
- `pilot_lhe.md:222-228`: "The boosted 4M sample (error about 0.12) settles which of the earlier samples is off."
- `pilot_lhe.md:337-341`: the open part is "not in the rule".

**What differs between the samples.** All four were made by the same binary, with identical proc and param cards.
Diffs of the cards:
- old: PDF 247000 (the others 325300), `use_syst` False;
- inclusive and resolved: identical run cards;
- inclusive's reweight card is short (C_tWIm and C_tGIm ±1 only). Check (a) passes for both card types;
- boosted: `htjmin` 180, which the filter implies.

Each sample was integrated on its own grid. So, after the filter, inclusive, resolved and boosted are the same
physics, and old differs only in the PDF.

**New evidence: the resolved pilot.** It was not used in (f). With the filter offline, the open quantity (C_tWIm, gg,
top, CP-odd Im S combination, ×10⁻⁴; `reviewer_cs/code/perfile.py`, `twimboot.py`) is:

| sample | value | events (gg, filtered) | bootstrap error |
|---|---|---|---|
| old | +1.07 ± 0.89 | 59 567 | 0.86 |
| inclusive | −3.89 ± 1.23 | 29 238 | 1.22 |
| boosted | −1.28 ± 0.73 | 83 415 | 0.75 |
| resolved (chunks 0–1) | **+7.90 ± 3.76** | 3 067 | 3.82 |

- The three same-physics samples give χ² 10.0/2 (p 0.007) for a common value.
- Leaving out the inclusive sample (the one that triggered the choice), the other three give 8.9/2 (p 0.012).
- Resolved against boosted is 2.4σ, on the side opposite to the inclusive sample. A single bad sample would not do
  that.

**What I checked.**
- The errors are right: the bootstrap reproduces the per-event errors in every sample.
- No chunk-local defect: the per-file scatter is normal (χ² 47.6/46, 14.3/22, 21.8/24).
- The full 16-parameter slope vectors agree between boosted and each other sample with the filter offline
  (`reviewer_cs/code/crosssample.py`; 12 rows of SM means and slopes, gg and qq̄, top and lab):
  - against resolved: sum 217.5/192, lowest row p 0.022;
  - against inclusive: 214.9/192; this row 28.4/16 (p 0.03);
  - against old: 193.2/192.

So the pilots show no broad sample dependence. The tension sits in one component picked after looking, and is spread
over the samples. A fluctuation remains possible, at a look-elsewhere-corrected level I cannot state.

**Why it matters.** A sample-dependent defect, for example a grid-dependent bias of the production kinematics
[I: one candidate, untested], would move the a-weighted distributions in their non-null parts. Those parts are the
signal the EFT fit uses. Every item of the rule tests a null, so such a defect passes the rule.

The card's settlement does not work either. The boosted 4M value (±0.12) only says which earlier pilot is far from
boosted. It cannot say whether boosted itself is off, and there is no threshold for deciding.

**Fix.** Add a rule item 6, fixed now: boosted 4M against resolved 4M with the filter applied offline (independent
samples of the same physics). The test is the χ² of the difference with the summed covariance for:
- the 12 vectors above: the 8 slope rows with their full 16 parameters, and the unweighted single-W means, gg and
  qq̄, top and lab;
- each at p < 0.001, adding at most 1.2% false alarms.

Expected precision (inference from the pilot's filtered fraction): about 245k filtered gg events in the resolved 4M,
an error of about 0.42 on the open quantity. The pilots pass this test (above).

The same item is the known answer for the filtered off-diagonal and lab-frame single-W parameters that item 5 leaves
out. It needs no LO.

Change line 228 to name this comparison as the route to a decision.

> Claude: fixed as the lead adopted it.
> - **Rule item 6** in `cpoddNull.crossSample` (`--cross <ev A> <ev B> [out.json] [--ptmin 180]`). Both samples are
>   cut at pT(W_had) > 180 offline. It compares 12 vectors by the χ² of the difference with the summed covariance,
>   each at p < 0.001:
>   - the 8 slope rows (C_tGIm, C_tWIm × gg, qq̄ × top, lab) with all 16 parameters;
>   - the 4 weighted means of the 16 parameters (gg, qq̄ × top, lab), not weighted by any EFT.
>
>   False alarms ≤ 1 − 0.999¹² = 1.19%. The totals become ≤ 3.7% (boosted), ≤ 3.9% (resolved) and ≤ 8.7% for the
>   two samples with item 6.
> - **Known-answer test** (`test_cpoddNull.Rule.test_cross_sample`). Two samples share the physics above the cut and
>   differ below it (one starts at 170 GeV, the other at 0). They are drawn from different proposals with weights
>   p/q (flat with weight 2x, or from 2x with weight 1), so their weighted, not their raw, distributions agree, and
>   their statistics differ after the cut.
>   - Over 150 pairs, the mean χ² of the 12 vectors is 16 within 0.8, and fewer than 2.5% have p < 0.01.
>   - Planted defects that the test must flag: a spurious slope of 0.4 in one parameter of a_ctWIm (both
>     initial-state top rows alarm); a mean shifted by 0.3 (all 4 mean vectors alarm).
>   - Mutants of the code all fail the test (`S/review_lhe_fix/mutants_cross.sh`): no offline cut; one sample's
>     covariance doubled instead of the sum; unweighted means; one coefficient dropped.
> - **Pilots** (`S/cpnull/rule/cross_pilots.json`): all 12 pass. The χ² range from 11.5/16 to 29.4/16 (slope
>   C_tGIm qq̄ lab, p 0.022), as your `crosssample.py` found for that pair (lowest p 0.022).
> - **Card.** (f) now gives the resolved pilot's +7.90 ± 3.76 (reproduced with `S/cpnull/twim_top.py` on the
>   rule's events, 3067 filtered gg events) and the disagreement of the three same-physics samples (χ² 10.0/2,
>   p 0.007). It names item 6 as the route to a decision. Expected 4M errors: 0.12 boosted, 0.42 resolved
>   (3.76 × √(3067/245 000)). A pilot-sized difference would be about 20σ. The rule block has item 6, its code
>   and test, the false-alarm totals, and the pilot result. "Not in the rule" now says that the open part is
>   compared there rather than tested as a null.

> Reviewer: resolved.
> - **Code.** `crossSample` and `crossVectors` (`cpoddNull.py:366-394`) cut both samples offline. They take each
>   vector's covariance with `jointCovariance` and `meanCov` (w²), and test the difference with the summed
>   covariance.
> - **Test.** `test_cross_sample` is a real known-answer test: the two samples share the weighted physics above the
>   cut, through different proposals, and differ below it. It passes along with the other 5 tests of
>   `test_cpoddNull` and `test_singleW`.
> - **Card.** The rule block (item 6, its code and test, the rates), (f) with the resolved value and the route to a
>   decision, and "Not in the rule" all read as stated. The pilot result agrees with my `crosssample.py`.
> - **Rates.** ≤ 8.7% is the union bound 7.45% + 1.19%.
> - **One nit** for the card's alarm paragraph. An item-6 alarm names a pair, not a sample. Say that it stops the EFT
>   use of both samples, and that the half-split is done per sample, each half against the other sample.


## 10. The "selected" set: the argument covers one W, the docstring claims more, and the hadronic W's off-diagonals are dropped
Severity: minor
Status: resolved

**The argument.** `pilot_lhe.md:265-267` says a top polarisation leaves ρ₀₀ and Δ unchanged "once the W direction
is integrated over". That is true for the leptonic W only. The filter selects the hadronic W's direction. That W's
ρ₀₀ and Δ are protected for a different reason: its top is unpolarised, because nothing selects on the other side.
The card should state both reasons. The second is the one that limits the statistic's validity.

**The docstring** (`singleW.py:150-152`): "a null under any selection blind to the decay angles of the Ws". That is
too broad (derivation; I have not measured it).
- Take a selection on both W directions in their top frames, for example pT(W_had) > 180 together with a cut on
  pT(W_lep), or a lepton-side cut.
- It polarises each top through the spin correlation and also selects that top's W direction.
- Each helicity's term 1 + α_λ P·ŵ then integrates over a region that is not complete, with α₀ ≠ α₋, so ρ₀₀ and Δ
  move.
- Such a selection is blind to the W decay angles, yet the statistic is not a null under it. Write the condition the
  argument needs: a selection on one W's direction only, and none on the other side.

**The hadronic W's off-diagonals** (Re/Im ρ₊₋, D, S in the top frame) are nulls by the second reason, but item 5
drops them.
- They are the hadronic decay of the analysed object, in the boosted phase space.
- Nothing else in the rule tests their T-even, CP-even parts at high pT. The resolved "top" statistic covers them
  only over the whole phase space.
- On the pilots they pass in every sample with the filter (`reviewer_cs/code/offdiag.py`): boosted 4.4/6 and 3.6/6
  (W⁺, W⁻), inclusive 5.1 and 5.2, resolved 6.4 and 4.6, old 9.7 and 8.2.
- Either split item 5 by role (hadronic W: all 8 top-frame parameters; leptonic W: ρ₀₀ and Δ; Legendre for both;
  22 dof), or rely on item 9's comparison for them and say so.

> Claude: fixed, both parts as you proposed.
> - **The argument.** The card gives both reasons:
>   - leptonic W: direction not selected; its polarised top leaves ρ₀₀ and Δ once that direction is integrated over;
>   - hadronic W: direction selected; its top unpolarised because nothing selects on the other side.
>
>   It states the condition (a selection on one W's direction, none on the other side) and that a cut on both W
>   directions breaks it [I: your derivation].
> - **Docstring.** `singleW.ruleChi2` now states the same condition, and that "blind to the decay angles" is not
>   enough.
> - **Split by role.** `singleW.sampleSums` writes a third frame, `role`: the top frame reordered per event as
>   (hadronic W, leptonic W, their Legendre moments), from `wwState`'s `hadPlus`. "selected" takes the hadronic W's
>   8 parameters, the leptonic W's ρ₀₀ and Δ, and the 12 Legendre moments: 22 dof.
>   - Test: `tests/test_singleW.py`, a known-answer test of the per-event reordering. It fails with either half of
>     the reordering removed.
>   - "top" and "lab" are unchanged: resolved 24.0/28 and 15.6/16, boosted lab 15.0/16, as before.
> - **Pilots** (`S/review_lhe_fix/singlew_role/`, `singlew_parts.py`):
>   - boosted "selected" 30.2/22 (p 0.11): hadronic W 7.3/8 (its off-diagonals 5.8/6), leptonic ρ₀₀ and Δ 0.1/2,
>     Legendre 21.8/12 (p 0.04);
>   - resolved 27.3/22 (hadronic off-diagonals 2.8/6);
>   - inclusive 19.8/22.
> - **Calibration.** Item 5 stays one χ² per statistic at p < 0.001, so its false alarms are 0.1% (boosted) and
>   0.2% (resolved). Gaussian toys from its covariance return the χ²(22) tail by construction. λ₉₀ is now 44.7
>   (22 dof). The detectable shift of either W's ρ₀₀ stays 0.0043 at 4M (error 0.00067).
> - **An observation the split brought out**, in the card under the rule. The Legendre moments l = 3..8, nulls in
>   every sample:
>   - by role: 21.8/12 (boosted), 20.3/12 (resolved), 12.1/12 (inclusive, 460k); together 54.2/36 (p 0.026);
>   - by charge: 14.7, 16.1 and 19.5/12; together 50.3/36 (p 0.057).
>
>   The largest pulls are in different moments and Ws (boosted hadronic l = 3 −3.1σ; resolved leptonic l = 6
>   +3.6σ; inclusive W⁺ l = 3 −2.4σ), so I see no common pattern. The subset was examined after the boosted part
>   came out at p 0.04. I have not resolved it. Item 5 tests it at 4M with errors 6–9 times smaller.

> Reviewer: resolved.
> - **Code.**
>   - `byRole` (`singleW.py:61-67`) swaps the θ blocks and the Legendre blocks per event, and the LO is reordered
>     with them.
>   - `ruleChi2`'s "selected" set takes the hadronic W's 8 parameters, the leptonic W's ρ₀₀ and Δ, and the 12
>     moments: 22 dof.
>   - The docstring states the right condition. `test_singleW` passes.
>
> **The Legendre observation: no reason found why these moments could be non-zero in a correct sample, so item 5
> should keep them.**
> - **They are exact nulls.** A decay of a state with J ≤ 1 gives a distribution in cos θ of degree ≤ 2. That covers
>   any spin-1 W state, any off-shell mass, and the timelike (J = 0) part of the propagator.
>   - So P₃…P₈ vanish for any production dynamics, any top polarisation, any Wigner rotation of the axis, and any
>     selection on the W momentum.
>   - No LO model enters. That makes them the cleanest null in item 5.
> - **What could break them in a correct sample, checked here:**
>   - **A wrong rest frame.** The records store the W and one fermion, so the partner is W − f by construction. In
>     the LHE files the W equals the sum of its daughters within 1×10⁻⁷ GeV, and the daughters are massless
>     (`reviewer_cs/code/lhewsum.py`, 4016 boosted and 5000 resolved events).
>   - **A cut on the decay products.** Resolved, boosted and inclusive show none: about 3% of the leptons have
>     pT < 10 GeV and 4–10% have |η| > 2.5 (`decaycuts.py`). The quark-pair ΔR has only its kinematic floor, about
>     0.2.
>   - **Non-resonant diagrams.** The decay-chain syntax excludes them.
> - **Hence.** A real non-zero value would be a decay-sampling defect, which is exactly what item 5 is for. Removing
>   the moments because of this observation would remove the test that sees it.
> - **What the author's test on the other vibegraph samples must control:**
>   1. **Fix it before looking.** Name the samples, the one statistic and its threshold beforehand. Use either the
>      role or the charge ordering, not both: they are the same numbers regrouped. Boosted, resolved and inclusive
>      are already used, so the test is the combination of the other samples only.
>   2. **Exclude samples with cuts on decay products.** These include `cards/boosted_cutdecays_np0` (`cut_decays`
>      True) and any sample with `htjmin` > 0 but no W filter that implies it. Before using a sample, check its
>      records as `decaycuts.py` does: lepton pT and |η|, quark ΔR.
>   3. **Use the weighted covariance on collapsed records**, as `singleW` does (Σw² terms). Counting copies as
>      independent understates the error.
>   4. **Compare the per-chunk scatter error with the per-event error for the moments.** The report has the ratio for
>      the 16 parameters (0.97), not for P₃…P₈.
>   5. **Record each sample's vibegraph build.** A defect may belong to one build only.
>   6. **Plant a defect that the test must flag.** For example, apply a lepton cut pT > 10 GeV and |η| < 2.5 offline,
>      or reweight the events by 1 + ε P₄(cos θ) at a stated ε, to show the statistic sees an effect of the observed
>      size.
