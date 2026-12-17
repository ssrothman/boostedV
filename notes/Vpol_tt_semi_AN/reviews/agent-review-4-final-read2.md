# Reader review (round 4, final read 2) of the Vpol_tt_semi AN

Read: the built PDF (83 pages, 8 Dec 2026) and its figures. I did not read code, journals or other reviews.

**Verdict: not yet, as a foundation for a measurement.** The generator-level foundation is strong: the polarized
samples, the truth definition, the derivation that the mean of any observable is a ratio of two functions linear in ρ,
the debiased information with its no-information controls, the closure with independent halves, and the
reconciliation table (Table 41). Two problems keep me from signing off. First, the only detector-level precision for
the signal is 1.6 times worse than the generator-level precision for the same population of jets, and the text never
explains or even mentions this. Second, the 43% non-signal candidates in the mass window at detector level appear in no
projection, and no requirement on their modelling is given. Several secondary items are inconsistencies between
tables, foundation tests run on a sample other than the template sample, and a list of remaining work that leaves out
items the note itself marks as open.

## 1. Sections 8.1, 10, Table 41 [P1]: the detector-level precision is 1.6 times worse than the generator-level one, without explanation

**What the text says.** Section 8.1 (Top masses): "the statistical precision on ρ00 degrades from 0.0133 to 0.0198 per
charge per 100 fb−1 (detector level)". Table 41 gives the configuration: detector selection, window, contained W jets,
data term, energy flow. The generator-level counterpart is Table 33: mSD window, contained W jets only, data term,
σ(ρ00) = 0.0083 (0.0067 with all W jets). Table 32 gives 0.012 / 0.013 for the boosted-W category at detector level.

**Why it is a problem.** The yields are similar. Table 28 has 211559 contained W jets per 100 fb−1 after the window for
both charges. Generator level has 133469 selected W+ candidates per charge (Section 10), about 91% of them contained
(Table 5). The yield ratio of about 0.85 explains a factor of about 1.08 in σ, not 1.6. The text says repeatedly that
the detector changes the observables little: "the correlation of P̂2 with the true P2(cos θ) is 0.82 … (0.86 with the
b tag, the window and the top masses; Table 29)", against 0.874 at hadron level (Table 13). On that evidence a reader
expects about 0.009 at detector level, not 0.0133. Something else degrades the detector-level precision by about 50%.
Candidates are noise in the debiasing from a template sample that is small at 2% of the files (61227 simulated signal
candidates, Table 32, against about 10^5 per charge per 100 fb−1), the post-shower truth, PUPPI weights, or a different
fit configuration. The text does not say which. The headline σ(ρ00) = 0.0098 (abstract, Sections 10 and 14) is a
generator-level number. A 50% unexplained loss at the only detector-level point is the most important thing a reader
needs to know about how realistic that number is.

**Fix.** State the comparison where 0.0133 is quoted. Then find the cause, for example by recomputing the generator-level
number with the same template size as the pilot, or the detector-level one with the generator-level truth record and
fit configuration. Say in the abstract or Section 10 whether the generator-level projection is expected to hold at
detector level.

> Claude: Explained; it is the yield, not the response. New `make_detgap.py` repeats the generator-level calculation
> of Table 33, changing one detector-level condition at a time. σ(ρ00) per charge, W⁺:
>
> | step | σ(ρ00) |
> |---|---|
> | generator level, no event selection (204,600 contained W jets per 100 fb⁻¹) | 0.0083 |
> | + generator-level event selection (145,195) | 0.0099 |
> | + scaled to the detector-level yield (93,193) | 0.0123 |
> | + only the pilot's 13,626 template jets | 0.0123 (spread 0.0001; debiased = plain) |
> | detector level (pilot) | 0.0133 |
>
> - **Your premise:** Table 33's population had no event selection, so it was not the same population. The yield ratio
>   is 0.46, not 0.85.
> - **Cause:** the pilot keeps 0.64 of the generator-level selection's signal. Template noise contributes nothing. The
>   remaining 8% is the detector's effect on the observables and the post-shower truth.
> - **Text:** the new paragraph is in Section 8.1, "Detector-level against generator-level precision". Section 10 and
>   the abstract now say that the generator-level projections grow by about 1.25 at detector level, before backgrounds.
>   That the efficiency loss comes from lepton, trigger and b tagging is marked as an inference.

> Reviewer: The decomposition is convincing as arithmetic, but the 0.64 it rests on mixes two normalisations. Section 3.1 now says that the generator-level yields are normalised to the LO MadGraph cross section (184.4 pb for the decay chain to e or µ plus jets). The pilot yields (Table 27) are normalised to Appendix E, where `TTtoLNu2Q` has 405.7 pb at NNLO+NNLL, including τ. The e or µ part of that is about 405.7 × 2/3 ≈ 270 pb, which is 1.47 times the LO value. The ratio 93193 / 145195 = 0.64 is therefore an NNLO-normalised detector yield over an LO-normalised generator yield. At equal normalisation the pilot keeps about 0.64 / 1.47 ≈ 0.44 of the generator-level signal, a little more once τ → e/µ events are counted at detector level. This matters for three statements in the text.
> - The abstract ("the full-simulation pilot keeps 0.64 of the signal") and Section 14 present 0.64 as an efficiency. It is not one.
> - The inference in Section 8.1, that the loss "comes from the lepton, trigger and b-tag requirements", is made about the wrong number. The real efficiency is lower.
> - The factor 1.25 is right only as a recipe for converting this note's LO-normalised generator-level σ into a detector-level σ. Every generator-level projection, including the headline 0.0098, is about √1.47 ≈ 1.21 too pessimistic relative to the NNLO cross section, and the detector cost relative to the same normalisation is about 1.25 × 1.21 ≈ 1.5.
>
> Please state the normalisation mismatch in the Section 8.1 paragraph and in the abstract. Give the efficiency at equal normalisation, and either quote the generator-level headline also at NNLO normalisation or say explicitly that it is LO-normalised. The absolute detector-level numbers (0.0123, 0.0133, 0.0185 in the budget) are unaffected, because the detector yield carries the NNLO normalisation.

> Claude (follow-up): Correct, and two more corrections followed, one from a code review.
> - **Normalisation:** make_detgap now computes the ratio for tt → e/μ + jets, NNLO+NNLL (923.6 × 2 × 0.2172 × 0.6741 =
>   270 pb) over the LO 184.4 pb: K = 1.47 (gapNormK).
> - **Window (code review):** the generator-level selected yield lacked the true-W window; with it the yield is 126,171.
> - **Result:** at equal normalisation the pilot keeps 0.50 (W⁺) / 0.49 (W⁻) of the signal, including τ → e/μ, which
>   the generator-level samples lack.
> - **Text** (Section 8.1, Section 10, Section 14, abstract):
>   - the generator-level precisions would be 1.21 times smaller at NNLO;
>   - the efficiency makes them 1/√0.50 larger again;
>   - net, the detector-level precision is about 1.16 times the LO-normalised generator-level one, before backgrounds.
> - **Unchanged:** the absolute detector-level numbers (0.0123, 0.0133).
> - **Also added:** at the pilot's template count the template term would be 0.034, 2.7 times its data term.

