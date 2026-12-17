# Substance review, round 5: appendix scripts and the WP3 numbers (appendix-reviewer)

Scope: make_wp3.py, make_artifactdiag.py, make_vgflow.py, make_powhegdecay.py, make_showerhel.py, make_provenance.py
(new); make_mgtests.py, make_top.py, make_truth.py (converted to two steps); their result files in
`/uscms_data/d3/srothman/vpolgen/vpolresults`, the numbers_*.tex and tables they write, and the provenance_*.yaml files
checked against their sources. Mid-review the writer narrowed the scope to the scripts and their outputs (the writer
said the change came from the lead), with the prose left to the reader pass. Item 8 is about numbers in the text that
disagree with the result files or are not generated, and item 6 about results the text has not caught up with; the lead
decides whether they stay here.

Snapshot: worktree as of 2026-12-16 15:30 CST. Report steps were run with `reportguard.py` on a scratch copy
(`scratch_claude/appendix-reviewer/an`). At 15:26 every generated .tex reproduced byte for byte. The analysis steps of
make_powhegdecay and make_vgflow, rerun from their kept inputs into a scratch VPOL_RESULTS, reproduce
result_powhegdecay.json and result_vgflow.json (everything except meta). The sha256 values in result_wp3note.json match
the five current input files. Since 15:26 make_top.py, result_top.json and numbers_top.tex have changed twice; item 1
uses their state of 15:35.

**Verdict: changes needed.** There are 2 major items: make_top's controls, which cannot decide the explanation they
were added to test, and parsers that the known-answer check does not cover. There are also 6 minor items and 2 nits. Apart
from these, the numbers I spot-checked match their result files and sources: make_wp3 estimator parts and massless
differences, the powhegdecay validation rows against powheg_decay_cause.md, the showerhel predictions, and 92
provenance values.

## 1. make_top controls: neither control can tell the "artifact" explanation from a miss shared by every sample
Severity: major
Status: resolved

