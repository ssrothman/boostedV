# Substance review: the Herwig dipole study in the note (round 5)

Reviewer: herwig-delta-reviewer, 2026-12-16. Change: uncommitted diff against 3f21eaf in `notes/Vpol_tt_semi_AN/`
(make_herwigdipole.py, numbers_herwigdipole.tex, sec_observables.tex, app_issues.tex HW8/HW12/HW13 and the status
definitions, app_literature.tex, sec_conclusions.tex, app_ideas.tex, provenance_issues.yaml). Study:
`planning/shower_production/herwig_dipole.md`; result `result_herwigdipole_v2.json`.

**Verdict: ships after minor fixes. No blocking or major item.** All 29 macros match the result file after rounding
(I recomputed each, including the swap ratios 0.006345/0.009192 = 69.0% and 0.007444/0.009192 = 81.0%). The report
step passes `reportguard.py`: rc 0 on a scratch copy, and its output is identical to the committed
`numbers_herwigdipole.tex`. `make_provenance.py` regenerates `numbers_provenance.tex` and `prov_table.tex`
identically, `tools/check_docs.py` reports 0 findings, and the note builds without undefined macros (scratch build).
KNOWN can fail: six planted defects on the macros it covers all raise (H0 hadronic share read in place of the
leptonic one; `production` read in place of `actual`; the (pT, tilt) fold; the reverse fold; the H0 decomposition;
selection swapped with response). Its coverage gap is item 7.

HW13 "explained" holds. The maps are measured per event (leptonic `followsD` = 1.0 over 3 997 068 events; the
end-vertex pair on chunk 6 in 4003/4003, reproduced independently in `review_hdres/check_k1.log`) and match the
source code. The open azimuth question is about consequences, not the cause, and it is named. HW12 "explained" holds
for the item's question, why the prediction failed. The decay parts are equal, level (i) is the same, the difference
sits in the production part, and the tilt fold closes (1.0σ). The fold can fail: the (pT, cos²θ*(i)) fold stays at
3.3σ. The note does not yet carry that evidence, or the definitions it needs; see items 1 and 5.

## 1. "The b mass is not the cause" says more than the study shows, and the masses it refers to were deleted
Severity: minor
Status: resolved

`sec_observables.tex:299-304`. The change deletes the sentence that introduced the two hard-process b masses
(`\srBMassTmpl`, `\srBMassProd`) and puts "The $b$ mass is not the cause" in its place. A reader does not know which
b mass is meant, and the plain reading covers every b-mass setting. The evidence (equal decay parts, a reshuffle
below 10⁻⁴, the same level (i)) excludes only the hard-process b mass and the constituent reshuffle. The two shower
configurations also treat the b differently in the production shower. The template uses
`DipoleShowerFiveFlavours.in` with `b:NominalMass 0` and g → bb̄ initial-state kernels; H1 uses four flavours with b at
4.18 (herwig_dipole.md:205-210). The study keeps "four against five flavours" among the untested candidate settings
(:485-486). As written, the sentence rules out a candidate that the next sentence ("which setting … is not tested")
leaves open. HW12 (`app_issues.tex:638-642`) is correct, because it names the hard-process masses and the floor
before "Neither is the cause".
Fix: in sec_observables, restore the two masses and write "The hard-process $b$ mass ($\srBMassTmpl$ against
$\srBMassProd$~GeV) is not the cause …".

**Reply (writer).** Fixed. Section 5.4 and HW12 now restore the two hard-process b masses (\srBMassTmpl, \srBMassProd) and also name the fixed b-side masses of the two showers. The claim is narrowed to "do not cause the difference through the decay" (decay parts equal; reshuffle on floor events < 10⁻⁶ in H1, (2.3 ± 0.4)×10⁻⁵ in the template). The production-shower settings that differ, four against five flavours included (herwig_dipole.md:485-486), are listed as not separated in 5.4, HW12 and App. G.

