# The Herwig dipole shower (H1) against the angular-ordered shower (H0) and Pythia (P0): mechanism study

Sub-agent herwig-dipole, 2026-12-16.

**Inputs.** `step1_read.md` (§2.1, §2.2, §2.5, §3) and its review `reviews/20261216-step1-read-results.md` (item 1);
`pilot_shower.md` (Herwig sections); `answers_herwig.md`; `helicity_after_shower.md` §5 (converter versions).

**Paths.**
- Scratch: `S = /uscms_data/d3/srothman/vpolgen/scratch_claude/herwig_dipole/`. Check scripts are in `S/tools/` and
  their output in `S/review/` and `S/quick/`. Quick numbers come from the `VPOL_QUICK` tenth.
- Herwig 7.3.0 source (`H:` below): `scratch_claude/answers_herwig_b/src/hw730/Herwig-7.3.0/`.
- ThePEG 2.3.0 headers of LCG_109 (`T:` below):
  `/cvmfs/sft.cern.ch/lcg/releases/LCG_109/MCGenerators/thepeg/2.3.0/x86_64-el9-gcc13-opt/include/ThePEG/`.

**Status.** Method card revised after the design check (`reviews/20261216-herwig-dipole-design.md`). All work
packages run; results in section 2, revised after the substance review (`reviews/20261216-herwig-dipole-results.md`).
The two azimuth inferences of that review are tested in §2.7 (2026-12-17); the delta check's items 17–18 are
answered there, awaiting the reviewer.

Notation:
- levels: (i) the LHE, (ii) the record's last copies;
- D: the dipole map, f ↦ M(W_ii) M(W_i)⁻¹ f, with M(p) = ThePEG `transformFromCMS(p)`: the minimal rotation between
  the beam (lab z) axis and the direction of p, with a boost along it; M(W_i)⁻¹ = `transformToCMS`. The map thus goes
  through the beam axis, which is why it keeps the lab helicity polar angle;
- B: B(W_ii) B(W_i)⁻¹, two pure boosts (`showerHelicity.carry`). It differs from the single boost in the plane of W_i
  and W_ii by a Wigner rotation;
- cos θ*: the top-frame helicity angle (`spin.helicityAnglesP4` with the top as reference, `recoilRead.cTop`);
- floor events: events whose b side m_bX = m(t_ii − W_ii) sits at its sample's minimum. The b did not radiate in them.

## 0. What the source and the records say
Facts marked [S] are read from the source. Facts marked [M] were measured on the quick samples (scripts in `S/tools/`).