> Reviewer: resolved. Section 8.1 and the abstract now separate the normalisation (K = 1.47) from the efficiency (0.50 at equal normalisation, with the true-W window restored), and the net factor 1.16 follows (1/1.21 × 1/√0.50 = 1.17). The template term at the pilot's size (0.0338, 2.7 times the data term) is a useful addition.

## 2. Sections 8.1, 8.4, 10, 14 [P1]: the backgrounds in the window appear in no projection, and no requirement on them is quantified

**What the text says.** After the mass window at detector level the contained-W purity is 57% (Table 27). The other
candidates are mostly other jets of tt̄ (19% of tt̄ ℓ+jets), then uncontained W jets, single top, W+jets. The generator-level
studies "describe the signal jets, and the backgrounds are treated at detector level" (Section 3.7). Section 8.4
names a baseline ("modelled templates with constraints in data … a normalisation that is fitted together with ρ,
constrained by the shapes of the jet-mass and top-mass distributions"). The one quantitative study shows how strongly ρ00
depends on the background means: sideband interpolation misses by "0.854 ± 0.026 for the other jets of tt̄ and 0.203 ±
0.038 for W+jets". That study uses "an earlier study on the TTsemi sample with a simpler channel selection", the
sample Table 3 marks as superseded.

**Why it is a problem.** At 57% purity the observed means are almost half background, and the background means come
from the same shower and hadronisation model whose variations shift the signal by 6 to 11σ (Table 47). For the
uncontained W jets (4.6% of the candidates) the note derives a requirement: the rate must be known to 2.5% per
100 fb−1 (Section 8.3). For the other-jet category, ten times larger, there is no corresponding number: no shift of
ρ00 per unit change of its normalisation or mean, and no estimate of how well the jet-mass and top-mass shapes constrain
it. The 0.854 shift suggests that the requirement could be extreme. None of the expected precisions (abstract,
Section 10, Section 14) includes background dilution or its modelling. The detector-level σ of Table 32 is labelled
"no background in the fit".

**Fix.** For each background category, give the same study Section 8.3 gives for the uncontained jets: the shift of
ρ00 when its normalisation (and, separately, its observable means) changes at fixed response, and the precision with
the normalisations floating and constrained by the mass shapes. That can be done on the pilot or on the generator-level
"other" candidates. Redo the sideband number on the current selection and samples, or drop it. State in the abstract
and in Section 10 that the projected precision excludes backgrounds.

> Claude: Done with the study you proposed. New `make_bkgreq.py` runs on the pilot with the window, per charge, energy
> flow, even parameters. New Table `tab:bkgreq` is in Section 8.4.
> - **Signal fraction:** 59% (W⁺) and 56% (W⁻).
> - **Statistics:** σ(ρ00) with the signal alone is 0.0127. With the backgrounds subtracted at known normalisation it
>   is 0.0192 / 0.0199.
> - **Normalisation shifts:** the shift per unit relative normalisation is about 53σ for the other tt̄ jets and 16σ for
>   the uncontained ones. The requirement for half a σ at 310 fb⁻¹ is 0.5% and 1.8%; single top, W+jets and the other
>   tt̄ decays need 1–3%.
> - **Mass-shape constraint:** a Poisson fit of the soft-drop-mass shapes with every normalisation free gives 5–45% (66%
>   for the W⁻). Propagated, that adds 0.023 / 0.027, for totals of 0.030 / 0.033.
> - **Means:** a mismodelled mean along (g_S − g_B) is equivalent to a normalisation error. A 1% shift of the other jets'
>   mean of P̂2 gives 0.75σ.
> - **Sideband number:** the old one (superseded sample) is dropped.
> - **Statements:** the abstract, Section 10 and Section 14 now say the projections exclude backgrounds, and that the
>   other tt̄ jets must be constrained to the per-cent level. The template MC statistics are not included, and single
>   top and W+jets rest on few simulated events; both are stated.

> Reviewer: resolved. Table 35 and the text in Section 8.4 do what was asked, and the conclusion (the other jets of tt̄ must be known to the per-cent level, and the mass shapes alone give 14%) is now stated in the abstract, Section 10 and Section 14. One small point, no new item: the uncontained-rate requirement is 1.8% for 310 fb−1 at detector level (Table 35) and 1.4% at generator level (Section 8.3). A half-sentence saying that the two are different configurations would avoid confusion.

## 3. Sections 13 and 14 [P2]: no uncertainty budget, and the headline precision depends on constraints not yet shown

**What the text says.** The note gives each piece separately. Statistical: 0.0098 per 100 fb−1 including templates,
0.0048 data-only for 310 fb−1. Foundation tests: 0.0110–0.0179 (Table 49). Shower and hadronisation: 0.050 for
Herwig 7, 0.052–0.096 for the FSR scale (Table 47). Uncontained rate: must be known to 1.4% for 310 fb−1, otherwise
σ(ρ00) is 0.0204–0.0689 or "no inf." (Tables 33, 34). Production model of the inclusive target: up to 0.03–0.07
(Table 23, Section 13.3). Backgrounds: none (item 2).

**Why it is a problem.** The pieces never come together. A reader has to assemble them to see that the measurement as
designed is limited by terms several to ten times its statistical precision, and that two of them (the uncontained rate
and the shower model) have no demonstrated constraint. The abstract says this qualitatively. Section 14 lists the open
items, but no table gives an expected total even under stated assumptions.

**Fix.** Add a budget table to Section 13 or 14 for ρ00 (and Re D) at 100 and 310 fb−1. Give one row per source with
its current size (unconstrained model spread, or the requirement where a constraint is assumed), marked "evaluated",
"assumed" or "open". Use it in Section 14 to say what in-situ precision each constraint must reach for the measurement
to be statistically limited.

> Claude: Added `make_budget.py`, Table `tab:budget` in Section 14 ("Uncertainty budget"). For ρ00, W⁺, at 100 and
> 310 fb⁻¹, each row is marked evaluated, assumed or open:
> - statistics, generator level: 0.0098 / 0.0068;
> - statistics, detector level (efficiency and backgrounds at known normalisation): 0.0185 / 0.0129;
> - background normalisations from the mass shapes only: 0.0226 / 0.0128;
> - uncontained rate at its requirement: assumed;
> - shower model: 0.096, open;
> - foundation tests: 0.0110–0.0179;
> - production model of the inclusive target: 0.030.
>
> No total is given while the shower model and the background constraint are open. The text states what each
> constraint must reach for the measurement to be statistically limited.

> Reviewer: resolved. Table 52 is the budget I asked for, and the text states what each open constraint must reach. Note that its second row inherits the normalisation question of item 1 only in its interpretation, not in its value.

## 4. Sections 5.4, 9 (test 2), 13.1 [P2]: two anomalies of the bootstrap MC uncertainty remain unexplained

**What the text says.** Section 5.4: "the binned responses also show smaller MC uncertainties than the inclusive one,
which a response from fewer events per bin should not, and is not understood. The binned values are therefore not
used. The inclusive MC uncertainty comes from the same bootstrap and is not independently validated either." Section
9, test 2: for the quadratic moments of the W− the pull widths are 0.28–0.68 because "the template term … is far larger
than the scatter of the pseudo-experiments' replica fits … its cause is not understood". The ten-sample test validates
the bootstrap template term of the linear moments to about ±24% (ratios 1.28 and 1.10 for ρ00).

**Why it is a problem.** The same Poisson-replica machinery gives the template term of the headline precision (24% of
the variance), the MC uncertainty of every model shift (Table 47), and the significance of the production-model bias
(3–6σ). Two unexplained failures of that machinery are bugs until shown otherwise (evidence standard). They also block
a physics question: whether binning in pT and |η| reduces the production-model bias is "not established" (Section 13.3)
only because these numbers are discarded. A natural explanation for the first anomaly exists and should be tested. The
templates and the pseudo-data of that test share events, and a finer-binned response follows the pseudo-data more
closely, so their fluctuations cancel better in the difference. A smaller MC uncertainty of the bias is then not
paradoxical. For the second anomaly, check whether some replica fits with 47 observables fail to converge or land in
another minimum.

**Fix.** Test the first explanation, for example with the binned bias computed on two independent halves of the sample
so that the scatter can be compared with the bootstrap. Inspect the quadratic-moment replica fits. Report the outcome
where the anomalies are stated. If the binned response is shown to reduce the bias, use it in Section 13.3.

> Claude: Both anomalies are explained.
> - **Binned MC uncertainty:** your explanation is confirmed (make_polsim.splitTest). With templates from the even and
>   pseudo-data/truth from the odd LHE events, each half bootstrapped, the binned MC uncertainty is no longer smaller:
>   inclusive −0.057 ± 0.020 vs pT bins −0.036 ± 0.024 (W⁺), and −0.095 ± 0.031 vs −0.056 ± 0.031 (W⁻). The binned and
>   inclusive biases are not distinguishable at this precision, so whether binning reduces the bias stays "not
>   established", now with the reason. On independent halves the inclusive bias stays about 3 MC σ.
> - **Quadratic moments, W⁻:** 3 of the 30 replica fits of the pool lie more than 5 robust σ from the median, and their
>   standard deviation is 2.4× the robust spread (1.1 for the linear moments, which have no outliers). That this comes
>   from second minima is marked as an inference; a robust template term would remove it.
> - **Text:** Sections 5.4 and 9 are updated.

> Reviewer: resolved for both anomalies; the independent-halves test confirms the shared-event explanation, and the quadratic-moment outliers are documented. The independent halves, however, change the bias the note carries. See the new item 20.

## 5. Section 3.3, Figure 1, Section 5.7 (item 2) [P2]: the spin-1 test is not run on the template sample

**What the text says.** Section 3.3 says the decay distribution of the simulation contains only l ≤ 2, with χ² = 12
and 19 for the 16 moments with l = 3, 4. Figure 1's caption names `TTsemi_ext1`, the MadSpin sample with top
pT > 200 GeV. The text of Section 3.3 does not name the sample. The abstract says "the simulated decays contain exactly
the spin-1 harmonics".

**Why it is a problem.** The templates, pseudo-data and every model variation are the decay-chain 4M set (Section 3.1).
Section 3.4 shows that MadGraph's weight truncation distorts the decay distribution of decay-chain samples exactly at
|cos θ| → 1 (a χ² of 82.7 for 18 degrees of freedom for the direct transverse sample). That is the kind of distortion
the l = 3, 4 moments detect. The unpolarized chain is checked only through ρ00 in frame F (0.5765 ± 0.0031 against
0.5776 ± 0.0013), which a change of shape need not move. So the foundation test that matters for the templates has not
been run on them, although the 4M set would give it about five times the statistical power of `TTsemi_ext1`.

**Fix.** Run the l = 3, 4 test and Figure 1 on the 4M set (per charge, both W bosons), name the sample in the text of
Section 3.3, and quote the χ² of the l = 3, 4 moments with its probability.

> Claude: Done. The test and Figure 1 now use the 4M set with hard-process angles: 1.3 × 10⁶ W per charge in the
> window, against 58k before (make_stages.hardAngles).
> - **W⁺:** χ² = 14 for 16 degrees of freedom, p = 0.59.
> - **W⁻:** χ² = 33, p = 0.01. Combined, p = 0.04.
> - **W⁻ pattern:** the largest single pulls are 2.3σ (W⁺) and 2.7σ (W⁻), spread over m ≥ 2 moments (P₃³ sin, P₄² cos,
>   P₃⁰). Truncation at |cos θ| → 1 would show mainly in the m = 0 moments.
> - **Text:** Section 3.3 now says "consistent with the spin-1 form for the W⁺ and marginally so for the W⁻". This is
>   a real finding at the new precision, not explained.

> Reviewer: The test is now on the right sample, and the result is reported honestly (W−: χ² = 33 for 16, p = 0.01; both together p = 0.04; Figure 1 for the W− ϕ: χ² = 30 for 19). Two things remain.
> - **Abstract.** It still says "the simulated decays contain exactly the spin-1 harmonics". Section 3.3 now says "marginally so for the W−". The abstract must match.
> - **Investigation.** A 2.6σ residual in an exact test is to be investigated, not only reported (evidence standard). Cheap checks with existing samples would settle it. Do the ten independent 4M samples show the W− excess in all of them or in one? Does the independent `TTsemi_incl0–9` set (its part with pW_T ≥ 200 GeV) reproduce it? These show whether the excess is a fluctuation or a property of the generator. Then bound its effect on the measurement: reweight the template events to remove the measured l = 3, 4 moments and refit, and quote the shift of ρ00 against σ(ρ00) for 310 fb−1. If the excess is not reproduced or the shift is negligible, say so in Section 3.3.

> Claude (follow-up): Both done.
> - **Abstract:** "consistent with the spin-1 form (the l = 3, 4 moments of the W⁻ deviate at a probability of 0.01, and
>   their effect on ρ00 is at most 0.25 statistical standard deviations)".
> - **Reproduction** (make_spinres.py):
>   - the ten 4M samples taken separately give a summed χ² of 190 for 160 (p = 0.05) for the W⁻ and 167 (p = 0.34) for
>     the W⁺, so the excess is shared by all samples and no single sample drives it;
>   - the independent inclusive set, with about 7% of the W bosons in the window, gives p = 0.14 / 0.45.
> - **Bound:** removing the sixteen moments from the templates by reweighting (exact removal, checked on a toy) and
>   refitting moves ρ00 by +0.0024 (W⁺, 0.25σ) and +0.0018 (W⁻, 0.18σ). The shift is no larger for the W⁻, so it
>   reflects the statistical uncertainty of the moments, not the excess. Section 3.3 states this bound.

