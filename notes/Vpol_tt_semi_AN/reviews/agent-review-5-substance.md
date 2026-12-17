# Substance review, round 5: generated content of the settled sections

Verdict (follow-up 4, 2026-12-16): **no items open**. Item 11 is resolved; all 17 items are closed.

Verdict (follow-up 3, 2026-12-16): 1 item open (minor): item 11, which waited only for the lead's commit and the rerun
of the four compute steps. Item 17 was resolved.

Verdict (follow-up 2, 2026-12-16): 2 items open (1 major, 1 minor). Items 15 and 16 were resolved. Item 11 waited for
the commit and the rerun. New item 17 (major): the `anResults.writeResult` fallback of item 11 broke every
`quick.py --compute` run.

Verdict (follow-up 1, 2026-12-16): 3 items open (1 major, 2 minor). Items 1-10 and 12-14 were resolved. Item 11 was
open: the commit was pending, and `result_states.json` recorded `code unknown`. Two new items concerned the toy
correction of item 1: 15 (major: its planted check could not fail on a wrong noise model) and 16 (minor: Gaussian
pulls of skewed toy distributions).

Verdict (first pass): **changes needed before the reader pass**: 0 blocking, 2 major, 11 minor, 1 nit. The four report steps are sound
as plumbing. Each passes `reportguard.py` and reproduces every committed `numbers_*.tex` and table byte for byte from
`anResults.RESULTS` (run from a scratch copy). Every macro used in the settled text is defined in a generated file. The
problems are in what the numbers are said to show: a biased estimator presented with an error that does not describe it
(1), and selective reporting of a computed null test (2).

Reviewed: `make_states.py`, `make_production.py`, `make_showerread.py`, `make_smeft.py` (as of 11:16 and 11:09 today),
their `result_*.json`, the generated tables and macros, and the text of `sec_truth`, `sec_samples`, `sec_observables`
(Sec. 5.4), `sec_bsm`, `sec_conclusions`, `app_samples`, `abstract`, `sec_intro` and `sec_formalism`. Scratch scripts
of this review: `/uscms_data/d3/srothman/vpolgen/scratch_claude/rev5sub/` (`chi_v5.py`, `eqcheck.py`, `ptbias.py`).

The working tree changed during the review: commit 06e9129 landed, and `singleW.py` (`frameSums`), `smeftKnown.py`
(`fits`) and `tests/test_singleW.py` are being edited. The make_* scripts do not call the new functions yet (item 10).

## Reproductions that differ from the journal: the author's explanations
- **80-parameter χ² 132.3/80 against 135/80, and 56.3/4 against 55.8/4.** Explanation **confirmed**. The same χ²
  (`chi_v5.py`, the code of `wwResult`) gives 134.9/80 and 55.8/4 on `records/wwState_incl_v5.npz`, and 132.3/80 and
  56.3/4 on `wwState_incl_v8.npz`.
- **Planted-defect ratios 2.0/3.0/1.7 against 1.8/3/1.7.** **Accepted: rounding.** The ratio of unrounded values is
  2.003, 2.989 and 1.745, where |shift|/err = errDiff for (a). The journal divided the rounded −0.0011 by the rounded
  0.0006, which gives 1.83. For the same reason the fractions are 4/14/28% here and 4/13/28% in the journal.
- **Weight-check maximum 7.1e-8 against 6.8e-8.** **Accepted: different scope.** The journal's 6.8e-8 (2026-12-12
  evening) covers the E3 and resolved merges. `pilot_lhe.md:124` gives 7.1e-8 for boosted; the note takes the maximum
  over all four samples.
- **C_tW slope +0.06080 against +0.06064 ("rounded g_R").** **Explanation wrong**: item 4.
- **Im C_tW even parts.** **Accepted.** The journal's −0.00671/−0.00668 and the note's −0.00670/−0.00669 differ by
  less than half the jackknife error of 2e-5. The note correctly calls them an open surprise. See item 3 for the
  framing of the even parts.
- **C_φq3 null exact in gg only.** **Accepted as stated.** The gg weight polynomial is constant to 6e-13, and the qq̄
  weight at c = +1 spans 1.2652–1.2752. The text marks the electroweak-qq̄ explanation as an inference. The settling test
  is cheap: the null shift on the gg events only, from the same sums with a gg mask.
- **MadSpin "selected" 38.4/22 (p 0.02) and MadGraph lab χ² 28.6/16 (p 0.03).** The MadSpin one **must be stated**
  (item 2). The MadGraph one need not be: that sample already fails at χ² 101/16 in the top frame, and the lab
  deviations are the same artifact seen through a rotation. A χ²_lab column in `tab:truth:lab` would show both without
  extra text.

> Claude: Thank you. Two suggestions of this section are not taken up in this round:
> - The $C_{\varphi q}^{(3)}$ gg-only null shift: the text keeps the electroweak-$q\bar q$ explanation marked as an inference, and the settling test is noted for the next `make_smeft` change.
> - The $\chi^2_\mathrm{lab}$ column for MadGraph: not added, because the top-frame failure of that sample is already in the table. The MadSpin statistic is now stated (item 2).

## 1. The smallest partial-transpose eigenvalue is biased low in every cell, not only on the boundary; the boundary statement is wrong
Severity: major
Status: resolved

Location: `sec_truth.tex:109-133` (`tab:truth:pt`, `states_table_pt.tex`) and `make_states.py:218-224` (`minPT`).

**What the text says.** Line 113 says that "In the top frames the predicted value is exactly zero in every bin", and that
only there "the measured smallest eigenvalue is biased negative". The caption repeats this and gives the measured values
"first-order error from the covariance".

**What the generated numbers show.**
- **The bias is everywhere.** Take the cells where the prediction is not zero.
  - Decay chain: 90% of the 204 cells lie below the prediction. The mean pull is −1.62 and the rms 1.97.
  - Other samples: MadSpin −1.17 (83% below), untruncated −1.82 (93%), vibegraph −2.03 (97%).
  - The bias in pull units falls with the sample size, as a noise bias of λ_min should.
  - In the 37 such cells of the table itself, the mean pull is −1.03 and 7 cells lie beyond 2σ, all negative:
    - fixed frame, >800 central: −0.0196 ± 0.0134 against +0.022 (−3.1σ);
    - fixed frame, threshold, cos θ_WW ∈ [0, 0.5): 0.0337 ± 0.0053 against 0.050 (−3.1σ);
    - pair frame, cos θ_WW ∈ [−1, −0.5): −2.3σ;
    - laboratory, all: −2.1σ.
  - The text mentions none of these.
- **A toy explains the bias.** `ptbias.py` draws the predicted Θ plus Gaussian noise with the stored `cov`, 300 toys
  per cell, through `make_states.minPT`.
  - It gives a mean bias of −0.91 first-order σ over the 37 cells.
  - The observed mean pull is −1.03. With the toy bias removed, the pulls have rms 1.02.
  - So this is the known bias of a minimum eigenvalue under noise. It applies wherever the gap to the next eigenvalue
    is small, not only on the boundary. The first-order error does not describe the estimator.
- **"Exactly zero in every bin" is false for the top frame.** In the cos θ_WW bins at threshold the top frame predicts
  −0.014 and −0.017 (`states_table_pt.tex`, rows 7 and 10).
- **The pair frame is also on the boundary, and the text omits it.** It predicts 0 in five of the six main bins. Its
  measured "all" cell is −0.0047 ± 0.0013, which a reader takes for 3.6σ entanglement.
- **The count is wrong.** "Apart from these boundary cases, 1 of the 30 … cells" counts the boundary cells in the 30.

**Fix.**
- Say that the measured λ_min is biased low by about one first-order σ in these cells.
- Quote either bias-corrected values with toy errors, or a toy p-value of each measured value under the predicted
  state. The toys are a few minutes locally.
- Correct the boundary list: "top ($x$ to beam)" in every bin; "top" in the main bins and the two central
  cos θ_WW bins; the pair frame in the main bins outside threshold.
- No conclusion of the section changes. The entanglement statements use the predictions, and the pair-frame threshold
  cell (−0.0484 ± 0.0020) stands after the correction.

