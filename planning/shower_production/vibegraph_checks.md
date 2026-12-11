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
- **Cost** (§3; one LPC worker, Xeon E5-2670 v3; per inclusive l+jets event): 0.10 s without weights, 0.20 s with
  the 86 hypotheses of the production card (exact; the polynomial path is slower, 0.27 s, plus 7 minutes and 1.4 GB
  of setup per job), +0.003 s for the 211 PDF/scale weights [M]. Per event with pT(W_had) > 180 GeV: 1.3 s
  inclusive (7.3% pass) and 2.7 s with the 86 hypotheses; with `htjmin = 180` on the existing, hand-stopped grid
  0.6–0.9 s and 1.3 s (80% pass, but an unweighting efficiency of 0.25–0.5% against 2.6% inclusive), a gain of only
  1.5–2× [M]. The reweighting cost grows with the sampling trials, not with the written events, so the cut's low
  efficiency costs the weights too [M]. A converged `htjmin` grid is needed before a production estimate [I].
  N_eff/N = 0.990–0.993 from repeated records [M]. LHE per event: 1.8 kB without weights (0.41 kB gzipped),
  5.6 kB (0.87) with the 86 hypotheses, 10.1 kB (1.8) with the 211 PDF/scale weights, 14.0 kB (2.4) with both [M].
- **Fit to be the single generator?** For the weights, yes: PDF/scale weights are MadGraph-identical, the EFT
  weights are MadGraph-identical per event and the CP-odd test is clean once the electroweak physics is included.
  What remains unverified: the decay angles at MadSpin's precision (±0.0002; vibegraph has ±0.0008), the binned W⁺
  numbers flagged in the journal (2026-12-10), cross terms of the EFT polynomial beyond the stored pairs, the
  showering of vibegraph files at production scale (only 1000 Pythia and 200 Herwig events so far, `design_inputs.md`
  §4.2), and the Herwig normalisation (σ must come from outside).

