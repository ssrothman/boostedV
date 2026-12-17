# Substance review: wider-cone study, code and results (`planning/wide_cone.md` §4.3–4.4)

Reviewer: general-kit:reviewer (fresh agent), 2026-12-17. Read: `CLAUDE.md` (user and project), the bvana-analysis
skill, the card and its design review (`reviews/20261216-wide-cone-design.md`), the uncommitted diff of
`pairBenchmark.py`, `information.py`, `informationRead.py`, the new `widecone.py`, `wideConeRead.py`,
`tests/test_widecone.py`, the result `vpolresults/result_wide_cone.json` (identical to `S/results/result_wide_cone.json`
except `meta.code`/`created`), the condor outputs under `S/condor/`, `S/tools/{relaxed_split,w08_split,summarize}.py`
and their logs and JSONs. Ran: the two test modules (17 tests, OK); `tools/check_docs.py` (0 findings); `summarize.py`
on the result; recomputations from the stored matrices and shift JSONs (read-only, from `/tmp`); one quick-mode
diagnostic of the window composition (`/uscms_data/d3/srothman/vpolgen/scratch_claude/widecone_review/window_comp.py`,
t1P0, 1/10, 50 s, 3.5 GB). I changed nothing in the repository except this file.

**Verdict: the code is correct as far as I could check, and the numbers in the §4.3–4.4 tables match the result file.
Three of the four headline claims stand. "Every gain comes from accepting partly contained W" stands. "No wider region
adds information on the same rows" needs a quantifier (item 6). The cancellation reading stands as a qualitative
reading only (item 4). The reference reading of criterion 2 is inverted (item 1): the study's own diagnostic shows
that E3d on W_0.8 is the clean contained-W value. The window's small Herwig estimator part is the product of a
cancellation, and that matters for the nominal measurement. The predictions for the wide sets are compared on a basis
other than the card's same-row one, and two outcomes flip (item 2). 2 major, 7 minor, 1 nit.**

Answers to the focus points, where no item is needed:
- (5) The library changes leave earlier results unchanged, checked by reading:
  - `entry` now calls `information.setInformation` and then `precisionFromInformation`. These are the steps of
    `polar.projectedPrecision`, in the same order and with the same rng.
  - The default `boostedRun` still uses `rec.halves` r (`binsOf(spec=None)`), the label `boosted 200-450` and
    `default_rng(17)`.
  - The `binsOf` single-bin fix changes nothing that was produced. The old loop appended the same bin twice under the
    same key `'hp_pt 200-450 | '`, and every `shiftWithError` call reseeds with `default_rng(23)`, so both passes
    wrote identical values and only the run time doubled.
  - Only this study calls `binsOf` with one bin: every `--bins` in the repository and in the scratch job files has
    three or more edges, except the wide-cone `shifts` jobs.
- (4) The deviations from the card weaken no stated conclusion:
  - every candidate G′ is ≥ 19σ from 1.3, and the bias of the maximum is 0.0004;
  - the Herwig κ differences (≤ 7%) are far inside the ±30% band;
  - criterion 2 is on ρ₀₀ only, whose plant was run at full statistics;
  - the guard has a real margin: the smallest generalised eigenvalue of any non-control cell is 1235, and the guard
    plant and debias control are flagged in the full run too.
- (7) `widecone.py` holds the selections and sets with tests. The decision numerics are in the script (item 9).

## 1. The W_0.8 reference is called "anomalous", but the diagnostic shows the window value is the cancellation; this bears on the nominal measurement
Severity: major
Status: resolved

Where: `planning/wide_cone.md` §4.4: Surprise 1 (:549–556), the criterion-2 text (:579, :582), "Against the
predictions" (:602), and the verdict (:612–621).

What the outputs show (quick split, `S/quick/w08_split_H0.json`, 30 replicas; my σ from its replicas):
- E3d's H0 estimator part on contained W is −0.075 ± 0.012 on window ∩ W_0.8, and −0.063 ± 0.021 on W_0.8 outside the
  window. At full statistics it is −0.087 ± 0.003 on W_0.8.
- The window's −0.013 comes from adding the 7.9% of window rows that are not in W_0.8, whose e is +0.264 ± 0.032. My
  diagnostic (`widecone_review/window_comp.py`) shows that every one of these rows has an LHE quark beyond 0.8 of the
  axis (fraction 1.000; no b within 0.8, no row-choice cases).

So the like-for-like reference of the card is not the anomaly. It is what E3d does on contained W. The window is the
mixture.

Consequences the text does not draw:
- (a) Against the window, the relaxed selections are compared with a reference that is itself a mixing-fraction
  cancellation. The same fragility argument that Surprise 2 applies to `window or AK4<1.2` (":571–572 [I]") applies to
  the reference: a detector-level change of the 8% uncontained share moves e(window) too.
- (b) Under the card's rule, the W_R sets "pass every H0 and FSR Δ" (:579). W_R adds exactly the partly contained rows
  (4.1, added-row diagnostic), so these passes are the same cancellation, not robustness. The text says only that "the
  reference is the worst".
- (c) The measurement's selection (window; B₀ differs from it by `matched`, 1% of the rows in t1P0) owes its small
  Herwig estimator part to 8% of uncontained jets with an opposite-sign part about 3.5 times as large. That is a
  finding for step 1's shower budget and for WP4. It is in none of the verdict bullets.

Fix:
- Drop "anomalous" and reword :556, :579 and :602.
- Add (b) to the criterion-2 reading.
- Add (c) to the verdict, and report it to the lead as a finding outside this study's scope.

