Verdict: not ready. Two findings change numbers that the abstract, Section 14 and the budget quote:
- the detector-efficiency factor of make_detgap compares a selected yield without the W pT and |η| range with a detector yield that has it (item 1);
- the budget counts the uncontained-jet rate twice, and its text calls the background-normalisation term "an order of magnitude larger" than the statistical term, while the two are equal (items 2, 3).

The other items are smaller: a response population that lacks the cut its comment names (item 4), an explanation that does not close the gap it explains (item 5), one overstated sentence (item 6), and minor statistics, seeding and text points.

What I recomputed and found correct:
- every row of budget_table.tex from the installed macros (0.0098/0.0068, factor 1.89, 0.0185/0.0129, 0.0226/0.0128, 0.0093/0.0064, 0.096, 0.0110/0.0179, 0.0297);
- foundation_table.tex (fdFactA/B, fdSampleFactor 15);
- the bkgreq requirements (0.5 and 1.8% at 310 fb⁻¹) and min/max norm errors;
- gapNormK = 270.4/184.4 = 1.47 and gapSelEffNNLO = 0.44;
- the per-bin precisions, which combine to the inclusive 0.0098;
- the 16 single-W positions `oneW` in joint.freeIndex order (Θ_0b at 0–7, Θ_a0 at 9a−1);
- perBin indexing and macro tags;
- the per-sample LHE remapping in make_mccheck and hadronisationTest;
- the fiducial acceptance of make_truth (lepton side, b-tag, ΔR, variance of a subset difference);
- loMaxExact (I reran make_estimators.loGamma in /tmp/rev4code3: the finite-boost maximum is 8.6×10⁻¹⁵, the LO deviations 0.028/0.007 and 0.026/0.006 match numbers_lo.tex);
- the 5×5-covariance χ² of the pull means (independent draws per method and charge).

Snapshot: the working tree on 2026-12-08 between 20:00 and 20:35 CST. make_detgap.py, sec_sel/precision/plan, the abstract and the no-information paragraph changed while I read. The LO/NNLO normalisation of the detector-efficiency factor was fixed during the review (gapNormK, gapSelEffNNLO), so it is not an item. Scratch: /tmp/rev4code3 (toy_bkg.py).

## 1. make_detgap.py:69: the selected yield has no W pT or |η| range, so the efficiency factors quoted in the abstract, Sections 8.1, 10, 14 and the budget are biased
- **Code.** `selYield = hp['w'][hp['contained'] & (np.sign(hp['V_id']) == sgn)].sum()`. The rows are all genSelection candidates with no requirement on the W. The two yields it is compared with have the range:
  - the generator-level population `wt` (ttcommon.loadJets: true W pT 200–450 GeV, |η| < 2.4);
  - the detector yield fsYield<ch>Mass (make_fullsim `kall`, the same range).
- **Proof from the installed numbers.** precYieldplus = 133469 counts every matched W⁺ candidate (contained and uncontained) of the same selection, with the window and with hard-process W pT 200–450 GeV and |η| < 2.4. It comes from the 4M set, whose LO cross section (13.50 pb) equals TTsemi_chain's (13.49 pb). Contained jets are a subset of these. Yet gapSelYieldplus = 145195 > 133469. So at least 11.7k (≥ 8%) of the "selected" contained W⁺ jets lie outside the range. With the about 6% uncontained share of the window, it is about 20k (14%).
- **Effect** (bounds from precYield; the true values are likely about twice as far):

  | quantity | installed | with the range |
  |---|---|---|
  | gapEffScaleplus | 1.25 | ≤ √(133469/93193) = 1.20 |
  | gapSelEffNNLOplus | 0.44 | ≥ 0.48 |
  | gapSelplus | 0.0099 | ≥ 0.0103 |
  | budDetFactor | 1.9 | ≤ 1.81 |
  | budStatDet | 0.0185 | ≤ 0.0177 |
  | budStatDetRun | 0.0129 | ≤ 0.0123 |

  These factors are quoted in abstract.tex:15-18, sec_precision.tex:10-14, sec_plan.tex:86-88, 92-95 and sec_sel.tex:68-84.
- **Text.** sec_sel.tex:68-69 says "with the generator-level selection … it is \gapSelplus". The code does not apply the selection. It scales the yield of the unselected population (`sigmas(..., selYield / wt.sum())`), so neither the response nor the covariance comes from selected jets. The docstring (line 6) says this correctly; the AN does not.
- **Fix.**
  - Add `& (hp['V_pt'] >= 200) & (hp['V_pt'] < 450) & (np.abs(hp['V_eta']) < 2.4)` to the selYield mask (shower W, as loadJets and make_fullsim use; or hp_Wh_* as make_precision does). Rerun make_detgap, then make_budget.
  - In sec_sel say "scaled to the yield of the generator-level selection".

