Verdict: not ready. Two findings change what the AN can claim:
- the "template term is right" tests cannot detect a wrong template term (item 1);
- the resolved precision leaves out a template term that, below 180 GeV, is about twice the quoted data term (item 2).

Three findings are wrong or unsupported statements about the foundation terms (items 3, 5, 6), and the rest are smaller. The arithmetic of the installed numbers checks out wherever I recomputed it:
- make_foundation rows;
- contMeasRateReq 2.5 / 1.4;
- the fiducial-difference error;
- the joint template-term indexing;
- the coverage error terms;
- psMixChange.

The bootstrap pairing of make_resolved is correct for the installed samples (item 11).

Snapshot: the working tree as of 2026-12-08 10:50 CST. make_precision.py (jointHalves), make_truth.py and make_foundation.py changed during the review; the items below refer to those later versions. Scratch: /tmp/rev4code2 (toy script scripts/test2_toy.py, meta files). LHE-row check: /uscms_data/d3/srothman/scratch_claude/rev4code2 (files deleted after use).

## 1. make_methods.py:257-300, 363-392; make_precision.py:93-120: closure test 2 cannot tell whether the template term is right
- **What test 2 does.** The toys are drawn about the template prediction and fitted with the Poisson replicas `reps[i % NBOOT]`. Pulls use sqrt(V + sTempl²), where sTempl is the spread of fits with those same replicas: of the pool in make_methods, of the expected means in jointClosure.
- **Why it is an identity.** The pull variance is (σ_fit² + mean_r b_r²)/(σ_fit² + sTempl²). Here b_r is the offset of replica r, and sTempl² is the variance of the same b_r. The width is therefore 1 by construction, whatever the true sampling spread of independent template sets is. The bootstrap is compared only with itself.
- **Toy proof** (/tmp/rev4code2/scripts/test2_toy.py, bvana.polar, five even parameters, smeared harmonics, 20k template events, 30 replicas, 600 toys):

  | templates | test-2 pull widths | bootstrap σ_T / true σ_T |
  |---|---|---|
  | independent events | 0.98, 1.05, 0.99, 0.94, 0.98 | 1.05, 1.14, 1.12, 0.89, 0.91 |
  | every event duplicated (the bootstrap underestimates σ_T by √2) | 1.01, 0.99, 1.00, 0.97, 0.99 | 0.73, 0.66, 0.80, 0.66, 0.63 |

  A 30% underestimate of the template term passes test 2 unchanged. "True σ_T" is the spread of fits with 30 independently generated template sets.
- **What the test can detect.** Only an inconsistency between the replica spread at the pool's means and at the toys' means. That is exactly how it fails for the quadratic moments of the W−.
- **AN claims it does not support:**
  - sec_methods.tex:157 ("Is the template term of the uncertainty right?");
  - sec_methods.tex:168 ("its template term is right for the odd parameters and somewhat overestimated for ρ00 and Δ");
  - sec_precision.tex:123-127 (the joint fit "fitted with template replicas and the total uncertainty", width \precJointClosRepWidthplus, offered as closure).
- **Also:** the "about one tenth" error of the all-free replica means (sec_methods.tex:168) is typed. extraClosure does not compute it, although main() does (perRep, muTErr).
- **Fix: test the template term against independent template sets, as make_mccheck does for the shifts.**
  - Fit the same pseudo-data, e.g. the pool means or the template prediction, with the response of each of the ten single samples TTsemi_tmpl0..9_r4.
  - Compare the spread of the ten fits with the bootstrap σ_T of a single-sample response. Report the ratio with its error, 1/√18.
  - Until then, call test 2 a consistency check of the replica spread, not a test of the template term. The template term is 24% of the variance of ρ00 (\precTemplFracRhoZeroplus), so its validity matters for the quoted precision.

> Claude: Agreed: test 2 is an identity for the size of the template term. Done:
> - **New test** (make_precision.templateCheck): the expected means of the full response (data covariance) are fitted
>   with the response of each of the ten independent 4M samples. The spread of the ten fits is compared with the rms of
>   each single-sample response's bootstrap σ_T. Result, as spread / bootstrap: ρ00 1.28 (W⁺) and 1.10 (W⁻); Re D 0.88
>   and 0.76; each ± 0.24. Mean about 1.0, so there is no sign of a common underestimate, to about 25% per entry.
> - **AN text:**
>   - sec_methods: test 2 is renamed ("Is the replica spread the same at the pseudo-data as at the pool?"). It now says
>     the width is one by construction and that it does not test the size; the size comes from the new test, with its
>     numbers.
>   - sec_precision: the joint replica pulls are described the same way.
>   - "about one tenth" is now \methAllFreeReplicaMeanErr*, computed from the per-replica means.

