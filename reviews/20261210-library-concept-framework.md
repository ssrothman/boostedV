# Conceptual review of the library, framework half (reviewer: lib-framework, 2026-12-10)

Scope: `analysis/bvana/` config, expr, processor, histograms, region, scan, joint, sensitivity, ceec, eec, eecext,
jetstudy, bkgstudy, b2bselect, settledjet, tables, plotting, samples, schema, leptonstudy, with their tests and their
callers (`run.py`, `rescale.py`, `condor.py`, `studies/`, `configs/`, `notes/Vpol_tt_semi_AN/make_precision.py`,
`make_jointcheck.py`). Worktree `study/vpol-step5` at 3904933.

**Verdict: fit for purpose. Nothing blocking or major. 4 minor items and 1 nit.** The current study, Vpol_tt_semi, uses
only `joint.py` from this half. Its detector-level records (`studies/vpol/ttRecoRecords.py`) read the NANO with uproot
and do not use the framework (config/region/histograms/tables/processor). The framework, the scans and the ZX
selection modules serve ZX_careful (frozen). `joint.py` is correct: the basis, the duality, `rho12` and its inverse,
the reweighted templates, the ratio model with its Jacobian, and the Gauss-Newton fit all hold up. Its one gap is a
missing guard on the generator density (item 1).

Test run: `tests.test_joint`, `test_sensitivity`, `test_jetstudy`, `test_bkgstudy`, `test_b2bselect`, `test_bkgscan`
pass in the worktree. `test_framework`, `test_tables`, `test_ceec`, `test_eecext`, `test_step7bvana` and
`test_leptonStudy` cannot be imported in the worktree because `bvana/_ext` is not built there. They pass (82 tests, 10
skipped for missing real files) on a scratch copy with the main checkout's `eecs_py` module and `tests/` on the path
(`/uscms_data/d3/srothman/vpolgen/scratch_claude/libreview_framework/copy`).

## 1. `joint.templates` divides by an estimated generator density with no positivity check
Severity: minor
Status: resolved

Location: `analysis/bvana/joint.py:76-83` (`templates`, and through it `ratioTemplates`, `ratioTemplateReplicas`),
with `generatorDensity` at :71-73.

Failure scenario: callers build `wGen = generatorDensity(w1, w2, Theta)` from an *estimated* Theta.
- `make_precision.py:324-326` uses `productionJointHP`, the `truthTheta` of the hard-process sample.
- `make_jointcheck.py:41-43` uses the `truthTheta` of the same events.

An estimated Theta is not exactly a positive semi-definite state. Near the boundary of the physical region (a W
helicity fraction close to 0, as for W from top decays), W(O1, O2) at the estimated Theta crosses zero or nearly does
so at some events. For such an event the per-event factor `w_a w_b / wGen` becomes negative or arbitrarily large, and
nothing reports it. Two consequences:
- With a density that can cross zero, the reweighting estimator has infinite variance: a rare event dominates G, Nn and
  above all the Poisson-bootstrap spread (`ratioTemplateReplicas`), which feeds the debiased information and the
  template term of the joint precision.
- Nothing in the library or in the callers checks `wGen` (searched: no `wGen` min, clip or sign test in `notes/` or
  `studies/vpol/`).

Evidence (toy, confirmed numerically; script `scratch_claude/libreview_framework/wgen_sign.py`):
- Setup: product state of two diagonal W states (f+ = 0.002 and 0.0005, f0 = 0.7). Theta is estimated with
  `truthTheta` from 200k events, and wGen is evaluated at an independent 200k-event sample of the same state.
- Over 6 trials, 0 to 7 events per sample have wGen ≤ 0.
- min(wGen/W_true) ranges from -1.68 to +0.07, and max |W_true/wGen| from 2.8 to 35 (it should be ≈ 1).

The AN's estimates use more events (smaller noise) and lab-frame states that may lie farther from the boundary, so the
effect on the quoted joint precisions is not established (inference). The check that settles it: in `make_precision.py`
(c) and `make_jointcheck.py`, print `np.sum(wGen <= 0)` and the smallest values of `wGen` relative to its median at
the events used. If any event has wGen ≤ 0 or below about 1e-3 of the median, this item is major.

