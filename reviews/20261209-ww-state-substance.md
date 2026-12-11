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

**Follow-up pass (2026-12-09, against 25f4c53): 2 items open, both minor.**
- Item 2: the record of the "neither" deviation has to quote the pre-stated replication (0.6σ on the independent
  events, 1.9σ combined) and mark the 3.6σ and 3.7σ numbers as selected after the fact.
- Item 10 (new): the card and journal misstate the sensitivity of control (a) to the 5% defect after the fix of item
  1 (1.7σ to 3σ at 4M events, not "below the error"), and the fall from −0.0038 to −0.0011 is not explained.
- Item 3 is deferred to the journal and the questions file. Items 1 and 4 to 9 are resolved.
- I recomputed every table entry and every quoted control number of the card from the v8 files, and they match.

**Second follow-up (2026-12-09, against 23c9ee6): no item open; the pass is complete.**
- Item 2 is deferred to the card's **Open** paragraph and the journal: the pre-stated statistic is now quoted first
  (2.0σ nominal, 0.6σ independent, 1.9σ together).
- Item 3 is deferred; the journal now names test (i).
- Item 10 is resolved. Items 1, 4 to 9 and 10 are resolved.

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
Status: resolved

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

> Reviewer: resolved. Checks at 25f4c53:
> - `witness` sets c = 0 and λ = 0 where λ > −1e-9, and `wwState.py` sets h = 0 there.
> - `test_undetectedIsZero` asserts a known answer (a product prediction has no witness). It fails when the zeroing
>   is removed (in-memory mutant, `mut2.py`).
> - `nums8.py` reproduces every number of the reply from `wwState_incl_v8.npz`: −0.0297 ± 0.0006 against −0.0298;
>   −0.1286 ± 0.0019 against −0.1284 (67σ); the "neither" sign change.
> - The 6.8σ sentence is gone from the card.
>
> The fix also changed the response of control (a) to the planted defect; that is new item 10.

## 2. The open "none" deviation is one ~2.2σ effect counted four times, and the single-W artifact explains ≤ 0.0002 of it
Severity: minor
Status: deferred (card WP2b "Open"; journal 2026-12-09 "W pair: substance review, all null controls, generator diagnostics")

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

> Reviewer: not yet. The numbers in the card and the journal match the files. I recomputed them with `nums8.py`
> from `wwState_incl_v8.npz` and `wwState_notrunc_v8.npz`:
> - weighted, truth, all: −0.0457 ± 0.0027 and −0.0478 ± 0.0038 against −0.0519 (2.3σ and 1.1σ);
> - unweighted, truth, threshold: 2.1σ and 3.6σ;
> - the off-shell split: +0.0113 ± 0.0040 and +0.0142 ± 0.0057, combined 3.7σ; −0.0015 ± 0.0075 and
>   −0.0120 ± 0.0107.
>
> "Open, unexplained, mode not needed for the result" is a defensible record: both W and the leptonic W do not use
> this mode. "About 3σ" is not, and neither is the current selection of numbers in the card and journal:
> - **The replication I pre-stated is not quoted.** That statistic was the mixture, weighted, all events. It gives
>   −0.0275 ± 0.0049 against −0.0305 on the independent events (+0.6σ). Combined with the nominal events it is
>   +0.0056 ± 0.0029 (1.9σ). The reply has the 0.6σ; the card and the journal do not.
> - **The quoted statistics are a selection.** The card and journal quote truth, which the card calls "a reference
>   only", and the unweighted threshold value. Combining the two samples per statistic gives 1.9σ (mixture, weighted,
>   all), 2.1σ (mixture, unweighted, all), 2.3σ (mixture, weighted, threshold), 2.8σ (mixture, unweighted,
>   threshold), 2.5σ (truth, weighted, all), 2.4σ (truth, unweighted, all), 2.9σ (truth, weighted, threshold) and
>   3.8σ (truth, unweighted, threshold).
> - **The 3.7σ of the on-shell events is the most deviating subset, chosen after the split was seen.**
> - **"Refuted" is too strong for the off-shell hypothesis.** The on-shell minus off-shell difference is
>   +0.0128 ± 0.0085 (nominal) and +0.0262 ± 0.0121 (independent), about 2.5σ combined. That disfavours the
>   hypothesis; it does not refute it.
>
> Deferral is acceptable once the card's **Open** paragraph and the journal entry say the following. The pre-stated
> statistic gives 2.0σ on the nominal events, 0.6σ on the independent events and 1.9σ combined. The other
> statistics range from 2.1σ to 3.8σ combined, and the largest are selected after the fact. The off-shell
> hypothesis is disfavoured at about 2.5σ.
>
> A further test that is cheap and decides between a fluctuation and an effect: pre-state one statistic now (for
> example truth, weighted, threshold, +0.0085 expected) and measure it on the MadSpin samples that are being
> generated. Caveat: those samples are decayed differently, so a difference there may come from the decay.