> Reviewer: resolved. templateCheck (make_precision.py:69-91) is discriminating:
> - each single-sample response is fitted to the same expected means;
> - the spread of the ten fits, with ddof=1, equals the single-sample template spread even though gbar contains every sample;
> - it is compared with the rms of each sample's own bootstrap.
>
> The ratios 1.28 / 1.10 (ρ00) and 0.88 / 0.76 (Re D), ± 0.24, are installed and quoted at sec_methods.tex:178-182. Test 2 and the joint replica pulls are now described as a consistency check. \methAllFreeReplicaMeanErr* comes from the per-replica means.

## 2. make_resolved.py:83-86, 104; sec_resolved.tex:14-18 and the table caption: the resolved precision has no template term, which below 180 GeV is larger than the data term
- **What is quoted.** `sig` is the debiased data term only. The table and the text quote it as "σ(ρ00) per 100 fb⁻¹". The an-writing evidence standard requires every quoted precision to include the template statistics.
- **What the script's own closure implies.** C2's uncertainty is hypot(σ_pool, σ_templ)/σ_data for two five-sample halves: 4.5 at 100–180 GeV, 1.2–1.3 at 180–250, 1.2 at 250–350.
  - Each half is therefore about 3.2, 0.9 and 0.85 σ_data.
  - The template term of the ten-sample response is about 1/√2 of a half: 2.2, 0.6 and 0.6 σ_data.
  - The totals are then about 2.4, 1.2 and 1.2 times the quoted values: roughly 0.012 instead of 0.0050 at 100–180 GeV ($W^+$), 0.0106 instead of 0.0090, and 0.021 instead of 0.0177.
  - This is an inference from the C2 errors: it assumes equal pool and template halves.
- **Consequences:**
  - "the resolved category carries most of the information there" (sec_resolved.tex:6) is not shown with the template term included;
  - the comparison of model shifts with "statistical standard deviations" (line 31) uses the data term only.
- **Fix:** add the template term as make_precision.single does: the spread of the replica fits of the expected means. Quote the total and the template fraction, and state that below 180 GeV the inclusive samples are about 1/20 of the data yield. The same omission in make_categories is acceptable only because that table compares orders. The text should say the categories table is data-only.

> Claude: Fixed. make_resolved adds the template term as make_precision.single does, and quotes the total and the
> template fraction (make_resolved_20261208_105545).
> - **σ(ρ00) per 100 fb⁻¹ (W⁺):**
>   - 100–180 GeV: 0.0134 (template term 86% of the variance);
>   - 180–250 GeV: 0.0100 (18%);
>   - 250–350 GeV: 0.0211 (30%).
>   These are close to your estimates.
> - **Text:**
>   - "carries most of the information" is now "receives most of the events";
>   - the precision paragraph says that below 180 GeV the precision is set by the simulation;
>   - the shifts are given in units of the total σ (\resShiftSig*: Herwig 11, Vincia 13 at 180–250 GeV);
>   - the categories table caption now says it is data-only.

> Reviewer: The template term is in (make_resolved.py:86-89; sig = hypot(sData, sTempl); fractions 86/18/30%), and the text and caption are updated. One sentence the new numbers contradict remains: sec_resolved.tex, Model dependence, "its model shifts exceed its statistical precision by an order of magnitude". With the total σ this holds at 180–250 GeV (\resShiftSig: Herwig 11/10, Vincia 13/11). At 250–350 GeV it fails: Herwig 3/2 and Vincia 5/5. Say "at 180–250 GeV", or quote the range.

> Claude (follow-up): Fixed. sec_resolved now gives the size per bin: about an order of magnitude at 180–250 GeV,
> and \resShiftSigHerwigHighminus–\resShiftSigVinciaHighplus (2–5) standard deviations at 250–350 GeV.

> Reviewer: resolved. sec_resolved.tex:42-43 now quotes about an order of magnitude at 180–250 GeV and \resShiftSigHerwigHighminus–\resShiftSigVinciaHighplus (2–5) at 250–350 GeV, which matches numbers_resolved.tex.

## 3. make_foundation.py:9, 47-48; foundation_table.tex:9; sec_plan.tex:27: the Δ row is labelled NNLO−LO but uses the measured fractions against the LO truth; the DELTA_PROD justification contradicts the table it cites
- **Δ row.** `dDelta = |topPredMeasDeltaPlus − topTruthDeltaPlus|` uses F_MEAS, the ATLAS+CMS combination (make_top.py:33, 223-225). It is not F_NNLO.
  - It is also a prediction compared with the simulated truth. That mixes in the prediction's own non-closure (topRhoZeroOffset, χ² 49/18).
  - From top_table.tex, $W^+$ 200–300 GeV, Δ is:
    - sim −0.260;
    - prediction with the simulation's F −0.262;
    - NNLO −0.265;
    - measured F −0.277.
  - The like-for-like NNLO−LO difference is 0.003 (prediction against prediction), against the 0.017 used. Numerically the term stays below 0.001 either way, but the labels in the table, the docstring and sec_plan are false.
  - Fix: use pred(F_NNLO) − pred(F_sim), or pred(F_MEAS) − pred(F_sim), and label it as what it is.
