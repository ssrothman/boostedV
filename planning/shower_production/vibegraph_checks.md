# vibegraph as the single hard-process generator: weights, CP-odd null test, cost

Checks of vibegraph 0.4.0 (commit 762c7ed, `vpolgen/tools/bin/vibegraph`) for the question whether it can replace
MadGraph + MadSpin as the one hard-process generator of the shower production (2026-12-11, sub-agent
vibegraph-checks). Background: `design_inputs.md` §4, `answers_hardprocess.md`, `planning/Vpol_shower_production_plan.md`.

Marks: [M] measured here; [D] read in vibegraph's documentation or code; [I] inference, with the test that would
settle it. `S` = `/uscms_data/d3/srothman/vpolgen/scratch_claude/vg_checks`. "Old sample" = the 940k-event WP6
sample of 2026-12-10 (`vpolgen/vg/prod/condor/TTsemi_vg/vg_<seed>.npz`, seeds 1001–1047).

## Verdict
- **Decay angles: not re-measured, by the user's decision.** The planned 3M-event inclusive check was dropped
  (reason: vibegraph's ±0.0008 on the wrong-helicity population already excludes an artifact of MadEvent's size,
  −0.0027). What stands is the journal's 940k result (right-handed fraction +0.0004 ± 0.0008, ρ₀₀ within 0.9σ of LO
  at the event masses). vibegraph is therefore verified at the ±0.0008 level only, not at MadSpin's ±0.0002.
- **PDF, scale and α_s weights: correct.** On 2000 events, all 211 weights (8 scale points, 4 dynamical-scale
  choices, NNPDF3.1 NNLO 103 members, NNPDF4.0 53, PDF4LHC21 43) agree with an independent LHAPDF computation to
  5×10⁻⁸ (the 8 printed digits; x taken from `<pdfrwt>` as vibegraph does, otherwise one weight differs by 3×10⁻⁶,
  §1) and with MadGraph 3.6.4's own systematics module run on the same file to 8×10⁻⁸ [M]. PDF+α_s uncertainty of
  the sample: NNPDF3.1 2.55%, NNPDF4.0 1.48%, PDF4LHC21 2.28%, identical from both codes [M]. Every PDF member is evaluated with its own α_s; μ_R variations rerun the generation set's α_s with the event's
  QCD power (2 for QCD events, 0 for electroweak qq̄ → tt̄) [M]. A planted shift of the member index fails the check
  by 2–27% [M]. They are written together with the 86 EFT hypotheses (`--reweight-exact`) in one run and stay
  correct there (5×10⁻⁸) [M]. Cost: 3 ms per event for all 211, about 3% of the event [M].
- **CP-odd linear null test: no defect of vibegraph; the 2026-12-10 excess is understood.** It was two things:
  - **A real effect, not a null**: in qq̄ the sample contains electroweak qq̄ → tt̄ (0.554% of the qq̄ rate), whose
    tops are polarised and whose Im C_tW also acts in the ttZ/ttγ vertex. A dedicated electroweak-only sample
    measures its slopes; scaled by 0.554% they predict the full-sample qq̄ slopes. On the 529k qq̄ events of all
    samples the ctWIm χ² is 87.4/16 against zero and 15.2/16 (p 0.51) against this prediction in the laboratory
    frame, 27.6/16 and 18.8/16 (p 0.28) in the top frame [M]. The excess grows with statistics (laboratory frame:
    41.4 at 116k, 63.0 at the new 355k) exactly as a real effect should, and the prediction removes it.
  - **Fluctuations** in gg, where the null is exact: the old ctGIm excess (28.3/16, p 0.03) is absent in the new
    407k gg events (16.7/16) and the pooled 1.23M give 12.2/16 (p 0.73). The new sample has its own ctWIm-gg excess
    in the top frame (34.2/16, p 0.005, one pull of −3.3) that the old sample, with twice the events, does not have
    (14.8/16); pooled 23.9/16 (p 0.09). A real effect of the new sample's size would give χ² ≈ 70 on the pooled
    1.23M events [I: excess scaling with N].
  - Totals with the electroweak prediction, all samples pooled: 75.9/64 (p 0.15, top frame) and 45.8/64 (p 0.96,
    laboratory frame) [M]. The vibegraph weights of qq̄ events agree with the MadGraph standalone to 3×10⁻⁸ for the
    four CP-odd hypotheses (300 events) [M], as the gg-dominated comparison of 2026-12-09 did for all 86.
  - The task asked for ≥ 3× the statistics; the user's revised scope allowed about 1M events. Reached: 3.5× in qq̄
    (where the excess sat), 0.5× in gg.
- **Arbitrary EFT points: not from the current card.** Points off the stored lines are reproduced only where the
  card fixes every term they need; the full polynomial in the 23 coefficients has 58 063 terms per event, its
  second-order truncation 299 (§4).
