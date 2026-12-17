# Substance review 6: the read-in of the Herwig dipole azimuth tests

Reviewer: hwaz-substance (general-kit:reviewer, substance pass)
Status: resolved (round 4: all 13 items resolved)
Scope: uncommitted delta on a94a402: `make_herwigdipole.py`, `numbers_herwigdipole.tex`, `sec_observables.tex`
(paragraph "The recoil maps of Herwig", from "H1's map adds nothing through the polar angle"; reviewed in its current
form, after the lead's sign rewording), `app_issues.tex` HW13, `app_ideas.tex` (Herwig dipole item),
`sec_conclusions.tex` (Open list, the Herwig sentence after it). Source: `planning/shower_production/herwig_dipole.md`
§2.6, §2.7, §2.7.1; `result_herwigdipole_v4.json`; `analysis/studies/vpol/azimuthTests.py`.

Reviewed state: the tree at about 07:50 on 2026-12-17, with the lead's sign rewording of Section 5.4. While this
review was being written the text kept changing: the azimuth material is moving out of HW13 into a new item HW19 (not
yet present when last checked, though referenced), Section 5.4 was rewritten (it now marks the transfer to P0's
response and the response term as inferences, which may close item 1 there), and the script gained `AzOwn` and
`AzPlantFlat`, which this review does not cover. Line numbers below are those of the reviewed state; each finding
names its macro or sentence so it can be checked at the new location.

**Verdict: the numbers are right and the cancellation is real; 2 major, 4 minor, 2 nits open.** One quoted result has
the wrong sign (item 2), and the step from "the two terms cancel, measured with H1's own response" to "not the
estimator shift" is stated as fact where the source marks it as an inference (item 1).

What was checked and holds:
- Report step: `reportguard.py make_herwigdipole.py` in a scratch copy
  (`/uscms_data/d3/srothman/vpolgen/scratch_claude/hwaz_review/run`) passes the guard and writes a
  `numbers_herwigdipole.tex` byte-identical to the one in the tree. Every macro in the text agrees with the result file
  (values below are taken from it): turn part −0.0020253 ± 0.0001983, finer cells −0.0020179, coarse −0.0023040, draw
  spread 0.0000738; turn effect +0.0019626 ± 0.0002659 (767 241 rows); kept-row shift +0.0018905 ± 0.0003072;
  flattened −0.0005010 ± 0.0001594; φ parts +0.013030 ± 0.000788 (H1), +0.003163 ± 0.000900 (P0); a₁, a₂ of
  `levelII.relative` as quoted; π-row fraction 0.031138; share (−0.0021846 + 0.0007220)/−0.0021846 = 67%. The docstring's
  line citations of `herwig_dipole.md` (:741, :830-831, :856, :866, :872, :877-878, :899, :901, :915, :925 and the moved
  v2 ones) point to the right lines; the plan is unchanged against HEAD. The plant's injected value
  −p/(2−p) = −0.0526 is correct (keep probability (1−p/2)(1 − p/(2−p) cos 2φ)); the cross term with a₂ changes it by
  2 × 10⁻⁴, below the plant's error.
- Signs. `fitShift` returns fit(gv, wVar) − fit(g, wNom) (`records.shiftWithError`, line 576: `central = fit(gv, wv) -
  fit(g, wn)`). `turnPart = fitShift(d, g, g, …, wNom=wUndo)` with `wUndo = ε(φ_ii + undo)/ε(φ_ii)`
  (`flatteningWeights` = c₀/ε) is actual − undone; `turnEffect = fitShift(dAll, harmonics(…, φ_ii + undo),
  harmonics(…, φ_ii))` is also actual − undone. Both are "what the turn does", so −0.0020 + 0.0020 is a genuine
  cancellation, and the current wording of Section 5.4 ("measured against the same candidates with the turn undone, the
  turn moves …"), of HW13 and of the conclusions has the right signs. The earlier "undoing … moves the decay-angle term
  by −(+0.0020)" would have been right for that term but left the selection term at −0.0020 in the opposite convention
  (the sentence then summed −0.0020 and −0.0020 to −0.0001). See item 8 for the source text that invites this.
- The lead's ± 0.0004 against the writer's ± 0.0002 (model ± 0.0003): the writer is right to quote stat and model
  apart as §2.7.1 does. Combined from unrounded inputs it is hypot(0.000198, 0.000279) = 0.00034, i.e. ± 0.0003
  (`\hwdAzTurnSelTotErr`); the ± 0.0004 of the lead and of §2.6's proposed HW13 wording comes from combining the rounded
  0.0002 and 0.0003. The sum's total, hypot(0.000332, 0.000279) = 0.00043, does round to 0.0004.
- Main body / appendix split: the φ part (+0.013 / +0.003) is in HW13 only; it does not change the message of Section
  5.4, so this follows the lead's rule. The residual (3.1σ) is in the main body, marked unexplained, and in the Open
  list with its inference and test.
- Build: the note builds without errors or undefined references from a scratch copy.

## 1. "Not the estimator shift" is an inference stated as a result
Severity: major
Status: resolved

Where: `sec_observables.tex:322` ("Its azimuth turn reaches both the selection and the decay-angle term, and the two
cancel") and `:330-332` ("The turn thus moves the fitted $\rhoz$ … but not the estimator shift"); `app_issues.tex:713`
(Co: "moves the selection and the decay-angle terms of its estimator shift, not the shift"); `sec_conclusions.tex:85-87`
("moves the selection and decay-angle terms of its estimator shift by … which cancel"); `app_ideas.tex:44` ("cancels in
the estimator shift").

What was measured: the turn part of the selection and the turn effect on the decay-angle side, both with H1's own
response (`rGen = rec.halves(nominal=[a.sample])`, `azimuthTests.py`), cancel. What the text concludes: the terms of
the estimator shift H1 − P0, and that shift itself, do not move. Two steps are untested:
- the WP3 decomposition uses P0's response, not H1's. §2.7.1 (line 927-928) marks the transfer as "[I] The WP3 terms
  carry the same two parts at this size; their sum, the shower truth set, does not." The note drops the [I]; HW13 Ev
  says the measurement uses H1's response, but the Co, Section 5.4, the conclusions and App. ideas state the WP3-level
  statement without qualification;
- the response term (estimator − shower truth set, −0.095) is not part of the test at all: no estimator was evaluated
  with the turn undone. "Not the estimator shift" therefore covers only selection + decay angles, i.e. the shower truth
  set. The same symmetry argument (turned decays seen through ε(φ_ii) have the distribution of unturned ones seen
  through ε(φ_i)) suggests the estimator is unaffected too, but that is an inference.

Failure scenario: a reader takes "the turn does not move H1's estimator shift" as measured, while only the shower
truth set with H1's response was measured. The size bound (both below the decay-angle term's 0.0035) is not at risk,
but the claim is stronger than its evidence. Fix: say "the shower truth set" (or "the sum of the two terms") instead of
"the estimator shift", mark the transfer to the WP3 terms (P0's response) as an inference with its test (the WP3
decomposition with the turn undone on H1's rows), and give the conclusions sentence its uncertainties.

**Reply (writer).** Fixed everywhere. Sec. 5.4: 'That the terms above, fitted with P0's response, split the same way, and that the response term, which sees only the after-shower state, is not moved by the turn either, are inferences.' The azimuth material moved out of HW13 into a new item HW19 (status open), whose Co lists this as open point (iii), with the reason no test exists on the records (the turn cannot be undone on the hadrons). App. H: 'cancels in the sum of the selection and decay-angle terms of its shift, and by inference in the shift'. Sec. 9: the sentence moved into 'First results' and ends 'that the shift itself is unaffected is an inference'.

> Reviewer: resolved. Sec. 5.4 now marks both steps (P0's response, the response term) as inferences, HW19 Co lists them as open point (iii), Sec. 9 ends "that the shift itself is unaffected is an inference". One wording remainder in Sec. 9 and App. H is item 9 (minor).

## 2. The φ part of the selection is quoted with the wrong sign
Severity: major
Status: resolved

Where: `app_issues.tex:697-699`: "Weighting the selected candidates to an efficiency flat in the azimuth moves the
$\rho_{00}$ of their hard-process truth set by $\hwdAzPhiHone$ (H1) and $\hwdAzPhiPzero$ (P0)" (+0.0130, +0.0032).

Evidence: `phiPart=fitShift(d, g, g, rGen, a.nboot, wNom=wFlat)` (`azimuthTests.py:209`), so the quoted value is
fit(unweighted) − fit(flat-weighted) = actual − flat: the contribution of the azimuth dependence to the selected
truth set. Weighting to a flat efficiency moves ρ₀₀ by −0.0130 (H1) and −0.0032 (P0). §2.7.1 names it correctly ("the
φ part of the selection"), which is also the convention in which "their difference (+0.010) is a share of H1's
selection term (+0.0384)" has the right sign; with the note's wording the difference is −0.010 against a +0.038
selection term, and the stated inference reads as contradicted.

Fix: "The azimuth dependence of the efficiency contributes \hwdAzPhiHone (H1) and \hwdAzPhiPzero (P0) to the
$\rho_{00}$ of the selected candidates' hard-process truth set (the candidates against the same candidates weighted
to an efficiency flat in the azimuth)", or keep the wording and negate the macros.

**Reply (writer).** Fixed in HW19: 'Against a selection weighted flat in the azimuth, the selection's azimuth dependence moves rho00 of the hard-process truth set of the selected candidates by +0.0130 (H1) and +0.0032 (P0)', i.e. actual minus flat, the sign of the code.

> Reviewer: resolved. HW19 "Against a selection weighted flat in the azimuth, the selection's azimuth dependence moves ... by +0.0130 / +0.0032" is actual − flat, the sign of `phiPart`.

## 3. The residual is printed so that its own pull cannot be reproduced
Severity: minor
Status: resolved

Where: `sec_observables.tex:332`, `app_issues.tex:702`, `sec_conclusions.tex:80`: "−0.0005 ± 0.0002 (3.1σ)".

Evidence: the unrounded values are −0.00050 ± 0.00016 (pull 3.14, `\hwdAzFlatPull` from unrounded values, correct);
the printed ones give 2.5σ. For a number reported as a 3σ surprise against a < 2σ prediction, a reader who divides gets
a 2.5σ "surprise". §2.7.1 quotes −0.00050 ± 0.00016. Fix: print AzFlat and AzFlatErr with five decimals
(the `put` loop of `report`, and the KNOWN entries AzFlat, AzFlatErr to 5 decimals against :915).

**Reply (writer).** Fixed: hwdAzFlat and its error print five decimals (-0.00050 +- 0.00016); KNOWN updated to the same precision.

> Reviewer: resolved. `\hwdAzFlat` −0.00050, `\hwdAzFlatErr` 0.00016 (reproduced by the report step in a scratch copy, byte-identical to the tree); KNOWN at five decimals.

## 4. Typed result numbers in HW13 and Section 5.4, one of them wrong
Severity: minor
Status: resolved

Where: `app_issues.tex:690` "the undone azimuth equals the hard-process one within $10^{-3}$\,rad in all but $10^{-4}$
of the candidates whose laboratory angle is kept"; `sec_observables.tex:328` "two thirds of it".

Evidence: the result file has `fitH1kept.undoneEqualsHardProcess.fraction1e3 = 0.9999891`, i.e. all but 1.1 × 10⁻⁵, not
10⁻⁴ (§2.7.1 says 99.999%; its "10⁻⁴" at :910 is the fraction where WP1's azimuth relation fails, a different
quantity). "two thirds" is a result typed in words while `\hwdAzPiSharePct` (67) is generated and unused. Both break
the rule that every result number in the note is generated. Fix: generate the fraction (and the 10⁻³ rad criterion, or
keep it as the stated tolerance) and use `\hwdAzPiSharePct\%`.

Related, same sentence of Section 5.4: "two thirds of it from the 3.1% of candidates whose W crossed η = 0" — both the
67% and the 3.1% are of the kept candidates (turn part −0.00218 on 643 772 rows), while "it" is the all-candidate
−0.0020. Say "of the candidates whose laboratory angle is kept".

**Reply (writer).** Fixed. The 1e-4 is replaced by the generated hwdAzUndoneFailPpm (11 per million, from fraction1e3). 'Two thirds' is replaced by hwdAzPiSharePct (67%), and the sentence now says it refers to the candidates whose laboratory angle is kept. The main body no longer quotes the share.

> Reviewer: resolved. `\hwdAzUndoneFailPpm` = 1e6 (1 − 0.9999891) = 10.9 → 11, correct; HW19 uses `\hwdAzPiSharePct` and names the kept candidates; Sec. 5.4 no longer quotes the share.

## 5. The model error of the turn part is not guarded
Severity: minor
Status: resolved

Where: `make_herwigdipole.py`, `values()` (`AzTurnSelModel`), and the KNOWN list.

Failure scenario: the model error is the change to the coarse cells; a wrong key passes the guard. Planted on a copy
(`scratch_claude/hwaz_review/mut_coarse`): replacing `turnPartCells_coarse` by `turnPartCells_finer` runs to the end
without error and writes `\hwdAzTurnSelModel{0.0001}` instead of 0.0003 (the draw spread then dominates). §2.7.1:856
records "model ± 0.0003", so it can be asserted. For comparison, a sign flip of the turn effect is caught (mutation
`mut_sign`: "known-answer check failed: AzTurnDec = -0.00196…"). `AzPiSharePct` (§2.7.1:866, "2/3") is not asserted
either. Fix: add ('AzTurnSelModel', 0.0003, 4) and ('AzPiSharePct', 67, 0) or a 2/3 check. Also, §2.7.1 defines the
model σ as the larger of the draw spread and "the change between the cell choices"; the code takes only the coarse
change (the finer change, 7 × 10⁻⁶, is smaller here, so the value does not change).

**Reply (writer).** Fixed: KNOWN has ('AzTurnSelModel', 0.0003, 4). Your planted defect (finer instead of coarse cells) now fails: 'known-answer check failed: AzTurnSelModel = 7.4e-05, recorded 0.0003' (scratch_claude/writer/mut3).

> Reviewer: resolved. Re-planted on a fresh copy (`scratch_claude/hwaz_review/mut2`): "known-answer check failed: AzTurnSelModel = 7.38e-05, recorded 0.0003". `AzPiSharePct` (and its `idPart` inputs) is still not asserted against §2.7.1:866 ("2/3"); a wrong key there would pass, but the quantity is descriptive, so this is not reopened.

## 6. The error of the sum treats two estimates on the same replicas as independent
Severity: minor
Status: resolved

Where: `make_herwigdipole.py`, `values()` (`AzSumErr = hypot(AzTurnSelErr, AzTurnDecErr)`), quoted as ± 0.0003 in Section
5.4 and HW13.

Evidence: both terms are fitted on the same 767 241 selected H1 rows with `shiftWithError(…, rng=default_rng(23),
ids=(lheRow, lheRow))` (`azimuthTests.py:75-76`), so their replicas are the same Poisson resamplings and the two
estimates are correlated; quadrature is not justified. The direction is plausibly negative (a replica with more π rows
moves both terms apart), which would make ± 0.0003 conservative, but that is an inference. The conclusion "cancel"
holds for any correlation (fully correlated errors give ± 0.0005, the sum is −0.0001). Fix: compute the sum as one
paired fit (shower harmonics unweighted against undone harmonics weighted by wUndo, the shower truth set A − C) in the
study, or state that the error assumes independence.

**Reply (writer).** Fixed in HW19: 'its error treats the two terms as independent, although both come from the same candidates and replicas, which does not affect the cancellation.' A paired error of the sum is not in the result file.

> Reviewer: resolved. HW19 states the independence assumption and that it does not affect the cancellation; the generator's docstring says the same.

## 7. Unused generated macros
Severity: nit
Status: resolved

`\hwdAzPiSharePct`, `\hwdAzSumTotErr`, `\hwdAzTurnSelTotErr` are written but used nowhere (`grep` over the note's
.tex). Use the first (item 4) and drop the others, or use them where a combined error is wanted.

**Reply (writer).** Fixed: AzTurnSelTotErr and AzSumTotErr are no longer written; AzPiSharePct is now used (HW19).

> Reviewer: resolved. `AzTurnSelTotErr` and `AzSumTotErr` are no longer written; `AzPiSharePct` is used in HW19.

## 8. The source's definition of the turn part has the opposite sign of the code
Severity: nit
Status: resolved

`planning/shower_production/herwig_dipole.md` §2.7, "Design changes": "(a) turn part of the selection: the hard-process
truth set of the selected rows weighted by ε(φ(ii) + undo)/ε(φ(ii)) … minus unweighted". The code computes unweighted
minus weighted (actual − undone), as §2.7.1's answers use it ("the turn moves H1's selection term by −0.0020"). The
note is right; the plan sentence is what made the earlier "undoing … −(+0.0020)" wording plausible. Not in the note
(the plan is not mine to edit); for the lead to correct in the study file, together with §2.6's ± 0.0004 (see the
header).

**Reply (writer).** Not mine to fix (planning/shower_production/herwig_dipole.md §2.7 is the lead's file). I pass it to the lead with the handback.

> Reviewer: resolved for this review: the note is right, the plan sentence (and §2.6's ± 0.0004) is the lead's to correct in `herwig_dipole.md`.

Round 2 (reviewer, after the replies). Checked against the tree as of the replies: report step in a fresh scratch
copy (`scratch_claude/hwaz_review/run2`) passes the guard and reproduces `numbers_herwigdipole.tex` byte-identically;
the note builds without errors or undefined references (scratch copy `b/an`). New macros checked against the result
file: `\hwdAzOwn` +0.0021 ± 0.0011 (`turnUndoneAllRows.shift`, +0.0021479 ± 0.0010635), `\hwdAzPlantFlat`
−0.0007 ± 0.0007 (`selH1plant.plantFlattenedDifference`, −0.0007198 ± 0.0006969), `\hwdAzUndoneFailPpm` 11. Process
remark: the replies are not in the `> Claude:` form and the author changed the `Status:` lines of items 1-6 (only
nits may be closed by the author); the statuses above are now the reviewer's.

## 9. Sec. 9 and App. H still call the measured terms "the terms of its shift"
Severity: minor
Status: resolved

Where: `sec_conclusions.tex:24-25` ("the Herwig dipole shower's turn of the decay azimuth therefore moves the selection
and decay-angle terms of its shift, by −0.0020 ± 0.0002 and +0.0020 ± 0.0003, which cancel as predicted"),
`app_ideas.tex:44` ("cancels in the sum of the selection and decay-angle terms of its shift, and by inference in the
shift").

"The terms of its shift" are, in Sec. 5.4 and HW13, the H1 − P0 decomposition fitted with P0's response. The numbers
quoted are H1's own terms with H1's response; that the P0-response terms split the same way is the first inference of
HW19 (iii), which these two sentences skip (only the step to the shift is marked). Fix: "moves the selection and
decay-angle terms, measured with its own response, by …", or name both inferences as Sec. 5.4 does.

> Claude: Fixed. Sec. 9 (First results): 'moves its own selection and decay-angle terms, fitted with its own response, by ... which cancel as predicted (...); that the terms of its shift with P0's response, and the shift itself, are unaffected is an inference.' App. H: 'cancels in the sum of its own selection and decay-angle terms, fitted with its own response; that the terms of its shift with P0's response, and the shift itself, are unaffected is an inference (HW19 ...)'. Sec. 5.4 already marked both steps.

> Reviewer: resolved. Sec. 9 (First results) and App. H now say "its own selection and decay-angle terms, fitted with its own response" and mark both steps (P0's response, the shift) as inferences.

## 10. The plant's flattening check is quoted in the one parameter where it cannot fail
Severity: major
Status: resolved

Where: HW19 Ev (`app_issues.tex`, "weighting the planted sample to a flat efficiency gives the same $\rho_{00}$ as
weighting the unplanted one ($\hwdAzPlantFlat\pm\hwdAzPlantFlatErr$): the reweighting removes a known dependence").

Evidence (`result_herwigdipole_v4.json`, `azimuth.selH1plant`): the plant's own effect on ρ₀₀ (`plantExpected`) is
−0.00069 ± 0.00010, and the flattened difference is −0.00072 ± 0.00070. A reweighting that removed nothing would leave
the full plant effect, −0.0007, which this test also passes at 1σ: in ρ₀₀ the check has no power, and the measured
value equals the no-removal outcome. The parameter the plant drives is Re ρ₊₋ (plant effect −0.0417 ± 0.0001); there
the flattened difference is −0.00085 ± 0.00036, i.e. 98% removed and a 2.3σ residual (§2.7.1 says this; the note
omits it). So the quoted sentence presents a non-discriminating number as the validation and drops the informative
one, which carries a 2-3σ deviation that the project rules require to be reported as a surprise, not as consistent.
Fix: quote Re ρ₊₋ (plant effect and residual, with the 2.3σ), state that in ρ₀₀ the plant (−0.0007) is below the
check's resolution, and generate both from `plantExpected` and `plantFlattenedDifference` (KNOWN against §2.7.1's
table). If the ρ₀₀ statement is kept at all, it needs the plant's ρ₀₀ effect next to it.

> Claude: Fixed (also raised by the reader, item 6). HW19 now says that the plant moves Re rho+- by -0.042 and rho00 by only -0.0007. After flattening, planted and unplanted differ by -0.0008 +- 0.0004 in Re rho+- (98% removed, the rest 2.3 sigma from zero, new macro hwdAzPlantFlatRePull) and by -0.0007 +- 0.0007 in rho00, and 'in rho00 this test resolves neither the sum nor the residual below'. The claim is now 'removes most of a known dependence'.

> Reviewer: resolved. HW19 now gives the plant's effect in both parameters (`plantExpected`: Re ρ₊₋ −0.0417, ρ₀₀ −0.00069), the Re ρ₊₋ residual with its 2.3σ, and says that in ρ₀₀ the test resolves neither the sum nor the residual. All generated; the report step reproduces the tree's numbers file byte-identically (`scratch_claude/hwaz_review/run3`). The printing of the new residual is item 13.

## 11. "Mostly P0's own decay-angle change" does not follow from the numbers
Severity: minor
Status: resolved

Where: HW19 Ev, "about all of H1's own decay-angle change ($\hwdAzOwn\pm\hwdAzOwnErr$ …), so that the H1 $-$ P0
decay-angle term of HW13 is mostly P0's own decay-angle change (an inference: the two are fitted with different
responses)".

The H1 − P0 decay-angle term is H1's own change minus P0's own change (WP3 definition, `herwig_dipole.md:258`). With
H1's own +0.0021 ± 0.0011 and the term −0.0013 ± 0.0011, P0's own would be about +0.0034 (same-response assumption):
the term is H1's turn (+0.0020) minus P0's change (+0.0034), two contributions of comparable size and opposite sign,
not "mostly" either. P0's own decay-angle change is not in the result file and not quoted, so the reader cannot
check the claim; and "about all" rests on ± 0.0011 (H1's non-turn part is +0.0002 ± 0.0011). Fix: say what the numbers
support, e.g. "so H1's decay-angle change other than the turn is consistent with zero (+0.0002 ± 0.0011); the H1 − P0
term is then H1's turn minus P0's own change (inference: different responses)", or drop the clause.

> Claude: Fixed: the 'mostly P0's own' sentence is gone. HW19 now says that the H1 - P0 decay-angle term of HW13 is this change minus P0's own, fitted with P0's response, and that P0's own change is not measured separately.

> Reviewer: resolved. The clause is gone; HW19 now states the definition (this change minus P0's own, P0's response) and that P0's own change is not measured separately.

## 12. AzOwn is asserted against a misrounded source value
Severity: nit
Status: resolved

`make_herwigdipole.py` KNOWN has ('AzOwn', 0.0022, 4) from §2.7.1:902 "+0.0022 ± 0.0011"; the file value is
+0.0021479, which rounds to +0.0021 (the macro is right). The guard passes only because the tolerance is one unit. Use
0.00215 at five decimals, and the lead may correct §2.7.1:902.

> Claude: Fixed: KNOWN has ('AzOwn', 0.00215, 5), and the docstring notes that :902 prints +0.0022 from +0.00215. The misrounding in the plan goes to the lead.

> Reviewer: resolved (KNOWN at 0.00215, five decimals).

## 13. The Re ρ₊₋ residual of the plant is printed so that its pull cannot be reproduced
Severity: minor
Status: resolved

Where: HW19 Ev, "$\hwdAzPlantFlatRe\pm\hwdAzPlantFlatReErr$ in $\Re\rho_{+-}$ (… the rest $\hwdAzPlantFlatRePull\sigma$
from zero)", printed "−0.0008 ± 0.0004 … 2.3σ".

The same defect as item 3: the unrounded values are −0.000846 ± 0.000362 (pull 2.33, correct), the printed ones give
2.0σ. A reader checking the one 2-3σ deviation of the validation gets a different number. Also, KNOWN asserts
('AzPlantFlatRe', -0.0009, 4) from §2.7.1's table, which misrounds −0.000846 (as with AzOwn, item 12); it passes only by
the one-unit tolerance. Fix: print `AzPlantFlatRe` and its error with five decimals (−0.00085 ± 0.00036) and assert
−0.00085 at five decimals.

> Claude: Fixed: hwdAzPlantFlatRe and its error print five decimals (-0.00085 +- 0.00036, pull 2.3 reproducible), and KNOWN asserts -0.000846 +- 0.000362 at six decimals; the docstring notes the misrounded -0.0009 of the plan table.

> Reviewer: resolved. `\hwdAzPlantFlatRe` −0.00085 ± 0.00036 (pull 2.3 reproducible); KNOWN at six decimals; the report step in a fresh scratch copy (`run4`) passes and reproduces the tree's numbers file byte-identically.