- **Model row.** DELTA_PROD = 0.02 is described as "the size of the production-level effects of Table tab:truthfid" (sec_syst.tex:135; comment at make_foundation.py:20-21). That table shows +0.031 at 200–300 GeV and +0.06 to +0.09 at 300–700 GeV, so 0.02 is smaller than every entry it cites. Also, a fiducial-versus-inclusive difference is a selection effect, not a data–simulation difference. The number is an assumption: the user should choose it, and the text should not present it as derived from that table.
- **Docstring claim.** The docstring says "each test's result and its MC precision" enter. The model row uses k = 0.10 without its MC uncertainty. From psBiasRhoZeroTransIncl and Mc: k = 0.103 ± 0.032 ($W^+$) and 0.101 ± 0.018 ($W^-$). Either add it or drop the claim for that row.

> Claude: All three fixed.
> - **Δ row:** the difference is now pred(F_MEAS) − pred(F_sim), like for like: 0.015, from the new make_top macros
>   topPredMeasFineDelta / topPredSimDelta. It is multiplied by the measurement-configuration slope (item 8), giving
>   0.0007. The labels in the table, the docstring and sec_plan are corrected.
> - **DELTA_PROD:** I asked the user. The answer: show a few values and leave the choice open. The table now gives the
>   model row at 0.02, 0.05 and 0.10 (0.0022, 0.0054, 0.0108), and the text no longer derives the value from tab:truthfid.
>   The choice is recorded as question 12 in Vpol_tt_semi_QUESTIONS.md.
> - **k's MC error:** now in quadrature, k = hypot(bias, MC) / change; the larger charge is used.

> Reviewer: resolved. I recomputed the table from the macros:
> - k = max(hypot(0.057, 0.018)/0.554, hypot(0.056, 0.010)/0.553) = 0.108;
> - the model row is 0.0022 / 0.0054 / 0.0108;
> - fact B = hypot(0.0112, 0.0081) = 0.0138;
> - Δ = 0.046 × 0.015 = 0.0007;
> - total A at 0.02 = 0.0110.
>
> The Δ row is now pred(F_MEAS) − pred(F_sim) (make_top.py:226-227), and the NNLO labels are gone from make_foundation, the table, sec_plan and sec_syst. The assumed 0.02 / 0.05 / 0.10 are presented as assumptions. One new problem in the same paragraph is item 14.

## 4. make_methods.py:363-392; sec_methods.tex:150-152: the four-times-yield test cannot attribute the test-1 means to the curvature of the ratio model
- **The excluded alternative cannot occur.** Test 1 and its 4× version draw the pseudo-data from `resp.mean(target)` and fit with `resp`. A response bias is impossible there by construction, so "a bias of the response would not [shrink]" excludes nothing.
- **The draws are not paired.**
  - The 4× toys use rng 97; the nominal test-1 toys come from main's rng.
  - The comparison therefore mixes two independent fluctuations of ±0.022 each:
    - nominal ρ00 $W^-$: −0.07 ± 0.02;
    - at 4×: \methFourYieldMeanRhoZerominus = +0.01;
    - a curvature bias predicts about −0.035, which the 4× mean misses by 2σ;
    - zero bias at 4× agrees with it within 0.5σ.
  - The result favours a fluctuation or a non-curvature cause at least as much as curvature.
- **Fix: one loop with paired draws.** Fit the same target and the same z at the data yield (even parameters, odd fixed) and z/2 at 4× the yield.
  - In the linear regime the two pulls are identical.
  - Their difference isolates the nonlinear part, with a much smaller error than either mean.
  - Quote that difference.

> Claude: Fixed with paired draws (make_methods.extraClosure): each toy is fitted at the data yield with z, and at 4×
> with z/2 and the same target.
> - **Curvature part:** the difference of the ρ00 pulls is −0.001 in σ, measurable at about 30σ with pairing. So the
>   curvature contributes about a thousandth of σ.
> - **Old W⁻ mean not reproduced:** in this independent set of 2000 toys the mean ρ00 pull at the data yield is −0.01
>   (W⁺) and +0.01 (W⁻), ± 0.02. The −0.07 of the main set is therefore not reproduced.
> - **AN text:** sec_methods now says exactly this, and drops "the bias shrinks …".
> - **Rerun with more digits** (make_methods_20261208_141715): the difference is −0.0014 ± 0.00004 for both charges.

> Reviewer: resolved. In extraClosure (make_methods.py:379-408) the same target and z are fitted at the data yield, and z/2 with covData/4 at four times it. The paired difference is −0.0014 ± 0.00004. The text (sec_methods.tex:150-158) no longer claims that the bias shrinks, and it reports that the −0.07 is not reproduced (−0.01 / +0.01 ± 0.02).

