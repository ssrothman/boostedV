# Survey reader A1: tt̄ quantum information and frames

Reader of subtopic A1 of `scope.md` (vpol-iteration5). Eight sources, read from `literature/.cache/<id>/` (text.txt and
the LaTeX source). Values are as printed in the source; figure-only values are marked as read from a figure.

## 2402.07972 — Barr, Fabbrichesi, Floreanini, Gabrielli, Marzola: *Quantum entanglement and Bell inequality violation at colliders* (review, Prog. Part. Nucl. Phys.)
- relevance: high; read: §2 (entanglement criteria, concurrence lower bound, Lorentz/frames), §3 (qutrit polarisation matrices, reconstruction from events), §4.2 (top quarks), §5 (qutrits: pp→WW, ZZ, h→VV*), loopholes section, §8.2 (post-decay entanglement)

Review of the quantum-information toolbox and of collider proposals up to early 2024. For two qubits the
Peres–Horodecki criterion is necessary and sufficient; for qutrits (W, Z pairs) it is only sufficient and the review uses
the computable concurrence lower bound 𝒞₂ = 2 max(0, Tr ρ² − Tr ρ_A², Tr ρ² − Tr ρ_B²) and the CGLMP operator I₃,
both written in the Gell-Mann coefficients f_a, g_a, h_ab, which are extracted from the lepton angles of the V decays
through the Wigner p-functions (the W decay density is a projector, the Z one is not). Frames: the review states that a
Lorentz transformation does not change entanglement, but that when it acts on different degrees of freedom (spin and
momentum) the spin entanglement can change; the helicity basis {n, r, k} of Bernreuther et al. is the standard
coordinate system.

On top quarks it summarises the ATLAS (preprint value) and CMS (preliminary) threshold measurements of D, the
high-m_tt̄ Bell observable m12, and Monte Carlo studies. For the W sector it gives the pp→WW density matrix near
m_WW = 900 GeV, cos Θ = 0 as a mixture dominated by an entangled Bell-like state, and the h→WW*/ZZ* prospects. Post-decay
entanglement (one top with the W from the other top) is described as proposed, not measured. Answers Q1 (theory and
the early numbers), Q2 (helicity basis only, no fictitious-state discussion), Q3 (proposal only), Q5 (loopholes, EW
NLO); does not answer Q4.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| ATLAS D (as quoted in the review) | −0.547 | ± 0.002 stat ± 0.021 syst | eμ, particle level, 340 < m_tt̄ < 380 GeV; preprint value, differs from the published −0.537 (see 2311.07288) | §4.2.3, Eq. (4.18) | "D = −0.547 ± 0.002 [stat.] ± 0.021 [syst.] ." |
| CMS D (preliminary, as quoted) | −0.478 | ± 0.017 stat, +0.018 −0.021 syst | 345 < m_tt̄ < 400 GeV | §4.2.3, Eq. (4.19) | "D = −0.478 ± 0.017 [stat.] +0.018" |
| Observed entanglement larger than simulation (ATLAS) | qualitative | — | threshold | §4.2.3 | "The observed entanglement is larger than that predicted by the simulations, suggesting that the simulations might require improved modelling of near-threshold effects" |
| High-m_tt̄ Bell observable m12 (Horodecki) | mean 1.44 | not stated | m_tt̄ > 900 GeV, cos Θ/π < 0.2 | §4.2.2 | "mean value of m12 in this bin is found to be 1.44" |
| Semi-leptonic vs dileptonic significance | factor 1.6 | — | MC projection | §4.2.3 | "An increase of a factor 1.6 in significance is expected between the fully leptonic and the semi-leptonic channels." |
| Lorentz invariance of entanglement | qualitative | — | local operations | §2 (relativity) | "As local quantum operations cannot change the amount of" |
| pp→WW density matrix at high mass | dominated by entangled state; weights α≃0.72, β≃0.18, γ≃0.07, δ≃0.02 | O(10⁻³) terms dropped | m_WW ≈ 900 GeV, cos Θ = 0, LO | §5 (pp→WW) | "large but far from maximal." |
| h→VV* Bell violation threshold and maximum | above 12 GeV (W*), 10 GeV (Z*); I₃ ∼ 2.9 | — | h→WW*, ZZ*, LO | §5.3 | "reaching its maximum allowed value of order I3 ∼ 2.9 at the largest invariant mass of the corresponding off-shell gauge boson" |
| h→WW* Bell significance | ≈ 5σ to 1σ | depends on assumed lepton-momentum smearing | 140 fb⁻¹, fully leptonic | §5.3.2 | "shown to vary from about 5σ (for the most optimistic momenta reconstruction) to 1σ (for a less sanguine one) at the luminosity of 140 fb−1" |
| Hadronic W polarimeter in h→WW* (semi-leptonic) | s-jet with c-tagged companion | — | proposal (Fabbri et al.) | §5.3.2 | "The momentum from the s-jet (identified via the c-tagging of the companion jet) is used to measure the polarization" |
| Missing EW NLO corrections on h→VV* QI observables | at most a few percent | — | regions with one V on shell | §5.3 | "yields at most a few percent of uncertainty on the main entanglement observables" |
| Post-decay t–W entanglement | proposed, MC only | — | tt̄ at LHC (Aguilar-Saavedra) | §8.2 | "If implemented, such a measure would be the first showing entanglement between a fermion and a" |
| Freedom-of-choice loophole | open | — | collider Bell tests | loopholes section | "the physics surrounding this loophole is not settled yet and needs further discussion." |

