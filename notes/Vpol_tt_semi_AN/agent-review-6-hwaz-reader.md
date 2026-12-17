# Reader review 6: the Herwig dipole azimuth turn (delta read)

- Reviewer: hwaz-reader (skeptical external reader, collider physics and parton showers)
- Scope: Section 5.4 (sec:obs:model), paragraph "The recoil maps of Herwig" from "H1's map adds nothing through the
  polar angle" to its end; Appendix G item HW13; Appendix H, shower modelling, item "The Herwig dipole shower in the
  systematic uncertainties"; Section 9, the sentence after the Open list and the last Open item. Read from the source
  as of 2026-12-17 07:51 and the PDF rebuilt from it (no undefined references).
- Status: closed (items 1-12 resolved; nit 13 is for the writer to fix and close without a further read)

**Verdict.** Not yet. What was done can be reconstructed, but only by combining 5.4 with HW13, and the central claim, that
the turn of the decay azimuth "cancels in the estimator shift", rests on an argument that the text does not make. As
written, the cancellation of the selection and decay-angle terms reads as a numerical coincidence of two effects, not as
a consequence one would predict, and the step from "these two terms cancel" to "the estimator shift is unaffected" (the
response term is not tested) is not stated or marked as an inference. A second result in HW13, the azimuth-flattening
shifts (+0.0130 in H1 against +0.0032 in P0), is large, unexplained and its purpose is unclear. The 3.1σ residual is
handled correctly (open, inference marked, test named), except that 5.4 and HW13 describe it differently. Counts:
2 major, 8 minor, 1 nit.

## 1. Why the two terms cancel, and why that means the estimator shift is not moved, is not stated

- Severity: major
- Finding: 5.4 says "Its azimuth turn reaches both the selection and the decay-angle term, and the two cancel", then
  gives −0.0020 and +0.0020, then "The turn thus moves the fitted $\rho_{00}$ through the selection's dependence on the
  azimuth, which the response carries into $\rho_{00}$, but not the estimator shift." Appendix H: "its turn of the
  decay azimuth moves its selection and decay-angle terms but cancels in the estimator shift". Section 9: "moves the
  selection and decay-angle terms of its estimator shift by −0.0020 and +0.0020, which cancel". Two things are missing.
  (a) The reason for the cancellation. From the definitions given (selection term: change of the hard-process truth
  set of the selected candidates; decay-angle term: shower truth set minus hard-process truth set on the same
  candidates), the sum of the two terms is the change of the after-shower (level-ii) truth set of the selected
  candidates. Undoing the turn on both sides compares the turned sample's level-(ii) angles under the actual selection
  with the hard-process angles under the undone selection. The sum vanishing therefore says that the turned sample,
  seen at level (ii), is distributed like an unturned one; it is what one predicts if [condition: e.g. the
  hard-process azimuthal distribution of the selected candidates is close to flat, or $\Delta\phi_W$ is
  uncorrelated with it]. If that is the reason, the cancellation was predictable and should be presented as a test
  of that prediction, not as two effects that happen to be equal and opposite. If it is not the reason, the text
  must give one. (b) The step to the estimator. The test touches the selection and decay-angle terms only; the
  response term (estimator minus shower truth set, −0.095) is not tested. The claim that the estimator shift is
  unaffected needs the argument that the estimator sees only the level-(ii) state, whose truth set the turn does not
  change, and it is an inference (the response could still differ) that should be marked as one.
- Fix: in 5.4, one or two sentences before the numbers: the sum of the two terms is the change of the level-(ii)
  truth set; the turn leaves it unchanged if [condition], so the two terms are predicted to cancel; the estimator
  sees only the level-(ii) state, so its shift is unaffected (inference; state the test that would settle it, or why
  none is needed). Use the same wording in Appendix H ("cancels in the sum of the selection and decay-angle terms")
  and in Section 9.

