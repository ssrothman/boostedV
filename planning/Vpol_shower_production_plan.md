# Plan: one production of all shower variations (Vpol_tt_semi)

Status: **proposal for the user's review** (requested 2026-12-11), third version after two rounds of the design check
`reviews/20261211-shower-production-plan.md`. Nothing is submitted before the user approves it.
Inputs, each with its sources: `shower_production/pythia_vincia.md` (108 entries; rows cited as A1…K4),
`shower_production/herwig_others.md` (about 85), `shower_production/published_practice.md` (30 sources),
`shower_production/design_inputs.md` (measured sizes, CPU, weights, vibegraph, events needed). Numbers are from
those files; [E] marks an estimate.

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
   run once, on hard-process events we trust, with the CMS-default shower as nominal.
2. Outputs from which any observable can be recomputed without a re-shower: the particles, the partons before
   hadronisation, the hard process, every weight, and the provenance to regenerate any lost file bit for bit.
3. Sample sizes that bound the shifts at a stated target, reached in stages that add events and never replace them.

What the production fixes for good (a change of any of these reruns every paired variation): the hard process and
its generation cuts, the nominal's settings including its weight controls, the stored content.

## 2. What the inputs change in what we believed
- **The CMS shower nominal is confirmed**: Summer24 GEN ran Pythia 8.309, whose default is the b quark as recoiler
  (`recoilStrategyRF = 1` in 8.317). According to an ATLAS note (second-hand), the Pythia authors now advise against
  that option as a nominal and propose recoil-to-top against recoil-to-W as the variation; we keep the CMS default
  (it is what the full simulation has) and run all three. The CMS *hard process* is Powheg hvq at NLO with the
  POWHEG veto in the shower: ours is not that (decision 2).
- **Colour reconnection has never touched the W in our samples**: resonances decay after reconnection unless
  `PartonLevel:earlyResDec = on` (the CMS "ERD-On" sample). The most relevant variation not yet run.
- **Our Herwig samples have two defects.** (a) Herwig decays K0S, Λ, Σ, Ξ, Ω where Pythia keeps them (cτ > 10 mm):
  every Herwig–Pythia charge-flow comparison so far is biased. (b) Herwig 7.3.0p1 loses 20–300 GeV of momentum in
  1–2% of the events in the shower step; 7.2.3p2 showed none in 300 events, where 3–5 were expected at the 7.3.0
  rate (rough: the runs share events and seed). Whether (b) touches the W jet is not known. Our Herwig is also not
  CMS's (7.2.2, Q2 scheme, CH3, plain reconnection, α_s 0.118 against our 0.102).
- **Weights are weaker than assumed**: the FSR ×½ weight has an effective sample of 0.2% with our controls (CMS uses
  oversampling 10, twice the CPU); the new hadronisation weights were unusable as tried (means 0.08–23); the ISR PDF
  weights came out as a single weight of 1; ISR scale weights are fine.
- **Our "global recoil" (−0.10) is not a model variation** (matrix-element corrections left on, against the manual);
  our "Vincia" is the Vincia shower with CP5 hadronisation, no Vincia tune and no matrix-element corrections.
- **MadEvent's decay-angle artifact is in its weighted sampling** (cause not found): not used as it is.
- **Scale**, in events that pass the hard-process cut pT(W_had) > 180 GeV of the `tmpl` samples: σ of a paired ρ₀₀
  shift is 0.004 at 4M for Pythia variations and [E] 0.006 for Herwig and Vincia (0.019 at 400k).

## 3. The list of variations (to prune)
The catalogues hold every entry with source, range and reasoning; this is their union by group. "How": W = a weight
in the nominal run, R = a separate shower run on the nominal's LHE events, P = new parton level. "Have" = run before
(at 400k or 4M, with the old nominal). Tier **1**: proposed for stage 1. Tier **2**: a card that has never run; it
enters stage 1 once a pilot shows it runs and is technically sound (no judgement of its size is made at pilot scale).
Tier **3**: listed, not proposed, with the reason. Size ratings are the catalogues' expectations.