## 2003.02280 — Afik, de Nova: *Entanglement and quantum tomography with top quarks at the LHC* (EPJ Plus 136 (2021) 907)
- relevance: high; read: all (LO spin density matrix, entanglement criteria, angular-averaged state ρ_Ω, tomography protocol, experimental proposal)

The proposal paper behind the threshold measurements. Spin density matrix ρ = (1 + B⁺·σ ⊗ 1 + 1 ⊗ B⁻·σ +
C_ij σ_i ⊗ σ_j)/4 (sign convention: plus on the C term). For the angular-averaged state ρ_Ω of an m_tt̄ window,
entanglement is witnessed by D = tr[C]/3 < −1/3, measured from the single distribution of cos φ (opening angle of the
two leptons, each in its parent rest frame) as ½(1 − D cos φ). The general criterion is Δ = −C_nn + |C_kk + C_rr| − 1 > 0
(written here without bars in the table). The paper argues that only a fixed spatial basis (the beam basis of the tt̄
centre-of-mass frame) yields the genuine averaged quantum state, while the helicity basis is itself an average over top
directions. The gg-initiated averaged state is entangled below a critical velocity β_c ≃ 0.632, M_c ≃ 446 GeV; the qq̄ state
is separable. Gives the 5σ projection that the experiments then reached.

Answers Q1 (definition, region, projection), Q2 (fixed versus helicity basis), Q5 (validity to all orders; tomography
caveat); does not answer Q3 or Q4 (no measurement).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| Critical velocity and mass for entanglement of ρ_Ω^gg | β_c ≃ 0.632, M_c ≃ 446 GeV | — | gg, LO, angular average | §3 | "we compute the critical top velocity $\beta_c\simeq 0.632$ below which the state $\rho^{gg}_{\Omega}$ is still entangled" |
| Event count in threshold window | ∼ 5·10⁴ events | — | [2m_t, 450 GeV], Run 2 dilepton estimate | §5 | "a selection of [2mt , Mtt̄ ] with Mtt̄ = 450 GeV leaves ∼ 5 · 104 events" |
| 5σ requirement on D | relative uncertainty up to 6% | — | threshold selection | §5 | "entanglement can be measured within 5σ if the relative uncertainty is up to 6%" |
| Helicity basis and the total state | qualitative | — | — | §4 | "the helicity basis is not valid for reconstructing the total quantum state of the system since the latter already represents an average over all possible top directions" |
| Tomography needs a fixed basis | qualitative | — | — | §4 | "the quantum tomography can only be implemented from the measurement of the spin polarizations and correlations in a fixed spatial basis" |
| Validity to all orders | qualitative | — | D criterion and tomography protocol | conclusions | "the proposed experimental entanglement criterion D < −1/3 and the developed quantum tomography protocol are valid in general, and in particular to arbitrary order in perturbation theory" |
| Spin correlations in their MC | tree level | NLO said to be small | MadSpin | §5 | "spin correlation effects are calculated by MadSpin at tree-level accuracy, but NLO corrections are small" |

