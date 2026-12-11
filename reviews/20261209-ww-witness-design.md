# Design check of WP2b: entanglement of the W pair with an event-dependent witness

Reviewer: general-kit:reviewer (design check, card only). Input: `planning/Vpol_tt_semi_plan.md` WP2b (lines
149-186, commit 4c19e42), with WP2, WP5 and *What changes* for context; items 1, 3, 5 and 18 of
`reviews/20261209-iteration5-design.md`; the docstrings of `bvana.joint`, `bvana.ttspin` and `bvana.polar`; the
reader summaries A1 and A2. Toys were run in `/uscms_data/d3/srothman/vpolgen/scratch_claude/wwwit_review/`
(`lam.py`, `null.py`, `null2.py`, `null3.py`, `init.py`). They call the library's `joint.basis`,
`joint.dualFunctions` and the `ttspin` prediction and witness, but nothing in the repository was written. The
toy phase-space point used below: gg, β = 0.25, cos Θ = 0.3, isotropic W directions, triads `top` (z = q, x toward
±k), hadronic W⁺ (indices 0-5), leptonic W⁻ (all nine). The predicted SM witness mean there is E[λ] = −0.129.

**Verdict: the truth-level construction is valid; revise the card before code.** No blocking item; 3 major, 4 minor.

**Follow-up pass (2026-12-09, against commit 252832b): 3 items open (item 2 major; items 6 and 7 minor); 1, 3, 4 and 5 are
resolved.** No new items. Item 2: control (a) has to be generated, not reweighted, because it leaves the support of
the SM states; it is also claimed as seen to fail before it exists. Item 6: the predictions of the weighted mean
and the expected gain are not quoted. Item 7: the threshold deviations, which go the other way from the high-mass
ones, are not flagged.

**Second follow-up (2026-12-09, against commit 3e2dd10): 1 item open (item 2, major).** Items 6 and 7 are
resolved, and there are no new items. Item 2: two of the newly named planted defects cannot make their checks fail
as the card states them. Control (b) sits at +0.05, and a 5% scale defect leaves it positive, so (b) has to be
compared with its computed expectation, or the planted defect raised to 30%. A flipped gg C_rk sign changes
E[w] − E[λ] by at most 3·10⁻⁴, far below the uncertainty (0.004 at 100k, about 0.001 at 4M), so that defect
belongs to the WP2 Θ comparison.

**Third follow-up (2026-12-09, against commit 3e5e3b0): no item open.** Item 2 is resolved, so all seven items
are resolved.

Answers to the questions of the request, where no item is needed:
- **Q1 (validity at truth level): correct for both branches.** Σ c_ab Θ_ab = Tr[P (Λ⊗1)ρ] for c_ab = Tr[P B_a⊗B_b]
  with the dropped indices zeroed, because (Λ⊗1)ρ = Σ_kept Θ_ab B_a⊗B_b. If σ is separable, (Λ⊗1)σ is separable,
  so it is positive (projector branch) and has a positive partial transpose (P^Γ branch). Hence
  E[w | ξ] = Tr[W(ξ) ρ(ξ)] ≥ 0 at every ξ, and E[w] ≥ 0 for any distribution of ξ and any c that depends on ξ
  only. The projector branch is not vacuous. Λ is not completely positive, so (Λ⊗1)ρ of an entangled state can have a
  negative eigenvalue: −1/6 for the maximally entangled 3×3 state (`lam.py`). Since
  (Λ⊗1)ρ = [ρ + (U⊗1)ρ^{T₁}(U⊗1)†]/2, this branch detects only NPT states. That is no restriction here. Three
  conditions, all true at truth level and all broken at detector level (item 1): c depends on ξ only; no selection
  on the decay angles; E[f_a f_b | ξ] = Θ_ab exactly.
