# Simulation journal (step A.2 onward)

The plan and question files cited below (`*_plan.md`, `stepA.md`, `analysis/PLAN.md`, `analysis/E2C_NEXT_QUESTIONS.md`,
`axesPolarimetry_questions.md`, all of whose questions were answered) were deleted on 2026-12-01 (implemented or carried into `TODO.md`); they are in the git history. `notes/zxtest_AN/` (the ZX_test AN,
including `jme_review.md`) was deleted in 767170f; its open items are in `TODO.md` and `OPEN_QUESTIONS.md`. Manifests of
productions no longer on EOS (`samples_zxtest`, `samples_zxb2b`, `samples_zh`, `samples_jetfree*`) are in `archive/simulation/production/`.

## Contents
- [2026-11-11 to 11-13 Setup (summary)](#2026-11-11-to-11-13-setup-summary)
- [2026-11-14 ZX_test production `20261113_zxtest`: CRAB outcome, merge, sample plots](#2026-11-14-zx_test-production-20261113_zxtest-crab-outcome-merge-sample-plots)
- [2026-11-14 Dilepton pT cut and back-to-back jet selection](#2026-11-14-dilepton-pt-cut-and-back-to-back-jet-selection)
- [2026-11-15 Second-production manifest, ZX_test note, bvana back-to-back regions](#2026-11-15-second-production-manifest-zx_test-note-bvana-back-to-back-regions)
- [2026-11-15 Human review 1 of the ZX_test note: flags, JER order, frames, gen-jet flavour](#2026-11-15-human-review-1-of-the-zx_test-note-flags-jer-order-frames-gen-jet-flavour)
- [2026-11-15 to 11-20 ZX_test-era productions (summary)](#2026-11-15-to-11-20-zx_test-era-productions-summary)
- [2026-11-16 W neutrino reconstruction (leptonMET channels)](#2026-11-16-w-neutrino-reconstruction-leptonmet-channels)
- [2026-11-16 MET corrections (PUPPI MET, Summer22EE)](#2026-11-16-met-corrections-puppi-met-summer22ee)
- [2026-11-16 Corrupted `slimmedJetsAK8` pt (question for JME/PAT)](#2026-11-16-corrupted-slimmedjetsak8-pt-question-for-jmepat)
- [2026-11-17 Alternative jet axes, subjet JEC/JER soft-drop mass, charge/energy correlators](#2026-11-17-alternative-jet-axes-subjet-jecjer-soft-drop-mass-chargeenergy-correlators)
- [2026-11-18 Truth-rho details: generator sin²θ_W, selection bias, plain charge weight](#2026-11-18-truth-rho-details-generator-sin²θ_w-selection-bias-plain-charge-weight)
- [2026-11-18 Truth axis: gamma/Z/W/H bosons, hard-process parton fallback](#2026-11-18-truth-axis-gammazwh-bosons-hard-process-parton-fallback)
- [2026-11-18 AN review 2: vertex boundaries, 150 GeV gen jets, extra-jet veto, E1C frame scheme, veto-map occupancy](#2026-11-18-an-review-2-vertex-boundaries-150-gev-gen-jets-extra-jet-veto-e1c-frame-scheme-veto-map-occupancy)
- [2026-11-18 Truth rho: realistic window, full tables, joint helicities, shape validation, singly-resonant Z->4f](#2026-11-18-truth-rho-realistic-window-full-tables-joint-helicities-shape-validation-singly-resonant-z-4f)
- [2026-11-18 Cutflow regenerated: all 30 processes, production `20261118_cutflow`](#2026-11-18-cutflow-regenerated-all-30-processes-production-20261118_cutflow)
- [2026-11-18 Cutflow final rows from the full productions; LHE and full-production manifests](#2026-11-18-cutflow-final-rows-from-the-full-productions-lhe-and-full-production-manifests)
- [2026-11-19 Jet-free EEC collections (mode event)](#2026-11-19-jet-free-eec-collections-mode-event)
- [2026-11-19 Jet-free production: zero-pT dressing photon failure, fix](#2026-11-19-jet-free-production-zero-pt-dressing-photon-failure-fix)
- [2026-11-19 Jet-free collections split per channel](#2026-11-19-jet-free-collections-split-per-channel)
- [2026-11-20 Extra-jet veto on for future productions](#2026-11-20-extra-jet-veto-on-for-future-productions)
- [2026-12-02 Vpol_tt_semi full-sim pilot: 2024 config, JetPhi JEC input, jet skim](#2026-12-02-vpol_tt_semi-full-sim-pilot-2024-config-jetphi-jec-input-jet-skim)
- [2026-12-06 Dressed leptons matched through their source lepton](#2026-12-06-dressed-leptons-matched-through-their-source-lepton)
- [2026-12-17 Vpol_tt_semi WP4: unskimmed tt̄ and QCD multijet NANO](#2026-12-17-vpol_tt_semi-wp4-unskimmed-tt-and-qcd-multijet-nano)

## 2026-11-11 to 11-13 Setup (summary)
Compacted on 2026-12-01; the full entries, with every validation number, are in `git show e8a2ec6:simulation/JOURNAL.md`.
Each feature below was validated against an independent recomputation (FWLite, numpy, correctionlib or the POG reference
code) at storage precision, with mutation tests, and left the outputs of disabled options bit-identical.
- **Packages and configuration.** `EECDataFormats` (`SRothman/DataFormats`), `JetSetup`, `EventSelection`, symlinked into
  `eecdev/CMSSW_15_0_22/src/SRothman/`. One YAML (`configs/default.yaml`, schema `analysis.schema.yaml`) holds every physics
  setting; the package helpers have no defaults, and `test_analysisConfig.py` checks that no tracked parameter falls back to
  `fillDescriptions`. Gen objects come from the Rivet particle level (dressed prompt leptons ΔR 0.1, isolated photons, prompt-
  neutrino MET); gen cuts mirror reco; jets are cleaned against their own level's objects. `selection.levels` picks the levels
  that define written events; both levels are always evaluated in MC.
- **Decisions (user).** Constituent-variation sizes are invented placeholders (`CONSTITUENT_VARIATIONS`; the drop uses
  `seedSalt=1`, so it never shares the JER smearing's seed). Jets near selected objects are flagged (`veto<ch>`), not removed;
  channel X's aggregators skip only X's vetoed jets. Every jet needs >= 2 constituents. Corrections are read from
  `/cvmfs/cms-griddata.cern.ch/cat/metadata/{JME,MUO}/Run3-22EFGSep23-Summer22EE-NanoAODv12/latest/` (the old jsonpog rsync copy
  stopped on 2025-09-23): JES V4, JER JRV2, up/down = SF·(1 ± unc) as in cms-cat nanoAOD-tools-modules PR #32 (possible JME bug:
  `JME_JRV2_SFUncertainty.md`). Muon momentum pf | tuneP | hybrid (PF pT ≥ 200), GE κ_b on MC, high-pT smearing, MUO SFs with
  HLT-matched trigger SFs (provisional, `OPEN_QUESTIONS.md`). Production: one manifest for CRAB and condor, MC and data,
  per-job NANO kept, histograms merged, tags `YYYYMMDD_desc`, GT per sample.
- **Features.** Reco dressing (`fsr`: LeptonFSRProducer, matched to the `slimmed*` original by identical pt/η/φ; `cone`: Rivet-
  like, outside electron footprints, PUPPI-weighted; isolation not recomputed). MuonScaRe port (matches `MuonScaRe.py` to
  2e-16). LHE tables (standard NanoAOD settings). `<ch>Leptons`, MET tables, PV/SV/Rho/GenVtx/GenPart, pileup weights, AK8
  NanoAODv12-style columns with an in-job GloParT re-tag (identical to `nanoAOD_addDeepInfoAK8`), AK4 jets with V4 JEC from
  raw. V4 JEC on the AK8 EEC jets (`PATJetJECProducer`; V4/MiniAOD pt mean 1.001 MC, 0.991 data). E1C `frame: jetAxis`.
  `NANO.md` documents every table.
- **MiniAOD facts** (Summer22EE DY dev files):
  - `slimmedJetsAK8`/`slimmedJetsPuppi` daughters are unweighted packed candidates; Σ(puppiWeight·p) gives the raw pt (AK8
    within 0.17%). `slimmedJetsAK8` has no daughters below pt 170 (`applySubstructure_cff.py`), so the EEC translator's
    `ptMin` is 180.
  - Gen-jet p4 and the sum of its packed daughters differ by up to 2.7e-4 (packing). Reclustered packed gen particles
    reproduce `slimmedGenJetsAK8` within 1.4e-4; PUPPI-weighted packed PF candidates reproduce the AK8 raw pt (median 1.5e-4).
  - GTs (`edmProvDump`): Summer22EE MC `130X_mcRun3_2022_realistic_postEE_v6`; `/Muon/Run2022F-22Sep2023-v2`
    `130X_dataRun3_PromptAnalysis_v1`. DAS `config` queries return no GT. Golden JSONs: pin a dated directory under
    `/cvmfs/cms-griddata.cern.ch/cat/metadata/DC/Collisions22/`.
  - NanoAODOutputModule writes every processed lumi; in run 360458 no lumi spans two files. Summer22EE DY MLM files hold
    ~20k events (731 to 2279 seen); a job's histogram file is ~56 MB with `default.yaml`.
  - Summer22EE MUO trigger keys: `nominal` = DATAeff/MCeff; `stat`/`syst` are absolute; `muon_HighPt.json.gz` HLT keys have
    no DATAeff/MCeff (the high-regime trigger term uses the `muon_Z` key `..._DEN_CutBasedIdGlobalHighPt_and_TkIsoLoose`).
  - About half the muons in PTLL-400to600 have pT > 200 GeV.
- **Traps.**
  - genreflex (15_0) rejects explicit `std::array<double,N>` selections.
  - PyROOT: `m.passed(enum)` resolves to `passed(uint64_t)`; use `selectors() & (1 << int(enum))`.
  - `edmConfigDump` has no `__file__` (use `inspect.currentframe().f_code.co_filename`); `cms.InputTag('').value()` is `'""'`;
    singleton `SimpleCandidateFlatTableProducer` rejects `cut`.
  - `GenParticles2HepMCConverter` needs `PDTRecord` (`SimGeneral.HepPDTESSource.pythiapdt_cfi`).
  - The reference `MuonScaRe.py` non-nested path is broken; call it with jagged arrays.
  - `setP4` on a pat::Jet copy keeps the MiniAOD JEC levels; use `correctedJet("Uncorrected")` + `scaleEnergy`.
  - `updateJetCollection` refuses `jetCorrections=None` with taggers; the GloParT tag infos need GeometryRecoDB,
    MagneticField and TransientTrackBuilder; `PFJetIDSelectionFunctor::operator()` is not const (stream modules only).
  - The data JEC compound key has a `run` input.
  - E1C rest-frame angles are badly conditioned for boosted light jets (a 6e-8 change of the jet four-vector moved one jet's
    E1C by 0.19): never recompute E1C downstream from float NANO jets.
  - A scram mutation that does not compile leaves the stale binary in place: redo it.
  - LPC: the `condor_*` wrappers have no shebang (run via `sh`); `condor_rm -constraint` needs `-name <schedd>`; in `condor_q`
    the cluster ids precede `-af`; schedds do not mount `/cvmfs/cms-griddata` and inputs transfer only at job start, so the
    job inputs are snapshotted at submission. CMSSW's uproot needs `handler=uproot.source.xrootd.XRootDSource`. `EECs/build`
    has symlink loops (the tarball skips it). CRAB needs `crab createmyproxy`; its sandbox omits the symlinked packages'
    `interface/` dirs, which is harmless (no header is read at run time).
  - `GenWeightsTableProducer` warns about `LHERunInfoProduct` at beginRun; the Runs sums are still correct.
- **First ZX_test production** (`20261113_zxtest`): five unbinned observables, empty aggregation; ~1 kB NANO per input event
  with constituents; max RSS 2.34 GB (CRAB `maxMemoryMB` 3000). The columnar framework moved to `analysis/`.

## 2026-11-14 ZX_test production `20261113_zxtest`: CRAB outcome, merge, sample plots
- Merged (`merge.py`; MC sums from the Runs trees): ZZ 17/17 jobs (genEventCount 4,043,040 = DAS), WZ 79/79
  (26,722,782 = DAS), TT 229/232 (73.3M of 74.3M), DY 589/613 (253.9M of 264.4M). TT and DY merged with
  `--allow-missing` (user decision).
- TT 17, 112, 223 fail deterministically: an AK8 jet with MiniAOD pt < 170 (daughters dropped) whose raw pt (326.8 in
  two inspected events) gives V4 pt ≈ 348.45, so `PATJetToEECJetProducer` throws. Open item in `TODO.md`.
- Grid traps seen with this task:
  - Stage-out to T3_US_FNALLPC from T2_CH_CSCS never succeeded (FTS HTTP 500, exit 60328; 0 of 613 DY jobs finished
    there), while 565 finished at T1_US_FNAL. Blacklisting T1_US_FNAL for an input problem pushes DY jobs to CSCS, the
    only other disk replica, so they cannot finish.
  - Some DY input files fail to open at FNAL (`cmsdcadisk.fnal.gov`, exit 8028) on every retry (up to 15).
  - Jobs at T3_US_FNALLPC ran 18-21 h (about 45% CPU efficiency) and hit the wall limit (exit 50664); about 2 h at T1.
  - CRAB caps `--maxmemory` at 5000 MB per core; TT 176 (4.7 GB peak, killed at 3000) finished at 5000.
  - A second `crab resubmit` on a task right after one still being processed returns HTTP 500.
- Sample plots (area-normalised, no cross sections yet): `~/nobackup/boostedV/plots/20261113_zxtest/` via its
  `make_plots.sh` (60 plots: kinematics, E2C by jet pT, E1C θ/φ/maps in the lab, helicity and CS frames). m_SD shows the
  W/Z peaks in WZ/ZZ and none in DY; the E2C peak moves to smaller ΔR with jet pT.

## 2026-11-14 Dilepton pT cut and back-to-back jet selection
- `pairPtMin` (dilepton channels): the chosen pair (closest to m_Z) must have pt >= pairPtMin, no fallback to another
  pair. ZX_test: 150 GeV at reco and gen. 2000 inclusive DY events: 8 written instead of 513, exactly those with a reco or
  gen Z above 150 GeV. Expected kept fractions (from `20261113_zxtest`): DY 0.5%, TT 2.5%, WZ/ZZ about 5%.
- `backToBack` (per channel; plan and user decisions: `backToBack_plan.md`): leading non-vetoed jet with Δφ > 2.8 and
  pt asymmetry < 0.3 against the channel's object, else the channel fails; only selected jets are written. Nominal jets
  only: validation rejects it with jet variations, for leptonMET channels and for singleObject with nMin 0.
- Validation: core and module unit tests (8 mutations caught), config tests (3 wiring mutations caught); disabled gives
  a byte-identical process dump to before (default MC and data, ZX_test). `JetSetup/test/validation/checkBackToBack.py`
  on enabled vs disabled runs: PTLL-400to600 431/517 events kept, 809 jets and 4045 (jet, EEC table) pairs identical to
  the recomputation, 903 other columns unchanged; inclusive DY 3/8. `--mutate` (dPhiMin + 0.1) fails it.
- Size: the PTLL-400to600 NANO goes from 13.4 to 9.4 MB. Every NANO carries a fixed 2.5 MB ParameterSets tree.

## 2026-11-15 Second-production manifest, ZX_test note, bvana back-to-back regions
- Manifest `production/samples_zxb2b.yaml` (ZZ/WZ -> 2l2q powheg, DY MLM PTLL-200to400/400to600/600; ~360 jobs), not
  submitted. Local timing with ZX_test: 28 s start-up, 5 ms/event (inclusive DY), 42 ms/event (PTLL-400to600), peak RSS
  1.9 GB; back-to-back adds ~0.5 ms/event although the jet chain now feeds the event filter.
- Note `notes/zxtest_AN/zxtest_AN.tex` (CMS-AN style) on every step of ZX_test. Cutflow on one file per sample from a
  loose variant (pairPtMin 0, backToBack off) plus `make_cutflow.py`, which reproduces the B2B flags exactly. Written
  fractions: ZZto2L2Q 0.30%, WZto2L2Q 0.51%, PTLL-binned DY 30-48%. ZZto2L2Q passes the reco Zmumu/Zee flags in only
  7.5%/5.6% of events: "2L" probably includes taus (to check in the generator cards).
- bvana regions: with B2B columns, step `backToBack` (B2B<ch>) after `channel`, and the jets are those with b2b<ch>.
  On the PTLL-400to600 test NANO it removes 2-3 events per region (written for another channel or level) and matches the
  B2B counts exactly. Synthetic test with mutations (flag ignored, veto jets used) caught; the uproot comparison now
  sums float32 genWeights in float64 (it failed by 5e-4 on weighted samples).
- 2026-11-15 (later): ZX_test note second pass. Citations: 16 papers checked against the arXiv API; MUO and EGM POG pages
  read on local copies (`~/nobackup/cms-wikis`); JME/LUM/XPOG pages only checked to exist (SSO). CMS-DP-2024-065 (quoted
  in our MuonScaRe comments) is not found on CDS and not cited. New facts from the POG pages: MuonScaRe was derived for
  tight, isolated muons in [26, 200] GeV (we apply it to all muons); Run-3 MiniAOD noIso MVA electron IDs include isolation
  in the barrel (our columns are affected); EGM recommends Run-3 electron scale/smearing (not applied). High-pT smearing
  factor for 2022 postEE is 0.32 (|eta| < 1.2) / 0.46, as implemented. The note now has an explicit order-of-operations
  section (muons, electrons, gen leptons, reco and gen jets) with a table of what each cut sees.

## 2026-11-15 Human review 1 of the ZX_test note: flags, JER order, frames, gen-jet flavour
Plan and decisions: `notes/zxtest_AN/review1_plan.md`.
- Flags: `<ch>B2B` = `<ch>Sel` AND a back-to-back jet; `<ch>` now ANDs it (the old `B2B<ch>` column and `<ch>B2BFilter`
  are gone). bvana: the region's `channel` step is the whole selection (no `backToBack` step).
- ZX_test: pairPtMin 200 (= jet pt cut), jet ID tight + lepton veto (idMask 3), translator ptMin 200, new E1C
  `jetProjective`. bvana boosted region: jet pt > 200, no dR(jet, Z) cut. The cross sections first given by the
  analysts were 13 TeV values and were withdrawn the same day; `analysis/xsec.yaml` is all null until 13.6 TeV values
  are collected.
- JER now on the pat::Jet (`PATJetJERCProducer`, POG JSON, per-srcIdx seed) before the translator and every jet cut;
  JES variations likewise. `pat::Jet::scaleEnergy` adds a level, so the translator takes the raw pt from
  `correctedP4(0)` (the "Uncorrected" level is no longer level 0). Central `SmearedPATJetProducer` (needs JRDatabase text
  files: AK8PFPuppi JRV2 = links to AK4PFPuppi files, resolution from JRV1) vs ours on 1000 PTLL-400to600 events
  (`JetSetup/test/validation/compareCentralJER*.py`): text and JSON payloads identical at all 2180 jets; 2124 gen-matched
  factors equal to 1.3e-7; 56 unmatched jets with z widths 1.09 (ours) / 1.04 (central). The central output is pt-sorted.
- GT 130X_mcRun3_2022_realistic_postEE_v6 has AK8PFPuppi JEC `Summer22EE_AK8PFPuppi_offline_v2` and JER
  `..._offline_v1`, not V4/JRV2, so central MiniAOD tools would need sqlite/text payloads. V4 MC AK8PFPuppi: L1FastJet,
  L3Absolute and L2L3Residual are 1 (2000 random points); only L2Relative acts. JME also ships `jetid.json.gz`
  (AK8PUPPI_Tight/TightLeptonVeto), not yet compared with `PFJetIDSelectionFunctor`.
- JER before the 180 cut made jobs fail: MiniAOD jets without daughters (pt < 170) smeared above 180 in 14/10508
  PTLL-200to400 events (1 above 200). User decision: translator at 200, such jets kept without constituents with a
  LogWarning, and they block the back-to-back selection when they would lead (`leadingEmptyJetPt`).
- Regression against HEAD (separate CMSSW area) on 1000 PTLL-400to600 events: 388 reco / 420 gen jets in both; all 75/8
  columns identical except rawPt (64 jets, <= 1 float ulp, from the float JEC factors of the extra level); E2C and E1C
  entries identical except jetAxis/jetHelicity of the jets with pz < 0 (182 reco, 199 gen), as intended.
  `checkUnbinned.py`: helicity/CS have 4-18 entries per table above the 1e-4 coordinate tolerance (max 6e-4), the same
  entries with HEAD code and HEAD checker, so pre-existing (probably float32 inputs boosted into the rest frame).
- Frames: jetAxis/jetHelicity x now toward the beam on the jet side (as CS); jetProjective: theta = dR,
  phi = atan2(-s dphi, s deta), s = sign(pz), equal to jetAxis phi near the axis (unit test both signs).
- Gen jets: NanoAOD-style flavour (HadronAndPartonSelector + JetFlavourClustering R 0.8) and the closest hadronic W/Z/H
  within 0.8 with its quark/gluon daughters in the jet (`EECGenJetMCTableProducer`).
- ZZto2L2Q / WZto2L2Q: the leptonic Z is ee/mumu/tautau in thirds; 54% of Z->ee/mumu have m_ll < 40 GeV (gamma*).
- Other analyses' back-to-back (read in the PDFs): CMS JES (1607.03663 Sec. 3.2) |dphi(Z, jet1)| > 2.8 and
  alpha = pt2/ptZ < 0.3; CMS SMP-20-010 (2109.03340 Sec. 4) leading jet with dphi > 2 and asymmetry < 0.3.
- validateJets_cfg.py: recluster specs copied the reco jec/retag blocks; now dropped (retag needs a GlobalTag).

- Cutflow v3 (`cutflow_zxtest/v3`, 7 samples): ZZ efficiency is dominated by ptll >= 200 (gen mumu 7.69% -> 0.26%);
  gen breakdown: mumu flavour 33.2%, two accepted leptons 9.0%, window 7.60%, ptll >= 200 0.258%. Jet-step loss in
  DY PTLL-200to400 (reco mumu, -39% after ptll): no jet >= 200 7%, then the ID step removes the leptons' own AK8 jet
  (410 of 415 lost jets overlap a selected muon; ZZ 17/17), dphi 15%. Gen-jet boson columns match a GenPart
  recomputation on ZZ/WZ (0 mismatches; radius 0.6 gives 17/39).
- JME docs (6 sites) mirrored to ~/nobackup/cms-wikis/jme-docs (SSO needs Kerberos + OTP; `sso_login.py`).
- JME review (`notes/zxtest_AN/jme_review.md`, from the local JME docs): compliant JEC V4/JER JRV2/PUPPI/MET-filter
  list; missing the mandatory Run 3 jet veto map (AK4-based event veto); CMSSW_15_0_22 `PFJetIDSelectionFunctor`
  RUN3 PUPPI TightLepVeto keeps NHF < 0.90 (unreachable else-if), 2 of ~69k |eta|<2.4 jets differ from `jetid.json.gz`;
  ECAL bad-crystal filter rerun for 2022 prompt era; payloads read from `latest/` (unpinned).
- JME follow-up implemented (user decisions): `jetVetoMap` flag (`JetVetoMapFlagProducer` on V4-corrected AK4 PUPPI;
  agrees with an FWLite recomputation on 3000 events, 69/1000 and 42/2000 vetoed); jet ID from `jetid.json.gz`
  (`JetId.h`, 0/395 mismatches; 6 mutations caught); `ecalBadCalib` rerun (crystal 838871812; probe with a present
  crystal flags exactly its 5 events); CAT paths pinned; eras `Run3, run3_nanoAOD_pre142X` from `inputs.eras`
  (needed for the calo geometry: no CASTOR) — NANO output identical with and without them. Soft-drop mass and MET
  flagged as future work.

## 2026-11-15 to 11-20 ZX_test-era productions (summary)
Compacted on 2026-12-01 (submissions, status and merges); the full entries are in `git show bb0bf98:simulation/JOURNAL.md`.
None of these productions is on EOS any more; their manifests are in `archive/simulation/production/`.
- `20261115_zxb2b` (`samples_zxb2b.yaml`: ZZ/WZ -> 2l2q powheg, DY MLM PTLL-200to400/400to600/600; boostedV 3d1c550,
  EECs ef60354, EventSelection 75644f1, JetSetup 9f87b81; 5 CRAB tasks, 374 jobs). Before submitting, the jetProjective
  phi convention was checked with tilted particles (fixing s = +1 fails all 12 pz < 0 jets). Failed: ZZ 149/149, WZ
  47/47, DY 72/74, 37/50, 26/53 (8001, plus one 8028 and one 60328). The 8001s are `PATJetToEECJetProducer/'jetsRecoRaw'`:
  "This PAT jet was not made from a JPTJet nor from PFJet." `slimmedJetsAK8` has `dropSpecific = "pt < 170"` as well as
  `dropDaughters` (`applySubstructure_cff.py:210-211`), so the no-daughter jets smeared above 200 also lack the PF
  fractions that `JetId::bits` reads. Fix (user decisions): jets without PF specific get jetId bit 2 (4) only
  (`kNoPFSpecific`, `JetId.h`), so they fail idMask 1/3 and no longer block the back-to-back selection; the module test
  fails with the old `bits`.
- `20261116_zxb2b`: the same manifest with the fix (JetSetup 66274b8, boostedV 441bae0); dry run 5/5 exit 0 (not covering
  a no-PF jet). The failed `20261115_zxb2b` tasks were left as is.
- `20261117_zxb2bbkg` (`samples_zxb2b_bkg.yaml`, boostedV 85ca453, ZX_test.yaml as in 20261116_zxb2b): 15 CRAB tasks,
  839 jobs, ~300k events/job, base datasets only: TTto2L2Nu, WWto2L2Nu, t-channel 4FS, tW (2L2Nu/LNu2Q/4Q) and s-channel
  single top. Gap accepted by the user: the hadronic antitop s-channel sample does not exist in Summer22EE
  (`TBbarto2Q-s-channel` is top only: 3000/3000 events have a top; it would be 4.534 x 0.6741 = 3.06 pb). Cross sections
  then: GEN-wiki 13.6 TeV top-group NNLO values x W BRs, with unverified assumptions on what LNu/2Q refer to
  (`analysis/xsec.yaml` now cites its sources).
- `20261119_jetfree` (`samples_jetfree.yaml`, ZX_jetfree.yaml, constituents only, writeConstituents; boostedV 4c06175,
  JetSetup cbc4715, EventSelection 702da98, EECs 2657c4b; jobs DY 400-600 18, DY 600 19, WZ 47, ZZ 149, qq->ZH(bb) 7;
  dry run: memory <= 1.9 GB, longest test job 802 min (ZH); ~55.7 kB per written event). WZ jobs 2, 17 and 19 failed all
  attempts (8001, `EventEECJetProducer/jetsGenEvtAllRaw`) on dressing photons whose pt packs to 0 (events
  1:9001:6318081, 1:19230:13499399, 1:15698:11019348; fix: *2026-11-19 Jet-free production: zero-pT dressing photon
  failure, fix*). Final state WZ 39/47, ZZ 146/149, ZH 7/7; superseded by `20261119_jetfreefull`, not merged.
- `20261119_jetfreefull` (2026-11-20): DY 200-400 285/286, 400-600 175/180, 600+ 181/186, ZH 7/7; WZ 44/47 and ZZ
  148/149 still running. User: small numbers of failed jobs are accepted. DY and ZH merged with `--allow-missing`:
  eventsWritten DY 2013713 / 1510322 / 1476708, ZH 44264. Produced without the extra-jet veto.
- In every CRAB dry run the FJR "Process element not found" and `cling::AutoLoadingVisitor` messages are harmless, and
  CRAB's runtime estimates (from ~11-event test jobs) are meaningless.

## 2026-11-16 W neutrino reconstruction (leptonMET channels)
- Plan: `neutrinoReco_plan.md`. Neutrino reconstruction is its own module (`WMassNeutrinoProducer`, `ZeroPzNeutrinoProducer` =
  `NeutrinoProducer<Strategy>`; contract in `EventSelection/README.md`), the boson is `LeptonNeutrinoBosonProducer`
  (lepton + neutrino) at reco and gen. `LeptonMETSelector` no longer produces `boson`; `bosonTag()` (eventSelection_cff.py)
  gives the boson input for tables and back-to-back. New table `<ch>Neutrino` with `status`; `channels.<ch>.neutrino`
  required for leptonMET channels (default.yaml: `WMassNeutrinoProducer`, wMass 80.3692, PDG 2025 world average, user-given).
- MET corrections stay future work: MET = `inputs.met` (`slimmedMETsPuppi`) / `genParticleLevel:mets`.
- Tests: `wMassNeutrino` unit tests (4 mutations each fail a test: larger |p_z|, complex -> 0, wrong cos sign, repeated-root
  status), module tests of the three producers, `test_analysisConfig.py` 38 passed.
- Validation vs the LHE neutrino (`EventSelection/test/validation/plotNeutrinoPz.py`, plot `plots/neutrino_pz_WZtoLNu2Q_powheg.png`;
  WZtoLNu2Q_powheg, first 8000 events of one file, default.yaml W channels; LHEPart is empty for the pythia-only WZ_pythia8).
  Reco (709 events): status 1 n=290, median(reco-true p_z) -3.6 GeV, 68% of |reco-true| < 101 GeV, smaller-|p_z| root closer
  to the truth in 57.9%; status 3 n=419, median 5.3, 68% < 81.5 GeV. Gen (699): status 1 n=445, 53.9% closer root; status 3 n=254.

## 2026-11-16 MET corrections (PUPPI MET, Summer22EE)
- Plan and sources: `metCorrections_plan.md`. User decisions: JER propagation yes; XY yes (switch); muon propagation yes (switch);
  JEC/JER variation propagation and electron/photon propagation deferred (TODO.md).
- Modules (JetSetup): `PATMETType1Producer` (raw MET - sum (p_T full - p_T L1) over AK4 PUPPI jets, muon-subtracted;
  `jetsetup::type1Shift` in `METTools.h`), `PATMETXYCorrectionProducer` (`met_xy_corrections`), `PATMETMuonShiftProducer`;
  `METUtil.h::withMETP4` keeps the Raw and Type1 levels (pat::MET stores them as packed shifts from the default p4: setP4 alone
  moves them; packing error ~1e-4 relative). Wiring `_metCorrections` (eventSelection_cff.py): `metType1Jets`, `metType1JetsJer`,
  `metType1`, `metXY`, per suffix `correctedMET`; `metLabel(..., process)` picks the last one; YAML `selection.reco.metCorrections`
  (default.yaml: apply, no muon propagation because default muonCorrections are off; ZX_test.yaml: apply false, so the running
  production configuration is unchanged).
- Tests: `type1Shift` unit tests; module tests of the three producers; 7 mutations each fail a test (cut on L1 pt, sign, muon
  shift sign, isPFMuon, data as MC, no JER, no EM cut); `test_analysisConfig.py` 39 passed (wiring, switches, loader checks).
- Validation (`test/validation/validateMET_cfg.py`, `checkMET.py`, 2000 DY MC and 2000 Run2022F events): the module equals an
  independent FWLite + correctionlib recomputation of the V4 Type-1 and XY MET to 1e-5 GeV (MC and data);
  MC closure: Type-1 from the stored production factors vs `slimmedMETsPuppi` 8e-3 GeV in 2000/2000 events (the first version
  used `pat::Jet::jecFactor(level)` as a raw-to-level factor and failed by 30 GeV: it is the factor from the level to Uncorrected);
  data closure: 5/2000 events differed by 1-20 GeV. Cause (4 events): muon-dominated jets whose standalone-only PF muon has unset packed flags (`pat::PackedCandidate::isStandAloneMuon` false) while `slimmedMuons` says isStandAloneMuon: production subtracts the muon, the jet falls below 15 GeV after JEC and drops out. Kept jets all had tracker-type muons. Fix: also subtract daughters that are the source candidate of a `slimmedMuons` muon with isGlobalMuon or isStandAloneMuon; data closure 1999/2000, MC 2000/2000. Subtracting every |pdgId| 13, PUPPI-weighting the muon or a full-jet pT > 15 cut are worse. Rest: one event whose production p4 and Type1 level disagree by 11.8 GeV (TODO.md). The Production code (runMETCorrectionsAndUncertainties.py, PATJetCleanerForType1MET, PATPackedCandidateProducer) was read in CMSSW_15_0_22; MiniAOD jets carry no muonSubtrRawPt (NanoAOD adds it with the same packed flags). `pat::MET` also stores a NoShift offset that `withMETP4` zeroes. V4 vs production Type-1 (MC): median 0.013 GeV, 99% 4 GeV,
  max 4.9; XY shift median 0.44 GeV, max 1.0 (MC); JER propagation (MC): median 3.8 GeV, 99% 37 GeV.
- End to end (`eecNano_cfg.py` on 2000 DY events, muon corrections on and propagated): exit 0; on the 53 W-selected events
  `SelectionMET` vs `PuppiMET` median |dpt| 1.9 GeV.
- Muon subtraction vs central NanoAOD (`JetSetup/test/validation/checkMuonSubtraction.py`; Run2022F test file vs the central
  `/Muon/Run2022F-22Sep2023-v2/NANOAOD` file with the same 3 lumis, copied to `~/nobackup/boostedV/testdata/central_nano/`):
  8062 of 8062 `slimmedJetsPuppi` jets (2000 events) match a Nano jet (`Jet` or `CorrT1METJet`, dR < 0.01); with the packed-flags rule
  our muon-subtracted raw pt gives Nano's `muonSubtrFactor` for all of them (max |d| 7.8e-3 = Nano's 6-bit storage, 2108 jets
  with a pdgId 13 daughter). The `+muons` rule of `PATMETType1Producer` differs from Nano on exactly 4 jets (the standalone-only
  muon jets, factor 0.82, 0.89, 1.0, 0.82 vs Nano 0); production's MET dropped those, so central Nano's `muonSubtrFactor`
  has the same blind spot and a Nano-based Type-1 recomputation would not close on them. Not done: the MC file.

## 2026-11-16 Corrupted `slimmedJetsAK8` pt (question for JME/PAT)
- The two ZX_test jets with MiniAOD pt 88/165 GeV are ~340 GeV jets (gen jet, subjets, AK4 jet agree): the stored p4 is scaled by 0.27/0.51, not by any JEC (V4 L2L3 >= 1.06). None in 1.5M AK8 jets elsewhere. Daughters were dropped because of the corrupted pt. Written up in `pog_question_ak8_corrupt_pt.md`.

## 2026-11-17 Alternative jet axes, subjet JEC/JER soft-drop mass, charge/energy correlators
Plan and decisions: `axesPolarimetry_plan.md`; questions: `axesPolarimetry_questions.md`.
- Soft drop recomputed in `EECJetAxisProducer` (`JetSetup/src/Axes.cc`). Against MiniAOD `SoftDropPuppi` (1000 DY
  PTLL-400to600 events):
  - Where the constituent sets agree (2071/2083 jets), the subjets equal the sum of MiniAOD's own packed daughters to
    7e-16, so the clustering is identical.
  - 12 jets differ in subjet membership. All 12 change under packing-size input perturbations (vs 3.1% of the agreeing
    jets): attributed to MiniAOD packing.
  - The soft-drop mass with MiniAOD's subjet JEC factors agrees within 1.7%.
  - V4 AK4 subjet JEC: msd ratio to MiniAOD, median 1.0001. Subjet AK4 JER: pt rms shift 1.7%.
- Axes: SD (production, β=1, z_cut=0.05), trimming, WTA (C/A, kt), recoil, truth. Lab E1C per axis
  (`E1CLab<axis>`). A truth axis falling back to the jet reproduces `E1CLab` exactly.
- Charge (Charge/ChargePt/ChargeEnergy) and energy correlators: sum rules hold to float precision on 300 DY events.
  They are held back in `configs/polarimetryObservables.yaml`.
- 16.8% of charged constituents in DY reco jets have 0 < PUPPI weight < 1.
- Truth ρ from LHE (`analysis/studies/truthRho.py`; unselected LHE NANOs from `configs/lheNano_cfg.py`; 23 ZZto2L2Q, 8 WZto2L2Q
  and 6 DY PTLL-400to600 files):
  - ZZ, leptonic vs hadronic Z: they agree only with both Z on shell (`--both-in-window`). Otherwise, at pT < 50, ρ00
    differs by up to 16σ from the different partner populations.
  - With both on shell and sin²θ_W = 0.2229, all 9 elements agree (pT < 100: χ² 6.3/8).
  - With sin²θ_W = 0.2315, the parity-odd entries disagree (χ² 40/8). The Powheg header says "using mW, mZ. gmu scheme",
    i.e. on-shell sin²θ_W.
  - DY Z+jets, pT 400–500: ρ00 = 0.040 ± 0.007 and 0.044 ± 0.009. That fits between the paper's ρ00/(1−ρ00) ≈ 14%
    (γ ≈ 1.7) and 2–3% (γ ≈ 7) (Fig. 4, figure only; LO MLM vs NNLO, no |y| cut).
- Axis study (`analysis/studies/axisStudy.py`, 16 ZZ + 8 WZ signal files, 2127 reco / 2263 gen truth-matched jets): ρ00
  sensitivity ⟨P₂⟩_T − ⟨P₂⟩_L, paired against the truth axis (0.13 ± 0.01).
  - Jet, soft drop and trimming: consistent with truth (|Δ| ≤ 0.016 ± 0.011–0.017).
  - WTA: −0.070 ± 0.009. Recoil: −0.09 ± 0.02.

## 2026-11-18 Truth-rho details: generator sin²θ_W, selection bias, plain charge weight
Replies in `axesPolarimetry_questions.md`; study files in `~/nobackup/boostedV/plots/axisStudy_20261118` (the scratchpad
with the 2026-11-17 NANOs was wiped, so the inputs were regenerated there).
- Charge weights: only plain `Charge` (E1C and E2C, `DeltaR`). E2CCharge on 395 DY reco jets: Σ w·sym = (ΣQ)²
  exactly, and Σ w·sym·ΔR = Σ_{i≠j} Q_iQ_j ΔR_ij to 1e-5.
- Charged-constituent PUPPI weights (1000 DY events): 16.5% are fractional, with median 0.996; 2.5% have w < 0.9.
- Generator sin²θ_W:
  - Powheg ZZ/WZ `smcouplings.f`: mW 80.399, mZ 91.1876, so 0.22263 (the truthRho default).
  - MadGraph DY header: MW 79.907, so 0.23154.
  - ZZ lep vs had (both on shell, 24 files) at 0.22263: χ²/8 = 16.8 (pT < 100), 6.0, 7.4. At 0.23154: 71.5.
- Hadronic Z at V pT > 200: 93.5% in 66–116 GeV, 77% with both Z on shell. ρ00 does not depend on the window
  definition above 100 GeV.
- Selection bias, hadronic Z (149 production NANOs, channel + matched jet, vs unselected LHE): Δρ00 = −0.145 ± 0.019
  at V pT 200–300 and about −0.07 at 300–600. The acceptance rises by about 15% toward |cos θ*| = 1.
- The `dilepton` type has no lepton veto. Zmumu and Zee overlap: 0 of 429 DY events.
- Source of the bias: `<ch>` includes the back-to-back jet (pT > 200). At V pT 200–300, uncontained symmetric decays
  (ΔR(q,q̄) ≈ 2m/(pT sinθ*) > 0.8) fail it, while asymmetric single-quark jets pass. LHE emulation: ρ00 0.098 →
  −0.25; restored with R = 1.2 merging; the balance and Δφ cuts don't matter; no bias at 300+.
- A two-prong requirement sculpts much more: both quarks in the jet, or m_SD 70–110, give ρ00 ≈ 0.5–1.2 vs truth ≈ 0.1.
  z_cut = 0.1 removes |cos θ*| > 0.8.
- γ*/Z interference (ZZ LHE, leptonic vs hadronic ρ++ − ρ−− in m_ℓℓ bins): the effective A_ℓ ratio runs from −3.0
  (66–81) to +3.9 (101–116), and is 0.00 ± 0.04 for pure γ* (4–40). Window-averaged: 0.95 ± 0.07.
- Correction to the axis study above: it lacked the truth-boson mass window. Low-mass γ* → qq̄ (4–6 GeV) boosted with
  γ ≈ 100 dominated the weights. With the window (23 new signal files, 1728 reco jets), relative to the truth axis
  (0.149 ± 0.007): WTA −0.060 ± 0.005, recoil −0.053 ± 0.007, jet +0.008 ± 0.005, soft drop and trimming +0.020 ±
  0.005 (+0.013 ± 0.001 over the jet axis).
- Extra-lepton veto in the dilepton channels (both flavours, pair excluded by ΔR < 0.01), ZX_test and default.yaml.
  1000 DY events: reco Zmumu 192 → 187, Zee 176 → 174; no overlap.
- ZX_test AN updated (selections, MET, axes, soft-drop mass, observables, samples, cross sections) with Appendix A
  (truth ρ) and Appendix B (axis study, ΔR plots). Build: latexmk in notes/zxtest_AN.

## 2026-11-18 Truth axis: gamma/Z/W/H bosons, hard-process parton fallback
- Rules in `JetSetup/interface/TruthAxis.h`. Status 0 = boson: γ/Z/W/H, last copy in prunedGenParticles, q/g daughter;
  γ only `fromHardProcess`. Otherwise the nearest outgoing hard-process q/g (Pythia status 23, before FSR): status 1
  if its mother is a boson, 3 otherwise. 2 = none.
- MiniAOD (`axisStudy_20261118/truthMatch/checkTruthRules.py`): 3000 ZZ, 3000 WZ and 3000 DY events give the same bosons
  as the old rule; no photon has q/g daughters. Boosted ggH→bb: one H (status 62) per event.
  Outgoing hard partons are status 23, with mother = boson (status 62) for decay quarks.
- NANO, same events as before (`compareNano.py`): status-0 jets and their axes are identical. ZZ: 15 of the 16
  previously unmatched reco jets get status 3. DY PTLL 400-600: all 388 reco jets get status 3.
- Parton masses in the record: 0 for gluons and MadGraph light quarks; Powheg u/d 0.33, s 0.5, b 4.8 GeV.
  `addRestFrame` raises only below 2 m_π, so parton axes must be boosted with a fixed mass.

## 2026-11-18 AN review 2: vertex boundaries, 150 GeV gen jets, extra-jet veto, E1C frame scheme, veto-map occupancy
- **goodVertex:** `|z| <= 24`, `rho <= 2`, exactly the NanoAOD `goodPvCut`. The same applies to `npvsGood` and the MET XY
  vertex count. A boundary module test fails with `<`.
- **Gen AK8 jets:** one threshold of 150 GeV (translator and jet cuts; placeholder), for migrations. The analysis
  jet-pT binnings now start at 150.
- **Extra-jet veto:** `backToBack.extraJetAlphaMax` is mandatory. The event fails if another selected, non-overlapping
  jet has pt >= alpha * pt_V; negative disables it, 0 is the strictest. It is -1 everywhere. Four mutations are each
  caught.
- **E1C frames:** ZX_test writes only lab tables (jet and per axis), projective and CS. Helicity is computed offline
  (`restFrame: {axis: jet, mass: axis}`); `E1CHelicity` was dropped.
- **Veto-map occupancy** (`analysis/studies/jetVetoMapOccupancy.py`, three DY 200-400 files copied with xrdcp; never the EOS FUSE
  mount): events passing a gen channel, 85 409; 5.45% fail the veto. AK8 jets: 4.5% removed; AK4 jets: 6.2%. The
  region eta 1.5-2.0, phi 1.8-2.7 is fully removed.
- **Cutflow regeneration with all processes:** pending the user's go-ahead (long cmsRun jobs).

## 2026-11-18 Truth rho: realistic window, full tables, joint helicities, shape validation, singly-resonant Z->4f
Reply to the Appendix A comments of `notes/zxtest_AN/human-review-2.md`; study `axisStudy_20261118/truthStudy.py`
(outputs in `truthStudy/`, LaTeX rows from `truthStudyTables.py`).
- `truthRho.py --window self|both|leptonic|none` (replaces `--both-in-window`); `leptonic` = leptonic boson in the
  selection's 61.19-121.19 window, nothing on the hadronic one (the truth of the measurement). `--joint`: diagonal of
  the joint helicity density from per-decay projector functions (`spin.helicityWeights`, `spin.jointDiagonal`).
- Frame bug: the fermion was boosted as massless. Powheg quarks have 0.33-4.8 GeV, so hadronic bosons below ~10 GeV
  got wrong angles (l=3,4 chi2 237/16 -> 13/16 with the LHE mass). Bosons in the window: rho00 changes <= 0.004.
- Shape test (`spin.higherMoments`, l=3,4 moments vanish for spin 1; 2D histogram vs `spin.binnedPrediction`): all bins
  pass except the ZZ leptonic Z at pT < 50, caused by singly-resonant Z->4f (m4f within 5 GeV of mZ; 21.5% of that bin;
  the ll pair is not from one propagator). 0.35% of leptonic Z above 200 GeV, absent in WZ.
- PDG 2025 (Table 10.2): on-shell 0.22342(9), MSbar 0.23122(6), effective 0.23154(6). The old 0.2229 row was an
  on-shell guess with mW = 80.385. Lep/had chi2 at pT < 100: Powheg 15.7/8, PDG on-shell 17.5, MSbar 66.7.
- Hadronic Z in window given the leptonic Z in the selection window: 0.94 above 200 GeV.

## 2026-11-18 Cutflow regenerated: all 30 processes, production `20261118_cutflow`
- Condor, one file per sample (first DAS file, all events), `ZX_cutflow.yaml` (from `make_cutflow_config.py`). All 30
  jobs done and merged; NANOs copied with xrdcp to `cutflow_20261118/` (git-ignored). Job tarball libraries and Python
  are byte-identical to HEAD (submitted from a dirty tree; committed afterwards).
- AN: 5 tables (signal/DY/tt/WW, t/s-channel top, tW, qq->ZH, gg->ZH). Some first files are small (DY 400-600: 731
  events, WW 2136); tt/WW/single top keep a few tens of events after ptll >= 200.
- Cleaning step: 3-9% after the trigger, essentially the jet veto map (vertex, MET filters <= 0.75%, ECAL bad calib 0).
  It shows 0% in samples without two prompt leptons, since events failing it are not written.
- ID-step losses are the leptons' own jet: DY 200-400 mumu, 818 of 826 jets overlap a selected muon; ZZ all 15.
- ZZ gen ptll >= 200: 0.19% (0.21% ee) vs 0.26% (0.20%) on the old file, about 2 sigma in mumu.
  `gen_breakdown.py` on the same file: 7.75% -> 0.192%.
- Closure (1000 DY 200-400 events, ZX_cutflow vs ZX_test): make_cutflow's last step equals `<c>` in all four
  level-channel pairs (114, 99, 149, 145). Asymmetry 0.25 / dphi 2.9 change 2-3 / 8-20 events. Removing the jet ID
  changes nothing: failing jets overlap a lepton.

## 2026-11-18 Cutflow final rows from the full productions; LHE and full-production manifests
User decisions: no high-statistics cutflow production (final rows from the completed productions instead); nominal
datasets only; a separate LHE production; QCD/Higgs dR figures with the parton / Higgs truth. Nothing submitted.
- `notes/zxtest_AN/final_rows.py`: <c> counts and weighted efficiencies over all NANOs of a merged production
  (xrootd); asserts that the events passing any flag equal `eventsWritten` (holds for all 30).
  `make_cutflow.py --final` appends them as an "upper bound" block; `make_cutflow.sh` rebuilds all five tables.
- Old productions (20261116_zxb2b, 20261117_zxb2bbkg, 20261117_zh) predate the extra-lepton veto, the goodVertex
  boundaries and the 150 GeV gen jets. Event-by-event on each cutflow input file (`compare_old_new.py`, scratch):
  - reco: new ⊂ old in all four samples checked; old selects 1-3% more (ZZ, DY 200-400, ZH bb); ttbar Zee 5 vs 1;
  - gen: new adds 16% (DY) to 25-44% (ZH bb), so no gen rows from the old productions.
- Reco upper bounds: ttbar ≤ 0.019%, WW ≤ 0.0085%, single top ≤ 0.014% (tW 2l2nu); mostly in Zee for samples
  without two prompt leptons.
- Production tooling: optional per-sample `cmsswConfig` (eecNano_cfg.py | lheNano_cfg.py; condor job.sh arg 9, CRAB
  psetName). lheNano_cfg.py accepts the production arguments, writes an empty histFile, and fills the Runs-tree sums
  with genWeightsTable; its per-event weight tables are dropped (10x the size). Output 147 B/event + 2.4 MB/file
  (ParameterSets). Tests: 5 mutations caught.
- `samples_lhe.yaml`: ZZ (90 jobs), WZ (28), DY PTLL-200to400 (29), 400to600 (18), 600 (19), CRAB, 10 files/job.
  `samples_zxall.yaml`: the 30 samples of zxb2b + zxb2b_bkg + zh with their splitting.
- `axisDeltaR.py --truth vw|higgs|parton` (status 0 in 60-116 / status 0 in 120-130 / status 3); empty files are
  skipped. Regression: vw reproduces the AN dR.md exactly. Unit test with a status-2 jet of 91 GeV (5 mutations
  caught). Parton on 427 DY events: 388 reco jets; WTA is closer to the parton than the jet axis (median 0.021 vs
  0.028 at 400-600), the reverse of W/Z. Higgs: no ZH NANO with axes yet (unit test only).

## 2026-11-19 Jet-free EEC collections (mode event)
`EventEECJetProducer` (one pseudo-jet per event; exact removal of the selected leptons), constituent details table,
`DileptonSelector` `leptonPtrs`, observable `collections:`, manifest `writeConstituents`, `ZX_jetfree.yaml`. Details,
validation and decisions: `simulation/jetFreeEEC_plan.md`, `analysis/SENSITIVITY_JOURNAL.md`.

## 2026-11-19 Jet-free production: zero-pT dressing photon failure, fix
- `20261119_jetfree` status at 18:30: DY tasks complete (18/18, 19/19); WZ, ZZ, ZH running. WZ job 17 failed
  deterministically (exit 8001, both attempts) on event 1:9001:6318081: `EventEECJetProducer/jetsGenEvtAllRaw` found no
  packed match for a dressing photon with pt 2.8e-12 GeV, y 1.95.
- Cause (CMSSW_15_0_22 `PackedGenParticle::pack/unpack`): pt is stored with `MiniFloatConverter::float32to16`, which
  gives 0 below the smallest 16-bit subnormal (2^-24; subnormals are truncated, not rounded), and a zero pt unpacks
  with eta = 0, hence y = 0. The producer already drops src particles with pt <= 0, so such a daughter has no keepable
  counterpart.
- Fix (JetSetup): `jetsetup::packedPtIsZero` (the same converter round trip); such daughters are skipped instead of
  matched. Tests: boundary values (0, 2.8e-12, 0.99 x 2^-24 true; 2^-24, 1.7e-5, 40 false); threshold mutants
  `pt < 5e-8`, `pt < 6e-8`, `pt < 1e-9` each fail it. The failed event reprocessed locally with the fix: exit 0, one
  GenEvtAll jet of 449 particles, its only electrons a collinear soft pair (pt 0.20 and 0.08 GeV, dphi 0.01), not the Z
  leptons.
- Decision (user): keep the running tasks (old code) and merge without the failed job(s) (`merge.py --allow-missing`);
  the fix applies from the next production.

## 2026-11-19 Jet-free collections split per channel
- Before: one event collection removed the selected leptons of every passing cleaning channel. The reco channels are
  not exclusive (channel objects have kinematic cuts only, the vetoes need ID), so both pass in 6 of 132822 DY 600+
  reco events of `20261119_jetfree` (0 at gen, where the tight leptons are a subset of the veto leptons), and those
  lose all four leptons.
- Now (decision: user): one collection `<C><ch>` per cleaning channel, removing that channel's leptons only, produced
  only when its dilepton selection (`<ch>Sel`) passes (`EventEECJetProducer` `requireFlag`), with the recoil
  hemisphere of its own boson (no longer needs a back-to-back channel; `analysisConfig` instead rejects event
  collections without cleaning channels). Tables `<table name><ch>`, EEC prefix `<C><ch>`. `20261119_jetfree` keeps
  the old layout; the next production picks this up.
- Tests: wiring (`test_analysisConfig.EventCollections`: per-channel leptons, flag, recoil boson, table and EEC names)
  caught 5/5 mutations (all channels' leptons, no requireFlag, Zmumu recoil for Zee, table name without channel, empty
  cleaning check off); module test of `requireFlag` (flag true: 1 jet, false: none) caught ignoring the flag.
- End to end, 500 dev DY PTLL-400to600 events (215 written): each of the four collections is filled exactly in the
  events where its channel passes (reco Zmumu 104/104, Zee 99/99; gen 104/104, 107/107); no selected lepton (208 muons,
  198 electrons) has a constituent within dR 0.01 and 20% in pt in its own channel's collection.

## 2026-11-20 Extra-jet veto on for future productions
- User decision (Q4 of `analysis/E2C_NEXT_QUESTIONS.md`): `backToBack.extraJetAlphaMax: 0` (any extra AK4 jet vetoes)
  for the four enabled channels of `ZX_test.yaml`; `ZX_jetfree.yaml` regenerated. `ZX_cutflow.yaml` and `default.yaml`
  unchanged (-1). Extra-jet cuts unchanged: pt > 20, |eta| < 2.4, dR > 1.2 from the jet, 0.4 from the leptons (Q6).
- Check (cmsRun, 1000 dev DY PTLL-400to600 events, writeConstituents=1, old vs new ZX_jetfree): Selection_Zmumu
  187 -> 81, Selection_Zee 174 -> 74, GenSelection_Zmumu 214 -> 89, GenSelection_Zee 205 -> 82.
- `20261119_jetfreefull` was produced without the veto.

## 2026-12-02 Vpol_tt_semi full-sim pilot: 2024 config, JetPhi JEC input, jet skim
- Config `configs/Vpol_tt_semi_pilot.yaml` (hand-written, RunIII2024Summer24 MiniAODv6, GT
  `150X_mcRun3_2024_realistic_v2`, era `Run3_2024`): Wmunu/Wenu leptonMET (tight cut-based ID + PF iso, loose vetoes,
  pT > 27/33, no MET/mT cut; IsoMu24|Mu50|CascadeMu100|HighPtTkMu100, Ele30_WPTight|Ele115|Photon200), at reco and gen;
  AK8 Reco (175 GeV, all constituents, softDrop/WTA/truth axes, GloParT 3 and ParticleNet (+MD) read from MiniAODv6, no
  retag) and Gen (150 GeV, constituents); AK4 with UParT; GenPart, GenHadV, PS/LHE weights, pileup weights. 2024
  correction files pinned (JME 2026-07-16 V5/JRV2, MUO 2026-06-18, EGM 2026-12-01, LUM 2026-04-15); no 2024 MET XY
  (none published) and no high-pT muon regime (`Vpol_tt_semi_QUESTIONS.md` 2, `OPEN_QUESTIONS.md` JME 4).
- The 2024 compound JEC (AK4 and AK8, MC and data) has a `JetPhi` input (phi-binned L2Relative, up to 5% in ~2% of
  (eta, phi)). JetSetup: `jetsetup::isJecInput`/`jecInput` (JetA, JetEta, JetPhi, JetPt, Rho, run) used by
  `PATJetJECProducer`, `PATMETType1Producer` and the `EECJetAxisProducer` subjet JEC. Tests: `test_jettools` [jec]
  (name mapping) and a `PATJetJECProducer` module test with the 2024 key at two mirrored phis (factors differ by > 1%);
  mutations phi->eta in `jecInput` (both tests fail) and in `PATJetJECProducer` (module test fails) were caught. On the
  test output, `RecoJet`/`AK4Jet` `jecFactor` equals correctionlib with JetPhi to < 1e-7 (53 and 280 jets; 2 and 5 of
  them change by > 0.1% if phi is set to 0). The AK4 PUPPI L1 is still identically 1 (subjet JetA = 0 stays valid).
- `selection.jetSkim` (new, optional): `[{level, src, cut}]`, one `CandViewSelector` filter path per entry
  (`jetSkimPath<i>` = [lheGate +] filter + anySelectedFilter), output `SelectEvents` = their OR; gen entries skipped in
  data. `test_analysisConfig.test_jet_skim` caught both mutations (gen entries kept in data; AND instead of OR). Pilot:
  `slimmedJetsAK8` or `slimmedGenJetsAK8` with pt > 180 and |eta| < 2.5. On 400 TTtoLNu2Q events: 174 written without
  the skim, 40 with it, and all 27 unskimmed events with a corrected reco or gen AK8 jet above 200 GeV are kept.
- Local tests, 400 events each (first file per dataset, via AAA): written fraction TTtoLNu2Q 10%, Mtt-700to1000 28%,
  TTto2L2Nu 4%, TTto4Q 0%, tW(LNu2Q) 9%, t-channel 3.5%, W PTLNu-200/600 52%/69%, DY PTLL-200/600 29%/21%,
  WWtoLNu2Q 2%, WZto2L2Q 1%, QCD PT-470to600 MuEnriched 0.25%. Size 4.7–7.6 kB per written event on the samples
  with > 80 written events (constituents 30–40% of it; HLT bits ~25%). CPU ~6.5 ms per input event (TTtoLNu2Q, 200 vs
  400 events) after ~15 s start-up; max RSS 1.8 GB. Validation of the TTtoLNu2Q output (40 events): every event has a
  W channel and an AK8 jet; constituent rows = nConstituents and their vector pT sum = raw jet pT (median 6e-4, PUPPI
  weighting); GenPart has 2 last-copy W per event with 2 quark + 2 lepton daughters, b quarks from tops, GenHadV found
  in all (mass median 80.3); neutrino (status 1/3), SelectionMET; GloParT, ParticleNet(-MD), UParT scores in range;
  PSWeight 4, LHEScaleWeight 9, Pileup_weight present. `particleNet_WVsQCD` is -10 for some jets (MiniAOD default).
- Manifest `production/samples_Vpol_tt_semi_pilot.yaml` (condor, `/store/user/srothman/boostedV`): 20 samples, the
  first <= 2% of the files of each, ~400k events per job, 178 jobs, ~70M input events; projected output ~75 GB.
- Submitted as `20261202_vpolttsemi-pilot` (eef3c38, JetSetup 5a2d1e4; 178 condor jobs) and removed after ~10 min: job 3
  of DYto2L-2Jets_PTLL-600 failed (exit 65) in `WmunuMuonSFTable`: "term id (pt 1.3988, eta 1.62091): Index below
  bounds". Cause (reproduced on event 1:34879:142895998, file .../120000/0e10b6b5-...root): with `dressing: fsr` the SF
  producer matches the dressed lepton to the nearest same-charge muon within dR 0.5 (`_matchDR`), here a 1.4 GeV
  tracker muon at dR 0.099 instead of the selected 43 GeV muon. The `objectTables` columns use the same matching, so
  ZX_careful productions with fsr dressing can carry another muon's detail columns in rare events (code finding, not
  fixed). Pilot config now `dressing: none` (dR 0.1 matching, selected muon = MiniAOD muon): the event then gives
  SF 1.027 for the 43 GeV muon; the TTtoLNu2Q 400-event validation passes unchanged. Resubmission under a new tag.
- Resubmitted as `20261202_vpolttsemi-pilot2` (boostedV 1985bdd, JetSetup 5a2d1e4), 178 condor jobs on lpcschedd4
  (clusters 5116802–5116821, one per sample; `work/20261202_vpolttsemi-pilot2/<sample>/condor.json`), outputs
  `/store/user/srothman/boostedV/20261202_vpolttsemi-pilot2/<sample>/`. The killed tag `20261202_vpolttsemi-pilot` left
  only its `cmssw.tgz` on EOS (2 MB; not deleted). First finished jobs (WWtoLNu2Q 4, 9–12, ~388k input events each):
  CPU 43.7–45.0 min (6.8 ms per input event), wall 46–55 min (AAA reads), 3.0% written, 50 MB per job: 4.1 kB per
  written event, 0.125 kB per input event. No failures in the first hour.

- 2026-12-04: `TTtoLNu2Q_Mtt-700to1000` (5116803, 19 files) and `TWminustoLNu2Q` (5116806, 15 files), one job each,
  still running after 39.5 h at 12% and 3.6% CPU efficiency (16.3k and 4.9k s CPU). Their files have no FNAL replica
  (rucio: tW⁻ only RAL/RWTH/DESY disk, m_tt Florida/PIC); a bulk xrdcp from the LPC read 7.6 and 41 MB/s, so the
  cmsRun remote reads are the bottleneck. Killed on the user's request and resubmitted one file per job
  as `20261204_vpolttsemi-pilot3` (`--allow-dirty`: analysis/AN changes only, simulation/ unchanged since 1985bdd;
  same input files), clusters 5138258 (19 jobs) and 5138259 (15 jobs) on lpcschedd4. Rule added to CLAUDE.md and the
  cms-production skill: parallel short jobs, one file per job without a US disk replica.
- pilot3 done (2026-12-04): all 34 jobs exit 0. m_tt 19 jobs, wall 61–193 min, CPU 8–36 min (17%); tW⁻ 15 jobs, wall
  84–362 min, CPU 3–14 min (4%: remote reads). Merged and staged, 0 missing: TTtoLNu2Q_Mtt-700to1000 136133 written,
  genEventCount 497114 (= DAS sum of the 19 files), genEventSumw 1.645e8; TWminustoLNu2Q 42084 written, genEventCount
  447899 (= DAS), genEventSumw 1.612e7. Outputs `/store/user/srothman/boostedV/20261204_vpolttsemi-pilot3/<sample>/`.

## 2026-12-06 Dressed leptons matched through their source lepton
- Fix of the 2026-12-02 code finding (dressed lepton matched by dR 0.5 to another muon). The selectors now also put
  `leptonPtrs` (LeptonMETSelector; DileptonSelector had it) or `objectPtrs` (SingleObjectEventSelector), pointers into
  the channel's object collection index-aligned with `leptons`/`objects`. `MuonSFProducer` and the object extension
  tables read them (`storedObjects` read the collection itself) and replace a dressed lepton (`CompositePtrCandidate`)
  by its daughter 0, the undressed lepton (`evsel::undressed`), before the unchanged same-charge nearest-object
  matching; `matchDeltaR` is 0.1 in every dressing mode (`_matchDR` removed). No new YAML parameter. `triggerMatched`
  is also evaluated on the undressed lepton, as the SF producer's trigger matching already was.
- Tests: `MuonSFProducer` and `MuonExtensionTableProducer` cases with a dressed lepton whose direction a 40 GeV photon
  moved nearer a softer same-charge muon than its source (and an undressed row); `triggerMatched` with the dressed
  direction 0.19 from the bare muon; `leptonPtrs`/`objectPtrs` index checks in the selector tests (leading object at
  index 1); `test_analysisConfig` checks the inputs and dR 0.1 for none and fsr. Mutations caught: no unwrap (both new
  matching tests), last daughter instead of 0 (both), no unwrap in the SF or the extension producer only (the
  respective test), dressed direction for `triggerMatched`, `ptrAt(0)` in LeptonMETSelector and in
  SingleObjectEventSelector, no `objectPtrs`, and the three cff wirings (`leptons` input, dR 0.5 with dressing,
  `objects` for singleObject). `scram b runtests` 17/17, `test_analysisConfig` 51 OK.
- Validation, PTLL-400to600 Summer22EE, 1000 events, `default.yaml` plus `storedObjects: [vetoMuons, tightElectrons]`:
  `dressing: none` NANO (1925 branches) and the 520 histograms are identical to the pre-change build; the `fsr` NANO
  differs from the pre-change fsr output only in one `ZmumuLeptons_triggerMatched` (event 11479223, bare 106.4 GeV muon
  dressed to 132.9: False -> True; in the MiniAOD the bare muon is 0.0003 from an IsoMu24 last-filter object, the
  dressed direction ~0.11). No object match changed in this sample. `triggerMatched` of the 756 rows paired by
  `undressedPt` with the `none` run (27 dressed) agrees in all. Independent check (FWLite,
  no dressing links): for all 1677 lepton rows the source is the unique same-charge corrected muon or electron whose p4
  equals the dressed p4 or the dressed p4 minus one `leptonFSRphotons` photon (70 rows dressed), and its pt equals
  `undressedPt`; the Zmumu/Wmunu SF columns equal those of the `none` run in all 216 events with the same muons.
  `cone` runs without error.
- Original failure (DY PTLL-600 event 1:34879:142895998, pilot config with `fsr`): the pre-change build fails as in
  production (`term id (pt 1.3988 ...)`); now `WmunuLeptons` pt 80.28 (dressed with its FSR photon), `undressedPt` 43.246,
  `WmunuMuonSF_nominal` 1.0265 and `triggerMatched` True, equal to the `dressing: none` run; same `undressedPt` for
  the `VetoMuons` row. `NANO.md` (stored objects, lepton details) still describes the old matching.

## 2026-12-17 Vpol_tt_semi WP4: unskimmed tt̄ and QCD multijet NANO
Two condor productions for `planning/wp4.md` (user decisions 2026-12-17: 20 unskimmed MiniAOD files; the QCD pilot
of card C), CMSSW_15_0_22, GT `150X_mcRun3_2024_realistic_v2`, no constituents. Code: boostedV f5f78ef; submodules
EECDataFormats 19fd846, EECs cf3ca86, EventSelection 5d0a689, JetSetup 5a2d1e4 (`provenance/submission_0.txt`).
- **`20261217_vpolttsemi-wp4noskim`** (`samples_Vpol_tt_semi_wp4noskim.yaml`, config `Vpol_tt_semi_wp4noskim.yaml` = the
  pilot config without `jetSkim`): `TTtoLNu2Q`, 20 files (list `wp4_noskim/TTtoLNu2Q.txt`), one file per job, cluster
  86859230 on lpcschedd6. 20 of 20 jobs exit 0, 12.7 CPU-h in all (41 ms per event; the login node measured 20.5).
  Merged: genEventCount 884 400 = 20 × 44 220 (DAS), eventsWritten 394 404 (44.6%; known answer 44.7%).
- **`20261217_vpolttsemi-wp4qcdall`** (`samples_Vpol_tt_semi_wp4qcd.yaml`, config `Vpol_tt_semi_wp4qcd.yaml`): the 21
  RunIII2024Summer24 QCD samples with p̂_T ≥ 120 GeV (MuEnriched, EMEnriched, bcToE), the first file of each in DAS
  order, one job each, lpcschedd5. 21 of 21 jobs exit 0. Merged: genEventCount 620 847, eventsWritten 13 760; per
  sample from 0.04% (`QCD_PT-120to170_EM`) to 7.4% (`QCD_PT-1000_Mu`), rising with p̂_T and highest for MuEnriched.
  - Pilot first: the same `QCD_PT-470to600_Mu` job under tag `20261217_vpolttsemi-wp4qcd` (cluster 86859122,
    lpcschedd6): 1223 of 17 838 written (6.86%; known answer 6.7% on 5000 events locally), WmunuNonIso 6.57%, isolated
    channels 0.16%; 1241 s CPU (70 ms per event, against the card's 20 ms [I] and 28 ms for the same sample on the
    login node), 886 MB RSS, 4.9 kB per written event. `submit.py` refused to add the other 20 samples to that tag
    (the boostedV commit had changed, though nothing under `simulation/` had), so all 21 went under the new tag; the
    pilot tag's EOS directory was deleted at the user's word (8 MB). The repeated pilot job writes the identical 1223
    events (1411 s CPU on another node, 79 ms per event): the workers are about 2.5x slower than the login node.
- EOS: `root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/<tag>/<sample>/`, merged copies staged in
  `<sample>/merged/`. Group area 96.55% used before submission (12 TB free).
