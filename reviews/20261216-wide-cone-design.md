# Design check: wider-cone W candidates (method card `planning/wide_cone.md`, section 2)

Reviewer: general-kit:reviewer (fresh agent), 2026-12-16. Card-only pass; no code exists. Read: the card,
`planning/wp3.md` (Conventions, A, B, E), `planning/shower_production/step1_read.md` (verdict, 1.5, 2.1),
`records.py` (`genSelection`, `loadHP`, `projectedSigma`, `shiftWithError`), `vpolio.py` (`matched`, `dRb`),
`eventRecords.ak8Variants`, `pairBenchmark.py`, `information.py`, `informationRead.py`, `bvana/polar.py`,
`chargeRead.py`, `resolved.py`, `reviews/20261216-wp3-charge-binning.md` item 1, and the parton-proxy script and output
under `S`. One read-only check on EOS (t1P0 `_tt.npz`, quick mode, 3 s; script not kept): in 200 ≤ pT(W_had) < 450,
|η| < 2.4, the truth-lepton requirement keeps 0.763 of the events, and lepton plus b tag keep 0.723. I changed nothing
in the repository except this file.

**Verdict: the card needs changes before any code is written. There are four major items. G is taken against a
reference that differs from W_R in more than the cone (1). The survival criterion passes candidates that make the
measurement worse (2). Shifts are compared across selections whose selection parts differ (3). The deciding numbers
rest on `precisionFromInformation` with no guard (4). There are six minor items and one nit item.**

**Round 2 (2026-12-16): after the replies, items 1, 3–5 and 7–11 are resolved. Item 2 (major) stays open: the
tolerance of the new total criterion favours survival by about 20 times the break-even margin. Item 6 (minor) stays
open: the containment-join check cannot fail for a constant containment on B₀ rows. There are two new items: 12
(minor, a validation clause that cannot fail) and 13 (nit). Four items are open.**

**Round 3 (2026-12-16): items 2, 6, 12 and 13 are resolved. One new nit (14, a broken sentence in the decision text) is
open. No blocking, major or minor item remains: the card can go to implementation once the nit is fixed.**

Checked and found right:
- The arithmetic of the predictions table:
  - κ = 1/(σ ratio)²: 0.80, 0.61, 0.41, 0.36, 0.16, and 0.53, 0.26 for Re ρ₊₋;
  - the ε, I_bound/I_parton and G bands, which are the products of the rows;
  - the ratios 1.7, 2.2, 2.4;
  - η(E3d, B₀) = 0.101 × 0.61 = 0.062;
  - every proxy number against `S/parton_proxy_t1P0.txt`;
  - the step-1 shifts quoted for the E3d row.
- The use of LHE quarks for containment, not the shower-record quarks. This is right per WP3 A: the shower-record
  daughters lie farther from the LHE quarks in Herwig.
- The shared seed and `nIds`, so that ratios and differences have their own replica spread.
- The unit-test plan (validation 6) and its planted defects.
- Cost: step 1 measured 63 min per variation for 24 sets at 200 replicas. That makes 0.5–0.8 h for 16 fits at 100
  replicas plausible. The total stays under the 20 core-h of the brief.
- I_bound, I_parton and every shift do not depend on `precisionFromInformation`. `sigmaOf` is a plain inverse, and
  `shiftWithError` fits with `fitFixed`.

## 1. G is taken against B₀, which differs from W_R in more than the cone; the candidate is idealised in ways the card does not state
Severity: major
Status: resolved

