# A2. W systems and post-decay states

Reader file for subtopic A2 of survey `vpol-iteration5` (scope: `scope.md`). Seven sources, all read in full text
(`literature/.cache/<id>/text.txt`, tables and equations from `src/`). Survey questions referred to as Q1 (single-W
density matrix beyond helicity fractions), Q2 (joint W+W- two-qutrit matrix), Q3 (t->Wb as carrier of entanglement),
Q4 (frames and phase-space requirements, frame dependence of bin-averaged states), Q5 (hadronic W decays).

## 1005.5382 — W polarisation beyond helicity fractions in top quark decays (2010)
- relevance: high (Q1); read: Sec. 2 (density matrix, Eqs. 4-7), Sec. 3 (transverse and normal fractions, Eqs. 10-18), Sec. 4 (A_FB^N), Sec. 6 (spin analysing powers), Sec. 8 (implications for ttbar spin correlations), appendix (polarisation vectors).

What was done: tree-level calculation (FORM, cross-checked with the Protos generator) of the spin density matrix for
the decay of a polarised top quark into a polarised W and a massive b, for the general dimension-six Wtb vertex
(V_L, V_R, g_L, g_R, complex). Frame and axes: top rest frame, W spin quantised along the W momentum q (helicity
basis, z axis along q); top spin direction s_t = (sin θ cos φ, sin θ sin φ, cos θ). The matrix M_ij (i,j = 0,±1) is
written in terms of eight dimensionless form factors A0, A1, B0, B1, C0, C1, D0, D1; M_{+-} = 0; the off-diagonal
elements M_{0±} carry C0, C1 (real parts) and D0, D1 (imaginary parts of products of couplings), with a phase e^{±iφ}
multiplying the top-polarisation-dependent piece. D0 and D1 vanish in the SM (pure new-physics, CP-violating). Beyond
the helicity fractions F_{±,0} the paper defines transverse (T) and normal (N) polarisation fractions: spin projections
on T = q × N (in the plane of q and s_t) and N = s_t × q. These need a polarised top (e.g. t-channel single top, axis
along the spectator jet); for an unpolarised top the T and N distributions are symmetric. Measured, in semileptonic
decays, from the charged-lepton angle in the W rest frame relative to the T or N axes defined in the top rest frame
(Eq. 14). Sum rules: F0^T = F0^N = (F+ + F-)/2 always; F+^N = F-^N for a real (CP-conserving) vertex. The normal
asymmetry A_FB^N = 0.64 P Im g_R is linear in Im g_R and vanishes in the SM. No measurement is reported: the paper
gives projected LHC fits (TopFit) and 3σ discovery limits. Sec. 8: the ttbar spin-correlation coefficients C and D
extracted from dilepton asymmetries depend on α_ℓ, which anomalous Wtb couplings can move.

Answers. Q1: yes, the full single-W 3×3 matrix for polarised top decay, eight form factors, helicity frame with T/N
axes; SM tree-level values for F^T and F^N quoted; no data. Q2: not addressed. Q3: not addressed (no entanglement
discussion); only the statement that ttbar spin correlations are read through decay products whose analysing power
depends on the Wtb vertex. Q4: T and N axes are meaningless unless the top is polarised; the azimuthal integration
around the W spin axis removes the off-diagonal terms (footnote 3), so the cos θ* fit of helicity fractions sees only
the diagonal. Q5: the spin analysing powers of up- and down-type quarks from W decay are listed (α_q̄′ = α_ℓ+), but the
W polarisation fractions are measured only with the charged lepton; the quark-ambiguity is not discussed.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| number of form factors of the polarised t→Wb density matrix | 8 (3 enter helicity fractions, 5 do not) | n/a | general complex Wtb vertex, tree level | Sec. 1, Eqs. 4-5 | "the density matrix for a polarised top quark decay is determined by eight form factors which are functions of the W tb couplings" |
| frame of the W spin | helicity basis, z along W momentum in top rest frame | n/a | | Sec. 2 | "For the W boson spin we use the helicity basis (see the appendix) choosing the positive z axis in the direction of its momentum in the top quark rest frame" |
| definition of T and N fractions | spin projections along two axes orthogonal to the W momentum | n/a | polarised top | Sec. 1, Eq. 10 | "These are the probabilities for having definite spin components along two directions (transverse and normal) orthogonal to the W momentum." |
| T axis | in the plane of W momentum and top spin | n/a | | Sec. 3 (i) | "orthogonal to the W momentum ~q and contained in the plane defined by it and the top quark spin direction" |
| N axis | perpendicular to that plane | n/a | | Sec. 3 (ii) | "perpendicular to the plane defined by the W momentum" |
| net normal polarisation | signals complex Wtb phases (CP violation) | n/a | | Sec. 1 | "unambiguously signals the presence of complex phases in the W tb vertex because it is directly proportional to the imaginary part of products of W tb couplings" |
| SM helicity fractions, tree level | F- = 0.2971, F0 = 0.7025, F+ = 0.000359 | none quoted | mt = 175, MW = 80.4, mb = 4.8 GeV | Sec. 3 | "At the tree level, F− = 0.2971, F0 = 0.7025, F+ = 0.000359 in the SM for mt = 175 GeV, MW = 80.4 GeV, mb = 4.8 GeV" |
| SM helicity fractions, NNLO QCD (cited from Czarnecki et al.) | F- = 0.311, F0 = 0.687, F+ = 0.0017 | none quoted | mt = 172.8 GeV | Sec. 3 | "At NNLO in QCD, F− = 0.311, F0 = 0.687, F+ = 0.0017 [41]" |
| SM transverse and normal fractions, tree level | F-^T = 0.1718, F0^T = 0.1487, F+^T = 0.6794; F-^N = 0.4256, F0^N = 0.1487, F+^N = 0.4256 | none quoted | same inputs as tree-level F_i | Sec. 3 | "Their tree-level values in the SM are F−T = 0.1718, F0T = 0.1487, F+T = 0.6794, and F−N = 0.4256, F0N = 0.1487, F+N = 0.4256." |
| normal FB asymmetry | A_FB^N = 0.64 P Im g_R | coefficient verified with Protos | small g_R, V_L = 1, V_R = g_L = 0; P = top polarisation | Eq. 21 | "\afbN = 0.64 \, P \, \IM \gr \,." |
| CP-violating condition | net normal polarisation only if CP violated in decay | n/a | | Sec. 3 | "can only be produced if CP is violated in the t → W b decay" |
| azimuthal integration | off-diagonal W→ℓν terms vanish | n/a | any spin basis | footnote 3 | "the off-diagonal terms in the W → ℓν density matrix vanish when integrated on the azimuthal angle with respect to the W spin quantisation axis" |
| unpolarised top | T and N distributions symmetric | n/a | P = 0 | Sec. 3 | "For an unpolarised top quark (P = 0) the resulting distributions are symmetric" |
| SM spin analysing powers, one loop (cited) | α_ℓ+ = 0.998, α_q̄′ = 0.93, α_ν = −0.33, α_q = −0.31, α_b = −α_W+ = −0.39 | none quoted | | Sec. 6 | "One-loop corrections slightly modify these values to αℓ+ = 0.998, αq̄′ = 0.93, αν = −0.33, αq = −0.31, αb = −αW + = −0.39" |
| ttbar spin correlation (cited, Bernreuther et al.) | C = 0.326 ± 0.012, D = −0.237 ± 0.07 (one loop); tree C ≃ 0.314, D ≃ −0.212 | as quoted | helicity basis (C), opening angle (D) | Sec. 8 | "At the tree level C ≃ 0.314, D ≃ −0.212 while at one loop C = 0.326 ± 0.012, D = −0.237 ± 0.07 [50]." |