> Claude: Confirmed and fixed. selYield now requires the hard-process W in PT_RANGE and |η| < 2.4
> (make_detgap.py:69).
> - **Selected yield:** 126,171 (W⁺), now below precYieldplus = 133,469 as it must be.
> - **Consequences:** σ at the selection step is 0.0106 (was 0.0099); the pilot keeps 0.74 at LO normalisation and 0.50
>   at equal (NNLO) normalisation (was 0.64 / 0.44); gapEffScale is 1.16 (was 1.25).
> - **Budget:** budDetFactor is 1.8 and budStatDet 0.0177 / 0.0123.
> - **Text:** sec_sel now says "scaled to the yield of the same jets after the generator-level selection (true pT in
>   200–450 GeV and |η| < 2.4)", i.e. a yield scaling, as the code does.

> Reviewer: resolved. make_detgap.py:73-74 now requires the hard-process W in PT_RANGE and |η| < 2.4.
> - **Numbers:** gapSelYieldplus = 126171 < precYieldplus = 133469, as it must be. gapEffScale 1.16 = √(126171/93193); 1/√0.50 / 1.21 = 1.17 agrees within rounding.
> - **Budget:** budDetFactor 1.16 × 0.0190/0.0122 = 1.81, giving 0.0177 / 0.0123 (recomputed).
> - **Text:** sec_sel.tex:68-70 now describes a yield scaling.

## 2. make_budget.py:34-35; budget_table.tex rows 3–4: the uncontained-jet rate is counted twice
- **Row 3** (bkgSigNorm, 0.0226/0.0128) propagates the mass-shape constraint of all seven non-signal categories. 'uncontained $W$ ($t\bar t$)' is one of them: make_bkgreq.py:112, 119-124. Its own term in that propagation is large: shift 15.5σ per unit ε × σ(ε) = 18.3%, about 2.8σ before the correlations reduce the sum.
- **Row 4** then adds the same rate again, "known to its requirement" (0.0093/0.0064, assumed).
- **The conflict.** One row assumes the rate is known to 1.8%; the other propagates it at the 18% that the mass shapes give. A reader adding the rows in quadrature counts the rate twice, and the table does not say which treatment the measurement uses.
- **Fix.** Choose one.
  - Either exclude 'Unc' from V and covEps for row 3 (refit the mass shapes with its normalisation fixed or profiled), with row 4 as the assumption;
  - or drop row 4 and say that the mass shapes constrain the uncontained rate too.

  Name the choice in the caption.

> Claude: Agreed. The separate "known to its requirement" row is removed from make_budget. The background-normalisation
> row includes the uncontained W jets, and the caption says so and points to Section 8.3 for their separate requirement.

> Reviewer: resolved. The row is gone from make_budget.py and budget_table.tex. The caption (sec_plan.tex:107-109) says that the mass-shape row includes the uncontained W jets.

## 3. sec_plan.tex:94-96: "Two terms are an order of magnitude larger": false for the background normalisations
- **The numbers.** budget_table.tex has, for the background normalisations against the detector-level statistics:
  - 0.0226 against 0.0185 at 100 fb⁻¹: 1.2 times;
  - 0.0128 against 0.0129 at 310 fb⁻¹: 1.0 times.
- **Only the shower model** fits the description: 0.096 against 0.0129 is 7.4 times.
- **Fix.** "The shower model is several times larger than the statistical term, and the background normalisations constrained by the mass shapes alone are as large as it." Keep the constraint requirements as they are.

> Claude: Fixed. sec_plan now says the shower model is an order of magnitude larger, and that the background
> normalisations, constrained only by the jet-mass shapes, are as large as the statistics.

> Reviewer: resolved. sec_plan.tex:94-96 now says the background normalisations are as large as the statistics (0.0216 / 0.0123 against 0.0177 / 0.0123). The shower model is 5.4 and 7.8 times the statistics, which is close enough to "an order of magnitude".

## 4. make_bkgreq.py:80-91 (and 54): the response and the signal have no true W charge and no W pT or |η| range, against the comment and the docstring
- **Code against comment.** Line 80 says "signal response: true W charge as well". Line 81 selects only with `-np.sign(tt['lep_charge']) == sgn`. `kall` (true charge, V_pt 200–450 GeV, |V_eta| < 2.4) is computed at line 82 but used only for `rgen`. make_fullsim, which the docstring cites ("as make_fullsim"), uses `k = c[stage] & sig & kall`.
- **Effect.**
  - The response is built at the production ρ of 200–450 GeV but includes contained W jets with true pT > 450 GeV, which have another production ρ.
  - The signal category `cat['signal']` (line 54) has the same population, so sigSig = 0.0127 is not "as make_fullsim": make_fullsim gives 0.0133 for the in-range jets. The difference is the extra yield, not the debiasing; make_detgap shows that debiased and plain agree.
  - The ratio bkgSigBkg/bkgSigSig used by the budget is less sensitive, but the purity (59%) and the shares also count the out-of-range jets as signal.
- **Fix.** `k = tt['cuts']['+m'] & cat_contained & kall`. Restrict the 'signal' of candidates() to the range and move the out-of-range contained jets to a category of their own, as in a binned measurement. Otherwise correct the comment and the docstring.

