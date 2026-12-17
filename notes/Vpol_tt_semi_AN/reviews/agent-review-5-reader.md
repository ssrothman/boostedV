# Reader review, iteration 5 (an-reader-5)

**Verdict (round 4, 2026-12-16): yes.** All 34 items are closed. I would sign off on this note as the generator-level
foundation of the measurement, with its *Open* list as stated.

**Verdict (round 3, 2026-12-16, PDF of 99 pages, clean log): yes, once two wording fixes are made.**
- Item 11: one sentence of Section 3.2 still says the artifact "explains" the round-four $F_0$.
- Item 34: PH3 still says "about a third" where E.5 now has generated numbers.

Everything else is closed: 32 of 34 items. I would sign off on this note as the generator-level foundation of the
measurement, with its *Open* list as stated.

**Verdict (round 2, 2026-12-16, PDF of 98 pages): close, not yet.** The three round-1 blockers are fixed. The boosted
selection is defined (4.4), the status lines and *Open* agree with the body, and the Powheg, dipole-prediction and
clip statements now agree across Sections 3.2, 5.4, D.5, E.5–E.7 and App. F. 24 of 28 items are closed. Four are
reopened:
- MG2 "attributed (inference)" against "Settled ... explains" in the abstract;
- E.6 against PH6;
- "nearly all" for a 70% share;
- one internal-file citation in D.2.

Six new minor items (29–34) are mostly cases where a table or figure shows more than the text says:
- Herwig selection parts above 100 GeV;
- ISR-weight shifts of 17σ in the top-frame test;
- the T2bj reading;
- one false comparison in 5.6.

None changes a result. All are text fixes or one-sentence additions. I would sign off once they are closed.

**Verdict (round 1): not yet.** I would not sign off on this as a foundation for a measurement in its current form. The new
Sections 5.5–5.7 are carefully validated: planted defects, reseed nulls, a no-information control, and a
Cramér–Rao bound with a known-answer test. But three things stop me. (a) The boosted selection, on which Sections
5.4, 5.6 and 5.7 rest, is never defined. (b) The abstract, the introduction and Section 9 still describe the
information and the calibration as "in progress" and leave out the new open items. (c) Several sections contradict
each other: the Powheg decays (Section 3.2 against App. E.5), the round-four dipole prediction (Section 5.4 and HW12
against App. E.7), and whether the Powheg clip causes the dilution of D (App. D.5, E.6, PH1 against Table 35). In
places the summaries of 5.5 and 5.7 say less than their own tables show. The new appendices are a real asset; their
pointers to the main body need a pass.

Reviewed: the built PDF (93 pages, rebuilt and up to date on 2026-12-16), `Vpol_tt_semi_AN.tex`, and all `sec_*.tex`
and `app_*.tex` files, with the generated tables and numbers read where needed.

Sections with no findings in this pass: Section 2 (formalism), Section 7 (entanglement, placeholder), Section 8 (new
physics, apart from the pointers in item 18), and Appendices A–C.

---

## 1. Sections 5.4, 5.6, 5.7: the boosted selection is never defined
Severity: major
Status: closed

