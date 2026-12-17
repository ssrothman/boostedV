# Open questions

Each item: the question, what the code does meanwhile, and where the details are. Remove an item once it is answered,
and record the answer in the relevant journal.

## Contents
- [Ask the MUO POG](#ask-the-muo-pog)
- [Ask JME](#ask-jme)
- [Ask the EGM POG](#ask-the-egm-pog)
- [Analysis decisions (us)](#analysis-decisions-us)

## Ask the MUO POG
Details: `simulation/EventSelection/README.md` § "Muon corrections: points to clarify with the MUO POG".

1. **Muon smearing and its systematics, in every mode (medium, high, hybrid).** All are provisional:
   - Medium (MuonScaRe): the k in the resolution variation differs between the POG C++ (√(k_data² − k_mc²)) and Python (k_mc), by up to 0.6% in pT. Meanwhile `resolutionVariationK: cpp`.
   - Medium: in both POG references only the event number seeds the smearing, and all muons in an event share one random number. Meanwhile we follow the references. The `latest` MUO files also have a `RandomSmearing` correction (evtNr, lumiNr, phi), which we do not use.
   - High: the wiki's resolution systematic p → p(1 + N(0, 0.46·σ)). Meanwhile it is an extra smearing on top of the nominal one.
   - High: smearing seeded per (run, lumi, event, muon index), applied only for TuneP pT ≥ 200 GeV and |η| < 2.4.
2. **High-pT κ_b formula, sign, units and target sample.** Meanwhile κ_b is in c/TeV, and q/pT → q/pT + κ_b on MC (`kappaTarget: mc`).
3. **Medium scale above 200 GeV.** The POG C++ corrects it, while the Python and the stated validity do not. Meanwhile `highPtThreshold: 200`.
4. **Medium-regime lower pT bound.** What is the correct lower bound for the MuonScaRe scale and smearing? Our selections accept muons down to 15 GeV (Zmumu sublead, `tightMuons`), so muons at 15–26 GeV stay uncorrected. Meanwhile `lowPtThreshold: 26`, the default of the POG reference code.
5. **PUPPI MET with TuneP muons (Wmunu).** The wiki asks for PF MET to be corrected by the TuneP − PF muon pT difference. Does this also apply to PUPPI MET, and how? Not implemented.
6. **Trigger SF with more than one muon.** The trigger SF uses only HLT-matched muons. What should be done when several muons match? Meanwhile only the highest-pT matched muon gets the trigger SF.
7. **Trigger fired but no selected muon matches an HLT object.** This happens when the trigger was fired by another object, e.g. a muon failing the Tight PF iso: 2 of about 730 single-tight-muon test events, both rejected by the Wmunu veto. What should the trigger SF be? Meanwhile a warning is emitted and the event gets no trigger SF (factor 1).
8. **Regime threshold: PF or TuneP pT?** (review 1, 2026-11-15) The wiki speaks of muons with "pT > 200 GeV" (`guidelines/corrections.md`, high-pT section) without saying which pT. Meanwhile the regime is decided by the PF pT (`regimeThreshold: 200`), and the high-pT corrections then require TuneP pT >= 200 and |eta| < 2.4.
9. **TuneP direction.** The wiki asks for the TuneP *pT* (`guidelines/recommendations.md`, high-pT ID notes); the TuneP track direction is available (`tunePMuonBestTrack()`, and `tuneP_eta/phi` in the MUO NanoAOD extension, `code/nano/index.md`). Should eta and phi also come from TuneP? Meanwhile the PF direction is kept in both regimes.
10. **Out of scope until asked:** the impact-parameter (dxy/dz) pileup-loss systematic for the Tight and HighPt IDs (the wiki leaves it to the analysis); the >500 GeV manual scale-shift sanity check; and the 2024/2025 high-pT κ_b tables, which are only in an SSO-protected PDF.

## Ask JME
1. **JRV2 JER SF uncertainty.** The stored `unc` matches JRV1's absolute shift (up − nom), but the reference code applies SF·(1 ± unc). Meanwhile we follow the reference. Details: `simulation/JME_JRV2_SFUncertainty.md` (to report). The JERC FAQ ("Where is the reference correctionlib implementation of JER smearing?") calls `SFUncertainty` fractional and builds up/down from it, as we do.
2. **AK8 PUPPI jet ID.** In CMSSW_15_0_22 `PFJetIDSelectionFunctor.h` (TIGHTLEPVETO block, ~line 1030), `if (RUN3...) set("CHF", 0.01); else if (RUN3...FG...) set("NHF", 0.99);` makes the `else if` unreachable, so TightLepVeto for `RUN3PUPPIruns2022FGruns2023CD` keeps NHF < 0.90, unlike Tight, the JME table (`cms-jme-jmar/recommendations/jet-identification`) and `jetid.json.gz` (NHF < 0.99). Against `jetid.json.gz` on 69 298 jets: TightLeptonVeto differs for 8 (2 at |eta| < 2.4). We now use `jetid.json.gz` (`JetSetup/plugins/JetId.h`). To report to JME / CMSSW.
3. **AK8 JEC on MiniAOD.** The GT `130X_mcRun3_2022_realistic_postEE_v6` carries `Summer22EE_AK8PFPuppi_offline_v2` (JEC) and `Summer22EE_*_AK8PFPuppi_offline_v1` (JER), not the recommended `Summer22EE_22Sep2023_V4` / `JRV2`, so the central MiniAOD tools (`updateJetCollection`, `SmearedPATJetProducer`) need the payloads as sqlite or text files. We read the POG JSON with our own producers; is that acceptable, or is a sqlite payload preferred?

4. **No 2024 MET XY correction.** `Run3-24CDEReprocessingFGHIPrompt-Summer24-NanoAODv15/JME` (2026-07-16) has no
   `met_xyCorrections` file, and the JME MET page lists none for 2024 (a CMS Talk thread "MET XY corrections for 2024"
   is linked from the JME FAQ). `Vpol_tt_semi_pilot.yaml` runs without the XY shift (optional per JME). Is one planned?
5. **No 2024 soft-drop mass scale and resolution, and no 2024 W/top-tagger or τ₂₁ SFs** (draft, 2026-12-16). The
   dated `Run3-24CDEReprocessingFGHIPrompt-Summer24-NanoAODv15/JME` directories (`fatJet_jerc.json.gz` 2026-07-16)
   have no JMS/JMR, and the tagger SFs exist only in the branch directories `add-W-Top-SF` and `add-GloParT3-WPs`.
   Are JMS/JMR and tagger SFs for 2024 planned, and what should a 2024 analysis use meanwhile?
   Meanwhile the m_SD windows are applied uncorrected and their sensitivity to ±1% scale and +10% resolution is
   reported; τ₂₁ and the taggers are measured as options only. Details: `planning/wp4.md` (Conventions, card A).

## Ask the EGM POG
1. **Gen electrons in the ECAL barrel–endcap gap** (review 1). The gen channels drop gen electrons with 1.4442 < |eta| < 1.566 to mirror the reco supercluster cut (on the gen eta, since gen electrons have no supercluster). Is this recommended for unfolding to particle level, or should the gap be treated as an efficiency/migration?

## Analysis decisions (us)
1. **Default muon recipe.** (The ZX_careful configurations settled the high-pT ID with loose mini-isolation, AN Appendix D; the question remains for `default.yaml`.) `default.yaml` uses the medium recipe (`momentum: pf`, Tight ID, Tight PF iso, IsoMu24 SFs). Yet about half the muons in PTLL-400to600 have pT > 200 GeV, and the wiki recommends the high-pT recipe (or both) for such samples. A worked hybrid recipe exists: `simulation/EventSelection/test/validation/muonRecipes.py`.
2. **Constituent-variation sizes** (`JetSetup` `CONSTITUENT_VARIATIONS`) are invented placeholders: charged-hadron drop 2%; charged, neutral and photon scales ±1%, ±5% and ±2%.
3. **Coupling conventions.** Get a stated conversion between CMS g′_q, ATLAS axial-vector g_q and the flavour-universal g_q before quoting any comparison (`literature/checkin.md` §6.2).
4. **Literature ranges and the `plan.tex` step-4 edit.** Decide on the proposal in `literature/checkin.md` §4 and §6.6.
5. **EGM correction files are read from `latest/`, which changed on 2026-12-01.** The ZX_careful configs (step 2 to 6,
   via `make_step2_config.py`) and two EventSelection tests use `.../EGM/Run3-22EFGSep23-Summer22EE-NanoAODv12/latest/`
   (`electron.json.gz`, `electronSS_EtDependent.json.gz`), against the pinning rule. The 2026-12-01 release changed
   `Electron-ID-SF` from version 4 to 5 (`electronSS_EtDependent` unchanged), so runs from now on differ from the
   productions made before. Decide: pin 2025-12-15 (the version before), pin 2026-12-01, or both with a comparison.
   Meanwhile nothing is changed.

6. **Newer 2024 EGM file after the Vpol_tt_semi pilot's pin** (2026-12-16). `Run3-24CDEReprocessingFGHIPrompt-
   Summer24-NanoAODv15/EGM` has 2026-12-04 and 2026-12-07 after the pilot's 2026-12-01; by checksum only
   `electron.json.gz` differs (12-04 = 12-07; the promptMVA fix), while `electronSS_EtDependent` (applied in the
   production) and `electronHlt` are identical in all three. The production is unaffected. WP4's offline electron ID
   and HLT SFs (`planning/wp4.md`, Conventions) propose 2026-12-07; decide whether the offline weights take 2026-12-07
   or stay on the pin 2026-12-01.
