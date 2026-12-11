# W helicity fractions in top decay: higher-order corrections, and how much of them our showers carry

Answer to the follow-up of the user's review of the shower production plan
(`planning/Vpol_shower_production_plan-human.md`, *Follow ups*): "Are there actual NLO corrections to the decays that
are worth worrying about?" (sub-agent "helicity-after-shower", 2026-12-11). Marks: **[L]** literature, opened at the
quoted location and entered in the claims index; **[M]** measured here; **[I]** inference, with the test that would
settle it. ρ₀₀ = F₀ = F_L, the longitudinal fraction; errors are statistical.

## Verdict

1. **Yes: the corrections are real, and they are the size of our target.** [L] In QCD, NLO lowers ρ₀₀ by 0.0075
   (−1.1% relative). NNLO lowers it by another 0.0023, so 0.6978 → 0.6880 at m_t = 172.8 GeV. F₊ rises from 0 to
   0.0013 and F₋ takes the rest (Czarnecki, Körner, Piclum 2010).
   - The leading electroweak corrections lower ρ₀₀ by about 0.0016 more [I, my arithmetic on the rates of Do et al.
     2002]. The W-width correction of the same paper is already in our samples, which have a Breit–Wigner W.
   - Best prediction: F_L = 0.687(5), F₊ = 0.0017(1), F₋ = 0.311(5).
   - None of our hard processes has any of this: MadSpin, the MadEvent decay chains, vibegraph and Powheg hvq all
     decay at tree level.
2. **The parton shower does not supply it.** [M] Pythia 8 (CP5) moves the leptonic W's ρ₀₀ by −0.00095 ± 0.00005
   (decay-chain events with the hadronic-W pT requirement), −0.00071 ± 0.00005 (decay-chain, inclusive) and
   −0.00082 ± 0.00016 (MadSpin). Each is paired against the same events before the shower.
   - This is 7–13% of the QCD shift. F₊ rises by +0.0005; the literature has +0.0013.
   - The ME-corrected hard emission is not what moves it. Events without hard radiation in the decay keep cos θ*
     unchanged (99.7% of them to 10⁻⁴). The shift comes from the 6% of events in which a later emission turns the W direction in
     the top frame, while the W decay products are carried along by a boost taken in the laboratory. That is a
     kinematic map, not a matrix element.
   - Its size follows the map: MEC off, recoil to the b and Vincia change it by ≤ 0.0002, global recoil makes it
     −0.0041 [M]. [I] It is a by-product of the shower kinematics that happens to have the sign of the NLO
     correction.
3. **Herwig 7.3.0.** Neither Herwig shower supplies the correction either [M].
   - The angular-ordered shower, read correctly, gives −0.00032 ± 0.00015 (157 551 events). As in Pythia,
     events without hard decay radiation are unchanged.
   - The dipole shower gives −0.0087 ± 0.0002 (3.4M events).
     - The shift is nearly the same at every hardness of the decay radiation up to 40 GeV, and the W direction in the
       top frame never turns.
     - It is already present at the W's first copy.
     - The record's top differs from its b + W by 0.55 GeV (median).
     - [I] It is mostly a reshuffling of the decay kinematics, not radiation.
4. **The angular-ordered Herwig records we have are wrong at shower level** (§5, §6).
   - `vpolhepmc` takes the decay products of each W and top from the vertex where Herwig keeps their hard-process
     momenta. The lepton differs from Herwig's moved lepton in 84% of events (median 1.1 GeV).
     The r4 records give ρ₀₀ (ii) − (i) = −0.021 instead of −0.00032 ± 0.00015.
   - Affected: `_r4_Herwig`, `_r4_herwigGeneral`, `_r4_herwigMaximum` (tmpl0–9) and the older `TTsemi_Herwig`. The
     W decay products, the top's b and W, and the angles stored from them differ in 70–99% of events.
   - Through the generator-level selection (lepton, b quarks, ΔR(jet, b)) and the AK4 lepton removal, every
     angular-ordered Herwig shift of the note is suspect. Shower-level Herwig angles in the recoil appendix are wrong.
   - The dipole records are read correctly: Herwig writes their hard copies differently.
   - The converter is fixed and rebuilt in the worktree (`gen/vpolhepmc.cc`, `build.sh`). Regenerating the three
     angular-ordered 4M samples costs about 1 000–2 000 CPU-hours of Herwig. That is the user's decision.
5. **What it means for us** [I]. Our simulated truth is LO plus a shower artefact: at most 0.001 in ρ₀₀ with Pythia
   and the angular-ordered Herwig, 0.009 with the Herwig dipole shower. That truth is 0.010–0.011 above the best prediction.
   - For a comparison with theory or data, this is a known correction, not a modelling uncertainty.
   - The decay-angle distribution is fixed by the three fractions, so a per-event weight in cos θ* would move the
     truth to NNLO.
   - Whether to apply it, and how to treat the shower artefact, is the user's decision.

