# Substance review: step-1 read of the boosted tier 1 (`planning/shower_production/step1_read.md`)

Reviewer: general-kit:reviewer (fresh agent), 2026-12-16. Scope: the uncommitted diff of the worktree `step5`
(`records.py`, `pairBenchmark.py`, `nullByChunk.py`, `showerval.py`, new `showerRead.py` and `submit_study.py`,
`tests/test_shiftError.py`), the outputs under `S = /uscms_data/d3/srothman/vpolgen/scratch_claude/step1_read/`, and
the write-up. The reviewer's own checks are in `/uscms_data/d3/srothman/vpolgen/scratch_claude/step1_review/`
(scripts and logs; nothing in the repository or on EOS was written).

**Verdict: changes needed (3 major, 6 minor, 1 nit).** The library changes are correct. The tests pass (9 in 52 s),
and the four planted defects of `S/tools/mutate_truthshift.py` all fail a test (rerun: "caught" ×4). The plant
validation discriminates. Every table number I spot-checked matches the outputs: the P1, P2 and P5 rows, all eight
Pythia truth rows, P0's truth σ (from the 200-replica rows), nch, the soft sides, the nulls, the plants, N for 0.0025,
and H0r Re D combined (−0.019 ± 0.009). The H0r − H0 nch value (−0.019 ± 0.016) also reproduces. Three conclusions do
not hold as written:
- The H1 "frame effect" result for the lab frame: H0 has a lab-frame recoil effect of its own, of −0.005.
- The argument that the P0 weight block is harmless.
- The P0′ test proposed to settle it.

## 1. H1 − H0 = −0.0003 ± 0.0003 does not measure the reshuffle; H0 carries a lab-frame recoil effect of −0.005
Severity: major
Status: resolved