- **Q2 (the map Λ): correct, and positivity is enough.** In the `bvana.joint` basis, B_0-B_5 are invariant under
  time reversal ρ → Uρ^TU†, U = exp(−iπJ_y), and B_6-B_8 change sign. B_6-B_8 are J_z/2, J_x/√2 and −J_y/√2.
  B_0 = diag(½, 0, ½) is not 1/3, but it is T-even, which is all the argument needs. Zeroing indices 6-8 equals
  (id + T)/2 to 7·10⁻¹⁶ on 20 000 random pure states, and the smallest eigenvalue of the image is −5·10⁻¹⁶. The
  Choi matrix has eigenvalues −½ (three times), so Λ is positive and not completely positive. Positivity suffices:
  (Λ⊗1)Σ p_i α_i⊗β_i = Σ p_i Λ(α_i)⊗β_i. The energy-flow measurement of the hadronic W measures exactly (Λ⊗1)ρ:
  exchanging the quarks is Ω → −Ω, which flips the l = 1 moments and keeps the l = 2 moments.
- **Q3, loopholes from conditioning: none.** For every outcome (q₁, q₂), the decays act with product Kraus operators
  K(q₁)⊗K(q₂). So conditioning on ξ, post-selecting regions of ξ (including joint functions of q₁ and q₂, such as
  their opening angle), using triads that depend on both W, and a ξ distribution that depends on the state all keep
  separable states separable. What the statement means is item 4.

## 1. Detector level: the validity rests on the response, and three statements in *open* are wrong
Severity: major
Status: resolved

Location: WP2b *definition* ("whatever the prediction used to build c (the prediction decides the power, not the
validity)", lines 163-165); *open, for later work packages* (lines 180-184).

Failure scenario: the reco-level analysis adopts the three statements of the *open* entry and treats validity as
settled. A response, acceptance, background or assignment effect that is mismodelled by a few percent then gives
E[w] < 0 for a separable state, and the result is a false entanglement claim.

Evidence:
- **The witness is tight**, so small biases change the sign. At the toy point, the minimum of the per-event witness
  over product states is 0.0000 for each of 20 events tested (alternating minimisation, `null2.py`). An
  over-corrected hadronic rank-2 response (correlations Θ_ab, a = 1-5, scaled by s) applied to the product state
  that minimises the witness gives E[w] = −0.010 at s = 1.05 and −0.020 at s = 1.10. The latter is 15% of the SM
  signal at that point. Random product states with every hadronic rank-2 row scaled by 1.1 reach −0.016. So "the
  prediction decides the power, not the validity" holds only for unbiased Θ estimators, that is at truth level. At
  detector level the null is "separable, and the response, efficiency and background models are correct within
  their uncertainties". Those uncertainties are nuisances on the size of the test (WP5), not only on the power.
- **"Their expectation is linear in Θ through the response"** is false once the selection depends on the decay
  angles. `bvana.polar.Response` itself gives the ratio (c + R t)/(1 + a·t), and the boosted categories remove part
  of the angular range by construction (plan line 89). The sign of a conditional mean survives a positive
  denominator, so a valid construction exists, but it is not "c composed with R":
  - with an acceptance ε(Ω|ξ), the accepted events are the decays of the locally filtered state
    (√F₁⊗√F₂)ρ(√F₁⊗√F₂)†, where F = ∫ε E_Ω, measured with a modified POVM. Filtering by an invertible F keeps
    separable states separable. The witness has to be built for that state, or the events weighted by 1/ε where
    ε > 0 everywhere;
  - c must lie in the row space of R(ξ), for each ξ;
  - the hadronic and leptonic responses must be conditionally independent given the angles. MET, the neutrino
    solution and the jet assignment couple the two sides, and a response that couples them can fake correlation.
- **"Bin migration of a separable state cannot violate"** holds only if two conditions both hold. First, the
  reconstructed W rest frames and triads differ from the true ones by a rotation. A wrong boost is not a rotation,
  and the resulting "angles" are not the decay distribution of any state. Second, the error on ξ is independent of
  Ω given ξ_true. It is not: the choice of the neutrino p_z solution uses the lepton, and the jet assignment uses the
  jets. Effects that break either condition belong to the response, not to migration.
