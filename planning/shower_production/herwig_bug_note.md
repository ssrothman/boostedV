# Note: momentum non-conservation in Herwig 7.3.0 for t → bW read from an LHE file with the b before the W

Written for the user (2026-12-11) as a basis for contacting the Herwig authors. Nothing has been sent. The full
evidence, with scripts and logs, is `answers_herwig.md` §1; [M] marks what was measured, [S] what was read in the
source, [I] an inference.

## Summary
In Herwig 7.3.0 (7.3.0p1 of LCG_109), showering LHE events of pp → tt̄ with decayed tops, 1.6% of the events do not
conserve momentum when the LHE record lists the b quark before the W among the top's daughters. With the W listed
first, the same events are fine. The cause appears to be one line in the hard matrix-element correction of
two-body decays, which uses the wrong rest frame for the spectator in one of two symmetric branches.

## What is seen [M]
- Events: LO tt̄, one top leptonic and one hadronic, tops and W bosons in the record; shower with the
  angular-ordered `QTildeShowerHandler`, with our card based on Herwig's `LHE.in` (`herwigLHE.in` in the repository).
- b listed first: 193 of 12 000 events (1.61 ± 0.11%) fail momentum conservation after the shower step, by a
  median of 88 GeV (60–180 GeV for the 10–90% range). Events decayed by MadSpin are written this way: 32 of 2000.
- W listed first, the same events: 0 of 12 000 after rewriting; 0 of 26 200 on files generated that way; 0 of
  44 000 over 15 variations of the shower card.
- Swapping the two daughter lines of the same events (with the mother indices renumbered) switches the effect on
  and off. Same seeds.
- With `HardEmission None` the effect is absent (0 of 2000, b first).
- The imbalance is spacelike (median m² of −3200 GeV²) and sits inside one top-decay system in 189 of 193 events:
  the particles descending from that top do not sum to the top. Each W balances against its own descendants.
- The step: the event sums to the beam momentum after the hard-process step and not after the shower step;
  hadronisation and decays add nothing.
- The affected events are exactly those with a first branching b → bg in the top decay: in a 300-event record, 5
  events have it and the same 5 are the ones that fail.

## Where it comes from [S, I]
`Decay/PerturbativeDecayer.cc`, `getHardEvent` (7.3.0 tarball, lines 145–296):
1. For a decay b → a c the code takes `cProgenitor = bornOutgoing()[0]` and `aProgenitor = bornOutgoing()[1]`:
   the roles follow the order of the daughters in the event record. For t → b W with the b first, c is the b
   and a is the W, and the dipoles are `IFbc`, `IFc`; with the W first they are `IFba`, `IFa`.
2. After an emission in the dead zone the spectator is moved to its new momentum:
   ```
   if(finalType.type==IFa || finalType.type==IFba) {
     LorentzRotation trans(cProgenitor->momentum().findBoostToCM());
     trans.boost(spectator->momentum().boostVector());
   ...
   else if(finalType.type==IFc || finalType.type==IFbc) {
     LorentzRotation trans(bProgenitor->momentum().findBoostToCM());
     trans.boost(spectator->momentum().boostVector());
   ```
   In the first branch the old spectator is taken to its own rest frame and boosted to the new velocity. In the
   second branch the boost to the rest frame is that of `bProgenitor`, the decaying top, not of the spectator.
3. Check on the event record [M]: in the 5 failing events of the 300-event record, the W after the emission
   agrees with "boost by the top's rest frame, then by the new W velocity" to 0.2–6.8 GeV, and differs from the
   correct new W (t − b − g) by 55–506 GeV.
4. By symmetry with the first branch, `aProgenitor` in place of `bProgenitor` would be the fix [I]. This has not
   been compiled or run.

## Versions [S, M]
- 7.3.0 is the first release in which this code path is reached. In 7.2.0–7.2.3 the function returns no emission
  for every two-body decay (`if(born->bornOutgoing().size()==2) return RealEmissionProcessPtr();`), corrected to
  `!=2` on the 7.3 line by the commit "fix major error in if statement" (2022-01-22). 7.2.3p2 shows no momentum
  loss on the same b-first events (0 of 2000), and no dead-zone emission in t → bW or W → qq̄′ either.
- The file is unchanged on the `herwig-7-3` and `default` branches of the public mirror as of 2026-12.

## Effect on the events [M]
Same events showered in both orders, 62 affected events with a matched large-radius W jet: jet mass +4.9 ± 3.2
GeV, constituents +6.5 ± 2.9, jet pT over the hard-process W pT +0.06 ± 0.04. They are 1.5% of the W jets.

## How to reproduce
1. Any LO tt̄ LHE file with the tops decayed in the record and the b before the W in the daughter list (MadSpin
   output is such a file); or swap the two lines of a W-first file and renumber the mother indices.
2. Herwig 7.3.0 with the `LHE.in` setup, a few thousand events, HepMC output or an analysis handler that sums the
   final-state momenta.
3. Count the events whose final state does not sum to the beam momentum (the defects are tens of GeV, far above
   rounding): about 1.6%; none with the
   W first or with `set /Herwig/Shower/ShowerHandler:HardEmission None`.
Our scripts for the swap, the momentum sum and the per-system balance are in
`/uscms_data/d3/srothman/vpolgen/scratch_claude/answers_herwig_b/tools/` (`lheswap.py`, `lheorder.py`,
`ifc_test2.py`).

## What we do meanwhile
All LHE files for Herwig are written with the W first and checked; a momentum-conservation flag is kept per event.
