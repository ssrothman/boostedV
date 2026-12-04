# Vpol_tt_semi: questions for the user

Questions that came up during the study. Each says what is done meanwhile, so the study is not blocked. Remove an item
once it is answered and record the answer in `Vpol_tt_semi_JOURNAL.md`.

## Contents
- [Open](#open)

## Open
1. **Full-sim pilot (`simulation/configs/Vpol_tt_semi_pilot.yaml`): missing 2024 recommendations.** Meanwhile:
   - no MET XY shift: JME publishes none for 2024 (optional per the JME MET page); Type-1 with V5 JEC and JER is applied;
   - muons: MuonScaRe with the 2024 file on the PF momentum only; no high-pT (TuneP, kappa_b) regime, because our
     `MuonCorrectionProducer` has kappa_b tables for 2022–2023 only. Muons above 200 GeV are uncorrected;
   - electron energy smearing (EGM `SmearAndSyst`, 2024 file) in MC only, as for 2022; the data scale is not implemented.
   Is this acceptable for the pilot, or do you want any of these before scaling out?
2. **Pilot skim and content choices** (loose, the analysis optimises later): events passing the reco or the gen
   ℓ+MET channel (no MET or m_T cut, ℓ pT > 27/33 GeV) and with a reco or gen AK8 jet above 180 GeV (MiniAOD JECs);
   no JES/JER jet-table variations (offline from rawPt, area, Rho, jerFactor); no QCD (1/400 MuEnriched 470–600 events
   pass); the ext1/ext2 TTtoLNu2Q datasets left out. Change any of these?
3. **Lepton dressing in the full-sim pilot.** The pilot runs with `dressing: none`: with FSR dressing, the muon SF and
   objectTables producers match the dressed lepton to the nearest same-charge muon within ΔR 0.5, which can be a soft
   muon (a 1.4 GeV muon instead of the selected 43 GeV one in a DY event; also latent in the ZX_careful fsr-dressed
   productions, recorded in `simulation/JOURNAL.md`). Fixing the matching (match to the dressed lepton's source
   pointer) is a CMSSW change. Should it be fixed before the scaled-up production? Meanwhile: undressed leptons.
4. **Scale-out of the full simulation.** After the pilot: which fraction next (the pilot is 2%)? The template-level
   studies of this round are at generator level and do not need it. Meanwhile: no further full-simulation production.
6. **Use of the leptonic W as a test of the hadronic response** (AN Sections "Truth" and "Measurement plan",
   `make_calib.py`). The hadronic and leptonic W of the same charge have equal density matrices only without a selection
   on the other top. With the other W's selection (lepton cuts for the hadronic measurement; jet requirements for the
   leptonic one, hard-process proxy) they differ: chi2 44 for 16, rho_00 of the leptonic W moves by +0.030, i.e.
   several sigma per 100 fb⁻¹. Options: (a) compare each measurement with its own prediction and test the difference
   against the predicted difference (model-dependent through the two-top kinematics); (b) a common selection on both
   tops' kinematics that restores the equality (costs events); (c) drop the leptonic W as a test and keep it as a
   measurement only. Meanwhile: the AN states the finding and quotes the hadronic measurement without any leptonic
   constraint.
7. **Threshold of the "constrained" criterion** (`bvana.polar.precisionFromInformation`; AN, Method, statistical
   precision). A direction counts as constrained when its debiased information exceeds the template-noise information
   it was corrected for. A null toy (reviewer) shows this is a test at about √(K/2) noise standard deviations: false
   positives of a few % per parameter at K = 8–12 observables (one seen in the 64 control parameters, the expected rate),
   none at K ≥ 47, and parameters with information near the noise term pass only sometimes (e.g. W⁻ floating uncontained
   rate, W⁺ Re S with the quadratic moments). Options: keep it and label near-threshold results (current); calibrate the
   threshold to a fixed false-positive rate from the null spread (≈ noise·√(2/K)) or from repeated permutation controls;
   enlarge the templates so the noise term shrinks. Meanwhile: current criterion, behaviour stated in the AN.