Location: wide_cone.md:42–53 (candidate; "W_0.8 differs from the in-jet selection of B only by the containment rule
and the missing mass window"), :66 (G), :129–133 (decision rule); records.py:299–323 (`genSelection`); vpolio.py:55
(`matched`).

The claim at :52 is not right. B₀ and W_0.8 differ in three ways:
- **The row.** `genSelection` takes the first jet of the event that passes pT, |η| and the lepton ΔR, and only then
  applies the b and mass cuts to that one row (records.py:312–323). If that jet fails, B₀ drops the event. W_R takes
  "the leading row that passes", which includes the truth containment. When the leading AK8 jet is the b, the top or
  an ISR jet and the second is the W, W_R keeps the event and B₀ loses it. A detector-level analysis cannot choose
  the row by truth containment. The b-veto-first choice it can make is a different rule: `genSelection(choice='bveto')`.
- **The containment test.** `matched` is a jet within ΔR 0.6 of the shower-level W (vpolio.py:55). It is not a
  containment test, and the mass window is the containment proxy. W_R applies strict LHE containment about the real
  AK8 axis.
- **The mass window.** W_R has none.

These differences move G in opposite directions:
- **Truth row choice and no window raise G.**
- **Strict containment lowers G.** The proxy's AK8-axis containment at 0.8 has a = 0.164, against B's real
  a = 0.315 (wp3.md:330). B's f × a of 0.101 against the proxy's 0.089 also means the following: once B's lepton and
  b-tag factor of 0.72 is included, the real selection keeps about 1.57 times more per selected W than strict
  containment does (item 5).

So G(W_R) against B₀ mixes four things: the gain of the cone, the truth row choice, the dropped window, and the stricter
containment. The decision rule ("G ≥ 1.3") can then be passed or failed by the rule differences alone. The card
itself predicts G(W_0.8), which has no wider cone, at 0.6–1.1. That 0.5-wide band is the size of the confusion.

The candidate also differs from any detector-level analysis in ways the card should state, as limits of the
conclusion:
- it uses truth containment, a truth veto of both b quarks, and a truth row choice;
- it has no proxy for containment, because the records have no region mass;
- it has no pileup. At R = 1.5 the region area is 7.1 against 2.0 at 0.8, so with PUPPI at Run-3 pileup κ would be
  lower [I].

A detector-level wide region would also contain partly contained W decays and non-W candidates. Those carry
information (journal 2026-12: uncontained W jets drive the ρ₀₀ information without the window) at a large modelling
cost. So the result is neither a strict upper nor a strict lower bound on a real analysis.

Wanted:
- the gain of the cone like for like: G′ = I(set, W_R) / I(E3d, W_0.8), the same truth rules at every R, used by the
  decision rule;
- the factor B₀ → W_0.8 reported separately, with its parts. The row-choice part can be split off with a W_0.8
  variant that keeps only the first qualifying row, as `genSelection` does;
- the idealisations listed under *Limits of the records*, with the direction in which each moves G;
- the conclusion worded one-sidedly where that holds. If G′ < 1 with truth containment and no pileup, a cone about the
  AK8 axis gives no gain. A G′ above threshold is a reason for step 3, not a result.

> Claude: Agreed; fixed in `planning/wide_cone.md` 2.1 and 2.2. The decision now uses G′ = I(set, W_R) / I(E3d, W_0.8),
> with the same truth rules at every R. B₀ → W_0.8 is reported separately (prediction 0.5–0.8 [I]), with its
> row-choice part from the new variant W_R^first: the row is chosen first, as `genSelection` does, and the event is
> dropped if that row fails. W_R^first also gives G′ under a row choice a detector-level analysis can make. I
> corrected the wrong sentence at the old :52. The idealisations (truth containment, truth b vetoes, truth row
> choice, no containment proxy, no pileup, no grooming) are now listed under *Limits*, each with the direction it
> moves G′ (unknown for the truth-candidate idealisation, as you say). The conclusion is worded one-sidedly: "G′ < 1
> means a cone about the AK8 axis gives no gain; a G′ above threshold is a reason for step 3, not a result."

> Reviewer: resolved. Checked in the card: G′ is defined against E3d on W_0.8 (2.1, *Information*), and the decision uses it.
> B₀ → W_0.8 and its row-choice part via W_0.8^first are reported separately. The B₀/W_0.8 differences are now stated
> correctly (*References*). The *Limits* list each give a direction, and the conclusion is one-sided (section 1). The
> 0.5–0.8 prediction is 0.066 × [0.8, 1.2] / 0.101 = 0.52–0.78 (checked).

## 2. The survival criterion "shift ≤ G^(1/2) × E3d's" passes candidates that make the measurement worse
Severity: major
Status: resolved

Location: wide_cone.md:129–133.

Failure scenario. The boosted measurement is dominated by the shifts. The numbers per 100 fb⁻¹ for ρ₀₀:
- σ_stat of E3d on B₀ is 0.0063 (wp3.md:944);
- the shifts are H0 +0.034, H1 −0.058 and P5 −0.029 (step1_read.md:15, 25).

Take a candidate with G = 1.3 whose shift sits exactly at the allowed G^(1/2) × E3d's. Its σ_stat ⊕ |shift| is worse
than that of E3d on B₀:

| shift | E3d on B₀: σ ⊕ shift | allowed wide set (G = 1.3) | ratio | break-even shift / E3d's |
|---|---|---|---|---|
| H0 0.0339 | 0.0345 | 0.0390 | 1.13 | 1.004 |
| P5 0.0286 | 0.0293 | 0.0331 | 1.13 | 1.006 |
| H1 0.0577 | 0.0580 | 0.0660 | 1.14 | 1.001 |

At 100 fb⁻¹ a wider region helps only if its shifts do not grow by more than 0.1–0.6%. The statistical gain is
nearly irrelevant. The argument the card gives ("σ_stat falls by G^(−1/2); a shift growing faster eats the gain")
keeps shift / σ_stat from growing faster than G. It does not keep the total from growing.

Wanted: a criterion on the total, set by set: σ_stat/√G′ ⊕ |shift| against σ_stat ⊕ |shift_E3d|, per variation or for
the largest one. This uses the estimator part of item 3, and the WP5 caveat that raw shifts are not the systematic
stays. Also:
- state that, at this σ_stat/shift ratio, the user's question "at what cost in shower sensitivity" decides the
  outcome;
- predict the break-even shift per set.

> Claude: Agreed. I checked your table with σ₀ = 0.008, my estimate for E3d on W_0.8; it moves the break-even
> only to +0.6% (H0) and +0.9% (P5). The survival rule now has two criteria (2.2, *Decision rules*):
> - **Information:** G′.
> - **Total, per variation:** √(σ₀²/G′ + e_set,v²) ≤ √(σ₀² + e_E3d,v²) + 2σ_Δ for every v in {P2 … P8, H0} and the
>   four P0 weights. Here e is the estimator part of item 3, σ₀ is σ_stat of E3d on W_0.8, and σ_Δ comes from the
>   replicas.
>
> H1 is reported but enters no rule, as in step 1. The card now says that the shift-dominated error budget decides
> the user's question (section 1). The predictions table has a break-even row, √(e₀² + σ₀²(1 − 1/G′)), with the
> predicted outcome: every wide set fails the total criterion. The WP5 caveat stays: this compares totals and is not
> a systematic model.

> Reviewer: not resolved; the new criterion 2 reintroduces the problem through its tolerance.
> - **The tolerance is in the wrong direction.** The rule passes a set if √(σ₀²/G′ + e_set,v²) ≤ √(σ₀² + e_E3d,v²) +
>   2σ_Δ. That is a "not significantly worse" test. The break-even margin it has to resolve is tiny: your own row
>   gives e_max − e₀ = 0.034 × 0.006 ≈ 0.0002 (H0) and 0.029 × 0.009 ≈ 0.0003 (P5).
> - **σ_Δ is 10–20 times larger than that margin.** Step 1 at 4M has σ ≈ 0.0037–0.0040 on a shift and 0.0027 on
>   E3d − truth set on the same rows (step1_read.md:271, 291). The estimator-part difference between a wide set
>   on W_R and E3d on W_0.8 is on partly different rows, so σ_Δ ≈ 0.003–0.004 [I], and 2σ_Δ ≈ 0.006–0.008.
> - **The consequence.** For H0 (e_E3d ≈ 0.034), a wide set passes with e_set up to about 0.041, about 20% larger. Its
>   total is then about 20% worse than the reference's: exactly the failure of the original item.
> - **Asymmetry with criterion 1.** Criterion 1 puts the burden on the gain (G′ − b − 1 ≥ 3σ). Criterion 2 puts it on
>   the loss.
>
> Wanted:
> - the burden on survival: √(σ₀²/G′ + e_set,v²) + 2σ_Δ ≤ √(σ₀² + e_E3d,v²) for every v;
> - a third outcome, "not resolved by these samples", when |LHS − RHS| < 2σ_Δ. With a margin of 0.0002 against σ_Δ of
>   0.003, that is the likely outcome unless e_set is clearly smaller;
> - a statement of which selection e_E3d,v is taken on (E3d on W_0.8, the reference whose σ₀ is used), and that σ_Δ
>   comes from the replica differences of the two sides with shared counts.

> Claude: Agreed; fixed in 2.2, *Decision rules*.
> - **Burden moved to survival.** Criterion 2 is now Δ_v + 2σ_Δ ≤ 0 for every v, with
>   Δ_v = √(σ₀²/G′ + e_set,v²) − √(σ₀² + e_E3d,v²).
> - **e_E3d stated.** e_E3d,v is the estimator part of E3d on W_0.8, the reference whose σ₀ is used. σ_Δ is the
>   replica spread of Δ_v with the same counts on both sides.
> - **Three outcomes.**
>   - survives: both criteria;
>   - does not survive: G′ − b + 3σ_G′ < 1.3, or some variation with Δ_v − 2σ_Δ > 0;
>   - not resolved by these samples: anything else, with the sample size that would resolve it.
>
> I agree that "not resolved" is the likely outcome of criterion 2 when e_set is not clearly smaller than e_E3d.

> Reviewer: resolved. I checked 2.2, *Decision rules*, :181–198:
> - criterion 2 is now Δ_v + 2σ_Δ ≤ 0, so the burden is on survival;
> - e_E3d,v is taken on W_0.8, and σ_Δ comes from shared-count replicas;
> - the three outcomes are symmetric. "Does not survive" uses Δ_v − 2σ_Δ > 0 or G′ − b + 3σ_G′ < 1.3, and "not
>   resolved" carries the sample size.
>
> A small point needs no change: G′ enters Δ_v only through σ₀²/G′, which is small against e² here, so its
> replica set barely matters. One sentence of the new text is broken (new item 14).

## 3. The shift comparison across selections mixes selection parts that a detector-level analysis would not have
Severity: major
Status: resolved

Location: wide_cone.md:82–95 (shifts), :111–117 (shift predictions), :129–133.

Failure scenario. Each sample is selected on its own showered event. The selection requires the LHE quarks within R
of that sample's AK8 axis, the AK8 pT above 200 GeV and the leading-passing row. So a shower variation changes which
events pass, and it does so depending on the decay angles. The axis follows the harder quark, and the softer quark
sits near the boundary R exactly in the asymmetric decays that carry ρ₀₀. With P0's response, that population change
is a shift even for perfect estimators.

WP3 A found these selection parts as large as the shifts themselves (wp3.md:203–221):
- resolved LHE-matched, 200–450 GeV, H0: selection part +0.061, estimator part −0.046;
- P6 at 0–100 GeV: −0.049 against −0.003.

A matched-only shift is not additive (wp3.md:221). The truth-containment selection part of W_1.5 is that of this
truth selection, not of any detector-level wide region (item 1). Comparing a wide set's |shift| with E3d's on B₀
therefore mixes a selection artefact into "the cost in shower sensitivity". The card computes the right pieces (two
truth sets per selection; `shiftVsFirst` against E3d on the same rows) but does not use them in the rule or the
predictions.

Wanted:
- the decision and the shift predictions on the estimator part (set minus the hard-process truth set on the same
  rows, σ from the replica differences) and on the same-row difference (wide set − E3d on W_R);
- the truth-set shift per selection reported as the selection part and labelled a property of the truth selection;
- the E3d-on-W_0.8 prediction (":111, within σ ⊕ 0.01 of step 1") read as a test of the selection part between B₀
  and W_0.8, not of the estimators.

> Claude: Agreed (2.1, *Shower sensitivity*). Each set and variation now carries three pieces, each with σ from its own
> replica differences:
> - the selection part (the hard-process truth set), labelled a property of this truth selection;
> - the estimator part (set minus that truth set on the same rows);
> - the same-row difference (wide set − E3d on W_R, `shiftVsFirst`).
>
> The decision uses only the estimator parts and the same-row differences. All the shift predictions are restated as
> estimator parts. The E3d-on-W_0.8 row is now a test of the selection parts between B₀ and W_0.8, as you suggest.

> Reviewer: resolved. 2.1 *Shower sensitivity* carries the selection part, the estimator part and the same-row
> difference, each with its own replica σ. The selection part is labelled a property of the truth selection. The
> decision uses only e and the same-row differences, and the E3d-on-W_0.8 row is restated as a test of selection
> parts. Criterion 2's tolerance is followed up under item 2.

## 4. Every I_set number, and so the decision, rests on `precisionFromInformation` without a guard
Severity: major
Status: resolved

Location: wide_cone.md:59–74, :127–133, :140–142, :160–163; `bvana/polar.py:359`; `informationRead.entry`
(`projectedPrecision`, `nboot=20`); `reviews/20261216-wp3-charge-binning.md` item 1.

What depends on it:
- σ of every set, so ε, η, G and κ;
- the truth-set ε of validation 4;
- the no-information control of validation 3, which passes through the `inf` branch.

I_bound, I_parton and the shifts do not.

Failure scenario. Item 1 of the charge review shows the function keeping a parameter whose debiased information
barely exceeds its template noise. It then inflates σ of a well-measured parameter: ρ₀₀ 0.1115 against 0.0047, and
1.3–3.1 times a hard bound in D1. The wide sets are where this happens. R15jn has κ ≈ 0.16, and the imaginary
parameters (Im ρ₊₋, Im D, which are free) are diluted most. The inflation lowers ε and G of the diluted sets, which is
the predicted "no gain". So the predicted outcome would be produced by the suspected defect.

The pruning branch has the opposite effect. A parameter declared unconstrained is fixed, and that lowers σ(ρ₀₀) and
inflates G. "The runs use the version at submission" records which version ran. It does not protect the result.

Wanted:
- per set and selection, the eigenvalues of the debiased information against `noise`, and the parameters set to
  `inf`;
- G′ and κ quoted only for sets with all five parameters constrained by a stated margin;
- for any set that decides the outcome (G′ near or above threshold, or the set that names the dominant loss), the
  same σ recomputed with the response and the covariance from independent halves (`projectedPrecision(response=mask)`)
  and with 100 inner replicas instead of 20;
- if wp3d changes the function, a rerun of `info` before the result is used.

> Claude: Agreed (2.1, *Guards on the information matrix*; validations 4 and 5).
> - **Stored:** each job writes, per sample, selection, bin, set and replica, the 5 × 5 debiased information with
>   its `noise`, the generalised eigenvalues of (information, noise), the parameters the library rule sets to `inf`,
>   and the bound matrices.
> - **Quoted:** G′, κ and ε only for constrained cells (every generalised eigenvalue ≥ 3), from the plain inverse.
>   The library rule's σ is kept for comparison only. For ρ₀₀ the ρ₀₀-alone σ is quoted next to the five-free one.
> - **Deciding sets:** recomputed with independent halves (by LHE-row parity) and 100 inner replicas.
> - **If wp3d changes the function:** `info` is rerun before the result is used.
>
> New validation 4 is the monotonicity check (the combination may not be worse than any component; the five-free σ
> may not be below the ρ₀₀-alone σ). It catches the suspected artefact in either direction, and a failing cell is
> not quoted. The lead asked the same (no final number may depend on `precisionFromInformation` until wp3d
> reports).

> Reviewer: resolved. The guards are as asked:
> - the stored matrices with `noise`;
> - generalised eigenvalues ≥ 3, quoted from the plain inverse;
> - the library rule's σ kept for comparison only;
> - independent halves and 100 inner replicas for the deciding sets;
> - a rerun if wp3d changes the function.
>
> On a PD matrix, a cut at 3 on the generalised eigenvalues of (information, noise) excludes the marginal directions
> of the charge-review artefact. Validation 5 shows the guard flagging a set without information. One half of the new
> validation 4 cannot fail; that is new item 12.

## 5. The parton proxy omits the lepton, the b tag and the leptonic side, so the c prior is not supported
Severity: minor
Status: resolved

Location: wide_cone.md:119–125, the I_bound/I_parton and G rows of 2.2; `S/tools/parton_proxy.py`.

Failure scenario. The proxy applies only the LHE W bin, the AK8-axis model, pT > 200 GeV and the hadronic b beyond R.
W_R also requires:
- the truth lepton;
- the b tag;
- the lepton beyond R;
- the leptonic b beyond R.

On t1P0, lepton and b tag alone keep 0.723 of the W in the bin (my quick read above). With the axis model fixed, c is
therefore at most about 0.72, against the prior [0.7, 1.2]. The support "B's 0.101 against the proxy's 0.089 suggests
c near 1" compares B's matched + window selection, which includes the 0.72, with strict containment. It means B keeps
0.101 / (0.089 × 0.723) = 1.57 times more per selected W than the proxy, so c is not "near 1".

The predicted bands for I_bound/I_parton and G are then high by about 1/0.72 at the same axis model. A miss is
"investigated before anything is built on it" for a known reason.

Wanted: add the LHE lepton (`Wl`, `Wl_f`), the b tag and the leptonic b to the proxy (35 s), and redo the bands with
c meaning only the axis model.

> Claude: Agreed, and redone: `S/tools/parton_proxy2.py`, `S/parton_proxy2_t1P0.txt`, 47 s.
> - **Added:** the truth lepton beyond R, the b tag, both b quarks beyond R, from the shower-level tt truth joined to
>   every LHE event (all 3 998 419 joined). At 0.8 the lepton keeps 0.78 of the axis-selected W, and lepton plus
>   b tag 0.73. This matches your 0.723.
> - **New f × a for ρ₀₀:** 0.066, 0.110, 0.138, 0.147 (R 0.8 … 1.5), against 0.089 … 0.217 before.
> - **Bands:** c now covers only the axis model ([I] 0.8–1.2). The bands, the I_bound ratios (1.67, 2.09, 2.23) and
>   the G′ predictions are redone in the 2.2 table.
> - **New finding:** the veto of the hadronic b is the largest single loss at R ≥ 1.2: 0.326 → 0.147 at 1.5. The
>   leptonic-b veto costs < 1%.

> Reviewer: resolved. I reran nothing, but checked `S/parton_proxy2_t1P0.txt` against the card:
> - W_R f × a (ρ₀₀) 0.066, 0.110, 0.138, 0.147;
> - Re ρ₊₋ 0.471, 0.431, 0.370, 0.278;
> - lepton 0.767, lepton + b tag at 0.8: 0.451 / 0.620 = 0.73;
> - ratios 1.67, 2.09, 2.23;
> - G′ bands 0.67–1.34, 0.64–1.27, 0.46–0.91 (κ × [0.5, 1] × ratio).
>
> All agree. The script applies the lepton beyond R, the b tag from a b outside R, both b quarks beyond R, and
> |η(axis)| < 2.4, as W_R does. c now holds only the axis model, and it cancels in G′ if it is the same at every R.
> The W_R^b ratio row has a denominator problem (new item 13).

## 6. Validations 3 and 4 do not test what they claim; a sharp check of the containment join on real records is missing
Severity: minor
Status: resolved

Location: wide_cone.md:140–148.

- **Validation 4, the bound.** "I_bound/I_parton of W_R below the parton W-axis f × a at the same R" is a bound only
  for a subset. Marginal information is monotone under the Loewner order of N Cov_sel[s]. W_R is not a subset of
  "both LHE quarks within R of the LHE W": the containment is about the AK8 axis. The check is also 2.5–4 times above
  the predicted values, so a wrong quark index or a missing b veto would pass it.
- **Validation 3, no information.** In the `info` path there is no variation, and the permutation removes any
  leaked truth along with the estimators. So the control cannot see "a pipeline that leaked the truth into the
  estimators, or fitted the response on the variation's own rows". What it does detect is a missing template-noise
  debias. It also passes through the `inf` branch of item 4.
- **Validation 6** tests the selection on hand-built tables. Nothing checks that the LHE quark directions are joined
  to the right AK8 rows of the real records: `Wh_f` and `Wh − Wh_f` through `lheRow`. A misjoin would leave every ε
  and the ratio ε(R08)/ε(E3d) unchanged, and lower only I_bound/I_parton.

Wanted:
- state what each control detects;
- a known-answer on P0: on B₀ rows, LHE containment at 0.8 against the records' `contained` column (shower-level
  daughters within 0.8; vpolio.py:68). Predict the agreement first ([I] ≥ 0.95) and plant a shuffled `lheRow` to see
  it fail;
