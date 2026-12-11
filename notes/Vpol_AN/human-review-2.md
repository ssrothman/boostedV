# General

I think the next step is to move from a general study of V->qq polarimetery to a specific proposal in ttbar semileptonic. I think the appropriate move will be to make a new AN (maybe Vpol_tt_semi?), which starts as an exact copy of the current Vpol AN, with the sections relating to channels other than tt semileptonic dropped. This review iteration will then apply to that new AN. Be sure to update the "current project" pointers as appropriate. The current Vpol AN can be regarded as "frozen". Important studies that have only been performed in other signal processes (eg DY) should be repeated in the ttbar samples. 
> Claude: Done. The new study is `Vpol_tt_semi` (`Vpol_tt_semi.md`, journal, questions, plan in
> Claude: `planning/Vpol_tt_semi_plan.md`); the new AN is `notes/Vpol_tt_semi_AN/Vpol_tt_semi_AN.tex`, started as a copy of
> Claude: Vpol_AN with everything but tt̄ ℓ+jets removed; CLAUDE.md, the an-writing skill, `.gitignore` and `anPaths.py`
> Claude: point to it; `Vpol.md` and `notes/Vpol_AN/` are marked frozen. The studies that existed only for other channels
> Claude: were redone in tt̄: the staged shower, the tune/CR/MPI/Herwig variations (all reshowered from the tt̄ LHE events),
> Claude: the polarized closure (new polarized tt̄ samples), sidebands, the joint matrix, systematics (AN Secs. 5, 6, 10, 11).
> Claude: One finding changed earlier tt̄ results: W⁺ (from t) and W⁻ (from t̄) have different ρ (Δ ≈ −0.25 and +0.25),
> Claude: and a charge-pooled reweighting fakes sensitivity to the odd parameters through the W⁺/W⁻ mixture. Everything
> Claude: involving the odd parameters is now per W charge (AN Sec. 3.3); the old pooled tt̄ σ(Δ) was an artefact.
> Claude: This round's next review file should go in `notes/Vpol_tt_semi_AN/` (human-review-3.md).

We would still like to measure the imaginary elements (even if we measure them to be zero). They should not be neglected. 
> Claude: Kept everywhere: all fits have the eight parameters free (including Im ρ₊₋, Im D, Im S), and the joint fit
> Claude: has all 80. Their projected precision is in AN Tables of Secs. 7.4 and 8 (e.g. Im ρ₊₋ ≈ 0.003 per 100 fb⁻¹ for the
> Claude: hadronic W at generator level). Im S of the hadronic W, like all its odd parameters, is not resolved with jet charge
> Claude: in the current simulation (next items).

# AN review

### 2.1

Please check that the reweighting exactly reproduces the expected decay kinematics, for example by comparing a purely-longitundal sample with a general sample reweighted to be purely longitudinal. Provide all the evidence that would be needed to convince a skeptical party that this procedure is robust, or make clear the ways in which it is not robust. 
> Claude: AN Sec. 6 (new). I generated polarized tt̄ samples with MadGraph's decay-chain syntax (hadronic W longitudinal,
> Claude: transverse, and unpolarized with the same cuts; helicity defined in the tt̄ rest frame) and ran five tests per W
> Claude: charge (make_reweight.py). Summary, with the robust/not-robust split you asked for:
> Claude: (1) The identity itself (reweighting the decay angles) is exact: the reweighted unpolarized sample reproduces the
> Claude: polarized one in the decay angles (χ² ≈ 15–30 for 19 dof). (2) Shower/hadronisation do not use the W helicity:
> Claude: a classifier on decay angles + E1C estimators cannot separate the longitudinal sample from the reweighted
> Claude: unpolarized one (AUC 0.502 ± 0.002). (3) Not robust: a reweighting with one average ρ does not change the
> Claude: production (top pT, m_tt̄, the W direction in the top frame differ by χ² of 10³). This is understood: with the
> Claude: closed-form ρ(Φ) of the W from an unpolarized top, a "local" reweighting reproduces the longitudinal sample in
> Claude: every distribution except the leptonic-W angle, which is the tt̄ spin correlation that weight neglects.
> Claude: (4) What it means for the measurement: fitting the longitudinal sample with templates from the unpolarized one
> Claude: recovers all eight parameters within 1.5σ; the transverse sample (an extreme production change, ρ₀₀ 0.57 → 0.04)
> Claude: is biased by 0.05–0.08 in ρ₀₀ (10–15% of the change), and pT binning does not help. So the reweighting is safe for
> Claude: changes that follow the top-decay structure, and an O(10%) production-model effect for extreme changes; for tt̄ the
> Claude: closed-form local reweighting is the right way to build templates.