## 2311.07288 — ATLAS: *Observation of quantum entanglement with top quarks at the ATLAS detector* (Nature 633 (2024) 542)
- relevance: high; read: all main text, Methods (calibration, systematics tables, parton-shower study)

eμ dilepton events, 140 fb⁻¹ at 13 TeV. D is measured from the mean of cos φ (D = −3⟨cos φ⟩) in the tt̄ rest frame of a
reconstructed tt̄ pair, and corrected to a particle-level fiducial region by a calibration curve built from MC reweighted
to different D values (no unfolding). Signal region 340 < m_tt̄ < 380 GeV; validation regions 380–500 GeV and > 500 GeV.
The −1/3 bound is itself folded to particle level, which is model dependent (Pythia versus Herwig). Systematics are
dominated by signal modelling (top decay, PDF, recoil, FSR, scales, NNLO reweighting); the parton-shower comparison shows
a difference of up to 6% traced to shower ordering and to the fact that Powheg does not pass spin information to the
shower. Coulomb/bound-state (toponium) effects are not in the generators; an ad-hoc reweighting moved the result by 0.5%
and was not included.

Answers Q1 (definition, region, number, significance), Q2 (inclusive angular average in the helicity-type frame,
threshold cut on m_tt̄), Q5 (shower and toponium caveats); not Q3; Q4 only D (no full matrix).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| D, signal region (observed, expected) | −0.537 (−0.470) | ± 0.002 stat ± 0.019 syst (± 0.002 ± 0.017) | particle level, 340 < m_tt̄ < 380 GeV | Table 1 / main text | "𝐷 = −0.537 ± 0.002 [stat.] ± 0.019 [syst.] (−0.470 ± 0.002 [stat.] ± 0.017 [syst.])" |
| D, validation 380–500 GeV | −0.265 (−0.258) | ± 0.001 stat ± 0.019 syst | particle level | main text | "−0.265 ± 0.001 [stat.] ± 0.019 [syst.] (−0.258 ± 0.001 [stat.] ± 0.019 [syst.])" |
| D, validation > 500 GeV | −0.093 (−0.103) | ± 0.001 stat ± 0.021 syst | particle level | main text | "−0.093 ± 0.001 [stat.] ± 0.021 [syst.] (−0.103 ± 0.001 [stat.] ± 0.021 [syst.])" |
| Entanglement bound at particle level | −0.322 (Powheg+Pythia); −0.27 (Powheg+Herwig) | ± 0.009 (Pythia); none for Herwig | fiducial signal region | main text | "Powheg+Pythia, this yields −0.322 ± 0.009, where the uncertainty includes all uncertainties in the" |
| Significance | > 5σ observed and expected | — | signal region, either MC for the bound | Discussion | "well beyond five standard deviations, independently of the MC model used to correct the entanglement" |
| Criterion | D < −1/3 | — | Peres–Horodecki | main text | "The existence of an entangled state is demonstrated if the measurement satisfies 𝐷 < −1/3, derived from the Peres–Horodecki criterion" |
| Systematics | dominated by signal modelling and Z→ττ cross section; total syst 0.019 (3.5%) | — | signal region | Methods, Table 1 | "the dominant systematic uncertainties arise mostly from the signal modeling and the 𝑍 → 𝜏𝜏 cross-section" |
| Toponium/Coulomb effects | 0.5% (not included) | — | ad-hoc reweighting | Discussion | "The impact of these missing effects was tested by introducing them with an ad-hoc reweighting of the MC based on theoretical predictions and the effect was found to be 0.5%." |
| Top decay and m_t systematics | 1.6% and 0.7% | — | signal region | Discussion | "Other systematic uncertainties on the top-quark decay (1.6%) and top-quark" |
| Parton-shower difference | up to 6% | — | Powheg+Herwig vs Powheg+Pythia | Methods A.6 | "A difference of up to 6% is observed when examining the ratio of" |
| Spin information in the shower | not passed (Powheg) | — | — | Methods A.6 | "Powheg does not pass the spin correlation information to the parton shower algorithms" |
| Averaging kills high-mass entanglement in D | qualitative | — | inclusive in angle | main text | "After averaging over all possible top-quark directions, entanglement only survives close to threshold because of the rotational invariance of the spin-singlet." |

