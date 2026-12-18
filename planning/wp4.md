# WP4: selection, topologies, top reconstruction and backgrounds (method cards)

Sub-agent wp4, 2026-12-16 (user: "Can we also start WP4 in parallel?", `Vpol_tt_semi_QUESTIONS.md` 2026-12-16). Plan:
`planning/Vpol_tt_semi_plan.md` WP4 (and WP5, which takes its outputs). Status: **cards A, B, D run on the pilot and reviewed
(design check `reviews/20261216-wp4-design.md`, results review `reviews/20261217-wp4-results.md`); card C and the R
maps without the AK8 requirement not started (inputs: the 2026-12-17 productions).** Outputs: `S =
/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4/`; result files with `anResults.writeResult` (meta: script, samples,
selection version, code version).

## Contents
- [Inputs and what they allow](#inputs-and-what-they-allow)
- [Conventions shared by every card](#conventions-shared-by-every-card)
- [A. Categories and selection](#a-categories-and-selection)
- [B. Reconstruction of both tops](#b-reconstruction-of-both-tops)
- [C. Backgrounds and control regions](#c-backgrounds-and-control-regions)
- [D. Bins in m(tt̄), p(W), |y(W)| and topology](#d-bins-in-mtt-pw-yw-and-topology)
- [E. Round 2: the 2026-12-17 productions and the open surprises](#e-round-2-the-2026-12-17-productions-and-the-open-surprises)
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
  (MUO questions in `OPEN_QUESTIONS.md`). Requirements on these quantities are measured, and their sensitivity is propagated as a derivative:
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
      non-rejection alone does not mean "factorises". The size that matters is fixed before the run: the planted
      interaction whose neglect moves bin b's witness by 0.01, half of the plan's example (a 10% mis-scaling of the
      hadronic rank-2 correlations moves it by −0.02; plan WP2, *beyond truth level*). **Revision 2026-12-17** (results
      review `reviews/20261217-wp4-results.md` items 1–2, design check `reviews/20261217-wp4-plant-design.md`; the
      c_h c_ℓ plant of the first version is nearly orthogonal to the witness, whose hadronic side has no rank-1 terms,
      and needed κ_b up to 7; the bootstrap from the fitted product was anti-conservative at the pilot's occupancy).
      **Calibration**: conditional on the margins of the selected table (`ttreco.conditionalProductTest`): given the
      row and column sums, the null distribution of K is ∝ Π C(N, K)(1 − a_i b_j)^−K, free of the fitted parameters
      except the last factor, evaluated at the Poisson margin fit (exact in the Poisson limit); sampled by a Markov
      chain (event column exchanges and 2 × 2 heat-bath rectangles, both keeping the margins), 200 samples; p below
      1/201 from the scaled χ² matched to them. The bootstrap from the fitted product (one or two levels) is not
      calibrated there (toy 30 × 30, one event per cell: 42% and 28% of p < 0.05). **Plant**: per bin, frame and lepton
      charge, c_b is the witness (`ttspin.witness`, hadronic rank-1 terms dropped) of the bin's truth Θ (all events of
      the bin); ω̄ its single-event estimator Σ_ab c_ab f_a(Ω_h) f_b(Ω_ℓ) averaged per cell (the products of the per-W
      cell means of the dual functions, all events of the bin, unweighted: the inclusive sample's genWeights are ±1
      times a constant). The plant (`ttreco.witnessPlant`) is ε → ε (1 + κ h), h the residual of (1 − P) ω̄ from the
      additive model u_i + v_j in the Fisher metric N P / (1 − P) of the product fit P, so that the refitted product
      absorbs none of it; κ is fixed by the shift of the mean of ω̄ over the selected events (expected N P per cell),
      computed after refitting the product to the planted expectation (`ttreco.selectedShift`) and required to be 0.01.
      To first order this h has the smallest noncentrality of all cell-resolved interactions that move that mean by
      0.01 (the test's power at it is the least of theirs; first order only: the (1 − P) factor matters at high ε,
      at ε up to 0.78 dropping it makes the plant 8% more detectable, unit test `test_fisher_factor_at_high_efficiency`);
      interactions inside a cell are invisible to the test, and
      the fraction of the events' Var(ω) within the 240 × 240 cells is quoted. Checks per test, each with its planted
      defect: the shift after the refit equals 0.01 (the unprojected plant must give less); the plant's additive part
      alone moves the refitted mean by ≈ 0; the noncentralities of c_h c_ℓ, c_h² c_ℓ, c_h c_ℓ² scaled to the same shift
      exceed the plant's (a plant along a wrong direction fails: unit test `WitnessPlant`); the conditional test's size
      at the occupancy of three of the sparsest tests (truth = the table's fitted product, 100 replicas each; planted
      defect: the bootstrap from each replica's own fit). Where the bin's truth Θ is not detected (λ > −tol of
      `ttspin.witness`, every lab-frame bin) there is no witness: the product route is not applicable and no power is
      quoted, but the test still enters the set-level rule. **Power** at κ: predicted from the plant's noncentrality
      (the scaled-χ² null shifted by it), and measured as the rejection rate at α over toys drawn from the planted
      model, each tested with its own conditional null (10 toys, 50 samples each; testing them against the observed
      table's null is wrong at 240 × 240, where the null moves with the margins: toys' p 0.47–0.93 with their own null,
      1.0 against the observed one); the 10 × 10 table's 40 toys use the observed null (checked on 3). WP5 takes the
      product route in a bin only when the set of tests is consistent with factorisation (the rule above, both tables),
      neither of the bin's tables rejects, and the 240 × 240 power is at least 80%. Counts of the inclusive TTtoLNu2Q
      sample only (the stitched sample over-represents m(tt̄) 700–1000 GeV in unweighted counts). **1/ε weights are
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
  - Regression (a code test, not a result): with the round-4 definitions, the new records reproduce
    `recocat_table.tex` (yields, purities, simulated counts of T, W and R_AK8; made on the same pilot,
    `vpolgen/reco/20261202_vpolttsemi-pilot2`) exactly.
  - Implementation state (2026-12-17, after code review `reviews/20261217-wp4-code.md`): T and W take their b tags
    from the `ak4_*` jets with the lepton cleaning (ΔR > 0.4), as R; T and W also get a χ² assignment
    (`assignT`, `assignW`: b candidates the tagged clean jets beyond ΔR 0.8 of the AK8 jet, plus the best untagged one
    when only one is tagged). Done and tested (`tests/test_ttreco.py`, each test seen to fail on its planted defect):
    card A's moment table, card B's top-frame known answer (an independent 4 × 4 boost implementation), R1b's rule
    (two-tag events unchanged), the log-link γ summary (`ttreco.logLinkFit`, planted γ_cc = 0.1 recovered), the
    reconstruction on partons (`recoQuantities`). The regression is in the results below.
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
  - **Factorisation with genuinely polarized samples** (generator level): **no round-5 input yet** (user rule
    2026-12-17: round-5 work uses round-5 MC only; the round-4 `{0}`, `{T}` and decay-chain samples planned here are
    excluded). The test needs a polarized sample and an SM sample of the same generator and shower in round-5 MC
    (e.g. tier-1 samples generated with a polarized hadronic W); until one exists this validation is not run. Design
    when it is: both through the generator-level selection, maps in 20 GeV p_T slices (the edge moves from 0.654 to
    0.823 across 200–300 GeV), each sample's own true angles; the polarization changes p(x | Ω) (the matrix element,
    not a weight), so a mismatch measures non-factorisation. Planted defect: the p_T-inclusive 200–450 GeV map must
    fail. Power: σ of each compared moment about 0.01 per 10⁴ selected events.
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
- *Results* (2026-12-17, pilot, e/μ signal at the LHE, truth level (i), TTtoLNu2Q stitched with the m(tt̄) slice;
  `analysis/studies/vpol/wp4Results.py`, results `result_wp4_{regression,yields,cardA_v2,diagnostics,product_v2}`
  (`cardA_v2`: Δ_a from the library's `ttreco.momentShift`, identical to `cardA` in all 870 arrays); maps
  `plots/wp4/effmaps_{lab,top}`). Muon SFs and pileup weights applied; electron ID and b-tag SFs not yet (yields only).
  - **Inputs and gaps.** Every result here comes from the pilot NANO (`20261202_vpolttsemi-pilot2`, the m(tt̄)
    slice `20261204_vpolttsemi-pilot3`: CMS-official MiniAOD, NANO written with boostedV code 1985bdd) and the LHE pass
    of the same MiniAOD files. Not built or not done: the boosted hadronic reco angles of T and W (the records hold no
    subjet four-vectors; T's W rapidity is the AK8 jet's), β_i, the topology migration, the `PSWeight` model dependence
    Δρ_c, card B's H1 − P0 and criterion (b), card C, the resolved maps without the AK8 requirement (the unskimmed NANO
    `20261217_vpolttsemi-wp4noskim`), electron ID and b-tag SFs in the yields.
  - **Regression** (a code test, not a result: it reproduces an earlier number made from the same pilot records; its
    input `make_reco_categories.py` was deleted in b139cae, so the subcommand needs the b139cae^ copy on the path):
    round-4 `assign` on the `r4_` columns of the new records reproduces `recocat_table.tex` exactly
    (T 20 237, 76%, 4551 simulated; W 369 080, 57%, 61 227; R 433 480, 43%, 51 870).
  - **Yields per 100 fb⁻¹ and purity** (signal = e/μ with card B's correct candidate; in brackets with τ events'
    correct candidates, round 4's convention): T 25 784, 65.0% [70.9%]; W 358 223, 53.3% [57.6%]; R_AK8 236 153, 49.9%
    [53.5%]; R1b_AK8 365 082, 46.1% [49.6%]. Other e/μ tt̄ 19–33%, dileptonic 2–5%, tW 3–9%, W+jets 1.0–4.6% (W 4.6%). T differs
    from round 4 by design (no GloParT top tag, card B's signal definition).
  - **l = 3, 4 moments of the truth angles** (60 bin × W × frame cells): χ² p-values uniform (KS p = 0.27; smallest
    0.003, 0.19 after 60 trials). Planted fold: χ² ≥ 12 348 in every cell (fails as required).
  - **Selection shifts Δ_a** (jackknife over 20 event groups; per lepton charge and summed). W, lab, hadronic:
    Δ(3c² − 1) = −0.379 ± 0.003 (200–300 GeV), −0.270 ± 0.005 (300–450); the containment alone on the same events
    (true W direction) gives −0.360 and −0.197. The difference, −0.020 and −0.073, is the effect of **all** the W
    category's requirements other than containment on contained events (97% of the W category is contained): the m_SD
    window, reco p_T > 200 GeV against the true bin, the leading-AK8 choice and ΔR(AK8, ℓ), the b tags, the lepton; it
    is not the window's effect, and the card's window prediction (−0.04 to −0.10) is not compared with it. The toy
    table (unpolarised, y = 0) is not the comparison for the bin: the W's polarisation weights the edge.
    Δ(s² cos 2φ*) < 0 as predicted: W −0.023 ± 0.002 (200–300), −0.005 ± 0.006 (300–450, not significant); R_AK8
    −0.084; T −0.008 ± 0.012. Top frame, hadronic: Δ(s² cos 2φ*) −0.04 (W), −0.19 (T). Per charge the hadronic Δ(c)
    is ∓0.07 (W⁺/W⁻): an even ε on the polarised (odd) density, which cancels in the charge sum. At 200–300 GeV the
    containment alone reproduces it (ℓ⁻ −0.069 ± 0.004 against −0.066 ± 0.001; ℓ⁺ +0.068 against +0.068); **at 300–450
    GeV it does not**: −0.052 ± 0.006 against −0.040 ± 0.002 (ℓ⁻), +0.053 ± 0.006 against +0.042 ± 0.002 (ℓ⁺), 2σ each
    and the same sign, about 2.8σ together (an upper bound on σ: the contained events include the W category's).
    An open surprise with the azimuth below: the non-containment requirements change the odd structure.
  - **Leptonic side**: Δ(c) = ±0.20 per charge (prediction ≠ 0, met); ε against the charged lepton's lab cos θ
    (40 bins, 200–300 GeV, `result_wp4_diagnostics` `leptonicEdge`) rises from 0.01 at cos θ = −1 to about 1.4 at +1
    (relative to the mean), half height at −0.68 / −0.66 (W, ℓ⁻ / ℓ⁺) and −0.70 / −0.71 (R_AK8), against the
    prediction −0.81 (μ), −0.74 (e) at 200 GeV. Δ(3c² − 1) = −0.125 to −0.229 over every category and bin (T
    300–450 −0.141, T |y| 1.6–2.4 −0.125): **the prediction |Δ| < 0.1 was wrong**. The edge alone at −0.81 gives −0.154
    (remove [−1, −0.81] from a uniform density): it accounts for the smaller values, the plateau rising from about 1.0
    at cos θ = −0.45 to 1.4 at +1 for the rest.
  - **Edge** (W, 20 GeV p_T × 5 |y| slices, 200–300 GeV): the half height lies in the widened band (±0.03) in 24 of 25
    slices (the exception, 260–280 GeV, |y| 2–2.4, has 233 selected events). The check discriminates only where a
    planted defect fails: the planted leptonic angles land in the band in 21 of 25 (in the |y| < 0.5 slices at 240–300
    GeV too), and the planted p_T mismatch (each slice against the band of the slice 60 GeV higher) fails only at
    200–220 GeV, |y| < 1, and 220–240 GeV, |y| < 0.5. **The edge is validated in those three slices only** (half
    heights 0.549, 0.558, 0.616 inside their bands [0.54, 0.70], [0.41, 0.79], [0.60, 0.74]); elsewhere the band, up to
    0.55 wide forward, does not test it.
  - **Azimuth** (W, 200–450 GeV, the 80 cells of the dipole study, hard-process lab angles; `result_wp4_cardA_v2`,
    parts in `result_wp4_diagnostics` `azimuth`): a₁ = +0.161 ± 0.006, a₂ = −0.046 ± 0.006, against the
    generator-level P0 +0.141 ± 0.001 and −0.045 ± 0.001: a₂ agrees, **a₁ is 3.4σ higher: an open surprise**. Its
    parts: the containment alone +0.017 ± 0.000, the W category's contained events +0.177, its correct candidates
    +0.182, its wrong ones −0.142 ± 0.023. So the excess comes from the requirements other than containment, as the
    300–450 GeV Δ(c) above, and none of them is identified. Test (before WP5 uses the azimuthal structure of the maps):
    the W category's requirements removed one at a time on the same events (needs the category code with each
    requirement switchable), and the generator-level selection of the dipole study applied to the pilot's truth. The
    planted x axis away from the beam (φ → φ + π) flips a₁ (−0.161) by construction of the fit and checks nothing
    about the map.
  - **Log-link γ** (summary only): per lepton charge the γ_cc of the W maps are compatible with 0 (inclusive sample,
    `prep.json` of the product tests below: 200–300 GeV lab −0.014 ± 0.042 and −0.019 ± 0.042); the charge sum mixes
    two products whose odd marginals flip sign (W 200–300 GeV, ℓ⁻: ε(c_ℓ > 0.5) = 0.170 against ε(c_ℓ < −0.5) =
    0.052, c_ℓ the fermion's lab cos θ; ℓ⁺ 0.051 and 0.169; `leptonicEdge`). The product test is therefore run per
    lepton charge (the charge is measured); maximal per-charge γ pulls over the 64 terms are 1.9–3.9.
  - **Product test** (`result_wp4_product_v2`; 7 bins × 2 frames × 2 lepton charges = 28 tests, α = 0.01/28;
    inclusive TTtoLNu2Q counts; conditional calibration and witness plant of the revision above; condor `wp4b_prod4`,
    40 jobs, 1.4 core-h; supersedes `result_wp4_product`, whose bootstrap p-values were not calibrated):
    - **Size** at the occupancy of three of the sparsest tests (truth = the table's fitted product, 100 replicas each;
      240 × 240): fraction p < 0.05 0.03, 0.08, 0.05 and KS p 0.45, 0.40, 0.39 (R_AK8 300–450, T, W 200–300, top frame,
      ℓ⁻). Planted defect, the bootstrap from each replica's own fit (12 replicas each): 1.00, 0.92 and 0.17 below 0.05.
    - **Set**: no test rejects (smallest p 0.010, W 200–450 top frame ℓ⁻; 10 × 10: 0.015, R_AK8 100–200 ℓ⁺); the set
      is consistent with factorisation: 240 × 240 KS p 0.53 (5 of 28 below 0.05), 10 × 10 KS p 0.14 (2 of 28). The
      first version's non-uniform set (KS 3 × 10⁻¹⁶) was the bootstrap's anti-conservatism.
    - **Plant**: in the lab frame no bin's truth Θ is detected (λ > −tol), so the route is not applicable there. Top
      frame (14 tests): κ 0.003–0.018, max|δ| 0.02–0.17, the selected-event witness shift after the refit 0.0100 in
      every test (unprojected: 0.0056–0.0098; the additive part alone ≤ 2 × 10⁻⁵); noncentrality λ = 0.02–3.2,
      the alternatives c_h c_ℓ, c_h² c_ℓ, c_h c_ℓ² at the same shift at least 6 times larger in every test (the plant is
      the least detectable of them to first order, as designed). Fraction of the events' Var(ω) within the 240 × 240 cells:
      0.04–0.15 (invisible to the test).
    - **Power at the plant: 0 in all 14** (10 toys each with their own conditional null; smallest toy p 0.005 against
      α = 3.6 × 10⁻⁴; predicted 4 × 10⁻⁴): λ ≤ 3.2 against a null deviance σ of 36–200 over 57 600 cells.
      **Route per the rule: no product route in any
      bin** (14 underpowered, 14 not applicable). The 10 × 10 projection's own plant (coarse cells) needs κ 0.03–10.7;
      in 5 of 14 tests it is not realisable (max|δ| > 1), and of the 9 realisable it is detected (power 1.0) only in
      W 200–450 ℓ⁺; it is not the least detectable interaction, so it does not qualify a bin. Consequence for WP5:
      the factorisation of the maps cannot be established from the pilot by this test; WP5 must either carry a
      non-factorisation systematic sized from the generator-level comparison (no round-5 polarized sample yet) or
      use maps binned in both W's angles.
  - **Statistics per bin and charge** (selected e/μ signal per charge; σ of Δ(3c² − 1), hadronic, lab, ℓ⁻ / ℓ⁺):
    W 200–300 21k, 0.004 / 0.004; W 300–450 5.7k, 0.007 / 0.006; W |y| 1.6–2.4 3.2k, 0.008 / 0.010; R_AK8 0–100
    9.4k, 0.007 / 0.006; R_AK8 100–200 11.4k, 0.007 / 0.006; R_AK8 200–300 5.7k, 0.010 / 0.012; R_AK8 300–450 0.9k,
    0.022 / 0.030; T 200–300 1.2k, 0.014 / 0.021; T 300–450 1.2k, 0.018 / 0.012; T |y| 1.6–2.4 0.2k, 0.050 / 0.078.
    **Statistics-limited** on the pilot: every T bin (≤ 2.4k per charge; maps noisy), R_AK8 300–450, and the forward
    |y| slices of T and R_AK8; W below 300 GeV and R_AK8 below 300 GeV are not (σ(Δ) ≤ 0.01). For the product test
    every bin is statistics-limited: λ grows linearly with the count, so power 0.8 at α = 3.6 × 10⁻⁴ needs
    at least (z_α + z_0.2) σ_null / λ = 240–8400 times the pilot's selected events for the 240 × 240 test (a lower
    bound: σ_null is held fixed, but it grows with the cells' occupancy, 36–41 at 0.7k selected events, 172–198 at
    17–22k), and z²/λ = 6–850 times for a one-degree-of-freedom test along the witness direction [I: that test is not
    built; it is the natural replacement, since the omnibus deviance spreads λ over 57 600 cells].
- *Cost.* The records and the LHE pass (Records); maps and moments local in minutes per category; truth-set
  extractions and precisions on condor, about 2 core-h; generator-level model dependence about 2 core-h. Product
  tests (28) with the conditional calibration, the plant's power toys and three size checks: 1.4 core-h measured
  (`wp4b_prod4`, 40 jobs).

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
    direction in its top's rest frame, reached by the direct boost lab → top in reco and truth alike: it differs from
    lab → tt̄ → top by a Wigner rotation, second order on the residual angle; the decay angles themselves use
    `ttspin.frameTriads` with lab → tt̄ → top → W), the decay angles of the leptonic W in the lab and top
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
- *Results* (2026-12-17, pilot, e/μ signal, truth level (i); `wp4Results.py cardB`, `result_wp4_cardB`; W widths
  σ_lep 20.11, σ_had 17.88 GeV from half A's correct W events, `result_wp4_widths`). Against the prediction:
  | | T | W | R_AK8 | prediction |
  |---|---|---|---|---|
  | complex ν roots | 30.5% | 32.3% | 33.6% | 25–35% |
  | chosen root closer to the true p_z | 70.9% | 67.3% | 70.5% | 60–70% (the smaller-\|p_z\| root: 65–66%) |
  | b_lep right | 85.0% | 69.9% | 84.8% | T 85–95, W 80–90, R 50–65% |
  | both b right | | 45.1% | 78.4% | |
  | full assignment right | | | 54.5% | 40–55% |
  | m(tt̄) core σ (bias) | 8.0% (+2.1%) | 11.6% (+6.1%) | 10.3% (+1.4%) | 8–12% boosted, 10–15% R |
  | p_T(W_had) core σ (bias) | 8.2% (−4.2%) | 9.5% (+5.8%) | 14.0% (+1.3%) | 5–8% AK8, 10–15% dijets |
  | y(W_had) core σ | 0.17 | 0.038 | 0.053 | < 0.05 |
  | leptonic cos θ* correlation, lab / top | 0.83 / 0.67 | 0.74 / 0.63 | 0.74 / 0.66 | 0.88 / 0.65–0.85 |
  | median angle of the hadronic / leptonic z axis | – / 0.24 | 0.31 / 0.34 | 0.13 / 0.27 rad | 0.1–0.3 rad |
  Surprises and what they are:
  - **W's b_lep 69.9%** (prediction 80–90%): the true b_lep jet is a tagged candidate (clean, beyond ΔR 0.8 of the AK8
    jet) in only 80.5% of the W events; given that, the χ² picks it in 80.4%; both b right given both tagged 85.5%.
    The prediction assumed the true b among the candidates.
  - **Leptonic lab correlation 0.74–0.83** (prediction 0.88): the ceiling is the level (ii)–(i) difference. The
    production's own W-mass neutrino gives 0.84 / 0.77 / 0.76 (T / W / R_AK8), the generator-level (ii) angle against
    the LHE one only 0.91 / 0.86 / 0.85, and the production's angle against level (ii) 0.89 / 0.86 / 0.85, which is
    round 4's 0.88. The prediction compared with level (ii).
  - **Other misses** (not explained yet): W's p_T(W_had) core σ 9.5% (prediction 5–8% for AK8); W's leptonic
    top-frame correlation 0.63 (prediction 0.65–0.85; it passes card A's usability criterion ≥ 0.6, as T's 0.67 and
    R_AK8's 0.66); W's m(tt̄) bias +6.1% (the +5.8% p_T(W) offset below feeds it); the hadronic top-frame z axis,
    predicted larger in R than in the boosted categories, is smaller (R_AK8 0.13 rad, W 0.31, above the predicted
    0.1–0.3), and T's is not measured (T has no W pair).
  - **p_T(W) bias of the W category** (+5.8%; correct candidates by true p_T, `result_wp4_diagnostics` `ptBias`:
    +15.2% at 100–200, +6.7% at 200–230, +3.9% and +3.3% at 230–260 and 260–300, +2.9% at 300–450, +2.5% above):
    near 200 GeV the reco threshold keeps the upward fluctuations. Above it the offset of the AK8 jet over the LHE W
    splits in two (`ptOffsetSplit`, TTtoLNu2Q, generator AK8 jet within ΔR 0.4): at 300–450 GeV reco/LHE +2.9% =
    generator AK8 jet/LHE +1.5% (radiation and UE in R = 0.8; GenHadV/LHE is −1.0%) and reco/generator jet +1.5%; at
    230–300 GeV +3.7% = +1.8% and +2.0%. The second half is a detector-level response above 1 for the selected W jets
    [I: JES non-closure for W jets, or the m_SD window selecting upward responses; test: the same ratio without the
    window]. T is low by 2–7% (the three-subjet W pair loses radiation).
  - **y of T** (0.17): T's W rapidity is the AK8 (top) jet's; the subjet four-vectors are not in the records (a gap);
    card D bins T in |y| on that same variable.
  - The b assignment of R_AK8 (78.4% both b; prediction 50–65%). The skim is inert for R_AK8 (its reco AK8 jet above
    200 GeV, |η| < 2.4 lies inside the skim): 78% is the AK8 requirement's value, not a skim bias (E results).
  - The truth neutrino p_z of the first truth cache was the charged lepton's p_z in every event, both charges (the
    "chosen root closer" was 55%); fixed (now `ttreco.truthQuantities`, tested against the planted neutrino) and checked
    against the generator neutrino (LHEPart ν p_z equals the truth column to 7 × 10⁻⁴ GeV); only ν p_z was affected.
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
    - *Both routes* (user decision 2026-12-17): the QCD estimate in the analysis is data-driven, from the
      non-isolated-lepton sideband (normalisation and observable means transferred to the isolated region); the QCD
      MC validates it. Validation on MC: the sideband-based prediction of the isolated region's QCD yield and observable
      means, made on the QCD MC alone, against the QCD MC's isolated region, per category and charge; planted defect:
      a transfer factor taken from the other lepton flavour. The non-tt̄ and tt̄ contamination of the sideband
      (the tt̄ samples need the non-isolated channels, a later production) is subtracted with MC. Production size
      beyond one file per sample: decided after the pilot yields (`20261217_vpolttsemi-wp4qcdall`).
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
- *Results* (2026-12-17, pilot; `wp4Results.py migrations`, `result_wp4_migrations_v2` (closure on the library's
  `ttreco.migrationClosure`, review item 4); all e/μ candidates of the category, truth level (i); purity per reco bin,
  in brackets correct candidates only):
  | | p_T(W) | \|y\| 0–0.8, 0.8–1.6, 1.6–2.4 | m(tt̄) |
  |---|---|---|---|
  | T (200–300, 300–450) | 0.66, 0.74 [0.75, 0.85] | 0.90, 0.79, 0.74 [0.92, 0.83, 0.82] | 0.62, 0.40, 0.92 (< 600, 600–750, > 750) |
  | W | 0.58, 0.45 [0.81, 0.67] | 0.88, 0.78, 0.66 [0.97, 0.95, 0.95] | 0.83, 0.51, 0.52 |
  | R_AK8 (0–100, …, 300–450) | 0.75, 0.71, 0.63, 0.54 [0.89, 0.87, 0.77, 0.67] | 0.88, 0.75, 0.69 [0.97, 0.92, 0.92] | 0.52, 0.54, 0.69, 0.76 |
  - **Against the prediction** (purity p_T > 0.8, |y| > 0.9, m(tt̄) 0.5–0.7, for the category's candidates): missed
    in most bins. |y|: 0.66–0.90, above 0.9 only in T's central bin; for W's and R_AK8's correct candidates 0.92–0.97,
    so their wrong candidates (34% of W's e/μ candidates, `result_wp4_cardB` `correctCandidate` 0.659) carry the
    impurity; T's correct candidates also miss (0.92, 0.83, 0.82: T's |y| is the top jet's, card B). p_T: 0.45–0.75.
    The W category's first p_T bin is 40% true p_T < 200 GeV (purity among true p_T in range 0.97): the underflow bin
    of the definition is needed; the second bin takes 32% of its correct candidates from 200–300 (the +3–7% response
    offset, card B). m(tt̄): outside 0.5–0.7 in four bins (T 0.40 at 600–750 and 0.92 above; W 0.83 below 600; R_AK8
    0.76 above 700). Stabilities 0.53–0.91 in p_T and |y|; in m(tt̄) 0.22–0.97, lowest T < 600 (0.22), W < 600 (0.28),
    R_AK8 < 400 (0.36), R_AK8 400–500 (0.40), T 600–750 (0.38), W 600–750 (0.51).
  - **Closure** (half A's response, under/overflow as extra true columns, predicts half B's reco yields; covariance
    of half B's per-event terms and of half A's response, so the χ² is normalised; ndf the rank, 2–4, one less where
    no event leaves the reco range): every closure passes nominally (smallest p 0.12) and after the m(tt̄) slope
    reweighting of half B except **R_AK8 m(tt̄): χ² 18.6/3 (p = 3 × 10⁻⁴)**. Finer true columns above 700 GeV (700–850,
    850–1000, > 1000) lower it to 9.7/3 (p = 0.02): the response changing inside the wide > 700 GeV true bin is part of
    the non-closure, not all of it [I: the 500–700 bin's response also varies; test: the same split below 700 GeV].
    The R m(tt̄) bins carry a model dependence of a few per cent of their yield (under the slope, observed 34 797 and
    34 615 in 500–700 and > 700 against predicted 33 629 and 35 800, with the finer columns 33 963 and 35 448). Planted transposed matrix: fails everywhere (smallest χ² 9.8/2, T p_T under
    the slope, p = 0.007).
  - Not done: β_i (needs the truth-set extraction per reco bin), the topology migration, the edge moves.
- *Cost.* Local, minutes.

## E. Round 2: the 2026-12-17 productions and the open surprises
Card sections written before the code (2026-12-17, lead's request after the WP4 commit 292e39f). Inputs:
`20261217_vpolttsemi-wp4noskim` (TTtoLNu2Q, 20 MiniAOD files not used by the pilot, no `jetSkim`, no constituents)
and `20261217_vpolttsemi-wp4qcdall` (21 QCD samples, one file each, with the non-isolated channels, no constituents),
both read from their merged `sample.json` (`outDir`, `nanoFiles`, `genEventSumw`). Round-5 MC only.

### E1. Records of the new productions
- *Definition.* `wp4Records.py` rows: every written event passing `Selection_Wmunu`, `Selection_Wenu`,
  `Selection_WmunuNonIso` or `Selection_WenuNonIso`, the channel taken in that priority (`channel` 0–3; `channelMu`
  keeps its meaning, the isolated muon). The lepton and leptonic-W columns come from the channel's own collections
  (`WmunuNonIsoLeptons` etc.); the generator-level lepton from `GenWmunu`/`GenWenu` by flavour. Muon SFs only for the
  isolated muon (1 elsewhere: no SF exists for the non-isolated definition). Without constituents the round-4 block is
  replaced by its constituent-free part: the candidate AK8 jet (leading jet with p_T > 200 GeV, |η| < 2.4, tight ID,
  not overlapping the lepton), its p4, m_SD, τ's and taggers, `matched`, `contained`, `dRb`, the four-vectors of the
  two most b-like AK4 jets outside it; the E1C estimators and three-subjet columns are absent. The AK8 jets' lepton
  overlap uses the NANO flag (`RecoJet_vetoWmunu/Wenu`) for the isolated channels and ΔR(AK8, ℓ) < 0.8 for the
  non-isolated ones (no NANO flag exists for them). For E3, two new column groups: `ak8all_*`, the first four AK8 jets in
  NANO order before the |η|, tight-ID, lepton-overlap and p_T requirements, with those as flags (p4, m_SD; `ak8all_id`,
  `ak8all_overlap`), and `gak8all_*`, the first four generator AK8 jets (NANO stores them above 150 GeV).
- *Consequence for the categories.* T needs the three-subjet W mass, which needs constituents. Without it the
  categories use T′ = T without that requirement (a superset: p_T > 400, m_SD 140–220, b tag outside;
  `ttreco.categories(..., subjets=False)`). W is unchanged by it (T's and W's m_SD windows on the same jet are
  disjoint); R is defined exclusive of T′.
- *Prediction.* On a pilot file (constituents present) the constituent-free block equals the round-4 block column by
  column; on isolated rows ΔR(AK8, ℓ) < 0.8 equals the NANO flag for every jet above 200 GeV [I: the flag is a ΔR 0.8
  match]. W(T′) = W(T) exactly; T′ \ T below 1% of R_AK8 [I]. Noskim rows = the NANO's `Selection_Wmunu ||
  Selection_Wenu` count; QCD rows = the four channels' union.
- *Validation.* Known answers on one pilot file (`TTtoLNu2Q nano_0`) before any job: every committed column identical
  to the committed records (the new code on the isolated path); the constituent-free block identical to the round-4
  block on the shared columns; the ΔR overlap equal to the NANO flag on isolated rows, with the planted defect ΔR 0.4
  failing. On the pilot: W(T′) = W(T) exactly, T′ ⊇ T, R(T′) ⊆ R(T). On `QCD_PT-470to600_Mu nano_0`: the row count;
  the non-isolated rows' `lep_*` equal to the first `WmunuNonIsoLeptons`/`WenuNonIsoLeptons` (a wrong collection gives
  nan); and the fraction of non-isolated rows with an AK8 jet within ΔR 0.8 of the lepton large [I: > 0.5; a
  non-isolated lepton sits in a jet; with the wrong lepton it is 0].
- *Cost.* Records: 20 + 21 files, about 0.2 core-h, about 0.5 GB to `S/records/` (NFS: 152 of 200 GB used); E3's
  re-run of the 43 pilot tt̄ files with the new columns about 0.15 core-h, 1.6 GB. LHE pass of the 20 noskim files
  (`wp4Lhe.py --source`): about 0.3 core-h, 0.15 GB to the group area (`20261217_wp4lhepass_noskim/`).

### E2. R without the AK8 requirement (noskim)
- *Definition.* The R category (card A, exclusive of T′) on the noskim TTtoLNu2Q records, truth from the LHE pass of the
  same files (joined on run, lumi, event; the joined count must equal the records' rows of e/μ/τ tt̄ events), its own
  normalisation (σ L / Σ genWeight of the 20 files), not stitched. R's truth bins p_T 0–100, 100–200, 200–300, 300–450
  GeV; |y| 0–0.8–1.6–2.4: efficiency maps, selection shifts Δ_a per charge (hadronic and leptonic, lab and top frame),
  card B's R b-assignment and correct-candidate fraction, card D's R migrations and closure.
- *Prediction.* R selected counts per p_T bin: about 20–30k below 200 GeV and 3k at 200–300 GeV before the pair window
  (sizing measurement below). Within the noskim sample (nested: paired jackknife), Δ_a of R differs from its R_AK8
  subset below 200 GeV (the AK8 requirement selects a boosted system) and agrees above 300 GeV (an R event there
  nearly always has an AK8 jet above 200 GeV) [I]; the b assignment's both-b fraction higher than R_AK8's 78%
  [I].
- *Validation.* **Null**: the noskim R_AK8 subset against the pilot's R_AK8, both exclusive of T′ (the pilot recomputed
  with `subjets=False`), independent events of the same sample. Per bin, charge and (side, frame): χ² of the 8
  non-constant Δ_a with the sum of the two samples' influence covariances (`ttreco.momentShift(cov=True)`; the first
  choice, the 20-group jackknife covariances, inflates the χ² of 8 dimensions by (G − 1)/(G − p − 2) = 19/10 on
  average); the asymptotic χ² is anti-conservative at about 100 selected events (a toy with an exact null: 2.8% of
  tests above the 99% quantile at 122 events), so the bins below the inclusive one are also tested by
  `ttreco.shiftPermutationTest` (labels exchanged within the bin and charge; χ² with the pooled sample's influence
  covariance scaled by N (1/n_A + 1/n_B), which does not depend on the labels, so the p is exact under exchangeability;
  its test checks that size at 40 selected events), the inclusive bin (about 4k selected events) staying with the
  asymptotic test; the set of χ² p-values
  and the pulls judged by their distribution (KS of the p-values; `pairBenchmark.nullOfPulls` for the rms and the
  largest pull with the pulls' correlation), not by a max-|z| rule. Planted defect: the pilot's shifts of the
  neighbouring p_T bin must fail. Maps and migrations as card A/D with their planted defects.
- *Cost.* Local, minutes.

### E3. The open surprises: the W category's requirements switched off one at a time
- *Definition.* Requirements of the W category on its candidate jet: the candidate requirements C = {p_T > 200 GeV,
  |η| < 2.4, tight ID, no lepton overlap} (the candidate is the first AK8 jet passing C) and the requirements on the
  chosen candidate E = {m_SD 65–105, no b tag inside ΔR 0.8, a b tag outside}; "not T" is inert for W (disjoint m_SD
  windows) and is the inert check, not a candidate carrier. Removals: each r ∈ C (the candidate becomes the first jet
  passing C \ {r}, so the selection is not a superset: added and removed events are both reported), each r ∈ E (a
  superset), and the leading-jet choice (W if any of the four stored jets passes C and E). Flags per stored jet from the
  `ak8all_*` columns (`ttreco.wRequirements`, a new library function independent of `categories`). On the pilot the
  skim (a reco or generator AK8 jet above 180 GeV, |η| < 2.5) remains: the p_T removal is to 180 GeV there; the noskim
  records give the full p_T and |η| removals (σ(a₁) about 0.02). Quantities on the pilot tt̄ (inclusive + slice, as
  card A): a₁, a₂ (card A's 80 cells, W 200–450 GeV, hard-process lab angles) with the nominal's cell set and
  inverse-variance cell weights held fixed in every variant and replica; the per-charge hadronic Δ(c) at 300–450 GeV.
  δ_r = (removed) − (nominal), error from 20 event-number jackknife groups (paired). **Generator twin**: the same
  requirements on the same events at generator level (generator AK8 jets, generator lepton, the top-decay b quarks with
  p_T > 30 GeV, |η| < 2.5 for the b tags; the window on the ungroomed jet mass, an approximation stated), δ_r(gen) and
  the paired δ_r(reco) − δ_r(gen); and a₁(reco W) − a₁(generator-twin W) on the same events. The reco-lepton
  preselection of the records is common to both sides, so their difference isolates the jet-level detector effects; the
  remaining difference to t1P0 (generator, lepton preselection, m_SD) is not resolved here. R_AK8 m(tt̄) closure
  remainder: card D's closure with the true columns also split below 700 GeV (400–450, 450–500, 500–600, 600–700).
- *Prediction.* Controls: the full W category +0.161 ± 0.006 (the nominal of every δ_r), its contained events +0.177,
  containment alone +0.017 (card A). Which requirement carries the excess is unknown; [I] the acceptance edges acting on
  the jet rather than on the W (|η|, p_T, lepton overlap) carry the largest δ_r at both levels, and the reco − generator
  difference of 0.01–0.02 sits in the requirement whose detector version differs most from the generator one (m_SD
  window or b tags). The sum of single-removal δ_r need not equal the total.
- *Validation.* **Removal logic**: with independent per-requirement pass flags, the nominal W from `wRequirements`
  equals `categories`' W exactly on the pilot; for r ∈ E the events that removal r adds are exactly those failing r and
  passing every other requirement (the N−1 identity), counted per r; an unknown requirement name raises. Planted defect:
  a removal that also drops a second requirement must fail the identity. **Fit and pairing**: a planted requirement
  keeping an event with probability 0.9 (1 + b s cos φ*)/1.1, b = 0.1, s = sgn cos θ* (seed fixed), added to the
  nominal: per cell a₁′ = (a₁ + b + a₂ b/2)/(1 + a₁ b/2) (relative, sign convention of `azimuthTests.amplitudes`), and
  the measured a₁ must equal this prediction averaged with the held weights within 2σ of the paired jackknife; the term
  without s must give |δa₁| < 2σ. Jackknife errors checked against 100 bootstrap replicas on one δ_r.
- *Cost.* Local after the records re-run; minutes per removal.

### E4. Card C on the pilot and the QCD MC
- *Definition.* Card C as designed (composition, cost and requirement per class with the exact and the linear
  expression, control regions with purity and the class precision at 310 fb⁻¹, the background-lever and
  sideband-interpolation validations on halves A/B). QCD MC with the new inputs: (i) isolated-region yields per
  category, lepton flavour and charge, direct and factorised where the direct count is below 10 effective events, with
  95% CL upper limits; (ii) the non-isolated sideband on the **common lepton phase space** (μ p_T > 55 GeV, e p_T > 120
  GeV in both regions; isolated region with its isolated triggers, sideband with `HLT_Mu50`/`HLT_CascadeMu100`/
  `HLT_HighPtTkMu100` and `HLT_Ele115…`/`HLT_Photon200`): TF = N_iso/N_noniso per flavour at the loosest common jet
  selection (an AK8 jet above 200 GeV or four AK4 jets), the prediction TF × N_noniso per category against the direct
  (or factorised) isolated count; planted defect: TF of the other flavour. The isolated region below those thresholds
  (μ 27–55, e 33–120 GeV) is an extrapolation the sideband does not cover: its share of the isolated QCD per category
  is reported from the MC. (iii) The production size from the sizing rule (30%, or < 1% at 95% CL), reported to the
  lead (decision). QCD normalisation: card C's GenXSecAnalyzer cross sections (not in `xsec.yaml`), per channel: muon
  MuEnriched, electron EMEnriched + bcToE.
- *Prediction.* QCD below 1% of every category with an isolated lepton [I]. Non-isolated rows 26–47 times the isolated
  ones in MuEnriched (318/12 in the card-C test, 1172/25 in the 470–600 file). Expected isolated QCD after the category
  requirements with one file per sample: 0 to a few events per category [I]; at that count the TF closure and its
  flavour-swap plant can fail only if the muon and electron TFs differ by more than a factor of about 2 [I: Poisson
  error of a few events]. If the plant does not fail, the closure is a sizing input for the production, not a
  validation, and is labelled so.
- *Validation.* As card C, each with its planted defect; the TF closure as above.
- *Cost.* Local, minutes to an hour.

### E5. Card C for the wide-cone candidates (a) and (b) (user, 2026-12-17)
- *Definition.* Background yields per 100 fb⁻¹ and composition of the W category (card A, pilot) for three choices of
  the mass requirement on its candidate, everything else unchanged (the candidate is the categories' AK8 jet `r4_jet`:
  p_T > 200 GeV, |η| < 2.4, tight ID, no lepton overlap; no b tag inside ΔR 0.8, one outside; e or μ isolated):
  - **nominal**: m_SD 65–105 GeV;
  - **(a)** the window relaxed to m_SD > 20 GeV, and removed; with T′ vetoed (p_T > 400 GeV and m_SD 140–220 GeV, T
    without the three-subjet mass; T has priority over W);
  - **(b)** the nominal, or else (candidate outside the window) the AK4 jet nearest the AK8 axis with p_T > 30 GeV,
    |η| < 2.4, ΔR > 0.4 from the lepton, 0.8 < ΔR(AK4, AK8) < R (R = 1.2, 1.5), not b-tagged, and the mass of the
    AK8 soft-drop four-vector plus the AK4 four-vector in 65–105 GeV (the soft-drop four-vector is this card's choice).
  The records already hold the AK4 four-vectors (ten leading jets, p_T, η, φ, m) and the soft-drop four-vector of the
  candidate: **no new records are needed**. Classes: tt̄ e/μ+jets by the candidate's truth (the hadronic W's quarks
  and the two top-decay b at level ii): *W contained* (the records' `r4_contained` and no b within ΔR 0.8 of the AK8
  jet, `r4_dRb` > 0.8: the committed signal of the nominal); for (b)'s pair rows *W in the pair* (one quark within
  0.8 of the AK8 jet, the other within 0.4 of the AK4 jet, neither b in either); *partial W* (one quark, no b), *top
  jet* (a b within 0.8), *other jet* (no quark, no b);
  tt̄ τ+jets, dilepton, all-jets; single top (tW, t-channel); W+jets (`WtoLNu-2Jets_PTLNu-100…600`, the AK8 skim is
  harmless for an AK8 category); DY; VV; QCD multijet (`wp4qcdall`, card E4's weights, few events: counts, upper
  limits). Per class: yield, simulated count, share; per selection: purity (W contained, plus W in the pair for (b)),
  in reco candidate p_T 200–300, 300–450 GeV and all.
- *Prediction.* [I, no prior measurement at detector level] Nominal: the committed `wp4_yields` W column (358k per 100
  fb⁻¹, purity 0.533 there for the correct candidates; first written here as 0.57, a misquote). (a) without the window: the candidates grow by a factor 2–3, the
  added ones mainly tt̄ partial-W and other jets, W+jets about doubling, purity of W contained 0.3–0.4; m_SD > 20: in
  between. (b): +15–25% candidates (the generator-level sizing gives +20% rows for R = 1.2, `planning/wide_cone.md` §3),
  W in the pair 30–50% of the added rows, the rest tt̄ other jets. QCD below 1–2% of each selection but measured only as
  a few events or an upper limit.
- *Validation.* Known answers: the nominal selection reproduces the committed `wp4_yields` W yields per class and per
  sample (identical counts); planted defect: the window 60–105 must fail. The contained flag computed here equals the
  records' `r4_contained` on every candidate. The pair mass is a library function (`ttreco`) with a test against the
  analytic mass of two massless jets, m² = 2 p_T1 p_T2 (cosh Δη − cos Δφ), and of a massive pair; planted defect in the
  test: the azimuthal term's sign.
- *Reuse.* `ttreco.wRequirements` (b flags), `wFlags`' b-tag convention, `recordWeights`, the stitched tt̄ truth of the
  yields; card E4's QCD weights. New: `ttreco.pairMass`.
- *Cost.* Local on the existing records, minutes; no batch, no storage.

### E results (2026-12-17, wp4b; review `reviews/20261217-wp4-round2-results.md`; files in `vpolgen/scratch_claude/wp4b/r2/res6` (`res4`, `res5` for what did not change), `res7` (nullcal), not yet in `vpolresults`)
Inputs: pilot NANO (`20261202_vpolttsemi-pilot2`, `20261204_vpolttsemi-pilot3`, boostedV 1985bdd) for E3, E5 and the
pilot side of E2; `20261217_vpolttsemi-wp4noskim` and `-wp4qcdall` for E2 and E4. Significances: σ = Φ⁻¹(1 − p/2)
throughout; a 2–3σ deviation is a surprise.
- **E1 records** (`records_v2`): 84 NANO files, rows = events passing any `Selection_<channel>` in every file (899 143,
  0 mismatches); noskim LHE pass 20 × 44 220 events, truth cache 884 400 unique keys = `genEventCount`. Batch 0.29
  core-h (records 0.21, LHE 0.08). Known answers (`wp4b/r2/tools/`, `records_test/`): the 348 committed columns
  identical to the committed records on TTtoLNu2Q `nano_0`; the constituent-free block equal to the round-4 block on
  the 96 shared columns (129 E1C and three-subjet columns absent); ΔR(AK8, ℓ) < 0.8 equal to the NANO flag on
  isolated rows for every AK8 jet above 200 GeV (4 598 jets; planted ΔR 0.4: agreement 0.926); `QCD_PT-470to600_Mu
  nano_0` 1 201 rows = the four channels' union, non-isolated `lep_pt` = the first `*NonIsoLeptons`, 0.987 of the
  non-isolated rows with an AK8 jet within 0.8 of the lepton (isolated 0.643). T′ (`result_wp4_tprime`, pilot
  TTtoLNu2Q): W(T′) = W(T), T′ ⊇ T, R(T′) ⊆ R(T) exactly (planted T′ window 60–220 GeV: W changes in 4 176 rows).
  **Prediction failed**: T′ \ T is 4 810 events, 9.5% of R_AK8 (predicted < 1%); 765 of them (1.5% of R_AK8) leave R,
  the rest were in no category. E2's null uses T′ on both sides.
- **E3, the open surprises** (`result_wp4_switches_pilot`): checks pass (nominal = cached categories, 78 016 events,
  0/0; N−1 identity for window, noBIn, bOut, planted double drop fails; planted azimuthal requirement δa₁ = 0.0935 ±
  0.0021 against 0.0931 predicted, sign-blind −0.0013 ± 0.0020; bootstrap σ 0.00332 against jackknife 0.00325).
  - a₁: reco +0.161 ± 0.005, generator twin on the same events +0.131 ± 0.005, reco − twin +0.030 ± 0.004. **The m_SD
    window carries most of it, not all**: removing it moves a₁ by −0.141 ± 0.003 (reco) and −0.094 ± 0.002 (twin),
    reco − twin of that removal −0.047 ± 0.003; **without the window reco − twin is −0.0172 ± 0.0023 (7.6σ)**, of the
    opposite sign (a₂ +0.0099 ± 0.0033, 3.0σ; paired jackknife, `levelDiff`). Reco − twin of the other removals' δ,
    **open surprises**: p_T 200 δa₁ +0.0049 ± 0.0012 (4.1σ), leading −0.0048 ± 0.0015 (3.2σ), noBIn −0.0048 ± 0.0016
    (3.0σ), noOverlap −0.0046 ± 0.0016 (2.9σ), bOut δa₂ −0.0088 ± 0.0024 (3.7σ); |η| −0.0001 ± 0.0003 (ID has no
    twin). The p_T, lepton-overlap, b-tag and ordering requirements act differently on reco and on the twin. Candidate cause
    [I]: the twin's requirements are not like-for-like (generator-jet p_T at the 200 GeV edge, generator b quarks for
    b tags); test: a twin with the generator jet p_T smeared by the measured response and the b requirement replaced
    by the tagging efficiency (not done). The prediction [I] that the jet acceptance edges carry the largest δ was
    wrong.
  - Δ(c), hadronic lab, 300–450 GeV: reco −0.052 / +0.053 (ℓ⁻ / ℓ⁺), twin −0.035 / +0.026; without the window reco
    −0.001 / +0.004 and twin −0.004 / +0.003, reco − twin +0.003 ± 0.003 / +0.001 ± 0.003: the whole odd structure is
    the window's.
  - Not separated: detector response of m_SD and grooming. The twin's window is on the ungroomed generator mass; a
    groomed generator mass (soft-drop on the generator AK8 jet) would split the two [test, needs a generator soft-drop
    mass in the records].
  - Noskim (`switches_noskim`, 4 011 W events): σ(a₁) 0.031, and the bootstrap σ of the window removal is 2.6 times the
    jackknife's (0.091 against 0.036): at this size the 80-cell fit is not usable; only the pilot answers E3.
- **R_AK8 m(tt̄) closure remainder** (`result_wp4_closurefine`): χ²/3 nominal 5.8 → 5.3 (true columns split above 700
  GeV) → 3.4 (also split below 700, p 0.33); under the m(tt̄) slope 18.6 → 9.7 → 5.3 (p 0.15). The remainder was the
  response varying inside the true 400–700 GeV columns: resolved.
- **E2, R without the AK8 requirement** (`result_wp4_noskim`, `result_wp4_nullcal`, `result_wp4_nullcompare`):
  - efficiency of R in true p_T(W) 0–100 / 100–200 / 200–300 / 300–450 GeV: 0.029 / 0.041 / 0.026 / 0.015, against R_AK8
    0.0030 / 0.0069 / 0.020 / 0.015 (pilot R_AK8 0.0029 / 0.0069 / 0.021 / 0.016): below 200 GeV R is 6–10 times R_AK8;
  - null (noskim R_AK8 against pilot R_AK8), asymptotic: 64 χ² of 8 dof with the influence covariance
    (`ttreco.momentShift(cov=True)`; the 20-group jackknife covariance gave KS 9 × 10⁻⁷, its inverse inflating χ² by
    19/10): KS 0.048, pulls rms 1.037 in [0.937, 1.064], largest pull 3.1 (p 0.58); planted neighbouring bin fails
    (KS 2 × 10⁻⁹, rms 1.77). The asymptotic χ² is anti-conservative at about 100 selected events (toy with an exact
    null at 122 events: mean 8.8, variance 21.6, 2.8% above the 99% quantile; the pilot's 11 parts at the noskim size:
    KS 10⁻⁴ in 300–450 GeV, smallest p 1.4 × 10⁻⁷). Against the 11 parts, noskim ranks 2nd of 12 in 300–450 GeV by the
    smallest p and by the Fisher sum (about 1σ); KS against the calibration 0.36 without 300–450 GeV, 0.099 with it;
  - null, permutation test (`ttreco.shiftPermutationTest` with the label-free covariance, exact under exchangeability:
    toy at about 40 selected events, mean p 0.5030 ± 0.0053 against 0.5050 exact, the first version with the observed
    labels' covariance 0.4664; per bin the sum of the 8 χ²; `res8`; on the pilot's 11 parts KS 0.62 at 300–450 and 0.11
    at 200–300 GeV): p 0.67 / 0.41 / 0.58 / **0.0062 ± 0.0008** (10 000 permutations; the others 2 000) in p_T 0–100
    / 100–200 / 200–300 / 300–450 GeV, 0.93 / 0.75 / 0.10 in |y|. **300–450 GeV: 2.7σ local; 2.0σ for the smallest of
    the 8 bins of the null** (the 7 permuted and the inclusive one, which the asymptotic test covers; the |y| bins
    re-slice the p_T bins' events, so 8 is conservative); **open surprise, cause unknown** (117 events; the
    smallest of the 11 pilot parts in the same bin is 0.036);
  - R against its R_AK8 subset (paired): hadronic Δ(c) differs by 0.03–0.06 at 0–200 GeV (up to 4.8σ): R's shifts are
    not R_AK8's, as expected for a different selection;
  - b assignment, e/μ R candidates, both b correct: 0.747 (noskim R), 0.798 (noskim R_AK8), 0.784 / 0.786 (pilot R /
    R_AK8). **Prediction failed** (R above R_AK8's 78%). Noskim against pilot R_AK8 +0.012 ± 0.006 (1.9σ): the skim is
    inert for R_AK8 and 78% is the AK8 requirement's value. Pair `correct` 0.635 / 0.617 / 0.606 / 0.609;
  - R's migrations (noskim): purity 0.86 / 0.75 / 0.54 / 0.50 in p_T, 0.88 / 0.77 / 0.71 in |y|; closures pass in p_T
    and |y|; **m(tt̄) closure 11.4/3 (p 0.0097, 2.6σ), finer true columns do not help (10.0/3)**: open.
- **E4, QCD MC** (`result_wp4_qcd`): isolated QCD per category and flavour (per 100 fb⁻¹, simulated events): T μ 6 (1),
  T e 48 (4), W μ 3 990 ± 3 470 (3, 1.1% of W), W e 58 (2), R_AK8 μ 351 (1), R_AK8 e 0 (95% UL 18 387, 7.8% of
  R_AK8). TF on the common lepton phase space: μ 0.062 ± 21% (139 / 8 387 events), e 0.63 ± 89% (203 / 41). Closure:
  the TF predicts more than the direct count in every μ category (T z −2.2, W −1.7, R −1.2; 1–3 direct events,
  Gaussian z not reliable); the flavour-swap plant does not fail (z −1.0, −1.1, −0.9): **the closure is a sizing
  input, not a validation**. The weighted iso/non-iso ratio falls with p̂_T (MuEnriched 170–300 GeV 0.076, 300–470
  0.022, 470–600 0.016, ≥ 600 0.010–0.012). With the TF per p̂_T sample (MC only, `closurePerSample`), expected against
  observed isolated events: T 0.85 / 1, W 2.18 / 3, R 0.38 / 1, R_AK8 0.35 / 1. **T's overprediction is the p̂_T
  dependence** (T sits at 300–800 GeV, the TF at 170–300 GeV). **W's and R's are not**: their weighted non-isolated
  yields sit at 170–300 GeV like the TF's; that sample's own ratio (0.0763) predicts 0.58 W events there at a mean
  weight of 21 190 (the global TF, 0.062: 0.47), 0 observed (P(0) 0.56): a Poisson fluctuation of heavily weighted single events. R's unweighted iso/non-iso ratio
  is 1/22 = 0.045. A transfer binned in an observable that follows the hard scale is needed for T, and [I] for W and
  R. Electron sideband in QCD MC: 41 events. Below-threshold share of isolated QCD: 0 in the μ categories, 0.95 in W e
  (one event). Sizing: to know each category's QCD to 30% needs 5–11 times the pilot's QCD MC (T, W, R_AK8 μ: 11.1,
  8.4, 11.1; e 5.0, 10.1); a 95% bound below 1% is already reached in T μ, T e, W e, R_AK8 μ, needs 7.8 times in R_AK8
  e and is impossible in W μ (central value 1.1%). For the user: production size 11 times the pilot (about 40 CPU-h,
  1 GB at the pilot's 70 ms and 4.9 kB per written event), or a binned data-driven TF instead.
- **E5, wide-cone candidates** (`result_wp4_widebkg`; nominal identical to `wp4_yields` in every class and sample,
  W contained = the committed signal (56 458 events), the planted 60–105 window fails; the quark part of the
  contained flag equals `r4_contained` except 49 of 432 686 rows, all without the records' GenHadV match; (b)'s
  partner ΔR from the AK8 axis, its mass with the soft-drop four-vector): per 100 fb⁻¹, all candidate p_T; purity =
  W contained (+ W in the pair):

  | selection | total | purity | tt̄ partial W | tt̄ top jet | tt̄ other jet | tt̄ τ, 2ℓ, 4q | single t | W+jets | QCD |
  |---|---|---|---|---|---|---|---|---|---|
  | nominal 65–105 | 362k | 0.527 | 0.073 | 0.057 | 0.091 | 0.097 | 0.095 | 0.046 | 0.011 (5 ev.) |
  | (a) m_SD > 20 | 666k | 0.340 | 0.099 | 0.069 | 0.175 | 0.120 | 0.087 | 0.087 | 0.016 (23 ev.) |
  | (a) no window | 1 305k | 0.177 | 0.105 | 0.043 | 0.219 | 0.116 | 0.085 | 0.130 | 0.115 (61 ev., ±50%) |
  | (b) R = 1.2 | 396k | 0.515 (0.483 + 0.032) | 0.073 | 0.056 | 0.102 | 0.098 | 0.093 | 0.048 | 0.010 |
  | (b) R = 1.5 | 399k | 0.512 (0.480 + 0.033) | 0.073 | 0.056 | 0.103 | 0.098 | 0.093 | 0.050 | 0.010 |

  Shares of the total; DY and VV ≤ 0.6%. Against the predictions: (a) without the window grows 3.6 times (predicted 2–3)
  with purity 0.18 (predicted 0.3–0.4), W+jets × 10 in yield; the contained W grow by 21% (m_SD > 20: 19%). (b) adds
  +9.2% / +10.1% (predicted 15–25%; the generator-level +20% had no pair mass and no b veto), W in the pair 38% / 36%
  of the added yield (predicted 30–50%), almost all at 200–300 GeV (W-in-pair rows 3 386 / 3 507 there, 124 / 125 at
  300–450 GeV). QCD without the window (150k ± 75k, n_eff 4) is not measured by the pilot's QCD MC.
- Deferred until the review closes, with cost: card C's levers, control regions and sideband closures on the pilot
  backgrounds (local, about half a day, no batch); the like-for-like a₁ against t1P0 (local, an hour); the QCD
  production against a binned transfer factor (the user's decision: about 40 CPU-h, beyond WP4's budget).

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
  not used by the pilot; then the same records producer and the LHE pass over the same files. Running on 20 MiniAOD
  files (tag `20261217_vpolttsemi-wp4noskim`, about 0.88M events). Plan once merged: records (`wp4Records.py`) and
  the LHE pass of the same files; `wp4Truth.py` for its truth; `wp4Results.py cats` with the sample added (its own
  normalisation, not stitched with the skimmed pilot); then R without the AK8 requirement in R's truth bins (p_T 0–100,
  100–200, 200–300, 300–450; |y| 0–0.8–1.6–2.4): maps, shifts per charge, edge and hole (|cos θ*| → 1 and cos θ* ≈ 0
  above 400 GeV), card B's R b assignment against R_AK8's 78%, card D's R migrations, and the R product tests
  per charge (4 p_T bins × 2 frames × 2 charges). Size: about 2/3 of the events have an e/μ; with an R efficiency of
  a few percent per bin [I: R_AK8 is 0.8% inclusive and 1–3% per bin], of order 10⁴ selected per p_T bin, enough for
  20 × 12 maps per bin and for Δ_a to ±0.005.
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
  | 2 | 88k | 0.5 CPU-h | 0.10 GB | 0.023 / 0.028 / 0.07 (inclusive R: 0.017) |
  | 6 | 265k | 1.5 CPU-h | 0.28 GB | 0.013 / 0.016 / 0.04 |
  | 20 (approved, produced: 12.7 CPU-h measured) | 0.88M | 5 CPU-h (estimate) | 0.94 GB | 0.007 / 0.009 / 0.023 |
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
| QCD multijet pilot (production) | done 2026-12-17: `20261217_vpolttsemi-wp4qcdall`, 21 files | about 0.1 GB, group area |
| Unskimmed TTtoLNu2Q NANO for R (production) | done 2026-12-17: `20261217_vpolttsemi-wp4noskim`, 20 files (user, 12-17), 12.7 CPU-h measured | about 0.9 GB, group area |

## Decisions for the user
Lead's answers of 2026-12-17 are recorded under each item.
1. **QCD multijet pilot** (decision 6, question 8): approved by the lead (within decision 6) once card C has no open
   major item. Now 21 files (MuEnriched, EMEnriched and bcToE, p̂_T ≥ 120 GeV) with the non-isolated channels, no constituents: about
   3.5 CPU-h, 0.1 GB in the group area; then the production sized by the rule of card C, asked again. The QCD cross
   sections go into `analysis/xsec.yaml` once the design check resolves item 9 (lead, 2026-12-17; the commit cites the
   `GenXSecAnalyzer` runs).
2. **Unskimmed tt̄ for the resolved category**: **20 files approved** by the user (2026-12-17) and produced
   (`20261217_vpolttsemi-wp4noskim`: 884 400 events, 12.7 CPU-h; the estimate was 5 CPU-h at the login node's
   20 ms per event, the workers took 41 ms). Expected σ(Δ_a) of R: 0.007 / 0.009 / 0.023 in 0–100 / 100–200 / 200–300 GeV
   (sizing table below).
3. **The LHE pass** (about 2 core-h, 0.4–1.5 GB): **approved** by the lead within the 20 core-h analysis budget, after
   the design check has no open blocking or major item, with a one-job pilot inspected first; outputs in the group area
   (new names) or in scratch if below 1.5 GB.
4. **Electron SF version** for the offline weights: EGM's 2026-12-07 release (user, 2026-12-17).
5. No full-simulation scale-out is assumed (question 4).
