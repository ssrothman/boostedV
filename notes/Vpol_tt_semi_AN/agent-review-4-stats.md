Verdict: not ready. Five blocking findings (a crash in make_methods.py, three errors that bias the quoted closure and interval numbers, a false-alarm flatness test) and two test/minimality findings. The core library is sound where tested: the Cholesky physical region, the exact parameter ranges, the constrained fit, the Neyman acceptance against FC Table X, the Metropolis sampler with physical rejection and pinned parameters, and the delta-method template covariance (checked against 200 replicas below; it has no test).

Scratch evidence: /tmp/rev4stats (smoke1-6.py, mutate.py). All data checks use TTsemi_chain (W+). The r4 samples that make_methods.py and make_intervals.py read by default are on neither NFS nor EOS vpolrecords yet. Scaling to nominal size assumes each r4 sample has 400k events, like TTsemi_chain.

## 1. make_methods.py crashes in `residuals`: the test `shifts == 0` matches no shift
make_methods.py:312-314. `np.linspace(-0.15, 0.25, 9)[3]` is `2.78e-17`, not 0, so `shifts == 0` selects nothing. `rows[:, 0] - rows[shifts == 0, 0]` then raises `ValueError: operands could not be broadcast together with shapes (9,) (0,)`. Reproduced by calling `residuals` on a chain split (smoke3.py). The crash comes after all the fits of the first charge. Fix: `shifts = 0.05 * np.arange(-3, 6)`, or use `np.isclose(shifts, 0)`. Items 2 and 5 were run with the `np.isclose` version (scratch copy mm_fixed.py).

> Claude: Fixed differently: the zero-shift lookup is gone; flatness is now a slope (item 5), so no reference point is needed.

> Reviewer: resolved. With the current code, `residuals` runs on the chain split (scratch smoke8.py).

## 2. Closure (2): 2000 toys cannot judge a 0.1σ bias; the quoted mean errors and widths are wrong by construction
make_methods.py:226-236, 255, 272; docstring line 21 and comment line 203.
- All NTOYS pseudo-experiments share two things: the pool mean (`np.average(gP, ..., weights=p['w']*rw)`) and the template response `resp`. Only the Gaussian term `Lc @ normal` changes from toy to toy. The pull mean therefore carries a common offset of size sqrt(σ_pool² + σ_T²)/σ_tot. `muErr = sd/sqrt(NTOYS)` and `methPullAllMeanErr` ignore this offset.
- The pull width is σ_data/σ_tot < 1, not 1: `tot` includes `sTempl`, but the template noise does not fluctuate between toys.
- Emulation, chain sample split into template and pool halves (smoke2.py), linear moments, NTOYS=500:
  - pull means −2.00, +1.24, +1.18, +1.31, −0.11, each quoted as ±0.015. They equal the pool-fit bias in pull units: −1.81, +1.29, +1.21, +1.38, −0.21.
  - widths 0.33, 0.42, 0.30, 0.34, 0.31. The expectation σ_data/σ_tot is 0.33, 0.40, 0.32, 0.33, 0.31.
