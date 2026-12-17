# Vpol_tt_semi: questions for the user

Questions that came up during the study. Each says what is done meanwhile, so the study is not blocked. Remove an item
once it is answered and record the answer in `Vpol_tt_semi_JOURNAL.md`.

## Contents
- [Open](#open)
- [Decisions made](#decisions-made)

## Open
4. **Scale-out of the full simulation** (user 2026-12-05: "run the pilot and then we can discuss"; 2026-12-17:
   "Decide nothing now, pending a detailed proposal after the prelim results"). The lead brings a sized proposal
   (CPU-hours, storage) after WP4's card A/B results. Meanwhile: only the approved WP4 productions (20 unskimmed tt̄
   files, one file per QCD sample).
9. **Cross section of TTtoLNu2Q_Bin-Mtt-700to1000** (`analysis/xsec.yaml`: 73.25 pb, user-given 2026-12-03, NLO from
   powheg). The stitching (`make_fullsim.stitchSamples`) measures the inclusive (NNLO+NNLL, l+jets) in-window yield to be
   k = 0.534 of the slice's prediction, i.e. 39.1 pb; 73.25 pb x 0.439 (the l+jets branching fraction) = 32.2 pb would
   give k = 1.21, a typical NNLO/NLO factor. Is 73.25 pb the all-decay cross section of the slice? (user 2026-12-17:
   "Just leave it as open for now".) Meanwhile: the slice is normalised to the inclusive in-window yield, so the
   analysis does not depend on the value; the AN cross-section table still lists 73.25 pb.
14. **Fiducial witness at detector level** (WP5; `planning/wp4.md` card A). 1/ε weights are unavailable (every
   category has an ε = 0 region), so a bin without a demonstrated product filter (power ≥ 80%, no rejection) allows
   either a witness on the accepted region (a fiducial claim) or no entanglement statement. User 2026-12-17: "No
   decision yet"; WP4 delivers the power per bin first.

## Decisions made
The user's decisions on iteration five (2026-12-09) are in the plan (`planning/Vpol_tt_semi_plan.md`, *Decisions*);
question 13 (recoil) is answered there: CMS default; question 8 (QCD): a small MC production.

Reversible decisions taken without asking (user-level CLAUDE.md, *Principles*), newest last: what, why.
- 2026-12-09: the process registry lives in `analysis/bvana/processes.yaml` (inside the package, so `bvana.plotting`
  finds it wherever bvana is installed); `simon-cmsplot` is a submodule at the repository root.
- 2026-12-09: `quick.py` stamps are per script and cover what the job receives (`quickstamp.SHIPPED`) except the
  other `make_*.py`, the hand-written sections and the script's own outputs; upstream generated numbers that a script
  names are covered. Not covered: the record files, and which arguments or mode were run (printed at submission). A
  subsample mode for slow scripts comes with the records package (iteration five).
- 2026-12-09: the plans of the closed rounds 3 and 4 and the implemented workflow proposal are deleted from
  `planning/` (they are in git history; what is kept is in the journal); the code-reuse audit stays as
  `planning/library_audit.md` until the library work package is done.
- 2026-12-09: the pre-commit hook checks the working tree, not the staged content (accepted: the check is about the
  repository's state, and a partial commit is rare here).
- 2026-12-09: untruncated inclusive LHE samples `TTsemi_incl_notrunc<i>` (400k events each, about 0.4 CPU-h and
  0.3 GB of NFS each; one pilot, then at most four more) are generated as a diagnostic of WP2, although the plan
  defers the generator-level budget: the 4M-event inclusive sample has helicity fractions of the W outside the
  physical region (journal 2026-12-09, iteration five), and only a sample without MadGraph's weight truncation can
  tell whether the truncation is the cause. No shower, no EOS.
- 2026-12-09: two more diagnostic LHE samples of the same kind and size, `TTsemi_incl_nohr` (no helicity recycling)
  and `TTsemi_incl_mb0` (massless b), proposed by the substance review (`reviews/20261209-ww-state-substance.md`,
  item 3) to locate the cause of the same artifact. No shower, no EOS.
- 2026-12-09 (the user, "go ahead with the MadSpin samples"): four diagnostic samples `TTsemi_incl_ms<i>` (400k
  events each, tt production decayed by MadSpin, no cuts) to test whether the artifact comes from the decay chain
  of MadEvent; neither of the two samples above removed it. No shower, no EOS.
- 2026-12-09 (the user, "go ahead with vibegraph"): the SMEFT work uses vibegraph with the SMEFTsim
  `topU3l_MwScheme` model it ships, instead of MadGraph reweighting with dim6top. Since it only weights events it
  generates, WP6 gets its own sample (route change, mine).
- 2026-12-09 (the user, "go ahead with the 1M jobs on condor, and the madgraph build. And go ahead and clean up
  scratch"): the vibegraph sample is produced on condor; a MadGraph standalone build of the same chain with the
  SMEFTsim UFO is allowed for the per-event comparison (done, journal 2026-12-09); the vibegraph build directories
  were deleted (the binary and the clone are kept). The diagnostic LHE samples of the question above are not
  covered by this and are untouched.
- 2026-12-10 (the user, "Lets take a CPU ceiling of 100 hours, but if vibegraph is reliable we should run
  production with that"): the SMEFT production has a ceiling of 100 CPU-hours and uses vibegraph. At the measured
  0.35 CPU s per event with all 86 hypotheses in exact mode this is 940k events (47 jobs of 20k), not 1M (mine).
- 2026-12-10 (the user, "sounds good", to my proposal on reusing earlier samples): the round-4 records are reused
  for the one-point, charge-flow and two-subjet (`decl2`) estimators and their model variations; only the pair
  correlators are produced anew, by re-showering `TTsemi_tmpl0` (400k events, about 12 CPU-hours per shower
  setting) from the existing LHE chunks, keeping only the `pairs` records where the old events are reproduced; the
  4M-event samples wait for the benchmark. The new declustering code is reconciled with `decl2` on the pilot.
- 2026-12-10 (the user): large amounts of data are stored on EOS only by default; the scratch copy of round-4
  records was deleted on their word.
- 2026-12-10 (the user): the comparison between the strategies (one-point, two subjets, declustering, pair
  correlators) is maintained for now; "go for reshowers, production, etc as needed" for it. My reading: the pair
  records of the variations are produced without asking each time, on the 400k-event sample first and at the
  4M-event scale only where the 400k result cannot decide; EOS quota (96.8% used) is checked before each.
- 2026-12-10 (the user): the nine runaway `make_intervals` pieces of the note-script rerun are removed, and "we
  will assume for now that they would have reproduced the same results". Open with it: why these full-grid pieces
  ran ten times slower than on 2026-12-06 (not investigated). Also on the user's word: the NFS duplicates of EOS
  records deleted, the other large records moved to the group EOS area.
- 2026-12-10 (the user): a memory and CPU optimization pass over the analysis code; and "running the analysis"
  separated from "dumping numbers/plots into the AN" as discrete steps of the workflow. Planned as WP0b of the plan
  (my design: result files on EOS written by the analysis step, the note scripts reduced to formatting them).
- 2026-12-10: the constrained fit of `bvana.intervals` uses a barrier method in the natural parameters instead of
  SLSQP over Cholesky parameters (SLSQP kept as `fitSLSQP` for values without a strictly physical point and as the
  cross-check). Reason: SLSQP stops short of the minimum on the boundary (up to 0.05 in χ² in a hard toy) and holds
  fixed values within 1e-4 only; the barrier method is exact in the constraint and 45 to 100 times faster.
- 2026-12-10: torch (CPU build) installed in the dev environment at the user's request; the hand-written gradient
  stays in the library for SLSQP (torch reproduces it; it is slower for nine parameters).
- 2026-12-11: two-step note scripts (WP0b): result files are `result_<name>.json` on EOS
  (`/store/user/srothman/vpolresults`, `anResults.py`), written by every successful `submit_an.py` job of the
  script, the last one replacing the earlier; the report step prints the file's `meta` (samples, job, code
  version). Reason: one place per result, as for the records. To be reconsidered if a test job ever replaces a
  full result unnoticed (then: a results directory per tag).
- (user, 2026-12-11) **Generation route**: MadSpin if it is reliable (production to about 6M semileptonic
  events and the reliability test started the same day); the MadEvent artifact is looked into only as far as it
  is easy (bounded diagnostic, 6 CPU-hours).
- (user, 2026-12-11) **Estimator benchmark**: "no set stable at 0.01" at 400k events is accepted for now; the 4M
  scale-out comes later.
- (user, 2026-12-11) **Clean-up approved and done**: the empty NFS record `TTsemi_tmpl9_r4_MPIoff_jets.npz`, the
  seven decay-chain diagnostic LHE archives (`TTsemi_incl_notrunc0..4`, `_nohr`, `_mb0`; 1.0 GB) and the
  intermediate pair-record group archives in `vpolgen/templates/` (`TTsemi_tmpl0_r5_pairs`,
  `_r5_recoilRF1_pairs`, `_r5pilot`; 1.4 GB; the merged records are on EOS). Kept: the four MadSpin archives
  `TTsemi_incl_ms0..3` (part of the MadSpin sample).
- (user, 2026-12-11) **Merge**: approved; pull request 1 (`study/vpol-step5` into `main`, a fast-forward) is open
  for the user to merge (the session's rules do not let it merge itself).
- (user, 2026-12-11) **Nominal shower**: the CMS recoil default (`recoilStrategyRF = 1`) is the nominal
  everywhere, option 0 stays as a systematic variation (plan WP3c). Decided by me, reversible: the other
  variations keep their shifts measured against option 0 until the 4M scale-out; the samples without an
  option-1 shower are re-showered (pilot first).
- (user, 2026-12-11) **One production of all shower variations.** (1) A comprehensive list of every shower
  variation that could be important or interesting (from the documentation of the shower programs, published
  practice, matrix-element settings), to prune from; (2) a production plan whose outputs are general enough
  never to be rerun (final-state particles kept, every weight and variation saved), on hard-process kinematics
  we trust (MadSpin, MadEvent or vibegraph, with the EFT weights if that is advantageous) and with the correct
  nominal settings; (3) a break for the user's review; (4) submission only after it. Consequence, decided by me:
  the re-showers of plan WP3c (option-1 nominal for the samples that lack it) and the 4M scale-out of WP3a wait
  for this production; no shower production is submitted before the review. The plan will be
  `planning/Vpol_shower_production_plan.md`, its inputs `planning/shower_production/`.
- (2026-12-11, correction to the basis of the user's decision "accept no set stable at 0.01") The substance review
  of the benchmark (`reviews/20261211-wp3a-benchmark.md`) found the summary that decision rested on unsupported:
  with the bootstrap paired by LHE event, the n = 1 spectrum with alignment is compatible with |shift| <= 0.01
  under all four variations (largest excess 1.3 sigma), neither shown stable nor unstable at 400k events; no
  ranking of the sets is established. Told to the user on 2026-12-11; the scale-out that decides it comes with
  the shower production.
- (user, 2026-12-11, review of the shower production plan: `planning/Vpol_shower_production_plan-human.md`)
  Instructions in it, apart from its questions (answered inline in that file):
  - target: every effect understood to about 0.01 on the relevant spin-density-matrix parameters;
  - tiers restructured: tier 1 a minimal set to start work with, tier 2 the expanded set that covers all the
    possible systematics, tier 3 and below never run unless needed as spot checks;
  - kept: the recoil variations, FSR variations, colour reconnection (Pythia and Herwig), an alternative tune
    (Monash, without its variations), Vincia as a shower comparison (without its variations), the Herwig dipole
    shower with its own tune, Herwig with Lund hadronisation if its tune can be found, PDF variations (very
    important; the up-to-date set);
  - demoted from tier 1: `phiPolAsym` and Herwig spin correlations, hadronisation-parameter reruns (Pythia and
    Herwig), the CP1-CP4 tunes, weights on MPI showers, Herwig evolution schemes, MPI and ISR settings beyond the
    ISR scale variations; candidates to demote pending the answers: the shower cutoff, the g -> q qbar kernel, the
    FSR start scale, the ISR dampening, ISR-off and MPI-off samples;
  - other shower programs (Sherpa): on hold;
  - pre-hadronisation partons probably in the nominal sample only; truth information consistent between programs;
  - Powheg: a quick pilot (does it run, are the outputs physical, costs and cuts, importance of NLO);
  - resolved category: at least a nominal sample, and a cost estimate of the full tier 1 on it;
  - vibegraph: reports for its authors if the duplicated events or the Herwig cross section are bugs.
- (user, 2026-12-11, afternoon) **"Lets change the default to be recoil-to-top."** The generator-level nominal is
  Pythia's `recoilStrategyRF = 0` with `weightRF = 1` (the 8.317 default, our nominal before this morning), as the
  Pythia authors are reported to recommend (ATLAS note, second-hand); the CMS setting (`recoilStrategyRF = 1`, the
  b as recoiler, Pythia 8.309 default) becomes the variation that measures the consistency with the full
  simulation, and recoil-to-W (`weightRF = 0`) a second variation. This replaces the decision of this morning
  (WP3c of the plan). Consequence: the existing `_r4` records are the nominal again; no note number changes.
- (Claude, 2026-12-11) **Shower production plan restructured after the user's review** (fourth version; replies
  inline in `planning/Vpol_shower_production_plan-human.md`). Decided by me, open to the user's correction, since
  the review left the tier-1 list blank: tier 1 is 15 samples (Pythia nominal, reseed, recoil to b, recoil to W,
  FSR ×½ and ×2 runs, CR1, CR2, early resonance decays, Monash; Vincia with its tune; Herwig nominal, dipole,
  Plain reconnection with CH3 parameters, and Lund hadronisation after Herwig if its tune mapping is verified);
  "0.01" is read as σ(shift) ≤ 0.0035, i.e. 12M passing events per row, reached in two steps (4M, then 12M);
  hard process MadGraph LO + MadSpin with NNPDF3.1 NNLO and systematics weights, EFT weights by the standalone
  matrix element on the same events (vibegraph not needed as generator); demoted rows to tier 3 as the review
  says. Reason: the studies of `planning/shower_production/answers_*.md` and `powheg_pilot.md`.
- (user, 2026-12-11) **"Lets test undecayed powheg + madspin"**: pilot launched (40 CPU-hours allowed), report to
  come in `planning/shower_production/powheg_madspin_pilot.md`.
- (user, 2026-12-11) **"Lets add the CP5 eigentunes to the T1 Pythia variations, and demote Vincia, Monash, Herwig
  CR variations, and Herwig+Lund to T2."** Tier 1 is now 13 samples (11 Pythia: nominal, reseed, recoil to b,
  recoil to W, FSR ×½ and ×2 runs, CR1, CR2, early resonance decays, CP5 up and down; Herwig nominal and dipole
  shower). "CP5 eigentunes" is read as the CMS CP5 up and down variations (CP5 has no other eigentunes).
- (user, 2026-12-11, on the open decisions of the shower production plan; "The plan is NOT approved yet, pending
  the remaining pieces that are still pending and my full review of the plan file"): (1) "If we trust
  MadGraph+MadSpin to high confidence and the CPU cost is not dominant anyway then lets just stick with that";
  (5) "4M now sounds good, and then after pilot studies on the 4M we can scale up as needed"; (6) "Lets run the
  full T1 on the resolved category as well"; (7) "Hadronization reruns to T2"; (8) "Write up a small note about the
  Herwig bug for me, and we can see about talking to the authors" (`planning/shower_production/herwig_bug_note.md`;
  nothing sent); (9) the Powheg pilot records on EOS may be deleted ("Sure go ahead and clean up"; done only
  after the Powheg-with-MadSpin pilot, which reads them, has reported). Still open with the user: the FSR runs
  in tier 1, the extra PDF weight sets, float32 or quantised.
- (user, 2026-12-11) **"Does any of the published results use explicit FSR variations? If not we can defer those to
  T2 (with a note that some more thought will be needed before we actually run them). Lets prefer to quantize the
  outputs. Lets definitely include the extra PDF sets."** Answer on FSR: most results use the weights (CMS, ATLAS
  Lund plane); two ATLAS results use explicit samples, neither in our ×½/×2 form (α_s^FSR 0.115/0.142 in
  2502.18216; μ_R ×√2 with the b fragmentation retuned per point in 2511.23091). Decided by me on that basis,
  open to the user's correction: the explicit FSR runs go to tier 2 with the note (the condition "if not" is not
  literally met). Tier 1 is 11 samples. Particles quantised as in MiniAOD, truth, weights and the nominal's
  partons in float32. NNPDF4.0 (331600) and PDF4LHC21 stored as weight sets.
- (user, 2026-12-11, follow-ups at the end of `planning/Vpol_shower_production_plan-human.md`, replied inline):
  why Powheg's decays miss LO and whether NLO corrections to the decay matter (reply: the offset is not understood
  and not NLO; NNLO QCD moves F₀ by about −0.011, in none of our hard processes; a measurement of what the showers
  reproduce is running); whether Powheg+MadSpin loses NLO decay corrections (no); "Please make a fix to put the b
  back on mass in the powheg+madspin flow" (with the pilot's agent); the Pythia xPDF = 0 messages (harmless);
  a filter before MadSpin (a top-pT cut, being measured); "Can we use the CH3 tune for Herwig instead of the
  nominal one?" (possible as a hybrid on 7.3; the user's call, plan decision 5); EFT reweighting (understanding
  confirmed).