### 4.3

Please add a table of charge analyzing powers 
> Claude: AN Sec. 3.4, Table "charge" (make_charge.py): effective analysing power A = σ(true angles)/σ(method) for Δ,
> Claude: Re S, Im S, per W charge, for parton-level charge flux, jet charge with κ = 0, 0.3, 0.5, 1, a pT threshold, and
> Claude: ideal charm identification, plus a no-information reference (charge estimators permuted across jets). Parton
> Claude: level with known charges: A(Δ) = 1.00; ideal charm ID in W→cs: A ≈ 0.7. Hadron-level jet charge: A ≈ 0.02–0.06, but
> Claude: the no-information reference reaches 0.027 (the independent review found that template noise mimics sensitivity), so
> Claude: jet charge keeps at most a few per cent and the simulation cannot say how much. Subjet charm (and strangeness)
> Claude: tagging, not jet charge, is the way to the odd parameters of the hadronic W.

### 6.3

Please not only the extent to which the estimators are correlated with the true values, but also the extent to which that correlation is linear, and the slope of said line. 
> Claude: AN Sec. 5.4, Table "linearity" and Fig. "linearity_profiles" (make_linearity.py): per estimator the correlation r,
> Claude: the correlation ratio η (variance explained by the best function of the truth), the linearity r²/η², and the
> Claude: least-squares slope and intercept with profiles. P̂₂: r²/η² = 0.98, slope 0.77; cos2φ/sin2φ: 1.00, slope 0.59;
> Claude: the D-type estimators 0.87–0.88, slope ≈ 0.5 (they saturate when the soft quark leaves the jet). The AN also says
> Claude: what the extraction needs: E[g] linear in ρ, which is guaranteed (the decay density is linear in ρ), not g linear in
> Claude: its target harmonic; the slope is absorbed by the response.


# Next steps

The new Vpol_tt_semi study will have a narrower focus, and the following goals:

 - Reproduce the relevant studies from the original Vpol AN in semileptonic ttbar events
 - Design a comprehensive plan for a full measurement in real data with the best possible precision 
 - Reliable estimates of systematic uncertainties and practical approaches to mitigate them (when appropriate), including handling of backgrounds.
 - Background control and estimation approach, and well-chosen event selection
 - A full likelihood extraction may be in scope, if it does not introduce large new systematic uncertainties. 
 - Ideally we would like to measure the following quantities:
       (a) all eight elements of the spin density matrix for the hadronically-decaying W
       (b) all eight elements of the spin density matrix for the leptonically-decaying W
       (c) all 35 elements of the joint WW spin density matrix
 - Any measurement must fully include all of the correlations between all of the measured parameters within each group. (ie the eight elements of the spin-density matrix must include a full joint likelihood or at least a covariance matrix)
 - Explore any methods that can plausibly achieve our goals. 
 - We should also explore the fully-merged situation where the top is so boosted that the b jet merges with the W jet. 