## 2406.03976 — CMS (TOP-23-001): *Observation of quantum entanglement in top quark pair production in proton–proton collisions at √s = 13 TeV* (Rep. Prog. Phys. 87 (2024) 117801)
- relevance: high; read: all (method, phase-space optimisation, η_t treatment, systematics, results)

Dilepton, 2016 data (36.3 fb⁻¹), parton level. D extracted by a binned profile-likelihood fit of cos φ with templates
mixing spin-correlated and uncorrelated tt̄, plus an η_t (toponium, colour-singlet pseudoscalar) contribution. The
signal region was chosen by maximising expected sensitivity: 345 < m_tt̄ < 400 GeV and β_z(tt̄) < 0.9, the latter
enhancing the gg fraction and the entangled fraction (cut proposed by Aguilar-Saavedra and Casas). The paper states
that D < −1/3 is not a valid criterion in the boosted region where the C_kk, C_rr signs change; there Δ > 0 must be
used. η_t is the leading uncertainty; ignoring it would overestimate the significance.

Answers Q1, Q2 (cut on β_z), Q5 (η_t modelling); not Q3; Q4 only D.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| D observed (expected), with η_t | −0.480 (−0.467) | +0.016 −0.017 stat, +0.020 −0.023 syst (expected: +0.016 −0.017 stat, +0.021 −0.024 syst) | parton level, 345 < m_tt̄ < 400 GeV, β_z < 0.9 | Results | "$D=-0.480^{+0.016}_{-0.017}\stat\,^{+0.020}_{-0.023}\syst$" |
| Significance (observed, expected) | 5.1 (4.7) σ | — | with η_t | Abstract, Results | "significance of 5.1 (4.7) σ" |
| Significance without η_t | 6.3 (4.7) σ | — | η_t not included in the model | Results | "observed (expected) significance of 6.3 (4.7) σ" |
| D without η_t | −0.491 (−0.452) | +0.026 −0.025 tot (+0.025 −0.026) | same region | Results | "$D=-0.491^{+0.026}_{-0.025}\,(\text{tot.})$" |
| Phase space | 345 < m_tt̄ < 400 GeV, β_z(tt̄) < 0.9 | — | optimised on expected sensitivity | §3 | "sensitive phase space of m(tt ) < 400 GeV and β z (tt ) < 0.9." |
| Leading uncertainties | η_t, JES relative balance, top p_T reweighting | — | — | Results | "The three leading uncertainties stem from the η t signal contribution, the JES relative balance corrections, and the top quark pT reweighting uncertainty." |
| D criterion fails when boosted | qualitative | — | central boosted region | §2 | "In the central boosted region, D < −1/3 is not a valid entanglement criterion as the negativity of the C11 and C22 elements is not guaranteed" |
| General criterion | Δ ≡ −C33 + abs(C11 + C22) − 1 > 0 | — | Peres–Horodecki | §2 | "The Peres–Horodecki criterion relates an entanglement witness ∆ ≡ −C33 +" |
| η_t matters for significance | qualitative | — | — | Results | "an overestimation of the observed significance would be obtained, if η t contributions were ignored" |

## 2409.11067 — CMS (TOP-23-007): *Measurements of polarization and spin correlation and observation of entanglement in top quark pairs using lepton+jets events from proton-proton collisions at √s = 13 TeV* (PRD 110 (2024) 112016)
- relevance: high (closest experimental analogue: hadronic W as spin analyser); read: all main text, results figures 17, 23–29