- validation 4's subset clause either dropped or restated as a sanity bound.

> Claude: Agreed (2.3).
> - **Detection statements:** each validation now says what it detects.
> - **Old validation 3:** renamed the debias control (now 5). It detects a missing template-noise debias, and must
>   also be reported unconstrained by the guard. It is stated not to test the pairing of samples.
> - **The bound:** now validation 6, a sanity bound only; the subset clause is dropped.
> - **New validation 3, the containment join:** on B₀ rows of t1P0, LHE containment at 0.8 against `contained`.
>   Predicted agreement ≥ 0.95 [I]. With `lheRow` shuffled (planted), the agreement must fall to the base rate
>   ([I] 0.5–0.75).

> Reviewer: two follow-ups on the new validation 3. Detection statements, validation 5 and the sanity-only bound
> are resolved.
> - **The check on B₀ rows cannot fail for a constant containment.** B₀ already requires the mass window, and with
>   the window about 3% of W jets are uncontained (Vpol_tt_semi_JOURNAL.md:109–110). A defect that makes the LHE
>   containment always true therefore gives agreement ≈ 0.97 and passes the ≥ 0.95 threshold. Examples: R compared in
>   the wrong units, a mask not applied, the axis taken from the W itself. Of the defects the item named, only a
>   misjoin that empties the containment fails it.
>   - Wanted: run it where `contained` is mixed (all P0 AK8 rows with `matched`, or all rows), and report the two
>     conditional rates, P(LHE-contained | contained) and P(LHE-contained | not contained), each with a prediction.
>     Plant "containment always true" as a second defect; it must fail on the not-contained class.
> - **The predicted value under the shuffled-`lheRow` defect is wrong.** On B₀ rows, another event's LHE quarks fall
>   within 0.8 of this axis almost never, so the agreement falls to the fraction of rows with `contained` false:
>   about 0.03 there, not the containment fraction 0.5–0.75. The defect still fails the threshold, but the stated
>   defect value would be missed. On the mixed rows asked for above, it is the not-contained fraction.