### H1, dipole shower: each decay is carried by its own lab helicity map [S, M]
When a decayed particle's momentum changes, its children are moved by `rot = transformFromCMS(p_new) ·
transformToCMS(Σ children_old)`.
- Source: `H:Shower/Dipole/Base/DipoleEventRecord.cc`, `updateDecayMom`, lines 1778–1808.
- `T:Utilities/UtilityBase.tcc` lines 116–126 and 154–160: the minimal rotation Rz(φ)Ry(θ)Rz(−φ) and a boost along z.
- The new parent keeps its new three-momentum and takes the old mass.

The map is applied level by level:
- to the top's children after the production shower moved the top (`updateDecayChainMom`, recursively);
- to the W's children after the top-decay shower moved the W (`updateDecays`);
- to the W as the recoil system of the b's radiation (`FIMassiveDecayKinematics.h`, `decayRecoil`, lines 183–203).

The composition of successive moves telescopes to one D from (i) to (ii) per level. The map keeps the polar angle in
the parent's lab helicity frame exactly. It keeps the azimuth about the minimal-rotation x axis, so in our convention
(`spin.helicityAnglesP4`, x toward the beam on the parent's side):

  φ_ours(ii) − φ_ours(i) + Δφ_W,lab = π · [sign of p_z of the W changed]  (mod 2π).

The top-frame angles are not kept: two maps (top, then W) are not one Lorentz transformation of the chain.

[M] The leptonic W follows D in 100% of H1 events (residual < 10⁻⁵, median 6 × 10⁻⁸). The azimuth relation holds to
1.2 × 10⁻⁶ (q99) on the same hemisphere and to π otherwise (3.5%). The production part of the top-frame shift follows
a tilt model. The tilt is the angle, in the W_i rest frame, between t_i and the new top carried back by the W's own
map (`recoilMaps.dipoleProductionTilt`). The model is Δρ₀₀ ≈ (ρ₀₀(i) − 1/3)(⟨P₂(cos tilt)⟩ − 1):

| LHE pT(W_lep) [GeV] | production part | model | tilt rms [rad] |
|---|---|---|---|
| 0–50 | −0.0407 | −0.0437 | 0.43 |
| 50–100 | −0.0191 | −0.0190 | 0.24 |
| 100–180 | −0.0066 | −0.0071 | 0.14 |
| 180–300 | −0.0012 | −0.0019 | 0.065 |
| > 300 | −0.0008 | −0.0006 | 0.036 |
| all | −0.00871 | −0.00924 | 0.17 |

### The constituent reshuffle of the b side [S, M]
At the end of the top-decay shower each Herwig sample puts the b side on a fixed mass. The floors of m_bX
(0.1%, 1%, 10% quantiles agree to 1 MeV) are:

| Sample | Floor | Source of the value | Share of floor events |
|---|---|---|---|
| H1 | 4.085 GeV | `H:src/snippets/Dipole_AutoTunes_gss.in`, `b:ConstituentMass 4.084889` | 32.6% |
| H0 | 5.000 GeV | `H:src/defaults/quarks.in`, last field of `setup b` = the constituent mass (`T:PDT/ConstituentParticleData.h`, `readSetup`) | 33.2% |
| template | 6.856 GeV | not explained: `DipoleShowerFiveFlavours.in` sets `b:NominalMass 0` and no constituent mass | 23.5% |
| P0 | 4.180 GeV (the LHE value: no reshuffle) | | 22.3% |

[M] Effect on the top-frame ρ₀₀ (leptonic). On the floor events the decay part is the reshuffle alone: H1
−0.00000 (|x| < 10⁻⁵), template +0.00001 ± 0.00001. The reshuffle moves the W along its top-frame direction. On the
floor events, the W after the reshuffle equals W^(a) rescaled in the top frame onto the floor mass to < 10⁻⁵ in 100%:
H1's first (= last) W copy, the template's last copy (`S/review/floor_*.txt`, `floor2_tmpl0.txt`; review items 2,
13).

### What the records hold [M]
- **The first W copy** (`tl_d2`, child of the last top) is written after the b radiation of the top-decay shower.
  - In H1 it is also after the reshuffle; in the template, before it.
  - On floor events it is the partition point W^(a) (WP2):
    - template: W_first = D(t_i → t_ii) W_i to < 10⁻⁵ in 100%;
    - H1: W_first = that W^(a) rescaled onto 4.085 GeV, to < 10⁻⁵ in 100%.
  - Above the floor no record copy exists between the top move and the b radiation.
- **The template records** (`TTsemi_tmpl*_r4_herwigDipole`) were written by the old converter
  (`helicity_after_shower.md` §5). Their leptonic side reads like t1H1's. Their hadronic W daughters are the end-vertex
  quarks (k = 0, before the W decay's own shower), which follow D in 100% of the window, against 83.7% by angle in
  t1H1, whose truth reader takes the pair after the first branching of that shower (§2.1). Template-vs-H1 comparisons
  are therefore made on the leptonic W only.

### H0, angular-ordered shower [S, M]
- `ShowerTree::transform` and `applyTransforms` deep-transform each decay tree with the production shower's
  accumulated Λ (`H:Shower/QTilde/Base/ShowerTree.cc` lines 648–692).
- The top-decay reconstruction then gives the recoil to the W (`H:Shower/QTilde/Kinematics/KinematicsReconstructor.cc`
  lines 615–624: `deepTransform` with `solveBoost`), and the b side goes to 5.000 GeV.
- The chain therefore keeps cos θ* but not its Gram matrix.
- [M] cos θ* is kept (to 10⁻⁵) in 98.49% (leptonic) and 97.46% (hadronic window); the Gram matrix in 4.5% and 5.5%.

### P0, Pythia [M]
- P0 does not follow B: the B residual is < 10⁻⁵ in 0% of events. Its first W copy is not B(t_i → t_ii) W_i either
  (0.01%).
- On its floor events (22.3%) cos θ* is kept (22.7% of all events) and the Gram matrix (22%), so one Lorentz
  transformation moves the chain there [I: which one is not identified; it is not B of the top].
- The earlier sentence calling Pythia's map the single boost `bst(old, new)` was wrong; corrected.

### No fix upstream [S]
- `updateDecayMom`, `updateDecayChainMom` and `updateDecays` are identical in 7.3.0, on the `herwig-7-3` branch and on
  `default` of the public mirror (read 2026-12-16, `S/tools/mirror_check.py`).
- The last change of `DipoleEventRecord.cc` is 2020-04-10 (tau lifetime).
- 7.3.0 is the newest release (`answers_herwig.md` §1.6).
- Our version is therefore the current behaviour.

### The ATLAS pointer (lead, 2026-12-16)
Searched INSPIRE (`cn ATLAS` with spin, polarisation, helicity and entanglement titles; full text `"dipole shower"` with
top; the citations of the entanglement paper) and read the candidates in `literature/.cache/`:
- 2311.07288 (entanglement);
- 1903.07570 (eμ spin correlations);
- 2209.14903 (W polarisation, dilepton);
- 2202.11382 (single-top polarisation);
- 2209.00583 (top mass from m_lμ);
- ATL-PHYS-PUB-2025-047 (Herwig 7 uncertainties).

**Found:** ATLAS, Nature 633 (2024) 542, arXiv:2311.07288, App. A.6 and Fig. 4 (claims index
`atlas-entanglement-herwig-dipole`, cite-checked; Fig. 4 viewed on PDF p. 26).
- Herwig 7 at LO, dipole against angular-ordered shower: particle-level cos φ (m_tt̄ < 380 GeV) differs by up to 6%.
- ATLAS attributes it to "the ordering of the shower".
- In Fig. 4(b) the ratio is angular-ordered over dipole, with the same shape as Powheg+Herwig over Powheg+Pythia in
  (a). So the Herwig dipole sample lies with Pythia, and the angular-ordered shower is the one that differs.
- No mechanism and no Herwig fix are given.

**Not found:** a published ATLAS result that reports a spin analysing power shifted by the dipole shower.
- 2209.14903, 2202.11382 and 1903.07570 use the angular-ordered Herwig 7 only.
- 2209.00583 preferred the angular-ordered shower for other reasons.

**Relation to this study: none is claimed.** The ATLAS observable is a dilepton correlation at particle level near
threshold. Every tier-1 event has LHE pT(W_had) > 180 GeV, so m_tt̄ < 380 GeV is empty here.

## 1. Method card
Quick numbers below are predictions for the full samples. A full-sample number more than 3σ (combined) from its
prediction is a surprise and is investigated before anything is built on it.

### WP1. The recoil maps, per event (question 1)
- **Definition.** Samples: t1P0, t1H0, t1H1, the ten template dipole parts. Objects: the leptonic W (all) and the
  hadronic W (window 200–450 GeV, |η| < 2.4); levels (i) and (ii) joined by `lheTruth.join`. Per event
  (`recoilRead.py events`):
  - the D and B residuals |f_ii − f̂|_max / E_f;
  - the cos θ* change |c(ii) − c(i)|;
  - the Gram residual (P0 only);
  - the azimuth residual of D, including the π term.

  "Follows D": residual < 10⁻⁵ (float32 records give about 10⁻⁷). "Keeps cos θ*": change < 10⁻⁵. Hadronic H1 is
  tested by angle, |Δcos θ_lab| < 10⁻⁵, because its quark masses change.
- **Prediction and pass criteria (full samples).**

  | Sample | Leptonic W | Hadronic W (window) |
  |---|---|---|
  | H1 | follows D ≥ 99.9%; azimuth residual < 10⁻⁵ rad ≥ 99%; keeps cos θ* < 1% | lab angle kept 83.7% ± 1% |
  | template | follows D ≥ 99.9% | follows D ≥ 99.9% (old converter) |
  | H0 | keeps cos θ* ≥ 98%; follows D < 1% | keeps cos θ* ≥ 97% |
  | P0 | keeps cos θ* = its floor share ± 1% (22–23%); follows B < 0.1% | |
- **Mechanism test: the swap, with closure.**
  - D on the sample's own (ii) momenta must reproduce the actual top-frame shift to 10⁻⁸ in H1 and the template (quick:
    difference (0.9 ± 1.0) × 10⁻⁹). Planted: on P0 and H0 it must fail by > 10σ (quick: −0.0167 and −0.0287 against
    their actual −0.00095 and −0.00030). Given the follows-D residual this closure is implied (cD and c2 share t_ii
    and W_ii): a consistency check, not a separate test (substance review, item 4).
  - Production part of D on the other samples' kinematics (leptonic, top frame): P0 −0.0057, H0 −0.0082 (quick, σ
    0.0004–0.0005). Full: within 3σ of these. If they hold, the shift is H1's map, not its kinematics.
  - A single Lorentz transformation of the chain (H0's and P0's production move) gives a production part of 0 by
    construction. That arm is replaced by the P0 floor closure: the total on P0's floor events is 0 to 10⁻⁵.
- **Tilt model** (production part, H1 and template, per pT(W_lep) bin). Criterion: within 10% of the production part
  in each bin with |part| > 0.005. It is an approximation (first order in the tilt), so this is a description with its
  accuracy, not a known answer.
- **Validation** (each seen to fail on a planted defect). Unit tests (`tests/test_recoilMaps.py`, 17 tests):
  - D against the Rodrigues minimal rotation;
  - D keeps θ and Herwig's φ;
  - our φ turns by −Δφ_W, plus π across hemispheres;
  - a lab-z rotation gives Rz(α) R_p̂(−α), and a rotation about ẑ × p̂ gives itself;
  - parallel parent: D = B;
  - the new parent takes the old mass;
  - a decay along the W direction in the old top frame ends at cos θ* = cos(tilt) (the production tilt);
  - the reweighting to another sample's cells gives the reference mean of a function of the cell, and onto itself the
    plain mean with its standard error;
  - `rescaleInRest` gives the masses and keeps the direction;
  - Gram kept by a Lorentz transformation and broken by two dipole maps.

  Mutants seen to fail:
  - the standard rotation Rz(φ)Ry(θ) (3 tests);
  - a boost scaled by 0.99 (5 tests);
  - the new energy kept instead of the old mass;
  - the tilt without the carry-back (the plain t_i to t_ii angle), and the tilt doubled (1 test each; both passed the
    16 earlier tests, substance review item 7);
  - the reweighting weights inverted (1 test).

  On the records: the planted D and B rules on H0's kinematics keep cos θ* in < 1% (quick 0.07% and 0.05%).
- **Reuse.** `spin`, `lheTruth.join`, `records.readNpz`, `showerHelicity.carry`. Library: `recoilMaps.py` (with its
  tests). Per-event read: `recoilRead.py`.
- **Cost.** 13 condor jobs (`S/jobs/wp12.txt`, 10 GB memory), about 4 core-h. Outputs about 1.5 GB on NFS under `S`.

### WP2. Template dipole against t1H1: the −0.00066 ± 0.00023 leptonic top-frame difference (question 2)
**Dropped (user rule, 2026-12-17).** Round-5 work relies on round-5 samples only, so the comparison with the
round-four template dipole records and the settings ladder it motivated (one H1 generation per production-shower
setting) are dropped; the AN no longer quotes them (HW12 is out of scope). H1's own production and decay parts, its
tilt and its pT(W_ℓ) dependence stay (Section "Model dependence" of the AN, HW13). Kept below as the record.

Full step-1 values: H1 −0.00937 ± 0.00016, template −0.00871 ± 0.00017.

- **Settings that differ.**
  - Template: `herwigLHE.in` + `variations/herwigDipole.in` = `DipoleShowerFiveFlavours.in` (b nominal mass 0,
    g → bb̄ initial-state kernels on); no dipole tune (7.3 defaults); `MaxPtIsMuF` and `RestrictPhasespace` not set on
    the dipole handler; K0S/Λ decayed; MadGraph LHE with b at 4.7 GeV; b floor 6.856 GeV.
  - H1: `DipoleShowerFourFlavours.in`; `Dipole_AutoTunes_gss.in` (α_s 0.118 CMW, IR cutoff 1.0009 GeV, b nominal
    4.700501, b constituent 4.084889, cluster parameters); `b:NominalMass 4.18` after the tune; `RestrictPhasespace` and
    `MaxPtIsMuF` on the dipole handler; stable K0S/Λ; vibegraph LHE with b at 4.18 GeV.
- **Definition.**
  - Split of the top-frame change, leptonic W (`recoilRead.py`). The production part uses (t_ii, W^(a), f^(a)) with
    W^(a) = D(t_i → t_ii) W_i and f^(a) = D(W_i → W^(a)) f_i. The decay part is the rest.
  - On floor events the decay part is the reshuffle alone, and the partition point is checked against the record's
    first W copy (`WfRes`). Above the floor the split is a model of Herwig's sequence; the parts there are read as
    such.
  - Drivers: tilt, top recoil, m_bX, per LHE pT(W_lep) bin.
  - Folding (`herwigDipoleSummary.fold`, library `recoilMaps.cellIndex`, `reweightedMean`): one sample reweighted to
    the other's distribution of (pT(W_lep), tilt), of
    (pT(W_lep), cos²θ*(i)) and of all three. Under D the per-event change is a function of the level-(i) chain and of
    (t_ii, W_ii). The two LHE samples can differ at level (i) (MadGraph with b at 4.7 GeV against vibegraph with b at
    4.18 GeV), so the level-(i) angle is folded too. Quick level (i): m_t 172.61 against 172.63 GeV, m_W 80.28 in
    both, ρ₀₀(i) 0.7065 ± 0.0050 (template) against 0.6960 ± 0.0021 (H1).
- **Prediction and pass criteria.**
  - Partition check on floor events: `WfRes` < 10⁻⁵ in ≥ 99.9% (H1 and template); the planted B version (`WfResB`)
    < 1%.
  - Reshuffle: |decay part on floor events| < 10⁻⁴ in both samples.
  - The difference sits in the folded distributions: H1 reweighted to the template's (pT, tilt, cos²θ*(i)) equals the
    template's −0.00871 within 2σ of the difference. Which variable carries it is unknown. The quick folds disagree:
    the tilt alone moves H1 from −0.00903 to −0.00843 ± 0.00048, the level-(i) angle alone to −0.00944 ± 0.00051, all
    three to −0.00936 ± 0.00048. The quick template subset is itself off, so the full run decides.
    - If the full fold closes: Q2 is attributed to the named driver(s), the production recoil (tilt) or the LHE
      sample (level-(i) angle). No setting is named.
    - If it fails: the next suspects are the other level-(i) variables (m_t, m_W, m_b, the top's direction), which are
      added to the fold. Then the top mass and off-shell handling.
  - The quick template subset is −2.4σ from the full sample (hash subsample, checked event by event against step 1),
    so only full-sample numbers are quoted.
- **Q2 end state.** A stage and driver attribution. Separating the settings (dipole starting scale `MaxPtIsMuF` and
  `RestrictPhasespace`, α_s and tune, four against five flavours, LHE generator) needs a generation ladder, one
  setting per point on the same LHE.
  - Cost per point at the measured 0.93 s per H1 event (1.04 CPU-h per chunk of about 4 000): about 1 030 CPU-h on all
    4M events.
  - Restricted to LHE pT(W_lep) < 50 GeV (249k events): about 64 CPU-h. This needs an LHE preselection that
    `submit_shower.py` does not have. The unpaired σ of the difference is about 0.0020 against a −0.005 effect, at
    most 2.6σ. The gain from pairing is unknown.

  That is the user's decision. My proposal is not to run it: the difference is −0.0007 on a top-frame leptonic
  quantity, and the analysis's hadronic lab-frame angles are untouched by D.
- **Reuse.** WP1's outputs and `herwigDipoleSummary.py`. **Cost:** none beyond WP1.

### WP3. Is H1's −0.058 a recoil-map artefact or the radiation in the W jet? (question 3)
- **Definition (the step-1 replicas, no new run).**

  E(H1) − E(P0) = [selection: hard-process truth set] + [decay-angle term: shower − hard-process truth set on the
  selected rows] + [response: E − shower truth set].

  The identity telescopes; each term has σ from the 200 shared replicas (`step1_read/results/pb`).

  | | Selection | Decay-angle term | Response | Total |
  |---|---|---|---|---|
  | H1 − P0 | +0.0384 ± 0.0030 | −0.0013 ± 0.0011 | −0.0949 ± 0.0029 | −0.0577 ± 0.0038 |
  | H0 − P0 | +0.0577 ± 0.0032 | +0.0099 ± 0.0009 | −0.0338 ± 0.0026 | +0.0339 ± 0.0039 |

  The response term is taken at the level-(ii) decay angles and contains no decay-angle map. A map enters only
  through the first two terms.
- **Reading of the decay-angle term.**
  - It is H1's emissions minus P0's map and emissions: H1's lab map is the identity on the decay angles, and on the
    selected rows its 84% with the lab angle kept contribute exactly 0 (quick).
  - Bound: |x| + 2σ = 0.0035.
  - It is conditioned on a selection that acts on the level-(ii) angle. The efficiency falls from 0.4 to 0.02 between
    cos²θ(ii) ≈ 0.05 and 0.95, so any per-event angle change gets a positive bias. H0's all-window −0.0072 becomes
    +0.0073 on its selected rows, and P0's −0.0007 becomes +0.0016 (review item 9).
- **Category split (new run).** The same shifts restricted to the LHE ids whose hadronic W decay is untouched by the
  Herwig sample's map, and to the rest:
  - H1: lab angle kept, 84%;
  - H0: cos θ* kept, 97.5%.

  Pairs are the same LHE events in both samples (`pairBenchmark.py --keep-ids`), with the ids from the full WP1
  outputs.
- **Prediction.** Unknown, calibrated by the null.
  - Null of the code: a random split of the same sizes must give equal per-row shifts in both parts within 2σ.
  - [I] If H1's response term is the radiation pattern and hadronisation of the jet, it has the same per-row size in
    both categories. If the 16% with an emission carry most of it, it is the hard emission in W → qq̄.
- **Validation.**
  - Wiring: all ids reproduce step 1's numbers to 10⁻¹².
  - Recombination, per sample, for the truth sets (weighted means): the unrestricted mean equals the row-weighted sum
    of the category means to 10⁻¹². Planted: equal weights must fail.
  - For the fitted sets the recombination is approximate, and its closure is quoted.
- **Reuse.** `pairBenchmark.py` (new `--keep-ids`), `records.shiftWithError`, `submit_study.py`.
- **Cost.** 4 condor jobs (H1, H0 × two categories; 100 replicas), 2 null splits and 1 all-ids wiring job: about
  6–9 core-h.

### WP4. Empty-truth events and aborts (question 4)
- **Definition.**
  - (a) The LHE events lost by H1 (1351: 1304 not in the shower files, of which 4 aborts, and 47 with empty truth)
    and by H0 (416). Their hard-process ρ₀₀
    (lab, hadronic, window and all) against the kept events; bias = kept − all, with σ.
  - (b) Cause: regenerate the t1H1 jobs of two empty-truth events (chunks 6 and 43, events 2252 and 1312) with the
    production seeds, `--guard` (HepMC kept, group area, new name `hd1H1`) and `--full-log` (now also Herwig's
    `LHE.log`). Check the regenerated events against the production files event by event, then read the HepMC
    record of the empty-truth events and the log around the passed-over events.
- **Prediction.**
  - (a) |bias| < 10⁻⁴ (done locally: H1 −2.1 × 10⁻⁶ all, −9.5 × 10⁻⁶ window; H0 < 10⁻⁶).
  - (b) Unknown. Candidates [I]: a top whose last copy has no end vertex in the dipole layout, or a decay done by
    another handler.
- **Validation.** The regenerated events must be identical to the production files (positive control of the seeds).
  `vpolhepmc`'s truth on the regenerated empty event must also be empty (the defect reproduced).
- **Cost.** 2 H1 jobs × about 1.1 h ≈ 2.5 CPU-h; EOS about 3 GB under the new name.

### WP5. Consequences (question 5)
Written from WP1–WP4:
- the reference truth: hard-process angles in the lab helicity frame (`records.loadHP`), unchanged by any map;
- how H0 and H1 enter a systematic: estimator shifts against the hard-process ρ; whether H1's response term is the
  radiation and hadronisation of a hybrid tune;
- a proposal (not a decision) for later Herwig productions.

### Budget
| Item | core-h | Storage |
|---|---|---|
| WP1 + WP2: 13 recoilRead jobs | about 4 | about 1.5 GB NFS (`S`) |
| WP3: category split, nulls, wiring | 6–9 | — |
| WP4: regeneration | 2.5 | about 3 GB EOS (group area) |
| **total** | **about 12–15** | **3 GB EOS, below 2 GB NFS** |

The WP2 generation ladder is not in the budget: it is the user's decision (cost above).

## 2. Results
**Provenance.** Every number of §2.1–2.4 is in the result file **`result_herwigdipole_v2.json`** (`anResults.RESULTS` =
`/uscms_data/d3/srothman/vpolgen/vpolresults/`), except the chunk-6 HepMC counts named at the end of this paragraph.
The current file is **`result_herwigdipole_v4.json`**: v2 unchanged (every entry identical) plus the key `azimuth` of
§2.7, written by `herwigDipoleSummary.py --name herwigdipole_v4 --base result_herwigdipole_v2.json --azimuth ...`
(v2's meta under `meta.base`).
- `analysis/studies/vpol/herwigDipoleSummary.py` wrote it with `--name herwigdipole`, and it was installed under the
  `_v2` name. Its `meta.command` holds the full command (copy in `S/results/summary_run_v2.log`) and names every
  input.
- The first file, `result_herwigdipole.json`, is kept unchanged. All 847 numbers the two files share are identical; v2
  adds the WP4, id and Gram entries.
- The inputs:
  - `recoilRead.py events` outputs: `S/full/rr_*.npz`, from condor `hd_wp12p` and `hd_wp12`, full samples, unweighted.
  - `pairBenchmark.py` outputs: step 1's `step1_read/results/pb/pb_t1H1.json`, `pb_t1H0.json`, and `S/wp3/pb_*/`
    (condor `hd_wp3p`, `hd_wp3`).
  - The category ids `S/wp3/ids_*.npz`, written by `recoilRead.py ids` (the files the runs used are identical to its
    output, 10 of 10).
  - The shower files over xrootd, the regenerated chunk 6 (`hd2H1`, `hd1H1` in the group area), and the hd2H1 Herwig
    log (`S/wp4/LHE-S892600.log`).

  Provenance only, not in the result file: the chunk-6 HepMC counts of §2.1 come from the scratch tool
  `S/tools/wp3_wdecay.py` (output `S/results/hepmc_wdecay.txt`), run on the regenerated HepMC. They are:
  - the step at which `moved()` takes the pairs;
  - the k = 0 lab angle;
  - "94% of the kept 84%".

  The reviewer's independent `review_hdres/tools/check_k1.py` reproduces them (`check_k1.log`). The record dump of the
  empty-truth event is `hepmc_event602254.txt`. These are checks on one chunk, not results the note quotes as numbers.

σ is the per-event standard error. The leptonic W covers all events; the hadronic W the window (200–450 GeV,
|η| < 2.4).

### 2.1 WP1: the maps hold per event
D is H1's map as read from the source (§0): `transformToCMS` of the old W then `transformFromCMS` of the new one, each
the minimal rotation between the beam axis and the W direction with a boost along it.

| Test (full sample) | H1 | template | H0 | P0 | Prediction |
|---|---|---|---|---|---|
| leptonic W follows D (< 10⁻⁵) | 1.0000 | 1.0000 | 0.0000 | 0.0007 | H1, template ≥ 0.999 |
| azimuth relation on D events (< 10⁻⁵ rad) | 0.9999 | 0.9999 | — | — | ≥ 0.99 |
| leptonic W keeps cos θ* | 0.0048 | 0.0025 | 0.9849 | 0.2268 | H0 ≥ 0.98; H1, template < 0.01 |
| hadronic W keeps cos θ* | 0.0069 | 0.0048 | 0.9743 | 0.2289 | H0 ≥ 0.97 |
| hadronic W, level (ii) keeps the lab angle | 0.8398 | 1.0000 | 0.0013 | 0.0031 | H1 0.837 ± 0.01; template ≥ 0.999 |
| floor share (b did not radiate) | 0.3271 | 0.2359 | 0.3325 | 0.2227 | P0's cos θ*-kept share = floor share ± 0.01 |
| floor events: Gram kept (off the floor) | 0.109 (0.003) | 0.024 (0.001) | 0.133 (0.003) | 0.969 (0.006) | — |
| planted D rule keeps cos θ* (leptonic) | — | — | 0.0007 | 0.0010 | < 0.01 |

All predictions pass.

The swap, leptonic W, top frame, ρ₀₀(ii) − ρ₀₀(i):

| Sample | Actual | D rule on own (ii) | D production part (swap) | Against the quick prediction |
|---|---|---|---|---|
| H1 | −0.00937 ± 0.00016 | −0.00937 (difference −6 × 10⁻¹⁰) | −0.00919 ± 0.00016 | consistency check (below) |
| template | −0.00871 ± 0.00017 | −0.00871 (difference −4 × 10⁻¹⁰) | −0.00855 ± 0.00017 | consistency check |
| H0 | −0.00038 ± 0.00003 | −0.02821 ± 0.00028 | −0.00744 ± 0.00015 | quick −0.00816 ± 0.00046: 1.7σ; planted fails |
| P0 | −0.00091 ± 0.00005 | −0.01772 ± 0.00022 | −0.00634 ± 0.00013 | quick −0.00570 ± 0.00042: 1.6σ; planted fails |

- **The swap's pulls.** The quick tenth is a subset of the full sample, so σ of the difference is
  √(σ_quick² − σ_full²).
- **The "D rule on own (ii)" column is a consistency check, not a separate test.** cD and c2 share t_ii and W_ii,
  and the fermion follows D to < 10⁻⁵ in 100% of events, so the 10⁻¹⁰ agreement is implied by the residual.
- **Floor closure.** On its floor events P0 changes the top-frame angle by 0.00000 (leptonic and hadronic); H0 by
  0.00000 on the leptonic side and by −0.00361 ± 0.00022 on the hadronic side. H0's hadronic level (ii) contains the
  W-decay emission (the matrix-element correction and the moves of the angular-ordered W shower) even where the b did
  not radiate. The floor closure tests the top-decay recoil, and for H0's hadronic W that emission sits on top of it.

**The mechanism.** H1's top-frame shift is its dipole map applied to its own recoil. Three independent results
show it:
- the fermion follows D in 100% of events (residual < 10⁻⁵);
- on floor events the record's first W copy is the partition point W^(a) moved by D (§2.2);
- the same map on Pythia's and H0's kinematics gives 70–80% of H1's production part (the swap).

Above the floor the split into production and decay parts follows the model of Herwig's sequence named in §1 WP2.

Where the b did not radiate:
- P0 moves the chain by one Lorentz transformation (Gram kept in 96.9% of its floor events), which leaves the
  top-frame angle unchanged.
- H0 keeps cos θ* (100% of its floor events) but not the Gram matrix (13.3%). Its b side goes to 5.000 GeV against the
  LHE's 4.18 GeV, so it applies a Lorentz transformation and then a boost of the W system along its top-frame
  direction (§0).

Where the b radiated, H0 keeps cos θ* by construction (98.5% overall) and Pythia does not.

**Tilt model.** It holds within 3.1% in every bin with |part| > 0.005, which passes the 10% criterion. Below that the
first-order model is not expected to hold, and it is off by up to 18%: H1 16% (180–300 GeV); template 18% (180–300) and
17% (> 300). The table gives the production part with D maps against the model:

| LHE pT(W_lep) [GeV] | H1 | H1 model | template | template model | tilt rms H1 / template [rad] |
|---|---|---|---|---|---|
| 0–50 | −0.04511 ± 0.00139 | −0.04370 | −0.04042 ± 0.00143 | −0.04127 | 0.427 / 0.408 |
| 50–100 | −0.01847 ± 0.00054 | −0.01870 | −0.01745 ± 0.00056 | −0.01739 | 0.242 / 0.231 |
| 100–180 | −0.00717 ± 0.00025 | −0.00727 | −0.00686 ± 0.00025 | −0.00668 | 0.139 / 0.133 |
| 180–300 | −0.00161 ± 0.00013 | −0.00186 | −0.00148 ± 0.00013 | −0.00175 | 0.066 / 0.063 |
| > 300 | −0.00065 ± 0.00014 | −0.00062 | −0.00048 ± 0.00014 | −0.00056 | 0.036 / 0.034 |
| all | −0.00919 ± 0.00016 | −0.00927 | −0.00855 ± 0.00017 | −0.00860 | 0.173 / 0.166 |

**H1 in the lab frame: its map keeps the polar decay angle of the leptonic W in all 4.0M events and of the hadronic W in
every event of chunk 6; the hadronic 16% are the truth definition.**
- **Leptonic W.** The lab angles are unchanged: ρ₀₀(ii) − ρ₀₀(i) = 0.00000.
- **Hadronic W.** The truth reader (`vpolhepmc` `moved()`) stores the quark pair at the first lineage step k ≥ 1 whose
  momenta add up to the W, else at k = 0. On chunk 6 (the regenerated HepMC, 4003 events; substance review item 1,
  confirmed with `S/tools/wp3_wdecay.py`):
  - the W's end-vertex pair (k = 0) has the LHE lab polar angle in 100% of the 4003 events, so D moves every hadronic
    decay of the chunk; on the full sample this is not measured, because the records hold level (ii) at k = 1;
  - `moved()` takes k = 1 for the hadronic W's quarks in 4003 of 4003 events. That is the pair after the first
    branching of the W decay's own shower, with the gluon summed into its emitter (the decay shower conserves the
    pair's momentum). The leptonic W's pair is taken at k = 0 in 4003 of 4003;
  - "lab angle changed" is, event by event, "k = 1 differs from k = 0": the 16% in which that first emission turned
    the pair in the W rest frame. 94% of the kept 84% carry an emission too; there it kept the direction.
  - The size of the change in the 16%: |Δθ_lab| median 0.096 rad, 90% quantile 0.45, 99% 1.24, maximum 2.86.
- H1's hadronic lab shift, −0.00786 ± 0.00023, is therefore the first W-decay emission seen by the truth definition,
  not a recoil map.
- H0's hadronic lab shift, −0.00739 ± 0.00020, comes from its Λ map (lab angle kept in 0.13%).
- **The top's (b, W) pair** at the decay is taken at k = 0 in 4357 and at k = 1 in 3649 of 8006 tops of the same
  chunk.
  - This does not affect any top-frame ρ₀₀ of P0, H0 or H1: cos θ* uses the last top, the last W copy and the W's
    fermions, never the (b, W) pair at the decay.
  - It fixes what the record's first W copy (`th_d2`, `tl_d2`, role "W at the decay") is in H1: the W after the first
    branching of the top decay's shower (k = 1) or the end-vertex W (k = 0). Only the WP2 partition check uses that
    copy, and on floor events it matches W^(a) in 100%.
  - P0's (b, W) are the top's daughters (Pythia's own definition) and do not go through `moved()`.
- The template records (old converter) store the end-vertex quarks (k = 0), so their hadronic W follows D in 100%.

**cos φ.** The dilepton-like cos φ of the record (lepton and down-type quark, top frames, (ii) − (i)) changes by:
- H1 +0.00104 ± 0.00011;
- template +0.00049 ± 0.00011;
- H0 +0.00225 ± 0.00011;
- P0 +0.00030 ± 0.00003.

H0 is the outlier here, as in the ATLAS figure, but the observable and phase space differ, so no link is claimed.

### 2.2 WP2: the template-vs-H1 difference lies in the production shower's top recoil
**Dropped (user rule, 2026-12-17)**: the template comparison and the settings ladder, as in WP2 above; only H1's own
numbers of this section are still used (`make_herwigdipole.py`).

- **Partition check** (floor events, first W copy against W^(a) rescaled): D passes in 1.0000 for H1 and the
  template; the planted B passes in 0.0001. Passes.
- **The reshuffle is negligible.** Decay part on floor events: H1 −0.00000, template +0.00002 (|x| < 10⁻⁴).
- **Stage.** H1 against template:
  - production part −0.00919 ± 0.00016 against −0.00855 ± 0.00017, difference −0.00064 ± 0.00023;
  - decay part −0.00018 ± 0.00004 against −0.00016 ± 0.00004.

  The whole difference sits in the production part.
- **Level (i) is the same.** ρ₀₀(i) is 0.6954 ± 0.0007 (H1) against 0.6968 ± 0.0007 (template), 1.4σ; m_t 172.62
  and m_W 80.28 GeV in both. The quick-sample difference (0.6960 against 0.7065) was a fluctuation of the quick
  template subset.
- **Fold.** H1 reweighted to the template's distribution:

  | Fold | Result | Against the template's −0.00871 ± 0.00017 |
  |---|---|---|
  | (pT, tilt) | −0.00877 ± 0.00015 | 0.2σ |
  | (pT, cos²θ*(i)) | −0.00945 ± 0.00016 | 3.2σ: expected, level (i) is the same in both, so this fold cannot move H1 |
  | (pT, tilt, cos²θ*(i)) | −0.00893 ± 0.00015 | 0.9σ: the card's criterion (within 2σ), passes |

  The reverse fold (template onto H1's (pT, tilt)) gives −0.00932 ± 0.00018 against H1's −0.00937.

**Answer to Q2.** The difference, −0.00066 ± 0.00023, is a 2.8σ effect. It lies in the distribution of the
production shower's top recoil:
- H1's tilt rms is 4–5% larger than the template's in every pT(W_lep) bin;
- H1's top recoil median is 35.6 GeV against 33.6.

It is not the b mass or the reshuffle (decay parts equal, floor decay parts < 10⁻⁴). Both samples follow the same D
in 100% of events and have the same level (i), so the closure of the tilt fold is close to what D implies. It locates
the difference; it does not test D further.

[I] The cause is one of the production-shower settings that differ: `MaxPtIsMuF` and `RestrictPhasespace` on the
dipole handler, α_s and tune, four against five flavours. Only a generation ladder separates them. It is not run
(decided by the lead; it goes to the next-step ideas).

### 2.3 WP3: the decomposition of H1's −0.058
Terms of ρ₀₀ against P0 on the same LHE ids (σ from the replicas: 200 for the step-1 rows, 100 for the category runs):

| Run | Jets | Selection | Decay-angle term | Response | Total |
|---|---|---|---|---|---|
| H1, all (step 1) | 837 223 | +0.0384 ± 0.0030 | −0.0013 ± 0.0011 | −0.0949 ± 0.0029 | −0.0577 ± 0.0038 |
| H1, lab angle kept at (ii) | 702 810 | +0.0663 ± 0.0035 | −0.0012 ± 0.0004 | −0.1034 ± 0.0032 | −0.0384 ± 0.0043 |
| H1, lab angle changed at (ii) | 134 135 | −0.0989 ± 0.0066 | −0.0014 ± 0.0062 | −0.0517 ± 0.0058 | −0.1520 ± 0.0086 |
| H1, random part A (null) | 703 068 | +0.0391 ± 0.0033 | −0.0018 ± 0.0012 | −0.0944 ± 0.0031 | −0.0571 ± 0.0042 |
| H1, random part B (null) | 133 877 | +0.0349 ± 0.0075 | +0.0018 ± 0.0031 | −0.0966 ± 0.0067 | −0.0599 ± 0.0095 |
| H0, all (step 1) | 837 223 | +0.0577 ± 0.0032 | +0.0099 ± 0.0009 | −0.0338 ± 0.0026 | +0.0339 ± 0.0039 |
| H0, cos θ* kept | 815 476 | +0.0702 ± 0.0030 | +0.0088 ± 0.0006 | −0.0341 ± 0.0026 | +0.0449 ± 0.0034 |
| H0, cos θ* changed | 21 675 | −0.4856 ± 0.0218 | +0.0508 ± 0.0222 | +0.0669 ± 0.0269 | −0.3679 ± 0.0304 |

Checks:
- **Wiring.** With all H1 ids (`hd_wp3p`), every shift and all 200 replicas of 90 set × parameter entries equal step
  1's exactly (largest difference 0). The 278 nominal rows that step 1 dropped as events lost by H1 are excluded by
  the ids instead. This check cannot see a wrong mapping, because the set of all ids is the same for any mapping.
- **Id mapping, a check that can fail** (result file `idCheck`). On chunk 6 the kept and changed ids equal
  600000 + `lheIndex` of the shower file's row (3347 of 3347 and 656 of 656). The row-based `event` would have put 9.4%
  of the kept ids and 47% of the changed ids wrong. `event` and `lheId` differ in 43.8% of H1's tt rows and 18.0% of
  H0's.
- **Null passes.** The random parts agree in every term (totals −0.0571 and −0.0599, 0.3σ apart in quadrature) and
  with the whole sample.
- **Recombination.** The jet-fraction-weighted sum of the parts against the whole:

  | Split | Selection | Decay-angle term | Response | Total |
  |---|---|---|---|---|
  | H1 kept + changed | +0.0398 / +0.0384 | −0.00127 / −0.00127 | −0.0951 / −0.0949 | −0.0566 / −0.0577 |
  | H1 random parts | +0.0385 / +0.0384 | −0.00127 / −0.00127 | −0.0948 / −0.0949 | −0.0576 / −0.0577 |
  | H0 kept + changed | +0.0558 / +0.0577 | +0.00989 / +0.00994 | −0.0315 / −0.0338 | +0.0342 / +0.0339 |

  The planted equal weights fail: H1 total −0.0952, 10σ off. The card's exact (10⁻¹²) recombination of the truth
  sets does not apply: the truth sets are fitted with the response like the other sets, so every recombination is
  approximate, and the closures above are quoted instead.

**Answer to Q3.** H1's −0.058 is not a recoil-map artefact.
- **H1's map adds nothing to the decay-angle term through θ.** D keeps the hadronic lab polar angle (every event of
  chunk 6, §2.1). H1's side of the term is its first W-decay emission in the 16% where it turned the pair. In the kept
  84% H1's cos θ is unchanged, so its side of a cos²θ moment is exactly 0, and the term there, −0.0012 ± 0.0004, is
  P0's map.
  - The fitted term does pick up D's azimuth turn, through the response of the five-parameter fit (§2.7): the turn
    adds +0.0020 ± 0.0003 to H1's side (the turn undone and refitted). The selection term carries the turn with the
    opposite sign (−0.0020 ± 0.0002, model ± 0.0003), and the two cancel (−0.0001 ± 0.0003, model ± 0.0003).
- **The shift is selection (+0.038) plus response (−0.095).** The response holds the W jet's radiation beyond the
  first emission, and its hadronisation. Per row it is −0.103 ± 0.003 in the kept 84% against −0.052 ± 0.006 in the
  changed 16%, so it is not carried by the decays whose first emission turned the pair.
- **What the split separates.** It separates the decays whose first W-decay emission turned the pair from the rest,
  not radiating decays from non-radiating ones (94% of the kept 84% radiate). It therefore cannot separate W-decay
  radiation from hadronisation.
  - [I] The stage samples (`result_deltaresp_stageFSR.json`, `stageHad`) may answer that. Test: read their H1-like
    stage shifts.
- **The selection terms flip sign between categories** (+0.066 and −0.099). The category is defined on H1's own
  level-(ii) outcome, which depends on the hard-process angle, so the per-category selection terms are conditional.
  Only their recombined sum is meaningful.
- **H0's decay-angle term** is its Λ map in the lab frame (lab angle kept in 0.13%). It is at full size in the
  cos θ*-kept 97.5% (+0.0088 ± 0.0006).

### 2.4 WP4: the lost and empty-truth events of H1 are Herwig failures, random, and harmless for ρ
- **Bias (a).** Kept minus all, hard-process ρ₀₀ (lab, hadronic W), with σ = (n_lost/N) σ(mean of the lost):

  | Sample | Lost / LHE | All events | Window | Bound \|x\| + 2σ (all / window) |
  |---|---|---|---|---|
  | H1 | 1351 / 3 998 419 | (−0.2 ± 1.3) × 10⁻⁵ | (−1.0 ± 1.6) × 10⁻⁵ | 2.8 × 10⁻⁵ / 4.1 × 10⁻⁵ |
  | H0 | 416 / 3 998 419 | (+0.1 ± 0.7) × 10⁻⁵ | (−0.0 ± 0.9) × 10⁻⁵ | 1.5 × 10⁻⁵ / 1.8 × 10⁻⁵ |

  The card's criterion (< 10⁻⁴) passes. H1's 1351 lost events are 1304 not in the shower files (1300 passed over and 4
  aborts) and 47 with empty truth.
- **Positive control** (`identity`). The full-chunk regeneration of chunk 6 with the production seed (`hd2H1`,
  `--guard --full-log`) is event-by-event identical to production: 4004 of 4004 events, the same `lheIndex`, the same
  empty-truth event.
  - A regeneration with `--nevents 2300` (`hd1H1`) gives 0 of 2299 identical events, and different passed-over
    indices (963 against production's 1830 and 2236). The truncated file changes the stream from the first event.
  - [I] The mechanism is Herwig's LHE reader initialisation, which depends on the file. Consequence: regenerate whole
    chunks only.
- **Passed-over events** (`herwigLog`). The run's exception summary is 2 event errors (each event is discarded) and 1
  run error (the normal end of the LHE file, "More events requested than available"). The two event errors are
  "Too many tries … to generate decay of" D_s0(2590)+ and D_s0(2590)− in `HwDecayHandler::performDecay` (the log's
  tokens carry the particle numbers, 1190 and 850). They are hadron-decay failures in hadronisation, and which LHE
  event they hit depends on the random stream (`hd1H1` hit another one).
  - [I] H1 passes over about 3 times more events than H0 (1304 against 416 missing from the shower files, aborts
    included) because the dipole tune's cluster parameters make this near-threshold charm state more often. Test:
    the exception counts of H0 and H1 logs on the same chunk.
- **Empty-truth events** (`hepmc_event602254.txt`; production row 2252 of chunk 6 = LHE index 2254). The HepMC record
  of this event is broken:
  - the hard-process tops and Ws are written as final-state particles (status 1, no end vertex), with the LHE
    energies exactly (389.71, 372.34, 345.61, 284.82 GeV);
  - their decay products are showered in separate chains that are not linked to them;
  - the final state therefore counts the tops and Ws twice: Σ E of the status-1 particles is 14 992.5 GeV against
    13 600.
  - Neither truth reader (`vpolhepmc`, nor the independent `hepmcTruth.py`) finds a top with a decay, hence the
    empty truth.
  - The shower file flags the event: its particle list holds the two tops, and `momImbalance` is 762.05 GeV, the sum
    of the two top energies. In vpolhepmc's in-memory event the Ws are not final; in the written HepMC file they
    are.
- **Over the full samples** (`imbalance`), `momImbalance` > 1 GeV and the empty truth coincide exactly:
  - H1: 47 events in each, the same 47, in 46 chunks; imbalance 527–3731 GeV;
  - H0: 0 in each.
  - The 47 events are dropped from every tt-joined record (pilot_shower.md), so no result so far uses them.
  - Any particle-level use without the tt join must drop `momImbalance` > 1 GeV.
  - [I] The cause is in Herwig's dipole event record (the hard tops not linked to their decays). It is a draft
    question for the Herwig authors, not sent.
- **The 4 aborts** (core dumps in chunks 364, 602, 698, 989; pilot_shower.md) were not regenerated. One event each,
  random; their bias is inside (a).

### 2.5 WP5: consequences (proposals; the decisions are the user's)
1. **Reference truth.** The hard-process (LHE) angles in the lab helicity frame are the only reference that neither
   a generator's map nor its truth definition touches. Level (ii) is not a common reference, for two reasons.
   - **The maps differ:**
     - H1 keeps the lab angle of the leptonic W in all 4.0M events and of the hadronic W in every event of chunk 6
       (4003 events), and changes the top-frame angle (−0.009 leptonic);
     - H0 keeps the top-frame angle (97–98%) and changes the lab one;
     - P0 keeps neither, except on its floor events.
   - **The definitions differ** for the hadronic W:
     - H1's level (ii) is the quark pair after the first branching of the W decay's own shower;
     - H0's includes the matrix-element correction (note, `sec_samples.tex`);
     - P0's is the pair before its W-decay shower.

   Proposal: quote shower-model shifts against the hard-process truth, as step 1 does, and never as level (ii) minus
   level (i) of each sample.
2. **H1 and H0 in a systematic.** The decay-angle terms are small:
   - H1 −0.0013 ± 0.0011 (|x| + 2σ = 0.0035): its first W-decay emission minus P0's map;
   - H0 +0.0099 ± 0.0009: its Λ map in the lab frame, minus P0's.

   A map that changes the lab angle also enters the selection term, because the selection efficiency depends on the
   level-(ii) angle (point 3). For H1, D keeps the lab polar angle θ but turns the decay azimuth in our helicity frame
   by −Δφ_W (the azimuth relation of §2.1).
   - The selection also depends on the decay azimuth at fixed θ: ε ∝ 1 + 0.15 sgn(cos θ) cos φ − 0.05 cos 2φ (§2.7).
     H1's turn therefore enters its selection term, by −0.0020 ± 0.0002 (model ± 0.0003) in ρ₀₀, and its
     decay-angle term, by +0.0020 ± 0.0003; the sum is −0.0001 ± 0.0003 (model ± 0.0003). In Re D the turn moves the
     selection side by −0.011 and the decay-angle side by +0.008. Two thirds of the selection side come from decays
     whose W crossed η = 0, where the turn includes the frame's π (§2.7).
   - The azimuth dependence of the selection is itself a large effect on the azimuthal parameters of the selected
     rows (Re D +0.21 in H1, +0.25 in P0) and differs between the showers in ρ₀₀ (+0.013 against +0.003, §2.7).
     Every shower comparison on the selected rows contains it.
   - For H0 the map's selection part is not measured.

   Proposal: keep H0 and H1 as two shower-model alternatives to P0, with each shift taken against the hard-process
   truth on the same LHE events. Each shift then contains that generator's map, through the decay-angle and the
   selection terms, so no separate recoil-scheme systematic is needed for the hadronic lab-frame analysis.
   - [I] Envelope or independent variations depends on how the systematic model treats shower alternatives, which is
     a decision for the systematics section.
   - The top-frame leptonic quantities are the exception: there the dipole map alone moves ρ₀₀ by −0.009, so any use
     of them needs the recoil scheme as a variation.
3. **Selection on post-shower angles** (design review item 9). The selection efficiency falls from 0.4 to 0.02 across
   cos²θ(ii), so any per-event angle change gets a positive bias on selected rows (H0 −0.0072 all-window becomes
   +0.0073 selected). Decay-angle effects must be quoted on the same LHE events with the same selection, as the WP3
   terms are.
4. **Empty-truth events.** Every particle-level use without the tt join must drop `momImbalance` > 1 GeV. The tt join
   already does so (47 events, 1.2 × 10⁻⁵). Proposal, unchanged from pilot_shower.md: `vpolio.ttRecords` reports the
   events it drops for having no l+jets truth.
5. **Herwig settings for later productions.**
   - Keep the dipole tune's b constituent mass.
   - The WP2 generation ladder is not run (lead's decision; next-step ideas).
   - Keep `--full-log` (it now returns Herwig's run log) for any regeneration, and regenerate whole chunks only.
   - Draft question for the Herwig authors, for the user, not sent: in 1.2 × 10⁻⁵ of dipole-shower events with top
     decays, the HepMC record lists the hard tops and Ws as final-state particles, with their decay products in
     unlinked chains, so the final state double-counts 1.39 TeV (event 602254 of chunk 6, seed 892600, Herwig 7.3.0 /
     ThePEG 2.3.0, `DipoleShowerFourFlavours.in`). Is this a known event-record issue of the dipole shower's decay
     handling?

### 2.6 Replacement wording for the note (for the writer; I do not edit `notes/`)
Numbers are from `result_herwigdipole_v4.json` (v2 plus §2.7); the macros are the writer's.

**`sec_observables.tex`, lines 268–276.** Replace from "\paragraph{The recoil maps of Herwig (provisional).}" up to
"Pythia keeps neither exactly." with:

> \paragraph{The recoil maps of Herwig.} Each Herwig shower moves the $W$ decay products with a recoil map that keeps
> the hard-process polar decay angle exactly in one frame, and the frame differs:
> \begin{itemize}
> \item the angular-ordered shower (H0) keeps it in the top rest frame (98.5\% of the leptonic and 97.4\% of the
> hadronic $W$ in the mass window; the others radiate in the decay);
> \item the dipole shower (H1) keeps it in the laboratory helicity frame, while the decay azimuth in our convention
> turns by $-\Delta\phi_W$, the change of the $W$'s azimuth: the leptonic $W$ in all of 4.0M events
> (residual below $10^{-5}$), the hadronic $W$ in all 4003 events of a regenerated chunk (polar angle of the pair at
> the $W$ decay vertex).
> \end{itemize}
> Pythia keeps neither exactly. The level-(ii) truth of the hadronic $W$ also differs by definition. For H1 it is the
> quark pair after the first branching of the $W$ decay's own shower, which turns the pair in the $W$ rest frame in
> 16\% of the decays. For H0 it includes the matrix-element correction. For Pythia it is the pair before its
> $W$-decay shower.

In the sentences after it, the H0 part ("the few $W$ in which H0 radiates in the decay carry the rest") stays. Any
sentence that attributes H1's hadronic change to "where it radiates in its decay" is replaced by: "H1's hadronic change
in the laboratory frame is its first $W$-decay emission as seen by the truth definition, not its recoil map".

**`sec_observables.tex`, the failed prediction (about line 294).** Replace "The two hard processes use different $b$
masses (…); whether this is the cause is not tested." with:

> The $b$ mass is not the cause: the decay parts of the two samples are equal, and the constituent reshuffle changes
> the top-frame $\rho_{00}$ by less than $10^{-4}$. The difference lies in the production shower's recoil of the top.
> Reweighted to the round-four sample's distribution of $p_T(W_\ell)$, production tilt and level-(i) angle, the H1
> change is $-0.00893\pm0.00015$, against $-0.00871\pm0.00017$. Which setting of the two dipole configurations widens
> the tilt is not tested.

**`app_issues.tex`, HW13.** Proposed status "explained" (the lead decides). Replacement:

> \iss{HW13}{Each Herwig shower keeps the polar decay angle in its own frame.}{explained}
> \Sy H0 keeps the hard-process polar decay angle of the $W$ exactly in the top rest frame, H1 in the laboratory
> helicity frame (where its decay azimuth turns by $-\Delta\phi_W$).
> \Ev H1: the leptonic decay follows the dipole map in all of 4.0M events, and the hadronic $W$'s end-vertex pair keeps
> the LHE laboratory angle in all events of a regenerated chunk; its top-frame change is the map applied to its own
> recoil (the same map on Pythia's and H0's kinematics gives 70--80\% of it). H0 keeps the top-frame angle in 98.5\%
> (leptonic) and 97.4\% (hadronic, window). The level-(ii) truth of H1's hadronic $W$ is the pair after the first
> branching of its own shower, which turns it in 16\% of the decays. In the estimator shift H1 $-$ P0 the decay-angle
> term is $-0.0013\pm0.0011$: H1's map adds nothing to it through the polar angle; through the azimuth turn it moves
> the decay-angle side by $+0.0020\pm0.0003$ and the selection side by $-0.0020\pm0.0002$ (model $\pm0.0003$), which cancel. The shift is
> selection $+0.038$ and response $-0.095$.
> \Ca the recoil maps of the two showers in the top decay. The angular-ordered shower gives the recoil perpendicular to
> the $W$ direction in the top rest frame to the $b$ and the parallel component to the $W$; the dipole shower absorbs
> the recoil of a decay-dipole splitting by a Lorentz transformation of all decay products except the
> emitter~\cite{Cormier:2018tog}, which keeps the polar decay angle in the laboratory helicity frame (shown per event
> here, and our reading of the source code, HW12).
> \Co a level-(ii) truth carries the generator's recoil map and its own definition; shifts are quoted against the hard
> process. H1 $-$ H0 $\approx0$ in the laboratory frame is a cancellation.

### 2.7 The two azimuth inferences of §2.3 and §2.5 (method card, written before the runs)
Lead's request after the results review: test whether H1's map reaches (a) its selection and (b) the fitted
decay-angle term through the turn of the decay azimuth, within ≤ 5 core-h. Results: `result_herwigdipole_v4.json`.

Frame: the lab helicity frame of the analysis (`spin.helicityAnglesP4`, x toward the beam). In it D keeps the polar
angle θ and turns the azimuth φ by −Δφ_W, plus π where p_z(W) changes sign (§2.1).

**(a) Does the selection depend on the decay azimuth at fixed θ?**
- *Definition.* Denominator: the LHE events with a shower event (`lheTruth.join`) whose hadronic W is in the
  measurement window (hard-process p_T in `PT_RANGE`, |η| < 2.4). Numerator: those with a row of
  `pairBenchmark.baseSelection` on `records.withVariantsOne(sample, hp=True)`. The efficiency ε is binned in cells of
  hard-process p_T (edges 200, 250, 300, 350, 450 GeV) × cos²θ (10 equal bins) × φ (16 equal bins), all hard-process
  lab helicity angles. Per sample (t1H1, t1P0):
  - flatness: χ² of ε(φ) against the cell's φ-average, binomial errors, summed over the 40 (p_T, cos²θ) cells
    (600 degrees of freedom);
  - the relative modulation: the Fourier amplitudes a_m, b_m (m = 1, 2) of ε(φ)/ε̄ per cell, averaged over the cells
    with inverse-variance weights;
  - the φ part of the selection term: the shift of the five parameters fitted to the hard-process harmonics of the
    selected rows (`records.shiftWithError`, response of the same rows, 100 paired replicas) when each row is weighted
    by ε̄/ε_F(φ) of its cell, where ε_F is the m ≤ 4 Fourier fit of the 16 bins (the l = 2 harmonics couple to weight
    harmonics up to m = 4). H1's minus P0's φ part is the contribution of the azimuth dependence of the efficiency to
    the WP3 selection term.
- *Prediction.* The selection acts on θ (containment, mass window) and on the b direction (b outside the jet,
  ΔR(b, W) > 0.8). The b's azimuth about the W axis is not tied to the beam-defined x axis at leading order, so ε(φ) is
  flat: χ²/ndf ≈ 1, |a_m|, |b_m| < 0.01, and |φ part of ρ₀₀| < 0.002 in each sample, H1 − P0 within 2σ of 0. If ε
  depends on φ, the turn reaches H1's selection, with a size bounded by H1 − P0 of the φ part. [I] for the reasoning;
  the run settles it.
- *Validation.* Plant: a selected row is dropped with probability 0.1 (1 + cos 2φ)/2 (seed fixed), which multiplies ε
  by 0.95 (1 − 0.0526 cos 2φ). The test must recover a₂ − a₂(unplanted) = −0.053 within 2σ, and the flattened fit of
  the planted sample must equal that of the unplanted one within 2σ (the reweighting removes what it measures).

**(b) Does the fitted five-parameter term pick up the turn?**
- *Definition.* H1's own side of the decay-angle term on the kept rows: the five parameters fitted to the shower
  harmonics minus those fitted to the hard-process harmonics, on the same selected H1 rows with lab angle kept
  (`ids_t1H1_kept.npz`), one response for both (the hard-process harmonics of these rows, rGen as in pairBenchmark),
  100 paired replicas. Also the moment value −5 Δ⟨cos²θ⟩ and the fraction of rows whose φ turned by more than π/2.
- *Prediction.* On these rows θ is unchanged (|Δcos θ| < 10⁻⁵ by the category), so the moment is 0 to 10⁻⁴. The fitted
  ρ₀₀ can move only through response correlations between the azimuthal harmonics and ρ₀₀; with a φ-flat selection
  (a) they vanish, so |Δρ₀₀| < 5 × 10⁻⁴, against the term's bound of 0.0035. The azimuthal parameters (Re D, Im D,
  Re/Im ρ₊₋) do move (the turn is seen); for D, sign-flipped by the π turns, by about −2 × (the π fraction) × its value.
- *Validation.*
  - Null: shower angles replaced by the hard-process ones give 0 in every parameter exactly.
  - Plant 1, θ: cos θ(shower) scaled by 0.998 on every row. The moment gives −5 Δ⟨cos²θ⟩ (a few 10⁻³); the fitted ρ₀₀ must
    agree with it within 30% (the response's acceptance correction) and be > 5σ from 0.
  - Plant 2, φ: a constant rotation φ → φ + π/4 for every row. With a φ-symmetric response Re/Im ρ₊₋ rotate by π/2 and
    Re/Im D by π/4; the ρ₀₀ change measures the largest leak the azimuthal harmonics can cause.
- *Reuse.* `records.shiftWithError`, `records.withVariantsOne`, `pairBenchmark.harmonics`, `pairBenchmark.baseSelection`,
  `recoilMaps.cellIndex`; new: the Fourier fit of ε(φ) in `recoilMaps` with a known-answer test; a study script
  `azimuthTests.py` (condor), its outputs folded into the summary by `herwigDipoleSummary.py --azimuth`.
- *Cost.* Quick-tenth pilot locally (minutes); full: (a) 2 samples × (nominal, planted), (b) 1 job with its checks;
  about 2–3 core-h.

**Changes after the quick pilot, before the full runs.** The quick tenth (`S/azq/`, local) failed three predictions of
the card, and showed that the card's binning could not see the main effect:
- *ε is not flat in φ.* In cells of cos²θ the χ² was 882/600, with a₂ = −0.047 ± 0.004. In cells of the signed cos θ
  a much larger term appears, a₁ · sgn(cos θ) = +0.14 ± 0.004 (ε ∝ 1 + 0.14 sgn(cos θ) cos φ, the shape of the
  sin 2θ cos φ harmonic). It cancels within a cos²θ cell, which mixes both signs of cos θ. The selection keeps
  q ↔ q̄ symmetry (ε(θ, φ) = ε(π − θ, φ + π)), so the odd-m amplitudes are averaged with the sign of cos θ.
- *The fitted term picks up the turn.* On H1's kept rows the moment is 5 × 10⁻⁹, but the fitted shower − hard-process
  ρ₀₀ is +0.0031 ± 0.0008 (predicted |x| < 5 × 10⁻⁴).
- *The θ plant is 2.9 times the moment* (fit +0.0094 against moment +0.0033; predicted within 30%). The response is
  built on the selected rows, where ε falls by 20 across cos²θ, so a change of ⟨cos²θ⟩ there means a larger change of
  ρ₀₀. The plant still shows that the test sees a ρ₀₀ change (11σ); the 30% criterion was wrong, not the fit.
- *The rotation plant is not a rotation* (Re D −0.137, Im D −0.279, ρ₀₀ −0.033, against a rotation of Re D = 0.078 by
  π/4). The response couples the azimuthal harmonics to ρ₀₀ through the azimuth dependence of the selection.

Design changes (route, not scope):
- ε is measured in cells of p_T (200, 300, 450 GeV) × |η| (0, 0.6, 1.2, 1.8, 2.4; refined near 0 after review item
  17, §2.7.1) × signed cos θ (10 bins), 80 cells,
  against the level-(ii) angles of every window event (`recoilRead.py events` output: cLab2 and φ + dphiLab, slimmed
  to `S/az/rr_slim_*.npz`), which the selection sees; against the hard-process angles as well. Wiring checks: the
  hard-process cos θ of the events output equals the LHE one (10⁻⁴), and the level-(ii) angles of the selected rows
  equal the records' (10⁻⁴ in cos θ, 10⁻³ rad in φ); both raise if not.
- The weights use the m ≤ 2 fit; a cell whose fit falls below a quarter of its mean, or has no fit, is taken as flat
  (counted in the output).
- The plant acts on φ(ii).
- The turn is undone explicitly, as App. G of the note states: φ(ii) + Δφ_W, plus π where p_z(W) changed sign
  (`dphiPred − dphiLab` of the events output). Check: on the kept rows the undone azimuth equals the hard-process one
  (quick: all rows within 1.2 × 10⁻⁵ rad).
  - (a) **turn part of the selection**: the hard-process truth set of the selected rows as they are, minus the same
    rows weighted by ε(φ(ii) + undo)/ε(φ(ii)) (as if the selection had seen the azimuth without the turn): actual −
    undone, the sign of `azimuthTests.py` (`fitShift` with `wNom` the undo weights);
  - (b) **turn effect on the decay-angle side**: the shower truth set refitted with the turn undone, on all selected
    rows, against the actual one.
- (b) mechanism check: the shower − hard-process shift on the kept rows with the azimuth dependence of ε weighted out
  (c₀/ε(φ(ii)) on both fits). If the leak comes through the selection, it vanishes.

Revised predictions for the full runs, from the mechanism; the quick values are not the predictions' evidence:
- (a) The turn part of the selection is nonzero, of order 10⁻³ (the turn is small in 95% of rows, |Δφ| < 0.5 rad, and
  3% turn by π).
- (b) The turn effect on the decay-angle side has the opposite sign and the same size within 2σ. The two act on the
  same rows through the same ε(φ(ii)), so their sum (the shower truth set) moves only through the rotated azimuthal
  parameters, which is small.
- The mechanism check gives |Δρ₀₀| < 2σ.
- H1's turn part enters its selection term (+0.0384 ± 0.0030) and decay-angle term (−0.0013 ± 0.0011); neither the
  Q3 answer nor the WP3 totals change.

#### 2.7.1 Results (full samples; `result_herwigdipole_v4.json`, key `azimuth`)
**Runs.**
- Condor `hd_azp1` (pilot, inspected: 190 s, 2.5 GB, outputs complete) and `hd_az` (4 jobs) used the |η| cells
  0, 0.6, 1.2, 1.8, 2.4; their outputs are `result_herwigdipole_v3.json`, kept.
- Review item 17 showed that these cells are too coarse near η = 0. The rerun `hd_az2` (4 jobs, 170–840 s, 2.8 GB)
  uses 0, 0.1, 0.2, 0.3, 0.45, 0.6, 1.2, 1.8, 2.4. It reports the turn part with these cells, with finer ones
  (0, 0.05, …, 0.9, …) and with the old coarse ones, and adds the plant's paired criterion (review item 18).
- Cost of all azimuth runs: 1.3 core-h.

**Result file.** `herwigDipoleSummary.py --base result_herwigdipole_v2.json --azimuth ...` wrote
`result_herwigdipole_v4.json` = v2 (every entry identical) plus `azimuth` from `S/condor/hd_az2/<job>/az_*.json`.

**Uncertainties.** σ is from 100 paired replicas. The model σ of the turn part is the larger of two things: the spread
over 20 draws of the efficiency fit's coefficients, and the change between the cell choices.

**(a) The selection depends on the decay azimuth at fixed θ.** The relative amplitudes of ε(φ(ii)), averaged over the
160 (p_T, |η|, cos θ) cells:

| Sample | a₁ · sgn(cos θ) | a₂ | other m ≤ 4 | χ²/ndf against flat |
|---|---|---|---|---|
| H1 | +0.1493 ± 0.0013 | −0.0511 ± 0.0013 | ≤ 0.006 | 41 674 / 2400 |
| P0 | +0.1411 ± 0.0012 | −0.0447 ± 0.0012 | ≤ 0.008 | 44 345 / 2400 |

- Against the hard-process angles the amplitudes are 4% smaller in H1 (a₁ +0.1430) and 1% smaller in P0: the
  selection follows the level-(ii) azimuth.
- The prediction (flat, |a_m| < 0.01) fails. The premise of the §2.5 inference was wrong: the selection depends on the
  decay azimuth, mostly through ε ∝ 1 + 0.15 sgn(cos θ) cos φ. The x axis points toward the beam on the W's side, so
  this term favours decays whose forward quark (cos θ > 0) leans toward that beam, i.e. toward larger |η|.
- By the z → −z symmetry of the selection, a₁ vanishes at η = 0 (reviewer's measurement on the quick tenth: +0.03 at
  |η| < 0.2, rising to +0.25 at 1.8–2.4). a₂ does not.

**The turn and the frame.** Where p_z(W) changes sign, our x axis (toward the beam on the W's side) and y flip, so φ
jumps by π although D barely moves the decay. The π belongs to the frame, not to a rotation by D.
- The counterfactual of the turn part is the W at its level-(ii) direction with the decay at the hard-process azimuth
  *in our frame*: a map that keeps our helicity azimuth.
- For a decay that crossed η = 0 this is a physically different decay. Its forward quark leans toward the other
  beam, which is the configuration the selection disfavours at |η| > 0. So the π rows enter, with the a₁ of their own
  |η|.
- The model's cells are in the hard-process p_T and |η|. For rows that crossed η = 0, the level-(ii) |η| differs.
  [I] This mismatch is small next to the cell width. Test: cells in the level-(ii) W kinematics, which the events
  output does not hold.

**Turn part (H1).** The selected rows weighted as if the map had kept our azimuth, ε(φ(ii) + undo)/ε(φ(ii)):

| Rows | ρ₀₀ | Re ρ₊₋ | Re D |
|---|---|---|---|
| all selected (767 241) | −0.00203 ± 0.00020 (model ± 0.0003) | +0.00229 ± 0.00004 | −0.0112 ± 0.0002 (model ± 0.004) |
| same, finer \|η\| cells | −0.00202 ± 0.00024 | +0.00231 | −0.0120 |
| same, the v3 coarse cells | −0.00230 ± 0.00021 | +0.00231 | −0.0152 |
| lab angle kept (643 772) | −0.00218 ± 0.00018 | +0.00239 ± 0.00005 | −0.0116 ± 0.0002 |
| kept, azimuth change < π/2 | −0.00072 ± 0.00014 | +0.00205 ± 0.00004 | −0.0033 ± 0.0001 |

- The fine and finer cells agree (−0.00203, −0.00202). The coarse ones give 0.0003 more, which is the model σ quoted.
  The coefficient draws give ± 0.00007.
- On the quick tenth the change from coarse to fine cells was larger (−0.0023 to −0.0013, reviewer). Its sparse fine
  cells are noisy; the full sample settles it.
- The 3.1% of kept rows whose azimuth changed by more than π/2 (the p_z flips) carry 2/3 of the ρ₀₀ part.
- Prediction (nonzero, order 10⁻³) met.
- P0's run of the same weight (+0.0010 ± 0.0002) applies a change P0 does not make; it is not a P0 result.

**The φ part of the selection** (rows weighted to ε flat in φ(ii)):
- It is large in the azimuthal parameters: Re D +0.212 (H1) and +0.252 (P0), Re ρ₊₋ −0.040 and −0.036.
- In ρ₀₀ it is +0.0130 ± 0.0008 (H1) and +0.0032 ± 0.0009 (P0).
- [I] H1 − P0 of the φ part, +0.010, is a share of the WP3 selection term (+0.0384). Both are fitted with their own
  sample's response, not with P0's as in WP3, so the share is approximate. Test: the WP3 selection term with both
  samples flattened.

**Plant** (rows dropped with probability 0.05 (1 + cos 2φ(ii))):
- a₂ moves by −0.0521 ± 0.0019 against the injected −0.0526 (0.3σ): passes.
- The card's second criterion, the flattened planted rows against the flattened unplanted ones (paired by LHE id, each
  with its own refitted model), must be 0:

  | ρ₀₀ | Re ρ₊₋ | Im ρ₊₋ | Re D | Im D |
  |---|---|---|---|---|
  | −0.0007 ± 0.0007 | −0.0008 ± 0.0004 | −0.0002 ± 0.0003 | −0.0010 ± 0.0007 | +0.0003 ± 0.0005 |

  - Four parameters pass at 2σ. Re ρ₊₋, the parameter the plant drives (its effect is −0.042), is 2.3σ off: the
    flattening removes 98% of the plant there.
  - So the φ part is validated to about ± 0.0014 in ρ₀₀ (2σ), and the v3 gap of +0.0014 (unpaired, reviewer) is within
    that.
- The turn part does not move under the plant (−0.00201 against −0.00203).

**(b) The fitted five-parameter term picks up the turn.** On H1's selected rows with lab angle kept (643 772):
- θ is unchanged: max |Δcos θ| = 9 × 10⁻⁶, moment −5Δ⟨cos²θ⟩ = 3 × 10⁻⁹;
- the turn: |Δφ| median 0.050 rad, 95% quantile 0.47 rad, 3.1% above π/2, ⟨cos 2Δφ⟩ = 0.955;
- raw harmonic shifts: sin 2θ cos φ +0.00146 ± 0.00023, s² cos 2φ −0.00073 ± 0.00023, the others within 2.2σ of 0.

| Fit, shower − hard process (one response) | ρ₀₀ | Re D |
|---|---|---|
| kept rows | +0.0019 ± 0.0003 | +0.0080 ± 0.0013 |
| kept rows, turn undone and refitted, against the shower fit | +0.0019 ± 0.0003 | +0.0080 ± 0.0013 |
| all selected rows, shower against shower with the turn undone (**turn effect**) | +0.00196 ± 0.00027 | +0.0081 ± 0.0011 |
| all selected rows, shower − hard process (H1's own side of the decay-angle term) | +0.0022 ± 0.0011 | +0.0090 ± 0.0013 |
| kept rows, ε's azimuth dependence weighted out (fine cells) | −0.0005 ± 0.0002 | −0.0038 ± 0.0012 |
| the same with the v3 coarse cells | −0.0011 ± 0.0002 | −0.0079 ± 0.0013 |
| null (shower angles := hard-process ones) | 0 | 0 |
| θ plant (cos θ(ii) × 0.998) | +0.0114 ± 0.0003 | |
| rotation plant (φ + π/4) | −0.0325 ± 0.0006 | −0.139 ± 0.003 |

- The undone azimuth equals the hard-process one in 99.999% of the kept rows, within 10⁻³ rad. The largest gap is
  0.31 rad, in the 10⁻⁴ of events where the azimuth relation of WP1 fails. So the first two lines are the same number.
- These fits do not use the efficiency model, except the weighted-out line.
- Prediction (|Δρ₀₀| < 5 × 10⁻⁴) fails: the turn moves the fitted ρ₀₀ by +0.0020 ± 0.0003.
- θ plant: +0.0095 above the turn, 2.9 times the moment (+0.0033), as in the pilot (the response's acceptance
  correction). Detected at 30σ.
- Mechanism check: weighting out ε's azimuth dependence takes the leak from +0.0019 to −0.00050 ± 0.00016 with the
  fine cells (−0.0011 with the coarse ones). The raw sin 2θ cos φ shift goes from +0.00146 to −0.00080.
  - So most of the leak runs through the selection's azimuth dependence, which the response carries into ρ₀₀.
  - The residual is 3.1σ from 0, against the predicted < 2σ. **This is a surprise, not yet explained.**
  - The flattened raw shift is what the turn, mostly its π part, does to the production's own Re D.
  - [I] The residual is the model's limit (m ≤ 2, cells in the hard-process |η|), as the coarse-to-fine change
    (−0.0011 → −0.0005) suggests. Test: a model in the level-(ii) W kinematics with m ≤ 4, which should take it
    below 2σ; if it does not, the leak has a second path.

**The two sides cancel.** H1's turn part of the selection, −0.00203 ± 0.00020 (model ± 0.0003), and its turn effect on
the decay-angle side, +0.00196 ± 0.00027, sum to −0.0001 ± 0.0003 (model ± 0.0003).
- The prediction (opposite sign, same size within 2σ) is met. The reviewer's quick-tenth extrapolation (≈ +0.0007)
  came from the sparse quick cells; the full sample with fine and finer cells gives the same sum.
- Both use H1's own response; in WP3 the response is P0's. [I] The WP3 terms carry the same two parts at this size;
  their sum, the shower truth set, does not.

**Answers.**
- *Does H1's map reach its selection through the azimuth turn?* Yes. The selection depends on the decay azimuth
  (ε ∝ 1 + 0.15 sgn(cos θ) cos φ − 0.05 cos 2φ), and the turn moves H1's selection term by −0.0020 ± 0.0002 (model
  ± 0.0003) in ρ₀₀. Two thirds of it comes from the decays whose W crossed η = 0, where the turn includes the frame's
  π.
- *Does the fitted five-parameter term pick up the turn?* Yes, by +0.0020 ± 0.0003, with θ unchanged.
- The two cancel to −0.0001 ± 0.0003 (model ± 0.0003). Neither changes the answer to Q3 (−0.058 is selection +0.038
  and response −0.095, not a map artefact), and both are below the decay-angle term's bound of 0.0035.
