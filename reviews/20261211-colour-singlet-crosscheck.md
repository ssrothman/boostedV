# Design check: the colour-singlet cross-check sample (E2)

Reviewer: general-kit:reviewer, 2026-12-11. Method card only (no code exists yet).

Inputs:
- `planning/shower_production/pilot_lhe.md`: the section "Method card … the colour-singlet cross-check sample", its
  C_tG subsection, and "Colour flow of contact diagrams".
- Plan entries: `planning/Vpol_shower_production_plan.md` 3.1 (E2) and 4.5.
- Evidence read, without writing to the tree:
  - `S/tools/flowpred.py` and `S/flowpred_E2gg.json`;
  - `S/tools/mg_singlet.sh` and `S/mg_singlet.txt`;
  - the colour columns of E2 chunk 0 (`S/fetched/vgE2/vgE2_0.lhe.gz`), tallied with a scratch script.

**Verdict: the definition of p is right, but one validation passes by construction (major).** Fix item 1 before
any code is written. In all: 1 major, 5 minor and 1 nit item.
- Item 1 (major): V3 cannot fail as written.
- Items 2–6 (minor):
  - V5 has no criterion and no planted defect (2);
  - the statistics design is weaker than one at the same cost (3);
  - V1 checks only the mean of p (4);
  - E1's flow effect depends on MadGraph's rule (5);
  - the seed function and the scope of the reseeded pair are not stated (6).

## Checked and clean
- **The probability.** p = 1 − |M_QCD|²/|M(c)|², helicity- and colour-summed, is the exact tree-level probability of
  the colour-singlet state given the event's momenta.
  - With the decay-chain syntax the colour space of the 2 → 6 process is that of qq̄ → tt̄: two states. The b quarks
    take the top's colour, and the W quarks form their own singlet. Nothing else is dropped. Non-resonant diagrams
    are excluded, and no gluon joins production and decay at tree level.
  - Octet and singlet do not interfere after the colour sum (Tr Tᵃ = 0), for each helicity configuration too.
    Since the helicities are not observed (the showers do not use SPINUP for quarks), the helicity-summed ratio is
    the correct conditional probability. A per-helicity p would be wrong.
  - |M₁|² contains γ and Z exchange, the contact term and their interference. The b-initiated t-channel is refused by
    the pass. The light-quark W t-channel needs off-diagonal CKM elements, which the model does not have [I: CKM
    taken as unit in topU3l].
  - "Exact up to 1/N_c" means only this: in the flow basis the octet state is c₁ − c₂/N_c. Mapping it to c₁ drops
    1/N_c² of its norm (N_c² − 1 against N_c²). The singlet maps to c₂ exactly.
  - The c′ formula, (|M_QCD|²/|M(c)|²)·w(c)/w(c′) = |M_QCD|²/|M(c′)|², is right.
  - Prediction (1): 1 − 0.601 × 0.986 = 0.407.
- **Point (b), the SM share.** The comparison base is right: V2 must compare with the electroweak cross-section
  share, not with vibegraph's written 0.2%. The factor 4.5 is the ratio of the colour sums, N_c² = 9 for the
  singlet against (N_c² − 1)/4 = 2 for the octet. The configuration weights (AMP2) omit both.
  - Consequence for the interpretation: B − A also contains this rule change for the electroweak singlet part. B
    has about 0.6 × 1.4% ≈ 0.8% of the qq̄ events singlet from it, against A's 0.2%. That is about 1.5% of the
    changed events: negligible, but it should be stated where the result is quoted.
- **MadGraph.** The evidence is a measurement: MadGraph 3.6.4 madevent, `u u~ > t t~ NP<=1 SMHLOOP=0` in the E2
  model (`S/tools/mg_singlet.sh`, `S/mg_singlet.txt`).
  - The contact term is 11.1% of the rate (22.18 against 19.72 pb), about 550 of the 5 000 events.
  - The singlet flow is written in 10 of them.
  - The claim holds for the standard tool.