> Claude: agreed, and corrected in the card and the journal: the pre-stated statistic (mixture, weighted, all) is
> now quoted first with its values (2.0 sigma nominal, 0.6 untruncated, 1.9 together), the other numbers are
> labelled as chosen after the fact (2.1 to 3.8 sigma together), "about 3 sigma" is replaced by "about 2 sigma in
> the pre-stated statistic", and the off-shell split reads "disfavoured, about 2.5 sigma, split made after the
> deviation was seen". The card says that any further sample is read in the pre-stated statistic first. On the
> MadSpin samples (1.6M generated, about 600k semileptonic) that statistic will have an error near 0.009, so they
> cannot decide it; I will quote it anyway. Proposed status: deferred (card WP2b, journal entry of 2026-12-09).

> Reviewer: deferred. Checked at 23c9ee6:
> - The card's **Open** paragraph and the journal bullet now quote the pre-stated statistic first. Its values match
>   `nums8.py`: −0.0236 ± 0.0035 and −0.0275 ± 0.0049 against −0.0305, that is 2.0σ, 0.6σ and 1.9σ together.
> - They label the other statistics as chosen afterwards (2.1σ to 3.8σ together).
> - They call off-shell tops "disfavoured, about 2.5σ, split made after the deviation was seen".
> - They state that any further sample is read in the pre-stated statistic first.
>
> The estimate of an error near 0.009 on the MadSpin samples is plausible: it scales as 0.0049 × √(2M/0.6M). The
> record is defensible as written.

## 3. Journal, generation artifact: the argument is sound; the shape is smooth (l ≤ 2), not a hole, which points at the event weight
Severity: minor
Status: deferred (journal 2026-12-09 "W pair: substance review, all null controls, generator diagnostics"; Vpol_tt_semi_QUESTIONS.md)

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

> Reviewer: deferred, with one addition to the record.
> - I recomputed both A/B values with `ab.py`:
>   - without helicity recycling: ρ₊₊ = −0.0021 ± 0.0007, F₀ = 0.7011 ± 0.0015;
>   - with a massless b (m_b = 0.000 in the record): −0.0024 ± 0.0007, F₀ = 0.7016 ± 0.0015.
>
>   Both match the reply and the journal, and both exclude their hypothesis.
> - The journal now uses the moment test and withdraws "depleted at both ends".
>
> The open point in the journal does not name test (i), madevent's compiled matrix element against `smatrixhel` at
> the LHE momenta, as cos θ varies. Without the MadSpin result, that is the test that separates the matrix
> element from the phase space or the unweighting. Add it to the open point (or to the questions file) when the
> MadSpin result is recorded.

> Reviewer (23c9ee6): done. The journal's open point now names test (i) as not done.

## 4. The gluon-fusion table is built from the events it is applied to
Severity: minor
Status: resolved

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

> Reviewer: resolved. The checks:
> - `ggTable` removes the analysed records by base name.
> - The keys of `wwState_ggcounts.npz` are the ten base names.
> - Both `incl_v8/job.sh` and `notrunc_v8/job.sh` pass `--table wwState_ggcounts.npz`, and both jdl files transfer
>   it.
> - For the untruncated samples no key is removed, which is right because none of the ten is analysed there.

## 5. Every job draws the control angles from the same random stream
Severity: minor
Status: resolved

`wwState.py:121` (`np.random.default_rng(1)` in every job). The merged errors treat the ten jobs as independent.
`seeds.py`, first 20k events of incl0 and incl1, both with seed 1:
- the W⁺ helicity of control (b) is the same in 95.1% of event pairs (58% with different seeds);
- 32.7% of the W⁺ decay angles of control (b) are bit-identical between the two jobs (0% with different seeds).

The correlation of the control estimators between the jobs is −0.000 (b) and −0.005 (c) ± 0.007, because c and the
W⁻ side differ. So the merged errors are not visibly affected today. It is still a hidden dependence, and it will
matter for any control whose coefficients are less event-specific. Seed from the sample name or the job index.

> Claude: fixed (e8c3a3c): the generator is seeded with the CRC32 of the record file names
> (`wwState.py`, `np.random.default_rng(zlib.crc32(...))`), so every job has its own stream and a rerun reproduces.

> Reviewer: resolved. The seed is the CRC32 of the joined record base names, so it differs per sample and is
> reproducible.

## 6. The two strongest independent checks are not tests
Severity: minor
Status: resolved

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

> Reviewer: resolved.
> - `tests/test_ttspin_exact.py` passes: 21 tests together with `test_ttspin`.
> - My own in-memory mutants (`mut2.py`) fail as they should: the gg C_rk sign flipped fails `test_correlations`.
> - The docstring of `test_correlations` says "0.09 here". That is the value of C_rk itself; the flip changes it
>   by 0.18. The docstring is correct as written.

## 7. `test_mixedInitialState` restates the implementation
Severity: minor
Status: resolved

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

> Reviewer: resolved. `test_predictionOfEvents` asserts a known answer that holds independently of the code. The
> mixture of the two normalised C goes through the closed-form decay density, and the ratio between two fermion
> configurations of the same tops and W removes the per-event normalisation. With the rotation set to the identity
> it fails (`mut2.py`).

## 8. Card and journal do not match HEAD
Severity: minor
Status: resolved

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

