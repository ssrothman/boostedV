# Substance review of WP2b: the W pair spin state and its witness at the hard process

Reviewer: general-kit:reviewer (substance pass). Input: `analysis/bvana/ttspin.py`, `analysis/tests/test_ttspin.py`,
`analysis/studies/vpol/wwState.py`, `submit_wwState.py`, `lheTruth.py` at HEAD a668363; the WP2b card
(`planning/Vpol_tt_semi_plan.md` lines 149-242); the journal entry "2026-12-09 Iteration five: plan, literature, W
pair at the hard process"; the result `records/wwState_incl_v5.npz` and its per-job sums
`condor/wwstate/incl_v5/*.npz` (format of commit 254e2ba); the records `TTsemi_incl{0..9}_lhe.npz`. Everything I ran
is in `/uscms_data/d3/srothman/vpolgen/scratch_claude/wwstate_review/` (named per item); local runs used at most
100k events through the wwState chain. Nothing in the repository was changed except this file.

**Verdict: the physics of `ttspin` is right, and the central (weighted) results stand; one major item (the witness
is numerically arbitrary on the events it does not detect) and seven minor items, one nit.** No blocking item.

What I checked independently and found correct (no item):
- **LO production, including the sign of the gg C_rk term.** `check_physics.py` computes |M|² of gg → tt̄ and qq̄
  → tt̄ from explicit Dirac traces with spin projectors (p̸ ± m)(1 + γ₅s̸)/2. The colour-ordered amplitudes have
  the colour factors 16/3 and −2/3, and the sign of the s-channel term is fixed by gauge invariance (it is the only
  one of ±1, ±i for which |A(ε₁ → k₁)|² = 2e-16). The code then extracts C_ij in (n, r, k) with the same axes for t
  and t̄. Against `correlationLO` the largest difference over β ∈ {0.1, 0.45, 0.7, 0.9} × cos Θ ∈ {−0.8, −0.3,
  0.2, 0.6} is 6e-16 (gg) and 2e-16 (qq̄). The antiparticle spin convention is calibrated by the diagonal entries,
  so the C_rk sign is a genuine check.
- **Decay maps, relative signs, triads, rotation into the triads, the 9×9 composition and the angle convention of
  `spin.decayDistribution`.** `check_decay.py` compares the unnormalised `rhoWW` of random W directions, random
  triads and random fermion directions, contracted with the decay vectors of `spin.d1`, with the closed-form LO
  chain Σ C_μν a_μ b_ν, a = (p_b·p_ν)(E_ℓ⁺, p_ℓ⁺), b = (p_b̄·p_ν̄)(E_ℓ⁻, −p_ℓ⁻). This covers LO gg and qq̄ states
  and generic C with polarisations. The ratio is constant to 2e-13 (relative spread) over 6 × 4000 configurations.
- The rank-1/rank-2 split of the joint basis: B₀ and B₁…B₅ carry no vector polarisation, and B₆…B₈ are pure
  vector polarisation. So zeroing Θ_ab for a ∈ {6, 7, 8} is (Λ⊗1)ρ, and the validity argument of `witness` holds.
- `witnessVariance` against the empirical variance of w − λ on 50k MadGraph events: 1.895 against 1.907 (full),
  1.328 against 1.329 (leptonic), 6.049 against 6.048 (none).
- `sampleDecay` (the bound 3/(4π)·λ_max holds because the decay vectors are unit vectors), `tightProduct` (the
  returned value is ⟨ab|O|ab⟩ of the returned pair), `reduced`, `sampleHelicities`, and the per-side masses.
- The bookkeeping of `wwState.events`: the W⁺ is the hadronic W iff `Wh_id > 0`, its parent is `th`, f is the
  pdgId > 0 daughter, and gg is set only when both incoming partons are gluons. The `finish`/`merge` sums are
  correct.
- Every number of the card's table (plan lines 190-200) and of the journal paragraphs "Witness, 4M" and "Null
  control" agrees with `wwState_incl_v5.npz` at the quoted precision (`nums.py`). These include −0.1297 ± 0.0019
  (67σ), −0.0559 ± 0.0020 (28σ) and −0.0245 ± 0.0035 (7σ); "within 1.4σ in all six mass bins"; "zero within 1.6σ
  in all 18 cells"; shifts −0.0038, −0.0053 and −0.0050; 13% and 59%; χ² 135/80 in the top frame; p = 0.06 and
  0.007 for the 64 two-W elements; the pair frame at threshold, −0.0465 predicted and −0.0484 measured.

## 1. The witness is an arbitrary, platform-dependent null vector of the prediction on the 47-74% of events it does not detect
Severity: major
Status: open

