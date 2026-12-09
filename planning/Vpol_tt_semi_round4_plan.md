# Vpol_tt_semi review round 4, plan

Source: `notes/Vpol_tt_semi_AN/human-review-4.md`, answers of 2026-12-05:
- report both frequentist (Feldman–Cousins-style, physical region) and Bayesian intervals;
- three exclusive categories, with the priority and separation optimised for sensitivity;
- 4M events per generator-level sample;
- the m_tt 700–1000 slice is stitched with the inclusive TTtoLNu2Q.

Replies go inline in human-review-4.md (`> Claude:`). This file replaces `planning/Vpol_tt_semi_merged_reco_plan.md`,
which is deleted. It is deleted itself when done; findings go to the journal.

## Contents
- [WP0 Workflow](#wp0-workflow)
- [WP1 Generator samples](#wp1-generator-samples)
- [WP2 Shower recoil and the truth W](#wp2-shower-recoil-and-the-truth-w)
- [WP3 MadGraph polarized samples](#wp3-madgraph-polarized-samples)
- [WP4 Statistics with physical constraints](#wp4-statistics-with-physical-constraints)
- [WP5 Closure](#wp5-closure)
- [WP6 Observables](#wp6-observables)
- [WP7 Frames and bases](#wp7-frames-and-bases)
- [WP8 Categories and selection](#wp8-categories-and-selection)
- [WP9 Detector level](#wp9-detector-level)
- [WP10 Systematics on the large samples](#wp10-systematics-on-the-large-samples)
- [WP11 AN text and questions](#wp11-an-text-and-questions)
- [Order](#order)
- [Reply notes](#reply-notes)

## WP0 Workflow
Review passes as files. The reviewer (or an-reader) writes its findings to a markdown file in the style of
human-review-N.md. The lead replies inline (`> Claude:`). The reviewer then reads the replies and adds follow-ups.
The pass ends only when the reviewer marks every item resolved.
- AN passes: `notes/<AN>/agent-review-<N>-reader.md`. Code and results passes:
  `notes/<AN>/agent-review-<N>-<topic>.md`, kept with the human reviews.
- Edits: CLAUDE.md (workflow step 6), `.claude/agents/reviewer.md`, `.claude/agents/an-reader.md`, and the an-writing
  skill (review cycles).

## WP1 Generator samples
- Nominal: 4M ℓ+jets decay-chain events, p_T(W_h) > 180 GeV, made of tmpl0,1,3,4,5 and chain (2.4M distinct LHE)
  plus four new LHE runs of 400k with new seeds. The shower variations shower the same LHE.
- Variations, all on the same 4M LHE:
  - CP5 up and down;
  - CR1 and CR2;
  - the CP5 eigentunes;
  - Herwig;
  - Vincia (PS only, with the same Lund hadronization);
  - recoil settings (WP2);
  - stages LO / FSR / Had.
- Merged regime: pt450 to 4M.
- Polarized W0/WT: as needed for WP3.
- Storage: about 4.6 GB of records per 4M sample, and about 20 samples. NFS has 8 GB free (192/200 GB) and EOS
  user space has 0.35 TB free. Plan: slim the records (float32, only the arrays used), stage on EOS through xrootd,
  and run the AN scripts on condor (submit_an.py already stages through EOS). The scope rule "generator-level outputs
  on NFS" changes: ask the user.
- Jobs: Pythia about 0.5 h per 20k events and Herwig about 2.5 h. Groups are sized to about 1–2 h, and submission
  ramps up gradually.

## WP2 Shower recoil and the truth W
- Question: does the shower or FSR move the W momentum between the hard process and the final state? Measure it in
  Pythia and Herwig as the W momentum after the shower versus the LHE W, per stage.
- Recoil switches:
  - Pythia: `TimeShower:recoilToColoured`, `SpaceShower:dipoleRecoil`, `TimeShower:recoilDeadCone`, and the
    resonance-decay recoil options (to check in the Pythia manual);
  - Herwig: the `KinematicsReconstructor` options (`ReconstructionOption`, `FinalStateReconOption`, `InitialStateReconOption`)
    and the dipole shower.
- Effect on the truth ρ, on the fitted ρ, and on the E1C response. This goes in a new appendix "Shower recoil".

## WP3 MadGraph polarized samples
Why the MadGraph {0}/{T} samples are not fully polarized in our frame. Hypotheses to test:
- (a) the reference frame: MadGraph defines the polarization in the partonic c.m. frame (or the frame given by the
  `polarization` option), not in our lab helicity frame;
- (b) the shower recoil (WP2);
- (c) the tt̄ frame is not the production frame;
- (d) off-shell and interference terms, which are dropped in the polarized calculation.

Tests: ρ at the LHE level in MadGraph's frame and in ours; the same after the shower; documentation of the MadGraph
polarized implementation (literature skill: Buarque Franzosi, Mattelaer, Ruiz, Shil 2020).

## WP4 Statistics with physical constraints
- Parametrise ρ as positive semidefinite: ρ = LL†/tr(LL†) (Cholesky), which also gives |ρ_ij| ≤ 1 and the triangle
  inequalities.
- Profile likelihood ratio, from the same Gaussian information or moment likelihood, within the physical region.
- Neyman / Feldman–Cousins construction with toys, per parameter and for a few derived quantities. The cost has to be
  measured (one fit takes about a millisecond; toys per grid point run on condor).
- Bayesian: MCMC with a flat prior over the PSD set. Its coverage is checked with toys.
- Section 6.6 (template noise): replace the "constrained/unconstrained" label with intervals that include the
  template noise (noise-inflated covariance, or toys with resampled templates).
- Code: `bvana.polar`, with unit tests against analytic cases (a 1D bounded Gaussian, FC tables).

## WP5 Closure
- Many more pseudo-experiments (≥ 10⁴ per point) for the pull distributions.
- Bias versus shift per observable, both in units of σ and absolute.
- Explain the W⁺/W⁻ difference.
- On the 4M samples (template noise ÷ √10).
- Answers in the reply: which parameters are fixed when only the even ones are fitted, and which method is nominal.

## WP6 Observables
- z denominator: the jet energy instead of the sum over particles.
- State in the AN which forms are used (finite-boost or boost-insensitive), and why θ estimators are boost-insensitive.
- Larger radii for the E1C (AK12, AK15), and an event-adaptive radius (out to the nearest other jet). Axis and energy
  stay from AK8.
- Explicit two-subjet declustering (exclusive kT, two subjets) with the subjet axes as quark directions. Compare its
  information with the E1C.
- A table of the correlation per harmonic and per stage (LO / FSR / Had / full).
- The same per-stage analysis for the charge-flow observables, with a clearer structure for Sections 7.x.
- Jet charge at LEP (arXiv:2608.15367, 2608.15357): what they do differently (literature skill).
- Why hadronization moves P2 back toward the partons (Fig. 9).
- The P2 requirement: its effect on the systematics.
- pT weights versus the hadronization/CR uncertainty: reconcile with the earlier result (ZX / Vpol journals).

## WP7 Frames and bases
- Frames that enhance interference or entanglement: the b-direction x axis (existing), tt̄-aligned frames (helicity
  basis, beam basis, the "off-diagonal" basis), with the information per frame.
- The joint matrix: correlations per basis (helicity, beam, off-diagonal).
- Is ρ diagonal in the top rest frame? Measure ρ of W in the top rest frame (b direction as z) at truth, and
  quantify the off-diagonal elements.

## WP8 Categories and selection
- Categories:
  - resolved: two AK4 W jets plus a b jet;
  - boosted W: a two-prong AK8 jet plus a b jet;
  - boosted top: a three-prong AK8 jet.

  They are exclusive. The priority and the boundaries (topology, top pT, m_tt) are chosen by the summed
  information per 100 fb⁻¹. Generator level first (the 4M nominal), then detector level.
- Resolved: W from two AK4 jets (assignment by mass and b-tags), quark directions from the jet axes, and its
  information.
- Selection options: two b-tags, a third-b veto, a nearby-jet veto for merged jets, and extra jets near the W jet as a
  control of uncontained jets (detection without the mass window).
- Symmetric leptonic and hadronic selections: the cost in events and the restored equality of ρ (QUESTIONS item 6).

## WP9 Detector level
- `ttRecoRecords`: add the generator m_tt (from GenPart) for the stitching. Rerun the records of the inclusive sample
  and the slice (pilot2 and pilot3) on condor.
- Stitching: inclusive with m_tt outside 700–1000, plus the slice.
- Merged records (`ttMergedRecords.py`): three exclusive kT subjets, the W pair, estimators, truth. Resolved
  candidates (AK4) in the same records.
- Purity, correlations and σ(ρ) per category at detector level. AN Section 10 gets the pilot results.
- QCD background: quantify from the 1/400 MuEnriched pass rate and cross section (QUESTIONS item 2).
- Lepton matching fix (QUESTIONS 3): the dressed lepton is matched through its source pointer (CMSSW change,
  cmssw-dev skill), for the scaled-up production.

## WP10 Systematics on the large samples
- All variations on the 4M samples. The 400k-sample studies are dropped from the AN.
- Observable design choices (pT versus energy weights, P2 requirement, radius) evaluated with these systematics.
- Vincia to separate shower from hadronization.

## WP11 AN text and questions
- Smaller items:
  - the resolved topology in the introduction; remove "missing cross sections";
  - Eq. 1 typo; Eq. 2 split into lines with x, x*;
  - Section 2.5 definitions (ξ, B, connected correlations, dual functions) with a citation;
  - typesetting of Section 3.6;
  - Table 8 width; more detail in Section 4.4;
  - Eq. 11 index letter and its derivation; the meaning of ξ = 0.
- QUESTIONS: remove the answered items 1–6 and record the answers in the journal.

## Order
1. WP0 and the LHE runs of WP1 (long lead).
2. WP2/WP3 (understanding; they decide what the truth is).
3. WP9 records (condor).
4. WP4, WP5, WP6, WP7 on the samples as they arrive.
5. WP8 and WP10.
6. WP11 throughout.

Each WP gets a reviewer pass (WP0 scheme) and the AN gets an an-reader pass.

## Reply notes
Facts for the inline replies in human-review-4.md (done items):
- Intro: resolved/boosted-top topologies paragraph added (ΔR ≈ 2m_W/pT; categories in Section sel); "missing cross
  sections" removed (intro, App. xsec caption).
- Eq. 1: not a typo; the denominator also sums over the helicity (normalises the trace); rewritten with explicit Φ.
- Eq. 2: split (matrix with ρ+-, ρ+-*; definitions of D, S, Δ in Eq. thetadefs).
- 2.2 diagonal in the top frame: LHE tmpl0/1/3, all six off-diagonal parameters consistent with 0 within ±0.008 (σ 0.002–0.004 per
  400k sample), ρ00 0.69, Δ ∓0.30; lab frame Re D ≈ 0.09, Re S ≈ ±0.034. Reason: an unpolarised top; each W helicity
  needs a different top spin projection along the W axis, so interference needs top polarisation. Measurable: top
  polarisation transverse to the W axis (macros on the 4M samples, WP7).
- 2.5: ξ = the same as Section 2.1 (pointer added); B_a defined as the coefficient matrices of ξ_a (B_ρ00 =
  diag(−1/2,1,−1/2)); connected correlations derived from the product state; dual functions written out (Eq. dual);
  citation for the general formalism: pending the literature batch (Ashby-Pickering 2209.13990 to verify for the dual /
  Wigner-P functions).
- 3.6: rewritten with the paths in a list (justification gaps); 2025 and 2026 MC stand-in per PPD.
- Table 8: shorter headers in make_genselection.py (definitions in the caption); regenerated in the next condor batch.
- Eq. 11: index j, acceptance ε_j; derivation Eq. linderiv; production-model term = covariance over the bin of δξ(Φ)
  with the local response; ξ = 0 is diag(1/2, 0, 1/2) (transverse, equal ± fractions), not the zero matrix.
- 3.1: truth = hard process, before any recoil (made explicit).
- Statistics: bvana.intervals (PSD via Cholesky, profile LR + Neyman/FC with replica toys, MCMC flat prior = Hilbert-
  Schmidt); tests incl. FC Table X (verified in the PDF) and rejection sampling; 4 mutants caught.
- MadGraph: see journal 2026-12-05 (truncation hypothesis; *_notrunc tests).

- MadGraph polarized: solved, the weight truncation of the unweighting (trunc_error 1e-2). {T} untruncated f0
  −0.0008 ± 0.0035 (shape χ² 14.8/18); {0} 1.0045 ± 0.0024; the SM chain is unaffected (0.5765 vs 0.5776). Not the frame
  (MadGraph frame = me_frame, default partonic c.m. = tt rest frame, 1912.01725 App. A.3; top frame f0 0.20); not the
  shower (LHE level); helicity recycling and MC helicities 0.013. AN item 5 of Polarized samples; macros make_mgtests.
- Frames (make_frames_rho): x → b maximises interference (lab and tt frames); top frame diagonal; the tt/beam frame
  maximises the connected correlations (0.146 vs 0.10 lab); no entanglement by Peres in any frame (the top-frame
  negative λmin is reproduced by the separable null test). AN paragraph after tab:xaxis.
- Shower recoil (Pythia docs TimelikeShowers.xml): in t → bW the first gluon from b recoils against the W
  (recoilStrategyRF 0, weightRF since 8.314; option 1: b recoils for both colour lines); MEcorrections for t → bWg.
  Variations on the 4M: recoilRF1, noMEC, globalRecoil; Herwig General, Maximum (partner), dipole (OffShellInShower for
  t, W). Dipole: energy-momentum warnings ≤ 0.3 GeV, 1/60 events lost.
- Vincia: ~5× slower than the simple shower (4.5–5 h per 50k); 4e-5 of events fail W = d1 + d2 for the leptonic W
  (vpolio now drops ≤ 1e-3 with a message). Resubmitted as r4_vincia1, one chunk per job.
- LEP jet charge (DELPHI 2608.15357/15367): not jet charge: the unweighted charge flux of all tracks with pT > 2 GeV vs
  the polar angle to the e− beam; a sin 2θ modulation ∝ Σ R_q Q_q A_FB^q; the threshold removes charge-symmetric
  g→qq̄ pairs ("contribute only through Poisson fluctuations"). Our analogue: Qk0 with thresholds 1, 2, 4 GeV (new
  variants, in the variation samples; evaluated on the reseed sample). Hemisphere charges at LEP: ⟨Q_F − Q_B⟩.
- QCD background (question 2): to answer from the pilot: 1/400 MuEnriched 470–600 events pass (journal 2026-12-02).
- Category smoke test (40k events): two b tags outside the W jet: purity 85% → 93%, σ(ρ00) 0.0079 → 0.0126; a ring
  veto costs 40% of the events at no purity gain; resolved competes with boosted W up to 350 GeV.
- Deferred to the next generator production: the prompt-lepton removal of the AK4 inputs by ancestry instead of the
  Delta R match (records review item 5), so that the nominal and its variations keep the same definition this round.

