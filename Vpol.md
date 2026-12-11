# Vpol: polarization and spin-density matrix of boosted hadronic vector bosons

**Frozen 2026-12-02.** Continued as Vpol_tt_semi (`Vpol_tt_semi.md`); the AN `notes/Vpol_AN/` is no longer edited.

Feasibility study: which parts of the spin-density matrix ρ of a boosted V → qq̄ (V = W, Z) in an AK8 jet can be
extracted from lab-frame one-point energy correlators (E1C), energy- and charge-weighted, in which final states, with
what precision and systematics. Details, numbers and plots: the AN `notes/Vpol_AN/`. Plan: `planning/Vpol_plan.md`.
Questions waiting for the user: `Vpol_QUESTIONS.md`. Journal: `Vpol_JOURNAL.md`.

## Contents
- [Scope](#scope)
- [Conventions](#conventions)
- [Steps](#steps)

## Scope
Set by the user (2026-12-01):
- Final states to consider: Z(ℓℓ)+V(qq), W(ℓν)+V(qq), γ+V(qq), jet+V(qq), VBS Z(ℓℓ)+V(qq), VBS W(ℓν)+V(qq), tt̄
  semileptonic, tt̄ fully hadronic.
- Topics: (1) event selection for high-purity V jets; (2) estimators of the V direction and momentum; (3) lab-frame E1C,
  energy- and charge-weighted; (4) extraction of ρ from them; (5) systematic uncertainties; (6) jets not from the boson
  (non-boson jets in signal events, QCD jets in background) and their uncertainty.
- Which ρ is feasible is a result of the study, not an input: full 3×3, diagonal, diagonal + parity-even off-diagonal,
  joint (diboson) ρ, joint diagonal.
- Samples: official Run 3 MiniAOD (reco) and private generator-level samples (polarized templates, closure).
- Batch submission (CRAB, condor) is allowed without asking, except unusually large productions; outputs go to
  `/store/user/srothman` or `/store/group/lpcpfnano/srothman`. Use only the minimal resources needed, and never
  exhaust the storage quota of the group space (user, 2026-12-01): check the free quota before each production.
  On 2026-12-01: user space 1.89 of 2.00 TB; group quota node `store/user/lpcpfnano` 340 of 350 TB (srothman 24.2
  TB). Generator-level outputs stay on `/uscms_data/d3/srothman/vpolgen` (NFS).

## Conventions
- Production configs `simulation/configs/Vpol_<step>.yaml`, manifests `simulation/production/samples_Vpol_<step>.yaml`;
  studies under `analysis/studies/vpol/`; AN scripts `notes/Vpol_AN/make_*.py`.
- Helicity frame of the hadronic V unless stated: z along the V momentum in the lab, x in the plane of z and the beam
  (definition and alternatives: AN Section "Formalism").
- Truth ρ from the generator decay quarks (`bvana.spin`), q/q̄ assigned by the generator record.

## Steps
| Step | Content | Status | Production | Results |
|---|---|---|---|---|
| 0 | Setup: branch `study/vpol`, files, AN skeleton | done | — | — |
| 1 | Formalism: E1C moment estimators, acceptance-aware extraction (`bvana.polar`, tests) | done | — | AN Sec. 2 |
| 2 | Generator-level samples, all eight final states + backgrounds + polarized + tune variations | done | `/uscms_data/d3/srothman/vpolgen` (not on EOS) | AN Sec. 3 |
| 3 | Truth ρ, estimators and axes, extraction precision, joint fractions | done | gen | AN Secs. 4–6 |
| 4 | Selection, purity, backgrounds (gen); Z(ℓℓ)+V with ParticleNet (full sim) | done | gen; ZX_careful step 6b | AN Secs. 7–8 |
| 5 | Systematics: shower, tunes, Herwig, production model, polarized closure, detector | done | gen; step 6b | AN Sec. 9 |
| 6 | Feasibility summary; independent review and fixes | done | — | AN Sec. 10 |
| 7 | Review round 1 (`notes/Vpol_AN/human-review-1.md`): estimator variants, validation, taggers, sidebands, FSR/CR constraints, t→W, neutrino | done | gen (new staged ZZ, tt̄ CR2/reseed/Herwig) | AN v2 |