- **Cost** (§3.5; CPU-hours for 4M events on the E5-2670 v3 LPC workers, login-equivalent in brackets).
  - **What sets the cost** [M]: the production model's integrand (23 coefficients free, `NP<=1`). It is 25–33× slower
    per trial than the SM diagrams, which give the same values and the same events. It is paid on every trial; the
    reweighting adds only 0.11–0.25 s per written event. The earlier finding that reweighting scales with the trials
    was a node-load artifact and is withdrawn.
  - **The `htjmin = 180` grid**: converged (70 iterations), it keeps 0.33% efficiency [M]. Converging is not the fix:
    the cut on decay products limits it [I].
  - **(a) 4M boosted nominal with 86 + 211 weights**: 820–1 410 (410–700) in-run [M for the costs, I for trials per
    event]. Second route: SM-diagram generation with MadGraph-standalone weights on the passing events only,
    700–1 230 (340) [I on the worker]. Neither is cheap.
  - **(b) 4M resolved inclusive with the same weights**: 240 (120), in-run [M].
  - **(c) one 4M boosted dedicated sample at ctGRe = 1, no weights**: 165–300 (83), provided it is generated from a
    model restricted to its own coefficient [M on the login node]. That restriction is validated against the full
    model to 4×10⁻⁸ per event. With the full model it would cost about 4 000.
  - **Trap** [M]: a grid without the EFT diagrams (`NP=0`) writes every EFT weight as exactly 1, and its audit passes.
  - vibegraph cannot reweight an existing LHE file [D].
  - Bytes: 1.8 kB per event without weights (0.41 kB gzipped), 14.0 kB (2.4) with 86 + 211 [M]. N_eff/N = 0.99.
- **Fit to be the single generator?** For the weights, yes: PDF/scale weights are MadGraph-identical, the EFT
  weights are MadGraph-identical per event and the CP-odd test is clean once the electroweak physics is included.
  For the cost:
  - dedicated non-SM samples are cheap with restricted models;
  - the resolved inclusive nominal is cheap in-run;
  - the boosted nominal with 86 weights costs about as much as MadGraph + MadSpin with standalone weights, or up to
    twice that in-run.
  What remains unverified: the decay angles at MadSpin's precision (±0.0002; vibegraph has ±0.0008), the binned W⁺
  numbers flagged in the journal (2026-12-10), cross terms of the EFT polynomial beyond the stored pairs, the
  showering of vibegraph files at production scale (only 1000 Pythia and 200 Herwig events so far, `design_inputs.md`
  §4.2), and the Herwig normalisation (σ must come from outside).

