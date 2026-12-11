# Conceptual review of the physics half of the library

Reviewer: lib-physics (general-kit:reviewer, conceptual pass). Scope: `analysis/bvana/polar.py`, `spin.py`,
`frames.py`, `kinematics.py`, `intervals.py`, `ttspin.py`, `eftweights.py`, `closure.py`, `neutrino.py`, `truth.py`,
`analysis/studies/vpol/records.py`, `vpolio.py`, `lheTruth.py`, and their tests, at HEAD 3904933 plus the lead's
uncommitted change of `intervals.py` (the `AGREE` fallback of `Model.fit`; I reviewed that working-tree version).
Conventions and purposes from `Vpol_tt_semi.md`, the plan (WP2, WP2b, WP3a, WP5) and the journal; callers read:
`make_intervals.py`, `make_precision.py`, `make_top.py`, `wwState.py`. Scratch scripts and their outputs:
`/uscms_data/d3/srothman/vpolgen/scratch_claude/libreview_physics/`. Nothing in the repository was changed except
this file.

**Verdict: the physics is right and fit for its current use; no blocking or major item.** The formulas, frames,
signs, normalisations and the statistics of the estimators, the response method, the debiased information, the LO
tt̄ state with its decay maps and the witness are correct and, almost everywhere, tested against independent known
answers. Four minor items and two nits. The one that matters for the work in progress is item 1: the SLSQP fits of
`intervals.Model.fit` never converge by their own criterion (77% of runs stop at the 500-iteration limit), the
results are nevertheless accurate in my toys, and that iteration count is the cost lever of `make_intervals`.

Tests run: `test_spin`, `test_frames`, `test_ttspin`, `test_ttspin_exact`, `test_eftweights`, `test_closure`,
`test_neutrino`, `test_truth`, `test_truthRho`, `test_records`, `test_kinematics`, `test_pairs`: all pass except two
environment errors that are not code defects (`test_frames.RestFrameHistograms` needs the pybind module `eecs_py`,
not built in this worktree; `test_truthRho` needs `tests/` on `PYTHONPATH`, then it passes). `test_polar` and
`test_intervals` were not run (long; the lead is changing `intervals.py`).

**Follow-up pass (HEAD 2d91369): items 1 to 6 resolved; one new nit (item 7) open.** The barrier fit of
`Model.fit` reaches the minimum to within its stated 3·`MU_END`·max(1, χ²) in every case I tried, holds the fixed
values exactly, and hands the ends of the physical range to SLSQP, which is correct there. Run:
`tests.test_intervals tests.test_intervalsRatio tests.test_lheTruth tests.test_recordsSelection tests.test_pairRecords
tests.test_helicityFrame tests.test_jointDebiased` (48 tests, 67 s, all pass). Scratch scripts: `barrier1.py`,
`barrier2.py`, `barrier3.py`, `mutate_intervals.py`, `mutate_study.py`.

## 1. `intervals.Model.fit`: SLSQP convergence is never checked, most runs end at the iteration limit, and the "convex" argument of the new fallback does not hold
Severity: minor
Status: resolved