`ttspin.py:206-224` (`witness`), used unweighted in `wwState.py:166-171`. In mode `full`, l₁ is the lowest
eigenvalue of the predicted ρ itself. That ρ has rank 4 (W⁺ helicity +1 and W⁻ helicity −1 are empty), so l₁ = 0 is
five-fold degenerate. When the prediction is not detected (l₂ ≥ 0), λ = 0 and `witness` returns the projector on
whatever null vector LAPACK returns.

Evidence (`degenerate.py`, 100k events of incl0; `seeds.py`-style perturbation on incl2):
- λ ≥ 0 holds for 63% of events (mixture, full), 47% (truth, full) and 74% (mixture, leptonic). On every one of
  them the witness operator lies entirely in the helicities that are forbidden at LO (share of Tr O there: 1.00;
  0.00 on the detected events in full mode).
- Adding noise of 1e-13 to Θ leaves λ unchanged (mean −0.02971) but moves the per-event variance of the full-mode
  estimator from 1.91 to 3.82-3.86. In the leptonic mode it moves from 1.34 to 1.37-1.40; the none mode does not
  change.
- The condor jobs (coffea container) give var(w) = 3.09 (mixture) and 3.19 (truth) in full mode, identical in all
  ten per-job files to ±0.02. The dev environment gives 1.91 and 2.27-2.31 on the same samples. Leptonic and none
  agree between the two environments.

Consequences:
- (a) The unweighted full-mode result depends on the LAPACK build. The card's "per 100k events: 6.8 → 10.7σ with
  both W" is the local value: −0.0299/√(1.9/10⁵) = 6.9σ. The 4M job achieved 0.0300/0.00088/√40 = 5.4σ, so the
  actual gain of the weight is 2.0, not 1.6.
- (b) These events carry no information on entanglement (h = 0), but they enter the unweighted mean with
  expectation Tr(P ρ_true). That is a population of the forbidden helicities: exactly what the b mass (+0.0004) and
  the generator artifact (apparent ρ₊₊ = −0.0017, item 3) change. Beyond truth level, it is also what response
  errors in those helicities change. A negative artifact there moves the unweighted mean toward "entangled" with no
  entanglement involved. At 4M the effect is below one σ (about −0.002 × 0.6 ≈ −0.001 at most; inference, not
  measured separately).
- (c) The noise of these events costs about 40% of the unweighted significance. With c = 0 on them, var(w) ≈
  0.37 × 3.26 ≈ 1.2 instead of 3.1, so the error at 4M would be about 0.00055 instead of 0.00088 (inference from
  the 100k-event split).

The validity is not affected: P ≥ 0, so Tr(Pσ) ≥ 0 for every state. Suggested fix: c = 0 (and λ = 0) where λ >
−ε, which is what the weight h does already. Alternatively, report only the weighted mean, and state the
unweighted one with that definition.

> Claude: confirmed and fixed (e8c3a3c, `ttspin.witness`): where the prediction is not detected (lam > -1e-9) c and
> lam are zero, with a test (`test_undetectedIsZero`: a prediction without tt spin correlation). `wwState.py` sets
> h = 0 there explicitly. Rerun on the 4M events (`records/wwState_incl_v8.npz`): all, both W, mixture
> -0.0297 +- 0.0006 against -0.0298 (error 0.00088 before; your estimate was 0.00055), weighted
> -0.1286 +- 0.0019 against -0.1284, unchanged in significance (67 sigma). The card no longer quotes the local
> "6.8 -> 10.7 sigma": it gives the 4M values, 48 sigma unweighted (0.0297/0.0006) and 67 sigma weighted. The
> unweighted "neither" values changed sign with the fix (mixture, all: +0.0076 predicted before, -0.0036 now), which
> the journal states.

## 2. The open "none" deviation is one ~2.2σ effect counted four times, and the single-W artifact explains ≤ 0.0002 of it
Severity: minor
Status: open

