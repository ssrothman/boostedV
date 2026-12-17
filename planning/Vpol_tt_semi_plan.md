# Vpol_tt_semi: plan of iteration five

Source: `Vpol_tt_semi_step_5.md` (step 4 there). **Approved by the user on 2026-12-09** with the decisions below;
design check `reviews/20261209-iteration5-design.md` (21 items, closed). Rebuilt on 2026-12-17 to the current state:
the full method cards of the finished work packages and their round-4 results are in git history (bacb12b), the
journal and the AN. Decisions in force and open questions: `Vpol_tt_semi_QUESTIONS.md`.

## Contents
- [Objectives](#objectives)
- [Approach](#approach)
- [Rules in force](#rules-in-force)
- [Status of the work packages](#status-of-the-work-packages)
- [Work packages still to do](#work-packages-still-to-do)
- [Budget](#budget)
- [Decisions](#decisions)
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

## Approach
- The study is organised by question (what is the state, how well does each observable measure it, what new physics
  moves it); the note follows the outline of 2026-12-16 (QUESTIONS, *Document and repository conventions*).
- **The WW state is the tt̄ spin state seen through the two decays.** At LO each decay t → Wb maps the top spin onto two
  of the three W helicities, so the WW state is entangled where the tt̄ state is; bin-averaged states are separable
  in every frame (WP2), and the entanglement is shown by an event-dependent witness (WP2b).
- The **top rest frame** joins the laboratory helicity frame: there the single-W matrix of unpolarized tops is
  diagonal (F₀ and nulls), a consistency test, not a calibration (lead, 2026-12-16).
- The **leptonic W calibrates the hadronic one** by decay-mode independence (hadronic W⁺ in ℓ⁻ events against leptonic
  W⁺ in ℓ⁺ events); the selection on the partner W breaks it through the spin correlation, which WP3 measures first.
- **What the hadronic side can measure**: energy flow gives the five rank-2 parameters for either W charge; the three
  rank-1 parameters need a charge or flavour observable. Entanglement statements use only measured parameters.
- **New physics** enters through the 86 EFT hypotheses that vibegraph writes on every tier-1 event, with the dedicated
  samples E1 (C_tG) and E3 (C_tW) for what weights cannot carry (colour flow, top line shape).

## Rules in force
From `Vpol_tt_semi_QUESTIONS.md`, where they are quoted and dated:
- round-5 work uses round-5 MC only (the vibegraph tier-1 samples and the CMS MiniAOD of our NANO productions);
  round-4 samples and MadGraph-only effects are out of scope (user, 2026-12-17);
- vibegraph is the hard process of everything; the Pythia nominal is recoil-to-top (user, 2026-12-11);
- polarized known-answer tests use exact reweighting in the true decay angles, not the round-4 polarized samples
  (lead, 2026-12-17).

## Status of the work packages
| WP | Status (2026-12-17) | Card, result |
|---|---|---|
| WP0 Library | done 2026-12-16 | journal 2026-12-16; `reviews/20261216-wp0-finish.md` |
| WP0b Compute and report as separate steps; CPU and memory | done 2026-12-16 (response sharing and per-file `slim_records` dropped) | journal 2026-12-16; an-writing skill, *Two-step scripts* |
| WP1 Literature | first round done (50 papers, 139 quotes verified); more only after its results | `literature/surveys/vpol-iteration5.md`; AN `app_literature` |
| WP2 States at truth level | done on the round-4 MadGraph samples; **being redone on tier 1** (R5) | AN `sec_truth`; journal 2026-12-09 |
| WP2b Witness of the W pair | method done and in the AN; result **being moved** from `TTsemi_incl0..9` to t1rP0 (R5); detector level in WP4/WP5 | AN `sec_truth`, `sec_entanglement` |
| Shower production, tier 1 | done: 27 samples merged 2026-12-16; step 2 held | `planning/Vpol_shower_production_plan.md`; `shower_production/pilot_lhe.md`, `pilot_shower.md` |
| Step-1 read | done 2026-12-16; D2 at half size **running** (user, 2026-12-17) | `shower_production/step1_read.md` (§4 for D2) |
| Herwig dipole (H1) mechanism | run and read; review items 17–18 with the reviewer | `shower_production/herwig_dipole.md` |
| vibegraph checks of round 5 | **running** (three cheap checks, about 3 CPU-h) | `shower_production/vibegraph_checks.md` §7 |
| WP3 Observables and calibration | A, B, C1–C3, D, E run and read; C4 to be rewritten after C1, C2 | `planning/wp3.md` |
| WP3a Pair correlators and declustering | estimators in the library (`polar.pairEstimators`, `polar.subjetEstimators`), benchmarked in WP3 | journal 2026-12-10; AN `sec_observables` |
| WP3c CMS recoil as nominal | superseded 2026-12-11 (recoil-to-top) | — |
| Wider cone | done 2026-12-17; step 3 (a selection that accepts partly contained W) waits for the user | `planning/wide_cone.md` |
| WP4 Selection, reconstruction, backgrounds | cards A, B, D run on the pilot; C (backgrounds) now has its QCD production | `planning/wp4.md` |
| MG8 control | pilot done; the 16M production "Not now" (user, 2026-12-17) | `planning/mg8_control.md` |
| R5 Round-5 MC migration | **running** (below) | below |
| WP5 Extraction, statistics, systematics | not started | below |
| WP6 New physics | SM checks, Re C_tW slope and the cHQ3 null done on TTsemi_vg; **to be moved** to tier 1 (R5) | journal 2026-12-10, 2026-12-16; AN `sec_bsm` |
| WP7 The note | running: the iteration-5 outline, sections filled as the work packages read | `notes/Vpol_tt_semi_AN/` |

## Work packages still to do

### R5 Round-5 MC migration (lead, 2026-12-17, bacb12b)
The audit of 2026-12-17 found round-5 scripts, results and AN statements that rest on round-4 samples. Each is
rerun on tier 1 or removed; about 10 CPU-h.
- *rerun*: the W-pair state of objective 1 and its witness on t1rP0, with the gluon-fusion table rebuilt from
  vibegraph (the headline witness becomes the vibegraph one); the CP test on t1P0; the laboratory state predicted from
  the top frame and the hard-process truth table on t1P0; the library default `vpolconst.NOMINAL_4M` (still the
  round-4 `TTsemi_tmpl*_r4`). TTsemi_vg (outside the production) is replaced by t1rP0.
- *remove*: the Herwig-dipole comparison with round-4 template records and the settings ladder it motivated (H1's own
  mechanism stays); the round-4 "what the shower adds" table.
- *re-scope*: predictions made from round-4 numbers are not validation evidence (re-derived from tier 1 where the
  comparison matters); the MadGraph/MadSpin generator-route comparison moves to an appendix as a record, its open MG
  and MS items out of scope; the Powheg hvq study stays (the CMS sample's generator). Carried over from closed round-4
  studies: MG3-5, HW1, HW2, HW15, OC1, PY12, EA1-EA6.
- *validation*: each rerun result is compared with the round-4 number it replaces, and a change beyond the errors is
  explained where the number is quoted. The WP2b "neither W" mode (2σ below its prediction on the round-4 samples) is
  read first in its pre-stated statistic (mixture, weighted, all events).

### WP2b beyond truth level (requirements for WP4 and WP5)
The witness is tight (its minimum over product states is 0), so any mis-scaling of the measured correlations moves a
separable state below zero. Therefore: (i) the detector-level statement tests "separable at truth level, folded
through the response", with the response uncertainty in the null, calibrated by the boundary product-state control
folded through the same simulation; (ii) a selection that depends on the decay angles makes the expectation a ratio:
the witness is built for the locally filtered state, since 1/ε weights are unavailable (question 14); (iii) errors of
the event kinematics that depend on the decay angles (neutrino, jet assignment) belong to the folded null; (iv)
backgrounds and wrong assignments are subtracted with their uncertainty, not treated as a separable admixture.

### WP5 Extraction, statistics and systematics
- *definition*: a binned likelihood with templates linear in the parameters (for WP6: normalized, ratios of
  quadratics in the coefficients), template statistics included, nuisances for the observable modelling (WP3), the
  selection and backgrounds (WP4) and the production modelling (matrix-element scales, PDF, top mass, top-p_T
  modelling, matching; Herwig H0 and H1 as two shower alternatives to P0, user 2026-12-17); intervals in the physical
  region (`bvana.intervals`). Entanglement: a statistic of measured parameters only, a linear witness chosen on a
  sample independent of the one that gives its expectation, or the moments (p₂² − p₃) in frame (ii) or with charge
  flow. The null is the set of states with positive partial transpose; the size of the test is scanned over its
  boundary (semidefinite program for the witness) by pseudo-experiments. No Bayesian entanglement statement (under a
  flat prior a 3×3 state has a positive partial transpose with probability 0.0002).
- *prediction*: the projected precisions of WP3 on the tier-1 records, within the change of binning.
- *validation*: coverage of the intervals at the SM point and at a boundary point of the physical region; size of the
  entanglement test over the scanned boundary and its power at the SM point; closure on an independent sample.
- *cost*: AN condor jobs, each after a `quick.py` run.

### WP6 New physics (remaining)
- *definition*: as designed (`reviews/20261209-wp6-design.md`): per-event polynomial in each coefficient from the
  stored values (degree up to 6 for operators in production and decay), second-order truncation in the fit with the
  linear-only result next to it, mixed terms from the four stored pair diagonals; operators C_tW (Re, Im), C_tG (Re,
  Im), the colour-octet four-quark set, C_φq3 as the null, C_φtb and C_bW; figure of merit from two independent
  halves. Now on the tier-1 events (t1P0, t1rP0), which carry the 86 hypotheses, with E1 and E3 as cross-checks of
  the reweighting.
- *done*: vibegraph's EFT weights equal the MadGraph standalone to 6×10⁻⁸ for all 86 hypotheses (top width zero;
  `shower_production/vibegraph_checks.md`); Re C_tW helicity fractions against the published LO formula (corrected
  prediction, journal 2026-12-16); C_tG and the octet four-quark linear terms against the published tt̄ interference
  (journal 2026-12-10); C_φq3 ratio exact; electroweak qq̄ → tt̄ explains the CP-odd excess.
- *to do*: the remaining validations of the card (Im C_tW normal polarisation, the chiral four-quark asymmetries, C_φtb,
  the polynomial against exact weights at unused values, the effective sample size at the quoted values, the planted
  sign and label swaps); E1 and E3 against the reweighted P0; the expected χ² per operator with WP5's covariance;
  the CP-odd combinations of the W⁺ and W⁻ matrices.
- *cost*: no new production; AN condor jobs.

## Budget
Approved on 2026-12-09, with the user's later approvals; state on 2026-12-17.
| Item | Approved | Used |
|---|---|---|
| WP0, WP2 | AN condor jobs, < 100 CPU-h; no new storage | within it |
| Shower production, step 1 (user, 2026-12-11) | 6 350–8 000 CPU-h at approval (5 950–7 650 after E2 shrank to 400k), 0.8 TB group area; E1 and E3 at about 140 CPU-h each, about 160 more (user, 2026-12-15) | about 6 300 CPU-h [sum of the journal's per-item figures, some of them projections at submission]: LHE boosted about 1 400, Pythia boosted 607, Herwig boosted about 1 430, resolved and E showers 2 198, the resolved and E LHE about 500, pilots 122. EOS about 1.1 TB [sum of `pilot_shower.md` figures: boosted 0.56, resolved and E 0.49 with their merged records, LHE 0.03, pilots 0.02], of which about 0.24 TB are the shower jobs' record tars (recipe step 2), kept pending the user: 0.86 TB without them, against 0.8 |
| D2 at half size (user, 2026-12-17) | about 100 CPU-h, 37 GB | running |
| WP6 vibegraph sample (user, 2026-12-10) | 100 CPU-h | about 82 (TTsemi_vg, 940k events; replaced by t1rP0 in R5) |
| Powheg pilot and decay study (user, 2026-12-11) | 40 + 15 CPU-h | within it (journal 2026-12-11) |
| vibegraph checks (lead, 2026-12-11) | 70 CPU-h | within it |
| vibegraph cheap checks (user, 2026-12-17) | 3 CPU-h | running |
| Wider cone, WP4 analysis condor (user, 2026-12-16) | up to 20 core-h each | WP4 about 2.5 core-h for the cards plus about 3 for the LHE pass; wider cone: `planning/wide_cone.md` |
| QCD multijet MC (decision 6) | small; 21 samples sized at about 12 CPU-h, under 1 GB | 21 samples merged (`20261217_vpolttsemi-wp4qcdall`, 620 847 events, 13 760 written) |
| WP4 unskimmed tt̄ NANO (user, 2026-12-17, 20 files) | about 17 CPU-h, about 1 GB | 12.7 CPU-h, 884 400 events (`20261217_vpolttsemi-wp4noskim`) |
| MG8 control | pilot | 1.67 CPU-h; the 16M production (111 CPU-h, 42 GB) "Not now" |
| R5 migration (lead, 2026-12-17) | about 10 CPU-h | running |
| Step 2 (12M), tier 2, full simulation beyond the pilot | not approved (held; question 4) | — |

## Decisions
The user's decisions of 2026-12-09, as they stand:
1. **Approved**, with the points below. The WW correlation and entanglement through the decays is to be
   demonstrated: check in the literature that it has not been seen; study frames other than the helicity frame (for
   instance x along the b quark) and the cuts other analyses use so that the effect does not average out (angle of
   the top to the beam, of the W to the top); show experimentally that the W matrix in the top frame is diagonal.
2. **Reading budget**: 50 papers in a first round; more only after its results.
3. **Storage**: the group area `/store/group/lpcpfnano/srothman/boostedV` (`eosquota -g lpcpfnano` before each
   production, never filled).
4. **Generator-level budget**: decided after the pilots, now the approved shower production (Budget).
5. **Pythia recoil**: the CMS default for the nominal, replaced on 2026-12-11 by the user's "Lets change the default
   to be recoil-to-top"; the CMS setting is the variation P2.
6. **QCD multijet**: a small MC production; since 2026-12-17 also the data-driven estimate from the
   non-isolated-lepton sideband, which the MC validates.
7. **Two-point correlators**: n = 1 as well as n ≠ 1.
8. **Operators**: which are useful is a result of WP6; vibegraph is taken to work (its agreement with MadGraph at
   fixed phase-space points is shown: 6×10⁻⁸).
9. **Full simulation**: open (question 4); the pilot and the approved WP4 productions are used until it is decided.

Still the user's: questions 4, 9 and 14; the wider-cone step 3; step 2 and tier 2 of the shower production; the
resolved sample size (held until the resolved study's pilot results); the 16M MG8 production; deletion of the files
kept pending (QUESTIONS, *Batch, storage and productions*); anything sent outside.

## Order
Now: R5, D2 and the vibegraph checks; WP3 C4 after C1, C2; WP4 card C on the QCD production and the WP4 surprises;
WP6 on tier 1. Then WP5 on the outputs of WP3, WP4 and WP6; WP7 throughout, closing with the substance reviews per
work package and a reader pass.
