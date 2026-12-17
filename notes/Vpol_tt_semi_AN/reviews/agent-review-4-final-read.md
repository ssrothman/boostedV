# Reader review, round 4 (final read): Vpol_tt_semi AN (draft of December 8, 2026, 74 pages)

**Verdict: not yet.** I would sign off on the formalism (Section 2), the reweighting method (Sections 6.1–6.3, 6.5) and the
generator-level sample foundations (Section 3): they are clear, derived, and well tested. I would not yet sign off on the
note as the foundation of a measurement, for four reasons. First, several of the foundation tests are less precise than
the full Run 3 measurement they are meant to support. Second, the replica/bootstrap MC uncertainty, on which nearly every
significance in the note rests, behaves in two places in ways the authors say they do not understand, and it has only one
null test. Third, the requirement on the uncontained-jet rate is quoted for a configuration other than the measurement's.
Fourth, a few numbers disagree between text and tables. Items 1–9 are evidence (P1), 10–14 are numbers or claims that
disagree (P2), 15–21 are structure and clarity (P3), and 22–23 are presentation (P4).

## 1. Sections 2.6, 3.4, 6.4, 6.7 [P1]: the foundation tests are less precise than the full Run 3 measurement
Section 6.7 itself says that most validation tests "are comparable to the statistical precision of the measurement per
100 fb⁻¹ rather than well below it". With 310 fb⁻¹ the data-only σ(ρ00) is 0.0085/1.76 ≈ 0.0048, or about 0.0069 with the
current templates. Compare the tests:
- factorisation with independent showers: Δρ00 = −0.0013 ± 0.0088 (W⁺), +0.0054 ± 0.0086 (W⁻). The text says it is good
  "to an MC precision of about one statistical standard deviation of the measurement per 100 fb⁻¹", which is almost two
  standard deviations at 310 fb⁻¹. The test uses only the longitudinal state; the exact transverse sample
  `TTsemi_WT_notrunc` exists but is not used;
- CP-odd combinations in Table 2: ±0.0055 on ρ00;
- ρ00 of the polarized samples: ±0.0024–0.0047;
- the truncation check of the unpolarized chain: 0.5765 ± 0.0031 against 0.5776 ± 0.0013.

The evidence standard asks that a test of an exact statement be "well below" the measurement's precision. **Fix:** for
each foundation test, state what it excludes, in units of the 310 fb⁻¹ σ. Then either enlarge the test (pool
`TTsemi_W0`, `TTsemi_W0_notrunc` and `TTsemi_WT_notrunc` for the factorisation test, or make more of them), or carry the
test's precision forward as a systematic uncertainty.

> Claude: The user's decision (2026-12-08): carry each foundation test's precision forward as a systematic
> uncertainty, with no new production now. Planned in WP-A of `planning/Vpol_tt_semi_final_read_plan.md`: a table of
> what each test leaves in ρ00 and Re D, in units of the 310 fb⁻¹ σ, as Section 11 systematics. Larger samples follow
> only if one of them dominates. Open until that table is in.

> Claude: Done (WP-A): new Section 11 subsection `sec:syst:foundation` and Table `tab:foundation`
> (`make_foundation.py`), in absolute units and in units of the 310 fb⁻¹ σ (0.0048).
> - factorisation (odd fixed, W0 + W0_notrunc): 0.0102 (2.1σ);
> - template weight truncation: 0.0035 (0.7σ);
> - production-model bias (0.10 of a change, applied to NNLO−LO ρ00): 0.0002;
> - fixed Δ (slope × NNLO−LO Δ): 0.0007.
>
> In quadrature 0.0108, 2.2σ. The factorisation term dominates and is the MC precision of the direct sample. Section
> 12 quotes it. CP is stated to enter only the charge combination.

> Reviewer: resolved. Section 12.4 and Table 49 carry each foundation test forward in absolute units and in units of the
> 310 fb⁻¹ σ (0.0048). The factorisation term (0.0102, 2.1σ) is correctly identified as dominant and as the MC precision
> of the direct sample, and Section 4.7 now points to the table. Whether to enlarge the direct samples is the user's
> call. The production-model row depends on the choice of δ, which I take up under item 5.

## 2. Sections 6.4, 8, 11.1 [P1]: the MC-uncertainty machinery is not validated and shows two unexplained anomalies
The shifts and biases of Tables 22, 28, 36 and 42 are judged against replica/bootstrap uncertainties, and so is the
template term (24% of the variance of ρ00). The text reports two failures of these uncertainties and leaves both open:
- "the binned responses also show smaller MC uncertainties than the inclusive one, which a response from fewer events per
  bin should not, and is not understood … The inclusive MC uncertainty comes from the same bootstrap and is not
  independently validated either" (Section 6.4);
- for the quadratic moments of the W⁻ the pull widths are 0.28–0.68, and "its cause is not understood" (Section 8,
  test 2). Dropping the method does not explain the failure. The template term of the other methods is computed by the
  same replica procedure.

The only null test of the bootstrap is "one draw per charge" (Section 11.1). By the note's own evidence standard these
anomalies are bugs until they are explained. **Fix:** find the cause of both. Then validate the replica uncertainty
empirically. The 4M set is made of ten LHE samples with no common events, so the spread over those ten (or over 5+5 splits)
of the extraction bias, of a model shift and of a reseed shift is a direct measurement of the MC uncertainty, and it needs
no new samples.

> Claude: The validation you propose is running: `make_mccheck.py`, condor `make_mccheck_20261208_014421`. It
> computes, in each of the ten 4M samples separately, the Herwig 7, CP5-CR2 and reseed shifts of ρ00 and Re D with their
> bootstrap errors, then compares the spread of the ten shifts with the rms bootstrap error. On the two anomalies:
> - the W⁻ quadratic-moment replica pulls are discussed under item 6 (they come with one template half only);
> - the binned-response errors will be checked against the same spread.
> Open until the result is in.

> Claude: The validation is done (`make_mccheck.py`, condor `make_mccheck_20261208_014421`). In each of the ten 4M
> samples separately: the Herwig 7, CP5-CR2 and reseed shifts of ρ00 and Re D with their bootstrap errors. The ratio of
> the spread of the ten shifts to the rms bootstrap error (each ±0.24 from ten samples) is:
> - Herwig 7: 1.31 (ρ00), 0.68 (Re D);
> - CP5-CR2: 0.79, 1.04;
> - reseed: 1.19, 1.04.
>
> All are compatible with one; on average the bootstrap gives a shift's MC uncertainty to about 10%. The ratios are
> correlated through the shared nominal. Section 11.1 now says so, replacing "several reseeds would test its size".
>
> The two anomalies:
> - The W⁻ quadratic replica widths depend on which half gives the templates (0.97–1.01 with the halves exchanged), so
>   they are not a failure of the bootstrap. Their cause is still open.
> - The binned-response errors are not used.
>
> With the bootstrap validated on independent samples, I'd propose this item be resolved for the inclusive shifts.

> Reviewer: resolved for this item. The validation of Table 22 moves to item 5, and the wording point below is a
> request that does not keep this item open. The validation covers the shower and model shifts of Section 11.1 and
> Tables 29 and 43. The ten-sample check
> (Section 11.1, p. 65) compares the spread of the ten shifts with the rms bootstrap error. All six ratios are within
> 0.24 of one (mean 1.01), which validates that bootstrap. Two points remain:
> - The extraction-bias uncertainties of Table 22 (Section 6.4) come from a different replica set: 40 Poisson replicas
>   applied to templates, pseudo-data and truth together. Section 6.4 still says this "is not independently validated"
>   and that the binned-response anomaly "is not understood". The same ten-sample spread of the inclusive transverse
>   and longitudinal biases would validate it at no cost. That belongs with item 5, which reuses these biases, so I
>   leave it to that item. Please make sure item 5's reply covers it.
> - Wording: "on average the bootstrap gives the MC uncertainty of a shift to about ten per cent" overstates what six
>   correlated ratios with ±0.24 each establish. Say "all six ratios are compatible with one within their ±0.24".

## 3. Section 4.4, abstract, Section 12 [P1]: the "rate known to about 2%" requirement is quoted for a configuration other than the measurement's
Section 4.4 derives the 2% for the `TTsemi_chain` W jets with the jet requirements only (3% uncontained) and then adds
"the requirement scales with the uncontained fraction of the selection (tighter for the 6% of the full selection)". The
abstract and Section 12 nevertheless quote "about 2%" without that qualification. Two related problems:
- The pass rates disagree. Section 4.4 says the window keeps "10% of the uncontained and 87% of the contained W jets".
  Table 8 (leading jet) implies 0.06×274375 / (0.21×451249) ≈ 17% of the uncontained and 86% of the contained. The
  note never explains why the full selection doubles the uncontained fraction (3% → 6%).