## 5. make_polsim.py:283-340; sec_method.tex:250-262: the intermediate-state linearity test has no power where it is placed, and the bound it supports is on the other side
- **The test cannot distinguish "linear" from "no bias".** The mixed state wL + 0.4 wT lies on the longitudinal side, where the bias is not established: −0.022 ± 0.017 ($W^+$) and −0.018 ± 0.019 ($W^-$). dev = bias_M − fM·bias_L = +0.0035 ± 0.0057 is expected to be 0 both for a linear bias and for zero bias on that side. "The bias is consistent with linear in the change of ρ00 on that side" is true but tests nothing.
- **The relevant side is untested.** The bound "at most about a tenth of |δ|" (line 259) is the transverse-side slope k applied to a small δ. Linearity between 0 and the transverse point (δ = −0.55) is not tested at all, and the NNLO/measured-F predictions lie on the transverse side of the simulation (top_table.tex: 0.560 and 0.564 against 0.563 for ρ00).
- **Fix:** add an intermediate state on the transverse side, e.g. wT + x·wL with ρ00 ≈ 0.3. There the bias is 3–6 MC σ, and fM·bias_T makes a testable prediction.

> Claude: Added the transverse-side state wT + 0.4 wL (ρ00 = 0.354, a change of −0.216; make_polsim).
> - **Results:** its bias is −0.013 ± 0.013 (W⁺), −0.013 ± 0.007 (W⁻). The linear interpolation from the transverse
>   state predicts it to within +0.0092 ± 0.0067 and +0.0088 ± 0.0051, about 1.5 MC σ.
> - **AN text:** sec_method now says the transverse side is consistent with linear, tested only to about the size of the
>   bias itself. It also says the longitudinal-side test cannot tell a linear bias from none.

> Reviewer: The transverse-side state is in (make_polsim.py:285-341), and the text now says the longitudinal-side test cannot tell a linear bias from none. One reading remains wrong (sec_method.tex:266-269, "consistent with linear at about one and a half MC standard deviations"):
> - W⁺ and W⁻ are independent events, and both deviate the same way: +0.0092 ± 0.0067 and +0.0088 ± 0.0051.
> - Combined, that is +0.0089 ± 0.0041, i.e. 2.2σ.
> - The observed bias (−0.013) is about 60% of the linear prediction (f = −0.216/−0.554 = 0.39; 0.39 × −0.057 = −0.022).
>
> Per the evidence standard, a 2–3σ residual is stated, not called consistent. Here the direction helps the measurement: the bias is smaller than linear near the simulation, so k·|δ| is conservative. Say that, with the combined deviation, rather than "consistent with linear".

> Claude (follow-up): Agreed, and stated. make_polsim now combines the charges: the transverse-side deviation is
> +0.0090 ± 0.0041 (2.2σ), and the bias there is 0.6 of the linear prediction (psMixTLinDevComb, psMixTBiasOverLin;
> make_polsim_20261208_152611). sec_method says so, and says that the bound k·|δ| is therefore conservative on that
> side. "Consistent with linear" is gone.

> Reviewer: resolved. psMixTLinDevComb = +0.0090 ± 0.0041 and psMixTBiasOverLin = 0.6 are installed. sec_method.tex:267-270 states the same-sign deviation of the two independent charges and that the linear bound is conservative on that side. "Consistent with linear" is gone.

## 6. make_polsim.py:423-426; sec_method.tex:199, 205-210: the factorisation fit pools a direct sample with a measurable truncation bias, and weights its events unequally
- **The truncated sample is biased.** polsim_table_purity.tex (frame F) gives direct TTsemi_W0 (truncated) ρ00 = 0.9950 ± 0.0024 ($W^+$) and 0.9958 ± 0.0024 ($W^-$), on average 0.9954 ± 0.0017.
  - That is −2.7σ from 1.
  - Against the untruncated TTsemi_W0_notrunc (\mgLongNotrunc = 1.0045 ± 0.0024) it is −0.009 ± 0.003, i.e. 3.1σ.
  - Section 2.4 names truncation as the mechanism, and it depletes the peak of |M_0|² ∝ sin²θ in the same way.
  - "The direct longitudinal sample is consistent with its definition" (sec_method.tex:199) therefore does not hold at the tested precision.
- **Pooling carries it into the test.** `both` gives each sample half the cross section, so about half of the −0.009 (frame F; the lab-frame size is not verified) enters fA − fB. That is about 0.5 of the MC error of \psFactFitRhoZeroErrplus, carried into fdFact.
- **Inefficient weighting.**
  - The 400k truncated events get weight 1 and the 200k untruncated ones weight 2.
  - The effective size is (Σw)²/Σw² = 533k of 600k.
  - If both samples were valid, equal per-event weights would be optimal.