Card lines 205-209 and journal lines 373-374 ("2.1 to 2.4σ … inclusive and at threshold"; "whether that explains
the deviation is not shown yet").
- The four numbers (truth and mixture, inclusive and m(tt̄) < 400 GeV: pulls 2.4, 2.4, 2.1, 2.2) come from the same
  events. The threshold bin carries 68% (truth) and 77% (mixture) of Σh, and the other mass bins give pulls of
  −0.8 to +0.5.
- Folding the h-weighted mean witness coefficients (100k events, HEAD) with the measured − predicted Θ of the 4M
  events in the top frame (`variants.py`, `fold.py`), the single-W terms give +0.00007 ± 0.00002 (inclusive) and
  +0.00014 ± 0.00006 (threshold) in the none mode, against the deviation of +0.0073 ± 0.0035. This assumes the
  artifact is the same in every event, as the journal finds.
- The rank-2 × rank-2 block of Θ, which is what the none-mode witness uses, agrees with LO: χ² 27.5/25 (top
  frame, all), 16.6/25 (threshold), 14.3/25 (pair frame, threshold).
- Item 1 is not the cause either: in the none mode the witness is not degenerate (its variance does not move under
  perturbation), and h = 0 events do not enter the weighted mean.
- The per-side masses of a668363 do not move the deviation: the paired difference on 100k events is −0.0004 ±
  0.0014 (inclusive) and −0.0005 ± 0.0016 (threshold).

So the deviation is not explained by any effect I could find. Under the project's rules it stays open, as one
2.2σ deviation, until it is re-measured on independent events. For example, the five `TTsemi_incl_notrunc` samples
(2M events) through the HEAD chain; a pre-stated expectation is −0.032 ± 0.005 weighted.

> Claude: agreed that the four pulls were one effect. Re-measured as you proposed on the five untruncated samples
> through the HEAD chain (`records/wwState_notrunc_v8.npz`; table from the ten nominal samples): weighted, mixture,
> all: -0.0275 +- 0.0049 against -0.0305 (+0.6 sigma; your pre-stated expectation was -0.032 +- 0.005); truth:
> -0.0478 +- 0.0038 against -0.0519 (+1.1). Nominal with the fixes: +2.0 and +2.3 sigma. So the independent events
> have the same sign at lower significance, and the unweighted truth value at threshold is 3.6 sigma off there
> (-0.0207 +- 0.0036 against -0.0339; nominal 2.1 sigma). I do not call this consistent. Two further tests:
> (i) by block of Theta on the 6M events at threshold (truth, top frame; scratch `decomp.py`): rank 2 x rank 2
> +0.0078 +- 0.0030, single-W terms +0.0007 +- 0.0005, largest element pull 2.5 of 35, no element standing out;
> (ii) my hypothesis of off-shell tops (new bins `tops off shell ...` in `wwState.py`) is refuted: the weighted
> difference at threshold is in the events with both tops within 3 GeV of 172.5 GeV (+0.0113 +- 0.0040 nominal,
> +0.0142 +- 0.0057 untruncated), not in the others (-0.0015 +- 0.0075, -0.0120 +- 0.0107). The card and the journal
> (new entry "W pair: substance review, all null controls, generator diagnostics") carry it as an open, unexplained
> deviation of this mode at about 3 sigma, with what is excluded; the mode is not needed for the result. I propose
> `deferred` with that record, unless you see a further test.

## 3. Journal, generation artifact: the argument is sound; the shape is smooth (l ≤ 2), not a hole, which points at the event weight
Severity: minor
Status: open

Journal lines 378-401.
- **The impossibility argument holds** for this sample. With massless decay fermions of fixed helicity, every
  diagram of the decay chain has the form A_μ P^μν(q) J_ν. The q^μq^ν term vanishes, so the W decay distribution
  is a quadratic form in the W polarisation for any production, off-shell tops and W included. Averaging over
  events keeps it positive. The defines contain no τ (`make_lhe.py`: `l+ = e+ mu+`), so there is no helicity flip.
  Rotations of the axis (Wigner rotations, smeared top frames) keep ρ positive. The comparison with
  `smatrixhel` at the same events' kinematics (me_pos.py, exact quadrature: degree-2 integrand, 6 × 6 nodes) is
  the right control. I found nothing in LO physics that would produce the negative value legitimately.
- **New evidence on the shape** (`legendre.py`, 4M events, top frame). For any W state, ⟨P_l(cos θ)⟩ must vanish
  for l ≥ 3. Measured for l = 3…8, per W charge and decay mode (24 numbers): χ² = 30/24, every value below 2.3σ,
  |⟨P_l⟩| ≤ 4.5e-4. The deviation from LO in ⟨P₁⟩ and ⟨P₂⟩ is δ⟨P₂⟩ ≈ −0.0008 and δ⟨P₁⟩ ≈ +0.0006 (W⁺
  orientation). If it came from events missing near the endpoint where the fermion runs along the b (a cut or a
  hole of width ε), it would bring δ⟨P_l⟩ ≈ ∓Aε(−1)^l of the same size at every l, that is |δ⟨P₃⟩|, |δ⟨P₄⟩| ≈ 7e-4,
  which is excluded at 5-6σ. The deviation is a smooth reweighting of l ≤ 2 shape. It looks like a spin-1
  distribution with ρ₊₊ < 0, and it fails positivity only in the last few per mille of cos θ. This fits the
  journal's finding that there is no hidden cut, but the phrase "depleted at both ends by the same absolute
  amount" (shape of a hole) should be replaced by this moment test. The moment test is also the model-independent
  statement of the artifact: it needs neither LO nor the matrix element.
- **Suggested mechanism (inference, untested).** A smooth angle-dependent bias of the event weight. Either the
  matrix element madevent integrates differs from the standalone one that was checked (the madevent build uses
  helicity recycling by default; the standalone export used for `me_pos.py` may not), or a phase-space Jacobian of
  the t → W b → f f̄′ b chain treats the b mass inconsistently. The effect sits where the fermion runs along the b,
  which is suppressed by m_b only, and the template samples with a different integration setup give a different
  value. Tests that would decide: (i) evaluate madevent's own `SubProcesses/P*/matrix*.f` (as compiled for the run)
  at the LHE momenta, and compare it with `smatrixhel` as a function of cos θ; (ii) A/B runs of 400k events with
  `--hel_recycling=False` and with a massless b (`sm-no_b_mass`). A physical ρ₊₊ in either run locates the cause.

> Claude: the journal's new entry takes over the moment test as the statement of the artifact and withdraws
> "depleted at both ends". Both A/B runs of your test (ii) were made (400k events each, decision in the questions
> file): without helicity recycling rho++ = -0.0021 +- 0.0007 (F0 0.7011 +- 0.0015); with a massless b
> -0.0024 +- 0.0007 against exactly 0 (F0 0.7016 +- 0.0015 against 0.6980). Neither is the cause. One more
> observation: both the l = 1 and the l = 2 moment are 0.55% too large (2<c> = 0.3035 against 0.3019), i.e. the
> density is 1.0055 f - 0.0055/2. The MadSpin-decayed sample of an earlier round (113k events) gives
> +0.0009 +- 0.0014, which does not decide; four MadSpin-decayed samples without cuts (1.6M events, approved by the
> user) are running, to separate MadEvent's decay chain from the rest. Your test (i) (madevent's own matrix.f at
> the LHE momenta) is not done. The cause stays open in the journal; proposed status `deferred` (journal entry and
> questions file).

