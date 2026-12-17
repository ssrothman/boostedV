# Design check: the Herwig dipole shower (H1) against H0 and P0 (`planning/shower_production/herwig_dipole.md`)

Reviewer: general-kit:reviewer (fresh agent), 2026-12-16. Scope: the method card (§0 source facts, §1 WP1–WP5 and the
budget) only, not the code. Read for context: `step1_read.md` §2.1, §2.2, §2.5, §3, and its review
`reviews/20261216-step1-read-results.md`. Checked against: the ThePEG 2.3.0 headers (`UtilityBase.tcc`), the Herwig 7.3.0
sources (`DipoleEventRecord.cc`, `QTilde/Kinematics/KinematicsReconstructor.cc`), `bvana.spin.helicityAnglesP4`, the
cached ATLAS paper (`literature/.cache/2311.07288/`, text and PDF p. 26), the step-1 output
`step1_read/results/restA/helicity_t1H1/helicity_t1H1.npz`, and the per-event quick-sample columns that already sit in
`S/quick/{t1H0,t1H1,t1P0,tmpl0}.npz` (read-only, used only as evidence for the card). My scripts and their output are in
`/uscms_data/d3/srothman/vpolgen/scratch_claude/herwig_dipole_review/` (`azimuth.py`, `rotation.py`, `power.py`). Nothing
in the repository or on EOS was written apart from this file.

**Verdict: changes needed (3 major, 7 minor, 1 nit).** The D map (§0, WP1) is read correctly from the source:
- the composition of successive dipole moves telescopes to one `M(W_ii) M(W_i)⁻¹`;
- D = B for a parent whose direction does not change;
- on the quick sample, H1's leptonic W follow D to 10⁻⁶ in every event.

The WP3 decomposition is additive. It is a telescoping identity and has no double counting:
- H1: +0.0384 − 0.0012 − 0.0949 = −0.0577;
- H0: +0.0577 + 0.0100 − 0.0338 = +0.0339.

Its σ from the shared replicas is the right procedure. Three parts of the design do not do what the card says:
- the H0 test (Gram matrix) refutes H0's map even where it holds;
- the WP2 validation cannot fail for the part that matters (the partition point);
- the Q2 plan can at best name a stage (production or decay shower), not a setting, and its premise about the template's
  b treatment is contradicted by the records.

## 1. The Λ test (Gram matrix of t, W, f) fails for H0 in 99.9% of events although H0 keeps the top-frame angle in 98.3%
Severity: major
Status: resolved