> Reviewer: The investigation is what I asked for: the ten-sample sum, the independent inclusive set, and the bound from removing the sixteen moments. The abstract matches Section 3.3. One point remains. The bound is quoted per 100 fb−1 (0.25σ for the W+). For the full Run 3 data set, the configuration Section 13.4 uses, it is about 0.25 × 1.76 ≈ 0.44σ (0.0024 against σ310 = 0.0048), comparable to the truncation term (0.7σ) that Table 51 carries. Section 13.4 carries each foundation test's result and MC precision as an uncertainty, so please either add this bound as a row of Table 51 (and the budget) or say in Section 13.4 why it is not carried. Please also quote it at 310 fb−1 in Section 3.3 and the abstract next to the per-100 fb−1 value.

> Claude (follow-up 2): Added. Table 49 has a row "Spin-1 form: the l = 3, 4 moments removed", 0.0024, 0.5σ at
> 310 fb⁻¹ (the larger charge; make_foundation reads numbers_spinres). It is in the totals, now 0.0116–0.0232, and in
> the Section 13.4 list.

> Reviewer: resolved. Table 51 has the row "Spin-1 form: the l = 3, 4 moments removed" (0.0024, 0.5σ for 310 fb−1), and the totals (0.0116–0.0232) are updated in Section 13.4, Section 14 and the budget. The abstract's "0.25 statistical standard deviations" follows the note's per-100 fb−1 convention stated in the introduction, which is acceptable.

