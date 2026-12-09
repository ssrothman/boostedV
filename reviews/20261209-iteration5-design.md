# Design check of the iteration-five method cards (WP2, WP3, WP5, WP6)

Reviewer: general-kit:reviewer (design check, card only; no code exists). Inputs: `planning/Vpol_tt_semi_plan.md`,
`Vpol_tt_semi_step_5.md` (step 4), `Vpol_tt_semi.md`, docstrings of `bvana.spin`, `bvana.polar`, `bvana.joint`,
`bvana.intervals`, `notes/Vpol_tt_semi_AN/sec_formalism.tex`, and `app_top_nu_sel.tex` / `numbers_top.tex` for the
round-4 top-frame numbers the cards build on. One numerical check was run (item 3), from `/tmp`, nothing written.

**Verdict: revise before code.** No blocking item, 9 major, 7 minor, 1 nit. Claim (b) of the request holds (item 10
confirms it and corrects a plan sentence that contradicts it). Claim (a) is mislabelled and its validation does not
test its assumption (item 2). The largest change to the plan comes from item 1: at leading order the WW state is a
local, invertible filtering of the tt̄ spin state, so the WP2 "first result" is predictable, the top-frame WW state is a
two-qubit state, and in that frame energy flow alone fixes the whole hadronic-W matrix under F_R = 0. That removes the
"measurable subset" problem of item 3 for the top frame.

**Follow-up pass (2026-12-09, against commit 4313b88):** 5 items open. Items 1, 2 and 4–17 are resolved. Item 3 stays
open: p₂² − p₃ needs unmeasured parameters, and "nearest separable state" is not the least favourable null. New items
18 (major: the frame-(ii) bin average is separable for isotropic W directions, even from a maximally entangled tt̄
state) and 19–21 (minor) come from the revision.

## 1. WP2: the WW state is a local filtering of the tt̄ state; the prediction is computable, not unknown
Severity: major
Status: resolved

Location: plan lines 99-108 (WP2 *prediction* and *validation*), line 71-72 (literature bullet), line 213-214 (*Order*).

Failure scenario: WP2 is ordered first because "whether the reduced WW state is entangled anywhere is unknown and is the
first result". At LO it is not unknown, and the validations proposed cannot catch the frame errors they plant.

Evidence (analytic; standard helicity algebra, massless b, V-A, narrow widths, as in the LO samples):
- In t → W⁺b the b is left-handed, so in the W helicity frame of the top rest frame λ_W − λ_b = m_t (top spin along the
  W direction q̂) gives λ_W ∈ {−1, 0} only. The decay is a single Kraus map K(q̂) = diag(a_−, a_0) · D^{1/2}(q̂)†, a
  3×2 matrix of rank 2. For t̄ → W⁻b̄, λ_W ∈ {0, +1}. Per phase-space point, ρ_WW ∝ (K₁⊗K₂) ρ_tt̄ (K₁⊗K₂)†.
- K is injective, so it has a left inverse and the map is invertible local filtering: **the conditional WW state is
  entangled if and only if the conditional tt̄ state is entangled** (separable states map to separable states in both
  directions). Where WW entanglement can appear is therefore exactly where tt̄ entanglement is (threshold, high m(tt̄)
  central), diluted by the bin averaging. Negativity values differ; the entanglement status does not.
- In the top-frame helicity basis the support of each W is {−1, 0} (W⁺) or {0, +1} (W⁻) for every event, so the
  bin-averaged WW matrix in that basis is a **two-qubit** state: PPT is necessary and sufficient there (the card's
  "sufficient, not necessary" applies only to the laboratory frame).
- The diagonal-diagonal correlations (e.g. both W longitudinal) in the top frame are q̂₁·C·q̂₂ terms; integrated over
  isotropic W directions (unpolarised tops) they vanish. What survives a bin average depends on the x-axis convention
  (anchored to a physical direction, the averaged x̂(q̂) is nonzero) and on how the W-kinematic bins select q̂. The
  prediction "WW correlations grow at threshold and at high m(tt̄)" therefore does not follow without fixing the frame;
  this is the substance of in-scope item A.
- The planted defects "swapped W charge" and "wrong frame axis sign" are not caught by the listed validations: event
  mixing gives zero correlation in any frame; an injected state defined in the same (wrong) frame is recovered; the tt̄
  coefficients are computed from top decay products, not through the W frames. The comparison of the WP2 ρ_WW with
  (K₁⊗K₂)ρ_tt̄(K₁⊗K₂)† built from the LO analytic tt̄ spin matrix (gg and qq̄ closed forms) at the event's kinematics is
  an independent implementation and fails for either planted defect.
- Literature: 2401.10988 ("A closer look at post-decay tt̄ entanglement", candidates.md:126) is only listed; given the
  above it plausibly bears directly on the WW pair and should be read (inference from the title; not verified).

Requested: replace "unknown" by this prediction (stating the assumptions: massless b, no F_R, narrow width), add the
filtered-tt̄ comparison as the discriminating validation, define the top-frame x axis (item 11), and restate the novelty
of WP2 as "the tt̄ entanglement seen through the decays, in measurable variables", not a new entanglement.

