# vibegraph reweighting weights vs MadGraph standalone: a top-width difference in gg → tt̄

**Summary.** For the decay chain pp → tt̄ → bℓν b̄qq̄′ with SMEFTsim, vibegraph's reweighting weights agree with
MadGraph standalone event by event to the printed precision (about 4e-8), except for the operators C_tW, C_tG and
C_φtb in gluon-initiated events, where the ratio |M(c)|²/|M(0)|² differs by up to 1e-3 per event. The difference
vanishes when MadGraph is evaluated with a negligible top width. We read this as a different treatment of the top
width in a non-resonant top propagator, not as a bug in either code; we would like to know whether it is intended.

## Setup
- vibegraph commit 762c7ed, built from source (Rust 1.91.1); MadGraph5_aMC@NLO 3.6.4, `output standalone`, f2py.
- Model: the `SMEFTsim_topU3l_MwScheme_UFO` shipped in `validation/ufo`, with a restriction that keeps 23 top-sector
  coefficients at distinct non-zero values (C_tW, C_tG, C_bW, C_φtb real and imaginary, C_φq3, 14 four-quark
  coefficients); `linearPropCorrections = 0`. The same UFO directory and restriction file for both codes.
- Process (both codes; MadGraph without `NPprop=0`, which its restricted model no longer has as an order):

  ```
  define p = g u c d s u~ c~ d~ s~
  define wq = u c d s u~ c~ d~ s~
  generate p p > t t~ NP<=1 SMHLOOP=0 NPprop=0, (t > w+ b NP<=1 NPprop=0, w+ > wq wq NP=0), (t~ > w- b~ NP<=1 NPprop=0, w- > l- vl~ NP=0)
  add process (the charge-conjugate assignment of the W decays)
  ```
- Parameters: SM point, m_t = 172.5, Γ_t = 1.32, m_W = 80.399, Γ_W = 2.085, m_b = 4.18 GeV; 13.6 TeV, `bwcutoff = 15`.
  The two parameter cards were compared entry by entry and are identical.
- vibegraph: `integrate`, then `generate --reweight-card` with `change helicity False` and 86 `launch` blocks (one
  coefficient at ±0.5, ±1, ±2, and four pairs), with `--reweight-exact` and with `--reweight-couplings`.
- MadGraph: `smatrixhel` (helicity-summed) at the eight external momenta of each vibegraph event, with the event's
  α_s, at the SM point and at each hypothesis; the ratio is compared with vibegraph's `<wgt>` over the event weight.

## Observations (100 events, all 86 hypotheses)
1. C_φq3, C_bW (real and imaginary) and all 14 four-quark coefficients: max |MG/vibegraph − 1| ≤ 4e-8 per event,
   which is the precision of the printed weights.
2. C_tW, C_tG (real and imaginary): differences up to 1e-3 per event (2e-3 for pairs at c = 2), growing in proportion
   to the coefficient; C_φtb: up to 1e-5. The sample means of the ratios agree to about 1e-5.
3. The differences occur in gg-initiated events only; in qq̄-initiated events these operators also agree to 4e-8.
4. Per event, the difference is fully correlated (|ρ| = 1.000 for C_tW and C_tG, 0.996 for C_φtb) with the change of MadGraph's ratio when Γ_t is varied
   (1.32 → 1.40 GeV); extrapolated linearly, vibegraph corresponds to Γ_t ≈ 0 in MadGraph's ratio.
5. MadGraph evaluated with Γ_t = 1e-6 GeV reproduces vibegraph to ≤ 6e-8 per event for every hypothesis tested, for
   both `--reweight-exact` and `--reweight-couplings` weights. Varying Γ_W, m_b or the Yukawa masses does not change
   MadGraph's ratio in a correlated way.

Examples (ratio at c = 1):

| hypothesis | event | vibegraph | MadGraph, Γ_t = 1.32 | MadGraph, Γ_t = 1e-6 |
|---|---|---|---|---|
| C_tG | gg | 0.86520521 | 0.86521870 | 0.86520521 |
| C_tG | gg | 0.69212477 | 0.69218463 | 0.69212476 |
| C_tG | qq̄ | 0.81047658 | 0.81047660 | 0.81047660 |
| C_tW | gg | 0.63754836 | 0.63753979 | 0.63754835 |
| C_tW | gg | 0.79053973 | 0.79048738 | 0.79053974 |
| C_tW | qq̄ | 0.77702384 | 0.77702387 | 0.77702387 |

## Interpretation (an inference, not verified in the source)
The two resonant top propagators of the decay chain are common to every diagram and cancel in the ratio, so the
ratio can depend on Γ_t only through a top propagator that is not one of them. In this process that is the t- and
u-channel top exchange of gg → tt̄, which exists only for gluon-initiated events (observation 3). MadGraph's
standalone code keeps the width in that spacelike propagator; vibegraph's reweighting weights behave as if it has
none there. Operators that change the relative weight or the spin structure of those diagrams (C_tG in production,
C_tW and C_φtb through the spin correlation with the decays) then give ratios that differ at relative order Γ_t/m_t
of the operator effect, while a pure rescaling (C_φq3) and operators absent from gg (four-quark) cannot.

## Questions for the developers
- Is the width of a spacelike (t-channel) propagator dropped by design, in the event weight as well as in the
  reweighting, or only in one of them? We could not find it in the documentation.
- If it differs from MadGraph by design, a line in the "differences from MadGraph" documentation would help: the
  shipped amplitude references (`standalone_jamps`, `amplitude_oracle`), which we ran and which pass (95/95, 51/51),
  do not seem to include a case with a finite width in a t-channel line, so they do not show it.
- We have not compared absolute |M|² at the SM point, only ratios; the same convention should show there at relative
  order Γ_t/m_t in gg → tt̄ with decays.

For our use the effect is negligible, and a zero width in a spacelike propagator is arguably the better convention.
