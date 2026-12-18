# Vpol_tt_semi journal

Newest entries at the end. Earlier history: `Vpol_JOURNAL.md` (Vpol, frozen 2026-12-02).

## Contents
- [2026-12-02 Setup and review round 2](#2026-12-02-setup-and-review-round-2)
- [2026-12-02 WP4 full-sim pilot prepared](#2026-12-02-wp4-full-sim-pilot-prepared)
- [2026-12-03 Review round 3](#2026-12-03-review-round-3)
- [2026-12-03 Review round 3: agent reviews](#2026-12-03-review-round-3-agent-reviews)
- [2026-12-05 Review round 4](#2026-12-05-review-round-4)
- [2026-12-08 Round 4 closing reviews](#2026-12-08-round-4-closing-reviews)
- [2026-12-09 Iteration five: workflow upgrade](#2026-12-09-iteration-five-workflow-upgrade)
- [2026-12-09 Iteration five: plan, literature, W pair at the hard process](#2026-12-09-iteration-five-plan-literature-w-pair-at-the-hard-process)
- [2026-12-09 W pair: substance review, all null controls, generator diagnostics](#2026-12-09-w-pair-substance-review-all-null-controls-generator-diagnostics)
- [2026-12-11 Powheg hvq own decays: cause of the disagreement with LO](#2026-12-11-powheg-hvq-own-decays-cause-of-the-disagreement-with-lo)
- [2026-12-12 Shower production: LHE chain reviewed, pilots of the 4M generation submitted](#2026-12-12-shower-production-lhe-chain-reviewed-pilots-of-the-4m-generation-submitted)
- [2026-12-16 Correction: the C_tW slope prediction](#2026-12-16-correction-the-c_tw-slope-prediction)
- [2026-12-17 AN layout, figure rule, user decisions on the open list](#2026-12-17-an-layout-figure-rule-user-decisions-on-the-open-list)
- [2026-12-17 MG8 control pilot (SM-diagram vibegraph, boosted)](#2026-12-17-mg8-control-pilot-sm-diagram-vibegraph-boosted)
- [2026-12-17 WP4 cards A, B, D on the pilot (wp4b)](#2026-12-17-wp4-cards-a-b-d-on-the-pilot-wp4b)
- [2026-12-17 WP4 after the results review: conditional product test, witness plant (wp4b)](#2026-12-17-wp4-after-the-results-review-conditional-product-test-witness-plant-wp4b)
- [2026-12-17 Questions file and plans pruned (tidy)](#2026-12-17-questions-file-and-plans-pruned-tidy)
- [2026-12-17 Wider-cone W candidates: information and shower sensitivity (wide-cone)](#2026-12-17-wider-cone-w-candidates-information-and-shower-sensitivity-wide-cone)
- [2026-12-17 vibegraph checks: colour-flow pair, VG13 at 4M, electroweak-only sample (vg-checks)](#2026-12-17-vibegraph-checks-colour-flow-pair-vg13-at-4m-electroweak-only-sample-vg-checks)
- [2026-12-17 WP4 round 2: the 2026-12-17 productions, the open surprises, wide-cone backgrounds (wp4b)](#2026-12-17-wp4-round-2-the-2026-12-17-productions-the-open-surprises-wide-cone-backgrounds-wp4b)
- [2026-12-17 Reseed Re D surprise: D2 at half size (red-repl)](#2026-12-17-reseed-re-d-surprise-d2-at-half-size-red-repl)

## 2026-12-02 Setup and review round 2
User review `notes/Vpol_AN/human-review-2.md`: move to a tt̄ ℓ+jets–specific study with a new AN, copied from
Vpol_AN with the other channels dropped; keep the imaginary elements; measure W_had (8), W_lep (8) and joint (80 in total);
full covariances; merged-top regime; several extraction approaches. User answers 2026-12-02:
- EOS: deleted ZX_careful step6 + step6-recover (superseded by step6b), `crab/thresholds_Oct_27_2026`,
  `condor_production/{May_26,Jun_09}_2026` (3.7 TB; May_26 needed per-subdirectory `eos rm -r`, the tree exceeded
  the EOS query limit).
- MC: pilot first, scale out gradually; private gen MC where possible. Lumi: Run 3 including 2025.
- Joint: all 80 parameters ("35" was a typo).
- Plan accepted with changes (try several extraction approaches; experiment generally).

## 2026-12-02 WP4 full-sim pilot prepared
- Config `simulation/configs/Vpol_tt_semi_pilot.yaml`, manifest `simulation/production/samples_Vpol_tt_semi_pilot.yaml`
  (20 RunIII2024Summer24 samples, <= 2% of the files of each). Details, tests and local measurements:
  `simulation/JOURNAL.md` 2026-12-02. Two code changes were needed: the 2024 JEC `JetPhi` input (JetSetup) and the
  `selection.jetSkim` output filter.
- Per written event ~5–7 kB; TTtoLNu2Q writes 10% of its events (Mtt-700to1000 28%). Projections at the full nominal
  TTtoLNu2Q (484M events): ~48M written, ~300 GB; the pilot ~75 GB in all.
- Open: `Vpol_tt_semi_QUESTIONS.md` 2–3 (missing 2024 MET XY and high-pT muon corrections; skim choices).

- **Samples (gen, condor):** polarized tt̄ chains TTsemi_{W0,WT,chain} (MG5 `{0}`/`{T}`, user cut W_had pT > 180 GeV in
  dummy_cuts; σ 7.82 + 5.68 = 13.49 pb), TTsemi_pt450, TTsemi_ext1 (1.2M LHE, 375k ℓ+jets events) with CP5-CR2, reseed,
  Herwig reshowers; TTsemi reshowered with stage{LO,FSR,Had}, CP5up/down, CR1, CRoff, MPIoff. Records need 16–24 GB
  (8 GB jobs were killed). Long jobs on condor only (user rule).
- **Per W charge:** W⁺ (t) and W⁻ (t̄) have Δ ≈ ∓0.25; charge-pooled reweighting fakes odd-parameter sensitivity via the
  W⁺/W⁻ mixture (pooled jet-charge A(Δ) 0.125 vs 0.03–0.04 per charge). All odd-parameter work is per charge.
- **Charge analysing power:** parton level 1.00; jet charge 0.03–0.05; ideal charm ID 0.7 → subjet c tagging.
- **Linearity:** r²/η² 0.98 (P̂₂), 1.00 (cos2φ), 0.87 (D); slopes 0.5–0.77; the fit needs linearity in ρ only.
- **Joint 80 (bvana.joint):** basis B_a, dual functions, ratio-model GLS; tests with negative controls. Gen-level σ per
  100 fb⁻¹: even had 0.005–0.010, lep 0.002–0.008, odd had 0.02–0.03, correlations median 0.012 (7–9 > 3σ).
- **Reweighting (2.1):** identity exact in the decay angles; uniform reweighting keeps the production (χ² 10³ for top pT);
  closed-form local reweighting (W of an unpolarized top: diag(F) about the top-frame axis, ρ00^F via the axis angle)
  reproduces everything but the leptonic angle (spin correlations). Decay-only classifier AUC 0.502. Fit bias: W0 within
  1.5σ; WT 0.05–0.08 in ρ00 (10–15% of the change); pT binning does not help. An ML regression of ρ(Φ) failed (missed the
  top-frame orientation).
- **Methods:** linear moments robust; charge×energy-flow products improve Δ 1.7–3.4× (all 78 products: closure fails);
  binned likelihood only as good as its binning; learned optimal observables undertrained. Herwig shifts ρ00 by 0.07–0.15,
  odd parameters by O(1): the hadronic response must be calibrated in data → leptonic-W calibration (W⁺ of the top seen
  hadronically and leptonically in the two configurations); premise checked at gen level (χ² 28/16, open).
- **Merged (pT_t > 450):** 53% merged vs 16% resolved; W pair found 67%/92% (mass/ideal b tag); strong acceptance sculpting.
- **Full sim:** 2024 pilot config committed; dressing off (muon SF matching issue, question 4).
- Submitted 2026-12-02 as `20261202_vpolttsemi-pilot2` (178 condor jobs; the first tag was killed after a muon SF
  matching failure with FSR dressing, now `dressing: none`). First jobs: 6.8 ms CPU per input event, 4.1 kB per
  written event (WWtoLNu2Q). Projections: full nominal TTtoLNu2Q (484M events) ~0.9k CPU-h and ~250 GB; the pilot
  ~60–75 GB.

- **Independent review (reviewer agent) and fixes.** Math of bvana.joint/neutrino/spin and the local reweighting
  confirmed. Confirmed problems, fixed: (1) projected σ of the odd hadronic parameters sits at the template-noise floor
  (charge estimators permuted across jets give similar σ): jet charge, quadratic moments and the joint fit do not
  resolve them; only learned optimal observables are clearly below their floor. No-information rows added to
  make_charge (now on TTsemi_ext1), make_methods, make_joint_tt. (2) Joint correlation counts were MC noise of the
  truth: significance now against √(σ² + σ_MC²) on TTsemi_ext1: 1–2 of 64 above 3σ with E1C (8–10 with true angles).
  (3) Prose vs tables; typed numbers removed. (4) W0 reweighted to its measured frame-F ρ. Code: Fortran-order `start`
  in fitRatio, vacuous neutrino 'small' test (now mutation-checked), test `__main__` guards, joint.weightedMeanCov reuses
  polar.meanAndCov, make_merged correct-pair matching (records rerun), submit_records imports IMAGE.
- **Herwig truth record is broken** (found while checking the Herwig shifts): on the same LHE events, TTsemi_Herwig truth
  gives Δ = −0.028/+0.379 and ρ00 0.528/0.417 for W⁺/W⁻ against Pythia's ∓0.253 and 0.56: `vpolhepmc` does not follow
  the Pythia decay-quark convention. Truth-based Herwig comparisons are invalid (make_methods used them: Herwig ρ00
  "shift" 0.07–0.15 was this artefact); fit differences against the same-LHE Pythia sample are valid (make_systematics:
  Herwig δρ00 0.011, δRe D 0.046; make_methods now uses fit differences: shifts within MC errors). TTsemi_Herwig is also
  unfiltered (all-jets events; weights σL/N use the unfiltered N). To fix in vpolhepmc before Herwig truth is used.
- **Full-sim pilot (`20261202_vpolttsemi-pilot2`, 2024 MC, ~2% of files):** detector-level records with
  `analysis/studies/vpol/ttRecoRecords.py` on condor (`submit_ttreco.py`, ~6 s per NANO file). 1ℓ + AK8 + b tag (UParT M,
  outside) + m_SD 65–105: W-jet purity 0.67 among normalised processes (0.89 with GloParT W > 0.5); detector-level P̂₂ vs
  truth 0.86, leptonic cosθ reco vs gen 0.88; σ(ρ00) ≈ 0.013 per 100 fb⁻¹ per charge after the window. W+jets/DY
  cross sections missing (question 5). Added TTtoLNu2Q/TTto4Q cross sections to analysis/xsec.yaml.

## 2026-12-03 Review round 3
User review `notes/Vpol_tt_semi_AN/reviews/human-review-3.md`. Decisions: two-agent review flow (substance `reviewer` + reader
`an-reader`, committed a096f87); finish the pilot (no larger production), DY 400–600 merged without the 3 failed jobs;
AN restructured (method before/with the observables). brilcalc installed (brilws 3.9.4, ~/.local): 2022 34.8, 2023 28.3,
2024 109.9 fb⁻¹ (normtag_PHYSICS, golden JSONs pinned in notes/.../make_lumi.py).
- **Herwig truth fixed** (`vpolhepmc.cc` followMother): Herwig writes boson decay products with hard-process momenta
  after shower recoil; they are now moved with the boson by Pythia's single-boost convention (RotBstMatrix::bst; a first
  version used boost∘boost⁻¹ = boost + Wigner rotation, caught by the reviewer). vpolio.ttRecords refuses W ≠ d1+d2.
- **Truth = hard process** (`lheTruth.py`, matched to records by the two W masses; loadHP). Pythia's recoil shifts the
  lab ρ00 by −0.0008 ± 0.0002 (unpolarized), −0.0020 (W0), +0.0009 (WT).
- **Polarized samples**: MG5's direct `{T}` sample has ρ00 = 0.021 ± 0.0025 in its own frame (8σ); `{0}` is fine. The
  polarized ME is exact (standalone scan, gen/me_purity.py: sin² admixture < 1e-12); the unpolarized chain weighted by
  |M_T|²/|M|² (gen/me_weights.py) is exactly transverse (χ² 5.4/5, 3.4/5) and longitudinal: MG's event generation of a
  polarized decay-chain resonance is biased (seed, sde_strategy 2, W-pT threshold do not remove it; mechanism unknown).
  Polarized samples are now ME-weighted unpolarized samples. Pitfall: shell `sort` (locale) and Python `sorted` order
  chunk files differently — align by explicit order and check W masses.
- **Template noise**: the old "no-information floor" (finite σ for permuted charges) was the positive bias of the Fisher
  information from a noisy Jacobian. bvana.polar.debiasedInformation subtracts it (replicas); joint version in bvana.joint.
  With it: jet-charge odd parameters unconstrained; controls unconstrained.
- **Charge analysing power** (correlation definition): jet charge r(Qz, cosθ) ≈ 0 (no Δ info), r ≈ 0.03–0.06 for S;
  parton charge flux 0.998 (Δ); ideal charm ID 0.70.
- **CP**: CP × R_y(π) acts as p_y → −p_y; (θ, φ) → (π−θ, π−φ); ρ00, Re ρ+-, Re D, Im S equal, the others flip; LHE test
  χ² 11.4/8. qq̄ initial states break it slightly (valence).
- **Containment**: without the mass window 23% of W jets are uncontained and drive the ρ00 information (σ 0.0028 vs
  0.0074 contained-only); 20% rate mismodelling → 32σ. With the window 3% uncontained, 4.6σ per 20%. Window = baseline,
  uncontained = background-like category. With the window the response is FSR-sensitive (ρ00 shift ~0.1 on the small
  TTsemi variation sample, MC error ~0.05): to quantify on templates.
- **Calibration premise** with HP truth (ext1): χ² 18/16 (was 28/16 with shower-level truth).
- **Detector level**: b-veto-first candidate choice ≈ leading after the b tag; top-mass windows halve the signal
  (purity 63% → 73%, σ(ρ00) 0.013 → 0.020): control variables, not cuts.
- **x axis** toward the b quark: Re D 0.26 vs 0.08 (beam), same precision. |η| binning costs nothing.
- **Template production** (gen/submit_templates.py: shower + slim records on the worker; tmpl0..5 400k each; CP5-CR2 and
  Herwig on tmpl0).

## 2026-12-03 Review round 3: agent reviews
Substance review (`reviewer`, commits 9ee53f0..bc79e29) and reader review (`an-reader`) of the round-3 work; fixes:
- **Seed reuse**: TTsemi_tmpl2 had TTsemi_chain's MadGraph seed (203) → identical events. tmpl2 is dropped; make_methods
  trains on TTsemi_ext1 (templates tmpl1 + chain, pseudo-data tmpl0); make_precision uses chain + tmpl0,1,3,4,5.
  `gen/submit_lhe.py` refuses a seed found in any run banner. Other seed coincidences (tmpl0/W0, tmpl1/WT, tmpl3/pt450,
  tmpl4/ext1) are different processes: no shared events (checked on Wh_px).
- **Unconstrained parameters** (`bvana.polar.precisionFromInformation`): a parameter with > 1% weight on a non-positive
  eigenvector is unconstrained and the others are quoted with it fixed (iterated), test `test_unconstrainedFixed`. The
  replica/closure fits free only the constrained parameters. Remaining instability: odd parameters with information
  near zero (Δ σ 0.5–0.7 with the jet charge) flip between "weak" and "unconstrained" and, when free, cost the even
  ones a factor 2–3 → even parameters quoted with odd fixed.
- **Precision now includes template statistics** (spread of replica fits, in quadrature): 37–49% of the ρ00 variance with
  templates 1.2× the expected 100 fb⁻¹ yield. E1C σ(ρ00) 0.0119/0.0108 (W+/W−) vs ideal flavour-blind 0.0095/0.0089.
- **make_estimators**: variations now use the hard-process window (was shower-level: ρ00 +0.025 artefact); MC
  uncertainties of the nominal-row shifts by a paired bootstrap.
- **make_polsim**: bias MC uncertainties (40 LHE replicas): transverse ρ00 bias established (−3.7 ± 1.2, −4.4 ± 0.8 stat σ);
  pT/η-binning reductions not established. Factorisation with independent showers (direct W0 vs ME-weighted chain):
  χ² 8–27 for 20 bins, 16 comparisons.
- **Systematics** (tmpl0, 400k): Herwig ρ00 +0.095 ± 0.020 (W+) vs +0.012 ± 0.017 (W−), CR2 0.000 vs −0.061: charge
  differences 3.2σ, 2.6σ, same ordering in the independent TTsemi sample; not understood. FSR ×2 with window −0.03/−0.06,
  without window +0.002/+0.014 → the window makes the FSR dependence. No MPI: ρ00 +0.5 (soft activity / pileup).
- **Containment**: the uncontained rate is degenerate with ρ00 in the means (floating: σ 0.0067 → 0.069, W− unconstrained);
  jet masses + M2 pT² reduce it to 0.020–0.025 only. Rate must come from outside the window; needs ~2% knowledge.
- **Hadronic = leptonic** breaks with the other side's selection (hard-process proxies): χ² 44/16, leptonic ρ00 +0.030 →
  question 6.
- **make_methods**: expected covariance for pseudo-experiments (sparse bins were singular). Linear/quadratic/learned close
  (pull means −0.2 … +0.1, widths 0.95–1.05); **binned fit does not close** (ρ00 pull mean −3): open.
- **Luminosity 2025**: not computable here (no 2025 runs in normtag_PHYSICS, web cache empty, Oracle needed) → question 5;
  AN quotes 2022–2024 = 173 fb⁻¹.
- **Cross sections** from the user (2026-12-03) for Mtt-700to1000, W+jets PTLNu-100…600, DY PTLL-100…600 →
  analysis/xsec.yaml; detector-level tables rerun (W+jets dominates the first step, few % after b tag + window).
- Tooling: submit_an.py ships only the script's new .tex, per-submission log dirs, exact record kinds, `--reco` staging of
  detector-level records; make_syst `--nowindow`; make_calib two-sided test; make_gensamples (sample table).

- **Fit bias fixed** (second substance review): `bvana.polar.fitTheta` solved the linearised ratio model
  ḡ(1+a·t) = c + Rt with ḡ in the design matrix (errors-in-variables): biased by ~ −K/N when a ≠ 0 (mass window), −0.6σ per
  fit at K = 119 bins, N = 2000 (toy). Now Gauss–Newton on (c+Rt)/(1+a·t) from the linearised start; test
  `TestFitBias` (the linearised solution fails it, mean pull +0.51). Explains the binned/quadratic non-closure (to be
  confirmed by the rerun). `precisionFromInformation` now drops one parameter per iteration (a well-measured parameter
  coupled to an unconstrained one was dropped too). All fit-dependent AN scripts rerun on condor.
- **Constraint criterion** (`precisionFromInformation`): dropping one parameter at a time exposed noise-level odd
  information in the controls (charge-permuted W+: Re S "constrained" at σ 0.98, σ(Re D) 0.07). A direction now counts as
  constrained only if its information exceeds the template-noise information it was debiased for (v^T(I − B)v > 0;
  `fisherDebiased` returns `polar.Information` carrying B). fitTheta: Gauss–Newton with step halving, convergence in
  units of σ; make_methods still failed to converge (replica fit, fitTotal) → diagnostic run (diag_methods.py) saving
  the failing inputs.
- **Reader review (an-reader, after the fit fixes)**: fixed in the text: overstatements in the abstract and plan (headline
  σ now quoted with its ideal reference and the uncontained-rate caveat; joint and leptonic claims qualified), the
  precision conventions (new table `tab:precconv`), the scatter of the precision estimates (~5%: the template term is the
  spread of 30 replicas), the cost of fitting weakly constrained odd parameters, the production-model iteration claim
  (now: not shown, systematic), the gen-vs-detector composition claim, stages "same LHE events", validation-strategy
  claims, neutrino fractions in %, obsolete samples table. Started: reseed of TTsemi_tmpl0 (null test of the bootstrap MC
  errors where the 3σ W± tension is seen). Open studies (not done): in-situ shower constraint (fit with FSR/CR nuisances
  and jet-mass templates), the uncontained rate from a realistic sideband fit, extraction with local weights, the same-sign
  longitudinal/transverse production bias, Re D linearity/model sensitivity along the beam x axis, jet-charge κ sign
  change, gen vs detector σ (0.0134 vs ~0.0085).
- **Reseed null test on TTsemi_tmpl0** (400k, same LHE events, other seeds): ρ00 +0.008 ± 0.016 / −0.002 ± 0.015, the six
  shifts χ² ≈ 7/6, charges agree (0.4σ). The bootstrap MC errors hold, so the Herwig (3.1σ) and CR2 (2.6σ) W± tension is
  not an MC-error artefact: open physics/modelling question.
- Second substance re-review: text fixes (odd ranges near the criterion threshold, merged true-angle rows, 1/√L only for
  the data term, Im D factor, W− floating rate = threshold effect, FSR ×½ without window 2.7σ combined → follow-up);
  `test_joint.test_stationary` (over-determined fit, mutation-checked: linearised and one-step fits fail); question 7
  (criterion threshold) added.
- 2026-12-04, luminosity 2025 (question 5 answered by the user): the PPD recommendation for 2025 (slides of 20 Jan 2026,
  linked from the PdmV Run 3 TWiki; `PPDRun3in2025` in the AN bib) uses brilcalc *without* normtag (online
  luminosity) until LUMI POG releases a 2025 normtag: 110.4 fb⁻¹ over eras C–G. Our earlier "not computable" came from
  passing `normtag_PHYSICS` (no 2025 runs); `brilcalc lumi -c web -u /fb -i <2025 golden 2026-07-30>` works: 111.19 fb⁻¹
  recorded (43 JSON lumisections missing from the web results). AN total now 284 fb⁻¹ (2022–2025), lumiScale 1.7. A 2026
  PPD deck (19 Jun 2026: eras B–D, 27.4 fb⁻¹, online lumi) exists; whether 2026 is in scope is open (study scope says
  2022–2025).
- 2026-12-04, 2026 added to the scope (user): golden JSON `Collisions26/2026-08-31/Cert_Collisions2026_401624_403937_golden.json`,
  brilcalc without normtag 25.84 fb⁻¹ recorded (PPD 19 Jun 2026: B 15.28 + D 10.03, C 2.11 low-PU/special). AN total
  310 fb⁻¹ (2022–2026), lumiScale 1.8.
  Only nominal pp runs (user): the 2026 golden JSON shares no run with `Cert_Collisions2026_lowPU.json` (52 runs,
  2.12 fb⁻¹ = PPD era C 2.11), `_lowE.json` (8 runs, 0.003) or `_RefToRef_PU7_nomE13p6TeV.json` (2 runs, 0.09), so the
  25.84 fb⁻¹ is already nominal-only (vs PPD B+D 25.31, later JSON); no number changed.
- 2026-12-04, tW⁻ (ℓ+jets) in the detector-level tables: pilot3 records (`submit_ttreco.py`, with and without
  `--bveto`), `make_fullsim.py` reads it from `20261204_vpolttsemi-pilot3` (`SAMPLE_TAG`), rerun on condor
  (make_fullsim_20261204_155726). tW⁻ after the W tag 1328 per 100 fb⁻¹ (t̄W⁺ 1197); contained-W purity 88% after the W
  tag (90% without tW⁻), 70% after the top masses, 57% after the mass window. Merged-regime reco plan:
  `planning/Vpol_tt_semi_merged_reco_plan.md` (for the user).

## 2026-12-05 Review round 4
User review `notes/Vpol_tt_semi_AN/reviews/human-review-4.md`; plan `planning/Vpol_tt_semi_round4_plan.md`. Decisions (user,
2026-12-05): frequentist (FC-style, physical region) and Bayesian intervals; three exclusive categories (resolved,
boosted W, boosted top) with priority and boundaries optimised for sensitivity; 4M events per generator sample;
m_tt slice stitched with the inclusive sample; large generator records on EOS (`/store/user/srothman/vpolrecords`,
scope rule updated), NFS to be cleaned. Review passes are now file dialogues (`agent-review-<N>-*.md`; CLAUDE.md,
an-writing skill, agents).
- **Generator records v2**: vpolgen/vpolhepmc also write all visible particles (`Part_*`, `Part_lep` = prompt lepton and
  its photons within 0.1), weakly decaying B hadrons, AK4 jets (lepton removed: closest same-pdgId final lepton within
  0.4) and exclusive-kT 2/3-subjet labels of the AK8 constituents (C++: LCG_109 has no Python fastjet; C++ partitions
  equal make_merged's Python ones in 298/298 jets). `eventRecords.py` (on the template workers) adds `_ak4`, `_wide`
  (regions R 0.8–1.5 about the AK8 axis, z normalised to the region or the AK8 energy, an adaptive region, two-subjet
  E1C, nearby AK4 jets) and `_top3` (three-subjet W pair; row-aligned with `_jets`). ~360 MB more per 400k events.
- **MadGraph polarized samples** (WP3): the deviation is already at LHE level (no shower): `{T}` f0 = 0.0212 ± 0.0025
  in the tt rest frame (= partonic c.m., MadGraph's frame; 0.20 in the top rest frame, so not the top frame), `{0}`
  0.9954 ± 0.0017. No generation cut acts on the decay quarks (cut_decays False: 22% of quarks below 20 GeV). Helicity
  recycling off: f0 0.0132 ± 0.0035 (1.9σ from the default). The `{T}` cosθ* shape vs 1+cos²θ+a cosθ: deficits at both
  endpoints (pulls −3.8, −4.6), χ² 81/18 — events missing where |M|² peaks. MadGraph's unweighting truncates the
  highest weights (`trunc_error=1e-2` in the final combination, also gen_ximprove, combine_grid, Fortran trunc_max):
  up to 1% of σ removed from the highest-weight points, which for a flat-sampled decay angle are the |cosθ*| → 1
  endpoints of a transverse W (≈ +0.03 on f0). Test running: `*_notrunc` samples from a patched MadGraph copy
  (submit_lhe.py), also for the unpolarized chain (whether the nominal LHE carries the bias).
- **MadGraph polarized samples: mechanism found** (WP3). Monte Carlo helicities (`nhel 1`): `{T}` f0 0.0131 ± 0.0035
  (as without recycling). Without the weight truncation (patched copy, `*_notrunc`, 200k each): `{T}` f0 −0.0008 ±
  0.0035, cosθ shape χ² 14.9/18, end-bin pulls +0.4/+1.4 (default: 0.0212, χ² 81/18, −3.8/−4.6); `{0}` 1.0045 ± 0.0024.
  The unpolarized chain is unchanged (frame F 0.5765 ± 0.0031 untruncated vs 0.5776 ± 0.0013 nominal; top frame shapes
  χ² 17.7/19), so the nominal LHE stays. Cause: MadGraph's unweighting truncates the largest weights (1% of σ); for a
  polarized decay-chain resonance the decay angle is sampled flat, so the largest weights are at the |M_T|² peaks.
  AN Section "Polarized samples" item 5 (make_mgtests.py). Untruncated direct samples showered (r4, EOS).
- **Literature batch r4** (user-approved): notes 2608.15357, 2608.15367 (DELPHI one-point charge correlator: Q(θ) =
  N⁺−N⁻ of all tracks pT > 2 GeV vs the polar angle to the e⁻ beam, no jets/κ weights; measures the sin 2θ
  charge-flux modulation ∝ Σ R_q Q_q A_FB^q), 2209.13990 (Eq. 2.7 tensor-product expansion; parameters as means of
  Wigner P symbols, Eqs. 4.17/5.15/5.20; requires no selection cuts), 1912.01725 (polarization frame = me_frame, default
  [1,2] partonic c.m.; {T} coherent L+R; off-shell ε(q,λ) at the virtuality). Verifier running.
- **Detector-level records** (r4): gen_mtt (first-copy hard-process tops; slice 699.6–1001.9 GeV), AK4 lists with truth
  ΔR (resolved), three-subjet records of the candidate jet above 300 GeV (b-tag pair choice 84% correct vs mass 61%
  on the slice); all pilot2/pilot3 records rerun. Stitching: the slice cross section is NLO (73.25 pb), the inclusive
  NNLO (405.7 pb): normalise the slice to the inclusive in-window yield after the skim (measured from the records).
- 4M nominal (tmpl0–9 r4, 80 jobs) and inclusive decay-chain LHE (`TTsemi_incl0–9`, no W-pT cut, resolved category)
  submitted. Home quota (3 GB) hit by a Claude Code self-update (two 386 MB binaries); user asked to move ~/.claude
  and ~/.local/share/claude to /uscms_data at the end of the session.
- Answers to the questions file (user, human-review-4.md): 1 the pilot without the missing 2024 corrections is fine;
  2 asks whether the QCD background is really not needed → new item 8 (not measurable from the pilot); 3 fix the
  dressed-lepton matching (implementer agent, EventSelection), no dressing acceptable in the scale-out; 4 discuss
  after the pilot; 6 (leptonic W) symmetrise the selections if cheap, else quote both with the prediction test as a
  cross-check; 7 (constrained criterion) replaced by intervals that respect the physical region (bvana.intervals).

- **Round-4 production incidents** (2026-12-06/07). CP5-CR1 `TTsemi_tmpl7_r4_CP5CR1` chunk 26 hangs in Pythia
  (deterministic: 5.8 h at full CPU in its group, again in a single-chunk rerun with the same seed); merged without it
  (11 group files, 390k of 400k events; the weights use the merged count). Herwig dipole `tmpl9` chunk 37 produced no
  events (records failed, job held); resubmitted once. Five `TTsemi_incl0_r4` jobs uploaded their outputs and never
  exited (7 h, 7% CPU): removed, outputs already merged (`xrdfs` times are UTC). Statistics: on the 4M nominal the
  constrained fit at Δ = −0.5 (W⁻) found no physical solution; random Cholesky starts were added, failed fits leave a
  grid value or toy untested (nan), and `neymanInterval` skips them. AN jobs read records lazily from EOS
  (`submit_an.py --lazy`, `vpolcommon.fetch`).
- **Stage table: the old "two partons" row was hadrons about the true W axis** (2026-12-07). In the records,
  `truth_*` names an axis (vpolio.AXES), not the partons: `truth_all_*` are the estimators of the jet's hadrons about
  the true W direction. `Qz = Σ Q z^κ` has no angle, so its `truth_` and `jet_` columns are identical. The AN's parton
  stage (P2 correlation 0.89, sec_est "not a loss of information") was therefore hadron level. A stageLO jet is not a
  substitute: when the W is not contained (23% at 200–450 GeV) it holds one massless quark, P2 = −0.5. make_stages now
  computes the parton stage from the two decay quarks (`V_d1*`, `V_d2*`, charges from the flavours) about the true
  W axis. It agrees with contained stageLO jets event by event (correlation ≥ 0.992, also for the charge columns).
  Parton level: P2, cos2φ and D correlations ≈ 1.000; charge flow Qz 0.85, Qdip 0.76, against −0.02 and 0.04 at
  hadron level (tmpl0). The sec_est text is to be rewritten.
- **Herwig job requests** (2026-12-07): the templates requested 8000 MB / 8 GB for Herwig, while the largest use
  measured was 572 MB / 1.2 GB (dipole and default). The 815 idle Herwig jobs were edited to 2000 MB / 3 GB, and
  `submit_templates.py` now uses that for `--herwig`. Throughput is still limited by the full pool (2 slots free, 470 would
  match only if drained). The jobs are ordered by sample (JobPrio −k for tmpl k), so complete samples arrive in order.
  Deleted on EOS with the user's OK: the superseded `TTsemi_tmpl*_r4_vincia` group files (31 files, 2.7 GB;
  `r4_vincia1` is the Vincia sample).
- **Why hadronisation raises the P̂2 correlation** (user request, 2026-12-07; tmpl0, the stageFSR and stageHad showers
  of the same LHE events, W jets selected at both stages, LHE truth): 0.858 → 0.891 on 154k common events, so it is not
  a selection or truth-definition effect. For W decays contained at both stages (78%) nothing changes (0.89 → 0.90).
  For the others it rises from 0.21 to 0.33, mostly from the asymmetric decays (residual RMS 0.34 → 0.28 at
  P2 > 0.75). Of the parton-level jets below 60 GeV, 22% are above it after hadronisation (4% the other way), with no
  change in jet pT. Interpretation, not isolated: the W's colour-singlet string spans the two quarks, and part of its
  hadrons fall inside the jet when one quark is outside it. Added to make_stages.py (hadronisationTest, macros stHad*);
  4M rerun submitted.
- Home quota hit again by scratch downloads in `$CLAUDE_JOB_DIR/tmp` (on the 3 GB home area). Record downloads now go
  to `/uscms_data/d3/srothman/vpolgen/scratch_claude/`.
- **Systematics on the 4M set** (make_syst.py ported to the pooled ten LHE samples, Vincia added; condor
  make_syst_20261207_100526/100528, 2.5 h and 1 h). With the window, ρ00 (W⁺/W⁻):
  - reseed −0.003/−0.005 ± 0.005 (null test passes);
  - Herwig +0.050/+0.049 ± 0.006;
  - CP5-CR2 −0.020/−0.029;
  - Vincia −0.007/−0.017;
  - FSR×2 −0.052/−0.056, FSR×½ +0.096/+0.065 (± 0.025);
  - no CR −0.26, no MPI +0.45 (consistent with the old TTsemi values).
  Every charge difference is ≤ 1.4σ (Herwig 0.2σ), so the round-3 "charge tension" was a fluctuation of the 400k sample.
  Without the window the FSR shifts are ≤ 0.013 and compatible with zero: the round-3 2.7σ hint is not confirmed. Section
  11 rewritten; the TTsemi and tmpl0 tables were dropped (user: only the highest-statistics results).

### 2026-12-08: the quark-dependent selection efficiency is a hard-process effect
The efficiency asymmetry (down-type quark forward preferred) is present for the hard-process partons with only the
containment requirement (both quarks within ΔR 0.8 of the W; `make_deltaresponse.py --partons containment`, pulls up to
19σ per |cosθ| bin, ud = cs). Containment is symmetric under quark exchange at fixed W momentum, so the asymmetry comes
from the production–decay correlation of the top decay within the pT bin: a production-model effect, not the shower or
QED. The QED-off production (question 10) is therefore not needed and was withdrawn.

## 2026-12-08 Round 4 closing reviews
Final read (23 items), fresh read (22), and three code reviews (agent-review-4-code2/code3), all resolved. Results kept:
- **Detector vs generator level.** The pilot's 0.0133 vs the generator-level 0.0083 is yield, not response
  (make_detgap). The generator-level yields are LO-normalised (184.4 pb e/μ), the pilot NNLO+NNLL (K = 1.47). At equal
  normalisation the pilot keeps 0.50 of the signal. Net, the detector-level statistics are 1.16× the generator-level
  ones; the pilot's own template term is 2.7× its data term.
- **Backgrounds (make_bkgreq).** The signal is 51% of the candidates. The other tt̄ jets need their normalisation to
  0.6% for 310 fb⁻¹; jet-mass shapes alone give σ(ρ00) = 0.032. Budget in AN tab:budget (make_budget): the shower
  model (0.096) dominates.
- **Template term.** Validated against ten independent samples: ratios about 1 ± 0.24, all-free fit included.
- **Bootstrap anomalies.** The binned MC error is understated by shared events (independent halves). The
  quadratic-moment template term is inflated by outlier replica fits. The production-model coefficient is 0.18 on
  independent halves.
- **Spin-1 test on the 4M set (hard process).** W⁻ p = 0.01 (spread over all samples; the inclusive set doesn't confirm
  it). The effect on ρ00 is ≤ 0.25σ (make_spinres), carried in tab:foundation.
- **Joint vs single-W leptonic precision.** The 1.22 ratio is a difference of hypotheses under the hadronic selection,
  not a bug (make_jointcheck: 1.00 without a selection, 1.25 with one).
- **Shower recoil (app_recoil).** The truth shift is ≤ 0.004, but the fit shifts by −0.10 to +0.05. The CMS full sim
  (Pythia 8.309) probably uses recoil option 1, our nominal (8.317) option 0: +0.016 ± 0.004 (question 13).
- **Decisions (user):** all fresh-read work packages done in this round; larger untruncated samples listed as open work;
  Herwig-dipole tmpl9 merged with 39/40 chunks (chunk 37 crashes deterministically). Left open in the AN: factorisation
  sample A/B and the assumed production-model difference (question 12), the baseline (pT, |η|) binning, the recoil
  default (question 13).

## 2026-12-09 Iteration five: workflow upgrade
Steps 1–3 of `Vpol_tt_semi_step_5.md`; the proposal and its drafts are in git history (`2939dba`).
- **Why** (audit of round 4): 123 review items, 61% of them conceptual, statistical or implementation errors (25 of
  the 28 most severe); six validations could not fail by construction; no unit test had caught a real bug before
  review while about 75 mutants were written; 281 AN condor submissions, 104 aborted, 194 for one script. The same
  recipes were retyped across 50 `make_*.py` with drifting definitions (`planning/library_audit.md`).
- **Decisions (user):** tests only for library numerics, against a known answer, mutation checks on demand; generic
  rules in the user-level `~/.claude/CLAUDE.md`; the whole proposal approved; the known-answer gate enforced in
  `submit_an.py`; submissions within an approved plan's budget need no asking (productions and analysis condor runs
  included).
- **Done:**
  - plugins `general-kit` and `cms-kit` replace the local skills, agents and hooks (hook parity checked on 84
    commands: the new hooks are never looser); `cmsplot` from the `simon-cmsplot` submodule; registry in
    `analysis/bvana/processes.yaml`;
  - CLAUDE.md split (how to work: user level; project facts and the *Project roles* table: here);
  - work-package rules: method card, design check, validations seen to fail on a planted defect, known-answer run
    before batch, result read against the prediction;
  - `quick.py` + `quickstamp.py`: a script runs locally as its condor job would (job layout, coffea image), and
    `submit_an.py` refuses a script without a stamp of the current code (`quickstamp.SHIPPED` is the one list of what
    a job receives). Not covered: the record files, and which arguments were run (printed at submission);
  - `tools/check_docs.py` (+ `.githooks/pre-commit`); README and status drift fixed. It lists 27 generated files that
    nothing `\input`s: they go with the dead scripts in WP0;
  - `bvana.polar.dataCov`, `fitFixed`, `projectedPrecision` with analytic tests (seen to fail on four planted
    defects): the first functions of the library work package;
  - marketplace branch `workflow-v2` (general-kit 0.8.0, cms-kit 0.7.2) for the user to merge.
- **Review:** `reviews/20261209-workflow-upgrade.md`, 14 items (4 major: the quick run could not run several condor
  scripts, the stamp missed inputs, it stamped code that had not run, `check_docs` missed 73 generated files), all
  closed after two follow-ups.
- **Open, for the user after the merge:** `git config core.hooksPath .githooks`; `claude plugin install` of both
  plugins in the main checkout; `pip install --no-deps -e simon-cmsplot` in the dev env; merging `workflow-v2`.

## 2026-12-09 Iteration five: plan, literature, W pair at the hard process
- **Plan** `planning/Vpol_tt_semi_plan.md` approved by the user (its *Decisions*); design check
  `reviews/20261209-iteration5-design.md` (21 items, closed).
- **Literature** (WP1, 50 papers, 139 quotes verified): `literature/surveys/vpol-iteration5.md`. No measurement of
  entanglement or spin correlation through top decays exists (proposals only: arXiv:2307.06991, 2401.10988); no
  boosted hadronic W polarisation is measured; energy-only correlators see ranks 0 and 2 only (arXiv:2512.16985).
  SMEFT: Re c_tW is the only operator linear in F₀; multiboson operators do not enter QCD tt̄ at tree level (my
  reasoning, to be shown as null tests in WP6).
- **Library** `bvana/ttspin.py` (tests `test_ttspin`, 16, known answers; planted defects seen for both decay-map
  signs, the polarisation-vector sign, the gg C_nn formula, the set of rank-1 indices; not seen: the sign of the gg
  C_rk term, which only the comparison with events checks): LO tt̄ spin density matrix, decay maps to the W pair,
  frames, the event-dependent witness with its variance, the boundary product state and decay-angle sampling.
- **Bin-averaged W pair states are separable** in every frame for inclusive and m(tt̄) bins (as arXiv:2401.10988).
  Entanglement survives in an event-dependent witness (WP2b of the plan; design check
  `reviews/20261209-ww-witness-design.md`, 7 items, closed) and in a few binnings (pair frame at threshold: −0.046
  predicted, −0.048 ± 0.002 measured on the 4M events).
- **Witness, 4M inclusive events** (`wwState.py`, one condor job per sample, `records/wwState_incl_v5.npz`;
  known-answer run before submission: 100k events locally, E[w] = E[λ] within 1σ). With the unobservable initial
  state mixed: all events −0.0300 ± 0.0009 (predicted −0.0299) with both W, −0.0094 ± 0.0006 (−0.0090) with the
  rank-1 parameters of the leptonic W only; weighted means 67σ and 28σ from zero. All six mass bins within 1.4σ of
  the prediction in these two modes; the 1.2–2.4σ deviations of the first 100k events at high mass were a
  fluctuation (now +0.4σ on 32k events). Open: with neither W's rank-1 parameters the weighted values are 2.1–2.4σ
  less negative than predicted.
- **Null control** (product state on the witness boundary per event, angles drawn from it): zero within 1.6σ in
  all 18 cells; a planted 5% scale error of the hadronic rank-2 terms shifts it by −0.0038 (both W), 13% of the
  signal. The detector-level statement has to carry the response uncertainty in the null.
- **The inclusive MadGraph sample does not follow its own matrix element in the W decay angle.** In the top frame
  (z along the W) the 4M events give ρ₀₀ = 0.6998 ± 0.0005 and an apparent ρ₊₊ = −0.0017 ± 0.0002 (from ⟨cos θ⟩ and
  ⟨cos² θ⟩; per-sample scatter confirms the errors). LO with the b mass and each event's masses: 0.6973 and
  +0.0004. A negative ρ₊₊ is impossible for any W spin state. The χ² of the 80 parameters against LO (135/80 in the
  top frame) is in four of them (ρ₀₀ and Δ of each W: 55.8/4); the 64 two-W elements agree (p = 0.06–0.77 in five
  frames, 0.007 in the pair frame). Checked and excluded: duplicated events (none in 4M), cuts on the decay products
  (pT down to 0.04 GeV, |η| to 8), fermion masses, the scale (a function of the top kinematics only), the frame
  chain (two constructions agree to 1e-12), any dependence on m_W, m_t, m(tt̄), pT, rapidity, azimuth, sample, decay
  mode or charge, The weight truncation of the unweighting, the mechanism found in round four for
  the polarized samples (there the unpolarized chain was unaffected at ±0.003), is not the cause here: five
  untruncated samples `TTsemi_incl_notrunc0..4` (2M events, the round-four patch, applied according to the job
  output) give ρ₊₊ = −0.0020 ± 0.0003 and ρ₀₀ = 0.6997 ± 0.0007, as the nominal sample and 7.4σ from the physical
  ρ₊₊. MadGraph's standalone matrix element, with the W decay
  rotated over a quadrature grid and everything else fixed, is physical: ρ₊₊ = +0.00037 for every event, and
  ρ₀₀ = 0.6972 ± 0.0002 over 100k events. So the amplitude and the LO formula agree, and the unweighted events deviate from
  both: an artifact of the event generation. No hidden cut or hole: with the polar decay angle of each W redrawn from
  the matrix element (everything else fixed; 400k events), the actual and the redrawn decays agree in the laboratory
  pT, η and energy of the fermions and in their ΔR to each other, to the b and to the other top's partons
  (χ² 5 to 22 for 15; only m(b, fermion) of the hadronic W has 35/15, one bin at −4σ), so the distortion is smooth. The shape: the decay angle is depleted at both ends
  by the same absolute amount (3.8% ± 0.5% of the density where the fermion is along the b, 0.4% ± 0.2% at the
  other end). The samples with the hadronic-W pT requirement (`tmpl`) differ: ρ₀₀ = 0.6930 ± 0.0009 on the hadronic
  side (0.6914 ± 0.0030 untruncated), 0.6970 ± 0.0009 on the leptonic side, ρ₊₊ = +0.0011 ± 0.0003; not understood
  (a real off-shell effect of the requirement is possible). Scripts of this investigation were scratch; the
  untruncated samples' records are `scratch_claude/TTsemi_incl_notrunc<i>_lhe.npz`.
- **Open:** the cause of the generation artifact (not the truncation, not a cut), whether it explains the "neither" mode (for the user: whether
  to study generator settings); controls (b) to (d); the single-W top-frame result for the note waits for that.

## 2026-12-09 W pair: substance review, all null controls, generator diagnostics
The witness numbers of the entry above (`wwState_incl_v5.npz`) are superseded by `records/wwState_incl_v8.npz`
(nominal 4M) and `records/wwState_notrunc_v8.npz` (2M without weight truncation); the table is in WP2b of the plan.
- **Substance review** `reviews/20261209-ww-state-substance.md` (1 major, 7 minor, 1 nit). The reviewer derived the
  LO correlations from Dirac traces and the decay chain from the closed form of polarised top decays, both in
  agreement with `ttspin` to 1e-13; both are now tests (`tests/test_ttspin_exact.py`, seen to fail for the flipped
  gg C_rk sign, a missing rotation between triads, a wrong relative sign of the decay amplitudes).
- **Changes that moved numbers.** (i) Where the prediction is not detected the witness is now zero: before, it was
  the projector on an arbitrary null vector of the prediction, different between the condor container and the dev
  environment, which only added noise to the unweighted mean (error with both W: 0.0009 → 0.0006 on 4M events;
  weighted values unaffected). The unweighted values of the mode with neither W's rank-1 parameters change sign
  for this reason (mixture, all: +0.0076 predicted before, −0.0036 now). (ii) Each decay side uses its own top
  and W mass (effect below 0.0005). (iii) The gluon-fusion probability comes from the samples other than the one
  analysed. (iv) The controls' random numbers are seeded per sample.
- **Result** (mixture of initial states, all events): both W −0.0297 ± 0.0006 (predicted −0.0298), weighted
  −0.1286 ± 0.0019 (−0.1284), 67σ from zero; leptonic W's rank-1 parameters only −0.0086 ± 0.0004 (−0.0089),
  weighted 28σ. All six mass bins within 1.5σ. Independent 2M untruncated events: −0.0307 ± 0.0008, weighted
  −0.1314 ± 0.0027 (48σ), bins within 2.1σ.
- **Null controls** (a) boundary product state, (b) predicted state without coherences, (c) product of the
  predicted single-W states, each against its exact expectation: largest pull 2.7 of 54 cells (nominal; 8 cells
  at 2σ or more, partly correlated), 2.0 (untruncated). Control (a) was positive at 2.0 to 2.7σ in four correlated cells; 27M angle draws on fixed
  boundary states give +0.0001 ± 0.0004 per detected event (a bias of the size seen would be +0.003), so it was a
  fluctuation. (d) W⁺ and W⁻ from different events: 0.0730 ± 0.0006 with both W, above (c) (0.0700) because the
  other event's W is not in this event's predicted state. The 5% scale defect of the hadronic rank-2 terms shifts
  (a) by −0.0011 (both W), −0.0012 (leptonic), −0.0010 (neither): 4%, 13% and 28% of the predicted signal, and
  1.8, 3 and 1.7 times the statistical error of the control at 4M events. (The −0.0038 of the entry above was
  mostly the defect acting on the arbitrary witnesses of undetected events: my inference.) The shift of the
  weighted mean under the defect is not recorded yet.
- **Open: the mode with neither W's rank-1 parameters** is less negative than predicted on both sets of events.
  In the statistic fixed before the independent events were read (mixture, weighted, all) it is 2.0σ nominal,
  0.6σ untruncated, 1.9σ together; statistics chosen afterwards give 2.1σ to 3.8σ together
  (weighted, truth, all: 2.3σ nominal, 1.1σ untruncated; unweighted, truth, threshold: 2.1σ and 3.6σ). At
  threshold on the 6M events the weighted difference is +0.0085: +0.0078 ± 0.0030 in the rank 2 × rank 2 terms,
  +0.0007 ± 0.0005 in the single-W terms, no element standing out. My hypothesis that off-shell tops cause it
  (the LO formula is for on-shell tops of equal mass, and β at threshold is sensitive to the masses) is
  disfavoured at about 2.5σ, in a split made after the deviation was seen:
  the difference is in the events with both tops within 3 GeV of the nominal mass (+0.0113 ± 0.0040 and
  +0.0142 ± 0.0057), not in the others (−0.0015 ± 0.0075, −0.0120 ± 0.0107). The reviewer excluded the single-W
  artifact (0.0002 at most). Not understood; this mode is not needed for the result.
- **Generation artifact (apparent ρ₊₊ < 0 of the W in the top frame): two more causes excluded.** 400k events
  without helicity recycling: ρ₊₊ = −0.0021 ± 0.0007; with a massless b (physical value exactly 0):
  −0.0024 ± 0.0007. The reviewer's moment test on the 4M events: ⟨P_l(cos θ)⟩ for l = 3 to 8 vanish (χ² 30/24), so
  the distortion is a smooth change of the l = 1, 2 moments and not a hole at an endpoint (this replaces "depleted
  at both ends" of the entry above); both moments are 0.55% too large, as if 0.55% of an isotropic component were
  missing. The older MadSpin-decayed sample (113k events with the top pT requirement) gives +0.0009 ± 0.0014:
  compatible with the physical value and 2σ from the artifact. Not done: the reviewer's test of MadEvent's own
  compiled `matrix*.f` against the standalone `smatrixhel` as a function of cos θ. Four MadSpin-decayed samples without cuts
  (`TTsemi_incl_ms0..3`, 1.6M events generated, 599k semileptonic, approved by the user; records in
  `scratch_claude/`) give ρ₊₊ = −0.0006 ± 0.0006, ρ₀₀ = 0.6995 ± 0.0012 and 2⟨cos θ⟩ = 0.3017 ± 0.0009
  (LO: +0.0004, 0.6975, 0.3019): 1.6σ from the physical ρ₊₊ and 2.4σ from the decay-chain samples (−0.0020 ± 0.0002),
  with no excess in ⟨cos θ⟩ (decay chain: 0.3035 ± 0.0003, 2σ away). With the older MadSpin sample: ρ₊₊ =
  −0.0003 ± 0.0005, 1.3σ from physical and 3σ from the decay chain. So MadSpin decays lean physical and the
  artifact leans to MadEvent's generation of the decay chain, at 3σ: an indication, not a proof.
- **The single W is diagonal in the top frame, and not in the others** (hard process, 4M events, the eight
  parameters of each W from `wwState_incl_v8.npz`; LO with a massless b in brackets). Top frame (z along the W in
  the top rest frame): the twelve off-diagonal parameters (e2 to e5, Re S, Im S of each W) are zero within errors
  of 0.0004 to 0.0009 (χ² 19/12; largest: e2 of the W⁻, −0.0021 ± 0.0007); diagonal: e1 = 0.6999 ± 0.0007
  [0.6980], Δ = ∓0.3033 ± 0.0005 [∓0.3020], which is the generation artifact above. Helicity frame of the
  laboratory: e1 = 0.4540 ± 0.0007 [0.4526], e2 = −0.0286 ± 0.0007 [−0.0291], e4 = 0.0784 ± 0.0009 [0.0774],
  Re S = ±0.0552 ± 0.0004 [±0.0556] (W⁺; the W⁻ agrees); tt̄ frame: e2 = −0.0101 [−0.0107], e4 = 0.0176 [0.0172],
  Re S = ±0.0089 [±0.0094]. The parameters odd under the reflection in the production plane (e3, e5, Im S)
  vanish in every frame. This is the truth-level form of the statement the user asked to show experimentally.
- **W pair witness on the MadSpin-decayed events** (599k semileptonic, `records/wwState_ms_v8.npz`, same chain):
  both W, mixture: −0.0327 ± 0.0014 (predicted −0.0301), weighted −0.1362 ± 0.0049 (−0.1289), 28σ from zero. The
  pre-stated statistic of the open deviation (neither W's rank-1 parameters, mixture, weighted, all) is
  −0.0500 ± 0.0089 against −0.0305: 2.2σ, opposite in sign to the decay-chain events (+2.0σ, +0.6σ). All three sets
  together: +0.0033 ± 0.0027 from the prediction (1.2σ); MadSpin against decay chain: 2.7σ. Every mode is more
  negative than predicted on the MadSpin events (0.8σ to 3.3σ, the largest with the true initial state at
  threshold in the mode with neither W). Not understood; the two generation routes bracket the LO prediction.
- **The two open surprises of round 4 (WP2: F₀ = 0.692 in the simulation, rising with the W transverse momentum)
  are the same kind of generation artifact, not physics.** The six samples with the hadronic-W pT requirement
  (`TTsemi_tmpl0..5`, 2.4M events): hadronic side ρ₀₀ = 0.6930 ± 0.0009 against 0.6972 from the LO formula with
  each event's masses (−4.9σ), leptonic side of the same events 0.6970 ± 0.0009 (0.6974). The requirement is on
  the W momentum and cannot change the decay-angle distribution of an unpolarised top's W; MadGraph's standalone
  matrix element at the kinematics of 20k of these events, with the decay rotated over the quadrature grid,
  gives ρ₀₀ = 0.6977 ± 0.0010 (W⁺) and 0.6965 ± 0.0011 (W⁻) and ρ₊₊ = +0.00037 in every event. So the decay-chain
  samples of MadEvent depart from their matrix element by −0.6% to +0.4% in ρ₀₀, with a sign that depends on the
  requirement and the side. Consequence: the top frame is a valid reference (the physics is diagonal with the LO
  ρ₀₀), but a calibration or closure against these samples' truth is limited to about 0.5% in ρ₀₀ unless the truth
  is taken from the events themselves (as round 4 did) or from a route without the artifact; MadSpin decays lean
  physical (above). Which route the note uses is a question for the user.
- **WP0 library** (sub-agent, checked by me: 54 tests pass, `make_cp.py` rerun reproduces its numbers). New:
  `bvana.closure` (`pullSummary`, `pairedPoisson`), `kinematics.ptEtaPhiM`, `studies/vpol/records.py` (loading,
  weights, the join on `event`, pooling, constants, the estimator functions that 14 scripts took from
  `make_estimators`, and the subsample mode `VPOL_QUICK`), `anNumbers.writeTable`; `vpolcommon` and `ttcommon`
  re-export from `records`. Known answers and planted defects: the join test fails for a join offset by one row
  (on the real records the W pT of matched jets then differs by up to 1.5 TeV), the bootstrap tests fail for a
  per-row Poisson. 22 scripts reproduce their committed outputs (tables byte-identical up to the header line).
  Twelve are migrated but not validated, because their 4M-event r4 records are on EOS only (make_estimators,
  deltaresponse, fsr, intervals, mccheck, methods, polsim, precision, recoil, spinres, syst, top): old against new
  code is bit-identical on a local sample (1063 arrays), except that `make_precision` now takes the leptonic
  angles from `spin.helicityAnglesP4` with the fermion's full four-vector (parameters move by about 2e-6, error
  1.6e-3). They are rerun on condor before any of their numbers is quoted again. Not done: the shared condor job
  writer (cannot be validated by dry runs). Ten generated tables that nothing reads are deleted. Found on the
  way: `numdiff.py` does not exist (the plan's validation names it), `make_fsr.py` already fails at HEAD without
  the r4 metadata, `make_gensamples.py` cannot be reproduced locally for the same reason.
- **WP6 pilot with vibegraph** (user: "go ahead with vibegraph"). Built from source with the Rust 1.91 of LCG_109
  (`vpolgen/tools/vibegraph`, commit 762c7ed; cargo cache in `vpolgen/tools/cargo_home`). It refuses to reweight an
  existing LHE file, so SMEFT weights exist only on events it generates itself. Pilot in `vpolgen/vg/pilot`: the
  semileptonic chain with the bundled SMEFTsim `topU3l_MwScheme`, restriction `restrict_top.dat` (15 coefficients
  kept, in `vpolgen/vg/models`), run card of `TTsemi_incl_notrunc0` with `pdlabel = lhapdf`, `lhaid = 247000`
  (vibegraph has no built-in nn23lo1), mt 172.5, mW 80.399, top width 1.32; mb stays 4.18. Production needs the
  line without `QCD=2 QED=0`, otherwise ctG and the four-quark operators do not enter (electroweak production is
  then included). cW does not enter. Cross section 187.64 +- 0.39 pb against 184.46 pb of the MadGraph sample: not
  a like-for-like comparison (parton densities, mb, electroweak production, input scheme), not called agreement.
  20k events with 28 hypotheses (14 coefficients at +-1): cHQ3 ratio 1.26553 and 0.77863 against (1 +- v^2)^4 =
  1.26545 and 0.77868, f0 unchanged; rate linear terms of Im ctW and Im ctG -0.0004 and +0.0003; f0 at the SM
  point 0.691 +- 0.009 (leptonic), 0.697 +- 0.009 (hadronic); ctW = +-1 gives f0 0.764 / 0.637 (hadronic) and rate
  -29% / +39%; ctG rate -23% / +31%. Polynomial against `--reweight-exact` weights: identical in all printed
  digits on 2000 events of the same seed. Cost: 0.06 CPU s and 3 kB (LHE) per event; 0.3% repeated records. Not
  yet done: comparison with MadGraph at fixed phase-space points, the sign conventions of ctW and ctG against a
  published formula, the CP-odd angular terms. A production-size sample needs the user's budget decision.
- **WP6 design check** (`reviews/20261209-wp6-design.md`, closed, 10 items). The card is rewritten for the
  vibegraph route: per-event polynomial of degree up to 6 from seven values, second-order truncation in the fit,
  a known answer for each sign that the first card left free (Im C_tW, the chirality of the four-quark operators,
  C_tG), the figure of merit from two independent halves, a wider restriction (`restrict_top2.dat`, 24
  coefficients, 23 enter and move on their own). vibegraph's amplitude tests against its shipped MadGraph 3.7.1
  standalone references pass at the built commit (`standalone_jamps` 95 of 95, `amplitude_oracle` 51 of 51,
  `uux_to_ttx_4f` to 4.6e-15); ten four-quark coefficients, C_φtb and the assembled chain are not covered by them.
- **Re C_tW in the pilot against the LO helicity amplitudes** (massless b, my derivation, not yet checked against a
  published formula): with amplitudes ∝ (m_t/m_W − g) for the longitudinal and √2 (1 − g m_t/m_W) for the
  left-handed W and g = +√2 v²/Λ² · ctWRe = ±0.0857, the rate ratio of two decays is 0.7128 / 1.3887 and f₀ is
  0.761 / 0.640; the pilot has 0.71357 / 1.38870 and 0.764 / 0.637 (± 0.009). So ctWRe > 0 of SMEFTsim lowers the
  rate at fixed width and raises f₀; the relation to the sign convention of the literature bounds is still open.
- **WP6 production setup and the MadGraph comparison** (user, 2026-12-09: "go ahead with the 1M jobs on condor, and
  the madgraph build", ceiling 100 CPU-hours). `gen/vg_cards.py` writes the cards (`vpolgen/vg/prod`: 23
  coefficients, 86 hypotheses; `vibegraph parameters`: all 23 enter and are movable, 23 distinct values),
  `lheTruth.py` keeps the ratios as `rw_<id>`, `gen/submit_vg.py` runs one seed per job. Local run of the job steps
  on 1000 events: σ 187.64 ± 0.39 pb, 395 bytes per event, 0.36 CPU s per event with the joint polynomial and 0.23
  with `--reweight-exact`, which the jobs use. MadGraph 3 standalone of the same chain, UFO and restriction
  (`vpolgen/standalone/TTsemi_smeftsim`; the order `NPprop` does not exist in MadGraph's restricted model and is
  left out there), |M(c)|²/|M(0)|² at the momenta and α_s of 100 vibegraph events for all 86 hypotheses: C_φq3,
  C_bW and the 14 four-quark coefficients agree event by event to the printed precision (4e-8); C_tW, C_tG and
  C_φtb differ in gluon-initiated events only, by up to 1e-3 (C_φtb 1e-5), with means equal to 1e-5. The
  difference is 100% correlated with the effect of the top width on MadGraph's ratio, and MadGraph evaluated with
  a top width of 1e-6 GeV reproduces vibegraph to 5e-8 for all of them, in both weight modes. The resonant top
  propagators are common to all diagrams and cancel in the ratio, so what remains is the width in the spacelike
  top propagator of gg → tt̄, which MadGraph keeps and vibegraph's weights do not have (inference from this
  test; I did not find it stated in vibegraph's documentation). Nothing to correct: the difference is the
  convention, of relative order Γ_t/m_t in the operator effect.
- **WP6 production** (2026-12-10). Pilot job (seed 1001, 20k events): 1 h 58 min of CPU on the worker, 0.35 s per
  event (0.23 locally), record 7.3 MB; cHQ3 ratio 1.2654529 on every gg event, four-quark ratios 1 on gg events,
  all 86 ratios finite. 46 more jobs submitted (seeds 1002 to 1047; 940k events in all, about 92 CPU-hours, under
  the user's ceiling of 100). The loop's wake-up did not fire between 00:00 and 08:54, so the jobs went in late.
  `bvana.eftweights` (per-event polynomial from the stored ratios, mixed second-order term from a diagonal scan;
  tests against amplitudes that are known polynomials, including that the four-corner combination is not the
  mixed term). On the pilot record the cHQ3 polynomial of gg events is (1 + c v²)⁴ coefficient by coefficient
  (0.2424964, 0.0220516, 0.0008912, 0.0000136, 0, 0 against 0.2424972, 0.0220518, 0.0008913, 0.0000135, 0, 0), and
  the mean linear coefficient of ctWRe is −0.33406 against −0.3342 from the LO decay amplitudes.
- **WP6 analysis code and the published Wtb formulas** (2026-12-10). `studies/vpol/smeftState.py`: sums of the W
  pair estimators weighted with the polynomial coefficients, in 20 event groups. `eftweights.wtbFormFactors` /
  `wtbHelicityFractions`: Eq. (5) of Aguilar-Saavedra and Bernabéu, arXiv:1005.5382 (claims index
  `top-decay-wtb`: `wtb-anomalous-helicity-widths`, `wtb-normal-polarisation-cp`, both verified against the
  LaTeX source), tested against the tree-level values the paper quotes. For V_L = 1, real g_R and m_b = 0 it is
  the formula I had derived, so the pilot fixes the convention: g_R = +√2 v²/Λ² · ctWRe of SMEFTsim. Pilot
  record (20k events, top frame): slope of ρ₀₀ in ctWRe +0.0587 ± 0.0014 (W⁺), +0.0605 ± 0.0009 (W⁻) against
  +0.0608; shift at ctWRe = 1 +0.0619 ± 0.0015, +0.0637 ± 0.0010 against +0.0634; cHQ3 shift exactly 0; ctWIm
  slope −0.0005 ± 0.0005. To watch in the full sample: the cbWRe slope of W⁺ and W⁻ (−0.0035 ± 0.0004,
  −0.0024 ± 0.0002) and two single-W parameters of the W⁻ at 2.3 and 2.7σ.
- **WP6: production weights against the published LO cross sections** (2026-12-10). `eftweights.ttbarLinear`:
  the 1/Λ² terms of gg → tt̄ and qq̄ → tt̄ of Degrande et al., arXiv:1010.6304, Sec. 3.1 (claims index
  `top-pair-smeft`), tested against a helicity argument in the massless limit and the threshold values.
  `studies/vpol/smeftKnown.py` fits the linear coefficient of each weight ratio to the prediction, separately
  for its part even (A) and odd (B) in the scattering angle; `lheTruth.py` now records α_s per event (the
  production records, written before, do not have it). On the 20k pilot events of 2026-12-09 (17528 gg, 1479
  u-type, 993 d-type qq̄):
  - ctGRe = −c_hg of the paper (a sign convention): A = 0.9997 ± 0.0019 in gg, also bin by bin in m_tt and
    cos θ; 0.989 ± 0.007 (u-type), 1.002 ± 0.007 (d-type). The qq̄ value is expected slightly below 1 because the
    sample contains electroweak qq̄ → tt̄, which adds to the SM rate and not to the interference (inference; the
    test is the size of the deficit against the electroweak fraction, per flavour, which needs α_s in the
    records).
  - Seven colour-octet four-quark coefficients (ctu8, ctd8, cQj18, cQj38, cQu8, cQd8, ctj8): the normalisation,
    the quark flavours each acts on, the relative sign of cQj38 on u and d, and the sign of the odd term (+ for
    LL and RR, − for LR) are those of the paper: A between 0.975 and 1.012 (± 0.022 to 0.027), B between 0.905
    and 1.097 (± 0.05 to 0.06); the largest deviations are B of cQu8 and of ctj8 on u-type quarks, 1.9σ each and
    opposite (the same events enter both). A swap of ctu8 and cQu8 would give B = −1.
  - A first version of the fit (unscaled least squares) gave A down to 0.83 with underestimated errors: the
    four-quark coefficient grows with ŝ, so a few events dominated. The fit is now done in units of ŝ/g_s² with
    sandwich errors.
- **WP3a method card and design check** (2026-12-10; `reviews/20261210-wp3a-design.md`). The first card was wrong
  in four places the reviewer found by toy calculation: the declustering estimators listed as odd are even; a
  collinear-safe two-point correlator cannot carry the harmonics odd under φ → φ + π; the moment ratio S₁²/S₂ does
  not estimate sin²θ* for n ≠ 1 beyond two bodies; and the two-parton validation could not see an error in the
  pair distance. The revised card takes the ρ₀₀ information from the separation spectrum in bins of
  u = θᵢⱼ E_J/(2 m_W), keeps the odd harmonics for the one-point and declustering estimators, and states that at
  n = 1 the pair moments equal the one-point ones about the energy centroid.
- **WP3a estimators in the library and a pilot re-shower** (2026-12-10). `polar.pairEstimators` (separation
  spectrum and alignment in bins of u, moments, the collinear-unsafe D and Qdip), `polar.subjetEstimators`,
  `polar.subjetCharge`; tests `tests/test_pairs.py` (two-body values at γ = 2, 4, 10 for n = 0.5, 1, 2; a
  hand-computed three-particle jet; the centroid identities; the mass sum rule; collinear splitting; decay angles
  from two subjets; parities; a hand-computed jet charge). The splitting test showed that the spectrum without the
  self-pairs is not collinear safe at n = 1: they are now in the first bin (card updated). Six planted defects
  (distance θᵢ + θⱼ, power of S₂, pairs across jets, azimuth sign, energy power, scale of u) each fail the tests.
  `vpolio.pairRecords` writes them per jet as a new record kind `pairs` (row-aligned with `_jets`; jet records
  bit-identical after the refactor).
  - The shower ntuples are not kept, so the new estimators need a re-shower (the one the plan foresees with the
    CMS recoil setting); the seeds depend only on the chunk, so the events are those of the existing records.
  - Local known-answer run (3000 events of `TTsemi_tmpl0` showered here, `slim_records.py` end to end): n = 1
    spectrum sums to 1; pair alignment against the one-point one about the jet axis, correlation 0.9998;
    declustering against the true angles, correlation 0.76 (P2) and 0.83 to 0.85 (alignment), one-point P2 0.83;
    98.5% of the first bin and 6 to 23% of the bins above u = 0.8 come from pairs within one subjet; the soft-drop
    variant has an estimate for 99.2% of the matched, contained jets. The charge-tagged estimators (new and
    existing) show no correlation with the truth on 700 jets per W charge (±0.04): the analysing power is too
    small to see here, and their sign is to be checked on the pilot.
  - 850 bytes per jet compressed, the largest record kind (3.4 GB for a 4M-event sample): to be slimmed or
    sent to EOS, decided with the pilot numbers.
  - Pilot submitted: one job, group 0 of `TTsemi_tmpl0` (20k events) with `variations/recoilRF1.cmnd`, tag
    `r5pilot`, after the local run above. Earlier jobs of this kind took 35 CPU minutes per 20k events.
- **WP6: the vibegraph sample is complete** (2026-12-10). 47 jobs of 20k events (seeds 1001 to 1047), all error
  logs empty, 1.75 CPU-hours each (about 82 in total, ceiling 100); merged with `submit_vg.py --merge` into
  `records/TTsemi_vg_lhe.npz` (940k events, 342 MB). `smeftState.py` on it takes one minute. First readings, W in
  the top frame, all events (errors from 20 event groups):
  - SM ρ₀₀: W⁺ 0.6967 ± 0.0011, W⁻ 0.6991 ± 0.0009; Eq. (5) of arXiv:1005.5382 at the pole masses gives 0.6971.
    The W⁻ is 2.2σ above it; the two W differ by 1.7σ. To be compared with the prediction at each event's own
    masses (the `wwState.py` job, cluster 31340581) before it is read further.
  - Re ctW, the published formula with g_R = 0.0857 ctWRe: slope of ρ₀₀ +0.06062 ± 0.00020 (W⁺), +0.06065 ±
    0.00018 (W⁻) against +0.06064; shift at ctWRe = 1 +0.06377 ± 0.00022, +0.06380 ± 0.00019 against +0.06393.
  - Im ctW: the quadratic shift of ρ₀₀ is −0.00671 (W⁺) and −0.00668 (W⁻) against −0.00673. Linear terms of the
    CP-odd coefficients on the 16 single-W parameters must vanish: for ctWIm the largest are 2.8σ (Δ of W⁺) and
    2.5σ, χ² = 23.7 for 16; for ctGIm 2.7σ and 2.5σ, χ² = 28.6 for 16. With errors from 20 groups the pulls have
    heavier tails than a Gaussian, but this is not a clean null and is to be repeated with independent halves and
    more groups; cbWIm is exactly zero.
  - cHQ3: no shift (exactly 0). cbWRe: slope −0.00230 ± 0.00004 (W⁺), −0.00229 ± 0.00004 (W⁻): the W⁺/W⁻
    difference of the pilot (2.2σ) is gone. cHtbRe −0.00062 ± 0.00001 for both. ctGRe and ctu8 do not move ρ₀₀
    (−0.00013 ± 0.00012, +0.00006 ± 0.00009; +0.00014 ± 0.00006, −0.00003 ± 0.00008), as production operators
    should not for the W helicity in the top frame; the ctu8 value of the W⁺ is at 2.3σ.
  - The CP-odd null test repeated with per-event errors (covariance of the linear weight coefficient with each
    estimator) and split by initial state: ctWIm χ² = 18.6 for 16 in gg (824k events) and 30.9 in qq̄ (116k),
    where Re S of the W⁻ has a slope of (−4.6 ± 1.6)·10⁻⁴ against (−0.8 ± 0.4)·10⁻⁴ in gg; ctGIm 28.2 in gg
    (Im S of the W⁻ at −3.0σ, Re S of the W⁺ at +2.5σ) and 15.8 in qq̄. Together 93.5 for 64 (p about 0.01): not
    a clean null. The weights themselves agree with MadGraph per event (journal 2026-12-09), so this is either a
    fluctuation of the phase-space sample or a null expectation that is not exact; one candidate (inference): the
    sample includes electroweak qq̄ → tt̄, which polarises the tops, and a polarised top with Im g_R gives the W
    a normal polarisation. Its test is a QCD-only sample or the analytic size. All slopes are of order 10⁻⁴.
- **Reuse of the round-4 samples for WP3** (2026-12-10). The `_wide` records of round 4 already hold two-subjet
  estimators with the exclusive k_T subjets as quark directions (`decl2`, `decl2Q`), which I had missed when
  writing the WP3a card; with the one-point and charge estimators and the 14 model variations they cover
  everything except the pair correlators. A re-shower with the seeds of an earlier production reproduces it:
  2000 events of chunk 0 showered here with seed 177001 and `recoilRF1.cmnd` give jet records identical to the
  first 2078 rows of `TTsemi_tmpl0_r4_recoilRF1` (group archive from EOS; jet p_T, mass, P2 about the jet and the
  truth axis, cos θ*: maximum difference 0). `submit_templates.py --seeds-of <production> --kinds pairs` therefore
  adds the `pairs` records row-aligned with the existing `_jets`. The first pilot job (tag `r5pilot`) stalled at
  its 6 GB memory limit in `pairRecords` (20000 jets per chunk); with 1000 the peak is 0.7 GB on the local test;
  resubmitted.
- **WP3a pilot and the pair-records production** (2026-12-10). Pilot job (20k events of `TTsemi_tmpl0`,
  `recoilRF1.cmnd`, tag `r5pilot`): 23.5 CPU minutes, 2.5 GB memory, 56 MB archive of which the `pairs` records are
  17.4 MB (842 bytes per jet). Content: 20719 jet rows aligned with `_jets`; no non-finite values outside the
  declustering columns; the n = 1 spectrum sums to 1 for every jet; the soft-drop declustering exists for 99.05% of
  the 9544 matched, contained jets; the fraction of each bin from pairs within one subjet is 0.98, 0.51, 0.16, 0.07,
  0.09, 0.19, 0.23, 0.12, 0.12. First look, correlation with the true P2(cos θ*) (not yet the information per jet
  of the card, which comes from the response-matrix fit):
  | estimator | correlation |
  |---|---|
  | one-point, true boson axis | 0.815 |
  | n = 1 spectrum, linear combination of the 9 bins fitted on one half, read on the other | 0.788 |
  | declustering, pair frame | 0.751 |
  | declustering, soft-drop constituents | 0.746 |
  | one-point, jet axis | 0.739 |
  | two subjets as quark directions (round 4, `decl2`) | 0.705 |
  The same linear reading of the unnormalised n = 0.5 and n = 2 spectra gives 0.558 and 0.527, which is not a fair
  measure for them. Charge tag: correlation of the tagged cos θ with the truth +0.038 (W⁺) and +0.026 (W⁻), each
  ± 0.014, and the tag picks the fermion side in 51.2% and 52.6% of the jets: the sign is right and the analysing
  power small, as the card expected.
  - Submitted after this pilot (within the 12 CPU-hours per setting agreed on 2026-12-10): `TTsemi_tmpl0` with the
    seeds of `TTsemi_tmpl0_r4_recoilRF1` (tag `r5_recoilRF1_pairs`) and of `TTsemi_tmpl0_r4` (tag `r5_pairs`),
    8 jobs each, `--kinds pairs`.
- **W pair state of the vibegraph sample at the SM point** (2026-12-10; `wwState.py` on `TTsemi_vg_lhe.npz`, 940k
  events, 1.6 CPU-hours, merged in `records/wwState_vg.npz`). Single-W parameters against the LO prediction at the
  event masses, W in the top frame, all events: ρ₀₀ 0.69673 ± 0.00136 (W⁺, LO 0.69797, −0.9σ) and 0.69910 ± 0.00136
  (W⁻, LO 0.69795, +0.8σ); Δ −0.30241 ± 0.00101 and +0.30168 ± 0.00101 (LO ∓0.3020, both −0.4σ); all other
  parameters within 2σ of LO. The 2.2σ excess of the W⁻ ρ₀₀ quoted in the first reading was against the
  fixed-mass value 0.6971 and with a smaller error; against the per-event prediction it is 0.8σ. Lab frame, all
  events: all 16 parameters within 1.2σ. In bins of m_tt (top frame, 48 numbers) three exceed 2.3σ, all in W⁺:
  e3 −0.0161 ± 0.0054 for m_tt > 800 GeV (−3.0σ), e2 +0.0079 ± 0.0032 (+2.5σ) and Re S +0.0049 ± 0.0020 (+2.4σ)
  for m_tt < 400 GeV; about one is expected by chance, so this is not settled and is checked on an independent
  sample before the binned W⁺ numbers are used. The right-handed fraction of W⁺ from these numbers,
  (1 − ρ₀₀ + Δ)/2 = +0.0004 ± 0.0008, cannot resolve the 2.9e-4 at issue in the MadEvent decay-angle question.
  Entanglement witness (18 rows of bin × decay mode, mixed and true initial state): all measured values within
  1.8σ of the prediction; the largest are the 'none' mode for m_tt > 800 GeV (+1.8σ mixed, +1.7σ truth, measured
  +0.003 ± 0.004 against −0.004).
- **Pair-records production: memory failure and resubmission** (2026-12-10). 12 of the 16 jobs were held at the
  6 GB limit after about 45 CPU minutes each (about 11 CPU-hours lost), the other four were heading there: the
  pilot had 2 chunks per job (2.5 GB), the production 5, and the constituents of all files of a job were in memory
  at once, which I had not scaled from the pilot. Fix: `vpolio.pairRecords` works file by file
  (`pairRecordsOf`), and `slim_records.py --kinds pairs` computes nothing but the jet rows and the pair records.
  Check: two copies of the 3000-event test ntuple give, for both halves, every column identical to the stored
  single-file records, with the event index of the second file shifted by 3000; peak memory 0.76 GB. All 16 jobs
  removed and resubmitted.
  - Check of the three flagged W⁺ values on the independent MadGraph sample (`wwState_incl_v8.npz`, 4.4 and 4.2
    times the events in the two bins): e3 for m_tt > 800 GeV +0.0011 ± 0.0026 (vibegraph −0.0161 ± 0.0054), e2 for
    m_tt < 400 GeV +0.0015 ± 0.0015 (+0.0079 ± 0.0032), Re S −0.0009 ± 0.0010 (+0.0049 ± 0.0020): none is
    reproduced, so they are not a property of the process at this size (a vibegraph-specific effect is not
    excluded by this). The MadGraph sample has its own pair in W⁻ for m_tt < 400 GeV, e2 −0.0041 ± 0.0015 (−2.7σ)
    and Re S −0.0025 ± 0.0010 (−2.6σ), which vibegraph does not show (−0.0001 ± 0.0032, +0.0002 ± 0.0020); e2 and
    Re S move together in both cases, so each pair counts as one deviation.
- **Records read directly from EOS; NFS quota** (2026-12-10). The NFS area stood at 219 GB of its 220 GB hard limit
  (200 GB soft) because of a 23.7 GB local copy of round-4 records made for the quick runs of the note-script
  rerun; deleted on the user's word (197 GB after). The user's rule from now on: large data is stored on EOS only.
  `records.py` reads a record missing in `VPOL_RECORDS` directly from `VPOL_EOS` with fsspec-xrootd (in the dev
  environment and the coffea container), only the columns asked for (`load(..., columns=)`): the 140 MB jets
  record of `TTsemi_tmpl0_r4_recoilRF1` is read whole in 1.2 s and five of its columns in 0.2 s; without the
  package the earlier copy-and-delete path is kept, and `release` now deletes only what `fetch` copied.
  The pair records of the CMS recoil setting are merged (8 groups, 400000 events, 346 MB; on EOS in `vpolrecords`
  as `TTsemi_tmpl0_r5_recoilRF1_pairs_pairs.npz`, adler32 verified) and row-aligned with the round-4 jets record
  over all 411575 rows.
- **WP3a benchmark, first result: statistical precision per estimator set** (2026-12-10; `pairBenchmark.py
  TTsemi_tmpl0_r4_recoilRF1`, records read from EOS, 115 s, 1.8 GB; the pair records are now the kind `pairs` of
  the round-4 sample on EOS). 79815 W jets with 200 < p_T < 450 GeV of the generator-level selection, response from
  the hard-process angles, σ per 100 fb⁻¹ and in brackets the ratio to the nominal one-point set; pair-correlator
  sets are fitted for ρ₀₀, Re ρ₊₋, Im ρ₊₋ only (they cannot constrain the D-type parameters, which are fixed
  there and free in the other rows, so the rows are not strictly like for like). The ratios have no Monte Carlo
  uncertainty yet: differences of a few per cent are not established.
  | estimators (K) | ρ₀₀ | Re ρ₊₋ | Re D |
  |---|---|---|---|
  | one-point, jet axis, nominal (7) | 0.0060 (1.00) | 0.0026 (1.00) | 0.0052 (1.00) |
  | one-point, charged only (7) | 0.0064 (1.08) | 0.0027 (1.03) | 0.0070 (1.35) |
  | two subjets as axes, round 4 (7) | 0.0061 (1.03) | 0.0026 (1.00) | 0.0053 (1.03) |
  | declustering, pair frame (7) | 0.0061 (1.01) | 0.0026 (0.99) | 0.0052 (1.01) |
  | declustering, soft-drop constituents (7) | 0.0060 (1.00) | 0.0026 (0.99) | 0.0052 (1.00) |
  | pair moments n = 1: s2, A (3) | 0.0071 (1.19) | 0.0031 (1.16) | none |
  | E2C n = 1, spectrum only (8) | 0.0062 (1.03) | 0.049 (18.5) | none |
  | E2C n = 1, spectrum + alignment per bin (26) | 0.0060 (1.01) | 0.0026 (0.97) | none |
  | E2C n = 1, charged, spectrum + alignment (26) | 0.0079 (1.33) | 0.0027 (1.01) | none |
  | E2C n = 0.5, spectrum + alignment (27) | 0.0081 (1.35) | 0.0027 (1.02) | none |
  | E2C n = 2, spectrum + alignment (27) | 0.0090 (1.51) | 0.0033 (1.25) | none |
  | nominal + E2C n = 1 spectrum (15) | 0.0059 (0.99) | 0.0026 (1.00) | 0.0052 (1.00) |
  | nominal + declustering (14) | 0.0059 (0.98) | 0.0026 (0.99) | 0.0051 (0.99) |
  Reading: at n = 1 the axis-free pair spectrum with its alignment, the declustering angles and the one-point
  estimators reach the same statistical precision within about 3%, and combining them gains 1–2%: they carry the
  same information. n ≠ 1 is worse for ρ₀₀ (35% for n = 0.5, 51% for n = 2), charged-only loses 33% in the pair
  spectrum against 8% in the one-point set, and the two moments alone lose 16–19%. The separation spectrum alone
  gives ρ₀₀ at 1.03; its finite σ(Re ρ₊₋) = 0.049 is an inference: acceptance (the selection depends on φ*), to
  be tested with the azimuth-randomised control of the card. What decides between the methods is therefore not the
  statistics but the stability under the model variations, which needs the pair records of the variations
  (re-showers of 12 CPU-hours per variation; scale to be agreed).
- **Model-variation shifts per estimator set from the round-4 records** (2026-12-10; `pairBenchmark.py
  TTsemi_tmpl0_r4 --variations ...`, all read from EOS, 81 s). Shift of ρ₀₀ (fit of the variation's estimator
  means with the nominal response, minus the nominal fit), 400k events per sample:
  | estimators | reseed | CMS recoil | CP5-CR2 | Herwig 7 | Vincia |
  |---|---|---|---|---|---|
  | one-point, jet axis | +0.007 | +0.020 | −0.031 | +0.046 | −0.014 |
  | one-point, finite-boost form | +0.007 | +0.036 | −0.111 | +0.216 | −0.021 |
  | one-point, charged only | +0.010 | +0.024 | −0.030 | +0.042 | −0.033 |
  | two subjets as axes | +0.021 | +0.008 | −0.006 | +0.042 | +0.023 |
  They agree with the 4M-event table of the note (one-point −0.024, +0.049, −0.012; two subjets −0.003, +0.051,
  +0.021 for CP5-CR2, Herwig, Vincia). The reseed column is the noise of this sample size: the note's Monte Carlo
  uncertainty of 0.004 at 4M events scales to about 0.013 here, so only shifts above about 0.03 are resolved at
  400k events, and the +0.021 of the two-subjet reseed is 1.6σ of that. Submitted for the pair records
  (outputs to EOS, round-4 seeds): CP5-CR2 (8 jobs), and one pilot job each for Vincia and Herwig, whose
  reproduction of the round-4 events is to be checked on the pilot before the other 39 jobs.
- **Records moved to EOS** (2026-12-10, on the user's word). Of the 297 files of `vpolgen/records/`, the 144
  that were on EOS (`/store/user/srothman/vpolrecords`) with the same name and size were verified by adler32 and
  deleted from NFS (13.2 GB); the others were copied to the group area
  `/store/group/lpcpfnano/srothman/boostedV/vpolrecords` (group node 336.7 of 350 TB), each verified by adler32,
  and the 13.8 GB of files of at least 20 MB then deleted from NFS; 69 small files (meta files, small tables)
  are in both places. NFS: 219 GB → 172 GB (soft limit 200). `records.py` reads a record from `VPOL_RECORDS`
  if it is there and else from the first of the two EOS directories that has it (default of `VPOL_EOS`, now a
  comma-separated list). Trap: scripts that open a record by its NFS path (not through `records.py`) no longer
  find the moved files; they take an xrootd URL or are changed when met.
- **Note-script rerun over budget** (2026-12-10). Nine full-grid `make_intervals` pieces (configuration All, part
  fc) run at about 2000 s per grid point (21 points, 200 toys), against 43–66 minutes in total for the same
  commands on 2026-12-06; cause unknown. The rerun stood at 85 CPU-hours against its cap of 60. A `condor_rm`
  of the nine was refused by the permission classifier; the decision is with the user.
- **Why the interval jobs were ten times slower** (2026-12-10). Not the migration: the code shipped with the
  full-grid jobs of 2026-12-06 (`code.tgz` of `make_intervals_20261206_152014`: 60–240 s per grid point) differs
  from today's in `bvana/intervals.py`: since then every fit with one parameter fixed adds up to 18 further
  starting points (`feasibleStart`: 6 seeds × 3 blends, introduced for values near the edge of the physical
  range where SLSQP could not reach the constraint), the tolerance on the constraint went from 1e-5 to 1e-4, and
  failed fits are left untested instead of raising. The committed interval tables are therefore a mixture: the
  full-grid diag files of 2026-12-06 from the earlier fit and the later `--points`/`--values` pieces from the
  current one. Consequence for the nine removed jobs: they would have run the current fit on grids whose
  committed diag files come from the earlier one, so identical results were not guaranteed; the assumption
  agreed with the user stands as an assumption, and the combine step run on the committed diag files reproduces
  the committed table. For WP0b: use the further starts only when the standard starts do not give a converged
  fit on the constraint (a change of the procedure: validated by identical intervals on the pieces of
  2026-12-10, and by the coverage test), which should bring the cost back to that of 2026-12-06. The Herwig
  pilot of the pair records (41 CPU minutes, 1.2 GB, 9717 rows) is row-aligned with the round-4 jets of its
  group; the other 39 Herwig jobs are submitted.
- **WP0b step 1: the constrained fit of the intervals** (2026-12-10). Two changes in `intervals.Model.fit`:
  analytic gradients for SLSQP (χ² and both constraints, through `choleskyJacobian`; the review of the library
  found that the minimiser spent its time on finite differences, 460 of 599 runs ending at the iteration limit),
  and the starts on the constraint (`feasibleStart`) only when fewer than two of the standard starts end on the
  constraint at the same χ² (within 1e-6), which is a heuristic and documented as one (with an acceptance term
  the model is a ratio and the problem is not convex). Measured on 75 fits of a ratio model with a weakly
  constrained parameter, a fixed parameter scanned over its physical range: 29.9 s against 233.5 s for the
  earlier behaviour (finite differences, all starts), largest χ² difference 0.0014 (at χ² = 9.19), none found by
  only one of the two. Tests: `choleskyJacobian` against central differences (1.2e-10), the fit with and without
  gradients; both fail with a planted error in the trace term of the Jacobian; `tests.test_intervals` passes (17
  tests). Torch autograd (asked by the user) reproduces the gradient to 1.4e-12 in the coffea container
  (torch 2.14.1; not in the dev environment) but costs 790 µs per gradient against 210 µs for the numpy form, the
  problem having nine parameters: kept as an independent check, not used. Still to do: one piece of
  `make_intervals` on condor against its output of today (intervals identical to the printed digits).
- **Conceptual review of the library** (2026-12-10; `reviews/20261210-library-concept-physics.md`,
  `-framework.md`, two fresh reviewers). No blocking or major finding in either half; 8 minor items and 3 nits,
  replies and fixes pending. Checked on the real sample for the item on the generator density in the response
  reweighting: for the 91592 matched W jets of `TTsemi_tmpl0_r4` the density at the production ρ is positive
  everywhere (minimum 0.049 pooled, 0.018 per charge, against medians of 0.09), so the note's numbers are not
  affected; the top-frame use planned for WP2 and WP3 (ρ₊₊ ≈ 0) is where it matters.
- **Constrained fit of the intervals: barrier method** (2026-12-10, WP0b step 1 continued; item 1 of the physics
  review). The analytic gradient did not cure SLSQP: 99 of 211 runs still ended at the iteration limit, and
  against the best of five settings 3 of 45 pinned fits were more than 1e-3 above the minimum (worst 0.046; with
  2000 iterations or restarts 0.013; trust-constr far worse). Cause: the Cholesky parametrisation is singular on
  the boundary of the physical region, where these fits end. `Model.fit` now minimises χ² − μ log det ρ in the
  free parameters, in which ρ is affine, by damped Gauss-Newton steps for μ decreasing to 1e-10 max(1, χ²), from
  a strictly physical point (`interiorPoint`); convex without an acceptance term (no starts, no agreement
  heuristic), a local minimum along the central path with one. SLSQP is kept as `fitSLSQP` (fixed values without
  a strictly physical point, `thorough`, and the independent method of the tests). On 150 pinned fits (six ratio
  models, a from 0 to 0.2): 1.8 s against 81 s (SLSQP) and 179 s (all starts), none unconverged; at the value
  SLSQP ended at, χ² never above SLSQP's by more than 2.0e-10 max(1, χ²). SLSQP holds a fixed value within 1e-4
  only, which is worth up to 1e-3 in χ² either way at the nominal value (traced case: Re D 5e-6 off, χ² slope
  190). `profileQ` no longer clips: q is relative to the lowest χ² found; `intervals.STATS` counts unconverged
  fits and is printed by `make_intervals`. Tests: `test_intervals` (17), `test_intervalsRatio` (7); planted
  defects seen to fail: μ stopped at 1e-2, the sign of the barrier gradient, the fixed value dropped from ρ. Two
  pieces of `make_intervals` (W⁻, All, Δ: grid point 8, reference 101.9 s for 200 toys; and the full grid) were
  submitted with the new code for the comparison with the outputs of today (`skip-quick`: validated as above).
- **Review of the library: replies and fixes** (2026-12-10). Every item of both review files has a reply; fixes:
  `joint.templates` and `polar.responseMatrix` raise on a non-positive generator density (on the note's samples
  the joint density has its minimum at 0.15 of the median, none ≤ 0 in 158202 events of two of the ten samples;
  the single-W numbers are in the entry above); `run.py` refuses `--lumi` without `--tag`; `settledjet.choose`
  masks the boson match with `GenHadV_found`; unknown keys of a histogram axis are an error; docstring of
  `spin.helicityAnglesP4` on its frame convention. Six new test files with known answers (31 tests, 12 s),
  written by a separate agent, each test seen to fail on a planted defect: `test_lheTruth`,
  `test_recordsSelection`, `test_pairRecords`, `test_helicityFrame`, `test_intervalsRatio`, `test_jointDebiased`.
  Open for the top-frame work (WP2, WP3): the response reweighting is not usable with a reference state on the
  boundary (ρ₊₊ = 0; weights of divergent variance): the method card of that work package chooses between
  response columns from the basis densities without importance weights and a denominator mixed with an isotropic
  part. The samples contain no τ decays of the leptonic W (daughters 11 to 14 only in `TTsemi_tmpl0_r4`), which
  `genSelection` would treat as electrons.
- **Torch in the dev environment** (2026-12-10, asked by the user): torch 2.15.0, CPU build (pip, index
  download.pytorch.org/whl/cpu), in mambaforge `dev`; the coffea container has 2.14.1.
- **Pair records of the variations** (2026-12-10). Nominal (`TTsemi_tmpl0_r4_pairs.npz`, adler32 verified) and
  CP5CR2 (`TTsemi_tmpl0_r4_CP5CR2_pairs.npz`) merged and on EOS next to the recoil variation; Herwig 39 of 40
  groups; Vincia pilot group row-aligned with round 4 (9507 rows, 75 CPU-min, 1.3 GB, 8 MB), groups 1 to 39
  submitted (about 49 CPU-h, 0.3 GB). First shifts of ρ₀₀ against the nominal from the 400k samples
  (`pairBenchmark.py TTsemi_tmpl0_r4 --variations ...`, output `scratch_claude/bench/r5_var2.json`; no MC
  uncertainty on the pair estimators yet, 0.013 on the one-point ones, so only shifts above about 0.03 are
  resolved):

  | estimator set | recoilRF1 | CP5CR2 |
  |---|---|---|
  | one-point, jet axis (nominal) | +0.020 | −0.031 |
  | one-point, finite-boost form | +0.036 | −0.111 |
  | two subjets as axes | +0.008 | −0.006 |
  | declustering, pair frame | −0.008 | +0.004 |
  | pair moments n = 1 | −0.062 | +0.020 |
  | E2C n = 1 spectrum + alignment | −0.018 | +0.009 |
  | E2C n = 1 charged, spectrum + alignment | +0.025 | +0.006 |
  | E2C n = 2 spectrum + alignment | +0.016 | +0.008 |
  | one-point nominal + E2C n = 1 spectrum | +0.004 | −0.017 |

  Reading, to be confirmed once the shifts have uncertainties: the resolved shifts are those of the pair moments
  under the recoil variation and of the one-point forms under colour reconnection (the finite-boost form most);
  the spectrum with the alignment and the declustering sets stay below 0.03 in both.
- **Library review closed; the barrier fit on the real job** (2026-12-10). Both review files have every item
  resolved (framework 6, physics 7). The physics reviewer's independent checks of the barrier fit: against the
  best of `fitSLSQP(thorough)` and trust-constr on 23 ratio models (0, 1 or 4 fixed parameters, the last as in
  the Even configuration) at most 2.7e-6 above, about 2e-10 χ²; for a = 0 on 30 boundary cases within 2.0e-10
  max(1, χ²); the SLSQP fallback at the 16 ends of the ranges of three models holds the fixed value to 5e-15.
  `make_intervals.gridFor` puts grid points on the ends of the range, so the fallback runs in production (0.15
  to 3.7 s per fit). Not covered by a test: the shift of `profileQ` when a fixed-value fit is below the global one
  (only a failed global fit reaches it). On the real job (W⁻, All, Δ, grid point 8, Δ = −0.2, 200 toys, against
  the output of this morning): 3.6 s for the toys instead of 101.9 s; toy q equal within 9.3e-5, critical values
  0.8006 (68.27%) and 3.4185 (95%) in both; observed q equal within 6e-5 from Δ = −0.4 up and at Δ = −1, lower by up to 0.126
  (at q = 3843) at the far points, where SLSQP stopped short. The job is now dominated by the record loading
  (14.8 CPU-min in total against 22.3, 5.5 GB). Herwig pair records: group 1 removed at 2 h CPU (typical 41
  min) and resubmitted.
- **Uncertainty of the variation shifts** (2026-12-10; `records.shiftWithError`, used by `pairBenchmark.py`).
  Definition: the spread of the shift over 50 Poisson bootstrap replicas in which an LHE event has the same count
  in the nominal and in the variation (they are showered from the same events), the response not resampled.
  Test (`tests/test_shiftError.py`): the quoted σ against the spread of the shift over 40 pseudo-experiments, and
  a larger σ when the pairing is destroyed; fails with the nominal not resampled and with independent counts.
  Control on the records: the reseed variation (same physics; one-point and two-subjet sets, 20 fitted
  parameters) has pulls of rms 0.81, none above 3. First version drew one count per event number (they run to
  7e7 for 294k events) and did not finish in 55 minutes; now dense indices. Shifts of ρ₀₀ with σ (400k samples,
  `scratch_claude/bench/r5_var3.json`; this replaces the table of the entry above, same central values):

  | estimator set | reseed | recoilRF1 | CP5CR2 |
  |---|---|---|---|
  | one-point, jet axis (nominal) | +0.007 ± 0.012 | +0.020 ± 0.014 | −0.031 ± 0.012 (−2.7σ) |
  | one-point, finite-boost form | +0.007 ± 0.013 | +0.036 ± 0.015 (+2.4σ) | −0.111 ± 0.012 (−9.4σ) |
  | one-point, charged only | +0.010 ± 0.014 | +0.024 ± 0.015 | −0.030 ± 0.014 (−2.1σ) |
  | two subjets as axes | +0.021 ± 0.012 | +0.008 ± 0.012 | −0.006 ± 0.013 |
  | declustering, pair frame | | −0.008 ± 0.012 | +0.004 ± 0.013 |
  | declustering, soft-drop constituents | | −0.009 ± 0.011 | −0.001 ± 0.013 |
  | pair moments n = 1 | | −0.062 ± 0.014 (−4.4σ) | +0.020 ± 0.015 |
  | E2C n = 1 spectrum + alignment | | −0.018 ± 0.013 | +0.009 ± 0.011 |
  | E2C n = 1 charged, spectrum + alignment | | +0.025 ± 0.020 | +0.006 ± 0.018 |
  | E2C n = 0.5 spectrum | | +0.060 ± 0.020 (+3.0σ) | +0.015 ± 0.024 |
  | E2C n = 2 spectrum + alignment | | +0.016 ± 0.024 | +0.008 ± 0.024 |
  | one-point nominal + E2C n = 1 spectrum | | +0.004 ± 0.013 | −0.017 ± 0.011 |

  Over all sets and parameters the pulls have rms 1.27 (recoilRF1, 82 values, 2 above 3) and 1.66 (CP5CR2, 82
  values, 3 above 3). Reading: the declustering sets and the n = 1 spectrum with the alignment show no shift
  beyond 1.4σ (resolution 0.011 to 0.013) under either variation; the pair moments move under the recoil
  variation; the one-point forms move under colour reconnection, the finite-boost form by 0.11 and the nominal
  one by 0.031 (2.7σ: a deviation, not agreement; the 4M table of the note has the nominal one at the same size).
  Herwig and Vincia pair records are needed before a conclusion; the 400k samples resolve shifts of 0.03, so the
  4M scale is not needed for the shifts seen so far.
- **Herwig pair records and shifts** (2026-12-10). 40 groups merged (`TTsemi_tmpl0_r4_Herwig_pairs.npz` on EOS;
  group 1 had to be resubmitted). Shifts against the nominal (66908 Herwig W jets, 79007 nominal; σ from the
  paired bootstrap, larger than for the Pythia variations; `scratch_claude/bench/r5_herwig.json`):

  | estimator set | ρ₀₀ | Re ρ₊₋ | Re D |
  |---|---|---|---|
  | one-point, jet axis (nominal) | +0.046 ± 0.019 (+2.4σ) | −0.017 ± 0.008 (−2.2σ) | +0.027 ± 0.013 (+2.1σ) |
  | one-point, finite-boost form | +0.216 ± 0.021 (+10.2σ) | −0.022 ± 0.008 | +0.070 ± 0.014 (+5.1σ) |
  | two subjets as axes | +0.042 ± 0.019 (+2.2σ) | −0.011 ± 0.007 | +0.030 ± 0.013 (+2.3σ) |
  | declustering, pair frame | +0.044 ± 0.019 (+2.3σ) | −0.010 ± 0.007 | +0.019 ± 0.013 |
  | declustering, soft-drop constituents | +0.046 ± 0.017 (+2.7σ) | −0.010 ± 0.008 | +0.021 ± 0.011 (+2.0σ) |
  | pair moments n = 1 | +0.052 ± 0.021 (+2.5σ) | −0.010 ± 0.009 | |
  | E2C n = 1 spectrum + alignment | +0.010 ± 0.017 (+0.6σ) | −0.008 ± 0.007 | |
  | E2C n = 1 charged, spectrum + alignment | +0.087 ± 0.021 (+4.2σ) | −0.009 ± 0.007 | |
  | E2C n = 0.5 spectrum + alignment | −0.102 ± 0.021 (−4.8σ) | −0.010 ± 0.007 | |
  | E2C n = 2 spectrum + alignment | −0.018 ± 0.032 | −0.013 ± 0.010 | |
  | one-point nominal + E2C n = 1 spectrum | +0.039 ± 0.018 (+2.1σ) | −0.017 ± 0.008 | +0.029 ± 0.013 |

  Pulls over all sets and parameters: rms 2.49 (82 values, 10 above 3). Reading: under Herwig the one-point,
  two-subjet and declustering sets all move ρ₀₀ by +0.042 to +0.046 (2.2 to 2.7σ each, the same events, so one
  deviation seen several times, of the size of the note's 4M table), the n = 1 all-particle spectrum with the
  alignment by +0.010 ± 0.017; charged-only, n = 0.5 and the finite-boost form move by 0.09 to 0.22. Whether the
  n = 1 spectrum is really more stable than the one-point set under Herwig is not established: the difference
  of the two shifts, 0.036, has no uncertainty yet (the sets share events; the bootstrap replicas give it, next
  step), and CP5CR2 and recoilRF1 show no such difference. If it holds at the 400k size with that uncertainty
  near 0.02, this is the case for the 4M scale (Herwig only).
- **Differences of the shifts between estimator sets** (2026-12-10). `shiftWithError` now draws the bootstrap
  counts per event of the whole records, so that every set sees the same replicas, and returns them;
  `pairBenchmark.py` gives the shift of each set minus that of the nominal one-point set with the spread of the
  replica differences (`scratch_claude/bench/r5_var4.json`). ρ₀₀:

  | estimator set minus one-point nominal | Herwig | recoilRF1 | CP5CR2 |
  |---|---|---|---|
  | one-point, finite-boost form | +0.171 ± 0.004 | +0.017 ± 0.003 | −0.080 ± 0.003 |
  | one-point, charged only | −0.003 ± 0.006 | +0.004 ± 0.006 | +0.001 ± 0.006 |
  | two subjets as axes | −0.004 ± 0.007 | −0.012 ± 0.007 | +0.025 ± 0.006 (+4.4σ) |
  | declustering, pair frame | −0.002 ± 0.008 | −0.028 ± 0.007 (−3.9σ) | +0.034 ± 0.008 (+4.6σ) |
  | declustering, soft-drop constituents | +0.001 ± 0.007 | −0.029 ± 0.007 (−4.4σ) | +0.030 ± 0.007 (+4.5σ) |
  | pair moments n = 1 | +0.006 ± 0.015 | −0.081 ± 0.014 (−5.9σ) | +0.051 ± 0.018 (+2.9σ) |
  | E2C n = 1 spectrum + alignment | −0.036 ± 0.010 (−3.7σ) | −0.037 ± 0.008 (−4.6σ) | +0.040 ± 0.008 (+5.0σ) |
  | E2C n = 1 charged, spectrum + alignment | +0.042 ± 0.017 (+2.4σ) | +0.005 ± 0.015 | +0.037 ± 0.015 (+2.4σ) |
  | E2C n = 0.5 spectrum + alignment | −0.148 ± 0.020 | +0.004 ± 0.013 | +0.049 ± 0.016 (+3.0σ) |
  | E2C n = 2 spectrum + alignment | −0.064 ± 0.027 (−2.4σ) | −0.004 ± 0.022 | +0.039 ± 0.020 |
  | one-point nominal + E2C n = 1 spectrum | −0.007 ± 0.002 (−2.9σ) | −0.015 ± 0.003 (−4.7σ) | +0.014 ± 0.003 (+4.3σ) |

  Reading (inference, pending the control below): the sets respond differently to the model variations, with
  differences resolved at 0.007 to 0.010. The n = 1 all-particle spectrum with the alignment differs from the
  one-point set under all three (−0.036, −0.037, +0.040), in each case toward a smaller shift (absolute shifts
  +0.010, −0.018, +0.009 against +0.046, +0.020, −0.031). The declustering sets follow the one-point set under
  Herwig and the spectrum under the two Pythia variations. The uncertainty of a difference has no control on a
  sample without a physics change for the pair sets yet (for the one-point against the two-subjet set the reseed
  gives +0.014 with σ near 0.007): pair records of the reseed sample submitted (`r5_reseed_pairs`, 8 jobs, seeds
  of `TTsemi_tmpl0_r4_reseed`, 0.35 GB; user quota 96.9%).
- **Reseed control of the pair sets and of the differences between sets** (2026-12-10). Pair records of the reseed
  sample merged (`TTsemi_tmpl0_r4_reseed_pairs.npz` on EOS, 8 jobs). No physics change, so every shift and every
  difference to the one-point set should be zero (`scratch_claude/bench/r5_reseed.json`): shifts, 82 values, pull
  rms 1.10, one above 3 (3.1); differences, 77 values, pull rms 1.14, largest 2.6. For ρ₀₀: two subjets minus
  one-point +0.014 ± 0.007 (2.0σ), declustering pair frame +0.012 ± 0.007, n = 1 spectrum with alignment
  +0.010 ± 0.008, pair moments +0.027 ± 0.014; the n = 2 spectrum shifts by +0.055 ± 0.019 (2.9σ, a deviation in a
  null test; the n = 2 sets share events and all ρ₀₀ values of this one reseed are positive, so it is one
  fluctuation counted several times, but it is not explained). Reading: the bootstrap uncertainty is right to
  about 15% (possibly low by that much). The differences of the entry above for the n = 1 spectrum with the
  alignment (3.7, 4.6, 5.0σ, opposite in sign to the one-point shift each time) and for the declustering sets
  under the Pythia variations (3.9 to 4.6σ) stay above 3σ with the uncertainty inflated by 15%; those quoted at
  2.4 to 3.0σ do not count as established.
- **Vincia pair records and shifts** (2026-12-10). Chunks 29 and 36 hang in the pair-record production with the
  round-4 seeds (twice, 2 h CPU against 47 to 75 min); merged without them (38 groups,
  `TTsemi_tmpl0_r4_vincia1_pairs.npz` on EOS). The round-4 jet records have these chunks, so `pairBenchmark.py`
  now leaves out jets without pair records (4413 of 88890) for every set of the variation. 72991 W jets
  (`scratch_claude/bench/r5_vincia.json`). ρ₀₀:

  | estimator set | shift | minus one-point nominal |
  |---|---|---|
  | one-point, jet axis (nominal) | −0.014 ± 0.016 | |
  | one-point, charged only | −0.033 ± 0.018 | −0.019 ± 0.005 (−3.6σ) |
  | two subjets as axes | +0.022 ± 0.017 | +0.037 ± 0.007 (+5.3σ) |
  | declustering, pair frame | +0.051 ± 0.017 (+3.0σ) | +0.065 ± 0.009 (+7.5σ) |
  | declustering, soft-drop constituents | +0.052 ± 0.016 (+3.2σ) | +0.066 ± 0.008 (+8.5σ) |
  | pair moments n = 1 | +0.593 ± 0.020 | +0.608 ± 0.016 |
  | E2C n = 1 spectrum + alignment | +0.026 ± 0.016 (+1.6σ) | +0.040 ± 0.008 (+5.2σ) |
  | E2C n = 1 charged, spectrum + alignment | +0.075 ± 0.022 (+3.3σ) | +0.089 ± 0.017 |
  | E2C n = 0.5 spectrum + alignment | +0.087 ± 0.020 (+4.5σ) | +0.102 ± 0.015 |
  | E2C n = 2 spectrum + alignment | −0.234 ± 0.039 (−6.0σ) | −0.219 ± 0.037 |
  | one-point nominal + E2C n = 1 spectrum | +0.002 ± 0.016 | +0.017 ± 0.003 (+5.1σ) |

  The pair moments (+0.59, charged +1.05) were checked for a defect in the records: the mean columns of the
  Vincia pair records are within a few per cent of the nominal ones (S1 0.2318 against 0.2270, S2 0.1071 against
  0.1049, first spectrum bin 0.092 against 0.083), so the estimator 2 S1²/S2 moves by 2% and the shift is its
  weak dependence on ρ₀₀ against a real change of the separation spectrum (inference from the means; not a
  defect of the production).
  Summary over the four variations (Herwig, recoilRF1, CP5CR2, Vincia), ρ₀₀ shift of the candidate sets:
  one-point nominal +0.046, +0.020, −0.031, −0.014; declustering (pair frame) +0.044, −0.008, +0.004, +0.051;
  n = 1 spectrum with alignment +0.010, −0.018, +0.009, +0.026 (σ 0.011 to 0.019 each). The n = 1 all-particle
  spectrum with the alignment has the smallest largest shift (0.026 against 0.046 and 0.051); n = 0.5, n = 2,
  charged-only spectra and the pair moments are not stable (0.09 to 0.6 under Vincia or Herwig). No set is
  stable under all four at the 0.01 level, and the 400k samples decide this ranking only where the differences
  exceed 3σ (reseed entry above).
- **Memory pass on the record loading** (WP0b, 2026-12-11; sub-agent, diff read and outputs re-checked by the lead).
  `records.setColumns(patterns)`: the loaders read, of the jet-level record kinds (`KIND_PREFIX`), only the join
  keys, `LOADER_COLUMNS` and the columns a script declares in its `COLUMNS` (a missing column raises); `pool`
  releases each part column by column. Further: bootstrap counts as uint8 filled row by row (same values and
  generator state; make_syst, make_polsim), make_top one W kind at a time, make_estimators without the copies of
  the estimator arrays and without the nominal records in the staged-shower section. Outputs: quick `.tex`, npz
  and stdout identical to before for every converted script (make_methods and make_polsim stop in quick mode with
  the same error before and after; their tables up to it and the loaded tables are equal); full-size
  make_precision (2.18 GB, was 4.3; 1.16 CPU-h) and make_estimators (3.30 GB, was 9.32; 2.32 CPU-h) byte-identical
  to the committed files, except five stale `\estLo*` macros in `numbers_estimators.tex` that the script no longer
  writes and nothing uses (file replaced by the regenerated one). Memory requests from now on: make_estimators
  5000, make_polsim 4500, make_recoil / make_deltaresponse / make_spinres 4000, make_precision / make_intervals
  3500, make_syst / make_methods / make_top 3000, make_mccheck 2500 (those not yet run at full size are estimates
  from the quick peaks; the next full run's condor log settles them). Batch: 9.8 CPU-h. The quick-mode failures of
  make_methods (ZeroDivisionError in fitTotal) and make_polsim (fitTheta in splitTest) are older than this pass
  and open.
- Benchmark code committed with this entry: `records.shiftWithError` (paired bootstrap, entries above), its test,
  and `pairBenchmark.py` (shift uncertainties, differences to the first set, jets without pair records left out).
- **Interval table regenerated with the barrier solver** (2026-12-11). Pilot (W⁻, Even, ρ₀₀): grid, observed q and
  the 21 × 200 toy q identical to the earlier piece (the Even configuration never reaches the boundary fit: its
  fit counter is empty), so only the 34 pieces of the configuration All were rerun (both charges: 8 parameter
  scans, 8 extra Δ values, the Bayesian part; the W⁻ Δ scan as one job instead of 21); Even and coverage pieces
  kept. 9 to 25 CPU-min per piece (0.3 to 2.6 h before), 0.8 GB, about 7.5 CPU-h in all; no fit unconverged in
  the pieces read. Table against the committed one: every entry equal except the W⁻ Δ row of All: Gaussian σ
  0.4044 (was 0.4038), 68% interval [−0.125, 0.446] (was [−0.113, 0.446]), 95% [−0.416, 0.458] (was [−0.415,
  0.458]); `\intAllDeltaminusFCHalf` 0.2853 (was 0.2793). Cause: this scan now has one random stream instead of
  one per grid point (the replicas behind σ and the toys differ); the solver itself reproduces the toy q of a
  given stream to 9e-5 (entry of 2026-12-10), and the W⁺ rows, same streams with the new solver, are unchanged.
  The toy noise of that interval end, from resampling the 200 toys per grid value, is 0.016 (upper end 0.001,
  half-width 0.008): the change of 0.012 is within it.
- Worker node `cmswn2269` ran three of these jobs 5 to 15 times slower than the others (reading records 22
  CPU-min against 45 s; one job removed at 129 CPU-min): a slow node, not the code. `make_intervals.py` now prints
  the CPU time per stage, which showed it; a job much slower than its siblings is resubmitted with
  `condor_qedit ... Requirements '(Machine != "<node>")'`. The stage lines also show that building the responses
  and their replicas takes 520 of the 570 s of a piece: the next target of the CPU pass (WP0b item 3).
- **Response replicas from one density basis** (WP0b item 3, 2026-12-11). `polar.responseMatrix` needs of the
  angles only the nine per-event density ratios (THETA origin and unit steps over the generated density);
  `responseReplicas` now computes them once (`_densityBasis`) and each replica is two matrix products
  (`_responseOfBasis`), instead of nine density evaluations per replica. Same random stream. 400k events, 12
  estimators, 10 replicas: 1.4 s (was 11.8 s), results equal to 1.4e-15; `tests.test_polar`, `test_intervals`,
  `test_jointDebiased` pass (45 tests). Real piece (W⁻, All, Δ = 0.42, 200 toys): responses and replicas 22 s (was
  520 s), job 1.6 CPU-min (was 9.6); observed q, toy q and σ equal to the piece of the table within 3.4e-11.
- **Analysis and report as two steps: make_precision** (WP0b, 2026-12-11; sub-agent, diff read and the report
  step rerun by the lead). `make_precision.py --compute <samples>` (condor) writes the unrounded numbers to
  `result_precision.json` (`anResults.writeResult`; in `out.tar` and copied to EOS by the job, with the samples,
  the job and the code version in `meta`); `make_precision.py` without arguments reads it (`VPOL_RESULTS=<dir>` or
  EOS) and writes the four `.tex` files and the figures in 3 s. `quick.py` runs both steps. Checks: quick-mode
  `.tex` and figures byte-identical to the one-step script; full size (job `make_precision_20261211_050030`,
  0.40 CPU-h, 2.1 GB; was 1.16 CPU-h before the replica change) plus the report from EOS byte-identical to the
  four committed `.tex`; `make_intervals --combine` and a quick fc piece unchanged. Open: the report step still
  imports `records` and `bvana` (make_intervals takes its helpers from this module); the non-lazy job environment
  line was only parsed by a dry run. Recipe for the next scripts: keep the reference outputs first; `compute()`
  returns raw values with the same call order and random streams, `report()` has every format and figure;
  `--compute` for the analysis step; module-level names other scripts import stay; quick and full `cmp`.
- **Quick mode: subsample by a hash of the event number** (2026-12-11; sub-agent, diff read by the lead). The
  quick runs of make_methods (ZeroDivisionError) and make_polsim (fitTheta not converging) failed because the
  subsample kept `event % 10 == 0` while the scripts split samples by an event-number residue (`event % 20`
  pseudo-experiments: 18 of 20 empty; LHE-row parity: all kept rows even). `records.quickKeep` keeps about 1 in
  10 by a splitmix64 hash; `tests.test_records.test_quick_splits` (each class of `event % 2` and `% 20` keeps a
  tenth within 4σ) fails with the old rule; an empty split in the two scripts is now a ValueError naming it.
  Full size is untouched by construction; make_polsim at full size is byte-identical to the committed files.
  Every quick stamp is invalidated by the change.
- **Quadratic moments of make_methods are rank-deficient** (found by the same full-size check; open). The 47
  quadratic-moment observables have 4 exact linear dependencies (Qdip × sD = sQdip × D over the cos and sin
  components), so their covariance has condition number 1e17 and its inverse is rounding noise: the
  responses before and after the density-basis change differ by 1e-15, the other three methods are bit-identical,
  and the quadratic-moment pool biases move by up to 4.6σ (Im ρ₊₋ of W⁻: +3.41 → −1.19 in units of σ). The
  committed quadratic-moment closure and replica numbers are therefore not reproducible (the σ table is).
  **Fixed** (2026-12-11): `make_methods.quadratic` leaves out the four sQdip × D products (43 observables), and
  every method and charge draws from its own random stream (before, one stream for all, so that the 43 instead
  of 47 normal numbers per toy moved the toys of every later method). Full-size jobs
  `make_methods_20261211_065807` and `_065810` (`--swap`). Changes of the generated numbers, all explained by
  these two changes: (i) quadratic moments of the W⁻: pull widths with replicas 0.28–0.68 → 0.97–1.01 (swap
  0.98–1.02), pool-bias errors 1.8–4.8 → 1.1–1.2, replica outliers 3 → 0, std over robust spread 2.4 → 1.1; the
  "second minima" inference of the note was wrong, the cause was the singular covariance; the note now says that
  all four methods close and the item is dropped from the open points; (ii) every toy-based number of every
  method (pull means and widths, pool-bias errors, replica-pull means) moves within its noise because of the
  new streams; the central pool biases, the precisions σ and the control counts are unchanged (odd σ of the
  quadratic moments by up to 3%); (iii) χ² of the 40 template-fit pull means 56/40 (p = 0.05, "marginal excess"
  in the note) → 44/40 (p = 0.30), swap 34/40 (0.74): the excess was a fluctuation of the old stream, and the
  sentences about it are rewritten; (iv) `numbers_methods_swap.tex` was stale (213 macros of 12-09) and is
  replaced (336 macros).
  Watched, not explained: over four independent 43-observable runs the 40 replica-pull means have rms 0.146,
  0.124, 0.128, 0.118, against the quoted error of a mean of 0.10–0.13 (pooled ratio about 1.1); the largest
  entries (0.39 ± 0.10 and 0.33 ± 0.11 in the first run) do not recur at the same place with another stream, so
  there is no bias of one entry, but the error from 30 per-replica means may be 10% low.
- **An EOS record overwritten by an empty file, and restored** (2026-12-11 06:08 to 06:26). A local run of a
  sub-agent with `VPOL_RECORDS` on the shared NFS directory was killed during `records.fetch`, which left an
  empty `TTsemi_tmpl9_r4_MPIoff_jets.npz` there; `submit_an.py` then staged it over the 134 MB EOS copy (it
  replaced any EOS file of another size). Restored from the eight group archives on EOS with
  `submit_templates.py --merge-local` in scratch: the tt record merged the same way equals the intact EOS one
  array by array, the jets rows (391421) match the intact variants record; uploaded (133708094 bytes, adler32
  e3b4fdcc). Fixes: `submit_an.py` never replaces an `.npz` on EOS (empty local file skipped with a warning, another
  size is an error); `records.fetch` copies to a temporary name and renames. The empty NFS file is left for the
  user to remove. Rule for sub-agents from now on: a private `VPOL_RECORDS` for local runs.
- **make_estimators, make_syst, make_recoil in two steps** (2026-12-11; sub-agent, verified by the lead). Each
  has `--compute` (condor; `result_estimators.json`, `result_syst.json` or `result_syst_nowindow.json`,
  `result_recoil.json` on EOS) and the report step without arguments. Quick mode: `.tex` byte-identical to the
  one-step scripts for make_estimators, make_recoil and make_syst --nowindow (same code tree, condor). Full
  size (jobs `make_estimators_20261211_060755` 1.07 CPU-h, `make_syst_20261211_060800` 0.97 and `_060803`
  1.23, `make_recoil_20261211_060806` 0.95), report from the EOS results in scratch: every `.tex` byte-identical
  to the committed one, except `numbers_syst.tex`, which is identical to the output of the last one-step job
  (`make_syst_20261210_112928`): the committed file lacked the 39 `\syst*RhoZeroComb{,Err,Sig}` macros (no value
  of an existing macro changes, the text uses none of the new ones); it is replaced.
- **make_methods, make_polsim, make_deltaresponse, make_spinres in two steps** (2026-12-11; sub-agent, report
  steps rerun by the lead). Results `result_methods[_swap].{json,npz}`, `result_polsim.json`, seven
  `result_deltaresp*.json`, `result_spinres.json` on EOS. Quick mode: `.tex` identical to the one-step scripts
  on the same tree. Full size (11 jobs, 0.9 CPU-h; make_polsim 32 CPU-min and 1.4 GB, make_methods 8 and 5.5
  CPU-min, the rest below 2 CPU-min): the reports from EOS write 24 `.tex` files byte-identical to the committed
  ones; the four tables that are not committed (`methods_table_{closure,replica}_swap`,
  `deltaresp_table_Partons{,NoB}`) equal the outputs of the last one-step jobs. Known and left: the W⁻
  permutations of make_methods draw from the last per-method stream of the W⁺ (deterministic; a change would
  move the W⁻ control numbers); `make_spinres --compute` reads `precEvenRhoZero` from `numbers_precision.tex`,
  so a change of that file needs a new compute; `meta.samples` of `result_spinres.json` omits the
  `TTsemi_incl0-9_r4` set; without fsspec-xrootd a missing result raises instead of being skipped (also in
  make_syst). The quick stamp of make_polsim is stale (lines re-wrapped after the submission).
- **Small fixes after the conversion** (2026-12-11). (i) `make_methods`: the permutations of the two
  no-information controls draw from a stream per charge (before, the W⁻ ones from the last method stream of the
  W⁺); jobs `make_methods_20261211_090001` and `_090007`. Only the control rows of the precision table move
  (noise of a quantity that scatters about zero): the count of even parameters without information in the
  angle-permuted control is 4 of 5 for the linear moments of the W⁻ (was 5; σ = 0.37, 99 times the real one) and
  5 for the learned observables of the W⁺ (was 4). The note said "the same holds for every method and charge",
  which was already untrue after the morning's regeneration; the sentence now quotes generated numbers
  (`\methCtrlFinite`, `\methCtrlMinRatio`). All closure and replica numbers are unchanged. (ii) `make_spinres`
  reads `precEvenRhoZero` in the report step (output identical). (iii) `anResults._read` raises
  FileNotFoundError when xrdcp fails, so that a missing result is skipped on the path without fsspec-xrootd.
- **MadEvent decay-angle artifact: bounded diagnostic, cause not found** (2026-12-11; sub-agent, 4.9 CPU-hours of
  the 6 allowed; MadGraph 3.6.4, all tests with a massless b so that the physical ρ₊₊ is 0; files in
  `scratch_claude/medbg/`). (1) The generation code `matrix1_orig.f` has the same HELAS calls, colour algebra
  and helicity sum as the standalone one; the helicity filter drops only exactly-zero amplitudes (code reading).
  (2) The artifact is in the weighted events before unweighting: 2.56M weighted events of four runs give ρ₊₊ =
  −0.0028 ± 0.0003, the unweighted events of the same runs −0.0024 ± 0.0004: unweighting and the combination of
  channels are excluded; the single-diagram qq̄ subprocess has it too (−0.0040 ± 0.0009), which excludes the
  multichannel weights. (3) Forcing exactly four refine iterations per job (so that the kept iteration does not
  depend on its own outcome) does not remove it: −0.0045 ± 0.0005, more negative than the default by 2.9σ.
  Inference, not shown: the weights are not exactly integrand over sampling density in `dsample.f` (grid
  dependence); its test is more points per iteration or a gridpack from one fixed grid, about 1 CPU-hour per
  configuration. (4) Top decays at rest (4M each of two processes) are off in the other direction: ρ₊₊ =
  +0.0010 ± 0.0002, ⟨P₂⟩ 0.5% too small: a different pattern, not the tt artifact. (5) No matching report in
  the release notes to 3.8.1. Found on the way, not the cause: in 3.6.4 `combine_runs.copy_events` gives every
  event of a split channel the same weight (fixed upstream in 3.6.7); it moves ρ₊₊ by +0.0005. Routes that give
  physical decays: MadSpin (under test at 6M), redrawing the W polar angle from the matrix element, or
  reweighting it.
- **WP3a benchmark corrected: LHE pairing, 200 replicas, like-for-like precision** (2026-12-11; sub-agent
  wp3a-fixes; replies in `reviews/20261211-wp3a-benchmark.md`). This entry replaces several earlier tables and
  readings:
  - from "WP3a benchmark, first result": the precision table and its "within about 3%";
  - "Uncertainty of the variation shifts", "Herwig pair records and shifts" and "Differences of the shifts between
    estimator sets";
  - from "Reseed control of the pair sets": "right to about 15%" and the decisions taken after a 15% inflation;
  - from the summary of "Vincia pair records and shifts": "smallest largest shift" and "no set is stable under all
    four at the 0.01 level".

  The user's decision of 2026-12-11 that accepts "no set stable at 0.01" (questions file) rests on that summary.
  Causes:
  - The paired bootstrap paired the samples by `event`. That column names the same LHE event in the nominal and in
    reseed, recoilRF1 and CP5CR2 (8 groups of 50k), but not in Herwig and Vincia (40 groups of 10k, permuted LHE
    record). Of the 4371 Herwig candidate rows that share an event number with the nominal, 1188 were the same LHE
    event (Vincia: 1370 of 5009). Their σ was therefore that of independent samples.
  - 50 replicas (σ known to 10%), and tables from three code versions.
  - The spectrum-only sets were fitted with an unconstrained Im ρ₊₋, and two spectrum-only rows were labelled as
    spectrum + alignment.

  Code changes:
  - `records.shiftWithError(..., ids, nIds)` pairs the samples by LHE id. It refuses ids whose rows differ in θ* or
    φ* (`records.checkPairing`, 1e-6 rad): the mapped ids of all five variations pass, the event numbers of Herwig
    and Vincia are refused. With `nIds`, every set and every variation shares the counts of each LHE event.
  - `pairBenchmark.py` maps the ids with `lheMap` and fits the spectra alone for ρ₀₀ alone. Its precision ratios
    are taken against the one-point set fitted for the same free parameters. It prints the stability summary
    (`worstShifts`) and the pull statistics of the null control (`pullControl`); `--combine` merges runs of one
    variation each.
  - Tests: `tests/test_shiftError.py` (3 tests, 10 s). They were seen to fail on pairing by event, on a removed
    guard, on an LHE map shifted by one event, with `nIds` ignored, with independent counts, and with σ scaled by
    1.15 or by 0.85 (replies to items 1 and 3).

  Runs: from `analysis/studies/vpol` with `PYTHONPATH=$PWD/../..:$PWD`, records read from EOS, `VPOL_RECORDS`
  private. `pairBenchmark.py TTsemi_tmpl0_r4 --variations TTsemi_tmpl0_r4_<v> --nboot 200 --out bench/r6_<v>.json`
  for v = Herwig, recoilRF1, CP5CR2 and vincia1 (the reseed with `--controls`), each in 190–210 s and 2.1–2.3 GB.
  Then `--combine` of the five into `scratch_claude/bench/r6_all.json` (log `r6_all.log`, tables `r6_tables.md`).

  Prediction, written before reading: the central values do not change; σ stays the same within the replica
  noise for reseed, recoilRF1 and CP5CR2, and is 10–35% smaller for Herwig and Vincia. Result: the central values
  are equal to 1e-12. The median of σ(ρ₀₀) new/old is 0.96, 1.01, 1.14, 0.85 and 0.78 (reseed, recoilRF1, CP5CR2,
  Herwig, Vincia). The rise for CP5CR2 was not predicted. Its cause is the 50 replicas of `r5_var4`, which came out
  low: the one-point σ is 0.0096 there, 0.0115 in `r5_var3` (other replicas) and 0.0116 now.

  Precision on the nominal sample (79007 W jets): σ(ρ₀₀) per 100 fb⁻¹, and its ratio to the one-point set fitted
  for the same parameters. The reference σ is 0.00604 with 5 free parameters, and 0.00582 with 3 free or with ρ₀₀
  alone.
  | estimator set (free) | σ(ρ₀₀) | ratio |
  |---|---|---|
  | declustering, pair frame (5) | 0.00611 | 1.01 |
  | two subjets as axes (5) | 0.00622 | 1.03 |
  | one-point, charged only (5) | 0.00652 | 1.08 |
  | E2C n = 1 spectrum + alignment (3) | 0.00608 | 1.045 |
  | E2C n = 1 spectrum (1) | 0.00608 | 1.045 |
  | pair moments n = 1 (3) | 0.00721 | 1.24 |
  | E2C n = 1 charged, spectrum + alignment (3) | 0.00800 | 1.37 |
  | E2C n = 0.5 spectrum + alignment (3) | 0.00816 | 1.40 |
  | E2C n = 2 spectrum + alignment (3) | 0.00930 | 1.60 |
  | one-point nominal + declustering (5) | 0.00592 | 0.98 |

  Reading: at n = 1, the spectrum, the declustering and the two-subjet sets are 1 to 5% less precise for ρ₀₀ than
  the one-point set fitted for the same parameters. At n = 1 the alignment adds nothing to ρ₀₀.

  Shift of ρ₀₀: the fit of the variation minus that of the nominal, both with the nominal response, with σ from the
  LHE-paired bootstrap. In brackets: the number of fitted parameters. Last column: (|shift| − 0.01)/σ for Herwig,
  recoilRF1, CP5CR2 and Vincia, in that order.
  | estimator set (free) | reseed | Herwig | recoilRF1 | CP5CR2 | Vincia | excess over 0.01 |
  |---|---|---|---|---|---|---|
  | one-point, jet axis (5) | +0.007 ± 0.011 | +0.046 ± 0.012 | +0.020 ± 0.013 | −0.031 ± 0.012 | −0.014 ± 0.012 | 2.9, 0.8, 1.8, 0.4 |
  | one-point, finite-boost form (5) | +0.007 ± 0.012 | +0.216 ± 0.013 | +0.036 ± 0.013 | −0.111 ± 0.012 | −0.020 ± 0.012 | 15.5, 2.0, 8.4, 0.8 |
  | one-point, charged only (5) | +0.010 ± 0.013 | +0.042 ± 0.014 | +0.024 ± 0.014 | −0.030 ± 0.013 | −0.033 ± 0.014 | 2.4, 0.9, 1.5, 1.7 |
  | two subjets as axes (5) | +0.020 ± 0.012 | +0.042 ± 0.013 | +0.008 ± 0.012 | −0.006 ± 0.012 | +0.022 ± 0.013 | 2.4, −0.2, −0.4, 1.0 |
  | declustering, pair frame (5) | +0.018 ± 0.012 | +0.044 ± 0.013 | −0.008 ± 0.012 | +0.004 ± 0.012 | +0.051 ± 0.013 | 2.6, −0.1, −0.6, 3.3 |
  | declustering, soft-drop constituents (5) | +0.016 ± 0.011 | +0.046 ± 0.013 | −0.009 ± 0.012 | −0.001 ± 0.011 | +0.052 ± 0.012 | 2.8, −0.1, −0.8, 3.4 |
  | pair moments n = 1 (3) | +0.033 ± 0.014 | +0.052 ± 0.016 | −0.062 ± 0.014 | +0.020 ± 0.015 | +0.593 ± 0.018 | 2.7, 3.7, 0.7, 32 |
  | E2C n = 1 spectrum (1) | +0.016 ± 0.012 | +0.009 ± 0.013 | −0.017 ± 0.012 | +0.008 ± 0.011 | +0.026 ± 0.012 | −0.1, 0.6, −0.2, 1.3 |
  | E2C n = 1 spectrum + alignment (3) | +0.017 ± 0.012 | +0.010 ± 0.013 | −0.018 ± 0.012 | +0.009 ± 0.011 | +0.026 ± 0.012 | −0.0, 0.6, −0.1, 1.3 |
  | E2C n = 1 charged, spectrum + alignment (3) | +0.019 ± 0.018 | +0.087 ± 0.018 | +0.025 ± 0.017 | +0.006 ± 0.017 | +0.075 ± 0.018 | 4.3, 0.8, −0.2, 3.6 |
  | E2C n = 0.5 spectrum + alignment (3) | +0.001 ± 0.018 | −0.102 ± 0.017 | +0.024 ± 0.017 | +0.018 ± 0.018 | +0.087 ± 0.018 | 5.4, 0.8, 0.4, 4.2 |
  | E2C n = 2 spectrum + alignment (3) | +0.055 ± 0.021 | −0.018 ± 0.025 | +0.016 ± 0.022 | +0.008 ± 0.021 | −0.234 ± 0.039 | 0.3, 0.3, −0.1, 5.7 |
  | one-point nominal + E2C n = 1 spectrum (5) | +0.012 ± 0.011 | +0.039 ± 0.012 | +0.004 ± 0.012 | −0.017 ± 0.011 | +0.002 ± 0.012 | 2.4, −0.5, 0.7, −0.6 |
  | one-point nominal + declustering (5) | +0.012 ± 0.011 | +0.045 ± 0.012 | +0.007 ± 0.012 | −0.015 ± 0.011 | +0.014 ± 0.012 | 2.9, −0.3, 0.5, 0.3 |

  The other sets (the charged n = 0.5 and n = 2 spectra, the charged pair moments, the spectrum-only twin of each
  row) are in `r6_tables.md`. Every spectrum-only shift agrees with that of its spectrum + alignment twin within
  0.006.

  Differences to the one-point set, ρ₀₀ (the sets share events, so σ is the spread of the replica differences):
  | estimator set minus one-point | reseed | Herwig | recoilRF1 | CP5CR2 | Vincia |
  |---|---|---|---|---|---|
  | two subjets as axes | +0.014 ± 0.007 | −0.004 ± 0.008 | −0.012 ± 0.007 | +0.025 ± 0.007 | +0.037 ± 0.006 |
  | declustering, pair frame | +0.012 ± 0.006 | −0.002 ± 0.007 | −0.028 ± 0.006 | +0.034 ± 0.007 | +0.065 ± 0.006 |
  | E2C n = 1 spectrum + alignment | +0.010 ± 0.008 | −0.036 ± 0.008 | −0.037 ± 0.007 | +0.040 ± 0.007 | +0.040 ± 0.007 |
  | one-point, charged only | +0.003 ± 0.006 | −0.003 ± 0.006 | +0.004 ± 0.006 | +0.001 ± 0.006 | −0.019 ± 0.006 |
  | one-point nominal + E2C n = 1 spectrum | +0.005 ± 0.002 | −0.007 ± 0.003 | −0.015 ± 0.003 | +0.013 ± 0.003 | +0.016 ± 0.003 |

  Null control (reseed):
  - 70 pulls of all fitted parameters, rms 1.06. The correlation of the pulls over the replicas gives a null range
    of [0.73, 1.21] (68%) and [0.57, 1.52] (95%), and 7.6 effective independent values.
  - The largest pull is 3.08 (Re ρ₊₋ of the n = 2 spectrum + alignment); a largest pull at least that large has
    probability 0.06 under the null.
  - The 65 differences to the one-point set have rms 1.14, largest 2.9.
  - If the true σ were 1.15, 1.3 or 1.5 times the quoted one, an rms at or below 1.06 would have probability 0.45,
    0.28 and 0.13. This control therefore excludes only gross errors; the calibration of σ to about ±10% rests on
    the unit test (σ/spread 0.94 to 1.07 over 150 pseudo-experiments).

  The pulls of the variations have rms 3.21 (Herwig, 20 of 70 above 3), 1.28 (recoilRF1, 1), 1.60 (CP5CR2, 2) and
  5.31 (Vincia, 12).

  Conclusions for ρ₀₀ from the 400k samples:
  - **Not stable at 0.01** (shift beyond 0.01 by more than 3σ): the finite-boost one-point form (Herwig, CP5CR2),
    the pair moments (recoilRF1, Vincia), the charged n = 1 spectra (Herwig, Vincia), the n = 0.5 spectra (Herwig,
    Vincia), the n = 2 all-particle spectra (Vincia) and, just (3.3σ and 3.4σ), the declustering sets under Vincia.
  - **Not established**: for the one-point nominal set the excess over 0.01 is 2.9σ (Herwig), below 3σ. The other
    one-point forms, the two-subjet set and the combined sets reach at most 2.9σ.
  - **Compatible with stability**: the n = 1 all-particle spectrum, with or without the alignment, is compatible
    with |shift| ≤ 0.01 under all four variations (largest excess 1.3σ, Vincia). It is not shown to be stable,
    since a shift is resolved only to 0.011–0.013.
  - **Ranking not established.** The n = 1 spectrum has the smallest largest shift of all sets (0.026, Vincia).
    The largest shift is greater by 0.020 ± 0.011 (1.8σ) for the one-point nominal set (0.046, Herwig), by
    0.025 ± 0.010 for the declustering set and by 0.016 ± 0.013 for the two-subjet set. The two n = 1 spectrum sets
    have the smallest largest shift in 68% of the replicas. No ranking difference reaches 3σ, so none is claimed.
    The bootstrap bias of this minimum over sets of a maximum over variations is +0.003. Inference: small against
    σ, though its sign is not reliable from a bootstrap of a non-smooth statistic.
  - **Resolved**: the n = 1 spectrum and the one-point set respond differently to every variation (differences of
    4.7σ to 5.7σ). The spectrum's shift is closer to zero under Herwig and CP5CR2, further from zero under Vincia,
    and of about the same size under recoilRF1. The declustering sets follow the one-point set under Herwig and
    differ from it under the Pythia variations and Vincia (4.5σ to 11.6σ).

  For the user: "no set stable at 0.01" is not supported for the n = 1 spectrum. Deciding its stability, and the
  ranking, needs larger samples: the 4M scale-out, which waits for the shower production plan.
- **MadSpin at 6M semileptonic events: the W decay angle follows LO** (2026-12-11; sub-agent; 40 samples
  `TTsemi_incl_ms0..39` of 400k generated events, seeds 1000 + 7i for ms4..39, 5 996 235 semileptonic events;
  25.5 slot-hours of the 40 allowed; merged record `vpolrecords/TTsemi_incl_ms0to39_lhe.npz` on EOS, LHE tars in
  `vpollhe/`; `singleW.py`). Criterion fixed in the production plan before the result (pilot 5.1): physical if the
  wrong-helicity population is within 2σ of the LO +0.0004 and more than 3σ from the MadEvent value −0.0020.
  Result, both W combined, errors from the scatter of the 40 samples: ρ_wrong = +0.00027 ± 0.00021 (LO +0.00037,
  −0.5σ; 7.8σ from the MadEvent value), ρ₀₀ = 0.69797 ± 0.00035 (LO 0.69750, +1.4σ; MadEvent 0.6998),
  2⟨cos θ⟩ = 0.30148 ± 0.00029 (LO 0.30177, −1.0σ). The 36 new samples alone: ρ_wrong = +0.00037 ± 0.00021,
  ρ₀₀ = 0.69781 ± 0.00036. Top-frame χ² of the 16 single-W parameters against LO 13.1/16, Legendre moments
  l = 3..8 13.6/12. The earlier ρ₊₊ = −0.0006 ± 0.0006 of ms0..3 was a fluctuation. The pre-stated witness
  statistic is −0.0316 ± 0.0028 against −0.0305 (−0.4σ); the −0.0500 ± 0.0089 of ms0..3 was a fluctuation too.
  Verdict: passed; the artifact belongs to MadEvent's decay chain.
  Surprises, not investigated and not called consistent (about 44 numbers were tested): in the laboratory helicity
  frame the W⁻ has Re ρ₊₋ = −0.0307 ± 0.0005 against −0.0293 (−2.7σ, in the old and the new samples alike; frame
  χ² 25.2/16, p = 0.067; the W⁺ agrees; the LO reference there assumes unpolarised tops); the W⁻ Legendre l = 7
  moment −2.7σ (−3.5σ on the new samples); the witness at threshold on the new samples +2.5σ (a statistic chosen
  after seeing the data); the per-sample scatter of the witness's no-rank-1 mode suggests errors about 15% too
  small (χ² 52.6/39). New in the library: `ttspin.wHelicityFractions` (exact LO fractions with a massive b;
  F₊ = 0.000367 at 172.5/80.4/4.7 GeV), tested against an explicit spinor amplitude and seen to fail on three
  planted defects. The user EOS area is at 97.35% after the 7.3 GB of LHE tars and the 1.2 GB record.
- **Herwig 7.3.0 momentum loss: a bug in the hard ME correction of t → bW, triggered by the LHE line order**
  (2026-12-11; sub-agent, 10.9 CPU-hours; `planning/shower_production/answers_herwig.md`). In 1.61 ± 0.11% of
  events with the b before the W in the LHE record (193/12000) the W is boosted through the wrong rest frame
  (`PerturbativeDecayer::getHardEvent`), leaving a spacelike imbalance of median 88 GeV inside one top-decay
  system; with the W first (our `tmpl`, `chain`, `incl` and vibegraph LHE) 0/26200. Swapping the two lines of the
  same events turns it on and off. The 4M Herwig samples of the note are W-first and unaffected; early re-showers
  of the b-first `TTsemi` sample are hit at 1.6%, with a ρ₀₀ effect of −0.001 ± 0.004 (kept) or −0.003 ± 0.005
  (dropped). Herwig 7.2.3 shows nothing because another bug there disables the hard correction for two-body
  decays. Every new LHE source is checked for its line order before Herwig. Not reported upstream (the user's
  decision). Open: the agent's reseed null test gave per-chunk pulls of rms 1.9 for its paired errors on the
  one-point moment; to be checked against `records.shiftWithError` (whose reseed control gave 1.06).
- **Higher-order corrections to the W helicity fractions, and what the showers carry** (2026-12-11; sub-agent,
  11.0 CPU-hours; `planning/shower_production/helicity_after_shower.md`, script `studies/vpol/showerHelicity.py`).
  Literature (opened; claims index `top-decay-wtb`): ρ₀₀ 0.6978 at LO, −0.0075 at NLO, −0.0023 more at NNLO
  (arXiv:1005.2625), about −0.0016 electroweak (our arithmetic on hep-ph/0209185). Measured, leptonic W, same
  events after minus before the shower: Pythia CP5 −0.00095 ± 0.00005 (tmpl 4M), −0.00071 ± 0.00005 (incl 4M;
  the 3.4σ difference is the phase space), −0.00082 ± 0.00016 (MadSpin 299k); Herwig 7.3.0 angular-ordered
  −0.00032 ± 0.00015 (158k); Herwig dipole −0.0087 ± 0.0002 (3.4M, flat in the radiation of the decay,
  mechanism not investigated). Pythia's shift comes from the 6% of events with m_bX ≥ 40 GeV and follows the
  kinematic map (MEC off, recoil to b, Vincia within 0.0002; global recoil −0.0041). Checks: FSR in resonances
  off gives |Δc| 10⁻⁷, first W copy gives 0. So no shower supplies the higher-order shift, and our truth is LO.
  Open: MEC off minus nominal +0.00016 ± 0.00007 (2.3σ), not investigated.
- **Bug in `vpolhepmc` (Herwig converter), fixed in the source** (2026-12-11, same note §6). It read the W decay
  products and the top's b and W at the vertex where Herwig keeps their hard-process momenta; Herwig's moved
  copies are the next same-id copies (`movedPair`, with a sum check and the old boost as fallback). On the r4
  angular-ordered records the lepton differs in 84% of events (median 1.1 GeV), top − (b + W) is 32–35 GeV, and
  ρ₀₀ after minus before the shower is −0.0208 instead of −0.00032. Affected: `TTsemi_tmpl0..9_r4_Herwig`,
  `_r4_herwigGeneral`, `_r4_herwigMaximum` (shower-level decay products and angles, the truth lepton and with it
  the AK4 lepton removal and `Event.lep`, `dRb`, `contained`); not the dipole, Pythia or Vincia records, nor AK8
  jets and particles. **This supersedes "Herwig truth fixed" above**; the Herwig rows of the recoil table are
  wrong and every angular-ordered Herwig shift in the note is suspect through the selection (lepton cut flips in
  2%, b acceptance in 3.5–7.5% of 200 events) until regenerated. Records not regenerated (970–2 000 CPU-hours of
  Herwig; the user's decision, or the tier-1 production with the fixed converter).
- **vibegraph checks for its use as the single hard-process generator** (2026-12-11; sub-agent, 27.6 CPU-hours;
  `planning/shower_production/vibegraph_checks.md`, script `studies/vpol/cpoddNull.py`). PDF, scale and α_s
  weights (`--systematics` on a grid with `use_syst = T`; 211 weights: NNPDF3.1 103, NNPDF4.0 Hessian 53,
  PDF4LHC21 43, scales): equal to an independent LHAPDF computation to 5×10⁻⁸ on 2000 events and to MadGraph's
  systematics module to 8×10⁻⁸; a shifted member index fails by 2–27%; +2.9 ms per event. **The CP-odd linear
  null test of 2026-12-10 (93.5/64, rebuilt as 86.3/64) is understood**: the sample contains electroweak
  qq̄ → tt̄ (0.554% of qq̄), whose tops are polarised and in which Im C_tW enters the ttZ/ttγ vertex; qq̄ pooled
  ctWIm 87.4/16 against zero, 15.2/16 against the electroweak prediction (lab frame). In gg the old ctGIm
  excess is gone (pooled 12.2/16); the new sample has a ctWIm excess of 34.2/16 (p 0.005) that the old one, with
  twice the events, does not (pooled 23.9/16, p 0.09): read as a fluctuation, at 0.5× the old gg statistics, not
  the 3× asked. All pooled with the prediction: 75.9/64 (top frame), 45.8/64 (lab). vibegraph's weights equal
  the MadGraph standalone to 3×10⁻⁸ for the CP-odd hypotheses. A CP-odd control must subtract the electroweak
  prediction or drop electroweak qq̄. **Cost is higher than assumed**: on a worker 0.096 s per inclusive event
  without weights and 0.199 s with the 86; per event passing pT(W_had) > 180 GeV with the hand-stopped
  `htjmin` grid 0.65–0.90 s and 1.3 s (the earlier 0.18 s and 0.5 s were not reproduced); the reweighting
  cost scales with sampling trials, cause not identified. Follow-up running (converged grid). **Arbitrary EFT
  points**: vibegraph cannot write the per-event polynomial; the quadratic truncation needs 1 092 hypotheses
  (about 1.3 s per event, extrapolated): not cheap, so by the user's rule the 86 hypotheses stay. With them a
  two-coefficient point off the stored diagonals is wrong by up to 1.5–2% per event.
- **Powheg hvq without decays, decayed by MadSpin: pilot** (2026-12-11; sub-agent, 21.0 of 40 CPU-hours;
  `planning/shower_production/powheg_madspin_pilot.md`). On 1.65M unfiltered events (3.3M W): ρ_wrong − LO =
  −0.00026 ± 0.00041, 6.4σ from the +0.00243 of hvq's own decays, so MadSpin removes that defect; ρ₀₀ − LO =
  −0.00051 ± 0.00075 (does not separate the two). **Open surprises**: ρ_wrong on shell −0.00115 ± 0.00043 against
  off shell +0.00170 ± 0.00066 (3.6σ; absent for MadSpin on MadGraph LO; present at low pT(tt̄)); tt̄ spin
  correlations 4–6σ stronger than with hvq's own decays (D −0.2332 ± 0.0013 against −0.2235 ± 0.0012), predicted
  to agree; 16-parameter χ² 29.0/16 (p 0.024), shared with own decays. Causes not identified. The chain: fake
  MadGraph banner, production b relabelled and restored, **the restored b put back on its mass** (final
  3-momenta kept, incoming partons recomputed; Pythia's momentum warnings 13 and 10 per 10k before, 2 and 0
  after, 0 and 1 undecayed; planted defect seen), Pythia's POWHEG veto unchanged on decayed events. **Pre-filter
  on the undecayed pT(t_had)**: at 130 GeV 7.7×10⁻⁶ of the boosted weight is lost and 38% of the events are
  decayed (140 GeV: 3.9×10⁻⁵; 150 GeV: 4.2×10⁻⁴; MadSpin's reshuffling moves pT(t) by 3.5 GeV rms, up to
  80 GeV). **MadSpin cost**: the tenfold job-to-job spread is its max-weight estimate from a random probe; a
  larger probe does not stabilise it and `set max_weight` crashes in 3.6.4; reusing one saved `ms_dir` with
  its stored max weights doubled gives 13.6 trials per event on every seed with 2.2×10⁻⁴ of events above the
  maximum (unscaled: 5.8×10⁻⁴), decay observables unchanged within the coarse 0.005 the test resolves. Cost
  as run 219 ms per passing event unfiltered, 74 ms filtered at 140 GeV; expected 35–60 ms with the fix and
  the 130 GeV filter (not run). Not verified: `tbarlep` with the fixed weight, the helicity after the shower.
- **vibegraph cost, settled** (2026-12-11, follow-up of the checks; 30.6 CPU-hours in all). The slowness is the
  integrand of the EFT model (25–33 times the SM diagrams, same σ and same events), not the reweighting (0.11–0.25 s
  per written event; the earlier "scales with trials" was node load, withdrawn). A converged `htjmin = 180` grid
  (SM diagrams, 8.4M evaluations, σ = 14.591 ± 0.028 pb) unweights at 0.33%, no better than the hand-stopped one.
  4M boosted with 86 + 211 weights: 820–1 410 worker CPU-hours; 4M inclusive: 240; a dedicated sample at
  C_tG = 1 from a restricted model: 165–300 (login measured, worker scaled). Trap: a grid without EFT diagrams
  writes every EFT weight as 1 and passes vibegraph's audit. The plan is rewritten for vibegraph with three
  dedicated EFT samples.
- **Powheg with MadSpin decays: the two open effects investigated** (2026-12-11; sub-agent, 6.8 CPU-hours, pilot
  total 27.75 of 40; `planning/shower_production/powheg_madspin_pilot.md`, "Investigation of the open effects").
  **The on-shell/off-shell split of ρ_wrong was a fluctuation**: an independent 2.42M events give +0.00083 ±
  0.00064 against the original −0.00285 ± 0.00079 (5.7σ apart; about 40 splits had been looked at). Both samples
  (4.07M events, 8.1M W): ρ_wrong − LO = −0.00024 ± 0.00022 (11σ from hvq's own decays), ρ₀₀ − LO = +0.00016 ±
  0.00047. **Spin correlations: MadSpin's are right, hvq's own decays dilute them.** MadSpin on MadGraph LO
  equals the MadGraph decay chain (D −0.2306 against −0.2295 ± 0.0012) and vibegraph; own decays minus MadSpin
  on the same Powheg production is −0.0100 ± 0.0012 in |D| (4.4%), 6.6% off shell and 2.0% on shell (−2.6σ,
  unresolved); CMS (arXiv:1907.03729, Table 3) has the same ordering (Powheg −0.226, aMC@NLO with MadSpin −0.233,
  measured −0.237 ± 0.011). The mechanism inside hvq (off-shell decay or the hit-and-miss bound) is not
  separated; it needs a rebuild of hvq, not done. **New: off-diagonal elements of the W density matrix in the
  top frame are non-zero in the Powheg events** (16-parameter χ² 38.3/16, p 0.001; Re S of W⁺ +0.0015, of W⁻
  −0.0013), with the same signs and larger for own decays and absent for MadSpin on MadGraph LO: a property of
  the NLO production events, origin not identified. The fixed max weight held over 2.42M events (2.7×10⁻⁴ above
  the maximum, 13.5–13.65 trials per event, both decay modes). The own-decay records on EOS
  (`/store/user/srothman/powheg_pilot/`, 2.4 GB) are deleted, as authorised by the user.

## 2026-12-11 Powheg hvq own decays: cause of the disagreement with LO
Report: `planning/shower_production/powheg_decay_cause.md` (with a draft note to the Powheg authors, not sent);
design check `reviews/powheg_decay_cause_design.md` (5 items closed). Batch: 9.4 CPU-h in 17 jobs.
- **Cause**: the hit-and-miss bound in hvq's `ttdec.f`, hard-coded at 8. Configurations whose ratio exceeds it
  (1.26% of events, 7.6% of the exact decay weight) are accepted with probability 1, so the decay angles of both
  tops come from the flat proposal. 63% of the clipped weight sits on a second top resonance in the tt̄g decay
  amplitudes (gluon radiated in the decay); the tail reaches about 10⁴, so no fixed bound is safe (64 still clips
  4%).
- **Test**: hvq r3987 rebuilt with the bound read from the card and 16 extra trials per event, allowing an exact
  reweighting to any bound. Without the clip ρ_wrong − LO goes from +0.00253 ± 0.00033 to +0.00026 ± 0.00045
  (2M events), every category to zero. The build at bound 8 reproduces the CMS binary; a planted bound of 2 is
  seen at +0.0095 ± 0.0008 and removed by the reweighting.
- **Size at the hard process**: wrong-helicity fraction +0.0024; own decays 4.7% less spin-correlated than
  MadSpin (D +0.0111 ± 0.0010).
- **Open**: the on-shell D residual (+0.0067 ± 0.0015 with the CMS records, +0.0096 ± 0.0022 without the bound),
  independent of the bound and of the same sign in gg, qg and q̄g (test: hvq's decayed amplitudes against a
  standalone on the same momenta); excess scatter of D between the six instrumented files (χ² about 19 for 5,
  test: D in 50k blocks); whether hvq's line shape without the bound is physical.
- **Follow-ups (2026-12-12; user's questions A, B, C; 15 CPU-h more)**, same report:
  - *Cost of removing the clip*: a higher bound does not remove it (bound 64: 2.9 ms per event, decay 86% of
    the event time, ρ_wrong − LO unchanged at +0.00253 ± 0.00033). Weighting overshoots by rat/bound is exact but
    leaves N_eff/N 0.09 at bound 8 (0.40 at 64). A three-channel proposal for the top virtualities (about 130
    lines of `ttdec.f`, prototyped) cuts the clipped weight at bound 64 from 4.1% to 0.10%. The prototype found a
    crash in `pdfcorr` (x read from the previous trial's momenta).
  - *On-shell D*: not a decay defect. hvq's decayed real-emission amplitudes equal MG5_aMC standalone to 10⁻⁵ in
    all seven channels; both generators close on exact LO on their own on-shell events (hvq +0.0011 ± 0.0012).
    The difference is in which productions end up on shell (LO prediction differs by +0.0066 ± 0.0015 between
    the samples); +0.0046 ± 0.0015 of it is not attributed to a variable. Born-type amplitudes not tested.
  - *Is the unclipped output physical*: technically consistent (momentum 10⁻⁹, weights, cross section), but the
    weight the clip removes is mostly a radiation-in-decay population (4.9% of events unclipped, 0.69% clipped,
    0.09% MadSpin) that the method excludes by construction (hep-ph/0702198) and that Pythia's decay shower
    would double count [inference; the Pythia test was not run]. So neither the clipped nor the unclipped output
    is right there; the fix is the Born projection of that paper.
  - Pending: ρ_wrong, D and kinematics of the prototype's output against LO (condor cluster 31350506).

## 2026-12-12 Shower production: LHE chain reviewed, pilots of the 4M generation submitted
- Reports: `planning/shower_production/pilot_lhe.md` (recipe, pilots, colour flow, symmetry nulls, Legendre
  check), `pilot_shower.md`. Reviews: `reviews/20261212-lhe-chain-code.md` (19 items, verdict "submit"; item 19
  minor, open), `20261212-cpodd-null.md` (10, closed), `20261211-colour-flow-code.md` (8, fixes in progress),
  `20261211-flow-correction-weight.md` and `20261211-colour-singlet-crosscheck.md` (design checks, closed),
  `20261212-shower-chain-code.md` (12, verdict "not as written", fixes in progress).
- Pilot results (100k boosted): σ = 11.863 ± 0.029 pb after the W cut; ρ₀₀ 0.6999 ± 0.0029 (LO 0.6973); C_tW
  slope 0.0612 ± 0.0006; E1 flow shift +0.0184 ± 0.0032 and −0.0188 ± 0.0033 in the outer bins; N_eff/N 0.952.
- The "CP-odd null" of the plan was not a null under the hadronic-W cut; replaced by the stopping rule of plan
  4.5 (T and CP nulls, symmetry tests of the SM events, single-W against LO, boosted against resolved).
- Legendre moments l = 3..8 of the W decays: 159.8/144 (p 0.17) on 3.41M events of 12 samples not used for the
  observation (54.2/36 on the three pilots): fluctuation.
- **Submission, 2026-12-12 01:55**: 5-job pilots of the four 4M generations, new seeds from chunk 0 (clusters
  31350787–31350790 on lpcschedd5: vgBoostedP, vgResolvedP, vgE1P, vgE3P; outputs to
  `/store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-lhe/<tag>/`). Known-answer check before it: the
  reviewer's end-to-end run of the job script (checksums verified, provenance accepted, a tampered input
  refused) and the weight checks on pilot chunks (EFT 6.9×10⁻⁸, PDF and scale 3.6×10⁻⁸). The remaining 1 301 jobs
  follow after the pilots' outputs are inspected and the proxy is renewed (72 h needed).
- **Pilots inspected, 2026-12-12 09:45** (all 20 jobs done, none held):
  - counts: boosted σ after the cut 11.82–12.09 pb per chunk (mean 11.93; earlier pilot 11.863 ± 0.029, 1.5σ with
    the chunks' acceptance error), N_eff/N 0.967–0.990; resolved 161.53 pb, N_eff/N 0.991–0.996; E1 9.44–9.52 pb;
    E3 11.80–11.90 pb. Resolved chunks 0 and 1 have the same Σw² by coincidence (multiplicities 56/8/0/1 and
    39/7/0/0/2 both give ΣM(M−1) = 180; the files differ).
  - files on EOS: one `.lhe.gz` and one `_lhe.npz` per chunk, copied with verified adler32 (9.5 + 4.1 MB boosted,
    57.7 + 24.3 MB resolved, 21 + 9.7 MB E1 and E3).
  - read-back with Pythia of one file per sample (`lhePilotReport.py readback`): events, Σw and the `<init>` cross
    sections equal the pass counts in all four.
  - cost per job: boosted 1.0 h, resolved 2.25 h, E1 2.0 h, E3 0.65 h; peak memory 751 MB (request 1000). Scaled:
    about 1 000 + 360 + 165 + 55 = 1 580 CPU-h, inside the recipe's 1 650–1 850.
  - weight checks on condor (`submit_weights.py`, clusters 31354449–31354452), all 20 chunks: every chunk passes;
    largest deviation 6.5×10⁻⁸ against the limit 10⁻⁶.
  - not submitted further: the proxy has under 4 h, the remaining 1 301 jobs need 72 h.
- **Shower chain, review closed 2026-12-12** (`reviews/20261212-shower-chain-code.md`, 16 items; recipe and
  results in `planning/shower_production/pilot_shower.md`): merge on condor to EOS; CMS QED settings in the Pythia
  nominal (`HadronLevel:QED = on`, `TimeShower:mMaxGamma = 4.0`; old against new on 400k events ρ₀₀ +0.0022 ±
  0.0127); Herwig label walk fixed (`labelCheck.py`); Herwig stores only its own weights; Herwig soft hadronic-W
  sides are its hard matrix-element correction in W → qq̄ (26/2937 with, 0/3043 without); records' truth = LHE
  angles for every program; Herwig errors not underestimated by more than 1.22 (95%); H1 with the b on shell at
  4.18 GeV (the off-shell listing hadronised the b at 3.47 GeV instead of 4.085); Pythia soft window m_bX² − m_b²
  < 8.2 GeV². Open, to be settled by the H0 reseed on 100 chunks in tier 1: Re D of H0 against its reseed −0.049
  ± 0.016 on identical inputs (plan 4.5: investigated beyond 2σ). Tier-1 cost 2 480–3 100 CPU-h (plan 2 200–
  2 550), 0.56 TB on the group area. Not submitted: needs the vgBoostedP chunks and a proxy.
- **Submission, 2026-12-12 16:08**: chunks 5.. of the four generations (1 301 jobs; clusters 5196938–5196941 on
  lpcschedd4: vgE3P 78, vgE1P 77, vgResolvedP 156, vgBoostedP 990). Known-answer check: the 20 pilot chunks
  (counts, read-back, weight checks, above); the dry run's input hashes equal the pilots' and the seeds continue
  from chunk 5. Proxy 163 h; group EOS 13 TB free.
- **LHE production, 2026-12-12 evening**: vgE3P merged (83 chunks, 4 028 965 events, σ after the cut 11.866 pb)
  and vgResolvedP merged (161 chunks, 4 012 281 events); weight checks of every chunk pass (largest 6.8×10⁻⁸).
  About 1% of the chunks hold a few records more than requested (boosted 13 of 981 with 5001–5005, resolved 109,
  E1 15): vibegraph finishes the last event's copy group before it stops (`lhef/emit.rs`), expected 13.9 / 0.5 /
  0.3 / 0.6 chunks, observed 13 / 1 / 1 / 0; no bias and no reader assumes the requested count (`pilot_lhe.md`).
  Tier 1, step 1: chunk 0 of P0–P8 inspected (pass); a float32 cancellation gave infinite finite-boost forms for
  a single-muon jet, fixed in `bvana.polar.massOverE` (NaN below m² = 10⁻⁵ E², review
  `reviews/20261212-moe-fix.md` closed); P8's soft tail (12/1857, 2.9σ over nine samples) is not a P8 effect
  (reseed 9/9048), prediction for 4M: 0.18%.
- **2026-12-13, LHE production complete.** vgE1P merged (82 chunks, 4 002 382 events, 9.4774 pb) and vgBoostedP
  merged (995 chunks, 3 998 419 events, σ after the cut 11.8603 pb, N_eff/N 0.948; pilot 11.863 ± 0.029). Four
  boosted jobs on cmswn2245 and cmswn2254 ran over 9 h without finishing; copies with the same seeds under a test
  tag (vgBoostedT, not part of the production) took 0.8–1.3 h and one finished original equals its copy to the
  last digit, so the nodes were the cause: the four jobs were removed and resubmitted with `--resubmit`
  (cluster 5207306). Boosted jobs took a median of 1.34 h (pilot 1.0 h): about 1 400 CPU-h for the sample.
- **Tier 1, Pythia (P0–P8)**: step 2 submitted 2026-12-12 22:00 on 989 chunks per sample (known-answer check:
  the chunk-0 pilots), all 8 901 jobs ended normally, 607 CPU-h, 204 GB of shower files and 128 GB of records;
  soft sides above 10⁻⁴: 0.248 ± 0.006% (the pilots' 0.18% was low), the same in every sample; the seed offset
  does not change the rate (reseeds 221 of 90 535). The five late chunks and the chunk-0 pilots of H0, H1 and
  H0r submitted 2026-12-13 04:05 with σ = 11.860333781338408 pb.
- **2026-12-15, NFS scratch cleaned at the user's request** (quota 214 → 194 GB of 200): 144 finished-study
  directories of `vpolgen/scratch_claude` removed (Powheg setup and MadSpin outputs, helicity-shower tests, answer
  and review scratch, `quick_make_*`). Kept: `prod_lhe`, `prod_shower`, `powheg_decay` (off-shell follow-up
  undecided), `answers_herwig_b` (evidence of the Herwig note), `wp0`, `bench`, `vg_checks`, `vgknown`, `vgtest`,
  `review_results`, `review_stats`. Scratch paths quoted in `planning/shower_production/*.md` for the removed
  studies no longer exist; their results are in those files.
- **Tier 1, Herwig**: chunk-0 pilots of H0, H1, H0r pass the recipe's inspection (known-answer check of the
  submission); ranges submitted 2026-12-15 10:20 (H0 and H1 chunks 1–994, H0r 1–99; 2 087 jobs, about 1 430 CPU-h).

- **2026-12-15, hard-process join made exact** (commit bcfbf80, review `reviews/20261215-hard-process-join.md`,
  details `planning/shower_production/pilot_shower.md`, "Hard-process join by id"). The W-mass join dropped 4.0–4.2%
  of the 400k template events (about 7% of those within 0.5 GeV of the W peak) and 28% of a 4M merge; now by id, or
  by order for sets without ids, every shower event paired or the reader raises. The resolved tier 1 (t1rP0–P8,
  t1rH0, t1rH1) and E1/E3 ranges submitted 17:00 (10 430 jobs) with the code before the fix; the shower jobs do not
  use the join.
- **2026-12-15, round-4 note numbers through the join are stale; regeneration stopped** (the note is rebuilt on the
  tier-1 records). Partial regeneration with the exact join (outputs `vpolgen/vpolresults/`, list
  `vpolgen/scratch_claude/prod_lhe/join/regen/numdiff_partial.txt`): yields +4.4% and data terms × 1/√1.044 as
  expected; the abstract's gapSelEffNNLOplus 0.50 → 0.48 and gapEffScaleplus 1.16 → 1.19; template terms move by
  their replica noise (±15–20%). Not explained: the ρ₀₀–Δ slope drespSlope +2.6% (W⁺) and +2.9% (W⁻), +7.6% and
  +16.6% on a paired 10% subsample, so attributing it to the join is an inference (the full-sample control was
  stopped); precTemplCheckAllImSRatiominus 0.57 → 0.45 ± 0.24 (2.3σ below 1, one of 12 ratios, mean 0.93). Both to
  be settled when the rewritten note recomputes them. Note jobs now run with `submit_an.py --no-publish`, results on
  NFS (`anResults.RESULTS`); the EOS copies hold mass-join results (user's decision whether to remove them).
- **2026-12-16, step 1 read, boosted tier 1** (`planning/shower_production/step1_read.md`, reviews
  `reviews/20261215-step1-read-design.md` and `reviews/20261216-step1-read-results.md`, all items closed). Met:
  P2 − P0 ρ₀₀ +0.0113 ± 0.0037 (pred. +0.016 ± 0.004), P5 − P0 −0.0286 ± 0.0039 (pred. −0.031), FSR-weight nch
  +0.74/−0.43 (pred. +0.80/−0.45), injected shifts recovered at 4M; σ(ρ₀₀) 0.0038 at 4M. Failed: H1 leptonic W, top
  frame, −0.00937 ± 0.00016 against −0.0087 (−2.6σ; the old records give −0.00871 with the same code). Open:
  P1 − P0 Re D −0.0103 ± 0.0033 (−3.1σ); P0 alone runs the weight block (×10 oversampling) — mechanism check D1
  (3 CPU-h) running, replication D2 (188 CPU-h, 74 GB) the user's decision. Each Herwig shower keeps the W decay
  angles in one frame (H0 top, H1 lab), so a level-(ii) truth carries the generator's recoil map: Herwig enters
  systematics only through estimator shifts against the hard-process ρ. Step 2: 12M per sample gives σ(ρ₀₀)
  0.0021–0.0022 for the candidate sets.
- **2026-12-16, tier 1 complete and merged** (`planning/shower_production/pilot_shower.md`, "Herwig: t1rH0 and
  t1rH1", "The merges of the 13 samples"). All 27 tier-1 samples (14 boosted, t1rP0–P8, t1rH0, t1rH1, t1E1, t1E3)
  are merged in `vpolrecords` and read back: events = step 2, σ as recorded, every tt row paired by id. Resolved and
  E samples 2 198 CPU-h against 2 131 projected; merged records 101 GB (boosted 157.5 GB). Uncounted losses (Herwig
  aborts, one trailing pass-over; about 1 per million events) and the empty-truth events of H1 (Σw short by
  2 × 10⁻⁵) are documented, not corrected (lead's decision: below every statistical error). The step-2 tars stay on
  EOS until the user decides. Slow or faulty LPC nodes are excluded by default (`submit_shower.BAD_NODES`).
- **2026-12-16, WP0/WP0b finished for the new note** (agent wp0-library; card and evidence `planning/wp0_finish.md`).
  The round-4 "12 migrated scripts checked only locally" item was already closed by full-size runs of 12-10/12-11
  (make_top, make_fsr, make_mccheck `out.tar` equal to the committed files; the other nine by the two-step reports
  and the interval regeneration). New: `tools/numdiff.py` (changed macros and table cells between two versions of
  the AN; reproduces the detgap/containment lines of the 12-15 list); `vpolconst.py` (constants and the EOS record
  directories, re-exported by `records`); report steps load no record module (`anResults.lazyImport`) and
  `quick.py` runs each through `reportguard.py` (fails on the old code and on two planted defects; the eight reports
  write 42 `.tex` and 18 figures byte-identical to before); `submit_an.py` finds records in the group area too and
  `--lazy` jobs read the tier-1 records by column over xrootd (t1H0r: 44 columns equal to xrdcp copies; t1P0: three
  4M-row columns in 0.6 s, 0.4 GB), `--dryrun`, xrootd clients from the LCG view on login nodes without them;
  `utilities.condor.jdl`/`writeJdl` for `submit_an.py` and `analysis/condor.py` (same JDL lines plus the node
  exclusion), `utilities.condor.BAD_NODES` (moved from `submit_shower.py`). Conventions in the an-writing skill.
  Not done (lead): two-step form and reruns of round-4 scripts the new outline drops; per-file `slim_records`.
  Fixed: `test_recordsSelection` (9 errors since `loadLHE` passes `skip=`). Trap: the dev env's `utilities` and
  `bvana` are the main checkout's (editable installs); tests of a worktree run as
  `PYTHONPATH=<worktree>:<worktree>/analysis:<worktree>/analysis/studies/vpol python3 -m unittest <test files>` with
  the dev env's python (pytest is not installed).

## 2026-12-16 Correction: the C_tW slope prediction
- Correction to the entry of 2026-12-10 (WP6, "Re ctW … against +0.06064"): +0.06064 is the odd part
  (ρ(+1) − ρ(−1))/2 of the published formula at g_R = 0.0857, and it was compared with a measured derivative at 0
  (`slopeAtZero`), an unlike comparison. The predicted derivative at 0 is +0.06080 (g_R unrounded, √2 v²/Λ² with v
  from G_F; +0.06078 at 0.0857); the measured slopes, +0.06062 ± 0.00020 and +0.06065 ± 0.00018, are 0.9σ below
  it. Rounding g_R moves the derivative by 2×10⁻⁵ only. Source: `make_smeft.py` (`result_smeft.json`); review
  `notes/Vpol_tt_semi_AN/reviews/agent-review-5-substance.md`, item 4.

## 2026-12-17 AN layout, figure rule, user decisions on the open list
- AN layout (user): only `Vpol_tt_semi_AN.tex` at the top of `notes/Vpol_tt_semi_AN/`; `sections/`, `bib/`,
  `generated/`, `scripts/`, `data/`, `reviews/`, `figures/` (03ad0e1, 746baab). Figures (user rule): only those the AN
  includes are tracked (`anPaths.figure` routes the rest to the ignored `plots/`; `check_docs` enforces it, 537f33b);
  the 56 figures of dropped round-4 sections are no longer made (db83b0c) and the 33 scripts that fed nothing were
  deleted (b139cae). Every step: clean build 117 pages, PDF size unchanged, no number changed (`numdiff`).
- WP4 productions submitted: `20261217_vpolttsemi-wp4noskim` (20 jobs) and `20261217_vpolttsemi-wp4qcdall` (21 QCD
  samples). The QCD pilot (cluster 86859122): 6.86% of 17 838 events written (known answer 6.7%), 70 ms CPU per event
  (3.5x the card's 20 ms [I]; the same sample took 28 ms on the login node, so the worker is slower [I]), 4.9 kB per
  written event; its tag was then deleted at the user's word (the new tag repeats it).
- The user's answers to the open-decision list: `Vpol_tt_semi_QUESTIONS.md`, Decisions in force (the 2026-12-17
  items; the list as answered is in fc6c840). To start: the
  half-size replication of the reseed Re D difference and the MG8 control pilot.

## 2026-12-17 WP4 cards A, B, D on the pilot (wp4b)
- Results: `planning/wp4.md`, *Results* of cards A, B and D; files `vpolresults/result_wp4_{regression,widths,yields,
  cardA,cardB,migrations,product}.json` (`analysis/studies/vpol/wp4Results.py`; truth cache `wp4Truth.py`, 10.0M LHE
  events of TTtoLNu2Q and the m(tt̄) slice); `result_containment_costheta.json` and the figure of
  `make_containment_costheta.py` (lead's request; in `plots/` until the AN includes it).
- Known answers passed: regression to `recocat_table.tex` exact; l = 3, 4 of the truth angles (planted fold fails);
  the library tests of the deferred items (each mutant killed). Weak: the containment-edge check discriminates only in
  the central |y| slices.
- Surprises: leptonic Δ(3c² − 1) ≈ −0.2 (the card's |Δ| < 0.1 was an arithmetic slip; its own edge gives −0.15);
  azimuth a₁ = 0.161 ± 0.006 against the generator-level 0.141 (3.4σ; different selections, a₁ is a selection
  property: 0.017 from containment alone); product-test p-values not uniform in 20 × 12 φ cells (KS 3 × 10⁻¹⁶) but
  uniform in the 10 × 10 cos θ projection, open; the charge-summed product test fails by construction (charge
  mixture), so tests are per lepton charge; W's b_lep 70% (the true b is a tagged candidate in 80%); leptonic lab
  correlation 0.74–0.83 (the level (ii)–(i) ceiling is 0.85–0.91).
- Bug found and fixed: the first truth cache's ν p_z was the charged lepton's p_z in every event, both charges
  (only ν p_z; rebuilt as `truth_v2`; description corrected after review `reviews/20261217-wp4-results.md` item 8).
- Batch: condor `wp4b_prod3` (28 jobs) and `wp4b_prod3p` (pilot of the first toy design), about 2.5 core-h in all;
  the local known-answer run of the final `prodtest` (85 s) preceded the submission.

## 2026-12-17 MG8 control pilot (SM-diagram vibegraph, boosted)
- Card, results and projection: `planning/mg8_control.md`; design check `reviews/20261217-mg8-control-design.md`
  (closed; item 3, whether the full sample keeps the LHE and the 211 weights, is the user's). Files in
  `vpolgen/scratch_claude/mg8_pilot/`.
- Route: the tier-1 boosted cards with `NP=0` and no reweight card (`vg_cards.py --production boostedSM`;
  `submit_vg.py --production --no-reweight`, refused on EFT cards; `lhePilotReport.py compare` without `--hyp`
  compares with the nominal as it is). Electroweak tt̄ (qq̄ → γ*/Z) is in both vibegraph samples, not in the templates.
  The grid reproduces the tier-1 grid (iteration 1 identical, final total to 2×10⁻⁶) at 1/32 of the cost per
  evaluation.
- Substance review `reviews/20261217-mg8-control-results.md` (replies in). Known answers: local 2k/10k events (pass
  fraction 0.8135, 7.7 ms per generated event, no EFT weights); pilot condor 5248187 (lpcschedd4), 6 × 50 000
  generated, seeds 610000–610005, all exit 0, 1.67 CPU-h.
- Pilot against 100 tier-1 chunks: rate 0.9990 ± 0.0012, top-frame ρ00 within 0.6σ, shapes p ≥ 0.06; the planted
  filter at 190 GeV, a 6σ ρ00 shift and the swapped resolved sample each fail.
- Cost 24.9 ms per passing event (tier 1 1.146 s; user + system time, `cost_report.py`), 2.65 kB per passing event.
  End to end through `make_top`: offset +0.0028 ± 0.0034 (160 194 Ws), consistent with t1P0's +0.0014 ± 0.0008.
  Projection for 16M: 111 CPU-h (80–181), 42 GB as piloted (3.1 GB as records without weights).
- Decisive error: control − templates 0.00094 (0.00092 pooled with t1P0), set by the templates' 0.00084; the control
  alone would have 0.00042. 16M decides MG8 only near 0 or near 0.003; at the present central value 0.0014 even an
  infinite control is at most 2.0σ from the templates (more template events would be needed).
- Electroweak tt̄ lowers the vibegraph offset by 0.00023 ± 0.00001 (stat.): exact per-event |M_EW|²/|M_SM|² of the
  MadGraph standalones on 200k SM boosted qq̄ events, −0.00035 at fixed fractions plus +0.00012 from the shift of the
  sample's own fractions (EW tops F0 0.557 against 0.696; review item 7). Known answers: closure on the qq̄ events,
  −0.00132 against −0.00134 from two full make_top offsets (−0.00199 without the fraction term); QCD part χ² 11.7/6,
  planted wrong b 840. 0.54 of the 16M control error, 0.24 of the decisive one. Options (not run): an EW-only
  bounding sample (about 1 CPU-h) or a QCD-only control (111 CPU-h for 16M); or apply the correction.
- Surprise, not explained: in the QCD-part check the W⁻ 450–700 bin is +0.072 ± 0.026 (2.8σ). The independent qq̄ Ws
  of t1P0 give +0.001 ± 0.015 there (2.3σ apart); the bin's weight bounds its effect on δ_EW to 3×10⁻⁶.
- Not launched: the full production is the user's decision.

## 2026-12-17 WP4 after the results review: conditional product test, witness plant (wp4b)
Review `reviews/20261217-wp4-results.md` (11 items, replies in), design check `reviews/20261217-wp4-plant-design.md`;
card `planning/wp4.md`; results `result_wp4_product_v2`, `cardA_v2`, `migrations_v2`, `diagnostics`.
- The bootstrap from the fitted product is anti-conservative at about one event per cell (toy: 42% of p < 0.05; a
  double bootstrap 28%). Replaced by a test conditional on the margins (`ttreco.conditionalProductTest`, MCMC over
  tables with fixed margins); size 0.03–0.08 at the pilot's occupancy, where the old bootstrap gives 0.17–1.0.
- Rerun on the inclusive TTtoLNu2Q counts: no test rejects; the 28 p-values are uniform (KS 0.53; 10 × 10: 0.14).
  The first version's non-uniform set was the calibration.
- Plant along the witness (`ttreco.witnessPlant`): least detectable (to first order) cell-resolved interaction moving the
  selected-event witness by 0.01 after the product refit. Power 0 in all 14 top-frame tests (λ 0.02–3.2 against a
  null σ of 36–200); lab frame: truth state not detected, no route. **No product route anywhere on the pilot**; the
  omnibus test would need at least 240–8400 times the events, a one-dof test along the witness 6–850 times [I].
- Closure χ² with the full covariance (`ttreco.migrationClosure`): every closure passes except R_AK8 m(tt̄) under
  the slope (18.6/3; finer true columns 9.7/3, the rest open).
- Library moves: `ttreco.momentShift(groups=)`, `truthQuantities`, `migrationClosure`, `samples.joinRows`,
  `stitchWeights`; each with a test seen to fail on a planted defect.
- Open surprises: a₁ +0.161 vs +0.141 (3.4σ) and the per-charge Δ(c) at 300–450 GeV (2.8σ); one test for both
  (requirements switched off one at a time).
- Round-5-only rule: every result reads the pilot NANO (CMS-official MiniAOD; NANO written with 1985bdd); the
  polarized-sample validation of card A has no round-5 input and is not run.

## 2026-12-17 Questions file and plans pruned (tidy)
- User request: prune stale and resolved entries of the questions file and the plans. Starting point bacb12b plus
  wp4b's working-tree entries of the same day; the long forms are in git history.
- `Vpol_tt_semi_QUESTIONS.md`: Open keeps questions 4, 9 and 14 with their numbers; the decisions are restated in
  their current form by topic, superseded ones dropped (the MadSpin route, the CMS-recoil nominal of the morning of
  2026-12-11, the round-4 reuse and re-shower decisions, finished clean-ups, pilots and production details now
  recorded in `planning/shower_production/`). Closed question numbers are listed so that older references resolve.
- `planning/Vpol_tt_semi_plan.md`: rebuilt as a status table of the work packages, the round-5 MC migration (R5),
  the open cards (WP2b beyond truth level, WP5, WP6), the budget used against the approved one, and the decisions.
  Step 1 of the shower production used about 6 300 CPU-h and about 1.1 TB of EOS (0.86 TB without the shower jobs'
  record tars), against 0.8 TB approved [sum of the per-item figures of `pilot_shower.md`].
- `planning/Vpol_shower_production_plan.md`: kept as the specification of the production (code cites its sections)
  and the plan of step 2 and tier 2; status, the boosted N_eff/N (0.948, not 0.99), Herwig's shower weights (failed
  pilot 5.3) and the step-1 use updated.

## 2026-12-17 Wider-cone W candidates: information and shower sensitivity (wide-cone)
- Card, results and readings: `planning/wide_cone.md` (§4); design check `reviews/20261216-wide-cone-design.md` and
  results review `reviews/20261217-wide-cone-results.md` (12 items, all closed). Code: `widecone.py` (selections,
  sets, the decision rules `plainSigma`, `biasOfMax`, `criterion1`, `criterion2`; tests `test_widecone.py`, planted
  defects killed), `wideConeRead.py` (info, shifts, report). Results: `vpolresults/result_wide_cone_v2.json` and
  `result_wide_cone_info_v2.json` (they replace `result_wide_cone.json`). Inputs are round-5 only (tier-1 t1P0–P8,
  t1H0, t1H1); round-4 numbers appear only as priors of predictions, labelled as not validation evidence.
- Verdict: a wider region about the AK8 axis adds at most 2.5% on the same rows (I(E3d + R12 + R15)/I(E3d) 1.0044,
  1.0140, 1.0245 ± ≤ 0.0006 on W_1.0, W_1.2, W_1.5); each wide set alone carries less than E3d. The gains G′
  1.44–1.78 of W_R and G″ 1.78 / 2.63 / 4.57 of `sd>20` / `window or AK4<1.2` / `no window` come from accepting
  partly contained W. On the same rows the wide sets are more FSR-, ISR- and Herwig-sensitive than E3d (R12 − E3d:
  FSR hi −0.0131 ± 0.0008, ISR hi −0.0047 ± 0.0002, H0 +0.0211 ± 0.0015). Partly contained W have estimator parts
  of the opposite sign; the totals depend on their share (mixing test: e of `window or AK4<1.2` grows by 0.022 for
  FSR hi and 0.012 for H0 from k = ½ to 2; H0 passes criterion 2 at k ≤ 1, not resolved at k = 2). Signal-only,
  generator level: the backgrounds a relaxed selection lets in are a WP4 question.
- Finding for the nominal measurement (step 1's shower budget, WP4): the small Herwig estimator part of E3d on the
  window (and B₀), −0.013 ± 0.003 for H0 (H1 −0.100), is a cancellation between the 92.1% contained W
  (−0.075 ± 0.012, quick) and the 7.9% LHE-uncontained rows (+0.264 ± 0.032); on contained W alone (W_0.8) it is
  −0.087 ± 0.003 (H1 −0.180). A selection with another uncontained share would not inherit the small shift [I].
- Finding: the 1.2% of window rows that fail `matched` move the Herwig shift of E3d by 0.01–0.02 (paired B₀ − window,
  quick: H0 −0.0092 ± 0.0026, H1 +0.0220 ± 0.0036; FSR +0.0014 ± 0.0017), so step 1's B₀ Herwig numbers and the
  window's differ beyond their σ.
- Batch: 18.3 core-h of the 20 approved (pilots 1.6, info 4.7, shifts 10.4, cancelled replica jobs 0.2, review jobs
  1.4).
- Open: step 3 (a detector-level selection of partly contained W) is the user's decision; untested mechanisms, each
  with its stated test in the card: the `sd>20` selection part above the window's (a scan of the lower cut), the
  `matched` rows (E3d moments on them, P0 against H1), and the window's estimator part with its uncontained rows
  reweighted.

## 2026-12-17 vibegraph checks: colour-flow pair, VG13 at 4M, electroweak-only sample (vg-checks)
Three checks of the tier-1 vibegraph samples; method cards and results in
`planning/shower_production/vibegraph_checks.md` §7. Scratch `R` = `vpolgen/scratch_claude/vg_checks/r5checks/`.
- **Colour flow in the shower (VG9, VG11).** qqSS_P0 − qqSO_P0 read with `pairBenchmark.py` (403 499 common events;
  62 141 W jets in qqSO, 58 873 in qqSS: the singlet flow keeps 5.3% fewer). Nominal set: ρ₀₀ +0.0153 ± 0.0129, Re D −0.0014 ± 0.0097. No finding; the null pulls have rms 0.91.
  The plant passes (+0.030 recovered), and the permuted plant fails.
  - Surprise, open: E − hard-process truth ρ₀₀ +0.0205 ± 0.0087 (+2.4σ), nominal set; +1.9 to +3.1σ in the
    correlated constituent-axis sets.
  - VG9: vibegraph's flow (singlet in about 0.3% of events against ⟨p⟩ 0.398) would bias that qq̄ sample by
    −0.0058 ± 0.0049 in ρ₀₀ (efficiency-weighted mixture) and raise its W-jet yield by 2.1%.
  - VG11: the bias is below about 1×10⁻⁴ [I: a gg flow change assumed no larger than the full qq̄ flip].
- **VG13 at 4M: the 940k deviations do not recur.**
  - W⁺ Im ρ₊₋ at m_tt > 800 GeV: −0.0009 ± 0.0027 resolved, −0.0006 ± 0.0019 boosted (940k: −0.0161 ± 0.0054).
  - m_tt < 400 GeV: Re ρ₊₋ +0.0013 ± 0.0015, Re S −0.0003 ± 0.0010.
  - Resolved, 64 binned numbers: rms 1.00. One new 2.5σ value (W⁻ Im ρ₊₋, > 800 GeV), not seen in the boosted
    hadronic W⁻ (+1.3σ).
  - The planted −0.016 is recovered at −6.3σ (resolved) and −9.0σ (boosted).
  - The boosted all-events χ² 34.3/20 is the hadronic W⁺ Δ of VG15.
- **Electroweak-only sample** (`boostedEW` variant of `vg_cards.py`, 88 000 generated, 73 985 after the filter,
  NFS only).
  - Trap: vibegraph's dynamical scale is √ŝ for the EW-only process but (m_T,t + m_T,t̄)/2 for the SM samples. The
    EW sample is compared after an exact per-event PDF reweighting to the SM scale (σ +3.4%; known answer against
    the generator's own μ_F = 2 weight to 10⁻⁷).
  - Correction after review (`reviews/20261217-vibegraph-cheap-checks.md` item 1): the "3.5–4% share deficit in the
    standalones' p, candidate the electroweak couplings" of the first version was this scale difference.
  - F0 of the EW tops 0.5595 ± 0.0074 against 0.5566 ± 0.0065 (+0.3σ).
  - δ_EW from the generator −0.000207 ± 0.000011 against −0.000227 ± 0.000010 (+1.3σ); EW share of the filtered tt̄
    0.130%; inclusive W⁺ share 0.997 of the standalones' (−0.4σ).
  - Surprise, open: at 200–300 GeV the shares differ in opposite directions for the two charges (W⁺ −3.0σ, W⁻ +2.9σ;
    χ² of the six bins 20.6/6), and W⁻ D_EW is at +2.6σ there.
  - A and B now come from one function, `analysis/studies/vpol/ewOffset.decompose` (tested), used by both
    `ew_sample.py` and `ew_exact.py`.
  - The EW contribution to the VG15 Δ is −1.7×10⁻⁴, 7% of the −0.0026: it does not explain VG15.
- Also recorded: the 4M decay-angle result and the gg excess not reproduced at 4M (`vibegraph_checks.md`,
  `pilot_lhe.md`).
- CPU 2.20 h batch (budget 3), about 0.1 h local.

## 2026-12-17 WP4 round 2: the 2026-12-17 productions, the open surprises, wide-cone backgrounds (wp4b)
Cards and results: `planning/wp4.md` §E (E1–E5, "E results"); design check `reviews/20261217-wp4-round2-design.md`
(10 items, replies in); substance review `reviews/20261217-wp4-round2-results.md` (9 items, replies in; corrections
below). Results in `vpolgen/scratch_claude/wp4b/r2/res4`–`res7` (`wp4Results.py switches`, `closurefine`, `noskim`,
`nullcal`, `nullcompare`, `tprime`, `qcd`, `widebkg`). σ = Φ⁻¹(1 − p/2). E3 and E5 and the pilot side of E2 still read the pilot NANO
(`20261202_vpolttsemi-pilot2`, `20261204_vpolttsemi-pilot3`, boostedV 1985bdd).
- **Records v2** (`wp4Records.py`: non-isolated channels, all four AK8 and generator AK8 jets, records without
  constituents): rows equal the NANO's selected events in all 84 files; noskim LHE pass and truth complete (884 400).
  Known answers with their plants in `planning/wp4.md` E results. T′ \ T is 9.5% of R_AK8 (predicted < 1%: failed);
  1.5% of R_AK8 leaves R.
- **a₁ (3.4σ) and Δ(c) at 300–450 GeV (2.8σ): the m_SD window carries most, not all.** Removing the window moves a₁
  by −0.141 (reco) and −0.094 (generator twin, ungroomed mass), reco − twin by −0.047; without the window reco − twin
  is −0.017 ± 0.002 (7.6σ), of the opposite sign. Open surprises, reco − twin of single removals: p_T 200 +0.005
  (4.1σ), leading, noBIn, noOverlap −0.005 (2.9–3.2σ), bOut δa₂ −0.009 (3.7σ); candidate cause [I]: the twin's
  requirements are not like-for-like with reco. Without the window Δ(c) is ≈ 0 at both levels. Detector response and
  grooming are not separated.
- **R_AK8 m(tt̄) closure remainder resolved**: finer true columns below 700 GeV, χ² 3.4/3 (slope 5.3/3).
- **R without the AK8 requirement**: 6–10 times R_AK8's efficiency below 200 GeV. The jackknife covariance from 20
  groups made the χ² null fail (KS 9 × 10⁻⁷); replaced by the influence covariance (`ttreco.momentShift(cov=True)`),
  which is anti-conservative at about 100 selected events (reviewer's toy). Valid per-bin test added
  (`ttreco.shiftPermutationTest`, label-free covariance, exact; calibrated on the pilot's 11 parts): p ≥ 0.10 in six
  bins, **0.0062 ± 0.0008 at 300–450 GeV (10 000 permutations; 2.7σ local, 2.0σ for the 8 bins of the null): open
  surprise** (the earlier "2.3σ" came from comparing p-values wrongly and is withdrawn). Both b correct in R 0.747: the prediction (above R_AK8's 78%) failed; 78% is the AK8 requirement's
  value, not a skim bias. R's m(tt̄) closure 11.4/3 (p 0.0097, 2.6σ): open.
- **QCD**: about 1% of W (μ), below 0.2% where measured, R_AK8 e unmeasured (95% UL 7.8%), from 1–5 MC events. The
  iso/non-iso ratio falls by about 7 from p̂_T 170–300 GeV to ≥ 1000 GeV (unweighted 0.068 to 0.0093). The
  preselection TF overpredicts T because T sits at higher p̂_T (with the TF per p̂_T sample: 0.85 expected, 1
  observed); W's and R's overpredictions are a Poisson fluctuation of heavily weighted events at 170–300 GeV (W 0.58
  expected there from that sample's ratio, 0 observed). The flavour-swap plant does not fail, so the closure is a sizing input. Sizing: 5–11
  times the pilot's QCD MC.
- **Wide-cone backgrounds (user, 2026-12-17)**: (a) without the window 3.6 times the W category at purity 0.18
  (W+jets × 10, QCD unmeasured); m_SD > 20 1.8 times at 0.34; (b) AK8 + AK4 pair +9–10% at purity 0.51, W in the pair
  36–38% of the added yield (partner ΔR from the AK8 axis as specified; W contained = the committed signal, nominal
  purity 0.527 with QCD). No new records needed (`ttreco.pairMass`, `wPartner`).
- Library: `ttreco.wRequirements`, `wSelect`, `jackknife`, `pairMass`, `wPartner`, `momentShift(cov=)`,
  `shiftPermutationTest`, `categories(subjets=)`; tests seen to fail on planted defects (jackknife scale, candidate
  fall-through, influence term and its centring, pair-mass azimuth and index, partner lepton, |η| and axis,
  permutation count and pairing).
- Batch: 0.29 core-h (records 0.21, LHE 0.08). Local runs on the login node: about 2 h in all (each under 30 min).

## 2026-12-17 Reseed Re D surprise: D2 at half size (red-repl)
- **Where things are.**
  - Card, run record and result: `planning/shower_production/step1_read.md` §4.
  - Design check `reviews/20261217-d2-half-design.md` (7 items, closed); substance review
    `reviews/20261217-d2-half-results.md` (open).
  - Scratch `S2 = vpolgen/scratch_claude/d2/`.
  - Inputs are round-5 only: the tier-1 vgBoostedP chunks 500–994, t1P0, t1P1 and the new samples.
- **Production.** d2P0 (P0's card) and d2P1 (P1's card) on chunks 500–994 (seed offset 700000, scanned free of
  collisions).
  - Both are complete: 495 chunks and 1 989 463 events each, 0 generator failures.
  - Merged into `vpolrecords/d2P{0,1}_*`; tars in `20261217_vpolshower-d2/`, uploaded without the shower files
    (`submit_shower.py --no-shower-file`).
  - Known-answer run: the production seed reproduces t1 event for event, every record column equal; the new seed
    gives 0 of 300 identical.
- **Generator crashes.** 9 transient `vpolgen` signals (8 × 139, 1 × 132) on 7 nodes, in P0′ and P1′ alike. Each
  passed on its rerun.
  - Chunk 933 crashed twice. The user decided "Release once more"; the third attempt passed.
  - Local reruns with the production seed (518: 1 338 800; 933: 1 380 300) pass, and the rerun of 518 is
    bit-identical to its local run. So there is no seed-deterministic bug; worker-side cause [I].
  - Reproduction: `submit_shower.py P0 --lhe <vgBoostedP_933.lhe.gz> --name c933 --partons --records
    --chunk-events 4100 --seed-offset 700000 --bin prod_shower/build3 --local <dir>`.
  - Slow node cmswn2250 (15 jobs at 76 min against a median of 10.5): those jobs were rerun elsewhere.
- **Result** (Re D, nominal set):
  - d_h = P1 − P0 = −0.0145 ± 0.0044 on the half;
  - x1 = P1′ − P0′ = −0.0036 ± 0.0047;
  - x2 = P1′ − P1 = +0.0056 ± 0.0046;
  - x3 = P0′ − P0 = −0.0053 ± 0.0044;
  - ŝ = −(x2 + x3) = −0.0003 ± 0.0047.

  Q1 (A against Δ = 0) is open: Δχ² −1.4, Δ in [−0.0130, +0.0057] at 2σ. Given Δ = 0, Q2 favours a split between
  the old samples over B (P1 alone) by 73 and over C (P0 alone) by 105. The step-1 −3.1σ is not one sample's
  fluctuation. Whether P0's weight block shifts Re D by about −0.010 remains open; |Δ| ≲ 0.013 at 2σ.
- **Validations.** Independence and the injected Re D − 0.010 pass, with `plantControl`'s rule applied and its
  planted defect failing.
  - The nulls of the new samples (Re D excluded) fail after the replica correlations are accounted for:
    - x1 on rms (1.67) and largest pull (two-subjet ρ₀₀ −3.65σ);
    - x2 on rms only (1.58);
    - x3 on its largest pull only (P0's E2C n = 2 charged ρ₀₀, +4.1σ).
  - Other deviations: Im ρ₊₋ (P1′ high in the nominal set, P0′ low in the truth sets, up to 3.4σ in x1); the nominal
    ρ₀₀ −2.1σ in x1 and −2.0σ in x2 (P1′ low).
  - `nullByChunk` calibrates only the nominal set's per-chunk σ, to 10–15% (rms 0.82–1.21). The non-nominal sets,
    where most failing pulls lie, are not calibrated.
  - Its groups share the totals' shift: mean group pull +0.30 to +0.35 for Im ρ₊₋, no outlier group. That excludes a
    heavy tail, and it does not separate chance from a coherent shift of a sample.
  - Open surprise, the second after step 1. Candidates, none tested (the lead's decision):
    - chance: a further reseed P0″/P1″, about 110 CPU-h;
    - σ underestimated in the non-nominal sets: `nullByChunk` with a set option, about 1 CPU-h;
    - node-dependent generator output: about 10 chunks rerun with their production seeds and compared bit by bit,
      about 0.5 CPU-h.
  - Q1 and Q2 use the nominal Re D, whose σ scale is ≲ 1.3. There Q2 holds (11 over B, 14 over C), and it holds up to
    1.4. At 1.5–1.7, the scale of the failing nulls, Q2 would be open.
- **Also found.** E2C n = 2 charged ρ₀₀: P0 is the outlier (x3 +0.048 ± 0.012, x2 −0.002 ± 0.013). That is C's
  pattern, though above the predicted +0.016 to +0.033 (+1.8σ).
- **Cost.**
  - Batch about 111 h (budget about 100, card estimate 110): production 104.7 h from the jobs' `TIMING` lines, plus
    merges and reads 6 h.
  - The production `condor.log` files miss about a third of the terminations; an earlier 58.3 CPU-h from them is
    withdrawn.
  - EOS 29.1 GB (budget 37).
  - D1's Re D conversion in step1_read.md now uses t1P0's own FSR weights (wide-cone `shifts_fsr.json`: about
    0.003–0.004). It is strongly selection-dependent: −0.0217 on `window` against −0.0029 on `window or AK4<1.2`.
    It replaces the round-4 response.
  - `submit_shower.py --no-shower-file` now creates its success marker only after every upload has succeeded (it
    did before the upload; D2 not affected, 495/495 tars on EOS).
- **Update 2026-12-17 (after the commit a828683).**
  - The verdict of `planning/shower_production/step1_read.md` now carries the D2 outcome.
  - D1's FSR conversion is measured on the nominal set: Re D −0.0219 ± 0.0020 for `fsrdefhi` (μ_R × ½) and
    +0.0151 ± 0.0010 for `fsrdeflo`. The prediction, written first, was −0.003 to −0.022 from the selection
    dependence, most likely near the `window` end.
  - The read is `pairBenchmark` with the wide-cone loader on B₀ = the nominal set, all chunks
    (`vpolgen/scratch_claude/d2/fsr/`).
  - Known answers in the same job:
    - `window` reproduces `shifts_fsr.json` exactly;
    - B₀ has the nominal set's 837 223 jets, and its t1P1 Re D shift is step 1's −0.0102790876;
    - the weight replaced by 1 gives 0 and fails.
  - D1's bound on a scale-like A is therefore 0.0028–0.0039 in Re D, a third of −0.010.
  - Cost 0.57 CPU-h.