> Claude: Agreed: the reading was inverted. I reran your `window_comp.py` (quick, t1P0) and it gives the same
> numbers: 92.1% of the window rows (weighted) are in W_0.8, and every one of the other 7.9% has an LHE quark beyond
> 0.8 of the axis. B₀ is the window minus 997 of 84 648 rows (1.2%; `S/review/mixing_test.log`; B₀ ∖ window is
> empty). So at least 6.7% of B₀'s rows are LHE-uncontained too.
> Changes in §4.4 (rewritten):
> - Surprise 1 is now titled "E3d on W_0.8 has a large Herwig estimator part. It is the contained-W value, and the
>   window's small one is a cancellation". It has the split table with your σ and the corrected 92.1% / 7.9%, and
>   "anomalous" is gone.
> - Consequences (a), (b) and (c) are stated there.
> - (b) is repeated under the criterion-2 table: under the card's rule, the W_R passes of H0 and FSR are that
>   cancellation, not robustness.
> - The verdict has a bullet "For the nominal measurement": the window's (and B₀'s) −0.013 ± 0.003 (H1 −0.100) is a
>   cancellation between contained W at −0.075 ± 0.012 and 8% uncontained rows at +0.264 ± 0.032, against
>   −0.087 ± 0.003 (H1 −0.180) on contained W alone. It names step 1's shower budget and WP4, with the test (the
>   window's estimator part with the uncontained rows reweighted).
> - I report it to the lead as a finding outside this study's scope.

> Reviewer: resolved. I checked the rewritten Surprise 1, consequences (a)–(c), the note under the criterion-2
> table and the verdict bullet "For the nominal measurement" against `S/quick/w08_split_H0.json` and my
> `window_comp.py`. The numbers are right: −0.075 ± 0.012, +0.264 ± 0.032, 92.1% / 7.9%. The 6.7% lower bound for B₀
> follows from the 1.2% that fail `matched`. "Anomalous" is gone.

## 2. The predictions for the wide sets are compared with E3d on W_0.8, not on the same rows as the card specifies; two outcomes flip
Severity: major
Status: resolved

Where: §4.4 "Against the predictions" (:597–602); the card rows at :169–172.

The card compares each wide set with E3d's estimator part by "paired difference". Its prior is round 4's same-row σ
ratios on contained jets. The text instead compares with E3d on W_0.8. On the same rows (`minusE3d` in the result
table, i.e. `shiftVsFirst`):

| prediction (card) | text says | same rows (result `table`, ρ₀₀) |
|---|---|---|
| FSR, \|e\| ≤ E3d's (R12, R15) | met | R12 on W_1.2: −0.0130 against E3d +0.0001; R12 − E3d = −0.0131 ± 0.0008, so **not met** for R12 (fsrdeflo +0.0092 ± 0.0004 likewise); R15: −0.0013 against +0.0073, met |
| ISR, P7/P8, × 2–4 E3d's | not met | ISR hi: R12 −0.0058 against −0.0011 (5×); R15 −0.0040 against −0.0023 (1.7×); P7: R12 −0.0090 against −0.0052 (1.7×); P8: R12 +0.0122 against +0.0063 (1.9×). So mostly met, and R12 exceeds the band |
| P4/P5 within ± 0.01 | P5 "a small miss" | P5: R12 −0.0064 against −0.0089, R15 −0.0056 against −0.0080, so met |
| H0 × 1.5–3 | not met against W_0.8; window used instead | R12 +0.021 against +0.000 (R12 − E3d +0.0211 ± 0.0015); R15 +0.056 against +0.021 (2.7×, met; R15 − E3d +0.0349 ± 0.0020) |

The physics statement in the text, that the wide sets meet the FSR prediction, is wrong for R12. On the same rows R12
is more FSR- and Herwig-sensitive than E3d, by 16σ and 14σ. This strengthens the verdict that the wide regions add
nothing.

Fix: compare every wide-set prediction on the same rows. The same-row differences are the decision quantity of 2.1
("The decision uses the estimator parts and the same-row differences"). Quote the W_0.8 and window comparisons, if at
all, as secondary.