Relation to the other sources: the same single-W off-diagonal structure is rewritten by the same author in terms of
four helicity amplitudes a_{λ1λ2} in 2402.14725 (which cites ATLAS asymmetries equivalent to the azimuthal ones). The
T/N axes are defined relative to the parent top spin, the analogue of the 'W direction relative to the quantisation
axis' cuts used in 2307.06991 and 2401.10988.

## 2402.14725 — Full quantum tomography of top quark decays (2024)
- relevance: high (Q1, Q3); read: Sec. 2 (canonical amplitudes, Eqs. 2-6), Sec. 3 (density operators, negativity), Sec. 4 (parameter determination), Sec. 5 (sensitivity, Table 1).

What was done: the decay t→Wb is described by a 54-dimensional density operator over orbital angular momentum L and
the W and b spins (ρ_LWb), built from 'canonical' amplitudes (fixed quantisation axis ẑ in the top rest frame for all
particles) expressed through four reduced helicity amplitudes a_{1,1/2}, a_{0,1/2}, a_{0,-1/2}, a_{-1,-1/2} (Jacob-Wick
form). Partial traces give ρ_LW, ρ_Lb, ρ_Wb. Entanglement is quantified by the negativity of the partial transpose
(Peres-Horodecki). The a_{λ1λ2} are measured in t-channel single top from: top polarisation P1-3 (charged-lepton FB
asymmetries), W helicity fractions (cos θ* fit), a central-edge asymmetry A_FB,EC^{z,z′} (not yet measured), and four
azimuthal asymmetries in φ* (charged lepton in the W rest frame, axes x′, y′, z′ with z′ along the W momentum).
Parton-level MadGraph pp→tb̄j sample, 50000 events per pseudo-experiment (ATLAS Run 2 single-top selection), systematic
uncertainties taken from published ATLAS and CMS measurements and added in quadrature (correlations neglected).

Answers. Q1: yes, in amplitude language: the full W (and b) spin state from a polarised top, including the phases
between like-λ2 amplitudes, determined from azimuthal asymmetries; SM amplitudes quoted; one relative phase (between
b-helicity ±1/2 amplitudes) is unmeasurable without b polarisation. Q2: not addressed. Q3: entanglement inside a single
top decay: L-W and L-b large, W-b negligible (zero for massless b); genuine tripartite entanglement; claimed measurable
(above 5σ except L-b at 3.2σ with systematics); nothing measured. Q4: helicity amplitudes are angle-independent, and
ρ_Wb is the state integrated over the whole decay phase space; projections on momentum eigenstates are the stated
obstacle to L tomography. Q5: leptonic W only (charged lepton as analyser); hadronic decays not discussed.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| object | 54-dim LWb density operator | n/a | t→Wb, any spin state of t | abstract | "the orbital angular momentum (L) and the spins of W and b are intertwined into a 54-dimensional LW b density operator" |
| why L needs this method | momentum measurement projects onto diagonal states | n/a | | Sec. 1 | "momenta measurement prevents full direct access to its density operator ρL" |
| negativities, polarised top (S3 = 1/2) | N(ρ_LW) = 0.615, N(ρ_Lb) = 0.396, N(ρ_Wb) = 0.010 | none (SM theory) | SM, mt = 172.5 GeV | Sec. 3 | "N (ρLW ) = 0.615, N (ρLb ) = 0.396, N (ρW b ) = 0.010, i.e. all the pairs of subsystems are entangled when tracing on the remaining one" |
| negativities, unpolarised top | N(ρ_LW) = 0.432, N(ρ_Lb) = 0.353, N(ρ_Wb) = 0 | none | SM | Sec. 3 | "For unpolarised top quarks we have N (ρLW ) = 0.432, N (ρLb ) = 0.353, N (ρW b ) = 0." |
| W-b entanglement | zero or nearly zero; separable for mb = 0 | n/a | | Sec. 3 | "The W -b entanglement, which is zero or nearly zero in all situations, is ignored from now on." |
| ρ_Wb interpretation | W-b spins integrated over full decay phase space | n/a | | Sec. 3 | "this operator describes the W b spin degrees of freedom integrated over all top quark decay phase space" |
| projected N(ρ_LW) | 0.512 ± 0.015 (stat) +0.054 −0.057 (syst) | stat from 20000 pseudo-experiments; syst from published ATLAS/CMS precisions, uncorrelated | pp→tb̄j, 50000 events, P3 = 0.845 | Eq. after Table 1 | "N(\rho_{LW}) & = & 0.512 \pm 0.015\;\text{(stat)}~^{+0.054}_{-0.057}\;\text{(syst)}" |
| projected N(ρ_Lb) | 0.356 ± 0.014 (stat) +0.008 −0.11 (syst) | as above | as above | same | "N(\rho_{Lb}) & = & 0.356 \pm 0.014\;\text{(stat)}~^{+0.008}_{-0.11}\;\text{(syst)}" |
| projected tripartite N(ρ_W[Lb]) | 0.701 ± 0.006 (stat) +0.095 −0.038 (syst) | as above | as above | same | "N(\rho_{W[Lb]}) & = & 0.701 \pm 0.006\;\text{(stat)}~^{+0.095}_{-0.038}\;\text{(syst)}" |
| significance claim | well above 5σ for L-W, 3.2σ for L-b | stat + syst | Run 2 single top | abstract | "the significance is well above 5σ from the separability hypothesis for L-W entanglement, and 3.2σ for L-b" |
| top polarisation in sample | P3 = 0.845 (spectator axis), P1 = 0.035, P2 = 0 | | MadGraph LO, NNPDF 3.1 | Sec. 5 | "The resulting top quark polarisation is P3 = 0.845 in the spectator jet axis" |
| status | no measurement; would be first L-spin entanglement in HEP | n/a | | abstract | "These would be the first entanglement measurements between orbital and spin angular momenta in high-energy physics." |