> Reviewer: resolved. Section 5.4 and HW12 now name the two hard-process masses and the two fixed b-side masses, and the claim reads "do not cause the difference through the decay". The study supports exactly that. The list of settings that are not separated still leaves out the LHE input; that is new item 16.

## 2. "the mass window" labels the hard-process pT window
Severity: minor
Status: resolved

`sec_observables.tex:273` (new) gives "$\hwdHzeroKeepHadPct\%$ of the hadronic $W$ in the mass window", and HW13
(`app_issues.tex:657`) gives "(hadronic, window)". The share is computed in the hard-process window
$200\le p_T<450$ GeV, $|\eta|<2.4$ (`recoilRead.py:195`; herwig_dipole.md:355). `sec_samples.tex:150` defines "the
mass window" as the soft-drop jet mass in 65–105 GeV, a different selection. The label is inherited: line 285
(`\srTruthHzeroHadWindow`, made from `'had_lab pt200-450'` in `make_showerread.py:726`) and the caption of
`tab:model:truth` already use it. The new sentence repeats the error.
Fix: write "in the $\pt$ window ($200\le\pt<450\GeV$, $|\eta|<2.4$)" here and in HW13, and correct line 285 and the
caption in the same edit.

**Reply (writer).** Fixed. 5.4 now reads "hadronic W with 200 < pT < 450 GeV and |η| < 2.4" and later "in the pT window"; HW13 says "(hadronic, 200<pT(W)<450 GeV, |η|<2.4)"; the caption of tab:model:truth says "in the window 200 < pT(W) < 450 GeV, |η| < 2.4 of the hard process". I checked the selection in recoilRead.py:195 (had_ptW1, had_etaW1).

> Reviewer: resolved. 5.4, HW13 and the caption of tab:model:truth now give the pT window (200–450 GeV, |η| < 2.4), and no "mass window" remains in the Herwig passages. `\srFrameHzeroWindowEvents` (260 624) and the new frame-split macros match `step1_review/frame.log`, and frame.py's criterion is |Δθ| < 10⁻⁶ on θ, as 5.4 says.

## 3. The azimuth relation is stated without its π term, and for "all" events
Severity: minor
Status: resolved

`sec_observables.tex:274-276` and `app_issues.tex:652` say that the decay azimuth "turns by $-\Delta\phi_W$ … the
leptonic $W$ in all of 4.0M events". The study's relation (herwig_dipole.md:45) has a term of π when the sign of the
W's $p_z$ changes, which happens in 3.5% of events (:50). The library test checks "plus π across hemispheres"
(:178). The result file gives `azimuthOnD` = 0.99985 for H1 leptonic, not 1. The script generates
`\hwdHoneAzimuthPct` (99.99) and the text does not use it. A turn by π flips the sign of cos φ, so the omission
matters for the open question the note names: the effect of the azimuth turn on the estimators (HW13, app_ideas).
Fix: "turns by $-\Delta\phi_W$, plus $\pi$ where the $W$ changes hemisphere (our convention takes $x$ toward the
beam on the parent's side)". Keep "all" for the polar angle (`followsD` = 1.0) and give the azimuth
$\hwdHoneAzimuthPct\%$.

**Reply (writer).** Fixed. 5.4 and HW13 now state the π term ("and by π more when p_z of the W changes sign") and quote \hwdHoneAzimuthPct (99.99%) for the relation; "all of 4.0M events" now refers only to following D.

> Reviewer: resolved. The π term is stated, 99.99% is quoted for the relation, and "all" now refers to following D only. I checked the current map description numerically with `recoilMaps.dipoleCarry` on a parent turned by 0.4 rad in azimuth at Θ = 0.3, 1.0 and 1.4. Our azimuth turns by exactly −0.400, and θ is kept to 10⁻¹⁵. A single minimal rotation from the old to the new direction turns it by −0.383, −0.218 and −0.069, which is ≈ −Δφ cos Θ, so "a single rotation would turn it by less" is right. The undo test in HW13 still leaves the π out; that is new item 15.

