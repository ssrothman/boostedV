# WP4: selection, topologies, top reconstruction and backgrounds (method cards)

Sub-agent wp4, 2026-12-16 (user: "Can we also start WP4 in parallel?", `Vpol_tt_semi_QUESTIONS.md` 2026-12-16). Plan:
`planning/Vpol_tt_semi_plan.md` WP4 (and WP5, which takes its outputs). Status: **cards revised after the design check
(`reviews/20261216-wp4-design.md`, round 1); round 2 pending.** Outputs: `S =
/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4/`; result files with `anResults.writeResult` (meta: script, samples,
selection version, code version). Nothing is run on condor before the design check closes.

## Contents
- [Inputs and what they allow](#inputs-and-what-they-allow)
- [Conventions shared by every card](#conventions-shared-by-every-card)
- [A. Categories and selection](#a-categories-and-selection)
- [B. Reconstruction of both tops](#b-reconstruction-of-both-tops)
- [C. Backgrounds and control regions](#c-backgrounds-and-control-regions)
- [D. Bins in m(tt̄), p(W), |y(W)| and topology](#d-bins-in-mtt-pw-yw-and-topology)
- [Records](#records)
- [Measurements made for the sizing (2026-12-16)](#measurements-made-for-the-sizing-2026-12-16)
- [Budget](#budget)
- [Decisions for the user](#decisions-for-the-user)

## Inputs and what they allow
- **Full-simulation pilot** (RunIII2024Summer24, 2% of the files): `20261202_vpolttsemi-pilot2` (18 samples) and
  `20261204_vpolttsemi-pilot3` (TTtoLNu2Q_Mtt-700to1000, TWminustoLNu2Q), 207 NANO files in
  `/store/user/srothman/boostedV/<tag>/` (read only). TTtoLNu2Q: 216 MiniAOD files, 9 505 089 generated events, 24 NANO
  files with 1 053 469 written events (11.1%). At the ℓ+jets cross section of `xsec.yaml` (405.7 pb, the branching
  fraction included) the pilot is **23.4 fb⁻¹**; the m(tt̄) slice adds 497k events in 700–1000 GeV. Config
  `simulation/configs/Vpol_tt_semi_pilot.yaml` (objects, corrections and their POG sources cited there;
  `simulation/JOURNAL.md` 2026-12-02).
- **The NANO is skimmed**: an event is written only with a reco or generator AK8 jet above 180 GeV, |η| < 2.5
  (`selection.jetSkim`), and one tight lepton at reco or generator level. Consequences:
  - every efficiency denominator (all signal events of a truth bin) is missing 89% of the events: it comes from the
    **LHE pass** (Records), which reads the hard process of every generated event of the pilot's MiniAOD files;
  - the numerators of the two boosted categories are complete (they require a reco AK8 jet above 200 GeV; journal
    2026-12-02: all unskimmed test events with a corrected reco or gen AK8 jet above 200 GeV were kept);
  - the resolved category as defined (no AK8 jet) is not in the pilot: three quarters of it have no reco AK8 jet above
    200 GeV (measured, below). Its numerators come from an **unskimmed NANO** of TTtoLNu2Q (Decision 2, sized below);
    on the pilot only the subset with a reco AK8 jet above 200 GeV (round 4's R, data-realisable and skim-inert)
    can be studied, and it is labelled R_AK8.
- What the NANO stores (checked on `TTtoLNu2Q/nano_0.root`): AK4 PUPPI jets with V5 JEC and the nominal JRV2 JER
  (pT > 20 GeV, every η, source order, not pT-sorted), UParT/PNet/DeepJet scores, hadron flavour; AK8 jets with all
  constituents, soft-drop mass, GloParT 3 and ParticleNet scores, τ₁₋₄; `SelectionMET` (type-1 PUPPI MET with JER and
  muon propagation, the MET of the W selections); the W channels with the reconstructed neutrino; muon scale factors
  (`WmunuMuonSF`); pileup weights with up/down; `PSWeight` (4: ISR and FSR up/down); `LHEScaleWeight`; `LHEPart`
  (W±, b, b̄ and the W decay products; the tops are dropped by the NANO table); `GenPart` (pruned: tops, W, b,
  leptons, neutrinos); `GenHadV` (the hadronic W after the shower and its quarks). The MiniAOD's
  `LHEEventProduct` keeps the tops (FWLite read, below).
- **Generator-level tier 1** (WP3): t1P0–P8, t1H0, t1H1 (boosted LHE, p_T(W_had) > 180 GeV) and t1rP0–P8, t1rH0, t1rH1
  (resolved LHE, no filter), 4M events each, the same hard-process events under each shower, `records.genSelection`
  and `resolved.py` selections. They carry the model dependence that the single-generator pilot cannot.
- **Round-4 baseline** (`make_reco_categories.py`, `make_fullsim.py`, `make_bkgreq.py` on the pilot records
  `vpolgen/reco/`; note sections removed in 6e7e22b): per 100 fb⁻¹, boosted top 20 237 events, purity 76%; boosted W
  369 080, 57%; resolved (only events that also have an AK8 jet above 200 GeV) 433 480, 43%. Boosted W with the
  window: other jets of tt̄ 15.7% of the candidates, and their normalisation needed to 0.6% for half a standard
  deviation at 310 fb⁻¹ (`bkgreq_table.tex`): the backgrounds dominated the detector-level precision. At 23.4 fb⁻¹
  the pilot holds about 3.6k correct boosted-top candidates: maps of T are inclusive or coarse.
- **From WP3**: the resolved estimator is R2 (the dijet decay angles; R1 is not usable); the in-jet requirement removes
  |cos θ*| → 1 (B); the leptonic-W calibration (C1, C2) needs the leptonic side reconstructed with its resolution;
  WP3 E fixed generator-level bins (resolved p_T [0, 100, 200, 300, 450, ∞), |y| [0, 0.8, 1.6, 2.4), m(tt̄) [0, 400,
  500, 700, ∞); boosted p_T [200, 300, 450), m(tt̄) [0, 600, 750, ∞)); WP3 C3 found the top-frame response
  shower-dependent by 0.03–0.06 in ρ₀₀, up to 0.014 of it from the b choice.

## Conventions shared by every card
- **Truth.** Level (i), the hard process: the LHE tops, W bosons and their decay products (the LHE pass for every
  generated event; `LHEPart` plus W + b for the written ones, cross-checked against the LHE pass on the joined
  events). Level (ii), after the shower: `GenPart` last-copy tops, W and b, `GenHadV`. Decay angles (lab helicity frame,
  AN conventions: the fermion is u for W⁺ → ud̄, d for W⁻ → dū, ν for W⁺ → ℓ⁺ν, ℓ⁻ for W⁻ → ℓ⁻ν̄) from level (i)
  unless stated. Top frame (ii) of the plan: `bvana.ttspin.kinematics` and `frameTriads(…, 'top')` (lab → tt̄ → top →
  W), whose cos θ also equals `spin.helicityAnglesP4(frame=top)`.
- **Signal.** Semileptonic tt̄ with an e or μ from the W at the LHE (TTtoLNu2Q, the m(tt̄) slice stitched as in
  `make_fullsim.stitchSamples`). τ events are their own class: their hadronic W is signal-like, their leptonic W is not.
  A selected candidate is **correct** when: boosted W, both hadronic-W quarks (level ii) within ΔR 0.8 of the AK8 axis
  and no top-decay b within 0.8; boosted top, the chosen subjet pair matches both W quarks within ΔR 0.3; resolved,
  the two W jets match the two quarks within ΔR 0.4 (round-4 definitions).
- **Weights.** genWeight × pileup weight × σL / Σ genEventSumw (100 fb⁻¹, `records.LUMI`) × muon SF (`WmunuMuonSF`:
  ID, isolation, trigger) × electron ID SF and electron HLT SF (EGM `electron.json.gz` `Electron-ID-SF` and
  `electronHlt.json.gz` `Electron-HLT-SF`, 2026-12-07 proposed: `OPEN_QUESTIONS.md` Analysis decisions 6) × b-tag SFs (BTV 2026-10-20, fixed working point, method 1a with
  the per-flavour efficiencies measured on the pilot's tt̄): `UParTAK4_mujets` for b and c jets (c with the doubled
  uncertainty of the file) and `UParTAK4_light` for light jets. `UParTAK4_comb` is not used: its description in the
  file says it "should not be used by ttbar measurements with large overlap of SF derivation phase spaces (emu, >=2j
  and e/mu ==4j)", which R overlaps. Every file is pinned to a dated directory; version check 2026-12-16: EGM has
  2026-12-04 and 2026-12-07 after the production's 2026-12-01, and only `electron.json.gz` differs (the promptMVA fix;
  `electronSS_EtDependent`, applied in the production, and `electronHlt` are identical by checksum); BTV 2026-10-20
  is the newest. **No 2024 SF or calibration exists** in a dated directory for: the ML W/top taggers and τ₂₁/τ₃₂ (only
  the branch directories `add-W-Top-SF`, `add-GloParT3-WPs`, which may not be used), the soft-drop mass scale and
  resolution (no JMS/JMR in `fatJet_jerc.json.gz` 2026-07-16), the MET XY correction and the high-p_T muon regime
  (QUESTIONS 2). Requirements on these quantities are measured, and their sensitivity is propagated as a derivative:
  for m_SD, ∂/∂(scale) at ±1% and the effect of an extra 10% Gaussian resolution, reported per percent, not as an
  uncertainty (its size needs a POG number; draft question JME 5 in `OPEN_QUESTIONS.md`).
- **Objects** as the pilot config (POG-cited there): muon tight ID + tight PF isolation, p_T > 27 GeV, |η| < 2.4;
  electron cut-based tight, p_T > 33 GeV; single-lepton triggers; `Selection_Wmunu`/`Selection_Wenu` (which include
  good vertex, MET filters and the jet veto map, `NANO.md` §4). AK4: TightLeptonVeto ID (`jetId` bit 1), p_T > 30 GeV,
  |η| < 2.5, ΔR > 0.4 from the lepton, sorted by p_T offline; b tag UParTAK4B > 0.1272 (2024 medium, BTV
  `UParTAK4_wp_values`, 2026-10-20). AK8: p_T > 200 GeV, |η| < 2.4, tight ID, ΔR > 0.8 from the lepton.
- **Precision of a selection** (as round 4): the data term σ per 100 fb⁻¹ of the even parameters per W charge, from
  the category's estimators (boosted W: E1C one-point about the jet axis; boosted top: the three-subjet pair R2-type
  estimators; resolved: R2), response by reweighting the true (level i) decay angles to the production ρ of the bin
  (now from the LHE pass: all events of the bin), debiased information (`bvana.polar`); with backgrounds, the
  background-subtracted mean at known normalisations (card C). Odd parameters are WP3 D's.
- **The truth set.** The nine true harmonics (the dual functions of the true angles) used as the observables of the
  `polar` response. Their response contains the selection and nothing else, so a shift extracted with them is the
  selection's own effect. Every "selection bias" below is a shift of this extraction, never `spin.extract` on
  selected events (the moment estimator assumes full acceptance and returns an unphysical matrix under a cut). The response reweights by
  W(Ω | ρ)/W(Ω | ρ_gen) (`polar.responseMatrix`), whose variance is unbounded where W(Ω | ρ_gen) vanishes: in the
  **top frame** (ρ₊₊ ≈ 0.002 for the labelled fermion) every truth-set extraction uses the quark-blind p₋ = ½ family
  with the fermion label drawn per event (`resolved.symmetricFlip` of the event number, as WP3 C3 with the LHE id;
  it moves to the library as its second user), which bounds the density away from
  zero and sets the odd parameters to zero there (they are WP3 D's); in the lab frame the labelled fermion is kept,
  and each bin's minimum of W(Ω | ρ_gen) over its events and the Kish effective number of the weights are quoted
  (a bin with an effective number below half its events also switches to p₋ = ½).
- **Halves.** Every comparison of a map or a model with the events it predicts uses independent halves (event number
  parity): the map from one, the test on the other.
- **Decision rules.** A named prediction missed by 2–3σ is a surprise, investigated before anything builds on it; a
  null is judged by its pull distribution (`pairBenchmark.pullControl`); [I] marks an inference with the test that
  would settle it.

## A. Categories and selection
- *Definition.*
  - **Categories**, exclusive in the priority boosted top > boosted W > resolved (round 4: the order and the top
    threshold change σ(ρ₀₀) by a few per cent at most; generator level):
    - *boosted top (T)*: the leading AK8 jet with p_T > 400 GeV and m_SD 140–220 GeV; the W is the pair of its three
      exclusive-k_T subjets without the most b-like one (b-likeness: the largest UParT score of AK4 jets within ΔR 0.4
      of the subjet; mass closest to M_W when none has one), pair mass 60–100 GeV; one b-tagged AK4 jet outside the
      AK8 jet (the leptonic b).
    - *boosted W (W)*: the leading AK8 jet, m_SD 65–105 GeV, no b-tagged AK4 jet within ΔR 0.8, at least one outside.
    - *resolved (R)*: at least four AK4 jets, at least two b tags; the hadronic W pair, the hadronic b and the
      leptonic b chosen together by the χ² of card B; m(jj) 60–100 GeV. Variant R1b: at least one b tag (round 4).
      On the pilot only R_AK8 = R with a reco AK8 jet above 200 GeV.
  - **Requirement options** compared within each category (each added to the base above, one at a time): hadronic-top
    mass from card B in 120–230 GeV (all); card-B χ² below its 80% signal quantile (all); a second b tag (W);
    MET > 30 GeV or m_T(ℓ, MET) > 50 GeV (all, against QCD). Without a 2024 SF (measured only, adopted only with a
    stated SF route): τ₂₁ < 0.45 (W), τ₃₂ (T), GloParT W vs QCD > 0.5 (W) and Top vs QCD > 0.5 (T).
  - **Efficiency maps.** For signal events of a truth bin b (level i: p_T(W_had), |y(W_had)|, m(tt̄); and the
    inclusive 200–450 GeV boosted / 0–450 GeV resolved ranges), ε_c(Ω) = Σw(selected in c) / Σw(all signal in b), the
    denominator from the LHE pass (every generated event), the numerator from the pilot (W, T, R_AK8) or the unskimmed
    NANO (R). Ω is the hadronic W's (cos θ*, φ*) in the lab and the top frame, **and the leptonic W's** (cos θ*_ℓ, φ*_ℓ)
    in the same frames. Binned maps (20 × 12) for display; the summaries are unbinned and use no importance weights
    (the LHE pass gives every event of the bin, so selected events are compared with all events directly; design
    check item 16: weights 1/W(Ω | ρ_b) have unbounded variance in the top frame, where ρ₊₊ ≈ 0.002):
    - the **selection shift of the moments**, Δ_a = E_sel[Y_a] − E_all[Y_a] per bin, with Y_a the library's nine
      functions (`spin.testFunctions`: 1, c, s cos φ, s sin φ, 3c² − 1, sc cos φ, sc sin φ, s² cos 2φ, s² sin 2φ), both
      means weighted by genWeight only. Δ_a = 0 for every a when ε is flat, and Δ_a is exactly the bias the selection
      puts into the moment estimator of ρ; for an unpolarised W (uniform density) it equals the normalised moment
      ∫ε Y_a / ∫ε, which the toy below predicts;
    - the **non-factorisation test** (decides WP5's route; design check item 19): selected and all events of the bin
      counted in cells of the two W's angles, each W's angles in 20 bins of cos θ* × 12 of φ* (240 cells per W,
      57 600 joint cells, sparse; also the 10 × 10 cos θ*_h × cos θ*_ℓ projection), and the binomial product model ε_ij = a_i b_j
      fitted to them (binomial maximum likelihood, no weights). The test statistic is its deviance D against the
      saturated model, and its p-value is calibrated per bin by a parametric bootstrap at the bin's own counts (200
      replicas K_ij ~ Binomial(N_ij, a_i b_j), each refitted; below 1/201 the p-value is the tail of a scaled χ²
      matched to the mean and variance of the replicas' deviances, `ttreco.productTest` pTail, whose uniformity under
      the null is in the unit test; code review 2026-12-17 item 2), not from (I − 1)(J − 1) degrees of freedom, which cells
      with ε pinned at 0 or 1 overcount (design check item 20). Decision over the set of tests (bins × categories ×
      frames × options): the set is consistent with factorisation when the calibrated p-values are uniform (KS test
      p > 0.01, shown with `pairBenchmark.pullControl`-style plots) and none is below 0.01/n_tests; failing bins are
      listed with the cells that drive their deviance; the route is recorded per bin (below). Cell size: an edge inside a cell together with a spin correlation
      between the two W fakes an interaction, so the cells must be fine. Toy (`S/tools/product_test_phi.py`, 10⁶ events,
      density 1 + C c_h c_ℓ + A s_h s_ℓ cos(φ*_h − φ*_ℓ), factorised hard-edge ε with a φ*-dependent hadronic edge,
      bootstrap-calibrated p): with 6 × 4 cells per W the null fails whenever A ≠ 0 (D ≈ 320–400 against a bootstrap
      median of 215, p < 0.01 in 5 of 5) and passes with A = 0 (p ≈ 0.1); with 20 × 12 cells the null passes in 6 of 7
      replicas (p = 0.05–0.85; one below 1/20 with 20 bootstrap replicas) and the planted 0.1 c_h c_ℓ fails (D 19 834
      against 18 854, p < 0.05). The library test repeats this with 100 null replicas and requires their calibrated
      p-values to be uniform. **Power** (design check item 21): with 57 600 cells a real interaction is diluted, so a
      non-rejection alone does not mean "factorises". The size that matters is fixed before the run: the planted term
      κ_b c_h c_ℓ (in the frame of the witness) whose neglect moves bin b's witness by 0.01, half of the plan's example
      (a 10% mis-scaling of the hadronic rank-2 correlations moves it by −0.02; plan WP2, *beyond truth level*); κ_b is
      found by reweighting the bin's own selected events. Each bin's power against κ_b at its own counts is the rejection
      rate of the calibrated test over 100 toys drawn from the fitted product model times (1 + κ_b c_h c_ℓ). WP5 takes the
      product route in a bin only when that power is at least 80% and the test does not reject. **1/ε weights are
      essentially unavailable** (valid only where ε > 0 everywhere, plan WP2; design check item 22): every category has
      an ε = 0 region on one W or the other (the lepton threshold, the soft jet threshold, the containment edge, R's
      hole); the backward decay product stays above a threshold at every angle only for a W momentum below about 33
      GeV (μ, 27 GeV), 24 GeV (jet, 30 GeV) or 16 GeV (e, 33 GeV). So in a bin without a demonstrated product filter the
      choice is a witness defined on the accepted region, a fiducial claim and therefore **WP5's choice, to be put to
      the user when WP5 starts**, or "no entanglement statement". WP4 delivers per bin the test, its power, the ε = 0
      region and the routes they allow, and states in its result that **the product-filter power decides whether any
      detector-level entanglement statement is possible on the pilot** outside the fiducial option. A targeted low-dof likelihood-ratio test (fine free
      marginals plus the l ≤ 2 product terms) may replace the deviance only if its fit converges, it passes the hard-edge
      spin-correlated null of the toys above and it fails the plant; otherwise it is not used. The
      log-link fit log ε = α₀ + α·Y(Ω_h) + β·Y(Ω_ℓ) + γ·Y(Ω_h)⊗Y(Ω_ℓ) is kept only as a smooth summary of the size of
      any interaction (γ), not as the test: with hard edges and spin-correlated decays it reports γ ≠ 0 for an exactly
      factorised ε (design check's toy: 5.8σ at a correlation C = 0.1).
    - Every σ is a bootstrap over the joined events (the selected events are a subset of all) and is quoted with the
      Kish effective number of events.
  - **Model dependence of the selection**: the truth-set extraction with the response of the nominal applied to the
    selected events of a variation on the same hard-process events (paired; the production ρ is the same), per
    parameter, bin and category: Δρ_c. Detector level: the pilot's `PSWeight` FSR and ISR ×2, ×½ (the production ρ of
    the weighted events is recomputed and subtracted, in case the weights correlate with the decay). Generator level,
    for the requirements that can be emulated there (jet thresholds, windows, containment, b requirements, τ₂₁,
    the χ² top mass with true neutrinos): t1P0 against t1P1 (null), t1H0, t1H1, t1P5, t1P6, and t1rP* for R. The ML
    taggers have only the detector-level variations. Machinery: `records.shiftWithError` (WP3) with the truth set.
  - **Decision rule**, stated before any number: per bin and variation, with T = 0.3 σ_stat(310 fb⁻¹) of the
    parameter in that bin and σ_MC the paired MC error of Δρ_c: **pass** if |Δρ_c| + 2σ_MC < T; **fail** if
    |Δρ_c| − 2σ_MC > T; otherwise **inconclusive**: recorded as "not excluded at the MC precision", the bound
    |Δρ_c| + 2σ_MC is carried to WP5 as the nuisance's size, and an inconclusive requirement is kept only if it is
    needed for purity (card C). A requirement is kept when it improves the background-subtracted σ(ρ₀₀) (card C's
    levers included) and fails no variation; between options that pass, the flatter ε (smaller largest |Δ_a|) wins at
    equal precision within 5%.
  - Also, in passing: the Pythia shower settings of the Summer24 TTtoLNu2Q GEN step (question 13, first half).
    **Done 2026-12-16** (`S/provdump_TTtoLNu2Q.txt`, `edmProvDump` of
    `/store/mc/RunIII2024Summer24MiniAODv6/TTtoLNu2Q_TuneCP5_13p6TeV_powheg-pythia8/MINIAODSIM/150X_mcRun3_2024_realistic_v2-v2/2540000/528f9021-b93e-46e6-8e85-00aeabe915f3.root`):
    the GEN-SIM step ran in CMSSW_14_0_18, whose Pythia tool is 8.309 (`config/toolbox/.../pythia8.xml`);
    `Pythia8ConcurrentHadronizerFilter` with `pythia8CommonSettings`, `pythia8CP5Settings`,
    `pythia8PowhegEmissionVetoSettings`, `pythia8PSweightsSettings` and `processParameters` (`POWHEG:nFinal = 2`,
    `TimeShower:mMaxGamma = 4.0`); no `TimeShower:recoil*` setting in the PSet. In 8.309
    (`xmldoc/TimelikeShowers.xml` of the cvmfs `external/pythia8/309-*` build) `TimeShower:recoilToColoured` defaults
    to `on` (after the first gluon from the b of t → bW, the unmatched colour recoils against the b, not the W) and
    `recoilStrategyRF` does not exist. Mapping this onto our 8.317 `recoilStrategyRF` options is for the
    shower-recoil owner (question 13); t1P2 is labelled "recoil to b (CMS default)" in the samples table.
- *Prediction.*
  - Regression: with the round-4 definitions, the new records reproduce `recocat_table.tex` (yields, purities,
    simulated counts of T, W and R_AK8) exactly.
  - Implementation state (2026-12-17, code review `reviews/20261217-wp4-code.md`): T and W take their b-tag
    requirements from the round-4 columns (`r4_bScore1`, `r4_bScoreIn`: AK4 jets not cleaned against the lepton; 12
    events of `nano_0`), R from the cleaned AK4 jets; the T/W columns are to be rebuilt from `ak4_*` with the cleaning
    before the category results. Deferred (before the card A/B results are built on): the regression above, card A's
    moment-table and card B's top-frame known answers, a test of R1b's candidate rule (only one-tag events), and the
    log-link γ summary (not yet implemented; a separate c_edge function is dropped, `contained` replaces it).
  - Boosted W, containment edge (two massless quarks, the jet axis on the W, ΔR in (y, φ)): at y = 0 the backward
    quark leaves the R = 0.8 cone at |cos θ*| = c_edge(p_T, φ*), between c_lo and c_hi: 0.588–0.654 at 200 GeV,
    0.786–0.823 at 300 GeV (design check's numbers; `ttreco.contained`, whose test reproduces them). ΔR is invariant
    under longitudinal boosts but the lab helicity frame is not (it turns with the W rapidity), so in (θ*, φ*) the
    edge also depends on y (code review 2026-12-17 item 1; card A *Edge* compares per |y| slice). The band comes from φ*: a
    displacement toward the beam (φ* ≈ 0, π) has Δy = asinh(tan α) > α, so ε is lower there inside the band, which
    gives the hadronic map a **negative cos 2φ* moment** (the Re ρ₊₋-like one).
  - Moments of ε_W from the containment alone (toy: massless quarks, the jet axis on the W, 2M uniform decays,
    `S/tools/edge_toy.py`, the known answer of `ttreco.contained`'s test), the mean of the library's Y_a over
    contained uniform decays, i.e. Δ_a for an unpolarised W:
    | p_T (GeV) | 200 | 250 | 300 | 450 |
    |---|---|---|---|---|
    | band [c_lo, c_hi] | 0.588–0.654 | 0.709–0.758 | 0.786–0.823 | 0.897–0.916 |
    | Δ(3c² − 1) | −0.611 | −0.460 | −0.351 | −0.178 |
    | Δ(s² cos 2φ*) | −0.016 | −0.008 | −0.004 | −0.001 |
    A pure step at c_hi gives Δ(3c² − 1) = c_hi² − 1 = −0.572 at 200 GeV; the band adds −0.04. For a bin, these are
    averaged over the bin's p_T spectrum and depend on its ρ_b (the toy's uniform density is a reference). The mass
    window adds to Δ(3c² − 1) (it removes asymmetric decays that lost
    radiation) [I: by 0.04–0.10], and the reco jet axis smears the edge [I: by about 0.03 in |cos θ*|].
  - Leptonic side: the lepton threshold removes the backward charged lepton. With θ_ℓ the charged lepton's angle to
    the W direction in the W rest frame (θ_ℓ = θ* for W⁻, π − θ* for W⁺ in the AN convention), E_ℓ = (E_W/2)(1 + β
    cos θ_ℓ) > p_T^min gives the edge cos θ_ℓ > (2p_T^min/E_W − 1)/β: −0.74 (μ) at p_T(W) = 100 GeV and −0.81 (μ), −0.74
    (e) at 200 GeV for a central W [I: the p_T threshold acts on p_T, not E, so the true edge is higher by the polar
    angle; the map will show by how much]. |Δ(3c² − 1)| < 0.1 for ε_ℓ and Δ(c) ≠ 0: the leptonic ε has an odd part
    in cos θ_ℓ, unlike the hadronic one.
  - Non-factorisation: the product test passes for the base selections, where each side's requirements act on that side only
    [I]; larger, unknown, for MET/m_T and the χ² top mass, which use both sides.
  - Resolved: ε falls at |cos θ*| → 1 where the softer quark is below the jet threshold (p_T(W) = 100 GeV: |cos θ*| <
    0.68 for a 30 GeV soft jet, [I] ±0.1 for the jet response), and above about 400 GeV develops a hole at cos θ* ≈ 0
    (the quarks closer than ΔR 0.4: 2m/p = 0.36 at 450 GeV).
  - Substructure requirements beyond the window (τ₂₁, GloParT) sculpt further toward symmetric decays: Δ(3c² − 1)
    more negative by 0.06–0.20 [I, round 4: the W tag kept 24% of the window's signal].
  - Model dependence Δρ_c: below 0.01 in ρ₀₀ for the window and containment (geometry) [I], larger for τ₂₁ and the
    taggers (they read the radiation pattern): unknown, measured.
  - The top-mass requirement: purity 57% → about 70% at the cost of half the signal (round 4 with the crude
    assignment); with card B's χ² assignment, more signal kept at the same purity [I].
- *Validation* (each seen to fail on its planted defect before it is believed).
  - **Angles of the LHE pass** (the spin-1 decay has only l ≤ 2): the l = 3, 4 moments of all events of each bin are zero within their errors,
    for both W, in both frames. Planted defect: the "fermion" taken as the harder of the two decay products (folds
    cos θ* → |cos θ*|, which has l = 4 power): must fail.
  - **Edge**: in 20 GeV slices of p_T and of |y(W)| (the lab helicity frame turns with the W rapidity: at 200 GeV
    the toy's Δ(3c² − 1) goes from −0.61 at η = 0 to −0.50 at η = 2 and a Δ(sc cos φ) of +0.08 to +0.10 appears,
    code review 2026-12-17 item 1; the toy table above is for y = 0, and the forward slices are compared with the toy
    at their own rapidity), the half-height of the φ*-averaged ε_W(|cos θ*|) lies in the slice's [c_lo, c_hi] widened by 0.03
    (jet-axis resolution); the band's cos 2φ* sign as predicted. Planted defect: the leptonic W's angles in place of
    the hadronic ones (no edge: fails).
  - **Azimuth, generator level** (known answer from the Herwig dipole study, `planning/shower_production/
    herwig_dipole.md` §2.7.1, `result_herwigdipole_v3.json` key `azimuth`): the t1P0 hadronic-W map under the boosted
    generator selection, fitted as ε ∝ 1 + a₁ sgn(cos θ*) cos φ* + a₂ cos 2φ* in the same 80 (p_T, |η|, cos θ*) cells,
    reproduces a₁ = +0.1412 ± 0.0012 and a₂ = −0.0446 ± 0.0012 within 2σ (H1: +0.1493, −0.0510). Planted defect: the x
    axis taken away from the beam flips a₁. The containment toy above has no a₁ term (it puts the W at y = 0 and the
    axis on the W); the map shows where a₁ comes from [I: the W rapidity or the jet axis].
  - **Fold implementation** (reweighting; this checks the code and the cell size, not the factorisation, which a
    reweighting in Ω leaves untouched): half B of the pilot tt̄ reweighted exactly in the true angles to longitudinal,
    transverse and ρ₀₀ + 0.05; the selected yields per cell and the truth-set extraction predicted from half A's map
    folded with half B's reweighted truth, within errors. Planted defects: the map flattened in φ*, the map of the
    neighbouring p_T bin, the boosted-W map applied to R.
  - **Factorisation with genuinely polarized samples** (generator level): the round-4 untruncated MadGraph `{0}` and
    `{T}` samples (`TTsemi_W0_notrunc_r4`, `TTsemi_WT_notrunc_r4`: records `jets`, `tt`, `lhe`, `ak4`, `top3` on EOS
    `vpolrecords`, 200k events each) through the generator-level selection, against the fold of the map of the SM
    sample of the **same generator and shower** (the round-4 decay-chain nominal `TTsemi_tmpl*_r4`, 4M), with each
    sample's own true angles at level (ii) (the shower record, which needs no LHE join: the round-4 join lost events);
    t1P0's map as a second comparison. Maps in 20 GeV p_T slices (the edge moves from 0.654 to 0.823 across 200–300
    GeV, so a bin-averaged map fails wherever the spectra differ). Here the polarization changes p(x | Ω) (the matrix
    element, not a weight), so a mismatch measures non-factorisation. Planted defect: the p_T-inclusive 200–450 GeV map
    must fail. Power: the σ of each compared moment is quoted from the selected count before the comparison (about
    0.01 per 10⁴ selected events).
  - **Null**: t1P1 against t1P0 (same events, reseeded): Δρ_c pulls within the null band. The `PSWeight` reweighting
    with the weights set to 1 gives Δρ_c = 0 exactly (wiring).
- *Reuse.* `spin.helicityAnglesP4`, `spin.decayDistribution` (p_b), `joint.dualFunctions` (the truth set and Y_a),
  `ttspin.kinematics`/`frameTriads`/`angles`, `polar.responseMatrix`/`fitTheta` (truth-set extraction), the debiased
  information, `records.genSelection`, `records.shiftWithError`, `resolved.choosePair` (generator level),
  `make_merged.subjets3`, `ttRecoRecords` (estimator and three-subjet rows). New in the library
  (`analysis/bvana/ttreco.py`): the category assignment, the containment edge c_edge(p_T, φ*), the selection shift Δ_a
  and the log-link factorisation fit, each with a known-answer test (a step efficiency on uniform decays gives
  Δ(3c² − 1) = c² − 1; a flat ε gives Δ = 0; for the product test, toy decays with the joint density 1 + 0.3 c_h c_ℓ and the
  exactly factorised hard-edge ε = 1(|c_h| < 0.65) 1(c_ℓ > −0.75) must pass (p > 0.01 in 95% of 100 replicas), and the
  same with ε × (1 + 0.1 c_h c_ℓ) must fail at 10⁶ events (the toy `S/tools/product_test_toy.py`, 10 × 10 cells: null
  passes 20/20 at C = 0, 0.1, 0.3 with deviance 18–34 for ≤ 81 dof, planted fails 3/3 with deviance about 4200; the fit
  must be the binomial maximum likelihood: a Poisson-style alternating update fails the null where ε → 1); for the γ summary, ε = exp(Σ α_a Y_a^h + Σ β_b Y_b^ℓ +
  0.1 c_h c_ℓ) returns γ = 0.1 for that term; the edge band
  and moments against the toy table above, which reproduces the design check's band).
- *Cost.* The records and the LHE pass (Records); maps and moments local in minutes per category; truth-set
  extractions and precisions on condor, about 2 core-h; generator-level model dependence about 2 core-h.

## B. Reconstruction of both tops
- *Definition.*
  - **Leptonic W**: lepton + `SelectionMET`; p_z(ν) from m(ℓν) = M_W (`neutrino.solutions`; complex roots → real
    part). Variant: the analytic ellipse solver (minimum distance of the MET to the neutrino ellipse given t → bℓν,
    Betchart, Demina, Harel; citation to be checked before use), which needs the b assignment first.
  - **Assignment** per category: the candidates for the two b jets are the b-tagged AK4 jets (and, when only one is
    tagged, the untagged jets with the highest UParT scores) outside the W candidate; minimise
    χ² = ((m_tlep − m_t)/σ_lep)² + ((m_thad − m_t)/σ_had)² [+ ((m_jj − M_W)/σ_W)² in R] over the b assignments, the
    two ν solutions and, in R, the W pair; m_thad from the W candidate + b (T: the AK8 jet itself, m_SD); σ's from the
    correctly assigned events of half A (Gaussian core fit).
  - **Reconstructed quantities**: both tops, m(tt̄), p_T and |y| of both W, the top-frame axes of both W (z = W
    direction in its top's rest frame via lab → tt̄ → top), the decay angles of the leptonic W in the lab and top
    frames, and of the hadronic W from its two jets / subjets (quark-blind |cos θ*|) in both frames.
  - **Resolution and migrations** (truth level i): the core width and the tails of m(tt̄), p_T(W), |y(W)| per
    category; the angle between the reconstructed and true top-frame z axis of each W; the correlation and the
    resolution of the leptonic cos θ*, φ* and the hadronic |cos θ*| (lab and top frame) with truth; the fraction of
    correct assignments (both b, the ν solution closest to the true p_z, the W pair); the migration matrices of card D
    and between categories and true topologies (true topology at level i: T if the three top quarks lie within ΔR 0.8
    of the hadronic top, W if only the two W quarks do, else R).
  - **Decomposition** of the resolution by substitution, one at a time on the same events: the true ν (p_z or the
    full vector), the true b assignment, the true W candidate; with all three, only the jet response remains.
  - **Model dependence of the reconstruction**: the assignment fraction and the top-frame z-axis residual under the
    `PSWeight` variations (detector level), and at generator level the χ² against `resolved.chooseTopB` (the C3
    choice) on t1rP0 and t1rH1 with true neutrinos.
  - **"Usable" for the top frame**, defined before the run: (a) the correlation of the reconstructed and true
    top-frame cos θ*_ℓ is at least 0.6, and (b) the reconstruction's own model dependence, the H1 − P0 shift of the
    top-frame truth-set ρ₀₀ with the reconstructed frame minus the same shift with the true frame (generator level,
    t1r, true neutrino), passes card A's decision rule (pass or inconclusive with the bound carried to WP5). If (a) or
    (b) fails, the ellipse solver is run and compared on the same criteria; if both fail, the top frame is reported as
    not usable at detector level in that category.
- *Prediction.*
  - Complex neutrino roots in 25–35% of the events [I, the usual size for m_T > M_W after resolution]; the chosen root
    is the one closer to the truth in 60–70% (smaller |p_z|), more with the top-mass choice.
  - b assignment correct (given both b jets reconstructed and tagged): W category 80–90% (the hadronic b is near the W
    jet), T 85–95% (the leptonic b is the only one outside), R 50–65%; the full R assignment (W pair and both b)
    40–55%, about 30% of all R events once jet losses are counted [I].
  - m(tt̄) core resolution 8–12% in T and W, 10–15% in R [I]; p_T(W_had) 5–8% (AK8 jets), 10–15% (dijets); |y| better
    than 0.05.
  - Leptonic cos θ*: correlation with truth 0.88 in the lab (round 4: 0.88 with the W-mass neutrino), 0.65–0.85 in the
    top frame, which adds the b and the ν p_z [I].
  - The top-frame z axis of the hadronic W: median angle to the truth 0.1–0.3 rad in W and T, larger in R [I].
  - The reconstruction's H1 − P0 effect on the top-frame ρ₀₀ in R: of the order of C3's b-choice part, 0.01 [I].
- *Validation.*
  - **Library known answers** (`tests/test_ttreco.py`): toy events built from partons with on-shell W (M_W) and tops
    (m_t), jets = partons, MET = the neutrino p_T: the χ² returns the true assignment in every event with χ² = 0 to
    rounding, and one ν root equals the true p_z; the top-frame angles of the reconstructed four-vectors equal those of
    `ttspin` on the truth. Planted defects that must fail: the two b jets swapped in the hypothesis loop, the sign of
    the discriminant root flipped, the boost chain composed as lab → top (φ differs from `ttspin`).
  - **Substitution ladder**: with every object replaced by its truth (true ν, b and W partons as the jets), the
    reconstructed angles equal the truth to rounding on the pilot events; planted: the shower-level W in place of the
    LHE W (nonzero residuals, which also measure the level (i)–(ii) difference).
  - **Migration matrices**: the reco-binned yields of half B predicted from half A's matrix times half B's true yields,
    χ²/ndf ≈ 1, also after reweighting half B's true m(tt̄) spectrum with a top-p_T-like slope; planted: the
    transposed matrix fails.
- *Reuse.* `neutrino.solutions`/`choose`, `ttspin` (frames, angles), `spin.boost`, `polar.subjetEstimators` (R2 of the
  jet pair), `resolved.choosePair`/`chooseTopB` (the generator-level analogue). New in `bvana/ttreco.py`: the χ²
  assignment (vectorised over hypotheses), the migration matrix with purity and stability.
- *First measurements* (2026-12-17, TTtoLNu2Q pilot records; `S/tools/chi2_widths.py`; `ttreco.categories` with
  the six highest-p_T AK4 jets above 30 GeV and ΔR > 0.4 from the lepton, W-jet candidates any jet): the core widths
  from the correctly assigned R_AK8 candidates (round-4 AK8 candidate present) of half A (2σ-clipped Gaussian,
  stable after one iteration) are σ_lep = 20.7, σ_had = 17.2, σ_W = 10.3 GeV (means 173.1, 173.1, 82.6); with them
  the full R assignment (both b and the W pair) is right in 54.5% of half B's 25 173 R_AK8 events and in 53.8% of its
  42 680 R events without the AK8 requirement (prediction 40–55%). The two b alone are right in 78.6% of R_AK8
  (code review round 2, current code; prediction 50–65%): a surprise to be investigated in R proper (unskimmed NANO)
  before it is used [I: the pilot's jet skim selects boosted, well-separated tops].
- *Cost.* Local on the records, minutes; the generator-level comparison about 1 core-h.

## C. Backgrounds and control regions
- *Definition.*
  - **Composition** per category after the chosen selection (card A): correct candidates (signal), and the classes of
    round 4: correct W outside the measured bin, uncontained W, top jets (b inside), other jets of tt̄, τ+jets tt̄,
    dilepton and all-jets tt̄, single top (tW, whose hadronic W is a real top-decay W with its own ρ; t-channel),
    W+jets, Drell–Yan, VV, QCD multijet. **Full R's non-tt̄ backgrounds are not estimated on the pilot**: the pilot's
    background samples are skimmed (so only R_AK8 exists for them), and the soft region where full R lives is not
    simulated at all for W+jets (the pilot's `WtoLNu-2Jets_PTLNu-100/200/400/600` start at p_T(ℓν) = 100 GeV) or DY
    (`DYto2L-2Jets_PTLL-200` and up); a ratio R/R_AK8 cannot recover that. Full R has its tt̄-internal classes from the
    unskimmed NANO; its non-tt̄ classes are left to the scale-out, which needs unskimmed W+jets (the 2024
    `WtoLNu-2Jets_Bin-{1J,2J}-PTLNu-40to100` and `-100to200`, or `WtoLNu-4Jets_Bin-{1J,2J}`), DY (`DYto2L-2Jets_Bin-MLL-50-PTLL-100`,
    or the `DYto2L-4Jets` HT bins) and single top (t-channel, tW) without the skim (DAS 2026-12-17). For R_AK8 all
    classes are estimated as for W and T.
  - **Cost and requirement** per class k: with S, B_k the signal and class yields and ḡ_S, ḡ_k their observable means,
    a template normalisation error ε_k (the templates' B_k is (1 + ε_k) times the truth) moves the background-subtracted
    signal mean by exactly −ε_k (B_k/S)(ḡ_k − ḡ_S)/(1 − ε_k B_k/S), propagated through the response to ρ; the linear
    term defines the lever; the ε_k that gives half a standard deviation at 310 fb⁻¹; and the same for a shift of the
    class's observable mean by 1% of its spread.
  - **Control regions**, each with its purity for the class it constrains and the statistical precision of that
    class's normalisation and observable mean at 310 fb⁻¹:
    - *mass sidebands* of the W candidate (W: m_SD 40–65 and 105–140 GeV; T: 100–140, 220–260; R: m_jj 40–60,
      100–130): the other tt̄ jets and the uncontained W; their observable means interpolated into the window
      (linear in the mass);
    - *top-mass sidebands* (card B: m_thad outside 120–230 GeV);
    - *zero b tags* (W+jets, with the W candidate selection unchanged);
    - *non-isolated lepton* (QCD, question 8 (b)): the pilot's tt̄ NANO does not select it; the QCD pilot does (below).
  - **QCD multijet MC (decision 6)**, a pilot production first, then a production sized from it:
    - *samples*: one file of each RunIII2024Summer24 QCD sample with p̂_T ≥ 120 GeV: MuEnriched, EMEnriched and
      **bcToE** (7 each, DAS 2026-12-16). The 2024 EMEnriched GEN step has a `BCToEFilter` module next to the
      `EMEnrichingFilter` (`edmProvDump -a` of `QCD_Bin-PT-300to470_Fil-EMEnriched`, `S/provdump_QCD_EM300_all.txt`),
      and it acts as a veto: in 3000 events of one file of each 300–470 sample, events with a generator electron from a
      b or c hadron (E_T > 5 GeV, |η| < 3.05, the filter's cuts; `S/tools/bctoe_check.py` on `prunedGenParticles`):
      EMEnriched 0, bcToE 2817 (the check's positive control). The electron channel therefore takes EMEnriched + bcToE,
      the muon channel MuEnriched. The samples overlap across channels (258 of the same 3000 MuEnriched events have a
      b/c → e electron passing the filter's cuts), so each channel uses only its own samples and no event is counted
      twice within a channel. 21 datasets.
    - *config*: the pilot config plus two non-isolated channels, so that the pilot also sizes question 8 (c) (MC to
      validate the non-isolated-lepton estimate): WmunuNonIso (tight ID, PF relative isolation (ΔR 0.4) > 0.25, which
      fails the loose working point and so is not a veto muon; `HLT_Mu50`, `HLT_CascadeMu100`, `HLT_HighPtTkMu100`;
      p_T > 55 GeV) and WenuNonIso (MVA noIso WP90, `pfRelIso03` > 0.25; `HLT_Ele115_CaloIdVT_GsfTrkIdT`,
      `HLT_Photon200`; p_T > 120 GeV); the skim unchanged. These definitions are this card's choice, not a POG
      recommendation, and are stated as such. Config only (`NANO.md`: an event is written if it passes any channel at
      any level): two `objects` (`nonIsoMuons`: tight ID and not `PFIsoLoose`; `nonIsoElectrons`: MVA noIso WP90 and
      `pfRelIso03` > 0.25), two reco `channels` of type `leptonMET` with the vetoes of the isolated ones (the muon fails
      the veto's `PFIsoLoose` by construction; the electron veto ID uses its own isolation, so the one-file check counts
      non-isolated electrons removed by their own veto); not in `jets.cleaning.channels`, which requires a channel at both
      levels (the AK4 cleaning against the non-isolated lepton is done offline from its stored four-vector);
      validated by `test_analysisConfig` and the one-file check below. The tt̄ samples would need the same channels for
      the data-driven estimate (a later production, not asked now).
    - *normalisation*: σ × filter efficiency per sample from `GenXSecAnalyzer` on two MiniAOD files per sample (the
      CMS GEN recipe; `S/xsec/genxsec_cfg.py`, `S/xsec/summary*.txt`, 2026-12-16), final σ in pb, statistical error
      0.3–1%:
      | p̂_T (GeV) | 120–170 | 170–300 | 300–470 | 470–600 | 600–800 | 800–1000 | > 1000 |
      |---|---|---|---|---|---|---|---|
      | MuEnriched | 2.320e4 | 7.810e3 | 697.1 | 67.22 | 21.18 | 3.881 | 1.316 |
      | EMEnriched | 7.182e4 | 1.810e4 | 1117 | 82.78 | 21.68 | 3.400 | 1.014 |
      | bcToE | 1.390e4 | 4.425e3 | 378.0 | 35.28 | 10.82 | 2.005 | 0.662 |
      They are LO Pythia values (normalisation known to tens of per cent at best); the QCD normalisation is a free
      parameter in the analysis, so these values size the pilot and the production, not the result. They go into
      `analysis/xsec.yaml` only with the lead's approval (bvana-analysis skill).
    - *zero counts*: a category's QCD yield is estimated, when its direct count is zero or below 10 effective events,
      factorised: N(lepton + candidate) × P(b requirement | lepton + candidate) × P(window and χ² | lepton + candidate,
      b loosened to none); each factor from the largest sample that contains it; the factorisation is tested on W+jets,
      where the direct count exists (their difference is the method's uncertainty); a zero direct count also gives a
      95% CL upper limit with the effective number of events.
    - *sizing rule* for the production: the QCD yield of each category known to 30%, or bounded below 1% of the
      category at 95% CL, whichever is cheaper.
- *Prediction.*
  - The other jets of tt̄ remain the dominant lever in W (round 4: 15.7% of the candidates, normalisation needed to
    0.6%); the χ² top-mass requirement lowers their share to 5–8% [I] and the required precision to 2–3%.
  - The sideband interpolation predicts the in-window mean of P̂₂ of the other tt̄ jets to better than 1% of its spread
    [I: the jet mass and the energy flow of a QCD-like jet are correlated, but smoothly].
  - W+jets in the zero-b region: purity > 70% [I]; its normalisation known to 3–5% at 310 fb⁻¹ statistically.
  - QCD after the full selection with an isolated tight lepton and two b tags (R) or a b tag and the W window (W): below
    1% of the category [I, the usual ℓ+jets size]; without any MET or m_T requirement possibly a few per cent. The
    pilot's written fraction with the isolated channels about 0.25% (1 in 400 in PT-470to600 MuEnriched); with the
    non-isolated channels several times more [I].
- *Validation.*
  - **Background lever**: pseudo-data = half B of all simulated samples, templates from half A: the background-
    subtracted signal mean recovers the true signal mean of half B within its error. With one class in the pseudo-data
    scaled by 1 + a (a = 0.05 and 0.2; a template error ε = −a/(1 + a)), the recovered ρ moves by the exact expression
    above within its MC error; the linear lever's deviation from it is quoted. Planted defect: the background mean in
    place of ḡ_k − ḡ_S in the lever must fail.
  - **Sideband interpolation**: closure in MC on half B with the interpolation from half A, per category and
    observable; planted defect: signal events injected into the sidebands at the rate of a 10% mismodelled
    uncontained-W fraction must make the closure fail by the predicted amount.
  - **QCD pilot output**: known-answer check of one file before the rest (written fraction, channel flags, no events
    without a selected channel or a skim jet), and the bcToE veto test above.
- *Reuse.* `make_bkgreq` (its two functions move to `bvana/ttreco.py` when the second script needs them),
  `polar.responseMatrix`, `polar.debiasedInformation`; `make_fullsim.stitchSamples`.
- *Cost.* Local on the records. QCD pilot (production): 21 files, about 0.63M events. Known-answer run of the config
  (2026-12-17, `S/qcdtest/`, 5000 events of `QCD_Bin-PT-470to600_Fil-MuEnriched`, with constituents): 6.7% written, 318
  by WmunuNonIso and 12 by the isolated channels (0.24%, as the 1 in 400 measured before); 28 ms CPU per event; 13.6 kB
  per written event with constituents. Without constituents (the manifest; the pilot sizes yields) about 20 ms per
  event and 2.4 kB per written event [I: from the tt̄ measurement]: about 3.5 CPU-h and 0.1 GB in the group area.
## D. Bins in m(tt̄), p(W), |y(W)| and topology
- *Definition.* Truth bins at level (i) (the hadronic W, the tt̄ system), reconstructed with card B, **including
  underflow and overflow truth bins** (true p_T(W) below the lowest edge, above the highest, |y| > 2.4, and true
  topology ≠ reconstructed category), so that migrations into the region are counted; the in-migration from below 180
  GeV is taken from the pilot (t1P0's generation cut cannot give it). Per variable and category: purity, stability, and
  the **migration bias** β_i: the truth-set extraction on the events of reco bin i, with the response of true bin i,
  minus ρ_prod of true bin i (the direct quantity; it includes migrants whose decay angles drove their migration, e.g. a
  lost soft quark jet in R). Its model, β_i^f = Σ_j f_ij (ρ_j − ρ_i) with f_ij the fraction of reco bin i from true bin
  j, is computed next to it; their difference measures the angle-driven migration. σ(ρ₀₀) per bin at 310 fb⁻¹.
  Starting edges: WP3 E's; edges move (merge or shift) until every bin has purity and stability ≥ 0.5, |β_i| ≤ 0.3
  σ_stat(310 fb⁻¹), and σ(ρ₀₀) ≤ 0.03 at 310 fb⁻¹ (choices of this card, reported with the alternatives they exclude).
  The topology is a bin dimension: the migration between true topology and reconstructed category (card B) is
  reported the same way.
- *Prediction.* p_T(W) and |y| bins of WP3 E survive (purity > 0.8 for 100 GeV wide p_T bins of AK8 jets, > 0.9 in
  |y|) [I]; m(tt̄) needs bins at least twice its resolution: purity 0.5–0.7 with WP3 E's edges, the < 400 GeV bin
  merged with the next in R [I]. β_i small where ρ varies slowly across bins (|y|), largest in R's p_T bins where
  ρ₀₀ and ε change fastest; β_i − β_i^f largest in R [I].
- *Validation.* **Planted bin dependence**: half B reweighted in its true decay angles so that ρ₀₀ rises linearly with
  true m(tt̄) (and, separately, p_T(W)) by 0.1 across the range; β_i of half B must equal half A's prediction from
  f_ij and the planted true-bin ρ_j where the migration does not depend on the angles (boosted p_T, |y|), and differ
  by the measured β − β^f elsewhere. Planted defect: f from the transposed matrix fails. Input check: overlapping edges
  refused.
- *Reuse.* Card B's migration function, the truth-set extraction (card A), WP3 E's `binningCheck.py` logic where it
  applies.
- *Cost.* Local, minutes.

## Records
- **Pilot records** (`analysis/studies/vpol/wp4Records.py`, thin; logic in `bvana/ttreco.py` and the existing
  `ttRecoRecords` row builders): every written event that passes `Selection_Wmunu` or `Selection_Wenu` (no AK8
  requirement), one condor job per sample (`submit_ttreco.py --script wp4Records.py`; 207 NANO files in 25 samples),
  coffea container, reading over xrootd. Per event: run, lumi,
  event; weights and their variations (pileup up/down, muon SF, `PSWeight`, `LHEScaleWeight`), lepton, `SelectionMET`,
  the ten leading AK4 jets (p4, UParT score, hadron flavour, ΔR to the four quarks of level ii), the two leading AK8 jets
  (p4, m_SD, τ's, taggers), the E1C estimators and three-subjet rows of the leading AK8 jet (as round 4), level-(ii)
  truth (tops, W, b, `GenHadV`), `LHEPart`, gen m(tt̄), and the generator AK8 jets above 150 GeV. Known answer before
  any condor job: run locally on one TTtoLNu2Q file; with the round-4 definitions the rows reproduce `ttRecoRecords.py`
  on the same file column by column for the shared columns. Pilot job inspected (row count against the NANO's selected
  events, column ranges, CPU, size) before the rest.
  Known answer (2026-12-17, TTtoLNu2Q `nano_0`, coffea container, `S/records_test/`): 24 337 rows = the events passing
  `Selection_Wmunu` or `Selection_Wenu`; the 224 round-4 columns identical to `ttRecoRecords.py` on its 15 777 events;
  the AK4 jets above 30 GeV and their UParT scores identical to round 4's; 12 s per file, 1.0 GB RSS, 1.47 kB per row
  (36 MB per tt̄ file). The LHE pass of job 0 joins every one of the file's 44 272 events, its W bosons equal the
  records' `LHEPart` to 1.2e-4 (NANO float precision), genWeight identical; a one-row offset gives residuals up to 9563.
  Pilot job (TTtoLNu2Q, 24 files): 579 192 rows, its `nano_0` identical to the local run, 8.7 CPU-min, 955 MB. Outputs:
  `S/records/20261202_vpolttsemi-pilot2/TTtoLNu2Q/`, the other samples in `S/records_rest/<tag>/<sample>.tar`
  (W+jets 600 in `S/records_rest2/`, 200 and 400 in `S/records_rest3/`). The DY and W+jets files went over 2–8 GB when read whole; the reader now
  processes 20 000 entries at a time (output identical on `nano_0`). All 20 samples, 207 files: 8 317 115 rows, every file's rows equal
  its NANO's selected events, events unique (`S/tools/records_counts.py`).
- **LHE pass** (the denominators): an FWLite script (`analysis/studies/vpol/wp4Lhe.py`, CMSSW_15_0_22 from cvmfs on the
  worker: FWLite and `LHEEventProduct` are in the release, no project code) reads only `LHEEventProduct` of every
  event of the pilot's MiniAOD files of TTtoLNu2Q (216) and the m(tt̄) slice (19): run, lumi, event, genWeight and
  every outgoing and intermediate LHE particle (pdgId, status, mother, four-vector in float32), 166 B per event; the
  level-(i) quantities of the cards (bins, both W's angles in both frames, lepton flavour, τ flag) are computed from
  them when read (`lheTruth.fromLhePass`). Done 2026-12-17 (`/store/group/lpcpfnano/srothman/boostedV/20261217_wp4lhepass/`,
  pilot job 0 inspected first: identical to a local run of its 9 files): TTtoLNu2Q 9 505 089 events in 24 jobs, the
  m(tt̄) slice 497 114 in 19; every job's count equals the genEventCount of the matching pilot NANO file and the
  (lumi, event) keys are unique per sample (`S/tools/lhe_counts.py`). `fromLhePass` checked against `nano_0`'s records
  (code review 2026-12-17, `scratch_claude/wp4review/check_fromLhePass.py`): W and fermions equal `LHEPart` to 1.2e-4,
  hadronic-W charge equals GenHadV's in every row, tops equal the first-copy GenPart tops to 7e-4. FWLite in CMSSW_15_0_22 segfaults when one
  Events object or one Handle is reused across files; the reader opens one per file. Joined to the pilot
  records on (run, lumi, event); the joined fraction per sample must equal the NANO's written count exactly. Known
  answer before condor: on 5000 events of one file, the joined events' LHE quantities equal those from the NANO's
  `LHEPart` (W, decay products) to float precision; planted: a one-row offset in the join fails.
- **Unskimmed NANO for R** (Decision 2): the pilot config without `jetSkim` and without constituents, TTtoLNu2Q files
  not used by the pilot; then the same records producer and the LHE pass over the same files.
- Storage: pilot records and the LHE pass measured on their first job; below 5 GB in all to `S/records/`, otherwise
  the group area `/store/group/lpcpfnano/srothman/boostedV/wp4/` (new names, `eosquota -g lpcpfnano` first).

## Measurements made for the sizing (2026-12-16)
All local, on `/store/mc/RunIII2024Summer24MiniAODv6/TTtoLNu2Q_TuneCP5_13p6TeV_powheg-pythia8/MINIAODSIM/150X_mcRun3_2024_realistic_v2-v2/2540000/528f9021-b93e-46e6-8e85-00aeabe915f3.root`
(44 220 events; not one of the pilot's files), CMSSW_15_0_22, the LPC login node (outputs in `S/cputest/`):
- **Unskimmed NANO** (`S/cputest/noskim.yaml` = the pilot config without `jetSkim`; `writeConstituents=0`): 800 events
  35.1 s CPU, 4000 events 100.6 s CPU (user + system), so **20.5 ms per event** after start-up (journal 2026-12-02: 6.5
  ms with the skim); max RSS 2.0 GB; 44.7% of the events written; **2.4 kB per written event** (1.07 kB per input
  event).
- **A generator-only cmsRun** (`levels: [gen]`, no skim): 800 events 31.2 s, 4000 events 96.3 s: the same 20 ms per
  event, so a no-skim generator-tables pass through our workflow over the pilot's 9.5M events would cost about 53
  CPU-h. Not proposed.
- **FWLite reading only `LHEEventProduct`**: 5000 events in 2.7 s CPU, 5.9 s wall over xrootd (0.5 ms per event; the
  first 500 events 1.9 s CPU with the start-up). The MiniAOD's LHE holds the tops (IDUP 6, −6), unlike the NANO's
  `LHEPart`. For the 235 files (about 10M events): about 1.5 CPU-h plus start-up; output about 20 float32 per event
  plus four-vectors, 0.4–1.5 GB (measured on the first job).
- **The resolved category in the unskimmed test output** (4000 events; lepton, at least four AK4 jets with p_T > 30
  GeV, |η| < 2.5, TightLeptonVeto, ΔR > 0.4 from the lepton, at least two UParT medium tags; no W pair or χ² yet):
  25.6% of the generated events pass the lepton selection; R is **6.35%** of the generated events, R1b 11.0%; 75% of R
  (4.8% of the events) has no reco AK8 jet above 200 GeV. By the post-shower p_T(W_had) (`GenHadV`): 3.5% of the
  events in 0–100 GeV, 2.4% in 100–200, 0.35% in 200–300, 0.10% in 300–450.
- **Sizing of the unskimmed NANO from the precision needed per bin.** The quantity R needs at detector level is its
  efficiency map's shifts Δ_a (the model dependence comes from the generator-level t1r samples). σ(Δ_a) ≈ 1/√N_sel
  [I: no importance weights; 0.9/√N_sel for 3c² − 1 on a uniform density], with N_sel the selected R events of the bin after the W pair
  window (about 60% of R [I]):
  | MiniAOD files | events | CPU | storage | σ(Δ_a), 0–100 / 100–200 / 200–300 GeV |
  |---|---|---|---|---|
  | 2 (approved) | 88k | 0.5 CPU-h | 0.10 GB | 0.023 / 0.028 / 0.07 (inclusive R: 0.017) |
  | 6 | 265k | 1.5 CPU-h | 0.28 GB | 0.013 / 0.016 / 0.04 |
  | 20 | 0.88M | 5 CPU-h | 0.94 GB | 0.007 / 0.009 / 0.023 |
  The fractions come from 4000 events (the 200–300 GeV one from 14 events, ±27%). The LHE pass over the same files
  adds 0.5 ms per event.
- **QCD cross sections and the bcToE veto**: card C.

## Budget
| Item | Batch | Storage |
|---|---|---|
| Pilot records (25 jobs, 207 files) | about 1 core-h [measured: 12 s per file locally] | about 3–5 GB [36 MB per tt̄ file; backgrounds fewer rows] |
| LHE pass over the pilot's 235 MiniAOD files | done 2026-12-17: 43 jobs, about 3 core-h (pilot job 5 min wall) | 1.66 GB, group area `20261217_wp4lhepass/` |
| Truth-set extractions and precisions (A, B, C) | about 3 core-h | < 0.1 GB |
| Generator-level model dependence (A, B) | about 3 core-h | < 0.1 GB |
| Total analysis condor | ≤ 18 core-h of the 20 | — |
| QCD multijet pilot (production; after the design check) | about 3.5 CPU-h (21 files) | about 0.1 GB, group area |
| Unskimmed TTtoLNu2Q NANO for R (production) | approved: 2 files, 0.5 CPU-h; see Decision 2 | 0.10 GB, group area |

## Decisions for the user
Lead's answers of 2026-12-17 are recorded under each item.
1. **QCD multijet pilot** (decision 6, question 8): approved by the lead (within decision 6) once card C has no open
   major item. Now 21 files (MuEnriched, EMEnriched and bcToE, p̂_T ≥ 120 GeV) with the non-isolated channels, no constituents: about
   3.5 CPU-h, 0.1 GB in the group area; then the production sized by the rule of card C, asked again. The QCD cross
   sections go into `analysis/xsec.yaml` once the design check resolves item 9 (lead, 2026-12-17; the commit cites the
   `GenXSecAnalyzer` runs).
2. **Unskimmed tt̄ for the resolved category** (the user approved 2 MiniAOD files): 2 files are 88k events (the
   first proposal's 0.9M was wrong), 0.5 CPU-h, 0.10 GB, enough for R's inclusive Δ_a to ±0.017 and its p_T bins
   below 200 GeV to ±0.025, not for 200–300 GeV. 6 files (1.5 CPU-h, 0.28 GB) give ±0.015 below 200 GeV; 20 files
   (5 CPU-h, 0.94 GB) ±0.01 below 200 GeV and ±0.025 in 200–300 GeV. Recommendation: 6 files, unless the user wants R
   measured above 200 GeV at detector level. **With the user** (lead, 2026-12-17); until they answer, only the 2
   approved files, which run first in any case (the known-answer check and the pilot job).
3. **The LHE pass** (about 2 core-h, 0.4–1.5 GB): **approved** by the lead within the 20 core-h analysis budget, after
   the design check has no open blocking or major item, with a one-job pilot inspected first; outputs in the group area
   (new names) or in scratch if below 1.5 GB.
4. **Electron SF version** for the offline weights (`OPEN_QUESTIONS.md` Analysis decisions 6): with the user.
5. No full-simulation scale-out is assumed (question 4).
