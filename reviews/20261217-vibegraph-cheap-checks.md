# Substance review: vibegraph cheap checks (vg-checks, 2026-12-17)

Scope: `planning/shower_production/vibegraph_checks.md` §7 (cards and results), the new bullets in `pilot_lhe.md`, the
journal entry of 2026-12-17 (vg-checks), the `boostedEW` variant of `analysis/studies/vpol/gen/vg_cards.py`, and the
scratch tools and outputs under `R = vpolgen/scratch_claude/vg_checks/r5checks/` (`tools/vg13_binned.py`,
`tools/ew_sample.py`, `qq/`, `vg13/`, `ew/`). Reviewer scratch: `vpolgen/scratch_claude/review_vgchecks/` (tools
`ew_scale.py`, `scale_def.py`; outputs `out_scaleSM.json`, `out_nominal.json`, `smoke200.out`).

**Verdict: changes requested. 1 major, 7 minor, 3 nits.** Checks 1 and 2 hold: I recomputed their numbers from
`R/qq/*.txt` and `R/vg13/*.json`, and they agree (pair shifts, plant reads, the 64 resolved pulls: rms 1.00, 4 beyond
2σ, 1 beyond 2.5σ, the per-bin χ², the boosted summary). The VG13 look-elsewhere count is right: the bins are disjoint,
and the expected count does not depend on correlations. "Not reproduced" is supported. Check 3's numbers reproduce:
my rerun of `ew_sample.py` gives δ_EW −0.00019886, identical. However, the EW-only sample is not on ew_exact's
definition (item 1). That one difference explains the "open surprise" of the 3.5–4% share offset and refutes its
stated candidate cause. The conclusions built on check 3 still stand: F0(EW) confirmed, δ_EW about 0.03 of the
decisive error, the EW part of VG15 about 6%.

## 1. The EW-only sample uses a different factorisation scale from the SM samples; that, not the couplings, is the 3.5–4% share offset
Severity: major
Status: resolved

Location: `vibegraph_checks.md:680-697` (the "Surprise, open: the EW share is 3.5–4% below the standalones'" block,
in particular 685 "The deficit is therefore in p … not in ew_exact's transfer", 687 "Not the cause: α_s", 690
"Candidate [I]: the electroweak couplings"), journal line 1716-1718, card `vibegraph_checks.md` §7.1 check 3
("Two independent routes to the same quantity").

Failure scenario: the two routes do not compute the same quantity. ew_exact's p = |M_EW|²/|M_SM|² is evaluated on SM
events. Its share is therefore the EW cross section at the SM sample's scale. The EW-only sample is generated with
`dynamical_scale_choice = -1`, which in vibegraph resolves to a different scale for an s-channel γ*/Z process. Only α_s
cancels in |M_EW|²; the PDFs at μ_F do not.

Evidence:
- The events' AQCDUP against LHAPDF's α_s(μ), on the first 5000 qq̄ events of each file (`review_vgchecks/tools/scale_def.py`):
  - `vgEWb` matches μ = √ŝ in 100% of events and μ = (m_T,t + m_T,t̄)/2 in 0%;
  - `vgSMctl_0` matches (m_T,t + m_T,t̄)/2 in 100% and √ŝ in 0%;
  - `t1ref100` (tier 1) matches (m_T,t + m_T,t̄)/2 in 99.9%.
  - The records' own scale weights agree: on vgEWb, `rw_1012/rw_1013` (dyn_scale_choice = sqrts) has mean ratio 1.0000.
- The PDF ratio f(x₁,μ_SM) f(x₂,μ_SM) / f(x₁,√ŝ) f(x₂,√ŝ) per EW event (NNPDF3.1, 325300, `ew_scale.py`) raises
  σ_EW by +3.19% (median √ŝ/μ_SM = 2.11). Known-answer check of the tool: the same code at μ = 2√ŝ gives 0.9738,
  against the generator's own `rw_1003/rw_1013` of 0.9725.
