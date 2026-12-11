# Plan: one production of all shower variations (Vpol_tt_semi)

Status: **proposal for the user's review** (requested 2026-12-11). Nothing is submitted before it is approved.
Inputs, each with its sources: `shower_production/pythia_vincia.md` (108 entries), `shower_production/herwig_others.md`
(about 85), `shower_production/published_practice.md` (30 sources), `shower_production/design_inputs.md` (measured
sizes, CPU, weights, vibegraph, events needed). Numbers below are from those files; [E] marks an estimate.

## Contents
1. Objectives
2. What the inputs change in what we believed
3. The list of variations (to prune)
4. The production (method card)
5. Pilot programme before any production job
6. Budget
7. Decisions that are the user's
8. Order of work

## 1. Objectives
1. Every shower, hadronisation, underlying-event and matching variation that could matter for the W-jet observables,
   run once, on hard-process events we trust, with the CMS-default nominal.
2. Outputs from which any observable can be recomputed without a re-shower: the particles, the partons before
   hadronisation, the hard process, every weight, and the provenance to regenerate any lost file bit for bit.
3. Sample sizes that resolve the shifts that matter, reached in stages that add events and never replace them.

## 2. What the inputs change in what we believed
- **The CMS nominal is confirmed**: Summer24 GEN ran Pythia 8.309, whose default is the b quark as recoiler
  (`recoilStrategyRF = 1` in 8.317). According to an ATLAS note (second-hand), the Pythia authors now advise against
  that option as a nominal and propose recoil-to-top against recoil-to-W as the variation; we keep the CMS default as
  nominal (it is what the full simulation has) and run all three.
- **Colour reconnection has never touched the W in our samples**: resonances decay after reconnection unless
  `PartonLevel:earlyResDec = on` (the CMS "ERD-On" sample). This is the most relevant variation not yet run.
- **Our Herwig samples have two defects.** (a) Herwig decays K0S, Λ, Σ, Ξ, Ω where Pythia keeps them (cτ > 10 mm):
  every Herwig–Pythia charge-flow comparison so far is biased. (b) Herwig 7.3.0p1 loses 20–300 GeV of momentum in
  1–2% of the events in the shower step; 7.2.3p2 does not (0 of 300). Whether (b) touches the W jet is not known.
  Our Herwig is also not CMS's (7.2.2, Q2 scheme, CH3, plain reconnection, α_s 0.118 against our 0.102).
- **Weights are weaker than assumed**: the FSR ×½ weight has an effective sample of 0.2% with our controls (CMS uses
  oversampling 10, twice the CPU); the new hadronisation weights were unusable as tried (means 0.08–23); ISR weights
  are fine. FSR and hadronisation variations therefore need explicit runs unless the pilot shows otherwise.
- **Our "global recoil" (−0.10) is not a model variation** (matrix-element corrections left on, against the manual);
  our "Vincia" is the Vincia shower with CP5 hadronisation, no Vincia tune and no matrix-element corrections.
- **MadEvent's decay-angle artifact is in its weighted sampling** (cause not found); MadEvent decay-chain events are
  not used as they are.
- **Scale**: a ρ₀₀ shift of 0.005 at 3σ needs about 23M events per paired Pythia variation, about 52M for Herwig or
  Vincia [E]; today's 4M resolves 0.012. Nothing beyond today's scale fits in the user EOS area (60 GB free).

## 3. The list of variations (to prune)
The catalogues hold every entry with its source, range and reasoning; this is their union, ordered by group. Column
"how": W = a weight in the nominal run, R = a separate shower run on the nominal's LHE events, P = new parton level.
"Have" = run before (at 400k or 4M, with the old nominal). Tier: **1** proposed for stage 1; **2** only after a
pilot shows it runs and does something; **3** listed, not proposed (reason given). Sizes are expectations.

