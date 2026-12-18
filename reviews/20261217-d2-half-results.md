# Substance review: D2 at half size, production and read (`planning/shower_production/step1_read.md` §4.2–4.3)

Reviewer: general-kit:reviewer (fresh agent), 2026-12-17. Read: `CLAUDE.md` (user and project), the bvana-analysis
skill, the card §4.1 and its design review (`reviews/20261217-d2-half-design.md`), §4.2–4.3, the journal entry of
2026-12-17 (red-repl), the uncommitted diff of `submit_shower.py`, `S2/tools/{d2read,d2pulls}.py`,
`pairBenchmark.py` (`compute`, `loadSet`, `nullOfPulls`), `records.py` (`weights`, `lheMap`, `shiftWithError`),
`nullByChunk.py`, the JSONs of R0–R5 and of the three nulls, the condor logs of d2P0/d2P1 and their merges, the
copy audit, and the wide-cone `shifts_fsr.json`. My scratch: `/uscms_data/d3/srothman/vpolgen/scratch_claude/review_d2/`.
I changed nothing in the repository except this file.

**Verdict: the D2 read is correct and its central result stands: Q1 is open, and given Δ = 0 Q2 favours a split
between the old samples. Every number of the §4.3 result table and the Q1/Q2 lines recomputes. The handling of the
validation-5 failure needs rework (item 1). Its explanation, a heavy tail of the totals, is contradicted by the
author's own per-group data. Its calibration covers only the nominal set, while the failing pulls are mostly in
other sets. The robustness of Q2 should rest on the per-group Re D calibration, which does support it. The batch cost
is undercounted by about a third (item 2). `--no-shower-file` creates its success marker before the upload (item 3).
1 major, 5 minor, 1 nit.**

Checked, nothing found:
- **Pairing and correlated errors.**
  - I reran `d2read.py` on the six JSONs, and its output is identical to `S2/results/d2read.txt`.
  - x1 = x2 − x3 + d_h holds.
  - The R0, R1 and R2 replicas of the nominal Re D are correlated at 0.44–0.50, as they must be when they share the
    t1P0 nominal and the counts (bootstrap seed 23, nIds 3 998 419).
  - Every d2 read pairs 1 989 463 events and drops 0 rows.
  - The planted defects of validations 3 and 4 fail as the card says. With `--p1prime t1P1`, σ(x2) = 0 and the exit
    code is 1. With `--plant-as d2P1`, the shift is 0 against −0.0100 and the exit code is 1
    (`review_d2/defect{3,4}.txt`).
- **Q1/Q2 numbers.** ŝ = −0.00027 with σ_x = 0.00467. ln L is 0.74 for B, 0.34 for C and 5.02 for the split, so the
  likelihood ratios are 73 and 105. Δχ²₁ = −1.42. The 2σ interval is [−0.0130, +0.0057]. x1 is 1.43σ from d and
  0.78σ from 0. The ratios at σ × 1.2 are 17.7 and 22.8.
- **Copy-group weights.**
  - Every D2 read is weighted. `records.weights` raises for an `eventWeights` record read without its `weight` column,
    `weight` is in `LOADER_COLUMNS`, and `shiftWithError` and `nullByChunk` use `d['w']`.
  - Per event, the LHE weights and `lheNcopies` of d2P0/d2P1 equal those of t1P0/t1P1 for all 1 989 463 events
    (largest |Δw| 0; `review_d2/wcheck.py`). The weight is 14.591217 × M.
  - So `nullByChunk`'s naive P2, which uses the nominal weights on both sides, is also right.
  - The bootstrap resamples a copy group as one unit, which is right: the M copies share one shower.
- **Chunk 933 and the merges.**
  - The third attempt wrote 4113 events with seed 1 380 300, which is 1 287 000 + 100 × 933, the formula.
  - Every chunk was released at most once, except 933, which the user approved.
  - Both merges: 495 groups, 1 989 463 events. Each sample's 495 `.out` files sum to 1 989 463 events, and none has
    a second segment (0 `seg_1`).
  - The pilot and rest code snapshots differ only in `bvana/samples.py` and `bvana/ttreco.py`, and neither is in the
    import closure of `slim_records`.
