# C. Energy flow and energy correlators

Reader file for subtopic C of the survey `vpol-iteration5` (scope: `scope.md`). Eight sources, read from the full
texts in `literature/.cache/<id>/` (LaTeX source for tables and equations, figures looked at with the figure tool).
Notation of each source is kept in its own section; conventions differ between sources (see Cross-source
observations). Values only in figures are marked figure-only.

## 2506.09119 — Energy Correlators: A Journey From Theory to Experiment (Moult, Zhu; review, 2025)
- relevance: medium (definitions, tracks, experimental landscape; little on W spin); read (section titles): Theory meets
  practice; The one and two-point energy correlators; Light-ray operators (energy to a power); The physics of the
  collinear limit; Non-perturbative power corrections; Detector functions; pp colliders; The strong coupling constant;
  The top quark mass; Beyond the Standard Model searches; Spin physics with energy correlators.

**What it is.** A long theory review. Definitions: the one-point energy correlator EC(n) is the energy-weighted cross
section, normalised by sigma_tot Q, of particles in direction n; for e+e- (conserved electromagnetic current) its form
is fixed to (1/4pi)[1 + a_2(Q^2)(cos^2 theta − 1/3)], theta the angle between n and the current polarisation vector,
with perturbative a_2 = −3/2 + 18 alpha_s/(4pi) + ... (Basham et al.). The two-point EEC is the sum over pairs of
E_a E_b/(sigma_tot Q^2) delta(z − (1 − cos chi_ab)/2), z = (1 − cos theta)/2 in the source rest frame; it obeys the
energy (integral of EEC = 1) and momentum (integral of 2z EEC = 1, massless only) sum rules; at Born level EEC =
(delta(z) + delta(1 − z))/2. Projected N-point correlators fix the largest pairwise distance x_L and integrate the
rest of the shape; their ratio (E3C/EEC) removes the classical scaling and cancels part of the non-perturbative
corrections. Higher-point (three-point) correlators are parametrised by (R_L, xi = R_S/R_M, phi).

**Energy powers n ≠ 1.** The review treats E^n weights as light-ray operators of non-integer (continuous) spin: the
light transform of twist-2 operators gives detectors acting as sum over k of (k^0)^(−2−J_L) delta^2(Omega_n − Omega_k),
which are non-local; the experimentalist can tune the power freely. The review does not spell out collinear safety for n ≠ 1 (that statement, an anomalous dimension for
non-conserved E^k, is in 2407.12082). The only measurement with n ≠ 1 mentioned is CMS's <E^2 E^2> in pp and PbPb,
which shows a different scaling law. Non-integer point (nu-point) correlators are defined algorithmically and were
studied on CMS open data.

**Tracks.** Track functions T_q(x), T_g(x) (energy fraction into charged hadrons) map IR detectors to UV ones; for a
one-point correlator on tracks only the first moment T(1) enters as a matching coefficient; for the two-point
correlator the second moment T(2) enters the contact term at n1 = n2. Their RG evolution is non-linear in central
moments (sigma(4) mixes into sigma(2)^2, sigma(5) into sigma(3)sigma(2)); ATLAS measured the track function and the
mixing. The EEC on tracks in e+e- is computed at N4LL (back-to-back) and N2LL (collinear) with about 4% theory
uncertainty in the bulk (caption of the uncertainty figure). Charge-separated correlators <E+E-> and <E+E+> show enhanced
small-angle opposite-charge correlations, as expected from string breaking.

**Top/W/heavy resonances.** On a boosted Z jet the two-point correlator has a peak at the angle set by the boson
mass; its shape is a boosted Sudakov (back-to-back limit of the rest-frame EEC) and is therefore precisely
calculable; but the angle converts to a mass only through the boson energy. For the top, the three-point correlator in
the squeezed limit shows the W peak, used as a standard candle (mt in units of mW); a feasibility study found ±0.3 GeV
with full HL-LHC under optimistic assumptions.

**Spin.** Energy correlators are functions on the celestial sphere and therefore keep polarisation information; the
review cites the hadronic-W polarisation application of Ricci and Riembau (2207.03511, triple gauge couplings
delta g_1Z and lambda_gamma; the EEC distinguishes longitudinal from transverse where the total rate cannot). LHC jets
are typically unpolarised; gluon spin shows as a cos(2phi) modulation in the squeezed EEEC from linearly polarised
intermediate gluons, below 5% because g→gg and g→qqbar cancel. Parton-shower spin correlations (Collins–Knowles,
Herwig; PanScales with NLL validation, 2103.16526) are validated against light-ray-OPE resummation. In e+e-, the
azimuthal EEC in the back-to-back limit probes the Collins function. Nothing on the spin density matrix of a decaying
W beyond the BSM paragraph.

**Experimental practice.** Measurements listed: ALEPH archival re-analysis (tracks), HERA, CMS, ALICE, STAR in pp,
ALICE pPb, ALICE and CMS PbPb. Inside jets at the LHC the correlator is measured on tracks inside anti-kT jets; the
universal behaviour is regained for theta << R. CMS measured E3C/EEC in jets with 1410 ≤ pT ≤ 1784 GeV (highest bin)
and extracted alpha_s(mZ) = 0.1229 +0.0040 −0.0050. The full-event TEEC on particles has not been measured at a hadron
collider. The review gives no detail on unfolding or on the systematic budgets of these measurements.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| one-point EC anisotropy a_2 (vector current) | a_2 = −3/2 + 18 alpha_s/(4pi) + ... | perturbative | e+e-, theta to current polarisation | One and two-point correlators | "which agrees with the conformal collider bounds" |
| measurement status of one-point a_2 | not precisely measured | — | — | One and two-point correlators | "To our knowledge, it has not been precisely measured, nor has there been much theoretical attention to" |
| energy power as a tunable parameter | arbitrary powers of energy measurable; non-local light-ray operators | — | — | Light-ray operators | "An experimentalist can measure arbitrary generic powers of the energy" |
| track one-point matching | first moment T(1) only | — | one-point on tracks | Detector functions, Eq. 150 | "Here we see that the first moment of the track functions appear as the matching coefficients." |
| projected N-point definition | x_L = largest distance, shape integrated | — | — | pp colliders | "we fix the largest angular distance between two detectors in the correlator" |
| ratio of projected correlators | removes classical scaling, cancels part of NP corrections | — | — | pp colliders | "removes the classical scaling component; Second, it cancels some of the non-perturbative corrections to the observables" |
| CMS alpha_s from E3C/EEC | alpha_s(mZ) = 0.1229 +0.0040 −0.0050 | total as quoted | jets, 13 TeV | Strong coupling, hadron colliders | "0.0050, which is ∼ 4% accuracy" |
| CMS jet pT of scaling plot | 1410–1784 GeV | — | Fig. CMS scaling | pp colliders | "GeV ≤ pT ≤ 1784 GeV was chosen" |
| <E^2 E^2> measured by CMS | different scaling law than <EE> | — | pp and PbPb | Nuclear collisions | "the use of different detector operators gives rise to a different scaling behavior" |
| TEEC on particles at hadron colliders | not measured | — | full event | pp colliders | "has not been measured at a hadron-hadron collider when it is calculated" |
| EEC on tracks, theory accuracy | about 4% | pert. + NP | LEP energies, bulk | Strong coupling, e+e- colliders (figure caption) | "An accuracy of ∼ 4% is achieved throughout the bulk of the distribution" |
| top mass via W standard candle | ±0.3 GeV | stat+syst, optimistic | full HL-LHC | Top quark mass | "It was found under optimistic assumptions that an uncertainty of ±0.3 GeV" |
| mass peak needs boson energy | angular scale, not mass scale | — | boosted Z | Top quark mass | "However, this simplicity comes with a cost, namely that we extract an angular scale, instead of a mass scale." |
| polarisation kept by correlators | qualitative | — | hadronic W/Z | BSM searches | "kinematics on the celestial sphere, they preserve polarization information" |
| gluon-spin modulation in EEEC | below 5% | — | jets, squeezed limit | Spin physics | "Numerically, the effects are below the 5% level due to cancellations between g → gg and" |
| LHC jets unpolarised | qualitative | — | — | Spin physics | "High-energy jets at the LHC are typically unpolarized." |
| shower spin correlations | azimuthal modulations | — | — | Broader impact on QCD phenomenology | "Gluons in the parton shower induce spin correlations, which manifest in azimuthal" |