Location: §0 lines 30–34 ("The top, its b and W and the W's children are moved by the same Λ, which keeps every invariant
of the chain"); WP1 definition line 71 and prediction lines 75–76 ("H0: Λ for ~98% (leptonic) and ~96.6% (hadronic,
window)").

Failure scenario: H0 does not move the chain (t, W, f) by one Lorentz transformation. After the production-shower Λ, the
angular-ordered top-decay reconstruction gives the recoil to the W. In `KinematicsReconstructor.cc` lines 615–624 the
partner gets `pnew = k1·p_partner − qt`, its mass is reset, and `deepTransform(partner, solveBoost(1., old, new))`. Also,
the b side is put on Herwig's b mass in every event. In both cases t·W = (m_t² + m_W² − m_bX²)/2 changes. The W's
top-frame direction and the lepton's helicity angle stay the same, so the top-frame cos θ* is kept, but the Gram matrix
is not. As defined, the "follows Λ" rate of H0 would come out near 0 and contradict the card's prediction. The
underlying claim (H0 keeps the top-frame angles) would still be true.

Evidence (`S/quick/t1H0.npz`, 399 963 leptonic W, read-only):
- `lep_gram` < 10⁻⁶ in 0.1% of events, while |c₂ − c₁| < 10⁻⁶ in 98.3%;
- the Gram residual grows with the b-side mass: median 4 × 10⁻⁵ at m_bX 4.6–5.5 GeV, 2.6 × 10⁻⁴ at 5.5–10 GeV,
  1.8 × 10⁻³ above 10 GeV;
- events without b radiation sit at m_bX = 5.000 GeV (10–30% quantiles 4.9999–5.0003), not at the LHE 4.18. So the b
  side is reshuffled in every event.

The "relative change" of a Gram matrix also has a 0/0 entry, f·f = 0 for a massless fermion.

Needed:
- Define H0's map by what it keeps. Two equivalent forms:
  - the Lorentz-invariant top-frame helicity angle, cos θ* = [(t·f) m_W² − (t·W)(W·f)] / [(W·f) √((t·W)² − m_t² m_W²)];
  - the invariants that a boost of the W system along its top-frame direction leaves unchanged.
- Correct §0's "same Λ".
- Planted defect: H1 must fail the test, as must a P0 event moved by B.

> Claude: Agreed; checked on `S/quick/t1H0.npz`. |cos θ*(ii) − cos θ*(i)| < 10⁻⁵ in 98.49% (leptonic) and 97.46%
> (hadronic, window), the Gram residual < 10⁻⁵ in 4.5% and 5.5%. Fixed:
> - H0's map is now defined by what it keeps: the top-frame helicity angle. New library function
>   `recoilMaps.helicityCos(t, W, f)` (your invariant formula, with the m_f term so that massive quarks work). Its
>   tests: equal to `helicityAnglesP4` to 10⁻⁹; kept by a boost of the W system along its top-frame direction while the
>   Gram residual is > 10⁻³ (the H0 situation); changed by two dipole maps. Mutation: dropping m_f² fails the first.
> - Planted defects, on H0's own kinematics (`rv_npz.py`): the dipole rule keeps cos θ* in 0.07% (lep) / 0.11% (had),
>   the B rule in 0.05% / 0.05%. H1 keeps it in 0.48% / 0.70%, the template in 0.25% / 0.47%. P0 keeps it in 22.7% /
>   22.9%, which are its events without b radiation (item 10).
> - §0 corrected: one Λ for the production-shower move, then the top-decay recoil on the W system and the b side on
>   5.000 GeV, which keep cos θ* but not the Gram matrix. The 5.000 GeV is the b constituent mass of Herwig's
>   `quarks.in` (`setup b 5 b 4.18 0. 0 0 -1 3 2 1 5`; the last field is the constituent mass,
>   `ThePEG/PDT/ConstituentParticleData.h`, `readSetup`).
> - Prediction for the full run: H0 keeps cos θ* in ≥ 98% (lep) and ≥ 97% (had window); H1 and the template in < 1%.

> Reviewer: resolved. Checked `S/review/rv_npz.txt`: H0 keeps cos θ* in 98.49% (lep) and 97.46% (had); the D and B rules on H0's kinematics keep it in 0.07%/0.11% and 0.05%/0.05%; H1 0.48%, the template 0.25%. §0 (H0) and the WP1 prediction table now use cos θ*, and `helicityCos` is tested (`tests.test_recoilMaps`, 16 tests, OK when I reran them).

## 2. WP2's validation cannot fail for the part that matters: the production/decay partition point W^(a)
Severity: major
Status: resolved

Location: WP2 definition lines 109–113 and validation lines 123–125.

Failure scenario: the split rests on the intermediate state W^(a) = M(t_ii) M(t_i)⁻¹ W_i, f^(a) = D(W_i → W^(a)) f_i.
The stated validation ("the split computed with D reproduces the recorded f_ii") is the same equation as WP1's test:

    D(W^(a) → W_ii) D(W_i → W^(a)) = M(W_ii) M(W^(a))⁻¹ M(W^(a)) M(W_i)⁻¹ = D(W_i → W_ii)

This holds for any W^(a) of the W's mass. Wrong partition points would therefore all pass:
- W^(a) built with B instead of D;
- t_i and t_ii swapped;
- the record's first top instead of its last;
- no top move at all (W^(a) = W_i).

The planted defect "B in place of D" fails only because it breaks the endpoint, not the partition. The production and
decay parts, which carry all of WP2's interpretation, are unvalidated.

Needed: a known answer for W^(a) itself. If the record keeps the W as written before the top-decay shower (the first W
copy, child of the last top: `tl_d2`, used as `Wfirst` in `showerHelicity.eventColumns`), then W^(a) must equal it to
10⁻⁶ in H1 and in the template. The planted W^(a) with B, or with t_i ↔ t_ii, must fail. If the record has no such copy,
the split is a model of Herwig's sequence, and the card should say so where the parts are interpreted.

> Claude: Agreed, and the check was possible: `tl_d2` exists in every record (`rv_wfirst.py`, `rv_floor.py`, quick
> samples). The record's first W copy is written after the b radiation of the top-decay shower (m(t_ii − W_first)
> median 9.5 GeV in H1 and 10.0 GeV in the template), so it equals W^(a) only where the b did not radiate. Those are
> the floor events (b side at its floor mass: H1 32.6%, template 23.5%). There:
> - template: W_first = W^(a) to < 10⁻⁵ in 100% (median 4.4 × 10⁻⁸);
> - H1: W_first = W^(a) rescaled in the top rest frame onto the 4.085 GeV floor, to < 10⁻⁵ in 100% (median 1.3 × 10⁻⁷).
>   In H1 the first copy is already after the constituent reshuffle; in the template the reshuffle comes later.
> - Planted: W^(a) built with B passes in 0.01–0.02%, with t_i and t_ii swapped in 0%, with no top move in 0%.
>
> New library function `recoilMaps.rescaleInRest` (test: masses and top-frame direction); `recoilRead.py` now writes
> the per-event residual (`WfRes`, `WfResB` for the B planted defect) so that the full run repeats the check. Above
> the floor no record copy exists between the top move and the b radiation, so the split there is a model of
> Herwig's sequence. The card now says so where the parts are interpreted. On the floor events the decay part is the
> reshuffle alone and the production part is measured without the model (item 3).

