# Vpol_tt_semi journal

Newest entries at the end. Earlier history: `Vpol_JOURNAL.md` (Vpol, frozen 2026-12-02).

## Contents
- [2026-12-02 Setup and review round 2](#2026-12-02-setup-and-review-round-2)
- [2026-12-02 WP4 full-sim pilot prepared](#2026-12-02-wp4-full-sim-pilot-prepared)
- [2026-12-03 Review round 3](#2026-12-03-review-round-3)
- [2026-12-03 Review round 3: agent reviews](#2026-12-03-review-round-3-agent-reviews)
- [2026-12-05 Review round 4](#2026-12-05-review-round-4)
- [2026-12-08 Round 4 closing reviews](#2026-12-08-round-4-closing-reviews)
- [2026-12-15 R&D: NLO top and W→qq̄ decays in POWHEG and MG5_aMC](#2026-12-15-rd-nlo-top-and-wqq-decays-in-powheg-and-mg5_amc)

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
User review `notes/Vpol_tt_semi_AN/human-review-3.md`. Decisions: two-agent review flow (substance `reviewer` + reader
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
User review `notes/Vpol_tt_semi_AN/human-review-4.md`; plan `planning/Vpol_tt_semi_round4_plan.md`. Decisions (user,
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


## 2026-12-15 R&D: NLO top and W→qq̄ decays in POWHEG and MG5_aMC
Cite-checked against the full texts (cache `literature/.cache/<id>/`; no extractor notes yet) and the installed codes.
- **POWHEG hvq** (0707.3088): NLO QCD on-shell tt̄; decays LO with approximate spin correlations (FLMW,
  hep-ph/0702198); "neither exact LO spin correlations nor radiative corrections to decays" (1412.1828 §4.3).
  MiNNLOPS tt̄ (2112.12135 §4.4): NNLO QCD production, same LO decays. No POWHEG tt̄ with NLO EW found (INSPIRE;
  bb4l: EW "will follow in the future", 1607.04538 p. 37).
- **POWHEG-BOX-V2 ttb_NLO_dec** (1412.1828): NLO QCD in production and in t→Wb *and* W→qq̄ (NWA, exact spin
  correlations; MCFM O(αs) W→qq̄ virtual, width normalised by eqs. 2.1–2.3); finite width and non-resonant terms by
  LO reweighting. `allrad 1` puts one POWHEG emission in every resonance (production, t, t̄, hadronic W); `nlowhich 1`
  switches decay radiation off (LO decays + shower; decay virtuals dropped too, `virtual.f`), so one generator gives the
  NLO-decay on/off comparison. Trap: `allrad` defaults to 1 and the code exits unless `nlowhich 0`, so `nlowhich 1`
  needs `allrad 0` (`init_processes.f`). nlowhich 1 vs CMS hvq: exact LO decay spin correlations at NLO-production
  accuracy (hvq: FLMW hit-and-miss), LO off-shell/non-resonant reweighting (hvq: Breit-Wigner + reshuffle; tt̄ ~5%
  higher, 1412.1828 §4.3), μ0 = √(mT,t·mT,t̄) (hvq: mT,t), internal NLO Γt and hard-coded M_W/Γ_W/CKM.
  `topdec/tbardec 1` = hadronic. CMS: 2017 13 TeV dilepton gridpacks only (`phys_generator/gridpacks/2017/13TeV/
  powheg/V2/ttb_nlo_dec/`); shower hook `PowhegResHook` (ttb_NLO_dec and bb4l) in CMSSW_15_0.
- **bb4l-sl** (2307.15653 §5.2–5.3): full off-shell ℓνjjbb̄ at NLO QCD, resonance-aware; built as a plugin that
  re-decays a bb4l-dl W hadronically and adds one POWHEG W→qq̄′(+g) emission with exact spin correlations (DPA), the
  W→qq̄ virtual only as a constant BR factor (eq. 5.7). Not in the public POWHEG-BOX-RES svn (b_bbar_4l, r4084).
- **MG5_aMC 3.6.4**: NLO QCD (+ complete NLO EW at fixed order only; NLO+PS for QCD splittings, 1804.10017 p. 7 and
  UpdateNotes 3.0.1/3.6.3); decays LO via MadSpin (1405.0301 §2.5). Tested: NLO decay chains refused ("ML5 cannot yet
  decay a core process including loop corrections"); `w+ > u d~ [QCD]` runs only at fixed order
  (`amcatnlo_run_interface.py:1966`), Γ_NLO/Γ_LO = 1.0380 ± 0.0005 vs 1 + αs(M_W)/π = 1.0384.
- **Pythia decay ME corrections** (hep-ph/0010012 eqs. 14–17) depend only on (x1, x2, r), so (inference) they are blind
  to the W polarization. Size at stake: O(αs) final-state corrections flatten the polarized-W polar distribution
  (convexity −6 to −8%, A_FB −1.5%, massless quarks; 1204.5295 p. 23).
- **POWHEG decay radiation vs shower MECs** (understood only partly): with the hardest decay emission from POWHEG, MECs
  act only on later emissions, so the sensitivity drops (bb4l-sl: fiducial σ few ‰ vs −2.5% for hvq+Wt, 2307.15653
  p. 52). For hvq, Pythia/Herwig MECs ≈ NLO decay up to normalisation (1801.03944 §2, §6). Open: ttb_NLO_dec allrad
  stays MEC-sensitive, "quite unexpected" (1412.1828 p. 22); Herwig 7.1 MEC vs internal POWHEG differ, "puzzling";
  ShowerVeto vs FullShowerVeto 200 MeV unexplained (1801.03944 §6.2.1). Only top-mass and dilepton observables were
  studied; no study of W→qq̄ jet substructure or polarisation. Ours: noMEC shifts the fitted ρ00 by −0.039 ± 0.004
  (AN app_recoil). Test: ttb_NLO_dec allrad / nlowhich 1 × MEC on/off on ρ00.
- **MG5_aMC-only bolt-on: not possible at user level.** No NLO decay events (fixed order only), no NLO decay chains, no
  polarised NLO processes ("Polarization restriction can not be used for NLO processes", tested); MadSpin attaches
  decays with LO matrix elements; MC@NLO has no per-resonance counterterms or shower vetoes for decays (1412.1828 p. 4).
  MG5 MC@NLO + Pythia8 defaults: FSR MECs on for the first emission only, ISR MECs off (`shower_card.py`), i.e.
  hvq-level decays. Only full off-shell MC@NLO remains (1603.01178, single top; not tested for tt̄ ℓ+jets).
- **NNLO options (2026-12-15).** Event level: only POWHEG-BOX-V2 `ttJ_MiNNLO` (2112.12135): NNLO+PS production,
  tree-level decays with spin correlations, `semileptonic 1`, off-shell approximate (`zerowidth 0`); no CMS
  gridpack (Run 3 MiNNLO area: WW only). Off-shell dilepton NNLO+PS in progress (Biello et al., INSPIRE 3103675).
  No generator has NNLO production together with NLO or NNLO decays. Fixed order with NNLO decays: dilepton NWA only
  (1705.08903, 1901.05407, 2008.11133); no ℓ+jets with NNLO W→qq̄ found. Bolt-on NNLO decay precedent: `h_bbg`
  (1912.09982), valid because the Higgs is a scalar ("no spin-correlation effects", p. 3); a W→qq̄ analogue does
  not exist.
- **ttJ_MiNNLO details:** native decays = FLMW as in hvq (2112.12135 §4.4, ref. [129]), applied to tt̄+jet
  Born/real; on-shell by default (`zerowidth 1`), off-shell via hvq's algorithm; Γt and Γ_W are inputs (1.35, 2.0854);
  light quarks massless in the matrix elements, reshuffled after; no hdamp (tt̄+jet Born, `bornktmin`); the driver uses
  only `pTmaxMatch = 1` (no PowhegHooks veto); POWHEG-BOX-V2 + OpenLoops 2.
- **EW production terms** (qq̄→γ*/Z→tt̄, bb̄→tt̄ with t-channel W, γg→tt̄): in none of the generators. hvq Born is
  gs⁴ only (`hvq/Born.f`); ttb_NLO_dec MCFM `qqb_QQbdk` and its MadGraph reweighting `QCD=2 QED=4` (the 4 = W vertices);
  bb4l O(αs²α⁴) (1607.04538 l. 476) and `res_powew 4`; MiNNLO `AlphaPower 0`, `order_ew 0`; MG5 `p p > t t~` picks
  QED=0 and `[QCD]` sets the Born to QED=0 (both tested). LO MG5 13.6 TeV, 5 flavours, QCD<=2 QED<=2 vs QED=0:
  inclusive 569.1 ± 1.2 vs 565.8 ± 1.3 pb (+0.6 ± 0.3%), ptheavy 300: 17.53 ± 0.08 vs 17.55 ± 0.08 pb (−0.1 ± 0.7%);
  photon-initiated with LUXqed negligible (1705.04105 l. 382). Can be added in MG5 LO (`QED<=2`) for a test.
- **Further options:**
  - Herwig 7 `ShowerHandler:HardEmission POWHEG`: hardest decay emission only, LO normalisation (1303.4563);
    t→bWg spin-averaged (eq. 8), generic decays with helicity amplitudes (p. 10); SM W→qq̄ path unverified.
  - Vincia: helicity shower needs Born helicities; tree-level MECs not implemented (`VinciaMECs.html`).
  - Known answers: NNLO top-decay helicity fractions 0.687(5)/0.311(5)/0.0017(1) (1005.2625, top rest frame; ours is
    the W lab helicity frame); O(αs) polarised W→qq̄ angular coefficients (1204.5295) as a parton-level test of MEC vs
    POWHEG decays.
  - DCTR reweighting of full-sim hvq to another generator (CMS, INSPIRE 2873970: NLO→NNLO tt̄ tried).
- **Conclusion:** no bolt-on is needed; ttb_NLO_dec semileptonic (allrad vs nlowhich 1) is the route. A home-made
  bolt-on to hvq/MG5 LHE would re-implement bb4l-sl. Not yet in LCG_109 as an executable (only `libttb_NLO_dec.so`),
  and Pythia 8.317 has no resonance hook: vpolgen would need `PowhegResHook` ported.