### 3.1 Pythia: final-state shower
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| FSR μ_R, global | ×½, ×1/√2, ×√2, ×2 | W, and R at ×½ and ×2 (their own definition, section 4.5) | W | 1 |
| FSR μ_R and non-singular terms (cNS) per branching (g→gg, q→qg, g→qq̄, x→xg) | ×½, ×2; ±2 | W (in the 44 CMS groups) | no | 1 |
| FSR α_s at the value data prefer | α_s(m_Z) ≈ 0.14 (CMS fit) against CP5's 0.118 | R | no | 1 |
| shower cutoff `TimeShower:pTmin` | 0.5 → 0.25, 1.0 GeV | R | no | 1 |
| g→qq̄ kernel and scale (`weightGluonToQuark`, `scaleGluonToQuark`) | documented options | R | no | 1 (charge flow) |
| azimuthal asymmetry from gluon polarisation (`phiPolAsym`) | off | R | no | 1 (angular structure) |
| FSR start scale in resonance decays (A14) | documented options | R | no | 1 (W kinematics, medium) |
| α_s order and CMW, `alphaSmax`, renormalisation shift (A7) | documented options | R | no | 2 |
| new kernel terms (`cEmit`, `hEmit`; A10–A11) | documented | R | no | 2 |
| interleaving and dead-cone options | off/on | R | no | 3 (rated small) |

### 3.2 Pythia: recoil, resonance decays, matrix-element corrections
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| recoil to b (nominal) / to top / to W | `recoilStrategyRF` 1 / 0 with `weightRF` 1 / 0 with `weightRF` 0 | R | first two | 1 |
| `recoilRFUseParents` | on | R | no | 2 |
| matrix-element corrections off: all; in the W decay only; in the top decay only (`skipFirstMECinResDecIDs` {24}, {6}) | off | R | all-off | 1 |
| global recoil with corrections off (as the manual requires) | on | R | wrong form | 2 (a technical extreme) |
| early resonance decays | on, with CP5, CR1, CR2 | R | no | 1 |
| `ColourReconnection:forceResonance` | on | R | no | 2 |
| toy reconnection models, colour-flipped W (worst-case colour flow; ATLAS: "similar size to the dominant" terms) | hooks | R | no | 2 |

### 3.3 Pythia: ISR, MPI, beam remnants, colour reconnection
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| ISR μ_R, cNS | ×½, ×2; ±2 | W | μ_R | 1 |
| ISR PDF members | — | W | no | 2 (gave one weight of 1 in the test) |
| ISR dampening (`pTdampFudge`, `pTmaxMatch`): the LO analogue of hdamp | ×½, ×2 | R | no | 1 |
| ISR and MPI α_s | tune range | R | no | 2 (medium) |
| ISR off, MPI off, hadronisation off, FSR only (stages) | off | R | yes | 1 |
| CP5 up / down (MPI and reconnection range) | CMS values | R | yes | 1 |
| CR1 (QCD-inspired), CR2 (gluon move), reconnection off | CMS tunes | R | yes | 1 |
| `SpaceShower:dipoleRecoil`, beam-recoil options | on | R | no | 2 |
| MPI `pT0Ref`, primordial kT | tune range | R | no | 3 (inside CP5 up/down) |

### 3.4 Pythia: hadronisation and decays
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| Lund a, b, `StringPT:sigma` | tune uncertainty, and the CR1 values alone (retuned inside CR1) | R; W stored too | no | 1 |
| strangeness, diquark and baryon rates (`probStoUD`, `probQQtoQ`, …) | tune range | R; W stored too | no | 1 (charge flow) |
| charm fragmentation (`rFactC`): W → cs is half of the hadronic W decays | tune range | R; W stored too | no | 1 |
| b fragmentation (Bowler r_b 1.056 +0.196 −0.201, Peterson) | CMS values | R | no | 2 (b jet, not W jet) |
| popcorn off; rope hadronisation; thermal model; close packing | model switches | R | no | 2 |
| Bose–Einstein, hadronic rescattering | on | R | no | 2 |
| EvtGen decays (a separate CMS sample, not the CMS nominal) | on | R | no | 2 |
| `tau0Max`, QED radiation in decays, `mMaxGamma` (ours 10, CMS 4) | CMS values | in the nominal | — | — |