## Contents
1. [PDF, scale and α_s weights](#1-pdf-scale-and-α_s-weights)
2. [CP-odd linear null test](#2-cp-odd-linear-null-test)
3. [Cost](#3-cost)
4. [Arbitrary EFT points](#4-arbitrary-eft-points)
5. [Reproduction](#5-reproduction)
6. [Batch use and files](#6-batch-use-and-files)

## 1. PDF, scale and α_s weights
**Option** [D: `docs/src/cli/reference.md`, `docs/src/guide/11-unweighting-events.md`]: `vibegraph generate
--systematics '<MadGraph systematics arguments>'` on a grid integrated with `use_syst = T` (the production grid has
`use_syst = False`, so a new grid is needed). Each weight is XWGTUP × W(variation)/W(nominal) with W MadGraph's
`get_lo_wgt`; options vibegraph does not honour are refused. The MadGraph default adds the four dynamical-scale
choices (`--dyn`); `--dyn=-1` drops them.

**Run** [M]: grid `S/grids/syst` (the production cards with `lhaid = 325300`, `use_syst = True`; σ = 161.53 ±
0.34 pb, against 187.64 pb with NNPDF2.3 LO), 300 events locally (`S/cost/local_sys300/ev.lhe`) and 2000 on a worker
(bench run `syst_sys_2000`, `S/cost/bench_out/bench/`) with
`--systematics '--start_id=1001 --pdf=errorset,NNPDF40_nnlo_hessian_pdfas,PDF4LHC21_40_pdfas --mur=1,2,0.5
--muf=1,2,0.5 --together=muf,mur'`: 211 weights per event (8 scale points without the nominal, 4 dynamical scales,
103 + 53 + 43 PDF members; the nominal scale weight is not written, member 0 of the generation set is, with ratio 1).

**Independent recomputation** [M: `S/tools/systcheck.py`, LHAPDF 6.5.5 Python of LCG_109]: for every event and
weight, Π_beams f_m(x, k_F μ_F)/f_0(x, μ_F) × [α_s,m(k_R μ_R)/α_s,0(μ_R)]ⁿ, with x from the incoming momenta
(x = E/6800 GeV; equal to the `<pdfrwt>` x to 5×10⁻⁸), μ_F, μ_R and n from `<mgrwt>`. 300 events (the 2000-event
file in brackets):

| weights | comparisons | max \|stored/recomputed − 1\| | with the central α_s for every member | max \|ratio − 1\| |
|---|---|---|---|---|
| scale (8 points) | 2 400 (16 000) | 4.1×10⁻⁸ (4.2×10⁻⁸) | 4.1×10⁻⁸ | 0.40 (0.53) |
| NNPDF3.1 NNLO (325300, 103) | 30 600 (204 000) | 3.4×10⁻⁸ (3.4×10⁻⁶; 4.0×10⁻⁸ with the record's x) | 3.1×10⁻² | 0.12 (3.4) |
| NNPDF4.0 hessian pdfas (331600, 53) | 15 900 (106 000) | 3.8×10⁻⁸ (5.5×10⁻⁸) | 1.6×10⁻² | 0.36 (0.93) |
| PDF4LHC21_40_pdfas (93300, 43) | 12 900 (86 000) | 3.3×10⁻⁸ (3.0×10⁻⁷; 4.8×10⁻⁸ with the record's x) | 4.7×10⁻² | 0.51 (3.9) |

- α_s: every member with its own α_s (the central-α_s alternative fails by up to 5%); μ_R variations take α_s of the
  generation set at k_R μ_R. The QCD power n is per event: the record has n = 2 and n = 0 (electroweak qq̄ → tt̄),
  and both agree.
- Planted defect (`--shift 1`, member m + 1): deviations of 1.7×10⁻² (scale and central: a different set's
  central member) to 2.7×10⁻¹ (members). The check discriminates.
- vibegraph evaluates the weights at the x written in `<pdfrwt>` (8 digits), as MadGraph's module does: the one
  outlier of the 2000-event file (3.4×10⁻⁶; an ū at x = 0.70, member 40 with ratio 0.003, where the ratio falls
  steeply in x) disappears when the check takes x from the record (`--x-record`). The effect is 10⁻⁸ of the nominal
  weight.
- The dynamical-scale weights (DYN_SCALE 1–4) are not recomputed here; they agree with MadGraph (below).

**MadGraph's own module** [M: `S/tools/mgsyst.sh`, `S/tools/mgcompare.py`]: `python3 -m madgraph.various.systematics`
of MadGraph 3.6.4 (LCG_109) on the same file adds its 211 weights (ids from 2001); matched by (MUR, MUF, PDF,
DYN_SCALE), all 211 agree with vibegraph's to 6.0×10⁻⁸ on the 300 events and to 7.7×10⁻⁸ on the 2000. Relative
PDF uncertainty of the sample cross section (symmetric Hessian; α_s pair added in quadrature; 2000 events, the 300
in brackets), identical from both:

| set | σ₀ / σ(NNPDF3.1) | Hessian | α_s pair | total |
|---|---|---|---|---|
| NNPDF3.1 NNLO | 1 | 1.01% (0.88%) | −2.35%, +2.33% | 2.55% (2.45%) |
| NNPDF4.0 NNLO | 0.980 | 0.50% (0.53%) | −1.48%, +1.32% | 1.48% (1.48%) |
| PDF4LHC21 | 1.004 | 1.90% (1.82%) | −0.81%, +1.71% | 2.28% (2.19%) |

An independent MadGraph *generation* with the same PDF was not run: the uncertainty is a sum over the events of
weights that are already identical to MadGraph's, and the sample's own cross section agrees with the integration
(pull −0.43, bench log).

**With EFT reweighting** [M: bench run `syst_sys_eft86x_300`, 300 events]: 297 `<wgt>` lines per event (211
systematics, then the 86 hypotheses, as documented); the systematics weights pass the same check to 6.0×10⁻⁸.
CPU and bytes in §3.

## 2. CP-odd linear null test
### 2.1 What was tested on 2026-12-10, and the reconstruction
The journal (2026-12-10, "WP6: the vibegraph sample is complete") quotes ctWIm χ² 18.6 (gg) and 30.9 (qq̄), ctGIm
28.2 and 15.8, "together 93.5 for 64": the slopes at c = 0 of the 16 single-W parameters (the eight estimators
`joint.dualFunctions` of each W, top frame) under the CP-odd coefficient, per initial state, with per-event errors.
The script was not kept. `analysis/studies/vpol/cpoddNull.py` (new) computes it: slope = mean((a − ⟨a⟩)(f − ⟨f⟩)),
covariance from the per-event variance of that product, χ² with the full 16 × 16 covariance, for a = the linear
weight coefficient. On the old sample it gives ctWIm 14.8 (gg) and 28.7 (qq̄), ctGIm 28.3 and 14.5: 86.3/64 (p 0.033)
in the top frame [M]; the journal's 93.5 differs in definition details that cannot be recovered. Laboratory helicity
frame: 77.1/64.

- Linear coefficient: the new samples carry only c = ±1 (`S/cpodd/reweight_cpodd.dat`), so a = (r(+1) − r(−1))/2.
  This is a null quantity too (the odd part of a CP-even mean). On the old sample it gives the same χ² as the exact
  c¹ coefficient of the six-point polynomial within 0.7 (ctWIm, all four frame × initial-state rows) [M]; for ctGIm
  (degree 1) the two are identical.
- Errors: the per-sample scatter over seeds agrees with the per-event errors (median ratio 0.93–1.08 in every
  row) [M], so the 0.2–0.3% repeated records do not matter here.
- Planted defect [M: `S/tools/plant.py`, 140k gg events of the old sample]: adding ε(f_k − ⟨f_k⟩) to a, with ε set
  for a 4σ shift of the Im S slope of the W⁻, moves that slope by 4.148×10⁻⁴ (expected 4.148×10⁻⁴), its pull from
  +2.0 to +6.0 and the χ² from 17.8 to 51.4.

### 2.2 When is the null exact?
- gg → tt̄ at LO: the tops are unpolarised (no parity violation, no absorptive part), so the single-W density matrix
  in the top frame cannot depend linearly on a CP-odd coefficient: exact null for ctWIm and ctGIm [I: standard
  symmetry argument]. A W polarisation along the normal s_t × q needs a polarised top and an imaginary Wtb coupling
  (claims index `top-decay-wtb`, `wtb-normal-polarisation-cp`, Aguilar-Saavedra and Bernabéu, arXiv:1005.5382).
- qq̄ → tt̄: the QCD part is as gg, and QCD and electroweak qq̄ → tt̄ do not interfere (colour octet against singlet).
  The electroweak part (γ/Z) polarises the tops, and Im C_tW also enters its ttZ/ttγ vertex: not a null. Its share
  of the qq̄ cross section, f_EW = σ(qq̄, `QCD=0`)/σ(qq̄) = 128.03 fb / 23.121 pb = 0.554% [M: integrations below].
  Prediction for the full qq̄ sample: slope = f_EW × slope(EW-only sample) [I: follows from the absence of
  interference; the term f_EW⟨a⟩_EW(⟨f⟩_EW − ⟨f⟩_qq̄) is neglected, ⟨a⟩ being a CP-odd rate term].
- ctGIm in qq̄: no electroweak contribution (colour), so the null is exact again; in the electroweak-only sample
  the ctGIm ratios are exactly 1 on every event [M].

### 2.3 Samples [M]
| sample | grid | events | gg / qq̄ | seeds | CPU on the worker |
|---|---|---|---|---|---|
| old (WP6) | `vpolgen/vg/prod` | 940 000 | 823 874 / 116 126 | 1001–1047 | (journal) |
| new inclusive | the production grid | 465 000 | 407 450 / 57 550 | 3001–3024 | 18.3 h (0.142 s/event) |
| new qq̄ only (`define p` without g) | `S/grids/qqfull`, σ 23.121 ± 0.046 pb | 355 000 | 0 / 355 000 | 4001–4015 | 6.3 h (0.064 s/event) |
| electroweak qq̄ only (`QCD=0` on production) | `S/grids/qqew`, σ 128.03 ± 0.27 fb | 40 000 | 0 / 40 000 | 5001–5002 | 0.44 h |

All with ctWIm = ±1 and ctGIm = ±1, `--reweight-exact`. Cross sections of each job against its integration: pulls
with rms 0.9 (inclusive) and 1.2 (qq̄). Repeated records 0.31% and 0.23%.

### 2.4 Results
χ² of the 16 slopes against zero (top frame / laboratory frame), and for ctWIm in qq̄ against the electroweak
prediction [M: `S/runs/new_report.txt`, `S/runs/ewcompare.txt`, `S/runs/ggcompare.txt`; old sample
`S/cpodd/old940k_report.txt`]:

| row | old 940k | new | pooled | new − old |
|---|---|---|---|---|
| ctWIm, gg | 14.8 / 9.2 | 34.2 (p 0.005) / 20.4 | 23.9 (p 0.09) / 11.0 | 25.2 / 18.6 |
| ctGIm, gg | 28.3 (p 0.03) / 17.9 | 16.7 / 15.8 | 12.2 / 13.3 | 32.7 (p 0.008) / 20.4 |
| ctWIm, qq̄, against 0 | 28.7 / 41.4 (p 4×10⁻⁴) | 24.8 / 71.9 | 27.6 / 87.4 | |
| ctWIm, qq̄, against the EW prediction | 31.0 / 21.1 | 13.9 / 19.3 | 18.8 (p 0.28) / 15.2 (p 0.51) | |
| ctGIm, qq̄ | 14.5 / 8.6 | 14.7 / 8.0 | 21.0 / 6.3 | |

"New" = the inclusive and qq̄-only samples together (412 550 qq̄ events); pooled = all three (529k qq̄, 1.23M gg).

- **qq̄, ctWIm**: the excess is real physics. The electroweak-only slopes are large in exactly the imaginary
  parameters (Im ρ₊₋, Im D, Im S of both W; the largest −0.085 ± 0.002 per unit ctWIm, Im S of the W⁺ in the laboratory frame),
  the real ones consistent with zero, the pattern of a normal W polarisation. Scaled by f_EW they predict slopes of
  up to 4.8×10⁻⁴ in the laboratory frame and 1.5×10⁻⁴ in the top frame, against per-parameter errors of order
  10⁻⁴ on the pooled qq̄ events. The largest single slope of the old sample (Im S of the W⁺, laboratory frame,
  −5.2 ± 1.5 ×10⁻⁴) is predicted at −4.7×10⁻⁴. Against the prediction every row is consistent.
- **gg**: two excesses, in different coefficients and different samples, neither reproduced by the other sample:
  fluctuations. The new-minus-old χ² of ctGIm (32.7, p 0.008) is the old excess itself. The new ctWIm excess is
  carried by Re ρ₊₋ of the W⁺ (pull −3.3; old sample +1.4). A real effect would grow with the events: an excess of
  34.2 − 16 = 18 on 407k events predicts about 16 + 54 on the pooled 1.23M; observed 23.9.
- **Look-elsewhere**: each sample set gives 8 χ² values (2 coefficients × 2 initial states × 2 frames, the frames
  correlated); one p of 0.005 among them is not unusual (inference, not computed).
- **Weights at the event level** [M: `S/cpodd/mgsa/qq300.npz`, `answers_hard/q6/smeft_lhe_rw.py` with the
  standalone `vpolgen/standalone/TTsemi_smeftsim`, top width 10⁻⁶]: the four CP-odd ratios of 300 vibegraph qq̄
  events (QCD + EW) agree with MadGraph to 2.8×10⁻⁸. (On electroweak-only events the comparison does not apply: the
  standalone computes the full qq̄ amplitude.)

### 2.5 What this means for production
The EFT weights need no correction. An analysis that uses the CP-odd null as a control must either remove the
electroweak qq̄ events (a QCD-only production line, which drops C_tG and the four-quark operators) or subtract the
electroweak prediction, as above. The effect is of order 10⁻⁴ per unit Im C_tW in the single-W parameters.

## 3. Cost
Two rounds of measurement. The first bench (`S/cost/bench.jdl`, `S/cost/bench2.jdl`) gave the per-event table of
§3.4. The follow-up (`S/cost/fu/`) asked what a properly prepared production costs. It found that the EFT model's
integrand, not the reweighting, sets the cost (§3.2), and that converging the `htjmin` grid does not raise its
efficiency (§3.3). The bottom line is §3.5. CPU is user time on one core (`-j 1`). Every worker job ran on an Intel
Xeon E5-2670 v3 (2.3 GHz) LPC node; the login node is an AMD EPYC.

### 3.1 What vibegraph offers [D: `docs/src/cli/reference.md`; `vibegraph-lib/src/cuts.rs`]
- **Integration control**:
  - `--target-rel` (default 10⁻³; the stop reads the error widened to the iterations' scatter);
  - `--neval` per iteration, `--min-iters`, `--max-iters`, `--max-points`;
  - `--fixed-budget` (with `--niter`; the reproducible mode, and it excludes `--target-rel`);
  - `--allocate` (Neyman by default under a target).
- **Maxima**: `integrate` scans the unweighting maxima after the last iteration and stores them, truncated at 0.3%
  of each channel's cross section; `--no-maxima-scan` skips this. A run stopped by hand stores none, so every
  `generate` from it rescans.
- **Maxima at generation**: `--scan-points`, `--max-truncation`, `--rescan` and `--max-scale` control them. Any
  truncation other than the stored 0.003 rescans.
- **Generation cuts**: only MadGraph's run-card cuts. `pt_min_pdg` acts on outgoing legs only, and in our decay-chain
  process t and W are intermediate, so there is no cut on the top or W pT. Cuts on the W quarks' pT are not supersets
  of pT(W) > 180 GeV. `htjmin` (the scalar pT sum of the two W quarks, a superset) is the best run-card cut
  (`design_inputs.md` §4.2) [D, I].
- **Reweighting an existing LHE file: not offered.** The commands are integrate, generate, check-events, inspect,
  enumerate, run-card and parameters; weights are made only during `generate`.

### 3.2 What sets the cost: the EFT model's integrand
- **The EFT model's integrand is 25–33× slower than the SM diagrams, with identical values** [M]:
  - Same seed, inclusive grid, both runs drawing 39 967 trials:
    - production model (`-top` restriction, 23 coefficients free, `NP<=1`): 1.24 ms per trial on the login node,
      144 s for 1 000 events on a worker;
    - the same model with `NP=0` (SM diagrams only): 38.6 µs per trial on the login node, 5 s on the worker.
  - The two integrations give the same σ to every printed digit (161.53 ± 0.34 pb). Generation with the same seed
    writes the same events: 100 events agree to 2×10⁻¹¹, the last printed digit.
  - Evaluator size per subprocess: 4 586–5 225 operations against 77–92 (SM diagrams, or the ctGRe-only
    restriction).
  - At ctGRe = 1, a restriction card keeping only ctGRe free gives the same integrand values as the full model
    (3 iterations identical to 7 digits) at 16 µs per evaluation, against 394 µs (24×).
  - The slowness is in the integrand, so it is paid on every trial.
- **Reweighting costs per written event** [M, interleaved paired seeds in one job, `S/cost/fu/out/P1a`, `P1b`]:
  - The 86 exact hypotheses add 0.113 s per event (1.3 ms per hypothesis and event) on the inclusive grid, and
    0.17–0.25 s per event on the `htjmin` grid.
  - Repeats in one job agree to 1% (inclusive) and 10% (cut).
  - The card's coefficients do not set the cost, the number of hypotheses does: in the C1 job one hypothesis that
    moves all 23 coefficients cost no more than one that moves one, within the node noise.
- **Correction to the earlier finding.** The first round's conclusion that reweighting scales with the sampling
  trials is withdrawn. It came from runs whose node load changed between them: the same run (`incl_nw_1500`, same
  seed) took 177 s on one E5-2670 v3 node and 321 s on another, and node loads were 23–36 on these jobs.
- **Trap: an `NP=0` artifact reweights silently to 1** [M]. With an `NP=0` grid, all 86 hypotheses are written
  with ratio 1.000 on every event. The run's own audit passes (card-point |M|² deviation 0), while the MadGraph
  standalone gives ratios 0.6–1.5 on the same events. The reweighter compiles only the artifact's diagrams. So
  generating with SM diagrams and reweighting in the same run is wrong, and nothing refuses it.
- **Cheapest correct routes**:
  - **Dedicated sample at a non-SM point**: a restriction card that keeps only the sample's coefficients free.
    - Test at ctGRe = 1 (`S/grids/build_ctgr`, `restrict_ctg.dat` = `restrict_top.dat` with every other
      coefficient zero), 200 events:
      - the restricted model's |M(SM)|²/|M(ctGRe = 1)|² (an in-run reweight back to the SM);
      - times the full-model MadGraph standalone's |M(ctGRe = 1)|²/|M(SM)|²;
      - gives 1 to 3.9×10⁻⁸, with per-event ratios from 0.61 to 1.46 [M].
    - The same comparison of the `NP=0` run's 86 weights with the standalone fails by up to a factor 9.5.
  - **Nominal with 86 + 211 weights**, two routes:
    - A: in-run with the production model (§3.5).
    - B: generate with SM diagrams (identical events, about 30× cheaper), then weight only the events that pass
      pT(W_had) > 180 GeV in a second pass with the MadGraph standalone (`answers_hard/q6/smeft_lhe_rw.py`).
      It agrees with vibegraph's weights to 3×10⁻⁸ for all 86 (§2.4). It costs 3.4 ms per hypothesis and event on
      the login node, 0.30 s for 86 [M: 300 events].
    - Route B's reweighting on a worker is not measured [I].

### 3.3 The `htjmin = 180` grid: converging it does not raise the efficiency
- **Converged grid** [M: `S/grids/build_cutnp0`]. I converged it with SM diagrams, which give the EFT model's
  integrand values (§3.2) at about 1/30 of the cost:
  - cards: NNPDF3.1 NNLO, `use_syst = T`, `htjmin = 180`, `--target-rel 0.002`;
  - 70 iterations, 8.4M evaluations, 95 s on the login node;
  - σ = 14.591 ± 0.028 pb;
  - effective sample size 5% of the weighted points, against 33% inclusive.
- **Efficiency**:
  - stored maxima predict 0.332%;
  - three seeds of 4 000 events give 0.325, 0.330 and 0.332% [M];
  - the hand-stopped grid (0.33%, maxima rescanned in every run) gave 0.24–0.50%.
  - The limit is the cut on decay products, which the phase-space channels do not follow [I].
- **EFT-model version not integrated**. Converging it would cost about 8.4M × 2.5 ms ≈ 6 CPU-hours; the two jobs I
  started for this were stopped after 12 minutes. Its efficiency is taken equal to the SM-diagram grid's, because
  the integrands are equal [I, supported by the identical inclusive integrations].
- **Pass fraction**: pT(W_had) > 180 GeV in 81.75 ± 0.61% of the events (200 GeV: 54.95%), 4 000 events.
- **Other settings**:
  - `--max-truncation 0.01` rescans and gives 0.17%: worse.
  - Repeated records: 0.9%.
- **At ctGRe = 1** [M: login node, restricted model, `S/grids/build_ctgr/cards/gridc`]:
  - 78 iterations; σ = 11.614 ± 0.022 pb, 0.80 of the SM;
  - efficiency 0.0549% (stored maxima predict 0.0557%): 6× below the SM grid. The stored maxima equal the largest
    weights seen, so a few large-weight points dominate [I: the channels follow the SM shape];
  - pass fraction 82.8 ± 0.6%;
  - 61.7 ms per event.

### 3.4 Measured CPU per event
**Speed factor worker / login node** [M, same events]:
- EFT-model integrand: 2.0 (144.1 s against 73.2 s for 1 000 events).
- SM-diagram and restricted-model code: 3.6–3.7 (101.3 against 27.96 s, and 25.3 against 6.9 s).
- Between E5-2670 v3 jobs the same run varied by up to 1.8×. Seeds move the efficiency by 2%. The node, not the
  seed, sets the range.

| configuration | worker, per event | login, per event | source |
|---|---|---|---|
| inclusive, production model, no weights | 0.10 s | 0.050 s | P1a, bench 2, login runs |
| + 211 PDF/scale weights | +0.003 s | | bench 1, P1a |
| + 86 exact hypotheses | +0.11 s | | P1a, bench 2 |
| + 86 hypotheses through the polynomial path | +0.16 s, 7 min and 1.46 GB of setup | | bench 1 |
| inclusive, SM diagrams | 5 ms | 1.5 ms | P1a, P2, login runs |
| `htjmin`, production model, no weights | 1.6–2.6 ms per trial (0.49–0.79 s at 303 trials per event) | 1.24 ms per trial | P1b, bench 1, bench 2 |
| `htjmin`, + 86 exact hypotheses | +0.17–0.25 s | | P1b |
| `htjmin`, SM diagrams, 211 weights | 26 ms | 7 ms | P2, login runs |
| `htjmin`, ctGRe = 1, restricted model | 0.12–0.22 s [I: ×2.0–3.6] | 61.7 ms | login run |

### 3.5 Bottom line for the plan (CPU-hours for 4M events)
"Worker" means the E5-2670 v3 nodes all these jobs ran on; "login-equivalent" divides by the measured speed factor.
Grid integrations are one-off and small, except a converged EFT-model `htjmin` grid (about 6 CPU-hours).

| sample | route | worker CPU-h | login-equivalent | measured / extrapolated |
|---|---|---|---|---|
| (a) 4M boosted nominal (passing pT(W_had) > 180), 86 + 211 weights | A: in-run, production model, `htjmin` | 820–1 410 (0.74–1.27 s per passing event) | 410–700 | per-trial and reweighting costs [M]; trials per event from the SM-diagram grid [I: equal integrands] |
| same | B: SM-diagram generation + standalone weights on passing events | 700–1 230 | 340 | generation [M]; standalone on a worker [I: ×2.0–3.6 of its login 0.30 s] |
| (b) 4M resolved inclusive, 86 + 211 weights | A (in-run) | 240 (220–330 over nodes) | 120 | [M]: 0.216 s per event, P1a |
| (c) 4M boosted dedicated sample at ctGRe = 1, no weights | restricted model, `htjmin` | 165–300 (seeds: ±2%) | 83 | login [M], speed factor [M] for this code path; efficiency from one seed |
| same | production model | about 4 000 | | [I: ×24 per trial, worker factor 2.0] |

- **(a) does not come out cheap by either route.** Route A pays the EFT integrand on 371 trials per passing event.
  Route B pays the standalone's 86 evaluations per passing event, as the MadGraph + MadSpin route does (0.33 s per
  passing event in the lead's figure, which matches the standalone's 0.30 s on the login node [I]). On login-type CPUs
  B costs half of A [I]. An EFT-model integrand as fast as the SM diagrams would bring A to about the cost of B:
  that is a question for vibegraph's author, not a setting.
- **(c) is cheap with a restricted model and prohibitive without one.** The dedicated sample must be generated
  from a model restricted to its own coefficients, validated as in §3.2. Three such samples cost 500–900 CPU-hours
  on these workers, in line with the 800 the user was told. That figure assumes the ctGRe = 1 efficiency: it is 6×
  below the SM, and other coefficients, four-quark ones in particular, may differ [I: integrate each and read its
  predicted efficiency, 3 minutes on the login node].
- **(b) is cheap in-run**, because the inclusive efficiency (2.5%) keeps trials per event low.

**Bytes and unweighting quality** [M]:
- LHE per event, raw / gzipped:

  | content | raw | gzipped |
  |---|---|---|
  | no weights | 1.81 kB | 0.41 kB |
  | 86 hypotheses | 5.56 kB | 0.87 kB |
  | 211 PDF/scale weights | 10.1 kB | 1.84 kB |
  | both | 14.0 kB | 2.36 kB |

  A `use_syst = T` grid run without `--systematics` writes the run card's default variations (147 weights, 7.4 kB
  raw).
- Repeated records are 0.31% of the inclusive production sample (N_eff/N = 0.990) and 0.23% of the qq̄ sample
  (0.993); 0.9% on the `htjmin` grid.
- Sample cross sections agree with their integrations (pulls −0.7 to +0.5).

## 4. Arbitrary EFT points
**(a) Can vibegraph write the per-event polynomial?** No [D]. The CLI writes one weight per `launch` block of the
reweight card (`--reweight-card`; `--reweight-couplings` and `--reweight-exact` change only how they are computed).
In the library the polynomial path forms, per event and subprocess, the K × K Gram matrix R of the amplitudes at K
parameter nodes (`vibegraph-lib/src/reweight/engine.rs`, `BoundSub.gram`, private), from which |M(P)|² = u(P)ᵀ R u(P)
for any point P, but it is not exposed or written. Its size for our 23 coefficients [M: `-v` log of
`--reweight-couplings` with all 23, `S/cost/poly50.log`; and `S/tools/monomials.py`, which reproduces the counts]:

| subprocess | amplitude monomials K | R (K(K+1)/2 numbers) | monomials of the weight polynomial |
|---|---|---|---|
| gg | 108 | 5 886 | 1 980 |
| qq̄ (u-type) | 532 | 141 778 | 35 980 |
| all 23 coefficients | 676 | | 58 064 |

The structure: production with at most one insertion (19 coefficients enter it: C_tG Re and Im, 14 four-quark, and
C_tW Re and Im and C_HQ(3) through ttZ/ttγ), each top decay with at most one (7 coefficients). Per event this would be
0.5 MB (qq̄, float32): not practical; writing it would also need a change of vibegraph's code. CPU of that path for
the 86 hypotheses (532 amplitude evaluations per qq̄ event): 0.271 s per inclusive event, 7 minutes and 1.46 GB of
setup per job, against 0.199 s for the exact path [M: §3].

**(b) Hypotheses needed** [M: `S/tools/monomials.py`]:
- Exact polynomial: 58 063 hypotheses (one per monomial beyond the SM term, generic points).
- Second-order truncation (SM, 23 linear, 276 quadratic including all cross terms): 299 numbers per event. They
  cannot be read off 299 generic points, because the higher terms alias into them. Per-pair diagonal scans fix them
  exactly: the 66 single-coefficient values of the production card plus 2 × (joint amplitude degree) values on the
  diagonal of each of the 253 pairs, 1 026, together 1 092 hypotheses. Terms with three or more distinct
  coefficients (56 684 of the 58 064) stay unknown; they enter at third order and above.
- Cost of 1 092 exact hypotheses: 1.4–3.2 s per written event on a worker, at the measured 1.3–2.9 ms per
  hypothesis and event (§3.2) [I: linear in the hypotheses; run a card of 1 092]. LHE: 44 B raw and 5.4 B gzipped per hypothesis and event [M: §3], so 48 kB raw and 5.9 kB gzipped
  per event; 4.4 kB as float32 ratios; 299 stored coefficients after the fit, 1.2 kB per event as float32.

**(c) Test** [M: `S/tools/arbitrary.py`; 500 events with the 86 production hypotheses plus four, `S/cost/local_arb500`]:

| point | reconstruction | gg events (457): max \|r − exact\| | qq̄ events (43): max (rms) | mean ratio qq̄: exact / reconstructed |
|---|---|---|---|---|
| C_tG = 0.7, C_Qq(1,8) = −0.4 | single-coefficient polynomials only | 8×10⁻⁸ | 1.5×10⁻² (4.5×10⁻³) | 0.81932 / 0.81650 |
| same | plus the mixed term from the diagonal (±1) | 8×10⁻⁸ | 6×10⁻⁸ | 0.81932 / 0.81932 |
| C_tW = 0.6, C_tG = −0.5 | single-coefficient polynomials only | 0.10 (0.030) | 0.044 (0.024) | 0.9139 / 0.9359 |
| same | plus the mixed second-order term (the card's diagonal pair) | 0.021 (0.0024) | 0.0054 (0.0018) | 0.9139 / 0.9126 |

- C_tG and C_Qq(1,8) enter production only, once each: the weight is exactly quadratic, so the diagonal makes the
  reconstruction exact. Without it qq̄ events are wrong by up to 1.5% (C_Qq(1,8) does not act in gg).
- C_tW and C_tG: C_tW also acts in both decays, so the weight has C_tG·C_tW², C_tG·C_tW³, … terms that no line or
  diagonal of the card fixes. With the stored diagonal the event-level error is 0.2% rms, up to 2%; the mean is off
  by −0.04% (gg) and −0.14% (qq̄).
- So the production card reproduces arbitrary points exactly only for pairs of production-only coefficients
  whose diagonal it stores (it stores four pairs). Everything else needs more hypotheses (b).

## 5. Reproduction
Environments: vibegraph binary `vpolgen/tools/bin/vibegraph`; dev Python
(`/uscms/home/srothman/nobackup/mambaforge/envs/dev/bin/python3`, `PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol`)
for `cpoddNull.py` and the `S/tools` analysis scripts; LCG_109 (`S/tools/lcg.sh`) for LHAPDF, MadGraph and lheTruth in jobs.
- Grids: `S/tools/integrate_job.sh` via `S/grids/integrate.jdl` (cards in `S/grids/{syst,qqfull,qqew}`).
- Samples: `S/tools/submit_gen.py <tag> <grid> <card> <seed0> <jobs> <nevents>` writes the jdl; job
  `S/tools/gen_job.sh` (generate, gzip, `lheTruth.py`); records in `S/runs/` (and the pilots in `S/runs/inclA`,
  `S/runs/qqA`).
- CP-odd test: `cpoddNull.py <sums.npz> <records>`; `cpoddNull.py --report <sums.npz> --group NAME=REGEX`;
  `S/tools/ewcompare.py S/runs/all_sums.npz 0.005537 qqEW <groups>`; `S/tools/ggcompare.py S/runs/all_sums.npz`;
  planted defect `S/tools/plant.py 15 4 <records>`.
- Systematics: `S/tools/systcheck.py <lhe> <N> [--shift 1]`, `S/tools/mgsyst.sh <in> <out>`,
  `S/tools/mgcompare.py <out>`.
- Arbitrary points: `S/cost/reweight_arb_full.dat`, `S/tools/arbitrary.py`; counts `S/tools/monomials.py`.
- Cost: `S/tools/bench_job.sh` via `S/cost/bench.jdl`, and `S/tools/bench2_job.sh` (paired seeds) via
  `S/cost/bench2.jdl`; submit with `condor_submit` from `S/cost`. The systematics check `--x-record` takes x from
  `<pdfrwt>`.
- Cost follow-up:
  - Plans: `S/cost/fu/plan*.txt`, run by `S/tools/benchplan_job.sh`. `S/tools/submit_plan.py <tag> <plan> <inputs>`
    writes `S/cost/fu/<tag>.jdl`; outputs are in `S/cost/fu/out/`.
  - Login-node references: `S/cost/login/`.
  - Grids:
    - `S/grids/build_np0`: inclusive, `NP=0`;
    - `S/grids/build_cutnp0`: `htjmin`, `NP=0`, converged;
    - `S/grids/build_ctgr`: ctGRe-only restriction at ctGRe = 1; `gridc` is converged.
  - Integration jobs: `S/tools/integrate2_job.sh` via `S/grids/integrate{2,3,4}.jdl`.
  - Restriction check: `smeft_lhe_rw.py` on `S/grids/build_ctgr/ctg200.lhe` with `rw_ctg1.dat`.

## 6. Batch use and files
LPC condor (schedds lpcschedd4/5, node cmswn2269 excluded), CPU time from the condor logs [M]:

| item | jobs | CPU-h |
|---|---|---|
| integrations (`syst`, `qqfull`, `qqew`; 4 cores each) | 3 | 0.94 |
| inclusive CP-odd sample `inclA` (pilot 3001, then 3002–3024) | 24 | 18.24 |
| qq̄-only CP-odd sample `qqA` (pilot 4001, then 4002–4015) | 15 | 6.20 |
| electroweak-only sample `qqEW` | 2 | 0.42 |
| cost bench 1 | 1 | 1.20 |
| cost bench 2 (paired seeds) | 1 | 0.62 |
| cost follow-up: two `htjmin` EFT-model integrations, stopped after 12 minutes (4 cores; wall-time bound) | 2 | ≤ 1.67 |
| cost follow-up: SM-model grid, benches C1, P1a, P1b, P2 | 5 | 1.28 |
| **total** | 53 | **≤ 30.6** of the 35 allowed |

Local runs on the login node were short tests only (at most a few minutes each: 20–1 000 events, the systematics
recomputations, the MadGraph systematics module on 2 000 events in 10 s). The cost follow-up adds:
- three `NP=0` or restricted-model integrations of 18–162 s;
- one at ctGRe = 1 with the full model, 3 iterations in 119 s;
- generations of up to 4 000 events, the longest 247 s;
- the standalone on 300 and 200 events. No EOS writes. Part 1 (decay angles on 3M
events) was dropped by the user before anything was submitted.

Kept (NFS scratch `S`, 250 MB): the compact records (`S/runs/*_lhe.npz`), the moment sums and reports
(`S/runs/{old,new,ew,all}_sums.npz`, `S/cpodd/old940k.npz`, `*_report.txt`, `ewcompare.txt`, `ggcompare.txt`), the
grids (`S/grids/`), the bench logs and the three systematics LHE files (`S/cost/bench_out/bench/syst_*.lhe.gz`,
5 MB together), and the small local test files (`S/cost/local_*`). Large intermediate LHE files were deleted. The
repository gained `analysis/studies/vpol/cpoddNull.py` and its line in `analysis/README.md`.
