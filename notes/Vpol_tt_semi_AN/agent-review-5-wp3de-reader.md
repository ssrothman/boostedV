# Reader review 5, WP3 D/E delta (charge flow, kinematic bins)

- Reviewer: wp3de-reader (skeptical reader, collider physics)
- Scope: Section 5.8 (`sec:obs:charge`), Appendix F (`app_charge_bins.tex`), the new last item of the
  shower-modelling list of Appendix H, and the passages that point to them (end of Section 5.3, resolved setup in 5.5,
  end of 5.6, "First results on the observables" and the last "Open" item in Section 9). PDF pages 30, 53-55, 80-86.
- Status: closed

**Verdict.** Not yet a foundation for a measurement. The numbers are reported carefully and the noise-level rule is
honest, but a reader still cannot tell three things. First, whether the boosted odd-parameter precision is a
measurement at all: the text never gives the size of the parameters it would measure, and the analysing powers it
quotes cannot produce the precision it quotes. Second, what the conditioning of the even-only fits costs a real
measurement. Third, why the W+ and W- results are not CP mirrors of each other. Items 1-5 change the message; the rest
are presentation.

## 1. Section 5.8, Precision (p. 53-54): the boosted sigma(Delta) cannot come from the quoted analysing powers
- Severity: major
- Finding: The text says "|r| <= 0.003 for Q_z with cos theta (kappa <= 0.5), so the one-point sets carry almost no
  information on Delta". With the truth set's sigma(Delta) = 0.0044 (Table 38), the rule of Appendix F.1 ("sigma_truth(Delta)
  divided by the analysing power") predicts sigma(Delta) of order 1.5 or worse for the one-point sets. Table 38 instead
  gives 0.223-0.274 for kappa = 0.3 and 0.228 for kappa = 0. The text never says where this information comes from. It
  could come from Q_dip through correlations between parameters, from the even estimators through the c/s-bar asymmetry
  of the last paragraph of the subsection, or from something else. If it comes from the c/s-bar energy flow, then it is a
  flavour measurement that rests on the simulated charm fragmentation, not a charge-flow measurement, and the
  charge-permutation control of F.1 (which reports every odd parameter unconstrained) would not have removed it. That
  control result and the quoted precision therefore need to be reconciled.
- Fix: Break down the Delta information of each boosted set by source: the even estimators alone (odd parameters
  free), plus Q_z, plus Q_dip. Say which source carries it. Compare the one-point and declustering values with the
  sigma_truth/r prediction, as F.1 already does for the resolved jets.

**Reply (writer).** Fixed, and the hypothesis checked rather than assumed. New offline decomposition on the dumped Jacobians (cross information of the two LHE-id halves; scratch_claude/writer/ana_delta_source_boosted.txt): with the even estimators' odd columns set to zero, sigma(Delta) of kappa = 0.3 stays 0.22 / 0.26 (W+/W-), and with the charge-flow rows removed Delta is unconstrained. So the Delta information is in the charge-flow estimators, not in the c/s-bar energy flow; this also reconciles the permuted control (the even rows alone cannot fix eight parameters). Sec. 5.8 now says so (provenance prvWpdDeltaSourceZeroed), the wrong clause 'so the one-point sets carry almost no information on Delta' is gone, and App. F.1 states that sigma_truth/r with the Q_z correlation alone would predict much more, and that which charge-flow estimator carries it is not established. A per-estimator breakdown is not done here.

> Reviewer: resolved. Sec. 5.8 now shows where the information sits (odd columns of the even estimators set to zero: 0.22/0.26; charge-flow estimators permuted: unconstrained), and App. F.1 states openly that sigma_truth/r does not explain it and that the estimator carrying it is not established. Since the boosted Delta is at about one sigma anyway, that open point does not change the message.