### 3.1 Pythia: final-state shower
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| FSR μ_R, global | ×½, ×1/√2, ×√2, ×2 | W + R at ×½ and ×2 (closure of the weight) | W | 1 |
| FSR μ_R per branching (g→gg, q→qg, g→qq̄, x→xg) | ×½, ×2 | W | no | 1 |
| FSR non-singular terms (cNS), global and per branching | ±2 | W | no | 1 |
| FSR α_s at the value data prefer | α_s(m_Z) ≈ 0.14 (CMS fit) against CP5's 0.118 | R | no | 1 |
| shower cutoff `TimeShower:pTmin` | 0.5 → 0.25, 1.0 GeV | R | no | 1 |
| g→qq̄ kernel and scale (`weightGluonToQuark`, `scaleGluonToQuark`) | documented options | R | no | 1 (charge flow) |
| α_s order and CMW scheme, `alphaSmax`, renormalisation shift | documented options | R | no | 2 |
| new kernel terms (`cEmit`, `hEmit`) | documented | R | no | 2 |
| azimuthal asymmetry from gluon polarisation (`phiPolAsym`) off | off | R | no | 1 (angular structure) |
| interleaving and dead-cone options | off/on | R | no | 3 (small) |

### 3.2 Pythia: recoil, resonance decays, matrix-element corrections
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| recoil to b (nominal) / to top / to W | `recoilStrategyRF` 1 / 0 with `weightRF` 1 / 0 with `weightRF` 0 | R | first two | 1 |
| `recoilRFUseParents` | on | R | no | 2 |
| matrix-element corrections off (all; first emission only; in resonance decays only) | off | R | all-off | 1 |
| global recoil with corrections off (as the manual requires) | on | R | wrong form | 2 (technical extreme) |
| early resonance decays | on, with CP5, CR1, CR2 | R | no | 1 |
| `ColourReconnection:forceResonance` | on | R | no | 2 |

### 3.3 Pythia: ISR, MPI, beam remnants, colour reconnection
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| ISR μ_R, cNS, PDF members | ×½, ×2; ±2 | W | μ_R | 1 |
| ISR off, MPI off, hadronisation off, FSR only (stages) | off | R | yes | 1 |
| CP5 up / down (MPI and reconnection range) | CMS values | R | yes | 1 |
| CR1 (QCD-inspired), CR2 (gluon move), reconnection off | CMS tunes | R | yes | 1 |
| `SpaceShower:dipoleRecoil`, beam-recoil options | on | R | no | 2 |
| MPI `pT0Ref`, primordial kT | tune range | R | no | 3 (covered by CP5 up/down) |

### 3.4 Pythia: hadronisation and decays
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| Lund a, b, `StringPT:sigma` | Monash/CP5 uncertainty, and the CR1 values alone (they are retuned inside CR1) | R (W if the pilot closes) | no | 1 |
| strangeness, diquark and baryon rates (`probStoUD`, `probQQtoQ`, …) | tune range | R (W if the pilot closes) | no | 1 (charge flow) |
| b fragmentation (Bowler r_b up/down, Peterson) | CMS values 1.056 +0.196 −0.201 | R or CMS per-jet weights | no | 2 (b jet, not W jet) |
| popcorn off; rope hadronisation; thermal model; close packing | model switches | R | no | 2 |
| Bose–Einstein, hadronic rescattering | on | R | no | 2 |
| EvtGen decays; `tau0Max`; QED radiation in decays and `mMaxGamma` (ours 10, CMS 4) | CMS values | R | no | 1 for the CMS values in the nominal; 3 as variations |

### 3.5 Pythia: tunes and alternative showers
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| Monash, A14 with its eigentunes (FSR pair "var2") | tunes | R | no | 1 (Monash, A14 central, var2±) |
| Vincia with its own tune; Vincia with CP5 hadronisation | — | R | second | 1 |
| Vincia helicity shower (radiation that knows the W polarisation) | on (needs helicities in the LHE) | R | no | 1 if the LHE carries helicities |
| Vincia FSR scale and cutoff | ×½, ×2 | R | no | 2 |
| Dire | Pythia 8.315 only | R | no | 3 (removed from Pythia) |
| Pythia 8.309 with the CMS card (exact CMS GEN) | version | R | no | 1 (one sample: validates our 8.317 nominal) |
| reseed | new seeds | R | yes | 1 (null control) |