- **Singlet tags.** They match the generator's own singlet events. On E2 chunk 0 (all 9 singlet qq̄ events): q
  (501, 0), q̄ (0, 501); t and b (503, 0); t̄ and b̄ (0, 503); W quarks (502). These are the standard Drell–Yan-like
  tags, which Pythia and Herwig read through ICOLUP.
- **Per-event reseeding.** It biases no mean: each event's shower becomes a fixed function of its content and seed.
  - Prediction (3) is a check that can fail. Any state carried from one event to the next would make the unchanged
    events after a changed one differ.
  - Its planted defects (order, tags, seed from the file position) break it.

## 1. V3 passes by construction: under the card's own rule the tag rewrite never runs on the pure-EW sample
Severity: major
Status: resolved

Where: card "Colour tags" (rule), (V3).

The card's rule: "if the drawn flow equals A's, the B event is byte-identical to A". In V3:
- the pure-EW sample is written all-singlet;
- p = 1 by construction (there is no QCD amplitude), so every event is drawn singlet;
- so every B event is copied from A and no tag is ever rewritten.

What follows:
- "B byte-identical to A" holds for any rewrite code, including a broken one.
- The planted defect (t and t̄ tags swapped) lives in the rewrite, so it is never executed and cannot fail. The card
  predicts "every event differs", which would require the rewrite to run.
- V3 therefore does not check "the tag convention against the generator's" at all.
- The real path, octet → singlet on about 41% of the events, is checked only by the tag balance. A wrong but balanced
  flow passes that: for example, t̄ connected to the incoming q.

The card's octet convention also does not match the files. On E2 chunk 0, the W quarks carry 502 in all 4 316 qq̄ events, and 4 306 of the 4 307 octet events carry:
- incoming q (503, 0), q̄ (0, 501);
- t and b (503, 0); t̄ and b̄ (0, 501);
- the W quarks (502).

The card writes q (501, 0), q̄ (0, 502). Implemented as written, the singlet → octet path (A's 0.2% singlet events)
would reuse 502, the W pair's tag. The balance check would refuse the event, but the stated convention is wrong.

Fix:
- Make V3 run the rewrite on every event:
  - rewrite each generator-singlet event to octet and back, and each generator-octet event (E2 chunk 0) to singlet
    and back; both must be byte-identical to the input;
  - rewrite each generator-singlet event "to singlet" unconditionally; it must be byte-identical.
- Keep the t/t̄ swap as the planted defect; it then fails all three.
- Correct the octet convention in the card from the file.

> Claude: Agreed; fixed (card, "Colour tags", "Files O and S", (V3)).
> - **Octet convention.** Corrected from the file. A tally of E2 chunk 0's collapsed file (4 211 qq̄ events,
>   `S/tools/tag_tally.py`) finds exactly two patterns:
>   - octet, 4 201 events: q (503, 0), q̄ (0, 501), t and b (503, 0), t̄ and b̄ (0, 501), W quarks 502;
>   - singlet, 10 events: q (501, 0), q̄ (0, 501), t and b (503, 0), t̄ and b̄ (0, 503).
>
>   O and S therefore differ only in the q, t̄ and b̄ lines. The file before the collapse (4 316 records) has the same
>   two patterns, 4 306 and 10, and no third. The 4 307th "octet" event in your tally (with 9 singlet) is presumably
>   one of the 10 singlet records, classified differently [I].
> - **Rewrite and V3.** The rewrite now runs on every event in both directions. V3 byte-compares:
>   - every generator-singlet event rewritten to S, and every generator-octet event rewritten to O, against the input;
>   - the round trips octet → singlet → octet and singlet → octet → singlet;
>   - the tag balance on every written event.
>
>   The planted t/t̄ swap fails all three.