### 3.5 Pythia: tunes and alternative showers
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| Monash; A14 central and FSR eigentune pair (var2) | tunes | R | no | 1 |
| CP1–CP4 (other α_s and PDF orders; rated medium–large) | CP2, CP4 | R | no | 1 |
| Vincia with its own tune; Vincia with CP5 hadronisation | — | R | second | 1 |
| Vincia FSR scale (rated large) | ×½, ×2 | R | no | 1 |
| Vincia helicity shower (radiation that knows the W polarisation) | on (needs helicities in the LHE) | R | no | 1 if the LHE carries helicities |
| Vincia recoil option in resonance decays (J6), cutoff | options | R | no | 2 |
| Dire | Pythia 8.315 only | R | no | 3 (removed from Pythia) |
| reseed | new seeds | R | yes | 1 (null control) |
| weights on MPI showers (`MPIshowers = on`, the CMS weight setting) | on | R | no | 1 (one sample; 12× the shower CPU) |
The Pythia 8.309 comparison is a pilot (5.4), not a variation: it decides the nominal.

### 3.6 Herwig 7
Every row needs the stable-particle fix; the version depends on pilot 5.2.
| Variation | Values | How | Have | Tier |
|---|---|---|---|---|
| CMS-like card (Q2 scheme, CH3, plain reconnection, α_s 0.118, CMS PDFs) | 7.2.3p2 (inputs identical to CMS's 7.2.2) | R | no | 1 (the Herwig reference) |
| CH3 up / down (values of CMS GEN-19-001: pT_min0, reconnection probability) and MPI off | — | R | no | 1 (the standard Herwig UE variation) |
| 7.3 default (dot-product scheme, 7.3 hadronisation) | 7.3.0p1 | R | yes, defective | 1 if pilot 5.2 clears it |
| evolution scheme: Q2, pT, dot-product, dot-product-veto, each with its tune | snippets | R | one | 1 |
| colour partner (`PartnerMethod` Random / Maximum; `ScaleChoice`) | options | R | yes | 1 (measured −0.13) |
| kinematics reconstruction (default / General; ISR boost options) | options | R | yes | 1 |
| hard emission in t and W decays: corrections off; `MECorrMode` hard / soft; `UseMEForT2`; `HardEmission POWHEG` | options | R | no | 1 |
| shower α_s and cutoff | 0.118 / 0.1244 (both occur in CMS fragments); pT_min | R | no | 1 |
| shower scale weights (hard and secondary) | ×½, ×2 | W (reader to be written; pilot 5.3) | no | 1 |
| spin and azimuthal correlations in the shower | off | R | no | 1 (angular structure) |
| cluster hadronisation: ClMax, ClPow, PSplit, strangeness; `ClSmrLight`/`ClDirLight` (the angular memory of the W quarks); charm clusters | tune range | R | no | 1 (three or four points) |
| 7.3 fission and mass-measure options, dynamic threshold | options | R | no | 2 (rated unknown) |
| colour reconnection: Plain / Baryonic / Statistical / BaryonicMesonic | options | R | one | 1 |
| dipole shower with its own tune; its α_s (rated large) | `Dipole_AutoTunes_gss`; α_s | R | wrong tune | 1 |
| g→qq̄ angular ordering and coupling scale | options | R | no | 2 |
| Lund string hadronisation after the Herwig shower (TheP8I) | installed, untested, no tune file | R | no | 2 (separates shower from hadronisation) |
| QED/EW shower | options | R | no | 3 (rated small) |

### 3.7 Other programs
Sherpa 3.0.3 has no LHE reader: it needs its own tt̄ generation (unpaired, twice the events). Tier 2: decided after
stage 1 shows whether Herwig and Vincia bracket the model dependence. PanScales and Deductor cannot do top decays.

### 3.8 Matrix-element level (new parton level; not shower runs)
| Variation | Values | How | Tier |
|---|---|---|---|
| hard-process μ_R, μ_F, PDF | 7-point, PDF set | W in the LHE | 1 (free) |
| decay treatment | — | P | section 4.2 |
| top mass, top and W width | 171.5, 173.5 GeV | P | 2 (small samples, unpaired) |
| NLO production with the POWHEG veto and hdamp (CMS 250 / 158 / 418 GeV) | CMS gridpacks exist on cvmfs | P | decision 2 |
| NLO in decay, off-shell (bb4l) | — | P | 3 (not available here; ATLAS's recommendation for off-shell effects) |
| SMEFT | 86 hypotheses | W | section 4.2 |

Count of tier-1 samples [E]: 48 Pythia, 5 Vincia, 26 Herwig (79), before pruning.

## 4. The production (method card)

### 4.1 Definition
- **Nominal shower**: Pythia 8.317, CP5, `recoilStrategyRF = 1`, the CMS common settings (`tau0Max` 10 mm, CMS's
  QED setting and `mMaxGamma`), and by hand the 8.309 defaults that 8.317 changed where a switch exists (`stopMass`
  1.0). Pilot 5.4 measures what cannot be switched back (the popcorn fix) before the nominal is fixed. Pythia 8.309
  itself as the nominal would have no `weightRF`, hence no recoil-to-top variation.
- **Weights in the nominal run only**: the 44 CMS groups (they contain the per-branching μ_R and cNS variations),
  oversampling 10 (42 ms per event), and the hadronisation weights (`VariationFrag`; they cost no CPU and do not
  change the events, so they are stored even though unusable as first tried). Not CMS's `MPIshowers = on` (245 ms
  per event): one sample with it on, as a variation. The weight controls change the event sequence and cannot be
  changed later. Variations run without weights (25 ms per event).
- **Every variation** is a shower of the same LHE events as the nominal, chunk by chunk, so that shifts are paired.
  Pairing across programs and versions is valid: only the hard process is shared.

### 4.2 Hard process
All candidates are LO; none is the CMS nominal (Powheg hvq at NLO, POWHEG veto in the shower).
| Route | Decay angles | CPU per event passing the W cut | EFT weights | Open |
|---|---|---|---|---|
| A. MadGraph LO QCD + MadSpin | 599k: 1.6σ from physical; 6M test running | [E] 40 ms (10 ms per semileptonic event, 27% pass after pT(t) > 150 GeV) | not available (see below) | verdict; semileptonic-only decays |
| B. vibegraph (SMEFTsim, SM point), `htjmin = 180` | 940k: within 1σ of LO, not tested beyond ±0.0014 | 180 ms without, [E] 500 ms with the 86 hypotheses | exact, on every event, 0.3 kB | includes electroweak tt̄ production; 1% duplicated events; Herwig reads twice the cross section |
| C. CMS Powheg hvq gridpack (NLO) | not measured | not measured (no boosted cut known; 7.3% of the events pass) | none | whether it runs here; decay-angle accuracy of its decays; negative weights |

Events are filtered on the hard-process pT(W_had) > 180 GeV **before** the shower (a cut on the W momentum, as in
the `tmpl` samples), so that every showered event counts in the boosted analysis.

**On "everything with vibegraph, with the EFT weights"**: the first version of this plan rejected it for CPU; that
argument does not hold. Route B costs [E] 560 CPU-hours per 4M passing events and 3 400 for 24M, about a tenth of
the production (Herwig dominates). What it buys: exact EFT weights on the events every variation shares, so that
any shower variation can be studied at any EFT point. What it costs in physics: electroweak production is in the
sample, and colour flow, top width and the shower's matrix-element corrections stay SM under the weights
(conditions (a)–(e) of `design_inputs.md` §4.2). Of these, the SM colour flow affects the colour-octet and
four-quark operators; the SM top width and the SM vertex in Pythia's correction of t → bWg affect the Wtb-vertex
operators (C_tW on the first emission in the decay, the radiation nearest the W jet). Its decay angles are verified
3–4 times less precisely in σ than MadSpin's will be at 6M (ρ₀₀ ± 0.0014 against about ± 0.0005 per charge). The
alternative of reweighting route A's events with MadGraph's reweight module is **unsupported**: nothing in the
inputs measures it, its CPU is unknown, and whether it reweights the MadSpin decays (where the Wtb operators act)
is not established. It is kept only as a pilot (5.6) with checks that can fail.

Recommendation: decide between A and B after pilots 5.1 and 5.6. Route B keeps electroweak production: dropping
it with coupling orders on the process (`QCD=2 QED=0`) silently removes C_tG and the four-quark operators from the
weights. B if the electroweak part is shown negligible for ρ and the W-jet observables at the SM point (or removed
from the SM amplitudes only, with the check of pilot 5.1 that the operators survive), its decay angles hold at the
6M-equivalent precision, and the duplicates are understood; otherwise A, with a dedicated vibegraph sample showered with the nominal and the largest
variations for the EFT studies (budgeted in section 6). C is the user's call (decision 2): it is the only route
that matches the full simulation's hard process, and the only one with unknown feasibility; with 7.3% of its
events passing the W cut it needs about 55M LHE events for stage 1 and 330M with stage 2.

The resolved category needs events below the W cut: a second, inclusive LHE sample. Which variations are showered
on it is decision 7.

### 4.3 Outputs
Per event, written by the C++ generator program, one file per job, on EOS (group area):
- all final-state particles (momentum, PDG id, production vertex, flags for a b-hadron, c-hadron or τ ancestor),
  and per particle the index of its string or cluster and of the
  parton system behind it (W, b, top radiation, ISR, MPI): labels come from the partons, not invented per hadron
  (an OR over a string gives "ISR" to 75% of the particles);
- partons just before hadronisation with colours, and the junction list;
- the hard process from the generator's own event record (t, W, b, decay products, helicities), the shower-level
  copies of the resonances after recoil (today's `Truth_*`), the weakly decaying B hadrons, the LHE event id
  (chunk, index), all weights with names, a momentum-conservation flag;
- per file: schema version, generator and code versions, settings file and its hash, seed, LHE chunk.
Herwig through the same writer (its HepMC is 72–90 kB per event and is not kept).
Precision: float32 (15 kB per event with partons), as `design_inputs.md` recommends; quantisation as in MiniAOD
(6 kB) loses checks at the 10⁻⁵ level (collinear safety of a new estimator, exact W mass from its partons) and is
the fallback if storage forces it (decision 4). Full events, not cones.
What the stored partons are for: parton-level observables and labels. Re-hadronising them with other settings is
**not claimed**; pilot 5.7 tests it, and it is listed as a capability only if that passes.
Today's derived records are made from these files by analysis jobs, not on the generation worker.

What would still force a rerun: anything in "fixed for good" of section 1, a Pythia or Herwig bug fix, an
observable that needs the shower history beyond partons and string indices.

### 4.4 Prediction
- With today's seeds, settings and LHE, the stored particles reproduce the `_r4_recoilRF1` records within the
  tolerance of 4.5.
- Shifts already measured recur within their uncertainties for the variations that do not touch the recoil (CR2
  −0.031 ± 0.012 at 400k, CP5 up/down, MPI off); recoil-to-top is −0.016 ± 0.004 relative to the new nominal.
- Unknown, to be measured: early resonance decays, FSR α_s 0.14, hadronisation parameters, Herwig CMS-like.

### 4.5 Validation (each seen to fail on its planted defect before the production)
- **Format.** Records made from the stored float32 particles of 10k nominal events against today's records
  (double-precision particles): jets with a discrete difference (soft-drop membership, subjet labels, the pT threshold) are counted and
  left out of the continuous comparison; for the others each column agrees within 10⁻⁵ relative or an absolute
  floor of 10⁻⁶ of the column's scale (angles, signed moments near zero). The allowed fraction of discrete
  differences comes from an independent emulation, fixed before the comparison: today's double-precision
  particles rounded to float32 inside `vpolgen` and run through the present record code. Planted defects: float16 momenta (must exceed both bounds),
  a dropped particle class, an event id offset by one.
- **Pairing.** `records.checkPairing` on every variation, with the angles of each sample read from its own
  generator record (never joined through the LHE id, or the guard compares a record with itself). Planted defect:
  an id offset.
- **Lost events.** Events skipped by the time limit or flagged for momentum loss in any sample are dropped from
  that sample and the nominal together for the paired shift, and their number and their nominal-sample W-jet
  distributions are reported per variation.
- **Weights.** The stored weights have CMS's definition (compensation term on, branchings below the threshold not
  varied); the explicit ×½ and ×2 runs are separate variations with their own definition and are not expected to
  agree with them. The machinery is tested in a matched pilot (5.3): weights with the compensation term off and
  the threshold at its minimum against the explicit run, at 4M events, on the high-statistics distributions the
  variation moves most (W-jet mass, constituent multiplicity, bins of the one-point energy flow), in units of
  their MC error (χ² probability above 1%); at this size ρ₀₀ itself closes only to about 0.012, which is stated
  with the result; a weight with N_eff/N below 0.1 is declared unusable whatever the comparison says. Planted
  defect: the weight of another group.
- **Null.** The reseed sample, by LHE chunk: the pulls of the per-chunk shifts (40 chunks per 400k) have width 1
  within its uncertainty. Planted defect: an unpaired bootstrap.
- **Stable particles.** Identical lists of stable species in Pythia and Herwig files.

### 4.6 Reuse
`vpolgen` (already writes all visible particles into its worker ntuple), `vpolhepmc`, `submit_templates.py`,
`records.py` (`lheMap`, `checkPairing`, `shiftWithError`), `slim_records.py`. New code: the particle writer and its
reader in `analysis/studies/vpol/` (library, tested), a per-event time limit in the generator programs (four chunks
hung deterministically in past productions), the Herwig weight reader.

### 4.7 Stages, and what each can claim
Event counts are events passing the hard-process W cut. Target δ: the size of a ρ₀₀ shift to be bounded (decision 5;
0.005 below is an example, against a statistical precision of 0.006–0.009 per 100 fb⁻¹).
- **Stage 1**: the nominal and every tier-1 variation at 4M (σ 0.004 Pythia, [E] 0.006 Herwig and Vincia). It
  ranks; it clears nothing at δ = 0.005: no variation can be shown to be below 0.005 at 4M, and a true shift of
  0.008 would pass a 3σ test only 16% of the time. A variation left at stage 1 is bounded at about 0.012 (Pythia)
  or 0.018 (Herwig, Vincia) and no better.
- **Stage 2**: a fixed envelope, extended by 20M events each: a core set named in advance, of 13 Pythia rows (FSR ×½ and
  ×2 as explicit runs, FSR α_s 0.14, recoil to top and to W, CR1, CR2, early resonance decays with CP5, CP5 up and
  down, reseed, and two hadronisation points: the string parameters a, b, σ at the CR1 values, and the strangeness
  and baryon rates at the edge of the tune range), Vincia with its tune, and three Herwig rows (the reference, the
  7.3 default, the dipole shower), plus the two Pythia rows that rank highest in |shift| at stage 1: 20 samples
  with the nominal. Stage-2 shifts are quoted from the 20M stage-2 events alone
  (σ 0.0018 Pythia, [E] 0.0027 Herwig and Vincia: bounds of about 0.0054 and 0.008), so that the ranking on
  stage-1 events does not bias them.
- Only variations at stage-2 size enter a systematic total. Next to that total the note quotes, for the variations
  left at stage 1, each value with its bound and the quadrature sum of their σ ([E] about 0.023 for 33 Pythia rows
  and 0.033 for 31 Herwig and Vincia rows): what is not controlled is shown, not dropped.
- **Why not "extend everything that is not cleared"**: under the rule |shift| + 2σ > 2δ with δ = 0.005, every
  Herwig and Vincia row and about two thirds of the Pythia rows are extended whatever their true shift, and stage 2
  costs [E] 66 000–111 000 CPU-hours and 20 TB (float32). That is the price of bounding every listed variation at
  0.01; it is offered in decision 5, not proposed. Pilot 5.8 measures whether Herwig-against-Herwig shifts (same
  program) have a smaller σ than Herwig against Pythia, which would cheapen the Herwig rows.
- **Stage 3**, if the measurement needs it: further rows extended in order of their stage-1 rank.
Extensions add files; no file of an earlier stage is rewritten.

## 5. Pilot programme before any production job
Each is a local run or a few condor jobs. The writer and format get their design check by a fresh reviewer before
the writer is written.
1. **Hard process.** MadSpin 6M verdict, with the criterion fixed here: physical if ρ₊₊ is within 2σ of +0.0004
   and more than 3σ from the MadEvent value −0.0020 (σ ≈ 0.0002 at 6M); anything else is "not established" and
   route A is not chosen on it. The production configuration itself (semileptonic-only decays, pT(t) cut, W filter)
   is checked against the LO ρ at 1M before use. Helicities in the LHE (for the Vincia helicity shower).
   vibegraph: duplicates; decay angles at higher precision; ρ and the W-jet kinematics with and without the SM
   electroweak production; if a QCD-only SM is used, C_tG and one four-quark operator must still move σ and m_tt̄
   as the known formulas say (planted defect: the plain `QCD=2 QED=0` process must fail this). Powheg hvq gridpack: does it run,
   time per event, decay angles (if the user wants route C considered).
2. **Herwig.** The 10k momentum-conservation test on 7.3.0p1 *and* 7.2.3p2: flagged fraction, and W-jet mass and
   energy flow of flagged against unflagged events. Stable-particle fix verified. The 7.2.3p2 chain (LCG_106, ROOT
   6.32) into the writer, the file read back in the coffea container (its RNTuple version may not be readable:
   TTree is the fallback). The CMS-like card at 1k events.
3. **Weights.** The matched closure of 4.5 for Pythia FSR; hadronisation weights with the documented diagnostics;
   whether cNS weights act on matrix-element-corrected emissions; CPU of each family; whether Herwig's "Hard"
   weights cover the t and W decay showers (explicit run against weight).
4. **Nominal.** Pythia 8.309 with the CMS card against our 8.317 nominal on the same 24M LHE events (new
   `tmpl`-like LHE; about 350 CPU-hours in all), with `listChanged()` of both; rule: if |Δ| + 2σ exceeds δ for any
   ρ parameter (σ ≈ 0.0016), the nominal is revisited with the user before production (identical versions would
   trigger this about a quarter of the time: the rule errs towards asking). At 4M the version could be
   cleared only to about 0.012. `recoilToColoured` is a no-op in 8.317 (two seeded runs); the three recoil
   options differ as documented.
5. **Physics checks that decide rows.** Whether Pythia's W → q q′ g correction uses the W polarisation (polarised
   W samples, corrections on and off); cards that have never run (early resonance decays with CR1/CR2, TheP8I,
   Herwig `HardEmission POWHEG`, toy reconnection).
