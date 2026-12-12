# DRAFT FOR THE USER, NOT SENT

**To the vibegraph developers: the colour flows written for qq̄ → tt̄. Contact diagrams get none; electroweak against
QCD exchange is mis-weighted.**

vibegraph 0.4.0 (commit 762c7ed) writes the colour-singlet flow for qq̄ → t t̄ far less often than the singlet
colour state's share of |M|². There are two separate causes:
1. four-point contact diagrams get no configuration, so their colour structure never selects a flow;
2. the configurations of the γ/Z and gluon exchanges are weighted without their colour sums and without the γ–Z
   interference.

MadGraph 3.6.4 behaves the same in both, because vibegraph follows its rule faithfully.

## The fact both points rest on
After the colour sum, the octet (gluon) and singlet (γ, Z, colour-singlet contact) amplitudes of qq̄ → t t̄ do not
interfere (Tr Tᵃ = 0). Event by event, |M|² = |M_octet|² + |M_singlet|², and the probability of the singlet colour state
is p = 1 − |M_QCD|²/|M|². The decays, being colour-blind, do not change this.

## Where the rule lives
- `vibegraph-lib/src/helas/eval/compile.rs`:
  - `config_carrying_diagrams` gives integration configurations only to the diagrams whose largest vertex has the
    smallest arity. This drops four-point contact diagrams.
  - `select_config_and_flow` draws a configuration by its AMP2 weight, the |amplitude|² of its diagrams without
    colour factors. It then draws the flow ∝ |JAMP|² among the flows that configuration reaches at leading colour.
- The docs state this:
  - `research/kb/amplitudes/per-diagram-amp2.md`: MadGraph's `get_amp2_lines` configuration rule;
  - `docs/src/guide/05-color.md`: the contact diagram "gets no AMP2 and no configuration, so nothing can be drawn to
    it and its colour structures never mask a flow".
- In MadGraph the same rule is `get_amp2_lines` and `get_icolamp_lines` (`madgraph/iolibs/export_v4.py`) and
  `select_color`.

## 1. Contact diagrams: the operator's singlet flow is never written
**Reproduction** (u ū → t t̄, 13.6 TeV, LHAPDF 325300, default dynamical scale, no cuts):
- Model: the SMEFTsim `topU3l_MwScheme` UFO, restricted so that only `cQj11` is free (`restrict_massless.dat` with
  every Wilson coefficient zero except `cQj11`).
- Parameters: `cQj11 = 1` (Λ = 1 TeV), m_t = 172.5 GeV, Γ_t = 1.32 GeV.

```
import model SMEFTsim_topU3l_MwScheme_UFO-<restriction>
generate u u~ > t t~ NP<=1 SMHLOOP=0          # (a) cQj11 = 1, (b) the same with cQj11 = 0
generate u u~ > t t~ QED=0 NP=0               # (c) QCD-only production, for the expected singlet share
vibegraph integrate proc_card.dat --run-card run_card.dat --param-card param_card.dat --ufo-dir models \
    --out grid --target-rel 0.005
vibegraph generate grid/grid.bin.zst --nevents 5000 --seed 11 -o ev.lhe
```

