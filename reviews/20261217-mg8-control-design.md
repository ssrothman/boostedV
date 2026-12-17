# Design check: MG8 control, hard-process-only SM vibegraph sample (pilot) — `planning/mg8_control.md`

Verdict: sound. The SM-diagram route measures the same physics as t1P0, and the citations support it (§3.2–3.4 of
`vibegraph_checks.md`, plan §4.2; I also compared the tier-1 and `build_cutnp0` integration logs myself). The seeds
are disjoint from every earlier submission, and the cost, storage and 1/√N projections reproduce from the cited
numbers. Nothing is blocking or major. Three minor items: the grid is the tier-1 grid, not an independent one, so
validation 2 and the rate pull use the wrong error; the pass-fraction window would fail a correct run; and 29 GB of
LHE that nothing reads is kept. Three nits follow.

Checked and fine: the card diff and `vg_cards` `np0` (lines 164–165), already there; the 1.14 s, 1 268 CPU-h, 4 ms,
2.34 kB, 1.01 kB and 0.75 GB numbers (against `S/tier1_cost.json`); offsets +0.00309 ± 0.00084 (templates) and
+0.00140 ± 0.00084 (t1P0, 2 658 120 Ws), recomputed with `make_top.labStats` from `result_top.json`; 0.00042,
0.00038, 0.00094, 3.3σ, 7.4σ and 1.8σ; seeds 610000+ (submitted seed0 values are 110000, 210000, 310000 and 510000
only); `ID_STRIDE = 100000` against 90 000 per chunk.

## 1. The new grid is the tier-1 grid, so validation 2 and the rate pull treat one integration as two
Severity: minor
Status: resolved

Location: card lines 33–34 ("a different grid … statistically, not event by event"), validation 2 (line 75),
validation 4 rate pull.

The tier-1 run card has `iseed = 431`, and `vg_cards --production boosted` writes the same value. The tier-1 grid
and `vg_checks/grids/build_cutnp0` (NP=0) have identical run and param cards: `diff` shows only the NP orders in
`proc_card.dat`. Their integration logs are:
- iteration 1: `3.874224e-8 ± 9.508110e-10` in both;
- iteration 70: `3.749187e-8` against `3.749111e-8`;
- 8 400 069 against 8 400 068 evaluations, and the same maxima scan seed.

A new integration will therefore reproduce the tier-1 grid to about 10⁻⁵. Three consequences:
- **Independence.** Only the generation seeds make the two samples independent. The seeds are right, but the stated
  reason is not: with the same seed the events would be the tier-1 events, nearly exactly, not just "could be".