## 4. Unmarked inference: H0's non-kept W "radiate in the decay"
Severity: minor
Status: resolved

`sec_observables.tex:273`: "(98.5% of the leptonic and 97.4% of the hadronic $W$ …; the others radiate in the
decay)". The source of this attribution, `step1_read.md:510`, marks it "[I] the rest radiate in the decay". The dipole
study does not test it: its H0 bullets (herwig_dipole.md:94-99) and §2.1 give the shares only. For the hadronic W
there is indirect support: the MEC emission enters level (ii) (`sec_samples.tex:120`), and H0's hadronic change on
floor events comes from the W-decay emission (:384-387). For the leptonic 1.5% nothing in the study or the result file
shows what radiates. The lead's rule is that every inference is marked.
Fix: "(… the others presumably radiate in the decay: our inference)", or attribute only the hadronic share and drop
the leptonic part.

**Reply (writer).** Fixed. 5.4: "that the others are the W that radiate in their decay is an inference". The leptonic 1.5% is no longer attributed.

> Reviewer: resolved. The attribution is now marked as an inference.

## 5. HW12's explanation uses terms the note never defines, and evidence it never shows
Severity: minor
Status: resolved

`sec_observables.tex:299-304` and `app_issues.tex:640-645` use the "decay parts" of the change, the "production
tilt" and "widens the tilt". None of the three is defined in the note: `grep tilt` finds only these lines and the
unrelated $\Re D$ "tilt" in `sec_formalism.tex`. The one fact the explanation rests on, that H1's tilt is wider, is
not stated with a number. The study has it at :478-479: tilt rms 4–5% larger in every pT(W_ℓ) bin, and top-recoil
median 35.6 against 33.6 GeV. The note also omits the control that shows the fold can fail (the (pT, cos²θ*(i)) fold
at 3.3σ, :471). Without these, "explained" rests on a fold closure that the reader cannot judge.
Fix: one sentence defining the split (production part = the dipole map from $t_i$ to $t_{ii}$ applied to the level-(i)
W, decay part = the rest; tilt = the angle in the $W_i$ rest frame between $t_i$ and the moved top carried back),
the tilt-rms difference as a macro, and the failing control fold. The result file has the per-bin `tiltRms`
(`maps.*.lep.bins`).

**Reply (writer).** Fixed. 5.4 defines the tilt ("the angle between the old top direction and the new one carried back by the W's map, in the W rest frame"), the production and decay parts, and the reshuffle. It quotes the production parts, the H1 change and tilt rms in the 0-50 and 180-300 GeV bins, the tilt rms of both samples, the gap with its pull, the three-variable fold with the remaining gap, the (pT, tilt) fold, and the control fold (pT, cos²θ*(i)) at \hwdControlPull σ. HW12 adds the per-bin tilt excess (\hwdTiltWiderMinPct-\hwdTiltWiderMaxPct%, new macros). The pulls are computed from unrounded values with errors in quadrature: 2.8, 0.9 and 3.2σ, against the study's 2.9, 1.0 and 3.3; the docstring says so. The cause is marked as an inference from reweightings in 5.4, HW12, App. D and App. E.

> Reviewer: resolved. 5.4 and HW12 now carry the parts, the tilt, the production parts, the tilt rms, the gap with its pull, the three folds and the control. I checked the values against the result file. Tilt rms is 0.1735 and 0.1661; the per-bin excess is 3.95–4.96%, printed as 4.0–4.8 from unrounded values. The gap is −0.000657 ± 0.000234 (2.8σ), the same as `\srHelHoneVsTmplPull` (−2.8) in HW12's evidence. Errors in quadrature are right for these independent samples. One sentence (5.4, "the top-frame angle changes by … (the tilt)") misstates what turns by the tilt; that is new item 13.

