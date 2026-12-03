# Vpol_tt_semi: questions for the user

Questions that came up during the study. Each says what is done meanwhile, so the study is not blocked. Remove an item
once it is answered and record the answer in `Vpol_tt_semi_JOURNAL.md`.

## Contents
- [Open](#open)

## Open
1. **brilcalc for the Run 3 luminosity (2022–2025).** The projections need the certified integrated luminosity per
   year (golden JSONs on `/cvmfs/cms-griddata.cern.ch/cat/metadata/DC/Collisions2{2,3,4,5}/<date>/`). brilcalc is not
   installed; the BRIL recipe is `pip install --user brilws` in `~/.local` (cms-datasets skill). May I install it?
   Meanwhile: projections are quoted per 100 fb⁻¹ (statistical σ ∝ 1/√L).
2. **Full-sim pilot (`simulation/configs/Vpol_tt_semi_pilot.yaml`): missing 2024 recommendations.** Meanwhile:
   - no MET XY shift: JME publishes none for 2024 (optional per the JME MET page); Type-1 with V5 JEC and JER is applied;
   - muons: MuonScaRe with the 2024 file on the PF momentum only; no high-pT (TuneP, kappa_b) regime, because our
     `MuonCorrectionProducer` has kappa_b tables for 2022–2023 only. Muons above 200 GeV are uncorrected;
   - electron energy smearing (EGM `SmearAndSyst`, 2024 file) in MC only, as for 2022; the data scale is not implemented.
   Is this acceptable for the pilot, or do you want any of these before scaling out?
3. **Pilot skim and content choices** (loose, the analysis optimises later): events passing the reco or the gen
   ℓ+MET channel (no MET or m_T cut, ℓ pT > 27/33 GeV) and with a reco or gen AK8 jet above 180 GeV (MiniAOD JECs);
   no JES/JER jet-table variations (offline from rawPt, area, Rho, jerFactor); no QCD (1/400 MuEnriched 470–600 events
   pass); the ext1/ext2 TTtoLNu2Q datasets left out. Change any of these?
4. **Lepton dressing in the full-sim pilot.** The pilot runs with `dressing: none`: with FSR dressing, the muon SF and
   objectTables producers match the dressed lepton to the nearest same-charge muon within ΔR 0.5, which can be a soft
   muon (a 1.4 GeV muon instead of the selected 43 GeV one in a DY event; also latent in the ZX_careful fsr-dressed
   productions, recorded in `simulation/JOURNAL.md`). Fixing the matching (match to the dressed lepton's source
   pointer) is a CMSSW change. Should it be fixed before the scaled-up production? Meanwhile: undressed leptons.
5. **Cross sections of the 2024 W+jets and DY pT-binned samples** (`WtoLNu-2Jets_PTLNu-*`, `DYto2L-2Jets_PTLL-*`) and
   the `TTtoLNu2Q_Bin-Mtt-700to1000` slice: not in `analysis/xsec.yaml`, not in the local GEN mirror, and the generator
   request is not reachable through McM's public API (needs SSO). Can you provide them (XSDB or the GEN pages)?
   Meanwhile: shown unnormalised in the AN; the detector-level purities are upper bounds.