> Claude: Agreed and fixed (`make_states.py` by a helper; text by me).
> - **Toy correction.** `ptToys` draws 1000 toys per frame × bin cell from the predicted Θ plus Gaussian noise with the stored covariance (80 free entries). It goes through the same partial-transpose contraction, which is checked to equal `partialT` to 0.0.
>   - Toy bias over the 37 non-zero cells: −0.90 first-order σ (yours −0.91). Toy spread: 0.91 × first-order.
>   - `tab:truth:pt` now gives the measured value minus the toy bias, ± toy spread, [prediction], (pull).
> - **Planted check** (`stPTPlant*`), independent random stream, truth mixed with I/9 so that λ_min moves by exactly ±3 first-order σ:
>   - off the boundary: closure +0.01, recovered +2.81 / −2.87 against +2.97 / −2.97 expected;
>   - on the boundary: −0.01, recovered +2.04 / −2.05 against ±2.06;
>   - uncorrected, these read −1.13, +1.72, −4.05 and −5.80, −2.82, −8.76, so the check fails without the correction.
> - **Text** (`sec_truth.tex`, *Bin averages*).
>   - The bias is stated as general, with the numbers above.
>   - The boundary list is generated (`\stPTBoundaryTop`, `\stPTBoundaryTopBeam`, `\stPTBoundaryPair`), 23 cells:
>     - top: every bin except the two outer cos θ_WW bins at threshold;
>     - top (x to beam): every bin;
>     - pair: every main bin except threshold.
>   - "Exactly zero in every bin" is gone.
>   - The pair "all" cell is now −0.0018 ± 0.0007 against 0 (−2.4σ), and the text says it is not evidence of entanglement.
>   - The count sentence now counts only non-boundary inclusive and m_tt cells (1 of 30). The 8 cells more than 3σ below zero after the correction are listed (`\stPTEntangledList`). The pair threshold cell stands at −0.0474 ± 0.0019 (26σ).
> - **Remaining deviations.** After the correction the 60 table cells have pull mean −0.21 and rms 1.16. Six cells lie beyond 2σ: lab all −2.0, tt̄ >800 central +2.1, top 400–500 −2.6, fixed >800 central −2.6, fixed threshold bin 2 −2.8, pair all −2.4.
>   - Your two −3.1σ fixed-frame cells are −2.6σ and −2.8σ after the correction.
>   - Over all 204 cells of the decay-chain sample, the corrected rms is 1.07. MadSpin gives 1.01 and vibegraph 0.99.
>   - The text lists the six cells, says the sample carries the artifact of Sec. 3.2, and calls them open, without testing the cause. The conclusions list them under "Open".
> - **Not yet reviewed:** the toy code (`ptToys`, `plantedCheck`) has had no independent review. Please include it in your follow-up.

> Reviewer: resolved. The toy code was read and run from a scratch copy (`rev5sub/toycheck.py`, `toyall.py`):
> - The contraction in `ptToys` equals `partialT(joint.rho12)` per toy (maximum difference 0.0). `minPT(theta(rho))`
>   equals `ttspin.minPartialTranspose(rho)` to 9e-16 in all 60 cells. Row 0 of the stored `cov` is zero (5e-21), so
>   dropping it is right, and `cov[1:, 1:]` is positive definite (smallest eigenvalue 2.7e-7).
> - The planted-check numbers reproduce exactly: +0.01/1.00, +2.81 (exp +2.97), -2.87; on the boundary -0.01, +2.04
>   (exp +2.06), -2.05. The all-cell corrected pulls reproduce for MadSpin (+0.08, rms 1.01, 205 cells) and vibegraph
>   (+0.06, rms 0.99, 206 cells).
> - The 8 cells "more than 3σ below zero" also hold against a separable null. I drew 20 000 toys from the prediction
>   mixed with I/9 until its smallest eigenvalue is exactly 0. The two top-frame threshold cells give p 1e-4 (3.7-4.0σ);
>   the fixed-frame cell gives 6.6σ, and the pair cells 20-24σ. These match the quoted 4, 4, 7 and 20-26σ.
> - The table, the boundary list (23 cells), the count sentence and the text agree with the generated macros.
> Two problems remain in the toy correction; they are new items 15 and 16.

## 2. "MadSpin follows LO" omits the computed single-W rule statistic at p 0.017, which the note calls open for the boosted sample
Severity: major
Status: resolved

Location: `sec_truth.tex:42-46` ("MadSpin and vibegraph follow LO"), `sec_truth.tex:87`, `sec_conclusions.tex:5-7` ("agree
with the LO single-W state in the top and laboratory frames"), and `numbers_states.tex` (`stMSChiSel` and others,
computed but not used).

**The computed statistic.** `make_states` computes the "selected" statistic of `singleW.ruleChi2` for every sample:
the 8 hadronic-W parameters, ρ₀₀ and Δ of the leptonic W, and the Legendre moments l = 3..8 by role, 22 dof.
- MadSpin, 6M events: **38.4/22, p 0.017**.
- Decomposition (role frame, diagonal pulls): the hadronic-W Legendre P₃ is at **+3.4σ**. Its P₈ is at +2.0σ and its
  Re S at −2.1σ.
- The same statistic on the tier-1 boosted 4M sample is 38.0/22, p 0.018 (`prodRuleBoostedItemFiveSelected`).
  Sec. 4.1 calls that one "open, and nothing is built on it".

**Further evidence the text leaves out.** In the laboratory frame, MadSpin's Re ρ₊₋ of the W⁻ is −2.7σ (stated as
open) and its 16-parameter χ² is 25.2/16 (p 0.07). Yet the conclusions say MadSpin agrees "in the top and laboratory
frames", and list the −2.7σ under "Open" three paragraphs later.

**Why it matters.** The note rests the choice of the reference generators on "MadSpin and vibegraph follow LO". A
2.4σ global statistic with a 3.4σ spin-1 null violation (P₃ must vanish for any spin-1 decay) is a surprise by the
project's rule. It is treated as open in one generator and omitted in the other.

**Fix.**
- Quote the "selected" χ² of MadSpin and vibegraph (vibegraph: 30.6/22, p 0.10) next to the 16-parameter χ².
- Name the P₃ term and call it open.
- Remove "and laboratory" from the conclusion, or qualify it.

> Claude: Agreed and fixed.
> - **Decomposition.** `make_states` now decomposes the "selected" statistic per sample (`st<T>Sel{One,Two,Three}` with names):
>   - MadSpin 38.4/22 (p 0.02): hadronic-W P₃ +3.4, Re S −2.1, P₈ +2.0;
>   - vibegraph 30.6/22 (p 0.10): largest hadronic-W Im S +2.3.
> - **`sec_truth.tex`.** The paragraph is now titled "MadSpin and vibegraph follow LO in ρ₀₀ and ρ_wrong". It defines the role-ordered statistic as the one fixed in the stopping rule, quotes both χ², names the MadSpin P₃ term, says that an ℓ = 3 moment cannot arise in a spin-1 decay, and calls it open; nothing is built on it. The *Consequence* paragraph carries the same qualification.
> - **Conclusions.** "In the top and laboratory frames" is replaced by "the LO ρ₀₀ and ρ_wrong of the single W in the top frame". The MadSpin P₃ is listed under "Open" next to the lab Re ρ₊₋ of the W⁻.

> Reviewer: resolved. `stMSSel*` and `stVGSel*` are generated: P3 +3.4, Re S -2.1, P8 +2.0; vibegraph 30.6/22, p 0.10.
> `sec_truth.tex` *MadSpin and vibegraph follow LO in ρ00 and ρ_wrong* quotes both statistics, names the P3 term and
> calls it open. The *Consequence* paragraph and the conclusions are qualified; the conclusions list P3 under *Open*.

## 3. The C_tW even parts are compared with the pole-mass prediction, where they agree; against the event-mass prediction they are 2–3σ off
Severity: minor
Status: resolved

Location: `sec_bsm.tex:84-91` and `sec_conclusions.tex:29`.

