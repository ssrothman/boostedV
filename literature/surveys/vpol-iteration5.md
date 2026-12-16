# Survey vpol-iteration5: W spin density matrices and quantum information in semileptonic tt̄

First round of 2026-12-09: 50 sources read in full by six readers. Inputs: [scope](vpol-iteration5/scope.md)
(questions A–E), [selection](vpol-iteration5/selection.md) (read list, list set, approved first round),
[candidates](vpol-iteration5/candidates.md) (routes and counts) and the reader files
`vpol-iteration5/reader_{A1,A2,B,C,D,E}.md` (per-source summaries with quotes).

Citations are written `[arXiv id, location: "…"]` (the quote verbatim) or `[arXiv id, location]`; every quote was
copied from a reader file (or from the source where noted) and checked against the cached text of the source it is
attributed to ([Checks](#checks)). Values read off a figure are written ≈ value (read from Fig. N, approximate).
*Inference* marks a statement that no source makes; readers' inferences are marked as theirs.

**Bottom line.** tt̄ spin entanglement is observed: at threshold by ATLAS and CMS (dilepton, the D observable), at
high m_tt̄ and central angles by CMS in lepton+jets with a hadronic (down-type quark) analyser (6.7σ), and at threshold
in the beam basis (> 3σ). No spin correlation or entanglement that persists through the top decays (top–W or W–W)
has been measured; it has only been proposed, at parton level with leptonic W bosons: t–W⁻ at 7σ near threshold with
Run 2 and W⁺W⁻ at 4.0σ with Run 2 + 250 fb⁻¹, and only if the W direction in its parent-top rest frame is restricted
relative to the spin quantisation axis; averaging over that direction removes the effect. The only measured joint
W⁺W⁻ spin quantities are LEP projections (L3, DELPHI), limited by the quark/antiquark ambiguity of the hadronic W.
Without quark identification a hadronic W gives only the rank-0 and rank-2 parts of its density matrix (|cos θ*|,
alignment), and energy-only correlators of any order see the same; the rank-1 (vector) part needs charge or flavour
information (charm tagging, jet charge, parity-odd charge flow), and charge flow is strongly reduced by hadronisation
in Pythia. No source computes the single-W density matrix of the W bosons in tt̄, a hadronic-W W⁺W⁻ state, or SMEFT
effects on either. Re c_tW (linear in the W state) and c_tG (linear in tt̄ correlations) lead the operator list;
c_φtb and c_bW enter W-only observables quadratically. The generator truth exists at LO (MG5 production ρ of ≤ 2
particles, MadSpin2 helicity-block weights), but whether a W from a top decay can be placed in either is not
documented and must be tested.

## Contents
- [Synthesis](#synthesis): [A](#a-spin-density-matrix-and-quantum-information-in-top-and-w-systems),
  [B](#b-hadronic-polarimetry), [C](#c-energy-flow-and-energy-correlators), [D](#d-bsm-and-smeft),
  [E](#e-tools), [contradictions and conventions](#contradictions-between-sources-and-conventions-to-watch)
- [Consequences for the analysis](#consequences-for-the-analysis)
- [Summaries](#summaries) · [Reading list](#reading-list) · [Coverage](#coverage) · [Checks](#checks)

## Synthesis

### A. Spin density matrix and quantum information in top and W systems

**A.1 tt̄ entanglement is observed at threshold and at high mass, with different levels, regions and criteria.**
The state is ρ = (1 + B⁺·σ ⊗ 1 + 1 ⊗ B⁻·σ + C_ij σ_i ⊗ σ_j)/4; for the angular-averaged state of an m_tt̄ window,
D = tr[C]/3 < −1/3 witnesses entanglement, read from the opening angle of the two leptons, a criterion valid to all
orders [2003.02280, §3–4, conclusions]. The four measurements:
- ATLAS, eμ, 140 fb⁻¹, particle level, D = −3⟨cos φ⟩ corrected by a calibration curve, 340 < m_tt̄ < 380 GeV,
  observed (expected) [2311.07288, Table 1: "𝐷 = −0.537 ± 0.002 [stat.] ± 0.019 [syst.] (−0.470 ± 0.002 [stat.] ±
  0.017 [syst.])"]; the bound is folded to particle level and is model dependent [2311.07288, main text:
  "Powheg+Pythia, this yields −0.322 ± 0.009, where the uncertainty includes all uncertainties in the"] (−0.27 with
  Herwig, reader A1), yet the result is [2311.07288, Discussion: "well beyond five standard deviations, independently
  of the MC model used to correct the entanglement"].
- CMS dilepton, 36.3 fb⁻¹, parton level, template fit with an η_t (toponium) component, 345 GeV < m_tt̄ and
  [2406.03976, §3: "sensitive phase space of m(tt ) < 400 GeV and β z (tt ) < 0.9."]; D = −0.480 (+0.016 −0.017
  stat, +0.020 −0.023 syst), [2406.03976, Abstract: "significance of 5.1 (4.7) σ"], 6.3σ observed if η_t is ignored.
- CMS lepton+jets, 138 fb⁻¹: P, P̄ and all nine C_ij in the helicity basis, the hadronic analyser being the down-type
  quark identified by a neural network [2409.11067, §2: "the magnitude of κ for down-type quarks is reduced to
  0.966"]. Threshold is weak (≤ 2σ for the full matrix; D 3.5 (4.4)σ for p_T(t) < 50 GeV); for m_tt̄ > 800 GeV and
  |cos θ| < 0.4 [2409.11067, §9: "6.7 (5.6) standard deviations for the full matrix measurement and 6.1 (5.5) standard
  deviations"] (D̃).
- CMS beam basis, same data [2512.17557, Results: "In the beam basis we find evidence of entanglement in the threshold
  region, with a significance of greater"] than 3σ for |cos θ| > 0.7, with 60–70% Ψ⁻ near threshold and ∼70% Φ⁻ at
  high mass; statistics dominate.

Shared limits: [2409.11067, §3: "decays of the top quarks including the spin correlation are evaluated at LO
precision."]; [2311.07288, Methods A.6: "Powheg does not pass the spin correlation information to the parton shower
algorithms"] (up to 6% Pythia/Herwig difference); toponium is a 0.5% test in ATLAS but the leading uncertainty in CMS
dilepton. The semileptonic channel is the more sensitive [2402.07972, §4.2.3: "An increase of a factor 1.6 in
significance is expected between the fully leptonic and the semi-leptonic channels."]. No tt̄ Bell violation is
measured; at LO in the optimal basis [2407.01672, §5: "the Bell inequality violation decreases to about 2.11 at the
energy of the LHC"].

**A.2 What is measured is an averaged ("fictitious") state; the frame decides whether an effect survives.**
[2003.02280, §4: "the helicity basis is not valid for reconstructing the total quantum state of the system since the
latter already represents an average over all possible top directions"]. Cheng, Han and Low: [2407.01672, §2: "Rather
than measuring a quantum state, one is instead measuring an angular-averaged sum of quantum sub-states."];
[2407.01672, §2: "For a fictitious state, finding non-zero entanglement only shows that there exists a quantum
sub-state that is entangled."]; even [2407.01672, §2: "The center-of-mass frame is an event-dependent frame"]. The LO
optimal basis approaches the rotated beam basis at threshold and the helicity basis at high energy [2407.01672, §5:
"violation of Bell inequalities near threshold is only measurable in the beam basis but not in"]. The inclusive
average loses the high-mass triplet [2311.07288, main text: "After averaging over all possible top-quark directions,
entanglement only survives close to threshold because of the rotational invariance of the spin-singlet."], hence the
|cos θ| bins and [2406.03976, §2: "In the central boosted region, D < −1/3 is not a valid entanglement criterion as
the negativity of the C11 and C22 elements is not guaranteed"]; C_rr and C_kk change sign with p_T(t) (2409.11067 §9).

**A.3 The meaning of collider entanglement is disputed.** [2507.15949, Abstract: "Thus a test of locality via Bell's
inequality is not possible at colliders."]; [2507.15949, main text: "imposing cuts on the final state phase space can
produce spurious violations of Bell's inequality"], an off-shell W requirement being such a cut. CMS states
[2409.11067, §1: "we assume that the tt system is described by QM and we characterize the state as separable or
entangled."] and exceeds a critical-entanglement threshold for space-like separated decays by 5.4 (4.1)σ.

**A.4 The single-W matrix from top decay carries more than helicity fractions, but its extra terms need a polarised
top.** [1005.5382, Sec. 1: "the density matrix for a polarised top quark decay is determined by eight form factors
which are functions of the W tb couplings"], with the W spin quantised along its momentum in the top rest frame.
Transverse (T, in the plane of W momentum and top spin) and normal (N) fractions have [1005.5382, Sec. 3: "Their
tree-level values in the SM are F−T = 0.1718, F0T = 0.1487, F+T = 0.6794, and F−N = 0.4256, F0N = 0.1487, F+N =
0.4256."]; a net normal polarisation [1005.5382, Sec. 3: "can only be produced if CP is violated in the t → W b
decay"], with [1005.5382, Eq. 21: "\afbN = 0.64 \, P \, \IM \gr \,."]. But [1005.5382, Sec. 3: "For an unpolarised top
quark (P = 0) the resulting distributions are symmetric"], and [1005.5382, footnote 3: "the off-diagonal terms in the
W → ℓν density matrix vanish when integrated on the azimuthal angle with respect to the W spin quantisation axis"].
The full decay is a 54-dimensional L ⊗ W ⊗ b operator with W–b entanglement zero or nearly zero (2402.14725 Sec. 3);
its L–W and L–b entanglement is projected, not measured. Measured counterparts exist only in polarised t-channel
single top: [1707.05393, Abstract: "The fraction of decays containing transversely polarised W bosons is measured to be
f1 = 0.30±0.05."] and the phases (D.1). *Open:* the SM single-W matrix of the W bosons in tt̄ (top unpolarised but
spin-correlated) is computed in no source (reader A2); reader D infers that the partner top must supply the reference.

**A.5 Entanglement through the top decay is proposed with leptons, not measured.** [2401.10988, Sec. 1: "type of
tests not yet performed: those that involve quantum entanglement and particle decay"]. Near threshold tt̄ is nearly a
singlet and the left-handed coupling fixes the b̄ helicity, so the t̄ spin maps onto the W⁻ spin and coherence survives
the trace over b̄ (2307.06991 Sec. 1, 2401.10988 Sec. 7). The requirement: [2307.06991, Sec. 5: "The key to measure
entanglement involving top (anti-)quark decay products is to restrict the angle between the W momentum in the parent
top rest frame, thereby avoiding the decoherence caused by the sum over the unmeasured b quark polarisations."].
Projections (dilepton, LO MadGraph parton level, true momenta, [2307.06991, Sec. 3: "We include an efficiency factor
of 0.12"], 10% systematic on λ₁, the lowest eigenvalue of the partial transpose):
- t–W⁻ threshold, m_tt̄ ≤ 390 GeV, β ≤ 0.9, beamline basis, 139 fb⁻¹ [2307.06991, Sec. 4.1: "for cos θW ≥ 0.3 we
  obtain λe1 = −0.092±0.009"], [2307.06991, Table 1: "we find E = 7.0, namely a significance of 7 standard
  deviations"] (9.8σ statistical only).
- t–W⁻ boosted, m_tt̄ ≥ 800 GeV, |cos θ_t| ≤ 0.6, cos θ_W ≤ −0.3, helicity basis, 139 + 250 fb⁻¹: [2307.06991,
  Sec. 4.2: "λe1 = −0.108 ± 0.016"], 5.0σ.
- W⁺W⁻ [2307.06991, Eq. 33: "m_{t \bar t} \leq 390~\text{GeV} \,,\quad \beta \leq 0.9 \,,\quad \cos \theta_{W^+} \geq
  0.3 \,,\quad \cos \theta_{W^-} \leq -0.3\,"], helicity basis: [2307.06991, Sec. 4.3: "From the pseudo-experiments we
  find λe1 = −0.0059 ± 0.004. The expected significance for the entanglement measurement is 4.0σ."] (139 + 250 fb⁻¹),
  weaker [2307.06991, Sec. 4.3: "because the coherence is partially lost when considering the W + boson instead of the
  top quark"].

Averaging: [2401.10988, Sec. 5.1: "integrating over a region as in (4) reduces the entanglement"] (threshold
negativity 0.13 for a fixed W direction, 0.07 for a half space); [2401.10988, Sec. 5.1: "When integrating over the
full phase space for t̄ decay, it is found that t and W − are no longer entangled."]; but [2401.10988, Sec. 5.1: "for
fixed cone radius the entanglement is the same for any orientation of this cone"], so disjoint cones can be combined.
The small W analysing power helps [2401.10988, Sec. 4: "Its relatively small value, κW = 0.39 at the tree level"].
The t–W⁻ states of pp → tW⁻ and of tt̄ with t̄ → b̄W⁻ differ in log-negativity [2510.17730, Sec. 4.2: "exceeding 25% in
every bin"] near threshold.

**A.6 Two-qutrit W pairs: the formalism exists; LEP measured projections.** Gell-Mann coefficients with a
concurrence lower bound C₂ and the CGLMP operator I₃ optimised point by point [2302.00683, §2], or [2307.06991, Sec. 2:
"We parameterise the top quark and W boson density matrices using irreducible tensor operators."]; Peres–Horodecki is
necessary and sufficient for 2×2 and 2×3 but [2307.06991, Sec. 5: "since the Peres-Horodecki condition is sufficient
but not necessary for dimHA = dimHB = 3"]. In qq̄ → W⁺W⁻, I₃ > 2 only at high m_WW and central angles, and
[2302.00683, Sec. 4.1: "run2 yields a significance of 0.8 for rejecting the null hypothesis"]. The hadronic W enters
as an ideal analyser [2302.00683, Sec. 1: "Massive gauge bosons act as their own polarimeters and their spin
polarizations can be reconstructed from the angular distribution of the final leptons or jets (when generated by
down-type quarks)."] (c-tagged partner, 40% efficiency). L3 (629.3 pb⁻¹, ℓνqq̄) [hep-ex/0501036, Sec. 1: "by tagging
the helicity of the W boson which decays into hadrons and measuring the helicity of the W boson which decays into
leptons"] found [hep-ex/0501036, Sec. 4: "This confidence level is 1.2%, which allows to conclude that W-boson spin
correlations are observed."] (SM compatibility 34.7%). DELPHI: [0908.1023, Sec. 1: "As the result of the limitations in
the polarisation information from the hadronic W decays, only a small part of the joint W W spin density matrix can be
measured."], e.g. [0908.1023, Table 1: "$\bar{\rho}_{TT}$ & 67 $\pm$ 8\% & 63.0\%"] (data, SM), statistical errors
only. Neither forms a full matrix or an entanglement witness.

**A.7 Higher orders are barely covered.** Missing EW NLO on h → VV* QI observables [2402.07972, §5.3: "yields at most
a few percent of uncertainty on the main entanglement observables"]; NLO QCD on semileptonic h → VV* below O(4%) for
the W (B.2); the optimal basis is LO (2407.01672 §5); all tt̄ measurements use LO decays (2506.19951 was not read).

*Open (A).* No measurement of post-decay entanglement; no proposal with a hadronic W; no post-decay study beyond LO
parton level (one finite-width MC check, 2401.10988); no SM or SMEFT single-W matrix for tt̄; no frame-independent
statement for W pairs (listed qubit papers only: 2605.13250, 2606.16365); the effect of the quark/antiquark ambiguity
on the Peres–Horodecki indicator is not studied (reader A2).

### B. Hadronic polarimetry

**B.1 The down-type quark is a near-maximal analyser; kinematic hadronic top polarimeters reach about 0.64 at LO.**
At NLO the d̄ quark has κ = 0.9664 at parton level, 0.9379 and 0.9327 for E- and Durham-algorithm jets
[hep-ph/0205023, Table 2: "& $0.9664(7)$&  $0.9379(8)$ &"]; [hep-ph/0205023, conclusions: "The QCD corrected results
are κb ≈ −0.39 and κ j ≈ 0.47."] (soft jet), the corrections coming from hard gluon emission. The optimal polarimeter
weights both light-quark directions by their d-type probability [1401.3021, abstract: "This paper introduces a simple
and truly optimal hadronic spin analyzer, with a power of 64% at leading order."]; [1401.3021, Sec. III: "the
radiative corrections always reduce the analyzing powers, by as much as 10% relative to their leading-order values"]
(0.574–0.594 at NLO), and [1401.3021, footnote 2: "Methods for measuring the charge of the progenitor quark do exist,
but are not very statistically powerful for separating charge +1/3 from +2/3"]. Gains: soft-jet charge [2407.07147,
Sec. IV: "approximately 4.0% (6.7%) for 0.5 (0.2) efficiency"]; ParticleNet with charge and PID, particle level
[2407.01663, abstract: "improve by approximately 20% (40%) compared to the kinematic approach, assuming an efficiency
of 0.5 (0.2)"]; charm tagging [2310.17696, App. E: "or ϵc > 0.95. In several analyses, the operating point used for
charm-tagging has an efficiency of 30 − 40%"]. In QI, [2310.17696, abstract: "semi-leptonic channel is 60% more
sensitive to quantum entanglement and a factor of 3 more sensitive to Bell inequality violation"]; a boosted
(m_tt̄ > 800 GeV, 3 ab⁻¹) projection gives Bell significances 4.8 and 4.7 (2305.07075 Table II).

**B.2 A boosted hadronic W without quark identification gives |cos θ*| only, truncated by containment and grooming.**
[2610.27346, Sec. 2: "the quark and the antiquark are not distinguished jet by jet (jet charge and flavor tagging
separate them only statistically)"]; with the subjet-energy proxy p_θ [2008.04318, Sec. 2: "we would be measuring
polarization fractions for a combined sample of W + and W −"]. Soft drop removes the second prong for |cos θ*| > 0.8
(2008.04318, 2610.27346); the containment edge for R = 0.8 at p_T = 400, 500, 800, 1000 GeV is [2610.27346, Table 2:
"0.8 & $W$ ($m=80.4\GeV$) & 0.88 & 0.92 & 0.97 & 0.98"]; an ideal L/T tagger [2610.27346, Sec. 3: "A perfect
measurement of $\acth$ yields an AUC of $11/16=0.6875$. This drops to 0.660 and 0.677 with the containment edges found
for the selected jets with $R=0.8$ and $R=1.5$, respectively"]; [2610.27346, conclusions: "no selection can more than
double the longitudinal fraction of a sample"]; [2610.27346, conclusions: "the best networks come within 0.003 of the
ideal decay-angle tagger"], p_θ 0.035–0.054 below; [2610.27346, Sec. 6.4: "a jet tagger can exceed it only by
identifying the quark prong, which is worth at most about 0.014"] (opened in the source). Status: [2612.04515, Sec. 1:
"All LHC results to date use fully leptonic decays"] (polarised dibosons, VBS); [2612.04515, Sec. 2: "in the modeling
of hadronic decays, such tools are limited to LO accuracy."]; [2612.04515, Sec. 4: "QCD-modeling (PS, hadronisation)
uncertainties of up to ∼40%"] for constituent taggers. Without charge identification in h → VV* [2604.16218, App. B:
"all contributions that are odd in cos θ vanish, and the angular coefficients with L = 1 in Eq. (2.9) and Eq. (2.10)
are zero"], while [2604.16218, App. B: "charm tagging efficiently distinguishes the charm quark from the strange
quark"]; charm mass O(2%), NLO QCD < O(4%) for R = 0.4. LEP read the hadronic W through [hep-ex/0501036, Sec. 1:
"considering only the absolute value of the cosine of the polar decay angle"] (L3) and decay functions symmetric under
quark ↔ antiquark (DELPHI).

*Open (B).* No boosted hadronic W or Z polarisation (the hadronic W of tt̄ was used as a polarisation analyser only
with resolved jets, ATLAS 1612.02577), and no hadronic top analysing power, is measured in data; no hadronic
polarimeter is calibrated against leptonic decays; no NLO correction to a boosted W polarimeter; no boosted
analysing power of W jet charge or charm tagging; shower systematics only as the roadmap's ∼40% (reader B).

### C. Energy flow and energy correlators

**C.1 Energy correlators see rank 0 and 2 of a spin-1 source; rank 1 needs charge; off-diagonals need an external
azimuth.** [2512.16985, Sec. 1: "the inclusive correlator is blind to the angular momentum structure of the process
and to crucial physical information"]; [2512.16985, Sec. 2.3: "For a vector current, tensors from odd representations
cannot appear in the energy correlator although they are in general present in the charge correlators"]; the J = 1
energy–charge structures [2512.16985, Sec. 3.3: "Importantly, they are instead proportional to the difference of quark
charges."] and vanish for an unpolarised source; [2512.16985, Sec. 2.1: "From a phenomenological perspective,
sensitivity to Φ requires an external reference frame."] (for a boosted W in tt̄ the top or beam directions would
supply it: reader C, inference); [2512.16985, Sec. 4: "obtaining the one-point correlator requires information from
the spinning two-point correlator"]. Caveat (reader C): finite hadron masses allow a J = 1 energy term suppressed by
Λ²_QCD/Q². One-point correlators of conserved charges are IR safe, with a parity-even a_D (rank 2) and a parity-odd
b_D (rank 1): [2407.12082, p. 4: "In the case of the energy correlator, one has bE = 0 and aE = −3/2"]. Proposal:
[2407.12082, p. 9: "A promising context to perform such measurements at the LHC is in semi-leptonic"] tt̄, and
[2407.12082, p. 9: "In the same way the energy density can be used to extract the W spin density matrix"]; no LHC
study, detector effect or separation power is given.

**C.2 Energy flow is robust to hadronisation, charge flow is not.** W⁺ → ud̄ in Pythia8: [2407.12082, p. 5: "the
fitted aE parameter without the hadronization is aE = −1.232 ± 0.003"]; [2407.12082, p. 5: "compatible with bQ =
−0.475 ± 0.001"] after the shower, ≈ −0.237 at hadron level (read from Fig. 1 inset, approximate); [2407.12082, p. 6:
"Since pions have equal charge and isospin, measuring only pions would lead to a symmetric electric charge
distribution."]; the baryon part depends on a string parameter [2407.12082, p. 6: "set to the default value of 0.081 in
Fig. 1, which leads to bB = −0.128 ± 0.001"]. Spinning energy ratios: [2512.16985, Sec. 3.1: "The hadronization effect
is at most a few percent in the whole range."]; baryon-sensitive energy–charge pieces: [2512.16985, Sec. 3.3: "large
nonperturbative corrections are observed"]. [2308.00746, p. 2: "Correlators of E are infrared and collinear safe,
while correlators of Q suffer from infrared divergences in gapless theories."]

**C.3 Precision on boosted bosons is for the unpolarised part.** At NLO, [2612.07378, p. 4: "The hard matrix element H
is the only part sensitive to the polarization"] in the back-to-back limit. Boosted Z jets: [2601.20923, abstract: "the
feature is controlled by Sudakov resummation, not a Breit-Wigner-like structure in the Z decay"], but [2601.20923,
Sec. 2.1: "For the rest of this work, we will consider only the unpolarised 0 contribution"] although [2601.20923,
Sec. 2.1: "We thank Anjie Gao for pointing out that the 2 term does not generically vanish for a boosted Z, though it
exhibits broadly the same behaviour as the 0 term."]; Herwig and Pythia differ by up to 20% at parton level and agree
after hadronisation; the method is stated to apply to the W, not studied. In top jets the W peak is a candle for
m_t/m_W with shifts [2311.02157, Suppl.: "In every instance, we find that effects are less than 300 MeV — indeed they
are mostly of the order 100 MeV."]; nothing on W polarisation (reader C). The review: [2506.09119, BSM searches:
"kinematics on the celestial sphere, they preserve polarization information"]; the one-point anisotropy [2506.09119,
one- and two-point correlators: "To our knowledge, it has not been precisely measured, nor has there been much
theoretical attention to"]. The dedicated hadronic-W papers (2207.03511, 2610.38688) have reading notes in
`literature/notes/`; the latter is cited for [2512.16985, Sec. 2.6: "The different functional form can be used to
discriminate the polarizations of an electroweak boson"].

**C.4 Shower spin and powers n ≠ 1.** [2103.16526, Sec. 3.1: "Configurations that do not involve an intermediate gluon
have vanishing spin correlations."]; reader C infers that the W spin enters only through the hard decay matrix
element at this order. [2506.09119, light-ray operators: "An experimentalist can measure arbitrary generic powers of the
energy"], but E^k with k ≠ 1 has an anomalous dimension and is only bounded, −3/2 ≤ a_{E^k} ≤ 3 (2407.12082, reader C).

*Open (C).* No study of W polarisation from energy flow in top jets or semileptonic tt̄ (proposals only); no in-situ
calibration against leptonic W bosons or the parent top; no quark/antiquark separation power of jet charge or charge
correlators in the sources read; no detector-level spinning EEC; no MPI study at the angles that carry the spin.

### D. BSM and SMEFT

**D.1 Which operators reach the W state from top decay linearly.** [2510.23372, Sect. 2: "while O 𝜑𝑡 𝑏 induces a
right-handed vector coupling and O𝑏𝑊 and O𝑡𝑊 contribute as left-handed and right-handed tensor couplings,
respectively."]; [2210.09330, Sect. 3: "The effect of Qϕq, 33 is to rescale the SM value of the tW b vertex"]. At
O(Λ⁻²), m_b → 0, operators normalised with y_t g_W: [1404.1264, Eq. 188: "=0.689 − 0.039CtW + 0.0007CtG"] for F_0,
[1404.1264, Sect. V.A: "F+ vanishes at tree level even if anomalous tbW couplings are present"], C_tG entering at NLO
and [1404.1264, Sect. V.A: "enhanced by a factor of ∼ 4 due to its mixing into OtW"] from 2 TeV. V_R and g_L give
[2610.04971, Sect. II.C: "no linear sensitivity to VR and depend"] in the decay rate and W helicity fractions (linear
terms only in bW off-diagonals, which vanish when either spin is traced), g_R interferes linearly. The W-direction
analysing power moves linearly, the lepton's does not: [2210.09330, Sect. 3: "The spin analyzing power of the W b pair
is modified at the cuW, 33 v 2 /Λ2 level"], [2210.09330, Sect. 3: "contribution to the lepton spin analyzing power of
order 10−3 or less"]. Phases: [1707.05393, Sect. 2: "determined by the relative phases between VR and gL and between VL
and gR , respectively."]; ATLAS 8 TeV [1707.05393, Abstract: "95% CL on the ratio of the complex coupling parameters
Re gR /VL ∈ [−0.12, 0.17] and"] Im g_R/V_L ∈ [−0.07, 0.06]. ATLAS 13 TeV, 140 fb⁻¹, dim6top, columns
expected/observed profiled then individual: Re c_tW [2510.23372, Table 7: "& \([-0.03, +0.17]\) & \([-0.12, +0.26]\)
& \([+0.10, +0.26]\) & \([+0.02, +0.34]\)"], Im c_tW [2510.23372, Table 7: "& \([-0.04, +0.07]\) & \([-0.10,
+0.13]\) \ & \([-0.03, +0.07]\) & \([-0.08, +0.12]\)"]; c_φtb and c_bW are [2510.23372, Sect. 9: "Reduced fit: WCs
that are dominated by quadratic dependencies"]. EDM limits on Im parts are tighter one at a time, e.g. c_tW^I
[1802.07237, Table 5: "&$[-8.1,\,8.1]\cdot 10^{-3}$&($d_e$)&\quad$[-2.4,\, 4.5]$"], but [1802.07237, App. indicative
constraints: "In a global setting, collider constraints on the CPV Wilson coefficients are therefore necessary to bound
unconstrained directions in the parameter space."]. HL-LHC bW projection (statistical, needs Λ_b): [2610.04971,
Sect. 6: "Re(gR ) ∈ [−0.021, 0.021], Im(gR ) ∈ [−0.13, 0.13]."]

**D.2 tt̄ production operators reach the spin correlations.** [2210.09330, Sect. 5.1: "the effect of ctG is
approximately ten times larger than the effect of"] four-quark operators, [2210.09330, Sect. 5.1: "without modifying
the SM values of each top’s polarization, Bi and B̄j"]; four-quark quadratic terms are almost always important; an
m_tt̄ > 600 GeV cut gains a factor 10. Bounds on the g_s-normalised O_tG (CMS 36 fb⁻¹, Run-3 projection, SMEFiT):
[2210.09330, Table 4: "$\mathcal O_{tG}$ & $[-0.18,0.18]$ & $[-0.03,0.04]$ & $[0.00, 0.11]$"]. Dimension-six effects
lower the SM entanglement (2203.05619). CP-odd: [1508.05271, Sect. 4.2: "show that C(n, r) − C(r, n) is the most
sensitive spin correlation observable to search for a top-quark chromo-electric dipole moment"]; lepton-based tt̄
spin observables are [1508.05271, Sect. 3.2: "not affected by anomalous couplings from top-quark decay if these
couplings are small, i.e., if a linear approximation is justified."]. The trace distance between density matrices on
the CMS high-mass bin gives a μ_t bound comparable to cross sections (2501.03311). CMS combined fit, individual,
linear expected/observed, then linear+quadratic: Re c_tW [2504.02958, Table E.2: "\ctwre$/\Lambda^2$ & $[-0.16, 0.15]$
& $[-0.30, 0.03]$ & $-0.13$ & $[-0.15, 0.15]$ & $[-0.26, 0.03]$ & $-0.11$"], Re c_tG [2504.02958, Table E.3:
"\ctgre$/\Lambda^2$ & $[-0.17, 0.16]$ & $[-0.27, 0.07]$ & $-0.09$ & $[-0.15, 0.17]$ & $[-0.19, 0.07]$ & $-0.07$"],
without spin or top-decay inputs and with CP-even operators only (129 coefficients).

**D.3 Dibosons give the method for CP-odd off-diagonals.** [2604.21857, Sect. 1: "interference with CP-even BSM
amplitudes results in a real contribution to the matrix element, while interference with CP-odd BSM amplitudes
produces purely imaginary ones,"]; WZ Asimov limits on c_W, c_W̃ from the full matrix [2604.21857, App. A: "&
$[-0.087,\;+0.089]$ & $[-0.270,\;+0.264]$"]. In pp → WW the spin observables add little to the cross section
(2307.09675 Sect. 5.2).

*Open (D).* No source computes SMEFT effects on the single-W matrix in tt̄, on W–W or W–top correlations, or on CP-odd
W–W observables (reader D infers: production operators via the tt̄ matrix, c_tW via the decay); the explicit V_R, g_L,
g_R ↔ c_φtb, c_bW, c_tW map with normalisations is in no source read (0811.3842 listed); no LHC global fit with CP-odd
top operators; no NLO for off-diagonal W elements; nothing on the hadronic W with EFT.

### E. Tools

- **Production ρ in MG5 (2510.17730).** [2510.17730, Abstract: "In this work, we present the first automated and
  general-purpose tool for computing spin-density matrices for arbitrary scattering processes at the tree level."]:
  normalised ρ per event in the LHE record, but [2510.17730, App. B.2: "for now the code only allows selecting up to 2
  particles for this option"]; rotation-free boosts to a user frame; [2510.17730, Sec. 2.3: "density matrix is not a
  Lorentz-invariant quantity, care must be taken when comparing its components"]; MG5 spinor phases differ from
  FeynCalc; no decays, NLO or SMEFT yet; planned for MG5_aMC 3.8.0. The t–W⁻ example (A.5) suggests a W from a top
  decay can be selected (reader E, inference; the syntax is not given).
- **MadSpin2 (2609.02794).** Contracts production and decay density matrices; per-event weights per helicity block
  (diagonal and interference); [2609.02794, App. A.3: "Since the polarisation fractions are not Lorentz invariant, the
  user has to pick a reference frame when using this option, by using frame_id"] (default partonic c.m.); semileptonic
  tt̄ needs `@` groups, else fully leptonic and hadronic events appear; [2609.02794, Sec. 2.2: "One should note that
  this method is not fully NLO accurate for several reasons, namely it is based on LO decay matrix elements"];
  [2609.02794, App. A.2: "An option set outside its modes is usually accepted by the parser and then simply never read
  — with no warning."]; validation [2609.02794, Sec. 5.3: "〈cos θℓn+ cos θℓn− 〉 = +0.03654 ± 0.00056, corresponding to
  Cnn = 0.329 ± 0.005, in agreement with the NLO SM prediction of 0.326 ± 0.002"]; SMEFT interference samples decay
  with spin correlations, which change the c_tG shape by up to 25%. Whether a W inside `t > w+ b` gets polarisation
  weights, and in which frame, is not stated (reader E).
- **SMEFTsim 3.0 (2012.11343).** LO only; [2012.11343, Sec. 8.2.2: "Complete results truncated at O(Λ−2 ) can be
  obtained with the syntax NP<=1 NPˆ2<=1,"]; MwScheme recommended for W processes; Re/Im parts for complex
  coefficients since v3.0.
- **Reweighting (2406.14620).** [2406.14620, Sec. 2: "In the latter case, only the sum of the SMEFT predictions over
  all helicity configurations is correct."]; [2406.14620, Sec. 5: "By default, Madspin does not recompute this ratio for
  reweighted events, introducing artificial biases"]: SMEFT effects in top decay need decay chains in the hard process
  or MadSpin2 interference samples (reader E).
- **Others.** MG5 polarised external legs (1912.01725, note); vibegraph (README, `selection.md`): LO, polarised
  external legs, no polarised intermediate resonances, no MadSpin-style decays, fast SMEFTsim reweighting. Sherpa
  (2310.14803) and POWHEG polarised VV were not read in this round.

*Open (E).* No documented way to obtain the density matrix (or polarisation weights) of a W that is an intermediate
resonance of a top decay; no ρ at NLO or after the shower; showers' use of LHE spin information not addressed.

### Contradictions between sources and conventions to watch
1. **Sign of C and the entanglement marker.** Δ = −C_nn + |C_kk + C_rr| − 1 > 0 (2003.02280; 2406.03976 as
   −C33 + |C11 + C22| − 1) versus Δ_E = C_nn + |C_rr + C_kk| > 1 (2409.11067, C as measured from the analysers);
   MadSpin2 writes C_nn = +9⟨cos θ_n⁺ cos θ_n⁻⟩, opposite to the usual −9 (reader E remark, to check).
2. **D means different things.** tr[C]/3 (2003.02280; ATLAS D = −3⟨cos φ⟩), D̃ = (C_nn − C_rr − C_kk)/3
   (2409.11067), D ≡ (Δ⁻ + 1)/3 (2210.09330), the opening-angle D = −0.237 cited in 1005.5382, and L3's
   decay-plane coefficient in 1 + D cos 2Δφ (hep-ex/0501036).
3. **Level and region.** ATLAS particle level 340–380 GeV with a model-dependent bound; CMS dilepton parton level
   345–400 GeV with β_z < 0.9 and η_t; the review quotes the ATLAS preprint −0.547, not the published −0.537.
4. **Analysing powers.** Down-type quark 0.966 (NLO partons, hep-ph/0205023; used by 2409.11067) versus α_q̄′ = 0.93
   cited by 1005.5382, which matches the jet values 0.938/0.933 (*inference*). W analysing power at tree level: 0.41
   in 1005.5382 (m_t = 175 GeV) versus 0.39 (2401.10988) and 0.394 (2210.09330); *inference*: (m_t² − 2m_W²)/(m_t² +
   2m_W²) gives 0.41 at m_t = 175 and 0.394 at 172.5 GeV, so the input mass explains it.
5. **NLO hadronic powers disagree** between 1401.3021 (footnote 6) and hep-ph/0205023 for the bare u quark and the
   Durham soft jet; unresolved (reader B).
6. **One-point anisotropy normalisation.** a_E = −3/2 at LO (2407.12082, review's a_2) versus −1/2 (2512.16985,
   2612.07378: factor 3, bounds −1/2 ≤ a_E ≤ 1).
7. **2407.12082 internal.** Fig. 1 insets give b_B ≈ −0.256 and b_I ≈ −0.027, the text −0.128 and −0.013 for the same
   sample (reader C; unresolved).
8. **O_tG normalisation and signs.** g_s in O_tG for 2210.09330 and 2501.03311; none in dim6top (1802.07237);
   1404.1264 uses y_t g_W and y_t g_s. MadSpin2 writes the SMEFTsim operator with g_s [2609.02794, Sec. 6.4: "gs L̄3
   σµν T A t R H̃ Gµν"] but the SMEFTsim manual defines it without [2012.11343, Sec. 3.4: "Q_{tG}& (\bar Q \s^{\mu\nu}
   T^a t) \tilde H G_{\mu\nu}^a"] (opened in the source; the UFO decides). SMEFTsim and dim6top differ in sign for
   ctW, ctG, cbW [2012.11343, App. E.1: "opposite sign conventions for the definition of covariant derivatives."].
   No bound here is converted between conventions.
9. **Re c_tW best fits on opposite sides of zero:** ATLAS single top (2510.23372, individual [+0.02, +0.34]) versus
   CMS combined (2504.02958, observed [−0.30, 0.03], H → γγ-driven per its Fig. 11).
10. **Post-decay averaging.** 2401.10988 finds t and W⁻ separable after the full t̄-decay integration (threshold);
    2307.06991 notes that dropping the cos θ_W cut *does not always* give a separable state, in the context of its
    calibration region; *inference*: region-dependent, not settled by either source.
11. **Negativities of 2×2 and 2×3 systems are not comparable** [2401.10988, Sec. 6: "In general, the normalisation of
    the negativity N is not the same for a qubit-qubit and qubitqutrit system."].
12. **Frames.** tt̄ helicity basis {k, r, n} (Bose–Einstein flip in 2409.11067); beam basis (z beam, x toward the ring
    centre, 2512.17557); W spin along the W in the top rest frame (1005.5382); diboson c.m., k along the W⁺
    (2302.00683); MG5 rotation-free boosts, θ from the lab axis (2510.17730); MadSpin2 default partonic c.m.
13. **Smaller internal issues** (readers A2, C, D): 2302.00683 gives 6 and 5.6 for ZZ at the HL-LHC, and 900 GeV
    against a 500 GeV bin edge; 2307.06991's Fig. 3 caption calls the near-threshold W⁺W⁻ region boosted; 2308.00746
    inverts its abstract's like-/opposite-sign wording; 2501.03311 prints its μ_t interval with modulus bars.

## Consequences for the analysis

**(a) Has a correlation or entanglement persisting through the top decays been observed? No.** No source reports a
measurement of t–W or W⁺W⁻ spin correlation or entanglement from tt̄; 2401.10988 calls such tests not yet performed
(A.5). Proposed (2307.06991): dilepton, LO parton level, efficiency 0.12, 10% systematic, indicator λ₁ of the partial
transpose calibrated on a nearby region; θ_W is the angle of the W in its parent-top rest frame to the quantisation
axis; m_tt̄ in GeV; quotes in A.5:

| pair | cuts | basis | L (fb⁻¹) | λ₁ | expected (stat only) |
|---|---|---|---|---|---|
| t–W⁻ | m_tt̄ ≤ 390, β ≤ 0.9, cos θ_W ≥ 0.3 | beamline | 139 | −0.092 ± 0.009 | 7.0σ (9.8σ) |
| t–W⁻ | m_tt̄ ≥ 800, abs(cos θ_t) ≤ 0.6, cos θ_W ≤ −0.3 | helicity | 139 + 250 | −0.108 ± 0.016 | 5.0σ (6.1σ) |
| W⁺W⁻ | m_tt̄ ≤ 390, β ≤ 0.9, cos θ_W⁺ ≥ 0.3, cos θ_W⁻ ≤ −0.3 | helicity | 139 + 250 | −0.0059 ± 0.004 | 4.0σ (4.5σ) |

The W⁺W⁻ case is the weakest and the only W–W number, and it uses two leptonic W bosons. The only measured joint
W⁺W⁻ spin quantities are LEP's (A.6): L3's 1.2% CL against no correlation and DELPHI's ρ̄_TT, ρ̄_LT, ρ̄_LL, both
projections with the hadronic W read through folded angles. *Inference:* a t–W or W⁺W⁻ measurement in semileptonic
tt̄ with a hadronic W would be the first of its kind, and no published estimate of its sensitivity exists.

**(b) Frames, bases and phase-space requirements that keep the effect from averaging out.** Every averaged result is
a fictitious state whose entanglement proves only that some sub-state is entangled (2407.01672), so frame, axes, bins
and averaging go with each number.
- tt̄: threshold m_tt̄ < 390–400 GeV with β_z(tt̄) < 0.9 enriching gg and the singlet (2406.03976, 2307.06991); there
  the singlet is rotationally invariant [2307.06991, Sec. 4.1: "The reason for these bases being equivalent is that the
  spin-singlet state is rotationally invariant"], but forward tops need the beam basis (|cos θ| > 0.7, 2512.17557).
  High mass: m_tt̄ > 800 GeV with |cos θ| < 0.4 (2409.11067) or ≤ 0.6 (2307.06991, 2305.07075), helicity basis, full
  matrix or D̃ (D fails there). Never inclusive in the top angle (A.2).
- Post-decay: the cut on the W direction in its parent-top rest frame relative to the quantisation axis is essential
  (A.5); a half-space cut halves the negativity, full integration removes it, fixed-radius cones are orientation
  independent and can be combined (2401.10988).
- Single W: off-diagonal (interference) elements need the azimuth about the W axis measured from an external reference;
  integrating it leaves the diagonal only (1005.5382 footnote 3; DELPHI; 2512.16985 for correlators). The T and N axes
  need a spin reference: the top polarisation in single top, the partner top in tt̄ (inference, readers A2, D).

**(c) Hadronic W polarimetry: what it can and cannot give.**
- Without quark/antiquark identification only |cos θ*| is accessible: f_L versus f_T, the rank-0 and rank-2
  (alignment) part; the rank-1 part (f₊ − f₋, vector polarisation) is lost (2610.27346, 2008.04318, 2604.16218 App. B;
  DELPHI: in ℓνqq̄ only 5 of 9 diagonal and 9 complex off-diagonal joint elements are measurable even in principle).
  Energy-only correlators at any N carry the same rank-0/2 information; rank 1 needs a charge-type detector
  (2512.16985, 2407.12082).
- Rank 2 is limited by containment and grooming: AUC 0.6875 for an ideal tagger, 0.660 with R = 0.8 containment, and
  no cut more than doubles f_L (2610.27346). The W charge is lost in the jet; in semileptonic tt̄ the lepton charge
  fixes it (*inference*, not stated by a source read here).
- Rank 1 needs a down-type tag: charm tagging (ε_c > 0.95 needed to beat the kinematic method in tt̄ QI, operating
  points 30–40%; 2310.17696), jet charge (+4.0%/6.7% in power; 2407.07147), ML with PID (+20%/40% at 50%/20%
  efficiency, particle level; 2407.01663), or parity-odd charge flow, whose Pythia value falls from −0.475 (shower) to
  ≈ −0.24 (hadron level, read from Fig. 1 inset, approximate) and depends on string parameters (2407.12082). The
  ultimate analyser is the d̄ quark (κ = 0.966 at NLO); the kinematic optimal top polarimeter gives 0.64 at LO,
  0.57–0.59 at NLO (1401.3021).
- No boosted hadronic W/Z polarisation is measured at the LHC (resolved only: ATLAS 1612.02577) and generators model hadronic decays at LO only (2612.04515):
  an in-situ calibration against leptonic W bosons or the parent top has no precedent in these sources.

**(d) SMEFT operators worth studying with W density matrices and W–W / W–top correlations** (95% CL, Λ = 1 TeV, each
source's convention, not converted):
1. Re c_tW (↔ g_R): linear in F_0, F_L and in the W-direction analysing power; ATLAS profiled [−0.12, +0.26]
   (2510.23372), CMS combined observed [−0.30, 0.03] (2504.02958).
2. Im c_tW (↔ Im g_R, CP-odd): linear only through phases between W helicity amplitudes, i.e. off-diagonal and normal
   terms that need a spin reference; ATLAS [−0.10, +0.13] (2510.23372), 8 TeV Im g_R/V_L [−0.07, 0.06] (1707.05393),
   electron EDM one at a time [−8.1, 8.1]·10⁻³ (1802.07237).
3. Re c_tG: linear and dominant in tt̄ correlations (≈ 10× four-quark, polarisations unchanged), reaching t–W and W–W
   through the tt̄ matrix (*inference*, reader D); CMS spin 36 fb⁻¹ [−0.18, 0.18] (g_s-normalised, 2210.09330), CMS
   combined observed [−0.27, 0.07] (2504.02958).
4. Im c_tG (CEDM): linear in C(n,r) − C(r,n) (1508.05271); neutron EDM one at a time [−6.9, 6.9]·10⁻³ (1802.07237).
5. Colour-octet four-quark operators: linear in C_ij (VV) and B_k + B̄_k (AV), quadratic terms often leading
   (2210.09330).

Not targets for shape observables: c_φQ^(3) (normalisation only), c_φtb and c_bW (quadratic only in W-only
observables for m_b → 0; 2610.04971, 2510.23372), semileptonic four-fermion operators (leptonic W only; 1404.1264).
Methods: trace distance (2501.03311), imaginary off-diagonals for CP-odd operators (2604.21857). No source computes
any of these effects on the W matrices of tt̄; that computation (decay chains with dim6top or SMEFTsim) comes first.

**(e) Generator truth references** (details in E). The MG5_aMC density mode (2510.17730: production ρ of ≤ 2
particles per event, LHE, user frame) and MadSpin2 (2609.02794: helicity-block weights in the `frame_id` frame,
semileptonic tt̄ by `@` groups, SMEFT interference samples) are the candidates, both LO in the spin information and
without ρ after the shower; MG5 polarised legs and vibegraph polarise external legs only; SMEFT samples use SMEFTsim
with decay chains, not MadSpin v1, when reweighted. Two hands-on tests decide: MG5 accepting a top-decay W in
`particle_in_density_matrix`, and MadSpin2 writing W polarisation weights that sum to the nominal (reader E).

## Summaries
Per-source summaries (what was done, results with quotes and locations, answers to the subtopic questions) are in the
reader files, one section per source starting with its id: [A1](vpol-iteration5/reader_A1.md),
[A2](vpol-iteration5/reader_A2.md), [B](vpol-iteration5/reader_B.md), [C](vpol-iteration5/reader_C.md),
[D](vpol-iteration5/reader_D.md), [E](vpol-iteration5/reader_E.md). Each file also has *Cross-source observations*
and *Gaps*; reader D adds *Operators ranked for this analysis*.

| source | short title | year | reader |
|---|---|---|---|
| 2402.07972 | Entanglement and Bell violation at colliders (review) | 2024 | A1 |
| 2003.02280 | Entanglement and quantum tomography with top quarks | 2020 | A1 |
| 2311.07288 | ATLAS: observation of entanglement with top quarks | 2023 | A1 |
| 2406.03976 | CMS: observation of entanglement in tt̄ (dilepton) | 2024 | A1 |
| 2409.11067 | CMS: polarisation, spin correlation and entanglement in lepton+jets | 2024 | A1 |
| 2512.17557 | CMS: tt̄ state in the helicity and beam bases | 2025 | A1 |
| 2407.01672 | Optimising entanglement and Bell violation in tt̄ (fictitious states) | 2024 | A1 |
| 2507.15949 | Critique of collider Bell tests | 2025 | A1 |
| 1005.5382 | W polarisation beyond helicity fractions in top decays | 2010 | A2 |
| 2402.14725 | Full quantum tomography of top decays | 2024 | A2 |
| 2307.06991 | Post-decay entanglement in tt̄ | 2023 | A2 |
| 2401.10988 | A closer look at post-decay tt̄ entanglement | 2024 | A2 |
| 2302.00683 | Bell inequalities and entanglement in weak-boson production | 2023 | A2 |
| hep-ex/0501036 | L3: W-pair spin and decay-plane correlations | 2005 | A2 |
| 0908.1023 | DELPHI: correlations of W-pair polarisation states | 2009 | A2 |
| hep-ph/0205023 | QCD-corrected spin analysing power of jets in top decay | 2002 | B |
| 1401.3021 | Better hadronic top polarimetry | 2014 | B |
| 2407.07147 | Analytical insights on hadronic top polarimetry (jet charge) | 2024 | B |
| 2407.01663 | Hadronic top polarimetry with ParticleNet | 2024 | B |
| 2008.04318 | Polarisation of boosted hadronic W with substructure (p_θ) | 2020 | B |
| 2610.27346 | Pretraining for hadronic W polarisation tagging; information limits | 2026 | B |
| 2612.04515 | ML polarisation tagging of hadronic bosons: roadmap | 2026 | B |
| 2305.07075 | Entanglement and Bell inequalities with boosted tt̄ | 2023 | B |
| 2310.17696 | Entanglement and Bell violation in semileptonic top decays | 2023 | B |
| 2608.21982 | Down-type jet identification in fully hadronic tt̄ | 2026 | B |
| 2604.16218 | Tomography of semileptonic h → VV* at higher orders | 2026 | B |
| 2506.09119 | Energy correlators: theory to experiment (review) | 2025 | C |
| 2407.12082 | One-point correlators of conserved and non-conserved charges | 2024 | C |
| 2512.16985 | Energy correlators of spinning sources | 2025 | C |
| 2612.07378 | Spinning energy correlators at NLO | 2026 | C |
| 2601.20923 | High-precision heavy-boson-jet substructure with EECs | 2026 | C |
| 2308.00746 | Energy correlators taking charge | 2023 | C |
| 2311.02157 | The W as a standard candle to reach the top | 2023 | C |
| 2103.16526 | Spin correlations in final-state parton showers | 2021 | C |
| 1802.07237 | LHC Top WG: SMEFT interpretation conventions (dim6top) | 2018 | D |
| 1404.1264 | EFT top decay at NLO QCD | 2014 | D |
| 1508.05271 | tt̄ spin correlation and polarisation observables with new physics | 2015 | D |
| 2203.05619 | Quantum SMEFT tomography of tt̄ | 2022 | D |
| 2210.09330 | Entanglement and top spin correlations in SMEFT at NLO | 2022 | D |
| 2307.09675 | New physics through entanglement in diboson production | 2023 | D |
| 2501.03311 | Trace distance between density matrices for new-physics searches | 2025 | D |
| 2604.21857 | CP-violating SMEFT off the diagonal (WZ tomography) | 2026 | D |
| 2610.04971 | Anomalous Wtb couplings via bW spin correlations (HL-LHC) | 2026 | D |
| 1707.05393 | ATLAS: Wtb vertex from triple-differential t-channel rates, 8 TeV | 2017 | D |
| 2510.23372 | ATLAS: EFT from quadruple-differential t-channel rates, 13 TeV | 2025 | D |
| 2504.02958 | CMS: combined EFT interpretation (Higgs, EW, top, jets) | 2025 | D |
| 2609.02794 | MadSpin2: spin-entangled decays via density matrices | 2026 | E |
| 2510.17730 | Automated spin-density matrices in MG5_aMC | 2025 | E |
| 2012.11343 | SMEFTsim 3.0 | 2020 | E |
| 2406.14620 | LHC EFT WG: SMEFT predictions, reweighting and simulation | 2024 | E |

## Reading list
Second round, at most 15, ranked by the gap each closes for the analysis, from the readers' *candidates not read* and
the list set of `selection.md` (verdict `list` in `candidates.md` unless noted). Format: source (year; origin) — the
gap it closes — sections to read.

1. 2401.06854, *Entanglement autodistillation from particle decays* (2024; ref. of 2401.10988 and 2402.14725) — the
   post-decay density-operator formalism behind 2307.06991 and 2401.10988, needed to compute t–W and W–W states of
   our tt̄ (A open) — formalism, tW examples.
2. 0811.3842, *A minimal set of top anomalous couplings* (2008; moved to the list set) — the explicit V_R, g_L, g_R ↔
   c_φtb, c_bW, c_tW map with normalisations, missing from every source read (D open) — operator map.
3. DELPHI, Eur. Phys. J. C 54 (2008) 345 (not in candidates; ref. [1] of 0908.1023) — all nine single-W
   density-matrix elements at LEP2 with W → qq̄: how the off-diagonals were reached despite the quark ambiguity
   (A, B open) — method, hadronic-W treatment.
4. 1702.08309, ATLAS Wtb vertex structure at 8 TeV (not in candidates; ref. [40] of 2402.14725) — measured azimuthal
   asymmetries equivalent to the off-diagonal single-W elements (A.4) — asymmetry definitions, results.
5. 2307.13783, *Isolating semi-leptonic H → WW* decays for Bell inequality tests* (2023; reader B) — the c-tagged
   s-jet hadronic analyser that 2302.00683 assumes ideal: rank-1 access in practice (B open) — tagging, analysing power.
6. 1706.05868, CMS jet charge at 8 TeV (2017; reader C) — measured jet-charge distributions versus κ: the
   quark/antiquark separation available for rank 1 (C open) — results versus κ, systematics.
7. 2607.25034, *Quantum detection of CP violation in the tt̄ system: tomography* (2026) — decay-side CP-odd
   tomography in tt̄, the closest to CP-odd W observables (D open) — observables, operators.
8. 2505.11870, *Quantum tomography beyond the leading order* (2025; reader A1) — higher-order bias of tomography
   (A.7) — method, size of corrections.
9. 2605.13250, *Determining the spin-analyzing powers via invariants of the spin correlation matrices* (2026) — an
   analysing-power calibration from invariants: candidate for in-situ hadronic calibration (B, C open) — method.
10. 2606.16365, *Determining the spin density matrix via its rank* (2026) — reduced-parameter, frame-independent
    tomography (A open) — method.
11. 2605.00819, *W-boson helicity fractions in top decay with dimension-six and dimension-eight SMEFT* (2026) — the
    latest W-helicity SMEFT dependence, quadratic and dim-8 terms (D) — results.
12. 2105.00006, SMEFiT combined fit (2021; reader D) — global bounds quoted by 2210.09330 and 2307.09675 (D) —
    top-sector bounds.
13. 2402.13864, CMS energy correlators in jets and α_s (2024; moved to the list set) — unfolding and systematics model
    of a CMS EEC measurement (C open) — unfolding, systematics.
14. 2601.20933, *Precision jet substructure of boosted boson decays with energy correlators* (2026; reader C) —
    companion of 2601.20923; whether polarisation terms are kept (C.3) — polarisation, W.
15. 2310.14803, *Polarised cross sections for vector boson production with Sherpa* (2023; moved to the list set) —
    polarised templates beyond MG5, and whether intermediate resonances can be polarised (E open) — method.

Also relevant, not ranked: 1509.05190 (ATLAS jet charge), 2409.12687 (ALICE EEC), 2311.05220 (POWHEG polarised VV, not
in candidates), 2008.11743 (SMEFT@NLO, not in candidates), 1008.3869 (Zhang–Willenbrock decay operators, not in
candidates), 2506.19951 (NLO EW h → WW* QI), 2603.03689 (CMS gluon-polarisation correlations in jets), the
CP-tomography papers 2607.25029, 2608.12463, 2607.28761, and the HEPData records of 2409.11067 and 2512.17557 (the
per-coefficient values this survey quotes only from figures).

## Coverage
- **Routes** (`candidates.md`, *Routes and counts*; `scope.md`, *Method of discovery*): INSPIRE metadata over 383
  routes, 349 searches (topic phrasings sorted by citations and by date, reviews, collaboration searches for CMS, ATLAS
  and the LEP experiments, targeted gap searches) and 34 reference or citation lists of the seeds and the most cited
  papers (e.g. references of 2402.07972: 224 harvested, 60 in scope; papers since 2025 citing 2311.07288: 295, 111 in
  scope), with a completeness pass on recent citing papers. The targeted gap searches returned almost nothing new.
- **Counts.** 4239 records harvested, 2912 failed the content classifier, 1328 candidates (incl. the vibegraph
  README): 56 proposed for reading, 689 listed, 583 excluded. The user approved 50 for the first round: seven moved to
  the list set (2506.19951, 2004.11381, 2402.13864, 2201.08393, the L3 1998 jet-charge paper, 0811.3842, 2310.14803)
  and 2401.10988 added. Read: A1 8, A2 7, B 11, C 8, D 12, E 4. 32 existing reading notes (and one mapping note) were
  listed, not reread.
- **Exclusions** (grouped from the reason column): generic EEC or energy-flow QCD (157) and EEC for α_s (16); other
  top-sector BSM (56); generic or superseded generator releases (49, e.g. PYTHIA, SHERPA, Herwig manuals); hadron or
  flavour physics (30); lepton/photon-collider BSM (23); nucleon spin (20); top-Higgs CP (14); heavy ions (14);
  astro/cosmo (12); other quantum systems (11); leptonic or vertex-based asymmetries (11); others ≤ 9 each. Highly
  cited foundations (Peres, Horodecki, Wootters, CHSH, MG5, PYTHIA 8.2, Warsaw basis) are listed, not excluded; every
  candidate has a verdict.
- **Gaps of this round.** The dedicated EEC hadronic-W papers (2207.03511, 2610.38688) were not reread (notes exist);
  LEP single-W full matrices, ATLAS 8 TeV azimuthal asymmetries, jet-charge measurements and the Sherpa/POWHEG
  polarised tools were not read; per-coefficient tt̄ values exist only as figure readings; no source covers the
  hadronic W in post-decay entanglement, SMEFT in the tt̄ W matrices, or a top-decay W as a generator density-matrix
  target.

## Checks
- **Quotes.** Every `[id, location: "quote"]` of this file was extracted per source into a scratch file and checked
  with `quotecheck.py` against `literature/.cache/<id>/text.txt` and `src/*.tex` of that source only. The reader files
  were checked the same way, section by section (50 sections).
- **Statements opened at their location** (context read in the cached text), all supported as worded here:
  post-decay tests not yet performed (2401.10988 Sec. 1); the W-direction requirement (2307.06991 Sec. 5) and the
  W⁺W⁻ 4.0σ (Sec. 4.3); CMS 6.7σ at m_tt̄ > 800 GeV, |cos θ| < 0.4, with D insensitive there (2409.11067 §9); beam
  basis > 3σ for |cos θ| > 0.7 (2512.17557); m_tt̄ < 400 GeV and β_z < 0.9 (2406.03976 §3); DELPHI's partial
  measurability (0908.1023 Sec. 1); no odd J in energy correlators of a vector current (2512.16985 Sec. 2.3); L = 1
  coefficients vanish without charge identification (2604.16218 App. B); no linear V_R in W helicity fractions,
  linear terms only in bW off-diagonals (2610.04971 Sect. II.C); W-b analysing power linear in c_uW (2210.09330
  Sect. 3); ≤ 2 particles in ρ (2510.17730 App. B.2); `frame_id` (2609.02794 App. A.3); semileptonic tt̄ as venue
  (2407.12082 p. 9); ε_c > 0.95 (2310.17696 App. E); hadronic W as ideal down-type analyser (2302.00683 Sec. 1);
  post-decay t–W proposal in the review (2402.07972 §8.2); SMEFTsim sign convention (2012.11343 App. E.1) and Q_tG
  without g_s (Sec. 3.4); quark-prong worth (2610.27346 Sec. 6.4). Scope narrowed where noted: 2612.04515's
  fully-leptonic sentence is about polarised dibosons and VBS; 2307.06991's not-always-separable remark is about its
  calibration region.
