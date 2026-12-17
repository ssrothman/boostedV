# Answers on the hard process (user review of the shower production plan)

Answers to the hard-process questions of `planning/Vpol_shower_production_plan-human.md` (2026-12-11). Each
section starts with the answer. Then come the evidence and the inferences, each marked as such. Scripts and outputs
are in `/uscms_data/d3/srothman/vpolgen/scratch_claude/answers_hard/` (`q1` … `q6`). Marks used below: [M] measured
here, [D] read in documentation or code, [L] literature (checked), [mem] from memory (not checked), [inf] inference.

## Contents
- [1. MadEvent's importance sampling and the decay-angle artifact](#1-madevents-importance-sampling-and-the-decay-angle-artifact)
- [2. Electroweak tt̄ production in vibegraph](#2-electroweak-tt-production-in-vibegraph)
- [3. Duplicated events](#3-duplicated-events)
- [4. vibegraph and Herwig: the doubled cross section](#4-vibegraph-and-herwig-the-doubled-cross-section)
- [5. EFT effects outside the weights: colour flow, top width, matrix-element corrections](#5-eft-effects-outside-the-weights-colour-flow-top-width-matrix-element-corrections)
- [6. EFT weights on shared LHE events](#6-eft-weights-on-shared-lhe-events)
- [7. EFT at NLO](#7-eft-at-nlo)
- [What was run](#what-was-run)

## 1. MadEvent's importance sampling and the decay-angle artifact

**Answer.**
- Yes, it can be fixed empirically, in two ways. Measured ρ₊₊ (massless b, physical value 0) against −0.0027 ±
  0.0003 with the default (7 runs):
  - a gridpack: −0.0001 ± 0.0004, at the default's CPU;
  - four times more points per refine iteration (patched MadGraph): +0.0002 ± 0.0003 (8 runs), at about twice the
    CPU (6.0 ms against 2.8 ms per event).
- Things that do not fix it: `sde_strategy 2`, −0.0022 ± 0.0004; MadGraph 3.8.1, −0.0025 ± 0.0004.
- Quartering the points per iteration does not make it worse: −0.0016 ± 0.0004. That is 2.1σ less negative than
  the default.
  - So the defect does not scale as 1/(points per iteration). The mechanism is still not identified.
  - The pattern "large enough iterations remove it" is what was measured. Why the default lies outside that regime
    is not known.
- The gridpack in detail.
  - Setup: one gridpack (survey grid frozen), three seeds of 400k events.
  - Result: ρ₊₊ = −0.0001 ± 0.0004, ρ₀₀ − LO = −0.0006 ± 0.0009.
  - Cost: 1000–1400 s per 400k events, the same as the default.
  - This is the route with evidence and no patch. CMS produces with gridpacks anyway.
  - Caveat: the three seeds share one grid, so one grid realisation was tested. A production from gridpacks should
    check ρ₊₊ = 0 (massless b) on its own gridpack. That takes one 400k run, about 20 minutes.
- Who shares the code path:
  - Only MadEvent's survey/refine (`dsample.f`, VEGAS grids, `gen_ximprove`).
  - MadSpin draws the decay kinematics with its own phase-space generator and accepts against the full matrix
    element. It uses MadEvent only for the undecayed tt̄, whose decay angles do not exist yet.
  - vibegraph is a separate Rust code (own VEGAS, multichannel, unbiased combination of iterations).
  - So the defect cannot propagate to either [D]. Each has its own approximation (below).
- What you can rely on:
  - the matrix elements: the standalone and generation code agree, journal;
  - vibegraph's decays, measured within ±0.0008 of LO (right-handed fraction +0.0004 ± 0.0008, 940k events);
  - MadSpin, pending its 6M verdict (599k: −0.0006 ± 0.0006);
  - MadEvent from a gridpack, checked per gridpack, or with the larger iterations; only for the observables tested
    here.

**Evidence.**
- [M] Setup.
  - MadGraph semileptonic tt̄ decay chain (`q1/proc.mg5`), massless b, 400k events per run, 2 cores.
  - ρ₊₊ and ρ₀₀ of both W bosons in the top frame from the unweighted LHE (`q1/wangle.py`).
  - Inverse-variance mean of the runs (`q1/combine.py`). Each run has ±0.0007 on ρ₊₊.
  - "T" are the four default runs of the earlier diagnostic (`scratch_claude/medbg`).

  | configuration | runs | ρ₊₊ | ρ₀₀ − LO | points per refine iteration (mean over 484 jobs) | CPU per run (s) |
  |---|---|---|---|---|---|
  | D: 3.6.4 default | 3 | −0.0031 ± 0.0004 | +0.0030 ± 0.0009 | 2473 | 1103 |
  | T: 3.6.4 default (earlier) | 4 | −0.0024 ± 0.0004 | +0.0017 ± 0.0007 | — | — |
  | P4: points per iteration × 4 | 8 | +0.0002 ± 0.0003 | +0.0004 ± 0.0005 | 9904 | 2382 |
  | P0.25: points per iteration × ¼ | 3 | −0.0016 ± 0.0004 | +0.0032 ± 0.0009 | 633 | 1264 |
  | S2: `sde_strategy 2` | 3 | −0.0022 ± 0.0004 | +0.0018 ± 0.0009 | 2458 | 1055 |
  | V38: MadGraph 3.8.1 (LCG_110_ATLAS_11) | 3 | −0.0025 ± 0.0004 | +0.0020 ± 0.0009 | 2462 | 801 |
  | GP: gridpack, three seeds from one grid | 3 | −0.0001 ± 0.0004 | −0.0006 ± 0.0009 | gridpack refine: one job per channel, 500–4000 points | 1169 (+42 to build) |

  - P configurations: a copy of MadGraph with `gen_ximprove_v4.get_job_for_event` patched (`q1/patch_iterpts.py`).
    Both the per-job points and the `min_event_in_iter`/`max_event_in_iter` clamps are scaled. The number of split
    jobs is unchanged (484).
  - The banners confirm the version and `sde_strategy`.
  - Differences from the default (D and T together, −0.0027 ± 0.0003):
    - P4: +0.0029 ± 0.0004 (8σ); GP: +0.0026 ± 0.0005 (5σ);
    - P0.25: +0.0011 ± 0.0005 (2.1σ); S2: +0.0005 ± 0.0005; V38: +0.0002 ± 0.0005.
  - The 8 P4 runs scatter as their errors say (χ² ≈ 9 for 7 degrees of freedom).
  - Seeds: 9701–9753 (`q1/main.txt`, `q1/p4more.txt`).
- [M] Earlier diagnostic (journal 2026-12-11). The artifact is already in the weighted events before unweighting.
  Forcing four iterations per job does not remove it. Together with the table, the suspect is the grid that the
  kept iteration ran on, not unweighting or channel combination. Inference: more points per iteration give a
  better-adapted grid whose weights fluctuate less.
- [D] MadSpin (`MadSpin/src/driver.f`): each decay configuration is drawn by `generate_momenta_conf` and accepted
  if M_full·J/M_prod > r·maxweight. There is no VEGAS grid.
  - Its own approximation: `maxweight` is estimated from a probe, 1.05 × (mean + nb_sigma · std)
    (`interface_madspin.py`).
  - A decay above it is accepted at unit weight, i.e. truncated. That is a different, testable mechanism.
- [D] vibegraph: the iterations of its VEGAS are averaged with equal weights after a two-iteration warm-up,
  because Lepage's inverse-variance rule is biased at small point counts. The guide quantifies the bias at 1.2% on
  a 5-D Gaussian at 2000 points per iteration (`docs/src/guide/08-vegas.md`). Overweight events are kept as
  copies, not truncated (section 3).
- [D] What differs in the gridpack (`gen_ximprove_gridpack`): channels are not split into jobs
  (`max_request_event = 1e12`), with 1–13 iterations of 500–4000 points. The default splits the 0.4M events over
  484 refine jobs.
  - [inf] The common factor of the two fixes is a better-adapted grid in the iterations that produce the events.
  - Test, not run: the default with channel splitting off. `split_channels` is an internal refine option, set in
    `madevent_interface.py`, so this needs a one-line patch.
- [inf] Neither result identifies the mechanism. They show working settings on this observable. A user of
  MadEvent at the 10⁻³ level on decay angles should check ρ₊₊ = 0 (massless b) on their own configuration.

## 2. Electroweak tt̄ production in vibegraph

**Answer.**
- Electroweak tt̄ production (qq̄ → γ/Z → tt̄ at O(α²)) is 0.069% of the LO rate inclusively and 0.105% for
  p_T(t) > 200 GeV at 13.6 TeV. Its interference with QCD is zero at tree level.
- CMS's Powheg hvq does not contain it. hvq is QCD heavy-quark pair production [mem].
- For the SM measurement, including it is neither a pro nor a con: 0.1% of the rate, below every other LO-vs-NLO
  difference. The real electroweak effect at high p_T is the O(α_s²α) weak correction, which neither route has.
- It is a pro for the EFT weights. The colour-singlet four-quark operators (cQj11, cQj31, ctu1, ctd1, cQu1, cQd1,
  ctj1) interfere only with the γ/Z amplitude. Without it, their linear terms vanish and only the quadratic terms
  remain.

**Evidence.**
- [M] LO cross sections. Source: MadGraph 3.6.4, `sm` model, `nn23lo1`, stable tops, 2 × 6800 GeV
  (`q2/xs.sh`, `q2/xs.out`).

  | orders | inclusive (pb) | p_T(t), p_T(t̄) > 200 GeV (pb) |
  |---|---|---|
  | QCD=2 QED=0 | 567.9 ± 1.6 | 73.98 ± 0.33 |
  | QCD=0 QED=2 (γ/Z) | 0.393 ± 0.001 (0.069%) | 0.0773 ± 0.0005 (0.105%) |
  | QCD=2 QED=2 (all) | 568.3 ± 1.6 | 74.10 ± 0.33 |
  | interference only (QCD^2==2 QED^2==2) | −3×10⁻¹⁶ | −5×10⁻¹⁷ |

  The interference is zero because of colour. The gluon exchange is a colour octet in the s-channel, γ/Z exchange
  is a singlet, and the colour trace of their product vanishes.
- [M] vibegraph keeps the γ/Z diagrams. `vibegraph enumerate` on `u u~ > t t~ NP<=1 SMHLOOP=0 NPprop=0`
  (SMEFTsim topU3l, the production card's syntax) lists 1 SM diagram at `QCD=2` and 2 at `QED=2`
  (`q2/uu_diag/diagrams.json`). The automatic lowest-order rule does not drop the `QED=2` diagrams, because the
  card constrains `NP`. The NP diagrams carry QED orders, which is why the production card must not say
  `QCD=2 QED=0` (journal 2026-12-09).
- [M] Linear interference per unit coefficient (Λ = 1 TeV) in qq̄ events, from vibegraph's exact weights on 2000
  events (`q3/results/rwref.lhe.gz`).
  - Singlet operators: cQj11 +0.0048, ctu1 +0.0108, ctj1 +0.0029, cQu1 +0.0041 (interference with γ/Z only).
  - Octet partners: cQj18 +0.109, ctu8 +0.073, ctj8 +0.086, cQu8 +0.055 (interference with the gluon).
  - The singlet quadratic terms are large: cQj11 +0.105 per unit² in qq̄.
- [inf] The electroweak (weak Sudakov) corrections in the boosted region are negative and grow with p_T (Kühn,
  Scharf, Uwer, arXiv:1305.5773; Czakon et al., arXiv:1705.04105; claim ttbar-ew-corrections-high-pt-negative). Their
  size at p_T ~ 0.5–1 TeV, a few %, is read off Fig. 1 of those papers and is approximate; their text quotes no number
  there. If so, that is 30–100× the tree-level electroweak term (inference).

## 3. Duplicated events

**Answer.**
- The duplicates are a documented feature, not a bug. No report is warranted.
  - vibegraph keeps every event that lands above its channel's maximum, with weight w > 1, so that σ stays
    unbiased.
  - Under the default `--strategy quota` it writes such an event floor(w) + Bernoulli(frac(w)) times, as
    consecutive copies.
  - Each copy after the first is flagged `#vibegraph copy k of m`. The run result reports `duplicate_share`
    [D: `docs/src/cli/overview.md`, "Event weights"].
- Rate. Copies are 0.28% of the records inclusively and 0.57% with `htjmin = 180`.
  - Multiplicities run up to 6.
  - Effective sample size N_eff = (Σm)²/Σm² = 0.993 N inclusively and 0.983 N with the cut.
- Dependence on the weight. Every copy group is an event whose weight in `--strategy buffer` (same grid, same seed,
  same events) is above 1. Its multiplicity is always floor(w) or floor(w) + 1.
  - Overweight events are 0.6% of events (inclusive) and 0.9% (cut).
  - They carry 0.9% and 1.5% of σ.
  - The largest weights are 6.6 and 4.9.
- Dependence on `htjmin`. The cut roughly doubles the rate. The cut grid's maxima leave more weight above them.
  - Copies are least frequent in the bulk (500 < m_tt < 800 GeV): 0.36–0.48% of records in repeated groups.
  - They are more frequent near threshold and in the tail: 0.6–3.4%.
- Effect on statistics: errors computed as if records were independent are too small by √(Σm²/Σm) = 1.004
  (inclusive) and 1.009 (cut). Negligible. A bootstrap should resample copy groups, not records.
- Effect on paired showering: none.
  - Each record is showered once per configuration with its own random numbers. The pairs stay record by record.
  - The copies are no more correlated across the nominal and a variation than any other event.
  - [inf] Splitting a file into chunks can put the copies of one event in two chunks. That is harmless.
- Alternatives:
  - `--strategy buffer` writes the weights instead, with no copies but weighted events.
  - `--max-truncation 0.001` or `--max-scale 2` lowers the copy share at the cost of acceptance (the table in the
    same documentation).

**Evidence.**
- [M] Generation from the production grids, 1 core each.
  - Inclusive grid: `grid_incl.bin.zst`, 30 000 events, seed 5101.
  - `htjmin = 180` grid: `grid_cut.bin.zst`, 8000 events, seed 5201.
  - Each run in `quota` and in `buffer` (`--max-truncation 0.003`, the quota value).
  - Script: `q3/dups.py`, copies found by identical momenta and by the flag (both counts agree).
  - Script: `q3/match.py`, quota copies matched to buffer weights.

  | grid | strategy | records | distinct | copies | multiplicities (events) | N_eff/N | overweight events / σ share | max w |
  |---|---|---|---|---|---|---|---|---|
  | inclusive | quota | 30 000 | 29 916 | 84 (0.28%) | 2: 59, 3: 8, 5: 1, 6: 1 | 0.993 | — | — |
  | inclusive | buffer | 30 000 | 30 000 | 0 | — | — | 0.59% / 0.87% | 6.55 |
  | htjmin 180 | quota | 8001 | 7955 | 46 (0.57%) | 2: 18, 3: 6, 4: 4, 5: 1 | 0.983 | — | — |
  | htjmin 180 | buffer | 8000 | 8000 | 0 | — | — | 0.91% / 1.50% | 4.94 |

  - Same-seed files draw the same events. All 29 916 (7955) distinct quota events are in the buffer file.
  - All 69 (29) copy groups are buffer events with w > 1, and m ∈ {⌊w⌋, ⌊w⌋+1} for all 177 (72) events with
    w > 1 or m > 1.
  - σ of the sample: 187.82 ± 1.09 pb (quota) against the integration's 187.64 ± 0.39 (pull 0.16). With the cut,
    17.26 ± 0.19 against 17.10 ± 0.05 (pull 0.79).
- [M] Earlier files agree:
  - `vg_sm.lhe` (5000 events): 0.50% copies, N_eff 0.988 N;
  - `vgcut/gen1/cut.lhe` (500 events): 1.0% copies;
  - the reweighting reference (2000 events): 0.45%.
- [M] Share of records in repeated groups by class (quota):

  | class | inclusive | htjmin 180 |
  |---|---|---|
  | gg | 0.46% | 0.98% |
  | qq̄ | 0.83% | 0.70% |
  | m_tt < 500 GeV | 0.60% | 3.4% |
  | 500 < m_tt < 800 GeV | 0.36% | 0.48% |
  | m_tt > 800 GeV | 0.55% | 1.5% |
- [D] The documentation explains the choice: copies are "preferred to truncating the tail, which would bias σ".
  The 0.003 truncation default of `quota` is lower than MadGraph's 0.01, to buy fewer copies.
  - MadEvent instead truncates the overweight events to weight 1. That is the truncation that biased our polarised
    MadGraph samples (journal, round 4).

## 4. vibegraph and Herwig: the doubled cross section

**Answer.**
- vibegraph violates no convention. The doubling is Herwig's (ThePEG's) handling of IDWTUP = −4. Herwig quotes
  σ = Σ_processes XMAXUP.
- A MadGraph file whose `<init>` lists the two l+jets subprocesses, each with XMAXUP = σ_total, is doubled in the
  same way: 369.1 pb for 184.5 pb.
- Only Herwig's reported cross section is affected. Event weights are 1 and every event is accepted, so the
  showered events are unaffected.
- Work-around: normalise Herwig samples to the LHE σ (the `<init>` XSECUP sum or the mean XWGTUP), never to Herwig's
  quoted σ. Alternatively, collapse the `<init>` block to one process, which gives the right number (184.5 pb).
- No vibegraph report is warranted.

**Evidence.**
- [D] Les Houches Accord (Pythia 8.317 `LHA.html`, strategy ±4). For IDWTUP = ±4 the cross section is the average of
  the event weights XWGTUP; XSECUP and XMAXUP are informative only. vibegraph writes XWGTUP = σ = 187.6 pb per event
  and, per process, XSECUP = its share and XMAXUP = σ_total, the same pattern as MadGraph.
- [M] Herwig 7 (LCG_109), `herwigLHE.in` of the repository, 200 events each (`q4/run_herwig.sh`).

  | file | `<init>` processes (XSECUP; XMAXUP) | Herwig σ (nb) |
  |---|---|---|
  | MadGraph 3.6.4, as written | 2 (92.2, 92.3; 184.5 each) | 0.3691 = 2 × 184.5 pb |
  | same, `<init>` collapsed to one process | 1 (184.5; 184.5) | 0.1845 |
  | vibegraph 0.4.0, as written | 2 (93.6, 94.1; 187.6 each) | 0.3753 = 2 × 187.6 pb |
  | vibegraph, `<init>` collapsed to one process | 1 (187.6; 187.6) | 0.1876 |

  In all cases "generated" equals "attempts" (200/200), so no event is rejected or reweighted.
- [M] ThePEG warns: "IDWTUP flag set to -4 which is not supported by this reader … Will try to make intelligent
  guesses". The `Weighted` switch that the warning recommends does not exist on `LesHouchesReader` in this
  version: `set LesHouchesReader:Weighted On` fails with "interface not found" (`q4/mg2w/read.log`).
- [inf] ThePEG's guess is σ = ΣXMAXUP. That rule reproduces all four rows. It was not read in the ThePEG source,
  because hepforge refused automated fetches.
- [inf] Effect on anything else: every event is kept with weight 1, so kinematics, the event count and the
  per-event weight variations are unaffected. Only the normalisation of the Herwig sample changes. A script that
  takes σ from Herwig's `.out` would be off by ×2.

## 5. EFT effects outside the weights: colour flow, top width, matrix-element corrections

**Answer.**
- **Top width.** Every operator in the decay changes Γ_t: ctW, cHQ3, cbW, cHtb. Reweighting at a fixed width then
  gets the rate wrong by (Γ(c)/Γ_SM)².
  - Example: ctWRe = 1 lowers the tree-level width by 15.6%, so the weight's −28.5% rate change is an artifact.
  - With the width recomputed, the cross section is unchanged, since BR(t → bW) = 1.
  - Normalised decay shapes (ρ, f₀) are unaffected, except the Breit–Wigner line shape. The rate effect can be
    undone per hypothesis.
- **Colour flow.** It changes for ctG in gg → tt̄, and for the colour-singlet four-quark operators in qq̄ → tt̄.
  - ctG in qq̄, the octet four-quark operators and the Wtb operators keep the QCD colour structure.
  - Measured for ctGRe = 1 [M]: in gg events with |cos θ*| > 0.6 the probability of each flow moves by 0.017–0.018
    (4σ each). So about 1% of gg events carry a different flow than the reweighted SM sample gives them. Central
    events are unchanged within errors.
  - The singlet operators put about 10% of qq̄ events at c = 1, i.e. about 1% of all events, in a flow
    (qq̄)(tt̄) that reweighted SM events essentially never get [inf].
- **Matrix-element corrections.** The shower's corrections stay SM under the weights: Pythia's t → bWg correction,
  and the radiation pattern of the ttg vertex for ctG. The effect is of relative order α_s on the operator's
  effect. Not measured [inf].
- **Showering reweighted SM events** is therefore right for the hard-process kinematics, including the decay angles
  (exact weights).
  - It is wrong in the rate by the width factor (correctable).
  - It is wrong in the colour flow of about 1% of events per unit of ctG or of a singlet operator.
  - It is wrong at O(α_s × effect) in the first emission.
  - For the ρ observables of this study, only the colour flow could reach the jets, through about 1% of events per
    unit coefficient. Its effect on the jets was not measured.
- **Generating at a non-SM point.**
  - vibegraph does both: it computes `DECAY 6 Auto` at the card's coefficients (1.247192 GeV at ctWRe = 1, against
    1.477393 at the SM), and draws each event's colour flow from the amplitudes at that point.
  - The cost is one integration and one sample per point: about 2 CPU-hours for a 0.5% integration and 30k events
    at ctGRe = 1. The 86-hypothesis grid cannot be served this way.

**Evidence.**
- [M] Widths and cross sections, vibegraph `integrate`, production cards, `DECAY 6 Auto` (`q5/integrate_*.log`).

  | card | Γ_t (GeV) | σ (pb) |
  |---|---|---|
  | SM, Γ_t fixed at 1.32 (production) | 1.32 | 187.64 |
  | SM, Auto | 1.477393 | 149.72 ± 0.31 |
  | ctWRe = 1, Auto | 1.247192 | 149.97 ± 0.31 |

  - The two Auto rows agree (+0.2% ± 0.3%): ctW does not change σ × BR once the width follows it.
  - The fixed-width weight for ctWRe = +1 is 0.7152 (vibegraph's own weights, 2000 events). The squared width
    ratio is (1.247192/1.477393)² = 0.7127. The width explains the whole rate effect.
  - The production sample's σ is (1.477/1.32)² = 1.25 times the Auto value, the usual LO-width / NLO-width
    mismatch. It does not matter for shapes.
- [M] Size of each operator, per unit coefficient (Λ = 1 TeV), from vibegraph's exact weights on 2000 events.
  Linear term / quadratic term of the rate ratio, all events (qq̄ events where different):

  | operator | linear | quadratic | width | colour flow | where it acts |
  |---|---|---|---|---|---|
  | ctWRe | −0.335 | +0.050 | yes (−15.6% at c = 1) | no | decay helicities: ρ₀₀ +0.061 per unit |
  | cHQ3 | +0.244 | +0.022 | yes (pure rescaling) | no | rate only (decays) |
  | cbWRe | +0.013 | +0.022 | yes (small) | no | decay, m_b-suppressed interference |
  | cHtbRe | +0.003 | +0.002 | yes (small) | no | decay, right-handed coupling |
  | ctGRe | −0.266 (qq̄ −0.230) | +0.039 | no | yes (gg; measured, below) | production |
  | cQj18, ctu8, ctj8, cQu8, ctd8, cQd8, cQj38 | qq̄: +0.11, +0.07, +0.09, +0.05, +0.04, +0.03, +0.01 | qq̄ ≤ 0.023 | no | no (octet, like the gluon) | qq̄ production |
  | cQj11, ctu1, ctj1, cQu1, ctd1, cQd1, cQj31 | qq̄: ≤ 0.03 (interference with γ/Z only) | qq̄: +0.105, +0.041, +0.042, +0.030, +0.028, +0.035, +0.105 | no | yes (singlet) | qq̄ production |
  | CP-odd parts: ctWIm, ctGIm, cbWIm, cHtbIm | ≈ 0 (≤ 0.002) | +0.023, +0.034, +0.022, +0.002 | as Re | as Re | |

- [D] vibegraph draws the colour flow and the helicities of an accepted event categorically from the per-flow
  Σ|J_f|² at the run's parameters, its analogue of MadGraph's `SELECT_COLOR`
  (`guide/11-unweighting-events.md`, "colour flow"). The reweighting changes only weights
  (`reweight/engine.rs`). So a reweighted SM event keeps its SM flow.
- [D] The generated file carries the computed width in its `<slha>` header, where a shower reads masses and widths
  (`cli/overview.md`).
- [M] Colour flow at ctGRe = 1 (condor 31346918, `q5/flows.py`, `q5/qqflows.py`). Two samples were compared:
  - 30 000 events generated at ctGRe = 1 with `DECAY 6 Auto`: σ = 115.65 ± 0.24 pb, header width 1.477393;
  - 30 000 SM events from the production grid, weighted by vibegraph's exact ctGRe_p1 weight.
- [M] Injected-truth check of the weights first. The mean ctGRe_p1 weight is 0.7734 ± 0.0004. The ratio of the two
  integrations at equal (Auto) widths is 115.65/149.72 = 0.7724 ± 0.0023 (0.4σ). The two samples' gg cos θ*
  distributions agree bin by bin.
- [M] Fraction of gg events whose top carries the colour of the +z gluon ("flow A"), in five bins of cos θ* (top in
  the tt̄ frame against +z):

  | sample | −1…−0.6 | −0.6…−0.2 | −0.2…0.2 | 0.2…0.6 | 0.6…1 |
  |---|---|---|---|---|---|
  | generated at ctGRe = 1 | 0.0753 ± 0.0030 | 0.281 ± 0.007 | 0.501 ± 0.009 | 0.721 ± 0.007 | 0.9271 ± 0.0030 |
  | SM, weighted to ctGRe = 1 | 0.0920 ± 0.0033 | 0.293 ± 0.007 | 0.488 ± 0.009 | 0.726 ± 0.007 | 0.9092 ± 0.0033 |
  | pull | −3.8 | −1.1 | +1.0 | −0.5 | +4.0 |
  | share of gg events in the bin | 0.30 | 0.15 | 0.12 | 0.15 | 0.29 |

  - The weighting moves the SM fractions by at most 0.003. Unweighted SM is 0.0950 and 0.9063 in the outer bins.
  - At ctGRe = 1 the flow follows the top direction more strongly. The significant part, 0.017–0.018 in the two
    outer bins, is 1.0% of gg events.
- [M] Side observation, open. In qq̄ events the singlet flow (top colour = t̄ anticolour, from γ/Z exchange) appears
  in 3–5 of about 3700 events in each SM sample (0.1%) and in 0 of 3777 in the ctGRe = 1 sample. If the rate were
  the same, 3.7 would be expected (p = 2.5%).
  - Physically immaterial (0.01% of events). It was not investigated.
  - Test: a larger sample at ctGRe = 1, or the flow table of the two artifacts.
- [inf] Singlet operators, qq̄ events at c = 1: the singlet flow's share is the singlet |A|² over the total. That
  is (0.105 + 0.005)/(1.11) ≈ 10% for cQj11. With 12% qq̄ events, about 1% of all events.
- [D] Matrix-element corrections: Pythia's top-decay correction uses its internal SM t → bW(g) matrix element
  (`TimeShower:MEcorrections`), and its kernels for radiation off the production are SM.
  - [inf] For ctW, the change of the first-emission pattern is the change of the t → bWg / t → bW ratio. That is
    of relative order α_s/π times the ctW effect on the decay. It would show only in the b-jet substructure, which
    the ρ measurement does not use directly.

## 6. EFT weights on shared LHE events

**Answer.**
- vibegraph's command line cannot reweight an existing LHE file [D: README, "not supported"].
- The MadGraph standalone of the SMEFTsim l+jets process can, and it works.
  - Script: `q6/smeft_lhe_rw.py` (about 200 lines of Python).
  - The 86 hypotheses of the production reweight card reproduce vibegraph's own exact weights to 6×10⁻⁸ (maximum
    over 500 events × 86 hypotheses).
  - On 1000 MadSpin events it costs 3.4 ms per event per hypothesis, i.e. 0.29 s per event for 86 hypotheses, on
    one core.
  - It reweights the full 2 → 6 matrix element, decays included, so the Wtb operators act on MadSpin's decays.
- One setting matters: the standalone must run with the top width set to (near) zero.
  - MadGraph's standalone output keeps the width of space-like (t-channel) top propagators. MadEvent and vibegraph
    zero it.
  - At the physical width, the ratios differ from vibegraph's by up to 1.2×10⁻³.
  - With all top widths at zero, the time-like Breit–Wigner factors cancel in the ratio. That is exact here, because
    every diagram carries both top propagators.
- A vibegraph-library route is possible but not built.
  - It needs a small Rust driver: parse the LHE, build a `ReweightPlan`, call `Reweighter::ratios`, write `<wgt>`
    lines. About 200 lines plus a crate rebuild [inf].
  - The gain over the standalone would be vibegraph's polynomial path: 1 + n amplitude evaluations instead of 86,
    about 3× cheaper.
- MadGraph's own reweight module was not tested. Whether it uses the decay matrix element of MadSpin events is still
  open.

**Evidence.**
- [M] Agreement with vibegraph (`q6/vgval.log`, `q6/vg_wt0.npz`).
  - Setup: the vibegraph file `q3/results/rwref.lhe.gz` (2000 events generated with `--reweight-exact` and the
    production card), first 500 l+jets events, standalone at the vibegraph masses (m_t 172.5, m_W 80.399,
    m_b 4.18), α_s from each event's AQCDUP, top width 10⁻⁶.
  - Result: largest relative deviation 6.0×10⁻⁸, median 7.5×10⁻⁹.
  - Planted defect (`vg_wt132.npz`): the same run with the top width at 1.32 GeV gives deviations up to
    1.2×10⁻³. Only 42 of 86 hypotheses stay within 10⁻⁶. The check discriminates.
  - The convention difference is documented in vibegraph's knowledge base:
    `research/kb/backlog/hygiene/standalone-generator-zero-widths-undocumented.md` ("standalone keeps space-like top
    widths that MadEvent zeroes … about 1e-3").
- [M] Known answers on the MadSpin sample.
  - Setup: 1000 l+jets events of `TTsemi_incl_ms0` (`make_lhe.py`, seed 4242), m_b = 4.7, top width 10⁻⁶
    (`q6/ms1000_wt0.npz`).
  - The same run at Γ_t = 1.4766 (`q6/ms1000.npz`) differs by at most 2.7×10⁻³ per event, 3.5×10⁻⁵ on average. No
    number below moves at the precision quoted.
  - cHQ3 rescales the Wtb coupling, so its ratio in the decays is (1 + c·v²/Λ²)⁴.
    - Measured: 1.26545284 (prediction 1.26545) to 10⁻⁶ on all 890 gg events.
    - The 110 qq̄ events lie between 1.2652 and 1.2691, because cHQ3 also changes the Z coupling of electroweak
      production.
  - Hadronic-W ρ₀₀ slope in ctWRe: +0.0637 ± 0.0057 (bootstrap). Analytic: +0.0608 (`bvana.eftweights`, journal).
    On the vibegraph events the same script gives +0.0587 ± 0.0081 (`q6/rho_slope.py`).
  - Mean linear coefficients of the rate per unit coefficient, MadSpin events vs vibegraph's weights:

    | coefficient | MadSpin events | vibegraph weights |
    |---|---|---|
    | ctWRe | −0.341 | −0.335 |
    | ctGRe | −0.270 | −0.266 |
    | cbWRe | +0.0143 | +0.0126 |

    The cbWRe term scales with m_b; 4.7/4.18 × 0.0126 = 0.0142.
- [M] CPU: 3.27 ms (vibegraph events) and 3.33–3.39 ms (MadSpin events) per event per hypothesis.
  - Includes reading and initialising one standalone per hypothesis, on the login node.
  - For 6M events × 86 hypotheses: about 490 CPU-hours.
  - For comparison, vibegraph's exact weights cost about 300 ms per event on top of generation (design inputs).
- [D] The vibegraph library has the pieces: `ReweightPlan` and `Reweighter::ratios` in `docs/src/api.md`, and
  `reweight/engine.rs`. The polynomial path needs "no mass or width moves with" the coefficients
  (`guide/11-unweighting-events.md`), which holds here.

## 7. EFT at NLO

**Answer.**
- NLO QCD with dimension-6 operators exists for tt̄. Use SMEFT@NLO, a UFO for MadGraph5_aMC@NLO.
  - It gives NLO QCD in production, matched to a shower via MC@NLO, not POWHEG.
  - It does not give: decays beyond tree level (MadSpin only), CP-odd operators (CP conservation is imposed), or
    SMEFTsim's flavour scheme or input scheme.
- Nothing provides POWHEG hvq with EFT [mem]. An NLO EFT sample would be a different generator, matching and scheme
  from the CMS nominal, so it does not fix the mismatch the plan already has.
- Our 86 hypotheses include CP-odd ones (ctWIm, ctGIm, cbWIm, cHtbIm). SMEFT@NLO cannot provide them.

**Evidence.**
- [D] SMEFT@NLO, Degrande, Durieux, Maltoni, Mimasu, Vryonidou, Zhang, arXiv:2008.11743 ("Automated one-loop
  computations in the SMEFT"): one-loop QCD for bosonic, two-fermion and four-fermion dimension-6 operators,
  matchable to a parton shower.
- [D] Model page (feynrules.irmp.ucl.ac.be/wiki/SMEFTatNLO, v1.0.3 of 2021-05-13):
  - flavour symmetry "U(2)q x U(2)u x U(3)d x (U(1)l x U(1)e)3";
  - electroweak inputs "GF, MZ, MW";
  - "imposes CP conservation";
  - four-quark operators need MG5_aMC 3.1+;
  - "MadSpin is supported only for tree-level decays";
  - no running of the coefficients (fixed scale `mueft`);
  - ctG is normalised with an extra g_s relative to the LHC Top WG convention.
- [mem] Earlier NLO QCD results for tt̄ with ctG: Franzosi and Zhang, arXiv:1503.08841. For four-quark operators,
  see the SMEFT@NLO paper itself.
- [mem] MadGraph's reweighting at NLO (Mattelaer, arXiv:1607.00763) needs the loop matrix elements of every
  hypothesis. It is not a cheap add-on to an LO sample.
- [inf] Option for the plan, not designed here: keep LO EFT weights for the shapes and quote the NLO/LO K-factor of
  the interference as a systematic, from a SMEFT@NLO fixed-order run on the 2–3 leading operators (ctG, ctW, cQj18).
  That costs minutes per operator at fixed order.

## What was run

All condor jobs ran on the LPC pool from the scratch directory.
- 27 of 28 have return value 0 in their user logs. The GP job's termination record is missing; its outputs are
  complete (three runs of 400k events).
- Outputs were checked by content: event counts, ρ values, result records.

| cluster | what | jobs | CPU (h) |
|---|---|---|---|
| 86807783 | Q1 pilot (D1) | 1 | 0.2 |
| 31346914 | Q1: D, P4, P0.25, S2, V38 (3 each), GP | 15 | 6.5 (GP: 1.0 from its time files; its termination record is missing from the user log) |
| 86807917 | Q1: five more P4 runs | 5 | 3.6 |
| 86807787 | Q3: 4 duplicate samples + the reweighting reference (`rwref`) | 5 | 2.6 |
| 31346918 | Q5: generation at ctGRe = 1, SM sample with the ctGRe weight | 2 | 2.9 |
| total | | 28 | 15.9 of the 30 allowed |

Local runs (minutes each):
- MadGraph cross sections (Q2);
- `vibegraph enumerate` (Q2);
- Herwig on 200 events × 4 files (Q4);
- vibegraph `integrate` at ctWRe = 1 and at the SM with `DECAY 6 Auto`, about 5 minutes each on 2 cores (Q5);
- the standalone reweighting of 500 + 500 vibegraph events and 1000 + 1000 MadSpin events (Q6);
- the analysis scripts.

Nothing was written to EOS or to the home directory. Nothing was committed or sent.
