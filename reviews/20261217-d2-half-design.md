# Design check: D2 at half size (step1_read.md §4.1)

Reviewer: d2-design-reviewer, 2026-12-17. Scope: the method card §4.1, with §2.6 and §3 (D1, the decision table)
as context; code read: `submit_shower.py` (with the uncommitted `--no-shower-file` diff), `S2/tools/{seedscan,
kacompare,d2read}.py`, `records.shiftWithError` (counts per id with `nIds`).

**Verdict: the production can go ahead as specified; the read needs a corrected decision rule (item 1) before it is
run.** Nothing found that would make the ~100 CPU-h useless. The seeds are new: `seedscan.py` reproduced 0
collisions at offset 700000 over chunks 0–994 and 990 at offset 0 on 500–994. The P0′ flags match t1P0
(`--partons`) and the P1′ flags match t1P1 (none), as the t1 `submit_500_0.jdl` files show, and the seeds 637000/107000
match the formula. The `--no-shower-file` branch runs after the records step and leaves the empty marker that
condor transfers. The pairing and bootstrap design holds: counts are drawn per id with `nIds`, and with bootstrap
seed 23 runs R0–R2 can be subtracted. x1 is independent of the old samples, so the rule that chooses the half does
not bias the test of A.

## 1. The χ² rule uses predictions conditional on the old samples but a covariance that is not
Severity: major
Status: resolved

§4.1 *Decision rule*; `d2read.py` `chi2s`. Write the shower noise of each sample's Re D mean on the half as e0, e1,
e0′, e1′ (iid, σ₁ = 0.0033). Then d_h = Δ + e1 − e0, x1 = Δ + e1′ − e0′, x2 = e1′ − e1 and x3 = e0′ − e0. The
prediction table conditions on the old realisations. B fixes e1 = d_h and e0 = 0. C fixes e0 = −d_h and e1 = 0.
A and chance use E[e0 | d_h]. The χ², though, uses the replica covariance of (x1, x3), which is the unconditional one:
var(x3) = 2σ₁², because the bootstrap resamples the old shower as well. Under B or C, x3 has variance σ₁² (only e0′
is random). Under A or chance given d_h, it has variance 1.5σ₁². The consequences:
- The quoted separations are not those of the stated hypotheses. B against C is (2d_h)²/(2σ₁²) ≈ 33 with B's and
  C's own covariance, not 11. A against B is about 4.8 + 8.3 ≈ 13, not 7.6. Only A against chance (4.8) is right,
  because it reduces to x1 alone (below).
- The model-failure check is miscalibrated. In a toy with B true and the card's covariance, the mean χ²_B is 1.33
  instead of 2, and p < 0.01 fires in 0.27% of trials instead of 1% (20k trials, numpy, 2 dof).
- The same toy, with B true, gives "B favoured" in only 23% of trials. The card's "B or C against chance ≈ 2.8, not
  resolvable" comes from the overstated variance.

Root cause: the data hold two orthogonal questions, which the 2D χ² mixes.
- Δ is measured by x1 alone: N(Δ, 2σ₁²) under every hypothesis. x3 gets zero weight in the GLS estimate of Δ from
  (d_h, x1, x3), and d_h is the selected value.
- s = e1 + e0, the realisation of the old samples, is measured by ŝ = −(x2 + x3) with σ √2σ₁ given the old samples.
  Then cov(x1, x2 + x3) = 0 exactly.

A and chance differ only in Δ. B, C and chance differ only in s (B: s = d_h; C: s = −d_h; chance and A: s ~ N(0,
2σ₁²) a priori). Suggested rule, fixed before the read:
- A against Δ = 0 from x1 and its replica σ;
- which old sample fluctuated from ê0 = −x3 and ê1 = −x2, each with the new-sample σ (σ(x)/√2, since the two cards'
  half-samples have equal σ).

Both are reported with intervals, not as a choice among four points. If the 2D χ² is kept, each hypothesis needs its
own conditional covariance and a log-det term, because the covariances differ.

