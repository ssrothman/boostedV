# Design check: the flow-correction weight of qq̄ events

Reviewer: general-kit:reviewer, 2026-12-11. Method card only.

Inputs:
- The card: `planning/shower_production/pilot_lhe.md`, "Method card … the flow-correction weight of qq̄ events".
- Plan entries: 3.1 (weights), 4.2, 4.3 and 4.5.
- The vibegraph source the card cites, in `vpolgen/tools/vibegraph/vibegraph-lib/src`:
  - `proton.rs` `select_event`;
  - `helas/eval/compile.rs` `select_config_and_flow`, `config_groups` and `config_tag`;
  - `helas/eval/run.rs` `filled_amp2`;
  - `lhef/resonance.rs` `mask_unadmitted`;
  - `hadronic.rs` `compile_configuration_weights`.
- The 17 run cards of `S/cards/`.

**Verdict: the weight is well defined and a valid importance weight, and the card reads the generator's rule
correctly; no blocking or major finding.** Five minor items and one nit:
- the toggle has no defined meaning for the other 84 EFT hypotheses (1);
- the stop rule of the reliability criteria can stop the work for a statistical fluctuation or an implementation bug
  (2);
- the E1 and E3 rule is not tested with power (3);
- overwriting the EOS pilot chunks is the user's decision (4);
- the plan does not yet say where a record user takes the weight from (5).

## Checked and clean
- **(1) The generator's rule, from the source.**
  - **Order of the draws.** `select_event` draws the flavour group, then the member and beam ordering, then the
    helicity (from `hel_m2`, `u[2]`), and only then the configuration and flow (`u[3]`, `u[4]`).
  - **Helicity sum.** The configuration draw uses `amp2` from `eval_diagonals`. In `filled_amp2` each row of the
    helicity program closes a coherent sum per configuration and adds its |·|², so AMP2 is summed over helicities and
    independent of the drawn helicity.
  - **Grouping.** `config_tag` keys a configuration on (momentum split, colour, mass, width) of its propagators. So:
    - SM g and C_tG diagrams are one coherent configuration;
    - SM γ and the C_tW γ dipole are one;
    - the s-channel γ and Z are two (different mass);
    - the γ/Z merge applies only to spacelike lines, which qq̄ → tt̄ does not have;
    - contact diagrams carry no configuration.
  - **Masks.**
    - `channel_cuts` runs only when `config_weights` is set, that is for sde_strategy 2; all 17 run cards have 1.
    - There are no `$` vetoes.
    - `mask_unadmitted` tests forced lines only, which all configurations of our chain share.
    - With no matching (`ickkw` absent), `clustered` is `None`.
    - The diagonals are evaluated at the drawn term's μ_R (`apply_scale_to`), consistent with taking α_s from
      AQCDUP.
  - **Nothing else enters.**
    - Each W decay is one diagram, and the decay quarks' flow is fixed (502), so the configurations are those of the
      production.
    - c c̄ and s s̄ share the group evaluator of u ū and d d̄ (identical matrix element), and the exchanged ordering
      is a rotation.
    - The proton has no b (`maxjetflavor` 4 in all cards).
    - The card's claim "the decays cancel" holds only for the colour factor: per configuration, the spin correlations
      differ. The standalones of the full 2 → 6 chain contain them, so p_gen is right as defined.
- **(2) A valid importance weight.**
  - At fixed kinematics, p_gen · p_true/p_gen + (1 − p_gen)(1 − p_true)/(1 − p_gen) = 1. No distribution moves, as
    long as the label was drawn with p_gen.
  - p_true > 0 always, since electroweak exchange is always present, and the octet weights are positive.
  - **The weight is bounded.** With uncoloured a = |A_γ|² + |A_Z|², b = |A_γ + A_Z|² ≤ 2a and gluon g:
    p_true/p_gen = 9b(a + g)/(a(9b + 2g)) ≤ 9b/(2a) ≤ 9.
    This holds at E1 and E3 too: the dipoles sit inside the same two terms. So a tiny p_gen cannot produce large
    weights.
  - The measured maximum of 8.0 is consistent, and "largest weight ≤ 9" is a known answer worth asserting.
- **The target.** p_true is the basis-independent probability of the colour-singlet state. The flow-amplitude ratio
  (0.057 at c = 0) is not a probability, as the singlet-pair card already states. Calling 0.662% "exact" is right for
  this definition.