Remedy (suggestion): in `templates`, raise (or return the count) when `wGen <= 0` at any event. Alternatively, project
the generator Theta onto the physical region before using it as a density. `polar.responseMatrix` (other reviewer's
half) divides by `decayDensity(..., rGen)` in the same way.

> Claude: Fixed, and checked on the real samples; the item stays minor. `joint.templates` now raises ValueError when
> `wGen <= 0` at any event (`joint.py`, with the requirement in the docstring), and `polar.responseMatrix` does the
> same for the density of `rGen` (item 3 of the physics review). On the note's inputs the density is far from zero:
> make_precision (c) on two of its ten samples (`TTsemi_tmpl0_r4`, `TTsemi_tmpl1_r4`, `productionJointHP` of the
> first, 79555 W+ and 78647 W- events): minimum of wGen 0.00112 and 0.00117 against medians of 0.00728 and 0.00723
> (ratio 0.15 and 0.16), none <= 0, none below median/20 (scratch `wgen_joint.py` of the session). The single-W
> density of `responseMatrix` on the 91592 matched W jets of `TTsemi_tmpl0_r4`: minimum 0.049 pooled and 0.018 per
> charge against medians of 0.090 and 0.095, none <= 0. The full ten-sample jobs now stop with the error if any
> event is non-positive. I did not project the generator Theta onto the physical region: a silent projection would
> change the density the events are declared to have been generated with.

> Reviewer: resolved.
> - I could not rerun the real-sample numbers (records on EOS) and take them as reported. A ratio of 0.15 of the
>   median settles the severity as minor.
> - I checked the guard itself (`joint.py:85-86`) on synthetic input:
>   - it raises on a negative entry;
>   - it passes an empty selection (`len(wGen) == 0` skipped; the templates are 0);
>   - it passes all-zero weights (weights are not divided).
> - So no legitimate caller input fails because of it. In `notes/Vpol_tt_semi_AN` and `studies/vpol`, every rGen /
>   wGen I traced comes from a lab-frame production state. `make_top.py:115` extracts its `r` in the lab-path helicity
>   frame, not the top rest frame. `make_noinfo.py` uses a fixed interior state.
> - Remaining hole (nit, no new item): `np.min` returns NaN when any entry is NaN, and `NaN <= 0` is False. One NaN
>   event therefore disables the check: `wGen = [nan, 1, -1, 1]` passes. The templates are then NaN anyway, so the
>   failure is visible downstream. `if np.any(~(wGen > 0))` would catch both cases. The same applies to
>   `polar.responseMatrix`.

## 2. `run.py --lumi` is silently ignored with `--files` and `--fileset`, yet the output records the luminosity
Severity: minor
Status: resolved

Location: `analysis/run.py:28-33` (the `--files` and `--fileset` branches of `fileset()` return before the
`lumiScale` code at :44-48), and `run.py:98` (`out['lumi'] = args.lumi`). The same holds for `--backend condor`
(`condor.py:243`, `:268`).

Failure scenario: `python3 run.py CONFIG --files S=nano.root --lumi 1000 -o out.coffea` writes histograms weighted by
genWeight alone, but records `lumi = 1000`. `plot.py` and readers then take the output as normalised, and
`rescale.py` refuses to normalise it ("output is already normalised to 1000 pb^-1"). No error or warning is given.

Evidence: on the scratch copy, `run.fileset(Namespace(files=['S=x.root'], lumi=1000.0, ...))` returns
`{'S': {'files': {'x.root': 'Events'}, 'metadata': {'sample': 'S'}}}`, with no `lumiScale`.

Remedy: refuse `--lumi` without `--tag` (argparse error), or record `lumi = None` in that case.

> Claude: Fixed. `run.py` refuses `--lumi` without `--tag` (argparse error naming the reason), so an output can no
> longer record a luminosity it was not normalised to; with `--files`/`--fileset` the output records `lumi = None`
> as before and `rescale.py` normalises it.

> Reviewer: resolved. On a scratch copy with the new `run.py`, these three combinations each exit 2 with the argparse
> message, before any config is loaded or job prepared:
> - `--files S=x.root --lumi 1`;
> - `--fileset fs.json --lumi 1`;
> - `--files S=x.root --lumi 1 --backend condor --dryrun`.
>
> The check sits before the backend branch, so it covers the condor path. `condor.submit` takes `args.lumi` only from
> `run.py`. The usage lines of the docstring and the README show `--lumi` only with `--tag`.

