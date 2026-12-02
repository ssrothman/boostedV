# Vpol: questions for the user

Questions that came up during the autonomous Vpol study. Each says what is done meanwhile, so the study is not blocked.
Remove an item once it is answered and record the answer in `Vpol_JOURNAL.md`.

## Contents
- [Open](#open)

## Open
1. **The plan** (`planning/Vpol_plan.md`) was written and started without a review (user asked for autonomous work).
   Meanwhile: followed as written; please review the step order and the channel priorities.
2. **Literature pipeline.** The literature skill wants your OK per extraction batch; to avoid blocking, I read the few
   sources directly and quote only checked locations (`Vpol_JOURNAL.md`). Meanwhile: no `lit-extractor` notes; say if you
   want the full pipeline run for the Vpol citations.
3. **EOS space for a reco production.** User EOS is at 94% (1.89/2.00 TB) and the lpcpfnano group node at 97%
   (340/350 TB, of which srothman 24.2 TB). A Vpol reco production (charge-weighted E1C, W(ℓν)+V, tt̄) would need a few
   hundred GB at most. Meanwhile: reco-level work reuses the existing ZX_careful step-6b NANO (energy-weighted E1C,
   Z(ℓℓ)+V); before any new production I will size it and keep it under ~300 GB. Can old productions be deleted?
4. **FSR systematic.** The Pythia FSR scale variation (×2, ×½) shifts ρ00 by ≈ 0.02, the leading systematic in most
   channels. A core cut on the constituents (θ < 2√M2) reduces it by ~40% at ~15% statistical cost. Meanwhile the AN
   uses all constituents and quotes the full shift; should the ×2 variation be the convention here, and is an in-situ
   constraint (jet mass, E1C radial profile) in scope?
