# Pilot of the hard-process (LHE) chain of the shower production

Sub-agent lhe-chain, 2026-12-11. Plan: `planning/Vpol_shower_production_plan.md` (4.2, 4.5, pilots 5.1 and 5.5).
Paths: `S` = `/uscms_data/d3/srothman/vpolgen/scratch_claude/prod_lhe`, `EOS` =
`root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-lhe`.

## Verdict (2026-12-12)
- **The LHE chain is ready for production; the lead submits.** Every weight check passes on production files and
  fails on its planted defect (table below). The pilots ran the final configuration and are the first production
  chunks (group EOS, collapsed):
  - boosted `vgBoosted` 0–24 (100 500 events);
  - resolved `vgResolved` 0 (24 920; chunk 1 running, cluster 86808973);
  - E1 `vgE1` 0–1 (97 854), E3 `vgE3` 0–1 (97 292);
  - qq̄ colour-singlet pair `vgQQS` O/S 0–45 (403 499 events each) with `vgQQSO_<C>_flow.npz`.
- **Boosted pilot** [M] (`S/physics/boosted_summary.json`, 25 chunks):
  - σ = 11.863 ± 0.018 pb after the W cut (pass fraction 0.813); N_eff/N 0.952; repeated records 1.36%; largest
    copy group 27;
  - ρ₀₀ 0.6999 ± 0.0029 against LO 0.6973. The 16 single-W parameters against LO: χ² 17.1/16 (top frame), 15.0/16
    (lab);
  - ρ₀₀ slope in C_tW 0.0612 ± 0.0006 (hadronic W), 0.0609 (leptonic), against the plan's +0.0608;
  - htj ≥ pT(W_had) on all events; lowest pT(q) 0.19 GeV (11.9% below 20), smallest ΔR(q,q′) 0.13 (1.6% below 0.4);
  - qq̄ singlet share 0.19 ± 0.03%;
  - CPU 1.00 s per written event (0.72–1.33 by chunk, Xeon E5-2670 v3), peak 735 MB, 2.34 kB per event.
- **Pilot 5.5** [M] (`S/physics/E{1,3}_compare.json`; nominal = the boosted pilot reweighted):
  - E1 against ctGRe_p1:
    - rate ratio 1.0038 ± 0.0021 (pull 1.8);
    - flow A share in the outer cos θ* bins +0.0184 ± 0.0032 and −0.0188 ± 0.0033 (5.7σ, 5.6σ). The plan expects
      0.017, the configuration-rule prediction is 0.015 (section "The analogue for C_tG"), so the difference is 0.4σ
      and 1.1σ;
    - ρ₀₀ pulls −0.5, −1.3; shape probabilities m_tt̄ 0.72, pT(t_had) 0.90, cos θ* 0.98.
    E1 still tests what the plan says: the shower effect of C_tG's colour-flow change under MadGraph's configuration
    rule, about 25% of which depends on the rule.
  - E3 against ctWRe_p1, with the width factor 1.404:
    - rate ratio 0.9995 ± 0.0021;
    - ρ₀₀ 0.7594 / 0.7695 (hadronic/leptonic W) against the SM's 0.7024 / 0.6975: +0.057 and +0.072, +0.064 on
      average;
    - against the reweighted nominal: pulls −1.2, +1.4;
    - top line-shape IQR 1.072 against 1.285 GeV (ratio 0.834; Γ ratio 1.114/1.32 = 0.844);
    - shape probabilities 0.96, 0.70, 0.45.
- **CP-odd null: the gg failure (C_tGIm, lab, χ² 34.9/16) was a wrong null, not a defect** (section "CP-odd
  null" below). The W filter makes the Im parameters of the leptonic W depend linearly on C_tGIm. The same value
  appears in two independent unfiltered samples once the filter is applied offline (pooled 6.6σ), and it is absent
  without the filter. The weights are exactly CP- and T-odd and equal MadGraph's. The SM events pass 72 symmetry
  tests. The correct nulls pass on the pilot:
  - T null: χ² 26.1/40 (top frame) and 38.5/40 (lab frame), four rows each;
  - gg CP null: 13.4/16 (top) and 15.5/16 (lab).
- **EFT-only N_eff/N of the nominal** (toggle off, `S/proj/eftneff_*.json`):
  - boosted pilot (100 500 events): all 86 hypotheses ≥ 0.257, SM 0.952. Twelve singlet four-quark ones lie between
    0.1 and 0.5: ctj1 ±1 0.26; cQj11, cQj31 0.35–0.39; cQu1, ctd1, ctu1 0.41–0.43. The other 74 are ≥ 0.5.
  - ctu1 at 0.098 on chunk 0 alone was one heavy event.
  - resolved chunk 0: all ≥ 0.847.
  - The nominal is usable (plan 4.5) for all 86 at the pilot size. The ratio can fall with sample size if the weights
    have a heavy tail; the production json is the final word.
- **Maxima scans** (`S/maxima/`):
  - Boosted: a 10× scan halves the overweight share (2.5% → 1.3%) at 4× the CPU. Recommendation: keep the default.
  - E3: the 10× scan costs no efficiency (1.90 against 1.94×10⁻³) and cuts the largest w/w_max from 58 to 7.3.
  - E1: the 10× scan is 3.9× more efficient, with overweight share 1.3% against 0.8%.
  - Option for E1/E3 production, the lead's choice; the pilots used the default.
- Batch use: 55.3 CPU-h finished of the 75 (`S/tools/cpu_used.py`), plus the running resolved chunk 1 (about 1.5).
  The CP-odd investigation used no batch (local, about 10 CPU-minutes).

## CP-odd null (2026-12-12): method card and result
Tools and outputs: `S/cpnull/` (`events.py`, `analyse.py`, `pool.py`, `collect.py`, `ewpred.py`, `sa_images.py`,
`plant_events.py`; `out_*.txt`). The repository's `cpoddNull.py` now computes the corrected nulls (frames `<frame>_T`
and `<frame>_CP`). It reproduces the numbers below on the pilot (`S/cpnull/vgBoosted_cpodd_TCP.txt`).

### Card
- *Definition.* For a CP-odd coefficient c (Im C_tG, Im C_tW), let a = (r(+1) − r(−1))/2 be the event's linear
  weight coefficient. The 16 single-W estimators f are the eight `joint.dualFunctions` parameters of the W⁺ and of
  the W⁻, each in its W rest frame (triads `top` and `lab`); both Ws are evaluated in every event, one of them
  hadronic. The slope is s = ⟨a f⟩ − ⟨a⟩⟨f⟩ over the selected events of one initial state, with the χ² of the slopes
  and their per-event covariance.
- *What the original null asserted.* All 16 slopes vanish, per W charge, in every frame. The argument was: no
  single-top polarisation linear in c in gg at LO, hence nothing for one W.
- *Derivation.* At tree level without absorptive parts, |M|² is invariant under naive T (all three-momenta
  reversed). The linear term of a CP-odd coefficient is CP-odd, so it is also T-odd: a(Tx) = a(CPx) = −a(x) event by
  event.
  - The beams are symmetric and the selections act on momenta only (htj, pT(W_had) > 180 GeV), so the selected SM
    sample is T-symmetric.
  - **T null.** For every T-even estimator (ρ₀₀, Re ρ₊₋, Re D, Δ, Re S) the slope is exactly zero: s = 0 for gg and
    for qq̄, each W charge, any frame and any such selection. Under T the triad's x and z axes and the fermion
    reverse and y is kept, so φ → −φ.
  - **The T-odd estimators (Im ρ₊₋, Im D, Im S) are not nulls in a selected sample.** In gg the spin-summed tt̄
    kinematics carry no CP-odd linear term, but the CP-odd, T-odd tt̄ spin correlation does. Integrating over the
    hadronic decay removes it, so without a selection on the hadronic side the leptonic W is unaffected. The W
    filter and the htj cut weight the hadronic W, and so the hadronic top's spin: through the spin correlation the
    leptonic top acquires a polarisation linear in c, normal to the production plane [I: the mechanism; the
    consequence is measured below].
    - That polarisation is T-odd. It appears in the Im parameters of the leptonic W in the lab frame.
    - It cannot be seen in the top frame, whose triad refers to q and k only [I].
    - The hadronic W's own parameters stay null, because nothing selects on the leptonic side.
  - **The lepton charge.** It decides which W is leptonic, so the effect sits in the W⁻ parameters for ℓ⁻ events and
    in the W⁺ ones for ℓ⁺ events.
  - **gg CP null.** The gg initial state and the selection (on the hadronic W of either charge) are CP-symmetric. A
    CP-odd a therefore gives s(f) = −s(f∘CP), and s(f + f∘CP) = 0, where f∘CP of a W⁺ parameter is η times the same
    parameter of the W⁻. The harmonic parities under (θ, φ) → (π − θ, π − φ) give η = (+, +, −, +, −, −, −, +) for
    the eight parameters; `test_ttspin.test_images` asserts this. That makes 8 null combinations, per frame.
  - **pp → qq̄ is not CP-symmetric.** The quark carries the larger momentum fraction, so qq̄ has the T null only.
  - **Answer to the question.** Per W charge in the lab frame only the T-even parameters are null. For the T-odd
    ones, only the CP-symmetrised combination is null, and only in gg.
