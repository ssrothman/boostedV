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