- **(3) E samples against the reweighted nominal.** Both sides aim at the same target, p_true at E's point. The
  nominal's correction p_true(h)/p_gen(SM) keeps mean 1 at fixed kinematics.
  - The E1 identity p_true(E1) = p_true(SM)/r_E1 is exact: C_tG touches neither the electroweak amplitude nor the
    decays.
- **(5) Collapse.** The copies are byte clones, so a copy group never mixes flows. The weight is written after the
  collapse, and the readers join by event id, so neither shower's weight handling enters.

## 1. With the toggle on, every hypothesis other than SM, E1 and E3 silently gets the wrong target
Severity: minor
Status: resolved

Where: card "E1, E3 and the nominal", "Stored as"; plan 3.1 (weights).

**The problem.** The nominal's `flow_ew` targets p_true(SM). A user who switches the correction on and reweights to
any of the 86 hypotheses h multiplies `rw_h` by `flow_ew`/XWGTUP (or by `wFlow`). That gives the singlet share
p_true(SM)·r-weighted, not p_true(h).
- p_true(h) = 1 − |M_oct(h)|²/|M(h)|² differs from p_true(SM) whenever h changes the octet amplitude, the singlet
  amplitude, or the decays (which multiply both):
  - octet: C_tG and the colour-octet four-quark operators;
  - singlet: C_tW and the singlet four-quark operators;
  - decays: C_tW, C_HQ(3) and others.
- The card stores the E1 and E3 targets in the npz only, and says nothing of the others. The toggle is therefore
  ambiguous for the main use of the nominal, EFT reweighting.

**What can be derived without new evaluations.**
- For a hypothesis that changes only the octet production (C_tG, octet four-quark): p_true(h) = p_true(SM)/r_h, as
  for E1.
- For everything that touches the decays, or both colour states: no closed form.