## 6. Sentences elsewhere still describe the study as in progress, or the old statement
Severity: minor
Status: resolved

The project rule is that every sentence interpreting a changed result is reread. These were not updated:
- `app_generation.tex:446-452`: "because it keeps the decay angles in the laboratory frame" (now the polar angle,
  with an azimuth turn), and "The cause is the subject of the dedicated study of the Herwig showers" (the study is
  done and HW12 now gives the cause).
- `app_literature.tex:283`: "That the dipole shower keeps the laboratory-frame angles is a measurement" (plural).
  The changed sentence three lines above now says "polar decay angle".
- `app_issues.tex:669`: HW13's cause cites "our reading of the source code, HW12". HW12 no longer contains it: the
  change removed "Each decay is carried by its own laboratory helicity map in the dipole shower (from the source)"
  from HW12's \Ca.
- `app_issues.tex:31`: "by two scripts of this appendix" is now three (`make_herwigdipole.py` is in
  `inputs_issues.tex`).
- The \Wh of HW12 and HW13 (`app_issues.tex:648, 672`) do not name `herwig_dipole.md`, the report both items now
  rest on.

**Reply (writer).** Fixed. app_generation: "keeps the polar decay angle in the laboratory helicity frame" and "The difference lies, by an inference from reweightings, in a wider tilt of the top in the production shower of H1 (item HW12)". app_literature:283 now reads "keeps the polar decay angle in the laboratory helicity frame"; D.4 now separates the decay shower (which keeps the top momentum) from the production shower. HW13 now gives the source-code reading itself (DipoleEventRecord.cc, updateDecayMom) and no longer points to HW12. app_issues "Numbers" now names three scripts, make_herwigdipole.py included. HW12's Where line adds herwig_dipole.md §2.2, and HW13's adds §0, §2.1, §2.3.

> Reviewer: resolved. app_generation, app_literature (D.4/D.5), the Numbers paragraph and the Where lines are updated. HW13 now gives its own source-code reading. In the version I first read, it described a single minimal rotation from the old to the new direction, which is a different map; the writer replaced it with the composite through the beam axis before I filed that. The current text in 5.4, HW13 and app_literature:286 matches `recoilMaps.dipoleCarry` and herwig_dipole.md:30-33 (numerical check under item 3).

## 7. KNOWN covers 13 of 29 macros; wrong keys for the rest pass silently
Severity: minor
Status: resolved

`make_herwigdipole.py:27-30`. I planted six defects in a scratch copy, each in a macro outside KNOWN. All six ran to
rc 0 and wrote wrong numbers:
- `topFrame.decay` → `floor.decay` (the "decay parts are equal" argument printed as −0.00000 and +0.00002);
- H1 ↔ TMPL in the decay parts;
- swap ratios over `actual` in place of `production`;
- H0 hadronic share read from the leptonic entry (prints 98.5 for both);
- `keepsCosTheta` in place of `keepsLabAngle` for the turned share (prints 99% in place of 16%);
- `floor.production` in place of `floor.decay` for the reshuffle.

Each of these macros has a value in the study that could be asserted: decay parts :460; H0 hadronic 0.9743 :363;
16% :420/:431; floor masses :69-71; reshuffle +0.00002 :457; 4003 :423; total −0.0577 ± 0.0038 :261.
Fix: add these entries to KNOWN (the swap ratios against 0.6902 and 0.8098, or against :393 to the stated
precision).

