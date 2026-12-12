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

**Verdict.** From the CP-odd side, the 4M LHE production can go. The rule needs four changes:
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
Status: answered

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

## 2. The rule's totals are not χ²(80) and χ²(32): the rows are correlated
Severity: minor
Status: answered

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

## 3. The replacement for the decay-angle test is not in the rule
Severity: minor
Status: answered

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

## 4. The rule's power is not stated
Severity: minor
Status: answered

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

## 5. The filter mechanism: two predictions pass, but the size and sign are not a known answer
Severity: minor
Status: answered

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

## 6. The resolved chunk's unfiltered row at +2.5σ is not discussed
Severity: minor
Status: answered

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

## 7. The earlier 2.8σ (inclusive, C_tWIm, gg, top: T null 25.0/10, p 0.005)
Severity: minor
Status: answered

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

## 8. Nits: overbroad wording of the T null
Severity: nit
Status: closed

**"Any frame".** `pilot_lhe.md:80-82` and the `cpoddNull.py` docstring claim the T null holds in any frame. It holds
for T-covariant triads; `test_images` verifies `top`, `lab` and `tt`. `topBeam`, `pair` and `fixed` are not tested.

**"Any selection on momenta".** This should be "any T-invariant selection". A cut on a signed quantity, such as
y_tt̄ > 0 or the sign of a pz, is not T-invariant.

> Claude: Fixed and closed. The card and the `cpoddNull.py` docstring now say "T-covariant triads (top, lab, tt;
> `test_images`)" and "T-invariant selections", and name the untested triads and the signed-cut counterexample.
