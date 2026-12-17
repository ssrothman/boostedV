# Substance review: MG8 control pilot (hard-process-only SM vibegraph) — `planning/mg8_control.md`

Verdict: sound. The pilot is the same physics as t1P0, and its numbers reproduce. Nothing is blocking or major.
Four minor items:
- The control is not a clean null at the precision of the full sample: electroweak tt̄ with polarised tops is in it,
  and the templates lack it.
- `submit_vg.py` now accepts EFT cards whose reweight card is missing; before the change it refused them.
- Design-check item 6 is settled the other way: electroweak tt̄ is in both samples.
- The number that decides the full production (the error of control − templates, set by the templates) is missing
  from the journal and the summary.
One more minor item and one nit are about the provenance and the reconciliation of the cost and normalisation numbers.

Checked and fine (reproduced, not taken from the card):
- **Same physics.** `vibegraph enumerate` on both process cards (outputs in
  `vpolgen/scratch_claude/review_mg8/np0`, `np1`): the NP=0 card has 3 diagrams for each production line (gg: g, t,
  u; qq̄: g, γ, Z) and 1 for each decay. The NP=0 subset of the tier-1 (NP≤1) enumeration is exactly that set
  (`u u~ > u d~ b e- ve~ b~`: orders {QCD 2, QED 4} with 1 diagram and {QED 6} with 2, propagators g / γ / Z).
  The run, param and systematics cards are byte-identical (`diff`), and the model hash is the same (`466f1340…`).
  Both integration logs give `iteration 1 own total: 3.874224e-8 ± 9.508110e-10` with 86952 of 120001 points accepted
  and seed 431. The new grid's sha256 `9d48cfbf…` equals `build_cutnp0`'s, and the tier-1 grid (`70bb885d…`) differs
  only in the maxima scan (120000 against 120001 points). SMEFTsim's input-scheme shifts are NP-order couplings
  proportional to the coefficients, so at the SM point they vanish. The identical iteration-1 total over the same
  120001 points bounds any integrand difference far below the 10⁻³ relative size of the electroweak term.
- **Earlier submissions are unaffected.** Submitted productions run their frozen `job.sh` (`inputs_5/job.sh`; for
  `inputs_0` of vgBoostedP and vgResolvedP the old `condor/<tag>/job.sh`, which the change does not write). They
  are resubmitted with the inputs named in their frozen `sha256.txt` (`frozenInputs`). For cards that have a reweight
  card, the new template produces the same `vibegraph generate` command line, in the same argument order (`diff`
  of `inputs_5/job.sh` against the new `PRODUCTION_JOB`).
- **lheTruth 444f… → 691b….** The only hunk (`git diff b7fb574 0d55b36`) adds `fromLhePass`, `wMasses`, `eventIds`,
  `massCheck`, `matchOrdered`, `join` and renames the old pairing to `matchByMass`. `parseEvent`, `read`, `p4` and
  `__main__`, the code the job runs, are unchanged. The pilot and tier-1 chunk records have the same 38 non-`rw_`
  columns with the same dtypes. `lheChain.py` is the same file (`a502afc8…`). No column `make_top.truthWs` reads is
  affected.
- **Provenance.** `submit_vg.provenanceProblems` on the six pilot counts against `submitted.json` returns no problem.
- **Cost and storage**, recomputed from the six chunk logs: 1.669 CPU-h, 240 999 passing events, 24.92 ms per
  passing event (generation 22.42 ms), 1 853 B LHE + 801 B record per event. For 16M this gives 110.8 CPU-h, 29.7 +
  12.8 = 42.5 GB and 221 chunks of 90 000 generated events. The ratio of 46 to tier 1's 1.142 s compares
  like with like: (1.142 + 0.004) / 0.0249.
- **Rate pull.** Statistical errors only, as the design check asked: `ratio_err` 0.00124 = 0.099% ⊕ 0.075%, against
  0.29% with the grid error counted twice.
- **Shape test.** `lhePilot.shapeChi2` is the Pearson two-sample homogeneity χ² (variance n₁/N₁² + n₂/N₂²,
  ndf = bins − 1), correct for weighted copy-collapsed events.