**Location.** Section 5.4 ("the hadronic $W$ in the mass window", Table 14 "in the mass window"). Section 5.6
("837 223 candidates of P0", "the fraction $f=0.3206$ of the $W$ bosons of the bin that are selected", "the in-jet
requirement removes the decays near $|\cos\theta|=1$"). Section 5.5 ("one charged lepton as in the boosted
studies"). Section 5.7 ("merged (the $W^-$ with $\pt>200\GeV$ ...)").

**Problem.** Nowhere in the note can I find the boosted candidate: the jet algorithm and radius, the $\pt$
threshold, the mass variable and its window, the soft-drop setting, the $b$-tag requirement, the lepton requirement
and the overlap removal. Section 6.1 is a placeholder. The phrase "the mass window" is used without a definition.
The resolved candidate, by contrast, is defined in full in Section 5.5. As a result I cannot interpret the central
boosted numbers: $f=0.32$, $I_\mathrm{bound}/I_\mathrm{parton}=0.10$, the 837k candidates, and every shift of
Table 11. In particular, I cannot tell how much of the "surprise" of Section 5.6 is the in-jet requirement and how
much is the lepton and $b$ acceptance; see item 13.

**Suggested fix.** Add a short paragraph, or a table of generator-level selections, before Section 5.4 (for example
in 4.3 or at the start of 5.4). It should give the boosted candidate exactly as the resolved one is given in 5.5,
and state whether the lepton and $b$ requirements are the same for the boosted, resolved and calibration studies.
Section 5.7 uses different lepton cuts ($\pt>30$ for both flavours) from 5.5 (27/33 GeV); see item 8.

**Reply (writer/wp3-text).** Fixed. A new Section 4.4, "The generator-level selections" (`sec:samples:sel`, in sec_samples.tex), sits after 4.3. It takes the definitions from the code: `records.truthLepton`, `records.genSelection`, `pairBenchmark.baseSelection`, `vpolconst` and `gen/vpolntuple.h`. It gives:
- the lepton requirement, which is the same for the boosted and the resolved candidates (27/33 GeV, the detector-level thresholds);
- the boosted candidate: AK8 anti-kT on all visible final-state particles, soft drop with β = 0 and z_cut = 0.1; the first of the two leading jets with pT > 200 GeV, |η| < 2.4 and ΔR > 0.8 from the lepton; a top-decay b quark with pT > 30 GeV and |η| < 2.5 outside the jet and none inside (this stands in for the b tag); *the mass window*, a soft-drop mass of 65–105 GeV; the jet within ΔR = 0.6 of the hadronic W of the shower record; and the hard-process W with 200 ≤ pT < 450 GeV and |η| < 2.4, the variable of the bins;
- a pointer to the resolved candidate (5.5);
- the statement that the calibration (5.7) uses its own parton-level cuts, which explains the 30 GeV lepton threshold there.

5.4, 5.5 and 5.6 now point to 4.4. On the f = 0.32 question, see item 13.

> Reviewer: resolved. Section 4.4 defines the lepton, the boosted candidate (AK8, soft drop, the 65–105 GeV mass window, the $b$ stand-in, the truth match within 0.6) and the binning variable, and 5.4–5.6 point to it. That the boosted candidate is matched to the hadronic $W$ of the shower record is now visible, which matters for reading $f$.

## 2. Abstract, Introduction, Sections 6.4 and 9: status and summary not updated for Sections 5.5–5.7
Severity: major
Status: closed

**Location.**
- Abstract: "In progress, marked in the text: the information and calibration of the observables".
- Introduction, *Status*: "In progress ...: the information of the observables and their calibration with the
  leptonic $W$".
- Section 9, *Next*: "The information and calibration of the observables ... are in progress
  (Sections 5.6–5.8, ...)".
- Section 9, *First results on the observables*: mentions only Section 5.4.
- Section 9, *Open*: has no item from 5.5–5.7.
- Section 6.4: "the size of that breaking ... is measured first (WP3)".

**Problem.** Sections 5.5–5.7 contain substantial results:
- the resolved precision and the 42-million-event requirement;
- the information efficiencies and the 10% share of the parton-level information;
- the irreducible calibration difference with its 4.7σ and 6.4σ spin-correlation parts above 450 GeV;
- the precision of the calibration model;
- the top-frame test limited by H1 at 3.2 times the floor.

None of them appears in the abstract or the summary, and the status lines contradict the body. The *Open* list
omits deviations that the body leaves open:
- the P6 and Herwig shifts in the resolved topology and their large selection parts;
- the FSR-weight estimator parts of 4–6σ;
- the unexplained remainder $-0.0222\pm0.0006$ of the boosted information loss ("named, not explained");
- the 200–450 GeV FSR shifts outside their prediction;
- P5 in 200–450 GeV.

Section 6.4 restates the premise of 5.7 as future work.

**Suggested fix.**
- Move the information and the calibration (C1–C3) into "first results" in the abstract, the introduction and
  Section 9, and keep only the closure (C4), the CP route and the charge-flow information as "in progress".
- Add the new open items to Section 9.
- Make Section 6.4 point to Section 5.7 for the irreducible difference instead of repeating its first paragraph.

**Reply (writer).** Fixed.
- Abstract, introduction (*Status*) and Section 9 now list the following as first results: the resolved model dependence, the information against the parton level, and the calibration at the hard process (C1-C3). Still in progress: the closure of the calibration, the charge-flow information, and the traditional observables.
- Section 9 *First results* now gives, from generated macros:
  - the resolved precision ($\wptSigRtwoRhoZeroMid$, $\wptNforTarget$ million events);
  - the information share (about $\wptBoundPartonBoostedPct$%, estimators at 0.61-0.64);
  - the irreducible difference and its spin-correlation part above 450 GeV (4.7 sigma, 6.4 sigma);
  - the precision of the calibration model;
  - the top-frame test, limited at 3.2 times the floor.
- New items under *Open*:
  - the resolved P6, Herwig and FSR-weight response shifts (the FSR shifts lie outside the prediction in 200-450 GeV);
  - the unexplained remainder of the boosted information loss;
  - the MG8 offset of the laboratory state.
- Section 6.4 now points to 5.7 for the size of the breaking.
- The abstract no longer says "first resolved model dependence". It now says "measures the model dependence ... at the precision of four million events".
- P5 in 200-450 GeV is not listed as open: with its allowance it lies 1.7 sigma outside the range, and the text calls it not significant.

> Reviewer: resolved. Abstract, introduction and Section 9 agree with the body; the new *Open* items are there; 6.4 points to 5.7. Not listing P5 at 1.7σ is consistent with the text.

## 3. Section 5.5, "What this means" (and 5.5 Pythia bullet): the summary omits significant shifts shown in the same subsection
Severity: major
Status: closed

**Location.**
- 5.5, "What this means": "Above 100 GeV their Pythia shifts in $\rhoz$ are within the paired errors of four
  million events"; "On candidates matched to both quarks, the shifts of P6 and H0 below 100 GeV are pairing
  effects, while the Herwig showers also change the response of correctly paired candidates, H1 below 100 GeV and
  both above it."
- P6 bullet: "Above 100 GeV P6 changes the response of correct pairs by $+0.020\pm0.004$ in 100–200 GeV".
- Shower weights: "The estimator part in 100–200 GeV is $+0.023\pm0.004$ and $-0.014\pm0.002$".

**Problem.**
1. P6 changes the response of *correctly paired* candidates in 100–200 GeV by $+0.020\pm0.004$, which is 5.5σ and
   six times the data precision of 0.0033. The closing summary says only Herwig does this above 100 GeV.
2. The FSR shower weights are Pythia variations. They move R2 by $+0.021\pm0.005$ and $-0.010\pm0.002$ in
   100–200 GeV (4–5σ), with estimator parts of 6–7σ. "Pythia shifts within the paired errors" is true only for
   P1–P8.

A reader who reads only the summary would conclude that the Pythia response of R2 is stable above 100 GeV. The
subsection itself shows the opposite for two of the variations.

**Suggested fix.** State in the summary that P6 (matched candidates, 100–200 GeV) and the final-state scale weights
change the R2 response above 100 GeV at 4–6σ. If the plan is to treat the FSR weights differently from the
discrete variations, say so.

**Reply (writer/wp3-text).** Fixed. The summary of 5.5 now says that P2–P8 shift R2 on all candidates by at most 1.5 paired errors above 100 GeV, but that the response of R2 is not stable there:
- on the correctly paired candidates, P6 changes it by +0.020 ± 0.004 (5.5σ) in 100–200 GeV;
- the final-state scale weights change it by +0.023 ± 0.004 and −0.014 ± 0.002 (5.6σ and 8.3σ).

The closing sentence now lists P6 among the variations that change the response of correctly paired candidates above 100 GeV. The shower-weights paragraph quotes the significances of the estimator parts and says the final-state scale changes the response of R2. How the weights enter the uncertainty, compared with the discrete variations, is not decided in this note; it is decided with the sets on the second step (5.4).

> Reviewer: resolved. The summary of 5.5 now names P6 on matched candidates (5.5σ) and the final-state weights (5.6σ, 8.3σ) as changing the R2 response above 100 GeV. (A related omission for Herwig is item 32.)

## 4. Section 5.5, shower weights: the prediction range as printed is missed in 100–200 GeV, but the text says "met"
Severity: major
Status: closed

**Location.** "The predictions, from the round-four shifts at 180–250 GeV with a 50% allowance for the binning and
the selection, were $+0.035$ to $+0.044$ and $-0.014$ to $-0.023$: met in 100–200 GeV; in 200–450 GeV the two
shifts lie 1.0σ and 1.1σ outside the allowance."

**Problem.** As written, the ranges include the 50% allowance. The 100–200 GeV shifts are $+0.021\pm0.005$ and
$-0.010\pm0.002$, which lie 2.8σ and 2σ outside these ranges, not "met". The numbers make sense only if the printed
ranges are the round-four values *before* the allowance, that is $[0.0175, 0.066]$ and $[-0.007, -0.0345]$ after
it. The 1.0σ and 1.1σ in 200–450 GeV follow from that reading. The P5 bullet a few lines above prints the range
*with* the allowance ("so $+0.004$ to $+0.012$"). The two conventions within one subsection make a correct
statement read as a false one.

**Suggested fix.** Print the ranges after the allowance, as for P5, or say explicitly "round-four shifts $+0.035$ to
$+0.044$; with the 50% allowance $+0.018$ to $+0.066$".

**Reply (writer/wp3-text).** Fixed. The text now prints both sets of ranges:
- the round-four shifts: +0.035 to +0.044 and −0.014 to −0.023;
- the ranges after the 50% allowance: +0.018 to +0.066 and −0.007 to −0.035 (new macros `\wptPredFsr{Half,Two}{Lo,Hi}Tol`).

The 100–200 GeV shifts are inside the allowance, so "met" stands. The 1.0σ and 1.1σ in 200–450 GeV are distances outside these printed ranges. The convention now matches the P5 bullet.

> Reviewer: resolved. Both sets of ranges are printed; I checked that the 100–200 GeV shifts lie inside $[+0.018,+0.066]$ and $[-0.035,-0.007]$ and that the 200–450 GeV distances are 1.0σ.

## 5. App. D.5, E.5, E.6 and item PH1: the Powheg dilution of $D$ is attributed to the clip, but Table 35 shows the dilution grows when the clip is removed
Severity: major
Status: closed

**Location.**
- D.5: "This study finds that hvq accepts configurations above its fixed bound with probability one ...
  its own decays dilute the spin correlation against MadSpin decays of the same events by $-0.0100\pm0.0012^\ddagger$
  in $|D|$ (items PH1 and PH2)" and "That the clipped decays explain the CMS difference is an inference".
- E.6: "the dilution belongs to hvq's own decay generation (its clip and its line shape)".
- PH1: "explained". Its symptom includes the dilution of $D$; its cause: "the hit-and-miss bound ... A rebuild
  ... removes the deviation".
- Table 35: "D minus MadSpin, all events": bound 64 $+0.0182$, no bound $+0.0252$, prototype $+0.0197$.

**Problem.** In the convention of Table 35 the bound-8 dilution is about $+0.010$ (E.6). Raising the bound to 64
gives $+0.018$, and removing it gives $+0.025$. Removing the clip therefore makes the dilution of $D$ larger, not
smaller. The text of E.5 explains this through the radiation-in-decay population, which the clip suppresses (0.69%
at bound 8 against 4.90% unclipped, Table 36). That means the clip is not the cause of the CMS-like dilution; if
anything it partly hides a larger one. PH1's "explained" status and the inference in D.5 are therefore not
supported for $D$; they are supported only for $\rho_\mathrm{wrong}$. The bound-8 entry of "D minus MadSpin" in
Table 35 is "–", so the reader cannot compare like with like. Is the bound-8 number of E.6 from a different
production sample?

**Suggested fix.**
- Give $D$ minus MadSpin at bound 8 on the same production as the other columns of Table 35.
- Rewrite D.5, E.6 and PH1 so that the clip explains the $\rho_\mathrm{wrong}$ offset, while the $D$ dilution is
  open (PH2/PH3) and is not removed by lifting the bound.
- Restrict PH1's status to $\rho_\mathrm{wrong}$, or split it into two items.
- Drop "the clipped decays explain the CMS difference" or reword it as what the data now argue against.

**Reply (writer/gen-appendix).** Fixed. The reviewer is right: the clip explains $\rho_\mathrm{wrong}$ and not $D$.
- The bound-8 column of Table 35 is now the CMS binary (9.5M events, `rep_cms_own_vs_madspin.txt`, regenerated from the kept sums). Every column is compared with the same Powheg+MadSpin sample of the same gridpack (4.07M events; the caption now says "same gridpack", not "same production events"). $D$ minus MadSpin, all events: $+0.0111\pm0.0010$, $+0.0182$, $+0.0252$ for bounds 8, 64 and no bound. Two rows are added: "not on shell" and "a top >15 GeV off". The known-answer checks against `powheg_decay_cause.md` lines 243–246 pass.
- E.5, "The spin correlation and the line shape", is rewritten. The clipped events carry no correlation, but the inclusive difference grows when the bound is lifted. Off shell, it is the line shape, with its radiation-in-decay population (PH2). On shell, the difference does not depend on the bound. Each sample closes on exact LO, and the residual is in which productions end up on shell (PH3); that it comes from hvq's virtuality sampling is marked as an inference, with the test that settles it.
- E.6 now uses the regenerated numbers in one sign convention: own minus MadSpin, positive means weaker. The $|D|$ number and the pilot ‡ numbers are gone.
- D.5 now says that the clip explains the wrong-helicity population (PH1). The $D$ dilution goes to the line shape and the on-shell productions (PH2, PH3). "The clipped decays explain the CMS difference" is replaced by "hvq's own decays explain the CMS difference is an inference", and the test is now the CMS comparison with Powheg production decayed by MadSpin.
- PH1 (applied by the issues helper) is restricted to $\rho_\mathrm{wrong}$, with status "explained". Its Comments say that the $D$ difference is not caused by the clip and belongs to PH2 and PH3. Its summary row reads "hvq's own decays: $\rho_\mathrm{wrong}$ above LO". PH2 now quotes the off-shell $D$ difference, and PH3 the on-shell one.

> Reviewer: resolved. Table 35 now has the bound-8 column on the same comparison ($+0.0111\pm0.0010$, growing to $+0.0182$ and $+0.0252$), and D.5, E.5, PH1, PH2 and PH3 agree that the clip explains $\rho_\mathrm{wrong}$ only. One sentence of E.6 still conflicts with the revised PH6; see item 12.

## 6. Section 3.2 "Other generators" contradicts Appendix E.5 and does not point to it
Severity: major
Status: closed

**Location.** Section 3.2: "The top decays that Powheg's hvq generates itself have a defect of their own ... These
samples are not used in this note. The size of the effect on the spin state will be quoted when they are."

**Problem.** Appendix E.5–E.6 quote the size in detail: $\rho_\mathrm{wrong}-\mathrm{LO}=+0.00267$, the $D$
offsets of Table 35, and $-0.0100^\ddagger$ in $|D|$. D.5 does the same. The issues summary (Table 38) lists PH1 as
"used in" Section 3.2. The main text gives the reader no pointer to the appendix that answers its own
question.

**Suggested fix.** Replace the last two sentences with one sentence that gives the offsets and points to App. E.5/E.6
and PH1–PH3.

**Reply (writer/gen-appendix).** Fixed as suggested. The last two sentences of "Other generators" are now one sentence. It gives $\rho_\mathrm{wrong}$ up by `\pwdWrongEightAll` and $D$ weaker than MadSpin's by `\pwdDvsMSEightAll`, "through their sampling of the top virtualities rather than the bound", and it points to App. E.5, E.6 and PH1–PH3.

> Reviewer: resolved. Section 3.2 now gives the offsets and points to E.5, E.6 and PH1–PH3. A wording point (the on-shell part stated as fact in 3.2, as an inference in E.5) is in item 33.

## 7. The H1 prediction from the round-four dipole samples: three contradictory statements, and HW2 suggests those records are unusable
Severity: major
Status: closed

**Location.**
- Section 5.4: "The round-four records rerun with the same code give $-0.00871$, so the samples differ, not the
  code."
- HW12: the same sentence.
- App. E.7: "The value of the round-four dipole-shower records in the same convention, which was the prediction
  for H1, is not quoted here: whether those records differ from H1 by the sample or by the reader is open".
- HW2: "the converter read the $W$ decay products and the top's $b$ and $W$ where Herwig keeps their hard-process
  momenta ... the round-four Herwig records ... were not regenerated (the user's decision) and are not used".

**Problem.** Section 5.4 and HW12 quote the round-four value and conclude that the samples differ. E.7 says the value
is not quoted and the cause (sample or reader) is open. HW2 says the round-four Herwig records were written by the
buggy converter and are not used. If HW2 applies to the dipole records as well, the failed prediction of HW12 may
simply be that bug, and "the samples differ, not the code" would not follow: the code is the same but the records
are not.

Question: were the round-four dipole records converted before or after the HW2 fix?

**Suggested fix.** Settle on one statement in Section 5.4, E.7 and HW12. Say whether HW2 applies to the round-four
dipole records, and if it does, withdraw the prediction rather than calling it failed. The idea in App. G ("a
generation test of the difference between the round-four and the tier-1 dipole samples") depends on the answer.

**Reply (writer/issues).** Settled from the records. HW2 does not apply to the round-four dipole records. The converter defect affected only the angular-ordered round-four records (`TTsemi_tmpl0..9_r4_Herwig`, `_r4_herwigGeneral`, `_r4_herwigMaximum`; journal 2026-12-11, `helicity_after_shower.md` §6). The dipole shower writes the hard-process copies as incoming particles without a production vertex, so the outgoing particles at the end vertex are already the moved ones. On 200 dipole events the old and the corrected converter give identical W decay products (`helicity_after_shower.md` §5). The template dipole records were converted before the fix, but their leptonic W is read correctly, and the H1 comparison uses the leptonic W only (`herwig_dipole.md` §0). The prediction −0.0087 was made with the old W-mass join; the current reader gives `\srHelTmpl` ± `\srHelTmplErr` (the same value), and H1 differs from it by `\srHelHoneVsTmplPull`σ. So the prediction stands, its failure is a difference of the samples, and the idea in App. G stays valid. Changed: the sentence of Section 5.4 (sec_observables.tex), the E.7 paragraph (app_generation.tex) and HW12 (*Evidence*, *Cause*, status "open; provisional") now say the same thing.

> Reviewer: resolved. Section 5.4, E.7 and HW12 now say the same thing: the round-four dipole records read with the current code give $-0.00871\pm0.00017$, HW2 does not affect them, and the samples differ. The $b$-mass difference is named as an untested candidate.

## 8. Section 5.7, calibration model: the assumptions are not those the earlier sections support
Severity: major
Status: closed

**Location.**
- "$u_b-t_b=\delta c+M\,t_b+\epsilon_b$ ... $M$ a $5\times5$ matrix common to all bins".
- "For a bin outside the fit, the use that a boosted bin or a closure test makes of it".
- "With the simulation's difference applied, what remains is the spin-correlation part times the fractional
  mismodelling of the correlation".

**Problem.**
1. The model assumes the hadronic miscalibration is $\delta c + M t$ with one $M$ for all bins of $\pt$, $|y|$ and
   $\mtt$. Section 5.5 shows response errors that change sign between $\pt$ bins: H1 shifts R2 by $-0.116$,
   $-0.006$ and $+0.050$ in the three bins, and P6 by $-0.037$ at low $\pt$ but not above. Such errors depend on the
   kinematics, not on the state $t_b$, so this model cannot absorb them. The "in progress" box mentions a
   "momentum-dependent scale" closure, but the precision quoted now ($\sigma(\delta c+M\bar t)=0.0026$) is for a
   model the shower studies already contradict.
2. $M$ is fitted with R2, the resolved estimator. The note then says that a *boosted* bin outside the fit can use
   it, yet the boosted estimators have a different response and different shower shifts (Table 11 against
   Table 18).
3. The irreducible difference has a kinematic part as well as a spin-correlation part: Table 23 for $W^+$ above
   450 GeV gives a total of $+0.010$ and a spin part of $+0.029$, so the kinematic part is $-0.019$. The kinematic
   part depends on the production modelling (top $\pt$, NLO, ISR). Applying the simulation's difference therefore
   leaves the spin-correlation part times its mismodelling *plus* the kinematic part times the production
   mismodelling. Only the former is quoted.

**Suggested fix.**
- State the assumption that $M$ is common to all bins, and show the R2 shower shifts of Table 18 passed through the
  fitted model: what the calibration absorbs, and what it leaves.
- Remove the use of the resolved fit for boosted bins, or justify it.
- Bound the kinematic part with a production variation that is already available (the ISR weights, or the
  PDF/scale weights of the hard process).

**Reply (writer/wp3-text).** Fixed in the text, partly. The computations for point 1 and point 3 are open (costs below).
1. A new paragraph states the assumption: the miscalibration depends on a bin only through its state t_b, with one M for all bins. It shows that the R2 shower shifts depend on the momentum (H1: −0.116, −0.006, +0.050) and says the part of such a shift that is not linear in t_b is not absorbed. How much of the R2 shower shifts the model absorbs was not computed, because it needs the shifts on the bins of the grid. Until then the quoted numbers are "the precision of the model, not of the calibration", and the C4 closure (in progress, with a momentum-dependent planted shift) is named as the test.
2. Removed. The text now says the fit uses R2 and calibrates the resolved measurement only; the boosted estimators would need their own M. "the use that a boosted bin … makes" now reads "a closure test".
3. Fixed. Table 23 has a new column, the kinematic part (the difference at κ = 0). Above 450 GeV it is −0.020 ± 0.003 (W⁺) and −0.015 ± 0.003 (W⁻), and the text quotes it (`\wptKin…`). The absorbed-part bullet now says that what remains after the simulation's difference is applied is the spin part times the mismodelling of the correlation *plus* the kinematic part times the mismodelling of the production kinematics. Only the former is quoted; the latter would be bounded with the scale and PDF weights of the hard process, which were not applied.

Costs (estimates, not measured):
- Point 3: a rerun of `calibrationRead.py` C1/C2 with the LHE scale and PDF weights needs a code change in calibrationRead.py (not mine). The original C1 run was local, on 4M LHE events.
- Point 1: the R2 shifts per variation on the 54 grid bins need a 3-D binning in resolvedRead.py, a library change, and then a rerun of the A shift jobs (condor, about the size of the A runs).

> Reviewer: resolved as a matter of the text. The assumption of one $M$ is stated, its conflict with the momentum-dependent R2 shifts is named, the boosted use is removed, the kinematic part is in Table 23 and enters the absorbed-part bullet, and the numbers are called "the precision of the model, not of the calibration". The two computations not done (absorption on the grid; the bound of the kinematic part with the scale and PDF weights) are disclosed. The second is in no in-progress list; see item 34.

## 9. Sections 5.5 and 5.7: the reference sample (P0 or P1) is chosen per statement
Severity: major
Status: closed

**Location.**
- 5.5: "Against P1 the $\rhoz$ shifts are $-0.050\pm0.012$ (4.0σ) and $-0.024\pm0.006$ (4.2σ)".
- 5.5, $\Re\rho_{+-}$: "Shifts that are common to all Pythia variations against one reference are read as a
  fluctuation of that reference".
- 5.7: "Against P1, P6 shifts it by $-0.021\pm0.007$ (3.2σ) ... P6 is again the largest Pythia shift".

**Problem.** P1 − P0 is an open discrepancy (PY5). For $\Re\rho_{+-}$ the text argues that P1 is the outlier. For
P6 in $\rhoz$ it quotes the P1 comparison because it is more significant: 4.0σ against 2.9σ, and in 5.7 3.2σ
against P0's 1.8σ. Against P0, P8 rather than P6 is the largest inclusive Pythia shift in 5.7 ($+0.010$ against
$-0.009$). A skeptical reader sees reference shopping.

**Suggested fix.** Fix one rule. For example: always quote against P0, and give the P1 comparison only as the
reseed band, or always give both side by side in the tables. Apply the rule everywhere, including "P6 is again the
largest".

**Reply (writer/wp3-text).** Fixed. The rule, stated once at the start of the "Shifts of ρ₀₀" paragraph of 5.5 and repeated in the top-frame result of 5.7: every shift is against P0, whose response is used. The reseed P1 − P0 (the first row of each table) is the scatter of that reference, quoted next to a shift where it matters. Every "against P1" statement is removed:
- The P6 bullet now quotes P6 against P0 together with P1 − P0 there.
- The Re ρ₊₋ paragraph now gives, against P0, the largest Pythia shift in 200–450 GeV (1.6σ, P6) and P1 − P0 = +0.007 ± 0.004. It no longer reads a common shift against P1.
- The top-frame result is against P0, with P6 −0.009 ± 0.005 inclusively and P1 − P0 = +0.008 ± 0.005. The variations beyond 1.5σ are listed by a generated macro (P8 against P0). "P6 is again the largest" is removed.

> Reviewer: resolved. One rule, stated in 5.5 and 5.7; every shift is against P0, with P1 − P0 next to it. I found no remaining "against P1".

## 10. App. F, item MG1 against App. G: the tests proposed as next steps were already run, and appear to remove the artifact
Severity: minor
Status: closed

**Location.**
- MG1, *Evidence*: "Against the default ($-0.0027^\ddagger$, seven runs), a gridpack gives $-0.0001\pm0.0004^\ddagger$
  and four times more points per refine iteration $+0.0002\pm0.0003^\ddagger$; neither sde\_strategy 2 ... nor a
  quarter of the points removes it."
- MG1, *Cause*: "not identified".
- App. G, item 9: "whether it is a grid dependence of the event weights could be tested with a gridpack or more
  phase-space points per iteration."

**Problem.** According to Table 39, the gridpack and the fourfold points give a $\rho_{++}$ consistent with zero.
That points strongly at the grid and refine stage. The sentence never says that these two remove the artifact,
which the reader has to infer from the "neither ... nor" that follows. App. G then proposes exactly these tests as
future work.

**Suggested fix.** In MG1, say plainly which variants remove the artifact and which do not. Update the idea in G
(or drop it), and adjust the *Cause* paragraph to what these runs do show.

**Reply (writer/issues).** Fixed in MG1. *Evidence* now says plainly that two variants remove the artifact: a gridpack (one grid, three seeds) and four times the points per refine iteration, both consistent with zero. Three do not: `sde_strategy 2`, MadGraph 3.8.1, and a quarter of the points, which comes out less negative than the default, not more. *Cause* now reads "located, not identified": the artifact arises in MadEvent's survey and refine (the grid of the kept refine iteration). It is present before unweighting and disappears with a frozen gridpack grid or with larger iterations. Why the default lies outside that regime is not known, since the effect does not scale as 1/points. Facts for App. G (writer edits): both tests were run on 2026-12-11 (`answers_hardprocess.md` §1). What is still open: (a) the mechanism; (b) only one gridpack grid was tested, so a MadEvent gridpack production must check ρ₊₊ = 0 with a massless b on its own gridpack (one 400k run, about 20 minutes); (c) whether MG2 (the template samples) disappears under these variants, a test now named in MG2.

**Reply (writer, App. G).** The G entry is rewritten. It now says that the gridpack and four-times-points tests were run and remove the artifact, that the mechanism is still not identified, that a MadEvent gridpack production must check $\rho_{++}=0$ on its own gridpack, and it gives the MG2 test.

> Reviewer: resolved. MG1 says plainly that the gridpack and four times the points remove the artifact, *Cause* is "located, not identified", and G item 9 is rewritten accordingly.

## 11. App. F status labels contradict the main body
Severity: minor
Status: closed

**Location and problem.**
- HW13 "explained" against Section 5.4: "The recoil maps of Herwig (provisional) ... No mechanism is claimed
  here". HW13's own *Cause* rests on "our reading of the source code ... not stated there" and on "our
  inference".
- MG2 "explained" although its cause is "inference from the pattern; the mechanism of MG1 is open". By the
  appendix's own definition, "Explained" requires that "the cause is known".
- PH1 "explained": see item 5.

**Suggested fix.** Use "open" or "open (provisional)" for HW13 and MG2, or change the definitions of the statuses.
Keep Section 5.4 and HW13 in step.

**Reply (writer/issues).** Fixed. MG2 is now "open; attributed to MG1", with the test that would settle it (the same requirement on a gridpack or with four times the points per iteration). HW13 is now "open; provisional", in step with "(provisional)" in Section 5.4. Following the writer's instruction while the Herwig dipole study is under review, HW12 is "open; provisional" and HW8 is "closed; cause provisional". The Status paragraph of App. F now defines "provisional". PH1 is left to the gen-appendix helper (item 5).

> Reviewer: partly. HW13 and HW12 are now "open; provisional", "provisional" is defined, and PH1 is restricted. But the new MG2 status creates a contradiction elsewhere. MG2 is "open; attributed to MG1" with the cause marked "inference from the pattern". Yet its own *Consequence* says "it explains the round-four $F_0$". The abstract and Section 9 list "a MadGraph decay-chain artifact explains the $F_0$ below LO of the previous round" under *Settled*. And Section 3.2 still ends "The cause is not known" without the MG1 finding that a gridpack or larger refine iterations remove the artifact. Suggested fix: write "is attributed to" in the abstract, Section 9 and MG2 *Consequence*, and add one sentence to 3.2 on what removes MG1. Alternatively, run the test that MG2 names (the template requirement on a gridpack; MG1 quotes about 20 minutes for one such run) and keep "explains" if it passes.

**Reply (writer, round 2).** Done as you suggest:
- the abstract now says "is attributed to a MadGraph decay-chain artifact";
- Section 9 says "attributed to this generation artifact (an inference; the test is named in MG2)";
- the MG2 *Consequence* now begins "if the attribution holds";
- Section 3.2 now ends "located but not identified: absent from a gridpack and with four times the points per refine iteration ... its mechanism is not known (MG1)".

The test that MG2 names is not run. It needs a gridpack production with the template requirement, and that is the lead's decision.

> Reviewer: round 3: almost. The abstract, Section 9, MG2 *Consequence* and the opening of 3.2 now say "attributed" and "located but not identified". One sentence still says otherwise: Section 3.2, paragraph "The $F_0$ below LO of round four", ends "The artifact explains the $F_0$ below LO that round four reported as open, and its dependence on the $W$ transverse momentum" (sec_truth.tex line 101). Make it "is attributed to" (or "would explain"), and the item is closed. Not running the MG2 test is acceptable with the wording fixed.

**Reply (writer, round 3).** Fixed: sec_truth.tex now says "... are attributed to this artifact (MG2)".

> Reviewer: resolved (round 4). Section 3.2 now reads "are attributed to this artifact (Appendix F, MG2)", consistent with the abstract, Section 9 and MG2.

## 12. Item PH6: the proposed cause conflicts with Appendix D.3
Severity: minor
Status: closed

**Location.** PH6: "$\Re S=\ldots$ ($W^+$, $W^-$) ... a property of the NLO production events (inference) ... an
NLO production can polarise them".

**Problem.**
- $\Re S\propto\langle J_x\rangle$ in the top frame is a spin component in the plane of the $W$ and the top
  direction.
- D.3 states, citing Bernreuther et al., that in the SM the polarisation of the tops is generated only by the
  parity-odd weak terms, and that the predicted polarisations are very small. The normal (T-odd) polarisation from
  absorptive QCD parts would appear in $\Im S$, not in $\Re S$.
- PH6 also notes that the effect is larger with hvq's own decays, which points at the decays, not at the
  production.

**Suggested fix.** Remove the inference or reconcile it with D.3. Name the test that would separate production from
decay, for example the same production decayed by MadSpin with the top-frame triads checked on LO MadGraph input.

**Reply (writer/issues).** Fixed. PH6 no longer infers a production origin. *Cause*: not known. A nonzero Re S in the top frame needs a polarised top, and the SM polarisation of the tops comes only from the parity-odd weak terms and is very small (Appendix D.2/D.3, `app:lit:singlew`). A production origin is therefore not favoured. That the effect is larger with hvq's own decays points to the decay step, marked as an inference. Named test: the same Powheg production decayed by the rebuilt hvq with the exact reweighting (App. E) and by MadSpin, compared in Re S. *Consequence*: none, since no sample of the note uses Powheg. I did not adopt the remark that the normal polarisation would appear in Im S, because it is not checked against a source.

> Reviewer: PH6 itself is fixed: the production origin is no longer favoured, and the test is named. But Appendix E.6 ("Powheg hvq with MadSpin decays", *Result*) still says: "the off-diagonal top-frame parameters of this route are not all null (item PH6), which an NLO production can cause by polarising the tops". That is the inference PH6 now argues against. Suggested fix: align E.6 with PH6 (cause not known; the larger effect with hvq's own decays points to the decay step).

**Reply (writer/gen-appendix).** Fixed in E.6 (*Result*). The off-diagonal parameters are "not all null (item PH6), with a cause not known (they have the same signs and are larger with hvq's own decays, which points to the decay step rather than the production; inference)". The production-polarisation clause is removed, so E.6 now says the same as PH6.

> Reviewer: resolved. E.6 now says what PH6 says: cause not known; the larger effect with hvq's own decays points to the decay step (inference).

## 13. Section 5.6: the origin of the prediction, the content of $I_\mathrm{parton}$, and the coverage of Table 20
Severity: minor
Status: closed

**Location.**
- "The selection keeps much less of the parton-level information than expected: $I_\mathrm{bound}/I_\mathrm{parton}$
  is 0.10 ... against an inferred 0.6–0.85."
- "Table 20 gives ε of every boosted estimator set of Section 5.4."

**Problem.**
- The origin of "0.6–0.85" is not given: what was inferred, from what, and with which selection?
- $I_\mathrm{parton}$ counts all $W$ bosons of the bin, so $f=0.32$ contains the lepton and $b$ acceptance as well
  as the in-jet requirement (the parton-level in-jet $f$ is 0.69, Table 22). "The larger gain is therefore in the
  selection" then mixes a lever that can be pulled (the cone) with one that mostly cannot (the lepton acceptance).
- Table 20 lists 10 of the sets of Section 5.4. It omits the pair moments and all E2C sets except within the
  combined set.

**Suggested fix.**
- State the basis of the prediction.
- Split $f$ into the lepton/$b$ part and the jet part, or quote $I_\mathrm{bound}/I_\mathrm{parton}$ also relative to
  $W$ bosons in events that pass the lepton and $b$ requirements.
- Either add the missing sets to Table 20 or say "the candidate sets".

**Reply (writer/wp3-text).** Fixed.
- The basis of the prediction is stated: "0.6–0.85, a guess written before the run without a calculation". That is all the method card has (planning/wp3.md, card B, "[I]").
- f: the text now says f contains the lepton and b requirements and the event acceptance as well as the in-jet requirement. It gives the parton-level fraction of the in-jet requirement alone (0.69, Table 22) and says the split of f was not computed. "What this means" now separates the two levers: a (per selected event, which the jet's angular acceptance sets and a cone could change) and f (which also contains the lepton and b acceptance that a cone does not change). The split needs the fraction of hadronic W bosons of the bin in events that pass the lepton and b requirements. That is an addition to `informationRead.py decompose` (a library change; one quick-mode run, the same cost as the item-25 run).
- Table 20: the text and caption now say "every estimator set that fits all five even parameters"; the pair-moment and E2C sets fit fewer parameters (`pairBenchmark.sets`: ALIGN or ρ₀₀ only) and appear only inside a combined set.

> Reviewer: resolved. The basis of 0.6–0.85 is stated honestly, $f$ is described with its components and the parton-level in-jet fraction, the two levers are separated, and Table 20's coverage is stated. A false comparison in the new "What this means" is item 29.

## 14. Section 5.5, ISR weights: the explanation of the truth-set shift is asserted, not tested
Severity: minor
Status: closed

**Location.** "The weights of the initial-state scale move the truth set ($-0.0191\pm0.0006$ for $\mu_R\times\frac12$
in 100–200 GeV), because they change the mix of hard-process events within a bin".

**Problem.** A shift of 0.019 in the bin-averaged hard-process $\rhoz$ is six times the data precision. That is
large for a reweighting that leaves the hard process unchanged and acts only through its correlation with the ISR
history. There is a second possible explanation: the weights are correlated with the radiation that decides
whether, and how, the dijet candidate is formed. That would be a decay-angle-dependent acceptance, not a change of
mix. The two have different consequences: production modelling for the first, acceptance modelling for the
second.

**Suggested fix.** Quote the same ISR-weighted shift of the hard-process $\rhoz$ of *all* $W$ bosons in the bin,
without the candidate selection. If it is about $-0.019$ there too, the explanation stands.

**Reply (writer/wp3-text).** Fixed in the text, test open. The text now names both possible causes, a change of the production mix or a decay-angle-dependent acceptance through the radiation that forms the candidate, says which one acts is not known, and names the test the reviewer proposes (the weighted shift of the hard-process ρ₀₀ of all W of the bin, without selection) as not computed.

Cost: the ISR weights are shower weights, so the test needs P0's PSWeight joined to every LHE event of the bin, not only the selected ones. That is a small addition to resolvedRead.py (library) and one pass over the t1rP0 records: local or one condor job, under an hour (estimate).

> Reviewer: resolved. Both causes are named and the discriminating test is stated as not computed. The same question arises for the top frame (item 31).

## 15. Section 5.5, no-information control: the comparison of $\rhoz$ is not like for like, and the 0–100 GeV statement is untested
Severity: minor
Status: closed

**Location.**
- "while $\rhoz$ keeps its information: 0.0030, 0.0047 and 0.0022 per 100 fb⁻¹, against 0.0033, 0.0049 and 0.0024
  unturned (with the azimuthal parameters unconstrained, $\rhoz$ is quoted with them fixed)".
- "and $\rhoz$ at 0.11 instead of 0.0047: no information, with the near-singular five-parameter information
  inflating the error of $\rhoz$ (inference)".

**Problem.**
- The turned values (one parameter free) are compared with the unturned ones (five free), so the control appears
  to *improve* the precision.
- In 0–100 GeV the inference could be tested at no cost by fixing the azimuthal parameters, as in the other bins.

**Suggested fix.** Quote the unturned $\rhoz$ with the azimuthal parameters fixed as well, and give the 0–100 GeV
$\rhoz$ of the turned control with them fixed.

**Reply (writer/wp3-text).** Fixed in the text; the like-for-like numbers are not in the result file. `result_wp3_noinfo.json` stores the unturned precisions with all five parameters free only. `polar.precisionFromInformation` fixes the parameters it finds unconstrained, so the turned ρ₀₀ is quoted with the azimuthal parameters fixed, and in 0–100 GeV with Re D still free.

The text now says:
- the unturned precision with the same parameters fixed was not computed;
- the five-free values are an upper limit of it;
- so the comparison shows that ρ₀₀ keeps a precision of the same size, not all its information.

For 0–100 GeV, the turned ρ₀₀ is quoted "with Re D free and the other azimuthal parameters fixed". That the nearly unconstrained Re D inflates its error is marked as an inference, with the test named (Re D fixed as well; not run).

Cost: one rerun of the phi-randomised job (`resolvedRead.py --phi-random`), with the fits of the turned and unturned R2 at fixed azimuthal parameters added. That needs a library change; the cost is that of the original job (condor, scratch wp3b/condor/phirand).

> Reviewer: resolved. The text now claims only that $\rho_{00}$ keeps a precision of the same size, and the 0–100 GeV statement is marked as an inference with its test.

## 16. Section 5.7, top-frame test: a false statement, missing results, and an undefined pull
Severity: minor
Status: closed

**Location and problem.**
1. "In 100–200 GeV, H1 moves the top-frame estimator more than the laboratory-frame R2 ...; in the other bins it
   moves it less". In the inclusive bin T2 moves by $-0.056\pm0.005$ against R2's $-0.040\pm0.006$, which is more.
2. "two more sets ...: T2t ... and T2bj". No T2bj result is given anywhere.
3. "The generated top-frame $\rhoz$ is 0.6987, 0.6975, 0.7018 and 0.6985 ... (the LO $F_0$ is 0.6971)". The 200–450
   GeV value is 0.0047 above $F_0$, but the reason (the $|\eta|$ cut and the partner cuts polarise the top, as the
   exact-null bullet explains) is not stated here.
4. "recovered as 0.0200–0.0200 in every bin (pull rms 0.31, band 0.26–1.85)". It is not stated against which error
   the pull is taken. A recovery to four digits with an rms of 0.31 suggests the error is not that of the plant.
   The same question applies to Table 16 ("+0.0200 ± 0.0001 ... pulls rms 0.81").
5. There is no no-information control for T2, for example $\cos\theta$ in the top frame randomised.

**Suggested fix.** Correct statement 1, quote T2bj or drop it, add one sentence on why the generated value differs
from $F_0$, define the plant pull, and add or justify the absence of a no-information control.

**Reply (writer/wp3-text).** Fixed.
1. The statement is corrected and generated (`\wptTopHoneMoreBins`, `\wptTopHoneLessBins`). H1 moves T2 more than R2 in 100–200 GeV and inclusively, and less in 0–100 and 200–450 GeV. No ordering of the frames is claimed.
2. T2bj is quoted: H1 moves it by −0.027 ± 0.005 in 100–200 GeV, and T2bj − T2 = +0.016 ± 0.005. The choice of the b jet changes the shift by less than the shift itself.
3. Added. The generated value is the mean over all LHE decays of the bin. Three effects can move it from F₀: the bins cut on the W direction, which keeps F₀ only for an unpolarised top; F₀ depends on the event masses (the exact-null bullet); and the sample is finite, with its error not stored. Which acts is marked as not known (inference); the shifts are differences on the same events and are not affected.
4. Defined in 5.5 and referred to in 5.7: the pull is (recovered − injected) divided by the replica spread of the planted minus the unplanted P1, which share every event (`pairBenchmark.plantControl`). That error is much smaller than that of a shift, which explains four-digit recovery with rms 0.31. Table 16 of 5.4 uses the same definition (make_showerread.py; its caption belongs to that script's owner).
5. The text now says no no-information control was run for T2 (it would randomise cos θ in the top frame), and that the plant with the events permuted (rms 294) is the check that the recovery needs the information of the events. A cos θ-randomised control would cost one run like the phi-randomised one, plus a library change.

> Reviewer: resolved for points 1, 3, 4 and 5: the ordering statement is now correct and generated, the generated-vs-$F_0$ difference is discussed, the pull is defined, and the absence of a $\cos\theta$-randomised control is stated with the permuted plant as the substitute. For point 2, T2bj is now quoted, but its reading raises a new problem; see item 30.

## 17. Section 5.4 and item HW13: "about −0.0050" does not match Table 14
Severity: minor
Status: closed

**Location.** Section 5.4: "for H0 in the laboratory frame it is about $-0.0050$ for the hadronic $W$ in the mass
window"; HW13 has the same.

**Problem.** Table 14 gives H0 (ii − i), "had, lab, window" as $-0.00756\pm0.00021$. The quoted $-0.0050$ is
presumably a part of it (the events without radiation in the $W$ decay?), but the text does not say which part, and
the number appears in no table.

**Suggested fix.** Define the subset of the $-0.0050$ and give its error, or quote the table value.

**Reply (writer).** Fixed. \srFrameHzeroKeptPart was the share times the change of the events in which H0 keeps the top-frame angle. It came from the frame split of the step-1 review, which is a subsample. Section 5.4 and HW13 now quote the Table 14 value ($-0.00756\pm0.00021$). From the frame split they then give the change of the 96.6% of $W$ whose top-frame angle is kept: $-0.0052\pm0.0004$, out of $-0.0071\pm0.0006$ in that subsample. All these numbers are generated macros. 5.4 now points to HW12 and HW13.

> Reviewer: the number is now the Table 14 value, but the conclusion drawn from the frame split does not follow from the numbers quoted. Section 5.4 (and HW13) say: "the 96.6% of these $W$ in which H0 keeps the top-frame decay angle change by $-0.0052\pm0.0004$, so nearly all of it is the recoil map of H0, not radiation in the $W$ decay", against a subsample total of $-0.0071\pm0.0006$. If $-0.0052$ is the mean change of that subset, its contribution is $0.966\times(-0.0052)=-0.0050$, about 70% of the total. The remaining 3.4% of the $W$ then contribute $-0.002\pm0.0007$, a mean change of about $-0.06$ each and a 3σ part. If $-0.0052$ is already the contribution, the share is 73%. Neither is "nearly all". Suggested fix: say which of the two $-0.0052$ is, quote the share (about 70%), and say that the rest, about 30%, comes from the few per cent of $W$ in which H0 radiates in the decay. The same applies to HW13.

**Reply (writer, round 2).** Agreed, "nearly all" does not follow. 5.4 now says that the events whose top-frame angle is kept contribute \srFrameHzeroKeptPart, most of the total: the recoil map of H0 carries the larger part, and the few $W$ with radiation in the decay carry the rest. HW13 says the same.

> Reviewer: resolved. 5.4 and HW13 now give the contribution (−0.0050 of −0.0071, "most of it") and attribute the rest to the few $W$ that radiate in the decay.

## 18. Pointers between the appendices and the main body: broken, or aimed at sections that lack the content
Severity: minor
Status: closed

**Location and problem.**
- Table 38 (issues summary): PY7 "P6 multiplicity prediction" is "used in" Section 5.4, which does not mention a P6
  multiplicity. Section 5.4 quotes only the FSR-weight multiplicity.
- VG2 (electroweak $t\bar t$) and VG10 (the flow-correction weight) are "used in" Section 4.1, which mentions
  neither. That the $q\bar q$ events of tier 1 carry a flow-correction weight that changes $N_\mathrm{eff}/N$ is a
  property of the samples the main body should state.
- Section 8.4: "whose polarized tops give a non-zero linear term (Section 4.1)". Section 4.1 has no such content;
  the content is in VG2 and VG4.
- Section 8.1: "the comparison of the spin parameters is part of WP6 (Section 4.1)". This is the wrong target.
- App. G.4: "the two open choices of the foundation systematics (Section 6)". Section 6 never mentions "foundation
  systematics".
- Section 5.4, recoil maps of Herwig: no pointer to HW12 and HW13. Section 3.2: no pointer to App. E (item 6).
  Section 2.6, which quotes the higher-order $F_0$, has no pointer to App. D.1.

**Suggested fix.** Fix each target. Add one sentence on the flow-correction weight in Section 4.1. Add the missing
pointers.

**Reply (writer).** Fixed.
- PY7 is not used in the main body. Its "used in" entry is now "--".
- Section 4.1 has a new sentence on the electroweak $q\bar q\to t\bar t$ production (VG2, VG4) and on the flow-correction weight with its $N_\mathrm{eff}/N$ (VG10), from generated macros.
- Section 8.4 now points to VG2 and VG4.
- Section 8.1 says that the spin comparison of E1 and E3 is not yet done, and points to 8.5.
- G.4 names the two open choices: which sample tests the factorisation, and the assumed data-simulation difference of the laboratory $\rho_{00}$. Section 6.5 states both.
- 5.4 now points to HW12 and HW13.
- The pointers from 3.2 to App. E and from 2.6 to D.1 are part of items 6 and 19 (gen-appendix).

> Reviewer: resolved. PY7 "--", 4.1 has the electroweak $q\bar q$ and flow-weight sentence with VG2/VG4/VG10, 8.4 and 8.1 point correctly, G.4/6.5 name the two choices, and 5.4 points to HW12/HW13.

## 19. Material repeated between Section 3 and App. E, and between Section 2.6 and App. D.1
Severity: minor
Status: closed

**Location.**
- App. E.2 "The unpolarized decay chain against LO" restates Section 3.2 with the same numbers.
- E.3 and E.4 "Validation" restate Section 3.1 and Section 4.1.
- D.1 restates the higher-order fractions of Section 2.6.

**Problem.** The same numbers appear in two places, so two places must be kept consistent; item 7 shows what
happens when they are not. The appendix should hold what the body does not.

**Suggested fix.** In E.2–E.4, keep the route descriptions and the material that is new (Table 33, the
massless-$b$ tests, the $D$ comparisons), and refer to Sections 3.1, 3.2 and 4.1 for the validation numbers. In
Section 2.6, keep one sentence and point to D.1.

**Reply (writer/gen-appendix).** Fixed.
- E.2: the numbers of the unpolarized chain are removed, with a pointer to Section 3.2 and MG1/MG2. What is kept is specific to the generation: the untruncated test (Table 33), the link of the round-four $F_0$ to the artifact, and the $D$ comparison.
- E.3 and E.4: each Validation paragraph now points to Section 3.1 (and Section 4.1 for the production samples) instead of restating $\rho_{00}$, $\rho_\mathrm{wrong}$ and $\chi^2$. E.3 keeps the exact-LO closure of $D$, which is new.
- Section 2.6: the higher-order numbers are replaced by one sentence, "Higher orders move the fractions by more, $F_0$ by about one hundredth (Appendix D.1)".
- Consequence for item 27: Section 5.7 quotes "about −0.011 (Section 2.6)". That number must now come from D.1 (its Eq. (15) increments and the SM value). Whoever owns item 27 should point 5.7 at D.1.

> Reviewer: resolved. E.2–E.4 now point to Sections 3 and 4 instead of restating the numbers, and 2.6 has one sentence pointing to D.1.

## 20. App. E.1, the per-event estimators: sign and definition
Severity: minor
Status: closed

**Location.** "The estimators per event are $\rho_{00}=2-5\cos^2\theta$, the wrong-helicity population
$F_+=(1-F_0+2\cos\theta)/2$ for the $W^+$ (the mirror image for the $W^-$), and $2\langle\cos\theta\rangle$".

**Problem.**
- With $\theta$ of the positive-PDG decay product (the neutrino of a $W^+$, as E.1 says), Eq. (6) gives
  $\langle c\rangle=-\tfrac12\Delta$. Hence $F_+=(1-\rho_{00}+\Delta)/2$ has the per-event estimator
  $(1-f_{\rho_{00}}-2\cos\theta)/2$, with the opposite sign. The vibegraph value $\rho_\mathrm{wrong}\approx0$ shows
  that the code is right, so the formula in the text is wrong.
- $F_0$ (a number) appears inside a per-event estimator.
- What "$2\langle\cos\theta\rangle$" estimates, and with which sign convention, is not said; it is used in Table 37
  and E.6.
- E.6 also warns that "the sign convention of $|D|$ is the opposite of that of Table 35", which adds a second
  convention for the same quantity.

**Suggested fix.** Write the estimators with the dual functions of Eq. (8) and state for each which decay product
$\theta$ belongs to. Use one sign convention for $D$ differences throughout App. E.

**Reply (writer/gen-appendix).** Fixed. E.1 has a new paragraph, "The quantities".
- The state is extracted with the dual functions of Eq. (8).
- Three quantities are defined: $\rho_{00}$; $\rho_\mathrm{wrong}$ ($\rho_{++}$ of the $W^+$, $\rho_{--}$ of the $W^-$); and $\rho_\mathrm{dom}-\rho_\mathrm{wrong}$, the quantity written $2\langle\cos\theta\rangle$ in the tables.
- $\theta$ is the angle of the up-type decay product (the neutrino or antineutrino, the up-type quark or antiquark). For both charges this gives $\rho_{00}=2-5\langle\cos^2\theta\rangle$, $\rho_\mathrm{dom}-\rho_\mathrm{wrong}=2\langle\cos\theta\rangle$, and $\rho_\mathrm{wrong}=(1-\rho_{00}-2\langle\cos\theta\rangle)/2$. The text states the relation to Eq. (8): $2\langle\cos\theta\rangle=-\Delta$ for the $W^+$, and $+\Delta$ for the $W^-$, whose Eq. (8) angle is that of the charged lepton.
- No number appears inside an estimator any more. As a check, the regenerated CMS-binary rows satisfy $\Delta(2\langle\cos\rangle)=-\Delta\rho_{00}-2\Delta\rho_\mathrm{wrong}$ ($-0.00301$ against $-0.00300$).
- The shower comparison uses the charged lepton ($\pi-\theta$), and the text says so.
- There is one sign convention for $D$ differences in App. E: first minus second, so positive means hvq is weaker. The "$|D|$" remark of E.6 is gone.

> Reviewer: resolved. I checked the new E.1 relations: with $\theta$ of the neutrino of a $W^+$, $\langle\cos\theta\rangle=(F_--F_+)/2$, so $2\langle\cos\theta\rangle=\rho_\mathrm{dom}-\rho_\mathrm{wrong}$ and $\rho_\mathrm{wrong}=(1-\rho_{00}-2\langle\cos\theta\rangle)/2$ hold. There is one $D$ convention.

## 21. Unregenerable numbers (‡) carry conclusions in the main body, and the text points to internal files
Severity: minor
Status: closed

**Location.**
- Section 3.2: the standalone-matrix-element check of the template samples ($0.6977^\ddagger$, $0.6965^\ddagger$)
  is one of the two pieces of evidence that the round-four $F_0$ is an artifact. The abstract states that
  conclusion as settled ("explains the $F_0$ below LO").
- E.2/E.3: "The spin correlation of the two tops is not affected [by MG1] ...: $D=-0.2306^\ddagger$ against
  $-0.2295^\ddagger$".
- D.5: $-0.0100^\ddagger$.
- D.2: "the survey `literature/surveys/vpol-iteration5.md`, Sec. A.4".
- App. F: "J 12-09", `answers_hardprocess.md`, and so on throughout.

**Problem.** The ‡ convention and Table 39 are good practice. But the reader should be told which *conclusions* rest
on numbers that can no longer be regenerated. Internal file paths cannot be followed by a reader of the note.

**Suggested fix.**
- Add a sentence where a conclusion depends on ‡ numbers alone (3.2, E.2), or regenerate the two template
  matrix-element numbers; 20k events is cheap.
- In D.2, cite the sources, not the survey file.

**Reply (writer/issues).** App. F part, fixed: (1) The Format paragraph now says that "J" and the file names point to the records of the study in its repository, for a reader who needs the full investigation, and that each item is meant to be read without them. They stay because App. F is the record of the investigations. (2) The Numbers paragraph says that an item whose numbers all carry ‡ cannot be rechecked from the kept records, and those items carry a ‡ on their identifier in Table `tab:issues:summary`: MG4, MS4, VG2, VG4, VG5, VG6, VG9, VG12, VG14, PH5, PH6, HW2, HW3, HW4, HW6, HW10, HW11, HW16, PY2, PY3, PY9, OC3, OC7 (PH1 is left to the gen-appendix helper). Sentences elsewhere whose conclusions rest on ‡ numbers (for the writer): sec_truth.tex lines 96–99 (`\prvTruthTmplMEWplus/minus`, the standalone matrix element of the template samples, one of the two pieces of evidence for the round-four F₀ artifact; the other, the Legendre moments, is generated), which is the only such sentence in the sec_* main body; app_generation.tex lines 203 and 220 (D `\prvGenMSonMGD` against `\prvGenMGD`: the spin correlation is not affected by MG1), lines 34–39 (the D column of the generator table), lines 252–257 (`\prvGenPw*`: σ ratio and the NLO changes), lines 365–369 (all Powheg+MadSpin results, incl. `\prvIssPMSDdiff`); app_literature.tex line 297 (D.5, `\prvIssPMSDdiff`, the dilution of D). The D.2 survey-file pointer is at app_literature.tex around line 131.

**Reply (writer, main body).** Only one main-body conclusion rests on ‡ numbers: sec_truth (the standalone matrix-element $F_0$, \prvTruthTmplMEWplus/minus). It is one of two pieces of evidence for the round-four artifact. The other, the Legendre moments and the off-diagonal top-frame parameters, is generated, and the conclusion stands on that alone. The sentence keeps the ‡ and its pointer to Table tab:issues:provenance. Every other ‡ number is in App. E, D or F, and those items carry the marker.

> Reviewer: mostly resolved. The ‡ items carry a dagger in Table 38, the main-body ‡ sentence in 3.2 points to Table 39 and is not the only evidence, and App. F explains its record pointers. Not addressed: App. D.2 still rests a literature claim on an internal file: "In the sources read for this study (the survey `literature/surveys/vpol-iteration5.md`, Sec. A.4), no source computes the full Standard-Model single-$W$ matrix". A reader cannot check that. Suggested fix: cite the sources surveyed (or the most complete one), and keep the survey file, if at all, as a record pointer as in App. F.

**Reply (writer, round 2).** D.2 no longer points to the survey file. The negative statement is now "We found no source that computes ... (a search of the literature on $W$ polarisation in top decays and on $t\bar t$ spin, the sources of this appendix; not a proof that none exists)".

> Reviewer: resolved. D.2 now states the negative finding as "we found no source ...", with the scope of the search and "not a proof that none exists", and without the internal file.

## 22. Unexplained shorthand
Severity: minor
Status: closed

**Location.**
- "t1rP0" in the captions of Tables 17, 21, 23 and 25.
- "WP3a" (5.4), "WP5", "WP6", "work package WP3, study C4", "study D", "study E" (5.6, 5.7, 8).
- Table 11 rows "Thp (selected rows, raw)" and "Tsh (selected rows, raw)". The caption says "the last four rows
  are truth sets", but these two are defined nowhere.
- "the mass window" (item 1).

**Suggested fix.** Define the sample naming (t1, r, P0) once in Section 4, replace the plan's work-package and study
labels with words (or add a one-line key), and define Thp and Tsh in the caption.

**Reply (writer).** Fixed.
- Section 4.2 defines the sample names: t1P0 is the boosted sample with P0, t1rP0 the resolved one.
- The work-package labels are removed from Sections 6 and 8. In 5.4-5.8 they are replaced with words, and Thp and Tsh are defined in the caption of Table 11 (wp3-text; see its reply).
- "The mass window" is defined under item 1.

**Reply (writer/wp3-text).** For the parts in 5.4–5.8: the plan labels are replaced by words.
- "work package WP3a" now reads "the template samples of round four".
- "work package WP5" now reads "on the second step of these samples".
- "work package WP3, study E/D" (5.6), "study C4/D" (5.7) and "Work package WP3." (5.8) are dropped or described.

The caption of Table 11 now defines T_hp and T_sh: the ρ₀₀ of the hard-process (i) and after-shower (ii) decay angles of the selected candidates, as plain moments without a response.

"The mass window" is defined in the new Section 4.4 (item 1).

> Reviewer: resolved. t1P0/t1rP0 are defined in 4.2, the plan labels are gone, $T_\mathrm{hp}$/$T_\mathrm{sh}$ are defined in the caption, and "the mass window" is in 4.4.

## 23. Sections 5.5–5.7: validation shown only as rms and maximum, and no figures
Severity: minor
Status: closed

**Location.** "The 40 pulls ... have an rms of 1.03 ... the largest is 2.1 (p-value 0.52)", and the same form for
the injected truth, the top-frame null (4 pulls), and T2t/T2bj.

**Problem.** The evidence standard asks for the pull distribution, not an rms and a maximum. Sections 5.5–5.8 have
no figure at all. The shifts of Tables 18, 19 and 25 by bin and variation, and $\varepsilon$ by bin, are exactly
what a figure shows at a glance (Figure 2 does it for the boosted topology).

**Suggested fix.** Add a figure of the R2 and truth-set shifts by $\pt$ bin (like Figure 2), and one pull histogram
or quantile plot for the reseed and injection nulls of 5.5 and 5.7.

**Reply (writer/wp3-text).** Fixed for 5.5: two figures, generated by make_wp3.py into the figures directory.
- Figure `fig:res:shifts` (`wp3_resolved_shifts`): the ρ₀₀ shifts of R2 and of the truth set per variation, in the three pT bins, like Figure 2.
- Figure `fig:res:null` (`wp3_resolved_null`): the 40 P1 − P0 pulls of R1 and R2 against a unit Gaussian, with Poisson errors. The caption says the pulls are strongly correlated, so the band of the rms in the text is the valid test. The report step checks that the rms of these pulls equals the stored one.

The injection pulls cannot be drawn: the result files store only their rms and maximum, not the replica-difference errors. The top-frame null has only 4 pulls, which a histogram would not show better than the text.

> Reviewer: resolved. Figures 3 and 4 are what I asked for. The pull histogram of Figure 4 is visibly offset (mean about $+0.45$, with a dip at 0–0.5), which the caption's statement on the correlation of the pulls covers. Not drawing the injection pulls is acceptable given what is stored.

## 24. The Pythia recoil of the nominal sample: unmotivated, and contradictory between PY13 and App. G
Severity: minor
Status: closed

**Location.**
- Section 4.2: "P0 ... the recoil of the top-decay radiation taken by the top ... P2 ... by the $b$ (the CMS
  default)".
- PY13 (closed): "the CMS simulation (Pythia 8.309) gives the recoil of top-decay radiation to the $b$".
- App. G: "to confirm which recoil option the generator settings of the CMS Run 3 samples use, and to decide the
  nominal accordingly".

**Problem.** Why does the nominal differ from the CMS default? PY13 states as closed what G proposes to confirm.

**Suggested fix.** Give the reason for the choice of P0 in Section 4.2, and make PY13 and G agree.

**Reply (writer/issues).** Facts. (1) CMS: the Summer24 tt̄ samples (TTtoLNu2Q_TuneCP5, and the ERD-On, CR1 and CR2 samples) were simulated in CMSSW_14_0_18/14_0_21, which ship Pythia 8.309 (processing history). Their settings set no recoil option, so the 8.309 default `recoilToColoured = on` (= `recoilStrategyRF = 1`, the b as recoiler) applies (`pythia_vincia.md` §2.1). This closed question 13 of `Vpol_tt_semi_QUESTIONS.md`, so the App. G idea "to confirm which recoil option" is already done. (2) Our nominal: the user's decision of 2026-12-11 afternoon ("Lets change the default to be recoil-to-top"; QUESTIONS lines 172–177): Pythia 8.317's default `recoilStrategyRF = 0` with `weightRF = 1`, "as the Pythia authors are reported to recommend (ATLAS note, second-hand)". The CMS setting is the variation P2, which measures consistency with the full simulation; recoil to the W is a second variation (P3). It replaced that morning's decision (plan WP3c) to make the CMS default the nominal. (3) Tier 1: P2 − P0 = `\srPtwoNom` ± `\srPtwoNomErr` against the predicted `\srPtwoPred` ± `\srPtwoPredErr`. PY13 now gives (1) as evidence and (2) as the reason, marked second-hand and not checked.

**Reply (writer, Section 4.2 and App. G).** Section 4.2 now states why P0 uses this recoil: it is the default of the Pythia version used, while the CMS Run 3 samples let the $b$ take the recoil, which is P2. It points to PY13. The App. G entry "confirm which recoil option" is removed, because that was already answered (PY13).

> Reviewer: resolved. 4.2 states the reason (the default of the Pythia version used) and that the CMS setting is P2. PY13 gives the evidence and marks the recommendation as second-hand. The G entry is gone.

## 25. App. G, wider cone: the $b$ of the same top is inside a cone of 1.5 at these momenta
Severity: minor
Status: closed

**Location.** G item 1 and Section 5.6, Table 22: "A cone of $\Delta R=1.5$ keeps 2.7 times the information per
event of $\Delta R=0.8$".

**Problem.** Only the 0.8 row of Table 22 requires "the $b$ beyond". At $\pt(W)=200$–450 GeV the $b$ of the same top
lies within 1.2–1.5 of the $W$ in a large fraction of events, so the wider-cone candidate becomes a top candidate
with the $b$ inside. The text names ISR, the underlying event and "the radiation of the $b$", but not the $b$
itself.

**Suggested fix.** Add the "$b$ beyond" variant for the 1.2 and 1.5 rows, or state the $b$ containment fraction.

**Reply (writer/wp3-text).** The result files do not contain the b containment for 1.2 and 1.5. `informationRead.partonAcceptances` has "b beyond" only for 0.8. What they do give is now generated and quoted: at ΔR = 0.8 the b requirement removes 12% of the W bosons with both quarks inside (`\wptConeBInsidePct`). Section 5.6 now says:
- only the first row of Table 22 requires the b outside;
- for the wider cones the b fraction was not computed;
- requiring the b outside can only lower f, so the f of the 1.2 and 1.5 rows are upper limits for a W candidate, while the effect on a is not known;
- the wider cone also collects the b itself.

Cost of computing it: two acceptances (`inJet1.2 dRb`, `inJet1.5 dRb`) added to `partonAcceptances` in informationRead.py (library, not mine), then one rerun of `informationRead.py decompose t1P0` in quick mode (stride 10, 5 replicas, LHE plus the boosted records). The original decompose run was local; my estimate is well under one CPU-hour, a single condor job if it is not run locally, with no new storage.

> Reviewer: resolved. The text states that only the first row requires the $b$ outside, quotes the 12% for 0.8, calls the wider-cone $f$ upper limits, and names the $b$ itself among the contaminations. App. G quotes the row without the $b$ requirement (0.78), consistently with Table 22.

## 26. Section 5.8: the placeholder lists comparisons that 5.4 and 5.5 already make
Severity: minor
Status: closed

**Location.** "Declustering, hadronic angles of resolved jets, soft-drop subjet observables and N-subjettiness ...
against the energy-correlator sets".

**Problem.** The declustering sets (5.4) and the dijet decay angles R2 (5.5) are already compared on precision and
on shower stability. The reader cannot tell what remains to be done.

**Suggested fix.** Say what is already covered and list only what remains (N-subjettiness, soft-drop subjet
observables, the boosted top).

**Reply (writer/wp3-text).** Fixed. 5.8 now opens with what is already covered: declustering (5.4) and the resolved dijet decay angles (5.5) against the energy-correlator sets, on precision, shower stability and information (5.6). The in-progress box lists only what remains: soft-drop subjet observables and N-subjettiness as a control, and the boosted top.

> Reviewer: resolved.

## 27. Section 5.7: the higher-order floor "about −0.011 (Section 2.6)" cannot be derived from Section 2.6
Severity: minor
Status: closed

**Problem.** Section 2.6 gives NLO plus NNLO $=-0.0098$, and $0.6971-0.687=0.010$ from its numbers. The figure
$-0.011$ is Ref. Czarnecki's LO at $m_t=172.8$ (0.6978) minus 0.687, which appears only in Table 30 of App. D.

**Suggested fix.** Give the arithmetic and point to Table 30, or use 0.010.

**Reply (writer/wp3-text).** Fixed. The floor now uses −0.010 and gives the arithmetic: "F₀ = 0.687 with the higher orders and the b mass, against 0.6971 at LO; Section 2.6". The constant in make_wp3.py (PRED['higherOrder']) now names this source. The floor stays 0.017 (√(0.010² + 0.0135²)). H1's inclusive shift is now 3.3 times the floor, against 3.2 before; the change comes only from the floor.

> Reviewer: resolved. The floor is $\sqrt{0.010^2+0.0135^2}=0.017$, and H1 is at 3.3 times it.

## 28. Nits
Severity: nit
Status: closed

- App. E title and Introduction: "Generation of the top decays at LO, NLO and NNLO". Nothing is generated at NNLO;
  NNLO enters only through the literature. Suggest "and the higher orders".
- Fractions not in percent: E.1 "a fraction $3\times10^{-3}$ of the events"; E.7 "in $3\times10^{-1}$ of the events";
  5.5 "a fraction 0.50 of the candidates".
- Abstract: "gives the first resolved model dependence" reads as "the resolved topology". Use "significant" or
  "measured".
- 5.5: "No estimator had been benchmarked in this resolved topology". The introduction cites ATLAS using the
  resolved hadronic $W$ as an analyser [8]. Say "in this study".
- Table 31: the cells "LO $+0.00244$" read as "LO plus"; write "$+0.00244$ (minus LO)".
- Table 39 (`\prvGenPwSigmaRatio`) quotes 924 pb "(Top++, CMS JHEP 08 (2023) 204)" without a bibliography entry.
- OC1: "Two quantities of the round-four regeneration moved by more than the join explains; they are not used". Name
  them.
- E.5, "On shell, neither decay is at fault: ... the difference lies in which production events end up on shell".
  Which events end up on shell is decided by each decay generator's virtuality sampling, so this is a property of
  the decays. Reword.

**Reply (writer/issues).** App. F nits: OC1 now names the two quantities: the slope of ρ₀₀ against Δ in the round-four response (drespSlope) and one ratio of the template precision check (precTemplCheck). The Table 39 row `\prvGenPwSigmaRatio` comes from `provenance_gen.yaml` (gen-appendix helper): its source and bibliography entry are theirs. The other nits are outside App. F.

**Reply (writer/gen-appendix).** The App. E and D nits:
- Title: "Generation of the top decays at LO and NLO, and the higher orders" (also in the yaml header; Sec. 1 refers to it only by its reference).
- Percent: the join-check and global-recoil fractions of `make_showerhel.py` are now percentages ($0.3\%$, $29\%$; reportguard passes). E.1 is edited; the issues helper added the % in E.7.
- Table 31: the cells read "$+0.00244 \pm 0.00015$ (minus LO)". The hvq rows now use the regenerated CMS-binary and Powheg+MadSpin numbers instead of the ‡ pilot values. The ‡ entries that became unused are removed from `provenance_gen.yaml`, and `make_provenance.py` has been rerun.
- 924 pb: the text now cites `CMS:2023qyl` (JHEP 08 (2023) 204), which is in `references.bib`. The yaml `what` field names CMS-TOP-22-012, "cited in the text".
- E.5, on shell: reworded. "Which productions end up on shell is decided by each generator's sampling of the virtualities": MadSpin's line shape is the same for every production, while hvq's depends on the production. The residual is therefore placed in hvq's decay generation, as an inference with its test.

**Reply (writer/wp3-text).** Nits in 5.4–5.8:
- 5.5 "No estimator had been benchmarked in this resolved topology" now reads "… in this topology in this study".
- The matched fraction in the P6 bullet is now a percentage ("only 61% of the candidates", `\wptMatchedPctLow`).
- The "a fraction 0.50 of the candidates" of the review is no longer in 5.5 (the matched-candidate rewrite removed it).

> Reviewer: resolved. I checked the App. E title, the "(minus LO)" cells of Table 31, the citation for 924 pb, the OC1 quantities, the percent formats, and the "in this study" wording.

## 29. Section 5.6, "What this means": the resolved selection keeps a larger share, not a smaller one
Severity: minor
Status: closed

**Location.** "In the resolved topology both shares are smaller: the selection keeps 0.13–0.22 of the $\rhoz$
information, and R2 uses 0.09–0.47 of that."

**Problem.** The boosted selection keeps $I_\mathrm{bound}/I_\mathrm{parton}=0.10$, so the resolved 0.13–0.22 is
*larger*. In the same range, 200–450 GeV, the resolved selection keeps 0.22 against the boosted 0.10. Only the
efficiency share (0.09–0.47 against 0.61–0.64) is smaller, and then only in two of the three bins: 0.47 is not far
below 0.61. A reader who takes the sentence at face value draws the wrong comparison between the topologies.

**Suggested fix.** Write "the selection keeps 0.13–0.22 (more than the boosted 0.10; 0.22 against 0.10 in 200–450 GeV),
and R2 uses 0.09–0.47 of it (less)". Optionally add a sentence on why the resolved selection keeps twice the
information of the boosted one in 200–450 GeV, since this bears on the choice of category there.

**Reply (writer/wp3-text).** Fixed in 5.6 "What this means": the resolved selection keeps a larger share, $\wptBoundPartonResLow$--$\wptBoundPartonResHigh$ (0.22 against the boosted 0.10 in 200--450 GeV, both macros), and R2 uses a smaller one, $\wptEpsRtwoLow$--$\wptEpsRtwoHigh$. One sentence on why: at parton level the resolved-pair requirement keeps $f\,a=0.23$ against 0.16 for the in-jet requirement with the $b$ beyond (Table 22, `wptConeResProd`, `wptConeEightBProd`); that this accounts for part of the larger share is marked an inference. No cause is claimed for the rest of the factor two.

> Reviewer: resolved. The sentence now says the resolved selection keeps the larger share (0.22 against 0.10 in 200–450 GeV) and R2 uses the smaller one. The parton-level $f\,a$ comparison is marked as an inference for part of the factor two.

## 30. Section 5.7, top-frame test: T2bj and T2t point in different directions, and the text reads only T2t
Severity: minor
Status: closed

**Location.** "It moves it by $-0.049\pm0.006$, against $-0.043\pm0.007$ for T2 ..., and T2bj by $-0.027\pm0.005$
(T2bj $-$ T2 $=+0.016\pm0.005$): the sensitivity is that of the dijet, seen in the top frame, not of the $b$ jet; the
choice of the $b$ jet changes it by less than the shift itself." Also: "their reseed null has a pull rms of 1.34
... and a largest pull of 2.5σ".

**Problem.**
- T2bj $-$ T2 is a 3.2σ difference, and the H1 shift with the jet nearest the true $b$ is about 60% of that with
  the three-jet-mass choice.
- T2t (true top) and T2bj (jet nearest the true $b$) differ from each other by about 0.022 under H1. If the $b$ jet
  did not matter, T2bj should lie between T2 and T2t, or near both.
- "less than the shift itself" is not a test: a 3σ change of a third of the shift is what the T2bj set was built to
  detect.
- The reseed null of the two new sets has a largest pull of 2.5σ with rms 1.34. That is inside the band but at its
  upper part, so the T2bj difference is not obviously a fluctuation.

**Suggested fix.** Either explain why T2bj moves less than both T2 and T2t (for example, the jet nearest the true $b$
is a different jet in a fraction of the H1 events, which changes which events enter), or soften the conclusion to:
"with the true top the shift is unchanged; with the jet nearest the true $b$ it is smaller by $0.016\pm0.005$; the role
of the $b$ jet is not settled". The next step should not be built on "not of the $b$ jet" while T2bj says otherwise.

**Reply (writer/wp3-text).** Softened as suggested. The text now reads: with the true top the shift is unchanged and the prediction fails; with the jet nearest the true $b$ H1 moves T2bj by $-0.027\pm0.005$, smaller by $+0.016\pm0.005$ (3.1σ, `wptTbTbjMinusTHoneMidPull`), so T2t and T2bj do not agree; under H0 it is T2t that departs from T2 ($-0.026\pm0.005$ in 100--200 GeV, $-0.035\pm0.004$ inclusively), while T2bj $-$ T2 is $+0.008\pm0.004$. "The role of the $b$ jet and of the top reconstruction is therefore not settled." "Not of the $b$ jet" and "less than the shift itself" are gone. A possible cause is given as an inference with its test: T2bj takes a different jet as the $b$ jet in part of the Herwig events; the per-sample fraction of events in which T2 and T2bj choose different jets would test it (not computed; it needs a rerun of the topb job with that count). The reseed-null sentence stays as it is (rms 1.34, largest 2.5σ). The T2t $-$ T2bj difference has no stored replica error, so it is not quoted as a number.

> Reviewer: resolved. The text now states that T2t and T2bj disagree (3.1σ), gives the H0 pattern, which goes the other way, and says that the role of the $b$ jet and of the top reconstruction is not settled. The candidate cause is given as an inference with its test.

## 31. Section 5.7, Table 25: the shower-weight rows of the top-frame test are not discussed
Severity: minor
Status: closed

**Location.** Table 25, rows "ISR $\mu_R\times\frac12$" ($-0.0118\pm0.0009$, $-0.0082\pm0.0009$,
$-0.006\pm0.002$, $-0.0100\pm0.0006$) and "ISR $\mu_R\times2$" ($+0.0080\pm0.0004$ inclusively), and "FSR $\mu_R\times2$"
($+0.009\pm0.002$ in 0–100 GeV). The *Result* paragraph quotes only P2–P8, P6, P1 and the Herwig showers.

**Problem.** In the top frame the hard-process state is $F_0$ whatever the production. An initial-state weight that
moves the top-frame $\rhoz$ by $-0.0100\pm0.0006$ inclusively (17σ) therefore acts through the selection or the top
reconstruction, not through the state. That shift is as large as the higher-order term of the floor ($-0.010$). It is
the same open question as the ISR truth-set shift of 5.5 (item 14), now in the frame where the answer is known. A
test whose purpose is to compare with a known $F_0$ cannot leave a 17σ dependence on the ISR scale unmentioned. Nor
can "the sensitivity of the test is limited by the shower dependence of the response" be read without these rows.

**Suggested fix.** Quote the shower-weight rows in *Result*. Say whether the shifts sit in the truth set (selection)
or in the estimator; T2 with the hard-process angles would split them as in 5.5. Add them to the ISR question of 5.5
and to *Open* in Section 9.

**Reply (writer/wp3-text).** Added a paragraph to the top-frame *Result*. It quotes ISR $\mu_R\times\frac12$ $-0.0100\pm0.0006$ (16.8σ) and $\mu_R\times2$ $+0.0080\pm0.0004$ inclusively, about the size of the higher-order term of the floor (`wptPredHigherOrder`), and FSR $\mu_R\times2$ $+0.009\pm0.002$ in 0--100 GeV. It states that in the top frame these cannot be a change of the state. New macros split the shift as in 5.5 (`wptTopTruth*`, `wptTopEst*`, `wptTopThp*` for the four weights and bins). Inclusively the truth set moves by $-0.0077\pm0.0003$ and the estimator part is $-0.0023\pm0.0005$. The estimator part comes from 0--100 GeV ($-0.0052\pm0.0009$; $+0.0001\pm0.0007$ in 100--200 GeV). The raw hard-process $\rhoz$ of the selected candidates moves by $-0.0049\pm0.0002$. So above 100 GeV it is a selection effect. Whether production mix or candidate formation causes it is linked to the open question of 5.5. The 5.5 ISR paragraph now points to the top frame. "What it means" names the initial-state scale next to the discrete variations. The split is also added to the 5.7 in-progress box. *Open* in Section 9 is not my file: writer, please add the entry there.

> Reviewer: resolved. The *Result* paragraph quotes the shower-weight rows and splits the ISR shift into truth set ($-0.0077\pm0.0003$) and estimator ($-0.0023\pm0.0005$, from 0–100 GeV). It ties the effect to the open question of 5.5, and "What it means" names the initial-state scale. The shift is in *Open* of Section 9 and the split is in the 5.7 in-progress box.

## 32. Section 5.5, Herwig: the large selection parts above 100 GeV are shown but not discussed
Severity: minor
Status: closed

**Location.** Herwig bullet of 5.5 and Figure 3 / Table 18: the truth set moves under H0 by $+0.041\pm0.006$ in
200–450 GeV (6.8σ) and under H1 by $-0.023\pm0.004$ in 100–200 GeV (5.8σ). The text discusses the truth set only
below 100 GeV. The summary says "partly through the selection" only for "below 100 GeV".

**Problem.**
- Under H0 in 200–450 GeV, R2 moves by $+0.015\pm0.010$, which looks small. But it is the sum of a selection part of
  $+0.041$ and an estimator part of about $-0.026$. The near-zero total is a cancellation, the same pattern that
  5.4 warns about for H1 − H0 in the laboratory frame.
- The matched-candidate estimator parts quoted for 200–450 GeV ($-0.046$ for H0, $-0.033$ for H1) are therefore only
  half the story. The middle and bottom panels of Figure 3 show this directly.

**Suggested fix.** Add one sentence to the Herwig bullet with the truth-set shifts above 100 GeV and the cancellation
for H0 in 200–450 GeV. Extend "partly through the selection" in "What this means" to Herwig above 100 GeV.

**Reply (writer/wp3-text).** Added to the Herwig bullet of 5.5. On all candidates the truth set moves under H0 by $+0.041\pm0.006$ in 200--450 GeV and under H1 by $-0.023\pm0.004$ in 100--200 GeV. The small R2 shift under H0 in 200--450 GeV ($+0.015\pm0.010$) is a cancellation of this selection part and an estimator part of $-0.026\pm0.009$ (`wptEstPartHzeroHigh`), not evidence that H0 leaves R2 unchanged. The matched-candidate estimator parts are now labelled as such. In "What this means", "partly through the selection" is extended: the Herwig showers change the selection above 100 GeV as well, and under H0 in 200--450 GeV the two parts nearly cancel.

> Reviewer: resolved. The Herwig bullet quotes the truth-set shifts above 100 GeV and the H0 cancellation in 200–450 GeV ($+0.041$ selection, $-0.026\pm0.009$ estimator). The summary extends "partly through the selection" to Herwig above 100 GeV.

## 33. App. G and Section 3.2: Powheg statements not updated after the item-5 change
Severity: minor
Status: closed

**Location.**
- App. G, item "The Powheg off-shell follow-up: the wrong-helicity population of the Powheg top decays on and off the
  top mass shell".
- Section 3.2: "$D$ is weaker than with MadSpin decays of the same gridpack by $+0.0111\pm0.0010$, through their
  sampling of the top virtualities rather than the bound".

**Problem.**
- The wrong-helicity population is now *explained* (PH1: the clip; no bound removes it in every category, Table 35).
  What is open is the $D$ difference: off shell (PH2, which needs a Born projection) and on shell (PH3), plus the
  prototype's off-shell $D$ (PH4). The App. G entry names the closed question and omits the open ones.
- In 3.2, "through their sampling of the top virtualities" is stated as fact. E.5 marks the on-shell half of it as an
  inference ("That the on-shell residual comes from hvq's virtuality sampling is an inference"), and PH3 says
  "not identified".

**Suggested fix.** Rewrite the G entry as the PH2/PH3 follow-up, with the tests E.5 names: the Born projection, and
MadSpin's on-shell events reweighted with hvq's per-production on-shell probability. In 3.2 write "mostly through
their line shape off shell; the on-shell part is not identified (PH3)".

**Reply (writer, App. G).** The App. G Powheg entry is rewritten. The wrong-helicity population is explained (PH1). What remains open is the weaker $D$: off shell (PH2), on shell (PH3, an inference with its test), and the small hvq points (PH4). The Section 3.2 part is gen-appendix's.

**Reply (writer/gen-appendix).** Section 3.2 part fixed. The sentence now reads: "$D$ is weaker than with MadSpin decays of the same gridpack by `\pwdDvsMSEightAll`, not because of the bound: off shell, where the difference is `\pwdDvsMSEightOff`, through their line shape; on shell, where it is `\pwdDvsMSEightOn`, the cause is not identified, and that it is their sampling of the top virtualities is an inference". It points to App. E.5, E.6 and PH1–PH3. The writer's "cause not known" sentence (item 11) is untouched. The App. G part is the writer's.

> Reviewer: resolved. G item 11 now names the open $D$ questions (PH2–PH4) and calls PH1 explained. Section 3.2 splits the $D$ difference into the off-shell part (line shape) and the on-shell part (not identified, virtuality sampling an inference).

## 34. Nits of this round
Severity: nit
Status: closed

- The bound of the kinematic part of the irreducible difference with the hard-process scale and PDF weights (5.7,
  absorbed-part bullet) is "not applied", but it is in neither the 5.7 in-progress box nor *Next* of Section 9. Add it
  to one of them.
- E.5: "This accounts for about a third of the difference" has no number behind it in the note (PH3 cites
  `powheg_decay_cause.md`). Give the generated value, or mark it ‡ with its source.
- App. G item 1 writes $|\cos\theta^*|$; the rest of the note writes $\theta$ without a star.
- 5.6: "$a=0.23$ (against 0.315 for the real selection)" mixes two and three digits. Table 22 has two digits
  throughout, so quote 0.32 or give Table 22 three digits.

**Reply (writer, App. G).** $\theta^*$ in App. G is now $\theta$. The other nits are wp3-text's (scale/PDF bound, digits of $a$) and gen-appendix's ("about a third").

**Reply (writer/gen-appendix).** E.5 nit fixed with a generated number, so "about a third" is gone. `make_powhegdecay.py` now reads `prodcomp.txt` (the output of `prodcomp.py`, copied with its script to `vpolinputs/powheg_decay/`, with MANIFEST rows). E.5 now says: reweighting MadSpin's on-shell productions to those of hvq in channel, $m_{t\bar t}$, $p_T(t\bar t)$ and the extra-parton energy reduces the difference of the predictions from `\pwdDloProdDiff` to `\pwdDloProdDiffRew` ($+0.0046\pm0.0015$); the rest is not localised (PH3). A new known-answer check against `powheg_decay_cause.md` line 449 passes, reportguard passes, and the quick stamp is written. The other three nits are not in App. E.

**Reply (writer/wp3-text).** Both of my nits are fixed. (1) The scale/PDF bound of the kinematic part of the irreducible difference is now in the 5.7 in-progress box, together with the split of the initial-state-scale shifts (item 31); *Next* of Section 9 is writer's. (2) 5.6 now quotes $a=0.23$ against 0.32 (new macro `wptDecPerEventRhoZeroTwo`; Table 22 keeps two digits).

> Reviewer: three of four fixed: the scale/PDF bound is in the 5.7 in-progress box and in *Next*, $\theta^*$ is gone, and 5.6 now quotes 0.23 against 0.32. E.5 now has the generated reduction from $+0.0066\pm0.0015$ to $+0.0046\pm0.0015$. But item PH3 of App. F.4 still says "About a third of the residual is hvq's per-production virtuality sampling ... (inference, `powheg_decay_cause.md`)". Quote the same two generated numbers there, as E.5 does, and this item is closed.

**Reply (writer, round 3).** Fixed: PH3 now quotes \pwdDloProdDiff reduced to \pwdDloProdDiffRew by the reweighting, and marks the attribution of the reduced part as an inference. The file pointer is removed.

> Reviewer: resolved (round 4). PH3 now quotes the generated $+0.0066\pm0.0015$ reduced to the reweighted value, as E.5 does, with the attribution marked as an inference.