Relation to the other sources: generalises the single-W density matrix of 1005.5382 (same author, amplitude rather
than form-factor parametrisation); the canonical-amplitude technique is the one behind the tW post-decay operators of
2401.10988. Its W-b result (no entanglement for massless b) is the decay-level statement that lets tt̄ spin coherence
pass to tW in 2307.06991 and 2401.10988.

## 2307.06991 — Post-decay quantum entanglement in top pair production (2023)
- relevance: high (Q2, Q3, Q4); read: Sec. 1 (mechanism, Eqs. 1-3), Sec. 2 (irreducible-tensor parametrisation, decay matrices, Eqs. 8-19), Sec. 3 (samples, bases), Sec. 4 (pseudo-experiment method, results), Table 1, appendix A.

What was done: entanglement between the top quark and the W- from the t̄ decay (qubit-qutrit, 2×3) and between
W+ and W- (qutrit-qutrit) in dilepton tt̄ at 13 TeV, parton level, LO MadGraph, true top and W momenta, flat
efficiency 0.12, bulk 10% systematic on the indicator. Mechanism: near threshold tt̄ is nearly a spin singlet; with the
W- direction p_W in the t̄ rest frame close to the quantisation axis, the left-handed coupling fixes the b̄ helicity, so
the t̄ spin maps one-to-one onto the W- spin and the tt̄ coherence survives the trace over b̄. Parametrisation: top by
rank-1 irreducible tensors t^1_m (Pauli-based), W by rank-1 and rank-2 tensors T^L_M (spin-1 operators); the tW state is
1⊗1 + a_m t_m⊗1 + A_LM 1⊗T^L_M + C_mLM t_m⊗T^L_M (Eq. 8); the W+W- state uses A^1_LM, A^2_LM and C_{L1M1L2M2}, as
in the H→VV literature. Coefficients are extracted from the spherical-harmonic expansion of the lepton angular
distributions (ℓ+ in the top rest frame, ℓ- in the W- rest frame) by kernel integration. Indicator: lowest eigenvalue λ1
of the partial transpose ρ^T2 (sufficient for entanglement; for 2×3 also necessary). The bias of a negative λ1 from
statistical fluctuations is calibrated with a 'calibration region' (p_W very close to the axis, where the lowest
eigenvalue of ρ itself is near zero) and the significance is E = |λ1^e − λ1^s| / σ1, σ1 = stat ⊕ 10%. Bases: beamline
(fixed) and helicity (k, r, n).

Answers. Q2: W+W- from tt̄ computed with an irreducible-tensor parametrisation, reconstructed from both charged-lepton
angles in the W rest frames; Peres-Horodecki (sufficient only for 3×3) as criterion; 4.0σ expected near threshold with
Run 2 + 250 fb⁻¹ Run 3. No concurrence or CGLMP used here. Q3: yes, t-W entanglement after the t̄ decay computed in
the beamline and helicity bases, claimed measurable (7σ threshold Run 2; 5σ boosted Run 2 + Run 3); no measurement; the
paper states that the decay is not a measurement. Q4: the essential requirement is a cut on the angle θ_W between the
W momentum in its parent-top rest frame and the quantisation axis (otherwise coherence is lost); m_tt̄ and β or
cos θ_t cuts select an entangled tt̄ state; beamline and helicity bases are equivalent at threshold because the singlet
is rotationally invariant; dropping the θ_W cut does not always give a separable state. Q5: hadronic decays are not
used (dilepton only).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| decoherence mechanism | t-W coherence lost after integrating t̄ decay phase space and summing b̄ spins | n/a | | Sec. 1 | "the coherence between the t and W − spins is lost upon integration" ... "over the t̄ decay phase space and sum over b̄ polarisations" |
| decay is not a measurement | statement | n/a | | Sec. 1 | "the decay of a particle is not a measurement in the quantummechanical sense" |
| parametrisation | irreducible tensor operators | n/a | | Sec. 2 | "We parameterise the top quark and W boson density matrices using irreducible tensor operators." |
| meaning of coefficients | a_m top polarisation, A_LM W polarisation, C_mLM spin correlations | n/a | | Sec. 2 | "The constants am and ALM are the top and W boson polarisations, respectively, and CmLM are their spin correlations." |
| PH criterion scope | necessary and sufficient for 2×2 and 2×3 | n/a | | Sec. 2 | "The Peres-Horodecki criterion is also a sufficient condition when the dimensions of the Hilbert spaces are dim HA = dim HB = 2, or dim HA = 2, dim HB = 3." |
| PH for WW | not necessary for 3×3 | n/a | | Sec. 5 | "since the Peres-Horodecki condition is sufficient but not necessary for dimHA = dimHB = 3" |
| tW state with cos θ_W ≥ 0.9 | principal eigenvector 0.818, −0.574 components, eigenvalue 0.79 | numerical | gg→tt̄, m_tt ≤ 370 GeV, beamline basis | Sec. 3 | "with eigenvalue 0.79, in full agreement with Eq. (2)." |
| tW⁻ threshold λ1 | −0.092 ± 0.009 (cos θ_W ≥ 0.3); −0.125 ± 0.016 (cos θ_W ≥ 0.8) | stat (10⁴ pseudo-experiments) | m_tt̄ ≤ 390 GeV, β ≤ 0.9, beamline basis, 139 fb⁻¹, N = 30140 | Sec. 4.1 | "for cos θW ≥ 0.3 we obtain λe1 = −0.092±0.009" |
| tW⁻ threshold significance | 7.0σ (10% syst), 9.8σ stat only | | as above | Table 1 | "we find E = 7.0, namely a significance of 7 standard deviations" |
| tW⁻ boosted region | m_tt̄ ≥ 800 GeV, abs(cos θ_t) ≤ 0.6, cos θ_W ≤ −0.3, helicity basis | n/a | W momentum opposite to k̂ | Eq. 32 | "Here we take $\vec p_W$ and the top quark momentum $\hat k$ in opposite hemispheres" |
| tW⁻ boosted λ1 and significance | λ1 = −0.108 ± 0.016; 5.0σ (10% syst), 6.1σ stat only | stat | 139 + 250 fb⁻¹, N = 9800 | Sec. 4.2, Table 1 | "λe1 = −0.108 ± 0.016" |
| W+W- region | m_tt̄ ≤ 390 GeV, β ≤ 0.9, cos θ_W+ ≥ 0.3, cos θ_W- ≤ −0.3, helicity basis | n/a | W momenta roughly along parent top momenta | Eq. 33 | "m_{t \bar t} \leq 390~\text{GeV} \,,\quad \beta \leq 0.9 \,,\quad \cos \theta_{W^+} \geq 0.3 \,,\quad \cos \theta_{W^-} \leq -0.3\," |
| W+W- λ1 and significance | λ1 = −0.0059 ± 0.004; 4.0σ (10% syst), 4.5σ stat only | stat | 139 + 250 fb⁻¹, N = 29900 | Sec. 4.3, Table 1 | "From the pseudo-experiments we find λe1 = −0.0059 ± 0.004. The expected significance for the entanglement measurement is 4.0σ." |
| W+W- weaker than tW | coherence partly lost with W+ in place of top | n/a | | Sec. 4.3 | "because the coherence is partially lost when considering the W + boson instead of the top quark" |
| Table 1 row (WW) | 4.0σ / 4.5σ | | | Table 1 | "$W^+W^-$ threshold & 139 fb$^{-1}$ + 250 fb$^{-1}$ & $4.0\sigma$ & $4.5\sigma$" |
| key requirement | restrict the W direction in the parent-top rest frame | n/a | | Sec. 5 | "The key to measure entanglement involving top (anti-)quark decay products is to restrict the angle between the W momentum in the parent top rest frame, thereby avoiding the decoherence caused by the sum over the unmeasured b quark polarisations." |
| basis equivalence at threshold | beamline ≡ helicity | n/a | singlet-dominated state | Sec. 4.1 | "The reason for these bases being equivalent is that the spin-singlet state is rotationally invariant" |
| sign-flipped helicity basis | small a1, A11 at percent level, little effect on λ1 | n/a | boosted | Sec. 3 | "With this sign flip, small values appear for a1 and A11 , at the percent level, which have little effect in the value of the entanglement indicator λ1 ." |
| no-cut state | not necessarily separable | n/a | | Sec. 4 | "On the other hand, dropping the constraint on cos θW does not always result in a separable state." |
| efficiency assumption | 0.12 flat | n/a | from fast-simulation study (Severi et al.) | Sec. 3 | "We include an efficiency factor of 0.12" |

