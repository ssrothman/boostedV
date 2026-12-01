# Sensitivity study journal

Newest entries at the end. Plan and question files cited below (`SENSITIVITY_PLAN.md`, `E2C_NEXT_PLAN.md`,
`E2C_NEXT_QUESTIONS.md`, `simulation/jetFreeEEC_plan.md`) were deleted on 2026-12-01; they are in the git history.
The configs and manifests of this study (`configs/sensitivity.yaml`, `scans_*`, `jetfree_*`, `samples_jetfree*.yaml`) are in `archive/` (2026-12-01).
Scripts renamed on 2026-12-01: `sensitivity.py` is `analysis/studies/sensitivityScan.py` (its library part `bvana/scan.py`), `scanCondor.py` is `analysis/condor.py scan`.

## Contents
- [2026-11-19 Decisions and starting point](#2026-11-19-decisions-and-starting-point)
- [2026-11-19 Tools: per-jet tables and the significance](#2026-11-19-tools-per-jet-tables-and-the-significance)
- [2026-11-19 Jet-free EECs requested](#2026-11-19-jet-free-eecs-requested)
- [2026-11-19 Jet-free collections: code, validation, test production](#2026-11-19-jet-free-collections-code-validation-test-production)
- [2026-11-19 Storage options and MiniAOD completeness](#2026-11-19-storage-options-and-miniaod-completeness)
- [2026-11-19 Phase A and tagger scans (compacted; superseded numbers dropped)](#2026-11-19-phase-a-and-tagger-scans-compacted-superseded-numbers-dropped)
- [2026-11-19 Constituents-only production, lostTracks, Python bindings](#2026-11-19-constituents-only-production-losttracks-python-bindings)
- [2026-11-19 Corrected scans: binning, pT x dR, |eta|, m_SD](#2026-11-19-corrected-scans-binning-pt-x-dr-eta-m_sd)
- [2026-11-19 E2C kept; plan for the remaining ideas](#2026-11-19-e2c-kept-plan-for-the-remaining-ideas)
- [2026-11-19 Data products (compacted)](#2026-11-19-data-products-compacted)
- [2026-11-19 Truth match and jet-pT vs Z-pT resolution](#2026-11-19-truth-match-and-jet-pt-vs-z-pt-resolution)
- [2026-11-19 Constituent correlator tables (ceec)](#2026-11-19-constituent-correlator-tables-ceec)
- [2026-11-19 Z-pT x dR binning and Z-pT slices](#2026-11-19-z-pt-x-dr-binning-and-z-pt-slices)
- [2026-11-20 Resolved E3C: R_S = 0 triples in their own bin (Q1)](#2026-11-20-resolved-e3c-r_s--0-triples-in-their-own-bin-q1)
- [2026-11-20 VV jets that are not the boson (Q4 follow-ups)](#2026-11-20-vv-jets-that-are-not-the-boson-q4-follow-ups)
- [2026-11-20 Non-boson VV jets are background (VVother)](#2026-11-20-non-boson-vv-jets-are-background-vvother)
- [2026-11-20 Jet-free E2C scans (plan items 2-3)](#2026-11-20-jet-free-e2c-scans-plan-items-2-3)
- [2026-11-20 Jet-free event E2C at reco vs gen (plan item 4)](#2026-11-20-jet-free-event-e2c-at-reco-vs-gen-plan-item-4)
- [2026-12-01 Workspace cleanup: tables that no longer exist](#2026-12-01-workspace-cleanup-tables-that-no-longer-exist)

## 2026-11-19 Decisions and starting point
User decisions:
- Signal: VV (WZ + ZZ) and ZH optimised separately, each with the other in the background.
- Figure of merit: stat-only Z of the E2C with the jet-by-jet covariance; DY distortion as the chi2 of the normalised
  DY shape against the baseline. Luminosity 326.03 fb^-1 ("full Run 3", user-given).
- Phase A (existing NANOs) first; a constituent production is decided afterwards.
- arXiv:2608.14793 deferred until the user has read it. Read so far (abstract and the first ~40% verbatim, rest from a
  summary): projected ENCs of all radiation recoiling against a photon, no jet algorithm, NLO+NNLL, p_T^γ > 500 GeV;
  Z+X a future target; no MC/data comparison or public code found.
- Added later: study the E2C binning; document plan, tests and conclusions.

Starting point (`plots/20261119_zxall_xsec/vv/boosted/e2c/E2Cn1_ZmumuBoostedReco.png`): (DY + all others)/DY is ~1.025
for ΔR < 0.3 and ~1.055 at ΔR 0.6-0.9. The NANOs have no constituents and no E3C (checked on `cutflow_20261118/`).
DY is produced only with p_T^ll > 200 (B2B NANOs), so looser Z pT cuts cannot be studied.

## 2026-11-19 Tools: per-jet tables and the significance
- `bvana/tables.py` + config key `tables:`; `configs/sensitivity.yaml` (40 log ΔR bins 1e-3-1.6, E2Cn1 and E2Cn2, jet
  substructure, GloParT3/ParticleNet, Z and negative-lepton kinematics, MET, AK4). Condor `work/sens_20261119`, 80 jobs,
  `--lumi 326030`. The B2B NANOs have exactly one jet per event (checked on one DY file: nJets = 1 for 14194/14194),
  so the per-jet covariance is the per-event one.
- `bvana/sensitivity.py`: C = Σ w v vᵀ (data covariance at the luminosity), Z_tot² = sᵀC⁺s, Z_shape profiles the
  background normalisation; Cmc = Σ w² v vᵀ adds the MC statistical covariance.
- Tests (`tests/test_tables.py`, `tests/test_sensitivity.py`), each verified discriminating by mutation:
  - tables: rows/columns/EEC rows on synthetic events; event-weighted row sum equals the bvana EEC histogram (flow
    included); processor accumulation; AK4 cleaning. Mutations caught 6/6 (no symfactor, cuts OR-ed, ΔR(AK8) flipped,
    no lepton cleaning, bin index shifted, weight ignored).
  - significance: Stats vs explicit block vectors (incl. a jet at a slice edge); one bin per jet reproduces Σ s²/b;
    identical rows reduce to counting S/√N and dropping correlations overstates by √3; shape chi2 for two Poisson bins
    and invariance under a pure normalisation term with correlated bins; merging bins never increases Z;
    cos θ* of a boosted lepton; peak window. Mutations caught 8/8 (Cmc weight power, slice edge side, profile term,
    normalisation Jacobian, boost sign, window factor 2, ...); the Jacobian and slice-edge mutations needed the
    correlated-covariance and edge cases added for that purpose.
- Smoke run (one file per sample, unnormalised): Z without the MC covariance is not monotonic under bin merging
  (40 → 20 bins: 88.7 → 303.8), i.e. near-singular directions of the MC-estimated C inflate it; with the MC
  covariance it decreases as it must (13.1, 12.1, 11.7, 10.9). To be checked on full statistics before choosing the
  headline number.

## 2026-11-19 Jet-free EECs requested
User: consider jet-free EEC observables. arXiv:2608.14793 Sec. 2, Eq. (6) verbatim: all final-state particles but the
boson's decay products, |η| < 2.4, ∏ p_T,i / p_T,V^N, R_ij in (η, φ), all tuples, no jet boundary; γ+X results only
(Sec. 3.3: "we take V=γ"); Z+X named as a future target. Sec. 4-5 not read verbatim (numbers there unverified).
Pileup/UE: only a general insensitivity statement (intro); no treatment found. Our code lacks the |η| cut, PV
association and lepton removal for such a set, so it is a C++ addition (plan, Phase B2).

## 2026-11-19 Jet-free collections: code, validation, test production
Design and decisions: `simulation/jetFreeEEC_plan.md`. Code: `EventEECJetProducer`, `EECConstituentPackedTableProducer`,
`jetsetup::selectEventParticles`/`matchPacked`, `DileptonSelector` `leptonPtrs`, `setupJets` mode `event`, observable
`collections:`, manifest `writeConstituents`; config `simulation/configs/ZX_jetfree.yaml` (`make_jetfree_config.py`);
manifest `simulation/production/samples_jetfree.yaml` (prepared, not submitted).
Dev MiniAOD (DY PTLL-400to600):
- First version (100 events): ΔR + charge removal missed a selected electron (PF candidate of opposite charge, ΔR 5e-5,
  same pT); fromPV ≥ 1 kept 293 charged/event (519 GeV) vs gen 105 (409 GeV); fromPV ≥ 2: 90 (378), PUPPI charged 91
  (395), ≥ 3: 66 (271). Unbinned pair tables ~935 kB per written event.
- Gen dressing daughters do not match packedGenParticles exactly (muon 6.7e-5 relative; a 17 keV photon 1.6e-3):
  MiniAOD packs pt as float16 and y, φ as truncated int16, and the merged collection keeps the full-precision pruned
  copies. Matching within 1.5 packing quanta, unique, same pdgId; Rivet ghost τ tags (status 2) skipped.
- Final version, 1000 events (427 written): no failure (every dressing daughter matched uniquely); no same-flavour
  constituent within ΔR < 0.02 of any selected lepton (reco 420 μ, 366 e; gen 430 μ, 416 e); hemisphere and |η| cuts
  exact; Σ(w × symfactor) = 1.000000 per event (n = 1, sumPt) in all four unbinned collections; particles/event
  RecoEvtCh 94, RecoEvtPuppi 135, RecoEvtAll 1171, GenEvtCh 110, GenEvtAll 243; 507 kB per written event
  (GenEvtAll pairs 242, RecoEvtPuppi 75, GenEvtCh 50, RecoEvtCh 37, RecoEvtAll constituents 30, AK8 E3C 24 + 19 kB).
- Selected-lepton PF candidates (FWLite, Z-candidate tight leptons, same file): muons 440/440 exactly one (the PF muon);
  electrons 304/310 exactly one (the PF electron), 6 with 2-8 (π± 9, γ 8, μ 1; up to 100% / 93% of the electron pT)
  whose own PF candidate is then a π± or μ. All of them are removed (user: correct, 2026-11-19).
Tests (each verified discriminating by mutation): `test_jettools.cc` selectEventParticles (6/6) and matchPacked
(pdgId, uniqueness, each of pt/y/φ; 5/5 after adding per-component cases); `test_modules.cc` DileptonSelector
leptonPtrs (order swap caught); `test_analysisConfig.py` EventCollections checks and wiring (12/12 after renaming the
test collections so they sort after the AK8 ones: `writeTmp` sorts keys, which hid the back-to-back-flag guard);
`test_production.py` writeConstituents (schema, default, CRAB, condor); `job.sh` argument handling simulated for the
four mask/constituents combinations.

## 2026-11-19 Storage options and MiniAOD completeness
Same 1000 DY PTLL-400to600 dev events (427 written), kB per written event:
- unbinned jet-free E2C (4 collections) 404; SparseMerged 100 log ΔR bins (1e-3-6) 1.2, 200 bins 2.1. Binned vs
  unbinned histogram (RecoEvtCh, 100 bins + flow): max relative difference 9e-9.
- constituents: RecoEvtAll (all PF candidates in |η| < 2.4 with details) 30.0, GenEvtAll 3.7, RecoEvtCh 1.4,
  RecoEvtPuppi 2.2, GenEvtCh 1.7, AK8 reco/gen 0.4 each; AK8 unbinned E3C 42.9. Totals 507 (unbinned), 104 (100 bins).
MiniAOD (CMSSW_15_0_22 sources): `PATPackedCandidateProducer` packs every `particleFlow` candidate (pt float16,
η and φ int16 rounded: quanta 1.8e-4 and 9.8e-5); tracks not used by PF are in `lostTracks` (highPurity pt > 0.95 or
pt > 2, ≥ 8 hits, ≥ 1 pixel hit), which we do not read. `packedGenParticles`: every status-1 gen particle with
|y| < 6. Track details exist for every charged candidate in the dev events (below 0.95 GeV the low-quality properties,
`minPtForLowQualityTrackProperties = 0`).

## 2026-11-19 Phase A and tagger scans (compacted; superseded numbers dropped)
Compacted on 2026-12-01; full text: `git show e8a2ec6:analysis/SENSITIVITY_JOURNAL.md`. Final numbers: the next entry.
- Baseline (Z pT, jet pT > 200, |η| < 2, medium muons): VV S/B in the peak window 2.9%, ZH 0.14%.
- Event-level cuts (Z pT, jet pT, |η|, pT balance, m_ll, MET, AK4 b-tag veto and multiplicity, |y_Z|, |Δy|, |cos θ*|)
  never raise Z_shape by more than 2%: no VV/DY separation in these variables.
- The mass-decorrelated GloParT V score gpV = (Xqq+Xcs+Xbb+Xcc)/(+QCD) is the only large gain, with a residual DY
  sculpting visible at 326 fb⁻¹. Mass-correlated cuts (m_SD window, withMass taggers, τ21, N2, ParticleNet Xqq) and per-jet
  E2C selections sculpt strongly and lose Z_shape. E2C n = 1 beats n = 2. Merging bins only lowers Z, as it must.
- The distortion metric normalises each jet-pT slice on its own (normalising over all slices turned any change of the jet-pT
  spectrum into distortion). `n2b1 = -1` marks undefined values (≥ 3% of DY jets).
- **Stability:** with ≥ 400–800 bins and ≤ 40k DY MC jets (tight working points, 10 slices or both n), the estimated
  covariance makes sᵀĈ⁻¹s rise with the bin count. Each point therefore also gets Z from two random MC halves and
  Z_corr = sqrt(2Z² − mean Z_half²), which removes the first-order bias (toy, 200 bins, known covariance: 2000 MC jets give
  Z 294, Z_corr 275, truth 277). A point is stable if both halves are within 10% of Z. VV with gpV is stable down to 1%
  DY efficiency (n = 1, 5 slices) and to 3% with finer settings. VV with the bb score is worse than no cut; ZH tops out at
  ≈ 2 at stable points.
- **Bug (fixed):** the "+MC" significance used C_bkg + Cmc_bkg + Cmc_sig, so bins with signal MC but no background MC
  entered with s²/σ²(signal MC) (ZH m_SD, 10 slices: 0.7 → 2.0, impossible when adding covariance). The MC-term
  significance now uses only bins with background MC (`support=diag(C_bkg) > 0`; test `SignalOnlyBins`). All scans were
  rerun (next entry).

## 2026-11-19 Constituents-only production, lostTracks, Python bindings
User decisions: constituents only; pybind11 bindings of the EEC library; lostTracks in the loose collection.
- `ZX_jetfree.yaml` now adds `RecoEvtAll` (packed PF candidates + lostTracks, details incl. `source`) and `GenEvtAll`,
  constituents only; no unbinned jet-free E2C, no AK8 E3C. 1000 dev events: 55.7 kB per written event; 30 lost tracks
  per event (all charged, 78% with |dxy| > 0.1 cm); srcIdx unique.
- ~7% of selected electrons (27/366 on the dev events) left a prompt same-charge lost track at ΔR < 0.002 with
  30-100% of the electron pT: the electron's CTF track (the PF electron uses the GSF track). `closestCtfTrackRef()` is
  available for 374/382 slimmedElectrons (pT > 25) and matches a lost track within packing precision for 35
  (|Δpt|/pt ≤ 4.4e-4). User: remove it. `EventEECJetProducer` now removes the candidate uniquely matching each
  excluded electron's CTF track (charge, pt, η, φ within packing precision): 23 -> 2 such lost tracks; the two left are
  other collinear tracks (pt 138 and 82 GeV vs CTF 101 and 21 GeV, ΔR ~ 1e-3), kept by the exact rule.
- Bindings: `simulation/EECs/pybind/eecs_py.cc` (`projected_enc`: PENCProducer's calculator, norm External, Dense, Pt
  or Energy weight, DeltaR or Angle3D, N 2-6) built by `analysis/build_eecs_py.sh` with gcc 11.4 and fastjet 3.4.1
  (gcc 11) from cvmfs, so it needs at most GLIBCXX_3.4.29 (the coffea container's libstdc++; CMSSW_15 gcc 12 needs
  3.4.30); one module per Python (dev 3.14, container 3.13) in `analysis/bvana/_ext/` with libfastjet beside it;
  `bvana/eecext.py` wraps it. Tests `tests/test_eecext.py`: brute-force N = 2, 3, 4 and n = 2 (incl. φ wrap), empty
  jets, argument errors, `byJet`; closure against the production tables of the dev NANO (AK8 E2Cn1, E2Cn2, E3Cn1,
  jet-free RecoEvtCh E2C) within 1e-4. All pass in the dev env and in the container (apptainer); 4/4 mutations caught.

## 2026-11-19 Corrected scans: binning, pT x dR, |eta|, m_SD
All scans rerun with the support fix on condor (`scanCondor.py`, `configs/scans_20261119.yaml`, 48 jobs; outputs in
the same `~/nobackup/boostedV/plots/sensitivity_20261119*/`). Condor vs a local run of the m_SD scan: Z values agree to
<= 2e-7 relative (DY chi2/ndf to 3.5e-3, an ill-conditioned pseudo-inverse). The ptdR tables' plain e2cn1 rows
reproduce the ΔR scan exactly (consistency of `sens_tables_20261119b`).
Numbers: Z_shape with MC stat. at the best *stable* working point (both half-sample Z_shape within 10% of the full one;
the tagger thresholds of `taggerScans`); baseline in brackets. "x/y": pT slices / ΔR bins.
| config | VV gpV | ZH pnXbb | ZH gpV |
|---|---|---|---|
| E2C n=1, 5/40 (reference) | 14.2 (9.2) | 1.2 (0.46) | 1.6 (0.46) |
| E2C n=1, 10/40 | 14.9 (9.6) | 1.6 | 1.1 |
| both orders, 10/40 | 15.3 (10.0) | 1.5 | 1.2 |
| n=1, 5 slices, 20 / 10 / 5 ΔR bins | 13.6 / 11.9 / 10.7 | 1.4 / 1.9 / 1.6 | 1.4 / 1.0 / 0.8 |
| n=1, 1 slice, 40 ΔR bins | 10.0 (7.1) | 1.2 | 1.0 |
| n=1 in pT·ΔR, 1 / 5 / 10 slices | 14.0 / 14.7 / 15.4 | 1.8 / 1.8 / 1.6 | 1.7 / 1.7 / 1.4 |
| n=1, 5 slices x 2 / 4 abs(eta) slices | 14.3 / 12.4 | 1.2 / 0.9 | 1.1 / 0.7 |
| n=1, 10 slices x 2 / 4 abs(eta) slices | 15.5 / 10.0 (base only) | 0.9 / 0.9 | 1.5 / 2.3 (9/11 unstable) |
| m_SD (5 GeV bins), 1 / 5 / 10 slices | 18.6 / 19.1 / 19.6 (10.5-11.3) | 3.4 / 4.9 / 5.5 (0.6) | 2.8 / 2.0 / 2.1 |
| E2C n=1 + m_SD, 5 / 10 slices | 19.5 / 20.2 | 5.1 / 2.0 | 2.1 / 2.2 |
- Fewer ΔR bins lower Z at every stable point; they make tighter working points stable only for ZH (pnXbb 0.3%:
  1.9-2.5 with 10 bins), not for VV.
- pT·ΔR: with one pT slice it matches the ΔR binning with 5-10 slices (VV 14.0 vs 10.0 for ΔR with one slice); with
  slices, the same as ΔR within ~0.5. It removes the need for pT slicing, not more.
- |eta| slices: no consistent gain; the doubled bin count makes more working points unstable.
- m_SD: the stat-only m_SD template fit beats the E2C: VV 19-20 vs 14-15, ZH(pnXbb) 4.9-5.5 vs 1.2-1.6; adding the E2C
  to m_SD changes VV by < 1 and does not help ZH. ZH gpHbb with m_SD: 4.8-5.3 (1 and 5 slices).
- Superseded numbers of the previous entries: the VV E2C results moved by < 0.1 (few signal-only bins); VV with the bb
  score now has no stable point below baseline at the 10% criterion (earlier quoted 2.6-4.8 with a looser one). ZH
  m_SD baseline at 10 slices 2.0 -> 0.59 (the bug).

## 2026-11-19 E2C kept; plan for the remaining ideas
- User: keep the E2C as the search observable and pursue the remaining ideas despite the stronger m_SD fit.
- Draft plan for discussion: `E2C_NEXT_PLAN.md` (boson-pT x dR; projected E3C and energy weights n; constituent
  choice; jet-free EECs; theory shape deferred; tight working points). Facts it rests on: the `20261119_jetfree` AK8
  constituents are charged only (`ZX_jetfree.yaml`), its DY is p_T^ll > 400 with ~10% of the files, and the
  bindings take a real n (`eecs_py.cc`).
- Production status: `simulation/JOURNAL.md`, entry "`20261119_jetfree` status".

## 2026-11-19 Data products (compacted)
Tables `sens_tables_20261119{,b,c}.coffea` (`run.py configs/sensitivity.yaml --lumi 326030`, condor) and the jet-free
tables `jf_<group>_20261120.coffea` no longer exist (2026-12-01 entry); their provenance and checksums are in
`git show e8a2ec6:analysis/SENSITIVITY_JOURNAL.md`. Scan outputs: `~/nobackup/boostedV/plots/sensitivity_20261119*`,
`sensitivity_20261120*` (`scan.md`, `scan.json`, `run.log`).

## 2026-11-19 Truth match and jet-pT vs Z-pT resolution
Plan item 1 (`E2C_NEXT_PLAN.md`). Tables `sens_tables_20261119c.coffea` (condor `work/sens_20261119c`, code 83ec19e;
EOS copy adler32 fef6bfc0, 3604752306 B) = the `b` tables plus `e2cn{1,2}ptlldR` (x = Z pT x dR) and the truth match
(`bvana/truth.py`). Every shared column equals the `b` tables (row counts and weighted sums, 60 samples).
- Truth match: the rules of the production `axisTruth` applied offline to GenPart. Same status and particle as
  `RecoJet/GenJet_axisTruth*` for all 8329 jets of one DY (dev), one WZ and one ZH file (pt, eta, phi within 0.19%,
  the GenPart float precision). The existing productions (zxb2b, zh) predate `axisTruth`, hence the offline version.
- Matched fractions at the sensitivity baseline (weighted): VV 54% of jets are the hadronic boson (WZ ~45%, ZZ ~76% of
  table rows); the rest are mostly a hard-process parton (status 3). qq->ZH and gg->ZH: 87%. DY: 100% status 3.
- Resolution r = (pT_true - pT_reco)/pT_true (`ptResolution.py`, `~/nobackup/boostedV/plots/ptResolution_20261119c/`),
  median / 68% half-width at pT_true 200-300 and 400-600 GeV:
  | | jet pT | Z pT |
  |---|---|---|
  | VV (boson) | -0.035 / 0.105, -0.020 / 0.081 | -0.004 / 0.119, 0.029 / 0.141 |
  | ZH (boson) | 0.017 / 0.146, 0.027 / 0.097 | -0.008 / 0.142, 0.015 / 0.109 |
  | DY (parton) | -0.068 / 0.118, -0.040 / 0.095 | -0.015 / 0.132, 0.025 / 0.187 |
  The jet pT is the better estimate of the boson pT for VV and DY (narrower at all pT_true, tails |r| > 0.3 half as
  frequent); for ZH (b decays with neutrinos) the two are equal. The Z-pT residual of DY has a shoulder up to
  r = 0.5, where the baseline Z pT > 200 GeV cuts for a parton at 400 GeV (extra radiation shares the recoil).
- Open observation: 26% of the boson-matched ZH jets (13% for VV) have pT_true < 200 GeV with a reco jet above 200
  (median r -0.8): the jet then contains more than the boson. Not investigated further.

## 2026-11-19 Constituent correlator tables (ceec)
Table key `ceec` (`bvana/ceec.py`, design in `E2C_NEXT_PLAN.md`): per-jet rows from the stored constituents of the
jet-free productions, for plan items 2-4. Checked on the dev DY NANO (per-channel layout, 500 events) and one
`20261119_jetfree` WZ file (old layout):
- AK8 E2C recomputed from the constituents (n = 1, jetPt) equals the production E2C table row by row: max relative
  difference 7e-8 (4.7e-4 in one table, float rounding at a bin edge).
- AK8 approximated by the all-particle collection within dR < 0.8 of the jet (charged, PUPPI-weighted, no lost tracks;
  plan item 3 option b) vs the real AK8 charged E2C: summed weights within 1%, single bins of single jets up to 25%
  apart (cone vs anti-kT boundary).
- The resolved E3C (R_L, xi) projection sums to the projected E3C; the recoil hemisphere keeps 65-80% of the
  charged-PV jet-free E2C weight.
- Unit tests `tests/test_ceec.py` (filters, srcIdx join, spec checks). Mutation tests rerun with bytecode caching off
  (a stale `.pyc` had hidden a mutant): all 27 mutations of this session's Python code caught, and 4 earlier ones
  (support mask, m_SD rows, cell index, scan merge) rechecked.

## 2026-11-19 Z-pT x dR binning and Z-pT slices
Plan item 1. Scans `configs/scans_20261119c.yaml` (condor `work/scans_20261119c`, code 25cbf0e; 7 jobs needed 20 GB
for the larger tables) on `sens_tables_20261119c`; outputs `~/nobackup/boostedV/plots/sensitivity_20261119{j_ptlldR,
k_zptslices}/`. Its jet-pT x dR rows reproduce `sensitivity_20261119i_ptdR` exactly. Z_shape with MC statistics at the
best stable point (both half-sample Z within 10%), "a / b / c" = 1 / 5 / 10 slices; baselines in brackets:
| configuration | VV gpV | ZH pnXbb | ZH gpV |
|---|---|---|---|
| E2C n=1 in dR, jet-pT slices (reference) | 10.0 / 14.2 / 14.9 | 1.2 / 1.2 / 1.6 | 1.0 / 1.6 / 1.1 |
| in jet-pT x dR, jet-pT slices | 14.0 / 14.7 / 15.4 (9.0-9.6) | 1.8 / 1.8 / 1.6 (0.45-0.47) | 1.7 / 1.7 / 1.4 |
| in Z-pT x dR, jet-pT slices | 13.4 / 14.0 / 15.2 (8.4-9.0) | 2.1 / 2.4 / 2.3 (0.52-0.53) | 1.9 / 1.8 / 1.5 |
| both n in Z-pT x dR, jet-pT slices | 13.5 / 14.0 / 14.6 | 2.4 / 2.3 / 2.3 | 2.0 / 1.7 / 1.4 |
| E2C n=1 in dR, Z-pT slices (5 / 10) | 13.8 / 14.3 | 2.0 / 2.2 | 1.4 / 0.9 |
| in Z-pT x dR, Z-pT slices (5 / 10) | 14.2 / 14.4 | 2.3 / 2.3 | 1.9 / 1.2 |
| in jet-pT x dR, Z-pT slices (5 / 10) | 14.9 / 15.1 | 2.1 / 1.7 | 1.4 / 1.0 |
- VV: the jet pT is the better scale, as binning variable (Z-pT x dR 0.2-0.6 below jet-pT x dR) and as slicing
  variable (Z-pT slices 0.4-0.6 below jet-pT slices for dR). This matches the resolution study: the jet pT measures
  the W/Z pT better than the Z pT.
- ZH (pnXbb): the Z pT is the better scale: 2.1-2.4 with Z-pT x dR vs 1.6-1.8 with jet-pT x dR, and 2.0-2.2 for dR in
  Z-pT slices vs 1.2-1.6 in jet-pT slices; baselines 0.52-0.56 vs 0.45-0.51. Consistent with the equal resolutions for
  ZH (b-jet response, neutrinos), while the Z pT does not depend on the jet. The ZH best points sit at 0.3-1% DY
  efficiency, where stability is marginal; the gain is of the size of the stable-point scatter (~0.3-0.5).

## 2026-11-20 Resolved E3C: R_S = 0 triples in their own bin (Q1)
User (Q1): track the triples with R_S = 0 separately. `eec::triangleShape` now gives them (xi, phi) = (-1, -1), the
underflow of the shape axes, which no other triple reaches; the ceec shape rows keep that underflow as the first shape
column (20 R_L x (1 + 5) = 120 columns). Repeated indices are detected by index: `Angle3D` gives a particle's angle to
itself as a rounding-sized number, not 0 (the Angle3D plugin test found 21 of the 36 repeated-index triples at R_S
> 0). Tests: `test_triangle_shape.cc`, `test_plugins.cc` (36 sentinel entries), `tests/test_ceec.py` ShapeRows (2- and
3-particle jets), `tests/test_eecext.py`; mutations (old slice, old (0, 0) reference, no index check) caught.

## 2026-11-20 VV jets that are not the boson (Q4 follow-ups)
Outputs in `~/nobackup/boostedV/plots/vvBosonLocation_20261119_jetfreefull/` (`vvBosonLocation.py`, 45 WZ and 60 ZZ NANOs
of `20261119_jetfreefull`) and `vvTruthSplit_20261119c/` (`vvTruthSplit.py` on the `c` tables, condor
`analysis/work/vvsplit_20261119c_v2`, code 3173b5d + the then uncommitted scripts, committed in a9bab63).
- Where is the boson when the selected jet is another hard parton (status 3; WZ 55%, ZZ 24% of the selected events):
  V pT 16/50/84% quantiles 36/77/148 GeV (WZ), 29/67/125 (ZZ); q-qbar Delta R median 2.1-2.3 (resolved); |dphi(Z,V)|
  median 0.9 (WZ), 1.7 (ZZ), i.e. on the Z side; the jet recoils against the Z+V system (jet pT / Z pT median 1.14 in
  WZ vs 1.03 for boson jets). Only 3.8% (WZ) / 1.1% (ZZ) have V pT > 200, |eta| < 2.4 and dR(qq) < 0.8 (a boosted
  candidate). So a selection change cannot recover these bosons as AK8 jets; it can only reject the events.
  Boson-matched jets: both quarks within 0.8 of the jet in 62% (WZ) / 53% (ZZ).
- Cuts that raise the VV boson fraction (baseline 0.54): n AK4 = 0 -> 0.83 (VV eff 0.36, DY eff 0.61), n AK4 <= 1 ->
  0.67; 0.9 < pt/zPt < 1.1 -> 0.66; taggers: gpV at DY eff 10/3/1% -> 0.82/0.90/0.94. Higher jet or Z pT lowers it
  (pt > 400: 0.41).
- Are they DY-like: much closer to DY than the boson jets, not identical. chi2/ndf (shape, MC stat of both) vs DY per
  jet-pT slice 200-1000 GeV: E2C 3.5-7.0 (boson jets 32-536; DY half vs half 0.9-1.3), m_SD 3.3-7.3, gpV 0.9-1.6.
  The q/g mix does not explain it (parton shares g/q/b 0.23/0.76/0.00 vs DY 0.29/0.68/0.03): light-quark-only
  1.6-12, gluon-only 3.9-4.8 for the E2C. The cause is open. Slice > 1 TeV (203 effective VV-other jets): gpV and m_SD
  chi2/ndf 140-185, not understood (low statistics).
- Sensitivity impact (Z_shape with MC term, e2cn1, 5 slices): all VV as signal / VV-other as background / dropped:
  baseline 9.19 / 8.31 / 8.35; gpV at DY eff 1%: 13.97 / 13.86 / 13.92; per-slice gpV 1%: 14.18 / 14.05 / 14.11.
  At the working points used, the choice changes Z by <= 1%.
- Unit tests: `tests/test_vvTruthSplit.py` (chi2: analytic two-bin case, Poisson toys with mean chi2/ndf 1),
  `tests/test_vvBosonLocation.py`; 9 mutations caught.

## 2026-11-20 Non-boson VV jets are background (VVother)
- User decision (Q4): `sensitivity.loadTables` labels WZ/ZZ jets with truthStatus != 0 as group `VVother`, part of
  every background sum; VV signal = boson-matched jets only. `loadTables(..., splitVV=False)` keeps the old labels
  (vvTruthSplit.py). A VV table without truthStatus raises. Tests: 5 mutations of the split and its wiring caught.
- Jet-free gen tables (`configs/jetfree_gen.yaml`) now have the truth block; the DY+ZH gen run `jf_gen_a` predates it
  (not needed: only VV is split).
- Earlier scan results (all VV jets signal) are not directly comparable: baseline Z_shape 9.19 -> 8.31 with VVother
  in the background (vvTruthSplit_20261119c).
- Q6 (user): the ZH jets that are not the boson are background too (group `ZHother`); `loadTables(..., split=False)`
  keeps the unsplit labels. Jet-free gen tables of DY + ZH rerun with the truth block (`work/jf_gen_a`; the earlier run
  is `work/jf_gen_a_notruth`).

## 2026-11-20 Jet-free E2C scans (plan items 2-3)
Scans `configs/scans_20261120_jetfree.yaml` (condor `work/scans_20261120_jetfree`, 70/70 jobs) on the `jf_*_20261120`
tables; outputs `~/nobackup/boostedV/plots/sensitivity_20261120{a_ak8obs,b_ak8const,c_evt,d_evtvtx}/`. First scans with
VVother/ZHother in the background; production without the extra-jet veto. Z_shape with MC statistics, 5 Z-pT slices,
at the baseline and the tagger cuts keeping 10% and 3% of the baseline DY (row definitions:
`configs/make_jetfree_tables.py`). `*`: the two half-sample Z differ by more than 10% (unstable).

| observable | VV gpV: base / 10% / 3% | ZH pnXbb: base / 10% / 3% |
|---|---|---|
| e2cn1 | 8.78 / 13.57 / 15.05 | 0.27 / 1.20 / 1.83 |
| c_e2c | 8.78 / 13.57 / 15.05 | 0.27 / 1.20 / 1.83 |
| c_e2cn2 | 10.13 / 10.93 / 11.46* | 0.19 / 0.79 / 1.42* |
| c_e2cnHalf | 5.64 / 11.21 / 13.07 | 0.22 / 0.98 / 1.49 |
| c_e3c | 8.27 / 12.78 / 14.07 | 0.25 / 1.15 / 1.76 |
| c_e3cXi | 9.33 / 12.67 / 13.93 | 0.27* / 1.17 / 1.80 |
| c_e3cPhi | 8.99 / 12.49 / 13.82 | 0.25 / 1.13 / 1.91 |
| c_e2cPt05 | 8.81 / 13.59 / 15.07 | 0.27 / 1.21 / 1.84 |
| c_e2cPt1 | 8.98 / 13.69 / 15.14 | 0.27 / 1.23 / 1.86 |
| c_e2cPt2 | 9.36 / 13.88 / 15.25 | 0.28 / 1.25 / 1.91 |
| c_e2cPV | 8.63 / 13.18 / 14.58 | 0.23 / 1.10 / 1.71 |
| c_e2cDz | 8.66 / 13.23 / 14.63 | 0.24 / 1.12 / 1.74 |
| c_e2cPuppi05 | 8.78 / 13.57 / 15.05 | 0.27 / 1.20 / 1.83 |
| c_coneCh | 8.80 / 13.53 / 14.94 | 0.27 / 1.20 / 1.81 |
| c_coneAll | 10.38 / 15.79 / 17.53 | 0.31 / 1.31 / 1.96 |
| c_evtPV | 2.66* / 7.80* / 11.15 | 0.06* / 0.30* / 0.89 |
| c_evtPVHemi | 4.21* / 8.42* / 11.76* | 0.12* / 0.51* / 1.09* |
| c_evtPuppi | 9.39 / 14.54 / 16.01 | 0.24 / 0.95 / 1.42 |
| c_evtPuppiHemi | 9.36 / 14.54 / 15.99 | 0.24 / 0.95 / 1.43 |
| c_evtPVPt02 | 2.66* / 7.81* / 11.15 | 0.06* / 0.30* / 0.89 |
| c_evtPVPt05 | 2.66* / 7.82* / 11.16 | 0.06* / 0.29* / 0.90 |
| c_evtPVPt1 | 2.69* / 7.83* / 11.14 | 0.06* / 0.30* / 0.91 |
| c_evtPVPt2 | 2.71 / 7.93* / 11.19 | 0.06 / 0.30* / 0.93 |
| c_evtDz01Dxy005 | 3.87* / 8.79* / 11.90 | 0.09 / 0.47* / 0.94 |
| c_evtDz02Dxy01 | 3.83* / 8.72* / 11.61 | 0.11 / 0.53* / 1.01* |
| c_evtDisp002 | 1.61* / 2.78* / 4.28* | 0.39* / 0.67* / 0.81* |
| c_evtDisp002NoLost | 3.34 / 4.06* / 4.94* | 0.92 / 0.97* / 0.99* |
| c_evtDisp005 | 0.95* / 2.37* / 3.77* | 0.19* / 0.43* / 0.58* |
| c_evtDisp005NoLost | 1.84* / 2.89 / 3.59* | 0.43 / 0.53* / 0.61 |
| c_evtDisp01 | 0.56* / 1.74* / 3.19* | 0.11* / 0.32 / 0.78 |
| c_evtDisp01NoLost | 1.04* / 2.12 / 2.79* | 0.13* / 0.26 / 0.36* |

- Cross-checks: `c_e2c` (jet E2C rebuilt from the stored constituents) reproduces `e2cn1` (8.77527 vs 8.77526);
  `c_e2cPuppi05` changes Z by 0.001 (the PUPPI >= 0.5 cut removes almost no energy).
- VV: the cone of all PUPPI-weighted particles within 0.8 of the jet axis (`c_coneAll`) is the best row at every point
  (10.4 / 15.8 / 17.5 vs 8.8 / 13.6 / 15.1 for the jet E2C). The event-level PUPPI E2C (`c_evtPuppi`, hemisphere
  or not) is next (9.4 / 14.5 / 16.0). Particle pT thresholds help slightly (`c_e2cPt2` +0.2-0.6); PV and dz selections
  lower Z slightly. n = 2 is the best at the baseline (10.1) but gains little from the tagger (11.5*).
- ZH: all rows stay below 2 at 3% DY efficiency; `c_coneAll` 1.96 and `c_e3cPhi` 1.91 vs e2cn1 1.83, within the
  stable-point scatter seen before (~0.3-0.5).
- Charged-PV event rows (`c_evtPV*`, `c_evtDz*`) are much lower (2.7-4.2 at the baseline) and mostly unstable, as are
  all displaced-track rows (`c_evtDisp*`, Z below 5). At the baseline the displaced rows without lost tracks are
  higher than with them (VV 3.3 vs 1.6 at 0.02); at 3% DY efficiency neither is consistently higher.
  The one stable outlier is ZH `c_evtDisp002NoLost` at the baseline (0.92 vs 0.27), which the b tagger then removes
  (0.99 at 3% vs 1.83).

## 2026-11-20 Jet-free event E2C at reco vs gen (plan item 4)
`jetfreeGenReco.py` on `jf_evt_20261120` and `jf_gen_20261120` (condor `work/genreco_20261120`, 30 GB); output
`~/nobackup/boostedV/plots/jetfreeGenReco_20261120/genReco.md`. Each level at its own baseline (jet pT > 200, |eta| < 2.0,
Z pT > 200; reco also medium muon ID), 5 Z-pT slices. VVother/ZHother are background at both levels.

| reco / gen | Z_shape VV, reco / gen | ZH, reco / gen | DY chi2/ndf (reco vs gen), per slice | DY max abs(reco/gen - 1) |
|---|---|---|---|---|
| charged PV / gen charged | 2.38 / 8.37 | 0.08 / 0.31 | 15-160 | 0.17-0.64 |
| same, hemisphere | 3.81 / 8.38 | 0.14 / 0.30 | 13-139 | 0.16-0.63 |
| PUPPI / gen all | 8.81 / 9.73 | 0.29 / 0.34 | 301-4347 | 0.49-0.59 |
| same, hemisphere | 8.81 / 9.74 | 0.29 / 0.34 | 276-4371 | 0.49-0.58 |

- At gen level the charged-only E2C keeps most of the sensitivity (VV 8.4 vs 9.7 for all particles). At reco the
  charged-PV version loses most of it (2.4); the PUPPI version loses 10% (8.8 vs 9.7). The detector and pileup, not
  the restriction to charged particles, make the charged-PV rows weak.
- The reco DY shapes differ from gen by up to ~50% in well-measured bins at every Z pT, for both versions. The chi2
  treats reco and gen as independent although they are the same events, so it is only a scale of the difference.
- The reco Z here (PUPPI 8.81) is below the scan value (9.39, `sensitivity_20261120c_evt`): the scans slice in jet pT,
  this study in Z pT. That matches the earlier jet-pT vs Z-pT slicing difference for VV (2026-11-19 entry); not
  re-run to confirm.

## 2026-12-01 Workspace cleanup: tables that no longer exist
EOS `/store/user/srothman/boostedV/analysis_tables/` is gone (xrdfs stat: no such directory), so the table URLs in
`configs/scans_*.yaml` are dead. Deleted locally (user decision): the jet-free condor parts `work/jf_*` (the only remaining
copy of `jf_<group>_20261120`) and `sens_tables_20261119.coffea`; later the same day all of `analysis/work`, including
`sens_tables_20261119{b,c}.coffea` (last copies; the source productions `20261116_zxb2b` and `20261117_zh` are no longer on EOS).
Final scan, resolution and truth outputs moved from `~/nobackup/boostedV/<name>/` to `~/nobackup/boostedV/plots/<name>/`;
`sensitivity_20261119` and `sensitivity_20261119c_tagger` (stale) deleted.
User answers recorded only in the deleted `E2C_NEXT_QUESTIONS.md` (2026-11-19): AK8 constituents outside the
all-particle collection (0.9%, |eta| > 2.4) failing every vertex/PUPPI filter in `bvana/ceec.py` is fine for now (Q2);
storing the resolved E3C as (R_L, xi) and (R_L, phi) projections instead of the full 3D grid is fine for now, may be
revisited (Q5). Open items of the deleted plans (DY theory shape, tight working points) are in `TODO.md`.