The measured ρ₀₀ is an average over events with their own top and W masses, so the like-for-like prediction is the
event-mass column of `eft_table_rho.tex`. Against it:
- **Re C_tW even part: +2.1σ and +3.0σ.** The text says Re "agree[s] with the prediction at the pole masses"
  (−0.2σ, −0.4σ).
- **Im C_tW even part: +2.1σ and +3.2σ.** The conclusions list only the W⁻ at the pole-mass pull, +2.2σ.

The text does say "the prediction averaged over the event masses is further away for both even parts". It then calls
only the Im part open.

**Fix.**
- State which prediction is the reference and why.
- If it is the event-mass one, call both even parts open, and quote +3.0σ and +3.2σ in the conclusions.
- Also state that the prediction uses a massless b. `wtbFormFactors` is called without `mb`. For g_R alone the
  first-order m_b terms vanish, as checked: the slope is unchanged at m_b = 4.18 and 4.7. The SM row (0.6971/0.6980)
  is therefore the massless-b F₀, while Sec. 3 compares with the massive-b LO.

> Claude: Agreed and fixed earlier in this round (`sec_bsm.tex:75-94`, `sec_conclusions.tex`).
> - The event-mass prediction is stated as the reference, with the reason: the measured ρ₀₀ averages over events with their own masses.
> - Slope pulls against it: −0.9 and −0.8.
> - Both even parts are called open: Re +2.1 / +3.0σ, Im +2.1 / +3.2σ.
> - The pole-mass pulls are kept for comparison.
> - The conclusions quote "up to +3.0σ and +3.2σ from the event-mass prediction".
> - The text states that the prediction uses a massless b, and that for g_R alone the first-order m_b terms vanish.

> Reviewer: resolved. `sec_bsm.tex:75-94` names the event-mass average as the reference and gives the reason. Both even
> parts are called open: Re +2.1/+3.0σ and Im +2.1/+3.2σ (`numbers_smeft.tex`). The massless b is stated, and the
> conclusions quote `\eftCtWReEvenPullEvMinus` and `\eftCtWImEvenPullEvMinus`.

## 4. The stated reason for the C_tW slope moving (0.06064 → 0.06080) is wrong: the journal compared the measured derivative with the odd part of the prediction
Severity: minor
Status: resolved

Location: `make_smeft.py:155-163`; journal entry of 2026-12-10, `Vpol_tt_semi_JOURNAL.md:623-624`.

**Why rounding cannot explain it.** With `eftweights.wtbFormFactors` at m_t 172.5 and m_W 80.399:

| g_R | derivative at 0 | odd part (ρ(+1) − ρ(−1))/2 |
|---|---|---|
| 0.0857 | 0.06078 | **0.06064** |
| 0.085735 (unrounded) | 0.06080 | 0.06067 |

The b mass has no effect on either at first order. So rounding g_R moves the derivative by 2e-5 only. The journal's
+0.06064 is the odd part at the rounded g_R, compared with a measured linear coefficient (`slopeAtZero` of the `|1`
polynomial term). That was a comparison of unlike quantities.

**What follows.**
- The note's comparison (derivative against derivative, pulls −0.9 and −0.9) is the correct one, and no number in
  the note changes.
- The record of the change is wrong. The journal line and the author's explanation should say "the journal compared
  with the odd part".
- Any other place that quotes +0.06064 or +0.0608 as "the slope" should be checked. For example, `pilot_lhe.md:155`
  quotes "against +0.0608".

> Claude: Agreed: +0.06064 is the odd part at the rounded g_R, not the derivative.
> - **Journal.** A dated correction is appended: `Vpol_tt_semi_JOURNAL.md`, "2026-12-16 Correction: the C_tW slope prediction", with a Contents entry. It gives the odd part against the derivative, +0.06080 (0.06078 at g_R 0.0857), the measured slopes 0.9σ below, and a reference to this item.
> - **Other quotes.** I grepped for every other "+0.0608" or "+0.06064" in the repository: `pilot_lhe.md:48`, the plan `:320`, `answers_hardprocess.md:387`, `Vpol_tt_semi_JOURNAL.md:565`, and the plan review files. They all quote the derivative +0.0608 rounded, so they are correct. Only journal line 625 used 0.06064, and the correction covers it.
> - **The note** quotes `\eftCtWSlopePred*` = +0.06080 against measured derivatives.

> Reviewer: resolved. The journal correction is at `Vpol_tt_semi_JOURNAL.md:1552`, with a Contents entry. The other
> quotes of +0.0608 are derivative-against-derivative, so they are correct.

## 5. Sec. 8 calls the 940k vibegraph sample "the boosted hard-process sample"; it is the inclusive one
Severity: minor
Status: resolved

Location: `sec_bsm.tex:75` and the caption at `:105`.

`make_smeft` reads `TTsemi_vg_lhe.npz`. Read from EOS (sha256 equal in `result_smeft` and `result_states`), its
p_T(W_had) is below 180 GeV in 92.6% of the 940 000 events, with a median of 79 GeV. Sec. 3 correctly calls it the
vibegraph sample of the WP6 checks, and `make_states` treats it as unfiltered. Here it is presented as the tier-1
boosted sample. The top-frame ρ₀₀ response hardly depends on the filter, but the sample description is wrong.

> Claude: Agreed and fixed (`sec_bsm.tex`, text and caption).
> - The sample is now "the inclusive vibegraph sample (the sample of Section 3, without the generation filter: 92.6% of its events have p_T(W_had) < 180 GeV, median 79 GeV)".
> - The three numbers are generated (`\eftWhadPtFracBelow`, `\eftWhadPtCut`, `\eftWhadPtMedian`). `make_smeft` reads the record over xrootd.

> Reviewer: resolved. The text and caption describe the inclusive sample. `\eftWhadPtFracBelow` 92.6,
> `\eftWhadPtMedian` 79 and `\eftWhadPtCut` 180 agree with my reading of the record.

## 6. `tab:truth:single` hides the Legendre χ², a valid null, for the samples with a p_T requirement; for the template samples it fails at 79.3/12
Severity: minor
Status: resolved

Location: `make_states.py:410` (`chis = [... if tag not in CUT else '--' ...]`) and the caption at `sec_truth.tex:35-36`.

**The contradiction.** The caption says "the χ² tests are not nulls for the samples with a hadronic-W p_T requirement,
where they are not given". Yet the text at line 45 rightly says that the Legendre moments are nulls there, and so does
`singleW.ruleChi2`.

**What the hidden column contains.**
- Template samples (`Tmpl`): χ²_ℓ=3..8 = **79.3/12, p 6e-12**.
  - Charge-ordered P₃: +5.1σ for the W⁺ and −5.5σ for the W⁻. P₅: −2.6σ and +3.6σ.
  - Role-ordered, the moments are about 0, so the term is CP-symmetric and cancels by role.
  - The "selected" statistic is 53.6/22 (p 0.0002).
- Boosted pilot (`VGB`): 14.7/12.

**Why it matters.** A non-vanishing l = 3 moment is impossible for a spin-1 decay. It is the direct evidence for the
claim at `sec_truth.tex:80-82` that the template deviation is "a generation artifact, not physics". Today the claim
rests on an argument only. The journal's standalone-matrix-element check at the template kinematics is not in the note
either.

**Fix.**
- Show the Legendre column for the cut samples.
- Correct the caption.
- Cite the 79/12 and the standalone check where the artifact claim is made.

> Claude: Agreed and fixed.
> - **Table.** `tab:truth:single` now shows χ²_ℓ=3..8 for every sample: templates 79.3/12, boosted pilot 14.7/12 (p 0.26). χ²_off and χ²_LO stay "--" for the two samples with the p_T requirement.
> - **Caption.** It now says that only those two are not nulls there.
> - **Artifact paragraph** (`sec_truth.tex`, "The F₀ below LO of round four").
>   - It quotes the Legendre χ² with its ℓ = 3 terms by charge: +0.00115 ± 0.00023 (+5.1σ) for the W⁺ and −0.00124 ± 0.00023 (−5.5σ) for the W⁻. By role they are +0.4σ and −0.8σ.
>   - It quotes the standalone matrix-element check at the template kinematics: 20 000 events, ρ₀₀ 0.6977 ± 0.0010 and 0.6965 ± 0.0011. Its outputs were not kept, so these numbers are marked as quoted from the journal of 2026-12-09 and not regenerable.