Note: the caption of Fig. 3 calls the W+W- region 'boosted' although Eq. 33 and the text define it near threshold.

Relation to the other sources: 2401.10988 recomputes the same tW⁻ states semi-analytically and shows that the amount
of entanglement does not depend on which direction of the W- momentum is selected, only on the width of the selected
region. The irreducible-tensor W+W- parametrisation is equivalent (by a change of basis) to the Gell-Mann
parametrisation of 2302.00683. Unlike 2302.00683, the criterion is PH (λ1 of ρ^T2), not a concurrence bound or CGLMP.

## 2401.10988 — A closer look at post-decay tt̄ entanglement (2024)
- relevance: high (Q3, Q4); read: Sec. 2 (post-decay density operators), Sec. 3 (polarised decay amplitudes), Sec. 4 (entanglement vs W analysing power), Sec. 5 (LHC, Tables 1-2), Sec. 6 (e+e-), appendix A (MC comparison).

What was done: post-decay density operator formalism (from Aguilar-Saavedra and Casas, 2401.06854): the state of
(t, b̄W-) after the t̄ decay is M ρ M† projected on fixed decay momenta (or integrated over a region S), followed by
the trace over b̄. Decay amplitudes in a fixed (canonical) frame, expanded in spherical harmonics up to l = 2. Measures:
negativity N and logarithmic negativity E_N. Toy states and LHC states (tt̄ density operator from MC, threshold
m_tt̄ ≤ 390 GeV in the beamline basis; boosted m_tt̄ ≥ 800 GeV, abs(cos θ_t) ≤ 0.6 in the helicity basis), and
polarised e+e- at 0.5 and 1 TeV. Appendix A: agreement with a direct MC (6.9 million gg→tt̄ events) including finite
widths.