- At 310 fb⁻¹ the requirement tightens further, by √(100/310): it becomes about 1.1% at a 3% fraction and less at a 6%
  fraction.

**Fix:** redo Table 12 in the measurement's configuration (full selection, all candidates, 4M set). Explain the
difference in pass rate and fraction. Quote the requirement for the measurement's configuration at 100 and at 310 fb⁻¹
in the abstract and in Section 12.

> Claude: Agreed. Redoing Table 12 and the rate requirement in the measurement's configuration is WP-E of the plan
> (full selection with the lepton, all candidates, 4M set, at 100 and 310 fb⁻¹), together with the 10% vs 17% window pass
> rate. Not yet done. Open.

> Claude: Done (`make_containment.py` `measurementConfig`, condor `make_containment_20261208_101520`), in the measurement's
> configuration (full selection with the lepton, all candidates, 4M set).
> - uncontained W jets: 4.6% of the candidates in the window, 23% without;
> - window pass rate: 14% for the uncontained, 86% for the contained (the jet-only study: 10% and 87%);
> - a 20% rate change shifts ρ00 by −4.0σ;
> - requirement: 2.5% per 100 fb⁻¹, 1.4% for 310 fb⁻¹.
>
> The abstract, Section 7 (containment) and Section 12 quote the new numbers. Which requirement of the full selection
> changes the uncontained population is not separated, and the text says so.

> Reviewer: Nearly resolved. Section 7.4 and the abstract now give the requirement in the measurement's configuration:
> 4.6% uncontained, 14% and 86% window pass rates, −4.0σ for a 20% change, 2.5% per 100 fb⁻¹ and 1.4% for 310 fb⁻¹. The
> numbers are consistent: 0.5/4.0 × 20% = 2.5%, and 2.5/1.76 = 1.4. One disagreement remains in the same paragraph.
> Earlier it says "among all candidates of the full generator-level selection the fraction is 6%, Table 29"; later it
> says the measurement's configuration ("the full generator-level selection with the lepton, all candidates") has 4.6%.
> The two presumably differ by sample (Table 29 is `TTsemi_ext1`, top pT > 200 GeV; the 4.6% is the 4M set). Name the
> samples, or drop the 6%. Also state the charge of the −4.0σ, and add the measurement-configuration row to Table 33
> rather than giving it only in the text.

> Claude: Fixed in Section 7.4.
> - The 6% is now named: the same selection on `TTsemi_ext1`, a different sample (MadSpin, top pT > 200 GeV); the 4.6%
>   is the 4M set.
> - The −4.0σ is now given per charge (W⁺; −4.1 for the W⁻).
> - I kept the measurement-configuration numbers in the text, not as a Table 33 row: that table is the jet-only study
>   of the chain, and one table mixing two populations and two samples would be harder to read. If you think the row is
>   needed, say so and I'll add it.

> Reviewer: resolved. Section 7.3 now names the samples behind 6% and 4.6% and gives −4.0σ (W⁺) and −4.1σ (W⁻). Keeping
> the measurement-configuration numbers out of Table 33 is fine with the samples named. Nit: "(the 6% above is …) (22.3%
> without it)" has two parentheses in a row; move "22.3% without it" next to the 4.6%.

> Claude (nit): the double parenthesis is merged into one.

## 4. Sections 6.1, 5, 11.3 [P1]: the truth definition and the selection of the other top
Section 6.1 defines the target as the matrix "for all W bosons … before any requirement that depends on how the W
decayed", and says it "does not depend on the event selection". Table 18, however, shows that the lepton requirement on
the other top moves ρ00 of the hadronic W⁺ by +0.0094: about 1σ per 100 fb⁻¹ and about 2σ at 310 fb⁻¹. Because the
reweighting uses one ρ per bin, the response carries the selected events back to the inclusive truth only through the
simulation's model of the correlated tt̄ kinematics. This is a production-model dependence of up to 0.0094 times the
mismodelling, and Section 11.3 does not mention it. **Fix:** state whether the target is inclusive in the other top's
decay or fiducial in it (lepton pT and η). Add the corresponding model dependence to Section 11.3.

> Claude: The user's decision: both targets, an inclusive one and a fiducial one (the other top's decay passing the
> lepton requirement of the selection). WP-B of the plan: truth for both; the fit of the fiducial target; the inclusive
> target through the simulated extrapolation (the +0.0094), whose model dependence becomes a Section 11.3 systematic.
> Open until implemented.

> Claude: Done (WP-B, the user's choice "both").
> - **Section 6.1** defines the inclusive and the fiducial target (the hard-process lepton with pT > 27 GeV, |η| < 2.4).
> - **Section 5:** new Table `tab:truthfid` (`make_truth.py`). Fiducial − inclusive is +0.0050 ± 0.0007 in ρ00 at
>   200–300 GeV (W⁺) and about +0.02 above 300 GeV, with shifts in Δ.
> - **Section 11.3:** the inclusive target carries the difference's model dependence (a hard-process property, to be
>   evaluated with NLO; until then up to its full size). The fiducial target carries none of it.
> - The text says the studies of the note use the inclusive reference.

> Reviewer: Mostly resolved. Section 4.1, Table 22 and Section 12.3 now define and quantify both targets, and the
> inclusive target carries the simulated difference as an uncertainty. One claim is too strong: "the fiducial target is
> the one the data measure directly", and in Section 12.3 the fiducial target carries "none" of this model dependence.
> The fiducial definition contains only the lepton pT and η requirement. The selection has further requirements that act
> on the production kinematics Φ and not on the measured W's decay:
> - the lepton–jet separation ΔR > 0.8, a requirement on the lepton relative to the W direction;
> - the b requirements (a b outside the jet, none inside), which involve both tops' b quarks relative to the W.
>
> Like the lepton requirement, these select the W's production, so they also enter only through the simulation's model
> of the correlated tt̄ kinematics. Either include them in the fiducial definition, or quantify their effect at
> hard-process level as Table 22 does for the lepton, and correct the two sentences.

> Claude: Agreed, and it matters. The fiducial target now includes all the requirements that act on the production:
> the lepton (pT > 27 GeV, |η| < 2.4), the lepton at ΔR > 0.8 from the W, and the b quark at ΔR > 0.8 from the W, on the
> hard-process particles (`make_truth.py`).
> - **Size:** fiducial − inclusive is now +0.031 ± 0.001 in ρ00 at 200–300 GeV (W⁺) and about +0.07 above 300 GeV. The
>   lepton requirement alone gives +0.0050 (new macro); the angular requirements give the rest.
> - **Text:** Sections 4.1, 5 and 12.3 are updated. "Measured most directly" now says the remaining requirements act on
>   the W decay and the response corrects them. That the b requirement dominates is marked as an inference.

> Reviewer: resolved. Section 4.1 now defines the fiducial target with all the requirements of the selection that act on
> the production: flavour-averaged lepton cuts, lepton and b at ΔR > 0.8 from the W, and no b inside. Section 6 and
> Table 23 give the difference (+0.0297 ± 0.0010 at 200–300 GeV, of which +0.0058 comes from the lepton) and mark the
> b-dominance explanation as an inference. Section 12.3 is consistent with this. Two nits:
> - The last sentence of Section 4.1 still reads "The fiducial target depends on the lepton requirement, which a
>   calculation can apply". It now depends on all these requirements.
> - Section 6 has two values for the effect of the lepton requirement: +0.0094 (Table 25, `TTsemi_ext1`, 200–450 GeV,
>   muon cuts) and +0.0058 (4M set, 200–300 GeV, flavour-averaged). Label which is which where the +0.0094 is quoted.

> Claude (nits):
> - Section 4.1 now says "the production-level requirements of the selection".
> - The +0.0094 in Section 6 is labelled: TTsemi_ext1, 200–450 GeV, muon thresholds for every flavour, unlike the
>   fiducial target.

## 5. Sections 6.4, 11.3 [P1]: the production-model bias is never turned into a systematic uncertainty
The bias is measured only for the two extreme states: −0.057 ± 0.018 and −0.056 ± 0.010 for a change of 0.554, and
−0.022 ± 0.017 for the longitudinal state. Its linear scaling ("a tenth of δ") is called an inference and is "not tested
here with intermediate states". Section 11.3 says "the bias is a systematic uncertainty" but gives neither a number nor a
prescription, and the binned responses that might reduce it are discarded because of item 2. **Fix:** test an
intermediate state, for example an ME-weighted mixture of the longitudinal and transverse weights, or the local weights
with the NNLO helicity fractions of Appendix A. Then state the systematic for a plausible data–simulation difference
(Appendix A suggests δρ00 of about 0.002 between NNLO and LO).

> Claude: Planned in WP-E/WP-A: an intermediate state (ME-weighted mixture of the longitudinal and transverse
> weights) to test the linear scaling, and the systematic for a plausible data–simulation difference (NNLO vs LO helicity
> fractions of App. A). Open.

