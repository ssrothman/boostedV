# Vpol_tt_semi: plan (review round 2)

Study: W spin-density matrices in semileptonic tt̄ (W_had 8, W_lep 8, joint WW 64 = 80 parameters, imaginary parts
included), towards a complete Run 3 measurement minus unblinding. Source: `notes/Vpol_AN/human-review-2.md`; user answers
2026-12-02: EOS cleanup done (3.7 TB freed); MC pilot first; lumi target includes 2025; joint = all 80.

## Contents
- [Decisions to confirm](#decisions-to-confirm)
- [Work packages](#work-packages)
- [Order](#order)

## User changes (2026-12-02)
- (a) Do not run over the full MC at once (resources): scale out gradually (a dry run, then a few %, then more as the
  study needs it). Private generator-level MC wherever detector simulation is not needed.
- (b) Try several extraction approaches and conclude on their relative merits: precision, reliability, systematics,
  and how much they rely on accurate MC.
- (c) In general, try alternative approaches and determine which is most effective.

## Decisions (confirmed 2026-12-02, with the changes above)
1. **Pilot MC era: RunIII2024Summer24 (MiniAODv6, 150X).** It is the only campaign close to 2024–2025 data, and it has
   CR1/CR2/tune-up/down tt̄ and an `Mtt-700to1000` ℓ+jets slice for the merged regime. No 2025 MC exists in DAS.
   Pilot: about 10% of nominal TTtoLNu2Q, plus W+jets, single top (tW, t-channel), tt̄ 2ℓ/4q, DY, diboson, and QCD only
   if the ℓ+jets selection needs it. Same skim for all: 1 tight ℓ + an AK8 jet with pT > 200 GeV. Output size measured
   in a dry run first.
2. **Luminosity:** projections for 2022–2025 Run 3, with the integrated luminosity per year taken from the LUM POG
   values (2025 from the newest certified value available). The 2024 MC stands in for every year, and the
   year-to-year differences are listed as a limitation.
3. **Measurement frames:** both W in their lab helicity frames (as in Vpol). The top-rest-frame helicity basis, where
   the SM prediction is simplest, is derived from the same fit by a change of basis where possible.

## Work packages
- **WP0 setup.** New study `Vpol_tt_semi`:
  - `Vpol_tt_semi.md`, `_JOURNAL.md`, `_QUESTIONS.md`;
  - AN `notes/Vpol_tt_semi_AN/Vpol_tt_semi_AN.tex`, copied from Vpol_AN with the non-tt̄ channels dropped;
  - figures in `plots/Vpol_tt_semi_AN/figures/`;
  - CLAUDE.md table and code pointers;
  - Vpol_AN frozen.
  - Review replies inline in `notes/Vpol_AN/human-review-2.md`; round 3 lives in the new AN directory.
- **WP1 review items.**
  - (2.1) Reweighting closure with polarized tt̄ samples (MG5 decay-chain syntax, hadronic W `{0}` and `{T}`, plus
    an unpolarized chain sample with the same cuts).
    - Compare the polarized samples with the nominal sample reweighted to the same ρ in every distribution: decay
      angles in several frames, production kinematics, the other W, and E1C estimators after the shower.
    - Expected: the decay-angle marginals agree exactly. Production-decay correlations ρ(Φ) are not reproduced by a
      ρ-uniform reweighting. Quantify this and its bias on the extraction (polarized samples as pseudo-data).
  - (4.3) Charge analysing-power table, per method:
    - jet charge with κ;
    - leading-charged-hadron charge;
    - c-tag (W→cs);
    - kaons;
    - per W charge, parton → hadron level.
  - (6.3) For each estimator against its true harmonic: profile with a linear fit, slope, intercept and a
    nonlinearity measure. State what the extraction does and does not assume.
- **WP2 tt̄ gen-level studies** (existing TTsemi, CR2, Herwig, reseed + new samples). Redo the Vpol studies for
  tt̄:
  - truth ρ (W_had, W_lep, joint);
  - estimators, axes and linearity;
  - charge;
  - the extraction of all 80 parameters with the full covariance;
  - FSR/ISR weights, tunes, CR, Herwig;
  - taggers and mass windows;
  - pT binning.
  The leptonic W uses the neutrino reconstruction of Vpol App. B.
- **WP3 merged top.** A new gen sample with pT_t > 500 GeV. Find the W subjet inside the top jet (subjet pairing
  closest to mW), compute the estimators about the W-subjet axis, measure the b contamination, and the precision
  against pT_t. Reco: from the `Mtt-700to1000` slice.
- **WP4 full-sim pilot (2024 MC).**
  - A `Vpol_tt_semi` production config with a leptonMET channel plus an AK8 jet (constituents, PNet/GloParT); dry
    run, size, submission, merge.
  - Then the reco analysis:
    - selection optimisation: ℓ ID, MET, b-tags, W tag, Dalitz/top-mass cuts;
    - backgrounds and control regions: W+jets 0b, tt̄ non-W jets via top-mass sidebands;
    - the detector response;
    - detector systematics: constituent energy scale, tracking efficiency, JES/JER, tagger SF.
- **WP5 extraction.** Compare on precision, closure/robustness, systematics and MC dependence:
  - moment GLS (existing);
  - binned Poisson likelihood whose templates are linear in θ (reweighting basis functions), with
    Barlow–Beeston-lite MC statistics and nuisances;
  - unfolding of the decay-angle distribution, then a fit;
  - a learned per-jet regression or classifier (ML) for the decay angles, then a moment or likelihood fit;
  - data-driven calibration of the response (from the W_lep, which has small smearing, and from control samples).
  - Full 80×80 covariance, closure and pseudo-experiments, expected precision for 2022–2025.
- **WP6 AN.** The new AN with all of the above, a systematics table with mitigations, and the measurement plan.

## Order
WP0 → (WP4 production submitted early: longest latency) → WP1 → WP2 → WP3 → WP5 on gen, then on reco → WP6.
