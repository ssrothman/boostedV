# Next-step ideas (Vpol_tt_semi)

Ideas for after the current plan (`planning/Vpol_tt_semi_plan.md`, WP3–WP7) is complete, to be revisited with the
user then (user, 2026-12-16). Nothing here is approved or running. Costs are estimates; [I] marks an inference.

## Contents
- [Precision levers](#precision-levers)
- [Shower modelling](#shower-modelling)
- [Hard process and generators](#hard-process-and-generators)
- [Detector level and backgrounds](#detector-level-and-backgrounds)
- [Housekeeping](#housekeeping)

## Precision levers
1. **Wider-cone W candidate.** At parton level the in-jet cone of 0.8 keeps a per-event ρ₀₀ information ratio of 0.24
   (78% of the W); cone 1.2 gives 0.50 (91%), cone 1.5 gives 0.65 (94%); resolved (both quarks above 30 GeV) only 0.29,
   because the soft quark of |cos θ*| → 1 falls below threshold. The boosted in-jet measurement uses about 10% of the
   parton ρ₀₀ information in 200–450 GeV (WP3 B, `planning/wp3.md`). Whether the gain survives ISR, the underlying
   event and b radiation is unknown [I]. Cheap first test: ε and I_bound/I_parton on the existing `_wide.npz` regions
   (R = 1.0, 1.2, 1.5 about the AK8 axis); a candidate centred on the W direction needs new records.
2. **Step 2 of the boosted shower production (12M per sample).** Held by the user on 2026-12-16. σ(ρ₀₀) of a paired
   shift 0.0038 at 4M → about 0.0022 at 12M (`planning/shower_production/step1_read.md`).
3. **Resolved sample size.** The resolved paired shift has σ ≈ 0.0080 at 4M in 100–200 GeV (WP3 A pilot); 0.0025 needs
   about 42M per sample (20–75M).

## Shower modelling
4. **D2 replication of the P1 − P0 Re D deviation (−3.1σ)**, and with it one configuration for nominal and variations
   (whether running the weight block in P0 alone shifts it). About 188 CPU-h and 74 GB at full size, about 100 CPU-h
   and 37 GB at half size (step1_read.md).
5. **Herwig dipole in the systematics**, after the dipole study (`planning/shower_production/herwig_dipole.md`) has a
   mechanism; if the frame-dependent recoil is confirmed on events, a note to the Herwig authors (draft for the user).
6. **Generation test of the template-vs-tier-1 dipole difference**, if the fold of the dipole study does not settle it:
   38–77 CPU-h per setting for 3σ (design review, item 7).
7. **FSR dependence without the mass window** (QUESTIONS 11): the tier-1 showered FSR variations may answer it without
   a new production [I].
8. **Pythia recoil default of the nominal** (QUESTIONS 13, WP3c): confirm the GEN release of Summer24 and decide on the
   option-1 nominal.
9. **Tier-2 NLO shower samples** (plan, tier 2).

## Hard process and generators
10. **MadEvent decay-chain artifact**: about 6M MadSpin-decayed events (LHE only) to settle it and the open witness mode.
11. **Powheg off-shell follow-up** (on-shell against off-shell ρ_wrong; keeps `powheg_decay` on NFS).
12. **Dedicated EFT sample E2 (cQj11)**: colour flow of contact diagrams; options drop, assign the singlet flow, or keep
    as a restricted-model check (QUESTIONS, 2026-12-11).
13. **Higher-order decay weight** in cos θ*, computable from the stored hard-process decay angles.

## Detector level and backgrounds
14. **Full-simulation scale-out** (QUESTIONS 4), **QCD multijet** (QUESTIONS 8), **Mtt-700to1000 cross section**
    (QUESTIONS 9), **foundation systematics** (QUESTIONS 12).

## Housekeeping
15. **EOS cleanup** (user's word needed): step-2 tars, about 15 old-join result files in the user area, old LHE pilots.
16. **NFS scratch**: the 12-09 diagnostic samples, the D1 showers (1.5 GB), and the inputs of `make_smeft.py` and
    `make_states.py` that live only in `scratch_claude/` (to be moved to a durable place before the note is final).