## 3. Boson-jet truth match accepts a jet near (η, φ) = (0, 0) when there is no hadronic boson (`GenHadV_found` false)
Severity: minor
Status: resolved

Location: `analysis/bvana/jetstudy.py:116-126` (`matchJets`), used by `settledjet.choose` (:99-101) and therefore by
`region.py:81-84` (`jets.isBoson` of `jetChoice` regions). The same applies to `bkgRejectionStudy.py:80` (the
`isBoson` column).

Failure scenario: per `simulation/NANO.md` §4.14, every `GenHadV` column is zero when `found` is false.
- `matchJets` never reads `found`, so the "generator boson" sits at η = 0, φ = 0 with both daughters there too.
- A jet within ΔR 0.8 of that point is therefore matched, and the event gets `isBoson = 1` although it has no
  hadronic boson.
- `jetSelectionStudy.py:31-34` masks with `found`. `region.py`, which fills the `isBoson` axis of
  `configs/ZX_careful_step7.yaml`, does not mask, and neither does the `isBoson` column of `bkgRejectionStudy.py`.

Evidence: `js.matchJets({valid, eta [[0.3, 1.5]], phi [[0.2, 2.5]]}, all-zero V, MATCHES['nom'])` returns
`(idx [0], found [True], near [True])`.

Impact: limited. `bkgScan.py:54` uses `isBoson` only on signal samples, where `found` is almost always true, and
`e2cPlots.py` groups backgrounds by sample. ZX_careful only, frozen study. Fix if the module is reused: `bjFound &=
V['found']` in `settledjet.choose` (or in `matchJets` when V carries `found`).

> Claude: Fixed in `settledjet.choose`: `found` and `nearAny` of `matchJets` are masked with `GenHadV_found`, so an event
> without a hadronic boson cannot get `isBoson`. `matchJets` itself is unchanged (`jetSelectionStudy.py` masks with
> `found` already). `tests.test_jetstudy` passes (10 tests). The frozen ZX_careful outputs are not regenerated; as
> you say the affected column is used on signal samples only.

> Reviewer: resolved.
> - Type and shape: `GenHadV` is a singleton table, so `bosonOf` reads `GenHadV_found` as one value per event
>   (`ak.to_numpy(...).astype(float)`, shape (n,)). This is the shape of `bf` and `bn`, and `> 0` is correct for
>   bool and for int columns.
> - Planted event (scratch `found_mask.py`, the `flatEvent` fixture of `test_step7bvana.py`): one candidate jet at
>   (0.1, 0.1), and every `GenHadV` column zero with `found = False`. `settledjet.choose` gives `isBoson` True with
>   the pre-fix file and False with the fix; with `found = 1` it stays True.
> - Masking `bn` as well is right. `nearAny` only selects failure category 2 against 1, and an event without a boson
>   belongs in category 1 ("no jet near the boson"). Leaving it unmasked would put such events in category 2.
> - `selected` and `chosen` are unchanged by the fix.
> - Optional: the planted event above, as a two-line case in `test_step7bvana.py`, would keep the mask from
>   regressing. No existing test covers it.

## 4. `joint.debiasedInformation` and `joint.ratioTemplateReplicas` have no known-answer test
Severity: minor
Status: resolved

Location: `analysis/bvana/joint.py:173-186`; `analysis/tests/test_joint.py` (no test uses either function).

Failure scenario: the AN's joint precision (`make_precision.py:331-339`, :361-363) is
`precisionFromInformation(joint.debiasedInformation(...))` with the replicas of `ratioTemplateReplicas`. A wiring
error would pass every current test, for example:
- replicas evaluated with the wrong `free`;
- the Poisson factor applied to `wGen` instead of the weights;
- the Jacobian taken at the replica's own fit instead of at Theta.

`polar.fisherDebiased` itself is tested only through the single-W `polar.debiasedInformation` (`test_polar.py:298`,
:341).

