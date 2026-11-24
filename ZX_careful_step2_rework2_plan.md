# Step 2 rework 2 (from step-2-human-review-2.md)

Status: started 2026-11-22. Decisions of the user (2026-11-22): show both muon candidates (loose + mini-isolation + dxy/dz, and high-pT + mini-isolation) and decide after;
study reco dressing with none / PF-photon cone (0.1 and 0.3) / POG FSR recovery; new production for Drell-Yan only, with a per-lepton table.
Nominal choices of the review: trigger sets as proposed; thresholds 27/15 (muons), 33/15 (electrons); window mZ +- 20 GeV; electron medium ID; pair = closest to mZ,
opposite charge, no deltaR requirement, impact-parameter cut. Parent plans: `ZX_careful_step2_plan.md`, `ZX_careful_step2_rework_plan.md`.

## Contents
1. Offline items on the first production (`20261120_zxcareful-step2v2`)
2. New production (`20261122_zxcareful-step2b2`, Drell-Yan only)
3. Answers found while reviewing
4. Limits of what the two productions can show
5. Order of work

## 1. Offline items on the first production (analysis/leptonStudy.py, no new events)
- Error bars: binomial (weighted) on efficiencies, Poisson (sum of squared weights) on yields, bootstrap on resolution widths and medians.
- Reco-level acceptance now 27/15 GeV (muons) and 35/15 GeV (electrons: the production's electron threshold; 33 GeV needs the new production), |eta|, ECAL gap, window mZ +- 20 GeV;
  the reco pair must pass the same thresholds and window (`nominal` flag) for the efficiency and fake yields of the reco family (`trueReco`, `wrongReco`, `notLeptonReco`).
- Fake yield split into pairs of genuine prompt leptons that are not the Z pair (`wrong`) and pairs with at least one non-prompt lepton (`notLepton`).
- Derived selections evaluated on the stored pairs (pair-level cut after the pair choice): |dxy| < 0.2 and |dz| < 0.5 on loose, medium, loose + mini-isolation, high-pT + mini-isolation;
  PF isolation (cone 0.4, deltaBeta) below 0.25 / 0.15 with and without the partner lepton's neighbourhood (stored `leadIso`, `leadIsoNoPartner`) on loose + dxy/dz and high-pT;
  mass-window scan (+-10, 15, 20, 25, 30 GeV) at the nominal thresholds on the three baselines.
- Trigger efficiency against the leading dressed lepton pT in fine bins (1 GeV from 20 to 45 GeV), DY, nominal pair acceptance except the leading threshold.
- Figures: scheme and reference-level resolution figures separate (<= 4 curves each).

## 2. New production
- C++ (`EventSelection`, commit b056105): per-source `storeAll` (a row for every candidate, with ID, isolation, dxy/dz, generator match) and `dressedSrc` (pair four-vector from dressed leptons;
  thresholds, deltaR, ID, isolation on the bare lepton; rows carry `dressPt/Eta/Phi/Mass`); `DressedLeptonProducer matchByIndex`.
  Unit tests: `testSRothmanEventSelectionLeptonStudy` (storeAll, dressed pair mass/pt, bare thresholds, alignment error); mutations of the pair sum, the thresholds, storeAll and the dress column all fail the tests.
- Config (`make_step2_config.py --set=nominal`, `ZX_careful_step2b.yaml`): 40 variants. Muon nominal A (loose + MiniIsoLoose + dxy/dz) and B (high-pT + MiniIsoLoose), 27/15, window mZ +- 20, closest to mZ; sources hybrid (corrected), tune-P, hybrid
  uncorrected, and dressing none / cone 0.1 / cone 0.3 / FSR; ID scan at 27/15; electron medium 33/15 with sources smeared, raw, dressings, ID scan (veto ... MVA); pair choice, same-sign, pair pT > 100, deltaR > 0.1 around A and the electron medium.
  Per-lepton variables added: mini/PF/tracker isolation flags, electron dxy, dz, PF isolation, MVA decisions.
- Samples: DY inclusive (LHE Vpt < 200, first 101 jobs), PTLL 200-400, 400-600, 600+ (`samples_ZX_careful_step2b.yaml`). About 170 jobs; the 3100 CPU-hours of the first production were for all 18 samples, this is about 400.
- Local test: `cmsRun` on the 1000-event MiniAOD test file; the dressed sources shift the muon pair-mass median 90.75 -> 91.05 (cone 0.1), 91.40 (cone 0.3), 90.87 (FSR).
- Output is about 4 kB per written event (every candidate stored).

## 3. Answers found while reviewing (details in the AN and in step-2-human-review-2.md)
- The high-pT muon ID already contains |dxy| < 0.2, |dz| < 0.5 (MUO wiki), so the dxy/dz cut cannot do anything there (measured: identical to the digit).
- `tunePMuonBestTrack()` pT, eta and phi of MiniAOD muons equal the PAT muon's to < 1e-7 (589 muons, 400-600 GeV file; 0.6% of the muons above 200 GeV differ), so the PF and tune-P
  momenta are the same quantity: the `mu_pf` curve lies under `mu_hybrid_nocorr` by construction, and a tune-P direction test is moot.
- The muon `corrected` collections are wider than the uncorrected one because the POG corrections smear the simulation to the data resolution.
- The EGM correction in MC is a smearing only (`ElectronCorrectionProducer`: scale is data only, not implemented).
- Reco leptons are not dressed (the reco four-vector is the bare lepton).
- Electron pair efficiency plateau: cut flow from generator Z -> ee pairs in the MiniAOD test files (467 events in the nominal acceptance): both gen electrons have a reco electron within dR 0.1 in 93.8%,
  SC acceptance 98.6%, charge 98.6%, overall 0.90; muons 0.994. The EGM MC efficiencies (correctionlib `Electron-ID-SF`, effMC) give per-electron medium ID 0.87-0.90 at 45 GeV.

## 4. Limits
- The new production has no WW, ttbar, tW: fake yields of the new selections (electron 33/15 + medium, dressed sources, pair-choice variants) exist for DY only;
  the fake yields of the baselines of Section 1 come from the first production (electron thresholds 35 GeV there).
- Derived selections are pair-level cuts after the pair choice (an event with a second pair that would pass is not recovered).
- Electron dxy/dz are not stored in the first production.

- User decision (2026-11-22): no rerun of the backgrounds in the new production (dressing is not expected to change the fake yields); electron fake yields are quoted at 35/15 GeV, the 33 GeV fake yield is not measured.

## 5. Order of work
1. Offline analysis changes, condor rerun of the 18 samples (done: submitted), figures/tables, AN A.5.1-A.5.5, replies in the review file.
2. When the new production finishes (CRAB `20261122_zxcareful-step2b2`): merge, per-lepton tables, dressing study (A.5.4), electron 33/15, pair-choice table (A.5.3), A.5.5 final.

Status 2026-11-22 (evening): item 1 done (54 condor part jobs merged, sumw checked; figures/tables/AN A.5.1-A.5.5 text and review replies written; commit 316a175 + AN text commit).
Open: CRAB DY tasks (3 inclusive jobs resubmitted after xrootd 8028), then merge, `leptonStudy.py --variants ZX_careful_step2b.yaml` on the four DY samples into `notes/ZX_careful_AN/step2b_results/`, `make_step2b.py` (untested), AN section `app:leptons:res:step2b`.

Status 2026-11-23: second production stopped (162 of 169 jobs merged), `leptonStudy.py --electron-lead 33` on the four DY samples (`condor_step2b/`, local), `make_step2b.py` run, AN A.5.5 (`app:leptons:res:step2b`), final setup and open items written; review-2 replies updated.
Open for the user: muon candidate A vs B; reco dressing scheme; the |dz| loss of low-pT leptons (primary-vertex hypothesis untested). The CRAB kill of the last 7 jobs was still queued on two tasks when merged.