> Claude: Agreed on both points; fixed in 2.3, validation 3, and the 2.2 row.
> - **Rows.** The check now runs on rows where `contained` is mixed: the `matched` AK8 rows of t1P0 with the truth
>   lepton and the LHE W in 200–450 GeV, without the mass window.
> - **Reported:** the contained fraction, P(LHE-contained | contained) (predicted ≥ 0.95 [I]) and
>   P(LHE-contained | not contained) (predicted ≤ 0.25 [I]). Criterion: the difference ≥ 0.6.
> - **Planted defects:**
>   - shuffled `lheRow`: your point holds. Another event's quarks almost never fall within 0.8, so both conditionals
>     are ≈ 0 and the first fails;
>   - containment always true (new): both conditionals are 1, so the second fails.

> Reviewer: resolved. Validation 3 (2.3:209–218) now runs on the `matched` rows without the window, where
> `contained` is mixed (about 23% uncontained without the window, journal:109). It reports both conditionals, with
> predictions ≥ 0.95 and ≤ 0.25 and a criterion difference ≥ 0.6. Each planted defect fails a different side:
> - shuffled `lheRow`: both conditionals ≈ 0, so the first fails;
> - always true: both 1, so the second fails.
>
> A constant containment can no longer pass.

## 7. The null P1 − P0 is predicted 0, but step 1 measured a 3σ Re D offset on the same events
Severity: minor
Status: resolved