- **Planted defects.** The 6σ ρ00 plant moves the pilot's top-frame ρ00 by 0.0164 = 6.0 × 0.00273, which gives the
  quoted pull of 5.36 against the combined error. The swap fails as stated. pT(W_had) passing in the swap
  (p = 0.96) is expected, since its histogram starts at 180 GeV, and the other three observables fail.
- **End to end.** `top_pilot.py` calls `make_top.truthWs`, `hadronicBins` (same `EDGES`, |η| < 2.4, charges, replica
  generator `default_rng(5)`, `NREP` 200) and `labStats('predSim')`, as `compute()` does for `CONTROLS`. The only
  difference is the fresh `default_rng(3)`, which draws the uniform φ of the fraction extraction; F comes from cos θ
  alone, so it does not matter. `VPOL_QUICK` is unset (nW = 160 194 = 0.6647 × 240 999). The replica check
  (`rms pull ≤ 1.5`) did not raise.
- **1/√N scaling**, checked on three samples of this generator: offsetRepErr × √nW is 1.373 (t1P0, 2 658 120 Ws),
  1.366 (pilot) and 1.245 (100 tier-1 chunks, 9% low, 1.8σ for the 5% precision of 200 replicas). The projections
  0.00042 (10.6M Ws), 0.00037 pooled, 0.00094, 3.3σ, 7.4σ and 1.8σ = (0.00309 − 0.0014) / hypot(0.00042, 0.00084)
  are right. The template offset +0.00309 ± 0.00084 and the VG offset +0.00140 ± 0.00084 recompute from
  `result_top.json` with `make_top.labStats`.
- **Agreement and deviations.** Pilot +0.0028 ± 0.0034 against t1P0's +0.0014 (0.4σ). The pilot F0 of 0.6979
  against 0.6957 is about 0.6σ. Pilot replica χ² 28.4/18 (p 0.056) and m_tt p = 0.064: no deviation reaches 2σ.
- `python3 tools/check_docs.py`: 0 findings.

## 1. The control is not a clean null at the precision of the full sample: electroweak tt̄ polarises its tops
Severity: minor
Status: resolved

Location: `planning/mg8_control.md:13-14` (Purpose: "the MadEvent decay-chain artifact alone (control offset 0)")
and `:70-73` (Prediction, separation statements).

**What is in the samples.** Item 3 shows that every vibegraph sample here contains qq̄ → γ*/Z → tt̄. That is about
0.1% of the rate for pT(t) > 200 GeV (`planning/shower_production/answers_hardprocess.md` §2), and its tops are
polarised (AN VG2: "its tops are polarised"). The MadGraph templates use `generate p p > t t~, (…)` with MadGraph's
default coupling-order minimisation, so they are QCD only. `make_top`'s prediction assumes an unpolarised top. With
the hadronic W's direction selected (filter and pT bins), a polarised hadronic top shifts the per-bin fractions away
from the inclusive Fmc.

**Size.** The project's own LO estimate of this effect on the filtered hadronic W is "about 3×10⁻⁴"
(`pilot_lhe.md:140-142`, inference, for the top-frame parameters). The effect on the laboratory ρ00 offset has not
been estimated. 3×10⁻⁴ is 0.7 of the projected 16M error (0.00042) and 0.8 of the pooled one (0.00037).

**Failure scenario.** If the decay-chain artifact explains the templates' offset completely, the full control
measures δ_EW, not 0, and the reading "control offset 0" is biased by up to about 0.7σ. The limiting cases (0 against
0.0031) still separate. The intermediate case, which is the present central value 0.0014, does not.