Please ask any needed follow-up questions, and then run a full feasibility study and proof-of-concept for a possible measurement along these lines in CMS Run 3 data. 
> Claude: Questions asked and answered on 2026-12-02 (EOS cleanup, MC scale, luminosity incl. 2025, 80 joint parameters,
> Claude: plan changes: scale out slowly, private MC where possible, compare extraction methods). Status of each goal:
> Claude: - Reproduce Vpol studies in tt̄: done at generator level (AN Secs. 4–11), per W charge where it matters.
> Claude: - Full measurement plan: AN Sec. 12 (first version). Central conclusion: the hadronic response depends on the
> Claude:   shower/hadronisation model by several times the statistical precision (Herwig vs Pythia: ρ₀₀ 0.011, Re D 0.046;
> Claude:   CR off/MPI off up to 0.09–0.11; statistical σ(ρ₀₀) ≈ 0.0023 per 100 fb⁻¹). tt̄ offers an in-situ calibration: the W⁺ of the top is measured
> Claude:   hadronically in one charge configuration and leptonically (perfect analyser) in the other, in the same kinematic
> Claude:   bins. The premise is checked at generator level (Table "calib": compatible, χ² 28/16, one 3.6σ outlier, to be
> Claude:   settled with more statistics). This turns the single-W hadronic measurement into a calibration and leaves the joint
> Claude:   correlations as the independent hadronic result — please tell me if you agree with this framing.
> Claude: - Systematics and mitigations: AN Sec. 11 (FSR, CR/tunes/Herwig from tt̄ reshowers, periphery-flow correction fixes
> Claude:   Re ρ₊₋ but not Re D, production model).
> Claude: - Backgrounds/selection: gen level in AN Sec. 10 (mass-window sidebands fail for the tt̄ non-W jets). The 2024
> Claude:   full-simulation pilot ran (about 2% of nominal tt̄ plus small background fractions; 4–8 kB per written event): with
> Claude:   1ℓ + AK8 + b tag + soft-drop mass window the W-jet purity is 0.67 (0.89 with a GloParT W tag), the rest mostly
> Claude:   non-W jets of tt̄; detector-level P̂₂ still correlates at 0.86 with the truth, the leptonic cosθ with the
> Claude:   reconstructed ν at 0.88 with the generator one; σ(ρ₀₀) ≈ 0.013 per 100 fb⁻¹ per charge after the mass window (AN Sec.
> Claude:   10.3). W+jets/DY cannot be normalised yet (cross sections missing, question 5), so purities are upper bounds.
> Claude: - Likelihood: compared with moments, quadratic moments and learned optimal observables (AN Sec. 7.4). Linear moments
> Claude:   are the robust baseline for the even parameters; a binned likelihood is only as good as its binning; for the odd
> Claude:   hadronic parameters only the learned observables are clearly better than a no-information reference (the apparent
> Claude:   gain of quadratic moments was template noise). The model dependence is not resolved by these 8-parameter fits at the
> Claude:   current sample sizes (shifts within MC errors of a few hundredths).
> Claude: - (a)/(b)/(c): all 8 + 8 + 64 parameters with full covariance per charge configuration (AN Sec. 8, bvana.joint);
> Claude:   per 100 fb⁻¹ at generator level: σ ≈ 0.005–0.010 for the even hadronic, 0.002–0.008 for the leptonic parameters; the
> Claude:   odd hadronic ones are at the template-noise floor (not resolved); correlations median σ 0.012, of which only 1–2 are
> Claude:   above 3σ with the hadronic estimators (8–10 with true angles) once the MC uncertainty of the truth is included.
> Claude: - Merged regime: AN Sec. 9. For top pT > 450 GeV, 53% of hadronic tops are fully merged vs 16% resolved W jets; the
> Claude:   W subjet pair is found about 2/3 (mass choice) / 9/10 (ideal subjet b tag) of the time (being recomputed with a
> Claude:   stricter matching after review); merging sculpts the decay angles
> Claude:   strongly, and the E1C estimators lose a further factor ~5 against the true angles (MC-statistics limited).