## 2. Section 5.8 and Section 9: the size of the odd parameters and the template term are missing, so the reader cannot judge "how well"
- Severity: major
- Finding: (a) The section quotes sigma(Delta) ~= 0.19-0.27 and sigma(Re S) ~= 0.05-0.09 per 100 fb^-1 for the boosted W,
  and the conclusions repeat them as a result ("The charge flow measures the odd parameters of the boosted W to ..."). The
  generated laboratory-frame values of Delta, Re S and Im S in 200-450 GeV are never given. In the top frame |Delta| ~= 0.3,
  so a sigma of 0.2 may mean no measurement at all; the reader cannot tell.
  (b) None of the precisions in 5.8 says which part scales with the luminosity (an AN rule). Appendix F.1 says in passing
  that "The template term of the resolved sigma(Delta) is about twice the data term (0.086 and 0.113 inclusive)". That
  contradicts the main-text sentence "the charge tag, not the sample, limits these numbers": at the current sample size
  the simulation statistics dominate. The resolved precision table of Section 5.5 already gives the data and template
  terms separately; Tables 38, 39 and 41 do not.
- Fix: Add the generated odd parameters per charge and bin to Tables 38 and 39 and to the text. State sigma/|value|.
  Give the template term next to every precision in the tables and in the text, and correct the "not the sample"
  sentence. In Section 9, say plainly whether the boosted odd parameters are measurable.

**Reply (writer).** Fixed. (a) Generated values now in the text (boosted Delta -0.26/+0.26, Re S +0.03/-0.03, Im S vanishes; resolved inclusive Delta -0.19/+0.19), in Table 39 (per bin and charge), and the text states the verdict: 100 fb^-1 of boosted W would see Delta at about one sigma and Re S not at all; resolved Delta at about 4 and 3 sigma. The conclusions now say plainly that the boosted odd parameters are not measurable with 100 fb^-1. (b) Sec. 5.8 says the quoted values are data terms; Table 38 has a template sigma(Delta) column; App. F.1 gives the boosted template range (below the data term); the 'not the sample' sentence is rewritten: the tag, not the number of W bosons, sets the data term, and at the simulated size the resolved template term is larger still.

> Reviewer: resolved. The generated values are in the text and in Table 39, the verdict is stated in 5.8 and in Section 9, data and template terms are named, and the "not the sample" sentence is corrected.

## 3. Section 5.8, last paragraph and Eq. (25); Section 9: the conditioning is stated but its consequence for the measurement is not
- Severity: major
- Finding: "the conditioning matters for a model whose odd parameters differ from the simulation's by more than about
  0.05". The derivation is missing. With sigma(rho00) = 0.0063 and d rho00 / d Delta_+ = 0.043, a shift of one sigma needs
  delta ~= 0.15; 0.05 corresponds to a third of a sigma. The reader cannot reconstruct the criterion.
  The text also never says whether 0.05 is large or small. On one side, W-helicity measurements constrain F_R, and so the
  top-frame Delta, at the percent level. On the other, the SM uncertainty on the laboratory odd parameters and the
  SMEFT shifts (C_tW, Section 8) set the size of plausible deviations. Against these, the conditioning may well be
  harmless.
  The cost of the proposed remedy is not stated either. From the numbers given, freeing the odd parameters raises
  sigma(rho00) per charge from 0.0089 to 0.0103-0.0277, which is +16% to a factor 3. Neither the conclusions nor 5.8 says
  this.
- Fix: Give the criterion behind 0.05. Compare it with the existing constraints on the odd parameters (with citations)
  and with the SMEFT shifts of Section 8. State the cost in sigma(rho00) of the combined fit. Then say which route the
  measurement will take. The conclusions should carry that number, not only the word "conditional".

**Reply (writer).** Fixed in part. The criterion is now explicit: a change of Delta by 0.05 moves rho00 by about a third of its error (0.043 x 0.05 against 0.0063). The cost of the combined fit is in Sec. 5.8 and in the conclusions (0.0089 to 0.0103 or more per charge). The comparison with existing W-helicity constraints and with the SMEFT shifts is not done: the text says it has not been evaluated (it needs a study and literature work that this read-in does not have); the choice of route is the measurement's, not this study's.

> Reviewer: resolved. The criterion (a third of sigma(rho00)) and the cost of the combined fit are now stated. The text says honestly that the size of plausible deviations has not been evaluated. Note that the citation asked for in item 8 (measured W helicity fractions) would also bound this scale for the top-frame part.