- **"Separable admixtures only if they carry no spin correlation of their own"** is wrong. The angular distribution
  of a background or wrongly assigned "W" need not be a spin-1 decay distribution. Its dual-function moments y then
  describe a non-positive operator Σ y_a B_a: eigenvalue −2.5 for an asymmetric splitting with |cos θ*| > 0.9. Such
  an admixture shifts E[w] in either direction even when it is uncorrelated with the other W. Toy (`null3.py`): a
  pseudo-W fixed at its worst angle, times the physical leptonic W, gives w < 0 in 97% of the events, with a median
  of −0.139, the size of the SM signal (−0.129). The same 25° cap for all events averages to +0.016 at this point,
  so the sign and size depend on the shape. Wrong assignments also carry real tt̄ correlations (a b jet is a
  top-spin analyser). Backgrounds have to be subtracted with their own modelled w, and assignment errors belong in
  the response.

Requested: rewrite the *open* entry. State the detector-level null with the response as a nuisance. Name the
construction under an angle-dependent acceptance (filtered state, or 1/ε). Replace the three statements by the
conditions above. Put the response, efficiency, background-shape and assignment uncertainties into the WP5 size
scan, with the tight separable control of item 2 run through the full reconstruction.

> Claude: Accepted; the *open* entry is replaced by *beyond truth level* in the card, which withdraws the three statements. It now says: the witness is tight, so the detector-level statement is a test of "separable at truth level, folded through the response" with the response uncertainty in the null, calibrated by the witness-tight control folded through the same simulation; an angle-dependent selection makes the expectation a ratio, so the witness is built for the locally filtered state or events are weighted by 1/ε where ε > 0 (decided in WP5 from the measured efficiency); ξ errors that depend on the decay angles belong to the folded null; backgrounds and wrong assignments are subtracted with their uncertainty, not treated as a separable admixture.

> Reviewer: resolved. *Beyond truth level* (plan lines 214-225, commit 252832b) withdraws the three statements and
> states the folded null, the filtered-state or 1/ε construction, the angle-dependent errors of ξ and the
> subtraction of backgrounds and wrong assignments. Two conditions are not named: c in the row space of R(ξ), and
> the coupling of the two sides' responses (MET, neutrino solution). Both are covered as long as the folded null of
> (i) uses a simulation that models them. Nothing more is needed at the card level.

## 2. The null controls are deep inside the separable set and pass a 60% defect
Severity: major
Status: resolved

Location: WP2b *validation* (lines 175-179).

Failure scenario: a scale or normalisation defect in the hadronic dual functions, an estimator or a response passes
every listed null, and the witness reports entanglement for separable states (item 1).

Evidence (`null2.py`, toy point above; E[w] for three separable controls, with the hadronic rank-2 correlations
scaled by s as a planted defect):
| s | uncorrelated ρ_t⊗ρ_t̄ (card) | PPT-boundary mixture p*ρ_tt̄ + (1−p*)ρ_t⊗ρ_t̄ | witness-tight product state |
|---|---|---|---|
| 1.00 | +0.180 | +0.051 | +0.000 |
| 1.05 | +0.179 | +0.042 | −0.010 |
| 1.10 | +0.179 | +0.034 | −0.020 |
| 1.30 | +0.177 | +0.002 | −0.059 |
| 1.60 | +0.174 | −0.048 | −0.119 |

The card's controls are the reweighted sample without spin correlation and the pairing of W from different events.
Both give a product state at every ξ, at +0.18, and neither goes negative even for a 60% defect. The random-product
check tests only the algebra of c, not the estimator chain. "E[w] = E[λ]" is a closure on events generated from the
same prediction. Only the first validation has a named planted defect.

