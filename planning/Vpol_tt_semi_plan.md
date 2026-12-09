# Vpol_tt_semi: plan of iteration five

Source: `Vpol_tt_semi_step_5.md` (step 4 there). Status: **draft for the user's approval; nothing below is started
except WP0 preparation and the metadata-only literature discovery.** Estimates of cost are estimates, from the costs
recorded in the journal for the earlier rounds.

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
- The **top rest frame** joins the laboratory helicity frame: there the single-W matrix is a standard candle (the
  helicity fractions, known to NNLO and measured), which gives objective 2 a calibration target and objective 3 its
  most direct observable.
- The **leptonic W calibrates the hadronic one in data**: by CP, the matrix of a hadronic W⁺ (ℓ⁻ events) equals that
  of a leptonic W⁺ (ℓ⁺ events) at production, so the ratio of the two measurements is the analysing power of the
  hadronic observable, up to acceptance. This turns the dominant model dependence (shower and hadronisation of the
  response) into a measured quantity; how far the acceptances allow it is a result of WP3.
- **What the hadronic side can measure is stated first**: energy flow is even under exchange of the two quarks, so
  it gives the five rank-2 parameters; the three rank-1 parameters need a charge or flavour observable (charge
  flow, charm tag). Every correlation and entanglement statement is made for the measurable subset, with the full
  state as the truth-level reference.
- New physics enters by **matrix-element reweighting of the existing LHE events** (the machinery of
  `me_weights.py`), so no new showered production is needed for the SMEFT scans.

## Work packages
Each has its method card (user-level CLAUDE.md, *Work packages*). New methods get a design check before code.

### WP0 Library (first; rewrites depend on it)
The audit is `planning/library_audit.md` (its §3 lists the functions): a study package in `analysis/bvana/` (records loader with event joins, pooling and
the subsample mode that `quick.py` needs; constants; `dataCov`, `projectedPrecision`, `fitFixed`, `pullSummary`;
table writer; one condor job writer), each with a known-answer test; `make_estimators`' shared functions move there;
the seven dead scripts and the generated files nothing reads are deleted.
- *validation*: every moved function reproduces the committed `numbers_*.tex` of round 4 bit for bit
  (`numdiff.py` empty) on the scripts that survive; subsample mode: a subsample's estimate agrees with the full
  sample's within its error, and fails when the event join is deliberately offset by one row.
- *cost*: local; no batch.

### WP1 Literature survey
Scope, candidates and the proposed reading list: `literature/surveys/vpol-iteration5/` (`scope.md`,
`candidates.md`, `selection.md`). Discovery is done, from metadata only: 1328 candidates over 383 search and
citation routes; 56 proposed for reading (A: spin density matrices and quantum information in top and W systems,
15; B: hadronic polarimetry, 11; C: energy and charge flow and correlators, 12; D: SMEFT in top decay and tt̄
spin, 13; E: tools, 5), 689 listed from their abstracts, 583 excluded. Proposed: 6 readers in parallel on Opus,
about 1.5–2M tokens of source text, 1–2 h, then the synthesis with its citation checks; a cheaper variant (47
papers, 5 readers) is written out in `selection.md`. One paper (L3, jet-charge asymmetry) has no arXiv version
and needs the CERN preprint or a download by the user. The reading budget is decision 1.

What the abstracts suggest, **none of it verified** (no full text read), and how the plan uses it:
- No paper was found on the joint W⁺W⁻ state of the two top decays; the nearest are the top–W pair after one
  decay, the tomography of t → Wb, and the bW matrix. WP2 is therefore new, has no published reference value,
  and carries its own validation; the tt̄ spin correlations of the same events are the tie to the literature.
- Bases chosen event by event define states whose properties depend on the basis, and one paper argues that
  collider measurements cannot test locality. The note's entanglement statements are worded as properties of
  the reconstructed matrix in a stated frame, and Bell-type quantities are reported as numbers, not as tests.
- A hadronic W whose two quarks must lie in one jet loses the part of the decay-angle range beyond an edge set by
  m/(p_T R): a bound on every hadronic observable of the boosted topologies. WP3 measures the information against
  this bound, not only against the full parton-level decay.
- CP-odd operators are reported to show only in the off-diagonal elements reached through azimuthal angles,
  which for a hadronic W need quark–antiquark separation: objective 3c on the hadronic side depends on charge
  flow or flavour tagging (WP3); on the leptonic side it does not.
- Theory exists for one-point charge correlators of polarized boson decays and for spin-dependent two-point
  correlators; no energy-correlator polarimeter calibrated against a leptonic W was found.
- MadGraph can now write production spin density matrices to the LHE file; whether that, or any tool, covers a W
  that is an intermediate resonance of a top decay is the first question for the tools reader. `vibegraph`
  (README): leading order, MadGraph cards and UFO models, SMEFTsim validated, reweighting 200–1000 times faster
  than MadGraph by its own account, no polarized intermediate resonances. WP6 needs only full-chain matrix
  elements, so that limitation does not block it.