Location: `analysis/bvana/intervals.py:118-128` (the `run` helper and its `options={'maxiter': 500, 'ftol': 1e-10}`)
and the new docstring sentence at line 98 ("The problem is convex in t, so two starts that agree have found the
minimum").

- `res.success` is ignored: any SLSQP result that meets the fixed value within 1e-4 enters `found`, converged or
  not. In a toy close to the use of `make_intervals` (10 estimators: the 7 energy-flow and 3 charge-flow
  parton-level functions plus unit Gaussian noise, a decay-angle-dependent selection giving a = 0.12 for ρ₀₀, a
  near-boundary state with smallest eigenvalue 0.02, data covariance for 20k events; `fitcheck.py`,
  `fitcheck2.py`), 460 of 599 SLSQP runs ended with "Iteration limit reached" and 139 with success. With 1e-7
  instead of 1e-10 for `ftol` (`ftolcheck.py`) more runs succeed (30 of 40, against 3 of 23) but they still take 330
  iterations on average (455 with the code's value), so the cause is not only the tolerance: SLSQP gets no gradient and differentiates by finite differences (about 12 χ² evaluations per
  iteration, 5567 per run on average), in a parametrisation whose curvature differs by orders of magnitude between
  directions.
- Accuracy is nevertheless fine in the toy: the χ² of the six fixed-value fits of `ftolcheck.py` agree to 1e-5
  between the two tolerances, and in `fitcheck2.py` 11 of 12 fixed-value fits are within 1e-3 of the best of eight
  further feasible starts; the worst is 0.0034 above it. A q error of 0.003 moves an interval end by about 0.002σ,
  so the intervals are not affected at this level.
- Cost: every SLSQP start costs about 5600 χ² evaluations when it hits the limit. Configuration All is the one whose
  fits leave the physical region (weakly constrained odd parameters), so it is where this dominates; that matches
  the journal's 2000 s per grid point. Reducing the number of starts (the change in progress) divides this cost by
  the number of starts removed; an analytic gradient of χ²(x) (the chain rule through `thetaOfCholesky` is
  short) would remove most of the evaluations per iteration. My expectation, not measured: a factor of order ten per
  start.
- The convexity sentence: χ²(t) is convex only for a = 0. The model is the ratio (c + R t)/(1 + a·t), which is not
  affine in t, and SLSQP works in Cholesky coordinates, where it is not convex either. "Two starts agree" is
  therefore a heuristic, not a proof; the 0.0034 case above is a point accepted by it (or by the extra starts) that
  is not the minimum. The sentence should state what is true (convex in t for a = 0, approximately so for the small
  a of the generator selection) or be dropped.

Suggested: check `res.success` (or the projected gradient) and count the non-converged fits in the job output; give
SLSQP the analytic gradient; keep `AGREE` but with the justification above.

> Claude: Fixed, by more than the suggestion: the constrained fit has a new solver, because the gradient alone did not
> cure the convergence. Steps and measurements (scratch scripts of the session; numbers on ratio models with 12
> estimators, a weakly constrained parameter, a up to 0.2, one parameter pinned across its physical range):
> - Analytic gradient for SLSQP (`choleskyJacobian`, chi2 and both constraints; against central differences 1.2e-10;
>   torch autograd reproduces the chi2 gradient to 1.4e-12): 8 times faster with the lazy starts, but 99 of 211 runs
>   still end at the iteration limit, and against the best of five settings 3 of 45 fits are more than 1e-3 above
>   the minimum (worst 0.046); 2000 iterations with ftol 1e-12, or restarts, leave 0.013; trust-constr is far worse.
>   The Cholesky parametrisation is singular on the boundary, which is where these fits end.
> - `Model.fit` is now a barrier method in the free THETA, in which rho is affine: chi2 - mu log det rho minimised
>   by damped Gauss-Newton steps for mu decreasing to 1e-10 max(1, chi2), from a strictly physical point found by a
>   phase-one problem (`interiorPoint`). The fixed values hold exactly; for a = 0 the problem is convex, so there are
>   no starts and no agreement heuristic; with a != 0 the docstring says it is a local minimum reached along the
>   central path. The convexity sentence is gone.
> - The SLSQP method is kept as `Model.fitSLSQP` (with the `AGREE` fallback, documented as a heuristic): it is used
>   when the fixed values leave no strictly physical point (a value at the end of its range), with `thorough`, and
>   as the independent method in the tests.
> - Validation on 150 pinned fits (six models, a from 0 to 0.2, sigma from 0.002 to 0.3): 1.8 s for the barrier
>   method against 81 s (SLSQP) and 179 s (SLSQP with all starts); no barrier fit unconverged; at the value SLSQP
>   ended at, the barrier chi2 is never above SLSQP's by more than 2.0e-10 max(1, chi2). At the nominal value the two
>   differ by up to 1e-3 either way, which is SLSQP's constraint tolerance: it holds the fixed value within 1e-4 only
>   (in the case I traced, Re D ended 5e-6 off, worth 9e-4 in chi2 through a chi2 slope of about 190).
> - Tests: `tests.test_intervals` (17) and the new `tests.test_intervalsRatio` (7, a != 0: exact data in the interior
>   and on the boundary, a boundary case against an independent trust-constr minimisation, a two-parameter dense
>   scan) pass. Planted defects seen to fail: the barrier stopped at mu = 1e-2 (3 failures), the sign of the barrier
>   gradient, the fixed values dropped from rho.
> - Convergence is counted: `intervals.STATS` (barrier fits and those unconverged, fits handed to SLSQP for lack of
>   an interior point, SLSQP runs and those unconverged, profileQ cases with a fixed-value fit below the global one),
>   printed by `make_intervals` with every grid point.
> Not yet done: one piece of `make_intervals` on condor against today's output; I expect differences at the level of
> SLSQP's shortfall (1e-3 to 1e-2 in q), to be stated with the result.

> Reviewer: resolved. Checked against the code at 2d91369 (`intervals.py`: `_logdet`, `_newton`, `interiorPoint`,
> `Model.fit`, `fitSLSQP`), with my own toys:
> - a ≠ 0 (12 estimators, a of scale 0.1 to 0.3, weak odd columns in half the models; 23 models with 0, 1 or 4
>   fixed parameters, the 4 being ρ₀₀ and the three odd ones as in configuration Even): the barrier χ² minus the
>   best of `fitSLSQP(thorough=True)` and trust-constr from three random starts over ρ = AA†/tr is at most 2.7e-6
>   (χ² of order 1e4, so at most about 2e-10·χ²) and never positive beyond that; `barrierNotConverged` stayed 0 in
>   76 barrier fits (`barrier1.py`).
> - a = 0, 30 boundary cases with χ² from 1e3 to 1e5: barrier minus trust-constr at most 2.0e-10·max(1, χ²), inside
>   the 3·`MU_END` of the comment; once the barrier was 0.68 below trust-constr, which had failed (`barrier2.py`).
> - `interiorPoint` returns None only when no point with a margin above 1e-9 exists: at ρ₀₀ = 1 − d it finds the
>   best margin d/2 down to d = 1e-8 and gives None from d = 1e-9 on. The exact ends of `physicalRange` are grid
>   points of `make_intervals.gridFor` whenever ±4σ exceeds the range (always for σ = inf), so the SLSQP fallback is
>   used in production. At all 16 ends of the 8 parameters in 3 models (`barrier3.py`) it holds the value to 5e-15
>   with a smallest eigenvalue ≥ −3.4e-16, and its χ² equals trust-constr's to 1e-4 relative or is below it (at
>   ρ₀₀ = 0 by 1.3 to 6.5, where trust-constr does not converge). It takes 0.15 to 3.7 s per fit; one of the 48
>   fits had 7 unconverged SLSQP runs and still the right χ².
> - Planted defects in a scratch copy, against `test_intervals` and `test_intervalsRatio`:
>   - caught: `MU_END` = 1e-4 (4 failures), one Newton step per stage (5), and the barrier Hessian left out of the
>     Newton matrix (the tests had not finished after 900 s, against 63 s);
>   - not caught: `MU_END` = 1e-6, a stage tolerance of 10·mu, and mu divided by 2 per stage. These change the cost,
>     or the accuracy by at most 3e-6·χ², far below what q needs, so the tests discriminate what matters.
> The condor comparison with today's `make_intervals` output remains for the result, as you say.