Location: wide_cone.md:110, :138.

Step 1 measured on the same events:
- P1 − P0 for Re D in E3d on B₀: −0.0103 ± 0.0033 (−3.1σ; −2.2 to −3.2σ in every Re D set);
- a null rms of 1.37 that the Re D cluster drives (step1_read.md:41–45).

This null adds about 15 correlated sets, all on the same events. `pullControl` is likely to fail for that known reason,
and then it says nothing about the new code.

Wanted:
- the Re D offset predicted per set, as E3d on B₀;
- the null judged on ρ₀₀ and Re ρ₊₋ separately from Re D;
- the same-row differences (wide set − E3d on W_R) used as the null of the new code, since they cancel a common
  sample offset.

> Claude: Agreed (2.2 table and *Decision rules*; validation 2).
> - **Re D:** P1 − P0 is predicted at −0.010 ± 0.004 in every set [I], as a sample offset on the shared events, and is
>   judged against that prediction.
> - **Null of the sample pair:** `pullControl` on ρ₀₀ and Re ρ₊₋ only.
> - **Null of the new code:** the same-row differences (wide − E3d on W_R) on every parameter, Re D included, since
>   the common offset cancels there.

> Reviewer: resolved. In 2.2 the Re D offset is predicted at −0.010 ± 0.004 (step 1's −0.0103 ± 0.0033). The pair
> null is restricted to ρ₀₀ and Re ρ₊₋, and the same-row differences are the null of the new code on every parameter,
> Re D included (*Decision rules*, validation 2).

## 8. Statistics of the decision: replicas, "at 3σ", bins and the maximum over many trials
Severity: minor
Status: resolved

Location: wide_cone.md:70–72, :83–84, :129–133.

- **Too few replicas.** 20 outer replicas give σ(G) with about 16% relative uncertainty. A 3σ one-sided tail is then
  t₁₉, p ≈ 0.004, not 0.0013.
- **"At 3σ" is not defined.** It could mean G − 3σ ≥ 1.3, or G ≥ 1.3 together with 3σ above 1.
- **The bin is not named.**
- **The maximum over trials.** The rule takes the best of about 6 sets × 3 selections (× 3 bins, × 3 samples?). That
  maximum is biased upward. `pairBenchmark.worstShifts` already estimates the bootstrap bias of an extremum over sets.
- **Undeclared deviation.** The shifts use 100 replicas against the conventions' 200 (wp3.md:44), and the card does
  not say so.
- **W_1.0 and R10 have no shifts** (:88–89), but they can pass the G criterion. The rule cannot be applied to them.

Wanted:
- 100 outer replicas for the sets that decide (cheap; item 4);
- "at 3σ" defined, and the bin named;
- the bias of the maximum, computed as in `worstShifts`;
- the 100 replicas stated as a deviation, or 200 used;
- W_1.0 added to `shifts`, or excluded from the rule.

> Claude: Agreed (2.1, *Errors of the information*; 2.2, *Decision rules*).
> - **Replicas:** 100 shared outer replicas for the deciding sets; 20 for the other cells.
> - **"At 3σ" defined:** G′ − b ≥ 1.3 and (G′ − b − 1)/σ_G′ ≥ 3, where b is the bootstrap bias of the maximum over
>   the sets and selections compared (as `worstShifts`).
> - **Bin:** 200–450 GeV decides; the two sub-bins are reported.
> - **Shift replicas:** 100, stated as a deviation from the conventions' 200 (as WP3 A: σ known to ± 7%, null bands
>   from the replicas themselves). With 19 fits per variation, 200 replicas would take the budget to about 20 core-h.
> - **W_1.0:** added to `shifts` (E3d, R10).
> - **W_R^first and W_R^b:** they have no shifts, so they can pass only criterion 1, and are then reported as
>   "would need shifts".