Answers. Q2: not addressed (tW only). Q3: yes; tW⁻ entanglement computed for each W- direction and for half-space and
full integrations, basis S3 eigenstates of the chosen frame; measurable at LHC per 2307.06991; at e+e- the tW
negativity can exceed the tt̄ one, but needs ~100 ab⁻¹. The paper states that post-decay entanglement tests have not
been performed. The size of the inherited entanglement is tied to the small W spin analysing power (κ_W = 0.39). Q4:
key statement on bin averaging: the entanglement is the same for every W direction, but averaging over a region lowers
it (half-space p3 > 0: N = 0.07 vs N = 0.13 for p ∥ ẑ at threshold) and the full integration over the t̄ decay leaves t
and W- separable. For a cone of fixed radius the entanglement is independent of the cone axis, so disjoint cones can be
combined. Q5: not addressed (leptonic analysers implied).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| status of post-decay tests | not yet performed | n/a | | Sec. 1 | "type of tests not yet performed: those that involve quantum entanglement and particle decay" |
| role of W analysing power | low κ_W keeps entanglement | n/a | SM tree κ_W = 0.39 | Sec. 4 | "Its relatively small value, κW = 0.39 at the tree level" |
| toy: MW = 5 GeV (κ_W = 0.997) | N = 0.040, E_N = 0.113 (vs tt̄ N = 0.5) | n/a | maximally entangled tt̄ toy | Sec. 4 | "N = 0.040 , EN = 0.113" |
| tt̄ state near threshold | N = 0.15, E_N = 0.37; singlet eigenvalue 0.65 | n/a | m_tt̄ ≤ 390 GeV, β cut, beamline basis | Sec. 5.1 | "The entanglement measures are N = 0.15, EN = 0.37." |
| tW⁻ threshold, p ∥ ẑ | λmax = 0.65, N = 0.13, E_N = 0.34 | n/a | same | Table 1 | "$0.85 \UZ - 0.53 \DU$ & 0.65 & 0.13 & 0.34" |
| tW⁻ threshold, half space p3 > 0 | λmax = 0.44, N = 0.07, E_N = 0.19 | n/a | same | Table 1 | "$p_3 > 0$ & $0.67 \UZ - 0.75 \DU$ & 0.44 & 0.07 & 0.19" |
| tt̄ state boosted | N = 0.17, E_N = 0.42 | n/a | m_tt̄ ≥ 800 GeV, abs(cos θ_t) ≤ 0.6, helicity basis | Sec. 5.2 | "The entanglement measures are N = 0.17, EN = 0.42." |
| tW⁻ boosted, p ∥ ẑ and p3 > 0 | N = 0.15 and 0.08 | n/a | same | Table 2 | "$p_3 > 0$ & $0.75 \UU + 0.67 \DZ$ & 0.45 & 0.08 & 0.22" |
| direction independence | N, E_N identical for every W direction | n/a | threshold | Sec. 5.1 | "are the same for every direction of" |
| averaging reduces entanglement | integration over a region lowers N | n/a | | Sec. 5.1 | "integrating over a region as in (4) reduces the entanglement" |
| full integration | t and W- separable | n/a | full t̄ decay phase space | Sec. 5.1 | "When integrating over the full phase space for t̄ decay, it is found that t and W − are no longer entangled." |
| cone orientation | same entanglement for any cone axis at fixed radius | n/a | | Sec. 5.1 | "for fixed cone radius the entanglement is the same for any orientation of this cone" |
| why entanglement survives | coupling chirality and small mb | n/a | | Sec. 7 | "the chirality of the tbW coupling and smallness of the bottom quark mass allow the entanglement to be maintained when the" |
| normalisation caveat | N not comparable between 2×2 and 2×3 in general | n/a | | Sec. 6 | "In general, the normalisation of the negativity N is not the same for a qubit-qubit and qubitqutrit system." |
| e+e- statistical reach | 1 TeV e_R+e_L-, cos θ ≤ −0.9: N(ρ_tW) = 0.310 ± 0.010 (20000 events, abs(cos θ_t) ≤ 0.2) | stat, 1000 pseudo-experiments | | Table 6 | "20000 & $0.310 \pm 0.010$ & $0.164 \pm 0.011$" |
| e+e- luminosity needed | order 100 ab⁻¹ | | | Sec. 6 | "requires a luminosity of the order of 100 ab−1" |
| MC cross-check | excellent agreement | | gg→tt̄, m_tt̄ ≤ 370 GeV | App. A | "Overall, we find excellent agreement between the semi-analytical and numerical computations in all cases." |

Relation to the other sources: semi-analytical companion of 2307.06991; the near-threshold tW⁻ eigenvector for p ∥ ẑ
(0.844, −0.537 in Table 7) matches the 0.818, −0.574 obtained in 2307.06991 with a cos θ_W ≥ 0.9 cut. Explains the
θ_W requirement of 2307.06991 as a bin-averaging effect.

## 2302.00683 — Bell inequalities and quantum entanglement in weak gauge boson production at the LHC and future colliders (2023)
- relevance: high (Q2); read: Sec. 2 (concurrence bound, CGLMP, Gell-Mann density matrices, reconstruction from lepton angles, uncertainty model), Sec. 3 (H→WW*, ZZ*), Sec. 4.1 (pp→WW), Sec. 4.4 (lepton colliders), Summary.

What was done: analytic tree-level two-qutrit polarisation density matrices for H→VV* (off-shell boson as on-shell
with reduced mass fM_V), qq̄→W+W-, ZZ, WZ at the LHC (PDF-weighted), and ℓ+ℓ-→WW, ZZ. Frame: diboson CM frame,
right-handed basis {n, r, k} with k along the W+ (V1) momentum, r in the scattering plane, n normal; helicity states
built from these with boosts (covariant projectors). Parametrisation: ρ = 1/9 1⊗1 + f_a T^a⊗1 + g_a 1⊗T^a + h_ab T^a⊗T^b
(Gell-Mann matrices). Reconstruction: f_a, g_a, h_ab from the doubly differential lepton angular distribution with
orthogonal functions p^n_± (Wigner Q-symbol duals), following Ashby-Pickering et al. Entanglement witness: lower bound
C2 on the squared concurrence (C2 ≤ 4/3); Bell test: CGLMP I3 ≤ 2, maximised over local unitaries point by point. H→VV*
is pure; entropy of entanglement given. Sensitivity: pseudo-experiments with lepton efficiency 70%, and for W final
states a 30% systematic on neutrino-momentum reconstruction (semileptonic decays with the s-jet, c-tagged partner, as
hadronic analyser, 40% efficiency). No full simulation, backgrounds neglected (except an illustrative admixture).