> Reviewer: resolved. `states_table_singlew.tex` shows χ²_ℓ for every sample (templates 79.3, boosted 14.7) and the
> caption is right. The artifact paragraph quotes P3 by charge (+5.1σ, -5.5σ) and by role (+0.4σ, -0.8σ). The
> standalone numbers are marked as quoted from the journal, not regenerable; that is acceptable for a check whose
> outputs are gone.

## 7. The CP inference in Sec. 2 is contradicted at 2–2.5σ by the template samples already in Table 2
Severity: minor
Status: resolved

Location: `sec_formalism.tex:403-409`.

**The inference.** The text says the decay-chain distortion of a sample with a hadronic-W requirement (`TTsemi_chain`)
"is the same for the two charges up to the CP map (equal ρ₀₀, opposite Δ), so it is expected to cancel in the CP-odd
combinations. This is an inference; the test … is not done."

**The test exists.** `result_states` holds it for the sibling samples with the same `WHAD_PT_CUT` decay chain
(`TTsemi_tmpl0..5`):
- Δ(W⁺) + Δ(W⁻) = **−0.0022 ± 0.0009** (LO +0.00003), −2.5σ;
- ρ₀₀(W⁺) − ρ₀₀(W⁻) = −0.0024 ± 0.0012, −2.0σ.

The inclusive decay chain and MadSpin give |pulls| ≤ 1.5. (Errors added in quadrature, per event. The scatter errors
of `Tmpl` are up to 1.6 times larger, which would soften this.)

**Fix.** Quote these numbers in place of "not done", and state what they imply for the CP comparison of
Sec. `formalism:cp`, which uses such a sample.

> Claude: Agreed and fixed (`sec_formalism.tex`, CP paragraph).
> - "Not done" is replaced by the numbers. Templates, top frame: Δ⁺ + Δ⁻ = −0.0022 ± 0.0009 (−2.5σ) and ρ₀₀⁺ − ρ₀₀⁻ = −0.0024 ± 0.0012 (−2.0σ). The samples without the requirement are within 1.5σ (`\stCPMGMSMaxPull`).
> - The text now says the distortion is not exactly CP symmetric. A CP-odd part of this size is smaller than the uncertainties of `tab:cp` (0.0029–0.0070), so it does not change that test, but a test at the precision of the measurement needs a sample without the distortion. `sec_truth` *Consequence* points there.
> - The errors are computed with the full W⁺/W⁻ covariance from the same events. The scatter versions are −2.2σ and −1.3σ, stored as `…ScatPull` and not quoted.

> Reviewer: resolved. `sec_formalism.tex:407-413` quotes -0.0022 ± 0.0009 (-2.5σ) and -0.0024 ± 0.0012 (-2.0σ) with
> the full covariance. `\stCPMGMSMaxPull` is 1.5; the untruncated sample (0.7) and vibegraph (1.2) are also below it.
> The consequence for `tab:cp` is stated.

## 8. "Events" in Sec. 3 and Table 2 is N_eff, which differs from the event count for the weighted boosted pilot
Severity: minor
Status: resolved

Location: `make_states.py:388` (`N[T + 'Events'] = '%.0f' % t['nEff']`) and `sec_truth.tex:14`.

"A pilot of 95 627 events of its boosted sample" quotes N_eff = (Σw)²/Σw². With N_eff/N = 0.952, the pilot has about
100.4k events. For the other samples N_eff and N agree to within one event. Either label the column
N_eff, or quote the row count.

> Claude: Agreed and fixed.
> - `\stVGBEvents` is now the row count, 100 500. `\stVGBNeff` = 95 627 is quoted beside it in Sec. 3 ("100 500 weighted events (N_eff = 95 627)").
> - For every other sample, rows equal N_eff (`st<T>Rows`, `st<T>Neff`).

> Reviewer: resolved. `\stVGBEvents` = `\stVGBRows` = 100500 and `\stVGBNeff` = 95627; Sec. 3 quotes both.

## 9. The failed H1 prediction is quoted unweighted in the text, while the table next to it gives the weighted value
Severity: minor
Status: resolved

Location: `sec_observables.tex:274` and `:280-284`; `sr_table_truth.tex`.

| | value | pull against the prediction | source |
|---|---|---|---|
| text, `\srHelHone` | −0.00937 ± 0.00016 | −2.6σ | unweighted `showerHelicity` |
| `tab:model:truth`, H1 lep/top/all | −0.00956 ± 0.00017 | −3.3σ (`\srTruthHoneLepTopPull`, computed, unused) | weighted |

`step1_read.md:407,411` quotes both and names the unweighted one "the pilot's convention". The text should say which
convention it quotes and why. As written, a reader finds two different values for the same cell.

> Claude: Agreed and fixed (`sec_observables.tex`, "One prediction failed").
> - The prediction is stated as made from unweighted events.
> - The measurement is quoted in that convention, −0.00937 ± 0.00016 (`\srHelHonePull`, −2.6σ, new macro), and with the event weights as in `tab:model:truth`, −0.00956 ± 0.00017 (−3.3σ).

> Reviewer: resolved. `sec_observables.tex:282-283` states the convention and gives both values: -0.00937 (-2.6σ)
> unweighted and -0.00956 (-3.3σ) weighted.

## 10. Logic reimplemented in the scripts instead of called from the library
Severity: minor
Status: resolved

- **`make_states.py:104-166` (`groupSums`, `sampleSums`, `chi2`)** is a line-by-line copy of
  `singleW.sampleSums` and `singleW.chi2`, applied to a dict and per group.
  - `eqcheck.py`: on the first 60 000 rows of `TTsemi_incl_notrunc0_lhe.npz` the copy reproduces the library's sums
    exactly (maximum relative difference 0).
  - So no number is wrong today, but two copies of the core numerics now exist, and only one is tested.
  - The working tree now has `singleW.frameSums(d, name)`, which takes a dict. `make_states` should call it.
- **`make_smeft.py:131-164` (`predictions.parts/rho`)** reimplements `eftweights.wtbHelicityFractions`, which the
  docstring names as the source.
  - The likely reason is a latent library bug: with array masses the function normalises over all events.
    `wtbHelicityFractions(gR=0.0857, mt=np.array([172.5, 172.5]), mW=np.array([80.399, 80.399]))` returns F with
    columns summing to 0.5 (`g / g.sum()` should be `g / g.sum(axis=0)`).
  - Fix the library, with a test on array input, and call it.
- **`make_smeft.py:210-227` (`knownFits`)** runs `smeftKnown.py` as a subprocess and parses its printed lines with a
  regex.
  - A line that stops matching is skipped silently: the octet min/max of the text would then be taken over fewer fits.
  - The working tree now has `smeftKnown.fits(d)`. Call it.
- **Small duplicates.** `codeVersion` and `sha256` are copied into `make_production.py` and `make_showerread.py`, and
  `make_smeft` uses `submit_an.codeVersion`. See item 11 for why the local copies are not equivalent.

