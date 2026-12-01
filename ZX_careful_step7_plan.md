# ZX_careful step 7: E2C of jet constituents, opposite hemisphere and whole event

Status: parts A, B and C done (2026-11-27; see the logs); the reference is step 6b, plots in `plots/step7_step6b/` (`analysis/plotting/e2cPlots.py`, `humpPlots.py`). Renamed since: `jetStudy.py` is `analysis/studies/jetSelectionStudy.py`, `jetStudyCondor.py` is `analysis/condor.py study`. Inputs: step-6b merged NANO (tag `20261126_zxcareful-step6b`), settled selection AN appendix D (`notes/ZX_careful_AN/appendix_selection.tex`).

## Contents
- [Variants and decisions](#variants-and-decisions)
- [State (2026-11-26, before part A)](#state-2026-11-26-before-part-a)
- [A. Histograms in bvana](#a-histograms-in-bvana)
- [B. Z-lepton exclusion fix and reprocessing](#b-z-lepton-exclusion-fix-and-reprocessing)
- [Order](#order)
- [Questions (answered)](#questions-answered-b1-b4-done-as-above)

## Variants and decisions
Six particle sets: AK8 jet constituents (`RecoJetConstituents`, PUPPI-weighted in production), opposite hemisphere (`RecoEvtAllJet<ch>Constituents`, |dphi(particle, Z)| > pi/2) and whole event (same table), each charged only and charged + neutral. E2C weight pT_i pT_j / pT(jet)^2, x = pT(jet) dR, inclusive and in pT(jet) bins 200-300-400-600-inf.
Decisions (user, 2026-11-26): reco, all 18 samples; event particles PUPPI-weighted (`puppiWeightRaw`); selection exactly the settled step-5 selection (appendix D: `Selection_<ch>`, Zmumu first, settled jet `cf4_clean`, pT(ll) >= 150, extra-lepton veto pT > 10 with IP cuts, muon loose ID + loose PF isolation, electron cut-based veto ID); histogramming in bvana (part A); Z leptons: fix the production and reprocess to `/store/group/lpcpfnano/srothman/`, meanwhile the offline removal (part B).

## State (2026-11-26, before part A)
- `analysis/e2cStudy.py` (+ `e2cPlots.py`, `jetStudyCondor.py --study e2c`): the six sets with the settled selection, offline Z-lepton removal; condor closes on a local run to 4e-15. Full step-6 run submitted 2026-11-26 (`analysis/work/step7_e2c`, 351 jobs). Kept until part A reproduces it, then removed.
- Z leptons are in the step-6 event tables. Cause: with reco dressing (since step 2b) the selected leptons are `DressedLeptonProducer` outputs, `reco::LeafCandidate` copies without `sourceCandidatePtrs`; `EventEECJetProducer` (`excludeBy sourceCandidates`) then excludes nothing, silently. The FSR photon (`LeptonFSRProducer`, a `pat::GenericParticle` copy of the packed candidate) is never excluded either. Gen side (`excludeBy daughters`) is correct.
- Offline removal (nearest same-flavour candidate within dR 0.02 of each lepton, plus photons with pT > 2, dR < 0.4, dR/pT^2 < 0.05): 98.3% of leptons matched on 8 files per sample. Unmatched: muons whose dressed direction is shifted by a hard FSR photon (candidate at dR 0.02-0.1), and electrons that are not PF electrons (PF footprint is a charged hadron or photon, sometimes in lostTracks, or nothing nearby). The photon cut is an approximation of the production's FSR choice (at most one photon per lepton, lowest dR/ET^2, isolation). Not exact by construction; the stored tables lack the information.

## A. Histograms in bvana
bvana (run.py, regions, YAML histograms, condor) has the E2C machinery (`ceec`: jet/event sources, `charged`, `puppiWeighted`, `hemisphere`) but only as per-jet table rows. Missing pieces, each a small module change with unit tests (mutation-checked):
1. **Correlator histograms**: top-level `ceec: {name: spec}` and histogram granularity `ceec:<name>`, filling each fine dR bin of a jet's row at its bin centre (`ceec.dR`, combinable with jet/event expressions such as `ceec.dR * jets.pt`), weight = event weight x row value. Same Sum w^2 as e2cStudy.
2. **Settled jet choice**: region key `jetChoice: <jetstudy variant>` (e.g. `cf4_clean`): keeps only the jet chosen by `bvana/jetstudy.selectVariant` (the step-3/4 code, including the leading-empty-jet rule) and drops events without one; adds the jet fields `isBoson` (selected jet is the generator-boson jet, `GenHadV` match of the variant) for signal truth.
3. **Extra-lepton veto**: region key `extraLeptonVeto: {ptMin, muonLevel, electronLevel, ip}` using `bvana/bkgstudy.countExtra` on `VetoMuons`/`VetoElectrons`.
4. **Z-lepton removal** (until part B): ceec select key `removeZLeptons: true` (the offline rule above), event source only; must be off on reprocessed NANO (it would remove a real particle).
5. Channel priority needs no code: the Zee region gets the cut `not event.Selection.Zmumu` (to verify that the expression language reaches it).
6. Config `analysis/configs/ZX_careful_step7.yaml` (regions ZmumuReco/ZeeReco, the six ceec specs, histograms: x = pT dR log 60 bins 1-1000 and dR fine, axes jet pT bins and `isBoson`); plots: `e2cPlots.py` rewritten to read the coffea output (or `plot.py` where it suffices).
Validation: on 8 files of each of 4 samples (DY 400-600, ZH bb, TT, WZ 2l2q) the bvana histograms equal e2cStudy's to 1e-6 relative; the selected-jet counts equal step 4's baseline counting (same code path). Then full run on condor, `e2cStudy.py` removed.

## B. Z-lepton exclusion fix and reprocessing
1. `DressedLeptonProducer`: output keeps the link to the undressed lepton, e.g. `reco::CompositePtrCandidate` with the dressed p4 and daughters [undressed lepton, FSR photon if any] (or `edm::Ptr` side products); consumers read `View<reco::Candidate>` and keep working (to check: `CandPtrSelector`, `DileptonSelector`, the lepton and veto tables, jet cleaning).
2. `EventEECJetProducer` (`excludeBy sourceCandidates`): follow daughters and `sourceCandidatePtrs` recursively until they point into the inputs (muon: its packed PF candidate; electron: its PF footprint plus the closest CTF track, as now); the FSR photon (a copy of a packed candidate, no pointer) matched bit-exactly by pt/eta/phi in `packedPFCandidates`. An excluded lepton with no excluded candidate is an error in the job log and a counter column (`nExcluded` per channel, per lepton) in the event table, not an exception (non-PF muons exist).
3. Tests: C++ unit tests of the recursion and the photon match; cmsRun on the dev MiniAOD: no candidate of the table within dR 1e-3 of a selected muon, the FSR photon absent, the excluded counts as expected; the step-6 vs new event tables differ only by the excluded candidates.
4. Reprocess the 18 samples with the step-6 config, new tag (e.g. `20261127_zxcareful-step6b`), output base `/store/group/lpcpfnano/srothman/boostedV` (check `crab checkwrite` first; ~250 GB, the group quota has room), `--maxmemory 5000` for ttbar from the start, recovery of failures as in step 6. The current step-6 outputs stay until the new ones are validated (deletion only on your say-so).
5. Then part A's histograms rerun on the new tag with `removeZLeptons` off.

## Log
- 2026-11-26 B1-B3 done (EECDataFormats `be40f1c`, EventSelection `e29629f`, JetSetup `f4bbc25`). Validation on the 1000 dev DY PTLL 400-600 events (`JetSetup/test/validation/checkLeptonExclusion.py`, MiniAOD truth): 810 leptons, all their PF candidates excluded, each of the 37 dressed leptons loses exactly its FSR photon, 29 electron CTF-track candidates, nothing else; mutations (no recursion = the old behaviour, 259 kept; no photon match, 11 failures) are caught. Old vs new on 300 events: 1203 branches identical, only the `RecoEvtAllJet<ch>` tables change (new subset of old, 2.1 / 2.4 candidates removed per event).
- B4: manifest `samples_ZX_careful_step6b.yaml` (step-6 manifest, output base `/store/group/lpcpfnano/srothman/boostedV`; schema now allows group areas; `crab checkwrite` OK).

- 2026-11-26 Part A1-A6 done: `bvana/settledjet.py` (helpers moved from jetStudy.py, outputs unchanged), region `jetChoice`/`extraLeptonVeto`, `ceec:` histograms, `removeZLeptons`, config `analysis/configs/ZX_careful_step7.yaml`, `e2cPlots.py` on the coffea output (log and linear x). Tests `analysis/tests/test_step7bvana.py` (8; mutations caught: regular jet index, arithmetic bin centre, electron veto level, FSR photons, farthest lepton, isBoson lost); full suite 171 OK. bvana vs e2cStudy on one ZH bb and one DY 400-600 file: agree to < 1e-5, the residual is `genWeight` (compressed) vs `Generator_weight`, up to 5.6e-6. Full step-6 run on condor (`analysis/work/step7_bvana`).
- e2cStudy full step-6 run (`analysis/work/step7_results`, plots `step7/plots_full`): yields at 300/fb signal 4.66k, DY 915k, other 27k; per sample 0.97-1.005 of the step-4 counts with `nx_pt10_L2_ip1` (the difference is the electron veto WP).

- 2026-11-26 bvana full step-6 run (`analysis/work/step7_bvana`, `step7/step6_bvana.coffea`, plots `step7/plots_bvana_step6`) equals e2cStudy per sample (jets and all six E2C totals) to < 2e-5 (genWeight compression); e2cStudy.py and `jetStudyCondor.py --study e2c` removed. Veto objects: bkgStudy.py (step 4) and e2cStudy pad at 20 silently; bvana counts all (fix 686c398); step 4 had 17 such events of 4.08M. Plots: stacked processes with S/B pad added (`e2c_stack*`). Linear-x comb (fine dR bins wider than the 5 GeV x bins) removed with 1200 fine dR bins (config). DY large-angle hump: Zmumu = Zee to 1-2% (not leptons); whole-event part peaks at dR ~ pi in every pT bin (jet vs the hadronic activity on the Z side), hemisphere at dR 2.0-2.7; jets / UE / pileup split not done (asked the user).
- 2026-11-27 B4 done: tag 20261126_zxcareful-step6b, 18 samples merged (inclusive DY 509/513: 90, 147, 447 exit 8028, 174 killed after a stuck transfer, user OK). Production check: no same-flavour candidate within 1e-3 of a selected lepton (step 6: 96%). lostTracks never carry a PUPPI weight (PATLostTracks never calls setPuppiWeight), so PUPPI-weighted sets never contained them; bvana now drops them by default (e191477). A on step 6b (`plots/step7_step6b/bvana/step6b_bvana.coffea`, plots `plots/step7_step6b/bvana`, bc6538e, no removeZLeptons). Same events, same code, step 6 + offline removal vs step 6b (ZH bb, DY 400-600, 2 files each): jets, jet and hemisphere sets identical; whole event lower in 6b, charged 0.975-0.992, all 0.985-0.998, growing with x (to 5-8% in the top bins), because the offline removal missed FSR-shifted muons (dR 0.02-0.4) and non-PF electrons (charged-hadron footprint): 0.4-0.9% of the event PUPPI pT. Step 6b is the reference. (The step-6 condor output also predates the 1200 fine dR bins, so bin-by-bin comparisons with it show binning noise.)

- 2026-12-01 The local merge registry (`simulation/production/work/<tag>/*/merged/`) had been deleted in a cleanup; step 6b's was rebuilt from the EOS job outputs (`merge.merge`, all complete jobs) and staged to `<outDir>/merged/` on EOS. genEventSumw equals step 6's for the 17 complete samples; inclusive DY 509 jobs (as merged before); `missing` lists only the 1 incomplete job, not the 3 never written.

## C. DY large-angle hump: jets / UE / pileup
E2C is bilinear, so with the event particles split into disjoint classes the E2C is the sum of class-pair terms: E(A+B) = E(A) + E(B) + 2 X(A,B), where X is the cross term. Every term comes from `projectedENC` on subsets. Classes:
- **J:** in the selected AK8 jet (`srcIdx` match to `RecoJetConstituents`, exact).
- **O:** in another jet. The AK4 jets carry no constituent links, so membership is geometric (dR < 0.4 to an `AK4Jet` axis with pT > 30, not overlapping J).
- **U:** the rest (UE plus residual pileup).

Pileup cannot be tagged per particle at reco level: charged non-PV candidates already have PUPPI weight about 0, and neutrals have no vertex. It is measured statistically instead:
- in bins of `PV_npvsGood`;
- from the generator event tables (`GenEvtAllJet<ch>Constituents`, no pileup) with the same J/O/U split (gen AK8 / `GenAK4Jet`), reco minus gen giving pileup plus detector effects.
- Implementation: a standalone DY-only script on step-6b (or step 6 with the offline removal), not bvana, unless the split becomes part of the analysis.

## Log C
- 2026-11-27 C done on step 6 (offline Z-lepton removal), all 4 DY samples, 300/fb (`step7/step6_hump.coffea`, plots `step7/plots_hump_step6`, `analysis/plotting/humpPlots.py`; bvana `classes` 713dada, tests mutation-checked, closure of the six terms to the full E2C 5e-11). Choices (user): O by dR < 0.4 to AK4 axes; pileup from gen vs reco and nPV. Whole event, dR > 0.8, per jet: total 1.25; jet-rest 46%, jet-other jets 31%, other jets-rest 10%, rest-rest 9%, other jets-other jets 4%, jet-jet 1%; peak at dR 3.12 in every pT bin. Hemisphere: total 0.49, jet-rest 48%, jet-other jets 38%, peak dR ~1.5-2.2. nPV: every term flat within ~3% from 0-20 to 45+ (pileup after PUPPI negligible). Gen (no pileup) has the same composition and 1.26x the reco total (reco/gen ~0.7-0.85 at large dR for every term, including rest-rest).
- 2026-11-27 C rerun on step 6b (`plots/step7_step6b/hump/step6b_hump.coffea`, plots `plots/step7_step6b/hump`, config ae1ad54): reco whole event dR > 0.8 total 1.234 (step 6: 1.252), same composition to 1 point; hemisphere and gen unchanged (0.494, 1.581, 0.659). The hump conclusion stands.

## Order
A1-A5 with tests, validation against e2cStudy on the step-6 files, full condor run (plots in jet pT bins); in parallel B1-B3, then B4 after your approval of the tested fix; A on the new tag last.

## Questions (answered: B1-B4 done as above)
1. B1: is changing the dressed-lepton type (`CompositePtrCandidate`) acceptable, or should the dressed leptons stay `LeafCandidate` with the pointers in a side product?
2. B4: anything else to change in the reprocessing (it reruns everything), or the step-6 config as is?
