# MG8 control: a hard-process-only SM vibegraph sample (pilot)

User decision 2026-12-17 (item 7): pilot for the larger control of issue MG8
(`notes/Vpol_tt_semi_AN/sections/app_issues.tex`, MG8; idea in `app_ideas.tex`, "A larger control of the laboratory
state predicted from the top frame"). The full sample is the user's decision after the pilot; this file covers the pilot
and the projection.
Scratch: `S = /uscms_data/d3/srothman/vpolgen/scratch_claude/mg8_pilot`.

## Purpose
`make_top.py` predicts the laboratory ρ00, Re D and Δ of the hadronic W from the sample's own top-frame fractions. The
error-weighted ρ00 offset (simulation − prediction, Poisson-bootstrap error) is +0.00309 ± 0.00084 for the template
samples and +0.00140 ± 0.00084 for the boosted tier-1 vibegraph sample t1P0 (2 658 120 hadronic Ws in the six bins,
from 3 998 419 passing events; `vpolresults/result_top.json`, `labStats`). A control with four times the events
halves the vibegraph error, to separate two readings: the MadEvent decay-chain artifact alone (control offset 0), or a
miss of the prediction common to all generators (control offset near the templates'). Two limits (substance review,
`reviews/20261217-mg8-control-results.md`): the error of control − templates is set by the templates (0.00084), and
the vibegraph samples contain electroweak tt̄, which the templates lack and which lowers the offset by 0.00023
± 0.00001 (*Results*, electroweak tt̄).

## Method card

### Definition
- **Generator**: vibegraph 0.4.0, the production binary `vpolgen/tools/bin/vibegraph`
  (sha256 `323decd8…`, the one of every tier-1 chunk, `prod_lhe/cards/boosted/condor/vgBoostedP/submitted.json`).
- **Cards**: those of the tier-1 boosted sample (`vg_cards.py --production boosted`: SMEFTsim_topU3l_MwScheme `-top`
  restriction at the SM point, e and μ only, m_t 172.5, m_W 80.399, Γ_t 1.32, NNPDF3.1 NNLO 325300, `use_syst = T`,
  `cut_decays = F`, `maxjetflavor = 4`, `htjmin = 180`), with two changes:
  1. **SM diagrams only** (`NP=0` in place of `NP<=1` in the process card). At the SM point the EFT diagrams have zero
     couplings, so the integrand is the same function. Measured in `planning/shower_production/vibegraph_checks.md`
     §3.2–3.3: on the inclusive grid the two models integrate to the same σ to every printed digit, and the same seed
     writes the same 100 events to 2×10⁻¹¹; on the `htjmin` grid the SM-diagram integration gives 14.591 ± 0.028 pb,
     the production grid 14.591217 ± 0.027622 pb. The EFT integrand costs 25–33× more per trial.
  2. **No reweight card** (no `<rwgt>` EFT weights). With `NP=0` a reweight card would write every hypothesis as 1
     (the trap of vibegraph_checks.md §3.2), so the card is not written at all.
  - The 211 PDF and scale weights (`--systematics`, `systematics.txt`) are kept, so the run equals tier 1 but for the
    two changes; they cost about 3 ms and 1.4 kB per event (decision below).
  - **Electroweak tt̄ is in both samples** (design-check item 6 settled; the correction of plan §4.2 reported then is
    withdrawn: the plan's "Electroweak tt̄ production is in the sample" is right). `vibegraph enumerate` on both
    process cards (`vpolgen/scratch_claude/review_mg8/np0`, `np1`): with `NP=0` each qq̄ production line has the g, γ
    and Z diagrams ({QCD 2, QED 4} 1 diagram, {QED 6} 2), and the tier-1 enumeration has the same three among its
    NP=0 diagrams. The MadGraph template samples (`import model sm`, no orders: MadGraph's minimal `WEIGHTED<=2`,
    `TTsemi_tmpl0.log`: "u u~ > t t~ … Process has 1 diagrams") are QCD only.
- **Grid**: a new integration of these cards (`submit_vg.py --integrate`, 4 cores, `--target 0.002`, as the tier-1
  grid). The run card fixes the integration seed (`iseed = 431`, as tier 1) and the integrand is the same, so the new
  grid reproduces the tier-1 grid nearly exactly (the earlier SM-diagram grid `vg_checks/grids/build_cutnp0` has the
  tier-1 iteration-1 total 3.874224e-8 to every digit). Only the generation seeds make the samples independent.
- **Filter and records**: `submit_vg.py --production --ptmin 180` (lheChain: pT(W_had) > 180 GeV, W-first check,
  copy-group collapse, event ids; lheTruth record per chunk), unchanged.
- **Seeds**: seed0 = 610000, chunk C has seed 610000 + C. Not in any range used so far (tier 1 110000–110994, resolved
  210000–210160, E1 310000–310081, E3 510000–510082). A seed shared with tier 1 on this nearly identical grid would
  reproduce the tier-1 events of that seed, nearly exactly.
- **Tag**: `vgSMctl`; the pilot is chunks 0–5, which a full production would continue (chunk0 = 6, same grid and
  inputs), so the pilot events count toward the full sample.
- **Records needed**: the lheTruth `<tag>_<C>_lhe.npz` (W, top and fermion four-vectors, W ids, weight): exactly the
  columns `make_top.truthWs` reads from t1P0 (`t1P0_lhe.npz` is the concatenation of the same per-chunk records).
- **Compared quantity**: `make_top.labStats(…)['offsetRep']` and `['offsetRepErr']` of the control, run through
  `make_top.hadronicBins` exactly as for CONTROLS['VG'].

### Prediction
- **Cost** (worker E5-2670 v3): `htjmin`, SM diagrams, 211 weights: 26 ms per generated event (vibegraph_checks.md
  §3.4), i.e. 32 ms per passing event at tier 1's 0.804 passing events per generated record (3 998 419 / 4 975 000),
  plus 4 ms for lheChain and lheTruth (tier-1 logs) = **36 ms per passing event**, with a range of 20–65 ms (node spread
  up to 1.8× either way, §3.4). Tier 1 measured **1.14 s per passing event** (generation 1 268 CPU-h for 3 998 419
  passing events, user time; from the 995 chunk logs. `S/tier1_cost.json`, regenerated by `cost_report.py` with system
  time and the two passes: 1.146 s, chunks 0.69–5.48 s), so the control
  is about 30× cheaper per event. The EFT weights alone are not what makes tier 1 expensive (0.17–0.25 s of the 1.14 s);
  the EFT integrand is, which the SM diagrams remove.
- **Per 1M passing events**: 10 CPU-h (6–18). **16M**: 160 CPU-h (90–290).
- **Storage per passing event**: LHE gz 1.84 kB (211 weights, vibegraph_checks.md §3.4 table; tier 1 with 297
  weights 2.34 kB measured) + record about 0.75 kB (tier 1 1.01 kB with 297 `rw_` columns; scaled to 211, an
  inference) = 2.6 kB: **2.6 GB per 1M, 42 GB for 16M** (9 GB without the systematics weights).
- **Generation efficiency**: unweighting 0.33% per trial as tier 1 (equal integrands); pass fraction
  `records_out/records_in` 0.8128 as tier 1 (11.860 / 14.591 pb), 0.804 passing events per generated record;
  N_eff/N 0.99; repeated records about 0.9% (both wrong: see *Results*, normalisation).
- **Peak memory**: 0.75 GB for 5 000 events (tier 1); the dependence on the chunk size is measured locally first.
- **Physics**: σ after the filter equal to tier 1's 11.860 pb; the top-frame F0 equal to t1P0's 0.6957; the pilot's
  laboratory offset consistent with t1P0's +0.0014 within the pilot's error, about
  0.00084 × √(2 658 120 / N_pilot Ws) ≈ 0.0034 for about 240k passing events (160k Ws in the bins).
- **Projected error of the full control**: the offset error scales as 1/√N (Poisson bootstrap, N_eff/N = 0.99):
  0.00084 × √(3 998 419 / 16M) = **0.00042** alone; **0.00038** pooled with t1P0 (independent seeds, 20M). The
  difference control − templates then has error √(0.00042² + 0.00084²) = 0.00094, limited by the templates. A
  control at 0 would be 3.3σ from the templates' 0.0031; a control at 0.0031 would be 7.4σ from 0; a control at the
  present central value 0.0014 would be 3.3σ from 0 and 1.8σ from the templates, so neither reading would be
  excluded by the control alone. Even an infinite control at 0.0014 is at most (0.00309 − 0.0014) / 0.00084 = 2.0σ
  from the templates: an intermediate value needs more template events, not more control events.

### Validation
1. **Cards**: `diff` of the new cards against `prod_lhe/cards/boosted`: only `NP<=1` → `NP=0` in the process card and
   the missing reweight card. Planted: a card generated with `htjmin` 200 shows in the diff.
2. **Grid**: the same integrand on the same points: the iteration-1 total equals tier 1's 3.874224e-8 ± 9.508110e-10
   to every printed digit, and the final σ equals 14.591217 pb to about 10⁻⁴; predicted efficiency 0.33%. A grid of
   other cards (planted: the `htjmin` 200 card of check 1, integrated on the login node) differs at iteration 1.
3. **Local known-answer run** (login node, 2 000 and 10 000 events, the job's own commands): no `<rwgt>` EFT
   weights, 211 systematics weights, pass fraction `records_out/records_in` within 3 binomial errors of 0.8128
   (±0.026 at 2 000, ±0.012 at 10 000), σ after the filter 11.86 pb within its statistical error, time per event
   against 7 ms per generated event on the login node (§3.4), peak memory.
4. **Pilot against tier 1** (`lhePilotReport.py compare`, SM mode, pilot against tier-1 chunks): σ after the filter
   (rate pull with statistical errors only: the two grids are one integration, so `--sigma-int` is given with error 0 on
   both sides), the shapes of pT(W_had), pT(t_had), m_tt and cos θ* (χ² p-values), ρ00 of each W in the top frame,
   colour flow, top line shape. Pass: |pull| < 3 for the rate and ρ00, p > 0.001 for each shape. Seen to fail with
   planted defects on the pilot records:
   - (a) the filter shifted to pT(W_had) > 190 GeV (records and counts of the pilot recut): must fail the rate and the
     pT(W_had) shape;
   - (b) the pilot's weights multiplied by 1 + ε P₂(cos θ_f), θ_f the decay angle of the hadronic W's fermion in the
     top frame (the angle of `lhePilot.rhoFunctions`), with ε chosen to shift its top-frame ρ00 by about 6σ of the
     pilot: must fail the ρ00 comparison;
   - (c) a swapped sample (the comparison against the tier-1 resolved sample's chunks, no `htjmin`, no filter): must
     fail the rate and pT shapes.
5. **End to end**: the pilot merged into `S/records/vgSMctlPilot_lhe.npz` and run through `make_top.truthWs`,
   `hadronicBins` and `labStats` (a thin scratch wrapper that sets CONTROLS to the pilot; nothing in the AN changes):
   F0, χ², offset and offset error, against the prediction above. The replica check of `labStats` (rms pull of the
   replica means ≤ 1.5) runs on it.

### Reuse
- `analysis/studies/vpol/gen/vg_cards.py`: one new variant `boostedSM = ('boosted', {'np0': True, 'noreweight': True})`
  and the `noreweight` switch (no reweight card written).
- `analysis/studies/vpol/gen/submit_vg.py`: the production job passes `--reweight-card … --reweight-exact` only when
  the cards have a reweight card (as it already does for `systematics.txt`); the input list likewise. A production
  without EFT weights needs `--no-reweight`, which is refused on cards whose process admits NP > 0; a missing card
  without the flag, and a reweight card on NP=0 cards, are refused too (`reweightProblem`, substance review item 2).
  Earlier submissions are unaffected (their job scripts and inputs are frozen in `inputs_<chunk0>/`). The pilot was
  submitted before the flag existed; the full production adds `--no-reweight`.
- `analysis/studies/vpol/lhePilotReport.py compare`: `--hyp` optional (without it the nominal is compared
  unreweighted, width factor 1), and pT(W_had) added to the shape observables.
- `analysis/studies/vpol/lhePilotReport.py` `readLog` and `cost`: system time and the record bytes added (new keys
  only), used by `S/scripts/cost_report.py`, which writes every cost, storage and projection number of *Results*.
- `notes/Vpol_tt_semi_AN/scripts/make_top.py`: `truthWs`, `hadronicBins`, `labStats`, `predictLab`, called from scratch
  wrappers `S/scripts/top_pilot.py`, `ew_offset.py`, `ew_exact.py`; the planted records from `S/scripts/plant.py`.

### Cost
- Grid: one 4-core integration job, minutes (the SM-diagram `htjmin` integration took 95 s on the login node).
- Local: 12 000 events, a few minutes on the login node.
- Pilot: 6 jobs × 50 000 generated events (about 240k passing) = 300k × 26 ms + 240k × 4 ms ≈ 2.4 CPU-h predicted
  (at most 4.5 with the node spread), outputs on NFS scratch (`S/lhe`, about 0.7 GB).
- Comparison: 100 tier-1 chunk records (about 400k events, 0.4 GB) copied with xrdcp to `S/ref`; minutes locally.
- Full control (not launched): predicted 16M passing in about 221 chunks of 90 000 generated events (the event ids
  allow at most 100 000 per chunk; about 40 min each), 160 CPU-h (90–290) and 42 GB on the group EOS area under a new
  directory (measured: *Results*).

## Decisions made
- SM-diagram route instead of the tier-1 grid without weights: the same integrand at the SM point (measured), at
  about 1/30 of the cost; the EFT grid without weights would still cost 0.7–1.0 s per passing event (3 000+ CPU-h for
  16M). Reversible: the validation compares the samples.
- Keep the 211 systematics weights in the pilot: equal run to tier 1 but for the diagrams, about 10% of the CPU.
  Neither they nor the LHE files have a named use for MG8 (only the lheTruth record is read); a later shower of the
  control would need the LHE. Whether the full production keeps the LHE (29 GB of the 42 GB) and the weights is put
  to the user with the pilot's measured sizes (design check item 3).
- Pilot outputs on NFS scratch (0.7 GB), not EOS.

## Results (pilot, 2026-12-17)
Files in `S`: cards `cards/boostedSM`, grid `cards/boostedSM/grid/grid.bin.zst` (sha256 `9d48cfbf…`), job logs and
counts `cards/boostedSM/condor/vgSMctl/` (condor cluster 5248187 on lpcschedd4; integration 86859387 on lpcschedd6),
records and LHE `lhe/vgSMctl_{0..5}_lhe.npz`, `.lhe.gz`; numbers `pilot_cost.json` and `tier1_cost.json`
(`scripts/cost_report.py`: cost, storage, normalisation, projection, job wall times), `summary_pilot.json`,
`compare_{pilot,ptmin190,rho6,swapResolved}.json` (`scripts/show_compare.py`), `top_pilot.json`, `top_t1ref100.json`
(`scripts/top_pilot.py`), `ew_exact.json`, `ew_exact_{nofterm,plantb}.json`, `ew_{vgSMctlPilot,t1ref100}.json`,
`qcd_bin_check.json` (`scripts/ew_exact.py`, `ew_offset.py`, `qcd_bin_check.py`); scripts also `fetch_ref.sh`,
`plant.py`.

| check | expected | result |
|---|---|---|
| 1 cards | only `NP=0` and no reweight card | `diff` with tier 1: the two process lines only; run, param, systematics cards identical; model files differ only by the Python-3 conversion, same model hash `466f1340…` in the log. Planted `htjmin` 200 shows in the diff |
| 2 grid | iteration 1 = 3.874224e-8 ± 9.508110e-10; σ to 10⁻⁴ | identical (86952 of 120001 accepted); final 3.747295e-8 against tier 1's 3.747301e-8 (2×10⁻⁶), σ 14.591 ± 0.028 pb; 9.6 µs per evaluation against 305 µs. Byte-identical to `vg_checks/grids/build_cutnp0`. Planted `htjmin` 200: iteration 1 2.524081e-8, σ 9.599 pb |
| 3 local, 2 000 / 10 000 events | pass fraction 0.8128 ± 0.026 / ± 0.012; 7 ms per event; no EFT weights | 0.8135 / 0.8135; σ after filter 11.870 pb; 7.3 / 7.7 ms per generated event; 163 MB at both sizes; 211 `rw_` columns (1001–1211), no `ctW` weight in the LHE |
| pilot jobs | 6 × 50 000 | 6 of 6 exit 0; wall 16.5 min median, 30.3 max; CPU efficiency 0.90; peak 496 MB (lheTruth) of 1 500 requested; disk 0.56 GB |
| cost per passing event (user + system, all three steps) | 36 ms (20–65) | **24.9 ms** (chunks 17.9–40.7 ms; generation 22.4 ms, i.e. 18.0 ms per generated event); tier 1 1.146 s by the same definition, so 46× cheaper |
| storage per passing event | 2.6 kB | LHE gz 1 853 B + record 801 B = **2.65 kB**; the record without `rw_` columns 197 B (chunk 0 recompressed) |
| normalisation | σ 11.860 pb, pass 0.8128, repeated records 0.9%, N_eff/N 0.99 | σ 11.856 ± 0.012 pb; pass 0.8126; repeated records 1.39%, as tier 1 (1.35% over the 100 reference chunks, 1.41% over all 995): the 0.9% predicted (vibegraph_checks.md §3.3, 4 000 events) was wrong. N_eff/N 0.950, as tier 1 (0.948 over all 995 chunks; over the 100 reference chunks per-chunk median 0.973, mean 0.963, minimum 0.72, 18 of 100 above 0.985, together 0.962): the predicted 0.99 was chunk 0's 0.9897 alone, not representative. Largest copy group 51 |
| 4 pilot vs 100 tier-1 chunks (402k events) | pass | rate 0.9990 ± 0.0012 (pull −0.84); top-frame ρ00 had +0.0020 (0.58σ), lep +0.0011 (0.32σ); shapes p = 0.064 (m_tt), 0.98 (pT t_had), 0.58 (pT W_had), 0.39 (cos θ*); flow pulls within 1.6: **PASS** |
| 4a planted: filter at 190 GeV | fail | rate pull −140; pT(W_had), pT(t_had), m_tt p = 0: **FAIL** |
| 4b planted: ρ00(had) shifted by 6σ (ε = 0.0094) | fail | ρ00 had pull 5.36; the rest unchanged: **FAIL** |
| 4c swapped sample (resolved tier 1) | fail | rate ratio 0.073; m_tt, pT(t_had), cos θ* p = 0; colour-flow pulls 11–13: **FAIL** |
| 5 end to end (`make_top` functions) | offset error 0.0034; consistent with +0.0014 | 160 194 Ws; F0 0.6979; χ² 27.1 / 18, replica χ² 28.4 (p 0.056); offset (replicas) **+0.0028 ± 0.0034**; replica/truth error ratios 0.93–1.13; NNLO fractions give χ² 40. The same wrapper on the 100 tier-1 chunks: +0.0009 ± 0.0024 (267 526 Ws) |

**Projection** (`pilot_cost.json`; measured per passing event; 0.6647 Ws in the bins per passing event, pilot and
tier 1 alike; CPU is user + system time, central value total over total, range over the chunks):
- CPU: 6.9 CPU-h per 1M passing (5.0–11.3); **16M: 111 CPU-h (80–181)**, in 222 jobs of 90 000 generated events
  (about 30 min each, request 2 000 MB), submitted with `--no-reweight`.
- Storage of 16M: **42 GB** as piloted (LHE 30 GB + records 13 GB); records without the 211 weights 3.1 GB; the LHE
  without the weights about 6.6 GB (0.41 kB per event from vibegraph_checks.md §3.4, not measured here).
- Offset error of the control alone: pilot 0.00341 at 160 194 Ws → 0.00042 at 16M (10.6M Ws), 0.00038 pooled with
  t1P0; the vibegraph error 0.00084 halves.
- **The decisive error is that of control − templates: 0.00094 (0.00092 pooled), set by the templates' own 0.00084.**
  16M decides MG8 only if the control comes out near 0 (3.3σ from the templates' 0.0031) or near 0.003 (7.4σ from
  0). At the present central value 0.0014 the control is 3.3σ from 0 and 1.8σ from the templates, and even an
  infinite control would be at most 2.0σ from them: resolving an intermediate value needs more template events.

**Electroweak tt̄** (substance review item 1; `ew_exact.json`, no new generation). The vibegraph samples contain
qq̄ → γ*/Z → tt̄; the templates do not. With the exact per-event probability p = |M_EW|²/|M_SM|² of the MadGraph
standalones on the 200 205 SM boosted qq̄ events of `prod_lhe/flowsets/smBoosted` (mean p 0.77%):
- the EW component's own simulation − prediction in the six bins is −0.21 to −0.31 (its tops are polarised;
  statistical errors 0.009–0.045), its share of the bins' weight 0.12–0.32% (qq̄ share of the bin in t1P0 × ⟨p⟩);
- δ_EW = offset(all) − offset(QCD only), each predicted from its own inclusive fractions, is the sum of two terms
  (substance review item 7): the EW events at t1P0's fractions, −0.00035, and the shift of the fractions they cause
  (F0 of the EW tops 0.557 ± 0.007 against 0.696, inclusive EW share of the W⁺ 0.13%, so the QCD-only F0 is higher
  by 1.8×10⁻⁴ and its prediction 1.2–1.3×10⁻⁴ higher per bin), +0.00012. So the EW events lower the offset by
  **δ_EW = −0.00023 ± 0.00001** (statistical; the second-order terms, scaling the closure residual below with the
  share, are below 10⁻⁶). That is 0.54 of the 16M control error and 0.24 of the decisive 0.00094; a QCD-only
  (template-like) t1P0 offset is +0.0014 + 0.00023. Inference, not tested: the transfer from the smBoosted events to
  t1P0 through the qq̄ share of each bin.
- Known answers: (1) closure: on the qq̄ events alone, where the EW share is 6× larger (0.77%), the two terms give
  −0.00132 against −0.00134 from two full make_top offsets (weights w and w(1 − p), each with its own fractions), a
  residual of 1.2%; without the fraction term (`--no-fterm`, `ew_exact_nofterm.json`) −0.00199, which fails. (2)
  the QCD part of the qq̄ events (weights 1 − p, unpolarised tops) at t1P0's fractions gives χ² 11.7 for 6 bins; with
  the b of the other top planted into the hadronic top, χ² 840.
- **Surprise in (2)**: the W⁻ 450–700 GeV bin is +0.072 ± 0.026 (2.8σ); the other five are within 1.8σ. Not
  explained. It (2668 events) is not reproduced by the 8709 independent qq̄ Ws of t1P0 in that bin, +0.001 ± 0.015
  (`qcd_bin_check.py`; 2.3σ between the two), and the bin carries 1.1% of the offset weight: a bias of 0.072 in its
  D_EW would move δ_EW by 3×10⁻⁶. The same t1P0 check has W⁺ 200–300 at −2.0σ at t1P0's fractions, −1.2σ with the
  qq̄ events' own (F0 0.691); χ² 5.4 and 4.1 for 6.
- Cross-check without the standalones: dropping the events vibegraph writes with the colour-singlet flow (only qq̄
  ones, 2.6×10⁻⁴ of the Ws in the bins) moves the offset by −0.00011 ± 0.00005 (100 tier-1 chunks) and −0.00011 ±
  0.00007 (pilot) (`ew_offset.py`, Poisson bootstrap). vibegraph writes about 1/5.3 of the EW share as singlets
  (pilot_lhe.md: 0.146% against p_true 0.77%), so this is about a fifth of the effect: −0.00023 / 5.3 = −0.00004,
  1.4σ and 1.0σ away. It does not test the fraction term: −0.00035 / 5.3 fits as well (0.9σ and 0.6σ).
- Options, not run (costs are estimates):
  - *bound it with a sample*: an EW-only vibegraph sample (`p p > t t~ QCD=0 NP=0` production, same cards and cut):
    one integration (minutes) and about 100k passing events, about 1 CPU-h at the control's cost per event, gives
    D_EW per bin to ≤ 0.01 and δ_EW to 10⁻⁵ from the generator itself (independent of the standalones);
  - *remove it with a QCD-only control*: production orders `QED=0` (template physics), a new grid and the same
    cost as the planned control, 111 CPU-h (80–181) for 16M; it no longer pools with t1P0 unless t1P0 is corrected
    by δ_EW.
  - The correction above (−0.00023 ± 0.00001) may already suffice for the planned control; the
    choice is the user's.
