# Vpol plan

Goal and scope: `Vpol.md`. Each phase ends with a journal entry and an AN update. Questions go to `Vpol_QUESTIONS.md`
without blocking.

## Phase A: formalism and literature
- Literature (literature skill): hadronic V polarimetry (boosted W/Z jets, quark/antiquark tagging by charge), W helicity
  in top decays (calibration candle), E1C/energy-flow polarimetry (2610.38688 App. D), tagger sculpting of cos θ*.
- Formalism: helicity frame per channel; q ↔ q̄ symmetry of an unflavoured decay (l = 1 harmonics vanish ⇒ ρ++ − ρ−−
  and Re/Im(ρ+0 + ρ0−) need a charge-sensitive weight); the lab E1C moments as linear functions of ρ (LO, analytic),
  checked numerically.

## Phase B: generator level
- Truth ρ per channel and V pT bin (official samples' gen record, LHE).
- Response of lab-E1C moments to each ρ parameter by projector reweighting of the truth decay angles (no polarized samples
  needed); validation of the reweighting against private polarized MadGraph samples (closure).
- Estimators of the V direction and momentum (jet, groomed jet, WTA, recoil, combinations): bias and resolution, effect
  on the extracted ρ.
- Charge-weighted E1C: analyzing power for the parity-odd parameters.
- Statistical precision per element vs V pT per channel (Run 3, 300 fb⁻¹ unless stated).

## Phase C: reconstruction level
- Z(ℓℓ)+V first (step6b production has the lab E1C tables, all axes, gen and reco), then tt̄ semileptonic (W calibration
  candle), W(ℓν)+V, γ+V; jet+V, VBS and tt̄ hadronic as rate/purity estimates if time is short.
- Selection for purity (item 1): background composition; V-tagging options and their sculpting of cos θ*.
- Detector response of the E1C moments; unfolding or folded fit.

## Phase D: backgrounds and systematics
- Non-boson jets in signal events and QCD jets: their pseudo-ρ, sideband subtraction, uncertainty (item 6).
- Systematics (item 5): JES/JER, constituent energy scales, tracking efficiency (charge), pileup, axis, hadronization
  (Pythia vs Herwig), PDF/scale of the templates, selection sculpting, background normalisation and shape.

## Phase E: the AN `notes/Vpol_AN/`
- Written alongside each phase; final pass: abstract, conclusions on what is feasible, open questions.

## Review round 1 (`notes/Vpol_AN/human-review-1.md`, 2026-12-02)
Replies go inline in the review file (`> Claude:`). Studies, each feeding an AN section:
- R1 Estimator variants (gen, `make_variants.py` + `bvana.polar` options): E vs pT weights, 3D vs (η, φ) angles,
  exact finite-boost form (sin θ, jet mass, β), particle pT thresholds, energy exponent, charge κ and thresholds;
  metrics: σ of the parameters, FSR and hadronisation-model shifts. LO-relation accuracy vs γ (toys).
- R2 Staged shower of the ZZ sample (partons / +FSR / +hadronisation / full; condor, gen only).
- R3 Axes: Δη, Δφ to the true V; histograms behind the axes table; η-sign flips of the frame.
- R4 Extraction validation: linearity scan, pull distributions, dependence on the fixed (unmeasured) parameters.
- R5 Truth: Re D vs |η|, MadSpin vs matrix-element decay chain (Zj_chain vs jet+V Z), tt̄ ℓ+jets vs all-jets, Im parts;
  lab-frame W ρ in tt̄ predicted from top-frame helicity fractions (appendix).
- R6 Joint: all products of leptonic (8) and hadronic even (5) harmonics.
- R7 Selection per channel written out; reco taggers: mass-decorrelated ParticleNet, GloParT3, bb tag/veto.
- R8 Sidebands: background estimator means vs jet mass.
- R9 FSR: in-situ observables and mitigation trade-offs. R10 CR: alternative azimuth references (recoil, b quark,
  random) and an off-core control region. R11 Production model: within-bin response dependence.
- R12 Neutrino p_z for leptonic W (gen level), literature treatments. R13 Literature: formalism sources, jet charge,
  published tt̄ spin/W-helicity systematics, tt̄ selections.
