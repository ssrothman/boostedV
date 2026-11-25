# ZX_careful step 4: next steps after the production (handoff, 2026-11-24)

**Update 2026-11-24 (later): Steps A-E are done** (merge, condor, validation, scans, AN Appendix C, `ZX_careful_step4_summary.md`). Nothing further for step 4; step 5 awaits the decisions in the summary. The text below is the original handoff.

Read this first, then `ZX_careful_step4_plan.md` (design and decisions; sections "4.0 audit", "Extra-lepton storage", "Analysis code"). Step-3 results and the settled selection: `ZX_careful_step3_summary.md`, AN Appendix B (`notes/ZX_careful_AN/appendix_jets.tex`). CLAUDE.md rules apply (plan first for large tasks, tests with mutations, conventional commits with `Assisted-by`).

## Contents
- [State](#state)
- [Step A: finish and merge the production](#step-a-finish-and-merge-the-production)
- [Step B: run bkgStudy on condor](#step-b-run-bkgstudy-on-condor)
- [Step C: validate with real signal](#step-c-validate-with-real-signal)
- [Step D: scans, figures, tables](#step-d-scans-figures-tables)
- [Step E: AN, summary, checkpoint](#step-e-an-summary-checkpoint)
- [Traps](#traps)
- [Open points](#open-points)

## State
- Production: 18 CRAB tasks, tag `20261124_zxcareful-step4`, config `simulation/configs/ZX_careful_step4.yaml` (inclusive DY: `_lowpt`, `lheVptMax 200`, first 101 of 1019 jobs = 10%), samples `simulation/production/samples_ZX_careful_step4.yaml`. Submitted 2026-11-24, not yet checked. Log: `simulation/production/work/submit_20261124_zxcareful-step4.log`; per-sample CRAB dirs under `simulation/production/work/20261124_zxcareful-step4/`.
- New in the NANO versus step 3: tables `VetoMuons`, `VetoElectrons` (dressed objects, pT > 5, no ID cut, with ID/isolation/IP columns and `undressedPt`) and the per-jet `dPhi<ch>`, `asym<ch>`, `alpha<ch>` columns of `RecoJet`/`GenJet`.
- Code (all committed): `analysis/bkgStudy.py` (per-event columns), `analysis/bvana/bkgstudy.py` (veto definitions, requirement families, efficiency/rejection/S over sqrt B/greedy), `analysis/bkgScan.py` (scans and summary JSON), `analysis/jetStudyCondor.py --study bkg` (condor driver), tests `analysis/tests/test_bkgstudy.py`, `test_bkgscan.py`, `test_bkgCondor.py` (mutation-checked). Dev file for the no-production development: `~/nobackup/boostedV/testdata/step4_dev/DY400_step4.root` (DY PTLL 400-600, 501 events, step-4 config).
- Validated on the dev file (370 selected jets): stored `dPhi`, `asym`, `alpha` equal an independent recomputation (max diff 5e-7), the extra-lepton counts equal an independent loop. Not validated: `isBoson` (signal truth) on a real signal file, the scan/greedy output on real statistics (smoke-tested on dev DY with a fake signal only).
- EOS quota: about 140 GB free after deleting `20261120_zxcareful-step2v2` and `20261119_jetfree`; estimate for this production 50-95 GB (DY PTLL bins dominate). Check `eos root://cmseos.fnal.gov quota /eos/uscms/store/user/srothman` (logical bytes line) before and after.

## Step A: finish and merge the production
```
cd /uscms_data/d3/srothman/eecdev/CMSSW_15_0_22/src && cmsenv
source /cvmfs/cms.cern.ch/common/crab-setup.sh      # same shell as cmsenv
cd /uscms_data/d3/srothman/boostedV/simulation/production
python3 status.py --tag 20261124_zxcareful-step4 [--resubmit]
python3 merge.py --tag 20261124_zxcareful-step4 NAME ... [--allow-missing]    # or all samples; see README.md
```
- Check quota; resubmit failures; accept jobs that keep failing with `--allow-missing` (weights use the sums of the jobs used, so normalisation stays right) and list the missing jobs in the AN, as step 3 did (`ZX_careful_step3d_plan.md`, input-state table).
- Open one merged NANO per sample and check the tables (`VetoMuons_*`, `VetoElectrons_*`, `RecoJet_dPhiZmumu` ...), `eventsWritten` and the sums against `sample.json` (plan 3d.0 style gate). Report anything unexpected before building on it.
- Accepted losses (user, 2026-11-24): inclusive DY `LHEVpt0to200` jobs 37 and 99 failed permanently (exit 8028, file open error, T1_US_FNAL, 2 retries each); merge with `--allow-missing` and list them in the AN. ttbar: 4 jobs hit exit 50660 and were resubmitted with `--maxmemory 5000`, all finished.
- Memory trap seen earlier: estimated 1.7 GB per CRAB job against a 2.5 GB slot; resubmit with more memory if jobs die.

## Step B: run bkgStudy on condor
```
cd /uscms_data/d3/srothman/boostedV/analysis
python3 jetStudyCondor.py submit -n step4 --tag 20261124_zxcareful-step4 --study bkg --files-per-job 10 [--dryrun]
python3 jetStudyCondor.py status work/step4
python3 jetStudyCondor.py resubmit work/step4 [--memory MB]
python3 jetStudyCondor.py collect work/step4 [--allow-missing]       # writes work/step4_results/<sample>_cols.npz, _meta.json, _sample.json
```
Needs a valid grid proxy (`voms-proxy-init -voms cms -valid 192:00`). Per-file cost of `bkgStudy.py` is small, but the veto-count loop is 50 definitions x 2 flavours per chunk; time one file locally first (`python3 bkgStudy.py --sample X --out /tmp/x FILE`). `bkgStudy.py` keeps only events with a selected settled jet (variant `cf4_clean`), so memory is dominated by the chunk (`--step 20000`).

## Step C: validate with real signal
1. `isBoson` on a signal sample: fraction of selected events with the boson jet should match the step-3 purity of the settled selection (Appendix B, `tab:jetsettledeff`: SB1/S1 per pT bin) within the difference of the pT(ll) >= 150 floor and the step-3 production; investigate if not.
2. Weights: sum of `w x xsec x lumi / genEventSumw` over a signal sample's selected events versus the step-3 `analysis/work/step3_results/<sample>_counts.npz` S1 numbers (same selection, same samples): should agree to the statistical error. Same check for one background (DY PTLL 400-600) against an independent count.
3. Stored `alpha` equals offline alpha on a signal file too (`analysis/validateB2B.py` has the offline implementation; the dev-file check script pattern is in the plan, "Analysis code").

## Step D: scans, figures, tables
```
python3 bkgScan.py --results work/step4_results --out work/step4_results/summary_both.json [--channel Zmumu|Zee] [--lumi 300000]
```
Output: `baseline` yields per group and band, `scans` (every requirement point, efficiencies per group, S over sqrt B), `rejection` (background efficiency at signal efficiency 0.5/0.7/0.9 per family), `greedy` (best sequence). Run for `both`, `Zmumu`, `Zee`.
Then write `notes/ZX_careful_AN/make_step4_results.py` in the style of `make_step3_results.py` / `make_step2_results.py`: figures with at most 4 curves (background rejection vs signal efficiency per family; efficiency vs threshold for signal and the main backgrounds; S over sqrt B vs threshold per pT(ll) band; extra-lepton veto grid as pT-threshold x ID-level heat map of background efficiency at fixed signal efficiency), tables (per-process cut flow, family scan, greedy sequence). Use the `dataviz` skill for any figure code.

## Step E: AN, summary, checkpoint
- AN: update the selection overview table in the main body (extra-lepton veto, alpha, dphi, asymmetry, MET entries), add Appendix C `appendix_bkg.tex` (method, definitions, figures, tables, findings, limits: MC only, one era, 10% of inclusive DY, tails of DY/ttbar statistics, no systematic, signal = boson-jet events only, requirement list is not exhaustive). Compile with the existing AN build (`notes/ZX_careful_AN`, check `ZX_careful_AN.pdf` builds).
- `ZX_careful_step4_summary.md`: findings and the decisions needed for step 5 (settled event selection), like `ZX_careful_step3_summary.md`; add a journal entry (`simulation/JOURNAL.md` style) and update `TODO.md` if items close.
- Checkpoint: stop and report to the user with the summary; do not start step 5.

## Traps
- CRAB caches one CMSSW config per Python process: submit samples with different configs in separate `submit.py --only` calls (already done for this tag; relevant for resubmissions of the inclusive DY).
- `status.py` needs `cmsenv` then `crab-setup.sh` in the same shell, otherwise `ModuleNotFoundError: past`.
- Module labels of NANO tables must end in "Table" (else the output keep rule drops them).
- `scram b` fully (not just a package) after C++ edits, or `PluginNotFound`.
- EOS: use xrootd only (`xrdfs`, `eos root://cmseos.fnal.gov ...`), never the FUSE mount. `eos ... rm -r` deleted the old productions; do not delete anything without the user's say-so.
- Stale `__pycache__` can run a mutant: use `PYTHONDONTWRITEBYTECODE=1 python3 -B -m pytest -p no:cacheprovider` for mutation tests. Python env for the analysis: `source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh` (no `python3 -I`).
- The pytest output carries `DartMeasurement` noise; the summary line is the last `N passed/failed`.

## Open points
1. Luminosity (user, 2026-11-24): estimates are quoted at 300 fb^-1 (`bkgScan.py --lumi` default 300000 pb^-1). State in the AN that this is a projection, not the Summer22EE luminosity, and that S/sqrt(B) scales with sqrt(lumi) while the MC statistical errors do not.
2. The extension columns of `VetoMuons`/`VetoElectrons` (IDs, isolation, IP) come from the nearest same-charge bare object within the dressing radius, as for `<ch>Leptons`; a near-collinear same-charge pair could swap. Count such events in the validation (Step C) if the stored IDs look odd.
3. Electron veto levels are cut-based veto/loose/medium/tight (includes isolation); no MVA IDs or photon-conversion veto are scanned. MiniAOD `miniIsoId` is stored for muons but not in the grid (levels use PF isolation); add if the veto scan shows muon isolation matters.
4. Not studied here: b-tag veto, pT(jet)/pT(ll), dR(jet, recoil) (user chose the other requirements); the MET used is `PuppiMET` as stored (Type-1 per the config), not re-derived.
5. Resubmitting the 4 missing step-3 jobs was never decided; irrelevant unless step 5 needs the step-3 numbers again.