## Contents
1. [PDF, scale and α_s weights](#1-pdf-scale-and-α_s-weights)
2. [CP-odd linear null test](#2-cp-odd-linear-null-test)
3. [Cost table](#3-cost-table)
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

## 3. Cost table
**Setup** [M: bench jobs `S/cost/bench.jdl` and `S/cost/bench2.jdl`, both on an Intel Xeon E5-2670 v3 (2.3 GHz) LPC
worker, one core, `-j 1`; logs in `S/cost/bench_out/bench/` and `S/cost/bench2_out/bench2/`]. Grids: the production
grid (NNPDF2.3 LO, `incl`), its NNPDF3.1 copy with `use_syst` (`syst`), and the `htjmin = 180` grid of
`design_inputs.md` §4.2 (`cut`; integration stopped by hand at 0.33%, no stored maxima, so every run scans them).
CPU is user time. The second bench runs each configuration twice with the same seed, without and with the weights:
the two runs draw the same events (identical trial counts), so their difference is the cost of the weights alone,
and two event counts separate the per-event cost from the fixed setup.

**What sets the cost** [M]: per sampling trial, not per written event. Generation without weights costs 2.4 ms per
trial (`incl`: 38.8 trials per event, efficiency 2.6%) plus 34 s per job. The 86 exact hypotheses add 2.6 ms per
trial plus 33 s per job; this one model, fitted on the inclusive pair, predicts the cut grid's paired difference
(198 trials per event) to 7%, and the first bench's two reweighted runs (other seeds) to 2% and 13%. A per-event model fails by a factor
4.7. vibegraph's code reweights only accepted points (`vibegraph-lib/src/generate/source.rs`, the reweighter is
called when an accepted point is labelled) [D], so the per-trial cost is not the ratios themselves [I]. A candidate:
with a reweight card the integrand runs on the EFT model's evaluators (memory 360 → 610 MB). The 4-hypothesis card,
which moves only two coefficients, adds far less (43 s on the same 1 500 events, against 187 s). Test: one hypothesis
that moves all 23 coefficients against the 86.

| configuration (inclusive grid unless named) | CPU per event | setup per job | memory | LHE per event, raw / gzip |
|---|---|---|---|---|
| no weights | 0.096 s (0.111 s in the first bench) | 34 s | 0.36 GB | 1.81 / 0.41 kB |
| 4 CP-odd hypotheses, exact (the CP-odd samples) | 0.10–0.13 s; 0.142 s in the production jobs (mixed nodes, gzip and `lheTruth.py` included) | | 0.43 GB | 1.99 / 0.44 kB |
| 86 hypotheses, exact | 0.199 s | 67 s | 0.61 GB | 5.56 / 0.87 kB |
| 86 hypotheses, polynomial (`--reweight-couplings`, all 23) | 0.271 s | 7 min | 1.46 GB | 5.57 / 0.87 kB |
| 211 PDF/scale weights (`syst` grid) | +0.0029 s | | 0.49 GB | 10.1 / 1.84 kB |
| 211 PDF/scale weights and 86 hypotheses (`syst`, 300 events) | 0.56 s at 300 events, setup included | | 0.75 GB | 14.0 / 2.36 kB |
| `cut`, no weights | 0.52–0.72 s (198–407 trials per event) | 34–67 s | 0.36 GB | 1.81 / 0.41 kB |
| `cut`, 86 hypotheses, exact | 1.0 s (198 trials per event) | 67 s | 0.61 GB | 5.57 / 0.88 kB |

**Per event with pT(W_had) > 180 GeV** (the analysis region): inclusively 7.30% of the events pass (MadSpin
inclusive sample, `design_inputs.md` §4.2; 7.2 ± 0.6% in the bench's 2 000 vibegraph events); with `htjmin = 180`
80.3 ± 1.0% (1 500 events, `cut_nw_1500`), consistent with σ_cut/σ_incl = 9.1% and 7.3/9.1 = 80%.

| | inclusive | `htjmin = 180` (current grid) |
|---|---|---|
| no weights | 1.3 s | 0.65–0.90 s |
| 86 hypotheses, exact | 2.7 s | 1.3 s |
| 86 hypotheses and 211 PDF/scale weights | 2.8 s [I: adding the measured 0.003 s] | 1.3 s [I] |

- The cut grid's unweighting efficiency varies between runs (0.24%, 0.35%, 0.50%; 0.76% in the 500-event run of
  `design_inputs.md`) because each run scans its own maxima on an unconverged grid. Inclusive runs read stored
  maxima and stay at 2.4–2.6%. A converged `htjmin` grid with stored maxima should give several times the current
  gain [I: integrate to the production target, then measure the efficiency].
- Relative to `design_inputs.md` §4.2 (54 ms per inclusive event, 233 ms per cut event, both on the login node), this
  worker is about 1.8× slower on the inclusive grid; production nodes vary.

**Unweighting quality** [M]: repeated records (strategy `quota`) are 0.31% of the inclusive production sample
(465k events, N_eff/N = 0.990, largest group 16 copies) and 0.23% of the qq̄ sample (N_eff/N = 0.993); 0.1–0.7% in the
bench runs. The sample cross sections agree with the integrations (pulls −0.4 to +0.5 without weights).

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
- Cost of 1 092 exact hypotheses: about 1.3 s per inclusive event, if the measured 0.103 s for 86 scales with the
  number of hypotheses (1.2 ms per hypothesis and event) [I: §3 shows that part of the 86's cost does not; run a
  card of 1 092]. LHE: 44 B raw and 5.4 B gzipped per hypothesis and event [M: §3], so 48 kB raw and 5.9 kB gzipped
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
| **total** | 46 | **27.6** of the 35 allowed |

Local runs on the login node were short tests only (at most a few minutes each: 20–1 000 events, the systematics
recomputations, the MadGraph systematics module on 2 000 events in 10 s). No EOS writes. Part 1 (decay angles on 3M
events) was dropped by the user before anything was submitted.

Kept (NFS scratch `S`, 250 MB): the compact records (`S/runs/*_lhe.npz`), the moment sums and reports
(`S/runs/{old,new,ew,all}_sums.npz`, `S/cpodd/old940k.npz`, `*_report.txt`, `ewcompare.txt`, `ggcompare.txt`), the
grids (`S/grids/`), the bench logs and the three systematics LHE files (`S/cost/bench_out/bench/syst_*.lhe.gz`,
5 MB together), and the small local test files (`S/cost/local_*`). Large intermediate LHE files were deleted. The
repository gained `analysis/studies/vpol/cpoddNull.py` and its line in `analysis/README.md`.