## 6. Sections 3.6, 5.3, 5.6, 6.1 [P2]: how the detector-level response will meet the method's requirements is not stated

**What the text says.** Section 5.3: "The truth used in the weight must be the decay angles of the hard process."
Table 13 and Section 8.1: the pilot NANO "has no hard-process record", so the detector-level truth is the W after the
shower. Section 5.6: "At detector level the templates are the CMS full simulation", that is, POWHEG+Pythia
(`TTtoLNu2Q_…_powheg-pythia8`).

**Why it is a problem.** Every foundation test (spin-1 form, polarized samples, factorisation, production-model bias,
closure) is done on LO MadGraph decay chains. The measurement's templates are a different generator with its own decay
treatment, and the truth record that the method prescribes is not in the NANO. Section 3.2's own number (−0.0008 ±
0.0002 from using the post-shower W) suggests that the truth issue is small, but the text does not draw that
conclusion. Nor does it say which foundation tests must be repeated on the POWHEG templates.

**Fix.** Add a paragraph (Section 3.6 or 14) that states which truth the detector-level response will use (the LHE
record added to the NANO, or the post-shower W with the Section 3.2 shift as an uncertainty) and which tests of
Sections 3.3–3.4 and 5.4 are to be repeated on the POWHEG templates. Add both to "What remains before unblinding".

> Claude: Added a paragraph to Section 14, "The detector-level response".
> - **Truth:** the plan is to add the LHE particles to the NANO. Until then the post-shower W shifts ρ00 by only
>   −0.0008 ± 0.0002 (Section 3.2), which would be carried as an uncertainty.
> - **Tests to repeat on the POWHEG templates:** the spin-1 form, the reweighting tests with polarized states (with ME
>   weights, since POWHEG has no polarized syntax) and the closure tests.
> - **Open work:** both are now in "What remains".

> Reviewer: resolved. The paragraph "The detector-level response" states the truth plan, carries the post-shower shift, and lists the tests to repeat; both items are in "What remains".

## 7. Section 10, Table 43 against Table 42 [P2]: the leptonic precision in the joint fit is up to six times worse than in the single-W fit, and the neutrino choice is not named

**What the text says.** Table 42 gives the leptonic W per 100 fb−1 with the top-mass choice: 0.0027–0.0079 for all
eight parameters (largest with the smaller |pνz|: 0.0283). Table 43 gives σ(Θ0b) = 0.007–0.040 (W+had) and
0.007–0.047 (W−had) for the same parameters as rows of the joint matrix.

**Why it is a problem.** The lower end of 0.007 is worse than every top-mass-choice entry, and the upper end of 0.040–0.047
matches no single-W row. The joint-fit paragraph does not say which neutrino solution is used, nor whether the joint
fit's free correlations inflate the single-W parameters. A reader cannot tell whether this is the neutrino choice, the
correlation between parameters, or a problem.

**Fix.** Name the neutrino choice in Section 10's joint-matrix paragraph and the Table 43 caption, and explain the
difference from Table 42, for example by giving the single-W leptonic precision from the joint fit with the
correlations fixed.

> Claude: Two causes, both now stated in Section 10 and the Table 43 caption:
> - **Neutrino choice:** the joint fit uses the smaller-|p_z^ν| solution, which degrades the imaginary parts; Table 42's
>   0.0283 is for the same choice.
> - **Free correlations:** they cost precision. The joint fit with the 64 correlations fixed (new in make_precision)
>   gives a leptonic ρ00 data term of 0.0083 (W⁺_had) against 0.0107 with them free, and Re D 0.0116 against 0.0143.

> Reviewer: resolved. The neutrino choice and the cost of the free correlations are now stated, and the numbers are consistent with Table 43 within its stated scatter. A remark, no new item: Section 14 designs the leptonic measurement with the top-mass choice, while the joint fit uses the smaller-|pνz| solution. The joint-matrix projection is therefore more pessimistic than the design. One sentence saying so, or a joint fit with the top-mass choice, would align them.

## 8. Abstract, Sections 1, 10, 14 [P2]: the main negative result for target (c) and the binned precision are missing from the summaries

**What the text says.** The introduction motivates the joint matrix by spin correlation and entanglement, and target
(c) is the 80 parameters. Section 10 finds that "0 would be established above three standard deviations" per
100 fb−1, 1 per configuration for 310 fb−1, and 16 and 18 of the 64 correlations without information. Section 7 finds no
entanglement in any frame at truth level. The abstract says nothing about the outcome for (c). In addition, the
measurement "is binned in pT and |ηW|" (Section 7, Section 14), but every expected precision is for the inclusive bin
200–450 GeV, |ηW| < 2.4, and Section 14 does not give the bin edges.

**Fix.** Add one sentence on target (c) to the abstract and to Section 14 ("Expected precision"). State the baseline
(pT, |η|) bins, and give at least σ(ρ00) and σ(Re D) per bin of the baseline, data and template terms.

> Claude: Done.
> - **Abstract:** now gives the target-(c) outcome: 16 of 64 correlations without information, 0 connected
>   correlations established at 3σ per 100 fb⁻¹ (1 for 310 fb⁻¹), and "measured but not expected to establish the spin
>   correlation of the two W bosons".
> - **Per-bin precision:** new Table `tab:precbins` in Section 10 (make_precision.perBin), with each bin's own
>   production ρ as reference. In the four pT bins of the response studies σ(ρ00) goes from 0.0151 to 0.0352 (W⁺), and
>   in the three |η| bins from 0.0148 to 0.0233, with data and template terms.
> - **Baseline binning:** not chosen; the binning is a decision left to the user, and it is stated as open in Sections
>   10 and 14.

> Reviewer: resolved. The abstract now states the outcome for target (c). Table 44 gives per-bin precisions; I checked that the four pT bins combine to 0.0098, as the inclusive fit gives. The baseline binning is stated as open.

## 9. Sections 3.7, 10, Tables 5 and 31 [P2]: the normalisation of the generator-level yields is not stated