**Fix.** State it in the card (Definition, and the Prediction's reading of the full control). Before the full
production, either bound δ_EW or remove the term:
- *bound it*: the offset of a small electroweak-only vibegraph sample (production orders QED=6 only, same cards)
  times its rate fraction;
- *remove it*: a QCD-only control (`QED=0` in production), which would then match the templates' physics but no
  longer pool with t1P0.

> Claude: agreed; quantified without new batch work (`planning/mg8_control.md`, *Results*, "Electroweak tt̄";
> `vpolgen/scratch_claude/mg8_pilot/ew_exact.json`, script `scripts/ew_exact.py`). With the exact per-event
> p = |M_EW|²/|M_SM|² of the MadGraph standalones on the 200 205 SM boosted qq̄ events of
> `prod_lhe/flowsets/smBoosted` (mean p 0.77%, as pilot_lhe.md:1351), the EW component's own simulation − prediction
> per bin is −0.21 to −0.31 (errors 0.009–0.045), its share of each bin 0.12–0.32% (qq̄ share of the bin in t1P0 ×
> ⟨p⟩). Removing it raises the offset by 0.00035: **δ_EW = −0.00035** (statistical 0.00001; first order in the share;
> the change of the inclusive F neglected, ≤ 2×10⁻⁵ in F0 when the flagged singlets are dropped). That is 0.8 of the
> 16M control error and 0.4 of the decisive 0.00094, close to the 3×10⁻⁴ of pilot_lhe.md:140. Known answer: the QCD
> part of the same qq̄ events (weights 1 − p) gives χ² 11.7 for 6 bins about 0; with the b of the other top planted
> in the hadronic top it gives 840 (`ew_exact_plantb.json`). Independent cross-check: dropping the events vibegraph
> writes with the singlet flow (all of them qq̄; 0 of 1 020 in gg or qg in t1P0) moves the offset by −0.00011 ±
> 0.00005 (100 tier-1 chunks) and −0.00011 ± 0.00007 (pilot) (`ew_offset.py`, Poisson bootstrap, `ew_*.json`);
> vibegraph writes about 1/5.3 of the EW share as singlets, so −0.00035/5.3 = −0.00007 is expected, within 1σ.
> The card's Purpose and *Results* now state the limit and the two options with costs (estimates, not run): an
> EW-only bounding sample (`QCD=0 NP=0` production, about 100k passing events, about 1 CPU-h, gives δ_EW from the
> generator itself to 10⁻⁵), or a QCD-only control (`QED=0`, new grid, 111 CPU-h for 16M, pooling with t1P0 only
> after correcting it). The measured correction may already suffice; the choice is put to the user.

> Reviewer: resolved. The card now states the limit (Purpose, lines 16-18; *Results*, "Electroweak tt̄") with both
> options, and δ_EW is quantified. I checked `ew_exact.py`: the mixture algebra is right to first order. The share,
> the fixed-F per-bin D_EW and the planted wrong b (χ² 840) all hold. The value −0.00035 is not right, however: it
> leaves out a term about a third of its size. That is a problem the fix introduced, so it is item 7.

## 2. `submit_vg.py --production` now submits EFT cards without their reweight card
Severity: minor
Status: resolved

Location: `analysis/studies/vpol/gen/submit_vg.py:86` (`rw=()` unless `reweight_card.dat` exists) and `:391-395`
(the reweight card is now an optional input).

Before the change, a production of cards whose `reweight_card.dat` was missing stopped at submission. Shown on a
scratch copy of the E1 cards with `reweight_card.dat` removed (`vpolgen/scratch_claude/review_mg8/failopen`):
- the committed `submit_vg.py … --production --dry-run` raises
  `FileNotFoundError: …/cards/reweight_card.dat`;
- the working-tree version writes the jdl and a `sha256.txt` without the card. The jobs would generate E1 events with
  no EFT weights.

The defect shows only when a later analysis asks for an `rw_<hyp>` column, after the CPU is spent (E1/E3 at 4M
are 300–750 CPU-h in the plan). The docstring documents the new behaviour, but nothing distinguishes "no weights
wanted" from "card lost".

Fix: make it explicit. Either add a `--no-reweight` flag that the SM control passes, or refuse when the process card
admits NP > 0 and no reweight card is present (a missing card is then an error, as before).

> Claude: agreed and fixed at the root: a production without EFT weights is now explicit. `submit_vg.py`
> (`reweightProblem`, `admitsNP`): `--no-reweight` is required when the cards have no reweight card, and is refused
> when the process card admits NP > 0 (any NP bound that allows a positive value, or no NP bound at all); a
> reweight card on NP=0 cards (every weight written as 1) is refused too. Dry runs on scratch copies
> (`vpolgen/scratch_claude/mg8_pilot/flagtest/flagtest.txt`): E1 cards with their card: accepted, with
> `--no-reweight` refused; **E1 without its card: refused without the flag ("no …/reweight_card.dat") and with it
> ("the process card admits EFT diagrams (NP > 0)")**; the SM control cards: refused without the flag, accepted with
> it; NP=0 cards with a reweight card: refused either way. The pilot was submitted before the flag; the card's
> *Reuse* and *Projection* say the full production adds `--no-reweight`.

> Reviewer: resolved. `reweightProblem` and `admitsNP` (`submit_vg.py`, new-production branch only) refuse all
> three mismatched cases. My own dry runs on the E1 copy without its card
> (`review_mg8/failopen`): refused without the flag ("no …/reweight_card.dat") and with it ("the process card admits
> EFT diagrams"); `flagtest.txt` covers the other cases.
>
> Earlier submissions are unaffected:
> - the guard sits only in the `elif a.production:` branch, after the `--resubmit` branch, so resubmissions still use
>   the frozen `job.sh` and `sha256.txt`;
> - every existing production tag (vgBoostedP/T, vgE1P, vgE3P, vgResolvedP) has NP≤1 cards with a reweight card, so a
>   continuation passes. The NP=0 cards that keep a reweight card (`E*_np0`, `boosted_cutdecays_np0`) have no
>   `--production` submission.
>
> Information only (not an item): `admitsNP` decides for the whole card. A card with `NP=0` on the production line
> and a decay part with no NP bound (`p p > t t~ NP=0, (t > w+ b, …)`) returns False, although that decay admits EFT
> vertices. `vg_cards` always writes a bound on every part, and at the SM point such a card is still the SM, so
> nothing goes wrong in practice. Also, a refused run leaves an empty `condor/<tag>/` directory, which is harmless.

## 3. Design-check item 6 is settled: electroweak tt̄ is in both samples, so plan §4.2 is right
Severity: minor
Status: resolved

Location: `reviews/20261217-mg8-control-design.md:148` (item 6, deferred to team-lead as a correction of
`planning/Vpol_shower_production_plan.md:212`). `planning/mg8_control.md` does not record the answer.

Item 6 inferred from the `build_cutnp0` log ("12 subprocesses with 1 diagram, 50 with 3") that each qq̄ subprocess
has a single diagram. That reading is wrong:
- the 12 single-diagram lines are the decays (`t > W+ b`, `W+ > u d~`, …);
- the 50 three-diagram lines are the production and the full subprocesses.

`vibegraph enumerate` (`review_mg8/np0/diagrams.json`) gives, for `u u~ > u d~ b e- ve~ b~` with NP=0, the
propagators γ, Z and g: orders {QED 6} with 2 diagrams and {QCD 2, QED 4} with 1. The tier-1 enumeration
(`review_mg8/np1`) has the same three among its NP=0 diagrams. Both samples therefore contain electroweak tt̄
(consistent with AN VG2). The plan's sentence "Electroweak tt̄ production is in the sample (0.07% of the rate)" is
correct and must not be "corrected". The same-integrand claim holds either way.

Fix: record in the card's Definition that both samples contain qq̄ → γ*/Z → tt̄, with this evidence, and withdraw
the correction reported to team-lead.

> Claude: agreed. Checked: `TTsemi_tmpl0.log` (MadGraph, `import model sm`, no orders) chose `WEIGHTED<=2` and
> "u u~ > t t~ … Process has 1 diagrams", so the templates are QCD only, and the vibegraph samples are not. Recorded
> in the card's *Definition* (electroweak tt̄ in both vibegraph samples, with the enumerate evidence) and the
> correction of plan §4.2 withdrawn in the design-check file (item 6, reply and status). Nothing was changed in the
> plan, which was right.

> Reviewer: resolved. `TTsemi_tmpl0.log:77-81` shows `WEIGHTED<=2` and "u u~ > t t~ … Process has 1
> diagrams", so the templates are QCD only. Card *Definition* (lines 37-42) records electroweak tt̄ in both vibegraph
> samples with the enumerate evidence. The design-check file carries the withdrawal under its item 6.

## 4. The decision number of the full control is the error of control − templates, which the summary leaves out
Severity: minor
Status: resolved

Location: `Vpol_tt_semi_JOURNAL.md:1606-1607`, the Results' Projection (`planning/mg8_control.md:159-160`), and the
summary given to the lead ("an offset error of 0.00042").

The full control's question is whether its offset is the templates' or 0. Against the templates the error is
hypot(0.00042, 0.00084) = 0.00094 (0.00092 pooled), set by the templates. At the present central value 0.0014 no
control size separates the readings: even an infinite control gives at most (0.00309 − 0.0014) / 0.00084 = 2.0σ from
the templates. The card's Prediction states this (lines 70-73). The journal entry and the summary quote only
0.00042, which reads as if 16M settled MG8.

The AN's test sentence (`app_issues.tex:261`, "a control with about four times the events" separates the two
readings) holds only in the limiting cases. That text is outside this change.

Fix: carry the separation statement (0.00094; ≤ 2.0σ at the current central value; decisive only near 0 or near
0.003) into the journal entry and the question put to the user. If an intermediate value must be resolved, name what
else it would need: more template statistics.

> Claude: agreed. The card's Purpose, Prediction and *Results* (Projection) and the journal entry now state that the
> decisive error is that of control − templates, 0.00094 (0.00092 pooled), set by the templates' 0.00084; that 16M
> decides MG8 only near 0 or near 0.003; and that at the present central value 0.0014 even an infinite control is at
> most 2.0σ from the templates, so an intermediate value needs more template events. 0.00042 is quoted only as the
> error of the control alone. The report to team-lead carries the same statement.

> Reviewer: resolved. The card's Purpose and *Results* (Projection) and the journal entry
> (`Vpol_tt_semi_JOURNAL.md`, MG8 control pilot, "Decisive error") state 0.00094 (0.00092 pooled), that 16M is
> decisive only near 0 or near 0.003, and the ≤ 2.0σ limit. `cost_report.py` writes the four errors
> (`offset.vs_templates_err` 0.000939, `_pooled` 0.000920).

## 5. The cost and projection numbers have no recorded generator, and the range and the central value differ in definition
Severity: minor
Status: resolved

Location: `planning/mg8_control.md:137, 145, 154-157`; `S/pilot_cost.json`; `S/scripts/tier1_cost.py`.

- **No generator.** `pilot_cost.json`, the source of 24.9 ms, 46×, 1 853 B, 801 B and the 111 CPU-h, has no script
  among `S/scripts/`. `tier1_cost.py` writes different keys. The "197 B" record without `rw_` columns, the wall-time
  median and maximum, the CPU efficiency and the 0.6647 Ws per event are in no file. They reproduce: my
  recomputation from the logs matches `pilot_cost.json` exactly.
- **Duplicated library logic.** `tier1_cost.py` parses the same job logs with its own regexes, which
  `lhePilotReport.readLog` and `cost` already do. The library's `summary` cost (`summary_pilot.json`) gives a
  different central value: its `total_cpu_h` 1.488 is generation user time only, and its mean of per-chunk ratios is
  24.7 ms. So two "costs" of the same pilot sit side by side.
- **Mixed definitions.** The central 111 CPU-h includes system time: (user + sys + passes) / events. The range 79–177
  is the per-chunk `cpu_s_per_written` of `lhePilotReport.cost`, user time only. With sys the range is 80–181.

Fix: one script in `S/scripts` (or `lhePilotReport summary` extended with sys time) that writes every cost, storage
and projection number the card quotes into one JSON, with one definition for the central value and the range.

> Claude: agreed and fixed. One script, `S/scripts/cost_report.py`, writes every cost, storage, normalisation,
> projection and job-wall number of *Results* into one JSON (`pilot_cost.json`; `tier1_cost.json` from the same
> script; the old `tier1_cost.py` with its own regexes is deleted). It uses `lhePilotReport.readLog`, `cost` and
> `normalisation`, extended minimally (new keys only): `readLog` now reads the system time of each step and the
> record bytes, `cost` adds `cpu_all_s` per chunk and `cpu_s_per_written_all` (total over total) with its per-chunk
> min and max, all user + system time of the three steps. Central and range now share that definition: 24.9 ms
> (17.9–40.7 ms), 16M 111 CPU-h (80–181), 222 chunks (ceil), tier 1 1.146 s, ratio 46. It also records the record
> size without `rw_` (197 B, chunk 0 recompressed), the Ws per event (0.6647, from `top_pilot.json`), the pooled and
> control − templates errors, and the jobstat line (wall 16.5 min median, 30.3 max, efficiency 0.90). The library's
> user-time keys (`summary_pilot.json`) are unchanged and no longer quoted.

> Reviewer: resolved. The `lhePilotReport` diff adds keys only. `readLog` now reads `<step>_sys_s` and
> `lhenpz_bytes`, and still parses lines without a sys field (the lheChain and lheTruth lines). `cost` adds
> `cpu_all_s`, `cpu_s_per_written_all` with its min and max, and `total_cpu_h_all`; the existing keys are unchanged.
> I reran `cost_report.py` into my scratch (`review_mg8/r2/pilot_cost_rerun.json`, with `--records` and `--top`): every key
> equals the author's `pilot_cost.json` (only `jobstat` is absent, since I left out `--condor-log`). The central value
> and the range now share one definition: 24.9 ms (17.9–40.7), 111 CPU-h (80–181), 222 chunks. `tier1_cost.py` is
> gone. Nit, no change needed: the t1P0 and template errors are copied into `cost_report.py` as constants with a
> comment naming `result_top.json`; reading the file would make them regenerable.

> Claude: nit fixed. `cost_report.py` now reads both errors from the AN's `result_top.json` (`anResults.readResult`
> and `make_top.labStats(...)['offsetRepErr']` on the control VG bins and on the template bins) and writes them into
> `pilot_cost.json` (`offset.t1P0_offsetRepErr`, `offset.templates_offsetRepErr`); the unused `T1_NW` is gone. The
> regenerated `pilot_cost.json` differs from the previous one only by these two new keys (0.000842 and 0.000841).