- *Prediction.* The T null and the gg CP null are consistent with zero in every sample. The original 16-parameter
  null is:
  - consistent with zero in unfiltered samples;
  - not consistent in filtered ones, in the T-odd parameters of the leptonic W only, mirrored between ℓ⁺ and ℓ⁻
    events;
  - at the same value in every sample with the same filter.
- *Validation.*
  - (a) The weights: MadGraph standalone on the event, its CP image and its T image.
  - (b) The SM events: T and CP symmetry of the unweighted means.
  - (c) The split by lepton charge.
  - (d) Unfiltered samples, and those samples with the filter applied offline (an independent recovery).
  - (e) Copy groups.
  - (f) The earlier samples.
  - (g) Look-elsewhere.
  - Planted defects:
    - a sign flip of a on ℓ⁺ events;
    - a 4σ CP-even term injected into a;
    - a T-asymmetric decay-angle sampling.
- *Reuse.* `ttspin.kinematics`, `frameTriads`, `joint.dualFunctions`, `cpoddNull.moments`/`slopeCov`,
  `smeftStandalone`; new `ttspin.images` (the CP and T images).
- *Cost.* Local only: about 10 CPU-minutes, no batch.

### Result [M]
- **(a) Weights.** On 400 events of `vgBoosted_0` (342 gg, 58 qq̄), with the standalone at top width 10⁻⁶:
  - stored a = MadGraph a within 3.4×10⁻⁸;
  - gg: a(CPx) = a(Tx) = −a(x) within 6×10⁻¹⁰, rms a 0.084 (C_tGIm) and 0.036 (C_tWIm);
  - qq̄: CP within 3×10⁻¹⁰; T within 5×10⁻⁶ (the Z width);
  - the CP-even part e = (r(+1) + r(−1))/2 − 1 is invariant under both images to the same precision. The weights are
    exact and exactly odd, and they need no correction.
- **(c) Split.** On the boosted pilot, gg, C_tGIm, lab frame: Im S of the leptonic W is −15.1 ± 3.4 (×10⁻⁴) in ℓ⁻
  events (W⁻) and +14.4 ± 3.4 in ℓ⁺ events (W⁺), the CP mirror (η = +1).
  - Leptonic W, T-odd parameters: χ² 21.0/3 and 21.2/3.
  - Leptonic W, T-even parameters: 9.8/5 and 3.4/5.
  - Hadronic W: 3.8/8 and 7.4/8.
  - Top frame: every split row passes (all p ≥ 0.31).
- **(d) Filter, the decisive test.** CP-odd, T-odd part (f − f∘CP)/2 of C_tGIm, lab frame, gg; Im S combination
  (×10⁻⁴):

  | sample | no filter | pT(W_had) > 180 GeV |
  |---|---|---|
  | old 940k (vibegraph, WP6) | −0.64 ± 0.46 | **+7.90 ± 2.0 (3.9σ, filter offline)** |
  | vg_checks inclusive 460k | +0.35 ± 0.7 | **+8.36 ± 2.9 (2.9σ, filter offline)** |
  | resolved pilot chunk 0 (25k) | +7.2 ± 2.9 | — |
  | boosted pilot (100k) | — | **+7.93 ± 1.8 (4.4σ)** |
  | pooled | −0.19 ± 0.38 (χ² 0.8/3) | **+8.02 ± 1.21 (6.6σ; χ² 44.2/3)** |

  - Three independent samples with the filter agree; the unfiltered ones are at zero.
  - The same pattern holds for C_tWIm, smaller: pooled with the filter Im S +1.84 ± 0.50 (3.7σ); without it χ²
    0.9/3.
  - With the filter, qq̄ C_tWIm shows it in the top frame (CP-odd Im S combination +27.3 ± 3.3 boosted, +28.8 old,
    +28.8 inclusive, all ≥ 4.7σ), far above the EW prediction (below). It is QCD qq̄ through the filter.
- **The corrected nulls on the pilot** (`cpoddNull.py`):

  | row | T null (/10) | gg CP null (/8) |
  |---|---|---|
  | C_tGIm, gg, top / lab | 5.0 / 11.6 | 5.8 / 11.3 |
  | C_tWIm, gg, top / lab | 8.4 / 5.9 | 7.6 / 4.2 |
  | C_tGIm, qq̄, top / lab | 7.8 / 15.3 | not a null |
  | C_tWIm, qq̄, top / lab | 4.9 / 5.6 | not a null |

  - Totals: T 26.1/40 (top) and 38.5/40 (lab); CP 13.4/16 and 15.5/16.
  - The original failure's Re D of the W⁻ (−2.8σ) is a T-even parameter. It is part of the lab T null (p 0.31),
    and pooled over the four samples it is −0.5σ.
- **(b) SM events.** Every sample passes:
  - tests: ⟨(f − f∘T)/2⟩ per lepton charge and ⟨(f − f∘CP)/2⟩, unweighted by any EFT, in gg and qq̄, both frames;
  - samples: boosted, resolved, inclusive, old 940k, E1, E3;
  - 72 tests: 2 below p 0.01 against 0.72 expected (P 0.16), Fisher p 0.26, KS p 0.69. The lowest is the resolved
    chunk's gg lab ℓ⁺ row (p 0.002, Im D of the hadronic W⁻ at −3.8σ); the inclusive sample, in the same phase space
    with 19× the events, gives −0.9σ there.
- **(e) Copy groups.** They make up 0.61% of the records and 1.7% of the weight (largest M 27). For C_tGIm, lab, gg,
  the χ² is:
  - collapse on: 34.9;
  - collapse off (copies counted as independent): 36.1;
  - single records only: 34.8;
  - copy groups only: 17.8/16.

  Not involved.
- **(f) The earlier 2.8σ.** It was C_tWIm, gg, top frame of the vg_checks inclusive sample (original null 33.2/16).
  It is a different coefficient, frame and set of parameters from today's failure, so not a repeat.
  - In the corrected nulls it is the inclusive T null of C_tWIm top, 25.0/10 (p 0.005; Re ρ₊₋ of the W⁺ −3.0σ), and
    its CP null 19.1/8.
  - Pooled with the old, resolved and boosted samples: T null 13.1/10 (p 0.22), CP null 13.3/8 (p 0.10).
  - The old sample (2× the gg events, same phase space) gives 10.5/10. A real effect of the inclusive size would
    give about 40 there.
- **(g) Look-elsewhere.** Over the independent samples (boosted, resolved, inclusive, old, qq̄-only, EW-only; E1 and
  E3 for the SM tests):
  - T null: 38 tests, 1 below 0.01 (0.38 expected), Fisher p 0.47, KS p 0.64;
  - gg CP null: 16 tests, none below 0.01, Fisher p 0.37;
  - SM tests: 72, as in (b);
  - original 16-parameter rows: 38 tests, 8 below 0.01, all of them the filter effect or electroweak qq̄;
  - on top of these, the 2026-12-10 checks quoted about 40 χ² values.
  - The test statistics of one sample are correlated across frames, so the combinations are indicative.
- **Planted defects** (boosted pilot):
  - a → −a on ℓ⁺ events: gg CP null C_tGIm lab 11.3 → 18.6 (p 0.017), C_tWIm lab 4.2 → 20.7, qq̄ C_tWIm top 8.8 →
    77.6. The T null is unchanged, correctly: the flipped weight is still T-odd.
  - A 4σ CP-even or T-even term ε(g − ⟨g⟩) injected into a: the targeted slope moves by the injected amount in
    every row, and the χ² rises:
    - CP null 5.8 → 32.3 and 11.3 → 38.7;
    - T null 5.0 → 24.0 and 11.6 → 50.5;
    - ≥ 20 in all 16 rows.
  - The SM events reweighted by 1 + ε Im S(W⁻, lab), a T-asymmetric decay-angle sampling at 4σ: the SM test catches
    it (5.2σ, χ² 7.3 → 33.9/6). The weighted nulls do not move (11.6 → 11.0).
- **qq̄ C_tWIm with the EW subtraction** (`ewpred.py`). The EW prediction for this pilot takes the unfiltered
  vg_checks samples with the filter applied offline: f_EW = 0.00622 after the filter, against 0.00554 without it.
  - Lab frame: χ² 48.8/16 against zero, 11.9/16 (p 0.75) against the prediction.
  - Top frame: 82.8 → 101.5/16. The QCD-through-filter effect of (d) is not electroweak. The T null (4.9/10,
    5.6/10) is the qq̄ test.

### Verdict and what it changes
- **Wrong null.** The original null fails because the filter is applied to the hadronic W. Neither the weights nor
  the events are at fault. The correct nulls are the T null (gg and qq̄) and the gg CP null, now in `cpoddNull.py`.
  The weights need no correction, and the production need not wait for this.
- **The CP-odd nulls hardly test vibegraph's decay-angle sampling** (planted defect above). The plan's sentence
  "the production nominal tests it at no cost (4.5, CP-odd null)" is wrong. The direct tests are:
  - the SM T/CP symmetry tests of (b) (T-odd and CP-odd defects);
  - the single-W parameters against LO (17.1/16 and 15.0/16 on the pilot), for CP-even and T-even defects.
