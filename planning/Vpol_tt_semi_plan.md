# Vpol_tt_semi: plan of iteration five

Source: `Vpol_tt_semi_step_5.md` (step 4 there). Status: **approved by the user on 2026-12-09 with the decisions
below.** The method cards were design-checked
(`reviews/20261209-iteration5-design.md`, 21 items) and revised. Estimates of cost are estimates.

## Contents
- [Objectives](#objectives)
- [What changes relative to round 4](#what-changes-relative-to-round-4)
- [Work packages](#work-packages)
- [Outline of the note](#outline-of-the-note)
- [Budget](#budget)
- [Decisions for the user](#decisions-for-the-user)
- [Order](#order)

## Objectives
1. **Spin density matrices in the SM**: the hadronic W, the leptonic W and the joint WW state in semileptonic tt̄;
   their correlations, entanglement and other quantum-information quantities; frame-independent statements.
2. **Energy-correlator polarimetry of hadronic vector bosons, benchmarked and calibrated**: energy flow, charge
   flow, two-point correlators with energy powers n ≠ 1, against declustering, hadronic angles and soft-drop
   observables; corrections from shower, hadronisation, MPI and detector; calibration against the leptonic W and
   against the known top-decay physics.
3. **BSM sensitivity**: SMEFT operators in production and decay, CP-even and CP-odd parts, on the single and joint
   matrices.
4. Everything binned in m(tt̄), W momentum, W rapidity and topology (resolved, boosted W, boosted top), with
   realistic systematic uncertainties and intervals with checked coverage.

## What changes relative to round 4
- The study is organised by **question** (what is the state, how well does each observable measure it, what new
  physics moves it), not by review item. The note is rebuilt from the outline below; round-4 sections are moved
  into it, rewritten or dropped.
- **The WW state is the tt̄ spin state seen through the two decays.** At leading order (massless b, V−A, narrow
  widths) each decay t → Wb is an invertible local map of the top spin onto two of the three W helicity states. So,
  at each point of phase space, the WW state is entangled exactly where the tt̄ state is, and in the top-rest-frame
  helicity basis it is a two-qubit state. The iteration measures the known tt̄ entanglement in new variables, with
  a computable prediction; it does not look for a new entanglement. **What is open is whether it survives the
  average over a bin**: a W helicity basis turns with each event's W direction, and in a toy of the decay map
  (singlet tt̄ state) the state is entangled event by event and separable once integrated over the W directions.
  The choice of basis and of bins in the W direction decides the result, and is the first thing WP2 computes.
- The **top rest frame** joins the laboratory helicity frame. There the single-W matrix is diagonal for unpolarized
  tops: one known number (F₀) and nulls. With F_R = 0 the three rank-1 parameters of the hadronic W follow from the
  rank-2 ones, so in that frame energy flow fixes the whole hadronic matrix under a stated assumption: no
  right-handed b (it fails for O_φtb and O_bW, so WP6 does not use it when they float), with an SM bias of the
  order of F_R = 0.0017 at NNLO. It is tested on the leptonic W of the same charge (ℓ⁺ events for a hadronic W⁺
  of ℓ⁻ events), or in the same events through the CP map.
- The **leptonic W calibrates the hadronic one in data**, by decay-mode independence: the production state of a W⁺
  does not know how either W decays, so a hadronic W⁺ (ℓ⁻ events) and a leptonic W⁺ (ℓ⁺ events) have the same
  matrix before selection. The selection on the partner W breaks this through the spin correlation; the size of that
  breaking is the method's irreducible systematic and is measured first (WP3).
- **What the hadronic side can measure is stated first**: energy flow is even under exchange of the two quarks, so
  it gives the five rank-2 parameters (ρ₀₀, Re and Im ρ₊₋, Re and Im D), for either W charge; the three rank-1
  parameters (Δ, Re and Im S) need a charge or flavour observable. Entanglement statements use only measured
  parameters (a witness), or the top-frame relation above.
- New physics enters by **matrix-element reweighting of the existing LHE events** (the machinery of
  `me_weights.py`), so no new showered production is needed for the SMEFT scans.

## Work packages
Each has its method card (user-level CLAUDE.md, *Work packages*).

### WP0 Library (first; rewrites depend on it)
The audit is `planning/library_audit.md` (its §3 lists the functions): a study package in `analysis/bvana/` (records
loader with event joins, pooling and the subsample mode that `quick.py` needs; constants; `dataCov`,
`projectedPrecision`, `fitFixed` (these three done); `pullSummary`; table writer; one condor job writer), each with a
known-answer test; `make_estimators`' shared functions move there; the seven dead scripts and the 27 generated files
nothing reads are deleted.
- *validation*: every moved function reproduces the committed `numbers_*.tex` of round 4 (`numdiff.py` empty) on the
  scripts that survive; subsample mode: a subsample's estimate agrees with the full sample's within its error, and
  fails when the event join is deliberately offset by one row.
- *cost*: local; no batch.

### WP0b Analysis workflow: compute and report as separate steps; CPU and memory (user, 2026-12-10)
Asked by the user after the note-script rerun (85 CPU-hours for an unchanged result, jobs of 4–6 GB, nine interval
jobs ten times slower than four days before) and the move of the records to EOS.
- *Two steps.* (1) **Analysis**: a script computes results from the records and writes them, with their inputs
  (samples, selection, code version), to a result file (JSON for numbers and tables, npz for arrays) in a results
  directory on EOS; this is the only step that runs on condor. (2) **Report**: the `make_*.py` of the note read
  result files only and write the `.tex` tables, the number macros and the figures; seconds each, run locally, no
  records and no fits. A change of wording, rounding or figure style then costs no batch time, and a result is
  computed once and quoted in several places. Migration script by script, each verified by identical `.tex`
  output from the existing result (the rerun of 2026-12-10 is the reference); new scripts of this iteration
  (`pairBenchmark.py` is the first) are written this way from the start.
- *Optimization pass*, in this order, each with the measured time and peak memory before and after on a fixed
  input, and outputs identical to rounding:
  1. `make_intervals` (most of the CPU): profile one grid point; find why the full-grid pieces of configuration
     All took 2000 s per point on 2026-12-10 against about 190 s on 2026-12-06;
  2. record loading: only the needed columns (`records.load(columns=)`, direct from EOS), float32 kept, the
     variant columns not merged wholesale (`withVariants(keep=)` everywhere); target: no analysis job above 2 GB;
  3. `polar.responseMatrix` / `responseReplicas` / `debiasedInformation`, called per estimator set and per
     variation: share the per-event basis between replicas and sets;
  4. the record production (`slim_records.py`): per-file processing for every kind (done for `pairs`).
- *validation*: for every change the outputs before and after on the same input (identical, or equal to the
  stated rounding); the profile that motivated it is quoted in the journal. *cost*: local profiling in minutes;
  no batch beyond the verification runs.

### WP1 Literature survey
Scope, candidates and the proposed reading list: `literature/surveys/vpol-iteration5/` (`scope.md`,
`candidates.md`, `selection.md`). Discovery is done, from metadata only: 1328 candidates over 383 search and
citation routes; 57 proposed for reading (A: spin density matrices and quantum information in top and W systems,
16, with arXiv:2401.10988 on post-decay tt̄ entanglement added after the design check; B: hadronic polarimetry, 11;
C: energy and charge flow and correlators, 12; D: SMEFT in top decay and tt̄ spin, 13; E: tools, 5), 688 listed from
their abstracts, 583 excluded. Proposed: 6 readers in parallel on Opus, about 1.5–2M tokens of source text, 1–2 h,
then the synthesis with its citation checks. Approved: a first round of 50 (the list is in `selection.md`,
*Approved first round*). One paper (L3, jet-charge asymmetry) has no arXiv version and needs the CERN preprint or a download
by the user. The survey also supplies the SM references beyond leading order (NNLO helicity fractions, NLO tt̄ spin
correlations) against which a measured matrix is called "SM". 
What the abstracts suggest, **none of it verified** (no full text read), and how the plan uses it:
- No paper was found on the joint W⁺W⁻ state of the two top decays; the nearest are the top–W pair after one
  decay, the tomography of t → Wb, and the bW matrix. WP2 has no published reference value and carries its own
  known answer (the filtered tt̄ state).
- Bases chosen event by event define states whose properties depend on the basis, and one paper argues that
  collider measurements cannot test locality. The note's entanglement statements are worded as properties of
  the reconstructed matrix in a stated frame, and Bell-type quantities are reported as numbers, not as tests.
- A hadronic W whose two quarks must lie in one jet loses the part of the decay-angle range beyond an edge set by
  m/(p_T R): a bound on every hadronic observable of the boosted topologies. WP3 measures the information against
  this bound, not only against the full parton-level decay.
- CP-odd operators are reported to show only in off-diagonal elements reached through azimuthal angles. Energy
  flow reaches two of those on the hadronic side (Im ρ₊₋, Im D); Δ and Re S need quark–antiquark separation.
- Theory exists for one-point charge correlators of polarized boson decays and for spin-dependent two-point
  correlators; no energy-correlator polarimeter calibrated against a leptonic W was found.
- MadGraph can now write production spin density matrices to the LHE file; whether that, or any tool, covers a W
  that is an intermediate resonance of a top decay is the first question for the tools reader. `vibegraph`
  (README): leading order, MadGraph cards and UFO models, SMEFTsim validated, reweighting 200–1000 times faster
  than MadGraph by its own account, no polarized intermediate resonances. WP6 needs only full-chain matrix
  elements, so that limitation does not block it.

### WP2 The states at truth level (objective 1)
- *definition*: from the LHE decay fermions, in bins of m(tt̄), W momentum, W rapidity and production angle:
  ρ(W_had), ρ(W_lep) (8 parameters each) and the joint 9×9 ρ_WW (80), in
  (i) the laboratory helicity frame of each W (as now);
  (ii) the top-rest-frame helicity frame: z along the W in its top's rest frame, reached by the boost chain
  laboratory → tt̄ → top → W (the parent of the W⁺ is the top, of the W⁻ the antitop); x in the plane of z and the
  parent's direction in the tt̄ frame, on the side of the parent, degenerate when the W is emitted along its
  parent (high W momentum), where the bins must say what is done;
  (ii″) variants of the x axis: along the b quark of the same top (in the W rest frame), along the beam;
  (ii′) a fixed basis: each W state mapped back through its decay map to the {k, r, n} basis of its parent, which
  is the tt̄ spin state measured with the W decays as analysers, and does not turn with the W direction;
  (iii) for the tops, the {k, r, n} helicity basis of the spin-correlation literature, with the antitop convention
  of the reference used stated.
  Derived: the connected correlations Θ_ab − Θ_a0 Θ_0b; in frame (ii) the two-qubit state on the supported
  helicities, with concurrence and the Peres–Horodecki criterion (necessary and sufficient there); in frame (i) a
  witness linear in the measured parameters and the partial-transpose moments p₂, p₃ (p₃ < p₂² is sufficient for
  entanglement and polynomial); purity; a Bell-type (CGLMP) expectation as a number; the same for the top–W pairs.
  Further quantities (discord, magic) as the survey supports.
- *what the numbers are properties of*: a matrix averaged over a bin applies a different rotation to each event when
  the frame changes, so its eigenvalues, purity and invariants are frame-dependent. Frame-independent are (a)
  quantities at a point of phase space, (b) the statement "this bin contains entangled states", which follows from
  a non-positive partial transpose of the average in any one frame (so the best frame gives a lower bound, and no
  frame excludes it), and (c) the support statements of frame (ii). Objective 1d is answered with these.
- *first result, before any test is designed on it*: from the analytic prediction below, the smallest
  partial-transpose eigenvalue of the bin-averaged state in frames (i), (ii) and (ii′), for the planned bins and
  for bins in the W direction relative to {k, r, n}, with the requirements other analyses use against the
  averaging (the top's angle to the beam, m(tt̄) and velocity regions, the W's angle to its top) (in the toy, entanglement survives in frame (ii) only when the
  W direction is confined transverse to the anchor). The frame and the bins of the entanglement measurement are
  chosen from this, and it answers in-scope item A for the correlations.
- *prediction*: per event, ρ_WW ∝ (K₁⊗K₂) ρ_tt̄ (K₁⊗K₂)† with K the decay map (W⁺ helicities −1 and 0, W⁻ helicities 0
  and +1) and ρ_tt̄ the analytic LO spin matrix of gg and qq̄ → tt̄ at the event's kinematics. Entanglement where the
  tt̄ state has it (threshold; high m(tt̄) and central production), diluted by the bin average. Single W in frame
  (ii): diagonal (to be shown as a measurement in its own right: every off-diagonal element with its expected
  uncertainty, hadronic and leptonic), F₀ = m_t²/(m_t² + 2m_W²) with the sample's masses (0.697 for 172.5 and 80.4 GeV), F_R = 0.
  **Two open surprises of round 4 are explained before the frame is used**: the simulation gives F₀ = 0.692, and
  F₀ rises with the W transverse momentum, which unpolarized tops forbid (candidates: b mass, off-shell W, the
  selection on the partner).
- *validation*: the measured ρ_WW against the filtered analytic tt̄ state, event class by event class (an
  independent implementation: it fails for a swapped W charge and for a wrong frame axis sign, the planted
  defects); the tt̄ coefficients of the same events against the same analytic matrix. The null for spin correlation
  keeps each event's kinematics and removes the correlation (reweighting with the matrix element to ρ_t ⊗ ρ_t̄), so
  that correlation from kinematics varying inside a bin is not counted; pairing W bosons of different events
  within a bin is kept only as a cross-check.
- *reuse*: `bvana.spin`, `bvana.joint`, the 40M-event LHE truth records. New in the library: the decay map and the
  analytic tt̄ spin matrix, the witness and moment estimators (U-statistics over distinct events).
- *cost*: local or a few AN condor jobs; no new production.

### WP2b Entanglement of the W pair: method after the first result
First result of WP2 (100k to 200k inclusive hard-process events, `analysis/studies/vpol/wwState.py`; 4M-event run
pending):
the LO prediction of `bvana.ttspin` describes the MadGraph decay angles (χ² per parameter about 1 in the 80 parameters
per frame and bin), and the bin-averaged W pair state is separable in every basis for inclusive and m(tt̄) bins.
- *definition*: for each event with kinematics ξ = (β, cos Θ, initial state, the two W directions q₁, q₂ in their
  parents' rest frames), the predicted state ρ(ξ) = (K₁⊗K₂) ρ_tt̄ (K₁⊗K₂)†, normalised, in a triad per W. The
  measurable parameters are Θ_ab with a, b over the nine-element basis of `bvana.joint` (index 0 the unit term, 1–5
  rank 2, 6–8 rank 1); a W without sign information on its fermion (the hadronic W measured by energy flow) gives
  only indices 0–5. Dropping the rank-1 parameters of one W is the map Λ = (identity + time reversal)/2 on that W,
  which is positive and trace preserving, so (Λ⊗1) of a separable state is separable (hence a positive operator
  with a positive partial transpose). Witness per event: the projector P(ξ) on the lowest eigenvector of
  (Λ⊗1)ρ(ξ) or of its partial transpose, whichever eigenvalue λ(ξ) is lower (for the transpose, the partial
  transpose of the projector), expressed as coefficients c_ab(ξ) = Tr[P B_a⊗B_b], zero for the dropped indices.
  Estimator: w = Σ_ab c_ab(ξ) f_a(Ω₁) f_b(Ω₂) with f the dual functions of the decay angles (E[f_a f_b | ξ] =
  Θ_ab(ξ) for any state), and its mean over the events of a region, unweighted or with a weight h(ξ) ≥ 0 that
  depends on ξ only (h = max(0, −λ)/Var(w|ξ), the variance from the prediction; any such weight keeps the
  statement). ξ contains observable quantities only: the initial state is not one, so ρ(ξ) is the mixture of the
  gg and qq̄ states with the probability of gluon fusion given (β, |cos Θ|, |y(tt̄)|) and their decay rates into the
  event's W directions. Statement tested: if the conditional state
  ρ_true(ξ) is separable for every ξ, then E[w] ≥ 0, whatever the prediction used to build c (the prediction decides
  the power, not the validity). A negative mean rejects "separable at every ξ". The statement is the same in every
  choice of triads (a local rotation per event).
  What it is about: the spin state of the W pair given the W directions, which with the b momenta fixed is, at LO,
  the tt̄ spin state seen through the decays; it is a statement that the entanglement is carried by the W bosons after
  the decays, not that the W pair with the b quarks and the W directions integrated out is entangled (the first
  result says that state is separable). The truth-level statement holds under three conditions: c depends on ξ
  only, no selection depends on the decay angles, the dual functions are exact.
- *binned alternative* (transparent, closer to the tt̄ analyses): the bin-averaged matrix in bins where it stays
  entangled: at threshold with z = q and x toward the other W's direction (both q in laboratory-aligned components
  of their parents' rest frames, reached by pure boosts from the tt̄ frame; undefined only for parallel or
  antiparallel W, a set of measure zero), in bins of the angle between the two W; at high m(tt̄) and central
  production in the {n, r, k} basis in bins of the two W directions; single cone pairs in a fixed basis. A bin average
  in event-dependent triads is a "fictitious state" in the sense of the tt̄ literature (arXiv:2407.01672): a negative
  partial transpose of it shows that some state in the bin is entangled, no more. The witness of each bin is fixed
  in advance from the prediction (the smallest eigenvalue of a measured matrix is biased negative); witness values
  of bins are combined, matrices are not.
- *prediction and result at the hard process* (LO; the 4M inclusive events `TTsemi_incl0..9`, file
  `records/wwState_incl_v8.npz`; mean predicted eigenvalue E[λ], then the estimator on the events; "truth" uses each
  event's own initial state and is a reference only, "mixture" is the method, with the gluon-fusion probability
  from the samples other than the one analysed; weighted: the weighted mean, its prediction first, and its distance
  from zero; an event whose prediction is not detected has no witness and counts as zero):
  | region | rank-1 parameters of | truth: E[λ], measured | mixture: E[λ], measured | mixture, weighted: predicted, measured |
  |---|---|---|---|---|
  | all | both W | −0.0570, −0.0571 ± 0.0007 | −0.0298, −0.0297 ± 0.0006 | −0.1284, −0.1286 ± 0.0019 (67σ) |
  | all | leptonic W | −0.0213, −0.0216 ± 0.0006 | −0.0089, −0.0086 ± 0.0004 | −0.0560, −0.0552 ± 0.0020 (28σ) |
  | all | neither | −0.0103, −0.0090 ± 0.0008 | −0.0036, −0.0026 ± 0.0006 | −0.0305, −0.0236 ± 0.0035 (7σ) |
  | m(tt̄) < 400 GeV | both W | −0.1647, −0.1677 ± 0.0021 | −0.0947, −0.0955 ± 0.0019 | −0.1493, −0.1509 ± 0.0026 (58σ) |
  | m(tt̄) < 400 GeV | leptonic W | −0.0676, −0.0682 ± 0.0018 | −0.0317, −0.0300 ± 0.0015 | −0.0623, −0.0614 ± 0.0024 (25σ) |
  | m(tt̄) < 400 GeV | neither | −0.0339, −0.0286 ± 0.0026 | −0.0133, −0.0094 ± 0.0021 | −0.0327, −0.0243 ± 0.0041 (6σ) |
  | high mass, central (32k events) | both W | −0.1714, −0.1669 ± 0.0105 | −0.1700, −0.1661 ± 0.0105 | −0.1880, −0.1852 ± 0.0112 (17σ) |
  | high mass, central | leptonic W | −0.0676, −0.0655 ± 0.0090 | −0.0655, −0.0621 ± 0.0090 | −0.0782, −0.0766 ± 0.0099 (8σ) |
  | high mass, central | neither | −0.0329, −0.0375 ± 0.0130 | −0.0308, −0.0350 ± 0.0132 | −0.0425, −0.0461 ± 0.0156 (3σ) |

  (high mass, central: m(tt̄) > 800 GeV and cos Θ within ±0.4.) The unknown initial state halves the signal except
  at high mass, where gg dominates. On the 4M events the weight raises the significance with both W from 48σ
  (0.0297/0.0006) to 67σ. With both W or the leptonic W the measurement agrees with the prediction within 1.5σ in
  all six mass bins, and on the 2M independent events without weight truncation (`records/wwState_notrunc_v8.npz`)
  within 2.1σ (all, both W, mixture, weighted: −0.1284 predicted, −0.1314 ± 0.0027 measured).
  **Open**: with neither W's rank-1 parameters the measurement is less negative than the prediction, on both sets
  of events. The statistic fixed before the independent events were read (mixture, weighted, all events):
  −0.0236 ± 0.0035 nominal and −0.0275 ± 0.0049 untruncated against −0.0305, that is 2.0σ and 0.6σ, 1.9σ together.
  Other statistics of the same events, chosen after seeing them, range from 2.1σ to 3.8σ together: weighted,
  truth, all: −0.0457 ± 0.0027 and −0.0478 ± 0.0038 against −0.0519 (2.3σ and 1.1σ);
  unweighted, truth, threshold: −0.0286 ± 0.0026 and −0.0207 ± 0.0036 against −0.0339 (2.1σ and 3.6σ). On the 6M
  events together, at threshold with the true initial state, the weighted difference is +0.0085, of which
  +0.0078 ± 0.0030 is in the terms rank 2 × rank 2 and +0.0007 ± 0.0005 in the single-W terms; no element of
  Θ stands out (largest pull 2.5 of 35). It is not explained by: the single-W artifact of the generated sample
  (folded with the measured single-W deviations it gives 0.0002 at most; journal 2026-12-09), the witness on
  undetected events, the gluon-fusion table, the per-side masses (all changed since the first result, deviation
  unchanged). Off-shell tops are disfavoured as the cause (about 2.5σ): the weighted difference at threshold
  sits in the events with both tops within 3 GeV of 172.5 GeV (+0.0113 ± 0.0040 nominal, +0.0142 ± 0.0057
  untruncated), not in the others (−0.0015 ± 0.0075, −0.0120 ± 0.0107); the split was made after the deviation was
  seen. This mode is not needed for the result
  (the leptonic W's rank-1 parameters are measurable); its deviation is carried as an open, unexplained point at
  about 2σ in the pre-stated statistic. Any further sample is read in that statistic first.
  The same on the 599k semileptonic MadSpin-decayed events (`records/wwState_ms_v8.npz`): the pre-stated
  statistic is −0.0500 ± 0.0089 against −0.0305, 2.2σ on the other side; the three sets together give
  +0.0033 ± 0.0027 (1.2σ) from the prediction, and MadSpin differs from the decay-chain events by 2.7σ. On the
  MadSpin events every mode is more negative than predicted, by 0.8σ to 3.3σ (both W, mixture, weighted:
  −0.1362 ± 0.0049 against −0.1289, 28σ from zero). So the deviation of this mode is not a property of the
  prediction that both generation routes agree on.
  Null controls, nominal events, 18 cells of mass bin and mode each: (a) to (c) agree with their exact
  expectations, largest pull 2.7 of 54 ((a), threshold, neither), with 8 cells at 2σ or more, partly correlated (a dedicated run with 27M angle draws on fixed
  boundary states gives +0.0001 ± 0.0004 per detected event, so the four positive pulls of 2.0 to 2.7 of (a) are a
  fluctuation); on the untruncated events the largest pull is 2.0. All, both W: (a) +0.0013 ± 0.0006 (expected
  0), (b) 0.0624 ± 0.0006 (0.0632), (c) 0.0698 ± 0.0006 (0.0700), (d) 0.0730 ± 0.0006 (no exact expectation: the
  W⁻ of another event is not in the state predicted for this event). The planted 5% scale error of the hadronic
  rank-2 terms shifts (a) by −0.0011 (both W), −0.0012 (leptonic W), −0.0010 (neither), each known to 0.0001: 4%,
  13% and 28% of the predicted signal, and 1.8, 3 and 1.7 times the statistical error of control (a) on 4M events;
  (b) and (c) shift by −0.0004 to −0.0010. The first result quoted −0.0038 with both W: most of that was the
  defect acting on the arbitrary witnesses of the undetected events, which no longer exist (my inference; the
  paired difference on the same events was not made). The shift of the weighted mean under the defect is not
  recorded yet; it is needed before the detector-level statement, where the response uncertainty belongs in the
  null.
- *validation*: non-negativity of Σ c_ab Θ_ab on random product states for every pattern of dropped parameters
  (seen to fail when a wrong set of indices is dropped); E[w] = E[λ] on the MadGraph events (planted defect: the
  W⁺ and W⁻ fermions exchanged); the LO correlations against explicit Dirac traces of gg, qq̄ → tt̄ (fails for the
  flipped sign of the gg C_rk term) and the W pair state with its decays against the closed-form decay chain of
  polarised tops, in every frame's triads (fails without the rotation between triads, and for a wrong relative sign
  of the decay amplitudes): `tests/test_ttspin_exact.py`. Null controls at
  the edge of the separable set: (a) for each event the product state that minimises its witness (expectation
  exactly 0), with decay angles generated from that state itself (it populates helicities that the SM state does
  not, so reweighting SM events has unbounded weights); planted defect: a 5% scale error of the hadronic rank-2
  terms, which a toy of the design review moves to −0.010; (b) a classically correlated state on the boundary of the
  positive-partial-transpose set, same generation; it is not on the witness's zero face (E[w] about +0.05), so its
  test is the comparison of E[w] with its own exactly computed expectation. Deep-interior controls, for gross
  errors only: (c) no tt̄ spin correlation (the product of the predicted single-W states), (d) the two W from
  different events. Each control is run through the same chain as the result, at every level. Implemented: all
  four (`ttspin.tightProduct`, `sampleDecay`, `sampleHelicities`, `reduced`; `wwState.py`).
- *beyond truth level* (WP3 to WP5; the truth-level argument does not carry over by itself):
  the witness is tight (its minimum over product states is 0), so any mis-scaling of the measured correlations
  moves a separable state below zero (a 10% over-correction of the hadronic rank-2 terms gives −0.02, 15% of the
  signal). Therefore: (i) the detector-level statement is a test of "separable at truth level, folded through the
  response" with the response uncertainty in the null, calibrated by control (a) folded through the same
  simulation; (ii) a selection that depends on the decay angles (lepton and jet thresholds, containment) makes the
  expectation a ratio, not linear in Θ: the witness is then built for the locally filtered state (a product filter
  keeps separable states separable) or events are weighted by 1/ε where ε > 0 everywhere, to be decided in WP5 from
  the measured efficiency; (iii) errors of ξ that depend on the decay angles (neutrino solution, jet assignment) are
  not migrations of a fixed state and are part of the folded null; (iv) backgrounds and wrong assignments are not
  spin-1 states and can give w < 0 on their own: they are subtracted with their uncertainty, not treated as a
  separable admixture.
- *reuse*: `bvana.ttspin` (correlationLO, rhoWW, predictWW, measurable, witness, witnessVariance), `bvana.joint`
  (dual functions).
- *cost*: minutes locally per 200k events; one condor job of under an hour for 4M.

### WP3 Observables and their calibration (objective 2)
- *definition*: for each observable O and each parameter θ, per topology and bin: the response matrix, the
  information per event relative to (a) the parton-level decay angles and (b) the in-jet bound, and the shift of the
  extracted θ under each model variation (FSR, ISR, hadronisation model, colour reconnection, MPI, shower recoil)
  and detector effect. Observables: E1C energy flow; charge flow (charge-weighted E1C with momentum power κ); E2C
  with energy powers n = 1 (the standard correlator) and n = 0.5, 2, resolved in the pair's separation and in the azimuth of the pair about the jet
  axis relative to x (without the azimuth it carries only ρ₀₀-type information); track-only variants; soft-drop
  subjet decay angle and momentum sharing; hadronic angles of resolved jets; N-subjettiness as a control. The
  soft-drop mass carries no direct polarization information; it enters through the selection (WP4).
- *prediction*: the round-4 efficiencies of E1C are reproduced. With two partons, declustering and E1C both return
  the decay angles, so they are compared after shower and hadronisation, where declustering is expected to be more
  sensitive to soft radiation and grooming. For W⁺ → ud̄ both prongs are positive (+2/3, +1/3): the analysing power
  of charge flow is set by the difference of the mean jet charges of a u and a d̄ jet, smaller than the u-versus-d
  separation of the LEP measurements, which therefore do not transfer directly. n > 1 trades hadronisation
  sensitivity for statistical power.
- *calibration with the leptonic W*: model stated before code: which response parameters float (rank-2 only for
  energy flow; a matrix, not per-parameter ratios, since several parameters are near zero), and how many
  independent states across bins identify them.
- *validation*: the exactly polarized samples (`TTsemi_W0`, `TTsemi_WT`) as known truths; the no-information
  control; for the calibration, at truth level, the W⁺ matrix after the full ℓ⁻ selection against the W⁺ matrix
  after the full ℓ⁺ selection, per bin (the method's irreducible systematic), repeated with the tt̄ spin correlation
  scaled between the SM state and the uncorrelated state by reweighting (a physical family; scaling it up is
  not, near threshold) (the assumption must survive or the test must expose it), and a planted
  response defect that is not a scale (non-diagonal, p_T-dependent). Compared as a second route: hadronic W⁺ against
  leptonic W⁻ in the same events through the CP map of the AN.
- *reuse*: `bvana.polar`, `bvana.frames`, `bvana.eecext`, the variation samples of round 4. New: charge flow,
  azimuth-resolved E2C and declustering estimators in the library.
- *cost*: records of the new estimators for the existing showered samples: about one records pass (decision 3).

#### WP3a New estimators: pair correlators and declustering (method card)
Revised after the design check (`reviews/20261210-wp3a-design.md`). Coordinates as in `bvana.polar`: for a jet with
axis â (helicity frame of `bvana.frames`: x toward the beam on the axis side), particle i has energy fraction zᵢ =
Eᵢ/ΣE, angle θᵢ to the axis and azimuth φᵢ; its position in the plane transverse to the axis is rᵢ = sin θᵢ (cos
φᵢ, sin φᵢ). For an ordered pair, dᵢⱼ = rᵢ − rⱼ, θᵢⱼ = |dᵢⱼ|, φᵢⱼ = arg dᵢⱼ (φⱼᵢ = φᵢⱼ + π). Every estimator is a
per-jet quantity whose mean is linear in ρ after reweighting by the true decay angles, which is all that
`polar.responseMatrix` and the fits need: none is required to be an unbiased estimator of a harmonic by itself.
- *definition (two-point correlator, energy power n)*: per jet, sums over ordered pairs i ≠ j in bins of the scaled
  separation u = θᵢⱼ E_J / (2 m) with E_J the energy sum of all constituents of the ungroomed jet (also for the
  charged-only variant) and m = 80.4 GeV, the nominal W mass, so that the scale does not move with the soft
  radiation in the jet; variant: m = the mass of the same particles as the pairs, for which the spectrum is
  self-normalised (Σ zᵢzⱼ uᵢⱼ² = 1/2 at small angles). A two-body decay of massless partons at m has
  u = sin θ* / (1 − β² cos²θ*), which is 1/sin θ* ≥ 1 for β → 1:
  - E2C⁽ⁿ⁾_k = Σ_{u in bin k} (zᵢzⱼ)ⁿ, with the self-pairs zᵢ²ⁿ in the first bin (without them the n = 1 spectrum
    is not collinear safe at zero separation; found by validation (d)): the separation spectrum, which carries the sin²θ* (ρ₀₀) information in
    the pairs between the two prongs (u ≳ 1); the pairs within a prong lie mostly at small u but reach u ≈ 1/sin θ*
    for radiation in the hard prong of an asymmetric decay, so every bin is a mixture, measured in (e);
  - A⁽ⁿ⁾_k = Σ_{u in bin k} (zᵢzⱼ)ⁿ e^{2iφᵢⱼ}: the alignment (Re ρ₊₋, Im ρ₊₋), a function of the unordered pair.
  Bins: u in [0, 0.5, 0.8, 1, 1.1, 1.25, 1.5, 2, 3, ∞) (edges fixed here, before any result). n = 1, 0.5 and 2;
  all particles and charged particles only. n = 1 is the standard correlator and collinear safe bin by bin; n ≠ 1
  is not and is a particle-level definition (n > 1 weights the hard core, n < 1 the soft particles); for n ≠ 1 the
  bin contents are not normalised (they scale with Σzⁿ of the two prongs), so they are used through the response
  matrix only.
- *what a two-point correlator cannot give*: a collinear-safe pair sum is symmetric in the pair, so it carries no
  harmonic that is odd under φ → φ + π: the D-type parameters (cos θ* e^{iφ*}, sin θ* cos θ* e^{iφ*}) and all
  charge-odd ones are outside it. They come from the one-point estimators (about an axis) and from declustering.
  As explicitly collinear-unsafe variants, benchmarked as such: D⁽ⁿ⁾ = 2 Σ zᵢⁿ⁺¹zⱼⁿ θᵢⱼ e^{iφᵢⱼ} / Σ (zᵢzⱼ)ⁿ θᵢⱼ and
  Qdip⁽ⁿ⁾ = Σ (Qᵢ − Qⱼ)(zᵢzⱼ)ⁿ θᵢⱼ e^{iφᵢⱼ} / Σ (zᵢzⱼ)ⁿ θᵢⱼ (two-body values β cos θ* e^{iφ*} and (Q₁ − Q₂) e^{iφ*};
  strongly diluted at hadron level).
- *moment form, n = 1 only, for the comparison with the one-point estimators*: S_k = Σ zᵢzⱼ θᵢⱼᵏ; s2 = 2 S₁²/S₂,
  A = Σ zᵢzⱼ θᵢⱼ² e^{2iφᵢⱼ}/S₂. Two-body values: s2 = 1 − β² cos²θ* and A = e^{2iφ*}, exact at any boost (the
  difference from sin²θ* is of order 1/γ²). Beyond two bodies s2 is biased upward by the pairs within a prong; it
  is not used for n ≠ 1, where it does not estimate sin²θ*. Identity: S₂ = 2 Σ zᵢ|rᵢ − r̄|², and the numerator of A is
  2 Σ zᵢ (rᵢ − r̄)² with positions as complex numbers and r̄ the energy centroid: about the centroid, A and S₂ are
  the one-point quantities. At n = 1 the pair forms therefore differ from the one-point ones only through the axis
  (centroid against jet, winner-take-all or boson axis); what is new is the separation spectrum and n ≠ 1.
- *definition (declustering)*: two subjets a, b with four-momenta p_a, p_b, p = p_a + p_b, and the decay angles
  (θ_a, φ_a) of a in the rest frame of p, in the helicity frame built on p (`spin.helicityAnglesP4`, subjet masses
  kept; same x convention as `frames.axisKinematics`). Subjets: (i) the two exclusive k_T subjets of all
  constituents (`cSub2`); (ii) groomed: the same two sets restricted to the soft-drop constituents (`cInSD`); a jet
  in which one set is then empty has no declustering estimate and is counted (the fraction is reported per sample
  and enters the efficiency). Even estimators (unchanged under a ↔ b, so no ordering is needed): P2(cos θ_a),
  sin²θ_a e^{2iφ_a}, cos θ_a e^{iφ_a}, sin θ_a cos θ_a e^{iφ_a} (a ↔ b sends cos θ_a → −cos θ_a and φ_a → φ_a + π).
  Odd estimators, with a = the subjet of larger jet charge (κ = 0.5): cos θ_a, sin θ_a e^{iφ_a}.
- *prediction*: at parton level with two partons: E2C and A are a single entry at u = sin θ*/(1 − β²cos²θ*) with
  weight 2 (z₁z₂)ⁿ and phase e^{2iφ*}; the declustering angles are the decay angles (identity response). After
  shower and hadronisation the information per jet and the stability under the model variations are unknown
  for every new estimator, and so is the comparison under the recoil variation; they are the result, calibrated
  on the exactly polarized samples. Expected sign only: the charged-only variants lose statistical power.
- *validation*:
  - (a) two-parton events with drawn (θ*, φ*) at γ = 2 to 10: the bin and weight of the single pair, s2 = 1 −
    β²cos²θ*, A = e^{2iφ*}, the declustering angles; fails for a wrong reference of the azimuth or its sign, a
    missing factor of the ordered-pair sum, the scale of u;
  - (b) a hand-computed jet of three particles at given (z, r): every bin content, S₁, S₂, A; fails for a wrong
    pair distance (two-parton events cannot see it: the single distance cancels);
  - (c) the n = 1 identities with the one-point quantities about the energy centroid (computed in the test with
    the radius sin θ, not with `jetEstimators`, which uses θ), on random jets of 3 to 60 particles in one grouped
    call, to rounding; the sum rule Σ zᵢzⱼ uᵢⱼ² = 1/2 of the own-mass variant, to the small-angle accuracy; fails
    for θᵢⱼ replaced by θᵢ + θⱼ, for powers of θ shifted in S₁, S₂, and for pairs leaking between jets;
  - (d) collinear splitting of one particle at its position: every n = 1 bin content and S₁, S₂, A unchanged to
    rounding; n = 0.5 and 2 changed; D⁽ⁿ⁾ and Qdip⁽ⁿ⁾ changed also at n = 1 (they are not safe);
  - (e) not a pass/fail test but a measurement on the showered sample: per bin, the fraction of the n = 1 content
    from pairs within one k_T subjet (`cSub2`), which says where the separation spectrum carries the decay angle;
  - (f) the exactly polarized samples `TTsemi_W0`, `TTsemi_WT` through the response of the unpolarized sample
    (a test of the fit and of the linearity, not of an estimator's definition), and the no-information control
    (azimuth randomised: A → 0);
  - (g) declustering: swapping the charges of the two subjets with the momenta kept leaves the even estimators
    unchanged and flips the odd ones; a hand-computed jet charge of a three-particle subjet (κ = 0.5); planted
    defect: the tag by energy instead of charge in the odd ones (their response to Δ must vanish).
- *comparisons, each naming its axis*: one-point estimators about the jet axis, the winner-take-all axis and the
  true boson direction; the separation spectrum (axis-free up to the x reference); declustering (frame of p).
- *reuse*: `polar.jetEstimators` conventions, `polar.responseMatrix` and the fits (they take any per-jet
  quantities), `spin.helicityAnglesP4`, `frames.axisKinematics`. New in the library: `polar.pairEstimators(z,
  theta, phi, charge, n, offsets, scale)` and `polar.subjetEstimators(pa, pb, charges)`.
- *cost*: pairs are O(N²) per jet (N ≈ 50); one records pass over the ntuples of the showered samples
  (constituents, `cInSD` and `cSub2` are stored): pilot on one sample first.

### WP3c The nominal shower: the CMS recoil default (user, 2026-12-11)
**Superseded the same day**: "Lets change the default to be recoil-to-top." The nominal stays `recoilStrategyRF = 0`
with `weightRF = 1` (today's `_r4` records); the CMS setting (option 1) is the variation "CMS recoil default"
(shift +0.016 ± 0.004 in ρ₀₀) and recoil-to-W (`weightRF = 0`) a second one, both in the shower production
(`planning/Vpol_shower_production_plan.md`). Nothing below is to be carried out; kept until the iteration closes.

"Fix the nominal to be the CMS default everywhere, but keep the other option as a systematic variation."
- *definition*: the generator-level nominal is Pythia 8.317 with `TimeShower:recoilStrategyRF = 1` (the b quark
  as recoiler for both colour lines of the first gluon of t → bWg: the default of Pythia 8.160–8.313 and so of
  the Pythia 8.309 of CMSSW 14_0); option 0 (the W as recoiler, with the wide-angle suppression `weightRF`) is
  the variation "RF recoil option 0". One constant in `studies/vpol/records.py` names the nominal tag; no script
  spells a sample tag.
- *samples*: the 4M set exists with option 1 (`TTsemi_tmpl{0..9}_r4_recoilRF1`, all record kinds; pair records
  of `tmpl0`). To re-shower with option 1 from their LHE events (same seeds): `TTsemi_ext1` (pool and training),
  `TTsemi_chain`, `TTsemi_pt450`, the polarized `TTsemi_W0`, `TTsemi_WT` and their untruncated versions. A pilot
  job per sample gives the cost; the other variations (CP5 up/down, CR1, CR2, CRoff, MPIoff, the stages, Herwig,
  Vincia, global recoil, no ME corrections) keep their shifts as measured against option 0 on the same events
  and are re-showered on option 1 with the 4M scale-out of WP3a (assumption stated in the note: a variation's
  shift does not depend on the recoil option at the precision quoted).
- *prediction*: the shift of option 0 against the new nominal is the mirror of the table of the note,
  −0.016 ± 0.004 in ρ₀₀, +0.003 ± 0.002 in Re ρ₊₋, −0.005 ± 0.003 in Re D, up to the change of the response
  (second order); the statistical precisions change by less than 2% (the two showers have the same jet yields
  within 1%: to be read off the records before the rerun); closure tests of `make_methods` close as now; the
  hard-process truth numbers do not change at all (same LHE events).
- *validation*: (i) the re-showered `tmpl0` chunk 0 reproduces the existing `_r4_recoilRF1` records bit for bit
  (done on 2026-12-10 for 2000 events); (ii) with the constant switched back, every script reproduces its
  committed output (the switch is the only change); (iii) the option-0 row of the regenerated recoil table
  against the prediction above; (iv) every number of the note that changes is listed with its cause, and a
  change beyond the prediction is investigated before it replaces the old number.
- *cost*: re-showers about 12 CPU-hours per 400k events (pilot first; storage on EOS, quota checked); the rerun
  of the record-based note scripts, about 10 CPU-hours with the two-step scripts.

### WP4 Selection, topologies, top reconstruction and backgrounds (in-scope item E)
- *definition*: three exclusive categories of the hadronic top (resolved, boosted W, boosted top); the
  reconstruction of both tops (b-jet assignment, neutrino), which the top frame and m(tt̄) need, with its resolution
  and bin migrations; requirements chosen for purity and for an efficiency that is a known function of the decay
  angles with small model dependence (flat where possible; in the boosted categories the in-jet requirement removes
  part of the range by construction); backgrounds and control regions; the bins of m(tt̄), p(W), y(W) fixed by
  resolution and yield. On the full-simulation pilot.
- *prediction*: category yields and purities of round 4 as the baseline; a selection that cuts on jet substructure
  sculpts the decay angle (round 4: the quark-dependent efficiency is a hard-process effect).
- *validation*: efficiency against the truth decay angles per category; the polarized samples through the
  selection; top-frame angles reconstructed against truth.
- *cost*: the existing pilot, and a small QCD multijet MC production (decision 6).

### WP5 Extraction, statistics and systematics
- *definition*: a binned likelihood with templates linear in the parameters (for WP6: normalized, ratios of
  quadratics in the coefficients), template statistics included,
  nuisances for the observable modelling (WP3), the selection and backgrounds (WP4) and the production modelling
  (matrix-element scales, PDF, top mass, top-p_T modelling, matching); intervals for the parameters in the physical
  region (`bvana.intervals`). Entanglement: a test statistic that depends only on measured parameters: a
  linear witness, chosen on a simulated sample independent of the one that gives its expectation (the only
  admissible choice in frame (i) with energy flow, since the moments involve the unmeasured rank-1 parameters);
  the moments (p₂² − p₃, unbiased estimators) in frame (ii) or with charge flow. The null is the set of states
  with positive partial transpose; the least favourable point depends on the statistic, so the size of the test
  is scanned over points of the boundary of that set (found by a semidefinite program for the witness; for the
  moments the boundary states whose partial transpose has a flat spectrum, such as pure product states), by
  pseudo-experiments. No Bayesian statement on entanglement: under the flat prior on the physical region a 3×3 state is separable-like (positive partial
  transpose) with probability 0.0002, so the prior would decide.
- *prediction*: the round-4 precisions for the single-W parameters within the change of binning.
- *validation*: coverage of the parameter intervals at the SM point and at a boundary point of the physical region;
  size of the entanglement test over the scanned boundary points and its power at the SM point; closure on
  an independent sample.
- *cost*: AN condor jobs, each after a `quick.py` run.

### WP6 New physics (objective 3)
Revised after the vibegraph pilot (journal, 2026-12-09) and its design check (`reviews/20261209-wp6-design.md`):
vibegraph does not reweight an existing LHE file, so the weights exist only on events it generates.
- *definition*: a sample of pp → tt̄ → bℓν b̄qq̄′ generated by vibegraph at the SM point of SMEFTsim
  `topU3l_MwScheme`, LO, with the run card of the MadGraph inclusive sample, m_b = 4.18 GeV,
  NNPDF23_lo_as_0130_qed, electroweak production included; orders `NP<=1` in production and in each top decay,
  `NP=0` in the W decays, `NPprop=0`. Each event carries the helicity-summed ratio |M(c)|²/|M(0)|² for a list of
  hypotheses, evaluated by vibegraph's joint polynomial in the coefficients; the helicity columns of the events
  are SM-sampled and are not used.
  - *Dependence on a coefficient.* The amplitude is of degree up to 3 in a coefficient that enters production
    and both decays (C_tW, C_φq3), so the ratio is a polynomial of degree up to 6 and not a quadratic. Seven
    values (0, ±c₁, ±c₂, ±c₃) fix it exactly for each event; production-only coefficients (C_tG, four-quark) are
    of degree 2 and need two non-zero values. The per-event polynomial coefficients are stored.
  - *What the orders mean.* The quadratic coefficient is the square of the single insertions plus the
    interference of the SM with two insertions at different vertices (decay and decay, production and decay). It
    lacks two insertions within one vertex and dimension 8, which are of the same order: it is neither the
    "dimension-six squared" of the literature nor a complete Λ⁻⁴ term, and the terms of degree 3 to 6 are beyond
    the order of the expansion. WP5's likelihood uses the polynomial truncated at second order (the templates are
    then ratios of quadratics); the linear-only result is quoted next to it, their difference is the truncation
    uncertainty, and the full dependence is a cross-check only.
  - *Pairs.* A 7-value scan along the diagonal cᵢ = cⱼ fixes the mixed second-order term exactly, together with
    the two 1D polynomials (the combination of (±cᵢ, ±cⱼ) does not when a coefficient enters a decay).
  - *Width.* The top width is kept fixed: the templates of WP5 are normalized per bin and use no rate
    information, and the rate changes of the weights are fixed-width numbers, not cross-section effects.
  - *Operators.* C_tW (real and imaginary) at the decay vertex; C_tG (real and imaginary) and the four-quark
    octets C_Qj18, C_Qj38, C_tu8, C_td8, C_Qu8, C_Qd8, C_tj8 in production (the right- and left-handed top ones
    polarize the tops with opposite signs); C_φq3 only rescales the vertex and is the null test; C_φtb and C_bW
    interfere in proportion to m_b. The restriction of the model fixes which coefficients can be moved at all, so
    the production keeps a wider set: in addition the colour-singlet four-quark operators (C_Qj11, C_Qj31, C_tu1,
    C_td1, C_Qu1, C_Qd1, C_tj1) and Im C_bW, Im C_φtb.
  - *Figure of merit.* The expected χ² of each operator with the covariance of WP5, per topology, estimated
    without the bias of the template statistics (the product of the shifts in two independent halves of the
    sample, Σ Δᵢᴬ Δᵢᴮ/σᵢ²); the trace distance between matrices as a covariance-free illustration.
- *CP*: by the CP map of the AN the CP-odd observables are combinations of the W⁺ and W⁻ matrices (sums of Im ρ₊₋,
  Im D, Δ, Re S; differences of the others), single and joint. The imaginary parts are naive-T-odd, not CP-odd:
  they are nonzero in the SM beyond LO, so their vanishing tests the LO simulation only.
- *prediction*: Re C_tW shifts the helicity fractions linearly (pilot: f₀ 0.697 → 0.764 / 0.637 at ±1 TeV⁻²).
  Im C_tW cannot polarize a W from an unpolarized top: its linear effect is absent from every single-W matrix and
  from the rate (pilot: −0.0004), up to the electroweak-production fraction of the qq̄ events, and appears in the
  WW (and top–W) correlations. Production operators leave the inclusive single-W top-frame matrix unchanged unless
  they polarize the tops. C_φq3: ratio (1 + c v²/Λ²)⁴ for every gluon-initiated event (qq̄ events carry the
  electroweak production in the same |M|²), no change of any normalized matrix.
- *validation*:
  - vertices: vibegraph's own tests of its amplitudes against the MadGraph 3.7.1 standalone references it ships
    for this UFO, run at the built commit: `vibegraph-lib/tests/standalone_jamps.rs` (O_tG in gg → tt̄ in both CP
    parities, C_tW and Im C_tW on the tbW vertex, the tb dipoles, Im C_bW) and `tests/amplitude_oracle.rs`
    (`uux_to_ttx_4f`: cQj11, cQj18, ctu1, ctu8). Not covered by them: cQj31, cQj38, cQu1, cQu8, ctd1, ctd8, cQd1,
    cQd8, ctj1, ctj8, C_φtb (real and imaginary) and the assembled decay chain; for these the comparison of |M|²
    with MadGraph standalone at a few phase-space points needs the user's permission for the MadGraph build with a
    non-SM model (denied to me), and the checks below are what stands in meanwhile;
  - C_φtb: the helicity fractions against the same analytic formula through the right-handed vector coupling
    (quadratic, plus the m_b-suppressed interference);
  - before the production, `vibegraph parameters` on the production restriction: every kept coefficient enters
    the couplings and is movable on its own (done for `restrict_top2.dat`: 23 of 24, cW does not enter);
  - SM point: the single-W matrices against the LO values at the sample's own masses (ρ₊₊ = 2.9·10⁻⁴ at m_b =
    4.18 GeV) and the top-pair spin correlations against `bvana.ttspin`; not against the MadGraph decay-chain
    samples, which depart from their own matrix element in these quantities. This tests no operator;
  - Re C_tW: the helicity fractions against the analytic LO formula with the anomalous Wtb couplings at each
    stored value (fixes the sign convention; fails for a wrong sign or a factor 2 in the coupling);
  - Im C_tW: the normal polarisation of the W (T-odd) against its analytic value linear in Im g_R, with the top
    polarisation taken from the sample's own spin correlation (the sign fails for a conjugation error);
  - chiral four-quark operators: the longitudinal top polarisation and the forward-backward asymmetry of qq̄ → tt̄
    linear in ctu8 against cQu8 (opposite signs), from the analytic LO interference, on the truth tops;
  - C_tG: the linear term of dσ/dm_tt against the published LO interference in a stated convention (fixes the
    sign relative to the literature bounds used for the ranking);
  - C_φq3: the per-event ratio on gg events (exact to rounding), the sample mean separately, and the null in the
    matrices; the linear Im C_tW term in the single-W top-frame bins as the noise null of the figure of merit;
  - the polynomial against `--reweight-exact` at values not used to fix it;
  - a reweighted sample against an independent vibegraph sample generated at c ≠ 0 (C_tW = 1, C_tG = 1, ctu8 = 1),
    in the helicity fractions and the m_tt spectrum (tests the reweighting, not the physics);
  - the effective sample size of the reweighted events at the quoted values;
  - planted defects: ctu8 and cQu8 swapped in the card; the sign of Im C_tW flipped; the sign of Re C_tW flipped.
- *by-product*: the SM sample is a third generation route for the W decay angle (the artifact of the MadEvent
  decay-chain samples, journal): ρ₊₊ of the hadronic W to 0.0007 needs about 1M events. Reading, stated in
  advance: vibegraph is independent code but follows MadEvent's decay-chain conventions. Agreement with the LO
  value excludes a shared convention as the cause of the artifact; agreement with the decay-chain samples (ρ₊₊ ≈
  −0.002) leaves a shared convention and shared physics both open.
- *tools*: `vibegraph` (built in `vpolgen/tools/vibegraph`); records through `lheTruth.py` extended by the weights.
- *operator choice*: a result, not an input: the operators of the top-sector conventions that enter the chain,
  ranked by their expected χ² at the present bounds (survey D), with the ones the literature singles out for
  spin observables; the set above is what the production keeps movable.
- *cost*: pilot 0.06 CPU s and 3 kB of LHE per event with 28 hypotheses; the polynomial mode costs per monomial of
  the amplitude, not per hypothesis. 1M events with the full hypothesis list: about 50 CPU-hours on condor,
  records below 1 GB on NFS (LHE not kept). The size is the user's decision.

### WP7 The note
Rebuilt from the outline below; a substance review per work package, then a reader pass.

## Outline of the note
1. Introduction: the three questions; what is measured and what is not.
2. The states: formalism for one and two spin-1 bosons; the decay map from the tt̄ spin state; frames; what a
   binned matrix is a property of; the SM states at truth level (WP2).
3. Observables: definitions; what each can measure (rank-1, rank-2); response, information against the in-jet
   bound, model dependence; comparison with the traditional observables (WP3).
4. Measurement: selection and topologies, top reconstruction, backgrounds, extraction, calibration with the
   leptonic W, systematic uncertainties, expected precision per bin (WP4, WP5).
5. Correlations and entanglement: the test, what is measurable, expected significance (WP5), frame-independent
   statements.
6. New physics: operators, effects, expected limits, CP-odd observables (WP6).
7. Conclusions and the measurement plan. Appendices: samples, validations, the studies of earlier rounds that still
   carry a conclusion.

## Budget
State on 2026-12-09: EOS user space 1.94 of 2.00 TB (1.46 TB of it in the unrelated `ECON_Jun02-2023`; `boostedV`
104 GB); group area 96%; NFS 188 of 200 GB (`vpolgen` about 45 GB of it); home 1.5 of 3 GB.
| Item | Batch | Storage |
|---|---|---|
| WP0, WP2 | AN condor jobs, < 100 CPU-h | none new |
| WP3 records of new estimators (re-shower with the CMS recoil default) | to be measured in a pilot job | to be measured; group area (decision 3) |
| WP6 reweighting | to be measured in a pilot job | weights only (small) |
| QCD multijet MC (small) | pilot (2026-12-17, cluster 86859122, 1 file of `QCD_PT-470to600_Mu`): 17 838 events, 1241 s CPU (70 ms/event, 3.5x the card's 20 ms [I]; the local known answer on the same sample took 28 ms with constituents, so the worker is slower [I]), 886 MB RSS; 6.86% written (known answer 6.7%). All 21 samples (0.63M events): about 12 CPU-h | 4.9 kB per written event: under 1 GB in the group area |
| WP4 unskimmed tt̄ NANO (user decision 2026-12-17, 20 files) | 884k events, about 17 CPU-h at the QCD pilot's worker speed (20.5 ms/event on the login node) | 1.07 kB per input event: about 1 GB, group area |
| Full simulation beyond the pilot | not decided | not decided |
No submission beyond AN condor jobs before the pilot numbers are reported and this table is filled.

## Decisions (user, 2026-12-09)
1. **Approved**, with the points below. The WW correlation and entanglement through the decays is to be
   demonstrated: check in the literature that it has not been seen; study frames other than the helicity frame (for
   instance x along the b quark) and the cuts other analyses use so that the effect does not average out (angle of
   the top to the beam, of the W to the top); show experimentally that the W matrix in the top frame is diagonal.
2. **Reading budget**: 50 papers in a first round; more only after its results.
3. **Storage**: the group area `/store/group/lpcpfnano/srothman/boostedV` (group node 336.7 of 350 TB on
   2026-12-09; checked with `eosquota -g lpcpfnano` before each production, never filled).
4. **Generator-level budget**: decided after the pilot jobs. Existing MC is reused wherever possible.
5. **Pythia recoil**: the CMS default for the nominal.
6. **QCD multijet**: a small MC production, enough for MC-only plots (sized after a pilot; part of WP4).
7. **Two-point correlators**: n = 1 as well as n ≠ 1.
8. **Operators**: which are useful is a result of WP6 (literature, reasoning, empirical tests); `vibegraph` is taken
   to work (its agreement with MadGraph is still checked at a few phase-space points as the known answer of WP6).
9. **Full simulation**: no decision given; the 2% pilot is used until one is (open question 4).

## Order
WP0 and WP1 first, in parallel; WP2 next (no production): its filtered-tt̄ comparison validates the frames that
everything else uses, its per-bin prediction fixes the frame and bins of the entanglement measurement, and its
two open surprises decide whether the top frame can serve as a reference; then WP3
and WP6 with their pilots; WP4 and WP5; WP7 throughout, closing with the reviews.
