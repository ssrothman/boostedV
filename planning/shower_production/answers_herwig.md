# Herwig: answers to questions 1–9 of the user review of the shower production plan

Answers to the Herwig items of `planning/Vpol_shower_production_plan-human.md` (2026-12-11). Each answer gives the
verdict first, then the evidence; an inference is marked as one, with the test that would settle it.

## Contents
1. [Momentum loss: a Herwig 7.3.0 bug in the top-decay ME correction, inactive on our production LHE](#1-momentum-loss)
2. [Colour partner (PartnerMethod, ScaleChoice)](#2-colour-partner)
3. [Kinematics reconstruction options](#3-kinematics-reconstruction)
4. [Matrix-element corrections](#4-matrix-element-corrections)
5. [Shower cutoff](#5-shower-cutoff)
6. [Dipole shower with its own tune](#6-dipole-shower-with-its-own-tune)
7. [Angular-ordered shower with the Lund string (TheP8I)](#7-angular-ordered-shower-with-the-lund-string)
8. [Colour-reconnection models](#8-colour-reconnection-models)
9. [A minimal Herwig set](#9-a-minimal-herwig-set)
10. [Runs, cost and files](#10-runs-cost-and-files)

Abbreviations: `H:` = Herwig 7.3.0p1 of LCG_109, `/cvmfs/sft.cern.ch/lcg/releases/LCG_109/MCGenerators/herwig++/7.3.0p1/x86_64-el9-gcc13-opt/share/Herwig/`;
`H72:` = Herwig 7.2.3p2 of LCG_106 (same path pattern); `src73:`, `src723:` = the release tarballs
`Herwig-7.3.0.tar.bz2` and `Herwig-7.2.3.tar.bz2` from herwig.hepforge.org, unpacked in `S/src/`;
`S` = `/uscms_data/d3/srothman/vpolgen/scratch_claude/answers_herwig_b`; `RN73` = Herwig 7.3 release note,
arXiv:2312.05175; `RN72` = Herwig 7.2 release note, arXiv:1912.06509; `LH` = Divisova et al., "Herwig 7 with the Lund
string model: tuning and comparative hadronization studies", arXiv:2509.02348. "Flagged" = an event whose final-state
4-momentum sum differs from (0, 0, 0; 13600) GeV by more than 1 GeV in any component (`S/hwcons.cc`); in every run
below the count equals that of Herwig's own "Momentum imbalance" warnings. "W first" / "b first": the order of the W
and b lines of each top decay in the LHE file (`S/tools/lheorder.py`).

**Errors of E1C P2 means.** Comparisons of two samples showered from the same LHE events are paired by event
(`S/compare.py`). A reseed null test (the nominal card with two sets of seeds on the same 10 000 events,
`S/nullcheck.py`) shows that the paired standard error underestimates the spread of the E1C P2 means: per-chunk pulls
have rms 1.89 (P2 about the jet axis) and 1.57 (about the truth axis), against 0.4–1.0 for jet mass, constituents and
the truth cos θ*; the full-sample reseed difference of ⟨P2_jet⟩ is +0.0082 ± 0.0038 (2.2σ) and its ρ₀₀ proxy
−0.046 ± 0.022. Every P2-based error below is therefore multiplied by 1.9; the other errors are as computed.
Likely cause (inference): the per-jet P2 = 1 − 1.5 M1²/M2 has a long tail, so the sample variance converges slowly;
test: the same null test with a robust (trimmed) mean.

## 1. Momentum loss

**Verdict.** It is a bug in Herwig 7.3.0 (also on the current development branch), in the hard matrix-element
correction of t → bW: when the LHE lists the b before the W, the W and its decay products are boosted with the wrong
Lorentz transformation after a hard emission b → bg in the dead zone. It hits every such event (1.6% of our tt̄
events) and moves the W by tens of GeV. **Our production LHE files (`TTsemi_tmpl*`, `_chain`, `_incl*`, and the
vibegraph pilot) list the W first, and there the defect is absent: 0 of 26 200 events with the nominal card, and 0 of
44 000 over 15 variant cards.** The existing Herwig 7.3 numbers of the AN (4M nominal from `tmpl0–9`) are therefore not affected
by this defect. Herwig 7.2.x does not show it because there the hard ME correction of every two-body decay is
switched off by another bug.

### 1.1 Rates

| LHE (order) | card | Herwig | flagged |
|---|---|---|---|
| `TTsemi_tmpl0` chunks 0–4 (W first) | `herwigLHE.in` | 7.3.0p1 | 0 / 10 000 |
| same | `herwigLHE.in` | 7.2.3p2 | 0 / 10 000 |
| same | CMS-like 7.3 card (`cmslike730`: Tune-Q2, Plain CR, CH3 MPI and PDF, α_s 0.118, stable K0S/Λ) | 7.3.0p1 | 0 / 10 000 |
| same | CMS-like 7.2 card (`cms723`) | 7.2.3p2 | 0 / 10 000 |
| same, other seeds (reseed null test) | `herwigLHE.in` | 7.3.0p1 | 0 / 10 000 |
| `TTsemi_tmpl0` chunks 5–7 and 9 (W first) | `herwigLHE.in` | 7.3.0p1 | 0 / 6200 |
| `TTsemi_tmpl0` chunks 5–8, 2000 or 4000 each (W first) | 15 variants of `herwigLHE.in` (`HardEmission None`; `MECorrMode` Soft, Hard; `HardEmission POWHEG`; no spin correlations; m_t 172.5; TheP8I; dipole; Q2, pT, DotProduct schemes; Maximum partner, with and without ISR; no ISR; `ScaleChoice Different`) | 7.3.0p1 | 0 / 44 000 |
| Herwig's own pp → tt̄ (`ttint`) | PPCollider + MEHeavyQuark | 7.3.0p1, 7.2.3p2 | 0 / 2000 each |
| `TTsemi_tmpl0` chunks 0–5 rewritten **b first** (`S/tools/lheswap.py`) | `herwigLHE.in` | 7.3.0p1 | 193 / 12 000 (1.61 ± 0.11%) |
| same, chunk 5 | `herwigLHE.in` | 7.2.3p2 | 0 / 2000 |
| same, chunk 5 | `HardEmission None` | 7.3.0p1 | 0 / 2000 |
| `TTsemi` chunk 0 (MadSpin, b first) | `herwigLHE.in` | 7.3.0p1 | 32 / 2000 |
| same, rewritten W first | `herwigLHE.in` | 7.3.0p1 | 0 / 2000 |
| `TTsemi` chunk 0 (b first), first 300 events (`showercat/events.hepmc`) | `herwigLHE.in` | 7.3.0p1 | 5 / 300 |

The same LHE events change from 0 to 1.3–1.9% flagged (per 2000-event chunk) when only the order of two lines is swapped, and back; the rate
vanishes without the ME correction and otherwise does not depend on the card (the earlier catalogue's 1–7% on `TTsemi` with Plain CR, Q2, General, no ISR, no MPI, no
hadronisation, `herwig_others.md` finding 2, were all b-first runs). With W first the 95% upper limit is 3 / 10 000
per configuration. The MadSpin-format samples `TTsemi`, `TTsemi_ext1`, `TTsemi_pt450` are b first; the decay-chain
samples `tmpl0–9`, `chain`, `incl0–9` and `vg/pilot/ev_exact.lhe` are W first (`lheorder.py` on 500 events each).

### 1.2 The missing 4-momentum
From the 193 flagged events of the b-first chunks 0–5 (`S/ana.py`):
- size: median |Δp| 88 GeV (10–90%: 60–180 GeV); median missing energy −17 GeV (the final state is about as often too
  energetic as not energetic enough);
- mass: Δp is spacelike (median m² −3200 GeV²) except where both tops are affected (two spacelike defects can add
  up to a timelike one; seen in one event of chunk 5). A spacelike defect cannot be a lost particle: it is the difference of two
  on-shell 4-vectors of the same mass (here the W);
- what balances it: nothing in the event. The defect sits entirely in one top-decay system (top against the
  end-of-shower particles descending from it) in 189 of 193 events (86 hadronic, 103 leptonic top); the rest have both
  tops affected or a few GeV attributed to the other system; each W system (W against its descendants) balances, and
  the production system in 184 of 193. The final state of
  that top carries W_wrong + b + g instead of t;
- direction: not fixed; it is the difference between the correct and the wrongly boosted W (Section 1.3).

### 1.3 Where and why
**Step and handler.** Step 2 (`ShowerHandler`, the angular-ordered `QTildeShowerHandler`), in the shower of the top
decay: event 65 of the 300-event record sums to (0, 0, 0; 13600) after step 1 and to (−49.5, 49.1, −45.6; 13532.6)
after step 2; hadronisation and decays add nothing (end-of-shower layer = final state to 4·10⁻⁵ GeV in that record).

**Mechanism** (from the source, `src73:Decay/PerturbativeDecayer.cc`, `getHardEvent`, lines 145–296):
1. The hard ME correction of a decay b → a c takes `cProgenitor = bornOutgoing()[0]`, `aProgenitor =
   bornOutgoing()[1]` (lines 167–168): the order of the decay products in the event record, i.e. the LHE line order.
2. For t → b W with the b first, c = b (colour triplet), a = W (singlet): the dipoles are `IFbc`, `IFc` (line 328 ff.);
   with W first they are `IFba`, `IFa` (line 332 ff.).
3. After an emission in the dead zone (`inDeadZone`, the ME correction), the spectator (the W) and everything that
   recoils with it is moved with a transformation, applied in `QTildeShowerHandler::setupMECorrection` to every
   outgoing line except the emitter (`src73:Shower/QTilde/QTildeShowerHandler.cc:3236–3243`):
   ```
   if(finalType.type==IFa || finalType.type==IFba) {
     LorentzRotation trans(cProgenitor->momentum().findBoostToCM());   // rest frame of the spectator c: correct
     trans.boost(spectator->momentum().boostVector());
   ...
   else if(finalType.type==IFc || finalType.type==IFbc) {
     LorentzRotation trans(bProgenitor->momentum().findBoostToCM());   // rest frame of the TOP, not of the spectator a
     trans.boost(spectator->momentum().boostVector());
   ```
   (lines 278–289). In the IFc branch the old W is taken to the top rest frame and then boosted with the new W velocity,
   so it ends up neither at the new W momentum nor on the top's momentum balance. By symmetry with the IFa branch the
   fix is `aProgenitor` in place of `bProgenitor` (inference from the code; not compiled and run).

**Check against the record** (`S/tools/ifc_test2.py` on the 300-event b-first record): exactly 5 of the 300 events
have a top whose b splits b → bg at the first step (the dead-zone emission), and these are exactly the 5 flagged
events. In each, the W copy after the emission agrees with the buggy transformation B(v_W,new) B(t)⁻¹ W_LHE to 0.2–6.8
GeV, and differs from the correct one B(v_W,new) B(W_LHE)⁻¹ W_LHE (= W_new = t − b − g) by 55–506 GeV.

**Versions.**
- Herwig 7.2.0–7.2.3 (and CMS's 7.2.2) have `if(born->bornOutgoing().size()==2) return RealEmissionProcessPtr();`
  (`src723:Decay/PerturbativeDecayer.cc:164`): the hard ME correction (and POWHEG emission) of every two-body
  perturbative decay (t → bW, W → q q̄', Z, H → f f̄) returns no emission. The fix (`!=2`) is the commit "fix major error
  in if statement" of 2022-01-22 (GitLab mirror `hep-mirrors/herwig`, commit 7a94469), on the 7.3 line only; the
  `herwig-7-2` branch still has `==2`. Hence 7.2.3p2 has neither the dead-zone emissions in t → bW and W → qq̄' nor the
  defect (0 / 2000 also on b-first LHE).
- 7.3.0 is the first version with the dead-zone emission, and with the IFc boost bug. The file is identical in the
  7.3.0 tarball, on the `herwig-7-3` branch of the mirror (head 2024-07-10) and on `default` (last change
  of the file 2022-07-06; branch head 2026-12-03).
- No newer Herwig exists: herwig.hepforge.org/downloads lists 7.3.0 as the latest tarball; cvmfs has 7.3.0p1 as the
  newest (LCG_109, LCG_110, sft nightlies; CMS externals only 7.2.x); `LH` says its tune "will be included in the
  Herwig 7.4 release".

### 1.4 Are the flagged events otherwise normal, and what happens to the W jet
They are the events with a dead-zone emission in a top decay, which is a physics selection (hard b-side radiation),
so even correct events of this class differ from the average. The clean comparison is the same LHE events showered W
first (correct) against b first (defect), seeds identical (`S/bugeffect.py`, hard W pT 200–450 GeV, one matched
AK8 jet per event; chunks 0–4, 10 000 events, 156 flagged; 4212 events with a W jet in both orders, 62 of them flagged):

| W-jet observable (62 flagged events) | W first (correct) | b first (defect) | difference |
|---|---|---|---|
| jet mass [GeV] | 97.7 | 102.6 | +4.9 ± 3.2 |
| soft-drop mass [GeV] | 87.5 | 93.4 | +6.0 ± 4.3 |
| pT(jet) / pT(W, hard process) | 1.18 | 1.24 | +0.06 ± 0.04 |
| pT(W after shower) / pT(W, hard process) | 1.00 | 1.05 | +0.050 ± 0.029 |
| constituents | 53.8 | 60.3 | +6.5 ± 2.9 |
| E1C P2 about the jet axis | −0.114 | −0.102 | +0.011 ± 0.049 |
| cos 2φ about the jet axis (error not null-tested) | 0.025 | 0.097 | +0.07 ± 0.04 |
| truth P2(cos θ*) as computed from the record | −0.115 | −0.104 | +0.011 ± 0.004 |

In the record the W is moved by 55–506 GeV (Section 1.3); after the rest of the shower the W jets of these events come
out harder, more massive and with more constituents (each at 1.5–2.3σ with 62 events), and the truth decay angle
that `vpolhepmc` computes from the showered W moves with them (3σ). They are 1.5% of the W jets (83 of 5016). A
flagged event is otherwise an ordinary event with a hard b-side emission.

Unflagged events of the two orders agree (13 observables, 4150 events: all within 1.6σ, the E1C P2 about the truth axis included once its error is corrected: +0.0068 ± 0.0048; the reseed null test gives +0.0077 on the same observable; the jet-axis P2 that the analysis uses: +0.0005 ± 0.0072).

### 1.5 Bias on ρ₀₀
On b-first input (`S/bugeffect.py`, the same 10 000 events; one-moment proxy Δρ₀₀ = −Δ⟨P2_jet⟩ / 0.3a with
the analysing power a = 0.589 of the correct sample):
- keeping the flagged events: Δρ₀₀ = −0.001 ± 0.004 (1.5% of the jets times their paired shift; the direct paired
  difference of the full samples, −0.004 ± 0.040, agrees but is 10× less precise);
- dropping them: Δρ₀₀ = −0.003 ± 0.005 (they are a physics selection, hard b-side radiation; their truth
  ⟨P2(cos θ*)⟩ is −0.115 ± 0.049 against −0.072 ± 0.006 for the rest).

Both are below the 0.01 target, because the defect is rare (1.5% of W jets) and the jet-axis P2 moves little. On
W-first input, as in our production, there is nothing to keep or drop.

### 1.6 Which version, and are the existing 7.3 numbers trustworthy
- **Use Herwig 7.3.0p1**, with the W-first decay-chain LHE we already produce. Guard: run `S/tools/lheorder.py` on
  every new LHE source (POWHEG, vibegraph production, MadSpin) before showering it with Herwig, and rewrite b-first files
  with `S/tools/lheswap.py`; keep the per-event momentum flag in the records as a tripwire (expected 0). The
  alternative of patching the one line needs a private Herwig build and is not needed for W-first input.
- **Not 7.2.3p2**: its hard ME correction in t → bW and W → qq̄' is silently off (Section 4), it has the 7.2 tune and
  cluster model, and its dipole shower crashes on our events (segmentation fault in
  `DipoleVertexRecord::prepareParticleDecay` after 30 of 2000 events, `S/out/dipole_723_c5/`).
- **The existing Herwig 7.3 numbers** (`recoil_table.tex`, the 4M `tmpl0–9` productions) are not affected by this
  defect (W-first input, 0 / 10 000). Two other known caveats remain (from `herwig_others.md`): K0S and Λ decay in
  Herwig (the production card has no `MaxLifeTime 10*mm`), and the dipole number comes from the untuned five-flavour
  card (Section 6). The early `TTsemi_Herwig` reshowers (MadSpin LHE, b first) were affected at 1.6% if they ran 7.3.0p1, as
`submit_herwig.py` (LCG_109) does now.
- Reporting the bug to the Herwig authors (a short report with the code lines and the order test) is outward-facing,
  hence the user's decision.
- Side observation: Herwig 7.3 discards an event about once per 2000 ("Too many tries ... to generate decay of
  D_s0(2590)") and then reads the next LHE event, so the event index of a Herwig sample drifts against its LHE file;
  pairing with Pythia must go through the LHE momenta (as `records.checkPairing` does), not through the index.

## 2. Colour partner

**Verdict.** `PartnerMethod` decides, for each gluon that starts a shower, which of its two colour partners sets the
cone (maximum angle) and starting scale of its radiation: `Random` picks one at random (the Herwig default since
Herwig++, "a uniform random choice is made between the two possible partners", Herwig++ manual arXiv:0803.0883
§6.3), `Maximum` the one with the largest angle, i.e. the widest cone and the most radiation. In our events it acts on
the incoming gluons (ISR) and, by inference, on every other gluon that starts a shower: MPI gluons and the dead-zone
gluons of the decays, which `setupMECorrection` turns into new shower progenitors. `Maximum` is disfavoured by data and is not a tuned
option: RN72 §8 reports that minimum-bias charged multiplicity against rapidity "prefer[s] choices with a random colour
partner for gluons in the hard process", and the MPI model was retuned together with the chosen default (the
choice "used previously in the showering of NLO matched samples and external LHE files", i.e. Random, Partner). Not a credible
uncertainty as is; at most a tier-3 spot check.

**Why so large (inference, partly tested).** The fit shift −0.13 (Herwig +0.049, Maximum −0.082, `recoil_table.tex`)
comes with a larger W recoil (median angle 50.6 → 56.2 mrad, |ΔpT|/pT 0.042 → 0.050). Our 4000-event test (`tmpl0`
chunks 6–7, paired by LHE event; `S/compare.py`):

| comparison | jet mass [GeV] | n_const | pT(jet)/pT(W) | median W angle [mrad] | ⟨P2_jet⟩ | ρ₀₀ one-moment proxy |
|---|---|---|---|---|---|---|
| Maximum − Random | +3.2 ± 0.8 | +2.4 ± 0.6 | +0.024 ± 0.006 | 52.1 → 56.4 | −0.012 ± 0.011 | +0.06 ± 0.06 |
| Maximum − Random, both without ISR | +1.0 ± 0.5 | +0.2 ± 0.5 | +0.004 ± 0.002 | 0.70 → 0.65 | −0.011 ± 0.009 | +0.05 ± 0.05 |
| ScaleChoice Different − Partner | +0.3 ± 0.8 | −0.3 ± 0.6 | −0.001 ± 0.006 | 52.1 → 49.9 | −0.016 ± 0.012 | +0.09 ± 0.06 |

- The extra jet mass, constituents, jet pT and W recoil of `Maximum` disappear without ISR: they come from wider-angle
  ISR off the incoming gluons, which both enters the W jet and recoils the tt̄ system.
- ⟨P2_jet⟩ itself moves by about one corrected standard deviation in every line: 4000 events do not resolve the
  part of the shift that acts inside the W jet (possible through the dead-zone gluon of W → qq̄'g, whose partner is
  chosen by the same switch; inference).
- The one-moment proxy (−Δ⟨P2_jet⟩ / 0.3a, a ≈ 0.6) is +0.06 ± 0.06, 3σ away from the −0.13 fit shift: the fit uses the
  shapes of the jet-mass, constituent and E1C spectra, which the extra ISR changes, not only ⟨P2_jet⟩ (inference).
  Reproducing −0.13 and its split into ISR and in-jet parts needs the fit on samples of the 4M size.

`ScaleChoice` (`Partner`: "scale of all interactions is that of the evolution partner"; `Different`: "allow each
interaction to have different scales") is shown in RN72 Fig. 4 together with the partner choice; the default
`Partner` goes with the tune. Its proxy shift, +0.09 ± 0.06, comes with no change of jet mass, constituents or W
recoil; not a recommended variation either.

CMS: `Herwig7LHECommonSettings_cfi.py:39-40` sets `Random`, `Partner` (as Herwig's `LHE.in:96-97`).

## 3. Kinematics reconstruction

**Verdict.** Keep the defaults; these options are not physics uncertainties for LO LHE input but consistency choices,
and the one alternative Herwig documents (`General`, `Rapidity`, `LongTransBoost`, spin correlations off) is required
only for MC@NLO subtraction and, per Herwig's own `LHE.in`, "give[s] worse physics results with POWHEG". Expected
importance: small, except that `ReconstructionOption` decides how the shower recoil is shared with the W (measured
−0.012 for `General`).

What they do (`fulldescribe` in 7.3.0p1, `S/p8desc/desc2.txt`; defaults `H:defaults/Shower.in:42-45`):

| option | default | what it sets | alternatives |
|---|---|---|---|
| `ReconstructionOption` | `Colour3` | after the shower, the jets are put back on their new masses one colour-connected system at a time, in order of the pT of the emissions (hardest first), the colour partner reconstructed together | `General` (one global rescaling that ignores colour), `Colour`, `Colour2` (FF, then IF, then II), `Colour4` (as Colour3, partner left on mass shell) |
| `InitialStateReconOption` | `SofterFraction` | how the ISR recoil is shared between the two incoming legs (the new scheme of arXiv:2107.04051, cited in RN73 §2.2) | `Rapidity` (keeps ŝ and the rapidity), `Longitudinal` |
| `InitialInitialBoostOption` | `LongTransBoost` | how the hard system is boosted after ISR | `OneBoost` |
| `FinalFinalWeight` | `Yes` | rejects final-state emissions whose reconstructed kinematics break the ordering (the "Veto" of the DotProduct-Veto scheme) | `No` |

- Herwig's own templates: `H:LHE.in:95-103` (LO LHE) keeps the defaults and has `General`, `Rapidity`,
  `LongTransBoost`, `SpinCorrelations No` commented out under "with MC@NLO these parameters are required for
  consistency of the subtraction terms / suggested parameters (give worse physics results with POWHEG)";
  `LHE-MCatNLO.in`, `LHE-FxFx.in`, `LHE-MGMerging.in` set them; `LHE-POWHEG.in` does not.
- CMS: the POWHEG block keeps `Colour3`, `SofterFraction`, `LongTransBoost`; the MG5aMCatNLO block (also used for
  MadGraph LO, e.g. the HIG EWK ℓℓjj fragment) sets `General`, `Rapidity`, `LongTransBoost`
  (`Herwig7LHEMG5aMCatNLOSettings_cfi.py:7-9`, `herwig_others.md` §5). For our LO MadGraph tt̄ the Herwig authors'
  `LHE.in` is the reference, i.e. the defaults.
- `FinalFinalWeight` belongs to the evolution scheme (the DotProduct and Q2 snippets set it to `No`): demoted with the
  schemes.

## 4. Matrix-element corrections

**Verdict.** The default (`HardEmission MECorrection`, `MECorrMode HardPlusSoft`, `UseMEForT2 ME`) is what Herwig
recommends for LO input with resonance decays, and nothing in Herwig's LHE templates or in the CMS settings changes it.
Keep it on in all Herwig runs. Two code facts matter more than the options: in Herwig 7.2.x the hard part is silently
off for all two-body decays (Section 1.3), and in 7.3.0 it carries the b-first bug. A "no ME correction" run is not a
recommended variation (no Herwig template uses it); as the analogue of Pythia's no-MEC point it is
`HardEmission None` (tier 2, H5 in Section 9).

- Options (`fulldescribe`): `HardEmission` None / MECorrection ("old fashioned ME correction", default) / POWHEG
  ("Powheg style hard emission", uses the decayers' own Sudakov); `MECorrMode` HardPlusSoft (default) / Hard (fills
  the dead zone only) / Soft (reweights the shower emissions inside the shower region only); `Top:UseMEForT2`,
  `WDecayer:UseMEForT2` ME (default: the T2 region of the decay is filled by the matrix element) / Shower.
- They act on the hardest gluon in t → bW(g) and W → qq̄'(g); the production tt̄ (+ jet) is LO from MadGraph and gets
  no Herwig correction.
- Herwig's templates: `LHE.in` sets nothing; `LHC-Powheg.in` and the BSM examples set `HardEmission POWHEG` for internal
  processes and decays. CMS sets none of these (`herwig_others.md` §5).
- First looks at 2000 events (paired by LHE event, `tmpl0` chunk 5, `S/compare.py`; one-moment ρ₀₀ proxy ±0.09 each):
  `HardEmission None`: W pT ratio −0.017 ± 0.007, n_const +2.5 ± 0.8, proxy −0.04; `MECorrMode Soft`
  (no dead-zone emission): −0.003 ± 0.006, −1.2 ± 0.7, −0.04; `Hard` (no soft reweighting): −0.046 ± 0.006,
  +6.8 ± 0.8, +0.05; `POWHEG`: −0.009 ± 0.007, −0.2 ± 0.8, 0.00, but the POWHEG top decayer reports
  "WEIGHT PROBLEM /Herwig/Decays/Top 340.682" (its emission sampling overshoots its bound by 340×): not usable without
  raising its enhancement factors.
- 7.2.3p2 minus 7.3.0p1 on the same 10 000 events (`herwigLHE.in` each; 7.2.3 also has the older tune and no
  dead-zone emission in the decays): jet mass +1.6 ± 0.5 GeV, n_const +4.3 ± 0.4, ρ₀₀ proxy +0.01 ± 0.04.

## 5. Shower cutoff

**Verdict.** Varying pT_min alone is not coherent: in Herwig it is tuned together with α_s and the cluster parameters,
and it sets where the cluster model takes over. Demote it, as for Pythia. If a cutoff point is wanted, use a complete
tune with another cutoff, not the nominal with pT_min moved.

- The tunes tie it to α_s and hadronisation: 7.3.0 default α_s^FSR 0.102337 with pT_min 0.654714 GeV, retuned together
  with the new cluster fission (`H:defaults/Shower.in:121,200`; RN73 Table 4, tuning in arXiv:2312.02757); the
  scheme tunes in `H:snippets/Tune-*.in` pair them as DotProduct-Veto 0.1186 / 0.958, DotProduct 0.1136 / 0.924, pT
  0.1074 / 0.900, Q2 0.1244 / 1.136, each with its own cluster parameters (`ClMaxLight`, `ClPowLight`, `PSplitLight`,
  …); these snippets are the 7.2 tunes (identical to `H72:` apart from the `AlphaQCD` → `AlphaQCDFSR` rename).
- Herwig authors (arXiv:1605.01338 §2.3): "At least two parameters in our shower algorithms are typically obtained in
  the course of tuning to data, the strong coupling α_s(M_Z), and the shower cutoff parameter"; cutoff variations are
  used there as a probe of hadronisation sensitivity, not as a shower uncertainty.
- Moving pT_min moves radiation between the shower and the cluster model, which the tune has balanced (inference;
  test: the jet-mass and multiplicity spectra of a pT_min variation against those of the matching `Tune-*.in`).

## 6. Dipole shower with its own tune

**Verdict.** It runs: 7.3.0p1, `herwigLHE.in` followed by the block below; 200 events locally (124 s, 0 flagged,
largest BasicConsistency violation 0.22 MeV, K0S and Λ stable, no partons or clusters in the final state) and 2000 events on condor (2178 s, 1.1 s per event, about 3× the
angular-ordered shower; 0 flagged; largest violation 0.55 MeV).
The "own tune" is `Dipole_AutoTunes_gss.in`, which in 7.3.0p1 is the 7.2 dipole tune unchanged (only α_s split into
FSR/ISR): it sets α_s 0.118, the IR cutoff 1.000896 GeV, CMW, and its own cluster parameters, but none of 7.3's new
cluster-model or strangeness parameters, so it is a hybrid of a 7.2 tune and the 7.3 cluster model — the best available,
not a validated 7.3 tune.

```
read snippets/DipoleShowerFourFlavours.in
set /Herwig/EventHandlers/LesHouchesHandler:CascadeHandler /Herwig/DipoleShower/DipoleShowerHandler
read snippets/Dipole_AutoTunes_gss.in
set /Herwig/Particles/b:NominalMass 4.7
set /Herwig/DipoleShower/DipoleShowerHandler:RestrictPhasespace Yes
set /Herwig/DipoleShower/DipoleShowerHandler:MaxPtIsMuF Yes
insert /Herwig/DipoleShower/DipoleShowerHandler:OffShellInShower 0 6
insert /Herwig/DipoleShower/DipoleShowerHandler:OffShellInShower 1 -6
insert /Herwig/DipoleShower/DipoleShowerHandler:OffShellInShower 2 24
insert /Herwig/DipoleShower/DipoleShowerHandler:OffShellInShower 3 -24
set /Herwig/Decays/DecayHandler:MaxLifeTime 10*mm
set /Herwig/Decays/DecayHandler:LifeTimeOption Average
```
(full card `S/cards/dipole.in`). Why each line:
- four flavours: our LHE has massive b quarks (4.7 GeV); the five-flavour snippet of the repository card
  `variations/herwigDipole.in` makes the b massless and is the untuned setup behind the dipole row of
  `recoil_table.tex`;
- `b:NominalMass 4.7` after the tune: the tune sets 4.700501, and the dipole shower then aborts ("off-shell coloured
  particle … OffShellInShower") because the LHE b (4.7) is off shell by more than its 10⁻⁵ tolerance;
- `OffShellInShower` for t and W: the LHE tops and Ws are off shell (Breit–Wigner masses);
- `RestrictPhasespace`, `MaxPtIsMuF` on the dipole handler: the same starting-scale choice as the angular-ordered card;
- the two `DecayHandler` lines: K0S, Λ, Σ, Ξ, Ω stable as in CMS (`Herwig7StableParticlesForDetector_cfi.py`).
- The dipole shower in 7.2.3p2 is not an option (crash, Section 1.6).

## 7. Angular-ordered shower with the Lund string

**Verdict.** TheP8I 2.0.4 (LCG_109) runs with the 7.3.0p1 angular-ordered shower: 200 events locally (62 s, 0 flagged,
largest violation 0.34 MeV, no partons or clusters in the final state) and 2000 events on condor (0 flagged). The tune
exists (the "LH tune", `LH`: Herwig 7.3 angular-ordered shower + Lund string + Pythia's QCD-based CR, tuned to LEP and
LHC data, cited in RN73 §3.6), but **no input file is published**: the paper lists the values and says the tune will
ship with Herwig 7.4. A draft card that transcribes the paper's values runs (below); its mapping of the colour-reconnection
switches onto TheP8I interfaces is unverified, so it should be confirmed with the authors before use.

Base block (as tested, `S/cards/p8i.in`; run `Herwig read` and `Herwig run` both with
`-L /cvmfs/sft.cern.ch/lcg/releases/LCG_109/MCGenerators/thep8i/2.0.4/x86_64-el9-gcc13-opt/lib64/ThePEG`):
```
library libTheP8I.so
mkdir /TheP8I
create TheP8I::StringFragmentation /TheP8I/Handlers/StringFrag/StringFragmenter libTheP8I.so
create TheP8I::TheP8IStrategy /TheP8I/StdStrategy libTheP8I.so
set /Herwig/EventHandlers/LesHouchesHandler:HadronizationHandler /TheP8I/Handlers/StringFrag/StringFragmenter
set /Herwig/Generators/EventGenerator:Strategy /TheP8I/StdStrategy
set /Herwig/Decays/DecayHandler:MaxLifeTime 10*mm
set /Herwig/Decays/DecayHandler:LifeTimeOption Average
```
Draft LH-tune additions (`S/cards/p8iLH.in`; values from `LH` Tables 1–4 and 12; 200 events run, 52 s, 0 flagged):
```
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringZ_aLund 0.75
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringZ_bLund 0.90
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringPT_sigma 0.31
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringZ_aExtraSQuark 0.18
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringZ_aExtraDiquark 0.05
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringZ_rFactC 0.68
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringZ_rFactB 1.27
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_probStoUD 0.19
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_probQQtoQ 0.08
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_probSQtoQQ 0.99
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_probQQ1toQQ0 0.02
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_etaSup 0.51
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_etaPrimeSup 0.18
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_popcornRate 0.73
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_mesonUDvector 0.33
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_mesonSvector 0.68
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_mesonCvector 1.07
set /TheP8I/Handlers/StringFrag/StringFragmenter:StringFlav_mesonBvector 1.85
set /TheP8I/Handlers/StringFrag/StringFragmenter:CRreconnect 1
set /TheP8I/Handlers/StringFrag/StringFragmenter:CRmode 1
set /TheP8I/Handlers/StringFrag/StringFragmenter:CRm0 2.87
set /TheP8I/Handlers/StringFrag/StringFragmenter:CRjunctionCorrection 4.55
set /Herwig/Shower/AlphaQCDFSR:AlphaIn 0.126
set /Herwig/Shower/PTCutOff:pTmin 1.03
set /Herwig/Shower/AlphaQCDISR:AlphaIn 0.124
set /Herwig/Shower/ShowerHandler:IntrinsicPtGaussian 1.304*GeV
set /Herwig/UnderlyingEvent/MPIHandler:Power 0.23
set /Herwig/UnderlyingEvent/MPIHandler:pTmin0 3.13
set /Herwig/UnderlyingEvent/MPIHandler:Offset 530.5
set /Herwig/UnderlyingEvent/MPIHandler:InvRadius 1.14
set /Herwig/Partons/RemnantDecayer:ladderMult 0.57
set /Herwig/Partons/RemnantDecayer:ladderbFactor 0.97
set /Herwig/UnderlyingEvent/MPIHandler:DiffractiveRatio 0.21
set /Herwig/Hadronization/ColourReconnector:ColourReconnection No
```
Unverified in this mapping: `CRmode 1` = Pythia's QCD-based model (TheP8I's own default is 1, range 0–4, as Pythia's
`ColourReconnection:mode`); the paper's `CRlambdaForm` is left at TheP8I's default; the paper's μ² is mapped to
`InvRadius`; the evolution scheme is not stated in `LH` (the card keeps 7.3's DotProduct-Veto); `LH` uses CT14LO, we
keep our PDF. The Herwig cluster CR line is inert with the string (the cluster handler is replaced) and only documents
intent.

**Untuned (Monash defaults inside TheP8I) means**: Pythia's Monash string parameters (e.g. `StringZ_aLund` 0.68, the
TheP8I default) fragment partons from a shower whose α_s 0.102 and pT_min 0.655 GeV were tuned for clusters; the string
then sees more and softer partons than Pythia's own shower gives it (inference). Seen: 181 charged pions per event
against 150 with clusters (different 200-event sets; the draft LH card gives 195, but also has its own MPI); on W jets
(2000 events, paired) n_const and jet mass agree with the cluster nominal within 1 constituent and 1.1 GeV, W pT ratio
−0.017 ± 0.006, ρ₀₀ proxy +0.04 ± 0.09. These comparisons mix two effects: the cluster runs here decay K0S and Λ
(`herwigLHE.in` as is), the TheP8I runs keep them stable. A Monash or CP5 hadronisation on Herwig's shower is a cross of two tunes: it isolates
"string instead of cluster" only to the extent that the shower–hadronisation interface does not matter, which is
exactly what the LH tune corrects.

## 8. Colour-reconnection models

**Verdict.** In 7.3.0 only `Baryonic` (the default, probabilities 0.95 / 0.7, `H:defaults/Hadronization.in:47,56-57`)
is tuned together with the default shower, cluster and MPI parameters. `Plain` has tuned parameter sets only from
older tunes: Herwig 7.1 (probability 0.652710 with MPI pTmin0 3.568, InvRadius 1.490, Power 0.420; 7.1.6
`defaults/Hadronization.in:55-56`, `UnderlyingEvent.in:49-56`) and CMS CH3 (0.4712 with 3.04, 1.284, 0.1362), both on
the 7.1 shower and cluster model. `Statistical` and `BaryonicMesonic` have no tuned set in 7.2 or 7.3 (7.3's BaryonicMesonic values
are placeholders, e.g. four of its five probabilities 0.5; the annealing parameters 0.9 / 50 / 5.0 / 0.1 are class
defaults, while 7.1.6's defaults file set 0.01 / 0.21 / 10 / 0.66 next to its Plain default). The two to pick: **`Baryonic` (nominal) and `Plain` with the CH3 probability and MPI
(0.4712, pTmin0 3.04, InvRadius 1.284, Power 0.1362)** — the only alternative with a published tuned set and the one
CMS uses; second choice `ColourReconnection No` as an extreme bound (untuned, like Pythia's CR off).

- Algorithms (`fulldescribe`): Plain ("as in Herwig 2.5.0", Gieseke–Röhr–Siódmok arXiv:1206.0041), Statistical
  (simulated annealing, same paper), Baryonic (introduced in 7.1.5, default since 7.2, RN72 §6, arXiv:1710.10906), BaryonicMesonic (7.3,
  reconnections to and from mesonic clusters).
- RN73 lists no CR tunes. MPI and CR are tuned together (RN72 §8: "the combination of all the changes … required a
  retuning of the MPI model"), so a CR variation should carry its MPI set.
- On our LHE the CMS-like card (Plain 0.4712 + CH3 MPI, Q2 tune) runs without any momentum flag (0 / 10 000).

## 9. A minimal Herwig set

All on W-first LHE, Herwig 7.3.0p1 (LCG_109), `herwigLHE.in` + the two `DecayHandler` lines, momentum flag recorded.
Card names are those of `S/cards/` (to be moved to `analysis/studies/vpol/gen/variations/` when the production is set
up).

**Tier 1 (minimal)**

| run | card | change against the nominal | why |
|---|---|---|---|
| H0 | `nomfix` = `herwigLHE.in` + `MaxLifeTime 10*mm`, `LifeTimeOption Average` | — | nominal second generator (angular-ordered, cluster, Baryonic CR) |
| H1 | `dipole` (Section 6) | dipole shower, four flavours, `Dipole_AutoTunes_gss.in` | apples-to-apples second shower with its own tune |
| H2 | `crPlainCH3` = `nomfix` + `ColourReconnector:Algorithm Plain`, `ReconnectionProbability 0.4712`, `MPIHandler:pTmin0 3.04`, `InvRadius 1.284`, `Power 0.1362` | CR model with its tuned MPI | colour reconnection, kept by the user |

**Tier 2 (expanded)**

| run | card | change | why |
|---|---|---|---|
| H3 | `p8iLH` (Section 7) | Lund string, LH tune (draft) | second hadronisation model with a tune; after the CR mapping is confirmed |
| H4 | `crOff` = `nomfix` + `ColourReconnector:ColourReconnection No` | no CR | CR bound, analogue of Pythia's CR off |
| H5 | `noME` = `nomfix` + `ShowerHandler:HardEmission None` | no hard/soft ME correction in t → bW, W → qq̄' | analogue of Pythia's no-MEC point; size of the dead-zone physics |
| H6 | `general` = `nomfix` + `KinematicsReconstructor:ReconstructionOption General` | global recoil reconstruction | the one documented alternative recoil treatment (−0.012 measured) |

**Tier 3 (spot checks only)**: `PartnerMethod Maximum` (disfavoured by data, Section 2); `ScaleChoice Different`; the
evolution-scheme tunes `Tune-Q2/pT/DotProduct.in`; `SpinCorrelations No`; `MECorrMode Soft` / `Hard`;
`HardEmission POWHEG` (after fixing its weight bound); pT_min and hadronisation-parameter variations; 7.2.3p2.
H2's card (`crPlainCH3`) and H4 are one or two lines each and were not run as such here (Plain 0.4712 with the CH3
MPI ran inside the CMS-like card); H1, H3 (200 events), H5 and the base of H3 ran here (Sections 1, 6, 7); H6 is the
existing `variations/herwigGeneral.in`.

## 10. Runs, cost and files

- Condor (LPC, 2000 events per job, 0.2–0.6 s per event, peak memory 610 MB): pilot 86807780 (lpcschedd6, 1 job),
  main 86807788 (lpcschedd6, 33 jobs), partner 31346871 (lpcschedd5, 10), scheme 86807798 (lpcschedd6, 6), order
  31346913 (lpcschedd5, 5), paired 31346915 (lpcschedd5, 5), reseed 86807843 (lpcschedd6, 5); 65 jobs, all exit code
0. CPU: 10.9 CPU-hours of the 30 allowed (median wall 10 min per job).
- Local: the 200-event tests of the dipole, TheP8I, LH-draft and 7.2.3 cards (a few minutes each).
- Code and outputs in `S`: `hwcons.cc` (per-event momentum sums by system), `job.sh`, `mkcards.py`, `mksub.py`,
  `ana.py` (flag rates, defect shape, W jets), `compare.py` (paired comparison of two samples), `bugeffect.py`
  (Section 1.4–1.5), `nullcheck.py` (reseed null test of the paired errors), `tools/lheorder.py`, `tools/lheswap.py`, `tools/ifc_test2.py`, `cards/`, `out/<card>_<version>_c<chunk>/`
  (TSV, ntuple, Herwig log), `src/` (Herwig 7.2.3 and 7.3.0 sources, the GitLab-mirror files).