Lepton+jets, 138 fb⁻¹. Full spin density matrix: polarisations P, P̄ and nine C_ij in the helicity basis (with the
Bose–Einstein flip of r, n for cos θ < 0), plus dedicated fits of D and D̃ = (C_nn − C_rr − C_kk)/3. The analysers are
the charged lepton and, on the hadronic side, the down-type quark identified by a neural network (κ = 1 at LO, 0.966
with QCD corrections). Detector level: 64-bin unrolled distribution of the decay angles fitted with templates; results
in bins of m_tt̄ {300, 400, 600, 800, 13000} GeV or p_T(t) {0, 100, 200, 300, 6500} GeV × |cos θ| {0, 0.4, 0.7, 1}, with finer
bins for D and D̃. Entanglement marker Δ_E = C_nn + abs(C_rr + C_kk) > 1 (sign convention with C as measured from the
analysers; equivalent to Δ > 0). Threshold sensitivity is weak (full matrix ≤ 2σ; D 3.5σ for p_T(t) < 50 GeV); the high-mass
central region gives the observation (6.7σ). A "critical entanglement" Δ_E,crit accounts for the fraction f of space-like
separated decays. Decays and spin correlation are LO in all simulations. Statistics dominate; b-tagging is the leading
systematic, with ME and PS scales comparable in some bins.

Answers Q1, Q2 (binning in |cos θ| to avoid averaging out the triplet, helicity basis), Q4 (full matrix), Q5 (assumes QM,
critical entanglement for locality); not Q3.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| Strongest entanglement observation | 6.7 (5.6) σ full matrix; 6.1 (5.5) σ D̃ | — | m_tt̄ > 800 GeV, abs(cos θ) < 0.4 | §9 | "6.7 (5.6) standard deviations for the full matrix measurement and 6.1 (5.5) standard deviations" |
| D at threshold | 3.5 (4.4) σ | — | p_T(t) < 50 GeV | §9 | "significance for entanglement of 3.5 (4.4) standard deviations is observed (expected)" |
| Full matrix at threshold | ≤ 2σ | — | m_tt̄ < 400 GeV or p_T(t) < 100 GeV | §9 | "observed significance for entanglement does not exceed 2 standard deviations." |
| D insensitive at high mass | qualitative | — | m_tt̄ > 800 GeV, abs(cos θ) < 0.4 | §9 | "The D measurement does not have any sensitivity for entanglement" |
| Singlet-to-triplet transition | sign change of C_rr, C_kk with p_T(t) | — | full matrix vs p_T(t) | §9 | "we observe the signs of Crr and Ckk changing from positive to negative with increasing" |
| Critical entanglement | f = 90%, Δ_E,crit = 1.2; exceeded by 5.4 (4.1) σ | — | m_tt̄ > 800 GeV, abs(cos θ) < 0.4 | §9, Fig. 29 | "exceeds this limit by 5.4 (4.1) standard deviations" |
| Δ_E measured, high mass | ≈ 2.02 (read from Fig. 29, approximate); POWHEG+PYTHIA ≈ 1.76 (read from Fig. 29, approximate) | not read | m_tt̄ > 800 GeV, abs(cos θ) < 0.4 | Fig. 29 | — |
| Δ_E from D, threshold | ≈ 1.28 (read from Fig. 29, approximate); Δ_E,crit ≈ 1.7 (read from Fig. 29, approximate) | not read | p_T(t) < 50 GeV | Fig. 29 | — |
| D measured | ≈ −0.427 (read from Fig. 28, approximate) | not read | p_T(t) < 50 GeV | Fig. 28 | — |
| D̃ measured | ≈ 0.65 (read from Fig. 28, approximate) | not read | m_tt̄ > 800 GeV, abs(cos θ) < 0.4 | Fig. 28 | — |
| Inclusive Δ_E (full matrix) | ≈ 0.664 ± 0.028 (read from Fig. 17, approximate; number printed on the figure) | as printed | inclusive | Fig. 17 | — |
| Inclusive C_kk, C_rr, C_nn | ≈ 0.302 ± 0.019, ≈ 0.036 ± 0.015, ≈ 0.3266 ± 0.0090 (read from Fig. 17, approximate; printed) | as printed | inclusive | Fig. 17 | — |
| Analysing power of the down-type quark | 0.966 | — | QCD-corrected | §2 | "the magnitude of κ for down-type quarks is reduced to 0.966" |
| Uncertainty breakdown | statistics dominate; b tagging leading systematic | — | all bins | §9 | "The uncertainty in the b tagging calibration is the dominant source, but depending on the bin, theoretical uncertainties can be of similar sizes" |
| Decay modelling | LO | — | all tt̄ simulations | §3 | "decays of the top quarks including the spin correlation are evaluated at LO precision." |
| Interpretation | assumes QM | — | — | §1 | "we assume that the tt system is described by QM and we characterize the state as separable or entangled." |