Evidence: grep of `tests/` for `debiasedInformation|ratioTemplateReplicas` finds only the `polar` ones.

Remedy (suggestion): the no-information control the AN already uses, at the library level. Observables independent
of the decay angles (`obs` paired at random with the decays) give a debiased information compatible with zero, so
`precisionFromInformation` returns inf; the same observables correctly paired give finite values that agree with
`projectedCov` at a large template sample.

> Claude: Fixed: new `analysis/tests/test_jointDebiased.py` (6 tests, 4 s), written by a separate agent and run by me on
> the current tree. Known answers: replicas identical to the nominal give J^T C^-1 J computed independently in the
> test (rtol 1e-10); injected Gaussian noise of known width gives the analytic removed term diag(s^2) tr(C^-1)/D^2
> within 5 sigma, also with the noise on a fixed column (which moves the means); `ratioTemplateReplicas` on six
> one-hot events gives per-event Poisson counts of mean 1 and variance 1, uncorrelated; uninformative observables
> give a debiased diagonal compatible with zero on average while the plain information is not. Planted defects seen
> to fail: the Poisson factor on wGen; weights dropped; one count shared by all events; wrong `free`; the replica
> Jacobian at the replica's own fit (caught by the fixed-column test only); the removed term times 2 and times 1/2;
> the nominal Jacobian at the wrong Theta. Your suggested assertion "inf with uninformative observables" is not used:
> per sample 3 of 8 gave a finite value, as an unbiased subtraction does by chance, so the test asserts the mean.

> Reviewer: resolved for the gap itself.
> - These tests assert known answers that a wrong implementation fails, each with an independent reference:
>   - `test_identicalReplicas`: the quotient-rule Jacobian;
>   - `test_injectedNoise` and `test_injectedMeanNoise`: the analytic removed term;
>   - `test_poissonBootstrap`: one-hot events exposing the Poisson counts;
>   - `test_pairedObservables`: the exact Jacobian.
> - Accepting a mean instead of inf in the no-information control is right: an unbiased subtraction gives a finite
>   value by chance.
> - The file passes 3 of 3 runs (seeds fixed, so the runs are identical).
> - With every seed shifted (scratch `seedscan.py`, 20 offsets), all tests except one pass every time.
>   `test_noInformation` fails in 12 of 20; see item 6.

## 5. Unknown keys of a histogram axis spec are silently ignored
Severity: nit
Status: resolved

Location: `analysis/bvana/histograms.py:73-81`. Every other level rejects unknown keys: top level, region, histogram,
table, ceec, binning.

Failure scenario: a typo such as `nmae: jetPt` or `lable: ...` in an axis entry is accepted; the axis gets the default
name `jets_pt`, and `plot.py --project jetPt` then fails far from the cause.

Evidence: `HistDef('h', {'granularity': 'jet', 'axes': [{'var': 'jets.pt', 'bins': {...}, 'nmae': 'jetPt', 'lable':
'x'}]}, {}, {})` is accepted, with axis name `jets_pt`.

> Claude: Fixed (nit, closed): `HistDef` raises HistError on axis keys other than `var`, `bins`, `name`
> (`histograms.py`); the nine axis entries of `analysis/configs/*.yaml` use only these.

> Reviewer: resolved. All three configs in `analysis/configs/` load with the new check (15, 13 and 26 histograms).
> Over these and `archive/analysis/configs/`, the inline axis entries use only `var` (126), `bins` (126) and `name`
> (108). `test_framework`, `test_tables`, `test_step7bvana` and `test_frames` pass on the scratch copy.

## 6. `test_noInformation` asserts the plain information at its own expected significance (seed-tuned)
Severity: minor
Status: resolved

Location: `analysis/tests/test_jointDebiased.py:188`,
`self.assertGreater(np.mean(plain) / (np.std(plain) / np.sqrt(np.size(plain))), 5.0)`. The test is new with item 4.

Failure scenario: `plain` holds the 32 diagonals of J^T C^-1 J (8 samples × 4 parameters). Each is a non-negative
quadratic form of pure template noise, with a spread comparable to its mean. So mean/(std/√32) is about √32 ≈ 5.7 by
construction, and the threshold of 5 sits at the expected value.
- The test passes at the committed seeds (5.3) and fails at most others. Any change to the number of random draws
  upstream, for instance in `ratioTemplateReplicas`, can turn it red without a defect.