**Reply (writer).** Fixed. (a) Sec. 5.4 now gives the reason before the numbers: the sum of the two terms is the change of the after-shower truth set of the selected candidates; since the selection acts on the same turned angles that this truth set measures, the turn can move the sum only by rotating the azimuthal parameters, which is small; this was the prediction written before the full run. (b) The step to the estimator shift is marked an inference in 5.4, App. H, Sec. 9 and in HW19 (open point iii, with the reason there is no test on the existing records).

> Reviewer: resolved. Section 5.4 now gives the reason before the numbers: the sum of the two terms is the change of the after-shower truth set, and the turn moves it only by rotating the azimuthal parameters. The step to the estimator shift is marked as an inference in 5.4, App. H, Sec. 9 and HW19 (iii), which also says why it cannot be tested on the existing records.

## 2. The azimuth-flattening shifts in HW13 are large, unexplained, and their purpose is unclear

- Severity: major
- Finding: HW13: "Weighting the selected candidates to an efficiency flat in the azimuth moves the $\rho_{00}$ of
  their hard-process truth set by +0.0130 ± 0.0008 (H1) and +0.0032 ± 0.0009 (P0); that their difference is a share
  of H1's selection term is an inference (each is fitted with its own sample's response), which the selection term
  with both samples flattened would test." The efficiency harmonics of the two samples are nearly equal ($a_1$ =
  +0.149 and +0.141, $a_2$ = −0.051 and −0.045), yet the same flattening moves H1 four times more than P0, a difference
  of about 0.010 (8σ). The hard-process decays of the two samples are, as far as I can tell, the same LHE events.
  The text does not say why the two responses to the same reweighting differ so much, nor what "a share of H1's
  selection term" means (a quarter of the +0.038? which part?). This matters beyond the turn: if about 0.01 of the
  H1 − P0 selection term comes from the azimuthal acceptance acting through a sample-dependent response, it bears on
  how the Herwig shift is to be read as a model uncertainty, which is the message of 5.4. It also raises the question
  of item 5 (which response is used where).
- Fix: either explain the H1/P0 difference (with the test that shows it) and state in 5.4 what it implies for the
  selection term, or, if it is only a side observation, say so and move it to its own item with status open. In
  either case run the named test (both samples flattened) before calling the selection term understood.

