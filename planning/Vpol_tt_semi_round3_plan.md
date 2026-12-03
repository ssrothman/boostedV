# Vpol_tt_semi, review round 3: plan

Source: `notes/Vpol_tt_semi_AN/human-review-3.md`. Deleted once implemented; outcomes go to `Vpol_tt_semi_JOURNAL.md`.

## 0. Process (skills, CLAUDE.md, agents) — first, so the rest of the round uses it
1. **Definition of done** (CLAUDE.md, *Behavior*): a round ends only when every in-scope item that needs no decision is
   finished: bugs are fixed or worked around, never only documented; in-flight jobs are waited for and used. Exceptions:
   a finding that changes direction or makes the remaining work moot.
2. **Independent substance review as the standard loop** (CLAUDE.md, *Development workflow*; `reviewer` agent): every
   work package of results ends with a fresh-context `reviewer` pass over its code *and its numbers*, with fix/re-review
   until clean. The reviewer's checklist gains a *plausibility* item: results that contradict expectation (a finite
   precision without information, non-flat residuals, closure off by > 2σ, a "pure" sample that is not pure) are bugs
   until shown otherwise.
3. **Reader review of the AN** (new agent `an-reader`): a fresh agent that sees only the AN source/PDF (no code, journal,
   or plan), reads it as a skeptical external expert, and reports: forward references, symbols or methods used before
   being defined, results before their selection/method, opaque or telegraphic prose, unsupported claims, lists of tests
   separated from their results. Separate from the substance review because a reader who knows the code cannot see what
   the text fails to explain.
4. **an-writing skill**: new *Structure* and *Pedagogy* rules (dependency order, no forward references for facts the
   text relies on, AN length is not a constraint, full sentences, define-motivate-do-result-interpret, interleave each
   test with its result, no "review item" labels, no narration of failed attempts or bugs, percentages for fractions);
   *Evidence standard* (convince a skeptical third party; closure means consistent with zero at a precision well below
   the measurement's, tested with independent samples and a pull distribution, not "within 3σ"); a review cycle = draft →
   `reviewer` → `an-reader` → fix → build → report.

## 1. Foundations that must be exact (Sections 2–4 of the old AN)
1. **Polarized samples**: find why ρ00(W0) = 0.992 ± 0.002 ≠ 1. Check at LHE level (no shower), in MadGraph's own frame,
   with large statistics; then after shower (Pythia recoil of b-quark FSR against the W changes the W momentum, a
   candidate). Target: exact purity where it must be exact, an explained and quantified shift where physics causes it.
2. **Herwig truth bug** (`vpolhepmc` decay-quark assignment): fix, rerun Herwig records, redo Herwig comparisons.
3. **Spin correlations in the shower** (Pythia, Herwig): whether the W decay → shower passes spin information; switch on/off.
4. **Closure**: the 2.8–3σ residuals (polarized samples, method closure) are debugged to closure or to a cause.

## 2. Suspected bugs in the methods
1. Finite precision of the odd parameters with no-information (permuted) charge: find the bug (noise slope of the
   response? leakage via the even parts? fitting a noise Jacobian).
2. Non-flat residuals (old 7.2) and closure failures (old 7.4).
3. A no-information check for the energy flow too (estimators from shuffled angles).
4. Generalisation of the learned observables (train/test split, other samples).
5. Source of the transverse-sample extraction bias and mitigations (binning in the production variables, local weights).

## 3. Physics content
1. Formalism: compare with Gao et al. (appendix; a_E, rank-0/rank-2 charge flux); interpretation of each parameter
   (spin orientation, interference, symmetries, T-odd/absorptive phases, quantum information); the joint matrix; CP
   relation between W⁺ and W⁻ and whether it simplifies the design; goals (a) 8 hadronic, (b) 8 leptonic, (c) 80 joint
   (8 + 8 + 64 = 80: equivalent, quoted separately with covariances).
2. Estimators: E1C definitions where used; 1D distributions of the estimators; distributions before/after shower with
   shower variations; estimator-vs-truth at parton / shower / hadron / detector level in W-pT bins with y = x; a P̂2 cut;
   a preferred even variant (pT weights, minimum pT, all particles, 3D vs (η, φ)) and odd variant; alternative x̂ axis
   (b-quark direction); |η| binning.
3. Method section before its use: moments, required properties, why linear in ρ (expectation of any function of Ω is
   linear in ρ because W_ρ is linear in ρ), response, fit; template fits of estimator distributions as a method.
4. Selection before all results: gen-level selection mirroring reco (kinematic and possibly decay-angle cuts at truth
   level); leading-jet purity with a b-veto; single top; W- and top-mass constraints; uncontained jets as a background
   category.
5. Measurement plan with the hadronic W as a measurement (calibration with the leptonic W as a cross-check/constraint).

## 4. Productions and inputs
1. Finish the in-flight pilot samples (DY, t-channel, high-pT W+jets, m_tt slice) and the Herwig ext1 records; detector-level
   merged regime.
2. brilcalc: install and try (approved).
3. Cross-section list for the next scale-out (for the user).

## 5. New AN outline (restructured; each section uses only earlier ones)
1 Introduction and goals · 2 Spin density matrices (formalism, interpretation, joint, W⁺/W⁻, Gao et al.) · 3 Simulation
(generation, polarized samples and their exactness, shower spin treatment, Herwig, full sim) · 4 Event selection (gen
and reco, purity, backgrounds, containment) · 5 Truth polarization in the selected phase space · 6 Measurement method
(user: the method comes before or with the estimators): moments, required properties, linearity in ρ, response by
reweighting and its validation, fit · 7 Estimators (E1C definitions, distributions, shower/hadronisation/detector stages,
variants, choice) · 8 Extraction methods compared (moments, templates, likelihood, learned observables, no-information
checks, closure) · 9 Precision: single W, leptonic W, joint 80 · 9 Merged regime · 10 Systematics · 11 Measurement plan · appendices.