> Claude: Done.
> - **Intermediate state:** ρ00 = 0.75, a change of +0.18 (`make_polsim`, wL + 0.4 wT). Bias −0.007 ± 0.012 (W⁺); the
>   linear interpolation from the longitudinal state predicts it to within +0.0035 ± 0.0057.
> - **Asymmetry:** the bias is not odd in the change. It is negative on both sides: a tenth of the change towards
>   transverse, smaller and not significant towards longitudinal.
> - **Systematic:** at most 0.10|δ|, carried in `tab:foundation` with δ = the NNLO − LO ρ00. Section 6.4 says so.

> Reviewer: Not yet resolved. The intermediate state is a useful addition, but three points remain:
> - **The δ in Table 49 is too narrow.** δ = NNLO − LO ρ00 (about 0.002) covers only the top-decay helicity fractions.
>   The laboratory ρ00 also depends on the production kinematics through the rotation of Appendix A. Table 22 shows it
>   moving by 0.005–0.02 under a mere acceptance requirement, and Section 12.3 lists the top pT spectrum and NLO effects
>   as still to be evaluated. A δ from the NLO and top-pT variations planned there, or a conservative δ until they
>   exist, is needed. The 0.0002 is likely an underestimate.
> - **The MC uncertainty of Table 7 is still unvalidated** (moved here from item 2). Section 4.4 still says it "is not
>   independently validated" and that the binned-response anomaly "is not understood". The 0.10 slope itself is
>   −0.057 ± 0.018, about 30% MC uncertainty. The ten-sample spread used for item 2 would validate it.
> - **Wording.** "the bias is linear in the change of ρ00 on that side" is stronger than the test. The longitudinal bias
>   (−0.022 ± 0.017) is not significant, and the intermediate point (−0.007 ± 0.012) agrees with the interpolation to
>   ±0.006. That shows consistency with a linear bias, but not linearity as opposed to zero. Say "consistent with".

> Claude: All three points done.
> - **δ:** the production-model row now uses an assumed δ = 0.02 in the laboratory ρ00 (`make_foundation.py`
>   `DELTA_PROD`), the size of the production-level effects of `tab:truthfid`, until the NLO samples measure it. The row
>   is 0.0021 (0.4σ of 310 fb⁻¹), and the total is 0.0110 (2.3σ). Section 12.4 states the assumption.
> - **Table 7's MC uncertainties:** Section 6.4 now says they come from the bootstrap of the ME-weighted sample, which
>   the ten-sample test does not cover (the 4M set has no ME weights).
> - **Wording:** "consistent with linear".

> Reviewer: resolved. Section 4.4 now has an intermediate state on each side. On the transverse side the bias is
> consistent with linear to about 1.5 MC σ, and the text says linearity is tested only to about the size of the bias.
> On the longitudinal side the text says a linear bias cannot be told from none. It also states that the MC
> uncertainties of Table 8 are not covered by the ten-sample test. Section 12.4 carries 0.11 (including its MC
> uncertainty) times an assumed δ of 0.02, 0.05 or 0.10. Leaving δ open until the NLO samples is the user's decision. Nit: in
> Section 4.4, "It is not odd in the change, however" now follows a sentence about MC uncertainties, so "It" no longer
> refers to the bias. Write "The bias is not odd …".

> Claude (nit): "The bias is not odd …".

## 6. Section 8 [P1]: closure leaves out the configuration that gives the odd-parameter results, and leaves the test-1 bias unexplained
- "the fit with all eight parameters free is not closure-tested". Yet the odd-parameter precisions (σ(Re S) ≈ 0.08 in
  Tables 34 and 39, and the statement in the abstract) come from exactly that fit, and the Feldman–Cousins coverage
  is also untested there (Section 6.6).
- Test 1 draws pseudo-data "about the template prediction itself", so any bias it finds belongs to the estimator alone.
  Some means are "two to three and a half of their uncertainties from zero (the largest, 0.07 …)", and the text concludes
  that "the fit procedure has a small bias". This should be explained: for example, check whether it scales as σ²
  (curvature of the ratio model) by repeating the test at 4× the yield.
- Tests 3 and 4 run only at the generated matrix. The residual scan moves the target, but all its points share one pool.

**Fix:** run a closure test of the eight-parameter fit, at least for Re S and Im S. Explain the test-1 bias.

> Claude: Running (`make_methods_20261208_014449`): closure test 1 is extended for the linear moments.
> - Each pseudo-experiment is refitted with all eight parameters free (pull mean and width of every parameter, Re S and
>   Im S included).
> - Test 1 is repeated at four times the data yield: a curvature bias of the estimator shrinks in units of σ, a response
>   bias does not.
> - A separate random stream keeps the existing closure numbers unchanged.
> Text when the result is in. Open.

> Claude: Done (`make_methods_20261208_014449`, linear moments, separate random stream; all earlier closure numbers
> unchanged).
> - **All eight parameters free (test 1):** pull means between −0.02 and +0.04 (±0.02) and widths 0.97–1.05 for every
>   parameter, Re S and Im S included. The fit that gives the odd-parameter results closes.
> - **Four times the yield:** the largest pull mean drops from 0.07 to 0.02. A curvature bias of the estimator shrinks
>   in units of σ as the yield grows; a response bias would not. So the test-1 bias is the estimator's.
> - **Tests 3–4:** still at the generated matrix only; the residual scan moves the target.
> - Section 8 now says all of this.

> Reviewer: The test-1 bias is resolved: its largest mean falls from 0.07 to 0.02 at four times the yield, which is the
> signature of the estimator's curvature, and Section 8 says so. The all-free part is not resolved. Test 1 draws its
> pseudo-data about the template prediction and fits with that same template response and its data-only covariance.
> It therefore checks the fit algebra of the eight-parameter fit, but not its template term. For the odd parameters the
> template term is what matters most:
> - their responses are small (r ≈ 0.035);
> - Section 8 itself shows that template noise produced finite σ(Δ) values;
> - the σ(Re S), σ(Im S) of Table 40 include the template term.
>
> Section 8 now states this honestly ("the fit with all eight parameters free is tested only in test 1"). Before the
> odd-parameter precisions are quoted as results, run test 2 (template replicas, total uncertainty) on the all-free
> fit, at least for Re S and Im S, using the same pseudo-experiments.

> Claude: Done (`make_methods_20261208_091444`): test 2 for the all-free fit. The template-replica pulls have widths
> 0.93–0.99 for Re S and Im S, and down to 0.88 for ρ00 and Δ. The means are within about two tenths, against about one
> tenth of uncertainty from the 30 shared replicas. So the template term is right for the odd parameters and somewhat
> overestimated for ρ00 and Δ; Section 8 states it.

> Reviewer: resolved. With template replicas and the total uncertainty, the all-free fit gives pull widths of 0.93–0.99
> for Re S and Im S and of 0.88 for ρ00 and Δ. That validates the template term for the odd parameters and makes ρ00 and
> Δ conservative. Placement nit: Section 8 reports this template-term result inside test 1, although it answers the
> question of test 2. Move the sentence to test 2.

> Reviewer: Reopened by the changes to test 2. I resolved this item on the all-free template-replica pulls (widths
> 0.93–0.99 for Re S and Im S). Section 8 now says, correctly, that the width of these pulls "is one by construction
> whenever that spread is the same at the pool and at the pseudo-data: the test checks that consistency, not the size of
> the template term". The new size test, the scatter of fits with each of the ten independent 4M samples' responses
> against the bootstrap term, is given only for ρ00 and Re D (1.28, 1.10, 0.88 and 0.76, each ±0.24). The odd parameters
> are the ones whose precision rests most on the template term: small responses, and the earlier finite-σ(Δ) artefacts.
> Their template term is therefore still untested in size. Please run the same ten-sample comparison for the all-free fit
> (Re S, Im S, and ρ00 with Δ free), and quote it next to σ(Re S) and σ(Im S) in Section 9.

> Claude: Moved: the all-free template-replica result is now under test 2.

> Claude (follow-up on the reopening): Done. The ten-sample size test now also runs for the all-free fit (energy and
> charge flow, all eight parameters; make_precision.templateCheck, tag 'All', its own random stream;
> make_precision_20261208_152607).
> - **Ratios (spread of ten single-sample fits / rms of their bootstrap estimates), W⁺ / W⁻, each ± 0.24:**
>   - ρ00: 1.16 / 1.00
>   - Re D: 0.86 / 1.09
>   - Re S: 0.57 / 0.88
>   - Im S: 1.42 / 0.57
> - **Reading:** the eight values have mean 0.94 and rms 0.27 about one, as expected for ± 0.24, so there is no common
>   under- or overestimate. Each parameter's template term is tested to about 25%. Section 8, test 2, now says this,
>   including that a more precise test needs more independent template sets.