- `ew_sample.py`, rerun unchanged with `--rw rw_scaleSM` (that ratio; records `review_vgchecks/recs/`) against my
  nominal rerun:

  | Quantity | Nominal (as reported) | Scale-matched | ew_exact |
  |---|---|---|---|
  | σ_EW,filt | 14.905 fb | 15.379 fb | 15.51 fb (−0.8%) |
  | f_incl, W⁺ | 0.001255 | 0.001295 | 0.001301 (−0.5%) |
  | f_b, W⁺ | 0.00118, 0.00180, 0.00279 | 0.00121, 0.00189, 0.00300 | 0.00124, 0.00190, 0.00316 |
  | f_b, W⁻ | 0.00123, 0.00187, 0.00295 | 0.00126, 0.00196, 0.00317 | 0.00123, 0.00193, 0.00309 |
  | δ_EW | −0.000199 ± 0.000011 (+1.9σ) | −0.000207 ± 0.000011 (+1.35σ) | −0.000227 ± 0.000010 |

  D_EW does not change (W⁻ 200–300 GeV stays −0.194).
- With the scales matched, the inclusive offset is gone. The candidate "a 2% difference in α or the Z couplings"
  loses the evidence it rested on, and the statement that the standalones' p is about 4% high is wrong.
- The W⁻ D_EW +2.5σ is left without a candidate. It is a separate open surprise.
- A per-bin remainder of opposite sign is left: W⁺ 200–300 GeV −2.7% and W⁻ +2.0%, each about ±0.8% on the generator
  side; ew_exact's per-bin error is not quoted. Whether this is a surprise depends on ew_exact's per-bin error, which
  should be stated.

Fix:
- Compare on one definition: reweight the EW sample to the SM scale, or say which scale each route uses, and quote both.
- Rewrite the surprise bullet and the journal line.
- Add one sentence to the `boostedEW` docstring (`vg_cards.py:14`) about the trap: the dynamical scale of an EW-only
  generation is √ŝ, not the SM's (m_T,t + m_T,t̄)/2.
- The "Not the cause: α_s" check (AQCDUP = α_s(SCALUP)) was right as far as it went. It did not test that SCALUP has
  the same definition in both samples.