- **Plan 4.5 stopping rule** (the lead's or the user's decision; proposal). At 4M the original 16-parameter gg row
  would fail with certainty, χ² about 16 + 40 × 19. Replace it by:
  - the T-null total over its 8 rows (gg and qq̄, 80 degrees of freedom) and the CP-null total over its 4 gg rows
    (32) at p < 0.01;
  - any single one of these 12 rows at p < 0.001;
  - the SM symmetry tests at p < 0.001 per test.

  False alarms come to about 5% in all. (the lead submits; `gen/submit_vg.py <card dir> <tag> --production`, outdir
`root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-lhe/<tag>`)
Check `eosquota -g lpcpfnano` before each sample: 96.2% used (13 TB free) on 2026-12-12. Chunk C uses seed seed0 + C.
The pilot chunks are the first production chunks.

| Sample | Cards | Records per job | Events per job | Jobs (after the pilots) | --chunk0 | --seed0 | Memory | CPU-h | Storage |
|---|---|---|---|---|---|---|---|---|---|
| boosted 4M | `S/cards/boosted` | 5000 | 4020 | 970 | 25 | 100000 | 1000 MB | ≈ 1110 (1.0 s per event; jobs 0.9–1.5 h) | 9.4 GB |
| resolved 4M | `S/cards/resolved` | 25000 | 24 920 | 159 | 2 | 200000 | 1000 MB | ≈ 245 (0.22 s per event; 1.5 h per job) | 9.3 GB |
| E1 per 100k | `S/cards/E1` | 60000 | 48 900 | 2 per 100k | 2 | 500000 | 200 MB | ≈ 5.6 (0.20 s) | 0.04 GB (431 B per event) |
| E3 per 100k | `S/cards/E3` | 60000 | 48 650 | 2 per 100k | 2 | 300000 | 200 MB | ≈ 1.1 (0.04 s) | 0.04 GB |

Memory comes from the measured peaks: 735 MB (boosted, resolved; lheTruth) and 118 MB (E1, E3). Exclude node
cmswn2269 (as the pilots did). The boosted and resolved CPU far exceeds the 75 CPU-h of this work package: it is the
production budget of the plan, the lead's to approve.

Flow weight (after the code review): steps 1–4 of the card ("production steps"), writing new files next to the
existing ones. Cost: 0.03 CPU-h per 4M sample for the generation-point weight and about 1.5 CPU-h for the 86 p_true(h).

qq̄ singlet pair shower (Pythia; the per-event seeding of `vpolgen --seed-replica` makes O and S shower alike):
`python3 submit_shower.py P0 --lhe $EOS/vgQQS/vgQQSO_{0..45}.lhe.gz --name qqSO_P0 --seed-replica 0 --records --dest
<EOS dir>`, and the same with `vgQQSS_` and `--name qqSS_P0`. The job seed depends on card, chunk, part and
`--seed-offset` only, so the two names get the same seeds. The analysis takes S where u < p, else O, from
`vgQQSO_<C>_flow.npz` (V1–V4 passed: ⟨p⟩ 0.3977 ± 0.0006 against 1 − σ_QCD/σ = 0.3937 ± 0.0022, closure
9×10⁻¹⁶, a rerun is byte-identical, a swapped pair is refused).