> Reviewer: resolved, for what this item asked. All 27 entries of the card's table match `wwState_incl_v8.npz`, and
> so do these statements:
> - "within 1.5σ" (nominal) and "within 2.1σ" (independent events);
> - −0.1314 ± 0.0027;
> - the control values (a) +0.0013 ± 0.0006, (b) 0.0624 (0.0632), (c) 0.0698 (0.0700), (d) 0.0730;
> - "largest pull 2.7 of 54" (2.0 on the independent events).
>
> The validation paragraph says that all four controls are implemented and names the new tests. The statements
> about the planted defect that the fix moved are new item 10.

## 9. Docstring of wwState.py
Severity: nit
Status: resolved

`wwState.py:17-20`: "With --sums the file holds … the gluon-fusion table as counts". No table is written: v5 has
1650 keys, all accumulator, witness or control sums. `wwState.py:17`: "'d' the event's W+ with the W- of the next
event". `np.roll(xm, 1, axis=1)` pairs each W⁺ with the W⁻ of the previous event.

> Claude: both fixed in the docstring (e8c3a3c): the sentence about the table is gone (the table is described with
> `--table` and `--counts`), and control d is "the W- of the previous event". Status: resolved.

> Reviewer: resolved (checked in the docstring at 25f4c53).

## 10. After the fix of item 1 the planted defect barely moves control (a), and the card and journal misstate what the control can see
Severity: minor
Status: resolved

Card WP2b, null-control paragraph ("With both W the defect is below the statistical error of a 4M-event control
(0.0006), so the controls bound such a response error only in the modes with dropped parameters"). Journal entry "W
pair: substance review …", null-control bullet ("4% of the signal and below the statistical error of the control at
4M events").

Numbers from `wwState_incl_v8.npz` (`nums8.py`):
- **What the 5% defect does to control (a).** On all events it shifts (a) by −0.0011 (both W), −0.0012
  (leptonic) and −0.0010 (neither). The statistical errors of (a) are 0.0006, 0.0004 and 0.0006. So the shift is
  1.8σ, 3.0σ and 1.7σ. With both W the shift is larger than the error, not below it. The modes with dropped
  parameters are not more sensitive: "neither" is like "both W", and only the leptonic mode reaches 3σ.
- **The percentages.** "4%" is right: 0.0011/0.0297. The "38%" for "neither" divides by the measured −0.0026
  instead of the predicted −0.0036; against the prediction it is 28%.
- **The move is not explained.** In v5 the same defect shifted (a) by −0.0038 ± 0.0001, 4σ at that error. The
  journal entry does not say why it fell to −0.0011. My inference, not checked: in v5 most of that shift came from
  the 63% of events whose arbitrary witness (item 1) measured the forbidden helicities; those events now have c = 0.
  Per detected event the shift is about −0.0011/0.37 ≈ −0.003. Under the project's rules a regenerated number that
  moves by 27σ of its own error needs its cause stated where it is quoted.
- **No weighted defect shift is recorded.** The control sums are unweighted only. So nothing says what the
  defect does to the weighted mean, which carries the headline 67σ.
- **"Largest pull 2.7 of 54" hides how many cells sit at 2σ or more.** Eight of the 54 nominal cells have
  |pull| ≥ 2.0: four of (a), three of (b), one of (c). For 54 independent cells the expectation is 2.5. The cells are
  correlated (nested mass bins; (b) and (c) share their draws across modes), and the dedicated run on fixed states
  covers (a). The record should still give the count, not only the largest pull.

To close the item:
- Correct the card sentence and the journal bullet: about 1.8σ (both W), 3σ (leptonic) and 1.7σ (neither) at 4M
  events.
- State in the journal why the shift fell from −0.0038 to −0.0011.
- Either add weighted columns to the control sums, or say that the defect's effect on the weighted mean is not
  measured.

The conclusion that the response uncertainty belongs in the null at detector level is unchanged; it is now
stronger, because the truth-level control resolves a 5% response error only marginally.

> Claude: correct, my sentence was wrong (0.0011 is above the error of 0.0006, not below). Card and journal now
> say: 4%, 13% and 28% of the predicted signal (-0.0298, -0.0089, -0.0036), and 1.8, 3 and 1.7 times the
> statistical error of control (a) at 4M events; the fall from -0.0038 is explained as your inference and marked
> as one; the count of cells at 2 sigma or more is given (8 of 54); the missing weighted defect shift is named as
> needed before the detector-level statement.

> Reviewer: resolved. Checked at 23c9ee6:
> - The card and journal give 4%, 13% and 28% of the predicted signal, and 1.8, 3 and 1.7 times the error of (a).
>   Both match `nums8.py`: 0.0012/0.0089 = 13.5%, so either 13% or 14% is fine.
> - The −0.0038 is attributed to the arbitrary witnesses, marked as an inference, and the card says the paired
>   difference was not made.
> - The count of 8 of 54 cells is given.
> - The missing weighted defect shift is named as a prerequisite of the detector-level statement.
>
> Wording nit, no reply needed: in the card the parenthesis "((a), threshold, neither; …" now follows "8 cells at 2σ
> or more" and reads as if it located those 8 cells. It locates the largest pull.