**Reply (team-lead, 2026-12-09):** Accepted. The local-filtering argument is now the plan's first statement of what WP2 is (*What changes*) and its prediction; the filtered analytic tt̄ state is the discriminating validation; the top-frame two-qubit state is in the definition; the x axis of frame (ii) is defined (item 11); the novelty is restated. 2401.10988 is added to the read list (57 papers).

> Reviewer: resolved. *What changes*, the WP2 prediction (decay map, LO analytic ρ_tt̄ per event) and the validation
> (filtered tt̄ state, catches both planted defects) say what was asked. The phrase "diluted by the bin average" is
> where the revision goes wrong in frame (ii); that is new item 18.

## 2. The leptonic-W calibration is not a CP relation, and its validation does not test its assumption
Severity: major
Status: resolved

Location: plan lines 35-38 ("What changes"), 124-126 (WP3 *validation*).

Failure scenario: the calibration transfers a bias into every hadronic parameter at the size of the difference between
the two W⁺ ensembles, and the planted-scale test passes regardless.

Evidence:
- Hadronic W⁺ (ℓ⁻ events) and leptonic W⁺ (ℓ⁺ events) are the same charge from the same top. Their equality is not CP;
  it is decay-mode independence: the W⁺ reduced state at production does not know how either W decays, and the W
  branching fractions do not depend on helicity (massless fermions). It holds even if CP is violated. CP relates W⁺ to W⁻
  with the sign flips of sec_formalism.tex:305-310; that is the relation already in the AN, not this one.
- What breaks it is selection on the **partner** W. In ℓ⁻ events the W⁻ partner is selected through its lepton (p_T, η,
  isolation, MET); in ℓ⁺ events through its jet (containment, substructure). Through the tt̄ (and WW) spin correlation,
  a cut on the partner's decay products conditions the partner's top spin and therefore the W⁺ reduced state. The two
  classes condition differently, so the two W⁺ matrices differ even at truth level in the same W⁺ bin. The AN already
  sees this mechanism: app_top_nu_sel.tex:13-15 reports a 3σ ρ₀₀ offset (+0.0030 ± 0.0009, numbers_top.tex) between
  the unpolarised-top prediction and the simulation and attributes it, as an inference, to top polarisation selected by
  the W kinematics. Further differences: bin migration of (p_W, y_W, m(tt̄)) reconstructed from a jet versus from
  ℓ + ν (two-fold p_z); charge-asymmetric backgrounds (W⁺ + jets and t-channel single top favour ℓ⁺); the leptonic
  response (neutrino choice) is imported into the hadronic calibration.
- "The ratio of the two measurements is the analysing power" holds only for a diagonal response and nonzero
  parameters. polar.responseMatrix is a matrix; Im parts and Re ρ₊₋ are near zero in the SM lab frame, so their
  ratio is undefined; and one state per bin can fix at most one number per parameter. The calibration model (which
  response parameters are floated, and how many independent states across bins identify them) is not stated.
- The planted "scaled estimator" tests the arithmetic of the ratio, not the equality assumption.

Requested: state the relation correctly; add the truth-level test "W⁺ ρ after the full ℓ⁻ selection versus W⁺ ρ after the
full ℓ⁺ selection, per bin" (its difference is the irreducible systematic of the method); repeat it on a sample with
the tt̄ spin correlation switched off or doubled (the planted defect that the equality assumption must survive or
expose); plant a non-diagonal, p_T-dependent response defect, not only a scale; state which parameters are calibrated
(rank-2 only for energy flow) and the calibration model. A second route to compare, not verified as better: hadronic W⁺
versus leptonic W⁻ in the same ℓ⁻ events through the CP map (same events and selection; subject to the qq̄ caveat and to
the CP assumption).

**Reply (team-lead, 2026-12-09):** Accepted. The relation is stated as decay-mode independence, with the partner selection as what breaks it. WP3 now has the calibration model as a card entry, the truth-level test of the two W⁺ ensembles after the two full selections per bin, its repetition with the spin correlation removed and doubled, a non-scale planted defect, and the same-event CP route as a comparison.

> Reviewer: resolved. *What changes* states decay-mode independence and partner selection; the WP3 *calibration* entry
> and *validation* contain the model, the two-ensemble truth test, the non-scale defect and the CP route. One
> variation, "doubled" spin correlation, is unphysical where ρ_tt̄ is nearly pure; that is new item 19.

## 3. Entanglement statistics: "negativity of the measurable subset" is undefined, and the flat prior is almost all entangled
Severity: major
Status: resolved

Location: plan lines 39-42, 94-95, 105-106, 143-149; intervals.py:5-6, 14.

Failure scenario: an entanglement claim produced by the prior or by the choice of the unmeasured parameters; a
significance computed against the wrong null.

Evidence:
- Negativity is a function of all 80 parameters. With energy flow, the 3 rank-1 hadronic parameters and their 24
  correlations are unmeasured (constrained only by positivity). "Negativity of the measurable subset" is not defined;
  setting the rest to zero or to the truth decides the answer. Well-defined alternatives: (i) a linear witness
  tr(Wρ) whose expansion uses only measured Θ_ab (any witness restricted to the measured span is legitimate; choose it
  on an independent simulated sample); (ii) the minimum negativity over all PSD completions of the unmeasured
  parameters (entanglement certified only if every completion is NPT); (iii) in the top frame, item 1 removes the issue
  (rank-1 follows from rank-2 under F_R = 0; item 9).
