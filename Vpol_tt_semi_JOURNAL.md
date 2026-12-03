# Vpol_tt_semi journal

Newest entries at the end. Earlier history: `Vpol_JOURNAL.md` (Vpol, frozen 2026-12-02).

## Contents
- [2026-12-02 Setup and review round 2](#2026-12-02-setup-and-review-round-2)
- [2026-12-02 WP4 full-sim pilot prepared](#2026-12-02-wp4-full-sim-pilot-prepared)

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
- **Full sim:** 2024 pilot config committed; dressing off (muon SF matching issue, question 2).