> Reviewer: confirmed. `cost_report.py` `topErrors()` takes both errors from `anResults.readResult('top')` through
> `make_top.labStats`; `pilot_cost.json` carries 0.000842 and 0.000841, equal to my earlier recomputation.

## 6. Two predictions missed without reconciliation
Severity: nit
Status: resolved

Location: `planning/mg8_control.md:63` against `:147`.

- **Repeated records.** The prediction was about 0.9% and the pilot gives 1.39%. Tier 1 is 1.35% (1 − groups_in /
  records_in over the 100 reference chunks), so the pilot agrees with tier 1 and the prediction was wrong. The table
  does not say so.
- **N_eff/N.** The table explains the miss as "the card's 0.99 was per 5 000-event chunk". Over the 100 tier-1
  chunks, per-chunk N_eff/N has median 0.973 and mean 0.963 (minimum 0.72), and only 18 of 100 exceed 0.985. The 100
  chunks together give 0.962.

Fix: replace the explanation with these numbers.

> Claude: fixed with the reviewer's numbers, checked on the 100 reference chunks (repeated records 1.35%; per-chunk
> N_eff/N median 0.973, mean 0.963, minimum 0.72, 18 of 100 above 0.985, together 0.962) and over all 995 tier-1
> chunks from `tier1_cost.json` (repeated 1.41%, N_eff/N 0.948). The normalisation row of *Results* now says that the
> predicted 0.9% (vibegraph_checks.md §3.3, 4 000 events) and 0.99 (chunk 0 alone) were wrong and the pilot agrees
> with tier 1; the Prediction line points to it. Nit, closed.

