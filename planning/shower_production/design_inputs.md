# Shower production: design inputs (facts, measurements, options)

Input to `planning/Vpol_shower_production_plan.md` (questions file, decision of 2026-12-11, "One production of all
shower variations"). It gives numbers and options with their trade-offs; it does not choose. Written 2026-12-11 by the
sub-agent production-design.

Every number carries its source:
- **[M]** measured here today, with how;
- **[J]** from the journal (`Vpol_tt_semi_JOURNAL.md`), the code or a log, with where;
- **[E]** estimated, with from what.

Scratch scripts and raw outputs of the measurements: `/uscms_data/d3/srothman/vpolgen/scratch_claude/proddesign/`
(`proto.py` is a Pythia 8.317 particle dumper with origin labels, `fmt.py` measures the formats, `cones.py` the
cone fractions, `condorcpu.py` the CPU of past jobs, `samestream.py` the reproducibility test, `herwig/run.sh` and
`vgcut/run.sh` the vibegraph checks). Inputs: chunk 0 of `TTsemi_tmpl0` (LHE events with the hadronic-W pT cut), with
the nominal CP5 settings of `vpolgen.cc` and `variations/recoilRF1.cmnd` (the CMS recoil default, plan WP3c).

## Contents
- [1. What exists](#1-what-exists)
- [2. Output format options](#2-output-format-options)
- [3. Event weights in one run](#3-event-weights-in-one-run)
- [4. Hard-process source](#4-hard-process-source)
- [5. Sample sizes and cost model](#5-sample-sizes-and-cost-model)
- [6. Risks and open technical questions](#6-risks-and-open-technical-questions)
- [7. Summary of the key numbers](#7-summary-of-the-key-numbers)

## 1. What exists

### 1.1 The chain and what it keeps
- **LHE** [J: `make_lhe.py`]: LO MadGraph5_aMC, 13.6 TeV, `import model sm`, `nn23lo1`, default dynamical scale,
  `use_syst False` (so **no scale or PDF weights in our LHE files**). The template samples `TTsemi_tmpl<k>` are
  the decay chain `p p > t t~, (t > w+ b, w+ > wq wq), (t~ > w- b~, w- > l- vl~)` plus the charge conjugate, with a
  Fortran user cut (`dummy_cuts`) pT(sum of the two W quarks) > 180 GeV; σ = 13.496 pb [J: `_meta.json` of
  `TTsemi_tmpl0_r4_recoilRF1`]. Inclusive decay chain `TTsemi_incl<k>` (no cut); MadSpin-decayed inclusive
  `TTsemi_incl_ms<k>` (`spinmode full`, all four decay lines, so all-hadronic and dileptonic events are generated
  too). LHE is split into chunks of 10 000 events, kept on NFS (146 MB per 400k-event sample [M: `du`]).
- **Shower** [J: `vpolgen.cc`, `vpolntuple.h`]: Pythia 8.317 with the CMS CP5 settings and the CMS common
  settings, eight ISR/FSR μ_R weights (`UncertaintyBands`), optionally a settings file (the model variations in
  `gen/variations/`). Herwig 7.3.0 through HepMC2 ASCII on a FIFO into `vpolhepmc.cc` (default tune, no shower
  weights). Per event the ntuple holds: `weight`, `PSWeight` (the variation weights over the nominal), `Truth_*`
  (W/Z, photons, tops, other hard partons, each with its two first decay products), the leading ≤ 4 AK8 jets
  (pT > 150 GeV, |η| < 3) with soft drop (β 0, z_cut 0.1), the WTA axis and their constituents
  (pt, η, φ, E, charge, pdgId, in-soft-drop flag, exclusive-kT 2- and 3-subjet labels), **every visible final-state
  particle with |η| < 5** (`Part_*`: pt, η, φ, E, charge, pdgId, prompt-lepton flag), the weakly decaying B hadrons
  and AK4 jets (pT > 20 GeV, |η| < 4.7, prompt lepton removed). Neutrinos are not stored.
- **The ntuple is not kept** [J: `submit_templates.py`]: on the worker `slim_records.py` turns it into per-jet
  records (kinds `jets`, `variants`, `wide`, `top3`, `pairs`, `ak4`, `tt`, `lhe`), and only these come back. This
  is why every new observable needed a re-shower. The ntuple already contains everything of option (i) below except
  neutrinos, the production vertex and an origin label: keeping it would have cost 9.6 kB per event
  [M: `branchsizes.py` on 1000 events of `vpolgen`, ROOT TTree, ZLIB level 1], 80% of it `Part_*` (7.7 kB).

### 1.2 Hard-process truth, LHE event identity and weights
- Hard-process truth is read from the LHE file itself (`lheTruth.py`: W, tops, the W fermions, incoming partons,
  α_s, weight, and for vibegraph the `rw_<id>` ratios) [J]. The shower-level `Truth_*` of Pythia is after recoil.
- **LHE event identity.** The productions of the LHE chain (t1*, h40*, s56*, qq*) carry the LHE id on both sides:
  `lheId` = 100000 × `lheChunk` + index in the shower records, `lheChunk` and `lheEvent` (the `#lheid` line) in the
  LHE records; `lheTruth.match` joins them by id and checks that the two W masses agree within 10⁻⁴ GeV. The template
  sets (`TTsemi_*`) carry no id: `event` is the index within a job's group plus `OFFSET = 10⁷ × group`, the LHE
  records carry `lheIndex` over the concatenated chunks, and `lheTruth.matchOrdered` pairs them in the order the
  shower wrote them, by the two W masses, which shower recoil does not change. `lheTruth.join` takes the one that
  applies; both pair every shower event or refuse [J: 2026-12-15, `pilot_shower.md` "Hard-process join by id"]. With
  `DecayFilter` (the MadSpin-decayed samples, `FILTER`) vetoed events are LHE rows without a shower row, which both
  joins pass over.
- Seeds depend only on the chunk (`seed0 + chunk + 1`, seed0 from a CRC of the production name; `--seeds-of`
  reuses them). A re-shower with the same seeds and settings reproduces the existing records bit for bit (2000
  events of chunk 0, maximum difference 0) [J: 2026-12-10].
- The ISR/FSR weights are stored per event in `PSWeight` with names in `_meta.json` (16 names for 8 variations:
  each variation appears once by its keyword and once by its group name) [M: meta of `TTsemi_tmpl0_r4_recoilRF1`].

### 1.3 Selection at generation
- `tmpl` LHE: pT(qq̄′) > 180 GeV of the hadronic W at the hard process [J]. The cut cannot be put on a decay-chain
  resonance in the run card, hence the Fortran cut.
- Shower level: none (all events of the LHE file are showered; jets above 150 GeV kept in the ntuple, records keep the
  two leading AK8 jets above 200 GeV, `vpolio.PT_MIN`) [J]. On `TTsemi_tmpl0_r4_recoilRF1` 73.8% of the events have
  an AK8 jet above 200 GeV (295 079 of 400 000) and 66.2% a jet matched to the hadronic W; 241 281 matched W jets with
  200 < pT < 450 GeV, 170 007 of them contained [M: its `_jets` record].

### 1.4 CPU per event (measured)
Condor numbers: median `Run Remote Usage` (user + system) of the finished jobs in `condor.log`, divided by the LHE
events of the job [M: `condorcpu.py` over `vpolgen/condor/templates_*`]. They include `slim_records.py` (Python
records, roughly half of the nominal job). Local numbers: login node, single core.

| Setting | ms per LHE event | memory (job peak) | Source |
|---|---|---|---|
| Pythia CP5, 8 weights, `vpolgen` alone (shower, FastJet, ROOT writing) | 22 | 0.33 GB | [M] local, 1000 events, `/usr/bin/time` |
| Pythia CP5, no weights / 8 weights / 44 groups (89 weights), shower only | 12.9 / 19.9 / 20.0 | | [M] local, `proto.py time*`, 400 events |
| Pythia CP5, 44 groups with oversampling 10/10, `pTmin2Fac` 20/20, `nFlavQ` 4 | 42 | | [M] local, 400 events |
| the same with `UncertaintyBands:MPIshowers = on` (CMS-like) | 245 | | [M] local, 400 events |
| Pythia nominal (option 0) / recoilRF1 / reseed, condor with records | 49 / 51 / 68 | 2.5 GB | [M] condor, 8 jobs each |
| CP5 up / down / CR off / noMEC / global recoil | 45 / 43 / 45 / 49 / 64 | 2.4–3.8 GB | [M] condor |
| CP5-CR1 / CP5-CR2 | 86 / 76 | 2.7 GB | [M] condor |
| MPI off / stage FSR / stage Had / stage LO | 9.6 / 1.7 / 3.3 / 0.5 | | [M] condor |
| Vincia (`vincia1`, 1 chunk per job) | 335 | 0.6 GB | [M] condor, 40 jobs |
| Herwig 7 default / general / maximum / dipole (incl. HepMC2 ASCII FIFO) | 289 / 402 / 425 / 603 | 0.55 GB | [M] condor, 30–40 jobs |
| Herwig 7 default on vibegraph LHE, local, incl. init and HepMC writing | 306 | | [M] local, 200 events |
| Pair records only (`--kinds pairs`), Pythia / Herwig / Vincia | 65 / 318 / 372 | 2.0 / 1.2 / 1.4 GB | [M] condor |

Reading: the Pythia shower itself is 13–20 ms per event; the records step costs as much again in Python. Herwig and
Vincia are 12–30 times the Pythia shower. The CMS weight settings (MPI-shower variations, oversampling 10) cost 12
times the shower; oversampling 10 alone 2.1 times. Worker nodes differ: the reseed sample (the nominal setting with
other seeds) took 68 against 49 ms, so condor numbers carry about ±30%.

### 1.5 Sizes of the existing records
Per 400k-event `tmpl` sample, on EOS `/store/user/srothman/vpolrecords` [M: `xrdfs ls -l`]:

| Kind | `tmpl0_r4` | `tmpl0_r4_recoilRF1` | `tmpl0_r4_Herwig` | bytes per LHE event (recoilRF1) |
|---|---|---|---|---|
| `jets` | 140 MB | 141 MB | 122 MB | 353 |
| `variants` | 124 | 165 | 155 | 412 |
| `wide` | 152 | 152 | 143 | 380 |
| `top3` | 60 | 60 | 56 | 150 |
| `pairs` | 345 | 346 | 323 | 865 (842 per jet row) |
| `tt` | 126 | 126 | 103 | 315 |
| `lhe` | 74 | 74 | 74 | 185 |
| `ak4` | 41 | 41 | 42 | 103 |
| total | 1.06 GB | 1.10 GB | 1.02 GB | 2.76 kB |

The inclusive `TTsemi_incl0_r4` is 333 MB (no `pairs`). All records: 169 GB in the user area, 14 GB in the group area
(`TTsemi_vg_lhe.npz`, the vibegraph sample with its 86 weight ratios, is 342 MB for 940k events, 364 bytes per event).

## 2. Output format options

### 2.1 What an event contains (Pythia CP5, `tmpl` LHE) [M: `proto.py`, 300 events]
- 556 final-state particles per event, all η, neutrinos included (478 visible with |η| < 5, of which 218 charged
  [M: `vpolgen` ntuple, 1000 events]). Composition: photons 47%, π± 37%, K± 5%, K⁰_L 2.5%, K⁰_S 2.5%, p 2%, n 2%
  (K⁰_S and Λ are stable at `ParticleDecays:tau0Max = 10` mm).
- Visible particles above pT 0.1 / 0.3 / 0.5 / 1 GeV: 411 / 287 / 208 / 117 per event; within |η| < 2.5: 299.
- 164 partons per event immediately before hadronisation (status −71 to −79, the copies collected into colour
  singlets).
- 4.4% of the final-state particles come from a B-hadron decay; 20% have a production vertex displaced by more than
  1 µm, 5.7% by more than 0.1 mm.

### 2.2 Cone selections [M: `cones.py`, 300 events; cone axes = the last copies of the hard-process W, t, b]
Share of the 556 particles kept (all leptons and neutrinos always kept):

| Cone | share | particles per event | of them pT > 0.5 GeV |
|---|---|---|---|
| hadronic W, R < 0.8 | 10.0% | 56 | 40 |
| hadronic W, R < 1.2 | 14.4% | 80 | 51 |
| hadronic W, R < 1.6 | 19.8% | 110 | 65 |
| hadronic top, R < 1.6 | 20.1% | 112 | 66 |
| hadronic W ∪ t ∪ b, R < 1.6 | 28.6% | 159 | 87 |
| hadronic W ∪ t ∪ b, R < 1.2 | 21.4% | 119 | 71 |
| all six (W, t, b of both sides), R < 1.6 | 42.4% | 236 | 124 |
| all six, R < 1.2 | 32.9% | 183 | 104 |

The six-object cone of the task's option (ii) keeps 42% of the particles, so it saves only a factor 2.4 over the
full event.

### 2.3 Fields per particle
| Field | needed for | type | note |
|---|---|---|---|
| px, py, pz | every energy-flow, correlator, jet, declustering, soft-drop observable | float32 | E from the pdgId mass: every stable final-state particle has its table mass (store E only if the record could hold off-shell objects) |
| pdgId | charge (charge flow, track-only), species (detector emulation: photons, neutral hadrons, K⁰_L), masses | int32 (int16 cannot hold nuclei; 2-byte packing needs a lookup table) | compresses to ~0.6 B per particle [M] |
| origin label | separating W-decay, b, top radiation, ISR, MPI, remnant | uint8 bit mask | see 2.6 for what is well defined |
| from-B / from-C / from-τ decay | b tagging, displaced tracks, lepton isolation | 3 bits, in the same byte | |
| production vertex (x, y, z) | track impact parameters, secondary vertices, K⁰_S/Λ handling in a fast simulation | float32 ×3 (or one float16 transverse displacement) | 80% of the particles are at the origin, so it compresses well [M: 1.2 kB per event for xyz in set C] |
| string (colour-singlet) index, and index range of its partons | re-hadronisation studies, "which hadrons belong to the W string" | int16 | cheap; preserves what Pythia knows instead of a fixed label |
| truth links | parton-to-hadron association | | not well defined beyond the string (2.6); MiniAOD-like detector emulation needs none |

### 2.4 Measured bytes per event [M: `fmt.py`, the 300 events above]
TTree written by uproot (`mktree`), RNTuple by uproot 5.7.7 (`mkrntuple`), Parquet by awkward 2.14 / pyarrow 26;
all in the dev environment. Columns are jagged per event.

| Set | TTree zlib-1 | TTree zstd-5 | TTree lzma-6 | TTree lz4-4 | Parquet zstd-5 | RNTuple zstd-5 |
|---|---|---|---|---|---|---|
| A: px, py, pz float32 + pdgId, all 556 particles | 8 638 | 7 827 | 6 533 | 10 770 | 7 826 | 7 821 |
| B: A + E | 11 308 | 10 248 | 8 550 | 14 038 | 10 274 | 10 263 |
| C: A + origin (u8) + fromB (u8) + vertex xyz float32 | 12 382 | 10 994 | 8 946 | 15 890 | 10 867 | 10 842 |
| D: quantised (pt float16, η and φ int16 as in MiniAOD packed candidates, pdgId, origin) | 4 008 | 3 739 | 3 567 | 4 630 | 4 409 | 3 612 |
| E: C in the six-object cone R < 1.6 | 5 555 | 4 990 | 4 115 | 7 132 | 4 854 | 4 819 |
| P: the 164 pre-hadronisation partons, float32 + pdgId + colours + origin | 3 967 | 3 498 | 2 763 | 5 073 | 3 382 | 3 346 |
| W: 9 weights float32 | 131 | 127 | 112 | 153 | 55 | 58 |

- Per particle: 14 B (A, zstd), 19.5 B (C), 6.5 B (D).
- Event-level objects are small: AK8 jets 107 B, AK4 jets 129 B, hard-process truth 219 B, B hadrons 47 B per event
  [M: branch sizes of the `vpolgen` ntuple]; the LHE truth record 185 B [M: EOS]; MET and HT a few bytes.
- Weights: random-looking float32 compress to 3–4 B each; 89 shower weights ≈ 0.3 kB, 86 EFT ratios ≈ 0.3 kB
  [E: from W and from the vibegraph record, 364 B per event with its kinematics]. float16 ratios would halve it.
- **Read speed**: set C as RNTuple zstd-5 read by uproot, all columns: 11 400 events per second, 124 MB/s of
  compressed data, single thread [M: dev environment, 5 repetitions of the 300-event file, from the page cache].
  An 11 kB event at this rate means about 100 µs per event, below the 13–20 ms of the shower.
- HepMC: Herwig's full HepMC2 ASCII record is 233 kB per event (1190 particles and 656 vertices per event, 455 in the
  final state), 87 kB gzip, 90 kB zstd-3, 72 kB zstd-19 [M: 200 events of vibegraph LHE showered locally]: 8–20 times
  the particle tables, and a ROOT/awkward reader would still have to be written for it.

### 2.5 The three options of the task, per event
[E: sum of the measured parts above; zstd-5, ROOT/RNTuple; "event-level" = AK4, AK8, MET/HT, truth, LHE record,
89 weights, about 0.9 kB]

| Option | particle part | + event-level | total | share of option (i) |
|---|---|---|---|---|
| (i) all final-state particles, float32, origin, vertex (C) | 10.9 kB | 0.9 | 11.8 kB | 1 |
| (i′) the same quantised (D) | 3.6 | 0.9 | 4.5 | 0.38 |
| (ii) six-object cone R < 1.6 + leptons + event-level (E) | 4.9 | 0.9 | 5.8 | 0.49 |
| (ii′) hadronic-side cone (W ∪ t ∪ b, R < 1.6) + leptons | 3.3 [E: E × 28.6/42.4] | 0.9 | 4.2 | 0.36 |
| (iii) (ii) + full events (C) for 10% of the events | 4.9 + 1.2 | 0.9 | 7.0 | 0.59 |
| any of them + the pre-hadronisation partons (P) | +3.4 | | | |

An event filter at generation (keep the particles only of events with an AK8 jet above 200 GeV, 73.8% of the `tmpl`
events) multiplies every row by 0.74; the hard-process record of every event is kept anyway (185 B). 

### 2.6 Precision
- float32 (relative 6·10⁻⁸) is exact for every purpose here, including momentum-conservation checks and the
  two-parton (stage) studies.
- Quantised (MiniAOD packing): pt relative 4.9·10⁻⁴ (float16, 10-bit mantissa), η step 1.8·10⁻⁴ (×32767/6), φ step
  9.6·10⁻⁵. Enough for any detector emulation and for correlators at angles above about 10⁻³; not for checks at the
  10⁻⁵ level (collinear-safety tests of a new estimator, exact W reconstruction from its two partons). It saves a
  factor 2.6 [M]. Inference: keep float32 for the event content; quantise only if storage forces it.

### 2.7 Container and readers
- RNTuple (zstd) and TTree (zstd) are the same size here; Parquet is within 1% except for the quantised set (+20%).
  lzma saves another 18% at a higher read cost (not measured).
- Who can read: uproot 5.7.7 (dev) reads and writes RNTuple, and assigning a dict of arrays to a file key creates an
  RNTuple there (a TTree needs `mktree`) [M]; the LCG_109 view has ROOT 6.38 and uproot 5.6.0 (its writer not
  tested); LCG_109's pyarrow has **no zstd codec** ("Support for codec 'zstd' not built"
  [M]), so Parquet written on an LCG worker would have to use snappy or gzip. The coffea container (the environment of
  every analysis condor job) was not tested here; it carries uproot and awkward (it reads the present npz/ROOT
  records). Writing from the C++ generator programs: ROOT TTree or RNTuple through ROOT 6.38 in LCG_109 directly.
- The npz records of today are whole-array files: a column cannot be read in part; TTree/RNTuple/Parquet can be read
  by column and by entry range, which the 4M- to 100M-event scale needs.

### 2.8 Intermediate stages and origin labels
- **One Pythia run gives**: the hard process (LHE and `pythia.process`), the partons after ISR, FSR, MPI and colour
  reconnection immediately before hadronisation (164 per event, 3.4 kB [M]), and the hadrons. Storing the partons
  with their colour tags makes a later re-hadronisation of the same parton state possible in principle
  (`Pythia::forceHadronLevel` on a user-filled event; not tested here).
- **Not in one run**: "before MPI" and "no ISR" are not sub-sets of the same event (MPI and ISR are interleaved and
  colour reconnection mixes their strings), so the existing stage samples (`stageLO`, `stageFSR`, `stageHad`,
  `MPIoff`) stay separate showers. They are cheap: 0.5 to 10 ms per event [M: condor].
- **Adding weights does not change the events**: with the same seed, 8 variation groups against 44 groups, and
  against 8 groups plus eight hadronisation (`VariationFrag`) groups, give identical final states in 100 of 100
  events; switching the variations off or on, or `MPIshowers = on`, changes every event [M: `samestream.py`]. So a
  production that only adds weights to an existing setting reproduces the existing records row by row.
- **Herwig** writes the whole history to HepMC (1190 entries per event [M]), so partons before cluster hadronisation
  are available from the same run, with Herwig's status conventions (another labeller).
- **Origin labels** [M: `proto.py`, a walk up `mother1` to the first hard-process, MPI (status 31–39), ISR (43, or a
  beam) or remnant (63) ancestor]. For the 164 partons the label is unique: W decay 5.8%, b of a top 4.7%, top
  radiation 0.7%, ISR 45.5%, MPI 37.7%, remnant 5.7%. For hadrons it is not: a primary hadron's mothers are all
  partons of its string, and the OR of their labels gives the W bit to 6.1% of the final-state particles, but ISR to
  75% and MPI to 73%; only 19% carry a single bit. A per-hadron "from W" label is therefore a definition, not a
  record fact. What can be stored without choosing: the parton labels, and for each hadron its string index (and
  whether it comes from a decay, of a B or C hadron, or of a τ). The labeller cost 6.8 ms per event in Python
  (negligible in C++ [E]).

## 3. Event weights in one run
- **Now** [J: `vpolgen.cc`]: 8 weights (ISR and FSR μ_R × 0.5, 2, 1/√2, √2), default controls (oversampling 3/2,
  `pTmin2Fac` 4/4, `MPIshowers` off), stored as ratios to the nominal. Herwig: none.
- **Cost of more weights**: with the default controls, 44 groups cost the same CPU as 8 (20.0 against 19.9 ms per
  event; 89 against 17 weights stored, since each group and each single keyword is a weight) [M]. Storage about 3.6 B
  per float32 weight after compression [M: set W; and the vibegraph record], so 89 weights are 0.3 kB per event,
  3% of option (i).
- **Statistical value of the weights** [M: `PSWeight` of `TTsemi_tmpl0_r4_recoilRF1`, the 295 079 events with an
  AK8 jet above 200 GeV; N_eff/N = (Σw)²/(N Σw²)]:

  | weight | mean | rms | max | N_eff/N |
  |---|---|---|---|---|
  | FSR μ_R × 0.5 | 1.049 | 24.9 | 13 242 | 0.002 |
  | FSR × 2 | 0.996 | 1.12 | 36.6 | 0.44 |
  | FSR × 1/√2 | 1.004 | 1.70 | 379 | 0.26 |
  | FSR × √2 | 0.998 | 0.60 | 10.5 | 0.73 |
  | ISR × 0.5 / × 2 | 1.004 / 0.997 | 0.28 / 0.20 | 3.3 / 11.1 | 0.93 / 0.96 |
  | ISR × 1/√2 / × √2 | | 0.12 / 0.10 | | 0.99 / 0.99 |

  The FSR × 0.5 weight is unusable as a variation with the default controls (one event carries most of the sum);
  this is the measured reason behind the large MC error of the FSR × ½ shift of the note (± 0.025 against ± 0.005
  for a re-shower, journal 2026-12-07). With oversampling 10/10 and `pTmin2Fac` 20/20 the spread of the FSR × 0.5
  weight drops from rms 2.1 to 0.73 on 400 events (N_eff/N about 0.66), at 2.1 times the shower CPU [M]; with
  `MPIshowers = on` as well (CMS-like), rms 0.78 at 12 times the CPU [M]. A larger `pTmin2Fac` also varies fewer
  branchings (only above √20 × pTmin), so it changes the definition of the variation, not only its noise.
- **Hadronisation weights** (`VariationFrag`, "experimental, use at own risk" in the 8.317 documentation): eight
  groups of ±0.1 in aLund, ±0.1 in bLund, rFactB 1.1/0.75 and σ_pT 0.37/0.30 around CP5 cost no CPU (19.8 ms) but
  gave weight means of 0.08 to 23 (σ_pT 0.30: 0.08; bLund 1.08: mean 23, max 8900) on 400 events [M]. A correct
  reweighting has mean 1, so as configured here they are not usable; whether the cause is a setting (the sibling
  input `pythia_vincia.md`, item on `useOldAExtra`) is open. Hadronisation variations are separate showers until a
  pilot shows otherwise.
- **PDF weights**: ISR PDF variations (`isr:PDF:family`) produced a single weight equal to 1 in our setup [M]; the
  PDF and scale weights of the hard process have to come from the matrix-element generator, and our MadGraph runs
  write none (`use_syst False`). vibegraph can write them (MadGraph systematics format, per its README).
- **Which variations as weights, which as showers** [E: from the N_eff above and the paired-shower MC error of 5]:
  the shift error of a weight variation is about rms(w − 1) × σ_single, that of a paired re-shower about 1.1 ×
  σ_single. ISR weights (rms 0.1–0.3) are 4–11 times better than re-showers; FSR × √2^±1 about equal; FSR × 2^±1
  as weights only with the larger oversampling, otherwise as showers.

## 4. Hard-process source

### 4.1 The routes
| Route | ρ₀₀ and ρ₊₊ of the W in the top frame | per-event cost | status |
|---|---|---|---|
| MadEvent decay chain (`tmpl`, `incl`) | artifact: inclusive ρ₀₀ = 0.6998 ± 0.0005 against LO 0.6973, ρ₊₊ = −0.0017 ± 0.0002 (impossible; LO +0.0004); with the W-pT cut ρ₀₀ = 0.6930 ± 0.0009 on the hadronic side (−0.6%) [J: 2026-12-09]. Not truncation, helicity recycling, b mass or a cut | 3 ms per event with or without the W-pT cut (0.26–0.39 CPU-h per 400k, 8-core jobs using about 1.3 cores) [M: `condor.log` of `vpolgen/condor/lhe`] | 4M `tmpl` and 4M `incl` exist; every round-4 record is on it |
| MadSpin (`incl_ms`, `spinmode full`) | 599k semileptonic events: ρ₊₊ = −0.0006 ± 0.0006 (1.6σ from physical, 2.4σ from the decay chain), ρ₀₀ = 0.6995 ± 0.0012 [J] | 0.36–0.48 CPU-h per 400k generated [M: `condor.log`], of which 37.5% semileptonic [M: 149 769 of 400 000] = about 10 ms per semileptonic event | production to about 6M semileptonic events running today (40 samples defined in `make_lhe.py`, jobs `ms4`, `ms5` running at 09:26) |
| vibegraph decay chain (SMEFTsim `topU3l_MwScheme`, SM point) | 940k events: ρ₀₀ 0.6967 ± 0.0014 (W⁺) and 0.6991 ± 0.0014 (W⁻) against LO at the event masses 0.6980 (−0.9σ, +0.8σ); Δ within 0.4σ; right-handed fraction +0.0004 ± 0.0008 [J: 2026-12-10] | 54 ms per event without weights [M: 5000 events, 272 s]; 350 ms with 86 exact EFT hypotheses [J: condor] | 940k events with weights exist, LHE not kept |
| Powheg hvq + Pythia (CMS nominal), bb4l | not evaluated here | | remark below |

My reading of the journal numbers (inference): vibegraph's inclusive ρ₀₀, averaged over the charges, is
−0.0001 ± 0.0010 from LO, 2.4σ from the MadEvent offset (+0.0025 ± 0.0005); its ρ₊₊ is 2.9σ from MadEvent's. So both
non-MadEvent routes lean physical at 2–3σ; neither proves it at the 0.0003 level of the physical ρ₊₊. The 6M MadSpin
sample is the test the user approved.

### 4.2 vibegraph: the questions of the task
- **Standard LHE that the showers read?** Yes. LHEF 3.0 with the decay-chain resonances in the record (t, t̄, W⁺,
  W⁻ with status 2 and mother pointers), colour flow (ICOLUP tags 501–504), helicities ±1 for the external legs and 9
  for the resonances, SCALUP, AQEDUP, AQCDUP per event; IDWTUP = −4 [M: `vg/pilot/ev_exact.lhe`]. Its README states
  colour-flow and helicity selection "following MadEvent's rules" and decay-chain resonance records "as MadEvent writes
  them"; its own read-back gate runs Pythia 8.312 on a tt̄ decay-chain sample. Measured today: Pythia 8.317 with our
  CP5 settings showered 1000 of 1000 vibegraph SM events (`vpolgen`, 0 failures; 12 "xPDF = 0" ISR errors, which
  Pythia recovers, none in the MadGraph chunk) and Herwig 7.3.0 200 of 200 [M]. Herwig warns that IDWTUP = −4 is not
  supported and reports σ = 375 pb, twice the file's 187.6 pb [M] (inference: it adds the two `<init>` processes,
  each listed with XMAXUP = σ); our Herwig path takes σ
  from outside (`vpolhepmc` argument), so the events are usable and the normalisation must not be read from Herwig.
  The resonance shower and its recoil (`recoilStrategyRF`) need the t and W in the record: they are there.
- **Generation cuts of the `tmpl` samples?** No user code: vibegraph compiles only MadGraph's run-card cuts. The
  Fortran cut on pT(qq̄′) has no run-card equivalent, but `htjmin` (scalar sum of the jet-class legs; with
  `maxjetflavor = 4` exactly the two W quarks, the b quarks excluded) is a superset: HT_qq ≥ pT(qq̄′). On the MadSpin
  inclusive events [M: `fractions.py`, 149 769 events]: pT(W_had) > 180 / 200 / 300 / 450 GeV in 7.30% / 5.02% /
  0.88% / 0.10% of the semileptonic events; HT_qq > 180 GeV in 8.88%, and every event with pT(W_had) > 200 GeV has
  HT_qq > 180 (fraction 1.00000); 82% of the HT_qq > 180 events have pT(W) > 180. So `htjmin = 180` loses nothing of
  the selected region and wastes 18% [M]. vibegraph accepted the card: σ = 17.10 ± 0.05 pb (integration stopped by
  hand at 0.33%, about 8 CPU-minutes), 9.1% of its inclusive 187.6 pb, consistent with the 8.9% above
  [M: `vgcut/integrate.log`]. 500 SM events generated from that grid: 116 s CPU (233 ms per event, 0.36 GB), which
  includes a 120k-point scan of the weight maxima that a converged grid stores (about 40 s at the 0.34 ms per point
  of the integration [E]); 83.2% of the events have pT(W_had) > 180 GeV and 56.4% above 200 GeV; 5 of the 500
  records are repeats (1.0%); the sample σ agrees with the integration (pull +0.09) [M: `vgcut/gen1/`, `wptcut.py`].
  Caveat: below pT(W) = 180 GeV the HT cut depends on the decay angle, so events with pT(W) < 180 GeV in such a sample
  are biased in the decay angle and must be excluded at truth level (as the `tmpl` samples already exclude them).
- **Cost per event that passes**: MadGraph `tmpl`: 3 ms per event, all events pass (the Fortran cut). vibegraph
  inclusive: 54 ms per event, 7.3% pass, so 0.74 s per passing event without weights and 4.8 s with the 86 EFT
  hypotheses (0.35 s per event) [E: from the measurements above]. With `htjmin = 180`: 0.28 s per passing event
  measured with the scan, about 0.18 s without it, and about 0.5 s with the 86 hypotheses (adding their measured
  0.3 s per event) [M and E: above]. So the cut gains a factor 4 (no weights) to 10 (weights); per passing event
  vibegraph then costs 9–25 times the Pythia shower and 60–170 times MadGraph.
- **Bytes of the EFT weights**: 86 ratios as float32 in `lheTruth.py` records: 364 B per event including the
  kinematics, about 3.5 B per ratio [M: `TTsemi_vg_lhe.npz`, 342 MB for 940k events]. In the LHE file, 28 hypotheses
  added 1.2 kB per event uncompressed (2.96 kB against 1.8 kB) and gzip brings the 28-hypothesis file to 0.53 kB per
  event [M: pilot files]. The per-event polynomial needs as many numbers as the hypotheses that fix it (86).
- **Are the EFT weights valid after the shower?** Yes, if the shower and hadronisation of an event do not depend on
  the coefficients beyond the hard-process kinematics. What must hold (my reasoning, not tested): (a) the colour
  flow, sampled from the SM |JAMP|², is not reweighted (C_tG and the colour-octet four-quark operators change the
  flow probabilities; the shower then starts from the SM flow choice); (b) the helicities are SM-sampled and the ratio
  is helicity-summed (`change helicity False`), which is consistent only because neither Pythia nor Herwig uses the
  LHE helicities of quarks (τ decays aside); (c) the top width is fixed at its SM value; (d) Pythia's matrix-element
  correction of t → bWg uses the SM vertex, so C_tW effects on the first emission in the decay are absent;
  (e) SCALUP is the SM one. Each is an effect of relative order α_s or Γ_t/m_t on the operator effect, but none is
  in the weight.
- **Same order and parameters as the CMS samples?** No. vibegraph is LO only (NLO is "future scope" in its README).
  The production sample uses NNPDF23_lo_as_0130_qed (LHAPDF 247000, the set of MadGraph's `nn23lo1`), m_t = 172.5,
  m_W = 80.399, Γ_t = 1.32, m_b = 4.18, the MadGraph default dynamical scale, the m_W input scheme of SMEFTsim, and
  electroweak tt̄ production included (the production line must not carry `QCD=2 QED=0`, or C_tG and the four-quark
  operators do not enter) [J: `vg_cards.py`, journal 2026-12-09]. Our MadGraph samples are QCD-only LO with `nn23lo1`
  and the sm model (m_b = 4.7 in MadGraph's default restriction [E: not checked here]). CMS's nominal tt̄ is NLO
  (Powheg hvq) with NNPDF3.1 NNLO and m_t = 172.5 [E: standard CMS practice; not checked in McM here]. So neither
  LO route matches CMS; within LO, vibegraph and our MadGraph samples differ in the electroweak production, m_b and
  the input scheme (σ 187.6 against 184.5 pb, "not a like-for-like comparison" [J]).
- **Maturity**: vibegraph 0.4.0 (LHE `<generator>` tag), commit 762c7ed of 2026-12-09 (shallow clone; author
  Nicholas Smith, GitHub `nsmith-/vibegraph`), Rust, "most of it written by a human steering a model" (its
  `AI_POLICY.md`). Tests we ran or results we have: its amplitude tests against the MadGraph 3.7.1 references pass
  (`standalone_jamps` 95/95, `amplitude_oracle` 51/51); our MadGraph 3 standalone comparison of all 86 hypotheses on
  100 events agrees to 4·10⁻⁸ except a top-width convention in gg events (10⁻³, reproduced by MadGraph with Γ_t →
  0); published Wtb and tt̄ formulas reproduced for C_tW, C_tG and seven octet operators; SM ρ₀₀ against LO within
  0.9σ; CP-odd linear null test χ² 93.5 for 64 (p ≈ 0.01, not clean) [J: 2026-12-09, 12-10]. Known issues: about
  0.3–0.5% of the records are repeats of an event (overweights written ⌊w⌋ + Bernoulli times; 25 of 5000 [M]), which
  correlates events; `-o *.lhe.gz` writes an uncompressed file (README); it cannot reweight an existing LHE file, so
  the EFT weights exist only on its own events.
- **Answer to "generate all samples with vibegraph and store the EFT weights at the same time?"** (the trade-off,
  not a recommendation): it gives one sample for the shower variations and the EFT study, and a third generation
  route without the MadEvent artifact (2–3σ indication). Against it: with `htjmin = 180` it is about 60 times slower
  than MadEvent per passing event before weights and about 170 times with the 86 hypotheses (0.18 and 0.5 s against
  3 ms; at 23M events 1 150 and 3 200 CPU-hours, comparable to one Herwig variation); it has no Fortran-style cut
  (only `htjmin`, 17% of its events below the W-pT threshold); it is LO with
  electroweak production that the MadGraph templates lack; the Herwig normalisation must be supplied; and its
  maturity rests on our own checks. The EFT weights cost 0.3 kB per event, 3% of option (i), so storage is not the
  argument either way; CPU is.

### 4.3 NLO, as a remark
CMS's nominal tt̄ is Powheg hvq with the decays in the LHE (spin correlations at LO in the decay) and Pythia CP5,
hdamp = 1.379 m_t [E: CMS practice, not checked here]. An NLO nominal would carry the NLO production model (top
pT, extra jet) but the decay angle at LO, and Powheg's own decay treatment would be another route to validate against
the artifact. A full off-shell NLO WbWb generator (bb4l) exists for the dileptonic channel; whether a semileptonic
version is available was not checked. Either would be a new production route (own pilot, own validation) and
cannot carry vibegraph's EFT weights.

## 5. Sample sizes and cost model

### 5.1 Inputs
- MC uncertainty of a model-variation shift of ρ₀₀, one-point estimators, paired by LHE event (`records.shiftWithError`,
  Poisson bootstrap per LHE event): 0.004 at 4M generated events [task, from the note]; 0.011–0.014 for the Pythia
  variations and the reseed, 0.017–0.019 for Herwig and Vincia, 0.011–0.024 for the pair-correlator sets at 400k
  [J: 2026-12-10]. 0.012 × √(0.4/4) = 0.0038 agrees with 0.004.
- Statistical precision of ρ₀₀ per 100 fb⁻¹: 0.0060 for the nominal one-point set (pairBenchmark), 0.006–0.009
  overall [J].
- **What pairing gains** [E]: 400k `tmpl` events are 29.6 fb⁻¹ (σ = 13.5 pb), so the single-sample MC error of ρ₀₀
  is about 0.0060 × √(100/29.6) = 0.011. An unpaired shift would have √2 × 0.011 = 0.016; the paired one is 0.012
  (1.1 × 0.011). Pairing removes the hard-process part (correlation about 0.4) and saves a factor 1.7–2 in events;
  the shower and hadronisation noise, which pairing cannot remove, dominate.
- **Pairing across shower programs**: valid, the hard process is the same event; the bootstrap counts an LHE event
  once in both samples. It already gives Herwig's 0.019 at 400k (larger than Pythia's 0.012 because the Herwig
  response differs and fewer jets are selected: 66 908 against 79 007 [J]).
- Weight variations (ISR) are paired at the level of the weight spread (section 3) and need far fewer events.

### 5.2 Events per variation to resolve a ρ₀₀ shift at 3σ (σ_shift = δ/3, scaling 1/√N) [E]
| Case | σ_shift reference | δ = 0.005 (σ 0.0017) | δ = 0.002 (σ 0.00067) |
|---|---|---|---|
| Pythia variation, paired | 0.004 at 4M | 23M | 144M |
| Herwig or Vincia, paired | 0.019 at 400k | 52M | 325M |
| pair-correlator sets, paired (worst) | 0.024 at 400k | 83M | 520M |
| Pythia variation, unpaired (independent LHE) | ×1.42 in σ | 46M | 290M |
| ISR weight variation (rms(w−1) 0.1–0.3) | 0.1–0.3 × σ_single (0.011 at 400k) | 0.2–1.6M | 1.1–10M |

The nominal sample must be as large as the largest paired variation (its shower noise enters every paired shift).

### 5.3 CPU and storage per variation
CPU: shower only, plus writing the particles [E: 25 ms per event for Pythia, from the 22 ms of `vpolgen`, which already
clusters jets and writes 9.6 kB per event; Herwig and Vincia from the condor medians, which include today's records].
Storage at 11.8 / 5.8 / 4.2 kB per event for options (i), (ii), (ii′), section 2.5.

| Setting | ms per event | CPU-h at 4M | at 23M | at 144M |
|---|---|---|---|---|
| Pythia CP5 (most variations) | 25 | 28 | 160 | 1 000 |
| Pythia with oversampling 10 (better FSR weights) | 50 | 56 | 320 | 2 000 |
| Pythia CMS-like weights (`MPIshowers` on) | 250 | 280 | 1 600 | 10 000 |
| Pythia CR1 / CR2 | 45–60 | 50–70 | 290–380 | 1 800–2 400 |
| Vincia | 335 | 370 | 2 100 | 13 400 |
| Herwig (each tune) | 290–600 | 320–670 | 1 850–3 800 | 11 600–24 000 |
| MadGraph `tmpl` LHE | 3 | 3 | 19 | 120 |
| vibegraph LHE, inclusive, no weights / 86 weights, per passing event | 740 / 4 800 | 820 / 5 300 | 4 700 / 31 000 | |
| vibegraph LHE, `htjmin = 180`, no weights / 86 weights, per passing event | 180 / 500 | 200 / 560 | 1 150 / 3 200 | 7 200 / 20 000 |

| Storage per variation | at 4M | at 23M | at 144M |
|---|---|---|---|
| (i) full events, float32 | 47 GB | 270 GB | 1.7 TB |
| (i′) full events, quantised | 18 GB | 104 GB | 650 GB |
| (ii) six-object cone | 23 GB | 133 GB | 840 GB |
| (ii′) hadronic-side cone | 17 GB | 97 GB | 600 GB |
| today's records (2.76 kB) | 11 GB | 63 GB | 400 GB |

Example [E]: a nominal and 20 variations at 23M events in option (ii) is about 2.8 TB and, if 3 of the 20 are Herwig
and one Vincia, about 2 700–4 800 (17 Pythia samples) + 2 100 (Vincia) + 5 500–11 400 (Herwig) ≈ 10 000–18 000
CPU-hours. The same at 4M (today's scale): 0.5 TB and about 1 800–3 200 CPU-hours.

### 5.4 Quotas now [M: `eosquota`, `eosquota -g lpcpfnano`, `quota`, 2026-12-11 09:25]
- EOS user area: 1.94 of 2.00 TB (96.9%), about 60 GB free; files 15 951 of 500 000.
- Group node `lpcpfnano`: 336.76 of 350 TB (96.2%), about 13 TB free, shared by the whole group.
- NFS `/uscms_data`: 175 GB (soft 200, hard 220); home 1.37 of 3 GB.
- So nothing beyond today's 4M scale fits in the user area; the group area could hold a 23M-scale option-(ii)
  production (about 2.8 TB in the example) but it would take a fifth of what the node has left.

## 6. Risks and open technical questions
- **Job length and memory.** Pythia shower alone: 0.33 GB [M]; today's jobs are 2–3.8 GB because of the Python
  records (the `pairs` kind held at 6 GB until it went file by file) [J]. With particles written in C++ and no records
  on the worker, a job of 50k Pythia events is about 0.35 h and writes about 0.6 GB (option i) [E]; Herwig and Vincia
  need 10k-event jobs for 1 h [M: condor medians].
- **Deterministic hangs and crashes.** CP5-CR1 chunk 26 (5.8 h at full CPU, twice), Herwig dipole chunk 37 (no
  events), Vincia chunks 29 and 36 in the pair-record production (twice) [J]. With fixed seeds a lost or hung chunk
  repeats exactly. A per-event time limit or an event-skip option in the generator program is needed, otherwise a
  sample loses a chunk (2.5%) per hang.
- **Reproducibility.** Seeds per chunk reproduce the events exactly (bit for bit, [J]), and adding weight groups does
  not change the events (section 2.8, [M]). It breaks if any of these changes: the Pythia version, any setting
  (including turning `UncertaintyBands` on or off, or `MPIshowers`), the LHE chunking, the chunk order. A lost file is
  regenerated from (LHE chunk, seed, settings file, code version), all of which must be recorded per file.
- **LHE event identity.** Today the shower-to-LHE join is by the two W masses. A new production should write the LHE
  event number (chunk, index in chunk) into every event; the W-mass join then becomes a check.
- **Validation against the existing records.** With the same seeds and settings (nominal option 1 =
  `_r4_recoilRF1`), the stored particles rerun through `fillJets` and the record code must reproduce `_jets`,
  `_variants`, `_wide`, `_pairs` exactly; that is a complete known-answer test of the new format.
- **Schema versioning.** A version number in the file metadata and per-file provenance (generator versions, settings
  file hash, seed, LHE chunk, code commit); the npz records have none.
- **What would force a rerun anyway** [inference]: a change of the nominal tune or of any setting of the nominal
  (CP5, the recoil option, now settled by WP3c); a change of the hard process (the MadSpin test, an NLO nominal,
  vibegraph for the EFT weights), because every paired variation must share the nominal's LHE events; a generation
  cut tighter than the analysis later needs (W pT > 180 GeV at the hard process: the resolved category needs the
  inclusive sample); dropped particles (a cone or a pT threshold); an observable that needs the shower history beyond
  what is stored (partons, string index); a Pythia bug fix.
- **Hard-process choice before the production.** All paired variations share one LHE sample, so the route (MadEvent,
  MadSpin, vibegraph) has to be fixed first; the MadSpin 6M test is running.
- **MadSpin efficiency.** The present MadSpin samples generate all decays and keep 37.5% (semileptonic e/μ);
  separate runs for (t → ℓ, t̄ → had) and its conjugate would keep 100% [E: decay-card change, not tried]. A top-pT
  generation cut is available to MadSpin (`pt_min_pdg` on the undecayed tops, equal pT at LO): pT(t) > 150 GeV keeps
  27% of the events and 99.95% of those with pT(W_had) > 180 GeV; pT(t) > 200 GeV (the old `TTsemi` sample) loses 9%
  of the pT(W) > 200 GeV events [M: `topcut.py` on `incl_ms0`].
- **Weights that change the events.** `MPIshowers = on` (the CMS setting) changes the event sequence and costs 12
  times the shower; deciding the weight controls is part of the nominal's definition, since it cannot be changed
  later without a rerun.
- **EOS.** The user area cannot take more than about 60 GB; the group node is at 96%. Write one merged file per job
  (inodes) and verify with adler32 (`eos-xrootd` skill).
- **Readers.** LCG_109's pyarrow lacks zstd (Parquet from LCG workers would need another codec); RNTuple writing is
  newer in uproot than TTree writing (5.7.7 here); the coffea container's RNTuple support was not checked.

## 7. Summary of the key numbers
- Option (i) full events, float32: 10.9 kB per event for the particles (19.5 B per particle, 556 per event),
  11.8 kB with event-level content; quantised 4.5 kB. Option (ii) six-object cone R < 1.6: 42% of the particles,
  5.8 kB; hadronic-side cone 4.2 kB; (iii) with 10% full events 7.0 kB. Pre-hadronisation partons +3.4 kB. Today's
  records: 2.76 kB. Herwig HepMC: 72–90 kB compressed.
- CPU per event: Pythia shower 13 ms (no weights), 20 ms (8 or 44 weight groups), 42 ms (oversampling 10), 245 ms
  (CMS-like with MPI-shower weights); Vincia 335 ms; Herwig 290–600 ms; MadGraph LHE 3 ms; MadSpin 10 ms per
  semileptonic event; vibegraph 54 ms (no weights), 350 ms (86 EFT weights).
- Weights: FSR × 0.5 has N_eff/N = 0.002 on 295k events with the default controls; ISR weights 0.93–0.99.
  Hadronisation weights as configured gave means 0.08–23 (unusable). More weight groups do not change the events.
- vibegraph: standard LHE, showered by Pythia (1000/1000) and Herwig (200/200, σ doubled by Herwig); no Fortran cut
  but `htjmin = 180` keeps every pT(W) > 200 GeV event at 8.9% acceptance against 7.3% (83% of its events pass
  pT(W) > 180 [M]); per passing event 0.18 s without weights and about 0.5 s with the 86 hypotheses (inclusive: 0.74
  and 4.8 s); EFT weights 3.5 B per hypothesis; LO with electroweak production, not the CMS order or PDF.
- Events per variation for a ρ₀₀ shift of 0.005 / 0.002 at 3σ: 23M / 144M (Pythia, paired), 52M / 325M (Herwig,
  paired), twice as many unpaired. EOS: 60 GB free in the user area, 13 TB on the group node.
