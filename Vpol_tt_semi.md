# Vpol_tt_semi: W spin-density matrices in semileptonic tt̄

Feasibility study and proof of concept of a CMS Run 3 measurement, everything except unblinding. Measured:
- the spin-density matrix of the hadronic W (8 parameters), from lab-frame E1C of its AK8 jet;
- that of the leptonic W (8), from the charged lepton and the reconstructed neutrino;
- the joint WW matrix (80 = 8 + 8 + 64 correlations).

Imaginary parts are included, and each group has its full covariance. Successor of Vpol (`Vpol.md`,
`notes/Vpol_AN/`, frozen 2026-12-02). Details, numbers and plots are in the AN, `notes/Vpol_tt_semi_AN/`. Plan:
`planning/Vpol_tt_semi_plan.md`. Questions for the user: `Vpol_tt_semi_QUESTIONS.md`. Journal: `Vpol_tt_semi_JOURNAL.md`.

## Contents
- [Scope](#scope)
- [Conventions](#conventions)
- [Steps](#steps)

## Scope
Set by the user in `notes/Vpol_AN/human-review-2.md` and the answers of 2026-12-02:
- Reproduce the relevant Vpol studies in semileptonic tt̄.
- Design the full measurement for the best precision:
  - event selection;
  - background control and estimation;
  - systematic uncertainties with mitigations;
  - extraction (several approaches, compared on precision, robustness, systematics and MC dependence; a likelihood fit
    if it adds no large systematic).
- Include the fully merged regime (b inside the W jet's top jet).
- Luminosity target: Run 3 2022–2026 (2026 added 2026-12-04; 2025 and 2026 online luminosity per PPD). RunIII2024Summer24
  MC is the pilot; PPD recommends Summer24 MC for 2025 and 2026.
- Resources:
  - productions scale out gradually, starting with a dry run and a few per cent of a sample;
  - private generator-level MC wherever detector simulation is not needed;
  - never fill the EOS quota (check `eosquota`, `eosquota -g lpcpfnano` before submitting).
  - On 2026-12-02, after cleanup: user space 1.57 of 2.00 TB; group entry 20.8 TB (group node 97% of 350 TB).
  - Generator-level outputs: `/uscms_data/d3/srothman/vpolgen` (NFS, 200 GB quota) and, for the large samples (4M
    events per sample, user decision 2026-12-05), EOS `/store/user/srothman/vpolrecords` via xrootd; AN scripts that
    read them run on condor (`submit_an.py`).

## Conventions
- Production configs `simulation/configs/Vpol_tt_semi_<step>.yaml`, manifests
  `simulation/production/samples_Vpol_tt_semi_<step>.yaml`; studies under `analysis/studies/vpol/`; AN scripts
  `notes/Vpol_tt_semi_AN/scripts/make_*.py`.
- Each W in its lab helicity frame: z along the W in the lab, x in the plane of z and the beam, toward the beam on the
  W side (as in Vpol). Angles are those of the decay fermion: u for W⁺→ud̄, d for W⁻→dū, ν for W⁺→ℓ⁺ν, ℓ⁻ for
  W⁻→ℓ⁻ν̄ (AN, Formalism).
- Truth ρ from the generator decay products (`bvana.spin`).

## Steps
| Step | Content | Status | Production | Results |
|---|---|---|---|---|
| 0 | Setup: study files, AN copied from Vpol_AN (tt̄ ℓ+jets only), pointers | done | — | — |
| 1 | Review round 2: tt̄-only per W charge; reweighting validation (polarized samples), charge analysing powers, linearity, joint 80, extraction methods, merged regime, leptonic-W calibration, 2024 full-sim pilot | done (draft v1) | gen (TTsemi*, polarized chain, pt450, ext1 + reshowers); `20261202_vpolttsemi-pilot2` | AN v1 |
| 2 | Review round 3: Herwig truth, hard-process truth, exact (ME-weighted) polarized samples, debiased information with template statistics, containment, selection section, CP, x axis and \|η\| bins, methods comparison with closure, systematics on templates, two-sided leptonic test, luminosity, cross sections | done | gen templates tmpl0–5 (+ CP5-CR2, Herwig on tmpl0); pilot normalised | AN v2 |
| 3 | Review round 4: 4M-event templates and systematics, physical-region intervals, three topology categories, resolved regime, MadGraph weight truncation, shower recoil, hadronisation, background requirements, uncertainty budget | done (open: questions 4, 8, 9, 11–13 of the questions file) | gen tmpl0–9 r4 (4M), `TTsemi_incl0–9`, shower variations; pilot3 | AN v3 |
| 4 | Iteration five (`Vpol_tt_semi_step_5.md`): workflow upgrade, then a global pass (both W, WW correlations and entanglement, EEC benchmarking, BSM sensitivity, topologies, selection, rewritten AN) | workflow upgraded; plan approved 2026-12-09, in progress | — | — |