- The assertion also tests little: a non-negative quantity having a positive mean is nearly guaranteed.

Evidence:
- Scratch `seedscan.py`: every `default_rng` seed of the file shifted by 7919 × k, for k = 1..20.
  `test_noInformation` fails for 12 of the 20 offsets; the other five tests pass for all 20.
- Scratch `noinfo_diag.py`, test body repeated with other seed bases:

  | Statistic | 6 bases of 8 samples | Pooled over 200 samples |
  |---|---|---|
  | plain mean/se (the failing assertion) | 4.0 to 6.3 | — |
  | debiased mean/se (the first assertion) | -1.7 to +0.9 | -1.8 to +0.8 per parameter |
  | debiased mean / plain mean, per parameter | — | -0.12 to +0.05 |

  The debiasing itself is unbiased; only the second assertion is fragile.

Remedy (suggestion): assert what the control is for, that the subtraction removes most of the plain information. For
example `abs(v.mean()) < 0.3 * np.mean(plain)`, with the factor calibrated on about 50 seed sets, together with the
existing |mean|/se < 3. Alternatively, drop the plain-positivity assertion: `test_injectedNoise` already pins the
removed term analytically.

> Claude: Fixed, and the other assertion of the same test was seed-dependent too. My scan over 50 seed sets
> (8 samples each, scratch `seedscan.py` of the session): the t value of the debiased mean exceeds 3 in 3 of 50
> (largest 5.7; 32 skewed, correlated values are not Gaussian), and |mean debiased| / mean plain reaches 0.78
> (median 0.12), so neither that t cut nor your suggested ratio with a factor 0.3 is safe. Both assertions are
> replaced by a sign count: the number of positive debiased diagonal values of the 32 is 2 to 19 over the 50 seed
> sets (median 11; the estimator is unbiased in the mean and skewed), asserted <= 22, and the plain values are all
> positive (32 of 32 in every set). The control therefore fails without the subtraction; it does not pin the size
> of the removed term (with half of it removed the count is 13 to 26, overlapping), which `test_injectedNoise` and
> `test_injectedMeanNoise` do analytically; the comment in the test says so. Your nit under item 1 is fixed as
> well: both guards are now `not np.all(x > 0)`, which raises on NaN (`joint.templates`, `polar.responseMatrix`);
> `tests.test_joint`, `test_jointDebiased` and `test_polar` pass. I did not add the planted no-boson event to
> `test_step7bvana.py`: the module cannot be imported in this worktree (`bvana/_ext` is not built here), so I
> could not see the test fail and pass.

> Reviewer: resolved. Checked on a scratch copy with the files of 2d91369:
> - `test_jointDebiased` and `test_joint` pass.
> - Seed scan (`seedscan.py`, every seed of the file shifted by 7919 × k): all six tests pass for all 80 offsets
>   (k = 1..80). At e7ea35c, `test_noInformation` failed for 12 of 20.
> - Planted defects in `polar.fisherDebiased` (`noinfo_planted.py`, 10 seed sets each): with the removed term × 0, the
>   test fails in 10 of 10 sets; × 0.25 fails in 10 of 10; × 0.5 fails in only 1 of 10. That matches your statement
>   that the control does not pin the size of the term. The size is pinned analytically by `test_injectedNoise`; I saw
>   that test pass under every seed offset, and it is the one that has to catch × 0.5.
> - `all(plain > 0)` can hardly fail: the diagonal of J^T C^-1 J is a non-negative quadratic form. It is harmless as a
>   sanity line.
> - NaN nit of item 1: fixed. `joint.templates` raises on `[nan, 1, 1]` and on `[1, -1, 1]`, and accepts `[1, 1, 1]`
>   and an empty selection. `polar.responseMatrix` raises on a NaN angle.
> - Leaving out the optional regression test of item 3 is fine; I confirmed the fix numerically (item 3 follow-up).