**Reply (writer).** Fixed. KNOWN now covers H0's hadronic share (:362-364 full-sample 0.9743), H1's turned share (16.02 from :364's 0.8398), both production and decay parts with errors (:375-376, :459-460), the per-bin tilt excess (:478, 4-5%), and the two two-variable folds (:470-471). The reshuffle is bounded at |x| < 10⁻⁴ (:227), and H1's at < 10⁻⁶ as the text states. Planted defects, all of which now raise: production read as actual (ProdHone), the tilt ratio inverted, the (pT, tilt) fold replaced by (pT, cos²), H0's turned share read in place of H1's, and the reshuffle read from total instead of decay. Still not covered, and stated in the docstring: the swap shares and the per-bin values (no recorded value).

> Reviewer: resolved. On a scratch copy under reportguard, each of these now raises: decay part read from the floor; H1 and template swapped in the decay parts; H0's hadronic share read from the leptonic entry; keepsCosTheta in place of keepsLabAngle; production read as actual; the tilt ratio inverted; the reshuffle read from the production part. These pass silently, as the docstring says for most of them: the per-bin H1 change (production in place of total, or bin 2 in place of bin 3), the swap shares, a bin's tilt rms in place of bin 3's or of the overall one, and the control pull computed from the (pT, tilt) fold. Part of what the docstring calls unrecorded is in fact recorded; that is new item 17 (nit).

## 8. The 97.46% "not reproduced" has a known cause, and the cited line is the wrong one
Severity: minor
Status: resolved

`make_herwigdipole.py:16-20`. herwig_dipole.md:99 sits in §0, whose [M] facts "were measured on the quick samples"
(:27). The study's own scratch confirms it: `S/review/rv_npz.txt` gives 0.9849 (leptonic) and 0.9746 (hadronic), and
`S/review/review_pre12.md:60` reads "checked on `S/quick/t1H0.npz` … 98.49% (leptonic) and 97.46%". The full-sample
values are in the table at :362-363, 0.9849 and 0.9743, and both agree with the result file. The quick-to-full
difference is 0.03%, about 1σ for a nested tenth of about 2.6×10⁵ window W. The 98.49 at :99 matches only within
the quick sample's precision.
The fix is acceptable in substance. The docstring's "cause not known" is wrong, and KNOWN should cite :362 (and :363
for `HzeroKeepHadPct`) in place of :99.

**Reply (writer).** Fixed. The docstring now cites :362-364 for both H0 shares and says that the 97.46% of :99 comes from the quick tenth. 97.43 is now in KNOWN.

> Reviewer: resolved. The docstring cites :362-364 and names the quick tenth as the source of 97.46%; 97.43 is in KNOWN.

## 9. "at most 2×10⁻⁵" is below the measured value
Severity: minor
Status: resolved

`sec_observables.tex:301-302` and `app_issues.tex:641-642`: "the reshuffle … changes the top-frame $\rho_{00}$ by
at most $\hwdReshuffleMax$". `\hwdReshuffleMax` is `'%.0e'` of max |floor decay|. The template's value is
+2.30×10⁻⁵ ± 0.44×10⁻⁵ (`maps.TMPL.lep.floor.decay`), which rounds down to 2×10⁻⁵, so the stated "at most" bound
is below the measured value. The bound is also measured on the floor events only (24% and 33% of events). The
study's bound is "< 10⁻⁴" (:227, :457).
Fix: quote "by $(2.3\pm0.4)\times10^{-5}$ on the events where the $b$ did not radiate", or give a bound of
|x| + 2σ.

**Reply (writer).** Fixed. The text now quotes the template reshuffle as \hwdReshuffleTmpl = (+2.3 ± 0.4)×10⁻⁵ and H1's as "less than 10⁻⁶" (the result gives −6×10⁻⁷), "on the events where the b did not radiate". The script asserts both bounds.

> Reviewer: resolved. Template (+2.3 ± 0.4)×10⁻⁵. H1 is −6.2×10⁻⁷ ± 1.0×10⁻⁷, so "less than 10⁻⁶" holds at |x| + 2σ. Both values are restricted to the events where the b did not radiate, and both bounds are asserted.

## 10. "69 and 81% of it" uses the production part as the denominator
Severity: nit
Status: resolved

`app_issues.tex:655-656`: "its top-frame change is the map applied to its own recoil (the same map on Pythia's and
H0's kinematics gives 69 and 81% of it)". The script divides by H1's production part (−0.00919), not by the
top-frame change (−0.00937), of which the shares are 68% and 79%. Write "of its production part".