- (user, 2026-12-11) "Can we just use vibegraph for everything -> the nominal sample is already the same": the
  hard-process choice is reopened. Decided by me: the three vibegraph checks (decay angles at 3M inclusive
  events, PDF and scale weights against LHAPDF, the CP-odd null test) run now as a pilot of 70 CPU-hours, since
  the choice cannot be made without them; report to come in `planning/shower_production/vibegraph_checks.md`.
  Also answered: flow-aware weights cannot populate a colour flow absent in the SM (they would serve C_tG only);
  Pythia's matrix-element corrections stay on for EFT studies.
- (user, 2026-12-11) No further decay-angle check of vibegraph ("we are safe to assume it does not reappear":
  its ±0.0008 already excludes an artifact of MadEvent's size); the PDF/scale-weight and CP-odd checks "are
  important". **"Lets skip the flow weights for now. If the vibegraph validations come back clean we should update
  the nominal plan to use vibegraph for everything and include the dedicated EFT samples in the 4M T1 run."**
  Pending the two validations (`planning/shower_production/vibegraph_checks.md`). My reading of "the dedicated
  EFT samples", to be confirmed with the plan update: three samples generated at C_tG = 1, at one colour-singlet
  four-quark point (cQj11 = 1) and at C_tW = 1, nominal shower only, boosted sample only, the nominal being their
  SM reference.
- (user, 2026-12-11) "Understood: the dedicated EFT samples are cross-checks. If vibegraph makes it cheap lets
  store the full polynominal, otherwise keep the plan as is." The stored 86 hypotheses fix the weight along each
  single-coefficient axis and four pair diagonals only; whether vibegraph can write the full per-event polynomial
  (cross terms of all 23 coefficients), and at what CPU and size, is being established in
  `planning/shower_production/vibegraph_checks.md`. "Cheap" is not quantified by the user: I will state the
  measured cost with the plan update and apply it only if it is a small fraction of the step-1 budget.
- **Open (2026-12-11), Herwig converter bug**: the existing angular-ordered Herwig records are wrong at shower
  level (journal). Regenerate them now (970–2 000 CPU-hours; 320–670 for the nominal alone), or let the tier-1
  production replace them and mark the Herwig numbers of the note as suspect until then (proposed)?
- **Open (2026-12-11), higher-order decay corrections**: truth stays LO with the −0.010 shift quoted, or a stored
  per-event weight in cos θ* to the NNLO fractions (proposed: store the weight, decide its use later)?
- (user, 2026-12-11) Herwig converter bug: "Let the T1 production replace them" (no regeneration of the existing
  angular-ordered Herwig records; their numbers in the note are suspect until the production). Higher-order
  decay weight: not computed or stored now, it can be computed after generation from the stored hard-process
  decay angles. Both items above are closed.
- (decision made, 2026-12-11) The user's condition for vibegraph ("if the vibegraph validations come back clean")
  is taken as met: PDF/scale and EFT weights validated; the CP-odd excess explained by electroweak production;
  one 2.8σ gg excess in the newest sample, absent in the pooled data, stays open and is stated in the plan. The
  plan is rewritten for vibegraph with three dedicated EFT samples (E1–E3; the three points are my choice). Cost:
  the boosted nominal is 820–1 410 CPU-hours against about 410 before, the EFT samples 700–1 100 against the
  800 quoted; step 1 is 6 400–8 100 CPU-hours instead of 5 400–6 100. Route within vibegraph decided by me:
  weights written in the run (validated, one program); the fallback (SM diagrams, standalone weights) is in 4.2.
- (user, 2026-12-11) "Please investigate the two unexplained effects, but they need not block the plan" (Powheg
  with MadSpin: on-shell against off-shell ρ_wrong, spin correlations). Running, within the pilot's 40 CPU-hours.
  The Powheg pilot records on EOS are kept until then (they are the reference).
- (user, 2026-12-11) "The extra cost is fine, proceed. The three EFT points you propose sound good, and we should
  have room for a few TB of quantized data in the group EOS area. Lets use the Herwig author's tune(s), and I
  will look into contacting the authors separately." My reading: "proceed" is the vibegraph route at its cost,
  not the approval of the plan (the user's full review is still to come), so nothing is submitted; the CMS-like
  CH3 Herwig card stays in tier 2 as a comparison, not in tier 1.
- (user, 2026-12-11) "As a separate task we should investigate this firther [why Powheg's own decays disagree
  with LO]. Go ahead and spawn an agent to work on it. In parallel go for the main plan." **Taken as the approval
  of `planning/Vpol_shower_production_plan.md`** (budget of step 1: 6 350–8 000 CPU-hours, 0.8 TB on the group
  EOS area). Order as in its section 8: implementation with design checks, the pilots of section 5, then the LHE
  production, a nominal pilot job, step 1. The Powheg-decay study is separate and gets the 12 CPU-hours left of
  the Powheg pilot's 40 (my choice; more needs asking).
- **Open (2026-12-11), dedicated EFT sample E2 (cQj11 = 1)**: vibegraph writes its events with the octet colour
  flow (measured: singlet share of qq̄ events 0.23 ± 0.07%, as in SM events, although the contact term is 40% of
  the qq̄ rate), because four-point contact diagrams get no colour-flow configuration (vibegraph's documentation;
  said to be MadGraph's rule, being checked). E2 as generated therefore equals the reweighted nominal and tests
  nothing. Options for the user: (1) drop E2; (2) assign the singlet flow in our LHE pass (exact up to 1/N_c
  terms; new method, design check first; allows a paired test by showering the same qq̄ events with each flow);
  (3) keep it as a check of the restricted model only. E2 generation is on hold; everything else continues.
  The same rule affects the ggtt̄ contact vertex of C_tG in E1 (being quantified). The plan's statements on
  colour flow (4.2) are restated when this is settled.
- (user, 2026-12-11) "Can we replace the repeated vibegraph events with single up-weighted events (making it
  easier to track the effective statistical power of each dataset)?" Decided by me: yes, in the readers. The
  files keep each copy with its own shower (nothing is lost, and copies carry independent shower information);
  the default view is one row per hard event with weight m, observables averaged over the copies, N_eff from the
  weights. Collapsing in the LHE files instead would be simpler but would throw the extra showers away for good.
- (user, 2026-12-11) Singlet colour flow: "What will it take to assign our own singlet color flow? If the
  complexity is on par with an update to madgraph/vibegraph then we should just write a short note that we can
  pass to the vibegraph devs". My assessment (not yet a method card): for the singlet four-quark operators it is
  small (a probability per qq̄ event from two squared amplitudes and a rewrite of four colour tags), much less
  than a generator change; for the ggtt̄ contact vertex of C_tG it is not small. Both are being written up: a
  method card for our own assignment, and a draft note for the vibegraph developers
  (`planning/shower_production/vibegraph_contact_flow_note.md`, for the user to pass on; nothing is sent).
- (user, 2026-12-11) "Lets prefer to collapse the LHE files." One record per copy group with the weight multiplied
  by its multiplicity, in the LHE pass; this replaces my reader-side view. "Okay lets make only a small sample of
  qqbar color singlet events so we can use them as a cross-check": E2 as a 4M tier-1 sample is dropped; in its
  place a small qq̄ sample with our own singlet-flow assignment. My choices, open to the user: 400k qq̄ events
  passing the W cut at cQj11 = 1, written twice with identical kinematics (flow as generated, flow assigned) and
  showered as a pair; design check of the method card before any code. The open E2 question above is closed.
- (user, 2026-12-11) The colour-singlet cross-check as proposed (400k qq̄ events, written twice, showered as a
  pair), and: "make sure the shower uses the exact same seed for both sides of the comparison". Implemented as a
  reseeding of the shower at every event from the LHE event id and the job seed (a common job seed alone lets the
  two streams diverge after the first event whose flow differs), so that events with an unchanged flow are
  identical on both sides.
- (user, 2026-12-11) The colour-singlet pair as all-octet and all-singlet files with the same per-event seed:
  confirmed ("Thats the design that I thought you originally meant"). Measured since: N_eff/N of the qq̄ events
  is 0.56 (the copy groups sit in qq̄), σ(Δρ₀₀) in qq̄ 0.014–0.016 at 400k, so the pair reaches 0.04–0.05 at 3σ;
  0.01 at 3σ would need 5–7.5M events. Kept at 400k unless the user wants more.
- (decision made, 2026-12-11) After the collapse of copy groups Herwig's own event weight is not proportional to
  the LHE weight (a factor 2 between the two subprocesses): every reader takes the event weight from the LHE
  record by event id; Herwig is checked to shower each event once whatever its weight.
- (user, 2026-12-11) Colour flow of electroweak against QCD exchange in SM qq̄ events (the generator labels the
  singlet topology about 4.5 times too rarely; cross section and kinematics are unaffected): "If the cost is only
  ~0.2% of the total cost, lets add some additional weights with the appropriate correction factors (if we can
  calculate them reliably). Make sure these are stored as extra weights so we can toggle on/off this correction
  as needed." A named extra weight per event, default weight untouched; reliability criteria fixed before the
  measurement (the weighted singlet fraction equals the exact probability in bins, the mean weight is 1 in every
  kinematic bin, the generator's own probability reproduces the unweighted fraction); if they fail, only the
  exact probability and the flow label are stored. Method card and design check before use.
- (measured, 2026-12-11) The singlet deficit is not the colour factors alone: on 400k SM qq̄ → tt̄ events the
  written singlet share is 0.125 ± 0.006% against an exact 0.662 ± 0.001%; the pure colour-factor relation gives
  0.148% and is excluded (χ² 97.8 for 10 bins), while the generator's configuration rule evaluated exactly (γ and
  Z as separate configurations, no colour sums, no interference) gives 0.121% and describes every bin (χ² 8.6).
  The correction weight therefore uses that rule for the generator's probability. My earlier "about 4.5 times"
  and "1.4%" are replaced by these numbers (1.4% was an inference for a different phase space).
- (decisions made, 2026-12-11, flow-correction weight after its design check) The exact singlet probability is
  stored for all 86 EFT hypotheses, so the toggle is defined for each (about 17 CPU-h per 4M sample [E]; asked
  again above 40). Its loss of effective sample size (3% of the qq̄ events on the prototype, about 0.5% of a
  sample; weights at most 9) is a price of the toggle, not a reliability criterion. The rule at the E1 and E3
  points is measured on qq̄-only sets, not only read from the source. Pilot files on EOS are not overwritten:
  files with the weight are written beside them under a new name.

- (decisions made, 2026-12-11, shower-production pilots, writer-format) The event weight of every shower file and
  record is the LHE XWGTUP (`lheWeight`), never the generator's: Herwig divides it by a constant per IDPRUP. The
  records' σ on collapsed LHE files is set at the merge from the LHE pass's json (`--sigma`). The per-event seed is
  the design-checked 1 + 10⁷ r + N; a pair also needs the same job seed (Pythia's initialisation is seeded by it).
  The memory request with records is 2 × (425 + 0.10 n) MB (slim_records' measured growth). The packing's ρ shift,
  not resolved at 10k, is measured on a 400k P1 run with the Raw tree (7 CPU-h, within the pilot budget). The step
  scan stops at 0.03 (FastJet fails at 0.1). V5 of the colour-singlet pair is checked from `--partons` (Pythia) and
  the guard HepMC (Herwig), with no format change.
- (user, 2026-12-11) On the Powheg hvq finding: "A. what is the computational cost of removing the hard clipping?
  How invasive would it be to e.g. sample w.r.t. some transformation which is flatter? Or some other minor
  optimisation along those lines...? B. Please investigate why the spin correlations are still weaker even with
  the fix C. What do you mean about the hvq line shape? Please confirm that the outputs from the patched powheg
  are physical and consistent". Given to the same agent, up to 15 CPU-h more (my choice); results go into
  `planning/shower_production/powheg_decay_cause.md`.
- (user, 2026-12-12) The Pythia FSR weight at μR × 0.25 (`fsrConHi`) is unusable (N_eff/N 0.053 on 400k; the
  factor-2 and factor-√2 FSR weights and μR × 4 are usable, 0.66–0.95): "no worries we don't need the factor 4
  variation". No explicit run is added for it.
- (decision made, recorded 2026-12-12) The hard process has e and μ as leptons only, no τ (stated to the user on
  2026-12-11; raised again by the review of the LHE chain as not recorded). A τ sample would be a separate
  generation.
- (decision made, 2026-12-12) The 4M hard-process samples are generated with new seeds from chunk 0; the pilot
  chunks are not part of them and stay an independent sample (the CP-odd rule was designed and calibrated on the
  pilots, so including them would make its test partly in-sample; it costs the same). The old pilot files stay on
  EOS until the user decides.
- **2026-12-12, shower chain after its review round 2 (decided by Claude; reversible, both levels and all files
  stay stored).** (a) `TimeShower:mMaxGamma = 4.0`, the value in the provenance of CMS's RunIII2024Summer24
  TTtoLNu2Q samples. (b) The records' truth of the W decay is, for every program, the angles of the hard-process (LHE) W decay in
  the lab helicity frame, which the reader already uses (`records.loadHP`); no transport into the showered W's
  frame is defined, since none reproduces the showered level (plan 4.3): Herwig's level (ii) contains the gluon of its hard matrix-element correction in
  W → qq̄ and would differ in definition by −0.0054 ± 0.0020 in ρ₀₀. (c) H1 (Herwig dipole) runs with the b quark
  on shell at the LHE's 4.18 GeV; listing the b as off shell sent it into the hadronisation at 3.47 GeV instead of
  the tune's 4.085. (d) Tier 1 includes a reseed of H0 on 100 chunks (40–55 CPU-h): it measures the Herwig error
  scale on production events and settles the Re D shift of −0.049 ± 0.016 seen between H0 and its reseed in the
  pilot (expected zero; σ ≈ 0.010 with 100 chunks). (e) The Pythia soft-event window is stated relative to the b
  mass (m_bX² − m_b² < 8.2 GeV²), not by a cut tuned to pass.

- **2026-12-15, resolved tier 1 and the E1/E3 showers** (lead). (a) Names `t1r<card>`, `t1E1`, `t1E3`. (b) Chunks
  split into parts (resolved 5, E1/E3 10; about 5 000 events per job), shown correct on a real chunk against an
  unsplit run, with a planted defect (`pilot_shower.md`, the recipe section). (c) Seed ranges distinct from every
  earlier submission: `--seed-offset` 200000 (resolved), 300000 (E1), 400000 (E3); no collision with any earlier
  job seed. (d) The P files are showered, as in the boosted tier 1; the flow-correction weight joins by event id.
  (e) `--partons` on t1rP0 only, as on t1P0. (f) The pilot sets the resolved reference for the rate criteria that
  were set on boosted events (Pythia and Herwig soft sides, H1's dipole fraction).
- **2026-12-15, user: E1 and E3 at the higher cost.** The two dedicated EFT samples run at about 140 CPU-h each
  (plan: 60), because production Pythia events take 116–148 ms; about 160 CPU-h more, step 1 stays inside its
  total. The ranges follow the inspection of their chunk-0 pilots.
- **2026-12-15, AN results on NFS** (lead). The results the note is built from are in `anResults.RESULTS`
  (`/uscms_data/d3/srothman/vpolgen/vpolresults`), the default of the report steps; jobs are submitted with
  `submit_an.py --no-publish`, which writes nothing on EOS. Reason: the EOS copies (`/store/user/srothman/vpolresults`)
  hold results of the hard-process mass join and must not be read by accident (a step without a result on NFS now
  fails instead; `VPOL_RESULTS=root://cmseos.fnal.gov//store/user/srothman/vpolresults` reads them on purpose), and
  the user area takes no writes. Whether the EOS copies are replaced or removed is the
  user's decision (the lead asks).
- **2026-12-15, content checks of the resolved and E1/E3 ranges run on the login node, on 50 jobs per sample**
  (writer-format). "50 random chunks" is read as 50 random chunks with one random part each (numpy seed 20261215,
  the same jobs in every sample of a set): about 250 000 events per sample, as the boosted step 2 checked about
  200 000, which settles a soft-side rate to ± 0.016%. Reason: no submissions were allowed, and the check takes
  13 s per job locally (about 4 min per sample at 4 jobs at a time, nothing kept but JSON and small npz in `/tmp`).
- **2026-12-16, user: step 2 (12M) held; physics on the tier-1 samples first.** More Monte Carlo is produced later
  when a study needs it. The Herwig dipole (H1) behaviour gets a dedicated study
  (`planning/shower_production/herwig_dipole.md`). Consequence: the P0/P1 replication (D2) and the choice of one
  configuration for nominal and variations wait for the next production.
- **2026-12-16, outline of the iteration-5 note** (lead, on the writer's proposal). Sections: introduction; spin
  states of one and two W; SM states at the hard process (WP2, WP2b); showered samples (tier 1, exact join,
  validations, vibegraph checks); observables (WP3, step-1 read, open surprises stated); measurement, correlations at
  detector level, new physics (placeholders; Re C_tW slope and cHQ3 null filled); conclusions; appendices samples,
  validations, luminosity and cross sections. Round-4 method, precision, intervals, systematics, foundation, merged,
  resolved, frames, stages, recoil and selection appendices dropped (superseded by the tier-1 work, stale through the
  join, or resting on faulty Herwig records; reachable in git); the round-4 precision baseline not carried (one
  unexplained 2.3σ check). Results the note quotes are written to `anResults.RESULTS` with provenance, never read
  from `scratch_claude`.
- **2026-12-16, WP3: the top-frame F₀ is a consistency test, not a calibration** (lead, after the design check
  `reviews/20261216-wp3-design.md` item 3). Higher orders move F₀ by about −0.011 and the recoil maps act per
  generator (−0.0006 P0, −0.0040 H0, −0.0135 H1 in the top frame), so a slope fitted on it calibrates nothing beyond
  a floor of 0.017; the leptonic-W studies (C1, C2) carry the calibration.
- **2026-12-16, user: the note is the main repository of all results and studies.** "We should make sure the AN
  includes this list of ideas [planning/next_ideas.md]. We should also make sure the AN includes A. The details about
  LO, NLO, NNLO, etc generation and decays (from our existing work) B. The details about the various bugs, issues, etc
  we have observed with different generators/MCs, etc C. A detailed discussion of the first-principles literature, LO,
  NLO, NNLO, etc distributions, helicity fractions, etc and the interpretation of various effects. D. Details about any
  other investigations, bugs/issues, etc that we come across. Details which do not fit in the main text or are not
  appropriate for it (probably most of the above) should go in appendices, so that the main body is not too bloated.
  ... Do not overly bloat the main body or dilute its messaging for this --- thats what appendices are for."
  Applied (lead): the ideas list moves into a note appendix, which becomes its one home (`planning/next_ideas.md`
  becomes a pointer); B and D share one appendix of generator issues and investigations, to which every later
  finding is added; the main body keeps one sentence and a reference per item.
- **2026-12-16, WP3 D/E routes** (wp3b, accepted by the lead; `planning/wp3.md` D and E): the D3 sample-variation
  shifts of Δ are skipped (σ ≈ 0.21 at 4M, the size of Δ itself; design review item 10); the top-frame charge flow uses
  40 cos θ bins (the 20-bin response gave noisy plant recovery in the quick run).
- **2026-12-16, user: "Please go ahead with the wider-cone studies. Can we also start WP4 in parallel?"** Applied
  (lead): (a) a wider-cone work package (idea 1 of the note's appendix `app:ideas`): method card and design check,
  then the test on the existing records (`_wide.npz` regions R = 1.0/1.2/1.5), up to 20 core-h without asking;
  new records (a candidate built about the W direction) are sized in a pilot and asked before production. (b) WP4 on
  the full-simulation pilot as the plan defines it, analysis condor up to 20 core-h without asking; the QCD multijet
  production (decision 6) is sized in a pilot and asked before it runs.
- **2026-12-16, user: "Yes WP4 can skim"** (asked: may WP4 process an unskimmed TTtoLNu2Q NANO for the resolved
  category, 2 MiniAOD files, about 2 CPU-h, about 2 GB in the group area). Approved; this is not a decision on the
  full-simulation scale-out (item 4).
- **2026-12-17, lead: the information pruning rule stays crit = info − noise > 0 (t = 1).** wp3d showed
  `polar.precisionFromInformation` is correct (charge/binning review item 1: the even estimators' Jacobian columns
  of Δ, Re S, Im S are nonzero at up to 7σ in independent halves, so freeing the odd parameters really costs ρ00
  precision). The rule keeps a null parameter in 11–27% of cells, which inflates σ (conservative); t = 2 would drop
  a real λ = 3 parameter 71% of the time and understate σ. Keep t = 1, and state the false-keep rate where a
  precision with a weakly constrained parameter (1 < λ < 3) is quoted. Reversible: one constant in `bvana/polar.py`
  and a rerun of the callers.
- **2026-12-17, user, on WP4's productions:** "1. Go ahead and bring the branch into the main checkout 2. Go ahead on
  20 files 3. Yes go ahead". Applied: (1) the branch `study/vpol-step5` is brought into the main checkout so that the
  production configs (reached through eecdev's `SRothman/configs` symlink) exist there, and the two productions are
  submitted from it; (2) the unskimmed TTtoLNu2Q NANO runs on 20 MiniAOD files (about 5 CPU-h, 0.9 GB in the group
  area), replacing the 2-file approval; (3) the offline electron ID scale factors use EGM's 2026-12-07 release
  (OPEN_QUESTIONS Analysis decisions 6).
- **2026-12-17, lead: the AN's make scripts that no longer feed it are deleted** with their 85 generated `.tex` files:
  make_axes, bkgreq, budget, calib, categories, charge, containment, deltaresponse, detgap, foundation, frames,
  frames_rho, fsr, gensamples, genselection, intervals, jointcheck, linearity, mccheck, merged_an, methods, noinfo,
  polsim, precision, reco_categories, recoil, resolved, sideband, spinres, stages, syst, truthdef, xaxis (`.py`).
  Reason: dropped round-4 sections; nothing in the AN uses their outputs; recoverable from git at
  db83b0c, their last commit. Their result files in `vpolresults/` stay.
- **2026-12-17, user: answers to the lead's list of open decisions** (numbers as in the lead's list):
  1. full-simulation scale-out: no decision; a detailed proposal after the preliminary WP4 results (question 4);
  2. QCD multijet: both, the MC production validating the data-driven estimate from the non-isolated lepton sideband
     (question 8 closed); its size after the pilot yields;
  3. fiducial witness: no decision yet (question 14);
  4. Herwig in the systematics: H0 and H1 as two shower alternatives to P0, each shift against the hard-process
     truth on the same LHE events; the generation ladder is not run; HW19 stays open and is stated;
  5. the reseed difference in Re D (P1 − P0, −3.1σ): replicate at half size (about 100 CPU-hours);
  6. the 12M second step of the boosted shower production: held until there is a clear need;
  7. the larger hard-process control (MG8, about 16M SM events): a pilot to measure the cost;
  8. generation route of the hard-process W results (2026-12-09 item): already superseded by the switch to vibegraph
     for everything (2026-12-11 decisions above); the MadEvent artifact remains a stated limitation of the round-4
     decay-chain samples only;
  9. resolved sample size: held until the pilot results of the resolved study;
  10. question 9: left open;
  11–12. the draft to the Herwig authors and the POG questions: the user decides what to say externally;
  13. the claims index: committed and pushed (b6664a0);
  14. superseded result files: no preference (kept);
  15. clean-up: the MadEvent diagnostics were already deleted on 2026-12-11; the remaining `TTsemi_incl_ms0..3`
     archives are part of the MadSpin sample, and the Herwig `S/full` records are the inputs of
     `result_herwigdipole_v4.json` (HW19 open), so nothing is deleted now.
  Closed by the lead with the user's agreement: question 11 (FSR without the window: in the next-step ideas, possibly
  answered by tier-1's showered variations), question 12 (its table was deleted with the round-4 sections, b139cae),
  question 13 (the nominal Pythia recoil: decided 2026-12-11, "Lets change the default to be recoil-to-top": the
  nominal stays `recoilStrategyRF = 0`, the CMS setting is a variation; plan WP3c; this supersedes the 2026-12-11
  "Nominal shower" entry above). The redundant QCD pilot tag `20261217_vpolttsemi-wp4qcd` was deleted from EOS at
  the user's word (8 MB; its work directory with the timing logs is kept).
- **2026-12-17, user: MG8 control** (pilot and reviews closed, 031406d): the 16M production "Not now"; if it is
  produced later, stored as piloted (LHE files plus records with the weights, about 42 GB). On electroweak tt̄ the user
  asked "Shouldn't we use templates from our newest (incl EW effects) samples? Surely including EW production is
  better." Lead's answer: yes. The reference for MG8 becomes the current vibegraph samples against zero (does the
  top-frame prediction close on the generator we use?), not the round-4 QCD-only templates. Electroweak tt̄ is then
  physics, its polarised tops a known part of the expected offset (about −0.00023), not a correction. The templates'
  error, and the 2.0σ ceiling it set, drop out: pooled with tier 1, 16M would give an error of 0.00037 on the
  vibegraph offset (today +0.0014 ± 0.0008). MG8 is to be rewritten in that form in the plan and the AN.
- **2026-12-17, user: round-4 samples and MadGraph effects are out of scope for round 5.** "In general we shouldn't
  worry about any madgraph effects that don't appear in our new vibegraph samples. The round 4 samples have various
  known problems and should not be used for anything in round 5 (this is why we generated a large set of new MC)."
  Consequence: MG8 is rewritten as a vibegraph-only question (no template comparison); the places where round-5 text
  still uses round-4 samples as a reference are listed before a separate cleanup.
- **2026-12-17, user: round-5 work relies on round-5 MC only.** "Please make sure that all of the round 5 work
  relies on round 5 MC (with the potential exception of closed studies which have been carried forward from round
  4)". Round-5 MC: the vibegraph samples of the shower production and their showers and records, and the CMS-official
  MiniAOD in our NANO productions. An audit of every round-5 script, result and AN statement against this rule is
  running (lead, 2026-12-17); violations are fixed by rerunning on round-5 samples, within budget or asked.
- **2026-12-17, user: vibegraph audit.** The audit of the vibegraph samples found no defect that biases ρ00 or Re D
  at the target; VG15 (boosted hadronic-W Δ −3.4σ from LO) and MG8 stay open. User: "Go ahead and run the cheap
  checks. I don't think we need to worry about a 0.001-level effect on a parameter we don't expect to be very
  sensitive to anyway." So no independent boosted sample for VG15 or MG8; the cheap checks (colour flow qqSS/qqSO,
  binned single-W at 4M, electroweak-only sample; about 2.5 CPU-h) run.
- **2026-12-17, lead: migration of round-5 work to round-5 MC** (audit of the same day; user rules above). Fixed by
  rerunning on tier 1 (about 10 CPU-h): the W-pair state of objective 1 and its witness (on t1rP0, with a gluon-fusion
  table rebuilt from vibegraph; the headline witness becomes the vibegraph one), the CP test (t1P0), the laboratory
  state from the top frame and the hard-process truth table (t1P0), and the library default NOMINAL_4M. Removed: the
  Herwig-dipole comparison with round-four template records and the settings ladder it motivated (H1's own mechanism
  stays), the round-four "what the shower adds" table. Lead's decisions on the unclear items: predictions made from
  round-4 numbers are dropped as validation evidence (re-derived from tier 1 where the comparison matters);
  TTsemi_vg (round-5 vibegraph, outside the production) is replaced by t1rP0; the MadGraph/MadSpin generator-route
  comparison moves to an appendix as a record, its open MG and MS items out of scope; the Powheg hvq study is kept
  (it concerns the CMS sample's generator); polarized known-answer tests use exact reweighting in the true angles.
  Reason: the user's rules, and every replacement sample exists. Allowed carry-overs from closed round-4 studies: MG3-5,
  HW1, HW2, HW15, OC1, PY12, EA1-EA6.