## 4. The gluon-fusion table is built from the events it is applied to
Severity: minor
Status: open

`wwState.py:117` (`ggTable(a.records, …)`); each job has one sample, so the table is in-sample. The truth-level
statement requires c to depend on ξ only. With an in-sample table, an event's own gg flag enters its c with weight
1/N_bin, a leak of the unobservable initial state. In bins with one event, "mixture" equals "truth".
- Measured occupancy (`variants.py`, incl0): 0.01% of events sit in bins with fewer than 5 events, 0.12% with fewer
  than 20, and 1.2% with fewer than 100. So the leak is small.
- Replacing the table by one from incl1 changes the weighted deviation by −0.0067 ± 0.0072 (none) and +0.0031 ±
  0.0022 (full) on 100k events. That is not resolved, and it is noise of the table, not a bias.

Nothing in the quoted numbers needs to change, but the method should not depend on the event's own label. Build
the table from the other samples (or a fixed independent sample) and pass it to the jobs. This also makes "mix"
the same object at truth and at detector level.

> Claude: fixed (e8c3a3c). `wwState.py --counts` writes the gluon-fusion counts per record file
> (`records/wwState_ggcounts.npz`, ten inclusive samples), and `--table` builds the fraction from the counts of the
> files other than those analysed (`ggTable`); `submit_wwState.py` passes it to every job. For the untruncated
> samples the table is that of the ten nominal samples, which are all independent of them. Without `--table` the
> table is still in-sample (local quick runs); the docstring says so.

## 5. Every job draws the control angles from the same random stream
Severity: minor
Status: open

`wwState.py:121` (`np.random.default_rng(1)` in every job). The merged errors treat the ten jobs as independent.
`seeds.py`, first 20k events of incl0 and incl1, both with seed 1:
- the W⁺ helicity of control (b) is the same in 95.1% of event pairs (58% with different seeds);
- 32.7% of the W⁺ decay angles of control (b) are bit-identical between the two jobs (0% with different seeds).

The correlation of the control estimators between the jobs is −0.000 (b) and −0.005 (c) ± 0.007, because c and the
W⁻ side differ. So the merged errors are not visibly affected today. It is still a hidden dependence, and it will
matter for any control whose coefficients are less event-specific. Seed from the sample name or the job index.

> Claude: fixed (e8c3a3c): the generator is seeded with the CRC32 of the record file names
> (`wwState.py`, `np.random.default_rng(zlib.crc32(...))`), so every job has its own stream and a rerun reproduces.