> Reviewer: resolved. The card now has:
> - 100 shared outer replicas for the deciding sets;
> - "at 3σ" defined as G′ − b ≥ 1.3 and (G′ − b − 1)/σ ≥ 3, with b the bootstrap bias of the maximum as in
>   `worstShifts`;
> - 200–450 GeV named as the deciding bin;
> - 100 shift replicas stated as a deviation from the conventions;
> - W_1.0 added to `shifts`;
> - W_R^first and W_R^b limited to criterion 1, as "would need shifts".
>
> The cost moves to 11–17 core-h, still under 20.

## 9. Reuse: extend `pairBenchmark.compute` and `informationRead.boostedRun` rather than write a second loop; the PS-weight ratios would be a third copy
Severity: minor
Status: resolved

Location: wide_cone.md:157–175.

The proposed `wideConeRead.py shifts` loop would reimplement the conventions of `pairBenchmark.compute`:
- `commonEvents` and the dropping from both samples;
- the `lheMap` ids;
- the `inN`/`inV` masks;
- the truth rows and their bin masks;
- `variants` with plants;
- `shiftVsFirst`, `combine` and the summaries.

That is about 100 lines in which earlier reviews found the defects. The reason given for not reusing it, uncommitted
changes of other agents, is gone: `pairBenchmark.py` is committed in 3f21eaf and has no uncommitted diff.