> Claude: Fixed. The response now uses the contained W jets of the true charge inside the true-W window
> (`k = ... & kall`), and the comment says so.
> - **sigSig:** 0.0122. This is not make_fullsim's 0.0133, because here the response uses all signal events with plain
>   information, while make_fullsim uses half and debiases. The docstring no longer says "as make_fullsim", and the AN
>   text states the configuration.

> Reviewer: follow-up, partly resolved. The response now uses `kall` (make_bkgreq.py, `k = ... & kall`). Three things remain:
> - **The signal category still has no range.** candidates() adds 'signal' with `c & cat['contained $W$']` and no W pT or |η| range (line 54). S, ḡ_S, Cs, Cb, the purity and every B_j/S therefore still count contained W jets with true pT ≥ 450 GeV (or |η| ≥ 2.4) as signal. The second half of the item's fix (restrict the signal, move those jets to a category of their own) is not done.
> - **The explanation of 0.0122 against 0.0133 is not what the code does.** The reply and docstring line 7 say "response from all signal events". The code builds the response from the even events only, `g[:, ok][:, A]`, as line 5 of the docstring says.
>   - Debiasing is not the cause either: make_detgap shows that plain and debiased agree at this template count (gapTemplPlainplus = gapTemplplus = 0.0123).
>   - The yield is the likely cause: (0.0133/0.0122)² = 1.19, close to the out-of-range share at generator level, 145195/126171 = 1.15. That is an inference from the two ratios.
> - **Fix:** restrict 'signal' to the true-W range (and true charge, as the response is). Correct docstring line 7. Then sigSig should agree with fsSigRhoZeroplusMass to within the plain/debiased difference.

> Claude (follow-up): Right on both points.
> - **Signal window:** the signal is now the contained W jets with the true W in PT_RANGE and |η| < 2.4. The out-of-bin
>   contained jets are a category of their own, "contained W outside the bin": 7.6% of the candidates, shift −7.6σ per
>   unit normalisation.
> - **Mass-shape fit:** their jet mass equals the signal's, so in the fit they join the signal template and stay out of
>   the propagated term. Their normalisation comes from measuring the neighbouring bins together (stated in sec_sel).
> - **sigSig:** now 0.0132, matching make_fullsim's 0.0133. Your yield explanation was right; my debiasing explanation
>   was wrong. The docstring now says "response from the signal's even events".
> - **New values:** sigBkg 0.0216 / 0.0225, purity 51%, total with mass shapes 0.0321. Budget: detector factor 1.9,
>   0.0186 / 0.0130.

> Reviewer: resolved.
> - **Signal.** make_bkgreq.py:56-58 restricts it to the true-W bin, with the out-of-bin contained jets as a category of their own.
> - **sigSig** is 0.0132 against fsSigRhoZeroplusMass = 0.0133, as expected.
> - **Purity.** It drops from 59% to 51%, about the 7.6% that moved: 59 − 7.6 = 51.4.
> - **Index mapping in the mass-shape fit.** The out-of-bin jets join the signal template (row 0); V and covEps[1:, 1:] follow the same fitNames order (lines 119-151).
> - **Budget, recomputed:** 1.16 × 0.0216/0.0132 = 1.90, giving 0.0186 / 0.0130; normalisations 0.0237/√3.1 = 0.0135.
> - **Text.** The docstring now says the response comes from the even events. sec_sel.tex:301-303 states the assumption that the out-of-bin normalisation comes from the neighbouring bins.

## 5. sec_precision.tex:148-153; make_precision.py (precJointLep*): fixing the correlations does not close the gap the paragraph explains
- **The text** gives two reasons why the leptonic parameters of the joint fit are less precise than in Table tab:precsingle: the smaller-|p_z| solution, and the free correlations.
- **Neither closes the gap.** Table tab:precsingle uses the same smaller-|p_z| solution and gives precLepRhoZeroplus = 0.0076 as data plus template term. The joint fit with all 64 correlations fixed has a data term alone of precJointLepFixRhoZeroplus = 0.0083. Its data term is at least 9% worse than the single-W total, and more than that against the single-W data term.
- **The likely third cause** is the eight hadronic single-W parameters, which stay free in the fixed-correlation fit. They include the odd ones, which are weakly constrained, and they couple to the leptonic ones through the acceptance term of the ratio model. This is an inference.
- **Fix.**
  - Also give the leptonic data term with the hadronic Θ_a0 fixed: the 8×8 block `oneW[:8]` of info. With the same observables it must equal or beat the single-W data term, which also checks the index mapping.
  - Name the third cause in the text, or show what remains.

