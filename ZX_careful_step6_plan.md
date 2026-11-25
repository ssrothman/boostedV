# ZX_careful step 6: production for the EEC studies

Status: DRAFT 2026-11-24; configs and sample list written, tested locally, NOT SUBMITTED (EOS space needs a decision). Parent: `ZX_careful.md` (step 6). Settled selection: `ZX_careful_step4_summary.md`, AN Appendix D.

## Goal
Production runs that only dump tables, so that the EEC observables, selections and particle cuts are evaluated offline: every selection variable, all jet constituents and all particles of the event.

## Content (config `simulation/configs/ZX_careful_step6.yaml`, from `make_step6_config.py`)
Everything of step 4 (floors unchanged: pT(ll) >= 150 GeV at reco or gen, relaxed in-job vetoes; per-jet `dPhi`, `asym`, `alpha` per channel; `VetoMuons`/`VetoElectrons` tables; AK4 jets; MET; pileup and generator weights) plus:
- `RecoJetConstituents`, `GenJetConstituents`: every constituent of the stored AK8 jets (pT >= 100 reco, 120 gen), neutral and charged (step 3/4 had `chargedOnly: true`); PUPPI weight stored and already applied to the momentum. Run with `writeConstituents: true` (cmsRun `writeConstituents=1`).
- `RecoEvtAllJet<ch>Constituents`: all packed PF candidates and lostTracks with |eta| < 2.4, without the channel's selected leptons, with the packed-candidate details (source, fromPV, pvAssociationQuality, dz, dxy and errors, raw and no-lepton PUPPI weights); no PUPPI weighting or PV cut. `GenEvtAllJet<ch>Constituents`: all stable visible gen particles (no neutrinos), without the dressed leptons and their dressing photons. One row set per dilepton channel in the events where that channel's dilepton selection passes.
- In-job EEC observables stay off (`collections: []`); the tables are dumped only.

## Local test (DY PTLL 400-600, 1000 input events, 501 written)
- Output 34.4 kB per written event (3.2 kB in step 4): the all-particle tables are 83% (reco 73%, gen 11%), jet constituents 7%.
- Per channel event with a passing dilepton: about 1200 reco and 500 gen particles.
- Peak memory 1.8 GB (1000 events, the same as step 4; the 2.5 GB CRAB slot holds, but the step-4 ttbar jobs reached 4.7 GB in 4 of 278 jobs). Startup 155 s; then 0.056 s per input event against 0.034 s for the step-4 config (1.65 times the CPU), i.e. about 4.7 h for the 300k-event jobs of step 4.

## Size and jobs (`make_step6_samples.py` -> `samples_ZX_careful_step6.yaml`)
Same 18 samples as step 4 (inclusive DY 50% (510 of 1019 jobs) through the LHE Vpt < 200 filter). Files per job as in step 4, reduced where a job would write more than 0.9 GB (DY PTLL bins, ggZH bb/cc). Expected output of the full samples: 247 GB (DY PTLL bins 154 GB, signals 66 GB, other backgrounds 26 GB, inclusive DY 4 GB at 50%). Free EOS quota after deleting `20261119_jetfreefull` and `analysis_tables` (user, 2026-11-24): 2.00 TB - 1.57 TB = 430 GB.

## Open
1. Samples (user, 2026-11-24): all 18, the inclusive DY at 50%.
2. Memory: the step-4 ttbar jobs exceeded 2.5 GB in 4 of 278 jobs; resubmit with `crab resubmit --maxmemory 5000` as before.
3. Submitted 2026-11-24 as tag `20261124_zxcareful-step6`; commands as in step 4 (`submit.py --only` per sample because CRAB caches one config per process, the inclusive DY at `_lowpt`).

## Log 2026-11-25
- Memory failures: TTto2L2Nu (75 jobs) and ZZto4L (18) hit exit 50660; resubmitted with `crab resubmit --maxmemory 5000`.
- 16 CRAB jobs (DY PTLL 200-400: 4, 400-600: 5, 600: 3; ggZH bb: 2, cc: 2) failed with exit 8001 "excluded daughter ... has no unique match": two packed photons within the match tolerance. Fixed in JetSetup `79e982c` (`matchPacked` takes the nearest, the first of identical entries, each pool entry once); the 14 failing events that were rerun locally pass (the 2 ggZH cc jobs were not).
- Recovery: the 16 jobs' 81 input files rerun on condor, tag `20261125_zxcareful-step6-recover`, manifest `samples_ZX_careful_step6_recover.yaml` (file lists in `recover_step6/`, 1 file per job). Same sample names as the CRAB tag; the final merge must combine the CRAB jobs of `20261124_zxcareful-step6` with these (merge.py takes one tag: not yet solved).
- Inclusive DY: 6 jobs failed with exit 8028 (file open), not yet resubmitted.