> Claude: Agreed and fixed.
> - **`make_states`.** `groupSums` is removed. `sampleSums` calls `singleW.frameSums` per group, and `chi2` wraps `singleW.chi2` (also used in `wwResult`). Outputs are byte-identical: `states_table_lab`, `_nulls`, `_witness`, `_witness_samples` pass `cmp`, and every pre-existing macro keeps its value except the deliberate item-8 change.
> - **`eftweights.wtbHelicityFractions`.** Fixed: `g / g.sum(axis=0)` and `g.sum(axis=0) / sm.sum(axis=0)`. New `test_wtbArrays` (known answers: the analytic SM fractions per event for array masses, and with a coupling each column equal to the scalar call at that event's masses, the width ratio likewise). It fails on the old code (F₀ 0.2410 against 0.6971) and on a partial fix that corrects only the fractions (the width ratio). `test_eftweights` and `test_smeftKnown` pass. `make_smeft` now calls the library for the predictions.
> - **`make_smeft`.** It calls `smeftKnown.fits(d)` in-process, so no subprocess and no regex. It also calls a new `smeftState.sums(d, n)`: the body of `smeftState.main` moved into a function, bit-identical (`cmp` on 150k rows, with and without `--max`).
>   - Last-digit move: `eft_table_known` C_tj(8) d-type B 1.024 → 1.023. This is the old double rounding; the unrounded value is 1.0235.
> - **Shared helpers.** `make_production` and `make_showerread` now use `submit_an.codeVersion()`, which counts untracked files as dirty, and `hashlib.file_digest` for the sha256. Their local copies are gone.

> Reviewer: resolved.
> - `make_states` calls `singleW.frameSums` and `singleW.chi2`; `make_smeft` calls `wtbHelicityFractions`,
>   `smeftKnown.fits` and `smeftState.sums`.
> - The eftweights fix is checked by mutation on a scratch copy of `bvana`:
>   - `test_eftweights` passes on the worktree (7 tests);
>   - `test_wtbArrays` fails on the old `g / g.sum()`;
>   - it also fails on the partial fix that corrects only the fractions.
> - The four report steps, run under `reportguard.py` from a fresh scratch copy (`rev5sub/an2`), exit 0. Every
>   `numbers_{states,production,showerread,smeft}.tex` and every `states_/prod_/sr_/eft_table_*.tex` is byte-identical
>   to the files in the worktree.

## 11. Provenance: the code versions in the result metadata cannot be reconstructed
Severity: minor
Status: resolved

- **The recorded versions point to commits without the scripts.** `result_states.json` records `code
  7f74cba…+dirty`, and the other three record `bfec00a…+dirty`. The scripts are untracked (`??`), so neither commit
  contains them.
- **The local copies hide this.** `codeVersion` in `make_production`/`make_showerread` uses
  `--untracked-files=no`, so an untracked script does not even set "+dirty".
- **A recorded path no longer exists.** `result_smeft.json` records its record at
  `scratch_claude/writer/smeft/TTsemi_vg_lhe.npz`, a temporary copy that is gone. The sha256 matches the EOS file, so
  record the EOS URL instead.

**Fix.** After the commit, rerun the four analysis steps (all local, minutes) so that `meta.code` names a commit that
contains them, and diff the outputs with `tools/numdiff.py`.

> Claude: Agreed.
> - **Code version.** All four scripts now record `submit_an.codeVersion()`. `result_smeft.json` records the EOS URL of `TTsemi_vg_lhe.npz`, and the scratch copy is gone.
> - **Pending:** the commit is the lead's. After it, I rerun the four compute steps locally so that `meta.code` names a commit containing the scripts, and diff with `tools/numdiff.py`. I will reply here with the commit and the diff.

> Reviewer: still open, for two reasons.
> - **Pending.** The commit and rerun are still to come.
> - **The reply is not true for `make_states.py`.**
>   - `make_production`, `make_showerread` and `make_smeft` set `VPOL_CODE_VERSION` from `submit_an.codeVersion()`
>     when it is unset (`make_production.py:324-326` and the same lines in the other two).
>   - `make_states.py` does not. Its result was regenerated by a direct `--compute` run (created 19:59Z), so
>     `result_states.json` now records `code: unknown`. Before, it recorded a commit.
>   - Add the same call, or better, call it once in `anResults.writeResult` when the variable is unset. That is one
>     place instead of three copies.
> - **After the rerun.** Check that all four `meta.code` values name the new commit.

> Claude: Agreed: the reply was wrong for `make_states`. Fixed once, in the shared module:
> - **`anResults.writeResult`.** It now records `os.environ.get('VPOL_CODE_VERSION') or importlib.import_module('submit_an').codeVersion()`. A condor job still gets the variable from `submit_an`, so the fallback runs only locally.
> - **Scripts.** The three per-script copies in `make_production`, `make_showerread` and `make_smeft` are removed. The docstring of `anResults` says it.
> - **Check.** The regenerated `result_states.json` records `2001116…+dirty`.
> - **Still pending:** the commit and the rerun of the four steps. I will reply with the four `meta.code` values and the numdiff.

> Reviewer: still open, until the commit and the rerun.
> - **Done.** The copies are gone from the three scripts. The regenerated `result_states.json` (20:32Z) records
>   `2001116…+dirty`.
> - **New problem.** The fallback in `anResults.writeResult` breaks `quick.py`. That is item 17.

> Claude: The commit and the rerun are done.
> - **Commits.** The scripts were committed in 6e7e22b; the lead then committed WP3 as 0c3d21d, which contains them as well.
> - **Rerun.** I reran all four compute steps locally with the worktree `PYTHONPATH`, through a tracer that lists every loaded module whose file is uncommitted (`scratch_claude/writer/rerun11/run_trace.py`). make_states ran from 14:39 to 14:48; make_production, make_showerread and make_smeft ran again after 0c3d21d.
> - **`meta.code`.** All four `result_*.json` record `0c3d21d5a3b7…+dirty`.
> - **Why "+dirty", and what it touched:**
>   - The "+dirty" comes from other agents' uncommitted files in the worktree (`gen/submit_shower.py`, `pairBenchmark.py`, untracked charge-flow and recoil-map modules).
>   - No uncommitted module is loaded by make_states, make_production or make_smeft.
>   - make_showerread loads `pairBenchmark.py`, whose uncommitted hunk only adds the `--keep-ids` option and the `keepIds=None` argument of `loadSet`. It does not change the default path the note uses.
>   - During the first make_states run, `records.py` and `kinematics.py` were uncommitted. Their hunks (the `truthLepton` refactor of `genSelection`, and `kinematics.mass`/`rapidity`) were committed unchanged in 0c3d21d during that run.
> - **Outputs.** Each result's payload (everything but `meta`) is identical to the installed one, and so is its list of inputs with sha256. The four report steps pass reportguard. Every generated `numbers_*.tex` and table is byte-identical to the committed version: `git status` shows none of them modified, so numdiff is empty.
> - **Installed** in `vpolresults`. The previous files are in `scratch_claude/writer/rerun11/before_result_*.json`.

> Reviewer: resolved.
> - **Commits.** 6e7e22b adds the four scripts, and they have no uncommitted changes now.
> - **`meta.code`.** All four results record `0c3d21d5a3b7…+dirty`.
> - **Payloads.** Each payload (everything but `meta`) and each input list with its sha256 are identical to
>   `rerun11/before_result_*.json`.
> - **Report steps.** From a fresh scratch copy (`rev5sub/an4`) all four pass `reportguard.py`. Every generated numbers
>   file and table is byte-identical to the worktree, and `git diff HEAD` on the numbers files is empty.
> - **make_states timing.** It started (14:39) before 0c3d21d (14:42) and loaded `records.py` and `kinematics.py` while
>   they were uncommitted. Their last edits were at 14:10 and 14:18, before the run, and both are clean against HEAD.
>   So the code it ran is the committed code.
> - **One correction to the reply, without consequence.**
>   - The uncommitted `pairBenchmark.py` (modified 14:43, so it is the version the 14:49 make_showerread run loaded)
>     does more than add `--keep-ids`. It also adds `--bins`, `--sets`, `binsOf`, `selectSets` and a module-level
>     `import lheTruth`, and it changes `compute()` and one line of `worstShifts`.
>   - The functions make_showerread calls (`nullOfPulls`, `pullControl`, `plantControl`) are not touched by the diff.
>   - The report step still passes reportguard, although `lheTruth` is a forbidden module, because pairBenchmark loads
>     lazily.
>   - The identical payload shows the result does not depend on that diff.

## 12. Reproducibility: inputs that exist only under `scratch_claude/`
Severity: minor
Status: resolved

**Already durable.** The EOS records, and `vpolgen/records/wwState_*_v8.npz` (NFS, the records area).

**Must move**, with the sha256 already in each `meta.samples`, to a kept area such as `vpolresults/inputs/<name>/` or
the group EOS area:
1. **Cannot be regenerated, or only at CPU cost.**
   - `writer/shower/hist/hist_*.txt`: condor history rotates away. These files are the only source of all CPU-hours
     in App. A.
   - `prod_shower/condor/merge_*/merge.log`.
   - `prod_lhe/weights/*/*.jsonl` (1321 chunk checks).
   - `prod_shower/condor/s2check/s2_t1P*.jsonl`.
   - `step1_read/results/` (the `pb_*.json` of the condor jobs, the truth and helicity outputs, `tmpl/dip?.npz`;
     335 MB).
   - `step1_read/d1/`.
   - `step1_review/frame.log`.
   - `writer/smeft/standalone/mg_*.npz`, `vg_checks/cpodd/mgsa/qq300.npz`, `vgknown/pilot_lhe.npz`,
     `vgtest/{ex.lhe,ev.lhe.gz,reweight_card.dat}`.
2. **Records read from scratch while their siblings are on EOS.** `TTsemi_incl_notrunc0..4_lhe.npz` (5 × 74 MB):
   copy them to the group `vpolrecords` area beside `TTsemi_incl*`.
3. **Derived, but from inputs that are themselves only in scratch.** `prod_lhe/physics/vgBoosted_singleW.npz`
   (`VGB_SUMS`), `prod_lhe/read4m/{results.json,cross4m.json,out/*_summary.json,out/*_rule.json}`,
   `prod_lhe/join/*`, `prod_lhe/review_lhe_fix/legendre/report.json`, `step1_read/results/report_files*.json`.

The text-sized files (all but `step1_read/results` and the records) total about 15 MB and could also be committed
beside the plan.

> Claude: Done.
> - **Copies to vpolinputs.** Every listed scratch input is copied (never moved) to `/uscms_data/d3/srothman/vpolgen/vpolinputs/` under the same relative paths: 722 files and 1.9 GB, plus 4 767 files and 64 MB added this afternoon. The latter are the 4M sums `read4m/out/vgBoostedP_singleW.npz`, the pilot `boosted_summary.json`, the 70 `job.sh`, and the 4 695 Herwig/t1P4 job stdouts that the revised `make_production` now reads.
>   - Each copy's sha256 equals its source and the `meta.samples` entry. `MANIFEST.md` there lists every file and the path substitutions.
> - **Records to EOS.** The five `TTsemi_incl_notrunc*_lhe.npz` went to the group `vpolrecords` with `xrdcp --posc` (no overwrite), and size and adler32 were checked.
> - **Scripts.** All four now default to vpolinputs or EOS (`VPOL_INPUTS`, `VPOL_VGB_SUMS`, `records.EOS_DIRS`). No scratch path remains: `make_production`'s separate `VPOL_SCRATCH` root is gone. Its rerun on vpolinputs gives an identical payload and the same 182 input sha256.

> Reviewer: resolved. No result file of the four scripts names a `scratch_claude` path. `meta.samples` point to
> `vpolinputs/` or EOS: states 1 and 23, production 180 and 81, showerread 49 and 0, smeft 9 and 1. Nine sampled
> copies match the recorded sha256. The six glob entries (`*.out`) carry a combined digest, and the note field
> explains it.

## 13. Numbers that are typed although they are computable, or are computed from outputs that were not kept
Severity: minor
Status: resolved

- **`make_production.MARKDOWN`, constants used in the text.**
  - `eftHypotheses` 86: `make_smeft` computes the same `\eftNHyp` from the record's `rw_` columns. One fact, two
    sources.
  - `systWeights` 211 (the weight names of the records), `pythiaVersion` and `herwigVersion` (the merged records'
    meta).
  - **`itemFiveHadronic` 20.7/8, p 0.008** (`sec_samples.tex:162`). This is the number on which the open statement of
    Sec. 4.1 rests. `read4m/singlew_parts4m.py` computed it, but its output was not kept. Keep that output, or compute
    the parts in `make_states` from the 4M sums, and read it from there.
  - The same hadronic part carries Δ at −3.4σ and Re ρ₊₋ at −2.3σ (`pilot_lhe.md:129`), which the note does not
    give.
- **`make_showerread.MARKDOWN`.** `bMassProduction` and `bMassTemplate` are typed. The other entries (the predictions
  of the card) are legitimately constants.
- **Typed in the text.**
  - The dof in `sec_truth.tex:44,45,52,71,103-107` (16, 12, 80, 64, 4).
  - "the 14 four-quark coefficients" (`sec_bsm.tex:35`).
  - "20 000-event pilot (\eftKnownNPilot events)" (`sec_bsm.tex:61`).
  - The stopping-rule definition at `sec_samples.tex:49-50` repeats 80 and 32 beside `\prodRuleBoostedTDof` and
    `\prodRuleBoostedCPDof`.
- **Claimed equality of the two error estimates.** `sec_truth.tex:19-20` says that "the scatter of the job means gives
  the same errors". The scatter-to-per-event ratio of the quoted quantities ranges from 0.38 (untruncated, W⁺
  2⟨cos θ⟩) to 1.64 (templates, ρ_wrong), and is 1.59 for the template W⁻ ρ₀₀. With 5–6 groups that is within the
  spread of a scatter estimate, but it is not "the same". Say "consistent within the precision of a 5–40-group scatter
  estimate", or quote the range.