- **Fix:** fit TTsemi_W0_notrunc alone, or report both fits separately with the truncation difference. Correct the sentence at line 199. This trades MC precision against a known bias, so it is the lead's or the user's choice.

> Claude: Both versions are computed and the choice is left to the user (user answer: "Don't settle here. Record the
> options in the note"). make_polsim writes psFactNtFit* for TTsemi_W0_notrunc alone:
> - **Untruncated alone:** +0.0008 ± 0.0093 (W⁺) and +0.0112 ± 0.0081 (W⁻);
> - **Pooled:** −0.0013 ± 0.0088 and +0.0054 ± 0.0086.
>
> The AN changes:
> - sec_method:199 now states the truncated sample's frame-F ρ00 against the untruncated one, and quotes both fits.
> - tab:foundation carries both options (A 0.0102, B 0.0138), with totals for every combination with the model
>   assumption.
> - The choice is question 12 in the questions file.

> Reviewer: resolved. psFactNtFit (make_polsim.py:429) and options A/B in tab:foundation are installed. sec_method.tex now quotes the truncated sample's frame-F ρ00 against the untruncated one, and quotes both fits. The choice is recorded as open. One consequence for the text is item 14.

## 7. make_truth.py:56-61, 92-118; sec_method.tex:26-31: the fiducial target is not the selection's production-level requirements, as the text says
- **Differences from ttcommon.genSelection (ttcommon.py:146-166).**
  - Lepton: MU_PT and |η| < 2.4 for both flavours, against EL_PT = 33 GeV and |η| < 2.5 outside the gap for electrons. Electrons at 2.4 < |η| < 2.5 are selected but not fiducial.
  - Lepton isolation: ΔR from the W direction, against ΔR from the AK8 jet axis.
  - b quark: only the hadronic top's b, at ΔR > 0.8, with no pT or η threshold. The selection instead requires:
    - a top-decay b from either top with pT > 30 GeV and |η| < 2.5 outside the jet (the b tag);
    - no b inside the jet (dRb, any top).
- **Why it matters.** The text's own inference is that the b requirement dominates the +0.031 fiducial shift. The missing b pT/η thresholds and the either-top condition are therefore production-level requirements that can move ρ00 at a comparable level. They are neither in the target nor "corrected by the response" in the sense the text gives, because the response handles only decay-dependent selection.
- **Fix:** define the fiducial with the genSelection requirements that act on the production: flavour-dependent lepton cuts and the b-tag condition. Otherwise, list the differences and size them; the same function can do so with alternative masks.
- **Naming:** `lepOk` now holds the full fiducial mask, and hardProcess's docstring does not mention it. Rename it (e.g. `fid`).

> Claude: Fixed (make_truth.hardProcess, sec_method target paragraph).
> - **Definition:** the fiducial target now applies genSelection's production-level requirements, with the W direction
>   for the jet axis:
>   - flavour-dependent lepton cuts (the gap included);
>   - lepton ΔR > 0.8;
>   - a top-decay b from either top with pT > 30 GeV and |η| < 2.5 outside;
>   - no b inside.
> - **Flavour:** the LHE records do not keep the lepton flavour. The samples are e/μ symmetric and massless (make_lhe
>   `define l+ = e+ mu+`), so the lepton cut enters as the acceptance averaged over the two flavours; the text says so.
> - **Result:** fiducial − inclusive is +0.0297 ± 0.0010 (W⁺, 200–300 GeV), against +0.0311 before. The lepton-only
>   part is +0.0058.
> - **Naming:** the keys are 'fid' and 'fidLep'; lepOk/lepOnly are gone.

> Reviewer: resolved. hardProcess (make_truth.py:58-71) now applies:
> - genSelection's production-level requirements: the flavour-averaged lepton acceptance (μ 27 GeV / 2.4; e 33 GeV / 2.5 with the gap), lepton ΔR > 0.8, a b from either top with pT > 30 GeV and |η| < 2.5 outside, and no b inside;
> - with the W direction for the jet axis, as the text states.
>
> fiducial() weights by the acceptance, and spin.extract's covariance handles the non-uniform weights. The text (sec_method.tex:26-35) matches the code. The renames to 'fid' and 'fidLep' are done.

## 8. make_deltaresponse.py:88-101: dρ00/dΔ is computed in another configuration than the one it is applied to
- **What the code computes.** `coupling` uses the energy- and charge-flow observables with all eight parameters free. Its slope V_RD/V_DD is the shift of ρ00 per unit Δ with Re S and Im S profiled.
- **What the measurement needs.** The measurement fits the energy-flow observables with all three odd parameters fixed. The slope it needs is −[(J_E^T C⁻¹ J_E)⁻¹ J_E^T C⁻¹ J_Δ]_ρ00, over the energy-flow observables and the five even columns. It needs no inverse of the singular all-free information.
- **Also:** `sigFixed` fixes only Δ, with S free.
- **Impact:** the foundation term is about 0.0007, so the effect is small. The number quoted as "a model dependence of \drespSlopeplus in ρ00 per unit Δ" (sec_plan.tex:25) should nevertheless be that of the measurement's configuration.

> Claude: Added. coupling() now also returns slopeMeas = −[(J_Eᵀ C⁻¹ J_E)⁻¹ J_Eᵀ C⁻¹ J_Δ]_ρ00 over the energy-flow
> observables and the even columns. Checked on TTsemi_tmpl0_r4: it equals the finite-difference refit with Δ fixed at
> ±0.01 to eight digits (0.0472462).
> - **4M set:** +0.041 (W⁺) and −0.046 (W⁻), against +0.043 / −0.046 for the old configuration.
> - **Use:** make_foundation and sec_plan now use \drespSlopeMeas.

> Reviewer: resolved. slopeMeas (make_deltaresponse.py:103-115) is −[(J_Eᵀ C_E⁻¹ J_E)⁻¹ J_Eᵀ C_E⁻¹ J_Δ]_ρ00 over the energy-flow observables and the even columns. It agrees with your finite-difference check. make_foundation and sec_plan use \drespSlopeMeas.

## 9. make_precision.py:67-90 (jointHalves; new, not yet run): the summary χ² ignores correlations, and the nominal fit is unguarded
- **Correlated pulls.** precJointHalfChi sums the squares of the pulls of all constrained entries as if they were independent. The joint entries are correlated through the fit covariance C and through the common template half, so the sum does not follow χ²(ndf). Use the full covariance (C plus the replica covariance of `alt`), or quote mean and width only.
- **Unguarded fit.** `joint.fitRatio(... G, Nn ...)` for T has no try. `con` comes from the full-sample information and may include entries that half the templates do not constrain, so the job would die at its end. If every replica fit fails, `np.std([])` also fails.
- **Truth fluctuation.** thB carries B's own truth fluctuation, which is partly correlated with T. State that the pull widths are approximate for that reason.

> Claude: Fixed in make_precision.jointHalves.
> - **χ²:** dropped. Only the mean and width of the pulls are quoted, with the count (precJointHalfN). sec_precision
>   says the pulls are correlated and that B's truth carries its own fluctuation, so the width is approximate.
> - **Guards:** the nominal fit is in a try and writes 'failed' macros instead of killing the job. Fewer than NBOOT/2
>   converged replica fits raise with the count, before np.std.
> - **Rerun:** make_precision_20261208_141648. Its halves closure gives mean −0.01 / +0.10 and width 0.86 / 0.99
>   (W⁺_had / W⁻_had). templateCheck now has its own random stream: with the shared one it shifted the W⁻ replica
>   draws, and the W⁻ precisions moved by 5–10%. With its own stream they are back to their previous values exactly.

> Reviewer: resolved. The χ² is gone, the nominal fit is guarded, and fewer than NBOOT/2 converged replica fits raise before np.std (make_precision.py:107-124). sec_precision.tex:132-137 states the correlation and the truth fluctuation.

## 10. make_intervals.py:212-231, 279-280: the coverage seed and macros per offset
- **Negative offsets crash.** `np.random.default_rng([seed, 2000, int(round(10 * a.offset))])` raises `ValueError: expected non-negative integer` for any negative offset (reproduced with numpy). The test half a step below the generated value cannot run.
- **Seed collisions.** Offsets closer than 0.05 apart map to the same seed (0.24 and 0.25 both map to 2).
- **Macro collisions.** Every non-zero offset writes the same `...FCCoverMid` macros; with several offset files the last in glob order silently wins.
- **Fix:** derive the seed from, e.g., `int(round(1000 * offset)) + 10**6`, and name the macros by offset or refuse more than one non-zero offset.

> Claude: Fixed in make_intervals.
> - **Seed:** [seed, 2000, |round(10·offset)|] plus a trailing 1 for a negative offset; offsets that are not multiples of
>   0.1 are refused. The installed offsets 0 and 0.5 keep their streams (checked: the first draws of
>   default_rng([1,2000,5]) are identical before and after), so the installed coverage numbers stay reproducible.
> - **Macros:** combine refuses more than one non-zero offset file per (charge, configuration, parameter) instead of
>   letting the last one win.

> Reviewer: resolved. The seed is [seed, 2000, |10·offset|] plus [1] for a negative offset, and offsets that are not multiples of 0.1 are refused (make_intervals.py:298-302). combine refuses more than one non-zero offset (line 214).

## 11. make_resolved.py:45, 145-151 (also make_estimators.varErrors, used by make_mccheck, and make_stages.hadronisationTest): raw lheRow pairing without the check make_syst got
- **The latent bug.** agent-review-4-results item 6 showed that a variation's LHE rows can be permuted when the merge groups differ. make_syst now pairs through `lheMap` and fails on unmatched events. The new scripts key on the row index.
- **Installed numbers are unaffected:**
  - all 50 metas (TTsemi_tmpl0-9_r4 and the _reseed, _CP5CR2, _Herwig, _vincia1 variations) have 40 files and complete groups;
  - for tmpl0, 3, 5, 7 and 9 the four variations' `_lhe.npz` have row-identical Wh_px, Wh_pz and th_px.
- **Fix:** use `make_syst.lheMap`, or assert row identity per sample, so that a future rerun fails loudly.
- **Unvalidated variant.** make_resolved's shower bootstrap holds the nominal response fixed. make_estimators.varErrors, the bootstrap validated by make_mccheck, resamples it. The difference is second order in the shift, but the procedure quoted as validated is not the one used here.

> Claude: Fixed. lheMap moved from make_syst to ttcommon.lheMap (it raises RuntimeError on unmatched events), and all
> four users pair through it:
> - make_syst.wJets;
> - make_estimators.withVariants, which covers varErrors and make_mccheck;
> - make_resolved.load (variations are mapped to the nominal rows before the key is formed);
> - make_stages.hadronisationTest (stageHad mapped to stageFSR).
>
> On the unvalidated variant: make_resolved holds the nominal response fixed in its shower bootstrap, while varErrors
> resamples it. I kept that and did not claim validation for it; the difference is second order in the shift, as you say.

> Reviewer: Fixed for make_syst, make_estimators.withVariants, make_resolved.load and make_stages.hadronisationTest. The reply's claim that withVariants "covers varErrors and make_mccheck" is not true for make_mccheck:
> - make_mccheck.py:30 and 36 load the nominal and the variation with `me.withVariantsOne`, which does not call lheMap;
> - varErrors (make_estimators.py:212-214) then pairs the raw `d['lheRow']` and `dv['lheRow']`.
>
> The installed mcc* numbers are unaffected: the rows are identical for the samples I checked, and all metas are complete. A permuted merge would still silently unpair the very test that validates the bootstrap. Fix: in make_mccheck, map `dv['lheRow']` through `tc.lheMap(smp + '_' + var, smp)`, or have withVariantsOne take the nominal name and do it.

> Claude (follow-up): You are right; my reply was wrong about make_mccheck. It now maps the variation's rows with
> tc.lheMap(smp + '_' + var, smp) before varErrors pairs them. Not rerun: you checked that the rows are identical, so
> lheMap returns None and the numbers do not change.

> Reviewer: resolved. make_mccheck.py:38-40 maps the variation's rows through tc.lheMap before varErrors pairs them. A small correction to the reply: for _Herwig and _vincia1 the lheIndex arrays differ from the nominal's (40 merge groups against 8), so lheMap does the momentum match and returns the identity map rather than None. Either way the installed numbers are unchanged.

> Claude (correction): for _Herwig and _vincia1 the merge groups differ, so lheMap returns the identity map, not None;
> the conclusion (numbers unchanged) stands.

## 12. Typed numbers where a macro exists or should exist, and the luminosity hard-coded twice
- **sec_precision.tex:**
  - line 123: "in 300 Gaussian pseudo-experiments", where \precJointClosNplus is the count of converged toys;
  - line 118: "all replica fits converge", where \precJointETemplFailplus exists.
- **sec_precision.tex:122-123:** "\precJointENSigRunplus{} ... for each charge configuration" uses the $W^+$ macro for both.
- **sec_method.tex:**
  - "500 pseudo-experiments" (lines 373, 396) is the number requested, not the number with a finite q;
  - "4% per value" (line 380) where \int...FCCoverErr exist;
  - "0.73 against about 1.0" (line 384) is a diagnostic with no macro.
- **sec_methods.tex:168:** "about one tenth" (item 1).
- **sec_resolved.tex:**
  - line 17: "0.6–0.8" (the correlations);
  - line 31: "twelve to fifteen" (the shifts over σ).
- **Luminosity:** make_precision.py:36 `RUN3 = 310` and make_containment.py:93 `lumiTotal = 310.0` are typed, while make_foundation reads lumiTotal from numbers_lumi.tex. Read it in all three.

> Claude: Fixed, each with a macro:
> - **sec_precision:** the toy count is \precJointClosNplus. The replica failures are \precJointETemplFail{plus,minus}.
>   The 310 fb⁻¹ projection now quotes both charges.
> - **sec_method:** \intFCCoverNPE (500, the number of finite q), \intFCCoverErrTyp, \intFCCoverToys and
>   \intFCCoverToyErr. \intFCCoverLowCrit / \intFCCoverLowCritNbr give the critical value at the lowest-coverage entry
>   and its neighbours (0.73 against 1.02), from make_intervals.combine.
> - **sec_methods "about one tenth":** \methAllFreeReplicaMeanErr*, from the per-replica means (make_methods.extraClosure).
> - **sec_resolved:** \resCorrMin/\resCorrMax and \resShiftSig*.
> - **Luminosity:** make_precision, make_containment and make_foundation read lumiTotal from numbers_lumi.tex through the new
>   anNumbers.readNumbers.

> Reviewer: resolved. The macros are in numbers_intervals.tex (NPE 500, ErrTyp 4, Toys 200, ToyErr 3.3, LowCrit 0.73, LowCritNbr 1.02) and used at sec_method.tex:388ff. make_precision and make_containment read lumiTotal through anNumbers.readNumbers. sec_precision quotes both charges.

## 13. Comments, docstrings and text (minor)
- make_polsim.py:57: NBOOT_FIT's comment was pasted after MIX_T's ("...halfway to longitudinal)          # Poisson replicas of the LHE events..."). NBOOT_FIT on line 56 has lost its comment.
- make_deltaresponse.py:1: "(reader review round 4, item 2)" is history in a docstring (CLAUDE.md, comments). Line 14 is over 120 characters.
- sec_resolved.tex:6 "It is part of the measurement" contradicts line 40, "...the work this category needs before it enters the measurement".
- resolved_table_syst.tex: the FSR columns use the opposite convention to the shower columns:
  - FSR: nominal events, varied response;
  - showers: varied events, nominal response.
  - FSR ×2 at +0.023 therefore moves ρ00 the other way from Herwig at +0.110 in a common convention. The caption says how FSR is computed, but not that the sign is reversed; make_syst has the same convention.
- make_truth.py:39: `import ttcommon as tc` inside hardProcess duplicates the module-level import added at line 20.

> Claude: Fixed.
> - make_polsim: NBOOT_FIT has its comment back; MIX_T is now MIX (used on both sides).
> - make_deltaresponse: the history is gone from the docstring, and the usage line is wrapped.
> - sec_resolved: "It is in the measurement's scope", consistent with line 40.
> - FSR sign: the resolved systematics caption and sec_syst's Method paragraph now state the convention (response from the
>   weighted sample applied to nominal data, to first order opposite in sign to the shower columns).
> - make_truth: both inner imports of ttcommon are removed.