## Contents

1. Literature: the higher-order shift and its definition
2. Measurement: definition, samples, checks
3. Results
4. Comparison with the prediction
5. The Herwig converter bug
6. Scope of the bug: affected records and results
7. Not verified
8. How to reproduce

## 1. Literature: the higher-order shift and its definition

Sources (opened at the locations; claims-index topic `top-decay-wtb`, entries `w-helicity-*`): Czarnecki, Körner,
Piclum, arXiv:1005.2625 (`Czarnecki:2010gb`, the NNLO paper the AN cites); Fischer, Groote, Körner, Mauser,
hep-ph/0011075 (`Fischer:2000kx`, NLO); Do, Groote, Körner, Mauser, hep-ph/0209185 (`Do:2002ky`, electroweak and
W finite width); Fischer, Groote, Körner, Lampe, Mauser, hep-ph/9811482 (`Fischer:1998gsa`, NLO rate functions).

**Values [L].** `Czarnecki:2010gb` Eq. (15), m_b = 0, m_W = 80.401 GeV, m_t = 172.8 GeV, α_s(m_t) = 0.1073; each
fraction is the ratio of the rates summed to that order:

| | LO | NLO increment | NNLO increment | QCD total |
|---|---|---|---|---|
| F_L = ρ₀₀ | 0.6978 | −0.0075 | −0.0023 | 0.6880 |
| F₊ | 0 | +0.00103 | +0.00023 | 0.00126 |
| F₋ | 0.3022 | +0.0065 | +0.0021 | 0.3108 |

The prediction they quote, with the lower orders, the leading electroweak corrections and the m_b effect on F₊ (abstract,
Eq. (2)): F_L = 0.687(5), F₊ = 0.0017(1), F₋ = 0.311(5); the error is dominated by m_t (then 172.8 ± 1.3 GeV).
So the NLO step alone is −1.08% relative on ρ₀₀ (−0.0075) and NNLO adds about a third of it (−0.0023). The NLO paper
(`Fischer:2000kx`, Sec. V; m_t = 175 GeV, m_W = 80.419 GeV, α_s = 0.107) gives the same: Γ_L/Γ −1.06%, Γ₋/Γ +2.17%,
Γ₊/Γ = 0.10%. The review arXiv:1005.5382 quoted in the plan calls 0.687 "NNLO in QCD"; in the original it also holds
the electroweak and m_b pieces (the QCD-only value is 0.6880).

Our LO reference agrees with these LO values [M]: `ttspin.wHelicityFractions` gives F₀ = 0.69785 at (172.8, 80.401,
m_b = 0), 0.70306 at (175, 80.419, 0) and F₀ = 0.70242, F₊ = 0.00036 with m_b = 4.8 GeV, the tree-level numbers of
1005.5382 (0.7025, 0.000359). At our masses (172.5, 80.399): 0.69712 (m_b = 0), 0.69648 (m_b = 4.7 GeV).

**Electroweak, W width, m_b [L].** `Do:2002ky` Eqs. (15)–(16) (m_t = 175 GeV, Γ_W = 2.12 GeV, G_F scheme), relative
to the Born rates: Γ_L +1.32% (EW), −1.38% (finite W width), −0.36% (m_b); Γ₋ +2.06%, −1.97%, −0.17%; total width
+1.54% (EW), −1.55% (W width). "the electroweak corrections tend to cancel the finite width corrections". On the
normalized ρ₀₀ this is about −0.0016 (EW) and +0.0012 (W width) [I: my arithmetic, 0.703 × (δ_L − δ_Γ)/(1 + δ_Γ)].
Our samples have the W width (Breit–Wigner W and top), and the per-event LO reference uses each event's masses, so
the finite-width piece is in our LO already; the EW piece is not in any of our generators. The b mass at LO lowers
F_L by about 0.1% relative and puts 0.04% into F₊ (`Fischer:2000kx` Sec. III); ours has it. Not covered by any
source: the finite top width, and QED/QCD cross-talk between production and decay ("deserve further studies",
`Do:2002ky`).

**Definition beyond LO [L].** Inclusive over the radiation: at NNLO the rates are the imaginary part of the top
self-energy (all cuts), at NLO the one-loop vertex plus the complete t → bWg tree-level rate, no cut on the gluon. The
W helicity is projected on the W momentum q in the top rest frame (`Czarnecki:2010gb` Eqs. (4)–(6), footnote 3), and
in the angular distribution θ is "the polar angle between the W⁺ momentum direction and the antilepton" in the W rest
frame (`Fischer:2000kx` Sec. II, cascade frame). This is our level (ii) definition below (W direction in the top rest
frame, charged lepton in the W rest frame), applied to the event with its radiation.