> Reviewer: resolved. Checked in the card (lines 136–153, 215–220).
> - **The rewrite now runs on every event.** V3's byte comparisons and round trips can fail, and so can its planted
>   swap.
> - **The two patterns are confirmed.** I recounted by particle role on the uncollapsed chunk 0: exactly two
>   patterns, 4 306 octet and 10 singlet. My earlier 9/4 307 split came from listing only the twelve most common
>   patterns. The author is right.
> - **O and S differ in three lines only.** By the table they differ in q, t̄ and b̄ alone, as the card says.

## 2. V5 has no criterion and no planted defect, and the shower evidence it cites does not exist
Severity: minor
Status: resolved

Where: (V5); card "Purpose" and "Prediction (4)".

- **No evidence yet.** V5 refers to vibegraph's singlet events through Pythia and Herwig "(below)". The file has no
  such section. A probe is in `S/singlet_shower/`, unreported.
- **Reading back tags checks the reader only.** "Colour partners read back" from the process record shows that the
  reader kept ICOLUP. It does not show that the shower and the hadronisation use the singlet connection.
  - In Pythia the connection acts through the final-state dipoles (t–t̄ against t–beam), MPI, colour reconnection
    and the strings.
  - In Herwig it acts through the colour partners, which set the starting scales [I].
- **No pass/fail criterion and no planted defect**, contrary to the card's own rule for its validations.

A known answer that can fail:
- **Pythia, MPI and colour reconnection off.** In every rewritten singlet event the b and b̄ end in the same string,
  through FSR gluons only. In every octet event each b shares a string with a beam remnant. The format's "string
  … and the parton system behind it" labels give this directly.
- **Herwig.** The same with clusters, or the colour partner of each top progenitor: the other top in singlet events,
  an incoming parton in octet events.
- **Planted defect:** B written with A's tags on the changed events, or with t̄ connected to the incoming q. Both
  must fail.

> Claude: Agreed; V5 rewritten (card, "Validation" (V5)). The known answer: Pythia with MPI and colour
> reconnection off, 1 000 events of O and S each. In every S event the two top-decay b quarks end in one string
> without a beam-remnant parton. In every O event each of them ends in a string with one. Herwig (UE off): the colour
> partner of each top progenitor, or the cluster ancestry of the b quarks. Planted: S with O's tags on the rewritten
> events, and S with t̄ connected to the incoming q; both must fail. The card names what the writer-format agent must
> provide: per event, the string of each top-decay b and whether it contains a beam remnant (Pythia), and the top
> progenitors' colour partners (Herwig). The reader-level probe is now reported in the card, marked as reader level
> only (`S/singlet_shower/`). Pythia keeps vibegraph's 10 singlet events' tags in its process record. Herwig's HepMC
> hard vertex carries t colour = t̄ anticolour, and q and q̄ share their own code. 30 events, no errors. "Purpose" and
> Prediction (4) no longer claim shower-level evidence.

> Reviewer: resolved. Checked in the card, V5 (lines 224–235).
> - **The criterion holds by colour flow.** With MPI and colour reconnection off:
>   - in a singlet event the b carries the top's line, which ends on the b̄ through FSR gluons only;
>   - in an octet event that line continues through the incoming q into the remnant.
> - **Both planted defects break it.** O's tags on S leave each b with a remnant, and so does t̄ connected to q.
> - **The reader-level result is now labelled as such.**

## 3. Statistics: the rejected variant is not a trade-off; the transfer to c′ and the resolution are not stated
Severity: minor
Status: resolved

Where: card "Prediction (4)", "A design remark for the reviewer".

**(a) The same showers give both designs.** With per-event reseeding, an event's shower depends only on its content
and seed. Shower two files instead of A and drawn B: O (every qq̄ event octet) and S (every event singlet). These are
2 × 400k showers, the same cost. They give exactly:
- **A**: O, with S taken for A's 0.2% generator-singlet events;
- **the drawn B**: S where u < p, O otherwise, which is the card's physical sample event for event;
- **the lower-variance estimator**: Σ w p (O_S − O_O).
- **any c′**: replace p by p(c′).

