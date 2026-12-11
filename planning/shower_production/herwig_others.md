# Herwig 7, CMS's Herwig and other shower programs: catalogue of variations

Input to the one comprehensive generator-level shower production (user decision of 2026-12-11: first a full list,
pruned afterwards). Scope: every Herwig 7 setting or built-in weight that can change the particle content, energy
flow, charge flow or angular structure of a W → q q' jet from a top decay, or the W kinematics; the CMS Herwig
configuration against ours; one row per other shower program. Pythia and Vincia are in `pythia_vincia.md`.

## Contents
1. [Conventions and sources](#1-conventions-and-sources)
2. [Findings that are not obvious](#2-findings-that-are-not-obvious)
3. [Catalogue](#3-catalogue) (A evolution and recoil, B kinematics reconstruction and partners, C coupling and
   cutoff, D splittings and masses, E spin and soft correlations, F hard emission in the decays, G scale weights,
   H dipole shower, I tunes as packages, J cluster hadronisation, K colour reconnection, L MPI and remnants,
   M hadron decays and stable particles, N QED and EW, O PDFs and masses, P alternative hadronisation, Q version)
4. [What shares one run as weights, what needs a run](#4-weights-and-runs)
5. [The CMS Herwig configuration against ours](#5-the-cms-herwig-configuration-against-ours)
6. [A CMS-like card for Herwig 7.3.0](#6-a-cms-like-card-for-herwig-730)
7. [Other shower programs](#7-other-shower-programs)
8. [Open checks](#8-open-checks)

## 1. Conventions and sources

**Path abbreviations** ("file:line" is the line of the setting):
- `H:` Herwig 7.3.0p1 of LCG_109, `/cvmfs/sft.cern.ch/lcg/releases/LCG_109/MCGenerators/herwig++/7.3.0p1/x86_64-el9-gcc13-opt/share/Herwig/`
  (`H:Sh` = `defaults/Shower.in`, `H:Had` = `defaults/Hadronization.in`, `H:UE` = `defaults/UnderlyingEvent.in`,
  `H:Dip` = `defaults/DipoleShowerDefaults.in`, `H:dec` = `defaults/decayers.in`, `H:sn/` = `snippets/`).
- `H72:` CMS Herwig 7.2.2, `/cvmfs/cms.cern.ch/el9_amd64_gcc12/external/herwig7/7.2.2-f393fd81ce0068fb388e2ab6574ef077/share/Herwig/`
  (the build of CMSSW_15_0_22; CMSSW_14_0_9, 14_0_21, 14_0_24_patch1, 14_1_9 and 12_4_14_patch3 all use 7.2.2).
- `C:` `/cvmfs/cms.cern.ch/el8_amd64_gcc12/cms/cmssw/CMSSW_14_0_9/src/Configuration/Generator/python/Herwig7Settings/`
  (`C:7p1` = `Herwig7_7p1SettingsFor7p2_cfi.py`, `C:CH3` = `Herwig7CH3TuneSettings_cfi.py`, `C:LHE` =
  `Herwig7LHECommonSettings_cfi.py`, `C:Pow` = `Herwig7LHEPowhegSettings_cfi.py`, `C:MG` =
  `Herwig7LHEMG5aMCatNLOSettings_cfi.py`, `C:PSW` = `Herwig7PSWeightsSettings_cfi.py`, `C:Stab` =
  `Herwig7StableParticlesForDetector_cfi.py`).
- `McM:` fragments from the McM public API (`.../mcm/public/restapi/requests/get_fragment/<prepid>`, prepid from
  `dasgoclient -query="config dataset=..."`), saved in `/uscms_data/d3/srothman/vpolgen/scratch_claude/showercat/frag_*.txt`:
  `TOP-Run3Summer22wmLHEGS-00038` (tW, Powheg+Herwig, CMSSW_12_4_14_patch3), `HIN-RunIIIpp5p36Winter24wmLHEGS-00059`
  (tt̄ 5.36 TeV, Powheg+Herwig, CMSSW_14_1_9), `HIG-RunIII2024Summer24wmLHEGS-01948` (VBF H, Powheg+Herwig,
  CMSSW_14_0_24_patch1), `HIG-RunIII2024Summer24wmLHEGS-00923` (EWK ℓℓjj, MadGraph LO+Herwig, CMSSW_14_0_21). DAS
  has no 13.6 TeV tt̄ Herwig sample (queries `/TT*herwig7*/*/MINIAODSIM`, `/TTto*herwig*/*/MINIAODSIM`, 2026-12-11).
- `dsc:` the interface value, default and options printed by `fulldescribe` in a `Herwig read` of the repository
  (7.3.0p1: `catalogue.txt`; 7.2.3p2 of LCG_106: `cat723.txt`; both in the scratch directory above, scripts
  `gen_describe.py`, `parse.py`, `compare.py` there).
- `RN73`: Herwig 7.3 release note, arXiv:2312.05175v2 (read through its arXiv HTML, 2026-12-11). `BRS`: Bewick,
  Ferrario Ravasio, Richardson, Seymour, arXiv:1904.11866 (the recoil schemes; cited in `H:sn/EvolutionScheme-*.in`).
- `ours` = `analysis/studies/vpol/gen/herwigLHE.in` (7.3.0 defaults wherever the card is silent). `CMS` = effective
  value of the Run 3 Powheg tt̄/tW fragments (7.2.2 defaults + `C:LHE` + `C:Pow` + `C:7p1` + `C:CH3` in the order of
  `McM:TOP-...-00038`); differences of the other fragments are stated.

**Columns.** Setting | ours | CMS | variations that make sense | W (event weight in one run) or R (separate shower
run on the same LHE) | why it can matter here | size class (expectation, not a measurement; large ≳ 0.03 in ρ00,
medium 0.01–0.03, small < 0.01, unknown) | source. Measured anchors: Herwig nominal vs Pythia +0.049, `General`
reconstruction +0.037, maximum-scale partner −0.082, dipole shower −0.022 (fit shift of ρ00, `notes/Vpol_tt_semi_AN/recoil_table.tex`).
"From memory, unverified" marks anything not read from a file or page today.

## 2. Findings that are not obvious

1. **Our Herwig and Pythia samples use different stable-particle definitions.** Pythia: `ParticleDecays:tau0Max = 10`
   mm (`vpolgen.cc:117-118`). Herwig: `DecayHandler:MaxLifeTime` −1 (no limit, `dsc`), so K0S, Λ, Σ±, Ξ, Ω are decayed:
   in `/uscms_data/d3/srothman/vpolgen/herwigtest/events.hepmc` (made with a card identical to `herwigLHE.in`) every
   K0S (981), Λ/Λ̄ (672), Σ±, Ξ, Ω has status 2; K0L is stable. `vpolhepmc.cc:113` keeps status 1. K0S → π+π− and
   Λ → pπ− add charged particles to the W jet in Herwig only, which biases every charge-flow comparison between the
   two and (less) the energy flow. CMS sets `MaxLifeTime 10*mm`, `LifeTimeOption Average` (`C:Stab:5-6`). Fix for every
   Herwig run: those two lines.
2. **Herwig 7.3.0p1 violates 4-momentum in about 1–2 % of our tt̄ events, by 20–300 GeV; 7.2.3p2 does not.** Same
   LHE chunk (`TTsemi/chunks/chunk_0.lhe.gz`), seed 12345, counts of "Momentum imbalance" (BasicConsistency):

   | card | 7.3.0p1 | 7.2.3p2 |
   |---|---|---|
   | `herwigLHE.in` | 0/50, 1/150, 2/300 | 0/150 |
   | + `ColourReconnector:Algorithm Plain`, prob. 0.4712 | 2/50, 3/150 | 0/150 |
   | + `KinematicThreshold Static` | 3/300 | — |
   | + `EvolutionScheme-Q2.in` | 7/300 | — |
   | + `ReconstructionOption General` | 5/300 | — |
   | + `DoISR No` | 8/300 | — |
   | + `Interactions QCD` | 4/300 | — |
   | + MPI off | 5/300 | — |
   | + hadronisation and decays off | 6/300 | — |
   | full CMS-like card (Section 6) | 3/50 | — |

   In the one event dissected (event 65 of the `General` run) the final-state sum is (0, 0, 0; 13600) GeV after
   step 1 and (−49.5, 49.1, −45.6; 13532.6) after the shower step (`stepsum.py` on `LHE-S12345.log`): the loss arises
   in the shower step, not in hadronisation or decays. Largest run per configuration in 7.3.0: ≈ 52/2900 events over
   14 configurations (including four 50-event bisection runs of the CMS-like card); 7.2.3: 0/300 over two
   configurations, where ≈ 3–5 would be expected at the 7.3.0 rates (inference, rough: all runs share the first LHE
   events and the seed, and the 50/150/300 runs of one card are nested). Not yet known: whether the lost momentum
   belongs to the W jet. Test: run
   10k events of `herwigLHE.in` through `vpolhepmc`, flag events by the sum of final-state momenta, and compare the
   W-jet mass and E1C of flagged and unflagged events; and the same in the existing Herwig ntuples. Until then the
   Herwig 7.3 numbers carry an unquantified defect.
3. **The CMS α_s of the angular-ordered shower depends on the order of `parameterSets` in the fragment.** `C:7p1:7`
   reads `Tune-Q2.in`, which in 7.2.2 sets the single `AlphaQCD:AlphaIn 0.1244` (`H72:sn/Tune-Q2.in:9`); `C:CH3:31`
   sets `AlphaQCD:AlphaIn 0.118`. The TOP tW and HIN tt̄ fragments list `hw_7p1SettingsFor7p2` before
   `herwig7CH3AlphaS` (α_s = 0.118); the HIG VBF H and EWK MadGraph fragments list it after (α_s = 0.1244). The rest
   of Tune-Q2 (pT_min 1.136 GeV, Q2 scheme, cluster parameters) holds in both.
4. **Our 7.3.0 FSR coupling is far below CMS's.** 7.3.0: `AlphaQCDFSR:AlphaIn 0.102337`, `AlphaQCDISR:AlphaIn 0.1185`,
   `pTmin 0.654714` GeV (`H:Sh:116,121,200`); CMS 7.2.2: one coupling 0.118 (or 0.1244), pT_min 1.136. `RN73` Table 4:
   7.3.0 AlphaIn 0.102, pT_min 0.655, retuned together with the new cluster fission; the same table lists 0.126 for 7.2.0,
   while 7.2.2/7.2.3 `Shower.in` has 0.1186 (unresolved). In 7.3 `AlphaQCD` no longer exists: CMS's
   `set /Herwig/Shower/AlphaQCD:AlphaIn` cannot be used as is, and 7.3's `Tune-Q2.in` sets only `AlphaQCDFSR`
   (`H:sn/Tune-Q2.in:9`).
5. **CMS provides no CH3 up/down variation in CMSSW**; the only standard Herwig variation is the 18 shower-scale
   weights of `C:PSW` (in the TOP and HIN tt̄ fragments, not in the HIG ones). Directory listing of `C:` (no other
   tune files); whether CH3 eigentunes exist elsewhere: from memory, unverified that they do not.
6. **The CMS 7.2.2 binary does not run standalone here**: `Herwig-cms --version` segfaults (rc 139) in a cmsenv of
   CMSSW_15_0_22 on the el9 login node (2026-12-11). Herwig 7.2.3p2 of LCG_106 (`x86_64-el9-gcc13-opt`) runs, and its
   `Shower.in`, `Hadronization.in`, `UnderlyingEvent.in`, `Partons.in`, `LHE.in`, `DipoleShowerDefaults.in`,
   `Tune-Q2.in`, `EvolutionScheme-Q2.in` are identical to CMS's 7.2.2 (`diff`, 0 lines). So the CMS configuration is
   reproducible exactly in inputs (not in code: 7.2.2 → 7.2.3 bug fixes) with 7.2.3p2, outside CMSSW.
7. **Herwig can hadronise with the Lund string**: TheP8I 2.0.4 is in LCG_109 (`MCGenerators/thep8i/2.0.4`, built
   against Pythia 8.317; `share/TheP8I/HerwigLHCTheP8I.in:10-14` swaps the `HadronizationHandler` for
   `TheP8I::StringFragmentation`). `RN73` §3.6: the string model with the angular-ordered shower "has been tuned to LEP
   and LHC data sets", but the tune is not in the installed files (`TheP8IDefaults.in` holds particle/decayer setup only).
8. **Herwig's dipole shower has its own tune file**, `H:sn/Dipole_AutoTunes_gss.in` (α_s 0.118 with CMW for all kernels,
   IR cutoff 1.000896 GeV, its own cluster parameters); our `herwigDipole.in` uses the angular-ordered hadronisation
   tune instead. The tune predates 7.3's dynamic threshold (inference: it does not set `KinematicThreshold`).
9. **The EW shower is off by default in the installed 7.3.0**: `ShowerHandler:Interactions` is set to `QEDQCD`
   (`H:Sh:53`, `dsc` cur=2, class default ALL), although `RN73` calls QCD+QED+EW "the new default scheme".
10. **`RN73` §2.2 recommends** the pT-preserving scheme "to estimate shower uncertainties induced by the recoil scheme"
   and discourages the virtuality-preserving (Q2) scheme, "as it deteriorates the formal logarithmic accuracy" — the
   scheme CMS uses.

## 3. Catalogue

### A. Evolution variable and recoil scheme (angular-ordered shower)
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `ShowerHandler:EvolutionScheme` (and `PowhegShowerHandler:`) | DotProduct | Q2 | pT, Q2, DotProduct (each with its own tune, block I) | R | decides which of q̃, p_T, q² is preserved in multiple emission, i.e. the kinematics of every emission in the W and top decay showers | large | `H:Sh:111`, `dsc`, `H:sn/EvolutionScheme-*.in`, `BRS` |
| `KinematicsReconstructor:FinalFinalWeight` (the "Veto" of DotProduct-Veto) | Yes | No (Q2 snippet) | Yes, No | R | rejects final-state emissions whose reconstructed kinematics violate the ordering | medium | `H:Sh:45`, `H:sn/EvolutionScheme-DotProduct(-Veto).in:9` |
| `*SplitFn:StrictAO` | Yes | No (Q2 snippet) | Yes, No | R | strict angular ordering across QCD and QED emissions; part of each scheme | small | `H:Sh:129-171`, `H:sn/EvolutionScheme-*.in:11-18` |

### B. Kinematics reconstruction and colour partners
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `KinematicsReconstructor:ReconstructionOption` | Colour3 | Colour3 (Powheg); General (EWK MadGraph fragment, `C:MG`) | General, Colour, Colour2, Colour3, Colour4 | R | how the recoil of the jets is shared among colour-connected systems; sets the W direction after showering | medium (measured −0.012 for General) | `H:Sh:42`, `dsc`, `herwigGeneral.in` |
| `KinematicsReconstructor:InitialStateReconOption` | SofterFraction | SofterFraction (Powheg); Rapidity (`C:MG`) | Rapidity, Longitudinal, SofterFraction | R | ISR recoil; moves the tt̄ system, hence the W in the lab frame | small | `H:Sh:43`, `dsc` |
| `KinematicsReconstructor:InitialInitialBoostOption` | LongTransBoost | LongTransBoost | OneBoost, LongTransBoost | R | same, for the boost after ISR | small | `H:Sh:44` |
| `PartnerFinder:PartnerMethod` | Random | Random | Random, Maximum | R | choice of the colour partner that sets the starting scale (cone) of gluon emission; decides how much the W quarks radiate | large (measured −0.13 between the two) | `H:Sh:39`, `LHE.in:96`, `herwigMaximum.in` |
| `PartnerFinder:ScaleChoice` | Partner | Partner | Partner, Different | R | same family: independent scales per partner | medium (inference) | `H:Sh:40`, `LHE.in:97` |
| `PartnerFinder:QEDPartner` | All | All | All, IIandFF, IF | R | QED partners only | small | `dsc` |

### C. Coupling and cutoff
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `AlphaQCDFSR:AlphaIn` | 0.102337 | 0.118 (or 0.1244, finding 3) | 0.102 (7.3), 0.1136/0.1186/0.1074/0.1244 (the four 1904.11866 tunes), 0.118 (CH3) | R (a scale factor is a weight, G) | normalisation of all final-state radiation, including the t and W decay showers and the decay ME corrections (`Top:AlphaS`, `WDecayer:AlphaS` = `AlphaQCDFSR`, `H:dec:21592,21971`) | large | `H:Sh:121`, `H:sn/Tune-*.in:9` |
| `AlphaQCDISR:AlphaIn` | 0.1185 | 0.118 | as above | R | ISR, MPI remnants; W kinematics | small | `H:Sh:116` |
| `AlphaQCD*:NumberOfLoops` | 2 | 2 | 1, 2, 3 | R | running | small | `H:Sh:115,120` |
| `AlphaQCD*:NPAlphaS`, `Qmin` | Const, 0.935 | same | Zero, Const, Linear, Quadratic, Exx1, Exx2 | R | non-perturbative freezing; soft region | small | `H:Sh:113-114`, `dsc` |
| `AlphaQCD*:ThresholdOption` | Constituent | same | Constituent, Current | R | flavour thresholds | small | `dsc` |
| CMW kernels for g→gg, q→qg | off | off | `read snippets/CMWinQtiledShower.in` (sets α_s 0.118 both, CMW splitting functions) | R | CMW scheme of soft emission; needs a retune (snippet only sets 0.118) | medium | `H:sn/CMWinQtiledShower.in:9-77` |
| `PTCutOff:pTmin` | 0.654714 GeV | 1.136 GeV | 0.655, 0.924, 0.958, 0.900, 1.136 (the tunes) | R | shower cutoff; amount of perturbative vs cluster radiation at small angles | medium | `H:Sh:200`, `H:sn/Tune-*.in:10` |

### D. Splittings and masses
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `GtoQQbarSplitFn:AngularOrdered` | Yes | Yes (VBF H fragment sets it explicitly) | Yes, No | R | g → q q̄ inside or outside the angular-ordered cone; sets where q q̄ pairs (charge) sit in the jet | unknown (charge flow) | `H:Sh:152`, `McM:HIG-...-01948` |
| `*SplitFn:ScaleChoice` (argument of α_s) | FromAngularOrdering | same | pT, Q2, FromAngularOrdering | R | rate of g → q q̄ vs g → gg; charge flow | unknown | `dsc` |
| `GtoQQbarSudakovFSR:PDFmax`, `Gto{bb,cc}barSudakovFSR` | technical | same | — | — | overestimate only | none | `H:Sh:263-278` |
| g → q q̄ flavours in FSR | u d s c b t | same | drop c, b (snippets `DipoleShowerFour/FiveFlavours` are dipole only) | R | heavy-flavour pairs in the W jet | small | `H:Sh:323-328` |
| `ShowerHandler:UseConstituentMasses` | Yes | Yes | Yes, No (with `ClusterHadHandler:Reshuffle`) | R | partons put on constituent shells after the shower; the 7.3 hadronisation-correction recipe (`RN73` §7) | small | `dsc` |
| `/Herwig/Particles/g:ConstituentMass` | 0.95 GeV | 0.95 | 1.04 (`H7Hadrons.in`), 0.95 | R | gluon mass before the non-perturbative g → q q̄; cluster masses | medium | `dsc`, `H:sn/H7Hadrons.in:32` |

### E. Spin and soft correlations
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `ShowerHandler:SpinCorrelations` | Yes | Yes | Yes, No | R | azimuthal correlations of g → q q̄ and g → gg in the shower; the W decay angles themselves come from the LHE (MadSpin) | small (inference) | `H:Sh:54` |
| `ShowerHandler:SoftCorrelations` | Singular | Singular | No, Full, Singular | R | soft-gluon spin correlations | small | `H:Sh:55` |
| `SpinHadronizer` (post-hadronisation, 7.3 only) | on | absent in 7.2 | on, off (`erase EventHandler:PostHadronizationHandlers 0`) | R | quark polarisation to hadrons (Falk–Peskin ω) | small | `H:defaults/HerwigDefaults.in:106`, `H:Had:131`, `dsc` |

### F. Hard emission in the t and W decays (ME corrections, POWHEG)
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `ShowerHandler:HardEmission` | MECorrection | MECorrection | None, MECorrection, POWHEG | R | hardest gluon in t → bW and W → q q' from the matrix element; POWHEG uses the decayers' own Sudakov (`Top:Prefactor`, `WDecayer:Prefactor` exist) | large (Pythia analogue: no MEC −0.039) | `dsc` |
| `ShowerHandler:MECorrMode` | HardPlusSoft | HardPlusSoft | HardPlusSoft, Hard, Soft | R | dead-zone filling (hard) vs reweighting of shower emissions (soft) | large/medium | `H:Sh:110`, `dsc` |
| `Top:UseMEForT2`, `WDecayer:UseMEForT2` | ME | ME | ME, Shower | R | how the T2 region of the decay is filled | medium | `dsc` |
| `Top:FinalEnhancementFactor`, `InitialEnhancementFactor`, `pTmin` | 2.3, 1, 1 GeV | same | — | — | sampling only (pTmin: lower limit of the hard emission) | small | `dsc` |
| decays treated by the shower | `SplitHardProcess Yes`, `DecayInShower` 6, 23, 24, 25 | same | `SplitHardProcess No` | R | the LHE t → bW and W → q q' are showered as decays with their ME corrections (inference from the interfaces; test: `LimitEmissions OneFinalStateEmission` and the W-jet mass) | large if off | `dsc` |
| recoil in t → bW emission | fixed by the scheme | same | none as a switch | — | from memory, unverified: the decay-shower recoil of the b emission is taken by the W system | — | — |
| `ShowerHandler:HardScaleFactor`, `HardScaleProfile`, `MaxPtIsMuF`, `RestrictPhasespace`, `HardVetoReadOption` | 1, none, Yes, Yes, AllCollisions | same | HardScaleFactor 0.5–2; profile scales | R | starting scale of the production shower (SCALUP); decay showers start at the resonance mass (inference) | small (W jet), medium (ISR) | `LHE.in:92-93`, `dsc` |

### G. Scale variations as weights
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `do ShowerHandler:AddVariation <name> <μR> <μF> <All/Hard/Secondary>` + `SplittingGenerator:Detuning` | none | 18 weights: μR=μF ∈ {1.141, 0.707, 2, 0.5, 4, 0.25} × {All, Hard, Secondary}, Detuning 2.0 | the same 18; or μR only | W | renormalisation scale of α_s in every splitting; "Hard" = first (primary) interaction, which for our LHE includes the t and W decay showers (inference from `ShowerVariation.h`: `firstInteraction`, `secondaryInteractions` = MPI) | medium–large | `C:PSW:7-25`, `H:../../include/Herwig/Shower/ShowerVariation.h:22-50` |
| `ShowerHandler:RenormalizationScaleFactor`, `FactorizationScaleFactor`, `AlphaQCDFSR:ScaleFactor` | 1 | 1 | 0.5, 2 | R | the same as a full run; checks the weights | medium–large | `dsc` |
Our `vpolhepmc.cc:91` writes `PSWeight` empty ("no shower variations"): the HepMC named weights must be read to use G.

### H. Dipole shower (`/Herwig/DipoleShower/`)
| setting | ours (`herwigDipole.in`) | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| dipole shower instead of angular-ordered | variation | — | on, plus `OffShellInShower 6, −6, 24, −24` | R | different evolution (p_T-ordered Catani–Seymour dipoles), different decay recoil | large (measured −0.07 vs AO) | `herwigDipole.in`, `H:Dip` |
| its own tune | not used | — | `read snippets/Dipole_AutoTunes_gss.in` | R | cluster parameters tuned with the dipole shower (ClMaxLight 3.055, ClPowLight 0.999, PSplitLight 0.778, ClSmrLight 0.699, b mass 4.70, SngWt 0.927, DecWt 0.631) | medium | `H:sn/Dipole_AutoTunes_gss.in:1-33` |
| `NLOAlphaS:input_alpha_s`, `scale_factor`, kernels `CMWScheme` | 0.118, 1, off | — | 0.118 with `CMWScheme Factor` (tune), scale 0.5–2 | R (or W via AddVariation, from memory unverified for the dipole shower) | α_s of all dipoles | large | `dsc`, `H:sn/Dipole_AutoTunes_gss.in:41-118` |
| `*Kinematics:IRCutoff` | 1.014 (FF), 1.0 GeV | — | 1.0009 (tune), 0.5–1.5 | R | cutoff | medium | `H:Dip:586-596` |
| `DipoleShowerHandler:PowhegDecayEmission` | Yes | — | Yes, No | R | POWHEG-like hardest emission in decays | medium | `dsc` |
| `DipoleShowerHandler:RealignmentScheme` | PreserveRapidity | — | PreserveRapidity, EvolutionFractions, CollisionFrame | R | ISR realignment; W kinematics | small | `dsc` |
| `ChainPtOrdering:Ordering` | Pt | — | Pt, Virtuality [experimental] | R | ordering | medium | `dsc` |
| `DoSubleadingNc`, `SubleadingNcEmissionsLimit`, `DensityOperatorEvolution` | Off, 0 | — | On with limit 1–2 | R | subleading-colour corrections to the first emissions | small–unknown | `dsc` |
| `SpinCorrelations` | Yes | — | Yes, No | R | as E | small | `dsc` |
| four vs five flavours | five (`DipoleShowerFiveFlavours.in`: massless c, b) | — | four flavours | R | b, c masses in the dipole shower | small | `H:sn/DipoleShowerFiveFlavours.in:5-25` |

### I. Tunes as packages (shower + hadronisation retuned together)
| package | content | W/R | source |
|---|---|---|---|
| 7.3.0 default (ours) | DotProduct + veto; α_s FSR 0.102, ISR 0.1185; pT_min 0.655; dynamic threshold | R | `H:Sh`, `H:Had`, `RN73` Table 4 |
| `Tune-DotProduct-Veto.in` (= 7.2 default) | α_s 0.1186, pT_min 0.958, light 3.649/2.780/0.899 | R | `H:sn/Tune-DotProduct-Veto.in:9-25` |
| `Tune-DotProduct.in` | α_s 0.1136, pT_min 0.924, light 3.653/2.000/0.935 | R | `H:sn/Tune-DotProduct.in:9-25` |
| `Tune-pT.in` | α_s 0.1074, pT_min 0.900, light 4.204/3.000/0.914 | R | `H:sn/Tune-pT.in:9-25` |
| `Tune-Q2.in` (CMS) | α_s 0.1244, pT_min 1.136, light 3.141/1.353/0.831 | R | `H:sn/Tune-Q2.in:9-25` |
| `H7Hadrons.in` | `Hw7Selector` with a forbidden-hadron list, α_s 0.1195 both, pT_min 0.931, light 3.154/2.000/0.847, g mass 1.040, `Split ud` | R | `H:sn/H7Hadrons.in:1-199` |
| `Dipole_AutoTunes_gss.in` | with the dipole shower (H) | R | as H |
| CH3 (CMS) | MPI/CR only (block L) on top of Tune-Q2 | R | `C:CH3` |
Caveat: the four 1904.11866 tunes were made with the 7.2 static cluster threshold; in 7.3 they run with the dynamic
threshold unless `KinematicThreshold Static` is set (inference: the snippets do not set it).

### J. Cluster hadronisation (`/Herwig/Hadronization/`)
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `ClusterFissioner:ClMaxLight`, `ClPowLight`, `PSplitLight` | 3.5287, 1.8494, 0.9142 | 3.141, 1.353, 0.831 | the tune values (I) | R | which clusters split and how; hadron multiplicity and the energy flow at small angles | medium | `H:Had:86-88` |
| `ClusterDecayer:ClSmrLight`, `ClDirLight` | 0.78, Preserve | 0.78, Preserve | 0–1 smearing; Isotropic | R | whether hadrons keep the direction of the perturbative quark; the angular memory of the W quarks | medium | `H:Had:89-90` |
| `ClusterFissioner:KinematicThreshold` (+ `KineticThresholdShift` 0.08844, `ProbablityPowerFactor` 6.486, `ProbablityShift` −0.87875) | Dynamic | none (7.2: static) | Static, Dynamic | R | the 7.3 dynamic threshold of cluster splitting; retuned with α_s | medium | `H:Had:80-83`, `RN73` |
| `ClusterFissioner:Fission`, `FissionMassScale`, `FissionPwt*` | default | — | new | R | alternative fission kinematics (7.3 infrastructure) | unknown | `dsc`, `RN73` |
| `MassMeasure` (ClusterFissioner, HadronSelector, PartonSplitter) | Mass | — | Mass, Lambda | R | mass measure for the dynamic strangeness | unknown | `dsc` |
| `EnhanceSProb` (same three), `MassScale`, `DecayMassScale` | No | — | Scaled, Exponential | R | mass-dependent strangeness enhancement; K/π ratio, charge carried by kaons | small–medium (charge flow) | `dsc` |
| `PartonSplitter:Split`, `SplitPwtSquark` | uds, 0.824 | uds, 0.824 | ud (H7Hadrons), 0.5–1 | R | flavour of the non-perturbative g → q q̄ | small–medium | `H:Had:117-118` |
| `HadronSelector:PwtSquark`, `PwtDIquark` | 0.374, 0.331 | 0.737, 0.383 | the tunes | R | strange and baryon fractions; charge carried by kaons, protons | medium (charge flow) | `H:Had:122,125` |
| `HadronSelector:SngWt`, `DecWt` | 0.8905, 0.4163 | 0.74, 0.62 | the tunes | R | singlet/decuplet baryons | small | `H:Had:126-127` |
| `HadronSelector:Mode`, `BelowThreshold`, class `Hw7Selector` | Hwpp, All, HwppSelector | same class | Kupco; Lightest; Hw7Selector | R | hadron selection | small | `H:Had:128-129`, `H:sn/H7Hadrons.in` |
| charm: `ClMaxCharm`, `ClPowCharm`, `PSplitCharm`, `ClSmrCharm`, `SingleHadronLimitCharm` | 3.95, 2.559, 0.994, 0.163, 0 | 3.564, 2.089, 0.928, 0.141, 0.011 | the tunes | R | W → c s is about half of W → hadrons: charm hadronisation and D decays sit inside the W jet | medium | `H:Had:101-106` |
| bottom: `ClMaxBottom`, `ClPowBottom`, `PSplitBottom`, `ClSmrBottom`, `SingleHadronLimitBottom` | 3.757, 0.547, 0.625, 0.078, 0 | 2.900, 0.518, 0.365, 0.070, 0 | the tunes | R | only through the b near or inside the W jet (merged regime, overlap) | small | `H:Had:93-98` |
| `ClusterHadHandler:Reshuffle`, `ReshuffleMode` | No, Global | — | Yes/ColourConnected (with `UseConstituentMasses No`) | R | event-by-event hadronisation corrections (`RN73` §7); a tool, not a variation | — | `dsc` |

### K. Colour reconnection (`ColourReconnector`)
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `ColourReconnection` | Yes | Yes | Yes, No | R | whether W-jet clusters can be reconnected to the b, the other top or the beam remnants; mass and large-angle energy flow of the W jet | medium | `H:Had:46` |
| `Algorithm` | Baryonic | Plain | Plain, Statistical, Baryonic, BaryonicMesonic | R | the reconnection model (Plain in 7.3.0 raises the momentum-violation rate, finding 2) | medium | `H:Had:47`, `C:7p1:11` |
| `ReconnectionProbability`, `ReconnectionProbabilityBaryonic` | 0.95, 0.7 | 0.4712 (Plain) | tune ± | R | strength | medium | `H:Had:56-57`, `C:CH3:35` |
| Statistical: `AnnealingFactor`, `AnnealingSteps`, `TriesPerStepFactor`, `InitialTemperature` | 0.9, 50, 5, 0.1 | (7.2: 0.21, 10, 0.66, 0.01) | — | R | only with Statistical | small | `H:Had:50-53` |
| BaryonicMesonic probabilities, `StepFactor`, `MesonToBaryonFactor`, `Junction` | 0.5, 0.5, 0.5, 0.05, 0.5, 1, 1.333, Yes | — | — | R | only with BaryonicMesonic | unknown | `H:Had:60-66,72` |
| `OctetTreatment`, `PrePlainCR`, `LocalCR`, `CausalCR`, `CR2BeamClusters`, `MaxDistance` | All, No, No, No, No, 1e50 fm | — | Final; Yes | R | which clusters may reconnect (CausalCR/LocalCR: space-time locality, needs `IncludeSpaceTime`) | small–unknown | `H:Had:69-75` |

### L. MPI, underlying event, remnants
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| MPI on/off (`ShowerHandler:MPIHandler NULL`) | on | on | off | R | UE energy inside the ungroomed AK8 W jet | medium | `H:Sh:20` |
| `MPIHandler:pTmin0`, `InvRadius`, `Power`, `EnergyExtrapolation` | 2.87, 1.1, 0.31, PowerModified | 3.04, 1.284, 0.1362, Power | the two sets | R | UE activity | small–medium | `H:UE:48-50,70`, `C:CH3:36-38`, `C:7p1:16` |
| `MPIHandler:DiffractiveRatio`, `softInt`, `twoComp`, `colourDisrupt` | 0.25, Yes, Yes, 0 | 0.21 | — | R | soft UE | small | `H:UE:67,77,88` |
| `RemnantDecayer:PtDistribution`, `ladderMult`, `ladderbFactor`, `MultiPeriph` | FlatOrdered, 0.6, 0, Yes | Default, 0.63, 0 | — | R | soft-ladder model | small | `H:defaults/Partons.in:17`, `H:UE:57-61`, `C:7p1:25-31` |
| `MEMinBias:OnlyValence` | (7.3 default) | 0 | — | R | minimum bias only | none here | `C:7p1:20` |
| `ShowerHandler:IntrinsicPtGaussian` | 2.2 GeV | 2.2 | 0–3 | R | primordial kT; tt̄ recoil | small | `H:Sh:67` |

### M. Hadron decays and stable particles
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `DecayHandler:MaxLifeTime`, `LifeTimeOption` | −1 (all decayed), Average | 10 mm, Average | 10 mm (to match Pythia) | R | definition of the stable final state (finding 1) | medium–large for charge flow (a definition fix, not a variation) | `dsc`, `C:Stab:5-6` |
| EvtGen for b hadrons | not built (no `HwEvtGenInterface.so` in LCG_109; `H:dec:23723` `#read EvtGenDecayer.in`) | not built in CMS 7.2.2 either | — | — | b decays only; not reachable | small | `H:defaults/Decays.in:31-32` |
| Herwig's own c-hadron decays | default | default | — | — | D decays inside the W jet; no alternative in the installation | small | `H:dec` |

### N. QED and electroweak radiation
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| `ShowerHandler:Interactions` | QEDQCD | QCDandQED (7.2) | QCD, QEDQCD, ALL (with the EW shower) | R | photons from the W quarks; EW q → q W/Z negligible at these scales | small | `H:Sh:53`, `dsc` |
| `read snippets/YFS.in` | no | no | yes | R | YFS photons off W/Z decay leptons; leptonic side only | small | `H:sn/YFS.in` |
| `SOPHTY:ColouredTreatment` | None | None | Radiation | R | QED in decays with coloured particles | small | `dsc` |

### O. PDFs and masses
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| shower PDF (`ShowerHandler:PDFA/B`) | CT14lo (`ShowerLOPDF`) | NNPDF31_nnlo_as_0118 | the two | R | ISR backward evolution | small | `H:defaults/PDF.in:40`, `C:CH3:15-16` |
| MPI and remnant PDF | CT14lo | NNPDF31_lo_as_0130 | the two | R | UE | small | `H:defaults/PDF.in:43-44`, `C:CH3:19-25` |
| `/Herwig/Particles/t:NominalMass` | 172.69 (7.3 default) | 172.5 (`C:Pow:11`; 7.2.2 default is 174.2) | 172.5 to match the LHE | R | top line shape in the shower and decays | small | `H:defaults/quarks.in:32`, `H72:defaults/quarks.in:32` |

### P. Alternative hadronisation
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| Lund string after the Herwig shower (TheP8I) | cluster | cluster | `create TheP8I::StringFragmentation /TheP8I/Handlers/StringFrag/StringFragmenter libTheP8I.so`, set it as `HadronizationHandler`, `EventGenerator:Strategy /TheP8I/StdStrategy` | R | isolates the hadronisation model at fixed shower (the cluster/string difference enters both Pythia–Herwig comparisons now) | large/unknown | `thep8i/2.0.4/.../share/TheP8I/HerwigLHCTheP8I.in:9-14`, `RN73` §3.6 |
Not run yet: whether TheP8I accepts our LHE events with resonances and which string tune to use (the `RN73` tune is not
installed; the Pythia default is Monash).

### Q. Version
| setting | ours | CMS | variations | W/R | why | size | source |
|---|---|---|---|---|---|---|---|
| Herwig version | 7.3.0p1 (LCG_109) | 7.2.2 (CMSSW) | 7.2.3p2 (LCG_106, el9-gcc13; same input files as CMS 7.2.2) | R | all of the above at once plus code changes (HQET heavy hadrons, the new ISR recoil, EW splitting functions, the momentum-violation defect) | large | finding 6 |

## 4. Weights and runs
- **One run, as weights:** only the shower scale variations of block G (and the LHE weights). Everything else needs a
  separate shower run on the same LHE events (no new parton level is needed for any Herwig entry).
- **Separate runs, grouped:** a run per evolution scheme with its tune (I), per partner/reconstruction option (B), per
  hard-emission mode (F), per hadronisation parameter set (J, I), per CR model (K), MPI off (L), dipole with and without
  its tune (H), the string (P), the CMS-like card in 7.3.0 and the CMS configuration in 7.2.3p2 (Q).
- Every run should carry the MaxLifeTime fix (M) and, until finding 2 is resolved, the momentum-violation count.

## 5. The CMS Herwig configuration against ours
CMS blocks, in the order of the Run 3 Powheg tt̄/tW fragments (`McM:TOP-...-00038` and `HIN-...-00059`:
`hw_lhe_common_settings`, `hw_lhe_powheg_settings`, `hw_7p1SettingsFor7p2`, `herwig7CH3PDF`, `herwig7CH3AlphaS`,
`herwig7CH3MPISettings`, `herwig7StableParticlesForDetector`, `hw_PSWeights_settings`, `hw_user_settings`):

| setting | ours (7.3.0) | CMS Powheg (7.2.2) | CMS MadGraph LO (`HIG-...-00923`) | source |
|---|---|---|---|---|
| LHE reader, handlers, `VarNegWeight`, `RescaleEnergy`, `NoCuts` | as `LHE.in` | same (+ `EventNumbering LHE`) | same | `C:LHE:7-36` |
| `MaxPtIsMuF`, `RestrictPhasespace` | Yes, Yes | Yes, Yes | Yes, Yes | `C:LHE:37-38`, `C:Pow:7-8` |
| `PartnerMethod`, `ScaleChoice` | Random, Partner | Random, Partner | Random, Partner | `C:LHE:39-40` |
| `ReconstructionOption`, `InitialStateReconOption`, `InitialInitialBoostOption` | Colour3, SofterFraction, LongTransBoost | Colour3, SofterFraction, LongTransBoost | General, Rapidity, LongTransBoost (the MG5aMCatNLO block, used for LO) | `C:MG:7-9`, `McM:HIG-...-00923:36-42` |
| `SpinCorrelations` | Yes | Yes | Yes | `C:MG:10` |
| top mass | 172.69 | 172.5 | 172.5 | `C:Pow:11`, `C:MG:11` |
| evolution scheme | DotProduct, FinalFinalWeight Yes, StrictAO Yes | Q2, No, No | Q2, No, No | `C:7p1:7`, `H72:sn/EvolutionScheme-Q2.in` |
| α_s (shower) | FSR 0.102337, ISR 0.1185 | one coupling, 0.118 | one coupling, 0.1244 (order, finding 3) | `C:CH3:31`, `H72:sn/Tune-Q2.in:9` |
| pT_min | 0.6547 | 1.136 | 1.136 | `H72:sn/Tune-Q2.in:10` |
| light clusters ClMax/ClPow/PSplit | 3.529/1.849/0.914 | 3.141/1.353/0.831 | same as Powheg | `H72:sn/Tune-Q2.in:11-13` |
| PwtSquark, PwtDIquark, SngWt, DecWt | 0.374, 0.331, 0.891, 0.416 | 0.737, 0.383, 0.74, 0.62 | same | `H72:sn/Tune-Q2.in:14-15`, `dsc` 7.2.3 |
| charm, bottom clusters | 7.3 defaults (J) | Tune-Q2 values (J) | same | `H72:sn/Tune-Q2.in:16-25` |
| cluster threshold | Dynamic | (static, no switch in 7.2) | same | `H:Had:80` |
| CR | Baryonic, 0.95 / 0.7 | Plain, 0.4712 | same | `C:7p1:11`, `C:CH3:35` |
| MPI | 2.87, 1.1, 0.31, PowerModified, diffr. 0.25 | 3.04, 1.284, 0.1362, Power, 0.21 | same | `C:CH3:36-38`, `C:7p1:16,35` |
| remnants | FlatOrdered, ladderMult 0.6 | Default, 0.63, ladderbFactor 0 | same | `C:7p1:25-31` |
| PDFs | NNPDF31_nnlo (hard), CT14lo (shower, MPI) | NNPDF31_nnlo (hard, shower), NNPDF31_lo_as_0130 (MPI, remnants) | same | `C:CH3:4-27` |
| stable particles | all decayed | cτ < 10 mm decayed | same | `C:Stab` |
| shower weights | none | 18 (`C:PSW`) | none | `C:PSW` |
| SpinHadronizer | on | absent | absent | `H:defaults/HerwigDefaults.in:106` |
| `ShowerHandler:Interactions` | QEDQCD | QCDandQED | same | `dsc` |
The HIG VBF H fragment also sets `GtoQQbarSplitFn:AngularOrdered Yes` (already the default). The CMSSW example
`TT_13TeV_Pow_Herwig7_cff.py` (CMSSW_14_0_9) omits `hw_7p1SettingsFor7p2` altogether (7.2 default DotProduct-Veto tune
+ CH3); the production fragments include it.

## 6. A CMS-like card for Herwig 7.3.0
`herwigLHE.in` followed by (tested 2026-12-11: `Herwig read` without errors, `get` confirms α_s FSR = ISR = 0.118,
pT_min 1.136, scheme Q2, FinalFinalWeight No, ClMaxLight 3.141, PwtSquark 0.737; 50 events run, 3 with momentum
violation, finding 2; file `/uscms_data/d3/srothman/vpolgen/scratch_claude/showercat/herwigCMSlike.in`):
```
set /Herwig/Particles/t:NominalMass 172.5
read snippets/Tune-Q2.in
set /Herwig/Hadronization/ColourReconnector:Algorithm Plain
set /Herwig/UnderlyingEvent/MPIHandler:EnergyExtrapolation Power
set /Herwig/MatrixElements/MEMinBias:OnlyValence 0
set /Herwig/Partons/RemnantDecayer:PtDistribution 0
set /Herwig/Partons/RemnantDecayer:ladderMult 0.63
set /Herwig/Partons/RemnantDecayer:ladderbFactor 0.0
set /Herwig/UnderlyingEvent/MPIHandler:DiffractiveRatio 0.21
# herwig7CH3PDF: PDFSet_nnlo = NNPDF31_nnlo_as_0118 (p+, pbar-, PPExtractor, ShowerHandler:PDFA/B),
#                PDFSet_lo = NNPDF31_lo_as_0130 (ShowerHandler:PDFARemnant/PDFBRemnant, MPIExtractor)
set /Herwig/Shower/AlphaQCDFSR:AlphaIn 0.118      # CH3's AlphaQCD:AlphaIn (0.1244 for the HIG order)
set /Herwig/Shower/AlphaQCDISR:AlphaIn 0.118
set /Herwig/Hadronization/ColourReconnector:ReconnectionProbability 0.4712
set /Herwig/UnderlyingEvent/MPIHandler:pTmin0 3.04
set /Herwig/UnderlyingEvent/MPIHandler:InvRadius 1.284
set /Herwig/UnderlyingEvent/MPIHandler:Power 0.1362
set /Herwig/Decays/DecayHandler:MaxLifeTime 10*mm
set /Herwig/Decays/DecayHandler:LifeTimeOption Average
# 7.3.0 defaults put back to 7.2.2
set /Herwig/Hadronization/ClusterFissioner:KinematicThreshold Static
set /Herwig/Hadronization/HadronSelector:SngWt 0.74
set /Herwig/Hadronization/HadronSelector:DecWt 0.62
erase /Herwig/EventHandlers/EventHandler:PostHadronizationHandlers 0    # SpinHadronizer
```
(The tested file has the CR annealing parameters of 7.2 as well — irrelevant with Plain — and lacks the two
`DecayHandler` lines.) Values that remained identical between 7.2.3 and 7.3.0 (`compare.py`): MPI defaults,
`PartonSplitter`, `ClSmrLight`, gluon constituent mass, `Top`/`WDecayer` ME settings, the reconstruction options.
Not reproducible by settings: the code changes of 7.3 (HQET heavy-hadron production and decays, the new ISR recoil
scheme of `RN73`, the EW splitting functions loaded even when unused, the 7.3 hadron selector internals) and finding 2.
For an exact CMS reference, run the same CMS blocks in 7.2.3p2 (LCG_106), where `AlphaQCD` is a single object.

## 7. Other shower programs
| program | in the environments of `CLAUDE.md` | can it shower our LHE (t, W resonances)? | what it would take | source |
|---|---|---|---|---|
| Pythia 8.317 simple shower, Vincia | LCG_109 | yes (done) | see `pythia_vincia.md` | — |
| Dire (in Pythia) | removed from Pythia 8.316 on ("the last version of Pythia including DIRE is 8.315"); Pythia 8.315 in LCG_108 (`x86_64-el9-gcc13-opt` view exists), `PartonShowers:model = 3` | through Pythia's LHE reader, as for the simple shower; Dire has its own weights (`DireWeights.xml`) and `DireTimes:DecaysAsShower` | build `vpolgen` against LCG_108; resonance-decay treatment of Dire to check (from memory, unverified that it handles LHE t → bW decays fully) | `pythia8/317/.../xmldoc/UpdateHistory.xml:205-207`, `LCG_108/.../pythia8/315/.../PartonShowers.xml:26,51` |
| Sherpa 3.0.3 (CSS, Dire; AHADIC cluster or Lund string via `libSherpaPythia8.so`) | LCG_109 (`sherpa/3.0.3.atlas1`) | no LHEF input reader found in the build (`libSherpaTools.so` has `Output_LHEF` only; inference from the library symbols) | generate tt̄ → ℓ+jets in Sherpa itself (Comix LO with `HARD_DECAYS` and spin correlations), i.e. a new parton level with its own ρ truth; or write an event reader | `lib64/SHERPA-MC/` listing |
| PanScales 0.1 (NLL showers) | not in LCG; public at `gitlab.com/panscales/panscales-0.X` | no: "do not include the effects of quark masses", no resonance decays, pp only through "a limited set of processes" of the preliminary Pythia interface; authors do not yet recommend it for phenomenology | not usable for t → bW; at most a W → q q̄' colour singlet showered alone (loses the top decay) | arXiv:2312.13275 (ar5iv HTML) |
| Herwig dipole shower with its own tune | LCG_109 | yes | block H | `H:sn/Dipole_AutoTunes_gss.in` |
| Herwig 7.2.3p2 (CMS inputs) | LCG_106 el9-gcc13 | yes (runs on our LHE, 150 events tested) | the CMS blocks as in Section 5, with `AlphaQCD` | finding 6 |
| Herwig shower + Lund string (TheP8I) | LCG_109 | to be tested | block P | finding 7 |
| Deductor (Nagy–Soper) | not in LCG (none found under `LCG_*/MCGenerators/`) | no: no top decays (Czakon et al., arXiv:1502.00925, as summarised by a web search; not read) | — | web search 2026-12-11 |
| HERWIG 6.521 (Fortran) | LCG_109 (`MCGenerators/herwig/6.521.2`) | via the Les Houches Fortran interface (from memory, unverified) | obsolete; no Run 3 tune | listing |
Not found in LCG (2026-12-11): PanScales, Deductor, Ariadne; `dire4pythia8` only in old releases (LCG_81f–93c).

## 8. Open checks
1. Finding 2: fraction and location of the 7.3.0 momentum violation; whether it touches the W jet (test in finding 2).
2. Whether "Hard" shower weights cover the t and W decay showers (test: a 0.5/2 μR run of `RenormalizationScaleFactor`
   against the `Hard` and `All` weights, on the W-jet E1C).
3. Whether `ShowerHandler:HardEmission POWHEG` works for LHE decays and what it changes (a 1k-event run).
4. Whether TheP8I runs on our LHE (a 1k-event run) and which string tune to use.
5. Whether the dipole shower supports `AddVariation` weights (from memory, unverified).
6. The `RN73` Table 4 value 0.126 for 7.2 against 0.1186 in the 7.2.2/7.2.3 files.
7. The CMS 7.2.2 segfault (it may be an environment problem of the login node; cmsRun with `Herwig7HadronizerFilter`
   is the CMS route).