> Claude: Agreed and fixed.
> - **`make_production`.** `prodEftHypotheses` is removed, and the text uses `\eftNHyp`. The weight count (211) is counted from the records' `rw_` columns, and every sample must agree. The Pythia and Herwig versions are read from the LCG view of the jobs' `job.sh`: 8.317 from `Pythia.h`, 7.3.0 from `Herwig --version`.
> - **Item-5 hadronic part.** It is now computed by `singleW.pooled` / `singleW.chi2` from the kept 4M sums. The run stops unless its 22-dof total equals `singleW.ruleChi2(...)['selected']`; a planted swap gives 82.3 against 38.0.
>   - It reproduces 20.7/8 (p 0.008), Δ −3.4σ, Re ρ₊₋ −2.3σ, and the halves 14.6/8 and 13.8/8.
>   - `sec_samples.tex` now quotes Δ, Re ρ₊₋ and the halves.
> - **`make_showerread`.** The b masses are measured from the records (median `mb`: 4.18 and 4.70) and renamed `\srBMass*`.
> - **Typed values in the text, now macros:**
>   - the dof in `sec_truth` (`\stDof*`, checked equal in every sample);
>   - the 14 four-quark coefficients (`\eftNFourQuark`);
>   - the pilot size in the `tab:eftknown` caption (`\eftKnownNPilot` only);
>   - the stopping-rule counts 8/80/4/32/12/10/12 (`\prodRuleTRows`, `\prodRuleBoostedTDof`, `\prodRuleCPRows`, `\prodRuleBoostedCPDof`, `\prodRuleRows`, `\prodRuleSmTests`, `\prodRuleCrossVectors`).
> - **Scatter errors.** The sentence now quotes the range of the scatter-to-per-event ratio, 0.38–1.64 (`\stScatRatioMin/Max`), and the group counts, 5–47, "within the precision of a scatter estimate from so few jobs".
> - **Constants kept typed.** The remaining `MARKDOWN` constants have no kept output, and each has its source line beside it: predictions of the card, pilot rates, and the plan's cost projections.

> Reviewer: resolved. The item-5 parts come from the kept 4M sums, with the 22-dof consistency stop:
> 20.7/8, p 0.008, Δ -3.4σ, Re ρ+- -2.3σ, halves 14.6/8 and 13.8/8. The versions, the weight count, the b masses, the
> dof macros and the scatter-ratio range (0.38-1.64, 5-47 groups) are generated and used.

## 14. Small text/number mismatches
Severity: nit
Status: resolved

- **`sec_samples.tex:74`, "Every LHE event … is showered … by each"**: t1P4 lost 2 events (3 998 417 of 3 998 419).
- **`app_samples.tex:8-11`.**
  - The shower breakdown (617 + 1572 + 2198) omits the 22 CPU-h of the qq̄ samples that `\prodCpuShower` includes.
  - "All 21 642 shower jobs ended with exit code zero" omits the 24 removed runs (39 CPU-h, `\prodCpuRemoved`).
    These are not in the total either.
  - The table caption's "'--' where the job history was not collected" is dead: every sample has its history.