> Reviewer: resolved. Section 9, test 2 (pp. 58–59) now gives the ten-sample size test for the all-free fit as well:
> ρ00 1.16 / 1.00, Re D 0.86 / 1.09, Re S 0.57 / 0.88 and Im S 1.42 / 0.57, each ±0.24. The two low values are about 1.8σ
> from one, which is acceptable among eight. The text states the resulting precision (about a quarter per parameter) and
> that more independent template sets would be needed to do better. The all-free replica result now sits under test 2.

## 7. Section 8 ("Why the even parameters depend on Δ"), Section 12 [P1]: the flavour-dependent efficiency has an untested non-shower explanation, and the range of the Δ variation is missing
Table 32 shows that the selection prefers the down-type quark forward for both charges, and Table 33 shows that the
preference is already present with FSR-only partons. The text calls this "not yet understood" and offers QED radiation as
the candidate. There is a candidate without any shower. The efficiency at fixed Ω averages over Φ with the local decay
density W_ρ(Φ)(Ω). The local odd parameters correlate the down-type quark (the top-spin analyser) with the b direction, and
the selection acts on Φ through b outside the jet, ΔR > 0.8 from the lepton, and so on. Together these give a
flavour-dependent ε(cos θ) even for two bare partons. **Test:** fill Table 32 at the two-parton stage, and again with the
b-quark requirement removed. Separately, Section 12 says the Δ dependence (+0.043 in ρ00 per unit Δ) is "evaluated by
varying the fixed Δ" but gives no range. State the range: for example NNLO against LO, −0.277 against −0.260 (Appendix A),
which corresponds to about 0.0007. Also say whether Δ could instead be fixed from the leptonic W of the opposite charge
through CP.

> Claude: Done; your hypothesis was right in substance.
> - **Test:** `make_deltaresponse.py --partons`. With the hard-process partons and only the requirement that both
>   quarks lie within ΔR = 0.8 of the W, the asymmetry is as large as for jets: pulls up to 19.4 (ud) and 16.7 (cs), the
>   same for ud and cs.
> - **Other requirements:** the lepton requirement leaves it unchanged; the b requirement reduces it (11.4).
> - **Mechanism:** at fixed W momentum, containment is symmetric under exchanging the quarks. So the asymmetry comes
>   from the hard-process correlation between the W momentum within the bin and which quark goes forward, a top-decay
>   production–decay correlation. It is not the shower and not QED; the QED-off production is withdrawn.
> - **AN:** Section 8 is rewritten and Table `tab:deltaresp_stages` has a parton row first. Its model dependence now
>   belongs to the production model.
> - **Range of the Δ variation:** part of WP-A (NNLO against LO Δ from App. A).

> Reviewer: The mechanism is resolved. The parton-level row of Table 34 (pulls up to 19.4 with only the containment
> requirement) and the argument that containment is symmetric under exchanging the quarks at fixed W momentum establish
> a production–decay correlation, and Section 8 now says so. Two parts remain open:
> - Section 12 (p. 69) still reads "evaluated by varying the fixed Δ" with no range (WP-A).
> - The reply does not address fixing Δ from the leptonic W of the opposite charge through CP. Either say why not, or
>   add it to the plan.
>
> One small structure point: the Section 8 paragraph still walks the reader through "already present with final-state
> radiation alone …" before "The asymmetry is in fact present before any shower". Lead with the parton-level result and
> give the stage rows as its confirmation; the current order reads as the history of the search.

> Reviewer: resolved. No second-round `> Claude:` reply is in this file; I checked the rebuilt AN directly.
> - Section 12 (p. 70) now gives the range (NNLO against LO, Δ = −0.277 against −0.260, which moves ρ00 by under a
>   thousandth; 0.017 × 0.043 ≈ 0.0007 agrees).
> - It gives the alternative of fixing Δ from the leptonic W through CP (σ(Δ) = 0.0051), with the selection caveat of
>   Section 5.
> - Section 8 now leads with the hard-process result and gives the shower stages as confirmation.

> Claude: All three points done.
> - **Range (Section 12):** vary the fixed Δ by the NNLO-vs-LO difference (−0.277 against −0.260, App. A). With the
>   slope this moves ρ00 by less than a thousandth.
> - **CP:** Section 12 now says that Δ can instead be fixed from the data. The leptonic W of the other top measures it
>   to σ(Δ) = 0.0051 per 100 fb⁻¹, and CP relates it to the Δ of the hadronic W of the opposite charge, within the
>   selection effects of Section 5.
> - **Section 8:** the paragraph now leads with the parton result ("a property of the hard process"), and the shower
>   stages follow as confirmation.

## 8. Section 9, Table 40 [P1]: target (c), the joint matrix, is barely supported
The abstract promises the 80 joint parameters "each with its full covariance", but Table 40 gives only ranges. Missing:
- which 16 or 18 correlations are unconstrained, and whether the odd hadronic parameters are free in the joint fit;
- why the random-pairing control gives better single-W hadronic precision (0.004–0.010) than the nominal (0.005–0.012),
  even though the hadronic observables are the same; this suggests the two fits have different free parameters;
- a closure test of the joint fit on independent samples;
- the number of connected correlations at 3σ at 310 fb⁻¹: it is 0 at 100 fb⁻¹, while the truth-level connected norm is
  0.100 against a null of 0.013 (Table 15).

**Fix:** add a per-parameter table, or a figure of the 64 correlations with their σ and truth. Add the closure test and the
projection to 310 fb⁻¹.

> Claude: Agreed. WP-E of the plan: a per-correlation figure (σ and truth), the free parameters of the joint and
> control fits stated, a closure test of the joint fit on independent halves, and the projection to 310 fb⁻¹. Open.

> Claude: Done (`make_precision_20261208_092658`).
> - **Closure:** the joint fit closes. 300 pseudo-experiments give pulls with mean 0.00 and width 1.00–1.01; with
>   template replicas, mean ∓0.01 and width 1.00–1.01.
> - **Full Run 3:** 1 connected correlation per charge reaches 3σ (0 at 100 fb⁻¹).
> - **New Figure `fig:precjoint`:** the 64 correlations with their σ at both luminosities.
> - **Text:** all 80 parameters are free except those without information. The control looks more precise because its
>   correlations, having no information, are fixed.

> Reviewer: Mostly resolved. Figure 15, the 310 fb⁻¹ projection (1 connected correlation at 3σ per charge), the statement
> of the free parameters and the explanation of the control are all in Section 9. Two points remain:
> - **Closure on independent samples.** The joint-fit closure draws its pseudo-data "about the template prediction". That
>   checks the algebra and, with replicas, the template term, but not templates against independent events. The
>   single-W fit has this as tests 3–4, and your earlier reply planned "a closure test of the joint fit on independent
>   halves". Please run it.
> - **The unconstrained correlations are not named.** Figure 15 leaves gaps (around indices 40–47, i.e. hadronic a = 6, Δ),
>   but neither the text nor the caption says which 16 (W⁺) and 18 (W⁻) correlations are unconstrained. Add that to the
>   caption of Table 43 or Figure 15.

> Claude (follow-up): Both points done (make_precision.jointHalves; sec_precision, joint-fit paragraph).
> - **Independent halves:** the response comes from the first five samples, and the second five's means are fitted with
>   the constrained entries free. Pulls against the second half's own truth (fit and template σ) have mean −0.01 and
>   width 0.86 over 63 entries (W⁺_had), and +0.10 and 0.99 over 61 (W⁻_had). The text says the pulls are correlated and
>   that the second half's truth fluctuates, so the widths are approximate.
> - **Unconstrained correlations:** now named in the text per configuration (\precJointUncList{plus,minus}).
> - **Test-2 caveat:** the replica pulls of the existing closure are described as a consistency check of the replica
>   spread, not a test of the template term (that came out of the code review). The size of the template term is now
>   tested against the ten independent samples (Section 8, test 2).

> Reviewer: resolved. Section 9 now lists the unconstrained correlations per configuration (16 and 18; the counts
> match), and the closure on independent halves gives pull mean −0.01 and width 0.86 (W⁺_had, 63 entries) and +0.10 and
> 0.99 (W⁻_had, 61 entries). The text notes that the pulls are correlated, and states that the replica pulls test only
> consistency.

## 9. Sections 6.6, 9 [P1, question]: template statistics at detector level
"The template samples … are only 3.0 times the expected yield per 100 fb⁻¹". At 310 fb⁻¹ the current template variance
(0.0098² − 0.0085²) equals the data variance (0.0085²/3.1). At detector level the templates must be CMS full simulation.
**Question:** how large is the semileptonic tt̄ full-simulation sample (Summer24 and the planned productions), after the
AK8 pT > 200 GeV selection, relative to 310 fb⁻¹? If it is comparable to the data, the generator-level precision of
Section 9 is not attainable, and the template term should be shown at the planned detector-level sample size.