## 2. `Model.profileQ` clips negative q to zero, hiding a failed global fit
Severity: minor
Status: resolved

Location: `analysis/bvana/intervals.py:154` (`return np.maximum(q, 0.0), tBest`).

Failure scenario: the unconstrained fit (`self.fit(gbar, fixed)`) ends above the true minimum (item 1: unchecked
SLSQP), and a fit at a fixed value then finds a lower χ². That q is negative and becomes 0; every other q of the
same call is too small by the same amount, so that toy or pseudo-experiment gets too short or too long an interval
without any trace. In 200 constrained fits of the toy of item 1 (`fitcheck.py`, 40 pseudo-data × 5 values) no
negative q occurred, so I have no evidence that it happens in the note's configurations; the clip would hide it if
it did. Suggested: return q relative to min(c2, all constrained χ²) and count the cases where the constrained fit
was lower (they are a fit failure of the global minimum).

> Claude: Fixed. `profileQ` no longer clips: q is taken relative to the lowest chi2 found, the fits at fixed values
> included, and a fixed-value fit that ends more than 1e-6 below the global fit is counted in
> `intervals.STATS['constrainedBelowGlobal']`, which `make_intervals` prints with every grid point. q >= 0 holds by
> construction, and when the global fit is the lowest the values are those of before.

> Reviewer: resolved. `profileQ` returns `q - min(nanmin(q), 0)` and counts the cases; read and correct. Two remarks
> that need no change:
> - With a single value (`profileToys`), a failed global fit still gives that toy q = 0, as before. The count is
>   the only signal, and the barrier produced no such case in my runs.
> - No test covers the shift: putting the old `np.maximum(q, 0.0)` back passes all 24 interval tests. That is
>   acceptable for a branch that only a failed global fit reaches; a test that mocks `fit` to return a χ² that is
>   too high would pin it if you want one.