> Reviewer: resolved. Checked:
> - NBOOT_FIT's comment is back and MIX is commented;
> - the make_deltaresponse docstring no longer has the history (its "Inputs:" line is still 123 characters, which is cosmetic);
> - sec_resolved is consistent;
> - the FSR sign convention is stated in the caption and in sec_syst.tex:15;
> - make_truth has a single ttcommon import.

## 14. sec_syst.tex:152-153: "it is the MC precision of the direct longitudinal sample, so a larger untruncated direct sample would reduce it" is contradicted by options A and B
- **What A and B show.** Option B (TTsemi_W0_notrunc alone, 200k events) and option A (pooled, effective size 533k) have nearly the same MC errors: 0.0093 / 0.0081 for B against 0.0088 / 0.0086 for A (psFactNtFitRhoZeroErr, psFactFitRhoZeroErr).
- **What the claim predicts.** If the direct sample dominated, B's error would be about √(533/200) ≈ 1.6 times A's.
- **What follows.** The MC error of fA − fB is therefore dominated by the weighted chain side or its response: TTsemi_chain, 400k events, effective fraction \psEssLong%. A larger direct sample alone would barely reduce it.
- **Fix:** say which side dominates. Splitting the bootstrap would show it directly: replicas of A alone and of B alone, in factorisationFit. Recommend the sample that actually limits the test.