An event is singlet when the top's colour tag equals the antitop's anticolour tag (and the quark's colour equals the
antiquark's anticolour).

| run | σ (pb) | singlet-state share, expected | events written singlet |
|---|---|---|---|
| (a) cQj11 = 1 | 22.073 ± 0.018 | 1 − σ(c)/σ(a) = 13.3% | 14 / 5000 = 0.28 ± 0.07% |
| (b) cQj11 = 0 | 19.286 ± 0.015 | 1 − σ(c)/σ(b) = 0.76% (γ, Z) | 11 / 5000 = 0.22 ± 0.07% |
| (c) QCD only | 19.139 ± 0.010 | 0 | 0 / 5000 |

- **With the decays** (t t̄ → ℓν b q q̄′ b, pT(W_had) > 180 GeV) the effect is the same. The contact term makes 40% of
  the qq̄ rate, yet only 0.22% of the events are written singlet, even where the contact term is above 90% of |M|².
- **MadGraph 3.6.4 madevent** (same model and process, NNPDF2.3 LO internal): σ = 22.18 ± 0.03 pb at cQj11 = 1. It
  writes the singlet flow in 10 of 5 000 events (0.20 ± 0.06%), and in 2 of 1 000 at cQj11 = 0.
- **Cause.** The contact amplitude enters the JAMPs and |M|². It lacks only a configuration that could select the
  flow its colour structure reaches.
- **Not affected:** gg → t t̄ with the chromomagnetic dipole. Its four-point vertex has the s-channel colour structure
  f^{abc}T^c and adds no new flow. There, including the contact diagram in the configuration weights moves the flow
  fractions by less than 3×10⁻⁴.

## 2. Electroweak against QCD exchange: mis-weighted by the colour sums and the γ–Z interference
**Test.** 400 000 SM events `qq qq > t t~ NP=0` (q = u, c, d, s and antiquarks), with the same model, 13.6 TeV and no
cuts.
- Per event, the exact singlet probability p = |M_EW|²/|M_SM|², from MadGraph standalones of the full,
  QCD-only, EW-only, s-channel-photon-only and s-channel-Z-only processes. The closure
  |M_QCD|² + |M_EW|² = |M_SM|² holds to 7×10⁻¹⁶.
- Two predictions for the written singlet share:
  - (i) a pure colour-factor mis-weighting, p_gen = 2p/(9 − 7p): AMP2 omits the colour sums 9 (singlet) and 2
    (octet);
  - (ii) the configuration rule evaluated exactly, (|M_γ|²/9 + |M_Z|²/9)/(|M_γ|²/9 + |M_Z|²/9 + |M_QCD|²/2). Here γ
    and Z are separate configurations, so their interference is absent from the weights.
- Comparison: χ² of the written singlet counts in 10 bins of p (deciles).

| | singlet share | χ² / 10 bins (p-value) |
|---|---|---|
| exact colour-state probability ⟨p⟩ | 0.662 ± 0.001% | — |
| written by vibegraph | 0.125 ± 0.006% | — |
| (i) colour factors only | 0.148% | 97.8 (1.5×10⁻¹⁶) |
| (ii) configuration rule, no γ–Z interference | 0.121% | 8.6 (0.57) |

- **The missing factor is not the colour factors alone.** The γ–Z interference is −37% of |M_EW|² on these events,
  and the configuration weights drop it. Model (ii), with both effects, describes the written flows in every bin;
  model (i) is excluded.
- **Size.** The written electroweak singlet share is 5.3 times too small (0.125% against 0.662%). By flavour, uū
  0.16% against 0.79%, dd̄ 0.08% against 0.49%.
- **Fix: weight each configuration with its colour sum.** This alone would give 0.540%, still 18% low, because of the
  missing interference.

## Why it matters
- A parton shower reads the leading-colour flow from ICOLUP.
- The singlet flow connects q with q̄ and t with t̄; the octet flow connects each top with a beam. The two differ in
  radiation patterns, colour reconnection and hadronisation, and so in jet substructure and soft activity.
- A sample generated at a point of a colour-singlet four-quark operator therefore showers as if the operator were
  absent from the colour structure (point 1). A dedicated sample, the usual remedy for what reweighting cannot carry,
  does not help.
- In the SM the electroweak singlet share is written about five times too small (point 2). That is small in
  absolute terms (0.5% of qq̄ events), but it is systematic.

## What a fix could look like
1. **Draw the colour state, then the flow (fixes both points).** For processes whose colour space decomposes into
   orthogonal states, draw the state from the colour-projected |M|²: for qq̄ → t t̄, singlet with
   p = 1 − |M_octet|²/|M|². Then take that state's leading-colour flow. This is exact at tree level here and for
   chains whose decays are colour-blind.
   - Drawing directly ∝ |JAMP_f|² over all flows without the configuration mask is not equivalent. The gluon amplitude
     projects onto the singlet flow element with 1/(2N_c). That gives a 5.7% singlet share where the true one is 1.4%
     (with decays, pT(W_had) > 180 GeV, cQj11 = 0).
2. **Configuration weights with colour sums, configurations per colour state (fixes point 2, and point 1 if contact
   diagrams get a pseudo-configuration).** Weight each configuration with its colour-summed |M|². Merge diagrams of the
   same colour structure into one weight (|A_γ + A_Z|², not |A_γ|² + |A_Z|²). Give four-point contact diagrams a
   configuration for the colour draw only, without a phase-space channel. Colour sums alone fix 82% of point 2 (0.540%
   against 0.662%).
3. **At least a diagnostic.** Write the colour-state probability per event (e.g. in an `<rwgt>`-like tag) so that
   users can reassign the flow downstream. Or warn when a contact diagram carries a sizeable share of |M|².

Any of these departs from MadGraph's rule, so it should be an option. We are doing (1) downstream, in our own LHE
post-processing, for a small cross-check sample. A per-event probability from the generator (option 3) would make
that unnecessary.
