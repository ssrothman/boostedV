# Vpol_tt_semi journal

Newest entries at the end. Earlier history: `Vpol_JOURNAL.md` (Vpol, frozen 2026-12-02).

## Contents
- [2026-12-02 Setup and review round 2](#2026-12-02-setup-and-review-round-2)
- [2026-12-02 WP4 full-sim pilot prepared](#2026-12-02-wp4-full-sim-pilot-prepared)
- [2026-12-03 Review round 3](#2026-12-03-review-round-3)

## 2026-12-02 Setup and review round 2
User review `notes/Vpol_AN/human-review-2.md`: move to a tt̄ ℓ+jets–specific study with a new AN, copied from
Vpol_AN with the other channels dropped; keep the imaginary elements; measure W_had (8), W_lep (8) and joint (80 in total);
full covariances; merged-top regime; several extraction approaches. User answers 2026-12-02:
- EOS: deleted ZX_careful step6 + step6-recover (superseded by step6b), `crab/thresholds_Oct_27_2026`,
  `condor_production/{May_26,Jun_09}_2026` (3.7 TB; May_26 needed per-subdirectory `eos rm -r`, the tree exceeded
  the EOS query limit).
- MC: pilot first, scale out gradually; private gen MC where possible. Lumi: Run 3 including 2025.
- Joint: all 80 parameters ("35" was a typo).
- Plan accepted with changes (try several extraction approaches; experiment generally).

## 2026-12-02 WP4 full-sim pilot prepared
- Config `simulation/configs/Vpol_tt_semi_pilot.yaml`, manifest `simulation/production/samples_Vpol_tt_semi_pilot.yaml`
  (20 RunIII2024Summer24 samples, <= 2% of the files of each). Details, tests and local measurements:
  `simulation/JOURNAL.md` 2026-12-02. Two code changes were needed: the 2024 JEC `JetPhi` input (JetSetup) and the
  `selection.jetSkim` output filter.
- Per written event ~5–7 kB; TTtoLNu2Q writes 10% of its events (Mtt-700to1000 28%). Projections at the full nominal
  TTtoLNu2Q (484M events): ~48M written, ~300 GB; the pilot ~75 GB in all.
- Open: `Vpol_tt_semi_QUESTIONS.md` 2–3 (missing 2024 MET XY and high-pT muon corrections; skim choices).

- **Samples (gen, condor):** polarized tt̄ chains TTsemi_{W0,WT,chain} (MG5 `{0}`/`{T}`, user cut W_had pT > 180 GeV in
  dummy_cuts; σ 7.82 + 5.68 = 13.49 pb), TTsemi_pt450, TTsemi_ext1 (1.2M LHE, 375k ℓ+jets events) with CP5-CR2, reseed,
  Herwig reshowers; TTsemi reshowered with stage{LO,FSR,Had}, CP5up/down, CR1, CRoff, MPIoff. Records need 16–24 GB
  (8 GB jobs were killed). Long jobs on condor only (user rule).
- **Per W charge:** W⁺ (t) and W⁻ (t̄) have Δ ≈ ∓0.25; charge-pooled reweighting fakes odd-parameter sensitivity via the
  W⁺/W⁻ mixture (pooled jet-charge A(Δ) 0.125 vs 0.03–0.04 per charge). All odd-parameter work is per charge.
- **Charge analysing power:** parton level 1.00; jet charge 0.03–0.05; ideal charm ID 0.7 → subjet c tagging.
- **Linearity:** r²/η² 0.98 (P̂₂), 1.00 (cos2φ), 0.87 (D); slopes 0.5–0.77; the fit needs linearity in ρ only.
- **Joint 80 (bvana.joint):** basis B_a, dual functions, ratio-model GLS; tests with negative controls. Gen-level σ per
  100 fb⁻¹: even had 0.005–0.010, lep 0.002–0.008, odd had 0.02–0.03, correlations median 0.012 (7–9 > 3σ).
- **Reweighting (2.1):** identity exact in the decay angles; uniform reweighting keeps the production (χ² 10³ for top pT);
  closed-form local reweighting (W of an unpolarized top: diag(F) about the top-frame axis, ρ00^F via the axis angle)
  reproduces everything but the leptonic angle (spin correlations). Decay-only classifier AUC 0.502. Fit bias: W0 within
  1.5σ; WT 0.05–0.08 in ρ00 (10–15% of the change); pT binning does not help. An ML regression of ρ(Φ) failed (missed the
  top-frame orientation).
- **Methods:** linear moments robust; charge×energy-flow products improve Δ 1.7–3.4× (all 78 products: closure fails);
  binned likelihood only as good as its binning; learned optimal observables undertrained. Herwig shifts ρ00 by 0.07–0.15,
  odd parameters by O(1): the hadronic response must be calibrated in data → leptonic-W calibration (W⁺ of the top seen
  hadronically and leptonically in the two configurations); premise checked at gen level (χ² 28/16, open).
- **Merged (pT_t > 450):** 53% merged vs 16% resolved; W pair found 67%/92% (mass/ideal b tag); strong acceptance sculpting.
- **Full sim:** 2024 pilot config committed; dressing off (muon SF matching issue, question 4).
- Submitted 2026-12-02 as `20261202_vpolttsemi-pilot2` (178 condor jobs; the first tag was killed after a muon SF
  matching failure with FSR dressing, now `dressing: none`). First jobs: 6.8 ms CPU per input event, 4.1 kB per
  written event (WWtoLNu2Q). Projections: full nominal TTtoLNu2Q (484M events) ~0.9k CPU-h and ~250 GB; the pilot
  ~60–75 GB.

- **Independent review (reviewer agent) and fixes.** Math of bvana.joint/neutrino/spin and the local reweighting
  confirmed. Confirmed problems, fixed: (1) projected σ of the odd hadronic parameters sits at the template-noise floor
  (charge estimators permuted across jets give similar σ): jet charge, quadratic moments and the joint fit do not
  resolve them; only learned optimal observables are clearly below their floor. No-information rows added to
  make_charge (now on TTsemi_ext1), make_methods, make_joint_tt. (2) Joint correlation counts were MC noise of the
  truth: significance now against √(σ² + σ_MC²) on TTsemi_ext1: 1–2 of 64 above 3σ with E1C (8–10 with true angles).
  (3) Prose vs tables; typed numbers removed. (4) W0 reweighted to its measured frame-F ρ. Code: Fortran-order `start`
  in fitRatio, vacuous neutrino 'small' test (now mutation-checked), test `__main__` guards, joint.weightedMeanCov reuses
  polar.meanAndCov, make_merged correct-pair matching (records rerun), submit_records imports IMAGE.
- **Herwig truth record is broken** (found while checking the Herwig shifts): on the same LHE events, TTsemi_Herwig truth
  gives Δ = −0.028/+0.379 and ρ00 0.528/0.417 for W⁺/W⁻ against Pythia's ∓0.253 and 0.56: `vpolhepmc` does not follow
  the Pythia decay-quark convention. Truth-based Herwig comparisons are invalid (make_methods used them: Herwig ρ00
  "shift" 0.07–0.15 was this artefact); fit differences against the same-LHE Pythia sample are valid (make_systematics:
  Herwig δρ00 0.011, δRe D 0.046; make_methods now uses fit differences: shifts within MC errors). TTsemi_Herwig is also
  unfiltered (all-jets events; weights σL/N use the unfiltered N). To fix in vpolhepmc before Herwig truth is used.
- **Full-sim pilot (`20261202_vpolttsemi-pilot2`, 2024 MC, ~2% of files):** detector-level records with
  `analysis/studies/vpol/ttRecoRecords.py` on condor (`submit_ttreco.py`, ~6 s per NANO file). 1ℓ + AK8 + b tag (UParT M,
  outside) + m_SD 65–105: W-jet purity 0.67 among normalised processes (0.89 with GloParT W > 0.5); detector-level P̂₂ vs
  truth 0.86, leptonic cosθ reco vs gen 0.88; σ(ρ00) ≈ 0.013 per 100 fb⁻¹ per charge after the window. W+jets/DY
  cross sections missing (question 5). Added TTtoLNu2Q/TTto4Q cross sections to analysis/xsec.yaml.

## 2026-12-03 Review round 3
User review `notes/Vpol_tt_semi_AN/human-review-3.md`. Decisions: two-agent review flow (substance `reviewer` + reader
`an-reader`, committed a096f87); finish the pilot (no larger production), DY 400–600 merged without the 3 failed jobs;
AN restructured (method before/with the observables). brilcalc installed (brilws 3.9.4, ~/.local): 2022 34.8, 2023 28.3,
2024 109.9 fb⁻¹ (normtag_PHYSICS, golden JSONs pinned in notes/.../make_lumi.py).
- **Herwig truth fixed** (`vpolhepmc.cc` followMother): Herwig writes boson decay products with hard-process momenta
  after shower recoil; they are now moved with the boson by Pythia's single-boost convention (RotBstMatrix::bst; a first
  version used boost∘boost⁻¹ = boost + Wigner rotation, caught by the reviewer). vpolio.ttRecords refuses W ≠ d1+d2.
- **Truth = hard process** (`lheTruth.py`, matched to records by the two W masses; loadHP). Pythia's recoil shifts the
  lab ρ00 by −0.0008 ± 0.0002 (unpolarized), −0.0020 (W0), +0.0009 (WT).
- **Polarized samples**: MG5's direct `{T}` sample has ρ00 = 0.021 ± 0.0025 in its own frame (8σ); `{0}` is fine. The
  polarized ME is exact (standalone scan, gen/me_purity.py: sin² admixture < 1e-12); the unpolarized chain weighted by
  |M_T|²/|M|² (gen/me_weights.py) is exactly transverse (χ² 5.4/5, 3.4/5) and longitudinal: MG's event generation of a
  polarized decay-chain resonance is biased (seed, sde_strategy 2, W-pT threshold do not remove it; mechanism unknown).
  Polarized samples are now ME-weighted unpolarized samples. Pitfall: shell `sort` (locale) and Python `sorted` order
  chunk files differently — align by explicit order and check W masses.
- **Template noise**: the old "no-information floor" (finite σ for permuted charges) was the positive bias of the Fisher
  information from a noisy Jacobian. bvana.polar.debiasedInformation subtracts it (replicas); joint version in bvana.joint.
  With it: jet-charge odd parameters unconstrained; controls unconstrained.
- **Charge analysing power** (correlation definition): jet charge r(Qz, cosθ) ≈ 0 (no Δ info), r ≈ 0.03–0.06 for S;
  parton charge flux 0.998 (Δ); ideal charm ID 0.70.
- **CP**: CP × R_y(π) acts as p_y → −p_y; (θ, φ) → (π−θ, π−φ); ρ00, Re ρ+-, Re D, Im S equal, the others flip; LHE test
  χ² 11.4/8. qq̄ initial states break it slightly (valence).
- **Containment**: without the mass window 23% of W jets are uncontained and drive the ρ00 information (σ 0.0028 vs
  0.0074 contained-only); 20% rate mismodelling → 32σ. With the window 3% uncontained, 4.6σ per 20%. Window = baseline,
  uncontained = background-like category. With the window the response is FSR-sensitive (ρ00 shift ~0.1 on the small
  TTsemi variation sample, MC error ~0.05): to quantify on templates.
- **Calibration premise** with HP truth (ext1): χ² 18/16 (was 28/16 with shower-level truth).
- **Detector level**: b-veto-first candidate choice ≈ leading after the b tag; top-mass windows halve the signal
  (purity 63% → 73%, σ(ρ00) 0.013 → 0.020): control variables, not cuts.
- **x axis** toward the b quark: Re D 0.26 vs 0.08 (beam), same precision. |η| binning costs nothing.
- **Template production** (gen/submit_templates.py: shower + slim records on the worker; tmpl0..5 400k each; CP5-CR2 and
  Herwig on tmpl0).