## 2512.17557 — CMS (TOP-25-016): spin correlation, quantum state decomposition and entanglement of tt̄ in the helicity and beam bases (PRD Rapid Communication)
- relevance: high; read: all

Same data and fit as 2409.11067, adding the beam basis: z along the beams, x toward the centre of the LHC ring, y
upward, in the tt̄ rest frame reached by active boosts; by symmetry C is diagonal with C⊥ = C_xx = C_yy and C∥ = C_zz, the
other coefficients fixed to 0, no Bose–Einstein flip. From the measured matrix it derives the decomposition into Bell
states (helicity) or singlet/triplet states (beam), the purity Tr ρ², the von Neumann entropy and Δ_E, with uncertainties
from pseudo-experiments in which unphysical outcomes (negative eigenvalues, abs(C_ij) > 1) are rejected. The beam basis
gives the first evidence (> 3σ) of threshold entanglement in the forward region abs(cos θ) > 0.7, where the helicity basis
was weak. η_t is modelled with MadGraph (mass 343 GeV, width twice the top width, Ψ⁻ spin state).

Answers Q1, Q2 (directly: a fixed basis at threshold), Q4 (state decomposition, purity, entropy), Q5 (assumes QM); not Q3.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| Beam-basis threshold entanglement | > 3σ | — | threshold, abs(cos θ) > 0.7 | Results | "In the beam basis we find evidence of entanglement in the threshold region, with a significance of greater" |
| Helicity-basis high-mass entanglement | > 5σ (as in 2409.11067) | — | high m_tt̄, low abs(cos θ) | Results | "the significance of entanglement exceeds 5 standard deviations, as was already reported" |
| Bell-state content, high mass | ∼70% Φ⁻ | — | helicity basis, m_tt̄ > 800 GeV, abs(cos θ) < 0.4 | Results | "individual contribution (∼70%) of the Φ− Bell state" |
| Singlet content near threshold | 60–70% Ψ⁻ | — | both bases, m_tt̄ < 400 GeV | Results | "high contributions (60–70%) of the Ψ− pseudoscalar state are observed near the tt production threshold" |
| Δ_E, beam basis | ≈ 1.92 (read from Fig. 4, approximate); POWHEG ≈ 1.46 (read from Fig. 4, approximate) | not read | m_tt̄ < 400 GeV, abs(cos θ) > 0.7 | Fig. 4 | — |
| C⊥, C∥ | ≈ 0.69, ≈ 0.51 (read from Fig. 1, approximate) | not read | m_tt̄ < 400 GeV, abs(cos θ) > 0.7 | Fig. 1 | — |
| Goodness of fit to SM | p-values 0.22–0.34 (0.70–0.79) | — | m_tt̄ (p_T(t)) vs abs(cos θ) | §2 | "range between 0.22–0.34 (0.70–0.79)" |
| Uncertainties | statistics dominate | — | all observables | Results | "The statistical uncertainties dominate and nearly coincide with the total uncertainties in all the observables." |
| η_t model | m = 343 GeV, Γ = 2Γ_t, Ψ⁻ spin state | — | MadGraph5_aMC@NLO+Pythia | Results | "produced via gg fusion with a mass of 343 GeV and a width equal to twice the top quark width" |
| Interpretation | assumes QM | — | Δ_E criterion | §2 | "the tt state is fully described by quantum mechanics" |
| Conclusion | SM-consistent | — | all results | Abstract | "All results are consistent with standard model" |

## 2407.01672 — Cheng, Han, Low: *Optimizing entanglement and Bell inequality violation in top anti-top events* (PRD)
- relevance: high; read: all (fictitious states, optimal basis, LHC and lepton-collider results, appendix on sub-states)