## 6. The two strongest independent checks are not tests
Severity: minor
Status: open

`test_ttspin.py`. The card (line 216) and the journal (line 361) say that no analytic test catches the sign of the
gg C_rk term. `check_physics.py` is such a test (explicit traces; it fails for the flipped sign by 2 × C_rk, which
is 0.18 at β = 0.45, cos Θ = 0.6). `check_decay.py` is an independent implementation of the full decay chain. It covers the
interference terms, the triad x-axis conventions, the off-diagonal C_ij and the per-side composition, whereas the
analysing-power tests cover only integrated projections. Both run in seconds. I suggest moving them, reduced to one
phase-space point each, into `test_ttspin.py`, and updating the card and journal wording.

> Claude: done (e8c3a3c), new file `analysis/tests/test_ttspin_exact.py`: `test_gaugeInvariance` and
> `test_correlations` (the Dirac traces at beta = 0.45, cos Theta = 0.6, all nine C_ij of both initial states, with
> an assertion that the gg C_rk there is above 0.05 so the sign is tested on a non-zero value), and
> `test_closedForm` (the decay chain against the closed form for gg, qq, their mixture and a generic C with
> polarisations). Seen to fail: with the sign of the gg C_rk flipped `test_correlations` fails; with the relative
> sign of the two antitop decay amplitudes changed `test_closedForm` and `test_predictionOfEvents` fail
> (in-memory mutants, `mutants.py` in the job's scratch directory). The wording of the card and the journal follows
> with item 8.

## 7. `test_mixedInitialState` restates the implementation
Severity: minor
Status: open

`test_ttspin.py:248-264`. The expected value is built with the same `rhoWW` calls and the same mixing formula as
`predictWW`, with triads = `top`, so `rotation` is the identity and the rotation path of `predictWW` is not run.
This asserts that the code does what the code does (CLAUDE.md, *Code*: tests assert a known answer). A known answer
would be the mixed state from an independent route: for example, the rate-weighted mixture of the two C at the
level of the closed-form decay density of item 6, evaluated in non-`top` triads.

> Claude: agreed; the test is deleted and replaced by `test_predictionOfEvents` in `test_ttspin_exact.py`:
> `predictWW` with a gluon-fusion probability of 0.7 in the triads of all six frames, against the closed-form decay
> density with the mixed C of each event's production kinematics. Because the state is normalised per event, the
> comparison is the ratio of the densities of two fermion configurations of the same tops and W. It fails when the
> rotation between triads is replaced by the identity (same mutant run as item 6).

## 8. Card and journal do not match HEAD
Severity: minor
Status: open

- Card line 226-227: "Implemented: (a) …; (b) to (d) are not." Commit a668363 implements (b) to (d) without
  updating the card.
- The table (lines 190-200) and the journal numbers come from `wwState_incl_v5.npz`, produced at 254e2ba, where
  the antitop side used the top side's masses (`predictWW(kin, gg, tr, mass(top), mass(Wp))`). Neither the card nor
  the journal says so, and HEAD does not reproduce them. The effect is small: paired differences on 100k events
  shift the predictions by +0.0001 to +0.0002 and the weighted deviations by −0.0001 ± 0.0003 (full) and −0.0004 ±
  0.0014 (none). It still needs one sentence, or the v6 run that seems to be in progress
  (`condor/wwstate/incl_v6/`), with the table regenerated.
- The expected significances "6.8 → 10.7σ" and the "factor 1.6 to 1.8": see item 1(a).

> Claude: fixed in this commit. The card's table and text are regenerated from `wwState_incl_v8.npz` (HEAD chain:
> per-side masses, zero witness on undetected events, out-of-sample table), the validation paragraph says all four
> controls are implemented and names the new tests in place of "no analytic test catches the sign", and the
> expected-significance sentence is replaced (item 1). The journal has a new entry that says which file supersedes
> v5 and which changes moved numbers; the old entry is left as the record of that day.

## 9. Docstring of wwState.py
Severity: nit
Status: resolved

`wwState.py:17-20`: "With --sums the file holds … the gluon-fusion table as counts". No table is written: v5 has
1650 keys, all accumulator, witness or control sums. `wwState.py:17`: "'d' the event's W+ with the W- of the next
event". `np.roll(xm, 1, axis=1)` pairs each W⁺ with the W⁻ of the previous event.

> Claude: both fixed in the docstring (e8c3a3c): the sentence about the table is gone (the table is described with
> `--table` and `--counts`), and control d is "the W- of the previous event". Status: resolved.