## 3. `polar.responseMatrix` is not fit for a reference state on or near the boundary (the W in the top frame)
Severity: minor
Status: resolved

Location: `analysis/bvana/polar.py:224-242` (weights `decayDensity(r) / decayDensity(rGen)`), and every caller that
passes an `rGen` measured by `spin.extract` (`records.productionRhoHP`, `make_top.py`).

The reweighting divides by the decay density of the generated state. In the laboratory frame (all current callers)
that density is bounded away from zero and the weights are mild. In the top frame, which the plan uses next (WP2:
"every off-diagonal element with its expected uncertainty"; WP3 calibration), the W⁺ has ρ₊₊ ≈ 0, so the density
vanishes at cos θ = −1, the weights reweighting to the expansion point Θ = 0 (ρ₊₊ = 1/2) grow like 1/(1 + cos θ), and
the variance of the response is logarithmically divergent; with an `rGen` extracted from the events it is worse,
because the generation artifact of the journal gives an unphysical ρ₊₊ = −0.0017 and the density changes sign.
Toy (`topframe.py`, 400k events, estimators P2 and cos θ, 40 replicas):

| rGen | min density | negative densities | largest weight | replica sd of R[P2, ρ₀₀], R[cos, Δ], a[ρ₀₀], a[Δ] |
|---|---|---|---|---|
| laboratory-like (ρ₊₊ = 0.12) | 0.029 | 0 | 4.2 | 0.0005, 0.0006, 0.0012, 0.0016 |
| top frame, LO (ρ₊₊ = 0) | 6e-5 | 0 | 1950 | 0.0038, 0.0027, 0.0054, 0.0059 |
| top frame, extracted (ρ₊₊ = −0.0017) | −3.4e-4 | 2 | 399 | 0.0016, 0.0014, 0.0027, 0.0034 |

The template noise is 3 to 8 times that of a laboratory-like state with the same events. Bootstrap replicas of a
heavy-tailed weight distribution also underestimate that spread, so `debiasedInformation` and the template term
would be too optimistic there. Nothing in the docstring states the requirement. Suggested: state it (rGen must be
a physical state with a density bounded away from zero, e.g. checked by `intervals.isPhysical` with a margin); for
the top frame, the response columns can be computed without importance weights from the basis densities
(`joint.basisDensities`), or rGen can be mixed with a small isotropic part before it is used as the denominator.

> Claude: Fixed as far as the current use goes; the top-frame method is recorded as open. `responseMatrix` raises
> ValueError when the density of `rGen` is not positive at any event, and its docstring states the requirement (a
> physical state with a density bounded away from zero; divergent variance and underestimated bootstrap spread where
> it vanishes, the W in the top frame named). On the note's sample the density is far from zero (numbers in my reply
> to item 1 of the framework review: minimum 0.049 pooled, 0.018 per charge, medians 0.090 and 0.095, 91592 W jets).
> `tests.test_polar` (22 tests) passes with the guard. For WP2/WP3 in the top frame I will not use this reweighting
> with the extracted rGen: the response columns will come from the basis densities without importance weights, or
> from a denominator mixed with an isotropic part, to be decided in the method card of that work package (noted in
> the journal entry of this review).

> Reviewer: resolved. The guards are at `polar.py:237` and `joint.py:85`. Since 2d91369 both use
> `not np.all(W > 0)`, so they also catch nan, and an empty sample passes. The docstrings state the requirement.
> The top-frame method is recorded as open in `Vpol_tt_semi_JOURNAL.md:829-832`.

## 4. Numerics without a known-answer test
Severity: minor
Status: resolved

Each of the following is an algorithm whose failure would be silent and is not exercised by any test in
`analysis/tests/` (`grep` of every function name over the test files):
- `lheTruth.match` (pairing of LHE events with shower records on the two W masses, uniqueness and the 1e-4 GeV
  check) and `lheTruth.parseEvent` (which daughter is the fermion, which top is hadronic, the incoming partons).
  A wrong pairing would mix the hard-process angles of one event with the jets of another; a synthetic test with
  shuffled rows and two events in one rounding cell would pin it.
- `records.genSelection` (lepton channel, first qualifying jet per event, b outside and none inside),
  `records.loadHP` (the join through `rowOf`), `records.productionRhoHP`, `records.lheMap`. The WP0 join test covers
  `joinOnEvent` only.