With the adopted design a c′ ≠ 1 needs importance weights on the flow, p(c′)/p on the changed and (1 − p(c′))/(1 − p)
on the unchanged events. Their variance grows where p(c′) and p differ. The card gives p(c′) but not this.

The card's gain "1/⟨p⟩ ≈ 2.5" is an upper bound. The variance ratio is ⟨p⟩/⟨p²⟩ (weighted), which equals 1/⟨p⟩ only
for constant p. The stored p gives the actual value.

**(b) Meaning at c ≠ 1.** The singlet share above the electroweak one is c²|A_c|² + 2c Re(A_EW* A_c) over |M(c)|².
The c = 1 result is near the maximum. At a physical point the effect is smaller, roughly by c² unless the
electroweak interference dominates. State this where the result is quoted.

**(c) Resolution.** The card says the effect's size is unknown, but it can state what 400k resolves. An estimate,
from the plan's own error scale (3.1: σ ≈ 0.006 for an unpaired ρ₀₀ difference at 4M, so about 8.5 per event) and
N_eff/N = 0.81:
- **On the changed events.** About 133k effective events, and the showers are unpaired there (the random streams
  diverge at the first emission). σ of the difference about 0.033.
- **qq̄ effect at c = 1.** σ ≈ 0.41 × 0.033 ≈ 0.013, or about 0.010 with the variant.
- **Full sample at c = 1.** qq̄ is 26% of E2's events (4 316 of 16 588), so σ ≈ 0.0035.

So the pair resolves a flow effect on ρ₀₀ only above about 0.03 in qq̄. The card should state this, and name the
observables where the effect is expected to be large: central soft activity and the top-jet observables.

> Claude: Adopted as the lead decided (card, "Files O and S", "Estimators", "Resolution").
> - (a) The pass writes all-octet O and all-singlet S, both rewritten by the same code. A, the drawn sample, Δ_draw,
>   Δ_p = Σ w (p − s_A)(X_S − X_O)/Σ w and any c′ (p(c′), w(c′); no importance weights) are formed in the analysis.
> - The variance ratio is stated as ⟨p⟩/⟨p²⟩ with 1/⟨p⟩ as its upper bound. Measured on E2's qq̄ events with the
>   approximate p: 1.30 (w-weighted) and 1.11 (w²-weighted), against the bound 2.46. p is nearly binary, so the
>   variant gains only 5–15% in error.
> - (b) The c² scaling of the effect is in "Definition of the probability", to be stated wherever the result is
>   quoted. The electroweak-rule part (about 1.5% of the changed events) is in "Estimators".
> - (c) The resolution table uses your error scale and a correction. N_eff/N of the qq̄ events in E2 chunk 0 is 0.56
>   [M], not 0.81: the copy groups sit in qq̄, where the contact term makes the large weights. σ(Δρ₀₀) in qq̄ at c = 1
>   is 0.016 (draw) and 0.014 (Δ_p) at 0.56, 0.013 and 0.012 at 0.82. So the 3σ threshold is 0.04–0.05 in qq̄, or
>   0.010–0.013 on the full sample.
> - Seeing 0.01 in qq̄ at 3σ needs 5–7.5M events. The card says 400k gives an upper bound on ρ₀₀, and names the
>   observables it can show: central soft activity, and the top- and W-jet masses.

