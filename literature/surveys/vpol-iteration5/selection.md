# Selection and reading budget: vpol-iteration5 survey

Proposal for the user's approval (research skill, survey step 3). Everything below comes from INSPIRE metadata
(titles, abstracts, citation counts) harvested on 2026-12-09; no full text has been read. The "known / open" sections
are therefore **unverified** impressions from abstracts, to be confirmed or corrected by the readers.

## Contents
- [Summary](#summary)
- [Read list](#read-list)
- [List set](#list-set)
- [Reading budget](#reading-budget)
- [Known and open, per subtopic (unverified)](#known-and-open-per-subtopic-unverified)

## Summary
| subtopic | candidates | read | list | exclude | rows already in corpus.md | read rows already in corpus.md |
|---|---|---|---|---|---|---|
| A. SDM and QI, top and W | 486 | 15 | 354 | 117 | 57 | 0 |
| B. Hadronic polarimetry | 59 | 11 | 30 | 18 | 9 | 2 |
| C. Energy flow, EECs | 359 | 12 | 80 | 267 | 65 | 9 |
| D. BSM, SMEFT | 319 | 13 | 189 | 117 | 3 | 1 |
| E. Tools | 105 (incl. vibegraph) | 5 | 36 | 64 | 3 | 0 |
| total | 1328 | 56 | 689 | 583 | 137 | 12 |

4239 records were harvested over 383 routes (349 searches, 34 reference or citation lists); 2912 failed the content classifier and are not candidates (checked by
eye for the most-cited: generic QCD, detector, PDF, holography and quantum-optics references). None of the 56 reads
has a reading note yet; papers with notes are listed, not reread. The rows already in `corpus.md` came from the
dijet-resonance and polarisation survey, where most were marked "drop" for that scope.

## Read list
Ordered within each subtopic by role. "Why" is what the reading should give the study; objective numbers refer to
`Vpol_tt_semi_step_5.md`.

### A. Spin density matrix and QI in top and W systems (15)
| id | year | cites | why |
|---|---|---|---|
| 2402.07972 | 2024 | 194 | review of collider QI (entanglement, Bell, qutrits, VV, tops, NP); the frame for the A synthesis; read by section |
| 2003.02280 | 2020 | 293 | founding ttbar spin-density tomography and entanglement criterion; frame and basis conventions |
| 2311.07288 | 2023 | 384 | ATLAS observation of ttbar entanglement: unfolding and calibration of D, model dependence |
| 2406.03976 | 2024 | 263 | CMS dilepton entanglement observation: systematics model, toponium treatment |
| 2409.11067 | 2024 | 135 | CMS lepton+jets spin density and entanglement with a hadronic-top analyser: the closest experimental analogue |
| 2512.17557 | 2025 | 10 | CMS full ttbar state in the beam basis: all spin-correlation coefficients, basis choice |
| 1005.5382 | 2010 | 152 | the single-W density matrix from (polarised) top decay beyond helicity fractions: transverse and normal polarisation, complex phases (objective 1) |
| 2402.14725 | 2024 | 33 | full tomography of t→Wb (orbital L, W and b spins, 54-dimensional operator): structure of the W state |
| 2307.06991 | 2023 | 75 | post-decay t–W entanglement in ttbar: the only QI treatment found of the decay chain toward W pairs (1b) |
| 2302.00683 | 2023 | 140 | qutrit-pair (W/Z) entanglement and Bell formalism, LHC and future colliders (1b, 1c) |
| 2407.01672 | 2024 | 77 | basis dependence and "fictitious states": what a frame-optimised statement means (1d) |
| 2507.15949 | 2025 | 50 | critique: collider Bell tests are not locality tests nor unconditional proofs of entanglement (1d, wording) |
| 2506.19951 | 2025 | 41 | NLO EW corrections to h→WW* quantum observables: size of higher-order bias in W-pair tomography |
| hep-ex/0501036 | 2003 | 12 | L3 W-pair spin and decay-plane correlations in lνqq and qqqq: a measured WW spin correlation with a hadronic W |
| 0908.1023 | 2009 | 8 | DELPHI joint W+W- polarisation (ρ_TT, ρ_LT, ρ_LL) in lνqq: precedent for a joint hadronic/leptonic W matrix |

Already covered by notes, not reread: 2209.13990 (W/Z qutrit tomography), 2409.16731, 2603.26463, 2005.03799,
2209.14903, 1410.1154, hep-ex/0312047.

### B. Hadronic polarimetry (11)
| id | year | cites | why |
|---|---|---|---|
| 2612.04515 | 2026 | 0 | review of hadronic boosted-boson polarisation tagging (theory, experiment, tools, new studies); anchor for B |
| 2610.27346 | 2026 | 1 | bound on any hadronic W polarisation tagger from the in-jet truncation at m/(pT R); where the information lies |
| 2008.04318 | 2020 | 25 | p_θ, a subjet-energy proxy for the boosted hadronic W decay angle (cited in AN): the direct competitor of one-point energy flow (2e) |
| 1401.3021 | 2014 | 34 | optimal hadronic top polarimeter: the analysing-power benchmark |
| 2407.07147 | 2024 | 12 | which jet features (charge, kinematics, multiplicity) carry the down-type identity |
| 2407.01663 | 2024 | 20 | ML (ParticleNet) flavour tagging for hadronic top polarimetry: achievable analysing power |
| 2608.21982 | 2026 | 0 | down-type jet identification in fully hadronic ttbar: state of the art of up/down separation |
| 2305.07075 | 2023 | 130 | entanglement with boosted ttbar in lepton+jets using the hadronic top: boosted-regime analysing power |
| 2310.17696 | 2023 | 119 | lepton+jets entanglement with the hadronic analyser: our channel, phenomenology |
| hep-ph/0205023 | 2002 | 209 | NLO QCD spin-analysing power of jets in top decay: higher-order correction to hadronic analysing powers |
| 2604.16218 | 2026 | 15 | semileptonic h→VV* tomography at NLO QCD/EW with quark masses: hadronic-V tomography beyond two qutrits |

Listed with notes or AN citations: 2110.02773 (AN), 2102.05124, 2306.07726, 1601.07462, 2211.09040; 3116634 is
proceedings of 2008.04318.

### C. Energy flow and energy correlators (12)
| id | year | cites | why |
|---|---|---|---|
| 2506.09119 | 2025 | 174 | review of energy correlators, theory to experiment; anchor for C; read by section |
| 2407.12082 | 2024 | 21 | one-point correlators of conserved charges are IR safe; their density matrix for a polarised EW boson decay (2a, 2b) |
| 2512.16985 | 2025 | 9 | spinning energy correlators: angular-momentum structure of the source, positivity bounds, extremal pure-spin states |
| 2612.07378 | 2026 | 0 | spinning EECs at NLO for a vector current: scale dependence of spinning/inclusive ratios (2c) |
| 2601.20923 | 2026 | 10 | precision EECs on heavy-boson jets: the M/pT peak, hadronisation and shower corrections (2c, 2 corrections) |
| 2308.00746 | 2023 | 67 | charge-weighted energy correlators: definitions, hadronisation sensitivity (2b) |
| 2004.11381 | 2020 | 246 | EECs on tracks with track functions: the tracks-only route and its nonperturbative inputs |
| 2201.08393 | 2022 | 86 | top mass from the three-point EEC in boosted tops: the W imprint inside top jets (boosted-top topology) |
| 2311.02157 | 2023 | 52 | the W as a standard candle for top EECs (m_t/m_W): in-situ calibration idea (2, calibration) |
| 2402.13864 | 2024 | 156 | CMS EEC measurement in jets: unfolding and systematics model as method reference |
| L3 1998 (recid 476784) | 1998 | 59 | L3 weak mixing angle from jet-charge asymmetry in Z decays: LEP charge-flow calibration precedent (2b). No arXiv; Phys. Lett. B (Elsevier), so the CERN preprint CERN-EP-98-134 or a user download is needed |
| 2103.16526 | 2021 | 78 | collinear spin correlations in parton showers and Lund-declustering observables: shower modelling of spin in jets |

Already covered by notes, not reread: 2207.03511, 2610.38688, 2605.28934, 2608.15357, 2608.15367. Listed:
1209.2421 (AN), 2509.02669 (AN), 2601.20933, 2611.33057, 2104.00009, 2011.02492, 2603.03689, the LEP jet-charge
and b-AFB measurements and the track-function papers.

### D. BSM and SMEFT (13)
| id | year | cites | why |
|---|---|---|---|
| 1802.07237 | 2018 | 377 | LHC Top WG SMEFT conventions (dim6top): operator degrees of freedom in top decay and ttbar (3b) |
| 0811.3842 | 2008 | 462 | minimal set of top anomalous couplings: map from Wtb form factors to operators |
| 1404.1264 | 2014 | 83 | SMEFT top decay at NLO QCD: QCD corrections to O_tW effects on W helicity |
| 1508.05271 | 2015 | 195 | the ttbar spin-correlation and polarisation observable set with SM and NP (incl. CP-odd) predictions |
| 2203.05619 | 2022 | 132 | quantum SMEFT tomography of ttbar: operator effects on the joint spin matrix |
| 2210.09330 | 2022 | 98 | SMEFT effects on ttbar spin observables and entanglement at NLO, linear and quadratic |
| 2307.09675 | 2023 | 118 | NP through concurrence, purity and Bell observables of qutrit-pair dibosons |
| 2501.03311 | 2025 | 32 | trace distance and fidelity between density matrices as NP discriminators: a direct tool for our matrices (3a) |
| 2604.21857 | 2026 | 3 | CP-odd SMEFT distinguishable only through off-diagonal density-matrix elements (azimuthal decay angles) (3c) |
| 2610.04971 | 2026 | 1 | anomalous Wtb through the bW spin density matrix in ttbar at the HL-LHC: closest BSM analogue to our single-W matrix |
| 1707.05393 | 2017 | 54 | ATLAS Wtb vertex from triple-differential decay rates incl. complex couplings (normal W polarisation) |
| 2510.23372 | 2025 | 14 | ATLAS EFT constraints from quadruple-differential t-channel decay rates: latest Wtb bounds incl. CP-odd |
| 2504.02958 | 2025 | 37 | CMS combined SMEFT fit (Higgs, EW, top): present bounds on the relevant Wilson coefficients |

Listed: CMS/ATLAS CP-violation and anomalous-Wtb measurements (2205.07434, 1611.08931, 1610.03545, 1510.03764), the
SMEFT-entanglement and CP-tomography papers (2208.11723, 2401.08751, 2607.25029/25034, 2608.12463, 2607.28761),
global fits (2105.00006, 1910.03606, 2507.06191), 2605.00819 (W helicity at dim-6 and dim-8) and the Warsaw basis.

### E. Tools (5, plus the vibegraph README)
| id | year | cites | why |
|---|---|---|---|
| 2609.02794 | 2026 | 0 | MadSpin2: spin-entangled decays via the spin-density-matrix formalism (W and WW spin correlations in decay chains) |
| 2510.17730 | 2025 | 28 | automated production spin-density matrices and quantum observables in MG5 (LHE output, qutrits, configurable frames): truth-level SDMs |
| 2310.14803 | 2023 | 47 | polarised cross sections for vector-boson production in Sherpa: polarised templates beyond MG |
| 2012.11343 | 2020 | 253 | SMEFTsim 3.0: the UFO (topU3l) that vibegraph is validated against |
| 2406.14620 | 2024 | 16 | LHC EFT WG note on SMEFT predictions, reweighting and simulation: how to make EFT samples |

vibegraph (github.com/nsmith-/vibegraph) was read from its README (2026-12-09) and needs no reader: an LO tree-level
generator in Rust, MadGraph-compatible cards and UFO models; |M|² agrees with MadGraph to ≤ 1e-12 and cross sections
and events statistically; decay chains and polarised external legs (`w+{0}`), but no polarised intermediate
resonances; SMEFTsim `topU3l_MwScheme` validated against MadGraph; MadGraph reweight cards with EFT reweighting
200–1000× faster than MadGraph; LHEF output with per-event helicity selection; no MadSpin-style decays, NLO or CKKW-L
yet. It is to be evaluated hands-on. Listed: 1912.01725 (note), 1212.3460 (AN), 1405.0301 (AN), 1607.04538 (bb4l),
spin correlations in showers (hep-ph/0110108, 1807.01955, 2111.01161).

## List set
The list set is every row of `candidates.md` with verdict `list` (689 rows): cited in the survey's ranked list with
a one-line summary from the abstract, never read. It includes the foundations of QI (Peres, Horodecki, Wootters,
discord, CHSH, Werner, Bell-nonlocality review), the Collins–Soper frame, the generator and SMEFT-basis references,
the earlier W-helicity and ttbar spin measurements (CDF, D0, ATLAS, CMS), and the many recent QI phenomenology papers
whose content the read reviews and anchors cover. A listed paper is promoted to read if a reader finds that a read
paper depends on it for a result we need.

## Reading budget
- **Readers:** 6 agents in parallel, one survey-reader prompt each (`references/survey-reader.md`), on Opus at high
  effort (user-level CLAUDE.md):
  1. A1, ttbar QI and frames: 2402.07972, 2003.02280, 2311.07288, 2406.03976, 2409.11067, 2512.17557, 2407.01672,
     2507.15949 (8 papers, two long);
  2. A2, W systems: 1005.5382, 2402.14725, 2307.06991, 2302.00683, 2506.19951, hep-ex/0501036, 0908.1023 (7);
  3. B (11, one review);
  4. C (12, one long review; the L3 paper needs its PDF first);
  5. D (13, of which 1802.07237 is long);
  6. E (5).
  Each reader gets the existing notes of its subtopic as context, so nothing is reread.
- **Volume (estimate):** 56 papers, about 25k tokens of text each on average, with 2402.07972, 2506.09119,
  2612.04515, 1802.07237 and 2012.11343 several times that and read by section: about 1.5–2M tokens of source text in
  total, 0.2–0.4M per reader. Billed input will be a few times larger because each reader's context is resent on
  every turn (mostly cached); readers write each summary to disk as they go to keep their context bounded.
- **Wall time (estimate):** 1–2 h with the six in parallel, then about 1 h for the synthesis and checks
  (`quotecheck.py` on each summary, a sample of citations checked against the sources).
- **Fetching:** 55 papers have arXiv ids (`fulltext.py fetch`, 3 s between requests). The L3 paper (recid 476784) has
  none: the CERN preprint scan or a user download of the Elsevier PDF is needed.
- **Cheaper option:** drop A1 to the five experimental and anchor papers and C to eight (no 2004.11381, 2402.13864,
  2201.08393, 476784): 47 papers, 5 readers.

## Known and open, per subtopic (unverified)
All statements in this section come from abstracts only. Each is a reading of an abstract, not of a paper, and none
may be quoted before a reader confirms it.

### A. Spin density matrix and QI in top and W systems
*Appears known.* Spin entanglement of ttbar has been observed by ATLAS (2311.07288) and CMS (2406.03976, dilepton),
and CMS has measured the polarisation, spin correlations and entanglement in lepton+jets with a hadronic analyser
(2409.11067) and the full set of beam-basis spin-correlation coefficients (2512.17557). For a single W from top decay,
the density matrix carries more than the helicity fractions: transverse and normal polarisations, with a
forward–backward asymmetry along the normal direction sensitive to complex Wtb phases (1005.5382); the full t→Wb
final state is a 54-dimensional L⊗W⊗b operator with large L–spin entanglement (2402.14725). Entanglement between the
top and the W from the other top's decay survives the decay and is said to be observable at 7σ near threshold with
Run 2 (2307.06991). The qutrit-pair formalism (Gell-Mann parametrisation, CGLMP Bell inequality) is worked out for
H→VV* and diboson production (2302.00683, existing note 2209.13990). At LEP, L3 found W-pair spin correlations
favoured by the data in lνqq and decay-plane correlations consistent with zero (hep-ex/0501036), and DELPHI measured
ρ_TT, ρ_LT and ρ_LL as functions of the W production angle (0908.1023). Event-by-event bases define "fictitious
states" whose basis dependence can be optimised (2407.01672); one critique argues that collider measurements test
neither locality nor entanglement unconditionally, because only final-state momenta are measured (2507.15949). NLO EW
corrections to h→WW* induce angular structures absent at LO (2506.19951).

*Appears open.* No paper was found on the joint W+W- (qutrit-pair) state in ttbar, i.e. the two W bosons from the two
top decays; the closest are t–W (2307.06991), L–W–b (2402.14725) and b–W (2610.04971). Frame-independent statements
for W pairs appear limited to basis-optimisation and invariant-based ideas for qubits (listed: 2605.13250,
2606.16365). How the hadronic W's quark–antiquark ambiguity limits qutrit tomography (which Gell-Mann coefficients
remain accessible) is not addressed in any read-list abstract outside the h→VV* case (2604.16218).

### B. Hadronic polarimetry
*Appears known.* The down-type quark is a near-maximal analyser; hadronic top polarimetry was long assumed to recover
at most about half of it, and optimal-direction (1401.3021), feature-based (2407.07147) and ML flavour-tagging
(2407.01663, 2608.21982) methods improve on that. Entanglement with a hadronic top in lepton+jets is shown to be
feasible, including the boosted regime (2305.07075, 2310.17696). For boosted hadronic W bosons, p_θ built from subjet
energies proxies the decay angle (2008.04318); requiring both quarks inside the jet truncates the decay-angle
distribution at an edge set by m/(pT R), which bounds any hadronic polarisation tagger (2610.27346). A 2026 review
covers polarisation tagging of hadronic bosons (2612.04515). NLO QCD corrections to jet analysing powers in top decay
exist (hep-ph/0205023), and finite quark masses and NLO effects can take semileptonic h→VV* beyond the two-qutrit
description (2604.16218).

*Appears open.* The taggers in these abstracts target the longitudinal fraction (cos θ*) or the top spin. A hadronic-W
measurement of the full density matrix, including the azimuthal (interference) terms that need quark/antiquark
separation inside a boosted W jet, was not found. The systematic uncertainty of hadronic analysing powers from shower
and hadronisation modelling is not quantified in these abstracts.

### C. Energy flow and energy correlators
*Appears known.* A 2025 review covers energy correlators from theory to experiment (2506.09119). One-point correlators
of conserved charges (energy, electric charge) are argued to be perturbatively IR safe, and their density matrix for a
polarised EW-boson decay is discussed (2407.12082). Spinning energy correlators keep the angular-momentum structure of
the source, are confined by unitarity and positivity to a bounded region whose boundary is set by pure spin states
(2512.16985), and are now known at NLO for a vector current, where the spinning-to-inclusive ratio first acquires scale
dependence (2612.07378). EECs on heavy-boson jets have a sharp peak at angle ≈ M/pT that can be computed by boosting
the decay (2601.20923). Charge-weighted correlators (2308.00746), track-based EECs with track functions (2004.11381),
the W peak inside top-jet EECs and its use as a standard candle for m_t/m_W (2201.08393, 2311.02157), parton-shower
spin correlations with declustering observables (2103.16526), and a CMS EEC measurement (2402.13864) give the method
base. LEP measured the weak mixing angle from hadronic jet-charge asymmetries (476784 and the listed ALEPH, DELPHI,
OPAL and SLD papers), and DELPHI's archival one-point charge correlator has a note already (2608.15357).

*Appears open.* No abstract describes an EEC- or energy-flow-based polarimeter of hadronic W bosons calibrated in situ
against leptonic W bosons or against the parent top's spin. Powers n ≠ 1 appear in mass-sensitivity and
nonperturbative studies, not in polarimetry. A detector-level or track-based measurement of spinning EECs was not
found, nor a study of MPI and underlying-event effects on boson-jet EECs at the angles that carry the spin information.

### D. BSM and SMEFT
*Appears known.* The Wtb vertex maps onto a small set of operators (0811.3842; dim6top conventions 1802.07237) with
NLO QCD corrections to top decay (1404.1264). ATLAS has constrained the complex Wtb parameters from triple- and
quadruple-differential t-channel decay rates (1707.05393, 2510.23372), and CMS has a combined Higgs, EW and top SMEFT
fit (2504.02958). SMEFT effects on ttbar spin correlations and entanglement are computed at LO and NLO, linear and
quadratic (2203.05619, 2210.09330), and diboson QI observables are proposed as NP probes (2307.09675); the trace
distance between density matrices is reported to outperform other QI observables for NP bounds (2501.03311). CP-odd
SMEFT effects are said to be degenerate with CP-even ones in polarisation-blind observables and distinguishable only
through interference in azimuthal decay angles, which tomography isolates in off-diagonal elements (2604.21857). The
bW spin density matrix in ttbar (b spin through Λ_b, W spin through its leptonic decay) gives linear sensitivity to
anomalous Wtb couplings at the HL-LHC (2610.04971).

*Appears open.* SMEFT effects on the joint W+W- matrix in ttbar, or on the hadronic-W matrix, were not found. Whether
production-side operators (O_tG, four-fermion) reach the W matrices only through the ttbar spin matrix, or also
change the decay-plane interference, is not stated in these abstracts.

### E. Tools
*Appears known.* MG5 makes polarised external legs (existing note 1912.01725) and now writes event-by-event production
spin-density matrices to the LHE file at tree level, for qubit and qutrit final states with configurable frames
(2510.17730). MadSpin2 rebuilds MadSpin on spin-density matrices and lifts most of its earlier limitations (N-body and
loop-induced decays; 2609.02794). Sherpa produces polarised cross sections for vector-boson production (2310.14803).
SMEFTsim 3.0 (2012.11343) and the LHC EFT WG note (2406.14620) set the practice for EFT samples and reweighting.
vibegraph offers fast LO SMEFT reweighting with MadGraph-compatible inputs, but no polarised intermediate resonances
and no MadSpin-style decays (README).

*Appears open.* Whether any of these tools can give the polarisation or density matrix of a W that is an
intermediate resonance in top decay, rather than a final-state leg, is not stated in the abstracts. That is the case
of our two W bosons, and the E reader should settle it first.

## Approved first round
The user approved a first round of 50 papers on 2026-12-09 (more only after its results). From the read list above,
with 2401.10988 (post-decay tt̄ entanglement) added after the design check of the plan, these seven are moved to the
list set: 2506.19951, 2004.11381, 2402.13864, 2201.08393, the L3 paper (recid 476784, no arXiv version), 0811.3842,
2310.14803. Readers: A1 (tt̄ quantum information and frames, 8), A2 (W systems and post-decay states, 7), B (11),
C (8), D (12), E (4). Questions added by the user for the A readers: has a spin correlation or entanglement that
persists through the top decays (between the W bosons, or a W and the other top) been observed; which frames and
which requirements (the top's angle to the beam, m(tt̄), the W's angle to its top) the analyses use so that the
effect does not average out.