- `vpolio.pairRecordsOf`: the `intra_E2C` normalisation (per-subjet z times `share`², which is right only for n = 1,
  as used), the subjet four-momenta and charges assembled by `bincount` and their NaN masking. `test_pairs` tests
  the `polar` functions, not this assembly.
- `spin.helicityAnglesP4` with a `frame`: only cos θ is tested (`test_frame_invariance`); the azimuth and the side
  sign in a boosted frame are not.
- `intervals.Model.fit` and `profileQ` with a ≠ 0 (every profile test uses `linearModel`, a = 0), and
  `profileToys` with response replicas (`toyModels`), which is the path `make_intervals` uses.

> Claude: Fixed: six new test files, written by a separate agent, each test seen to fail on a planted defect (in a
> scratch copy of the modules), and run by me on the current tree (31 tests, 12 s in total).
> - `test_lheTruth.py` (5): a hand-written LHE event with the other charge assignment than the existing study test
>   (fermion, hadronic top, incoming partons, alpha_s, weight); `match` on 400 events with a known permutation and
>   float32 shower masses: two events sharing both rounding cells are dropped, a record in another event's cell
>   (masses 2e-4 apart) is rejected, duplicates on either side are dropped.
> - `test_recordsSelection.py` (8): `genSelection` on 25 hand-built events each failing one requirement (16 planted
>   defects caught); `loadHP` with patched readers and a known permutation with missing rows on both sides, injected
>   hard-process angles recovered to 1e-9; `lheMap`; `productionRhoHP` recovering an injected rho within 4 sigma per
>   charge, with the weights, pT and |eta| ranges each tested.
> - `test_pairRecords.py` (3): a small ntuple written with uproot; `intra_E2C` against a brute-force sum over
>   same-subjet pairs (share to the power 1, share relative to the in-subjet energy, and particles outside the
>   subjets put in subjet 0 all fail); the declustering columns against an explicit boost, NaN for an empty subjet.
> - `test_helicityFrame.py` (2): theta and phi injected in a boosted frame with an explicit boost matrix, including
>   configurations where the sign of the V's pz differs between the frame and the lab.
> - `test_intervalsRatio.py` (7): a != 0: exact data in the interior and on the boundary, a noisy boundary case
>   against an independent trust-constr minimisation (agreement 1e-11), a two-parameter dense scan, and `profileToys`
>   with replicas (equal replicas reproduce the run without; a replica shifted by 2 sigma gives mean q = 5).
> Two things the test writer reported that are not defects: a W -> tau nu event would be treated as an electron by
> `genSelection` (the samples have none: the leptonic-W daughters of `TTsemi_tmpl0_r4` are 11, 12, 13, 14 only), and
> `parseEvent` relies on MadGraph writing the +z beam first.

> Reviewer: resolved. I read the new files; their answers are injected or computed independently.
> - Spot checks by planted defects in a scratch copy (`mutate_study.py`), each caught:
>   - |η| replaced by η in `productionRhoHP` (`test_charge_and_lhe_weight`);
>   - the 1e-4 GeV check of `lheTruth.match` loosened to 1e-2 (`test_record_in_cell_of_other_event`);
>   - share² changed to share^1.9 in `pairRecordsOf` (`test_intra_E2C`);
>   - the beam side of `helicityAnglesP4` fixed to +1 (both tests of `test_helicityFrame`).
> - The intervals tests are under item 1. `test_jointDebiased` belongs to the framework review.
> - One new nit: item 7.

## 5. `spin.helicityAnglesP4(frame=...)` and `vpolio.ttRecords` use frame conventions that differ from `ttspin`
Severity: nit
Status: resolved

Location: `analysis/bvana/spin.py:188-203`, `analysis/studies/vpol/vpolio.py:304-307`.

With a `frame`, the x axis is built from the unboosted lab z axis (0, 0, ±1) after boosting into the frame, whereas
`ttspin.kinematics` boosts the beam four-vector; and the top frame of `ttRecords` is reached lab → top directly,
while the plan's frame (ii) and `ttspin` use lab → tt̄ → top → W. cos θ agrees (it is invariant under the Wigner
rotation between the two routes), φ does not. The columns `Wh_phiTT`, `Wh_phiTop` (and the leptonic ones) are read
by no script today, so nothing is wrong yet; a docstring line saying that they are not the `ttspin` frames would
prevent a later mix-up.

