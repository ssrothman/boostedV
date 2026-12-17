# Pilot of the hard-process (LHE) chain of the shower production

Sub-agent lhe-chain, 2026-12-11. Plan: `planning/Vpol_shower_production_plan.md` (4.2, 4.5, pilots 5.1 and 5.5).
Paths: `S` = `/uscms_data/d3/srothman/vpolgen/scratch_claude/prod_lhe`, `EOS` =
`root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-lhe`.

## Verdict (2026-12-12)
- **The LHE chain is ready for production with the recipe below (revised after the code review
  `reviews/20261212-lhe-chain-code.md`); the lead submits.** Every weight check passes on production files and fails
  on its planted defect (table below). The review's fixes:
  - no job output of size returns to `/uscms_data`: the LHE file and its record go to EOS from the job;
  - `--ptmin` is required;
  - σ errors include the grid's integration error;
  - `<totfact>` is kept;
  - the `<init>` block describes the written events;
  - the json is named only after a checksum-verified copy;
  - the provenance (sha256 of grid, cards, binary and pass scripts; vibegraph's version) is in every file header and
    json.
- **The pilots stay an independent sample; the production starts afresh** (the lead's decision after the review's
  item 16).
  - The 4M samples use new seeds from chunk 0: boosted 110000, resolved 210000, E1 310000, E3 510000, plus C.
  - The pilot files keep their pilot format: `<totfact>` × M, vibegraph's `<init>`. They stay on EOS until the user
    decides:
    - boosted `vgBoosted` 0–24 (100 500 events);
    - resolved `vgResolved` 0–1 (24 920 and 24 922);
    - E1 `vgE1` 0–1 (97 854), E3 `vgE3` 0–1 (97 292).
  - The numbers below come from them. The stopping rule and the CP-odd nulls were designed on them, so the
    production's tests are out of sample.
  - **Pilot and production are not combined.** They are separate draws of the same grids, and their files and event
    ids are distinct (the tags differ).
  - vibegraph is deterministic for a seed and grid [M]. E3 chunk 0's seed and grid were regenerated with 2000
    records and passed again, on the login node and on a worker with the final job script. Both runs give the first
    1580 written events of `vgE3_0` identical in every particle line, weight and id (`lheChain.py --same`,
    `S/review_lhe_fix/t3_check.sh`). This is not needed by the production and is recorded only as a fact.
  - Six of them went through two passes: boosted 0, resolved 0, E1 0–1 and E3 0–1. The collapse then ran on the
    already filtered file. `S/tools/fix_repass.py` restored the counts of the first pass (`records_in`, `groups_in`,
    `sigma_pb`) and mapped `genIndex` to vibegraph's output. Their json carries `collapsed_from_pass`. Their content
    was checked against the collapse rules (the review's "Checked" list).
  - The qq̄ colour-singlet pair `vgQQS` O/S 0–45 (403 499 events each, with `vgQQSO_<C>_flow.npz`) is a validation
    sample, not a production sample. It keeps its files.
- **Boosted pilot** [M] (`S/physics/boosted_summary.json`, 25 chunks):
  - σ = 11.863 ± 0.029 pb after the W cut: 0.018 statistical and 0.022 from the grid's integration (0.19%, common
    to all chunks; `S/review_lhe_fix/physics/boosted_summary.json`). Pass fraction 0.813; N_eff/N 0.952; repeated
    records 1.36%; largest copy group 27;
  - ρ₀₀ 0.6999 ± 0.0029 against LO 0.6973. The 16 single-W parameters against LO: χ² 17.1/16 (top frame), 15.0/16
    (lab). Of the 44 entries, three lie at 2σ or more, about the 2 expected: W⁺ Re D in the top frame −2.0σ, W⁻ Im D
    in the lab frame +2.1σ, and the W⁻ Legendre moment l = 4 +2.4σ (totals p ≥ 0.26);
  - ρ₀₀ slope in C_tW 0.0612 ± 0.0006 (hadronic W), 0.0609 (leptonic), against the plan's +0.0608;
  - htj ≥ pT(W_had) on all events; lowest pT(q) 0.19 GeV (11.9% below 20), smallest ΔR(q,q′) 0.13 (1.6% below 0.4);
  - qq̄ singlet share 0.19 ± 0.03%;
  - CPU 1.00 s per written event (0.72–1.33 by chunk, Xeon E5-2670 v3), peak 735 MB, 2.34 kB per event.
- **Pilot 5.5** [M] (`S/physics/E{1,3}_compare.json`, rates `S/review_lhe_fix/physics/E{1,3}_compare.json`;
  nominal = the boosted pilot reweighted; the rate errors include both grids' integration errors):
  - E1 against ctGRe_p1:
    - rate ratio 1.0038 ± 0.0034 (pull 1.1);
    - flow A share, E1 minus the reweighted nominal, per cos θ* bin from −1 to 1:

      | | −1 to −0.6 | −0.6 to −0.2 | −0.2 to 0.2 | 0.2 to 0.6 | 0.6 to 1 |
      |---|---|---|---|---|---|
      | measured | +0.0184 ± 0.0032 | +0.0073 ± 0.0046 | −0.0020 ± 0.0054 | −0.0140 ± 0.0045 | −0.0188 ± 0.0033 |
      | configuration rule (`S/flowpred_E2gg.json`) | +0.0148 | +0.0043 | −0.0002 | −0.0041 | −0.0157 |
      | pull | +1.1 | +0.7 | −0.3 | **−2.2** | −0.9 |

      χ² 7.5/5 (p 0.19, the prediction's own statistical error neglected). The fourth bin is 2.2σ below the
      prediction, a surprise at the project's level. It is not followed up here: the shower study of E1 measures
      the flow effect itself.
    - ρ₀₀ pulls −0.5, −1.3; shape probabilities m_tt̄ 0.72, pT(t_had) 0.90, cos θ* 0.98.
    E1 still tests what the plan says: the shower effect of C_tG's colour-flow change under MadGraph's configuration
    rule, about 25% of which depends on the rule.
  - E3 against ctWRe_p1, with the width factor (1.32/1.114323)² = 1.40322 (`vg_cards.widthFactor`):
    - rate ratio 1.0001 ± 0.0034;
    - E3's in-run weight `sm` (back to C_tW = 0) keeps E3's top width, 1.114 GeV. E3 × w_sm is the SM with a 16%
      narrower top: rate 1.403 times the nominal's, E3's line shape. It is not the nominal's SM. The note is in
      every E3 file header and json (`note_sm_weight`).
    - ρ₀₀ 0.7594 / 0.7695 (hadronic/leptonic W) against the SM's 0.7024 / 0.6975: +0.057 and +0.072, +0.064 on
      average;
    - against the reweighted nominal: pulls −1.2, +1.4;
    - top line-shape IQR 1.072 against 1.285 GeV (ratio 0.834; Γ ratio 1.114/1.32 = 0.844);
    - shape probabilities 0.96, 0.70, 0.45.
- **CP-odd null: the gg failure (C_tGIm, lab, χ² 34.9/16) was a wrong null, not a defect** (section "CP-odd
  null" below). The W filter makes the Im parameters of the leptonic W depend linearly on C_tGIm:
  - the same value appears in two independent unfiltered samples once the filter is applied offline (pooled 6.6σ);
  - it is absent without the filter;
  - the mirror filter moves it to the hadronic W (the reviewer's prediction, fixed before running).

  The weights are exactly CP- and T-odd and equal MadGraph's, on the pilot and on the inclusive configuration. The
  SM events pass 60 symmetry tests. The correct nulls pass on the pilot:
  - T null: χ² 26.1/40 (top frame) and 38.5/40 (lab frame), four rows each;
  - gg CP null: 13.4/16 (top) and 15.5/16 (lab).

  The production's stopping rule is the block "Stopping rule" below, fixed before any 4M data exists. Both pilot
  samples pass it.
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
- Batch use: 58.0 CPU-h of the 75 (`S/tools/cpu_used.py`: 55.3, plus resolved chunk 1, 2.7 h on a Xeon E5-2670 v3).
  The CP-odd investigation used no batch (local, about 25 CPU-minutes). Since then:
  - the colour-flow V1 integrations, 0.7 h;
  - 64 QCD-only chunks, 2.8 h;
  - the code review's test jobs, a few CPU-minutes.

## 4M production: results (2026-12-15, complete)
Outputs: `S/read4m/out/` (`gen/submit_read.py`), `S/read4m/cross4m.json`, `S/read4m/results.json`
(`S/read4m/collect.py`), flow pass `S/read4m/flow/<tag>/` (`gen/submit_flow.py`), gg colour-flow study
`S/read4m/flow26*.{py,out,json}`, `S/read4m/flowk.py`, `S/mgsa/gg6/` (2 → 6 standalone).
- **Verdict.**
  - The LHE colour flow of the 4M samples is usable as is for the showers. One caveat: at the SM point vibegraph's gg
    flow differs from MadGraph's configuration rule by at most 0.003 per cos θ* bin, about 0.16% of the gg events.
    The cause is not found. The difference is ten times smaller than the spread between the rule and leading colour
    (up to 0.03), which is itself a convention.
  - The flow-correction weight needs no change: the criterion passes on all four samples, and gg events carry
    weight 1.
- **Read-back** (Pythia, every event; Σ weight = Σw, Σ σ_LHEF = σ): boosted 0, 62, 176 (overshoot), 630
  (resubmitted), resolved 0, 109 (overshoot), E1 0, 15 (overshoot), E3 0, 82: all pass.
- **Weight checks, boosted 57–994:** all 938 chunks pass, none missing (eft worst 7.1×10⁻⁸, syst 4.8×10⁻⁸; limit
  10⁻⁶). `gen/submit_weights.py S/weights/vgBoostedP_b --summary vgBoostedP 57 994`.
- **Stopping rule: does not trip.**
  - Boosted: T 79.4/80 (threshold 117.3), CP 31.6/32 (55.6), lowest row p 0.10, lowest SM test p 0.031; item 5
    "selected" 38.0/22 (p 0.018).
    - Its parts: hadronic W 20.7/8 (p 0.008; Δ −3.4σ, Re ρ₊₋ −2.3σ), off-diagonals 9.3/6, leptonic ρ₀₀ and Δ 2.2/2,
      Legendre 16.5/12.
    - Halves: 31.2/22 and 25.7/22 (hadronic W 14.6/8, 13.8/8).
    - No alarm. Item 6 (same physics in the resolved sample) passes.
  - **Item 5 test (C).** If the excess were SM physics that the boosted filter selects, the unfiltered resolved
    sample with the filter applied by hand (pT(W_had) > 180 GeV; 295 812 of 4 012 281 events,
    `S/read4m/filter_res.py`) would show it.
    - It does not: selected 15.3/22 (p 0.85), hadronic W 7.5/8.
    - Hadronic Δ − LO: +0.00061 ± 0.00179 against boosted −0.00167 ± 0.00050 (difference −1.2σ).
    - Re ρ₊₋: +0.0048 ± 0.0026 against boosted −0.0016 ± 0.0007 (−2.4σ).
    - The resolved errors are 3.6 times larger, so the test cannot exclude the candidate either.
    - The candidate (SM electroweak top polarisation through the filter) is too small [I]: at LO, EW and QCD
      amplitudes of tt̄ do not interfere in colour, |EW|² is about 0.1% of the rate, and the shift would be about
      3×10⁻⁴, against the −1.7×10⁻³ seen.
    - The 2.4σ stays unexplained. It is within the rule's false-alarm budget; nothing is built on it.
  - Resolved: T 68.3/80 (116.4), CP 32.2/32 (55.5), lowest row p 0.16, lowest SM test p 0.038; item 5 top 17.7/28,
    lab 11.4/16 (selected 14.8/22).
  - Item 6: all 12 vectors pass, 5.6/16 to 27.1/16 (lowest p 0.040).
  - **Open item (f) closed:** Im S of the W⁺, C_tWIm gg top: boosted −0.92 ± 0.12, resolved −0.74 ± 0.43 (×10⁻⁴;
    errors as predicted, 0.12 and 0.42); difference −0.4σ. The pilots' disagreement was a fluctuation. The common
    value is non-zero (−7.8σ), as the filter allows.
- **Pilot quantities at 4M** (value ± error, prediction, pull):
  - σ ratio E1/(nominal × w(ctGRe_p1)) 1.0010 ± 0.0027 (1; +0.4); E3/(nominal × w(ctWRe_p1) × 1.40322)
    0.9994 ± 0.0027 (1; −0.2).
  - ρ₀₀ (both W): boosted 0.69752 ± 0.00047 against LO 0.69743 (+0.2); resolved 0.69729 ± 0.00048 against 0.69745
    (−0.3).
  - Wrong-helicity population of both W, top frame (recorded 2026-12-17; the decay-angle check of
    `vibegraph_checks.md`, which the 940k sample gave as +0.0004 ± 0.0008): ρ_wrong − LO resolved −0.00003 ± 0.00023
    (measured 0.00026, LO with the b mass 0.00029; −0.1σ, 1.1σ from a massless-b LO), boosted −0.00028 ± 0.00023
    (−1.2σ) (`S/read4m/out/vgResolvedP_singleW.txt`, `vgBoostedP_singleW.txt`, row `both rho_wrong`).
  - Binned single-W check of the 940k sample (journal 2026-12-10, AN VG13; recorded 2026-12-17, `vibegraph_checks.md`
    §7.2): not reproduced. W⁺ Im ρ₊₋ at m_tt > 800 GeV −0.0009 ± 0.0027 resolved, −0.0006 ± 0.0019 boosted (940k:
    −0.0161 ± 0.0054); m_tt < 400 GeV Re ρ₊₋ +0.0013 ± 0.0015, Re S −0.0003 ± 0.0010 (940k: +0.0079, +0.0049).
  - C_tW slope of ρ₀₀, against +0.0608:
    - boosted 0.06080 ± 0.00009 (hadronic), 0.06070 ± 0.00009 (leptonic) (0.0, −1.2);
    - resolved 0.06074, 0.06098 ± 0.00011 (−0.6, +1.6).
  - Legendre l = 3..8 (fixed test, p < 0.01 = defect): boosted 16.5/12 (p 0.17), resolved 7.7/12, E1 12.1/12,
    E3 7.0/12.
- **gg colour flow (A).** Flow A means the top carries the colour of the +z gluon; cos θ* is the angle of the top to
  +z in the tt̄ frame (`lheTruth`). All tables below use gg events with a hadronic W⁺, in five cos θ* bins from −1 to
  1.
  - *Predictions*, each evaluated on the very events of the sample:
    - rule22: MadGraph's configuration rule (a_s·lc + a_t)/(a_s + a_t + a_u), where a_c is the helicity-summed AMP2
      of configuration c and lc = |JAMP_A|²/Σ|JAMP|². It is computed by the 2 → 2 standalone at (√ŝ, cos θ*, α_s).
    - rule26: the same rule from a 2 → 6 standalone of the production's decay chain (`S/mgsa/gg6`: MG 3.6.4, E1's
      model restriction, `g g > t t~ > b u d~ b~ e- ve~` with NP ≤ 1) on the full event momenta.
    - LC: the analytic leading-colour share on shell, p_A = τ₂²/(τ₁² + τ₂²) with τ₁,₂ = (1 ∓ β cos θ*)/2, i.e.
      (m² − û)²/((m² − t̂)² + (m² − û)²). It comes from the standard LO gg → QQ̄ matrix element,
      ∝ (1/(6τ₁τ₂) − 3/8)(τ₁² + τ₂² + ρ − ρ²/(4τ₁τ₂)) with 1/(τ₁τ₂) = τ₁/τ₂ + τ₂/τ₁ + 2. Its two leading-colour
      pieces are ∝ τ₂/τ₁ and τ₁/τ₂ [I: the split and its attribution to the flows are my derivation, and no textbook
      source was re-checked; the next point checks it numerically].
  - *Our side ruled out.*
    - The rule cards differ from each other only in ctGRe.
    - The rule and the records use the same top and the same +z beam.
    - The analytic LC equals MadGraph's lc to four digits in every bin and sample. This validates the JAMP inputs
      and the cos θ* convention.
    - Every comparison uses the sample's own events, not E1's.
    - Not the cause:
      - the off-shell tail: 100.00% of the resolved gg events have both tops and both Ws within 15 widths
        (`flow26split.py`);
      - the resonance mask: it does not act, since all configurations force the same lines;
      - helicity pruning: it removes exact zeros only;
      - α_s: it cancels at C_tG = 0;
      - a per-helicity configuration draw: rule26 per helicity on E3 is off by +6.5, +11.5, +2.2, −10.4, −7.6σ.
    - vibegraph draws the configuration ∝ AMP2 at the event's momenta, independently of the integration channel
      (`hadronic.rs` `select_event`, `compile.rs` `select_config_and_flow`; `sde_strategy = 1` in every card). So
      neither the channel budget nor the truncated maxima can change the flow at given kinematics.
  - *Measured against rule26* (flow-A share per cos θ* bin; pull):

    | sample | measured | rule26 | pull |
    |---|---|---|---|
    | resolved, 161 chunks, unfiltered, 1.73M events | 0.0949(4), 0.2901(9), 0.5003(11), 0.7103(9), 0.9057(4) | 0.0965, 0.2917, 0.4998, 0.7084, 0.9038 | −3.9, −1.7, +0.5, +2.1, +4.5 |
    | resolved, against rule22 | | 0.0957, 0.2915, 0.4998, 0.7086, 0.9046 | −2.0, −1.6, +0.5, +1.9, +2.7 |
    | boosted, 60 chunks | 0.0655, 0.2524, 0.5024, 0.7539, 0.9297 | 0.0694, 0.2511, 0.5002, 0.7493, 0.9306 | −2.1, +0.5, +0.6, +1.6, −0.4 |
    | boosted, 995 chunks (rule from 60) | 0.0687, 0.2482, 0.5003, 0.7523, 0.9316 | as above | −1.7, −5.4, +0.2, +5.6, +2.4 |
    | E3, 10 chunks | 0.0675, 0.2487, 0.5057, 0.7532, 0.9306 | 0.0696, 0.2510, 0.5003, 0.7488, 0.9306 | −1.5, −1.1, +2.2, +2.2, 0.0 |
    | E1 (C_tG = 1), 10 chunks | 0.0865, 0.2628, 0.5008, 0.7423, 0.9128 | 0.0867, 0.2584, 0.5002, 0.7414, 0.9135 | −0.1, +2.2, +0.3, +0.5, −0.5 |

    For scale, LC on the resolved events is 0.0835, 0.2646, 0.4997, 0.7355, 0.9168. At C_tG = 0 the measured share
    lies 6–15% of the way from the rule toward LC.
  - *The 2 → 6 rule explains about half* of the 2 → 2 discrepancy in |cos θ*| 0.2–0.6 (boosted: −9σ and +9σ against
    rule22). The E1 − nominal shift against rule26 is predicted +0.0173, +0.0073, 0, −0.0079, −0.0171 and measured
    +0.0173, +0.0102, −0.0003, −0.0105, −0.0180 ± 0.0005–0.0009. The outer bins agree; the bins at |cos θ*| 0.2–0.6
    differ by 0.003.
  - *Where the residual lives* (resolved, |cos θ*| > 0.2 folded, measured − rule26, `flow26mtt_res.out`):
    - by m_tt quartile (316–416, 416–484, 484–595, > 595 GeV): +0.0026 ± 0.0007, +0.0025 ± 0.0006,
      +0.0018 ± 0.0005, −0.0000 ± 0.0004;
    - by pT(top) quartile: +0.0022, +0.0021, +0.0018, +0.0008 (± 0.0006).
    - So it sits at m_tt < 600 GeV. Against rule22, one factor k on the s-channel configuration weight fits all m_tt
      quartiles: k = 1.36 ± 0.12, and k = 1 is disfavoured by 2ΔlnL = 8.2 (`flowk_res.out`). This is a description,
      not a cause: rule22 and rule26 themselves differ by up to 0.0015 per quartile.
  - *Not done:* evaluating vibegraph's own AMP2 on the same momenta. That needs a build against its library, which
    the frozen-binary rule excludes. The leading hypothesis [I] is a difference in the per-diagram AMP2. That
    quantity is not gauge invariant (the JAMPs are, and they agree), so it is the one place where two correct
    implementations can differ. This dump is the test that would settle it.
  - *Size for the showers:* the fraction of gg events whose flow assignment differs from rule26 is
    Σ_bins n|Δ|/N = 0.16% (resolved), 0.26% against rule22; at most 0.5% in a single bin (boosted). Both flows are
    physical; the rule is one choice among the conventions for subleading colour, and LC differs from it by up to
    0.03.
- **qq̄ colour singlet and flow criterion (B, D).**
  - E1 and E3 singlet shares against the reweighted nominal are +7.9σ and +7.7σ (0.215%, 0.206% against 0.152%,
    0.149%). This is explained by the generation rule: each sample writes its own point's p_gen, 0.208% at E1 and E3,
    against 0.154% at the SM point.
  - Criterion on all events (`S/read4m/out/vg*P_flow_criterion.txt`):

    | sample | singlet written | p_gen | (c), (a), (b) lowest p | planted relation, p_true binning | shifted join | w_max | N_eff loss qq̄ (all) |
    |---|---|---|---|---|---|---|---|
    | boosted (995 chunks, 672 532 qq̄) | 0.152 ± 0.005% | 0.154% | 0.369 | 6e-111 | ≤ 2e-112 | 8.72 | 3.1% (0.53%) |
    | resolved (161 chunks, 563 125 qq̄) | 0.114 ± 0.005% | 0.121% | 0.0185 (cos, (a)) | 8e-37 | ≤ 3e-79 | 8.82 | 3.2% (0.46%) |
    | E1 (82 chunks) | 0.215 ± 0.006% | 0.208% | 0.080 | 1e-85 | ≤ 1e-140 | 8.73 | 4.2% (0.75%) |
    | E3 (83 chunks) | 0.206 ± 0.006% | 0.208% | 0.035 | 4e-59 | ≤ 2e-140 | 8.73 | 2.8% (0.48%) |

    - All pass at the threshold 6.25×10⁻⁴: c_pass and ab_pass are true in every binning.
    - The resolved cos binning has (a) 0.0185 and (b) 0.0191, the lowest of 16 binnings × tests; a 2σ value among 16
      is not a surprise.
    - The resolved written share lies −1.4σ from its p_gen.
- **Flow weight (steps 1–4)** writes new files `<tag>F_<C>.lhe.gz` and `<tag>F_<C>_ids.npz` next to the old ones.
  - The job reproduces the reviewed recipe on pilot chunk 0 byte for byte.
  - All four samples are complete: E1 82, E3 83, boosted 995, resolved 161 chunks.
  - N_eff/N of the generation point: E1 0.968 → 0.961, E3 0.977 → 0.972, boosted 0.948 → 0.942 (expected 0.942),
    resolved 0.993 → 0.989.
  - **N_eff/N of the 86 EFT hypotheses** (`S/read4m/flow/<tag>/<tag>F_flow_neff.json`), toggle off:
    - Boosted: the minimum is 0.105 (cQj31_p1). 14 singlet four-quark hypotheses are below 0.5: cQj11 and cQj31
      0.105–0.107, ctj1 0.120, ctu1 0.16, cQu1 0.17, cQd1 0.27, ctd1 0.32. None is below 0.1. The pilot had all of
      them ≥ 0.257; this is the heavy-tail drop it warned of.
    - Resolved: the minimum is 0.485 (cQj31_p1), with 3 below 0.5 (pilot chunk 0: all ≥ 0.847).
    - With the toggle on, the same 14 are refused in both samples. Boosted warns for ctWRe_ctGRe_p2 0.476,
      ctWRe_ctWIm_m2 0.267, ctWRe_m2 0.463 and ctWRe_ctWIm_p2 0.375.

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
  - The beams are symmetric and the selections (htj, pT(W_had) > 180 GeV) are T-invariant, so the selected SM
    sample is T-symmetric. A cut on a signed quantity (y_tt̄ > 0, the sign of a pz) is not T-invariant.
  - **T null.** For every T-even estimator (ρ₀₀, Re ρ₊₋, Re D, Δ, Re S) the slope is exactly zero: s = 0 for gg and
    for qq̄, each W charge, in any T-covariant triad and under any T-invariant selection. The triads `top`, `lab` and
    `tt` are T-covariant (`test_ttspin.test_images`); `topBeam`, `pair` and `fixed` are not tested. Under T the
    triad's x and z axes and the fermion reverse and y is kept, so φ → −φ.
  - **The T-odd estimators (Im ρ₊₋, Im D, Im S) are not nulls in a selected sample.**
    - Without a selection on the hadronic side the leptonic W's T-odd slopes vanish in gg. This is measured, not
      derived [M: pooled unfiltered Im S −0.22 ± 0.37 ×10⁻⁴, (d)]. A normal single-top polarisation is T-odd and
      allowed at tree level; the 2 → 2 argument covers only the spin-summed kinematics.
    - The W filter selects the hadronic W's direction, and so the hadronic top's spin. Through the CP-odd, T-odd tt̄
      spin correlation, the leptonic top then acquires a polarisation linear in c, normal to the production plane
      [I: the mechanism].
    - It passed two predictions that the reviewer fixed before running (`reviewer_cs/code/mechanism.py`; old and
      inclusive samples, C_tGIm, lab, Im S ×10⁻⁴). A cut on pT(t_had) with the filter's pass fraction, blind to
      the decay, gives zero (−3.5 ± 2.8, +4.0 ± 4.1). The mirror filter pT(W_lep) > 180 GeV moves the effect to the
      hadronic W, with the same size (+16.1 ± 2.7, +16.8 ± 3.9 against +15.3, +18.9).
    - Its size and sign have no independent known answer. They would need the filtered phase-space integral of
      a · Im S from the MadGraph standalones, or a MadGraph sample with its own reweighting.
    - For C_tGIm it appears in the Im parameters of the leptonic W in the lab frame, not in the top frame [M: every
      split row passes there]. The hadronic W's own parameters stay null, because nothing selects on the leptonic
      side.
    - **qq̄, C_tWIm: a different mechanism** [I; `reviewer_cs/code/mechanism2.py`, old sample: filter +64.9 ± 6.1,
      decay-blind cut +1.5 ± 6.3, mirror filter on the hadronic W +59.3 ± 6.1]. The filter selects a top
      polarisation through the CP-even SM spin correlation, and the T-odd decay coupling C_tWIm acts on it. It is
      visible in the top frame.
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
- *Cost.* Local only: about 10 CPU-minutes, no batch (the review's follow-up: about 15 CPU-minutes more).

### Result [M]
- **(a) Weights.** On 400 events of `vgBoosted_0` (342 gg, 58 qq̄), with the standalone at top width 10⁻⁶:
  - stored a = MadGraph a within 3.4×10⁻⁸;
  - gg: a(CPx) = a(Tx) = −a(x) within 6×10⁻¹⁰, rms a 0.084 (C_tGIm) and 0.036 (C_tWIm);
  - qq̄: CP within 3×10⁻¹⁰; T within 5×10⁻⁶ (the Z width);
  - the CP-even part e = (r(+1) + r(−1))/2 − 1 is invariant under both images to the same precision. The weights are
    exact and exactly odd, and they need no correction.
  - The same on the inclusive configuration (`vg_checks` inclA: its grid and reweight card, seed 3001, 600 events
    regenerated, the first 480 checked, 420 gg; `S/cpnull/incl_check_a.sh`, `out_inclcheck.txt`): stored a =
    MadGraph a within 2.6×10⁻⁸; gg CP and T within 5×10⁻⁹; qq̄ T within 5×10⁻⁶.
  - Both samples were made by vibegraph 762c7ed. Their job files name `vpolgen/tools/bin/vibegraph`, which was last
    modified on 2026-12-09 at 22:51, before either sample.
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
  | resolved pilot chunk 0 / chunk 1 (25k each) | +7.2 ± 2.9 / −2.0 ± 2.9 | — |
  | boosted pilot (100k) | — | **+7.93 ± 1.8 (4.4σ)** |
  | pooled (resolved chunks 0 and 1) | −0.22 ± 0.37 (χ² 1.0/3) | **+8.02 ± 1.21 (6.6σ; χ² 44.2/3)** |

  - Three independent samples with the filter agree.
  - The unfiltered samples pool to −0.6σ. Resolved chunk 0 alone was a surprise: +2.5σ from zero, and 2.3σ from
    the inclusive sample in the same phase space. Chunk 1, the direct test, gives −2.0 ± 2.9; the two chunks
    together give +2.6 ± 2.0 (`S/cpnull/chunk1.py`, `out_chunk1.txt`).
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
  - tests: ⟨(f − f∘T)/2⟩ per lepton charge, in gg and qq̄, and ⟨(f − f∘CP)/2⟩ in gg; both frames, unweighted by any
    EFT. pp → qq̄ is not CP-symmetric, so the qq̄ CP rows are not a null and are left out (`S/cpnull/smcount.py`);
  - samples: boosted, resolved, inclusive, old 940k, E1, E3;
  - 60 tests: 2 below p 0.01 against 0.60 expected (P 0.12), Fisher p 0.21, KS p 0.65. The lowest is resolved
    chunk 0's gg lab ℓ⁺ row (p 0.002, Im D of the hadronic W⁻ at −3.8σ). The inclusive sample, in the same phase
    space with 19× the events, gives −0.9σ there; chunks 0 and 1 together give 2.9/6 (p 0.82).
  - **Observation: qq̄ CP, not a null** (`reviewer_cs/code/qqcp.py`; ⟨(f − f∘CP)/2⟩ of the W⁺, unweighted).
    - qqA (350k qq̄), top frame: 19.5/8 (p 0.012); the old sample with the filter offline: 21.8/8 (p 0.005).
    - The other 10 of the reviewer's 12 rows pass, a global p of about 6%. The 12 qq̄ rows of (b) pass (lowest
      p 0.07).
    - If real, it is the CP asymmetry of the qq̄ initial state in pp (the quark carries the larger momentum
      fraction), seen through the W decay angles: a property of the SM sample, not a defect. To become a test, it
      needs an LO prediction, for example the MadGraph standalone over the same events.
- **(e) Copy groups.** They make up 0.61% of the records and 1.7% of the weight (largest M 27). For C_tGIm, lab, gg,
  the χ² is:
  - collapse on: 34.9;
  - collapse off (copies counted as independent): 36.1;
  - single records only: 34.8;
  - copy groups only: 17.8/16.

  Not involved.
- **(f) The earlier 2.8σ.** It was C_tWIm, gg, top frame of the vg_checks inclusive sample (original null 33.2/16).
  It is a different coefficient, frame and set of parameters from today's failure, so not a repeat. It is a
  fluctuation by the look-elsewhere count, and not a weight defect of that sample:
  - it is the smallest p of 38 T-null tests, which happens by chance with probability 0.17;
  - check (a) passes on the inclusive configuration (above).
  - In the corrected nulls it is the inclusive T null of C_tWIm top, 25.0/10 (p 0.005; Re ρ₊₋ of the W⁺ −3.0σ), and
    its CP null 19.1/8.
  - Pooled with the old, resolved and boosted samples: T null 13.1/10 (p 0.22), CP null 13.3/8 (p 0.10).
  - **At 4M (recorded 2026-12-17): not reproduced.** C_tWIm, gg, top frame: resolved T null 9.2/10 (p 0.52), CP null
    6.8/8; boosted T null 15.8/10 (p 0.10), CP null 8.9/8 (`S/read4m/out/vgResolvedP_rule.txt`,
    `vgBoostedP_rule.txt`). The unfiltered resolved sample covers the inclusive sample's phase space with 8.5 times its
    gg events; a real effect of the inclusive excess (25.0 − 10 on 407k gg events) would give about 10 + 130 there.
  - The old sample (2× the gg events, same phase space) gives 10.5/10. A real effect of the inclusive size would
    give about 40 there.
  - **Open (not a null; decided by rule item 6).** In the same row, the CP-odd T-odd part with the filter (Im S of
    the W⁺, ×10⁻⁴; `S/cpnull/twim_top.py`) is:
    - old +1.07 ± 0.89, inclusive −3.89 ± 1.23, boosted pilot −1.28 ± 0.73, resolved pilot (chunks 0–1, filter
      offline, 3067 gg events) +7.90 ± 3.76;
    - χ² 11.1/2 (p 0.004) for one common value over old, inclusive and boosted. Inclusive, resolved and boosted are
      the same physics after the filter (same binary and cards, own grids; old differs in the PDF) and disagree at
      χ² 10.0/2 (p 0.007). Resolved lies 2.4σ from boosted, on the side opposite to the inclusive sample.

    The quantity was picked after looking (the reviewer's −3.2σ), and the filter makes it non-zero in principle. A
    fluctuation remains possible; so does a sample-dependent defect of the production (for example a grid-dependent
    bias of the kinematics [I: untested]), which no null of the rule would see. One 4M sample cannot tell which:
    it says only which pilot is far from it. The route to a decision is rule item 6, boosted 4M against resolved 4M
    with the filter offline. On this quantity the expected errors are about 0.12 (boosted) and 0.42 (resolved,
    about 245k filtered gg events), so a difference of the pilots' size (9 × 10⁻⁴) would be 20σ.
- **(g) Look-elsewhere.** Over the independent samples (boosted, resolved, inclusive, old, qq̄-only, EW-only; E1 and
  E3 for the SM tests):
  - T null: 38 tests, 1 below 0.01 (0.38 expected), Fisher p 0.47, KS p 0.64;
  - gg CP null: 16 tests, none below 0.01, Fisher p 0.37;
  - SM tests: 60, as in (b);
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
  "the production nominal tests it at no cost (4.5, CP-odd null)" is wrong. The old null never tested the event
  density either: it was weighted by a, as the planted defect shows, so nothing is lost by the change. The direct
  tests are:
  - the SM T/CP symmetry tests of (b), for T-odd and CP-odd defects;
  - the single-W parameters against LO (17.1/16 and 15.0/16 on the pilot), for CP-even and T-even defects.
- **The single-W comparison under the filter.** LO with unpolarised tops is not a null for the filtered sample at 4M
  precision: through the SM spin correlation the filter polarises the tops [I].
  - The filter selects the hadronic W's direction; nothing selects on the leptonic side. The two Ws are protected
    for different reasons:
    - leptonic W: its top is polarised through the spin correlation, but its direction is not selected. A top
      polarisation leaves the top-frame ρ₀₀ and Δ unchanged once the W direction is integrated over: each
      helicity's angular term 1 + α_λ P cos θ integrates to its fraction. Its off-diagonal elements and its lab
      frame move.
    - hadronic W: its direction is selected, but its top is unpolarised, because nothing selects on the other side
      and the tops are unpolarised at LO. All 8 of its top-frame parameters are therefore nulls.
  - The statistic is valid only for a selection on one W's direction and nothing on the other side. A cut on both W
    directions (pT(W_had) together with pT(W_lep), or a lepton cut) polarises each top and selects its W direction,
    and moves ρ₀₀ and Δ [I: derivation, not measured]. Being blind to the decay angles is not enough.
  - Measured on the unfiltered samples, filter offline against the rest (`S/cpnull/filterW.py`,
    `out_filterW_diag.txt`):

    | sample | top frame, 16 parameters | top frame, ρ₀₀ and Δ | lab frame, ρ₀₀ and Δ |
    |---|---|---|---|
    | old | 26.4/16 (p 0.05; W⁺ Re ρ₊₋ −3.3σ) | 2.1/4 | 249/4 |
    | inclusive | 11.1/16 | 5.2/4 | 111/4 |

    (The lab-frame comparison is raw, without the per-event LO, so it also contains the kinematics.)

    The rule therefore uses, for the boosted sample, the nulls under the filter: all 8 top-frame parameters of the
    hadronic W, ρ₀₀ and Δ of the leptonic W, and the Legendre moments l = 3..8 of both. It uses all parameters for
    the unselected resolved sample.

### Stopping rule (fixed 2026-12-12, before any 4M data; for plan 4.5)
Replaces the plan's "CP-odd null" rule. It is applied per sample to the boosted 4M and resolved 4M nominals, the
samples used for EFT results. The rates below are the rule: the totals' thresholds are recomputed by the same toys
from each sample's own covariance.

Code:
- `cpoddNull.py --events <ev.npz> <records>`, then `cpoddNull.py --rule <ev.npz> <rule.json> --scale 1`: items 1–4;
- `singleW.py --report <sums>`, the line "stopping-rule statistics": item 5;
- `cpoddNull.py --cross <ev boosted.npz> <ev resolved.npz> <cross.json>`: item 6.

Items 1–5 apply to each sample, item 6 to the pair. The sample alarms if any of these holds:
1. **T-null total** over 8 rows (C_tGIm and C_tWIm × gg and qq̄ × frames top and lab; 80 T-even parameters) is above
   its toy 99% quantile. On the pilot: 117.0 (the nominal χ²(80) value is 112.3; the toy variance is 202 against
   160, because the rows share events).
2. **gg CP-null total** over 4 rows (32 combinations) is above its toy 99% quantile. On the pilot: 55.8 (nominal
   53.5).
3. **Any one of these 12 rows** has χ² probability below 0.001.
4. **Any of the 10 SM symmetry tests** has p below 0.001:
   - ⟨(f − f∘T)/2⟩ (6 T-odd parameters) in gg and qq̄ × top, lab × ℓ⁻, ℓ⁺;
   - ⟨(f − f∘CP)/2⟩ (8) in gg × top, lab.
5. **Single-W parameters against LO** have p below 0.001:
   - boosted: the "selected" statistic (the hadronic W's 8 top-frame parameters, the leptonic W's top-frame ρ₀₀
     and Δ, Legendre l = 3..8 of both; 22 dof);
   - resolved: "top" (16 parameters and the Legendre moments; 28) and "lab" (16).
6. **Boosted against resolved** (rule item 6, the cross-sample test of the parts that are not nulls). Both samples
   are cut at pT(W_had) > 180 GeV offline, which leaves the same physics in two independent samples with their own
   grids. For each of 12 vectors the χ² of the difference with the summed covariance has p below 0.001:
   - the 8 slope rows (C_tGIm and C_tWIm × gg and qq̄ × top and lab) with all 16 single-W parameters;
   - the 4 unweighted means of the 16 parameters (gg and qq̄ × top and lab).

   It catches a sample-dependent defect in the parts of the distributions the EFT fit uses, which no null does. It
   is also the known answer for the filtered off-diagonal and lab-frame single-W parameters that item 5 leaves out,
   without LO. Test: `tests/test_cpoddNull.py` (two samples of the same physics above the cut drawn from different
   proposals with their weights, and different physics below it; the χ² is χ²(16); the test fails without the
   offline cut, with one sample's covariance doubled, with unweighted means, or with a coefficient dropped).

**False alarms** (toys, 200k):
- items 1–3 together: 2.6% (each total 1.0%, the rows 1.1%);
- item 4: ≤ 1.0%;
- item 5: ≤ 0.1% (boosted, one statistic of 22 dof), ≤ 0.2% (resolved). Each is one χ² at its tail
  probability; Gaussian toys from its covariance return the same by construction, so the rate rests on the
  per-event covariance (the report prints the per-chunk scatter error beside it);
- item 6: ≤ 1.2% (12 χ² values at 0.001).

That makes ≤ 3.7% (boosted) and ≤ 3.9% (resolved) per sample, and ≤ 8.7% for the two samples with item 6. The
reviewer's `rulecal.py` gives the same toy variances (201, 74) and, at the nominal thresholds, 1.9% and 1.6% for the
totals.

**Power at 4M** (`rule_*.json`, `detectable_slope`). Take a spurious slope in one T-even parameter that one row alone
detects at p < 0.001 with probability 90%. Its size, the median over the parameters of the top and lab rows, ×10⁻⁴:

| row | boosted (pilot × 40) | resolved (chunks 0–1 × 80) |
|---|---|---|
| C_tWIm, gg | 1.2–1.5 | 1.6–1.9 |
| C_tGIm, gg | 3.2–3.6 | 2.7–3.0 |
| C_tWIm, qq̄ | 5.5–6.7 | 5.4–6.2 |
| C_tGIm, qq̄ | 8.1–8.7 | 4.2–4.6 |

- This confirms the reviewer's 1.5, 3.6, 6.5–6.8 and 8.8 for the boosted sample. Mine are slightly lower in the top
  frame, because they use the inverse covariance (correlations included) rather than the parameter's own error.
- For scale, the CP-even ρ₀₀ slope in C_tW is 0.061.
- Item 5 detects a shift of one W's top-frame ρ₀₀ of about 0.0043 (boosted, either role) or 0.0046 (resolved),
  λ₉₀ = 44.7 (22 dof) or 48.5 (28 dof); its error at 4M is 0.00067 (`S/review_lhe_fix/singlew_parts.py`).

**On the pilots** (`S/cpnull/rule/`): every row, total and SM test passes.
- Boosted: T 64.6/80, CP 28.9/32, lowest row p 0.12, lowest SM test p 0.23; item 5 "selected" 30.2/22 (p 0.11;
  `S/review_lhe_fix/singlew_role/`). Its parts: hadronic W 7.3/8 (off-diagonals 5.8/6), leptonic ρ₀₀ and Δ 0.1/2,
  Legendre 21.8/12 (p 0.04).
- Resolved chunks 0 and 1: T 50.8/80, CP 28.2/32, lowest row p 0.16, lowest SM test p 0.11; item 5 "top" 24.0/28,
  "lab" 15.6/16.
- Item 6 (`S/cpnull/rule/cross_pilots.json`): all 12 vectors pass, from 11.5/16 to 29.4/16 (slope C_tGIm qq̄ lab,
  p 0.022). False alarms ≤ 1.19%.
- **Observation: the Legendre moments l = 3..8.** They vanish for any spin-1 state, so they are nulls in every
  sample. Ordered by role they give 21.8/12 (boosted), 20.3/12 (resolved) and 12.1/12 (inclusive, 460k events);
  together 54.2/36 (p 0.026). Ordered by charge they give 14.7, 16.1 and 19.5/12, together 50.3/36 (p 0.057).
  - The largest pulls lie in different moments and Ws: boosted hadronic l = 3 −3.1σ; resolved leptonic l = 6
    +3.6σ; inclusive W⁺ l = 3 −2.4σ. A common defect would repeat.
  - The subset was looked at after the boosted part came out at p 0.04, so the combination is a post-hoc
    selection.
  - Settled by the test below on 12 other samples: a fluctuation.

**An alarm** stops the use of the sample for EFT results until the cause is known. The first step splits the chunks
into two halves: a defect appears in both halves, a fluctuation in one. An item-6 alarm points at the pair: it stops
the EFT use of both samples, and the split into halves is done per sample, each half against the other sample. The
lead or the user decides what follows.

**Not in the rule:**
- the qq̄ CP tests (not a null in pp);
- the plain 16-parameter rows (the filter effect);
- qq̄ C_tWIm against the EW prediction (QCD through the filter);
- the open CP-odd part of (f) as a null; item 6 compares it between the samples.

### Legendre moments l = 3..8 of the W decays (2026-12-12)
The lead asked to settle the excess of the observation above on every vibegraph sample at hand, not at 4M.

**Method card** (written before the code).
- *Definition.* For each W, θ is the angle of its fermion (pdgId > 0) in the W rest frame. The frame is reached by
  pure boosts laboratory → tt̄ → parent top → W from the LHE four-vectors of the records (`lheTruth`). The z axis
  is the W direction in the top rest frame (`ttspin.kinematics`, `frameTriads('top')`, as in `singleW`).
  - The fermion is ν for W⁺ → ℓ⁺ν, ℓ⁻ for W⁻ → ℓ⁻ν̄, the up-type quark for a hadronic W⁺ and the down-type quark
    for a hadronic W⁻.
  - So the four categories role × charge are also the four decay types.
  - Moments: m_l = Σ w P_l(cos θ) / Σ w, for l = 3..8 and each category: 24 per sample.
- *Copies and covariance.*
  - Records with identical momenta (vibegraph's copies in uncollapsed files) are merged into one event with the
    summed weight. A collapsed file already carries M × w.
  - The covariance is that of a ratio estimator over the merged events,
    Σ_i z_i z_iᵀ with z_ki = w_i I_ki (P_l(c_i) − m_k) / Σ_j w_j I_kj (I: the event has category k).
  - The bootstrap of merged events and the scatter of chunk means check it.
- *Prediction: zero in every sample, for every l ≥ 3.*
  - Reason: the fermion pair comes from a single vector boson. Its spin-1 part and, off shell, its time-like spin-0
    part give an angular distribution in the d¹ functions of θ, so only l ≤ 2. This holds for any polarisation,
    production process, EFT point, W virtuality, fermion mass and selection on the W momenta.
  - Conditions:
    - every diagram goes through the W (decay-chain syntax);
    - nothing selects on the decay products (`cut_decays = F` in every run card of the samples: checked);
    - the frame is the rest frame of the stored W momentum, equal to the sum of its daughters;
    - the axis does not depend on the decay (a rotation keeps l).
- *What could fake a non-zero value.*
  - heavy weight tails, making the χ² not χ²: N_eff/N and the largest weight's share, plus the bootstrap;
  - copies counted as independent: the merge;
  - a stored W momentum that is not the sum of its daughters: checked on the LHE files;
  - the boost sequence: a pure-boost chain, so the axis is only rotated, which is harmless;
  - fermion masses: harmless (above), so the missing τ and the e/μ masses do not matter;
  - a selection on the W mass window (`bwcutoff`) or on the W momentum (the filter): harmless;
  - a hidden cut on decay products: the run cards, and the planted cut below.
- *Validation.*
  - Planted moment: each event is reweighted by 1 + ε P₄(cos θ) of the hadronic W⁺, with ε sized to move the
    pooled l = 4 moment by 1σ and by 5σ. The recovered shift, in units of its error, must equal the injection.
  - Planted cut on a decay product: pT(ℓ) > 30 GeV on the leptonic W. It must give l ≥ 3 moments far from zero.
  - The no-information control is MadGraph + MadSpin events (`madspin6M`), where the same theorem holds.
- *Reuse.* `wwState.events`, `ttspin`, `singleW.byRole`. The per-event moments, the merge and the ratio
  covariance go into `studies/vpol/legendreCheck.py`, thin over those.
- *Cost.* Local, about 15 CPU-minutes under `nice` on about 3.5M vibegraph and 1.5M MadGraph events. No batch.

**The test, fixed before looking** (2026-12-12, after the reviewer's controls; `legendreCheck.TEST`).
- *Statistic.* The sum over the test samples of each sample's χ² of its 12 role-ordered moments (hadronic W, l =
  3..8; leptonic W, l = 3..8), each with its own per-event covariance on merged records. It is compared with
  χ²(12 S).
- *Threshold.* p < 0.01 means a defect of the decay sampling: the production stops and the lead goes to the user.
  p ≥ 0.01 means a fluctuation. Every other number (other orderings, subsets by l, combined moments, pulls) is
  descriptive.
- *Test samples.* Boosted, resolved and inclusive already produced the observation, so they are not test samples.
  The test samples are the other vibegraph samples with records:
  - old (`vg/prod`, 940k, no filter);
  - E1, E2 and E3 pilots;
  - the qq̄ singlet pair (`vgQQS`, O file only: S has the same events);
  - the two QCD-only qq̄ samples (`vgQQSqcd`, `vgQQSqcdT`, own grids);
  - the qq̄ counting sets `vgQQSsm`, `vgQQE1` and `vgQQE3`;
  - `vg_checks` qqA (qq̄ full) and qqEW (qq̄ electroweak only).

  The pure-EW `qqEWonly` set has no records and is not used.
- *Exclusion.* A sample is dropped if its records show a cut on decay products: an edge at lepton pT 10 GeV or
  |η| 2.5, or at quark-pair ΔR 0.4 (`legendreCheck.py records`, run before the moments). By the cards:
  - `cut_decays = F` everywhere except `boosted_cutdecays_np0`, which is not used;
  - `htjmin = 180` only in samples with the W filter at 180, which implies it (H_T ≥ pT(q₁) + pT(q₂) ≥ pT(W_had)).
- *Planted defects the test must flag.* (1) Reweight by 1 + ε P₄(cos θ) of the hadronic W, ε = 0.02 (expected
  combined shift about ε/9 = 0.0022, against an error of about 0.0002). (2) The offline selection lepton pT > 10 GeV
  and |η| < 2.5.
- *Controls reported apart.* Boosted, resolved and inclusive (descriptive), and MadGraph + MadSpin events
  (`madspin6M`, 10 of 40 files).

**Result [M]** (`S/review_lhe_fix/legendre/report.json`; `legendre_report.sh`, `legendre_cut.py`,
`legendre_lhe.sh`).
- **Verdict: a fluctuation.** The fixed test over the 12 test samples (3.41M events) gives 159.8/144, p 0.17. The
  observation on boosted, resolved and inclusive does not repeat.
- Descriptive, on the same 12 samples:
  - the combined moments are 9.3/12 (p 0.68) by role, 8.8/12 by charge and 21.7/24 in the full ordering, so there is
    no common distortion;
  - the 144 pulls have mean −0.06 and standard deviation 1.06 (KS p 0.59), with 1 beyond 3σ against 0.39 expected;
  - per sample, 4.7 to 23.7 per 12 dof; the lowest are qq̄ singlet 23.7 (p 0.022) and qq̄ EW 22.6 (p 0.031), 2 below
    0.05 against 0.6 expected;
  - of the 58 descriptive statistics (orderings × subsets, summed and combined), the lowest are role l = 8 (40.8/24, p 0.018) and the full
    ordering's total (330.4/288, p 0.043), expected from the count.
- **Errors are right.**
  - The bootstrap (200 resamplings of merged events) over the analytic error is 0.997 on average (0.89–1.11, the
    bootstrap's own 5% noise).
  - The scatter of the per-file moments against their per-event errors agrees, e.g. old 607/552 (p 0.05), qqS
    580/540, qqSqcdT 734/756, qqA 155/156.
  - Weights are mild everywhere: N_eff/N 0.98–1.00, except E2 at 0.82 (one chunk, largest weight 0.4% of the sum).
- **Conditions checked.**
  - Records: no sample has an edge on decay products (`records`). In every sample 3.2–4.8% of the charged leptons
    are below pT 10 GeV, 4–14% beyond |η| 2.5, and 0.1–11% of the quark pairs below ΔR 0.4.
  - LHE files: the stored W equals the sum of its daughters to 9×10⁻¹¹ of its energy. Checked on 7 files of the
    production chain (boosted, resolved, E1, E2, E3, qq̄ E1, QCD-only), up to 20 000 events each; the daughters are
    massless.
  - Build: every sample's jobs used `vpolgen/tools/bin/vibegraph` (0.4.0, sha256 `323decd801a3a27d…`). It was last
    modified 2026-12-09 22:51, before the earliest of these samples (old, submitted 23:55 that day).
- **Planted defects.**
  - (1) Reweighting by 1 + 0.02 P₄(cos θ) of the hadronic W gives 281.4/144 (p 6×10⁻¹¹): flagged.
  - (2) The lepton selection pT > 10 GeV and |η| < 2.5 gives 175.9/144 (p 0.036): **not flagged**.
    - The test is weakly sensitive to mild cuts on decay products. The leptons below 10 GeV sit at backward
      cos θ_ℓ, but in a smooth distribution (≈ 0.32, 0.21, 0.15, … over ten bins). Removing them changes mostly
      l ≤ 2, and ⟨P₄⟩ only by 7×10⁻⁴ (2.5σ on the old sample).
    - pT > 20 GeV moves it less; pT > 30 GeV is flagged (659.8/144, p 5×10⁻⁶⁷; old's leptonic l = 4 moves by 18σ).
    - The test therefore detects defects that distort the decay distribution sharply in cos θ, such as a sampling
      defect. The records check above, not this test, rules out decay-product cuts.
- **Controls.**
  - MadGraph + MadSpin (1.5M events): 7.9/12.
  - Boosted 21.8/12, resolved 20.3/12, inclusive 12.0/12, as before (with copies merged now).

### Production recipe (revised 2026-12-12 after both rounds of the code review; the lead submits)
Code (all under `analysis/studies/vpol/`):
- `gen/submit_vg.py`: the generation jobs and the merge;
- `gen/submit_weights.py`: the per-chunk weight checks on condor;
- `lhePilotReport.py`: the read-back.

`$S` and `$EOS` as at the top of this card. Run from `analysis/studies/vpol/gen` with the system python3, except
where the LCG view is named.

**Before submission.**
- A grid proxy with at least 72 h left: `voms-proxy-init -voms cms -valid 192:00`. `--proxy-hours` checks it.
- **`/uscms_data` must stay writable to the end of the production.**
  - The jobs return their json, ids and log there, about 0.1 MB per chunk: 0.13 GB for the 1321 chunks.
  - On 2026-12-12 `quota -s` shows 213 GB against the 200 GB soft limit, with 6 days of grace (to about
    2026-12-18). After the grace every write fails, so the returned files fail and the jobs go on hold.
  - So before submission the area must be below 200 GB, or the grace must outlast the production by a margin. The
    boosted sample's 995 jobs take about a day on the pool. Deleting data is the user's decision.
- `eosquota -g lpcpfnano`: 96.2% used, 13 TB free on 2026-12-12. The production writes about 32 GB.
- The cards and grid of each sample go to EOS next to its files, once:

  ```
  tar czf <tmp>/<tag>_cards.tgz --exclude condor -C $S/cards <sample>
  xrdcp -s --posc <tmp>/<tag>_cards.tgz $EOS/<tag>/        # LCG view
  ```

- The inputs:
  - grids, by sha256:

    | Sample | Grid sha256 |
    |---|---|
    | boosted | `70bb885dcb1355302984490c47dfbc631dfbefbb4f8013edc0df06f68c5e9195` |
    | resolved | `fbaa8237136c86630a40281f42af7a5363fc9f3a7603fd9da661861b90ace9f2` |
    | E1 | `1acd8002cbd65e439492812e760814a098b173cc588aa06dd5cfb66fffdce1ad` |
    | E3 | `c08daaebcf1711e980a5104a137da632d72bfce0d610fc6e54b47ff70c336ba4` |

  - the binary: vibegraph 0.4.0 (762c7ed), `vpolgen/tools/bin/vibegraph`, sha256 `323decd801a3a27d…`;
  - the weight checks' standalone: `vpolgen/standalone/TTsemi_smeftsim` (MadGraph 3.6.4 `output standalone` of the
    production process; `lib/libmatrix.a` sha256 `5d475ec0793c3b49…`), with its reference card in the repository
    (`gen/cards/smeft_base_card.dat`).
- **The inputs are frozen at submission.**
  - `submit_vg.py` copies `lheChain.py`, `lheTruth.py` and the job script into `<cards>/condor/<tag>/inputs_<chunk0>/`
    (submissions made before 2026-12-12 evening keep the job script in `<cards>/condor/<tag>/job.sh`, which nothing
    rewrites any more). It writes there the sha256 of every input (binary, grid, reweight card, systematics
    argument, notes, both scripts), and each job verifies them before it starts. An edit of the worktree, the grid or the binary during the production
    therefore cannot change later chunks: a job whose inputs differ exits and goes on hold.
  - The submission's arguments and hashes are appended to `<cards>/condor/<tag>/submitted.json`.

**Submission: one per sample, new seeds, chunks from 0.**

```
python3 submit_vg.py $S/cards/boosted  vgBoostedP  --production --jobs 995 --nevents 5000  --seed0 110000 --ptmin 180  --outdir $EOS/vgBoostedP  --memory 1000
python3 submit_vg.py $S/cards/resolved vgResolvedP --production --jobs 161 --nevents 25000 --seed0 210000 --ptmin none --outdir $EOS/vgResolvedP --memory 1000
python3 submit_vg.py $S/cards/E1       vgE1P       --production --jobs 82  --nevents 60000 --seed0 310000 --ptmin 180  --outdir $EOS/vgE1P       --memory 200
python3 submit_vg.py $S/cards/E3       vgE3P       --production --jobs 83  --nevents 60000 --seed0 510000 --ptmin 180  --outdir $EOS/vgE3P       --memory 200
```

- Batch-jobs pilot: a sample may first be submitted with a few jobs (`--jobs 5`), its outputs inspected (counts,
  log, the files on EOS, one read-back), and then the rest with `--chunk0 5 --jobs <N − 5>`. `submitted.json` then
  holds both submissions, and the merge checks that they have the same inputs.

| Sample | Events per job | Jobs (4M) | CPU-h | On EOS (LHE + records) |
|---|---|---|---|---|
| boosted | 4020 | 995 | ≈ 1140 (1.0 s per event; jobs 0.8–1.5 h) | 9.4 + 4.0 GB |
| resolved | 24 920 | 161 | 240–440 (0.22–0.39 s per event; jobs 1.5–2.7 h) | 9.3 + 3.9 GB |
| E1 | 48 900 | 82 | ≈ 225 (2.2–3.3 h per job) | 1.7 + 0.8 GB |
| E3 | 48 650 | 83 | ≈ 45 (0.5–0.6 h per job) | 1.7 + 0.8 GB |

- The memory requests follow the measured peaks: 735 MB (boosted, resolved; lheTruth) and 118 MB (E1, E3).
- Every jdl excludes node cmswn2269.
- The total, about 1650–1850 CPU-h, exceeds the plan's production budget (resolved 240 alone): the lead's or the
  user's decision.
- Guards:
  - the job refuses to start when either output file of its chunk is already on EOS;
  - `submit_vg.py` refuses chunks that have counts or a log in the logs directory, or that overlap an earlier
    submission;
  - a failed job goes on hold without its json.
- Recovery of a failed chunk:
  - check its files on EOS (deletion is the user's decision);
  - remove its local log and ids;
  - release the held job (`condor_release`); it keeps its submission's frozen inputs. A new submission of the same
    chunk is refused as an overlap.
  - A job that was removed instead (`condor_rm`, or a hold that cannot be released): after the first two steps,
    `python3 submit_vg.py $S/cards/<sample> <tag> --production --resubmit C [C ...] --memory <MB>`. The chunks run
    again with their submission's frozen inputs, which are checked first against its `sha256.txt`. They keep the
    submission's seed0 + C, nevents, ptmin and outdir. The chunks are recorded in that submission's `resubmitted`
    list in `submitted.json`, and the merge checks them as before. Never edit `submitted.json` by hand.

**After** (each check names its tool).
1. Plan 4.5's per-chunk weight checks, on condor, 20 chunks per job:

   ```
   python3 submit_weights.py $S/weights/vgBoostedP  $EOS/vgBoostedP  vgBoostedP  $S/cards/boosted/reweight_card.dat  0 994
   python3 submit_weights.py $S/weights/vgResolvedP $EOS/vgResolvedP vgResolvedP $S/cards/resolved/reweight_card.dat 0 160
   python3 submit_weights.py $S/weights/vgE1P       $EOS/vgE1P       vgE1P       $S/cards/E1/reweight_card.dat       0 81 --point ctGRe=1
   python3 submit_weights.py $S/weights/vgE3P       $EOS/vgE3P       vgE3P       $S/cards/E3/reweight_card.dat       0 82 --point ctWRe=1
   python3 submit_weights.py $S/weights/<tag> --summary <tag> 0 <last> [--point ...]   # exits 1 unless every chunk passed
   ```

   - Each chunk runs `eft --n 5` and, for the nominal samples, `syst --n 5`. Every `worst` must be ≤ 10⁻⁶.
   - Cost: about 10 s of CPU per chunk plus the copy, about 4 CPU-h in all (67 jobs).
   - The scripts and the standalone are packed at submission (`weights_inputs.tgz`).
2. Normalisation: `python3 submit_vg.py $S/cards/<sample> <tag> --merge --production --outdir $EOS/<tag>` (LCG
   view). It refuses unless:
   - every submitted chunk has its counts;
   - no chunk outside the submissions is present;
   - every chunk's provenance equals its submission's: the sha256 of all inputs, ptmin, nevents, and seed = seed0 + C;
   - both of every chunk's files are on EOS, the LHE file at its logged size.

   It writes `<tag>_lhe.json` (σ, the integration σ and its error, N_eff) to EOS. The records stay per chunk.
3. Read-back: `python3 lhePilotReport.py readback <one chunk .lhe.gz> <its json>` (LCG view). Pythia reads every
   event; the weights sum to Σw and the `<init>` cross sections to σ.
4. The read on condor, `gen/submit_read.py` (system python3; the records stay on EOS and are copied to the worker;
   only small outputs return; memory measured: 5.2 GB peak for a 4M sample, the compare 2 samples):

   ```
   R=$S/read4m/out; C=$S/cards
   python3 submit_read.py $R sample vgBoostedP  $C/boosted/condor/vgBoostedP   --rule --ptmin 180 --memory 10000 --disk 12
   python3 submit_read.py $R sample vgResolvedP $C/resolved/condor/vgResolvedP --rule --memory 10000 --disk 12
   python3 submit_read.py $R sample vgE1P $C/E1/condor/vgE1P --ptmin 180 --memory 10000 --disk 8   # and vgE3P
   python3 submit_read.py $R compare vgE1P $C/E1/condor/vgE1P vgBoostedP $C/boosted/condor/vgBoostedP --hyp ctGRe_p1 \
     --memory 16000 --disk 10                                                   # vgE3P: --hyp ctWRe_p1
   python3 submit_read.py $R readback vgBoostedP $C/boosted/condor/vgBoostedP 0 62 176 630
   python3 cpoddNull.py --cross $R/vgBoostedP_cross.npz $R/vgResolvedP_cross.npz $R/cross.json   # rule item 6, local
   ```

   `sample` writes the pilot summary, the single-W sums and report (item 5), the Legendre test and, with `--rule`,
   items 1–4 and the vectors of item 6 (`--cross-vectors`).
5. The flow-correction weight (card below, production steps 1–4): `gen/submit_flow.py`, one chunk per sample first,
   then the rest; `submit_flow.py <logs> --neff <tag> 0 <last>` writes `<tag>F_flow_neff.json`;
   `submit_read.py $R criterion <tag> <counts>` recomputes the reliability tests on the whole sample.

**Chunks with more records than requested (2026-12-12).** Some chunks have `records_in` above `nevents`:
- vgBoostedP: 13 of 981 chunks, 5001–5005;
- vgResolvedP: chunk 109, 25 001;
- vgE1P: chunk 15, 60 001;
- vgE3P: none.

**Cause.** The copy groups are completed, by design. vibegraph writes an overweight event ⌊w⌋ + Bernoulli(frac w)
times and checks the count only after the last copy. A chunk can therefore overshoot by less than one event's
multiplicity rather than truncate the last event's copies, which would bias it low (vibegraph 762c7ed,
`lhef/emit.rs`, `EmitPlan::nevents` and `Quota`).
- **The files agree.** In 11 of the 15 chunks, the copy group that straddles `nevents` passed the filter, and it
  ends exactly at `records_in` (`genIndex` + M; e.g. boosted chunk 176, a group of M = 11 from record 4994). In the
  other 4, that group was filtered out.
- **The rate agrees.** Overshoot happens when the request ends inside a group, so its rate is the share of repeated
  records. Expected: 13.9, 0.5, 0.3 and 0.6 chunks; observed: 13, 1, 1 and 0.
- **The pilots.** None of the 31 pilot chunks overshoots; 0.5 were expected. Earlier, one `vgQQSsm` chunk had 12 003
  of 12 000.

**No bias.**
- **Normalisation.** σ = Σw / Σ`records_in` (`lhePilotReport.normalisation`, `mergeProduction`) counts the records
  actually generated. The overshoot is 26 of 4.9M records in boosted (5×10⁻⁶) and 1 in resolved and in E1.
- **Multiplicity and weighted means.** The stop is decided only after a group is complete, from the groups written so
  far. By Wald's identity, Σ M and Σ f·M over the chunk's groups then have the expectations of a fixed number of
  groups, so weighted means and N_eff behave as for any sample of whole groups. The straddling group is the last group
  in every chunk, overshoot or not. Truncating it is what would bias.

**Nothing assumes exactly `nevents` records** (searched: `lheChain.py`, `lhePilotReport.py`, `lheTruth.py`,
`colourFlow.py`, `checkLheWeights.py`, `submit_vg.py`, `submit_shower.py`, `submit_weights.py`).
- The counts, the merge and the read-back use the counted `records_in` and `events_out`.
- `submit_shower.py` slices the events a file holds. Its `--chunk-events` only sizes the memory request.
- The event id N = 100000·C + I needs I < 100000. `lheChain.eventId` refuses anything else, and the largest chunk
  holds 60 001 records.
- `nevents` is compared only as a provenance string (the requested value, as logged).

Flow weight (after the code review): steps 1–4 of the card ("production steps"), writing new files next to the
existing ones. Cost: 0.03 CPU-h per 4M sample for the generation-point weight and about 1.5 CPU-h for the 86 p_true(h).

qq̄ singlet pair shower (Pythia; the per-event seeding of `vpolgen --seed-replica` makes O and S shower alike):
`python3 submit_shower.py P0 --lhe $EOS/vgQQS/vgQQSO_{0..45}.lhe.gz --name qqSO_P0 --seed-replica 0 --records --dest
<EOS dir>`, and the same with `vgQQSS_` and `--name qqSS_P0`. The job seed depends on card, chunk, part and
`--seed-offset` only, so the two names get the same seeds. The analysis takes S where u < p, else O, from
`vgQQSO_<C>_flow.npz` (V1–V4 passed: ⟨p⟩ 0.3977 ± 0.0006 against 1 − σ_QCD/σ = 0.3968 ± 0.0008, closure
9×10⁻¹⁶, a rerun is byte-identical, a swapped pair is refused).

## Checks so far
| Check | Known answer / criterion | Result [M] | Planted defect → result |
|---|---|---|---|
| scale, PDF, α_s weights vs LHAPDF (`checkLheWeights.py syst`), 100 events of an inclusive file with the 211 weights (`vg_checks/cost/bench_out/bench/syst_sys_eft86x_300.lhe.gz`, the production cards of `resolved`) | ≤ 10⁻⁶ | 4.4×10⁻⁸ (20 700 comparisons, all four kinds) | member index +1: 1.48; central α_s for every member: 0.039 |
| same, E2 chunk 0 (83 events, `--every 200`; the E samples carry vibegraph's default 147 weights of the generation set) | ≤ 10⁻⁶ | 4.0×10⁻⁸ | — |
| Hessian PDF+α_s uncertainty, own formula vs LHAPDF `uncertainty` (`hessian`, unit test `test_hessian_against_lhapdf` on all three sets; runs in the LCG view, where `tests` is now a regular package, and is skipped in the dev env without lhapdf) | ≤ 10⁻⁷ relative | 4.4×10⁻⁹ | replica formula: −0.87 relative |
| same vs MadGraph 3.6.4 systematics module on the same 300-event file (3 digits printed) | within rounding | NNPDF3.1 +2.648/−2.586 % (MG 2.65/2.59), NNPDF4.0 +1.414/−1.583 (1.41/1.58), PDF4LHC21 +2.450/−1.956 (2.45/1.96): all within rounding | replica: 0.354 % against 2.65, flagged |
| 86 EFT ratios vs MadGraph standalone, top width 0 (`eft`), 50 events | ≤ 10⁻⁶ | 6.7×10⁻⁸ | physical width 1.32: 9.2×10⁻⁴ (43 hypotheses above 10⁻⁶); two labels swapped: 3.3; NP=0 grid: 10.7 (all 86) |
| E product check: in-run `sm` weight vs full-model standalone at the generation point (`eft --point c=1`), 50 events per grid (`gen/lhe_validation.sh planted-e`; planted grids from `vg_cards.py --production E<k>_np0`, `E<k>_half`; `S/planted/planted_e.txt`) | ≤ 10⁻⁶ | E1 4.0×10⁻⁸, E2 3.8×10⁻⁸, E3 4.1×10⁻⁸; E2 chunk 0 (166 events): 4.0×10⁻⁸ | NP=0 grid: 0.34, 0.40, 0.47; coefficient 0.5: 0.20, 2.80, 0.27 |
| copy groups as bootstrap units (unit test: 120 experiments, every event written twice) | group ids: error = spread; record ids: error × √2 = spread | passes | — (the record-id case is the planted one) |
| line order (`lheChain.py --order`), E2 chunk 0 | every top W-first | 33 176 W-first, 0 b-first | b-first record: refused by the pass, counted by `--order` (unit test) |
| htj ≥ pT(W_had), E2 chunk 0 | 0 violations | 0 of 16 588 | — |
| W quarks reach below the decay cuts, E2 chunk 0 | lowest pT(q) < 20, ΔR(q,q′) < 0.4 | 0.34 GeV (12.5% below 20), 0.055 (3.7% below 0.4) | `cut_decays = T` (400 events, `gen/lhe_validation.sh cutdecays`, cards `boosted_cutdecays_np0`; `S/planted/cutdecays`): 20.09 GeV and 0.410, no event below |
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
  σ after the filter 13.24 ± 0.10 pb (the grid's 0.19% integration error included), repeated records 1.5%, N_eff/N 0.81 (the largest copy group 59 records; a 10× larger
  maxima scan halves the overweight share but costs 4× in efficiency, `S/maxima/summary.txt`), 1.41 kB per kept
  event (gzipped), peak memory 170 MB (lheTruth), generation 354 s.
- Batch use: 0.70 CPU-h finished (resolved grid 0.60, E2 chunk 0 0.10); the boosted grid running.

## Event-id format and collapsed copy groups (fixed; read by the shower writers)
**Changed 2026-12-11 (user decision): the LHE files are collapsed.** vibegraph writes an overweight event as M
identical consecutive records (`#vibegraph copy K of M` on the 2nd…Mth). The LHE pass
(`analysis/studies/vpol/lheChain.py`) writes ONE record per such group, with its weights multiplied by M: XWGTUP and
every `<wgt>` of `<rwgt>` (EFT hypotheses and, in the nominal samples, the scale/PDF/α_s weights: all are absolute in
vibegraph's files, e.g. `sm`/XWGTUP is the in-run ratio).
- Every weight ratio of the record therefore equals that of each copy, and Σw and Σw·x over a file are unchanged.
- `<totfact>` of `<mgrwt>` is kept. vibegraph writes the product of the two parton densities there (rewgt × f₁f₂ ×
  α_s^n without matching), not a weight. MadGraph's systematics module does not read it at LO.
- The pilot files (2026-12-11) carry `<totfact>` × M on collapsed records (recoverable with M from `#lheid`); the
  production regenerates them.
- vibegraph's `#vibegraph copy` line is dropped.
- **`<init>` describes the written events.** The file is weighted: IDWTUP = −4, and each event is used with its
  weight. Each process line holds, for its IDPRUP:
  - XSECUP = Σw / records generated, the cross section after the filter;
  - XERRUP = its error, statistical and the grid's integration error;
  - XMAXUP = the largest weight written.

  The event weights are not all equal, so **the mean weight of a file is not its cross section**. The cross section
  is the sum of XSECUP, equal to the json's `sigma_pb`. Pythia's `info.sigmaLHEF` reads it, and its event weights
  sum to the json's `sum_w` (`lhePilotReport.py readback`; worker-node test chunks of 244 and 1580 events pass).
- **Provenance.** A header comment `lheChain provenance` and the json's `provenance` record:
  - vibegraph's version, the seed, nevents and ptmin;
  - the sha256 of the binary, grid, reweight card, systematics argument and both pass scripts;
  - E3's width note.

  The json also stores the grid's integration σ and its error (`sigma_int_pb`, `sigma_int_err_pb`).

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
  `WeightOption VarNegWeight`). Pythia's event weight equals XWGTUP on the collapsed files: the read-back sums them
  to Σw. Herwig 7.3 (IDWTUP −4 "not supported ... intelligent guesses") showers every event once and divides its
  weight by the largest weight it finds in each process, so its Default weight is not proportional to XWGTUP across
  processes whatever XMAXUP says (tested on a passed E3 file of 1580 events, 400 showered, with per-process and with
  common XMAXUP; its `<wgt>` ratios equal the LHE ratios to 2×10⁻¹⁶). Hence the shower readers' `lheWeight`.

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
  (V1) *known answer at c = 1 and per-event closure*. ⟨p⟩ after the W filter equals 1 − σ_QCD/σ(c). ⟨p⟩ and σ(c)
  come from the same sample (`vgQQS`, correlated only through the filter acceptance); σ_QCD comes from an independent
  sample of the QCD-only production (`vg_cards.py` variant `qqS_qcd`) through the same filter. Per event:
  |M_QCD|² + |M_EW|² = |M_SM|² within 10⁻⁶ relative (M_EW the pure-EW production standalone, M_SM the full model at
  c = 0), and 0 ≤ p ≤ 1. The comparison is exact to about 10⁻⁴: on 11 of 8830 events of chunk 0 MadGraph's scale rule
  −1 gives √ŝ instead of √(m_T,t m_T,t̄), which the QCD-only sample never does (α_s part +5×10⁻⁵ in ⟨p⟩, review
  item 3). Planted (measured, `colourFlowCheck.py singlet`): p from the wrong weight (|M(c′)|² at C_Qj11 = 2: ⟨p⟩
  0.521, averaged per event over the c = 1 sample, so not 1 − σ_QCD/σ(2)); |M_SM|² in place of |M_QCD|² (closure
  fails on every event, ⟨p⟩ shifts by −0.0047); the QCD-only standalone at a fixed α_s(m_Z) instead of AQCDUP
  (closure fails, largest deviation 1.35).
  - Result (2026-12-12, after review item 3): both grids integrated anew to a 0.05% target (σ(c) rescaled to its new
    grid, factor 1.0027) and σ_QCD from 64 chunks of 12 000 records (`vgQQSqcdT`, 768k records): ⟨p⟩ 0.39769 ±
    0.00061 against 1 − σ_QCD/σ(c) = 0.39676 ± 0.00078 (σ_QCD 0.054% statistical, 0.072% grid; σ(c) 0.058% and
    0.072%), pull 0.93. The first comparison (3 QCD chunks, default grids) gave 0.3937 ± 0.0022, pull 1.8.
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
     - (b) the weighted mean of w_flow is 1 in every bin, gg bins included: the gg events of the pilots' sets,
       with the production's weight (`colourFlow.sideColumns`), exactly 1 (the counting sets are qq̄ only).

     Same binnings and threshold. They follow algebraically from (c) once the weight is applied to the right event,
     so they test the implementation (formula, join, event selection).
  - If step 1 fails, it is a bug: fixed, and the checks rerun. If (c) fails on a counting set with every available
    p_gen (the rule above, and per-helicity AMP2 as the one alternative), the weight is **not reliable**: only s and
    p_true are stored, and the work stops there.
  - **Not a criterion: the price of the toggle.** It is reported per sample and per hypothesis (table under
    "Outcome"). The weight is unbiased whatever the price is; the reader refuses a toggle whose whole-sample N_eff/N is
    below 0.1.
- **Outcome (2026-12-11; rerun 2026-12-12 with the reviewed code, all fields equal to 10⁻¹³): reliable** [M].
  Numbers: `S/review_cf/criterion_new.json` (script
  `colourFlowCheck.py criterion`).
  - (I1): s = 1 on all 4984 events of a pure-EW qq̄ sample (`S/qqEWonly`, σ 17.7 fb) and s = 0 on all 30 085 events
    of `vgQQSqcd` (`colourFlowCheck.py labels`). The planted label from the t̄ colour marks all 4984 wrong.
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
    applied to gg events (evaluated as uū) fails (b) on the pilots' sets, which hold 80 993 (E3) and 21 438
    (resolved) gg events, at p ≤ 10⁻³⁶ in every binning (|mean − 1| = 0.006 against the exact 0).
  - Generation point: written singlet share 0.146 ± 0.009% (SM boosted) against p_gen 0.154% and p_true 0.77%.
    Largest weight 8.7 (SM boosted), 8.8 (SM resolved), 8.7 (E1), 8.9 (E3). N_eff loss of the qq̄ events 3.1%,
    3.1%, 4.4%, 2.9%.
  - Pilots, information only: resolved chunk 0 (3482 qq̄, 5 singlet) and E3 (16 299 qq̄, 38 singlet) pass. The writer
    on resolved chunk 0 gives the same 5 singlets and largest weight 7.8 (`S/flowweight/vgResolved`).
  - Price per hypothesis: the whole-sample N_eff/N, toggle off → on (expected over the draw), on chunk 0 of the
    resolved pilot (24 920 events) and of the boosted pilot (4016 events, 687 qq̄: a rough estimate), and the
    reader's verdict at the worse of the two. Made by `gen/flow_validation.sh weight` and `price` (`colourFlow.py
    hyp`, `side`, `neff`; `S/review_cf/price/`, `price_repro.sh`), equal to the earlier scratch scripts' values to
    10⁻¹⁵. Rows: the generation point, and every hypothesis whose N_eff/N is below 0.5 or falls by more than 10% in
    either sample; the other 60 lose less.

    | Hypothesis | resolved N_eff/N off → on | boosted N_eff/N off → on | reader |
    |---|---|---|---|
    | generation | 0.994 → 0.990 | 0.808 → 0.804 | ok |
    | ctj1_p1 | 0.892 → 0.012 | 0.413 → 0.001 | refused |
    | ctj1_m1 | 0.897 → 0.013 | 0.416 → 0.001 | refused |
    | cQd1_m1 | 0.847 → 0.014 | 0.707 → 0.006 | refused |
    | cQd1_p1 | 0.848 → 0.014 | 0.710 → 0.006 | refused |
    | cQu1_p1 | 0.906 → 0.020 | 0.585 → 0.005 | refused |
    | cQu1_m1 | 0.909 → 0.021 | 0.592 → 0.005 | refused |
    | ctu1_p1 | 0.938 → 0.024 | 0.098 → 0.000 | refused |
    | ctu1_m1 | 0.946 → 0.028 | 0.101 → 0.000 | refused |
    | cQj31_p1 | 0.909 → 0.030 | 0.327 → 0.001 | refused |
    | cQj11_m1 | 0.920 → 0.034 | 0.345 → 0.001 | refused |
    | cQj11_p1 | 0.918 → 0.034 | 0.330 → 0.001 | refused |
    | cQj31_m1 | 0.929 → 0.039 | 0.348 → 0.001 | refused |
    | ctd1_m1 | 0.979 → 0.048 | 0.712 → 0.005 | refused |
    | ctd1_p1 | 0.981 → 0.055 | 0.721 → 0.005 | refused |
    | ctWRe_ctWIm_m2 | 0.944 → 0.631 | 0.763 → 0.311 | warns |
    | ctWRe_m2 | 0.958 → 0.753 | 0.778 → 0.492 | warns |
    | ctWRe_ctWIm_p2 | 0.954 → 0.779 | 0.814 → 0.470 | warns |
    | ctWRe_ctGRe_p2 | 0.876 → 0.735 | 0.708 → 0.554 | ok |
    | ctWRe_ctGRe_m2 | 0.935 → 0.860 | 0.806 → 0.692 | ok |
    | ctWRe_p2 | 0.942 → 0.875 | 0.795 → 0.675 | ok |
    | ctWRe_ctWIm_m1 | 0.980 → 0.916 | 0.790 → 0.687 | ok |
    | ctWIm_m2 | 0.984 → 0.923 | 0.790 → 0.630 | ok |
    | ctWIm_p2 | 0.984 → 0.936 | 0.811 → 0.598 | ok |
    | ctWIm_ctGIm_m2 | 0.941 → 0.899 | 0.767 → 0.668 | ok |
    | ctWIm_ctGIm_p2 | 0.943 → 0.910 | 0.818 → 0.672 | ok |
    | ctu8_p1 | 0.981 → 0.977 | 0.486 → 0.485 | warns |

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
