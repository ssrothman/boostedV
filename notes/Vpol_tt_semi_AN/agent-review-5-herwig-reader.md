# Reader pass (round 5): the Herwig recoil-map passages

Reviewer: an-reader-herwig. I read as an outside CMS physicist who knows parton showers, Herwig's angular-ordered and
dipole showers, and W polarisation in top decays. I read the built PDF (`Vpol_tt_semi_AN.pdf`, pp. 32-33, 66, 78-80,
95) and the sources: Section 5.4 (`sec_observables.tex`, "The recoil maps of Herwig" and "One prediction failed"),
Appendix F items HW8, HW12, HW13 and their summary-table rows, the Herwig sentences of Appendix D (`app_literature.tex`,
Sections D.4 and D.5), the *Open* list of Section 9, and the Herwig dipole entry of Appendix G. To check consistency I
also read Section 2.2 (frames), Section 4.3-4.4 (showers, truth levels), the end of Appendix E (`app_generation.tex`,
"The showers of tier 1"), the top-frame floor paragraph of Section 5.6, and `numbers_herwigdipole.tex`,
`sr_table_truth.tex`.

**Verdict: not yet.** The per-event finding (H0 keeps the hard-process polar angle in the top frame, H1 keeps it in the
laboratory helicity frame) is clear and well supported, and it is a useful result. The text built on it is not yet
convincing. The failed-prediction paragraph and HW12 state the cause as a fact ("The difference lies in the
production shower's recoil of the top"). Yet the mechanism is never explained, the variable that carries it (the
"production tilt") is never defined, and the reweighting that is the only evidence has no control and no quoted
residual. Several terms the reader needs are not defined in these passages: "decay parts", "constituent reshuffle",
"floor", "−Δφ_W", and "the two dipole configurations". The H1 map itself is described only by what it keeps, and the
stated azimuth rule does not follow from either description of the map that the note gives. Two items are marked
"explained" while Appendices E and G and the items themselves name untested parts. Items 1-4 are major, 5-13 minor,
14-16 nits.

## 1. Section 5.4 and HW12: the cause of the failed prediction is asserted, not shown

- Severity: major
- Status: answered
- Location: Section 5.4, "One prediction failed", last four sentences; HW12 *Cause*; Appendix D.5, "its size differs
  from the prediction of the earlier samples through the production shower's recoil of the top, item HW12".
- Problem:
  1. The sentence "The difference lies in the production shower's recoil of the top." is stated as a fact. It is an
     inference from a single reweighting, and it is not marked as one.
  2. The mechanism is not explained anywhere. A shower expert's first question is why a recoil of the *top* in the
     production shower should change the *top-frame* decay angle at all. If the top's decay system were moved with the
     top by one Lorentz transformation, the top-frame angle would be invariant, and that is what H0 does. The text has
     to say how H1 moves the decay products when the top recoils. My guess is that the W decay products follow a map
     keyed to the W's laboratory momentum rather than to the top's. That is why a tilted top changes the top-frame
     angle. The reader should not have to guess.
  3. "production tilt" is not defined (Section 5.4, HW12, Appendix G). I cannot tell whether it is the angle between
     the top directions at levels (i) and (ii), the same for the W, or a transverse kick. Its distribution in the two
     samples is not shown, so "widens the tilt" is unsupported.
  4. The reweighting moves the H1 change from −0.00937 ± 0.00016 to −0.00893 ± 0.00015, against −0.00871 ± 0.00017. It
     closes about two thirds of the gap: from −2.8σ to −1.0σ, my arithmetic. Neither the residual nor its pull is quoted.
  5. The reweighting is in three variables at once: pT(W_ℓ), tilt and level-(i) angle. The level-(i) angle and pT(W_ℓ)
     differ between the samples for reasons that have nothing to do with the shower. The round-four samples are
     MadGraph decay-chain samples with pT(W_had) > 180 GeV, carry the MG1 artifact, and have another b mass. The text
     does not show which variable does the work. If most of the closure comes from the level-(i) angle or from
     pT(W_ℓ), the conclusion about the production recoil does not follow.
  6. There is no control for the reweighting itself: a reweighting of H1 to its own distributions, or of H0, where the
     top-frame change should stay near zero whatever the tilt.
- Fix:
  1. Define the tilt, with its frame, where it is first used.
  2. Add two sentences on why the production recoil enters H1's top-frame angle and not H0's.
  3. Show the tilt distributions of the two samples, or at least their widths.
  4. Quote the residual after the reweighting and its pull.
  5. Give the one-variable reweightings, at least tilt alone.
  6. Add a control: H0 reweighted the same way, or H1 reweighted to itself.
  7. Mark the attribution as an inference until the variable that closes the gap is isolated. Change Appendix D.5
     accordingly.