> Claude: Fixed (nit, closed): the docstring of `spin.helicityAnglesP4` now says that with a frame the V is boosted
> from the lab directly and the beam axis is the lab z axis, so cos theta equals that of the ttspin frames and phi
> does not. `test_helicityFrame.py` pins the documented convention.

> Reviewer: resolved. The docstring at `spin.py:191-193` is correct. `test_helicityFrame` pins the convention: it
> fails when the beam side is taken as +1.

## 6. `test_pinnedNearEdgeWeakParameter` tests one case, not five
Severity: nit
Status: resolved

Location: `analysis/tests/test_intervals.py:124-135`. The loop `for trial in range(5)` only redraws `R`, `c`, `a`,
`sigma`; the fit and the assertions follow the loop, so only the fifth draw is tested. The comment says this is
the case a random search found; if one case is intended, the loop is a way of advancing the generator and should
say so (or seed the case directly).

> Claude: Fixed (nit, closed): the loop is kept (it advances the generator to the case the search found) and says so
> in a comment.

> Reviewer: resolved (the comment at `test_intervals.py:157`).

## 7. Two test modules for `lheTruth`
Severity: nit
Status: resolved

Location: `analysis/tests/test_lheTruth.py` (new) and `analysis/studies/vpol/test_lheTruth.py` (from 9ee53f0).

Both files test `parseEvent` and `match`:
- each has a hand-written event (opposite charge assignments) and the rejection of a non-lepton+jets event;
- each has a permuted-records `match` test and the case of a record in another event's cell (masses 2e-4 apart in
  both).

The study copy runs from `studies/vpol` with its own import, and not with the project's test command from
`analysis/`. As a result, the same facts are tested in two places, and one of them is easy to miss: my item 4 missed
it. Suggested: move the study file's event (W⁺ → c s̄, the gluon initial state) into `tests/test_lheTruth.py` and
delete the study file.

> Claude: Fixed (nit, closed): the event of the study file (g g initial state, W+ -> c sbar hadronic) and its
> all-hadronic rejection are now `test_hadronic_Wplus_gluon_initial_state` and `test_all_hadronic_rejected` of
> `analysis/tests/test_lheTruth.py` (7 tests, pass); `analysis/studies/vpol/test_lheTruth.py` is deleted. Its match
> scenario was already covered by `test_permutation_and_shared_cells` and `test_record_in_cell_of_other_event`.

## Checked and found sound
- `spin.d1`, `decayDistribution`: Wigner d¹ with Condon-Shortley phases, D = e^{-iλφ} d, σ = −1 for the left-handed
  fermion (u, d, ν, ℓ⁻ as in `Vpol_tt_semi.md`); tested against the operator form Tr[ρ(n·J)²] − A_f Tr[ρ n·J].
- `spin.momentMatrix`, `extract`: quadrature exact (the φ harmonics pair sin^|m| factors into polynomials of cos θ);
  covariance of the weighted mean by the delta method; per-event pMinus exact when ρ does not depend on flavour.
- `spin.helicityWeights`, `jointDiagonal`: E[f_λ] = ρ_λλ checked by hand (E[3c²−1] = 1/5, −2/5; E[c] = ∓A_f/2).
- `spin.higherMoments`, `binnedPrediction`, `asymmetryParameter` (A_f = 2g_Vg_A/(g_V² + g_A²)), `helicityAngles`,
  `boost`, `helicityAnglesP4` (lab case): formulas and tests correct.
- `frames.axisKinematics`, `restFrame` (the cancellation-free form of γ(p∥ − βE) checked algebraically),
  `addRestFrame` (guard on the boost mass).
- `kinematics.deltaPhi`, `deltaR`, `ptEtaPhiM`.
- `polar.thetaToParams`/`paramsToTheta`/`affineTheta` (round trip, parity split verified by the even estimators'
  blindness in `test_fit`); `labCoordinates`, `etaPhiCoordinates` (orientation checked by hand for η ≷ 0),
  `boostedPair`.
- `polar.jetEstimators`: two-body values M₁²/M₂ = sin²θ*, Σz e^{iφ} = β cos θ* e^{iφ*}, the finite-boost forms exact;
  charge estimators have the same sign of analysing power for W⁺ and W⁻ (Qz = ±1/2 + cos θ*/6).