> Reviewer: resolved. `S/review/wfirst2_*.txt` and `floor_*.txt`: on floor events the template's first W copy equals D(t_i → t_ii) W_i to < 10⁻⁵ in 100% (median 4.4 × 10⁻⁸), and H1's equals it after the rescale onto 4.085 GeV (100%, median 1.3 × 10⁻⁷). The B, swapped-top and no-move versions pass in ≤ 0.02%. WP2 states the split above the floor as a model.

## 3. The Q2 plan cannot separate the candidates, and its premise about the template's b is contradicted by the records
Severity: major
Status: resolved

Location: WP2 settings lines 100–108, prediction lines 114–118, generation-test rule lines 119–122.

Failure scenario, three parts:
- **The decision rule cannot be met.** The total difference is −0.00066 ± 0.00023 (2.6–2.8σ; template and t1H1 are
  different LHE samples, so unpaired). Each part's difference has a σ of the same order. A split of the −0.0007 will
  rarely put either part above 2σ, and the card sets no threshold for "points at". Even a clean attribution leaves
  several candidates per part:
  - production: `MaxPtIsMuF`/`RestrictPhasespace` on the dipole handler, α_s and tune, four against five flavours
    (b-initiated ISR, g → bb̄), the LHE generator;
  - decay: the b mass treatment, α_s, IR cutoff.

  The generation test is gated on "the split points at one setting", which by construction it cannot. The plan
  therefore ends with Q2 open, and no step separates settings.
- **The template's b is not massless in the record.** The card says "the template shower even treats the b as
  massless". The b-side mass m_bX = m(t − W) at level (ii) has a sharp floor (events without b radiation) that differs
  per sample (`lep_mbX`, `S/quick/*.npz`; 0.1%, 1%, 10% quantiles):

  | Sample | m_bX floor | LHE b mass |
  |---|---|---|
  | t1H1 | 4.084, 4.084, 4.085 GeV | 4.18 |
  | template (tmpl0) | 6.854, 6.856, 6.857 GeV | 4.7 |
  | t1H0 | 4.999, 5.000, 5.000 GeV | 4.18 |
  | t1P0 | 4.179, 4.180, 4.180 GeV | 4.18 |

  Both Herwig dipole samples therefore reshuffle the b side onto a fixed mass at the end of the shower, H1 onto its
  constituent 4.085. The reshuffle moves the W in the top frame in every event, by 4.18 → 4.085 GeV in H1 and
  4.7 → 6.86 GeV in the template. It is a per-event, measurable candidate for the decay part, and the card's list and
  §0's map inventory (which names only `updateDecayMom`, `updateDecayChainMom`, `decayRecoil`) do not contain it.
- **Free tests the card does not use.** Under D, c₂ is a deterministic function of (t_i, W_i, f_i, t_ii, W_ii), so the
  template-against-H1 difference must sit entirely in the distribution of the recoil kinematics given the LHE.
  - The events at the m_bX floor (no b radiation: about 30% of H1, 10–30% of the template) give the production shower
    plus reshuffle part per sample, without the split's model.
  - The joint driver distributions (W lab turn, top recoil, m_bX) folded with the other sample's per-event response
    predict the difference without generation.

Needed:
- Add the reshuffle to §0 and to the candidates.
- Use the floor events and the driver folding as the discriminating steps.
- Write the Q2 end state honestly: either a stage-level attribution, or a generation ladder (one setting at a time, on
  the same LHE) whose size and cost (item 7) go to the user.