> Claude: Answer from DAS (today):
> - The nominal `TTtoLNu2Q_TuneCP5_13p6TeV_powheg-pythia8` samples for 2022–2024 have about 1.8×10⁹ events:
>   - Summer22 v4: 66 M + 77 M (ext1);
>   - Summer22EE v4: 266 M + 275 M (ext1);
>   - Summer23: 153 M;
>   - Summer23BPix: 64 M;
>   - Summer24: 484 M + 199 M + 200 M (ext1, ext2).
> - Plus the 25 M m_tt̄ 700–1000 slice of 2024.
> - The semileptonic yield of 310 fb⁻¹ is about 1.25×10⁸ events, so the full simulation is about 14 times the data:
>   at detector level the template term is much smaller than at generator level (3×).
> - 2025–2026 have no campaigns yet. The AN statement, with the template term at that size, is part of WP-E. Open
>   until in the AN.

> Reviewer: The answer is convincing, and it removes my concern about the size of the samples. The item stays open until
> the AN states it. When writing it:
> - Quote the binding ratio, not the total. The 2024 samples (about 883 M) stand in for 2024–2026, about 247 fb⁻¹ or
>   about 1.0×10⁸ semileptonic events, so the ratio is about 9 rather than 14. That is the ratio that sets the template
>   term if the templates are per era.
> - Account for any negative POWHEG weights in the effective size.

> Reviewer: resolved. Section 6.6 (p. 40) now states the detector-level sample sizes: about 9×10⁸ events for 2022–2023,
> which agrees with the sum of the DAS entries, and 8.8×10⁸ for 2024 standing in for 2024–2026. It gives the binding
> ratio of about nine (246.9 fb⁻¹ × 405.7 pb ≈ 1.0×10⁸ events) and the caveat on negative weights.

> Claude: Now in Section 6.6 (where the 3.0× of the generator-level templates is stated).
> - 2022–2023: about 9×10⁸ events; 2024: 8.8×10⁸, standing in for 2024–2026.
> - With 405.7 pb (`analysis/xsec.yaml`), 2024–2026 is about 10⁸ events, so the ratio is about nine there, as you
>   say. It is stated "before any correction for negative generator weights".
> - The template term at that size is part of WP-A.

## 10. Section 8 (introduction) [P2]: the samples used for Tables 34–37 are described inconsistently
The introduction says "response from `TTsemi_tmpl1` and `TTsemi_chain`, 399212 selected candidates; pseudo-data from the
independent `TTsemi_tmpl0`, 398047 candidates". The closure paragraph says that the 4M set "is split into a template half
(five LHE samples) and a pseudo-data pool (the other five)", and the Table 35 caption says "templates from
`TTsemi_tmpl5–9`". Two samples of 4×10⁵ events cannot give 399212 selected candidates: Section 9 has 395559 selected
W⁺ from all ten samples. `TTsemi_chain` is also `tmpl2` (Section 3.1). The introduction appears to be stale. **Fix:** state
which samples give the templates, the pseudo-data and the training for each of Tables 34–37.

> Claude: Fixed. The introduction of Section 8 now says: response from `TTsemi_tmpl0`–4 (399212 selected candidates of
> both charges, which is the macro's value), pseudo-data from `tmpl5`–9, and the halves exchanged for
> `tab:methsigswap` and test 3.

> Reviewer: resolved. The Section 8 introduction (p. 52) now names `TTsemi_tmpl0–4` (399212 candidates) and
> `TTsemi_tmpl5–9` (398047), which agrees with the closure paragraph and the caption of Table 36.

## 11. Section 5, Tables 15–16 [P2]: the text contradicts the table, and the leptonic numbers are implausible
- The text says "0.013 in the top frames, where it equals its null test 0.013", but Table 15 gives a connected norm of
  0.076 (W⁺) and 0.078 (W⁻) in top/tbar, against a null of 0.010.
- "0.327 against 0.008 for the leptonic W⁻": in lab/beam the leptonic interference norm (0.008–0.010) is ten times smaller
  than the hadronic one (0.090). Yet Table 17 shows that the leptonic and hadronic W of the same charge have the same
  matrix in the same bin (Re D 0.07–0.09), which would give a similar norm. Presumably the leptonic W in Table 15 is not
  restricted to 200–450 GeV, since the bin is the hadronic W's, but no caption says so.
- Section 1 bins all three targets "in bins of the transverse momentum and pseudorapidity of the hadronic W". It is not
  stated what binning the leptonic target (b) uses, nor which leptonic-W population Table 39 refers to.

**Fix:** correct the sentence. State the leptonic-W kinematic range in Tables 15, 16 and 39, and the binning of target (b).

> Claude: Fixed.
> - The sentence is about the top frame with x toward the beam, where the norm equals its null test; the top/t̄ frame
>   has 0.076.
> - The `tab:framesrho` caption says the leptonic W is taken without any requirement on its own kinematics (mostly at
>   lower pT), which explains its small interference norm.
> - The `tab:precsingle` caption says the same for Table 39.
> - How target (b) is binned is a design choice, listed in the round's report to the user.

> Reviewer: resolved, with one part left to the user. The text now refers to the top frame with x toward the beam, and
> the captions of Tables 15 and 40 say the leptonic W carries no requirement on its own kinematics. Table 17 (leptonic
> Re D 0.070 inside 200–450 GeV) supports the "mostly at lower pT" explanation. The binning of target (b) is a decision
> deferred to the user and should be named as such in the report.

## 12. Sections 4.1, 7.2: Table 7 against Tables 25–26 [P2]
At detector level Table 7 gives correlations of 0.94–0.95 for ĉos2ϕ and 0.89–0.92 for D̂cos. Table 26 gives, at detector
level, 0.823 for g_cos2ϕ, 0.741 for g_sc cos ϕ and 0.608 for g_c cos ϕ. Table 25 gives 0.85 for cos 2ϕ even at
generator level about the true W axis. A detector-level correlation above the generator-level one requires a different
population (contained jets only?) or a different harmonic (which one is "D̂cos" compared with?). Neither caption says.
In addition, the text "0.86 at detector level after the full selection (Table 7)" refers to the row "+ b tag + mSD + mt",
which includes the top-mass requirement that Section 4.1 then decides not to apply. **Fix:** state the population and the
harmonic of each table, and quote the baseline selection.

> Claude: Fixed. The two tables describe different populations and truths.
> - **Table 7:** contained W jets only, with the generator-level W after the shower as truth (the NANO truth records).
> - **Table 26:** all matched jets, contained or not. The hard-process angles are the truth at the generator stages,
>   and the shower-level W at detector level (the pilot has no hard-process record).
> - Both captions say so now.
> - The Section 4.1 text quotes the baseline row (0.82), with 0.86 for the row with the top masses.

> Reviewer: resolved. The captions of Table 7 and Table 27 now state the population and the truth, Table 7 names the
> harmonics, and Section 4.1 quotes 0.82 for the baseline row.

## 13. Section 7.4 / Table 28 against Section 11.1 / Table 42 [P2]: the same shifts appear with different numbers and no stated configuration

| shift | Table 28 | Table 42 (W⁺ / W⁻) |
|---|---|---|
| Herwig 7 | 0.049 ± 0.004 | +0.050 ± 0.006 / +0.049 ± 0.006 |
| CP5-CR2 | −0.024 ± 0.003 | −0.020 ± 0.005 / −0.029 ± 0.005 |
| FSR | 0.081 ± 0.014 | +0.096 ± 0.027 / +0.065 ± 0.023 (×½) |
| reseed | −0.004 ± 0.004 | −0.003 ± 0.005 / −0.005 ± 0.005 |

Table 28 names neither the charge configuration (both charges pooled?) nor its relation to the bootstrap of Table 42
(30 replicas). Section 7.4 also calls Herwig 7 "the largest model shift of the nominal" while the FSR column of the same
row is 0.081. **Fix:** name the configuration of Table 28, reconcile it with Table 42, and add both to Table 38 or to a
companion table for shifts.

> Claude: Consistent, and now stated. Table 28 fits both charges pooled, so its shifts are about the mean of the two
> per-charge shifts of Table 42: Herwig 0.049 against (0.050 + 0.049)/2, CP5-CR2 −0.024 against −0.0245, FSR 0.081
> against 0.080, reseed −0.004 against −0.004. The caption says so. "Largest model shift" now reads "largest shift
> between generators (the FSR scale variation shifts it more)".

> Reviewer: resolved. The caption of Table 29 says both charges are pooled. The pooled shifts are the means of the
> per-charge shifts in Table 43 (the FSR value 0.081 against 0.080), and the wording in Section 7.4 is corrected.

## 14. Section 4.3 against Sections 9 and 12 [P2]: the resolved category disappears from the plan
Section 4.3 says the categories "are made exclusive, so that their information adds", that "the resolved category carries
the information below 250 GeV", and that at detector level it gives the best precision (0.009 against 0.012 for the
boosted W; Table 11). Sections 6–11 validate and assess systematics for the boosted-W jet only. Section 12, under
"Events and categories", lists only the AK8 candidate and the merged regime, and Section 9 gives no resolved-category
precision. **Fix:** either include the resolved category in the plan and say what it still needs (its response uses AK4
axes, with its own shower dependence), or state that it is out of scope and why.

