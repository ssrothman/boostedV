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
Status: open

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

## 2. Reliability criteria: the stop rule can trip on a fluctuation or on an implementation bug, and (d) is a cost
Severity: minor
Status: open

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

## 3. The E1 and E3 rule is tested only by code reading
Severity: minor
Status: open

Where: card "Reliability criteria" (test sets), "Definition" (evaluated at the generation point).

At E1 and E3, p_gen rests on the coherent grouping of the operator's diagrams into the gluon, and into the γ and Z,
configurations. The source supports this (`config_tag`), but no counting set tests it:
- the dedicated sets are SM only;
- the E1 and E3 pilots have a few tens of singlet events at most, which the card's own power rule excludes.

An incoherent grouping would change p_gen at E1 through |A_g + A_ctG|² against |A_g|² + |A_ctG|², and that would go
undetected. The fix costs about 2 CPU-h per point: a qq̄-only 2 → 6 set at C_tG = 1 and one at C_tW = 1 (with its
width), as for the SM. Otherwise, state that the E-point rule rests on the code reading.

## 4. Overwriting the pilot chunks on EOS is the user's decision, not the lead's
Severity: minor
Status: open

Where: card "Decision for the lead".

The user-level `CLAUDE.md` lists "anything that deletes or overwrites data" among the things to ask first. Rewriting
the boosted, resolved, E1 and E3 pilot chunks in place is an overwrite. The side-record option needs no permission.
Put the choice to the user, or take the side record.

## 5. The plan does not say where a record user takes the flow weight from
Severity: minor
Status: open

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

## 6. Small points
Severity: nit
Status: open

- **Side-record name.** The card's `<sample>_<C>_lhe.npz` does not exist: the pass writes `<sample>_<C>_ids.npz`
  (`lheChain.py:240`, and `pilot_lhe.md:100`).
- **Decay factors.** "The decays … are common factors and cancel" holds for the colour factor only (Checked and
  clean, (1)). Reword.
- **Known answer.** Add "largest w_flow ≤ 9" to the known answers of `colourFlow.py`.