Requested:
- Add a **witness-tight separable control** through the estimator chain: at each event's ξ, the product state that
  minimises Tr[W(ξ)σ]. Alternating minimisation of the bilinear form finds it, and the exact minimum is 0. Its decay
  angles are generated from W(Ω|σ*), because reweighting from the SM sample fails where the SM support
  ({0, −1}⊗{0, +1} in the top triads) excludes σ*. Expected E[w] = 0; it must fail for a planted 5% scale.
- Add the **classical-correlation control the user's narrative needs**: the tt̄ state mixed to the PPT boundary
  (exact separability for 2×2, kept by the local filtering), or dephased in {k, r, n}. Same spin correlation sign,
  no entanglement.
- Name the planted defect seen to fail for each validation, the random-product check included. The alternating
  minimisation also replaces random sampling there.

> Claude: Accepted. The validation entry now names four controls generated by reweighting the decay angles: (a) the per-event product state that minimises the witness (expectation 0; planted defect: a 5% scale error of the hadronic rank-2 terms), (b) a classically correlated state on the PPT boundary, and the two deep-interior ones (c, d) kept only for gross errors, each run through the same chain at every level. They are not implemented yet: they are the first code of the next step.

> Reviewer: still open, on three points of the revised *validation* entry (plan lines 206-213).
> - **Control (a) cannot be made by reweighting the decay angles.** In the `top` triads every SM W⁺ state lies in
>   {0, −1}, and its decay density vanishes at θ = 180°: 1·10⁻³³ for diag(0, 0.68, 0.30) (`zero.py`). The W⁻
>   density vanishes at θ = 0. The state that minimises the witness leaves that support. In 200 events at the toy
>   point (`support.py`), its W⁺ population of +1 has a median of 0.27 and a maximum of 0.50 for the
>   hadronic-rank-2 witness, and up to 0.99 with all parameters; its W⁻ population of −1 reaches 0.84. A state with
>   a +1 population of 0.27 has density 0.055 at θ = 0 and a positive density at 180°, so the weight
>   W(Ω|σ*)/W(Ω|SM) diverges at the SM zero. The weights then have infinite variance, and a finite sample does not
>   populate the region. Generate the angles of (a) from W(Ω|σ*) at each event's ξ, as the item requested. Do not
>   reweight. (b), (c) and (d) stay inside the SM support if (b) is built as a filtered tt̄ state, so reweighting is
>   fine for them.
> - **"Seen to fail for a 5% scale defect"** is written as done, but the reply says control (a) is not implemented.
>   The −0.010 at 5% is this review's toy, not the project's chain. Write "must fail" until the chain has shown it.
> - **No planted defect** is named for (b) or for E[w] = E[λ]. Candidates: a 30% scale for (b) (its threshold in
>   the item-2 table), and a frame-sign or swapped-charge defect for E[w] = E[λ].