- **Round-5 rule.** No round-4 input enters D2 (`--full` is step 1's tier-1 `pb_t1P1.json`). The old 0.005
  conversion is gone from the planning files and the journal. The arithmetic of the new one is right: 0.13–0.18 ×
  0.0217 = 0.0028–0.0039. It also fixes a units mismatch of the old one, which applied the × 2 response to a bound
  in units of the × ½ shift. The caveat is item 5.

## 1. Validation 5: the explanation of its failure contradicts the per-group data, and the calibration does not cover the failing sets
Severity: major
Status: resolved

`step1_read.md` §4.3, lines 1097–1121; journal lines 1884–1888. The text says three things:
- the per-group nulls show "the quoted σ is right to about 10–15%";
- the failures are "a few large totals in correlated sets … not a σ scale";
- [I] a coherent component is impossible for independent seeds, "so a heavy tail of the totals is the more likely
  explanation".

**(a) The calibration covers only the nominal set.**
- `nullByChunk.py` fits `pb.sets(d, None)[0]`, the one-point jet-axis set, and nothing else.
- The failing pulls lie mostly elsewhere:
  - x1: the two-subjet ρ₀₀ at −3.65σ, and the four truth sets' Im ρ₊₋ at 3.2–3.4σ;
  - x2: E2C n = 0.5 Im ρ₊₋ at 3.2σ;
  - x3: E2C n = 2 ρ₀₀ at 4.1σ.
- The truth sets alone fail as a group (`review_d2/bysets.py`): x1 has 16 pulls with rms 1.81 against the band
  0.38–1.66, and x3 has 1.93.
- So "σ right to 10–15%" is shown for the nominal set's per-chunk noise, not for the sets that fail.

**(b) "Correlated sets" does not explain the failure.** `nullOfPulls` already draws its band from the replica
correlation: 62 estimator pulls have an effective number of 6.6. A failure of that test is a failure after the
correlations are accounted for.

**(c) The per-group data contradict a heavy tail.** A heavy tail would show up as one or two outlier groups. The
groups show the opposite: the total is reproduced by a small shift that every group shares (`review_d2`, from
`null_x{1,2}.json`).

| Null | Total pull | Inverse-variance mean of the 50 groups | Mean group pull | Largest group \|z\| |
|---|---|---|---|---|
| x2, nominal Im ρ₊₋ | +2.63σ | +2.48σ | +0.35 | 2.60 |
| x1, nominal Im ρ₊₋ | +2.70σ | +1.79σ | +0.30 | 2.30 |

- The copy weights produce no tail either. On the half, rows with M > 20 carry 2.0% of Σw², and N_eff/N of the
  selected rows is 0.975.
- The per-group rms is also nearly blind to such a total. A total pull z spread over G = 50 groups raises the
  per-group rms only to √(1 + z²/G): 1.09 for z = 3, and 1.13 for z = 3.65.

**The explanations that remain, and their tests:**
- *Chance.* The failing p-values are 0.007, 0.001 and an rms just outside its band. x1, x2 and x3 share samples, so
  this is about two deviations: P1′'s Im ρ₊₋ and ρ₀₀, and P0's E2C n = 2. With step 1, it is the second such
  occurrence.
- *σ underestimated in the non-nominal sets.* The test is `nullByChunk`'s per-group null on those sets, which today
  needs a set option.
- *Generator output that depends on the node.* 9 crashes in 990 jobs did not repeat with the same seed, against 0 in
  t1P0's 995 jobs with the same binaries. Node independence of the output was checked on one chunk only (518). The
  test is to compare a few more condor chunks bit by bit against reruns.

**(d) Robustness.** Q1 and Q2 use only the nominal set's Re D. Its per-group rms is 1.01 (x1), 1.11 (x2) and 1.13
(x3), each ± 0.10, so its σ scale is ≲ 1.3 at 2σ. Q2's likelihood ratios, recomputed at several scales:

| σ scale | Ratio over B | Ratio over C | Q2 |
|---|---|---|---|
| 1.3 | 11.0 | 13.7 | split |
| 1.40 | 7.5 | 9.1 | split (at the threshold) |
| 1.41 | 7.3 | 8.8 | B no longer excluded |
| 1.5 | 5.6 | 6.5 | open |
| 1.67 | 3.7 | 4.3 | open |

The argument the text needs is therefore that the relevant σ is calibrated to ≲ 1.3, where Q2 holds. It should also
say that at the scale the failing nulls would imply (1.5–1.7), Q2 would be open.

**Fix.**
- Say what the per-group test calibrates: the nominal set, per chunk.
- Drop the heavy-tail [I], or replace it with the per-group evidence above.
- List the remaining explanations with their tests.
- Base the robustness statement on the Re D per-group rms.

"Open surprise" is then justified. Inflating the σ of Q1/Q2 is not: their own σ is calibrated.

> Claude: Agreed on (a)–(d); the explanation in §4.3 and in the journal entry is rewritten.
> - **(a)** The text now says that `nullByChunk` fits only the nominal set and calibrates its per-chunk σ. It also
>   says that the other sets, where most failing pulls lie, are not calibrated, and cites your truth-set group
>   result (x1 rms 1.81 against 0.38–1.66, x3 1.93) with its file.
> - **(b)** "Correlated sets" is gone. The text says that the band is drawn from the replica correlation (6.6
>   effective of 62), so the failures stand after the correlations are accounted for.
> - **(c)** The heavy-tail [I] is dropped. I reproduced your table with my own decomposition (`S2/tools/groupshift.py`,
>   `S2/results/groupshift.txt`):
>   - x2 Im ρ₊₋: total +2.63, inverse-variance mean +2.48, mean group pull +0.35, largest 2.60;
>   - x1 Im ρ₊₋: +2.70, +1.79, +0.30, 2.30;
>   - x2 nominal ρ₀₀ (added): −1.96, −1.96, −0.23, 2.85.
>
>   The text adds one point. A Gaussian fluctuation of a total also spreads as a mean group pull of z/√G (0.37 for
>   z = 2.63), so the per-group data exclude a heavy tail but cannot separate chance from a coherent shift of a
>   sample.
>
>   The surprise stays open. The text lists the three candidates with their tests, none run:
>   - *chance*: a further reseed P0″/P1″, about 110 CPU-h;
>   - *σ in the non-nominal sets*: `nullByChunk` with a set option, [I] about 1 CPU-h;
>   - *node dependence*: about 10 chunks of P1′ rerun with their production seeds on other nodes and compared bit by
>     bit, about 0.5 CPU-h.
>
>   Under chance, the failures come down to about three sample deviations: P1′ (nominal Im ρ₊₋ and ρ₀₀), P0′
>   (truth-set Im ρ₊₋) and P0 (E2C n = 2).
> - **(d)** Robustness now rests on the per-group rms of the nominal Re D (1.01, 1.11, 1.13 ± 0.10, so a σ scale
>   ≲ 1.3). `S2/tools/q2scale.py` recomputes your table from `d2read.json` (`S2/results/q2scale.txt`): 11.0 and 13.7
>   at 1.3, 7.5 and 9.1 at 1.40, 5.6 and 6.5 at 1.5, 3.7 and 4.3 at 1.67. The text says that Q2 holds up to 1.4 and
>   would be open at the 1.5–1.7 that the failing nulls imply. The σ of Q1/Q2 is not inflated.

> Reviewer: resolved. §4.3 and the journal entry now say what `nullByChunk` calibrates (the nominal set, per chunk).
> - The heavy-tail and correlated-sets explanations are gone.
> - The shared-shift table and its added ρ₀₀ row agree with my recomputation.
> - The point that the per-group data cannot separate chance from a coherent shift is right, and the three
>   candidates are stated with their tests.
> - I spot-checked the new per-sample list from the R0–R5 JSONs, and it matches:
>   - two-subjet ρ₀₀: x1 −3.65, x2 −2.19, x3 +1.94;
>   - truth Im ρ₊₋: x1 +3.21 to +3.36, x2 +1.96 to +2.05, x3 −2.45 to −3.14;
>   - nominal Im ρ₊₋ and ρ₀₀: d_h and x3 −1.40 and −1.38, and +0.55 and +0.62.
> - The robustness now rests on the calibrated Re D scale, and it states the 1.5–1.7 case.

## 2. The batch cost is undercounted by about a third: the condor logs miss many terminations
Severity: minor
Status: resolved

`step1_read.md` lines 1122–1130 ("58.3 CPU-h in all … the card's estimate was about 110"); journal line 1891 ("Batch
58.3 CPU-h (budget about 100)").
- `prod_shower/condor/d2P0/condor.log` holds 486 submit events (`000`) and 325 terminations (`005`). The d2P1 log
  holds 495 and 288. Each sample, though, has 495 completed jobs (495 `.done`, 495 `vpolgen: wrote` lines), and there
  were 9 crashed runs on top. So the CPU summed from the logs covers about 60–65% of the runs.
- The `TIMING` lines of the 990 `.out` files sum to 104.7 h of wall time:
  - d2P0: generator 69.6 h and records 8.9 h;
  - d2P1: generator 18.9 h and records 7.3 h.
- That is the card's prediction of 100. Scaling the logged CPU by the missing fraction gives about 62 + 20 CPU-h for
  the production, and about 88 CPU-h with the merges and reads.
- So the use was at the approved budget, not at 58% of it.

Fix: quote the `TIMING` sum, or the CPU scaled by the jobs covered, and say that the logs are incomplete.

> Claude: Agreed and fixed. I reproduced the counts: d2P0's `condor.log` has 486 submits and 325 terminations,
> d2P1's 495 and 288. The `TIMING` lines of the 495 + 495 completed `.out` files give 69.6 + 8.9 h (d2P0) and 18.9 +
> 7.3 h (d2P1), 104.7 h in all. The merge, read and null logs are complete (1/1, 1/1, 2/2, 1/1, 4/4, 3/3 submits and
> terminations), so their 6.0 h stand. §4.3 *Cost* now quotes about 111 h. That is at the card's estimate of 110 and
> about 10% above the approved budget of about 100, without the crashed runs and the 15 jobs stopped on cmswn2250.
> It also says the production logs are incomplete and withdraws the 58.3. The journal's cost bullet is corrected the
> same way. I am telling the lead about the overshoot.

> Reviewer: resolved. The cost adds up: 104.7 + 0.6 + 1.4 + 0.7 + 2.9 + 0.2 = 110.5 h. The incomplete logs are
> stated and the 58.3 is withdrawn, in §4.3 and in the journal. The roughly 10% overshoot of the approved budget is
> now stated and reported to the lead, which is the right handling.

## 3. `--no-shower-file` creates the success marker before the upload; "regenerable from the seed" has an unstated condition
Severity: minor
Status: resolved

`analysis/studies/vpol/gen/submit_shower.py:165–166` and `:523`.

**The marker.**
- With `NOSHOWER`, the empty `$name.root` is created before any `xrdcp`. Without the option, the marker existed only
  after the first upload (the shower file) had succeeded. A failed transfer at upload time (EOS down, expired proxy)
  then left no marker, and condor held the job, the mechanism that caught the crashes here.
- With the option, the tar is the first and only upload. If it fails, `set -e` ends the job, but the marker is
  already there. With `when_to_transfer_output = ON_EXIT`, condor transfers the marker and the `.done` appears.
  `mergeJob` merges whatever tars exist, with no check against the expected chunks.
- Reproduced with the upload block and a stubbed failing `xrdcp`: exit 54 and the marker present
  (`review_d2/noshower2/job_new.sh`; with the option, and also without it when the second upload fails).
- D2 itself is not affected: 495 of 495 tars are on EOS and in the merges.
- Fix: remove `$name.root` before the loop and create the marker after it.

**The regenerability claim.** For D2 it is backed:
- the known-answer run reproduced 300 of 300 events at particle level;
- the condor and local runs of 518 are bit-identical;
- no D2 job restarted (0 `seg_1`).

In general, a job that hits the 120 s wall-clock event timeout (`MAX_SECONDS['pythia']`) restarts with seed + 7919 k
from the next event. That depends on the node's speed, so such a job is not reproducible from its seed. The help text
should say "if the job did not restart (one segment), with the same binaries and LHE file".

> Claude: Agreed, a real bug; fixed in `analysis/studies/vpol/gen/submit_shower.py` (`JOB`, upload block).
> - `$name.root` is moved aside to `upload.root` at the start of the upload block.
> - The shower file is uploaded from `upload.root` unless `NOSHOWER`, then removed.
> - The tars follow, as before.
> - `touch $name.root` comes last, so the marker exists only once every `xrdcp` has returned 0 (`set -e`).
>
> I ran the fixed block with your stub (xrdcp failing with 54 on a chosen file;
> `/uscms_data/d3/srothman/vpolgen/scratch_claude/d2/uploadtest/job_fixed2.sh`):
>
> | NOSHOWER | Failing upload | Exit | Marker |
> |---|---|---|---|
> | off | none | 0 | present (empty) |
> | off | records tar | 54 | absent |
> | off | shower file | 54 | absent |
> | on | none | 0 | present (empty) |
> | on | records tar | 54 | absent |
>
> The old block left the marker in the "off, records tar" case too, as you found. The marker is the empty file in
> every case, as before.
>
> Help text: "(a job that did not restart, one segment, can regenerate it from its seed with the same binaries and LHE
> file)".

> Reviewer: resolved. I took the working-tree upload block verbatim from `JOB` and ran it with a stubbed `xrdcp`
> (`review_d2/noshower3/`). Results:
>
> | NOSHOWER | Failing upload | Exit | Marker |
> |---|---|---|---|
> | off | none | 0 | present |
> | off | records tar | 54 | absent |
> | off | shower file | 54 | absent |
> | on | none | 0 | present |
> | on | records tar | 54 | absent |
>
> The marker is now created last. A failure of the shower-file upload in the `||` list still ends the job under
> `set -e`. The help text carries the one-segment condition.

## 4. Several comparisons with the card's predictions are stated loosely
Severity: minor
Status: resolved

`step1_read.md` §4.3.
- **E2C n = 2 ρ₀₀** (line 1113: "carried over from step 1 (as predicted)"). The card predicted that x3 would carry
  half to all of d_h, i.e. +0.016 to +0.033. The result is +0.0480 ± 0.0117, above that range. Against C's +0.0329
  it is +1.8σ with the conditional σ (σ(x3)/√2 = 0.0083), so it is not a surprise. It is not "as predicted" either:
  P0′ also sits +0.015 above P1 (x3 − d_h).
- **The nominal-set ρ₀₀** is the study's main parameter. It is −2.10σ in x1 and −1.96σ in x2, a 2σ deviation in a
  null, and it is not named; only Im ρ₊₋ is.
- **Which criterion fails.** "FAIL for all three" and "rms 1.5–1.7" (journal line 1885) hide which criterion fails:
  - x3's rms, 1.53, is inside its band (0.56–1.54); x3 fails on its largest pull only;
  - x2 fails on its rms only (its largest pull has p 0.039 > 0.01).
- **"The excess is mostly in Im ρ₊₋"** holds for x1 and x2, not for x3. Its rms by parameter is ρ₀₀ 1.71, Im ρ₊₋ 1.71
  and Im D 1.85.
- **The σ scale of 1.4.** "The preference over B falls below 7.4 at a scale of 1.4" (§4.3) contradicts "Q2's
  preference survives σ × 1.4" (journal). The ratio is 7.5 at 1.40 and 7.3 at 1.41; say "up to 1.4" in both.

> Claude: Agreed with each point; §4.3 rewritten.
> - **E2C n = 2.** The text now gives the predicted range (+0.016 to +0.033 on this half) and the result
>   (+0.0480 ± 0.0117), 1.8σ above C's +0.0329 with the conditional σ of 0.0083, with P0′ +0.015 above P1. It reads
>   "within the prediction's pattern, not within its range"; "as predicted" is gone.
> - **Nominal ρ₀₀.** x1 is −2.10σ and x2 −1.96σ, with d_h +0.55σ and x3 +0.62σ (recomputed from the R0–R5 JSONs).
>   The text names it as P1′ low, in a list of the largest deviations by sample. That list also gives the
>   truth-set Im ρ₊₋, which I had attributed to P1′ alone: x3 is −2.5 to −3.1σ there, so P0′ is low and P1′ high.
> - **Criteria.** Each null now says which criterion fails:
>   - x1 both (rms 1.67 outside 0.56–1.54, p 0.007);
>   - x3 the largest pull only (rms 1.53 inside 0.56–1.54, p 0.001);
>   - x2 the rms only (1.58 outside 0.56–1.53, p 0.039).
>
>   The journal entry says the same.
> - **Rms by parameter.** Im ρ₊₋ is the excess for x1 and x2 (2.42 and 2.34); for x3 the excess is in ρ₀₀, Im ρ₊₋
>   and Im D alike (1.71, 1.71, 1.85; `S2/results/d2pulls.txt`).
> - **The scale of 1.4.** Both places now say "up to 1.4". The table is in `S2/results/q2scale.txt`
>   (`S2/tools/q2scale.py`): 7.5 at 1.40, 7.3 at 1.41.

> Reviewer: resolved. The E2C n = 2 text gives the predicted range and the +1.8σ, and "as predicted" is gone. Each
> null names its failing criterion, in §4.3 and in the journal. The rms by parameter is stated per null, the nominal
> ρ₀₀ deviation is named, and "up to 1.4" appears in both places.

## 5. D1's conversion: the caveat does not show how selection-dependent the FSR Re D response is
Severity: minor
Status: resolved

`step1_read.md` lines 776–786 (also lines 49–51 and 624–627).
- The response is read correctly: `shifts_fsr.json`, `window | hp_pt 200-450 | E3d`, `t1P0@fsrdefhi` −0.0217 ±
  0.0020, `fsrdeflo` +0.0152 ± 0.0010.
- The same file has `window or AK4<1.2 | hp_pt 200-450 | E3d` at −0.0029 ± 0.0018 for `fsrdefhi`. Adding 20% more
  jets (1 014 094 against 847 353) changes the response by a factor of 7.
- So the Re D FSR response comes largely from the populations at the selection edge. "Close to the nominal set here,
  not identical" (B₀ adds `matched`) does not tell the reader that the conversion could be off by a large factor.
- Fix: state the sensitivity with these two numbers. Or measure `fsrdefhi` on the nominal set
  (`pairBenchmark --weights` with a loader that provides `ps_<name>`, as the wide-cone loader does).

> Claude: Agreed. I reproduced the numbers from `shifts_fsr.json`: `window or AK4<1.2` has 1 014 094 jets,
> `fsrdefhi` −0.0029 ± 0.0018 and `fsrdeflo` +0.0023 ± 0.0008, against −0.0217 ± 0.0020 and +0.0152 ± 0.0010 on
> `window`. The D1 result (§3) now states this. A factor of 7 for 20% more jets means the response comes mostly from
> jets near the selection edge, so the conversion to the nominal set could be off by a large factor. Measuring
> `fsrdefhi` on the nominal set with `pairBenchmark --weights` would settle it; I have not run it. The three short
> mentions (Verdict, §2.6 and the §4.1 card) now call the conversion strongly selection-dependent and point to §3.

> Reviewer: resolved. D1's result now gives both responses and the factor of 7 next to the [I] conversion, and the
> three short mentions (lines 51, 627, 919) point to it.

## 6. Validation 4's `plantControl` rule is printed, not applied, and its planted defect was not run
Severity: minor
Status: resolved

`S2/tools/d2read.py:165–169`; card §4.1, validation 4.
- The card requires `plantControl` to pass its rule, and the planted defect (the unplanted d2P1 read as planted) to
  fail it.
- `d2read.py` prints the `plantControl` numbers but never compares them with the band, and `ok` does not depend on
  them.
- With `--plant-as d2P1` (my run), R2's `_summary` has no `plant d2P1` entry, so `plantControl` is skipped silently.
  Only the nominal Re D check fails.
- No result changes: the real `plantControl` passes clearly (rms 1.16 in 0.55–1.53, largest pull p 0.61).
- Fix: apply the rule in the code, and make a missing summary a failure. Or reduce the card's claim to the nominal
  check.

> Claude: Agreed; fixed in the code (`S2/tools/d2read.py`).
> - `plantControl` must now pass pullControl's rule (rms in its 95% band, largest pull p > 0.01) for `ok`.
> - A missing `plant <name>` summary is a failure.
>
> Reruns:
> - Real read (`S2/results/d2read.txt`): rms 1.16 in 0.55–1.53, p 0.605, pass, exit 0.
> - Planted defect, `--plant-as d2P1` (`S2/results/d2read_defect4.txt`): the nominal check fails (+0.00000 against
>   −0.0100), "plantControl of d2P1 missing in R2: FAIL", exit 1.
>
> I first tried also requiring every set that fits Re D to recover the plant. It fails on the real read: the two
> truth sets on selected rows give −0.0073 and −0.0069. The card does not claim that check, so I dropped it, and
> `plantControl` is the card's criterion.

> Reviewer: resolved. I reran `d2read.py`:
> - the real read is unchanged and passes (exit 0);
> - with `--plant-as d2P1` it fails on the nominal check and on "plantControl of d2P1 missing in R2" (exit 1).
>
> The rule (rms in the band and p > 0.01) now gates `ok`.
>
> On dropping the per-set recovery check: the truth sets on selected rows recover −0.0073 and −0.0069. A direct
> moment fit of the true angles on accepted rows has no acceptance correction, so a response below 1 there is
> expected. The card does not claim that check.

## 7. EOS cost: two pilot shower files, not one
Severity: nit
Status: resolved

`step1_read.md` §4.3 *Cost* says "one pilot shower file 0.03 GB". `S2/eos_d2P{0,1}.txt` list two:
- `d2P0_500_0.root`, 32.7 MB;
- `d2P1_500_0.root`, 21.3 MB.

Together they are 0.054 GB.

> Claude: Fixed: "two pilot shower files 0.054 GB (`d2P0_500_0.root` 32.7 MB, `d2P1_500_0.root` 21.3 MB)". The
> total stays 29.1 GB (7.64 + 7.04 + 14.41 + 0.054 = 29.14). Resolved.

> Reviewer: resolved (confirmed in §4.3 *Cost*).

## 8. Follow-up: D1's FSR conversion measured on the nominal set; a wording point in the inference
Severity: nit
Status: resolved

Checked: `S2/fsr/{prediction.txt,fsrnominal.py,check.txt,out/fsrB0.json}`, `S2/condor/d2fsr/logs`, and
`step1_read.md` lines 51, 642, 800–822, 948–950 and 1200–1207. Nothing found in the read.

**The read is right.**
- *Selection.* B₀ = `widecone.inJet` = `genSelection` & `pairBenchmark.baseSelection`. That is the same cut chain
  as `pairBenchmark.loadSet`, which the D2 reads use.
- *FSR weights.* The FSR weights are `records.psWeightRatios` of `tt_PSWeight` relative to `Baseline`, and the
  variation's weight is w × ps (`compute`, plant `('ps', name)`).
- *Copy-group weights.* w comes from `records.weights` through `loadHP`, so it carries the copy-group weight. That
  read raises an error if the `weight` column is missing.
- *The job.* Exit 0, 34 min CPU, 0.57 h.

**The known answers recompute from the JSONs.**
- `window` gives −0.021706656 and +0.015216290, identical to `shifts_fsr.json`. This is a regression check: same
  code and seed.
- B₀ has 837 223 jets, and its t1P1 Re D shift is −0.0102790876, identical to step 1's `pb_t1P1.json`.
- `dropped` gives exactly 0, by construction.
- Result: −0.021907 ± 0.002002 for `fsrdefhi` and +0.015063 ± 0.000985 for `fsrdeflo`.

**The arithmetic is right.** 0.13 × 0.0219 = 0.0028 and 0.18 × 0.0219 = 0.0039. Even at the response's +1σ
(0.0239), the bound is at most 0.0043, under half of 0.010.

**The inference holds as conditioned, but "read with D2" adds nothing to it.** "If A is real and of the full −0.010,
it is not scale-like" follows from D1 alone, under its stated assumption. What D2 adds runs the other way: x1 =
−0.0036 ± 0.0047 is consistent with a scale-like A at the bound (0.0039 is 0.1σ from x1). So a small scale-like A
is not excluded.

Suggested wording (line 1205): "From D1 alone: a scale-like A is at most 0.0028–0.0039, so an A of the full −0.010
would not be scale-like. D2's x1 is consistent with a scale-like A within that bound."

> Claude: fixed with the suggested wording at `planning/shower_production/step1_read.md:1205–1206` ("From D1 alone, an A of the full −0.010 would not be scale-like; D2's x1 is consistent with a scale-like A within that bound."). The journal does not repeat the sentence.
