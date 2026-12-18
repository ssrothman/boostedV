# Step 1 of the shower production: the read of the boosted tier 1

Sub-agent step1-read, 2026-12-15. Plan: `planning/Vpol_shower_production_plan.md` §3.1, §4.4, §4.5 (Null), §4.7, §8.
Inputs: the merged boosted records in `vpolrecords` (t1P0–t1P8, t1H0, t1H1, t1H0r, qqSO_P0, qqSS_P0; σ 11.860 pb,
3 998 419 LHE events) and the shower files in `20261212_vpolshower/<sample>/`. Not used: the resolved samples (t1r*),
E1, E3. Tools and outputs: `S = /uscms_data/d3/srothman/vpolgen/scratch_claude/step1_read/`.
Design check: `reviews/20261215-step1-read-design.md` (round 1: 2 major, 6 minor; all closed in round 2).
The card (section 1) is as reviewed; results and conclusions are in sections 2 and 3.

## Verdict
Results 2026-12-16, revised after the substance review `reviews/20261216-step1-read-results.md`; D2 added 2026-12-17.
- **Predictions met: every named prediction but one.**
  - P2 − P0 (recoil to b), nominal set: +0.0113 ± 0.0037 against +0.016 ± 0.004 (−0.9σ); every set agrees with its
    WP3a value (largest |pull| 1.5).
  - P5 − P0 (CR2): −0.0286 ± 0.0039 against −0.031 ± 0.012 (+0.2σ); every set within 1.1σ.
  - FSR weights in nch: +0.74 and −0.43, against +0.80 and −0.45 (−1.2σ and +1.0σ).
  - σ(ρ₀₀) of the nominal set at 4M: 0.0038, against 0.0035.
  - The injected ρ₀₀, Re ρ₊₋ and Re D are recovered at 4M by every set.
  - The all-event truth of P0 and H0 agrees with its predictions within 1.4σ.
- **Prediction failed.** H1, leptonic W, top frame, all events: −0.0087 ± 0.0002 predicted, −0.00937 ± 0.00016
  measured (unweighted, the pilot's convention; −2.6σ; −3.3σ weighted). The template records rerun with the same
  code give −0.00871, so the sample differs, not the code. [I] Candidate: the b mass (4.18 against 4.7 GeV),
  untested.
- **Measured without a prediction.** Nominal set ρ₀₀, ± 0.004: P3 −0.004, P4 +0.005, P6 +0.013, P7 −0.008,
  P8 +0.018, H0 +0.034, H1 −0.058. All-event truth after the shower, hadronic W, lab: every Pythia variation is
  within 5 × 10⁻⁴ of P0 (|shift| + 2σ). One element is a 2.96σ surprise (P2, all events, +0.00029 ± 0.00010).
- **Settled.**
  - The H0 soft-side rate: 1.07% ± 0.01%, homogeneous over 995 chunks.
  - The pilot's H0r Re D reseed shift is not reproduced (−0.005 ± 0.011).
  - The P6 nch prediction (−0.6) is replaced by +0.02 ± 0.02.
- **Recoil maps.** Each Herwig shower keeps the W decay angles exactly in one frame: H0 in the top frame, H1 in
  the lab helicity frame (the leptonic W in every event, to 10⁻⁷). Level (ii) − (i) therefore contains the
  generator's recoil map in the other frame:
  - H1, top frame: the −0.009 "reshuffle";
  - H0, lab: about −0.005 for the hadronic W in the window.

  A level-(ii) truth is not a generator-independent reference, and H1 − H0 ≈ 0 in the lab is a cancellation.
  Herwig enters a systematic only through the estimator shifts against the hard-process ρ, which bundle shower,
  hadronisation and recoil map (2.5).
- **Surprises, open.**
  - P1 − P0, Re D, nominal set: −0.0103 ± 0.0033 (−3.1σ; −2.2 to −3.2σ in every Re D set). P0 alone runs the
    weight block (with ×10 oversampling), P1–P8 do not; step 1 alone does not say which sample is off (D2, below:
    neither alone).
  - P1 − P0, E2C n = 2 charged ρ₀₀: +3.2σ (n = 2 all +2.8σ); not candidates.
  - The null passes its rule (`pullControl` largest pull p 0.04). Its rms of 1.37 is driven by the Re D cluster
    (1.10 without it).
- **D1, the mechanism check of the weight block (run, §3).** It used the same 80 604 events, regenerated identically.
  - No FSR cap is reported in either card.
  - The ISR cap rate differs: 345 against 386 per 1000 events, 13σ.
  - No paired emission observable of the W or b shower moves beyond 3σ. The bound is 0.13–0.18 of an FSR μ_R × ½
    shift, [I] about 0.003–0.004 in Re D with t1P0's FSR response measured on the nominal set, −0.0219 ± 0.0020 (§3,
    D1 result; edited 2026-12-17 under the round-5-MC rule, replacing a conversion with the frozen Vpol study's
    response).
  - W_n +2.1σ and b_n −1.9σ are 2σ surprises, in opposite directions.

  A is not excluded.
- **D2, the replication at half size (run, §4; review `reviews/20261217-d2-half-results.md`, closed).** P0′ and P1′
  were reshowered with new seeds on chunks 500–994 (1 989 463 events each). On that half, d_h = P1 − P0 =
  −0.0145 ± 0.0044, and:
  - x1 = P1′ − P0′ = −0.0036 ± 0.0047;
  - x2 = P1′ − P1 = +0.0056 ± 0.0046;
  - x3 = P0′ − P0 = −0.0053 ± 0.0044.

  Outcome:
  - **A against Δ = 0 is open:** Δχ² −1.4, |Δ| ≲ 0.013 at 2σ.
  - **Given Δ = 0, the old samples' deviation is split:** the split is favoured over P1 alone (B) by 73 and over P0
    alone (C) by 105. So the −3.1σ is not one sample's fluctuation.
  - This holds for σ scales up to 1.4; the nominal Re D σ is calibrated to ≲ 1.3.
  - **Open surprise:** the nulls of the new samples fail (rms 1.5–1.7, largest pulls 3.65σ and 4.1σ) while the
    nominal set's per-chunk calibration passes.
  - Three candidate tests wait for the user's decision: chance, σ in the non-nominal sets, and node dependence.
  - Cost: about 111 h of batch, about 10% over the approved 100 CPU-h; 29.1 GB on EOS.
- **Step 2.** 12M per sample gives σ(ρ₀₀) 0.0021–0.0022 for the candidate sets if the quoted σ is right, 0.0024 if
  it is 10% low. The nominal and its variations should be in one configuration.

## Contents
1. Method card (written before any condor job)
2. Results: 2.1 estimator shifts; 2.2 all-event truth; 2.3 nch; 2.4 H0 soft tail; 2.5 H1 reshuffle and recoil maps; 2.6 nulls;
   2.7 injected truth at 4M
3. What step 2 needs

## 1. Method card

### 1.1 Definitions

**Sample pairs.** Every variation v ∈ {P1 … P8, H0, H1} against P0; H0r against H0 (H0 the nominal of that run:
its response, its rows). Optional, cheap: qqSS_P0 against qqSO_P0 (the colour-singlet pair; §4.4 and
`pilot_shower.md` ask for nothing at shower level, so only reported if it costs nothing extra).

**Common events (plan 4.5, lost events).** For each pair, the LHE ids of the l+jets events (tt rows, all events,
before any selection) of both samples are intersected; rows of events present in one sample only are dropped from
both and counted (`pairBenchmark.commonEvents`, output `_events`; the same in `showerRead.py truth` and, as a
refusal rule, for nch). For H0r this restricts H0 to H0r's events (chunks 0–99).

**Selection** (as the corrected benchmark, journal WP3a, `pairBenchmark.baseSelection`): the candidate jet of
`records.genSelection` (leading AK8 jet, pT > 200 GeV, lepton, b outside, soft-drop mass in 65–105 GeV),
matched to the hadronic W, ΔR(jet, b) > 0.8, the hard-process W with 200 ≤ pT < 450 GeV and |η| < 2.4
(`withVariantsOne(hp=True)` puts the LHE W kinematics in `V_pt`, `V_eta`), each set's estimators finite. Each
sample is selected on its own showered event. Rows carry the event weight σ L w_LHE / Σ w_LHE (`records.weights`).

**Frame.** Hadronic W: the lab helicity frame of the W (`spin.helicityAnglesP4(W, f)`), the frame of the benchmark
and of `loadHP`; even parameters only (ρ₀₀, Re ρ₊₋, Im ρ₊₋, Re D, Im D; `polar.EVEN`), which do not depend on which
quark is called the fermion. Leptonic W (item 4 only): the top rest frame, as `showerHelicity.py` and the pilot's
−0.0087.

**Quantities, per pair (v − nominal), all paired by LHE event:**
- **E (estimators):** for each estimator set of `pairBenchmark.sets` (22 sets: one-point jet axis, finite-boost
  form, charged only, two subjets, declustering pair frame and soft drop, pair moments all and charged, E2C n = 1,
  0.5, 2, all and charged, spectrum and spectrum + alignment, the two combined sets): the parameters fitted to v's
  estimator means with the nominal's response (hard-process angles, rGen = the production ρ of the nominal's LHE in
  the pT range, `records.halves`), minus the same fit of the nominal (`records.shiftWithError`). Free parameters
  as in the benchmark (5 even; 3 for the alignment sets; ρ₀₀ alone for the spectrum-only sets). This is the bias of
  the analysis when the templates are the nominal and the data follow v.