Theory of what is measured when C is averaged over phase space. A spin state defined in an event-dependent basis or
frame (the helicity basis, and even the tt̄ CM frame, which is a boost along the beam) is a "fictitious state": an
angular-averaged sum of quantum sub-states, not a quantum state. Entanglement found in it still implies an entangled
sub-state (convex-sum argument), but quantitative statements (concurrence, Bell value) depend on the basis. At LO the
diagonal (optimal) basis of C maximises concurrence and Bell violation; it approaches the rotated beam basis at threshold
and the helicity basis at high energy. A spin-triplet averaged in the fixed beam basis is separable, but averaged in the
rotated beam basis it remains maximally entangled. The concurrence is insensitive to the basis as long as one axis is
the scattering-plane normal. The optimal basis is LO; it "may receive event-dependent corrections at higher orders".

Answers Q2 (fully), Q5 (fictitious states, higher orders, scope of the Bell claim); not Q3, Q4 (no data).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| What an averaged measurement is | qualitative | — | event-dependent basis | §2 | "Rather than measuring a quantum state, one is instead measuring an angular-averaged sum of quantum sub-states." |
| Meaning of entanglement in a fictitious state | qualitative | — | — | §2 | "For a fictitious state, finding non-zero entanglement only shows that there exists a quantum sub-state that is entangled." |
| CM frame is event dependent | qualitative | — | hadron collider | §2 | "The center-of-mass frame is an event-dependent frame" |
| Concurrence vs basis | insensitive if one axis is the normal | — | — | §4 | "accidentally, the concurrence is usually not sensitive to basis choice as long as one axis is chosen as the normal direction of the scattering plane" |
| Triplet averaged in fixed vs rotated beam basis | separable vs maximally entangled | — | analytic example | §3 | "triplet is a separable state, while ρ̄triplet is still a maximally entangled state" |
| Bell value near threshold | about 2.11 (LHC); about 2.55 (100 TeV) | — | optimal basis, LO, CT18 | §5 | "the Bell inequality violation decreases to about 2.11 at the energy of the LHC" |
| Basis requirement for threshold Bell test | beam basis | — | near threshold | §5 | "violation of Bell inequalities near threshold is only measurable in the beam basis but not in" |
| Helicity vs optimal at high mass | within 30% | — | m_tt̄ ≥ 1.2 TeV | Introduction | "the difference between the predicted violation of Bell’s inequality between the helicity basis and the optimal basis is within 30%" |
| Lepton collider gain | 40% larger | — | optimal vs helicity basis | §6 | "the signal of Bell inequality violation in the optimal basis is 40% larger than the signal" |
| Higher orders | LO only | — | optimal basis | §5 | "which may receive event-dependent corrections at higher orders" |
| Scope of the Bell claim | not a general LHVT test | — | — | Introduction | "we do not claim to perform a fully general" |

## 2507.15949 — Abel, Dreiner, Sengupta, Ubaldi: critique of Bell tests and entanglement claims at colliders (JHEP 08 (2026) 067)
- relevance: high (critique); read: all

Argues, following Kasday, that a local hidden-variable theory can reproduce any collider angular distribution because
the measured quantities (final-state momenta) commute; the C extracted from the cross section is not shown to be the C of
a spin density matrix except by assuming QM, so the argument is circular. Momentum cuts on the final state can generate
spurious Bell violation (a detection-loophole variant), and requiring an off-shell W is such a cut, so the critique
extends to h→VV* (CGLMP from angular data). Concludes that collider measurements of D are SM measurements; they
reproduce the ATLAS-like threshold D with MadGraph. Notes that CMS has taken the opposite view.