- Bayesian intervals use a flat prior on the physical region, i.e. the Hilbert-Schmidt measure (intervals.py:5-6). Under
  it a 3×3 state is PPT with probability 0.0002 (20 000 Hilbert-Schmidt samples; the same code gives 0.241 for 2×2
  against the known 8/33 = 0.242). Any weakly constrained direction therefore drives the posterior to "entangled".
- The null for an entanglement significance is composite (all separable states). Event mixing gives one product state
  deep inside the separable set; the least favourable null is the separable state nearest to the observed one. Using
  mixing as the null is anti-conservative.
- Negativity is non-smooth at zero (max(0, ·)) and the tested boundary is the separable/NPT boundary, not the PSD
  boundary the WP5 coverage check names; Wilks does not apply, and the Neyman construction of intervals.py profiles 79
  nuisances whose toy point has to be stated (hybrid coverage is not guaranteed).
- "An unbiased estimate of derived nonlinear quantities" (line 148) exists only for polynomial ones (purity tr ρ², the
  partial-transpose moments p₂, p₃, via U-statistics over distinct events); negativity has none. The p₃-PPT condition
  (p₃ < p₂², sufficient for NPT) is polynomial and has an unbiased estimator.

Requested: define the entanglement test statistic (witness or PT-moment, linear or polynomial in Θ), its null (least
favourable separable state, with toys), and drop Bayesian statements on entanglement or show their prior dependence.

**Reply (team-lead, 2026-12-09):** Accepted. 'Measurable subset' is replaced by a witness linear in measured parameters, the PT moments (p₃ < p₂²), and the top-frame relation of item 9. WP5 owns the test: polynomial statistic with unbiased estimators, least favourable separable null, pseudo-experiments; no Bayesian statement on entanglement (your prior number is quoted as the reason).

> Reviewer: still open, three points in the revised text.
> - **p₂² − p₃ needs the unmeasured parameters.** WP2 *definition* lists "in frame (i) ... the partial-transpose
>   moments p₂, p₃" and WP5 allows "the witness, or p₂² − p₃". p₂ and p₃ are traces of powers of the full 9×9 matrix,
>   so they depend on the three rank-1 hadronic parameters and their 24 correlations, which energy flow does not
>   measure. This is the "measurable subset" problem again. In frame (i) with energy flow only the witness is
>   admissible. The PT moments are admissible in frame (ii) under F_R = 0 (item 9), or with charge flow.
> - **"The separable state nearest to the expectation" is not the least favourable null.** The least favourable null
>   is the null state with the largest rejection probability, which depends on the statistic. For p₂² − p₃ the null
>   boundary (p₃ = p₂²) is made of states whose partial transpose has a flat spectrum on its support (Cauchy–Schwarz
>   equality), for example pure product states. These are generally not near the expectation. For a witness it is
>   the face tr(Wσ) = 0 with the largest variance. "Nearest" also needs a metric. In 3×3 the separable set cannot be
>   characterised: use the PPT set as the null (a superset, so conservative for an NPT test; the nearest PPT state is
>   a semidefinite program) and scan the test size over several boundary points, not one.
> - The witness must be chosen on a sample independent of the one it is evaluated on. That is not stated in WP2 or
>   WP5.
>
> The Bayesian sentence and the PT-moment rationale are fine. My check: for isotropic states p₃ < p₂² detects
> entanglement from p = 0.335 (2×2) and 0.255 (3×3), against the NPT thresholds 1/3 and 1/4. So the criterion itself
> is close to tight there.

**Reply 2 (team-lead, 2026-12-09):** Revised: in frame (i) with energy flow only the witness, chosen on an independent sample; the moments in frame (ii) or with charge flow; the null is the PPT set, the size scanned over boundary points (semidefinite program for the witness, flat-spectrum partial transposes for the moments).

> Reviewer: resolved (WP5 *definition* and *validation*). The PT moments still listed for frame (i) in WP2 are
> truth-level quantities, where all 80 parameters are known, so they are admissible there.

## 4. WP2 correlations: event mixing removes classical kinematic correlation, so it is not the null for spin correlation
Severity: major
Status: resolved

Location: plan line 105 ("pairing W_had and W_lep of different events gives c_ij = 0").

Failure scenario: a nonzero c_ij in a bin is reported as WW spin correlation although it comes from both marginals
varying with the kinematics inside the bin.

Evidence: a bin average Σ_i p_i ρ_A(Φ_i) ⊗ ρ_B(Φ_i) has nonzero connected correlation Θ_ab − Θ_a0 Θ_0b whenever both
marginals vary with Φ inside the bin (lab-frame ρ₀₀ of both W depends on the top kinematics and the Wigner rotations,
app_top_nu_sel.tex:4-8), with no spin correlation at all. Event mixing destroys this classical part too, so it
measures "any dependence", not spin correlation. The null that isolates spin correlation keeps each event's kinematics
and replaces ρ_tt̄ by ρ_t ⊗ ρ_t̄: a reweighting by W(Ω|ρ_A(Φ)⊗ρ_B(Φ))/W(Ω|ρ_AB(Φ)) from the matrix element, or a
decay without spin correlation. Mixing, if kept, must be within the bin.