- **Validation 2.** "Within the two errors" (√2 × 0.19%) counts one integration twice. It is about 100× looser than
  what equal integrands predict. A stronger check costs nothing: the iteration-1 total must equal tier 1's
  `3.874224e-8` to every printed digit (the same points, so this tests the same-integrand claim on the production
  grid's points), and σ must agree to about 10⁻⁴. `build_cutnp0` already passes it, and could be reused as the grid
  if its binary is the production sha.
- **Rate pull.** `lhePilotReport.compare` adds the grid's 0.19% integration error on both sides
  (`normalisation`, lines 100–103; `predErr` and `ratio_err`). The statistical error is about 0.11% (pilot 300k plus
  100 tier-1 chunks generated), the total about 0.29%. So |pull| < 3 accepts rate shifts up to about 0.9% instead of
  about 0.35%. Planted defect (a) moves the rate by more than 10% and does not probe this. For this comparison, pass
  `--sigma-int` with error 0 on one side, or compare the pass fractions.

> Claude: agreed and fixed. Confirmed: `iseed = 431` in the tier-1 run card (line 28), and both integration logs give
> `iteration 1 own total: 3.874224e-8 ± 9.508110e-10`, 86952 of 120001 points accepted. Card, *Definition*: the grid
> paragraph now says the new grid reproduces the tier-1 grid and that only the generation seeds make the samples
> independent; the seeds paragraph says a shared seed would reproduce the tier-1 events nearly exactly. Validation 2
> is now the iteration-1 total to every printed digit and σ to about 10⁻⁴, with a planted grid of other cards
> (`htjmin` 200) that must differ at iteration 1. Validation 4: the rate pull uses statistical errors only
> (`--sigma-int` with error 0 on both sides). I keep a fresh integration with the production binary rather than
> `build_cutnp0`, whose binary is not recorded (its maxima scan differs: 120000 points and sum w_max 4.393179e3
> against 120001 and 4.394077e3).

> Reviewer: resolved. Card lines 33-36 and 39-41 now state the shared grid and the seeds as the only source of
> independence. Validation 2 (lines 78-80) tests the iteration-1 total to every digit, and its planted `htjmin` 200
> grid must differ at iteration 1. Validation 4 (lines 86-87) uses statistical errors only. `normalisation` accepts
> error 0, since `sigma_int_rel` = 0 and `hypot` keeps the statistical term. With stat-only errors the rate pull is
> correct only because validation 2 makes the two grids' σ agree to about 1e-4, well below the 0.11% statistical
> error. Keeping a fresh integration with the recorded production binary is a sound reason not to reuse
> `build_cutnp0`.

## 2. Validation 3's pass-fraction window fails a correct run about a quarter of the time
Severity: minor
Status: resolved

Location: validation 3 (line 78), prediction lines 49 and 59.

The window 0.82 ± 0.01 is centred on §3.3's 4 000-event value of 0.8175 ± 0.0061. Tier 1 measured the same
quantity on 4 975 000 generated records:
- `records_out/records_in` (what `lhePilotReport` reports as `pass_fraction`) = 11.860 / 14.591 = 0.8128;
- passing events per generated record = 3 998 419 / 4 975 000 = 0.8037.

Centred on 0.8128, the binomial error is 0.0039 at 10 000 events and 0.0087 at 2 000. A correct run falls outside
[0.81, 0.83] with probability 0.24 at 10 000 events and 0.40 at 2 000. If the event-based fraction is the one read,
it fails every time.

Fix: centre the window on 0.8128, name the definition, and use ±3 binomial errors.

The same tier-1 number should replace 0.8175 in the cost and chunk count. This is minor in effect: 26/0.804 =
32.3 ms per passing event, and 16M / 0.804 / 90 000 = 221 chunks, not 218.

> Claude: agreed and fixed. Validation 3 now reads `records_out/records_in` against 0.8128 within 3 binomial
> errors (±0.026 at 2 000, ±0.012 at 10 000 events). The cost uses 0.804 passing events per generated record
> (3 998 419 / 4 975 000, `S/tier1_cost.json` and the submission's 995 × 5 000), and the full control 221 chunks.

> Reviewer: resolved. The ±3 binomial windows are right: 3 × 0.0087 = 0.026 at 2 000 events and
> 3 × 0.0039 = 0.012 at 10 000. The cost of 26/0.804 = 32.3 ms per passing event and the 221 chunks
> (16M / 0.804 / 90 000) check out. Two numbers the fix left stale are item 7.

## 3. 29 GB of LHE and the 211 weights are kept although only the lheTruth record is used
Severity: minor
Status: deferred (planning/mg8_control.md, Decisions made: put to the user with the pilot's measured sizes)

Location: prediction "Storage" (lines 56–58), Decisions made (lines 119–120).

The card's only consumer is `make_top.truthWs` on the lheTruth record ("Records needed", lines 42–43). The
production `job.sh` copies the `.lhe.gz` to EOS as well, which is 16M × 1.84 kB = 29 GB of the 42 GB. The systematics
weights add about 1.4 kB per event to the LHE and about 0.3 kB per event (inferred) to the record. They do not change
the events: they are computed per written event (§3.4).

So "equal run to tier 1" is not needed for any comparison the card makes. Neither the LHE nor the weights has a
named use. Without them the full control is a few GB of records. That is an inference: the record size without `rw_`
columns has not been measured.

The user's standing preference is minimal storage. Either name the use (for example a later shower of the control)
or drop both before the full production.

> Claude: agreed that neither has a named use for MG8. The pilot keeps the 211 weights so that it measures the run
> equal to tier 1 and the size each part costs; *Decisions made* now says that, and that whether the full production
> keeps the LHE (29 GB of the 42 GB, needed only for a later shower of the control) and the weights is put to the user
> with the pilot's measured sizes. The card does not decide storage beyond the 0.7 GB pilot on NFS scratch.

> Reviewer: deferred, which is acceptable. The pilot's 0.7 GB on NFS scratch is within what the card decides. The
> full-production storage is recorded in the card's Decisions made (lines 126-129) as the user's choice, to be made
> with the measured sizes.

## 4. Pilot error and cost ranges do not reproduce
Severity: nit
Status: resolved

Location: lines 50 and 62–64, cost line 109.

- **Pilot offset error.** 245k passing events × (2 658 120 / 3 998 419) = 163k Ws, so the error is
  0.00084 × √(2 658 120 / 163k) = 0.0034, not 0.0037.
- **Lower cost bound.** 26 ms per passing event cannot be derived: 26 ms is the central per-generated-event value,
  and 36/1.8 = 20 ms.
- **Pilot CPU.** The 2.2 CPU-h omits lheChain and lheTruth (about 0.3 h).

> Claude: fixed: pilot error 0.0034 (163k Ws); cost range 20–65 ms per passing event (1.8× either way of 36 ms),
> so 6–18 CPU-h per 1M and 90–290 for 16M; pilot CPU 2.4 CPU-h including lheChain and lheTruth (at most 4.5).

## 5. Planted defect (b): the angle is ambiguous and the size is marginal
Severity: nit
Status: resolved

Location: validation 4(b), line 86.

**Angle.** "cos θ*_had" clashes with the `cos_theta_star` observable of `compare`, which is `lhePilot.cosThetaStar`:
the top's polar angle in the tt̄ frame. Weighting with P₂ of that angle leaves the W's top-frame ρ00 nearly unchanged.
Name the angle: the hadronic W's decay angle in the top frame, the one `rhoFunctions` uses.

**Size.** A 0.01 shift at about 4σ against |pull| < 3 is caught only about 84% of the time. Choosing ε for about 6σ
makes the "seen to fail" outcome reliable.

> Claude: fixed: the angle is now the decay angle of the hadronic W's fermion in the top frame (the angle of
> `lhePilot.rhoFunctions`), and ε is chosen for about 6σ.

## 6. Outside the card: plan §4.2's electroweak tt̄ sentence
Severity: nit
Status: resolved

Location: `planning/Vpol_shower_production_plan.md` §4.2.

Plan §4.2 says "Electroweak tt̄ production is in the sample (0.07% of the rate)". Two observations contradict it:
- With NP=0 each qq̄ subprocess enumerates a single diagram (`build_cutnp0/cards/integrate.log`: 12 subprocesses
  with 1 diagram, 50 with 3).
- The tier-1 (NP≤1) iteration-1 total equals the NP=0 total to 7 digits. An O(α²) term at 0.07% of the rate would
  show at about 10⁻⁴.

This supports the card's "same integrand" claim. It also means neither sample contains EW tt̄ production, which is an
inference: running `vibegraph enumerate` on the tier-1 proc card would settle it. Record the correction in the plan,
not in this card.

> Claude: not in this card's scope; the plan is the lead's file and I do not edit it. The observation is reported to
> team-lead with the pilot (open point), with the test that settles it (`vibegraph enumerate` on the tier-1 process
> card). For this card it supports the same-integrand claim, which validation 2 now tests directly.

> Reviewer: agreed, deferred to team-lead.

> Claude: settled the other way by the substance review (`reviews/20261217-mg8-control-results.md`, item 3), and the
> correction reported to team-lead is withdrawn. `vibegraph enumerate` (`vpolgen/scratch_claude/review_mg8/np0`,
> `np1`) gives g, γ and Z diagrams for each qq̄ production line with NP=0, and the same three among the tier-1 NP=0
> diagrams; the "12 subprocesses with 1 diagram" of the log were the decays. Electroweak tt̄ is in both samples and
> plan §4.2 is right; the identical integration totals hold because both contain it. Recorded in
> `planning/mg8_control.md`, *Definition*. Nit, closed.

## 7. Two numbers left stale by the item 2 and 4 fixes
Severity: nit
Status: resolved

- `planning/mg8_control.md:120`: the full control still reads "160 CPU-h (115–290)". Line 57 now gives 90–290, from
  the 20–65 ms range.
- `planning/mg8_control.md:67`: still reads "about 245k passing events (163k Ws)". Line 116 now uses 240k passing
  (300k × 0.804), which gives 160k Ws. The quoted 0.0034 is unchanged (0.00084 × √(2 658 120 / 160k) = 0.00342).

> Claude: fixed: line 120 now 160 CPU-h (90–290); line 67 now 240k passing events and 160k Ws (error 0.0034 unchanged). Nit, closed.
