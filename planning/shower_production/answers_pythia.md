# Answers to the Pythia questions of the user's review of the shower production plan

Replies to the Pythia, PDF and output questions of `planning/Vpol_shower_production_plan-human.md`, one section per
question. Each section gives the answer first and then its evidence. Rows of the catalogue
`planning/shower_production/pythia_vincia.md` are cited as "catalogue A1" and so on, and are quoted where they already
settle a point.

## Contents
1. [Stable particles (K⁰_S, Λ)](#1-stable-particles-k0s-λ)
2. [Weak FSR weights, and why separate FSR runs](#2-weak-fsr-weights-and-why-separate-fsr-runs)
3. [Defects of the hadronisation and ISR PDF weights](#3-defects-of-the-hadronisation-and-isr-pdf-weights)
4. [PDF variations](#4-pdf-variations)
5. [Per-branching FSR](#5-per-branching-fsr)
6. [Shower cutoff pTmin](#6-shower-cutoff-ptmin)
7. [g → q q̄ kernel and scale](#7-g--q-q-kernel-and-scale)
8. [FSR start scale in resonance decays](#8-fsr-start-scale-in-resonance-decays)
9. [recoilRFUseParents](#9-recoilrfuseparents)
10. [Matrix-element corrections, and global recoil with corrections off](#10-matrix-element-corrections-and-global-recoil-with-corrections-off)
11. [Early resonance decays](#11-early-resonance-decays)
12. [forceResonance](#12-forceresonance)
13. [Toy CR models and the colour-flipped W](#13-toy-cr-models-and-the-colour-flipped-w)
14. [ISR dampening](#14-isr-dampening)
15. [Hadronisation off from stored partons; ISR-off and MPI-off samples](#15-hadronisation-off-from-stored-partons-isr-off-and-mpi-off-samples)
16. [Monash against CP5](#16-monash-against-cp5)
17. [The recoil nominal and what is recommended](#17-the-recoil-nominal-and-what-is-recommended)

## Conventions of the tests

- **Generator:** Pythia 8.317 of LCG_109. Every Pythia test uses the `vpolgen.cc` CP5 settings plus
  `TimeShower:recoilStrategyRF = 1` (the planned nominal). The input is the LHE of `TTsemi_tmpl0`: MadGraph LO tt̄
  with MadSpin, semileptonic, chunks of `/uscms_data/d3/srothman/vpolgen/TTsemi_tmpl0/chunks/`. The scripts and logs
  are in the scratch directory `S = /uscms_data/d3/srothman/vpolgen/scratch_claude/answers_pythia/`.
- **Probe observable:** `nch`, the number of charged final-state particles within ΔR < 0.8 of the hadronic W
  (`wCone` in `S/wtest.py`). It is a stand-in for "does this setting change the W jet", not ρ. Its nominal mean is
  22.5, and the statistical error of one sample mean is 0.065 at 15000 events.
- **Paired tests:** `S/same.py` reseeds each event identically for two settings. It counts the events whose final
  states are identical and gives the paired mean shift of `nch`. Weight shifts (`S/wtest.py`, `S/combine.py`) are
  the weighted mean minus the unweighted mean on the same events, with bootstrap errors. N_eff/N = (Σw)²/(N Σw²).
- **Source abbreviations:**
  - `X:` is the 8.317 manual (`share/Pythia8/xmldoc`).
  - `SRC:` is the 8.317 source (`pythia8317.tgz` from pythia.org, unpacked in `S/src_dl/`).
  - `C:` is the CMSSW_14_0_9 source on cvmfs.
- **Marking:** "inference" marks a conclusion that no test was run for. "From memory, unverified" marks a statement
  with no source checked here.

## 1. Stable particles (K⁰_S, Λ)

**Answer.**
- Keep the CMS and LHC definition: particles with cτ > 10 mm are stable at generator level. This covers K⁰_S, Λ,
  Σ±, Ξ and Ω. Make Herwig match it.
- In CMS the real decays happen in the detector simulation. Geant4 receives every generator status-1 particle and
  decays K⁰_S and Λ along their flight path.
- At reconstruction:
  - a K⁰_S → π⁺π⁻ decaying inside the tracker becomes two charged PF candidates, labelled ±211 by charge, with net
    charge 0;
  - a Λ → pπ⁻ gives one +1 and one −1 candidate;
  - a K⁰_S that decays late, or through π⁰π⁰, appears as a neutral hadron or as photons.
- PF does not use V0s. The decays therefore add charged multiplicity at detector level, but no net charge.
- We should store the stable hadrons with their production vertex. A "decayed" truth can then be made later by a
  decay-only Pythia pass, if the observable or the unfolding needs one.

**Evidence.**
- **Definition.**
  - CMS GEN: `ParticleDecays:limitTau0 = on`, `tau0Max = 10` (`C:` `Pythia8CommonSettings_cfi.py`; catalogue H1).
  - CMS TOP-17-013 (1808.07340): "stable particles with decay length larger than 10 mm".
  - CMS TOP-21-012 (2211.01456): "lifetime longer than 10⁻⁸ s as provided by the event simulation".
  - ATLAS 2407.10879 and 2312.03797: "cτ > 10 mm".
  - ATLAS 1805.02935: "mean lifetime greater than 30 ps".
- **Detector simulation.**
  - `C:SimG4Core/Generators/src/Generator.cc:145-149, 368`: status-1 particles are passed to Geant4. Status-2
    particles that decay beyond `RDecLenCut` are passed too, with their predefined decay.
  - `C:SimG4Core/Application/python/g4SimHits_cfi.py:279-280`: `RDecLenCut` 2.9 cm, `LDecLenCut` 30 cm.
  - `C:RecoParticleFlow/PFProducer/python/particleFlowBlock_cfi.py:38`: "V0's not actually used in particle flow block
    building so far".
  - Detached-track iterations of CMS tracking recover a part of the displaced daughters (from memory, unverified).
- **Own test** (`S/decaytest.py`, `S/q1_decay.log`, `S/q1_decay_cyl.log`; 200 events, CP5).
  - Particles per event that are stable under the 10 mm rule: K⁰_S 14.1, Λ 4.3, Σ⁻ 1.4, Σ⁺ 1.7, Ξ⁻ 0.37, Ξ⁰ 0.29,
    Ω 0.01. Their τ₀ in mm: 26.8, 78.9, 44.3, 24.0, 49.1, 87.1 and 24.6 (the Ω's).
  - A second Pythia pass decays them all: `ProcessLevel:all = off`, `limitTau0 = off`.
    - Charged particles in the full event go from 251.6 to 277.9 (+10%).
    - The K⁰_S → π⁺π⁻ fraction is 0.706 (2821 decays).
    - Momentum is conserved to 2·10⁻¹¹ GeV.
  - Restricting the decays to a tracker-sized cylinder (`limitCylinder`, xyMax 600 mm, zMax 1200 mm; the size is an
    inference) leaves 3.6 of the 14.1 K⁰_S undecayed.
  - K⁰_L, n, π±, K± and μ have decays switched off in Pythia.

## 2. Weak FSR weights, and why separate FSR runs

**Answer.**
- **Why they are weak.** Our FSR weights have a small effective sample size: N_eff/N ≈ 0.1 for μ_R × ½. The cause is
  our weight controls:
  - `overSampleFSR = 3`;
  - `FSRpTmin2Fac = 4`, so every emission down to √4 × 0.535 = 1.07 GeV is varied. The weight threshold is
    computed from the raised cutoff, 0.535 GeV, not from `pTmin` = 0.5 (`SRC:SimpleTimeShower.cc:363-364`). The
    catalogue's 1.0 and 2.2 GeV (A4) should read 1.07 and 2.39 GeV.

  Near the cutoff the α_s ratio between the varied and nominal scales is large: α_s(1 GeV) = 0.53 for CP5. The event
  weight is a product over all accepted and rejected trial emissions, so it acquires a heavy tail.
- **The fix is the threshold.** CMS's controls (oversampling 10, pTmin2Fac 20, threshold 2.39 GeV) give N_eff/N =
  0.66 (×½) and 0.90 (×2). Oversampling alone helps little.
- **Why separate runs are still needed.** The weights are not the same variation as an explicit change of μ_R:
  - emissions below the threshold are not varied;
  - the default NLO compensation term (`muSoftCorr = on`) shrinks the variation by design.

  On our events the weight with μ_R × ½ shifts `nch` by +0.80 ± 0.05. An explicit rerun with μ_R × ½ shifts it by
  +1.26 ± 0.09, and an explicit rerun with μ_R × 1/√2 by +0.75 ± 0.09. So one explicit run is needed per direction,
  both as the closure test of the weights and as the uncompensated variation. ATLAS states the same equivalence.

**Evidence.**
- **N_eff/N of the ×½ weight** (`S/q2/`; 3000 events, chunk 0):

  | overSample / pTmin2Fac | ×½ N_eff/N | Note |
  |---|---|---|
  | 1 / 4 | 0.033 | — |
  | 3 / 4 (ours) | 0.129 | The 295k-event production gave 0.002: the tail is heavy, and small samples overestimate N_eff. |
  | 10 / 4 | 0.059 | — |
  | 3 / 20 | 0.623 | — |
  | 10 / 20 (CMS) | 0.666 | ×2: 0.904 |
  | 10 / 100 | 0.944 | The shift shrinks to +0.31, against +0.77 at 10 / 20. |

- **Shifts of `nch`**, 15000 events (chunks 1-3):
  - weights: `S/q2big/combined.txt`, `S/q2big/combined_nosoft_os10_4.txt`;
  - explicit reruns: `S/q2big/explicit.txt`, nominal mean 22.515 ± 0.064.

  | Variation | ×½ | ×2 | ×½ N_eff/N |
  |---|---|---|---|
  | weight 10/20 (CMS controls) | +0.80 ± 0.05 | −0.45 ± 0.02 | 0.66 |
  | weight 10/20, `muSoftCorr = off` | +1.17 ± 0.08 | −0.71 ± 0.03 | 0.43 |
  | weight 10/4 (threshold 1.07 GeV) | +1.31 ± 0.26 | −0.77 ± 0.07 | 0.09 |
  | weight 10/4, `muSoftCorr = off` | +1.75 ± 0.35 | −1.08 ± 0.13 | 0.06 |
  | weight 10/1 (threshold = cutoff, 0.535 GeV), `muSoftCorr = off` | +1.79 ± 0.52 | −1.36 ± 0.22 | 0.03 |
  | explicit `TimeShower:renormMultFac` 0.25 / 4 | +1.26 ± 0.09 | −1.61 ± 0.09 | — |
  | explicit `renormMultFac` 0.5 (μ_R × 1/√2) | +0.75 ± 0.09 | — | — |

  - **×½:** removing the compensation alone brings the weight to the explicit run: +1.17 against +1.26.
  - **×2:** both parts matter. Without compensation and with the threshold at the cutoff, the weight gives
    −1.36 ± 0.22, against −1.61 ± 0.09 for the explicit run (1.0σ). The weights close on the explicit run once they
    are made the same variation.
  - **×½, low threshold:** the weight without compensation overshoots the explicit run: +1.79 ± 0.52 against
    +1.26 ± 0.09. The likely cause (inference) is that the explicit ×½ run also changes the cutoff, as the next
    item explains.
  - **A second difference.** For CP5, Pythia raises the FSR cutoff to 1.4 Λ₃/√renormMultFac. Λ₃ = 0.382 GeV, so the
    cutoff is 0.535 GeV nominal, 1.07 GeV for renormMultFac 0.25, and 0.5 GeV (unchanged) for 4 (`SRC:
    SimpleTimeShower.cc:187-198`; `S/cutfloor.log` shows the "pTmin too low" warning for 1, 0.5 and 0.25 and none
    for 4). An explicit μ_R × ½ run therefore also shortens the shower at its lower end.
- **Where the shift comes from** (15k events, CMS controls, `UncertaintyBands:type`):

  | Showers varied | ×½ | ×2 | ×½ N_eff/N |
  |---|---|---|---|
  | all | +0.80 | −0.45 | — |
  | resonance decays only (type 2) | +0.61 ± 0.03 | −0.37 ± 0.01 | 0.85 |
  | production only (type 1) | +0.18 ± 0.04 | −0.09 ± 0.02 | — |

  The t and W decay showers give about 77% of the W-cone effect.
- **Cost per event** (login node, one core): oversampling 1: 17 ms, 3: 22 ms, 10: 42 ms; 15.8 ms with no variations.
- **Manual and literature.**
  - The weight threshold, oversampling and α_s limit: `X:Variations.xml:43-47, 81-110`.
  - The compensation: `X:Variations.xml:238`. Mrenna and Skands (1605.08352, sec. 2.4) describe it as making the
    variation "as numerically small (and hence as conservative) as possible" in the soft limit. They also cap the
    α_s change, "by default |Δα_s| ≤ 0.2", which "does prevent branchings very near the cutoff from generating large
    changes".
  - ATLAS 2511.23091, footnote: "Explicitly changing μ_r,f by a factor of √2 corresponds approximately to an automated
    variation of a factor of two, thanks to the implementation of the NLO compensation terms in the latter case."
- **Weight controls are a definition.** `nFlavQ` and `MPIshowers` define what is varied (catalogue A4, §2.4). Take
  CMS's values.

## 3. Defects of the hadronisation and ISR PDF weights

**Answer, hadronisation weights.**
- The defect is understood, and it is not a bug in reading the weights. Each event weight is a product of ratios over
  every string break, accepted and rejected. A tt̄ event has hundreds of breaks, so for a ±10% parameter shift the
  weight is close to log-normal with a large width: the sample mean falls below 1 and N_eff collapses.
- In e⁺e⁻ → Z, with few breaks, the same weights pass their known-answer test.
- Two real restrictions remain:
  - the flavour weights are biased when popcorn baryon production is on, which is the default;
  - the z weights fail if `StringZ:useOldAExtra` is off. All shipped tunes set it on.
- Usable: z and p_T weights for small shifts (1-3%), read as derivatives and extrapolated linearly. Flavour weights
  only with `popcornRate = 0`, which changes the nominal.
- For the parameters themselves (tier 2, per the user), separate runs are the reliable route.

**Answer, ISR PDF weights.**
- `isr:PDF:family` silently gives a single weight of 1. The family expansion asks the beam for its number of members
  and gets ≤ 1. Inference: the PDF wrapper does not report the LHAPDF count; the exact cause was not traced.
- `isr:PDF:plus`, `minus` and explicit `isr:PDF:member=k` lists work.
- These weights vary only the PDF ratios inside the backward ISR evolution, not the hard process. CMS does not use
  them. They are not the PDF variation the user asks for (section 4).

**Evidence.**
- **Weights read correctly.** `weightValueByIndex` agrees with `getGroupWeight`.
- **e⁺e⁻ → Z** (`S/ee.py`, 5000 events, same ±0.1 groups): means are 1 within errors, N_eff/N 0.24-0.94.
- **tt̄** (`S/q3/*.log`, 1500 events of chunk 7):

  | Relative shift d | Result |
  |---|---|
  | 0.1 | Means 0.06-30. N_eff/N: σ_pT 0.003; bLund 0.06-0.09; aLund 0.2-0.74; rFactC 0.96-0.98. |
  | 0.03 | aLund 0.86/0.975, bLund 0.63/0.68, σ 0.16/0.21, rFactC 0.997; means ≈ 1. |
  | 0.01 | All N_eff/N ≥ 0.83; means 1 within errors. |

  Switching MPI off improves this only moderately.
- **useOldAExtra.** With `useOldAExtra = off` and d = 0.03, every z group, rFactC included, has mean 0.17 and
  N_eff/N 0.006. The σ group is unaffected.
- **Popcorn.** Flavour weights with popcorn on, means of the two directions:

  | d | ρ | ξ | y |
  |---|---|---|---|
  | 0.1 | 0.73 / 1.44 | 5.46 / 0.32 | 3.90 / 0.34 |
  | 0.03 | 0.90 / 1.11 | 1.54 / 0.68 | 1.44 / 0.71 |

  With `StringFlav:popcornRate = 0` the d = 0.1 means are 1 within errors, with N_eff/N 0.62-0.95. Both shipped
  flavour examples set popcornRate 0 (`main263.cc:66-67`, `main264.cc:46-47`). This settles catalogue §7.3 for
  popcorn and useOldAExtra; CR-mode-1 junctions were not tested.
- **The manual's own caveat:** "still experimental ... the code will not warn you, in case you have no statistical
  coverage" (`X:HadronizationVariations.xml:1-25`).
- **ISR PDF, family keyword.** `SRC:SimpleSpaceShower.cc:3497-3518` expands a family into members
  1..`beam.nMembers()`−1. The LHAPDF6 plugin sets the count from `NumMembers`, while the base PDF class returns 1.
- **ISR PDF, working keywords.**
  - `plus` and `minus`: means 1.006 and 0.987, rms 0.14-0.16.
  - An explicit list of 100 members: 201 weights in 101 groups, member rms 0.15-0.43, N_eff/N 0.85-0.98.
  - Cost: 45 ms per event whether 1, 10 or 100 members are varied, against 15.8 ms with no variations.
  - The keywords are documented at `X:Variations.xml:265-284`. CMS's PS weight list contains no PDF keyword
    (`C:Configuration/Generator/python/PSweightsPythia/PythiaPSweightsSettings_cfi.py`).

## 4. PDF variations

**Answer.**
- Turn on MadGraph's systematics module at generation: `use_syst True` in `make_lhe.py:123`, today False.
- The weights survive MadSpin unchanged. They cannot be added to the LHE files we already have.
- Cost and size:
  - computing the weights costs about 9 ms per event;
  - the compressed LHE grows from 0.4 kB to about 1-3 kB per event, depending on the number of weights.
- **Current set.** CMS Run 3 tt̄ uses NNPDF3.1 NNLO, `NNPDF31_nnlo_as_0118_mc_hessian_pdfas` (LHAID 325300, 100
  Hessian members plus α_s). Our LHE is generated with the LO set NNPDF2.3 LO (`nn23lo1`, 247000).
- **Two options, a parton-level decision for the user:**
  - regenerate with `pdlabel lhapdf`, `lhaid 325300`;
  - keep NNPDF2.3 LO and carry 325300 member 0 as a weight. Its N_eff/N is 0.98, but it moves the cross section by
    −15%.
- The PDF uncertainty itself is the 325300 Hessian set plus α_s: +2.3/−2.2% on σ. It is expected to be small inside
  the jet (published practice §4).

**Evidence.**
- **Test run.** A scratch copy of the `TTsemi` process directory, 2000 events, `use_syst True`, arguments
  `--mur=0.5,1,2 --muf=0.5,1,2 --pdf=errorset,325300,331100` (`S/mgsyst/gen.log`).
  - The total took 48 s of user CPU, including survey, refine and MadSpin.
  - The log reports "Will Compute 349 weights per event" and "#PDF NNPDF31_nnlo_as_0118_mc_hessian_pdfas: 62.4815
    +2.31% -2.16%", against "original cross-section: 73.40".
  - The default arguments also add dynamical-scale-choice weights; `--dyn=-1` removes them (313 weights).
- **Weights after MadSpin.**
  - Both the undecayed and the decayed file have 349 weights per event.
  - The ratio of the first weight to XWGTUP agrees to 10⁻⁸ before and after the decay, for example 1.305809166
    against 1.305809158.
  - Code: `MadSpin/decay.py:111-129` (`change_wgt`) rescales the `<rwgt>` weights.
  - `madevent_interface.py:2640-2659`: systematics runs before `reweight` and `decay_events`.
- **Weight spreads on the decayed events.**

  | Weight | Mean | rms | N_eff/N |
  |---|---|---|---|
  | μ_R = μ_F = 2 | 0.774 | 0.032 | 0.998 |
  | 325300 member 0 | 0.851 | 0.126 | 0.979 |
  | 331100 member 0 | 0.833 | 0.123 | 0.979 |

- **Cost.** A standalone `systematics` pass over the 2000 events took 17.5 s user CPU with 313 weights
  (`S/mgsyst/syst_rerun.log`).
- **Size.**
  - Compressed LHE: 2.6 kB per event undecayed and 3.0 kB decayed with 349 weights.
  - Today: 0.38 kB per event (`chunk_0.lhe.gz`: 3.8 MB for 10000 events).
  - Scale plus 325300 only (about 112 weights) would be about 1 kB per event (inference, by proportion).
- **Not possible after the fact.** The systematics module needs the `<mgrwt>` block (`lhe_parser.py:1589-1641`,
  `parse_lo_weight` returns None without it), and our LHE has none.
- **CMS practice.**
  - The Summer24 POWHEG hvq gridpack (`TTtoLNu2Q`, `powheg.input`) has `lhans1 = lhans2 = 325300`.
  - Its `pwg-rwl.dat` has 884 weights: 9 scale weights, 570 in PDF_variation1 (325300, 305800, NNPDF4.0 331600,
    CT18, CT18Z, MSHT20, PDF4LHC21_40_pdfas, HERAPDF2.0, ABMP16) and 305 in PDF_variation2 (316200, 331300,
    NNPDF4.0 pch).
  - NanoAOD stores the first set found from a preferred list: 306000, 304400, 325300, 316200, ... It keeps at most
    150 members and also accepts the central member +1 when member 0 is missing (`C:PhysicsTools/NanoAOD/python/genWeightsTable_cfi.py:8-26`,
    `C:PhysicsTools/NanoAOD/plugins/GenWeightsTableProducer.cc:910-930`).
- **CMS MadGraph gridpacks.** They default to 325300 as well (from memory, unverified).
- **Consistency with the shower.** CP5's shower and MPI PDF is NNPDF31_nnlo_as_0118 (`C:` CP5 cfi). The 325300
  hard-process set is of the same family.

## 5. Per-branching FSR

**Answer.**
- Meaningful: each branching type (q → qg, g → gg, g → q q̄, and radiation off b and t) has its own unknown higher-order
  term. A single correlated variation can hide shifts that cancel between types.
- For the W jet the q → qg term carries most of the effect: about 70% of the full ×½ shift, and 85% in the decay
  showers.
- The decorrelated weights cost no extra CPU, since they ride on the same trial emissions. They are cheap insurance;
  CMS uses all 32. Their value for us lies in showing which branching dominates; they need not be added in
  quadrature (inference).
- The cNS (non-singular) weights are likely inert where MECs act, which is the first emission in t → bW and W → q q'.
  Mrenna and Skands show the kernel variation "essentially zero" where a MEC supplies the non-singular terms.

**Evidence.**
- **Shifts of `nch`** (15k events, CMS controls, `S/q2big/combined.txt`):

  | Showers varied | `fsr:Q2QG:muRfac=0.5` | global ×½ |
  |---|---|---|
  | all | +0.55 ± 0.03 | +0.80 |
  | resonance decays only | +0.52 ± 0.02 | +0.61 |
  | production only | +0.03 ± 0.01 | — |

- **Cost:** 20.0 against 19.9 ms per event, with and without the extra entries.
- **CMS TOP-20-008** (2302.01967), quoted in `published_practice.md`:
  - "32 decorrelated variations of the renormalization scale and nonsingular terms for each branching type";
  - "The largest effect on the measured mass value corresponds to the FSR scale of the" q → qg branching.
- **Mrenna and Skands** (1605.08352, sec. 2.5, Z → 3 jets): "where PYTHIA's internal MECs for Z → 3 jets are switched
  on, the splitting-kernel uncertainty is essentially zero in the 3-jet region ... since the nonsingular terms are
  there provided by the matrix elements". That this carries over to t → bW and W → q q' MECs is an inference.
  Catalogue §7.1 gives the test.

## 6. Shower cutoff pTmin

**Answer.**
- Not coherent as a standalone uncertainty. `TimeShower:pTmin` is the boundary between shower and hadronisation, and
  it is fixed in the tune: Monash "kept fixed" at 0.5 GeV, and the hadronisation parameters were tuned on top of it.
- Changing it alone double-counts with the hadronisation variations.
- With CP5's α_s, Pythia already raises the cutoff from 0.5 to 0.535 GeV. Values below 0.535 GeV therefore do nothing.
- Raising it to 1 GeV removes about one charged particle from the W cone. That is a large, untuned change.
- No experiment varies it as an uncertainty; ATLAS fits it as a tune parameter.
- **Recommendation:** demote it to tier 3, as a diagnostic only, as the user suggests.

**Evidence.**
- **Tune file.** `tunes/Monash2013-ee.cmnd:29`: `TimeShower:pTmin = 0.5 ! kept fixed`.
- **The raised cutoff.**
  - `SRC:SimpleTimeShower.cc:187-198`: the cutoff is raised to 1.4 Λ₃ for 2-loop running.
  - Λ₃ = 0.382 GeV for α_s(m_Z) = 0.118 at 2 loops, from Pythia's `AlphaStrong`.
  - `S/cutfloor.log` shows "Warning in SimpleTimeShower::init: pTmin too low" for nominal CP5.
- **Paired tests** (`S/q6_q7_same.log`, 1500 events of chunk 9):
  - pTmin 0.4: 1500 of 1500 events identical to the nominal;
  - pTmin 1.0: `nch` −0.92 ± 0.24.
- **ATLAS** ATL-PHYS-PUB-2026-024 tunes it: 0.474 ± 0.012 GeV in the RTB 5D tune (`published_practice.md` §5).
  `published_practice.md` §3 item 10 finds no source that varies it as an uncertainty.

## 7. g → q q̄ kernel and scale

**Answer.**
- Physically documented, but small for us.
- The nominal option 4, the matrix-element shape, "probably represents a lower bound" on the rate of high-mass pairs.
- Option 1 is the other alternative "acceptable" against LEP and SLC data, and the author names options 1 and 4 "the
  prime target for further comparisons".
- Options 3 and 7 are "way too high ... cannot be regarded as realistic".
- The scale parameter matters only for options 5-8, and "the choice of α_s argument does not seem to make a large
  difference".
- Measured: option 1 against 4 moves `nch` by +0.21 ± 0.20.
- **Recommendation:** one run with option 1 at tier 2-3; drop the scale variation. The μ_R of g → q q̄ is already
  covered by the `fsr:G2QQ:muRfac` weight.

**Evidence.**
- **Sjöstrand's note** (`pdfdoc/g2qqbarsplit.pdf`, 2014; text in `S/g2qq.txt`):
  - option 3 "Should mainly be viewed as an extreme upper limit";
  - option 4 "probably represents a lower bound";
  - "within the large experimental errors options 1, 4, 5 and 8 are acceptable ... Options 3 and 7 are way too high";
  - "options 1 and 4 should be the prime target for further comparisons".
- **Manual** (`X:TimelikeShowers.xml:744-775`): option 4 adds the factor (1 − m²_qq/m²_dipole)³, which does not depend
  on the quark mass. Inference: it suppresses high-mass light-quark pairs too, not only c and b.
- **Paired test** (`S/q6_q7_same.log`, 1500 events): 165 of 1500 events identical; `nch` +0.21 ± 0.20.

## 8. FSR start scale in resonance decays

**Answer.**
- Nothing to expect: no setting moves the start scale of the t and W decay showers. They always start at half the
  resonance mass.
- The start-scale settings of the catalogue (A14: `pTmaxMatch`, `pTmaxFudge`, `pTdampMatch`) act only on radiation
  off the tops in production.
- `Beams:strictLHEFscale` could restrict the decay showers, but our SCALUP is above m_t/2 in every event, and it
  changes nothing.
- Power-shower production FSR (`pTmaxMatch = 2`) leaves 92% of events identical and moves `nch` by −0.04 ± 0.06.
- **Recommendation:** demote to tier 3, as the user suggests.

**Evidence.**
- **Manual.**
  - `X:TimelikeShowers.xml:29-30`: "in a resonance decay half the resonance mass sets an absolute upper limit".
  - Line 109 (`pTmaxFudge`): "Scales for resonance decays are not affected".
  - Note 3 of `pTmaxMatch`: "resonance decays are not affected by this mode".
- **Our LHE.** SCALUP is 230-1314 GeV, median 302 GeV (chunk 0).
- **Paired tests** (`S/q8_same.log`, 1500 events):
  - `strictLHEFscale = on`: 1500 of 1500 events identical;
  - `pTmaxMatch = 2`: 1383 of 1500 identical, `nch` −0.035 ± 0.063.

## 9. recoilRFUseParents

**Answer.**
- A detail of the recoil option 0 only (`recoilStrategyRF = 0`). Option 0 corrects the radiation pattern of the
  top-colour dipole in t → bW by a ratio of eikonal factors (`weightRF`). This flag chooses the momenta that enter
  that ratio:
  - off (default): the partons after the emission;
  - on: the radiator and recoiler before it.
- The two agree in the soft limit. The manual calls `on` "a valid variation".
- With our planned nominal, option 1, it has no effect at all. Under option 0 it changes 8% of the events and moves
  `nch` by +0.03 ± 0.06.
- **Recommendation:** drop it, or keep it at tier 3. The recoil question is RTT against RTW against RTB (section 17).

**Evidence.**
- **Manual.** `X:TimelikeShowers.xml:883-896`: "The eikonal is valid in the soft-emission limit, where the two choices
  agree, but the off option better attaches to the singularity structure of matrix elements also for harder
  emissions. The on still represents a valid variation." Note after it: "weightRF and recoilRFuseParents have no
  effect for TimeShower:recoilStrategyRF = 1".
- **Paired tests** (1500 events):
  - With option 1: 1500 of 1500 events identical (`S/q9_q10_same.log`). This is the manual's statement, seen.
  - With option 0 (`S/q9_rf0_same.log`):

    | Change | Events identical | `nch` shift |
    |---|---|---|
    | `recoilRFUseParents = on` | 1383 of 1500 | +0.03 ± 0.06 |
    | `weightRF = 0` (RTW against RTT) | 467 of 1500 | +0.26 ± 0.17 |
    | none (control) | 1500 of 1500 | — |

## 10. Matrix-element corrections, and global recoil with corrections off

**Answer.**
- **MECs.** MECs are useful, and they are on in the nominal: CP5 and Pythia default. What the plan does not recommend
  is MEC off as an uncertainty.
  - MEC off is a known-worse approximation, not an alternative model.
  - ATLAS's Lund-plane data reject it.
  - It moves the W cone strongly: `nch` +1.33 ± 0.24.
- The full on/off matrix is not needed. One diagnostic suffices, and the most informative one is
  `skipFirstMECinResDecIDs = {24}`, MEC off in the W decay only (catalogue B9).
- **Global recoil.** With global recoil, all final-state partons share the recoil of each emission, instead of the
  colour partner taking it. The manual offers it as a device for matching to MC@NLO events. It "will miss out on the
  colour coherence", and the manual "strongly recommended" turning MECs off with it.
  - Our card sets global recoil with MECs on, a combination the manual advises against (catalogue §2.8). Its −0.102
    in ρ₀₀ is a technical extreme.
  - The "with corrections off" row is the manual-consistent form. For LO tt̄ events it is still not a model of
    anything.
- **Recommendation:** drop both global-recoil rows, or keep one at tier 3 as a stress test.

**Evidence.**
- **Paired tests** (`S/q9_q10_same.log`, 1500 events):
  - `TimeShower:MEcorrections = off`: `nch` +1.33 ± 0.24;
  - `MEafterFirst = off`: +0.51 ± 0.22.
  - In ρ₀₀ the AN measures −0.039 ± 0.004 for MEC off (catalogue C1).
- **Data.** ATLAS Lund plane: MEC off gives the worst χ² for W jets, and the data "reject MEC off"
  (`published_practice.md` §2 row 13 and §4).
- **What MECs do.** `X:TimelikeShowers.xml:706-736`: `MEafterFirst` corrects later emissions of dipole ends that did
  not radiate yet. `skipFirstMEC*` drops only the first-emission correction.
- **Global recoil** (`X:TimelikeShowers.xml`):
  - line 553: "This alternative approach will miss out on the colour coherence";
  - line 557: it "leads to a way too steep" multiplication of soft gluons;
  - line 666: "it is strongly recommended to set" `TimeShower:MEcorrections = off`.
  - CMS uses global recoil only in its aMC@NLO settings, with MECs off (`C:Pythia8aMCatNLOSettings_cfi.py:8-16`).

## 11. Early resonance decays

**Answer.**
- Both settings are approximations, and the manual calls the option "still primitive".
- Physically, the t and W decay at ħ/Γ ≈ 0.15 and 0.10 fm/c, well before strings fragment at about 1 fm/c. Their
  decay products therefore exist when colour reconnection would act. That argues for `earlyResDec = on` as the more
  physical extreme (inference from the time scales).
- The default off excludes the W daughters from CR altogether. This is a convention, not a measured fact: CP5 is
  tuned on data without resonances (inference).
- It moves the W cone (`nch` −0.6 ± 0.3 with the default CR, −1.3 ± 0.3 with gluon move) and is a standard CMS and
  ATLAS variation.
- **Recommendation:** keep it in tier 1, combined with CR1 and CR2 as well (catalogue F6).

**Evidence.**
- **Manual.**
  - `X:MasterSwitches.xml:105`: "The early-decay option is still primitive, for some first studies. Eventually the
    choice should be made individually for each resonance based on lifetime".
  - `X:ColourReconnection.xml:176-184`: "Ideally the time scales of resonance decays and of colour reconnection should
    be picked dynamically ... the W, Z and t have intermediate decay time scales, somewhat but not much shorter than
    typical hadronization times".
- **Lifetimes.** ħ/Γ_W = 0.197 GeV fm / 2.085 GeV ≈ 0.095 fm/c; the top's is about 0.15 fm/c.
- **Paired tests** (`S/q12_frc_m0.log`, `S/q12_frc_m2.log`, 600 events; no event identical):
  - CR mode 0: `nch` −0.61 ± 0.34;
  - CR mode 2: −1.30 ± 0.33.
- **Experiments.**
  - CMS provides an ERD-On Summer24 sample (catalogue §2.7).
  - Published impacts (`published_practice.md` §2 row 4): m_W(had) +0.40 GeV (CMS GEN-17-002); m_t 0.13 GeV (CMS
    TOP-20-008).

## 12. forceResonance

**Answer.**
- `ColourReconnection:forceResonance` adds a second colour-reconnection step after the resonance decays, when
  `earlyResDec` is off. That step acts only among the partons from the resonance-decay showers. With our events these
  are the b quarks, the W → q q' partons and their gluons.
- It is designed for H → WW → 4q, to reconnect the two W's with each other.
- It does nothing with the default CR model.
- With gluon move it changes 94% of the events, yet moves `nch` by only −0.13 ± 0.22. The manual says it is "not
  available for colored resonances", but the code does not check that, so for tt̄ it runs outside its documented
  scope.
- In semileptonic tt̄ there is only one hadronic W, so its intended physics, W-W reconnection, is absent.
- **Recommendation:** drop it. ERD on (section 11) is the meaningful test of whether the W strings reconnect. This
  settles catalogue §7.5.

**Evidence.**
- **Manual.** `X:ColourReconnection.xml:95-102`: "This parameter allows an additional CR after late resonance decays
  ... mainly intended for H -> WW -> qqqq ... This option is not available for colored resonances, and not for the
  MPI-based model."
- **Source.**
  - `SRC:PartonLevel.cc:1131, 1156-1172`: when `!earlyResDec && forceResonanceCR && reconnectMode != 0`, CR is called
    as `next(event, oldSizeEvt)`, where `oldSizeEvt` is the event size before the resonance-decay showers.
  - `SRC:ColourReconnection.cc:3668-3691`: gluon move loops only over final partons from that index on.
- **Paired tests** (`S/frc.py`, 600 events of chunk 9):

  | CR mode | Events identical, on against off | `nch` shift | Mass shift |
  |---|---|---|---|
  | 0 | 600 of 600 | 0 | 0 |
  | 2 | 35 of 600 | −0.13 ± 0.22 | −0.14 ± 0.32 GeV |

## 13. Toy CR models and the colour-flipped W

**Answer.**
- The user's doubt is justified. Neither is a plausible model; both are stress tests:
  - the toy CR models were built "to probe the potential worst-case spread" of the top mass;
  - the colour-flipped W replaces the colour-singlet W by a colour octet, which is unphysical. ATLAS found it
    disfavoured by data.
- As uncertainties they would inflate the total with configurations that data or theory exclude.
- At most one of them can serve as a sensitivity diagnostic: does our observable see the colour connection of the
  W daughters at all? Tier 3, outside the systematic total. CR1, CR2 and ERD remain the CR uncertainties.

**Evidence.**
- **Toy CR models.**
  - `X:ColourReconnection.xml`, introduction: "to probe the potential worst-case spread".
  - `examples/main362.cc:10-13`: the hooks "implement all the models used for the top mass study in arXiv:1407.6653".
  - Catalogue F7.
- **Colour-flipped W.** ATLAS 1805.02935:
  - "the colour-singlet W boson ... replaced ad hoc by a colour octet";
  - "The data favour the SM prediction over the colour-flipped prediction";
  - "It has a similar size to the dominant signal-modelling uncertainties".

## 14. ISR dampening

**Answer.**
- Pythia lets ISR in tt̄ run up to the kinematic limit, a power shower. It dampens emissions above the hard scale Q by
  k²Q²/(p_T² + k²Q²), with k = `pTdampFudge`.
- This is the shower-side analogue of POWHEG's hdamp. It controls hard ISR jets, the recoil of the tt̄ system, and
  jets that overlap the W.
- As expected, its effect on the W jet is small: k = 0.5 and k = 2 leave 82-89% of the events identical, and move
  `nch` by −0.10 ± 0.11 and +0.14 ± 0.09.
- **Recommendation:** demote, as the user suggests. Keep it in mind only if the selection becomes sensitive to extra
  jets.

**Evidence.**
- **Manual.** `X:SpacelikeShowers.xml:117-160`: options 1 and 2 dampen "by a factor k²Q²_ren/(p_T² + k²Q²_ren)".
  Option 3, the default, applies it "when at least two top or beyond-SM particles" are in the final state.
  `pTdampFudge` ranges 0.25-4.
- **Paired tests** (`S/q14_same.log`, 1500 events):

  | `pTdampFudge` | Events identical | `nch` shift |
  |---|---|---|
  | 0.5 | 1237 of 1500 | −0.101 ± 0.109 |
  | 2.0 | 1341 of 1500 | +0.144 ± 0.088 |

- **CMS hdamp.** 250 GeV nominal, 158 and 418 GeV varied (catalogue §2.9). Its effect in jet substructure was "within
  uncertainties" (`published_practice.md` §4).

## 15. Hadronisation off from stored partons; ISR-off and MPI-off samples

**Answer.**
- **Hadronisation off.** The user is right: storing the pre-hadronisation partons of the nominal reproduces a
  hadronisation-off run exactly, event by event, if "the partons" are defined correctly.
  - The right set is the parents of all hadronisation entries (status 71-89), plus the colourless particles that
    decay at hadron level, such as τ and onia.
  - It is not the status 71-79 entries. Those include duplicates and joined copies (status 73), and they miss q q̄
    pairs that hadronise directly into one or two hadrons (status 81-84).
  - So a separate hadronisation-off sample is not needed.
- **ISR off and MPI off** cannot be emulated from the nominal. ISR, MPI and FSR are interleaved in one evolution, and
  CR mixes the systems.
  - They are cheap: 9.6 ms per event for MPI off, 1.7 ms per event for FSR only.
  - As the user says, they are diagnostics (decomposition), not uncertainties.

**Evidence.**
- **Paired test** (`S/hadoff.py`, `S/q15_hadoff.log`; 200 events, nominal against `HadronLevel:all = off` with
  identical per-event seeds).
  - The parton lists are identical (|Δp| = 0) in 193 events.
  - 6 events differ only by an onium (445, 10441, 20443) or a τ-like non-coloured particle that decays at hadron
    level. These are added by the rule above.
  - 1 event has an extra colour-octet onium state (9940003).
  - Partons per event: 169.8. Hadronisation-entry counts per event: status 71: 121.9, 72: 4.1, 73: 42.2, 74: 0.3.
- **The earlier selection.** The earlier agent's `proto.py` takes the |status| 71-79 entries. In the debug runs
  (`S/hadoff_dbg.py`, `S/hadoff_dbg2.py`) that set did not match the hadronisation-off run, for the two reasons given
  in the answer.
- **ISR and MPI.** Interleaving is described in `design_inputs.md` §2.8.

## 16. Monash against CP5

**Answer.**
- Monash is a sound alternative tune. Its hadronisation is identical to CP5's, since CP5 inherits Monash's e⁺e⁻
  part. What differs is everything else:
  - **FSR α_s:** 0.1365 at 1 loop, which at 10 GeV equals CP5 with μ_R × ½;
  - **PDF:** NNPDF2.3 LO against NNPDF3.1 NNLO;
  - **MPI:** α_s, p_T0 (2.63 against 1.44 GeV at 13.6 TeV) and the matter profile;
  - **CR range:** 1.80 against 5.18.
- "Monash against CP5" is therefore mostly an FSR-up plus UE/CR change. Its FSR part overlaps the μ_R × ½ variation,
  so it should be read as a cross-check, not added in quadrature (inference).
- Agreed: no Monash variations.

**Evidence.**
- **Tune files.**
  - `tunes/Monash2013.cmnd`: NNPDF23_lo_as_0130_qed; ISR α_s 0.1365 at 1 loop; MPI α_s 0.130, pT0Ref 2.28, ecmPow
    0.215, bProfile 3; CR range 1.80.
  - `tunes/Monash2013-ee.cmnd`: FSR 0.1365 at 1 loop; aLund 0.68, bLund 0.98, σ 0.335.
  - CMS CP5 cfi: `Tune:pp 14`, `Tune:ee 7`; MPI ecmPow 0.03344, bProfile 2, pT0Ref 1.41; CR range 5.176; ISR, FSR and
    MPI α_s 0.118 at 2 loops; PDF NNPDF31_nnlo_as_0118.
- **α_s from Pythia's `AlphaStrong`** (`S/alphas.py`):

  | Setting | 1 GeV | 2 GeV | 5 GeV | 10 GeV | 40 GeV | 91.19 GeV |
  |---|---|---|---|---|---|---|
  | CP5 | 0.530 | 0.308 | 0.214 | 0.178 | 0.135 | 0.118 |
  | Monash | 0.621 | 0.389 | 0.264 | 0.216 | 0.158 | 0.1365 |
  | CP5, μ_R × ½ | — | — | — | 0.214 | 0.153 | 0.132 |

- **MPI p_T0 at 13.6 TeV:**
  - Monash: 2.28 × (13.6/7)^0.215 = 2.63 GeV;
  - CP5: 1.41 × (13.6/7)^0.0334 = 1.44 GeV.
- **The CMS calibration.** α_s^FSR = 0.1416 at 2 loops, from boosted top jets (`published_practice.md` §2 item 2).
  It gives α_s(10 GeV) = 0.242, above Monash.

## 17. The recoil nominal and what is recommended

**Answer.**
- **What the authors recommend.** According to ATLAS, the Pythia authors advise against RTB as the nominal: the b
  takes the recoil, which is option 1, our planned nominal and CMS Summer24's. They suggest RTT against RTW as the
  variation.
- **What RTT and RTW are.** Both are option 0, the 8.317 default:
  - RTT: `weightRF = 1`, the radiation pattern corrected towards the top as recoiler;
  - RTW: `weightRF = 0`, the W as recoiler.
- **The choice:**
  - RTB keeps us identical to every CMS Run 3 tt̄ sample, made with Pythia 8.309 and `recoilToColoured = on`.
  - RTT follows the authors and ATLAS's direction.
- **Proposal:** RTT as the nominal; RTB as the CMS-consistency variation; RTW as the second variation.
- Measured:
  - RTB against RTT: ρ₀₀ +0.016 ± 0.004;
  - RTW against RTT: `nch` +0.26 ± 0.17. ATLAS found RTW "indistinguishable from RTT".
- The choice of nominal is the user's. The plan currently records option 1 by the user's decision.

**Evidence.**
- **ATLAS** ATL-PHYS-PUB-2026-024 (`published_practice.md` §5): "After recent discussion, Pythia 8 authors now advise
  against using the RTB scheme as nominal [14], and suggest that a comparison between RTT and RTW would form a more
  well-motivated systematic variation". It adds: "In all the observables considered here RTW was indistinguishable
  from RTT".
- **Manual.** `X:TimelikeShowers.xml:811-857`: option 1 "was the default between versions 8.160 and 8.313". Option 0
  with `weightRF` "should deliver a better description of RF radiation patterns".
- **UpdateHistory, 8.314:** `weightRF` default 1.
- **CMS Summer24:** 8.309 with `recoilToColoured = on`, which is option 1 (catalogue §2.1).
- **Measurements.**
  - ρ₀₀: catalogue B1 (`AN:recoil_table.tex`).
  - RTW: `S/q9_rf0_same.log`, 1500 events.