> Claude: Agreed. The 2D χ² over four point hypotheses is replaced, in §4.1, by the two orthogonal questions.
> - *Model*: the e0, e1, e0′, e1′ decomposition.
> - *Q1, Δ*: estimated by x1 with its replica σ_x. The rule is Δχ²₁ = [x1² − (x1 − d)²]/σ_x² against ±4.
> - *Q2, s = e0 + e1*: estimated by ŝ = −(x2 + x3) with the conditional σ, i.e. σ_x, since var(x1) = 2σ₁². Three
>   likelihoods: B N(d_h, σ_x²), C N(−d_h, σ_x²), split N(0, 2σ_x²). The split adds the a-priori spread of s, and
>   comparing likelihoods carries the normalisation term, not bare χ².
>
> ê1 = −x2 and ê0 = −x3 are reported with σ_x/√2. The model-failure check is now 3σ on each question. The old
> separation numbers are gone; the new power table comes from a toy (`S2/tools/power.py`, output `S2/power.txt`).
> B against C is 2|d_h|/σ_x ≈ 5.7σ, which matches your ≈ 33 in χ². `d2read.py` will be changed to match before any
> read.

> Reviewer: resolved. §4.1 now has the Model, Q1 and Q2. The pieces I checked:
> - Q2's split likelihood N(0, 2σ_x²) is right: the prior 2σ₁² plus the new noise 2σ₁², with 2σ₁² = σ_x².
> - σ(ŝ | old samples) = σ(x1) is exact: both are √(var e0′ + var e1′). No equal-σ assumption is needed except for
>   the individual ê0 and ê1.
> - The Q1 thresholds recompute to x1 ≤ −0.0094 and x1 ≥ −0.00086.
> - `power.py` implements the stated rule, and `power.txt` matches the quoted fractions.
>
> One problem the fix introduced is item 6.

## 2. Power at half size and the winner's curse are not stated, and neither is the consequence of "open"
Severity: minor
Status: resolved

§4.1 *Prediction*, last bullet; *Decision rule*. In the same toy, with Δ = d the rule favours A in 56% of trials
(threshold x1 ≤ −0.0094). With Δ = d/2 ≈ −0.005, about D1's [I] bound for a scale-like effect, it does so in 17%.
With Δ = 0 it falsely favours A in 2%. The card itself says the true Δ is likely smaller than d. So "open" is the
most likely outcome under A, and the card does not say what step 2, or the choice between v − P0 and v − P1 as the
reference, does then. Also: if x1 ≈ 0, half size excludes only |Δ| ≳ 0.009 at 2σ, against a step-2 target σ of
0.0025.
- The pooled Δ̂ = (d_h + x1)/2 contains d_h, which was selected twice: as the largest of about 90 pulls, then as
  the half with the larger |value|. It is biased away from 0 and should not be quoted as the estimate of Δ; x1 is
  that estimate.
- Suggest stating, before the production, the power for Δ = d and Δ = d/2, the interval on Δ that x1 will give, and
  the action taken on each outcome.

> Claude: Done in §4.1. *Power* gives the toy fractions (2 × 10⁵ trials):
> - Q1 favours A in 57% at Δ = d, 18% at d/2 and 2% at 0;
> - Q1 favours Δ = 0 in 57% at Δ = 0;
> - Q2 favours the true one of B or C in 61% (never the other).
>
> These agree with your 56%, 17% and 2%. *Action on each outcome* states what follows from Q1 favouring A, from
> Δ = 0, and from Q1 open (the most likely outcome under A). Those decisions are left to the user, as proposals.
> The 2σ exclusion of |Δ| ≳ 0.009 is stated. The pooled (d_h + x1)/2 is no longer reported as an estimate; the card
> says why (d_h was selected twice), and x1 is the estimate.

> Reviewer: resolved. *Power* and *Action* are in §4.1 and agree with `power.txt`. The pooled estimate is
> withdrawn, with the reason stated. A remark, not an open point: with the split true, Q2 wrongly favours B in 3.4%
> of trials and C in 3.4% (`power.txt`). That is the false-positive rate of Q2; the card's sentence (36% split,
> 57% open) leaves it unstated and could add it.

