# E. Tools

Reader E, survey `vpol-iteration5`. Four sources, full text read from `literature/.cache/<id>/` (`text.txt`, LaTeX
in `src/` for tables, equations and appendices; one figure read with the adapter's figure tool). Reader remarks that
are not in a source are marked *Reader remark* and are inferences, not results.

## 2609.02794 — MadSpin2: automated spin-entangled decays of heavy resonances via the spin-density matrix formalism (2026)
- relevance: high; read: Sec. 2 (approximations, Table 1), Sec. 4.3 (run modes), Sec. 5.3 (helicity blocks in
  dileptonic tt̄), Sec. 6.1 (top lineshape), Sec. 6.2 (polarised ZZ at NLO), Sec. 6.4 (SMEFT interference), App. A
  (decay syntax incl. semileptonic tt̄, option table, polarisation-aware decay), App. B (unweighting).

**What it is.** MadSpin2 ships with MG5_aMC v3.8.0 and later (and MadGraph7). It keeps the FLMW decay procedure
(production event, decays generated separately, accept/reject with a matrix-element ratio) but evaluates the full
matrix element as the contraction of a production spin-density matrix with the decay spin-density matrices
(Eq. 2.2–2.3, ρ_prod^{λλ'} ρ_dec^{λλ'} over the resonance helicities λ, λ'), instead of computing the full matrix
element. Six `spinmode` values: legacy `none` (no spin correlations, no width), `onshell_v1`, `madspin_v1`, and three
density-matrix modes: `onshell` (strict NWA, resonances exactly on shell), `madspin` (FLMW with off-shell momenta
in the matrix element, Breit–Wigner reshuffling, gauge-dependent like the decay-chain approximation) and `PA`
(multiple-pole approximation: on-shell matrix elements, then reshuffled to a Breit–Wigner). Default is `madspin`.
The reshuffling keeps √ŝ fixed (a "dead zone" below threshold remains, e.g. no m(tt̄) < 2m_t for pp → tt̄).

**Q1 Polarised resonances, frames, interference.** Three routes (App. A.3): (i) a polarised production sample made
with the MG5_aMC polarised syntax (e.g. `{T}`; ref. [38] = BuarqueFranzosi:2019boy, i.e. 1912.01725): MadSpin2
follows the frame chosen at generation and restricts the contraction to those helicities; (ii) decaying an
*unpolarised* sample while writing extra LHE weights, one per polarisation state, via
`set keep_weight_for_polarization_vector [0, T]` and `set keep_weight_for_polarization_fermion [L, R]` (Cartesian
product over decayed particles: tt̄Z with all three decayed gives eight weights); (iii) `set pure_interference <particle> = <h> <h'>`
returns a single helicity-interference block (diagonal projector D± or an off-diagonal pair, e.g. `z = 0 T`, `t = + -`);
such samples integrate to zero by construction and are only seen by observables resolving the decay orientation.
The frame for (ii)/(iii) is `frame_id`, a bit mask over the external legs: the selected legs' momenta are summed and
the event is boosted to their rest frame; default 6 = the two initial-state legs = partonic c.m. frame; it is taken
from the run card unless the MadSpin card sets it. For the ZZ study the polarisation is defined in the ZZ rest frame
with each boson's flight direction as axis (helicity basis). For off-shell vector bosons the polarisation sum runs only
over transverse and longitudinal states (the fourth, auxiliary polarisation is dropped as "highly suppressed").
For two spin-½ particles the 16-entry contraction splits into nine real blocks: four diagonal (polarised cross
sections) and five with at least one off-diagonal index (interference, zero cross section).

**Q1/Q2 spin correlations and accuracy.** Production and decay spin correlations are exact at tree level within the
NWA/decay-chain approximation (Table 1 ticks spin correlations for all three density modes and lists their
identical-particle treatment as exact; helicity decomposition is available only in the density modes). NLO: FLMW is "not fully NLO accurate" (LO
decay matrix elements, no loops connecting production and decay, Born matrix element for S events). MG5_aMC cannot
generate polarised samples at NLO (feature promised for MadGraph7); MadSpin2 gives NLO polarised components by
reweighting an NLO unpolarised sample (Sec. 6.2, pp → ZZ → e⁺e⁻μ⁺μ⁻). Option `fixed_order` (NLO counter-events) is
only allowed in `onshell`/`onshell_v1` and refused in `PA` and `madspin`. Achieving NLO-accurate production spin
correlations needs spin-density-matrix versions of the NLO subtraction ingredients, "currently unavailable"
(Conclusion). Supports N-body decays, loop-induced production (density matrices from MadLoop, helicity filter off),
non-positive-definite samples (SMEFT interference-only), identical particles in production and decay.

**Q2 Usage relevant to semileptonic tt̄.** Decay chains: `decay t > w+ b, w+ > mylep vl`. Semileptonic tt̄ needs the
`@` group suffix, otherwise each top draws its channel independently and fully leptonic and fully hadronic events
appear:
`decay t > w+ b, w+ > l+ vl @1` / `decay t~ > w- b~, w- > j j @1` / `decay t > w+ b, w+ > j j @2` /
`decay t~ > w- b~, w- > l- vl~ @2`. In the density modes each event draws one group with probability
BR_g/Σ BR_g', and grouping forces the `joint` accept/reject (`unweighting` ignored, logged). `BW_cut` (default from
`bwcutoff` in the banner, 15 if no banner) limits virtualities; with m_t = 173 GeV, Γ_t = 1.4915 GeV, cutoffs at 151
and 195 GeV. The off-shell density matrix in standalone mode uses a star syntax (`p p > h, h > z z*`), only in
standalone mode, not in event generation.

**Validation.** `onshell` vs `onshell_v1` matrix elements agree point by point to at least O(10⁻⁶) over many
processes incl. nested chains `decay t > w+ b, (w+ > e+ ve)` (Fig. 2, tt̄Z: median relative difference 4.66 × 10⁻¹⁰).
Dileptonic tt̄ (`madspin` mode), helicity basis (k̂, n̂, r̂) in the parent rest frame: the four diagonal blocks reproduce
cos θ_k^{ℓ+} but not cos θ_n^{ℓ+} cos θ_n^{ℓ−} or Δφ(ℓ⁺ℓ⁻); adding the five interference blocks restores closure; the
whole C_nn sits in the (I, I) block. Loop-induced: Tr ρ vs |M|² relative agreement 2 × 10⁻¹³ (gg → W⁺W⁻); production ⊗
decay convolution vs full ME 3 × 10⁻¹⁰ (gg → Z* g). SMEFT interference ME vs MG5_aMC: relative 10⁻⁸. Top lineshape: FLMW
(`madspin`) and MPA (`PA`) bracket the full LO W⁺W⁻bb̄ result near the pole; their difference is proposed as a
"lineshape uncertainty"; m(Wb) and p*_b in the Wb rest frame are most affected, p_T(b) little.

**Q3 SMEFT.** Sec. 6.4 uses `import model SMEFTsim_topU3l_MwScheme_UFO`, `generate p p > t t~ NP=1 NP^2==1` (pure
interference term, linear in c_tG), all Wilson coefficients 0 except c_tG = 1. Convention stated:
O_tG = g_s Q̄σ^{μν}T^A t H̃ G^A_{μν} with c_tG O_tG/Λ² + h.c.; d_V^g = √2 Re[c_tG] v m_t/Λ² (CP-even chromomagnetic),
d_A^g = √2 Im[c_tG] v m_t/Λ² (CP-odd chromoelectric). Legacy MadSpin could only decay such non-positive samples
with `spinmode=none`; now `onshell` keeps spin correlations, which change the normalised Δφ(e⁺e⁻) of the
interference term by up to 25 %; without spin correlations the interference and SM shapes are identical. Output is
weighted by default for an interference-only setup (`decay_output`). The interference is computed at LO only; a
K-factor for it is "left to a dedicated phenomenological study". No quadratic (NP²==2) or multiple-insertion terms
studied, no width treatment discussed beyond BW_cut.

**Q4 Pitfalls stated.** Options set outside their mode are silently ignored ("with no warning"). Polarisation
fractions are frame-dependent; `frame_id` must be set. Sum of polarised components ≠ unpolarised; helicity interference
is at most 2 % per bin for the two ZZ observables shown. `madspin_v1` "strongly underestimates" the sub-threshold
m(tt̄) region in tt̄j. Identical particles in production and decay: legacy default `average` is ordering-dependent;
density modes are unambiguous. In `madspin` mode the maximum weight is extrapolated from a finite probe and is
"occasionally" exceeded. Tree-level spinor routines (HELAS) assume on-shell masses.

**Q5 Truth reference.** MadSpin2 does not write a per-event ρ. It gives per-event weights of each helicity block
(diagonal and interference), which is a partial truth reference for polarisation fractions and interference terms in
a chosen frame. *Reader remark (inference, to test):* whether a W inside a nested chain `t > w+ b, w+ > ...` can carry
`keep_weight_for_polarization_vector` weights, and whether `frame_id` can select the top rest frame for it, is not
stated; the ttZ example only shows top-level resonances. A test: decay a tt̄ sample with `keep_weight_for_polarization_vector [0, T]`
and check whether W weights appear and sum to the nominal.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| C_nn from (I,I) block | ⟨cos θ_n^{ℓ+} cos θ_n^{ℓ−}⟩ = +0.03654, C_nn = 0.329 | ± 0.00056; ± 0.005 (stat.) | pp → tt̄, 13 TeV, LO, both tops leptonic, `madspin` mode, C_nn = 9⟨…⟩ as stated | Sec. 5.3 | "〈cos θℓn+ cos θℓn− 〉 = +0.03654 ± 0.00056, corresponding to Cnn = 0.329 ± 0.005, in agreement with the NLO SM prediction of 0.326 ± 0.002" |
| C_nn reference values quoted | NLO SM 0.326; CMS 0.329 | ± 0.002; ± 0.020 | from refs. [52], [53] | Sec. 5.3 | "with the CMS measurement of 0.329±0.020" |
| diagonal blocks miss spin correlation | 4-block sum fails for C_nn and Δφ(ℓℓ) | — | dileptonic tt̄ | Sec. 5.3, Fig. 4 | "the fourblock sum fails visibly — the ratio acquires a pronounced slope — and is restored to unity only once the five helicity interference blocks are added" |
| ME closure onshell vs onshell_v1 | ≥ O(10⁻⁶); median 4.66 × 10⁻¹⁰ (tt̄Z) | single-precision momenta | point by point | Sec. 5.1, Fig. 2 | "were found to agree to an accuracy of at least O(10−6 )" |
| helicity interference in ZZ at NLO | ≤ 2 % per bin | — | pp → ZZ → 4ℓ, ZZ rest frame, helicity basis, M_{e+μ+} and Δφ(e⁺e⁻) | Sec. 6.2 | "the helicity interference terms, which are responsible for at most 2% of the differential cross-section per bin for those two observables" |
| spin-correlation effect on SMEFT interference shape | up to 25 % | — | c_tG interference, Δφ(e⁺e⁻), `onshell` vs `none` | Sec. 6.4 | "of spin correlations modifies the distribution by up to 25%" |
| polarisation weights frame | `frame_id` bit mask, default partonic c.m. | — | unpolarised sample, extra weights | App. A.3 | "Since the polarisation fractions are not Lorentz invariant, the user has to pick a reference frame when using this option, by using frame_id" |
| semileptonic grouping | `@` groups; no fully leptonic or hadronic events | — | tt̄, density modes and `madspin_v1` | App. A.1 | "sample contains no fully leptonic and no fully hadronic event." |
| silent options | options outside their mode ignored | — | all modes | App. A.2 | "An option set outside its modes is usually accepted by the parser and then simply never read — with no warning." |
| FLMW NLO accuracy | not fully NLO | — | FLMW method | Sec. 2.2 | "One should note that this method is not fully NLO accurate for several reasons, namely it is based on LO decay matrix elements" |
| no NLO polarised generation in MG5_aMC | via MadSpin2 reweighting only | — | MG5_aMC v3.8 | Sec. 6.2 | "MADSPIN2 allows one to obtain such quantities via a reweighting mechanism" |
| off-shell polarisation sum | only T and L summed | — | massive off-shell vector bosons | Sec. 2, fn. 1 | "This fourth component is highly suppressed and therefore the code performs the sum only over the transverse and longitudinal polarisations." |
| SMEFT model and syntax | SMEFTsim topU3l MwScheme, NP=1 NP^2==1 | — | pp → tt̄, c_tG = 1 | Sec. 6.4 | "import model SMEFTsim_topU3l_MwScheme_UFO" |

## 2510.17730 — Automated computation of spin-density matrices and quantum observables for collider physics (2025; v2 2026)
- relevance: high; read: Sec. 2.3 (implementation), Sec. 3.1 (tt̄ validation), Sec. 3.4 (VV, qutrits), Sec. 4.2 (tW⁻ vs
  tt̄ with t̄ → b̄W⁻), App. A.5 (Fano coefficients for qubit/qutrit), App. B (manual), App. C (frame and phase conventions).

**What it is.** A tree-level MG5_aMC extension (planned for release in MG5_aMC 3.8.0) that computes, for each
unweighted event, the production matrix R_{h1h2} = (1/N) Σ M*_{h1} M_{h2} (sum over the helicities of all particles
not retained and over colours; N the initial-state spin/colour average), normalises ρ = R/Tr R and writes it to the LHE
record with metadata (frame, axes, helicity ordering, normalisation). Fortran routine `get_density` in `matrix.f`,
Python layer via f2py; companion library `Density_functions.py` (+ `lhe_parser.py`) computes purity, concurrence,
entanglement of formation, PPT, Fano coefficients, concurrence bounds for 3×3, D coefficients, magic, mana,
negativity, trace distance and fidelity. Qubit–qubit, qubit–qutrit and qutrit–qutrit, polarised or unpolarised
initial states. Parton level only (shower and detector do not affect ρ).

**Q1/Q2 Usage and frames.** Two modes. Standalone: `generate p p > a t t~`, `output standalone --density=4,5`,
`launch` (one phase-space point; no easy frame change). Reweighting mode: `reweight = density` in the launch menu,
options in `reweight_card.dat` (or `set ...`): `boost_choice ([PDG list], key, [indices])` (rest frame of the summed
momenta; `[-1]` = lab, default), `helicity_direction` (reference momentum for the helicity rotation; default none),
`particle_in_density_matrix` (mandatory; "for now" at most 2 particles), `order_helicities` (basis ordering; default
+1, then 0, then −1), `axis_referential` (initial-state particle used as θ reference; default `[-1]`),
`symmetrise_initial_state` (sum of θ and θ+π; default False). Examples given: e⁺e⁻ → W⁺W⁻ in the WW frame with W⁺ as
helicity reference; pp → tt̄W⁺ with (t, W⁺) in their c.m. frame and the top as reference. Boosts are rotation-free;
helicity basis {n̂, r̂, k̂} with k̂ the chosen particle's direction, r̂ = (ẑ − cos θ k̂)/sin θ, n̂ = r̂ × k̂. For ≥ 3 final-state
particles θ is convention-dependent; the paper uses the lab beam axis ẑ (differences "do not alter the overall
behaviour"). Spinors are HELAS helicity eigenstates; MG5_aMC phases differ from FeynCalc: qubit pair related by
U = diag(1, 1, −1, −1) in basis {|+−⟩, |++⟩, |−−⟩, |−+⟩}; qutrit pair needs extra −i phases (App. C.3). No
spin-density output for decays, no NLO, no SMEFT studies (all stated as future work).

**Validation.** gg → tt̄ concurrence vs analytic: bin-by-bin deviation below 1 % over most of phase space; element-by-
element ρ at one point (β = 0.827, 2θ/π = 0.414) after the phase transformation, residual real parts ε = −1.9 × 10⁻⁴
"two orders of magnitude smaller" than the imaginary parts; qq̄ → tt̄ concurrence below 1 %; magic below 0.5 %; pp → tt̄
compared to Fig. 5 of 2003.02280; polarised-gluon checks (g_R g_L vs g_R g_R); e⁺e⁻ → tt̄ against Maltoni et al.; φ → tt̄
(scalar–pseudoscalar mixing, CP-odd asymmetric C) and vector resonance; φ → ZZ 9×9 matrix with relative errors 10⁻¹²,
10⁻¹⁶, 10⁻¹³ at three masses; qq̄' → VV lower concurrence bound reproduces Fig. 11 of Aoude et al. (2023).

**Applications relevant to us.** q q̄' → tt̄W±: tops become polarised, C dense, purity higher; tW⁺ subsystem is
entangled everywhere (log negativity), strongest at threshold. pp → tW⁻ vs pp → tt̄ with t̄ → b̄W⁻: the (t, W⁻) qubit–qutrit
state where W⁻ comes from the antitop decay; log negativity differs by > 25 % in every bin of the threshold region.
*Reader remark (inference):* this shows the W from a top decay can enter `particle_in_density_matrix`, i.e. a
generator-level W spin state from top decay is obtainable, but the generation syntax for this case is not given.

**Q4 Pitfalls stated.** ρ components are convention-dependent (frame, spin basis, spinor phases) and "not a
Lorentz-invariant quantity"; only basis-independent QI quantities are convention-free. Ensemble averages: linear
quantities may be averaged event by event, nonlinear ones (entanglement) only after averaging ρ (weights |M|²_i incl.
PDFs, Jacobians, cuts). `helicity_direction` changes momentum components even at (φ, θ) = (0, 0).
For identical particles the selection must use a kinematic ranking. *Reader remark:* App. A.5 writes the qutrit
S_z as ½ diag(1, 0, −1) = ½(λ₃ + √3 λ₈); spin-1 S_z is normally diag(1, 0, −1); check the library before using its
qutrit ⟨S⟩ conventions.

**Q5 Truth reference.** Yes: event-by-event normalised ρ of up to two particles at LO in a user-chosen frame, in the
LHE file, plus averaged ρ printed. Directly usable as a generator-level reference for the tt̄ spin state and (by the
tW⁻ example) for a top–W pair; a single-W ρ would follow by partial trace (reader remark).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| tool scope | tree level, event-by-event ρ in LHE | — | MG5_aMC, unweighted events | Abstract, Sec. 2.3 | "In this work, we present the first automated and general-purpose tool for computing spin-density matrices for arbitrary scattering processes at the tree level." |
| particle limit | ≤ 2 particles in ρ | — | reweighting mode | App. B.2 | "for now the code only allows selecting up to 2 particles for this option" |
| frame handling | rotation-free boosts | — | user-selected frame | Sec. 2.3 | "therefore applies rotation-free boosts." |
| concurrence closure | < 1 % per bin | statistical | gg → tt̄, 13 TeV, 10⁶ events | Sec. 3.1 | "relative bin-by-bin deviation below 1% across most of the phase space" |
| ρ element closure | ε = −1.90673940 × 10⁻⁴ residual | — | gg → tt̄, β = 0.827, 2θ/π = 0.414 | Sec. 3.1 | "which is two orders of magnitude smaller than the imaginary part of each" |
| magic closure | < 0.5 % per bin | — | gg → tt̄ | Sec. 3.1 | "deviations below 0.5% in each bin across most of the phase space" |
| qutrit closure | relative error 10⁻¹² | — | φ → ZZ, M_φ = 1 TeV | Sec. 3.4 | "the relative error is of order 10−12" |
| tW⁻ vs tt̄(t̄→b̄W⁻) | log-negativity difference > 25 % | — | threshold region, cos θ ≈ 1 | Sec. 4.2 | "exceeding 25% in every bin" |
| frame dependence | ρ not Lorentz invariant | — | — | Sec. 2.3 | "density matrix is not a Lorentz-invariant quantity, care must be taken when comparing its components" |
| NLO | planned | — | — | Sec. 5 | "we plan to study the feasibility of constructing the production" |
| release | MG5_aMC 3.8.0 planned | — | — | App. B | "The new functionalities are planned to be released in version MG5aMC 3.8.0" |

## 2012.11343 — SMEFTsim 3.0: a practical guide (2020; v3 2021)
- relevance: high for SMEFT generation; read: Sec. 1.1 (notation, CP), Sec. 3.4 (top, topU3l flavour), Sec. 6
  (propagator corrections), Sec. 8 (MadGraph usage: cards, restrictions, interaction orders, widths), App. A.4 (top
  width), App. B (v3.0 changes), App. E (dim6top, SMEFTatNLO mapping), App. F (validation).

**What it is.** FeynRules model and 10 pre-exported UFOs (5 flavour assumptions × 2 EW input schemes) with all
dimension-6 Warsaw-basis operators (B- and L-violating ones omitted), tree level, unitary gauge, consistently
expanded to O(Λ⁻²). LO only: "does not support the NLO syntax". Not about polarisation or spin-density output.

**Q3 Models and flavour.** Flavour options: general, U35, MFV, top, topU3l. `top` and `topU3l` (new in 3.0) follow the
LHC Top WG recommendation (1802.07237): U(2)³ in the light quarks, third generation (Q, t, b) separate, CKM = 1;
leptons U(1)³_{l+e} (`top`) or U(3)² (`topU3l`, fewer parameters). Parameter counts: 260 (`top`) and 167 (`topU3l`)
independent parameters in classes 5–8. Input schemes: {α_em, m_Z, G_F} or {m_W, m_Z, G_F}; MwScheme recommended for
processes with W bosons (avoids SMEFT shifts of the W pole mass). Top-sector coefficients named e.g. ctWRe, ctWIm,
ctGRe, ctGIm, cbWRe, cbWIm, cHQ3 (= C_HQ^(3)), cHQ1, cHt, cHbq, cHtbRe, cHtbIm, and the two-heavy–two-light
four-quark set (cQj11, cQj18, cQj31, cQj38, cQu1, cQu8, cQd1, cQd8, ctj1, ctj8, ctu1, ctu8, ctd1, ctd8, ...).
**Real/imaginary convention:** since v3.0 all complex coefficients are given by real and imaginary parts (`...Re`,
`...Im`), not modulus and phase; CP violation is carried by the CP-odd bosonic coefficients and the imaginary parts of
non-Hermitian fermionic operators (classes 5, 6, 8d and O_Hud); CP-violating ones sit in block `SMEFTCPV` with
interaction order `NPcpv`. Covariant derivative with + sign; dim6top and SMEFTatNLO use the opposite sign, so e.g.
ctGRe = −ctG(dim6top), ctWRe = −ctW(dim6top), cbWRe = −cbW, while cHQ3 = cpQ3 and cHtbRe = cptb. dim6top ctZ maps to
−ctWRe c_w + ctBRe s_w. SMEFTatNLO (NLO QCD) has no CP-violating terms, U(2)_q×U(3)_d×U(2)_u, MwScheme only.

**Q3 Linear, quadratic and multiple insertions.** Orders: `NP` (all coefficients), `NPc[a]` per operator (new in 3.0),
`NPcpv`, `NPfv`, `NPprop`, `SMHLOOP`, all hierarchy 99. Recommended always `NP<=1` (one insertion per diagram).
`NP<=1 NP^2<=1` = SM + interference (complete O(Λ⁻²)); `NP==1` or `NP=1 NP^2==2` = quadratic only (incomplete,
O(Λ⁻⁴)); the interaction-order syntax table (Sec. 8.2.2) gives syntax isolating σ_α, σ_αα, σ_αβ (e.g. `NP<=1 NPc[a]^2==1` → σ_α plus cross terms). σ_SM and
σ_αα positive, σ_α and σ_αβ (α ≠ β) can be negative. **Top width:** δΓ_t linearised (App. A.4) depends on C_Hq^(3)_33,
Re C_uW_33, Re C_dW_33, Re C_Hud_33 and δm_W; option (a) `linearPropCorrections` with dummy fields t', W', Z', h' (order
`NPprop`, must be enabled in `coupling_order.py` and in the param card) or (b) widths set to `Auto` (recomputed for
every coefficient change, includes O(Λ⁻⁴) from 1→2 decays). Do not switch on (a) and (b) together. Decaying the W
gives no extra correction to δΓ_t at interference level (NWA), but O(Λ⁻⁴) contact terms (t̄b)(ν̄l), (t̄b)(d̄u) appear.
Restriction cards `massless` (all coefficients editable) and `SMlimit_massless`; a modified restriction with one
coefficient non-zero generates only that operator.

**Q4 Pitfalls stated.** Predictions beyond O(Λ⁻²) are incomplete; propagator corrections from different operators
cannot be disentangled by orders; `Auto` widths must be recomputed per point; SMHLOOP vertices only for on-shell Higgs
(use `SMHLOOP=0` otherwise); validation (permille agreement between UFOs, incl. dim6top and SMEFTatNLO) found
unexplained discrepancies with dim6top for cQbqu1T, cQbqu8T, cQtqd1T, cQtqd8T and their imaginary parts. Nothing on
reweighting, helicity, negative weights or polarisation.

**Q1, Q5.** Not answered (no polarisation or spin-density output).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| perturbative order | LO only | — | all UFOs | Sec. 8 | "does not support the NLO syntax." |
| EFT truncation | consistent to O(Λ⁻²) only | — | — | Sec. 8.2.2 | "implements the SMEFT Lagrangian consistently expanded only up to O(Λ−2 )." |
| interference-only syntax | `NP<=1 NP^2<=1` | — | MadGraph | Sec. 8.2.2 | "Complete results truncated at O(Λ−2 ) can be obtained with the syntax NP<=1 NPˆ2<=1," |
| one insertion per diagram | recommended | — | MadGraph | Sec. 8.2.2 | "to limit the number of EFT insertions to one per Feynman diagram." |
| input scheme for W processes | MwScheme | — | — | Sec. 8 | "is particularly recommended for processes involving W bosons" |
| complex coefficients | Re and Im parts | — | v3.0 | App. B | "All complex Wilson coefficients are expressed in terms of their real and imaginary parts, rather than absolute values and phases." |
| sign convention vs dim6top/SMEFTatNLO | opposite covariant-derivative sign | — | mapping tables | App. E.1 | "opposite sign conventions for the definition of covariant derivatives." |
| top width and W decay | no extra δΓ_t at interference level | — | NWA | App. A.4 | "Decaying the W in final state does not lead to any additional contribution to" |
| unresolved model discrepancy | cQbqu1T, cQbqu8T, cQtqd1T, cQtqd8T vs dim6top | — | validation | App. F | "and are currently not fully understood." |

## 2406.14620 — LHC EFT WG Note: SMEFT predictions, event reweighting, and simulation (2024)
- relevance: high for SMEFT reweighting; read: Sec. 2 (strategies), Sec. 3 (helicity-aware vs -ignorant), Sec. 4
  (best practices), Sec. 5 tt̄, tt̄Z (NLO and helicities), WZ, ZH, post-generation reweighting.

**What it is.** Comparison of three strategies for SMEFT predictions: direct simulation at a point, separate simulation
of SM, linear and quadratic terms (independent samples, uncorrelated statistics), and per-event reweighting to a
quadratic polynomial in the Wilson coefficients (needs K ≥ N = 1 + M + M(M+1)/2 base points with a full-rank Θ matrix;
coefficients for one event are fully correlated). Argues that because shower, hadronisation and detector response do
not depend on the coefficients, parton-level weight ratios |M(θ)|²/|M(SM)|² apply at detector level. Tools:
MG5_aMC (LO and NLO) with SMEFTsim (often topU3l), SMEFT@NLO for NLO, dim6top for post-generation reweighting.

**Q4 Helicity-summed vs helicity-fixed reweighting.** At LO MG5_aMC picks a helicity configuration per event with
probability |M_nom(h)|²/Σ|M_nom|². Helicity-aware: w_alt = w_nom |M_alt(h)|²/|M_nom(h)|²; helicity-ignorant: ratio of
helicity sums. Aware: correct per-helicity predictions but cannot populate helicity configurations absent or suppressed
at the reference point (large weights, lost statistics). Ignorant: avoids that, but only the helicity sum is correct.
Defaults in the tt̄ study: helicity-aware at LO, helicity-ignorant at NLO (only option at NLO). Colour assignment:
only colour-ignorant reweighting exists; mixed QCD/QED expansions are not reweighted order by order at NLO in MG5_aMC.
tt̄Z with c_tZ: SM-reference helicity-aware reweighting underestimates the quadratic term (Fig. 16: quadratic coefficient
≈ 0.078 helicity-aware vs ≈ 0.093 helicity-ignorant and ≈ 0.093 from the c_tZ = 5 sample, linear ≈ −0.003 for all three;
read from Fig. 16, approximate). WZ with c_W, c_W̃: from the SM reference helicity-aware fails for p_T(W), ignorant works
except the far tail; for a single helicity configuration only helicity-aware from a BSM reference point works. ZH: both
variants model p_T(Z), θ̂ and φ̂ for c_Hq^(3), c_HW, c_HW̃ (helicities defined in the laboratory frame for WZ/ZH).

**MadSpin pitfall (most relevant to us).** When reweighting a sample whose tops/Z were decayed with MadSpin, the decay
kinematics were sampled with the production-plus-decay to production ratio at the *reference* point and are not
recomputed: reweighting then gives "artificial trends" in Δφ(ℓℓ) of the Z decay. With MG5_aMC decay-chain syntax (weights
computed from the decay products) the reweighting is consistent. *Reader remark:* for SMEFT effects in top decay
(O_tW etc.) or in spin correlations, reweighting requires decay chains in the hard process (or MadSpin2's
interference-capable decay), not MadSpin v1 after production.

**Other practices.** Scale choice: CKKW-L dynamic scale makes closure tests consistent only up to scale variations;
fixed kinematic scales (H_T/2 used) avoid it. NLO SMEFT in MG5_aMC requires a QED-order restriction (no QED loops),
which can drop tree contributions; generate LO without the restriction to check. Add an extra parton (MLM matching),
check differential jet rates at non-SM points. Reweighting cannot scan far outside the reference phase space (like
masses beyond the width). Combining several reference samples reweighted to one point improves tails (tt̄, c_tG =
10 from SM + c_tG = 1, 3 samples, dim6top, post-generation). tt̄ study: SMEFTsim, ctGRe and ctGIm plus 14 four-quark
coefficients, reference point Pt1 far from SM, good agreement of quadratic fits with dedicated points. Linear and
quadratic terms cannot be separated at NLO in MG5_aMC v2 (possible in v3). Negative weights and unweighting truncation:
not discussed beyond "large event weights" and statistical fluctuations.

**Q1, Q5.** Not answered (no polarised resonances or spin density matrices; helicities only as reweighting labels).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| helicity-ignorant trade-off | only helicity sum correct | — | general | Sec. 2 | "In the latter case, only the sum of the SMEFT predictions over all helicity configurations is correct." |
| helicity-aware limitation | cannot populate SM-suppressed helicities | — | tt̄Z, c_tZ | Sec. 5 (tt̄Z helicities) | "it is impossible to use the helicity-aware method to reweight SM samples to reproduce this specific BSM scenario" |
| tt̄Z quadratic coefficient | ≈ 0.078 (aware, SM ref.) vs ≈ 0.093 (ignorant, SM ref.; aware, c_tZ = 5 ref.) | error bars in figure | LO, tt̄Z, c_tZ | Fig. 16 (figure-only) | figure-only, Fig. 16 |
| MadSpin and reweighting | decay ratio not recomputed | — | tt̄Z, c_tZ = 5 → SM | Sec. 5, Fig. 17 | "By default, Madspin does not recompute this ratio for reweighted events, introducing artificial biases" |
| defaults in tt̄ | LO aware, NLO ignorant | — | SMEFTsim tt̄ | Sec. 5 (tt̄) | "at LO, helicity-aware reweighting is employed, while NLO samples are reweighted with helicity-ignorant settings." |
| NLO QED restriction | required | — | MG5_aMC SMEFT NLO | Sec. 4 | "For this reason, restricting the QED coupling order of NLO QCD samples is required." |
| colour | only colour-ignorant implemented | — | MG5_aMC | Sec. 3 | "So far, only color-ignorant reweighting has been implemented" |
| WZ, single helicity | only aware + BSM reference works | — | c_W, c_W̃ = 1 | Sec. 5 (WZ) | "helicity-ignorant reweighting fails to model the pT spectra for individual helicity configurations irrespective of the reference point chosen in reweighting" |
| NLO linear/quadratic split | not in MG5_aMC v2, possible in v3 | — | tt̄Z NLO | Sec. 5 (tt̄Z NLO) | "This separation is possible in MADGRAPH5_AMC@NLO v3." |

## Cross-source observations
- **Same group, complementary tools.** 2510.17730 writes the event-by-event *production* ρ (≤ 2 particles, LO) to the
  LHE file; 2609.02794 (MadSpin2) uses the same density-matrix machinery to *decay* resonances and to split a sample into
  helicity blocks (diagonal and interference) with per-event weights. MadSpin2 cites 2510.17730 as "[41]" for the new
  MG5_aMC density-matrix feature. Both target MG5_aMC 3.8; both are tree level for the spin information; both say NLO
  spin information needs new NLO ingredients.
- **Frames.** 2510.17730: rotation-free boost to a user frame (`boost_choice`), helicity axis from a chosen momentum,
  θ reference = lab ẑ for ≥ 3 bodies. MadSpin2: `frame_id` bit mask over legs (rest frame of their sum), default partonic
  c.m.; the axis convention for `keep_weight_for_polarization_*` beyond the ZZ example (own flight direction) is not
  spelled out. 2406.14620's WZ/ZH helicities are defined in the laboratory frame. Same quantity (helicity fractions)
  thus comes in three different default frames.
- **tt̄ spin correlation as validation.** MadSpin2 recovers C_nn = 0.329 ± 0.005 at LO (as stated, C_nn = 9⟨cos cos⟩)
  vs 0.326 ± 0.002 NLO and 0.329 ± 0.020 CMS; 2510.17730 validates the tt̄ production ρ against analytic LO
  concurrence and magic to < 1 % and < 0.5 %. *Reader remark:* the sign relation C_nn = +9⟨cos θ_n^+ cos θ_n^−⟩ in
  2609.02794 differs from the usual C = −9⟨cos cos⟩ convention for dilepton spin analysers; check before using it.
- **SMEFT + spin.** MadSpin2 makes SMEFT interference-only (NP^2==1) samples decayable with spin correlations
  (SMEFTsim topU3l MwScheme; c_tG), which legacy MadSpin could not; 2406.14620 shows legacy MadSpin biases reweighted
  samples because its decay ratio is fixed at the reference point. Together: for SMEFT effects on decay angles, either
  use decay chains in MG5_aMC (and reweight on the full final state) or MadSpin2 with dedicated interference samples.
- **Real/imaginary conventions.** SMEFTsim: ctGRe, ctGIm etc. (Re/Im since v3.0; CP-odd in SMEFTCPV, order NPcpv);
  MadSpin2 relates Re/Im c_tG to chromomagnetic/chromoelectric d_V, d_A with factor √2 v m_t/Λ²; 2406.14620 uses ctGRe
  and ctGIm in tt̄. dim6top and SMEFTatNLO differ in sign for ctG, ctW, cbW (and SMEFTatNLO has no CP-odd terms).
- **Linear/quadratic.** SMEFTsim gives the order syntax; 2406.14620 gives the per-event quadratic polynomial and the
  separate-sample alternative; MadSpin2 handles the linear (interference) piece with spin correlations. None of the four
  treats dimension-8 consistency or SMEFT corrections to the top width inside MadSpin decays.

## Gaps
- **W spin state from top decay as generator truth.** No source states the syntax to place a W from `t > w+ b` into
  `particle_in_density_matrix` (2510.17730 shows the tW⁻ vs tt̄(t̄ → b̄W⁻) result but not the card), nor whether MadSpin2's
  polarisation weights apply to a W inside a nested chain or which `frame_id` gives the top rest frame for it. To be
  tested hands-on (see Q5 remarks).
- **Full ρ at NLO or after shower:** absent in all four; MadSpin2 NLO polarisation is by reweighting an NLO sample with
  LO decay matrix elements.
- **Negative weights, unweighting truncation:** not discussed for density/polarisation weights; 2406.14620 only notes
  large weights; MadSpin2 notes the `madspin`-mode maximum weight is occasionally exceeded.
- **Herwig 7 / Pythia 8 handling of the LHE spin information** (whether showers preserve decay spin correlations when
  the LHE carries density weights): not addressed.
- **Not in this reader's set** (scope items under E): MG5_aMC polarised legs (1912.01725, existing note), legacy MadSpin
  (1212.3460), Sherpa polarised (2310.14803, in the selection), POWHEG polarised VV, dim6top/SMEFTatNLO papers,
  vibegraph README. Candidates found (not read), via INSPIRE `inspire.py search`:
  - 2311.05220, *Polarised-boson pairs at the LHC with NLOPS accuracy* (query `t polarised boson pairs and t NLOPS`),
    for the POWHEG polarised VV gap;
  - 2008.11743, *Automated one-loop computations in the standard model effective field theory* (SMEFT@NLO; query
    `eprint 2008.11743`), for NLO SMEFT UFO conventions;
  - 2310.14803 (Sherpa polarised cross sections) is already in `selection.md`.