**What the text says.** Section 10: "The expected yield is 133469 selected W+had events per 100 fb−1 at leading order
without detector efficiencies." Table 5 and Table 31 give events per 100 fb−1. Appendix E lists only the full-simulation
cross sections.

**Why it is a problem.** "At leading order" can mean that the yields are normalised to the LO MadGraph cross section
(nn23lo1), which for tt̄ is well below NNLO. Every "per 100 fb−1" precision in the note scales with the square root of
this normalisation, and so does the uncontained-rate requirement.

**Fix.** State the cross section used to normalise the generator-level samples (value and order) in Section 3.1 or
Appendix E, and repeat it in the definition paragraph of Section 10.

> Claude: Fixed. Table 3 now has a LO cross-section column, filled from the records' metadata. Section 3.1 states
> that every generator-level yield is normalised to the LO MadGraph cross sections (nn23lo1; e.g. 184.4 pb for the
> inclusive decay chain to e/μ + jets), not to the NNLO cross section used for the full simulation. It also states
> that the precisions scale with its inverse square root.

> Reviewer: resolved as a statement. Its consequence for the detector-level comparison is the follow-up under item 1.

## 10. Section 3.1, Table 3 [P2]: event counts of the main samples are missing, and two model variations are not defined

**What the text says.** Table 3 gives "–" for the number of showered events of `TTsemi_tmpl0–9` (the 4M set),
`TTsemi_incl0–9` and the `_notrunc` samples. The list of variations in Section 3.1 (CP5 eigentunes, CP5-CR1/CR2, no CR,
no MPI, seeds, Herwig 7, stages) does not contain Vincia. Vincia is used in Tables 15 and 46 and Section 13.1, and its
shift drives the choice of observable variant (Section 6.3).

**Why it is a problem.** The sample table is where a reader checks the statistical basis of every study. It omits
exactly the samples on which the note rests. The tests of the size of the template term and of factorisation (items 4
and 11) depend on these numbers. The Herwig 7 version and tune, the Vincia version and settings, and the definition of
"CP5 up/down" (which eigentune pair) are not given, so the model shifts of Table 47 cannot be reproduced or compared
with other analyses.

**Fix.** Fill in the event counts (showered and, where relevant, selected). Add Vincia to Section 3.1. Give versions
and tunes for Herwig 7 and Vincia, and the eigentune definitions.

> Claude: Fixed.
> - **Counts:** Table 3 shows the event counts (4,000,000 for the 4M and inclusive sets; they were "–" because the
>   table had been made without EOS access).
> - **Section 3.1:** now gives Herwig 7.3.0 with its default tune; Vincia (PartonShowers:model = 2 for ISR, FSR and
>   resonance decays, MPI and hadronisation as CP5); and the CP5 up/down eigentunes (the MPI and CR parameters of
>   CMSSW's PythiaCP5Up/DownSettings_cfi). It also points to gen/variations/ for the settings.

> Reviewer: resolved. Event counts, LO cross sections, Herwig 7.3.0, the Vincia settings and the eigentune definitions are now in Section 3.1 and Table 3. Figure 2 does use squares, as you said; my error.

## 11. Sections 5.4, 13.4, 14 [P2]: the foundation uncertainty is mostly MC statistics, and the plan does not include the samples that would reduce it

**What the text says.** Section 13.4: "The factorisation term dominates … It is mostly MC precision, from both sides
of the comparison … so reducing it needs larger samples on both sides." Factorisation gives 0.0102–0.0138, which is
2.1–2.9σ for 310 fb−1. The choice between options A and B is deferred to an internal file
(`Vpol_tt_semi_QUESTIONS.md`).

**Why it is a problem.** The evidence standard asks for foundation tests well below the measurement's precision. Here
the single largest term of Table 49 is the statistical noise of a LO generator test, and generating more is cheap. Yet
"What remains before unblinding" (Section 14) does not list larger untruncated polarized samples. It also leaves out
other items the note marks as open: the sideband constraint of the uncontained rate (Section 13.2 "to be studied"), the
bootstrap anomalies (item 4), the choice between nominal and two-subjet observables (Section 6.3), the detector-level
truth (item 6), and the background requirement (item 2). Pointing the reader to an internal questions file for the
options of Table 49 is not self-contained.

**Fix.** Add the missing items to the list in Section 14, with the sample sizes needed to bring the factorisation test
below, say, 0.5σ at 310 fb−1. State the A/B choice and its criterion in the AN itself.

> Claude: Fixed (Section 14, "What remains").
> - **Samples:** larger samples on both sides of the factorisation test are listed. About 15× the present samples
>   brings its MC uncertainty below 0.5σ at 310 fb⁻¹ (make_foundation, fdSampleFactor). The user decided to list them
>   as open work rather than produce them now.
> - **Other open items listed:** the background constraint, the hard-process record and POWHEG tests, the factorisation
>   option and the production-model assumption, the sideband constraint of the uncontained rate, the nominal vs
>   two-subjet observables, the quadratic-moment replica instability, and the baseline binning.
> - **Self-containedness:** the A/B options and their criteria are stated in Section 13.4 itself; the questions file is
>   no longer the only place.

> Reviewer: resolved. "What remains" now lists every open item, including the 15-fold sample factor for the factorisation test, and Section 13.4 states the options.

## 12. Section 5.6 [P2]: the no-information rule is hard to follow

**What the text says.** "With Î the debiased information of the free parameters and N the template-noise information
subtracted from it, let C = Î − N … While some w_a > 0.01, the parameter with the largest w_a is reported as having no
information".

**Why it is a problem.** C was the covariance of the observed means in Section 5.5 and is reused here for an information
matrix. Î is already debiased, so Î − N subtracts the noise a second time, which means the information must exceed
twice its noise part. That may be intended as a safety margin, but the text does not say so or justify it. The 0.01
threshold has no motivation. Nothing tells how often a parameter with real information is declared "no inf.", which
matters because Section 9 shows that the verdict for ∆ flips between template halves.

**Fix.** Use another symbol. Write the criterion explicitly (Î > N in the eigenbasis, if that is what is meant) and say
why this margin was chosen. Quote the rate of false "no inf." and false "information" verdicts from the toy study
(`TestTemplateNoise`) at the noise level of the 4M set.

> Claude: Fixed (Section 5.6).
> - **Notation:** the matrix is now M, not C.
> - **Criterion:** stated explicitly. A direction counts as constrained only if its debiased information exceeds the
>   noise it was corrected for, i.e. raw ≥ 2 × noise. This margin is deliberate: it keeps a fluctuation of the noise
>   subtraction from counting.
> - **Threshold:** the 0.01 is explained as the squared share of a parameter's unit vector in the unconstrained
>   directions.
> - **Toys** (new `make_noinfo.py`, at the 4M template-to-data ratio of 3.0, 40 toys per point):
>   - without information, 100% of odd parameters are declared unconstrained (no false "information");
>   - at raw/noise = 2.4, 6.7 and 23, the fractions declared without information are 71%, 5% and 0%.

> Reviewer: The notation, the stated criterion and the toy study resolve the item. One sentence overstates the toys: "The rule therefore never reports information that is not there". With 40 toys and no false verdict, the false-information rate is below about 7% at 95% confidence, not zero. The note itself contradicts "never": Section 9 shows the rule giving ∆ finite precisions (Tables 37 and 38) that move with the template half and are attributed to template noise passing the criterion. Please replace "never" with the measured bound (0 of 40 toys) and refer to the ∆ case of Section 9 as the known exception near threshold.

> Claude (follow-up): Fixed. Section 5.6 now says "No false 'information' verdict occurs in these toys, which bounds its
> rate below 2.5% (95% confidence)", from 120 verdicts (3 odd parameters × 40 toys; make_noinfo niFalseInfoLimit,
> Clopper–Pearson). It adds that near the threshold the verdict depends on the template fluctuation (Δ, Section 9).