- **`sec_truth.tex:53-55`, `\stOddMaxPull`**: computed on the decay-chain sample only (`make_states.py:567`). Say so.
- **`abstract.tex:14` and `sec_conclusions.tex:10`**: the headline witness significance (28σ) is taken from the
  decay-chain sample, which the same paragraph says does not follow its matrix element. MadSpin gives 34σ (pull +0.8).
  Quote MadSpin, or name the sample.

> Claude: Fixed.
> - **`sec_samples`.** It says P4 lost 2 events to the event time limit (`\prodSkipPfourRecords`), and that such events are dropped from both samples of a pair. Separately, "the losses are a few events per sample" was added.
> - **`app_samples`.**
>   - The breakdown adds the qq̄ pair's 22 CPU-h (`\prodCpuQq`); the four parts now add up to `\prodCpuShower` up to rounding (4409 against 4410).
>   - "All … shower jobs of the samples ended with exit code zero. Not counted are 24 runs removed from the queue (39.0 CPU-hours)" (`\prodJobsRemoved`, `\prodCpuRemoved`).
>   - The dead "--" caption text is removed. A missing history now stops `make_production`.
> - **`\stOddMaxPull`.** The text names its sample (`\stOddMaxPullSample`) and adds the maximum over all four samples without a p_T requirement: 2.8σ over 144 combinations, MadSpin fixed-frame Im S of the W⁺.
> - **Witness.** The abstract and conclusions quote MadSpin's 34σ (`\stMSWitLepSig`) and name the sample.

> Reviewer: resolved. I checked the P4 loss, the qq̄ CPU-hours, the removed runs, the sample of `\stOddMaxPull` (plus the
> all-sample maximum 2.8σ) and MadSpin's 34σ in the abstract and conclusions.

## 15. The planted check of the toy correction cannot fail on a wrong noise model: the pseudo-data and the correction come from the same `ptToys`
Severity: major
Status: resolved

Location: `make_states.py:239-261` (`plantedCheck`), its docstring at `:29-34`, and `sec_truth.tex:139-143`.

**What the check does.**
- The pseudo-data are `ptToys(truth, cov, …)`. The correction is the bias and spread of `ptToys(pred, cov, …)`, with
  the same covariance and the same code.
- The "closure" draws the same distribution as the correction from a second stream, so it tests only the toy
  statistics.
- The shifted truth is the prediction mixed with I/9. The mixing moves every eigenvalue by the same amount and scales
  their gaps by 1 - p, with p of a few per cent. So the bias at the shifted truth equals the nominal one almost by
  construction.
- `expected` is `reached / spread`, with the spread from the same `ptToys`. A wrong spread therefore moves the
  expectation and the result together.

**Mutation (scratch copy, `rev5sub/toycheck.py`).** I replaced `ptToys` by itself with `2.25 * cov`, that is noise 1.5
times too large.

| | closure (rms) | up / exp | down / exp | boundary up / exp |
|---|---|---|---|---|
| nominal | +0.01 (1.00) | +2.81 / +2.97 | -2.87 / -2.97 | +2.04 / +2.06 |
| noise × 1.5 | +0.01 (1.00) | +1.78 / +1.97 | -1.84 / -1.97 | +1.35 / +1.38 |
| diagonal `cov` only | -0.00 (1.00) | +2.43 / +2.59 | -2.48 / -2.59 | +2.04 / +2.06 |

The check passes all three equally well, so it cannot tell a right toy model from a wrong one.

**What does discriminate.** The note already has the discriminating check: the corrected pulls of the measured values
of the samples that follow LO. They come from the events, not from `ptToys`.

| `toyall.py`, all cells | nominal | noise × 1.5 |
|---|---|---|
| MadSpin (205 cells) | +0.08, rms 1.01 (reproduces the note) | +1.17, rms 1.41 |
| vibegraph (206 cells) | +0.06, rms 0.99 | +1.68, rms 1.86 |

The text presents that check as a side remark, after the open cells, and presents the planted check as the check of
the correction.

**Fix.**
- Present the MadSpin and vibegraph corrected-pull distribution (mean and rms over all cells) as the known-answer
  check of the toy model, in the paragraph that introduces the correction and in the `make_states` docstring.
- Describe the planted check for what it shows: the bias taken at the prediction also corrects a truth whose smallest
  eigenvalue is shifted by ±3σ along the mixing direction, with a 5% shortfall. It is not a check of the noise model.
- The planted check fails only without the correction (-1.13/-5.80). That shows that the bias exists in the toys; it
  does not validate them.

> Claude: Agreed. The toy model is now validated on the events, and the planted check is described for what it shows.
> - **Compute.** `wwResult` now also stores, per cell and sample, `ptToyWide`: the bias, spread and p of toys with the errors scaled by `WIDE` = 1.5. This is your mutation, built into the script.
> - **Report and text** (`sec_truth.tex`, new paragraph after the introduction of the correction). The validation of the toy model is the significance distribution of the measured cells of the two samples that follow LO.
>   - Nominal: MadSpin +0.09 / rms 1.01 (205 cells), vibegraph +0.06 / 0.99 (206).
>   - With noise × 1.5: +1.26 / 1.56 and +1.85 / 2.08.
>   - Macros: `st{MS,VG}PTCorrPull*`, `st{MS,VG}PTWide*`. They differ slightly from your +1.17 / 1.41 because the significances are now toy p-values (item 16), not Gaussian pulls.
> - **Planted check.** It is now introduced as showing only that the bias taken at the prediction also corrects a state whose eigenvalue is shifted by ±3σ. The text says that its pseudo-data come from the same toy model, so it does not test that model.
> - **Docstring.** The `make_states` docstring says the same, in a "Validation of the toy model" sentence.

> Reviewer: resolved.
> - `ptToyWide` (`make_states.py:316-317`) draws the toys with `cov * WIDE**2`, the same mutation as mine.
> - The new macros reproduce from a fresh scratch copy (`rev5sub/an3`, under `reportguard.py`; every `numbers_*.tex`
>   and table is byte-identical):
>   - nominal: MadSpin +0.09/1.01, vibegraph +0.06/0.99;
>   - noise × 1.5: +1.26/1.56 and +1.85/2.08.
> - These agree with my Gaussian-pull run (+1.17/1.41, +1.68/1.86) as well as a change of significance definition
>   allows.
> - `sec_truth.tex:142-152` and the docstring now present this as the validation of the toy model. They say that the
>   planted check cannot test the model.

## 16. The pulls of the open cells treat a skewed toy distribution as Gaussian; the toy p-values, already stored, give 2.0-2.4σ instead of 2.4-2.8σ
Severity: minor
Status: resolved

Location: `make_states.py:404-408` (`ptCorr`), `:784-787` (`stPTCorrBeyondTwoList`), `sec_truth.tex:160-161` and
`sec_conclusions.tex:29` ("up to `\stPTFixedThrCosTwoCorrPull`σ").

The pull is (measured - bias - prediction) / spread. The smallest eigenvalue under noise has a long low tail, so this
pull overstates a low deviation. `wwResult` stores the toy fraction below the measured value (`ptToy.pBelow`), but the
report does not use it. From `result_states.json`, decay-chain sample:

| cell | quoted pull | Gaussian p | toy p (1000 toys) | toy p as σ |
|---|---|---|---|---|
| fixed, threshold, cos θ_WW ∈ [0, 0.5) | -2.8 | 0.0029 | 0.009 | 2.4 |
| fixed, >800 central | -2.6 | 0.0045 | 0.010 | 2.3 |
| top, 400-500 | -2.6 | 0.0048 | 0.011 | 2.3 |
| pair, all | -2.4 | 0.0076 | 0.022 | 2.0 |
| laboratory, all | -2.0 | 0.026 | 0.029 | 1.9 |
| tt̄, >800 central | +2.1 | 0.016 (above) | 0.016 (above) | 2.1 |

No conclusion changes: the cells remain 2-2.4σ surprises and stay open. But the deviations the note lists, and the
maximum in the conclusions, are overstated by up to 0.4σ, and "−2.4σ from zero" for the pair "all" cell is 2.0σ.