### WP2 The states at truth level (objective 1)
- *definition*: from the LHE decay fermions, in bins of m(tt̄), W momentum, W rapidity and production angle:
  ρ(W_had), ρ(W_lep) (8 parameters each) and the joint 9×9 ρ_WW (80), in (i) the laboratory helicity frame of each
  W, (ii) the top-rest-frame helicity frame, (iii) the tt̄ helicity basis used for top spin correlations. Derived:
  purity and entropy of each W; correlation matrix c_ij; negativity of the partial transpose (in 3×3, positive
  negativity is sufficient for entanglement, not necessary); a Bell-type (CGLMP) expectation; mutual information;
  further quantities (discord, magic) as the survey supports; the same for the top–W pairs (leptonic top with the
  hadronic W and the reverse), where the literature expects entanglement near threshold. Rotation invariants of the rank-2 tensor of each W as
  the candidates for frame-independent statements.
- *prediction*: top frame, LO: F₀ = m_t²/(m_t² + 2m_W²) ≈ 0.70, F_R = 0; the round-4 laboratory values are
  reproduced. WW correlations are inherited from the tt̄ spin correlation through two top decays, so they are
  expected to be weak and to grow at threshold and at high m(tt̄) with central production; whether the reduced WW
  state is entangled anywhere is **unknown** and is the first result. A matrix reconstructed in an event-dependent
  frame and averaged over a bin is not the state of one system: the note says for each quantity what it is a
  property of.
- *validation*: pairing W_had and W_lep of different events gives c_ij = 0 and measures the positive bias of the
  negativity estimator at finite statistics; a state injected by reweighting the decay angles to a chosen entangled
  ρ is recovered on an independent sample; the tt̄ spin-correlation coefficients of the same events agree with
  their LO values from the literature. Planted defects: a swapped W charge, a wrong frame axis sign.
- *reuse*: `bvana.spin`, `bvana.joint`, `bvana.intervals`, the 40M-event LHE truth records.
- *cost*: local or a few AN condor jobs; no new production.

### WP3 Observables and their calibration (objective 2)
- *definition*: for each observable O (E1C energy flow; charge flow, the charge-weighted E1C with momentum power κ;
  E2C with energy powers n = 0.5, 1, 2; track-only variants; soft-drop subjet decay angle and momentum sharing;
  hadronic angles of resolved jets; N-subjettiness as a control) and each parameter θ: the response slope, the
  information per event relative to the parton-level decay angles (efficiency), and the shift of the extracted θ
  under each model variation (FSR, ISR, hadronisation model, colour reconnection, MPI, shower recoil) and detector
  effect, per topology and bin.
- *prediction*: the round-4 efficiencies of E1C are reproduced; in the boosted topologies every observable is
  bounded by the in-jet truncation of the decay angle; the declustering angle is expected to be the best
  single observable for the rank-2 parameters at parton level and more sensitive to soft radiation and grooming;
  charge flow has a small analysing power (set by the jet-charge separation of u- and d-type quarks) that the
  survey of the LEP measurements calibrates; n > 1 trades hadronisation sensitivity for statistical power.
- *validation*: the exactly polarized samples (`TTsemi_W0`, `TTsemi_WT`) as known truths; the no-information
  control (decay angles randomised); the CP relation between the hadronic and leptonic W as the in-data
  calibration, tested on simulation with a planted response defect (a scaled estimator) that it must recover.
- *reuse*: `bvana.polar`, `bvana.frames`, `bvana.eecext`, the variation samples of round 4. New: charge flow and
  declustering estimators in the library.
- *cost*: records of the new estimators for the existing showered samples: about one records pass (decision 3).

### WP4 Selection, topologies and backgrounds (in-scope item E)
- *definition*: three exclusive categories of the hadronic top (resolved, boosted W, boosted top) with the
  requirements chosen for purity and for independence of the W polarization (a selection efficiency flat in the
  decay angles), on the full-simulation pilot; backgrounds and their control regions; the bins of m(tt̄), p(W),
  y(W) fixed by resolution and yield.
- *prediction*: category yields and purities of round 4 as the baseline; a selection that cuts on jet substructure
  sculpts the decay angle (round 4: the quark-dependent efficiency is a hard-process effect).
- *validation*: efficiency against the truth decay angles per category; the polarized samples through the
  selection.
- *cost*: the existing pilot; more full simulation is decision 4.

### WP5 Extraction, statistics and systematics
- *definition*: a binned likelihood with templates linear in the parameters (quadratic in Wilson coefficients),
  template statistics included, nuisances for the systematics of WP3 and WP4; intervals in the physical region
  (`bvana.intervals`); derived quantities (negativity and the like) with intervals from the same likelihood.