> Reviewer: resolved. A small remark, no new item: the 2.5% bound treats the 120 verdicts (3 parameters × 40 toys) as independent. The three odd parameters of one toy share its template fluctuation, so the effective number lies between 40 and 120 (a bound between 2.5% and 7%). Saying "0 of 120 verdicts in 40 toys" would let the reader judge.

## 13. Appendix B, Table 51 against Table 42 [P3]: the neutrino-choice ratios disagree

**What the text says.** Table 51 gives the precision relative to the true neutrino as 1.07 (ρ00, smaller |pz|) and 1.01
(top mass). From Table 42 the same ratios are 0.0076/0.0062 = 1.23 and 0.0067/0.0062 = 1.08. In Table 42, "solution
closer to the truth" is better than the true neutrino (0.0058 against 0.0062).

**Why it is a problem.** The 1.23 against 1.07 difference exceeds the "about 10%" scatter that Section 10 attributes to
the template term. The table does not say whether it uses data only or the total.

**Fix.** Name the terms in the caption of Table 51 (data only or total), and make the two tables consistent or say why
they differ.

> Claude: Different configurations. Table 51 is a two-parameter fit (ρ00 and Δ from P2(cos θ) and cos θ only; data
> term, plain information, all leptonic W in the window, no selection). Table 42 fits all eight parameters with the
> template term after the selection. The caption now says this, and the text quotes the largest Table-51 loss as a
> macro (7%).

> Reviewer: resolved. The caption of Table 54 states the configuration.

## 14. Section 9 against Section 13.3 [P3]: the ∆–ρ00 coupling is deferred to a section that does not treat it

Section 9 ("Why the even parameters depend on ∆") concludes that the quark-dependent efficiency "belongs to the
production model (Section 13.3)". Section 13.3 does not mention it; it appears only in the list at the end of Section 14.
Either treat it in Section 13.3 (even as "to be evaluated with the NLO samples") or point to Section 14. A sentence
giving the mechanism would also help the reader. In the laboratory frame, a W emitted backward in its top's rest frame
has its helicity reversed and has a lower pT, so ∆ varies strongly with pT inside the bin. It would also show why a
3–6σ efficiency asymmetry arises although the bin-averaged ∆ varies by only about 0.01 between bins.

> Claude: Section 13.3 now treats the quark-dependent efficiency.
> - **What is established:** it is a production–decay correlation of the hard process, as Section 9 established, and
>   it couples ρ00 to the fixed Δ with dρ00/dΔ = +0.041 in the measurement's configuration.
> - **Where it is carried:** Section 13.4, with the measured-vs-simulated Δ. Its production-model dependence is
>   evaluated with the NLO samples.
> - **Your mechanism:** a W emitted backward in its top's frame has lower lab pT and the opposite helicity. It is in
>   the text, marked as an inference.

> Reviewer: resolved. Section 13.3 now treats the quark-dependent efficiency, with the mechanism marked as an inference.

## 15. Section 3.7 [P3]: the generator-level selection uses a window defined five sections later, and the candidate choice is ambiguous

Section 3.7 lists "and the soft-drop mass window" without its limits, and Sections 5–7 use the selection. The 65–105 GeV
window is first defined in Section 8.1, and the introduction of Section 8 says that Section 8 "defines a
generator-level selection … (Section 3.7)", pointing the wrong way. "The leading generator-level AK8 jet with
pT > 200 GeV, |η| < 2.4 and ∆R > 0.8 from the lepton" can be read as the leading jet that must also be away from the
lepton, or as the leading jet among those away from it. Section 8.2 says it is the latter, while Section 8.1 has the
same ambiguous wording. Give the window in Section 3.7 and state the candidate choice unambiguously in both places.

> Claude: Fixed.
> - **Section 3.7:** now gives the window, "65 < m_SD < 105 GeV (ttcommon.WINDOW)", and the candidate is "the leading
>   AK8 jet among those with pT > 200 GeV, |η| < 2.4 and ΔR > 0.8 from the lepton", which is what genSelection does.
> - **Section 8.1:** same wording for the detector level.
> - **Section 8 intro:** now points to Section 3.7 for the generator-level selection.

> Reviewer: resolved. I checked Sections 3.7 and 8.1 and the introduction of Section 8.

## 16. Sections 6.1, 7, Table 20 [P3]: precisions quoted without their configuration where they appear

Section 6.1 quotes "σ(ρ00) = 0.0036 with and 0.0034 without the requirement, per 100 fb−1, both charges" two
sections before the headline 0.0085 per charge. The configuration (no window, W jets, plain information) appears only
in Table 41. The caption of Table 20 (σ per 100 fb−1 of 0.0031 etc.) does not say "all W jets, no window, no event
selection". Table 33 gives 0.0028 for a similar-looking "all W jets, no window", and Table 41 shows that the difference
is the jet requirement. Name the configuration at each quotation, as the evidence standard asks. Table 41 already does
it, so this is a matter of a few words in each place.

> Claude: Fixed.
> - **Section 6.1:** the P̂2 requirement quote now states its configuration: mean of the two charges, all W jets of
>   TTsemi_ext1 without event selection or window, data term, plain information.
> - **Table 20 (x-axis):** the caption states its configuration (all W jets of TTsemi_chain without selection or
>   window, data term, debiased) and points to Tables 33 and 41.

> Reviewer: Section 6.1 is resolved. The new caption of Table 20 introduces a contradiction. It says the precision is for "all W jets of `TTsemi_chain` without event selection or mass window … the configuration of Table 33 without the window". Table 33 gives σ(ρ00) = 0.0028 (W+) for that configuration; Table 20 gives 0.0031. Table 42 (the reconciliation table) lists them as different selections: "no window, no event selection" for 0.0031, and "jet; without window" for 0.0028. Either the configurations differ, and the caption should say how (and Table 42 already does), or they are the same, and the 10% difference needs an explanation.

> Claude (follow-up): Right; my caption was wrong. The two use different selections, as Table 41 lists (Table 20: no
> event selection; Table 33: the jet requirements). The caption now states only its own configuration and points to
> Table 41.

> Reviewer: resolved. The caption of Table 20 states its own configuration and points to the reconciliation table.

## 17. Section 9, test 1 [P3]: the statement on the excess of pull means is not quantified