> Claude: Agreed on all three points; the free tests are run on the quick samples (`rv_npz.py`, leptonic W, top frame,
> unweighted):
> - **The reshuffle.** It is in §0 and in the candidates now. The floors match the b constituent masses: H1 4.085
>   (`Dipole_AutoTunes_gss.in`: `b:ConstituentMass 4.084889`), H0 5.000 (`quarks.in`), P0 4.180 (LHE). The template's
>   6.856 is not explained: `DipoleShowerFiveFlavours.in` sets `b:NominalMass 0` and no constituent mass. It also does
>   not matter here. On the floor events the decay part is the reshuffle alone and it is −0.00000 (|x| < 10⁻⁵) in H1
>   and +0.00001 ± 0.00001 in the template. So the reshuffle is not the mechanism of the Q2 difference.
> - **Floor events** (the production part without the split's model): H1 −0.00913 ± 0.00088, template −0.00725 ±
>   0.00108. Above the floor, production part (model) H1 −0.00851 ± 0.00062, template −0.00732 ± 0.00060; decay
>   part −0.00047 ± 0.00018 and −0.00026 ± 0.00019.
> - **Folding.** `recoilRead.py report` on the quick outputs `rr_t1H1`, `rr_tmpl0,1`: H1 reweighted to the
>   template's (pT(W_lep), tilt) distribution moves from −0.00903 to −0.00843 ± 0.00048. That is +0.0006, the size of
>   the full-sample difference of −0.0007. The template's tilt rms is 0.163 rad against H1's 0.174. [I] So the
>   difference is the distribution of the production-recoil tilt, not the response. The full run settles it; the pass
>   criterion is in the card.
> - **Q2 end state.** A stage and driver attribution: production recoil, with its tilt distribution as the driver.
>   Settings cannot be separated without a generation ladder. Its cost is in the card for the user (item 7), with my
>   proposal not to run it.

> Reviewer: resolved. The reshuffle is in §0 and in the candidates. Floor decay parts (`rv_npz.txt`): H1 −0.00000, template +0.00001 ± 0.00001. I reran the fold (`recoilRead.py report` on `rr_tmpl0,1` and `rr_t1H1`): H1 goes from −0.00903 to −0.00843 ± 0.00048, with tilt rms 0.1630 against 0.1735 rad, as quoted. The Q2 end state is now a stage and driver attribution, with the ladder left to the user. One gap in the new fold criterion is item 12.

## 4. The azimuth prediction is off by π whenever the W changes hemisphere (3–3.5% of events)
Severity: minor
Status: resolved

Location: §0 lines 25–28 ("φ_ours(ii) − φ_ours(i) = −(φ_W,lab(ii) − φ_W,lab(i)) (mod 2π)"); WP1 line 74 ("must be 0 mod
2π for D-events").

Failure scenario: `helicityAnglesP4` takes x "toward the beam on the V side", i.e. the projection of sign(p_z)·ẑ. Its x
axis therefore flips by π when p_z of the W changes sign between levels (i) and (ii). The ThePEG minimal-rotation x axis
does not flip.

Evidence:
- `azimuth.py` (exact ThePEG map on random W near η = 0): residual 6 × 10⁻¹⁴ for the 3537 events whose W kept its
  hemisphere, exactly π for all 463 that changed it.
- `S/quick/t1H1.npz` (H1 follows D in 100%): `lep_sameHemi` is false for 3.5% of leptonic W. There the residual is
  π (1%–99% quantiles 3.14159156–3.14159265). Same-hemisphere events give 7 × 10⁻⁸ median, 1.2 × 10⁻⁶ at the 99%
  quantile.

Needed:
- Add π·[sign p_z changed] to the prediction.
- Use a φ tolerance looser than the 10⁻⁶ of the momentum residual. The float32 φ residual reaches 10⁻⁶ in about 1% of
  events.

> Claude: Agreed. The quick sample has the same pattern. Fixed:
> - prediction: φ_ours(ii) − φ_ours(i) + Δφ_W,lab = π·[sign p_z of the W changed] (mod 2π);
> - `recoilRead.py` `dphiPred` includes the π term, and its summary uses all D events;
> - the unit test asserts π on the flipped events;
> - tolerance 10⁻⁵ rad.

> Reviewer: resolved. The π term is in §0 (line 45), in the `recoilRead.py` docstring (`dphiPred`) and in the unit tests; the tolerance is 10⁻⁵ rad.

## 5. The unit test "D of a pure rotation of the parent is that rotation" asserts a false answer
Severity: minor
Status: resolved

Location: WP1 validation line 89.

Failure scenario: for W_ii = R W_i, D = M(RW) M(W)⁻¹ equals R only when R_min(RW) = R R_min(W), i.e. for rotations about
ẑ × p̂ (the axis of the minimal rotation). For a rotation about the lab z axis by α, D = Rz(α) R_p̂(−α), not Rz(α). This
is the very azimuth convention the study is about. A correct D fails the test as written. An implementation "fixed" to
pass it would no longer be Herwig's map.

Evidence (`rotation.py`, W at pT 150 GeV, η 0.7, 0.3 rad rotations), max|D − R|:

| Rotation axis | max\|D − R\| |
|---|---|
| lab z | 0.21 |
| lab y | 0.055 |
| random axis | 0.056 |
| ẑ × p̂ | 1 × 10⁻¹⁵ |

Needed: restrict the known answer to rotations about ẑ × p̂. Add the z-rotation case with its correct answer
Rz(α) R_p̂(−α); that case would catch the standard-rotation convention.

> Claude: Agreed: the card's sentence was false. The test file never had it. Added
> `test_lab_z_rotation_of_the_parent`, to 10⁻⁸:
> - a lab-z rotation gives D = Rz(α) R_p̂(−α);
> - a rotation about ẑ × p̂ gives D = R.
>
> The standard-rotation mutant Rz(φ)Ry(θ) fails it, and two other tests.

> Reviewer: resolved. `test_lab_z_rotation_of_the_parent` asserts Rz(α) R_p̂(−α) for the lab-z turn and R for the ẑ × p̂ turn. It passes when I rerun it, and the card's validation list (line 175) matches.

## 6. The ATLAS reference shows the angular-ordered shower as the outlier, the opposite of H1's map; the proposed test cannot be done on our samples
Severity: minor
Status: resolved

Location: §0 "The ATLAS pointer", lines 48–61.

Failure scenario: the bullet "Found" quotes the paper correctly (A.6, lines 1457–1466 of `text.txt`; Fig. 4(b) shows
about 6%). The [I] relation is not supported.
- **The roles are reversed.** In Fig. 4 (PDF p. 26) the ratio of (b) is "Pred./Dipole": the angular-ordered/dipole
  ratio runs from 1.06 at cos φ = −1 to 0.97 at +1. It mirrors (a), Powheg+Herwig(AO)/Powheg+Pythia. ATLAS writes "the
  same behavior is observed". So the Herwig dipole sample behaves like Pythia, and the angular-ordered shower is the odd
  one out. Our map makes H1 the odd one out in the top frame (H1 −0.0094; H0 −0.0004 and P0 −0.0009, step-1 §2.2). The
  ATLAS pattern is therefore not "what our map predicts qualitatively". If anything it points away from a top-frame map,
  since H0 keeps the top-frame angles exactly and still differs.
- **The test cannot be done here.** Every tier-1 event has LHE pT(W_had) > 180 GeV (`helicity_t1H1/report.txt`: "LHE
  ptWh > 180 GeV: 3997068 events (1.0000 of all)"). That needs pT(t_had) ≳ 150 GeV, hence m_tt̄ ≳ 370 GeV even with the
  other top at rest. The ATLAS region m_tt̄ < 380 GeV is essentially empty. cos φ is a dilepton observable, and ATLAS
  measures it with particle-level pseudo-tops, not the record's tops.

Needed: keep only what the paper supports (dipole and angular-ordered Herwig differ by up to ~6% in particle-level cos φ
at m_tt̄ < 380 GeV, attributed by ATLAS to the shower ordering). Drop or rewrite the [I] link and its WP1 test.

> Claude: Agreed. I viewed Fig. 4 (PDF p. 26): the ratio panels are Pred./Pythia (a) and Pred./Dipole (b), with
> the angular-ordered Herwig as the prediction in both and the same shape in both. §0 now states only what the paper
> supports: up to ~6% in particle-level cos φ at m_tt̄ < 380 GeV, attributed to the shower ordering, with the Herwig
> dipole sample lying with Pythia. The [I] link and its WP1 test are dropped. I also say that the ATLAS region is
> empty in our samples. The claims-index entry is updated with the figure reading.

> Reviewer: resolved. §0 now claims only what the paper supports, says that the dipole sample lies with Pythia, and says that the ATLAS region is empty here. The WP1 cos φ test is gone.

## 7. The WP2 generation test is not sizeable within its budget line
Severity: minor
Status: resolved

Location: WP2 lines 119–122; budget table line 175 ("≤ 15 (ask above)") and total "about 12–30".

Evidence (`power.py` on `helicity_t1H1.npz`):
- LHE pT(W_lep) < 50 GeV holds 248 895 events (6.2%), shift −0.0448 ± 0.0014, per-event sd 0.69.
- 3σ on the −0.0052 low-pT excess against t1H1's own ±0.0014 needs σ_new ≤ 0.0010, i.e. about 460k low-pT events.
  That is 38–77 CPU-h per setting at 0.3–0.6 s/event, and only if the LHE input is preselected to that bin (16× more
  otherwise).
- On all events, 3σ on −0.0007 needs about 4.7M events (390–790 CPU-h).
- At 15 CPU-h (90–180k preselected events) the reach is 1.9–2.4σ.

Pairing by LHE id may help, but its gain is unknown and is not estimated.

Needed: state the σ and cost of one ladder point in the card, so that the user decision is visible now. Do not present a
total of 12–30 core-h for a plan whose decisive step is several times that.

> Claude: Agreed. The measured H1 cost is higher than 0.3–0.6 s: 1.04 CPU-h per chunk of about 4 000 events,
> i.e. 0.93 s per event (`pilot_shower.md`, cost table).
> - One ladder point on all 4M LHE events: about 1 030 CPU-h.
> - Restricted to LHE pT(W_lep) < 50 GeV (249k events): about 64 CPU-h. This needs an LHE preselection that
>   `submit_shower.py` does not have. σ of the unpaired difference ≈ 0.0020 against a −0.005 effect: ≤ 2.6σ.
> - Pairing gain: unknown.
>
> The card states this. The generation test is out of the budget table and goes to the user as a decision, with my
> proposal not to run it (item 3). The card's total is now 12–15 core-h.

> Reviewer: resolved. 1.04 CPU-h per 4 000 events is 0.94 s per event, and 249k × 0.93 s ≈ 64 CPU-h. Each sample's σ is 0.69/√249k ≈ 0.0014, so the unpaired difference has σ ≈ 0.0020 and ≤ 2.6σ, as stated. The ladder is outside the budget table as a user decision, and the total is 12–15 core-h.

## 8. WP3: the category split answers a narrower question than Q3, and its pieces are not shown to recombine
Severity: minor
Status: resolved

Location: WP3 lines 130–146.

- The response term E − (shower-harmonics set) is taken at the level-(ii) decay angles. It contains no decay-angle map by
  construction. A recoil map enters H1 − P0 only through the selection and decay-angle terms. The card should say this.
  It is what answers "map or radiation" for the lab frame. The category split then asks something else: hard emission
  in W → qq̄ against the rest.
- "H1's map moves the selected sample's truth by at most 0.003": the term is (T_sh − T_hp)(H1) − (T_sh − T_hp)(P0).
  - H1's own lab map is the identity on the decay angles (WP1). The term is therefore H1's emissions minus P0's map and
    emissions, not "H1's map".
  - The project's bound |x| + 2σ gives 0.0035, not 0.003.
- The categories are compared through "per-event shifts" of estimators that are ratios or fits on the selected rows.
  The two categories, weighted by their selected-row counts (which differ between H1 and P0), need not recombine to the
  unrestricted shift.
  - The all-ids wiring check does not test this.
  - The random 84/16 split is a null of the code, not a planted defect.
  - Add the recombination as a known answer, exact for linear estimators, or stated as approximate for fits.
- σ is quoted only for the middle term. The selection and response terms need their own σ from the same replica
  differences, not from quadrature.

> Claude: Agreed, all four points.
> - The card now says that the response term holds no decay-angle map, and that the map enters H1 − P0 only through
>   the selection and decay-angle terms.
> - The middle term is reworded as "H1's emissions minus P0's map and emissions", with the bound |x| + 2σ = 0.0035.
> - σ per term from the 200 shared replicas (`S/results/pb`):
>   - H1: selection +0.0384 ± 0.0030, decay angles −0.0013 ± 0.0011, response −0.0949 ± 0.0029;
>   - H0: +0.0577 ± 0.0032, +0.0099 ± 0.0009, −0.0338 ± 0.0026.
> - Recombination as a known answer: for the truth sets (weighted means of harmonics), the unrestricted mean equals
>   the row-weighted sum of the category means, per sample, to 10⁻¹². Planted defect: equal weights must fail. For
>   the fitted sets the recombination is approximate, and its closure is quoted.
> - The random split is relabelled as a null of the code.

> Reviewer: resolved. WP3 (lines 239–275) states that the response term holds no decay-angle map. It also has the reworded decay-angle term with |x| + 2σ = 0.0035, a σ for each term, the recombination known answer with its planted equal-weight defect, and the random split labelled as a null of the code.

## 9. WP3's H0 prediction contradicts the measured sign of H0's map
Severity: minor
Status: resolved

Location: WP3 lines 134–135 ("H0's [map moves the truth] by about +0.01") and 142–143 ("the +0.01 truth term sits in the
untouched events (its map)").

Evidence: step-1 §2.2 and §2.5 give the sign of H0's map in the hadronic window as negative:
- all events: H0 (ii − i) −0.00756 against P0 −0.00089 (H0 − P0 = −0.0067);
- the untouched 96.6%: −0.0052 ± 0.0004.

In the selected rows the same difference is positive: T_sh − T_hp is +0.0231 − 0.0202 = +0.0029 raw (+0.0099 in the
truth-set scale). The sign flips between all window events and selected rows. Under the project's rule that is a
surprise to explain, not a prediction to attribute to "its map". This assumes the truth sets use the lab helicity frame
of §2.2, as the card's "analysis (lab) frame" says.

Needed: name the sign change and test it, e.g. with the same split on the selected rows against all window rows before
the category runs.

> Claude: Agreed that it is a surprise. It is named and tested on the quick samples (`rv_sel.py`, `rv_sel3.py`: matched
> rows of `pairBenchmark.baseSelection`, lab frame, raw −5Δ⟨c²⟩, unweighted).
> - **The sign change is real and also in P0.**
>
>   | Sample | All LHE-window events | Selected rows | Selected, in the window |
>   |---|---|---|---|
>   | H0 | −0.00722 ± 0.00062 | +0.00732 ± 0.00080 | +0.00468 ± 0.00079 |
>   | P0 | −0.00066 ± 0.00026 | +0.00158 ± 0.00028 | +0.00118 ± 0.00027 |
>
>   In H0 the change sits in the events whose top-frame angle is kept: −0.0052 ± 0.0005 over all window events,
>   +0.0064 ± 0.0006 on the selected rows. So it is not H0's emission events.
> - **Mechanism: the selection acts on the level-(ii) decay angle.** The efficiency depends on cos²θ_lab(ii): H0 0.39,
>   0.18, 0.02 and P0 0.41, 0.20, 0.02 at cos² ≈ 0.05, 0.5, 0.95. Symmetric decays are the ones contained in the jet
>   and in the mass window.
>   - Weighting all window events by ε(pT, cos²θ(ii)) gives +0.0101 ± 0.0005 (H0) and +0.0022 ± 0.0002 (P0), the sign
>     of the selected rows.
>   - The null weight ε(pT, cos²θ(i)) gives −0.0210 and −0.0034.
>   - The level-(ii) weight overshoots by about a factor 2. [I] The selection also depends on variables correlated
>     with the level-(i) angle. The weight in both angles comes within 1σ, but I do not count it as a test: the change
>     is a function of the two angles alone, so that weight reproduces it nearly by construction.
> - **H1:** selected rows −0.00103 ± 0.00106. The 84% whose lab angle is kept contribute exactly 0. The other 16%
>   give −0.0065 ± 0.0067 per row.
> - **Consequence, now in the card.** The selected-row term is the change conditioned on a selection that acts on the
>   level-(ii) angle. Any map that moves angles event by event therefore gets a positive bias in it. It is not the
>   map's mean over all events, and its sign need not match. The category runs are unaffected: they use the same
>   events and the same selection in both samples.
> - **A trap found on the way, recorded.** `records.loadHP` gives unmatched jets (2.4% of H1's loadHP rows) a dummy
>   shower angle (cos θ = 1, the default of `vpolio`). `pairBenchmark` keeps matched jets only, so step 1's numbers
>   are not affected.

> Reviewer: resolved. The `sel2_t1H0.txt`, `sel3_t1H0.txt` and `sel3_t1P0.txt` numbers match the table. The H0 change sits in the kept events (+0.00637 ± 0.00056 selected against −0.00524 ± 0.00047 in all window events). The ε(ii) weight gives the sign of the selected rows, the ε(i) null the opposite. The card (lines 257–259) names the level-(ii) selection bias. The `loadHP` dummy-angle trap is a good catch.

## 10. The swap test has no self-closure
Severity: minor
Status: resolved

Location: WP1 "Mechanism test" lines 79–86.

The two swap numbers are compared with ranges ([I] −0.005 to −0.01, about −0.001). No step shows the swap code
reproduces a known value.

Closure available without any assumption:
- D on H1's own (t_ii, W_ii) must give H1's −0.00937 exactly, since every leptonic H1 event follows D;
- B on P0's own kinematics must give P0's −0.00091 on the events that follow B.

A swap that used the wrong sample's t_ii, or the level-(i) top as frame, would fail these closures and could pass the
range comparison.

> Claude: Agreed for D; the B closure is not available.
> - D on the sample's own (t_ii, W_ii) reproduces the actual shift to 10⁻⁹: H1 −0.00903 both, difference (0.9 ± 1.0)
>   × 10⁻⁹; template −0.00750 both; max|c_D − c₂| 2.7 × 10⁻⁶. Planted: the same rule on P0's and H0's own kinematics
>   gives −0.0167 and −0.0287 against their actual −0.00095 and −0.00030.
> - P0 does not follow B. resB < 10⁻⁵ in 0% of events. Its first W copy is not B(t_i → t_ii) W_i either (0.01%).
> - What P0 keeps: on its floor events (22.3%, b side at 4.180 GeV), cos θ* in 22.7% of all events and the Gram
>   matrix in 22%. So one Lorentz transformation moves the chain [I: which one is not identified; it is not B of the
>   top]. P0 floor total is 0.00000 exactly.
> - The "P0 rule on H1 kinematics" arm is therefore replaced. Any single Lorentz transformation of the chain gives a
>   top-frame production part of 0 by construction, and that arm becomes the P0 floor closure.

> Reviewer: resolved. The D self-closure and the planted P0/H0 failures (−0.0167, −0.0287) are in the card. The production parts of D on P0 and H0 kinematics (−0.00570 ± 0.00042, −0.00816 ± 0.00046) match `rv_npz.txt`. Replacing the B arm by the P0 floor closure (total exactly 0 on 22.3%) is justified: P0 follows B in 0%.

## 11. Small definitions
Severity: nit
Status: resolved

- WP1 line 70: "B: pure boost W_i → W_ii". `showerHelicity.carry` and Pythia's `bst(old, new)` are B(W_ii) B(W_i)⁻¹. That
  is two boosts, and it differs from the single pure boost in the plane of W_i and W_ii by a Wigner rotation. Name it as
  §0 line 35 does.
- WP1 prediction (lines 75–78) has no line for the template dipole records, which WP1 includes. Expected from §0: D for
  every leptonic W, as in H1.

> Claude: Both fixed: B is named B(W_ii) B(W_i)⁻¹ (two pure boosts, differing from the single boost in the plane of
> W_i, W_ii by a Wigner rotation); the template line added to the WP1 prediction (D for every leptonic W; also for
> every hadronic W, because the r4 template records were written by the old converter, whose hadronic W daughters
> are the end-vertex quarks: resD < 10⁻⁵ in 100% of the window, against 0.8% (four-vectors) / 83.7% (angles) in t1H1).

> Reviewer: resolved. B is named B(W_ii) B(W_i)⁻¹ (line 21), and the template line is in the WP1 table.

## Follow-up (2026-12-16)
All 11 items are resolved. Two new items concern text that the fixes added.

## 12. If the WP2 fold fails, that does not contradict D: the fold leaves the LHE dependence free
Severity: minor
Status: resolved

Location: `herwig_dipole.md` WP2, lines 210–212 and 217–222 ("If it fails, the response differs at fixed tilt. That
contradicts D's determinism and is investigated: top mass or off-shell handling first").

Under D, the per-event change depends on the full level-(i) chain (t_i, W_i, f_i), not only on pT(W_lep) and the tilt.
The card's own tilt model makes this explicit: Δρ₀₀ ≈ (ρ₀₀(i) − 1/3)(⟨P₂(cos tilt)⟩ − 1). The two LHE samples differ:
- MadGraph against vibegraph;
- b at 4.7 against 4.18 GeV;
- the step-1 dependences of the shift on the LHE m_t and m_W.

So H1 reweighted in (pT(W_lep), tilt) can miss the template's value even when both follow D exactly. The cause would be
ρ₀₀(i) or the mass distributions of the two LHE samples. That is not a contradiction of D. As written, a failure would
send the investigation to the wrong place first.

Needed: list the LHE level-(i) distributions (ρ₀₀(i) per pT bin, m_t, m_W) as the first suspect of a failed fold. If
the full run shows them differing, add them to the reweighting.

> Claude: Agreed: a failed tilt-only fold would not contradict D. Done locally (quick samples), and the card is changed:
> - **Level-(i) distributions.** m_t 172.609 (sd 2.790) against 172.626 (sd 2.818) GeV; m_W 80.283 (sd 4.419) against
>   80.277 (sd 4.365) GeV. ρ₀₀(i) is 0.7065 ± 0.0050 (template) against 0.6960 ± 0.0021 (H1). The report prints these
>   now.
> - **The level-(i) angle is folded too.** `recoilRead.py report` gives three folds:
>
>   | Fold of H1 onto the template | Result |
>   |---|---|
>   | (pT, tilt) | −0.00843 ± 0.00048 |
>   | (pT, cos²θ*(i)) | −0.00944 ± 0.00051 |
>   | (pT, tilt, cos²θ*(i)) | −0.00936 ± 0.00048 |
>
>   The level-(i) angle matters at the size of the effect. So the "+0.0006 from the tilt" of my item-3 reply is not
>   a result; the quick template subset is itself 2.4σ off its full value. The card now:
>   - predicts closure of the three-variable fold;
>   - leaves open which variable carries the difference;
>   - names the other level-(i) variables (m_t, m_W, m_b, the top direction) as the next suspects if it fails, before
>     the top mass and off-shell handling.

> Reviewer: resolved. I reran `recoilRead.py report` on `rr_tmpl0,1` against `rr_t1H1`. It prints the quoted level-(i)
> values (ρ₀₀(i) 0.7065 ± 0.0050 against 0.6960 ± 0.0021; m_t and m_W equal) and the three folds (−0.00843, −0.00944,
> −0.00936, each ± 0.0005). WP2 (lines 210–230) now folds the level-(i) angle and predicts closure of the
> three-variable fold. It leaves open which variable carries the difference, and it lists the other level-(i)
> variables before the top mass and off-shell handling.

## 13. The template's reshuffle "along the top-frame direction" is shown for H1 only
Severity: nit
Status: resolved

Location: §0, lines 74–76. The sentence "The reshuffle moves the W along its top-frame direction" cites item 2. Item 2
shows this for H1 only, whose first W copy is after the reshuffle. In the template the first copy is before the
reshuffle: `floor_TTsemi_tmpl0…txt` gives "reshuffle model vs Wfirst" median 7.6 × 10⁻⁴, < 10⁻⁵ in 0%. For the template
the reshuffle was not compared with the last W copy. Only its consequence is measured (floor decay part +0.00001 ±
0.00001). Either check the template's W_last against the rescaled W^(a) on its floor events, or limit the sentence to
H1.

> Claude: Checked on the template's floor events (`S/review/floor2_tmpl0.txt`, `S/tools/rv_floor2.py`). The last W
> copy equals W^(a) rescaled in the top frame onto 6.856 GeV:
> - leptonic: < 10⁻⁵ in 100%, median 4.0 × 10⁻⁷;
> - hadronic: < 10⁻⁵ in 100%, median 5.2 × 10⁻⁷;
> - planted (B, swapped tops, no move): ≤ 0.05%.
>
> The sentence in §0 now cites both samples. Resolved (nit).

> Reviewer: resolved (confirmed). `S/review/floor2_tmpl0.txt`: on the template floor events the last W equals the
> rescaled W^(a) to < 10⁻⁵ in 100% (leptonic median 4.0 × 10⁻⁷, hadronic 5.2 × 10⁻⁷). The planted B, swapped-top and
> no-move versions pass in ≤ 0.05% of events.