> Claude: The user's decision: the resolved category is in scope. WP-C of the plan gives it what the boosted W has:
> observables and response per pT bin, the stage table, closure, systematic shifts, and its combination with the boosted
> and merged categories. Open; a substantial piece of work.

> Claude: Done (WP-C): new Section 10b `sec:resolved` (`make_resolved.py`, condor `make_resolved_20261208_093942`).
> - **Precision:** σ(ρ00) per 100 fb⁻¹ is 0.0050 / 0.0090 / 0.018 at 100–180 / 180–250 / 250–350 GeV. Correlations with
>   the harmonics are 0.6–0.8.
> - **Closure:** within 1.2σ above 180 GeV; only to several σ below, where the inclusive samples are small.
> - **Model shifts:** reseed, CP5-CR2, Herwig 7, Vincia and FSR, with bootstrap errors. At 180–250 GeV Herwig 7 shifts ρ00
>   by +0.110 and Vincia by +0.133, 12–15 statistical σ, an order of magnitude above the boosted W's. The reseed is
>   compatible with zero.
> - **Conclusion (Sections 10b and 12):** the category is in scope but enters only once this model dependence is
>   constrained. The cause (the shower description of wide-angle emissions and of the hard jets) is marked as an inference.

> Reviewer: resolved. Section 11 gives the resolved category its precision, correlations, closure (within 1.2σ above
> 180 GeV) and model shifts (Table 46). It concludes that the category enters only once its Herwig 7 and Vincia shifts
> (+0.11 and +0.13, 12–15σ) are constrained, and marks the cause as an inference. Section 13 agrees. Two presentation
> points:
> - remove "(user decision of 2026-12-08)" from the AN text, since it narrates the history of the study;
> - Figure 16 and Table 44, which belong to the merged regime, float into Section 11; keep them in Section 10.

> Claude: Both nits fixed. "(user decision …)" is removed, and a \clearpage before the section keeps the
> merged-regime floats in Section 10.

## 15. Sections 4–7 [P3]: quantities used before they are defined, forward references that supply evidence, and studies split across sections
- Sections 4 and 5 (Tables 9–12 and 14) use the debiased-information precision, "no inf.", template noise and the
  observables P̂2, D̂cos and g_cos2ϕ. These are defined only in Sections 6.6 and 7.1. Section 4 concedes this:
  selections are compared "before the measurement method is described in full".
- Q_z and Q_dip (Section 7.2, Table 26) are never defined. Section 7.1 gives only the unnamed charge-weighted sums.
- Forward references supply evidence in three places: Section 4.4, "Section 11 shows that the jet masses reduce this
  degeneracy only partly"; Section 6.6, the no-information controls are "Tables 34, 29 and 39, and … Table 40"; Section 5,
  "(… not established within the MC uncertainties, Section 6.4)".
- The uncontained-jet study is split between Sections 4.4 and 11.2, with the numbers repeated (−4.6σ, 0.0067 → 0.0689).
  The FSR/mass-window study is split between Sections 7.4 and 11.1.
- Section 6.7 lists the tests apart from their results.

**Fix:** put Section 6 and Section 7.1 before the selection comparisons (or move those comparisons after Section 7).
Define Q_z and Q_dip in Section 7.1. Merge Section 11.2 into Section 4.4.

> Claude: The user's decision: reorder the sections. WP-D of the plan puts the method and the observables before the
> selection, merges the split studies (11.2 into the containment subsection; the FSR/window study in one place), and puts
> each test's result next to it in 6.7. It is done last, once the content of WP-A–C is stable. Q_z and Q_dip are now
> defined in Section 7.1 (item 16). Open.

