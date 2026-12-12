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
Status: open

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

## 2. V5 has no criterion and no planted defect, and the shower evidence it cites does not exist
Severity: minor
Status: open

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

## 3. Statistics: the rejected variant is not a trade-off; the transfer to c′ and the resolution are not stated
Severity: minor
Status: open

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

## 4. V1 checks only the mean of p; a per-event closure is available at no cost
Severity: minor
Status: open

Where: (V1), card "Definition of the probability".

V1 compares ⟨p⟩ with 1 − σ_QCD/σ(c) to about 0.002, that is 0.5% of ⟨p⟩. Event-level errors that move the mean less
than that pass.

Every term is a tree-level colour-summed |M|², and octet and singlet do not interfere. So, event by event:
- |M_QCD|² + |M_EW|² = |M_SM|², to 10⁻⁶. M_EW is the standalone V3 needs; M_SM is the full model at c = 0.
- 0 ≤ p ≤ 1 on every event.

The planted defect this would catch: the QCD-only standalone at a fixed α_s(m_Z) instead of the event's AQCDUP.
|M_QCD|² scales as α_s², while the contact and electroweak terms do not. The full-model standalone already takes the
event's α_s, since it reproduces the `sm` ratio to 4×10⁻⁸.

## 5. C_tG: the argument and the measurement hold, but E1's flow effect depends on the flow rule at the 25% level
Severity: minor
Status: open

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

## 6. Per-event reseeding: the seed function and the scope of the pair are not specified
Severity: minor
Status: open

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

## 7. Stale or inexact statements
Severity: nit
Status: open

- **Plan pilot 5.5** still requires "E2 has the singlet flow in about 10% of its qq̄ events (SM: 0.5%)". Under the new
  design A has 0.2%, B has about 41%, and the electroweak share is about 1.4%.
- **Plan 4.5** lists none of V1–V5.
- **Prediction (2)**, "singlet share of B equals ⟨p⟩", holds by construction of the draw (u < p) for any p. It tests
  the draw, not p, and should be labelled so.