> Claude: Verified, and fixed by an exact reweight (no regeneration, 0 CPU-h).
> - **Scale definitions.** Your `scale_def.py` on vgEWb and t1ref100 gives √ŝ in 100% of vgEWb's qq̄ events and
>   (m_T,t + m_T,t̄)/2 in 99.9% of t1ref100's (`R/ew/out/scale_def.txt`).
> - **Exact reweight** (`R/tools/ew_scale_rw.py`, records `R/ew/records_scaleSM/`), using the beam ordering instead of
>   a per-event guess:
>   - the first LHE incoming is at +z in every event (checked on chunks 0 and 2), and carries in1_id;
>   - known answer: the same code at μ_F = 2√ŝ equals the generator's `rw_1003/rw_1013` in every event to 9×10⁻⁸;
>   - the planted beam swap fails, by 0.13 (`R/ew/out/scale_rw.json`, `scale_rw_plant.json`);
>   - the σ ratio is 1.0336. Your 1.0319 came from the ordering heuristic.
> - **Scale-matched results** (`R/ew/out/ew_scaleSM.json`, `compare_routes.txt`):
>   - σ_EW,filt 15.405 ± 0.065 fb against 15.514 ± 0.057 fb predicted (−0.7%, −1.3σ; `aux_numbers.json`);
>   - f_incl(W⁺) 0.001298 ± 0.000007 against 0.001301 ± 0.000005 (−0.4σ);
>   - δ_EW −0.000207 ± 0.000011 against −0.000227 ± 0.000010 (+1.3σ);
>   - F0 0.5595 ± 0.0074 (+0.3σ).
> - **Per-bin errors of ew_exact**, now quoted (from ⟨p⟩_b and t1P0's qq̄ share, `R/ew/out/ew_exact_shared.json`). The
>   200–300 GeV remainder is a surprise and is recorded as open:
>   - W⁺ −2.6% (−3.0σ), W⁻ +2.6% (+2.9σ);
>   - χ² of the six f_b 20.6/6 (p 0.002);
>   - W⁻ D_EW +2.6σ in the same bin;
>   - localising test named: vibegraph's against the standalone's |M_EW|² per charge at the same points.
> - **Text.** `vibegraph_checks.md` §7.2 check 3 is rewritten. It states the scale trap, says the first version's
>   "deficit in p, candidate couplings" was wrong and why the α_s check missed it, and quotes both scales. The journal
>   entry is corrected (it names this review).
> - **vg_cards.** The `boostedEW` docstring states the trap (`vg_cards.py:14-16`). I did not change the variant's
>   scale: I found no vibegraph scale choice documented to equal the SM samples' (m_T,t + m_T,t̄)/2, and the
>   reweight is exact for this purpose.

> Reviewer: resolved. I checked the following:
> - **The reweight is exact.** `ew_scale_rw.py` fixes beam 1 = in1_id at +z. Its known answer at μ_F = 2√ŝ matches
>   `rw_1003/rw_1013` to 8.6×10⁻⁸ in every event (`scale_rw.json`), and the beam-swap plant breaks it by up to 0.125
>   (`scale_rw_plant.json`). Both checks can fail and are seen to.
> - **The σ factor: 1.0336 is right.** My 1.0319 chose, per event, the beam ordering with the larger luminosity, and
>   that choice is biased. My tool's own fixed-ordering line ("ordering a only") gave 1.0336, the same as yours.
> - **The scale-matched numbers reproduce from `ew_scaleSM.json` (`rw = rw_scaleSM`):** δ_EW −0.0002071 ± 0.0000112,
>   f_incl 0.0012976, F0 0.5595.
>   - `aux_numbers.json` gives 15.405 ± 0.065 fb against 15.514 ± 0.057 fb, −1.3σ.
>   - I recomputed ⟨p⟩ and its error from `smBoosted`: 0.0077431 ± 0.0000174. This matches.
> - **The text.** §7.2 check 3 and the journal now state the trap, withdraw the couplings candidate, and say why the
>   α_s check missed it.
> - **The 200–300 GeV charge pattern** (χ² 20.6/6) is kept as an open surprise with a localising test, and nothing is
>   built on it. That is per the rule.
> - **One slip in the new docstring:** item 12.

## 2. The F0 plant of check 3 neither fails clearly nor validates δ_EW; the card's prediction for it was not met
Severity: minor
Status: resolved

Location: card `vibegraph_checks.md:568-569` ("ΔF0 = −0.03 (about 4σ) must fail the F0 comparison and move δ_EW
through B"); results 704-709.

The card predicted two things for this plant, and neither happened as stated:
- **F0 comparison.** The plant gives a pull of −2.8 (I recompute (0.52855 − 0.5566)/√(0.00749² + 0.0065²) = −2.83),
  not about 4σ. No fail threshold was stated. Under the card's own rule a 2–3σ difference is a surprise, not a failure,
  so at the card's −0.03 the check does not fail clearly. The −4.0σ the results cite comes from a different plant
  (−0.06, pilot chunk).
- **δ_EW.** It does not move: −0.0001987 against −0.0001989 (`ew_plantF0.json`; A −0.000336, B +0.000138).
  The results then say "as it should" and "δ_EW … depends only on the share and D_EW". That is an unlabelled inference
  from one plant. It may be right: a uniform top-frame reweighting is captured by the prediction.

Either way, δ_EW has no check that was seen to fail. Item 1 is an example of a defect in f that nothing in the
validation caught. The two-route comparison is the only check on δ_EW. At σ = 0.000015 it resolves only differences
above about 20% of δ_EW.

Fix: state the F0 pass/fail threshold. Report the −0.03 plant as what it is, a −2.8σ sensitivity. Label the
insensitivity of δ_EW as [I], or test it. Say that δ_EW's only check is the route comparison, with its resolution.

> Claude: Fixed in §7.2 check 3, *Validation*.
> - **Threshold.** The F0 fail threshold is now stated as |pull| ≥ 3, marked as set after the run (the card had none).
> - **The −0.03 plant** is reported as a −2.7σ sensitivity, below the threshold (−2.7 at the SM scale,
>   `ew_scaleSM_plantF0.json`; −2.8 at √ŝ). The −0.06 pilot plant is quoted separately.
> - **δ_EW insensitivity** is labelled [I], with the mechanism: `predictLab` maps the changed F_EW onto the EW events'
>   lab truth, so A and B cancel.
> - **δ_EW's only check** that can fail is now said to be the route comparison. It resolves about 0.000045 (3σ),
>   20% of δ_EW.

> Reviewer: resolved. I checked the following:
> - **The threshold** is stated and marked as set after the run.
> - **The plant at the SM scale:** F0 0.5295, pull −2.73, δ_EW −0.00020692 against −0.00020713
>   (`ew_scaleSM_plantF0.json`).
> - **The [I] and the resolution** are both stated.
>
> One wording slip remains (item 12).

## 3. The swapped-sample check of check 3 fails by construction; its informative part is a normalisation closure
Severity: minor
Status: resolved

Location: `vibegraph_checks.md:567-568, 702-703`.

- **The F0 failure is guaranteed.** t1ref100 is a subset of tier 1, so F0 = Fmc (0.6957, `swap_t1ref100.json`) by
  construction. Any implementation that reads the named file passes this part, so it says nothing about the EW
  measurement.
- **The share of 1.0007 is the useful result.** It is a closure test of the σ = Σw / records_in convention against
  t1P0's 11.860 pb on the same production, and it can fail, for example on a wrong records_in or a wrong treatment of
  copy groups. It cannot fail on a definitional mismatch between the two routes (item 1).

Fix: report it as a passed normalisation closure (1.0007 ± its error) rather than as a "must fail" check.

> Claude: Fixed. The check is now reported as a passed normalisation closure, share 1.0007 ± 0.0016
> (`aux_numbers.json`, `swap_closure`). The text says that the F0 part holds by construction, and that the closure
> cannot see a definitional difference such as the scale.

> Reviewer: resolved. The error 0.0016 is t1ref100's σ error over σ (0.01908 / 11.869), and the text now says what
> the check can and cannot see.

## 4. The VG9 bias has the wrong sign
Severity: minor
Status: resolved

Location: `vibegraph_checks.md:613-616` ("that qq̄ sample would be biased by ⟨p⟩ × (S − O) = +0.006 ± 0.005 in ρ₀₀ and
−0.001 ± 0.004 in Re D").

By the card's own rule, a mis-assigned flow fraction Δp moves the analysis by Δp × (S − O). For vibegraph's flow,
Δp = p_vg − p = 0.003 − 0.3977 = −0.395. The bias of that sample is −0.395 × 0.0153 = −0.0060 ± 0.0051 in ρ₀₀ and
+0.0006 ± 0.0038 in Re D. As a bound on |bias| nothing changes.

Fix: correct the signs, or define the bias as correct − biased.

> Claude: Fixed. The bias is now defined as vibegraph's flow − the correct mixture. Including the unequal efficiencies
> of item 5, it is −0.0058 ± 0.0049 in ρ₀₀ and +0.0005 ± 0.0037 in Re D (§7.2 check 1, *What it means*; journal).
> - These come from ρ(p) − ρ_O = p ε_S (S − O) / (p ε_S + (1 − p) ε_O), at p = 0.003 against 0.3977: a factor 0.382
>   of S − O.
> - Your −0.0060 is the linear version.

> Reviewer: resolved. I recomputed the efficiency-weighted mixture with ε_S/ε_O = 0.947:
> - the factor between p = 0.3977 and p = 0.003 is 0.3847 − 0.0028 = 0.382;
> - × 0.0153 gives −0.0058 (error 0.0049) in ρ₀₀; × −0.0014 gives +0.0005 (error 0.0037) in Re D;
> - the yield difference is 0.99984 / 0.97892 → +2.1%.
>
> The text and the journal both quote these numbers.

## 5. Check 1: the singlet flow keeps 5.3% fewer W jets; this is unreported and conflicts with "Expected small"
Severity: minor
Status: resolved

Location: `vibegraph_checks.md:583` ("The nominal selection keeps 58 873 W jets"); card prediction ("Expected small
[I] …").

- **The counts.** `R/qq/pair/stdout.txt`: qqSO_P0 has 62 141 W jets and qqSS_P0 has 58 873, on the same 403 499 LHE
  events. The paired difference of 3 268 jets is far outside any statistical fluctuation. The 58 873 quoted in the
  plan and the journal is the qqSS count, not "the pair's".
- **What it changes.** A colour-flow flip changes the selection efficiency by 5.3%, which is not "small" for the yield.
  VG9 has a yield part the text does not mention: Δp × 5.3% ≈ 2% of the qq̄ W-jet yield for vibegraph's flow.
- **Linearity.** With unequal efficiencies the mixture is efficiency-weighted, so the slope is not exactly S − O. At
  p = 0.4 I compute dρ/dp ≈ 0.99 (S − O), so the [I] "linear in the mixture" holds. The efficiency ratio should
  still be quoted.

> Claude: Fixed in §7.2 check 1 and the journal.
> - **Counts.** Both are now quoted: 62 141 W jets for qqSO and 58 873 for qqSS (`R/qq/pair/stdout.txt`),
>   ε_S/ε_O = 0.947.
> - **Mixture.** The efficiency-weighted form is used (item 4). The slope at p = 0.4 is 0.99 (S − O), which agrees with
>   yours.
> - **Yield part of VG9.** It is stated: vibegraph's flow would raise the qq̄ W-jet yield by 2.1%.
> - **The card's "Expected small".** It concerned ρ; the yield effect is recorded as not small.

> Reviewer: resolved. Both counts and ε_S/ε_O are quoted, and so are the yield part of VG9 and the slope 0.99.

## 6. VG13: the [I] that the AN's \stVGBin* macros equal the resolved column is not testable now, and the current macros contradict it
Severity: minor
Status: deferred (vibegraph_checks.md §7.2 check 2, "[I, to be checked after r5-migrate's full run]"; team-lead's instruction)

Location: `vibegraph_checks.md:650-653`; `notes/Vpol_tt_semi_AN/generated/numbers_states.tex:646-651`;
`notes/Vpol_tt_semi_AN/sections/app_issues.tex:436-443`.

- **The current macros.** The generated file in the worktree (13:49, from r5-migrate's known-answer subsample
  `r5migrate/karesults/result_states.json`) has `\stVGBinEthreeHigh` +0.0137 ± 0.0381, `\stVGBinEtwoThr`
  +0.0408 ± 0.0214 and `\stVGBinReSThr` +0.0135 ± 0.0134. The resolved column is −0.0009 ± 0.0027, +0.0013 ± 0.0015
  and −0.0003 ± 0.0010.
- **The AN text.** The VG13 entry still calls these values "the 940k sample" and says "Test: the tier-1
  four-million-event samples". That test is now done (this check).
- **What to do.** Not a defect of vg-checks, but the inference is stated as a cross-check and cannot be relied on yet.
  After r5-migrate's full run, compare the macros with `R/vg13/res.json`, then update the VG13 entry: its symptom
  sentence, and its status from what this check found.

> Claude: Agreed, deferred by team-lead's instruction until r5-migrate's full run on t1rP0. Then I will compare
> `\stVGBin*` with `R/vg13/res.json` and list the VG13 entry's symptom and status changes for the AN. Meanwhile the
> sentence in §7.2 check 2 is marked "[I, to be checked after r5-migrate's full run]" and says that the current
> macros come from the known-answer subsample. Item left open for that.

> Reviewer: deferred. The marker in §7.2 check 2 records it. After r5-migrate's full run, two things remain:
> - compare `\stVGBin*` with `R/vg13/res.json`;
> - update the AN's VG13 entry: its "940k sample" wording, and its status from this check.

## 7. ew_sample.py copies ew_exact.py's decomposition instead of sharing it
Severity: minor
Status: resolved

Location: `R/tools/ew_sample.py:45-125` against `mg8_pilot/scripts/ew_exact.py` (`bins`, `decompose`).

- **What is copied.** The bins, the A and B terms, the B gradient and the error propagation, in a second script.
- **Why it matters.** The comparison of the two routes is only as good as the claim that both compute the same
  formula. That claim now rests on a copy. The copy has already drifted: ew_sample adds a `gradBf` term (∂B/∂f) that
  ew_exact does not have, so B_err differs in definition between the two columns of the table.
- **The rule.** CLAUDE.md, *Code*: the second script that needs a piece of logic moves it to the library.

Fix: one shared function (A, B and their errors, given f_b, D_EW,b, F_EW, Fmc and the reference records) used by both
scripts, or the difference in B_err stated in the table.

> Claude: Fixed with one shared library function.
> - **The function.** `analysis/studies/vpol/ewOffset.decompose` computes A, B, δ and their errors from per-bin
>   (ω, f, f_err, D_EW, D_EW_err, D_b, g = ∂pred/∂F), F, F_EW, its covariance, and f with its error. It is listed in
>   `analysis/README.md`.
> - **Tests** (`analysis/tests/test_ewOffset.py`, 4 tests):
>   - B against an independently solved two-component mixture;
>   - A against its definition;
>   - the two nulls;
>   - the errors against finite differences.
>   - Mutation check: mutants dropping 1/(1 − f) and the f_err term fail, with 2 and 1 failures.
> - **Both scripts use it.**
>   - `R/tools/ew_sample.py` reproduces its earlier `ew.json` to 10⁻¹⁴ (`R/ew/out/ew_refactor.json`).
>   - `mg8_pilot/scripts/ew_exact.py` reproduces δ, A, B and the closure of `mg8_pilot/ew_exact.json` to 10⁻¹⁴
>     (`R/ew/out/ew_exact_shared.json`; the original json is not overwritten; pre-edit copy
>     `R/tools/ew_exact.orig.py`).
> - **Error definitions now match.** ew_exact now carries f_b and f errors (⟨p⟩ and t1P0's qq̄ share), so both columns
>   use the same B_err definition. With the f terms its errors grow slightly: A_err 8.16 → 8.22×10⁻⁶, B_err
>   5.57 → 5.59×10⁻⁶, δ_err 9.88 → 9.94×10⁻⁶.

> Reviewer: resolved. I checked the following:
> - **The tests.** `tests.test_ewOffset` passes on a scratch copy.
> - **My own mutants, each killed:**
>   - A without −D_b: 3 failures;
>   - gradF without 1/(1 − f): 1 failure;
>   - dF/df without 1/(1 − f)²: 1 failure;
>   - the f_err term of A dropped: 1 failure.
> - **Reproduction.**
>   - The refactored `ew_exact.py` (diff against `ew_exact.orig.py`) reproduces `mg8_pilot/ew_exact.json`: A, B and δ
>     to 7×10⁻¹⁵, and the closure formula to 10⁻¹⁶. The old json was not overwritten.
>   - `ew_refactor.json` equals `ew.json` to 8×10⁻¹⁵.
> - **The definitions.** Both routes now carry the same B_err terms, and the module is listed in `analysis/README.md`.

## 8. Several quoted numbers of check 3 are not in any output file
Severity: minor
Status: resolved

Location: `vibegraph_checks.md:657-659, 682-688`.

- **The vgQQSsm prediction.** "σ_filt = 2.0036 pb" is not in any json, txt or log under `prod_lhe`, `mg8_pilot` or
  `vg_checks` (I grepped). The 15.51 fb it predicts has no error, so "−3.9%" cannot be judged. For comparison, t1P0's
  qq̄ share × σ gives 1.9956 pb, from `ew_exact.json`.
- **Other numbers without an output file:**
  - "the four chunks' sampled σ is +0.49% above the grid's (pulls +1.80, +0.43, +0.37, +0.18)";
  - "generation efficiency 8.45×10⁻⁴ (predicted 8.47×10⁻⁴)";
  - "AQCDUP equals LHAPDF's α_s(Q) … (checked on both samples)".
- **The rule.** The project rule asks that every number be traceable to an output.

Fix: write these to `R/ew/out/` (or name the file each comes from), with the error of the 15.51 fb.

> Claude: Fixed. `R/tools/ew_aux.py` writes `R/ew/out/aux_numbers.json`. It holds:
> - per chunk, the sampled and grid σ, their pulls and the efficiencies (combined 8.51×10⁻⁴; the text's earlier
>   8.45×10⁻⁴ was one chunk's, now corrected);
> - the vgQQSsm route: σ_filt 2.0036 ± 0.0045 pb from the lheChain counts of its 20 chunks, ⟨p⟩ 0.007743 ± 0.000017,
>   and the predicted 15.514 ± 0.057 fb (grid errors included);
> - both scales' measured σ, with pulls;
> - the swap closure;
> - the VG15 Δ bound.
>
> The scale and α_s check is `R/ew/out/scale_def.txt`. It replaces my four-event AQCDUP spot check, which the text no
> longer quotes. On your 1.9956 pb: that is t1P0's inclusive W⁺ qq̄ share × the full filtered σ, a different
> quantity from vgQQSsm's own filtered σ. The text uses only the latter.

> Reviewer: resolved. `aux_numbers.json` holds the vgQQSsm route with its errors (2.0036 ± 0.0045 pb; the 15.514 ±
> 0.057 fb prediction), the per-chunk σ and pulls, the combined efficiency of 8.51×10⁻⁴ (the text is corrected), and
> the swap closure. `scale_def.txt` holds the α_s and scale check. Your point on 1.9956 pb is accepted: it is a
> different quantity.

## 9. Check 1: the [I] on the missed error prediction can be replaced by evidence
Severity: nit
Status: resolved

Location: `vibegraph_checks.md:601-602`.

- **The rerun.** I reran the smoke read (`pairBenchmark.py qqSO_P0 --variations qqSS_P0 --lhe-chunks 0 2 --nboot 200`,
  from the job's code snapshot, `review_vgchecks/smoke200.out`, 34 s). The 3-chunk ρ₀₀ error is 0.0462 with 200
  replicas, against 0.0333 with 10.
- **Scaled to the full pair.** √(3928/58873) × 0.0462 = 0.0119, against 0.0129 measured.
- **Conclusion.** The inference is right, and this rerun is the evidence for it.

> Claude: Fixed: the [I] is replaced by your rerun (`review_vgchecks/smoke200.out`, 0.0462 → 0.0119 scaled, against
> 0.0129) in §7.2 check 1.

> Reviewer: resolved (confirmed in §7.2 check 1).

## 10. Check 3, cards: the model directories also differ
Severity: nit
Status: resolved

Location: `vibegraph_checks.md:701`.

`diff -r prod_lhe/cards/boosted/models R/ew/cards/models` also lists `__init__.py`, `object_library.py` and
`write_param_card.py`. prod_lhe's copy has a python-3 port dated Dec 11; couplings, parameters and vertices are
identical, and `param_card.dat`, `run_card.dat` and `systematics.txt` do not differ. The physics is unaffected; the
sentence "process card and missing reweight card only" is inexact.

> Claude: Fixed: the *Cards* bullet now lists the model directory's differences (python-3 port; couplings, parameters
> and vertices identical).

> Reviewer: resolved (confirmed in the *Cards* bullet).

## 11. Deviations from the cards are not recorded
Severity: nit
Status: resolved

Location: `vibegraph_checks.md` §7.1 against §7.2.
- **EW sample size.** The card plans about 150k passing events at about 25 ms per passing event. The run produced
  73 985 events for about 1.1–1.2 CPU-h of generation, about twice the cost per event. The smaller sample and the
  reason are not stated.
- **Check-1 plant.** The card puts the plant in the same job with nboot 200. It ran as a separate job with nboot 100
  (`R/jobs/jobs_qq.txt`). This is harmless, but should be stated.

> Claude: Fixed, both recorded in §7.2.
> - **EW sample.** 74k events instead of about 150k: 67 ms per passing event (4 973 s of job CPU) against the card's
>   25 ms, so the errors are √2 larger.
> - **Check-1 plant.** It ran as its own job with `--nboot 100`.

> Reviewer: resolved (both recorded in §7.2).

## 12. Two wording slips in the fixes
Severity: nit
Status: resolved

- **`vg_cards.py:15-17`, the `boostedEW` docstring.**
  - It says "(sigma -3.4% after the filter)". At √ŝ the filtered σ is 14.905 / 15.405 = 0.9675 of the SM-scale
    value, so −3.2%; +3.4% is the reweight going the other way.
  - "its scale is sqrt(s_hat), the SM samples' (mT_t + mT_tbar)/2" is missing a conjunction ("…, but the SM
    samples' is …").
  - Per *Code*, the number is evidence and can be dropped from the comment; the trap alone is enough.
- **`vibegraph_checks.md` §7.2 check 3, *Planted F0 shift*.** It says the −0.03 plant is "below the threshold" and
  then that "the comparison fails for shifts of about −0.03 and larger". At |pull| ≥ 3, with the error 0.0099 and the
  observed +0.3σ offset, the smallest failing shift is about −0.033. Write "about −0.033 and larger".

> Claude: Fixed by team-lead (nit). `vg_cards.py`: the number is dropped and the conjunction added ("its scale is sqrt(s_hat), but the SM samples' is (mT_t + mT_tbar)/2, so its PDFs differ"). `vibegraph_checks.md` §7.2: "about −0.033 and larger".