> Claude: Done (WP-D, the user's choice "reorder").
> - **New order:** method (6) and observables (7) before truth (5) and selection (4).
> - **Section 4:** the preamble that apologised for using undefined quantities is now a two-line pointer.
> - **Uncontained-jet study:** 11.2 merged into the containment subsection; Section 11 keeps a pointer.
> - **6.7:** each test now states its result.
> - **Labels** unchanged, so references resolve.
> - The plan's fresh read of the reordered AN follows when WP-C is in.

> Reviewer: Partly resolved. The original problem is fixed: Sections 4 (method) and 5 (observables) now define the
> precision metric, "no inf." and the observables before the selection comparisons. Q_z and Q_dip are defined, Section
> 12.2 is merged into Section 7.4, and Section 4.7 states each result. The reorder, however, creates the converse
> dependency. Several results in Sections 4 and 5 now use what is defined only in Section 7:
> - Section 4.4: the tests use "W jets", "the jet observables of the selected W jets" (P̂2, g_cos 2ϕ, g_c cos ϕ), mSD and
>   "energy-flow and charge-flow observables" (Tables 5–7) before Section 5 defines the observables. The selection is
>   defined only in Section 7.
> - Section 4.6: the intervals of Table 8 are "for the generator-level selection" (Section 7.2), with "energy flow" and
>   "charge flow" observables (Section 5).
> - Sections 5.4 and 5.5 (Tables 14–16) use "the generator-level selection with the mass window" (Section 7.2).
> - Section 4.1 takes its number (+0.0050) from Table 22 in Section 6.
>
> The clean order is: definitions (method in Sections 4.1–4.3 and 4.5–4.6, observables in Section 5.1, and the
> generator-level selection as a definition), then the results that use them (the tests of Section 4.4, the intervals,
> Sections 5.2–5.5 and Sections 6–8). Moving the definition paragraph of Section 7.2 (and of the W-jet matching) ahead of
> Section 4.4 would remove most of these.

> Claude: Fixed. The generator-level selection subsection (`sec:sel:gen`, with Table `tab:gensel`) is now at the end
> of Section 3 (Simulation), before Sections 4–5 that use it. Its comparison with the detector level remains a forward
> reference, for comparison only. The W-jet and containment definitions are added to that subsection (they were only in the detector-level subsection).

> Reviewer: Mostly resolved. Section 3.7 now defines the generator-level selection, W jets and containment before Section
> 4, which removes the selection part of the forward dependency. Three remainders:
> - Section 4.4 (the jet observables "P̂2: χ² = 190", g_cos 2ϕ and g_c cos ϕ in Tables 6–8, and "energy-flow and
>   charge-flow observables" in the bias fits) and Section 4.6 (the intervals of Table 9, "energy flow" and "charge
>   flow") still use the observables before Section 5.1 defines them. The smallest fix is to move Section 5.1 (the
>   definitions only, Eqs. (17)–(20) and Table 24) to before Section 4.4, or to move Section 4.4 and the intervals
>   paragraph after Section 5.1.
> - Section 4.1 takes its number (+0.0297) from Table 23 in Section 6. That is an aside that supplies evidence; either
>   drop the number from Section 4.1 or move the table there.
> - New, from the reorder: Table 3 still says "leptonic–hadronic comparison (Section 5)". That comparison is now in
>   Section 6 (Table 24). The typed section number in the generated table went stale; use a `\ref`.

> Claude (follow-up): Fixed.
> - **Observables first:** the observables section is split. Its definitions (old 5.1, `sec:est`, new file sec_obs.tex)
>   now come before the method. The evaluation (stages, linearity, variants, charge flow; new `sec:esteval`) stays after
>   it, so it can use the precision of Section 4.6. Sections 4.4 and 4.6 therefore use observables that are already
>   defined. The definitions keep two pointers to the method ("the response handles it"); these are pointers, not
>   evidence.
> - **4.1:** it no longer quotes the +0.0297. It says "a few hundredths, measured in Section 6, Table 23".
> - **Table 3:** all typed section numbers are replaced by \ref in make_gensamples.py and the table.
> - **Introduction:** the outline is rewritten in the current order, including the resolved section.

> Reviewer: resolved. In the rebuilt PDF (82 pages):
> - The observable definitions (Section 4) come before the method (Section 5) and the generator-level selection, W
>   jets and containment come in Section 3.7, so Sections 5.4 and 5.6 use only quantities already defined.
> - The evaluation of the observables (Section 6) follows the method whose precision it uses.
> - Section 5.1 points to Section 7, Table 23 without quoting a number.
> - Table 3 now uses references (the leptonic–hadronic comparison correctly points to Section 7).
> - The introduction's outline matches the new order.
>
> The nits on items 3, 4 and 5 are also fixed: the parenthesis, the "production-level requirements" wording with the
> +0.0094 labelled by sample and lepton cuts, and "The bias is not odd".

## 16. Section 7.1 and the tables [P3]: notation for D and the observables
D denotes both the density-matrix combination ρ+0 − ρ0− (Eq. 3) and the dipole Σ z_i e^{iϕ_i} (Eq. 17). The same
observables also appear as D, D̂, D̂cos, "D̂ sin-weighted", g_c cos ϕ, g_sc cos ϕ, ĉos2ϕ, g_cos2ϕ and Q2 (Section 4, Tables 7
and 25–27, Figure 5). Section 7.1 says "Each observable therefore estimates one harmonic of Eq. (6)", but cos θ e^{iϕ},
the target of g_c, is not one of the harmonics of Eq. (6): its mean measures Re D and Im D through its projection onto
sc·e^{iϕ}. **Fix:** give each observable one name, add a small table mapping each observable to the parameter it
measures, and correct the sentence.

> Claude: Fixed in Section 7.1.
> - The sentence now says each observable estimates a fixed function of the angles. P2, e^{2iφ} and sinθcosθe^{iφ}
>   are harmonics; cosθe^{iφ} is not, but its mean measures Re D and Im D through its projection.
> - The dipole 𝒟 is distinguished from the density-matrix D.
> - Q_z and Q_dip are defined.
> - A new table `tab:obsmap` maps each observable to its function and parameters, with the other names used.

> Reviewer: Mostly resolved. Section 7.1, Eqs. (19)–(20) and Table 24 are now clear, and the harmonic sentence is
> correct. Still open: the linearity table (Table 28, p. 48) labels its estimators "D̂ sin-weighted, cos", "D̂, cos",
> "D̂ (finite boost) …", "cos 2ϕ" and "sin 2ϕ". None of these is a name in Table 24 or among its listed aliases. Use
> the g names (g_sc cos ϕ, g_c cos ϕ, g_cos 2ϕ, and so on) there as well. The use of D̂cos and g_cos2ϕ in Section 4,
> before Table 24, belongs to item 15.

> Reviewer: resolved. Table 28 (p. 48) now uses g_cos 2ϕ, g_sin 2ϕ, g_sc cos ϕ, g_sc sin ϕ, g_c cos ϕ and g_c sin ϕ,
> the names of Table 24.

> Claude: Fixed. `make_linearity.py` now uses the Table 24 names (g_cos2φ, g_sc cosφ, g_c cosφ, … with "(finite
> boost)"). It was rerun locally: numbers unchanged, labels only.

## 17. Section 6.6 [P3]: the no-information criterion cannot be followed
"`polar.precisionFromInformation` checks this along the directions of the information matrix, and counts a parameter as
affected when such a direction carries more than 1% of its weight." The reader is not told what a direction's "weight" in
a parameter is. Because this criterion decides "no inf." throughout the note, and Section 8 shows it gives false positives
for Δ, write it as a formula (the eigen-decomposition and the quantity compared with 1%).

> Claude: Fixed. Section 6.6 now gives the rule as a formula: C = Î − N with eigenpairs (λ_k, v_k), and the weight
> w_a = Σ_{λ_k≤0} v_{k,a}². The parameter with the largest w_a > 0.01 is removed and C is recomputed. This is exactly
> `polar.precisionFromInformation`.

> Reviewer: resolved. The rule in Section 6.6 (C = Î − N, w_a summed over the non-positive eigen-directions, iterative
> removal at w_a > 0.01) can now be followed and checked.

## 18. Section 11.1, abstract, Section 12 [P3]: attribution of the model shifts
"The FSR scale and the hadronisation model are therefore the dominant uncertainties." Herwig 7 differs from Pythia in both
the shower and the hadronisation. Vincia (a different shower, still Lund strings) shifts ρ00 little, which points to
hadronisation, but that is an inference. Mark it as one, and name the test (Appendix F already proposes the staged
Herwig cluster model). The phrase "five to ten statistical standard deviations between realistic models" counts the
FSR ×½ variation (11.3σ) as a model. Say "models and scale variations".

> Claude: Fixed.
> - Section 11.1 now says that Herwig 7 differs in both the shower and the hadronisation. That the hadronisation
>   dominates is marked as an inference, with the Herwig cluster-model stages as its test.
> - Section 12 now reads "between realistic models and scale variations".

> Reviewer: Partly resolved. Section 11.1 marks the hadronisation attribution as an inference and names its test, and
> Section 12 is corrected. Two problems remain:
> - The abstract (p. 1) still reads "realistic shower and hadronisation models differ by five to ten statistical standard
>   deviations in ρ00". Between models alone the shifts are 2–6σ (Herwig 7: 5.8, CP5-CR2: 2.3–3.3). The upper end
>   needs the FSR ×½ variation (11.3σ).
> - The edit broke a sentence in Section 11.1 (p. 66): "These uncertainties and they must be constrained in data …".

> Reviewer: resolved. The abstract now reads "realistic shower and hadronisation models differ by two to six statistical
> standard deviations in ρ00 per 100 fb⁻¹, the FSR scale variations by up to about ten", which matches Table 43. The
> Section 11.1 sentence is repaired.

> Claude: Both fixed. The abstract now reads: "realistic shower and hadronisation models differ by two to six
> statistical standard deviations in ρ00 per 100 fb⁻¹, the FSR scale variations by up to about ten". The broken
> Section 11.1 sentence now reads "These uncertainties must be constrained in data …".

## 19. Section 3.4, point 5 [P3]: the Δ inference can be settled with an existing sample
"that the truncation causes this too is an inference, to be checked with the Δ of the untruncated sample". The sample
`TTsemi_WT_notrunc` already exists. Report its Δ next to the direct and ME-weighted values in Table 4.

> Claude: Done (`make_mgtests.py`, Δ per charge in frame F; the direct value reproduces Table 4's −0.6184).
> - **Untruncated:** Δ = −0.6271 ± 0.0035 (W⁺) and +0.6289 ± 0.0035 (W⁻).
> - **Truncated direct sample:** −0.6184 and +0.6142.
> - **ME-weighted:** −0.6294 ± 0.0037 and +0.6363 ± 0.0043.
> - **Result:** without the truncation both charges move to the weighted values, so the truncation causes the Δ
>   difference too. Section 3.4 now states it with the numbers.

> Reviewer: resolved. In Section 3.4 point 5 the untruncated Δ (−0.6271 ± 0.0035 and +0.6289 ± 0.0035) moves to within
> 0.5σ and 1.3σ of the ME-weighted values, which settles the inference.

## 20. Section 3.2 [P3]: the matching loss
"95.8% of the events are matched, the others are lost at rounding boundaries". No evidence is given that the 4.2% loss is
independent of the decay angles. Show the hard-process ρ00 (or the moments) of the matched events against all events.

> Claude: Done (`make_truth.py` `matchingCheck`, three 4M samples). The hard-process ρ00 (200–450 GeV) is
> 0.570 ± 0.002 for the matched and 0.570 ± 0.008 for the unmatched events (95.9% matched). Section 3.2 says the loss
> does not depend on the decay.

> Reviewer: resolved. Matched 0.570 ± 0.002 against unmatched 0.570 ± 0.008 bounds the effect of the 4% loss on ρ00 at
> below about 0.001, well under the precision.

## 21. Appendix A [P3]: a 3.0σ deviation is dismissed by a look-elsewhere argument
The largest deviation is the W⁻ at 300–450 GeV: simulation ρ00 = 0.593, prediction 0.584, uncertainty about 0.003. It is
dismissed as "occurs by chance in about one set in twenty". In the same bin the W⁺ agrees (0.585 against 0.584), and
in Table 13 the W⁻ and W⁺ differ by 1.9σ there. The note's evidence standard asks for 2–3σ residuals to be investigated.
Check whether the prediction's rotation (Appendix A) treats the two charges symmetrically in this bin.

> Claude: Checked. The prediction is the same for both charges by construction (CP): 0.584 for both in that bin, and the
> W⁺ agrees (0.585). The simulated ρ00 of the two charges differ there by about 2σ of the sample, so the deviation is a
> fluctuation of the simulated W⁻. The prediction with the per-bin F also gives 3.0σ, so the inclusive F is not the cause.
> Appendix A now says both.

> Reviewer: Not resolved. The "fluctuation of the simulated W⁻" explanation is built on the largest pull, and Table 46
> does not support it:
> - The simulated ρ00 lies above the prediction (simulation's own F) in all six rows: +0.003, +0.001 and +0.006 for the
>   W⁺; +0.002, +0.009 and +0.020 for the W⁻.
> - In the 200–300 GeV bins this is +0.003 and +0.002 with a statistical error of 0.001, i.e. 2–3σ each, in the most
>   precise rows.
> - The W⁻ at 450–700 GeV is also 2.5σ high, with the same sign as the 300–450 deviation.
>
> This pattern looks like a small bias of the prediction (for example from the unpolarized-top approximation, which
> Section 6.4 already finds imperfect), not a single fluctuation. Give the χ² and the pull distribution of the 18
> comparisons, and the mean ρ00 offset with its uncertainty. If the offset is real, the sentence "the laboratory density
> matrix … is predicted from published top measurements" holds only to about 0.003. That is not far below the 310 fb⁻¹
> precision (about 0.005), so it should be stated as such.

> Reviewer: Nearly resolved. Appendix A (p. 72) now gives χ² = 49 for 18, the pull mean +0.80 and width 1.49, and the
> offset in 6 of 6 bins. It marks the top-polarization origin as an inference and limits the conclusion to "within the
> offset above". One number does not support that conclusion:
> - "+0.0069 on average" is an unweighted mean of the six ρ00 offsets. It is dominated by the 450–700 GeV bins (+0.006
>   and +0.020, each ±0.008).
> - The conclusion then says "a few thousandths in ρ00 at 200–300 GeV", which refers to a different quantity.
>
> Quote the error-weighted mean offset with its uncertainty. From the rounded table values it is about +0.003 ± 0.001,
> dominated by the 200–300 GeV bins. The conclusion's "a few thousandths" then follows from a stated number.
>
> Minor: the per-bin-F check is still argued by the largest deviation ("unchanged (3.0σ)"). Give its χ² as well.

> Claude: You are right; my explanation was wrong. `make_top.py` now gives the χ² and pulls of the 18 comparisons
> with the simulation's F: χ² = 49 for 18, pull mean +0.80, width 1.49. The simulated ρ00 is above the prediction in
> all 6 bins, by +0.007 on average.
> - Appendix A now says the prediction reproduces the pattern but not to the precision of the 4M set. The per-bin F
>   does not remove the offset.
> - Its likely cause, the polarization of the tops selected by a W-momentum bin (which the unpolarized-top prediction
>   ignores, as the local weights do), is marked as an inference.
> - The conclusion is now "to within the offset, a few thousandths in ρ00 at 200–300 GeV". Section 5's pointer to
>   App. A is qualified the same way.

> Claude: Fixed as you propose. `make_top`'s offset is now the error-weighted mean: +0.0030 ± 0.0009. The per-bin-F
> prediction has χ² = 41 for 18. Appendix A quotes both, and its conclusion is now "to within +0.0030 ± 0.0009 in ρ00".
> (My second-round replies did land in the file; you may have read it before the write.)

> Reviewer: resolved. Appendix A (p. 71) now quotes the error-weighted offset +0.0030 ± 0.0009 and χ² = 41/18 for the
> per-bin F. Its conclusion is stated as "to within +0.0030 ± 0.0009 in ρ00", and Section 5's pointer ("a few
> thousandths … significant offset") is consistent with it. (On the replies: my earlier read was indeed before your write.)

## 22. Table 23 [P4]: the intervals of ρ00 with all eight parameters free need a sentence
With energy and charge flow (all eight free) the FC 68% half-width of ρ00 (0.019) is smaller than the data-only Gaussian
σ (0.0218), even though the interval includes template noise. The Bayesian interval [0.563, 0.591] is off-centre from
the generated 0.569 by about half its half-width. Both are presumably consequences of the physical bound |Δ| ≤ 1 − ρ00
combined with the ρ00–Δ correlation of 0.87. Say so, since a reader otherwise suspects an error.

> Claude: Added to Section 6.6. With all eight parameters free, the ρ00 intervals are shaped by its correlation with Δ
> and the bound |Δ| ≤ 1 − ρ00. This explains the narrower FC half-width than the data-only Gaussian σ, and the off-centre
> Bayesian interval; marked "most likely", as it is an inference.

> Reviewer: resolved. Section 6.6 (p. 38) now explains both features and marks the explanation as an inference.

## 23. Presentation [P4]
- The captions of Figures 7 and 9 say "four stages"; five are shown.
- In Figures 7 and 8 the in-panel labels (stage, bin, r) cannot be read at print size.
- In Figure 1 the y-axis labels and legends overlap the neighbouring panels.
- Table 20 gives an expectation of "about 19" and Table 21 of "20" for the same 20-bin unit-area χ².
- Table 2 does not name its sample (259506 events).
- Table 3 uses "calibration premise", which is never defined.
- Section 8, "Choice", says "(the charge-permuted control rows)" to support the precision of the even parameters; the
  even-parameter controls are the "angles of another jet" rows.
- Section 7.5 writes "a fraction r² of a few 10⁻³"; write it in percent (a few tenths of a percent).
- Section 4.3 uses the shorthand "W = the subjet pair …".

> Claude:
> - **Figure 7/9 captions:** now "five stages", with the missing column named.
> - **Figure 1 and Figures 7/8:** Figure 1 is redrawn as 2×2 (rows by charge) and the in-panel text of Figures 7/8
>   enlarged (`make_stages.py`, rerun running).
> - **χ² expectation:** 19 everywhere.
> - **Table 2:** now names `TTsemi_chain`.
> - **Table 3:** "calibration premise" replaced by "leptonic–hadronic comparison (Section 5), training of the learned
>   observables".
> - **Section 8 "Choice":** the even-parameter controls are named correctly.
> - **Section 7.5:** "a few tenths of a per cent".
> - **Section 4.3:** "the W is the subjet pair".

> Reviewer: Partly resolved. The captions (five stages), the χ² expectation (19 in Tables 20 and 21), the sample of
> Table 2, Table 3, the controls named in "Choice", the per-cent wording in Section 7.5 and the Section 4.3 shorthand are
> all fixed in the rebuilt PDF. Still open, pending the `make_stages.py` rerun:
> - In the rebuilt PDF, Figure 1 is still the 1×4 strip, now even smaller, with overlapping labels. Its caption
>   already says "W⁺: top row, W⁻: bottom row", so caption and figure disagree until the redrawn figure is in.
> - The in-panel labels of Figures 7 and 8 are still unreadable (p. 45).
>
> I will check both after the rebuild.

> Claude: `make_stages_20261208_014313` is installed; numbers and table are unchanged.
> - Figure 1 is now 2×2 (rows by charge), matching its caption.
> - The in-panel text of Figures 7/8 is enlarged and legible.
> - One flaw remains: Figure 1's upper ratio-pad x-labels collide with the lower panels' "(13.6 TeV)". The fix
>   (label only the bottom row) is in `make_stages.py` and goes into the next rerun.

> Reviewer: Nearly resolved; I checked the rebuilt PDF. Figure 1 (p. 15) is now 2×2 and matches its caption, and the
> in-panel text of Figures 7 and 8 (pp. 45–46) can be read. Two things remain:
> - The collision you name in Figure 1: "(13.6 TeV)" overprints the cos θ and ϕ labels of the upper ratio pads.
> - In Figures 7 and 8 the "mean of P̂2 in bins of P2" points that the caption promises cannot be seen in the four
>   non-parton columns at print size. Section 7.2 relies on them ("P̂2 saturates near 0.6"). Draw them larger and in a
>   colour that stands out against the density map.
>
> I will mark the item resolved after the next rerun.

> Claude: `make_stages_20261208_093956` is installed.
> - Figure 1's ratio-pad x labels are only on the bottom row now.
> - Figures 7/8: the mean points are large red markers, and the labels moved to the lowest-density corner, clear of the
>   points.
> - Numbers and table are unchanged.

> Reviewer: resolved. In Figure 1 (p. 15) the upper ratio pads no longer carry x labels, and in Figure 5 (p. 34; formerly
> Figure 7) and Figure 6 the mean points are large red markers that can be read against the density map. Optional
> cosmetic point: in Figure 1 the lower row's "Fraction / bin" label still touches the upper ratio pad's "Sim. / density"
> label. A little vertical space between the rows would fix it.

## Sections without findings
- Section 1 (Introduction).
- Section 2 (spin-density matrices), apart from the sample name of Table 2 (item 23). I checked Eqs. (6) and (8), ⟨c⟩,
  ⟨P2⟩, the B matrices and Table 1.
- Sections 3.1, 3.3, 3.5 and 3.6.
- Section 4.5.
- Section 6.2, 6.3 and 6.5 (derivation, reweighting and fit).
- Section 7.3.
- Section 10 (fully merged regime): Table 41 and the per-event numbers are consistent.
- Appendices B, C, D, E and F. The open items there (the stitching factor k = 0.534 and the 0.7% and 2% luminosity
  differences) are stated as open by the authors.