6. **EFT weights by reweighting** (only if route A is preferred): the SM-point identity on the production LHE with
   matched parameters; an injected truth (reweighted SM sample against a sample generated at a non-SM point, in ρ
   against the known C_tW formulas and in m_tt̄, pT(t)); each seen to fail on a planted defect (decays not
   reweighted, wrong parameter card); CPU per event.
7. **Format.** The known-answer test of 4.5; re-hadronisation of 1k stored nominal events with the same settings
   against the original hadron level; the time limit; one pilot job per generator whose output is read back.
8. **Error scale on the new LHE.** Nominal and reseed at 400k on the production LHE: the shift uncertainty per
   event against the 0.004-at-4M assumption, before the event counts are fixed; and the same for a Herwig variation against the
   Herwig reference (item 4.7).

## 6. Budget [E]
Per event: Pythia 25 ms (nominal with weights 50; weights on MPI showers 245), CR tunes 45–60, Vincia 335, Herwig
290–600, records 25. Tier-1 samples before pruning: 48 Pythia, 5 Vincia, 30 Herwig (the rows of 3.6 give 28–33).
| Stage | Samples | CPU-hours | EOS, float32 (quantised) |
|---|---|---|---|
| pilots (incl. the 24M version comparison and the 4M weight closure) | — | 700 | 0.1 TB scratch |
| LHE for stage 1: route A 15M semileptonic / route B 4.8M | 1 | 50 / 560 | 20 GB |
| stage 1 at 4M: 48 Pythia, 5 Vincia, 30 Herwig | 83 | 1 850 + 1 900 + 9 700–20 000 | 5.0 TB (2.0 TB) |
| records of stage 1 | 83 | 2 300 | 0.9 TB |
| LHE for stage 2 (20M more): A 75M / B 24M | 1 | 210 / 2 800 | 100 GB |
| stage 2: nominal + 15 Pythia, 1 Vincia, 3 Herwig, 20M each | 20 | 2 400 + 1 900 + 4 800–10 000 | 6.0 TB (2.4 TB) |
| records of stage 2 | 20 | 2 800 | 1.1 TB |
| only with route A: vibegraph sample of 4M for the EFT studies, nominal + 5 Pythia variations | 6 | 560 + 170 | 0.4 TB |
Totals by route:
| Route | Stage 1, CPU-hours | With stage 2, CPU-hours |
|---|---|---|
| A (MadSpin) | 16 500–26 800 | 28 600–44 100 |
| A with the vibegraph sample for EFT | 17 200–27 500 | 29 300–44 800 |
| B (vibegraph) | 17 000–27 300 | 31 700–47 200 |
EOS: stage 1 5.9 TB (2.9 TB quantised); with stage 2 13 TB (6.5 TB quantised), plus
0.4 TB for the vibegraph sample of route A. Herwig is 60–75% of the stage-1
CPU: each Herwig row dropped saves 320–670 CPU-hours. Not in the table: the inclusive sample for the resolved
category (decision 7), and the "extend everything" option of 4.7 (66 000–111 000 CPU-hours, 20 TB).
Storage: the user EOS area has 60 GB free; the group area (`lpcpfnano`) has 13 TB free of 350 (96.2% used).
Float32 for both stages does not fit; float32 for stage 1 alone would take the group area to 97.9%.