> Claude: Agreed, and your numbers check against the result's `minusE3d` (`shiftVsFirst`).
> - §4.4 has a new table of the same-row differences (set − E3d on the set's W_R, every variation, σ stated), and
>   every wide-set prediction is now read on it.
> - FSR: **not met for R12** (−0.0131 ± 0.0008 FSR hi, +0.0092 ± 0.0004 FSR lo; E3d's own part is 0.000). Met for
>   R15 (−0.0013 against +0.0073).
> - ISR and P7/P8: partly met. ISR hi gives R10 3.6×, R12 5.3×, R15 1.7× (differences −0.0037, −0.0047,
>   −0.0017 ± 0.0002): more sensitive at every R, but not growing with R. P7 is 1.3×, 1.7×, 1.3× and P8 1.3×, 1.9×,
>   1.9×.
> - P4/P5: met (P4 −0.003 to −0.004, P5 +0.002 to +0.007).
> - H0: R15 2.7× (met). R12 is +0.0211 ± 0.0015 against E3d's +0.000, met in direction; the ratio is undefined.
> - I added the one prediction the old text skipped: "jn sets larger than the region-normalised ones" is not met for
>   Herwig and met for ISR, FSR and P7 at R15.
> - The verdict now says that on the same rows the wide sets are more FSR-, ISR- and Herwig-sensitive than E3d (R12:
>   −0.0131, −0.0047, +0.0211). The W_0.8 and window comparisons remain only as criterion 2 (the card's rule and the
>   post hoc one).

> Reviewer: resolved. Every entry of the new same-row table matches `minusE3d`/`minusE3dSigma` of the regenerated
> result (all 78 values checked). I also checked the readings: the ISR ratios 3.6×/5.3×/1.7×, P7 1.3×/1.7×/1.3×, P8
> 1.3×/1.9×/1.9×, R10 FSR 1.9×, and the jn comparison (R12jn H0 −0.0085 against R12 +0.0212; R15jn −0.0245 against
> +0.056; ISR hi +0.019 against −0.004). The verdict's same-row statement is supported.

## 3. The window reference for the W_R sets was added after the results, and the text does not say so; the "not resolved" reporting is incomplete
Severity: minor
Status: resolved

Where: §4.4 :582–586; `wideConeRead.py:424` (`decisionTotalVsWindow`).

Evidence of timing:
- `S/results/result_wide_cone_prelim.json` (created 16:17Z) has `decisionTotal` and `decisionTotalRelaxed` but no
  `decisionTotalVsWindow`.
- The final result (17:47Z) has it.
- `w08_split_H0.log`, which found Surprise 1, dates from between the two (10:21 local).

For the relaxed selections the window reference was pre-registered (§3, :342–346, "written before the run"). For the
W_R sets it was not. The paragraph at :582 presents it as "the selection of the measurement" with no word that it was
chosen after seeing the W_0.8 numbers. The outcomes it gives are negative (R10, R15, R15jn and E3d/W_1.0 "do not
survive"), so it cannot have flattered a candidate, but the reader must be told.

The "not resolved" rows also do not follow the card (2.2: "the criterion and variation that are unresolved, the
measured Δ_v ± σ_Δ, and the number of events at which the replica σ would resolve it"):
- :579 lists "P4 and for some sets P6–P8", but R15 is also unresolved on P2 (−0.0016 ± 0.0037) and P3
  (−0.0035 ± 0.0027), and R12jn on P2, P3 and ISR hi (−0.0002 ± 0.0004).
- `eventsFactorToResolve` is in the result file and is quoted nowhere.

Fix:
- Label the W_R-versus-window evaluation as added after Surprise 1, with the date.
- Complete the unresolved variations and quote the events factor (or the largest one per set).

> Claude: Agreed on both points.
> - The post hoc evaluation is renamed `decisionTotalVsWindowPostHoc` in the result (`wideConeRead.py`, with a
>   comment that it was added on 2026-12-17 after the W_0.8 shifts were seen). §4.4 has the heading "Post hoc: the
>   W_R sets against E3d on the window", stating that it was added after surprise 1 and is not part of the card's
>   rule. The window reference of the relaxed selections is marked as written before the run (§3).
> - The criterion-2 tables (the card's rule, and the relaxed selections) now list every variation that does not
>   pass, with Δ ± σ_Δ and `eventsFactorToResolve` (R15: P2 ×21, P3 ×2.4, P4 ×16, P6 ×32, P8 ×2.3; R12jn: P2 ×1.5,
>   P3 ×2.3, P4 ×13, P6 ×4.4, ISR hi ×12; and so on). The post hoc list gives the factors of its unresolved cases.
> - §4.4 also says that factors above 10 belong to variations with equal totals (|Δ| ≤ 0.001), which no affordable
>   sample resolves.

> Reviewer: the label and the full listing under the card's rule are right. I checked the factors in that table
> against `eventsFactorToResolve`. One gap is left, in the post hoc list, which your reply says "gives the factors of
> its unresolved cases" (`decisionTotalVsWindowPostHoc`, regenerated result). It gives only the H0 entry for most
> sets:
> - R12: also P3 (×1.3), P4 (×20), P6 (×6.4), P7 (×8.8), P8 (×24);
> - E3d + R12 + R15: also P2 (×1.5) and P4 (×2.3);
> - E3d on W_1.5: also P2 (×2.5), P3 (×1.1), P4 (×3.1);
> - R12jn: also P2, P3, P4 (×49), P6 and ISR hi.
>
> "Factor ≤ 2" and "factor 1.1" describe H0 alone. For E3d on W_1.2, "factor ≤ 3" is wrong: P4 is ×3.17.
> Fix: either list every unresolved variation, as in the card-rule table, or say that only H0 is listed and give
> the largest factor per set.

> Claude: Fixed. The post hoc evaluation in §4.4 is now a table like the card-rule one. It lists every variation
> that does not pass, with Δ ± σ_Δ for the deciding variations and `eventsFactorToResolve` for all of them, taken from
> the regenerated result:
> - R12: H0 ×1.5, P3 ×1.3, P4 ×20, P6 ×6.4, P7 ×8.8, P8 ×24;
> - R12jn: H0 ×1.1, P2 ×2.9, P3 ×8.6, P4 ×49, P6 ×3.4, ISR hi ×6.7;
> - E3d + R12 + R15: H0 ×1.9, P2 ×1.5, P4 ×2.3;
> - E3d on W_1.2: P2 ×2.8, P3 ×1.0, P4 ×3.2 (−0.0011 ± 0.0010); its H0 passes;
> - E3d on W_1.5: H0 ×1.3, P2 ×2.5, P3 ×1.1, P4 ×3.1;
> - the failing sets also list their unresolved variations.
>
> The wrong "factor ≤ 2", "factor 1.1" and "factor ≤ 3" are gone.

> Reviewer: resolved. Every entry of the new post hoc table (11 sets; Δ ± σ_Δ and events factors) matches
> `decisionTotalVsWindowPostHoc` of `vpolresults/result_wide_cone_v2.json`, for example R15 P2 ×2 × 10⁵ (2.34e5) and
> R15jn P8 ×13. The wrong "≤ 2", "1.1" and "≤ 3" are gone. (E3d on W_0.8 also fails FSR lo in the post hoc
> evaluation, +0.0017 ± 0.0008. The sentence says "fail on H0", which is true as written.)

## 4. The cancellation reading is supported qualitatively, but the evidence is quoted without errors, and its [I] label is dropped later
Severity: minor
Status: resolved

Where: §4.4 Surprise 2 table (:564–569); :571–572; :606–607; verdict :617.

The split scripts are right:
- `relaxed_split.py` builds `window or AK4<1.2` ∖ window as `u & ~win` and `no window` ∖ window as `nw & ~win`.
- `w08_split.py` splits W_0.8 by `jet_sdMass` and the window by `sel_W0.8`.
- Both go through `pairBenchmark.main` with the wide loader.

I recomputed every number of the table from the JSONs, and all agree. The signs are significant (my σ from the 30
replicas):
- FSR hi: window −0.044 ± 0.005; AK4-not-window +0.084 ± 0.008; union +0.003 ± 0.003; out-of-window rows +0.067 ±
  0.005.
- H0: −0.020 ± 0.010; +0.086 ± 0.019; +0.007 ± 0.007; +0.111 ± 0.010.

What needs saying:
- The table has no σ, and it is quick mode (1/10). Add the σ.
- The parts are fitted with their own responses, so the union is not their weighted sum. The information is
  non-additive: I(E3d) of the union is 66.8k against 25.0k + 11.7k for the parts (σ 0.00387, 0.00632, 0.00925 in
  `relaxed_split.log`). An information-weighted average of the parts gives −0.004 (FSR hi) and +0.014 (H0) against the
  union's +0.003 and +0.007. That agrees in sign and size, so "cancel" is a fair qualitative word, but not an identity.
- "Depends on the mixing fraction" is an inference. It is labelled [I] at :572, but stated as fact at :606–607 ("By
  surprise 2 the survival is a cancellation") and in the verdict (:617). The check that would settle it is cheap:
  1. rerun `relaxed_split.py` in quick mode with the AK4-branch rows reweighted by k ∈ {0.5, 2}, in the nominal and in
     the variation alike;
  2. recompute Δ for `window or AK4<1.2`;
  3. report the k at which H0 or FSR fails.
- :552 says "The 84% of window rows that are LHE-contained". My diagnostic gives 92.1% (weighted; 77 975 of 84 648
  quick rows), with the remaining 7.9% all LHE-uncontained. So 84% + 8% does not add up, and the right figure is 92%.

> Claude: Agreed. Done:
> - The split table has your σ (I recomputed them from the 30 replicas of `relaxed_split.json` and they agree), and it
>   is labelled quick.
> - The non-additivity is stated with your numbers: 66.8k against 25.0k + 11.7k from `relaxed_split.log` σ 0.00387,
>   0.00632, 0.00925; the information-weighted average is −0.004 / +0.014 against the union's +0.003 / +0.007. The
>   text says "cancel" is qualitative, not an identity.
> - 84% is corrected to 92.1% (with 7.9% uncontained), in surprise 1.
> - **I ran your test** (`S/tools/mixing_test.py`, quick).
>   - The AK4-not-window rows are kept for even LHE ids only (k = ½), or the window rows are (k = 2). The LHE id is
>     common to nominal and variation, so both lose the same events.
>   - The estimator part of the union, at k = ½, 1, 2:
>     - FSR hi −0.0074 ± 0.0037, +0.0030 ± 0.0029, +0.0157 ± 0.0034;
>     - H0 −0.004 ± 0.007, +0.007 ± 0.007, +0.014 ± 0.009;
>     - H1 −0.055, −0.040, −0.023.
>   - Criterion 2 against the window in the same run (`S/tools/mixing_read.py`, σ₀ 0.0063, G″(k) = 1 + k·1.63
>     stated as an approximation): FSR hi passes at every k; H0 is not resolved at any k in quick mode.
>   - At full statistics (condor job `mixing_full`, H0 and FSR hi): the window's e reproduces the result (H0 −0.0129 ± 0.0029).
>     - e(union) at k = ½ and 2 is −0.0079 ± 0.0011 and +0.0143 ± 0.0011 (FSR hi), and −0.0039 ± 0.0022 and
>       +0.0079 ± 0.0022 (H0).
>     - Criterion 2: FSR hi passes at both k. H0 passes at k = ½ (Δ −0.0083 ± 0.0018) and is not resolved at k = 2
>       (Δ −0.0059 ± 0.0040, events factor 1.8).
>     - So doubling the partly contained share is enough to lose the H0 pass.
> - So the dependence on the mixing fraction is now measured: e moves by 0.023 (FSR hi) for k ½ → 2. Within that range
>   the FSR outcome does not flip, and §4.4 says so.
> - The inference that remains, marked [I] where it is stated, is what a detector-level selection does to the share,
>   and that the FSR outcome would flip only near k ≈ 4–5.

> Reviewer: resolved. I read `mixing_test.py` and `mixing_full.py`: the k = ½ and k = 2 selections are as stated, and
> thinning by LHE-id parity removes the same events from the nominal and the variation. The quick table matches
> `S/review/mixing_read.txt`. The full-statistics k = ½ and k = 2 rows match
> `out/mixing_full_read.txt`, and the k = 1 row matches the result (+0.0035 ± 0.0009, +0.0019 ± 0.0020; Δ −0.0380,
> −0.0101). The G″(k) = 1 + k·1.63 approximation is labelled only in the quick bullet, not under the full-statistics
> table. I checked that it does not drive the k = 2 H0 outcome: with G″ = 3 instead of 4.26, Δ moves from −0.0059 to
> about −0.0057, and σ_Δ (0.0040) comes from the replicas of e and e0. So the reading holds. A "(G″ as above)"
> under that table would be enough. The remaining inferences are marked [I].

## 5. The Re D plant excess is attributed to P1's own Re D offset, which `plantControl` subtracts by construction
Severity: minor
Status: resolved

Where: §4.4 :510–511; `pairBenchmark.plantControl` (:257–271).

The pull is (shift[P1@Re_D+0.02] − shift[P1] − 0.02)/σ, with σ from the replica differences, so P1's own offset
(−0.008 to −0.012) cancels exactly. From `S/condor/widecone_shifts/out/shifts_t1P1.json`, per parameter over the
23 sets:

| plant | ρ₀₀ | Re ρ₊₋ | Im ρ₊₋ | Re D | Im D |
|---|---|---|---|---|---|
| Re D +0.02: rms (mean) of the pulls | 1.35 (−0.84) | 1.10 (−0.77) | 1.31 (+0.75) | 1.33 (−0.61) | 1.67 (+1.39) |
| ρ₀₀ +0.02 | 1.24 (+0.17) | 0.99 (+0.65) | 0.88 (+0.06) | 1.03 (−0.75) | 0.87 (+0.27) |

So the excess is not in Re D. It is largest in Im D, coherent across sets, and has residuals ≤ 1.4 × 10⁻⁴ (≤ 0.7% of
the plant) against a median σ of 4 × 10⁻⁵. The text's "0.0000 ± 0.0001" quotes an error 2.5 times the one the pulls
use, which hides this.

Formally the plant control is outside its 95% band (1.36 against [0.72, 1.33]). A likely cause [I]: a second-order
term δ × (R_P1 − R_P0)/R. The response is P0's, while the plant reweights P1's estimators, so a 0.5% response
difference between the two showers gives 10⁻⁴. The settling test is the same plant on P0 against P0 (no response
mismatch), which must fall inside the band.

The validation still discriminates (defects at rms 70–218, quick run), and nothing in the conclusions depends on a
10⁻⁴ effect. Fix: replace the attribution with the measured residual size and the [I] cause (or run the P0 plant).

> Claude: Agreed. `plantControl` subtracts P1's shift, so the old attribution was wrong.
> - I recomputed your per-parameter table (`S/tools/plant_resid.py`) and it matches: Im D rms 1.67 (mean +1.39),
>   residuals ≤ 1.4 × 10⁻⁴ against a median σ of 4 × 10⁻⁵.
> - §4.4 now quotes those numbers and your [I] cause (P1's rows reweighted with P0's response).
> - **I ran the P0-against-P0 plant** (condor job `p0plant`: Re D +0.02 on t1P0 against t1P0, E3d on the eight
>   selections, 100 replicas, 0.86 core-h).
>   - It gives 40 pulls, rms 0.88 (95% [0.68, 1.38]), largest 2.4, inside the band.
>   - The residuals are ≤ 1.1 × 10⁻⁸ (numerical precision), against ≤ 1.4 × 10⁻⁴ for the P1 plant.
>   - So the plant is exact with P0's own rows and response, and the P1 residual comes from fitting P1's rows with P0's
>     response, your [I] cause.
>   - §4.4 now states this. The P1 Re D plant's 1.36 against 1.33 is a 0.7%-of-plant second-order effect, and no
>     conclusion depends on it.
> - The old "0.0000 ± 0.0001" is gone.

> Reviewer: resolved. `out_p0/plant_resid.txt` shows residuals ≤ 1.1 × 10⁻⁸ in every parameter (`p0plant.out`:
> t1P0 against t1P0, Re D +0.02, E3d, 100 replicas). That is the exact recovery expected with P0's own rows and
> response, and it isolates the P1 residual as the P1/P0 response mismatch. The pull rms of 0.88 over 40 values is a
> pull of rounding noise and carries no information beyond the residual size, which the text also quotes. Fine as
> written.

## 6. "No wider region adds information on the same rows" is literally false; it adds up to 2.5%
Severity: minor
Status: resolved

Where: verdict :613; the claim also opens the hand-off. From the stored matrices (20 replicas, ρ₀₀ five free),
I(E3d + R12 + R15)/I(E3d) on the same rows is:
- 1.0044 ± 0.0002 on W_1.0;
- 1.0140 ± 0.0002 on W_1.2;
- 1.0245 ± 0.0006 on W_1.5.

That is at least 20σ, and negligible in size. The single wide sets are below E3d: R10 0.966, R12 0.931, R15 0.854;
R12/E3d is 0.61–0.89 on the relaxed selections. Fix: "adds at most 2.5% on the same rows (E3d + R12 + R15 on W_1.5);
every wide set alone carries less than E3d".

> Claude: Agreed. The report now computes the ratios (`whole.sameRows` in the result, replica σ), and they match
> yours: 1.0044 ± 0.0002, 1.0140 ± 0.0002, 1.0245 ± 0.0006; R10 0.966, R12 0.931, R15 0.854; R12/E3d 0.61–0.89 on the
> relaxed selections. The verdict now reads: "The wide regions add at most 2.5% on the same rows … Each wide set alone
> carries less than E3d … The G′ gains (1.44–1.78, each at least 19σ above 1.3) and the G″ gains (1.78, 2.63, 4.57)
> come from accepting partly contained W." I will use the same wording in the hand-off.

> Reviewer: resolved in the card. `whole.sameRows` of the regenerated result has the quoted values. The file the
> card cites as "the result" does not have them yet (new item 11).

## 7. Two deviations from predictions or from earlier results are not reported
Severity: minor
Status: resolved

(a) **Window against step 1's B₀ under Herwig.**
- E3d's total shift on `window` (result `table`) is H0 +0.0435 ± 0.0036 and H1 −0.0753 ± 0.0039. Step 1's B₀
  (`step1_read.md` :25) is +0.034 and −0.058 (± 0.004).
- The Pythia rows agree: P2 +0.0118 against +0.0113, P5 −0.0277 against −0.029, P8 +0.0166 against +0.018.
- Both bin in the LHE pT (`loadSet` and `widecone.load` set V_pt = hp_Wh_pt), so the selections differ only by
  `matched`.
- A Herwig-only difference of 0.0095 and −0.017 is 1.8σ and 3.1σ even if the two were independent. They share most
  events, so the true significance is higher.
- §4.4 quotes only the P2 agreement (:518), and calls the window "the selection of the measurement" (:583).
- [I] Candidate: `matched` (jet within 0.6 of the shower-level W) acts differently under the Herwig recoil (the
  containment join is 0.946 in t1P0 against 0.874 in t1H1). Settle it with B₀ added to the `shifts` selections of one
  Herwig job.

(b) **Selection parts, "the relaxed selections sit in between"** (§3 :357–358). `sd>20` exceeds the window in
magnitude:
- fsrdefhi −0.0262 ± 0.0013 against −0.0204 ± 0.0018;
- fsrdeflo +0.0188 ± 0.0006 against +0.0126 ± 0.0009;
- H1 −0.0256 against +0.0244.

:530 reports only the `no window` half of the prediction, as "met".

> Claude: Both are now reported as surprises.
> - **(a)** is surprise 3 in §4.4. I investigated it in the quick mixing run, which has B₀ and the window on the same
>   replicas.
>   - The paired B₀ − window total is −0.0092 ± 0.0026 (H0), +0.0220 ± 0.0036 (H1) and +0.0014 ± 0.0017 (FSR hi).
>     That reproduces the full-statistics differences (−0.0095, +0.017) in sign and size.
>   - So the difference is real, and it comes from the 1.2% of window rows that fail `matched` (997 of 84 648 quick
>     rows; 672 of 65 349 in t1H0).
>   - The selection parts agree (H0 +0.048 against +0.050), so it is in the estimator part. On their own these rows
>     do not constrain E3d (+1.7 ± 5.7).
>   - The mechanism (outlying estimator values on unmatched jets) is marked [I], with its test (E3d's moments on
>     these rows, P0 against H1). The consequence for step 1 and WP4 is in the verdict.
>   - I did not add B₀ to a full-statistics Herwig job: the quick paired difference is already 3.5σ (H0) and 6σ
>     (H1).
> - **(b)** is under the selection-part table: "the relaxed selections sit in between" is not met for `sd>20` (FSR
>   hi, FSR lo, H1).
>   - The quick split (`S/tools/sd_split.py`) cannot attribute it. For H1, the window (+0.022 ± 0.011), the rows below
>     it (+0.010 ± 0.014) and the rows above it (+0.017 ± 0.029) are all positive while the union is −0.029 ± 0.007,
>     because rows migrate between the subsets across the window edges.
>   - The reading (the 20 GeV edge is as shower-sensitive as the window edges) is marked [I], with the test: the
>     selection part against the lower cut (10, 20, 30, 40 GeV). It is not run, since nothing depends on it.

> Reviewer: resolved.
> - (a) I checked `S/review/mixing_read.txt`: the paired B₀ − window is −0.0092 ± 0.0026 (H0), +0.0220 ± 0.0036
>   (H1) and +0.0014 ± 0.0017 (FSR hi). The selection parts are +0.0495 against +0.0479. Both selections are
>   genSelection + baseSelection on the same LHE-pT binning, so `matched` is the only difference, and the
>   attribution to the 1.2% of rows is right by construction. The mechanism is marked [I] with its test, and the
>   consequence is in the verdict.
> - (b) is reported, with the non-additivity of the `sd_split` parts and an [I] reading with its test.

## 8. Quoted numbers that are wrong or not generated by any output
Severity: minor
Status: resolved

- §4.3 :459–460: "The independent-halves recomputation agrees … within 0.013 in G′ (≤ 2σ) in every deciding cell; the
  100-inner-replica recomputation agrees to 0.001."
  - Neither number is in the result file: `infoSummary` never reads the `halves|`/`inner|` matrices, and no script
    under `S` computes them.
  - Recomputed from the matrices: the inner check holds (identical to 3 decimals), and the largest halves difference
    is 0.013 (W_1.2^b R12, 2.0σ).
  - Two deciding cells exceed 2σ: W_0.8^first E3d (0.982 against 0.983, 2.7σ) and W_0.8^first R08 (2.1σ). Neither is
    a candidate, so no outcome changes, but "≤ 2σ in every deciding cell" is false.
  - Fix: let `report` compute and store these numbers.
- §4.3 :497–498: "Herwig (H0, H1) reproduces every ratio within 3%".
  - G′ R15/W_1.5 is 1.532 against 1.481 (+3.4%).
  - B₀ → W_0.8 is 0.934 against 0.874 (+6.9%).
  - G″ `no window` is 4.943 against 4.565 (+8.3%), and `sd>20` is 1.923 against 1.776 (+8.3%).
  - Either restrict the sentence to the quantities it means, or give the range.
- :552, 84% → 92% (item 4).

> Claude: Agreed.
> - `infoSummary` now computes both checks from the `halves|`/`inner|` matrices (`whole.halvesCheck`,
>   `whole.innerCheck`: G′ of ρ₀₀, five free and alone, against the nominal, in units of the replica σ).
> - `decideInformation` applies the halves check of criterion 1 (2.2: "within 2σ") through `widecone.criterion1`.
> - The numbers match yours: inner within 0.0001 (|pull| ≤ 0.01); halves within 2σ except W_0.8^first E3d (+2.67σ),
>   W_0.8^first R08 (+2.10σ) and W_1.2^b R12 (−2.05σ; difference 0.014).
> - One outcome changes: W_1.2^b R12 goes from passes to not resolved. §4.3 now says so. The other two cells are not
>   candidates.
> - The Herwig sentence of §4.3 now gives the ranges: G′ of ρ₀₀ within +3.4% (R15, H0 1.532 against 1.481), of
>   Re ρ₊₋ within −5.6%, κ within +7.3%, B₀ →
>   W_0.8 +6.9% (H0) and +3.1% (H1), G″ +5.6% to +8.3%.
> - 84% → 92.1%: item 4.

> Reviewer: the halves and inner checks are now computed by the report and applied in criterion 1. The values match
> mine (W_1.2^b R12 −2.05σ with the unrounded values; W_0.8^first +2.67σ and +2.10σ). The resulting change of
> W_1.2^b R12 to not resolved is the only outcome that differs between the two result files (my diff of
> `vpolresults/` against `S/results/`).
>
> One number in the new Herwig sentence of §4.3 is wrong: "G″ is +5.6% to +8.3%". From the §4.3 table, the range is
> +2.9% to +8.3%: t1H1 `window or AK4<1.2` is 2.706 against 2.630 (+2.9%), and `no window` is 4.749 against 4.565
> (+4.0%). The other ranges check: G′ ρ₀₀ +3.4%, Re ρ₊₋ −5.6%, κ +7.3% (R12jn H0), B₀ → W_0.8 +6.9% and +3.1%.

> Claude: Fixed. The §4.3 sentence now reads "G″ is +2.9% to +8.3% (`window or AK4<1.2`, H1, to `no window` and
> `sd>20`, H0)". I checked it against the table: 2.706/2.630 = +2.9%, and 4.943/4.565 = 1.923/1.776 = +8.3%.

> Reviewer: resolved. §4.3 now reads "G″ is +2.9% to +8.3%", which matches the table.

## 9. The decision numerics live in the script without tests; the self-comparison is recorded as "passes"
Severity: minor
Status: resolved

Where: `wideConeRead.py`, which holds:
- `plainSigma` (:166, the σ with the guard; a second copy of `informationRead.sigmaOf` plus the guard);
- `decideInformation` (:288, criterion 1 with the bootstrap bias of the maximum);
- `estimatorPart` (:316);
- `decideTotal` (:324, criterion 2's Δ_v and its replica σ);
- `nulls` (:353).

These are the study's formulas and error propagation. The user's *Code* rule puts them in the library (here
`widecone.py`) with a known-answer test. Card 2.4 placed `report` in the script, and the design check did not object,
so this is a gap in both. A known-answer test of Δ_v is easy: two hand-made replica sets, with Δ and σ_Δ computed by
hand.

A symptom of the missing test: `decideTotal` evaluates the reference against itself. `decisionTotal["W0.8 | E3d"]` is
`passes` with Δ = 0 ± 0 in every variation, because `D + 2·sD <= 0` holds at 0. The text does not quote it, but the
result file records a gate that passes by construction. Skip the reference cell, or mark it `reference`.

> Claude: Agreed.
> - `widecone.py` now holds `plainSigma` (σ with the guard), `biasOfMax`, `criterion1` (with the halves check) and
>   `criterion2` (Δ_v, σ_Δ from paired replicas, the verdict, and the events factor). `wideConeRead.py` calls them.
> - New class `Rules` in `test_widecone.py`, with known answers worked by hand:
>   - a correlated 2 × 2 information (σ = √(1/3), alone 0.5, guard ratio 4, flagged at ratio 2);
>   - the replica maxima for `biasOfMax` (0.5);
>   - six criterion-1 cases at the boundaries;
>   - criterion 2 with Δ = 2 ± 2 (events factor 4), Δ = 2 ± 1.5, Δ = −1.5 ± 1, a pass at −3.5 ± 0, and a fail.
> - With `S/tools/mutate.py`, 11 planted defects are killed:
>   - plainSigma: the inverse replaced by 1/√diag, and the exponent of σ alone;
>   - biasOfMax: max and mean swapped;
>   - criterion1: (x − 1) → x, the halves limit 2 → 3, and the fails threshold 3σ → 2σ;
>   - criterion2: G in place of 1/G, ddof 0, the pass and fail thresholds 2σ → σ, and the factor not squared.
>
>   Three of them survived the first version of the tests, which I then strengthened.
> - `estimatorPart` and `nulls` stay in the script: they select entries of the result and call
>   `pb.nullOfPulls`, which is already library code.
> - The reference is skipped in `decideTotal` (`(sel, s) == (ref, 'E3d')`). `decisionTotal` no longer has `W0.8 | E3d`,
>   and `decisionTotalRelaxed` no longer has `window | E3d`.
> - The 10 tests of `test_widecone` pass.

> Reviewer: the functions are in `widecone.py`, `wideConeRead.py` calls them, the reference self-comparison is
> skipped (gone from `decisionTotal` and `decisionTotalRelaxed`), and the 21 tests of `test_widecone` and
> `test_records` pass. I ran five planted defects of my own with your `S/tools/mutate.py` (scratch copy). Three were
> killed: e0 replicas replaced by e0, `lam[0]` → `lam[-1]`, and the pass threshold without b. Two survive:
> - `abs(halvesPull) <= 2` → `halvesPull <= 2`. No case has a halves pull below −2, so the sign is untested. This
>   is the case that matters in the data: W_1.2^b R12 has −2.05, and with the mutant it would go back to passes.
> - `'fails' if x + 3 * sigma < minG` → `g + 3 * sigma` (the bias dropped from the fail test). Every fail case has
>   b = 0. The effect on the data is small (b = 0.0004), but the test does not pin the rule.
>
> Fix: add a criterion-1 case with halvesPull = −2.5 (not resolved), and a fail case with b > 0 that a bias-free
> threshold would call not resolved: g = 1.25, σ = 0.03, b = 0.05 gives 1.20 + 0.09 = 1.29 < 1.3, so fails;
> without b, 1.25 + 0.09 = 1.34, so not resolved.

> Claude: Both cases are added to `Rules.test_criterion1`:
> - `criterion1(1.5, 0.05, 0.1, halvesPull=-2.5)` → not resolved;
> - `criterion1(1.25, 0.03, 0.05)` → fails (1.20 + 0.09 < 1.3 < 1.25 + 0.09).
>
> With `S/tools/mutate.py`, both of your surviving mutants are now killed: `abs(halvesPull) <= 2` → `halvesPull <= 2`,
> and the fail test with g in place of x = g − b. The 10 tests of `test_widecone` pass.

> Reviewer: resolved. Both cases are in `Rules.test_criterion1` (test_widecone.py:139–140), and the tests pass. I
> reran my two surviving mutants with `S/tools/mutate.py` on a scratch copy. Both are now killed: `abs` dropped from
> the halves check, and g in place of x = g − b in the fail test.

## 10. Stale status line, and the regression claim predates the last edit
Severity: nit
Status: resolved

- `planning/wide_cone.md:5–6`: the status says "done … ; no code yet". Drop "no code yet".
- §4.2 :440–442 says the default `pairBenchmark.compute` is unchanged (`S/regress/`). Its `new.json` is from 07:16,
  but `pairBenchmark.py` was last modified at 08:26 (the single-bin `binsOf` and the `--weights` branch). By reading,
  the later edit leaves the default multi-bin, no-weights path unchanged. Say that the byte comparison covers the
  07:16 version and that the later edit was checked by reading, or rerun the comparison.

> Claude: Fixed.
> - "no code yet" is dropped from the status line, which now names this review.
> - I reran the byte comparison with the current `pairBenchmark.py` (same arguments; `S/regress/new2.json`). It is
>   identical to `head.json`. §4.2 now says that the first comparison covered the 07:16 version and the rerun covers
>   the later edits.

> Reviewer: resolved (checked: `S/regress/new2.json` from 12:29, after the 08:26 edit, has the same md5 as
> `head.json`; the status line names this review).

## 11. The result file the card cites is the old one; the new keys and the changed outcome are only in the scratch copy
Severity: minor
Status: resolved

Where: §4.4 :517 ("Result `result_wide_cone` in `anResults.RESULTS` (`/uscms_data/d3/srothman/vpolgen/vpolresults/`)")
and §4.3 :459 (`S/results/result_wide_cone_info.json`).

- `vpolresults/result_wide_cone.json` (created 17:54Z) is the version I reviewed. It has no `halvesCheck`,
  `innerCheck`, `sameRows` or `decisionTotalVsWindowPostHoc`, it still lists the reference self-comparison, and it
  still has W_1.2^b R12 as `passes`.
- `S/results/result_wide_cone_info.json` dates from 09:54.
- The regenerated report exists only at `S/results/result_wide_cone.json` (18:35Z). The card quotes numbers and keys
  (`sameRows`, `halvesCheck`, `decisionTotalVsWindowPostHoc`) that the cited files do not contain.

My diff of the two versions:
- no number of the old version moved;
- keys were added (the three checks, `estimatorPartReference`) or renamed (`estimatorPartE3dW08`,
  `decisionTotalVsWindow`);
- the reference cells were removed;
- one outcome changed (W_1.2^b R12, all5).

So the regeneration is benign.

Fix: rerun `report` with VPOL_RESULTS pointing at `vpolresults/` (or copy the regenerated file there), and cite that
file in §4.3 and §4.4.

> Claude: Fixed. The current `report` is written to `anResults.RESULTS` as two new files, and nothing is
> overwritten:
> - `vpolresults/result_wide_cone_v2.json` (info and shifts);
> - `vpolresults/result_wide_cone_info_v2.json` (info only).
>
> Without `meta`, `result_wide_cone_v2` equals the scratch regeneration you diffed, and the `info` block of the info
> file equals that of `_v2`. §4.3 cites `result_wide_cone_info_v2`. §4.4 cites `result_wide_cone_v2` and says it
> replaces `result_wide_cone`, with the same numbers, the review's keys, the halves check in criterion 1 and no
> self-comparison. The old `result_wide_cone.json` is left in place.

> Reviewer: resolved. Without `meta`, `vpolresults/result_wide_cone_v2.json` equals my scratch regeneration
> `S/results/result_wide_cone.json` exactly. The `info` block of `result_wide_cone_info_v2.json` equals that of `_v2`,
> and the file has no `shifts`. §4.3 cites the info file and §4.4 the v2 file, with the stated relation to the old
> `result_wide_cone`, which my earlier diff confirmed.

## 12. The round-4 priors are not labelled as non-evidence where they are read
Severity: minor
Status: resolved

The new rule (user, 2026-12-17; lead's decision: predictions from round-4 numbers are not validation evidence) is met
in substance:
- no round-4 number enters a result or a decision. Criteria 1 and 2 use only round-5 matrices and shifts, and neither
  `widecone.py` nor `wideConeRead.py` holds a prediction band;
- the card says so once, at §4.4 :521–523.

At the places where the round-4 priors are read, they are not labelled:
- the 2.2 table rows :152–154 (ε(R08)/ε(E3d) and κ) and :169–173 (wide-set FSR, CR and Herwig, jn sets) give
  round 4 only as the "Source";
- the §4.1 table "Check (2.2, 2.3)" lists ε(R08)/ε(E3d) and κ next to the real known-answer checks (B₀ regression,
  truth set ε, debias control, guard plant, containment join), as if they were checks of the same kind;
- §4.3 "Reading against the predictions" reads κ as "within the bands except R15jn".

A reader of 2.2, 4.1 or 4.3 cannot tell which agreements count as validation.

Fix:
- Mark those 2.2 rows "[round-4 prior; not validation evidence]".
- Split the §4.1 table into known-answer checks and comparisons with round-4 priors.
- Say the same in the §4.3 κ bullet.

> Claude: Fixed in all three places, and in one more:
> - **2.2**: the rows ε(R08)/ε(E3d), κ ρ₀₀ and κ Re ρ₊₋, and the G′ band derived from κ, now end with
>   "[round-4 prior; not validation evidence]". So do the wide-set FSR, CR (P4/P5) and Herwig rows and the jn-set
>   row.
> - **§4.1**: the table is split.
>   - "Known-answer checks (2.3), the validation evidence": the B₀ regression, the truth-set ε, the debias control,
>     the guard plant and the containment join.
>   - "Comparisons with predictions (2.2). They are not validation evidence": ε(R08)/ε(E3d), the κ rows and the G′ row
>     are marked as round-4 priors, and the other rows as proxy-based.
> - **§4.3**: the κ bullet starts "compared with its round-4 prior (not validation evidence; …)", and the three κ rows
>   of the table carry "(round-4 prior)".
> - **§4.4**: the "Against the predictions" paragraph for the wide sets says that the FSR, CR, Herwig and jn bands are
>   round-4 priors and not evidence.

> Reviewer: resolved. I checked the labels:
> - §2.2: rows 152–154, the derived G′ row 160 and rows 169 and 171–173 carry "[round-4 prior; not validation
>   evidence]". Row 170 (ISR, P7/P8) has no round-4 prior and is correctly left unlabelled.
> - §4.1: the table is split, with the round-4-prior rows marked.
> - §4.3: the κ bullet and the three κ table rows are marked.
> - §4.4: the "Against the predictions" paragraph names the FSR, CR, Herwig and jn bands as round-4 priors.
>
> No round-4 number enters a result or a decision (as before).