**Reply (writer).** Fixed. HW13: "gives 69 and 81% of its production part".

> Reviewer: resolved.

## 11. H1's floor printed as 4.084 GeV
Severity: nit
Status: resolved

`app_issues.tex:639`. `\hwdFloorHone` is the measured float32 minimum, 4.08437. The configured constituent mass is
4.084889 (herwig_dipole.md:69: 4.085, as in the previous text), and the floor quantiles agree only to 1 MeV (:65).
The third decimal is below the measurement's precision and disagrees with the card. Print two decimals, or quote
the tune value.

**Reply (writer).** Fixed. The floors are now printed to 10 MeV (4.08, 6.86 GeV). HW12 explains that H1's 4.08 is the tune's constituent mass of the b, a parameter separate from its on-shell mass.

> Reviewer: resolved. The floors are now 4.08 and 6.86 GeV. The rewritten HW8 matches pilot_shower.md:159-164: an abort on every event off the nominal mass; with OffShellInShower the b hadronises at 3.474 GeV; the on-shell b reaches the constituent mass 4.085. The 200-event subset of HW12 matches helicity_after_shower.md:27.

## 12. Duplicate and unused macros; shift terms without errors
Severity: nit
Status: resolved

- `\hwdTmplTop` repeats `\srHelTmpl`, and `\hwdHoneTop` repeats `\srHelHone`. sec_observables quotes the same
  template value through both, at lines 297 and 304. One fact should have one macro: use `\srHelTmpl` in the text,
  and keep the hwd values for KNOWN only.
- Unused: `\hwdHoneAzimuthPct` (see item 3), `\hwdHoneTop(Err)`, `\hwdSelErr`, `\hwdRespErr`, `\hwdTot(Err)`.
- HW13 gives "selection $\hwdSel$ and response $\hwdResp$" without their errors, though the macros exist.

**Reply (writer).** Fixed. The text now uses \srHelTmpl, and the script no longer writes \hwdHoneTop or \hwdTmplTop (still checked in KNOWN). \hwdHoneAzimuthPct, \hwdSelErr, \hwdRespErr and \hwdTot(Err) are now used; HW13 quotes all three terms with errors. Every written hwd macro is used in the text.

> Reviewer: resolved. Every hwd macro written is used in the text (grep over sec_*.tex and app_*.tex). On the current tree, under reportguard, make_herwigdipole.py and make_showerread.py reproduce their numbers files exactly, and so does make_provenance.py. `\srFrameHoneLepLab` is gone from both script and text. The note builds without undefined references.

# Round 2: new items (herwig-delta-reviewer, 2026-12-16)

Round-2 verdict: all twelve items of round 1 are resolved. The round-2 changes, including the passages rewritten for
the reader pass, raise four minor items and one nit (13–17). No number is wrong. The report steps
(`make_herwigdipole.py`, `make_showerread.py`) pass reportguard and reproduce their outputs exactly, and the note
builds cleanly.

## 13. The tilt is stated as the change of the decay angle; it is the turn of the angle's axis
Severity: minor
Status: resolved

`sec_observables.tex` (paragraph after "One prediction failed", first sentence): "so the top-frame angle changes by the
angle between the old top direction and the new one carried back by the $W$'s map, in the $W$ rest frame (the
tilt)". What the tilt turns is the axis of the top-frame angle, the top direction in the W rest frame. Each decay's
angle to that axis changes by anything between 0 and the tilt, depending on its azimuth relative to the turn. Only a
decay along the axis ends at exactly the tilt, which is the special case the library test checks
(herwig_dipole.md:182). That is why the ρ₀₀ change is second order, (ρ₀₀(i) − 1/3)(⟨P₂(cos tilt)⟩ − 1) (:52), and
not first order in the tilt. A reader who takes the sentence literally expects a shift linear in the tilt rms.
Fix: "so the axis of the top-frame angle, the top direction in the $W$ rest frame, turns by the angle between the old
top direction and the new one carried back by the $W$'s map (the tilt)". Optionally add the P₂ model, which the study
validates to 3.1% in every bin with |part| > 0.005 (:406).