**Reply (team-lead, 2026-12-09):** Accepted. The null keeps each event's kinematics and removes the spin correlation by matrix-element reweighting to ρ_t ⊗ ρ_t̄; the quantity is the connected correlation; mixing within a bin is a cross-check only.

> Reviewer: resolved (WP2 *validation*, third sentence).

## 5. Rotation invariants of a bin-averaged matrix are frame-dependent; the frame-independent statements are different ones
Severity: major
Status: resolved

Location: plan lines 97-98 (WP2), objective 1d (step_5.md:49).

Failure scenario: "frame-independent" invariants are quoted that change between the laboratory and top frames.

Evidence: per event, changing frame is a rotation (local unitary per W), so per-event invariants do not change. A bin
average ρ̄_F = Σ p_i R_i^F ρ_i R_i^F† applies a different rotation to each event, so ρ̄_F′ is not a rotation of ρ̄_F and
its eigenvalues, purity and rank-2 invariants change. Example from the AN: in the top frame the single-W matrix is
diag(F₊, F₀, F₋) with F₀ ≈ 0.69 (purity ≈ 0.57), while the laboratory average in a p_T bin has ρ₀₀ ≈ 0.56
(numbers_top.tex), a different spectrum. What is frame-independent: (i) per-phase-space-point (conditional)
quantities; (ii) the statement "this bin contains entangled conditional states", which follows from NPT of the average
in any frame (convexity of the separable set plus invariance under local unitaries), so the best frame gives a lower
bound and "not NPT" in one frame excludes nothing; (iii) the support/rank statements of item 1. The card should
replace "rotation invariants of the rank-2 tensor" by these, and say which invariant is maximal in which frame.

**Reply (team-lead, 2026-12-09):** Accepted. The card has a paragraph on what the numbers are properties of, with your three frame-independent statements as the answer to objective 1d; 'rotation invariants of the rank-2 tensor' is dropped.

> Reviewer: resolved (WP2 *what the numbers are properties of*).

## 6. WP6: Im C_tW does not polarise the single W in tt̄; linear CP-odd decay effects live only in the correlations
Severity: major
Status: resolved

Location: plan lines 159-161 (WP6 *prediction*), 79-81.

Failure scenario: the single-W limit on Im C_tW is built on a linear effect that is absent; expected limits come out
quadratic-only and the card's prediction fails.

Evidence: for an unpolarised top the only vector in t → Wb is q̂, so the W matrix in its top-frame helicity basis is
diagonal for any couplings (AN app_top_nu_sel.tex:3-5 states the diagonal form). With item 1, ρ_W ∝ K K† =
diag(|a_−|², |a_0|²): Im g_R enters only through |a_0|², |a_−|², i.e. quadratically. The laboratory matrix is a
kinematic rotation of that diagonal matrix, and the W-direction distribution of an unpolarised top is isotropic for any
coupling, so no frame gives a linear Im C_tW effect in the single-W matrix. The normal W polarisation of the cited
literature needs a polarised top (single top). In tt̄ the linear Im C_tW term appears in the correlations through
a₀a₋* phases in (K₁⊗K₂)ρ_tt̄(K₁⊗K₂)†. Related: "production operators leave the single-W top-frame matrix unchanged"
holds inclusively; operators that polarise the top at LO (chiral four-quark operators, longitudinal polarisation in
qq̄ → tt̄) change F₀(q̂) through s·q̂, which survives in bins of W momentum and under acceptance.

Requested: move the CP-odd decay sensitivity to the joint matrix and say so in the prediction; restrict the
"unchanged" claim to the inclusive top frame and non-polarising operators, or test it per bin.

**Reply (team-lead, 2026-12-09):** Accepted. Prediction rewritten: no linear Im C_tW effect in any single-W matrix; it is in the WW and top–W correlations. The 'unchanged' claim is restricted to the inclusive top-frame matrix and non-polarizing operators; a chiral four-quark operator is in the set to show the exception.

> Reviewer: resolved (WP6 *prediction* and operator list).

## 7. WP6: "CP-odd: the imaginary parts" contradicts the AN's own CP map
Severity: major
Status: resolved

Location: plan lines 157-158; sec_formalism.tex:305-310.

Failure scenario: the CP-odd observables of objective 3c are defined as T_N-odd ones; CP-even absorptive SM effects at
NLO are read as CP violation, and one CP-odd real combination is missed.

Evidence: by eq. (cp) of the AN, Im S is equal for W⁺ and W⁻ (CP-even) while Δ and Re S change sign. The imaginary parts
are T_N-odd, not CP-odd; they are nonzero in the SM beyond LO from absorptive phases (the AN says so at
sec_formalism.tex:200-206), and vanishing "at LO in the SM" makes them null tests only of the LO simulation. CP-odd
observables are the CP-odd combinations of W⁺ and W⁻ (sums of Im ρ₊₋, Im D, Δ, Re S; differences of the rest), single and
joint; T_N-odd and CP-odd ones need no absorptive phase and are the natural targets for Im C_tW, Im C_tG at LO.

**Reply (team-lead, 2026-12-09):** Accepted. A *CP* entry defines the CP-odd observables by the AN's CP map (combinations of W⁺ and W⁻) and says the imaginary parts are naive-T-odd and test only the LO simulation.

> Reviewer: resolved (WP6 *CP*; the sums and differences match sec_formalism.tex:308-310).