Fix, either:
- compute p_true(h) for all 86 hypotheses. That is one octet-only standalone per hypothesis per qq̄ event, about
  86 ms, so about 17 CPU-h per 4M sample [I: from the card's 1 ms per evaluation and 18% qq̄]. Store it in the npz;
  or
- define the toggle as valid at the SM point and at the E1 and E3 points only. Write that rule next to the weight
  (format note and record docstring), and make the reader refuse a flow-corrected weight for any other hypothesis.

Also give the E1 identity cross-check a tolerance tied to its conventions. `r_E1` comes from the in-run weights,
which match the standalone at zero top width. The p_true standalones use the sample's widths, and the physical width
shifted 43 of the 86 ratios by up to 9.2×10⁻⁴ in the E product check. Either evaluate both at the same width, or
state that tolerance.

> Claude: Accepted; the lead's decision is to store p_true(h) for all 86 hypotheses. The revised card ("Every
> stored hypothesis") defines the toggle for hypothesis h as rw_h × p_true(h)/p_gen(SM), or the complement for s = 0.
> One change to your fix: an octet-only standalone cannot be built for the octet four-quark hypotheses, because their
> contacts have no propagator to select. So p_true(h) comes from the colour projection of one patched full NP ≤ 1
> standalone: |M_singlet|² ∝ Σ_hel |J_O + 3J_S|² in MadGraph's flow basis, which is zero for the pure gluon amplitude
> and all of |M|² for a pure photon. Its known answers, each with a planted defect:
> - the projection equals 1 − |M_g|²/|M_full|² at SM, E1 and E3 to 10⁻¹⁰;
> - the E1 identity to 10⁻¹⁰ with both ratios from the standalone at the same widths. Against the in-run rw_ctGRe_p1
>   it holds to 10⁻³, which is the width-convention tolerance you quote;
> - flavour nulls: C_tu on dd̄ and ss̄, C_td on uū and cc̄, unchanged to 10⁻¹²;
> - the reader on a synthetic side record, which refuses missing `pTrue_<h>`.
>
> Cost: the unpatched 2 → 6 standalones measure 1–5×10⁻⁵ s per event, not 1 ms. I expect about 1 CPU-h per 4M sample
> [I]; it will be measured before running, and reported to the lead first if above 40 CPU-h.

> Reviewer: resolved. Checked in the card (lines 320–350).
> - **The projection is the exact singlet probability, not an approximation.**
>   - With CF = [[9, 3], [3, 9]], the colour-summed singlet part is |⟨S|M⟩|²/⟨S|S⟩ = |3J_O + 9J_S|²/9 =
>     |J_O + 3J_S|². The denominator J†·CF·J is the full colour sum, so the ratio needs no "∝". The factor 3 of the W
>     pair is common to both.
>   - The 1/N_c terms are kept exactly: the gluon's −1/(2N_c) singlet-flow component cancels its octet-flow part
>     (A/2 − 3·A/6 = 0). Octet four-quark contacts cancel in the same way, since they carry the gluon's colour
>     structure.
>   - Interference between the singlet operator, γ and Z sits inside J_S and is kept. Singlet–octet interference
>     vanishes after the colour sum.
>   - Operators in the decay multiply both flows per helicity of the full 2 → 6 amplitude, so they are included.
>   - This holds for any colour structure the UFO gives a vertex, including Fierz-rearranged four-quark ones: the
>     projection uses MadGraph's own JAMPs.
> - **The known answers check the normalisation, the flow labels and the sign.** The SM/E1/E3 equality to 10⁻¹⁰
>   fails if the two JAMPs are mislabelled, the factor 3 is wrong, or J_O + J_S is used. The E1 identity at equal
>   widths settles my tolerance point.
> - **They do not exercise a contact term,** which is the reason for this departure. That is new item 7.
> - **Cost.** 86 × 1–5×10⁻⁵ s on 720k qq̄ events is about 0.2–0.9 CPU-h per 4M, consistent with the reply. My 17 CPU-h
>   came from the card's earlier 1 ms per evaluation.

## 2. Reliability criteria: the stop rule can trip on a fluctuation or on an implementation bug, and (d) is a cost
Severity: minor
Status: resolved

Where: card "Reliability criteria", "Planted defects".

- **Multiple testing.** (c) requires a χ² probability > 0.01 "in every binning of every set": 4 binnings on up to 6
  sets, up to 24 tests. With a correct rule, at least one fails with probability up to 1 − 0.99²⁴ ≈ 21% (less for
  correlated binnings). A failure stops the work and declares the weight unreliable. Use one combined statistic per
  set, or a Bonferroni threshold, fixed now.
- **A failure cannot tell its cause.** (c) fails equally for a wrong rule and for a bug in the label s or in a
  standalone (colour factors, beam orientation, α_s). Only the first means "not reliable". Add implementation checks
  that are read before (c), each with a planted defect:
  - s = 1 on every event of a pure-EW qq̄ sample and s = 0 on every event of a QCD-only one (both exist from the
    singlet-pair card);
  - the closure |M_g|² + |M_EW|² = |M_full|² to 10⁻⁶, which the card lists among the standalones but not as a
    criterion;
  - p_gen reproduced on the 2 → 2 reference set, where the rule fits with χ² 8.6/10.
- **Power "in expectation".** A set counts if the planted relation 2p/(9 − 7p) would be rejected at p < 0.01 in
  expectation. That is about 50% power: half the time the planted defect passes on a counting set. Ask for 90%
  (a non-centrality of about 28 instead of about 13 at 10 degrees of freedom).
  - Scaling the 2 → 2 result (χ² 97.8/10 with about 500 singlet events, non-centrality about 88) [I]:
    - the 100k boosted set (about 125 singlet events, about 22) passes the 50% rule but not 90%;
    - the 200k set (about 44) passes both.
- **(d) is a cost, not reliability.** The weight is unbiased whatever its N_eff loss.
  - A "target" that is expected to be missed, with no consequence, is not a criterion.
  - Report the 3% loss of the qq̄ events (about 0.5% of a sample) and the largest weight (bounded by 9) to the user as
    the price of the toggle, and drop (d) from the reliability criteria.

> Claude: Accepted, with the lead's decision; card "Reliability criterion".
> - It is now one combined criterion, run in order:
>   - implementation checks first, each with its planted defect: (I1) s = 1 on a pure-EW qq̄ sample and s = 0 on the
>     QCD-only one; (I2) the closure to 10⁻⁶; (I3) p_gen on the 2 → 2 reference set;
>   - then (c), then (a) and (b).
> - A failure of step 1 is a bug, fixed and rerun; only (c) failing with every available p_gen declares the weight
>   not reliable.
> - (c) runs on 4 counting sets × 4 binnings = 16 tests at a Bonferroni threshold of 6.25×10⁻⁴ (α = 0.01).
> - Power is 90% at that threshold for the planted relation, in the p_true binning, checked before looking. A short
>   set is enlarged first; the boosted SM set is being raised to 200k (20 chunks submitted).
> - (d) is dropped as a criterion and reported as the price of the toggle.
>
> Measured so far [M]: on the 198k resolved SM set the rule passes every binning (smallest probability 0.25) and the
> relation fails at 6.5×10⁻¹¹ in the p_true binning. The N_eff loss of the qq̄ events is 3.1% and the largest weight
> 8.8.

> Reviewer: resolved. Checked in the card (lines 391–441).
> - **Order of the checks.** The implementation checks come first, each with a planted defect, so a bug no longer
>   reads as "not reliable".
> - **Threshold.** Bonferroni over the 16 tests (0.01/16 = 6.25×10⁻⁴) bounds the false stop at 1%.
> - **Power.** At that threshold and 10 degrees of freedom, 90% power needs a non-centrality of about 38. The resolved
>   set's rejection of the relation at 6.5×10⁻¹¹ is far beyond that.
> - **The criterion was not tuned to the result.** The rule's smallest probability, 0.25, passes the old threshold
>   (0.01) as well as the new one, so the loosening changed no outcome.
> - **(d)** is now reported as a price, not used as a criterion.

## 3. The E1 and E3 rule is tested only by code reading
Severity: minor
Status: resolved

Where: card "Reliability criteria" (test sets), "Definition" (evaluated at the generation point).

At E1 and E3, p_gen rests on the coherent grouping of the operator's diagrams into the gluon, and into the γ and Z,
configurations. The source supports this (`config_tag`), but no counting set tests it:
- the dedicated sets are SM only;
- the E1 and E3 pilots have a few tens of singlet events at most, which the card's own power rule excludes.

An incoherent grouping would change p_gen at E1 through |A_g + A_ctG|² against |A_g|² + |A_ctG|², and that would go
undetected. The fix costs about 2 CPU-h per point: a qq̄-only 2 → 6 set at C_tG = 1 and one at C_tW = 1 (with its
width), as for the SM. Otherwise, state that the E-point rule rests on the code reading.

> Claude: Accepted, with the lead's decision (item 3): qq̄-only sets at the E1 and E3 points, about 200k events
> each, are submitted (`vgQQE1`, `vgQQE3`, the E cards with initial states qq̄ only; grids σ = 1.774 and 2.393 pb).
> They are counting sets of (c), so the coherent grouping is measured, not only read from the code.

> Reviewer: resolved. Checked in the card (lines 401–408). Both sets are under the same power condition.

## 4. Overwriting the pilot chunks on EOS is the user's decision, not the lead's
Severity: minor
Status: resolved

Where: card "Decision for the lead".

The user-level `CLAUDE.md` lists "anything that deletes or overwrites data" among the things to ask first. Rewriting
the boosted, resolved, E1 and E3 pilot chunks in place is an overwrite. The side-record option needs no permission.
Put the choice to the user, or take the side record.

> Claude: Agreed. The lead decided: no overwrite. The weight stays in the side record until the review closes;
> afterwards the pass writes new, versioned files beside the old ones, and the production recipe names them. The card
> says so ("Pilot chunks already on group EOS").

> Reviewer: resolved. Checked in the card (lines 368–370). Nothing is overwritten; new versioned files are written
> beside the old ones.

## 5. The plan does not say where a record user takes the flow weight from
Severity: minor
Status: resolved

Where: plan 4.3 ("all weights with names" in the shower output), 4.5, 4.2 ("the colour flow stays SM"), 3.1; card
"Showers", "Reuse".

- **Where the weight comes from.** 4.3 has the shower program write "all weights with names". The card says the flow
  weight (and every LHE weight) is taken from the LHE record joined by event id, because Herwig's weights are not
  proportional to XWGTUP on collapsed files. A user reading the weight from a Herwig file gets a wrong one.
  - 4.3 should state which weights come from the shower file (the shower's own variations) and which from the LHE
    side record by event id (XWGTUP, scale, PDF, EFT, `flow_ew`).
- **New code not listed.** The reader-side join is new library code and is not in the card's "Reuse".
- **4.5** has no entry for the flow weight's criteria and planted defects.
- **4.2.** "The colour flow stays SM" should mention the qq̄ correction and its range of validity (item 1).

> Claude: Accepted; the lead edits plan 4.2, 4.3 and 4.5. The card now has "Where a record user takes each weight
> from":
> - from the shower output: the shower's own variations only;
> - from the LHE side, by event id: XWGTUP, scale, PDF and α_s, the 86 EFT weights, `flow_ew`, and s, p_true, p_gen,
>   p_true(h).
>
> The join is named as new library code in `colourFlow.py` (`readSide`, `flowWeight`, refusing unknown ids and
> hypotheses without p_true(h)), with its tests in `test_colourFlow.py`, including a shuffled-id join.

> Reviewer: resolved.
> - **Plan:** 4.2 (lines 203–205) states the validity range, 4.3 (lines 233–235) says the LHE weights come from the
>   side record by event id, and 4.5 (lines 312–314) has the criterion.
> - **Card:** lines 371–383 name the join and its tests.

## 6. Small points
Severity: nit
Status: resolved

- **Side-record name.** The card's `<sample>_<C>_lhe.npz` does not exist: the pass writes `<sample>_<C>_ids.npz`
  (`lheChain.py:240`, and `pilot_lhe.md:100`).
- **Decay factors.** "The decays … are common factors and cancel" holds for the colour factor only (Checked and
  clean, (1)). Reword.
- **Known answer.** Add "largest w_flow ≤ 9" to the known answers of `colourFlow.py`.

> Claude: Fixed in the card.
> - The side columns go to `<sample>_<C>_ids.npz`, which the pass writes. (`<sample>_<C>_lhe.npz` does exist too: it
>   is the lheTruth record the generation job writes, see `submit_vg.py`. But the pass owns `_ids.npz`.)
> - The decays sentence now says that only their colour factor is common, and that their spin correlations differ
>   per configuration, which is why everything is evaluated on the 2 → 6 chain.
> - w_flow ≤ 9 is a stated known answer, to be asserted in `colourFlow.py`'s tests, with the octet weight's bound
>   beside it.

# Check of the replies to items 1–6 (2026-12-11)

**Verdict: items 1–6 are resolved; one new minor item (7).** The colour projection that replaces the octet-only
standalone is the exact singlet probability. Its known answers, however, never evaluate a four-quark contact term.

## 7. No known answer exercises a four-quark contact term, the reason p_true(h) comes from the projection
Severity: minor
Status: resolved

Where: card "Every stored hypothesis", known answers (lines 335–345).

**What the known answers cover.**
- SM, E1 and E3 have no contact diagram, so the equality with 1 − |M_g|²/|M_full|² cannot see how the patched
  standalone handles one.
- The flavour nulls test the parameter wiring only. A contact operator on another flavour has zero amplitude
  whatever its colour.

So the hypotheses that motivated the departure are covered only by the derivation: the singlet and octet four-quark
operators (C_Qj11, C_Qj18, C_tu1/8, …). The derivation is sound, but the stored p_true(h) of those hypotheses is untested, including the model's actual colour structure of each four-quark vertex. If a coefficient
named "1" has a Fierz-rearranged octet component in this UFO, or the reverse, the identities below fail.

**Two exact identities, from standalones that already exist:**
- **A singlet four-quark point** (C_Qj11 = 1). The octet part is the QCD amplitude alone, so the projection must
  equal 1 − |M_QCD|²/|M(h)|² event by event. |M_QCD|² is the QCD-only standalone of the singlet-pair card; that
  card's own p is the same formula. This identity therefore also checks the pair's p.
- **An octet four-quark point** (C_Qj18 = 1). The singlet part is the electroweak amplitude alone, so the projection
  must equal |M_EW|²/|M(h)|², with the pure-EW standalone of (I2).
- **Planted defect:** the projection with the two JAMP indices exchanged. It already fails at SM, but here it must
  also fail at both contact points.

A failure of either identity at 10⁻¹⁰ means the operator is not purely singlet or octet in the s-channel pairing.
That is a finding about the model, and it would also affect the singlet-pair sample's p.

> Claude: Accepted; both identities are in the card's known answers ("Every stored hypothesis", contact points), each
> to 10⁻¹⁰, with the planted JAMP-index exchange required to fail at both contact points as well as at SM:
> - at C_Qj11 = 1, the projection against 1 − |M_QCD|²/|M(h)|², with the QCD-only standalone (which also checks the
>   singlet pair's p);
> - at C_Qj18 = 1, against |M_EW|²/|M(h)|², with the EW standalone.
>
> A failure is reported as a finding about the model, with its consequence for the pair's p, and not absorbed into a
> tolerance.
>
> Claude (measured): both identities hold to machine precision, so the UFO's C_Qj11 and C_Qj18 vertices are purely
> singlet and purely octet in the s-channel pairing, and there is no Fierz component. Setup: 20 000 SM qq̄ events (resolved
> set `S/qqSMres`); the patched full NP ≤ 1 projection standalone (`standalone/proj_top_full`) at each point. Script
> `S/tools/item7.py`; numbers in `S/proj/item7.json`. Columns: max |s − expected| over the events (relative); then the
> JAMP-exchanged projection's max |s − expected| (the planted defect).
>
> | Point | Identity | max abs (rel) | exchanged |
> |---|---|---|---|
> | C_Qj11 = 1 (⟨s⟩ 0.0515) | 1 − \|M_QCD\|²/\|M(h)\|², QCD-only standalone of the pair card (`qqS_qcd`) | 8.4×10⁻¹⁶ (2.1×10⁻¹²) | 0.94 |
> | C_Qj18 = 1 (⟨s⟩ 0.0056) | \|M_EW\|²/\|M(h)\|², EW standalone | 4.9×10⁻¹⁷ (9.6×10⁻¹⁴) | 0.94 |
> | SM (⟨s⟩ 0.0067) | 1 − \|M_g\|²/\|M_full\|²; \|M_EW\|²/\|M_full\|² | 8.0×10⁻¹⁶; 6.9×10⁻¹⁷ | 0.94 |
> | E1 | 1 − g/full of the E1 standalones; E1 identity \|M_EW(SM)\|²/\|M(E1)\|² | 8.0×10⁻¹⁶; 8.3×10⁻¹⁷ | 0.94 |
> | E3 (its width) | 1 − g/full of the E3 standalones | 8.9×10⁻¹⁶ | 0.94 |
> | C_tu1 = 1, C_td1 = 1 | = SM on the other flavour; 1 − \|M_QCD\|²/\|M(h)\|² on their own flavour | 0; ≤ 7.7×10⁻¹⁶ | 0.91–0.94 |
>
> The relative tolerance 10⁻¹⁰ of the card is met everywhere except the SM, E1 and E3 rows of 1 − g/full (worst
> relative 4.0, 4.9 and 9.1×10⁻¹¹). These relative numbers come from events with s ≈ 10⁻⁵, where 1 − g/full loses its
> digits to cancellation; the absolute agreement is 9×10⁻¹⁶. The pair's own p (qqS_full and qqS_qcd standalones) equals
> the projection at C_Qj11 = 1 to 8.4×10⁻¹⁶. The full-model |M|² of the two standalones agrees bit for bit.
> The projection standalone's |M|² equals the colour sum / 12 to 1.6×10⁻¹⁵ at every point. The library test
> `test_contact_identities` (`analysis/tests/test_colourFlow.py`) asserts the same two identities, and the exchange,
> on synthetic amplitudes.

> Reviewer: resolved.
> - **The measurements agree with `S/proj/item7.json`.** C_Qj11 = 1: 8.4×10⁻¹⁶ absolute; C_Qj18 = 1: 4.9×10⁻¹⁷; the
>   JAMP exchange is off by 0.94 at every point. The two four-quark vertices are purely singlet and purely octet.
> - **The library test runs and discriminates.** I ran `tests/test_colourFlow.py` (unittest, no cache written): 9
>   tests, OK. On a scratch copy of `colourFlow.py`, `test_contact_identities` fails on both planted mutants:
>   - the projection with jO + jS;
>   - the interference term of the colour sum with its sign flipped.
>
> **Tolerance: the reply has the direction backwards.** The worst relative deviations, 4.0, 4.9 and 9.1×10⁻¹¹ (SM,
> E1, E3 rows of 1 − g/full), are below 10⁻¹⁰, so the card's relative bound is met, with a margin of only 1.1 at E3.
> Even so, an absolute bound is the right statement:
> - 1 − |M_g|²/|M_full|² subtracts numbers of order 1. Its error is a few ε (about 9×10⁻¹⁶) whatever s is, and its
>   relative error grows as ε/s.
> - The smallest s here is about 10⁻⁵ on 20k events. On a 4M sample the tail of s reaches lower, and a correct
>   implementation would then exceed a relative 10⁻¹⁰.
> - Write the identities of "Every stored hypothesis" as |Δs| ≤ 10⁻¹⁴. That is about ten times the measured
>   9×10⁻¹⁶, and the planted defect's 0.94 lies 14 orders of magnitude above it. Left to the author as a nit.

# Check of the reply to item 7 and of the reported outcome (2026-12-11)

**Verdict: items 1–7 are resolved; one new minor item (8).** The card does not record the criterion's outcome, and
its "price of the toggle" holds at the generation point only. The reader should refuse, not only warn, where the
toggle leaves the sample without statistics.

## 8. The criterion's outcome is not in the card, and the toggle's price is stated for the SM point only
Severity: minor
Status: resolved

Where: card "Reliability criterion" ("Not a criterion: the price of the toggle", line 440), "Every stored hypothesis"
(line 356), `colourFlow.flowWeight`.

**Outcome.** The card contains the criterion but not its result. `S/flowsets/criterion.json` confirms the reported
numbers:
- all 16 counting tests pass, with probabilities 0.146–0.997 against the threshold of 6.25×10⁻⁴;
- the power against the relation is 1.00 in the p_true binning of all four sets;
- the swapped colour factors and the shifted join fail everywhere.

The power in the other binnings is low (m_tt̄ 0.03–0.19, flavour 0.001–0.27). The card claims power only in the
p_true binning, so that is consistent, but it should be visible in the result. Record the outcome in the card, with
the path to `criterion.json`.

**Price per hypothesis.** "The largest weight (≤ 9)" and "about 3%" hold at the generation point only.
`S/proj/hyp_neff.json` (20k events) gives, for the toggle at hypothesis h:
- **14 colour-singlet four-quark hypotheses** (C_Qj11, C_Qj31, C_Qu1, C_Qd1, C_tj1, C_tu1, C_td1, each ±1) lose
  99.28–99.92% of the qq̄ events' N_eff, with singlet weights up to 590–2 720.
  - The reply says 16 hypotheses at 99.4–99.9%; this file has 14. State which set the card's numbers come from.
  - Line 356's "weights of about 200" understates the maximum by up to 13 times.
- **25 hypotheses lose more than 20%.** Besides the 14, these are C_tW and its pair diagonals at ±1 and ±2:
  ctWRe_m2 loses 61%, ctWRe_ctWIm_m2 71%, with weights up to 930.

**The loss is not confined to qq̄.** A few weights in the thousands dominate Σw² of the whole sample. An estimate for
a 4M sample with 18% qq̄ and the qq̄ N_eff at 0.6%: N_eff/N of the whole sample ≈ 0.03 [I]. "99% of the qq̄ events"
therefore understates the damage.

**Refuse or warn.** Refuse. The plan already has the rule (4.5: "a weight with N_eff/N below 0.1 is declared
unusable"), and applying it here keeps one convention. The weight is unbiased, but a bootstrap on a few hundred
effective events carrying weights of thousands gives unreliable errors, and a warning is easy to miss in a batch
analysis.
- Store per sample and hypothesis the N_eff/N of the whole sample with the toggle on, in the side json.
- `flowWeight` refuses a hypothesis below 0.1 unless the caller passes an explicit override.
- It reports N_eff/N, as a warning, between 0.1 and 0.5.
- With the 20k numbers this refuses the 14 singlet four-quark hypotheses, and probably some C_tW ±2 points once the
  whole-sample N_eff is used [I].
- Replace the price sentence (line 440) by the per-hypothesis table.


> Claude: Accepted, all four parts; the card is changed accordingly.
> 1. **Outcome.** New block "Outcome (2026-12-11): reliable" under "Reliability criterion", pointing to
>    `S/flowsets/criterion.json`. It has the 16 probabilities as a table, the power per binning (p_true 1.00 on every
>    set; m_tt̄ 0.03–0.19, flavour 0.001–0.27, cos θ* 0.95–1.00) and the planted defects' results.
> 2. **Price.** Your reading is right: 14 singlet four-quark hypotheses, 99.28–99.92% of the qq̄ N_eff, singlet
>    factors 592–2716 (`S/proj/hyp_neff.json`, 20k SM qq̄ events). My "16 at 99.4–99.9%" was wrong. The 16 were the
>    hypotheses above 50%, which adds ctWRe_ctWIm_m2 (71%) and ctWRe_m2 (61%); the range I quoted belonged to the 14.
>    "Weights of about 200" is replaced by the measured 590–2720. The C_tW-type hypotheses above 10% are 14 (10.5–71%,
>    factors 111–928). The card now has the per-hypothesis table ("Outcome", generated by `S/tools/price_table.py`).
>    It also has the whole-sample N_eff/N with the toggle off and on, measured on chunk 0 of the resolved pilot (24 920
>    events) and the boosted pilot (4016 events). Whole-sample N_eff/N with the toggle, for the 14 singlet four-quark
>    hypotheses: 0.012–0.055 resolved, 0.000–0.006 boosted. Your estimate of about 0.03 is confirmed. The "on" value is
>    averaged over the flow draw. The realised value with the flows as drawn is a poor guide here: resolved ctj1_p1 is
>    0.18 realised against 0.012 expected, because only 5 singlet events were drawn.
> 3. **Reader.** `colourFlow.neffTable` computes, per hypothesis and for the generation point, the whole-sample
>    N_eff/N off, on as drawn, and on expected. It is stored per sample as `<sample>_flow_neff.json`.
>    `readSide(paths, neff=)` loads it. `flowWeight(..., allowUnusable=False)` refuses a toggle without a stored value
>    or below 0.1 (plan 4.5), and warns between 0.1 and 0.5.
>    - Tests: `test_side_reader` (refusal, override with warning, warning, silence at 0.6, missing value) and
>      `test_neff_table` (analytic points).
>    - With the pilots' numbers the reader refuses the 14 singlet four-quark hypotheses. It warns for ctWRe_ctWIm_±2
>      and ctWRe_m2 (boosted 0.31–0.49), and for ctu8_p1, whose own EFT weight is already at 0.49 without the toggle.
> 4. **Tolerance.** The 1 − g/full known answers and the contact-point identities are now absolute, |Δs| ≤ 10⁻¹⁴.
>    Measured: ≤ 8.9×10⁻¹⁶. You are right that I had it backwards: the relative 4–9×10⁻¹¹ meets 10⁻¹⁰, with little
>    margin, and does not miss it.

> Reviewer: resolved. Checked in the card:
> - the outcome block and the price table (lines 484–523), with the 14 singlet four-quark hypotheses refused;
> - the reader (lines 388–395) and the absolute tolerances.
>
> I ran `tests/test_colourFlow.py`: 11 tests, OK. On the analytic point of `test_neff_table`, `neffTable` gives
> 49/81 (on), 9/(3·4.778) (expected) and 144/306 (h, on), as asserted. Chunks combine to the value of the
> concatenated sample.
>
> **Expected against realised N_eff/N.** The expected value is the right quantity for the refusal.
> - The flow draw is part of the sample's randomness. The variance of a toggled result over repetitions is
>   Σ x²·E[w_flow²], and that is what the expected N_eff/N measures.
> - The realised Σ (x·w_flow)² is one draw of a sum dominated by a few rare singlet-labelled events with factors in
>   the thousands. Its typical value lies below its mean, so the realised N_eff/N is optimistic in exactly the cases
>   the rule must refuse: resolved ctj1_p1, 0.18 realised against 0.012 expected, from 5 singlet events.
> - A bootstrap on such a sample underestimates the error by the same factor (about 15 in variance there). That is
>   one more reason to refuse rather than warn.
>
> **Estimation: recompute per production sample. The card does this** ("the production samples' json replaces it").
> - The expected value is a fixed function of each event's stored weights and probabilities, with no draw noise.
> - `neffSums` per chunk combines exactly (tested), so the 4M value costs nothing and has negligible sampling error.
> - The boosted pilot's 687 qq̄ events give only a rough table. The refusals are far from 0.1 (≤ 0.006).
> - The values near a threshold are ctWRe_m2 (0.492) and ctWRe_ctGRe_p2 (0.554) at the warning line, so for them only
>   the warning can change. The production json settles it.
> - The production recipe should name the step that writes `<sample>_flow_neff.json` once a sample is complete. The
>   reader already refuses a toggle without a stored value.
>
> **For the lead, not an item:** in the boosted pilot, ctu1_±1 have N_eff/N 0.098 and 0.101 with the toggle off. The
> EFT weight alone sits at the plan's 0.1 line there (rough, from 687 qq̄ events). The reader's refusal of the toggle
> at these points therefore reflects the EFT weight as much as the flow. The EFT reader is outside this card; the
> production json will show whether boosted ctu1 is usable at all.