- `polar.pairEstimators`: ordered-pair indexing, self-pairs in the first bin, u = sin θ*/(1 − β² cos²θ*) for two
  bodies (derived), D⁽ⁿ⁾ = β cos θ* e^{iφ*}, s2 = 1 − β² cos²θ*; `subjetCharge`; `subjetEstimators` (the larger
  subjet charge is the fermion for both W charges).
- `polar.Response`, `responseMatrix` (exact ratio form for selections on the decay angles, with the conditional of
  everything else taken from the simulation, as stated), `meanAndCov`, `dataCov`, `projectedCov`.
- `polar.fitTheta`: on 400 random ratio models (a up to order 1, 12 observables) the Gauss-Newton solution equals
  `scipy.optimize.least_squares` with five starts to 1e-6 in χ² in every case, none raised (`gncheck.py`); the
  convergence criterion (step below 1e-6 σ) is sound in practice.
- `polar.responseReplicas`, `debiasedInformation`, `fisherDebiased` (E[ĴᵀC⁻¹Ĵ] = JᵀC⁻¹J + E[dJᵀC⁻¹dJ], replica
  spread with R − 1), `precisionFromInformation`, `projectedPrecision` (response and covariance halves, yield of
  the whole sample), `fitFixed`.
- `intervals`: Cholesky parametrisation, `physicalRange` (eigenvalues of the functional's operator),
  `feasibleStart`, `templateCovariance` (delta method of the reweighted mean), `neymanInterval` (FC Table X
  reproduced in the test; interpolation in √q), `profileToys` (data from the nominal response, fits with replicas:
  the template noise enters q consistently with the likelihood covariance cData + cTempl), `posteriorSample`
  (Metropolis with rejection outside the physical set; flat in Θ is the Hilbert-Schmidt measure),
  `credibleInterval`.
- `ttspin.correlationLO` (limits checked by hand: gg singlet at threshold, qq̄ triplet along the beam, C_kk = 1 at
  high energy; full agreement with Dirac traces in `test_ttspin_exact`), `rhoTT`, `decayMaps` (b helicity and
  F₀ = m_t²/(m_t² + 2m_W²)), `rhoWW` (rotation of C into the triads), `polarisationVectors`, `rotation`,
  `rotateWW`, `triad`, `angles`, `kinematics` (pure-boost chain lab → tt̄ → top → W; the 'top' anchor ±k defines the
  same plane after the boost along q), `frameTriads`, `predictWW` (initial-state mixture weighted by the decay
  rates into the event's W directions), `theta`, `measurable`, `witness` (Λ = identity + time reversal is positive
  and kills exactly the rank-1 basis elements; the partial transpose of the projector), `secondMoments`,
  `witnessVariance` (fourth moments through the joint density, checked in the test), `witnessOperator`,
  `tightProduct` (alternating minimisation; `wwState.py` compares control (a) with the found minimum, not with 0),
  `sampleDecay` (bound λ_max·3/4π is valid), `reduced`, `sampleHelicities`, `minPartialTranspose`.
- `eftweights`: Vandermonde polynomial, `mixedQuadratic`, `meanAt`, `slopeAtZero` (derivative checked),
  `wtbFormFactors` (SM limit F₊ = 0, F₀ = a²/(a² + 2) by hand; paper values in the test), `ttbarLinear` (threshold
  factors 1 and 1/2 by hand).
- `closure.pullSummary`, `pairedPoisson`; `neutrino.solutions`, `choose`; `truth.candidates`, `truthColumns`.
- `records`: weights σL/N per 100 fb⁻¹, subsample mode (stride and weight scaling, LHE read whole), `joinOnEvent`,
  `mergeAligned`, `pool`, `withVariants` (lheRow offsets), `selection`, `projectedSigma`, `halves`, `fitShift`;
  `genSelection` read against its docstring (no τ in the samples, so the electron branch for non-muons is right);
  `loadHP` and `productionRhoHP` use the same LHE-W p_T and |η| ranges as `make_precision.load`, and rGen is taken
  before the decay-dependent selection, as `responseMatrix` requires.
- `lheTruth.match`: the loss from rounding edges is at most about 0.4% of events (float32 masses round by at most
  3.8e-6 GeV against 2e-3 GeV cells, two masses), independent of the decay angles: negligible for shapes and yields.
- `vpolio.records`, `ttRecords` (charge assignment of the hadronic top, the W = d1 + d2 guard), `pairRecordsOf`
  (scale from all constituents, as the card fixes), `truthRecords`, `recoilObject`.
