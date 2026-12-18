# Vpol_tt_semi: questions for the user, and decisions in force

**Open** holds only questions that wait for the user; each keeps its number, which other files cite ("question 4").
When one is answered, its answer moves to **Decisions in force** under its topic, tagged with the old number. A
decision that changes is restated in its current form; the superseded wording is dropped. Everything removed is in
git history (the long form up to bacb12b and wp4b's working-tree entries of 2026-12-17) and in
`Vpol_tt_semi_JOURNAL.md`.

## Contents
- [Open](#open)
- [Decisions in force](#decisions-in-force)
  - [Scope and objectives](#scope-and-objectives)
  - [Samples and generators](#samples-and-generators)
  - [Shower settings and systematics](#shower-settings-and-systematics)
  - [Selection, observables and statistics](#selection-observables-and-statistics)
  - [Batch, storage and productions](#batch-storage-and-productions)
  - [Document and repository conventions](#document-and-repository-conventions)
  - [External communication](#external-communication)
- [Closed question numbers](#closed-question-numbers)

## Open
4. **Scale-out of the full simulation.** How much of the CMS Run 3 tt̄ and background MiniAOD do we process into our
   NANO beyond the 2% pilot? User: "run the pilot and then we can discuss" (2026-12-05); "Decide nothing now, pending a
   detailed proposal after the prelim results" (2026-12-17). *Lead*: a sized proposal (CPU-hours, storage) after
   WP4's card A/B results. *Meanwhile*: only the approved productions (the pilot, 20 unskimmed TTtoLNu2Q files, the
   21 QCD samples).
9. **Cross section of TTtoLNu2Q_Bin-Mtt-700to1000.** `analysis/xsec.yaml` has 73.25 pb (user-given 2026-12-03, "NLO
   from powheg"). The stitching (`make_fullsim.stitchSamples`) measures the inclusive (NNLO+NNLL, l+jets) in-window
   yield as k = 0.534 of the slice's prediction (39.1 pb); if 73.25 pb were the all-decay value, its l+jets part
   (× 0.439 = 32.2 pb) would give k = 1.21, a typical NNLO/NLO factor. Is 73.25 pb the all-decay cross section? User
   2026-12-17: "Just leave it as open for now". *Lead's reading*: probably all-decay. *Meanwhile*: the slice is
   normalised to the inclusive in-window yield, so no result depends on the value; the AN's cross-section table
   lists 73.25 pb.
14. **Fiducial witness at detector level** (WP5; `planning/wp4.md` card A). 1/ε weights are unavailable (every
   category has an ε = 0 region), so a bin without a demonstrated product filter (power ≥ 80%, no rejection) allows
   either a witness on the accepted region (a fiducial claim) or no entanglement statement. User 2026-12-17: "No
   decision yet". *Lead*: no recommendation before WP4 delivers the power per bin (first result: no power in any
   laboratory-frame bin, where the truth state is not detected). *Meanwhile*: WP4 and WP5 keep both routes open.
15. **Control (a) of the witness test, fresh draws on parts 4–7** (`planning/r5_migrate.md`; review
   `reviews/20261217-r5-migrate-results.md` item 3). The original χ² 26.2/12 sits in parts 4–7 (24.0/12); fresh draws
   on parts 0–3 give 12.1/12, so only parts 4–7 test whether the excess re-randomises. Cost about 1.8 CPU-h, about 0.8
   beyond r5-migrate's 10 CPU-h (9.0 used). *Lead*: recommended. *Meanwhile*: control (a) is reported as an open
   overdispersion.
16. **An independent resolved sample for the SMEFT C_tW tension** (review item 9). On t1rP0 the charge mean of the
   C_tW slope is +3.2σ and of its Im even part −2.8σ from the event-mass prediction; the b mass is excluded as cause.
   The other resolved tier-1 samples shower the same LHE events, so a fluctuation and a bias cannot be told apart
   without a new LHE sample with the EFT reweighting. Size (r5-migrate, review item 9): 8–11M events give a 95% chance
   of seeing the observed offsets at 3σ if they are real (a t1rP0-sized 4M sample: about 50%); LHE only, no shower.
   Cost with the production reweight card 490–1 190 CPU-h; a card with only the C_tW hypotheses might bring 8M to
   about 200 CPU-h [I: needs a pilot chunk]; storage 26 GB with LHE files, about 8 GB records only. *Lead*: not now —
   the cost is of the order of a tier-1 production for a tension in a parameter the analysis does not measure;
   revisit if the SMEFT interpretation becomes a deliverable. *Meanwhile*: an open surprise in sec_bsm.
17. **Tests of the D2 null-validation surprise** (`planning/shower_production/step1_read.md` §4.3). The nulls of the
   new D2 samples fail by a small shift shared by all 50 chunk groups. Candidate tests: σ of the non-nominal sets per
   chunk (about 1 CPU-h, a small library change); about 10 P1′ chunks rerun with their seeds and compared bit by bit
   (about 0.5 CPU-h); a further reseed (about 110 CPU-h). D2 used about 111 CPU-h of an approved ~100. *Lead*: the
   two cheap tests, not the reseed. *Meanwhile*: open surprise.
18. **QCD multijet MC beyond the pilot** (`planning/wp4.md` E4, E5 step 3). Options: none (transfer-factor uncertainty
   only); 11 times the pilot without constituents (about 40 CPU-h, 1 GB; yields, no QCD estimator mean); 11 times with
   constituents (about 55 CPU-h, 3 GB; the mean to 13–26% of its spread). The requirements are known only to a factor
   of about 7 (one MC event behind the lever). *Lead*: defer until step 3 quotes, per selection, the break-even QCD
   normalisation and mean precision. *Meanwhile*: no production.

## Decisions in force
Who decided: *user* (quoted where the words are the authority) or *lead* (reversible, user-level CLAUDE.md
*Principles*). Dates are 2026.

### Scope and objectives
- Plan of iteration five approved (user, 12-09) with the decisions in `planning/Vpol_tt_semi_plan.md`, *Decisions*:
  demonstrate the WW correlation and entanglement through the decays, with frames and cuts that keep it from
  averaging out, and show the top-frame W matrix diagonal.
- Target (user, 12-11): "understand every effect to approx 0.01 on the relevant spin density matrix parameters";
  read as σ ≤ 0.0025 for each paired shift (lead; `planning/Vpol_shower_production_plan.md` §1).
- The comparison of estimator strategies (one-point, two subjets, declustering, pair correlators) is maintained for
  now (user, 12-10).
- Wider-cone studies and WP4 run in parallel with WP3 (user, 12-16: "Please go ahead with the wider-cone studies. Can
  we also start WP4 in parallel?").

### Samples and generators
- **Round-5 MC only** (user, 12-17): "Please make sure that all of the round 5 work relies on round 5 MC (with the
  potential exception of closed studies which have been carried forward from round 4)"; "The round 4 samples have
  various known problems and should not be used for anything in round 5". Round-5 MC: the vibegraph samples of the
  shower production with their showers and records, and the CMS MiniAOD in our NANO productions.
- **MadGraph-only effects are out of scope** (user, 12-17): "we shouldn't worry about any madgraph effects that don't
  appear in our new vibegraph samples".
- **Migration to round-5 MC** (lead, 12-17, bacb12b; plan WP R5): rerun on tier 1 the W-pair state and its witness
  (t1rP0, gluon-fusion table from vibegraph), the CP test, the laboratory state from the top frame and the
  hard-process truth table (t1P0), and the default `NOMINAL_4M`; remove the Herwig-dipole comparison with round-4
  templates (and the settings ladder it motivated) and the round-4 "what the shower adds" table. Predictions from
  round-4 numbers are not validation evidence; TTsemi_vg is replaced by t1rP0; the MadGraph/MadSpin route comparison
  becomes an appendix record (its MG and MS items out of scope); the Powheg hvq study stays (it is the CMS
  generator); polarized known-answer tests use exact reweighting in the true angles. Allowed carry-overs: MG3-5, HW1,
  HW2, HW15, OC1, PY12, EA1-EA6.
- **Hard process: vibegraph for everything** (user, 12-11: "Can we just use vibegraph for everything"; its condition
  "if the vibegraph validations come back clean" taken as met by the lead the same day). SMEFTsim
  `topU3l_MwScheme` (23 coefficients), 86 EFT hypotheses in exact mode (the full polynomial is not cheap; user: "If
  vibegraph makes it cheap lets store the full polynominal, otherwise keep the plan as is"); NNPDF3.1 NNLO with
  NNPDF4.0 and PDF4LHC21 as further weight sets (user, 12-11: "Lets definitely include the extra PDF sets").
- Leptons e and μ only, no τ (lead, 12-12). The 4M samples have new seeds; the LHE pilot chunks are an independent
  sample (lead, 12-12).
- Copy groups are collapsed in the LHE pass (user, 12-11: "Lets prefer to collapse the LHE files"). Every reader takes
  the event weight from the LHE record (XWGTUP) by event id, never from the shower program (lead, 12-11).
- **Dedicated EFT samples**: E1 (C_tG = 1) and E3 (C_tW = 1), 4M boosted, nominal shower, cross-checks of the
  reweighting (user, 12-11), at about 140 CPU-h each (user, 12-15). E2 is replaced by the 400k qq̄ colour-singlet
  pair qqSO/qqSS, all-octet against all-singlet with the same per-event seed (user, 12-11: "make sure the shower uses
  the exact same seed for both sides of the comparison").
- Colour-flow correction of SM qq̄ events: a named extra weight, the default weight untouched (user, 12-11: "Make sure
  these are stored as extra weights so we can toggle on/off this correction as needed"); its criteria pass on all
  four samples. Flow-aware weights for C_tG: none (user, 12-11: "Lets skip the flow weights for now").
- The decay truth is LO; no higher-order decay weight is stored, it can be computed later from the stored
  hard-process angles (user, 12-11).
- **vibegraph audit** (user, 12-17): no independent boosted sample for VG15 or MG8 ("I don't think we need to worry
  about a 0.001-level effect on a parameter we don't expect to be very sensitive to anyway"); the cheap checks run
  (colour flow qqSS/qqSO, binned single-W at 4M, electroweak-only sample; about 2.5 CPU-h). No further decay-angle
  check (user, 12-11).
- **MG8 control** (user, 12-17): the 16M production "Not now"; if produced later, stored as piloted (LHE files plus
  records with the weights, about 42 GB). Its reference is the vibegraph samples against zero, electroweak tt̄
  included as physics (user: "Surely including EW production is better").

### Shower settings and systematics
- **Nominal Pythia recoil: recoil-to-top** (user, 12-11: "Lets change the default to be recoil-to-top."; question 13):
  `TimeShower:recoilStrategyRF = 0`, `weightRF = 1`. The CMS setting (`recoilStrategyRF = 1`, the b as recoiler) is the
  variation P2, recoil-to-W (`weightRF = 0`) is P3.
- **Tier lists** (user, 12-11; shower production plan §3): tier 1 is P0–P8 (nominal, reseed, recoil to b, recoil to
  W, CR1, CR2, early resonance decays, CP5 up and down: "Lets add the CP5 eigentunes to the T1 Pythia variations"),
  H0 and H1, plus the H0 reseed H0r (lead, 12-12). Tier 2: Vincia, Monash, Herwig reconnection and Herwig+Lund,
  hadronisation reruns, explicit FSR runs (form to be thought through first), the CH3-like Herwig card. Tier 3 and
  other programs (Sherpa): spot checks only, on hold.
- Herwig with its authors' tunes: 7.3.0 default for H0, the dipole tune for H1 (user, 12-11: "Lets use the Herwig
  author's tune(s)").
- **Herwig in the systematics** (user, 12-17): H0 and H1 are two shower alternatives to P0, each shift taken against
  the hard-process truth on the same LHE events; the generation ladder is not run; HW19 stays open and is stated.
- **Step 2 (12M) is held** until there is a clear need; physics runs on tier 1, more MC when a study needs it (user,
  12-16; 12-17).
- The P1 − P0 Re D difference (−3.1σ) is replicated at half size, about 100 CPU-h (user, 12-17;
  `planning/shower_production/step1_read.md` §4).
- The Pythia FSR weight at μ_R × 0.25 is not needed (user, 12-12: "no worries we don't need the factor 4 variation").
- Outputs: particles quantised as in MiniAOD (user, 12-11: "Lets prefer to quantize the outputs"); truth, weights and
  the nominal's pre-hadronisation partons (nominal only) in float32.
- Shower chain (lead, 12-12): `TimeShower:mMaxGamma = 4.0` (CMS Summer24); the records' truth is the LHE W decay in the
  lab helicity frame for every program; H1 with the b on shell at 4.18 GeV; the Pythia soft-event window relative to
  the b mass.

### Selection, observables and statistics
- WP3: the top-frame F₀ is a consistency test, not a calibration; the leptonic-W studies (C1, C2) carry the
  calibration (lead, 12-16).
- WP3 D/E (wp3b, accepted by the lead, 12-16): the D3 sample-variation shifts of Δ are skipped; the top-frame charge
  flow uses 40 cos θ bins.
- Information pruning stays crit = info − noise > 0 (t = 1); where a precision with 1 < λ < 3 is quoted, the
  false-keep rate is stated (lead, 12-17).
- `bvana.intervals` fits with a barrier method in the natural parameters; SLSQP is kept as `fitSLSQP` for the
  cross-check (lead, 12-10).
- **QCD multijet** (user, 12-17; question 8): both an MC production and the data-driven estimate from the
  non-isolated-lepton sideband, the MC validating the estimate; the MC size follows the pilot yields.
- WP4 (wp4b, 12-17): the product test runs per lepton charge and is calibrated conditionally on the margins; card A's
  validation with polarized samples is not run (no round-5 input). Method details: `planning/wp4.md`.
- Offline electron ID scale factors: EGM's 2026-12-07 release (user, 12-17; `OPEN_QUESTIONS.md` Analysis decisions 6).
- FSR without the window (question 11): in the AN's next-step ideas, possibly answered by tier 1's shower variations.
- Wider-cone step 3 (`planning/wide_cone.md` §3): wait for WP4 card C's background, then try both candidates, (a) the
  relaxed or removed soft-drop window and (b) the AK8 jet plus the nearest AK4 jet with the pair mass (new records,
  one-chunk pilot first) (user, 12-17: "lets wait. I think we should try both (a) and (b)"). The window/B₀'s
  small Herwig estimator part is a cancellation of contained and uncontained W (wide-cone result, 4f4d98e).

### Batch, storage and productions
- Storage: the group area `/store/group/lpcpfnano/srothman/boostedV` (user, 12-09), "room for a few TB of quantized
  data" (user, 12-11); large data on EOS by default (user, 12-10); `eosquota` before each production.
- **Shower production approved** (user, 12-11: "In parallel go for the main plan"): step 1 at 6 350–8 000 CPU-h when
  approved (5 950–7 650 after E2 shrank), 0.8 TB on the group area; E1 and E3 at the higher cost (user, 12-15). Tier 1
  is complete and merged (journal 12-16). Measured on 12-17 (files only): step 1 holds about 1.1 TB (0.80 TB showers
  including 0.26 TB of shower-job record tars, 0.28 TB records, 0.06 TB LHE) against 0.8 TB; user: "We are still fine
  on EOS quota. No action needed" (the tars stay).
- Analysis condor without asking: up to 20 core-h each for the wider-cone study and WP4 (user, 12-16); new
  wider-cone records are sized in a pilot and asked before production.
- WP4 productions (user, 12-17: "Go ahead and bring the branch into the main checkout"; "Go ahead on 20 files"): the
  unskimmed TTtoLNu2Q NANO on 20 MiniAOD files and the 21 QCD samples, submitted from the main checkout (merged,
  6ab378d).
- The resolved sample size is held until the pilot results of the resolved study (user, 12-17).
- AN results live on NFS (`anResults.RESULTS`); note jobs run with `submit_an.py --no-publish` (lead, 12-15). The EOS
  copies in `/store/user/srothman/vpolresults` hold mass-join results and are kept (user, 12-17: no preference).
- Nothing is deleted now (user, 12-17). Kept until the user decides: the MadSpin archives `TTsemi_incl_ms0..3`, the
  Herwig `S/full` records (inputs of `result_herwigdipole_v4.json`), the LHE pilot chunks on EOS (12-12), the record
  tars of the shower jobs (recipe step 2) on EOS (12-16), the EOS result copies above.

### Document and repository conventions
- **The AN is the main repository of all results and studies** (user, 12-16): "Details which do not fit in the main
  text or are not appropriate for it (probably most of the above) should go in appendices, so that the main body is
  not too bloated." The next-step ideas live in the appendix `app:ideas`; every generator
  issue and investigation goes into the issues appendix, with one sentence and a reference in the main body (lead).
- Outline of the iteration-5 note (lead, 12-16): introduction; one and two W; SM states at the hard process; showered
  samples; observables; measurement, detector-level correlations, new physics; conclusions; appendices. The round-4
  sections are dropped; quoted results come from `anResults.RESULTS` with provenance, never from `scratch_claude`.
- AN layout (user, 12-17): only `Vpol_tt_semi_AN.tex` at the top of `notes/Vpol_tt_semi_AN/`; only the figures the AN
  includes are tracked, the others go to `plots/`.
- Analysis and report are separate steps (user, 12-10): the analysis step writes `result_<name>.json` with its inputs;
  the report step reads result files only (`reportguard.py`; an-writing skill).
- `quick.py` stamps are per script and cover what the job receives (`quickstamp.SHIPPED`), not the record files or
  the arguments run (lead, 12-09).
- The process registry is `analysis/bvana/processes.yaml`; `simon-cmsplot` is a submodule at the root (lead, 12-09).
  The pre-commit hook checks the working tree, not the staged content (lead, 12-09).
- `utilities.condor.jdl` writes the JDL of `submit_an.py` and `analysis/condor.py`; the production submitters keep
  their own (lead, 12-16; a module-level import would break the shower jobs).
- torch (CPU build) is in the dev environment (user's request, 12-10); `bvana.intervals` keeps its hand-written
  gradient.

### External communication
- Nothing goes out without the user, who decides what to say externally (user, 12-17): the Herwig note
  (`planning/shower_production/herwig_bug_note.md`; user, 12-11: "I will look into contacting the authors
  separately"), the vibegraph contact-flow note, the Powheg draft (`powheg_decay_cause.md`), the POG questions
  (`OPEN_QUESTIONS.md`). No report to the vibegraph authors: the duplicated events and Herwig's doubled cross section
  are not bugs.

## Closed question numbers
1–3, 5–7 and 10: closed in rounds 2–4 (journal; git history). 12: dropped with the round-4 sections (b139cae). 8: QCD
multijet, 11: FSR without the window, 13: nominal recoil, all three above.
