# Wider-cone W candidates: information and shower sensitivity on the tier-1 records (method card)

Sub-agent wide-cone, 2026-12-16. Asked by the user ("go ahead with the wider-cone studies",
`Vpol_tt_semi_QUESTIONS.md`, 2026-12-16). Motivation: WP3 B (`planning/wp3.md`, B, *Meaning for the plan*; the note's
Sec. 5.6, Table `tab:info:cones`, `app_ideas` idea 1). Status: **done 2026-12-17 (results in section 4; step 3 awaits the user); card revised after the design check round 1
(`reviews/20261216-wide-cone-design.md`); results reviewed in `reviews/20261217-wide-cone-results.md`**. Outputs: `S = /uscms_data/d3/srothman/vpolgen/scratch_claude/widecone/`;
results with `anResults.writeResult` to `anResults.RESULTS`.

## Contents
- [1. Question](#1-question)
- [2. Method card](#2-method-card)
- [3. Step 3: a candidate centred on the W](#3-step-3-a-candidate-centred-on-the-w)
- [4. Results](#4-results)

## 1. Question
At parton level, in 200 ≤ pT(W) < 450 GeV, the share of the ρ₀₀ information of all hadronic W that a selection keeps
is f × a (yield fraction × per-event ratio; B): in-jet ΔR 0.8 0.186 (f 0.78, a 0.24), ΔR 1.2 0.454, ΔR 1.5 0.607,
resolved 0.23. The boosted measurement uses 0.062 of it (I_bound/I_parton 0.101 × ε 0.61 of the nominal one-point
set). Does a wider region about the large-radius jet keep a gain after the shower, the underlying event, ISR and b
radiation, and at what cost in shower sensitivity? At 100 fb⁻¹ the boosted ρ₀₀ is limited by the shower shifts
(σ_stat 0.0063 against H0 +0.034, H1 −0.058, P5 −0.029; `step1_read.md`), so the cost in shower sensitivity, not the
statistical gain, decides (2.2, decision rule).

**Inputs (read only).** The tier-1 boosted records in the group area
(`root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/vpolrecords`, listed 2026-12-16): `_wide.npz`
exists for t1P0–t1P8, t1H0, t1H1 (1.4–1.5 GB each; also t1H0r, t1E1, t1E3 and the resolved t1r*, not used). Columns
per AK8 row (`eventRecords.ak8Variants`): the even E1C estimators (`EVEN_EST`) of all event particles within
R = 0.8, 1.0, 1.2, 1.5 of the AK8 axis, prompt lepton removed (`R08` … `R15`: z by the region's energy; `R08jn` …
`R15jn`: z by the AK8 jet energy), an adaptive region `Rad`, the two-subjet sets and nearby-jet counts. The round-4
user-area records (`TTsemi_tmpl*_r4*_wide.npz`) are not used: the tier-1 set has the paired variations P1–P8, H0, H1.

**Limits, and the direction in which each moves the gain G′ of a wider cone** (stated, not fixed here):
- rows only for the two leading AK8 jets with pT > 200 GeV, and the region centred on the AK8 axis, which follows the
  harder quark when the softer one is outside 0.8: lowers G′ (section 3 is the route past it);
- truth containment (both LHE quarks within R), truth b vetoes and a truth row choice, the same at every R: no
  containment proxy exists (no region mass), so G′ is the gain for perfectly identified, fully contained W; a
  detector-level wide region would also hold partly contained W and non-W candidates, which carry information at a
  large modelling cost; direction for a real analysis not known;
- no pileup: the region area is 7.1 at R = 1.5 against 2.0 at 0.8, so at Run-3 pileup, even with PUPPI, the cone
  factor κ would be lower [I]: lowers G′;
- ungroomed regions: lowers G′ against a groomed candidate (section 3).

The conclusion is therefore one-sided: **G′ < 1 here means that a cone about the AK8 axis gives no gain; a G′ above
threshold is a reason for step 3, not a result.**

## 2. Method card

### 2.1 Definition
- **Truth and frame** (`wp3.md`, *Conventions*): the hard-process (LHE) W and fermion joined to the shower event
  (`records.loadHP(selection=None)`), lab helicity frame; quark-blind (p₋ = ½; the even parameters do not depend on
  it); the five even parameters free, the odd ones fixed at r_gen; r_gen per bin from the LHE events of the bin, both
  charges averaged (`pairBenchmark.binsOf`). Weights σ L w_LHE / Σ w_LHE per 100 fb⁻¹. Both charges pooled.
- **Candidate W_R** (one per event, generator level), for R ∈ {0.8, 1.0, 1.2, 1.5}, the same rules at every R:
  - the truth lepton of `records.truthLepton` (μ pT > 27 GeV, |η| < 2.4; e pT > 33 GeV, |η| < 2.5 outside the gap);
  - an AK8 row of the records (one of the two leading jets with pT > 200 GeV) with |η| < 2.4 and ΔR(axis, lepton) > R;
  - both LHE quarks of the hadronic W within ΔR < R of the AK8 axis (truth containment);
  - both top-decay b quarks (`tt_th_d1`, `tt_tl_d1`, as `genSelection`) beyond R of the axis, and one of them with
    pT > 30 GeV, |η| < 2.5 (the b tag, as `genSelection`);
  - the leading row of the event that passes all of the above (truth row choice);
  - the LHE W with |η| < 2.4 and pT in the bin.
- **Variants** (information only; masks of the same rows):
  - **W_R^first**: the row is chosen first, as `genSelection` does (the first row passing pT, |η| and the lepton
    ΔR > R), and the event is dropped if that row fails containment or the b requirements. It splits the row-choice
    part off the B₀ → W_0.8 factor, and gives G′ under a row choice a detector-level analysis can make;
  - **W_R^b**: the hadronic b allowed inside R (the leptonic b still beyond R, the b tag from either b outside R).
    It measures what the veto of the hadronic b costs in yield against what its radiation does to ε at shower level
    (the proxy says the veto is the largest single loss at R ≥ 1.2).
- **References**: **W_0.8 with E3d**, the like-for-like reference of the cone gain; **B₀**, the in-jet selection of B
  (`genSelection` + `pairBenchmark.baseSelection`), which differs from W_0.8 in the row choice (B₀ takes the first
  row and then applies the b and mass cuts), the containment test (`matched`: the jet within 0.6 of the shower-level
  W, with the soft-drop mass window as the containment proxy) and the window. The factor B₀ → W_0.8 is reported
  separately, with the row-choice part from W_0.8^first.
- **Estimator sets** (`EVEN_EST` of each prefix): E3d (the nominal, AK8 constituents); R08, R10, R12, R15; R12jn,
  R15jn; the combination E3d + R12 + R15 (21 estimators); the truth set (hard-process harmonics,
  `pairBenchmark.harmonics`); the debias control (R15 of permuted rows). `Rad` is left out: it stops 0.4 before the
  nearest other AK4 jet with pT > 30 GeV, which is the softer quark's own jet in the decays the wider region is meant
  to recover.
- **Bins**: LHE pT(W_had) [200, 450) GeV decides; [200, 300) and [300, 450) are reported.
- **Information** (`info`; per sample, selection, bin, set; ρ₀₀, Re ρ₊₋, Re D reported, all five fitted), as B
  (`informationRead.entry`): the debiased information of each set (data term of `polar.projectedPrecision`);
  I_bound = N Cov_sel[s] at r_gen and its conditional version (2 × 2 cells); I_parton of all hadronic W of the bin
  (`informationRead.parton`). Derived, per parameter:
  - ε = I_set / I_bound;
  - I_bound / I_parton, split into the yield fraction f and the per-event ratio a = (I_bound / I_parton) / f;
  - η = I_set / I_parton = ε × I_bound / I_parton;
  - **G′ = I(set, W_R) / I(E3d, W_0.8)**, the gain of the cone like for like (the same rules at every R); the decision
    uses G′;
  - the factor B₀ → W_0.8 = I(E3d, W_0.8) / I(E3d, B₀), with its row-choice part I(E3d, W_0.8) / I(E3d, W_0.8^first);
  - **κ_R = ε(R set) / ε(R08) on W_0.8**, the net cone factor on contained W: a wider region adds other particles
    (UE, ISR, the other top's radiation) and also recovers out-of-cone radiation of the W quarks and changes the z
    normalisation; κ is the net of these.
- **Guards on the information matrix** (review item 4; `polar.precisionFromInformation` is under investigation,
  `20261216-wp3-charge-binning.md` item 1, and no final number may depend on it until the lead says so):
  - each job stores, per sample, selection, bin, set and replica, the 5 × 5 debiased information (the matrix before
    `precisionFromInformation`) with its `noise`, the generalised eigenvalues of (information, noise), the parameters
    the library rule sets to `inf`, and the matrices N Cov_sel[s] (blind, labelled, conditional) and I_parton (npz next
    to the JSON). Every σ is recomputed from them in the report step;
  - a set and cell is **constrained** if every generalised eigenvalue of (information, noise) is at least 3 (each
    direction carries three times its template-noise information); G′, κ and ε are quoted only for constrained cells,
    from the plain inverse of the 5 × 5 matrix; the library rule's σ is stored next to it for comparison only;
  - for ρ₀₀ also σ with ρ₀₀ alone free (I₀₀^(−1/2), no correlation to inflate it), quoted next to the five-free value;
  - the sets that decide (G′ within a factor 1.5 of the threshold, or the set that names the dominant loss) are
    recomputed with the response and the covariance from independent halves (`projectedPrecision(response=mask)`,
    halves by the parity of the LHE row) and with 100 inner replicas instead of 20;
  - if wp3d changes the library function, `info` is rerun before the result is used.
- **Errors of the information**: Poisson(1) replicas per LHE event shared by every set, selection and bin (seed 23),
  so that ratios and differences between sets and selections have their own spread: 20 for every cell, 100 for the
  deciding sets (item 8). Samples: t1P0; t1H0 and t1H1 for G′ and κ under the other shower and hadronisation.
- **Shower sensitivity** (`shifts`; 200–450 GeV): for v ∈ {P1 … P8, H0, H1}, the shift v − P0 of the even
  parameters fitted to v's estimator means with P0's response (`records.shiftWithError`, seed 23, `nIds` = the LHE
  record length, response resampled; `pairBenchmark.commonEvents`, events present in one sample only dropped from
  both; each sample selected on its own showered event); Pythia variations also against P1 (the open P1 − P0 Re D
  question, `step1_read.md` 2.6), from the same replicas; Herwig only as estimator shifts against the hard-process ρ.
  Also, on P0's own events (fully paired), the shower weights `fsrdefhi`, `fsrdeflo`, `isrdefhi`, `isrdeflo`
  (`tt_PSWeight` over `Baseline`), with N_eff / N. **100 replicas**, a stated deviation from the conventions' 200 (as
  WP3 A: σ of a shift known to ± 7%; the null bands come from the replicas themselves). Sets: W_0.8 {E3d, R08};
  W_1.0 {E3d, R10}; W_1.2 {E3d, R12, R12jn}; W_1.5 {E3d, R15, R15jn, E3d + R12 + R15}; the two truth sets per
  selection. Per set and variation, three pieces, each with σ from its own replica differences:
  - the **selection part**: the shift of the hard-process truth set on the selection; a property of this truth
    selection (truth containment about each sample's own AK8 axis), not of a detector-level wide region, and
    reported as such;
  - the **estimator part** e = set shift − hard-process truth-set shift on the same rows: what the estimators add;
  - the **same-row difference**: wide set − E3d on the same W_R (`shiftVsFirst`).

  The decision uses the estimator parts and the same-row differences, never raw shifts across selections.

### 2.2 Predictions (written before any run)
**Parton proxy** (prediction input; `S/tools/parton_proxy2.py`, output `S/parton_proxy2_t1P0.txt`, t1P0, 47 s):
the AK8 axis modelled as the harder quark, or the W if the softer quark is within 0.8 of it; proxy pT > 200 GeV,
|η| < 2.4; with the shower-level truth joined to each LHE event (all 3 998 419 joined): the truth lepton beyond R, the b
tag, both b quarks beyond R. f × a:

| R | ρ₀₀: W_R proxy | W_R^b proxy | Re ρ₊₋: W_R proxy | f of W_R proxy |
|---|---|---|---|---|
| 0.8 | 0.066 | 0.082 | 0.471 | 0.391 |
| 1.0 | 0.110 | 0.156 | 0.431 | 0.368 |
| 1.2 | 0.138 | 0.232 | 0.370 | 0.324 |
| 1.5 | 0.147 | 0.326 | 0.278 | 0.250 |

(The first version, without the lepton and the b tag: 0.089, 0.151, 0.195, 0.217.) The lepton keeps 0.77 and lepton
plus b tag 0.72 of the W of the bin at 0.8. The veto of the hadronic b is the largest single loss at R ≥ 1.2 (1.2:
0.232 → 0.138; 1.5: 0.326 → 0.147); the leptonic-b veto costs < 1%. Against the W axis with the hadronic-b veto (first
proxy: 0.156, 0.241, 0.286, 0.291, without lepton and b tag), the AK8 axis and its threshold cost a factor 1.75, 1.60,
1.47, 1.34 (R 0.8 to 1.5). c (proxy to the real selection) now holds only the axis model: [I] c ∈ [0.8, 1.2].

| Quantity | Prediction | Comparison σ | Source |
|---|---|---|---|
| B₀, E3d, 200–450: ε and I_bound / I_parton (ρ₀₀ / Re ρ₊₋ / Re D) | 0.61 / 0.84 / 0.67 and 0.101 / 0.377 / 0.205, to 0.01 | rounding | B (same events, same code path; regression) |
| factor B₀ → W_0.8, E3d, ρ₀₀ | 0.5–0.8 [I] (I_bound: 0.066 c against 0.101) | replicas | proxy; ε(E3d) assumed equal on both |
| its row-choice part, W_0.8 / W_0.8^first | 1.00–1.15 [I] | replicas | — |
| containment join (validation 3): P(LHE-contained \| contained), P(LHE-contained \| not contained) | ≥ 0.95 and ≤ 0.25 [I] | binomial | shower daughters near the LHE quarks in Pythia |
| ε(R08) / ε(E3d) on W_0.8 | 1.00 ± 0.05 | replicas | round-4 estimator table (σ ratio 1.00 / 1.00) [round-4 prior; not validation evidence] |
| κ_R, ρ₀₀, W_0.8 | R10 0.80, R12 0.61, R15 0.41; R12jn 0.36, R15jn 0.16; each ± 20% | ⊕ replicas | round-4 σ ratios (1.12, 1.28, 1.57; 1.67, 2.51; contained W jets in the window) [round-4 prior; not validation evidence] |
| κ_R, Re ρ₊₋, W_0.8 | R12 0.53, R15 0.26, each ± 25% | ⊕ replicas | round-4 σ ratios 1.37, 1.97 [round-4 prior; not validation evidence] |
| truth set, every selection and bin | ε 0.97–1.00 | — | B |
| I_bound / I_parton, ρ₀₀, 200–450, W_R | 0.066, 0.110, 0.138, 0.147 (R 0.8 … 1.5) × c, c ∈ [0.8, 1.2] | — | proxy |
| I_bound(W_R) / I_bound(W_0.8), ρ₀₀ | 1.67, 2.09, 2.23 (R 1.0, 1.2, 1.5), each ± 20% | replicas | proxy |
| I_bound(W_R^b) / I_bound(W_0.8^b), ρ₀₀; and against W_0.8, the denominator of G′ | 1.90, 2.83, 3.98; against W_0.8: 2.36, 3.52, 4.94 (R 1.0, 1.2, 1.5), each ± 20% | replicas | proxy |
| I_bound / I_parton, Re ρ₊₋, W_R | falls with R from 0.8: 0.471, 0.431, 0.370, 0.278 × c | replicas | proxy |
| G′, ρ₀₀, region set R on W_R | κ_R × [0.5, 1] × the I_bound ratio: R10 0.67–1.34, R12 0.64–1.27, R15 0.46–0.91; central **no gain** | replicas | rows above; [0.5, 1]: [I] the added asymmetric decays may be diluted more [round-4 prior; not validation evidence] |
| G′, ρ₀₀, W_R^b | below G′ of W_R at the same R [I]: the b carries about a third of its top's energy into the region | replicas | — |
| G′ of the combination E3d + R12 + R15 on W_1.5 | ≥ the largest G′ of its components on W_1.5 (within σ) | replicas | more estimators lose no information (also validation 4) |
| G′, Re ρ₊₋ | < 1 for every wide region | replicas | yield falls with R, and κ < 1 |
| t1H0, t1H1: κ_R | within ± 30% of t1P0 [I] | replicas | — |
| P1 − P0, ρ₀₀ and Re ρ₊₋, every set and truth row | 0 | `pullControl` | null |
| P1 − P0, Re D | −0.010 ± 0.004 in every set [I] (a sample offset on the shared events) | σ ⊕ 0.004 | step 1: E3d on B₀ −0.0103 ± 0.0033, −2.2 to −3.2σ in every Re D set |
| same-row differences (wide − E3d on W_R), P1 − P0 | 0 for every parameter, Re D included | `pullControl` | the common sample offset cancels |
| selection part, W_0.8 against B₀'s truth row, Pythia | the step-1 truth-set shifts within σ ⊕ 0.01 [I] | σ ⊕ 0.01 | `step1_read.md` 2.1 (a test of the selection parts between B₀ and W_0.8, not of the estimators) |
| estimator part, FSR weights (μ_R × ½, × 2), R12, R15 against E3d, ρ₀₀ | |e| ≤ E3d's (R12 0.95×, R15 0.7×) | paired difference | round 4 (FSR shift 0.077, 0.055 against 0.081, contained jets) [round-4 prior; not validation evidence] |
| estimator part, ISR weights, P7/P8, wide sets | |e| grows with R, × 2–4 E3d's [I] | paired difference | no prior; MPI and ISR enter the region |
| estimator part, P4/P5 (CR1, CR2), wide sets | within ± 0.01 of E3d's | paired difference | round 4 CR2: R12 −0.019, R15 −0.019 against −0.024 [round-4 prior; not validation evidence] |
| estimator part, H0, R12 and R15 | × 1.5–3 E3d's [I] | paired difference | round-4 Herwig +0.125, +0.131 against +0.049 (round-4 Herwig converter caveat: an inference) [round-4 prior; not validation evidence] |
| jn sets | larger estimator parts than the region-normalised ones | — | round 4 (Herwig R15jn −0.118, Vincia +0.320) [round-4 prior; not validation evidence] |
| P2, P3, P6 wide sets | unknown, measured | — | — |
| **break-even shift** (total criterion below) | with σ₀ ≈ 0.008 (E3d on W_0.8 per 100 fb⁻¹ [I]: B₀'s 0.0063 over √(B₀ → W_0.8 factor ≈ 0.65)) and G′ = 1.3: e_max = √(e₀² + σ₀² (1 − 1/G′)), i.e. +0.6% over E3d's for H0 (e₀ ≈ 0.034), +0.9% for P5 (e₀ ≈ 0.029); **predicted outcome: every wide set fails the total criterion**, since the H0 and P7/P8 estimator parts are predicted to grow by far more than 1% | — | arithmetic (review item 2) |

**Decision rules** (as `step1_read.md` 1.2): nulls by `pairBenchmark.pullControl`, judged on ρ₀₀ and Re ρ₊₋
separately from Re D (Re D against its predicted offset), and on the same-row differences as the null of the new code;
a named prediction missed by 2–3σ of its comparison σ is a surprise, investigated before anything is built on it; rows
without a prediction quoted as value ± σ and |value| + 2σ. **The gain counts as surviving** for a set and W_R if, in
200–450 GeV, both hold (the burden of proof is on survival in both):
1. **Information**: G′ − b ≥ 1.3 and (G′ − b − 1) / σ_G′ ≥ 3, with σ_G′ from 100 shared replicas, b the bootstrap bias
   of the maximum of G′ over the sets and selections compared (as `worstShifts`: the mean over replicas of the replica
   maximum minus the observed maximum); the cell constrained (2.1, guards), and the independent-halves recomputation
   within 2σ of it.
2. **Total**: for every variation v in {P2 … P8, H0} and the four P0 weights, Δ_v + 2σ_Δ ≤ 0, with
   Δ_v = √(σ₀² / G′ + e_set,v²) − √(σ₀² + e_E3d,v²), where σ₀ is σ_stat of E3d on W_0.8 per 100 fb⁻¹, e_set,v the
   estimator part of the set on its W_R, e_E3d,v that of E3d **on W_0.8**, and σ_Δ the replica spread of Δ_v (the
   same counts on both sides). H1 is reported but enters no rule before the dipole
   reshuffle is understood (as step 1). This is not a systematic model (WP5's), only the comparison of totals that
   the shift-dominated error budget makes decisive.

Three outcomes per set and W_R: **survives** (both criteria); **does not survive** (G′ − b + 3σ_G′ < 1.3, or some
variation with Δ_v − 2σ_Δ > 0); **not resolved by these samples** (neither: the replicas cannot tell, and the report
gives the sample size that would). W_1.0 to W_1.5 enter the rule; W_R^first and W_R^b enter it only through criterion 1
(no shifts) and are reported as "would need shifts" if they pass it. If no set survives, the report names the loss
that dominates (yield: f and the hadronic-b veto, from W_R^b; contamination: κ; the axis: section 3) and, for "does
not survive", the variation that fails criterion 2; for "not resolved", the criterion and variation that are
unresolved, the measured Δ_v ± σ_Δ (or G′ ± σ_G′), and the number of events at which the replica σ would resolve it.

### 2.3 Validation (each can fail; the planted defects are run)
1. **Injected truth** (`pairBenchmark.plantWeights` on P1 against P0; ρ₀₀, Re ρ₊₋, Re D + 0.02; mode `hp` at 4M,
   `permuted` and `phi90` in quick mode): every set on every W_R recovers the plant (`plantControl`: rms of the pulls
   in the 95% band of the null simulation, largest |pull| with p > 0.01). The defects must fail it and lie > 3σ from
   the correct value (as `step1_read.md` 1.3.1). Detects: a wrong response, rows misaligned between estimators and
   truth, a selection that differs between the nominal and the planted copy.
2. **Nulls** (decision rules): P1 − P0 on ρ₀₀ and Re ρ₊₋; the same-row differences on every parameter. Detects:
   unpaired replicas and errors that are too small; the same-row null also a defect of the new sets that does not
   cancel between them and E3d.
3. **Containment join** (review item 6): on rows where `contained` is mixed, the `matched` AK8 rows of t1P0 (jet
   within 0.6 of the shower W) with the truth lepton and the LHE W in 200–450 GeV, no mass window: the LHE
   containment at 0.8 about the jet axis (`Wh_f` and `Wh − Wh_f` through `lheRow`) against the records' `contained`
   (shower-level daughters within 0.8, `vpolio.py`). Reported: the contained fraction, P(LHE-contained | contained)
   and P(LHE-contained | not contained); predicted ≥ 0.95 and ≤ 0.25 [I]; criterion: the difference ≥ 0.6. Planted
   defects, each must fail it: `lheRow` shuffled among the rows (another event's quarks almost never fall within 0.8 of
   this axis: both conditionals ≈ 0, so P(LHE-contained | contained) fails); LHE containment always true (both 1, so
   P(LHE-contained | not contained) fails). Detects: a misjoin of the LHE quarks
   to the AK8 rows, which leaves every ε unchanged and lowers only I_bound / I_parton, and a containment test that
   does not test.
4. **Monotonicity and the matrix guards** (review item 4; the check item 1 of `20261216-wp3-charge-binning.md` asks
   for): on the same rows, σ(ρ₀₀) of the combination E3d + R12 + R15 must not exceed that of any of its components by
   more than 2σ of the replica differences. Detects: an unstable information matrix (the suspected
   `precisionFromInformation` artefact); a failing cell is not quoted. The ratio of the five-free σ(ρ₀₀) to the
   ρ₀₀-alone σ is a diagnostic only (it is ≥ 1 for any positive-definite matrix, so it cannot fail). The guard itself
   is tested in `test_widecone.py` (`guards`): a 5 × 5 information with one parameter whose information is 1.2 times its
   noise (generalised eigenvalue 1.2) must be flagged unconstrained, and the same matrix with that eigenvalue 10 must
   not; planted defect, seen to fail: the eigenvalues of the information alone, without the noise. On real sets, in the
   quick run: E3d on W_0.8 with its two Im D estimators (`D_sin`, `sDsin`) replaced by Gaussian noise of the same mean
   and spread must be flagged unconstrained (Im D), and the same set unplanted must not.
5. **Debias control**: R15 of permuted rows gives ε < 0.02 for every parameter, selection and bin, and is reported as
   unconstrained by the guard of 2.1 (its information within its noise). Detects: a missing or wrong template-noise
   debias (without it, the noise information of a 7-estimator fit makes ε > 0). It does not test the pairing of
   samples (validations 1 and 2 do).
6. **The bound** (sanity, not a sharp test): the truth set at ε 0.97–1.00; no set with ε > 1 + 2σ_ε.
7. **Selection** (`analysis/tests/test_widecone.py`, new; known answers on a hand-built table of 4 events × 2 rows):
   a quark at ΔR 1.1 passes R ≥ 1.2 and fails R ≤ 1.0; the axis at φ = 3.1 with a quark at φ = −3.1 passes (wrap);
   a b at ΔR 1.3 vetoes R = 1.5 but not R = 1.2, and only the leptonic one vetoes W_R^b; the lepton within R vetoes;
   the leading passing row is chosen when both pass, the second when only it passes; W_R^first drops the event when
   the first row fails. Planted defects, each seen to fail a test: ΔR without the φ wrap; the b veto at 0.8 whatever
   R; the second row chosen; the containment of one quark only; W_R^first falling through to the second row. The
   same file tests `guards` (validation 4).
8. **Regression of B** (wiring): B₀ reproduces B's ε and I_bound / I_parton (first row of 2.2). **P0 against P0**:
   every shift 0 with σ 0.

### 2.4 Reuse and new code
Reused: `records` (`loadHP(selection=None)`, `truthLepton`, `setColumns`, `shiftWithError`, `lheMap`, `halves`,
`quickStride`), `lheTruth.p4`, `information`, `informationRead` (`bounds`, `parton`, `entry`, `cellsOf`, `sigmaOf`),
`pairBenchmark` (`compute`, `binsOf`, `harmonics`, `plantWeights`, `plantControl`, `pullControl`, `worstShifts`,
`commonEvents`, `combine`), `polar` (`responseMatrix`, `responseReplicas`, `dataCov`, `debiasedInformation`, and
`precisionFromInformation` for comparison only), `anResults.writeResult`, `submit_study.py`.
Library changes (minimal diffs; reviewer's preference, item 9, agreed by the lead):
- `pairBenchmark.compute`: `load`, `select` and `sets` arguments (defaults: `loadSet`, `baseSelection` as one
  selection labelled '', `sets`); `select` returns [(label, mask)] and the selection becomes one more key level
  like the bins ('<selection> | <bin> | <set>'); its variation body becomes a function used by both callers. The
  default call must give the same JSON as before (checked on a quick run of t1P0 against t1P1 before and after).
- `informationRead.boostedRun`: the loader and the selections as arguments; `entry` also returns the debiased
  information, its noise and the bound matrices (2.1, guards). `informationRead.py` has uncommitted changes of another
  agent: the edit waits for its commit or is coordinated through the lead.
- `records.psWeightRatios(tt, sample, names)`: the PS-weight ratios to `Baseline`, now written in
  `chargeRead.loadBoosted` and `resolved.truth`; both switched to it in the same change, with a known-answer test
  (a hand-built PSWeight table) — `records.py` and `resolved.py` also carry other agents' uncommitted changes, so the
  same coordination applies.
New:
- `analysis/studies/vpol/widecone.py`: `load(sample)` (all AK8 rows with the hard-process join, the LHE quark
  directions, only the columns used), `candidates(d, R, rowChoice='truth'|'first', bAllowed=False)`, `selections(d)`
  (the [(label, mask)] of W_R and its variants, for `compute` and `boostedRun`), `sets(d, p)`, `guards(info, noise)`.
- `analysis/studies/vpol/wideConeRead.py` (script): `info <sample>` and `shifts <nominal> --variations …`, thin
  wrappers of `boostedRun` and `compute` with the wide loader, selections and sets; `report` computes every derived
  number from the stored matrices and writes the result with `anResults.writeResult` (meta: script, samples,
  quickStride).
- `analysis/tests/test_widecone.py` (validation 7).

### 2.5 Cost
- Local: the parton proxies (35 s and 47 s, 3–5 GB; done); quick-mode (1/10) runs of `info` on t1P0 and of `shifts`
  P1 against P0 with the plants and defects, 50 replicas: [E] 10–30 min, 4–8 GB each (the measured time and memory
  replace these numbers before any submission).
- Condor (`submit_study.py`, BAD_NODES excluded), [E]: `info` t1P0, t1H0, t1H1 (3 jobs, 0.5–1.5 h each with the
  variants and the 100-replica deciding sets); `shifts`, one job per variation (10 × 0.6–0.9 h at 100 replicas: 19
  fits per variation against step 1's 24 at 200 replicas in 63 min), P0 weights (2 jobs, 0.6–0.9 h), P1 hp plants
  (1 job, 1.5–2.5 h). **Total 11–17 core-h**, under the 20 core-h of the brief; the pilot job (`shifts` t1P2, the
  predicted P2 row) is inspected first. Memory 8 GB [E], from the quick run.
- Storage: JSON and npz results < 1 GB under S; nothing on EOS.
- **Measured (2026-12-17)**, condor, one core.
  - Pilots:
    - `info` t1P0 with replicas 0–4: 54 min, 7.8 GB (load plus about 9 min per replica);
    - `shifts` t1P2: 44 min, 9.0 GB, with the four relaxed selections included.
  - Submitted (`S/jobs/info.txt`, `S/jobs/shifts.txt`; outputs `S/condor/widecone_*`):
    - `info` t1P0: the nominal plus replicas 5–19 in three blocks;
    - `info` t1H0 and t1H1: the nominal only;
    - `shifts`: P3–P8, H0 and H1, one job each; P1 with the hp plants on ρ₀₀ and Re D; the P0 weights in two jobs.
  - Expected total about 18.5 core-h with the pilots.
- **Deviations, to fit 20 core-h** (route decisions):
  - **20 information replicas** for t1P0 (every cell), not 100 for the deciding sets. Every G′ is ≥ 10σ from the
    threshold 1.3 (quick and pilot replica σ 0.005–0.04), so a ±16% uncertainty on σ cannot change an outcome.
  - **No replicas for t1H0 and t1H1.** Their κ is compared with the ± 30% band using t1P0's replica σ.
  - **Plants at full statistics on ρ₀₀ and Re D only.** Re ρ₊₋ was recovered in the quick run, and the defects failed
    there.

## 3. Step 3: a candidate centred on the W
**Revised after the quick run (4.1), at the lead's request; nothing is produced before the user decides.** The
quick run puts the gain in the selection, not in the region: W whose second quark lies 0.8–R from the AK8 axis carry
high ρ₀₀ information, and E3d on the AK8 constituents already uses it once the selection accepts them. The question
for step 3 is therefore a **detector-level selection that accepts partly contained W**, with the nominal E3d
estimators (and a wide set only where it adds information on the same rows). Two candidates:
- **(a) relaxed soft-drop window**: the AK8 row of `genSelection` with the window lowered or removed. It needs no new
  records; the cost is non-W jets (the top's b with a W quark, light jets) and one-prong W jets whose mass carries no
  containment information;
- **(b) AK8 jet plus the nearest AK4 jet within R**: the AK8 row in the window, or else an AK4 jet with pT > 30 GeV
  within R of the axis and the AK8 + AK4 mass in a W window, the AK4 jet then standing for the out-of-cone quark.
  The records have the distance and pT of the nearest AK4 jet (`near__dRmin`, `near__ptNearest`) but not its
  four-vector, so the pair mass needs new records (the AK4 four-vector per row, from the tier-1 showers); the
  estimators about the AK8 axis exist (E3d, R12, R15).

**Sizing on the existing records** (no production; `S/tools/step3_sizing.py`, quick mode): ε(E3d), ε(R12) and
I_bound of (a) and of (b) without the pair mass (the window, or an AK4 jet within R) against B₀ and against B₀
without the truth `matched`. The pair-mass version of (b) is what new records would add; its cost is a one-chunk pilot of
an `eventRecords`-style producer, after the user's decision.

**These are signal-only, generator-level numbers.** The rows are tt̄ semileptonic jets with the truth lepton, the
truth b tag and bins in the LHE pT(W). The background that a relaxed window lets in (W + jets, QCD multijet, the other
tt̄ jets at detector level) is not measured here, and it decides whether any gain survives at detector level. That is
a question for WP4 (`planning/wp4.md`), not answered by this study.

Result (t1P0, quick mode, 1 min 50 s, 3.5 GB; `S/quick/step3_sizing.log`; 200–450 GeV; rows: the leading
`genSelection` jet; G″ = I(E3d, selection) / I(E3d, B₀), ρ₀₀ five free):

| selection | rows (quick) | `matched` | `contained` | σ(ρ₀₀) truth set | σ(ρ₀₀) E3d | ε(E3d) | ε(R12) | G″ |
|---|---|---|---|---|---|---|---|---|
| B₀ | 83.7k | 1.00 | 0.95 | 0.0050 | 0.0063 | 0.61 | 0.38 | 1 |
| window (no `matched`) | 84.6k | 0.99 | 0.94 | 0.0049 | 0.0063 | 0.59 | 0.36 | 1.0 |
| soft-drop mass > 20 GeV | 105.9k | 0.97 | 0.87 | 0.0034 | 0.0047 | 0.51 | 0.38 | 1.8 |
| window or AK4 within 1.2 | 101.5k | 0.98 | 0.83 | 0.0031 | 0.0039 | 0.62 | 0.48 | 2.6 |
| window or AK4 within 1.5 | 108.2k | 0.97 | 0.80 | 0.0028 | 0.0035 | 0.62 | 0.51 | 3.2 |
| no window | 128.0k | 0.95 | 0.72 | 0.0023 | 0.0029 | 0.58 | 0.51 | 4.7 |
| AK4 within 1.2, not in the window | 16.9k | 0.93 | 0.25 | 0.0055 | 0.0092 | 0.34 | 0.28 | — |

Reading: at generator level, in the signal alone, the soft-drop window is the largest information loss of the
boosted ρ₀₀ (a factor 4.7 in I(E3d)). The fraction of jets outside the window depends on ρ₀₀ through the asymmetric
decays, and E3d about the AK8 axis carries it with ε ≈ 0.6. The wide region adds nothing on the same rows
(ε(R12) < ε(E3d) everywhere).

**Added to the batch** (the lead, 2026-12-17): the selections `window`, `no window`, `sd>20` and `window or
AK4<1.2` (`widecone.relaxed`, test `Relaxed` in `test_widecone.py`, four planted defects killed). In `info` they
get E3d, R12 and the truth set, with replica errors on G″ against `window`. In `shifts` they get E3d and the truth
set: the selection part, the estimator part on the same rows, and criterion 2 (2.2) with `window`'s E3d as the
reference (σ₀ = σ(E3d, window), G′ → G″).

**Predictions for their shifts** (written before the run; ρ₀₀, 200–450 GeV; reference: E3d on B₀ at step 1, P2
+0.011, P5 −0.029, P8 +0.018, H0 +0.034, H1 −0.058 [quoted from step 1]):
- **Estimator part, E3d.** Out of the window the jets are one-prong. Their E3d moments and their share of the
  selection are set by the shower's wide-angle radiation and by the soft-drop mass of a one-quark jet.
  - Predicted |e(no window)| ≈ 2–4 × |e(window)| for H0, H1 and the FSR weights.
  - For `sd>20` and `window or AK4<1.2`: 1.3–2 ×.
  - Pythia CR and tune (P4, P5, P7, P8): 1–2 ×.
  - P2 (b recoil) and P6: within ± 0.01 of the window's.
  - [I], no prior measurement.
- **Selection part** (truth-set shift on the selection). The window is itself shower-dependent, so
  |selection part(no window)| ≤ |selection part(window)| within σ; the relaxed selections sit in between [I].
- **Criterion 2.** With G″ = 4.7 and σ₀ ≈ 0.006, the stat gain is worth at most √(σ₀² (1 − 1/G″)) ≈ 0.0055 in
  quadrature: e_max = √(e₀² + 0.0055²), +0.0004 on H0's 0.034. Any growth of the H0 estimator part by more than about 1% of its value
  fails. **Predicted outcome: all three relaxed selections fail criterion 2**:
  - on H0 and H1 (H1 reported only);
  - for `no window` also on the FSR weights;
  - Δ_v well beyond 2σ_Δ.

  A pass would be the surprise.

  **Prior found after these predictions were written, before any result** (the predictions are not changed):
  - The round-4 systematics of the AN (`make_syst.py --nowindow`, `syst_table_had_nowindow.tex`; 4M round-4
    records, total shifts with the response recomputed under the weights) give FSR-weight shifts of ρ₀₀ that are
    **far smaller without the window**:
    - μ_R × 2: W⁺ +0.005 ± 0.003 and W⁻ +0.004 ± 0.002, against −0.052 ± 0.006 with the window;
    - μ_R × ½: W⁺ −0.002 ± 0.009 and W⁻ −0.013 ± 0.008, against +0.096 ± 0.027 with the window.
  - So in that setup the window, not the out-of-window substructure, carried the FSR sensitivity. This argues
    against the prediction for the FSR weights on `no window`.
  - It did not measure Herwig or the Pythia variations without the window.

**Earlier plan of this step** (kept as an option): only if section 2 shows that the axis or the AK8 threshold is the binding loss and the gain could survive with a
better candidate. The proxy bounds the re-centring gain: the AK8 axis and its threshold cost a factor 1.34–1.75 in
I_bound against the W axis (2.2). If contamination (κ) or the shower shifts are the binding loss, re-centring does
not help, and the candidate to size is a groomed large-radius jet (soft drop or trimming of an R = 1.2–1.5 jet
clustered from the ntuple particles), whose E1C estimators about its own axis would replace the ungroomed regions.
Either way: new records from the tier-1 showers (the shower files are on EOS, `20261212_vpolshower`; `vpolrecluster`
and an `eventRecords`-style producer from the `Part_*` branches), the cost measured on one chunk, and the lead asked
before more.

## 4. Results
### 4.1 Quick-mode known-answer run (t1P0, 1/10 of the rows, 4 replicas; 2026-12-17)
`wideConeRead.py info t1P0` in quick mode (`S/quick/v2/`; 4 min 14 s and 3.5 GB for the nominal with 2 replicas, 2 min
15 s for a block of 2 replicas), report `S/quick/result_wide_cone_quick.json`. Replica σ from 4 replicas only; the
full run replaces every number here.

Known-answer checks (2.3), the validation evidence:

| Check | Prediction | Quick run |
|---|---|---|
| B₀ regression: ε, I_bound / I_parton (ρ₀₀ / Re ρ₊₋ / Re D) | 0.61 / 0.84 / 0.67; 0.101 / 0.377 / 0.205 | 0.61 / 0.84 / 0.67; 0.101 / 0.377 / 0.205 |
| truth set ε | 0.97–1.00 | 0.97–1.00 in every cell |
| debias control (R15 of permuted rows) | ε < 0.02, unconstrained | ε 0.00, σ = ∞ (unconstrained) |
| guard plant (E3d with noise Im D estimators, W_0.8) | Im D unconstrained | Im D σ = ∞; the other four as E3d |
| containment join | ≥ 0.95 and ≤ 0.25; difference ≥ 0.6 | 0.947 and 0.070; difference 0.877 (passes); defects −0.001 (lheRow shuffled) and 0 (always true), both fail |

Comparisons with predictions (2.2). They are not validation evidence. The rows marked "round-4 prior" take their
bands from round-4 numbers, and the others from the proxy:

| Quantity | Prediction | Quick run |
|---|---|---|
| ε(R08) / ε(E3d), W_0.8 (round-4 prior) | 1.00 ± 0.05 | 1.00 |
| κ ρ₀₀: R10, R12, R15, R12jn, R15jn (round-4 prior) | 0.80, 0.61, 0.41, 0.36, 0.16 (± 20%) | 0.83, 0.66, 0.47, 0.42, **0.21** |
| κ Re ρ₊₋: R12, R15 (round-4 prior) | 0.53, 0.26 | 0.53, 0.25 |
| B₀ → W_0.8 factor, ρ₀₀ | 0.5–0.8 | **0.89** |
| row choice W_0.8 / W_0.8^first | 1.00–1.15 | 1.02 |
| I_bound / I_parton ρ₀₀, W_R (R 0.8 … 1.5) | 0.066, 0.110, 0.138, 0.147 × c | 0.080, 0.117, 0.139, 0.142 (c = 1.21, 1.06, 1.01, 0.97) |
| I_bound / I_parton ρ₀₀, W_R^b | 0.082, 0.156, 0.232, 0.326 × c | 0.100, 0.168, 0.240, 0.329 |
| I_bound(W_R) / I_bound(W_0.8): R 1.0, 1.2, 1.5 | 1.67, 2.09, 2.23 (± 20%) | 1.46, 1.74, 1.77 |
| G′ ρ₀₀, region set on its W_R: R10, R12, R15 (band from the round-4 κ) | 0.67–1.34, 0.64–1.27, 0.46–0.91 | **1.45, 1.67, 1.49** (± 0.01–0.04) |
| G′ of E3d + R12 + R15 on W_1.5 | ≥ its components | 1.79 (E3d 1.74, R15 1.49) |
| G′ ρ₀₀, W_R^b below W_R | yes | **no**: 1.48, 1.90, 2.09 |

Misses and their causes:
- **B₀ → W_0.8 = 0.89** (predicted 0.5–0.8): the proxy's c is 1.21 at R = 0.8 (edge of its range), and ε(E3d) is
  0.68 on W_0.8 against 0.61 on B₀, where the card assumed them equal. Both enter the product.
- **R15jn κ 0.21** against 0.16 ± 20% (0.13–0.19): a miss by 10% of the value outside the band, in quick mode;
  checked again in the full run before it is called a surprise or not.
- **Containment join**: P(LHE-contained | contained) 0.947, against the predicted ≥ 0.95 [I]; the criterion (the
  difference ≥ 0.6) passes, and the defects fail it. Read: 5% of jets whose shower-level daughters are within 0.8 have
  an LHE quark just outside 0.8 (shower recoil). The join is right.
- **G′ (the surprise)**: predicted ≤ 1.34 at every R, measured 1.45–1.79 at R ≥ 1.0. **The gain is the truth
  containment out to R, not the wide estimators.** The existing E3d set on the same rows gives the same G′ (W_1.0
  1.50, W_1.2 1.79, W_1.5 1.74), and the combination E3d + R12 + R15 adds nothing to E3d on the same rows (1.82
  against 1.79 on W_1.2, 1.79 against 1.74 on W_1.5). The card's model G′ = κ × [0.5, 1] × the bound ratio assumed
  that a set keeps on W_R the ε it has on W_0.8; it does not. ε(R12) is 0.45 of the bound on W_0.8 and 0.66 on
  W_1.2, while ε(E3d) stays 0.68–0.70 on every W_R.
- **Added-row diagnostic** (`S/tools/added_rows.py`, `S/quick/added_rows.log`): W_1.2 \ W_0.8 is 13.0k rows,
  against 92.9k in W_0.8. In every one of them an LHE quark lies 0.8–1.2 from the axis; 22% are shower-contained, and
  97% of W_0.8 is. The ρ₀₀ information per row is high there: the truth set alone on the added rows gives σ 0.0087,
  against 0.0056 on all of W_0.8 at seven times the rows. These are asymmetric decays (|cos θ*| near 1), where the
  ρ₀₀ templates differ most. On the added rows alone, ε(E3d) is 0.34 and ε(R12) 0.42 (W_1.5: 0.28 and 0.35); on the
  shower-contained part ε(E3d) is 0.64, on the rest 0.14. The shape information is not additive over subsets of
  different acceptance, so the union W_1.2 has ε(E3d) 0.70 although the added rows alone have 0.34.
- Reading: on these truth selections a wider region about the AK8 axis adds no estimator information, and the gain
  comes from accepting W whose second quark lies outside the AK8 jet. It is a gain of a truth selection that no
  detector-level selection makes as it stands (limit 2 of section 1). Criterion 1 passes for every set at R ≥ 1.0
  (including E3d), which by the one-sided conclusion of section 1 is a reason for step 3, not a result. Criterion 2
  (the shifts, E3d on each W_R included) is still to be run.

### 4.2 Quick-mode known-answer runs of the shifts and of the code changes (2026-12-17)
- **Default `pairBenchmark.compute` unchanged**: HEAD's and the extended `pairBenchmark.py` on t1P0 against t1P2
  (control t1P1, plants ρ₀₀ and Re D in modes hp and permuted, LHE chunks 0–1, bins 200–300–450, the nominal
  one-point and truth sets, 20 replicas) give identical JSON (`S/regress/`; 11 min 45 s, 3.4 GB each). That run
  used the version of 07:16. The later edits (the single-bin `binsOf`, the `--weights` branch) were rerun the same
  way on 2026-12-17 (`S/regress/new2.json`), byte-identical to HEAD's.
- **Shifts, quick** (`wideConeRead.py shifts t1P0 --controls t1P1`, plants +0.02 on ρ₀₀, Re ρ₊₋, Re D in modes hp,
  permuted, phi90, weights `fsrdefhi`, `isrdefhi`, 50 replicas; `S/quick/shifts_P1.log`; 66 min, 3.4 GB, 2.4 CPU-h):
  - injected truth (`hp`) recovered on every set and W_R: pull rms 0.97, 0.72, 0.97 (null 95% bands
    [0.64–0.67, 1.38–1.44]), largest |pull| 2.8, 1.9, 2.4;
  - planted defects fail as they must: `permuted` rms 70, 106, 85; `phi90` rms 2.7, 218, 145 (each null p < 0.001);
  - P1 − P0 null: 115 pulls, rms 1.01 (95% [0.65, 1.41]), largest 2.51 (p 0.39); in the profiling rerun with the
    relaxed selections, 195 pulls, rms 1.03, largest 2.58 (p 0.38);
  - Re D, P1 − P0, E3d on W_0.8: −0.015 ± 0.008, against the predicted −0.010 ± 0.004 (within 1σ).
- **Cost model** (cProfile of a quick run): 82% of the shift time is in `shiftWithError` itself, and most of that is
  the Poisson counts over the whole LHE record (4M per replica, independent of the selection's rows). The full-mode
  time per replica is therefore far below ten times the quick one. `binsOf` now computes a single bin once (it used
  to repeat the same bin as the whole range).

### 4.3 Information, full statistics (t1P0 with 20 replicas; t1H0, t1H1 nominal; 2026-12-17)
Report `result_wide_cone_info_v2` in `anResults.RESULTS` (`/uscms_data/d3/srothman/vpolgen/vpolresults/`;
`wideConeRead.py report`, the eight `info` outputs under
`S/condor/widecone_{pilot_info,info}/out/`). Every cell is constrained by the guard (no generalised eigenvalue below
3). The report computes the two recomputations of the deciding cells (`halvesCheck`, `innerCheck` in the result; G′ of
ρ₀₀ against the nominal, in units of its replica σ):
- with 100 inner replicas, every G′ is within 0.0001 of the nominal (|pull| ≤ 0.01);
- with the response and covariance from independent halves, every cell is within 2σ except W_0.8^first E3d (+2.67σ;
  0.9834 against 0.9820), W_0.8^first R08 (+2.10σ) and W_1.2^b R12 (−2.05σ; 1.862 against 1.875). The largest
  difference is 0.014 (W_1.2^b R12).

Criterion 1 (2.2) includes this check. It turns W_1.2^b R12 from passes to not resolved. The other two cells are not
candidates, and no other outcome changes.

| quantity (ρ₀₀, five free; 200–450 GeV) | prediction | t1P0 | t1H0 | t1H1 |
|---|---|---|---|---|
| B₀ regression ε; I_bound/I_parton (ρ₀₀ / Re ρ₊₋ / Re D) | 0.61 / 0.84 / 0.67; 0.101 / 0.377 / 0.205 | 0.613 / 0.836 / 0.668; 0.102 / 0.377 / 0.204 | — | — |
| truth set ε; debias control | 0.97–1.00; unconstrained | 0.973–0.987; unconstrained in every cell | — | — |
| containment join, difference (P(·\|c), P(·\|nc)) | ≥ 0.6 (≥ 0.95, ≤ 0.25) | 0.876 (0.946, 0.070) | 0.822 (0.929, 0.106) | 0.764 (0.874, 0.110) |
| κ R10, R12, R15 (round-4 prior) | 0.80, 0.61, 0.41 ± 20% | 0.828, 0.651, 0.462 (± 0.001) | 0.852, 0.686, 0.494 | 0.853, 0.686, 0.491 |
| κ R12jn, R15jn (round-4 prior) | 0.36, 0.16 ± 20% | 0.411, **0.204** | 0.441, 0.216 | 0.424, 0.199 |
| κ Re ρ₊₋ R12, R15 (round-4 prior) | 0.53, 0.26 ± 25% | 0.523, 0.250 | 0.531, 0.257 | 0.524, 0.249 |
| B₀ → W_0.8 | 0.5–0.8 | **0.874 ± 0.004** | 0.934 | 0.901 |
| row choice W_0.8 / W_0.8^first | 1.00–1.15 | 1.018 ± 0.001 | 1.016 | 1.022 |
| I_bound(W_R) / I_bound(W_0.8), R 1.0, 1.2, 1.5 | 1.67, 2.09, 2.23 ± 20% | 1.452, 1.734, **1.770** | 1.460, 1.733, 1.745 | 1.482, 1.771, 1.804 |
| I_bound(W_R^b) / I_bound(W_0.8^b) | 1.90, 2.83, 3.98 ± 20% | 1.674, 2.393, 3.287 | 1.687, 2.405, 3.290 | 1.702, 2.430, 3.330 |
| I_bound(W_R^b) / I_bound(W_0.8) | 2.36, 3.52, 4.94 ± 20% | 2.093, 2.992, 4.110 | 2.127, 3.032, 4.147 | 2.121, 3.027, 4.148 |
| G′ R10/W_1.0, R12/W_1.2, R15/W_1.5 | 0.67–1.34, 0.64–1.27, 0.46–0.91 | **1.436, 1.656, 1.481** (± 0.005–0.007) | 1.462, 1.697, 1.532 | 1.469, 1.684, 1.481 |
| G′ E3d on W_1.0, W_1.2, W_1.5 | — | 1.487, 1.779, 1.735 | 1.498, 1.786, 1.741 | 1.513, 1.794, 1.729 |
| G′ E3d + R12 + R15 on W_1.5 (≥ components) | ≥ 1.735 | 1.777 ± 0.007 | 1.805 | 1.776 |
| G′ W_R^b below W_R | yes | **no**: 1.460, 1.875, 2.055 | 1.481, 1.912, 2.111 | 1.495, 1.905, 2.062 |
| G′ Re ρ₊₋ < 1 for every wide region | yes | yes: 0.851, 0.632, 0.324 | 0.846, 0.624, 0.321 | 0.846, 0.618, 0.306 |
| t1H0, t1H1 κ within ± 30% of t1P0 | yes | — | yes (≤ +7%) | yes (≤ +6%) |
| G″ against `window`: `no window`, `sd>20`, `window or AK4<1.2` | — (sized 4.7, 1.8, 2.6 in quick) | 4.565 ± 0.018, 1.776 ± 0.006, 2.630 ± 0.010 | 4.943, 1.923, 2.778 | 4.749, 1.906, 2.706 |

Criterion 1 (G′ − b ≥ 1.3 and (G′ − b − 1)/σ ≥ 3; b = 0.00): **passes** for R10, R12, R15 and E3d + R12 + R15 on
their W_R; for E3d on W_1.0, W_1.2 and W_1.5; for R12jn on W_1.2 and W_1.5; and for all the ^first and ^b
variants except W_1.2^b R12 (not resolved by the halves check, above). It **fails** for R15jn on W_1.5 (1.054) and for every set on W_0.8.

Reading against the predictions:
- **κ**, compared with its round-4 prior (not validation evidence; the validation is the known-answer checks of 4.1
  and the table above): within the bands except R15jn (0.204 against 0.13–0.19). That is a miss of 0.014 beyond the band, with
  σ 0.001 from replicas. Round 4 measured the σ ratio on contained W jets in the window, not on W_0.8, and that is
  the likely cause [I]. Nothing is built on R15jn.
- **I_bound ratios**: R 1.0 and 1.2 are within ± 20%. At R 1.5, W_R gives 1.770 against 1.78–2.68, just below the
  band. W_R^b at 1.5 is 3.287 against 3.18–4.78 (within) and 4.110 against 3.95–5.93 (within). The proxy's AK8 axis
  model (c) is the stated source of the spread.
- **B₀ → W_0.8 = 0.874** against 0.5–0.8: the cause is in 4.1 (c = 1.21 at R 0.8, and ε(E3d) 0.68 on W_0.8 against
  0.61 on B₀).
- **G′, the surprise of 4.1, confirmed at full statistics.** E3d alone gives as much G′ as any wide set on the same
  W_R, and the gain is in the truth containment (4.1, added-row diagnostic). Herwig (H0, H1) reproduces the readings,
  though not every ratio to 3%:
  - every G′ of ρ₀₀ is within +3.4% (the largest: R15 on W_1.5, H0 1.532 against 1.481); G′ of Re ρ₊₋ is within
    −5.6% (R15, H1 0.306 against 0.324);
  - κ is within +7.3% (R12jn, H0);
  - the B₀ → W_0.8 factor is +6.9% (H0) and +3.1% (H1);
  - G″ is +2.9% to +8.3% (`window or AK4<1.2`, H1, to `no window` and `sd>20`, H0).
- **W_R^b above W_R** (predicted below): allowing the hadronic b inside R adds more yield than its radiation costs
  in ε (ε(E3d) 0.49–0.53 on W_R^b against 0.67–0.70 on W_R; bound ratio 4.11 against 1.77 at R 1.5).

### 4.4 Shower sensitivity, full statistics (2026-12-17; revised after the results review)
Result `result_wide_cone_v2` in `anResults.RESULTS` (`/uscms_data/d3/srothman/vpolgen/vpolresults/`; it replaces
`result_wide_cone`, the version before the review: same numbers, plus the review's keys and the criterion-1 halves
check, without the reference's self-comparison). Inputs:
- the eight `info` outputs (4.3);
- 11 + 1 `shifts` outputs (`S/condor/widecone_{pilot_shifts,shifts}/out/`), 100 replicas each, 200–450 GeV.

Every input is round-5 MC: the tier-1 records t1P0–t1P8, t1H0 and t1H1, and the step-1 and WP3 B reads of the same
records. Round-4 numbers appear only as the priors of predictions (κ bands, the wide-set FSR, CR and Herwig ratios,
the jn sets, and the `make_syst --nowindow` prior of §3). None of them enters a result or a decision.

The review (`reviews/20261217-wide-cone-results.md`) added:
- the diagnostics `S/tools/{w08_split,relaxed_split,mixing_test,sd_split}.py` (quick mode; logs and JSON in `S/quick/`
  and `S/review/`; σ from their 30 replicas);
- two condor jobs (`S/condor/widecone_review/`).

The decision rules are `widecone.plainSigma`, `biasOfMax`, `criterion1` and `criterion2`. Their known-answer tests
are `Rules` in `test_widecone.py`; 11 planted defects are killed.

**Validation.**
- **Plants (P1, hp, +0.02).**
  - ρ₀₀: pull rms 1.01 (95% [0.74, 1.31]), largest 2.6.
  - Re D: rms 1.36 against [0.72, 1.33], largest 3.0 (p 0.16), just outside the band. P1's own Re D offset cancels in
    the pull by construction, so it is not the cause.
  - Per parameter over the 23 sets, the Re D plant's pull rms (mean) is:

    | ρ₀₀ | Re ρ₊₋ | Im ρ₊₋ | Re D | Im D |
    |---|---|---|---|---|
    | 1.35 (−0.84) | 1.10 (−0.77) | 1.31 (+0.75) | 1.33 (−0.61) | 1.67 (+1.39) |

    The residuals are ≤ 1.4 × 10⁻⁴ (0.7% of the plant), against a median σ of 4 × 10⁻⁵ (`S/tools/plant_resid.py`).
  - The proposed cause [I]: the plant reweights P1's rows while the response is P0's, a second-order term
    δ (R_P1 − R_P0)/R. The test is the same plant on P0 against P0 (condor
    job `p0plant`, E3d on the eight selections, 100 replicas, 0.86 core-h;
    `S/condor/widecone_review/out_p0/`). It gives 40 pulls, rms 0.88 (95% [0.68, 1.38]), largest 2.4. The residuals
    are ≤ 1.1 × 10⁻⁸, which is numerical precision.
  - With P0's own rows and response the plant is recovered exactly. The 10⁻⁴ residuals of the P1 plant therefore come
    from fitting P1's rows with P0's response, as proposed. They are 0.7% of the plant, and nothing in the conclusions
    depends on them.
- **Nulls.**
  - P1 − P0, ρ₀₀ and Re ρ₊₋: 78 pulls, rms 1.09 (95% [0.60, 1.54]), largest 2.84 (p 0.13).
  - Re D, P1 − P0: −0.008 to −0.012 in every set, against the predicted −0.010 ± 0.004 (|pull| ≤ 0.36).
  - Same-row differences: 35 pulls, rms 0.79, largest 1.50 (p 0.95).
  - pairBenchmark's own all-parameter control of P1 (shift/σ, Re D included) has rms 1.37 at its 95% edge, largest
    3.54. That is the real P1 Re D offset, which this control does not subtract.
- **P2 pilot**: E3d on `window` +0.0118 ± 0.0041, against step 1's B₀ +0.0113 ± 0.0037. The Herwig rows differ:
  see surprise 3.

**Selection parts** (hard-process truth-set shift on the selection), ρ₀₀:

| selection | P2 | P3 | P4 | P5 | P6 | P7 | P8 | H0 | H1 | FSR hi | FSR lo | ISR hi | ISR lo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| window | +0.004 | +0.002 | +0.006 | −0.008 | +0.004 | +0.001 | +0.004 | +0.056 | +0.024 | −0.020 | +0.013 | −0.011 | +0.009 |
| no window | +0.002 | −0.001 | +0.000 | −0.000 | −0.002 | +0.000 | +0.001 | −0.002 | −0.006 | −0.001 | +0.000 | −0.001 | +0.001 |
| sd>20 | +0.006 | −0.002 | +0.004 | −0.002 | +0.000 | +0.002 | +0.000 | −0.002 | −0.026 | −0.026 | +0.019 | −0.008 | +0.006 |
| window or AK4<1.2 | +0.004 | +0.000 | +0.001 | −0.004 | −0.003 | +0.000 | +0.002 | +0.012 | +0.002 | −0.003 | +0.002 | −0.006 | +0.005 |
| W_0.8 … W_1.5 | ≤ 0.005 | | | | | | | +0.002 … +0.007 | −0.004 … −0.014 | −0.003 … −0.008 | | | |

- **Prediction met**: |selection part(no window)| ≤ |selection part(window)| everywhere (H0 −0.002 against +0.056).
- **Met**: the selection part of W_0.8 is within 0.01 of the window's truth set for every Pythia variation (largest
  difference P5, 0.009).
- **Not met: "the relaxed selections sit in between".** For `sd>20` the selection part is larger in magnitude than
  the window's:
  - FSR hi −0.0262 ± 0.0013 against −0.0204 ± 0.0018;
  - FSR lo +0.0188 ± 0.0006 against +0.0126 ± 0.0009;
  - H1 −0.0256 against +0.0244.

  The quick split (`sd_split.py`) does not attribute this. For H1, the window (+0.022 ± 0.011), the rows `sd>20`
  adds below it (+0.010 ± 0.014) and those above it (+0.017 ± 0.029) are all positive, while their union is
  −0.029 ± 0.007. The parts are not additive, because rows migrate across the window edges between subsets of the
  union.
  - Reading [I]: a selection part is set by the migration across each cut edge. The 20 GeV edge, where partly
    contained one-prong jets sit, is as shower-sensitive as the window edges, so loosening the cut does not shrink
    it monotonically.
  - Test: the selection part as a function of the lower cut (10, 20, 30, 40 GeV). Not run; nothing here depends on
    it.

**Estimator parts** (set − truth set on the same rows), ρ₀₀, σ 0.001–0.004:

| set, selection | P2 | P3 | P4 | P5 | P6 | P7 | P8 | H0 | H1 | FSR hi | FSR lo | ISR hi | ISR lo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E3d, window | +0.008 | −0.005 | +0.001 | −0.019 | +0.009 | −0.010 | +0.013 | −0.013 | −0.100 | −0.043 | +0.029 | −0.006 | +0.005 |
| E3d, no window | +0.002 | +0.000 | +0.001 | −0.003 | +0.001 | −0.002 | +0.004 | +0.028 | −0.013 | +0.012 | −0.008 | −0.005 | +0.005 |
| E3d, sd>20 | +0.009 | −0.002 | +0.002 | −0.011 | +0.009 | −0.007 | +0.011 | +0.009 | −0.085 | −0.035 | +0.025 | −0.007 | +0.006 |
| E3d, window or AK4<1.2 | +0.004 | −0.003 | +0.001 | −0.007 | −0.001 | −0.004 | +0.006 | +0.002 | −0.035 | +0.004 | −0.002 | −0.003 | +0.003 |
| E3d, W_0.8 | +0.010 | −0.008 | +0.001 | −0.020 | +0.008 | −0.010 | +0.012 | **−0.087** | **−0.180** | −0.045 | +0.031 | −0.005 | +0.004 |
| E3d, W_1.0 | +0.006 | −0.004 | +0.000 | −0.012 | +0.002 | −0.008 | +0.008 | −0.031 | −0.098 | −0.012 | +0.008 | −0.001 | +0.001 |
| R10, W_1.0 | +0.002 | −0.003 | −0.004 | −0.005 | +0.008 | −0.011 | +0.010 | −0.032 | −0.120 | −0.024 | +0.016 | −0.005 | +0.004 |
| E3d, W_1.2 | +0.005 | −0.001 | +0.001 | −0.009 | +0.001 | −0.005 | +0.006 | +0.000 | −0.065 | +0.000 | −0.000 | −0.001 | +0.001 |
| R12, W_1.2 | +0.000 | +0.001 | −0.002 | −0.006 | +0.012 | −0.009 | +0.012 | +0.021 | −0.077 | −0.013 | +0.009 | −0.006 | +0.005 |
| E3d, W_1.5 | +0.005 | −0.001 | +0.001 | −0.008 | −0.001 | −0.002 | +0.005 | +0.021 | −0.050 | +0.007 | −0.005 | −0.002 | +0.002 |
| R15, W_1.5 | −0.009 | +0.004 | −0.003 | −0.006 | +0.010 | −0.002 | +0.009 | +0.056 | −0.041 | −0.001 | +0.002 | −0.004 | +0.003 |
| E3d + R12 + R15, W_1.5 | +0.004 | −0.001 | −0.000 | −0.008 | +0.002 | −0.002 | +0.006 | +0.020 | −0.056 | +0.003 | −0.002 | −0.004 | +0.003 |

**Same-row differences** (set − E3d on the set's own W_R, ρ₀₀; the card's basis for the wide-set predictions, 2.1):

| set, selection | P2 | P3 | P4 | P5 | P6 | P7 | P8 | H0 | H1 | FSR hi | FSR lo | ISR hi | ISR lo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R10 − E3d, W_1.0 | −0.004 | +0.001 | −0.004 | +0.007 | +0.007 | −0.003 | +0.002 | −0.001 | −0.021 | −0.011 | +0.008 | −0.0037 | +0.0030 |
| R12 − E3d, W_1.2 | −0.005 | +0.002 | −0.004 | +0.003 | +0.011 | −0.004 | +0.006 | +0.021 | −0.012 | −0.013 | +0.009 | −0.0047 | +0.0038 |
| R12jn − E3d, W_1.2 | −0.009 | +0.005 | −0.003 | +0.003 | +0.006 | +0.005 | −0.002 | −0.009 | +0.035 | +0.008 | −0.004 | +0.0074 | −0.0059 |
| R15 − E3d, W_1.5 | −0.014 | +0.005 | −0.003 | +0.002 | +0.011 | −0.001 | +0.004 | +0.035 | +0.009 | −0.009 | +0.006 | −0.0017 | +0.0014 |
| R15jn − E3d, W_1.5 | −0.021 | +0.011 | +0.001 | +0.008 | +0.004 | +0.018 | −0.015 | −0.046 | +0.082 | +0.020 | −0.012 | +0.0211 | −0.0167 |
| E3d + R12 + R15 − E3d, W_1.5 | −0.001 | +0.000 | −0.001 | +0.000 | +0.003 | −0.001 | +0.001 | −0.001 | −0.006 | −0.004 | +0.003 | −0.0013 | +0.0007 |

σ: 0.001–0.002 for the region sets and 0.003–0.004 for the jn sets (FSR 0.0004–0.002, ISR 0.0001–0.0006); the
combination 0.0005–0.0012.

**Surprise 1: E3d on W_0.8 has a large Herwig estimator part. It is the contained-W value, and the window's small one
is a cancellation.**
- The values: E3d on W_0.8 is H0 −0.087 ± 0.003 and H1 −0.180 ± 0.003. On the window it is −0.013 ± 0.003 and
  −0.100 ± 0.003.
- The quick split (`w08_split.py`, H0):

  | rows | e |
  |---|---|
  | W_0.8 inside the window | −0.075 ± 0.012 |
  | W_0.8 outside the window | −0.063 ± 0.021 |
  | the window's rows outside W_0.8 | +0.264 ± 0.032 |

- The rows outside W_0.8 are 7.9% of the window (weighted). Each of them has an LHE quark beyond 0.8 of the axis
  (`widecone_review/window_comp.py`). So the window is 92.1% contained W, with e ≈ −0.075, and 7.9% LHE-uncontained
  rows, with e ≈ +0.26.
- E3d on W_0.8 is therefore what E3d does on contained W, and the window is the mixture.
- B₀ is the window minus the 1.2% of rows that fail `matched`, so at least 6.7% of its rows are LHE-uncontained too.
- Consequences:
  - (a) The reference of the relaxed selections (the window) is itself a mixing-fraction cancellation. A
    detector-level change of the 8% uncontained share would move e(window) as well [I].
  - (b) Under the card's rule, the W_R sets pass every H0 and FSR variation (below). W_R adds exactly the partly
    contained rows (4.1, added-row diagnostic), so these passes come from the same cancellation, not from
    robustness.
  - (c) The nominal selection (the window, and B₀) owes its small Herwig estimator part to this cancellation. That is
    a finding for step 1's shower budget and for WP4 (verdict).

**Surprise 2: the relaxed selections have small estimator parts by cancellation, and the total moves with the mixing
fraction (measured).**
- The quick split (`relaxed_split.py`):

  | rows | FSR hi, e | H0, e |
  |---|---|---|
  | window | −0.044 ± 0.005 | −0.020 ± 0.010 |
  | AK4 within 1.2, not in the window | +0.084 ± 0.008 | +0.086 ± 0.019 |
  | their union (`window or AK4<1.2`) | +0.003 ± 0.003 | +0.007 ± 0.007 |
  | out-of-window rows of `no window` | +0.067 ± 0.005 | +0.111 ± 0.010 |

- Each part is fitted with its own response, and information does not add: I(E3d) of the union is 66.8k, against
  25.0k + 11.7k for the parts. The union is therefore not the weighted sum of its parts. The information-weighted
  average of the parts is −0.004 (FSR hi) and +0.014 (H0), against the union's +0.003 and +0.007. "Cancel" is the
  right word qualitatively, but it is not an identity.
- **The mixing test** (`mixing_test.py`, quick): the share of the AK4-not-window rows is changed by k. For k = ½ they
  are kept for even LHE ids only; for k = 2 the window rows are. Both samples lose the same events. The estimator
  part of the union:

  | k | FSR hi | H0 | H1 |
  |---|---|---|---|
  | ½ | −0.0074 ± 0.0037 | −0.004 ± 0.007 | −0.055 ± 0.009 |
  | 1 | +0.0030 ± 0.0029 | +0.007 ± 0.007 | −0.040 ± 0.007 |
  | 2 | +0.0157 ± 0.0034 | +0.014 ± 0.009 | −0.023 ± 0.008 |

  - The estimator part moves with the mixing fraction: by 0.023 for FSR hi over a factor 4 in k.
  - Criterion 2 against the window, in the same run (`S/review/mixing_read.txt`; σ₀ = 0.0063 at full statistics,
    G″(k) = 1 + k (2.63 − 1) [an approximation]):
    - FSR hi passes at every k (Δ −0.035, −0.039, −0.028, σ 0.003–0.007);
    - H0 is not resolved at any k in quick mode (σ_Δ 0.009–0.014).
  - Full statistics (`mixing_full.py`, condor, 0.53 core-h; `S/condor/widecone_review/out/mixing_full_read.txt`). The
    window's e reproduces the result's (−0.0129 ± 0.0029 for H0, −0.0428 for FSR hi):

    | k | FSR hi, e | FSR hi, Δ | H0, e | H0, Δ |
    |---|---|---|---|---|
    | ½ | −0.0079 ± 0.0011 | −0.0340 ± 0.0016, passes | −0.0039 ± 0.0022 | −0.0083 ± 0.0018, passes |
    | 1 (result) | +0.0035 ± 0.0009 | −0.0380 ± 0.0023, passes | +0.0019 ± 0.0020 | −0.0101 ± 0.0032, passes |
    | 2 | +0.0143 ± 0.0011 | −0.0286 ± 0.0024, passes | +0.0079 ± 0.0022 | −0.0059 ± 0.0040, not resolved (×1.8) |
- Reading:
  - The cancellation is measured, and so is the dependence on the mixing fraction: e grows by 0.022 (FSR hi) and
    0.012 (H0) from k = ½ to 2.
  - Over k ∈ [½, 2] the FSR outcome does not flip. H0 passes at k ≤ 1 and is not resolved at k = 2. The union's |e| would exceed the window's 0.044 only for an
    information share of the added rows above about 0.7, which is k ≈ 4–5 [I: linear in the share].
  - What a detector-level selection and its backgrounds do to the share is not measured here.

**Surprise 3: the Herwig shift of E3d on the window differs from step 1's B₀.**
- The values:
  - window H0 +0.0435 ± 0.0036 and H1 −0.0753 ± 0.0039, against B₀ (`step1_read.md`) +0.034 and −0.058 (± 0.004);
  - the Pythia rows agree (P2, P5, P8 within 0.002).
- The quick paired difference B₀ − window, from the same run (`mixing_test.py`):
  - H0 −0.0092 ± 0.0026;
  - H1 +0.0220 ± 0.0036;
  - FSR hi +0.0014 ± 0.0017.

  This reproduces both full-statistics differences (−0.0095, +0.017) in sign and size.
- The window and B₀ differ by the 1.2% of rows that fail `matched`: 997 of 84 648 quick rows in t1P0, 672 of 65 349
  in t1H0. Their selection parts agree (H0 +0.048 against +0.050), so the difference is in the estimator part.
- So 1% of rows, whose jet is not within 0.6 of the shower-level W, moves the Herwig shift by 0.01–0.02. On their own
  these rows do not constrain E3d (H0 shift +1.7 ± 5.7).
- Reading [I]: these rows carry outlying estimator values. Test: E3d's estimator moments on these rows, P0 against H1.
- `matched` is a truth selection with no detector-level counterpart, so the step-1 Herwig numbers (B₀) and the
  window's differ by more than their σ. That goes to step 1 and WP4 with surprise 1.

**Criterion 2, the card's rule** (2.2; reference E3d on W_0.8; H1 reported only). For each set the table lists every
variation that does not pass, with Δ ± σ_Δ and the factor on the events at which the replica σ would resolve it:

| set on W_R | outcome | variations that do not pass |
|---|---|---|
| R08 / W_0.8 | fails | H0 +0.0184 ± 0.0006; not resolved P3 (−0.0008 ± 0.0004, ×1.1), P4 (×15), ISR hi and lo (×1.1, ×1.2) |
| R10 / W_1.0 | not resolved | P4 (−0.0001 ± 0.0016, ×10³), P6 (×46), P7 (×273), P8 (−0.0023 ± 0.0019, ×2.7) |
| R12 / W_1.2 | not resolved | P4 (−0.0010 ± 0.0014, ×8), P6 (+0.0024 ± 0.0020, ×2.8), P7 (×4.1), P8 (×71) |
| R15 / W_1.5 | not resolved | P2 (×21), P3 (−0.0035 ± 0.0027, ×2.4), P4 (×16), P6 (×32), P8 (−0.0036 ± 0.0027, ×2.3) |
| R12jn / W_1.2 | not resolved | P2 (−0.0051 ± 0.0031, ×1.5), P3 (×2.3), P4 (×13), P6 (×4.4), ISR hi (−0.0002 ± 0.0004, ×12) |
| R15jn / W_1.5 | fails | ISR hi +0.0113 ± 0.0006, ISR lo +0.0081 ± 0.0004; not resolved P2, P3, P4, P6, P7, P8 |
| E3d + R12 + R15 / W_1.5 | not resolved | P4 (−0.0017 ± 0.0010, ×1.3) |
| E3d / W_1.0 | not resolved | P4 (−0.0012 ± 0.0008, ×1.6), P7 (−0.0026 ± 0.0018, ×2.0) |
| E3d / W_1.2, W_1.5 | not resolved | P4 (−0.0016 ± 0.0008 and ± 0.0009, ×1.0 and ×1.4) |

- Every H0 and FSR Δ passes, because the reference carries the contained-W estimator part (surprise 1). By
  consequence (b), that is cancellation and not robustness.
- The unresolved variations with factors above 10 are those where the set and the reference have equal totals
  (|Δ| ≤ 0.001). No affordable sample resolves them.
- The reference itself is no longer evaluated against itself. The old result listed it as passes, with Δ = 0 ± 0.

**Post hoc: the W_R sets against E3d on the window.** This evaluation was added on 2026-12-17, after surprise 1 was
seen, and is not part of the card's rule. G′ is rescaled by I(W_0.8)/I(window) = 0.885.
Every variation that does not pass is listed, with Δ ± σ_Δ for the deciding ones and the events factor:

| set on W_R | outcome | variations that do not pass |
|---|---|---|
| R10 / W_1.0 | fails | H0 +0.0180 ± 0.0023; not resolved P2 (×1.1), P3 (×2.6), P4 (×84), P6 (×22), P7 (×163), P8 (×3.3) |
| R12 / W_1.2 | not resolved | H0 (+0.0075 ± 0.0046, ×1.5), P3 (×1.3), P4 (×20), P6 (×6.4), P7 (×8.8), P8 (×24) |
| R15 / W_1.5 | fails | H0 +0.0419 ± 0.0047; not resolved P2 (×2 × 10⁵), P3 (×10), P4 (×127), P6 (×171), P8 (×2.0) |
| R12jn / W_1.2 | not resolved | H0 (−0.0043 ± 0.0023, ×1.1), P2 (×2.9), P3 (×8.6), P4 (×49), P6 (×3.4), ISR hi (×6.7) |
| R15jn / W_1.5 | fails | H0 +0.0110 ± 0.0040, ISR hi +0.0112 ± 0.0006, ISR lo +0.0081 ± 0.0004; not resolved P2 (×1.6), P3 (×4.0), P4 (×58), P6 (×2.1), P7 (×3.0), P8 (×13) |
| E3d + R12 + R15 / W_1.5 | not resolved | H0 (+0.0060 ± 0.0042, ×1.9), P2 (×1.5), P4 (×2.3) |
| E3d / W_1.0 | fails | H0 +0.0173 ± 0.0023; not resolved P2 (×4.2), P3 (×3.8), P4 (×5.2), P7 (×3.8), P8 (×1.1) |
| E3d / W_1.2 | not resolved | P2 (×2.8), P3 (×1.0), P4 (−0.0011 ± 0.0010, ×3.2); H0 passes (−0.0094 ± 0.0026) |
| E3d / W_1.5 | not resolved | H0 (+0.0073 ± 0.0042, ×1.3), P2 (×2.5), P3 (×1.1), P4 (×3.1) |

E3d and R08 on W_0.8 are in the result too. Both fail on H0 (Δ +0.0729 ± 0.0025 and +0.0913 ± 0.0025), and E3d
also fails on FSR lo (+0.0017 ± 0.0008).

**Relaxed selections** (reference E3d on the window, written before the run, §3):

| selection | outcome | variations that do not pass |
|---|---|---|
| `no window` (G″ 4.57) | fails | H0 +0.0135 ± 0.0037 |
| `sd>20` (G″ 1.78) | not resolved | P2 (×168), P4 (−0.0012 ± 0.0008, ×1.6), P6 (×8), P8 (−0.0028 ± 0.0017, ×1.4), H0 (−0.0041 ± 0.0046, ×5), ISR hi (×6) |
| `window or AK4<1.2` (G″ 2.63) | passes every variation | — (H1, reported only: e −0.035 against the window's −0.100) |

The pass of `window or AK4<1.2` is the cancellation of surprise 2, in a reference that is itself a mixture
(surprise 1). It holds for FSR over k ∈ [½, 2]. For H0 it holds at k ≤ 1, and at k = 2 it is not resolved (surprise 2).

**Against the predictions.** Wide sets, on the same rows (2.1, the table above). The FSR, CR, Herwig and jn bands are
round-4 priors and not validation evidence; the ISR and P7/P8 band has no prior:
- **FSR weights**, |e| ≤ E3d's (R12 0.95×, R15 0.7×):
  - **not met for R12**: R12 − E3d is −0.0131 ± 0.0008 (FSR hi) and +0.0092 ± 0.0004 (FSR lo), while E3d's own part
    is 0.000. R12 is the more FSR-sensitive set by 16σ.
  - **Met for R15**: −0.0013 against +0.0073 (0.18×).
  - R10, with no prediction, is 1.9× E3d's.
- **ISR weights and P7/P8**, |e| growing with R, × 2–4 E3d's:
  - ISR hi: R10 3.6×, R12 5.3×, R15 1.7×. The same-row differences are −0.0037, −0.0047 and −0.0017 ± 0.0002, so
    the wide sets are more ISR-sensitive, but not increasingly so with R.
  - P7: 1.3×, 1.7×, 1.3× (R15 − E3d −0.0005 ± 0.0018).
  - P8: 1.3×, 1.9×, 1.9×.
  - Partly met: the direction holds everywhere; the band holds only for ISR R10, R12 exceeds it, and P7/P8 fall below
    it.
- **P4/P5**, within ± 0.01 of E3d's: **met** (P4 −0.003 to −0.004, P5 +0.002 to +0.007).
- **H0, R12 and R15**, × 1.5–3 E3d's:
  - R15 is 2.7× (+0.056 against +0.021; difference +0.0349 ± 0.0020), so **met**.
  - R12 is +0.021 against +0.000 (difference +0.0211 ± 0.0015). That is met in direction; the ratio is undefined.
- **jn sets larger than the region-normalised ones**:
  - not met for Herwig: R12jn H0 −0.009 against R12's +0.021; R15jn −0.025 against +0.056; H1 −0.030 against
    −0.077 and +0.032 against −0.041;
  - met for ISR, FSR and P7 at R15 (R15jn ISR hi +0.019 against −0.004, FSR hi +0.027 against −0.001).
- **"Every wide set fails criterion 2"**: not met. Under the card's rule R08 and R15jn fail, and the rest are not
  resolved, by the cancellation of surprise 1 (b).

Relaxed selections (§3; against the window):
- **Estimator part, `no window`**, 2–4 × the window's for H0, H1 and FSR:
  - H0 is 2.1× (met);
  - H1 0.13× and FSR hi 0.28× are not met, as the round-4 prior found after the predictions had suggested.
- **`sd>20` and `window or AK4<1.2`**, 1.3–2×: **not met**, smaller.
  - `sd>20`: H0 0.7× with the opposite sign, H1 0.85×, FSR hi 0.8×.
  - `window or AK4<1.2`: 0.15×, 0.35×, 0.1×.
- **Pythia CR and tune (P4, P5, P7, P8)**, 1–2×: **not met**. Every relaxed selection is below 1× (P5: `no window`
  0.16×, `sd>20` 0.58×, `window or AK4<1.2` 0.36×).
- **P2 and P6**, within ± 0.01 of the window's: met.
- **Selection part**: met for `no window`; not met for `sd>20` (above).
- **Criterion 2, "all three fail"**: not met. `no window` fails (H0), `sd>20` is not resolved, and `window or
  AK4<1.2` passes.

**Verdict.**
- **Information.** The wide regions add at most 2.5% on the same rows. I(E3d + R12 + R15)/I(E3d) is:
  - 1.0044 ± 0.0002 on W_1.0;
  - 1.0140 ± 0.0002 on W_1.2;
  - 1.0245 ± 0.0006 on W_1.5 (`sameRows` in the result).

  Each wide set alone carries less than E3d: R10 0.966, R12 0.931 and R15 0.854 on their W_R, and R12 0.61–0.89 of
  E3d on the relaxed selections. The G′ gains (1.44–1.78, each at least 19σ above 1.3) and the G″ gains (1.78, 2.63,
  4.57) come from accepting partly contained W.
- **Shower.**
  - On the same rows, the wide sets are more FSR-, ISR- and Herwig-sensitive than E3d. For R12 − E3d: FSR hi
    −0.0131 ± 0.0008, ISR hi −0.0047 ± 0.0002, H0 +0.0211 ± 0.0015.
  - Partly contained W have estimator parts of the opposite sign to contained W, and the total moves with their
    share (surprise 2, measured).
  - So the measured passes of the wide and relaxed selections are cancellations, not robustness.
- **For the nominal measurement** (outside this study's scope; for step 1's shower budget and WP4):
  - The window's (and B₀'s) small Herwig estimator part of E3d, −0.013 ± 0.003 (H1 −0.100), is a cancellation. 92%
    contained W have e ≈ −0.075 ± 0.012, and the 8% LHE-uncontained rows have +0.264 ± 0.032.
  - E3d on contained W alone (W_0.8) has −0.087 ± 0.003 (H1 −0.180).
  - A detector-level selection with another uncontained share would not inherit the window's small Herwig shift [I].
    The test is the window's estimator part with the uncontained rows reweighted, as in the mixing test.
  - Separately, 1% of truth-unmatched rows move the Herwig shift by 0.01–0.02 between B₀ and the window
    (surprise 3).
- **Scope.** These are signal-only, generator-level numbers. Whether any gain survives backgrounds (W+jets, QCD)
  and detector effects is a question for WP4 (§3). A detector-level partly-contained selection (step 3) is the user's
  decision.

**Cost used**: 18.3 core-h of the 20:
- pilots 1.6;
- `info` 4.7;
- `shifts` 10.4;
- the two cancelled `info` replica jobs about 0.2;
- the review jobs 1.4 (`p0plant` 0.86, `mixing_full` 0.53).

Local runs on the login node took 1–66 min each, all at ≤ 3.5 GB.
