# ZX_careful step 2: dilepton selection efficiency, fake rate and resolution

Status: DRAFT for review (2026-11-20). Nothing in this plan is implemented. Parent plan and decisions: `ZX_careful.md`.

## Contents
- [Goal and scope](#goal-and-scope)
- [Survey of the POG recommendations](#survey-of-the-pog-recommendations)
- [Gap analysis: what the current code does](#gap-analysis)
- [Definitions](#definitions)
- [Selection variants](#selection-variants)
- [Production design](#production-design)
- [New tooling](#new-tooling)
- [Analysis and outputs](#analysis-and-outputs)
- [Work packages and checkpoints](#work-packages-and-checkpoints)
- [Open questions](#open-questions)

## Goal and scope
Optimise the dilepton (Z->mumu and Z->ee) selection in isolation: relax everything else (no jets, no back-to-back, no
extra-jet veto; the extra-lepton veto is itself a studied variant). Measure, per channel and per variant:
1. efficiency for genuine Z->ll (signal and DY), and the selection rate ("fake rate") in processes without a genuine
   leptonically decaying Z (ttbar, single top, WW, and the Z->tautau / off-shell / wrong-pair components of the others);
2. resolution of the reconstructed Z properties (pT, mass, eta, phi, and lepton pT/eta/phi) w.r.t. generator level.
Axes of study (from `ZX_careful.md`): lepton ID, isolation, lepton cuts/thresholds, dilepton cuts/thresholds, lepton
reconstruction (dressing, momentum assignment), corrections and scale factors, plus the extras proposed below.
Both channels are optimised. The phase space includes pT(ll) < 200 GeV (inclusive DY with LHE Vpt < 200 GeV).

## Survey of the POG recommendations
Sources: `~/nobackup/cms-wikis/muo-wiki/docs/guidelines/{recommendations,corrections}.md`,
`~/nobackup/cms-wikis/egmdocs/docs/Run3/*.md`, and the correctionlib files under
`/cvmfs/cms-griddata.cern.ch/cat/metadata/{MUO,EGM}/Run3-22EFGSep23-Summer22EE-NanoAODv12/latest/` (keys listed by loading them).

### Muons (MUO)
- **Regimes.** Medium pT (30-200 GeV) and high pT (> 200 GeV, practically HLT_Mu50 analyses; the wiki recommends the
  high-pT recipe over the whole 50 GeV-1 TeV range when working over a large spectrum). Our Z has pT(ll) > ~200 GeV but
  the individual leptons span low to high pT, and the lepton pair becomes collimated at high pT (dR ~ 2m/pT).
- **IDs.** PF cut-based: Loose, Medium, Tight (Tight efficiency drops towards high pT: "not recommended" at high pT).
  Non-PF: HighPt (global; uses TuneP pT; `Muon_highPtId`), Tracker-HighPt (`isTrackerHighPtMuon`, not in NanoAOD;
  designed for boosted Z with two close-by muons > 200 GeV). The HighPt IDs "do not rely on PF": do not use PF
  quantities (PF isolation, PF MET) without dedicated study; correct PF MET with TuneP pT instead.
- **Isolation.** PF iso (dR 0.4, deltaBeta; Loose 0.25 .. VeryVeryTight 0.05), tracker iso (dR 0.3, PV tracks only;
  TkIsoLoose 0.10, TkIsoTight 0.05; the NanoAOD `Muon_tkRelIso` uses TuneP pT), mini-isolation (recovers efficiency for
  muons inside boosted decays; Loose 0.4, Medium 0.2, Tight 0.1), multi-isolation, PUPPI iso. SFs exist for Loose/Tight
  TkIso over HighPt/TrkHighPt/Medium, PF iso over Loose/Medium/Tight, and MiniIso over Loose/Medium.
- **Momentum.** TuneP pT for high-pT; high-pT muons use Generalised-Endpoint (GE) scale (pT > 200) and a dedicated
  resolution; medium pT uses the MuonScaRe (Z-peak) corrections. Already implemented (`muonCorrections`), with open
  questions to MUO (`OPEN_QUESTIONS.md`).
- **SFs (correctionlib).** `muon_Z.json.gz` (Z-based, low/medium pT): `NUM_{Loose,Medium,Tight,HighPt,TrkHighPt}ID_DEN_TrackerMuons`,
  `NUM_*PFIso_DEN_*ID`, `NUM_*RelTkIso_DEN_{HighPt,TrkHighPt}ID`, `NUM_*MiniIso_DEN_*`, and the trigger SFs
  `NUM_IsoMu24_or_Mu50_or_CascadeMu100_or_HighPtTkMu100_DEN_CutBasedId{Medium,Tight,GlobalHighPt,TrkHighPt}_and_*Iso*`.
  `muon_HighPt.json.gz`: GlobalMuon RECO SF (as a function of **p**, not pT), HighPt/TrkHighPt ID, Tk iso, HLT.
- **Trigger.** Run-3 high-pT recommendation: HLT_Mu50 || HLT_HighPtTkMu100 || HLT_CascadeMu100 (ours adds IsoMu24, which
  matches the SF key `IsoMu24_or_Mu50_or_CascadeMu100_or_HighPtTkMu100`).
- **Not covered / careful.** Muon pT-dependent tracking efficiency, L1 prefiring (`corrections.md`: Tracking efficiency, L1
  Trigger prefiring sections; not yet reviewed for step 2), the Run-2 highPurity inner-track note (Run-2 only).

### Electrons (EGM)
- **IDs (Run 3, 122X tuning).** Cut-based `cutBasedElectronID-RunIIIWinter22-V1` Veto/Loose/Medium/Tight (~95/90/80/70 %);
  MVA (iso and noIso) `RunIIIWinter22-{iso,noIso}-V1` wp80/wp90; promptMVA (Medium/Tight) SF in the Dec-2025 release.
  The POG strongly recommends official WPs (and VID) over custom IDs; custom IDs need EGM approval and own SFs.
- **Known bug.** noIso MVA barrel IDs actually include isolation in MiniAOD v3/v4 and NanoAOD v11/v12; fix with
  EgammaPostRecoTools on MiniAOD (already a TODO).
- **High pT.** HEEP is Run-2 only for Run 3 ("not developed yet"; usable with reasonable performance per the wiki). The
  EGM release contains `electronID_highPt.json.gz` (Tight only, `sf/sfup/sfdown`, 2022Re-recoE+PromptFG) -- its pT
  range and applicability are to be verified.
- **SFs (correctionlib).** `electron.json.gz` `Electron-ID-SF`, ValTypes `sf/sfup/sfdown/effData/effMC/err_*`, WorkingPoints
  `Veto, Loose, Medium, Tight, wp80/90{iso,noiso}, PromptMVA-{Medium,Tight}, RecoBelow20, Reco20to75, RecoAbove75`; inputs
  year, ValType, WP, eta, pt. HLT SF (`electronHlt.json.gz`, `Electron-HLT-SF`) exists only for `HLT_Ele30_WPTight_Gsf`
  (not for our Ele32/Ele115/Photon200 paths).
- **Scale and smearing.** `electronSS_EtDependent.json.gz`, correctionlib: scale on data (`Scale` compound correction, run,
  supercluster eta, r9, pT, seed gain), smearing on MC (`SmearAndSyst`, `smear = f(pT, r9, eta)`, random number
  normal(0,1)), systematics `scale_up/down`, `smear_up/down`. Not for E < ~10 GeV, "may be ineffective at very high pT",
  and the energy-error needs correcting too. MC-only study here, so only the smearing and its variations matter now.
- **Photons.** The standard photon ID at pT > 200 GeV needs a dedicated efficiency/SF study (EGM high-pT photon twiki);
  relevant only if photons enter (dressing is gen/pf-photon based, not photon ID).

## Gap analysis
Current setup (`simulation/configs/ZX_test.yaml`, `EventSelection`):
- Muons: loose objects (pT > 15, |eta| < 2.4, no ID/iso), momentum assignment/MuonScaRe/GE corrections implemented;
  trigger SF producer (`MuonSFProducer`: Tight ID + PF iso defaults, `muonScaleFactors: {}` unused in ZX_test).
- Electrons: loose objects (pT > 15, supercluster |eta| < 2.5 minus the gap); extension columns exist; **no scale and
  smearing, no ID/reco/HLT SF producer, no high-pT recipe**, noIso MVA columns inherit the bug.
- Dilepton: single best pair closest to mZ among loose objects (pair-bias; TODO), mass window 61.2-121.2, pairPtMin 200,
  leading 26 (mu) / 35 (e), subleading 15.
- Dressing: `mode: none` at reco; gen is Rivet-style dressed (cone 0.1).
- Everything is tied to the `Zmumu`/`Zee` channel definitions, so each selection alternative needs its own channel today.

## Definitions
(To be frozen at the checkpoint.)
- **Generator Z->ll**: the status-peak Z (or gamma*/Z for DY) decaying to e/mu, from gen/LHE records; both leptons found
  by the mother link, undressed and dressed (Rivet cone 0.1) four-vectors stored.
- **Denominator** of an efficiency: gen Z->ll events whose two gen leptons are in the *loosest* kinematic acceptance
  (to be chosen, e.g. pT > 5 GeV, |eta| < 2.5), as a function of pT(ll), lepton pT/eta, dR(ll), nPV; also quoted for the
  nominal acceptance (pT > 15/26(35), |eta| < 2.4/2.5) to separate acceptance from selection efficiency.
- **Efficiency (signal)** = events passing the variant with both reco leptons matched to the gen Z leptons (dR < 0.1?
  threshold to be studied) / denominator. Also the unmatched-pair rate (selected but wrong leptons).
- **Selection rate in background** = N(pass)/N(all events at the same pT(ll) preselection); for processes with a genuine Z->ll
  (DY, ZZ->4l, WZ, ZH, ZZ->2l2q, WZ->2l2q) the Z->ll efficiency; for ttbar, single top, WW (and Z->tautau events inside DY)
  the fake rate, split by the number of genuine prompt leptons in the selected pair.
- **Weights**: xsec x lumi / genEventSumw, generator weights, pileup weight; lepton SFs shown as separate variants.
- **Resolution** of pT, m, eta, phi (and for leptons pT, eta, phi) w.r.t. dressed and undressed gen, in bins of pT(ll),
  quoted as median and a robust width (and the tail fraction), per channel and per correction variant.

## Selection variants
The production evaluates many selection versions and stores one pass flag per variant (user decision); offline
comparisons use the flags. Dimensions (one-at-a-time around a nominal point, plus a small set of combinations; the full
product is not meant):
1. **Muon ID**: Loose, Medium, Tight, HighPt, TrkHighPt, none.
2. **Muon isolation**: none, PF iso (Loose/Tight), Tk iso (Loose/Tight), mini-iso (Loose/Medium), tuned/aware of the partner
   lepton (for collimated pairs; study, not POG).
3. **Electron ID**: cut-based Veto/Loose/Medium/Tight, MVA iso/noIso wp80/wp90 (noIso only after the EGM fix), HEEP-like /
   high-pT ID (if usable), none. **Electron isolation** where separable from the ID (mini-iso/PF iso studies are ours).
4. **Lepton kinematics**: pT thresholds (leading and subleading grids), |eta| ranges, the ECAL gap veto, impact-parameter
   cuts (dxy, dz).
5. **Dilepton**: opposite-charge requirement, mass window grid, pair choice (closest to mZ, highest pT, highest scalar sum),
   pT(ll) threshold, dR(ll) floor and handling of overlapping/collimated pairs, electron-muon mixed pairs as a background
   handle, extra-lepton veto (ID/pT grid).
6. **Reconstruction**: dressing none/fsr/cone (reco), muon momentum assignment pf/tuneP/hybrid, GE/MuonScaRe on/off, electron
   smearing on/off, MET not involved.
7. **Corrections and weights**: muon ID/iso/reco/trigger SFs and electron ID/reco/HLT SFs and systematics, pileup weight,
   L1 prefiring where recommended. SFs are only meaningful for official WPs; custom variants are reported without SFs
   and marked as such.
8. **Trigger**: HLT combinations per channel (ours vs POG-recommended, single-path efficiency, trigger-matching).
9. **Other suggestions**: lepton-ID efficiency vs dR(ll) at high pT, vs nPV, vs pT(ll); charge-misidentification rate at high
   pT (same-sign pairs); impact of FSR photons on the mass resolution; per-era behaviour is not possible (single era).

## Production design
Principle: store only what is needed, as small tables; drop all space-expensive outputs (jets, constituents, EEC
tables, particle lists, extension columns not used).
- **Per event**: run/lumi/event, weights (generator, pileup, LHE Vpt, nPV, rho), trigger bits (all candidate paths),
  gen Z->ll block (undressed + dressed leptons, Z, mother status, LHE Vpt), per-variant pass bits (one bit per variant and
  channel) and, for each variant, the selected pair's reco four-vectors (or one shared set of candidate leptons plus the
  pair indices -- to be decided by storage cost).
- **Candidate leptons**: all muons (pT > ~5) and electrons (pT > ~5) with ID/iso/impact-parameter columns (needed for the
  resolution plots and for debugging). Size to be measured on the dev data (`~/nobackup/boostedV/testdata`).
- **Configs**: `simulation/configs/ZX_careful_step2.yaml` (cloned from ZX_test, relaxed), sample list
  `simulation/production/samples_ZX_careful_step2.yaml` (all step-1 samples; inclusive DY with `lheVptMax: 200`), analysis
  config `analysis/configs/ZX_careful_step2.yaml`.
- **Mechanism for many variants**: the current config can only express a variant as a separate channel with its own
  selection chain. Plan: a variant generator (script producing the channel/object/trigger sections from a compact variant
  table, as `make_cutflow_config.py` does for the cutflow) so the YAML stays human-reviewable, plus a per-variant flag table.
  A closer look at the CPU and storage cost of ~O(100) variants is a first deliverable (measure on the dev data).
- Production on LPC condor/CRAB as before; submission only after review of the dev-data test.

## New tooling
Needed for POG-conformant optimisation (each with unit tests, documentation, and a clear statement of any deviation):
1. **Electron scale and smearing producer** (EGM `electronSS_EtDependent.json.gz`, MC smearing + variations; analogue of
   `MuonCorrectionProducer`); needs supercluster eta, r9, seed gain, run number; random-number seeding as for muons;
   propagation to MET is out of scope here (MET not used).
2. **Electron SF producer** (ID, reco (3 pT ranges), high-pT ID if applicable, HLT where the path matches) reading
   `electron.json.gz`, `electronID_highPt.json.gz`, `electronHlt.json.gz`.
3. **Extend the muon SF producer** to HighPt/TrkHighPt IDs, Tk iso, mini-iso and the high-pT trigger key; RECO SF with
   momentum p for the HighPt file.
4. **Electron ID/iso producers**: cut-based and MVA IDs recomputed for the fixed noIso (EgammaPostRecoTools), mini-iso,
   possibly "partner-aware" isolation (study).
5. **Variant generator** and **gen Z->ll block** producers (the latter may already be partly available from LHE/gen tables).
6. **Truth matching** utilities for reco-gen lepton matching in the analysis.
Each deviation from a POG recommendation (e.g. no HLT SF for our electron paths, custom isolation) is listed in the AN with
the reason.

## Analysis and outputs
- bvana config + scripts to read the variant bits, compute efficiencies and fake rates with binomial (Clopper-Pearson or
  weighted-equivalent) uncertainties, and plot: efficiency vs pT(ll), lepton pT/eta, dR(ll), nPV; fake rate by process;
  per-variant efficiency/purity summary tables; resolution distributions and summary (median, width) vs pT(ll).
- Statistical treatment: weighted MC with W^2 uncertainties; careful with the stitched DY.
- AN: update the main body (selection sections) with the settled lepton selection of this step; a new appendix with
  methods, plots, tables, findings; a paragraph on POG adherence/deviations.

## Work packages and checkpoints
- **2a** (this plan): you review, answer the questions below, freeze definitions.
- **2b**: tooling (new items above) with tests; dev-data validation; cost measurement of the variant mechanism.
- **2c**: ZX_careful_step2 configs and samples; dev-data end-to-end; show the output size and CPU per event; request
  approval before any production submission.
- **2d**: production (after approval), then analysis, plots, AN appendix.
Checkpoint after 2a, after 2c (before submission) and at the end of step 2, per the "check in between steps" rule.

## Decisions after review (2026-11-20)
1. **Storage.** Store the per-variant pass bits and, in addition, the candidate leptons (all corrections applied) and the
   candidate reconstructed bosons, so lepton and boson resolution can be compared between schemes. Variants that are strict
   subsets of one another (the pass/fail of B follows from the selected leptons of A alone) are computed offline; most
   variants change the candidate set, so they are separate chains with their own flags. To control size, identical
   candidates shared by several variants are stored once and referenced by index (to be measured).
2. **Reference.** Baseline: Rivet-style dressed gen leptons. Also compare to undressed and LHE-level leptons (stored).
   Acceptance denominator as proposed (pT > 5, |eta| < 2.5; nominal acceptance quoted separately).
3. **Electron tooling** (scale/smearing, SF producers, noIso MVA fix) is in scope. 4. **Custom (partner-aware) isolation**
   is in scope, reported as custom without SFs. 5. **L1 prefiring and tracking-efficiency corrections** are in step 2.
6. **MC only**, on the baseline signal and background samples only; profile on a small number of events (CPU/event and
   bytes/event, per variant count) before any submission.
A. **Extra-lepton veto**: relaxed (off) in step 2; studied in step 4. Removed from the variant dimensions above.
B. **Efficiencies and fake rates are quoted separately in each sample**, and fakes are split into two classes, tracked
   separately in the background samples:
   - **(a) wrong leptons / no Z**: a reconstructed Z that does not correspond to a genuine Z->ll decay: no Z in the event
     (WW, ttbar, single top: nonresonant lepton pairs, partly irreducible), or the Z exists but the wrong leptons were selected
     (right species, wrong particles: leptons from other sources, the wrong member of a pair choice);
   - **(b) wrong species / not leptons**: a selected "lepton" is not a genuine prompt lepton of the right flavour (jets, e<->mu
     mis-ID, non-prompt leptons, taus, photon conversions); e.g. in WW the nonresonant W->l nu W->l nu pair in the mass window
     is class (a) (unavoidable), but a W->qq jet reconstructed as a lepton is class (b) and must be minimised.
   Proposed classification (per selected lepton, by gen matching, then per pair): genuine prompt Z lepton of the right flavour
   and charge; genuine prompt lepton of the right flavour not from the Z; lepton of the wrong flavour (including charge flip as
   a sub-category); non-prompt or tau-decay lepton; no gen lepton match (jet/pileup/other). The pair class is the combination.

## Electron triggers
Current Zee paths: HLT_Ele32_WPTight_Gsf, HLT_Ele115_CaloIdVT_GsfTrkIdT, HLT_Photon200 (copied from the early
`simulation/stepA2_plan.md`, never validated for this signal). All three, and the alternatives Ele30/35_WPTight, Ele135_CaloIdVT,
Photon175, DoubleEle33_CaloIdL_MW, Ele23_Ele12_CaloIdL_TrackIdL_IsoVL, are present in the Summer22EE MC menu and in the Run2022F
data menu (names only, checked in the dev files).
Precedent given by the user (from memory of the papers, not verified by us): SMP-24-005: Ele32_WPTight OR Ele23_Ele12_CaloIdL_TrackIdL_IsoVL;
SMP-24-001: Ele30/32/35_WPTight, Ele32_WPTight_L1DoubleEG, Ele115_CaloIdVT, Ele23_Ele12 (with/without DZ), DoubleEle25_CaloIdL_MW,
DoublePhoton70 and the Ele*_PFJet30 paths; Run 2: SMP-19-009 Ele25_eta2p1 OR Ele27; SMP-21-002 Ele27 OR Ele32 OR Ele35.
Our signal has pT(ll) > ~200 GeV, so the leading electron is far above all single-electron thresholds; the open question is
the efficiency loss from the WPTight ID/isolation at high pT and for collimated pairs, which the non-isolated Ele115/Ele135,
Photon175/200 and DoubleEle33_CaloIdL_MW paths may recover (expectation, to be tested).
**Approach (decided with the user):** trigger set is a variant dimension of step 2, evaluated in MC (no prescales there):
1. Ele32 alone; 2. single-WPTight OR (Ele30|32|35); 3. 2 + Ele115 (+Ele135); 4. 3 + Photon175/200; 5. 4 + DoubleEle33_CaloIdL_MW
and Ele23_Ele12 (the double-EG ones, to test whether they add anything); per-path efficiencies in signal and DY vs electron pT,
pT(ll), dR(ll). Separately, **determine the prescales of these paths in the 2022 data** (lowest unprescaled single-electron path,
user option 1): via the HLT prescale tables (HLTPrescaleProvider with the data GT, or the CMS trigger/OMS tools) -- the dev
data files have no prescale information. Official HLT SFs exist only for Ele30_WPTight, which favours including it if it is
unprescaled. Final choice at the step-2 checkpoint, with the SF availability and any deviation stated.

## Open questions
None pending (fake classification confirmed; trigger approach decided above). Remaining details are settled at the 2a checkpoint.

## Implementation status (2b, 2026-11-20)
Done (code in `simulation/EventSelection`, `simulation/configs`; every item has unit tests, mutation-checked unless noted):
- `ElectronCorrectionProducer` (EGM smearing; optional `selection.reco.electronCorrections`), `LeptonStudyProducer` (variants, candidate and
  pair tables, gen-match classes, per-pair scale factors, pair PF isolation with and without the partner's neighbourhood),
  `GenZllProducer` (gen Z->ll at hard / post-FSR / dressed level), `TriggerBitsTableProducer` (per-path HLT bits), `LHEVptFilter`
  (step 1), shared `GenOrigin.h`.
- `make_step2_config.py` (95 variants: 55 mu, 40 e; 14 trigger paths) and the lean `leptonStudy_cfg.py` (a separate config instead of cloning
  `eecNano_cfg.py`; the physics modules are shared).
- Gen Z->ll: MadGraph Drell-Yan has no boson in the LHE record in ~11% of events (no Z and no photon; checked in the LHE and the pruned
  record, not a slimming effect), so the hard-process lepton pair with a Z-like origin (no W or top ancestor) is used when no Z is present.
  The remaining events without gen Z->ee/mumu in the written sample are Z->tautau (`DYto2L` includes tau).
- Scale factors per variant (column `sf`, `sfUnc` in `LepStudyVar`): MUO ID and isolation SFs from `muon_Z.json.gz` by the variant's ID/iso
  (keys absent from the file are not applied, i.e. SF 1: NUM_LooseMiniIso_DEN_{HighPt,TrkHighPt,Tight}ID, NUM_MediumMiniIso_DEN_{Loose,Tight}ID,
  NUM_TightPFIso_DEN_LooseID); EGM reco SF (by pT range) and ID SF from `electron.json.gz`. No trigger SFs (the trigger is chosen offline
  from the stored HLT bits; MUO has them for the OR of Mu50, CascadeMu100, HighPtTkMu100 and IsoMu24 with the Tight/HighPt IDs, EGM only for Ele30).
  `sfUnc`: relative stat+syst (muon) or |up-nominal| (electron), added in quadrature over leptons and terms as if uncorrelated.
- electron noIso MVA: the MiniAOD noIso decisions are recomputed in-job with the release's VID modules (>= 13_3_0, the fixed ones) and embedded
  (userInt `mvaIso_WP80/90`, `mvaNoIso_WP80/90`); the stored decisions are kept as `...Stored` variants for comparison. Dev check (300 events):
  stored noIso WP80 passes in 33 events vs 32 for iso WP80 (identical in 209 of 210 events, i.e. the bug), the fixed noIso WP80 in 45.
- POG items with no recommendation to implement (MUO wiki): Run-3 muon tracking-efficiency SFs ("recommendations will be added based on
  TRK POG results") and L1 prefiring (the L1 DPG recommends no correction). Both are stated as not applied in the AN. MUO caveat noted: the
  low- and medium-pT muon efficiencies were derived with the two muons at dR > 0.3, so their SFs are not validated for collimated pairs.
- Dev profile (`DYto2L-4Jets_MLL-50_PTLL-400to600`, 100 events, 93 variants): ~20 ms/event event loop, ~30 s startup; 0.74 kB/event of
  compressed branch data with the SF and isolation columns (was 0.64); Mu50 fires in 97% of mumu and Ele32 in 94% of ee events at PTLL
  400-600. The Runs-tree sums (genEventSumw) are kept; the LHE pdf and SV tables are dropped.
- Analysis code `analysis/leptonStudy.py` (tests `analysis/tests/test_leptonStudy.py`, mutation-checked): per sample and variant the
  efficiency (true Z pair / generator Z->ll in acceptance), the two fake classes (a wrong leptons or no Z, b not genuine leptons; rates per
  event of the sample using the Runs-tree sum of weights) and the pair mass/pT resolution against the dressed gen pair. Works end to end on
  the dev files (e.g. DY PTLL 400-600, 300 events, baseline acceptance pT > 5, |eta| < 2.5: efficiency of the nominal muon variant
  (HighPt + TkIsoLoose, 26/15) 0.72 +- 0.05, electron cut-based tight 0.52 +- 0.05; first look only, 300 events).
Profile on one file per process (300 input events each, `leptonStudy_cfg.py`, 95 variants, xrootd):
| process | events written | compressed bytes per input event | selected-pair variants per written event |
|---|---|---|---|
| DYto2L inclusive, LHE Vpt < 200 | 196 | 256 | 10.9 |
| WZ->2l2q | 210 | 249 | 7.4 |
| ZZ->4l | 258 | 289 | 7.4 |
| ZH (H->bb) | 212 | 348 | 18.8 |
| ttbar 2l2nu | 31 | 106 | 17.7 |
| WW 2l2nu | 24 | 90 | 16.8 |
CPU: ~20 ms/event (95 variants, local DY file); the xrootd wall times (21-202 s per 300 events) are dominated by startup and remote I/O.
Production estimate for the `samples_ZX_careful_step1.yaml` list (565M cached events; WW, ZZto4L and WZto3LNu are not in the DAS cache):
~3100 CPU-hours at 20 ms/event, dominated by the inclusive DY (264M events, ~1500 h), ttbar (74M, ~410 h) and the single-top samples
(~140M, ~780 h, most of whose modes have no dilepton). Output ~ 0.1-0.35 kB per input event, i.e. ~100 GB in total.
To do: decide the sample list for the production (see below), per-variant plots and tables, trigger study, AN appendix.

## Production sample list (2c, 2026-11-20)
`simulation/production/samples_ZX_careful_step2.yaml` (generated by `make_step2_samples.py`; not submitted), 18 samples, jobs of about
300k input events (~1.7 h at 20 ms/event). Decisions: single-top modes without two generator leptons are dropped (only `TWminusto2L2Nu`
and `TbarWplusto2L2Nu` are kept; the single-lepton modes, which could feed a one-real-lepton fake background, are not in this production);
the inclusive Drell-Yan runs the first 101 of 1019 jobs (~10%, `maxJobs`; the merged sums of weights are those of the processed files, so the
normalisation stays consistent). `leptonStudy_cfg.py` is a manifest option; the job tooling ships `leptonStudyConfig.py`.

## Submission (2026-11-20)
All 18 samples of `samples_ZX_careful_step2.yaml` submitted to CRAB under the tag `20261120_zxcareful-step2` (`submit.py --allow-dirty`: the tree
had the unrelated uncommitted `planning/` edits, recorded in the provenance). `./status.py --tag 20261120_zxcareful-step2` for progress,
`./merge.py --tag ...` afterwards. A one-sample CRAB dry run (ZZto4L) ran the config locally through CRAB: about 160 min per 5-file job and
1.35 GB estimated; CRAB warns that the 3000 MB request exceeds the 2500 MB guaranteed per slot (the existing `crabBackend` setting).
Submission trap: CRAB caches one CMSSW configuration per Python process (`A different CMSSW configuration was already cached`), so samples with
a different config (here the inclusive DY with `lheVptMax`) must be submitted in their own `submit.py --only` call; a failed call also stops the
loop, so the samples after it were not attempted.

## Checks while the production runs (2026-11-20)
- `merge.py --dir` on two local lepton-study outputs: 2 jobs merged, eventsWritten 388 = 130 + 258, genEventCount 500 = 200 + 300; the empty
  `hists.root` files hadd without error.
- `analysis/leptonStudy.py` reads a merged sample (`--merged DIR`: the files and the sum of weights of `sample.json`, xrootd files supported) and
  prints trigger-set efficiencies (`--trigger`) against the leading dressed gen lepton pT: Mu50, its OR with Cascade100/TkMu100, +IsoMu24;
  Ele32, Ele30|32|35, +Ele115|135, +Photon175|200, +DoubleEle33|Ele23_Ele12. With negative generator weights a bin's efficiency can exceed 1.
- Prescales of the 2022 EFG electron paths could not be recovered from MiniAOD provenance or the HLT prescale provider; the user is looking into them.

## EGM-recommended 2022 triggers (user, 2026-11-20)
Single isolated: `HLT_Ele30_WPTight_Gsf` (lowest unprescaled; Ele27/Ele28 only in a strongly prescaled column; L1_SingleIsoEG30er2p5 seed); for electrons
above 300 GeV OR with `HLT_Photon200`. Non-isolated single: `HLT_Ele115_CaloIdVT_GsfTrkIdT`, `HLT_Ele50_CaloIdVT_GsfTrkIdT_PFJet165` (may OR with Photon200). Double:
`HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL` (isolated), `HLT_DoubleEle33_CaloIdL_MW` (non-isolated). Compatibility with the submitted production: every path
except `Ele50_PFJet165` is among the 14 stored bits (Ele30, Ele32, Ele35, Ele115, Ele135, Photon175, Photon200, DoubleEle33, Ele23_Ele12 with and without DZ);
`Ele50_PFJet165` exists in the MC menu but its bit is not stored. The `ZX_test` choice Ele32 is not in the EGM list. `analysis/leptonStudy.py --trigger` now
uses the EGM sets first.

## Resubmission with the Ele50_PFJet165 bit (2026-11-20)
The first submission (tag `20261120_zxcareful-step2`) was killed (about 170 jobs had just started) and the production resubmitted under the tag
`20261120_zxcareful-step2v2` with 15 stored HLT bits: `HLT_Ele50_CaloIdVT_GsfTrkIdT_PFJet165_v*` was added to the `triggers` list of
`make_step2_config.py` (all six profiled processes accept the new path; the cmsRun test on 5 events each did not throw). Each sample is submitted in
its own `submit.py --only` call.

## Production monitoring log
- 2026-11-20 hourly check 2: no failed jobs in any of the 18 tasks. `ggZH_Hto2Glu_Zto2L_powheg` COMPLETED (12/12), merged (0 missing) into `work/20261120_zxcareful-step2v2/ggZH_Hto2Glu_Zto2L_powheg/merged`.
  `leptonStudy.py --merged` (outputs in `/tmp/claude-58327/step2/{an,trig}_ggZH_Hto2Glu_Zto2L_powheg.txt`): mu_id_tight eff 0.861, mu_tight_PFIsoTight 0.754;
  el_id_none 0.771, el_id_tight 0.496. Trigger efficiency (dressed gen lepton pT 100-200 GeV): mu IsoMu24|Mu50|Cascade100|TkMu100 0.980; e Ele30 0.912, Ele30|Photon200 0.912, all stored paths 0.949.
- 2026-11-21 hourly check 3: `ZH_Hto2Glu_Zto2L_minlo` COMPLETED (15/15), merged (0 missing). mu_id_tight eff 0.815, mu_tight_PFIsoTight 0.655; el_id_none 0.707, el_id_tight 0.400;
  trigger (gen pT 100-200): IsoMu24|Mu50|Cascade100|TkMu100 0.965, Ele30 0.872, all stored e paths 0.926. `den` in the `leptonStudy.py` summary is the generator-weight sum, not an event count. ZZto4L: 2 failed jobs of 230 (accepted).
- 2026-11-21 hourly check 4: `ZH_Hto2B_Zto2L_powheg` COMPLETED (8/8), merged (0 missing). Failures so far: ZZto4L 2 jobs (exit 50663), inclusive DY 1 job (exit 8028), all of ~1000 jobs (accepted).
- 2026-11-21 hourly check 5: merged (0 missing) and analysed `TWminusto2L2Nu_powheg` (30/30), `WZto3LNu_powheg` (39/39), `ZH_Hto2C_Zto2L_powheg` (11/11).
  TW: no generator Z->ll (den 0, eff NaN by construction); fake rates mu_id_tight wrong 3.5e-2 / notLepton 5.8e-3, el_id_tight wrong 1.7e-2 / notLepton 1.5e-4.
  WZ3LNu: mu_id_tight eff 0.474, el_id_tight 0.248; wrong 4.5e-3 (cause of the low efficiency not yet investigated); trigger (100-200): mu OR 0.971, Ele30 0.879, all e 0.932.
  ZH cc: mu_id_tight 0.814, el_id_tight 0.410; trigger (100-200): mu OR 0.966, Ele30 0.877, all e 0.928.
  Failures so far: DY inclusive 1 (exit 8028), ZZto4L 2 (exit 50663), of about 1100 jobs.
- 2026-11-21 hourly check 6: inclusive DY (`DYto2L-4Jets_MLL-50_LHEVpt0to200_MLM`) task FAILED-by-count: 100/102 finished, 2 failed (exit 8028, `FallbackFileOpenError` on xrootd input open, not a code problem); merged with `--allow-missing` (100 jobs, 16.5M events written, genEventCount 24.8M).
  `leptonStudy.py` was OOM-killed loading 16.5M events at once; it now works in chunks of 5 files (commit "fix(analysis): leptonStudy processes the files in chunks"; same output as before on ggZH-gg and ZH-bb, trigger efficiencies agree to 4e-5).
  Results: mu_id_tight eff 0.776, mu_tight_PFIsoTight 0.687 (wrong 1.3e-4); el_id_none 0.595, el_id_tight 0.353 (wrong 7.8e-5); trigger (100-200): mu OR 0.971, Ele30 0.890, all e 0.935. The last (>400 GeV) bin of "all stored paths" is 1.002 (statistically limited, not investigated).
- 2026-11-21 hourly check 7: merged (0 missing) and analysed `DYto2L-4Jets_MLL-50_PTLL-200to400_MLM` (28/28), `TbarWplusto2L2Nu_powheg` (29/29), `ggZH_Hto2B_Zto2L_powheg` (8/8).
  DY 200-400: mu_id_tight 0.762, mu_tight_PFIsoTight 0.687; el_id_none 0.672, el_id_tight 0.466; trigger (gen pT 100-200): mu OR 0.967, Ele30 0.759, all e 0.954 (Ele30 is lower than in the signal samples at 100-200 GeV; not investigated).
  TbarW: no gen Z->ll (eff NaN); mu_id_tight wrong 3.5e-2 / notLepton 5.9e-3, el_id_tight wrong 1.7e-2 / notLepton 1.5e-4 (same as TW).
  ggZH bb: mu_id_tight 0.855, el_id_tight 0.499; trigger (100-200): mu OR 0.982, Ele30 0.916, all e 0.954.
  Failures: DY inclusive 2 (8028), ZZto4L 2 (50663).
- 2026-11-21 hourly check 8: merged (0 missing) and analysed `WZto2L2Q_powheg` (56/56): mu_id_tight eff 0.561, mu_tight_PFIsoTight 0.464; el_id_none 0.481, el_id_tight 0.279; trigger (gen pT 100-200): mu OR 0.964, Ele30 0.860, all e 0.916. No new failures (DY inclusive 2 x 8028, ZZto4L 2 x 50663).
- 2026-11-21 hourly check 9: merged (0 missing) and analysed `WWto2L2Nu_powheg` (78/78) and `ZZto2L2Q_powheg` (179/179).
  WW: no gen Z->ll (eff NaN); mu_id_tight wrong 2.6e-2 / notLepton 9.1e-5, el_id_tight wrong 1.2e-2 / notLepton 6.5e-5.
  ZZ2L2Q: mu_id_tight 0.554, mu_tight_PFIsoTight 0.451; el_id_none 0.462, el_id_tight 0.261; trigger (gen pT 100-200): mu OR 0.962, Ele30 0.858, all e 0.913.
  Slow tasks: ttbar 8 jobs at T2_BE_IIHE running ~10 h (CPU 55%, finished jobs average ~3 h); ggZH_Hto2C all 10 remaining jobs at T2_IT_Pisa, 1.7-10 h, CPU 3-22% (ggZH bb jobs took <1 h). No failures; resubmission not done (needs user decision).
- 2026-11-21 hourly check 10: merged (0 missing) and analysed `DYto2L-4Jets_MLL-50_PTLL-600_MLM` (19/19): mu_id_tight 0.734, mu_tight_PFIsoTight 0.644; el_id_none 0.738, el_id_tight 0.503.
  Trigger vs leading gen lepton pT (bins 0/30/50/100/200/400/1000): Ele30 0.27/0.65/0.63/0.41/0.29/0.63, all stored paths 0.96/0.98/0.98/0.99/0.995/0.99; muon OR 0.95-0.99 above 100 GeV.
  In boosted-Z events the single isolated Ele30 efficiency falls to 0.3-0.4 above 100 GeV while the full set stays above 0.98 (the non-isolated paths recover it).
  Still running: DY 400-600 (1 job), ttbar (8), ZZto4L (3, plus 2 failed), ggZH cc (10).
- 2026-11-21 hourly check 11: merged (0 missing) and analysed `DYto2L-4Jets_MLL-50_PTLL-400to600_MLM` (20/20): mu_id_tight 0.790, mu_tight_PFIsoTight 0.717; el_id_none 0.712, el_id_tight 0.512; trigger vs leading gen lepton pT (bins 0/30/50/100/200/400/1000): Ele30 0.27/0.52/0.64/0.69/0.94/0.91, all stored e paths 0.93/0.98/0.98/0.99/0.99/0.98, muon OR 0.34/0.69/0.95/0.98/0.99/0.97. Still running: ttbar (8 jobs, T2_BE_IIHE), ZZto4L (3, plus 2 failed), ggZH cc (10, T2_IT_Pisa).

## Prescales of the stored HLT paths (reported by the user, 2026-11-21)
Unprescaled: IsoMu24, Mu50, CascadeMu100, HighPtTkMu100; Ele30/32/35_WPTight_Gsf; Ele115, Ele135, Ele50_PFJet165; DoubleEle33_CaloIdL_MW, Ele23_Ele12 (with and without DZ); Photon200.
Prescaled: `HLT_Photon175`, effective luminosity 0.55 fb^-1 of an actual 35.2 fb^-1 (about 1.6%), so it is not usable for the trigger choice and is left out of the trigger sets (it is only in the stored bits).
Consequence: every path in the EGM sets of `leptonStudy.py` is unprescaled, so the efficiencies need no prescale weighting; Ele30 is not specially preferred over Ele32/Ele35 on prescale grounds.

## Production results and decision summary (2026-11-21)
All 18 samples merged and analysed with `leptonStudy.py --json` (one JSON per sample in `notes/ZX_careful_AN/step2_results/`; ggZH->cc has 2/11 jobs, accepted). AN appendix A.5 holds the tables, figures and observations; `ZX_careful_step2_summary.md` lists the findings and the decisions needed before step 3. The hourly CRAB monitor is no longer needed.