## 8. WP6: the weights are not quadratic in c when an operator acts at both decay vertices, and Γ_t(c) is not addressed
Severity: major
Status: resolved

Location: plan lines 153-154, 162-163.

Failure scenario: a quadratic fit to weights that are quartic (or rational) in c gives wrong limits away from c = 0; the
listed validations do not see it.

Evidence: O_tW enters the t and the t̄ decay vertices of pp → tt̄ → bℓν b̄qq̄′; without restricting to one insertion the
amplitude is M₀ + c(M_t + M_t̄) + c²M_tt̄, so |M|² is quartic in c (degree 6 with a production insertion). The top width
depends on c; a fixed Γ_t in the full-chain matrix element changes the normalisation by Γ_t(c)/Γ_t(SM) per decay, which
is not polynomial. "Weights at c = 0 are 1" is true by construction; one generated sample at one c ≠ 0 tests one point.

Requested: state the truncation (one insertion per amplitude, NP ≤ 1, or linear in Λ⁻²) and the width treatment; add
the exact test "direct matrix-element evaluation at ≥ 3 further values of each c (and pairs) equals the polynomial to
machine precision on the same events", which fails for double insertions; add an effective-sample-size check of the
reweighted SM events at the quoted limits.

**Reply (team-lead, 2026-12-09):** Accepted. One insertion per amplitude, so the weight is exactly quadratic; fixed width, which drops out of the normalized matrices (said where rates are used). Validation: direct evaluation at three further values and pairs on the same events to machine precision, and the effective sample size at the quoted limits.

> Reviewer: resolved as asked. With one insertion per amplitude and a fixed Γ_t, |M(c)|² is exactly quadratic, and
> the direct-evaluation test checks it. What "exactly quadratic" now implies about the c² term, and how a
> normalisation made rational by the fixed width enters the likelihood, is new item 20.

## 9. The top-frame standard candle calibrates one number for energy flow, and its reference value is not yet reproduced
Severity: major
Status: resolved

Location: plan lines 32-34, 99 (WP2 *prediction*), and its use in WP3.

Failure scenario: the candle is presented as a calibration target for the hadronic observables but constrains only
F₀ (ρ₀₀), and the simulation already differs from the quoted LO value by 0.005, against a 3σ ρ₀₀ offset of 0.003
that the AN cannot yet explain.

Evidence:
- F₀ = m_t²/(m_t² + 2m_W²) = 0.697 for 172.5/80.4 GeV (massless b). The round-4 simulation gives F₀ = 0.692
  (numbers_top.tex, `topFzeroMC`), and the AN reports that F₀ rises with p_T^W (app_top_nu_sel.tex:13-14), which an
  unpolarised-top LO picture forbids (conditional F₀ is independent of q̂, item 6). Both are open surprises; the candle
  cannot be used before they are explained (b mass, off-shell W with event m_W*, selection on the partner, item 2). The
  card should take m_t, m_W, m_b, widths from the sample's param_card, and use NNLO (0.687, Czarnecki et al., already
  cited in the AN) or the ATLAS+CMS measurement for data.
- In the top frame energy flow measures F₀ only: F₋ − F₊ is rank-1 (odd); the four other rank-2 parameters are zero
  for unpolarised tops. So the candle is one number plus four nulls, not a calibration of the 5×5 rank-2 response, and
  F_R = 0 cannot be checked with energy flow.
- The useful consequence: in the top frame F_R = 0 implies ρ₊₊ = 0, hence (positivity) a vanishing + row, hence Δ =
  ρ₀₀ − 1 and S = −D. The odd parameters of the hadronic W⁺ then follow from the even ones; this is the route around
  item 3 and should be stated with its assumption, testable on the leptonic W.

**Reply (team-lead, 2026-12-09):** Accepted. The candle is described as one number plus nulls; F₀ uses the sample's masses (0.697); the two open surprises (0.692 in the simulation; the rise with the W transverse momentum) are to be explained before the frame is used, and that is in *Order*. The F_R = 0 relation is in *What changes* with its assumption and the leptonic-W test. NNLO and measured references come through WP1.

> Reviewer: resolved: *What changes* (one number plus nulls), WP2 *prediction* (sample masses, the two surprises)
> and *Order*. The statement "energy flow fixes the whole hadronic matrix" is correct in frame (ii), for the single
> matrix and for the joint one: positivity with ρ₊₊ = 0 removes the whole λ = +1 block, and on the remaining
> {0, −} space the identity and the even parameters span the Hermitian operators. Its scope needs to be stated:
> new item 21.

## 10. Claim (b) holds; the literature bullet on CP-odd hadronic access contradicts it
Severity: minor
Status: resolved

Location: plan lines 39-42 (correct), 79-81 (incorrect consequence).