**Relation to other sources.** The one-point a_2 = −3/2 + 18 alpha_s/(4pi) is the same coefficient as a_E in
2407.12082 (−3/2 + 9alpha_s/(2pi)) and corresponds to a_E = −1/2 in the factor-3 normalisation of 2512.16985. The
boosted-Z peak is 2601.20923; the W candle is 2311.02157; the charged correlators are 2308.00746; the shower spin
correlations are 2103.16526. The spinning correlators of 2512.16985/2612.07378 postdate the review (June 2025) and are
not in it.

## 2407.12082 — One-point correlators of conserved and non-conserved charges in QCD (Riembau, Son, 2024)
- relevance: high (one-point energy and charge flow of a polarised W: the definitions our hadronic polarimetry uses);
  read: all (pp. 1–9).

**What was done.** One-point correlators <D_n> of a detector measuring a quantum number omega_i of particles in
direction n (Eq. 1), in a state made by a chiral current J_h = eps_h^mu qbar gamma_mu P_L q. The density matrix of the
correlator in the vector rest frame is fixed by Lorentz invariance (Eq. 10): <D_n>_hh' = <D>/(4pi) [delta_hh' +
a_D((eps_h·n)(eps_h'*·n) − delta_hh'/3) − i b_D eps_ijk eps*_h',i n_j eps_h,k], with a_D the parity-even and b_D the
parity-odd coefficient, independent of the helicities. Total charges for W+ → u dbar: <E> = mW, <Q> = 1, <I> = 1,
<B> = 0. LO and NLO a_D, b_D computed (Table I); compared with MadGraph e+ nu_e → W+ (only plus helicity produced,
spin along the beam) showered and hadronised with Pythia8, 2.5 M events, statistical errors only. Fits of a_D, b_D as
functions of cos theta between W spin axis and detector.

**Definitions answered (Q1).** One-point correlators of conserved charges (energy, electric charge, isospin, baryon
number) are argued perturbatively IR safe: collinear safety because a conserved charge is preserved in a collinear
splitting; soft safety because soft radiation averages to zero in the ensemble (vector-like gauge coupling, w_q =
−w_qbar). Two-point correlators of conserved charges at separated directions are collinear safe; soft safety requires
one detector to annihilate the soft sector: energy–charge <E Q> is IR safe, charge–charge <Q Q> and isospin–baryon are
soft-sensitive. Non-conserved detectors (E^k, k ≠ 1) develop anomalous dimensions and are not calculable, but obey
positivity: −3/2 ≤ a_{E^k} ≤ 3 for any real k ≥ 0, and complete monotonicity in k (Hausdorff moment constraints),
which constrain low-k (k = 0: particle number) from high-k data. Jet charge Q_kappa (Field–Feynman, pT^kappa weighted)
is recalled as the event-by-event analogue; the correlator is instead an ensemble average, which is what makes it IR
safe.

**Results.** At LO a_E = −3/2, b_E = 0; isospin a_I = a_E, b_I = 0; baryon a_B = 0, b_B = −3B_q (B_q = 1/3); electric
charge a_Q = a_I, b_Q = b_B/2 (Table I has the one-loop corrections). The parity-odd b_Q is the charge-flow handle
that separates the quark from the antiquark direction: in the W+ rest frame the dbar (positive helicity) and u
directions carry different charge densities. With parton shower only: a_E = −1.232 ± 0.003, a_I = −1.335 ± 0.005,
a_Q = −1.334 ± 0.005, b_Q = −0.475 ± 0.001, b_B = −0.939 ± 0.001. Hadronisation and weak decays: isospin is broken by
K0 mixing (b_I = −0.013 ± 0.002, <I> = 1.023 ± 0.0007); the baryon asymmetry is strongly reduced and depends on the
Lund diquark parameter StringFlav:probQQtoQ (b_B = −0.128 ± 0.001 at the default 0.081, roughly linear in it between
about 0.04 and 0.16); strangeness <S> = 0.043 ± 0.001 and b_S = −1.66 ± 0.002 appear non-perturbatively. Pions alone
would give a symmetric charge density: the hadron-level charge asymmetry comes from baryons and kaons. The figure
insets (P.S.+hadr. fits, figure-only, Fig. 1) give a_E = −1.221 ± 0.002, a_Q = −1.33 ± 0.02, b_Q = −0.237 ± 0.005,
a_I = −1.33 ± 0.02, b_I = −0.027 ± 0.005, b_B = −0.256 ± 0.002. The inset b_B and b_I differ from the text values
(−0.128, −0.013) for the same sample; the source does not explain it (inference, not checked: a normalisation
difference between text and inset; the test is to refit the Fig. 1 points). a_{E^k} versus k (figure-only, Fig. 3):
≈ −0.78 at k = 0, ≈ −1.22 at k = 1, ≈ −1.45 at k = 5 (read from Fig. 3, approximate), approaching the free-fermion
bound −3/2 at large k; hadronisation barely changes it.

**For the survey.** The paper proposes semileptonic ttbar as the LHC place to measure <D>, a_D, b_D of the hadronic W
and states that the energy density extracts the W spin density matrix (citing 2207.03511). It gives the analysing
structure (a_D for the rank-2, b_D for the rank-1 part) but no LHC study, no detector effects, no separation power.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| a_E, b_E at LO | a_E = −3/2, b_E = 0 | — | W+ → u dbar, rest frame | p. 4 | "In the case of the energy correlator, one has bE = 0 and aE = −3/2" |
| a_E, PS only | −1.232 | ± 0.003 stat | Pythia8 PS, no hadronisation | p. 5 | "the fitted aE parameter without the hadronization is aE = −1.232 ± 0.003" |
| a_I, a_Q, PS only | a_I = −1.335, a_Q = −1.334 | ± 0.005 stat each | Pythia8 PS | p. 5 | "aI = −1.335±0.005 and aQ = −1.334±0.005" |
| b_Q, PS only | −0.475 | ± 0.001 stat | Pythia8 PS | p. 5 | "compatible with bQ = −0.475 ± 0.001" |
| b_B, PS only | −0.939 | ± 0.001 stat | Pythia8 PS | p. 5 | "observed to be bB = −0.939 ± 0.001 with parton shower only" |
| b_I, hadron level | −0.013 | ± 0.002 stat | Pythia8 PS+hadr. (K0 mixing) | p. 5 | "predicted to be bI = −0.013 ± 0.002 by the Pythia8 simulation" |
| b_B, hadron level | −0.128 | ± 0.001 stat | probQQtoQ = 0.081 | p. 6 | "set to the default value of 0.081 in Fig. 1, which leads to bB = −0.128 ± 0.001" |
| b_S, hadron level | −1.66 | ± 0.002 stat | Pythia8 | p. 6 | "The asymmetry is observed to be bS = −1.66 ± 0.002." |
| pions give no charge asymmetry | qualitative | — | hadron level | p. 6 | "Since pions have equal charge and isospin, measuring only pions would lead to a symmetric electric charge distribution." |
| W helicity in the test sample | only plus helicity | — | e+ nu_e → W+ | p. 4 | "only the plus helicity is produced" |
| large-k limit of a_{E^k} | approaches unitarity bound | — | Fig. 3 | p. 7 | "For large k, data tends to saturate the unitarity bound." |
| proposed LHC venue | semileptonic ttbar | — | — | p. 9 | "A promising context to perform such measurements at the LHC is in semi-leptonic" |
| link to W spin density matrix | energy density extracts it | — | cites 2207.03511 | p. 9 | "In the same way the energy density can be used to extract the W spin density matrix" |
| IR safety of <Q Q> | soft-sensitive | — | two-point | p. 3 | "correlators are sensitive to the soft radiation" |

**Relation to other sources.** The one-point form is the N = 1 case of 2512.16985 (there a_E is normalised to −1/2 at
LO, footnote 4 of 2512.16985). The parity-odd b_D is the J = 1 spinning structure that 2512.16985 shows is absent from
energy-only correlators. The <E Q> IR-safety argument is used and extended in 2512.16985 Sec. 3.3. The E^k positivity
is the same structure as the review's E^n light-ray operators.

## 2512.16985 — Energy Correlators of Spinning Sources (Riembau, Son, 2025; JHEP 08 (2026) 047)
- relevance: high (the decomposition of the full angular dependence of 1-, 2- and N-point correlators of a spinning
  source in Wigner-D functions; what each correlator can see of the source density matrix); read: Secs. 1, 2.1–2.6,
  3.1, 3.3, 4 (sum rules, statements), 5.

**What was done.** The density matrix of the N-point energy correlator for a state made by a current of spin J_S,
<E_n1 ... E_nN>_hh', is split into 2N − 3 internal angles z_ij (fixing the rigid body of detectors) and three Euler
angles (Phi, Theta, phi) orienting it (Eqs. 3–5). All Euler-angle dependence is Wigner-D matrices D^J_{h'−h, m'−m}
with J ≤ 2J_S; all dynamics is in spinning correlators H^J_{h'−h,m'−m}(z_ij). Positivity of the hadronic tensor
(unitarity, positive energy) bounds them (generalised Hofman–Maldacena/ANEC bounds), with pure spin states on the
boundary. QCD results: NLO (order alpha_s) inclusive and spinning EEC of a vector current with endpoint terms; spinning
energy–charge correlators for a chiral current; sum rules linking N- to (N−1)-point correlators channel by channel.
Validation: MadGraph + Pythia8 e+e- (EEC) and e+ nu_e → W (energy–charge, 20 M events), statistical errors only.

**Conventions.** z = (1 − n1·n2)/2. One-point hadronic tensor normalised so that −1/2 ≤ a_E ≤ 1 (factor 3 from the
usual convention, footnote 4). Two-point canonical frame: z-axis along n1 + n2, separation along x (Eq. 33); Theta =
polar angle of the detector axis to the spin quantisation axis, phi = azimuth of the pair about its own axis, Phi =
azimuth of the source spin structure. Unpolarised two-point correlator (Eq. 37): <E E> = EEC(z)/(4pi) [1 +
a^(2,0)(z)((3/2) sin^2 Theta − 1) − (3/4) a^(2,2)(z) sin^2 Theta cos 2phi], a^(2,0) = c − b/2, a^(2,2) = b.

**What a correlator can tell about the source density matrix (Q3).** (i) Integrating over the Euler angles leaves only
the inclusive EEC(z): all spin information is lost in the usual measurement. (ii) For a vector source and energy
detectors, only J = 0 and J = 2 appear: the EEC (and the one-point energy flow) sees the rank-0 and rank-2 (tensor,
alignment) parts of the density matrix, not the rank-1 (vector polarisation, parity-odd) part. Caveat in the source:
finite hadron masses give a J = 1 energy-energy component suppressed by Lambda_QCD^2/Q^2 (footnote 10), and the
momentum sum rule is violated at that order through the J = 1 one-point energy flow, which the source says could be
observable in polarised W decays, in particular the c sbar channel (Sec. 4). (iii) The rank-1 part
appears only for distinct detectors such as energy–charge <E_n1 Q_n2>, where J = 1 structures are proportional to
q_q − q_qbar (difference of quark charges) and vanish for an unpolarised source; the J = 2 energy–charge structures
are proportional to q_q + q_qbar. (iv) Diagonal elements depend on Theta (and phi); the off-diagonal (interference)
elements need the azimuth Phi, which requires an external reference frame, e.g. a boosted source or the production
plane. (v) For the one-point correlator the off-diagonal photon elements are proportional to a_E e^(±2iPhi) sin^2 Theta
(Eq. 20).
(vi) For a source of spin J_S the number of spinning correlators is bounded by J_S, independent of N; N = 1 has one
J = 2 structure, N = 2 two (|m| = 0, 2), N = 3 is the first that potentially contains all five. (vii) Sum rules: the one-point angular
structure a_D can only be reconstructed from the spinning two-point correlator. Boosted sources: Eq. 43 maps rest-frame
correlators to any boost (rescaling lambda^3 per detector); the boosted one-point correlator of transverse vs
longitudinal states has different functional forms, which discriminate the polarisation (citing Gao–Lee–Zhang
2610.38688).

**QCD results.** LO (Born) spinning correlators sit only at z = 0 and z = 1 (H^c = −delta(z)/4, H^b = −delta(1−z)/4,
free-fermion points); the bulk starts at order alpha_s, so the ratios a^(2,m)(z) of Eq. 61 are order-alpha_s^0 in the
bulk and alpha_s-independent. Endpoint ratios are fixed by the hard matrix element (factorisation), giving
a^(2,0)(0) = −1/2, a^(2,2)(0) = 0, and (figure-only, Fig. 5) a^(2,0)(1) ≈ 0.25, a^(2,2)(1) ≈ −0.5 (read from Fig. 5,
approximate). Hadronisation changes the ratios by at most a few percent over the whole range (PS-only vs PS+hadr.),
because numerator and denominator probe the same angular scale; the LO-vs-shower difference in a^(2,0) in the bulk is
≈ 0.05–0.1 (read from Fig. 5, approximate), attributed to missing order-alpha_s/pi terms. Spinning correlators are not
positive definite and need larger samples than the inclusive EEC. Energy–charge: J = 2 ratios (a^(2,0), a^(2,1),
a^(2,2), Eq. 75) agree with hadron-level Pythia with small NP corrections; J = 1 energy–isospin vanishes to per-cent
level; J = 1 energy–charge pieces sensitive to baryon number have large NP corrections, only qualitative agreement.
Flow UV → IR: free quarks lie on the line a^(2,0) + (3/2) a^(2,2) = −1/2; free pions (low q^2) at other vertices; WZW
three-pion states at the third vertex.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| inclusive EEC loses source spin | qualitative | — | Euler-angle integrated | Sec. 1 | "the inclusive correlator is blind to the angular momentum structure of the process and to crucial physical information" |
| Euler-angle dependence fixed | Wigner-D only | — | any N | Sec. 1 | "The dependence on the Euler angles is universal and fully constrained by symmetries, captured entirely in Wigner D-matrices." |
| off-diagonal elements need Phi | interference terms | — | — | Sec. 2.1 | "Φ probes the spin structure of the source and contributes only through interference terms in the density matrix" |
| Phi needs external frame | qualitative | — | — | Sec. 2.1 | "From a phenomenological perspective, sensitivity to Φ requires an external reference frame." |
| one-point: single structure | J = 2 only | — | N = 1, vector | Sec. 2.1 | "For N = 1, corresponding to the case of the one-point energy correlator, there is a single spinning structure with J = 2." |
| odd J absent for energy | J = 1 only with charges | — | vector current | Sec. 2.3 | "For a vector current, tensors from odd representations cannot appear in the energy correlator although they are in general present in the charge correlators" |
| number of structures | bounded by J_S, independent of N | — | spin-J_S source | Sec. 2.5 | "so the number of spinning correlators is bounded by JS and independent of" |
| normalisation convention | factor 3 vs literature | — | a_E bounds −1/2..1 | Sec. 2.3, fn. 4 | "This normalization differs by a factor of 3 from the standard convention in the literature" |
| polarisation discrimination after boost | different functional form | — | boosted one-point | Sec. 2.6 | "The different functional form can be used to discriminate the polarizations of an electroweak boson" |
| endpoint ratios set by LO | hard matrix element | — | z → 0, z → 1 | Sec. 2.4/3.1 | "is well approximated by the leading order result" |
| hadronisation on spinning ratios | at most a few percent | — | e+e-, Pythia8 | Sec. 3.1, Fig. 5 | "The hadronization effect is at most a few percent in the whole range." |
| inclusive EEC LO vs data | order 30% deviations | — | e+e- | Sec. 3.1 | "whose comparison with data shows order ∼ 30% deviations" |
| statistics of spinning EEC | larger variance | — | — | Sec. 3.1 | "the spinning correlators are not positive definite and their variance is larger than the inclusive ones" |
| J = 1 needs polarised source | vanishes if unpolarised | — | energy–charge | Sec. 3.3 | "If we were to measure such correlator in an unpolarized state, then the J = 1 part of the correlator would vanish due to the antisymmetry of the tensor." |
| J = 1 structures ∝ charge difference | q_q − q_qbar | — | Born, Eq. 71 | Sec. 3.3 | "Importantly, they are instead proportional to the difference of quark charges." |
| proposed system | W decays | — | — | Sec. 3.3 | "this could be measured, together with the one-point charge correlators as pointed out in [62], is in W boson decays" |
| sample size for E–Q | 20 M events | — | e+ nu_e → W | Sec. 3.3 | "the simulation used for Fig. 7 contains now 20 million events" |
| soft cut harmless | mild energy cut keeps mean | — | E–Q correlators | Sec. 3.3 | "imposing a lower energy cut on the hadrons does not affect the mean value provided the cut is sufficiently mild" |
| J = 1 energy–isospin | zero at per-cent level | — | Pythia8 | Sec. 3.3 | "This prediction can be explicitly verified in the numerical simulation, in which it holds true at the per-cent level." |
| baryon-sensitive pieces | large NP corrections | — | J = 1 energy–charge | Sec. 3.3 | "large nonperturbative corrections are observed" |
| one-point needs spinning two-point | sum rule | — | — | Sec. 4 | "obtaining the one-point correlator requires information from the spinning two-point correlator" |
| existing data usable | e+e- | — | — | Sec. 5 | "can be used in order to measure the spinning energy correlators of Fig. 5 and the J = 1 energy-charge correlators" |

**Relation to other sources.** Generalises 2407.12082 (one-point, J = 1 charge structure b_D) to N points; its LO
ratios are corrected at NLO by 2612.07378. 2601.20923 keeps only the rank-0 (unpolarised) part of the boosted-Z EEC
and says the rank-2 part extends naturally; this paper gives that rank-2 structure. Its collinear-limit discussion
(transverse spin h = m, gluon helicity-flip operator) is the same physics as the gluon-spin cos 2phi modulation of the
review and 2103.16526.

## 2612.07378 — Spinning Energy Correlators at Next-to-Leading-Order in QCD (Riembau, Son, Song, 2026)
- relevance: medium-high (precision of the spinning EEC ratios of a vector current); read: all (5 pp. + supplement
  headings).

**What was done.** Complete analytic NLO (order alpha_s^2) spinning EECs H^c, H^b and inclusive H^1 for a vector
current (massless QCD; RR via reverse unitarity, IBP, differential equations; RV via FeynArts/FeynCalc), validated
against EVENT2 with 10^12 samplings, and the spinning ratios a^(2,0), a^(2,2) (same definitions as 2512.16985 Eq. 37)
evaluated at mu = q with alpha_s = 0.1181.

**Results.** At LO the alpha_s cancels in the ratios (scale-independent); NLO introduces the first scale dependence.
NLO corrections to a^(2,0) are significant and move the prediction toward the Pythia8 shower+hadronisation result of
2512.16985; a^(2,2) gets only a mild correction. Collinear limits (Eq. 6): a^(2,0)(z → 0) ≈ −1/2 + (alpha_s/2pi)
(14C_A + 15C_F + 2n_f T_F)/30, a^(2,2)(z → 0) ≈ (alpha_s/2pi)(−C_A + 2n_f T_F)/45 (partial cancellation); a^(2,2)
becomes non-zero in the collinear limit at NLO through the twist-2 gluon helicity-flip operator. Back-to-back limits
receive no order-alpha_s correction and, argued to all orders at leading power, stay at (1/4, −1/2): the soft and
jet functions are polarisation-blind; only the hard function sees the polarisation. Scale flow 5–100 GeV traced in the
positivity triangle (Figs. 4–5), mild. Mentions application to polarised electroweak bosons (Gao–Lee–Zhang
2610.38688). No hadronisation or experimental study.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| LO ratios scale-free | qualitative | — | vector current | abstract | "At leading order, the cancellation of the strong coupling in these ratios makes the perturbative QCD prediction independent of the energy scale" |
| NLO moves a^(2,0) toward MC | qualitative | — | Fig. 3 | p. 3–4 | "reduce the discrepancy between the LO predictions and the Monte Carlo (MC) results after parton showering and hadronization" |
| a^(2,2) at NLO | mild correction | — | Fig. 3 | p. 4 | "indicating good perturbative convergence" |
| collinear a^(2,2) | partial cancellation | — | Eq. 6 | p. 4 | "where the opposite relative signs in the (2, 2) component lead to partial cancellations" |
| back-to-back limits | no order-alpha_s correction; all orders at leading power | — | z → 1 | p. 4 | "receive vanishing corrections at O(αs ). It can be argued that this is true to all orders in perturbation theory and at leading power in the back-to-back limit." |
| back-to-back values | (1/4, −1/2) | — | leading order in tau | p. 5 | "fixed at (1/4, −1/2) at leading order in τ" |
| polarisation only in hard function | qualitative | — | back-to-back factorisation | p. 4 | "The hard matrix element H is the only part sensitive to the polarization" |
| one-point a_E across energies | near −1/2 + O(alpha_s) | — | NLO, factor-3 normalisation | p. 5 | "remains close to its extremal value, aE ∼ −1/2+O(αs ), over a broad range of energies" |
| link to EW bosons | cites 2610.38688 | — | — | p. 2 | "This framework was recently applied to polarized electroweak gauge bosons [20]." |

**Relation to other sources.** Corrects the LO ratios of 2512.16985 (Fig. 5 there showed the LO-vs-shower gap in
a^(2,0)). The back-to-back statement (polarisation only in the hard function) is the same factorisation that
2601.20923 boosts to get the heavy-boson peak.

## 2601.20923 — High precision heavy-boson-jet substructure with energy correlators (Holguin, Moult, Pathak, Procura, Sule, 2026)
- relevance: high for the W-peak feature and precision (unpolarised only); read: Secs. 1, 2.1 (polarisation
  decomposition), 3.2–3.3, 5.

**What was done.** The EEC on boosted hadronic Z jets in pp (Z-tagged jets, pT-weighted, Delta R) and in e+e- → ZZ →
hadrons + l+l-, factorised at leading power in MZ/pT and R into the production tensor and a Lorentz-invariant EEC shape
function of an off-shell Z decay; the rest-frame shape function (known from e+e- at the Z pole) is boosted. Predictions
at N3LL′ with leading NP effects (Collins–Soper kernel from lattice), compared with Herwig 7.3 and Pythia 8.3 (Rivet),
and with OPAL Z-pole data boosted directly. Extension to three-point correlators and SCET dihadron factorisation for
three-body decays (top).

**Results for the survey.** The peak at chi ~ M/pT is not a Breit–Wigner but the boosted Sudakov (back-to-back) region
of the rest-frame EEC; z_peak ≈ 1/gamma^2 independent of the boost; non-perturbative effects are largest at the peak,
the left slope is most perturbatively controlled. Herwig and Pythia differ by up to 20% at parton level and agree at
hadron level (both tuned to Z-pole data); boosted OPAL data cover both generators within its uncertainty. The pp
factorisation requires R ≤ 0.4 and pT > 600 GeV in their tests; at lower pT the peak is misaligned through the hard
pT spectrum. About 4% fake Z jets (no tagger) produce a power-law background, modelled. Polarisation: the 1⊗1 spin
structure decomposes into 0 ⊕ 1 ⊕ 2; only the unpolarised 0 is kept; the footnote (after A. Gao) states the 2 term
does not vanish for a boosted Z but behaves like the 0 term. The method is stated to apply equally to W and Higgs; the
paper does not study W. EECs on charged particles need only low moments of track functions.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| origin of the peak | Sudakov, not Breit–Wigner | — | boosted Z | abstract | "the feature is controlled by Sudakov resummation, not a Breit-Wigner-like structure in the Z decay" |
| accuracy | N3LL′ | — | pp Z jets and e+e- ZZ | abstract | "We provide predictions at N3 LL′ accuracy for both pp Z-tagged jets and e+ e− di-Z production" |
| shower-model spread | up to 20% at parton level; agree at hadron level | — | e+e- → ZZ, sqrt(s) = 930 GeV | Sec. 3.2, Fig. 4 | "Notably, Herwig and Pythia exhibit very good agreement once hadronisation is included, despite differing by as much as 20% at parton level." |
| OPAL-boosted prediction | generators inside band | experimental, propagated | pp, Fig. 8 | Sec. 3.2 | "mostly sit within the propagated uncertainties around the Sudakov peak" |
| peak position | z_peak ≈ 1/gamma^2 | — | on-shell two-body | Sec. 3.3 | "to find zpeak ≈ 1/γ 2 which holds independently of the magnitude of the boost" |
| NP effects location | largest at the peak | — | — | Sec. 3.3 | "non-perturbative effects in the distribution are expected to be largest at the" |
| validity of pp factorisation | R ≤ 0.4, pT > 600 GeV | — | vs generators | Sec. 3.3 | "we found this limit to be physically realised for R ≤ 0.4" |
| fake Z jets | about 4% | — | no tagger, two leading jets | Sec. 3.2 | "Approximately 4% of selected jets fall into this category." |
| polarisation kept | unpolarised 0 only | — | Sec. 2.1 | Sec. 2.1 | "For the rest of this work, we will consider only the unpolarised 0 contribution" |
| rank-2 term | non-zero for boosted Z | — | footnote 1 | Sec. 2.1 | "We thank Anjie Gao for pointing out that the 2 term does not generically vanish for a boosted Z, though it exhibits broadly the same behaviour as the 0 term." |
| applicability to W | stated, not studied | — | colour singlets | Sec. 1 | "the approach presented here can be equally well applied to other jets of other heavy colour singlet resonances such as the Higgs and the W" |
| tracks | low track-function moments | — | — | Sec. 1 | "EECs can be computed directly on charged-particle final states, requiring only minimal input from low moments of track functions" |

**Relation to other sources.** Same object as the boosted correlators of 2512.16985 Sec. 2.6 (Eq. 43) restricted to
the rank-0 part; the polarisation-blind soft/jet functions of the back-to-back limit (2612.07378) are why the rank-0
peak shape is universal. The two-body W peak inside top jets is what 2311.02157 uses as a candle; 2601.20923 says the
peak shape there is controlled by the same soft function.

## 2308.00746 — Energy Correlators Taking Charge (Lee, Moult, 2023)
- relevance: medium (charge-separated energy correlators inside jets; not about spin); read: all (Letter, 5 pp.).

**What was done.** Generalised energy correlators <E_R1(n1) ... E_Rk(nk)> where each detector measures the energy flux
of hadrons with quantum number R (here positive or negative charge), and E_Q (energy times charge, a C-odd detector).
New non-perturbative inputs: joint track functions T^{+−}(x, y) (energy fractions into positive and negative hadrons),
whose moments enter factorisation; RG of the joint moments computed (non-linear). Joint track functions extracted from
Pythia; NLL predictions for quark (up-type) and gluon jets at pT = 1 TeV compared with Pythia.

**Results.** Hadronisation enhances small-angle correlations between opposite-sign hadrons relative to like-sign
(<E+E−> vs <E+E+>); up-type quarks put more energy into positive hadrons; <E_Q E_Q> scales like dsigma/dtheta ~
theta^−2 (vs theta^−1 for EEC) because of cancellations; the three-point <E_Q E_Q E_Q> is C-odd: zero for gluons,
nearly opposite for up- and down-type quarks. <E_R E_R'> probes T^{+−}(1,1), <E_Q E_Q> the asymmetric moment
T^asy(2). Results are sensitive to the NP inputs; string vs cluster comparison left open. Note: the body text has the
like-/same-sign wording inverted relative to the abstract (abstract: opposite-sign enhanced). No numbers on quark vs
antiquark discrimination; no spin.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| opposite-sign enhancement | qualitative (Fig. 1) | — | up-type jets, 1 TeV | abstract | "the strong interactions introduce enhanced small angle correlations between opposite-sign hadrons, relative to like-sign hadrons" |
| up-quark charge flow | more energy to + hadrons | — | Pythia joint track fn. | Fig. 2 caption | "The distribution shows that up type quarks deposit more of their energy into positively charged hadrons." |
| <E_Q E_Q> scaling | theta^−2 | up to logs | up-type jets | p. 4 | "they scale like dσ/dθ ∼ θ−2 up to logarithmic corrections, instead of the familiar dσ/dθ ∼ θ−1 of energy correlators" |
| C-odd three-point | zero for gluons | — | — | p. 4 | "This correlator is a C-odd observable, giving precisely zero for gluons, and close to opposite results for up-type and down-type quarks" |
| moments probed | different moments per observable | — | — | p. 3 | "different observables probe different moments of the joint track function" |
| IR safety | Q correlators IR divergent in gapless theories | — | — | p. 2 | "Correlators of E are infrared and collinear safe, while correlators of Q suffer from infrared divergences in gapless theories." |
| E_Q detector | C-odd | — | — | p. 2 | "acquiring a sign under charge conjugation" |
| NP sensitivity | sensitive | — | — | p. 4 | "We have found that our results are sensitive to the nonperturbative inputs" |

**Relation to other sources.** Here charge detectors are made collinear-safe by weighting with energy (E_Q, E_R);
2407.12082 instead uses pure conserved-charge detectors in a one-point correlator, which are IR safe without joint
track functions. <E_Q E_Q> is a charge–charge correlator, soft-sensitive in the sense of 2407.12082 but tamed by the
energy weight.

## 2311.02157 — Using the W as a Standard Candle to Reach the Top (Holguin, Moult, Pathak, Procura, Schöfbeck, Schwarz, 2023/2025)
- relevance: high for W features in top jets and shower/hadronisation sensitivity; read: all incl. Supplemental
  Material.

**What was done.** Three-point energy correlator T(zeta, zeta_S, zeta_A) on the leading jet per hemisphere of top
events (anti-kT, R = 1.0, 1.2, 1.5; R = 1.2 shown), angles zeta_ij = Delta eta^2 + Delta phi^2, weights pT,i pT,j pT,k /
pT,jet^3; zeta = average of the two longest sides, zeta_S a cut on the shortest side, zeta_A on the asymmetry. Large
zeta_S selects the hard three-body top decay (peak zeta_t ~ mt^2/pT^2); small zeta_S (squeezed) reveals the W peak
zeta_W ~ mW^2/pT^2. W candle: W(zeta) = T(zeta, 0, ∞)/EEC, a ratio that cancels leading NP effects. mt = mW sqrt(C
zeta_t/zeta_W) + power corrections, C generator-dependent. Monte Carlo: Herwig 7.3 (dipole and angular-ordered), 7.2,
Pythia 8.3, Vincia 2.3; polynomial peak fits; Run 2 pseudodata of 52000 top jets (CMS Run 2 top-jet-mass sample).

**Results.** zeta_t/zeta_W is nearly pT-independent and PDF-independent; hadronisation, MPI and PDF shifts of the
extracted mt are ≲ 200 MeV and mostly consistent with zero; per-generator hadronisation shifts +169 ± 290 (Herwig 7.3
dipole), +72 ± 261 (Herwig 7.3 A.O.), −181 ± 313 (Pythia 8.3), −138 ± 328 MeV (Vincia 2.3); all studied effects
< 300 MeV, mostly ~100 MeV, FSR scale ~200 MeV. Shower model: Herwig 7.3 angular-ordered differs from dipole showers by
~2% in zeta_t/zeta_W (earlier Herwig 7.2: 3%), attributed to the perturbative (LO-decay, shower-approximated NLO)
description of the top decay, not hadronisation. Statistical precision: ~1 GeV or better with present luminosity,
better than ~300 MeV at HL-LHC. Residual pT slope gives D = 0.1 ± 0.05. Can be computed on tracks. The W peak has no
Gamma-like cutoff, so its NP robustness relies on the ratio. Nothing on W polarisation: the W peak position is set by
the W boost in the top frame, and the paper does not discuss the angular (helicity) structure of the W decay.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| observable aim | mt/mW | — | three-point EEC on top jets | abstract | "which directly accesses the dimensionless quantity mt /mW" |
| W peak appears in squeezed configs | zeta_W ~ mW^2/pT^2 | — | small zeta_S | p. 2 | "corresponding to the inclusion of more squeezed triangle configurations, a peak at the angular scale of the W" |
| W has no NP cutoff | qualitative | — | — | p. 2 | "for the W there is no such cutoff" |
| NP and PDF shifts | ≲ 200 MeV | stat + fit, conservative | Pythia, pT bins of 25 GeV | p. 4, Fig. 3b | "All are observed to be ≲ 200 MeV, and almost all are consistent within errors with no shift" |
| hadronisation shift, Herwig 7.3 dipole | +169 MeV | ± 290 | had.(cluster) − part. | Suppl. Eq. 6 | "∆mt = +169 ± 290 MeV" |
| hadronisation shift, Herwig 7.3 A.O. | +72 MeV | ± 261 | had.(cluster) − part. | Suppl. Eq. 6 | "∆mt = +72 ± 261 MeV" |
| hadronisation shift, Pythia 8.3 | −181 MeV | ± 313 | had.(string) − part. | Suppl. Eq. 6 | "∆mt = −181 ± 313 MeV" |
| hadronisation shift, Vincia 2.3 | −138 MeV | ± 328 | had.(string) − part. | Suppl. Eq. 6 | "∆mt = −138 ± 328 MeV" |
| all other effects | < 300 MeV, mostly ~100 MeV | — | tunes, scales, CR, recoil, b-frag. (ref. 45) | Suppl. | "In every instance, we find that effects are less than 300 MeV — indeed they are mostly of the order 100 MeV." |
| shower-model difference | ~2% in ratio | — | Herwig 7.3 A.O. vs dipole | Suppl. Eq. 5 | "the Herwig 7.3 angular ordered result differs from the dipole shower results by ∼ 2%" |
| Herwig 7.2 difference | 3% | — | v1 of the paper | p. 3 | "Herwig confirms the cancellation of the pT dependence but differs by 3% from" |
| origin of shower difference | perturbative | — | NLO top decay | Suppl. | "it can be completely understood as having a purely perturbative origin" |
| statistical precision HL-LHC | better than ~300 MeV | stat | 3000 fb^-1 pseudodata | p. 5 | "Our results forecast statistical precision on the top mass better than ∼ 300 MeV for the HL-LHC" |
| statistical precision now | ~1 GeV or better | stat | Run 2/3 | p. 5 | "this measurement is statistically feasible with present LHC luminosities with about 1 GeV or better precision" |
| tracks | possible | — | — | p. 5 | "The observable we propose can also be computed on charged particles only (tracks)" |

**Relation to other sources.** Uses the W two-body peak in a top jet; 2601.20923 later explains the analogous Z peak
as a boosted Sudakov. The 2% A.O.-vs-dipole difference is a shower-model sensitivity of a W-angle feature in top
decays; 2601.20923 finds 20% parton-level Herwig–Pythia differences in the boosted-Z EEC that vanish after
hadronisation (different observable and quantity).

## 2103.16526 — Spin correlations in final-state parton showers and jet observables (Karlberg, Salam, Scyboz, Verheyen, 2021)
- relevance: medium (what parton showers do with spin, and why a quark-initiated W decay carries no shower-level
  azimuthal spin signal at this order); read: Secs. 1, 3.1–3.3, 4.3 (phenomenological remarks), 5.

**What was done.** Collins–Knowles spin-correlation algorithm adapted to PanScales dipole and antenna showers using
spinor products (similar to Richardson–Webster in Herwig 7); NLL validation of collinear spin correlations with new
Lund-declustering azimuthal observables (Delta psi_12 intra-jet between primary and secondary splitting planes,
Delta psi_11' inter-jet) and with the three-point EEC (EEEC) of Chen–Moult–Zhu; MicroJets resummation extended to
azimuthal structure. Fixed-order and all-order tests in gamma* → q qbar and H → gg.

**Results.** At second order the azimuthal distribution is a0(1 + A(z1)B(z2) cos 2 Delta psi) (Eq. 11), with A and B
in Table 2. Only splittings through an intermediate gluon carry spin correlations; for a q qbar hard process the
inter-jet correlation between the two primary splittings is zero (non-zero for a gg hard process). g → q qbar
secondary splittings give large modulations, g → gg smaller and of opposite sign, so flavour-summed observables partly
cancel. Table 3 (gamma* → q qbar, n_f = 5, alpha_s → 0 at lambda = −0.5): a2/a0 for EEEC −0.36 (g→qqbar), 0.026
(g→gg), −0.008 (all); Delta psi_12 with z1,z2 > 0.1: −0.61, 0.050, −0.025; with z1 > 0.1, z2 > 0.3: −0.81, 0.086,
−0.042. The EEEC energy weighting favours z1 ≈ 2/3, z2 ≈ 1/2, which reduces the modulation. Soft spin correlations
are left for later. Herwig's angular-ordered showers already used Collins–Knowles.

**For the survey (Q3).** Shower spin correlations are gluon-polarisation interference inside jets; the spin of a
decaying colour-singlet vector (W) enters only through the hard decay matrix element (the decay-angle distribution of
the q qbar pair), not through shower azimuthal correlations of the quark jets at this order. This paper does not
discuss heavy-boson decay spin.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| quark-only chains | no spin correlation | — | collinear, second order | Sec. 3.1 | "Configurations that do not involve an intermediate gluon have vanishing spin correlations." |
| inter-jet, q qbar hard process | zero | — | Delta psi_11' | Sec. 3.1, fn. 7 | "would have zero correlation, but the correlation is non-zero for a gg hard process" |
| EEEC a2/a0 | −0.36, 0.026, −0.008 | — | g→qqbar, g→gg, all; gamma*→qqbar | Table 3 | "EEEC & -0.36 & 0.026 &-0.008" |
| Lund Delta psi_12 a2/a0, z1,z2 > 0.1 | −0.61, 0.050, −0.025 | — | same | Table 3 | "& -0.61 & 0.050 &-0.025" |
| Lund Delta psi_12 a2/a0, z2 > 0.3 | −0.81, 0.086, −0.042 | — | same | Table 3 | "& -0.81 & 0.086 &-0.042" |
| sign of g → gg | smaller, opposite | — | — | Sec. 5 | "while they are smaller, with an opposite sign for g → gg splittings" |
| flavour-summed cancellation | partial | — | — | Sec. 5 | "lead to a partial cancellation of the spin correlation effects in flavour-insensitive observables" |
| Herwig heritage | Collins algorithm in Herwig AO showers | — | — | Sec. 1 | "used notably in the Herwig series of angular ordered showers" |

**Relation to other sources.** Same gluon-spin physics as the review's cos 2phi EEEC modulation (below 5%) and the
transverse-spin (h = m) collinear OPE sector of 2512.16985/2612.07378 (a^(2,2) non-zero at NLO in the collinear limit
through the gluon helicity-flip operator).

## Cross-source observations
- **Normalisation of the one-point anisotropy.** The same LO free-fermion value appears as a_2 = −3/2 (review,
  Basham et al.), a_E = −3/2 (2407.12082, bounds −3/2 ≤ a_E ≤ 3) and a_E = −1/2 (2512.16985 and 2612.07378, bounds
  −1/2 ≤ a_E ≤ 1, stated factor-3 convention). The order-alpha_s terms are 18 alpha_s/(4pi) (review) and
  9 alpha_s/(2pi) (2407.12082 Table I), the same coefficient in the −3/2 normalisation. Any quoted a_E must carry its
  convention.
- **Which part of the W density matrix each correlator sees.** Energy-only correlators (one-point energy flow, EEC,
  any N) of a spin-1 source carry rank 0 and rank 2 only (2512.16985); the rank-1 (vector polarisation, parity-odd)
  part needs a charge-type detector: b_D of the one-point charge/baryon flow (2407.12082) or the J = 1 energy–charge
  structures proportional to q_q − q_qbar (2512.16985). Off-diagonal elements need an azimuth relative to an external
  frame (2512.16985). For a boosted W in ttbar the top/beam directions supply such frames (inference from 2512.16985
  Sec. 2.1; not studied in any source read here).
- **Hadronisation.** Energy flow and EEC spinning ratios are robust (a few percent, 2512.16985; a_E −1.232 PS vs
  −1.221 inset hadron level, 2407.12082), but charge flow is not: the parity-odd charge asymmetry of a W is reduced
  from b_Q = −0.475 (PS) to −0.237 ± 0.005 (figure-only inset) at hadron level and the baryon part depends linearly on
  a Pythia string parameter (2407.12082); baryon-sensitive J = 1 energy–charge pieces have large NP corrections
  (2512.16985). This is the main systematic for a charge-based quark/antiquark separation in hadronic W polarimetry.
- **W/heavy-boson peaks.** The boosted-boson EEC peak is a boosted Sudakov of the rest-frame back-to-back region,
  computed unpolarised (2601.20923); the W peak inside top jets is a candle for mt (2311.02157). Neither uses the peak
  for polarisation; the polarisation dependence of the boosted shape is the rank-2 term 2601.20923 drops and
  2512.16985 Sec. 2.6 writes down.
- **Shower-model sensitivity.** Herwig vs Pythia: up to 20% at parton level in the boosted-Z EEC, agreement after
  hadronisation (2601.20923); 2% in zeta_t/zeta_W between angular-ordered and dipole showers, perturbative origin
  (2311.02157). Shower spin correlations involve intermediate gluons only (2103.16526).
- **Collinear safety and n ≠ 1.** E^k with k ≠ 1 is not collinear safe (anomalous dimension; 2407.12082), but obeys
  positivity and monotonicity in k; a_{E^k} moves from ≈ −0.78 (k = 0, multiplicity) toward −3/2 at large k
  (2407.12082 Fig. 3, figure-only). The review calls E^n non-integer-spin light-ray operators; CMS measured <E^2 E^2>
  (heavy-ion context). Track functions enter one-point correlators through T(1) only and two-point through T(2) in the
  contact term (review, 2601.20923).

## Gaps
- **Q2, W polarisation from EECs on boosted W in top jets.** None of the eight sources studies polarisation of the W
  inside top jets or in semileptonic ttbar; 2407.12082 and 2512.16985 only propose semileptonic ttbar; 2601.20923
  keeps the unpolarised part; 2311.02157 uses the W peak position only. The dedicated papers are 2207.03511
  (Ricci–Riembau) and 2610.38688 (Gao–Lee–Zhang), both with existing reading notes (scope.md), and 2601.20933 (listed in
  candidates.md, not read).
- **Q4, separation power of jet charge and charge correlators.** No source read here quotes a quark/antiquark
  separation power, a LEP jet-charge result or an LHC jet-charge number; 2407.12082 only cites the jet-charge
  literature. Candidates (not read, found in the reference list of 2407.12082 and in candidates.md):
  1209.2421 (Krohn, Schwartz, Lin, Waalewijn, jet charge at the LHC, kappa dependence), 1509.05190 (ATLAS jet charge,
  8 TeV), 1706.05868 (CMS jet charge, 8 TeV).
- **Q5, experimental practice.** The review lists the CMS, ALICE, STAR, ALEPH-archival and heavy-ion measurements and
  the CMS alpha_s result, but gives no unfolding method, systematic budget or track-vs-all-particle comparison.
  Candidates (not read, from candidates.md): 2402.13864 (CMS EEC and E3C/EEC, alpha_s; marked read in selection, so
  possibly covered by another reader), 2409.12687 (ALICE EEC in pp at 5.02 TeV).
- **Q1, charge-weighted one-point flow with energy weight.** The relation between the Field–Feynman pT^kappa jet charge
  and the IR-safe one-point charge correlator is stated only qualitatively (2407.12082): no source gives the kappa
  dependence or a conversion between them.
- **Q3, full statement for a spin-1 source with charge detectors at higher points.** 2512.16985 gives N = 1, 2 and the
  general bound; no source evaluates the W-rest-frame two-point energy–charge J = 1 structures at hadron level with a
  usable precision (large NP corrections, qualitative only).
- **Internal inconsistency, 2407.12082.** b_B and b_I in the Fig. 1 insets (−0.256 ± 0.002, −0.027 ± 0.005) differ from
  the text values for the same sample (−0.128 ± 0.001, −0.013 ± 0.002); unresolved in the source.
