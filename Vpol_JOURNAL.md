# Vpol journal

Newest entries last. Status and steps: `Vpol.md`.

## Contents
- [2026-12-01 Setup](#2026-12-01-setup)
- [2026-12-01 Literature and formalism](#2026-12-01-literature-and-formalism)
- [2026-12-02 Generator chain and first results](#2026-12-02-generator-chain-and-first-results)
- [2026-12-02 Acceptance in the extraction; full simulation; FSR](#2026-12-02-acceptance-in-the-extraction-full-simulation-fsr)

## 2026-12-01 Setup
- Branch `study/vpol`; Vpol is the current study (CLAUDE.md table).
- Inherited from ZX_test/ZX_careful (simulation/JOURNAL.md 2026-11-17 to 11-18): lab E1C tables per axis (SD, trimming,
  WTA, recoil, truth), charge/energy correlators held back in `simulation/configs/polarimetryObservables.yaml`,
  `bvana.spin` (ρ from decay angles, projector weights, joint diagonal), `analysis/studies/truthRho.py`, the axis study,
  and the selection-bias finding (back-to-back jet pT > 200 removes uncontained symmetric decays at V pT 200–300; two-prong
  or m_SD requirements sculpt ρ00 strongly).

## 2026-12-01 Literature and formalism
Read directly (web), not through the extraction pipeline (its batches need the user's OK; Vpol_QUESTIONS.md item 2).
- **2610.38688 App. D** (HTML #A4, verbatim): charge flux F(n) = Σ Q_i δ²(p̂_i − n) (Eq. 78); rest-frame
  W^E = 1 − a_E[3(n·J)² − 2], W^F = a_F n·J (Eq. 80, written for a self-conjugate Z; for the W the charge flux gains
  rank-0 and rank-2 terms); Eq. 82: Tr[ρ(n·J)²] = ρ00 sin²ϑ + (1−ρ00)(1+cos²ϑ)/2 + sin²ϑ Re[ρ+− e^{2iΦ}] +
  2 sinϑ cosϑ Re[(ρ+0 − ρ0−)e^{iΦ}]; Tr[ρ n·J] = (ρ++ − ρ−−)cosϑ + √2 sinϑ Re[(ρ+0 + ρ0−)e^{iΦ}]. "The energy flow is
  parity even ..." / "The charge flux is parity odd ..."; together all eight parameters. Boost along the helicity axis
  is pointwise (Eqs. 84–86, same azimuth). No numerical a_F, no flavour sums, no hadronisation (deferred to 2609.13366).
- **2008.04318** (De, Rentala, Shepherd; parton/hadron level, no detector): only |cos θ*| (f_L, f_T), proxy p_θ from
  subjet energies; soft drop z_cut 0.1 removes |cos θ*| ≳ 0.8 (Fig. 4); f_L "challenging even with 10 ab⁻¹" (abstract).
  Jet charge named as future work. **2110.02773** (Dey, Samui; Delphes): f_L only, |cos θ| templates, no q/q̄.
  ins3116634: proceedings of 2008.04318's group, full text not accessible.
- **Our formalism** (to verify numerically, AN Section "Formalism"): for 2-body massless collinear decay, about the V
  axis, with M_p = Σ_i z_i θ_i^p (energy-weighted E1C moments): M2 = (m/E)² (jet mass), M1²/M2 = sin²θ* exactly
  (boost-independent), the traceless part of Σ z_i θ_i² n̂_i n̂_i gives (cos 2φ, sin 2φ), Σ z_i n̂_i = cosθ* n̂(φ).
  Per-event E1C estimators of all five l = 2 harmonics. l = 1 needs charge: parton charge dipole ∝ (Q_q − Q_q̄)/2;
  Z: Σ_f BR_f A_f (Q_f − Q_f̄)/2 nearly cancels between up and down types (≈ −0.04 of 0.70 hadronic BR at parton level);
  W±: (Q_q − Q_q̄)/2 = +1/6 for both charges, A = 1.

## 2026-12-02 Generator chain and first results
- **Chain** (`analysis/studies/vpol/gen/`): `make_lhe.py` (MG5 3.6.4 LO, 13.6 TeV, MadSpin full spin correlations;
  pT(V) > 180 via `pt_min_pdg` on undecayed bosons, since decay-chain resonances ignore it) → `vpolgen` (Pythia 8.317 CP5,
  ISR/FSR weights, AK8 FastJet, soft drop β=0 z 0.1, C/A WTA axis; process-level filter for same-type pairs) on condor
  (`submit_vpolgen.py`, LCG_109) → `make_records.py` (`vpolio`). Outputs in `/uscms_data/d3/srothman/vpolgen`.
  MadSpin assigns two `decay z` lines to the two Z of ZZ (all 5000 test events ℓℓqq). LO σ(ZZ→ℓℓqq, pT>180) 0.0214 pb.
- **Convention check**: our W expansion matches 2610.38688 Eq. 82 except the D-term coefficient (√2 vs 2).
- **Z(ℓℓ)+V, gen level, 300 fb⁻¹, signal only** (`make_extraction.py`): σ(ρ00) E1C / ideal-flavour-blind = 0.026/0.022
  (jet pT 200–300), 0.041/0.038 (300–450); σ(Re ρ+−) equal to ideal. Odd parameters (charge, κ=1): σ(Δ) 0.17 (had. Z),
  0.25 (had. W) at 200–450 vs ~0.02 ideal; corr(ΣQz, cosθ*) −0.12 (Z), +0.05 (W).
- **Axes** (`make_axes.py`, all channels pooled so far = Z(ℓℓ)+V): jet axis ≈ soft-drop axis; WTA axis flips the dipole
  estimators (corr −0.2); groomed constituents ruin P̂2 (0.1–0.5). Jet pT/pT(V): median 1.009, spread 3.8% (gen level).
- **Reco** (step-6b NANO has RecoJet/GenJet constituents with charge and PUPPI weights, and GenHadV): `recoRecords.py`.
  2 WZ files: reco-vs-truth correlations equal gen-level ones (P̂2 0.75, cos2φ 0.74, jet axis); 37% of the selected
  leading jets are boson jets.
- EOS: user 94%, lpcpfnano group node 97% → no new production so far.

## 2026-12-02 Acceptance in the extraction; full simulation; FSR
- **Bug found and fixed (bvana.polar):** with a decay-dependent selection (mass window, tagger, jet containment) the
  selected-sample mean is (c + Rθ)/(1 + a·θ), not linear; and the reweighting denominator must be the *production* ρ
  (before decay-dependent cuts), else the fit returns the denominator's ρ. Symptom: m_SD window gave σ(ρ00) 0.010 <
  ideal 0.072. Now `Response(c, R, a)`, one-step GLS on the linearised model, `projectedCov`; test_acceptance
  (1 − 0.95cos⁴θ) closes and the a = 0 model is biased > 5σ; 3 mutations caught. Production ρ: gen
  `vpolcommon.productionRho` (tag selection, |η_V| < 2.4, V pT bin); reco `recoTruth.py` (all written events with the
  leptonic selection; step-6b writing is lepton-only).
- **recoRecords pileup:** branch is `Pileup_weight` (not `Pileup_nominal`); the first pass silently used 1. Fixed, no
  fallback, rerun.
- **Full sim Z(ℓℓ)+V** (jet 200–450): production ρ00 (Powheg) 0.136 vs MG LO 0.18 (V pT 200–450). Tag options:
  none S/(S+B) 0.012, σ(ρ00) S-only 0.023 / with DY 0.18; m_SD window ideal σ 0.018 → 0.034 (acceptance removes
  asymmetric decays), with DY 0.24; PNet > 0.8 purity 0.10, with DY 0.18. Re ρ+−: 0.135 → 0.065 with PNet. Split-half
  closure pulls 1.2–2.2. Constituent variations ≤ 3e-3 on ρ00.
- **Generator systematics** (V pT 200–450): FSR ×2/×½ shifts ρ00 by ≈ 0.02 (Z(ℓℓ)+V, W(ℓν)+V, γ+V, tt̄), larger
  than stat except Z(ℓℓ)+V; ISR ≤ 0.004; response of another process (jet+V) 0.012–0.087 (conservative).
  Polarized closure: unpolarized Z+jet response on the longitudinal sample (truth ρ00 0.920 in our lab frame) gives
  0.906 ± 0.007 (−1.9σ); Re D −3.6σ.
- **FSR mitigation tried (ZZ only):** core cut θ < 2–4√M2 reduces the ρ00 FSR shift by ~40% (−0.055/+0.034 →
  −0.031/+0.020 at 2√M2); low-angular-weight P̂2 from ŝ = 2M½²/M1 − 1 (exact LO: (1+sinθ*)/2) only to −0.047/+0.028.
  Not adopted yet (Vpol_QUESTIONS).
