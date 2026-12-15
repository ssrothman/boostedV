# Higher-order decays and the hadronic-W response: findings and plan

Status: proposal of 2026-12-15, not yet confirmed. The evidence (paper locations, code paths, tests) is in
`Vpol_tt_semi_JOURNAL.md`, entry 2026-12-15. This file is deleted when the plan is done; results go to the journal.

## Contents
- [1 Question](#1-question)
- [2 What we learned](#2-what-we-learned)
- [3 What we do not know](#3-what-we-do-not-know)
- [4 Plan](#4-plan)
- [5 Budget](#5-budget)
- [6 Decisions for the user](#6-decisions-for-the-user)

## 1 Question
Can we simulate semileptonic tt̄ with NLO (or better) QCD corrections in the decays, in particular W→qq̄, and does it
matter for the measured ρ of the hadronic W?

Why it matters: the shower model dominates the uncertainty budget (σ(ρ00) = 0.096, AN `tab:budget`). Switching off
Pythia's matrix-element corrections (MECs) shifts the fitted ρ00 by −0.039 ± 0.004 while the truth moves by
+0.0012 against +0.0014 nominal (AN `app_recoil`, `numbers_recoil.tex`). So the first emission in the decays drives
the response. Our truth is the hard-process ρ, which the W decay cannot change (the W is a colour singlet and its
momentum is q + q̄ + g); higher-order decays act on the response only.

Our nominal generator-level samples are LO MadGraph with MadSpin decays and Pythia 8.317 CP5 (`gen/make_lhe.py`,
`gen/vpolgen.cc`). The full-sim samples are CMS POWHEG `hvq` + Pythia (`TTtoLNu2Q`, RunIII2024Summer24).

## 2 What we learned

### 2.1 Generators
| | CMS `hvq` | `ttb_NLO_dec` | bb4l / bb4l-sl | `ttJ_MiNNLO` | MG5_aMC 3.6.4 |
|---|---|---|---|---|---|
| Production | NLO QCD, on-shell | NLO QCD, narrow-width approx. | NLO QCD, full off-shell 2→6, resonance-aware | NNLO QCD (NLO for tt̄+jet) | NLO QCD; NLO EW fixed order only |
| Decays | LO | NLO in t→bW and W→qq̄ (`allrad`) | NLO; W→qq̄ added by a plugin, virtual as a constant BR factor | LO | LO (MadSpin) |
| Spin correlations | Approximate (FLMW) | Exact | Exact | Approximate (FLMW, as hvq) | LO, exact (MadSpin) |
| EW production (γ*/Z, t-channel W, γg) | No | No | No | No | No by default; LO with `QED<=2` |
| Off-shell | Breit-Wigner + reshuffle | LO reweighting incl. non-resonant | Exact at NLO | On-shell default; hvq algorithm optional | Breit-Wigner (MadSpin) |
| Radiation in decays | Shower (MECs) | POWHEG per resonance + veto hook | POWHEG per resonance + veto hook | Shower (MECs) | Shower (MECs) |
| Availability | CMS Run 3 gridpacks | Public svn; LCG library only; CMS 2017 dilepton gridpacks; `PowhegResHook` in CMSSW 15_0 | bb4l public (dilepton); bb4l-sl not in public svn | Public svn; no CMS gridpack (ATLAS adopted it) | LCG_109 |

Details that matter for a comparison:
- `ttb_NLO_dec` with `nlowhich 1` (decay radiation off) differs from hvq in more than the spin correlations: exact LO
  correlations at NLO-production accuracy, full LO off-shell reweighting (cross section about 5% higher), scale
  √(m_T,t·m_T,t̄) vs m_T,t, internal NLO Γt, hard-coded M_W, Γ_W and CKM. Trap: `allrad` defaults to 1 and the
  code exits unless `nlowhich 0`, so `nlowhich 1` needs `allrad 0`.
- MG5_aMC cannot provide NLO decays: decay processes run only at fixed order, NLO decay chains are refused, and
  polarized NLO processes are refused (all tested). Its fixed-order W→qq̄ width passes the known answer
  (Γ_NLO/Γ_LO = 1.0380 ± 0.0005 vs 1 + αs/π = 1.0384). A two-piece MG5 bolt-on is therefore not possible.
- NNLO: no generator has NNLO (or NNLO production with NLO) in the W decay. Fixed-order NNLO with NNLO decays exists
  for dilepton only. The bolt-on precedent `h_bbg` (NNLO+PS H→bb̄) works only because the Higgs is a scalar.

### 2.2 Decay radiation and shower MECs
- With POWHEG's hardest decay emission, the MECs act only on later emissions, and the sensitivity drops (bb4l-sl: a few
  per mille against −2.5% for hvq + Wt).
- With hvq, Pythia and Herwig MECs are treated as equivalent to an NLO decay up to normalisation.
- Not understood by the authors: `ttb_NLO_dec` `allrad` remains MEC-sensitive; Herwig's POWHEG and MEC options differ;
  Herwig's two veto classes differ by 200 MeV in the top-mass observable; Pythia and Herwig differ more than any
  generator change.
- All published studies use top-mass and dilepton observables. None studies W→qq̄ jet substructure or polarization.
- Inference: Pythia's decay MECs depend only on the energy fractions (x1, x2, r) and so cannot depend on the W
  polarization. The O(αs) decay corrections do change the polarized W angular distribution: for massless quarks,
  convexity −6 to −8% and A_FB −1.5% (Groote–Körner–Tuvike, 1204.5295 p. 23).

### 2.3 Further options found
- Herwig `ShowerHandler:HardEmission POWHEG`: hardest decay emission, LO normalisation; t→bWg spin-averaged; whether the
  SM W→qq̄ path uses spin-correlated amplitudes is unverified.
- Vincia helicity shower: needs Born helicities (MadSpin writes them); tree-level MECs not implemented.
- Known answers: NNLO top-decay helicity fractions 0.687(5) / 0.311(5) / 0.0017(1) (1005.2625, top rest frame);
  O(αs) polarized W→qq̄ decay functions (1204.5295).
- CMS DCTR reweighting of full-sim samples to another generator (tried for NLO→NNLO tt̄).

## 3 What we do not know
1. Whether the setups we use (LO + Pythia MECs, Herwig MEC/POWHEG, Vincia) reproduce the O(αs) angular coefficients of
   a polarized W→qq̄ decay. Settled by WP1.
2. How much NLO decays move the response, i.e. the fitted ρ00 at fixed truth. Settled by WP3.
3. Whether the residual MEC sensitivity with `allrad` is small for our observable. Settled by WP3.
4. How much the order of the t→bW decay moves the lab-frame truth ρ. Settled by WP4.

## 4 Plan
Order: WP1 first, because it decides whether WP2–WP3 are needed. WP4 is independent.

### WP1 Known-answer test of polarized W→qq̄ at O(αs)
- *Definition:* W bosons of fixed helicity λ ∈ {0, ±1} at rest, decaying to ud̄. Observable: the polar-angle distribution
  of the quark (flavour-tagged at parton level) about the polarization axis, inclusive over gluon emission, summarised
  by the normalised angular coefficients (A_FB and the convexity, as defined in 1204.5295 eqs. 2–4). Setups:
  (a) Pythia 8.317 shower stopped after the first emission in the W decay (a user hook that vetoes later
  emissions), MECs on; (b) the same, MECs off; (c) Herwig 7, MEC;
  (d) Herwig 7, `HardEmission POWHEG`; (e) Vincia with helicity shower; (f) LO, no emission.
  W source: MadGraph polarized W samples (our WP3 infrastructure from round 4), or a single-W input built by
  `make_lhe.py`.
- *Prediction:* (f) reproduces the LO coefficients exactly. A setup that is right at O(αs) reproduces the
  1204.5295 massless values (convexity −6 to −8%, A_FB −1.5% vs LO). Inference: (a) does not, because its MECs are
  polarization-blind; (d) unknown.
- *Validation:* (f) equals the analytic LO distribution (limiting case). Planted defect: swap the helicity labels
  λ = 0 ↔ ±1, or flip the quark/antiquark assignment; the comparison must fail. A shower with the polarization
  removed (isotropic decay) must also fail.
- *Reuse:* `bvana/spin.py` (LO decay distribution, helicity angles). New: the O(αs) massless decay functions of
  1204.5295, in `bvana/spin.py`, with a unit test against the paper's numbers (Table 1 and p. 23). Thin script in
  `analysis/studies/vpol/gen/`.
- *Cost:* parton level, about 10⁶ decays per setup, minutes per setup on condor; no storage beyond histograms.

### WP2 `ttb_NLO_dec` for semileptonic tt̄ at 13.6 TeV
- *Definition:* build `pwhg_main` from the public POWHEG-BOX-V2 svn in the LCG_109 view, with a card aligned to the CMS
  2024 hvq card (m_t = 172.5, NNPDF3.1 325300, hdamp 250, `topdec`/`tbardec` semileptonic in both charge
  assignments). Two modes: `allrad 1`, and `nlowhich 1` + `allrad 0`. Port `PowhegResHook` (and the POWHEG emission
  veto) from CMSSW 15_0 into `vpolgen` behind a flag; Herwig only if a resonance veto is available (decision 3).
- *Prediction:* σ(nlowhich 1) about 5% above hvq for the same inputs (1412.1828 §4.3); W hadronic BR from eqs.
  2.1–2.4; event fraction with a POWHEG W-decay emission > 0 in `allrad` only.
- *Validation:* in `allrad` showers, no emission in any resonance above its POWHEG scale (planted defect: hook off → a
  non-zero fraction). LHE-level W decay angles for `nlowhich 1` agree with MadSpin LO at the same production
  kinematics. The Γt printed by the code matches the MCFM NLO width.
- *Reuse:* `gen/vpolgen.cc` (settings file and hooks), `gen/submit_vpolgen.py` (chunks, condor), `make_records.py`.
- *Cost:* grid generation and event speed unknown: measured in a pilot (one grid, 10⁵ events) before any batch.

### WP3 NLO decays and MECs on the response (2×2)
- *Definition:* ρ00, Re ρ+−, Re D fitted with the nominal response on four `ttb_NLO_dec` samples:
  {`allrad`, `nlowhich 1`} × {MECs on, off}, each 4M events, same selection as `make_recoil.py`. MEC on/off share LHE
  events (paired bootstrap); `allrad` vs `nlowhich 1` are independent samples (unpaired errors).
- *Prediction:* (i) `nlowhich 1` MEC on − off ≈ −0.039 ± 0.004 (our LO-MadGraph result), if the production model does
  not change the response; (ii) `allrad` MEC on − off much smaller than (i) (bb4l-sl precedent), unless the residual
  sensitivity of 1412.1828 shows up; (iii) `allrad` − `nlowhich 1`: unknown, calibrated by WP1's sign.
- *Validation:* reseed null test of an identical configuration (as for TTsemi_tmpl0) must give zero within the
  bootstrap error. Planted defect: run the MEC-off sample with the MEC-on label; the paired difference must vanish.
- *Reuse:* `notes/Vpol_tt_semi_AN/make_recoil.py` machinery (fitted shift, paired bootstrap), extended with the new
  variations; `make_estimators.selection`.
- *Cost:* 4 × 4M events. Showering and records at the cost of our existing 4M variations; storage about 4.6 GB per
  sample (EOS).

### WP4 Order of the top decay and the lab-frame truth
- *Definition:* reweight the hard-process events of the nominal 4M sample in cos θ* (top rest frame) from the
  generator's LO helicity fractions to the NNLO ones of 1005.2625; recompute the lab-helicity-frame truth ρ.
- *Prediction:* unknown in sign and size; bounded by the fraction change (0.687 vs LO).
- *Validation:* reweighting to the generator's own fractions leaves ρ unchanged (null). Planted defect: reweight to
  F0 = 1; the lab ρ00 must move toward its F0 = 1 limit.
- *Reuse:* `bvana/spin.py` (`helicityWeights`, frames). No new samples.
- *Cost:* local, minutes on existing records.

### Optional (decision 2)
- WP5: `ttJ_MiNNLO` semileptonic (NNLO production) vs hvq-like decays: the production effect on ρ00.
- WP6: DCTR reweighting of the full-sim hvq samples to the winner of WP3.
- WP7: ask the bb4l-sl authors for the semileptonic plugin (outward-facing).

### Review
Per CLAUDE.md, a fresh reviewer reads these method cards (design check) before code is written, and the results of
WP1–WP3 get a substance review before they enter the AN.

## 5 Budget
- WP1 and WP4: minutes of CPU each, no storage.
- WP2 pilot: one grid and 10⁵ events; the measured speed sets WP3's request.
- WP3: 4 samples × 4M events; storage about 18 GB on EOS. CPU to be quoted after the WP2 pilot, before submission.

## 6 Decisions for the user
1. Scope: run WP1 and WP4 now, and WP2–WP3 only if WP1 shows that the current setup misses the O(αs) polarized decay
   (recommended), or run all of them?
2. Optional work packages WP5–WP7: which, if any?
3. Herwig: limit the Herwig side to settings variations (WP1 (c)–(d)), or also seek the Herwig resonance-veto
   interface of 1801.03944?
4. Role of `ttb_NLO_dec` if it changes the response: a new systematic variation, or the new nominal for the response?