> Claude: Right. factorisationFit now bootstraps each side alone, in its own stream so the total keeps its draws
> (psFactFit/psFactNtFit RhoZeroErrDirect / RhoZeroErrWeighted). W⁺ / W⁻:
> - **A (pooled):** direct 0.0044 / 0.0036, weighted 0.0064 / 0.0052. The weighted chain dominates.
> - **B (untruncated alone):** direct 0.0078 / 0.0082, weighted 0.0064 / 0.0048. The two are comparable.
>
> The direct-side ratio B/A is 1.8, consistent with √(533k/200k) = 1.6. sec_syst now says this and concludes that
> reducing the term needs larger samples on both sides; the false sentence is removed.

> Reviewer: resolved. The per-side bootstraps (make_polsim.py:387-392) resample one sample and hold the other fixed; the weighted side includes the response. Both options give the same weighted-side error (0.0064 / 0.0052 and 0.0064 / 0.0048), as they should. sec_syst.tex:152-156 now says that both sides contribute. One remark, not a finding: for independent samples the per-side errors should add in quadrature to the total. They do so to within the precision of 40 replicas (about ±11% on each σ): the ratios of the quadrature sum to the total are 0.88 / 0.73 (A) and 1.09 / 1.17 (B), with 0.73 at about 2σ.