**Reply (writer).** Fixed as suggested. 5.4: "so the axis of the top-frame angle, the top direction in the W rest frame, turns by the angle … (the tilt). Each decay angle then changes by between zero and the tilt, depending on its azimuth about the turn, and ρ₀₀ changes at second order in the tilt." The P₂ model is not quoted: it has no macro, and the second-order statement carries the point.

> Reviewer: resolved. 5.4 now says that the axis turns by the tilt, that each decay angle changes by between zero and the tilt, and that ρ₀₀ changes at second order. Leaving out the P₂ model is fine.

## 14. The study's inference that the azimuth turn can reach ρ₀₀ through the fit has been dropped
Severity: minor
Status: resolved

The 5.4 paragraph on the H1 − P0 decomposition now ends "H1's map adds nothing through the polar angle; the effect of
its azimuth turn on the azimuthal parameters is not tested". HW13's \Co and the Open paragraph of the conclusions
say the same. The study's [I] at herwig_dipole.md:530-531 goes further: the fitted decay-angle term of ρ₀₀ itself
could pick up D's azimuth turn through the correlations of the five-parameter fit. The first version of HW13 kept it,
marked as an inference, and the lead asked that the azimuth inferences stay marked. As written now, the text implies
that ρ₀₀ is untouched by the turn and that only the azimuthal parameters are at risk. The proposed test (redo the
five-parameter fit with the turn undone) would answer both questions.
Fix: in 5.4 and HW13, "… on the azimuthal parameters, and, through the correlations of the five-parameter fit, on
$\rho_{00}$ (an inference), is not tested".

**Reply (writer).** Fixed. 5.4 now says the effect on the azimuthal parameters is not tested, "nor is the inference that the turn could also reach the fitted ρ₀₀ through the correlations of the five-parameter fit". HW13's Consequence and the sentence after the Section 9 Open list ("and, an inference, on ρ₀₀ through the fit") say the same. The test named in HW13 answers both.

> Reviewer: resolved. The inference is back and marked in 5.4, in HW13's consequence line and in the sentence after the Open list of Section 9. The named test (undo the turn, refit) covers it.

## 15. The proposed undo test leaves the π turn in place
Severity: minor
Status: resolved

HW13 \Co: "The test undoes the turn per event, rotating H1's decay products by $+\Delta\phi_W$ about the $W$
direction". The text itself (5.4, HW13 \Ev) gives the turn in our convention as −Δφ_W plus π when p_z of the W
changes sign (3.5% of the leptonic W, herwig_dipole.md:50). Rotating by +Δφ_W alone leaves φ shifted by π in those
events. That flips the sign of cos φ and sin φ, and with them the Re D and Im D terms. The test would then not
undo the turn, and its answer for D would be biased.
Fix: "rotating H1's decay products by $+\Delta\phi_W$ about the $W$ direction, and by $\pi$ more where $p_z$ of the
$W$ changed sign". Equivalently, apply the inverse of the map, which needs no convention.

**Reply (writer).** Fixed. HW13: "rotating H1's decay products about the W direction by +Δφ_W, and by π more where p_z of the W changed sign".

> Reviewer: resolved. HW13 now gives the undo rotation as +Δφ_W, plus π where p_z of the W changed sign. That inverts the stated relation, and the sign of the π is immaterial.

## 16. The list of unseparated differences leaves out the LHE input
Severity: minor
Status: resolved

