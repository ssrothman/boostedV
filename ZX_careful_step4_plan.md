# ZX_careful step 4: background rejection by simple kinematic requirements

Status: DRAFT 2026-11-24, awaiting approval; nothing implemented. Parent: `ZX_careful.md` (step 4 of 6). Inputs: `ZX_careful_step3_summary.md` (settled jet selection), `ZX_careful_step2_summary.md` (settled lepton selection).

## Contents
- [Goal and scope](#goal-and-scope)
- [Decisions so far](#decisions-so-far)
- [Starting point](#starting-point)
- [Variables to test](#variables-to-test)
- [Figure of merit](#figure-of-merit)
- [Production design](#production-design)
- [Analysis and outputs](#analysis-and-outputs)
- [Work packages and checkpoints](#work-packages-and-checkpoints)
- [Open questions](#open-questions)

## Goal and scope
With the settled step-2 leptons and the settled step-3 jet (leading TightLepVeto AK8, pT > 200, |eta| < 2.4, cleaning 0.8, no dphi/asymmetry/alpha/mass cut), measure the selection efficiency of every signal and background process as a function of simple requirements, and say which ones reject background at acceptable signal cost. No ML taggers. Output: per-requirement efficiencies, rejection at fixed signal efficiency, and S/sqrt(B); the settled event selection is step 5.

## Decisions so far
1. Samples (user, 2026-11-24): all signal and all backgrounds. Signal: ZZ and WZ -> 2l2q, ZH and ggZH with H -> bb, cc, gg. Backgrounds: DY (inclusive LHE Vpt < 200 plus PTLL-binned), ZZ -> 4l, WZ -> 3l nu, WW -> 2l2nu, ttbar, single top. Summer22EE MC only.
2. Figure of merit (user): background efficiency at fixed signal efficiency, plus S/sqrt(B).
3. Requirements to test (user): extra-lepton veto, extra-jet alpha, back-to-back dphi, asymmetry, pT(ll) threshold and Z-mass window width, MET and MET significance.
4. Signal for S/sqrt(B) is the event with the matched boson jet selected (step-3 truth match), not any selected event.
5. Not tested: b-tag veto, pT(jet)/pT(ll) and dR(jet, recoil) (not chosen; can be added later without a new production if the quantities are stored).

## Starting point
- The step-3 NANO files lack `dPhi<ch>`, `asym<ch>`, `alpha<ch>` (added after the production), so signal and backgrounds need a new production with `storeVariables: true` (`ZX_careful_step3.yaml` already regenerated).
- The step-3 production wrote the extra-lepton veto and extra-jet veto as relaxed; the veto lepton collections (`vetoMuons`, `vetoElectrons`) exist in the config.

## Variables to test
| Requirement | How it is stored / applied | Notes |
|---|---|---|
| Extra-lepton veto | count of veto leptons not in the Z pair, per event | to audit in 4.0: is a count stored or only a flag? thresholds (10 GeV loose) as in the config |
| Extra-jet alpha | `alpha<ch>` per jet, scanned offline | alpha = leading extra AK4 pT / ptll |
| dphi(jet, Z) | `dPhi<ch>` | scan |
| Asymmetry | `asym<ch>` | scan |
| pT(ll) threshold | stored (floor 150) | scan 150..400 |
| Z-mass window | stored dilepton mass | scan +-10, 15, 20, 30 GeV (step 2 settled 20) |
| MET, MET significance | stored PuppiMET (Type-1 per config) | MET significance availability to audit in 4.0 |

## Figure of merit
- Per process: sequential and exclusive cut flow with weighted errors.
- Rejection: background efficiency at signal efficiency 50, 70, 90 percent for each single requirement and for pairs, in pT(ll) bands (200-300, 300-400, >400).
- S/sqrt(B): signal and total background yields, normalised to lumi, per pT(ll) band, for the best requirement set; MC statistical errors, no systematic.
- Caveat to state in the AN: tails of high-pT-binned DY and low-statistics ttbar/single top in the tight region.

## Production design
Same config as step 3 (`ZX_careful_step3.yaml`), new sample list `samples_ZX_careful_step4.yaml` with `make_step4_samples.py` (modelled on `make_step3_samples.py`) covering the signal and the background list above; the background lepton/jet content must be checked for stored size (ttbar and DY are large). Floors unchanged. Not submitted without approval.

## Analysis and outputs
- `analysis/bkgStudy.py` modelled on `jetStudy.py`: reads the stored columns, applies the requirement scans vectorised, writes weighted count arrays per sample, requirement and pT(ll) band.
- Pure functions in `analysis/bvana/` with tests only for non-trivial logic (requirement application, rejection at fixed signal efficiency, S/sqrt(B) bookkeeping); each test with a mutation that fails.
- AN: main-body selection overview updated; new Appendix C `appendix_bkg.tex` with method, cut-flow tables per process, rejection curves, S/sqrt(B), findings, limits.

## Work packages and checkpoints
- **4.0 Audit**: confirm the stored columns above (extra-lepton counts, MET significance, dilepton mass, AK4 extra jets) in the step-3 NANO format and `NANO.md`; report gaps and how to fill them.
- **4.1 Production config + samples**: closes gaps from 4.0; local test on a few hundred events per sample type. Checkpoint: stop before submitting.
- **4.2 Production** (after approval).
- **4.3 Analysis code and tests**.
- **4.4 Run, figures, tables**.
- **4.5 AN and summary** `ZX_careful_step4_summary.md` with findings and decisions for step 5. Checkpoint: stop and report.

## 4.0 audit findings (2026-11-24)
- Step-3 NANO (`ZZto2L2Q_powheg`, one file): stored `MET`, `PuppiMET` (with `significance`, covariances), `AK4Jet` (extra-jet veto jets), `<ch>Boson`, `<ch>Leptons` (the selected pair only), `RecoJet`/`GenJet`, `HLT`, `PV`, `Pileup`, `Generator`. No collection of leptons other than the selected pair.
- The extra-lepton veto in the main pipeline is a job-level yes/no filter (`channels.<ch>.vetoes`: any candidate of a `vetoes` collection not within dR 0.01 of the selected pair fails the event), set to `[]` in step 3. Thresholds and IDs are therefore fixed in the config, and scanning them offline is impossible with the current output.
- The step-2 `LeptonStudyProducer` (`storeAll` sources, `objectCut` per variant, ID/isolation/IP columns, generator match) is separate from the main eecNano pipeline and is not wired into the step-3 config.
- Missing stored quantities for the other requirements: none (MET significance, dilepton mass and pT(ll), Delta phi/asymmetry/alpha in the new code).
- POG recommendation for an analysis extra-lepton veto: none found in the local MUO and EGM wiki mirrors (they define IDs, working points and scale factors, not vetoes). The plan therefore scans around the existing `vetoMuons` / `vetoElectrons` definition (muon loose ID + loose PF iso, pT > 10; electron cut-based veto ID, pT > 10, ECAL gap excluded), using the POG IDs as the grid axes.

## Decisions (2026-11-24, after the first review)
1. DY: all PTLL bins plus the inclusive sample for LHE Vpt < 200 (as in step 2).
2. Leptons: the settled step-2 selection for all samples, including ttbar and single top.
3. Both channels separately and merged.
4. Same pileup and trigger weights as step 3.
5. The extra-lepton veto selection (thresholds, IDs, isolation, IP) is to be explored; use POG recommendations where they exist (none found for the veto itself, see above).

## Extra-lepton storage (decided 2026-11-24, user proposal)
- No new producer: the existing `objects` collections `vetoMuons` and `vetoElectrons` are widened to pT > 5 GeV plus acceptance (no ID, no isolation, no IP) and written as tables `VetoMuons`, `VetoElectrons` by a new optional `selection.reco.storedObjects` key (`_storedObjects` in `eventSelection_cff.py`). Columns: kinematics, charge, pdgId, and the existing `objectTables` columns (muon IDs, `pfRelIso04`, `tkRelIso`, `miniIsoId` (new), `dxy`, `dz`; electron `cutBased`, MVA IDs, `pfRelIso03`, `dxy`, `dz`, `scEta`).
- No channel lists them in `vetoes`, so they never filter events; the veto is applied offline by removing the rows within dR 0.01 of the selected pair (`<ch>Leptons`), exactly as `DileptonSelector` does, and applying any ID/pT/isolation cut. The tables hold the final dressed collections (the ones a `vetoes` entry would see), so pair and veto candidates carry the same dressing; the bare-lepton dR to the pair reaches 0.109 (muons), which is why the bare collection cannot be used with that radius.
- Config: `simulation/configs/make_step4_config.py` writes `ZX_careful_step4.yaml` from the step-3 config.
- Check (local, DY PTLL 400-600, 501 written events): VetoMuons (821) and VetoElectrons (696) counts and values (MiniAOD pT, supercluster eta) equal an independent FWLite selection of `slimmedMuons`/`slimmedElectrons`, 0 mismatching events. Config validation test: unknown name and duplicate names are rejected (fails without the check).

## Production files (written 2026-11-24, not submitted)
`simulation/configs/ZX_careful_step4.yaml` and `_lowpt.yaml` (inclusive DY, `selection.lheVptMax: 200`) from `make_step4_config.py`; `simulation/production/samples_ZX_careful_step4.yaml` from `make_step4_samples.py`: the 18 samples of the step-2 list (signal, DY inclusive + PTLL bins, ZZ->4l, WZ->3lnu, WW, ttbar, tW, tbarW) with the step-2 job sizes and the inclusive DY limited to 101 jobs (about 10%, as in step 2).

## Analysis code (4.3, written 2026-11-24)
- `analysis/bkgStudy.py` (I/O; reuses the step-3 jet selection through `jetStudy.py` and `bvana/jetstudy.py`) writes per-event columns of the events with a settled jet (variant `cf4_clean`): weight, channel, pT(ll), m(ll), jet pT/eta/mSD, the stored `dPhi`, `asym`, `alpha`, PuppiMET pT and significance, `isBoson` (signal truth), and 50 extra-lepton counts `nx_pt<thr>_L<level>_ip<0/1>` (pT thresholds 5, 7, 10, 15, 20; levels 0 none, 1-4 loose to tight, muon levels 2-4 with loose PF isolation; IP cut off/on). Scans and figures of merit are made from the columns (4.4).
- `analysis/bvana/bkgstudy.py`: veto definitions and counting (pair removed by dR < 0.01, as `DileptonSelector`). `tests/test_bkgstudy.py`: 5 tests, 5 of 5 mutants fail.
- Check on the dev DY PTLL 400-600 file (501 events, 370 selected jets): stored `dPhi`, `asym`, `alpha` of the chosen jet equal an independent loop recomputation (max |diff| 5e-7, 6e-8, 1e-7; this is the first test of the stored `alpha` on a real file), and `nx_pt10_L2_ip0` equals an independent per-event count in all 370. Dev file: `~/nobackup/boostedV/testdata/step4_dev/DY400_step4.root`.

## Open questions
1. Inclusive DY at 10% of the files (step-2 choice) or all of it? The LHE Vpt < 200 filter keeps the output small but the CPU cost is for every event.
2. The offline veto grid (pT thresholds 5/7/10/15/20, muon loose/medium/tight and isolation, electron cutBased veto/loose/medium, dxy/dz).