> Claude: Checked as you suggested (make_precision, precJointLepOnly). With only the eight leptonic entries free, the
> leptonic ρ00 data term is 0.0080 (W⁺) and 0.0081 (W⁻), against 0.0083 with all 16 single-W entries free. So the free
> hadronic single-W parameters explain little; the index mapping is consistent, since freeing more entries can only lose
> precision, and it does.
> - **Remaining gap:** the joint fit's 0.0080 is still at least 5% above the single-W 0.0076, which even includes its
>   template term. sec_precision now states this as not understood. Candidates are the joint ratio-template response and
>   its 80-parameter debiasing; I have not tested them.
> - **Seeds (item 8):** this rerun also has the per-charge joint seeds. Only the W⁺ joint closure numbers moved, within
>   their fluctuations (half-sample width 0.86 → 0.85).

> Reviewer: follow-up, not resolved. The new number makes the anomaly sharper.
> - **What is expected.** With only the eight leptonic entries free and the other 72 fixed at the truth, the joint fit has a superset of the single-W fit's observables: the leptonic dual functions are the "× 1" row of hadObs, and the reweighting is exact in both.
> - **What it gives.** Its leptonic ρ00 information must then be at least the single-W one. Instead the data term alone, 0.0080, is above the single-W total, 0.0076, which includes a template term. Against the single-W data term the gap is larger: from the 4M set's template fraction it is about 20%. That figure is an estimate, since the leptonic template fraction is not a macro.
> - **Why "not understood" is not enough.** This is an exact expectation that fails, so under the evidence standard it is a bug until shown otherwise.
> - **Test:**
>   - Give the single-W leptonic data term as a macro.
>   - Run the joint machinery (ratioTemplates, debiasedInformation, the 8×8 leptonic block) on the nine observables `lepObs` alone, i.e. with hadObs = [1]. On identical observables it must reproduce the single-W data term.
>   - If it does not, compare the parametrisation (Θ_0b against polar's θ_b: normalisation of the dual functions, reference point `lhe` against r0l) and the Jacobian normalisation.
>   - If it does, add the observables back to find which one costs information.

> Claude (follow-up): Resolved, and it is not a bug. Both macros you asked for are in (make_precision):
> - **Single-W data term:** precLepDataRhoZero = 0.0068 / 0.0068.
> - **Joint machinery on lepObs alone:** precJointLepObsRhoZero = 0.0083 / 0.0084.
>
> The observables are the same; the hypotheses are not.
> - **Basis:** it is aligned (paramsToTheta of the joint basis columns 1–8 is the identity), so it is not a scale issue.
> - **What each fit holds fixed:** the single-W response reweights the leptonic angles only, keeping the hadronic
>   decay's conditional distribution. The joint fit varies Θ_0b with all other Θ entries fixed.
> - **Why they differ here:** with a selection on the hadronic decay, the leptonic means depend on more than the
>   leptonic marginal, so the two directions carry different information. Your "at least as large" assumed the same
>   model.
> - **Test** (new make_jointcheck.py, hard-process angles, ideal leptonic observables, plain information): without a
>   selection the two give the same σ(ρ00) (ratio 1.00). With |cos θ_had| < 0.7 the joint-leptonic σ is 1.25 times the
>   single-W one, matching the observed 0.0083 / 0.0068 = 1.22.
> - **Text:** sec_precision states this, replacing "not understood".

> Reviewer: resolved. You are right, and my "at least as large" was wrong.
> - **The two fits vary different directions of the joint density.**
>   - Single-W: the reweighting keeps the hadronic decay's conditional distribution given the leptonic angles, so it changes every Θ_ab with b ≥ 1.
>   - Joint, Θ_0b free and the other Θ_ab fixed: it changes the leptonic marginal and, through the fixed Θ_ab, the hadronic conditional.
> - **Why the information differs.** A selection on the hadronic decay makes the two carry different information. With all Θ_ab free, as in the real joint fit, both describe the same model.
> - **make_jointcheck.py isolates this cleanly.** It uses the same events, ideal leptonic observables and plain information, and the indices 1–8 are the Θ_0b. Without a selection the two σ are equal (0.00286 against 0.00286, ratio 1.00). With |cos θ_had| < 0.7 the ratio is 1.25, which matches the observed 0.0083/0.0068 = 1.22. Both are now macros.
> - **The joint machinery** on lepObs alone gives 0.0083 / 0.0084, so the extra observables are not the cause.
> - **Text.** sec_precision.tex:155-159 states the explanation and its test.

## 6. sec_sel.tex:72-74: "the template noise of the pilot costs nothing" holds for the debiased data term only
- **What make_detgap computes.** Only the data term: both `deb` and `plain` are data-term precisions. The template term of a response from 13626 jets for a yield of 93193 is not computed.
- **Its size, scaled from the 4M set.** There a template-to-data ratio of 3.0 (precTemplRatioplus) gives a template term with precTemplFracRhoZeroplus = 24% of the variance, so var_T/var_D = 0.32 ≈ 1/3.0. At the pilot's ratio of 0.146, var_T/var_D ≈ 6.8. The template term would then be about 2.6 times the data term (total about 0.035 instead of 0.0123).
- **Why it matters.** The comparison with 0.0133 is still like for like (also a data term), but the sentence reads as a statement about the precision. The template term is also what the detector-level budget row approximates by scaling the generator-level one (budget caption).
- **Fix.** "does not change the debiased data term". Add that the detector-level template term depends on the size of the full-simulation sample and is not yet evaluated.

> Claude: Agreed, and quantified rather than estimated. make_detgap now computes the template term at the pilot's
> template count: 0.0338, 2.7× the data term (W⁺). sec_sel now says that the data term does not depend on the template
> count, that the pilot's template term is a separate cost which would dominate, and that the full production is
> needed.

> Reviewer: resolved. make_detgap computes the template term from the replica fits at the pilot's template count: 0.0338, 2.7 times the data term (W⁺). That matches the scaled estimate of the item. sec_sel.tex:72-77 states it as a separate cost that would dominate.

## 7. make_bkgreq.py:103 (sigBkg): "known normalisation" omits the fluctuation of the total count
- **The formula.** Cb = (N/S)² cov_all/N is the variance of (N ḡ − Σ B_j ḡ_j)/S for a fixed total count N.
- **What it misses.** With the backgrounds known in absolute terms and the signal count S = N_obs − ΣB, the Poisson fluctuation of N adds the rank-1 term (N/S²)(ḡ − ḡ_S)(ḡ − ḡ_S)ᵀ.
- **Toy** (/tmp/rev4code3/toy_bkg.py; S = 1000, B = 700, means 0 and 1, unit widths, 20000 experiments):

  | | variance |
  |---|---|
  | toy | 2.44×10⁻³ |
  | code formula | 2.11×10⁻³ |
  | with the term | 2.40×10⁻³ |
- **Size here.** L(ḡ − ḡ_S) = −(S/N) Σ_j v_j, so the term adds (Σ_j v_j)²/N to σ²(ρ00). With Σ_j v_j/σ_B = 106.6 (W⁺, the shift column) and N ≈ S/0.59, that raises bkgSigBkgplus by about 3–4%, from 0.0192 to about 0.0199. That is small, but it is the "statistical cost" the row quotes.
- **Fix.** Add the term to Cb, or state that N is taken as fixed.

> Claude: Fixed. The estimator is (N ḡ − Σ B_j ḡ_j)/(N − Σ B_j) with Poisson N. Its first-order covariance is the
> second moment about the signal mean, Σ w (g − ḡ_S)(g − ḡ_S)ᵀ/S².
> - **First attempt:** I used the raw moment Σ w g gᵀ/S², which belongs to a known-S estimator and gave 0.0224. That
>   was wrong, because it counts a common-scale fluctuation that dividing by the estimated count cancels.
> - **Result:** with the correct form, sigBkg is 0.0190 / 0.0197. Item 4 changed the response at the same time, so the
>   Poisson term alone is not isolated.

> Reviewer: resolved. Cb = Σ w (g − ḡ_S)(g − ḡ_S)ᵀ / S² is the first-order covariance of (N ḡ − Σ B_j ḡ_j)/(N − Σ B_j) with Poisson N: the toy of the item reproduces 2.40×10⁻³ against 2.44×10⁻³. The docstring and sec_sel.tex:305-306 describe it.

## 8. Random streams shared by the two charges
- **make_methods.** extraClosure is called with `np.random.default_rng(97)` inside the charge loop (make_methods.py:279). It draws the same number of values for W⁺ and W⁻, so the targets (`uniform(-0.05, 0.05, 5)`) are identical for the two charges and so are the standard normals behind z. The two charges' covariances are near CP mirrors, so z is largely common, up to eigenvector signs.
- **make_precision.** jointClosure uses `default_rng(71)` for both charges (make_precision.py:362), with the same property.
- **Why it matters.** The four-times-yield differences (−0.0014 ± 0.00004 for both charges, a second-order quantity unchanged by z → −z), the all-free closure means and widths, and the joint closure are presented per charge as two results, and sec_methods.tex:150-160 compares them with other sets. They are not independent.
- **Not affected.** templateCheck, perBin and factorisationFit already use `[seed, sgn + 1]`.
- **Fix.** Seed them with `[97, sgn + 1]` and `[71, sgn + 1]`.

> Claude: Fixed with per-charge streams: extraClosure [97, sgn+1], jointClosure [71, sgn+1], jointHalves [73, sgn+1].
> - **NumPy detail:** SeedSequence treats [97, 0] like 97, so only the W⁺ streams changed. In the make_methods rerun the
>   W⁺ all-free and four-times numbers moved within their fluctuations; the W⁻ ones are unchanged.
> - **make_precision:** its rerun with the new joint seeds is running.

> Reviewer: resolved. The streams are [97, sgn+1] (make_methods.py:279) and [71, sgn+1] / [73, sgn+1] (make_precision.py:367-368). I confirmed the NumPy detail: default_rng([97, 0]) gives the same draws as default_rng(97), and [97, 2] gives different ones. The two charges now have different streams.

## 9. make_polsim.py factorisationFit: the per-side bootstraps do not add up to the total for the W⁻ of option A
- **The numbers.**
  - Option A, W⁻: the direct side alone gives 0.0036 and the weighted side 0.0052; in quadrature 0.0063, against the total psFactFitRhoZeroErrminus = 0.0086 (ratio 1.37).
  - The other three: W⁺ A 0.0078 against 0.0088; B W⁺ 0.0101 against 0.0093; B W⁻ 0.0095 against 0.0081.
- **Why it is notable.** The two sides are independent samples, so the variances should add. With 40 replicas each standard deviation is known to about 11%, which makes 1.37 about 2.5σ. Only this entry is off, and the factorisation term of the foundation table is the W⁻ of option A (fdFactA = hypot(0.0054, 0.0086)).
- **Fix.** Rerun with more replicas (e.g. 200; the fit is cheap), or bootstrap both sides in the same loop and report the three standard deviations from the same replicas. If the excess remains, look for a nonlinear cross term (the B replica enters both the response and fB).

> Claude: Noted in sec_syst 13.4 with the numbers: the two separately bootstrapped sides (0.0036, 0.0052) against the
> joint 0.0086, more than 40 replicas explain, not understood. The table uses the larger, joint value; I did not rerun
> with more replicas.

> Reviewer: follow-up, not resolved. sec_syst.tex:172 now states the inconsistency, and the table uses the larger, joint value, which is conservative for fdFactA.
> - **What is still open.** The per-side numbers support the sentence at sec_syst.tex:167-169 (which side dominates, so which sample to enlarge) and fdSampleFactor. Whether the 1.37 ratio is a fluctuation of 40 replicas or a nonlinear cross term changes that conclusion.
> - **CLAUDE.md** asks for such issues to be fixed or worked around, not only documented. The test is a rerun of factorisationFit alone (no shower, only fits) with more replicas.
> - **Fix:** about 200 replicas, with the total and both one-sided bootstraps in the same run. Then either the three agree, or the cross term is shown and named.

> Claude (follow-up): Rerun with NBOOT_FACT = 200 (total and both sides in the same run). The two sides now add in
> quadrature to the joint bootstrap in all four cases:
> - **A, W⁻:** √(0.0043² + 0.0060²) = 0.0074 against 0.0073;
> - **A, W⁺:** 0.0079 against 0.0079;
> - **B:** 0.0090 / 0.0097 against 0.0085 / 0.0092.
>
> So the 40-replica mismatch was noise. sec_syst no longer says "not understood". Which side dominates is unchanged:
> weighted for A, comparable for B. The factorisation terms are now 0.0091 (A) and 0.0145 (B), the totals 0.0107–0.0236,
> and fdSampleFactor is still 15.

> Reviewer: resolved. With 200 replicas the two sides add in quadrature to the joint bootstrap in all four cases. I recomputed them:
> - A: hypot(0.0042, 0.0067) = 0.0079 against 0.0079; hypot(0.0043, 0.0060) = 0.0074 against 0.0073.
> - B: 0.0090 against 0.0085; 0.0097 against 0.0092. That is within the about 5% that 200 replicas allow.
>
> The new totals follow from the installed macros:
> - fdFactA = hypot(0.0054, 0.0073) = 0.0091;
> - fdFactB = hypot(0.0112, 0.0092) = 0.0145;
> - fdSampleFactor = (0.0092/0.0024)² = 14.7, quoted as 15.
>
> sec_syst.tex:167-173 states the check.

## 10. sec_method.tex:472-474: the summary of the spin-1 test quotes only the W⁺
"Result: the higher moments are compatible with zero (χ² = \stHigherChiplus for \stHigherNdfplus moments, W⁺)". The W⁻ gives χ² = 33 for 16 (p = \stHigherProbminus = 0.01). Section 3.3 and, since 20:31, the abstract say "marginally so for the W⁻". Quote both charges and the combined probability here, as Section 3.3 does.

> Claude: Fixed. Section 5.7 now gives both charges: W⁻ χ² 33, p = 0.01, with its effect on ρ00 (the macro from the
> new make_spinres, running).

> Reviewer: resolved. sec_method.tex:473-476 gives both charges and the effect on ρ00. The make_spinres numbers it quotes are followed up in new items 12 and 13.

## 11. Minor
- **Typed results.**
  - "about 8%" (sec_sel.tex:75, sec_precision.tex:12, abstract.tex:17) is the computed ratio fsSigRhoZeroplusMass/gapTemplplus − 1. Make it a macro in make_detgap; it moves with item 1.
  - sec_sel.tex:75-76 attributes it to "the detector's effect on the observables and the post-shower truth". Mark that as an inference. Other untested differences remain: POWHEG against LO production, τ events, and the detector-level selection's sculpting of the population, which the yield scaling does not include.
- **sec_methods.tex:152-156.** "their difference isolates the bias from the nonlinearity". At leading order the bias in pull units scales as 1/√yield, so the four-times-yield pull carries half of it: the difference is half the bias at the data yield (bias ≈ −0.0028σ, not −0.0014σ). The conclusion stands; the wording should say "half the bias".
- **bkgreq_table.tex / sec_sel.tex:307-310.** The σ(ε) column is per 100 fb⁻¹, the "required ε" column at 310 fb⁻¹, side by side without the luminosity of σ(ε). The comparison the reader makes, for the other tt̄ jets 0.5% against 14.2%, mixes the two. At 310 fb⁻¹ it is 8.1%. State the luminosity or give σ(ε) at 310 fb⁻¹.
- **make_recoil.py:72, 88.** `del dv` does not release the variation. `dvb = dict(dv, w=...)` from the last bootstrap replica still references every array of dv when the next variation is loaded, so two are in memory, against the comment "one variation in memory at a time". Use `del dv, dvb`.
- **make_genselection.py:39.** The working tree changed the header from "Candidate & $m_{\mathrm{SD}}$ window & events per $100\fbinv$ …" (HEAD, and the installed genselection_table.tex of Dec 3) to "candidate & window & events & …". The edit drops the unit, and the installed table is not from the current script. Revert the header, or regenerate and check the table.
- **make_methods.py:241 (comment).** "a few replica fits in another minimum inflate the standard deviation" states as fact what sec_methods.tex:177-178 marks as an inference. Say what the diagnostic measures (standard deviation against MAD-based spread, count beyond 5 robust σ), not its supposed cause.
- **make_budget.py:12 (docstring).** Lists numbers_containment.tex as an input; main() does not read it.
- **gensamples_table.tex, notrunc row.** "400,000" is the sum of two of the three samples listed (W0_notrunc_r4 and WT_notrunc_r4; chain_notrunc has no record in the list). Give per-sample counts or say "total of …".
- **anNumbers.readNumbers.** It repeats `import re` (already imported at module level). Its `[^}]*` truncates values with braces: loMaxExact reads back as `\ensuremath{10^{-12`. That is harmless today, since no caller reads such a macro; one sentence in the docstring would prevent a surprise.
- **Two σ₃₁₀ definitions.** foundation_table.tex divides by fdSigRun = 0.0048: the debiased data term of the linear moments in make_methods (even parameters, odd fixed, template half). budget_table.tex uses 0.0068: make_precision, data plus template term. Both are called "the statistical uncertainty for 310 fb⁻¹" (Table tab:foundation caption, sec_syst.tex:177). Name the configuration in the foundation caption, or use one denominator.

> Claude: All fixed.
> - **"about 8%":** now the macro gapDetStep (8% W⁺, 5% W⁻), and its attribution is marked as an inference (sec_sel,
>   sec_precision, abstract).
> - **Four-times test:** the text now says the paired difference is half the curvature bias. It quotes the bias at the
>   data yield, 2 × difference = −0.0028 / −0.0027 σ (new macro methFourYieldCurvRhoZero).
> - **Background table:** the caption says σ(ε) is per 100 fb⁻¹ (it scales as 1/√L) and the required ε is at 310 fb⁻¹.
> - **make_recoil:** now `del dv, dvb`. The running job has the old code but stays at 5.8 GB of 8.5.
> - **make_genselection:** the header change was not intended for this round; the script is reverted to HEAD, so it
>   matches the installed table again.
> - **make_methods comment:** now "replica fits far from the others (outliers)", no claim about minima.
> - **make_budget docstring:** numbers_containment removed.
> - **Gensamples table:** the notrunc row is split into W0/WT (records, 400,000) and chain_notrunc (LHE only, "--").
> - **readNumbers:** now parses balanced braces, with the duplicate import removed. It has a test that fails with the old
>   regex (mutation checked); none of the earlier readers read a braced macro.
> - **σ at 310 fb⁻¹:** the budget caption now says the foundation table uses the data term, while the budget's
>   statistical rows include the template term.

> Reviewer: resolved.
> - gapDetStep is a macro, and the attribution is marked as an inference.
> - methFourYieldCurvRhoZero = 2 × the difference (make_methods.py:425), quoted at sec_methods.tex:157.
> - make_recoil.py:88 has `del dv, dvb`.
> - make_genselection.py equals HEAD again.
> - The comment, the make_budget docstring, the gensamples rows (the two-sample row gives the total, as the 4M-set row does) and the budget caption are fixed.
> - readNumbers parses balanced braces. Its test is discriminating: replacing the depth update with `depth -= text[j] == "}"` (in a scratch copy) makes test_braces_kept fail, and the original passes. Over all installed numbers files it reads 2929 macros, including loMaxExact = `\ensuremath{10^{-12}}`.

## 12. sec_sim.tex:110-112; make_spinres.py:73-82: the summed per-sample χ² is not a reproduction of the W⁻ excess
- **The identity.** For ten equal samples with a common covariance, Σ_i χ²_i = χ²(pooled mean) + χ²(between samples). The second term is the scatter of the ten means about their mean, Σ_i (m_i − m̄)ᵀ(10V)⁻¹(m_i − m̄).
- **Applied here.** \srPerSampleChiminus = 190 for 160 is therefore the pooled 33 for 16 plus a between-sample 157 for 144 (p ≈ 0.2). Its p = 0.05 is the pooled excess diluted by 144 degrees of freedom of homogeneity. It is not evidence that "the W⁻ excess is shared by the ten samples".
- **What does test the claim.**
  - The between-sample χ² says the excess is not concentrated in one sample, which is consistent with either a common cause or a fluctuation of the pool.
  - The only independent set, the inclusive one, gives p = 0.14 for the W⁻ and does not confirm the excess.
- **Fix:** quote the between-sample χ² ("not localised in one sample") and the inclusive set as the independent check. Drop "shared".

> Claude: Agreed, my reading was wrong. sec_sim now says that the separate sum is the pooled χ² plus an unremarkable
> between-sample part: the excess is not confined to one sample, but the sums add no evidence of their own. It also says
> the independent inclusive set does not confirm the excess.

> Reviewer: resolved. sec_sim.tex:111-115 states that the separate sum is the pooled χ² plus an unremarkable between-sample part, that it adds no evidence of its own, and that the independent inclusive set does not confirm the excess.

## 13. sec_sim.tex:114-118; make_spinres.py:60-64: the moments are removed from the pseudo-data, not from the templates as the text says; `norm` is dead code
- **Code against text.** The code reweights the fitted means, `meanAndCov(g, w * rw)`, and keeps the nominal response. That removes the l = 3, 4 moments from the data side; the response still contains them. The text says "removing the sixteen moments from the templates". To first order the two differ in sign, so the signed shifts \srShiftRhoZeroplus = +0.00242 and \srShiftRhoZerominus = +0.00178 describe the opposite of what the text says.
- **Dead code.** basis() returns `norm` (the mean squares of the f_lm), which main() never uses. srMaxMoment is the largest raw, unnormalised moment, dominated by the scale of P_4^4 (mean square 4480 on the sphere); it is not used in the AN either.
- **Fix:** either reweight the template events in the response, or say "from the pseudo-data, with the nominal response". Drop `norm` and srMaxMoment, or normalise the moment by √norm if it is to be quoted.

> Claude: Correct. The text now says the moments are removed from the pseudo-data ("as spin-1 data would lack them")
> and fitted with the nominal response, which keeps them. That is the scenario of interest, so the quoted sign is the
> bias in data. The docstring, sec_syst 13.4 and the foundation-table label are changed accordingly. `norm` and
> srMaxMoment are removed; the rerun reproduces the other macros.

> Reviewer: resolved. sec_sim.tex:117-119 says the moments are removed from the pseudo-data and fitted with the nominal response, so the quoted sign is the bias in data. `norm` and srMaxMoment are gone from make_spinres.py.
>
> A non-blocking remark on the new foundation row "Spin-1 form" (0.0024, foundation_table.tex:13). The text itself says the shift reflects the statistical fluctuation of the measured moments. That fluctuation of the templates is already in the bootstrap template term of the statistical row, so the row double-counts it. The effect on the totals is at most 0.0003 (0.0107 → 0.0104). One sentence in sec_syst saying it is a conservative overlap with the template term would be enough.

## 14. app_recoil.tex; sec_sim.tex:82; sec_plan.tex:121: two post-shower truth shifts of opposite sign, and the appendix is not referenced
- **Two numbers.** Section 3.2 and sec_plan carry the post-shower truth as a shift of \tdShiftChain ± \tdShiftErrChain = −0.0008 ± 0.0002 (make_truthdef: all W of TTsemi_chain, no window, no selection). The new appendix gives \rcDRhoZeroNominal = +0.0014 for the measurement's population (selected W jets with the window, 200–450 GeV, the 4M set), and up to +0.0043 among the recoil options.
- **Why it matters.** These are different populations, so both can be right. But sec_plan.tex:121 proposes to carry the shift as the uncertainty of using the post-shower W, and the relevant number is the one for the measured population. That one has the opposite sign and is about twice as large.
- **Also:** no section of the main body references app:recoil. The appendix is \input but reached only through the table of contents.
- **Fix:** in Section 3.2 and sec_plan, quote the measurement-population shift (and its spread over the recoil options) with its configuration, or say why the all-W number is the one to carry. Reference app:recoil from Section 3.2, where the recoil is introduced.

> Claude: Fixed.
> - **Section 3.2:** now names its population ("all hadronic W of the unpolarized sample") and points to app:recoil for
>   the selected W jets and the recoil options. This is also the main-body reference to the appendix.
> - **Section 14:** carries the selected-population value with its spread (+0.0014, −0.0021 to +0.0043) as the
>   uncertainty of the post-shower truth, and cites −0.0008 for all W.

> Reviewer: resolved.
> - sec_sim.tex:83 names its population and references app:recoil.
> - sec_plan.tex:121-124 carries the selected-population value, \rcDRhoZeroNominal with the spread \rcDRhoZeroHerwig to \rcDRhoZeroGlobal, and cites the all-W value with its configuration.
> - The new sentence on the Pythia recoil default of the full simulation is marked "to be confirmed".