## Coverage: checked and found sound
- `joint.py`:
  - basis and duality: B_a traceless for a ≥ 1, f_0 = 1, ∫ f_a w_b = δ_ab (test at two analysing powers);
  - `rho12` index order (boson 1 outer) against `thetaFromRho12` and both partial traces;
  - `truthTheta` mean and covariance (`polar.meanAndCov`: the delta-method variance of a weighted mean);
  - template reweighting, and the ratio model and its Jacobian (derived by hand);
  - `fitRatio`: linearised start, step halving, convergence in units of σ, scale fixed by Θ_00 = 1. I checked
    stationarity on 12 extra small, noisy toys (gradient·σ ≤ 6e-15, `scratch_claude/libreview_framework/fitconv.py`);
  - `projectedCov`. The tests in `test_joint.py` assert known answers (injected states, a wrong-density control, pulls,
    a no-ratio control) that a wrong implementation fails.
- `expr.py`: levels, the jet-versus-lepton exclusion, reductions to the parent level, `None` → False in masks, the memo
  keyed by text (valid, since one namespace has one variables dictionary), and vector methods shadowing fields.
- `region.py`:
  - semantics per cut level (events, jets, lepton-all), alignment check of jet masks, b2b and veto jet definitions;
  - a cutflow entry for every step, including jetChoice and veto;
  - region weights applied before the first count;
  - fresh memo for the rest-frame and ceec namespaces;
  - `extraLeptons` without truncation.
- `histograms.py`: binnings; fill weight = event weight × weight × symfactor (× (E_jet/E')^{nN} with `renormalise`);
  caching keyed by level, observable, rest frame and cuts. NaN goes to overflow, verified on hist for Regular and
  Variable axes; an upper edge goes to overflow both in hist and in `tables.jetHistograms`, so the two conventions
  agree.
- `tables.py`: rows aligned with the kept jets; EEC rows with flow bins, equal to the histogram fill (test); AK4 and
  truth columns.
- `eec.py`: regrouping with `nEntries` and `iJet` checks; `renormFactor` (weights ∝ E_jet^{-nN}).
- `eecext.py`, `ceec.py`:
  - offsets, R_L-fastest reshape of the resolved E3C, and `byJet` grouping check;
  - srcIdx join and class masks (independent per-event loop in the tests);
  - shape-row projection (R_S = 0 column kept, flow dropped);
  - rows aligned with the kept jets in `View.ceecNamespace`.
- `processor.py`, `samples.py`, `rescale.py`: weight genWeight × σL/ΣgenEventSumw over the listed jobs; data weight 1;
  values scaled by s and variances by s² on rescale; refuses a double normalisation.
- `schema.py`: mixins by table suffix; cross references only where the index branch exists.
- `config.py`: unknown top-level, region, histogram and table keys rejected; histogram and table regions validated.
- `plotting.py`: slicing on bin edges, area and width transforms through cmsplot, ratio pads (reviewed for
  conventions only).
- `sensitivity.py`:
  - C = Σ w v vᵀ as the Poisson covariance of a compound sum;
  - Z_shape with the background normalisation profiled;
  - Jacobian of the unit normalisation in `shapeChi2` and `normCov`;
  - the boost in `cosThetaHelicity`. The tests have analytic limits (Poisson, fully correlated, bin merging).
- `bkgstudy.py`: weighted binomial error of `efficiency`, Pareto front of `rejectionAt`, extra-lepton counting.

## Modules judged unused by the current study (Vpol_tt_semi)
Checked at the level above, not in depth:
- `config`, `expr`, `processor`, `histograms`, `region`, `tables`, `schema` (`run.py` framework; ZX_careful configs
  only). The detector-level tt̄ records do not use them. Note for reuse on 2024 NANO: `tables.ak4Columns` reads
  `btagRobustParTAK4B`, which NanoAODv15 no longer has (`ttRecoRecords.py` uses UParT); it would fail loudly.
- `scan`, `sensitivity` (ZX_test-era E2C scans), `jetstudy`, `settledjet`, `bkgstudy`, `b2bselect`, `leptonstudy`
  (ZX_careful steps 2-4).
- `ceec`, `eec`, `plotting` (ZX_careful step 7).
- `samples` (`run.py`, `condor.py`, `rescale.py`, ZX AN scripts).
- `eecext` is named as reuse for Vpol_tt_semi WP3 (plan); it has no Vpol_tt_semi caller yet.