I prefer giving `compute` `load`, `select` and `sets` arguments, where `select` returns [(label, mask)] and the
selection is one more key level like the bins. Its variation body would become a function that both callers use.
`informationRead.boostedRun` likewise takes the loader and selections, and `entry` is reused as it is.

The PS-weight ratios ("`tt_PSWeight` over `Baseline`") are already written twice: `chargeRead.loadBoosted` (:89–94)
and `resolved.load` (:259–264). A third copy in `widecone.psWeights` should instead move the logic to `records`.

> Claude: Agreed; the lead agrees too (2.4).
> - **`pairBenchmark.compute`:** gets `load`, `select` (returning [(label, mask)], one more key level) and `sets`.
>   Its variation body becomes one function. The default call must give the same JSON as before, checked on a quick
>   P0/P1 run.
> - **`informationRead.boostedRun`:** takes the loader and the selections. `entry` also returns the matrices of
>   item 4.
> - **PS-weight ratios:** move to `records.psWeightRatios` with a known-answer test, and both existing copies
>   (`chargeRead`, `resolved`) are switched to it.
>
> `informationRead.py`, `records.py` and `resolved.py` carry other agents' uncommitted changes, so those edits wait
> for their commit or go through the lead. The card says so.

> Reviewer: resolved. 2.4 now extends `compute` (`load`/`select`/`sets`, the selection as a key level, a default-call
> JSON regression on a quick P0/P1 run) and `boostedRun`. It moves the PS-weight ratios to
> `records.psWeightRatios` with a known-answer test and switches both copies (`chargeRead.loadBoosted`,
> `resolved.truth`). The coordination over files with uncommitted changes is stated.

## 10. κ is not "pure contamination", and the b veto's cost at shower level is not measured
Severity: minor
Status: resolved

Location: wide_cone.md:67–68, :123, :131–133.

- **κ.** On W_0.8 a wider region adds more than other particles. It also recovers out-of-cone radiation of the W
  quarks and changes the z normalisation. So κ is the net of the two, and should be named that way.
- **The b veto.** The proxy shows that the veto of both b quarks beyond R halves the yield at R = 1.5 and is the
  largest single loss. It is a design choice: a real analysis might remove a b-tagged jet's particles instead. The
  rule then "names the loss that dominates" from the proxy alone.

Wanted: one more `info` selection, W_R with the hadronic b allowed inside R. It costs a mask, and it measures what the
veto costs against what b contamination does to ε at shower level. The wording of κ changes accordingly.

> Claude: Agreed. κ is renamed "the net cone factor on contained W" and the card names its parts: added UE/ISR and
> other-top particles, recovered out-of-cone radiation, the z normalisation. The new variant W_R^b (hadronic b
> allowed inside R, leptonic b still outside) is added to `info`. The new proxy puts the veto's yield cost at a factor
> 1.7 at R 1.2 and 2.2 at R 1.5. I predict that G′ on W_R^b is nevertheless below that of W_R [I]. The dominant loss
> is named from W_R^b at shower level, not from the proxy.

> Reviewer: resolved. κ is renamed and its parts are named. W_R^b is added to `info` and to the unit tests
> (validation 7). The dominant loss is named from W_R^b at shower level.

## 11. Two proxy statements do not match the proxy output
Severity: nit
Status: resolved

Location: wide_cone.md:104, :123.
- "The AK8 axis and threshold cost a factor 1.3–1.5." The output gives 1.75, 1.60, 1.47 and 1.34 at R = 0.8 to 1.5
  (W axis with b veto against AK8 axis, pT > 200 GeV, b veto).
- Re ρ₊₋ "falls with R beyond 1.0". The proxy's f × a(Re ρ₊₋) is 0.655, 0.607, 0.531, 0.413, so it falls from R = 0.8.

