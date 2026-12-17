# WP3: the open studies of objective 2 (method cards)

Sub-agent wp3, 2026-12-16. Plan: `planning/Vpol_tt_semi_plan.md` WP3, WP3a; inputs: the boosted step-1 read
(`planning/shower_production/step1_read.md`) and the tier-1 records (4M per sample: boosted t1P0–P8, t1H0, t1H1, t1H0r;
resolved t1rP0–P8, t1rH0, t1rH1; t1E1, t1E3). Status: **A, B, C1–C3, D and E run and read** (results below each card; C4 not run: its card is to be rewritten after C1, C2) (costs in Budget). Design
check: `reviews/20261216-wp3-design.md`, all items closed. Results are written below each card. Outputs: `S = /uscms_data/d3/srothman/vpolgen/scratch_claude/wp3/`, result files
JSON with their inputs (samples, selection, code version), written with `anResults.writeResult` (meta: script,
samples, quickStride), so that the note's report steps can turn them into generated macros.

## Contents
- [Order and dependencies](#order-and-dependencies)
- [Conventions shared by every study](#conventions-shared-by-every-study)
- [A. The resolved tier 1: error scale and shifts](#a-the-resolved-tier-1-error-scale-and-shifts)
- [B. Information against the in-jet bound](#b-information-against-the-in-jet-bound)
- [C. Calibration with the leptonic W and against the known top decay](#c-calibration-with-the-leptonic-w-and-against-the-known-top-decay)
- [D. Charge flow](#d-charge-flow)
- [E. Binning in m(tt̄), W momentum, rapidity and topology](#e-binning-in-mtt-w-momentum-rapidity-and-topology)
- [Budget](#budget)

## Order and dependencies
| Study | Needs | Needed by | When |
|---|---|---|---|
| A resolved read | records only | C3, D (resolved sets), E, the size of a resolved step 2 | first |
| B in-jet bound | records only | the efficiencies quoted by A, D, E | in parallel with A (cheap) |
| C1, C2 calibration at the hard process | LHE records only | C4 | in parallel with A (cheap) |
| C3 top-frame consistency test (re-scoped: not a calibration) | A's candidates, a top reconstruction, C1's per-bin reference | — | after A; scope change told to the lead first |
| D charge flow | A; D2 the transfer-form response (item 4 of the review) | E | after A, asked for with its cost |
| C4 calibration closure | C1, C2 | WP5 | card rewritten after C1, C2 |
| E binning | A, B, D machinery with bin options | WP5, the note | last |

A is first because it defines the resolved estimators and selection, and because no estimator has been benchmarked
in the resolved category (production plan 4.7): its error scale decides what a resolved step 2 would cost. B, C1 and
C2 need no shower and run beside it.

## Conventions shared by every study
- **Fiducial W and bins**: the hard-process W has |η| < 2.4 in A, C1 and E (as the boosted read); bins in rapidity
  are in |y|.
- **Truth**: the hard-process (LHE) W and fermion, joined exactly to the shower event (`lheTruth.join`), in the lab
  helicity frame (`spin.helicityAnglesP4`), as `records.loadHP`. Top frame: z = the W direction in the rest frame of
  its top (`helicityAnglesP4(..., frame=top)`), used only for parameters that do not depend on the azimuth convention
  (ρ₀₀, Δ) unless stated.
- **Weights**: σ L w_LHE / Σ w_LHE per 100 fb⁻¹ (`records.weights`).
- **Shifts**: `records.shiftWithError`, ids = the nominal's LHE row (`lheMap`), `nIds` = the LHE record length,
  seed 23, 200 replicas, response resampled; events present in one sample only dropped from both
  (`showerio.commonEvents`). Pythia variations quoted against P0 and P1 (the open P1 − P0 Re D question,
  `step1_read.md` 2.6). Herwig only as estimator shifts against the hard-process ρ, never against a level-(ii) truth
  (`step1_read.md` 2.5).
- **Decision rules** (as `step1_read.md` 1.2): nulls by `pairBenchmark.pullControl`; a named prediction missed by
  2–3σ is a surprise, investigated before anything is built on it; rows without a prediction quoted as shift ± σ and
  |shift| + 2σ.

## A. The resolved tier 1: error scale and shifts
- *Definition.*
  - **Selection** (generator level, one candidate per event): the truth lepton as `records.genSelection` (μ pT > 27,
    |η| < 2.4; e pT > 33, |η| < 2.5 outside the gap); AK4 jets (records `ak4`) with pT > 30 GeV, |η| < 2.5 and
    ΔR > 0.4 from the truth lepton; b tag = a B hadron within ΔR 0.4 (`nB > 0`); at least one b-tagged jet; the W
    candidate = the pair of non-b-tagged jets with mass closest to 80.4 GeV, within 60–100 GeV (the round-4 rule of
    `make_categories.candidates`, plus the lepton cleaning: whether the generator's AK4 jets contain the lepton is
    checked first). No match to the quarks is required (wrong pairs are part of the response); the fraction with both
    jets within ΔR 0.4 of the two LHE quarks is reported. Hard-process W: |η| < 2.4. Not exclusive with the boosted
    categories here (exclusivity is E and WP4).
  - **Bins** of the LHE pT(W_had): [0, 100), [100, 200), [200, 450) GeV and all below 450 GeV.
  - **Estimator sets** (even; the five even parameters free, the odd ones fixed at r_gen): R2, the dijet decay
    angles (`polar.subjetEstimators(p₁, p₂)`): the resolved analogue of declustering; R1, `polar.jetEstimators` of the
    two jets as particles in the finite-boost form, which for massless jets is R2 up to the alignment term
    (cos 2φ* against sin²θ* cos 2φ*): a near-duplicate kept for continuity with round 4, not the analogue of the
    boosted energy flow (the AK4 records carry no constituents), so its shifts are not compared with the boosted
    one-point sets; the truth set (hard-process harmonics, `pairBenchmark.truthSets`) and the raw truth row T_hp. The
    charge-tagged odd estimators of the two jets (jet charge `q05`) are computed and stored for D.
  - **r_gen** per bin: the production ρ of the hadronic W in the bin from all events of t1rP0's LHE record, the two
    charges averaged (as `records.halves`).
  - **Quantities**: per bin and set, σ per 100 fb⁻¹ (`records.projectedSigma`); the paired shifts v − P0 and v − P1
    for v ∈ {P1 … P8, H0, H1}; and, on the same P0 events (fully paired), the P0 shower weights `fsrdefhi` (μ_R × ½),
    `fsrdeflo` (× 2), `isrdefhi`, `isrdeflo` (tt record `PSWeight`), each with N_eff/N.
- *Prediction.*
  - First version (failed, kept for the record): σ ≈ 0.009 per 100 fb⁻¹ from round 4. Round 4's 0.0134 and 0.0128 are
    `hypot(data, template)` (`make_resolved.py:93-94`), 85–86% of σ² from its template term; `projectedSigma` is the
    data term alone. The quick run measured 0.0033 (below).
  - σ (data term) per 100 fb⁻¹, R1 or R2, 100–200 GeV, both charges: 0.0035 ± 30% (round 4's data term, 0.0050 per
    charge in 100–180 GeV, combined).
  - σ of a paired shift at 4M: [I] f × σ₁₀₀ × √(100 fb⁻¹ / L_MC), L_MC = 4.012M / 161.5 pb = 24.8 fb⁻¹, f = 1.15 from the
    boosted read and plausibly 0.8–1.5 here (wrong pairs and window migration change how well two showers of the same
    event agree): 0.008 (0.0055–0.0105) in 100–200 GeV. N for σ = 0.0025: 42M inclusive LHE events (20–75M); 30.0% of
    the inclusive LHE weight has 100 ≤ pT(W_had) < 200 GeV (measured, t1rP0), so a generator filter on that window
    would need 12.6M (6–23M) passing events. Below 100 GeV and above 200 GeV: from the quick run's σ the same way.
  - Shifts, R1 and R2, from round 4 (180–250 GeV, exclusive selection; there is no round-4 shift below 180 GeV), for
    both [100, 200) and [200, 450), ± 50% (binning ± 30%, the non-exclusive selection the rest): FSR μ_R × ½ +0.035
    (W⁺) and +0.044 (W⁻), μ_R × 2 −0.023 (W⁺) and −0.014 (W⁻): [I] signs flipped against round 4, which fitted the
    nominal with the FSR-weighted response while A fits the weighted events with the nominal one; both charges
    combined about +0.04 and −0.02. P5 (CR2) +0.008 ± 0.003 (W⁺), +0.009 ± 0.006 (W⁻). P1 − P0: 0. Everything else
    unknown (the round-4 Herwig +0.10 came from the faulty converter and is not a prediction).
- *Validation.*
  - Library tests (`analysis/tests/test_resolved.py`): (a) two massless partons as the two jets, drawn (θ*, φ*) at
    W pT 20–400 GeV: R2 returns the decay angles to rounding and R1 its two-body finite-boost values; planted defects:
    the azimuth sign, the pair boost dropped; the jets swapped with their charges kept must leave the even estimators
    and flip the odd ones, and swapped together with their charges must leave all (`test_swaps`). (b) A hand-built event table: the chosen pair (closest mass, b-tagged jets excluded, lepton
    cleaning, window), the event alignment of the jets; planted defects: a b-tagged jet allowed in the pair; the jet
    rows joined to the events offset by one.
  - Injected truth at 4M on P1 against P0 (`pairBenchmark.plantWeights`, ρ₀₀, Re ρ₊₋, Re D + 0.02, mode `hp`),
    recovered by every set in every bin (`plantControl`); the defects `permuted` and `phi90` must fail (quick mode).
  - P0 against P0: 0 with σ 0; `checkPairing` inside `shiftWithError`.
  - No-information control: R2 with φ randomised gives no Re ρ₊₋ information (run: *Result*, *Validation*).
  - The null P1 − P0 by `pullControl` over sets, bins and parameters.
- *Reuse.* `records` (weights, readNpz, shiftWithError, lheMap, truthEven, pairedPull), `lheTruth.join`,
  `pairBenchmark` (pullControl, plantControl, plantWeights, worstShifts, truthSets), `polar.jetEstimators`,
  `polar.subjetEstimators`, `polar.labCoordinates`. New: `analysis/studies/vpol/resolved.py` (candidates and
  estimators; the round-4 `make_categories.resolvedEstimators` belongs there, whether the note script imports it is
  wp0-library's call) and the script `resolvedRead.py` (bins as options, so that E reuses it).
- *Cost.* Local quick mode (1/10 of the events) for the known-answer run. Condor, measured from the quick run (2116
  CPU-s for 14 variations at 1/10 of the events and 50 replicas, i.e. about 150 s per variation): about 1.7 h per
  variation at 4M and 200 replicas. **Decision (route, mine): 100 replicas** (σ of a shift known to ±7%; the null bands
  of `pullControl` come from the replicas themselves), one job per variation and per P0 weight, and the hp plant at 4M
  in one job (the defect modes were run in quick mode, below): 10 + 4 + 1 jobs of about 0.85 h (plant 2.5 h), about
  15 core-h. Memory from the pilot. Outputs below 0.2 GB on NFS.
- *Known-answer run* (2026-12-16, local, `VPOL_QUICK=1`, t1rP0 against t1rP1, 50 replicas,
  `S/quick/q_P1plant.{log,json}`; 99 967 candidates, i.e. about 1.0M at 4M, 23% of the events):
  - σ per 100 fb⁻¹ (data term), both charges, ρ₀₀ / Re ρ₊₋ / Re D: R1 100–200 GeV 0.0033 / 0.0014 / 0.0033 (prediction
    0.0035 ± 30%: met); 0–100 0.0046 / 0.0024 / 0.0051; 200–450 0.0057 / 0.0026 / 0.0047; all 0.0025 / 0.0011 /
    0.0024. R2 within 3% of R1 except 200–450 GeV (ρ₀₀ 0.0049). Candidates matched to both quarks of the shower record: 0.61, 0.80, 0.86 (to the LHE quarks 0.50, 0.69, 0.79)
    (0–100, 100–200, 200–450 GeV).
  - Paired σ of the P1 − P0 shift, R1, 100–200 GeV: 0.031 at 1/10, so about 0.0097 at 4M (prediction 0.008,
    0.0055–0.0105: inside); all: 0.0205, so about 0.0065.
  - Null P1 − P0: 40 pulls, rms 0.64 (null band 0.60–1.46), largest 1.36 (p 0.95): pass.
  - Plants +0.02 (hp) recovered 0.0196–0.0205 (ρ₀₀), 0.0200–0.0203 (Re ρ₊₋), 0.0198–0.0202 (Re D), pull rms 0.78–1.06:
    pass. Defects: `permuted` fails for all three (pull rms 42–63); `phi90` fails for Re ρ₊₋ and Re D (rms 50–66)
    and only mildly for ρ₀₀ (recovered 0.0202–0.0209, rms 1.65 against the band's 1.43, largest pull 4.8): the ρ₀₀
    plant weight depends on φ only through r_gen's off-diagonal elements.
  - **Surprise, R1 under FSR** (to be confirmed at 4M before anything is built on it): μ_R × ½ shifts R1's ρ₀₀ by
    −0.076 ± 0.015 (100–200 GeV) and −0.119 ± 0.024 (200–450), against the prediction +0.035–0.044 (± 50%); R2 gives
    +0.017 ± 0.015 and +0.006 ± 0.020 (inside the prediction's range or 1–2σ from it). The convention is not the
    cause: the round-4 convention (the nominal fitted with the weighted response) gives the opposite sign of ours
    on the same events within 10% (e.g. R1 100–200: +0.081 against −0.076), which confirms the sign flip of the
    prediction. The estimator form is: the round-4 form (the small-angle keys of the same `jetEstimators` call) gives
    +0.014 (100–200) and −0.013 (200–450), like R2. [I] The finite-boost form's dependence on the pair's mass and β
    (`mOverE`, `beta`), which FSR moves, makes R1 radiation-sensitive; for massive jets R1 is not a near-duplicate of
    R2 (review item 12 assumed massless jets).
  - ISR weights move the truth: the truth set shifts by −0.0175 ± 0.0019 (100–200 GeV, ISR μ × ½), because the
    weights change the mix of LHE events within a bin; for the weights the estimator effect is the shift minus the
    truth set's shift on the same events (R1: +0.004, R2: +0.010 in 100–200 GeV).
- *Result* (condor, t1rP0 at 4M against every tier-1 resolved sample and the four P0 weights, 100 replicas; 15 jobs,
  3.4 CPU-h, at most 5.5 GB; `vpolresults/result_wp3_resolved.json`, written by `resolvedSummary.py` from
  `S/condor/apilot/a_P1.json` and `S/condor/arest/*.json`). Candidates 443k, 389k, 95k, 927k (0–100, 100–200,
  200–450, all), matched to both shower-record quarks 0.61, 0.80, 0.86 (LHE quarks 0.50, 0.69, 0.79); 1.78M, 1.56M, 0.38M candidates per 100 fb⁻¹.
  - **Validation**: the null P1 − P0 over 40 pulls (sets × bins × parameters): rms 1.03 (null 95% band 0.62–1.42),
    largest 2.08 (p 0.52): pass. Injected +0.02 (hp) on P1: ρ₀₀ rms 1.09, Re ρ₊₋ 1.17, Re D 1.03 (bands about
    0.62–1.43), largest p ≥ 0.30: recovered in every set and bin. No-information control (run after review item 8;
    first in quick mode, then at 4M as `resolvedRead.py --phi-random`, t1rP0): R2 with the
    azimuth of every candidate turned by a uniform ψ (e^{iφ} → e^{i(φ+ψ)}) leaves Re ρ₊₋, Im ρ₊₋, Re D and Im D
    unconstrained (σ = inf: the debiased information does not exceed its template noise) in every bin, while ρ₀₀
    keeps its information (σ 0.0030 at 100–200 GeV against 0.0033 unturned: with the φ parameters unconstrained,
    `precisionFromInformation` quotes ρ₀₀ with them fixed): pass. Planted defect, ψ within ±0.1: σ within 1% of the
    unturned values in every bin (e.g. Re ρ₊₋ 0.0014 at 100–200 GeV), so the control sees information that is there.
    At 4M (`resolvedRead.py --phi-random`, `resolved.turnAzimuth`; `result_wp3_noinfo.json`, rows with
    `control: noInformation`): the same in 100–200, 200–450 GeV and inclusive (ρ₀₀ 0.0030 / 0.0047 / 0.0022 against
    0.0033 / 0.0049 / 0.0024 unturned; the four azimuthal parameters inf); the defect within 2% of unturned
    everywhere. At 0–100 GeV Re D comes out finite but 0.34 (70 × its unturned 0.0052: no information) and ρ₀₀
    0.11 instead of 0.0047. Investigated (wp3d, review `20261216-wp3-charge-binning.md` item 1; the Jacobian at
    r_gen, its 100 replicas, the data covariance and the Jacobians of two LHE-id halves dumped per cell,
    `S4/condor/diag/`, read in `S4/results/`, S4 = `/uscms_data/d3/srothman/vpolgen/scratch_claude/wp3d/`):
    - the correlation of Re D with ρ₀₀ is real, not noise: with the azimuth turned, the Re D column of the Jacobian
      is nearly parallel to ρ₀₀'s (through the acceptance, which depends on φ), so the raw information of the five
      parameters, which noise can only enlarge, already gives σ(ρ₀₀) 0.17 / 0.66 / 0.14 / 0.50 (0–100, 100–200,
      200–450 GeV, all) with all five free, in every bin;
    - Re D's own information (with ρ₀₀ free) is at the template-noise level in every bin: the noise-whitened
      eigenvalue of the debiased information along it is 1.9, 0.25, 0.22, 0.96, against the rule's threshold 1;
      replacing the four azimuthal columns by template noise (replica deviations), the rule declares at least one
      of them constrained in 27%, 15%, 13%, 10% of 100 realisations (`ana_null3_phirand.txt`). One cell in four is
      what the rule gives by noise alone; it is the rule's false-information rate for four uninformed parameters
      at this structure, not an error of the implementation;
    - 100 replicas instead of 20 change nothing (ρ₀₀ 0.110, Re D 0.342).
    So the control passes in three bins of four and fails in one at the rule's noise rate; the four-parameter
    (not per-parameter) rate is what a no-information control with four parameters must be judged against.
  - **σ per 100 fb⁻¹** (data term; template term of the 4M sample in brackets), R2, ρ₀₀ / Re ρ₊₋ / Re D: 0–100 GeV
    0.0047 / 0.0023 / 0.0052 (0.0076 / 0.0036 / 0.0108); 100–200 0.0033 / 0.0014 / 0.0033 (0.0086 / 0.0029 /
    0.0046); 200–450 0.0049 / 0.0025 / 0.0045 (0.0104 / 0.0046 / 0.0085); all 0.0024 / 0.0010 / 0.0024 (0.0054 /
    0.0023 / 0.0053). R1 within 5% of R2 except 200–450 GeV ρ₀₀ (0.0058). Prediction 0.0035 ± 30% (100–200): met.
    The template term of 4M (24.8 fb⁻¹) is 1.4–2.6 times the data term (R2 over bins and parameters, mean 2.0;
    R1 1.4–2.8; `sigmaTemplate / sigma` of the rows of `result_wp3_resolved.json`), as
    expected if the template term at the MC's luminosity equals the data term at the same luminosity: √(100 / 24.8)
    = 2.0, each ratio known to about ±16% (1/√(2 × 19), the relative error of a σ from 20 replicas). So the response needs MC samples well above the data's
    luminosity (equal luminosities give √2 on the data term).
  - **Paired σ** of a shift at 4M, R2 ρ₀₀: 0.013, 0.008, 0.009, 0.006 (bins as above). Prediction 0.008 (0.0055–0.0105)
    in 100–200 GeV: met. N for σ = 0.0025 in 100–200 GeV: 4.0M × (0.0080 / 0.0025)² = 41M LHE events (prediction 42M).
  - **Shifts of ρ₀₀ against P0**, R2 (paired σ 0.008–0.013 for the samples; weights below), 100–200 / 200–450 GeV:
    P2 (b recoil, CMS default) +0.012 / −0.006; P3 +0.007 / −0.005; P4 (CR1) +0.006 / −0.009; P5 (CR2) +0.007 /
    −0.012 (prediction +0.008 ± 0.003 for both bins: met at 100–200 GeV; at 200–450 GeV 2.1σ off, a surprise,
    investigated: split as for P6 below (`minusTruthSet` of `result_wp3_resolved_v2.json`, which adds the
    estimator part of every sample to `result_wp3_resolved.json`, all else equal), the selection part is −0.009 ±
    0.007 and the estimator part −0.002 ± 0.008,
    1.2σ from the prediction, which is an estimator-level number (round 4's boosted read); the deviation is the
    selection part, itself 1.4σ, not established); P6 (early resonance decays) −0.002 / −0.009; P7, P8 (CP5 up, down)
    +0.011 / −0.007 and +0.010 / −0.006; H0 +0.008 / +0.015; **H1 (dipole) −0.006 / +0.050 ± 0.010**. In these two
    bins every Pythia variation, P6 included, is within 1.6σ of zero in R2's ρ₀₀ (largest P2 at 100–200 GeV,
    +0.012 ± 0.008). **Not so outside them** (corrected after review
    item 4 of `reviews/20261216-wp3-results.md`; 0–100 GeV / inclusive): **P6 ρ₀₀ −0.037 ± 0.013 (2.9σ) / −0.015 ±
    0.006 (2.6σ)**, Re D −0.044 ± 0.013 (3.3σ) / −0.013 ± 0.006 (2.1σ); P5 Re ρ₊₋ inclusive +0.006 ± 0.002 (2.8σ).
    Against P1 (the conventions' second reference; it carries P1's own offset, the open P1 − P0 question) P6 ρ₀₀ is
    −0.050 ± 0.013 (4.0σ) / −0.024 ± 0.006 (4.2σ), and at 200–450 GeV P6 and P8 Re ρ₊₋ are −0.013 ± 0.004 (3.1σ,
    3.0σ). P6 had no prediction here; it is the one setting in which colour reconnection reaches the W decay products
    (production plan, P6 row), and it is also the largest Pythia shift of the boosted read (+0.013 ± 0.004,
    `step1_read.md`), so it is a measured model shift, quoted as such and not a null. Split into the selection part
    (the truth set's shift) and the estimator part (R2 minus the truth set, σ from the replica differences), ρ₀₀:
    0–100 GeV −0.002 and −0.035 ± 0.012; 100–200 −0.008 and +0.006 ± 0.007; 200–450 −0.012 and +0.003 ± 0.008;
    inclusive −0.006 and −0.009 ± 0.005. The hard-process truth of the selected rows moves too (T_hp inclusive
    −0.0035 ± 0.0012): P6 changes which events pass (the mjj window) as well as the estimators. The estimator part
    is concentrated at 0–100 GeV. H1 at 200–450 GeV is a 5σ shift. In 0–100 GeV R2 shifts are large for Herwig: H0
    −0.079 ± 0.013, H1 −0.116 ± 0.012; the truth set moves there too (H0 −0.032 ± 0.003, H1 +0.024 ± 0.003), so the
    selected population changes as well.
  - **Matched candidates** (review items 4 and 7: are the 0–100 GeV shifts wrong pairs?). `resolvedRead.py
    --matched lhe`: every sample restricted to the candidates whose two jets lie within ΔR 0.4 of the two LHE quarks
    (common to all samples), with the truth row measuring the change of which candidates pass
    (`result_wp3_matched_lhe_v2.json`; fractions before the restriction in `bins.matchedOf`). A first test matched
    to each sample's shower-record quarks (`--matched shower`, `result_wp3_matched.json`), which is not a common
    reference: the shower-record W daughters lie farther from the LHE quarks in Herwig (beyond ΔR 0.4 in 37% (H0)
    and 46% (H1) of events, 21% in P0 and P6; quick check), and on those matched candidates the truth set moved by
    up to −0.26 (H0, 0–100 GeV). Its numbers (the first replies to items 4 and 7) are withdrawn.
    Fractions matched to the LHE quarks, 0–100 / 100–200 / 200–450 GeV: P0 0.503 / 0.694 / 0.788, P6 0.506 / 0.694
    / 0.784, H0 0.422 / 0.606 / 0.752, H1 0.345 / 0.582 / 0.709. R2 ρ₀₀ on LHE-matched candidates, shift = selection
    part (truth set) + estimator part (± replica differences):

    | | 0–100 GeV | 100–200 GeV | 200–450 GeV | inclusive |
    |---|---|---|---|---|
    | P6 | −0.052 = −0.049 − 0.003 ± 0.005 | +0.001 = −0.018 + 0.020 ± 0.004 | −0.008 = −0.013 + 0.005 ± 0.005 | −0.019 = −0.031 + 0.012 ± 0.003 |
    | H0 | −0.085 = −0.084 − 0.001 ± 0.006 | +0.012 = +0.024 − 0.012 ± 0.005 | +0.015 = +0.061 − 0.046 ± 0.005 | −0.042 = −0.029 − 0.013 ± 0.003 |
    | H1 | −0.067 = −0.024 − 0.043 ± 0.006 | +0.033 = +0.052 − 0.019 ± 0.005 | +0.057 = +0.091 − 0.033 ± 0.005 | −0.028 = +0.013 − 0.042 ± 0.003 |

    Read. At 0–100 GeV, P6 and H0 leave the response of correctly paired candidates unchanged (estimator parts
    −0.003 ± 0.005, −0.001 ± 0.006) and change, depending on the decay angle, which candidates are correctly paired
    (selection parts −0.049, −0.084; P6 with the same matched fraction as P0, H0 with fewer). On all candidates the
    selection part was small and the estimator part large (P6 −0.002 and −0.035): the angle-dependent change of
    which candidates are correctly paired reaches R2 through the wrongly paired ones. So the 0–100 GeV shifts of P6
    and H0 are pairing effects; H1's is not only that (estimator part −0.043 ± 0.006 on correct pairs). Above
    100 GeV Herwig changes the response of correctly paired candidates (H0 −0.046, H1 −0.033 at 200–450 GeV) and
    P6 by +0.020 ± 0.004 at 100–200 GeV. A matched-only shift is not additive over subsets, so the all-candidate
    shift is not split into matched and unmatched parts.
  - **FSR weights**, R2 ρ₀₀, 100–200 / 200–450 GeV: μ_R × ½ +0.021 ± 0.005 / +0.011 ± 0.007 (prediction +0.035–0.044
    ± 50%: inside in 100–200, 1.0σ below the range in 200–450); × 2 −0.010 ± 0.002 / −0.004 ± 0.003 (prediction
    −0.014 to −0.023 ± 50%: inside / 1.1σ outside). Estimator part (shift minus truth-set shift): +0.024 ± 0.004, −0.015 ±
    0.002 (100–200).
  - **The R1 FSR surprise is confirmed at 4M**: R1 ρ₀₀ under μ_R × ½ is −0.043 ± 0.006, −0.068 ± 0.005, −0.110 ±
    0.008 (0–100, 100–200, 200–450 GeV), against the predicted +0.04 (quick: −0.076 ± 0.015, −0.119 ± 0.024); × 2
    gives +0.027, +0.044, +0.073. R1 also moves under H0 (+0.198 ± 0.010 at 100–200 GeV, R2 +0.008) and P5 (−0.041
    ± 0.008, R2 +0.007). [I] The cause is the finite-boost form's use of the pair mass and β, which FSR and the
    shower change; the test that settles it: R1 with massless jets must equal R2 up to the alignment term and lose
    the FSR dependence. **R1 is not a usable resolved estimator; R2 is.**
  - **ISR weights** move the truth set (ρ₀₀ −0.019 ± 0.001 at 100–200 GeV, μ × ½): the weights change the mix of LHE
    events. The estimator part, R2: +0.009 ± 0.001 (× ½) and −0.007 ± 0.001 (× 2) at 100–200 GeV; +0.011, −0.008 at
    200–450 GeV.
  - **Check of the R1 cause** (wp3b, prediction written before the run). Two new sets on the same candidates (pair
    chosen with the massive jets as before): R1m, R1 of the two jets made massless (pT, η, φ kept), with the pair mass
    and β of the massless jets; R2m, R2 of the same massless jets. Prediction if the cause is the jet masses: (i)
    event by event, R1m's P2x, Dx, sDx equal R2m's P2, D, sD to rounding (|Δ| < 10⁻⁶; the alignment term differs:
    cos 2φ* against sin²θ* cos 2φ*); (ii) R1m's ρ₀₀ shifts equal R2m's within their paired σ, and R2m's equal R2's
    within about 0.01: under μ_R × ½ +0.021 ± 0.005 / +0.011 ± 0.007 (100–200 / 200–450 GeV, R2), not R1's
    −0.068 / −0.110; under P5 near R2's +0.007 / −0.012, not R1's −0.041 / −0.044; under H0 near R2's +0.008 /
    +0.015, not R1's +0.198 / +0.117. If R1m moves like R1, the inferred cause is wrong. Jobs: t1rP0 with the
    weights fsrdefhi, fsrdeflo, and against t1rP5, t1rH0 (100 replicas, the seeds of A).
  - *Result, part 1* (wp3b; quick `S3/quick/r1m_identity.log`, `q_r1m.{log,json}`; condor pilot, 4M, 100 replicas,
    27 CPU-min, 7.7 GB: `S3/condor/apilot/r1m_fsr/r1m_fsr.json`). (i) Event by event R1m's P2x, Dx, sDx equal R2m's
    to 4 × 10⁻¹³, and R1m's cos2phi equals cos 2φ* of R2m to 3 × 10⁻¹⁴: met. (ii) ρ₀₀ shifts, 0–100 / 100–200 /
    200–450 GeV / inclusive:

    | | R1 | R2 | R1m | R2m | R1m − R2m | R2m − R2 |
    |---|---|---|---|---|---|---|
    | μ_R × ½ | −0.043 / −0.068 / −0.110 / −0.070 | +0.025 / +0.021 / +0.011 / +0.019 | +0.024 / +0.016 / −0.008 / +0.012 | +0.024 / +0.016 / −0.007 / +0.012 | ≤ 0.0003 ± 0.0001 | −0.002 / −0.005 / −0.018 / −0.007 (± 0.0005–0.0017) |
    | μ_R × 2 | +0.027 / +0.044 / +0.073 / +0.045 | −0.011 / −0.010 / −0.004 / −0.008 | −0.010 / −0.006 / +0.008 / −0.003 | −0.010 / −0.006 / +0.008 / −0.003 | ≤ 0.0002 | +0.001 / +0.004 / +0.012 / +0.005 |

    (σ of each shift 0.004–0.008 (× ½) and 0.002–0.004 (× 2).) **The inferred cause is confirmed**: with massless jets
    R1 equals R2 to 0.0003 in every shift and its FSR dependence is that of R2; the alignment term does not matter.
    The jet masses are what make R1 radiation-sensitive. Prediction (ii)'s second half (R2m within about 0.01 of R2)
    holds below 200 GeV and fails at 200–450 GeV under μ_R × ½ (−0.018 ± 0.002): there the jet masses also move R2's
    own decay angles by a resolved amount, which the prediction did not name; the difference is larger than R2's own
    shift there (+0.011 ± 0.007) and R2m's shift has the other sign, so massless jets do not make R2 less
    FSR-sensitive, they change it.
  - *Result, part 2* (P5 and H0, 4M; all four runs in `result_wp3_massless.json`, `differences` R1m:R2m, R2m:R2,
    R1:R2 with replica errors). ρ₀₀, 0–100 / 100–200 / 200–450 GeV / inclusive: P5 R1 −0.021 / −0.041 / −0.044 /
    −0.034, R2 +0.018 / +0.007 / −0.012 / +0.007, R1m +0.021 / +0.011 / −0.004 / +0.011; H0 R1 +0.105 / +0.198 /
    +0.117 / +0.144 (± 0.007–0.014), R2 −0.079 / +0.008 / +0.015 / −0.026, R1m −0.084 / +0.006 / +0.014 / −0.028.
    R1m − R2m ≤ 0.0002 everywhere except H0 at 0–100 GeV (−0.0011 ± 0.0002). **Met**: with massless jets R1 is R2
    for every shower change; R1's large P5 and H0 shifts (H0 +0.14 inclusive) are the jet masses. R2m − R2 is
    +0.003 to +0.008 (P5) and −0.001 to −0.004 (H0): small except FSR at 200–450 GeV (above).
  - **Re ρ₊₋ and Re D**, R2: against P0, P5 Re ρ₊₋ at 100–200 GeV is +0.006 ± 0.003 (2.2σ) and the Pythia Re D at
    200–450 GeV are all negative (−0.007 to −0.019, up to 2.0σ for P3); against P1 these two are within
    1.6σ (P5 Re ρ₊₋ +0.001 ± 0.003, P3 Re D −0.010 ± 0.009). The converse holds for Re ρ₊₋ at 200–450 GeV: against
    P0 every Pythia sample is within 1.6σ, against P1 all seven are negative, −0.004 to −0.013 (P6 −0.013 ± 0.004,
    P8 −0.013 ± 0.004: 3.1σ, 3.0σ), and P1 itself is +0.007 ± 0.004 off P0; the seven sit around minus P1's offset
    (mean −0.0076; `vsReference` of `result_wp3_resolved.json`), so the 3σ rows are P1's fluctuation, common to every comparison against it (the P1 − P0
    question stays with the lead). Herwig: H1 Re ρ₊₋ −0.021 ± 0.003 at 100–200 GeV (−0.026 ± 0.003 against P1),
    H0 −0.008 ± 0.003 (−0.013 against P1); at 200–450 GeV H1 Re ρ₊₋ −0.028 ± 0.005 and Re D +0.044 ± 0.009 (+0.053
    ± 0.010 against P1). Herwig's truth-set shifts are
    large below 200 GeV (Re ρ₊₋ +0.109 ± 0.002 for H1 at 0–100 GeV): the selection's acceptance differs between the
    showers, beyond the P0 response.

## B. Information against the in-jet bound
- *Definition.* Per even parameter i, per bin and selection, the information per 100 fb⁻¹ I = 1/σ² (data term,
  `projectedSigma`, single sample, not a paired shift) of:
  - I_O, an estimator set O (as in A and the boosted benchmark);
  - I_bound = Cov_sel[s] per 100 fb⁻¹, s_i(Ω) = ∂_i W(Ω|r_gen) / W(Ω|r_gen) at the bin's r_gen with p₋ = ½ (quark-blind),
    over the selected candidates (both quarks in the jet for the boosted W, both jets reconstructed for the resolved).
    This is the Fisher information of the family the response fit uses (every selected event tilted by
    W_r(Ω)/W_rGen(Ω), `polar.responseMatrix`): in it the true angles are sufficient, so I_bound is a Cramér–Rao bound
    for every estimator set of that fit, and ε ≤ 1 holds by construction (the reply to review item 6; shown on a toy in
    `test_cells`). Next to it, the conditional bound (the within-cell covariance of s in K = 4 cells of pT × |η|,
    cell populations fixed), lower, to show how much of I_bound comes from where the candidates are;
  - I_parton, Cov[s] over all W of the bin without any selection (the full decay-angle range).
  Reported: ε_O = I_O / I_bound and I_bound / I_parton per bin, boosted (t1P0: one-point, declustering, E2C n = 1,
  combined sets; 200–450 GeV) and resolved (t1rP0: R1, R2; A's bins).
- *Prediction.* ε_O ≤ (σ_harm / σ_O)² ≤ 1 (the harmonics are one estimator set of the family). Resolved R1, 100–200 GeV,
  ρ₀₀: ε ≤ (0.0017 / 0.0033)² = 0.27 (quick run). Boosted: unknown (no single-sample σ of the harmonics on t1P0 is
  recorded). I_bound / I_parton: unknown ([I] 0.6–0.85 for boosted 200–450 GeV). Pass criterion: no set has
  ε > 1 + 2σ_ε (a refutation of the bound if it happens).
- *Validation* (`analysis/tests/test_information.py`, written and passing). (i) Without selection, Cov[s] equals the
  Fisher information ∫ ∂W ∂Wᵀ / W dΩ by quadrature (independent code, and a curvature check by finite differences)
  within 3% at 200k events, for a lab-frame and a top-frame-like state. (ii) A toy acceptance with three cells of
  constant c_max (|cos θ| < 0.95, 0.6, 0.3): the sample estimate equals the analytic joint bound within 2% and the
  conditional one within 2%; joint ≥ conditional. Planted defects seen to fail: the score at p₋ = 1, W at r0 in
  place of r_gen, the score not centred, the cells pooled, one cell repeated, the φ sign (only because the test states
  have Im parts; harmless in the SM, review item 7). Also seen to fail (wp3fix, after review item 8 of
  `reviews/20261216-wp3-results.md`; mutants applied to `information.scores` on a copy, a test-discrimination
  check, not a result): the score at the isotropic state (all three tests; `test_against_curvature`, whose reference has no scores, by up
  to a factor 3) and one component dropped (all three). The isotropic score loses only at second order through the
  response (σ of the isotropic scores through the response over the bound, J⁻¹ Cov(g) J⁻ᵀ against F⁻¹ by quadrature
  on a 400 × 400 grid: 1.002–1.004 at the lab-frame test state, 1.009–1.035 at the top-frame-like one; recomputed by
  wp3fold to all four digits), so `test_full_range` alone would not have caught it at the lab-frame state.
- *Reuse.* The scores are the rows of `polar._densityBasis` minus its first row (asked to be made public);
  `projectedSigma`. New: `analysis/studies/vpol/information.py` (Cov_sel, cells, quadrature).
- *Cost.* Local quick mode; two condor jobs of about 1 h (boosted, resolved).
- *Known-answer run* (2026-12-16, local, quick, `S/quick/b_res_quick.json`, `b_boost_quick.json`): the truth
  harmonics reach ε = 0.97–1.00 of the bound in every bin of both categories (none above 1); the conditional bound is
  within 1% of the joint one (the cells carry almost no information). Resolved, ρ₀₀: ε(R1) 0.09, 0.27, 0.35, 0.16
  (0–100, 100–200, 200–450 GeV, all), R2 similar; I_bound / I_parton 0.13, 0.15, 0.21. Boosted 200–450 GeV: ε(nominal
  one-point) 0.61 (ρ₀₀), 0.84 (Re ρ₊₋), 0.67 (Re D); combined sets 0.63–0.64.
- *Result, boosted* (condor, t1P0 full, 3.4 CPU-min, 3.4 GB, `S/condor/bboost/b_boosted.json`): unchanged from the
  quick run (ε nominal 0.61 / 0.84 / 0.67; harmonics 0.97–1.00; conditional bound within 0.5% of the joint one).
  **Surprise: I_bound / I_parton = 0.10 for ρ₀₀** (0.38 Re ρ₊₋, 0.20 Re D) against the inferred 0.6–0.85.
- *Decomposition test* (`informationRead.py decompose`, same events, quick mode (1/10), 5 Poisson replicas per LHE
  event; `S/quick/q_decomp.json`). Per parameter (ρ₀₀, Re ρ₊₋, Re D):

  | quantity | ρ₀₀ | Re ρ₊₋ | Re D |
  |---|---|---|---|
  | I_bound / I_parton (= f × a) | 0.101 ± 0.001 | 0.377 ± 0.001 | 0.205 ± 0.001 |
  | yield fraction f (selected / all W, 200–450 GeV) | 0.321 ± 0.001 | | |
  | per-event ratio a | 0.315 ± 0.003 | 1.177 ± 0.003 | 0.638 ± 0.004 |
  | a predicted by the selection efficiency in \|cos θ*\| alone (20 bins, same events) | 0.337 ± 0.003 | 1.194 ± 0.002 | 0.730 ± 0.003 |
  | difference | −0.022 ± 0.001 | −0.017 ± 0.003 | −0.091 ± 0.002 |
  | a of the parton-level in-jet cut (both quarks within ΔR 0.8 of the W, b beyond 0.8) | 0.226 | 1.170 | 0.628 |
  | f × that a (the direct check) | 0.072 ± 0.001 | 0.375 ± 0.002 | 0.201 ± 0.001 |

  Read: the |cos θ*| acceptance accounts for the per-event loss of ρ₀₀ to 7% (a = 0.315 against 0.337; the 0.022
  difference is significant, 34σ (−0.0222 ± 0.0006), and is the part of the selection that depends on the other variables (φ*, the
  W's pT and η), most visibly for Re D (0.638 against 0.730), whose information sits in φ*). The parton-level in-jet
  cut is harsher than the real selection (a = 0.23 against 0.32: [I] the matched jet keeps some decays with a quark
  just outside 0.8 of the W direction, and reco pT migrates). So the mechanism is confirmed (the information ratio is
  the yield fraction times an angular factor that the |cos θ*| acceptance reproduces to 7%), but not to the precision
  of the numbers; the remaining 7% is named, not explained.
- *Meaning for the plan.* The in-jet measurement in 200–450 GeV uses about 10% of the ρ₀₀ information of all the
  hadronic W of that range (31% per selected event). The acceptances below are **at parton level, without any
  contamination** (LHE quarks only; same events; per-event ratio a for ρ₀₀ and fraction f of the W): in-jet ΔR 0.8:
  a 0.24, f 0.78; ΔR 1.2: a 0.50, f 0.91; ΔR 1.5: a 0.65, f 0.94; resolved (both quarks pT > 30 GeV, |η| < 2.5,
  ΔR(q, q′) > 0.4): a 0.29, f 0.80; ΔR 0.8 or resolved: a 0.29, f 0.83. The resolved selection does not recover
  |cos θ*| → 1 at these momenta (the soft quark falls below 30 GeV); a wider cone does at parton level (ΔR 1.5:
  2.7 times the per-event ρ₀₀ information of ΔR 0.8). Re ρ₊₋ is not affected (a > 1: its information is at
  |cos θ*| → 0).
  - *Hypothesis* [I]: a large-cone (R = 1.2–1.5) W candidate keeps part of that gain at shower level. Unknown: the
    wider cone also takes in ISR, underlying event and radiation of the b, which dilute the estimators, so the gain
    after the shower may be much smaller.
  - *Test that would settle it*: ε and I_bound / I_parton of an estimator set on the wider region, on showered
    records, against the same parton bound. The records allow an approximate version: `_wide.npz` holds E1C
    estimators of all event particles (lepton removed) within R = 1.0, 1.2, 1.5 of the AK8 axis (`R10`, `R12`, `R15`,
    `eventRecords.ak8Variants`), and the LHE row of each jet gives the quark directions, so a selection "both quarks
    within 1.5 of the axis" can be made. The limits: rows exist only for AK8 jets above the jet threshold (leading two
    jets), and the region is centred on the AK8 axis, which follows the harder quark in an asymmetric decay, not on the
    W. A candidate reclustered about the W direction needs new records.
  - The lead raises the large-cone lever with the user as a question for the next iteration; no work on it now.
- *Result, resolved* (condor, t1rP0 full, 4 CPU-min, 4.3 GB, `S/condor/bres/b_resolved.json`): ε(R1) for ρ₀₀ 0.10,
  0.26, 0.34, 0.17 (0–100, 100–200, 200–450 GeV, all), R2 0.09, 0.27, 0.47, 0.18; harmonics 0.97–1.00; conditional
  bound within 1%; I_bound / I_parton 0.13, 0.15, 0.22 (ρ₀₀). As in the quick run.

## C. Calibration with the leptonic W and against the known top decay
The model, stated before code. Decay-mode independence: the production ρ of a W⁺ does not depend on how either W
decays, so a hadronic W⁺ (ℓ⁻ events) and a leptonic W⁺ (ℓ⁺ events) have the same ρ before selection, bin by bin
in the W⁺'s own kinematics. Each analysis corrects its own decay-angle acceptance with its response; neither corrects
the selection on the **partner** W except as the simulation models it, and the partner selection acts on the W⁺
through the tt̄ spin correlation (and through kinematic correlations within a bin). The irreducible systematic is
the part of that action that differs between the two routes.

**C1, at the hard process** (LHE of t1rP0: inclusive, no generation cut; the boosted sample's cut on the hadronic W
would act on the partner of a leptonic W⁺):
- *Definition.* Per bin b of the W⁺ (|η| < 2.4; one-dimensional bins of its LHE pT [0, 100, 200, 300, 450, ∞) GeV,
  |y| [0, 0.8, 1.6, 2.4), m(tt̄) [0, 400, 500, 700, ∞) GeV, and all), lab helicity frame and top frame
  (`ttspin.frameTriads` 'lab' and 'top'; the 'lab' triad is the physical triad of `spin.helicityAnglesP4`, checked
  event by event):
  - ρ_0(b): all events of either mode; ρ_had, ρ_lep: the events where the W⁺ decays hadronically, leptonically (no cut);
  - ρ_H(b): W⁺ hadronic (ℓ⁻ events) and the partner side passing its cuts: the ℓ⁻ of the W⁻ with pT > 30 GeV,
    |η| < 2.4 (the LHE record has no lepton flavour: one proxy for the e and μ thresholds 33 and 27 GeV), and the b̄
    (t̄ − W⁻) with pT > 30 GeV, |η| < 2.5; the W⁺'s own products not cut (its response's job);
  - ρ_L(b): W⁺ leptonic (ℓ⁺ events) and the partner side passing: the b̄ as above and the W⁻ quarks either resolved
    (both pT > 30 GeV, |η| < 2.5, ΔR(q, q′) > 0.4: A's category) or merged (the W⁻ with pT > 200 GeV, |η| < 2.4,
    both quarks within ΔR 0.8 of it and the b̄ beyond 0.8: the boosted-W category of `records.genSelection`), i.e. the
    two hadronic categories the analysis has (`calibration.partnerPass`, partner 'either'). Changed after review
    item 3 of `reviews/20261216-wp3-results.md`: the first run had the resolved proxy alone, which a merged partner
    (ΔR(q, q′) ≈ 2m_W/pT) never passes; the boosted top (b inside the cone) is not a category yet and is not
    accepted;
  - δ_H = ρ_H − ρ_0, δ_L = ρ_L − ρ_0, irreducible = ρ_H − ρ_L; the same for the W⁻ with the modes exchanged.
  - Spin-correlation part: the same with every event reweighted to the tt̄ chain density with the correlation scaled,
    p_κ / p_1, κ ∈ {0, ½, 1}: p_κ = Σ_g π_g Σ_ab Θ̃_ab(C_g,κ) w_a(Ω₁) w_b(Ω₂), with C_g,κ = diag(1, 0, 0, 0) +
    κ (C_g − diag(1, 0, 0, 0)) (`ttspin.correlationLO` of the event's β, cos Θ; the LO C has no polarisation part),
    Θ̃ = `ttspin.theta` of `ttspin.rhoWW(C_g,κ, …, normalise=False)` in the top triads at the event's top and W masses
    (its trace carries the rate into the two W directions, review item 2), π_g the event's initial state (gg or
    qq̄), w_a = `joint.basisDensities` at the true decay angles (p₋ = 1). The family is physical for κ ∈ [0, 1] (a
    mixture of the correlated and uncorrelated tt̄ states at fixed production kinematics). δ(κ = 1) − δ(κ = 0) is the
    spin-correlation part, the rest the kinematic part.
  - Two estimators of every ρ: (a) measured, the mean of the dual functions `joint.dualFunctions` of the W's true decay
    angles over the weighted events; (b) predicted, the mean of the LO state of the W given the event's W directions
    and the partner's decay angles, θ_a = Σ_b Θ̃_ab w_b(Ω₂) / Σ_b Θ̃_0b w_b(Ω₂), with the κ weight integrated over the
    W's own angles (Σ_b Θ̃_κ,0b w_b(Ω₂) / Σ_b Θ̃_1,0b w_b(Ω₂)). (b) has no decay-angle noise of the W itself; it is
    exact at LO and is the estimator of the spin-correlation part and of C2; (a) carries everything MadGraph does
    beyond the LO state (off-shell tops) and is the reference of the irreducible δ.
  - Errors: linearised (influence-function) σ of every combination of means, from per-chunk sums per bin and event
    category (mode × partner pass), so that chunks merge exactly.
  - What it means for the calibration: with the simulation's partner modelling the residual bias is the
    spin-correlation part of (δ_H − δ_L) times the fractional mismodelling of the correlation; without it, the raw
    δ_H − δ_L.
- *Prediction.* ρ_had = ρ_lep before any cut (decay-mode independence, exact at LO). δ: unknown ([I] 10⁻³–10⁻² in the
  lab frame). **Exact null**: the top-frame diagonal (ρ₀₀, Δ) of the W⁺ integrated over its direction does not depend
  on the top's spin state, nor on the production kinematics, so δ_H = δ_L = 0 for them in the inclusive bin and the
  m(tt̄) bins at every κ (not in the pT and |y| bins), for all W: the fiducial cut |η| < 2.4 makes the acceptance
  non-uniform in the W direction in the top frame, and with a top polarised by the partner cuts that breaks the
  null (review item 15). The null is therefore tested without the fiducial cut; with it, its size is reported at
  κ = 0 (where it holds) and κ = 1. At LO in the top frame ρ₊₊ = 0 for the W⁺ (ρ₋₋ for the W⁻), so estimator (b) has
  Δ = ρ₀₀ − 1 (W⁺) and Δ = 1 − ρ₀₀ (W⁻) exactly: its χ² uses ρ₀₀ alone; estimator (a) is tested on ρ₀₀ and Δ separately. Expected values of the correlation test: written here after
  the quick run, before the condor job.
- *Validation* (pass criteria: χ² p > 0.01 over the tested entries; a failure at 2–3σ is a surprise).
  - The exact null, estimators (a) and (b), at κ = 0, ½, 1.
  - Decay-mode independence: ρ_had − ρ_lep = 0, all bins, estimator (a).
  - The correlation itself: the correlation block of `joint.truthTheta` of the reweighted events (no cut) equals the
    weighted event average of the predicted normalised Θ_κ, at κ = 0, ½, 1. At κ = 1 this is the LO prediction against
    MadGraph's decays (expected to pass at LO; a failure is measured, stated, and the κ test is then made on the
    difference to κ = 1).
  - Weights: mean 1 at every κ (exact in expectation, since p_κ and p_1 have the same marginal of the production and
    the W directions are integrated against the rate), N_eff/N reported, p_1 > 0 for every event; (b) against (a)
    for every quantity, within errors (LO-ness of the sample).
  - Planted defects, with what each must do: (1) the W⁺ and W⁻ angles exchanged in the weights: changes the
    marginals, fails the null and the correlation test; (2) κ applied as κ² (still a physical family): passes the
    null, fails the correlation test at κ = ½ by a quarter of the correlation block, which shows why both tests are
    needed; (3) the lab triads in place of the top ones in the weight: fails the correlation test.
- *Reuse.* `ttspin` (kinematics, frameTriads, correlationLO, rhoWW, theta), `joint` (basisDensities, dualFunctions,
  truthTheta), `lheTruth.p4`; `wwState.py` as the template of the per-event loop. New:
  `analysis/studies/vpol/calibration.py` (library of the study) and a test with the known answers above.
- *Cost.* Measured: 45 s per 100k LHE events (local), so 4 jobs of 1M, about 10 min each: under 1 core-h.
- *Known-answer run* (2026-12-16, local, the first 100k LHE rows, `S/quick/c1b_*.json`):
  - Weights: mean 1.0015, 1.0007, 1 at κ = 0, ½, 1; N_eff/N 0.89, 0.97; p_1 > 0 everywhere (minimum 5 × 10⁻⁴).
  - Correlation test, χ²/64: 71.2 (p 0.25), 69.4 (0.30), 67.2 (0.37) at κ = 0, ½, 1, so MadGraph's decays follow the
    LO chain at this precision. Planted defects: W⁺/W⁻ angles exchanged 276 and 160 (p 10⁻²⁸, 10⁻¹⁰); lab triads 441,
    188; κ² 117 at κ = ½ (p 6 × 10⁻⁵): all fail, at κ = 1 all equal the nominal (no weights).
  - Exact null on all W: passes for estimator (a) except the W⁺ Δ (δ_H = +0.0135 ± 0.0051 at κ = 1, χ²/2 8.1, p 0.017,
    and p 0.005 at κ = 0): a 2.6σ surprise at 100k, to be read at 4M. Estimator (b) without the mass correction fails
    at κ = 0 by −0.0004 ± 0.0002 (p 0.03): the partner cuts select production kinematics that correlate with the
    W's own top and W masses, on which F₀ depends (about 0.0024 per GeV of m_t). **Change** (found by the run): the
    null of (b) is tested on `predF` = the state minus the LO fractions at the event's own masses, which is
    identically zero at κ = 0 (reported as exact) and passes at κ = ½ and 1 (p 0.25–0.94).
  - Decay-mode independence: p 0.12–0.93 over the six binnings and charges.
  - Unit tests (`analysis/tests/test_calibration.py`, 4 tests): the rate-weighted exact null at κ = 0, ½, 1 for gg and
    qq̄ to 2 × 10⁻⁴; the κ family (linear, factorised at κ = 0, `predictWW` at κ = 1); the lab triad against
    `helicityAnglesP4`; `combo` against event-by-event influence functions. Seven planted defects, each failed.
    Added after review item 9: `partnerPass` on nine hand-built events (a charged lepton below threshold with the
    neutrino above, for either charge; collinear quarks below and above 200 GeV; the partner's b inside the cone and
    below threshold; the W's own products uncut), expected passes read off the cuts by hand, both partner choices;
    it fails on the review's two mutants (the neutrino cut in place of the charged lepton; the ΔR(q, q′) cut
    dropped) and on two of the merged branch (mutation check of wp3fix). Extended by wp3fold to the three further
    partner choices of the table below (`eitherOrTop`, `noDeltaR`, `bOnly`; four more events: a soft quark, a boosted
    top with a soft b, for either charge, and a b 0.95 from the top), fails on seven mutants of their branches (the
    top branch with the b cut, on the wrong charge, on the W's pT, without the b within 0.8; `noDeltaR` keeping the
    ΔR cut; `bOnly` keeping the quark cuts; `eitherOrTop` without the merged W).
- *Result* (condor, t1rP0, all 4 012 281 LHE rows; `calibrationRead.py compute --partner either` and `--partner
  resolved`, four jobs each, 9–13 CPU-min and 2.1 GB each, then `summarise`; `vpolresults/result_wp3_calibration_v2.json`
  keys C1 (the hadronic partner of a leptonic W resolved or merged) and C1resolved (resolved only); rerun by wp3fold
  from the study code, it reproduces wp3fix's C1 (in `result_wp3_calibration.json`, where the merged partner was
  spliced into the resolved-only sums by a scratch script) to 1.2 × 10⁻⁷ absolute, and the first run (resolved only)
  likewise; `result_wp3_calibration.json` is superseded). The items above the partner cuts are those of either partner
  choice (key C1partnerCompare, `calibrationRead.py compare`: weights and correlation test identical, decay-mode
  independence to 10⁻¹⁴; each null p moved by ≤ 0.035, the range unchanged):
  - Weights: mean 1.00015, 1.00008, 1; N_eff/N 0.890, 0.970.
  - Correlation test χ²/64: 63.0 (p 0.51), 61.7 (0.56), 60.3 (0.61) at κ = 0, ½, 1: MadGraph's decays follow the LO
    chain.
  - Exact null without the fiducial cut, estimator (a): every entry passes (p 0.07–0.99). **The 100k surprise (W⁺ Δ,
    δ_H = +0.0135 ± 0.0051) is not confirmed**: inclusive W⁺ Δ at κ = 1 δ_H = +0.0010 ± 0.0008, δ_L = −0.0013 ±
    0.0010 (p 0.22); at κ = 0 +0.0013 ± 0.0009 and −0.0018 ± 0.0011 (p 0.074, the lowest of the table). It was a
    fluctuation of the first 100k rows. predF: exact (≤ 2 × 10⁻¹⁶) at κ = 0, p 0.76–0.96 at κ = ½, 1. With the fiducial
    cut the predF null fails as predicted (W⁻ inclusive χ²/2 124 at κ = ½ and 1): the review-item-15 effect, measured.
  - Decay-mode independence p 0.43–0.97; (a) against (b) lowest p 0.13.
  - Partner cuts (lab, (b), κ = 1, pT bins [0, 100, 200, 300, 450, ∞); key C1, states `±1|lab|pred|pt`): δ_H(ρ₀₀) W⁺ −0.0131,
    −0.0192, +0.0009, +0.0152, +0.0183 (σ ≤ 0.0012 below 450 GeV, 0.0036 above); δ_L almost the same below 450 GeV,
    so the irreducible δ(ρ₀₀) = ρ_H − ρ_L is +0.0015 ± 0.0004, +0.0030 ± 0.0005, +0.0045 ± 0.0009, +0.0035 ±
    0.0022, +0.0095 ± 0.0071 (W⁺) and +0.0029 ± 0.0004, +0.0021 ± 0.0005, +0.0040 ± 0.0009, +0.0015 ± 0.0022,
    +0.0257 ± 0.0071 (W⁻); estimator (a) agrees within its σ (0.003–0.05). Its spin-correlation part (κ = 1 −
    κ = 0): W⁺ −0.0001, −0.0003, +0.0015 ± 0.0006, +0.0060 ± 0.0017, +0.0294 ± 0.0062; W⁻ +0.0007, −0.0006,
    +0.0020 ± 0.0006, +0.0035 ± 0.0017, +0.0404 ± 0.0063. Re D irreducible ≤ 0.003 below 450 GeV. Below 300 GeV the
    partner choice moves these by ≤ 0.0008 (estimator (b); (a) by ≤ 0.0020; key C1partnerCompare).
  - **Above 450 GeV the irreducible δ is a property of the partner selection** (`calibrationRead.py partners t1rP0`,
    key C1partnersAbove450, the 7 056 rows with a W above 450 GeV, one partner choice of `calibration.PARTNERS` per
    row of the table; reproduces wp3fix's scratch run to all printed digits; W⁺ / W⁻, irreducible δ(ρ₀₀) and its
    spin-correlation part, ±0.006–0.007):

    | hadronic partner of the leptonic W | pass | irreducible | spin-correlation part |
    |---|---|---|---|
    | `resolved`: resolved only (first run) | 0.51 | +0.024 / +0.040 | +0.044 / +0.054 |
    | `either`: resolved or boosted W (C1 now) | 0.57 | +0.010 / +0.026 | +0.029 / +0.040 |
    | `eitherOrTop`: resolved, boosted W or boosted top (top pT > 400 GeV, its quarks and b within 0.8) | 0.78 | +0.009 / +0.016 | +0.011 / +0.017 |
    | `noDeltaR`: ΔR(q, q′) cut dropped (the review's run, reproduced) | 0.76 | +0.004 / +0.012 | +0.008 / +0.013 |
    | `bOnly`: the b cut alone | 0.93 | +0.027 / +0.028 | +0.032 / +0.030 |

    The review's reading is half right: accepting a merged partner removes about a third of the W⁺ spin part and a
    quarter of the W⁻'s, and of the leptonic Ws above 450 GeV whose partner the two categories still reject, 69%
    have the partner's b within 0.8 of its W (a boosted top; key C1partnersAbove450, `eitherFailures`). But the δ does not vanish with a looser hadronic cut:
    with the b cut alone it is +0.027, because the lepton cut on the partner of the hadronic W acts as well; the
    irreducible δ is the difference of the two routes' partner cuts, and its spin-correlation part is 0.008–0.054
    over these five choices. Against the prediction ([I] 10⁻³–10⁻² in the lab): met below 450 GeV; above, with the
    analysis's two categories, +0.010 ± 0.007 / +0.026 ± 0.007, spin-correlation part +0.029 ± 0.006 / +0.040 ±
    0.006 (4.7σ, 6.4σ): the calibration of the highest-pT bin depends on the modelling of the tt̄ spin correlation by an
    amount that the partner selection sets, and a boosted-top category would reduce it to 0.011–0.017.

**C2, the precision of the calibration** (LHE only; rewritten after review item 5):
- *Model, stated.* u_b − t_b = δc + M t_b + ε_b, with u_b = R⁻¹(E_b − c) the hadronic measurement of bin b, t_b the
  leptonic one, δc a free offset (the centring that identification by the variation of the states implies), M 5 × 5
  on the even parameters and bin-independent; noise ε_b of covariance Σ_b = C_had,b + C_lep,b; C1's irreducible δ_b
  enters as a bias (propagated to M separately, not as noise). Neutrino reconstruction: excluded (true neutrino, the
  best case; the reconstruction enters the calibration one for one, which C2 does not estimate).
- *Definition.* States t_b: estimator (b) of C1 (ρ_L per bin, lab frame, per charge), bins pT [0, 100, 200, 300,
  ∞) × |y| [0, 0.8, 1.6, 2.4) × m(tt̄) [0, 450, 600, ∞) (36 per charge). C_lep,b: the data-term σ of the leptonic
  measurement with the true neutrino (estimator (a)'s spread at the bin's yield, both modes' σ_pb at L); C_had,b: A's
  σ per bin (resolved; bins outside A's from the quick-run σ per event scaled). Quantities at 100 and 300 fb⁻¹: the
  Fisher covariance of (δc, M); the eigenvalues of Cov(M); the calibration uncertainty it propagates to the hadronic
  ρ of a bin, σ_cal,b² = x_b Cov(δc, M) x_bᵀ with x_b = the design row (I, t_bᵀ ⊗ I), for the use C4 means (a
  hadronic value whose data are not in the fit: a boosted bin, or a bin left out of the fit,
  `calibration.leaveOneOutSigma`) and at the mean state t̄ (σ of δc + M t̄; in the sample the leverages
  σ_cal,b² / σ_b² sum to the number of parameters, so the in-sample ratio is set by Q / (B·P) and says nothing about
  the states); C1's δ_b planted in y_b: the part the fit takes into δc + M t (`calibration.absorbed`, with its MC σ
  from that of δ_b) at t̄ and per bin, and what it leaves, as a χ² in units of δ_b's MC σ against its distribution for
  δ_b replaced by its MC noise; the same for the spin-correlation part of δ_b (the residual bias once the
  simulation's δ is applied, at 100% mismodelling of the correlation). Also the version with M free per pT bin
  (identified only by the |y| × m(tt̄) variation at fixed pT): a pT-dependent M is not identifiable from the pT
  variation of the states.
- *Prediction.* [I] Cov(M) is weakest along the Im directions (Im ρ₊₋, Im D are T-odd and near zero in the SM, the
  states do not vary there); the rest unknown.
- *Validation.* Pseudo-experiments with a planted M (and δc) and noise drawn from Σ_b: the fit recovers M with pull
  widths 1 ± 0.05 (200 pseudo-experiments). Planted defects: Σ_b mis-scaled by √n in the Fisher matrix (pull width
  off); δc dropped from the model (a planted δc biases M). Added with the observables of review items 1, 2
  (`test_calibration`): with 8 bins (leverages near 1), the prediction of each bin from the fit of the others misses
  it by √(σ_b² + σ_loo²) over 400 pseudo-experiments, and the in-sample leverages sum to Q; a shift inside the model
  is absorbed whole, and the σ of the absorbed part is its spread over 1000 shifts drawn from the noise. Planted
  defects seen to fail: the bin not left out; σ not squared; the fit's map without the 1/σ² weights (mutation check
  of wp3fix). Added by wp3fold with the residual χ² (`calibration.residualChi2`, `test_residual_chi2`): a shift inside
  the model leaves χ² 0, and with the fit weighted by the shift's own noise the noise-only χ² of each parameter has
  the mean B − 1 − P of a weighted least-squares residual (the fit decouples per parameter); seen to fail with the
  residual taken without the fit, the noise not scaled by σ, the fit unweighted, and the χ² summed over the wrong
  axis.
- *Cost.* Local, minutes, from C1's output.
- *Result* (local, `calibrationRead.py precision` on C1 and C1resolved; `vpolresults/result_wp3_calibration_v2.json`
  keys C2 (partner resolved or merged) and C2resolved (resolved only), reproducing wp3fix's C2 of
  `result_wp3_calibration.json` and the first run to 10⁻¹² relative; the residual χ² below is the `residualChi2`
  output of `precision`).
  Inputs: C1 and A's pilot result `condor/apilot/a_P1.json` (R2, 4M), σ(tt̄ semileptonic) 161.525 pb, 54 bins with
  both charges. Per parameter (ρ₀₀, Re ρ₊₋, Im ρ₊₋, Re D, Im D), 100 fb⁻¹ (300 fb⁻¹):
  - Cov(M): σ of the elements acting on Im ρ₊₋ and Im D are 0.8–3.9, against 0.02–0.3 for the others: the
    prediction (weakest along the Im directions) holds; they do not matter because the states have Im ≈ 0.
  - **What the first run's σ_cal was** (review item 1): the in-sample σ_cal,b² is the leverage of bin b times its
    noise variance, and the leverages sum to Q = 30 over B·P = 270 observations (measured 30.000 at both
    luminosities), so the median σ_cal / σ ≈ √(30 / 270) = 0.33 (0.29–0.31) for any states. The first run's "the
    calibration adds about 5% in quadrature to a typical bin" was that count, and is withdrawn.
  - **For a bin outside the fit** (leave-one-out): σ_cal median 0.0071, 0.0037, 0.0033, 0.0073, 0.0051 (0.0041,
    0.0021, 0.0019, 0.0042, 0.0030), largest 0.023, 0.012, 0.011, 0.023, 0.018; against that bin's measurement σ,
    median 0.30–0.33, largest 0.74–0.77. This ratio, too, follows the binning (≈ √(h / (1 − h)) per bin); the
    number that does not is the calibration at the mean state, **σ(δc + M t̄) = 0.0026, 0.0013, 0.0013, 0.0027,
    0.0020 (0.0015, 0.0008, 0.0007, 0.0015, 0.0012)**, t̄ the mean of the 54 states (ρ₀₀ 0.490), about A's
    inclusive resolved σ (R2, 0.0024 / 0.0010 / 0.0024 for ρ₀₀ / Re ρ₊₋ / Re D). σ(δc) alone (0.021 for ρ₀₀) is
    an extrapolation to t = 0, outside the states (ρ₀₀ 0.28–0.64), and is not a precision of anything.
  - **C1's irreducible δ planted** (raw, without the simulation's δ applied): the part the fit takes into δc + M t,
    at t̄ **+0.0023 ± 0.0002**, −0.0002 ± 0.0001, +0.0001 ± 0.0001, **+0.0010 ± 0.0003**, −0.0009 ± 0.0003 (σ from
    C1's MC σ of each δ_b; independent of L, since all bins' noise scales together); over the bins' states from
    −0.0025 to +0.0091 (ρ₀₀) and −0.0077 to +0.0050 (Re D), median σ 0.0006 and 0.0008. At 300 fb⁻¹ the ρ₀₀ value at
    t̄ is 1.5 times σ(δc + M t̄): the raw δ must not be left in the calibration. With the simulation's δ applied, the
    spin-correlation part at 100% mismodelling is what remains: +0.0007 ± 0.0002, +0.0004 ± 0.0001, −0.0001 ±
    0.0001, −0.0012 ± 0.0002, −0.0002 ± 0.0002 at t̄ (per bin ρ₀₀ −0.0009 to +0.0030, Re D −0.0103 to +0.0028): below
    σ(δc + M t̄) at 300 fb⁻¹ for ρ₀₀, about equal to it for Re D. (Resolved-only partner: +0.0022 ± 0.0002 and
    +0.0009 ± 0.0003 raw, +0.0009 ± 0.0002 and −0.0011 ± 0.0002 spin part.)
  - **What the first run's "largest bias over bins" was** (review item 2): the largest residual δ_b − (δc + M t_b),
    0.0095, 0.0040, 0.0019, 0.0115, 0.0063 (merged partner: 0.0083, 0.0041, 0.0019, 0.0173, 0.0067); with δ_b
    replaced by its MC noise the same maximum has median 0.0087, 0.0040, 0.0040, 0.0121, 0.0120 (95%: 0.016, 0.007,
    0.006, 0.022, 0.020). It was the noise level and is withdrawn, as is the bias of δc (an extrapolation to t = 0,
    as σ(δc)). A test that is not a maximum, the χ² of the residual in units of δ_b's MC σ against its noise-only
    distribution (500 draws; key C2, `L100.residualChi2`, reproducing wp3fix's scratch run exactly): ρ₀₀ 187 for 54 bins (noise median 49, p < 0.002),
    Re ρ₊₋ 71 (p 0.03), Re D 75 (p 0.02), Im ρ₊₋ 21, Im D 29 (p ≥ 0.98). So C1's δ has a ρ₀₀ structure that δc + M t
    cannot take, of rms about 0.002 (residual rms 0.0031 against a noise-only median of 0.0025), far below the per-bin σ
    (0.012 at 300 fb⁻¹): it is the absorbed part above, not this residual, that matters.
  - **Check: the grid without its pT ≥ 300 GeV row** (wp3b, prediction written before the run; `calibrationRead.py
    precision --pt-below 300`, local). If the bias comes from that row, the largest bias of a calibrated value falls
    to the size of C1's irreducible δ below 300 GeV: ≤ 0.004 for ρ₀₀ and ≤ 0.003 for Re D (from 0.0095 and 0.0115),
    and the bias of δc(ρ₀₀) to ≤ 0.004 (from 0.015); σ(δc) and σ_cal grow (fewer bins, smaller lever arm in the
    states), by an amount not predicted.
  - *Result* (local, `S3/c2_ptbelow300.json`, S3 = `/uscms_data/d3/srothman/vpolgen/scratch_claude/wp3b/`; the
    unchanged run reproduces C2 to all digits, `S3/c2_repro.json`; restated by wp3fix after review item 2; now
    `result_wp3_calibration_v2.json` keys C2resolvedPtBelow300 and C2ptBelow300, with `residualChi2`, and the grid's
    δ_b in `irreducible` and `fitBins`). 48 bins (the row had only 6 with
    yields: m(tt̄) > 600 GeV at each |y|). The quantity the prediction was written for, the largest residual over the
    bins, went from 0.0095, 0.0040, 0.0019, 0.0115, 0.0063 to 0.0068 (ρ₀₀), 0.0040, 0.0019, 0.0068 (Re D), 0.0061;
    with 48 bins its noise-only median is 0.0066, 0.0036, 0.0034, 0.0094, 0.0086 (95%: 0.013, 0.006, 0.006, 0.018,
    0.016), so neither value measures a bias, and the first version's "a bias of about 0.007 remains with any pT row
    dropped" was the noise level (withdrawn, as is the bias of δc, an extrapolation to t = 0). σ(δc) +3–5%; median
    σ_cal unchanged, largest σ_cal +15%. With observables that have a σ, the row is not the cause: the δ absorbed at
    t̄ is +0.0022 ± 0.0003 (ρ₀₀) and +0.0010 ± 0.0003 (Re D) without the row against +0.0022 ± 0.0002 and +0.0009 ±
    0.0003 with it (resolved partner; merged partner +0.0024 and +0.0011 against +0.0023 and +0.0010), and the
    residual's ρ₀₀ χ² is 155 for 48 bins (noise median 43; merged partner 175). Cause, read from C1's grid (estimator (b), κ = 1): the
    irreducible δ(ρ₀₀) of the grid bins is not that of the 1D pT bins (≤ 0.0045 below 300 GeV, integrated over
    m(tt̄)): below 300 GeV it ranges from −0.005 ± 0.002 to +0.011 ± 0.001 (resolved partner; merged per bin within
    0.0009, the same range) and is largest in the m(tt̄) > 600 GeV
    column (+0.0109 ± 0.0014 W⁻ at pT < 100 GeV, |y| < 0.8; +0.0104 ± 0.0013 and +0.0104 ± 0.0021 W⁺ at 100–200
    GeV, |y| < 0.8 and 1.6–2.4); Re D reaches +0.0108 ± 0.0036. The (δc, M) model takes most of it (the absorbed
    part) but not all (the χ²): a δ that varies with m(tt̄) at fixed state is not of its form. **Consequence**: the
    raw δ must not be left in the calibration and dropping the highest-pT row is no remedy; the simulation's δ
    applied, leaving the spin-correlation part times its mismodelling (above), is.

**C3, the top frame as a consistency test** (re-scoped after review item 3: not a calibration; told to the lead
before it starts):
- *Definition.* A's candidate pair (the same candidates as A); the top built from it and the b-tagged jet that gives
  m(jjb) closest to 172.5 GeV; the hadronic W's decay angles (R2) in the rest frame of that top; ρ₀₀ free, the rest
  fixed at r_gen, response with p₋ = ½. Per A's bins: the top-frame ρ₀₀ of t1rP0 against the per-bin hard-process
  reference of C1 (with the partner cuts; F₀ is exact only inclusively), and the tier-1 shifts in the top frame next to
  their lab-frame shifts of A.
- *Prediction.* The reference is LO (0.6978 inclusive, `ttspin.wHelicityFractions` at the sample's masses); in data
  the measured value differs from it by the higher-order shift (about −0.011, journal 2026-12-11), which no shower
  supplies, and by the recoil-map spread of the showers in the top frame (up to −0.0135, H1, `step1_read.md:418`).
  **Floor of the test: about 0.017** (the two in quadrature). Its σ per 100 fb⁻¹ and its shifts: unknown.
- *Validation.* Injected top-frame ρ₀₀ (reweighting by the top-frame angles) recovered; null P1 − P0; planted defect:
  the response built from the lab-frame angles while the estimators are in the top frame must fail the closure.
- *Cost.* With A's jobs (the same loading): about +30% of A.
- *Implementation.* `resolved.chooseTopB` / `topEstimators` (T2_ estimators; m(jjb) checked against a brute-force loop in
  `test_resolved`), the hard-process top-frame angles with the fermion label drawn per LHE id (`symmetricFlip`, a
  splitmix64 bit, the same in every sample of the event: the p₋ = ½ family with the odd parameters zero), r_gen the
  symmetrised top-frame state (`productionRho(frame='top')`); `resolvedRead.py --frame top`. Planted defects seen to
  fail in `test_resolved`: the boost by the pair instead of the top, the b jet chosen by the largest |m(jjb) − m_t|,
  a weak hash (correlated neighbouring ids).
- *Known-answer run* (2026-12-16, local, quick, t1rP0 against t1rP1, 50 replicas, `S/quick/q_top.{log,json}`,
  `S/quick/c3_defect.log`; 627 CPU-s, 2.2 GB). r_gen top-frame ρ₀₀ 0.6987, 0.6975, 0.7018, 0.6985 (0–100, 100–200,
  200–450, all; LO inclusive 0.6978). σ per 100 fb⁻¹ (ρ₀₀ alone free) 0.0032, 0.0028, 0.0048, 0.0020; template
  term at quick 0.014–0.031 (about 0.005–0.010 at 4M). Null P1 − P0: pull rms 1.13 (null 95% band 0.26–1.80),
  pass. Injected top-frame ρ₀₀ + 0.02 (hp): recovered 0.0204–0.0208 per bin, plant pulls rms 1.63 (band
  0.27–1.81), largest p 0.076; permuted plant fails (rms 100). Planted defect (response from the lab-frame angles,
  estimators and plant in the top frame), all bins together: 0.0436 ± 0.0012 against 0.02 (pull +20, fails as
  required); the correct response gives 0.0206 ± 0.0003, **a +2.2σ over-recovery (3%), a surprise** to be read at
  4M (the c3_plant job) and in A's lab-frame plant job, where the quick run had 0.0196–0.0205.
- *Result* (condor, 14 jobs, 2.7 CPU-h, at most 5.5 GB; `vpolresults/result_wp3_top.json` from `S/condor/c3/*.json`).
  - Validation: **the quick run's +2.2σ over-recovery is not confirmed**: the injected +0.02 comes back as 0.0200 in
    every bin (plant pulls rms 0.31, band 0.26–1.85); permuted plant fails (rms 294). Null P1 − P0: rms 1.34 (band
    0.26–1.81, 4 pulls), largest 1.9σ (100–200 GeV, +0.012 ± 0.007).
  - σ per 100 fb⁻¹ (ρ₀₀ alone free; template term of 4M in brackets): 0.0031 (0.0056), 0.0028 (0.0063), 0.0046
    (0.0085), 0.0019 (0.0029) for 0–100, 100–200, 200–450, all.
  - r_gen top-frame ρ₀₀: 0.6987, 0.6975, 0.7018, 0.6985; LO inclusive 0.6978.
  - Shifts of the top-frame ρ₀₀ against P0 (T2), 100–200 / 200–450 / all: Pythia P2–P8 all within ±0.015; all
    within 1.5σ except P8 +0.013 ± 0.006 (2.0σ) at 100–200 GeV and +0.010 ± 0.005 (2.0σ) inclusive (corrected after
    review item 4). Against P1 (P1's own offset included): P6 −0.021 ± 0.007 (3.2σ) at 100–200 GeV and −0.017 ±
    0.004 (3.9σ) inclusive (against P0 −0.009 ± 0.007 and −0.009 ± 0.005), P7 inclusive −0.011 ± 0.004 (2.4σ):
    P6 again the largest Pythia shift, as in A. H0 −0.027 ± 0.006 / −0.010 ± 0.009 / −0.001 ± 0.004 (and
    +0.027 ± 0.008 at 0–100 GeV); **H1 −0.043 ± 0.007 / −0.027 ± 0.011 / −0.056 ± 0.005**. FSR weights ≤ 0.009; ISR
    ±0.006–0.012 (truth set −0.008 of it).
  - **Verdict**: the test's sensitivity is limited by the response's shower dependence, not by its floor. Under H1 the
    top-frame ρ₀₀ measured with P0's response moves by −0.056 ± 0.005 inclusive, 3.3 times the 0.017 floor; H0 moves
    it by up to 0.027 per bin. Without a constraint on the shower model, the top-frame comparison with the known F₀
    cannot test the method below about 0.03–0.06. At 100–200 GeV the top-frame estimator moves more under H1 than the
    lab-frame R2 (−0.043 ± 0.007 against −0.006 ± 0.008); in the other bins it moves less (0–100 GeV −0.076 against
    −0.116, 200–450 GeV −0.027 against +0.050, inclusive −0.056 against −0.040), and the two are different
    parameters (ρ₀₀ near 0.70 with one free parameter, against 0.3–0.6 with five), so no general ordering is claimed
    (corrected after review item 5). [I: at 100–200 GeV through the b jet and the top reconstruction; the test is the
    same shift with the top built from the true b, below.]
  - **Check: the top from the true b** (wp3b, prediction written before the run). Two new sets on the same
    candidates, both the dijet's decay angles in a top rest frame: T2bj, the top = the pair + the good jet (any b
    tag, not a pair jet) nearest the hadronic top's b quark of the shower record within ΔR 0.4 (NaN without one);
    T2t, the true hadronic top of the shower record (no b jet at all). Reference: the lab-frame dijet R2 under H1
    moves −0.006 ± 0.008, +0.050 ± 0.010, −0.040 ± 0.006 (100–200, 200–450 GeV, all). Prediction if the top-frame
    sensitivity comes through the b choice and the top reconstruction: T2t's H1 shift at 100–200 GeV falls from
    −0.043 ± 0.007 to |shift| ≲ 0.015, and inclusively from −0.056 ± 0.005 toward the dijet's own scale (about
    −0.04, the lab R2); T2bj between T2 and T2t (b choice removed, b-jet response kept). If T2t moves like T2
    (−0.043 at 100–200 GeV), the sensitivity is the dijet's in the top frame, not the b's. Jobs: t1rP0 `--frame top`
    against t1rH1, t1rH0, and the t1rP1 null with the +0.02 ρ₀₀ plant (the new sets' response validated).
  - *Result* (wp3b; 4M, 100 replicas, `result_wp3_topb.json`; differences with σ from the replica differences). ρ₀₀ shift, 0–100 / 100–200 / 200–450 GeV / inclusive:

    | | T2 | T2t (true top) | T2bj (true-b jet) | truth set | T2t − T2 | T2 − truth | T2t − truth |
    |---|---|---|---|---|---|---|---|
    | H1 | −0.076 / −0.043 / −0.027 / −0.056 | −0.079 / −0.049 / −0.050 / −0.063 | −0.054 / −0.028 / −0.035 / −0.042 | −0.028 / −0.012 / −0.006 / −0.020 | −0.003 / −0.005 / −0.023 / −0.008 (± 0.004–0.008) | −0.048 / −0.032 / −0.021 / −0.036 | −0.051 / −0.037 / −0.044 / −0.043 (± 0.003–0.007) |
    | H0 | +0.027 / −0.027 / −0.010 / −0.001 | −0.015 / −0.053 / −0.042 / −0.036 | +0.019 / −0.019 / −0.013 / +0.001 | +0.023 / +0.006 / +0.017 / +0.015 | −0.042 / −0.026 / −0.032 / −0.035 (± 0.004–0.008) | +0.004 / −0.032 / −0.027 / −0.016 | −0.038 / −0.058 / −0.059 / −0.051 |

    **The prediction fails**: with the true top, H1 moves T2's ρ₀₀ as much (−0.049 ± 0.006 at 100–200 GeV against
    the predicted |shift| ≲ 0.015). The top-frame sensitivity to the shower is the dijet's, seen in the top frame,
    not the b choice or the top reconstruction; the reconstructed top even hides part of it under H0 (T2t − T2 =
    −0.035 ± 0.004 inclusive). T2bj (77% of the candidates, so not a paired difference of the same events) lies
    between: it is +0.014 ± 0.004 closer to zero than T2 under H1 inclusive and equal under H0. The lab-frame R2's
    estimator part (R2 − truth, A's files) is not smaller overall: H1 −0.141 ± 0.012 / +0.016 ± 0.007 / +0.044 ±
    0.009 / −0.036 ± 0.006, H0 −0.047 / +0.013 / −0.026 / −0.005 (± 0.006–0.012); the top frame redistributes the
    dijet's shower sensitivity over the bins (larger at 100–200 GeV, smaller at 0–100 GeV) rather than adding a
    b-jet term. Validation (P1 with the +0.02 ρ₀₀ plant): every set recovers +0.0199 to +0.0200 (± 0.0001–0.0002)
    in every bin, pull rms 0.44; P1 null pull rms 1.34 (band [0.44, 1.69]), largest 2.5σ (T2t at 200–450 GeV,
    −0.021 ± 0.009). All runs in `result_wp3_topb.json` (`differences` T2t:T2, T2bj:T2).
  - *The null of the differences* (review `20261216-wp3-charge-binning.md` item 8). P1 against P0, 0–100 / 100–200 /
    200–450 GeV / inclusive: T2bj − T2 −0.011 ± 0.006, −0.004 ± 0.004, −0.019 ± 0.006, −0.008 ± 0.003 (−1.9, −0.9,
    −2.9, −2.5σ); T2t − T2 −0.002 ± 0.007, −0.007 ± 0.005, −0.022 ± 0.008, −0.006 ± 0.004 (−0.3, −1.3, −3.0,
    −1.6σ). Both negative in every bin, up to 3σ at 200–450 GeV: the sets see P1 − P0 differently, like the open
    P1 − P0 offset of the other reads (P1 is not a pure null for these differences). The H differences against P1
    instead of zero (inclusive): H1 T2t − T2 −0.001 ± 0.004 (the 100–200 / 200–450 GeV values −0.001 to +0.002):
    T2t moves like T2, unchanged. H0 T2t − T2 −0.029 ± 0.004 (against −0.035): unchanged. T2bj − T2 under H1
    +0.022 ± 0.003 (against +0.014), and under H0 +0.010 ± 0.003 instead of equal. So the verdict (the shower
    sensitivity is the dijet's, and T2bj lies between T2 and T2t) stands against either reference; the size of the
    T2bj effect depends on it by 0.008–0.010, which is the P1 − P0 question.

**C4, the closure of the calibration**: generator level, leptonic W with the true neutrino; planted hadronic response
defects (a scale, a mixing ρ₀₀ → Re D, a pT-dependent scale) must be recovered within the irreducible systematic of
C1 and the precision of C2. Card rewritten after C1 and C2.

## D. Charge flow
- *Definition.* The rank-1 parameters (Δ, Re S, Im S) of the hadronic W from charge-weighted estimators, fitted with
  all eight parameters free and the even estimators included (round 4 "energy + charge flow"), p₋ from the records:
  boosted one-point charge flow (`variants` Qk κ ∈ {0, 0.3, 0.5, 1}: Qz, Qdip, sQdip), the subjet-charge-tagged
  declustering odd estimators (pair records), resolved the two AK4 jets ordered by `q05` (`subjetEstimators` with
  charges).
  - D1: σ per 100 fb⁻¹ of Δ, Re S, Im S per set and κ; the analysing power (tag purity, correlation of the tagged
    cos θ with the truth); no-information control (charges permuted between jets: no information on Δ).
  - D2: the top-frame known answer, Δ^top = ρ₊₊ − ρ₋₋ ≈ ∓(1 − F₀) (vibegraph: −0.3024 W⁺, +0.3017 W⁻; journal
    2026-12-10): the in-situ calibration of the charge analysing power; its σ per 100 fb⁻¹. At r_gen ρ₊₊ = F₊ ≈ 3 × 10⁻⁴,
    so the importance-weighted response diverges at the edge (review item 4): D2's response columns are built
    without importance weights, in the transfer form with the acceptance per angular bin (review item 16),
    E_r[g | sel] = Σ_bins (∫_bin W_r) A_bin ḡ_bin / Σ_bins (∫_bin W_r) A_bin, ḡ_bin the mean estimator of the selected
    events in a bin of the true top-frame angles (per kinematic bin), A_bin = P(selected | Ω ∈ bin) from all
    LHE-joined events before the selection, both resampled in the replicas. Its price is a binning bias, which the
    injected-Δ check measures: planted away from the boundary, +0.005 for the W⁺ and −0.005 for the W⁻ (edge weight
    ratio about 9), expected recovered value ±0.005 with its σ written here from the quick run before the condor job.
  - D3: shifts of Δ and Re S under the paired weights of P0 (FSR, and the hadronisation weights `frag_alund`,
    `frag_blund`, `frag_ptsigma`, `frag_rfactc`; the flavour weights are biased and not used): the result of D3. The
    sample variations P1 (null), P4, P5, P6, H0, H1 are reported for completeness with their predicted σ (about 0.2
    boosted at 4M, review item 10, more resolved): they bound nothing below about 0.4, while Δ itself is ∓0.30.
- *Prediction.* Round 4, boosted, energy + charge flow: σ(Δ) 0.51 (W⁺) and 0.45 (W⁻) per 100 fb⁻¹, Re S and Im S
  0.08–0.09; tag purity 51–53% (journal 2026-12-10). So Δ in the lab frame is not measurable to better than about 0.3
  per 100 fb⁻¹, and the top-frame Δ ≈ ∓0.30 is at about one σ per 100 fb⁻¹ [I]. Shifts under Herwig: unknown.
- *Validation.* WP3a (g): exchanging the two charges flips the odd estimators and leaves the even ones; injected Δ
  (reweighting with the true fermion angles) recovered, in the lab and (D2) in the top frame; the permuted-charge
  control; D2's planted defect: the importance-weighted response at the boundary, whose replica σ must disagree with
  the spread of pseudo-experiments.
- *Cost.* About 10 core-h (P0 and the six variations, boosted and resolved). Not cleared: asked for after A with its
  measured cost.
- *Implementation* (wp3b): `analysis/studies/vpol/chargeFlow.py` (labelled state, analysing power, the transfer-form
  response and its replicas, transfer shifts, plants), `chargeRead.py` (`resolved`, `boosted`, `--top`, `--pe`);
  `resolved.load(allEvents=True)` gives every LHE-joined event before the selection (A_b's denominators), and
  `resolved.topEstimators` the odd T2 estimators. Sets: resolved `R2 + jet charge` (R2 even + Qcos, Qdip_cos,
  Qdip_sin of the q05-ordered jets); boosted `one-point + charge flow k` (E3d even + Qz, Qdip, sQdip, κ ∈ {0, 0.3,
  0.5, 1}) and `declustering + subjet charge`; a truth set of all eight harmonics. Lab frame: all eight free, the
  labelled state of the bin and charge from all LHE events. D2: ρ₀₀ and Δ free, the rest at the labelled top-frame
  state from all joined events; 40 bins in cos θ (chosen below). `tests/test_chargeFlow.py` (3 tests): the bin
  integrals against the bin fractions of a sample drawn from W_r; the transfer mean against its analytic value for
  an acceptance and estimators constant per bin, at the boundary state (ρ₊₊ = 3 × 10⁻⁴) and planted states; a
  Δ + 0.005 plant on an independent sample recovered to 0.0006. Planted defects seen to fail: the acceptance left
  out, the integrals at p₋ = 0, cos θ mirrored in the binning, the plant at half its size.
- *Decision (route, mine):* the sample variations of D3 (P4, P5, P6, H0, H1) are not run: their σ(Δ) is far above
  the review's 0.2 (below), so they bound nothing; D3 keeps the paired weights.
- *Known-answer run* (2026-12-16, local, quick, 20 replicas; `S3/quick/q_d_res`, `q_d_boost`, `q_d_boost2`,
  `q_d_top` `.{log,json}`, `d2_binning.log`):
  - **Analysing power** (correlation of the tagged cos θ, sin θ cos φ, sin θ sin φ with the hard-process ones):
    resolved, q05-ordered jets, 0.004–0.034 per bin and charge (lab and top frame), sign agreement 0.50–0.52;
    boosted, one-point Qz with cos θ |r| ≤ 0.015 (no Δ information, as round 4), Qdip with sin θ cos/sin φ 0.04–0.06
    for κ = 0–0.5 and 0.00 for κ = 1; declustering subjet charge 0.02–0.03. Permuted charges: |r| ≤ 0.02 (null spread
    1/√N_eff = 0.005–0.015). Round 4's "purity 51–53%" is the same weak tag.
  - **σ per 100 fb⁻¹** (data term; the debiased information is below the template noise at 1/10 of the sample, so
    most odd σ come out unconstrained): resolved Δ, Re S, Im S unconstrained in nearly every cell; truth set σ(Δ)
    0.0010–0.0031. Boosted Re S 0.047 (κ = 0, 0.3), Im S 0.041–0.053 (round 4: 0.08–0.09), Δ unconstrained but one
    cell (κ = 0.3, W⁻: 0.16). Top frame: σ(ρ₀₀) 0.0026–0.0071, Δ unconstrained (template term 0.13–0.30 at 1/10).
  - **Generated top-frame Δ** per bin: −0.299 to −0.311 (W⁺), +0.297 to +0.317 (W⁻); inclusive −0.3027 and +0.2993,
    against LO ∓0.302.
  - **Plants.** Lab, +0.02 on P1 (`plantControl` per charge over sets and parameters): pull rms 0.48 and 0.57
    resolved, 0.33 and 0.95 boosted (bands about 0.57–1.5): recovered. Top frame, ±0.005 away from the boundary: the
    truth set recovers ±0.0050 to 0.0002 in every bin (the binning bias of 20 bins is ≤ 0.0002); **the charge set
    does not** (+0.0005 ± 0.0012 for the W⁺ inclusive; pull rms 2.5 and 2.1, largest 4.5σ): a surprise. On P0's own
    events (`d2_binning.log`) the importance form recovers the plant exactly by construction and the transfer form
    gives +0.0039, +0.0035, +0.0057, +0.0050 (W⁺) and −0.0061, −0.0057, −0.0051, −0.0055 (W⁻) for 10, 20, 40, 80 bins:
    [I] with r ≈ 0.02 the plant moves the tagged mean by about 10⁻⁴, the size of the per-bin noise of ḡ_b, so the
    charge set's recovery is noise-limited and binning-dependent, not a bias of the form (the truth set has none).
    40 bins chosen. The 4M run decides: if the charge set's plant pulls stay outside the band at 4M, the replicas
    under-cover the transfer form's noise for weak analysers.
  - **Pseudo-samples** (K = 10 disjoint parts): transfer spread / replica σ of Δ 0.4–1.7 (one bin errored: an empty
    cos θ bin in a part at 200–450 GeV), importance 0.5–1.9: the planted defect does not separate at this size.
- *Prediction for the 4M run* (written before it): analysing powers as above; the charge sets' σ(Δ) per 100 fb⁻¹
  ≈ σ_truth(Δ)/r ≈ 0.05–0.1 [I] where the template noise allows a value; the D3 weight shifts σ(Δ) ≈ 0.1–0.3
  resolved and 0.07–0.15 boosted (quick/√10), so they bound nothing below about 0.3, as the review predicted;
  top-frame truth-set plant ±0.0050 ± 0.0001; charge-set plant ±0.005 with σ ≈ 0.0004 (quick/√10); the transfer
  form's PE spread equal to its replica σ within ±25% (K = 20), the importance form's possibly not.
- *D2 at 4M* (pilot, inspected; `S3/condor/dpilot/d_top/d_top.json`, 32 CPU-min, 8.1 GB; 40 cos θ bins, 100
  replicas, K = 20). Generated top-frame Δ −0.301 to −0.304 (W⁺), +0.301 to +0.303 (W⁻): as predicted. Analysing
  power of the q05-ordered jets 0.008–0.020, sign agreement 0.505–0.510: as predicted. σ(Δ) per 100 fb⁻¹ of the
  charge set 0.048 (W⁺) and 0.053 (W⁻) inclusive, 0.057–0.10 at 0–200 GeV, unconstrained at 200–450 GeV (truth set
  0.0009 and 0.0012–0.0029): inside the predicted 0.05–0.1. σ(ρ₀₀) 0.0034–0.0073 (truth 0.0013–0.0043).
  - **Plant** Δ ± 0.005 on P1, minus P1 (paired): truth set +0.00499 to +0.00505 and −0.00499 to −0.00509 in
    every bin (± 0.00003–0.00009): met. Charge set, 0–100 / 100–200 / 200–450 / inclusive: W⁺ +0.0033 ± 0.0014,
    +0.0040 ± 0.0011, −0.0021 ± 0.0025, +0.0046 ± 0.0012; W⁻ −0.0049 ± 0.0015, −0.0028 ± 0.0011, −0.0058 ± 0.0027,
    −0.0035 ± 0.0011. Pull statistics (plantControl over both parameters and bins) rms 1.44 (W⁺) and 1.02 (W⁻) in
    the null band [0.43, 1.66]; largest 2.8σ (W⁺ 200–450 GeV, where Δ is unconstrained). The quick run's 3–5σ
    under-recovery does not persist at 4M with 40 bins: it was the noise of the 20-bin quick response. The
    predicted σ of the difference (0.0004) is too small by a factor 3–6. It was the quick σ / √10, and the quick
    run's own plant pulls (rms 2.1–2.5) already showed the quick σ about 2.5× too small: 0.0009–0.0012, the size
    observed. A plant of 0.010 (`d_top_p10`) doubles every recovered value and every σ, but that cannot tell the
    noise sources apart: plant − control is linear in δ whatever the noise (review `20261216-wp3-charge-binning.md`
    item 2). The discriminating run (`S4/condor/dfix/d_top_hold`, `chargeRead.py --hold-response`: the central
    response in every replica, so the σ is the event noise alone) gives σ of the plant's Δ 0.0011 / 0.0014 / 0.0011
    / 0.0010 / 0.0029 / 0.0030 / 0.0010 / 0.0008 (W⁺, W⁻ per bin 0–100, 100–200, 200–450, inclusive) against 0.0014 /
    0.0015 / 0.0011 / 0.0011 / 0.0025 / 0.0027 / 0.0012 / 0.0011 resampled: **the plant's σ is mostly the event
    noise of the reweighted sample**; the response adds at most as much again in quadrature (inclusive W⁻ 0.0008 →
    0.0011), and at 200–450 GeV holding it raises the σ (the plant's numerator noise and the slope's noise are
    correlated, which a held response loses; the same as in `test_chargeFlow`). Pulls with the held response: plant
    rms 1.46 (W⁺) and 1.11 (W⁻), controls 0.65 and 0.60, in the bands. Plant − control is the plant times the ratio
    of the true to the fitted response slope, 0.56–1.17 per bin (−0.41 at W⁺ 200–450 GeV, where Δ is
    unconstrained), known to 20–50%: for a weak analyser the plant tests the calibration of the slope only to that
    precision.
  - **Controls**: P1 against P0 pull rms 0.61 and 0.60, largest 1.25σ: met.
  - **Pseudo-samples** (K = 20; spread of the K fits of the full nominal over the replica σ, ρ₀₀ and Δ). First
    partition: transfer 0.67–1.33 (Δ 0.80–1.03, one 2.2 for W⁻ 0–100 GeV, where σ(Δ) = 0.10); importance 0.63–1.82;
    truth set 0.62–1.08 (transfer) and 0.59–1.18 (importance), mean 0.84 and 0.87. The prediction (±25%) is missed
    in single cells in both directions. Read (review `20261216-wp3-charge-binning.md` item 3):
    - the 2.2 cell is a heavy tail: MAD / replica σ 0.8, with two of the 20 parts at Δ 2.54 and 1.28 against a centre
      near 0.3 (the importance form has the same two); without the largest, 1.13. A 1/20 part there has a relative
      slope noise near 85%, so 1/slope is heavy-tailed; robust ratios (MAD / replica σ) are 0.46–1.21 (transfer) and
      0.49–1.36 (truth set);
    - two more partitions of the LHE ids (`S4/scripts/pe_repart.py`, two condor jobs): the low truth-set values
      and the 2.2 do not recur (W⁻ 0–100 GeV Δ 0.99 and 1.20; truth-set ρ₀₀ at 0–100 GeV 0.74–1.04 transfer, 0.80–
      1.37 importance). Means over the partitions: transfer 1.01, 1.00, 0.98 (charge set), 0.84, 0.96, 0.93 (truth
      set); importance 0.97, 0.97, 1.00 and 0.87, 0.99, 0.98. Over all three, 2–3 values below and 0–3 above the
      single-ratio 95% band [0.68, 1.31] per form and set (about 1 expected on each side of 38–42 values, which are
      correlated). The first partition's low truth-set values were a fluctuation of that partition; the transfer
      truth set's overall mean 0.91 leaves the replicas possibly up to 10% conservative there;
    - planted defect (`S4/scripts/pe_defect.py`: replica counts 1 + (Poisson − 1)/2, σ halved, transfer form only):
      the transfer ratio moves by 2.00–2.01 (truth set), 1.77–2.01 (charge set ρ₀₀) and 1.42–1.63 (charge set Δ,
      whose heavy-tailed fits keep part of their spread); every defect value is 1.24 or more, outside the ±25%
      band; the importance form, not planted, is unchanged (1.00): the check catches a halved σ;
    - the two outright failures: the transfer form in the 200–450 GeV bins (a cos θ bin empty in a 1/20 part: 40
      bins are too fine for the parts there) and the importance form in the W⁺ inclusive bin ("density not
      positive for 1 event"). The latter is not the planted boundary defect: the labelled r_gen lies outside the
      physical region, ρ₊₊ = −0.0005, −0.0002, −0.0041, −0.0006 (W⁺; 0–100, 100–200, 200–450 GeV, all) and ρ₋₋ =
      −0.0002, −0.0009 (W⁻ 0–100, 200–450 GeV), its statistical noise at the boundary, so W_rGen < 0 near
      cos θ = ±1. The same r_gen enters `plantWeights`: no selected event has W ≤ 0 in any bin of P0 or P1 except
      one in the W⁺ inclusive P0 cell (plant weights −10.2 to 3.6 there), the plant weights are 0.99–13 with a share
      ≤ 8 × 10⁻⁵ beyond |w − 1| > 0.5 (`S4/condor/dfix/diag_plant`): negligible.
    - Unit tests (`test_chargeFlow.TestTransferReplicas`): the replica σ of `transferReplicas` and of
      `transferShift` against the spread over 60 independent samples of a toy, within ±25%. Planted defects
      (review mutants): acceptance denominators not resampled gives ratios 1.79 / 1.64, response not resampled in
      `transferShift` 2.91 / 3.81: both fail the tests.
- *D1 and D3, resolved, at 4M* (pilot, inspected; `S3/condor/dpilot/d_res_w1/d_res_w1.json`, 42 CPU-min, 5.4 GB;
  lab frame, eight parameters free): analysing power 0.015–0.031, sign agreement 0.509–0.513 (as predicted).
  σ per 100 fb⁻¹ of the R2 + jet-charge set, Δ / Re S / Im S: 0–100 GeV 0.097–0.100 / 0.071–0.092 / 0.038–0.050;
  100–200 GeV 0.070–0.098 / 0.042–0.051 / 0.037–0.039; 200–450 GeV Δ unconstrained, Re S 0.095–0.11; inclusive
  0.049 (W⁺), 0.065 (W⁻) / 0.032–0.037 / 0.024–0.027 (truth set Δ 0.0010–0.0015 inclusive). Prediction σ(Δ) ≈
  0.05–0.1: met. Template term about twice the data term (Δ 0.086–0.11 inclusive). Controls: P1 pull rms 0.98 and
  0.72, largest 2.5σ; plant Δ + 0.02 rms 0.74 and 0.95, largest 1.8σ: in the bands, met. D3 shower weights (FSR
  μ_R × ½, × 2; a_Lund ±), Δ shift and σ: inclusive W⁺ / W⁻ +0.031 ± 0.070 / −0.011 ± 0.089 (× ½), −0.022 ± 0.032
  / +0.001 ± 0.041 (× 2), −0.010 ± 0.017 / +0.019 ± 0.021 (a ↓), −0.070 ± 0.044 / −0.014 ± 0.055 (a ↑); per bin σ
  0.02–0.25 below 200 GeV and up to 0.8 at 200–450 GeV. Predicted 0.1–0.3: lower than predicted inclusively
  (0.017–0.09), none beyond 1.6σ. All ten weights (`drest1`, 15–31 CPU-min each): largest |shift/σ| over bins,
  charges and the three odd parameters 1.0–2.7 per weight (b_Lund ↑ Re S −0.25 ± 0.09 at 100–200 GeV, W⁻), as
  expected for about 24 values per weight; inclusive σ(Δ) of the shifts 0.005 (r_c) to 0.13 (b_Lund). The resolved
  charge set is not shower-limited at its statistical precision: no weight moves it beyond 2.7σ.
- *D1 and D3, boosted W (200–450 GeV), at 4M* (pilot, inspected; `S3/condor/dpilot/d_boost_w1/d_boost_w1.json`, 49
  CPU-min, 5.4 GB; 418k candidates per charge). Analysing power: one-point Qz with cos θ 0.002–0.003 (no Δ
  information, as round 4), Qdip with sin θ cos φ, sin θ sin φ 0.051–0.058 (κ = 0.3), declustering subjet charge
  0.028–0.032. σ per 100 fb⁻¹, Δ / Re S / Im S: κ = 0 W⁺ 0.23 / 0.059 / 0.045 (W⁻ withdrawn, below); κ = 0.3
  0.22–0.27 / 0.053–0.056 / 0.044–0.047; κ = 0.5 and κ = 1 withdrawn (noise-level Δ direction, below; they read
  0.37–0.48 / 0.086–0.097 and 0.46–0.47 / 0.11–0.12); declustering 0.19–0.23 / 0.083–0.091 / 0.083 (truth set 0.004
  / 0.002 / 0.002). Prediction Re S ≈ 0.05 at κ = 0.3: met (round 4:
  0.08–0.09). Permuted-charge control (the card's no-information control): every Δ, Re S, Im S of the permuted
  rows is inf, resolved and boosted (84 values): pass.
  - **σ(ρ₀₀) of the charge sets exceeds the even-only one** (0.0103–0.0181 W⁺, 0.0134–0.0277 W⁻ against 0.0089 =
    E's nominal × √2; review `20261216-wp3-charge-binning.md` item 1). Investigated (`S4/condor/diag/boosted`,
    `S4/results/`): it is real, not an artefact of the information matrix. (1) The even estimators depend on the odd
    parameters: their Jacobian columns of Δ, Re S, Im S differ from zero by up to 7σ, the same in two independent
    LHE-id halves (W⁻: Δ on P2 −7.3σ / −7.2σ; Re S on sDcos +6.4σ / +6.1σ (W⁺), −7.7σ / −6.3σ (W⁻); Im S on sDsin
    −5.2σ / −5.1σ (W⁺), +4.9σ / +6.3σ (W⁻)). The coupling comes from W → cs̄ (test suggested by the reviewer,
    `S4/scripts/diag_flavour.py`, one condor job; decays split by |V_d1Id| of the jet records, 50 replicas; z per
    entry): cs decays, Δ on P2 +11.1 (W⁺) / −12.0 (W⁻), Re S on sDcos and D_cos +15.4, +15.6 / −11.7, −12.3, Im S on
    sDsin and D_sin −12.2, −12.9 / +10.3, +10.7; ud decays at most 3.1 in any entry (Re S on P2 −3.1 / +2.5). The
    c quark is the fermion of W⁺ and the antifermion of W⁻, hence the sign flip: a label-blind energy flow is not
    symmetric between the c and the s prong. [I] Through the semileptonic c decays (energy lost to neutrinos) or the
    harder c fragmentation; test: cs decays split by a neutrino from the c-hadron decay (needs the hadron record;
    in the note's ideas list). The step-1 even-only bound assumes these columns vanish, so freeing Δ, Re S, Im S
    costs ρ₀₀, Re D, Im D precision. The coupling of Δ to P2 is about twice as large for W⁻ (z −7 against +4), which is why W⁻ loses more.
    (2) The cross information of the two independent halves, J_h0ᵀ C⁻¹ J_h1, has no template-noise bias and gives
    the same σ(ρ₀₀) (halves against quoted): W⁺ κ = 0 0.0135 / 0.0120, κ = 0.3 0.0134 / 0.0118, declustering 0.0106 /
    0.0103; W⁻ κ = 0 0.0219 / 0.0226, κ = 0.3 0.0171 / 0.0173, κ = 0.5 0.0255 / 0.0277, κ = 1 0.0245 / 0.0265,
    declustering 0.0133 / 0.0134. Planted defect: with the even rows' odd columns set to zero in both halves, the
    same computation gives 0.0089–0.0090 in every cell, the even-only value (`ana_halves_plant_boosted.txt`).
    Exception: W⁺ κ = 0.5 and κ = 1 (quoted 0.0157 and 0.0181), where the halves leave Δ unconstrained, fix it, and
    give 0.0090: there the excess rests on a Δ direction at the noise level (below). (3) 100 replicas instead of 20
    move the σ by at most 4%. So the quoted σ are right for the eight-parameter fit; the even-only bound holds only
    if Δ, Re S, Im S are fixed.
  - **The even-only results are conditional on the MC's Δ, Re S, Im S** (review item 11). Every even-only fit (A,
    E, C2's hadronic σ, the boosted step-1 read) fixes the odd parameters at r_gen, and the coupling above moves its
    even parameters when the true odd ones differ. Shift of the fit per unit change of the true odd parameter,
    −(J_eeᵀC⁻¹J_ee)⁻¹J_eeᵀC⁻¹J_eo from the dumped Jacobians (`S4/scripts/ana_bias_sum.py`, `S4/results/
    ana_bias_sum.txt`; ± from the 100 replicas). r_gen has Δ −0.26 (W⁺), +0.26 (W⁻), Re S ±0.03 boosted, so a
    CP-symmetric change has δ(W⁻) = −δ(W⁺); "summed" is the charge-summed fit for such a change, per unit δ(W⁺).
    Boosted nominal set (E3d, 200–450 GeV): ρ₀₀ per unit Δ +0.033 ± 0.006 (W⁺), −0.053 ± 0.005 (W⁻), summed
    +0.043 ± 0.004 (−0.010 ± 0.004 for a same-sign change); Re D per unit Re S −0.058 ± 0.006, +0.064 ± 0.006, summed
    −0.061 ± 0.004; Im D per unit Im S −0.042 ± 0.006, +0.046 ± 0.006, summed +0.002 ± 0.004 (Im S keeps its sign under CP,
    ρ⁻_{λλ'} = ρ⁺_{−λ,−λ'}, so its CP-symmetric change is the same-sign one); ρ₀₀ per unit Re S −0.012 / +0.020,
    summed −0.016 ± 0.004; the other entries ≤ 0.007. For a CP-symmetric change the two charges' terms add for Δ and
    Re S and cancel for Im S (computed, not inferred). Resolved R2 (lab), summed, per pT bin 0–100 / 100–200 / 200–450 / all: ρ₀₀ per
    unit Δ +0.022 / +0.023 / +0.063 / −0.009 (± 0.004–0.012); Re D per unit Re S −0.052 / −0.064 / −0.081 / −0.033
    (± 0.006–0.011). Scale: a change of 0.01 in Δ moves the boosted ρ₀₀ by 0.0004 (σ 0.0063 per 100 fb⁻¹), so the
    conditioning matters only for models whose odd parameters differ from the MC's by ≳ 0.05; a combined even + odd
    fit, or a systematic on Δ, Re S, Im S, takes it through these numbers. The resolved inclusive ρ₀₀ entry
    (−0.009) has the other sign from every bin: the inclusive fit is not the mix of the bins' fits, so a binned
    measurement takes the per-bin numbers. [I] The bin shares move with the parameters, and that term (the spread of
    the bin means times the shares' slopes) enters the inclusive Jacobian of every column (review item 12); test:
    the inclusive response's Jacobian evaluated at each bin's r_gen.
  - *For the note's ideas list* (writer): the mechanism of the c-quark coupling of the label-blind even estimators
    (semileptonic c decays or c fragmentation), tested by splitting W → cs̄ by a neutrino from the c-hadron decay;
    and whether a c-tag veto or a flavour-split response removes the conditioning on the odd parameters.
  - **Some odd constraints are at the noise level.** The smallest noise-whitened eigenvalue of the debiased
    information (the Δ direction, which mixes in ρ₀₀) is 5.2, 5.5, 2.0, 1.2, 12 (W⁺: κ = 0, 0.3, 0.5, 1,
    declustering) and 2.1, 3.8, 1.25, 1.6, 8.4 (W⁻); the rule keeps a direction above 1, and with the three odd
    columns replaced by template noise it keeps one in 0–3% of 100 realisations (`ana_null3_boosted.txt`). The
    halves give Δ unconstrained for W⁺ κ = 0.5 and κ = 1. So the odd σ of W⁺ κ = 0.5, 1 and of W⁻ κ = 0, 0.5, 1 rest
    on a direction only 1.2–2.1× its noise: **not measured precisions, withdrawn** (they stay in
    `result_wp3_charge.json` and are not to be quoted; no note script reads that file); so is σ(ρ₀₀) of W⁺ κ = 0.5
    and 1 (0.0157, 0.0181), which rests on keeping that Δ direction (the halves fix Δ and give 0.0090). κ = 0.3 (λ
    5.5 / 3.8) and the declustering set (12 / 8.4) are well above it. Decision (lead, `Vpol_tt_semi_QUESTIONS.md`):
    the rule stays at crit = info − noise (a false keep inflates σ, conservative; a higher threshold drops real
    λ ≈ 3 parameters and understates σ); where a precision rests on a parameter with 1 < λ < 3, its false-keep rate
    is stated: 0–3% for the D1 charge structures (boosted and resolved, `ana_null3_{boosted,resolved}.txt`), 10–27%
    for A's azimuth-turned R2. Resolved D1 cells with 1 < λ < 3: 0–100 GeV (λ 2.45 W⁺, 1.55 W⁻) and 200–450 GeV
    (Re S, λ 2.7 W⁺, 1.3–1.9 W⁻; Δ already unconstrained there; `lam_resolved.txt`).
  - Plant Δ + 0.02: pull rms 1.26 (W⁺), 0.73 (W⁻), largest 2.6σ: met.
  - **Null P1 − P0.** W⁺: rms 1.71 outside the band [0.61, 1.45], largest 3.9σ (p 0.003): the rows are Re D −2.6 to
    −3.9σ in four of five sets and Re S +2.2 to +2.8σ, which follow from Re D (replica correlation −0.50 to −0.76),
    with the truth set unmoved. This is the open P1 − P0 Re D offset of the step-1 read (`step1_read.md`: −3.1σ in
    every Re D set; P0 alone runs the weight block), seen again, now for W⁺; it is not new and stays the lead's
    question. Without the Re D rows the rms is 1.42 against [0.60, 1.46]; without Re D and Re S 1.23 against
    [0.56, 1.49]. Rows the Re D offset does not explain: κ = 1 Re S −2.2σ and Im D +2.7σ; Im S +2.0σ, +2.1σ, +2.7σ
    (κ = 0.3, 0.5, declustering, correlation with Re D ≤ 0.15): within what 40 pulls give (largest-pull p 0.11).
    **W⁻ fails on the low side**: rms 0.578 against [0.590, 1.487] (P(rms ≤ 0.578) = 0.022), without Re D 0.505
    against [0.576, 1.489]. Test of the σ (`S4/scripts/pe_shift.py`, one condor job): the shift on 10 disjoint
    LHE-id parts (each with its own response) against the full-sample replica σ: spread / √10 / σ, rms over the even
    parameters and sets, 1.06 (W⁺) and 1.17 (W⁻), MAD-based median 0.99 and 1.03; the parts' own null pulls have rms
    1.08 (W⁺) and 1.20 (W⁻). So the σ are not too large for W⁻; its full-sample shifts are small (even rows without
    Re D: rms 0.57, where the 10 parts give 1.20): a low fluctuation of this one sample, at p 0.022, not a defect of
    the σ that the test can find.
  - **FSR moves the charge flow's Re S by several σ**: μ_R × ½,
  κ = 0.3, −0.076 ± 0.029 (W⁺) and +0.109 ± 0.023 (W⁻), × 2 +0.041 ± 0.015 and −0.061 ± 0.013; κ = 0 −0.028 / +0.093,
  κ = 0.5 −0.18 / +0.21. Opposite signs for the two charges, as a change of the charge estimators' offsets would
  give, larger than the statistical σ per 100 fb⁻¹ (0.055): the jet charge's mean at fixed state depends on
  the radiation (the offset c of the response), and an analysing power of 0.05 turns a small offset into a large
  Re S. Evidence: the two charges are independent events, and an offset change moves them oppositely (the jet's
  total charge enters with the W charge), a slope change alike (the fermion's charge difference has one sign).
  The charge-even part (W⁺ + W⁻)/2 is consistent with zero, the odd part (W⁻ − W⁺)/2 is not (μ_R × ½ / × 2):
  κ = 0 +0.033 ± 0.018 / −0.013 ± 0.010 against +0.060 ± 0.018 / −0.035 ± 0.010; κ = 0.3 +0.017 ± 0.019 /
  −0.010 ± 0.010 against +0.092 ± 0.019 / −0.051 ± 0.010; κ = 0.5 +0.012 ± 0.043 / −0.018 ± 0.023 against +0.193 ±
  0.043 / −0.105 ± 0.023; declustering −0.008 ± 0.027 / +0.001 ± 0.012 against +0.044 ± 0.027 / −0.029 ± 0.012 (κ =
  1: even +0.120 ± 0.059, odd +0.006 ± 0.059, the one set where neither dominates). A slope change alone would
  need slopes changed by several hundred percent for these odd parts. Prediction (FSR σ(Δ) 0.07–0.15, Re S not
  predicted): σ(Δ) 0.17–0.42 (higher). The declustering set moves
  least (−0.052 ± 0.044 / +0.036 ± 0.032). FSR also moves Δ (κ = 0.3, W⁻: −0.98 ± 0.29 under μ_R × ½, +0.51 ±
  0.16 under × 2). The eight fragmentation weights (`drest2`): largest |shift/σ| 1.6–2.6 each (b_Lund ↓ Δ +0.44 ±
  0.17, W⁻, κ = 1; κ = 0.3 at most 2.2σ), none beyond what about 30 values per weight give by chance. **Only FSR shifts the boosted
  charge flow beyond 3σ.**
- *Read-in findings* (writer, 2026-12-17; scratch `scratch_claude/writer/ana_delta_source*.{py,txt}` from wp3d's
  `diag_boosted.npz`, quoted in the note as `\prvWpdDeltaSourceZeroed`): with the even–odd block of the information
  zeroed, σ(Δ) of the boosted κ = 0.3 set is 0.22 (W⁺) / 0.26 (W⁻); with the even rows alone Δ is unconstrained, so
  the charge-flow rows carry Δ and the even rows only sharpen it through the coupling. [I] The FSR response of Δ is
  not a mirror image between the charges (−0.98 ± 0.29 against a smaller W⁺ shift), beyond what CP of the shower
  predicts; test: reweight W⁺ by the CP image of W⁻'s hard-process angles and compare the two responses. Not in the
  note: for κ = 0.3 W⁺ the FSR μ_R × ½ weight moves the fitted ρ₀₀ by −0.052 ± 0.006, against −0.020 ± 0.002 for the
  truth set, an estimator response 2.6 times the truth's.
- *Follow-up*: compute the Δ-source decomposition with a repository script into the result file (it is quoted from
  scratch now), then drop the `\quoted` marker.
- *Result file*: `result_wp3_charge.json` (`chargeRead.py combine` over the eight runs: sections `resolved top`,
  `resolved lab`, `boosted lab`; per key σ, template σ, analysing power, nominal fit, every shift with σ; the
  pseudo-sample spreads; the control and plant pull statistics). Cost of D: 8 jobs, 4.0 CPU-h, at most 8.1 GB.
- *Review answers* (wp3d, review `20261216-wp3-charge-binning.md`): 15 condor jobs (`S4/condor/`: diag 3, dfix 6,
  peshift 1, peRepart 2, absy2 2, flavour 1), 1.9 CPU-h; the scripts in `S4/scripts/`, the offline analyses in `S4/results/`. New
  options: `chargeRead.py --hold-response`, `resolvedRead.py --split-control`; `partOf` moved to `records`.

## E. Binning in m(tt̄), W momentum, rapidity and topology
- *Definition.* One-dimensional bins first (the other variables integrated): LHE pT(W_had) [0, 100, 200, 300, 450,
  ∞) GeV; |y(W_had)| [0, 0.8, 1.6, 2.4); m(tt̄) [< 400, 400–500, 500–700, > 700] GeV; topology: resolved (t1r),
  boosted W (t1), boosted top (t1, AK8 pT > 400 GeV, three-subjet records). Per bin: σ per 100 fb⁻¹ of the even and
  (D) odd parameters for the candidate sets, the shift σ at 4M and the tier-1 shifts, ε against the bound (B).
- *Prediction.* σ ∝ 1/√N_bin at fixed ε; shifts per bin unknown. Cross-check: the boosted category on the resolved
  sample cut at LHE pT(W_had) > 200 GeV against the boosted sample (same physics, other LHE events, unpaired; plan
  4.5 item 6): equal within σ.
- *Validation.* Known answer: the combination of the bins weighted by each bin's share of the inclusive events,
  against the inclusive fit, for the hard-process truth set (response close to identity), with their expected
  difference computed and stated (the inverse-variance combination is not a known answer: ρ and ε vary across bins,
  review item 11). Input check (not a validation): overlapping bin edges are refused.
- *Cost.* About 15 core-h (reruns of A, B, D with bin options).

### E as run (wp3e, 2026-12-16; card written before the runs)
- *Definition as run.*
  - **Bins** (each run also reads the whole range of its variable, with the shared replicas): resolved (t1rP0, A's
    selection, |η(W)| < 2.4, all pT unless binned): pT [0, 100, 200, 300, 450, ∞) GeV; |y| [0, 0.8, 1.6, 2.4); m(tt̄)
    [0, 400, 500, 700, ∞) GeV. Boosted W (t1P0, `pairBenchmark.baseSelection`, 200 ≤ pT < 450 GeV): pT [200, 300,
    450); |y| as resolved; m(tt̄) [0, 600, 750, ∞) GeV (m(tt̄) < 500 GeV holds 0.2% of the boosted W: the card's
    lower bins are empty there, so the boosted edges are chosen to split the populated range).
  - **Sets**: resolved R2 and the truth set (R1 dropped: A showed it is not usable); boosted, the candidate sets
    one-point jet axis (nominal), declustering pair frame, E2C n = 1 all spectrum + alignment, and the truth set.
    Even parameters only: the odd ones belong to D (`chargeRead.py` has no bin option, and is not E's to change).
  - **r_gen per bin**: the production ρ of all LHE events of the bin (resolved: `resolved.productionRho`; boosted:
    `pairBenchmark.binsOf`, the bin within 200–450 GeV and |η| < 2.4, both charges averaged).
  - **Variations per bin** (100 replicas, seed 23, response resampled; σ per 100 fb⁻¹ as A): the P1 control with a
    +0.02 ρ₀₀ hp plant (the shift σ and the null), H0, H1, P5, P6 (the largest tier-1 shifts of A and of the boosted
    read), and, resolved only, the FSR weights `fsrdefhi`, `fsrdeflo` (pairBenchmark has no weights option).
  - **ε per bin**: `informationRead.py resolved --bins` (exists) and, boosted, `boostedRun` with the same bins
    (`binsOf`).
  - **Topology cross-check** (plan 4.5 item 6): `pairBenchmark.py` (boosted selection, inclusive 200–450 GeV) on
    t1rP0 against t1rP1 (control), t1rH0, t1rH1, t1rP5, t1rP6, compared unpaired with the same read on t1P0.
  - **Boosted top**: left out (reason under *Result*).
- *Prediction* (written before any E run). R_b = σ_b √(Y_b / Y_all) / σ_all (Y: candidates per 100 fb⁻¹; R_b = 1 is
  the 1/√N scaling at fixed ε, R_b² = ε_all / ε_b per event).
  - Resolved pT: the bins 0–100 and 100–200 GeV reproduce A's numbers exactly (same rows, r_gen and seeds: σ R2 ρ₀₀
    0.0047, 0.0033; every shift and its σ). From A, R_b(ρ₀₀) = 1.35, 0.89 and 0.65 for 0–100, 100–200, 200–450: the
    scaling fails in pT by these factors because the per-event information grows with pT. 200–300 and 300–450
    GeV: R 0.65–0.85 and 0.45–0.7 (A's 0.65 for both together); ≥ 450 GeV: fewer than 1% of the candidates (the two
    quarks merge into one AK4 jet), σ > 0.02.
  - Resolved |y|: R = 1.0 ± 0.2 in the two central bins; 1.6–2.4: 1.0–1.4 (jets beyond |η| 2.5 cut the decay range).
    Resolved m(tt̄) (correlated with pT): < 400 GeV R 1.2–1.4 (like 0–100 GeV), 400–500 1.0–1.3, 500–700 0.85–1.1,
    > 700 0.65–0.9.
  - Boosted: pT 200–300 R 1.0–1.15, 300–450 0.8–0.95 (the jet keeps more of |cos θ*| at higher pT); |y| and m(tt̄)
    R = 1.0 ± 0.15. The whole range of every boosted run reproduces the step-1 4M shifts of the nominal set exactly
    (same rows and r_gen): P5 −0.0286, P6 +0.013, H0 +0.034, H1 −0.058, P1 Re D −0.0103.
  - Shift σ at 4M (paired): f × σ₁₀₀,b × √(100 fb⁻¹ / L_MC), with f = 0.9–1.4 resolved (A: 0.91–1.38 over its bins;
    L_MC 24.8 fb⁻¹) and 1.0–1.3 boosted (step 1: 1.15; L_MC = 4.0M / 11.86 pb = 337 fb⁻¹).
  - Tier-1 shifts per bin: unknown beyond the two reproductions above.
  - Cross-check: the t1rP0 boosted read (about 1/14 of t1P0's luminosity) gives σ₁₀₀ and yields equal to t1P0's
    within their errors (yield: the two samples' 200–450 GeV cross sections agree if t1P0's generator filter is fully
    efficient there), and shifts equal within the unpaired σ (pull rms within the null band over the 4 × 3 × 3 pulls).
- *Validation.*
  - **Known answer (review item 11)**, `binningCheck.py` on each read's JSON, every variation but the plants. Per
    bin the read fitted the variation's truth-set mean exactly (five harmonics, five free parameters), so the mean is
    m_b(r_b + shift_b) of the bin's response model; the inclusive mean is the yield-weighted mean of the bin means
    with the variation's shares s_b^v; solving the inclusive model for it rebuilds the inclusive shift. Expected
    difference to the read's inclusive shift: **0 to the fit tolerance (< 10⁻⁵)**, for every variation and parameter.
    The event-share combination Σ s_b^0 shift_b differs from the inclusive shift by the bins' responses (their weight
    is s_b J_b, not s_b) and by the change of the shares (s^v − s^0): that difference is computed by the same rebuild
    and quoted, not assumed zero; [I] its size is up to about a third of the spread of the bin shifts. The bin
    variable is recomputed from the LHE four-vectors in the check (own formulas). Planted defects that must fail
    (> 10⁻⁴): the nominal shares in place of the variation's (fails where the shares move: H1, the FSR weights), the
    shifts of two bins exchanged, the last bin dropped.
  - Injected truth (+0.02 ρ₀₀, hp, on P1) recovered in every bin (`plantControl`); the P1 null by `pullControl` over
    bins × sets × parameters.
  - Input check: edges not strictly increasing are refused (`binsOf`; resolvedRead takes the edges as given).
  - Regression of the pairBenchmark change: without `--bins` the output equals that of the code before the change.
- *Cost* [E]: resolved 6 jobs (3 variables × {P1 + plant + FSR weights; H0, H1, P5, P6}), boosted 6 jobs, the
  cross-check 1 job, ε 2 short jobs; sized from the quick runs below, at most 10 core-h (lead's cap).
- *Known-answer run* (local, `VPOL_QUICK=1`, 20 replicas; `SE/quick/`, SE = `/uscms_data/d3/srothman/vpolgen/
  scratch_claude/wp3e/`):
  - Regression: `pairBenchmark.py t1P0 --variations t1P1` without `--bins` after the change equals the run before it
    in every σ, shift, shift σ and replica (260 numbers, largest difference 0).
  - Boosted pT bins (t1P0 against t1P1 + plant, 4 sets): R(ρ₀₀, nominal set) 1.04 (200–300 GeV) and 0.86 (300–450),
    prediction 1.0–1.15 and 0.8–0.95: met (jet counts as the yield proxy). The whole range repeats the unbinned σ
    (0.00631). Null: 84 pulls, rms 0.96 (band 0.55–1.50), largest 2.24 (p 0.42). Plant: 54 pulls, rms 0.86, largest
    2.0 (p 0.65); recovered 0.0183–0.0220 in single bins (σ ≈ 0.001–0.002 at 1/10). Cost 354 CPU-s, 2.7 GB.
  - Resolved m(tt̄) bins (R2, P1 + plant + FSR weights): R(ρ₀₀) 1.34, 1.11, 0.93, 0.76 (< 400, 400–500, 500–700,
    > 700 GeV), predictions 1.2–1.4, 1.0–1.3, 0.85–1.1, 0.65–0.9: all met. Plant recovered 0.0192–0.0203, 25 pulls
    rms 1.01. Cost 270 CPU-s, 2.1 GB.
  - Known answer: rebuilt − inclusive ≤ 2.5 × 10⁻¹⁴ for every parameter (boosted t1P1; resolved t1rP1, `fsrdefhi`,
    `fsrdeflo`): met (< 10⁻⁵). Planted defects, largest |rebuilt − inclusive|: nominal shares 2.1 × 10⁻⁴ (boosted
    P1), 4–9 × 10⁻⁵ (resolved: the shares move by 0.0003–0.0019 only); two bins swapped 1.4–5.6 × 10⁻³; last bin
    dropped 0.025–0.095. Every defect exceeds the pass tolerance (10⁻⁵) by ≥ 4×, but the nominal-shares defect stays
    below the 10⁻⁴ I wrote for "fail" in the resolved P1 and weight runs: the written fail level was a guess; the
    discriminating comparison is against the identity's 10⁻¹⁴.
  - Cross-check (t1rP0 boosted read, 6159 W jets at 1/10): σ(ρ₀₀, nominal) 0.00614 against t1P0's 0.00631; null on
    t1rP1 28 pulls rms 0.78 (band 0.47–1.61). ε per |y| bin (boosted, t1P0): truth harmonics 0.97–1.00 of the bound
    in every bin, nominal set ρ₀₀ 0.59, 0.61, 0.65.
  - First pilot (resolved, P1 + plant + the two FSR weights in one job) held at 7.5 GB (`PSWeight` matrix with two
    samples loaded): weights moved to their own job, memory 8 GB.
- *Known answer at 4M* (decided after the pilots, before the rest was read; no condor): `binningCheck.py` with
  `VPOL_QUICK=1` on the 4M read files, i.e. the bins' response models and the variation's shares from the 1/10
  subsample, the bin shifts and r_gen from the 4M read. Not exact any more: prediction |rebuilt − inclusive| <
  0.1 σ_incl (the inclusive shift's statistical σ) for every variation and parameter, from the ~3% noise of the
  quick models times the spread of the bin shifts; the swapped-bins and dropped-bin defects must exceed it.
- *Result* (condor, 4M, 100 replicas; `vpolresults/result_wp3_binning.json`, written by `binningSummary.py` from
  `SE/condor/{epilot_b,epilot_r2,erest_r,erest_b,erest_i}/`; tables `SE/results/summary.txt`). R = σ_b √(Y_b/Y_all)
  / σ_all; f = paired σ of the P1 shift / (σ₁₀₀ √(100 fb⁻¹ / L_MC)); shifts of ρ₀₀ against P0 with their paired σ.
  - **Reproductions** (predicted exactly, met exactly): the resolved bins 0–100 and 100–200 GeV equal A's run in
    every σ, shift and shift σ (difference 0); the whole range of every boosted run equals the step-1 4M shifts of the
    nominal set (P5 −0.0286, P6 +0.0134, H0 +0.0339, H1 −0.0577, P1 Re D −0.0103); the ε of the whole ranges equal
    B's (boosted 0.61 / 0.84 / 0.67, I_bound/I_parton 0.10).
  - **σ per 100 fb⁻¹ and R**, ρ₀₀ (Re ρ₊₋, Re D in brackets for R). Resolved R2: pT 0–100 0.0047 (R 1.38), 100–200
    0.0033 (0.90), 200–300 0.0055 (0.68; 0.77, 0.62), 300–450 0.0112 (0.59; 0.81, 0.53), ≥ 450 0.059 (0.08% of the
    yield), all 0.0024; |y| 0–0.8 0.0036 (1.11), 0.8–1.6 0.0038 (0.96), 1.6–2.4 0.0063 (0.83); m(tt̄) < 400 0.0079
    (1.30), 400–500 0.0045 (1.11), 500–700 0.0038 (0.95), > 700 0.0048 (0.78). Boosted nominal one-point
    (declustering and E2C n = 1 within 3% of it in every bin): pT 200–300 0.0073 (1.04), 300–450 0.0124 (0.87),
    all 0.0063; |y| 0.0088 (1.03), 0.0106 (0.99), 0.0176 (0.98); m(tt̄) < 600 0.0189 (1.21), 600–750 0.0101 (1.03),
    > 750 0.0089 (0.93). Every prediction is met except two:
    - **resolved |y| 1.6–2.4: R 0.83 against 1.0–1.4** (missed; the 1/√N scaling is wrong in the other direction
      from my prediction). The truth set has R 1.05 there (the bound per event does not change); R2's per-event
      information is higher. Test run (`SE/tools/absy_matched.py`, quick): the forward candidates have a higher mean
      pT (130 against 112 GeV in 0–0.8) and more matched pairs (0.75 against 0.70); on matched candidates alone R is
      0.90. The pT mix is not the cause: inside one pT bin, with r_gen of each |y| bin taken at the same pT
      (`S4/scripts/absy_fixedpt2.py`, two condor jobs; r_gen ρ₀₀ 0.41–0.43 and 0.50–0.52) R of the forward bin stays
      0.81 (0–100 GeV) and 0.89 (100–200 GeV), the truth set's 1.08 and 0.99 (a first run with the all-pT r_gen,
      `absy_fixedpt.py`, gave 0.81, 0.90, 1.09, 0.98), with the matched
      fraction flat across |y| there (0.59–0.65, 0.79–0.80). So R2 gets more of the bound per event forward at fixed
      pT (ε rises with |y|, below), with Re ρ₊₋ the other way (R 1.32, 1.31). [I] At fixed pT the forward W is more
      energetic (E ∝ cosh y, 3× at |y| = 2), and its jets' angles are measured better; test: R of |y| bins at fixed W
      energy instead of fixed pT. Not run: the bin choice does not depend on it.
    - **boosted m(tt̄) < 600 GeV: R 1.21 against 1.0 ± 0.15** (0.06 above the edge, within the ±7% noise of an R). The
      truth set has R 1.13 there: the per-event bound itself is lower (these W sit at the low end of 200–450 GeV);
      the estimators add 7%.
    The pT dependence is the strong one in the resolved category (R 1.38 → 0.59 from 0–100 to 300–450 GeV), and
    m(tt̄) follows it; in the boosted range every variable moves R by at most ±20%.
  - **ε per bin** (`informationRead`, ρ₀₀ / Re ρ₊₋ / Re D). Resolved R2: pT 0.09, 0.27, 0.46, 0.49 (0–100 … 300–450),
    0.22 (≥ 450); |y| 0.15, 0.21, 0.29; m(tt̄) 0.11, 0.15, 0.21, 0.30 (ρ₀₀). Boosted nominal: pT 0.59 / 0.83 / 0.64
    (200–300) and 0.70 / 0.84 / 0.74 (300–450), I_bound/I_parton(ρ₀₀) 0.094 and 0.143; |y| 0.60, 0.61, 0.64; m(tt̄)
    0.52, 0.59, 0.65. The truth harmonics reach 0.95–1.00 of the bound in every bin (none above 1).
  - **Shift σ at 4M** (P1, paired): resolved R2 ρ₀₀ 0.013, 0.008, 0.010, 0.022, 0.17 (pT bins), 0.006 (all); |y|
    0.009, 0.010, 0.015; m(tt̄) 0.021, 0.010, 0.009, 0.010. f(ρ₀₀) 0.87–1.43 (prediction 0.9–1.4: three bins at the edges,
    200–300 GeV 0.87 and 0–100 GeV 1.41, ≥ 450 1.43; each f known to ±7%). Boosted nominal: 0.0040, 0.0067 (pT),
    0.0054, 0.0059, 0.0115 (|y|), 0.0129, 0.0060, 0.0053 (m(tt̄)), 0.0033 (all); f(ρ₀₀) 0.97–1.25 (prediction 1.0–1.3: met;
    the whole range 0.97; Re ρ₊₋ down to 0.82).
  - **Validation.** Nulls (`pullControl` over bins × sets × parameters, truth rows left out): resolved rms 0.93, 1.07,
    1.00 (pT, |y|, m(tt̄)), largest p 0.61–0.92: pass. Boosted rms 1.30, 1.05, 0.99 (bands 0.62–1.42, 0.67–1.36),
    largest pulls 3.10, 3.41, 3.10 (p 0.06, 0.03, 0.08): every pull above 2.4 is the known P1 − P0 Re D offset of
    step 1 (2.6), now seen per bin: −0.0108 ± 0.0037, −0.0096 ± 0.0058 (pT); −0.0147 ± 0.0043, −0.0070 ± 0.0057,
    −0.0026 ± 0.0090 (|y|); −0.015 ± 0.009, −0.010 ± 0.005, −0.010 ± 0.005 (m(tt̄)): flat in pT and m(tt̄), larger
    centrally in |y| (χ² of a constant 2.1 for 2 dof: no significant dependence). Plants (+0.02 ρ₀₀ on P1): ρ₀₀
    recovered in every bin and set (resolved 0.0200–0.0202; boosted rms 0.83–0.96); one outlier, resolved m(tt̄)
    500–700 GeV Im ρ₊₋, +1.3 × 10⁻⁴ ± 0.4 × 10⁻⁴ (3.6; largest-pull p 0.008), i.e. 0.65% of the plant leaking
    into Im ρ₊₋, 0.04σ of the shift. Test (`resolvedRead.py --split-control`: t1rP0 split by LHE id, `records.partOf`,
    K = 2; the response from half 0, the control and the plant on half 1, `S4/condor/dfix/e_split_mtt`): the leak is
    −0.9 × 10⁻⁴ ± 0.7 × 10⁻⁴ (−1.4σ), the control's pull rms 0.76 in [0.66, 1.36], the plant's 0.77 in [0.65, 1.38]
    (largest 1.5σ, p 0.93), ρ₀₀ recovered 0.0195–0.0202. A leak intrinsic to the fit would have reappeared at
    +1.3 × 10⁻⁴ (3.3σ from the split's value). So it is tied to P1: a difference of the P0 and P1 responses (a slope,
    since an offset cancels in plant − control) or a fluctuation of the P1 run (p 0.008 for the largest of 25
    pulls). The Re D offset of P1 − P0 is an offset and does not explain it; which of the two it is stays open.
  - **Known answer** (review item 11). Exact on the subsample (above). At 4M with the quick models: |rebuilt −
    inclusive| / σ_incl 0.02–0.87 over the 28 variation × read pairs (median 0.27; worst t1rH0 m(tt̄) 0.87, t1rH1
    |y| 0.62): **the prediction (< 0.1σ) failed**: the quick models and shares carry more noise than I estimated
    It is approximation noise, not a code difference: the exact check at 4M (one condor job on the resolved
    m(tt̄) weight read, full models and shares) gives |rebuilt − inclusive| 4 × 10⁻¹⁴ and 6 × 10⁻¹⁴ for μ_R ×
    ½ and × 2, where the quick models gave 0.49σ and 0.40σ. Defects at 4M (resolved m(tt̄), quick models): swapped bins 11.3, 4.0,
    3.7, 2.4σ and dropped bin 9.3, 4.0, 1.0, 0.9σ for H0, H1, P5, P6, against 0.87, 0.59, 0.08, 0.56σ without a
    defect: above it in all eight cases, by less than a factor 2 only for the dropped bin on P6. **The event-share combination** differs from the inclusive shift by up to −0.0074
    (t1rH0 resolved pT) and −0.0065 (t1rH1), 3.1 and 2.8 in units of the inclusive shift's statistical σ (a scale:
    the two combinations use the same rows, so the difference is deterministic), where the truth set's bin shifts
    change sign across the bins (t1rH1 ρ₀₀: +0.024, −0.023, −0.001, +0.043 from 0–100 to 300–450 GeV, +0.225 above
    450 GeV); for ρ₀₀ by less than 0.3 of that σ for every Pythia variation and weight. Over the other parameters it
    is larger: Re ρ₊₋ −3.27 (pT) and −2.25 (m(tt̄)) for t1rH1, −1.34 and −0.65 for t1rP6, +0.50 and −0.61 for the
    FSR weights; −1.61 (ρ₀₀) and −1.31 (Re D) for boosted t1H0 pT.
    The rebuild (shares and responses of the bins) accounts for each to the quick-model noise.
    So the inclusive shift of a variation whose effect changes across the bins is the response-weighted, not the
    event-weighted, mean of the bin shifts, as review item 11 expected.
  - **Shifts per bin** (ρ₀₀, ± ≈ the f-scaled σ). Resolved R2, pT 0–100 / 100–200 / 200–300 / 300–450 GeV: H0
    −0.079 / +0.008 / +0.009 / +0.052; H1 −0.116 / −0.006 / +0.040 / +0.104 (±0.01–0.02); P5 +0.018 / +0.007 /
    −0.020 / +0.021; P6 −0.037 / −0.002 / −0.018 / +0.029. |y| bins: H1 −0.088 / −0.017 / −0.004, H0 −0.052 / −0.019
    / −0.009 ([I] following the low-pT candidates, which are central), P6 −0.016 /
    −0.021 / −0.007. m(tt̄) < 400 / 400–500 / 500–700 / > 700: H1 −0.096 / −0.066 / −0.035 / +0.018, H0 −0.072 /
    −0.055 / −0.004 / +0.002, P6 −0.022 / −0.026 / −0.003 / −0.018, FSR μ_R × ½ +0.027 / +0.020 / +0.017 / +0.018
    (inclusive +0.019 ± 0.004), × 2 −0.015 / −0.007 / −0.009 / −0.006. Boosted nominal set, pT 200–300 / 300–450:
    H0 +0.037 / +0.078, H1 −0.072 / +0.019, P5 −0.034 / −0.016, P6 +0.014 / +0.016 (± 0.004–0.007); declustering
    H1 +0.028 / +0.071, E2C n = 1 H1 −0.033 / +0.053. |y| 0–0.8 / 0.8–1.6 / 1.6–2.4: H1 −0.066 / −0.064 / −0.014,
    P5 −0.045 / −0.019 / +0.006 (± 0.005–0.012). m(tt̄) < 600 / 600–750 / > 750: H1 −0.152 / −0.068 / −0.008, P5
    −0.052 / −0.038 / −0.017. Read: the model shifts are not uniform across bins; the Herwig shifts of every set
    change by up to 0.22 (resolved) and 0.14 (boosted) across pT and m(tt̄) and the boosted P5 (CR2) shift falls by a factor 3 from low to high
    m(tt̄) and to zero at forward |y|. A single inclusive number per variation hides this, and a binned
    measurement needs the model uncertainty per bin.
  - **Topology cross-check** (boosted read of t1rP0, 200–450 GeV, 1/14 of t1P0's luminosity, against t1P0,
    unpaired): σ₁₀₀ ratio 0.99–1.00 for every set and parameter, yield ratio 1.0008 ([I] t1P0's generator filter is fully
    efficient in 200–450 GeV); 40 shift pulls (5 variations × the 3 reconstructed sets × their even parameters) rms 1.14,
    largest −2.30 (H0 ρ₀₀ nominal set: +0.003 ± 0.013 against +0.034 ± 0.004). The ρ₀₀ pulls of the nominal set are
    all negative but H1's (they share t1rP0's events, so they are correlated). Judged against independent pulls
    (`nullOfPulls` needs paired replicas, and the two reads are unpaired): rms band [0.78, 1.22] for 40, largest-pull
    p 0.58; correlation only widens the band, so passing the independent one is the stricter test: pass, equal
    within σ.
  - **Boosted top: left out.** The tier-1 three-subjet records (`_top3`) carry the W pair chosen by the mass closest
    to M_W (correct in 50% of the jets with AK8 pT > 400 GeV and m₃ 140–200 GeV, quick count) or by the true b quark
    (69%), not by a b tag. A realistic read needs records regenerated with a b-tag choice, a new selection and
    the estimator wiring in the read: not cheap.
  - **Cost.** 9.25 core-h of the 10 (resolved 3.59, boosted 5.05 incl. the cross-check, ε 0.52, one held start
    0.05, the exact check 0.04); peak memory resolved 8.0 GB (requests 10 GB), boosted 5.3 GB (8 GB), ε 6.7 GB
    (7 GB), exact check 6.9 GB (9 GB).
    Disk under SE: about 0.1 GB.

## Budget
| Study | Core-h [E] |
|---|---|
| A | 15 |
| B | 2 |
| C1, C2 | 3 |
| C3 | 5 |
| D | 10 |
| E | 15 |
| total | about 50 |
A, B, C1, C2 (about 20) within the 50 core-hours; C3 after A and the lead's word on its new scope; D and E asked for
with their measured costs after A.

**Measured** (2026-12-16): A 3.4 CPU-h (15 jobs of 9–11 min, at most 5.5 GB), B 0.13, C1 0.8 (4 jobs), C2 local,
C3 2.7 (14 jobs); about 7 core-h used of the 50. From these: D (D1 sets on P0 and six variations, boosted and
resolved, D3 weights; D2's transfer response local first) about 4–6 core-h; E (A's read with the |y| and m(tt̄)
bins and B per bin: 2 × 15 resolved jobs plus the boosted reruns) about 8–10 core-h.

**Result files for the note** (all in `vpolresults/`, written with `anResults.writeResult`, meta naming the script,
samples, quickStride and the input files): `result_wp3_resolved.json` (A), `result_wp3_information.json` (B,
boosted, resolved, decomposition), `result_wp3_calibration.json` (C1 under key C1, C2 under C2),
`result_wp3_top.json` (C3).