> Claude: Accepted. The card now says control (a) is generated from the minimising product state itself, with the reason (the SM densities vanish where that state's do not); the "seen to fail" claim is withdrawn (the 5% figure is attributed to your toy, and the controls are stated as not implemented); planted defects are named for (b) (the same scale error) and for the E[w] = E[λ] check (the sign of the gg C_rk term, the exchange of the W⁺ and W⁻ fermions).

> Reviewer: still open. Control (a) is now generated from its own state, and the "seen to fail" claim is withdrawn
> (plan, *validation*, commit 3e2dd10). Two of the newly named planted defects, however, cannot make their checks
> fail as the card states them:
> - **(b) with a 5% scale defect.** The PPT-boundary state is not on the witness's zero face. At the toy point it
>   gives E[w] = +0.051, and a 5% scale moves it only to +0.042 (item-2 table). A test of "E[w] ≥ 0" cannot fail for
>   this defect; it fails only from about 30%. With a 5% defect, (b) works only as a comparison of E[w] with its own
>   computed expectation Tr[W σ_b], which is exact and known per event. Even then the shift of about 0.009 must
>   exceed the uncertainty, which holds at 4M events but not at 100k (inclusive σ ≈ 0.004, so about 2σ). Say which
>   comparison (b) makes, or plant 30%.
> - **E[w] = E[λ] with the gg C_rk sign flipped.** The check compares Tr[W_wrong ρ_true] with Tr[W_wrong ρ_wrong].
>   With the sign of the gg C_rk term flipped (`crk.py`, both W with all parameters, isotropic W directions, eight
>   points with β 0.25-0.9 and cos Θ 0.3/0.7, C_rk up to 0.18), the difference is at most 3·10⁻⁴. The statistical
>   uncertainty is 0.004 at 100k and about 0.001 at 4M. This check cannot see that defect. Where C_rk enters linearly
>   is the WP2 comparison of the measured Θ with the filtered prediction, so the defect belongs there (to be shown
>   there). The other named defect, the exchange of the W⁺ and W⁻ fermions, is a sound choice for E[w] = E[λ].

> Claude: Accepted, both points. Control (b) is now tested against its own exactly computed expectation (the 5% defect is a 0.009 shift there), not against zero. The sign of the gg C_rk term is removed from the E[w] = E[λ] check and planted in the comparison of the measured Θ with the prediction per frame and bin (the check that can see it); the exchange of the W⁺ and W⁻ fermions stays as the planted defect of E[w] = E[λ].

> Reviewer: resolved (plan, *validation*, commit 3e5e3b0). Each check now has a planted defect it can see. Control
> (a) is generated from its own state and tested against 0. Control (b) is compared with its exactly computed
> expectation. E[w] = E[λ] has the fermion exchange, and the C_rk sign moves to the Θ comparison. For the
> implementation: "+0.05" and "0.009 (2σ at 100k)" are values at this review's toy point. When (b) is coded, its
> expectation and the size of the shift come from the sample itself.

## 3. The prediction conditions on the initial state, which data do not have
Severity: major
Status: resolved

Location: WP2b *definition* (ξ includes "initial state", line 153); *prediction* (lines 171-174).

Failure scenario: the power quoted for the method, and in particular the case that decides whether the hadronic W
without charge information is worth pursuing (−0.034), is used to plan the data analysis. In data, gg and qq̄ are not
distinguished, and neither is which beam carries the quark.

Evidence (`init.py`, same toy point, 85% gg and 15% qq̄ as an illustrative mixture):
| | E[λ], initial state known (event-wise 0.85 λ_gg + 0.15 λ_qq̄) | E[λ], c from the mixed state at the same kinematics |
|---|---|---|
| β = 0.25, cos Θ = 0.3 | −0.110 | −0.068 (−0.068 with both qq̄ orientations) |
| β = 0.40, cos Θ = 0.7 | −0.067 | −0.029 (−0.028) |

Near threshold qq̄ is a triplet with correlations of the opposite sign (here λ_qq̄ = −0.004), so a 15% admixture
removes 40-55% of the mean. That is a factor of about 2.5-5 in the number of events. Validity is not affected (Q1: a
mixture over unobserved variables is a coarser conditioning), only the power. The same holds for β and
cos Θ, which in data come from the reconstructed neutrino; that is item 1.

Requested: define ξ as observables (no initial state; qq̄ symmetrised in the sign of cos Θ). Build the predicted
state at the observed ξ as the PDF-weighted mixture, the gg fraction a function of m(tt̄) and y(tt̄). Quote the
predictions with it, keeping the truth-labelled numbers only as an upper bound.

> Claude: Accepted and implemented. `ttspin.predictWW` takes the probability of gluon fusion and mixes the two states with their decay rates into the event's W directions (test `test_mixedInitialState`); `wwState.py` takes that probability from the records in bins of (β, |cos Θ|, |y(tt̄)|). On 100k events the expected eigenvalue goes from −0.164 to −0.092 at threshold with both W's rank-1 parameters and from −0.067 to −0.031 with the leptonic W's only; the estimator on the events follows (−0.093 ± 0.012, −0.033 ± 0.010). The card's table has both, with "truth" marked as a reference only. At high mass nothing changes (gg dominates).

> Reviewer: resolved. The *definition* now restricts ξ to observables. `predictWW` (diff 4c19e42..252832b) mixes
> the unnormalised `rhoWW` of gg and qq̄, which carry the decay rates into the event's W directions, and then
> normalises. That is the conditional mixture asked for. `test_mixedInitialState` would fail for the plausible
> wrong form, a mixture of normalised states, because its reference mixes the unnormalised ones. The gg probability
> comes from truth labels in bins of (β, |cos Θ|, |y|), not from the decay angles, so c still depends on ξ only.
> I recomputed the table from `scratch_claude/ww_quick3.npz` (the witness sums): mixture threshold E[λ] = −0.0923,
> w = −0.0932 ± 0.0121, and leptonic −0.0312, −0.0328 ± 0.0100. Both match the card and the reply.

## 4. What the statement is about: the W pair conditional on the b momenta, equivalent at LO to tt̄ entanglement
Severity: minor
Status: resolved

Location: WP2b title and *definition* ("A negative mean rejects 'separable at every ξ'", line 165); the user-facing
aim "entanglement of the W⁺W⁻ spin state".

Failure scenario: the note says "the W pair is entangled". A reader takes this to mean the W⁺W⁻ spin state at given
W⁺W⁻ kinematics. What is tested is something else, and at LO it is equivalent to what the tt̄ measurements already
show.

Evidence: ξ contains q₁ and q₂ in the parents' rest frames, which together with the W momenta fix the top momenta
and hence the b momenta. The tested states are therefore the W spin states conditional on the b quarks: the
post-decay states of 2307.06991 and 2401.10988. At LO each is a local invertible filtering of ρ_tt̄(β, Θ, initial
state) (*What changes*; design review item 1). So "some ρ(ξ) is entangled" holds if and only if some ρ_tt̄ at fixed
production kinematics is entangled. Tracing the b's at fixed W kinematics mixes over q, which is the twirl of review
item 18 and the separable bin averages of the first result. That state is not tested, and the first result suggests
it is separable. The statement remains a legitimate one (Q3 above: no loophole). Its novelty is the qutrit witness
and the hadronic W as analyser, not a new entanglement.

Requested: state the tested null as "the W spin states conditional on the full kinematics, including the b
directions, are separable", with the LO equivalence to tt̄. Name what is not claimed: the W pair state with the b
quarks traced out. Also state that the decay-angle tomography assumes quantum mechanics (the locality bullet of
WP1).

> Claude: Accepted: the definition now says what the statement is about (the W pair's spin state given the W directions; at LO the tt̄ state seen through the decays; not the state with the b quarks and W directions integrated out, which the first result finds separable) and lists the three truth-level conditions.

> Reviewer: resolved (plan lines 172-176). The QM-assumption sentence was not added. The WP1 bullet on locality and
> on how the note words its statements (lines 86-88) covers it.

## 5. Binned alternatives: fictitious states, a biased per-bin witness, and an undefined threshold frame
Severity: minor
Status: resolved

Location: WP2b *binned alternative* (lines 167-170).

Failure scenario: (a) "Each bin is its own state" is read as the state of the bin's W pairs. (b) The per-bin
witness is taken as the smallest partial-transpose eigenvalue of the measured bin matrix, which is biased negative,
so separable bins show entanglement. (c) The threshold frame is undefined for most events.

Evidence:
- (a) A bin average in triads that turn with q is a "fictitious state" (2407.01672, reader A1: "finding non-zero
  entanglement only shows that there exists a quantum sub-state that is entangled"). It is a valid density matrix,
  and its NPT carries the same content as the witness ("separable at every ξ in the bin" is rejected). It is not the
  state of any ensemble.
- (b) λ_min is concave, so E[λ_min(ρ̂^Γ)] ≤ λ_min(ρ^Γ): on a separable boundary bin the estimate is negative on
  average. 2307.06991 has to calibrate exactly this bias with a calibration region (reader A2). A per-bin witness
  fixed from the prediction (WP5: chosen on an independent sample) is linear and unbiased. The card does not say
  which is used.
- (c) "z = q and x toward the other W's direction": q₁ and q₂ live in different rest frames, and they coincide only
  at β = 0, so a common frame (or the transport) has to be named. x is degenerate where the angle between the W is
  0 or π, which are the end bins of the proposed binning. The two triads must then be fixed jointly (for example
  both toward the beam), or the azimuthal choices twirl the coherences there.

Requested: word the bin results as fictitious states with their meaning. Use per-bin witnesses fixed in advance,
and combine them with non-negative weights. Complete the threshold frame definition, including the degenerate
configurations.

> Claude: Accepted: the binned entry says a bin average in event-dependent triads is a fictitious state (arXiv:2407.01672) whose negative partial transpose shows only that some state in the bin is entangled; the per-bin witness is fixed in advance from the prediction (this is what the comparison on the events already does); the threshold frame is defined with both q in laboratory-aligned components of their parents' rest frames (pure boosts from the tt̄ frame), undefined only for parallel or antiparallel W.

> Reviewer: resolved (plan lines 177-185). On my point (c): with x of each W toward the other W, nearly parallel
> directions q₂ = q₁ + δ give x₁ ∝ δ⊥ and x₂ ∝ −δ⊥. The two triads therefore turn together, a joint rotation, and do
> not twirl the pair independently. The degenerate set has measure zero, as the card says, and needs no separate
> convention.

## 6. Unweighted mean: events predicted separable dilute the witness
Severity: minor
Status: resolved

Location: WP2b *definition* ("its mean over the events of a region", line 163); *prediction*.

Failure scenario: the region mean includes events with λ(ξ) ≥ 0. They add a positive mean and the full per-event
variance (rms 1.3-1.9) and contribute no power, which understates the reach. That matters most for the inclusive
and the hadronic-rank-2-only cases (−0.021).

Evidence: any weight h(ξ) ≥ 0 that depends on ξ only keeps E[h w] ≥ 0 under the null (Q1), and so does any positive
rescaling of c(ξ). The expected significance is Σh λ / √(Σh² Var(w|ξ)). By Cauchy-Schwarz it is maximised by
h ∝ max(0, −λ)/Var(w|ξ), which gains a factor √E[λ₋²]/|E[λ]| ≥ 1 over h = 1 (for constant variance). Not
computed: it needs the events' ξ distribution; on the 200k sample it takes seconds.

Requested: define the statistic with this weight (from the prediction, so independent of the data). Quote the
predictions for both the unweighted and the weighted mean.

> Claude: Accepted and implemented: h = max(0, −λ)/Var(w|ξ) with the variance from the prediction (`ttspin.witnessVariance`, checked against a weighted Monte Carlo in `test_variance`). On 100k events with the mixture the inclusive significance goes from 7.5 to 10.2σ (both W) and from 3.1 to 3.9σ (leptonic W only).

> Reviewer: still open, only on the quoting. The weight is right (plan lines 164-166). I checked
> `witnessVariance` term by term: Σ c_ab c_cd Θ_ef T[a,c,e] T[b,d,f] minus the squared mean, with a Gauss-Legendre
> × uniform-φ rule that is exact for the degree-6 integrands. `test_variance` compares it with an independent Monte
> Carlo. Two things the item asked for are missing:
> - The *weighted* column gives measured values only. The predictions are in the same output (`ww_quick3.npz`,
>   Σhλ/Σh). For the mixture, by mode both W / leptonic W / neither: inclusive −0.133, −0.060, −0.034 (expected
>   10.7, 4.6, 1.5σ); m(tt̄) < 400 GeV −0.156, −0.067, −0.038 (9.2, 4.1, 1.3σ).
> - The significances in parentheses, and the reply's "7.5 → 10.2σ" and "3.1 → 3.9σ", are observed values. The
>   expected ones are 6.8 → 10.7σ and 2.5 → 4.6σ. So the expected gain is 1.6 and 1.8, not "about 1.3" as the card
>   says (line 201). Label observed and expected, and quote the expected gain.

> Claude: Accepted: the card quotes the predictions of the weighted mean (−0.133, −0.060, −0.034 inclusive; −0.156, −0.067, −0.038 at threshold), the expected gain (6.8 → 10.7σ and 2.5 → 4.6σ, a factor 1.6 to 1.8) and says the table's significances are observed ones. I took these numbers from your report (`sig.py` on `ww_quick3.npz`); the 4M-event run regenerates them.

> Reviewer: resolved. The *prediction* entry (commit 3e2dd10) gives the weighted predictions, the expected gain of
> 1.6 to 1.8, and labels the table's significances as observed.

## 7. Prediction against measurement: one case is 1.8σ off and mislabelled, two cases have no measured value
Severity: minor
Status: resolved

Location: WP2b *prediction* (lines 171-174).

Failure scenario: "−0.034 with neither (measured −0.013 ± 0.012: no sensitivity)" leads a reader to conclude that the
energy-flow-only case is insensitive. It is not: the prediction is 2.8σ from zero at the 200k statistics. The
measured value is 1.75σ from the prediction (−0.021 ± 0.012). That is not yet a surprise by the project's rule,
but it is the case that decides item 3.

Evidence: arithmetic from the card's own numbers. The inclusive (−0.057, −0.021) and high-mass (−0.171, −0.067)
predictions have no measured values next to them.

Requested: replace "no sensitivity" by the expected and observed significances. Quote the measured values for every
predicted case, from the 4M run when it is in.

> Claude: Accepted: the sentence is replaced by a table with predicted and measured values for every case, and the high-mass region is named as open: there the measured values are 1.2 to 2.4σ below the predictions, all in the same direction, on 845 events. The 4M-event job (cluster 86775959) decides it before anything is built on the high-mass numbers.

> Reviewer: still open. The table and the high-mass flag are what was asked, and I reproduced the high-mass
> deviations from `ww_quick3.npz` (truth: 1.2, 1.7 and 2.4σ). The "Open" sentence is one-sided, though. At
> threshold the measurements deviate the other way, toward zero:
> - truth reference: both W −0.164 against −0.142 ± 0.013 (1.6σ); neither −0.034 against −0.001 ± 0.017 (2.0σ);
> - mixture, weighted: all six inclusive and threshold measurements are less negative than their predictions
>   (item 6 follow-up), each by at most 1.1σ.
>
> These numbers share events, so they are not independent evidence. Still, a sign that changes between threshold and
> high mass is the pattern a m(tt̄)-dependent mismodelling of the prediction would give. The project's rule calls the
> 2.0σ case a surprise. "The 100k-event measurement cannot resolve it at threshold" (line 202) is true for the
> mixture (expected 0.6σ) but not for the truth reference (expected 2.0σ, observed 0.0σ). The card also replaced
> the earlier 200k-event values (−0.160 ± 0.009, −0.070 ± 0.008, −0.013 ± 0.012), which were closer to the
> prediction, with a 100k-event set, and does not say which events those are. Extend the "Open" sentence to the
> threshold deviations, so that the 4M run is read for both regions. Say whether the 100k events are a subset of
> the 200k.

> Claude: Accepted: the open sentence now lists the deviations in both directions (high mass more negative; threshold less negative, including the 2.0σ-expected, 0.0σ-observed "neither" case of the truth reference and the weighted mixture values), drops "cannot resolve", and names the events (first 100k of TTsemi_incl0; the earlier 200k values used the first 200k with the truth initial state).

> Reviewer: resolved. The "Open" sentence (commit 3e2dd10) now names the deviations in both directions, including
> the truth "neither" case at threshold (expected 2.0σ, seen 0.0σ). It drops "cannot resolve", identifies the
> 100k events as the first 100k of the 200k, and says that the 4M run regenerates the table.
