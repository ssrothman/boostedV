Next step: lets be systematic about our Z+X work. Make a new configuration and a new note, both named ZX_careful.
The signal processes are:
 - Z+V with V->qq (V=Z, W)
 - Z+H with H->qq or H->glu glu (stretch goal)

The background processes are:
 - DY (dominant by far) (use the PTLL-binned madgraph samples)
 - ZZ with both Z->ll
 - WZ with Z->ll and W->lnu
 - WW with W->lnu W->lnu
 - ttbar
 - single-top

Then the plan is:

1. Populate a first draft of the note with the current setup, copying when relevant from ZX_test

2. Evaluate the efficiency and fake rate for the dilepton selection in signal and background MC as a function of:
    - Lepton identification
    - Lepton isolation
    - Lepton cuts and thresholds
    - Dilepton cuts and thresholds
    - Lepton reconstruction (dressing, etc)
    - Corrections and scale factors
    - Other pieces that you can suggest

We will need plots of:
    - Fakes rates and efficiencies (including background efficiencies for processes that do not contain genuine leptonically-decaying Z bosons)
    - The resolution with which we reconstruction the various properties of the leptonically-decaying Z boson

For this study we should relax all of the other pieces of the event selection so as to study this element in isolation. 

3. Evaluate the efficiency with which we can select the hadronically-decaying boson in the signal samples, as a function of:

 - Jet selections, cuts, thresholds
 - Back-to-back requirement
 - Extra-jet veto
 - Other simple kinematics requirements that you can suggest (but not sophisticated ML taggers, etc. Leave those for later)

We should produce plots of:
 - The efficiency with which we select the jet corresponding to the hadronically-decaying boson
 - The properties of events in which we fail to select the jet corresponding to the hadronically-decaying boson
 - The resolution with which we can reconstruct the properties of the hadronically-decaying boson (including mass, pT, direction of travel, etc). We should compare different potential axis definitions, and compare the resolution using the properties of the recoiling Z->ll vs just using the properties of the jet. 

4. Evaluate the efficiency with which we can eliminate backgrounds through simple kinematic requirements. Here will should evaluate the selection efficiency for all signal and background processes as a function of:

 - Extra-lepton veto
 - Extra-jet veto
 - Back-to-back requirement
 - Other simple requirements that you can suggest (but not sophisticated ML taggers, etc. Leave those for later)

5. Determine an initial "settled" event selection procedure, set of cuts, etc. 

6. Move on the EEC observables. The production runs should just dump tables of 
 - The jet constituents
 - All of the particles in the event
 
 We should evaluate various setups for energy-energy correlator observables, including 

  - full-event EECs
  - opposite-hemisphere EECs
  - per-jet EECs
  - Anything else you might suggest

With various selections:
 - Minimum pT thresholds for jet constituents (0, 0.2, 0.5, 1, 2, 5) GeV
 - Requirements that the particles be associated with the PV (either with fromPV flag, or with dz, dxy)
 - Requirements that the particles be displaced (minimum dxy, but still maximum dz)
 - All particles vs only charged particles  
 - Anything else you might suggest

For each setup we should:
 - Produce EEC plots with pT * Delta R on the x-axus
     - One version of these plots should be binned linearly from ~50 GeV to ~500 GeV to show clearly the signal
     - We need to illustrate clearly the signal + background/backgroud ratio
 - Produce EEC plots with various selections on the GloParT V->qq score (with different fixed DY efficiencies) to observe the degree of scultping, as well as the amount of signal enhancement
 - Produce signal-vs-background significance estimates (along the lines of S/sqrt(B), but taking into account the non-poissonian highly-correlated EEC statistics)
 - Anything else you might suggest


For each step you must:
A. Update the main body of the ZX_careful AN with the updated details of the current state-of-the-art
B. Write a new appendix to the note with the details of the study, relevant plots and tables, and relevant findings. 

---
## Decisions and modifications (recorded 2026-11-20, after the follow-up questions)

Numbering: the plan has 6 steps (1 note draft, 2 lepton study, 3 hadronic-boson study, 4 background kinematics, 5 settled selection, 6 EECs). I stop and report after every step so we can freeze elements before the next one.

Deliverables, one set per step (not one global set):
- production config `simulation/configs/ZX_careful_<step>.yaml` and sample list `simulation/production/samples_ZX_careful_<step>.yaml`;
- bvana analysis config `analysis/configs/ZX_careful_<step>.yaml`;
- the AN in a separate tree `notes/ZX_careful_AN/` (copied from `notes/zxtest_AN` where relevant); each step updates the main body and adds an appendix.
- Background samples may be dropped from later steps once the selections eliminate them.

Samples: Summer22EE MC only (no data).
- Signal: ZZ->2l2q, WZ->2l2q (V=Z,W); ZH and ggZH with H->bb, cc (Hto2B, Hto2C) and H->gg (Hto2Glu, stretch).
- Background: DY (PTLL-binned madgraph), ZZ, WZ, WW (leptonic), ttbar, single-top.

Phase space: relax pT(ll) in the lepton study.
- Fill pT(ll) < 200 GeV with the inclusive `DYto2L-4Jets_MLL-50` sample (already in `samples_zxtest.yaml`), with an LHE Vpt < 200 filter during the production, stitching to the PTLL-200to400 / 400to600 / 600 bins.
- New per-sample production filter `lheVptMax`: filtered events are not written, but `genEventSumw` counts all events, so xsec*lumi/sumw stays correct.

Lepton-study production (step 2): new production, many versions of the event selection run in parallel.
- Each event stores one pass/fail bit per selection variant; the offline comparison uses these bits (avoids the loose-selection pair bias in `TODO.md`).
- Drop as much other NANO content as possible to keep the output small.
- The variant mechanism is designed in the step-2 plan file, not yet.

Channels: optimise both Z->mumu and Z->ee. Electron optimisation may need new EGM tooling (e.g. scale/smearing, IDs, SFs; see the open EGM items in `TODO.md`), to be scoped in the step-2 plan.

POG policy: adhere to the MUO and EGM POG recommendations as given in the local wiki mirrors (`~/nobackup/cms-wikis`) whenever possible. Every deviation is stated in the AN with how and why (extends the existing `notes/zxtest_AN/jme_review.md` practice to MUO and EGM).

Step 1 status (2026-11-20): done, awaiting review. Confirmed by the user: the PTLL bins are defined on LHE Vpt (stitching boundary OK); ZX_test is only the starting baseline for step 2, which relaxes and clones many selections and drops all space-expensive outputs. All inherited ZX_test results, tables, cutflow and appendices were removed from the AN; ZX_careful numbers replace them as the steps are done.

Step 2 plan (draft, 2026-11-20; file deleted 2026-12-01, results in AN Appendix A), including the survey of the MUO and EGM recommendations and the open questions.
Step 2 plan updated after review (decisions 1-6, A, B; electron triggers study).
Step 2: fake classification confirmed; electron-trigger approach recorded in the step-2 plan.