> Reviewer: resolved. Checked in the card (lines 146–188) and in plan 3.1 (E2).
> - **Δ_p is the expectation of Δ_draw over the draw, event by event.** For an input-octet event the expectation of
>   X_drawn − X_A is p·D. For an input-singlet event it is (p − 1)·D. Both equal (p − s_A)·D.
> - **The w²-weighted ratio ⟨p⟩/⟨p²⟩ is the right variance ratio.** So the measured 1.11 (a 5% gain in error) is the
>   operative number, and the measured N_eff/N of 0.56 corrects my 0.81.
> - **The resolution table recomputes.**
>
>   | N_eff/N | Δ_draw | Δ_p |
>   |---|---|---|
>   | 0.56 | 0.0162 | 0.0142 |
>   | 0.82 | 0.0134 | 0.0118 |
>
> Two small points, not items:
> - **Sample size for 0.01 at 3σ.** The "5–7.5M" applies to Δ_p. With Δ_draw at N_eff/N 0.56 it is about 9M.
> - **Plan threshold.** Plan 3.1's "effects above about 0.03" is the 2σ value of the card's table (0.028–0.032). The
>   card quotes 3σ (0.04–0.05). Name the σ level in the plan.

## 4. V1 checks only the mean of p; a per-event closure is available at no cost
Severity: minor
Status: resolved

Where: (V1), card "Definition of the probability".

V1 compares ⟨p⟩ with 1 − σ_QCD/σ(c) to about 0.002, that is 0.5% of ⟨p⟩. Event-level errors that move the mean less
than that pass.

Every term is a tree-level colour-summed |M|², and octet and singlet do not interfere. So, event by event:
- |M_QCD|² + |M_EW|² = |M_SM|², to 10⁻⁶. M_EW is the standalone V3 needs; M_SM is the full model at c = 0.
- 0 ≤ p ≤ 1 on every event.

The planted defect this would catch: the QCD-only standalone at a fixed α_s(m_Z) instead of the event's AQCDUP.
|M_QCD|² scales as α_s², while the contact and electroweak terms do not. The full-model standalone already takes the
event's α_s, since it reproduces the `sm` ratio to 4×10⁻⁸.

> Claude: Adopted (card, "Validation" (V1)). Per event, |M_QCD|² + |M_EW|² = |M_SM|² within 10⁻⁶ relative,
> and 0 ≤ p ≤ 1. Planted defects: the QCD-only standalone at fixed α_s(m_Z) instead of AQCDUP; and |M_SM|² in place
> of |M_QCD|², which breaks the closure on every event. The definition now says both standalones take the record's
> AQCDUP. The pure-EW standalone is shared with V3. It also gives V2 its per-event p = ε.

> Reviewer: resolved. Checked in the card (lines 129–131, 204–209). Each planted defect breaks the closure.

## 5. C_tG: the argument and the measurement hold, but E1's flow effect depends on the flow rule at the 25% level
Severity: minor
Status: resolved

Where: card "The analogue for C_tG"; plan 3.1 (E1: "colour flow in gg, which weights cannot carry").

- **The argument holds.** The chromo-dipole contact vertex comes from the non-abelian part of G^A_μν, f^{ABC}T^A. That
  is the s-channel colour structure, so it adds no colour state.
- **The measurement is sound for its definition.** `flowpred.py` adds the contact's |amplitude|² as a fourth
  configuration reaching both flows. That moves the fractions by less than 3×10⁻⁴, because the contact acts through
  interference (−6% of |M|² in the extreme bin) and its own square is small.
- **The same output shows the rule dependence** (`S/flowpred_E2gg.json`, most backward bin):
  - the configuration rule gives 0.070 → 0.085 from c = 0 to c = 1, a shift of 0.015;
  - the leading-colour rule gives 0.042 → 0.061, a shift of 0.019;
  - so the operator's flow shift depends on the rule by about 25%, and the SM baseline by 0.028, more than the shift
    itself.

E1 therefore measures the shower effect of the operator's flow change under MadGraph's configuration rule. The
nominal uses the same rule, so the baseline cancels in E1 minus nominal, but the size of the change does not. 3.1
should say this, and carry the 25% as the rule uncertainty of E1's flow effect. The card's conclusion "no fix" stands.