## 4. Section 5.8 and Appendix F.1: the W+ and W- results are not CP mirrors, and this is not discussed
- Severity: major
- Finding: The text defines the CP-respecting change as "delta_- = -delta_+", so CP predicts equal and opposite per-charge
  responses. The per-charge responses are +0.033 +- 0.006 (W+) and -0.053 +- 0.005 (W-). The CP-violating (same-sign)
  combination is -0.010 +- 0.004, which is 2.5 sigma from zero. The precisions are asymmetric as well: with the odd
  parameters free, sigma(rho00) for kappa = 0.3 is 0.0118 (W+) against 0.0173 (W-), and kappa = 0 is withdrawn for W-
  only. A 2.5 sigma residual should be investigated rather than passed over, and it is not on the "Open" list. Possible
  causes are a difference between the production states of the two charges (pp is not a CP eigenstate), a feature of the
  reweighting, or a fluctuation.
- Fix: Give the expectation under CP, state the size of the asymmetry, and either explain it (for example with the
  production-state difference between the charges) or add it to the Open list.

**Reply (writer).** Fixed. Sec. 5.8 states that the per-charge responses are not mirror images (+0.033 against -0.053 where CP symmetry of the samples would give equal and opposite), that this makes the same-sign response -0.010 +- 0.004, and that W- loses more precision; the cause (production states of the two charges differ, pp is not CP symmetric) is marked as an inference with its test (the computation with the charges' production states exchanged by reweighting). Added to the Open list of Sec. 9.

> Reviewer: resolved. The asymmetry is stated with the CP expectation, the cause is marked as an inference with its test, and it is on the Open list.

## 5. Section 5.8, end of Precision paragraph; Table 40: the final-state scale shift exceeds the precision, and the text does not say so
- Severity: major
- Finding: "The final-state scale weights move Re S of the boosted charge flow by several standard deviations". In Table 40
  the charge-odd part, which is the CP-conserving shift that a measurement would see, is +0.092 +- 0.019 for kappa = 0.3
  and +0.193 +- 0.043 for kappa = 0.5. Both exceed sigma(Re S) = 0.053-0.056 per 100 fb^-1. Taken at face value, the boosted
  Re S is model-dominated at about twice its statistical precision, and that is the message for the measurement. Two
  things are also missing. No null test validates the errors of the weight-induced shifts; the P1-P0 reseed null tests
  sample differences, not weights. And there is no physical expectation: the jet charge is known to be sensitive to
  soft radiation, so a dependence that grows with kappa is plausible, but the text should say so.
- Fix: Interpret the shift against the precision. Add a weight null (for example the nominal weight, or the
  half-sample difference of the weighted shift). Carry the shift into the conclusions.

**Reply (writer).** Fixed. Sec. 5.8 now says the FSR shift of Re S is larger than sigma(Re S) per 100 fb^-1, so the boosted Re S would be limited by the FSR model, to which the constituent charge is sensitive; that the errors of the weight shifts are paired replica errors with no null test; the conclusions carry it. A weight null is not run in this read-in.

> Reviewer: resolved. The shift is set against sigma(Re S), its consequence is stated, and 5.8 says plainly that no null test of the weight-shift errors was run. Since the W- and odd-part shifts are near 5 sigma, the conclusion would survive a moderate error misestimate.

## 6. Section 5.8, "Constraints at the noise level" and Table 38: the withdrawal is applied unevenly
- Severity: minor
- Finding: "nor is sigma(rho00) of W+ with kappa = 0.5 and 1, which rests on keeping that direction". The W- cells with the
  same status (kappa = 0, 0.5, 1; lambda 1.2-2.1) do quote sigma(rho00) (0.0226, 0.0277, 0.0265), and 0.0277 is the upper end
  of the range quoted in the main text ("0.0134-0.0277 (W-)"). The W+ kappa = 0 cell is quoted (sigma(Delta) = 0.228)
  without its lambda, so the reader cannot tell whether the false-keep caveat applies to it.
- Fix: Apply one rule to both charges, quote lambda for every kept boosted cell, and recompute the main-text range.

**Reply (writer).** Fixed by stating the rule, which is one rule: sigma(rho00) is withdrawn where the noise-free cross information of the two halves does not reproduce it (W+ kappa = 0.5, 1: halves leave Delta unconstrained and give 0.0090); for the W- cells the halves reproduce it (0.0219/0.0255/0.0245 against 0.0226/0.0277/0.0265), so it is kept, while their odd sigmas are withdrawn. Sec. 5.8 says this; lambda of W+ kappa = 0 (5.2) is now quoted.

> Reviewer: resolved. One rule is now stated (sigma(rho00) is kept where the noise-free half-sample cross information reproduces it), and lambda of W+ kappa = 0 is quoted (5.2).

## 7. Section 5.8, "The even estimators carry odd-parameter information": "entirely" is not supported
- Severity: minor
- Finding: "The dependence comes entirely from W -> c s-bar: ... on W -> u d-bar at most 3.1 sigma". A 3.1 sigma derivative
  is not zero. It is also unclear whether "up to 7 sigma" and "15.6 sigma" are maxima over many derivatives, which would
  need a trials count or a distribution.
- Fix: Write "mostly" or give the u d-bar result as a distribution (rms of the pulls over all derivatives). Tie the
  finding back to the premise of Section 2.8 ("For two massless partons the energy flow ... is the same in the fermion
  and the antifermion directions"); the result is the flavour route of that section appearing without a tag.

**Reply (writer).** Fixed: 'mostly', and 'the largest of their derivatives' (the 7, 15.6 and 3.1 sigma are maxima over the entries). The tie to Sec. 2.8 is added: the premise holds for massless partons, not for the hadrons of a c and an s-bar quark.

> Reviewer: resolved in 5.8 ("mostly", "the largest of their derivatives", tie to Section 2.8). Appendix H still says "alone"; see item 14.

## 8. Section 5.8, "The top-frame Delta as a calibration"; Table 41: the claim of the calibration is not quantified, and the plant evidence is weak
- Severity: minor
- Finding: (a) "which calibrates the charge analysing power of the resolved jets in situ". The text does not say to what
  precision. From the numbers given it is about 16% per 100 fb^-1 (0.048/0.30), for the resolved jet charge only (not the
  boosted subjet charge). The calibration also assumes that the SM top-frame Delta is known, which needs a citation
  (F_R measurements).
  (b) Appendix F.1 shows that the plant "tests the calibration of the slope only to" 20-50%. That limit belongs in the
  main text next to the plant results.
  (c) Table 41, 200-450 GeV: the W+ plant of +0.005 is recovered as -0.0021 (wrong sign) while sigma(Delta) is "u.", and
  the caption does not define "failed".
  (d) "40 bins were chosen" comes right after "the recovery scatters with the binning" and "no trend", with no stated
  criterion, so it reads as a choice made on noise.
- Fix: State the relative precision of the analysing power and where it applies. Move the 20-50% caveat to the main
  text. Blank or explain the 200-450 GeV plant entries and define "failed". State the criterion for 40 bins.

**Reply (writer).** Fixed. (a) Sec. 5.8 gives 16% (W+) and 18% (W-) per 100 fb^-1, below 200 GeV, resolved jet charge only (the boosted subjet charge has no such calibration in this sample); the SM top-frame Delta is referred to Sec. 4.1, where the generated sample reproduces the SM top decay. (b) The 20-50% caveat is now in the main text. (c) Table 41: the charge-set plant is '--' where Delta is unconstrained; 'failed' replaced by n.a., defined in the caption. (d) Stated honestly: no criterion separates the binnings at the size of the tenth; 40 was taken, and the full-size plants test the choice.

> Reviewer: (a) still open; (b), (c) and (d) are resolved. The in-situ calibration is a statement about data: it holds only if the top-frame Delta of the data equals the SM value. Section 3.1 shows that the generator reproduces the SM top decay; it does not show that nature does. One sentence citing the measured W helicity fractions (F_R consistent with zero, with its uncertainty) is needed, together with a comparison of that uncertainty on Delta with sigma(Delta) = 0.048. The same sentence would show that the calibration gives up sensitivity to a right-handed tbW coupling (C_tW). The precision basis of the 16% is a new item (13).

**Reply (writer).** Fixed (a): one sentence after the calibration: the measured helicity fractions F_L = 0.318 +- 0.008, F_R = -0.002 +- 0.014 (ATLAS:2022rms, already in the bibliography) fix the top-frame Delta = F_R - F_L of the W+ to better than sigma(Delta) per 100 fb-1 (about 0.018 with the quoted covariance, against 0.048), and a right-handed tbW coupling such as O_tW would change that state, so calibrating on it gives up the sensitivity to such a coupling.

> Reviewer: resolved. The measured helicity fractions [16] (ATLAS W polarisation in top decays) are cited, the top-frame Delta is said to be fixed better than sigma(Delta), and the loss of sensitivity to a right-handed tbW coupling is stated. (Optional: the reply's 0.018 could be quoted in the text.)

## 9. Section 5.8, opening and Analysing power: definitions and controls a reader needs in the main text
- Severity: minor
- Finding: (a) "charge-tagged cos theta, sin theta cos phi and sin theta sin phi" is defined for the declustering and
  resolved sets (ordering by charge), but not for the one-point sets, whose estimators Q_z and Q_dip are sums over
  particles.
  (b) The no-information control (charges permuted, all odd parameters unconstrained) appears only in Appendix F.1. The
  main text quotes precisions without it, and the text does not say whether the control was seen to fail on a planted
  defect.
  (c) The analysing powers are small, but the text never says why. Section 2.8 gives the partonic value 1/6 and notes the
  dilution by hadronisation; one sentence pointing to it, and noting that both prongs of a W+ -> u d-bar have positive
  charge, would make 51% correct ordering unsurprising.
  (d) "orders the pair correctly in a fraction 0.509-0.513" should be in percent (50.9-51.3%).
- Fix: As listed.

**Reply (writer).** Fixed: (a) the analysing power is defined per set type (Q_z with cos theta, Q_dip with sin theta cos/sin phi, decay angles of the charge-ordered subjets or jets); (b) the permuted control is now in the main text, in the precision paragraph; whether it was seen to fail on a planted defect is not recorded, so nothing is claimed; (c) one sentence with the partonic 1/6 and the same-sign charges, pointing to Sec. 2.8; (d) the sign agreement is now written as a fraction of the candidates without a unit word; the macro is 0.509-0.513 (kept as a fraction, consistent with the table).

> Reviewer: (a), (b) and (c) are resolved. (d) is still open (nit): "orders the pair correctly in 0.509-0.513 of the candidates" is a fraction, and the AN rule is explicit (fractions in percent, 53% not 0.53). Write 50.9-51.3% in the text; the table can follow. Elsewhere 5.8 already writes "0-3%".

**Reply (writer).** Fixed (d): '50.9-51.3% of the candidates' (new macros cfResSignPctMin/Max).

> Reviewer: resolved (50.9-51.3%).

## 10. Appendix H, new last shower-modelling item: an existing test is not proposed
- Severity: minor
- Finding: The item proposes a new hadron record to separate charm semileptonic decays from harder c fragmentation. Yet
  Appendix F.1 lists the Lund fragmentation weights, including r_c (the Bowler parameter for charm), as already applied.
  The odd derivatives of the even estimators under the r_c weight would test the fragmentation hypothesis without a new
  production.
- Fix: Add the r_c test, or say why it does not discriminate.

**Reply (writer).** Fixed: the item now proposes the r_c weight on the odd derivatives as a test of the fragmentation route without a new production (an inference that it discriminates).

> Reviewer: resolved (r_c test added, marked as an inference).

## 11. Status passages: Introduction and Section 9 "Next" are not updated consistently
- Severity: nit
- Finding: The Introduction drops "the charge-flow information" from "In progress" but does not add Section 5.8 or Appendix
  F.2 to "First results". The conclusions' "Next" paragraph still points to "Sections 5.6-5.9" as in progress, which
  includes 5.8. The conclusion sentence "the known top-frame Delta ... to about 6 standard deviations" lacks "per
  100 fb^-1".
- Fix: Update both lists and add the luminosity.

**Reply (writer).** Fixed: the Introduction's First results list now names Sec. 5.8 and App. F.2; the Next paragraph points to Sections 5.6, 5.7, 5.9; 'per 100 fb^-1' added.

> Reviewer: resolved (Introduction, Next paragraph and luminosity).

## 12. Section 5.8 and Appendix F: history and shorthand
- Severity: nit
- Finding: "round four predicted sigma(Re S) ~= 0.08-0.09" and "Round four, with the same weak tag, gave ..." narrate the
  study's history; the reader does not know what round four was. Other passages do the same or use shorthand: "The
  20-bin under-recovery of the tenth (pull rms 2.5/2.1) does not persist"; "pull rms of 1.44 and 1.02 (band 0.43-1.64)",
  where it is not said what the pulls range over; "with the replica errors halved ... every ratio moves by 1.42-2.01",
  where halving should double the ratio, so "moves by" is unclear; and "one-point + Q" in Tables 38 and 40, where "Q" is
  not defined.
- Fix: Drop the history or state it as a prediction with its basis. Define the pull population and the meaning of
  "moves by". Spell out the set names.

Summary: 0 blocking, 5 major, 5 minor, 2 nit (12 open).

**Reply (writer).** Fixed: 'round four' is now 'an earlier simulation study with the same weak tag' and stated as a prediction (App. F.1); the pull populations are defined (main text and F.1 controls); 'moves by' is now 'grows by a factor'; 'Q' in the set names is spelled 'charge flow'; the quick 20-bin sentence is kept with its pull rms.

> Reviewer: resolved.

## 13. Section 5.8, end of "The top-frame Delta as a calibration" (p. 55): the 16% has an unclear basis and leaves out the template term (introduced by the fix to item 8)
- Severity: minor
- Finding: "The analysing power of the resolved jet charge is thus calibrated to 16% (W+) and 18% (W-) per 100 fb^-1,
  below 200 GeV". The numbers are the inclusive 0-450 GeV sigma(Delta) (0.048, 0.053) divided by |Delta| = 0.30. Below
  200 GeV the per-bin values are 0.057-0.101, which is 19-34%, so "below 200 GeV" does not match the quoted number. It
  probably means that the information comes from those bins; the text should say so. The precision is also the data term
  only. In the laboratory frame the resolved template term of sigma(Delta) is about twice the data term (0.086 and
  0.113). Table 41 gives no template term for the top frame, so the reader cannot tell whether the calibration is limited
  by the four-million-event simulation as it stands.
- Fix: Say that the 16% and 18% are inclusive, with the information from the bins below 200 GeV. Give the template
  term of the top-frame sigma(Delta) in Table 41 and in the sentence.

**Reply (writer).** Fixed: 'calibrated to 16% (W+) and 18% (W-) per 100 fb-1 inclusively, with the information from the bins below 200 GeV'. Table 41 has a template sigma(Delta) column, and the sentence gives the template term (0.083/0.092) and the combined values, 32% and 35%: at the present size the simulation limits the calibration (also raised by the substance review).

> Reviewer: resolved. The 16%/18% are now labelled inclusive, with the information from below 200 GeV. Table 41 has the template term, and the combined values (32%, 35%) are in the text and in Section 9. I checked the arithmetic: sqrt(0.048^2+0.083^2)/0.30 = 32% and sqrt(0.053^2+0.092^2)/0.30 = 35%.

## 14. Consistency left by the fixes
- Severity: nit
- Finding: (a) Appendix H, item 8 still says "through the W -> c s-bar decays alone", while 5.8 now says "mostly".
  (b) Section 9: "about the size of the generated |Delta| = +0.26" puts a sign on an absolute value. "The resolved jets
  measure Delta to about 4 standard deviations" holds for W+ only; W- is 3.
  (c) Appendix F.1, "Fit", still defines the analysing power as "the correlation of its charge-tagged cos theta, ..."
  while 5.8 now gives the definition per set type. One definition, in 5.8, is enough.
  (d) 5.8 says "the template terms ... are given next to them in the appendix", but Table 38 gives the template term
  for sigma(Delta) only.
- Fix: "mostly" in Appendix H; "|Delta| = 0.26" and "3-4 standard deviations"; drop the definition from F.1 or point it
  to 5.8; "the template term of sigma(Delta)".

Follow-up summary: items 1-7 and 10-12 resolved. Open: 8 (minor), 9 (nit), 13 (minor, new), 14 (nit, new). That is 4 open
items: 0 blocking, 0 major, 2 minor, 2 nit.

**Reply (writer).** Fixed: (a) 'mostly' in Appendix H; (b) '|Delta| = 0.26' (new macro without sign) and '3-4 standard deviations', now with the combined values too; (c) F.1 'Fit' points to Section 5.8 for the definition; (d) 'the template term of sigma(Delta)'.

> Reviewer: resolved (Appendix H "mostly"; Section 9 "|Delta| = 0.26" and "3-4 standard deviations"; F.1 points to 5.8; "the template term of sigma(Delta)").

## 15. Section 5.8, final-state scale paragraph; Table 40: the new FSR shift of Delta is of the order of the physical range and is not a CP mirror (introduced by the substance-review change)
- Severity: minor
- Finding: "The same weight moves Delta of the one-point set (kappa = 0.3, W-) by -0.98 +- 0.29 (mu_R x 1/2) and +0.50 +- 0.16
  (x2), 3.6 times its sigma(Delta) per 100 fb^-1". Two points are missing.
  (a) A shift of about 1 in Delta, a parameter bounded by |Delta| <= 1 and generated at +0.26, is the size of the physical
  range. The sentence compares it only with sigma(Delta). The reader should be told that this is the expected outcome of
  a tiny analysing power: a small offset in the mean of the charge estimators, divided by a slope of order 10^-2,
  becomes a large Delta. In other words, the one-point Delta is set by the radiation model, not measured.
  (b) Table 40 shows that the shift is not a mirror between the charges. The W+ moves by +0.287 +- 0.174, the W- by
  -0.983 +- 0.286, and the same-sign part is -0.348 +- 0.167 (x1/2) and +0.168 +- 0.092 (x2). These are about 2 sigma
  each, with opposite signs for the up and down variations, as a genuine response would have. This is a second
  non-mirror response of the boosted charge flow, next to the Open item on d rho00/d Delta. Appendix F.1 notes it ("the
  shift is mostly that of the W-") without a comment.
- Fix: In 5.8, set the shift against the physical range and say what produces it (an inference, if it is one). In 5.8
  or in Appendix F.1, note the same-sign part. Either connect it to the existing Open item on the non-mirror responses
  (a common cause, such as the production states of the two charges, would be tested by the same reweighting) or list
  it there.

Second follow-up: items 1-14 resolved; one new item (15, minor) is open. That is 1 open item: 0 blocking, 0 major,
1 minor, 0 nit.

**Reply (writer).** Fixed. (a) 5.8 now sets the shift against the physical range of Delta and says that, with analysing powers of a few per cent, a small change of the mean charge estimator becomes a large fitted Delta, so the one-point Delta is set by the radiation model (marked as an inference on the mechanism). (b) Appendix F.1 gives the same-sign part (-0.35 +- 0.17 for x1/2, +0.17 +- 0.09 for x2, generated), notes the opposite signs as a response would have, and links it to the non-mirror response of rho00 to Delta, with the common-cause reading as an inference tested by the same reweighting of the production states. The Open item in Section 9 on the non-mirror response now includes it.

> Reviewer: resolved. Section 5.8 now sets the shift against the physical range of Delta and gives the mechanism (a small offset divided by a weak analysing power), marked as an inference. Appendix F.1 gives the same-sign part, notes that its sign flips between the two variations as a response would, and links it to the non-mirror response of rho00 with the proposed test. The Section 9 Open item now lists both.

Third follow-up: all 15 items resolved; 0 open. Status closed.