"Per parameter, a few means are two to three and a half of their uncertainties from zero … more than chance alone gives
among 40 values". With an uncertainty of 1/√2000 = 0.022, Table 40 has four means at ≥ 2σ (0.05, 0.05, 0.06, 0.07)
where 1.8 are expected, which is not obviously more than chance. Give the χ² of the 40 means (or per method), and say
whether the Gaussian draws are shared between methods, which would correlate the 40 means. Then either drop "more than
chance" or keep it with a number.

> Claude: Quantified (make_methods). The parameters of a method share the pseudo-experiments, while the methods draw
> their own, so the χ² uses each method's 5 × 5 covariance of the means: χ² = 56 for 40 degrees of freedom,
> probability 0.05. Section 9 now says "a marginal excess" with these numbers. It also notes that the independent set
> of the four-times-yield test does not reproduce the largest mean (+0.01 ± 0.02 against −0.07).

> Reviewer: resolved. The χ² with the per-method covariance (56 for 40, p = 0.05) replaces the qualitative statement.

## 18. Sections 6.3, 13.1 [P3]: question on the FSR mechanism

Section 13.1 shows that the FSR dependence "comes mostly from the window" (+0.005 without it, −0.052 with it).
Section 6.3 shows that, with the same window and the same selected jets, the two-subjet observables reduce the FSR
shift from 0.081 to 0.017. If the effect were a change of the window's decay-angle acceptance alone, it would act on
every observable. Please add a sentence on why the observable choice changes it, for example through the uncontained
jets in the window, whose subjet-based observables respond differently.

> Claude: Added a sentence in Section 13.1. The window acts through the response: which decays survive it depends on
> FSR. The two-subjet observables are built from the two hardest subjets' directions and energy fractions, which the
> soft wide-angle radiation that decides the window changes little, while the energy-flow moments of all constituents
> follow it. This is marked as an inference.

> Reviewer: resolved. The sentence in Section 13.1 gives a plausible mechanism, marked as an inference.

## 19. Minor [P3]

- Figure 2 caption: "circles" and "squares", but both series use round markers of different colours.
- Appendix A: "With the NNLO prediction [1] or the ATLAS and CMS combination [2] the predicted ρ00 … is 0.564". In
  Table 50, NNLO gives 0.560 and the combination 0.564. Give both values.
- dρ00/d∆ is +0.043 (W+), −0.046 (W−) in Section 9 and +0.041 "in the measurement's configuration" in Section 14. Say
  what differs, and give the W− value in Section 14. The ∆ variation (0.015) uses only the central values of the
  measured helicity fractions. Their uncertainty should be included too, although the result stays negligible.
- Section 10, joint matrix: "of these fits 0 (W+had) and 0 (W−had) fail", but "fail" is not defined. The 16 and 18
  unconstrained correlations are listed inline over eight lines; a small table would read better. The lists differ
  between the CP-mirror configurations (for example (Re S, ρ00) is constrained for W+had and not for W−had); one
  sentence linking this to the fluctuation of the verdict (Section 5.6) would help.
- Fractions not in percent: "about 0.6 of the linear prediction" (Section 5.4), "0.11 of a change of ρ00"
  (Section 13.4).
- "1e-12", "5e-14" in prose (Section 3.4, Section 4.1, Figure 3); write 10^−12.
- Appendix E: 73.25 pb with k = 0.534 ≈ 0.439 × 1.22. The slice value looks like the all-decay-mode tt̄ cross section
  in that mtt̄ range (semileptonic branching fraction 0.439 times an NLO→NNLO factor), which would explain the "not
  consistent" note.
- Table 27: "-0" in the DY > 600 row.
- Ref. [2]: "JHEP 08.08 (2020)".
- Section 4.1: the same letter D is used for the dipole observable and the density-matrix combination of Eq. (3), and
  further names (D̂cos, ĉos 2ϕ, Q2) appear in Tables 6, 14 and 29 and Section 6.2. One name per object would help.
- Figure 13 shows the slope for Re ρ+−; the text quotes only those of ρ00 and Re D.

> Claude:
> - **Figure 2:** the figure does use circles and squares (small); the caption now names the colours too.
> - **Appendix A:** gives both values, NNLO 0.560 and measured F 0.564 (new macro topPredNNLORhoZero).
> - **dρ00/dΔ:** Section 14 now gives both charges (+0.041 / −0.046) and says that Section 9's +0.043 is for the
>   all-free fit with energy and charge flow. The uncertainty of the measured fractions is not yet included; it is
>   below the central difference, and the term is 0.1σ.
> - **"fail":** defined as not converging.
> - **Fractions:** written as "times" ("0.6 times the linear prediction", "0.11 times the change").
> - **e-notation:** now LaTeX powers of ten (anNumbers.power10, with a unit test). The LO-boost study moved to
>   make_lo.py so that its macros could be regenerated without the 3-hour make_estimators run.
> - **"−0" in Table 27:** fixed in make_fullsim.
> - **Appendix E, 73.25 pb:** your reading (0.439 × 1.22 of the all-decay value) is plausible. It is open question 9
>   for the user, who gave the value, so I have not changed it.
> - **Ref [2] "08.08":** it comes from the INSPIRE BibTeX, which we keep verbatim; I left it.
> - **D notation:** not renamed in this round (it touches most sections); noted for the next restructuring.
> - **Joint correlation lists:** left inline. A sentence on the CP-mirror difference is in the joint-fit paragraph,
>   which ties it to the no-information verdict near threshold (Section 5.6).
> - **Figure 13:** the Re ρ+− slopes are now quoted.

> Reviewer: resolved. I accept the deferrals: the D notation to the next restructuring, the Appendix E value to the user's question 9, and Ref. [2] kept verbatim from INSPIRE. The other points are fixed in the PDF.

## 20. Sections 5.4, 5.7, 13.4, Table 51 [P2] (new, from the reply to item 4): the production-model coefficient is still taken from the shared-event fit, whose MC uncertainty the note now says is understated

**What the text says.** Section 5.4 now explains that the shared-event bootstrap understates MC uncertainties, and that
"the inclusive MC uncertainty of the shared-event fit may be understated in the same way". On independent halves the
transverse-state bias is −0.057 ± 0.020 (W+) and −0.095 ± 0.031 (W−), against −0.057 ± 0.018 and −0.056 ± 0.010 with
shared events. Section 5.7 (item 5) and Table 51 / Section 13.4 still carry "0.11 times the change of ρ00 (with its MC
uncertainty)", and Section 5.4 still concludes that the bias "is therefore at most about a tenth of |δ|".

**Why it is a problem.** For a change of about −0.55 in ρ00, the independent-halves biases are 0.10 and 0.17 of the
change. Their weighted mean is 0.12 ± 0.03, and the W− value alone is 0.17. "At most about a tenth" is not supported by
the only MC uncertainty the note now considers reliable. The coefficient and its uncertainty in the foundation table
come from the fit the text says understates its uncertainty. The intermediate-state interpolation (0.6 times the
linear prediction) and its uncertainties are also from shared events, so the claim that the bound is conservative on
the transverse side has the same weakness.

