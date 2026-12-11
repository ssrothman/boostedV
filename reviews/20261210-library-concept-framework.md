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
Status: open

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

## 2. `run.py --lumi` is silently ignored with `--files` and `--fileset`, yet the output records the luminosity
Severity: minor
Status: open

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

## 3. Boson-jet truth match accepts a jet near (η, φ) = (0, 0) when there is no hadronic boson (`GenHadV_found` false)
Severity: minor
Status: open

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

## 4. `joint.debiasedInformation` and `joint.ratioTemplateReplicas` have no known-answer test
Severity: minor
Status: open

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