Evidence: polar.py:14-15 and sec_formalism.tex:133-135: fermion-antifermion exchange (θ, φ) → (π−θ, φ+π) leaves the
l = 2 harmonics and flips the l = 1 ones; the even set is ρ₀₀, Re/Im ρ₊₋, Re/Im D (rank-2, 5), the odd set Δ, Re/Im S
(rank-1, 3). The split depends only on V-A with A_f = 1 and is the same for W⁺ and W⁻. Hence Im ρ₊₋ and Im D, reached
through sin 2φ and sinθ cosθ sinφ, are energy-flow observables (f_ImD = −5√2 s c sin φ is even); both are CP-odd under
eq. (cp). Line 80 ("CP-odd ... need quark–antiquark separation ... objective 3c on the hadronic side depends on charge
flow") is therefore false for these two; it holds only for Δ and Re S. With item 6, the hadronic-side CP-odd decay
effect enters through Θ_ab with a ∈ {Im D}, which energy flow measures.

**Reply (team-lead, 2026-12-09):** Accepted: the literature bullet now says energy flow reaches Im ρ₊₋ and Im D, and only Δ and Re S need quark–antiquark separation.

> Reviewer: resolved.

## 11. WP2 frames (ii) and (iii) are not fully defined
Severity: minor
Status: resolved

Location: plan line 93.

Evidence: (ii) "top-rest-frame helicity frame" has no x axis (the AN's alternative "x along the b of the same top",
sec_formalism.tex:92, is degenerate in the top rest frame, where b is back to back with the W). For single W the x axis
is irrelevant (diagonal), for the joint matrix it decides which correlations survive the average (item 1). (iii) "the
tt̄ helicity basis" for a W needs the boost chain (lab → tt̄ → t → W, which differs from lab → W by a Wigner rotation) and
the antitop axis convention ({k, r, n} versus {−k, −r, n} differ between papers) to compare with literature
coefficients.

**Reply (team-lead, 2026-12-09):** Accepted: frame (ii) has its boost chain and an x axis (plane of z and the top's direction in the tt̄ frame, with alternatives compared under item A); frame (iii) states the antitop convention of the reference used.

> Reviewer: resolved as a definition. The boost chain lab → tt̄ → top → W is well defined. Vectors transverse to z are
> unchanged by the last boost, so "x in the plane of z and the top's direction in the tt̄ frame" is a definite
> direction up to sign. What is still missing (the sign of x, which parent defines x for the W⁻) and the real problem
> with this choice (singular where the W is along its top, and it does not keep the entanglement) are new item 18, so
> that they are tracked in one place.

## 12. WP2 validations: the injected state needs the per-event conditional denominator, and the tt̄ reference is not specified
Severity: minor
Status: resolved

Location: plan lines 105-108.

Evidence: reweighting decay angles to an injected ρ is exact only with the event's own conditional density in the
denominator (from the matrix element), or on isotropically decayed events; with a bin-averaged denominator the
recovered matrix is not the injected one, and the test fails for a reason that is not a bug. At truth level the
estimator Θ_ab = E[f_a f_b] is already unit-tested on toy decays (joint.py docstring; sec_formalism.tex:276-278); the
injection adds information only if run through the analysis chain. "LO values from the literature" for the tt̄
coefficients need the same √s, PDF, scale and bins; the analytic LO tt̄ spin matrix evaluated at each event's
kinematics is a stronger known answer and is the same object item 1 needs.

**Reply (team-lead, 2026-12-09):** Accepted: the injection test is dropped from WP2 (the estimator is unit-tested; the chain test is WP5's closure); the tt̄ reference is the analytic matrix at each event's kinematics.

> Reviewer: resolved.

## 13. WP3 definitions: E2C angular variables, the declustering prediction, and the charge-flow analysing power
Severity: minor
Status: resolved

Location: plan lines 113-123.

Evidence:
- E2C as a function of the pair separation only is azimuthally integrated and carries ρ₀₀-type information; the
  off-diagonal rank-2 parameters need the E2C resolved in the azimuth of the pair vector about the jet axis relative
  to x. The card does not say which.
- "Declustering is the best single observable for the rank-2 parameters at parton level": with two partons both
  declustering and E1C return the decay angles (polar.py:5-9, leading order in 1/γ), so the parton-level comparison
  does not discriminate; the prediction belongs after shower and hadronisation.
- For W⁺ → ud̄ the two prongs are u (+2/3) and d̄ (+1/3), both positive; the analysing power of charge flow is set by
  ⟨Q_jet(u)⟩ − ⟨Q_jet(d̄)⟩, not by the usual u/d separation. The card's phrase should say so, since LEP jet-charge
  results for u versus d jets do not transfer directly.

**Reply (team-lead, 2026-12-09):** Accepted: E2C is defined with the pair's azimuth; the declustering comparison is after shower and hadronisation; the charge-flow analysing power is stated for u against d̄.

> Reviewer: resolved.

## 14. WP6 operator list: three of the decay operators have no linear effect on ρ
Severity: minor
Status: resolved

Location: plan lines 154-158.

Evidence: O_φq⁽³⁾ rescales V_L only: every normalised ρ is unchanged and, with BR(t → Wb) ≈ 1, so is the tt̄ rate; it is a
null test, not a sensitivity target. O_φtb (V_R) and O_bW (g_L) interfere with V_L in proportion to m_b, i.e. not at
all with the 5-flavour massless b of the samples: their linear weights vanish and their limits are quadratic only. Only
Re C_tW has an unsuppressed linear effect on the helicity fractions. The trace distance as "single figure of merit"
ignores that the measurement covariance differs by orders of magnitude between parameters (rank-1 hadronic parameters
unmeasured by energy flow); the expected χ² with the WP5 covariance is the figure of merit.

**Reply (team-lead, 2026-12-09):** Accepted: O_φq3 is the null test, O_φtb and O_bW are quadratic only, and the figure of merit is the expected χ² with the WP5 covariance (trace distance as an illustration).

> Reviewer: resolved.

## 15. WP4: "selection efficiency flat in the decay angles" cannot be met in the boosted categories
Severity: minor
Status: resolved

Location: plan lines 133-134.

Evidence: the plan's own bound (line 76-77, WP3 prediction) says the in-jet requirement truncates the decay-angle range
beyond m/(p_T R): the efficiency is zero there by construction. The requirement should be an efficiency known as a
function of the decay angles with small model dependence (which the response absorbs), not a flat one.

**Reply (team-lead, 2026-12-09):** Accepted: 'an efficiency that is a known function of the decay angles with small model dependence'.

> Reviewer: resolved.

## 16. Objectives not covered by any card
Severity: minor
Status: resolved

Location: step_5.md:41-87 against the WP list.

Evidence:
- The top rest frame and m(tt̄) at reconstruction level need both tops reconstructed (b-jet assignment in the resolved
  and boosted-W categories, the neutrino on the leptonic side); WP4 defines categories but not top reconstruction, its
  resolution and bin migrations.
- "Realistic systematic uncertainties": WP5 nuisances come from WP3 (shower, hadronisation, detector) and WP4
  (backgrounds); production modelling (ME scales, PDF, top mass, top-p_T reweighting, matching) is in neither card,
  although the round-4 AN has some of it (sec_syst.tex:139).
- An SM reference beyond LO for the states (NLO tt̄ spin correlations, NNLO F's) is needed to call any measured matrix
  "SM"; WP2 is LO truth only.
- The entanglement "expected significance" of outline §5 has no owner card (item 3).

**Reply (team-lead, 2026-12-09):** Accepted: top reconstruction is in WP4, production-modelling nuisances in WP5, references beyond LO in WP1, the entanglement significance in WP5.

> Reviewer: resolved (WP4 *definition*, WP5 *definition*, WP1 paragraph).

## 17. Wording: user objective 2e names the soft-drop mass
Severity: nit
Status: resolved

Location: plan line 115 versus step_5.md:56.

Evidence: the card has the soft-drop subjet angle and momentum sharing but not the soft-drop mass the user lists; one
sentence saying the mass carries no direct polarisation information (it enters through the selection) closes it.

**Reply (team-lead, 2026-12-09):** Fixed: one sentence in WP3.

> Reviewer: resolved.

## 18. Frame (ii): the bin average washes out the WW entanglement, and the chosen x axis is singular where the p_W bins select
Severity: major
Status: resolved

Location: plan, *What changes* ("in the top-rest-frame helicity basis it is a two-qubit state"); WP2 *definition* (ii)
and *prediction* ("Entanglement where the tt̄ state has it ..., diluted by the bin average"); WP5 (power at the SM
point).

Failure scenario: WP2 and WP5 build concurrence, Peres–Horodecki and an expected significance on the frame-(ii)
average. That average is separable in any bin that integrates over the W directions in the top frame, even for a
maximally entangled tt̄ state. The "first result" would then be a null result caused by the frame, not by the physics.

Evidence: a toy using the card's own decay map (scripts in `/tmp/rev5_twirl/`, outside the repository). Inputs: tt̄
spin singlet (also the m = 0 triplet); K = diag(√0.7, √0.3) for W⁺ helicities (0, −1) and diag(√0.3, √0.7) for W⁻
(+1, 0); z = q̂ in each top rest frame; x as in the revised card, toward the parent's direction (+k for the top, −k for
the antitop); the unnormalised (K₁U₁†⊗K₂U₂†)ρ(…)† summed over W directions. Minimum eigenvalue of the partial
transpose of the normalised two-qubit average:
| W directions in the top frames | min eig(ρ^T_A) |
|---|---|
| one event (fixed q̂₁, q̂₂) | −0.485 (entangled) |
| isotropic (inclusive bin) | +0.050 (separable; PPT is exact for 2×2) |
| both within cos > 0.8 of the anchor ±k | +0.0005 (boundary) |
| cones about a transverse axis, cos > 0.95 / 0.5 / 0 | −0.35 / −0.21 / −0.05 |

Reasons:
- z = q̂ varies event by event. Averaging over it applies a different local rotation to each W qubit, a twirl, and the
  per-event entanglement is averaged away. The x anchoring keeps a σ_x⊗σ_x correlation (C_kk times (π/4)², as the
  reply to item 1 intended). But a state whose only correlation is xx, with z-only local terms, is invariant under
  partial transpose, hence PPT and separable. "Correlations survive" is true; "entanglement survives" is not.
- Near q̂ ∥ ±k, x̂ turns with the azimuth of q̂ (the anchor is degenerate), so the transverse coherences are twirled
  there too. That is the region a cut on the W momentum selects: a high laboratory p_W means a W emitted along its top.
- Entanglement survives only in bins that restrict q̂ transverse to the anchor, at a cost in statistics.

Requested:
- Compute the frame-(ii) prediction per planned bin first (minutes; the decay map and the analytic ρ_tt̄ are already
  WP2 library items) before WP5 designs a test on it.
- Choose the frame or bins from that computation. Candidates: bins in the W direction in its top frame relative to
  {k, r, n}; or mapping each W qubit back to a fixed basis with the left inverse of K (that is, the tt̄ state measured
  with the W decays as analysers, and the honest name for the result).
- Expect the same twirl in the laboratory frame (inference, not computed).
- Finish the definition: the sign of x, and that the parent of the W⁻ is the antitop.

**Reply 2 (team-lead, 2026-12-09):** Accepted, and it is now the plan's statement of what is open (*What changes*). WP2 has a *first result* entry: the smallest partial-transpose eigenvalue of the bin-averaged predicted state in frames (i), (ii) and a fixed basis (ii′, each W mapped back to {k, r, n} of its parent, named as the tt̄ state measured with W decays as analysers), for the planned bins and for bins in the W direction; frame and bins are chosen from it before WP5 designs the test. The x-axis sign, the parents and the degeneracy at high W momentum are in the definition.

> Reviewer: resolved. *What changes*, the WP2 *first result* entry, frame (ii′) and *Order* do what was asked. "Diluted
> by the bin average" in the WP2 *prediction* is now superseded by the *first result* entry. It does not mislead,
> because that entry comes first and decides the frame.

## 19. WP3: "spin correlation doubled by reweighting" is unphysical near threshold
Severity: minor
Status: resolved

Location: WP3 *validation* ("repeated with the tt̄ spin correlation removed and doubled by reweighting").

Evidence: at LO the gg → tt̄ state near threshold is close to a pure singlet (correlation coefficients near −1 in
magnitude). Doubling them gives a matrix that is not positive, so the reweighting W(Ω|ρ_mod)/W(Ω|ρ_SM) is negative in
part of the decay phase space, and the "assumption must survive" test runs on a sample that is not a physical state.
Use a scaling that stays physical, for example ρ_tt̄ → λρ_tt̄ + (1 − λ)ρ_t⊗ρ_t̄ with λ ∈ [0, 1] (removed is λ = 0), and
take any enhanced variation from a physical alternative state. Or check positivity per event and report the fraction
of events with negative weights.

**Reply 2 (team-lead, 2026-12-09):** Revised: the spin correlation is scaled between the SM state and the uncorrelated state.

> Reviewer: resolved (WP3 *validation*).

## 20. WP6: with one insertion the c² term is a partial Λ⁻⁴ term, and the fixed-width normalisation is rational in c
Severity: minor
Status: resolved

Location: WP6 *definition* ("at most one operator insertion per amplitude ... exactly"; "the top width is kept
fixed").

Evidence:
- With one insertion, |M|² = |M₀ + Σcᵢ(M_i^t + M_i^t̄ + M_i^prod)|². This keeps the c² cross term M_t M_t̄* but drops
  2 Re(M₀* M_tt̄) (an insertion at both decay vertices), which is of the same order for O_tW. The c² coefficient is
  therefore a convention, not the Λ⁻⁴ result. That matters where the card relies only on c² terms. Im C_tW in any
  single-W matrix is purely c² (item 6). For O_φtb and O_bW the dropped interference vanishes with a massless b
  (helicity mismatch), so their quadratic terms are complete; this should be said.
- Fixed Γ_t: a decay operator multiplies the total weight by [Γ(t→Wb; c)/Γ_t]² (top and antitop). Per bin this is a
  global factor and cancels in the normalised matrices, as the card says. In a binned likelihood with yields, either
  the fake rate dependence (linear in Re C_tW) enters, or the weights are renormalised and the templates become a
  quadratic divided by a quadratic. State which one WP5 uses.

**Reply 2 (team-lead, 2026-12-09):** Revised: the card says the c² term omits the double-insertion interference and where that matters, that it vanishes for O_φtb and O_bW with a massless b, and that the WP5 templates are normalized per bin (ratios of quadratics, no rate information).

> Reviewer: resolved (WP6 *definition*, WP5 *definition*).

## 21. The F_R = 0 relation: scope and test
Severity: minor
Status: resolved

Location: *What changes* ("in that frame energy flow fixes the whole hadronic matrix under a stated assumption that the
leptonic W tests").

Evidence: the relation is exact in frame (ii) for the single and joint matrices (item 9 follow-up). Three limits
should go with it:
- It requires a left-handed b. It holds for the SM and for Re and Im C_tW. It fails for O_φtb (V_R) and O_bW (g_L),
  which produce a right-handed b and F_R ≠ 0, at order c². WP6 must not use it when those operators float.
- In the SM, F_R = 0.0017 at NNLO, so the derived rank-1 parameters carry a bias of that order. That is negligible
  unless the projected precision reaches it; state it.
- "The leptonic W tests it": the leptonic W in the same event is the W⁻ of the antitop. Testing F_R of the top that
  gives the hadronic W⁺ needs the leptonic W⁺ of ℓ⁺ events (decay-mode independence, with the item-2 caveat) or the CP
  map. Say which.

**Reply 2 (team-lead, 2026-12-09):** Revised: scope (no right-handed b, not used when O_φtb or O_bW float, bias of order F_R at NNLO) and which leptonic W tests it (same charge in the other lepton-charge events, or the CP map).

> Reviewer: resolved (*What changes*, top-rest-frame bullet).

**Second follow-up (2026-12-09, against commit e317cb7):** all 21 items resolved; none open. The design check is
closed.