Answers. Q2: yes: Gell-Mann parametrisation, reconstruction formulae, C2 lower bound and CGLMP; H→WW*: run 2
significance for I3 > 2 of 1 (WW*) and 1.3 (ZZ*), HL 1 and 5.6; pp→WW: I3 > 2 only for large m_WW and central Θ,
significance 0.8 (run 2, 30% syst), 6 if the systematic is 0.1; WW at FCC-ee and muon collider: 2. No LEP data. Q3: not
addressed. Q4: all coefficients are functions of (m_VV, Θ) in the CM frame; the Bell operator must be optimised for
each phase-space point; I3 > 2 only in a corner (cos Θ near 0, high m_WW); the WW state at m_WW = 900 GeV, cos Θ = 0
is a mixture. No explicit statement about frame dependence of bin averages. Q5: hadronic W decays are used through
the s-quark jet identified by c-tagging the other jet, treated as carrying the full lepton-like analysing power.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| hadronic polarimetry assumption | leptons or down-type-quark jets | n/a | | Sec. 1 | "Massive gauge bosons act as their own polarimeters and their spin polarizations can be reconstructed from the angular distribution of the final leptons or jets (when generated by down-type quarks)." |
| concurrence approximations | only upper bounds unless analytic | n/a | qutrits | Sec. 2.1.1 | "only holds as an upper bound and thus cannot serve to reliably distinguish between entangled and separable states" |
| optimisation of CGLMP | per phase-space point | n/a | | Sec. 2.1.2 | "this optimization procedure is to be performed independently for each point in phase space" |
| s-jet as W analyser | c-tagging of companion jet, 40% efficiency | n/a | semileptonic WW | Sec. 3 | "identified via the c-tagging of the companion jet" |
| H→WW*, ZZ* significance, run 2 | 1 (WW*), 1.3 (ZZ*) | stat + 0.3 syst (WW) | 140 fb⁻¹, 1000 pseudo-experiments | Sec. 3.1 | "the significance for rejecting the null hypothesis I3 ≤ 2 is 1 for" ... "the W W ∗ case and 1.3 for the ZZ ∗ case" |
| H→ZZ*, HL-LHC | 5.6 | | 3 ab⁻¹ | Sec. 3.1 | "while it reaches 5.6 for the ZZ ∗ case" |
| pp→WW region with I3 > 2 | high m_WW, central Θ (hatched bin m_WW > 500 GeV, cos Θ < 0.25) | n/a | 13 TeV | abstract, Table 3 caption | "the CGLMP inequality is violated only in the W W and ZZ channels for invariant masses above 900 GeV and scattering angles close to π/2 in the center of mass frame" |
| pp→WW I3 map | ≈ 2.1 at most inside the hatched bin (read from Fig. 11, approximate); C2 ≈ 0.6 at most (read from Fig. 11, approximate) | | m_WW ≤ 900 GeV plotted | Fig. 11 | figure-only |
| pp→WW significance | 0.8 (run 2 and HL, 30% syst); 6 with 0.1 syst | | 288 (run 2), 6145 (HL) events | Sec. 4.1 | "run2 yields a significance of 0.8 for rejecting the null hypothesis" |
| pp→WW with 0.1 syst | 6 | | run 2 | Sec. 4.1 | "In the latter case, the significance grows and reaches the value 6." |
| WW state at 900 GeV, cos Θ = 0 | mixture with weights 0.72, 0.18, 0.07, 0.02 | O(10⁻³) terms dropped | | Sec. 4.1 | "with decreasing weights: α ≃ 0.72, β ≃ 0.18, γ ≃ 0.07 and δ ≃ 0.02" |
| WW at future lepton colliders | significance 2 (muon collider 1 TeV, FCC 364 GeV) | | 1 ab⁻¹ and 1.5 ab⁻¹ | Sec. 4.4 | "both the future muon collider and the FCC can provide a significance equal to 2" |
| W reconstruction systematic | 30% benchmark | | | Sec. 2.4 | "We take for this uncertainty a conservative benchmark value of 30%" |
| conclusion on WW | neutrino reconstruction limits WW | | | Summary | "makes it very hard to reach a satisfactory significance in this channel" |

Note: the Summary states a significance of 6 for ZZ at HL-LHC while Sec. 3.1 gives 5.6; the abstract's '900 GeV'
differs from the 500 GeV lower edge of the hatched bin used for the event count.

Relation to the other sources: same two-qutrit object as the W+W- part of 2307.06991, but different parametrisation
(Gell-Mann vs irreducible tensors), different criteria (C2 and CGLMP vs PH eigenvalue), different production (H and
qq̄ vs tt̄). The only source in this set that uses hadronic W decays for a joint WW state.

## hep-ex_0501036 — L3: Study of spin and decay-plane correlations of W bosons in the e+e- → W+W- process at LEP (2003/2005)
- relevance: medium-high (Q2 measured LEP WW correlations; Q5 hadronic W); read: Sec. 1 (method), Sec. 4 (spin correlations, Tables 3-4), Sec. 5 (decay planes), Table 2.

What was done: 629.3 pb⁻¹ at √s = 189-209 GeV. Spin correlations in ℓνqq̄ (1861 events): the hadronic W's helicity is
'tagged' with the folded decay angle abs(cos θ_q*) (thrust axis in the W rest frame), < 0.33 depleted and > 0.66
enriched in helicity ±1; the leptonic W's helicity fractions f-, f+, f0 are fitted from cos θ_ℓ* in each subsample, in
two production-angle bins (forward 0.3 < cos Θ_W- < 0.9 enriched in (−1,+1); backward −0.9 < cos Θ_W- < −0.3
enriched in (0,0)). A difference between subsamples signals spin correlation. Decay-plane correlations: fit of
1 + D cos 2Δφ to the angle between the two W decay planes in the WW rest frame, in ℓνqq̄ and qq̄qq̄ (4919 events).
Corrections for efficiency, migration and ISR from MC; SM from KORALW.