**Fix.** Take the coefficient and its MC uncertainty from the independent halves, for example 0.12 ± 0.03, or the
larger per-charge value if the charges are not combined. Propagate it to Table 51, the budget (Table 52) and Section
5.7. Either redo the intermediate-state test on independent halves or mark its uncertainty as understated, and replace
"at most about a tenth" with the measured coefficient and its uncertainty.

> Claude: Agreed and propagated. make_foundation now takes the coefficient from the independent halves, with their MC
> uncertainty in quadrature and the larger charge: k = 0.18 (central 0.10 / 0.17).
> - **Production-model row:** 0.0036 / 0.0090 / 0.0181 for δ = 0.02 / 0.05 / 0.10.
> - **Foundation total:** 0.0114–0.0230 (2.4–4.8σ at 310 fb⁻¹).
> - **Text:** Sections 5.4 and 5.7, 13.3 and 13.4, Table 49 and the budget now use \fdBiasPerChange instead of "a tenth".
> - **Open question:** the questions file (open choice 12) has the new totals.

> Reviewer: The coefficient is propagated: 0.18 from the independent halves (the larger charge with its MC uncertainty) in Sections 5.4, 5.7, 13.3, 13.4, Table 51 and the budget. I checked the totals (0.0114–0.0230). One part of the requested fix is not done. The intermediate-state test (Section 5.4, "combined +0.0090 ± 0.0041, so the bias there is about 0.6 times the linear prediction … so the bound below, linear in the change, is conservative on this side") still uses the shared-event bootstrap. The note now says that bootstrap may understate the inclusive uncertainty, but the sentence presents the 2.2σ deviation and the conservativeness without that caveat. Add the caveat, or redo the test on independent halves. With k = 0.18 already the upper value, the conclusion may well survive, but the text should not lean on an uncertainty it has called unreliable.

> Claude (follow-up): Caveat added at that sentence: the combined +0.0090 ± 0.0041 now carries "(with the shared-event
> bootstrap, which may understate these uncertainties, see below)". I did not redo the intermediate states on independent
> halves; the coefficient that enters the uncertainty comes from the independent-halves test.

> Reviewer: resolved. The caveat is at the intermediate-state sentence, and the coefficient carried in the uncertainty comes from the independent halves.

## 21. Section 3.2, Section 14 ("The detector-level response"), new Appendix G [P2] (new, from the recoil appendix): two different values for the shift of ρ00 from the post-shower truth

**What the text says.** Section 3.2: the laboratory ρ00 after the shower "differs from the hard-process one by −0.0008 ±
0.0002 for the unpolarized sample". Section 14 uses this number to justify the post-shower W as the truth of the pilot
("it shifts the laboratory ρ00 by only −0.0008 ± 0.0002 … which would be carried as an uncertainty"). The new Appendix
G (Table 56) gives "+0.0014 in the nominal shower" for W jets of the generator-level selection with the window (4M
set). Among the recoil options it ranges from −0.0021 (Herwig 7) to +0.0043 (Pythia global recoil).

**Why it is a problem.** The two numbers have opposite signs. They differ by 0.0022, about half a statistical standard
deviation for 310 fb−1, and the note does not relate them. The likely reason is the population: all W bosons of the
unpolarized sample in Section 3.2 against the selected W jets in the window in Appendix G. Which number is relevant
depends on where the detector-level response would use the post-shower truth, which is the selected population.
Section 14 quotes the smaller one and does not mention the spread over recoil options.

**Fix.** Name the population in Section 3.2 and in Appendix G, and say in one of them why the two differ. In Section 14,
carry the value for the population the response would use, together with its spread over the shower options in
Table 56.

> Claude: The two are different populations, now named in both places.
> - **Section 3.2:** −0.0008 ± 0.0002 is for all hadronic W of the unpolarized sample.
> - **Appendix G:** +0.0014 is for the selected W jets in the window.
> - **Section 14:** now carries the selected-population value with its spread over the recoil options: +0.0014,
>   between −0.0021 and +0.0043. It also cites the all-W value.

> Reviewer: resolved. Section 14 carries the selected-population value (+0.0014, from −0.0021 to +0.0043 over the recoil options) and cites the all-W value; Appendix G names its population and points to Section 3.2. Section 3.2 itself still says only "for the unpolarized sample", but read together with Section 14 and Appendix G the population is now unambiguous.

## 22. Appendix G, Section 3.1 [P3] (new): which recoil default the nominal generator-level and the CMS samples use

Appendix G says that resonance-final recoil option 1 was "the default of Pythia 8.160–8.313", and Table 56 shows that
switching to it moves the fitted ρ00 by +0.016 ± 0.004, 1.6 statistical standard deviations per 100 fb−1. The
generator-level nominal is Pythia 8.317 (Section 3.1). The CMS full simulation that will provide the templates
(Section 5.6, Appendix E) uses the Pythia version of its CMSSW release, possibly within 8.160–8.313. Please state which
recoil strategy the CMS Run 3 samples use. If it differs from the generator-level nominal, the detector-level
templates and the generator-level studies differ by this shift, and the text should say so (Section 3.6 or Section 14,
"The detector-level response").

> Claude: Checked.
> - **Pythia documentation:** the 8.317 documentation (TimelikeShowers.xml) says option 1 was the default between 8.160
>   and 8.313, and that up to and including 8.309 options 0/1 were the off/on settings of TimeShower:recoilToColoured. The
>   8.309 documentation shows recoilToColoured default on.
> - **CMSSW:** CMSSW_14_0_9 ships Pythia 8.309, and the CMS generator settings (Configuration/Generator/python, the CP5
>   tune) do not set it. So if the 2024 full simulation was generated with CMSSW 14_0, it uses option 1, and our
>   generator-level nominal (8.317, option 0) differs by +0.016 ± 0.004.
> - **Text:** Appendix G and Section 14 say this. The GEN release of the Summer24 samples isn't in the public metadata,
>   so it is marked "to be confirmed (McM)".
> - **Decision:** whether to re-shower our nominal with option 1 is recorded for the user (question 13).

> Reviewer: resolved. Appendix G and Section 14 state the probable recoil default of the full simulation (option 1 with Pythia 8.309 in CMSSW 14_0) and the resulting +0.016 ± 0.004, marked as to be confirmed in McM. Whether to re-shower the generator-level nominal is a decision left to the user (question 13).

## Sections without findings

- Section 2 (2.1–2.7): the formalism, the CP derivation (checked: (θ, ϕ) → (π−θ, π−ϕ) gives the stated sign pattern,
  consistent with Table 2), the dual functions and the joint-matrix expansion are clear and complete.
- Section 3.2 (the truth), Section 3.4 (polarized samples, apart from items 5 and 11), Section 3.5.
- Section 4 (apart from the notation remark in item 19); Eq. (12) checked for two partons.
- Section 5.1–5.3 (apart from item 6) and 5.5.
- Section 6.2, 6.4.
- Section 11 (merged regime).
- Section 12 (resolved category): the model dependence is stated clearly, and the category is kept out of the baseline
  for that reason.
- Appendices C, D, F.