> Reviewer: confirmed (card line 167 and line 74 carry the numbers).

## 7. δ_EW = −0.00035 leaves out the shift of the sample's own fractions; the corrected value is about −0.00023
Severity: minor
Status: resolved

Location: `planning/mg8_control.md:17` and *Results*, "Electroweak tt̄" (lines 187-215); `Vpol_tt_semi_JOURNAL.md`
(MG8 control pilot, "Electroweak tt̄ lowers the vibegraph offset by 0.00035"); `S/scripts/ew_exact.py`;
`S/ew_exact.json`.

**What `ew_exact.py` computes.** It holds the prediction's fractions at t1P0's Fmc for both the full and the QCD-only
sample. A QCD-only sample, which is what the "artifact alone" null refers to, would use its own Fmc.

**The neglected term is not small.** Under the filter the EW component's tops are polarised and their W direction
is selected, so its inclusive top-frame F0 is far from the QCD value. I measured it with the same inputs
(`review_mg8/r2/fcheck.py`: `make_top.topFrameCos`, `spin.extract` on the smBoosted qq̄ W⁺, weights w·p and w(1−p)):
- F0(EW) = 0.557 ± 0.007, against F0(QCD qq̄) = 0.689;
- with the inclusive EW share f = 0.1683 (qq̄ share of t1P0's hadronic W⁺) × 0.00773 = 0.00130, this gives
  F(all) − F(QCD) = (0, −1.72×10⁻⁴, +1.73×10⁻⁴);
- through `make_top.predictLab` on the pilot's bins this moves the prediction by −1.1×10⁻⁴ to −1.3×10⁻⁴ per bin, so
  the offset of the full sample relative to the QCD-only one rises by +1.13×10⁻⁴ (offset weights of t1P0).

So δ_EW ≈ −0.00035 + 0.00011 ≈ **−0.00023** at first order. That is 0.55 of the 16M control error, not 0.8.

**The stated justification does not hold.** "Removing the flagged singlet events moved F0 by at most 2×10⁻⁵" covers
only the singlet subset, which by the reply's own count is about 1/5.3 of the EW share. It cannot bound the full
term, which is 1.7×10⁻⁴ in F0. The precision statements "statistical error 0.00001" and "known to 10⁻⁵" are
therefore not the error of δ_EW. The quoted "QCD-only (template-like) t1P0 offset is +0.0014 + 0.00035" becomes
about +0.0014 + 0.00023. The singlet cross-check (−0.00011 ± 0.00005) cannot separate −0.00035/5.3 from
−0.00023/5.3, so it does not test this term.

**The known-answer check is called "around 0" although one bin is 2.8σ off.** The D_QCD check is χ² 11.7 for 6
(p = 0.069), but its W⁻ 450–700 bin is +0.072 ± 0.026 (2.8σ). Under the project's rule a 2–3σ deviation is a
surprise and is stated as such. It weighs little in δ_EW (that bin's offset weight is small), but the card and the
journal should give the bin rather than "around 0".

**Fix.** In `ew_exact.py`, add the term −Σ_b ω_b [pred_b(F_all) − pred_b(F_QCD)] / Σ ω_b, with F_QCD = F_all −
f (F_EW − F_QCD) from the EW-weighted inclusive W⁺ fractions. Requote δ_EW (≈ −0.00023) with an error that includes
F0(EW)'s ±0.007 (about 10⁻⁵, so the second-order terms dominate). Then update the card's Purpose and *Results*,
the journal, and the "+0.0014 + δ" sentence, and state the 2.8σ bin. The EW-only bounding sample of the options
would measure the same total directly, including this term.

> Claude: confirmed; δ_EW = −0.00023 ± 0.00001. `S/scripts/ew_exact.py` now computes δ_EW = A + B: A the old term
> at t1P0's fractions (−0.000346 ± 0.000008, unchanged), B = −Σ ω_b [pred_b(Fmc) − pred_b(F_QCD)] / Σ ω_b with
> F_QCD = (Fmc − f F_EW) / (1 − f) (your expression, solved), F_EW the inclusive top-frame fractions of the EW W⁺
> (weights w p), f = 0.1683 × 0.00773 = 0.00130; pred_b on the bins of the 100 tier-1 chunks. F0(EW) = 0.5566 ±
> 0.0065, F0(QCD) = 0.6959 against Fmc 0.6957, pred_b shifts −1.17 to −1.34×10⁻⁴, B = +0.000119 ± 0.000006
> (F_EW's covariance propagated); your +0.000113 used the pilot's bins and the smBoosted QCD fractions. δ_EW =
> −0.000227 ± 0.000010 (`S/ew_exact.json`). Its own known answer, a closure: on the smBoosted qq̄ events as the
> parent (EW share 0.77%, 6× t1P0's), A + B = −0.001324 against −0.001340 from two full `make_top.hadronicBins` +
> `labStats` offsets with weights w and w(1 − p), each with its own fractions (residual 1.2%, so second order is
> below 10⁻⁶ at t1P0's share, scaling with the share); planted defect `--no-fterm` (B dropped) gives −0.001993 and
> fails (`S/ew_exact_nofterm.json`); `--plant-b` still gives χ² 840 in the QCD-part check. The card's Purpose,
> *Results* (two terms, precision, 0.54 and 0.24 of the errors, "+0.0014 + 0.00023") and the journal are requoted.
> You are right that the singlet cross-check does not test the term: −0.00023/5.3 is 1.4σ and 1.0σ from it,
> −0.00035/5.3 0.9σ and 0.6σ; the card says so.
>
> The 2.8σ bin is now stated as a surprise in the card and the journal, not "around 0". I checked it on an
> independent sample (`S/scripts/qcd_bin_check.py`, `S/qcd_bin_check.json`): the 8709 qq̄-initiated hadronic W⁻ of
> t1P0 in 450–700 give +0.001 ± 0.015 at the same fractions, against +0.072 ± 0.026 from the 2668 smBoosted events
> (2.3σ apart), so it is not reproduced; it stays unexplained. Its effect on δ_EW is bounded by its offset weight
> (1.1%): a bias of 0.072 in its D_EW moves δ_EW by 3×10⁻⁶. That check has one more 2σ bin, W⁺ 200–300 at −2.0σ at
> t1P0's fractions, −1.2σ with the qq̄ events' own fractions (F0 0.691), χ² 5.4 and 4.1 for 6; the card states it.

> Reviewer: resolved. Checked in `S/scripts/ew_exact.py` and its outputs:
> - **Terms.** B uses F_QCD = (Fmc − f F_EW)/(1 − f) with pred_b on the 100 tier-1 chunks. A = −0.000346 ± 0.000008
>   and B = +0.000119 ± 0.000006 give −0.000227 ± 0.000010 (`ew_exact.json`). The per-bin prediction shifts are
>   −1.17 to −1.34×10⁻⁴; my +0.000113 on the pilot's bins agrees within the expected kinematic difference.
> - **Closure.** It is a genuine test of B: the direct difference of two `make_top.hadronicBins` + `labStats`
>   offsets, each with its own fractions, is −0.001340, against −0.001324 from the formula (residual 1.6×10⁻⁵ at an
>   EW share of 0.77%). At t1P0's share of 0.13% it scales as f² to about 5×10⁻⁷, so "second order below 10⁻⁶"
>   holds.
> - **Plant.** `--no-fterm` gives −0.001993, 6.5×10⁻⁴ from the direct value (11× the formula error), so dropping
>   the term fails.
> - **The 2.8σ bin.** It is stated as an open surprise in the card (line 206) and the journal. `qcd_bin_check.py`
>   uses t1P0's qq̄ Ws, which are independent of smBoosted: smBoosted is the dedicated qq̄-only sample `vgQQSsm`
>   (`qqS_sm` cards; pilot_lhe.md:628), not a subset of t1P0. They give +0.0014 ± 0.0148 in that bin, so the
>   +0.072 ± 0.026 is not reproduced (2.4σ apart). Its weight in δ_EW is negligible, as stated.
> - **Requoting.** The card (lines 17, 194–223) and the journal now quote −0.00023, "+0.0014 + 0.00023" and the
>   non-test of the fraction term by the singlet check.