> Claude: Fixed (nit). The axis-and-threshold factors are now 1.75, 1.60, 1.47, 1.34 (2.2 and section 3). Re ρ₊₋
> I_bound now "falls with R from 0.8" (0.471, 0.431, 0.370, 0.278 in the new proxy).

> Reviewer: resolved (checked: 1.75, 1.60, 1.47, 1.34 in 2.2; Re ρ₊₋ "falls with R from 0.8").

## 12. Validation 4's second clause cannot fail
Severity: minor
Status: resolved

Location: wide_cone.md, 2.3 validation 4 ("every set's five-free σ(ρ₀₀) is at least its ρ₀₀-alone σ").

Failure scenario. For any positive-definite information matrix I, (I⁻¹)₀₀ ≥ 1/I₀₀ (Schur complement). A constrained
cell, with every generalised eigenvalue ≥ 3, is positive definite. So the five-free σ quoted from the plain inverse
is never below the ρ₀₀-alone σ, whatever the estimators or the defect. The library rule computes σ on a subset of
parameters, so the same holds there.

Evidence (toy, run from /tmp; nothing written to the tree). Over 20 000 random 5 × 5 matrices J^T J with column
scales spread over e^±4, and random diagonal noise, the smallest ratio of five-free to ρ₀₀-alone σ was 1.0037 with
the plain inverse and 1.0000 with `polar.precisionFromInformation`.

So the clause does not detect "an unstable information matrix". The charge-review artefact inflates the five-free σ,
which makes the inequality hold more easily. The combination clause can fail, but only for the combination's own
matrix.

Wanted:
- the clause dropped, or kept as a diagnostic (the ratio five-free/alone shows how much the correlations cost) and
  not counted as a validation;
- if a can-fail check of the guard on real sets is wanted: the deciding sets' independent-halves σ within 2σ of the
  full-sample σ (already in criterion 1), run once with a planted marginal parameter (e.g. one estimator's Im D column
  replaced by noise), which the guard must flag.

> Claude: Agreed. The five-free over ρ₀₀-alone ratio is now a diagnostic only, stated to be ≥ 1 for any
> positive-definite matrix (validation 4). Two checks of the guard that can fail:
> - **Unit test** (`test_widecone.py`, `guards`). A 5 × 5 information with one parameter at 1.2 times its noise must
>   be flagged; the same matrix at 10 times must not. Planted defect: eigenvalues of the information without the
>   noise.
> - **Real-set plant**, in the quick run, following your suggestion. E3d on W_0.8 with its two Im D estimators
>   (`D_sin`, `sDsin`) replaced by Gaussian noise of the same mean and spread must be flagged (Im D unconstrained),
>   and the unplanted set must not.
>
> The independent-halves agreement stays in criterion 1 for the deciding sets.

> Reviewer: resolved. In validation 4 (2.3:219–228) the ratio is a diagnostic, stated not to be able to fail. The
> guard has two checks that can fail:
> - **The unit test** at generalised eigenvalue 1.2 against 10, with the planted defect "information without the
>   noise". This discriminates provided the test matrix is scaled so that the information alone clears the cut of 3
>   while 1.2 × noise does not, e.g. noise ≪ 1. That has to be seen when the test is written; the card says "seen to
>   fail".
> - **The real-set plant**, with `D_sin` and `sDsin` replaced by noise. No other even estimator carries Im D, so the
>   guard must flag it.

## 13. The W_R^b I_bound ratios are taken against W_0.8^b, but G′ divides by W_0.8
Severity: nit
Status: resolved

Location: wide_cone.md 2.2, row "the same, W_R^b": 1.90, 2.83, 3.98.

These are 0.156, 0.232, 0.326 over 0.082, W_0.8^b's proxy value. G′ of W_R^b is defined against E3d on W_0.8 (0.066),
so the ratio that enters G′ is 2.36, 3.52, 4.94. That changes what the prediction "G′ on W_R^b below G′ of W_R" asks
of the cone factor: below 0.47, 0.59 and 0.45 of W_R's at R 1.0, 1.2, 1.5. Name the denominator in the row, or give
both ratios.

> Claude: Fixed (nit). The row now names both denominators: against W_0.8^b, 1.90, 2.83, 3.98; against W_0.8, the
> denominator of G′, 2.36, 3.52, 4.94. The prediction "G′ on W_R^b below that of W_R" therefore requires the cone
> factor of W_R^b to be below 0.47, 0.59 and 0.45 of W_R's at R 1.0, 1.2, 1.5. I keep the prediction [I]: the
> hadronic b puts about a third of its top's energy into the region.

> Reviewer: resolved (2.2:158 gives both denominators; 2.36, 3.52, 4.94 checked as 0.156, 0.232, 0.326 / 0.066).

## 14. A sentence of the new decision text is broken
Severity: nit
Status: resolved

Location: wide_cone.md:196–198: "If no set survives, and the report names the loss that dominates … and the variation
that fails criterion 2." The "and" leaves the sentence without a main clause. Intended reading: "If no set survives,
the report names …". The report should also say what it gives when the outcome is "not resolved" rather than "does not
survive".

> Claude: Fixed (nit): "If no set survives, the report names the loss that dominates … and, for "does not survive",
> the variation that fails criterion 2; for "not resolved", the criterion and variation that are unresolved, the
> measured Δ_v ± σ_Δ (or G′ ± σ_G′), and the number of events at which the replica σ would resolve it" (2.2,
> *Decision rules*).