## 7. Decisions that are the user's
1. **Pruning** of section 3: which tier-1 rows to drop, which tier-2 or tier-3 rows to promote.
2. **Hard process**, fixed for good by this production: LO (route A or B, decided by the pilots) or the CMS Powheg
   hvq gridpack at NLO (route C, feasibility unknown, no boosted cut, no EFT weights). Neither A nor B matches the
   CMS hard process or its shower matching.
3. **EFT weights**: vibegraph for the whole production (about 10% more CPU, exact weights everywhere, electroweak
   production included) or a dedicated vibegraph sample for the nominal and the largest variations.
4. **Nominal details and content**: Pythia 8.317 with CMS settings (recommended; 8.309 has no recoil-to-top);
   weights with oversampling 10 and without weights on MPI showers; float32 full events with partons (15 kB)
   or quantised (6 kB).
5. **The target δ and what stage 2 covers** (4.7): the fixed envelope proposed (a named core set bounded at about
   0.005–0.008, everything else shown with a bound of 0.012–0.018; the core set has two hadronisation points only,
   although hadronisation is the least studied input to the charge flow: more of them is the first thing to add), or every listed variation bounded at 0.01
   (66 000–111 000 CPU-hours, 20 TB), or something between by pruning the list first.
6. **Scale, storage and CPU**: stage 1 at 4M for every tier-1 row, then stage 2; the group EOS area for 2.9–5.9 TB
   (stage 1) and 6.5 TB quantised with stage 2; CPU by route as in section 6 (stage 1: 16 500–27 500 CPU-hours).
7. **Resolved category**: which variations (if any) are also showered on an inclusive sample.
8. **Herwig**: the reference version (7.2.3p2 with the CMS card, recommended) and how many internal variations
   to afford.

## 8. Order of work
Review by the user → design check of the writer and format → pilots of section 5 → hard process and nominal fixed
with the user → LHE production → nominal pilot job, inspected → stage 1 → read against the predictions → stage 2.
WP3c of `Vpol_tt_semi_plan.md` (the nominal switch in the note scripts) and the scale-out of the estimator
benchmark use the stage-1 files.