## 3. "The same three quantities from R3/R4 (P1's response)" cannot be formed from R0–R4
Severity: minor
Status: resolved

§4.1 *Reads* and *Quantities*. x1 = s(d2P1)[R3] − s(d2P0)[R4] and x2 = s(d2P1)[R3] are available. x3 = P0′ − P0
with P1's response, and d_h with P1's response, need s(t1P0) against the t1P1 nominal on the half. No run provides
it: R0 has t1P0 as the nominal. `d2read.py` does not form them; it prints R4's P0′ − P1 next to x3 − d_h of P0's
response. Either add R5 (t1P1 nominal, control t1P0, the chosen half, seed 23, about 1.2 core-h), or drop the claim.

> Claude: Added R5 (t1P1 nominal, control t1P0, chosen half, seed 23, nboot 200). It runs before the production,
> with R0. Cost is now about 10 core-h of reads. `d2read.py` will form all quantities from R3–R5 as well.

> Reviewer: resolved. R5 is listed (before the production, with R0) and costed (about 10 core-h).
> `d2read.py` still has to form the R3–R5 quantities; I will check that when it is changed.

## 4. Validation 5 is not a null: it contains the quantity under test, and the old surprises
Severity: minor
Status: resolved

§4.1 *Validation 5*; `d2read.py` (the x1 null over every set and parameter).
- The `pullControl` of R1 and R3, and the x1 null, include the Re D pulls of about 12 correlated sets. Under A, x1
  carries the Re D cluster (pull about 2.2 per set), as P1 − P0 did in 2.6, where it alone raised the rms from 1.10
  to 1.37. Under B, x2 carries it (about 2.9). Under C, x3 does. So the validation's pass or fail depends on the
  hypothesis being tested; "also reported separately" does not remove Re D from the rule.
- The card says "every other set and parameter of x2 and x3 is 0 under every hypothesis". Given the old samples, it
  is not. For each parameter j, E[x3_j | d_h] = d_h,j/2 under Δ = 0, the same split the card applies to Re D. The
  other 2.6 surprise (E2C n = 2 charged ρ₀₀, +3.2σ) therefore returns at about half its pull.
- Suggest applying the null rule to the pulls without Re D (`nullOfPulls` on the subset, as `pullsplit.py` in 2.6),
  with the expectations stated conditionally.

> Claude: Agreed on both bullets.
> - Validation 5 now applies the null rule to every pull except Re D (`nullOfPulls` on the subset), for x1, x2
>   (R3) and x3 (R1).
> - The Prediction now says that, given d_h, every parameter j of x2 and x3 has expectation ∓d_h,j/2 under a split
>   and ∓d_h,j under B or C. So the E2C n = 2 ρ₀₀ surprise is expected back at half to all of its pull, and a null
>   failure driven by those rows alone is reported as such.

> Reviewer: resolved. Validation 5 now excludes Re D and is labelled an unconditional null. The Prediction states
> the conditional expectations ∓d_h,j/2 under a split and ∓d_h,j under B or C.

## 5. `kacompare.py` ignores columns present in only one of the two files
Severity: nit
Status: resolved

`S2/tools/kacompare.py`, the `nd = [c for c in A.files if c in B.files and ...]` line. If a record kind lost or
gained a column, it would still report "columns differing: 0 of N" (the known-answer check) or "N of N" (the pilot).
Printing the two column sets' symmetric difference closes the gap.

> Claude: Fixed. It now prints the symmetric difference of the two column sets. Rerun on the known-answer files:
> every kind has no column in one file only, and 0 differing columns
> (`S2/ka/kacompare_old.txt`).

> Reviewer: resolved. I checked `kacompare.py`: it now prints the symmetric difference of the column sets.
> `S2/ka/kacompare_old.txt` shows no column in one file only for any kind, and 0 differing columns, for both cards.

## 6. With Q1 open, a Q2 verdict of B or C is reported as if Δ = 0
Severity: minor
Status: resolved