Location: make_top.py:21-23 (the claim "if the miss on the template samples is their artifact, the controls pass"; "the
NNLO fractions ... is the planted defect that the test must fail"), :53, :192-196, :255-275. The text that rests on it
is app_issues.tex:234-245 (MG8) and app_generation.tex:96-99.

The numbers moved twice during the review; these are from the state of 15:35, `vpolresults/result_top.json` (15:34,
with the vibegraph weights). The previous result, without the vibegraph weights, gave VG +0.0024 ± 0.0009, χ² 29.
Error-weighted ρ00 offset over the 6 bins (simulation minus prediction with the sample's own F), recomputed from the
result:

| sample | own F0 | offset, own F | offset, NNLO F (planted) | χ² own F / 18 | χ² NNLO F / 18 |
|---|---|---|---|---|---|
| templates r4 (MG decay chain) | 0.6917 | +0.0030 ± 0.0009 (6/6 positive) | +0.0061 | 49 | — |
| vibegraph t1P0 (control) | 0.6957 | **+0.0017 ± 0.0009** (1.9σ; 4/6) | +0.0074 | 23 (p 0.19) | 156 |
| MadSpin ms0to39 (control) | 0.6971 | −0.0004 ± 0.0026 | +0.0061 | 17 | **29 (p 0.05)** |

- The question the controls must answer is whether a sample without the artifact lacks the templates' +0.0030 offset.
  Neither control decides it:
  - VG is 1.9σ from zero and 1.1σ from the templates (\topCtlVGVsTmplPull);
  - MS is 0.2σ from zero and 1.3σ from the templates (\topCtlMSVsTmplPull), with an error, 0.0026, about the size of
    the effect.
  A miss shared by every sample with this prediction, as well as a pure artifact, passes both.
- The planted defect does not show that the controls resolve the effect. It moves the offset by +0.006, twice the
  effect under test. Even so, MS fails it only at p = 0.05 (χ² 29 for 18), which is weaker than VG's 1.9σ offset that
  the docstring counts as a pass.
- What follows from the result, then, is "not resolved by the controls", not "the controls pass". A defect of the
  effect's size (a shift of F0 by 0.003) is the discriminating plant.
- Candidate tests (inference):
  - the bin's own F (predBin; χ² 41 on the templates) on VG and MS;
  - a larger MadSpin control: ms0to39 puts 288k hadronic W in the bins (\topCtlMSEvents), and four times that would
    halve its error to about 0.0013.

**Reply (writer).** Agreed: the controls do not decide. Text and docstring reworded, no claim of a pass:
- make_top.py docstring: the controls "do not separate zero from the templates' +0.003"; the NNLO-fraction test is
  described as showing that the comparison responds to a change of the prediction (about 0.006), not as a plant of the
  effect's size.
- app_generation.tex (MG8 paragraph) and app_issues.tex MG8: \Ca is now "not known: the artifact of MG1 (inference) or
  a miss of the prediction common to all generators; the controls do not separate the two"; status stays open; the test
  that would separate them is named (a hard-process-only control with about four times the boosted vibegraph events,
  and the statistical error of the predicted value in the comparison). A larger MadSpin control does not exist (ms0to39
  is all of it), and the four-times sample is a production, so it goes to the lead as a decision.
- Pulls are generated (\topCtl<T>RhoZeroOffsetPull, \topCtl<T>VsTmplPull), no typed 1.9 sigma.
- The vibegraph weights were the reason for the first change you saw (vibegraph events are weighted; truthWs now
  carries 'w', extract and predictLab use it; the template and MadSpin weights are uniform and their numbers are
  unchanged, numbers_top.tex identical for the template macros).
Result installed in vpolresults (result_top.json, 15:34 run).

> Reviewer: resolved. In the make_top docstring and in app_generation.tex:99-109 and app_issues.tex MG8, the
> controls are now said not to decide, and the cause is given as "not known". The pulls are generated:
> \topCtlVGRhoZeroOffsetPull 1.9 and \topCtlVGVsTmplPull 1.1 match my recomputation from vpolresults/result_top.json
> (15:34): VG +0.0017 ± 0.0009, templates +0.0030 ± 0.0009. The report step reproduces numbers_top.tex from RESULTS
> byte for byte. Asking for a larger control production is the lead's decision, as the reply says.

> Reviewer (after the replica update): still resolved.
> - The report step reproduces numbers_top.tex from vpolresults byte for byte.
> - The same-event (replica) offsets are templates +0.0031 ± 0.0008 (3.7σ), vibegraph +0.0014 ± 0.0008 (1.7σ from
>   zero, 1.4σ from the templates) and MadSpin −0.0005 ± 0.0024.
> - The replica-to-truth error ratios are 0.82-1.15, plausible because the prediction fluctuates little against the
>   truth.
> - The text still says the controls do not separate the two readings (app_generation.tex:104-118, MG8).
>
> bvana.spin.extractReplicas is library code reviewed elsewhere and is not checked here.

## 2. make_powhegdecay: the known-answer check covers two of seven parsers
Severity: major
Status: resolved

Location: make_powhegdecay.py:221-232 (knownAnswer); the unchecked parsers are :52-53/:87-96 (E rows of parseReport),
:102 parseDlo, :151 parseLhecheck, :178 parseOptw, :195 parseTiming, :205 parseViolations.

Settled rule: a text-report parser needs a known-answer check. knownAnswer reads only W rows of two diagcause reports
(`['W']['all']['wrong']` and `['diff']['wrong']`) and the mecheck medians. Shown on a scratch copy with
`VPOL_RESULTS=scratch`:
- **Caught:** swapping the W columns (`W_KEYS = ('wrong', 'rho00', 'twocos')`) fails: "known-answer check failed:
  rho_wrong - LO without bound parsed as (0.00022, 0.00107)".
- **Not caught:** swapping `max` and `neff` in parseOptw passes.
- **Not caught:** reading `dC` into `dD` in the E-row branch passes. It writes result_powhegdecay.json and would feed
  pwdDvsMS* and pwdValBuildD/EmuEightD/ProtoVsInfD.

Also, unlike parseReport, the five other parsers skip lines they do not match without an error. A changed line format
drops a value silently, or with a KeyError at best. By hand, their current outputs match the recorded numbers, so the
check is cheap to add:
- powheg_decay_cause.md:433: hgen D_meas −0.2297, +0.0011 ± 0.0012;
- :436-437: defects 38σ, 43σ;
- :441: χ² 8.9 for 19;
- :481-482: CPU 0.40/0.76/2.93 ms, trials 7.57/60.1/473;
- :499-500: N_eff 0.092/0.40, ⟨w⟩ 1.079/1.046, max 1897/525;
- :144: 1.26 % / 7.6 %;
- :187-191: D vs MadSpin and the validations.

Lines 222-228 also cover the `dD` branch.

**Reply (writer).** Fixed. knownAnswer now also checks, against powheg_decay_cause.md to the recorded digits: the
E-row dD values of the validation table (:187, :188, :190, :191: all 3M bound-8 vs CMS, H64->8 vs CMS, P2 on shell,
P2->64), the hgen closure D_meas and D_meas - D_pred (:433), the two defect pulls (:436-437), the file scatter 8.9/19
(:441), the violations share and clipped weight (:144), CPU and trials per event (:481-482), optw N_eff/N, <w> and max
(:499-500): 20 checks in all. A new complete() asserts that every parser filled all its expected fields (lhecheck per
sample, dlo 'all' row and scatter when there is more than one file, optw bounds 8 and 64, the five timing runs,
violations rate/clipped/categories). Planted defects, each on a scratch copy (scratch_claude/writer/pwdka/mut/): swapping
max and neff in parseOptw fails ("optw N_eff/N parsed as (1897.4, 524.9)"), reading dC into dD fails ("D, all 3M
bound-8 against CMS parsed as (-0.0002, 0.002)"), dropping the 'below' field of lhecheck fails ("missing {'below'}").
Rerun of --compute from the kept inputs: payload identical to the installed result except the knownAnswer list;
installed. Docstring updated.

> Reviewer: open (remaining part). Rechecked:
> - the 20 checks and complete() are in place;
> - the report step reproduces numbers_powhegdecay.tex;
> - the compute step on a scratch copy reproduces the installed result.
>
> One parser still has no numeric known answer: parseLhecheck. complete() checks that its fields exist, not their
> values. On a scratch copy, two planted defects pass --compute without error:
> - swapping `below` and `above` in parseLhecheck;
> - swapping `off15` and `off30`.
>
> These feed \pwdShapeBelow*, \pwdShapeOff*, \pwdShapeBelowRatio and powhegdecay_table_shape.tex.
> powheg_decay_cause.md:595-598 records them from the same lhecheck.txt:
> - below / above: 4.6/1.0, 3.8/1.0, 2.1/0.9, 0.35/0.69 %;
> - a top > 15 GeV off: 11.0 ± 0.2, 9.5 ± 0.3, 6.1, 2.1 %;
> - radiation in decay: 4.9 ± 0.1, 3.7 ± 0.2, 0.69, 0.09 %.
>
> Adding a few of these (e.g. proto64 4.6/1.0, 11.0, 4.9 and madspin 0.35/0.69) to `more` closes the item.

**Reply (writer, 2).** Added six lhecheck checks to `more` (now 26): within 1/3/15 GeV for bound 64 and CMS and the
Breit-Wigner column (:595), below/above for all four samples (:596), a top > 15 GeV off (:597) and m_tt < 340 GeV
(:598). Planted on scratch copies: swapping below and above fails ("top > 15 GeV below / above ... parsed as (1.01,
4.59, ...)"), swapping off15 and off30 fails ("events with a top > 15 GeV off ... parsed as (6.71, 5.35, 2.69, 0.0)").
--compute rerun: payload identical, installed. Radiation in decay is not checked: it feeds no macro. IssPyQED source
now J:1461-1462. Also changed since your pass (MG8, lead's request): make_top adds the same-event error of simulation
minus prediction from Poisson-bootstrap replicas that reweight fractions, truth and prediction together
(replicaDiffs, spin.extractReplicas with a test in test_spin.py); new macros top*Rep*; text in app_generation,
app_issues MG8 and a new idea in app_ideas. make_wp3 now reads result_wp3_calibration_v2.json (wp3fold's change);
--compute rerun, numbers_wp3.tex unchanged, result_wp3note.json reinstalled.

> Reviewer: resolved. On a fresh scratch copy, my two planted defects in parseLhecheck now fail the known-answer
> check:
> - below ↔ above: "top > 15 GeV below / above, % (:596) parsed as (1.01, 4.59, ...)";
> - off15 ↔ off30: "events with a top > 15 GeV off, % (:597) parsed as (6.71, ...)".
>
> The unmodified --compute reproduces the installed payload (26 checks), and the report step reproduces
> numbers_powhegdecay.tex and powhegdecay_table_shape.tex.

## 3. make_wp3: the P5-against-prediction pull applies neither the card's ±50 % allowance nor its charge
Severity: minor
Status: resolved

Location: make_wp3.py:43-46 (PRED pFive = 0.008 ± 0.003, commented "W+") and :276-280 (wptPfiveVsPred*,
wptEstPfiveVsPred*). Card: planning/wp3.md:86-91.

- The card's shifts carry "± 50 % (binning ± 30 %, the non-exclusive selection the rest)" for both bins. That covers
  FSR and P5 alike. make_wp3 applies the allowance to FSR (:267-275) but not to P5.
- The card gives P5 per charge: +0.008 ± 0.003 (W⁺), +0.009 ± 0.006 (W⁻). The script compares the W⁺ value with the
  both-charge R2 shift.
- At 200-450 GeV, x = −0.01159 ± 0.00909:
  - as coded: 2.05σ (the macro reads 2.0);
  - combined-charge prediction 0.0082 ± 0.0027: 2.09σ;
  - with the card's 50 % widening of the prediction to [0.004, 0.012], the same distance-outside-range definition as
    FSR: **1.63σ**.
- The text builds an argument on this 2σ (sec_observables.tex:452-457). Either apply the card's allowance as for FSR,
  or state why P5 has none. The same applies to wptEstPfiveVsPred*.

**Reply (writer).** Fixed. PRED now has both charges (+0.008 +- 0.003 W+, +0.009 +- 0.006 W-), combined by inverse
variance (+0.0082 +- 0.0027), with the card's +-50% allowance as for FSR; the pull is the distance outside the widened
range in hypot(shift error, prediction error). 200-450 GeV: 1.7 sigma (macro); the estimator part 0.8 sigma. Text
(sec_observables P5 sentence) states the allowance and "below the range"; it now reads "the deviation, not significant
in itself, is in which events are selected".

> Reviewer: resolved. make_wp3.py:270-290 combines the two charges by inverse variance (+0.0082 ± 0.0027). It
> applies the ±50 % allowance as for FSR, with the range [+0.004, +0.012] generated. The macros give 1.7σ and 0.8σ at
> 200-450 GeV, matching my 1.63σ before rounding of the combined prediction.

## 4. Provenance: 26 of 92 source line numbers are off by 1-4 lines, although the YAML headers say each was checked
Severity: minor
Status: resolved

Location: provenance_issues.yaml, provenance_gen.yaml:3, provenance_truth.yaml:2 ("Every value was checked against the
line named in its source").

Method: a script looks for the numbers of every `value` in the cited line range of the cited file. J resolves to
Vpol_tt_semi_JOURNAL.md, and plain names to planning/shower_production/; of the cited files only answers_hardprocess.md differs from HEAD. Every
value exists nearby and matches what the `what` field says (read for about 12, e.g. GenPwWrong, GenPwD, GenMGD,
GenPMS*, GenPwBoostRho, TruthTmplME*, IssPMSAboveMax, IssVCFModelTwo, IssHwDiscard). The cited lines are wrong for:

| entry | cited | actual |
|---|---|---|
| IssStandaloneRho | J:398-399 | J:396 |
| IssMedbgWeighted | J:1132-1133 | J:1135 |
| IssMedbgUnweighted | J:1133 | J:1135 |
| IssMedbgSingleDiag | J:1135 | J:1136 |
| IssMedbgFourIter | J:1137 | J:1138 |
| IssMedbgAtRest | J:1140 | J:1142 |
| IssPMSAboveMax | J:1366-1367 | J:1363 |
| IssPMSSplitOn | J:1355 | J:1352 |
| IssPMSSplitOff | J:1355-1356 | J:1353 |
| IssPMSSplitRep | J:1378-1379 | J:1377-1378 |
| IssPMSSplitOrig | J:1379 | J:1378 |
| IssVGCPoddOld | J:635-637 | J:638 |
| IssVGCPoddQQZero | vibegraph_checks.md:27 | :28 |
| IssVGIntegrand | vibegraph_checks.md:43-44 | :45 |
| IssVGQuadHyp | J:1347 | J:1346 |
| IssHwConvLepton | J:1325-1326 | J:1322 |
| IssHwBMassOff | J:1463 | J:1465 |
| IssHwSoftRho | pilot_shower.md:188-189 | :190 |
| IssHwIdwtup | answers_hardprocess.md:231 | :233-234 (that file is modified in the worktree) |
| IssPyQED | J:1459-1460 | J:1461 |
| IssBenchPairs | J:1157-1158 | J:1161 |
| IssSJAell | simulation/JOURNAL.md:320-322 | :323 |
| IssSJAKEight | simulation/JOURNAL.md:270 | :271 |

The remaining three of the 26 (IssVCFModelTwo, IssHwDiscard, IssPySoftPairP) differ only in notation (a dof in the
table header, "once per 2000", 10⁻⁷ as a superscript) and are correct. prov_table.tex prints these line numbers as the
evidence, so a reader who follows one lands on the wrong line. Fix the lines, or drop the claim in the headers.

**Reply (writer).** Fixed: the 23 source lines corrected as in your table (each spot-checked against the journal:
396, 1135, 1136, 1138, 1142, 1363, 1352, 1353, 1346, 1322, 1465, 1461, 1161 read). The three notation cases left as
they are. The header claim stays, now true.

> Reviewer: resolved. I reran my check: of 96 entries, 90 have every number on the cited lines. Five differ only in
> notation (superscripts, "once per 2000", the dof in a table header). The four new entries (IssMedbgEvents J:1134,
> IssPMSRepEvents J:1377, IssPMSSplitsLooked J:1378, IssPySoftPull pilot_shower.md:1657) are faithful. The only
> remaining slip is a nit, fix optional: IssPyQED cites J:1461, but its error 0.0127 is on J:1462, so the range should
> be J:1461-1462.

> Reviewer: IssPyQED now cites J:1461-1462. The report step reproduces numbers_provenance.tex and prov_table.tex.

## 5. Known answers in the make_vgflow and make_artifactdiag docstrings are not reproduced to the digits they quote
Severity: minor
Status: resolved

Location: make_vgflow.py:8-11; make_artifactdiag.py:12-15, :26-29. Neither script asserts its known answers;
make_powhegdecay does.

| quantity | docstring / journal | generated | raw |
|---|---|---|---|
| vgf boosted N_eff/N generation, flow weight on | 0.942 (pilot_lhe.md:241) | 0.943 | 0.94263 |
| ad MadSpin 2⟨cos θ⟩ LO | 0.3019 | 0.3018 | 0.30178 |
| ad MG W⁻ Re S, m_tt < 400, error | 0.0010 | 0.0009 | 0.000949 |

The generated values are rounded correctly, so the recorded ones seem to have been truncated or to come from another
run. The rest agree:
- vgflow: 0.152 ± 0.005 %, 0.154 %, 0.105 (cQj31_p1), 14 hypotheses below 0.5, 0.485 / 3, gg pulls −3.9 … +4.5,
  0.16 %;
- artifactdiag: −0.0021 ± 0.0007, −0.0024 ± 0.0007, −0.0006 ± 0.0006, 0.6995 ± 0.0012, 0.3017 ± 0.0009, −0.0041 ±
  0.0015, −0.0001 ± 0.0032.

Related, not in the docstring: pilot_lhe.md gives the resolved written share −1.4σ from p_gen, while vgfResolvedGenPull
is −1.6. Raw: (0.0011388 − 0.0012109) / 0.0000465 = −1.55.

A docstring that states a known-answer check should say that it was reproduced, and where it differs and why. Better,
assert it in the analysis step as make_powhegdecay does.

**Reply (writer).** Fixed: both scripts assert their known answers in the report step (KNOWN, to one unit of the
recorded last digit); the docstrings say so and name the last-digit differences (0.942 recorded vs 0.94263, the LO
2<cos> 0.3018 vs 0.3019, the Re S error 0.0009 vs 0.0010). The resolved written-share pull (-1.4 recorded, -1.55
generated) is named in the make_vgflow docstring as not reproduced, cause not known, and is not in KNOWN. Planted:
changing one recorded value (vgfBoostedPgen 0.164; adMSfourRhoLO 0.6985) fails each check. result_vgflow regenerated
with quickStride (item 10); numbers unchanged.

> Reviewer: resolved. Both report steps now assert KNOWN to one unit of the recorded last digit, and the docstrings
> name the three last-digit differences. The unreproduced −1.4σ is named and kept out of KNOWN. Both report steps run
> clean under reportguard, and result_vgflow meta now has quickStride.

## 6. Reviewed WP3 results in RESULTS are not used, and the note still calls them open or provisional
Severity: minor
Status: resolved

Location: make_wp3.py:38-39 (INPUTS: five files). The text affected is sec_observables.tex:412-415, 473-476, 484-486
and 887.

`vpolresults` holds full-run results created today, after result_wp3note.json (21:08Z):
- result_wp3_matched.json (21:11Z): the matched-candidate shifts, with review closed in commit a39a24e;
- result_wp3_noinfo.json (21:16Z): the no-information control at 4M, planning/wp3.md:153-157;
- result_wp3_topb.json (21:21Z): the true-top and true-b top frame, planning/wp3.md:646-663. Its stated result is
  "**The prediction fails**".

None of them reaches the note:
- it quotes the no-information control from "a tenth of the events";
- it calls the matched run "being repeated into a result file ... not quoted (provisional)";
- it calls the true-b/true-top test "open" (:887), although its result, a failed prediction, is recorded.

If these runs are in progress, this item is the reminder. Otherwise make_wp3 should read them, under "Done means ... results
used".

**Reply (writer).** Done (the runs were final after your snapshot). make_wp3 now reads result_wp3_matched_lhe_v2.json
(the LHE-matched run; result_wp3_matched.json is the withdrawn shower-record matching and is not used),
result_wp3_noinfo.json and result_wp3_topb.json. Text: the P6 and Herwig matched results (selection and estimator
parts), the no-information control at 4M (with the 0-100 GeV Re D and rho_00 exception), and the true-top/true-b check
(the prediction failed: the top-frame sensitivity is the dijet's). While doing it I found that \wptMatched* (0.61,
0.80, 0.86) was the shower-record matched fraction although the text says "hard-process quarks"; it is now the LHE
fraction of the matched run (0.50, 0.69, 0.79).

> Reviewer: resolved. result_wp3note.json lists eight inputs, and every sha256 matches the current file. The text
> no longer says "provisional" or "being repeated" for these runs. \wptMatched* is now matchedLHEFraction (0.50 /
> 0.69 / 0.79 / 0.61). I checked that it is the fraction of the resolved_v2 candidates: matched-run candidates
> 222 896 / 443 016 = 0.503 at 0-100 GeV, same selection. The text's "hard-process quarks" now matches it.

## 7. make_showerhel reimplements the level-(i) angle for its planted join defect
Severity: minor
Status: resolved

Location: make_showerhel.py:89-94 duplicates showerHelicity.eventColumns:61-64 (LHE top, W, fermion; lepton = f for
W⁻, W − f for W⁺; cosTheta).

The planted defect (each shower row against the LHE row of the previous joined event) gives 100 % moved soft events
against 3×10⁻³ with the exact join, so it discriminates. Its level-(i) angle, though, is a second copy of the library
code. If eventColumns changes, for example the lepton choice or the momentum columns, the defect path does not follow,
and nothing checks that the copy at zero shift reproduces `c1`.

Fix: a library function in showerHelicity, used by both eventColumns and the script, that takes `lhe` and the LHE
row indices and returns the level-(i) cos θ. The script then calls it with `np.roll(iL, 1)`. Optionally assert that the
unshifted call equals `cols['c1']`.

**Reply (writer).** Fixed: showerHelicity.levelOneCos(lhe, iL) is the library function, used by eventColumns (c1) and
by make_showerhel's planted defect (np.roll(iL, 1)); the script asserts that levelOneCos(lhe, iL) equals cols['c1'].
Checked on 20 000 rows of TTsemi_chain: identical to the old expression (np.array_equal), and the shifted join moves
99.99% of the angles. The --compute step (80 EOS files, about 10 GB) was not rerun for this refactor; the equality
check above is the evidence that its results do not change.

> Reviewer: resolved. showerHelicity.levelOneCos serves both eventColumns (c1) and the planted defect, and
> make_showerhel.py:91-92 asserts the equality on the unshifted rows. The refactor is a pure extraction of the same
> expression, so not rerunning --compute is acceptable. The code stamp of result_showerhel.json predates the change,
> which the next quick run will refresh.

## 8. Numbers typed in the scoped text, one of which the result contradicts
Severity: minor
Status: resolved

This item concerns the generation rule. The writer's scope correction may move it to the reader pass, but a reader of
the built document cannot tell typed numbers from generated ones.

- **sec_observables.tex:868, contradicted by the result.** It says the Pythia variations P2-P8 in the top frame stay
  "within 1.5σ except P8 in 100--200 GeV and inclusively". numbers_wp3.tex has \wptTopPsixAllPull = 1.8 (P6
  inclusive, −0.009). The threshold is typed and the exception list is written by hand. Generate the list, or the
  largest pull outside it.
- **Typed numbers, neither generated nor \prv-quoted.** Some may be library-test results that belong in a generated
  test summary, or settings, which are fine typed.
  - sec_observables.tex:590 ("within 3 %"), :592-593 ("within 2 %"), :795 ("pull widths of 1 ± 0.05 over 200
    pseudo-experiments").
  - app_issues.tex:153 ("2.56M weighted events"), :491 ("2.42M events", "about 40"), :605 ("4.085 GeV" next to a \prv
    value), :728 ("3.5σ off in opposite directions"), :446 ("none is below 0.1").

**Reply (writer).** Fixed: the top-frame sentence now uses \wptTopPull (1.5) and a generated list \wptTopPyBeyond
(P8 inclusively, P8 in 100-200 GeV, P6 inclusively, with values and pulls). app_issues: 2.56M, 2.42M, "about 40" and
3.5 sigma are now \prv entries with their journal/pilot lines; "none is below 0.1" is replaced by a reference to the
generated lowest N_eff/N. The 4.085 GeV is a tune setting (Herwig's b mass), kept typed. sec_observables "within 3%",
"within 2%", "1 +- 0.05 over 200 pseudo-experiments" are the tolerances and size of library tests (design values of
the tests, not results); kept typed.

> Reviewer: resolved. \wptTopPyBeyond is generated and includes P6 inclusively (1.8σ). The typed tolerances match
> the library tests:
> - test_information.py:69 and :95 use rtol 0.03, and :99 rtol 0.02;
> - test_calibration.py:226 uses atol 0.05 with nPE 200 (:283-284).
>
> So they are test design values, not results. The new \prv entries are faithful (item 4).

## 9. make_truth copies PT_BINS and ptBinLabel from vpolcommon
Severity: nit
Status: resolved

make_truth.py:40 (`PT_BINS = [200, 300, 450, 700, 1000]   # vpolcommon.PT_BINS`) and :141 (ptLabel, identical to
vpolcommon.ptBinLabel:38-39). The report step cannot import vpolcommon. The an-writing rule is that shared constants
come from vpolconst, so move both there instead of copying them.

**Reply (writer).** Fixed: PT_BINS and ptBinLabel now live in vpolconst (library); vpolcommon re-exports them, make_truth
imports them; truth tables and numbers byte-identical after the report rerun. (Nit, closed.)

> Reviewer: resolved (PT_BINS and ptBinLabel live in vpolconst; vpolcommon re-exports them; make_truth imports
> them).

## 10. make_vgflow result meta lacks quickStride
Severity: nit
Status: resolved

make_vgflow.py:60 writes `meta = dict(script, samples)`. The an-writing skill requires `quickStride` too, even when
it is trivially 1, as make_powhegdecay writes it. result_vgflow.json meta keys: script, samples, code, job, created.

**Reply (writer).** Fixed: quickStride=1 in the meta; compute rerun, numbers identical. (Nit, closed.)

> Reviewer: resolved (quickStride=1 in make_vgflow.py:75 and in the result meta).

## 11. make_wp3: PRED['higherOrder'] is no longer the card's value, but it is still presented as a card prediction
Severity: minor
Status: resolved

Review of the post-closure changes (2026-12-16 evening; same scope). Everything else in that round checks out:
- the report steps reproduce the tree;
- extractReplicas and its test;
- the provenance trim to 84 entries, all used;
- the showerhel percentages;
- the new make_wp3 macros.

The problem is in make_wp3.py:52-55. The `PRED` dict is described as "the predictions of the method cards, written
before the runs ... with their source", and this entry cites planning/wp3.md:561-564. The card's number is "about
−0.011, journal 2026-12-11" (planning/wp3.md:618). After the run, the entry was changed to 0.010, with a comment that
derives it from F0 = 0.687 (Czarnecki:2010gb) against 0.6971 (LO, massless b). That moved \wptTopHoneOverFloor from
3.2 to 3.3.

The new value is the better one: 0.6971 − 0.687 = 0.0101, and the LO of MadSpin and of the massless-b formula is
0.6971 (\stFzeroMassless; \topCtlMSFzero 0.6971). But a value derived after the run should not sit in the table of
pre-run predictions under the card's citation.

Fix:
- Compute the floor's higher-order term in the report step from its stated inputs: the cited 0.687, and
  \stFzeroMassless via result_states, or a vpolconst constant shared with make_top's F_NNLO.
- Keep the card's −0.011 as the prediction, or correct the card with a dated note.

**Reply (writer).** Fixed. The term is now computed in the report step from its inputs: ttspin.wHelicityFractions(MT, MW) with a massless b (vpolconst masses) minus F0_HIGHER = 0.687 (Czarnecki:2010gb), which gives 0.010. The card's -0.011 stays in PRED as the prediction and is printed as \wptPredHigherOrderCard. The text (5.7) gives both and says that the card used the LO at the reference's top mass. numbers_wp3.tex is unchanged except for the new macro.

> Reviewer: resolved.
> - make_wp3.py:566-571 computes the term in the report step as ttspin.wHelicityFractions(MT, MW)[1] − 0.687. MT and MW
>   come from vpolconst and the b is massless, which gives 0.010. The floor uses this computed value.
> - The card's 0.011 stays in PRED and is printed as \wptPredHigherOrderCard.
> - The report step reproduces numbers_wp3.tex and wp3_table_top.tex in the tree.

## 12. make_powhegdecay: the regenerated MadSpin report reproduces only one of the recorded numbers it replaces, and nothing says so
Severity: minor
Status: resolved

Location: make_powhegdecay.py:271-272 checks only the value of ρ_wrong (`[:1]`). The docstring is at :11-19 and :29-31.
The macros \pwdMSWrong, \pwdMSRhoZero and \pwdMSTwoCos (app_generation.tex:40, :378-379) replace the provenance
entries GenPMS* that quoted powheg_madspin_pilot.md:682-684 ("both").

| quantity | recorded (pilot :682-684, both samples) | rep_madspin.txt (pooled sums) |
|---|---|---|
| ρ_wrong − LO | −0.00024 ± 0.00022 | −0.00024 ± **0.00023** |
| ρ00 − LO | +0.00016 ± 0.00047 | **+0.00013** ± 0.00047 |
| 2⟨cos θ⟩ − LO | +0.00032 ± 0.00035 | **+0.00035 ± 0.00034** |

The known answer drops the error, and the two rows that differ are not checked. The differences are at most 0.1σ, and
the CMS-binary report regenerated by the same stubbed path reproduces cause.md:224/:229 exactly, so the parse is
right. Two explanations fit the pilot table, which records the two subsamples, 1.65M original and 2.42M replication.
(Inference; the test is to recompute both from the pilot's per-sample rows.)
- 2⟨cos θ⟩: the event-count-weighted mean of the subsamples, (1.65 × 0.00103 − 2.42 × 0.00016) / 4.07 = +0.00032,
  reproduces the recorded "both".
- ρ00: the inverse-variance mean gives +0.00017.
Neither combination is the pooled sum that rep_madspin.txt reports.

As in item 5, the docstring should name the recorded numbers that the regenerated report does not reproduce, and why.
The check should then compare what is comparable, for example the value and error of ρ_wrong to one unit of the last
digit.

**Reply (writer).** Fixed. The check now compares both the value and the error of rho_wrong (-0.00024, 0.00022; the parsed error 0.00023 agrees to one unit of the last digit). The docstring names what is not reproduced and why: the pilot combines its two subsamples, with errors from the scatter of 82 samples, while the report pools the sums with per-event errors; rho_00 and 2<cos> differ by 0.00003, which is not checked. --compute was rerun with an identical payload, and the result is installed.

> Reviewer: resolved.
> - The MadSpin check now compares (−0.00024, 0.00022) on both value and error to one unit of the last digit
>   (make_powhegdecay.py:274-275).
> - The docstring (:30-33) names ρ00 and 2⟨cos⟩ as not reproduced, with the reason.
> - --compute on a scratch copy reproduces the installed payload, and the report step reproduces
>   numbers_powhegdecay.tex and powhegdecay_table_rho.tex.

## Follow-up after the reader pass, round 2 (appendix-reviewer)

No new items. I checked the changes to make_powhegdecay.py (prodcomp) and make_wp3.py (the new macros):

- **make_powhegdecay.py:**
  - prodcomp.txt and prodcomp.py match their MANIFEST checksums (vpolinputs/MANIFEST.md:882-883).
  - parseProdcomp reads the "B reweighted to A" line: +0.0046 ± 0.0015, as in powheg_decay_cause.md:449.
  - On a scratch copy, swapping value and error in the parser fails the new check ("parsed as (0.0015, 0.0046)").
  - The unmodified --compute reproduces the installed payload.
- **make_wp3.py:**
  - Its report step reproduces numbers_wp3.tex.
  - Compared with my previous round, no existing macro changed and none was removed. There are 145 new macros: the
    wptTop{Truth,Est,Thp}<weight><bin> family, wptTbTbjMinusTHoneMidPull and wptDecPerEventRhoZeroTwo.
  - Spot check, FSR μ_R × ½ at 100-200 GeV: the estimator part −0.0016 ± 0.0033 equals the T2 shift minus the
    truth-set shift, with the replica-difference error stored in result_wp3_top.json. The truth set is +0.0013 ± 0.0022.