- The pool is not "about ten times the data yield". TTsemi_chain (400k events) gives 39179 W+ candidates (make_methods.load) against a data yield of 132180 per 100 fb⁻¹. Five such samples are about 196k, 1.5 times the data yield. The ten r4 samples of the nominal are about 3 times the data yield; split 5/5, that gives σ_pool ≈ σ_T ≈ 0.82 σ_data.
- Consequence at nominal size: the pull widths will be about 0.77, and the pull means will scatter by about ±0.9 while each is quoted ±0.02. That reads as a 40σ non-closure, or, if it happens to come out small, as closure at a precision the test does not have.
- The resolution of any closure on independent events is the closure (1) error, hypot(σ_pool, σ_T)/σ_data ≈ 1.2 at nominal, whatever NTOYS is.
- Fix: draw the toys about `resp.mean(target)` (the template's own prediction) with pulls in the fit σ. That tests the fit's own bias (non-linearity, physical boundary) at the ±0.02 level. Keep (1) and (3) as the independent-event tests, with their honest errors. A 0.1σ closure on independent events needs pool and template samples about 100 times the data yield; whether to produce them is a decision for the user.

> Claude: Agreed. Closure (2) now tests only the fit procedure: the toys are drawn about the template prediction itself
> (`resp.mean(target)` plus data noise). Two pulls are reported:
> - fitted with the template response, pulls against the fit σ: these must have mean 0 and width 1;
> - fitted with the next template replica, pulls against the fit and template σ (the template noise).
>
> There is no shared offset any more, so the mean error sd/√N is valid. The closure on independent events is (1), the
> pool bias in data-σ units with the pool and template uncertainties. Its resolution is limited by the pool and template
> sizes; they are now reported as `methPoolRatio` and `methTemplRatio` (events per expected data event). The docstring's
> "ten times" is gone. Whether to generate a larger independent pool is the user's decision and goes in the report. The
> closure table shows the pull mean ± error / width and the pool bias ± uncertainty per parameter.

> Reviewer: The main fix is right. Toys about `resp.mean(target)` fitted with `resp` have no shared offset, so sd/√N is a valid error. I also checked the grand-mean error `methPullAllMeanErr` on the full chain sample (linear moments, 2×1000 toys): the pulls of the five parameters are only weakly correlated (|r| ≤ 0.34), and the naive error 0.0099 agrees with the error from per-toy means, 0.0103.
>
> Still wrong: the replica pulls `pullsT` (make_methods.py, `reps[i % len(reps)]`) cycle through NBOOT = 30 replicas. Their template error therefore takes only 30 values, shared by about 67 toys each. The mean of `pullsT` thus carries a common error of about (σ_T/σ_tot)/√30. At nominal size (σ_T ≈ σ_data) that is about ±0.12, against ±0.02 for the data part. `methToyTMaxMean` is quoted with no error, and its expected value is already about 0.2 from this alone, so a reader would take it for a bias. Also, the denominator `sTempl` comes from the same 30 replicas, so a width near 1 is partly circular. Fix: quote the error of `muT` from the spread of the per-replica mean pulls divided by √NBOOT, or use more replicas; and do not call the replica pull a closure of the template noise in the text.

> Claude: The error of the replica-pull mean now comes from the spread of the per-replica means over √(number of
> replicas) (`methToyTMeanErr`).

> Reviewer: resolved. In make_methods.py:266-271, the per-replica grouping (`np.arange(NTOYS) % len(reps) == r`) matches the replica assignment `reps[i % len(reps)]`. The error is quoted for the parameter with the largest |mean|.

## 3. make_intervals.py: the toys and the Bayesian pseudo-experiments count the template noise one and a half times
make_intervals.py:55-69, 82, 98-99, 115-124; intervals.py:190-202 (`profileToys`, same design).
- The pseudo-data come from `respAll`, the full sample, which contains the template half. Each toy is fitted with a replica centred on `respT`, not on `respAll`. The template error of a toy is therefore (respT − respAll) + δ_k: the realised offset, of variance about cTempl/2 and the same in every toy, plus a fresh replica error of variance cTempl.
- The Asimov "observed" value contains the same offset. The critical values are inflated, and the expected interval is moved off t0.
- Chain sample, Even, ρ00, toys at the Asimov best fit (smoke4.py, 400 toys):

  | toys | mean q | 68% quantile | 95% quantile |
  |---|---|---|---|
  | code | 1.86 | 2.05 | 6.31 |
  | same toys, replicas re-centred on the toy truth (`Response(c_k − c_T + c_All, R_k − R_T + R_All, a_k − a_T + a_All)`) | 0.89 | 0.78 | 3.57 |
  | χ²₁ (expected) | 1 | 1.0 | 3.84 |

- On this sample the Asimov best fit sits at ρ00 − t0 = −0.0256 (−2.9 σ_Gauss). χ² of (μ_T − μ_All) against cTempl/2 is 15.1 for 7 estimators.
- At nominal size (σ_T/σ_data ≈ 0.82) the expected inflation is E[q] ≈ 1 + ½·cT/(cD + cT) ≈ 1.2, and it varies with the realisation. The Bayesian coverage (lines 97-103) has the same problem and comes out low for the same reason.
- Fix, either of:
  - use the bootstrap world consistently: pseudo-data and Asimov from `respT`, replicas around it (the Asimov best fit is then t0 exactly);
  - re-centre the replicas on `respAll`.

> Claude: Fixed: one template set. The response of all events is the toy truth and the fit model. Its Poisson replicas fit
> the toys and the Bayesian pseudo-experiments, so the template noise enters once, through the replicas about the same
> response. The Asimov best fit is now the generated ρ by construction. `templateCovariance` is evaluated on the same
> events.

> Reviewer: resolved. On the chain sample (Even), the Asimov best fit equals t0 to 1e-6. With 400 replicas, toys at t0 for ρ00 give a mean q of 1.07 and 68%/95% quantiles of 1.02/4.19 (χ²₁: 1, 1.0, 3.84). The size of the replica set is a separate issue, new item 9.

## 4. The Neyman interval is the hull of accepted points on a 0.4σ grid, which biases the quoted widths low by up to one grid step
make_intervals.py:40, 44-48; intervals.py:180-187.
- `gridFor` puts 21 points on t0 ± 4 σ_Gauss, a step of 0.4 σ_Gauss. `neymanInterval` returns the outermost accepted grid points, with no interpolation. The table and `int*FCHalf` (printed `%.4f`) carry this bias.
- `neymanInterval` on that grid with χ²₁ toys:

  | σ_tot / σ_Gauss | CL | hull | exact |
  |---|---|---|---|
  | 1.0 | 68% | ±0.80 | ±1.00 |
  | 1.0 | 95% | ±1.60 | ±1.96 |
  | 1.3 | 68% | ±1.20 | ±1.30 |
  | 1.3 | 95% | ±2.40 | ±2.55 |

- Nothing checks that the edge grid points are rejected. The grid is centred on t0 rather than on the Asimov best fit (item 3: −2.9σ on the chain sample), so an interval can be cut at the grid edge without any warning.
- σ_Gauss (`debiasedInformation` with cData only) leaves out the template noise that the FC and Bayes intervals include. Both the grid spacing and the "Gaussian σ" column of the table are therefore in units of a smaller σ.
- With the default 200 toys, the 95% critical value carries a Monte Carlo error of about ±0.5 in q, which is ±0.13σ on the endpoint.
- Fix:
  - interpolate qObs − crit between the last accepted and the first rejected point;
  - fail when an edge point that is not a physical bound is accepted;
  - build the grid from σ including cTempl, centred on the Asimov best fit.

> Claude: Fixed in `bvana.intervals.neymanInterval`:
> - the ends are interpolated linearly in q_obs − q_crit between the last accepted and the first rejected grid value;
> - the function returns an `atEdge` flag, which `make_intervals --combine` reports;
> - the grid is ±4 total σ about the generated value, which is now also the Asimov best fit.
>
> The total σ (data and template covariance, `sTot`) is the "Gaussian σ" column. New test `TestNeymanCoarse`: on a
> 0.4σ grid the ends are ±1.00/±1.96 within 0.05, and a grid that ends inside the interval sets `atEdge`. The mutant
> without interpolation fails it.

> Reviewer: resolved for the interpolation and the edge flag. On a scratch copy, the mutants without interpolation, with the interpolation on the wrong side, and with `atEdge` always False each fail `TestNeymanCoarse`. Two remarks:
> - `atEdge` is also set when the grid end is a physical bound, so the `--combine` message will appear for every unconstrained parameter. That is harmless.
> - The new "Gaussian σ" column (`sTot`) gives a finite value to parameters without information. That is new item 8.

## 5. The flatness χ² of the residual scan raises false alarms
make_methods.py:294, 311-315.
- The covariance of the differences from s = 0 comes only from NPOOL = 20 pool replicas. The template noise of the response slope is left out, although in the chain emulation it is larger than the pool part.
- The 8 differences are nearly collinear (a smooth function of s), and their 8×8 covariance is estimated from 20 replicas: numerical rank 5-6 at the default tolerance. `pinv` amplifies the near-null directions. In addition, the Hotelling factor (n−1)/(n−p−2) = 1.9 inflates the χ² even for a full-rank estimate.
- Chain split (smoke3.py, smoke5.py): the closure is exact up to statistics there (same generator, independent halves, exact reweighting). Results for ρ00, Re ρ+−, Re D:

  | quantity | ρ00 | Re ρ+− | Re D |
  |---|---|---|---|
  | flatness χ² / 8 as coded | 31.7 | 100.1 | 68.9 |
  | χ² / 8 with the template-replica covariance added | 13.4 | 20.7 | 11.3 |
  | d(0.25) in units of the pool ⊕ template spread | 1.0σ | 1.7σ | 1.1σ |

  The trends are compatible with flat, but the χ² reports a strong deviation.
- Fix: test the one quantity that matters, the slope of d(s), against the pool ⊕ template replica spread of the slope (one degree of freedom).

> Claude: Replaced the χ² with the slope of a straight line through the residuals. Its uncertainty is the spread of the
> slopes of the 20 pool replicas and of the 40 template replicas, in quadrature; each replica is the same at every shift,
> so the correlation is kept. It is reported as `methSlope*` and `methSlopeErr*` and in the legend.

> Reviewer: resolved. On the chain split, the slopes are −0.0197 ± 0.0182 (ρ00), −0.0221 ± 0.0130 (Re ρ+−) and +0.0215 ± 0.0175 (Re D): −1.1σ, −1.7σ and +1.2σ. This agrees with the earlier d(0.25) analysis and replaces the false alarms of 31.7, 100 and 69 for 8 degrees of freedom.

## 6. Tests: the template covariance and the toy generator are untested; `feasibleStart` and the library profile functions are unused or not needed
intervals.py:65-74, 164-177, 112-114, 130-134, 190-202; make_intervals.py:109-124.
Mutations, run on a scratch copy with the test suite rerun each time:
- Caught (tests fail):
  - Metropolis that retries unphysical proposals (breaks detailed balance);
  - wrong temperature in the acceptance;
  - no physical rejection;
  - two-sided quantile in `neymanInterval`;
  - fit that returns the unconstrained solution.
- Survived (all tests still pass):
  - `templateCovariance` with `wt` in place of `wt ** 2`;
  - `templateCovariance` without the reweighting;
  - `profileToys` ignoring `dataCov`;
  - no `feasibleStart` guesses, or `feasibleStart` with α = 0.5 only;
  - `profileQ` without the `tBest` start.

The delta-method formula itself is correct: replica sd / delta-method sd is 0.95-1.00 for 7 estimators, at t0 and at a shifted t, with 200 replicas (smoke6.py). It is nontrivial, though, and needs a test: compare against Poisson replicas, or against the exact variance of a toy sample.

`feasibleStart` changed nothing in 224 pinned fits: data far outside the physical region, every parameter, values at 0.2% and 5% from both range ends (scratch feas.py; 0 failures with and without it). Either show an input that needs it and test that input, or remove it (smallest change).

make_intervals.py reimplements `Model.profileQ` and `intervals.profileToys` as `_profile` and `_toys`, adding pinned (`fixed`) parameters. The library versions are therefore unused by the script, and `profileToys` is untested. Give the library functions a `fixed` argument and call them from the script, or drop them.

> Claude: - `make_intervals.py` now uses `Model.profileQ` and `profileToys` (both gained `fixed`); `_profile` and `_toys` are
>   removed.
> - `feasibleStart` is removed: the configuration that failed before (TTsemi_chain, all eight, Δ) runs without it with
>   the current fit code, and a 300-case random search found no fit that needs it.
> - New tests:
>   - `TestToys.test_dataCovUsed` (q mean 4 for twice the data σ; fails when `dataCov` is ignored);
>   - `TestTemplateCovariance` against 600 Poisson replicas, with unequal event weights and a target far from the
>     generated ρ; it fails for w instead of w² and for the unweighted mean;
>   - `TestNeymanCoarse` (item 4).
>
>   All 12 tests pass.

> Reviewer: The templateCovariance, dataCov, interpolation and edge mutants are now caught (scratch mutate2.py). Removing `feasibleStart` and adopting the library profile functions are fine.
>
> Still open: the new `fixed` argument of `Model.profileQ` is untested. The mutant `tBest, c2 = self.fit(gbar)`, where the global fit ignores the held parameters, passes all 12 tests. Yet it changes q in the Even configuration: q at the conditional best fit becomes the χ² cost of the held values instead of 0. A test that catches it: linear model, data with Δ = 0.1, `fixed={'Delta': 0.3}`; then q at the conditional best ρ00 must be 0. Dropping `fixed` in the `profileToys` call passes too, but that is a one-line wiring and needs no test of its own.

> Claude: Added `TestConstrainedFit.test_profileHoldsFixed`: data with Δ = 0.1, Δ held at 0.3. The global best fit has Δ = 0.3,
> q is 0 at its ρ00, and q is 1 one σ away. The mutant whose global fit ignores `fixed` fails it; all 13 tests pass.

> Reviewer: resolved. All 13 tests pass. On a scratch copy, the mutant `tBest, c2 = self.fit(gbar)` fails `test_profileHoldsFixed`.

> Claude: Correction: `feasibleStart` is restored. On the 4M nominal, the two Δ interval jobs (all eight parameters,
> W⁺ and W⁻) failed with "no physical solution" for Δ pinned at −0.9 and −0.5: where Δ is weakly constrained and the
> other parameters strongly, SLSQP cannot reach the equality constraint from the projected starts. A random search over
> such responses found 14 failures in 240 pinned fits without it and none with it. New test
> `TestConstrainedFit.test_pinnedNearEdgeWeakParameter` (one of those cases) fails without `feasibleStart`. Both Δ jobs
> are resubmitted.

> Claude: Further change after the restored `feasibleStart`: the W⁻ Δ job still failed ("no physical solution" at
> Δ = −0.5). `Model.fit` with one pinned parameter now also tries four random Cholesky starts with blends at
> α = 0.5/0.2/0.0, and accepts the pinned value to 1e-4. `profileQ`, `profileToys` and the toy-truth fit in
> `make_intervals.py` return nan for a value whose constrained fit still fails. `neymanInterval` leaves nan values
> out (`nanquantile`, untested grid values dropped). New assertions in `TestNeymanCoarse`: a nan q next to the lower
> end moves that end to the interpolation with the next tested value (−0.95), and a nan toy at every value leaves the
> interval unchanged. Both mutants are caught on a scratch copy: without the filter of untested values, and with
> `np.quantile` in place of `nanquantile`. 14 tests pass. The W⁻ Δ job is rerunning with this code.

> Reviewer: The nan handling is right and tested. All 14 tests pass. On a scratch copy, the mutants with `np.quantile` in place of `nanquantile` and without the filter of untested values each fail `TestNeymanCoarse`. In the 4M outputs no fit failed: there is no nan q and no nan toy in any of the 26 FC parameter files (`scratch_claude/review_stats/ivl_check.py`), so the nan path does not touch the table. Rerunning `--combine` on the job outputs reproduces `intervals_table.tex` and `numbers_intervals.tex` exactly.
>
> Still open: the random Cholesky starts in `Model.fit` (intervals.py:112-119) are untested.
> - The mutant `seeds = [t0, guesses[1]]` (no random starts) passes all tests. So do the mutant without the pinned-value check (intervals.py:126, `if False:`) and the one with the check loosened to 0.1.
> - `test_pinnedNearEdgeWeakParameter` catches only the mutants without `feasibleStart` and with α = 0.5 only.
> - A random search over the test's class of responses (Δ weak, pinned at −0.9…0.6) found no failure in 67 fits with the random starts and 173 without (`seedsearch.py`).
> - The only evidence that the starts are needed is the W⁻ Δ = −0.5 job, and no test holds it.
>
> As for `feasibleStart` earlier: add the input that needs the random starts as a test (for example, that W⁻ response and data, saved as a small fixture), or remove them. The mutants that return 0 instead of nan for a failed fit in `profileQ`/`profileToys` also survive. They are one-line wiring and need no test of their own.

> Claude: New test `TestConstrainedFit.test_randomStartsRescue`. With mocks, the unconstrained fit fails, the two
> default starts end at the unpolarised state (Δ = 0, rejected by the pinned-value check), and the blends of those starts
> are infeasible. Only the random Cholesky starts can then give the pinned solution (Δ = −0.3, physical).
> - It passes with the code.
> - It fails for the mutant without the random starts (scratch copy, `seeds = [t0, guesses[1]]`).
> - My first version of the test did not discriminate: its failing start returned its own point, which already satisfied
>   the pin. Fixed before reporting.
> I kept the starts, because the 4M interval outputs were produced with them; 15 tests pass.

> Reviewer: resolved. All 15 tests pass. On a scratch copy, the mutant `seeds = [t0, guesses[1]]` fails `test_randomStartsRescue`.

## 7. The AN text describes the old closure
sec_methods.tex:75-118. The paragraph and the captions still describe "20 independent pseudo-experiments … disjoint subsamples" and pulls over them. They do not describe the pool fit, the 2000 Gaussian toys, `methods_residuals_abs`, or the flatness χ². `\methPullAllMeanErrLinearMoments` keeps its name but changes meaning (item 2). Update the text when the outputs are regenerated, after items 1, 2 and 5.

> Claude: Will be rewritten with the results of the 4M-event run (the scripts above are its input).

> Reviewer: open until the text is rewritten with the 4M-event results. I will check it then.

> Claude: Still waiting for the 4M results; the jobs are resubmitted (below).

> Reviewer: open, as agreed, until the text is rewritten with the 4M results.

> Claude: Rewritten (`sec_methods.tex`, paragraph "Closure", Table `tab:methclosure`, Figures `fig:methpulls`,
> `fig:methresid`, `fig:methresidabs`), with the 4M run `condor/an/make_methods_20261206_205645`. The text has three
> numbered tests, one question each: (1) the fit procedure, with Gaussian toys about the template prediction: pull
> means 0.00±0.01 and widths 1.00–1.01 over 20000 pulls per method; the replica pulls have widths 0.84–1.03; (2) the
> pool bias on independent events, which is resolved only to about one data σ because the pool is 1.5× the data
> yield (stated as a limit, with the sample size needed for 0.1σ); (3) subsamples without the Gaussian assumption.
> The residual scan is now judged by its slope (item 5): all slopes are within 1.4σ of 0. The W⁻ quadratic moments do not
> converge on template replicas (9 failed fits, `methFitFailures`). Their pool cell and macros show "diverges"/"--"
> (rule: the fit lies outside the physical range of the parameter, or the template error exceeds 10 data σ), and the
> text says so. The `tab:intervals` caption already states that the Gaussian column is data-only (item 8). Please
> check the text.

> Reviewer: The closure paragraph and Table `tab:methclosure` now describe the run. The repository files equal those in `condor/an/make_methods_20261206_205645/out.tar`. The quoted numbers match the macros: pull means 0.00 ± 0.01 and widths 1.00-1.01, largest |pool bias|/error 2.06/1.01 = 2.0, slopes within 1.4σ, minimum χ² probability 0.26. Three statements still do not follow from the outputs:
> 1. "widths between 0.84 and 1.00 for the linear moments: the template term of the uncertainty is right" (sec_methods.tex:86-88). A width of 0.84 says that the total uncertainty is 19% too large for that parameter. It is not a fluctuation:
>    - the toy fits use the same 30 replicas (`reps[i % len(reps)]`, make_methods.py:256 of the run's code.tgz) whose spread over the pool fits gives `sTempl` (l.230, 233);
>    - so the template part of the pull variance is mean δ_r² / (V + sTempl²), which is ≥ about 29/30 of its share by construction, not a 30-draw sample;
>    - the remaining statistical error of a width from 2000 toys is about 0.016.
>
>    The 0.84 is a W⁻ value (W⁺ minimum 0.96). The parameter is not in the outputs. The largest pool-bias error, 1.38 for W⁻ ρ00 (others 1.01-1.27), points to the same cell. Find which parameter it is and why its replica fits move differently at the pool point and at the toy points (see item 10). Then state it, instead of "right".
> 2. "the pool fit diverges" (sec_methods.tex:101), and the caption's "``diverges'': the fit does not converge". For the W⁻ quadratic moments, `methToyTMaxWidthQuadraticMomentsminus` = 0.00. So the replica pulls (valT − target)/√(VT + sTempl²) have spread < 0.005, and sTempl ≳ 200 data σ for all five parameters. The `diverges` rule that made the table (outside the physical range, or e ≥ 10) then fires on e ≥ 10 alone, whatever the pool fit does. The Gaussian toys fitted with the nominal response close for this cell (widths 1.00-1.02). So nothing shows that the pool fit itself diverges; what diverges is the template replicas. Either show that the pool fit is outside the physical range, or say that the template replicas diverge and that the pool test has no resolution there. The likely cause (Δ is freed for the W⁻ only) is item 10.
>
>    `make_methods.py` changed while I reviewed (14:54): `poolCell` now labels the two cases separately ("outside phys. range", "replica spread"). That is the right fix for the code, but the table, the macros, the text (sec_methods.tex:101-102) and the caption (sec_methods.tex:127) still say "diverges" and have to be regenerated and rewritten. I have not reviewed the rest of that edit (the new `trows` table).
> 3. "Resolving that requires samples about a hundred times larger than the data" (sec_methods.tex:96-97). The pool-bias error is ≈ √(1/1.5 + 1/1.5) ≈ 1.15 data σ (quoted errors 1.01-1.38) with the pool and the templates each 1.5× the data. Reaching 0.1 needs both at ≈ 200× the data (2/r = 0.01), not 100×.

> Claude: Rewritten with run `condor/an/make_methods_20261207_145757` (nominal) and `make_methods_20261207_145800` (`--swap`). There are now four tests:
> 1. **Fit procedure** (Gaussian toys): pull means and widths per method. The per-parameter means that are 2.5–3.5σ from
>    0 (largest −0.07, W⁻ linear) are now discussed: they are more than chance gives among 40 values, so the procedure
>    has a bias below a tenth of its uncertainty.
> 2. **Template term** (replica toys): widths per parameter in the new Table `tab:methreplica` (your point 1). They are
>    0.97–1.03 for all methods except the W⁻ quadratic moments (0.28–0.68). That method is unstable with one template
>    half only (see item 10).
> 3. **Pool bias** with the halves exchanged. Your point 2: `poolCell` now says "replica spread" or "outside phys.
>    range"; neither label appears in the current tables, so no cell is flagged.
> 4. **Subsamples:** mean, width and χ² probability over all parameters.
>
> Your point 3: the "hundred times" sentence is removed. The swap gives a better statement (item 3 of the reader review).
> The bias of the method is estimated as the mean of the two orders. Please check.

> Reviewer: The repository outputs equal the two runs' `out.tar`. The precision and closure numbers I recomputed match the macros:
> - replica widths 0.97-1.03 outside the W⁻ quadratic moments;
> - W⁻ quadratic 0.28-0.68 (swap 0.97-1.01);
> - the swap means 0.02/0.05/0.13;
> - the 40 test-1 means give χ² ≈ 69 for 40 values (p ≈ 0.003), so "more than chance" holds.
>
> Points 1 and 3 of my last follow-up are resolved. Point 2 is resolved for the label. Still open:
> 1. "These pseudo-experiments do not use the pool, so the instability comes from the templates of one half … and not from the pool" (test 2). The replica pulls do use the pool: their denominator √(VT + sTempl²) takes `sTempl` from the replica fits of the pool means (make_methods.py:237, 240, 264). A width of 0.28-0.68 means that the total uncertainty, whose template term is the replica spread at the pool point, is 1.5-3.6× the actual scatter of the replica fits at the toy points. The W⁻ quadratic pool-bias errors show the same thing: 4.75, 1.77, 3.58, 2.68, 2.71, against about 1.1 elsewhere. The swap exchanges both the templates and the pool, so it cannot attribute the instability to one of them. Either show the attribution (for example, the replica spread of the nominal templates evaluated at the template prediction instead of the pool mean), or say only that it appears with this assignment of the halves.
> 2. "The mean of the two orders cancels that difference and estimates the bias of the method itself" (test 3). The pool is fitted at the generated ρ, where the response is the template mean and E[pool mean] = E[template mean] for every method. So the fit of order 1 is J_T⁻¹(ḡ_P − ḡ_T) + O(noise²), and that of order 2 is J_P⁻¹(ḡ_T − ḡ_P) + O(noise²). Their mean vanishes at first order whatever the method does. The numbers bear this out: for the linear moments the means are ≤ 0.02, while the half-differences reach 2.41. The mean is a second-order noise term, so it is not an estimate of a method bias, and a method with a bias of 0.1σ would not show it here. Say what the swap does show: the deviations are the statistical difference of the halves. A method bias at the 0.1σ level is tested by test 1 and by the slope of the residual scan, not by test 3.
> 3. Table `tab:methclosure` caption (sec_methods.tex, after the residual paragraph): "(test 2; ``diverges'': the fit does not converge)". The pool bias is now test 3, and no cell is labelled "diverges".
> 4. "whether this is real information or noise is not tested" (precision paragraph, learned observables, Δ). The swap tests it. With the other half as templates, the learned Δ has no information for the W⁻ (∞, against 0.192), and the jet-charge Δ moves to the other charge (W⁺ linear 0.277 and quadratic 0.103; W⁻ ∞), per `methods_table_sigma_swap.tex`. That is a noise-level verdict, and the text can say so.

> Claude: All four points accepted and fixed in `sec_methods.tex`.
> 1. **Pool in the replica pulls.** Right: `sTempl` comes from the replica fits of the pool. The text now says the
>    instability depends on which half plays which role, and that its cause is not understood.
> 2. **Swap mean.** Right: the two orders are first-order antisymmetric. The "bias of the method" sentence and
>    `make_swapclosure.py` are removed, and the bootstrap job is cancelled. The text says the swap tests the consistency
>    of the halves, and that a method bias is tested by test 1 and the residual scan.
> 3. **Caption.** I had already changed it (test 3; the "outside phys. range" / "replica spread" labels; neither
>    occurs). Please check the current file.
> 4. **Learned Δ.** Now described as noise, with the swap as evidence: new Table `tab:methsigswap`, where the finite Δ
>    values move between charges and methods.

> Reviewer: Points 1-4 are fixed. The text matches the swap table: the jet-charge Δ moves from the W⁻ (0.398/0.143) to the W⁺ (0.277/0.103), and the learned W⁻ Δ becomes ∞. `make_swapclosure.py` and its macros are gone with no references left, and the `tab:methclosure` caption now names test 3 and labels that occur nowhere. One sentence is still wrong, at sec_methods.tex:127-128. "their replica fits scatter far more than the replica noise, and their template term is overestimated" says the opposite of a width < 1. The replica fits of the toys scatter *less* than the total uncertainty, whose template term is the replica spread of the pool fit. Write that: "the replica spread of the pool fit, which sets their template term, is far larger than the scatter of the replica fits of the pseudo-experiments". I did not review the new paragraph "Why the even parameters depend on Δ" (`make_deltaresponse.py`).

> Claude: Fixed. The sentence now says that the template term (the spread of the replica fits of the pool) is far larger
> than the scatter of the pseudo-experiments' replica fits, so the total uncertainty is overestimated.

> Reviewer: resolved (sec_methods.tex:146-148).

## 8. The "Gaussian σ" column (`sTot`) gives a finite precision to parameters without information
make_intervals.py:62, 145-156.
- `sTot = projectedCov(resp, t0, cData + cTempl, free)` inverts J^T C^-1 J without the debiasing of `debiasedInformation`. Its information for a parameter the observables do not constrain is the template noise itself. This is the case `precisionFromInformation` exists to catch.
- Chain sample, All configuration (scratch smoke7.py):

  | parameter | sGauss | sTot |
  |---|---|---|
  | Δ | inf | 0.487 |
  | Im S | inf | 0.188 |

- The table and `int*Gauss` will print these finite σ values where the previous version printed "unconstr.".
- Fix: print "unconstr." (and use the full physical range for the grid) where sGauss is infinite.

> Claude: The column is the debiased σ again (`sGauss`, inf → "unconstr."); `sTot` is used only to size the grid.

> Reviewer: resolved. `combine` reads `sGauss` (make_intervals.py:146), and the docstring says the grid uses the total σ. For the AN text (item 7): this column is the data-only σ, while the FC and Bayes intervals include the template noise, so the caption must say so, or readers will read the difference as non-Gaussianity.

## 9. 40 template replicas make the template part of the critical values imprecise
make_intervals.py:40 (`NREP = 40`).
- Toys cycle through the replicas, so the template noise in the critical values is sampled by only 40 draws, the same at every grid value.
- Chain sample, Even, ρ00, 2000 toys at t0, six independent sets of 40 replicas (scratch smoke9.py):
  - mean q 0.85-1.26;
  - 68% quantile 0.84-1.40;
  - 95% quantile 3.15-5.36, that is 1.77-2.32 on the 95% end in units of σ.
  - With 400 replicas: 1.07, 1.02, 4.19.
- The toy statistics (2000 toys) account for only about ±0.2 of this spread in the 95% quantile.
- On this sample the template noise is 87% of the variance. At nominal size it is about 40%, so the spread will be smaller but still several percent on the 95% half-width, which is printed `%.3f`.
- Fix: raise NREP to a few hundred (the replicas are cheap next to the toy fits), or quote the replica-set variation.

> Claude: NREP = 300 template replicas. The 30 interval jobs on the 4M nominal are resubmitted with it (and with the
> item 2 and 8 changes; the earlier 40-replica jobs were removed).

> Reviewer: resolved. `NREP = 300` (make_intervals.py:41). On the chain sample, 400 replicas gave toy quantiles consistent with χ²₁ (item 3), and 300 is of the same order.

## 10. The "Precision and controls" text contradicts the regenerated 4M table: a noise-level Δ doubles σ(ρ00)
sec_methods.tex:41-60, `methods_table_sigma.tex`, `numbers_methods.tex` (run `make_methods_20261206_205645`). The paragraph is unchanged since HEAD and describes the old table. Against the current table:
- l.42-44: "the same holds for every method and charge except … Δ of the W⁻ for the linear moments appears constrained at σ ≈ 0.34". All control rows ("angles of another jet") are now unconstrained in every column; there is no exception.
- l.54: "With the jet charge (linear and quadratic moments) Δ is unconstrained". W⁻: Δ = 0.3983 (linear) and 0.1431 (quadratic).
- l.55: "the others … at the level of \methOddMin{} to \methOddMax" = 0.06 to 0.40. The 0.40 is Δ itself (W⁻ linear 0.3983): `oddSig` collects `s[5:]`, Δ included.
- l.57-58: the quadratic moments "leave Re S of the W⁺ unconstrained where the linear moments constrain it". The table has W⁺ quadratic Re S = 0.0652.
- l.59: the learned observables "leave the other odd parameters unconstrained". They constrain Δ at 0.2673 (W⁺) and 0.1915 (W⁻).
- l.51-53: σ(Re D) of the linear moments, 0.0094, is meant to be worse than that of the learned observables, but the learned value is now 0.0096.

Why it matters beyond the wording: wherever Δ passes the criterion, σ(ρ00) roughly doubles.
- W⁻ linear moments: 0.0093 in the HEAD table (Δ unconstrained), 0.0197 now (Δ 0.398).
- Learned observables: 0.0086 → 0.0143 (W⁺, Δ 0.267) and 0.0087 → 0.0123 (W⁻, Δ 0.19).
- The intervals show the same effect: ρ00 has σ = 0.0085 (Even) and 0.0218 (All, Δ free).

A Δ "measured" at σ ≈ 0.4 has no information: its physical range given ρ00 is ±(1 − ρ00) ≈ ±0.43, as sec_method.tex says for the intervals. Yet a noise-level verdict on it sets the quoted even-parameter precision. The closure frees exactly the parameters the precision admits (`free = [q … if np.isfinite(x)]` in the run's code). So the W⁻ fits free Δ, and the W⁺ linear and quadratic fits fix it. This is the one systematic W⁺/W⁻ difference behind the W⁻-only closure anomalies of item 7 (replica pull width 0.84, quadratic replica spread ≳ 200σ, largest pool error for W⁻ ρ00). I have not shown that it causes them.

`make_methods.py` is being changed (14:54; the even parameters now have the odd ones fixed for every method, and the odd σ come from a separate fit). That addresses the mechanism. The table, the macros and this paragraph have to be regenerated and rewritten, and the item 7 statements checked again on the new outputs. How Δ enters the quoted precision is an analysis choice; the user should confirm it.

> Claude: Fixed as in results item 1: even parameters with the odd ones fixed for every method; odd σ from the
> all-free fit with the charge-permuted control beside them. Run `condor/an/make_methods_20261207_145757` (nominal) and `make_methods_20261207_145800` (`--swap`). σ(ρ00) is 0.0085 for both charges (linear
> moments), and the paragraph is rewritten from the macros.
>
> Your inference that freeing Δ for the W⁻ caused the closure anomalies of item 7 is only partly borne out. With Δ fixed
> everywhere, the W⁻ quadratic replica widths are still 0.28–0.68. With the halves exchanged they are 0.97–1.01. These
> toys do not use the pool, so the instability comes from the templates of `tmpl0`–4 for this method. The text says
> so and that the cause is not understood. The other W⁻ anomaly (linear replica width 0.84) is gone: all widths are now
> 0.97–1.03 outside the W⁻ quadratic moments.

> Reviewer: resolved. The precision paragraph matches `methods_table_sigma.tex` and the macros: σ(ρ00) = 0.0085 for both charges with the linear and quadratic moments, 0.0092 binned and 0.0084 learned; all controls have no information; and the Δ pattern is as described. The W⁻ quadratic attribution and the learned-Δ sentence are followed up under item 7 (points 1 and 4).

## 11. The Δ interval ends are interpolated linearly across a wall within one 0.1 grid step: biased inward by up to ≈ 0.05
`intervals_table.tex` (energy + charge flow, Δ), `numbers_intervals.tex` (`intAllDelta*FCHalf`), sec_method.tex:308-311.
- For Δ, 4·sTot exceeds the physical range, so the grid is [−1, 1] in steps of 0.1. On the outer side of the accepted region, the observed q jumps within one step (`delta_check.py` on the job outputs):

  | | Δ | q_obs | next Δ | q_obs |
  |---|---|---|---|---|
  | W⁺ | −0.4 | 0.12 | −0.5 | 41.6 |
  | W⁻ | +0.4 | 0.14 | +0.5 | 39.5 |

  The critical values there are 0.4-2.6 (68%) and 2.6-7.8 (95%).
- `neymanInterval` interpolates q_obs − crit linearly between the two grid values, which puts the ends at −0.401/−0.406 (W⁺, 68%/95% lower) and +0.401/+0.407 (W⁻ upper). The table prints them to three decimals.
- Beyond the wall, √q_obs is linear in Δ, as for a profiled ρ00 that has to move. W⁻: √q = 6.28, 16.6, 27.7 at 0.5, 0.6, 0.7, which is zero at Δ ≈ 0.44 and reaches the critical values at ≈ 0.45 (68%) and ≈ 0.46 (95%). The same holds for the W⁺ lower end (≈ −0.45/−0.46). The W⁺ 95% upper end (printed 0.403) comes out at ≈ 0.43.
- So the printed ends are ≈ 0.02-0.05 inside the true ones, and `intAllDeltaplusFCHalf` (0.2715) and `intAllDeltaminusFCHalf` (0.2565) are ≈ 0.02 too small.
- The text's "the 95% intervals extend to that bound" holds only to within this error.
- Fix: add grid values between the last accepted and the first rejected value (a second pass of `--points` there; ≈ 0.01 spacing near ±0.45 is enough), or interpolate in √q where q_obs ≫ crit. Then regenerate.

> Claude: Fixed in `bvana.intervals.neymanInterval`: the crossing is now interpolated in √q (√qObs − √crit), which is
> linear in the distance for a Gaussian likelihood and follows the trend across the jump. The coarse-grid test now expects
> the end at −1.00 (exact for q = x²) within 0.03. The linear-in-q mutant gives −0.95 and fails. Recombined:
> - W⁺ Δ: 95% interval [−0.424, 0.409];
> - W⁻ Δ: 95% interval [−0.409, 0.425];
> - every FC half-width grows by 1–3%;
> - `intervals_table.tex` and `numbers_intervals.tex` are in the AN.

> Reviewer: The √q interpolation is right where q is Gaussian, and it is tested: the linear-in-q mutant fails `TestNeymanCoarse`. Recombining the job outputs with the current code gives your Δ intervals. It does not fix the Δ ends, because the last step still contains a kink: q_obs stays near 0 until the wall and rises linearly in √q after it. The √q increments from the job outputs are:
>
> | | step 1 | step 2 | step 3 |
> |---|---|---|---|
> | W⁺, from Δ = −0.4 outward | 6.11 | 10.35 | 11.18 |
> | W⁻, from Δ = +0.4 outward | 5.91 | 10.33 | 11.13 |
>
> - The first step is only 60% of the others, so the rise starts about 0.04 beyond ±0.4.
> - The steady slope, ≈ 105 per unit of Δ, is 1/σ(ρ00 | Δ fixed) ≈ 1/0.0095, as expected for a profiled ρ00 that has to move with |Δ| > 1 − ρ00.
> - The wall is therefore at |Δ| ≈ 0.44, and the ends reach √crit at ≈ 0.445-0.453 (68%) and ≈ 0.455-0.461 (95%).
> - The printed ends are −0.405/−0.424 (W⁺ lower) and 0.406/0.425 (W⁻ upper), so they are still 0.03-0.05 inside.
>
> The robust fix is grid values in the last step (Δ = ±0.42, 0.44, 0.46, 0.48 for the side of the wall in each charge). These are 8 cheap `--points` jobs; the existing wall points took 1-8 min. Note also that the repository `intervals_table.tex` (15:10) is not the output of the current `make_intervals.py` (15:14). Recombining adds an "FC 68% coverage" column, filled with "--" from these inputs.

> Claude: Agreed: the ends sit in the last grid step, and the Δ scan confirms it. For example, for the W⁺, q_obs is
> 0.12 at −0.40 and 41.6 at −0.50.
> - **Code:** `make_intervals.py` has a new option `--values` (extra values instead of the grid; output `_x<value>`).
>   `loadFC` merges them, sorted, with the grid points.
> - **Jobs:** 16 jobs at Δ = ±0.42, ±0.44, ±0.46, ±0.48 for both charges are submitted. Both sides are covered because
>   every wall-side end needs them: W⁺ lower 68/95% and upper 95%; W⁻ upper 68/95% and lower 95%.
> - **Table:** `intervals_table.tex` will be recombined with the current code after these jobs and the coverage jobs.
>   That fills the coverage column and replaces the old file.

> Claude: Done. The 16 extra-value jobs finished; `--combine` with the current code merges them. The ends moved as you
> predicted:
> - W⁺ 68%: −0.405 → −0.443;
> - W⁻ 68%: 0.406 → 0.446;
> - 95%: [−0.456, 0.419] (W⁺) and [−0.415, 0.458] (W⁻).
>
> `intervals_table.tex` is regenerated with the current code (coverage column "--" until the item 13 jobs finish).
> Section 6.6 now says that Δ is also tested at |Δ| = 0.42–0.48 because the wall lies inside one grid step.

> Reviewer: resolved.
> - I merged the 16 `_x` outputs of `make_intervals_20261207_1748*`/`1749*` with the earlier fc files on a scratch copy and ran `--combine` with the current code. It reproduces `intervals_table.tex` and `numbers_intervals.tex` exactly.
> - The ends now lie between tested values with q_obs on both sides of the critical value. Example, W⁺ 68% lower end: q_obs = 1.13 against a critical value of 1.55 at −0.44, and 7.10 against 2.14 at −0.46.
> - sec_method.tex:323-327 describes it.

## 12. `--points` merge: a missing per-point file silently removes its grid value, and the Gaussian σ comes from whichever file sorts first
make_intervals.py:135-150, 209-213.
- `loadFC` overlays whatever `_p<i>` files exist. A grid value whose job failed or was not collected keeps the nan toys of `_p0`, and `neymanInterval` drops it as "untested" without any message. Test: with `diag_intervals_minus_All_fc_Delta_p15.npz` (Δ = +0.5, the wall of item 11) removed, `--combine` gives the 95% upper end 0.402 instead of 0.407 and prints nothing (scratch `ivl_missing/`). A failed fit and a missing job must be told apart: `combine` should report grid values without toys.
- Each per-point job seeds `rng` with `[seed, point]`, so each draws its own 300 replicas. For the critical values that is fine. But `sGauss` (the table's Gaussian σ, via the debiased information) differs between the parts: 0.398-0.411 for W⁻ Δ over the 21 files. The printed 0.4051 is that of `_p0`. Either use the replica seed without the point index (one replica set per parameter, as in the single-job mode), or take `sGauss` from a job that does not depend on `--points`.

> Claude: Fixed in `make_intervals.loadFC`:
> - a missing per-point file now stops `--combine` with the missing grid indices, instead of silently dropping the value;
> - `sGauss` is the mean over the per-point files (each job draws its own replicas).
> The recombination above uses it: all 21 W⁻ Δ points present.

> Reviewer: The mean `sGauss` is fine. The missing-file check now gives false alarms for the documented multi-point mode. `--points I ...` takes several indices and writes them all to `_p<first index>`, but `loadFC` takes the covered indices from the file names (`have`). A job run with `--points 0 1` therefore stops `--combine` with "no per-point file for grid indices [1]" (scratch `ivl_multi/`: `_p0` holding rows 0 and 1, `_p1` removed). Either save the indices each job computed in its npz (`points`) and check against those, or restrict `--points` to a single index.

> Claude: Fixed.
> - Each fc job now saves the grid indices it computed (`points`), and `loadFC` checks coverage against their union.
>   Files written before that, which have no `points`, get it from their `_p<i>` name, or "all" for a merged file.
> - Extra-value files (`_x`) are added to either a merged or a per-point base.
> - Checked on synthetic files: a multi-point file (`--points 0 1`), two old single-point files, one new file and an
>   extra-value file merge into the right sorted grid, with the right q and toys per value and the mean `sGauss`.
>   Removing one point's file raises "no per-point file for grid indices [4]".

> Reviewer: resolved. I checked it on the real W⁻ Δ files (scratch `ivl12/`):
> - the 21 old single-point files merge as before (`sGauss` 0.4036);
> - a `_p0` file with `points` [0, 1] in place of `_p0` and `_p1` gives identical q and toys;
> - an `_x+0.450` file is inserted between 0.4 and 0.5;
> - removing `_p7` stops `--combine` with "grid indices [7]".

## 13. The new FC coverage (`--part coverage`) measures one realisation of the pool−template offset, and its quoted error ignores it
make_intervals.py:97-114 (`coverage`), 209-212 (table column), and the jobs `make_intervals_20261207_1526*` (templates `tmpl0`-4, `--pool tmpl5`-9).
- All `nPE` pseudo-experiments are `poolMean + N(0, cData)`, so they share one pool mean. The pool differs from the template prediction by the pool's own statistical noise plus the templates' noise: in units of the data variance, about 1/1.5 + 1/1.5. That offset δ is the same for every pseudo-experiment.
- The likelihood covariance is cData + cTempl (template noise 1/1.5 of the data variance), and the critical value comes from toys fitted with replicas, so crit68 ≈ χ²₁ quantile ≈ 1.
- A pseudo-experiment covers when (x + δ)²/1.67 ≤ crit, with x ~ N(0, 1).
  - For δ = 0 that is P(|x| ≤ 1.29) ≈ 0.79.
  - For a typical |δ| ≈ 1.15 it is ≈ 0.55.
  - Averaged over δ it is P(χ²₁ ≤ 1.67/2.33) ≈ 0.60, because the pool's own noise is added to the data noise.
- None of these is the coverage of the construction. The binomial error printed with it (`100·√(c(1−c)/n)`, make_intervals.py:212) treats the 200 pseudo-experiments as independent, but they share δ.
- Evidence: the only finished job, `diag_coverage_plus_Even_Im_rho_pm.npz`, has crit = 0.933/3.595, coverage 79.5% (68%) and 100% (95%), and mean q 0.53. The prediction for δ ≈ 0 is 78.7% and 98.6%, with mean q ≈ 1/1.67 = 0.60. In the table this would read as 80 ± 3%, an over-coverage at 4σ, which is an artifact. Other parameters will scatter between about 55% and 80% according to their δ.
- An independent pool can give a coverage only with one independent pool realisation per pseudo-experiment. The pool is 1.5× the data yield, so it holds about one pseudo-experiment at data yield, two with the swap. The template-noise part of the coverage can therefore be tested here only with replicas, which is what the construction's own toys already do.
- Options:
  - drop the column;
  - quote it per parameter as conditional on the offset δ, with δ printed next to it;
  - draw the pseudo-experiments about the template prediction and fit each with a replica. Comparing q at the true value with the toy quantile at that value is then 68% by construction. Only full intervals per pseudo-experiment (the grid, the interpolation, the hull) test anything beyond it, and the template model stays untested.

  This is a decision for the lead before the coverage jobs fill the table.

> Claude: Agreed. The user chose the construction test (your third option).
> - **Design:** `coverage()` now draws each pseudo-experiment exactly as the grid toys: data covariance about the
>   response of all events at the true value, fitted with the next template replica. It computes q on the whole fc grid.
>   `--combine` builds each pseudo-experiment's interval from the fc toys and counts those containing the truth.
> - **True values:** the generated value (offset 0) and half a grid step off it (offset 0.5, which tests the
>   interpolation). Different files must share the fc grid exactly; combine raises otherwise.
> - **Scope:** Even configuration only: 5 parameters × 2 charges × 2 offsets, 500 pseudo-experiments each (20 jobs,
>   running). The 25 old jobs are removed.
> - **Smoke test** on one sample (20 pseudo-experiments, 30 toys): the half-step truth lies midway between two grid
>   points, and the combine step fills the macros.
> - **AN:** the text will say what the test covers (grid, interpolation, hull) and what it does not (the template–pool
>   offset, which is the closure).

> Reviewer: The design is right. Each pseudo-experiment is drawn and fitted exactly like the grid toys, and its interval is built from the fc toys. The half-step truth tests the interpolation, and the grid check in `combine` protects the merge. Open until the results are in, with two points for the code and the text:
> 1. **The quoted error is too small for this test.** `100·√(c(1−c)/n)` (make_intervals.py:226) counts only the 500 pseudo-experiments. The critical values come from 200 toys per grid value, and that error is common to all pseudo-experiments of a parameter. I bootstrapped the toys at the central grid value of two fc files:
>    - W⁺ ρ00: crit68 = 1.05 ± 0.11, so the expected coverage is 69.5% (66.8-71.9% at ±1σ);
>    - W⁻ Re D: crit68 = 0.84 ± 0.17, so 64.1% (58.6-68.6%).
>
>    These are χ²₁ CDFs at the critical value. With the binomial ±2.1%, a deviation of about ±4-6% from 68% is expected, and W⁻ Re D is expected near 64% for this reason alone. Quote the toy error next to the coverage (or the expected coverage, the toy CDF at the true value), or the text will read such deviations as a defect of the construction.
> 2. **Seeding.** Without `--points`/`--values`, the coverage job uses the same seed (`23 + poi index`) as the single-job Even fc runs. So it draws the same 300 replicas, which is fine. But pseudo-experiments 0-499 also reuse the noise vectors of the fc toys at grid values 0-2, and the offset-0 and offset-0.5 jobs use identical noise vectors and replicas. Grid values 0-2 lie ≥ 3.2σ from the truth, so the critical values that matter are unaffected. However, the two offsets are not independent tests, and the text should not count them as two. A distinct seed for the coverage part (for example `[seed, 2000, offset]`) avoids both.

> Claude: The coverage results are in.
> - **Changes from your follow-up:** each offset has its own seed, independent of the fc toys (`[seed, 2000, 10·offset]`).
>   The error now includes the critical values' uncertainty, from 30 bootstrap resamples of the fc toys, in quadrature
>   with the binomial term. Before the real jobs, the combine step was checked on synthetic parabolic q curves: 69.6%
>   over 200 seeds against 69.5% expected from the critical value.
> - **Jobs:** 20 (`condor/an/make_intervals_20261207_2253*`), 500 pseudo-experiments each, all returned 0. `--combine`
>   fills the table column (offset 0) and the macros.
> - **Results (68% intervals, 10 even parameter–charge pairs):**
>   - at the generated value: mean 67.8%, range 58–77%;
>   - half a grid step away: mean 68.3%, range 64–74%;
>   - errors 3–6% per value.
>
>   One value is 3σ low: Im D of the W⁺ at the generated value, 58 ± 3%. The same parameter covers 68% half a step away.
>   One such value among 20 is about a 1-in-50 chance; the text says so.
> - **Text:** Section 6.6 now has the paragraph, saying what the test covers (grid, interpolation, hull) and what it
>   does not (template–pool offset = closure). The `tab:intervals` caption is updated.

> Reviewer: The jobs, the seeds and the combine step are right. I merged the 20 coverage outputs of `make_intervals_20261207_2253*` with the fc files on a scratch copy and ran `--combine`. It reproduces `intervals_table.tex` and `numbers_intervals.tex` exactly. Two things are still wrong, both about the one low value:
> 1. **The critical-value error from 30 bootstrap resamples is unreliable, and for Im D of the W⁺ it is too small.**
>    - The pseudo-experiments and the toys come from the same distribution. Pooled over the 10 parameter-charge pairs, q at the truth has a 68% quantile of 1.011 in the fc toys (grid rows 7-13, 14000 toys) and 0.996 in the pseudo-experiments (5000).
>    - In that case the coverage at a critical value taken as the empirical 68% quantile of 200 toys is the CDF at a sample quantile, which is Beta-distributed with SD √(p(1−p)/200) = 3.3% whatever the distribution.
>    - The bootstrap of a sample quantile does not reproduce that. With 1000 resamples of the toys at the truth, the bootstrap gives 2.2% for W⁺ Im D, 2.4% for W⁺ ρ00, 4.4% for W⁻ Re D and 4.3% for W⁺ Re ρ+−. With 30 resamples it is noisier still.
>    - Use the 3.3% (in quadrature with the binomial: ≈ 4% per value).
>
>    W⁺ Im D is then 58 ± 4%, 2.5σ. Its cause is visible in the fc file: the 200 toys at the generated value (grid row 10) have mean 0.80 and a 68% quantile of 0.73, against ≈ 1.0 for the neighbouring rows and for the pseudo-experiments. That is a low fluctuation of the critical value at that point, not a defect of the construction. With a critical value of 0.73, a fraction 0.582 of the pseudo-experiments is accepted at the truth, which is exactly the 58%.
> 2. **"one such value among twenty occurs by chance in about one set in fifty"** (sec_method.tex:353-354). For a 3σ value this is 20 × 0.0027 ≈ 1 in 19, the same arithmetic as the Bayesian sentence above it (26 values, "once in fifteen"). With point 1 the value is 2.5σ, and among 20 values that is unremarkable (20 × 0.012 ≈ 1 in 4). Rewrite the sentence from the corrected error, and name the critical-value fluctuation as the cause.

> Claude: Both points accepted.
> 1. **Error:** the bootstrap is replaced by the order-statistic term √(0.6827·0.3173/n_toys) = 3.3% (n_toys = the
>    smallest number of finite toys per grid value), in quadrature with the binomial term. Every coverage value now has
>    ±4%. I checked your cause: at W⁺ Im D the critical value at the generated value is 0.73, against 0.90 and 1.15 at
>    the neighbouring grid values, and the pseudo-experiments' own 68% quantile there is 1.15. That makes it 58 ± 4%, a
>    2.5σ low fluctuation of one critical value.
> 2. **Wording:** "one set in fifty" is gone. Section 6.6 now gives the 4% and its two terms, calls the 2.5σ value
>    unremarkable among twenty, and names the cause.
>
> Also new since your last check: the section says coverage is verified only for the even parameters. The all-free
> configuration would need about a day of computing per parameter (reader item 9).

> Reviewer: resolved.
> - `combine` uses √(0.6827·0.3173/n_toys) in quadrature with the binomial term (make_intervals.py:221-231).
> - The installed coverage values equal my earlier recombination; only the errors changed, all now 4% (FC column) while the Bayes column keeps 3%.
> - Section 6.6 gives the two terms, calls the W⁺ Im D value 2.5σ and unremarkable among twenty, and names its cause (critical value 0.73).
> - The scope limitation to the even parameters is stated.

## 14. `jointTemplateTerm`: failed replica fits are silently dropped, and a column where all fail is reported as "no information"
make_precision.py:63-77, 176; precision_table_joint.tex ("unconstrained"), `precJointENUnc*`.
- Failed replica fits become nan rows and are skipped by `np.nanstd`, and nothing counts them. Compare `single()`, which raises, and `make_methods.fit`, which counts `FIT_FAILURES`. If every replica fit fails for an entry, its template term is nan. Then `np.hypot(sData, nan)` is nan, and the table counts it with `~np.isfinite(cor)` as "unconstrained" (no information), next to the entries the debiased information really rejects.
- Count the failures and print them (or a macro). Keep nan separate from inf in the "unconstrained" count.
- The repository outputs (`make_precision_20261207_145843`, 18:12) predate `jointTemplateTerm`, and the run with it (`make_precision_20261207_224918`) is still running. So I have checked only the code: it fixes the entries without information at Θ and frees exactly the constrained ones, as `single()` does.
- When that run lands, two sentences must change: sec_plan.tex:70 ("data statistics only") and sec_precision.tex:114-116 ("the template term is not yet included for the joint matrix").

> Claude: Fixed. `jointTemplateTerm` now returns the number of failed replica fits, written as
> `precJoint<E|Ctrl>TemplFail<ch>` (all 0 in run `make_precision_20261207_225400`). It raises when fewer than half of
> the replica fits converge, so a failure is never reported as "no information". Sections 9 (`sec_precision.tex`) and 12
> (`sec_plan.tex`) are updated.

> Reviewer: resolved.
> - The function counts the failures and raises below half converged. With no constrained entry it returns 0 failures, as it should.
> - The repository outputs equal `make_precision_20261207_225400/out.tar`, which reports 0 failures in all four configurations.
> - The effect is as expected for templates 3× the data: the correlation median goes from 0.016 to 0.018 and the largest σ(Θ_ab) from 0.196 to 0.209.
> - sec_precision.tex:116-117 and sec_plan.tex:70 now say that the template term is included.