### 3.6 Herwig 7
Every row needs the stable-particle fix; the version depends on pilot 5.2.
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| CMS-like card (Q2 scheme, CH3, plain reconnection, α_s 0.118, CMS PDFs) | 7.2.3p2 (inputs identical to CMS's 7.2.2) | R | no | 1 (the Herwig reference) |
| 7.3 default (dot-product scheme, 7.3 hadronisation) | 7.3.0p1 | R | yes, defective | 1 if pilot 5.2 clears it |
| evolution scheme: Q2, pT, dot-product, dot-product-veto, each with its tune | snippets | R | one | 1 |
| colour partner (`PartnerMethod` Random / Maximum; `ScaleChoice`) | options | R | yes | 1 (measured −0.13) |
| kinematics reconstruction (default / General; ISR boost options) | options | R | yes | 1 |
| matrix-element corrections in t and W decays; `HardEmission POWHEG` | off; POWHEG | R | no | 1 |
| shower α_s and cutoff | 0.118 / 0.1244 (both occur in CMS fragments); pT_min | R | no | 1 |
| shower scale weights (hard and secondary) | ×½, ×2 | W (reader to be written) | no | 1 |
| spin and azimuthal correlations in the shower | off | R | no | 1 (angular structure) |
| g→qq̄ angular ordering and coupling scale | options | R | no | 2 |
| cluster hadronisation: ClMax, ClPow, PSplit, strangeness, 7.3 dynamic threshold | tune range | R | no | 1 (two or three points) |
| colour reconnection: Plain / Baryonic / Statistical | options | R | one | 1 |
| dipole shower with its own tune | `Dipole_AutoTunes_gss` | R | wrong tune | 1 |
| Lund string hadronisation after the Herwig shower (TheP8I) | installed, untested, no tune file | R | no | 2 (separates shower from hadronisation) |
| MPI (CH3 parameters), QED/EW shower | options | R | no | 3 (small) |

### 3.7 Other programs
Sherpa 3.0.3 has no LHE reader: it needs its own tt̄ generation (unpaired, 2× the events). Tier 2: decide after
stage 1 shows whether Herwig and Vincia bracket the model dependence. PanScales and Deductor cannot do top decays.

### 3.8 Matrix-element level (new parton level; not shower runs)
| Variation | Values | How | Tier |
|---|---|---|---|
| hard-process μ_R, μ_F, PDF | 7-point, PDF set | W in the LHE | 1 (free) |
| decay treatment (MadSpin / decay chain) | — | P | settled by section 4.2 |
| top mass, top and W width | 171.5, 173.5 GeV | P | 2 (small samples) |
| NLO production and hdamp (Powheg, CMS 250 / 158 / 418 GeV); NLO in decay (bb4l) | — | P, via the CMS full-simulation samples | 3 here (belongs to the full-simulation step) |
| SMEFT | 86 hypotheses | W | section 4.2 |

Count of tier-1 samples [E]: about 40 Pythia runs (of which about 12 exist in an old form), 3 Vincia, 16 Herwig.

## 4. The production (method card)

### 4.1 Definition
- **Nominal**: Pythia 8.317, CP5, `recoilStrategyRF = 1`, the CMS common settings (`tau0Max` 10 mm, CMS's QED and
  `mMaxGamma`), and by hand the 8.309 defaults that 8.317 changed where a switch exists (`stopMass` 1.0). One sample
  with Pythia 8.309 (LCG has it; to be checked) measures what cannot be switched back (the popcorn fix).
- **Weights in the nominal run**: the 44 CMS groups plus the per-branching cNS groups, oversampling 10 (42 ms per
  event). Not CMS's `MPIshowers = on` (245 ms per event, 12× the shower): one 4M sample with it on, as a variation.
  This choice cannot be changed later without a rerun, since it changes the event sequence.
- **Every variation** is a shower of the same LHE events as the nominal, chunk by chunk, so that shifts are paired.

### 4.2 Hard process (recommendation)
MadGraph LO QCD tt̄ at 13.6 TeV with **MadSpin** decays, if the 6M test that is running comes out physical
(prediction ρ₊₊ = +0.0004, ρ₀₀ = 0.6975; verdict today). Generated semileptonic only (100% instead of 37.5%
efficiency, to be tried) with pT(top) > 150 GeV at generation (keeps 99.95% of the events with pT(W_had) > 180 GeV),
plus a smaller inclusive sample for the resolved category. If MadSpin fails: MadEvent with each W's decay angles
reweighted to the matrix element.

**Not vibegraph for everything**, and the reasons are not storage (the 86 EFT weights are 0.3 kB per event):
- CPU: about 0.5 s per passing event with weights against 3–10 ms, i.e. 3200 CPU-h per 23M [E] before any shower;
- it is LO *with electroweak tt̄ production*, so it is neither our QCD sample nor CMS's; about 1% duplicated events;
- EFT weights depend only on the hard process: they are needed once, on the nominal's events, not per variation.
  Since every variation shares the nominal's LHE events, weights attached to the LHE events serve all variations.
Proposed instead: (a) the EFT weights are computed for the nominal's own LHE events by matrix-element reweighting
(MadGraph's reweight module with the same SMEFT model, to be validated against vibegraph on a common sample), so
that every variation carries them through the LHE event id; if (a) fails validation, (b) a dedicated vibegraph
sample of a few million events showered with the nominal and the five largest variations only.

### 4.3 Outputs
Per event, written by the C++ generator program, one file per job, on EOS (group area):
- all final-state particles: momentum quantised as MiniAOD packed candidates, PDG id, vertex class, and labels of
  the parton system (W, b, top radiation, ISR, MPI) taken from the partons and the string or cluster index, not
  invented per hadron (an OR over a string gives "ISR" to 75% of the particles): 4.5 kB;
- partons just before hadronisation, with colours (+3.4 kB float32; quantised [E] about 1.5 kB), for the nominal and
  every variation: this makes "hadronisation only" and string-level studies possible without a rerun;
- the hard process (t, W, b, decay products, helicities), the LHE event id (chunk, index), all weights with names;
- per file: schema version, generator and code versions, settings file and its hash, seed, LHE chunk.
Herwig through the same writer (its HepMC is 72–90 kB per event and is not kept). Full events rather than cones:
quantised full events (4.5 kB) are smaller than float32 cones (5.8 kB), and nothing is dropped.
Today's derived records (`jets`, `variants`, `wide`, `pairs`, …) are then made from these files by an analysis job,
not on the generation worker.

### 4.4 Prediction
- The option-1 nominal reproduces `_r4_recoilRF1` records exactly when run with today's seeds and settings.
- Shifts already measured recur within their uncertainties with the new nominal for the variations that do not
  touch the recoil (CR2 −0.031 ± 0.012, CP5 up/down, MPI off); recoil-to-top is +0.016 ± 0.004 reversed in sign.
- Unknown, to be measured: early resonance decays, FSR α_s 0.14, hadronisation parameters, Herwig CMS-like.

### 4.5 Validation (each seen to fail on a planted defect before the production)
- Format: stored particles of 10k nominal events rerun through the record code give the existing records bit for
  bit; planted defects: quantisation too coarse, a dropped particle class, a wrong event id.
- Pairing: the guard of `records.checkPairing` on every variation (hard-process angles of paired events agree).
- Weights against explicit runs: FSR ×½ and ×2, one hadronisation parameter; the weight is used only where it
  closes within the uncertainty, otherwise the explicit run is the variation.
- Null: the reseed sample; pulls of all estimators against zero.
- Stable-particle definition: identical lists of stable species in Pythia and Herwig files.
- Momentum conservation of every event, stored as a flag; flagged events are counted per sample.

### 4.6 Reuse
`vpolgen` (already writes all visible particles into its worker ntuple), `vpolhepmc`, `submit_templates.py`,
`records.py` (`lheMap`, `checkPairing`, `shiftWithError`), `slim_records.py`. New code: the particle writer and its
reader in `analysis/studies/vpol/` (library, tested), a per-event time limit in the generator programs (four chunks
hung deterministically in past productions), the Herwig weight reader.

### 4.7 Stages
- **Stage 1**: nominal and every tier-1 variation at 4M events (resolves 0.012 at 3σ for Pythia, about 0.018 for
  Herwig and Vincia [E]); this is the pruning by measurement.
- **Stage 2**: the nominal and the variations that stage 1 shows to matter (or that are standard: FSR, recoil, CR,
  early resonance decays, Herwig reference) extended to about 24M with new LHE chunks and seeds: resolves 0.005.
- **Stage 3**, if the measurement needs it: selected variations beyond 24M.
Extensions add files; no file of an earlier stage is rewritten.

## 5. Pilot programme before any production job
Each is a local or single-job run of minutes to an hour.
1. MadSpin verdict (running); semileptonic-only MadSpin and the top-pT cut; helicities in the MadSpin LHE (needed
   for the Vincia helicity shower).
2. Herwig 7.3.0 momentum loss: flag events in 10k and compare W-jet mass and energy flow of flagged and unflagged
   events; decide 7.3.0 or 7.2.3p2 (or both) for the Herwig rows. Stable-particle fix verified.
3. Weights: closure of FSR ×½/×2 weights against explicit runs with oversampling 10; hadronisation weights with
   the documented diagnostics; whether cNS weights act on matrix-element-corrected emissions; CPU of each family.
4. `recoilToColoured` is a no-op in 8.317 (two seeded runs); the three recoil options differ as documented.
5. Whether Pythia's W → q q′ g correction uses the W polarisation (compare polarised W samples with corrections on
   and off): it decides how much the Vincia helicity shower can tell us.
6. Cards that have never run: early resonance decays with CR1/CR2, TheP8I, Herwig `HardEmission POWHEG`, the CMS-like
   Herwig card at 1k events, Pythia 8.309 with the CMS card.
7. EFT weights by reweighting the nominal's LHE events against vibegraph on a common sample.
8. The format known-answer test of 4.5, the time limit, and one pilot job per generator whose output is read back.

## 6. Budget [E]
| Stage | Samples | CPU-hours | EOS |
|---|---|---|---|
| pilots | — | 50 | 20 GB (scratch) |
| LHE (MadSpin, 30M semileptonic with cut, 4M inclusive) | 2 | 150 | 60 GB |
| stage 1 at 4M: 40 Pythia (50–60 CPU-h each with oversampling), 3 Vincia (370), 16 Herwig (320–670) | 59 | 2 300 + 1 100 + 5 000–10 000 | 59 × 24 GB = 1.4 TB |
| records from the files (analysis jobs) | 59 | 600 | 0.65 TB |
| stage 2 to 24M: nominal + 12 Pythia, 1 Vincia, 3 Herwig | 17 | 3 500 + 1 800 + 5 000–9 000 | 2.0 TB + 0.9 TB records |
Totals: stage 1 about 9 000–14 000 CPU-hours and 2.1 TB; with stage 2 about 20 000–28 000 CPU-hours and 5 TB.
Herwig is half of the CPU: pruning its 16 rows is the largest lever. All of it goes to the group EOS area
(`lpcpfnano`, 13 TB free of 350; the user area has 60 GB): stage 1 would take it from 96.2% to 96.8%.

## 7. Decisions that are the user's
1. **Pruning** of section 3: which tier-1 rows to drop, which tier-2 rows to promote.
2. **Hard process**: MadSpin LO QCD (recommended, pending today's verdict), and the EFT weights by reweighting the
   nominal's events rather than generating everything with vibegraph.
3. **Nominal details**: Pythia 8.317 with CMS settings (recommended) or Pythia 8.309 itself; weights with
   oversampling 10 and without weights on MPI showers.
4. **Output content**: full events quantised plus partons (recommended, 6 kB per event) or cones.
5. **Scale and storage**: stage 1 at 4M for every tier-1 row, then stage 2; the group EOS area for about 2 TB
   (stage 1) to 5 TB (with stage 2); the CPU budget above.
6. **Herwig**: which version is the reference (7.2.3p2 with the CMS card, recommended) and how many internal
   variations to afford.

## 8. Order of work
Review by the user → pilots of section 5 (within the pilot budget) → design check of the writer and format by a
fresh reviewer → LHE production → nominal pilot job, inspected → stage 1 → read against the predictions → stage 2.
WP3c of `Vpol_tt_semi_plan.md` (the nominal switch in the note scripts) and the 4M scale-out of the estimator
benchmark use the stage-1 files.