Answers. Q2: measures a projection of the joint W+W- helicity state (helicity-fraction differences conditional on the
partner's helicity class, and the azimuthal decay-plane coefficient D), not the density matrix; no entanglement
language. Precision: helicity-fraction differences ±0.1-0.4; D ± 0.021 (stat) ± 0.012 (syst). Spin correlations
'observed' at 1.2% CL for no correlation. Q3: not addressed. Q4: binning in the W- production angle is used to enrich
helicity combinations; the decay-plane angle is defined in the WW rest frame. Q5: the hadronic W is used only via
abs(cos θ_q*), which accesses f± = f+ + f- and f0 but not f+ − f-; for decay planes the jet directions (no charge) suffice.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| method | tag hadronic W helicity, measure leptonic W helicity | n/a | ℓνqq̄ | Sec. 1 | "by tagging the helicity of the W boson which decays into hadrons and measuring the helicity of the W boson which decays into leptons" |
| hadronic analyser | folded polar angle | n/a | | Sec. 1, Eq. 2 | "considering only the absolute value of the cosine of the polar decay angle" |
| hadronic axis | thrust axis in W rest frame | n/a | | Sec. 4 | "The latter is approximated by the absolute value of the cosine of the angle of the thrust axis of the W-boson decaying into hadrons" |
| forward bin enrichment | (−1,+1) ≈ 68% vs 49% average | n/a | 0.3 < cos Θ_W- < 0.9, LO calculation | Sec. 1 | "where the fraction of the helicity combination (λW− , λW+ ) = (−1, +1) is increased to about 68% of all W-boson pairs, compared to an average value of 49%" |
| backward bin enrichment | (0,0) ≈ 26% vs 8% average | n/a | −0.9 < cos Θ_W- < −0.3 | Sec. 1 | "where the fraction of the helicity combination (λW− , λW+ ) = (0, 0) is increased to about 26%, compared to an average value of 8%." |
| forward bin, difference enriched − depleted | Δf- = −0.318 ± 0.103 ± 0.059, Δf+ = 0.034 ± 0.067 ± 0.050, Δf0 = 0.284 ± 0.137 ± 0.082 (data); MC Δf- = −0.111 ± 0.011 | stat, syst; MC stat | | Table 3 | "$-0.318\pm0.103\pm0.059$ & $0.034\pm0.067\pm0.050$ & $0.284\pm0.137\pm0.082$" |
| backward bin, difference | Δf- = 0.235 ± 0.159 ± 0.117, Δf+ = −0.132 ± 0.158 ± 0.107, Δf0 = −0.103 ± 0.382 ± 0.168 | stat, syst | | Table 3 | "0.235 ± 0.159 ± 0.117 −0.132 ± 0.158 ± 0.107 −0.103 ± 0.382 ± 0.168" |
| largest deviation | f- forward: −0.32 ± 0.12 vs −0.11 ± 0.01 | combined | | Sec. 4 | "The largest difference is observed for f− in the forward bin, with an observation of −0.32 ± 0.12 to be compared with a prediction of −0.11 ± 0.01." |
| existence of spin correlations | CL 1.2% for no correlation | | data only | Sec. 4 | "This confidence level is 1.2%, which allows to conclude that W-boson spin correlations are observed." |
| compatibility with SM | CL 34.7% | | vs KORALW | Sec. 4 | "The confidence level for their compatibility is 34.7%." |
| decay-plane distribution | 1 + D cos 2Δφ | | WW rest frame | Eq. 3 | "\frac{1}{N}\frac{\mathrm{d}N}{\mathrm{d}\dphi{}} = 1 + D \cos 2\dphi." |
| D, ℓνqq̄ | 0.051 ± 0.033 ± 0.019 (SM KORALW 0.006 ± 0.004) | stat, syst | | Sec. 5 | "0.051 ± 0.033 ± 0.019, where the first uncertainty is statistical and the second systematic" |
| D, qq̄qq̄ | −0.016 ± 0.028 ± 0.016 (SM 0.013 ± 0.003) | stat, syst | | Sec. 5 | "D is found to be −0.016 ± 0.028 ± 0.016" |
| D, combined | 0.012 ± 0.021 ± 0.012 (SM 0.010 ± 0.002) | stat, syst | | Sec. 5 | "a value D = 0.012 ± 0.021 ± 0.012 is found in data, in agreement with the combined value from the Standard Model KORALW Monte Carlo of D = 0.010 ± 0.002" |
| dataset | 629.3 pb⁻¹ | | √s = 189-209 GeV | Sec. 2 | "The analysis is based on 629.3 pb−1 of data collected with the L3 detector" |

Relation to the other sources: DELPHI (0908.1023) measures diagonal joint-helicity probabilities of the same
process with a projector method; L3 measures conditional helicity fractions plus an azimuthal (off-diagonal) decay
plane coefficient. Both treat the hadronic W with folded (symmetric) decay functions. Neither forms a full two-qutrit
density matrix or an entanglement witness as in 2302.00683.

## 0908.1023 — DELPHI: Correlations between polarisation states of W particles in the reaction e-e+ → W-W+ at LEP2 energies 189-209 GeV (2009)
- relevance: medium-high (Q2 LEP joint W spin density matrix; Q5); read: Sec. 1 (joint matrix, what is measurable), Sec. 3 (symmetric decay functions, projectors), Sec. 4 (Tables 1-2, Figs. 7-9).

What was done: 520 pb⁻¹ at 189-209 GeV (mean 198.2 GeV), 1680 eνqq̄ and μνqq̄ events after 3C kinematic fits,
corrected for efficiency and purity (q̄qγ background fitted with cos Θ_ll and cos Θ_jj). The joint 9×9 helicity density
matrix ρ_{λ1λ1′λ2λ2′} (helicity frame: each W rest frame, z along W flight direction, angles θ*, φ* as in their Fig. 5)
cannot be measured fully because the hadronic W cannot distinguish quark from antiquark; after integrating over both
azimuths and using only the symmetric parts of the decay functions, three sums of diagonal elements are measured with
projector functions: ρ_TT, ρ_LT, ρ_LL (ρ_TT + ρ_LT + ρ_LL = 1 event by event), in 7 bins of cos θ_W- and averaged; also
σ_TT, σ_LT, σ_LL. Systematics negligible relative to statistics. Earlier single-W density matrices (all nine elements)
from DELPHI, L3, OPAL are cited; OPAL σ_TT etc. at 189 GeV were in poor agreement with the SM.

Answers. Q2: LEP W-pair joint polarisation probabilities measured: ρ̄_TT = 67 ± 8%, ρ̄_LT = 30 ± 8%, ρ̄_LL = 3 ± 7%
(stat) vs SM 63.0, 28.9, 8.1%. No off-diagonal elements, no entanglement test (only 5 of 9 diagonal plus 9 complex
off-diagonal elements are accessible in ℓνqq̄ in principle). Q3: not addressed. Q4: angular-momentum conservation fixes
ρ_LT = 1 at cos θ_W- = ±1; averaging over production angle used because of statistics. Q5: explicit: symmetric decay
functions D^(s) under quark-antiquark exchange; azimuthal integration removes all off-diagonal elements.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| hadronic limitation | only part of the 9×9 matrix measurable | n/a | ℓνqq̄ | Sec. 1 | "As the result of the limitations in the polarisation information from the hadronic W decays, only a small part of the joint W W spin density matrix can be measured." |
| measurable subset | 5 of 9 diagonal plus 9 complex off-diagonal | n/a | | Sec. 1 | "It is possible to measure 5 (out of 9) diagonal elements" |
| reason | quark vs antiquark jet indistinguishable | n/a | | Sec. 1 | "the analysing power of polarisation in such decays is greatly reduced as the result of the severe practical difficulty to distinguish quark jets from anti-quark jets" |
| symmetric decay functions | invariant under fermion↔antifermion direction swap | n/a | | Sec. 3 | "are invariant under the transformation which rotates the vector momentum of a fermion in the W rest frame into the direction of its opposite anti-fermion vector" |
| azimuthal integration | removes off-diagonal elements | n/a | | Sec. 3 | "eliminates all non-diagonal elements of the matrix" |
| ρ̄_TT | 67 ± 8% (SM 63.0%) | stat | averaged over cos θ_W-, 198.2 GeV | Table 1 | "$\bar{\rho}_{TT}$ & 67 $\pm$ 8\% & 63.0\%" |
| ρ̄_LT | 30 ± 8% (SM 28.9%) | stat | same | Table 1 | "$\bar{\rho}_{LT}$ & 30 $\pm$ 8\% & 28.9\%" |
| ρ̄_LL | 3 ± 7% (SM 8.1%) | stat | same | Table 1 | "$\bar{\rho}_{LL}$ & 3 $\pm$ 7\% & 8.1\%" |
| σ_LL | (1 ± 1) pb (SM 1.40 ± 0.01 pb) | stat | σ = 17.07 ± 0.57 pb interpolated | Table 2 | "$\sigma_{LL}$ & ( 1 $\pm$ 1) pb  & (1.40 $\pm$ 0.01) pb" |
| σ ratios | σ_TT/σ = 0.70 ± 0.06, σ_LT/σ = 0.23 ± 0.06, σ_LL/σ = 0.06 ± 0.06 | stat | | Table 2 | "${\sigma_{TT}}/{\sigma}$ & 0.70 $\pm$ 0.06 & 0.625 $\pm$ 0.003" |
| errors | statistical only shown | systematics ≈ 10% of stat, neglected | | Table 1 caption, Sec. 3.3 | "amount to 10% of their statistical error" |
| negative ρ_LL bins | 3 of 7 bins | consistent with 0 | | Sec. 4.2 | "This happens in three out of the seven measured values of ρLL presented here." |
| LL conclusion | consistent with zero and with SM | | | Sec. 5 | "is consistent both with zero and with the small value predicted by the Standard Model" |
| OPAL earlier | poor agreement with SM | | 189 GeV, low statistics | Sec. 1 | "Their results are in poor agreement with the Standard Model." |
| single-W context | ≈ 25% of W longitudinal | | LEP2 | Sec. 1 | "on average ∼ 25% of W particles are longitudinally polarised" |
| sample | 800 electron + 880 muon events, 520 pb⁻¹ | | | Sec. 2 | "consists of 800 electron plus 880 muon events" |

Relation to the other sources: complementary to L3 (hep-ex_0501036) on the same process and energies; DELPHI gives
diagonal joint probabilities with ≈ 8% absolute statistical precision, L3 gives conditional fractions and an azimuthal
coefficient. Both are the only measured joint W+W- spin quantities in this set.

## Cross-source observations
- Single-W density matrix (Q1). 1005.5382 is the only source with SM numbers beyond helicity fractions (tree-level
  F^T, F^N; the normal fractions are equal in the SM and their difference is CP-odd). 2402.14725 rewrites the full
  polarised-top decay state with four helicity amplitudes and lists which asymmetries fix their phases. No source in
  this set measures F^T or F^N; 2402.14725 states that ATLAS measured equivalent azimuthal asymmetries in 8 TeV single
  top (8%, 3%, 11%, 5% systematics).
- Two-qutrit W+W- (Q2). Two equivalent parametrisations appear: Gell-Mann (f_a, g_a, h_ab; 2302.00683) and
  irreducible tensors (A_LM, C_{L1M1L2M2}; 2307.06991). Criteria: PH partial transpose (2307.06991, sufficient only
  for 3×3), concurrence lower bound C2 and CGLMP I3 (2302.00683). The only measurements are LEP's (L3, DELPHI), and they
  are projections (diagonal sums, conditional helicity fractions, one azimuthal coefficient) with 8% (DELPHI ρ̄) or
  ±0.1-0.4 (L3 fraction differences) precision; neither tests entanglement.
- Post-decay entanglement (Q3). Theory only. tW⁻ entanglement inherits from tt̄ because for massless b the b̄ helicity
  is fixed and the W spin tracks the t̄ spin (2307.06991, 2401.10988); W-b entanglement within the decay is ~0
  (2402.14725). The W+W- state from tt̄ is far less entangled (λ1 = −0.0059 vs −0.092 for tW⁻ near threshold).
  2401.10988 states that no post-decay entanglement test has been performed. None of the seven sources reports an
  observation of entanglement persisting through the top decays.
- Bin averaging and frames (Q4). Consistent message from 2307.06991 and 2401.10988: the post-decay state is entangled
  for any fixed W direction, averaging over the W direction reduces it (threshold N: 0.13 fixed direction, 0.07 half
  space) and the full average is separable. The required selection is on the W direction in its parent-top rest frame
  relative to the quantisation axis, plus m_tt̄ and β (threshold) or cos θ_t (boosted) to select an entangled tt̄ state.
  Basis choice matters little when the parent state is a singlet (rotationally invariant). 2302.00683's Bell test needs
  point-by-point optimisation; its WW state at high m_WW is a mixture. In single-W physics the analogous statement is
  that the azimuthal integration around the W axis removes off-diagonal elements (1005.5382, DELPHI).
- Hadronic W (Q5). LEP: folded angles and symmetric decay functions, which keep f± and f0 and lose sign information and
  most off-diagonal terms (L3, DELPHI). 2302.00683 assumes a tagged s-jet with full analysing power (40% efficiency).
  The three Aguilar-Saavedra papers use leptons only.

## Gaps
- No source gives the SM single-W density matrix (including off-diagonal elements and phases) for the hadronic or
  leptonic W in semileptonic tt̄, where the top is unpolarised but spin-correlated; 1005.5382 gives it only for a
  polarised top (single top) and states that the T/N distributions are symmetric for an unpolarised top.
- No source treats a hadronic W in tW or W+W- post-decay entanglement from tt̄, nor the effect of the quark/antiquark
  ambiguity on the PH indicator; 2302.00683 assumes ideal s-jet tagging without quantifying the reduced analysing power.
- No higher-order (NLO, width, parton-shower, detector) study of post-decay entanglement beyond the finite-width MC
  check of 2401.10988 and a flat 0.12 efficiency with a bulk 10% systematic in 2307.06991.
- No measured transverse or normal W polarisation fractions are reported in these sources.
- LEP: no full joint W+W- density matrix or entanglement witness; the cited single-W full density matrix
  measurements (DELPHI, L3, OPAL) were not in this reading set.
- Candidates for the gaps (not read):
  1. arXiv:1702.08309, ATLAS, 'Probing the Wtb vertex structure in t-channel single-top-quark production and decay in
     pp collisions at √s = 8 TeV' (measured azimuthal asymmetries tied to the off-diagonal single-W matrix); found as
     ref. [40] of 2402.14725.
  2. arXiv:2401.06854, Aguilar-Saavedra and Casas, 'Entanglement autodistillation from particle decays' (the
     post-decay density operator formalism, tW entanglement larger than tt̄); found as ref. [19] of 2401.10988 and
     ref. [24] of 2402.14725.
  3. DELPHI Collaboration, Eur. Phys. J. C 54 (2008) 345 (all nine single-W spin density matrix elements at LEP2);
     found as ref. [1] of 0908.1023.