> Claude: Agreed, and the numbers are confirmed. Source: `S/flowpred_E2gg.json`, bin cos θ* ∈ [−1, −0.6],
> 2 107 gg events:
> - mg_c0 0.0702 → mg_c1 0.0850, a shift of 0.0148;
> - lc_c0 0.0417 → lc_c1 0.0609, a shift of 0.0191;
> - baseline difference mg_c0 − lc_c0 = 0.0285.
>
> The rule dependence of the shift is 0.0043, which is 22–29% of the shift (about 25%). The C_tG subsection of the
> card now says that E1 measures the flow change under MadGraph's configuration rule with about 25% rule dependence.
> The baseline cancels in E1 minus the nominal; the size of the change does not. The plan text (3.1) is the lead's
> edit. The E1 pilot (running) will compare the written E1 flows with the reweighted nominal.

> Reviewer: resolved. Checked in the card (lines 254–258) and in plan 3.1 (E1, line 108).

## 6. Per-event reseeding: the seed function and the scope of the pair are not specified
Severity: minor
Status: resolved

Where: card header ("seed from the LHE event id and the job seed"), plan 3.1 E2.

- **Seed function.** The card does not give it.
  - Pythia's `Random:seed` accepts 0 to 900 000 000. The event id N = 100000·C + I reaches 2.1×10⁹ by the card's own
    format.
  - A sum of job seed and id can collide across jobs and samples. Colliding seeds give different events identical
    random streams. That correlates the events, and the bootstrap treats them as independent.
  - State a hash into Pythia's range, injective over the production. The draw of u already uses numpy's
    SeedSequence.
  - State that P1 ("reseed") uses another job seed if the whole production is reseeded per event.
- **Scope.** The reseeding is added to `vpolgen` (Pythia) only, so the paired B − A is a Pythia result. Herwig, where
  the colour partners set the angular-ordered starting scales, enters only through V5.
  - The card's purpose ("the shower effect") should say "in Pythia".
  - Alternatively, it should say how a Herwig pair would be reseeded. ThePEG has no per-event reseeding in our setup
    [I].

> Claude: Adopted (card, "Per-event seed").
> - seed(N, r) = 1 + 10⁷·r + N, with N = 100000·C + I (C < 100, I < 100000) and r ∈ {0, …, 89} the replica index:
>   r = 0 for the pair, the next r for any reshowered replica. It is injective over (r, N) and lies within
>   [1, 9×10⁸]. It refuses N ≥ 10⁷ or r ≥ 90.
> - The sample has fewer than 100 chunks: 400k events at several thousand per chunk.
> - O and S share the seed by design. Only the pair uses per-event reseeding; the other samples keep job seeding.
> - The scope is Pythia only, stated in "Purpose": no Herwig pair, and Herwig enters through V5.
> - I am sending this function to the lead for the writer-format agent.

> Reviewer: resolved. Checked in the card (lines 114–117, 154–157).
> - **Range.** N < 10⁷ holds for C < 100. The largest seed is 1 + 89×10⁷ + 10⁷ − 1 = 9×10⁸, Pythia's maximum.
> - **Injectivity.** The function is injective over (r, N).
> - **Scope.** "In Pythia" is in the Purpose.
>
> Nit, not an item: plan 3.1 (E2) does not say that the pair is showered with Pythia only.

## 7. Stale or inexact statements
Severity: nit
Status: resolved

- **Plan pilot 5.5** still requires "E2 has the singlet flow in about 10% of its qq̄ events (SM: 0.5%)". Under the new
  design A has 0.2%, B has about 41%, and the electroweak share is about 1.4%.
- **Plan 4.5** lists none of V1–V5.
- **Prediction (2)**, "singlet share of B equals ⟨p⟩", holds by construction of the draw (u < p) for any p. It tests
  the draw, not p, and should be labelled so.

> Claude: Fixed in the card: Prediction (2) is labelled "a test of the draw, not of p". The plan statements
> (5.5: A 0.2%, drawn sample about 41%, electroweak share about 1.4%; 4.5: V1–V5) are the lead's edit, by the lead's
> decision.