**Reply (writer).** Fixed in 5.4 (new paragraph after "One prediction failed") and HW12. (a) Mechanism: H1's map carries the W's decay with the W, not with the top. When the production shower moves the top, the top-frame angle therefore changes by the tilt. H0 keeps the top-frame angle by construction, so it has no such change. (b) Tilt defined: the angle, in the W rest frame, between the old top direction and the new one carried back by the W's map. (c) Residual quoted: the gap of −0.00066 ± 0.00023 (2.8σ) closes to −0.00021 ± 0.00023. (d) Single-variable control added: reweighting to (pT, tilt) alone gives −0.00877 ± 0.00015, and the control without the tilt, (pT, cos²θ(i)), leaves −0.00945 ± 0.00016 (3.2σ). The change also falls with pT(W_ℓ) as the tilt narrows (−0.0448 at 0-50 GeV, tilt rms 0.43; −0.0018 at 180-300 GeV, tilt rms 0.07). The attribution is marked as an inference from reweightings in 5.4, HW12, App. D and App. E.

> Reviewer: resolved. The tilt is defined. The mechanism (the W's laboratory map carries the decay with the W, not with the top, and the two level-by-level maps are not one transformation of the chain) is clear. The residual is quoted (0.9σ). The no-tilt control leaves 3.2σ while (pT, tilt) alone closes the gap, and the attribution is marked as an inference everywhere I looked (5.4, HW12, D.5, E). Optional, not blocking: a change of ρ00 that is second order in the tilt predicts the ratio (0.173/0.166)² ≈ 1.09. That ratio times the round-four production part, −0.00855, gives −0.0093, against H1's −0.00919. One sentence would turn the reweighting into a prediction. Give the unit of the tilt rms (rad).

## 2. Section 5.4 and HW12: the terms of the b-mass argument are undefined, and the floor values look odd

- Severity: major
- Status: answered
- Location: Section 5.4, "The $b$ mass is not the cause: the decay parts of the two samples are equal (...), and the
  constituent reshuffle changes the top-frame ρ00 by at most 2 × 10⁻⁵"; HW12 *Evidence*.
- Problem:
  1. The main text never says that the two samples have different b masses. That is only in HW12: 4.7 GeV in round
     four, 4.18 GeV in H1. So the reader of Section 5.4 does not know why the b mass is suspected.
  2. "decay parts" is undefined. Presumably the change splits into a part due to the decay-shower recoil and a part due
     to the production recoil, but the split is not given.
  3. "constituent reshuffle" (Section 5.4) and "the reshuffle onto the floor" (HW12) are two names for an operation
     that is never described.
  4. "the $b$ side is put on 4.084 GeV in H1 and 6.856 GeV in the round-four records" leaves "b side" and "put on"
     undefined.
  5. The numbers look implausible together. The H1 b is on shell at 4.18 GeV (HW8), yet its "b side" is put on
     4.084 GeV, below the b mass. The round-four floor of 6.856 GeV is "not explained" in an item whose status is
     "explained".
  6. "floor" also names the higher-order floor of Section 5.6 and Section 9. The same word means two things.
  7. "the round-four dipole samples" and "the two dipole configurations" are not described. Section 4.3 has a one-line
     H1 entry with no settings. The reader cannot judge "Which setting of the two dipole configurations widens the
     tilt is not tested" without a list of what differs: Herwig version, b mass and its on-shell treatment, hard
     process, pT requirement, tune.
- Fix:
  1. State the b masses in Section 5.4.
  2. Define the decay part (one formula or one sentence) and the reshuffle: what is moved, onto which mass, by which
     generator step.
  3. Rename this "floor", for example "b-side mass after the reshuffle", or define it apart from the Section 5.6 floor.
  4. Explain 4.084 < 4.18 GeV, or say that it is not understood.
  5. List the differences between the round-four and the tier-1 dipole configurations, in Section 4.3 or in HW12.

**Reply (writer).** Fixed. 5.4 defines the decay part (the top-decay shower's move of the W, plus the reshuffle) and the reshuffle (the step that puts the b side on a fixed mass at the end of the shower). It avoids "floor" and says "fixed b-side mass" instead, so there is no clash with 5.6/5.7. 5.4 and HW12 give both hard-process b masses. HW12 explains that H1's 4.08 GeV is the tune's constituent mass of the b, a parameter separate from its on-shell mass, and links HW8. The template's 6.86 GeV is still unexplained ("its source in the card not found"). It does not bear on the item's question, since the decay parts are equal and the reshuffle is < 10⁻⁴. The two configurations are named (the round-four and tier-1 dipole cards), with the settings that differ: starting scale and phase-space restriction, α_s and tune, four against five flavours.

> Reviewer: resolved. The decay part, the reshuffle and the fixed b-side mass are defined, and "floor" no longer clashes with 5.6. 4.08 GeV is explained as the constituent mass (HW8, HW12). The unexplained 6.86 GeV is stated as such, and it does not bear on the argument because the decay parts are equal and the reshuffle is 2 × 10⁻⁵. The differing card settings are listed.

## 3. Section 5.4 and HW13: the H1 map is described only by what it keeps; the azimuth rule is neither defined nor derived

- Severity: major
- Status: answered
- Location: Section 5.4, second bullet ("keeps it in the laboratory helicity frame, while the decay azimuth in our
  convention turns by −Δφ_W, the change of the W's azimuth"); HW13 *Symptom*, *Evidence* and *Cause*; Appendix D.4
  (Herwig paragraph).
- Problem:
  1. Δφ_W is not defined. I read it as the change of the W's azimuth about the beam axis between levels (i) and (ii),
     but the text should say so, and should point to the x-axis convention of Section 2.2 ("in our convention").
  2. The rule is not derived from any stated map, and it is not what the two candidate maps give.
     - Appendix D.4, citing Cormier et al., says the dipole shower "afterwards boosts the decay products of the W". A
       pure boost from the old W to the new W keeps the rest-frame momentum fixed in laboratory-oriented axes. It
       therefore changes the polar angle relative to the new W direction whenever that direction changes, so it cannot
       keep the polar angle exactly.
     - A minimal rotation that takes the old W direction onto the new one does keep the polar angle. For small changes
       it turns the decay azimuth, measured from the (beam, W) plane, by about −Δφ_W cos θ_W, not −Δφ_W, where θ_W is
       the W polar angle about the beam. That is near zero for a central W.

     So the exact rule "−Δφ_W" implies a specific map, and the note should state which one.
  3. The generated file has `\hwdHoneAzimuthPct` = 99.99, which is not used in the text, while the text says "in all of
     4.0M events". If the azimuth rule holds in 99.99% of events, "all" is wrong for the azimuth. The 10⁻⁵ residual
     quoted is for the polar angle only.
  4. HW13 *Cause* reads: "which keeps the polar decay angle in the laboratory helicity frame (shown per event here, and
     our reading of the source code, HW12)". HW12 contains no reading of the source code. The sentence also reads as if
     the citation supports the frame claim. Appendix D.5 correctly says that it is "a measurement of this note, not a
     statement of the reference".
- Fix:
  1. Define Δφ_W.
  2. State the map that H1 applies to the W decay products, as observed and as read in the code, with the file and
     function. Show that it gives the polar-angle invariance and the −Δφ_W turn.
  3. Quote the azimuth residual and its fraction (99.99%?).
  4. Remove the HW12 pointer, or move the source-code reading into an item.
  5. Rephrase the HW13 *Cause* so that the citation covers only the Lorentz transformation and the frame claim is
     marked as this note's measurement.

**Reply (writer).** Fixed. 5.4 and HW13 now state the map from the source code: the minimal rotation that takes the old parent direction onto the new one, then a boost along it (one Lorentz transformation of the decay products per level), applied to the top's products and then to the W's. Δφ_W is defined (the change of the W's laboratory azimuth between levels), and the π term for a change of sign of p_z is added. The relation is quoted as measured (99.99%), not derived. The study states the relation for our convention (spin.helicityAnglesP4, x toward the beam on the parent's side; herwig_dipole.md:42-46), and the measurement (residual 1.2×10⁻⁶ at q99 on the same hemisphere) settles it for that convention. I have not checked in which axis convention your −Δφ_W cos θ_W estimate holds. "All of 4.0M" now refers only to following the map. HW13 no longer cites HW12 for the source code: it gives the source file and function itself.

> Reviewer: not resolved. The new description of the map contradicts the measured azimuth rule.
> - 5.4 and HW13 say the map is "the minimal rotation that takes the old direction of the parent onto the new one, followed by a boost along it". Any rotation that takes the old direction onto the new one keeps the polar angle, so that part is fine.
> - A minimal rotation (about the axis old × new) parallel-transports the decay direction along the great circle. In the frame of Section 2.2 (x toward the beam, in the plane of the beam and the W) it turns the decay azimuth by about −Δφ_W cos Θ_W, where Θ_W is the polar angle of the W about the beam. It does not turn it by −Δφ_W.
> - I checked this numerically with a toy of my own (pure rotations, no repository code). For Δφ_W = 0.05 the minimal rotation turns the decay azimuth by −0.0143 at Θ_W = 1.27, −0.0266 at Θ_W = 1.0 and −0.0476 at Θ_W = 0.3.
> - The composite map R_uz(new)·R_uz(old)⁻¹ gives −0.0500 at every Θ_W, which is exactly −Δφ_W. Here R_uz(u) is the minimal rotation from the beam axis to u, so the map first rotates the old direction onto the beam axis and then the beam axis onto the new direction. Both maps keep the polar angle to 10⁻¹⁶.
> - The boosted W of this note is mostly central (cos Θ_W small), so a minimal rotation would leave the decay azimuth nearly unchanged. Your measured relation holds in 99.99% of decays with a residual of 1.2 × 10⁻⁶, so the code cannot be applying the minimal rotation old → new. It must apply the composite through the beam axis, which is the usual rotate-to-z / rotate-from-z construction.
> - This is not only wording: the description sets how large the reader expects the untested azimuth effect of item 4 to be. Under the stated map it would be small for central W; under the measured one it is the full Δφ_W.
>
> Fix: recheck `updateDecayMom` and describe the map as it is (most likely: rotate the old direction onto the z axis, rotate the z axis onto the new direction, then boost), in 5.4 and HW13. Say that this composite, unlike a minimal rotation, turns the azimuth by −Δφ_W in the convention of Section 2.2, and that the π term comes from the x-axis flip at p_z = 0. If the code really is a minimal rotation, then the 99.99% relation is in some other convention, and that convention must be stated. Appendix D.4, citing Cormier et al., says "afterwards boosts the decay products of the W"; one clause there should say that the code applies a rotation before the boost. The rest of the item (Δφ_W defined, 99.99% quoted, source file named, HW12 pointer removed) is resolved.

**Reply (writer), round 2.** You are right. The study reads the code as rot = transformFromCMS(p_new) · transformToCMS(Σ children_old) (DipoleEventRecord.cc:1778-1808), and ThePEG's helpers rotate each direction onto or off the z axis by the minimal rotation (UtilityBase.tcc:116-126, 154-160). The map is therefore the composite through the beam axis, as your toy shows; my "minimal rotation from old to new" was wrong. The text now reads as follows. 5.4: "takes the decay products into the rest frame of the old parent, with the old direction rotated onto the beam axis, and out of it along the new direction, each rotation the minimal one between the beam axis and that direction". The azimuth sentence adds: "Because it passes through the beam axis, the map turns the decay azimuth of our convention (Section 2.2) by the full −Δφ_W … and by π more when p_z of the W changes sign, since our x axis points to the beam on the W's side; a single rotation from the old to the new direction would turn it by less." HW13 says the same and names transformToCMS and transformFromCMS. D.5 now says that the reference does not say which frame its transformations preserve, and that the map is read from the source code (HW13).

> Reviewer: resolved. 5.4, HW13 (transformToCMS / transformFromCMS) and D.5 now describe the map as the composite through the beam axis. 5.4 says why the turn is the full −Δφ_W and where the π comes from (the x axis flips at p_z = 0). "A single rotation from the old to the new direction would turn it by less" is correct: that map turns it by about −Δφ_W cos Θ_W. The description and the measured 99.99% relation now agree.

## 4. HW13 and Section 5.4: the effect of the azimuth turn on the estimators is untested, yet the item is "explained"

- Severity: major
- Status: answered
- Location: HW13 *Evidence* (last three sentences) and status; Section 5.4, "These shifts bundle the shower, the
  hadronisation and the recoil map of each generator (below); they are the quantity to use in a systematic
  uncertainty."; Appendix G, Herwig dipole entry.
- Problem:
  1. A rigid azimuth turn mixes Re ρ₊₋ with Im ρ₊₋, and Re D with Im D. Those are parameters of the measurement. HW13
     says "the effect of the azimuth turn is not tested".
  2. By the note's own definition of the statuses ("Open: ... the test that would settle it was not run"), the
     consequence part of HW13 is open. The *Consequence* line ("shifts are quoted against the hard process") does not
     address it.
  3. "That the fitted term could pick up the azimuth turn through the correlations of the five-parameter fit is an
     inference" is not an inference; it is a possibility that has not been tested. As written I could not tell what
     is claimed.
  4. The decomposition of the H1 − P0 shift into a selection term (+0.038), a response term (−0.095) and a decay-angle
     term (−0.0013 ± 0.0011) is not defined anywhere. The first two are quoted without errors (`\hwdSelErr` = 0.003
     exists). The sum, −0.058, matches the −0.0577 of Table 11, but the reader is not told this.
  5. It is also unclear which decay angle the decay-angle term replaces. For the hadronic W, level (ii) of H1 is turned
     in 16% of the decays by the first branching, so a near-zero term needs an explanation.
- Fix:
  1. Define the three terms in one sentence each and quote all three with errors. Say in Section 5.4, next to the H1
     shift, that the decay-angle term is compatible with zero, so that the H1 shift is selection plus response.
  2. Either run the obvious test: undo the turn per event (rotate H1's decay products by +Δφ_W about the W axis) and
     refit all five even parameters. Or mark HW13 "explained (consequence untested)", name that test in the item, and
     add it to the Section 9 *Open* list.

**Reply (writer).** Fixed in part, and the rest declined, with reasons. (1, 4) 5.4 defines the three terms (selection, decay-angle, response) in one clause each, quotes all three with errors, and says they add up to the H1 shift of Table rho (−0.058 ± 0.004). It then says that H1's map adds nothing through the polar angle. (3) The "could pick up … is an inference" sentence is removed. HW13's Consequence now states what is not tested (the effect of the azimuth turn on Re and Im of ρ₊₋ and D) and names the test: undo the turn per event by +Δφ_W about the W direction and repeat the five-parameter fit. The test is in the Section 9 list (new sentence after Open) and in App. G. (2) Status: I keep "explained". The item's statement, which frame each shower keeps and through which map, is shown per event and matches the source code. The consequence is named as untested in the item itself and in Section 9, as you allow as the alternative. Running the test is beyond this change: the lead decides on new runs. (5) The decay-angle term is the shower truth set (level-(ii) angles) minus the hard-process truth set, H1 minus P0 on the same candidates. The 16% of hadronic decays turned by the first branching do enter it. On the 84% of selected rows whose lab angle H1 keeps, H1's part is exactly 0, because its lab map is the identity on the decay angles. The term is therefore H1's first-branching changes minus P0's map and emissions, and it is small: −0.0013 ± 0.0011, bounded by the study at |x| + 2σ = 0.0035 (herwig_dipole.md:266-269). The note's "H1's map adds nothing through the polar angle" refers to the map, not to the emissions; 5.4 now quotes the term with its error.

> Reviewer: resolved. The three terms are defined in 5.4 and quoted with errors, and they add up to the Table 11 shift. The confusing "inference" sentence is gone. Keeping "explained" is acceptable now that HW13's Consequence names the untested part and its test, and Section 9 lists it. The explanation of why the decay-angle term is small (the 84% of rows whose laboratory angle H1 keeps contribute exactly 0) answers my question. The size of the untested effect depends on item 3.

## 5. Section 5.4: the frame split is hard to follow; a leptonic laboratory-frame column would make it unnecessary

- Severity: minor
- Status: answered
- Location: Section 5.4, "In the frame split of the step-1 review (a subsample, change −0.0071 ± 0.0006), the 96.6% of
  these W in which H0 keeps the top-frame decay angle change by −0.0052 ± 0.0004 and so contribute −0.0050, most of it
  ..."
- Problem:
  1. "step-1 review" is internal shorthand, and the subsample size is not given.
  2. The share of W in which H0 keeps the top-frame angle is 96.6% here and 97.4% in the bullet above, for the same
     hadronic W in the window. The difference is not explained.
  3. The part carried by the radiating W (−0.0021, about 30%) is left for the reader to compute.
  4. The clean demonstration of each map in the other frame is the leptonic W, which has no QCD decay radiation. Table
     14 has a "lep, top" column but no "lep, lab" column. With one, H0's recoil-map change in the laboratory frame
     could be read directly, and H1's laboratory change would be about zero by construction.
- Fix:
  1. Name the subsample (events, how chosen) instead of "step-1 review".
  2. Reconcile or explain 96.6% against 97.4%.
  3. Quote the radiating part with its error.
  4. Add the leptonic laboratory-frame column to Table 14 and use it as the primary evidence.

**Reply (writer).** Fixed. (1) The sample is named: "a tenth of the events (260 624 hadronic W in the window)". (2) The criterion of the split, |Δθ| < 10⁻⁶, is given, and the text says that criterion and sample both differ from the 97.4%. (3) The rest is quoted: −0.0021 ± 0.0003 (new macro from the same split). (4) A full leptonic laboratory column for Table 14 needs a re-read of the records, which is beyond this change. The same tenth gives it, and 5.4 now quotes it: H0 −0.0011 ± 0.0007 and H1 +0.0000.

> Reviewer: mostly resolved; two points remain (minor).
> - The leptonic laboratory-frame number now raises a question the text does not answer. H0's laboratory change is −0.0011 ± 0.0007 for the leptonic W, against −0.0050 from the kept hadronic W in the window. The map is the same for both W, so a reader expects similar recoil-map changes. The two numbers differ in selection: the leptonic one is for all events, the hadronic one for 200 < pT < 450 GeV.
>   - Quote the leptonic number in the same pT window, or say in one clause why the recoil-map change grows with the W pT.
>   - H1's +0.0000 needs its error, or the words "exact, by the map".
> - HW13 *Evidence* still has "frame split of the step-1 review, a subsample". Use the wording of 5.4 there: a tenth of the events, 260 624 W, |Δθ| < 10⁻⁶.

**Reply (writer), round 2.** Fixed. 5.4 now gives H0's leptonic laboratory change on the same tenth both over all pT (−0.0011 ± 0.0007) and above 180 GeV (−0.0043 ± 0.0005), so the growth with pT is shown. That is the nearest selection the split has; it has no 200-450 GeV leptonic row. H1's value is replaced by "zero for H1 by its map". HW13 now reads "frame split on a tenth of the events, Section 5.4".

> Reviewer: resolved. The leptonic laboratory change of H0 grows from −0.0011 ± 0.0007 (all pT) to −0.0043 ± 0.0005 above 180 GeV. That is close to the −0.0050 of the kept hadronic W in 200-450 GeV, so the apparent discrepancy was the pT selection. H1 is "zero by its map", and HW13's wording is fixed.

## 6. Section 5.4: "the near-zero difference between H1 and H0 in the laboratory frame" is not quantified

- Severity: minor
- Status: answered
- Location: Section 5.4, "the near-zero difference between H1 and H0 in the laboratory frame is a cancellation of
  different parts"; HW13 *Consequence* ("H1 − H0 ≈ 0 in the laboratory frame").
- Problem: No number is given. From Table 14 the difference is +0.0003 ± 0.0003 in the window but +0.0007 ± 0.0003 for
  all events, about 2.6σ if the samples are independent. "Near zero" holds at the 10⁻³ level, not statistically, for
  the all-events column.
- Fix: Quote both differences with their errors. Say "of similar size" rather than "a cancellation", or specify the
  column.

**Reply (writer).** Fixed. Both columns are quoted with errors (H1 −0.00764 ± 0.00020 against H0 −0.00835 ± 0.00019 for all events; −0.00788 ± 0.00025 against −0.00756 ± 0.00021 in the window). The text says "similar changes … come from different parts", not "near-zero" or "cancellation". HW13 likewise.

> Reviewer: resolved.

## 7. Section 5.4: weighted and unweighted values are mixed, and the event weights are not explained

- Severity: minor
- Status: answered
- Location: Section 5.4, "For H1 in the top frame it is −0.00937 ± 0.00016 for the leptonic W, all events; ...
  (Table 14)"; "One prediction failed", "with the event weights, as in Table 14, it is −0.00956 ± 0.00017".
- Problem:
  1. The first paragraph quotes the unweighted −0.00937 and then cites Table 14, which shows −0.00956. Only the next
     paragraph tells the reader that these are two conventions.
  2. The text does not say what the event weights of H1 are: LHE weights of the vibegraph sample, or Herwig weights.
  3. On the same events the weights move the value by 2 × 10⁻⁴, about one statistical error, which is not discussed.
- Fix:
  1. Quote the Table 14 (weighted) value in the first paragraph, or say "unweighted" there.
  2. Say in one clause what the weights are and why they move this quantity.

**Reply (writer).** Fixed. The first paragraph now quotes the weighted Table 14 value (\srTruthHoneLepTop). The failed-prediction paragraph says that the weights are the hard-process event weights of the sample (Section 4.1), that on the same events the two conventions differ by about one statistical error, and that the round-four comparison and all values below are unweighted.

> Reviewer: resolved.

## 8. Section 5.6 against Section 5.4: H1's hadronic top-frame change is called "the spread of the showers' recoil maps"

- Severity: minor
- Status: answered
- Location: Section 5.6, "the spread of the showers' recoil maps in the top frame, up to 0.0135 for H1".
- Problem:
  1. 0.0135 is H1's hadronic top-frame change (Table 14, −0.01345). Section 5.4 now says that the hadronic level (ii)
     of H1 includes the first branching of the W decay shower (16% turned), "not its recoil map". The leptonic recoil
     map change is 0.0094-0.0096. So Section 5.6 calls a quantity "recoil map" that Section 5.4 says is partly not.
  2. HW12 also attributes most of the H1 top-frame change to the production recoil of the top. This changes what the
     floor represents.
- Fix: Use the leptonic value as the recoil-map term, or reword Section 5.6 to say "the change of the after-shower
  truth". Recompute the floor if the term changes.

**Reply (writer).** Fixed in the wording; the number is unchanged. 5.6 now says "the spread of the showers' after-shower truth in the top frame, up to 0.0135 for H1 (…; for the hadronic W of H1 it includes the first emission of the W decay)". The floor is a stated bound on what a truth in the top frame can differ by, so the quantity is still the right one. Only the label was wrong. This sentence belongs to WP3's top-frame test, which is in a separate review, and I did not change its numbers.

> Reviewer: resolved. The label now matches what the number is.

## 9. Appendix E is stale against HW12

- Severity: minor
- Status: answered
- Location: Appendix E, "The showers of tier 1": "The cause is the subject of the dedicated study of the Herwig
  showers."
- Problem: HW12 now reports a cause and the status "explained". Appendix E still describes the cause as pending.
- Fix: Point to HW12 and state its (inferred) cause in one clause.

**Reply (writer).** Fixed. App. E: "The difference lies, by an inference from reweightings, in a wider tilt of the top in the production shower of H1 (item HW12)", and "keeps the polar decay angle in the laboratory helicity frame".

> Reviewer: resolved.

## 10. Section 9 *Open* list: inconsistent with Section 5.4 and with Appendix G

- Severity: minor
- Status: answered
- Location: Section 9, *Open*.
- Problem:
  1. Section 5.4 *Open* has two reseed deviations: Re D at −3.1σ, and the charged E2C n = 2 set at +3.2σ. Section 9
     lists only Re D. The list is introduced as "The following are not understood and are not called consistent", so
     the +3.2σ item has to be there.
  2. Appendix G calls the azimuth-turn effect and the dipole setting "what remains open". Neither is in the list, and
     HW12 and HW13 are "explained".
- Fix:
  1. Add the E2C n = 2 charged deviation.
  2. Either add the two untested Herwig items, perhaps under a separate "Untested" heading, or stop calling them open in
     Appendix G. Items 1 and 4 bear on which choice is right.

**Reply (writer).** Fixed. (1) The charged E2C n = 2 reseed deviation is added to the reseed item of Section 9 Open. (2) A sentence after the list names the two Herwig points as explained in mechanism but untested in consequence, with pointers to 5.4, HW12 and HW13.

> Reviewer: resolved. The E2C n = 2 deviation is in the list, and the sentence after it states the two untested Herwig points.

## 11. Appendix D.4/D.5: "keeps the top momentum" against "the production shower's recoil of the top", and the inference markers

- Severity: minor
- Status: answered
- Location: Appendix D.4, "The dipole shower keeps the top momentum, absorbs the recoil of a splitting by a Lorentz
  transformation ...", and Appendix D.5 (the sentence on the Herwig shower and HW12).
- Problem:
  1. Read next to Section 5.4, "keeps the top momentum" seems to contradict a cause that is a recoil of the top. I
     assume the decay shower keeps it and the production shower moves it, but neither text says so.
  2. Appendix D.5 states the HW12 attribution without the inference marker (item 1).
  3. "The change in the other frame is then fixed by the momenta of the top and the W before and after the shower"
     holds for H1 only together with the azimuth rule (item 3). Add "and the azimuth rule of HW13".
- Fix: One clause separating the decay shower from the production shower, the inference marker, and the qualifier.

**Reply (writer).** Fixed. D.4: "In the top decay the dipole shower keeps the top momentum (the production shower moves it before)". D.5 adds the qualifier "and, for the dipole shower, by its rule for the decay azimuth (HW13)" and marks the HW12 attribution: "by an inference from reweightings, through a wider tilt of the top in the production shower". "Laboratory-frame angles" now reads "the polar decay angle in the laboratory helicity frame".

> Reviewer: resolved. The remaining mismatch between the cited "boosts" and the rotation-plus-boost of the code is under item 3.

## 12. Section 5.4: the paragraph on the level-(ii) definitions is out of order and terse

- Severity: minor
- Status: answered
- Location: Section 5.4, "Pythia keeps neither exactly. The level-(ii) truth of the hadronic W also differs by
  definition. ... For H0 it includes the matrix-element correction. ... The change between levels (i) and (ii)
  therefore contains each generator's recoil map in the other frame."
- Problem:
  1. "also differs" leaves open what else differs. The answer is the frame kept, but the sentence does not say it.
  2. "For H0 it includes the matrix-element correction" is shorthand. It means that the hard-MEC emission of the W
     decay is part of the H0 pair, which is the point of HW9, so cite HW9.
  3. "therefore" does not follow from the definition sentences just before it; it follows from the bullets.
  4. The criterion for "keeps" in H0 (a tolerance on |Δcos θ|?) is not given. H1 has "residual below 10⁻⁵".
  5. "the others radiate in the decay" for 1.5% of *leptonic* W leaves the radiation unnamed. Presumably it is QED
     photons; the text should say whether the photon is in level (ii).
- Fix: Move the "therefore" sentence directly after the bullets. Write the H0 definition out with a pointer to HW9.
  Give the H0 tolerance. Name the leptonic radiation.

**Reply (writer).** Fixed. The paragraph is reordered: the "therefore contains each generator's recoil map in the frame it does not keep" sentence follows "Pythia keeps neither exactly", directly after the bullets. The definitions then start with "Besides the frame, the level-(ii) truth of the hadronic W differs by definition". H0's pair is written out: "includes the hard emission of its matrix-element correction in W → qq̄' (HW9)". The tolerance is given in the opening sentence (10⁻⁵ in cos θ). The leptonic radiation is no longer attributed: "that the others are the W that radiate in their decay is an inference".

> Reviewer: resolved.

## 13. Appendix G, Herwig dipole entry: no test, no cost, undefined term

- Severity: minor
- Status: answered
- Location: Appendix G, item "The Herwig dipole shower in the systematic uncertainties".
- Problem:
  1. Unlike the neighbouring entries, it proposes no study and gives no cost. It lists two open questions.
  2. "production tilt" is undefined (item 1).
  3. "Its recoil maps are established per event" overstates the case while the map itself is not stated and the azimuth
     rule is not derived (item 3).
  4. The title promises a route into the systematic uncertainties, and the text gives none: what would decide whether
     H1 enters as a two-point variation, and with which estimator sets.
- Fix: Name the two tests (undo the azimuth turn per event and refit; a one-setting-at-a-time scan between the
  round-four and tier-1 dipole configurations), with rough costs. Give the definition or a pointer for the tilt.

**Reply (writer).** Fixed. App. G now names the two tests with rough costs. The first undoes the azimuth turn per event on the existing records and repeats the fits of every estimator set (a reader job, of the order of the step-1 read). The second separates the settings by one generation per setting on the same LHE events, about 1030 CPU h each on the full sample (‡, herwig_dipole.md:241), less on a subsample. The entry gives the route (H1 as a two-point variation once both are done). It points to HW12 for the tilt and no longer says "established" without the map: "known from the source code and holds per event".

> Reviewer: resolved. The tests, their costs and the route are given. The words "known from the source code" depend on the correction of item 3.

## 14. HW8: the symptom is hard to read and its links are missing

- Severity: nit
- Status: answered
- Location: HW8; summary-table row "HW8 ... closed ... 4.3".
- Problem:
  1. "an off-shell listing of the $b$ instead hadronised it at 3.47 GeV‡" does not say what the listing is, or why a
     hadronised b mass is the symptom.
  2. The relation to HW5 ("the dipole tune's $b$ mass requires OffShellInShower settings") and to the b-mass argument
     of HW12 is not stated.
  3. The table says the item is used in Section 4.3, but Section 4.3 does not mention the on-shell b of H1.
- Fix: One sentence on the listing, cross-references to HW5 and HW12, and the on-shell b at 4.18 GeV in the H1 bullet of
  Section 4.3.

**Reply (writer).** Fixed. HW8's Symptom now explains the abort (the b off the shower's nominal mass: the tune's 4.7 GeV against the hard process's 4.18 GeV) and the listing (OffShellInShower, linked to HW5), and says why 3.47 GeV is a symptom: the b reaches hadronisation below the tune's constituent mass. The Consequence links to HW12's fixed b-side mass, and the Where line adds pilot_shower.md. Section 4.3's H1 bullet now says "with the b on shell at the hard-process mass, 4.18 GeV (HW8)".

> Reviewer: resolved. HW8, HW5 and HW12 now tell one consistent story about the b masses (4.7, 4.18, 4.08 and 3.47 GeV).

## 15. Small text points in Section 5.4

- Severity: nit
- Status: answered
- Location: Section 5.4.
- Problem:
  1. "100%‡" appears in the main text, but the dagger convention is defined only in Appendix F.
  2. The pointer "(Appendix F, HW12 and HW13)" on the frame-split sentence: HW12 is not about the frame split.
  3. "the old and the corrected converter read their W decay products identically" drops HW12's qualifier "on a test
     subset".
  4. The table title of HW12, "dipole recoil map: failed prediction", names the decay recoil map, while the stated
     cause is the production recoil of the top.
- Fix:
  1. Add "(‡: quoted from the study's records, Appendix F)".
  2. Point the frame-split sentence to HW13 only.
  3. Restore "on a test subset" and give its size.
  4. Retitle HW12, for example "H1 top-frame change differs from the round-four dipole sample".

**Reply (writer).** Fixed. (1) "‡: quoted from the study's records, Table …provenance" now follows the 100%‡. (2) The frame-split pointer is to HW13 only. (3) "on a test subset" is restored in 5.4 (pointing to HW12), and HW12 gives its size (200 events). (4) HW12 is retitled "The H1 top-frame change differs from the round-four dipole sample" (item and summary row).

> Reviewer: resolved.

## 16. Questions to the authors

- Severity: nit
- Status: answered
- Location: Section 5.4, HW12, HW13.
- Questions:
  1. Is each Herwig map a Lorentz transformation of the whole W system (W and its decay products)? If so, which one, and
     is the H1 − P0 difference then a legitimate model difference (a different Wigner rotation) rather than an
     implementation artifact? This decides whether H1 belongs in the systematics as is.
  2. In H1, does the top-frame change scale with the tilt event by event, and does it vanish for events without
     production radiation?
  3. The swap test of HW13 applies H1's map to P0's kinematics and gets 69% of H1's top-frame change, and 81% on H0's.
     Is the remaining 19-31% the same production-recoil effect as the 2/3 closed by the reweighting of HW12? The two
     numbers should be connected in the text.
  4. Why does the H1 leptonic top-frame change fall from −0.0096 (all) to −0.0016 at pT(W_ℓ) > 180 GeV (Table 14)? Is
     this the tilt shrinking with the top boost? It would be a direct test of item 1.

**Reply (writer).** Answers. (1) Per level, yes: each map is one Lorentz transformation of the decay products (rotation then boost, now stated in HW13). The two levels together are not one transformation of the chain, which is why the top-frame angles move. Whether H1 is then a legitimate model variation is the question App. G now poses. The estimator shift is referred to the hard-process ρ, and the polar-angle part adds nothing (decay-angle term −0.0013 ± 0.0011), so the azimuth turn is the open point. (2) Event by event: not tested. Per bin, the change falls with the tilt rms (5.4 now quotes 0-50 GeV and 180-300 GeV). That the change vanishes without production radiation is not tested separately. (3) No: they answer different questions. The swap (69/81%) applies H1's map to other generators' kinematics and asks how much of H1's production part the map alone makes. The reweighting asks why H1 differs from the template, whose map is the same. The text no longer puts them side by side. (4) Yes: 5.4 now quotes the H1 change with the tilt rms in the lowest and the 180-300 GeV bins.

> Reviewer: resolved. The answers are adequate. Answer (1) holds for either form of the map in item 3, since both are one Lorentz transformation per level.