Answers Q5 (critique); Q1–Q4 not addressed beyond this.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| Bell tests at colliders | not possible | — | — | Abstract | "Thus a test of locality via Bell's inequality is not possible at colliders." |
| What can be shown | SM consistency | — | — | Abstract | "It can only be shown that the entanglement within the Standard Model consistently describes the data." |
| Status of the D measurements | a measurement of D in the SM | — | ATLAS/CMS threshold | main text | "This is merely a measurement of D within the SM." |
| Cuts fake violations | qualitative | — | phase-space cuts | main text | "imposing cuts on the final state phase space can produce spurious violations of Bell's inequality" |
| Off-shell W selection | acts as a momentum cut | — | h→WW* | main text | "requiring a W particle to be off-shell is effectively a restriction on the momenta which can introduce correlations" |
| Disagreement with CMS | qualitative | — | — | main text | "Note that CMS themselves has recently put forward an opposite opinion regarding the logical viability of such tests" |

## Cross-source observations
- **Threshold D values are not directly comparable.** ATLAS −0.537 is particle level in 340–380 GeV with a
  model-dependent bound (−0.322 Pythia, −0.27 Herwig); CMS dilepton −0.480 is parton level in 345–400 GeV with β_z < 0.9
  and η_t in the model; CMS l+jets D ≈ −0.43 (figure reading) at p_T(t) < 50 GeV. The review quotes the ATLAS preprint
  value −0.547 ± 0.002 ± 0.021, not the published −0.537 ± 0.002 ± 0.019.
- **The D criterion is a threshold tool.** CMS (2406.03976, 2409.11067) states D < −1/3 fails in the boosted region because
  C_rr, C_kk change sign (singlet → triplet); there D̃ or Δ_E (full matrix) is used, and the observation at high mass
  (6.7σ) requires binning in abs(cos θ) so the triplet does not average out. ATLAS notes averaging over top directions
  leaves only the threshold singlet.
- **Frames.** Afik–de Nova and Cheng–Han–Low both argue that an angular-averaged state is a genuine quantum state only in
  a fixed basis (beam basis at threshold); Cheng et al. add that even the tt̄ CM frame is event dependent, so every LHC
  result is a "fictitious state" whose entanglement implies only that some sub-state is entangled. CMS 2512.17557 is the
  experimental implementation (beam basis, > 3σ at threshold, abs(cos θ) > 0.7). None of the experiments discusses the
  fictitious-state caveat explicitly; CMS only states that it assumes QM.
- **Interpretation dispute.** Abel et al. (and Kasday) hold that no LHVT test is possible and that D is an SM measurement;
  CMS 2409.11067 cites this and assumes QM; Cheng et al. agree they do not test LHVTs; the review lists the
  freedom-of-choice loophole as unsettled. CMS adds a critical-entanglement threshold for space-like separation (5.4σ above it).
- **Modelling limits shared by all measurements:** decays and spin correlation at LO, shower not spin aware (ATLAS: up to
  6% Pythia/Herwig difference, attributed to shower ordering), toponium not in the standard generators (ATLAS 0.5% test;
  CMS dilepton: η_t is the leading uncertainty and moves the significance from 6.3σ to 5.1σ). For the W sector the only
  higher-order statement read here is the review's "a few percent" from missing EW NLO in h→VV*.
- **Hadronic W as analyser:** only CMS 2409.11067 (down-type quark, κ = 0.966, NN identification) does this in a measurement;
  the review cites an h→WW* proposal using the s-jet with c-tagging of the companion jet.

## Gaps
- **Q3, entanglement surviving the top decays:** no source reports a measurement of W–W, W–t̄ or post-decay entanglement;
  only the review's description of the Aguilar-Saavedra proposal (MC only). Candidates (not read): 2307.06991
  *Postdecay quantum entanglement in top pair production* (candidates.md, cached, read in A2); 2401.10988 *A closer look
  at post-decay tt̄ entanglement* (candidates.md).
- **Q5, higher orders for tt̄ QI observables:** the sources only state that NLO corrections are small or that the optimal
  basis is LO; no NLO calculation of D, Δ or concurrence in a phase-space bin was read. Candidate (not read): 2505.11870
  *Quantum tomography beyond the leading order* (candidates.md).
- No ATLAS full-matrix or lepton+jets entanglement result, and no measured Bell violation for tt̄, in these sources.
- Q4 precision for the full matrix is given here only through figure readings; per-coefficient tables would come from the
  HEPData records of 2409.11067 and 2512.17557 (not consulted).
