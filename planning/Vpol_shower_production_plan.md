# Plan: one production of the shower variations (Vpol_tt_semi)

Status (2026-12-17): **approved by the user on 2026-12-11; step 1 (tier 1 at 4M, boosted, resolved, E1, E3) is
produced, merged and read** (`shower_production/pilot_lhe.md`, `pilot_shower.md`, `step1_read.md`; journal
2026-12-12 to 2026-12-16). This file is now the specification of the production (sections 1, 3, 4, which the code
cites) and the plan of what is left: step 2, held by the user until there is a clear need, and tier 2, not started.
Review of the plan: `Vpol_shower_production_plan-human.md` (the user's comments, replies inline); design check
`reviews/20261211-shower-production-plan-v4.md` (closed).
Inputs: the catalogues `shower_production/pythia_vincia.md`, `herwig_others.md`, `published_practice.md`,
`design_inputs.md`, and the studies the review asked for: `answers_pythia.md`, `answers_herwig.md`,
`answers_hardprocess.md`, `powheg_pilot.md`. Numbers are from those files; [E] marks an estimate.

## Contents
1. Objectives and target
2. What the review studies settled
3. The variations, in three tiers
4. The production (method card)
5. Pilots
6. Budget
7. Decisions that are the user's
8. Order of work

## 1. Objectives and target
1. A **minimal** set of variations to start work with (tier 1), on hard-process events we trust, then the expanded
   set (tier 2); everything else is listed and run only as a spot check (tier 3).
2. **Target: every effect understood to about 0.01 on the spin-density-matrix parameters.** Operationally: the
   uncertainty σ of each paired shift is at most 0.0025. A shift of 0.01 is then a 4σ effect, and a variation
   with no true effect gets a bound |shift| + 2σ below 0.01 in 95% of the cases. The bound of a row is always
   |shift| + 2σ. The event counts below reach this σ for ρ₀₀ from the one-point set on the jet axis, the only
   quantity whose σ is measured; for the other parameters and estimator sets pilot 5.6 measures it first.
3. Outputs from which any observable can be recomputed without a re-shower: the particles, the hard process,
   every weight (shower, scale, PDF, EFT), and the provenance to regenerate a lost file.

Fixed for good by the production (a change reruns every paired variation): the hard process with its cuts and PDF,
the nominal's settings including its weight controls, the stored content.

## 2. What the review studies settled
- **Nominal recoil: recoil-to-top** (user, 2026-12-11): `recoilStrategyRF = 0`, `weightRF = 1`, the Pythia 8.317
  default and the option the Pythia authors are reported to recommend. The CMS default (the b as recoiler) and
  recoil-to-W are tier-1 variations; CMS default minus nominal is +0.016 ± 0.004 in ρ₀₀.
- **MadSpin decays follow LO** at 6M events: wrong-helicity population +0.00027 ± 0.00021 against +0.00037
  (MadEvent's decay chain: −0.0020). MadEvent's artifact is removed by a gridpack or larger refine iterations; its
  mechanism is not identified, and neither MadSpin nor vibegraph shares the code.
- **Powheg hvq** (the CMS gridpack) runs here, but its own top decays miss LO by +0.0024 ± 0.00015 in the
  wrong-helicity population. NLO production moves the kinematic-truth ρ₀₀ of the boosted W by −0.0026 ± 0.0004
  (up to half of it possibly from the different mass inputs): below the target at the hard-process level. The
  effect of the Powheg emission on the showered W jet is not judged. Per-event k-factors from Powheg for MadGraph events are not possible.
- **Higher-order corrections to the decay are of the size of the target, in none of our hard processes, and not
  supplied by the showers** (`shower_production/helicity_after_shower.md`). QCD lowers ρ₀₀ from 0.6978 by 0.0075
  at NLO and 0.0023 more at NNLO (Czarnecki, Körner, Piclum, arXiv:1005.2625, m_t = 172.8 GeV); the leading
  electroweak corrections add about −0.0016 (our estimate from the published rates). Measured on the same events before and after the shower (leptonic
  W): Pythia −0.0007 to −0.0010 (± 0.00005 on 4M; MadSpin events −0.00082 ± 0.00016), Herwig 7.3.0 angular-ordered
  −0.00032 ± 0.00015, Herwig dipole −0.0087 ± 0.0002 (nearly independent of the radiation in the decay: the
  dipole shower's reshuffling, mechanism not investigated). The simulated truth is therefore LO, about 0.010 above
  the best prediction; no weight for it is made at generation (section 7).
- **The converter of the Herwig events read the wrong copies**: `vpolhepmc` took the W decay products and the top's
  b and W at their hard-process momenta. Fixed (`movedPair`); the existing angular-ordered Herwig records
  (`_r4_Herwig`, `_r4_herwigGeneral`, `_r4_herwigMaximum`) have wrong shower-level decay products, decay angles,
  truth lepton (and with it the AK4 lepton removal and the selection); the dipole, Pythia and Vincia records are
  read correctly. Tier 1 made its Herwig samples with the fixed converter; the faulty round-4 records were not
  regenerated (user, 2026-12-11) and round-4 samples are out of scope for round 5 (user, 2026-12-17).
- **vibegraph is the hard process of everything** (user, 2026-12-11, on the condition that its validations were
  clean; `shower_production/vibegraph_checks.md`). Its PDF, scale and α_s weights equal an independent LHAPDF
  computation to 5×10⁻⁸ and MadGraph's systematics module to 8×10⁻⁸; its EFT weights equal the MadGraph
  standalone to 6×10⁻⁸; its decay angles follow LO within 0.0008 (940k; not tested further, by the user's
  decision: an artifact of MadEvent's size, −0.0027, is excluded). The CP-odd excess of 2026-12-10 is electroweak
  qq̄ → tt̄, which vibegraph includes (0.55% of qq̄): a CP-odd control subtracts its prediction or drops those
  events. The gg excess of 2.8σ in one sample is one of 38 tests (P = 0.17), and the weights of that sample
  equal MadGraph's to 2.6×10⁻⁸. The weighted nulls do not test vibegraph's sampling of the decay angles; the
  single-W parameters against LO and the symmetry tests of the SM events do (4.5, "Symmetry nulls"). Its
  duplicated records and the doubled Herwig cross section are not bugs. The boosted sample has N_eff/N 0.948 over its
  995 chunks and 1.41% repeated records (`mg8_control.md`, *Results*; the 0.99 first quoted was chunk 0 alone).
- **Arbitrary EFT points are not reachable**: the 86 hypotheses fix the weight along each coefficient and four
  pair diagonals. vibegraph cannot write the per-event polynomial and the quadratic terms alone need 1 092
  hypotheses (1.4–3.2 s per event), so the 86 stay (user's rule, 2026-12-11); a two-coefficient point off
  the stored lines is wrong by up to 2% per event for the four stored pairs and by up to 10% for the others
  (C_tW with C_tG).
- **Herwig 7.3.0 loses momentum only for LHE records with the b before the W** (a bug in the hard correction of
  t → bW; 1.6% of such events, 0 of 26 200 with the W first). vibegraph writes the W first; MadSpin (the Powheg
  sample of tier 2) writes the b first and its records are reordered before any shower. Herwig 7.2.x is not a reference (a second bug disables the hard correction there).
- **Stable particles**: the CMS rule (cτ > 10 mm stable) in every program; a decayed truth can be made later by a
  decay-only pass.
- **Weights**: with CMS's controls (oversampling 10, threshold factor 20) the FSR weights have N_eff/N of 0.66 (×½)
  and 0.90 (×2). They are a different variation from an explicit run (emissions below 2.4 GeV are not varied, and a
  compensation term is on); explicit runs are a tier-2 item that needs more thought (3.2). Hadronisation weights work at ±1–3%, not at ±10%. PDF
  variations come from the generator's systematics weights, not from the shower.
- **Pre-hadronisation partons** stored with the right selection reproduce a hadronisation-off run (193 of 200
  events identical): no separate sample.
- **Scale**: σ of a paired ρ₀₀ shift (one-point set, jet axis) is 0.012 at 400k events passing the W cut for
  Pythia, Herwig and Vincia rows alike (corrected benchmark, journal WP3a): 0.004 at 4M and 0.0023 at 12M. Other
  estimator sets are less precise at 400k (0.014–0.025, and 0.039 for Vincia's n = 2 set; they would have
  0.0026–0.0046, and 0.007, at 12M), and the other parameters are not measured.

## 3. The variations, in three tiers
"How": W = a weight in the nominal run or the LHE, R = a separate shower of the nominal's LHE events, P = new
parton level. Tier **1**: the minimal set, proposed for production. Tier **2**: the expanded set, run after tier 1
is read. Tier **3**: not run unless tiers 1 and 2 call for a spot check.

### 3.1 Tier 1 (11 shower samples, 2 dedicated EFT samples and a small colour-singlet cross-check; list fixed by the user)
| # | Sample | How | Why |
|---|---|---|---|
| P0 | Pythia 8.317, CP5, recoil-to-top: the nominal | — | carries all weights and the pre-hadronisation partons |
| P1 | reseed | R | null control of the paired errors |
| P2 | recoil to b (the CMS default) | R | consistency with the full simulation; measured +0.016 (step 1: +0.0113 ± 0.0037) |
| P3 | recoil to W (`weightRF = 0`) | R | the variation the Pythia authors suggest against recoil-to-top |
| P4, P5 | CR1 (QCD-inspired), CR2 (gluon move) | R | colour reconnection; CR2 measured −0.031 ± 0.012 at 400k |
| P6 | early resonance decays on | R | the only setting in which reconnection touches the W decay products |
| P7, P8 | CP5 up, down | R | the CMS underlying-event variation of the tune (MPI and reconnection range) |
| H0 | Herwig 7.3.0, angular-ordered shower, default tune | R | alternative shower and cluster hadronisation |
| H0r | H0 reseeded (`--seed-offset 50`) on 100 of the boosted chunks (lead, 2026-12-12) | R | the Herwig error scale on production events and the retest of the Re D reseed shift of pilot 5.6 (4.5, Null) |
| H1 | Herwig dipole shower with its tune (`Dipole_AutoTunes_gss`), b at the LHE's 4.18 GeV (`cards/H1.in`) | R | second Herwig shower (its tune is a hybrid: 7.2 dipole tune on 7.3 clusters) |
| E1 | generated at C_tG = 1, nominal shower | P | colour flow in gg, which weights cannot carry. It measures the change of the flow within MadGraph's rule for choosing it (which vibegraph follows); the shift depends on that rule by about 25% (0.015 against 0.019 in the most backward bin under the leading-colour rule) |
| E2 | small cross-check, not a 4M sample: 400k qq̄ events at cQj11 = 1, each showered twice with the same per-event seed, once with every event in the octet flow and once with every event in the singlet flow, both written by our own pass | P | vibegraph and MadGraph (measured in both) give contact diagrams no colour flow, so a sample generated at the point carries the QCD flow. The pair gives the effect of the flow alone; the sample at any coefficient value follows by choosing per event with the singlet probability p = 1 − |M_QCD|²/|M|². Showered with Pythia only (the nominal card). At 400k it resolves effects above 0.04–0.05 in ρ₀₀ of qq̄ events at 3σ (N_eff/N of the qq̄ events is 0.56) (user, 2026-12-11; method card and design check `reviews/20261211-colour-singlet-crosscheck.md` before code) |
| E3 | generated at C_tW = 1, nominal shower | P | top width and line shape |

E1 and E3 (user, 2026-12-11) are cross-checks of the reweighting, compared with P0 reweighted to the same point;
E2 is the paired flow test described in its row.
Their sharp content is the hard-process comparison of pilot 5.5 (rate, colour-flow fractions, line shape). At
shower level they are separate events, so the comparison is unpaired (σ of a ρ₀₀ difference about 0.006 at 4M):
a null result there bounds an effect only at about 0.012, which excludes gross failures and not the effects of
colour flow in 1% of the events. Boosted sample only; one in-run weight back to the SM point each.

Weights, at no extra sample:
- in P0: FSR μ_R global (×½, ×1/√2, ×√2, ×2) and per branching (g→gg, q→qg, g→qq̄, x→xg) with the non-singular
  terms, ISR μ_R and non-singular terms (the 44 CMS groups); hadronisation weights at ±1–3% (stored; the flavour
  weights are biased with popcorn on and are flagged so);
- in the LHE: the 7-point μ_R, μ_F scales and the PDF members of three sets (section 4.2); the 86 EFT hypotheses;
  a colour-flow correction weight for qq̄ events (the generator's rule labels electroweak singlet exchange too rarely: 0.125 ± 0.006%
  of SM qq̄ → tt̄ events written as singlet against an exact 0.662%, because the rule leaves out the colour sums
  and the γ–Z interference; user, 2026-12-11), stored only if it passes its reliability criteria
  (`shower_production/pilot_lhe.md`), with the exact singlet probability next to it;
- in H0: none; Herwig's shower-scale weights failed pilot 5.3 (`pilot_shower.md`).

### 3.2 Tier 2 (the expanded set, [E] 30 samples)
| Sample | How | Note |
|---|---|---|
| early resonance decays with CR1, with CR2 | R | −0.6 and −1.3 charged particles in the W cone with the default and the gluon-move model |
| reconnection off | R | with CR1 and CR2 of tier 1 |
| Monash | R | alternative tune (FSR α_s, PDF, MPI, reconnection range; same hadronisation as CP5) |
| Vincia with its default tune | R | alternative shower model |
| matrix-element correction off in the W decay only | R | one diagnostic; the full on/off matrix is dropped |
| FSR as explicit runs, [E] 2 samples: form to be decided before they run | R | deferred from tier 1 by the user. Thought needed first: μ_R ×½ also raises the shower cutoff from 0.535 to 1.07 GeV, so the pair is not symmetric; the two published cases with explicit FSR samples use α_s^FSR points 0.115/0.142 (ATLAS, 2502.18216) or μ_R ×√2 (ATLAS, 2511.23091), and the second retunes the b fragmentation at each point |
| FSR α_s at the value jet data prefer (0.14) | R | overlaps FSR ×½; kept as the data-driven point |
| g→qq̄ kernel option 1 | R | the one documented alternative (charge flow) |
| Vincia with CP5 hadronisation | R | separates Vincia's shower from its tune |
| Pythia 8.309 with the CMS card | R | the CMS program version itself, if it can be built here |
| Herwig: Plain reconnection with the CH3 parameters; reconnection off | R | Herwig colour reconnection (Baryonic is the default) |
| Herwig shower with Lund string hadronisation (TheP8I, tune of arXiv:2509.02348) | R | separates shower from hadronisation; needs the tune mapping verified (pilot 5.4) |
| Herwig: `HardEmission None`; `General` kinematics reconstruction; the CMS-like card (CH3 MPI parameters and PDF, Plain reconnection at the CH3 probability, Q² scheme, α_s 0.118) with its up and down variations | R | 5 samples. The CMS-like card is a hybrid on 7.3 (CH3 was tuned with the 7.1 hadronisation) and could instead be the tier-1 Herwig (decision 4) |
| Powheg hvq without decays, decayed by MadSpin, with the POWHEG veto | P | NLO production (`shower_production/powheg_madspin_pilot.md`): the W helicity follows LO (ρ_wrong −0.00024 ± 0.00022 on 8.1M W); its spin correlations are the right ones (hvq's own decays dilute them by 4%). Open: off-diagonal elements of the W density matrix in the top frame are non-zero in the Powheg events (p 0.001, a property of the NLO production, origin not identified), to be understood before those elements are interpreted. Chain: pre-filter at 130 GeV on the undecayed pT of the hadronically decaying top (7.7×10⁻⁶ of the boosted weight lost), one saved MadSpin directory per decay mode with doubled max weights, the production b put back on its mass, lines swapped W-first; [E] 35–60 ms per passing event |
| Pythia hadronisation parameters: Lund a, b and `StringPT:sigma`; strangeness, diquark and baryon rates; charm fragmentation (`rFactC`) | R | [E] 6 samples (an up and a down point per group, values from the tune uncertainties, fixed in the tier-2 design); the main gap for a charge-flow observable in published practice |
| Herwig cluster hadronisation: ClMax, ClPow, PSplit and strangeness; `ClSmrLight`/`ClDirLight`; charm clusters | R | [E] 3 samples |

### 3.3 Tier 3 (spot checks only)
Every entry of the catalogues and of the third version of this plan that is not in 3.1 or 3.2 is tier 3; the
main ones, with the reason:

From the review: ISR off and MPI off (cheap, and they cannot be emulated from stored labels, but the review
doubts their use); `phiPolAsym`; spin correlations in the Herwig shower; CP1–CP4; weights on MPI showers; Herwig evolution schemes; MPI and ISR settings beyond the ISR scale
weights; ISR dampening (±0.1 charged particles); Monash and Vincia variations.
From the studies: the shower cutoff (not coherent without a retune; Pythia and Herwig); FSR start scale in decays
(no setting moves it); `recoilRFUseParents` (no effect); `forceResonance` (−0.13 ± 0.22); global recoil; toy
reconnection and the colour-flipped W (worst cases, disfavoured by data, outside any total); g→qq̄ scale; Herwig
colour partner (`Maximum` is untuned and disfavoured), `ScaleChoice`, POWHEG-style decays (weight problems),
Herwig 7.2.3, `MECorrMode` and `UseMEForT2`, the dipole shower's α_s, Herwig MPI off; b fragmentation, popcorn, ropes, Bose–Einstein, EvtGen; top mass and widths; Sherpa and other
programs (on hold).

## 4. The production (method card)

### 4.1 Definition
- **Nominal shower**: Pythia 8.317, CP5, recoil-to-top, the CMS common settings (`tau0Max` 10 mm, CMS's QED
  setting, in 8.317 `HadronLevel:QED = on`, and CMS's tt̄ `TimeShower:mMaxGamma = 4.0`). Weight controls as CMS (oversampling 10, threshold factor 20; 50 ms per event), not
  CMS's weights on MPI showers (245 ms per event). The weight controls change the event sequence and cannot be
  changed later. Variations run without weights (25 ms per event).
- **Every variation** showers the same LHE events as the nominal, chunk by chunk, so that shifts are paired.
- **Stable particles**: cτ > 10 mm in every program (Herwig: `DecayHandler:MaxLifeTime 10*mm`).
- **Herwig**: 7.3.0p1; the LHE records are written W-first for every program (a reordering of two lines; the
  line-order tool of `answers_herwig.md` checks every file).

### 4.2 Hard process
| Route | Decay angles | CPU per event passing the W cut (worker) | Verdict |
|---|---|---|---|
| vibegraph (full 2 → 6 matrix element, SMEFTsim), weights written in the run | LO within 0.0008 (940k) | 0.74–1.27 s with the 86 + 211 weights | **chosen** (user) |
| MadGraph LO + MadSpin, weights by the standalone | LO within 0.0002 (6M) | about 0.33 s on the login node, not measured on a worker | not used: a second generator next to the dedicated EFT samples |
| Powheg hvq with its own decays | off LO by 0.0024 | 40 ms (9 weights) | not as it is; with MadSpin decays it is the tier-2 NLO sample |

- **Generation**: vibegraph 0.4.0 with the production model (`SMEFTsim_topU3l_MwScheme_UFO`, 23 coefficients,
  `analysis/studies/vpol/gen/vg_cards.py`), semileptonic with e and μ only (no τ: a τ sample would be a separate generation; decision recorded
  2026-12-12), m_t 172.5, m_W 80.399, Γ_t 1.32. Boosted: the
  generation cut `htjmin = 180` (the only useful cut: vibegraph cannot cut on an intermediate top or W), then
  the filter on the hard-process pT(W_had) > 180 GeV before the shower (82% pass; unweighting efficiency 0.33%).
  The cut removes no event that passes the filter: with `maxjetflavor = 4` the jet-class legs are the two W
  quarks, and their scalar pT sum is at least pT(W_had). This holds with `cut_decays = F` (with `T` the run
  card's ptj 20 and drjj 0.4 would bias cos θ*); both settings are fixed in the production card.
  The slow part is the integrand of the EFT model (25–33 times the SM diagrams), not the weights; no setting
  changes it. Fallback if the CPU matters: generate with SM diagrams (32 ms per passing event) and weight the
  passing events with the MadGraph standalone (0.30 s on the login node), which gives the same events and
  weights.
- **Trap**: a grid integrated without the EFT diagrams (`NP=0`) writes every EFT weight as exactly 1 and passes
  vibegraph's own audit. The production grid is the EFT-model grid, and the validation of 4.5 would catch it.
- **PDF**: generated with NNPDF3.1 NNLO (LHAPDF 325300, the CMS Run 3 set) on a grid integrated with
  `use_syst = T`; 211 weights per event by `--systematics` (scales and dynamical-scale choices, NNPDF3.1 with
  103 members, the NNPDF4.0 NNLO Hessian set 331600 with 53, `PDF4LHC21_40_pdfas` with 43; user, 2026-12-11);
  +3 ms and 1.4 kB (gzipped) per event. The existing LHE (NNPDF2.3 LO, no weights) is not reused.
- **EFT weights**: the 86 hypotheses, exact (`--reweight-exact`), 0.11–0.25 s per written event. Limits of
  weights on showered SM events, stated with every EFT result: the rate
  carries a width factor for the operators in the decay (correctable per hypothesis) and the Breit–Wigner line
  shape of the top stays SM; the colour flow stays SM (for qq̄ events the flow-correction weight, once
  validated, moves the singlet share to the exact one of each stored hypothesis; contact diagrams and gg flows
  are outside its reach)
  (C_tG: about 1% of the gg events get another flow at c = 1, a 4σ difference in the forward and backward bins
  between a sample generated there and reweighted SM events; the colour-singlet four-quark operators: [E] about
  1% of all events at c = 1); the shower's
  matrix-element corrections stay SM (order α_s of the operator's effect, not measured; this holds for a sample
  generated at a non-SM point too). Electroweak tt̄ production is in the sample (0.07% of the rate).
- **Dedicated EFT samples** (E1–E3): each from a model restricted to its own coefficients (24 times faster per
  evaluation than the full model at C_tG = 1, and equal per event to the full-model standalone to 4×10⁻⁸), with
  the same cuts and filter as the nominal. Top width: 1.32 GeV for E1 and E2 as in the nominal (their operators
  do not enter the decay), and 1.32 × Γ_LO(C_tW = 1)/Γ_LO(SM) = 1.114 GeV for E3, so that the samples differ
  from the reweighted nominal by the operators only. Measured for C_tG = 1 only: unweighting efficiency 0.055%,
  62 ms per event on the login node; the restricted models of E2 and E3 are validated like it in pilot 5.1.
- **Resolved category** (user, 2026-12-11: the full tier 1): a second LHE sample without the pT(t) cut and without
  the W filter, otherwise the same settings, showered with the same 11 tier-1 cards and carrying the same
  weights (section 6); vibegraph without `htjmin`, 0.22 s per event with the weights.

### 4.3 Outputs
Per event, written by the C++ generator program, one file per job, on EOS (group area):
- all final-state particles: momentum, PDG id, production vertex, flags for a b-hadron, c-hadron or τ ancestor,
  and two small integers per particle (its string or cluster, and the parton system behind it: W, b, top
  radiation, ISR, MPI). No hadronisation history beyond these labels;
- in the nominal only: the partons entering hadronisation (the parents of the status 71–89 entries, τ and onia
  kept) with colours and junctions;
- truth, identical in definition for every program: (i) the hard process as in the LHE record, before any shower
  (t, W, b, decay products; the reference of ρ and of the pairing guard); (ii) the last copy of t, W and b before
  their decay or hadronisation, after all shower recoil, with the program's own status in the file header. The
  truth the records' reader uses by default (`records.loadHP`, through `withVariantsOne(hp=True)` in
  `pairBenchmark.py`) is the hard-process decay: the LHE W and fermion in the lab helicity frame, the same for every
  program; level (ii) stays as the `_shower` columns. Herwig's level (ii) on hadronic sides holds the hard-MEC
  emission of W → qq̄ (ρ₀₀ −0.0054 ± 0.0020), so it is not used as the truth (lead, 2026-12-12);
- the weakly decaying B hadrons, the LHE event id (chunk, index; written into each LHE event by the reordering
  pass and read back by every program, never counted: Herwig drops about one event in 2000 and reads the next),
  the shower's own weights with names (the LHE weights, the event weight included, are not copied: a record
  user takes them from the LHE side record by event id, because Herwig's event weight is wrong on files with
  non-unit weights; the join is new library code), a momentum-conservation
  flag; per file: schema and code versions, settings file and hash, seed, LHE chunk.
Herwig and Vincia through the same writer. Precision (user, 2026-12-11: quantised): the particles are packed as
in MiniAOD (pT relative 4.9×10⁻⁴, η step 1.8×10⁻⁴, φ step 9.8×10⁻⁵; 4.5 kB per event against 11.8 kB in
float32). Particles beyond |η| = 6, where the η packing ends, are kept unpacked in float32 in a
separate list ([E] +0.3 kB per event; counted in pilot 5.2). The packing rule is MiniAOD's to the bit (pT and mass
through its float16 conversion with its own rounding, applied to the float32 value; η as int16 over ±6, φ as
int16 over ±3.2) and is written out in the format note. The precision and the size of the production
vertex are not in the 4.5 kB measured so far: pilot 5.2 fixes them (proposed: float32, stored only where it is
not the primary vertex).
Kept in float32, since they are small: both truth levels, the weights, and the partons of the nominal
(+3.4 kB per event there). The momentum-conservation flag is computed by the generator program before the
packing. What the packing gives up, for good: checks at the 10⁻⁵ level on the particles (collinear-safety
tests of a new estimator, correlators at angles below about 10⁻³).

### 4.4 Prediction
- CMS recoil default minus nominal: +0.016 ± 0.004 in ρ₀₀. CR2: about −0.03. The estimator dependence as in the
  corrected benchmark (journal, WP3a). Herwig minus nominal: unknown until H0 is read (the benchmark's Herwig
  numbers come from the records with the faulty truth and selection).
- Herwig dipole (H1): its truth after the shower moves ρ₀₀ of the leptonic W by −0.0087 ± 0.0002 (−0.0015 for a
  boosted leptonic W; Pythia −0.0009), by a reshuffling of the decay that is not understood. H1 − P0 will carry
  a component of this kind (size for the boosted hadronic W unknown); it is understood before H1 enters a
  systematic total.
- Charged particles within ΔR 0.8 of the W (nominal 22.5): FSR ×½ weight +0.80, early resonance decays −0.6.
- Unknown, to be measured: recoil to W in ρ₀₀, early resonance decays in ρ₀₀, CP5 up and down on the new nominal.

### 4.5 Validation (each seen to fail on its planted defect before the production)
- **Format.** (a) Writer and reader: records made from the stored particles of 10k nominal events equal, within
  10⁻⁶ relative, records made from the generator's double-precision particles packed in memory by an
  independent implementation of the same packing; the packed integers of the two are compared first and must be
  identical (two float16 rounding rules differ on 4×10⁻⁴ of the particles, by up to 10⁻³). (b) Cost of the packing: the same records against records
  from the same events' double-precision particles without packing, column by column, with the jets that differ
  discretely (soft-drop membership, subjet labels, the pT threshold) counted; the shift of every ρ parameter from
  the packing is quoted and must be below 0.001, and the rms residual of every record column is quoted and must
  be below three times its value for the nominal packing computed in memory (a mean moves only at second order
  in the step, so the ρ criterion alone may not see a coarse packing). Planted defects: in the writer only, an
  8-bit mantissa (must fail a); an η and φ step of 0.01 (must fail the residual bound of b; the step is also
  scanned upward to find where a ρ parameter moves by 0.001); a dropped particle class; an event id offset by
  one.
- **Pairing and truth.** `records.checkPairing` on every sample, with the hard-process angles read from each
  sample's own generator record. Planted defects: an id offset; a dropped event in the middle of a chunk. The
  after-shower truth, per program:
  - the W equals the sum of its final decay products, the top equals its b, its W and the radiation of the decay,
    and (Pythia, Vincia, Herwig angular-ordered) with the shower off it equals the hard-process truth. Planted
    defect: the first copy taken instead of the last. These passed, or cannot fail, on the faulty Herwig reading
    and on the dipole records, so they are not the guard;
  - the guard, for Herwig angular-ordered and dipole separately: the writer's after-shower t, W, b and decay
    products equal, event by event, those of an independent reader of the HepMC record (the parser of the
    helicity study) on the pilot events, within 10⁻⁴ relative. Planted defects: the hard-process copies; the old
    reading (82% of events changed, cos θ* by up to 0.65);
  - soft events (m_bX² − m_b² < 8.2 GeV², m_b the hard-process b mass: m_bX < 5.5 GeV for the templates' 4.7-GeV b,
    5.07 GeV for the production's 4.18; Pythia, Vincia, Herwig angular-ordered): the 99th percentile of |Δcos θ*| between
    the two truth levels is below 10⁻⁴ (a correct Pythia record has 0.3% of such events above 10⁻⁴), per W decay;
    on Herwig angular-ordered hadronic-W sides at most 2% above 10⁻⁴, since its hard matrix-element correction of
    W → qq̄ puts the hardest emission of the W decay into level (ii) (0.9% measured; 0% with it off;
    `pilot_shower.md`, review item 8);
  - Herwig dipole, which has no soft events and reshuffles the decay: the W direction in the top frame does not
    turn between the W's first and last copy (99th percentile of the angle below 10⁻⁴ rad), and top − (b + W) has
    a component above 1 GeV in 20–50% of the sides per W decay (0.29–0.42 on four correct samples, tmpl0 and
    production events; `pilot_shower.md`). Its median is not tested: in about half of the sides top − (b + W) is a
    shift along the b axis, so the median jumps (0.03–0.52 GeV on correct samples); the earlier reference, median
    0.55 GeV and q90 7.6 GeV on the old records, used another b and W. Planted defects: the angular-ordered reading
    applied to dipole events (fails the fraction); the hard-process copies pass it and fail the guard;
  - the truth lepton lies within ΔR 0.4 of a final-state lepton of the same flavour in all but 1% of the events,
    with Pythia's rate on the same events quoted next to it (the old Herwig reading: 10.5% outside);
  - the parton-system labels (`labelCheck.py`): the truth lepton's match carries lepW (≥ 97%), the b-hadron decay
    products carry bTop in the share 2/⟨n_B⟩ of the top b quarks (±0.03), hadW and lepW populations within 30% of P0.
    Planted defect: Herwig's label walk before the review of 2026-12-12.
- **Line order.** Every LHE file W-first; Herwig momentum flag 0 in the pilot. Planted defect: a b-first file
  (must be flagged at 1.6%).
- **Lost events.** Events skipped or flagged in any sample are dropped from that sample and the nominal together,
  and counted per variation.
- **Weights.** PDF and scale weights: a sample of the stored weights recomputed from LHAPDF directly (x, flavours
  and scale from the event record, each member with its own α_s), within 10⁻⁶; and the Hessian uncertainty of
  the cross section from the stored member weights by our own implementation of the Hessian formula with the
  α_s members, in LHAPDF's convention of separate up and down errors (in the library), against MadGraph's
  systematics module on the same file. Planted defects: a shifted member index (seen: 2–27%); the central α_s
  for every member (seen: up to 4.7%); the replica formula instead of the Hessian one. EFT weights: all 86
  ratios of the production files against the MadGraph standalone (top width zero), event by event, on a sample
  of every chunk, within 10⁻⁶; and the ρ₀₀ slope in C_tW against the analytic +0.0608. Planted defects: a grid
  without the EFT diagrams (every weight 1); the physical top width in the standalone (seen at 1.2×10⁻³); two
  hypothesis labels swapped. Dedicated EFT samples: the in-run weight back to the SM point times the
  full-model standalone ratio at the generation point equals 1 within 10⁻⁶, event by event (how the restriction
  was validated for C_tG), and the required differences of pilot 5.5. Planted defects: a grid without the EFT
  diagrams; the coefficient at 0.5.
  The colour-singlet pair (E2): the validations V1–V5 of its method card (`shower_production/pilot_lhe.md`), each
  with its planted defect.
  The flow-correction weight: the ordered checks and the combined criterion of its method card (same file;
  design check `reviews/20261211-flow-correction-weight.md`), tested with 90% power on qq̄-only sets at the SM,
  E1 and E3 points; if it fails, the weight is not written and only the probabilities and the flow label are.
  Shower weights: a weight with N_eff/N below 0.1 is declared unusable.
- **Repeated records.** vibegraph writes overweight events as copies (0.1–1.5% of records; N_eff/N 0.81 on the
  first E2 chunk, with one group of 59). The LHE pass collapses each group into one record with its weight
  multiplied by the multiplicity (user, 2026-12-11), so every file holds weighted, distinct events; N_eff =
  (Σw)²/Σw² is reported per sample and the bootstrap resamples records. Planted defect: the event weight
  multiplied but not the systematics weights.
- **Symmetry nulls and stopping rule** (fixed 2026-12-12 before any 4M data; replaces the "CP-odd null", whose
  16-parameter form per W charge was not a null: the linear weight is odd under the reversal of all momenta, so
  per charge only the T-even parameters vanish, and the T-odd ones only in the CP-symmetrised combination, in gg;
  the cut on the hadronic W makes the others non-zero, 6.6σ on pooled earlier samples; derivation, evidence and
  the full rule: `shower_production/pilot_lhe.md`, "CP-odd null" and "Stopping rule"; review
  `reviews/20261212-cpodd-null.md`, closed). Applied to the boosted and resolved 4M nominals; an alarm stops the
  use of the sample for EFT results (of both samples for item 6):
  1. the T-null total (8 rows, 80 parameters) above its toy 99% quantile;
  2. the gg CP-null total (4 rows, 32) above its toy 99% quantile;
  3. any of these 12 rows at p < 0.001;
  4. any of 10 symmetry tests of the SM events at p < 0.001;
  5. the single-W parameters against LO at p < 0.001 (boosted: the hadronic W's 8 top-frame parameters, the
     leptonic W's ρ₀₀ and Δ, and the Legendre moments l = 3..8 of both, which vanish for any spin-1 decay;
     resolved: all 16 in both frames and the Legendre moments);
  6. boosted against resolved cut offline at pT(W_had) > 180 GeV: 12 vectors (8 slope rows, 4 means), each at
     p < 0.001; the only test of the parts that are not nulls.
  False alarms at most 8.7% for the two samples; at 4M a spurious T-even slope of 1.2–3.6 × 10⁻⁴ (gg) or
  4.2–8.7 × 10⁻⁴ (qq̄) is detected with 90% probability, and a shift of 0.0043 of one W's ρ₀₀. Open and decided
  by item 6: the CP-odd part of the C_tWIm slope in gg, top frame, differs between three samples of the same
  physics (p 0.007). Planted defects: `tests/test_cpoddNull.py`, `tests/test_singleW.py`.
- **Null.** Reseed minus nominal by LHE chunk: pulls of width 1. Planted defect: an unpaired bootstrap.
  H0r against H0 (100 chunks), written before it runs: per-chunk pulls of width 1 (rms within the null band) and
  zero shift of every parameter of the nominal set; for Re D, σ ≈ 0.010 (lead's estimate) and expected shift 0. Re D
  is the one parameter named in advance, so it has no trial factor: a Re D pull beyond 2σ, or beyond 3σ when
  combined with the pilot's −0.049 ± 0.016 (h40, `pilot_shower.md` 5.6), is investigated before any Herwig number
  is quoted; for every other parameter the threshold is 3σ.
- **Stable particles.** Identical lists of stable species in the Pythia and Herwig files (Vincia with tier 2).

### 4.6 Reuse
`vpolgen`, `vpolhepmc`, `submit_templates.py`, `vg_cards.py`, `submit_vg.py`, `records.py` (`lheMap`, `checkPairing`,
`shiftWithError`), `slim_records.py`, `singleW.py`. New code in `analysis/studies/vpol/` (library, tested): the
particle writer and reader, a per-event time limit, the LHE filter and event-id pass, the standalone EFT check (from the
tested prototype of `answers_hardprocess.md` §6), the weight checks of `vibegraph_checks.md`, the Herwig weight
reader.

### 4.7 Steps, and what each can claim
Event counts are events passing the hard-process W cut.
- **Step 1: tier 1 at 4M, for the boosted and for the resolved sample.** Boosted: σ of a ρ₀₀ shift 0.004 for
  every row. Enough to start work and to see the large
  effects (0.016, 0.03); a measured zero is bounded at 0.008, and only about 40% of the rows without a true
  effect get a bound below 0.01.
  Resolved: no estimator has been benchmarked there; step 1 measures its error scale.
- **Step 2: tier 1 extended as needed** (user: scale up after the studies on the 4M; held by the user since
  2026-12-16 until there is a clear need; step 1 measured σ(ρ₀₀) 0.0038 at 4M and projects 0.0021–0.0022 at 12M). For the boosted sample 12M
  gives σ 0.0023, the target of section 1 for ρ₀₀ from the one-point set; whether that is enough for the other
  parameters and estimator sets, and what the resolved sample needs, is decided by pilot 5.6 and by step 1
  itself. Extensions add files; nothing is rewritten.
- **Tier 2** after step 1 is read, at the size the target needs (12M unless pilot 5.6 changes the error scale).
- A systematic total uses only rows at the target size.

## 5. Pilots
Run before step 1, except 5.4, which belongs to tier 2: results in `shower_production/pilot_lhe.md` (5.1, 5.5) and
`pilot_shower.md` (5.2, 5.3, 5.6). The definitions stay as the reference the code cites.
1. **Production LHE.** The EFT-model grid with `htjmin = 180`, `use_syst = T` and NNPDF3.1 integrated to
   convergence (about 6 CPU-hours; so far only the SM-diagram grid is converged and the EFT one is taken to have
   the same efficiency); then 200k passing events with all weights: ρ against LO with `singleW.py`, the weight
   checks of 4.5, line order, repeated records, CPU and size per event on several nodes (the same job varied by
   1.8 between nodes); every passing event has htj ≥ pT(W_had), and the lowest pT(q) and ΔR(q, q′) reach below
   20 GeV and 0.4 (planted defect: `cut_decays = T`); the symmetry nulls of 4.5. The restricted-model grids of E2
   and E3: efficiency, CPU, and their equality with the full model per event (only E1 is measured).
2. **Format.** The known-answer test of 4.5; one pilot job per generator, read back in the coffea container; the
   number and size of the particles beyond |η| = 6; the precision and size of the production vertex.
3. **Weights.** The nominal's weight groups listed and matched to names; N_eff/N per group on 400k; Herwig's
   shower-scale weights against a small explicit run (do they cover the t and W decay showers).
4. **Cards that have not run as they will** (before tier 2; none is in tier 1). Vincia with its default tune;
   Herwig Plain reconnection with CH3 parameters; the TheP8I tune mapping (unverified: `CRmode 1`, `CRlambdaForm` at its
   default, the paper's μ² mapped to `InvRadius`, the evolution scheme, which the paper does not state, and the
   tune's PDF, CT14LO, against ours), against the tune paper's own validation plots.
5. **EFT weights and dedicated samples.** The checks of 4.5, and an injected truth at the hard process, 100k events
   each, in which the predicted differences are required and nothing else is allowed: the cross section of each
   E sample equals the nominal's mean weight at that point times the width factor (0.7724 ± 0.0023 against
   0.7734 in the test at C_tG = 1; an SM sample fails by 23%); E1 shows the colour-flow shift of 0.017 in the
   outer cos θ* bins (about 7σ); E3 moves ρ₀₀
   by about +0.064 (linear +0.061 and the quadratic term), has the narrower top line shape of Γ_t = 1.114 GeV
   against 1.32 in the reweighted nominal (a required difference: the reason E3 exists), and its rate carries
   the width factor 1.4032 (the squared ratio of the cards' top widths, `vg_cards.widthFactor`; 1.404 from the rounded 1.32 and 1.114); ρ, m_tt̄ and pT(t) otherwise agree with the reweighted nominal. Planted defects: a grid
   without the EFT diagrams; the coefficient at 0.5.
6. **Error scale.** Nominal and reseed at 400k on the production LHE: σ per event for every parameter and
   estimator set against the 0.004-at-4M assumption; a Herwig row against H0; and the open point of `answers_herwig.md` (its reseed
   pulls of rms 1.9 on the one-point moment, against 1.06 in our benchmark) resolved with `shiftWithError`.

## 6. Budget [E]
Per event, on a worker: Pythia 25 ms (nominal with weights 50, CR tunes 55), Vincia 335, Herwig 290–600 (dipole
1100), records 25; vibegraph with all weights 0.74–1.27 s per event passing the W cut (boosted) and 0.22 s per
event (inclusive); a dedicated EFT sample 0.15–0.27 s per passing event (one point measured, on the login node,
scaled by the measured factor 3.6).
| Item | Samples | CPU-hours | EOS, quantised |
|---|---|---|---|
| pilots | — | 160 | 20 GB scratch |
| boosted LHE, 4M passing, with the 86 + 211 weights | 1 | 820–1 410 | 10 GB |
| tier 1, step 1 (4M): 9 Pythia, 2 Herwig | 11 | 340 + 1 550–1 900 | 0.21 TB |
| records of step 1 | 11 | 310 | 0.12 TB |
| boosted step 1, pilots included | 11 | 3 200–4 100 | 0.35 TB |
| resolved category, tier 1 at 4M inclusive (no generation cut, no W filter), LHE (240) and records included | 11 | 2 450–2 800 | 0.35 TB |
| dedicated EFT samples E1 and E3, 4M each, boosted (generation to be taken from the pilot; E2's first chunk ran at 0.02 s per event), nominal shower and records 60 each; the E2 pair at 400k (about 15) | 3 | 300–750 | 0.07 TB |
| **step 1 total** | 25 | **5 950–7 650** | **0.8 TB** |
| step 2, if to 12M: 8M more, boosted (resolved: 5 000–5 800; the EFT samples are not extended) | 11 | 6 000–7 900 | 0.7 TB |
| tier 2 at 12M, boosted: 16 Pythia, 2 Vincia, 11 Herwig, 1 Powheg (with [E] 100–200 for hvq and the MadSpin decays with the pre-filter) | 30 | 17 500–29 500 | 2.6 TB |

Herwig is about half of the tier-1 CPU (the dipole shower alone 1 200 CPU-hours per 4M). The resolved event counts
of step 2 are placeholders equal to the boosted ones until its error scale is measured. `eosquota` is checked before
each step.

**Used by step 1** (journal 2026-12-12 to 2026-12-16; `pilot_shower.md`): about 6 300 CPU-h in all (LHE boosted
about 1 400, resolved, E1 and E3 about 500; showers and records: Pythia boosted 607, Herwig boosted about 1 430,
resolved and E 2 198; pilots 122), some of them the projections at submission. EOS about 1.1 TB [my sum of the
`pilot_shower.md` figures], of which about 0.24 TB are the shower jobs' record tars, kept until the user decides.

## 7. Decisions that are the user's
Settled by the user (2026-12-11): the tier-1 list (3.1; explicit FSR runs deferred to tier 2); the hard process
(vibegraph for everything, its validations being clean) with dedicated EFT samples in the 4M tier-1 run; the 86
EFT hypotheses (the full polynomial is not cheap); 4M first, then scale up as the studies on it say; the full
tier 1 on the resolved category; hadronisation reruns in tier 2; ISR off and MPI off in tier 3; quantised
particles; NNPDF4.0 and PDF4LHC21 as further weight sets; the faulty Herwig records are replaced by this
production, not regenerated before; no higher-order decay weight at generation (it is a function of the
hard-process cos θ* of each W, which every record holds). The plan was approved by the user on 2026-12-11 ("go for
the main plan").

Later (`Vpol_tt_semi_QUESTIONS.md`): E1 and E3 at the higher cost (2026-12-15); step 2 held until there is a clear
need (2026-12-16); the P1 − P0 Re D difference replicated at half size (`step1_read.md` §4) and H0 and H1 as two
shower alternatives to P0 (2026-12-17).

Still the user's: step 2; tier 2, including whether the NLO production (Powheg hvq with MadSpin decays, 3.2) is a
tier-2 sample or more; deletion of the record tars and the LHE pilot chunks.

Also settled (user, 2026-12-11, after the rewrite for vibegraph): the cost of the vibegraph route (step 1 at
5 950–7 650 CPU-hours); the three EFT points of E1–E3; the group EOS area for the files ("room for a few TB of
quantized data"); the Herwig authors' tunes (the 7.3.0 default tune for H0 and the dipole tune for H1; the
CMS-like CH3 card stays a tier-2 comparison); contact with the Herwig authors is the user's own
(`shower_production/herwig_bug_note.md`; nothing has been sent).

## 8. Order of work
Done: user approval → design check of the writer, format and LHE chain → pilots of section 5 → LHE production →
nominal pilot job, inspected → step 1 → read against 4.4 (`step1_read.md`). Left: step 2 and tier 2, when the
user decides. The note and WP3–WP6 use the step-1 files.