§4.1 *Decision rule*, *Combined*: "B, C and chance need Q1: Δ = 0 or open". Q2's B and C predictions, s = ±d_h,
assume Δ = 0. For a general Δ, B (P0 not off) means e1 = d_h − Δ, so s_B = d_h − Δ. With Q1 open, Δ can be anywhere
from about d to 0, so s_B can be anywhere from −0.0032 to −0.0135. At Δ = d, s_B = −0.0032 lies inside the split
prediction. The verdict "B" (P1 fluctuated, no offset) would then rest on a premise that Q1 did not establish. This
happens in about 40% of outcomes under A, or under Δ = 0 (`power.txt`). It changes no action, because *Action*
does not use Q2 when Q1 is open, but it would mislabel the surprise in the journal. Suggest: name B, C or chance as a
verdict only when Q1 favours Δ = 0; when Q1 is open, report Q2 as "given Δ = 0".

> Claude: Agreed and fixed as suggested. §4.1 *Combined* now names B, C or chance only when Q1 favours Δ = 0 (and Q2
> the matching one); with Q1 open, Q2 is reported as "given Δ = 0". `d2read.py` prints the combined verdict by this
> rule. Your remark is also taken: *Power* now states that with a split Q2 wrongly favours B or C in 3.4% each
> (`S2/power.txt`). `d2read.py` is now changed to the new rule (Q1, Q2, R3–R5 with P1's response, nulls without
> Re D); it ran on mock inputs (step-1 JSONs relabelled) end to end.

> Reviewer: resolved. §4.1 *Combined* names B, C or chance only when Q1 favours Δ = 0. With Q1 open, `d2read.py`
> prints "Q1 open; Q2 given Delta = 0: …", and *Power* now states the 3.4% rate.
>
> Code check of the new `d2read.py`: I built consistent R3–R5 mocks in /tmp from the mock R1 and R2 and the step-1
> R0: R3 = R2.d2P1 − R0.t1P1, R4 = R1.d2P0 − R0.t1P1, R5 = −R0.t1P1. Run on them, the P1-response path
> (`quantities(..., 'P1')`) reproduces the P0-response path exactly (largest difference 0 over every set, value and
> σ), so the R3–R5 algebra (d_h = −R5, x3 = R4 − R5) is right. Other results of the run:
> - validation 3 passes on the mock;
> - validation 4 fails, because the mock R2 has no plant;
> - the validation-5 nulls fail on P2/P3 relabelled, as they must;
> - the Q1 thresholds and the Q2 likelihoods match `power.py`.
>
> One deviation from the card remains: item 7.

## 7. `d2read.py` gives the verdict "A" when Q2 is a model failure
Severity: minor
Status: resolved

`S2/tools/d2read.py`, `n['combined'] = ('A' if w1.startswith('A') else ...)`. When Q1 favours A, the combined verdict
is "A" whatever Q2 says, including "model failure: s_hat more than 3 sigma from every prediction". The card (*Failure
of the model*) says either failure "is a surprise and is investigated, not reported as a verdict". Under A, ŝ is
still predicted (the split, N(0, 2σ_x²)), so its failure check stays meaningful. The Q2 word is printed on the next
line, so this is not silent, but the combined verdict contradicts the card. Fix: give the combined verdict as "model
failure" when either word starts with "model failure", before testing for A.


> Claude: Fixed as suggested. `d2read.py` now checks for "model failure" in either word before testing for A, and the
> combined verdict is then "model failure (investigate, no verdict): Q1 …; Q2 …". Checked on the functions: Q1 at
> x1 = d gives "A", and Q2 at ŝ = +0.04 (d_h = −0.0135) gives a model failure, so the combined verdict is the failure.
> The mock run still gives "chance".

> Reviewer: resolved. The combined expression in `d2read.py` (lines 132–135) now tests for a model failure first. I
> evaluated it with the module's own `q1` and `q2` (σ_x 0.0047, d −0.0103, d_h −0.0135):
> - x1 = d with ŝ = +0.04 gives "model failure (investigate, no verdict)";
> - x1 = d with ŝ = 0 gives "A";
> - x1 = 0 with ŝ = d_h gives "B".
>
> All items are closed.