- **Truth sets (in E's units):** two more "sets" fitted like the estimators (`pairBenchmark.truthSets`): the five
  even l = 2 harmonics of the hard-process angles (its shift is the selection effect, acceptance-corrected like E)
  and of the level-(ii) angles (the truth after the shower, in E's units). Left out of the stability summary.
- **E − truth set (hard process):** per set, from the replica differences: the part of the estimator shift that is
  not a change of the selected sample's production ρ.
- **T_hp, T_sh (raw diagnostics):** `spin.extract` of the hard-process and of the level-(ii) angles of the selected
  rows (`records.truthEven`): the apparent ρ of the selected sample. A change δ of the production ρ moves T_hp by
  (∂ρ_app/∂ρ_prod) δ, not δ. For Herwig the level (ii) holds the hard-MEC emission of W → qq̄ and for H1 the dipole
  reshuffle: reported, not the reference for E.
- **A (all events, no selection):** from the tt and LHE records of each sample joined by id (`lheTruth.join`;
  `showerRead.py truth`): the even parameters of the hadronic W at level (ii) minus level (i), lab frame and top
  frame, (a) all events, (b) LHE pT(W_had) in 200–450 GeV, |η| < 2.4; v minus nominal of level (ii); the leptonic
  W, top frame, all events and LHE pT(W_lep) > 180 GeV (item 4). Cross-check for P0 and H1 with
  `showerHelicity.py events/report` (the tool of the pilot's −0.0087; unweighted).
- **nch (item 3):** charged final-state particles within ΔR 0.8 of the hadronic W's last copy
  (`showerval.wConeCharged`), all events, from the shower files of LHE chunks 0–49 (about 200k events per sample):
  paired weighted mean difference v − P0 (`records.pairedPull`); in P0 the FSR μ_R weights `fsrdefhi` (×½) and
  `fsrdeflo` (×2), weighted minus nominal mean on the same events (as `showerWeightsPilot.py cone`).
- **Soft tail of H0 (item 5):** `showerval.softEvents` (the pilot's function: sides with m_bX² − m_b(i)² < 8.2
  GeV², |Δcos θ*| between levels (i) and (ii), top frame) on all 995 H0 files and the 100 H0r files: the fraction of
  hadronic and leptonic soft sides above 10⁻⁴, in total and the χ² of its homogeneity over chunks.

**Paired error.** `records.shiftWithError`: Poisson bootstrap over LHE events, 200 replicas, an event has the same
count in both samples (ids = the row of the nominal's LHE record; `nIds` = 3 998 419 and seed 23 for every call:
every set, truth set, truth row and variation shares the counts, so any two can be subtracted). New: the replicas
also rebuild the nominal's response with their counts (`resampleResponse=True`; the response noise enters a shift
that is not small at first order). T_hp and T_sh use the same function with `fit=records.truthEven`; A with
`fit=records.truthEvenOfMoments` on the test functions of the angles (the same numbers, tested to 10⁻¹²; the first
4M truth job with `truthEven` ran over an hour and was removed). nch:
weighted paired per-event mean difference (`records.pairedPull`, moved there from `nullByChunk.py`).

### 1.2 Predictions (written before the runs) and decision rules
| Quantity | Prediction | σ of the comparison | Source |
|---|---|---|---|
| P1 − P0, every set, parameter, truth row | 0 | measured σ | plan 4.5 Null |
| H0r − H0 (H0r's events) | 0; Re D of the nominal set σ ≈ 0.010 | measured σ | plan 4.5 |
| σ of a ρ₀₀ shift, one-point jet axis, 4M | 0.0035 (plan 0.004); other sets 0.0034–0.0093 | σ known to 5% (200 replicas) | pilot 5.6 |
| P2 − P0, ρ₀₀, one-point jet axis | +0.016 ± 0.004 | √(σ² + 0.004²) ≈ 0.0053 | plan §2, §4.4 |
| P2 − P0, other sets, ρ₀₀ | the WP3a recoilRF1 column (e.g. E2C n = 1 −0.017, declustering −0.008, two subjets +0.008; each ± 0.012 at 400k) | √(σ² + 0.012²) | journal WP3a |
| P5 − P0, ρ₀₀ | one-point −0.031 ± 0.012 (plan "about −0.03"); other sets the WP3a CP5CR2 column | √(σ² + 0.012²) | plan §4.4, WP3a |
| P3, P6, P7, P8 − P0; P4 − P0 | unknown, measured | — | plan §4.4 |
| H0 − P0, H1 − P0 | unknown (the WP3a Herwig column is not a prediction: faulty truth and selection); H1 carries the dipole reshuffle and enters no total before it is understood | — | plan §4.4 |
| A, hadronic, lab frame, level (ii) − (i), Pythia | all hadronic W −0.0008 ± 0.0002; the selected W jets in the window +0.0014; A (b) between them, sign not predicted | √(σ² + 0.0002²) for (a) | AN `\tdShiftChain`, `\rcDRhoZeroNominal` (template LHE) |
| A, hadronic, H0 | −0.0054 ± 0.0020 [I: top frame, the frame of the soft-event section where it was measured; all hadronic sides]; lab frame not predicted | √(σ² + 0.0020²) | `pilot_shower.md` |
| A, leptonic, top frame, level (ii) − (i) | P0 −0.0007 to −0.0010; H0 −0.00032 ± 0.00015; H1 −0.0087 ± 0.0002 (all), about −0.0015 for pT(W_lep) > 180 GeV | √(σ² + pilot σ²) | plan §2, §4.4 (template LHE, b at 4.7 GeV; the production's 4.18-GeV b could move them [I]) |
| nch, P0 weight `fsrdefhi` (μ_R × ½) − nominal | +0.80 ± 0.05 | √(σ² + 0.05²) | `answers_pythia.md` (template LHE) |
| nch, P0 weight `fsrdeflo` (× 2) | −0.45 ± 0.02 | √(σ² + 0.02²) | `answers_pythia.md` |
| nch, P6 − P0 | −0.6 ± 0.3 | √(σ² + 0.3²) | `answers_pythia.md` §11 |
| nch, P0 nominal | about 22.5 (template events; reported, not compared) | — | `answers_pythia.md` |
| H0 hadronic soft sides above 10⁻⁴ | between 0.89% (prodH0 + mec2H0, 26/2937, other LHE chunks) and 1.57% (t1H0 + t1H0r chunk 0, 42/2681); criterion ≤ 2%; leptonic 0 | binomial | `pilot_shower.md` |

Decision rules:
- **Nulls** (P1 − P0, H0r − H0) are decided by `pairBenchmark.pullControl` over all sets, truth sets and free
  parameters (rms of the pulls within the 95% band of its simulation under the replica correlation; largest |pull|
  with null probability above 0.01) and by the per-group pulls of `nullByChunk.py` (P1: 100 groups of 10 chunks,
  rms within 1 ± 0.07 at 1σ, a failure beyond 3σ, i.e. outside 0.79–1.21; H0r: 10 groups of 10 chunks, 1 ± 0.22),
  not element-wise. The thresholds of plan 4.5 for H0r (Re D: a pull beyond 2σ alone, or beyond 3σ combined with the
  pilot's −0.049 ± 0.016; every other parameter 3σ) apply to the nominal one-point set only.
- **Named predictions** (the rows above other than the nulls, about 20 numbers; about one 2σ excursion is expected
  by chance): a deviation of 2–3σ with the comparison σ of the table is a surprise and is investigated before
  anything is built on it; where the prediction comes from the template LHE, the change of LHE (b mass, PDF,
  generator) is the first explanation tested, not assumed.
- **Measured rows without a prediction**: quoted as shift ± σ and as the bound |shift| + 2σ (plan §1).

### 1.3 Validation (expected values and pass criteria fixed before any run)
1. **Injected truth, recovered by every set** (`pairBenchmark.py --plant 0.02 --plant-params rho_00 Re_rho_pm Re_D
   --plant-modes hp permuted phi90`, on P1 against P0; quick mode locally first, then at 4M). The variation P1
   reweighted per row by W_{r'}/W_r of its hard-process angles (`plantWeights`; r = rGen, r' = r + 0.020 on one
   THETA parameter). Quantity: Δ = shift(P1 planted) − shift(P1), σ from the replica differences (same counts,
   response resampled).
   - Expected, `hp`: the planted parameter +0.020, every other fitted parameter 0, in every set that fits it
     (the response reweights by the same density ratio, so recovery is exact in expectation whatever r is).
     Criterion (`pairBenchmark.plantControl`, per plant, over the sets that fit the planted parameter, truth rows
     excluded): the pulls (Δ − expected)/σ have an rms within the 95% band of their null simulation (Gaussian pulls
     with the replicas' correlation, as `pullControl`) and a largest |pull| with null probability above 0.01.
   - Planted defects, each must fail the criterion and its expected value must lie more than 3σ from the correct
     one (checked with the measured σ): `permuted` (angles of other rows; expected 0 for every parameter, 0.020 from
     the correct value); `phi90` on Re ρ₊₋ (expected −0.020, 0.040 away); `phi90` on Re D (expected Re D 0 and
     |Im D| 0.020). `phi90` on ρ₀₀ changes the plant only at second order: run as a control, not a defect.
   - The truth set "hard-process harmonics" recovers the plant like any set (it is a set); T_hp moves by
     (∂ρ_app/∂ρ_prod) δ and is not checked against δ.
   - **Quick-mode run (1/10 of the events, 50 replicas, `S/quick/q_P0_P1plant.json`, scored by
     `S/tools/plantread.py`):** σ of (planted − unplanted) is 1–4 × 10⁻⁴ per set, so every defect lies more than
     50σ from the correct value. `hp`: ρ₀₀ +0.0200 ± 0.0001 on the nominal set (sets 0.0196–0.0203; 80 pulls, rms
     0.72, band 0.60–1.50, largest 1.5); Re ρ₊₋ +0.0199 (0.0196–0.0201; rms 1.05, largest 2.1); Re D +0.0199
     (0.0198–0.0200, Im D 0.0000; rms 0.85, largest 1.3): pass. Defects, all failing: `permuted` returns 0.0000
     ± 0.0001 for each planted parameter (rms of the pulls 103–125); `phi90` on Re ρ₊₋ −0.0199 (rms 174); `phi90` on
     Re D moves it to Im D +0.0205, Re D +0.0001 (rms 140). The control `phi90` on ρ₀₀ returns +0.0204 (sets
     0.0200–0.0206) and fails the criterion (rms 1.68, largest 4.5): the second-order term (of order 10⁻³ in the design check's
     estimate, 4 × 10⁻⁴ seen) is resolved at this σ. The same run's null P1 − P0: 90 pulls, rms 1.11 (band
     0.57–1.50), largest 2.82 (null p 0.13): pass.
2. **Wiring check (not a validation):** P0 against P0: every shift 0 and σ 0.
3. **Pairing.** `checkPairing` inside `shiftWithError` raises on ids that do not name the same LHE events (tested in
   `tests/test_shiftError.py`, `test_refuses_ids_of_other_events`). The null's discrimination: `nullByChunk.py
   --plant-unpaired` on P1 must give per-group pulls below the null band (pilot 5.6: rms 0.67–0.79 against a band
   of 0.88–1.10).
4. **Library functions** (`tests/test_shiftError.py`, `TruthShift`; passing): the truth fit gives 0 with σ 0 on the
   same angles; an injected ρ₀₀ + 0.05 by reweighting is recovered with σ equal to the spread of 100
   pseudo-experiments (rtol 0.21); an injected +0.3 in the estimator fit with `resampleResponse` has σ of (planted −
   unplanted) equal to the spread of 120 pseudo-experiments (rtol 0.20); the even parameters do not depend on
   pMinus. Planted defects, each seen to fail a test (`S/tools/mutate_truthshift.py`): response not resampled;
   truth sign swapped; unpaired ids; a truth function that drops parameters.
5. **Shower pass.** Pairing: `report-files` refuses a sample with more than 0.2% of its ids missing in the nominal
   or the reverse (`MAX_UNPAIRED`); seen to fail on a t1P1 file of chunk 1 against t1P0 chunk 0 (1.0000 unpaired),
   passing on t1P1 and t1H0 chunk 0. Regression checks of the wiring (the pilot's own functions on the pilot's
   files, not independent validations): t1H0 chunk 0 gives 21 of 1346 hadronic and 0 of 1304 leptonic soft sides
   above 10⁻⁴ (pilot: the same); t1P0 chunk 0 4 of 1855 (pilot 4/1855); `fsrdefhi` +0.795 ± 0.095 (prediction
   +0.80 ± 0.05), `fsrdeflo` −0.456 ± 0.043 (−0.45 ± 0.02).
6. **All-event truth A.** P0 against P0 gives 0 (wiring); for every sample the row "i: sample − nominal" (the LHE
   angles of the common events of two samples of the same LHE) is 0 with σ 0 (wiring of the intersection and of
   `lheMap`). Level (ii) − (i) of P0 and H1, leptonic, top frame,
   unweighted (`--unweighted`), must equal `showerHelicity.py report` on the same records within 10⁻⁵ (two
   implementations: `spin.extract` against 2 − 5⟨c²⟩; ρ₀₀ = 2 − 5⟨c²⟩ for every pMinus); planted defect: the
   showerHelicity planted defect (first W copy) moves it (as in `helicity_after_shower.md`).

### 1.4 Reuse and new code
Reused: `pairBenchmark.py` (sets, loadSet, baseSelection, worstShifts, pullControl, --combine), `nullByChunk.py`,
`records.py` (withVariantsOne, loadHP, lheMap, shiftWithError, checkPairing, halves), `lheTruth.join`,
`spin.extract`, `spin.helicityAnglesP4`, `polar.decayDensity`, `showerval.softEvents`, `showerval.wConeCharged`,
`showerio` (`commonEvents`, the lost-events rule, which refuses repeated ids; used by `pairBenchmark.commonEvents` and
`showerRead.py truth` since the results review), `showerHelicity.py`.
Changes (minimal diffs, done):
- `records.loadLHE`: does not read the per-event reweighting columns `rw_*` (297 in the production; 6 GB with them,
  1 GB without at 4M) unless `reweighting=True`; no caller of `loadLHE` uses them. `readNpz(..., skip=)`,
  `npzColumns`.
- `records.shiftWithError`: `fit=callable(x, w)` in place of the response fit (truth rows with the same counts);
  `resampleResponse`. `records.truthEven`; `records.pairedPull` (moved from `nullByChunk.py`; known-answer tests
  `tests/test_shiftError.py`, `PairedPull`, five planted defects caught by `S/tools/mutate_pairedpull.py`).
- `showerval.softEvents`: also returns the indices of the soft events (`index<side>`).
- `pairBenchmark.py`: reads only the columns its sets use (`records.setColumns`; the pair records one column at a
  time, kept for the selected rows only), the truth sets and truth rows, the common-event intersection, the
  resampled response, `--lhe-chunks`, `--plant` with `--plant-params` and `--plant-modes`.
- `nullByChunk.py`: `--group N` (pulls per group of N chunks, so that a group holds about 8k W jets as in pilot
  5.6), `--lhe-chunks`.
- New `analysis/studies/vpol/showerRead.py`: `files` (shower-file pass), `truth` (A), `report-files`. Added after the
  runs (2.5): the row `lep_lab` (the leptonic W in the lab helicity frame); the condor outputs predate it.
- New `analysis/studies/vpol/submit_study.py`: one condor job per line of a jobs file, a vpol study script in the
  coffea container (code snapshot of `analysis/bvana` and `analysis/studies/vpol/*.py`, records read from EOS,
  outputs back to NFS); nodes cmswn2269, 2245, 2254, 2235, 2187, 2170, 2167 excluded.

### 1.5 Cost
Measured locally: `pairBenchmark.loadSet` on t1H0r (400k, old reader with all columns) 14 s and 1.7 GB peak (77 955
selected rows); `showerRead.py files` 1.4–1.8 s per shower file of 4k events, 0.4–0.5 GB; `showerRead.py truth` in
quick mode (a tenth of the events, 20 replicas) 184 s, 2.7 GB.
| Item | Jobs | CPU-h [E] | Memory request |
|---|---|---|---|
| E and truth rows: P1 … P8, H0, H1 against P0 (200 replicas, response resampled) | 10 | 10 × 0.7–1.5 | 8 GB |
| H0r against H0 | 1 | 0.5 | 6 GB |
| plants on P1 (3 parameters × 3 modes, 100 replicas) | 1 | 3–5 | 8 GB |
| nullByChunk P0/P1 (100 groups) and H0/H0r (10 groups), and the unpaired defect | 3 | 2 | 8 GB |
| A (all-event truth), 11 samples, 200 replicas | 11 | 11 × 0.5 | 6 GB |
| shower pass: H0 995 + H0r 100 files, P0–P8, H1 50 files each | 12 | 1.5 | 2 GB |
| `showerHelicity.py` cross-check, P0 and H1 | 2 | 0.5 | 6 GB |
| qqSS against qqSO (optional) | 1 | 0.2 | 3 GB |
| **total** | | **about 25–35** | |
Below the 50 core-hours for which the lead is asked. Outputs on NFS under `S`, [E] under 0.5 GB; nothing on EOS.

**Used** (condor logs, wall time of the last start of each job; `jobstat.py`): shower pass 1.2 core-h (23 jobs,
2 failed on the two undecayed hadrons and rerun), pilot `pb_t1P2` 1.1, restA 12.7 (16 jobs, 63 min median, 6.9 GB
peak), truth 4.6 (14 jobs, 22 min median, 6.2 GB peak). Lost: the first truth pilot (removed after about 1.2 h, the
slow fit) and the starts held at 6 GB, about 1 core-h together. **Total about 21 core-hours.** Local: quick runs of
a few minutes each. Disk: 0.92 GB under `S`.

## 2. Results

### 2.1 Estimator shifts at 4M (item 1)
`pairBenchmark.py t1P0 --variations <v> --nboot 200` per variation on condor (`S/condor/pilot`, `S/condor/restA`),
tables by `S/tools/collect_pb.py` → `S/results/pb/`. All 3 998 419 LHE events are common to P0 and every Pythia
variation (no event dropped).

**P2 − P0 (recoil to b, the CMS default), ρ₀₀, against the predictions** (comparison σ: ours and the prediction's
in quadrature; WP3a recoilRF1 at 400k on the template LHE):
| Estimator set | P2 − P0 (4M) | Prediction | Pull |
|---|---|---|---|
| one-point, jet axis (nominal) | +0.0113 ± 0.0037 | +0.016 ± 0.004 (AN, 4M template) | −0.9 |
| one-point, finite-boost form | +0.0246 ± 0.0040 | +0.036 ± 0.013 | −0.8 |
| one-point, charged only | +0.0128 ± 0.0041 | +0.024 ± 0.014 | −0.8 |
| two subjets as axes | +0.0007 ± 0.0039 | +0.008 ± 0.012 | −0.6 |
| declustering, pair frame | −0.0090 ± 0.0036 | −0.008 ± 0.012 | −0.1 |
| declustering, soft-drop constituents | −0.0077 ± 0.0035 | −0.009 ± 0.012 | +0.1 |
| pair moments n = 1 | −0.0405 ± 0.0043 | −0.062 ± 0.014 | +1.5 |
| E2C n = 1 spectrum | −0.0158 ± 0.0036 | −0.017 ± 0.012 | +0.1 |
| E2C n = 1 spectrum + alignment | −0.0157 ± 0.0036 | −0.018 ± 0.012 | +0.2 |
| E2C n = 1 charged, spectrum + alignment | +0.0268 ± 0.0054 | +0.025 ± 0.017 | +0.1 |
| E2C n = 0.5 spectrum + alignment | +0.0036 ± 0.0050 | +0.024 ± 0.017 | −1.2 |
| E2C n = 2 spectrum + alignment | +0.0370 ± 0.0066 | +0.016 ± 0.022 | +0.9 |
| one-point nominal + E2C n = 1 spectrum | −0.0024 ± 0.0035 | +0.004 ± 0.012 | −0.5 |
| one-point nominal + declustering | +0.0022 ± 0.0036 | +0.007 ± 0.012 | −0.4 |
| truth set: hard-process harmonics | +0.0038 ± 0.0030 | — | |
| truth set: shower harmonics | +0.0038 ± 0.0030 | — | |
| T_hp (selected rows, raw) | +0.0018 ± 0.0011 | — | |

- Every set agrees with its prediction (largest |pull| 1.5). σ(ρ₀₀) of the nominal set is 0.0037 (predicted
  0.0035).
- E − (truth set) for the nominal set is +0.0075 ± 0.0027: most of the shift is in the estimators, not in which
  events are selected; for the declustering set it is −0.0129 ± 0.0027.
- The other parameters: Re ρ₊₋ +0.002 to +0.003 in every set (±0.0014), Re D −0.002 to −0.011, Im D +0.004 to +0.007
  (±0.003); the truth sets move the same way (Re D −0.0036, Im D +0.0030), so part of these is the selection.

**P5 − P0 (CP5-CR2) against the WP3a CP5CR2 column** (400k, template LHE; `S/tools/evenTable.py`):
| Estimator set | P5 − P0 (4M) | Prediction | Pull |
|---|---|---|---|
| one-point, jet axis (nominal) | −0.0286 ± 0.0039 | −0.031 ± 0.012 (plan "about −0.03") | +0.2 |
| one-point, finite-boost form | −0.1104 ± 0.0040 | −0.111 ± 0.012 | +0.0 |
| one-point, charged only | −0.0319 ± 0.0041 | −0.030 ± 0.013 | −0.1 |
| two subjets as axes | −0.0055 ± 0.0041 | −0.006 ± 0.012 | +0.0 |
| declustering, pair frame | −0.0004 ± 0.0040 | +0.004 ± 0.012 | −0.3 |
| declustering, soft-drop constituents | −0.0016 ± 0.0039 | −0.001 ± 0.011 | −0.0 |
| pair moments n = 1 | +0.0035 ± 0.0047 | +0.020 ± 0.015 | −1.1 |
| E2C n = 1 spectrum | −0.0005 ± 0.0039 | +0.008 ± 0.011 | −0.7 |
| E2C n = 1 spectrum + alignment | −0.0002 ± 0.0039 | +0.009 ± 0.011 | −0.8 |
| E2C n = 1 charged, spectrum + alignment | −0.0037 ± 0.0056 | +0.006 ± 0.017 | −0.5 |
| E2C n = 0.5 spectrum + alignment | +0.0089 ± 0.0054 | +0.018 ± 0.018 | −0.5 |
| E2C n = 2 spectrum + alignment | +0.0023 ± 0.0067 | +0.008 ± 0.021 | −0.3 |
| one-point nominal + E2C n = 1 spectrum | −0.0203 ± 0.0038 | −0.017 ± 0.011 | −0.3 |
| one-point nominal + declustering | −0.0148 ± 0.0038 | −0.015 ± 0.011 | +0.0 |

Every set agrees (largest |pull| 1.1). CR2 is the largest Pythia shift of the nominal set; the declustering and E2C
n = 1 sets are insensitive to it (|shift| < 0.001), as at 400k. It also moves Re ρ₊₋ by +0.0087 ± 0.0013 and Re D
by −0.0164 ± 0.0032 in the nominal set (none of it in declustering).

**All variations, ρ₀₀, every set** (v − P0, 4M, 200 replicas; `S/results/pb/rho00table.md`; P3, P4, P6, P7, P8, H0,
H1 have no prediction):
| Estimator set | P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 | H0 | H1 |
|---|---|---|---|---|---|---|---|---|---|---|
| one-point, jet axis (nominal) | +0.0010 ± 0.0035 | +0.0113 ± 0.0037 | −0.0042 ± 0.0038 | +0.0054 ± 0.0037 | −0.0286 ± 0.0039 | +0.0134 ± 0.0038 | −0.0084 ± 0.0037 | +0.0178 ± 0.0040 | +0.0339 ± 0.0039 | −0.0577 ± 0.0038 |
| one-point, finite-boost form | +0.0015 ± 0.0038 | +0.0246 ± 0.0040 | −0.0163 ± 0.0041 | +0.0096 ± 0.0040 | −0.1104 ± 0.0040 | +0.0251 ± 0.0042 | −0.0219 ± 0.0040 | +0.0339 ± 0.0043 | +0.0972 ± 0.0043 | +0.0257 ± 0.0042 |
| one-point, charged only | +0.0013 ± 0.0041 | +0.0128 ± 0.0041 | −0.0090 ± 0.0043 | +0.0001 ± 0.0041 | −0.0319 ± 0.0041 | +0.0125 ± 0.0043 | −0.0101 ± 0.0039 | +0.0180 ± 0.0046 | +0.0708 ± 0.0044 | −0.0356 ± 0.0041 |
| two subjets as axes | +0.0010 ± 0.0035 | +0.0007 ± 0.0039 | +0.0040 ± 0.0039 | +0.0027 ± 0.0038 | −0.0055 ± 0.0041 | +0.0064 ± 0.0038 | +0.0042 ± 0.0037 | +0.0037 ± 0.0041 | +0.0369 ± 0.0041 | +0.0054 ± 0.0042 |
| declustering, pair frame | +0.0010 ± 0.0034 | −0.0090 ± 0.0036 | +0.0104 ± 0.0037 | +0.0048 ± 0.0037 | −0.0004 ± 0.0040 | +0.0033 ± 0.0038 | +0.0087 ± 0.0037 | +0.0012 ± 0.0039 | +0.0397 ± 0.0042 | +0.0337 ± 0.0042 |
| declustering, soft-drop constituents | +0.0013 ± 0.0034 | −0.0077 ± 0.0035 | +0.0105 ± 0.0037 | +0.0059 ± 0.0036 | −0.0016 ± 0.0039 | +0.0053 ± 0.0037 | +0.0074 ± 0.0036 | +0.0034 ± 0.0039 | +0.0448 ± 0.0041 | +0.0312 ± 0.0040 |
| pair moments n = 1 | +0.0020 ± 0.0044 | −0.0405 ± 0.0043 | +0.0389 ± 0.0045 | +0.0382 ± 0.0047 | +0.0035 ± 0.0047 | +0.0183 ± 0.0048 | +0.0241 ± 0.0046 | −0.0079 ± 0.0047 | +0.0358 ± 0.0052 | +0.4386 ± 0.0058 |
| pair moments n = 1, charged | +0.0038 ± 0.0091 | −0.0494 ± 0.0088 | +0.0708 ± 0.0092 | +0.0593 ± 0.0096 | +0.0034 ± 0.0089 | +0.0304 ± 0.0090 | +0.0548 ± 0.0097 | −0.0065 ± 0.0099 | −0.1339 ± 0.0091 | +0.3673 ± 0.0113 |
| E2C n = 1 spectrum | +0.0029 ± 0.0036 | −0.0158 ± 0.0036 | +0.0139 ± 0.0038 | +0.0024 ± 0.0036 | −0.0005 ± 0.0039 | +0.0050 ± 0.0038 | +0.0109 ± 0.0038 | +0.0003 ± 0.0039 | +0.0000 ± 0.0039 | −0.0119 ± 0.0048 |
| E2C n = 1 spectrum + alignment | +0.0029 ± 0.0036 | −0.0157 ± 0.0036 | +0.0137 ± 0.0038 | +0.0023 ± 0.0037 | −0.0002 ± 0.0039 | +0.0048 ± 0.0039 | +0.0109 ± 0.0038 | +0.0002 ± 0.0039 | −0.0001 ± 0.0040 | −0.0130 ± 0.0044 |
| E2C n = 1 charged, spectrum + alignment | +0.0061 ± 0.0054 | +0.0268 ± 0.0054 | −0.0002 ± 0.0054 | +0.0154 ± 0.0060 | −0.0037 ± 0.0056 | −0.0270 ± 0.0051 | +0.0024 ± 0.0055 | +0.0232 ± 0.0060 | −0.1194 ± 0.0054 | −0.2049 ± 0.0064 |
| E2C n = 0.5 spectrum + alignment | −0.0030 ± 0.0054 | +0.0036 ± 0.0050 | +0.0011 ± 0.0054 | +0.0076 ± 0.0054 | +0.0089 ± 0.0054 | −0.0532 ± 0.0049 | −0.0034 ± 0.0058 | +0.0051 ± 0.0055 | −0.2501 ± 0.0069 | −0.3493 ± 0.0056 |
| E2C n = 0.5 charged, spectrum + alignment | +0.0014 ± 0.0068 | +0.0240 ± 0.0065 | −0.0044 ± 0.0065 | +0.0105 ± 0.0071 | −0.0080 ± 0.0069 | −0.0614 ± 0.0057 | −0.0136 ± 0.0066 | +0.0210 ± 0.0071 | −0.2240 ± 0.0102 | −0.3470 ± 0.0066 |
| E2C n = 2 spectrum + alignment | +0.0180 ± 0.0064 | +0.0370 ± 0.0066 | −0.0132 ± 0.0072 | −0.0011 ± 0.0064 | +0.0023 ± 0.0067 | −0.0052 ± 0.0071 | +0.0040 ± 0.0066 | +0.0332 ± 0.0065 | +0.0966 ± 0.0063 | −0.0092 ± 0.0070 |
| E2C n = 2 charged, spectrum + alignment | +0.0250 ± 0.0078 | +0.0612 ± 0.0082 | +0.0008 ± 0.0084 | +0.0135 ± 0.0088 | +0.0154 ± 0.0084 | −0.0138 ± 0.0082 | +0.0135 ± 0.0084 | +0.0464 ± 0.0089 | +0.0274 ± 0.0084 | −0.1081 ± 0.0084 |
| one-point nominal + E2C n = 1 spectrum | +0.0001 ± 0.0034 | −0.0024 ± 0.0035 | +0.0041 ± 0.0038 | +0.0043 ± 0.0036 | −0.0203 ± 0.0038 | +0.0138 ± 0.0038 | −0.0007 ± 0.0036 | +0.0094 ± 0.0039 | +0.0239 ± 0.0038 | −0.0333 ± 0.0050 |
| one-point nominal + declustering | +0.0013 ± 0.0033 | +0.0022 ± 0.0036 | +0.0024 ± 0.0036 | +0.0050 ± 0.0036 | −0.0148 ± 0.0038 | +0.0089 ± 0.0037 | −0.0007 ± 0.0036 | +0.0097 ± 0.0040 | +0.0360 ± 0.0039 | −0.0192 ± 0.0042 |
| truth set: hard-process harmonics | +0.0024 ± 0.0027 | +0.0038 ± 0.0030 | +0.0013 ± 0.0030 | +0.0060 ± 0.0029 | −0.0083 ± 0.0031 | +0.0045 ± 0.0030 | +0.0012 ± 0.0030 | +0.0040 ± 0.0030 | +0.0577 ± 0.0032 | +0.0384 ± 0.0030 |
| truth set: shower harmonics | +0.0027 ± 0.0027 | +0.0038 ± 0.0030 | +0.0016 ± 0.0031 | +0.0062 ± 0.0029 | −0.0078 ± 0.0031 | +0.0042 ± 0.0030 | +0.0020 ± 0.0030 | +0.0041 ± 0.0030 | +0.0677 ± 0.0031 | +0.0372 ± 0.0031 |
| T_hp (selected rows, raw) | +0.0012 ± 0.0010 | +0.0018 ± 0.0011 | +0.0006 ± 0.0011 | +0.0024 ± 0.0011 | −0.0027 ± 0.0011 | +0.0017 ± 0.0011 | +0.0008 ± 0.0011 | +0.0014 ± 0.0011 | +0.0202 ± 0.0012 | +0.0139 ± 0.0010 |
| T_sh (selected rows, raw) | +0.0014 ± 0.0010 | +0.0018 ± 0.0011 | +0.0008 ± 0.0011 | +0.0024 ± 0.0011 | −0.0026 ± 0.0011 | +0.0016 ± 0.0011 | +0.0010 ± 0.0011 | +0.0014 ± 0.0011 | +0.0231 ± 0.0011 | +0.0128 ± 0.0010 |

The spectrum-only twins (in the json) agree with the spectrum + alignment rows within 0.0014 for Pythia and 0.008
for Herwig. `pullControl` against 0
(a variation is not a null; the size of the departure): rms 2.7 (P2), 1.8 (P3), 1.7 (P4), 4.1 (P5), 2.7 (P6), 1.5
(P7), 1.9 (P8), 9.7 (H0), 16.5 (H1); every Pythia variation moves some set by more than 5σ.

**The other even parameters, nominal set** (the declustering, E2C n = 1 and truth-set tables are in
`S/results/pb/evenTable.md`):
| v − P0 | ρ₀₀ | Re ρ₊₋ | Im ρ₊₋ | Re D | Im D |
|---|---|---|---|---|---|
| P1 | +0.0010 ± 0.0035 | +0.0019 ± 0.0014 | −0.0002 ± 0.0014 | **−0.0103 ± 0.0033** | +0.0040 ± 0.0026 |
| P2 | +0.0113 ± 0.0037 | +0.0023 ± 0.0014 | +0.0006 ± 0.0014 | −0.0053 ± 0.0033 | +0.0054 ± 0.0027 |
| P3 | −0.0042 ± 0.0038 | +0.0029 ± 0.0015 | +0.0012 ± 0.0013 | −0.0039 ± 0.0031 | +0.0006 ± 0.0027 |
| P4 | +0.0054 ± 0.0037 | +0.0018 ± 0.0014 | −0.0003 ± 0.0014 | −0.0040 ± 0.0031 | +0.0023 ± 0.0027 |
| P5 | −0.0286 ± 0.0039 | +0.0087 ± 0.0013 | +0.0007 ± 0.0014 | −0.0164 ± 0.0032 | +0.0037 ± 0.0028 |
| P6 | +0.0134 ± 0.0038 | +0.0011 ± 0.0015 | −0.0001 ± 0.0014 | +0.0020 ± 0.0030 | +0.0007 ± 0.0029 |
| P7 | −0.0084 ± 0.0037 | +0.0023 ± 0.0014 | +0.0007 ± 0.0014 | −0.0057 ± 0.0029 | −0.0000 ± 0.0025 |
| P8 | +0.0178 ± 0.0040 | −0.0009 ± 0.0014 | −0.0003 ± 0.0014 | +0.0037 ± 0.0032 | +0.0057 ± 0.0027 |
| H0 | +0.0339 ± 0.0039 | −0.0073 ± 0.0014 | +0.0002 ± 0.0015 | +0.0052 ± 0.0033 | −0.0018 ± 0.0028 |
| H1 | −0.0577 ± 0.0038 | −0.0055 ± 0.0016 | +0.0011 ± 0.0016 | −0.0190 ± 0.0035 | +0.0053 ± 0.0028 |

Reading:
- **Pythia, nominal set:** P2 +0.011, P6 (early resonance decays) +0.013, P8 (CP5 down) +0.018, P5 (CR2) −0.029; P3,
  P4, P7 below 0.01. The hard-process truth set moves by at most 0.008 (P5 −0.0083 ± 0.0031): the Pythia shifts
  are mostly estimator shifts, not changes of which W are selected. Largest |shift| over the eight Pythia
  samples: two subjets 0.0064 (P6, ± 0.0038), declustering 0.0104–0.0105 (P3), nominal set 0.029 (P5), E2C n = 1
  0.016 (P2), pair moments 0.041 (P2).
- **Herwig:** H0 − P0 is +0.034 in the nominal set, +0.040 in declustering, 0.000 in E2C n = 1; the truth set moves
  +0.058 (Herwig selects other W jets in the mass window; [I] its W → qq̄ emissions and recoil, 2.5), so E − truth set
  is −0.024 ± 0.003 for the nominal set. H1 − P0: −0.058 (nominal), +0.034 (declustering), +0.44 (pair moments). H0
  and H1 differ in their recoil maps as well as in their showers (2.5), so neither difference is a pure shower-model
  shift; H1 enters no total (plan §4.4). The common events of H0 and H1 with P0 are 3 998 003 and
  3 997 068 (416 and 1351 P0 events dropped: Herwig's skipped events).
- **The other parameters:** Re ρ₊₋ and Re D move by up to 0.009 and 0.016 in P5 and by 0.007 and 0.019 in Herwig; the
  P1 row is the null (2.6).

### 2.2 The truth after the shower, all events (A)
`showerRead.py truth` per sample (condor, 200 replicas; `S/results/truth/`, `S/tools/collect_truth.py`). ρ₀₀ (ii) −
(i) of the sample, weighted; "v − P0" is the paired difference of level (ii); level (i) of every sample equals P0's
on the common events to 10⁻⁶ (wiring check, every row). Lab: lab helicity frame of the hadronic W; top: top rest
frame. Hadronic window: LHE pT(W_had) 200–450 GeV, |η| < 2.4.
| Sample | had, lab, all | had, lab, window | had, top, all | lep, top, all | lep, top, pT(W_lep) > 180 |
|---|---|---|---|---|---|
| P0 | −0.00110 ± 0.00007 | −0.00089 ± 0.00009 | −0.00055 ± 0.00004 | −0.00094 ± 0.00005 | −0.00073 ± 0.00006 |
| P1 − P0 | +0.00013 ± 0.00009 | +0.00010 ± 0.00012 | +0.00009 ± 0.00005 | +0.00003 ± 0.00006 | −0.00000 ± 0.00009 |
| P2 − P0 | +0.00029 ± 0.00010 | +0.00009 ± 0.00013 | +0.00007 ± 0.00005 | +0.00008 ± 0.00006 | +0.00000 ± 0.00008 |
| P3 − P0 | +0.00009 ± 0.00010 | +0.00004 ± 0.00011 | | +0.00005 ± 0.00006 | |
| P4 − P0 | +0.00014 ± 0.00010 | +0.00013 ± 0.00012 | | +0.00000 ± 0.00006 | |
| P5 − P0 | −0.00003 ± 0.00010 | +0.00000 ± 0.00012 | | −0.00003 ± 0.00006 | |
| P6 − P0 | −0.00003 ± 0.00011 | −0.00015 ± 0.00012 | | +0.00003 ± 0.00007 | |
| P7 − P0 | +0.00008 ± 0.00011 | +0.00003 ± 0.00013 | +0.00003 ± 0.00005 | +0.00009 ± 0.00006 | +0.00000 ± 0.00009 |
| P8 − P0 | +0.00021 ± 0.00010 | +0.00010 ± 0.00012 | +0.00000 ± 0.00005 | +0.00009 ± 0.00007 | +0.00004 ± 0.00008 |
| H0 (ii − i) | −0.00835 ± 0.00019 | −0.00756 ± 0.00021 | −0.00399 ± 0.00011 | −0.00039 ± 0.00003 | −0.00031 ± 0.00004 |
| H1 (ii − i) | −0.00764 ± 0.00020 | −0.00788 ± 0.00025 | −0.01345 ± 0.00021 | −0.00956 ± 0.00017 | −0.00164 ± 0.00011 |
| H0r − H0 (402k common) | −0.00035 ± 0.00091 | −0.00010 ± 0.00099 | | −0.00002 ± 0.00015 | |

Against the predictions (1.2):
| Quantity | Measured | Prediction | Comparison σ | Pull |
|---|---|---|---|---|
| P0, had, lab, all | −0.00110 ± 0.00007 | −0.0008 ± 0.0002 (template LHE) | 0.00021 | −1.4 |
| P0, had, lab, window | −0.00089 ± 0.00009 | between −0.0008 and +0.0014 | | inside |
| P0, lep, top, all | −0.00094 ± 0.00005 | −0.0007 to −0.0010 | | inside |
| H0, lep, top, all | −0.00039 ± 0.00003 | −0.00032 ± 0.00015 | 0.00015 | −0.5 |
| H0, had, top, all | −0.00399 ± 0.00011 | −0.0054 ± 0.0020 [I: frame] | 0.0020 | +0.7 |
| H1, lep, top, all (weighted) | −0.00956 ± 0.00017 | −0.0087 ± 0.0002 | 0.00026 | **−3.3: failed** (unweighted, the pilot's convention: −0.00937 ± 0.00016, −2.6) |
| H1, lep, top, pT > 180 | −0.00164 ± 0.00011 | −0.00154 ± 0.00012 | 0.00016 | −0.6 |

- **One named prediction failed:** H1, leptonic W, top frame, all events, −0.0087 ± 0.0002 (the pilot, template
  LHE): measured −0.00956 ± 0.00017 weighted (−3.3σ), −0.00937 ± 0.00016 unweighted (−2.6σ). The rerun of the
  template dipole records with the same code (2.5) reproduces −0.0087, so the difference is the sample, not the code.
- **P2 − P0, hadronic, lab, all: +0.00029 ± 0.00010 (+2.96σ): a surprise** by the rule of 1.2. [I] P2 changes the
  recoil in top decays, so a real shift of this size is plausible; it is not tested here. The next largest is P8,
  +0.00021 ± 0.00010 (+2.1σ); the other 46 Pythia rows (8 samples × 6 regions, `S/results/truth/`) are within
  1.9σ, the lab window within 1.3σ. As a bound (|shift| + 2σ, the card's rule), the Pythia variations move the all-event hadronic lab truth by
  less than 5 × 10⁻⁴ and the window by less than 4 × 10⁻⁴.
- Herwig: H0's hadronic shift is −0.0084 (lab), −0.0040 (top); H1's −0.0076 (lab), −0.0135 (top). Both contain the
  generator's recoil map as well as its emissions (2.5): in H0 most of the lab-frame shift in the window comes from
  events whose decay is untouched (top-frame angle kept). H1 also moves Re D by −0.0067 ± 0.0005 (lab, all).
- Validation 6: unweighted, the leptonic row equals `showerHelicity.py report` on the same records to the printed
  10⁻⁵ (P0 −0.00091 and −0.00072, H1 −0.00937 and −0.00163, in both tools).

### 2.3 Charged particles in the W cone (item 3)
`showerRead.py files` on condor (21 jobs, 0.8 core-h; `S/condor/files*/`), `report-files` → `S/results/
report_files.{txt,json}`. All events (no selection), LHE chunks 0–49 (201 149 events per Pythia sample), event
weights; shifts paired by LHE id against P0 on the same events.
| Quantity | Measured | Prediction | Comparison σ | Pull |
|---|---|---|---|---|
| P0 nch | 22.633 ± 0.018 | about 22.5 (template events) | — | — |
| P0 weight `fsrdefhi` (μ_R × ½) | +0.737 ± 0.014 (N_eff/N 0.65) | +0.80 ± 0.05 | 0.052 | −1.2 |
| P0 weight `fsrdeflo` (μ_R × 2) | −0.429 ± 0.006 (N_eff/N 0.87) | −0.45 ± 0.02 | 0.021 | +1.0 |
| P1 − P0 (reseed) | +0.017 ± 0.022 | 0 | 0.022 | +0.8 |
| P6 − P0 (early resonance decays) | +0.020 ± 0.022 | −0.61 ± 0.34 (600 events, CR mode 0) | 0.34 | +1.85 |
| P2 − P0 (recoil to b) | −0.146 ± 0.022 | — | | |
| P3 − P0 (recoil to W) | +0.161 ± 0.023 | — | | |
| P4 − P0 (CR1) | +0.258 ± 0.023 | — | | |
| P5 − P0 (CR2) | +0.427 ± 0.023 | — | | |
| P7 − P0 (CP5 up) | +0.164 ± 0.022 | — | | |
| P8 − P0 (CP5 down) | −0.146 ± 0.022 | — | | |
| H0 − P0 | −1.862 ± 0.023 (201 129 pairs) | — | | |
| H1 − P0 | −1.608 ± 0.022 (201 083 pairs) | — | | |
| H0r − H0 (chunks 0–99; `S/results/report_files_vsH0.{txt,json}`, `--nominal-tag t1H0`) | −0.019 ± 0.016 (402 246 pairs) | 0 | 0.016 | −1.2 |

- P6 has `PartonLevel:earlyResDec = on` in its stored settings (checked in the shower file's `settingsText`), so
  the near-zero shift is not a configuration slip. The prediction came from 600 paired events; at 1.85σ it is not a
  surprise by the rule of 1.2, but the 4M value replaces it: early resonance decays with the default reconnection
  leave the W cone's multiplicity unchanged to ±0.04 (2σ).
- P2 and P8 have the same shift (−0.146) by coincidence: P8 − P2 = +0.0003 ± 0.022 paired, 4% of events with equal
  nch, as between any two samples.
- Undecayed hadrons: one f0(1370) (t1P2 chunk 0, event index 1418) and one Σ_b⁰ (t1P3 chunk 37, index 1783) in the
  final state, one each in 200k events; both neutral, added to `showerval.NEUTRAL` (the charge table refused them).

### 2.4 The Herwig soft-side tail (item 5)
Soft sides (m_bX² − m_b(i)² < 8.2 GeV²) with |Δcos θ*| between levels (i) and (ii) above 10⁻⁴, top frame:
| Sample | Hadronic | Leptonic | Homogeneity over chunks (hadronic) |
|---|---|---|---|
| t1H0, all 995 chunks | 14 209 / 1 331 353 = 1.067% ± 0.009% | 0 / 1 329 532 | χ² 933 for 994 dof |
| t1H0r, chunks 0–99 | 1 429 / 134 707 = 1.061% ± 0.028% | 0 / 133 118 | χ² 121 for 99 dof (p ≈ 0.07) |
| t1P0, chunks 0–49 | 100 / 45 246 = 0.221% ± 0.022% | 145 / 45 560 | χ² 35 for 49 dof |
| t1H1, chunks 0–49 | 60 058 / 65 880 = 91% | 61 486 / 65 735 = 94% | (the dipole reshuffle moves every side) |

- **Settled:** the H0 rate is 1.07%, homogeneous over the 995 chunks, inside the predicted 0.89–1.57% and under
  the 2% criterion. The pilot's 1.57% (t1H0 + t1H0r chunk 0) was an upward fluctuation of chunk 0 (21 of 1346
  against 14.4 expected, +1.7σ); the other-LHE 0.89% (prodH0 + mec2H0, 26 of 2937 sides against 31.3 expected) lies
  0.9σ below. Leptonic sides: 0 in 1.33M,
  as predicted.
- The other Pythia samples (P1–P8) all lie at 0.19–0.24% hadronic and 0.25–0.35% leptonic (`report_files.txt`).

### 2.5 The H1 dipole reshuffle and the recoil maps (item 4)
`showerHelicity.py events/report` (unweighted, leptonic W, top frame, record's last top) on all 4M events of t1P0
and t1H1 (condor, `S/results/restA/helicity_*`), and on the ten template dipole chunks `TTsemi_tmpl0..9_r4_
herwigDipole` (3.5M events, local, same code; `S/results/tmpl/`):
| Sample | ρ₀₀ (ii) − (i), all | LHE pT(W_lep) > 180 GeV | F₊ (ii) − (i) | Prediction (all; > 180 GeV) | Pull (all) |
|---|---|---|---|---|---|
| t1P0 | −0.00091 ± 0.00005 | −0.00072 ± 0.00006 | +0.00056 | −0.0007 to −0.0010 | inside |
| t1H1 | **−0.00937 ± 0.00016** | −0.00163 ± 0.00011 | +0.00654 ± 0.00009 | −0.0087 ± 0.0002; −0.00154 ± 0.00012 | **−2.6** |
| template dipole, same code | −0.00871 ± 0.00017 | | +0.00610 ± 0.00009 | (reproduces the pilot's −0.00873) | |

- **Surprise (2.8σ against the template run with the same code; F₊ 3.5σ).** H1 on the production LHE reshuffles
  more than the dipole shower did on the template LHE. Not the W pT spectrum: the two samples have the same LHE
  pT(W_lep) fractions to 0.001, and H1's per-bin shifts folded with the template's fractions give −0.00937 again.
  The excess sits at low W pT: below 50 GeV −0.0448 ± 0.0014 against −0.0396 ± 0.0014 (2.7σ); 50–100 GeV −0.0186
  against −0.0176; above 100 GeV within 1σ. [I] Leading explanation: the b mass. The template LHE has the b at
  4.7 GeV and no event with m_bX < 5.5 GeV; the production LHE has 4.18 GeV, H1 sets `b:NominalMass 4.18`
  (`pilot_shower.md`), and 33% of H1's events have m_bX < 5.5 GeV. The card (tune, version) is the other
  difference. Not settled here; the test is in the proposal below.
- **Its pattern in the top frame.** It is the same at the W's first copy as at its last (−0.00936), the W direction in the
  top frame does not turn (mean dW 0.0000 rad in every m_bX bin), and it is nearly independent of m_bX up to 40 GeV
  (−0.0085 to −0.0099; −0.0155 above). Per event it is a smearing of cos θ*: ρ₀₀ (ii) − (i) is +0.040 for c₁ < −0.6
  and +0.028 for c₁ > 0.6, −0.041 for |c₁| < 0.2, as a random spread of c with ⟨|c₂ − c₁|⟩ = 0.032. The spread falls
  steeply with the W boost: ⟨|c₂ − c₁|⟩ = 0.097 at LHE pT(W_lep) < 50 GeV, 0.032 at 100–180 GeV, 0.007 above
  300 GeV; Δρ₀₀ −0.045, −0.0074 and −0.0009 there. It grows with the LHE top mass (−0.0076 below 168 GeV to −0.0110
  above 177 GeV) and falls with the LHE W mass (−0.0123 below 78 GeV to −0.0063 above 83 GeV).
- **Each Herwig shower keeps the decay angles exactly in one frame; which frame differs.** Per event, the decay angle
  θ of level (ii) against level (i), in the lab helicity frame and in the top frame (quick sample, a tenth of the
  events; `S/tools/peek.py`, `showerRead.py truth` with the new `lep_lab` row):
  | Sample | leptonic W, lab: median \|Δθ\| (events with \|Δθ\| > 10⁻⁴) | leptonic W, top frame | hadronic W, lab |
  |---|---|---|---|
  | P0 (Pythia) | 0.0098 (98%) | 0.0015 (75%) | 0.0069 (97%) |
  | H0 (Herwig, angular ordered) | 0.018 (99%) | 1 × 10⁻⁷ (1.5%) | 0.013 (99%) |
  | H1 (Herwig, dipole) | 6 × 10⁻⁸ (0%) | 0.0093 (97%) | 1 × 10⁻⁷ (16%) |

  In every sample the record's top, W and decay products are moved after the hard process. The W four-momentum
  changes by about 8% per event; the top mass does not change. [I] The cause is the recoil of the tt̄ system against
  initial-state radiation and the reshuffling of the decay products. The samples differ in how they move the decay
  products:
  - H0 keeps the top-frame angle exactly in 96.6% of the hadronic W in the window and 98% of the leptonic W ([I] the
    rest radiate in the decay).
  - H1 keeps the W's lab helicity angles exactly: the leptonic W in every event, the hadronic W in 84% (the other
    16% have an emission in the W decay).
  - Pythia keeps neither exactly.

  H0 and H1 records come from the same writer (`vpolhepmc`), so the difference is the shower's, not the record
  chain's. What the frame-keeping implies (the review's split, `scratch_claude/step1_review/frame.py`, quick
  sample, hadronic W in the window, ρ₀₀ level (ii) − (i)):
  | Sample | lab, all | lab, events whose top-frame angle is kept | lab, the rest | top frame, all |
  |---|---|---|---|---|
  | H0 | −0.0071 ± 0.0006 | −0.0052 ± 0.0004 (96.6% of events) | −0.063 ± 0.009 (3.4%) | −0.0034 ± 0.0004 |
  | H1 | −0.0092 ± 0.0006 | (lab angle kept, 83.7%: 0.0000) | −0.056 ± 0.005 (16.3%) | −0.0132 ± 0.0007 |
  | P0 | −0.0008 ± 0.0003 | −0.0002 ± 0.0004 (22%) | −0.0009 ± 0.0003 | −0.0006 ± 0.0001 |

  - In H0, the events whose decay is untouched carry −0.0050 of the −0.0071 in the lab (0.966 × −0.0052).
  - In H1, all of the lab shift comes from the 16% whose decay changed.
  - The leptonic W shows the same: H0, pT(W_lep) > 180 GeV, lab −0.0043 ± 0.0005, top frame −0.0003; H1, lab 0,
    top frame −0.0013.

  So level (ii) − (i) in either frame contains the generator's recoil map: H1's in the top frame (−0.009 for the
  leptonic W, all events), H0's in the lab (−0.005 for the hadronic W in the window). In the analysis frame,
  H1 − H0 = −0.0003 ± 0.0003 (full samples, window, 2.2) is a cancellation of different parts: the emissions,
  about −0.002 in H0 and −0.009 in H1, minus H0's recoil part of −0.005. It does not show that any part is zero.
- **What the level-(ii) truth depends on.** The W decay angles after the shower depend on how each generator moves
  a decayed resonance when the event recoils. This is a model choice, not a property of the W:
  - Pythia (P0) by −0.0008 in the lab (window) in total, emissions included; its recoil part alone (the 22% of events whose
    top-frame angle is kept) is −0.0002 ± 0.0004 (quick sample, the review's `frame.log`);
  - H0 by about −0.005 through its recoil alone;
  - H1 by 0 in the lab and −0.009 in the top frame.
  
  A level-(ii) truth is therefore not a generator-independent reference in any frame. This covers A, T_sh and the
  "shower harmonics" set of 2.1.
- **What it means for using H0 and H1 in a systematic.**
  - The quantity to use is the one reported in 2.1: the estimator shift E(v) − E(P0) with P0's response. Both are
    referred to the hard-process ρ of the same LHE events, which no recoil map changes. A level-(ii) truth must not
    serve as the reference for a Herwig sample (E − shower-harmonics set, T_sh).
  - E(H0) − E(P0) and E(H1) − E(P0) each bundle the shower, the hadronisation and the recoil map. The recoil maps
    of Pythia, H0 and H1 are three different choices for an O(α_s) ambiguity. Their spread (about 0.005 in the
    lab truth of the window) is a real modelling uncertainty, not an artefact to remove. But H1 − H0 does not
    isolate "dipole against angular ordering": the recoil maps differ too.
  - The size of the recoil-map share in the estimator shifts is not known; it may differ from its share in the
    truth.
- **The failed prediction (H1, leptonic, top frame, all events, −0.0087 ± 0.0002; measured −0.00937 ± 0.00016
  unweighted).** It is a top-frame quantity of H1's recoil map (above). The rerun of the template records gives
  −0.00871 with the same code, so the difference is the sample. [I] The b mass is the candidate (above); not tested.
- **Proposed study (not run; a decision for the user):**
  1. *Recoil-map share of the truth at 4M* (about 3 core-h, condor): the split above (lab and top frame, hadronic
     window and leptonic, kept and changed decays) for P0, H0, H1 at full size. It also covers the template dipole
     records (minutes, local): there the lab angles must be kept exactly and the top-frame −0.0087 must follow.
  2. *Recoil-map share of the estimator shift, without new generation* (about 20–40 core-h [E], reading P0's shower
     files): apply to the constituents of each P0 W jet the Lorentz transformation that takes P0's level-(ii)
     W system to where H0's map would put it, then recompute the estimator sets. The map is "keep the top-frame
     angles of the decay", computed per event from P0's own level (i) and (ii) top and W. The shift of the
     estimators is the recoil-map part of E(H0) − E(P0), paired event by event (σ about 0.001 at 4M, since the
     same particles are moved). The same with H1's map ("keep the lab helicity angles") gives its part. Validation:
     the identity map gives 0 exactly. The transformed W-system angles must reproduce H0's and H1's truth split in
     the table above.
  3. *The b-mass test of the failed prediction* (200k events of Herwig, 17–33 CPU-h [E] at 0.3–0.6 s per event): H1's card on the template
     LHE (b 4.7, `b:NominalMass 4.7`), against the r4 dipole records, leptonic top frame, W pT < 50 GeV, where the
     excess is (−0.0448 against −0.0396 ± 0.0014).

### 2.6 Reseed nulls (item 2)
| Null | Common events | Decision rule | Result | Verdict |
|---|---|---|---|---|
| P1 − P0, all sets (`pb_t1P1`, 200 replicas) | 3 998 419 (none dropped) | `pullControl` rms in 95% band, largest p > 0.01 | 90 pulls, rms 1.37 (band 0.59–1.48), largest 3.24 (p 0.039) | pass, near the upper edge |
| P1 − P0, all sets (control of the plant job, 100 replicas) | 3 998 419 | as above | rms 1.46 (band 0.58–1.50), largest 3.42 (p 0.02) | pass, near the upper edge |
| P1 − P0, nominal set, Re D | | (no element-wise rule for P1; rule of 1.2) | −0.0103 ± 0.0033 (−3.1σ); the other sets that fit Re D −0.007 to −0.014 (−2.2 to −3.2σ) | **surprise** (below) |
| P1 − P0, E2C n = 2 charged, ρ₀₀ | | (rule of 1.2) | +0.0250 ± 0.0078 (+3.2σ; the largest pull); E2C n = 2 all +0.0180 ± 0.0064 (+2.8σ) | **surprise** (below; not candidates) |
| H0r − H0, all sets (`pb_t1H0r`) | 402 246 (49 in H0r only, dropped) | `pullControl` rms in 95% band, largest p > 0.01 | 90 pulls, rms 0.63 (band 0.59–1.49), largest 1.58 (p 0.94) | pass |
| H0r − H0, nominal set, Re D | | 2σ alone; 3σ combined with the pilot's −0.049 ± 0.016 | −0.0048 ± 0.0112 (−0.4σ); combined −0.019 ± 0.009 (2.1σ) | pass: the pilot's Re D reseed shift is not reproduced |
| H0r − H0, nominal set, other parameters | | 3σ | ρ₀₀ +0.0049 ± 0.0131, Re ρ₊₋ −0.0037 ± 0.0046, Im ρ₊₋ −0.0002 ± 0.0050, Im D +0.0110 ± 0.0094 | pass |
| H0r − H0 per group of 10 chunks (`nullByChunk`, 10 groups) | | rms 1 ± 0.22, fail outside 0.34–1.66 | ρ₀₀ 0.97, Re ρ₊₋ 1.03, Im ρ₊₋ 0.65, Re D 1.40, Im D 0.87, P2 naive 0.85 | pass |
| P1 − P0 per group of 10 chunks (100 groups) | | rms 1 ± 0.07, fail outside 0.79–1.21 | ρ₀₀ 1.10, Re ρ₊₋ 0.99, Im ρ₊₋ 0.99, Re D 1.10, Im D 0.99, P2 naive 1.06; total ρ₀₀ +0.0010 ± 0.0034 | pass |
| planted defect: P1 unpaired bootstrap | | must fall below the band | rms 0.84, 0.66, 0.66, 0.82, 0.68 | fails, as it must |

- The two `pullControl` rows are the same P1 − P0 events with 200 and 100 replicas: one observation, not two.
- The H0r pulls are low (rms 0.63, at the lower edge of the band; P(rms ≤ 0.63) is 0.01 if the true σ were 1.15×
  the quoted): the quoted σ may be somewhat large for H0r − H0, not small. One set has an unstable fit on the
  400k common events (E2C n = 2 charged, spectrum + alignment: σ 0.16).
- **Surprises in the P1 null, by the rule of 1.2.** Over the 90 pulls of the null the largest has null probability
  0.04, so the null passes its own rule. Three elements are surprises:
  - **E2C n = 2 charged, ρ₀₀: +0.0250 ± 0.0078 (+3.2σ)**, the largest pull. E2C n = 2 all is +0.0180 ± 0.0064
    (+2.8σ). Neither set is a candidate; neither is investigated further here.
  - **Re D: −0.0103 ± 0.0033 (−3.1σ) in the nominal set**, −0.007 to −0.014 (−2.2 to −3.2σ) in the other sets
    that fit Re D (they share the events). It is not one chunk: `nullByChunk` gives the same total (−0.0103 ±
    0.0032; inverse-variance mean of the 100 groups −0.0094 ± 0.0030), with 65 of 100 groups negative and no group
    beyond 3σ. The hard-process truth set moves by −0.0032 ± 0.0022, so the selection carries part of it. The
    all-event truth after the shower does not move: Re D, hadronic, lab, window, −0.0004 ± 0.0006 (2.2's jsons).
- **The Re D surprise is not explained.** Three hypotheses fit it:
  - (A) P0's configuration offsets it;
  - (B) P1 fluctuated low;
  - (C) P0 fluctuated high.

  What is measured:
  - **Configuration.** P0's stored settings (`Meta.settingsText`, chunk 7) differ from P1's only in the weight
    block. P0 alone runs `UncertaintyBands` (`overSampleFSR` and `overSampleISR` 10, pTmin2Fac 20) and
    `VariationFrag`. P1 and every other Pythia variation (P2–P8) run without weights. P0's nominal event weight
    equals the LHE weight (`genWeight` = `lheWeight` in every event).
  - **That does not show the event record unchanged.** Pythia multiplies the Sudakov overestimate by the
    oversampling factor and compensates "in the veto algorithm" (8.317 `xmldoc/Variations.xml`). [I] Where the
    accept weight of an emission exceeds 1 (matrix-element corrections above the overestimate), the run without
    oversampling caps it and the run with ×10 does not. These are the ME corrections of t → bW and W → qq̄, so P0
    and P1–P8 could differ in distribution, not only in their random streams. D1 (§3) checked it: no cap was
    reported in the time shower of either card, but the ISR cap rate differs by 13σ. P0's jobs took about twice P1's time (387
    against 189 s for chunk 0), which is the extra trial work of oversampling under either hypothesis.
  - **The data do not say which sample is off.** Re D, nominal set, against the mean of P2–P8 (−0.0042 ± 0.0025):
    P1 lies at −0.0061 ± 0.0034 (−1.8σ), P0 at +0.0042 ± 0.0034 (+1.2σ). The spread of P2–P8 (0.0065) is mostly
    their physics shifts (0.0023 expected from statistics), so this comparison does not discriminate. Several truth
    rows go the way a P0 offset would, none significantly: the selected-row hard-process truth Im D of all eight
    Pythia v − P0 is positive (+0.0007 to +0.0024); ρ₀₀ is positive in seven of eight; and Re ρ₊₋ of the nominal
    set in seven of eight (mean +0.0026 over P2–P8).
  - Until the surprise is closed, every v − P0 of a Pythia variation carries the fact that P0 differs from P1–P8 in
    configuration. v − P1 (same configuration, σ from the replica differences, `S/tools/vsP1.py`,
    `S/results/pb/vsP1.txt`) is the alternative reference.
  - **D1 (§3) bounds A but does not settle it.** No paired emission observable of the W or b shower moves beyond
    3σ; the bound is 0.13–0.18 of an FSR × ½ shift, which is [I] about 0.003–0.004 in Re D with the tier-1 FSR
    response of t1P0's own weights measured on the nominal set, −0.0219 ± 0.0020 (§3, D1 result; edited 2026-12-17
    under the round-5-MC rule, replacing a conversion with the frozen Vpol study's response). The ISR cap rate does differ. W_n (+2.1σ) and b_n (−1.9σ) are 2σ surprises in opposite
    directions. The resolving test (D2) is still the user's decision.
- **The σ calibration.** `pullControl`'s rms of 1.37 is driven by the Re D cluster. Recomputed with `nullOfPulls`
  (the review's `pullsplit.py`): 1.10 without the Re D pulls (78 pulls, band 0.56–1.54) and 0.97 without Re D and
  Im D (66). It is the Re D question, not evidence on σ. The independent σ evidence:
  - the P1 per-group rms of ρ₀₀, 1.10 ± 0.07 (+1.4σ above 1);
  - H0r − H0, low (0.63).

  The quoted σ is right to about 10%; the sign of the deviation is not known.

### 2.7 The injected truth at 4M (validation 1)
`pairBenchmark.py t1P0 --variations t1P1 --plant 0.02 --plant-params rho_00 Re_rho_pm Re_D --plant-modes hp --nboot
100` (condor, `S/results/pb/plant_hp.*`; the defect modes were run in quick mode, 1.3, and fail there by more than
100σ, so they were not repeated at 4M):
| Plant | Recovered, nominal set | Range over sets | Pulls vs. the injected value | Verdict |
|---|---|---|---|---|
| ρ₀₀ + 0.020 | +0.0200 ± 0.0001 | +0.0199 to +0.0201 | 80, rms 0.81 (band 0.61–1.47), largest 2.1 (p 0.62) | pass |
| Re ρ₊₋ + 0.020 | +0.0200 ± 0.0000 | +0.0200 to +0.0201 | 74, rms 1.08 (band 0.59–1.51), largest 2.7 (p 0.19) | pass |
| Re D + 0.020 | +0.0200 ± 0.0000 (Im D 0.0000) | +0.0199 to +0.0200 | 50, rms 1.28 (band 0.52–1.61), largest 2.5 (p 0.17) | pass |

## 3. What step 2 needs
σ of a paired shift v − nominal at 4M (median over the eight Pythia variations; Herwig's are up to 15% larger in the candidate sets, H1's E2C n = 1 up to
26%), and the
events N per sample (nominal and variation the same size, paired) for σ = 0.0025, N = 4M × (σ/0.0025)²
(`S/tools/rho00table.py`):
| Estimator set | σ(ρ₀₀), 4M | N for 0.0025 | σ(ρ₀₀) at 12M | σ(Re D), 4M | N for Re D 0.0025 | σ(Re ρ₊₋, Im D) |
|---|---|---|---|---|---|---|
| one-point, jet axis (nominal) | 0.0038 (0.0035–0.0040) | 9.0M | 0.0022 | 0.0031 | 6.3M | 0.0014, 0.0027 |
| one-point, finite-boost form | 0.0040 | 10.4M | 0.0023 | | | |
| one-point, charged only | 0.0041 | 11.0M | 0.0024 | | | |
| two subjets as axes | 0.0039 | 9.5M | 0.0022 | 0.0032 | 6.5M | 0.0014, 0.0029 |
| declustering, pair frame | 0.0037 | 8.9M | 0.0022 | 0.0031 | 6.3M | 0.0013, 0.0027 |
| declustering, soft-drop constituents | 0.0036 | 8.5M | 0.0021 | | | |
| pair moments n = 1 | 0.0046 | 13.7M | 0.0027 | | | |
| pair moments n = 1, charged | 0.0091 | 53M | 0.0053 | | | |
| E2C n = 1 (all; spectrum, + alignment) | 0.0038 | 9.2–9.3M | 0.0022 | — | — | 0.0013, — |
| E2C n = 1 charged | 0.0055 | 19M | 0.0032 | | | |
| E2C n = 0.5 all / charged | 0.0054 / 0.0067 | 19M / 29M | 0.0031 / 0.0039 | | | |
| E2C n = 2 all / charged | 0.0066 / 0.0084 | 28M / 45M | 0.0038 / 0.0048 | | | |
| one-point nominal + E2C n = 1 spectrum | 0.0037 | 8.7M | 0.0021 | 0.0032 | 6.4M | 0.0014, 0.0027 |
| one-point nominal + declustering | 0.0036 | 8.4M | 0.0021 | 0.0031 | 6.1M | 0.0013, 0.0026 |
| truth set: hard-process harmonics | 0.0030 | 5.8M | 0.0017 | 0.0023 | 3.4M | 0.0011, 0.0020 |

- **12M per sample is enough for the candidate sets** (one-point, two subjets, declustering, E2C n = 1 all, the two
  combined sets): σ(ρ₀₀) 0.0021–0.0022 at 12M, against 0.0025; Re D and the other parameters are below 0.0025
  already at 7M. It is not enough for the pair moments (0.0027), the charged and n = 0.5, 2 E2C sets (0.0031–0.0053):
  those reach 0.0025 only at 14–53M, or are dropped from the candidates.
- **The margin depends on the σ calibration (2.6).** The independent evidence (the P1 per-group rms 1.10 ± 0.07,
  H0r's 0.63) puts the quoted σ right to about 10%. If σ is 10% low, 9.0M becomes 10.9M and 12M gives 0.0024. Each
  further 4M null adds about 8 effective pulls to `pullControl` and 100 groups to `nullByChunk`, which narrows the
  scale factor to about ±5%; it does not fix it.
- **Decision for the user: the P1 − P0 Re D surprise (2.6).** The question is whether P0's weight block (A)
  offsets the nominal, or whether P1 (B) or P0 (C) fluctuated. Under A, every Pythia v − P0 carries the offset, and
  step 2's nominal must be produced in the configuration of its variations. Measured costs per 4M sample
  (`pilot_shower.md`, generation and records): P0 card 139 CPU-h, P1 card 49; EOS about 37 GB per sample (shower
  files and tars); a pairBenchmark read about 1.2 core-h per pair.
  | Design | What it separates | σ on the question (Re D, nominal set) | Cost |
  |---|---|---|---|
  | **D1, mechanism** (cheap; first): P0's card with and without the weight block on the same 20 LHE chunks (80k events), with the whole Pythia log kept (`Pythia::stat()` warning counts: "ME weight above PS one", "weight is above unity") and the emission spectra of t → bW and W → qq̄ from the shower files written with `--partons` | whether the capping mechanism of 2.6 exists and how many events it touches; not the size of the Re D effect | — (counts, not Re D) | 20 × (387 + 189) s ≈ 3.2 CPU-h; under 1 GB on NFS. **Done**: result below |
  | **D2, replication** (resolving): P0′ (P0's card) and P1′ (P1's card), new seeds, 4M each, both read against P0 and P1 | A predicts P1′ − P0′ = −0.010; B predicts P1′ − P1 = +0.010; C predicts P0′ − P0 = −0.010. Each is resolved at 3σ; the combined offset (P1 + P1′)/2 − (P0 + P0′)/2 at 4.3σ | 0.0033 per difference, 0.0023 combined | 188 CPU-h + 6 core-h of reads; 74 GB EOS |
  | D2 at half size (2M each) | the same, at 2.1σ per difference | 0.0047 | about 100 CPU-h; 37 GB |
  | P0′ alone (the first proposal) | only C against A or B: A and B give the same P0′ outcome | 0.0033 | 145 CPU-h |
  | P1′ alone | only B against A or C | 0.0033 | 55 CPU-h |

  Recommendation (before D1): D1 first. If it shows capped emissions in the unweighted configuration, the mechanism exists and
  D2 measures its size; if not, D2 is still the only test of A. After D1 (result below): no FSR cap, and the W and b
  showers agree to 0.13–0.18 of a scale variation. The ISR cap rate does differ. A is now less likely as a scale-like
  effect in the W jet [I], but it is not excluded; D2 remains the only test that resolves A, B and C. A cheaper truth-level check already exists and does
  not see an effect: the all-event truth of P1 − P0 (hadronic, lab, window) moves Re D by −0.0004 ± 0.0006. But the
  estimator Re D depends on the jet's radiation, which that truth does not contain, so it does not exclude A.
- **D1, run on the lead's decision (2026-12-16): method card, written before the jobs ran.**
  - *Definition.* `submit_shower.py` with P0's and P1's cards (P1 = P0's physics without the weight block), LHE
    chunks 0–19 of the boosted tier 1 (80 604 events), the production binaries (`prod_shower/build3`) and the
    production seeds. Options `--partons --full-log`, outputs on NFS (`S/d1/out/`), names `d1P0` and `d1P1`;
    nothing on EOS. With the production seeds the jobs regenerate exactly the tier-1 events. Known-answer run
    (local, 200 events of chunk 0 per card): every particle list is identical to the production file's (P0 and P1,
    200 of 200), so `--partons` and `--full-log` do not change the events.
  - *Quantities.*
    - (i) Pythia's warning counts per event from `Pythia::stat()`, per card. In particular "SimpleTimeShower …
      weight above unity" and "ME weight above PS one" (FSR, including t → bW and W → qq̄), and "SimpleSpaceShower::
      pT2nextQCD: weight above unity" (ISR).
    - (ii) Paired by LHE event (`records.pairedPull`, P1 − P0, the same events):
      - partons entering hadronisation of the hadronic-W system (`Parton_system` bit 1), in the rest frame of
        their sum: number (W_n), energy fraction outside the two most energetic (W_outside2), and the largest gluon
        fraction 2E_g/M (W_xg, the hardest emission, which the ME correction sets);
      - the partons of the b of the top (bit 4), in the rest frame of their sum: number (b_n), and the energy
        fraction outside the most energetic (b_outside1);
      - the ISR partons (bit 16): number (isr_n), largest pT (isr_ptmax);
      - pT of the tt̄ system at level (ii) (the ISR recoil, which moves the W in the lab); all partons (n_all).
      Code: `S/tools/d1read.py` (pairing with `records.pairedPull`); warnings: `S/tools/d1warnings.py`.
  - *Prediction.*
    - If the weight block does not change the distribution, every paired difference of (ii) is consistent with 0,
      and the FSR warnings of (i) have equal rates or are absent in both.
    - If the capping mechanism of 2.6 acts, P1 has the "above unity" or "ME weight above PS one" warnings that P0
      has less often, and the observable of the affected shower differs between the cards, most at its hard end.
    - Seen in the known-answer run: the ISR warning appears in both cards (61 times in P1, 77 in P0, per 200
      events), so the ISR comparison (ISR multiplicity, pT of tt̄) is the first place to look.
  - *What it cannot do.* Measure the Re D effect itself (80k events: σ(Re D) about 0.023).
  - *Validation.*
    - The identity check above (seen to pass).
    - Planted defects of the pairing: P1 − P1 gives 0 with σ 0; P0 with its LHE ids shuffled loses the pairing. On
      the known-answer files the W-system mass (correlation 0.92 between the cards) goes from σ 0.13 to 0.43 GeV.
      The emission observables are uncorrelated between the two seeds (|corr| < 0.15), so the pairing gains
      nothing for them.
    - Positive control, from P0's own PS weights: the reweighted P0 (fsr/isr muRfac 0.707 and 1.414) must move the
      FSR observables (W_n, W_outside2, b_n, b_outside1) and the ISR observables (isr_n, isr_ptmax, pT of tt̄) in
      the direction of more radiation at the lower scale. Seen on the 200 known-answer events: FSR at 0.707 moves
      W_outside2 by +0.0057 ± 0.0026 and b_n by +0.22 ± 0.07, and ISR moves pT(tt̄) by +2.0 ± 0.4 GeV. The hardest
      W-frame gluon fraction W_xg does not respond, so it is reported but not used to conclude.
    - Scale: a P1 − P0 difference is quoted in units of P0's fsr/isr muRfac-0.707 shift of the same observable.
  - *Decision rule, fixed before the read.* The weight block counts as changing the shower if a paired P1 − P0
    difference of an FSR or ISR observable exceeds 3σ, or if the FSR warning counts differ between the cards by
    more than their Poisson errors. If neither happens, the read gives the size it excludes (3σ, in units of the
    muRfac-0.707 shift) and A stays open at that size.
  - *Cost.* 20 × (387 + 189) s ≈ 3.2 CPU-h of condor (P0's card 116 ms per event, P1's 35); about 1.3 GB on NFS.
- **D1 result (read 2026-12-16).** 40 jobs, all exit 0, 80 604 events per card; spent 2.4 + 0.8 = 3.2 CPU-h. Every
  particle of chunk 11 (4072 events) is identical to the tier-1 file of the same card, so D1 reads the emissions of
  the very showers that gave the Re D surprise. Outputs: `S/d1/{warnings,d1read,redVsDef}.txt`, `S/d1/d1read.json`.
  - **Warnings (`Pythia::stat()`, per 1000 events, P0 against P1).** No time-shower warning other than at
    initialisation in either card; `findMEcorr`'s "ME weight above …" message is in the 8.317 library and never
    fired. Whether the time shower has an "above unity" warning at all was not checked (the source is not on disk).
    The space shower differs:
    - "SimpleSpaceShower::pT2nextQCD: weight above unity": 345.4 ± 2.1 against 385.7 ± 2.2 (P0 lower by 13σ);
    - "small daughter PDF": 6553 against 2187 (the ×10 trials);
    - "pT2nearThreshold: stuck in loop": 8.5 against 2.3.

    So the weight block does change where Pythia caps an ISR acceptance weight. In the FSR of t → bW and W → qq̄,
    no cap was reported in either card.
  - **Paired emission observables, P1 − P0 (80 604 pairs), and P0's own scale shifts:**
    | Observable | P0 | P1 − P0 | pull | P0 fsr μ_R × ½ shift | P0 isr μ_R × ½ shift | Excluded at 3σ, in units of the × ½ shift |
    |---|---|---|---|---|---|---|
    | W_n | 10.17 | +0.038 ± 0.018 | **+2.1** | +0.507 | +0.001 | 0.18 (FSR) |
    | W_outside2 | 0.3509 | +0.0005 ± 0.0008 | +0.6 | +0.0170 | 0.0001 | 0.16 (FSR) |
    | W_xg | 0.2973 | −0.0003 ± 0.0009 | −0.4 | (does not respond) | | — |
    | b_n | 8.46 | −0.039 ± 0.021 | −1.9 | +0.707 | −0.001 | 0.14 (FSR) |
    | b_outside1 | 0.5605 | −0.0002 ± 0.0003 | −0.7 | +0.0094 | 0.0000 | 0.13 (FSR) |
    | isr_n | 66.0 | +0.01 ± 0.14 | +0.0 | +1.24 | +0.95 | 0.46 (ISR) |
    | isr_ptmax (GeV) | 39.7 | −0.21 ± 0.24 | −0.9 | | | |
    | pT(tt̄) (GeV) | 81.6 | −0.24 ± 0.45 | −0.5 | +0.36 | +3.78 | 0.42 (ISR) |
    | n_all | 164.3 | +0.09 ± 0.36 | +0.2 | | | |

    The × ½ shifts are P0's `fsrdefhi` and `isrdefhi` weights (jackknife errors at most 3% of the shift); the
    μ_R × 0.707 shifts are 0.42 of them for every FSR observable (`redVsDef.txt`). No pairing gain: the two seeds
    give uncorrelated showers (|corr| ≤ 0.10, except the W-system mass at 0.83). P1 − P0 of the W mass is −0.002 ±
    0.010 GeV.
  - **Against the decision rule.** No paired difference exceeds 3σ, and no FSR warning fired in either card, so the
    weight block is not shown to change the shower. Two rows are surprises by the 2–3σ rule, in opposite directions
    and not investigated: W_n +2.1σ and b_n −1.9σ. Each is under 0.08 of an FSR × ½ shift.
  - **What it means for the Re D surprise.**
    - Any change of the W → qq̄ or b shower that acts like an FSR scale change is bounded at 3σ by 0.13–0.18 of the
      × ½ shift. *Edited 2026-12-17 under the round-5-MC rule; the earlier conversion used the frozen Vpol study's
      response (round-4 samples) and is withdrawn.* The tier-1 response is t1P0's own FSR weights, read by the
      wide-cone study (`planning/wide_cone.md`, results reviewed in `reviews/20261217-wide-cone-results.md`) with
      the one-point jet-axis estimators (E3d) on its `window` selection, 847 353 jets. That selection is B₀ of this
      read without the truth `matched` requirement: close to the nominal set here, not identical. In `/uscms_data/d3/srothman/vpolgen/scratch_claude/widecone/condor/widecone_shifts/out/shifts_fsr.json`:
      - Re D moves by −0.0217 ± 0.0020 for `fsrdefhi` (μ_R × ½);
      - Re D moves by +0.0152 ± 0.0010 for `fsrdeflo` (μ_R × 2).

      The response depends strongly on the selection. The same file has −0.0029 ± 0.0018 for `fsrdefhi` on `window
      or AK4<1.2`: 20% more jets (1 014 094), a factor of 7 smaller. Most of the response therefore comes from jets
      near the selection edge.

      **Measured on the nominal set (2026-12-17, after D2).**
      - *Prediction, written before the run* (`S2/fsr/prediction.txt`; S2 = `vpolgen/scratch_claude/d2`). Between
        −0.003 and −0.022, the range of the selections in `shifts_fsr.json`. [I] Most likely near the `window` end,
        because the nominal set keeps the soft-drop mass-window edge.
      - *Read.* `S2/fsr/fsrnominal.py`, a wrapper of `pairBenchmark.main` with the wide-cone loader
        (`widecone.load`, which provides `ps_<name>`). Its selection is B₀ = `widecone.inJet` (genSelection &
        baseSelection) with the E3d estimators, hp_pT 200–450 GeV, all 995 chunks, 100 replicas with seed 23.
      - *Known answers in the same run* (`S2/fsr/check.txt`):
        - `window` reproduces `shifts_fsr.json` exactly (Re D −0.0217066562 and +0.0152162902, difference 0);
        - B₀ is the nominal set: 837 223 jets, as in step 1, and its t1P1 shift reproduces step 1's nominal P1 − P0
          Re D, −0.0102790876, to every digit;
        - a planted defect, the weight replaced by 1 (`dropped`), gives 0, 10.8σ from the known answer, so it fails.
      - *Result* (`S2/fsr/out/fsrB0.json`; job `S2/condor/d2fsr/`, 0.57 CPU-h). On the nominal set, Re D moves by
        **−0.0219 ± 0.0020** for `fsrdefhi` and +0.0151 ± 0.0010 for `fsrdeflo`; ρ₀₀ moves by −0.0627 ± 0.0028 and
        +0.0409 ± 0.0012. This is inside the predicted range, at its `window` end.

      [I] A scale-like change would therefore move Re D by at most 0.13–0.18 × 0.0219 = 0.0028–0.0039, a third of
      the −0.010. That assumes a scale-like change. The conversion is now measured on the nominal set and no longer
      depends on a choice of selection.
    - A change at fixed multiplicity and energy flow (in angle only), or in the ISR, is not bounded as tightly: ISR
      to about 0.45 of a × ½ shift. The ISR capping does differ between the cards, as the counts above show.
    - So D1 does not exclude A. It finds no FSR cap and no shift in the W or b shower beyond about 0.18 of a scale
      variation. What remains of A is a small effect through ISR or the angles, or a large Re D response to such
      effects. B and C are untouched.
- **Reference of the Pythia variations.** P2–P8 share P1's configuration (no weights), not P0's. Until the decision
  above is closed, Pythia shifts are quoted against both P0 and P1 (`S/results/pb/vsP1.txt`). Step 2 should produce
  its nominal and its variations in one configuration, either all with the weight block or all without (the weights
  from a separate sample).
- **Lost events.** None for Pythia (all 3 998 419 common); Herwig drops 416 (H0) and 1351 (H1) events, about 1 in
  3000–10 000, harmless at the paired level (the common-event rule removes them from both).
- **Herwig in a systematic (2.5):** use the estimator shifts against the hard-process ρ, never a level-(ii) truth.
  H0 − P0 and H1 − P0 each bundle shower, hadronisation and recoil map; H1 − H0 is not a pure shower-algorithm
  difference. Whether H1 enters the totals is the user's decision. Study 2 of 2.5 (the recoil-map share of the
  estimator shift, 20–40 core-h [E]) would tell how much of each shift is the map.
- **qq colour-singlet pair** (qqSS_P0 against qqSO_P0): not read; §4.4 and `pilot_shower.md` ask for nothing at
  shower level.

## 4. D2 at half size: the replication of P0 and P1
Sub-agent red-repl, user decision 2026-12-17 (item 5). Method card written before any production job; the reads of
existing records in it (P1 − P0 per half) ran first, because the predictions depend on them. Tools and outputs:
`S2 = /uscms_data/d3/srothman/vpolgen/scratch_claude/d2/`. Design check: `reviews/20261217-d2-half-design.md` (1 major,
5 minor, 1 nit; all closed: the decision rule became the two questions Q1 and Q2).

### 4.1 Method card
**Inputs (round-5 MC only, user rule 2026-12-17).** Every sample and number this card uses comes from the vibegraph
tier-1 boosted production:
- the LHE chunks `vgBoostedP_<C>`;
- their showers and records t1P0 and t1P1;
- the new d2P0 and d2P1, showered from the same chunks;
- d, d_h and σ, from step 1's and R0's reads of those records.

No round-4 private sample enters a read, a prediction or a reference. The power toy is synthetic, and the mock test
of `d2read.py` used step 1's tier-1 JSONs.

**Question.** P1 − P0, Re D, nominal set: −0.0103 ± 0.0033 (−3.1σ; 2.6). P1 is P0's physics without the weight block.
The three explanations:
- (A) the weight block offsets the nominal by Δ;
- (B) P1 fluctuated low;
- (C) P0 fluctuated high.

**Definition.**
- *Samples.* P0′ is P0's card (`cards/nominal.cmnd` + `cards/P0.cmnd`, with `--partons` as t1P0); P1′ is P1's card
  (`nominal.cmnd` + `P1.cmnd`). Both are made with `submit_shower.py --records --chunk-events 4100`, the production
  binaries `prod_shower/build3` (2026-12-12) and the code of this worktree. The jobs are as t1P0/t1P1: one per chunk,
  no `--parts`.
- *Names and storage.* `d2P0` and `d2P1`. Tars go to `/store/group/lpcpfnano/srothman/boostedV/20261217_vpolshower-d2/
  d2P{0,1}`, merged records to `vpolrecords/d2P{0,1}_*`; none of these names exists. The merge is σ = 11.860333781338408
  pb, the LHE pass's. Without `--no-shower-file`, a new option of `submit_shower.py`, the particle-level files would
  also go to EOS (27 GB); with it they are written, used for the records and dropped, except for the pilot chunks.
- *Events.* One half of the boosted LHE chunks (`vgBoostedP_<C>`), all events of each chunk:
  - chunks 500–994: 1 989 463 events;
  - or chunks 0–499: 2 008 956 events.

  *Rule:* the half whose P1 − P0 Re D (nominal set, `pairBenchmark.py t1P0 --controls t1P1 --lhe-chunks`, 200
  replicas) has the larger |value|, d_h; both halves are quoted. Reason: A's test (P1′ − P0′, new samples only) does
  not depend on the choice, and B's and C's predictions scale with d_h. The rough per-group estimate (2.6's
  `nullByChunk`, inverse-variance mean of groups 0–49 and 50–99) is −0.0052 ± 0.0043 for chunks 0–499 and −0.0135 ±
  0.0043 for chunks 500–994.
- *Seeds.* `--seed-offset 700000`: job seed 1000 (crc32(card) mod 900) + 700000 + 100 C, so P0′ 1 287 000 + 100 C and
  P1′ 757 000 + 100 C. No `--seed-replica`: one Pythia stream per job, as in t1. Why the seeds are new:
  - `S2/tools/seedscan.py` reads all 13 113 submit files that ran `vpolgen` (`prod_shower/condor/*/submit_*.jdl`) and
    lists every (card, LHE file, seed) triple. A collision means the same card on the same chunk with the same seed,
    including the restart seeds seed + 7919 k, k ≤ 5. P0 and P1 on `vgBoostedP` have used offsets 0, 50 and 60 only.
    With 700000 there are 0 collisions over chunks 0–994. The planted defect, offset 0, gives 990 collisions on chunks
    500–994, one per card and chunk.
  - Known-answer run, below: on the same chunk, the new seed gives 0 of 300 events identical to production.
- *Reads* (`pairBenchmark.py`, 200 replicas, `--lhe-chunks` the chosen half, `submit_study.py`). Every run uses
  bootstrap seed 23 and nIds = 3 998 419, so all replicas share their counts per LHE event and any two shifts can be
  subtracted, with σ from the replica differences (as `vsP1.py`):
  - R0, done before the production: t1P0 nominal, control t1P1, one run per half (`pbh_lo`, `pbh_hi`);
  - R1: t1P0 nominal, control d2P0;
  - R2: t1P0 nominal, control d2P1, plus `--plant -0.010 --plant-params Re_D --plant-modes hp` (validation 4);
  - R3: t1P1 nominal, control d2P1;
  - R4: t1P1 nominal, control d2P0;
  - R5, before the production: t1P1 nominal, control t1P0, on the chosen half.

  R0–R2 read all four samples with P0's response, R3–R5 with P1's (a cross-check of the response). Each run covers
  every estimator set, truth set and truth row of `pairBenchmark.sets` and `truthSets`.
- *Quantities* (in units of Re D; nominal set "one-point, jet axis" first, then every set that fits Re D):
  - d_h = P1 − P0 on the half (R0);
  - x1 = P1′ − P0′ = s(d2P1) − s(d2P0): new samples only;
  - x2 = P1′ − P1 = s(d2P1) − s(t1P1);
  - x3 = P0′ − P0 = s(d2P0).

  Here s is the shift against the nominal of R0–R2, and the same quantities come from R3–R5 with P1's response. The
  identity x1 = x2 − x3 + d_h holds exactly (the shifts are differences of linear fits with one response).
- *Model.* Write the shower noise of each sample's Re D on the half as e0, e1, e0′, e1′. They are independent, each
  with σ₁ ≈ 0.0033 = 0.0047/√2; the LHE part is common and cancels. Then:
  - d_h = Δ + e1 − e0;
  - x1 = Δ + e1′ − e0′;
  - x2 = e1′ − e1;
  - x3 = e0′ − e0.

  The data answer two orthogonal questions (cov(x1, x2 + x3) = 0):
  - (Q1) Δ, the offset of the weight block. Its estimate is x1, from the new samples alone: N(Δ, σ_x²), σ_x = σ(x1)
    from the replicas, ≈ 0.0047. It is unaffected by the selection of d_h.
  - (Q2) Where the old fluctuation sits. The estimate is ŝ = −(x2 + x3) of s = e0 + e1, the sum of the old samples'
    noise. Given the old samples, only the new noise is random, so ŝ ~ N(s, 2σ₁²). The σ used is σ_x, since
    2σ₁² = var(x1); the replica σ of x2 + x3 (4σ₁²) also resamples the old showers, which are fixed here. The
    individual old deviations ê1 = −x2 and ê0 = −x3 (each ± σ_x/√2) are reported with it.
- Also reported:
  - the same for ρ₀₀ of E2C n = 2 charged and all, the other surprise of 2.6;
  - every other set that fits Re D.

  The pooled (d_h + x1)/2 is not an estimate of Δ: d_h was selected twice, as the largest pull in 2.6 and as the
  larger half.
- Code: `S2/tools/d2read.py`, which reads the JSONs of R0–R5.

**Prediction.** σ_x ≈ 0.0047 at half size: √2 × the 4M paired σ of 0.0033. Let d = −0.0103 be the 4M value and
d_h the value on the chosen half.

| Hypothesis | Q1: Δ (x1) | Q2: s = e0 + e1 (ŝ) | x2 | x3 |
|---|---|---|---|---|
| A (Δ = d) | d = −0.0103 | split: N(0, 2σ₁²) a priori | −(d_h − d)/2 | +(d_h − d)/2 |
| B (Δ = 0; P1 low by d_h, P0 not off) | 0 | d_h | −d_h | 0 |
| C (Δ = 0; P0 high by −d_h, P1 not off) | 0 | −d_h | 0 | d_h |
| chance (Δ = 0; both off) | 0 | split: N(0, 2σ₁²) | −d_h/2 | d_h/2 |

The x2 and x3 columns give the expectations given d_h (the split taken at its mean).
- Given d_h, every other set and parameter j of x2 and x3 has expectation ∓d_h,j/2 under a split, and the full
  ∓d_h,j under B or C. So the E2C n = 2 ρ₀₀ surprise (+3.2σ in 2.6) is expected to come back in x2 or x3 at half to
  all of its pull. It is not 0.
- [I] Δ = d is the selected value. Re D was the largest pull among about 90 in 2.6, so the true Δ under A is likely
  smaller in size (the winner's curse). D1 bounds a scale-like effect at 0.13–0.18 of an FSR × ½ shift, [I] about
  0.003–0.004 in Re D with t1P0's own FSR weights (§3, D1 result, edited 2026-12-17 under the round-5-MC rule;
  measured on the nominal set after D2: −0.0219 ± 0.0020).

**Decision rule** (fixed before the production; likelihood ratio 7.4 = Δχ² 4, "strongly" at Δχ² 9):
- *Q1.* Δχ²₁ = [x1² − (x1 − d)²]/σ_x². A is favoured over Δ = 0 if Δχ²₁ ≥ 4 (x1 ≤ −0.0094), and Δ = 0 over A if
  Δχ²₁ ≤ −4 (x1 ≥ −0.0009). Otherwise Q1 is open. x1 is quoted with its 2σ interval on Δ.
- *Q2.* Three likelihoods of ŝ:
  - B: N(d_h, σ_x²);
  - C: N(−d_h, σ_x²);
  - split: N(0, 2σ_x²), with the a-priori spread of s added.

  The one whose likelihood exceeds both others by 7.4 is favoured; otherwise Q2 is open.
- *Combined.* A is named when Q1 favours A. B, C or chance is named only when Q1 favours Δ = 0 and Q2 favours B, C
  or the split respectively: Q2's predictions s = ±d_h assume Δ = 0. When Q1 is open, Q2 is reported as "given
  Δ = 0", not as a verdict.
- *Failure of the model.* |x1 − d| and |x1| both above 3σ_x, or ŝ more than 3σ_x from every Q2 prediction (3√2σ_x
  from the split). Either is a surprise and is investigated, not reported as a verdict.
- *Power* (toy, 2 × 10⁵ trials, σ_x = 0.0047, d_h = −0.0135; `S2/tools/power.py`, `S2/power.txt`):
  - Q1 favours A in 57% of trials if Δ = d, in 18% if Δ = d/2, and in 2% if Δ = 0. It favours Δ = 0 in 57% if
    Δ = 0, and is open in 40% at Δ = d or 0, 64% at d/2.
  - Q2 favours B in 60% if B is true (never C, 1% split, 38% open), and C symmetrically. With a split, it favours the
    split in 36%, is open in 57%, and wrongly favours B or C in 3.4% each.
  - An x1 near 0 excludes |Δ| ≳ 0.009 at 2σ, against a step-2 target σ of 0.0025.
- *Action on each outcome* (proposals; the decisions are the user's):
  - Q1 favours A: the tier-1 Pythia shifts are quoted against P1 (same configuration), and step 2 produces its nominal
    and variations in one configuration, the weights from a separate sample.
  - Q1 favours Δ = 0: v − P0 stays the reference, and the surprise is closed as a fluctuation of the sample Q2 names.
  - Q1 open, the most likely outcome under A: the step-1 practice continues (v − P0 and v − P1 both quoted, §3).
    Step 2 produces its nominal and variations in one configuration anyway, which makes Δ moot for step 2. The bound
    on |Δ| from x1 is recorded.

**R0, read before the production (`S2/results/pbh_{lo,hi}/`; 200 replicas, no event lost).** P1 − P0 on each half:

| Set | Parameter | Chunks 0–499 | Chunks 500–994 | 4M (2.6) |
|---|---|---|---|---|
| one-point, jet axis (nominal) | Re D | −0.0060 ± 0.0043 | **−0.0145 ± 0.0044** | −0.0103 ± 0.0033 |
| two subjets as axes | Re D | −0.0016 ± 0.0044 | −0.0139 ± 0.0048 | −0.0077 |
| declustering, pair frame | Re D | −0.0023 ± 0.0043 | −0.0132 ± 0.0045 | −0.0077 |
| truth set: hard-process harmonics | Re D | −0.0023 ± 0.0030 | −0.0040 ± 0.0031 | −0.0032 |
| E2C n = 2 charged, spectrum | ρ₀₀ | +0.0180 ± 0.0110 | +0.0329 ± 0.0123 | +0.0252 |

- The inverse-variance mean of the two halves is −0.0102, as at 4M.
- `pullControl` over all 90 pulls: chunks 0–499 rms 0.95, largest 1.93 (p 0.73); chunks 500–994 rms 1.61, largest
  3.35 (p 0.026). The Re D cluster sits in the second half.
- **Chosen half: chunks 500–994** (1 989 463 events), by the rule. d_h = −0.0145 ± 0.0044, so σ_x ≈ 0.0044 rather
  than 0.0047.
- The predictions of the table become:
  - A: x1 = −0.0103, ŝ ~ split (x2 +0.0021, x3 −0.0021 at the mean);
  - B: ŝ = −0.0145 (x2 = +0.0145);
  - C: ŝ = +0.0145 (x3 = −0.0145);
  - chance: x1 = 0, ŝ ~ split.

**Validation.**
1. *Same code and binaries as the production* (known-answer run, local, chunk 500, the first 300 events of each card;
   `S2/ka/`, `S2/tools/kacompare.py`). With the production seed, every event is identical to the t1P0 or t1P1 file:
   all Part_/Fwd_/Truth_ arrays in 300 of 300 events, and every column of every record kind (ak4, jets, pairs, top3,
   tt, variants, wide) equal to the production tar's rows. So the records of d2 are those t1 would have written. The
   planted defect, the new seed: 0 of 300 identical, and every record column differs. It is the check that fails when
   a seed is reused.
2. *Seeds new*: `seedscan.py` above (fails on offset 0).
3. *Independence in the read.* σ(x1), σ(x2), σ(x3) each lie within 0.8–1.25 × σ(P1 − P0) of R0 on the half. A reused
   sample would give σ ≈ 0. Planted defect: `d2read.py` with t1P1 given as P1′ must report σ(x2) = 0 and refuse.
4. *Injected shift.* d2P1 reweighted to Re D − 0.010 by its hard-process angles (R2's plant) moves x1 and x2 by
   −0.0100 ± 0.0005 in the nominal set. `plantControl` over every set that fits Re D passes its rule (as 2.7). The
   planted defect, reading the unplanted d2P1 as if planted, must fail that check.
5. *Nulls of the new samples* (same card, new seed), over every set, truth set and free parameter except Re D, the
   parameter under test (`nullOfPulls` on the subset, as `pullsplit.py` in 2.6). The pulls are of x3 (P0′ − P0, R1),
   x2 (P1′ − P1, R3) and x1. The rule is 2.6's: rms within the 95% band, largest |pull| with p > 0.01. These are
   unconditional nulls: the bootstrap σ includes the old showers' noise. The E2C n = 2 ρ₀₀ rows may carry up to all
   of their old pull (Prediction), so a failure driven by them alone is reported as such.
6. *Pilot content* (one job per card on chunk 500 that keeps its particle-level file, one per card on chunk 501 with
   `--no-shower-file`):
   - `validate_shower.py ids` with 0 mismatches;
   - the Meta seed equal to the formula;
   - events and tt rows equal to the chunk's LHE count (as the t1 job of the chunk);
   - `kacompare.py` against t1P0/t1P1 chunk 500 with 0 identical events;
   - chunk 501: the tar on EOS, no .root on EOS, the empty marker returned.

**Reuse.** `submit_shower.py`, with one new option (`--no-shower-file`: a minimal diff of the upload loop, the
records path untouched); `pairBenchmark.py` (sets, `pullControl`, `plantControl`, `nullOfPulls`, `--plant`,
`--lhe-chunks`); `submit_study.py`; `showerval.identicalEvents`; `records.shiftWithError`. New scratch tools, not
library: `seedscan.py`, `kacompare.py`, `d2read.py`, which reads the JSONs: replica differences, Q1 and Q2, and the
checks of validations 3–5, with `pairBenchmark.nullOfPulls` reused.

**Cost.**
- Generation and records (production timings of the same chunks, `TIMING` lines of the t1 jobs):
  - chunks 500–994: P0′ 65.6 + 6.6 = 72 CPU-h, P1′ 20.6 + 6.9 = 28;
  - chunks 0–499: 74 + 26.
  - So about 100 CPU-h, 990 (or 1000) jobs of 3–10 min.
- Merges: 2 × about 0.35 CPU-h.
- Reads: R0 2 × 1.2 core-h, R1–R5 5 × 1.2 to 1.5, so about 10 core-h.
- EOS: tars 7.6 + 7.1 GB, merged records about 7.5 + 6.9 GB, pilot files 0.1 GB; about 29 GB in all. With the shower
  files it would be about 56 GB, beyond the approved 37 GB.
- NFS: logs and read outputs under 1 GB.

### 4.2 Run record
- **Known-answer run** (validation 1, 2026-12-17, `S2/ka/`, `S2/ka/kacompare_old.txt`). Chunk 500, 300 events per
  card:
  - production seed: 300 of 300 events identical, every record column equal, no one-sided column;
  - new seed: 0 of 300 identical.
- **R0** (§4.1): 2 jobs, 36 and 54 min, peak 5.8 GB of the 10 GB requested. **R5** submitted with the pilots.
- **Pilots** (4 jobs, all exit 0; `S2/pilot/`, `kacompare_P{0,1}.txt`, `ids_P{0,1}_500.json`):

  | Card, chunk | Seed (formula) | Events = LHE | `validate_shower.py ids` | Identical to t1 | EOS | Generator + records (s) |
  |---|---|---|---|---|---|---|
  | P0′ 500 | 1 337 000 (=) | 3993 | 0 mismatch, 0 missing | 0 of 3993 | .root + tar | 510 + 58 (t1P0: 432 + 46) |
  | P0′ 501, `--no-shower-file` | | 4003 | | | tar only, marker returned | 456 + 53 (569 + 57) |
  | P1′ 500 | 807 000 (=) | 3993 | 0 mismatch, 0 missing | 0 of 3993 | .root + tar | 171 + 42 (176 + 50) |
  | P1′ 501, `--no-shower-file` | | 4003 | | | tar only, marker returned | 111 + 52 (133 + 35) |

  - Every record kind has the production's columns: no one-sided column in any of the 7 kinds.
  - tt rows equal the events, and the lheId ranges are those of the chunk.
- **The rest** (chunks 502–994, 493 jobs per card, `--no-shower-file`): submitted 2026-12-17 after the pilots;
  `eosquota -g lpcpfnano` 96.55% used, 12 TB free; proxy 47 h.
  - **Code snapshot.** The rest's `code.tgz` differs from the pilots' in `bvana/samples.py` and `bvana/ttreco.py`
    only: other work in the worktree edited them in between. Neither is imported by the records chain
    (`slim_records`, `eventRecords`, `make_variants`, `vpolio`, `lheTruth`, and `bvana` `polar`, `spin`, `frames`,
    `kinematics`; `bvana/__init__.py` is empty). So the records are those of the known-answer code.
- **Generator crashes.** 9 jobs had `vpolgen` exit with a signal several minutes into the chunk: 8 with 139
  (segfault) and one with 132. Seven were P0′ (chunks 518, 534, 590, 626, 629, and 933 twice) and two P1′ (553, 790).
  They ran on 7 distinct nodes (hold reasons in the `condor.log` files). Condor held them because the marker was
  missing.
  - The crashes are not deterministic in the seed. Chunks 518 (seed 1 338 800) and 933 (1 380 300) were rerun
    locally with the production seed and passed (`S2/crash/run518`, `run933`). The condor rerun of 518 is
    bit-identical to the local run in every column of every record kind (`S2/crash/compare_518.txt`; complex NaN
    compared as equal, which `kacompare.py` now does too).
  - t1P0 had none in 995 jobs. A worker-side cause is the working assumption [I].
  - Each crashed job was released once (`S2/resubmits.txt`) and passed, except 933, which crashed again on a second
    node. The user decided on 2026-12-17: "Release once more", conditional on a local rerun passing, with a merge
    without 933 if the third attempt failed. The local rerun passed, and the third attempt, with cmswn2250 and
    cmswn2201 excluded, succeeded.
- **Slow node.** The 15 jobs of chunks 926–944 sat on cmswn2250 for 76 min (median 10.5). The lead had them held and
  released once with that node excluded.
- **Complete.** Both samples have 495 of 495 chunks and 1 989 463 events each, with 0 generator failures (sums of the
  `vpolgen: wrote` lines of the jobs' `.out`). The tars on EOS are 7.64 GB (d2P0) and 7.04 GB (d2P1).
- **Merges** (`prod_shower/condor/merge_d2P{0,1}/`): 495 groups and 1 989 463 events each, kinds ak4, jets, lhe,
  pairs, top3, tt, variants, wide. They are in `vpolrecords/d2P{0,1}_*`, 14.41 GB together.
- **Reads** (`S2/condor/d2reads/`, `S2/results/R{1..4}/`; R5 in `S2/results/R5/`). All exit 0, 35–65 min, peak
  6.2 GB. Every d2 read pairs all 1 989 463 events of the half: the LHE map is permuted, 0 rows are dropped, and
  the 2 008 956 nominal-only events are those of chunks 0–499. R5 is the mirror of R0 on the half: P0 − P1 =
  +0.0145 ± 0.0044.

### 4.3 Result
Read with `S2/tools/d2read.py` (`S2/results/d2read.txt`, `d2read.json`). Re D, nominal set, chunks 500–994, σ from
the replica differences:

| Quantity | Value | Prediction A / B / C / chance |
|---|---|---|
| d_h = P1 − P0 | −0.0145 ± 0.0044 | (selected) |
| x1 = P1′ − P0′ | **−0.0036 ± 0.0047** | −0.0103 / 0 / 0 / 0 |
| x2 = P1′ − P1 | +0.0056 ± 0.0046 | +0.0021 / +0.0145 / 0 / +0.0073 |
| x3 = P0′ − P0 | −0.0053 ± 0.0044 | −0.0021 / 0 / −0.0145 / −0.0073 |
| ŝ = −(x2 + x3) | **−0.0003 ± 0.0047** | split / −0.0145 / +0.0145 / split |

- P1's response (R3–R5) gives the same values to 0.0001.
- **Q1 is open.** Δχ²₁ = −1.4. Δ = −0.0036, with 2σ interval [−0.0130, +0.0057]. x1 lies 1.4σ from d and 0.8σ from 0.
- **Q2, given Δ = 0: the split.** ln L is 5.02 for the split, 0.73 for B and 0.36 for C. The likelihood ratio is 73
  over B and 105 over C (2 Δln L = 8.6 and 9.3), above the threshold of 7.4, and at or near "strongly" (9).
  - The old samples' deviations are ê1 = −x2 = −0.0056 and ê0 = −x3 = +0.0053, each ± 0.0033: they are about equal
    and opposite.
  - Under A the prediction for ŝ is also the split, so Q2 does not separate A from chance.
- **Combined (the card's rule).** Q1 is open, so no hypothesis is named. B and C are disfavoured as the sole cause,
  given Δ = 0: the −0.0145 on this half is not one sample's fluctuation. Whether P0's weight block shifts Re D (A,
  Δ ≈ −0.010) or the two old samples fluctuated in opposite directions (chance) remains open. x1 bounds |Δ| at about
  0.013 (2σ).
- **No model failure.** |x1| = 0.8σ and |x1 − d| = 1.4σ. ŝ is 0.05σ from the split.
- **Other sets.** Every set that fits Re D has x1 between −0.0014 and −0.0064, and ŝ between −0.0014 and +0.0048
  (Q2 split or open). The truth sets move by at most −0.0029 in x1.
- **E2C n = 2 ρ₀₀ (the other surprise of 2.6).** The card predicted that it would return in x2 or x3 at half to all
  of d_h, i.e. |x| of +0.016 to +0.033 on this half.
  - Charged: x3 = +0.0480 ± 0.0117 and x2 = −0.0024 ± 0.0130, against d_h = +0.0329 ± 0.0123. That is C's pattern
    for this parameter: P0 is the outlier, ê0 = −0.048 (4.1σ). x3 lies above the predicted range, by 1.8σ from C's
    +0.0329 with the conditional σ (σ(x3)/√2 = 0.0083): P0′ also sits +0.015 above P1 (x3 − d_h). Within the
    prediction's pattern, not within its range.
  - All: x3 = +0.0186 ± 0.0102, x2 = −0.0085 ± 0.0093, which is in between.

**Validations.**
- 3 (independence): σ ratios 1.06, 1.05, 1.00; pass.
- 4 (injected Re D − 0.010 on d2P1): recovered −0.01000 ± 0.00003, and `plantControl` passes its rule (rms in the
  95% band, largest pull p > 0.01): 50 pulls, rms 1.16 (band 0.55–1.53), largest 1.91 (p 0.61). `d2read.py` applies
  that rule and fails when `plantControl` is missing. The planted defect (`--plant-as d2P1`, the unplanted sample read
  as planted) fails both the nominal check and `plantControl`, exit 1 (`S2/results/d2read_defect4.txt`).
- 5 (nulls of the new samples, Re D excluded, 78 pulls each; `S2/results/d2pulls.txt`, `S2/tools/d2pulls.py`; rule:
  rms in the 95% band and largest pull p > 0.01): **FAIL** for all three, on different criteria.
  - x1 fails both: rms 1.67 (band 0.56–1.54), largest 3.65 (p 0.007).
  - x3 fails on its largest pull only: rms 1.53 (band 0.56–1.54), largest 4.19 (p 0.001), the E2C n = 2 charged
    ρ₀₀. Without the E2C n = 2 sets: rms 1.41, largest 3.14 (p 0.04).
  - x2 fails on its rms only: 1.58 (band 0.56–1.53), largest 3.20 (p 0.04).
  - For comparison, d_h on the same half passes: rms 1.38, largest 2.91 (p 0.10).
  - The band is drawn from the replica correlation (62 estimator pulls are 6.6 effective ones), so the failures stand
    after the correlations are accounted for.
  - Where the excess is (rms by parameter):
    - in x1 and x2, Im ρ₊₋, at 2.4 and 2.3;
    - in x3, ρ₀₀, Im ρ₊₋ and Im D alike: 1.71, 1.71 and 1.85.
  - The largest single deviations by sample:
    - Nominal Im ρ₊₋: x1 +2.4σ and x2 +2.5σ, with d_h −1.4σ and x3 −1.4σ. P1′ is the high sample.
    - Truth-set Im ρ₊₋: x1 +3.2 to +3.4σ, x3 −2.5 to −3.1σ, x2 +1.9 to +2.1σ. P0′ is low and P1′ high.
    - Nominal ρ₀₀, the study's main parameter: x1 −2.1σ and x2 −2.0σ, with d_h and x3 at +0.6σ. P1′ is low.
    - Two-subjet ρ₀₀: x1 −3.65σ (x2 −2.2σ, x3 +1.9σ).
    - E2C n = 2 charged ρ₀₀: x3 +4.1σ (P0, above).
  - **Investigation, per-chunk calibration.** `nullByChunk.py` was run for each pair on the half, in 50 groups of 10
    chunks (`S2/results/null_x{1,2,3}/`; jobs `S2/jobs/nulls.txt`). It fits only the nominal set. The per-group rms
    of the pulls, against an expectation of 1 ± 0.10:

    | Pair | ρ₀₀ | Re ρ₊₋ | Im ρ₊₋ | Re D | Im D | P2 naive |
    |---|---|---|---|---|---|---|
    | x1 | 1.13 | 0.82 | 1.19 | 1.01 | 0.96 | 1.12 |
    | x2 | 1.09 | 0.89 | 1.01 | 1.11 | 0.94 | 1.21 |
    | x3 | 1.12 | 1.07 | 1.08 | 1.13 | 1.07 | 1.02 |

    The old pair on the same half gives 0.84–1.07 (step 1's `null_P1.json`, groups 50–99). The pairing check passes
    in all three, and N_eff/N is 0.975. This calibrates the nominal set's per-chunk σ to about 10–15%. It does not
    calibrate the other sets, where most failing pulls lie. The truth sets alone fail as a group: x1 has 16 pulls with
    rms 1.81 against a band of 0.38–1.66, and x3 has 1.93 (reviewer's `review_d2/bysets.py`).
  - **The per-group data show a shift that every group shares, not outlier groups** (`S2/tools/groupshift.py`,
    `S2/results/groupshift.txt`):

    | Null | Total pull | Inverse-variance mean of the 50 groups | Mean group pull | Largest group \|z\| |
    |---|---|---|---|---|
    | x2, nominal Im ρ₊₋ | +2.63σ | +2.48σ | +0.35 | 2.60 |
    | x1, nominal Im ρ₊₋ | +2.70σ | +1.79σ | +0.30 | 2.30 |
    | x2, nominal ρ₀₀ | −1.96σ | −1.96σ | −0.23 | 2.85 |

    - A heavy tail of the per-event or per-chunk noise would put the totals in one or two outlier groups. There are
      none (largest group |z| 2.3–2.85 among 50), so a heavy tail does not explain the totals.
    - A Gaussian fluctuation of a total, spread over G = 50 groups, gives the same picture: a mean group pull of
      z/√G = 0.37 for z = 2.63. So the per-group data do not separate chance from a coherent shift of a sample.
    - Nor does the per-group rms see such a total: it rises only to √(1 + z²/G), 1.09 for z = 3.
  - **This is an open surprise.** It is the second time that a reseed comparison of these samples shows several
    2.5–4σ totals while the nominal set's per-chunk calibration passes (step 1: Re D and E2C n = 2). The candidates,
    with the test that would settle each (none run; each is the lead's decision):
    - *Chance.* x1, x2 and x3 share samples, so the failures reduce to about three sample deviations: P1′ (nominal
      Im ρ₊₋ and ρ₀₀), P0′ (truth-set Im ρ₊₋) and P0 (E2C n = 2). Settled only by a further independent reseed of the
      same cards (P0″, P1″; about 110 CPU-h at half size, as D2). Under chance those deviations do not return in P0″ − P0′
      and P1″ − P1′.
    - *σ underestimated in the non-nominal sets.* `nullByChunk`'s per-group null on those sets (it needs a set
      option, a small library change; [I] about 1 CPU-h, from the 0.2 of the nominal set). A per-group rms near
      the failing 1.5–1.7 would confirm it; rms near 1 together with the shared shift excludes it.
    - *Generator output that depends on the node.* 9 crashes in 990 jobs did not repeat with the same seed, against 0
      in t1P0's 995 jobs with the same binaries. Node independence was checked bit by bit on one chunk only (518).
      The test: rerun about 10 chunks of P1′ with their production seeds on other nodes, including chunks first
      run on the crash nodes, and compare their records bit by bit (about 0.5 CPU-h). Any difference confirms it.
- **Robustness of the result.** Q1 and Q2 use only the nominal Re D, whose σ is calibrated per chunk: per-group rms
  1.01 (x1), 1.11 (x2) and 1.13 (x3), each ± 0.10, so its σ scale is ≲ 1.3 at 2σ. Q2's likelihood ratios with σ
  scaled (`S2/tools/q2scale.py`, `S2/results/q2scale.txt`):
  - at 1.3, 11.0 over B and 13.7 over C (split);
  - at 1.40, 7.5 and 9.1 (at the threshold);
  - at 1.5, 5.6 and 6.5, and at 1.67, 3.7 and 4.3 (open).

  So Q2 prefers the split for σ scales up to 1.4, which covers the calibrated range. At the scale the failing nulls
  would imply (1.5–1.7), Q2 would be open. Q1 stays open at any scale ≥ 1.
- **D1's FSR conversion, measured on the nominal set after D2 (§3, D1 result).**
  - Prediction: between −0.003 and −0.022, from the selection dependence. Result: Re D −0.0219 ± 0.0020 for
    `fsrdefhi`.
  - Three known answers pass in the same run (`window` reproduced exactly, the nominal set's jets and its P1 − P0
    reproduced to every digit), and the planted defect fails.
  - So D1's bound on a scale-like A is 0.0028–0.0039 in Re D, a third of the −0.010. [I] From D1 alone, an A of the
    full −0.010 would not be scale-like; D2's x1 is consistent with a scale-like A within that bound.
  - Cost 0.57 CPU-h on condor, outside the D2 budget, with the lead's approval of up to 1 CPU-h.
- **Cost.**
  - Batch about 111 h, at the card's estimate of 110 and about 10% above the approved budget of about 100 CPU-h:
    - production 104.7 h, from the `TIMING` lines of the 990 completed jobs (wall time; single-core jobs):
      - d2P0: generator 69.6 h and records 8.9 h;
      - d2P1: generator 18.9 h and records 7.3 h;
    - merges 0.6, reads R0 1.4, R5 0.7, R1–R4 2.9, nulls 0.2 (CPU from complete `condor.log` files).

    The 9 crashed runs and the 15 jobs stopped on cmswn2250 are not included. The production `condor.log` files are
    incomplete: d2P0 has 486 submits and 325 terminations, d2P1 495 and 288, against 495 completed jobs each. An
    earlier figure of 58.3 CPU-h summed those logs and undercounted by about a third.
  - EOS: 29.1 GB in `/store/group/lpcpfnano/srothman/boostedV`: tars 7.64 + 7.04 GB, merged records 14.41 GB, two
    pilot shower files 0.054 GB (`d2P0_500_0.root` 32.7 MB, `d2P1_500_0.root` 21.3 MB).
  - Local runs: 518, 933 and the known-answer run, each 4–15 min.