## Checks so far
| Check | Known answer / criterion | Result [M] | Planted defect → result |
|---|---|---|---|
| scale, PDF, α_s weights vs LHAPDF (`checkLheWeights.py syst`), 100 events of an inclusive file with the 211 weights (`vg_checks/cost/bench_out/bench/syst_sys_eft86x_300.lhe.gz`, the production cards of `resolved`) | ≤ 10⁻⁶ | 4.4×10⁻⁸ (20 700 comparisons, all four kinds) | member index +1: 1.48; central α_s for every member: 0.039 |
| same, E2 chunk 0 (83 events, `--every 200`; the E samples carry vibegraph's default 147 weights of the generation set) | ≤ 10⁻⁶ | 4.0×10⁻⁸ | — |
| Hessian PDF+α_s uncertainty, own formula vs LHAPDF `uncertainty` (`hessian`, unit test on all three sets) | ≤ 10⁻⁷ relative | 4.4×10⁻⁹ | replica formula: −0.87 relative |
| same vs MadGraph 3.6.4 systematics module on the same 300-event file (3 digits printed) | within rounding | NNPDF3.1 +2.648/−2.586 % (MG 2.65/2.59), NNPDF4.0 +1.414/−1.583 (1.41/1.58), PDF4LHC21 +2.450/−1.956 (2.45/1.96): all within rounding | replica: 0.354 % against 2.65, flagged |
| 86 EFT ratios vs MadGraph standalone, top width 0 (`eft`), 50 events | ≤ 10⁻⁶ | 6.7×10⁻⁸ | physical width 1.32: 9.2×10⁻⁴ (43 hypotheses above 10⁻⁶); two labels swapped: 3.3; NP=0 grid: 10.7 (all 86) |
| E product check: in-run `sm` weight vs full-model standalone at the generation point (`eft --point c=1`), 50 events per grid (`S/planted/planted_e.txt`) | ≤ 10⁻⁶ | E1 4.0×10⁻⁸, E2 3.8×10⁻⁸, E3 4.1×10⁻⁸; E2 chunk 0 (166 events): 4.0×10⁻⁸ | NP=0 grid: 0.34, 0.40, 0.47; coefficient 0.5: 0.20, 2.80, 0.27 |
| copy groups as bootstrap units (unit test: 120 experiments, every event written twice) | group ids: error = spread; record ids: error × √2 = spread | passes | — (the record-id case is the planted one) |
| line order (`lheChain.py --order`), E2 chunk 0 | every top W-first | 33 176 W-first, 0 b-first | b-first record: refused by the pass, counted by `--order` (unit test) |
| htj ≥ pT(W_had), E2 chunk 0 | 0 violations | 0 of 16 588 | — |
| W quarks reach below the decay cuts, E2 chunk 0 | lowest pT(q) < 20, ΔR(q,q′) < 0.4 | 0.34 GeV (12.5% below 20), 0.055 (3.7% below 0.4) | `cut_decays = T` (400 events, `S/planted/cutdecays`): 20.09 GeV and 0.410, no event below |
| ρ₀₀ slope in C_tW | +0.0608 | not yet (needs the nominal) | NP=0 grid: slope exactly 0 (`cutdecays` sample) |

## Measured so far
- Integrations (vibegraph `integrate`, target 0.2%):

  | Grid | σ (pb) | predicted unweighting efficiency | CPU | where |
  |---|---|---|---|---|
  | resolved (0.2%) | 161.32 ± 0.29 | 8.50×10⁻³ | 0.60 h, 4 threads | condor 86808187 |
  | resolved, used: the 0.5% grid of the same cards (`vg_checks/grids/out_syst`, identical cards checked) | 161.53 ± 0.34 | 2.47×10⁻² | — | existing |
  | E1 ctGRe = 1 | 11.614 ± 0.022 | 5.57×10⁻⁴ | 165 s | login node |
  | E2 cQj11 = 1 | 15.969 ± 0.031 | 2.65×10⁻³ | 151 s | login node |
  | E3 ctWRe = 1, Γ_t 1.114 | 14.578 ± 0.027 | 1.94×10⁻³ | 132 s | login node |
  | boosted (EFT model) | running | | about 6 h expected | condor 86808186 |

  Decision: the resolved sample uses the 0.5% grid, whose efficiency is 2.9 times higher (the unweighting is exact
  either way; σ agrees, 0.6σ).
- E2 chunk 0 (condor 86808265, seed 400000, 20 000 generated, `EOS/vgE2/vgE2_0.lhe.gz`): pass fraction 0.829,
  σ after the filter 13.24 ± 0.10 pb, repeated records 1.5%, N_eff/N 0.81 (the largest copy group 59 records; a 10× larger
  maxima scan halves the overweight share but costs 4× in efficiency, `S/maxima/summary.txt`), 1.41 kB per kept
  event (gzipped), peak memory 170 MB (lheTruth), generation 354 s.
- Batch use: 0.70 CPU-h finished (resolved grid 0.60, E2 chunk 0 0.10); the boosted grid running.

## Event-id format and collapsed copy groups (fixed; read by the shower writers)
**Changed 2026-12-11 (user decision): the LHE files are collapsed.** vibegraph writes an overweight event as M
identical consecutive records (`#vibegraph copy K of M` on the 2nd…Mth). The LHE pass
(`analysis/studies/vpol/lheChain.py`) writes ONE record per such group, with every absolute weight multiplied by M:
XWGTUP, every `<wgt>` of `<rwgt>` (EFT hypotheses and, in the nominal samples, the scale/PDF/α_s weights: all are
absolute in vibegraph's files, e.g. `sm`/XWGTUP is the in-run ratio) and `<totfact>` of `<mgrwt>` (the absolute
factor MadGraph's systematics module rebuilds weights from). Every weight ratio of the record therefore equals that
of each copy, and Σw and Σw·x over a file are unchanged. vibegraph's `#vibegraph copy` line is dropped. The file
stays IDWTUP = −4 (weighted); the event weights are no longer all equal, so **the mean weight of a file is not its
cross section**: the normalisation is the pass's `<sample>_<C>_lhe.json` (`sigma_pb`, `sum_w`).

The pass writes, in every event it keeps, two lines directly after the last particle line (before `<mgrwt>` and
`<rwgt>`):

```
<event num> N </event num>
#lheid C I G K M
```
- `C` LHE chunk (0-based; one chunk = one generation job = one file `<sample>_<C>.lhe.gz`), `I` index of the event in
  that chunk file (0-based, counting the events written, i.e. after the filter and the collapse), `N = 100000·C + I`
  (an int32 for C ≤ 21473, I < 100000).
- `M` the multiplicity of the collapsed group (bookkeeping only: the weight already carries it; 1 for an ordinary
  event). `G` and `K` are kept so that the five-field parsers stay valid and are always `G = I`, `K = 1`.
- Statistical power is tracked by the weights: N_eff = (Σw)²/Σw², reported per file in the json (`neff`,
  `neff_over_n`); every event is an independent draw (the bootstrap unit is the event).
- **Pythia**: `info.getEventComments()` contains the `#lheid` line (seen with Pythia 8.317's LHEF reader; the
  `<event num>` line is consumed by the reader and does not appear in the comments).
- **Herwig 7.3.0p1**: `set /Herwig/EventHandlers/LesHouchesHandler:EventNumbering LHE` makes ThePEG take `N` from
  the `<event num>` line as the event number, which the HepMC file carries (`E N ...`). Herwig does not carry the
  `#lheid` comment: C and I follow from N, and the copy group from the LHE pass's record of the chunk (below),
  joined by (C, I). Without the switch the HepMC number is Herwig's own counter, which drifts when Herwig drops an
  event.
- Probe [M]: `scratch_claude/prod_lhe/probe_evid/` (5 vibegraph events with these lines; Pythia via the LCG_109
  Python bindings, Herwig 7.3.0p1 with `herwigLHE.in` plus the switch: HepMC numbers 9001–9005 as written, the 212
  weights still read).
- Per chunk the pass also writes `<sample>_<C>_lhe.json` (counts for the normalisation) and the record of every
  kept event `<sample>_<C>_ids.npz` (`index`, `ncopies` = M, `genIndex` = position of the group's first record in
  vibegraph's unfiltered output; `group` = `index` and `copy` = 1 kept for compatibility).
- The shower writers should take the event weight from XWGTUP (Pythia: the LHEF event weight; Herwig with
  `WeightOption VarNegWeight`). Whether each program's per-event weight stays proportional to XWGTUP on a file with
  unequal weights is checked below ("Collapsed files in Pythia and Herwig").

## Method card (design check closed 2026-12-11, all 7 items): the colour-singlet cross-check sample
User decisions (2026-12-11, relayed by the lead): E2 is dropped as a 4M tier-1 sample; in its place a small qq̄
sample at C_Qj11 = 1, showered as a pair with the same per-event seed. Design check:
`reviews/20261211-colour-singlet-crosscheck.md` (round 1: 7 items; this card is the revision, round 2). Lead's
decisions in round 1: the pair is all-octet O and all-singlet S (item 3), V5 gets a shower-level known answer
(item 2), V1 a per-event closure (item 4), the seed function below (item 6). No code before the reviewer closes the
items.

- **Purpose.** The effect, in Pythia, of the colour-singlet flow that a colour-singlet four-quark operator gives the
  qq̄ events and that vibegraph (and MadGraph, below) never writes: on E2 chunk 0 the qq̄ events are written singlet
  in 0.23 ± 0.07% although the singlet state carries about 40% of their |M|² [M]. Herwig enters only through V5 (no
  per-event reseeding in our ThePEG setup, so no Herwig pair).
- **Sample.** qq̄ → tt̄ → (ℓν b)(qq̄′ b) only, initial states u ū, d d̄, s s̄, c c̄ in both orders (C_Qj11 acts on the
  first two generations in topU3l: on E2 chunk 0 the mean in-run `sm` weight is 0.559 for uū, 0.655 dd̄, 0.787 ss̄,
  0.708 cc̄ [M]). The proton of these cards has no b (0 bb̄ events of 4 316 qq̄ in E2 chunk 0 [M]); the pass refuses a
  b-initiated event. E2's model, restriction and run card otherwise (C_Qj11 = 1, NP ≤ 1, Γ_t as in E2, no systematics
  weights), the boosted LHE filter (pT(W_had) > 180 GeV), 400k passing events, collapsed copy groups (event weights).
  Chunks of the final production configuration, seeds 600000 + C, fewer than 100 chunks.
- **Definition of the probability.** With the decays colour-blind, the colour-summed |M|² of qq̄ → tt̄ splits over
  the two s-channel colour states: octet M₈ = gluon exchange, singlet M₁ = A_γ + A_Z + c A_contact. Octet and
  singlet do not interfere after the colour sum (Tr Tᵃ = 0), so at tree level exactly
  p = |M₁|²/|M|² = 1 − |M₈|²/|M|²,
  and |M₁|² contains the electroweak singlet exchange, the operator and their interference. Per event:
  **p = 1 − |M_QCD|²/|M(c)|²**, both colour- and helicity-summed squared matrix elements of the full 2 → 6 process
  on the record's momenta and the record's α_s (AQCDUP): |M_QCD|² from a MadGraph standalone with the production
  restricted to QCD (`QED=0`, NP = 0, same decay chain, widths and parameters), |M(c)|² from the full-model standalone
  the E product check already uses (it reproduces the stored `sm` ratio to 4×10⁻⁸ [M]). For a hypothesis c′,
  p(c′) = 1 − |M_QCD|²/|M(c′)|² = 1 − (|M_QCD|²/|M(c)|²)·w(c)/w(c′). The singlet share above the electroweak one
  is (c²|A_c|² + 2c Re A_EW*A_c)/|M(c)|²: c = 1 is near the largest effect; at a physical point it is smaller,
  roughly by c² unless the electroweak interference dominates. This is stated wherever the result is quoted.
- **Colour tags** (both conventions read from E2 chunk 0's collapsed file, 4 211 qq̄ events: 4 201 octet, 10
  singlet, no other pattern [M, `S/tools/tag_tally.py`]):

  | | q | q̄ | t, b from t | t̄, b̄ from t̄ | W quarks |
  |---|---|---|---|---|---|
  | octet (O) | (503, 0) | (0, 501) | (503, 0) | (0, 501) | (502, 0), (0, 502) |
  | singlet (S) | (501, 0) | (0, 501) | (503, 0) | (0, 503) | (502, 0), (0, 502) |

  The tags belong to the particle, not to the beam side (q̄ from the +z beam carries the same tags). Colourless lines
  untouched.
- **Files O and S.** One run of the pass writes `<sample>O_<C>.lhe.gz` and `<sample>S_<C>.lhe.gz`: every event is
  rewritten in both by the same code (O is not a copy of the input), with the same header, event order,
  `<event num>`, `#lheid`, weights, `<mgrwt>` and `<rwgt>`; the two differ only in the ICOLUP of the q, t̄ and b̄
  lines. The pass stores per event p, the draw u and the input flow (`flowP`, `flowU`, `flowIn`) in
  `<sample>_<C>_ids.npz`, and verifies per chunk that O and S differ in exactly those columns of every event and
  nowhere else. For an input event already singlet (vibegraph's 0.2%) S equals the input byte for byte; for an
  octet one O equals the input byte for byte; the showered events are then identical to a shower of the input with
  the same per-event seed.
- **Per-event seed (Pythia, implemented by the writer-format agent).** seed(N, r) = 1 + 10⁷·r + N, with N =
  100000·C + I the LHE id (C < 100, I < 100000, so N < 10⁷) and r ∈ {0, …, 89} the replica index (r = 0 the pair; a
  reshowered replica takes the next r). Injective over (r, N) and within Pythia's `Random:seed` range [1, 9×10⁸]; the
  function refuses N ≥ 10⁷ or r ≥ 90. O and S events with the same N use the same seed by design.
- **The flow draw.** u = `numpy.random.default_rng([S_flow, C, I]).random()` for event I of chunk C (S_flow a fixed
  seed of the sample): the event is singlet if u < p. It depends only on the event id, not on the file order or the
  chunk splitting, and is reproducible.
- **Estimators** (analysis of the showered pair; X an observable per event, w the event weight):
  - the drawn sample at c = 1, a physical sample by itself: X_drawn = X_S if u < p, else X_O;
  - the flow effect against vibegraph's flow (A = O, or S for its 0.2% singlet events): Δ_draw = Σ w (X_drawn −
    X_A)/Σ w;
  - the lower-variance estimator: Δ_p = Σ w (p − s_A)(X_S − X_O)/Σ w, s_A = 1 for an input singlet event, else 0;
  - any other point c′: p(c′) and w(c′) in place of p and w (no importance weights on the flow needed).
  - Errors: bootstrap over events (each event an independent draw). The variance ratio Var Δ_draw / Var Δ_p is
    ⟨p⟩/⟨p²⟩ (w²-weighted, for D = X_S − X_O independent of p); 1/⟨p⟩ is only its upper bound. On E2 chunk 0's qq̄
    events with p ≈ 1 − r_sm(1 − 0.014): ⟨p⟩ = 0.407, ⟨p²⟩ = 0.314, ratio 1.30 weighted by w and 1.11 by w², against
    the bound 2.46 [M on E2 records, the approximate p]: p is nearly binary (0.013 to 1.000), so the variant gains
    only 5–15% in error.
  - The B − A difference contains, besides the contact term, the change of rule for the electroweak singlet part:
    about 0.6 × 1.4% ≈ 0.8% of the qq̄ events singlet from it against A's 0.2%, about 1.5% of the changed events.
- **Resolution** [I, the plan's error scale: σ ≈ 0.006 for an unpaired ρ₀₀ difference at 4M, i.e. 8.5 per event].
  The showers of a changed event diverge at the first emission, so the pair is unpaired there. N_eff/N of the qq̄
  events was 0.56 in E2 chunk 0 [M] (0.82 for all its events): the qq̄-only sample's own value is measured by its
  pilot chunk. σ(Δ ρ₀₀) on the qq̄ events at c = 1:

  | N_eff/N | Δ_draw | Δ_p |
  |---|---|---|
  | 0.56 | 0.016 | 0.014 |
  | 0.82 | 0.013 | 0.012 |

  So 400k resolves a flow effect on ρ₀₀ in qq̄ only above about 0.04–0.05 (3σ); on the full boosted sample (qq̄ 26%
  of the weight in E2) that is 0.010–0.013. Seeing 0.01 in qq̄ at 3σ needs about 5–7.5M events with Δ_p (2σ: 2.3–3.3M) and about 9M with Δ_draw. What
  400k can show: the effects on central soft activity (multiplicity and Σp_T between the beams and the tops), the
  top-jet and W-jet masses and their tails, where the flow acts directly and relative effects of several percent are
  expected [I]; for ρ₀₀ it gives an upper bound.
- **1/N_c caveat.** The shower reads a leading-colour flow. p is the exact colour-state probability; mapping the
  octet state (c₁ − c₂/N_c in the flow basis) to the octet flow drops 1/N_c² of its norm, as every leading-colour
  shower does. The ratio of MadGraph's flow amplitudes |J_singlet|²/Σ|J|² is not the state probability: it is 0.057
  already at c = 0 and 0.414 at c = 1 on E2's uū [M].
- **Prediction.**
  (1) ⟨p⟩ (event-weighted) ≈ 0.41 [I; 0.407 on E2's qq̄ with the approximate p];
  (2) the singlet share of the drawn sample equals ⟨p⟩ within its binomial error: a test of the draw, not of p;
  (3) O equals the input on every input-octet event and S on every input-singlet event, byte for byte, and their
  Pythia showers equal those of the input with the same per-event seed, event by event and in every quantity
  (fails on: a different order, a tag difference outside the rewritten lines, a seed not taken from the event id,
  state carried from one event to the next);
  (4) the flow effect: size unknown [I]; the singlet flow removes the colour connection between beams and tops (an
  initial-state q–q̄ dipole as in Drell–Yan and a t–t̄ final-state dipole), so less central soft activity is expected
  in S; the W-jet observables should move less than the top-jet ones.
- **Validation** (before the production; each seen to fail on its planted defect):
  (V1) *known answer at c = 1 and per-event closure*. ⟨p⟩ after the W filter equals 1 − σ_QCD/σ(c), both from
  independent vibegraph samples (σ_QCD from a 20k-event sample of the QCD-only production through the same filter),
  test sample about 30k events for an error ≤ 0.002. Per event: |M_QCD|² + |M_EW|² = |M_SM|² within 10⁻⁶ relative
  (M_EW the pure-EW production standalone, M_SM the full model at c = 0), and 0 ≤ p ≤ 1. Planted: p from the wrong
  weight (|M(c′)|² at C_Qj11 = 2: ⟨p⟩ ≈ 0.7); |M_SM|² in place of |M_QCD|² (closure fails on every event, ⟨p⟩ shifts
  by −0.008); the QCD-only standalone at a fixed α_s(m_Z) instead of AQCDUP (closure fails).
  (V2) *limiting case c = 0*: on SM qq̄ events (the qqS cards at C_Qj11 = 0, same filter) p = ε = |M_EW|²/|M_SM|²,
  and ⟨p⟩ equals 1 − σ_QCD/σ_SM after the filter, from the independent QCD-only and SM samples. Not vibegraph's
  written SM share: measured on 400k SM 2 → 2 qq̄ → tt̄ events (13.6 TeV, no cuts; `S/ewflow/`), the written singlet
  share is 0.125 ± 0.006% against ⟨p⟩ = 0.662 ± 0.001%, and it follows MadGraph's configuration rule evaluated
  exactly (AMP2 without the colour sums 9 and 2 and without the γ–Z interference, which is −37% of |M_EW|²): χ² 8.6
  for 10 bins of p, against 97.8 for the colour factors alone [M] (developer note, point 2).
  (V3) *round trips of the rewrite* on the generator's own events (E2 chunk 0 and a pure-EW qq̄ sample, where every
  event is generator-singlet): every generator-singlet event rewritten to S, and every generator-octet event to O,
  is byte-identical to the input; octet → singlet → octet and singlet → octet → singlet are byte-identical to the
  input; the tag balance (each tag once as a colour and once as an anticolour, incoming lines reversed, t and t̄
  carrying their b's tags) holds on every written event. Planted: t and t̄ tags swapped (t (0, 503), t̄ (503, 0)):
  all three fail.
  (V4) *pairing*: O and S equal in count, order, ids, weights and every non-colour byte (planted: two events swapped
  in S, caught by the pass's check and by prediction (3) after the shower); rerunning the pass gives byte-identical
  files; another S_flow gives a different draw with the same singlet share within errors.
  (V5) *the shower uses the connection* (known answer with MPI and colour reconnection off,
  `PartonLevel:MPI = off`, `ColourReconnection:reconnect = off`, 1 000 events of O and S each).
  Pythia: in every S event the b and b̄ from the top decays end in one string that contains no beam-remnant parton;
  in every O event each of them ends in a string with a beam-remnant parton. Herwig (UE off): the colour partner of
  each top progenitor is the other top in S and an incoming parton in O, or equivalently in the cluster record the
  b and b̄ chains reach no beam-remnant cluster in S. Planted: S written with O's tags on the rewritten events, and S
  with t̄ connected to the incoming q (balanced but wrong): both must fail. Needed from the writer-format agent: per
  showered event the string (Pythia) each of the two top-decay b quarks ends in and whether that string contains a
  beam-remnant parton; for Herwig the colour partner of each top progenitor (or the cluster ancestry of the b
  quarks). Reader level, done: Pythia keeps the singlet tags of vibegraph's own 10 singlet events in its process
  record, and Herwig's HepMC hard vertex carries them (t colour code = t̄ anticolour code, incoming q and q̄ sharing
  their own); 30 events, no errors [M, `S/singlet_shower/`].
- **Reuse.** `lheChain.py` (the pass; new option writing O and S), `smeftStandalone.py` (standalones on records), a
  new module `analysis/studies/vpol/colourFlow.py` (p, draw, tag rewrite, O/S check) with its test.
- **Size and cost (estimate [I]).** About 150 lines of library (tag rewrite 50, p and draw 40, O/S writing and check
  60) and 150 lines of tests; two MadGraph standalone builds (QCD-only and pure-EW production; minutes). CPU:
  generation of 400k passing qq̄ events at E2's 0.021 s per passing event: about 2.5 CPU-h (the qq̄-only efficiency is
  measured by the pilot chunk); three standalone evaluations per event (QCD, EW, full), about 1 ms each [I]: 0.3
  CPU-h; the Pythia shower of both files: twice the per-event shower cost of 400k events. Storage: 2 × 400k × 1.4 kB
  = 1.1 GB on group EOS.

### The analogue for C_tG (gg → tt̄), separately
- The four-point ggtt̄ vertex of the chromo-dipole operator comes from the non-abelian part of G^A_μν, colour
  f^{abc}T^c = −i[Tᵃ, Tᵇ], the same as the s-channel gluon diagram, which already spans both leading-colour flows.
  Unlike the four-quark singlet operator it adds no colour state that the three-point diagrams lack. In vibegraph's
  rule the contact amplitude does enter the JAMPs and hence the flow draw; it is only absent from the configuration
  weights (AMP2).
- Emulated on E2's SM-kinematics gg events at C_tG = 1: adding the contact diagram to the configuration weights moves
  the flow fractions by less than 3×10⁻⁴ in every cos θ* bin [M, `S/tools/flowpred.py`, `S/flowpred_E2gg.json`].
  No fix is needed for this mechanism.
- **The operator's flow shift depends on the flow rule** (same output, most backward cos θ* bin, flow A share):
  MadGraph's configuration rule 0.0702 → 0.0850 from C_tG = 0 to 1 (shift 0.015); the pure leading-colour rule
  0.0417 → 0.0609 (shift 0.019); the SM baselines of the two rules differ by 0.028 [M]. So E1 measures the shower
  effect of the operator's flow change under MadGraph's configuration rule, with a rule dependence of about 25% of
  that change; the baseline cancels in E1 minus the nominal (same rule), its size does not.
- A fix outside the generator is tractable (per event the two JAMPs from a patched standalone, `S/tools/mg_dump.py`,
  and a redraw ∝ |J_f|²) but it would replace the configuration-based rule in the SM as well (0.042 and 0.959 in the
  extreme bins against the written 0.067 and 0.929 [M]), so E1 would differ from the nominal by the rule rather than
  by the physics. Not recommended.

## Method card (design check round 1: 5 minor, 1 nit; this is the revision): the flow-correction weight of qq̄ events
User decision (2026-12-11, relayed by the lead): extra per-event weights that correct the colour-flow label of
qq̄-initiated events, stored separately so that the correction can be switched on and off; the default event weight
stays untouched. Applies to the nominal samples (boosted, resolved) and to E1 and E3. Design check:
`reviews/20261211-flow-correction-weight.md`. No production use before it closes.

- **What it corrects.** vibegraph draws a qq̄ event's colour flow by MadGraph's configuration rule: first a
  configuration ∝ its AMP2, then a flow among those the configuration reaches at leading colour. The γ and Z
  configurations reach only the singlet flow (q–q̄ and t–t̄ connected); the gluon configuration reaches only the octet
  flow. At tree level the singlet colour state has probability p_true = |M_singlet|²/|M|² per event (octet and singlet
  do not interfere after the colour sum). The rule instead gives p_gen = (A_γ + A_Z)/(A_γ + A_Z + A_g), where
  A_c = AMP2 of configuration c. AMP2 carries no colour sums (9 singlet, 2 octet) and treats γ and Z incoherently.
  Measured on 400k SM 2 → 2 qq̄ → tt̄ events (V2 above): written 0.125 ± 0.006%, p_true 0.662 ± 0.001%, and the rule
  describes the written flows (χ² 8.6/10) [M].
- **The generator's rule, read from its code** (vibegraph 762c7ed; confirmed by the design check):
  - `proton.rs` `select_event` draws flavour group, member and beam order, helicity, and then configuration and flow
    (`compile.rs` `select_config_and_flow`): the configuration ∝ `amp2` from `eval_diagonals`, the flow ∝ JAMP2 among
    the flows that configuration reaches.
  - `run.rs` `filled_amp2`: AMP2_c = Σ over every helicity row of |Σ_{amplitudes of c} amp|². It is
    **helicity-summed**, not evaluated at the sampled helicity.
  - `compile.rs` `config_groups`: diagrams with the same propagators (momentum split, colour, mass, width) are **one**
    configuration, coherent, whatever the vertex. Hence:
    - SM gluon and C_tG gluon diagrams (E1): one configuration, |A_g + A_ctG|²;
    - SM photon and C_tW dipole photon diagrams (E3): one configuration;
    - γ and Z: two configurations (different mass), so no γ–Z interference in p_gen;
    - four-quark contact diagrams: no configuration.
  - Masks that could change AMP2:
    - channel cuts act only for `sde_strategy` 2 (all our cards: 1);
    - the resonance mask (`mask_unadmitted`) acts on forced decay-chain lines, which every configuration of our chain
      shares;
    - no `$` vetoes, no matching.
- **Definition at the generation point.**
  - For each qq̄-initiated event (initial q q̄ or q̄ q, q = u, d, s, c), with s = 1 if the record carries the singlet
    flow (top colour tag = t̄ anticolour tag, q colour = q̄ anticolour):
    w_flow = p_true/p_gen if s = 1, and (1 − p_true)/(1 − p_gen) otherwise. w_flow = 1 for gg events.
  - p_true = 1 − |M_g|²/|M_full|² and p_gen = (|M_γ|²/9 + |M_Z|²/9)/(|M_γ|²/9 + |M_Z|²/9 + |M_g|²/2).
  - All |M|² are colour- and helicity-summed MadGraph standalones of the sample's own 2 → 6 chain, model restriction
    and decay orders, with initial states qq̄ only (`S/tools/mg_flow_standalones.sh`):
    - full;
    - s-channel gluon only (`> g >`);
    - photon only (`> a >`);
    - Z only (`> z >`);
    - QCD = 0 (EW, for the closure |M_g|² + |M_EW|² = |M_full|²).
  - The colour factor of the decays (the W quarks' colour sum) is common to all configurations and cancels. The
    decays' spin correlations are not common (they differ per configuration), which is why p_gen and p_true are
    evaluated on the full 2 → 6 chain. |M_c|²/9 or /2 is AMP2_c up to the common average: each standalone holds exactly
    one configuration's diagrams, coherent as in `config_groups`.
  - α_s per event from AQCDUP (the generator's μ_R).
  - Generation point: SM for the nominals, C_tGRe = 1 for E1, C_tWRe = 1 with its width for E3. At E1 the gluon
    standalone contains the C_tG diagram, as the generator's configuration does. At E3 the photon and Z standalones
    contain the dipole vertices.
  - Known answer: w_flow ≤ 9 on every event and at every point. With uncoloured a = |A_γ|² + |A_Z|²,
    b = |A_γ + A_Z|² ≤ 2a and gluon g, p_true/p_gen = 9b(a + g)/(a(9b + 2g)) ≤ 9b/(2a) ≤ 9. The dipoles of E1 and E3
    sit inside the same terms. The octet weight (1 − p_true)/(1 − p_gen) is positive and below 1 + p_gen/(1 − p_gen).
  - Not from the relation 2p/(9 − 7p): that is a planted defect below.
- **Every stored hypothesis (lead's decision on item 1).** The nominal's EFT weights are used for all 86 hypotheses,
  so the toggle is defined for every one of them.
  - For hypothesis h the corrected weight is rw_h × p_true(h)/p_gen(SM) if s = 1, and rw_h × (1 − p_true(h))/(1 −
    p_gen(SM)) otherwise. p_gen(SM) is fixed, since the flows were drawn at the SM point. This is again an importance
    weight with mean 1 at fixed kinematics.
  - **p_true(h) from the colour projection, not from an octet-only standalone.** Octet four-quark contacts (C_Qj18,
    C_Qj38, C_tu8, C_td8, C_Qu8, C_Qd8, C_tj8) have no propagator, so no `> g >`-type selection can isolate the octet
    part. The full NP ≤ 1 standalone of the nominal chain is patched (as `S/tools/mg_dump.py` did for 2 → 2) to return,
    summed over helicities, |M|² and the singlet projection. In MadGraph's flow basis (J_O: q colour to t, q̄ to t̄;
    J_S: q to q̄, t to t̄), with ⟨O|O⟩ = ⟨S|S⟩ = 9 and ⟨O|S⟩ = 3, the projection is |M_singlet|² ∝ Σ_hel |J_O + 3J_S|²
    (zero for the pure gluon amplitude J_O = A/2, J_S = −A/6; all of |M|² for a pure photon). So
    p_true(h) = Σ_hel |J_O + 3J_S|² / Σ_hel J†·CF·J, one patched evaluation per hypothesis per qq̄ event, at the
    nominal card's widths (those of the in-run reweighting).
  - Stored per qq̄ event for every hypothesis (`pTrue_<h>`); the reader refuses a hypothesis without a stored
    p_true(h).
  - Known answers (each a test of the patched standalone or the reader, with its planted defect):
    - the projection equals 1 − |M_g|²/|M_full|² on every event at SM, E1 and E3, to |Δs| ≤ 10⁻¹⁴ absolute (a
      relative tolerance is poorly conditioned on events with s ≈ 10⁻⁵, where 1 − g/full loses digits) (planted: the
      projection with the two JAMPs exchanged, which fails);
    - E1 identity: C_tG touches neither the EW amplitude nor the decays, so p_true(ctGRe_p1) = p_true(SM) ·
      |M_full(SM)|²/|M_full(ctGRe_p1)|² to 10⁻¹⁰ with both ratios from the standalone at the same widths. Against the
      in-run ratio rw_ctGRe_p1 the identity holds to 10⁻³: the in-run weights and the standalone differ by the width
      convention, up to 9.2×10⁻⁴ in the product check;
    - flavour nulls: C_tu1, C_tu8 leave p_true unchanged on dd̄ and ss̄ events, and C_td1, C_td8 on uū and cc̄
      events, to 10⁻¹² (planted: the hypothesis values applied to the wrong parameter, which moves them);
    - contact points (design check item 7), the cases the projection exists for: at C_Qj11 = 1 the octet part is the
      QCD amplitude alone, so the projection equals 1 − |M_QCD|²/|M(h)|² event by event (|M_QCD|² from the QCD-only
      standalone, which also checks the singlet pair's p); at C_Qj18 = 1 the singlet part is the EW amplitude alone,
      so the projection equals |M_EW|²/|M(h)|² (EW standalone of (I2)). Both to |Δs| ≤ 10⁻¹⁴. Planted: the two JAMP indices
      exchanged, which must fail at both points as well as at SM. A failure would mean the UFO's four-quark vertex is
      not purely singlet or octet in the s-channel pairing: a finding about the model that would also affect the
      singlet pair's p;
    - reader: on a synthetic side record the weight equals rw_h × p_true(h)/p_gen exactly (and the complement for
      s = 0); a missing `pTrue_<h>` raises; gg events get rw_h.
  - Cost [M]: five patched standalones restricted to coefficient groups (C_tW/C_tG, the four-quark operators, C_bW,
    C_Htb, C_HQ3; `S/tools/mg_proj_groups.sh`) together evaluate all 86 hypotheses in 7.7 ms per qq̄ event. They are
    equal bit for bit to the full patched standalone (2.7 ms per evaluation) at SM, ctGRe=1, cQj11=1, cQj18=1, ctu1=1
    and ctd1=1. The qq̄ share is 17% (boosted) and 14% (resolved), so a 4M sample costs about 1.5 CPU-h.
  - For the 14 colour-singlet four-quark hypotheses (C_Qj11, C_Qj31, C_Qu1, C_Qd1, C_tj1, C_tu1, C_td1, each ±1)
    the corrected weight is defined, but statistically useless. p_true(h) reaches 0.1–0.5 against p_gen ≈ 0.001, so
    singlet factors reach 590–2720, and the reader refuses these hypotheses (table under "Outcome"). That is what the
    O/S pair is for.
- **E1, E3 and the nominal.** Each E sample gets w_flow at its own generation point, because that is where its flows
  were drawn. The nominal reweighted to E's point uses the hypothesis rule above with h = ctGRe_p1 (E1) or ctWRe_p1
  (E3). Both sides then target p_true at E's point. Size [I]: the correction moves about 0.5% of qq̄ events (≈ 0.1% of
  all events) between flow classes, far below what E1/E3 resolve. The point is consistency.
- **Stored as.**
  - **The weight at the generation point.** In the LHE record, one `<wgt id='flow_ew'>` per event in a new
    `<weightgroup name='colour_flow'>` of `<initrwgt>`. Its value is absolute like every `<wgt>` in these files:
    XWGTUP × w_flow; XWGTUP itself for gg. Written by the LHE pass after the collapse.
  - **The inputs, outside the weights.** s, p_true, p_gen and the per-hypothesis p_true(h) are not weights: as `<wgt>`
    entries the showers would read them as weight variations.
    - The event carries a comment line `#colourflow s p_true p_gen` after `#lheid` (Pythia keeps it in the event
      comments).
    - The pass's side record `<sample>_<C>_ids.npz` gets the columns `flowSinglet`, `pTrue`, `pGen`, `wFlow` and, for
      the nominal, `pTrue_<h>` for the 86 hypotheses.
  - **Collapse.** Copies are byte clones of one record (vibegraph `emit.rs` `write_copies`), so a group never mixes
    flows: the weight of the collapsed record is M × XWGTUP × w_flow of that one record. The pass already refuses
    unequal copies, and a group with differing tags will be refused too.
  - **Pilot chunks already on group EOS** (lead's decision): no overwrite. Until the review closes the weight lives
    only in the side npz. Afterwards the LHE pass that adds `flow_ew` writes new files under a new versioned name next
    to the existing ones, and the production recipe names the new ones.
- **Where a record user takes each weight from** (item 5; the lead puts it in plan 4.2, 4.3 and 4.5).
  - From the shower output: only the shower's own variations (Pythia's and Herwig's ISR/FSR weights), as ratios to
    the shower's nominal weight.
  - From the LHE side, joined by event id (C, I from `N = 100000·C + I`): XWGTUP, the scale, PDF and α_s weights, the
    86 EFT weights, `flow_ew`, and s, p_true, p_gen, p_true(h). Herwig's HepMC weights are not proportional to XWGTUP
    on collapsed files, and the copy multiplicity is only on the LHE side.
  - **New library code for the join**, in `analysis/studies/vpol/colourFlow.py`:
    - `readSide(paths, neff=)` reads the side records `<sample>_<C>_ids.npz`, keyed by event id, and the sample's
      `<sample>_flow_neff.json`. That json holds, per hypothesis and for the generation point, the whole-sample
      N_eff/N with the toggle off and on (`neffTable`). The value used is the one averaged over the flow draw,
      E[w_flow²] = p_true²/p_gen + (1 − p_true)²/(1 − p_gen): the realised value depends on whether the few singlet
      events happened to be drawn (resolved pilot, ctj1_p1: realised 0.18 against 0.012 expected);
    - `flowWeight(side, ids, hypothesis=None, allowUnusable=False)` returns the toggle factor for the given event ids:
      w_flow at the generation point, or p_true(h)/p_gen(SM) and its complement for hypothesis h. It refuses:
      - ids absent from the side record;
      - hypotheses without `pTrue_<h>`;
      - a toggle without a stored N_eff/N;
      - a toggle whose N_eff/N is below 0.1 (plan 4.5's rule for unusable weights), unless the caller passes
        `allowUnusable=True`.

      It warns between 0.1 and 0.5;
    - writer: `sideColumns` (s, p_true, p_gen, w_flow per event) and `addFlowWeight` (the `flow_ew` group, `<wgt>`
      and `#colourflow` line, joined by the `#lheid` index and refusing a flow label that differs from the file's);
      `colourFlow.py weight` runs both on one chunk;
    - production steps (LCG view; standalones from `analysis/studies/vpol/gen/flow_standalones.sh`, shipped with the
      job), writing new files next to the existing ones:
      1. per chunk, `colourFlow.py m2` with `flow_<point>_{full,g,a,z}` (E1, E3: `--set` of their point);
      2. per chunk, `colourFlow.py weight`: the LHE file with `flow_ew` and `<stem>_ids.npz` with s, p_true, p_gen,
         w_flow;
      3. per chunk, nominal samples only: `colourFlow.py hyp` with the five group standalones (`proj_<group>`), then
         `colourFlow.py side ... --hyp` (all 86 `pTrue_<h>` required); E samples run `side` without `--hyp`. `side`
         writes the final side record and the chunk's N_eff sums json;
      4. per sample, after every chunk is done: `colourFlow.py neff <sample>_flow_neff.json <every chunk's sums
         json>`. This is the json the reader loads; it replaces the pilot values, and the chunk sums combine exactly
         (`test_neff_table`);
    - tests in `analysis/tests/test_colourFlow.py`: the reader known answers above, a shuffled-id join that must
      reproduce the unshuffled weights, the refusal and warning thresholds, `neffTable` on analytic points, and the
      writer (weights = XWGTUP × w_flow, input recovered by removing the additions, wrong join, wrong label, short
      side record and a second pass refused).
- **Prediction.**
  - Mean w_flow = 1 in every bin of any kinematic variable.
  - Singlet-labelled weights about 4–9, octet weights about 0.995.
  - Measured in the prototype [M]:
    - 2 → 2 SM set: largest weight 8.0, N_eff loss of the qq̄ events 3.0%;
    - 2 → 6 SM qq̄, resolved cuts (198k): largest weight 8.8, N_eff loss of the qq̄ events 3.1%;
    - E3 pilot (97k, 16k qq̄): largest weight 8.3, N_eff loss of the qq̄ events 2.4%, of the whole sample 0.40%.
- **Reliability criterion** (fixed before looking at the counting sets' flows). It is one combined criterion; the
  checks run in this order, and a failure of a step stops before the next.
  1. **Implementation checks**, each seen to fail on its planted defect:
     - (I1) labels: s = 1 on every event of a pure-EW qq̄ sample, s = 0 on every event of the QCD-only sample
       (`vgQQSqcd`). Planted: s read from the t̄ colour instead of its anticolour.
     - (I2) closure: |M_g|² + |M_EW|² = |M_full|² to 10⁻⁶ on every event of every set (measured 9×10⁻¹⁶). Planted: the
       gluon standalone at fixed α_s(m_Z) instead of AQCDUP.
     - (I3) p_gen on the 2 → 2 reference set: the rule's χ² probability above the threshold below, and the relation
       2p/(9 − 7p) rejected (measured χ² 8.6/10 and 97.8/10).
  2. **(c) p_gen is the generator's rule.**
     - Counting sets: qq̄-only 2 → 6 samples from the same generator, about 200k events each:
       - SM boosted (`vgQQSsm`, qqS model at C_Qj11 = 0: the same SM, whose extra contact diagram has zero amplitude
         and no configuration);
       - SM resolved (`S/qqSMres`, the same cards with htjmin 0);
       - E1 point (`vgQQE1`, E1 cards with initial states qq̄ only);
       - E3 point (`vgQQE3`).
       The E1 and E3 sets test the coherent grouping of the operators' diagrams by measurement, not only by code
       reading (item 3).
     - Binnings per set:
       - deciles of p_true;
       - 5 quantile bins of m_tt̄;
       - 5 bins of cos θ* (top direction in the tt̄ rest frame against the incoming quark);
       - flavour (u, d, s, c).

       Bins are merged until each expects ≥ 10 singlet events. Statistic Σ (n − μ)²/V with the collapsed weights
       (V = Σ w² p_gen(1 − p_gen); one flow draw per collapsed group).
     - Threshold: 16 tests (4 sets × 4 binnings), Bonferroni at α = 0.01: every test's χ² probability must exceed
       6.25×10⁻⁴.
     - Power, checked before looking: on each counting set, the planted relation 2p/(9 − 7p) must be rejected at that
       threshold with probability ≥ 90% (non-central χ², non-centrality from the two predictions) in the p_true
       binning. A set short of power is enlarged before it is looked at.
     - The pilots' own qq̄ events (boosted, resolved, E1, E3) are tested and reported with the same statistic, but do
       not count (a few tens of singlet events each).
  3. **(a) and (b).** On the counting sets and the pilots:
     - (a) the w_flow-weighted singlet fraction equals p_true;
     - (b) the weighted mean of w_flow is 1 in every bin, gg bins included (where it is exactly 1).

     Same binnings and threshold. They follow algebraically from (c) once the weight is applied to the right event,
     so they test the implementation (formula, join, event selection).
  - If step 1 fails, it is a bug: fixed, and the checks rerun. If (c) fails on a counting set with every available
    p_gen (the rule above, and per-helicity AMP2 as the one alternative), the weight is **not reliable**: only s and
    p_true are stored, and the work stops there.
  - **Not a criterion: the price of the toggle.** It is reported per sample and per hypothesis (table under
    "Outcome"). The weight is unbiased whatever the price is; the reader refuses a toggle whose whole-sample N_eff/N is
    below 0.1.
- **Outcome (2026-12-11): reliable** [M]. Numbers: `S/flowsets/criterion.json` (script
  `colourFlowCheck.py criterion`).
  - (I1): s = 1 on all 4984 events of a pure-EW qq̄ sample (`S/qqEWonly`, σ 17.7 fb) and s = 0 on all 30 085 events
    of `vgQQSqcd` (`S/tools/label_check.py`). The planted label from the t̄ colour marks all 4984 wrong.
  - (I2): closure ≤ 10⁻¹⁵ on every set. (I3): χ² 8.6/10 for the rule against 97.8/10 for the relation.
  - (c), probabilities of the 16 counting tests:

    | Set (qq̄ events) | p_true | m_tt̄ | cos θ* | flavour |
    |---|---|---|---|---|
    | SM boosted (200 205) | 0.527 | 0.272 | 0.621 | 0.491 |
    | SM resolved (197 645) | 0.997 | 0.667 | 0.576 | 0.254 |
    | E1 (199 934) | 0.283 | 0.391 | 0.641 | 0.604 |
    | E3 (200 113) | 0.263 | 0.146 | 0.396 | 0.648 |

    All are above 6.25×10⁻⁴.
  - Power against the relation 2p/(9 − 7p): 1.00 in the p_true binning of every set. It is rejected there at
    10⁻²³, 6.5×10⁻¹¹, 3×10⁻⁴¹ and 4×10⁻¹⁴. In the other binnings the power is low (m_tt̄ 0.03–0.19, flavour
    0.001–0.27, cos θ* 0.95–1.00). The swapped colour factors fail everywhere (p ≈ 0).
  - (a) and (b) pass on every set. The join shifted by one fails at ≤ 10⁻²⁴ on the counting sets. The weight
    applied to gg events gives |mean − 1| = 0.006 on the pilots' gg events, where the exact answer is 0.
  - Generation point: written singlet share 0.146 ± 0.009% (SM boosted) against p_gen 0.154% and p_true 0.77%.
    Largest weight 8.7 (SM boosted), 8.8 (SM resolved), 8.7 (E1), 8.9 (E3). N_eff loss of the qq̄ events 3.1%,
    3.1%, 4.4%, 2.9%.
  - Pilots, information only: resolved chunk 0 (3482 qq̄, 5 singlet) and E3 (16 299 qq̄, 38 singlet) pass. The writer
    on resolved chunk 0 gives the same 5 singlets and largest weight 7.8 (`S/flowweight/vgResolved`).
  - Price per hypothesis. Columns: the qq̄ N_eff loss and the largest singlet factor on the 20k SM qq̄ events
    (`S/proj/hyp_neff.json`, expected over the draw); then the whole-sample N_eff/N, toggle off → on (expected), on
    chunk 0 of the resolved pilot (24 920 events) and of the boosted pilot (4016 events, 687 qq̄: a rough estimate)
    (`S/flowsets/pilot*/flow_neff.json`); then the reader's verdict at the worse of the two samples. Rows: the
    generation point, and every hypothesis with a qq̄ loss above 10% or a whole-sample value below 0.5
    (`S/tools/price_table.py`); the other 56 hypotheses lose ≤ 10% of the qq̄ N_eff.

    | Hypothesis | qq̄ N_eff loss (SM qq̄ set) | largest p_true/p_gen | resolved N_eff/N off → on | boosted N_eff/N off → on | reader |
    |---|---|---|---|---|---|
    | generation | 3.1% | 9 | 0.994 → 0.990 | 0.808 → 0.804 | ok |
    | ctd1_m1 | 99.9% | 2716 | 0.979 → 0.048 | 0.712 → 0.005 | refused |
    | ctd1_p1 | 99.9% | 2686 | 0.981 → 0.055 | 0.721 → 0.005 | refused |
    | ctj1_m1 | 99.8% | 2440 | 0.897 → 0.013 | 0.416 → 0.001 | refused |
    | ctj1_p1 | 99.8% | 2436 | 0.892 → 0.012 | 0.413 → 0.001 | refused |
    | cQd1_m1 | 99.7% | 2318 | 0.847 → 0.014 | 0.707 → 0.006 | refused |
    | cQd1_p1 | 99.7% | 2313 | 0.848 → 0.014 | 0.710 → 0.006 | refused |
    | ctu1_p1 | 99.6% | 799 | 0.938 → 0.024 | 0.098 → 0.000 | refused |
    | ctu1_m1 | 99.5% | 798 | 0.946 → 0.028 | 0.101 → 0.000 | refused |
    | cQj31_p1 | 99.4% | 1923 | 0.909 → 0.030 | 0.327 → 0.001 | refused |
    | cQj11_p1 | 99.4% | 1887 | 0.918 → 0.034 | 0.330 → 0.001 | refused |
    | cQj11_m1 | 99.4% | 1923 | 0.920 → 0.034 | 0.345 → 0.001 | refused |
    | cQj31_m1 | 99.4% | 1887 | 0.929 → 0.039 | 0.348 → 0.001 | refused |
    | cQu1_p1 | 99.3% | 593 | 0.906 → 0.020 | 0.585 → 0.005 | refused |
    | cQu1_m1 | 99.3% | 592 | 0.909 → 0.021 | 0.592 → 0.005 | refused |
    | ctWRe_ctWIm_m2 | 71.4% | 928 | 0.944 → 0.631 | 0.763 → 0.311 | warns |
    | ctWRe_m2 | 60.5% | 468 | 0.958 → 0.753 | 0.778 → 0.492 | warns |
    | ctWRe_ctWIm_p2 | 44.8% | 746 | 0.954 → 0.779 | 0.814 → 0.470 | warns |
    | ctWRe_ctGRe_p2 | 41.0% | 643 | 0.876 → 0.735 | 0.708 → 0.554 | ok |
    | ctWRe_ctGRe_m2 | 38.1% | 201 | 0.935 → 0.860 | 0.806 → 0.692 | ok |
    | ctWRe_ctWIm_m1 | 28.5% | 380 | 0.980 → 0.916 | 0.790 → 0.687 | ok |
    | ctWIm_p2 | 25.4% | 805 | 0.984 → 0.936 | 0.811 → 0.598 | ok |
    | ctWIm_m2 | 24.8% | 678 | 0.984 → 0.923 | 0.790 → 0.630 | ok |
    | ctWIm_ctGIm_p2 | 24.0% | 315 | 0.943 → 0.910 | 0.818 → 0.672 | ok |
    | ctWIm_ctGIm_m2 | 23.4% | 388 | 0.941 → 0.899 | 0.767 → 0.668 | ok |
    | ctWRe_m1 | 23.2% | 171 | 0.983 → 0.938 | 0.796 → 0.737 | ok |
    | ctWRe_p2 | 19.4% | 480 | 0.942 → 0.875 | 0.795 → 0.675 | ok |
    | ctWRe_ctGRe_m1 | 15.6% | 111 | 0.977 → 0.952 | 0.823 → 0.789 | ok |
    | ctWRe_ctWIm_m05 | 10.5% | 125 | 0.990 → 0.973 | 0.800 → 0.779 | ok |
    | ctu8_p1 | 2.4% | 9 | 0.981 → 0.977 | 0.486 → 0.485 | warns |

    ctu8_p1 warns because of its own EFT weight (0.486 with the toggle off), not because of the toggle. The boosted
    column comes from 687 qq̄ events; the production samples' json replaces it.
- **Planted defects** (each must fail its check):
  - colour factors swapped (|M_γ,Z|²/2 and |M_g|²/9 in p_gen): (c);
  - p_gen = 2p/(9 − 7p), the colour-factor relation, i.e. γ–Z coherent: (c) on every counting set (the power
    condition);
  - the weight applied to gg events (p_true and p_gen evaluated as if the initial state were u ū): (b) in the gg bins;
  - the weight joined to the wrong event (shifted by one): (a);
  - those of (I1)–(I3) and of the hypothesis known answers above.
- **Reuse.** `colourFlow.py` gets the p_gen, w_flow, projection and reader functions with their tests.
  `smeftStandalone.readEvents` and `paramCard`, `colourFlow.flowOf` and `lheChain` (the new weight line, header group
  and side columns) are reused. The test driver is a study script (`colourFlowCheck.py`).
- **Cost.**
  - Generation-point weight: 5 standalone evaluations per qq̄ event at 1–5×10⁻⁵ s each [M]. That is about 0.03 CPU-h
    per 4M sample (720k qq̄ events), plus reading and writing the file. Standalones are shipped as a tarball with the
    job.
  - Hypotheses: 86 patched evaluations per qq̄ event, measured before running (above).
  - Test sets: 200k-event qq̄-only sets at 150 s per 12k generated events [M], about 0.7 CPU-h each; 2.1 CPU-h for the
    three condor sets; the resolved set ran locally in 4 CPU-min.
- **Out of scope.** A flow correction toward the singlet four-quark hypotheses is defined (above) but useless with SM
  events (weights about 200 on about 0.2% of the qq̄ events); the O/S pair is the tool for those.

## Colour flow of contact diagrams: MadGraph, E1
- **MadGraph does the same** [M, `S/mgcolour/`, `S/tools/mg_singlet.sh`]: MadGraph 3.6.4 madevent, u u~ > t t~ in
  the E2 model at 13.6 TeV (sde_strategy 1, NNPDF2.3 LO internal): σ = 22.18 ± 0.03 pb at C_Qj11 = 1 against
  19.72 ± 0.05 pb at 0, so the contact term is 11.1% of the rate; the singlet flow is written in 10 of 5 000
  events at C_Qj11 = 1 (0.20 ± 0.06%) and 2 of 1 000 at 0 (0.20 ± 0.14%). The statement holds for the standard
  tool: a sample generated at the point does not carry the singlet flow of the contact term either.