- *prediction*: the round-4 precisions for the single-W parameters within the change of binning.
- *validation*: coverage by pseudo-experiments at the SM point and at a boundary point of the physical region;
  closure on an independent sample; the injected states of WP2; an unbiased estimate of derived nonlinear
  quantities where the naive one is biased.
- *cost*: AN condor jobs, each after a `quick.py` run.

### WP6 New physics (objective 3)
- *definition*: per-event weights w(c) = w₀ + Σ cᵢ wᵢ + Σ cᵢcⱼ wᵢⱼ from the ratio of LO matrix elements of the full
  chain pp → tt̄ → bℓν b̄qq̄′ at the LHE momenta, for the operators that change the decay vertex (O_tW real and
  imaginary, O_φtb, O_bW, O_φq3) and the production spin structure (O_tG real and imaginary, a representative
  four-quark set); effect on every parameter of WP2 and expected limits per operator with the likelihood of WP5,
  per topology, and the trace distance between the SM and modified matrices as a single figure of merit. CP-odd:
  the imaginary parts of ρ and of the joint matrix, which vanish at LO in the SM.
- *prediction*: Re C_tW shifts the helicity fractions linearly, Im C_tW generates the normal W polarization
  (formulae to be cite-checked in WP1); production operators leave the single-W top-frame matrix unchanged and
  move the WW correlations.
- *validation*: weights at c = 0 are 1; a reweighted sample against a sample generated at c ≠ 0 (independent
  events); the analytic helicity fractions; planted defect: two operators swapped.
- *tools*: MadGraph standalone with an SMEFT UFO model (as `me_weights.py`); `vibegraph` evaluated in one
  time-boxed day against MadGraph at fixed phase-space points (agreement of |M|² to 10⁻⁶ relative, speed per
  point) and used only if it passes.
- *cost*: reweighting jobs over the LHE records (decision 3).

### WP7 The note
Rebuilt from the outline below; a substance review per work package, then a reader pass.

## Outline of the note
1. Introduction: the three questions; what is measured and what is not.
2. The states: formalism for one and two spin-1 bosons, frames, what a binned matrix is a property of; the SM
   states at truth level (WP2).
3. Observables: definitions; what each can measure (rank-1, rank-2); response, information, model dependence;
   comparison with the traditional observables (WP3).
4. Measurement: selection and topologies, backgrounds, extraction, calibration with the leptonic W, systematic
   uncertainties, expected precision per bin (WP4, WP5).
5. Correlations and entanglement: what is measurable, expected significance, frame-independent statements.
6. New physics: operators, effects, expected limits, CP-odd observables (WP6).
7. Conclusions and the measurement plan. Appendices: samples, validations, the studies of earlier rounds that still
   carry a conclusion.

## Budget
State on 2026-12-09: EOS user space 1.94 of 2.00 TB (1.46 TB of it in the unrelated `ECON_Jun02-2023`; `boostedV`
104 GB); group area 96%; NFS 188 of 200 GB (`vpolgen`); home 1.5 of 3 GB.
| Item | Batch | Storage |
|---|---|---|
| WP0, WP2 | AN condor jobs, < 100 CPU-h | none new |
| WP3 records of new estimators | to be measured in a pilot job | to be measured; at most 30 GB on EOS (decision 2) |
| WP6 reweighting | to be measured in a pilot job | weights only (small) |
| Full simulation beyond the pilot | decision 4 | decision 4 |
No submission beyond AN condor jobs before the pilot numbers are reported and this table is filled.

## Decisions for the user
1. **Reading budget of the survey** (proposal in `literature/surveys/vpol-iteration5/selection.md`).
2. **Storage**: 12 GB are free on NFS and about 60 GB on EOS. `vpolgen` holds about 45 GB of the 188 GB on NFS
   (`records` 25 GB, `reco` 14 GB, `condor` 3 GB; every generator directory is below 1 GB), so most of both
   quotas is held outside this project and a cleanup inside it frees little. Either you free space elsewhere, or
   the new records are sized to the present headroom (proposed until then: slimmed records on EOS, at most 30 GB).
   Nothing is deleted without your list.
3. **Generator-level budget** for WP3 and WP6, after the pilot jobs.
4. **Full simulation** (open question 4): stay with the 2% pilot for this iteration (proposed: the iteration's
   new content is at generator level and the pilot serves WP4), or scale out.
5. **Pythia recoil default** (open question 13): re-shower the nominal with the CMS default (proposed, with the
   WP3 records pass, since every calibration number depends on it), or keep and quote the shift.
6. **QCD multijet** (open question 8): data-driven sideband as the method, no production now (proposed).
7. **Operator set** of WP6 and whether to spend the day on `vibegraph`.
8. Scope: anything in the objectives above to strike or add.

## Order
WP0 and WP1 first, in parallel; WP2 (no production) next, since its answer (is there measurable WW entanglement,
and where) shapes the rest; then WP3 and WP6 with their pilots; WP4 and WP5; WP7 throughout, closing with the
reviews.
