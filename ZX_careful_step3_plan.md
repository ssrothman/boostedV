# ZX_careful step 3: selection and reconstruction of the hadronically decaying boson

Status: 3a review answered (2026-11-23), definitions frozen below; nothing is implemented. Parent plan: `ZX_careful.md` (step 3 of 6); previous step: `ZX_careful_step2_summary.md`.

## Contents
- [Goal and scope](#goal-and-scope)
- [Prerequisites and facts that bound the study](#prerequisites-and-facts-that-bound-the-study)
- [Definitions](#definitions)
- [Selection variants](#selection-variants)
- [Failure analysis](#failure-analysis)
- [Resolution study](#resolution-study)
- [Production design](#production-design)
- [New tooling](#new-tooling)
- [Analysis and outputs](#analysis-and-outputs)
- [AN deliverables](#an-deliverables)
- [Work packages and checkpoints](#work-packages-and-checkpoints)
- [3b audit findings](#3b-audit-findings)
- [3c status](#3c-status)
- [Open questions](#open-questions)

## Goal and scope
Using the settled step-2 lepton selection, measure (signal MC only, Summer22EE):
1. the efficiency to select the jet that corresponds to the hadronically decaying boson (V = Z, W; H -> bb, cc, gg), as a function of the jet selections, thresholds, back-to-back requirement, extra-jet veto and a few simple kinematic requirements (no ML taggers; GloParT/ParticleNet stay stored for later, not used);
2. the properties of the events in which the right jet is not selected, split by the reason;
3. the resolution of the reconstructed boson (mass, pT, direction) for different axis definitions and for the two estimators: the jet vs the recoiling Z -> ll.
Everything else in the event (extra-lepton veto, MET) is relaxed. Background rejection is step 4; DY enters here only as a reference in the "what do we select instead" comparison (open question 3).

## Decisions from the 3a review (2026-11-23)
1. Step 2 is frozen; its authoritative conclusions are the AN (Table `tab:finalsel`, `app:leptons:res:final`): muons high-pT ID + loose mini-isolation (|dxy| < 0.2, |dz| < 0.5 in the ID), 27/15 GeV, corrected hybrid momentum; electrons medium ID + |dxy| < 0.2, |dz| < 0.5, smeared, 33/15 GeV; POG FSR-recovery dressing of the pair; opposite charge, pair closest to mZ, no dR requirement, window mZ +- 20 GeV; trigger ORs as in the table. This is the step-3 lepton selection.
2. AK8 jets are stored down to the MiniAOD floor. AK4 jets are not an alternative to AK8 for the boson; they are used only for vetoes (extra-jet veto, jet veto map).
6a. Floors (user, 2026-11-23): the production writes events with pT(ll) >= 150 GeV (reco or gen level), so the reco turn-on above the ~170 GeV MiniAOD AK8 floor is visible; the gen AK8 jet floor is lowered from 150 to 120 GeV (`jetCuts.ptMin` of the gen collection, `ZX_careful_step3.yaml`), so the reco turn-on is not cut by the gen floor.
3. Denominator: D1 is nominal; the D0 -> D1 -> D2 efficiencies are also reported.
4. Signal only. The truth/jet matching of the Definitions section is adopted.
5. H -> gg has the same priority as H -> bb and cc (production, tables, figures of merit).
6. Everything is fully corrected: AK8 V4 JEC + JER, the corrected soft-drop mass (`axisSoftDropMass`, subjet JEC + JER) as the mass; the MiniAOD `msoftdrop` and uncorrected jets appear only as comparison variants. Any quantity that has a recommended correction in the JME wiki and is not applied is listed in the AN.

## Prerequisites and facts that bound the study
- **Step 2 frozen** (decision 1). Implementation point: the production's lepton selection must reproduce `tab:finalsel` in the job (the step-2b production applied it as flags on stored candidates; the dilepton channel of the step-3 config needs the high-pT + mini-iso muon objects, electron medium + IP objects, and FSR dressing in the channel).
- **MiniAOD AK8 floor (AN `sec:recojets`).** `slimmedJetsAK8` stops at MiniAOD pT ~170 GeV; below that daughters and PF information are dropped (jets then get `jetId` bit 2). Reco AK8 efficiency vs boson pT is therefore zero below ~170 GeV by construction, whatever the cuts; the production should store AK8 jets down to the floor (not 200 as in step 1) so the turn-on is measured, not assumed. AK4 jets are not used as a substitute (decision 2).
- **Config state to verify.** `ZX_careful_step1.yaml` has `backToBack: {enabled: true, dPhiMin: 2.8, asymmetryMax: 0.3, extraJetAlphaMax: 0.0}`. `analysis.schema.yaml` says `0` means any extra jet vetoes and negative means disabled, while the AN selection table says disabled (-1). Either the config in step 1 is strict or the AN is stale; check in 3b before reusing any step-1 NANO.
- **Existing tooling to reuse (verified present, results to be re-read at 3b, not assumed):** `bvana/truth.py` (jet to hadronic boson match, status 0/1/3/2), per-jet `truth` axis and `bosonPdgId/bosonPt/bosonDR/nBosonDaughters` columns, 8 alternative axes + `recoil` axis (`NANO.md` 4.x), `axisSoftDropMass`, `analysis/vvBosonLocation.py` (where the boson is when the selected jet is not it), `analysis/ptResolution.py` (jet pT vs Z pT resolution), `analysis/vvTruthSplit.py`, `analysis/leptonStudy.py` (template for the per-sample JSON, weighting and chunked reading), `bvana/sensitivity.py`.
- Jet-level production of step 1 stores one back-to-back jet per event, so the selection cannot be relaxed offline from it; step 3 needs a new production (Production design).

## Definitions
To be frozen at checkpoint 3a.
- **Generator boson**: the last-copy hadronic V (W, Z) or H of `prunedGenParticles` with its two quark/gluon daughters (the construction of `bvana/truth.py`; the H -> gg and H -> cc cases need the same treatment). Stored: four-vector, pdgId, daughters' four-vectors, decay flavour, and ΔR(qq).
- **Event denominator** (three nested tiers, quoted separately so acceptance and selection are not mixed):
  - D0: generator Z -> ll (e or mu, Rivet-dressed) in the nominal lepton acceptance (27/33 and 15 GeV, mZ +- 20 GeV, the gen channel of the production) with generator pT(ll) >= 150 GeV, the production floor (events below it are not written), with the hadronic boson of the signal process present;
  - D1: D0 and the reco dilepton selection of the settled step 2 (so the jet efficiency is conditional on the lepton selection);
  - D2: D1 and reco pT(ll) >= 200 GeV (the ZX_test value, a placeholder until step 5).
  The acceptance steps D0 -> D1 -> D2 are reported once; jet efficiencies use D1 as the default (open question 2).
- **Boson jet** (truth-matched, at reco and gen jet level): the AK8 jet closest to the generator boson within ΔR < 0.8 that contains both daughters (each ΔR(q, jet) < 0.8). Variants of the matching (ΔR(jet, V) < 0.4 only; daughters inside 0.6/0.8/1.0) are shown, since the match defines every efficiency; the nominal value is a decision for 3a.
- **Jet efficiency** = P(selected jet is the boson jet | denominator tier); **purity** = P(boson jet | an AK8 jet is selected). Both as functions of generator boson pT (bins 100/170/200/250/300/400/600/1000), boson |eta|, ΔR(qq), pT(ll), nPV, per signal sample (ZZ->2l2q, WZ->2l2q, ZH bb/cc/gg, ggZH bb/cc/gg), and per lepton channel.
- **Weights**: xsec x lumi / genEventSumw, generator weight, pileup weight. Statistical errors: binomial (weighted) for efficiencies, Poisson sum of w^2 for yields, bootstrap for resolution widths/medians (as in step 2).
- **Resolution** of a quantity x for a reconstruction R: residual (x_R - x_gen)/x_gen for pT, mass; ΔR / Δφ / Δη for directions; median (response) and half-width of the central 68% plus the fraction in the tails, in bins of generator boson pT and for matched boson jets only (and, separately, the fraction of events for which the matched jet is not available).

## Selection variants
One-at-a-time scans around a nominal point, plus a small set of combinations. The scans are done offline on stored tables (see Production design), so each variant is an event-by-event recomputation (cut on stored objects), not a production flag.
1. **Jet kinematics**: pT threshold (170 to 400), |eta| (1.5, 2.0, 2.4, 2.5, no limit within tracker), choice among passing jets: leading pT (current), largest |Δφ| to the Z (closest to back-to-back), closest in pT to pT(ll), closest soft-drop mass to m_V; simple selectors only. All selectors take the largest-|Δφ| orientation; the opposite (jet nearest the Z in φ) is not a candidate.
2. **Jet identification**: none, Tight, TightLepVeto, with and without the "no PF information" jets; minimum charged constituents (0, 1, 2); PUPPI vs the MiniAOD floor.
3. **Lepton-jet overlap**: cleaning ΔR (0.4, 0.8, 1.0, none).
4. **Back-to-back**: Δφ(jet, Z) minimum (2.0, 2.4, 2.8, 3.0), asymmetry |pT_j - pT_ll|/(pT_j + pT_ll) maximum (0.2, 0.3, 0.5, 0.8, none), with the reference being the Z -> ll (production B2B uses the nominal jet only; here the full selector is re-evaluated offline).
5. **Extra-jet veto**: AK4 PUPPI (pT > 20, |eta| < 2.4, ΔR > 1.2 from the AK8 jet, > 0.4 from leptons) with α = pT_extra/pT(ll) thresholds (none, 0.1, 0.2, 0.3, 0.5, any); also the number of extra jets. Reco and gen (AK4 gen jets, no ID).
6. **Other simple kinematics** (proposed; each tested for efficiency and, via the failure analysis, for what it removes): soft-drop mass window around m_V (m_SD from MiniAOD, and the corrected `axisSoftDropMass`), mass-window sizes; τ21 (and N2) upper cut; ΔR(jet, recoil direction); jet pT / pT(ll) ratio window; scalar-sum HT of extra AK4 jets; the ISR recoil (vector sum of extra jets) as a correction to the pT(ll) estimator. No tagger scores. These are efficiency-only here; their background cost is quantified in step 4.
7. **Jet corrections** (nominal: fully corrected, decision 6): none / JEC / JEC + JER, and `msoftdrop` vs corrected soft-drop mass, to measure what each correction changes in the boson-jet efficiency and resolution (the JER only in MC).
8. **Level**: reco jets and gen jets (AK8 gen jets, 120 GeV floor), to separate detector and reconstruction losses from kinematic ones.

Reported for each: the efficiency (D1), purity, and the efficiency of each selection step in the cut flow (exclusive and sequential).

## Failure analysis
Every denominator event gets exactly one category, in the order of the cut flow:
1. boson outside kinematic reach: no gen jet / reco AK8 jet within ΔR < 0.8 with pT above the MiniAOD floor (boson pT low), or boson |eta| outside the acceptance;
2. boson partially contained: ΔR(qq) > 0.8 (resolved), one daughter lost or outside the jet, or the two daughters merge into a jet with the wrong content (e.g. gluon radiation carrying off the pT);
3. jet present but fails pT / |eta| / identification / constituent count;
4. boson jet removed by the lepton-jet cleaning;
5. a different jet is selected as leading (ISR, radiation, pileup), the boson jet exists and passes;
6. boson jet selected, fails the back-to-back angle, the asymmetry or the extra-jet veto;
7. selected (correct).
For each failure class: distributions of boson pT, |eta|, ΔR(qq), pT(ll), the selected jet's identity (truth status from `bvana/truth.py`: hard-process parton, boson decay quark, none), extra-jet multiplicity and α, nPV, and the mass of the jet that is selected. The aim is to tell kinematic loss (irreducible) from selection loss (recoverable), and to quantify what the back-to-back requirement and the extra-jet veto cost in signal.

## Resolution study
Reference: the generator boson four-vector (last copy), also quoted against the sum of the two daughter four-vectors and against the matched gen AK8 jet (to separate hadronization from detector effects).
- **Jet-based**: pT (nominal jet, JEC, JEC + JER; also the pT of the jet with the matching quarks only), mass (MiniAOD `msoftdrop`, corrected `axisSoftDropMass`, the jet mass, the mass of the sum of the constituent four-vectors), direction: ΔR and Δφ of each stored axis (standard FastJet, WTA, soft-drop, the eight of `sec:axes`, and `recoil`) to the generator boson, and the same for the jet four-vector direction.
- **Recoil-based**: pT_boson ~ pT(ll) (with reco, dressed and gen leptons); φ_boson = φ_ll + π; η is not constrained by the dilepton and is not used (stated); the difference pT_jet - pT(ll) is the b2b balance variable and gets its own resolution plot.
- **Combined**: pT estimators from the weighted mean of the jet and the recoil with the weights from the measured widths; the pT estimator with the ISR/extra-jet vector sum added to the jet (to see whether the AK4 jets restore the balance).
- **Direct comparison** plots: jet vs Z -> ll for pT and φ, in the same pT bins, in every signal sample; separate by lepton channel because the pT(ll) resolution depends on the channel (step 2 numbers).
- A figure and a table of the reduced quantities (median, 68% half-width, tail fraction) per estimator and pT bin; at most four curves per figure.
Prior results (`ptResolution.py`, `vvTruthSplit.py`, AN Appendix B) are reread, not trusted from memory, and reproduced inside the new framework as a closure check.

## Production design
Principle (as in step 2): keep the tables small, store every object once, relax every cut that the offline scan needs; extra-lepton veto off.
- **Config** `simulation/configs/ZX_careful_step3.yaml` generated or cloned from `ZX_careful_step1.yaml`/`ZX_jetfree.yaml` (the step-2 lepton selection and the `leptonStudy_cfg` lepton block as the dilepton channel); analysis config `analysis/configs/ZX_careful_step3.yaml`; sample list `simulation/production/samples_ZX_careful_step3.yaml`. Both files are checked into the repo and generated by a script if there is more than a handful of edits.
- **Event selection in the job**: the settled dilepton selection (pT(ll) >= 150 GeV, decision 6a) and trigger; back-to-back disabled in the job (so the offline scan sees all jets); extra-jet veto disabled; extra-lepton veto disabled.
- **Stored per event**: settled `Zmumu`/`Zee` boson (with the step-2 per-lepton columns that matter for the leptons' acceptance); all reco AK8 jets above the MiniAOD floor with the full `EECJet` columns except constituents (jetId bits, JEC/JER factors, raw pT, soft-drop subjet, τ, N2/N3, MiniAOD m_SD, `axisSoftDropMass`, taggers, the eight axes + `recoil` + `truth`), all AK4 PUPPI jets pT > 20 and |eta| < 4.7 (`AK4Jet` already), gen AK8 jets above 120 GeV (all, with `boson*` columns) and gen AK4 jets, the gen boson block (new, compact; see New tooling) instead of the full `GenPart`, event weights.
- **Not stored**: constituents/EEC tables (step 6), packed particles, the step-2 candidate tables. Estimated size: well below the step-2 table size (signal only; measure at 3c).
- **Samples**: ZZto2L2Q, WZto2L2Q (inclusive), ZH_Hto2B/2C/2Glu (powheg minlo ZH), ggZH_Hto2B/2C/2Glu; their normalisation and job sizes follow `samples_ZX_careful_step1.yaml` (which already has them). Background samples are not produced here (open question 3). Production on CRAB under a new tag; one `submit.py --only` call per sample (CRAB caches one config per process).

## New tooling
Each with unit tests, mutation-checked for the nontrivial logic, and documentation in `simulation/NANO.md`:
1. **Gen boson block producer** (`GenHadBosonProducer`, analogue of `GenZllProducer`): last-copy hadronic V/H with decay flavour, daughters, ΔR(qq), the pdgId; handles H -> gg/cc/bb and W/Z -> qq, one boson per event, with the "Z of the Z+X" excluded by flavour; checked on the dev signal files by comparison with `bvana/truth.py` on the stored `GenPart`.
2. **Offline study script** `analysis/jetStudy.py` (+ `tests/test_jetStudy.py`), modelled on `leptonStudy.py`: per-sample JSON (weights from the Runs-tree sums), the variants of the previous section, the failure categories, the resolution tables with bootstrap errors, plots to `notes/ZX_careful_AN/figures/`, tables to `notes/ZX_careful_AN/appendix_jets_*.tex`.
3. **Extension of the variant evaluation** to the b2b selector offline (`jetsetup::selectBackToBack` semantics reimplemented in Python and validated bit-for-bit against the production flags on an unrelaxed dev run, so the offline variants reproduce the in-job selection when set to the in-job cuts).
4. Configuration generator `make_step3_config.py` if the config deviates from step 1 by more than the lepton block and the relaxed jet cuts.

## Analysis and outputs
- Per sample JSON as in step 2 (`notes/ZX_careful_AN/step3_results/*.json.gz`), merged with the production's `sample.json` for normalisation.
- Figures: efficiency and purity vs boson pT, |eta| and ΔR(qq) for the nominal and the main variants; cut-flow bar chart per signal; failure-category stacked histograms; resolution distributions and summary curves for pT, mass, direction and each axis; jet vs Z -> ll comparisons.
- Tables: efficiency per variant per sample (D1, with errors), failure composition per sample and pT bin, resolution summary.
- Closure checks (non-vacuous, with a mutated counterpart that must fail): the offline b2b/veto reproduces the in-job flags on a dev run; the truth match reproduces `bvana/truth.py`; efficiency sums over the failure categories equal the total.

## AN deliverables
- **Main body** (A of `ZX_careful.md`): update the selection overview table and flags, the Jets section (stored jets, thresholds as settled), Event selection: back-to-back (dPhi, asymmetry, extra-jet veto as settled with their motivation), the dilepton text for the settled step-2 selection (currently still `ZX_test` text), samples table if the sample list changes. State every deviation from JME recommendations (extends `jme_review.md`).
- **New appendix** (B): `appendix_jets.tex` (A.6 equivalent), with method, definitions, figures, tables, findings, and a limits paragraph (MiniAOD floor, one era, MC only, step 4's backgrounds).
- Journal: this file plus a `ZX_careful_step3_summary.md` with findings and decisions needed, as for step 2.

## Work packages and checkpoints
- **3a** (this plan): review, answer the open questions, freeze the definitions. Checkpoint.
- **3b**: data audit on existing NANOs and `testdata/central_nano` signal files: verify the `extraJetAlphaMax` state, re-run `vvBosonLocation.py`/`ptResolution.py` as a baseline, measure how much of the study the step-1/jet-free NANOs already support (which variants and pT ranges), prototype the offline selector and validate it against the in-job flags. Outcome: decision whether any production is needed beyond the new one, with the evidence.
- **3c**: tooling (gen boson producer, config, offline selector, tests); dev-data end to end; show size and CPU; request approval before any submission. Checkpoint.
- **3d**: production (after approval), analysis, plots, AN. Checkpoint with a summary and decisions needed before step 4.
Stop and report after each checkpoint, per `ZX_careful.md`.

## 3b audit findings
Read-only audit (2026-11-23) of the `20261119_jetfreefull` ZZto2L2Q NANO (file `nano_1.root`, 826 events; script in the session scratchpad, not kept) and the existing result files.
1. **Extra-jet veto state.** `extraJetAlphaMax: 0.0` (strict: any extra AK4 jet vetoes) in `ZX_careful_step1.yaml`, `ZX_careful_step1_lowpt.yaml` and `ZX_jetfree.yaml` is a deliberate user decision (Q4, JOURNAL 2026-11-20; the AN b2b section says so). The AN overview table (`tab:selsummary`, "disabled, alpha_max = -1") is stale and is corrected in 3d. In the audited production the veto was off: 375 of the 596 back-to-back events have an AK4 jet (pT > 20, |eta| < 2.4, TightLepVeto, dR > 1.2 from the AK8 jet; the 0.4 lepton-overlap exclusion not applied, so an upper count). The step-3 config sets it to -1 (off) so the veto is scanned offline.
2. **Existing NANOs cannot support the study.** RecoJet pT >= 200.2 and GenJet pT >= 151.1 (floors of the old config), and one jet per event only (RecoJet count is 0 or 1; the back-to-back jet), so the turn-on, the jet-selector choices and the b2b/veto scans cannot be reproduced offline. No gen AK4 collection (`GenAK4` has no branches). The step-3 production is needed, as planned.
3. **What is reusable.** Tables and columns in the existing NANO match the planned content: `RecoJet` (128 branches incl. `jetId`, `msoftdrop`, `axisSoftDropMass`, axes, `truth*`), `AK4Jet` (31, pT > 20), `GenJet` (69), `GenPart` (8 branches), the `Selection_*` flags and `<ch>Boson`/`<ch>Leptons`. `bvana/truth.py` works on this `GenPart`.
4. **Baselines** (existing result files, read not rerun; sensitivity baseline = jet pT > 200, |eta| < 2.0, Z pT > 200, weights sign(genWeight)). `vvBosonLocation_20261119_jetfreefull`: the selected jet is the boson in 0.44 (WZ) and 0.75 (ZZ) of the weight, "other hard parton" 0.55 (WZ) and 0.24 (ZZ); both quarks inside the selected boson jet in 0.62 (WZ) and 0.53 (ZZ). `ptResolution_20261119c` (r = (pT_true - pT_reco)/pT_true): VV, 200-300 GeV, jet median -0.035, 68% half-width 0.105; Z(ll) median -0.004, half-width 0.119; the Z estimator is wider than the jet at pT_true > 300 (0.134 vs 0.093 at 300-400). These are the closure targets of 3c; they depend on the old selection (pT(ll) >= 200 and the old b2b), so they are not directly comparable to step-3 efficiencies.
5. **Not done in 3b, moved to 3c:** the offline selector (dphi, asymmetry, extra-jet veto, jet selectors) and its validation against in-job flags. A bit-level validation needs a dev run with the b2b selection disabled (the existing NANOs only contain jets that already passed, so a validation on them would not test the rejections and would be vacuous). The 3c dev run uses the MiniAOD signal test files via the new config.

## 3c status
Done 2026-11-23, awaiting review; nothing submitted.
**Code** (new unless noted):
- `simulation/EventSelection/plugins/GenHadBosonProducer.cc`, test `test/test_genhadboson.cc`; mutation-checked (5 mutations: last-copy requirement, two-parton requirement, boson choice, parton ordering, pdgId range; the two-parton one is caught by a crash of the test binary on the null parton, the others by assertions).
- `simulation/configs/make_step3_config.py` -> `ZX_careful_step3.yaml` (generated from `ZX_careful_step1.yaml`; `--in-job-alpha A` writes the validation variant with the production jet cuts and the in-job back-to-back selection); test `test_step3_config_generator` (4 mutations caught).
- Edits: `analysis.schema.yaml` (`jetCuts.minConstituents` >= 0, optional `output.ak4Jets.jer`, `output.genAK4Jets`, `output.genHadBoson`), `analysisConfig.py` (`minConstituents` < 2 rejected for a collection that has observables; `jer` needs `uncKey ''`), `eventTables_cff.py` (`addGenAK4Jets`, `addGenHadBoson`, AK4 table from the extra-jet-veto jets with `jer`), `eventSelection_cff.py` (the lepton-to-MiniAOD-object match radius is 0.5 when dressing is on; with FSR dressing a 134 GeV muon in a dev DY event no longer matched within 0.1 and the job died), `eecNano_cfg.py`, `NANO.md` 4.13-4.14, tests in `test_analysisConfig.py`.
- `analysis/bvana/b2bselect.py` (offline back-to-back selection, extra-jet veto and blocking jet, semantics of `JetTools.cc`/`BackToBackSelector.cc`), `analysis/tests/test_b2bselect.py` (13 tests; of 17 mutations 15 are caught, the two survivors are `>=` vs `>` on the dR to the selected jet and to a lepton at exactly the cut value, which float arithmetic cannot distinguish), `analysis/validateB2B.py`.
- `simulation/production/make_step3_samples.py` -> `samples_ZX_careful_step3.yaml` (8 signal samples, 5 to 48 files per job; validated by `manifest.load`).
**Config content** (`ZX_careful_step3.yaml`): step-2 final lepton selection through the channel framework, pT(ll) >= 150 GeV, extra-lepton veto off; reco AK8 >= 100 GeV, gen AK8 >= 120 GeV, |eta| < 2.5, no ID or constituent requirement (the ID bits, `nConstituents` and `veto<ch>` flags are stored); back-to-back and extra-jet veto off; no EEC observables; no recoil axis (offline: Z phi + pi, jet eta); AK4 jets with the JER of the veto jets, gen AK4 jets, `GenHadV`, no `GenPart`.
**Deviations from the step-2 final selection** (to review): (1) the lepton pT thresholds 27/33 and 15 GeV apply to the dressed lepton in the channel framework, step 2 applied them to the bare lepton (only matters where an FSR photon moves a lepton across the threshold); (2) the in-job electron impact-parameter cut is applied on the corrected, undressed electron, as step 2 applied it per lepton offline (same quantities, not compared event by event); (3) the lepton selection of the new job was not compared event by event with the step-2 production.
**Validation** (3 dev runs of the same MiniAOD events: relaxed, in-job back-to-back with alpha 0.1, in-job with the veto off; 1000 events of DY PTLL-400to600 and 3000 WZ->2l2q events):
- Offline vs in-job back-to-back (`validateB2B.py`), per level and channel, DY 125/84/136/114 (alpha 0.1) and 193/141/208/199 (veto off) selected events (reco Zmumu/Zee, gen Zmumu/Zee): 0 disagreeing events, the same selected jet in all, and no event absent from the in-job run would be writable in-job. WZ (3 to 10 events per case): also 0. With the wrong alpha (0.3, off) the same script finds 128 and 156 events that the in-job run would not have written, so it discriminates. Two of my own errors were found by it: the in-job selector takes `<ch>Sel` (dilepton selection) as its flag, not the full channel flag (the trigger, vertex and jet veto map are not part of it); and an event absent from the in-job file is not a back-to-back failure.
- `GenHadV` vs `bvana/truth.py` on `GenPart` (WZ 46, ZH->bb 202, ZZ 19 events): same boson found, same pdgId and same boson count in 267 of 267 events; pt equal within the 8-bit `GenPart` precision (max relative difference 0.0019 < 2^-8); the two-parton mass reproduces the boson mass (median ratio 1.000).
**Profile** (xrootd and local, one core): about 22 ms/event on WZ->2l2q (3000 events: 64 s user), 52 ms/event on DY PTLL-400to600; 2.8 MB for 46 written events of WZ (5.6 kB/event, 87 B per input event) and 2.9 kB per written event on DY (all events pass pT(ll) >= 150). Estimated for the 8 signal samples (74.6M events, DAS counts): about 1600 CPU hours, a few GB of output. Resident memory 2.3 GB, as the step-2 production (CRAB asks 3000 MB; 2500 MB guaranteed).
**Known open points**: GloParT scores are run in the job (adds CPU); the pre-existing failure of `analysis/tests/test_leptonStudy.py::test_derived_selections` is in uncommitted earlier work and not touched here.

## Open questions
All resolved at 3a (Decisions 1-6a). 3b and 3c done; next: submission on approval, then 3d.