**Real or virtual? [L], [I].** No source splits the shift of F_L into real and virtual parts, and such a split is not
infrared safe (each part alone diverges; the logarithms cancel in the sum, `Fischer:2000kx` Sec. IV) [I]. What the
sources do say: (a) the soft-gluon (IR-singular) part of the real emission factorizes into the Born tensor times a
universal factor, the same for all helicities ("the tensor structure carrying the spin information ... factored out",
`Fischer:2000kx` Sec. IV), so soft gluons leave the fractions unchanged, "only hard gluon emission can influence the
helicity fractions" (`Czarnecki:2010gb` p. 1); (b) the whole O(α_s) F₊ comes from real emission, the one-loop vertex
does not contribute to it (`Fischer:2000kx` Sec. IV); (c) the corrections to the unnormalized rates (6–10%) are much
larger than to the fractions (1–2%), and their common sign is read by the authors as "an indication" that they come
mainly from real emission near the IR and collinear singularities (`Fischer:1998gsa` p. 7), a statement about the
rates, not the fractions.

## 2. Measurement: definition, samples, checks

**Observable.** The charged lepton of the leptonic W in tt̄ → l+jets. cos θ* is the angle of the lepton in the W rest
frame to the W direction in the top rest frame: the cascade angle of §1.

The distribution has three terms: 3/8 (1−c)² F₋ + 3/4 (1−c²) F₀ + 3/8 (1+c)² F₊. The signs are for the W⁺; the W⁻
takes the lepton as the fermion. The per-event estimators are exact for it:
- F₀ = 2 − 5⟨c²⟩;
- F₊ − F₋ = 2⟨c⟩ (W⁺);
- F₊ = (1 − F₀ + 2⟨c⟩)/2.

They agree with the dual functions of `singleW.py` to 10⁻¹² [M]. The LO reference is `ttspin.wHelicityFractions` at
each event's top, W and b masses, averaged over the events.

- **Level (i)**, before the shower: the top, W and lepton of the LHE event.
- **Level (ii)**, after the shower: the last top copy, the last W copy, and the lepton as the W's decay product.
  - The lepton is the first copy, so it is taken **before QED FSR**.
  - The shower has moved its momentum with the W: lepton + neutrino = W to 10⁻⁹ GeV.
  - cos θ* is Lorentz invariant, so the recoil of the whole tt̄ system against initial-state radiation does not
    change it.

Events are paired by the W masses (`lheTruth.match`), and the paired difference (ii) − (i) cancels the statistical
error of either level. Two errors are computed: the per-event spread, and the scatter of the inputs (10 files, or 10
interleaved groups of one file). Both are in the reports, and they agree.

**Samples.** Records of the round-4 production (`vpolrecords`, EOS), each with its LHE:
- `TTsemi_tmpl0..9_r4`: MadEvent decay chain, hadronic-W pT > 180 GeV, 3.84M l+jets events. Shown with the Pythia
  variations of `gen/variations/`:
  - nominal CP5;
  - `noMEC`: `TimeShower:MEcorrections = off`;
  - `recoilRF1`: `TimeShower:recoilStrategyRF = 1`, where the b recoils;
  - `stageFSR`: ISR, MPI and hadronisation off;
  - `globalRecoil`;
  - `vincia1`: the Vincia shower;
  - `stageLO`: no shower.
- `TTsemi_incl0..9_r4`: decay chain, no cut, 3.83M events.

New here:
- the MadSpin-decayed LHE of `TTsemi_incl_ms10/11`, showered with the nominal Pythia with hadronisation off
  (299 038 events, local and condor);
- Herwig 7.3.0 on the W-first `TTsemi_tmpl0` LHE chunks: the production's `herwigLHE.in`, hadronisation off,
  157 551 events on condor. The HepMC is read with a parser that takes Herwig's moved momenta
  (`tools/hepmc_tt.py`).
- the Herwig dipole shower from the r4 records `TTsemi_tmpl0..9_r4_herwigDipole`. They are read correctly (§5), with
  the level-(ii) top taken as its b + W.

**Checks.** Each has been seen to fail on a planted defect.

| Check | Expected | Result [M] | Planted defect |
|---|---|---|---|
| Null: `PartonLevel:FSRinResonances = off`, ISR and MPI on, 19 908 events | (ii) = (i) | ⟨\|c₂ − c₁\|⟩ = 1.1·10⁻⁷, max 1.9·10⁻⁶; Δρ₀₀ = 0.00000 | LHE top instead of the last top: Δρ₀₀ = −0.058 ± 0.005, ⟨\|Δc\|⟩ = 0.13 |
| No shower (`stageLO`, 3.84M) | (ii) = (i) | Δρ₀₀ = 0.00000 | |
| Level (i) against LO (MadSpin LHE, 6M) | 0 | +0.00020 ± 0.00054 | decay-chain LHE with MadEvent's known artefact: +0.00226 ± 0.00067 (incl) |
| Level (ii) with the W as first produced in the top decay (lepton carried back to it), instead of the last W copy | the shift vanishes if the later W copies make it | −0.00006 ± 0.00001 (tmpl), −0.00004 ± 0.00001 (incl), +0.00001 ± 0.00004 (MadSpin) | none: this check is itself a planted defect of the main measurement |