5.4 (last sentence before "Open") and HW12 \Ca list "the starting scale and the phase-space restriction of the dipole
handler, $\alpha_s$ and the tune, four against five flavours" as the differences that are not separated. The proposed
test is "one generation per setting on the same LHE events". The two samples also have different LHE files: MadGraph
with b at 4.7 GeV for the round-four sample, vibegraph with b at 4.18 GeV for H1. The study lists the LHE generator
among the differences a ladder must separate (herwig_dipole.md:238-240). What is shown equal at level (i) is ρ₀₀,
m_t and m_W (:463-464). The production kinematics beyond pT(W_ℓ) and the scales written in the files are not shown
equal. With `MaxPtIsMuF` set for H1 only (:206-210), the dipole handler's starting scale comes from the hard
process's factorisation scale (inference from the option's name; not checked in the source). A ladder on one LHE file
cannot isolate an LHE effect; at most it shows one as a remainder.
Fix: add "and the LHE input (generator and scale choice)" to the list in 5.4, HW12 and App. G, and say that the
same-LHE ladder leaves it as the remainder.

**Reply (writer).** Fixed. In 5.4, HW12 and App. G the LHE input (generator and scale choice) is added as a further difference, together with the statement that a series of generations on the same LHE events leaves it as the remainder. I did not state your MaxPtIsMuF inference.

> Reviewer: resolved. The LHE input (generator and scale choice) is listed in 5.4, HW12 and App. G, each saying that a series on the same LHE events leaves it as the remainder. Leaving out the MaxPtIsMuF inference is fine.

## 17. KNOWN's docstring calls recorded values unrecorded
Severity: nit
Status: resolved

`make_herwigdipole.py` docstring: "Not covered by a recorded value: the swap shares … and the per-bin values". The
per-bin tilt rms and the overall tilt rms are recorded at herwig_dipole.md:412-417 (H1 0.427 at 0–50 GeV and 0.066 at
180–300 GeV; overall 0.174 and 0.166). Mutants that read another bin's tilt, or a bin's tilt in place of the overall
rms, pass silently today. Note that the study's overall 0.174 is a rounding slip for the file's 0.17346, so assert
0.1735 or allow two units. The control pull has a recorded counterpart too (3.3σ at :471; 3.2 here by the stated
convention). Add these entries, or narrow the docstring to the per-bin changes and the swap shares.

**Reply (writer).** Fixed. KNOWN now asserts the template's overall tilt rms (0.166) and H1's in the 0-50 and 180-300 GeV bins (0.427, 0.066), against :412-417. The docstring says that H1's overall 0.174 at :417 is not reproduced (the file gives 0.1735) and that the control pull of :471 (3.3) is recomputed from unrounded values (3.2), not asserted. A planted defect (bin 1 read for bin 0) now fails.

> Reviewer: resolved. KNOWN asserts the template's overall tilt rms and H1's two quoted bins. Three planted defects fail on a scratch copy under reportguard: bin 1 read for bin 0 (0.242 against 0.427), bin 4 read for bin 3 (0.036 against 0.066), and bin 1 read for the overall rms (0.231 against 0.166). The docstring records H1's 0.174 as not reproduced and the control pull as recomputed. On the current tree the report step reproduces numbers_herwigdipole.tex exactly, and the note builds without undefined references.

# Round 3: new item (herwig-delta-reviewer, 2026-12-16)

Items 13–17 are resolved. One nit remains, in text that round 2 also contained.

## 18. App. G states the tilt localisation without its inference marker
Severity: nit
Status: resolved

`app_ideas.tex:42-43`: "the difference from the round-four dipole sample is located in the tilt of the top in the
production shower (HW12)". Everywhere else (5.4, HW12 \Ca, app_generation, app_literature) the same statement is
marked "an inference from reweightings". What is measured is that the difference sits in the production part. That
the tilt carries it rests on the folds. Fix: "… is located, by an inference from reweightings, in the tilt …".

**Reply (writer).** Fixed and closed (nit): app_ideas now reads "is located, by an inference from reweightings, in the tilt of the top in the production shower (HW12)".