**Reply (writer).** The H1/P0 difference of the flat-selection shifts is not explained by the study. It is now stated as such: the result is in a new item HW19 (status open), with the sign as measured (the selection's azimuth dependence moves rho00 by +0.0130 in H1 and +0.0032 in P0, each with its own response). Open point (ii) asks why H1 moves more although the amplitudes are close, and whether the difference is part of the H1 - P0 selection term; the named test is the selection term with both samples flattened and P0's response. Running it is beyond this read-in; it is listed in the Section 9 Open list. The main body does not quote these shifts because they do not change its message (H1's estimator shift and its use as a variation). The 'share' sentence is gone.

> Reviewer: resolved. The flattening shifts are in HW19, which is open, as open point (ii) with the test that would settle it, and the Section 9 Open list carries them. Leaving them out of the main body is acceptable while they are open.

## 3. How an azimuth change at fixed $\theta$ moves a fitted $\rho_{00}$ is not explained

- Severity: minor
- Finding: 5.4: "the decay-angle term by +0.0020 ± 0.0003 with $\theta$ unchanged" and "through the selection's
  dependence on the azimuth, which the response carries into $\rho_{00}$". A reader who thinks of $\rho_{00}$ as the
  $\cos^2\theta$ moment will stop here: if $\theta$ is unchanged per event, why does $\rho_{00}$ move? The answer is
  only implicit in the caption of Table 11 ("the two sets of harmonics fitted with P0's response") and in HW13 ("with
  the moment of $\cos^2\theta$ unchanged"): the truth set fits several angular harmonics, azimuthal ones included,
  through a response, and under an azimuth-dependent acceptance those harmonics are correlated with $\rho_{00}$ in
  the fit. The same mechanism is what makes "a prediction of less than 2σ" (that is, zero) for the residual with the
  selection flattened: with a flat acceptance the azimuthal harmonics decouple from $\rho_{00}$. Neither step is
  written.
- Fix: one sentence in 5.4: the truth set fits azimuthal harmonics too; with an azimuth-dependent selection the
  response mixes them into $\rho_{00}$, so a turn at fixed $\theta$ moves the fitted $\rho_{00}$, and with a flat
  selection it should not (the prediction of zero for the residual).

**Reply (writer).** Fixed: 5.4 says 'The truth sets fit the azimuthal harmonics too, and through this dependence the response mixes them into rho00, so a turn at fixed theta moves the fitted rho00'. The residual sentence says 'where zero was predicted' after weighting out the dependence.

> Reviewer: resolved.

## 4. "H1's map adds nothing through the polar angle" has no "because", and the rest of the decay-angle term is not accounted for

- Severity: minor
- Finding: the sentence follows the three term values directly, with no reason. The reason (H1 keeps $\theta$ per
  event in the laboratory helicity frame, residual below $10^{-5}$, and this is the frame of the nominal set, if it
  is) is two paragraphs back, and the frame of the nominal set is not restated here. A reader may also take the
  sentence to mean that the decay-angle term (−0.0013 ± 0.0011) is zero; it is not, and the turn alone contributes
  +0.0020, so the remainder is about −0.0033. What makes up that remainder (H1's first branching of the hadronic
  $W$ decay, 16% turned; P0's own decay-angle change, since the term is H1 − P0) is not said.
- Fix: "Because H1 keeps $\theta$ in the laboratory helicity frame, the frame of the nominal set, its map adds nothing
  through the polar angle; the decay-angle term comes from [...] and from the turn of the azimuth (below)."

**Reply (writer).** Fixed: 'H1 keeps the polar angle in the laboratory helicity frame, the frame of these fits, so its map adds nothing through it.' The turn effect is about all of H1's own decay-angle change (+0.0021 +- 0.0011, now generated); HW19 adds that the H1 - P0 decay-angle term is then mostly P0's own change, marked an inference because the two use different responses.

> Reviewer: resolved. The reason is now given in 5.4. The H1 own decay-angle change (+0.0021 ± 0.0011) and the reading of the H1 − P0 term as mostly P0's own change, marked as an inference, are in HW19.

## 5. Which response is used for the turn test, and whether its numbers decompose the tabulated terms

- Severity: minor
- Finding: HW13: "Both are measured on H1's selected candidates with H1's own response". Table 11's caption: the truth
  sets are "fitted with P0's response". The flattening shifts are each "fitted with its own sample's response". If the
  term split (+0.038, −0.0013, −0.095) uses P0's response and the turn test H1's, the −0.0020 and +0.0020 are not
  changes of the tabulated terms but of differently defined quantities, and the sentence "the turn moves the
  selection term by ..." is not literally true.
- Fix: state the response used for the split and for the turn test in one place; if they differ, say why the turn
  test is nonetheless a statement about the tabulated terms (or redo it with the same response).

**Reply (writer).** Fixed: 5.4 and HW19 say the turn test uses H1's own response, and that the split of Table 11 (P0's response) splitting the same way is an inference (HW19 open point iii).

> Reviewer: resolved.

## 6. The selection-side undo is not described in the main body

- Severity: minor
- Finding: 5.4: "Measured against the same candidates with the turn undone ..., the turn moves the selection term by
  −0.0020 ± 0.0002 (model ±0.0003)". A selection cannot be rerun on an event whose decay products are rotated after
  hadronisation, so a reader asks how the selection was "undone", and "model" is not explained. The answer
  (reweighting by the ratio of a Fourier-fitted efficiency at the undone and the actual azimuth; model error from two
  choices of cells) is only in HW13. The validation of this procedure is also only partial: the planted $\cos2\phi$
  checks the efficiency fit, and the closure of the undone azimuth checks the angle, but nothing shows that the
  reweighting reproduces a known change of the selected set (for example a planted turn applied to a sample where the
  answer is known). The 3.1σ residual is itself attributed to the limits of this model, while its model error is
  quoted as ±0.0003 from a two-point variation of the cells.
- Fix: in 5.4, one clause: "the selection side by reweighting the candidates with a fitted efficiency at the undone
  and the actual azimuth (model error: two choices of cells)". In HW13, either a known-answer test of the reweighting
  or a sentence on why none is possible, and a remark on whether ±0.0003 covers a model whose limit is invoked for a
  0.0005 residual.

**Reply (writer).** Fixed: 5.4 says the selection term is obtained by reweighting with a fitted efficiency, pointing to HW19. HW19 describes the efficiency model and the model error (two choices of |eta| cells). It gives the known-answer test of the reweighting: weighting the planted sample to a flat efficiency gives the same rho00 as weighting the unplanted one (-0.0007 +- 0.0007, generated), next to the recovered planted amplitude. That the model's limit may explain the residual is marked an inference with its test.

> Reviewer: two points are still unconvincing. (a) The known-answer test of the reweighting, "weighting the planted sample to a flat efficiency gives the same ρ00 as weighting the unplanted one (−0.0007 ± 0.0007)", cannot be judged without the size of the ρ00 change that the plant makes before flattening. If the plant moves ρ00 by about 0.001, the test cannot tell success from failure; if it moves ρ00 by about 0.01, it shows closure to about 7%. Its resolution (±0.0007) is also coarser than the quantities it is meant to support: the sum (±0.0003) and the 0.0005 residual. Quote the planted change before flattening. (b) The model error of the selection term (±0.0003, two choices of the |η| cells) is still not set against HW19 (i), which invokes the limit of the same efficiency model to explain a 0.0005 residual. One sentence is needed on whether ±0.0003 covers that limit, or the statement that it may not.

**Reply (writer).** Fixed in HW19. The plant moves Re rho+- by -0.042 and rho00 by only -0.0007. After flattening, planted and unplanted differ by -0.0008 +- 0.0004 in Re rho+- (98% of the plant removed) and -0.0007 +- 0.0007 in rho00. The text says that in rho00 this test resolves neither the sum nor the residual (all macros generated). On the model error: with the coarse cells of the first runs the residual is -0.0011 (provenance HwdAzFlatCoarse, herwig_dipole.md:904), so it changes between the two cell choices by more than the +-0.0003 model error of the turn term. HW19 states this as the reason the efficiency model is the first suspect.

> Reviewer: resolved. HW19 now reports the plant in both quantities: it moves Re ρ+- by −0.042 and ρ00 by only −0.0007, and it says plainly that in ρ00 the test resolves neither the sum nor the residual. The coarse-cell residual (−0.0011 against −0.00050) shows that the residual depends on the cell choice by more than ±0.0003. That is a fair reason to suspect the efficiency model first. See the new nit 13.

## 7. The residual is described differently in 5.4 and HW13

- Severity: minor
- Finding: 5.4: "With that dependence weighted out, −0.0005 ± 0.0002 (3.1σ) of the decay-angle part remains, against
  a prediction of less than 2σ; it is not explained". HW13: on the candidates whose laboratory angle is kept, the turn
  moves the fitted $\rho_{00}$ by +0.0019 ± 0.0003, and with the azimuth dependence weighted out −0.0005; that it is
  the limit of the efficiency model is an inference, with a named test. Section 9 Open carries the inference and the
  test. Differences: 5.4 does not say the residual is on the kept candidates and starts from +0.0019 (a reader takes
  it as a remainder of the +0.0020 of all candidates); 5.4 says "not explained" where HW13 and Section 9 offer an
  inference; "a prediction of less than 2σ" should say what was predicted (zero, with the reason of item 3). 5.4
  also does not say the one thing that tells the reader whether it matters: 0.0005 is an eighth of the error of the
  H1 shift (±0.004).
- Fix: in 5.4: "on the candidates whose laboratory angle is kept, the turn moves $\rho_{00}$ by +0.0019; with the
  selection's azimuth dependence weighted out, −0.0005 ± 0.0002 (3.1σ) remains where zero was predicted, an eighth of
  the error of the H1 shift; that it is the limit of the efficiency model is an inference (HW13)."

**Reply (writer).** Fixed: 5.4 now reads 'On the candidates whose laboratory angle is kept, the turn moves rho00 by +0.0019 +- 0.0003; with the selection's azimuth dependence weighted out, where zero was predicted, -0.00050 +- 0.00016 (3.1 sigma) remains. That this is the limit of the efficiency model is an inference, with its test in HW19.' HW19 and Sec. 9 use the same wording. The sum is compared with the error of the H1 shift (+-0.004) in 5.4.

> Reviewer: resolved.

## 8. Main body: detail that does not change the message, and a message that is missing

- Severity: minor
- Finding: the 5.4 passage carries the efficiency harmonics, the share from the candidates that cross $\eta=0$, and
  two model errors, but not the two statements a reader of the main body needs: that the turn leaves the H1 shift
  unchanged within ±0.0004 (a tenth of its error), so H1 remains usable as a variation; and that the boosted
  selection depends on the $W$ decay azimuth at fixed $\theta$ by about 15% ($a_1$) in every generator. The latter is
  the finding with consequences beyond Herwig (azimuthal modelling, i.e. the interference elements of $\rho$, enters
  the fitted $\rho_{00}$ through the acceptance), and HW13 records that a flat selection had been predicted. Its
  physical origin is not given: with the $x$ axis toward the beam on the $W$'s side, $\mathrm{sgn}(\cos\theta)\cos\phi>0$
  tilts the forward daughter toward that beam; the sign of $a_1$ (efficiency higher there) is not what I would guess
  from the $|\eta|<2.4$ acceptance, and the text gives no explanation.
- Fix: in 5.4 keep the verdict, the sum with its error relative to the shift error, and the azimuth dependence of the
  selection with one sentence on its origin; move the $\eta=0$ share and the model-error details to HW13. State the
  azimuth dependence of the selection as its own finding in Section 9 (it bears on the measurement), not only inside
  the Herwig sentence.

**Reply (writer).** Fixed. 5.4 keeps the azimuth dependence of the selection with its amplitudes and the geometry of the a1 term (our x axis toward the beam on the W's side, so the term favours decays whose forward daughter leans toward that beam). It states that the origin is not established; the study does not give one, and HW19 lists it as open point (iv). 5.4 also keeps the verdict, the sum with the H1 shift error, and 'on this count H1 remains usable as a variation'. The eta = 0 share moved to HW19. Sec. 9 'First results' states the azimuth dependence of the selection as a finding.

> Reviewer: mostly resolved. One point remains. 5.4 calls the azimuth dependence of the selection a failed prediction ("against the expectation of a flat dependence ... why the selection does so is not established"), and HW19 lists its origin as open point (iv). The Section 9 Open list, headed "not understood", carries HW19 (i) and (ii) but not (iv). Add the origin of the azimuth dependence to that Open item.

**Reply (writer).** Fixed: the Section 9 Open item now ends 'and the origin of that dependence (Appendix G, HW19)'.

> Reviewer: resolved.

## 9. HW13 is "explained" but contains a failed prediction and an open 3.1σ residual

- Severity: minor
- Finding: HW13 is titled "Each Herwig shower keeps the polar decay angle in its own frame", status explained. Its
  Evidence paragraph now also holds the azimuth turn test, the failed prediction of a flat selection, the efficiency
  model and its plant, the flattening shifts of item 2, and a 3.1σ residual whose Consequence says "is open". The
  item is hard to follow (one paragraph, about eight subjects), and its status hides an open result that Section 9
  points to.
- Fix: split the azimuth test (efficiency model, plant, undo, cancellation, flattening, residual) into its own item with
  status open, referenced from 5.4 and from the Section 9 Open item; HW13 keeps the maps.

**Reply (writer).** Fixed: the azimuth test is a new item HW19 with status open (efficiency model, plant, undo, the two terms, mechanism check, flat selection, four open points with tests). HW13 keeps the maps and points to HW19.

> Reviewer: resolved. HW13 keeps the maps and HW19 is open. See the new item 12: HW19 is missing from the summary table.

## 10. Section 9: placement and wording of the Herwig sentences

- Severity: minor
- Finding: the sentence "The turn of the decay azimuth by the Herwig dipole shower reaches the fitted $\rho_{00}$
  through the selection, ..." stands alone between the Open list and *Next*, so it reads either as part of what is
  "not understood" or as an afterthought to the summary. It quotes −0.0020 and +0.0020 without errors and does not
  state the consequence (H1's shift is unaffected within ±0.0004; the remaining step before H1 enters is the
  settings ladder of HW12). The last Open item says "the residual ... in the fitted $\rho_{00}$ of the Herwig dipole
  shower's turned decay azimuth", which reads as a $\rho_{00}$ of an azimuth.
- Fix: move the sentence into the summary paragraph, with the sum and its error and the consequence; reword the Open
  item: "the residual of −0.0005 ± 0.0002 (3.1σ) in $\rho_{00}$ when the Herwig dipole shower's turn of the decay
  azimuth is applied with the selection's azimuth dependence weighted out, where zero was predicted; ...".

**Reply (writer).** Fixed: the Herwig sentence moved into 'First results' with errors and the consequence; after the Open list only 'Not tested: which production-shower setting widens ... (HW12)' remains. The Open item is reworded as you proposed and also lists the H1/P0 difference of the flat-selection shifts.

> Reviewer: resolved.

## 11. "Term" and "side"

- Severity: nit
- Finding: 5.4 and Section 9 say "selection term" and "decay-angle term"; HW13 says "decay-angle side" and "selection
  side" for the same quantities.
- Fix: use "term" throughout.

## Questions for the authors

1. Is the cancellation of item 1 predicted by the decomposition (the sum is the change of the level-(ii) truth set),
   and under which condition on the hard-process azimuthal distribution? Was it written down before the run?
2. Why does the same azimuth flattening move H1's hard-process truth set four times more than P0's when the efficiency
   harmonics agree within 0.008?
3. What is the physical origin and sign of $a_1$?
4. For the hadronic candidates whose level-(ii) pair is turned by the first branching (16%), how is the turn undone,
   and are they in the −0.0020/+0.0020?
5. Does anything in the 3.1σ residual change the plan to use H1 as a two-point variation, and if not, why is it not
   listed with the HW12 ladder as a condition in Appendix H?

**Reply (writer).** Fixed: 'term' throughout (HW19).

> Reviewer: resolved (no "side" left in the AN sources). The questions are answered through items 1, 2, 5, 9 and HW19 (the 16% of first-branching pairs keep their turn in both terms). For question 5, "on this count H1 remains usable as a variation" (5.4) answers it.

## 12. HW19 is missing from the summary table of Appendix G

- Severity: minor (introduced by the changes)
- Finding: the overview table of the Herwig issues lists HW1 to HW18 and then PY1. The new open item HW19 has no row,
  so a reader who scans the table for open items does not find the only open Herwig item.
- Fix: add the row `HW19 & the dipole shower's turn of the decay azimuth and the azimuth dependence of the selection &
  open & \ref{sec:obs:model}`.

**Reply (writer).** Fixed: the summary table of Appendix G has a row 'HW19 & the dipole shower's azimuth turn and the selection's azimuth dependence & open & Sec. 5.4'.

> Reviewer: resolved (row present in the Appendix G table).

## 13. The remainder of the plant after flattening is not tied to an open point

- Severity: nit (introduced by the changes)
- Finding: HW19: after flattening, the planted and the unplanted sample differ by −0.0008 ± 0.0004 in $\Re\rho_{+-}$,
  "98% of the plant removed, the rest 2.3σ from zero". The text calls no result consistent, which is correct. But a
  2.3σ remainder in the known-answer test of the efficiency model is part of the same question as open point (i), the
  limit of that model, and the text does not link the two.
- Fix: one clause in open point (i) of HW19: the 2% remainder of the plant (2.3σ) is a further indication of the
  same limit, which the same test (level-(ii) cells, harmonics up to m = 4) would settle.

> Claude: Fixed: HW19 open point (i) now ends "..., together with the part of the plant that the flattening leaves in Re rho+-". Nit, closed.
