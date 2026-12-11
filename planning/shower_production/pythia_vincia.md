# Pythia 8 and Vincia: catalogue of shower and hadronisation variations

Input to `planning/Vpol_shower_production_plan.md` (user decision of 2026-12-11: one comprehensive generator-level
shower production; first a full list, pruned afterwards). Scope: every Pythia 8.317 / Vincia setting or built-in weight
that can change the particle content, energy flow, charge flow or angular structure of a W → q q' jet from a top decay,
or the W kinematics. Herwig is covered elsewhere.

## Contents
1. [Conventions and sources](#1-conventions-and-sources)
2. [Findings that are not obvious](#2-findings-that-are-not-obvious)
3. [Catalogue](#3-catalogue) (A final-state shower, B recoil and resonance decays, C ME corrections and matching,
   D ISR, E MPI and beam remnants, F colour reconnection, G hadronisation, H decays and QED, I tunes,
   J Vincia, K technical)
4. [What shares one shower run as weights](#4-what-shares-one-shower-run-as-weights)
5. [What needs a separate shower run, and what needs new parton level](#5-separate-shower-runs-and-new-parton-level)
6. [Our setup against CMS Summer24](#6-our-setup-against-cms-summer24)
7. [Not determined from the documentation](#7-not-determined-from-the-documentation)

## 1. Conventions and sources

**Path abbreviations** (every value below is quoted from these files; "file:line" is the line of the setting's
definition):
- `X:` Pythia 8.317 manual, `/cvmfs/sft.cern.ch/lcg/releases/LCG_109/MCGenerators/pythia8/317/x86_64-el9-gcc13-opt/share/Pythia8/xmldoc/`;
  `T:` and `E:` the `tunes/` and `examples/` directories next to it; `UH` = `X:UpdateHistory.xml`.
- `X309:` the Pythia 8.309 manual used by CMS, `/cvmfs/cms.cern.ch/el8_amd64_gcc12/external/pythia8/309-d0cc659066c4ce30e87773cccde7738d/share/Pythia8/xmldoc/`.
- `C:` `/cvmfs/cms.cern.ch/el8_amd64_gcc12/cms/cmssw/CMSSW_14_0_9/src/Configuration/Generator/python/`
  (`C:PS` = `PSweightsPythia/PythiaPSweightsSettings_cfi.py`, `C:common` = `Pythia8CommonSettings_cfi.py`,
  `C:R3/` = `MCTunesRun3ECM13p6TeV/`).
- `PROV:` `edmProvDump` of one MiniAOD file per RunIII2024Summer24 sample (`TTtoLNu2Q_TuneCP5`, `_Par-ERD-On`,
  `_TuneCP5CR1`, `_TuneCP5CR2`, all `powheg-pythia8`), in `/uscms_data/d3/srothman/vpolgen/scratch_claude/showercat/web/prov_*.txt`
  (run 2026-12-11): the GEN-step configuration CMS actually used.
- `V:` `analysis/studies/vpol/gen/vpolgen.cc` (nominal settings lines 105-126); `VAR:` `analysis/studies/vpol/gen/variations/`.
- `AN:` `notes/Vpol_tt_semi_AN/` (`syst_table_had.tex`, `recoil_table.tex`: shifts measured with the current nominal,
  recoil option 0).
- Default comparison 8.309 → 8.317: every setting of both manuals was extracted
  (`/uscms_data/d3/srothman/vpolgen/scratch_claude/showercat/scripts/defaults.py`, outputs `d309.json`, `d317.json`);
  where this catalogue says "CMS = ours", the two defaults agree.

**Columns.** *Ours*: the current `vpolgen` nominal (CP5 settings from `V:105-114`, CMS common settings `V:116-118`,
otherwise the Monash tune files `T:Monash2013*.cmnd` loaded by `Tune:pp 14` / `Tune:ee 7`, otherwise the 8.317
default). *CMS*: Summer24 GEN (Pythia 8.309, see §2.1). *How*: **W** = event weight in one shower run; **R** =
separate shower run on the same LHE events; **P** = new parton level (LHE). *Size* (an **expectation**, not a result,
unless marked *measured*): **L** large, |Δρ₀₀| ≳ 0.04, comparable to Herwig − Pythia (+0.05, `AN:syst_table_had.tex`);
**M** medium, 0.01–0.04; **S** small, below the statistical precision of 0.006–0.009 per 100 fb⁻¹; **U** unknown.
*Measured* shifts are ρ₀₀ for W⁺ / W⁻ from `AN:syst_table_had.tex` unless the recoil table is named.

**Calibration of the expectations.** MPI off moves ρ₀₀ by +0.45 and CR off by −0.26 (`AN:syst_table_had.tex`): the
underlying event inside the W jet is a first-order effect, so tune-level MPI and CR parameters are rated M by default,
not S. FSR μ_R ×2 moves it by −0.05, no MEC by −0.04, the RF recoil option by +0.016 (`AN:recoil_table.tex`).

## 2. Findings that are not obvious

1. **CMS Summer24 GEN ran Pythia 8.309.** The SIM step of `TTtoLNu2Q_TuneCP5` ran in CMSSW_14_0_18 and that of the
   ERD-On, CR1 and CR2 samples in CMSSW_14_0_21 (`PROV:` "Processing History"); both releases ship
   `pythia8/309-d0cc659...` (`config/toolbox/.../pythia8.xml` of each release). The nominal sets no recoil option, so it
   runs the 8.309 default `TimeShower:recoilToColoured = on` (`X309:` default; = our `recoilStrategyRF = 1`,
   `X:TimelikeShowers.xml:832`). This closes question 13 of `Vpol_tt_semi_QUESTIONS.md` ("confirm the GEN release").
2. **Defaults that changed between 8.309 and 8.317** (from the full default comparison; only these, within the
   shower, hadronisation, MPI, CR, decay and Vincia settings): `StringFragmentation:stopMass` 1.0 → 0.8
   (`X:StringFragmentation.xml:63`, "reduced in version 8.316"); `MultipartonInteractions:nSample` 1000 → 100000, now
   the total number of samplings, not per bin (UH, 8.313); `Vincia:Tune` 0 → −1 (UH 8.313: "Users must now explicitly
   switch on the VINCIA tune"); `Tune:preferLHAPDF` 2 → 0 (both we and CMS set 2). Renamed settings with a changed
   default: `recoilStrategyRF` (8.310, replacing `recoilToColoured`, whose default on is option 1) has default 0
   since 8.314, with the new `weightRF = 1` (UH 8.310, 8.314, 8.315). New behaviour at unchanged defaults:
   the Lund-function aExtra bug fix (8.315) is undone for all shipped tunes by `StringZ:useOldAExtra = on`
   (`T:Monash2013-ee.cmnd`); "a bug causing the popcorn destructive interference mechanism to not work has been fixed"
   (UH, 8.312/8.313; no switch to restore it); `ParticleDecays:allowPhotonRadiation` (set on by CMS, `C:common:12`)
   no longer exists in 8.317 and is replaced by `HadronLevel:QED` (`X:MasterSwitches.xml:183`, default off); Dire was
   removed in 8.316 (`X:PartonShowers.xml:11`; `PartonShowers:model` max = 2, line 25).
3. **`TimeShower:recoilToColoured` is still registered in 8.317 (`X:TimelikeShowers.xml:1079`) but not read**: the
   string occurs neither in `lib/libpythia8.so` nor in `include/Pythia8/*.h`, while `recoilStrategyRF`, `weightRF` and
   `recoilRFUseParents` do (inference from `strings`; test: two seeded runs with the flag on and off give identical
   events). A card that sets it does nothing silently.
4. **Our PS weights are not CMS's.** Ours: 8 groups (μ_R ×√2^±1, ×2^±1, ISR and FSR separately), `nFlavQ` 6,
   `MPIshowers` off, `overSampleFSR/ISR` 3/2, `FSR/ISRpTmin2Fac` 4/4 (`V:123-126`, defaults). CMS: 44 groups (adds
   ×4^±1 "Con" and 32 decorrelated μ_R and cNS variations per branching type), `nFlavQ = 4`, `MPIshowers = on`,
   `overSample` 10/10, `pTmin2Fac` 20/20 (`C:PS`, identical in `PROV:`). The FSR ×½ shift has a weight-fluctuation
   error of ±0.027 against ±0.006 for ×2 (`AN:syst_table_had.tex`); a larger oversampling reduces the fluctuations
   "at the cost of a longer generation time" (`X:Variations.xml:95-110`). With `MPIshowers = on` the weights also vary
   the showers of MPI systems, whose radiation lands in our jet: a choice of definition, not a detail.
5. **Hadronisation weights exist in 8.317** (`X:HadronizationVariations.xml`): in-situ weights for aLund, bLund,
   rFactC, rFactB, StringPT:sigma and the flavour parameters ρ, ξ, x, y; "still experimental ... use at your own
   risk" and "the code will not warn you, in case you have no statistical coverage" (lines 1-25).
6. **Vincia in 8.317 has no automated uncertainty weights** (`X:Vincia.xml:633`) **and no matrix-element corrections**
   (`X:VinciaMECs.xml:5`), and its own tune is not applied unless asked (`Vincia:Tune` default −1,
   `X:Vincia.xml:515`). Our `VAR:vincia.cmnd` is therefore Vincia shower + CP5 hadronisation and MPI, without MECs;
   in 8.309 the same card would have loaded the Vincia tune (`X309:` default 0).
7. **CR does not touch the W → q q' partons in the nominal**: "the reconnection is carried out before resonance
   decays are considered by default. Colour inside a resonance therefore is not reconnected"
   (`X:ColourReconnection.xml`, MPI-based scheme section; `PartonLevel:earlyResDec` default off,
   `X:MasterSwitches.xml:105`). CMS provides the ERD-On sample (`PROV:` processParameters
   `'PartonLevel:earlyResDec = on'`); its CR1 and CR2 samples do not set it (`PROV:`).
8. **Our global-recoil variation uses a combination the manual advises against**: `VAR:globalRecoil.cmnd` sets only
   `globalRecoil = on`, with MECs on; the manual "strongly recommended to set TimeShower:MEcorrections = off"
   with global recoil (`X:TimelikeShowers.xml`, Global recoil section). Its −0.102 (`AN:recoil_table.tex`) is a
   technical extreme, not a model variation.
9. **CMS hdamp** (POWHEG, not Pythia) is 250 GeV nominal, 158 and 418 GeV varied, m_t = 172.5 GeV (`powheg.input`
   of the three Summer24 gridpacks in `/cvmfs/cms-griddata.cern.ch/phys_generator/gridpacks_tarball/CommonBkg/RunIII2024Summer24/Powheg/TT/`).
   For our MG LO tt̄ the Pythia-side analogue is the ISR power-shower dampening (D5).

## 3. Catalogue

### A. Final-state shower (simple shower): evolution, α_s, kernels, cutoff
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| A1 | `fsr:muRfac` (UncertaintyBands) | 1 / 1 | ×√2^±1, ×2^±1 (ours and CMS), ×4^±1 (CMS "Con") | W | rate and angular spread of all FSR in t → bW and W → q q' | L *measured*: ×2 −0.052/−0.056, ×½ +0.096±0.027/+0.065±0.023 | `X:Variations.xml:186,251`; `V:123-126`; `C:PS` |
| A2 | `fsr:Q2QG:`, `fsr:G2GG:`, `fsr:G2QQ:`, `fsr:X2XG:muRfac` | not used / all four ×2^±1 | ×2^±1 each | W | separates radiation off the W daughters (Q2QG) from gluon cascades and from b/t radiation (X2XG with `nFlavQ = 4`) | Q2QG L, G2GG M, G2QQ S, X2XG S | `X:Variations.xml:290-310`; `C:PS` |
| A3 | `fsr:cNS` (global or per branching type), `UncertaintyBands:cNSpTmin` | 0, cNSpTmin 5 GeV / per type ±2 | ±2 (manual default list, CMS) | W | non-singular (hard, wide-angle) part of the kernels; whether it acts on ME-corrected first emissions is not documented (§7) | U | `X:Variations.xml:55,186,255` |
| A4 | Weight controls: `UncertaintyBands:nFlavQ`, `MPIshowers`, `overSampleFSR/ISR`, `FSRpTmin2Fac/ISRpTmin2Fac`, `deltaAlphaSmax`, `muSoftCorr`, `type` | 6, off, 3/2, 4/4, 0.2, on, 0 / 4, on, 10/10, 20/20, 0.2, on, 0 | choose once (definition); `muSoftCorr` off is a variant of the μ_R variation | W (settings of A1-A3) | define which branchings are varied (FSR weights only above √FSRpTmin2Fac × pTmin: 1.0 GeV ours, 2.2 GeV CMS) and the weight spread | definition | `X:Variations.xml:43-120,238,305`; `C:PS` |
| A5 | `TimeShower:alphaSvalue`, or `TimeShower:renormMultFac` | 0.118 (CP5) / 0.118 | 0.1365 (Monash, CP1), 0.130 (CP2), A14 var2 0.111/0.139 around 0.127; renormMultFac 4^±1 = μ_R 2^±1 everywhere | R | as A1 but also below the weight threshold; `renormMultFac` is "equivalent to a change of alphaS(MZ)" | L | `X:TimelikeShowers.xml:174,266`; `T:Monash2013-ee.cmnd`; `C:R3/PythiaCP1/CP2Settings_cfi.py`; `T:ATLAS-A14-v±2.cmnd` |
| A6 | `TimeShower:alphaSorder`, `alphaSuseCMW` | 2, off (CP5) / same | order 1 (Monash), CMW on with lower α_s(m_Z) (e.g. 0.118 2-loop CMW in `E:main303.cc`) | R | running at low scales: soft multiplicity and small-angle structure | M | `X:TimelikeShowers.xml:184,202` |
| A7 | `TimeShower:alphaSmax`, `alphaSrenormShift` (new in 8.314) | −1 (off), 0 / not in 8.309 | renormShift: "variations ... by a factor 2-4 in either direction ... may be a reasonable starting point" (around 0 not defined; `E:main303.cc` uses 1); alphaSmax e.g. 4 (`E:main303.cc`) | R | infrared coupling near the cutoff: soft gluons and particle multiplicity inside the jet | U | `X:TimelikeShowers.xml:213,221` |
| A8 | `TimeShower:pTmin` | 0.5 (Monash, "kept fixed") / 0.5 | range 0.1-2.0; 1.0 in `E:main303.cc`, 0.9 in `T:Dire.cmnd` | R | shower-hadronisation boundary; strictly needs a hadronisation retune | M | `X:TimelikeShowers.xml:288` |
| A9 | g → q q̄: `TimeShower:weightGluonToQuark`, `scaleGluonToQuark`, `nGluonToQuark` | 4, 1.0, 5 / same (CMS aMC@NLO setting uses 1, `C:Pythia8aMCatNLOSettings_cfi.py:16`) | options 1-8; scale 0.25-1 for options 5-8; nGluonToQuark 4 (no g → b b̄) | R | rate and mass of adjacent opposite-charge pairs: charge flow and small-angle charge correlators | S | `X:TimelikeShowers.xml:744,775,1038` |
| A10 | First-order non-singular kernel terms `TimeShower:cEmitQ/C/B`, `cEmitG`, `cSplit/C/B` (new) | 0 / not in 8.309 | range ±5; 2.0 in `E:main303.cc`; documented "for processes that do not have MECs" | R | separate-run analogue of cNS | U | `X:TimelikeShowers.xml:961-982` |
| A11 | Second-order kernel terms `TimeShower:hEmitHard`, `hEmitColl`, `hEmitSoft`, `hSplitHard`, `hSplitColl` (new) | 0 / not in 8.309 | ranges ±40, ±20, ±20, ±40, ±20; no recommended values; hEmitSoft ≈ 0 with CMW | R | the only kernel variation documented to be "active also in the presence of MECs", and MECs matter here (C1) | U | `X:TimelikeShowers.xml:994-1020` |
| A12 | `TimeShower:phiPolAsym`, `phiPolAsymHard` | on, on / same | off | R | gluon-polarisation azimuthal asymmetry of g branchings: azimuthal energy flow | S | `X:TimelikeShowers.xml:783,787` |
| A13 | `TimeShower:recoilDeadCone` | on / same | off | R | suppresses g → gg radiation collinear with a massive recoiler (b in t → bWg); enters the weightRF denominator (B2) | S | `X:TimelikeShowers.xml:793,859` |
| A14 | FSR start scale of the hard process: `TimeShower:pTmaxMatch`, `pTmaxFudge`, `pTdampMatch`, `pTdampFudge` | 1 (wimpy, SCALUP), 1, 0, 1 / CMS POWHEG uses pTmaxMatch 2 with the POWHEG veto (`PROV:`) | pTmaxMatch 2; pTmaxFudge 0.25-2; pTdampMatch 1-4 with pTdampFudge 0.25-4 | R | hard radiation off the tops in production: top and W boost, extra jets near the W | S (jet), M (W kinematics) | `X:TimelikeShowers.xml:38,101,119,161` |
| A15 | `TimeShower:interleave`, `allowBeamRecoil`, `dampenBeamRecoil`, `allowMPIdipole` | on, on, on, off / same | off, off, off, on | R | FSR ordering against ISR/MPI and beam-remnant recoil of production FSR | S | `X:TimelikeShowers.xml:392,479,490,516` |
| A16 | `TimeShower:mMaxGamma` | 10.0 (default) / 4.0 (`PROV:` processParameters) | 4.0 | R | γ* → f f̄ splittings in the shower | S | `X:TimelikeShowers.xml:311` |
| A17 | Diagnostic switches `PartonLevel:FSRinProcess`, `FSRinResonances`, `TimeShower:QCDshower` | on / on | off (stage decomposition: FSRinResonances off removes the t and W decay showers) | R | decomposes the existing stage results | diagnostic | `X:MasterSwitches.xml:93,99`; `X:TimelikeShowers.xml:1033` |

### B. Recoil and resonance decays
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| B1 | `TimeShower:recoilStrategyRF` | 0 (8.317 default; nominal becomes 1 by the user's decision) / 1 (8.309 `recoilToColoured = on`, not overridden, `PROV:`) | 0 and 1 | R | who takes the recoil of radiation off the top colour line in t → bW: W direction and the gluons near the W jet | M *measured*: +0.016 ± 0.004 for 1 against 0 (`AN:recoil_table.tex`) | `X:TimelikeShowers.xml:811-857`; `VAR:recoilRF1.cmnd` |
| B2 | `TimeShower:weightRF` (option 0 only) | 1 / not in 8.309 | 0 (= pre-8.314 option 0, i.e. old `recoilToColoured = off`), 0.5 | R | strength of the RF eikonal correction of the W-recoil radiation pattern | M | `X:TimelikeShowers.xml:859` |
| B3 | `TimeShower:recoilRFUseParents` (option 0 only) | off / not in 8.309 | on ("still represents a valid variation") | R | momenta used in the eikonal ratio for hard emissions | S | `X:TimelikeShowers.xml:883` |
| B4 | `TimeShower:recoilToColoured` | registered, not read (§2.3) / on (8.309) | do not use with 8.317 | none | — | — | `X:TimelikeShowers.xml:1079`; `X309:TimelikeShowers.xml` |
| B5 | `TimeShower:globalRecoil`, `nMaxGlobalRecoil`, `globalRecoilMode`, `nMaxGlobalBranch`, `limitPTmaxGlobal` | off, 2, 0, −1, off / off | our card: on (mode 0, MECs on, §2.8); the configuration CMS uses for aMC@NLO: on, nMax 1, mode 2, nMaxGlobalBranch 1, limitPTmaxGlobal on, MECs off, weightGluonToQuark 1 | R | recoil shared by the whole final state: no colour coherence | L *measured* −0.102 (technical extreme); for LO events not a physical model | `X:TimelikeShowers.xml:575-637`; `C:Pythia8aMCatNLOSettings_cfi.py:8-16` |
| B6 | `TimeShower:interleaveResDec`, `resDecScaleChoice` | off, 1 / off, 1 | on with choice 0, 1, 2 | R | inserting the t and W decays into the production shower; the manual expects "only mild effects ... for SM resonances", option 2 larger in the tails | S | `X:TimelikeShowers.xml:402,417` |
| B7 | `PartonLevel:earlyResDec` | off / off (nominal), on (CMS ERD-On sample) | on | R | the W → q q' and b partons join the CR (F) | L/U (CR off moves ρ₀₀ by −0.26, and today the W strings are excluded from CR) | `X:MasterSwitches.xml:105`; `PROV:` ERD-On |
| B8 | `ColourReconnection:forceResonance` | off / off | on (only CR modes 1, 2; "not available for colored resonances") | R | extra CR among resonance-decay products; whether it acts on a W from a top is not documented | U | `X:ColourReconnection.xml:95` |
| B9 | `TimeShower:skipFirstMECinResDecIDs`, `skipFirstMECinHardProc` (new) | {}, off / not in 8.309 | {24} or {6} | R | splits the no-MEC shift (C1) into the W-decay and the top-decay MEC | diagnostic | `X:TimelikeShowers.xml:728,736` |
| B10 | `Beams:strictLHEFscale` | off (decay products start at M/2) / off | on (SCALUP for decay products) | R | start scale of the decay showers; the W-decay shower is bounded by m_W/2 anyway (inference) | S | `X:BeamParameters.xml:162` |
| B11 | LHE handling: `LesHouches:setQuarkMass`, `mRecalculate`, `matchInOut` | 1, −1, on / same | massless-b LHE (diagnostic samples of `make_lhe.py`) get masses assigned | R | technical consistency of the decay kinematics | S | `X:LHEF.xml:170,259,277` |

### C. Matrix-element corrections and matching
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| C1 | `TimeShower:MEcorrections` | on / on | off | R | first-emission ME correction in t → bWg and W → q q' g (hardest gluon in the W jet) | L *measured* −0.039 ± 0.004 (`AN:recoil_table.tex`) | `X:TimelikeShowers.xml:706`; `VAR:noMEC.cmnd` |
| C2 | `TimeShower:MEafterFirst`, `MEextended` | on, on / on, on | off each | R | ME correction of later emissions of dipole ends that did not radiate yet; mass dampening in unmatched decays | S-M | `X:TimelikeShowers.xml:710,719` |
| C3 | `SpaceShower:MEcorrections`, `MEafterFirst` | on / on | off | R | no ISR MEC exists for g g → t t̄ ("notably for single γ*/Z⁰, W± and H⁰") — no effect expected (inference) | S | `X:SpacelikeShowers.xml:434,438,63` |
| C4 | Matching to higher orders: POWHEG hvq (`POWHEG:veto 1`, `pTdef 1`, `pTmaxMatch 2` for ISR and FSR) or MLM tt̄ + jets | none (LO tt̄, no extra partons) / POWHEG hvq, hdamp 250 GeV | POWHEG, MLM | P | hardest production emission and W boost; the decay showers stay Pythia's | M (W kinematics) | `PROV:`; `C:Pythia8PowhegEmissionVetoSettings_cfi.py` |
| C5 | Vincia MECs | not implemented in 8.317 | — | — | the Vincia variation (J1) also lacks C1 | — | `X:VinciaMECs.xml:5` |

### D. Initial-state shower
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| D1 | `isr:muRfac`; per type `isr:G2GG/G2QQ/Q2QG/X2XG:muRfac` | 1 / 1 | ×√2^±1, ×2^±1, ×4^±1 (CMS), per type ×2^±1 (CMS) | W | ISR jets: W boost, extra radiation and UE inside the W cone | M *measured*: ×2 −0.012/−0.011, ×½ +0.015/+0.014 | `X:Variations.xml:251-300`; `C:PS` |
| D2 | `isr:cNS` (global, per type) | 0 / per type ±2 | ±2 | W | hard ISR | S | `X:Variations.xml:257` |
| D3 | `isr:PDF:plus/minus/member/family` | none / none | members of the shower PDF | W | PDF ratios of the backward ISR evolution | S | `X:Variations.xml:267-282` |
| D4 | `SpaceShower:alphaSvalue`, `alphaSorder`, `alphaSuseCMW`, `renormMultFac` | 0.118, 2, off (CP5) / same | 0.1365 order 1 (Monash), A14 var3c 0.115/0.140 around 0.127 | R | as D1, also below the weight threshold | M | `X:SpacelikeShowers.xml:168,175,193,225`; `T:ATLAS-A14-v±3c.cmnd` |
| D5 | ISR start scale and dampening: `SpaceShower:pTmaxMatch`, `pTmaxFudge`, `pTdampMatch`, `pTdampFudge` | 0 (t t̄ has no u-b/g/γ in the final state, so power shower), 1, 3 (dampened since two tops), 1 / CMS POWHEG uses pTmaxMatch 2 with the veto | pTdampFudge 0.25-4 (A14 var3a 0.93/1.36 around 1.05); pTmaxMatch 1 (wimpy at SCALUP) or 2 with pTdampMatch 0; pTmaxFudge 0.25-2 (A14 0.83-1.00) | R | the Pythia analogue of hdamp: hard ISR jets, top-pair recoil, jets overlapping the W | M | `X:SpacelikeShowers.xml:38-160`; `T:ATLAS-A14-*.cmnd` |
| D6 | ISR regularisation: `SpaceShower:pT0Ref`, `ecmPow`, `pTmin`, `samePTasMPI` | 2.0, 0.0 (Monash), 0.2, off / same | pT0Ref 1.50-1.67 (A14 eigentunes); samePTasMPI on | R | soft ISR, UE-like activity | S | `X:SpacelikeShowers.xml:245,287,301,305` |
| D7 | `SpaceShower:rapidityOrder`, `rapidityOrderMPI` | on, on (Monash) / on, on (CP1-CP4 set off) | off | R | unordered wide-angle ISR into the jet cone | S-M | `X:SpacelikeShowers.xml:327,337`; `C:R3/PythiaCP1-4Settings_cfi.py` |
| D8 | `SpaceShower:dipoleRecoil` | off / off | on (not with `globalRecoil`) | R | local initial-final recoil: the colour partner (a top) takes ISR recoil, IF radiation pattern changes | S-M | `X:SpacelikeShowers.xml:382` |
| D9 | `SpaceShower:phiPolAsym`, `phiIntAsym`, `strengthIntAsym` | on, on, 0.7 / same | off; strength 0-1 | R | azimuthal ISR correlations | S | `X:SpacelikeShowers.xml:445-460` |
| D10 | `PartonLevel:ISR` | on | off | R | stage diagnostic (done in `VAR:stage*.cmnd`) | diagnostic | `X:MasterSwitches.xml:81` |

### E. Multiparton interactions and beam remnants
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| E1 | `PartonLevel:MPI` | on | off | R | UE inside the jet (diagnostic, not a systematic) | *measured* +0.454/+0.452 | `X:MasterSwitches.xml:76` |
| E2 | CP5 MPI: `MultipartonInteractions:pT0Ref`, `ecmPow`, `bProfile`, `coreRadius`, `coreFraction` | 1.41, 0.03344, 2, 0.7634, 0.63 / same | CP5 up: 1.407, 0.6671, 0.4281, CR range 4.881; down: 1.46, 0.6879, 0.7253, 4.691 | R | UE density and its fluctuations in the jet | M *measured*: up −0.005/−0.008, down +0.013/+0.016 | `X:MultipartonInteractions.xml:208,221,291,316,323`; `C:R3/PythiaCP5Tune{Up,Down}Settings_cfi.py` |
| E3 | `MultipartonInteractions:alphaSvalue`, `alphaSorder` | 0.118, 2 / same | A14 var1 0.121/0.131 around 0.126 (1-loop) | R | MPI rate | M | `X:MultipartonInteractions.xml:81,90`; `T:ATLAS-A14-v±1.cmnd` |
| E4 | `MultipartonInteractions:pTmin`, `Kfactor`, `enhanceScreening`, `pTmaxMatch`, `allowRescatter`, `allowDoubleRescatter` | 0.2, 1.0, 0, 0, off, off / same | rescatter on; enhanceScreening 1, 2 | R | MPI details | S | `X:MultipartonInteractions.xml:37,132,228,260,399,408` |
| E5 | `MultipartonInteractions:nSample` | 100000 total (8.317) / 1000 per bin (8.309) | version only | — | integration accuracy of the MPI normalisation | S | `X:MultipartonInteractions.xml:580`; UH 8.313 |
| E6 | Primordial kT: `BeamRemnants:primordialKThard`, `primordialKTsoft`, `halfScaleForKT`, `halfMassForKT`, `reducedKTatHighY` | 1.8, 0.9, 1.5, 1.0 (Monash), 0.5 / same | kThard 1.88 (A14), 2.29 (`T:Dire.cmnd`); off | R | t t̄ system recoil, W direction | S | `X:BeamRemnants.xml:84-114`; `T:Monash2013.cmnd` |
| E7 | `BeamRemnants:remnantMode` and remnant flavour parameters (`valencePower*`, `companionPower`, `allowJunction`, `beamJunction`) | 0 / 0 (1 in CP5-CR1) | 1 (required by CR mode 1) | R | colour structure of the remnant, input to CR | S | `X:BeamRemnants.xml:210-330`; `C:R3/PythiaCP5CR1TuneSettings_cfi.py` |

### F. Colour reconnection
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| F1 | `ColourReconnection:reconnect` | on | off | R | extreme (diagnostic) | *measured* −0.257/−0.262 | `X:ColourReconnection.xml:63` |
| F2 | `ColourReconnection:range` (mode 0) | 5.176 (CP5) / same | 4.881 / 4.691 (CP5 up/down); 1.80 (Monash); "tends to saturate" above 1, max 10 | R | fraction of MPI systems merged into the strings of the hard system | M | `X:ColourReconnection.xml:124`; `C:R3/` |
| F3 | `ColourReconnection:mode` 1 (QCD-based, with `BeamRemnants:remnantMode 1`) and 2 (gluon move) with their CP5-CR1/CR2 retunes | 0 / 0 (CMS samples CR1, CR2) | CP5-CR1, CP5-CR2 sets (`VAR:CP5CR1.cmnd`, `CP5CR2.cmnd`) | R | CR model | M *measured*: CR1 +0.010/+0.001, CR2 −0.020/−0.029 | `X:ColourReconnection.xml:67`; `PROV:` |
| F4 | Mode-1 parameters: `timeDilationMode/Par`, `m0`, `junctionCorrection`, `lambdaForm`, `nColours`, `allowJunctions`, `heavyLambdaForm` (new), `dipoleMaxDist` (new), `allowDiquarkJunctionCR` (new) | defaults 2/0.18, 0.3, 1.20, 0, 9, on, 0, 0, on / CR1: 8.58, 1.721, 0.238 | within the CR1 tune uncertainty (not given in CMSSW); heavyLambdaForm 1, 2; dipoleMaxDist > 0 | R | junction (baryon) and heavy-quark CR in mode 1 | S-M | `X:ColourReconnection.xml:239-381` |
| F5 | Mode-2 parameters: `m2Lambda`, `fracGluon`, `dLambdaCut`, `flipMode` | 1, 1, 0, 0 / CR2: 4.395, 0.9896 | m2Lambda "uncertain up to factors of 2"; flipMode 1-4 | R | gluon-move strength, flips | S-M | `X:ColourReconnection.xml:451-472` |
| F6 | CR with early decays: F3 combined with B7 | — / not provided (CR1, CR2 samples have no earlyResDec, `PROV:`) | CR1 + ERD, CR2 + ERD | R | lets the W strings reconnect under the other models | U | `X:MasterSwitches.xml:105` |
| F7 | Toy CR models of `include/Pythia8Plugins/ColourReconnectionHooks.h` (`E:main362`) | — | "to probe the potential worst-case spread" (top mass) | R + user hook | worst case for the W strings | U | `X:ColourReconnection.xml` intro |
| F8 | SK I / SK II (`mode` 3, 4) | — | "not suitable for hadronic collisions" | — | not recommended | — | `X:ColourReconnection.xml:67` |

### G. Hadronisation (string parameters, flavour, baryons, heavy-quark fragmentation, alternatives)
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| G1 | `StringZ:aLund`, `bLund` | 0.68, 0.98 (Monash) / same | CP5-CR1 0.38/0.64; Vincia tune 0.45/0.80; Dire tune 0.97/1.08 | W (`frag:aLund`, `frag:bLund`) | z of the leading hadrons: energy and charge carried by the hardest particles | M | `X:ZSelection.xml:31,35`; `X:HadronizationVariations.xml` keywords; `T:VinciaDefault.cmnd`, `T:Dire.cmnd` |
| G2 | Decorrelated Lund parameters `StringZ:deriveLundPars` with `avgZLund`, `rmsZLund`, `facALundDiquark`, `facALundSQuark` | 0 / not in 8.309 | avgZLund 0.375-0.615, rmsZLund 0.165-0.225 | R | the same physics as G1 with less a-b correlation | M | `X:ZSelection.xml:97-168` |
| G3 | `StringPT:sigma` | 0.335 (Monash) / same | 0.305 (Vincia tune), 0.2952 (Dire tune) | W (`frag:ptSigma`) | hadron pT about the string: small-angle EEC and charge correlators | M | `X:PTSelection.xml:25` |
| G4 | `StringPT:enhancedFraction`, `enhancedWidth`, `widthPreStrange`, `widthPreQQ0`, `widthPreQQ1` | 0.01, 2.0 (Monash, "kept fixed"), 1, 1, 1 / same (last two new) | ranges 0-1, 1-10 | R | tails of the string pT | S | `X:PTSelection.xml:46-71` |
| G5 | `StringFlav:probStoUD` | 0.217 (Monash) / same | 0.20 (CP5-CR1), 0.205 (Vincia tune) | W (`frag:rho`) | K± / K⁰ against π±: charge flow | S-M | `X:FlavourSelection.xml:23` |
| G6 | `StringFlav:probQQtoQ`, `probSQtoQQ`, `probQQ1toQQ0` | 0.081, 0.915, 0.0275 / same | 0.078 (CR1), 0.077 / 1.0 / 0.025 (Vincia tune) | W (`frag:xi`, `frag:x`, `frag:y`) | baryon fraction: charge of the leading particles | S | `X:FlavourSelection.xml:28,33,39` |
| G7 | Popcorn: `StringFlav:popcornRate`, `popcornSpair`, `popcornSmeson` | 0.5, 0.90, 0.50 / same values, but the popcorn interference bug was fixed after 8.309 | Vincia tune 0.75/0.75; popcornRate 0-2 | R | baryon-antibaryon correlations | S | `X:FlavourSelection.xml:310-326`; UH |
| G8 | Meson multiplets: `StringFlav:mesonUDvector`, `mesonSvector`, `mesonCvector`, `mesonBvector`, `etaSup`, `etaPrimeSup`, L = 1 rates | 0.50, 0.55, 0.88, 2.20, 0.60, 0.12, 0 / same | Vincia tune 0.42, 0.53, 1.3, 2.2, 0.5, 0.1 | R | resonance decays (ρ⁰ → π⁺π⁻) create opposite-charge pairs at small angles | S-M | `X:FlavourSelection.xml:73-286` |
| G9 | `StringZ:aExtraDiquark`, `aExtraSQuark`, `useOldAExtra` | 0.97, 0.0, on (Monash file) / 8.309 has the old behaviour by construction | aExtraDiquark 0.90 (Vincia), 1.349 (Dire); useOldAExtra off (bug-fixed Lund function: "impact on correlations between baryons and antibaryons ... overall event shapes are only mildly affected") | R | baryon spectra and correlations | S | `X:ZSelection.xml:48-80`; UH 8.315 |
| G10 | String joining: `StringFragmentation:stopMass`, `stopNewFlav`, `stopSmear`, `FragmentationSystems:mJoin`, `HadronLevel:mStringMin`, `MiniStringFragmentation:nTry` | 0.8, 2.0, 0.2, 0.3, 1.0, 2 / stopMass 1.0 (8.309) | stopMass 1.0 (CMS); ranges in the manual | R | the last two hadrons of each string, i.e. the soft middle of the W string | S | `X:StringFragmentation.xml:63-153` |
| G11 | `StringZ:rFactC` (charm Bowler) | 1.32 (Monash) / same | 1.15 (Vincia tune) | W (`frag:rFactC`) | charm fragmentation in W → c s (about half of hadronic W decays, from memory, unverified) | S-M | `X:ZSelection.xml:195` |
| G12 | `StringZ:rFactB`; Peterson `usePetersonB`, `epsilonB` | 0.855 / 0.855 in the sample, with CMS per-jet x_b weights: Bowler-Lund 1.056 (central), 1.252 (up), 0.8554 (down); Peterson ε_b 0.006037 (0.01006, 0.00365) | as CMS | W (`frag:rFactB`; Peterson: R) | matters only when the top's b is inside the W jet (merged tops) | S | `X:ZSelection.xml:199,277,292`; CMS: `WbWbX/BFragmentationAnalyzer` `test/condor.sub` (GitHub) |
| G13 | Non-standard heavy-quark a, b (`useNonstandardC/B`, `aNonstandard*`, `bNonstandard*`), `usePetersonC` | off / off | on with the documented ranges | R | heavy-flavour z shapes | S | `X:ZSelection.xml:221-296` |
| G14 | Junction fragmentation: `StringFragmentation:pNormJunction`, `eJunctionCutoff`, `mJunctionCutoff`, `eBothLeftJunction`, `eMaxLeftJunction`, `eMinLeftJunction`, `doStrangeJunctions`, `enhanceStrangeJunction`, `FragmentationSystems:mJoinJunction` | defaults / several new after 8.309 | documented ranges | R | relevant only with junctions (CR mode 1) | S | `X:StringFragmentation.xml:125-237` |
| G15 | Thermal string model `Fragmentation:model = 1` (`StringPT:temperature`, `tempPreFactor`, `StringFlav:BtoMratio`, `StrangeSuppression`) | 0 (Lund) / 0 | 1 (untuned with CP5) | R | exponential mT spectra and a different flavour selection | U | `X:HadronizationOverview.xml:34`; `X:ThermalFragmentation.xml:58-126` |
| G16 | Ropes and shoving: `Ropewalk:RopeHadronization`, `doShoving`, `doFlavour` (+ `r0`, `m0`, `gAmplitude`, `tShove`, `beta`, `StringFlav:kappa`) | off / off | on | R | strangeness and baryons in dense string environments; transverse pushes between overlapping strings | U | `X:RopeHadronization.xml:33-252` |
| G17 | Close packing (new): `ClosePacking:doClosePacking` (+ `enhanceStrange`, `enhancePT`, `enhanceDiquark`, `PT0`, `expNSP`, `expMPI`, `baryonSup`) | off / not in 8.309 | on | R | string tension rising with the local string density (UE) | U | `X:ClosePacking.xml:72-163` |
| G18 | `HadronLevel:BoseEinstein` (+ `BoseEinstein:Pion/Kaon/Eta`, `lambda`, `QRef`, `widthSep`) | off / off | on (lambda 1, QRef 0.2 GeV defaults) | R | shifts identical-boson momenta together: like-sign charged pairs at small angles | U | `X:MasterSwitches.xml:194`; `X:BoseEinsteinEffects.xml:79-107` |
| G19 | `HadronLevel:Rescatter` (+ `Rescattering:*`) | off / off | on ("rescattering and Bose-Einstein cannot be on at the same time", library message) | R | hadron rescattering in the dense final state | U | `X:MasterSwitches.xml:173`; `X:HadronicRescattering.xml:67-150` |
| G20 | `HadronLevel:all` (stage) | on | off | R | done (`VAR:stageFSR.cmnd`, `stageHad.cmnd`) | diagnostic | `X:MasterSwitches.xml:153` |

### H. Decays and QED
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| H1 | `ParticleDecays:limitTau0`, `tau0Max` | on, 10 mm / on, 10 mm | none: a definition (K⁰_S, Λ stable at generator level) to be matched to the analysis | — | which particles are final, hence the charge flow | definition | `X:ParticleDecays.xml:43,47`; `V:117-118`; `C:common:10-11` |
| H2 | Heavy-hadron decay tables: Pythia internal against EvtGen | Pythia / Pythia (CMS also has `TTtoLNu2Q_TuneCP5_13p6TeV_powheg-pythia8-evtgen`, Summer24, DAS); CMS B semileptonic BR weights `semilepbrup/down` | EvtGen | R (needs the EvtGen interface) | D-meson decays in W → c s change charged multiplicity and charge flow | S | DAS; `BFragmentationAnalyzer` README |
| H3 | QED FSR: `TimeShower:QEDshowerByQ`, `QEDshowerByL`, `QEDshowerByOther`, `QEDshowerByGamma`, `pTminChgQ`, `pTminChgL`, `alphaEMorder` | on, on, on, on, 0.5, 1e-6, 1 / same | off; pTminChgQ 0.1-2 | R (no QED weights: "have not yet been implemented") | photons from the W daughters and from the W itself | S | `X:TimelikeShowers.xml:244,292,296,1044-1060`; `X:Variations.xml:24` |
| H4 | QED in hadron decays: `HadronLevel:QED`, `TimeShower:gammaModeHad` | off, 1 / 8.309 `ParticleDecays:allowPhotonRadiation = on` | on (8.317 equivalent of CMS) | R | photons in two-body decays to lepton pairs | S | `X:MasterSwitches.xml:183`; `X:TimelikeShowers.xml:339`; `C:common:12` |
| H5 | Weak showers `TimeShower:weakShower`, `SpaceShower:weakShower` | off / off | on | R | W/Z emission off quarks | S | `X:TimelikeShowers.xml:683`; `X:SpacelikeShowers.xml:394` |
| H6 | Tau decays (`TauDecays:mode`, `tauPolarization`) | defaults | — | — | leptonic side only (event selection) | S | `X:ParticleDecays.xml:175-252` |

### I. Tune-level variations
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| I1 | CMS CP5 eigentunes up/down, CP5-CR1, CP5-CR2 | CP5 / CP5 (all four exist as Summer24 samples, DAS) | as E2, F3 | R | UE and CR tune uncertainty | M *measured* (E2, F3) | `C:R3/` |
| I2 | Other CMS tunes CP1-CP4 | — | CP1: Monash FSR (0.1365, 1-loop), NNPDF3.1 LO 0.130; CP2: FSR and ISR 0.130; CP3/CP4: 0.118 2-loop, NNPDF3.1 NLO/NNLO; each with its MPI/CR values; CP1-CP4 set `SpaceShower:rapidityOrder = off` | R (needs the LHAPDF sets) | different FSR α_s, MPI and CR together | M-L | `C:R3/PythiaCP{1,2,3,4}Settings_cfi.py` |
| I3 | Monash 2013 alone (`Tune:pp 14` without the CP5 overrides) | — | FSR 0.1365 1-loop, MPI pT0Ref 2.28, CR range 1.80, NNPDF2.3 LO | R | full tune swap | L | `T:Monash2013.cmnd`, `T:Monash2013-ee.cmnd` |
| I4 | ATLAS A14 central and its eigentune pairs (`Tune:pp 21`, 23-32) | — | var1 (MPI α_s, CR range), var2 (FSR α_s 0.111/0.139 with ISR pT0Ref), var3a/b/c (ISR) | R | an independent data-driven envelope; var2 is a FSR-α_s uncertainty | var2 L, others M | `X:Tunes.xml:392-438`; `T:ATLAS-A14-*.cmnd` |
| I5 | Other shipped tunes (CUETP8M1 `Tune:pp 18`, Detroit `33`, 4C, ...) | — | — | R | older or non-LHC-UE tunes | S (low priority) | `X:Tunes.xml:282-441` |
| I6 | Vincia tune (`Vincia:Tune 0` = `T:VinciaDefault.cmnd`) | — / 8.309 default with Vincia | see J2 | R | — | — | `X:Vincia.xml:515` |

### J. Alternative shower model inside Pythia: Vincia (Dire removed in 8.316)
No automated weights, no MECs (§2.6); all J entries are separate runs (R) with `PartonShowers:model = 2`.
| ID | Setting(s) | Default (8.317) | Variation values | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|
| J1 | `PartonShowers:model` | 1 (simple) | 2 (Vincia: antenna QCD, multipole QED, interleaved resonance decays) | different shower model | M *measured*: −0.007/−0.017 (`AN:syst_table_had.tex`), −0.012 ± 0.005 (`AN:recoil_table.tex`) | `X:PartonShowers.xml:25`; `VAR:vincia.cmnd` |
| J2 | `Vincia:Tune` | −1 | 0 (hadronisation and MPI retuned for Vincia: aLund 0.45, bLund 0.80, sigma 0.305, MPI pT0Ref 2.24, CR range 1.75, ...) | the model as its authors tuned it; in 8.309 the default | M-L | `X:Vincia.xml:515`; `T:VinciaDefault.cmnd` |
| J3 | `Vincia:alphaSvalue`, `alphaSorder`, `useCMW`, `renormMultFacEmitF`, `renormMultFacSplitF` | 0.118, 2, on, 0.66, 0.8 | renormMultFac × 2^±1 (FSR μ_R analogue), useCMW off | FSR rate | L | `X:VinciaQCD.xml:74,85,116,174,179` |
| J4 | `Vincia:cutoffScaleFF`, `alphaSmuFreeze`, `alphaSmax` | 0.75, 0.75, 2.0 | ranges 0.1-10 | IR end of the antenna shower | M | `X:VinciaQCD.xml:149,157,270` |
| J5 | `Vincia:kineMapFFemit`, `kineMapFFsplit` | 3 (Kosower), 2 (longitudinal) | 1 (ARIADNE), 2 ("by far the worst ... useful as an extreme case") | recoil sharing of 2 → 3 branchings | M | `X:Vincia.xml:363,400` |
| J6 | `Vincia:kineMapRFemit`, `kineMapRFsplit` | 1 (all non-colour-connected daughters recoil) | 2 (the W always recoils, "equivalent to ... recoilToColoured = off") | the Vincia analogue of B1 | M | `X:Vincia.xml:426,436` |
| J7 | `Vincia:sectorShower`, `sectorDamp`, `octetPartitioning` | on, 1.0, 0 (forced 1 for sectors) | sectorShower off (global antennae) with octetPartitioning 0/1; sectorDamp 0-1 ("almost entirely degenerate with variations of nonsingular terms") | antenna partitioning | S-M | `X:Vincia.xml:133,140,587` |
| J8 | `Vincia:modeSLC`, `CRinheritMode` | 2, 1 | 0, 1; 0, 2 | subleading colour and colour-tag inheritance | S | `X:VinciaQCD.xml:304,334` |
| J9 | `Vincia:interleaveResDec`, `resDecScaleChoice` | on, 1 | off; 0, 2 | resonance-decay insertion (default differs from the simple shower, B6) | S | `X:Vincia.xml:455,477` |
| J10 | `Vincia:helicityShower` | off | on ("only meaningful when helicity information is present in the Born-level events") | helicity-dependent antennae: W-polarisation-aware radiation in W → q q' g | U | `X:Vincia.xml:127` |
| J11 | `Vincia:nFlavZeroMass`, `ThresholdMC` | 4 (c massless), 1.5 | 3 (massive charm) | dead cone of c in W → c s | S | `X:Vincia.xml:114`; `X:VinciaQCD.xml` |
| J12 | `Vincia:EWmode` (+ `QEDmodeMPI`, `QEDmodeHadDec`) | 2 (multipole QED) | 1 (dipole), 0 (none), 3 (EW) | photon radiation | S | `X:VinciaEW.xml:21-72` |
| J13 | `Vincia:pTmaxMatch`, `pTdampMatch`, `pTdampFudge`, `pTmaxFudge` | 0, 3, 1.0, 1.0 | as D5 | ISR start scale and dampening in t t̄ | M | `X:Vincia.xml:174-228` |
| J14 | Vincia enhancement factors (`enhanceFacAll`, `enhanceFacBottom/Charm`, ...) | 1 | — | weighted sampling tool, not a variation | — | `X:VinciaQCD.xml:373-404` |

### K. Technical
| ID | Setting(s) | Ours / CMS | Variation values | How | Why it could matter | Size | Source |
|---|---|---|---|---|---|---|---|
| K1 | `Random:seed` | per job | other seeds | R | statistical floor of shower-run comparisons | *measured* −0.003 ± 0.005 / −0.005 ± 0.005 | `VAR:reseed.cmnd` |
| K2 | Pythia version: 8.317 against 8.309 (the CMS install exists on cvmfs) | 8.317 / 8.309 | rebuild `vpolgen` against 8.309 with the exact Summer24 settings | R + build | total of §2.2: stopMass, popcorn fix, recoil default, nSample, removed settings | M (dominated by B1, already measured) | §2.1-2.2 |
| K3 | `Main:timesAllowErrors`, `Check:epTolErr`, `SLHA:minMassSM`, `Beams:setProductionScalesFromLHEF` | 10000, 0.01, 1000, off / same | — | — | none | — | `V:116-117`; `C:common` |
| K4 | `Enhancements:doEnhance`, `EnhancedSplittings:List` (e.g. `fsr:G2BB`, `fsr:G2CC`) | off | — | W (compensating weight) | statistics of rare splittings, not a variation | — | `X:Variations.xml:348-449` |

**Entries per group** (variations, diagnostics and definitions counted): A 17, B 11, C 5, D 10, E 7, F 8, G 20, H 6,
I 6, J 14, K 4; 108 in all.

## 4. What shares one shower run as weights

All of the following can be produced in the nominal run; groups are products of the individual variations, and
Pythia tracks each individual variation once (`X:Variations.xml:170-232`).
- **UncertaintyBands** (simple shower only): `fsr:`/`isr:` `muRfac` and `cNS`, globally or per branching type
  (G2GG, Q2QG, G2QQ, X2XG; `nFlavQ` decides whether b and t are X), and the ISR-shower PDF members
  (`isr:PDF:plus/minus/member/family`). Not available: QED, MPI parameters, recoil, MEC switches, kernels
  A10-A11, any Vincia setting. Below `FSRpTmin2Fac × TimeShower:pTmin²` and `ISRpTmin2Fac × SpaceShower:pT0Ref²`
  nothing is varied, and cNS only above `cNSpTmin` (5 GeV) (`X:Variations.xml:55-92`).
- **VariationFrag** (`X:HadronizationVariations.xml`): in-situ groups of `frag:aLund`, `bLund`, `rFactC`, `rFactB`,
  `ptSigma`, `xi` (probQQtoQ), `rho` (probStoUD), `x` (probSQtoQQ), `y` (probQQ1toQQ0); post-hoc reweighting to any
  value if the string breaks are stored (`VariationFrag:z`, `pT`; flavour post-hoc via `VariationFrag:flav`).
  The in-situ weight is read with the usual weight interface (`info.getGroupWeight(0)` in `E:main263.cc:131`,
  `info.weightValueByIndex(numberOfWeights()-1)` in `E:main264.cc:129`), so `vpolgen`'s loop over all weights
  (`V:164-165`) would store it (inference). Not covered: aExtraDiquark, popcorn, vector-meson rates, joining
  parameters, Peterson, any model switch.
- **Enhancements** (K4): statistics tool, compatible weights.
- **Hard-process weights in the LHE** (μ_R, μ_F, PDF, EFT): parton level, carried through the shower unchanged.

**Cost.** The manual gives no numbers: variations take "additional CPU time (albeit much less than would be required
for independent runs)" (`X:Variations.xml:28`); larger `overSample` factors cost "a longer generation time"
(`X:Variations.xml:95-110`); post-hoc kinematic fragmentation storage "increases the memory footprint of each event"
(`X:HadronizationVariations.xml:39`), "5 doubles, and 2 integers ... per string break (both accepted and rejected)"
(UH 8.317), flavour post-hoc "10 doubles per string" (`E:main264.cc:16-17`). The overhead in `vpolgen` has to be
measured on a pilot (nominal with 8 weights against 44 CMS weights with oversampling 10 against + VariationFrag).

## 5. Separate shower runs and new parton level

**Separate shower run on the same LHE events (R):** every model switch and every parameter not listed in §4:
A5-A17, B1-B11, C1-C3, D4-D10, E1-E7, F1-F8, G2, G4, G7-G10, G13-G20, H2-H5, I1-I5, all of J, K1-K2. The
weight-reachable parameters (A1-A3, D1-D3, G1, G3, G5, G6, G11, G12) also deserve one explicit run each at the
largest value used, as the closure test of the weights (the "rerun" comparison of `E:main263.cc`).

**New parton level (P):**
- hdamp and the NLO matching of the production (POWHEG hvq: CMS hdamp 250/158/418 GeV, §2.9; MLM t t̄ + jets, CMS
  `TT-3Jets...madgraphMLM` exist in Summer24, DAS) — C4;
- m_t (CMS Summer24 samples at 166.5, 169.5, 171.5, 173.5, 175.5, 178.5 GeV, DAS), Γ_t, m_W, Γ_W (from the LHE);
- hard-process μ_R, μ_F and PDF (LHE weights), spin correlations and the decay treatment (MadSpin or decay chain),
  massless or massive b in the LHE;
- the shower start scale through the LHE `SCALUP` (A14, D5 start from it), set by the MadGraph scale choice;
- helicity information in the LHE for `Vincia:helicityShower` (J10): the decay-chain sample `TTsemi_chain` carries
  helicities ±1 for the W daughters (first event of `/uscms_data/d3/srothman/vpolgen/TTsemi_chain/Events/run_01/unweighted_events.lhe.gz`);
  the MadSpin output was not checked.

## 6. Our setup against CMS Summer24

Differences between `vpolgen` (as committed) and the Summer24 GEN step, apart from the parton level (MG LO against
POWHEG hvq) and the version (8.317 against 8.309):
1. recoil: option 0 with weightRF 1 against `recoilToColoured = on` (= option 1): being fixed (plan WP3c);
2. PS weights: 8 against 44 groups and different weight controls (§2.4);
3. `TimeShower:mMaxGamma` 10 against 4.0 (CMS ttbar processParameters, `PROV:`);
4. `ParticleDecays:allowPhotonRadiation = on` (CMS) has no 8.317 setting; the equivalent is `HadronLevel:QED = on`;
5. `StringFragmentation:stopMass` 0.8 against 1.0 (default change), popcorn bug fix (no switch).
Identical: CP5 (`V:106-114` against `C:R3/PythiaCP5Settings_cfi.py:5-25` and `PROV:`), the common settings except item 4.

## 7. Not determined from the documentation

1. Whether `cNS` variations (A3, D2) act on emissions that receive MECs (first emission in t → bW and W → q q').
   From memory, unverified: Mrenna-Skands (2016) apply non-singular variations only where no MEC is used. Test:
   per-event `fsr:Q2QG:cNS` weights in a run with ISR, MPI and hadronisation off (`VAR:stageFSR.cmnd`).
2. Whether UncertaintyBands weights are consistent with the RF eikonal reweighting of option 0 (`weightRF`) and with
   `recoilStrategyRF = 1`. Test: weight against rerun with `TimeShower:renormMultFac` (A5) for both options.
3. Whether VariationFrag weights are valid with `useOldAExtra = on` (set by every shipped tune), with popcorn on
   (both flavour examples set `popcornRate = 0` and `HadronLevel:Decay = off`, `E:main263.cc:66-67`,
   `E:main264.cc:46-47`, without saying why), with CR mode 1 junctions and with the Monash `aExtraDiquark`. Test:
   weight against rerun closure, and the n_eff and 1 − μ diagnostics of `E:main263.cc:219-228`.
4. Whether Pythia's W → q q' g MEC uses the W polarisation or the polarisation-averaged matrix element (the manual
   does not say; from memory, unverified: averaged). This decides how much J10 (Vincia helicity shower) can differ.
5. Whether `ColourReconnection:forceResonance` (B8) acts on the decay products of a W from a coloured top.
6. Whether the MadSpin LHE files carry helicities (needed for J10).
7. The CPU cost of each weight family (§4).
8. Whether the Monash values hard-coded in 8.309 equal the 8.317 tune files (8.309 ships no `tunes/` directory);
   test: `pythia.settings.listChanged()` after `Tune:pp 14` in both versions.
9. Whether 8.309 behaved as the new 8.317 switch `ColourReconnection:allowDiquarkJunctionCR = on` (default), which
   matters for comparing our CR1 with the CMS CR1 sample.
10. Recommended ranges for the second-order kernel terms (A11), `alphaSmax` and `alphaSrenormShift` (A7), and the
    CP5-CR1/CR2 parameter uncertainties (F4, F5): none in the manual or in CMSSW.