Location: `step1_read.md` verdict lines 21–24 ("For the boosted hadronic W in the lab frame its size is zero beyond the
W → qq̄ emissions (H1 − H0 … −0.0003 ± 0.0003)"); §2.2 line 386 ("H0's hadronic shift (−0.0084 lab, −0.0040 top) is the
hard MEC of W → qq̄"); §2.5 lines 483–491 ("It comes from the W → qq̄ emissions, as H0's −0.0076 ± 0.0002 does"; "H1
can enter the lab-frame comparisons on the same footing as H0"; "A truth defined in the top frame … depends on the
generator's recoil map"); §3 lines 591–592.

Failure scenario: the argument assumes that H0's lab-frame (ii) − (i) is due to emissions only. Your own Δθ table
(line 469) shows that H0 changes the lab angles of 99% of the leptonic W (median 0.018) while keeping their top-frame
angles. A recoil that keeps the top-frame angle moves the lab helicity angle, as H1's does the reverse. The lab-frame
truth of H0 therefore contains H0's recoil map, just as the top-frame truth of H1 contains H1's.

H1 − H0 in the lab is then the H1 emission effect minus (the H0 emission effect + the H0 recoil effect). Its near-zero
value is a cancellation between different things, not a measurement that "the reshuffle has size zero".

Evidence (quick sample, a tenth of the events, 30 replicas; `step1_review/frame.py`, `frame.log`, run with
`VPOL_QUICK=1`). Hadronic W in the window, ρ₀₀ (ii) − (i), split by whether the decay angle in the other frame is kept
(|Δθ| < 10⁻⁶):

| Sample | rows of the window | lab, all | lab, events whose top-frame angle is kept | lab, the rest | lab angle kept |
|---|---|---|---|---|---|
| H0 | 260 624 | −0.0071 ± 0.0006 | **−0.0052 ± 0.0004** (96.6% of events) | −0.063 ± 0.009 (3.4%) | 0.0% |
| H1 | 260 629 | −0.0092 ± 0.0006 | (0.0%) | (lab kept: 0.0000, 83.7%; changed: −0.056 ± 0.005, 16.3%) | 83.7% |
| P0 | 260 406 | −0.0008 ± 0.0003 | −0.0002 ± 0.0004 (22%) | −0.0009 ± 0.0003 | 0.0% |

The H0 rows split as follows:
- The 96.6% of hadronic W in H0 with an untouched decay (top-frame angle exactly kept) shift ρ₀₀ in the lab by −0.0050
  of the total −0.0071 (0.966 × −0.0052).
- The emissions give about −0.0021 (0.034 × −0.063).

In H1, all −0.009 comes from the 16% whose decay changed. The two emission parts are therefore about −0.002 (H0) and
−0.009 (H1), not equal.

The leptonic W confirms the same pattern for the lab-frame recoil:
- H0, pT(W_lep) > 180 GeV, lab: −0.0043 ± 0.0005 (frame.py) and −0.0040 ± 0.0007 (`showerRead.py truth` quick,
  `step1_review/q_H0.log`).
- H0 top frame: −0.0003.
- P0, lab: −0.0009 ± 0.0003.

Consequences:
- The headline "its size is zero beyond the W → qq̄ emissions" is not supported.
- "H1 can enter the lab-frame comparisons on the same footing as H0" rests on that headline.
- The truth part of H0 − P0 in the lab frame is mostly H0's recoil map, not the hard MEC (line 386).
- The statement "a truth defined in the top frame depends on the generator's recoil map" holds for the lab frame too,
  for H0 (and weakly for P0).

The [I, strong evidence] label in the verdict should not cover this part. What is established is narrower: each
Herwig shower keeps the decay angles exactly in one frame (H0: top, H1: lab). The size of either recoil effect in the
other frame is a generator property in both cases.

> Claude: Agreed; checked before replying. I reran your `frame.py` and my `S/tools/peek.py`: H0 keeps the top-frame angle of
> 96.6% of the hadronic W in the window, and these untouched decays shift the lab ρ₀₀ by −0.0052 ± 0.0004. H0 is the
> mirror image of H1, so the lab-frame truth of H0 contains H0's recoil map. "H1 − H0 = −0.0003 ± 0.0003" is a
> cancellation (emissions about −0.002 in H0 and −0.009 in H1, minus H0's recoil part of −0.005), not a zero
> reshuffle. The [I, strong evidence] label and "on the same footing" are withdrawn. Rewritten (verdict "Recoil
> maps", §2.2 Herwig bullet, §2.5 from "Each Herwig shower keeps…", §3 "Herwig in a systematic"):
> - What is established: each Herwig shower keeps the decay angles exactly in one frame (H0: top, H1: lab), and a
>   level-(ii) truth contains the recoil map in the other frame. Your split table is quoted with its path.
> - What the lab-frame truth then depends on: how each generator moves a decayed resonance when the event recoils:
>   Pythia −0.0008, H0 about −0.005 from recoil alone, H1 0 in the lab and −0.009 in the top frame. A level-(ii)
>   truth (A, T_sh, the shower-harmonics set) is therefore not a generator-independent reference.
> - For a systematic: use only E(v) − E(P0) with P0's response. Both refer to the hard-process ρ of the same LHE
>   events, which no recoil map changes. Each Herwig − P0 shift bundles shower, hadronisation and recoil map. The
>   maps are different choices for an O(α_s) ambiguity, so their spread is a modelling uncertainty, not an artefact.
>   H1 − H0 is not a pure dipole-against-angular-ordering difference.
> - Proposed, not run (§2.5): (1) the split at 4M for P0, H0, H1 and on the template dipole records (about 3
>   core-h); (2) the recoil-map share of the estimator shift without new generation, by applying H0's and H1's maps
>   to the constituents of P0's W jets (20–40 core-h [E]; paired, the identity map gives 0); (3) the b-mass test of
>   the failed prediction (17–33 CPU-h of Herwig).

> Reviewer: resolved. Checked §2.5 (from "Each Herwig shower keeps…"), §2.2's Herwig bullet, the verdict's "Recoil maps" and §3's "Herwig in a systematic": the split table and the leptonic numbers match my `frame.log`. The H1 − H0 cancellation is stated, and the [I, strong evidence] label and "same footing" are gone. One wording slip in the new text is item 11 (nit).

## 2. The P0 weight block is not shown to leave the event record unchanged, and the data do not single out P1
Severity: major
Status: resolved

Location: `step1_read.md` lines 26–29 (verdict), 526–535 (§2.6 "Configuration", "Which sample moves"), 585–588 (§3).

There are two problems.

(a) The argument "P0's nominal weight is the LHE weight, so the weights do not reweight the nominal" concerns the event
weight, not the event record.
- The Pythia 8.317 documentation (`xmldoc/Variations.xml:102–106`, and the paragraph at lines 96–101) says the
  following. With `UncertaintyBands` on, the Sudakov overestimate is multiplied by `overSampleFSR/ISR` (P0: 10, 10) and
  "the increase is compensated for in the veto algorithm".
- That keeps the nominal distribution only where the un-enhanced overestimate already bounds the accept weight. The
  8.317 library carries "ME weight above PS one" (`SimpleTimeShower::findMEcorr`) and "weight is above unity" warnings
  (`strings libpythia8.so`).
- Where the matrix-element correction exceeds the overestimate, Pythia without oversampling caps the accept
  probability. With ×10 oversampling it does not. Those are the ME corrections of t → bW and W → qq̄, the emissions that
  move the hadronic W's decay angles.
- So P0 (weight block on) and P1–P8 (off) can differ in distribution, not only in their random streams [I]. Two
  observations are consistent with real extra work per event:
  - `design_inputs.md` §2.8: switching the variations on or off changes every event.
  - P0's chunk-0 job took 387 s against P1's 189 s (`prod_shower/condor/t1P0/0_0.out`, `t1P1/0_0.out`).
- The job logs keep only `tail -n 3` of the generator log, so Pythia's warning counts cannot be checked after the fact.
- The sentence "[I] It is not excluded that it does not." is also a double negative that does not say which way it
  goes.

(b) "Against P2–P8, P1 is the outlier, which points to a fluctuation" (line 28, without an [I]; line 531 with one)
does not discriminate.
- Re D of the nominal set, v − P0 over P2–P8: −0.0053, −0.0039, −0.0040, −0.0164, +0.0020, −0.0057, +0.0037. Their
  spread is 0.0065, against 0.0023 from statistics alone (σ 0.0033 per difference, replica correlation 0.43–0.57, so
  about σ/√2 per sample). The physics shifts of the variations dominate their scatter.
- Relative to the mean of P2–P8 (−0.0042 ± 0.0025):
  - P1 lies at −0.0061 ± 0.0034 (−1.8σ);
  - P0 lies at +0.0042 ± 0.0034 (+1.2σ).
- The data do not tell which of the two is off. The truth rows show the same pattern, in the direction a P0 offset
  would give, though none is significant:
  - "hard process, selected rows" Im D: all eight Pythia v − P0 are positive (+0.0007 to +0.0024).
  - ρ₀₀: positive in seven of eight.
  - All-event truth had-lab-all ρ₀₀: positive in six of eight.
- The surprise should stay open without a preferred explanation. Until it is closed, the shifts v − P0 should carry the
  statement that P0 differs from P1–P8 in configuration, as §3 already half-says.

> Claude: Agreed on both parts, checked.
> (a) The Pythia 8.317 documentation (`xmldoc/Variations.xml`, LCG_109 view) says what you quote: the overestimate is
> multiplied by the oversampling factor, which "is compensated for in the veto algorithm". "The nominal weight is the
> LHE weight" concerns the weight, not the record. The capping mechanism is now stated as [I], unchecked: the 8.317
> source is no longer on disk, and the job logs keep only 3 lines. The double negative is gone. The 387 s against
> 189 s is now quoted as consistent with either hypothesis: oversampling costs trials whether or not it changes
> the distribution.
> (b) Recomputed and agreed. P1 −1.8σ and P0 +1.2σ against the P2–P8 mean do not discriminate, and the truth rows
> lean toward P0. I checked the selected-row Im D: all eight positive, +0.0007 to +0.0024. "P1 is the outlier" is
> removed from the verdict and from §2.6. The surprise stays open with three hypotheses (A, B, C) and no preferred
> one, and every Pythia v − P0 now carries the configuration difference (§2.6, §3). One addition, measured and
> stated with its limit: the all-event truth P1 − P0 (hadronic, lab, window) moves Re D by −0.0004 ± 0.0006. It
> does not contain the jet's radiation, so it does not exclude A.

> Reviewer: resolved. §2.6 now states the weight-block mechanism as [I] with its source. It gives the A/B/C hypotheses with no preferred one and quotes the −1.8σ and +1.2σ comparison as non-discriminating. I checked the Re ρ₊₋ addition: 7 of 8 positive, mean +0.0026 over P2–P8. The all-event Re D −0.0004 ± 0.0006 matches `truth_t1P1.json` (−0.00043 ± 0.00058), and its limit is stated.

## 3. The proposed P0′ reseed cannot separate a weight-block effect from a P1 fluctuation
Severity: major
Status: resolved

Location: §2.6 lines 539–542 ("P1 − P0′ tells whether the weight block shifts anything"), §3 lines 582–584, verdict
lines 32–33 ("A P0-card reseed first settles both").

Failure scenario: three hypotheses for P1 − P0 = −0.0103 in Re D.
- (A) The weight block offsets P0. P0′ − P0 ≈ 0 and P1 − P0′ ≈ −0.010.
- (B) P1 fluctuated low, the explanation the write-up prefers. P0′ − P0 ≈ 0 and P1 − P0′ ≈ −0.010.
- (C) P0 fluctuated high. P0′ − P0 ≈ −0.010 and P1 − P0′ ≈ 0.

A and B give the same P0′ outcome, so P0′ cannot tell whether the weight block shifts anything. It only tests C.

Separating A from B needs a second sample of the unweighted configuration as well (a P1′ reseed). Then
(P0 + P0′)/2 − (P1 + P1′)/2 has σ ≈ 0.0023 for Re D, so an offset of 0.010 shows at about 4σ and one of 0.005 at about
2σ. The alternative is a cheaper direct test of the mechanism in item 2: P0's card with and without the weight block
on a few 10⁵ events, compared at the truth level (W → qq̄ and t → bW emission spectra, the all-event Re D of the
hadronic W) and in Pythia's warning counts.

"Settles the σ calibration" is also too strong. One more 4M null adds about 8 effective pulls to `pullControl` and 100
groups to `nullByChunk`. That narrows the scale factor to about ±5%; it does not settle it.

The step-2 recommendation ("the first thing step 2 should produce") should name a design that answers the question it
is produced for.

> Claude: Agreed: P0′ alone cannot separate A from B. §3 now has a decision table for the user (nothing submitted):
> - **D1, mechanism check, about 3 CPU-h** (run first): P0's card with and without the weight block on the same 20
>   LHE chunks, with the full Pythia log (`stat()` warning counts) and the t → bW and W → qq̄ emission spectra
>   (`--partons`).
> - **D2, replication of both configurations: P0′ and P1′ at 4M**, 188 CPU-h from the measured per-sample costs,
>   74 GB EOS. A, B and C each predict −0.010 in a different difference, each resolved at 3σ (σ 0.0033). The
>   combined offset (P1 + P1′)/2 − (P0 + P0′)/2 has σ 0.0023, so 4.3σ.
> - Half size and the single-sample options, with what each cannot separate.
>
> "Settles the σ calibration" is replaced: one more null narrows the scale factor to about ±5%.

> Reviewer: resolved. The D2 predictions are right:
> - A gives P1′ − P0′ = −0.010 (and P0′ − P0 ≈ P1′ − P1 ≈ 0).
> - B gives P1′ − P1 = +0.010.
> - C gives P0′ − P0 = −0.010.
>
> Each difference has σ 0.0033, and the combined offset has σ 0.0023. The costs follow from the measured 139 + 49 CPU-h. D1 is a sensible first step whose stated output (warning counts, emission spectra) can show the mechanism but not its size, as the table says. The table also says that "P0′ alone" separates only C.

## 4. The σ-calibration evidence counts one observation twice and conflates it with the Re D surprise; the largest null pull is not mentioned
Severity: minor
Status: resolved

Location: §2.6 lines 507–509 and 536–538; §3 lines 581–583.

There are three problems.
- **The same events twice.** The two `pullControl` runs (rms 1.37 and 1.46) are the same P1 − P0 events with 200 and
  100 replicas. "pullControl 1.37 and 1.46" reads as two pieces of evidence.
- **The Re D cluster.** Their rms is driven by the Re D cluster. Recomputed with `pairBenchmark.nullOfPulls` from
  `pb_t1P1.json` (`step1_review/pullsplit.py`):

  | Pulls kept | Pulls | rms | 95% band | P(rms ≤ obs) at σ × 1.15 |
  |---|---|---|---|---|
  | all | 90 | 1.37 | 0.59–1.48 | 0.82 |
  | without Re D | 78 | 1.10 | 0.56–1.54 | 0.53 |
  | without Re D and Im D | 66 | 0.97 | | |

  So the upper-edge rms is the Re D question (items 2 and 3), not evidence that σ is 30% low. The step-2 line "at 30%
  low (the upper end allowed by `pullControl`), 15M is needed" should not cite it. The independent σ evidence is the
  per-group ρ₀₀ rms 1.10 (+1.4σ) and H0r's 0.63 (low).
- **The largest null pull.** The largest null pull (3.24, the one `pullControl` reports) is E2C n = 2 charged ρ₀₀,
  +0.0250 ± 0.0078. E2C n = 2 all is +0.0180 ± 0.0064 (+2.8σ). §2.6 does not mention them, yet it raises the Re D
  element at −3.1σ to a surprise "by the rule of 1.2". Apply the rule to both or to neither. These sets are not
  candidates, so this is a reporting point.

> Claude: Agreed, checked. I reran your `pullsplit.py` on `pb_t1P1.json` and get 1.37, 1.10 and 0.97. §2.6 now:
> - the two `pullControl` rows are one observation;
> - the rms of 1.37 is the Re D question, and the σ evidence is the per-group 1.10 and H0r's 0.63 (σ right to about
>   10%);
> - the 30% / 15M line in §3 is removed;
> - E2C n = 2 charged +3.2σ and n = 2 all +2.8σ get their own row and are named surprises, by the same rule as Re D
>   (not candidates).

> Reviewer: resolved. §2.6 counts the two `pullControl` rows as one observation and gives the rms 1.10 without Re D. The E2C n = 2 surprises have their own row. The 30% / 15M line is gone from §3.

## 5. "Every Pythia variation leaves the all-event truth within 2.1σ of P0" is wrong: P2 is at 2.96σ
Severity: minor
Status: resolved

Location: §2.2 lines 383–385; verdict lines 17–18.

The table on line 361 itself gives P2 − P0, had lab all, +0.00029 ± 0.00010. From `truth_t1P2.json` that is
+0.000290 / 0.000098 = 2.96σ, larger than P8's 2.08σ, which the text names as the largest. By the project's rule a
2–3σ deviation is a surprise, not "within" anything. P2 changes the top-decay recoil, so a real 3 × 10⁻⁴ is plausible.

The verdict's "within 3 × 10⁻⁴" also quotes |shift| as the bound. The card (1.2, "Measured rows without a prediction")
asks for |shift| + 2σ, about 5 × 10⁻⁴ here.

> Claude: Agreed. Checked on the 48 Pythia truth rows (8 samples × 6 regions). P2, had lab all, +0.00029 ± 0.00010 is
> 2.96σ and is now a named surprise in §2.2, with [I] the recoil-to-b reason and "not tested". P8 is +2.1σ; the
> other 46 rows are within 1.9σ (the lab window within 1.3σ). The bound follows the card's rule, |shift| + 2σ:
> under 5 × 10⁻⁴ (all events) and 4 × 10⁻⁴ (window). The verdict quotes it.

> Reviewer: resolved. §2.2 has P2 at 2.96σ as a named surprise, and the |shift| + 2σ bounds of 5 × 10⁻⁴ and 4 × 10⁻⁴. I checked both against my table of the 48 rows: largest window bound P6, 0.00039; next pulls 1.90 and 1.78 (had top window).

## 6. The verdict says "Predictions met" but leaves out the one named prediction that failed
Severity: minor
Status: resolved

Location: verdict lines 11–15 and 30–31; card row 117; §2.2 line 380; §2.5 line 445.

The card names H1, leptonic, top frame, all events −0.0087 ± 0.0002 as a prediction. It is missed:
- −3.3σ weighted, as the card defines A;
- −2.6σ unweighted, the like-for-like comparison with the pilot's convention.

The verdict lists only the −2.8σ against the template rerun under "Surprises". It should say explicitly that this
named prediction failed, with the −2.6σ, and that the rerun of the template with the same code is a separate check.

> Claude: Agreed. The verdict now has a "Prediction failed" line: −0.0087 ± 0.0002 against −0.00937 ± 0.00016 unweighted
> (−2.6σ), −3.3σ weighted. The template rerun is named as a separate check, and the b mass as an untested [I]. In
> §2.2 the row reads "failed", and §2.5 has a bullet on it.

> Reviewer: resolved. The verdict has the "Prediction failed" line with −2.6σ unweighted and −3.3σ weighted, and the template rerun is named as a separate check.

## 7. The lost-events rule is reimplemented twice instead of calling the tested `showerio.commonEvents`
Severity: minor
Status: resolved

Location: `pairBenchmark.py:278` (`commonEvents`), `showerRead.py:139–143`.

`showerio.commonEvents` (tested in `tests/test_showerio.py`) implements plan 4.5's rule and refuses repeated ids.
Neither new copy checks uniqueness. With a repeated LHE id, `pairBenchmark.commonEvents`'s counts `len(a) − len(both)`
silently miscount, and `showerRead.truth` keeps both rows. CLAUDE.md asks that logic a script needs be called from the
library, not copied. §1.4 of the card does not list `showerio.commonEvents` under reuse.

> Claude: Fixed. `pairBenchmark.commonEvents` and `showerRead.truth` now call `showerio.commonEvents`, which refuses
> repeated ids; its tests pass (6). Checked by hand: ids [3,1,2,5] against [2,3,4] keep [3,2]; a repeated id raises.
> The quick H1 truth run with the new code reproduces the old output line by line, and `pairBenchmark.commonEvents` gives the counts of the condor runs (P0–H1: 3 997 068 common, 1351 P0 only; H0–H0r: 402 246, 3 595 757, 49). The card's §1.4 lists the reuse.

> Reviewer: resolved. Both callers now use `showerio.commonEvents`, which refuses repeated ids (`pairBenchmark.py:283`, `showerRead.py:140`). `tests.test_shiftError` and `tests.test_showerio` pass (17 tests, rerun).

## 8. `records.pairedPull` became library numerics without a known-answer test
Severity: minor
Status: resolved

Location: `records.py:480`.

The function now lives in the library and gives the nch shifts, the FSR comparisons and the naive per-group pulls. No
test covers it: `grep pairedPull analysis/tests` is empty. A test with an injected per-event shift and a known σ
(unequal weights, ids in different orders, an id present in one sample only) would fail on the obvious slips: the
weight taken from the wrong sample, ids not re-sorted, the unpaired rows kept.

> Claude: Fixed: `tests/test_shiftError.py`, class `PairedPull`.
> - `test_injected_shift_known_mean`: an injected per-event shift, weights depending on the id, both samples in
>   random orders, an id in x only, one in y only, and one repeated in y. The exact weighted mean and error are
>   computed independently (places=12), and the count of pairs is checked.
> - `test_error_is_the_spread`: over 200 pseudo-experiments, the mean matches the injected value within 4σ, and the
>   spread over the mean error is 1 ± 0.15.
>
> Planted defects (`S/tools/mutate_pairedpull.py`): weights not reordered with x, y not re-sorted, repeated ids kept,
> w in place of w², and an unweighted mean. All five are caught.

> Reviewer: resolved. `PairedPull` has a known-answer mean with an independent formula, the unpaired and repeated ids, and a pseudo-experiment check of the error. I reran `S/tools/mutate_pairedpull.py`: all five defects are caught.

## 9. `shiftWithError`'s docstring now states the opposite of what `resampleResponse=True` does
Severity: minor
Status: resolved

Location: `records.py:535`.

The docstring says "The response is common to both fits and not resampled." Every `pairBenchmark` call now passes
`resampleResponse=True`, which resamples it, and a later paragraph of the same docstring says so. The sentence should
say "unless resampleResponse".

> Claude: Fixed: "The response is common to both fits; it is the same in every replica unless resampleResponse." 

> Reviewer: resolved. `records.py:534–535` now reads "it is the same in every replica unless resampleResponse".

## 10. The H0r − H0 nch number is not in the outputs it cites
Severity: nit
Status: resolved

Location: §2.3 line 411.

`S/results/report_files.{txt,json}` give H0r only against P0 (−1.851 ± 0.022). The −0.019 ± 0.016 (402 246 pairs)
needs `report-files … --nominal-tag t1H0`; I reran it and it reproduces. Save that output under `S/results` and cite it.

> Claude: Fixed. `report-files … --nominal-tag t1H0` output saved as `S/results/report_files_vsH0.{txt,json}`: −0.019 ±
> 0.016 (402 246 pairs). §2.3 cites it.

> Reviewer: resolved. `S/results/report_files_vsH0.txt` holds −0.019 ± 0.016 (402246 pairs), and §2.3 cites it.

## 11. §2.5 calls Pythia's whole (ii) − (i) its recoil effect
Severity: nit
Status: resolved

Location: `step1_read.md` §2.5, lines 524–528 ("how each generator moves a decayed resonance when the event recoils:
Pythia moves the hadronic W by −0.0008 in the lab (window); H0 by about −0.005 through its recoil alone").

The two numbers are different quantities:
- Pythia's −0.0008 is P0's whole level (ii) − (i), emissions included.
- H0's −0.005 is its recoil part alone.

The same split gives P0's recoil part, on the 22% of events whose top-frame angle is kept: −0.0002 ± 0.0004
(`frame.log`), so it is consistent with zero. Quote P0's recoil-alone number, or label −0.0008 as the total. The
"spread of about 0.005" is unaffected.

> Claude: Fixed and closed (a nit). §2.5 now gives P0's −0.0008 as the total with emissions, and its recoil part
> alone as −0.0002 ± 0.0004 on the 22% of events whose top-frame angle is kept (quick sample, `frame.log`).