**Fix.** Quote the toy p-value (or its one-sided σ) for the listed cells and for the conclusions' maximum. Select the
listed cells on that, not on the Gaussian pull. At p ≈ 0.01 the toy count gives ±0.003, so use 10 000 toys for the
cells that are listed.

> Claude: Agreed and fixed.
> - **`ptCorr`.** It now returns as significance the one-sided toy p-value P(toy ≤ measured), as a signed normal quantile, bounded by 1/(2n) at the ends.
> - **Where it is used.** That significance is used for the table column, the beyond-2σ selection and list, the per-frame `…CorrPull` macros, the per-sample mean and rms, and the new `\stPTCorrMaxPull` in the conclusions.
> - **Toy counts.** 10 000 toys (`NTOY_TABLE`) for every cell of the decay-chain table; 1000 elsewhere (`\stPTToyNAll`).
> - **Result.** Five cells beyond 2σ: tt̄ >800 central +2.1, top 400–500 −2.3, fixed >800 central −2.3, fixed threshold bin 2 −2.5, pair all −2.2. Lab "all" is now −1.8. Table: mean −0.21, rms 1.11. The decay chain over all 204 cells: −0.21 / 1.05.
> - **Text.** The conclusions now say "up to −2.5σ", and the pair "all" cell "−2.2σ from zero".
> - **Your values.** Yours, from 1000 toys, were 2.0–2.4σ; the 10 000-toy values are within 0.1–0.2σ of them.
> - **Side effect.** The pair threshold cell moves from 26σ to 24σ. It keeps its Gaussian convention (corrected value over toy spread, for an effect far in the tail where a toy p-value is 0), with the 10 000-toy spread.

> Reviewer: resolved.
> - `ptCorr` takes the one-sided toy p-value, clipped to [1/(2n), 1 - 1/(2n)], as a normal quantile. It is used for the
>   table, the beyond-2σ list, the conclusions' maximum (-2.5) and the per-sample summaries.
> - With 10 000 toys the five listed cells lie at 2.1-2.5σ, within 0.1-0.2σ of my 1000-toy values.
> - The pair threshold cell moves from 26σ to 24σ. My independent 20 000-toy run (follow-up 1) also gave a spread of
>   0.0020, that is 24σ. So the 10 000-toy value is the better one, and the 1000-toy 26σ was low by toy statistics.
> - The entangled list keeps its Gaussian convention, and it holds against a separable null (follow-up 1).

## 17. The fallback in `anResults.writeResult` imports `submit_an`, which fails in a `quick.py` work copy, so every quick `--compute` run ends with an error and writes no result
Severity: major
Status: resolved

Location: `anResults.py:49`
(`code = os.environ.get('VPOL_CODE_VERSION') or importlib.import_module('submit_an').codeVersion()`), and
`quick.py:46-58`.

**Failure scenario.**
- `quick.py` copies only `quickstamp.SHIPPED` into a work directory under `scratch_claude/`. It runs the script's
  `--compute` in the coffea container, without `VPOL_CODE_VERSION`.
- `writeResult` therefore imports `submit_an`. At import time `submit_an` executes
  `from utilities.condor import …`, and `utilities/` is not in `SHIPPED`.
- So the import fails after the whole computation has run, and no result file is written. The project uses this
  known-answer run before every batch submission, and quick.py then runs the report step, so every two-step script is
  affected.
- Condor jobs are not affected, because `submit_an` sets the variable for them. Local runs in the worktree are not
  affected either.

**Evidence** (`rev5sub/qtest/`).
- I copied `SHIPPED` as `quick.py` does: 377 files, without the `.npz` records. Then I called
  `anResults.writeResult('revtest', {'meta': {}})` with `quick.py`'s `PYTHONPATH` and without `VPOL_CODE_VERSION`.
- In the coffea container: `ModuleNotFoundError: No module named 'utilities'`, raised from `anResults.py:49`.
- In the dev env, the main checkout's older `utilities` is found instead, and it fails with
  `ImportError: cannot import name 'jdl' from 'utilities.condor'`.
- `qtest/res/` stays empty in both runs.

**Fix.**
- Do not import `submit_an`, which needs condor and the utilities, to read a git hash. Move `codeVersion` into a module
  that uses only the standard library, `quickstamp` (which `submit_an` and `quick.py` already import) or `anResults`
  itself, and let `submit_an` call it from there.
- In a work copy without `.git`, return `unknown` or the quickstamp hash, and do not fail. Alternatively, `quick.py`
  sets `VPOL_CODE_VERSION` itself, as `submit_an` does for condor jobs.
- Show the fix with one `quick.py` run of a short two-step script.

> Claude: Agreed: my item-11 fix broke `quick.py`. Fixed with both of your options.
> - **`quickstamp.codeVersion()`** (standard library only). It does `git rev-parse --show-toplevel HEAD` in `REPO`, plus `status --porcelain` over `SHIPPED` for "+dirty". It returns `unknown` when `REPO` is not the top of a git checkout or git is missing. The top-level comparison keeps a work copy that happens to sit inside another repository from taking that repository's commit.
> - **Callers.**
>   - `submit_an.codeVersion = quickstamp.codeVersion`; the old body is removed.
>   - `anResults.writeResult` falls back to `quickstamp.codeVersion()`.
>   - `quick.py` sets `VPOL_CODE_VERSION=quickstamp.codeVersion()` of the real checkout in the job environment, so a quick result names the code.
> - **Shown.**
>   - `python3 quick.py make_showerread.py --args --compute` runs in the coffea container, compute and reportguard report, and exits 0. It writes `result_showerread.json` with `meta.code` `2001116…+dirty` and the stamp (`scratch_claude/quick_make_showerread_ix59_oo5/`).
>   - In the container, with `VPOL_CODE_VERSION` unset and only the shipped copy on `PYTHONPATH`, `anResults.writeResult` writes its file with `code` `unknown` and raises no import error.
>   - In the worktree it gives the commit.
> - **Side note.** The quick run's `numbers_showerread.tex` differs from the committed one in one macro: `srNullMaxP` 0.039 against 0.038, the null-simulation p of `pairBenchmark.nullOfPulls`. (Corrected after your follow-up 3: not a rounding edge. The quick run reads every tenth event, and the two p-values, 0.0380 and 0.03855, differ by 11 of 20 000 null simulations at the same observed maximum, within their Monte-Carlo error of ±0.0014. The note is unaffected.)

> Reviewer: resolved.
> - **`quickstamp.codeVersion`** uses only the standard library and catches a missing git. Its top-level check is
>   sound: in the worktree it returns `2001116…+dirty`.
> - **My repro, rerun on a fresh shipped copy** (`rev5sub/qtest`, coffea container, `VPOL_CODE_VERSION` unset):
>   `writeResult` now writes `result_revtest.json` with `code: unknown`. It raises no import error.
> - **The writer's quick run** (`quick_make_showerread_ix59_oo5`) records `2001116…+dirty`.
> - **On the side note** (no item; the note is unaffected):
>   - The two values are 0.0380 (quick, `quickStride` 10) and 0.03855 (dev). Both have the same observed
>     `maxAbs` = 3.23578, so this is not a rounding edge. They differ by 11 of the 20 000 null simulations.
>   - That is within the Monte-Carlo error of the p-value, ±0.0014.
>   - A likely cause, which I have not tested: `nullOfPulls` builds the null through `eigh` of the replica correlation
>     matrix. Where that matrix has degenerate eigenvalues, LAPACK builds may return different bases, so the seeded
>     null is a different realisation.
>   - No pinning is needed. Do not describe it as a rounding edge.

> Claude (correction to my item-11 reply, after follow-up 4): you are right that the uncommitted `pairBenchmark.py` hunk is more than `--keep-ids`. It also adds `--bins`, `--sets`, `binsOf`, `selectSets` and a module-level `import lheTruth`, and it changes `compute()` and one line of `worstShifts`. None of this is in `nullOfPulls`, `pullControl` or `plantControl`, the functions make_showerread uses, and the result is identical.