Level (i) of the decay-chain samples is off LO by +0.0023 (incl) and −0.0008 (tmpl). This is the MadEvent decay-chain
artefact recorded in `Vpol_tt_semi_JOURNAL.md`; MadSpin does not have it, and it cancels in the paired difference.

## 3. Results [M]

ρ₀₀ (ii) − (i) and the other fractions, Pythia unless named. Reports are in `rep/`; the error is per event.

| Configuration | events | ρ₀₀ (i) | ρ₀₀ (ii) − (i) | F₊ (ii) − (i) | 2⟨c⟩ (ii) − (i) | ρ₀₀ (ii) − (i), m_bX ≥ 40 GeV | ρ₀₀ (ii) − (i), LHE pT(W_lep) > 180 GeV |
|---|---|---|---|---|---|---|---|
| nominal, tmpl | 3 835 945 | 0.69666 | −0.00095 ± 0.00005 | +0.00055 ± 0.00003 | −0.00015 ± 0.00003 | −0.0137 ± 0.0008 | −0.00079 ± 0.00006 |
| nominal, incl | 3 834 848 | 0.69961 | −0.00071 ± 0.00005 | +0.00047 ± 0.00002 | −0.00023 ± 0.00002 | −0.0104 ± 0.0007 | −0.00060 ± 0.00014 |
| nominal, MadSpin | 299 038 | 0.69764 | −0.00082 ± 0.00016 | +0.00042 ± 0.00008 | −0.00003 ± 0.00008 | −0.0131 ± 0.0026 | −0.0013 ± 0.0005 |
| MEC off, tmpl | 3 835 945 | | −0.00079 ± 0.00005 | +0.00052 ± 0.00003 | −0.00024 ± 0.00003 | −0.0122 ± 0.0008 | −0.00070 ± 0.00006 |
| recoilStrategyRF = 1, tmpl | 3 835 945 | | −0.00075 ± 0.00005 | +0.00046 ± 0.00002 | −0.00016 ± 0.00002 | −0.0129 ± 0.0009 | −0.00075 ± 0.00006 |
| no ISR, MPI, hadronisation, tmpl | 3 835 945 | | −0.00088 ± 0.00005 | +0.00054 ± 0.00003 | −0.00021 ± 0.00003 | −0.0122 ± 0.0008 | −0.00087 ± 0.00006 |
| Vincia, tmpl | 3 835 869 | | −0.00088 ± 0.00005 | +0.00052 ± 0.00003 | −0.00015 ± 0.00003 | −0.0106 ± 0.0007 | −0.00085 ± 0.00007 |
| global recoil, tmpl | 3 835 945 | | −0.00414 ± 0.00011 | +0.00278 ± 0.00006 | −0.00143 ± 0.00006 | −0.0171 ± 0.0005 | −0.00435 ± 0.00016 |
| Herwig 7.3.0, tmpl0 (Herwig's moved momenta) | 157 551 | | −0.00032 ± 0.00015 | +0.00016 ± 0.00008 | 0.00000 ± 0.00008 | −0.0062 ± 0.0029 | +0.00001 ± 0.00018 |
| Herwig dipole, tmpl (r4 records, top = b + W) | 3 362 342 | 0.69677 | −0.00873 ± 0.00017 | +0.00611 ± 0.00009 | −0.00350 ± 0.00010 | −0.0139 ± 0.0010 (last top) | −0.00154 ± 0.00012 |

- All Pythia rows except global recoil lie within 0.0002 of each other.
- The W⁺ and W⁻ agree in each row; nominal tmpl gives −0.00097 ± 0.00007 and −0.00093 ± 0.00007.

**Dependence on the hardness of the decay radiation.** m_bX is the mass of top − W after the shower, i.e. of the b
and its radiation. dW is the angle between the first and the last W copy in the top frame. Nominal tmpl:

| m_bX (GeV) | fraction | mean dW (rad) | ρ₀₀ (ii) − (i) | F₊ (ii) − (i) |
|---|---|---|---|---|
| < 5.5 (no hard emission) | 0.251 | 0.0000 | +0.00000 ± 0.00000 | 0.00000 |
| 5.5–10 | 0.158 | 0.0001 | −0.00002 ± 0.00001 | 0.00000 |
| 10–20 | 0.341 | 0.0008 | −0.00006 ± 0.00001 | +0.00002 ± 0.00001 |
| 20–40 | 0.192 | 0.0045 | −0.00066 ± 0.00009 | +0.00033 ± 0.00004 |
| ≥ 40 | 0.058 | 0.0341 | −0.01369 ± 0.00077 | +0.00824 ± 0.00041 |

The incl sample has the same pattern (≥ 40 GeV: 5.8% of events, −0.0104 ± 0.0007). So does Herwig: zero below 20 GeV
(|Δρ₀₀| ≤ 0.00001 there; 20–40 GeV: +0.00009 ± 0.00013; ≥ 40 GeV (5.4% of events): −0.0062 ± 0.0029).

**Where the shift comes from** [M, on `TTsemi_tmpl0_r4`, `tools/carryframe.py`]. Pythia moves the W decay products
from the first to the last W copy with the single boost, taken in the laboratory, that takes one W onto the other.
- Undoing that boost restores level (i): |c − c₁| median 2.4·10⁻⁴, Δρ₀₀ = −0.00005 ± 0.00004.
- The same boost taken in the top rest frame does not: median 1.1·10⁻³, −0.00061 ± 0.00013.
- Carrying the lepton with the W axis in the top frame instead, without the Wigner rotation, would give
  −0.00054 ± 0.00011 in place of the shower's −0.00105 ± 0.00015 on that file.

So the size of the shift is set by the choice of kinematic map for a W that has already decayed, and no higher-order
calculation fixes that choice [I]. The axis-turn estimate (ρ₀₀ − ⅓)(⟨P₂(cos dW)⟩ − 1) gives −0.0004, half of the
measured shift.

**Kinematic dependence.** The tmpl and incl shifts differ by 0.00024 ± 0.00007 (3.4σ). Investigated: it is the phase
space. The incl events that pass the tmpl requirement (LHE pT(W_had) > 180 GeV) give −0.00089 ± 0.00018, against
−0.00095 ± 0.00005 in tmpl. With a boosted leptonic W (LHE pT(W_lep) > 180 GeV) the shift is −0.00079 ± 0.00006 (tmpl)
and −0.00060 ± 0.00014 (incl).

**MadSpin decays** (no decay-chain artefact). Pythia, 299 038 events (ms10 and ms11, 29 LHE chunks): ρ₀₀ (ii) − (i) = −0.00082 ± 0.00016 (scatter of the 29 inputs: ± 0.00017).
- It is 0.7σ from the incl decay-chain value and 0.8σ from tmpl. The 2.2σ difference seen on the first 37k events was a fluctuation.
- Level (i) − LO on these events: +0.00002 ± 0.00241.
- W⁺ −0.00108 ± 0.00023, W⁻ −0.00055 ± 0.00023 (1.6σ apart).
- With the first W copy the shift vanishes: +0.00001 ± 0.00004.

## 4. Comparison with the prediction

The prediction, given in the plan's answer before the measurement: part of the O(α_s) shift is real gluon emission,
which the shower generates with its matrix-element correction, so the shower may carry some of it; how much was
unknown.

- **Size.** The literature QCD shift of ρ₀₀ is −0.0075 (NLO) and −0.0098 (to NNLO). Pythia gives −0.0007 to −0.0010,
  which is 7–13% of it. Herwig's angular-ordered shower gives −0.00032 ± 0.00015, its dipole shower −0.0087, a shift that
  does not come from radiation (§5) [M against L]. F₊: the shower gives +0.0005, the literature +0.0010 (NLO)
  and +0.0013 (NNLO).
- **The ME correction does not carry it.** Switching it off changes the shift by +0.00016 ± 0.00007 [M]. That is 2.3σ,
  a surprise in its sign (a smaller shift without MEC) that I did not investigate further, at 2% of the literature
  shift.
- **The hard gluons are generated, but the lepton angle is not recomputed for them.** These are the emissions that
  the NLO calculation says matter. The shower keeps the LO decay angle and changes it only through its kinematic
  map [M, §3].
- **Soft gluons.** The literature's statement that "only hard gluon emission can influence the helicity fractions"
  holds in the shower trivially: soft and collinear emissions leave cos θ* unchanged.
- **Absent from any shower:** the virtual corrections and the electroweak corrections.

So Pythia reproduces about a tenth of the QCD shift and the angular-ordered Herwig about 4% (−0.0003), through a
mechanism unrelated to the one in the calculation [I]. Their sign agrees.

## 5. The Herwig converter bug

**The bug** [M]. `vpolhepmc.cc` converts Herwig HepMC to the Vpol ntuple. It took each boson's decay products from the
boson's end vertex, then moved them onto the recoiled boson with the single boost that takes their sum onto it. It
took the top's b and W from the top's end vertex and did not move them at all. A comment called this Herwig's own
convention.

The angular-ordered shower records the decay products differently. At the end vertex they carry their hard-process
momenta; the momenta Herwig actually uses sit on the next copy of the same particle (b → b, W → W, l → l, each at the
end vertex of the previous copy).
- The moved lepton plus neutrino equals the last W to 3·10⁻⁹ GeV.
- The r4 converter's lepton differs from Herwig's moved one in 84% of 200 events, by more than 0.1 GeV (largest
  component: median 1.1 GeV, q90 28 GeV; `tools/lepdiff.py`).
- On the r4 records, cos θ* changes in 82% of the events without hard decay radiation (m_bX < 5.5 GeV). The paired
  ρ₀₀ (ii) − (i) is −0.0208 ± 0.0003 (`TTsemi_tmpl0..9_r4_Herwig`), against −0.00032 ± 0.00015 with Herwig's moved lepton.
- `herwig_ana.py` also prints a "converter lepton". It emulates the r4 reading with `spin.boost` and is not exact:
  it gives −0.031 ± 0.001 on the condor events. The r4 number above comes from the records themselves.
  `herwig/build_old.sh`, rebuilt from the r4 reading, reproduces the r4 binary's output exactly on 200 events.
- In the angular-ordered records the top differs from its recorded b + W by 34 GeV (median). In Pythia records the
  difference is 2·10⁻⁵ GeV.
- `tools/topsum.py` on tmpl0 gives the same signature for `Herwig`, `herwigGeneral` (32 GeV) and `herwigMaximum`
  (35 GeV).

**The dipole shower records them differently again** [M].
- The hard-process copies are written as incoming particles without a production vertex. The outgoing particles of
  the end vertex are therefore already the moved ones.
- On 200 dipole events, the old and the fixed converters give identical W decay products. The top's b and W differ
  in 43 events, by at most 0.4 GeV in pT.
- So the dipole records are read correctly, and their −0.0087 is Herwig's own.
- In the dipole record the last top is not its b + W (0.55 GeV median, q90 7.6 GeV). Taking the top as b + W
  (`tools/topstar.py`) gives the same −0.00873 ± 0.00017.
- With the record's last top, the shift is about the same (−0.0082 to −0.0089) in every m_bX bin up to 40 GeV and
  −0.014 above. No event has m_bX < 5.5 GeV, the W direction in the top frame does not turn (mean dW 0.0000 rad in
  every bin), and the shift is already present at the W's first copy.
- [I] So the shift comes mostly from how the dipole shower reshuffles the decay (off-shell top and W,
  `OffShellInShower`), not from radiation. It is smaller for a boosted leptonic W: −0.0015 ± 0.0001 at LHE pT(W_lep) > 180 GeV. The mechanism
  was not investigated.

**The fix** [M]. `movedPair` in `gen/vpolhepmc.cc` takes the next same-id copies of both decay products when they sum
to the mother to 10⁻⁴ of its energy. Otherwise it falls back to the old boost, which reproduces the dipole layout. It
is applied to the W/Z decay products and to the top's b and W.

The fixed converter is rebuilt in the worktree with `gen/build.sh`. No running condor job of ours had transferred the
worktree `vpolhepmc` or `vpolgen`, and `vpolgen` was rebuilt from unchanged source. The worktree binary was then run
on 200 angular-ordered events:
- |c₂ − c₁| for m_bX < 5.5 GeV has a maximum of 5·10⁻⁷ (r4 converter: 0.65);
- ρ₀₀ (ii) − (i) is −0.00041 ± 0.00044, against −0.00043 ± 0.00045 from the independent HepMC parser;
- top − (b + W) is 2·10⁻⁵ GeV (median);
- `vpolio.ttRecords`' check that the W equals its decay products passes.

That check (|W − (f + f̄)| < 3·10⁻⁴ GeV) is what the AN quotes as the validation of these records. It cannot catch
this bug: it passes on the faulty records too, because the boost makes the sum right by construction. The soft-event
test |c₂ − c₁| (m_bX < 5.5 GeV) and the top − (b + W) test do catch it.

## 6. Scope of the bug: affected records and results

**Records** (generator records on EOS, `vpolrecords`) [M].
- Affected: `TTsemi_tmpl0..9_r4_Herwig`, `_r4_herwigGeneral` and `_r4_herwigMaximum`. All three are angular-ordered,
  with about 3.7M l+jets events each.
- The older `TTsemi_Herwig` and `TTsemi_tmpl0_Herwig` were made with an earlier version of the same reading [I, not
  re-checked].
- Not affected: every Pythia and Vincia record, and `_r4_herwigDipole` (§5).

The affected records compared with the fixed converter on the same 200 events (`tools/cmprec.py`):
- **Wrong**:
  - `Truth_d1*` and `Truth_d2*` of both W, and the columns built from them: the `tt` columns `Wl_d1/d2*` and
    `Wh_d1/d2*`;
  - the angles stored by `vpolio.ttRecords`: `Wh_` and `Wl_cosTheta`, `phiStar`, `cosThetaTT`, `phiTT`,
    `cosThetaTop` and `phiTop`. They change by more than 10⁻³ in 70–77% of events, |Δ cos θ| up to 0.9;
  - the top's b and W (`th_` and `tl_d1/d2*`): the b pT changes by 5–6% (median), up to 100 GeV;
  - in the jet records (`vpolio.records`): `cosTheta`, `phiStar` and `thetaStar` (the shower-level hadronic W),
    `contained` (quarks within ΔR 0.8 of the jet) and `dRb` (the top-decay b).
- **Changed through the truth lepton**, in two hadron-level objects: the AK4 jets (`Jets4`) and the `lep` flags of
  `Event` (`vpolntuple.h:89–127`, `fillAK4`). Both are built without the prompt lepton, which is looked for within
  ΔR 0.4 of the truth lepton. On the 200 events the truth lepton is more than 0.4 away from Herwig's in 10.5% of them.
- **Not affected**:
  - the W and the top themselves (last copies: `Truth_pt/eta/phi/mass`, `V_pt/eta/phi`, `matched`, `dRV`), and the
    ids;
  - the AK8 jets and their constituents (`Jets`), all particles, and the B hadrons;
  - the LHE truth (`lheTruth`), which is the truth of the note (`records.loadHP`).

**Generator-level selection.** `records.genSelection` (`analysis/studies/vpol/records.py:267–295`) takes three inputs
from the shower-level truth:
- the charged lepton: its pT and η cuts, and ΔR(jet, lepton) > 0.8;
- both b quarks: pT > 30 GeV, |η| < 2.5, outside the jet;
- `dRb` > 0.8.

`records.selection` (`records.py:419`) applies `dRb` again. In the resolved category, `make_categories.candidates`
takes `lepOk` and `dRlep` from the shower-level lepton (`make_categories.py:114–128`; its comment says "hard-process
lepton", but `loadTT` is shower level) and uses the AK4 jets.

On 200 events the faulty inputs [M]:
- flip the lepton requirement in 2.0% of events;
- flip the b acceptance in 3.5% (leptonic top) and 7.5% (hadronic top) of events;
- move the b direction by ΔR 0.11–0.13 (median), q90 0.5–0.9.

So every Herwig result that went through this selection compares a differently selected Herwig sample with Pythia.
The effect on the shifts is unknown; regenerating the records settles it.

**Reported results that used the affected records** (not edited; file:line):

| Where | What | Status |
|---|---|---|
| `notes/Vpol_tt_semi_AN/sec_sim.tex:93–96` | "moved with the boson by the same boost convention as in Pythia"; validated by p_W = p_f + p_f̄ | **wrong** (§5) |
| `recoil_table.tex:11–13`, `numbers_recoil.tex`, `app_recoil.tex:22–36`, `sec_plan.tex:122` (`make_recoil.py:51,81`) | Herwig, General and maximum-scale rows: Δρ₀₀ (shower − hard) from `thetaStar_shower`/`phiStar_shower` | **wrong** (shower-level angles). The W pT and angle columns (`rcDptHerwig`, `rcAngleHerwig`) are unaffected; the fit shifts (`rcShiftRhoZeroHerwig`) are suspect (selection) |
| `recoil_table.tex:14` | dipole row | unaffected |
| `syst_table_had.tex:17,31`, `numbers_syst.tex`, `sec_syst.tex:34–60` (`make_syst.py:77–79`: `loadHP` + `genSelection` + `dRb`) | Herwig 7 shift +0.050/+0.049 ± 0.006, and the charge difference | **suspect** (selection) |
| `make_budget.py:30`, `sec_plan.tex:109`, `budget_table.tex` | shower uncertainty = max(Herwig, FSR) | **suspect** where Herwig is the maximum |
| `estimators_table_even.tex` (Herwig 7 column), `numbers_estimators.tex`, `sec_est.tex:160–213` (`make_estimators.py:202–208`: `withVariants(hp=True)` → `genSelection`) | Herwig shifts of the estimator variants, and the choices argued from them | **suspect** (selection) |
| `numbers_mccheck.tex`, `sec_syst.tex:34` (`make_mccheck.py:45`) | Herwig MC-uncertainty ratios | **suspect** (selection) |
| `resolved_table_syst.tex` (Herwig~7 column), `numbers_resolved.tex`, `sec_resolved.tex:33–43,62` (`make_resolved.py:151` → `make_categories.candidates`) | Herwig shifts in the resolved category | **suspect** (lepton, AK4 jets, `contained`) |
| `deltaresp_table_Herwig.tex`, `numbers_deltaresp_Herwig.tex`, `sec_methods.tex:91,110–116` (`make_deltaresponse.py:67`: `records.selection`) | Herwig response pulls | **suspect** (`dRb`, selection) |
| `make_frames.py:123,139–147`, `make_fsr.py:35,46,75` (`TTsemi_Herwig`; shower-level `phiStar` via `loadSample`) | Herwig columns of the frames and FSR tables | **wrong**, if those tables are still in the note (older Herwig records; not re-checked) |
| `Vpol_tt_semi_JOURNAL.md:71–76` | the first Herwig truth bug, "To fix in vpolhepmc" | still open: the fix of line 88 did not fix it |
| `Vpol_tt_semi_JOURNAL.md:88–89` | "Herwig truth fixed (followMother) … Pythia's single-boost convention" | **wrong** |
| `Vpol_tt_semi_JOURNAL.md:135, 278–287` | Herwig systematics (400k and 4M), and the charge tension | **suspect** |
| `Vpol_tt_semi_JOURNAL.md:744–757, 904–930, 935, 994–998, 1148–1166, 1207–1269` | Herwig shifts of the estimator sets and the pair records, their pulls, and the stability verdicts that cite Herwig | **suspect** (selection) |
| `Vpol_tt_semi_JOURNAL.md:248, 318` | Herwig dipole tmpl9, chunk 37 | unaffected |
| `planning/Vpol_shower_production_plan.md:181` | truth (ii), "the last copy of t, W and b" | holds with the fixed reading. Herwig's dipole record breaks "the top equals its b, its W and the radiation" on its own (0.55 GeV) |
| `planning/Vpol_shower_production_plan.md:210–212` | after-shower truth checks | "the W equals the sum of its final decay products" cannot catch this bug (it passed on the faulty records); "the top equals its b, its W and the radiation" does catch it (34 GeV), and so does the soft-event test of §5 |

Unaffected: the hadron-level AK8 jets, their constituents and all particle-level observables, the hard-process truth
angles of `loadHP`, and every Pythia, Vincia and Herwig-dipole result.

**Cost of a regeneration** [I, from the timings recorded in `Vpol_shower_production_plan.md:269`]. Herwig takes
290–600 ms per event, and the records 25 ms.
- The three angular-ordered 4M samples need 3 × 4M × (0.29–0.6) s = 970–2 000 CPU-hours of Herwig, plus about
  85 CPU-hours of records.
- The nominal Herwig alone needs 320–670 CPU-hours.
- The HepMC files were not kept, so the showers must be re-run; the same seeds reproduce the same events.
- No regeneration is needed if the tier-1 Herwig samples of the shower production plan come first and use the fixed
  converter.

## 7. Not verified

- The split of the literature shift into real and virtual parts. No source gives it, and the split is not infrared
  safe.
- The electroweak shift of the normalized ρ₀₀ (−0.0016). It is my arithmetic from the rates of `Do:2002ky` at
  m_t = 175 GeV.
- That an event generator shows the NLO shift in the lepton angle. This is from the literature only: no generator with
  NLO decays (Powheg `ttb_NLO_dec`, `bb4l`) was run.
- The mechanism of the Herwig dipole shift (§5). Its records are read correctly, but the cause of a shift that does
  not depend on the radiation was not investigated.
- The size of the effect of the converter bug on the Herwig shifts of the note (§6). It needs the regeneration.

## 8. How to reproduce

Library and scripts: `analysis/studies/vpol/showerHelicity.py` (environment: mambaforge `dev`,
`PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol`):

```
showerHelicity.py events <out.npz> <sample>                        # records on EOS (records.py)
showerHelicity.py events <out.npz> --files <tt.npz> <lhe.npz>       # local records
showerHelicity.py report <events.npz> [...] --label NAME           # the tables above
```

Scratch (`/uscms_data/d3/srothman/vpolgen/scratch_claude/helicity_shower/`):

| Path | What it does |
|---|---|
| `tools/run_all.sh` | all r4 configurations → `ev/`, `rep/` |
| `gen/` | null-test settings and local vpolgen runs |
| `tools/mkrec.py` | local ROOT → records |
| `condor_ms/`, `tools/mk_condor_ms.py`, `tools/ms_collect.sh` | MadSpin showers |
| `condor_hw/`, `tools/mk_condor_hw.py`, `tools/hepmc_tt.py`, `tools/herwig_ana.py`, `tools/hw_collect.sh` | Herwig showers and their analysis |
| `herwig/build_conv.sh` | builds the fixed converter |
| `tools/carryframe.py`, `tools/nulldefect.py`, `tools/table.py` | the boost-frame study, the planted defect, the result table |
| `tools/topsum.py`, `tools/topstar.py`, `tools/run_dipole_star.sh`, `tools/cmprec.py`, `tools/selflip.py`, `tools/lepdiff.py`, `tools/hepmc_dump.py`, `herwig/build_old.sh` | the record checks of §5–6 and the dipole measurement |
| `tools/assemble_doc.py` | writes this note from `doc_main.md`, `doc_lit.md`, `doc_sec56.md` and the numbers |

Literature: claims index, topic `top-decay-wtb`, entries `w-helicity-*`; full texts in `literature/.cache/`.

Batch use: 11.0 CPU-hours of the 15 allowed (MadSpin 3.65, Herwig 7.35). About 2.5 of them went to 15 Herwig jobs that were submitted twice by mistake and removed after 10 minutes.
