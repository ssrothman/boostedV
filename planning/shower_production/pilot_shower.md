# Pilot of the shower-level chain of the shower production

Sub-agent writer-format, 2026-12-11; revised 2026-12-12 after the substance review
`reviews/20261212-shower-chain-code.md` (12 items). Plan: `planning/Vpol_shower_production_plan.md` (4.1, 4.3, 4.5;
pilots 5.2, 5.3, 5.6).

## Verdict

The format, writers, readers and record chain pass every check of 4.5, now also on production LHE events (H0, H1,
P0 with the guard and the Raw tree), each check with a planted defect seen to fail on it. Tier 1 at 4M can be
submitted with the recipe at the end once the lead has decided the four open points below. Changed by the review
(`reviews/20261212-shower-chain-code.md`): the nominal Pythia gains CMS's `HadronLevel:QED = on` and
`TimeShower:mMaxGamma = 4.0` (no shift of any ρ parameter at the reseed scale); Herwig's parton-system labels are
fixed and checked; Herwig's σ cannot be lost (job and merge refuse without it); the merge runs on condor into the
group EOS records area; Herwig stores only its own shower weights; the files carry their units and codes (schema 2);
H1 sets the b mass to the production LHE's 4.18 GeV (the tune's 4.7 made the dipole shower abort on every event;
the b still enters hadronisation at the tune's 4.085); the dipole check keeps only its fraction criterion; the
soft-event window is relative to the hard-process b mass. Unchanged findings:
1. **Herwig's shower-scale weights fail pilot 5.3** (N_eff/N 0–0.008 in 9 of 10 groups, non-finite ratios in the
   five down variations): H0 is produced without them.
2. **Pythia: `fsrconhi` is unusable** (N_eff/N 0.053 on 400k), and the four FSR cNS groups of q → qg and X → Xg are
   identically 1 because Pythia varies no dipole with a matrix-element correction; no card change recovers them.
3. **Cost** on production events: about 2 480–3 100 CPU-hours (plan 2 200–2 550; P0 148 ms, P4 106, H1 1250–1480 per
   event, H0r included) and 0.56 TB of group EOS (the records tars kept).

Decided by the lead (2026-12-12): (a) mMaxGamma 4.0; (b) the soft-event window relative to the b mass, no 5.2-GeV
cut; (c) one truth from the hard-process decay for every program, not Herwig's level (ii) (the reader's default
already is; the "last W's frame" transport does not reproduce Pythia's (ii) and is not implemented: to confirm,
section on Herwig below); (d) an H0 reseed on 100 production chunks in tier 1 (H0r, its prediction in plan 4.5);
the records tars are kept (deletion is the user's).

Error scale (5.6): the σ of a ρ₀₀ shift between two showers of the same 4M events is 0.0035 for the nominal set
(plan 0.004), 0.0034–0.0040 for the one-point, declustering and E2C n=1 sets, and up to 0.009 for the charged pair
moments; a Pythia → Herwig shift has the same σ. The packing moves no ρ parameter by more than 0.0004 (σ ≤ 0.0005,
400k). The rms-1.9 pulls of `answers_herwig.md` do not recur: on 40 Pythia chunks the shiftWithError pulls have rms
0.83–1.00 and the naive P2 pulls 0.97. On Herwig (H0 and its reseed on 40 chunks, 230k events) ρ₀₀'s pulls have rms
0.99 and the naive P2 pulls 1.04; the errors are not underestimated by more than a factor 1.22 (95%), and the
factor 1.9 is not applied.

Weights of collapsed LHE files: every reader takes the event weight from `lheWeight` (Herwig's HepMC weight is
not proportional to it across processes); Herwig showers every LHE event once whatever its weight; σ comes from the
LHE pass at the merge. Per-event seeding for the colour-singlet pair: `vpolgen --seed-replica r`, under 1 ms per
event; the two files of a pair also need the same job seed.

## Format note

**File format.** ROOT TTree files, NanoAOD-style (one counter `nX` and flat leaf arrays `X_field[nX]` per
collection), ZSTD level 5, written from C++ with ROOT 6.38 of the LCG_109 view and read with uproot 5.7.7 in the
coffea container (checked: uproot, awkward 2.14, zstandard present) and with `TTreeReader` in C++.
Why: both environments have a ROOT reader already, and the NanoAOD layout is what uproot and coffea read as jagged
arrays without a schema of our own; Parquet would need Arrow in the LCG C++ stack, which our writers do not link.

Writer `analysis/studies/vpol/gen/vpolshower.h` (one header for `vpolgen`, Pythia, and `vpolhepmc`, Herwig via
HepMC); reader `analysis/studies/vpol/showerio.py`; schema version 2 (2: the `Meta` strings `conventions`,
`weightSumDefinition`, `labelDefinition`).

**Tree `Events`, one entry per shower event.**

| Branches | Type | Content |
|---|---|---|
| `lheChunk`, `lheIndex`, `lheGroup` | int32 | LHE event id read from the `#lheid C I G K M` line of the event (`pilot_lhe.md`); N = 100000 C + I |
| `lheCopyK`, `lheCopyM` | int16 | K and M of the `#lheid` line (collapsed files: K = 1, M the multiplicity the weight already carries) |
| `lheWeight` | float32 | XWGTUP of the LHE event as written: **the event weight**; `vpolrecluster` writes it as the ntuple `weight` and the records' `weight`, and `records.weights` uses it |
| `genWeight` | float32 | the generator's event weight, for reference only: Pythia (IDWTUP −4) gives XWGTUP; Herwig (`WeightOption VarNegWeight`) XWGTUP times a constant per IDPRUP that it sets itself (not proportional across processes; below) |
| `momImbalance` | float32 | max over (px, py, pz, E) of \|Σ final state − beams\| in GeV, from the double-precision particles before packing (the momentum flag: > 1 GeV) |
| `nPSWeight`, `PSWeight` | float32[] | weight of each group over the nominal weight; names in `Meta.psWeightNames`. Herwig: only the variations the card declares (`ShowerHandler:AddVariation`; none in H0 and H1); the LHE weights that ThePEG passes on to HepMC are not stored (plan 4.3), and a declared variation missing from the HepMC weights stops `vpolhepmc` |
| `nPart`, `Part_pt`, `Part_mass` | uint16[] | MiniAOD float16 of pT and of the generator mass (below) |
| `Part_eta`, `Part_phi` | int16[] | MiniAOD int16 of η over ±6 and φ over ±3.2 (below) |
| `Part_pdgId` | int32[] | |
| `Part_flags` | uint8[] | bits: 1 weakly decaying b-hadron ancestor (bottomonium excluded), 2 c-hadron ancestor, 4 τ ancestor, 8 production vertex stored |
| `Part_string` | int16[] | index of the string (Pythia) or cluster (Herwig) the particle comes from, per event; −1 none |
| `Part_system` | uint8[] | parton systems behind the particle (OR over the partons of its string, or of its cluster and the cluster it came from by fission): 1 hadronic-W decay, 2 leptonic-W decay, 4 b of a top, 8 top radiation, 16 ISR, 32 MPI, 64 beam remnant, 128 other; the walk per program in `Meta.labelDefinition` |
| `nFwd`, `Fwd_px`, `Fwd_py`, `Fwd_pz`, `Fwd_mass` | float32[] | particles whose η does not fit the int16 range (\|round(η/6·32767)\| > 32767), unpacked |
| `Fwd_pdgId`, `Fwd_flags`, `Fwd_string`, `Fwd_system` | as `Part_` | |
| `nVtx`, `Vtx_idx`, `Vtx_x`, `Vtx_y`, `Vtx_z` | int32[], float32[] | production vertex (mm) of the particles more than 1 µm from the origin; `Vtx_idx` indexes `Part_` then `Fwd_` |
| `nHard`, `Hard_pdgId`, `Hard_status`, `Hard_mother`, `Hard_px`, `Hard_py`, `Hard_pz`, `Hard_mass` | float32 momenta | truth level (i): the lines of the LHE event, as in the file (mother: index in the event, −1 none) |
| `nTruth`, `Truth_pdgId`, `Truth_role`, `Truth_top`, `Truth_px`, `Truth_py`, `Truth_pz`, `Truth_mass` | float32 momenta | truth level (ii), after the shower: roles 0 t, 1 W last copy, 2 b at the decay, 3 W at the decay, 4 fermion of the last W, 5 antifermion, 6 b last copy; `Truth_top` 0 for the top, 1 for the antitop; the definition per program in `Meta.truthDefinition` |
| `nBHad`, `BHad_pdgId`, `BHad_px`, … `BHad_mass` | float32 momenta | weakly decaying B hadrons |
| `nParton`, `Parton_pdgId`, `Parton_status`, `Parton_col`, `Parton_acol`, `Parton_system`, `Parton_px`, … `Parton_mass` | float32 momenta | nominal only (`--partons`): the partons entering hadronisation (mothers with \|status\| < 71 of the \|status\| 71–89 entries, and τ and onia decayed at hadron level), with colours |
| `nJunction`, `Junction_kind`, `Junction_col0..2` | int32[] | nominal only: the junctions of the event record |

Object momenta are stored as (px, py, pz, mass) in float32, not energies: a float32 energy leaves the mass of a
light object as noise of 0.1–0.4 GeV (seen on the known-answer run, below).

**Tree `Meta`, one entry per generator segment** (a segment ends at the end of the LHE file or at the time
limit): `schemaVersion`, `program` (e.g. `Pythia 8.317`, `Herwig 7.3.0p1 (H0)`), `codeVersion` (first 16 hex digits
of the sha256 of the five C++ sources, set by `build.sh`), `settingsFiles`, `settingsText` (the full text: CP5 and
CMS common settings with `HadronLevel:QED = on` and `TimeShower:mMaxGamma = 4.0`, then each card), `settingsHash` (FNV-1a 64 of the text), `seed`, `seedPerEvent` and `seedReplica` (Pythia `--seed-replica r`: every
event reseeded with 1 + 10⁷ r + N after its process level; 0 and −1 without), `lheFile`, `lheChunk`,
`lheFirstPos`, `lheLastPos` (positions in the LHE file read), `lhePassed` (LHE events without a shower event),
`nEvents`, `nFailed`, `timeout`, `timeoutLhePos`, `maxEventSeconds`, `nIdChecked`, `nIdMismatch` (Herwig: HepMC
event numbers of `EventNumbering LHE` against the id read), `sigmaGen_mb`, `sigmaErr_mb`, `weightSum` (Pythia:
`Info::weightSum()`; Herwig: Σ `genWeight` of the written events; neither normalises anything, and
`weightSumDefinition` states which), `psWeightNames`, `truthDefinition`, `labelDefinition`, `packing`, `vertexMinMm`,
`momFlagGeV`, and `conventions`: the units (GeV, mm, mb), the codes of `Truth_role`, `Part_flags`, `Part_system`,
`Junction_kind` and MiniAOD's φ shift, so that a file can be read without this note. Optional tree `Raw` (`--raw`, format
validation only): the final-state particles in double precision in generator order. The ntuple of `vpolrecluster`
has `weight` = `lheWeight` and in its `Meta` `weightSum` = Σ `lheWeight` and `eventWeights` = 1; the merged records'
meta carries `eventWeights`, and `records.weights` then gives each row σ·L·weight/weightSum. σ: the generator's
(Pythia's `sigmaGen_mb`) is the mean weight, which on collapsed LHE files is not the cross section; Herwig's
`sigmaGen_mb` is the `--sigma` given to `vpolhepmc` (required; the job stops without one). The merge takes σ from the
LHE pass's json with `submit_shower.py --merge records --sigma <sigma_pb>` (required for every sample).

**Packing, to the bit (CMSSW_15_0_22).**
- pT: `MiniFloatConverter::float32to16(std::min<float>(pT, MiniFloatConverter::max()))`
  (`DataFormats/PatCandidates/src/PackedCandidate.cc:18-19`): the double pT is converted to float32 and clipped at
  65504 (`DataFormats/Math/interface/libminifloat.h:97-100`, bits 0x477fe000), then `float32to16round`
  (`libminifloat.h:24-36`): for normal halves (shift 13) the 10-bit mantissa is the float32 mantissa shifted right
  by 13, plus one if bit 12 is set and the 10-bit mantissa is below 1023 (half up, no carry into the exponent); for
  subnormal halves and overflow the tables of `DataFormats/Math/src/libminifloat.cc:56-82` crop.
- mass: the same conversion of the generator mass (in MiniAOD the candidate's `M()`, `PackedCandidate.cc:22`).
- η: `int16_t(std::round(eta / 6.0f * 32767))` in double precision (`PackedCandidate.cc:20`); φ:
  `int16_t(std::round(phi / 3.2f * 32767))`, where 3.2f is the float32 value promoted to double (`:21`). η, φ and
  pT are computed in double from the generator's (px, py, pz).
- Unpacking (`PackedCandidate.cc:60-70`, `showerio.unpack`, `vpolshower.h unpack`): pT and mass by the half
  tables (`libminifloat.cc:20-54`); η = int16 · 6.0f / 32767 in float32; φ = int16 · 3.2f / 32767 in float32 plus,
  in double, sign · shift · 3.2 / 32767 with shift = 0.1 pT (pT < 1 GeV) or 0.1 / pT and sign + for even
  int(10 pT), − for odd (MiniAOD's deterministic split of degenerate angles).
- Resolution: pT and mass relative 2⁻¹¹ (4.9×10⁻⁴), η step 1.8×10⁻⁴, φ step 9.8×10⁻⁵.
- Particles with \|round(η/6·32767)\| > 32767 go to `Fwd_` in float32 (px, py, pz, mass).

**Production vertex.** float32 (x, y, z) in mm, only for particles more than 1 µm from the origin (the
primary vertex of both generators is the origin: no smearing is configured), flagged in `Part_flags`. Size in
pilot 5.2 below.

## Nominal settings after the review (QED in hadron decays, mMaxGamma)

`vpolgen`'s `BASE` now ends with CMS's two remaining common/tt̄ settings, and `vpolgen` stops if Pythia refuses a
line of it:
- `HadronLevel:QED = on`: the 8.317 form of CMS's `ParticleDecays:allowPhotonRadiation = on` (8.311; the old name is
  refused by 8.317, `X:MasterSwitches.xml:183`). Takes effect: photons among the J/ψ → ℓℓ decay products in 0 of 78
  decays by default, 39 of 76 with the switch (`S/qed_check.py`).
- `TimeShower:mMaxGamma = 4.0`: the `processParameters` of CMS's RunIII2024Summer24 TTtoLNu2Q samples (`PROV:` of
  `pythia_vincia.md`); the release's generic POWHEG hadroniser file has 1.0, which those samples did not use.

Effect, old against new nominal on the same events: on 400k tmpl0 events (s56P1 against s56P1new, P1 card, same job
seeds, `pairBenchmark.py`, 200 replicas) the nominal ρ₀₀ moves by +0.0022 ± 0.0127 and no parameter of any set moves
(70 pulls, rms 0.99, largest 2.3); on 2000 production-chunk events (prodP0 against prodP0old) photons 251.8 against
253.2 per event, electrons 4.27 against 4.23, the same 18 species, CPU 148 against 154 ms per event; P1 on tmpl0 37
against 33 ms per event (medians of 40 jobs). The checks of 4.5 rerun on prodP0 (2000 production events, `--raw`):
format (a) 0 differences on 1.1M particles; truth sums ≤ 9 × 10⁻⁸; lepton outside 0.35%; momentum flag 0; labels
pass; ids 0 mismatches, lost 0. **Soft events fail on one side**: q99 7.3 × 10⁻⁵ (top) and 1.3 × 10⁻⁴ (antitop, 6 of
456 sides above 10⁻⁴) with the window m_bX < 5.5 GeV. That window was calibrated on the templates, whose LHE b has
4.7 GeV; the production LHE's has 4.18, so it admitted radiation up to m_bX² − m_b² = 12.8 GeV² instead of 8.2
(review item 14). **The window is now relative to the hard-process b mass**, m_bX² − m_b(i)² < 8.2 GeV²
(`showerval.softEvents(dm2=8.2)`, plan 4.5; m_bX < 5.5 GeV for a 4.7-GeV b): prodP0 0 of 516 and 3 of 449 sides
above 10⁻⁴ (0.3%, the template rate), q99 1.48 and 1.45 × 10⁻⁵, passes; prodP0old 2 of 964. Planted wrong
matching (the W at the decay read as the last W): 1470 and 1533 of 2000 sides above 10⁻⁴, q99 0.16 and 0.17, fails
(S `soft_window.py`). Herwig's counts of item 8 do not change (H0's b leaves the shower at 5.000 GeV, inside both
windows: 2628 and 2679 soft sides of mec2H0 as before).

## Herwig on the production LHE (review item 8)

Pilots on production chunk `vgBoosted_0` by the recipe's path (no `--stamp`, `--sigma 11.863`), `--guard
--nevents 1000`, with records (S `submit_pilots.sh prod`, `prodh1`): prodH0 and prodH1b. Both pass guard (14 roles,
0 over 10⁻⁴, 1000 paired), ids (0 mismatches), lost events (0 unaccounted, 0 missing against the 1000 LHE events),
lepton (0.3%, 0% outside), momentum flag (0), labels, truth sums (≤ 1 × 10⁻⁷); H1's W turn q99 3 × 10⁻⁷ rad.

**H1 and the b mass.** The production LHE has b quarks at 4.18 GeV (vibegraph), the dipole tune 4.7, and the
dipole shower asserts on every event with a coloured particle off its nominal mass by more than 10⁻⁵
(`DipoleEventRecord.cc:498`; the first prodH1 job was held). The first fix (prodH1b) listed ±5 in
`DipoleShowerHandler:OffShellInShower`. That sends the top-decay b into hadronisation at 3.474 GeV, not the tune's
constituent mass 4.085 (review item 13: √(4.085² − 4.7005² + 4.18²); `Truth_` b_last 3.471–3.485 on prodH1b, 4.085
on the test with the b on shell). **`cards/H1.in` now sets `b:NominalMass 4.18`** (the LHE's mass; lead,
2026-12-12): b_last 4.085 in every event, and the dipole residuals as with the listing (below). The listing is kept
as the test card `cards/H1offshellb.in`. H0 (angular ordered) accepts the 4.18 b.

The production card on a production chunk (prodH1c: `vgBoosted_0`, 1000 events, `--guard --records --sigma
11.863`, S `submit_pilots.sh prodh1c`): b quarks entering clusters in the HepMC record (S `hepmc_bmass.py`) 2036
from a top and 316 others, all at 4.085 GeV (the listing, prodH1b, first 100 events: the 204 from a top at
3.473–3.477, the 26 others at 4.085); guard 14 roles, 0 over 10⁻⁴, 1000 paired; ids 0 mismatches; lost events 0
unaccounted, 0 missing; lepton 0% outside; momentum flag 0; W sums ≤ 8 × 10⁻⁸; W turn q99 3 × 10⁻⁷ rad; dipole
fraction above 1 GeV 31% and 42% (passes; medians 0.087 and 0.58 GeV, reported only); labels pass against prodP0
(lepton lepW 100%, bTop on 86.3% of b-hadron products against 2/⟨n_B⟩ = 85.2%, hadW 45.2 and lepW 2.2 per event,
other 0). The soft-event check does not apply to the dipole (plan 4.5): with the window it finds 649 soft sides,
599 above 10⁻⁴ (the dipole's reshuffling of the decay, plan 4.4). 1360 ms per event, records 18 ms, peak 138 MB.

**Soft events on hadronic W sides: Herwig's hard matrix-element correction, not a matching error.** prodH0 has 3
of 309 hadronic soft sides above 10⁻⁴ in |Δcos θ*| (0.63, 0.015, 0.016) and 0 of 349 leptonic; on 1000 + 8037
events (chunks 0–2, `mec2H0`) 26 of 2937 hadronic and 0 of 3028 leptonic. H0 with the hard MECs off (`cards/
H0nohardmec.in`, `ShowerHandler:MECorrMode 3`, soft MECs kept; `QTildeShowerHandler.h` `hardMEC()`) on the same
events: 0 of 3043 hadronic and 0 of 3103 leptonic (Poisson probability of 0 at the nominal rate 10⁻¹¹; S
`soft_outliers.py`). In every outlier inspected (tmpl0 events 91, 483; prodH0 36, 404, 620) the first vertex of a
W quark emits a gluon of 29–40 GeV, and the level-(ii) fermion is the q + g sum at that step, as the rule defines;
34 of 1000 hadronic W of prodH0 (41 on tmpl0) have a first-vertex gluon above 0.2 of the pair mass (S
`hepmc_hardfirst.py`), every outlier among them; the guard agrees with the independent parser on all of them.

Which level is the truth: the hard MEC replaces the two-body W decay by a three-body one, so Herwig's level (ii)
on hadronic sides contains the hardest emission of the W decay, Pythia's does not. Size on all hadronic sides
(8037 events): ρ₀₀(ii) − ρ₀₀(i) = −5 Δ⟨cos² θ*⟩ = −0.0054 ± 0.0020 with the hard MEC, −0.0007 ± 0.0007
without; leptonic +0.0002 ± 0.0006. The records store level (ii) (`vpolrecluster`), so the Herwig hadronic-W truth
carries this −0.005 that Pythia's does not. The shower files keep both levels (`Hard_`, `Truth_`).

**The truth of the records (lead, 2026-12-12): one definition for every program, from the hard-process decay.**
The reader's default already is one: `records.loadHP` (used by `pairBenchmark.py` through
`withVariantsOne(hp=True)`) replaces `thetaStar`, `phiStar`, `cosTheta` by the helicity angles of the LHE fermion
in the LHE W's lab helicity frame and keeps the shower values as `*_shower`; `tests/test_recordsSelection.py
LoadHP` asserts the injected LHE angles and the kept shower columns. The lead's wording, the hard-process direction
"taken into the last W's frame", was proposed as reproducing Pythia's level (ii). Measured on prodP0 (2000 events,
lab helicity frame, S `truth_frames.py`, `truth_frames2.py`), against Pythia's (ii) per side:

| Hard-process truth | median \|Δcos θ\| | q99 | sides above 10⁻⁴ |
|---|---|---|---|
| (B) LHE W and fermion (the reader's default) | 4.8–8.2 × 10⁻³ | 0.12–0.32 | 96–98% |
| (A) the fermion's rest-frame vector put into the last W's rest frame (pure boosts from the lab) | 1.4–1.7 × 10⁻² | 0.30–0.35 | 99% |
| (C) the same through the top frames (lab → t → W) | 1.3–1.5 × 10⁻² | 0.21–0.26 | 99% |

None reproduces (ii) (the shower's recoil moves the lab helicity frame), and (A) also changes under a rotation of
the W about the beam, which leaves the decay unchanged. The default stays (B); (A) is not implemented. **For the
lead**: confirm (B) as the records' truth, or name the transport.

Criterion restated for 4.5 (`validate_shower.py truth` now reports the soft events per W decay, `soft<s>_lep`,
`soft<s>_had`): q99 below 10⁻⁴ on leptonic sides for every program and on hadronic sides for Pythia; on Herwig
hadronic sides at most 2% of soft sides above 10⁻⁴ (measured 0.9%; 0% without the hard MEC).

Cost per event on the workers: H0 356 ms (prodH0), 320 and 502 ms (mec2H0, two 4k jobs on different nodes);
H0nohardmec 492 and 284 ms; H1 1250 ms; records 10 (H0) and 17 ms (H1).

## Validations of plan 4.5

Each check with a planted defect in the last column was seen to fail on it (the rows marked — compare identical
inputs; the dipole row's second defect is caught by the guard row). Local runs on 300 events of `tmpl0` chunk 0 unless stated
otherwise; tools in `scratch_claude/prod_shower/tools/` (S below), the library functions in `showerval.py`, the CLI
`validate_shower.py`.

| Check | Result | Planted defect: result |
|---|---|---|
| (a) stored integers = independent packing (`showerio.pack` of the Raw tree) | 0 differences in pT, η, φ, mass, pdgId, Fwd on 10k P0 events (5.55M particles, fmtP0 jobs 0_0 and 0_1); also H0, H1 | 8-bit mantissa: 114k pT differ; η/φ step 0.01: η, φ differ; dropped photons: counts differ |
| (a) records from the stored particles = records from the independent packing | 0 rows and 0 columns differ (jets 103, variants 111, tt 74 columns; 10k events) | — |
| (b) rms residual of every record column against the unpacked particles, over that of the nominal packing in memory | ratio 1.000 for all 197 columns (10k) | step 0.01 (local): 69 of 70 jet columns above 3, worst 2143; 8-bit mantissa: worst 4.7 (jets), 13.2 (variants); step scan on 5k: step 0.001 already gives 22 columns above 3 (worst 19.8), 0.003 24, 0.01 68, 0.03 78, 0.1 83 |
| (b) ρ shift from the packing, < 0.001 | met at 400k (fmtP1: P1 on the 40 chunks, records from the stored and from the Raw particles of the same showers, 79 144 W jets): every parameter of every set moves by at most 0.0004 (σ 0.0001–0.0005; nominal ρ₀₀ −0.0001 ± 0.0002; largest 95% bound 0.0011, E2C n=2 charged); 70 control pulls rms 1.03. The packed fmtP1 records equal those of s56P1 (same seeds) in every column | step scan (10k): the pair moments move by +0.039 ± 0.012 at step 0.01 and +0.10 ± 0.019 at 0.03; the one-point sets are not resolved at any step at 10k |
| ids: the Hard_ top at the stored id = the LHE top (`idCheck`) | 0 mismatches (P0 300, H0 1000, H1 500; Herwig `nIdMismatch` 0) | id + 1: 300 mismatches; a dropped event: 200 mismatches |
| lost events: Σ(lheLastPos + 1) = Σ(nEvents + lhePassed + nFailed + timeout) | 0 unaccounted (every pilot) | a dropped event: 1 unaccounted |
| truth (ii), Pythia: W = its fermions, soft events, lepton | W sums ~1e-7 relative; soft-event q99 2.5e-5; lepton outside 0.1% (P0, 2000) | first W copy as W last: W sums median 3.7e-3, soft events fail |
| soft events, Herwig (H0, production events): per W decay (`soft<s>_lep`, `soft<s>_had`) | leptonic 0 of 3028 sides above 1e-4; hadronic 26 of 2937 (0.9%; criterion ≤ 2%), all from the hard MEC of W → qq̄ (section above) | hard MEC off: 0 of 3043 hadronic (the criterion's cause, not a defect); first W copy as above |
| guard: writer's truth = independent HepMC reader (`hepmcTruth.py`), 14 roles | 0 of 14 roles over 1e-4 relative on H0 (1000) and H1 (500, dipole) | hard-process copies: b and W at the decay fail in 1000/1000 (H0) and ~240/500 (H1); angular-ordered step forced: 230/500 (H1; a no-op on H0, as expected); the old r4 reading: W and fermion off in 47% (H0) and 24% (H1), cos θ* off in 92% and 7% of the Ws |
| dipole (H1): W turn, top − (b + W) | W turn q99 ≤ 4e-7 rad (all samples). top − (b + W), largest component, per W decay (leptonic, hadronic): above 1 GeV in 31% and 39% of sides (guard pilot, 500 tmpl0 events), 31% and 39% (dipH1t, b listed off shell, tmpl0), 29% and 41% (prodH1b, b listed off shell, production), 32% and 42% (dipH1b418, the production card H1.in, production), 31% and 42% (prodH1c, the same card, 1000 production events). Criterion (`showerval.dipoleCheck`, `validate_shower.py truth --dipole`): 20–50% above 1 GeV. The median is reported only: in the top frame the residual is anti-parallel to the b and spacelike in 42–55% of sides of every sample (a shift of b against W along their axis; transverse to the b above 1 GeV in 1–4%), so the median jumps at that 50% transition (hadronic 0.071, 0.060, 0.445, 0.524 GeV on the four correct samples) | angular-ordered reading on dipole events: 8.6% and 13.6% above 1 GeV, fails. Hard-process copies: 39% and 47%, pass this check and fail the guard (row above). The plan's reference (median 0.55, q90 7.6 GeV) was taken on the old dipole records, which stored no b at the decay; it matches the hard-process copies (pooled median 0.62, q90 9.1) [I: it was measured with the hard-process b and W] and is replaced |
| system labels (`Part_system`): `labelCheck.py` against P0 on the same events | H0 (1000) and H1 (500) pass: the truth lepton's match carries lepW in 100%; bTop on 95.1% (H0) and 86.7% (H1) of the b-hadron decay products against the share of the top b quarks 2/⟨n_B⟩ = 95.1% and 86.5% (H1's dipole shower makes 0.31 b hadrons per event from g → b b̄, H0 0.10, P0 0.15); hadW and lepW particles per event within 30% of P0 (H0 45.1 and 2.8, H1 45.2 and 2.2, P0 35.5 and 2.7); ISR, MPI, remnant above 20% of P0; none unlabelled, other 0.0 | the walk before the review: H0 ISR 0 per event and bTop 81% (fails); H1 lepW 0%, bTop 0%, other 39.6 per event (fails) |
| momentum flag (> 1 GeV imbalance) | 0 of 2000 (P0), 0 of 1000 (H0) | b-first LHE file (H0, 2000): 35 flagged (1.75%; predicted about 1.6%) |
| species | identical sets of 18 species in P0, H0, H1 | — |

**FastJet error at step 0.1.** The coarsest step of the scan (η, φ rounded to 0.1) made FastJet throw
`InternalError: trying to recombine an object that has previously been recombined` in one of two 5k jobs
(reproduced locally on the same file), presumably from exactly coincident particles [I]. The scan stops at 0.03;
nominal packing ran on more than 1.2M events without it.

## Event weights (collapsed LHE files)

Test files: `W_0.lhe.gz`, 60 stamped events with XWGTUP × (1, 2, 3, 7, 59) cycled; `E2c_0.lhe.gz`, 200 events of
the collapsed E2 chunk 0 (all 83 groups with M ≥ 2, M up to 59, and 117 with M = 1; IDPRUP 1 and 2). Both showered
by the job script in local mode, with records (S `weight_checks.sh`, `compare_weights.py`).

| | Pythia P0 | Herwig H0 |
|---|---|---|
| every LHE event showered exactly once (ids in = ids out, none twice, Meta unaccounted 0) | 60/60, 200/200 | 60/60, 200/200 |
| `lheWeight` = XWGTUP as written (float32) | all | all |
| `genWeight` / XWGTUP | 1 (all) | a constant per IDPRUP: 1/796 for both on W, 1/942 (IDPRUP 1) and 1/128 (IDPRUP 2) on E2c |
| ntuple `weight` = XWGTUP; Meta `eventWeights` = 1, `weightSum` = Σ XWGTUP | yes | yes |
| records: `w` / `weight` constant (σ L / weightSum) | yes | yes |

Herwig (`LesHouchesHandler:WeightOption VarNegWeight`, IDWTUP −4) writes XWGTUP divided by a factor it fixes
per process, so its HepMC weight is proportional to XWGTUP within a process but not across processes. It does not
unweight: ThePEG accepts with probability |w|/w_max only under the unit-weight options (`LesHouchesEventHandler.h`
`select`, LCG_109 ThePEG headers), and the counts above show no event rejected or repeated. The shower-scale
variation weights are stored as ratios w_k/w_0 (`vpolhepmc.cc`), independent of that factor. Every reader takes the
event weight from `lheWeight`. Planted defect: `vpolrecluster` built with the HepMC weight gives ntuple weights
off by up to 99.9% (W and E2c), and the check fails.

The weights reach the analysis through `records.weights` (σ L weight / weightSum per row) and
`records.shiftWithError` (weighted means, Poisson bootstrap counts times the weight). Known-answer test
(`tests/test_records.py EventWeights`): one event of weight 3 among x = (1, 4, 10) against three unit events
gives the same weighted mean 17/5, the error of a single event, (9·2.4² + 0.6² + 6.6²)/25, and N_eff = 25/11; it
fails when the event weights are ignored. N_eff/N is reported per sample (`nullByChunk.py`,
`showerWeightsPilot.py neff`).

## Per-event seeding (`vpolgen --seed-replica r`, Pythia)

After the process level of every event (which draws no random number for an LHE event) the engine is reseeded
with 1 + 10⁷ r + N, N = 100000 C + I (the seed function of the design check; ids with N ≥ 10⁷ and r ≥ 90 are
refused). Pythia's showers, MPI, hadronisation and decays share that one engine (`rndmPtr`); Vincia uses it too.
Meta `seedPerEvent`, `seedReplica`. Checks on 300 events, nominal card (S `seed_checks.sh`, `compare_seed.py`,
`showerval.identicalEvents`: Part_, Fwd_ and Truth_ compared per id):

| Check | With the option | Without (the planted defect) |
|---|---|---|
| (1) the same file twice | 300/300 identical | — |
| (2) the file and its reverse | 300/300 identical | 0/300 identical |
| (3) A against B with 6 qq̄ events made colour singlet by hand | the 6 edited differ, 294/294 others identical | 277 unedited differ |
| replica 1 against replica 0 | 0/300 identical | — |
| another `--seed`, same replica | 3/300 identical | — |

The last line matters: `--seed` also seeds Pythia's initialisation (the MPI cross sections are integrated by Monte
Carlo), so the two files of a pair need the same job seed as well (the same card, chunk, part and
`--seed-offset` in `submit_shower.py`). Cost: user time per 300 events 4.72 s with and 4.63 s without (means of
six and five runs, spread ±0.2 s): 0.3 ms per event, below the spread.

## Validation V5 of the colour-singlet pair: what the output gives

The per-particle integers do not answer V5 by themselves. `Part_system` ORs the system bits of all partons of a
string, so every string fed by the b quark's shower (g → qq̄ splittings give 2 to 5 per event) carries the
top-b bit, and the string of the b itself cannot be told from them. What does answer it, as debug output of the
validation run only (no format change):
- **Pythia**: files written with `--partons` (Parton_ colours, status, system) and the stored Truth `b_last`.
  `showerval.bChains` (CLI `validate_shower.py colour <file.root>`) finds each top-decay b at the end of its shower
  among the partons and follows its colour chain to the end: whether b and b̄ are on one chain, and whether the
  chain contains a beam remnant (status 63).
- **Herwig**: the HepMC file of `--guard` runs carries the colour flows. `showerval.hardColourPartners` (CLI
  `validate_shower.py colour <events.hepmc>`) gives the colour partner of the top and of the antitop at the hard
  vertex: the other top (singlet) or an incoming parton.

Known answer on the hand-made pair (A and B above; Pythia with MPI and colour reconnection off, S `v5_checks.sh`,
`v5_compare.py`):

| | Pythia: b and b̄ on one chain | Pythia: chains with a remnant | Herwig: partners |
|---|---|---|---|
| the 6 edited (singlet) events | 4 of 6 | 0 in all 6 | (pair, pair) in 6/6 |
| the 294 unedited (octet) events | 0 of 294 (A: 0 of 300) | ≥ 1 in 194 of 294, 0 in 100 | (initial, initial) in 294/294 |

With ISR and the FSR g → qq̄ splitting on, a chain ends wherever a gluon has split, so the clean V5 statements are
"octet: b and b̄ never on one chain" and "singlet: no chain reaches a remnant"; "each octet b reaches a remnant"
fails in a third of the events. A run with ISR and g → qq̄ off as well, to test the clean limit, stalled in its
first events (300 events, no time limit set) and was stopped; not pursued.

## Pilot 5.2: size, time, memory

Compressed bytes per event (ZSTD 5), from the pilot files (`S/sizes.py`):

| Component | P0 (weights, partons) | P2 | H0 | H1 |
|---|---|---|---|---|
| Part_ (518 particles per event in P0) | 3681 | 3667 | 3042 | 3239 |
| Fwd_ (35 per event, beyond the int16 η range) | 497 | 500 | 453 | 427 |
| Vtx_ (111 per event; median r 7.7 µm, q99 64 mm) | 812 | 811 | 631 | 726 |
| Hard_, Truth_, BHad_ | 391 | | | |
| PSWeight (58 groups) | 174 | | | |
| Parton_ (`--partons`) | 2629 | | | |
| total | 8192 | 5378 | 4538 | 4800 |
| Raw tree (`--raw`, validation only) | ~17 600 | | 13 400 | 14 200 |

Measured on tmpl0 events without LHE weights. On the production chunk (297 LHE weights per event) the sizes stand:
Herwig stores no LHE weight (review item 7; prodH0 file 4.6 kB per event against 4538 B), and Pythia's `PSWeight`
holds only its own groups (prodP0: `Events` 8162 B and `Raw` 17 474 B per event).

Time per event on the workers, generator only (TIMING lines of the jobs; median over jobs, 10k events per job for
Pythia, 5k for Herwig): P0 102 ms (86–144; the 58 weight groups with 10× oversampling), P1 33 ms (25–49), H0
356 ms (243–422), H0 with explicit μ 330, H1 1326 ms (one job of 500), H0 on the b-first file 470. Records
(`vpolrecluster` and `slim_records.py`): 82 s per 10k events (8 ms per event). Against the plan's budget (section
6): P0 twice its 50 ms, P1 at 33 against 25, Herwig within 290–600 and 1100 (dipole: 1326).

Memory: `vpolgen` 313 MB flat in the event count (3000 events sampled every 10 s), `vpolrecluster` 340 MB;
`slim_records.py` grows as 425 MB + 0.10 MB per event (526 MB at 1000, 728 at 3000; 1398 MB measured on the 10k
jobs of s56P1). The first submission requested 1000 MB and 52 of the 80 Pythia jobs were held at the records step;
`submit_shower.py` now requests 2 × (425 + 0.10 n) MB with `--records` (n the events per job, from
`--chunk-events`, default 10000, and `--parts`). Herwig with records: 676–727 MB peak (s56H0, s56H0r).

## Pilot 5.3: shower weights

**Groups of P0** (Meta `psWeightNames`, in the order of the `PSWeight` columns; Pythia lower-cases the names of
the card): `Baseline`; the 12 global ISR/FSR μR groups (`isr|fsr` × `red|def|con` × `hi|lo`, μR factors 0.707/1.414,
0.5/2, 0.25/4); the 32 branching-specific groups (`isr|fsr` × `g2gg|g2qq|q2qg|x2xg` × `mur|cns` × `dn|up`, μR × 0.5/2,
cNS ∓2); 14 hadronisation groups (`frag_alund|blund|rfactc|ptsigma` and `fragflavbiased_rho|xi|y`, `dn|up`,
`VariationFrag`). 59 columns, 58 variations. The writer takes the name and the value of each group by the same index (`info.getGroupName(k)`,
`info.getGroupWeight(k)` over the nominal weight); on the data: the hi groups (μR down) raise the W-cone charged multiplicity,
fsrdefhi +0.82 ± 0.15 and fsrdeflo −0.50 ± 0.06 (2k events, `showerWeightsPilot.py cone`), and N_eff/N falls with
the size of the variation in every family (red, def, con).

**N_eff/N on 400k** (s56P0, w = event weight × group ratio; `showerWeightsPilot.py neff`; unit LHE weights here):

| N_eff/N | Groups |
|---|---|
| 0.053, unusable (< 0.1) | fsrconhi (μR × 0.25): the 10 largest of 400k weights (up to 1099) carry 39% of Σw² |
| 0.36–0.53 | frag_blund_dn, frag_blund_up |
| 0.66–0.80 | fsrdefhi, fsrconlo, fsr_g2gg_mur_dn |
| 0.82–0.95 | frag_ptsigma, frag_alund_up, isrconhi, fragflavbiased_xi, fsrdeflo, fsr_q2qg_mur_dn, fsrredhi, fragflavbiased_y_up, fsr_x2xg_mur_dn, fragflavbiased_rho_dn, fsr_g2gg_mur_up |
| ≥ 0.95 | the other 39 (isrconlo 0.9505 the lowest; four of them identically 1, below) |

Four groups are identically 1 on all 400k events: `fsr_q2qg_cns_dn|up` and `fsr_x2xg_cns_dn|up` (their ISR
counterparts vary, e.g. isr_x2xg_cns_dn in 76% of events, 0.19–1.01). The q → qg group carries the emissions of the
W decay quarks, so the FSR non-singular-term variation of the W jets does nothing in this configuration. Cause
(review item 9, 300 tmpl0 events): Pythia applies no non-singular-term variation to dipoles with matrix-element
corrections. With `TimeShower:MEcorrections = off` both groups differ from 1 in 100% of the events, with
`cNSpTmin = 0` still in 0%; with `MEafterFirst` on, the MECs cover every emission of the W- and t-decay dipoles, so
every q → qg and X → Xg FSR emission of these events. No card change recovers the variation, since the nominal keeps
its MECs; an FSR cNS variation of the W jets would need an explicit run (none is planned).

**Herwig (H0 with `ShowerHandler:AddVariation`, 10 groups, `SplittingGenerator:Detuning 2.0`; s53H0w, 20k events
of chunks 6–7) against explicit runs on the same events** (s53H0mu2, s53H0mu05: all shower scales × 2 and × 0.5;
`showerWeightsPilot.py cone`, W-cone charged multiplicity, nominal 20.78 ± 0.06):

| | shift of nch | N_eff/N |
|---|---|---|
| explicit μ × 2; μ × 0.5 | −0.49 ± 0.08; +0.93 ± 0.08 | |
| DefHighAll (× 2) | +1.6 ± 2.3 | 0.0002 |
| DefLowAll, DefLowHard, DefLowSecondary, RedLowAll, RedLowHard | undefined: 106–259 non-finite ratios per group | 0 |
| DefHighHard, DefHighSecondary, RedHighAll | −1.1 ± 0.6, −0.0 ± 0.6, +0.5 ± 0.5 | 0.005–0.008 |
| RedHighHard (× 1.414, hard only) | −0.34 ± 0.11 | 0.16 |

The ratios are Herwig's own: `vpolhepmc` divides each HepMC weight by the nominal, which is the first entry. That
`genWeight` is a constant times XWGTUP on these events (0.0741) shows the first entry is the nominal. The
variations follow in alphabetical order (ThePEG's order, not the card's). Their medians are 0.002–0.43, the largest
values up to 2.6 × 10⁴, and some are negative. Verdict: **Herwig's shower-scale weights fail pilot 5.3** (N_eff/N far
below 0.1 in 9 of 10 groups; the one above, RedHighHard, has no explicit counterpart, and the groups that
do, DefHighAll and DefLowAll, cannot reproduce −0.49 and +0.93); H0 is produced without
them, and a Herwig scale variation needs explicit runs. They would also have cost time: a 5k-event H0 job takes
87 min with them and 29 min without (median of 4 jobs each).

## Pilot 5.6: error scale

Samples: s56P0 (nominal P0 with weights) and s56P1 (P1, the same physics without weights, other seeds) on the 40
stamped chunks of `TTsemi_tmpl0` (400k events, 79 142 W jets in the pT range); s56H0 (H0) on chunks 0–5 (59 991
events showered, 9 passed over by Herwig, 0 unaccounted) against s56P0 on the same chunks (s56P0c6). Shifts and
errors from `records.shiftWithError` (`pairBenchmark.py`, 200 Poisson replicas over LHE events, paired).

**σ of a ρ₀₀ shift between two showers of the same events**, P0 against its reseed, scaled to 4M by 1/√10
(plan: 0.004 at 4M for the nominal set):

| Set | σ(ρ₀₀) at 400k | at 4M |
|---|---|---|
| one-point, jet axis (nominal) | 0.0112 | 0.0035 |
| one-point, finite-boost form; two subjets; declustering (pair frame, soft drop) | 0.0109–0.0115 | 0.0034–0.0036 |
| one-point, charged only | 0.0127 | 0.0040 |
| pair moments n=1; charged | 0.0144; 0.0295 | 0.0046; 0.0093 |
| E2C n=1 all; charged | 0.0108; 0.0161 | 0.0034; 0.0051 |
| E2C n=0.5 all; charged | 0.0163; 0.0207 | 0.0052; 0.0065 |
| E2C n=2 all; charged | 0.0190; 0.0263 | 0.0060; 0.0083 |
| one-point + E2C n=1; one-point + declustering | 0.0109; 0.0107 | 0.0034 |

The other parameters of the nominal set at 4M: Re ρ₊₋ and Im ρ₊₋ 0.0014, Re D and Im D 0.0030. The reseed
shifts themselves are null: 70 control pulls over sets and parameters, rms 0.78 (null 68% band 0.73–1.21; the
quoted σ would be 1.3 times too small with probability 0.04). With 50 replicas the same σ came out 6–10% lower
(0.0105): replica noise; the 200-replica values are quoted. The nominal error scale is the plan's 0.004 within 12%,
smaller; the charged and n ≠ 1 sets cost up to 2.6 times more.

**Herwig row** (P0 → H0 on 60k events, 11 512 W jets; 50 replicas, σ known to about 10%; scaled to 4M by
√(11 512 / 791 000), the W jets of 4M P0 events):

| Set | P0 → H0 shift of ρ₀₀ at 60k | σ at 4M |
|---|---|---|
| one-point, jet axis (nominal) | +0.051 ± 0.028 | 0.0034 |
| one-point, finite-boost form; charged only | +0.114 ± 0.028; +0.101 ± 0.034 | 0.0034; 0.0041 |
| declustering (pair frame, soft drop) | +0.066 ± 0.030 | 0.0036 |
| pair moments n=1 | +0.021 ± 0.039 | 0.0047 |
| E2C n=1 all; charged | −0.002 ± 0.027; −0.145 ± 0.047 | 0.0032; 0.0056 |
| E2C n=0.5 all; charged | −0.295 ± 0.042; −0.297 ± 0.058 | 0.0051; 0.0070 |
| E2C n=2 all | +0.072 ± 0.051 | 0.0062 |

The σ of a Pythia → Herwig shift is close to that of a reseed shift (0.0034 against 0.0035 for the nominal set),
so the 4M error scale holds for the Herwig comparison too. The shifts themselves are the
generator dependence the analysis has to absorb; at 60k the soft-weighted E2C (n = 0.5) moves by −0.29 (7σ) and the
finite-boost one-point form by +0.11 (4σ), while the nominal one-point and E2C n=1 sets move by +0.05 ± 0.03 and
0.00 ± 0.03. Not a deliverable of this pilot; listed for step 1.

**The rms-1.9 pulls of `answers_herwig.md`** (`nullByChunk.py s56P0 s56P1`, 40 chunks of 10k, 200 replicas): the
per-chunk pulls of the shiftWithError shifts have rms 0.86 (ρ₀₀), 1.00, 0.93, 0.95, 0.83 (expected 1 ± 0.11), and the
paired naive P2 difference, the metric of `answers_herwig.md`, has rms 0.97. The full-sample reseed shift of ρ₀₀
is +0.0006 ± 0.0120. Planted defect (the reseed's events bootstrapped as if unpaired): the errors grow to 0.0162
and the pulls fall to rms 0.70, outside the null band. So on Pythia at 400k neither error is underestimated.

Herwig, where the 1.9 was seen (`nullByChunk.py s56H0 s56H0r`: H0 and its reseed, `--seed-offset 50`, on chunks 0–5,
60k events, 11 512 W jets, 6 chunks of 10k, 200 replicas): per-chunk pulls rms 1.44 (ρ₀₀), 0.77, 1.27, 0.69, 0.75
(expected 1 ± 0.29), naive P2 0.61; full-sample shift of ρ₀₀ −0.026 ± 0.033; 70 control pulls of `pairBenchmark`
rms 0.90 (null band 0.73–1.21). σ of a Herwig reseed shift of nominal ρ₀₀ scaled to 4M: 0.0037. Planted defect
(unpaired): the error grows to 0.045 and the pulls of four parameters fall to 0.54–0.95; with 6 chunks ρ₀₀'s rms
(1.09) does not separate: on 6 chunks the test has no power; with the controls it disfavoured 1.9 and left a
factor up to about 1.3 allowed (review item 6).

Settled on 34 more chunks (h40H0 and its reseed h40H0r, `--seed-offset 50`, tmpl0 chunks 6–39 of 5000 events,
170k events, 31 803 W jets; `S/null_h40.sh`, `S/combine_null.py`): per-chunk pulls rms 0.89 (ρ₀₀), 0.98, 0.94,
1.01, 1.03 (expected 1 ± 0.12), naive P2 1.10; with the 6 chunks above, 40 chunks, ρ₀₀ 0.99 and naive P2 1.04
(null 68% band 0.88–1.10). Planted defect (unpaired): rms 0.67–0.79, below the band, so the test now discriminates.
If the quoted errors were k times too small, P(rms ≤ observed) for ρ₀₀ would be 0.06 at k = 1.2, 0.016 at 1.3 and
10⁻⁶ at 1.9: k < 1.22 at 95%. Full-sample shift of ρ₀₀ −0.0038 ± 0.0188, σ at 4M 0.0038. **No factor is applied
to the Herwig errors**; the 1.9 of `answers_herwig.md` does not recur [I: a fluctuation of 5 chunks, 2.8σ above
1 ± 0.32, or specific to that study's setup].

Open: the full-sample controls (70 pulls) have rms 1.22, just above the null 68% band (0.73–1.21), from one shift:
Re D of the one-point and declustering sets moves by −0.049 ± 0.016 (−3.0 to −3.4σ; largest |pull| 3.38, p = 0.02
under the null for 7.8 effective pulls), common to the chunks (mean per-chunk pull −0.45 ± 0.17, rms 1.01; s56:
−0.017 ± 0.029). The two samples differ only in their seeds (same code tarball, binaries, card, LHE). [I: a 2.3σ
fluctuation after the trial factor; test: a second reseed of the 34 chunks, about 20–28 CPU-h, not run.]

## Production recipe: tier 1 at 4M (not submitted)

Inputs: the boosted LHE production of `pilot_lhe.md` (`vgBoostedP`, 995 chunks of about 4020 records, 4.0M), on EOS
as `vgBoostedP/vgBoostedP_<C>.lhe.gz`, with σ in `vgBoostedP_lhe.json` (`sigma_pb`, written by its merge); on
2026-12-12 only chunks 0–4 exist. The colour-singlet pair (tier 1 row E2) showers `vgQQS/vgQQSO_<C>` and
`vgQQSS_<C>` (46 chunks each). Binaries: `bash build.sh <dir> test` in the LCG_109 view, then `--bin <dir>`; the
code and cards travel with the job (`code.tgz` is rewritten at each submission: no code change between the pilot
and the rest, or the pilot's records are remade as `<name>_<C>_<p>_records.r<N>.tar`, which the merge takes in place
of the job's tar). Before each submission: `eosquota -g lpcpfnano` (0.56 TB below) and the proxy (`voms-proxy-init`,
`--proxy-hours` covering the longest job).

```
cd analysis/studies/vpol/gen        # LCG_109 view
E=root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-lhe
L=$E/vgBoostedP
D=/store/group/lpcpfnano/srothman/boostedV/<YYYYMMDD>_vpolshower
S=<sigma_pb of vgBoostedP_lhe.json>
F="--records --chunk-events 4100 --bin <dir>"     # 4100: above the largest number of records in a chunk

# 1. pilot: chunk 0 of every sample, one job each (H0 and H1 with the guard HepMC file); inspect, then step 2
python3 submit_shower.py P0 --lhe $L/vgBoostedP_0.lhe.gz --name t1P0 --partons $F --dest $D/t1P0
for c in P1 P2 P3 P4 P5 P6 P7 P8; do
  python3 submit_shower.py $c --lhe $L/vgBoostedP_0.lhe.gz --name t1$c $F --dest $D/t1$c
done
for c in H0 H1; do                  # Herwig needs sigma at submission (Meta.sigmaGen_mb)
  python3 submit_shower.py $c --lhe $L/vgBoostedP_0.lhe.gz --name t1$c --sigma $S --guard $F --dest $D/t1$c
done
python3 submit_shower.py H0 --lhe $L/vgBoostedP_0.lhe.gz --name t1H0r --seed-offset 50 --sigma $S $F --dest $D/t1H0r

# 2. the rest (chunk ranges; each command first with --dry-run)
python3 submit_shower.py P0 --lhe $L/vgBoostedP_{1..994}.lhe.gz --name t1P0 --partons $F --dest $D/t1P0
for c in P1 P2 P3 P4 P5 P6 P7 P8; do
  python3 submit_shower.py $c --lhe $L/vgBoostedP_{1..994}.lhe.gz --name t1$c $F --dest $D/t1$c
done
for c in H0 H1; do
  python3 submit_shower.py $c --lhe $L/vgBoostedP_{1..994}.lhe.gz --name t1$c --sigma $S $F --dest $D/t1$c
done
python3 submit_shower.py H0 --lhe $L/vgBoostedP_{1..99}.lhe.gz --name t1H0r --seed-offset 50 --sigma $S $F \
  --dest $D/t1H0r                   # the H0 reseed: chunks 0-99 only

# 3. the colour-singlet pair (Pythia, P0 card): the same job seeds (same card, chunk, part, no --seed-offset) and the
#    same per-event seeds (--seed-replica 0); chunk 0 of both first, then 1-45
Q=<the largest number of records of a vgQQSO chunk, from its _lhe.json>
for p in SO SS; do
  python3 submit_shower.py P0 --lhe $E/vgQQS/vgQQ${p}_0.lhe.gz --name qq${p}_P0 --seed-replica 0 --records \
    --chunk-events $Q --bin <dir> --dest $D/qq${p}_P0
done
for p in SO SS; do
  python3 submit_shower.py P0 --lhe $E/vgQQS/vgQQ${p}_{1..45}.lhe.gz --name qq${p}_P0 --seed-replica 0 --records \
    --chunk-events $Q --bin <dir> --dest $D/qq${p}_P0
done

# 4. one condor merge per sample into the group records area (records.EOS_DIRS); sigma required for every sample
for c in P0 P1 P2 P3 P4 P5 P6 P7 P8 H0 H1 H0r; do
  python3 submit_shower.py ${c:0:2} --name t1$c --merge records --dest $D/t1$c --sigma $S
done
for p in SO SS; do
  python3 submit_shower.py P0 --name qq${p}_P0 --merge records --dest $D/qq${p}_P0 --sigma 3.283663275535262
  # sigma of vgQQS (no merged json): sum of sum_w over sum of records_in of its 46 chunk counts, 403 499 events
done
```

- No `--stamp`: the chunk files carry their ids. `--sigma` at the submission of H0, H0r and H1 (the job stops
  without it) and at every merge; H0 without shower weights (pilot 5.3); H1 with the b at 4.18 GeV (`cards/H1.in`).
- Pilot inspection (step 1), every sample: `validate_shower.py ids <file> <lhe>` (0 mismatches, 0 unaccounted, 0
  missing), `truth` (Pythia; H0 with `--hepmc`, the guard; H1 with `--dipole --hepmc`), `labelCheck.py`, the
  records' row counts; criteria of the validations table (soft events per W decay, window relative to the b mass).
- The qqSO/qqSS pair: the same card, chunk numbers and parts give the same job seed (`1000·(crc32(card) mod 900) +
  100 C + part`), `--seed-replica 0` the same per-event seeds; the pilot chunk of both is compared with
  `showerval.identicalEvents` on its octet events before the rest.
- Job size: one job per chunk and no `--parts`: P0 10 min, P1–P8 2.5–7 min, H0 19–34 min, H1 84–99 min of
  generation, plus 0.7–1 min of records. The Pythia jobs are short (9 × 995 jobs of 3–11 min); grouping chunks into
  one job is not implemented.
- Memory: 2 × (425 + 0.10 · 4100) = 1670 MB for Pythia, 2000 MB for Herwig; measured peaks on full production
  chunks 582–810 MB (P1, P5, P4), 340 (H0, 1000 events), 438 (H1). Disk: 3 GB requested, at most 0.35 GB used.
- Merge: one job per sample, 71 min and 0.6 CPU-h for the 995 tars of t1P1. Disk request 1.5 × the tars + 1 GB
  (t1P1 ran with 1.3 ×: 19.4 GB, peak 17.9 GB), cmswn2269 excluded. Memory 2000 MB (743 MB used on t1P1). The tars stay on EOS (a deletion is the user's); of a chunk with
  remade records (`.r<N>.tar`) the merge reads the highest N only and lists what it read in the merged meta
  (`sourceTars`, `supersededTars`).
- Seeds: distinct within a card, different between two cards on the same chunk; t1H0r differs from t1H0 by 50.
  Logs: `scratch_claude/prod_shower/condor/<name>/` (small; the outputs go to EOS only).

**Cost at 4M**, from the jobs on production chunks (generation per event; records 11–17 ms per event):

| Sample | ms per event | CPU-h | Events file | Records |
|---|---|---|---|---|
| P0 | 148 (prodP0, 2000 events) | 164 + 17 | 8.16 kB, 33 GB | 14 GB |
| P1 | 36 (costP1, 4046) | 40 + 12 | 5.37 kB, 22 GB | 14 GB |
| P4 (CR1) | 106 (costP4) | 118 + 16 | 22 GB | 14 GB |
| P5 (CR2) | 54 (costP5) | 60 + 12 | 22 GB | 14 GB |
| P2, P3, P6, P7, P8 | [I: 36–54, as P1–P5; not run on production events] | 5 × (40–60 + 12) | 5 × 22 GB | 5 × 14 GB |
| H0 | 284–502 (four jobs on different nodes; 356 on prodH0) | 316–558 + 11 | 4.62 kB, 19 GB | 14 GB |
| H0r (100 chunks, 0.4M) | as H0 | 32–56 + 1 | 1.9 GB | 1.4 GB |
| H1 | 1250–1480 (1000-event jobs: prodH1b 1250, prodH1c 1360, dipH1b418 1480, three nodes) | 1390–1640 + 19 | 4.83 kB, 19 GB | 14 GB |
| merges | | < 15 | | merged copy: 157 GB |

Total about 2 480–3 100 CPU-h against the plan's 2 200–2 550 (tier 1 and records): over by up to 20% (P0 and P4 on boosted events, H1, the added H0r). EOS: 249 GB of shower files (plan
0.21 TB), 157 GB of records tars and 157 GB of merged records (plan 0.12 TB): 0.56 TB, the tars kept. The records
are 3.5 kB per event (production events carry the 297 LHE weights), against 2.9 kB on tmpl0. The colour-singlet
pair (400k events each, P0 at 148 ms) adds about 2 × 18 CPU-h and 2 × 5 GB.

## Tier-1 pilots (step 1, Pythia)

Chunk 0 of `vgBoostedP` (4047 events) for P0–P8 by step 1 of the recipe (`t1P<k>`, lead, 2026-12-12; build3), all
nine jobs ended normally. Inspection on the files read back from EOS (S `t1_inspect.sh`, `t1_table.py`): ids against
the LHE chunk, truth (soft window relative to the b mass), `labelCheck.py` (P1–P8 against t1P0, t1P0 against
prodP0), records (rows, alignment, event ids, LHE weights), TIMING lines, condor peaks, EOS sizes.

| | ids mismatch / lost | sums max | soft q99 (worst W decay); sides > 10⁻⁴ | lepton out | labels: lepW, bTop / expected | jet rows; PS groups | ms/event; records s | peak MB | kB/event: file, tar |
|---|---|---|---|---|---|---|---|---|---|
| P0 | 0 / 0 | 9.3e-8 | 6.4e-6; 4/1855 | 0.22% | 1.00, 0.950/0.938 | 4257; 59 | 96; 45 | 681 | 8.12, 3.90 |
| P1 | 0 / 0 | 9.9e-8 | 1.7e-6; 5/1848 | 0.32% | 1.00, 0.947/0.935 | 4246; 0 | 47; 56 | 724 | 5.35, 3.60 |
| P2 | 0 / 0 | 1.0e-7 | 2.8e-5; 2/1876 | 0.35% | 1.00, 0.948/0.937 | 4164; 0 | 58; 67 | 792 | 5.40, 3.56 |
| P3 | 0 / 0 | 1.0e-7 | 1.1e-5; 3/1810 | 0.35% | 1.00, 0.945/0.931 | 4229; 0 | 49; 58 | 748 | 5.41, 3.59 |
| P4 | 0 / 0 | 9.0e-8 | 3.8e-6; 3/1830 | 0.35% | 1.00, 0.940/0.934 | 4235; 0 | 76; 40 | 839 | 5.42, 3.60 |
| P5 | 0 / 0 | 9.1e-8 | 1.3e-5; 5/1909 | 0.40% | 1.00, 0.948/0.932 | 4234; 0 | 49; 42 | 689 | 5.35, 3.60 |
| P6 | 0 / 0 | 1.1e-7 | 8.8e-6; 1/1745 | 0.40% | 1.00, 0.950/0.937 | 4198; 0 | 31; 42 | 722 | 5.36, 3.58 |
| P7 | 0 / 0 | 9.6e-8 | 1.8e-5; 4/1877 | 0.35% | 1.00, 0.947/0.934 | 4280; 0 | 37; 43 | 642 | 5.48, 3.62 |
| P8 | 0 / 0 | 9.2e-8 | 4.8e-5; 12/1857 | 0.07% | 1.00, 0.949/0.938 | 4198; 0 | 57; 58 | 785 | 5.30, 3.58 |

Every criterion of the validations table passes on every sample (momentum flag 0, labels pass, tt = lhe = events =
4047 rows, jet kinds aligned, 297 LHE weights finite, PS groups as the cards: 59 for P0, none for P1–P8). Against the
cost table: 556 CPU-h of generation and 130 of records at 4M for the nine (table: about 700–800); 205 GB of shower
files (209) and 131 GB of tars (126), so the EOS total stays at about 0.56 TB; peaks 642–839 MB of 1670 requested,
disk 68–77 MB of 3 GB.

**Infinite finite-boost forms (fixed).** t1P4 row 3016 (event 2895, jet 0, unmatched) had `E3d__P2x`, `sDx` = −inf:
a 276-GeV muon jet (four constituents; FastJet mass 0.1058 GeV, m/E = 1.34 × 10⁻⁴ in double precision) whose m/E,
recomputed by `make_variants.variants` from the float32 constituents as √max(E² − p², 0)/E, came out 0: E² − p² =
−0.031 GeV² for m² = 0.011, the muon's own e² − p² from its float32 (e, pT, η) being −0.042 GeV² instead of +0.011
(a rounding of about 10⁻⁷ E²; S `moe_cause.py`). The same construction gives the decl2 forms (`eventRecords.ak8Variants`) and the W
candidates of `top3` (`mergedVariants`, a pair of subjets). Fix: `bvana.polar.massOverE(m², E)` returns NaN where m²
< 10⁻⁵ E² (m/E < 3.2 × 10⁻³), used at the three places and at the two outside the shower chain with the same W-pair
construction, `make_merged.py` and `ttRecoRecords.top3Rows` (review item 3). NaN, not the jet's own double-precision mass: the finite-boost
forms divide by (m/E)², and a jet without a resolved mass (one massless particle, a lepton or photon jet) has no boost
to define them; computing m/E more exactly would turn −inf into large finite noise for such jets, and the W-candidate
pairs have no stored mass. Above the cut the stored m/E agrees with the jet mass to 0.4% on every records file below;
the cut and the jet mass classify every row alike. Known-answer test `tests/test_massOverE.py`: a boosted W → qq̄
from float32 constituents (E up to 11 TeV) gives m/E to 10⁻³ and P2x = P₂(cos θ*) to 2 × 10⁻³ (a cut of 10⁻⁴ E²
already fails it); the muon jet (rounding larger than m²,
asserted) and a one-photon jet give NaN, the E-weighted forms stay finite; it fails on the old line (jet_mOverE 0).
Through `ak8Variants` and `mergedVariants` (ntuple readers mocked): decl2 P2x of a W → qq̄ jet and the `bTruth` W
pair of a W + b jet equal P₂(cos θ*) to 10⁻³, and the muon jet's decl2 and `top3` forms are NaN; reverting either
site fails it (S `mut_sites.sh`). The two outside sites are bit-identical above the cut by construction (the same
√max(m², 0)/E; neither has a test); `ttRecoRecords` reads the NANO constituents at full float precision
(`precision: -1` of the RecoJet table in `Vpol_tt_semi_pilot.yaml`), so the float32 rounding behind the cut is the
same. In the full-simulation records (pilot2 and pilot3, with and without b veto; 8.26M `top3` rows, old code) no
row has an infinite P2x and about 52 W pairs fall below the cut (m/E estimated from the pair mass and pT with the jet
η; none the correct pair; S `reco_top3_scan.py`): they become NaN when those records are next made.

Rows below the cut: in the nine pilots 3 jets (P4 the muon jet, P7 a 0.5-MeV photon jet whose old m/E was 94 times
the true one, P8 a 1.7-GeV jet) and 5 W candidates of `top3` (pair masses 0.07–0.39 GeV); within a factor 10 of the
muon jet (m/E < 1.34 × 10⁻³) only the first two. In the 400k pilot records (old code): s56P0 51 rows within a
factor 10, 59 below the cut (18 with m/E 0 and −inf), s56P1 33 / 43 (8), s56H0 18 / 21 (6), s56H0r 9 / 14 (5),
s56P0c6 7 / 9 (1), fmtP0 2 / 2. None of these rows is matched to a V but one of s56H0, and none can pass the reader's
soft-drop window (65–105 GeV): no analysed row changes. The nine pilot records remade with the fixed code from
their shower files (vpolrecluster and slim_records as in the job, LCG_109; the old code reproduces the job's t1P4 tar
bit for bit) are bit-identical to the jobs' tars in every column of every kind except those rows: P0, P2, P5, P6
unchanged; P1, P3, P4, P7, P8 differ only in the P2x and sDx columns of the rows above (S `rec_diff.py`,
`rec_diff_rows.py`). Their remade records are on EOS as `t1P<k>_0_0_records.r1.tar` (k = 1, 3, 4, 7, 8; read back
byte-identical), next to the job's tars, which are kept; `submit_shower.py --merge` takes the highest `.r<N>` of a
chunk instead of its job tar (`selectTars`, known-answer test `tests/test_submitShower.py`, which fails on a lexical
revision order, on the lowest revision, on an unanchored name and without the chunk filter, S `mut_select.sh`) and
writes the merged tars' names to the merged meta (`sourceTars`, `supersededTars`; the superseded ones are also
printed in the merge log). Nothing on EOS was overwritten or deleted.

**P8 soft-event tail: reseed test.** Prediction, written before the jobs ran: the other eight samples have 27 of
14 950 soft sides above 10⁻⁴ (0.18%), so a reseeded P8 on chunk 0 and P8 on chunks 1–4 should give about 0.2%,
i.e. about 3–4 of about 1850 soft sides per chunk (Poisson 95% range 0–8); a P8 effect would repeat at about 0.65%
(about 12 per chunk) on every chunk. Jobs `p8r` (`--seed-offset 50`, chunks 0–4, no records) under the pilot
directory, 0.2 CPU-h. Result: 0/1802, 4/1741, 3/1878, 2/1831, 0/1796 (chunks 0–4; q99 ≤ 1.0 × 10⁻⁵; ids 0
mismatches, 0 lost): 9 of 9048 (0.10%) against 16 expected at 0.18% and 59 under a P8 effect. The P8 effect is
excluded, and so are the events of chunk 0 (reseeded: 0). Nothing else was found in t1P8 (review
`20261212-moe-fix.md` item 4: one job seed, no restart, 12 distinct events, 5 hadronic and 7 leptonic sides,
|Δcos θ*| 1.0–3.1 × 10⁻⁴, just above the threshold). **Prediction for step 2**, checked at its read: the fraction of
soft sides above 10⁻⁴ in the 4M P8 sample equals that of the other samples within its Poisson error. At its read
(next section) the rate of the 4M samples is 0.248% ± 0.006%, not the 0.18% of these pilots: against it, t1P8 chunk 0
(12 of 1 857, μ = 4.6) has P(≥ 12) = 2.9 × 10⁻³, and p8r (9 of 9 048, μ = 22.4) P(≤ 9) = 1.1 × 10⁻³; the reseed tests
of the next section show that the seed offset is not the cause.

## Tier 1 step 2, Pythia

Step 2 of the recipe for P0–P8 (`t1P<k>`, lead, 2026-12-12 22:00–22:26, code at HEAD, build3): chunks 1–994 of
`vgBoostedP` except 62, 63, 64, 630 and 990 (LHE jobs still running; to be showered later under the same names), 989
jobs per sample. Not merged yet. Checks (S `s2_logs.py`, `s2_eos.sh`, `s2_history.sh`, `s2_summary.py`,
`s2_softchunks.py`; content on condor, `s2_job.sh` running `s2_chunk.py`):
- every job: the .done file, the TIMING lines, vpolgen's segment lines, stderr, the number of events against the LHE
  chunk's `events_out`, and `condor_history` (exit code, starts, CPU, memory);
- EOS: the shower file and the records tar of every chunk, bytes per event within a factor 1.5 of the median;
- content, on the same random 50 chunks in every sample (numpy seed 20261213), on chunks 1–4 (those of the P8
  reseed), and on the two chunks with a time-limit restart: ids and lost events against the LHE chunk, soft sides
  above 10⁻⁴ (`showerval.softEvents`, the window relative to the b mass), and in the records (S `s2_nan.py`) every
  ±inf, and the NaN rule of the finite-boost forms: P2x and sDx_cos/sin (which divide by (m/E)²) NaN exactly below
  the cut m² < 10⁻⁵ E², Dx_cos/sin (= D/β) finite, for the jet forms (`variants` E3d, `wide` decl2: the cut by
  `jet_mOverE`, itself checked against the jet's mass, pT and η within ± 20%) and the W pairs of `top3` (`mass`,
  `bTruth`: no stored E, so the pair's m²/E² from its mass and pT with the jet's η). On the pre-fix job tar of t1P4
  chunk 0 the check fails (a finite m/E below the cut, two W pairs finite below 3 × 10⁻⁶, nine infinite columns).

| | events (= `events_out`) | ids, lost (54 chunks) | soft sides > 10⁻⁴ (50 chunks) | m/E NaN rows (50 chunks); off the NaN rule; ±inf | generation ms/event, median (5–95%) | CPU-h | peak MB | B/event: file, tar | GB: files, tars |
|---|---|---|---|---|---|---|---|---|---|
| P0 | 3 974 260 | 0, 0 | 253/90 624 = 0.279% | 15; 0; 0 | 116 (88–153) | 139.3 | 878 | 8175, 3838 | 32.5, 15.3 |
| P1 | 3 974 260 | 0, 0 | 228/90 486 = 0.252% | 18; 0; 0 | 35 (27–47) | 48.7 | 888 | 5378, 3540 | 21.4, 14.1 |
| P2 | 3 974 260 | 0, 0 | 219/90 623 = 0.242% | 25; 0; 0 | 38 (27–47) | 49.2 | 888 | 5373, 3544 | 21.4, 14.1 |
| P3 | 3 974 260 | 0, 0 | 222/90 910 = 0.244% | 22; 0; 0 | 35 (27–47) | 49.2 | 920 | 5384, 3541 | 21.4, 14.1 |
| P4 | 3 974 258 (2 time limits) | 0, 0 | 235/90 726 = 0.259% | 24; 0; 0 | 82 (67–110) | 103.4 | 886 | 5418, 3541 | 21.6, 14.1 |
| P5 | 3 974 260 | 0, 0 | 230/90 339 = 0.255% | 31; 0; 0 | 56 (45–81) | 73.5 | 910 | 5348, 3542 | 21.3, 14.1 |
| P6 | 3 974 260 | 0, 0 | 222/90 757 = 0.245% | 29; 0; 0 | 31 (27–47) | 46.7 | 852 | 5375, 3540 | 21.4, 14.1 |
| P7 | 3 974 260 | 0, 0 | 214/90 615 = 0.236% | 22; 0; 0 | 41 (29–50) | 51.6 | 948 | 5454, 3545 | 21.7, 14.1 |
| P8 | 3 974 260 | 0, 0 | 199/90 583 = 0.220% | 22; 0; 0 | 34 (25–44) | 45.3 | 857 | 5270, 3536 | 21.0, 14.1 |

Events and CPU-h are step 2 only; ms/event includes the chunk-0 job; the GB are the EOS directories, chunk 0 and its
`.r1` tar included.

**Completeness.** All 8 901 jobs ended with exit code 0 at their first start (`condor_history` on lpcschedd4, 5 and
6: one start each; no hold on lpcschedd4, the other two not queried for holds); every (chunk, part) has its shower file and records tar on EOS, no size outlier. The
submission was spread over three schedds that wrote to the same `condor.log` per sample: the logs of P4–P8 are
interleaved and contain NUL bytes (6–124 kB), so they are not usable for counting; `condor_history` and the per-job
files are. Every job's events equal its LHE chunk's `events_out`, except t1P4 chunks 708 and 993, which each hit
vpolgen's event time limit once (LHE positions 1565 and 1061, after a `SimpleSpaceShower` "stuck in loop" error) and
restarted in a second segment: 4024 of 4025 and 4037 of 4038 events, the dropped event counted in `Meta.timeout`
(lost: 0 unaccounted, 0 missing). Two jobs ran on the known slow nodes (t1P1 chunk 602 on cmswn2254, 270 ms/event and
22 min of records; t1P3 chunk 686 on cmswn2245, 417 ms/event and 32 min of records, the last job to end); both
outputs are complete. No chunk needs a rerun.

**ids and records.** 0 mismatches, 0 not in the LHE file, 0 repeated, 0 unaccounted, 0 missing on all 54 + 2 chunks
of every sample. The only infinities are `wide` `near__dRmin` = +inf (69–72 rows per chunk, no AK4 jet nearby, by
design). On the 54 chunks of every sample (56 for P4; 222k jet rows each), the NaN rule holds without exception:
- `jet_mOverE` NaN in 16–34 rows per sample, exactly the jets below the cut;
- E3d P2x, sDx NaN exactly on those rows; decl2 likewise on 6–22 rows, the others below the cut (9–15) having no
  decl2 estimator at all (fewer than two subjets: P2 NaN too);
- `top3`: 4–9 `mass` and 14–33 `bTruth` W pairs NaN, all with the pair's m²/E² below 1.0 × 10⁻⁵ (largest 9.9 ×
  10⁻⁶), every finite pair above (smallest 1.0 × 10⁻⁵): the cut, seen through the jet's η;
- Dx_cos/sin never NaN where an estimator exists.

**Soft sides.** The nine samples agree with each other (χ² 7.9 for 8 degrees of freedom, p = 0.44) and the 50 chunks
with each other (χ² 49.4 / 49): 2 022 of 815 663 soft sides above 10⁻⁴, 0.248% ± 0.006%, hadronic W decays 0.21%,
leptonic 0.28%. The fraction above 10⁻⁴ is below 0.3% in every sample and every W-decay kind, so the criterion q99 <
10⁻⁴ per W decay passes everywhere (single-chunk q99 reaches 1.0–1.2 × 10⁻⁴ in P1, P4, P5, as expected for about 450
sides per chunk and decay kind at this rate). Against the step-2 prediction:
- the P8 effect is excluded: P8 has 0.220%, not about 0.65%;
- P8 against the pooled P0–P7 (0.251%, 1 823 of 725 080): 199 observed for 227.7 expected, P(≤ 199) = 0.029 (1.9σ
  low, one-sided); among nine samples P8 is the lowest, which the homogeneity test does not single out;
- the 0.18% of the step-1 pilots was low: 27 of 14 950 for 37.1 expected at the 4M rate (P = 0.053), and the P8
  reseed p8r 9 of 9 048 for 22.4 (P(≤ 9) = 1.1 × 10⁻³, 3.1σ). Chunk dependence is excluded: step 2 on chunks 1–4
  gives 150 of 65 930 (0.228%) over the nine samples, and chunks 0–4 have the LHE provenance of the rest (vibegraph
  762c7ed, grid, cards). The 4M rate, 0.248%, is the reference wherever the soft-side tail is quoted.

**Reseed tests: is p8r low because of `--seed-offset`?** p8r and t1P8 differ only in the job seed: the submit files
(seed, records on/off, memory request), `job.sh`, the binaries (build3 of 2026-12-12 00:50) and the P8 card are the
same, and so is the Meta of the shower files (`codeVersion` 5c817c1bc6df0855, `settingsHash` e162a72607e2c982,
`seedPerEvent` 0, events, LHE positions, σ, weight sums; only `seed` differs, by 50). `code.tgz` differs only in the
m/E fix and `submit_shower.py`, which the shower does not read. The offset enters only as `seed + offset` (`job.sh`
passes `--seed` to vpolgen). Both are counted by the same script and window (`t1_soft.py`, as `showerval.softEvents`:
the step-2 check gives the same 19 of 7 209 on t1P8 chunks 1–4). Two tests, each with its prediction written before
the jobs ran (S `submit_pilots.sh` groups `reseed2`, `reseed3`; `r2_check.sh`, `r3_job.sh`, `r3_sum.py`; jobs under
the pilot directory, no records; ids 0 mismatches and 0 lost on the 15 files of test 1):
1. P8 at offset 60, P1 at offsets 60 and 50, chunks 0–4. Prediction: 0.25% of about 9 000 sides, 22 ± 5 each (95%
   range 13–32); below 13 in two of three, or a sum below 50, would point to the offset.
2. P8 and P1 at offset 50 (the offset of p8r and of H0r) on chunks 5–24. Prediction: 90 ± 9.5 each; an offset-50
   effect at the rate of p8r + p1r (0.14%) would give about 50, 4σ away.

| Chunks | Sample | offset 0 (tier 1) | offset 50 | offset 60 |
|---|---|---|---|---|
| 0–4 | P8 | 31 / 9 066 (chunk 0: 12) | 9 / 9 048 (p8r) | 18 / 8 931 (p8s) |
| 0–4 | P1 | 17 / 9 173 | 16 / 9 094 (p1r) | 25 / 9 132 (p1s) |
| 5–24 | P8 | 77 / 35 864 (0.215%) | 89 / 36 132 (p8u, 0.246%) | |
| 5–24 | P1 | 93 / 36 005 (0.258%) | 107 / 36 261 (p1u, 0.295%) | |

Both predictions hold. Test 1: 18, 25, 16, all in 13–32, sum 59 for 67.3. Test 2: 89 and 107 for 89.6 and 89.9
(p1u 1.7σ high); an offset-50 effect is excluded (about 50 expected under it). Offset 50 over all its runs: 221 of
90 535 sides (0.244%, 224.5 expected). The seed offset does not change the physics, and H0r's `--seed-offset 50`
needs no change. p8r stays a low count (P = 1.1 × 10⁻³) with no cause other than its random numbers, as t1P8 chunk 0
stays a high one (P = 2.9 × 10⁻³). These are the two extremes of the about 30 counts of this kind examined in steps 1
and 2, which makes their probabilities less unusual than they look. Tier-1 P8 on chunks 0–24 (108 of 44 930, 0.240%)
agrees with the 4M rate. Cost 2.1 CPU-h (15 + 40 jobs), about 1.2 GB under the pilot directory.

**Cost.** 606.9 CPU-h (condor) for the 989 jobs per sample (P2, P3, P6, P7, P8 46–52 each), against about 700–800
in the cost table: P0 139 (table 181), P4 103 (134), P5 74 (72), P1 49 (52). Generation per event: P0 116 ms (table
148), P4 82 (106), P5 56 (54), P1 35 (36); records 11–12 ms per event (median). Memory peaks 852–948 MB of 1670
requested. EOS: 203.6 GB of shower files and 128.0 GB of tars (table: 209 and 126 for the nine at 995 chunks), so
the 0.56 TB of the estimate holds. The check itself: 31 condor jobs, about 1.3 CPU-h; nothing on NFS beyond 1 MB
of logs and JSON lines (`scratch_claude/prod_shower/condor/s2check*`).

**The five late chunks** (62, 63, 64, 630, 990; 45 jobs, lead, 2026-12-13 04:05, after the LHE merge: 995 chunks,
3 998 419 events, σ = 11.860 pb): every job exit code 0 at its first start, shower file and tar on EOS, events =
`events_out`; content of all 45 (S `s2late_submit.sh`): ids 0 mismatches, 0 unaccounted, 0 missing, no time limit,
NaN rule 0 exceptions, only `near__dRmin` infinite, soft sides 196 of 81 464 above 10⁻⁴ (0.241%). **All nine Pythia
samples are complete on 995 chunks**: 3 998 419 events each (t1P4 3 998 417, the two time limits); 609.9 CPU-h in
all; EOS 204.6 GB of shower files and 128.7 GB of tars.

## Tier 1, Herwig pilots (step 1)

Chunk 0 of `vgBoostedP` (4047 LHE events) by step 1 of the recipe (lead, 2026-12-13 04:05, build3, `--sigma
11.860333781338408`): t1H0 and t1H1 with `--guard`, t1H0r with `--seed-offset 50` (no guard, the FIFO path of the
ranges). Inspection on the files read back from EOS (S `h1_inspect.sh`; `validate_shower.py ids`, `truth` with
`--hepmc` for H0, `--dipole --hepmc` for H1; `labelCheck.py` against t1P0; `t1_records.py`; `s2_nan.py`; `r2_meta.py`;
`hepmc_bmass.py`; `h1_pair.py`, `h1_passed.py`; `condor_history`).

| | t1H0 | t1H1 | t1H0r | criterion |
|---|---|---|---|---|
| events; LHE events passed over | 4046; 1 (index 2758) | 4046; 1 (index 2035) | 4047; 0 | — |
| ids mismatch; lost unaccounted, missing | 0; 0, 0 | 0; 0, 0 | 0; 0, 0 | 0 — pass |
| guard (14 roles, 4046 paired), over 10⁻⁴ | 0 (max 5.8 × 10⁻⁸) | 0 (max 5.7 × 10⁻⁸) | (no guard) | 0 — pass |
| W sums, max relative | 8.6 × 10⁻⁸ | 8.7 × 10⁻⁸ | 9.7 × 10⁻⁸ | ~10⁻⁷ — pass |
| soft sides > 10⁻⁴: leptonic; hadronic (top, antitop) | 0/1304; 21/1346 = 1.56% (2.06%, 1.12%) | (dipole: not applied) | 0/1317; 21/1335 = 1.57% (2.40%, 0.75%) | lep 0, had ≤ 2% — pass (see below) |
| dipole: top − (b + W) above 1 GeV, lep, had; W turn q99 | — | 32%, 43%; 3.3 × 10⁻⁷ rad | — | 20–50% — pass |
| lepton outside; momentum flag | 0.27%; 0 | 0%; 0 | 0.44%; 0 | — ; 0 — pass |
| labels: lepW, bTop / expected | 1.00, 0.947/0.944 | 1.00, 0.855/0.842 | 1.00, 0.951/0.947 | pass (all five tests) |
| b quarks entering clusters (HepMC) | 8 134 from a top, 440 others, all at 5.0 GeV | 8 292 from a top, 1 338 others, all at 4.085 GeV | — | H1: 4.085 — pass |
| records: jet rows aligned; tt, lhe rows; LHE weights; PS groups | yes; 4046, 4047; 297 finite; 0 | yes; 4046, 4047; 297 finite; 0 | yes; 4047, 4047; 297 finite; 0 | pass |
| NaN rule (rows below the cut), ±inf | 0 exceptions (3), `near__dRmin` only | 0 (2), idem | 0 (1), idem | pass |
| Meta: sigmaGen_mb; seed; settingsHash | 1.18603 × 10⁻⁸; 10000; 266766dd | 1.18603 × 10⁻⁸; 892000; e8849e2b | 1.18603 × 10⁻⁸; 10050; 266766dd | σ = 11.860 pb — pass |
| generation ms/event; records s; CPU s; wall s | 330; 31; 1318; 1384 | 924; 37; 3735; 3798 | 317; 34; 1256; 1335 | — |
| peak MB / requested; disk | 434 / 2000; 1.5 GB (HepMC kept) | 540 / 2000; 1.5 GB | 717 / 2000; 75 MB | pass |
| kB/event: file, tar | 4.61, 3.46 | 4.79, 3.53 | 4.59, 3.44 | table 4.62, 4.83 |

- **H0r against H0**: the 4046 ids of t1H0 are those of t1H0r, in the same order (t1H0r also has 2758, which H0
  passed over); seeds 10050 against 10000 (the offset); same `settingsHash` and `codeVersion`; different showers.
- **Passed-over events**: Herwig dropped one LHE event in each guard job (H0 index 2758, H1 2035; not in H0r). This is
  accounted in `Meta.lhePassed` (lost: 0 unaccounted). The records keep all 4047 LHE rows. The reader joins them on
  hard-process momenta (`lheTruth.match`), so the passed event is simply unmatched, like the six events at W-mass rounding edges
  (t1P0 has seven such).
- **Hadronic soft tail of H0**: all 21 outliers of t1H0 have a first-vertex gluon above 0.05 of the W pair mass in
  the HepMC record (S `hepmc_hardfirst.py`; 18 above 0.2, 20 above 0.1). This is the hard matrix-element correction
  of section "Herwig on the production LHE".
  - The rate, 21 + 21 of 2 681 hadronic soft sides (1.57%, H0 and H0r on the same events), is above the 26 of 2 937
    (0.89%) of prodH0 and mec2H0, at Fisher p = 0.02 (2.3σ). Card, settings hash and code version are identical,
    and the same counting script reproduces the 26.
  - Over the five files (prodH0, mec2H0 chunks 1 and 2, t1H0, t1H0r) the counts per soft side are homogeneous (χ²
    7.4 for 4, p = 0.12), with mec2H0 chunk 1 the low one.
  - The criterion, ≤ 2% of the hadronic soft sides, as set on the pooled sides, passes. Per top or antitop side
    (about 650 sides, σ ≈ 0.5%) one side of each job is above 2% (2.06%, 2.40%). The rate is measured again at
    4M by step 2.
- **H0's b mass**: the b quarks enter Herwig's clusters at 5.0 GeV in H0 (angular ordered), against H1's 4.085.
  This is reported only; the review's item 13 concerned H1.

**Herwig ranges (step 2): they can be submitted.** Every check passes. The ranges run without `--guard` (the FIFO
path of t1H0r) and are exactly the recipe's commands with `S = 11.860333781338408`: H0 and H1 on chunks 1–994, H0r on
1–99.

Measured cost, at the pilot's CPU per chunk:

| Sample | CPU per chunk | CPU at the range | table | EOS: files + tars |
|---|---|---|---|---|
| H0 | 0.366 h | 364 CPU-h | 327–569 | 18.4 + 13.8 GB |
| H1 | 1.04 h | 1 031 CPU-h | 1 409–1 659 | 19.1 + 14.1 GB |
| H0r | 0.349 h | 35 CPU-h | 33–57 | 1.8 + 1.4 GB |

Together that is about 1 430 CPU-h and 69 GB; with the Pythia samples and the merged records the EOS total stays at
about 0.56 TB.

**Longest job**: an H1 job, 63 min of wall time on the pilot's node.
- At the 1250–1480 ms per event of the earlier H1 jobs it would be 1.4–1.7 h.
- On the slow nodes (cmswn2245 and cmswn2254 ran Pythia jobs 8–12 times slower in step 2) it could reach about 13 h.

**Wall-time limit**: the jobs set none. The LPC slots give a running job `MaxJobRetirementTime = 2 d + 20 min`, and
lpcschedd4 lists no completed job beyond its 1–2-day runtime bucket. Every H1 job therefore runs under a 2-day limit,
well above the longest expected job. The submit files exclude only cmswn2269; excluding cmswn2245 and cmswn2254 as
well would remove the slow-node tail (the lead's choice).

## Tier 1, the colour-singlet pair: chunk 0

`qqSO_P0` and `qqSS_P0` on `vgQQSO_0` and `vgQQSS_0` (8830 events each), by step 3 of the recipe (lead, 2026-12-15
10:49, build3, P0 card, `--seed-replica 0 --records --chunk-events 12100`). Inspection on the files read back from
EOS (S `qq_fetch.sh`, `qq_lhe.py`, `qq_checks.sh`, `qq_reshower.sh`, `qq_compare.py`).

**The two LHE files.** They have the same header and the same 8830 events in the same order. Every event differs
only in the colour columns of three lines: the incoming quark (d 2819, u 5515, s 363, c 133), the t̄ and the b̄.
O is all octet and S all singlet, as the card defines. No event has the same colour in both, so the pair itself has
no events that must shower identically. That statement was tested by reshowering instead.

**Same seeds, same showers where the colour is the same.**
- **Seeds:** the two jobs have the same job seed (587000), `seedPerEvent` 1, `seedReplica` 0, the same
  `settingsHash` (19f5fde5) and `codeVersion`, and identical `code.tgz` contents.
- **The jobs against each other:** comparing them per id (`showerval.identicalEvents`: Part_, Fwd_, Truth_), all
  8830 hard processes (Hard_) are identical, and all 8830 showers differ.
- **Local reshower:** the first 60 events were reshowered locally with the job's binary, cards and seeds.
  - The O events alone reproduce the job's qqSO events bit for bit (60 of 60).
  - A mixed file, with the even events taken from S and the odd ones from O, was compared with both jobs.
  - Against qqSO it gives the 30 O events identical and the 30 S events all different.
  - Against qqSS it gives the 30 S events identical and the 30 O events all different.
  - So an event's shower depends on its own colour flow only, as the pair needs.

| | qqSO_P0 | qqSS_P0 | criterion |
|---|---|---|---|
| ids mismatch; lost unaccounted, missing | 0; 0, 0 (8830 of 8830) | 0; 0, 0 | pass |
| W, top sums, max relative | 9.8 × 10⁻⁸ | 1.1 × 10⁻⁷ | pass |
| soft sides > 10⁻⁴ | 12 of 4018 (0.30%) | 10 of 4000 (0.25%) | the 4M rate 0.25% — pass |
| lepton outside; momentum flag | 0.34%; 0 | 0.29%; 0 | pass |
| labels: lepW, bTop / expected | 1.00, 0.961/0.948 | 1.00, 0.954/0.940 | — |
| records: tt, lhe rows; jet rows aligned | 8830, 8830; 11 429, yes | 8830, 8830; 11 045, yes | pass |
| records: PS groups; LHE weights | 59; 1, finite (no systematics in the card) | 59; 1, finite | pass |
| NaN rule (rows below the cut); ±inf | 0 exceptions (2); `near__dRmin` only | 0 (1); idem | pass |
| Meta σ (Pythia's): records meta and file | 3.7387 pb, both | the same | the merge sets the LHE pass's σ |
| generation ms/event; records s | 104; 115 | 114; 108 | table: P0 148 |
| CPU s; wall s; peak MB / requested | 1008; 1046; 1658 / 3270 | 1076; 1126; 1719 / 3270 | pass |
| kB/event: file, tar | 5.27, 3.58 | 5.41, 3.50 | — |

**The other 45 chunks can be submitted** with the recipe's command, for chunks 1–45 (`vgQQS*_{1..45}`).
- **Cost:** about 13 CPU-h per side (0.29 CPU-h per chunk), 26 CPU-h for both against the table's 36, and 7.1 GB
  on EOS.
- **Memory request:** the largest chunk has 8842 records (`vgQQS_<C>_lhe.json`, 8701–8832 events). The measured
  peak at 8830 events is 1.72 GB, so `--chunk-events 8850` (2620 MB, 1.5 times the peak) would do as well as the
  pilot's 12 100 (3270 MB). Either is safe; the smaller request only matches faster.

## Tier 1, the first merge: t1P1

The lead submitted it on 2026-12-15 at 10:49: `submit_shower.py P1 --name t1P1 --merge records --dest
.../20261212_vpolshower/t1P1 --sigma 11.860333781338408`, cluster 31373003 on lpcschedd5. It ran on cmswn2192 from
11:43 to 12:54 and ended with exit 0. The merged files were read back through the library reader (`records.load` over
xrootd, nothing copied; S `merge_inspect.py`, `merge_run.sh`, `merge_tarsizes.sh`).

| Check | Result | Expected |
|---|---|---|
| meta: nEvents; groups, files | 3 998 419; 995, 995 | 3 998 419 (the LHE pass); 995 |
| meta: sigma_pb, sigmaSource; eventWeights | 11.860333781338408, `--sigma`; true | the LHE pass's σ |
| `sourceTars`; `supersededTars` | 995, with `t1P1_0_0_records.r1.tar`; `[t1P1_0_0_records.tar]` | the remake taken |
| merge log | "superseded by a remade tar, not merged: t1P1_0_0_records.tar", "995 tars merged" | — |
| tt rows; event ids | 3 998 419; unique and ascending | as nEvents |
| jets rows | 4 086 793, every event in tt, w finite | 4 086 793 (the jobs' stdout) |
| Σ w over tt | 1 186 033.378 = σ · 1e3 pb⁻¹/fb⁻¹ · 100 fb⁻¹ exactly | σL |
| CPU (user + sys); wall; queue | 2 178 s (0.60 h); 4 264 s (71 min); 54 min | about 1 h |
| memory peak / request | 743 / 2000 MB | — |
| disk peak / request | 17 435 676 / 18 977 739 kB (92%); the tars are 14.16 GB | 1.3 × the tars + 1 GB |
| merged output on EOS | 13.89 GB in eight npz files and the meta (lhe 3.92, pairs 3.44, variants 1.64, wide 1.51, jets 1.28, tt 1.11, top3 0.59, ak4 0.40) | table: 14 GB per sample |

**Cost against the table.** One merge costs 0.6 CPU-h, so 14 merges (P0–P8, H0, H1, H0r and the qq pair) take
at most 8.5 CPU-h against < 15. Scaled by the tar sizes, the nine Pythia merges come to about 126 GB (P0 15.1 GB, the
others 13.9 GB each), below the table's 157 GB for all samples.

**The other eight merges (P0, P2–P8) can be submitted after one change to the request.**
- **Disk request:** the peak was 1.26 × the tars. The request of 1.3 × the tars + 1 GB left 8% of the request free,
  and condor samples the disk use, so the true peak can lie above 17.9 GB. On EOS the selected tars are 15.35 GB for
  P0 and 14.14–14.18 GB for P2–P8. P0 would then peak near 19.3 GB against a request of 21.0 GB.
- **Change** (`submit_shower.py`, the merge jdl, applied by the lead): `request_disk` 1.3 → 1.5 × the tars + 1 GB,
  which is 24.0 GB for P0 and 22.3 GB for the others.
- **Node exclusion:** the merge jdl now excludes cmswn2269, as the shower jobs do.
- **Memory:** 2000 MB stays, about 2.7 × the peak.
- **Harmless warning:** importing `submit_templates.py` prints a `SyntaxWarning` for `'\.'` in its `MERGE_JOB`
  (line 94). The shower merge does not use that string, and the pattern reaches grep unchanged anyway; a raw string
  would silence the warning.

## Production recipe: E1, E3 and the resolved tier 1

Not submitted. Written 2026-12-15 from the code, local runs on the login node (`/tmp/wf_res`; build3 and the job
script run as on a worker, S `r_parts.py`, `r_partcheck.py`, `r_planted.sh`, `r_groups.py`, `r_slicemem.sh`,
`r_truth.sh`) and dry runs (S `r_dryall.sh`, `r_dry.py`, `r_drysum.py`).

**Inputs** (`20261211_vpolshower-lhe`; counts from `prod_lhe/cards/<dir>/condor/<tag>/<tag>_<C>_lhe.json`, whose sum
equals the merged json's `events_out`):

| Sample | LHE | chunks | events | per chunk (min–max) | σ_pb (merged json) |
|---|---|---|---|---|---|
| resolved | `vgResolvedP/vgResolvedP_<C>` | 0–160 | 4 012 281 | 24 879–24 948 | 161.5254299999459 |
| E1 | `vgE1P/vgE1P_<C>` | 0–81 | 4 002 382 | 48 527–49 048 | 9.477358788052863 |
| E3 | `vgE3P/vgE3P_<C>` | 0–82 | 4 028 965 | 48 308–48 866 | 11.865463267616333 |

- **Events and records:** the files are collapsed, one event per copy group. The quoted 25 001 / 49 190 / 49 104
  count the records before the collapse (`records_out`).
- **The `F` files:** next to each chunk lies `<tag>F_<C>`, the flow-weight pass. On E1 chunk 0 its 49 022 events
  have the same particle lines and differ only by a `<wgt id='flow_ew'>` and a `#colourflow` line.
- **Which files to shower:** the recipe showers the `P` files, as the boosted tier 1 did; the flow weight joins by
  event id from `<tag>F_<C>_ids.npz`. Showering the `F` files instead is the lead's choice.

**(1) Parts: `--parts` keeps everything correct, shown on one chunk.**
- **How a job is cut:** `slicePart` cuts the chunk's events into K contiguous slices `[n p/K, n (p+1)/K)`.
  - The job reads each event's id from its `#lheid` line, not from its position.
  - The records get the offset 100 000 C + (first index of the slice) and the group g = 100 C + p.
  - The lhe kind's `lheIndex` is therefore the LHE id.
- **Copy groups cannot be split:** every event of the production files is one whole copy group. On chunk 0 of each
  sample (24 924, 49 022, 48 617 events), every `#lheid` line has group = index and copy 1, the indices run 0..n−1
  in order, and no `#vibegraph copy` flag is left; multiplicities M reach 5, 12 and 10.
- **Merge:** `selectTars` keys the tars on (C, p) and takes the highest `.r<N>` per key (tested with parts and a
  remake). `mergeDir` concatenates the groups in g order, so events stay ascending. Group labels are unique for
  K ≤ 100.

Local known-answer run: resolved chunk 0, its first 1500 events, P0 with `--seed-offset 200000`, once with K = 5
(300 events per part) and once with K = 1. The tars of each run were merged with `mergeDir`.

| Check | K = 5 | K = 1 | planted: records without the slice's first index |
|---|---|---|---|
| per part: ids mismatch, not in LHE, repeated; lost unaccounted, missing (against the slice) | 0, 0, 0; 0, 0 in every part | 0, 0, 0; 0, 0 | — |
| ids over the parts | 1500, unique, = 0..1499 | — | — |
| merged tt: rows; unique; ascending; event = LHE id | 1500; yes; yes; yes | 1500; yes; yes; yes | 1500; **no; no; no** |
| merged lhe kind equal to K = 1's, column by column | yes | — | **no** (`lheIndex`) |
| jets rows, all in tt; hard-process pairs (`lheTruth.match`) | 248, yes; 1496 | 269, yes; 1496 | 248; 1496 |
| showers against K = 1 (`showerval.identicalEvents`) | part 0: 300 of 300 identical (same seed); parts 1–4: 0 of 300 (other seeds) | — | — |

- **Herwig with parts:** H1 with K = 5 on 500 resolved events gives the same results.
  - Per part: ids 0/0/0 and lost 0.
  - Over the parts the ids are 0..499; the merged tt is unique and ascending with event = LHE id; 498 hard-process
    pairs.
- **Restarts:** the resume path counts positions in the part file, as with K = 1.
- **Herwig ending early:** the end-of-file tolerance (a Herwig run up to 10 events short is accepted as done) now
  applies per part. `lostCheck` counts such events as `missing`, as before.
- **Inspecting a part:** the job does not keep its slice. The inspection takes the ids from the full chunk and the
  slice length from `n (p+1)//K − n p//K` (or remakes the slice with `submit_shower.py --slice`).

**Job size: K = 5 for the resolved samples, K = 10 for E1 and E3**, so that every job has about 4 900–5 000 events, as
the boosted chunks had about 4 000.

| | P0 | H0 | H1 |
|---|---|---|---|
| boosted, local | 46.2 ms | 0.139 s | 0.397 s |
| resolved, local | 46.5 ms | 0.141 s | 0.356 s |
| ratio | 1.01 | 1.02 | 0.90 |

- **How the rates were measured:** per event, on the same node. Pythia from 1500 events; Herwig from 400 events,
  less the initialisation (about 46 s) taken from 100-event runs.
- **Error [I]:** about 10–20%, from one sample of events per point and an uneven load on the node.
- **Workers:** they ran the boosted jobs 2.3–2.5 times slower than this node (P0 116 ms, H0 0.33 s, H1 0.93 s).
- **Resolved jobs on a worker:** H1 about 0.84 s per event, about 70 min per job of 4 985 events. H0 about 28 min,
  P0 about 10 min, P1–P8 3–7 min.
- **Records:** faster than boosted, 2.5 against 5.6 ms per event locally. A resolved event has 0.18 AK8 jets of
  the records (boosted 1.05).
- **E1:** P0 ran 300 events in 15.4 s (at most 51 ms per event, initialisation included), as boosted.
- **Wall-time limit:** the longest job, H1 at about 70 min (some 12 h on the slow nodes), stays far below the 2-day
  limit.

**(2) Seeds: distinct ranges, `--seed-offset` 200000 (resolved), 300000 (E1), 400000 (E3).**
- **Job seeds:** seed0(card) + offset + 100 C + p. The restart segments use seed + 7919 k, k ≤ 5.

| Samples | seeds | with restarts |
|---|---|---|
| t1 boosted (C ≤ 994; H0r +50 on C ≤ 99) | seed0 + [0, 99 400] | up to seed0 + 138 995 |
| resolved | seed0 + [200 000, 216 004] | up to seed0 + 255 599 |
| E1 | seed0 + [300 000, 308 109] | up to seed0 + 347 704 |
| E3 | seed0 + [400 000, 408 209] | up to seed0 + 447 804 |

- **No collision with these ranges** (S `r_seeds.py`). The check took every shower job submitted so far (all
  `prod_shower/condor/*/submit_*.jdl`, restarts included) together with the 10 505 proposed jobs: no seed of a new
  sample collides with another job of the same card.
- **Existing collisions:** all are between early pilots (template chunks, the uncollapsed `vgBoosted`) and the
  production. The one exception is by design: the qq pair shares t1P0's job seed on the same chunk number, but
  its events are seeded per event (`--seed-replica 0`).
- **Why K matters for restarts:** with K ≤ 5 no restart seed can reach another job. With K = 10 it could only for
  chunks 396 apart (7919 · 5 = 100 · 396 − 5), and E1 and E3 have 82 and 83 chunks.
- **The values are valid:**
  - The largest seed is 1 147 599. Pythia accepts −1..9 × 10⁸; vpolgen's log shows `Random:seed 787003` with that
    range.
  - Herwig ran locally with 210 000 and 1 092 000–1 092 004, and the files' `Meta.seed` holds them.
- **Why not reuse the job seeds:** reuse would start a resolved chunk C on the random stream of t1<card> chunk C,
  on other events. The streams part as soon as the events differ, so a correlation would be tiny [I], but showing
  that would cost more than the offsets, which cost nothing.

**(3) Memory, disk, criteria, guard, `--ptmin`.**
- **Memory request:** `--chunk-events` is the largest number of events of a chunk (24 948, 49 048, 48 866; it sets
  only the memory request). The requests are 1 847 MB (resolved Pythia), 2 000 MB (Herwig), 1 830 MB (E1) and
  1 827 MB (E3).
  - Measured, the job's peak on a resolved chunk is the slicer's 784 MB: it holds the whole 58-MB chunk.
  - On an E chunk the slicer peaks at 168 MB, Pythia and the records at 347 MB (300 events).
  - The boosted workers peaked at 852–948 MB with about 4 000 events.
- **Disk:** 3 GB, as before. The resolved guard pilots keep a HepMC file of about 4 985 events; the boosted t1H1
  guard job used 1.46 GB for 4 046 events, so about 1.8 GB here [I].
- **Checks that apply unchanged** (exact, independent of kinematics):
  - ids and lost events (0);
  - W sums (local resolved P0: at most 1.0 × 10⁻⁷);
  - the NaN rule, with ±inf in `near__dRmin` only;
  - the guard's 14 roles (0 above 10⁻⁴);
  - momentum flag 0;
  - Herwig's leptonic soft sides (0 above 10⁻⁴);
  - lepton labels lepW 1.0.
- **Rate criteria set on boosted events:** the resolved pilot (9 Pythia samples × 24 924 events) sets their
  reference, and the ranges are compared with it.
  - Pythia's soft sides above 10⁻⁴ (boosted 0.248%). Locally on resolved P0: 0 of 711 soft sides, soft fraction
    23.7% (boosted 22.5%).
  - Herwig's hadronic soft sides, ≤ 2% (the hard MEC of W → qq̄, which depends on the W's kinematics [I]).
  - H1's dipole fraction, 20–50% above 1 GeV: a top-frame quantity, expected to carry over [I].
  - The lepton-outside fraction, monitored only: locally 0.93% (14 of 1500) against 0.27–0.44% boosted; the pilot
    measures 0.36% on 224 316 events (section "Tier 1, pilots of the E1/E3/resolved recipe"). The pilot t1rP0 has
    the same 14 of 1500 on those events (the same seed reproduces them) and 0.39% on the other 23 424, so the local
    value is an upward fluctuation of those 1500 events (Poisson p ≈ 0.001 at 0.36%).
- **E1 and E3:** they have the boosted cuts, so every boosted criterion applies. The soft window stays relative to
  the hard b mass.
- **Guard:** on both Herwig pilots of the resolved sample (chunk 0, 5 parts each), as for boosted; the ranges run
  without it (FIFO).
- **`--ptmin`:** it acts only with `--stamp` (the stamping branch of the job script). The production files are
  stamped already, so it is not passed and the resolved sample has no cut.
- **What the records keep on resolved events:**
  - every event's tt, lhe and AK4 (≥ 20 GeV) rows;
  - AK8 jets above 150 GeV only (`jetPtMin` in `vpolntuple.h`): 0.18 per event, the boosted overlap that plan 4.5
    item 6 compares at pT(W) > 180 GeV.
  - No change is proposed: no resolved estimator is defined yet, and records can be remade from the shower files,
    which keep every particle.

**(4) Cost and EOS against the plan.**

| | CPU-h | plan | EOS | plan |
|---|---|---|---|---|
| resolved, 11 samples, shower + records | ≈ 1 830 (P0–P8 530, H0 370, H1 930; 1 500–2 200 at ±20%) | 2 450–2 800 incl. 240 LHE, i.e. 2 210–2 560 | files 243 GB, tars 88 GB, merged 86 GB: 0.42 TB | 0.35 TB |
| E1 + E3, shower + records | ≈ 280 (140 each, P0 at 126 ms per event incl. records) | 60 each | files 44 GB, tars 29 GB, merged 29 GB: 0.10 TB | 0.07 TB |
| pilots (chunk 0: 55 + 20 jobs); merges (13) | ≈ 15; ≈ 6 | — | guard HepMC ≈ 5 GB | — |

- **Resolved CPU:** the boosted step-2 cost per event times the ratios above, less the cheaper records. It is inside
  the plan.
- **E1 and E3 CPU:** 2.3 times the plan's 60 each. The plan's figure assumed 25–55 ms per Pythia event; production
  events take 116–148 ms.
- **EOS:**
  - Resolved per event: shower files as boosted (P0 with `--partons` about 8.1 kB, P1–P8 about 5.4 kB, Herwig
    4.6 kB); tars 0.52 × boosted (2.07 against 4.01 kB locally).
  - The group area has 12.6 TB free of 350 (96.4%, "warning").

**Recipe.** Names `t1r<card>`, `t1E1`, `t1E3` (no `vpolrecords/<name>_*` exists).

```
cd analysis/studies/vpol/gen        # LCG_109 view; proxy and eosquota -g lpcpfnano first
E=root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-lhe
D=/store/group/lpcpfnano/srothman/boostedV/20261212_vpolshower
B=/uscms_data/d3/srothman/vpolgen/scratch_claude/prod_shower/build3
SR=161.5254299999459     # sigma_pb of vgResolvedP_lhe.json
S1=9.477358788052863     # vgE1P_lhe.json
S3=11.865463267616333    # vgE3P_lhe.json
R="--records --parts 5 --chunk-events 24948 --seed-offset 200000 --bin $B"
X1="--records --parts 10 --chunk-events 49048 --seed-offset 300000 --bin $B"
X3="--records --parts 10 --chunk-events 48866 --seed-offset 400000 --bin $B"

# 1. pilots: chunk 0 of the 13 samples (5 jobs per resolved sample, 10 per E sample); Herwig with the guard
L=$E/vgResolvedP/vgResolvedP_0.lhe.gz
python3 submit_shower.py P0 --lhe $L --name t1rP0 --partons $R --dest $D/t1rP0
for c in P1 P2 P3 P4 P5 P6 P7 P8; do
  python3 submit_shower.py $c --lhe $L --name t1r$c $R --dest $D/t1r$c
done
for c in H0 H1; do
  python3 submit_shower.py $c --lhe $L --name t1r$c --sigma $SR --guard $R --dest $D/t1r$c
done
python3 submit_shower.py P0 --lhe $E/vgE1P/vgE1P_0.lhe.gz --name t1E1 $X1 --dest $D/t1E1
python3 submit_shower.py P0 --lhe $E/vgE3P/vgE3P_0.lhe.gz --name t1E3 $X3 --dest $D/t1E3

# 2. the ranges, after the pilots' inspection (each command first with --dry-run)
L=$(echo $E/vgResolvedP/vgResolvedP_{1..160}.lhe.gz)
python3 submit_shower.py P0 --lhe $L --name t1rP0 --partons $R --dest $D/t1rP0
for c in P1 P2 P3 P4 P5 P6 P7 P8; do
  python3 submit_shower.py $c --lhe $L --name t1r$c $R --dest $D/t1r$c
done
for c in H0 H1; do
  python3 submit_shower.py $c --lhe $L --name t1r$c --sigma $SR $R --dest $D/t1r$c
done
python3 submit_shower.py P0 --lhe $E/vgE1P/vgE1P_{1..81}.lhe.gz --name t1E1 $X1 --dest $D/t1E1
python3 submit_shower.py P0 --lhe $E/vgE3P/vgE3P_{1..82}.lhe.gz --name t1E3 $X3 --dest $D/t1E3

# 3. merges (after all tars of a sample are on EOS)
for c in P0 P1 P2 P3 P4 P5 P6 P7 P8 H0 H1; do
  python3 submit_shower.py ${c:0:2} --name t1r$c --merge records --dest $D/t1r$c --sigma $SR
done
python3 submit_shower.py P0 --name t1E1 --merge records --dest $D/t1E1 --sigma $S1
python3 submit_shower.py P0 --name t1E3 --merge records --dest $D/t1E3 --sigma $S3
```

**Dry runs:** every command of steps 1 and 2 was run with `--dry-run`, with the jdl files under `/tmp`.
- **Pilots:** 5 jdl per resolved sample (for example t1rP0 seeds 787000–787004, t1rH1 1092000–1092004) and 10 per
  E sample (t1E1 887000–887009, t1E3 987000–987009).
- **Ranges:** 800 jdl per resolved sample (chunks 1–160), 810 for t1E1, 820 for t1E3. All seeds are distinct
  within a sample.
- **Every jdl:** memory as above, disk 3 GB, cmswn2269 excluded.
- **Environment:** t1rP0 carries `--partons`; Herwig carries `SIGMA=161.5254299999459`; `GUARD` is set on the
  Herwig pilots only.
- **The merge dry runs fail** until the tars exist: `xrdfs ls` of `--dest` returns error 54. Run them after the
  ranges.

**Open points for the lead.**
- **`--partons`:** given to t1rP0, as to t1P0 (the nominal keeps the partons). Not given to E1 and E3, which use the
  nominal card but are not the nominal.
- **`P` or `F` files:** see Inputs.
- **The dry run wrote to EOS:** `submit()` ran `xrdfs mkdir -p <--dest>` before it checked `--dry-run`, so a dry run
  with `--dest` created the empty EOS directory. Fixed by the lead (the mkdir now runs only without `--dry-run`); the
  dry runs above went through `r_dry.py`, which skipped the mkdir.
- **Pilot inspection:** as for boosted, with two additions per sample.
  - The parts: the ids over the 5 or 10 parts form 0..n−1 of chunk 0, and the lost events are counted against each
    slice's length.
  - The 5 or 10 tars merged locally (`mergeDir`) give unique, ascending events equal to the LHE ids.

## Tier 1, pilots of the E1/E3/resolved recipe and the boosted merges

**Pilots.** Step 1 of the recipe, chunk 0 of the 13 samples (75 jobs), submitted by the lead on 2026-12-15 at 15:00
(lpcschedd4, clusters from 5223615).
- **Completion:** every job ended with exit 0, none held.
- **How they were inspected:** on the files read back from EOS (S `rp_inspect.sh`, `rp_part.py`, `rp_records.py`,
  `rp_summary.py`, `rp_cost.py`).
  - Per part: ids against the whole chunk, lost events against the part's slice (n (p+1)//K − n p//K), truth, and
    with the guard the 14 roles.
  - Per sample: the parts pooled, and the 5 or 10 tars merged locally by `mergeDir`.

| | t1rP0 | t1rP1–P8 | t1rH0 | t1rH1 | t1E1 | t1E3 | criterion |
|---|---|---|---|---|---|---|---|
| events of the chunk | 24 924 of 24 924 | 24 924 each | 24 921 (3 passed over) | 24 921 (3 passed over) | 49 022 of 49 022 | 48 617 of 48 617 | — |
| ids: mismatch, not in LHE, repeated; in their slice | 0, 0, 0; yes | the same | the same | the same | the same | the same | pass |
| lost: unaccounted, missing (against the slices) | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | pass |
| W sums, max relative | 1.0e-7 | ≤ 1.1e-7 | 1.1e-7 | 9.6e-8 | 1.1e-7 | 1.1e-7 | pass |
| guard: 14 roles, paired; over 1e-4 (max) | — | — | 24 921 paired; 0 (5.9e-8) | 24 921 paired; 0 (5.9e-8) | — | — | pass |
| dipole (H1): above 1 GeV lep, had; W turn q99 | — | — | — | 29.9%, 30.5%; 1.8e-7 rad | — | — | 20–50% — pass |
| lepton outside | 0.43% | 0.32–0.39% | 0.56% | 0% | 0.29% | 0.28% | monitored |
| labels: lepW; bTop / expected | 1.00; 0.954/0.944 | 1.00; 0.948–0.956 / 0.939–0.945 | 1.00; 0.952/0.949 | 1.00; 0.873/0.862 | 1.00; 0.949/0.938 | 1.00; 0.949/0.937 | pass |
| records per part: rows, alignment, slice, lhe rows and ids, LHE weights finite | yes | yes | yes | yes | yes | yes | pass |
| records: PS groups; LHE weights | 59; 297 | 0; 297 | 0; 297 | 0; 297 | 59; 1 | 59; 1 | as the cards and LHE files |
| NaN rule: off the rule (rows below the cut); ±inf | 0 (0); `near__dRmin` only | 0; idem | 0 (1); idem | 0; idem | 0 (7); idem | 0 (4); idem | pass |
| local merge: unique, ascending; event ≠ LHE id; lhe = chunk | yes; 0; yes | yes; 0; yes | yes; 5 415 (after the passed-over events); yes | yes; 6 086; yes | yes; 0; yes | yes; 0; yes | pass |

- **Soft sides, Pythia resolved** (W decays with m_bX² − m_b² < 8.2 GeV², |Δcos θ*| > 10⁻⁴):

| | P0 | P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|---|---|
| sides above 10⁻⁴ / soft sides | 36/11 326 | 32/11 129 | 33/11 256 | 24/11 167 | 27/11 267 | 52/11 060 | 14/11 287 | 27/11 201 | 31/11 283 |
| rate | 0.32% | 0.29% | 0.29% | 0.21% | 0.24% | **0.47%** | **0.12%** | 0.24% | 0.27% |

  - **Pooled:** 276 of 100 976 soft sides (0.273% ± 0.016%), the same on hadronic (0.276%) and leptonic (0.271%)
    sides. The soft fraction is 22.2–22.7% (boosted 22.5%).
  - **Not homogeneous:** χ² 28.2 for 8 degrees of freedom (p ≈ 4 × 10⁻⁴), from P5 (+3.0σ from the pooled rate)
    and P6 (−2.9σ). The other seven give 210 of 78 629 (0.267% ± 0.018%; χ² about 3.5 / 6).
  - **A possible cause [I]:** P5 (CP5-CR2, gluon-move reconnection) and P6 (early resonance decays) are the two cards
    whose colour reconnection reaches the top-decay system. On boosted events (4M) they did not differ (0.255%,
    0.245%).
  - **The test is the ranges:** with 160 times the events the rate is measured to ±0.0014%. A real effect stays
    near 0.45% and 0.13%; a fluctuation of chunk 0 returns to about 0.27%.
  - **Resolved reference:** 0.267% ± 0.018% for P0–P4, P7 and P8. P5 and P6 stay open until their ranges.
- **Herwig resolved:**
  - **H0 soft sides:** 0 of 8 105 leptonic, 84 of 8 198 hadronic (1.02% ± 0.11%; the criterion is ≤ 2%, boosted
    1.57%). The hard MEC's share is therefore lower on resolved events; this is the resolved reference.
  - **H1 dipole:** the fractions above 1 GeV are 29.9% (lep) and 30.5% (had), against 31% and 39–42% on boosted
    events. The criterion (20–50%) holds; these are the resolved reference.
  - **Lepton outside:** monitored, no criterion. H0 0.56%; resolved Pythia 0.36% pooled (810 of 224 316, χ² 6.3 /
    8); H1 0%, as on boosted events.
- **E1 and E3: the boosted criteria hold.** Soft sides 56 of 22 218 (0.25% ± 0.03%) and 65 of 22 041
  (0.30% ± 0.04%), against the 4M reference 0.248% (boosted P0 0.279%). Lepton outside, labels, NaN rule and the
  exact checks are as for boosted P0. The E LHE files carry one weight (no systematics).
- **Hard-process join:** within a chunk the reader's join (`lheTruth.match`) keeps 99.6% (resolved) and 99.3–99.4%
  (E1, E3). On merged samples it keeps far less (see "Hard-process join" below).

**Cost of the pilots, projected to the ranges** (S `rp_cost.py`; CPU per event = the jobs' CPU over their events):

| Sample | generation ms/event, median (range) | records ms/event | CPU ms/event | CPU-h for the sample | wall per job, median (max) | memory peak / request | disk peak / request |
|---|---|---|---|---|---|---|---|
| t1rP0 | 124 (85–134) | 6.5 | 126 | 141 | 11 (12) min | 780 / 1847 MB | 0.15 / 3 GB |
| t1rP1–P3, P6–P8 | 27–42 (25–47) | 5.6–6.6 | 35–44 | 39–49 each, 266 | 3–5 (6) min | 782 / 1847 MB | 0.15 / 3 GB |
| t1rP4 | 68 (66–104) | 6.4 | 88 | 98 | 6 (10) min | 779 / 1847 MB | 0.15 / 3 GB |
| t1rP5 | 64 (45–69) | 6.1 | 63 | 70 | 6 (7) min | 782 / 1847 MB | 0.13 / 3 GB |
| t1rH0 | 298 (289–506) | 5.0 | 339 | 378 | 26 (43) min | 782 / 2000 MB | 1.75 / 3 GB (guard) |
| t1rH1 | 719 (695–1172) | 5.5 | 811 | 904 | 61 (99) min | 782 / 2000 MB | 2.0 / 3 GB (guard) |
| t1E1 | 140 (87–150) | 10.3 | 133 | 148 | 13 (13) min | 872 / 1830 MB | 0.10 / 3 GB |
| t1E3 | 92 (86–147) | 9.3 | 110 | 123 | 9 (13) min | 861 / 1827 MB | 0.10 / 3 GB |

- **Resolved:** 1 860 CPU-h for the 11 samples (recipe estimate 1 830). That is inside the plan's 2 210–2 560 for
  shower and records.
- **E1 and E3:** 148 and 123 CPU-h, 271 together, against 2 × 60 in the plan. The recipe's estimate of about 140
  each is confirmed: 2.1–2.5 times the plan, because production events take 110–133 ms per event, not the plan's
  25–55.
- **Memory:** the peak is the slicer's 0.78 GB on resolved chunks, 0.87 GB on E chunks; 42–48% of the requests.
- **Disk:** the guard jobs (pilots only) reach 2.0 GB of 3. The ranges, without the guard, use 0.10–0.15 GB.
- **EOS, from the pilots' files:**
  - Resolved: files 241 GB (P0 32.5, P1–P8 21.4 each, H0 18.0, H1 18.7), tars 1.8 kB per event (78 GB), merged about
    78 GB: 0.40 TB (plan 0.35 TB).
  - E1 and E3: files 45 GB, tars 25 GB, merged about 25 GB: 0.09 TB (plan 0.07 TB).
  - The guard HepMC files of the two Herwig pilots: 4.4 GB.

**The ranges (step 2) can be submitted, all 13, with the recipe's commands unchanged.** Every exact check passes on
every sample. The one open point, the P5 and P6 soft-side rates, is a measurement the ranges themselves settle; it
needs no change to the jobs. Wall times stay below 2 h (H1 99 min on the slowest pilot node).

**Boosted merges.** Submitted by the lead: t1P0, t1P2–P8 and t1H0 at 12:58–14:43, t1H0r and the qq pair at 14:48.
- **Completion:** all ended with exit 0.
- **How they were read:** through `records.load` over xrootd (S `merge_all.sh`, `merge_inspect.py`,
  `merge_table.py`), like t1P1.
- **σ:** the LHE pass's, `--sigma`: 11.860333781338408 pb for the boosted samples, 3.283663275535262 pb for the qq
  pair.

| Merge | events (LHE) | remade chunk-0 tar taken (superseded) | tt: unique, ascending; Σw / σL − 1 | jet rows (jobs' sum) | CPU h; wall min | disk peak / request | memory MB | GB on EOS |
|---|---|---|---|---|---|---|---|---|
| t1P0 | 3 998 419 (3 998 419) | — | yes, yes; 0 | 4 086 954 (=) | 0.62; 80 | 18.0 / 23.5 GB (77%) | 1122 | 15.07 |
| t1P1 | 3 998 419 | `.r1` (`t1P1_0_0_records.tar`) | yes, yes; 0 | 4 086 793 (=) | 0.60; 71 | 17.4 / 19.0 GB (92%, at 1.3 ×) | 743 | 13.89 |
| t1P2 | 3 998 419 | — | yes, yes; 0 | 4 093 622 (=) | 0.73; 81 | 16.9 / 21.8 GB (78%) | 610 | 13.90 |
| t1P3 | 3 998 419 | `.r1` (job tar) | yes, yes; 0 | 4 084 566 (=) | 0.73; 82 | 16.9 / 21.7 GB (78%) | 707 | 13.89 |
| t1P4 | 3 998 417 (2 time limits) | `.r1` (job tar) | yes, yes; 2e-16 | 4 086 187 (=) | 0.54; 116 | 17.4 / 21.7 GB (80%) | 618 | 13.89 |
| t1P5 | 3 998 419 | — | yes, yes; 0 | 4 083 619 (=) | 0.73; 110 | 17.4 / 21.7 GB (80%) | 605 | 13.89 |
| t1P6 | 3 998 419 | — | yes, yes; 0 | 4 084 314 (=) | 0.66; 97 | 17.4 / 21.7 GB (80%) | 618 | 13.88 |
| t1P7 | 3 998 419 | `.r1` (job tar) | yes, yes; 0 | 4 092 727 (=) | 0.71; 126 | 17.6 / 21.8 GB (81%) | 614 | 13.90 |
| t1P8 | 3 998 419 | `.r1` (job tar) | yes, yes; 0 | 4 079 892 (=) | 0.69; 116 | 17.5 / 21.7 GB (81%) | 606 | 13.87 |
| t1H0 | 3 998 003 (416 passed over by Herwig) | — | yes, yes; 0 | 3 848 375 (=) | 1.13; 97 | 17.1 / 21.0 GB (82%) | 753 | 13.38 |
| t1H0r | 402 295 (402 341; 46 passed over) | — | yes, yes; 0 | 387 194 (=) | 0.07; 8 | 1.6 / 3.0 GB | 136 | 1.35 |
| qqSO_P0 | 403 499 (403 499) | — | yes, yes; −2e-16 | 527 222 (=) | 0.04; 3 | 1.5 / 3.1 GB | 184 | 1.45 |
| qqSS_P0 | 403 499 (403 499) | — | yes, yes; −2e-16 | 511 140 (=) | 0.04; 3 | 1.5 / 3.1 GB | 156 | 1.42 |
| t1H1 | 3 997 115 (1 300 passed over, 4 lost in Herwig aborts) | — | yes, yes; −1.2e-5 (47 events without tt row) | 3 944 931 (=) | 0.56; 119 | 17.1 / 21.4 GB (80%) | 798 | 13.62 |

- **Remakes:** the `.r1` tars are taken exactly for k = 1, 3, 4, 7, 8, the samples whose chunk-0 records the m/E fix
  changed. P0, P2, P5 and P6 had no remake.
- **Events:** every merge's events equal the sum of its jobs' records, and the jet rows equal the jobs' sum.
- **Cost:** the 14 merges took 7.9 CPU-h (table: < 15). Their wall time was 71–126 min, against "about 1 h", on
  slower nodes (the t1H0 merge on cmswn2245). The disk peaks used 77–82% of the 1.5 × request.
- **Size:** 157.5 GB merged, as the table's 157 GB.
- **t1H1** (chunks 791, 850 and 912 rerun by the lead with the same seeds, exit 0 by 17:05; merge cluster 5224721 on
  cmswn2244, exit 0 at 19:07; S `merge_hp.sh`, `merge_hp.py`, `h1_short.py`, `h1_602.sh`):
  - **Events:** 3 997 115 in 995 groups = the jobs' sum. Against the 3 998 419 LHE events: 1 300 passed over by
    Herwig (counted) and 4 lost, one each in chunks 364, 602, 698 and 989. In each of those four jobs Herwig aborted
    (core dump) in its first segment and the resume started after the event it aborted on (chunk 602: segment 0 wrote
    LHE indices 0–39, index 40 is absent, `lostCheck` gives 0 unaccounted and 1 missing). A loss of 1 × 10⁻⁶,
    uncounted in the meta but caught by `lostCheck`'s `missing`.
  - **Meta:** σ 11.860333781338408 pb (`--sigma`), 995 `sourceTars`, no `supersededTars`, `eventWeights`.
  - **tt rows: 3 997 068, 47 fewer than the events.** These 47 events (in 46 chunks) have an empty truth record in
    the shower file (`nTruth` 0; checked on chunk 6, row 2252), so `vpolio.ttRecords` keeps no row for them, silently
    (its message covers only W ≠ d1 + d2). Their 91 jet rows are the only jets without a tt row; `loadAllJets` drops
    them. Σw over tt = σL (1 − 1.2 × 10⁻⁵). The other 13 merges have tt rows = events. Why Herwig's H1 truth finder
    returns nothing in 1.2 × 10⁻⁵ of events is not known; its size makes it harmless for every use so far.
  - **Read through `records.load` and the join of bcfbf80:** `lheTruth.join(lhe, tt)` pairs all 3 997 068 tt rows (iT
    = 0..n−1) with the LHE row of the same id; the 3 998 419 LHE ids are unique. `records.loadHP(selection=None)`
    keeps 3 944 840 jet rows, every jet row whose event has a tt row (all 3 944 931 less the 91 above), with finite
    angles. The LHE and tt records were read with the columns the join uses: the whole 3.9 GB LHE record does not fit
    the login node (killed at 10.7 GB resident).
  - **Proposal: document, do not correct the merged files** (the lead decides; nothing was changed).
    - The meta is right as it stands. `nEvents` counts the events written, and `weightSum` is their sum of weights,
      so the event weights σL w / weightSum are right for every event in the file.
    - The 4 lost events are random aborts, so they bias nothing. The 47 tt-less events take 1.2 × 10⁻⁵ of Σw out of
      every tt-based distribution, a normalisation shift 10³ below the statistical precision of a 4M sample.
    - Rewriting the meta of a merged 13.6 GB sample would also need a new merge or an in-place edit on EOS, for no
      change to any result.
    - Two small changes would make the next production report these cases instead of hiding them:
      - `vpolio.ttRecords` should report, as it does for W ≠ d1 + d2, the events it drops for not being l+jets
        (empty truth included). That is a library change, with its test.
      - The merge could record per group the LHE events neither written nor counted (`lostCheck`'s `missing`, 4 here)
        in the meta.
      - Both are for the next productions. Neither is needed for t1H1, whose numbers are here.
- **The boosted tier 1 is complete and merged:** 14 samples in `vpolrecords` (t1P0–P8, t1H0, t1H1, t1H0r, qqSO_P0,
  qqSS_P0), 157.5 GB.

**Hard-process join: `records.loadHP` drops 28% of a merged 4M sample, most of them near the W mass peak.**
- **How the join works:** `lheTruth.match` pairs LHE and tt rows by the two W masses in cells of 2 MeV and drops
  every pair whose cell is not unique. The number of shared cells grows with the sample (S `hp_match.py`,
  `hp_bias.py`, `hp_id.py`).

| t1P1 (merged) | first chunk | first 10 | first 100 | all 995 |
|---|---|---|---|---|
| tt rows dropped | 0.17% | 0.57% | 4.1% | **28.3%** |

- **Which events go:** the dropped share is 47% for \|m_Wh − 80.4\| < 0.5 GeV, 38% at 0.5–1 GeV, 24% at 1–2 GeV,
  9% at 2–5 GeV and 1.4% beyond. So a merged sample read through `loadHP` loses statistics and is biased in
  everything correlated with the W masses. qqSO_P0 and t1H0r (400k) lose 4.2%.
- **None of the kept pairs is wrong:** every one agrees with the pairing by LHE id.
- **The fix is available in the records:** the production records carry the LHE id on both sides, tt `lheId` and
  the lhe kind's `lheIndex`.
  - On t1P1, t1H0, t1H0r and qqSO_P0 every tt row's `lheId` is found among the `lheIndex` values, which are unique,
    with both W masses equal within 8 × 10⁻⁶ GeV.
  - tt `event` is not the id after Herwig's passed-over events: 3 276 837 of 3 998 003 in t1H0.
- **Proposed:** join on `lheId` = `lheIndex` when both columns exist, and keep the mass matching for the template
  records without ids. A library change (`records.loadHP`, `lheTruth.match`); made in "Hard-process join by id".
- **This blocks no production.** It must be fixed before any analysis of the merged records uses the hard-process
  truth.

## Hard-process join by id (2026-12-15, lhe-chain)
Tools and outputs: `S2 = /uscms_data/d3/srothman/vpolgen/scratch_claude/prod_lhe/join/`: `known_answer.py`
(`ka_t1H0r.json`, `ka_4M.json`), `survey.py` + `summarize.py` (`survey_final.jsonl`, `survey_summary.txt`),
`loadhp_compare.py`, `cols.py`, `position.py`, `mutate.sh`.

**Verdict: every shower event of every record set in use is now paired with its own LHE event, or the reader
refuses.** On the merged t1P1 and t1H0 all 3 998 419 and 3 998 003 shower events are paired, each exactly once. The
mass join had kept 71.7% of them.

For the template sets the AN uses (400k events each), the old join lost 4.0–4.2% of the events, and about 7% of
those with |m_Wh − 80.4| < 0.5 GeV. Its consequences, by kind of quantity (details under "What the old join cost"):
- yields read through `loadHP` were 4.2% low. So precisions projected from them were 2.1% too large, and the
  full-simulation efficiency of `make_detgap` 4.5% too large (two abstract numbers);
- W-mass-correlated means are biased: the soft-drop mass mean falls by 0.7–0.8σ per set, all with the same sign;
- the hard-process ρ₀₀ moves by at most 0.36σ per set (0.14σ on the pooled 4M set). The Herwig − Pythia shift
  changes by −0.0007 ± 0.0009, which is no detectable change.

Lead's decision (2026-12-15): every AN number that goes through `loadHP` or the join is regenerated with the exact
join; the list of compute steps and their cost is under "Regeneration".

**Card.**
- *Definition.* `lheTruth.match(lhe, tt)` pairs the shower records with the LHE record by id.
  - Shower side: the `lheId` of each `vpolio.ttRecords` row (100000 · `lheChunk` + `lheIndex` of the ntuple).
  - LHE side: `lheTruth.eventIds(lhe)` = `lheChain.eventId(lheChunk, lheEvent)` from the `#lheid` lines. On the
    production records it equals the record's `lheIndex` (checked below).
  - It returns iTT = 0..n−1: every shower row, exactly once.
  - LHE rows without a shower row are left out: events passed over by Herwig, failed, or not l+jets after the shower.
  - It raises ValueError for:
    - ids missing on either side;
    - a repeated id on either side;
    - a shower id absent from the LHE record (records of another chunk or sample);
    - a pair whose two W masses differ by more than `MASS_TOL` = 10⁻⁴ GeV (`massCheck`; the float32 storage gives
      ≤ 8 × 10⁻⁶).
- *Records without ids.* The template sets (`TTsemi_*`, 230 sets; `cols.py` on seven of them) carry no id on either
  side. The production sets (t1*, h40*, s56*, qq*) carry it on both.
  - For them, `matchOrdered` uses the order in which the shower wrote the events: each shower row takes the next
    unused LHE row whose two W masses agree within 10⁻⁴ GeV, within 1000 rows.
  - If there is none, it takes the only unused row anywhere that agrees. This is the start of another group: the
    older sets wrote their groups in another order than the LHE chunks.
  - It refuses a row with no partner, a row with several partners anywhere, and more than 1000 such searches.
  - Its one blind spot [I]: a passed-over LHE event, lying before the true partner, whose two W masses both agree
    within 10⁻⁴ GeV with the next shower row. Its probability is about 10⁻⁸ per skipped event.
- *Which join is used.* `lheTruth.join` uses `match` when either side carries ids, else `matchOrdered`. Both are
  exact or raise, so there is no silent fallback. A record set with ids on one side only is refused.
  - The old cell join stays only as `matchByMass`, for explicit use. Its docstring states the loss.
- *Callers changed:*
  - `records.loadHP`, which reaches `withVariantsOne(hp=True)`, `pairBenchmark.py` and `nullByChunk.py`;
    `tt_lheId` was added to `LOADER_COLUMNS`;
  - `showerHelicity.eventColumns` and its reader, which reads `lheId` when the LHE record has ids;
  - in the AN, `ttcommon.hpByEvent`, `make_deltaresponse.py`, `make_categories.py`, `make_truthdef.py` and
    `make_polsim.py` now call `join`;
  - `make_truth.matchingCheck` now calls `matchByMass` explicitly, because it describes that join (see Open).
- *Prediction:*
  - every shower row of t1P1 (3 998 419) and t1H0 (3 998 003) is paired;
  - the t1H0 LHE rows without a partner are Herwig's 416 passed-over events;
  - the kept pairs of the old join all agree with the new pairs;
  - means are unchanged, since the old loss depends on the W masses only;
  - yields rise by 1/0.958.
- *Cost:* local, about 15 min of reads over xrootd; no condor, nothing written on EOS.

**Validation** (`analysis/tests/test_lheTruth.py`, `test_recordsSelection.py`; 28 tests pass).
- *Known answers.*
  - A production record whose W masses take four values only, with the shower rows a permutation of 90% of the LHE
    events: `match` pairs all of them, and `matchByMass` pairs none.
  - A template record with 12% passed over, in single events and runs of 20, and its four groups written in the
    order 2, 0, 3, 1: `matchOrdered` returns the known rows for block sizes 64 and 4096.
  - In that record, exactly the two backward group starts (groups 0 and 1) need the search anywhere: `maxJumps=1`
    is refused and `maxJumps=2` accepted.
  - Two rows written in swapped order still get their own events.
  - `loadHP` gets the injected angles of every event, both with ids (LHE chunk 3) and without ids on either side
    (the `matchOrdered` path of every template set; the LHE rows are a permutation of the shower order).
- *Planted defects that must fail, and do:*
  - ids shifted by one: the mass check fails;
  - records of chunks 7–9 against chunks 0–2;
  - a repeated id on the shower side, and an LHE chunk merged twice;
  - ids on one side only, in both directions (`join` refuses);
  - an ordered record of another sample;
  - an event written twice;
  - an ambiguous group start;
  - shower events or LHE indices out of order;
  - a shower event whose LHE event is missing (`loadHP`).
- *Mutation check* (`mutate.sh`): each of 13 mutants of `lheTruth.py` makes tests fail:
  - no mass check;
  - no missing-id check;
  - one row too far after a search;
  - no mass agreement in the ordered join;
  - ambiguity accepted;
  - used rows reusable;
  - window search only;
  - `join` always ordered;
  - no LHE-side repeated-id check;
  - no `maxJumps` limit;
  - no ascending-order check;
  - `join` ordered when only the LHE side has ids;
  - `join` by id only, which fails the `loadHP` test without ids.
  The four mutants before the last were found by the reviewer (`reviews/20261215-hard-process-join.md`, item 4).
- Related tests (`test_lheChain`, `test_lhePilot`, `test_submitVg`, the AN's `test_anNumbers` and `test_make_fullsim`)
  pass, and `tools/check_docs.py` gives 0 findings.

**Known-answer run on the merged records** (`known_answer.py`, `ka_4M.json`, `ka_t1H0r.json`):

| | t1P1 | t1H0 | t1H0r |
|---|---|---|---|
| shower rows; paired, each once | 3 998 419; 3 998 419, yes | 3 998 003; 3 998 003, yes | 402 295; 402 295, yes |
| merge's event count (meta nEvents) | 3 998 419 | 3 998 003 | 402 295 |
| LHE rows; without a shower row | 3 998 419; 0 | 3 998 419; 416 (the passed-over events) | 402 341; 46 |
| largest W-mass difference of the pairs | 7.6 × 10⁻⁶ GeV | 7.6 × 10⁻⁶ GeV | 7.0 × 10⁻⁶ GeV |
| `eventIds` = record `lheIndex` | yes | yes | yes |
| old join: kept; its pairs equal to the new | 71.7%; yes | 71.7%; yes | 95.9%; yes |
| old join kept, by \|m_Wh − 80.4\| (0–0.5, 0.5–1, 1–2, 2–5, > 5 GeV) | 53.4, 62.2, 76.2, 91.0, 98.6% | the same | 92.7, 94.6, 97.0, 98.9, 99.7% |

**What the old join cost the results already quoted.** Every template set joins exactly with `matchOrdered`
(`survey_summary.txt`). The old join kept:

| sets | events | kept: all, \|m_Wh − 80.4\| < 0.5 GeV, AN window | ρ₀₀ (hard process, window): \|kept − all\| / σ_stat |
|---|---|---|---|
| `TTsemi_tmpl{0..9}_r4` (the 4M set) and its 18 variations, `TTsemi_chain`, `_W0`, `_WT`, `_ext1`, `_incl*_r4`, `_tmpl*` | 350k–400k | 95.8–96.0%, 92.5–92.9%, 95.5–96.0% | ≤ 0.36 per set; 4M pooled +0.00012 ± 0.00018 against σ 0.00086 (0.14) |
| `TTsemi`, its 8 variations, `_stage*`, `_pt450` | 104k–113k | 98.6%, 97.5–97.7%, 98.5–98.7% | ≤ 0.21 |
| `TTsemi_W0_notrunc_r4`, `_WT_notrunc_r4` | 200k | 97.8%, 96.3%, 97.8% | ≤ 0.09 |

Through `loadHP` itself (`loadhp_compare.py`; generator selection with the window, 200 ≤ pT_W < 450 GeV):

| sample | rows and yield, old / exact | hard-process ρ₀₀ of the rows, exact (σ) → old | soft-drop mass, exact (σ) → old |
|---|---|---|---|
| `TTsemi_tmpl0_r4` | 0.9579 | 1.15701 (0.00320) → 1.15703 | 85.783 (0.027) → 85.764 GeV |
| `TTsemi_tmpl0_r4_Herwig` | 0.9580 | 1.17816 (0.00342) → 1.17771 | 85.663 (0.030) → 85.643 GeV |
| `TTsemi_chain` | 0.9571 | 1.15323 (0.00322) → 1.15237 | 85.811 (0.027) → 85.789 GeV |

Why mass-correlated quantities move: the old join dropped events whose two W masses fell in a cell shared with
another event, so it kept 92.5–92.9% of the events with |m_Wh − 80.4| < 0.5 GeV against 95.8–96.0% of all. The kept
events are depleted near the peak, and any quantity correlated with the hadronic-W mass is biased, with one sign.
The angular quantities moved much less. By kind of quantity:
- **Yields, and what is normalised by them.**
  - The yields read through `loadHP` were low by the kept share: 4.2% on the 400k sets, 1.4% on the 112k sets and
    2.2% on the 200k sets. A projected precision scales as 1/√yield, so it was too large by +2.1%, +0.7% and +1.1%.
  - An efficiency moves when only one of its two yields comes through the join. `make_detgap` divides the
    full-simulation yield (`fsYield<ch>Mass`, no join) by the generator-level `selYield` from `loadHP`. On
    `TTsemi_chain` (`detgap_yield.py` of the reviewer, rerun here) `selYield` is 126 171 → 131 886 (plus) and 126 545 → 132 227 (minus), +4.5%. So, for plus (minus):
    - `gapSelEff` 0.74 → 0.71 (0.72 → 0.69);
    - `gapSelEffNNLO` 0.50 → 0.48 (0.49 → 0.47);
    - `gapEffScale` 1.16 → 1.19 (1.18 → 1.21);
    - `gapSel` −2.2%.
    `\gapSelEffNNLOplus` and `\gapEffScaleplus` are quoted in `abstract.tex`, `sec_plan.tex`, `sec_precision.tex`
    and `sec_sel.tex`. The generator-level precisions of `make_detgap` come from `ttcommon.loadJets` (no join), so its
    other macros do not move.
  - Ratios of precisions computed on the same `loadHP` rows (estimator sets, methods) are unchanged.
- **Means of W-mass-correlated quantities.** The soft-drop mass mean falls by 0.020–0.022 GeV in all three samples
  above, 0.70–0.81σ each, with the same sign. On the pooled 4M set the same bias would be about 2.3σ [I: it assumes
  the −0.02 GeV of tmpl0 in all ten sets, with σ = 0.027/√10]. The same is expected, untested, for the other mass-like
  columns (jet mass, `jet_mOverE`, `jet_all_M2`) and for fractions defined by the soft-drop window [I].
- **Hard-process ρ₀₀ and angular means.** The hard-process ρ₀₀ moved by at most 0.36σ per set (survey above) and
  0.14σ on the pooled 4M set. Fitted parameters and shower-level estimator means were not checked one by one.
- **Shifts between samples showered from the same LHE events.** The old join dropped nearly the same LHE events in
  both samples [I: its cells use the masses, which both samples share], and the paired results show no detectable
  change. The reviewer's paired Poisson bootstrap (`review_join/shift_paired.py`,
  tmpl0) gives, old minus exact Herwig − Pythia shift: −0.00067 ± 0.00086 on the shower-level 2 − 5cos²θ (shift
  +0.02150 exact), −0.00047 ± 0.00073 on the hard-process value and −0.001 ± 0.008 GeV on the soft-drop mass. Their
  MC errors were 2.1% too large.
- **Match fractions.** `tdMatch*` and `psMatchFrac` become 100.0 with the exact join. `truthMatchFrac` and the
  matched/unmatched ρ₀₀ of `make_truth.matchingCheck` describe the legacy join, which it still calls explicitly.

| where | what (samples) | through | effect of the old join |
|---|---|---|---|
| AN `make_precision`, `make_intervals`, `make_spinres` | σ, intervals per 100 fb⁻¹ (4M set) | `loadHP` (`make_precision.load`) | σ +2.1%; interval ends move with it |
| AN `make_detgap` | `gapSelYield`, `gapSelEff`, `gapSelEffNNLO`, `gapEffScale`, `gapSel` (`TTsemi_chain`) | `loadHP` (`selYield` only) | +4.5% in `selYield`: the efficiencies 4.5% too large, two abstract numbers move (above) |
| AN `make_containment`, `make_methods`, `make_categories`, `make_resolved`, `make_estimators` | σ, fractions, closure, mass-window selections (4M set, chain, ext1) | `loadHP`, `make_categories.eventTruth` | σ +2.1%; mass-correlated means and fractions biased (soft-drop mass 0.7–0.8σ per set) |
| AN `make_syst`, `make_recoil`, `make_mccheck`, `make_estimators` (shifts), `make_deltaresponse` | shifts of the 4M set's variations | `withVariants(hp=True)`, `join` | shifts: no detectable change (paired, above); their MC errors +2.1% |
| AN `make_charge` (`TTsemi_ext1`), `make_stages` (`TTsemi_stage*`), `make_polsim` (W0, WT, chain), `make_merged_an` (`TTsemi_pt450`, `hpByEvent`, kept 98.6%) | correlations, means, closure, efficiency ratios | `loadHP`, `join`, `hpByEvent` | hard-process ρ₀₀ ≤ 0.36σ; mass-correlated means biased; errors +0.7–2.1% |
| AN `numbers_truthdef.tex` `tdMatch*` (95.8, 96.0, 95.9), `numbers_polsim.tex` `psMatchFrac` (95.8), `numbers_truth.tex` `truthMatchFrac` (95.9) and the matched/unmatched ρ₀₀ | the matching itself | `join`; `matchByMass` | `tdMatch*` and `psMatchFrac` become 100.0; the paragraph of `sec_sim.tex` (lines 84–91) describes a join that is gone |
| journal and `design_inputs.md`: `pairBenchmark` precision 0.0060 per 100 fb⁻¹ (tmpl0_r4) | σ | `loadHP` | about 0.0059; the precision ratios and the variation shifts are unchanged |
| `helicity_after_shower.md` | paired level differences (3.84M) | old `match` | differences of angular quantities: bias expected small [I: the loss depends on the masses, not on the decay; not measured]; errors +2% |
| this file: `nullByChunk` pulls (s56, chunks of 10k), within-chunk pairs (1496 of about 1500) | | `loadHP` | 4.0% (s56P1new), 0.9% (s56H0eos) and 1.9% (h40H0) of the events lost; the pulls are unaffected, since a shift and its error come from the same rows |

`nullByChunk`'s stored-against-matched id comparison passed by construction once `loadHP` joined by those ids, and
is removed. Its `checkPairing` on the stored ids, with the angles of each sample's own LHE record, stays.

**Regeneration** (lead's decision: every AN number that reads through `loadHP` or the join is regenerated). Not run
yet; the `.tex` is not edited. Costs are those of the last successful condor job of each step
(`condor/an/<script>_<time>/condor.log`, `S2/an_costs.py`, `an_costs_args.py`). Each submission needs its local
`quick.py` known-answer run first (`submit_an.py`).

| step (submit_an.py --lazy) | reads through | output | last job: wall, memory used |
|---|---|---|---|
| `make_precision.py --compute` (4M set) | `loadHP` | `result_precision.json` | 0.41 h, 2.1 GB |
| `make_spinres.py --compute` | `make_precision.load` | `result_spinres.json` | 0.04 h, 1.5 GB |
| `make_intervals.py --part fc/bayes` per charge, configuration, parameter | `make_precision.load` | `diag_intervals_*.npz` (then `--combine` locally) | last batch (2026-12-11) 36 jobs, 8.7 h; 0.8–5.5 GB |
| `make_deltaresponse.py --compute` (default; `--partons b, noB, containment`; `--tag Herwig, stageFSR, stageHad`) | `make_intervals.data`, `join` | `result_deltaresp[_NAME].json` | 7 jobs, 0.22 h; ≤ 0.9 GB |
| `make_estimators.py --compute` | `withVariants(hp=True)` | `result_estimators.json` | 1.23 h, 3.2 GB |
| `make_recoil.py --compute` | `withVariants(hp=True)` | `result_recoil.json` | 1.00 h, 1.4 GB |
| `make_polsim.py --compute` | `loadHP`, `join` | `result_polsim.json` | 0.61 h, 1.4 GB |
| `make_methods.py --compute` and `--compute --swap` | `loadHP` | `result_methods[_swap].json`, `.npz` | 2 × 0.12 h, 1.7 GB |
| `make_syst.py --compute` and `--compute --nowindow` | `loadHP` | `result_syst[_nowindow].json` | 1.45 + 1.29 h, ≤ 1.2 GB |
| `make_categories.py` (no cached result) | `eventTruth` (`join`) | `numbers_categories.tex`, tables | 0.93 h, 4.2 GB |
| `make_resolved.py` | `make_categories.candidates` | `numbers_resolved.tex`, tables | 0.54 h, 5.9 GB |
| `make_mccheck.py` | `withVariantsOne(hp=True)` | `numbers_mccheck.tex` | 1.02 h, 2.0 GB |
| `make_stages.py` | `loadHP` | `numbers_stages.tex`, tables | 0.27 h, 3.7 GB |
| `make_containment.py` | `loadHP` | `numbers_containment.tex`, tables | 0.10 h, 1.7 GB |
| `make_detgap.py` | `loadHP` | `numbers_detgap.tex` | no job on record (its docstring names condor) |
| `make_charge.py`, `make_merged_an.py`, `make_truthdef.py` | `loadHP`, `hpByEvent`, `join` | `numbers_charge`, `_merged`, `_truthdef.tex` | local (dev), one sample each |

In all about 58 jobs and 18 core-hours of wall time plus `make_detgap`; `make_intervals` takes 8.7 of them. Then the
local report steps of the compute scripts (without `--compute`), and the scripts that read their numbers: `make_budget` (precision, detgap, syst),
`make_foundation` (polsim, deltaresp), `make_noinfo` and the report of `make_spinres` (precision). `make_truth` needs
no rerun: its matching check calls `matchByMass` on purpose.

**Open.**
- AN: the regeneration above (lead). Rewrite the `sec_sim.tex` paragraph on the matching, since the pairing is now
  exact, and every sentence that quotes the moved numbers (the detgap efficiencies in the abstract, `sec_plan.tex`,
  `sec_precision.tex`, `sec_sel.tex`). `make_truth.matchingCheck` and its four macros describe the old join and can
  then go.
- `TTsemi_ext1_CP5CR2` and `TTsemi_ext1_reseed` have no `_lhe.npz`. `loadHP` could never read them, and nothing was
  changed for them.

## Tier 1 step 2: the resolved and E1/E3 ranges

The 13 ranges of the recipe were submitted by the lead at about 17:00 on 2026-12-15 (chunks 1–160 of `vgResolvedP` in
5 parts, 1–81 of `vgE1P` and 1–82 of `vgE3P` in 10 parts). Each sample below counts its 805, 820 or 830 jobs, the
chunk-0 pilot included.

**How the samples were checked** (S `rs_eos.sh`, `rs_status.py`, `rs_pick.py`, `rs_content.sh`, `rs_job.sh`,
`rs_part.py`, `rs_records.py`, `rs_summary.py`, `rs_table.py`; watcher `rs_loop.sh`; outputs in `/tmp/wf_s2r`):
- **Completeness, every job:**
  - the `.done` file;
  - vpolgen's segment lines: events written plus the losses it counts (failures, filtered, passed over) against the
    slice of the chunk, n(p+1)//K − n p//K, with n the `events_out` of the LHE chunk json;
  - the records line (events = written);
  - stderr beyond the LHAPDF banner;
  - `condor_history` on lpcschedd4, 5 and 6: exit code, starts, CPU, wall, memory, disk, node;
  - the EOS listing: the shower file and records tar of every (C, p), bytes per event within a factor 1.5 of the
    median.
- **Content, on 50 jobs per sample:**
  - The jobs are 50 random chunks with one random part each (numpy seed 20261215). The same jobs are used in every
    sample of a set (resolved, E1, E3), and the chunk-0 pilot comes on top.
  - The checks are the pilot's: ids against the full LHE chunk and inside the slice; lost events against the slice
    (`showerval.lostCheck`, unaccounted and missing); W and top sums; soft sides above 10⁻⁴ (`showerval.softEvents`);
    lepton outside; labels; momentum flag; for H1, the dipole fraction.
  - The records of the same job: meta = entries, kinds aligned on (event, jetIdx), tt unique and in the slice, lhe
    rows = the slice with `lheIndex` its ids, LHE weights finite, the NaN rule (`s2_nan.py`).
  - Events with an empty truth record (`nTruth` 0, as in t1H1) are counted and left out of the truth checks
    (`rs_part.py`). The pilot's `rp_part.py` stops with a ValueError on such an event: checked on t1H1 chunk 6, where
    `rs_part.py` counts 1 (LHE id 602254).
  - Decision: 50 jobs rather than 50 whole chunks, run on the login node (13 s per job), because no submission was
    allowed (`Vpol_tt_semi_QUESTIONS.md`, Decisions made).
- **Soft-side reference:** 0.267% ± 0.018% (the resolved pilots of P0–P4, P7, P8). z adds the job count's Poisson
  error and the reference error in quadrature.
- **Slow jobs:** a running job is flagged above 3 × its sample's median wall time and reported to the lead with its
  node.

**Completeness and cost**

| Sample | jobs: exit 0, 1st start | events (= slices) | lost counted | files + tars on EOS; outliers | CPU-h | gen ms/ev median; CPU ms/ev | wall median (max) min | memory MB; disk GB | GB files, tars |
|---|---|---|---|---|---|---|---|---|---|
| t1rP0 | 805 of 805: 805, 805 | 4 012 281 (yes) | 0 | 805 + 805; 0 | 127.5 | 94.5; 114.4 | 9.8 (40.3) | 784; 0.17 | 32.49, 7.96 |
| t1rP1 | 805 of 805: 805, 805 | 4 012 281 (yes) | 0 | 805 + 805; 0 | 43.8 | 28.8; 39.3 | 4.0 (26.1) | 782; 0.17 | 21.41, 7.18 |
| t1rP2 | 805 of 805: 805, 805 | 4 012 281 (yes) | 0 | 805 + 805; 0 | 45.0 | 30.5; 40.4 | 4.1 (23.7) | 783; 0.17 | 21.40, 7.18 |
| t1rP3 | 805 of 805: 805, 805 | 4 012 281 (yes) | 0 | 805 + 805; 0 | 44.8 | 30.1; 40.2 | 4.1 (38.9) | 783; 0.17 | 21.44, 7.18 |
| t1rP4 | 805 of 805: 805, 805 | 4 012 281 (yes) | 0 | 805 + 805; 0 | 100.3 | 77.0; 89.9 | 7.8 (39.0) | 784; 0.17 | 21.57, 7.18 |
| t1rP5 | 805 of 805: 805, 805 | 4 012 281 (yes) | 0 | 805 + 805; 0 | 69.5 | 50.1; 62.3 | 5.8 (57.2) | 783; 0.17 | 21.32, 7.18 |
| t1rP6 | 805 of 805: 805, 805 | 4 012 281 (yes) | 0 | 805 + 805; 0 | 43.7 | 30.5; 39.2 | 4.2 (18.4) | 784; 0.15 | 21.39, 7.18 |
| t1rP7 | 805 of 805: 805, 805 | 4 012 281 (yes) | 0 | 805 + 805; 0 | 46.1 | 34.1; 41.4 | 4.3 (34.9) | 784; 0.17 | 21.73, 7.19 |
| t1rP8 | 805 of 805: 805, 804 | 4 012 281 (yes) | 0 | 805 + 805; 0 | 42.0 | 31.1; 37.6 | 4.2 (34.4) | 783; 0.15 | 20.98, 7.18 |
| t1E1 | 820 of 820: 820, 820 | 4 002 382 (yes) | 0 | 820 + 820; 0 | 130.5 | 105.7; 117.3 | 10.1 (38.8) | 963; 0.12 | 22.23, 12.22 |
| t1E3 | 830 of 830: 830, 829 | 4 028 965 (yes) | 0 | 830 + 830; 0 | 124.8 | 101.0; 111.5 | 10.3 (32.2) | 936; 0.12 | 22.36, 12.19 |

**Content of the 50 jobs**

| Sample | jobs; events | ids: mismatch, not in LHE, repeated; lost: unaccounted, missing | W, top sums max | soft sides > 1e-4 (50 jobs) | χ² / ndf | z vs ref | pilot (chunk 0); pilot vs range | lepton outside | NaN rule: off; below cut; ±inf |
|---|---|---|---|---|---|---|---|---|---|
| t1rP0 | 50; 249 232 | 0, 0, 0; 0, 0 | 1.1e-07, 1.1e-07 | 307 / 112 562 = 0.273% ± 0.016% | 70.6 / 49 | +0.2 | 0.318%; +0.8σ | 0.37% | 0; 9; `near__dRmin` only |
| t1rP1 | 50; 249 232 | 0, 0, 0; 0, 0 | 1.1e-07, 1.0e-07 | 300 / 112 058 = 0.268% ± 0.015% | 49.5 / 49 | +0.0 | 0.288%; +0.4σ | 0.36% | 0; 1; `near__dRmin` only |
| t1rP2 | 50; 249 232 | 0, 0, 0; 0, 0 | 1.1e-07, 1.1e-07 | 311 / 112 379 = 0.277% ± 0.016% | 41.7 / 49 | +0.4 | 0.293%; +0.3σ | 0.35% | 0; 6; `near__dRmin` only |
| t1rP3 | 50; 249 232 | 0, 0, 0; 0, 0 | 1.1e-07, 1.1e-07 | 310 / 112 071 = 0.277% ± 0.016% | 46.5 / 49 | +0.4 | 0.215%; -1.3σ | 0.35% | 0; 3; `near__dRmin` only |
| t1rP4 | 50; 249 232 | 0, 0, 0; 0, 0 | 1.1e-07, 1.1e-07 | 317 / 112 288 = 0.282% ± 0.016% | 43.5 / 49 | +0.6 | 0.240%; -0.9σ | 0.37% | 0; 2; `near__dRmin` only |
| t1rP5 | 50; 249 232 | 0, 0, 0; 0, 0 | 1.1e-07, 1.1e-07 | 316 / 112 558 = 0.281% ± 0.016% | 66.7 / 49 | +0.6 | 0.470%; +2.8σ | 0.38% | 0; 4; `near__dRmin` only |
| t1rP6 | 50; 249 232 | 0, 0, 0; 0, 0 | 1.1e-07, 1.1e-07 | 297 / 112 029 = 0.265% ± 0.015% | 63.9 / 49 | -0.1 | 0.124%; -3.9σ | 0.37% | 0; 4; `near__dRmin` only |
| t1rP7 | 50; 249 232 | 0, 0, 0; 0, 0 | 1.1e-07, 1.1e-07 | 325 / 111 900 = 0.290% ± 0.016% | 59.1 / 49 | +1.0 | 0.241%; -1.0σ | 0.37% | 0; 2; `near__dRmin` only |
| t1rP8 | 50; 249 232 | 0, 0, 0; 0, 0 | 1.1e-07, 1.1e-07 | 326 / 112 872 = 0.289% ± 0.016% | 48.6 / 49 | +0.9 | 0.275%; -0.3σ | 0.37% | 0; 4; `near__dRmin` only |
| t1E1 | 50; 243 998 | 0, 0, 0; 0, 0 | 1.0e-07, 1.0e-07 | 282 / 110 224 = 0.256% ± 0.015% | 43.3 / 49 | +0.5 | 0.252%; -0.1σ | 0.27% | 0; 23; `near__dRmin` only |
| t1E3 | 50; 242 607 | 0, 0, 0; 0, 0 | 1.1e-07, 1.1e-07 | 294 / 109 027 = 0.270% ± 0.016% | 31.3 / 49 | +1.3 | 0.295%; +0.6σ | 0.27% | 0; 21; `near__dRmin` only |

The z of the resolved samples is against the resolved reference (0.267% ± 0.018%). The z of E1 and E3 is against the
boosted 4M rate (0.248% ± 0.006%), since they have the boosted cuts.

**Pythia and E1/E3: complete, and every check passes** (status at 21:47).
- **Completeness:**
  - Every job has exit code 0 and its shower file and records tar on EOS, with no size outlier. Every job's events
    equal its slice; no event is lost and no job has more than one segment.
  - The jobs started twice were removed or held and redone by the lead: t1rP5 100/4 (slow on cmswn2245), t1rP8
    58/0 and t1E3 33/7 (both held after Pythia segfaulted at the start on cmswn2170, 19:41), t1E1 73/8 (slow on
    cmswn2254) and t1E3 81/4 (slow on cmswn2167). Only the last record of each counts.
- **Content (50 jobs per sample):** ids 0 mismatches, 0 not in the LHE chunk, 0 repeated, all inside the slice;
  lost 0 unaccounted, 0 missing.
  - W and top sums ≤ 1.1 × 10⁻⁷; momentum flag 0.
  - Records: every part consistent (rows, alignment, slices, `lheIndex`). NaN rule 0 off, with 1–23 rows below the
    cut per sample; ±inf only in `near__dRmin`.
  - No event with an empty truth record.
  - Lepton labels lepW 0.99999–1.0: 0–2 of about 244 000 leptons are not labelled lepW. The label check is a
    nearest-lepton match within ΔR 0.05, not exact.
  - b labels 0.946–0.953 against 0.936–0.942 expected, as in the pilots.
- **Soft sides: P5 and P6 settled.** The ranges agree with the reference in every sample (z from −0.1 to +1.0).
  - The nine Pythia samples agree with each other: χ² 2.4 for 8 degrees of freedom. Pooled: 2 809 of 1 010 717
    sides, **0.278% ± 0.005%**; hadronic 0.273%, leptonic 0.283%.
  - P5 range: 0.281% ± 0.016%. P6 range: 0.265% ± 0.015%.
  - The pilots' deviations are confined to chunk 0. P5 had 52 for 30.7 expected (P(≥ 52) = 2.9 × 10⁻⁴); P6 had 14
    for 31.4 (P(≤ 14) = 4.2 × 10⁻⁴). Each excess or deficit is spread over all five parts (P5 8, 6, 16, 14, 8; P6 2,
    1, 6, 0, 5), so no single job seed causes it.
  - The job-to-job spread in the ranges is close to Poisson: χ² summed over the nine samples 490 / 441 (p = 0.05),
    the largest P0 at 70.6 / 49 (p = 0.02).
  - Why chunk 0 gave two counts this far out is not known. The boosted step 2 also met its two extremes on chunks 0–4
    (t1P8 chunk 0 high, p8r low). It is not needed for production: the reference for the resolved samples is the
    ranges' 0.278% ± 0.005%.
  - **Reshower test of chunk 0** (approved by the lead; prepared, to be submitted by the lead):
    - **Jobs:** `t1rP5z` and `t1rP6z`, chunk 0 of `vgResolvedP` in the pilots' 5 parts, the same events and slices,
      no records.
    - **Seeds:** `--seed-offset 600000`, so P5 912000–912004 and P6 1466000–1466004. These collide with no seed of
      any earlier submission of the same card, restarts included; the nearest other seed is 344 401 away
      (S `z_seeds.py`).
    - **Outputs:** shower files to the pilot area `20261211_vpolshower-pilot/t1rP5z` and `t1rP6z`; neither name
      existed on EOS or under `condor/`.
    - **Nodes:** slow and faulty nodes excluded in the jdl (S `z_dry.sh`: the dry run of `submit_shower.py`, then
      the requirements line). The lead replaced that line with the full exclusion list, which adds cmswn2235 and
      2187.
    - **Submitted** by the lead on lpcschedd5: clusters 31378182–31378186 (t1rP5z parts 0–4) and 31378187–31378191
      (t1rP6z). Read by `z_read.sh`.
    - **Result: both inside the predicted range.** P5 37 of 11 222 sides (0.330%; 31.2 expected), P6 29 of 11 377
      (0.255%; 31.6 expected). Per part: P5 8, 8, 6, 7, 8; P6 6, 7, 3, 7, 6.
    - All 10 jobs are complete: ids 0 mismatches, lost 0 unaccounted and 0 missing, events = slices.
    - On the same chunk-0 events with new seeds, neither card repeats its pilot (52 and 14). The deviations are not a
      property of the chunk-0 events with those cards: they were a chance pair, or something tied to the pilots'
      five seeds per card, which no further test here can tell apart.
    - The resolved reference is the ranges' 0.278% ± 0.005%.
  - **Is the pilot chunk 0 of P5 and P6 the product of its own card?** The lead pointed out that the two pilot counts
    are each about 3.5σ, in opposite directions, so that chance is a poor reading (pair probability about 10⁻⁷).
    Checks (S `z_meta.py`, `z_det.py`, `z_corr.py`, `z_chunks.sh`, `z_seedmove.sh`):
    - **Job definition:** pilot (`submit_0_<p>.jdl`, 15:01), range (`submit_57_0.jdl`, 17:22) and z jdl are the same
      apart from the intended differences.
      - Same executable script, binaries (build3 of 2026-12-12 00:50, unchanged since), card argument, part count,
        memory (1847 MB; z 1000, no records), environment (`RECORDS` on for pilot and range, off for z) and LHE file
        (chunk 0 for pilot and z).
      - The seeds follow seed0 + offset + 100 C + p: P5 512000–512004 (pilot), 912000–912004 (z), 512200+ (range).
      - The pilot's `code.tgz` was overwritten by the range submission (same directory). Its content is pinned by
        the Meta below.
    - **Settings actually used** (each output's Meta, read over xrootd; 5 pilot, 5 z and 5 range files per card):
      - one `codeVersion` (5c817c1bc6df0855);
      - the card's own `settingsFiles` (`nominal.cmnd`, `P5.cmnd` or `P6.cmnd`);
      - one `settingsHash` per card (P5 d33cf25086eac43c, P6 ebb827abfac724d8), with `settingsText` identical line
        by line within each card;
      - each part's own seed;
      - `lheChunk` 0 with the part's positions, `sigmaGen` equal between pilot and z part by part (the same events).
    - **No swap between the two cards:**
      - The settings hashes are each the pilot's own card.
      - The final-state multiplicity per event is a card-sensitive observable:

        | | P5 | P6 |
        |---|---|---|
        | pilot, mean of 5 parts | 552.7 | 546.7 |
        | z, mean of 5 parts | 553.2 | 547.5 |
        | range, 5 files | 552.6–559.4 | 544.8–548.1 |

      - Each part's mean is ± 3.0 (P5) or ± 2.6 (P6). The two cards differ by about 6, so each pilot group sits on its
        own card.
    - **The pilot outputs are reproducible:** P5 part 2 (seed 512002) rerun on the login node from the same slice
      gives all 4 985 events identical to the stored pilot file (Part, Fwd and Truth arrays), the same `weightSum`,
      and the same 16 soft sides. Nothing about the node or the time of the pilot jobs enters.
    - **The five parts' random streams are independent:** the per-event multiplicity of event i in part p against
      part q correlates at |r| ≤ 0.025, as for z, range chunk 2 and P1's pilot (independence: 0.014 rms over the
      4 984 events).
    - **Job-to-job spread in whole chunks:** all 5 parts of 20 chunks of the range.
      - P5: χ² of the chunks 16.3 / 19, of the parts 102.4 / 99 (Poisson).
      - P6: chunks 38.6 / 19 (p = 0.005), parts 135.1 / 99 (p = 0.009), within the chunks 101.6 / 80 (p = 0.05).
        The P6 soft-side count per job is overdispersed, so the pilot's 14 is less extreme than its Poisson
        probability says; P5's 52 is not explained this way.
      - The LHE slices do not drive the counts: per-slice totals over the nine cards give χ² 49.6 / 49, and the
        pulls of two cards on the same slice correlate at −0.006 ± 0.024.
    - **The pilot seeds on other events** (local, as on a worker): the five P5 pilot seeds 512000–512004 and the five
      P6 seeds 1066000–1066004 on the slices of chunk 2 (`--seed-offset 199800`).
      - P5: 37 of 11 237 sides (31.2 expected); per part 12, 7, 4, 12, 2.
      - P6: 29 of 11 444 (31.8 expected); per part 2, 6, 10, 5, 6.
      - The totals equal those of the z test by coincidence: the parts differ, and so do the events and the sides.
    - **Conclusion:** the deviation needs both the chunk-0 events and the pilot's seeds.
      - The same seeds on other events are normal (seed-move), and so are the same events with other seeds (z).
      - The settings are the card's own, the code is the same, and the output is reproduced bit for bit.
      - With those three fixed, a shower job's count is a deterministic function of its events and its random
        stream. Nothing else differs between the pilot and the ranges.
      - So the two counts are draws of their own cards. They are improbable under Poisson (pair about 10⁻⁷; among
        the 9 cards about 10⁻⁵). For P6, the overdispersion measured above makes 14 less extreme than its Poisson
        probability; P5 has no such explanation. That remains an unexplained fluctuation, not a defect found.
    - **Merges: keep chunk 0 in t1rP5 and t1rP6** (proposal). It matches its card by every test above, it is 25 000
      of 4.0M events (0.6%), and it moves each sample's soft-side rate by about 0.001% (P5 +21 and P6 −17 sides out of
      about 1.8M), against the ± 0.016% of each sample's 50-job check. Excluding it (`--merge-chunks 1..160`) would be the choice only if a defect had been found.
    - **Cost:** 10 jobs of about 5 000 events at the ranges' 55 (P5) and 32 (P6) ms of CPU per event without the
      records, about 0.6 CPU-h. My earlier "about 0.2 CPU-h" was too low. 0.3 GB on EOS.
    - **Prediction:** at the ranges' 0.278%, each sample has 31 ± 6 soft sides above 10⁻⁴ (about 11 200 sides;
      95% range 20–42).
      - P5 again near 52 and P6 near 14, with new seeds, would point at the chunk-0 events together with the card,
        since only the seeds change.
      - Both inside 20–42 would make the pilots a chance pair, or something tied to those five seeds.
      - Read with `rs_part.py`, as the ranges.
  - E1 0.256% ± 0.015% and E3 0.270% ± 0.016%, against the boosted 0.248% (z +0.5, +1.3). The boosted criteria hold.
  - The resolved Pythia rate is above the boosted 4M rate (0.248% ± 0.006%) by 0.030% ± 0.008%, a kinematic
    difference between the two selections [I]. The window is relative to the b mass in both.
  - Lepton outside (monitored): resolved Pythia 0.37% pooled (pilot 0.36%), E1 and E3 0.27%.
- **Cost against the pilot's projection** (CPU-h, chunk 0 included):

  | Sample | measured | pilot projection |
  |---|---|---|
  | t1rP0 | 127.5 | 141 |
  | t1rP1–P3, P6–P8 | 42.0–46.1 each, 265.4 together | 39–49 each, 266 |
  | t1rP4 | 100.3 | 98 |
  | t1rP5 | 69.5 | 70 |
  | resolved Pythia | 562.7 | 575 |
  | t1E1 | 130.5 | 148 |
  | t1E3 | 124.8 | 123 |

  - E1 and E3 come to 255 CPU-h together, against the 271 projected and the user's "about 140 each".
  - Memory peaks: 782–784 MB (resolved) and 936–963 MB (E) of 1 827–1 847 requested.
  - Disk: 0.12–0.17 GB of 3.
  - Wall time median 4–10 min; the longest job that counted took 57 min.
- **EOS:** resolved Pythia 203.7 GB of shower files and 65.4 GB of tars; E1 and E3 44.6 GB of files and 24.4 GB of
  tars. The pilots' projection was 241 + 78 GB for all 11 resolved samples and 45 + 25 GB for E.
- **Merges: all 11 can be submitted now** with the recipe's commands (step 3; σ `SR` for t1rP0–P8, `S1` and `S3`
  for t1E1 and t1E3).
  - Each sample has one tar per (C, p): 805, 820 and 830, with no `.r<N>`.
  - Disk requests at 1.5 × tars + 1 GB: t1rP0 12.9 GB, t1rP1–P8 11.8 GB each, t1E1 and t1E3 19.3 GB each.

### Herwig: t1rH0 and t1rH1

| Sample | jobs: exit 0, 1st start | events (slices) | lost counted | files + tars on EOS; outliers | CPU-h | gen ms/ev median; CPU ms/ev | wall median (max) min | memory MB | GB files, tars |
|---|---|---|---|---|---|---|---|---|---|
| t1rH0 | 805 of 805: 805, 805 | 4 011 867 (4 012 281) | 414 | 805 + 805; 0 | 396.8 | 332.2; 356.0 | 29.5 (74.4) | 783 | 18.04, 6.91 |
| t1rH1 | 805 of 805: 805, 805 | 4 011 123 (4 012 281) | 1 154 | 805 + 805; 0 | 983.9 | 848.0; 883.0 | 72.5 (126.3) | 783 | 18.64, 7.02 |

| Sample | jobs; events | ids: mismatch, not in LHE, repeated; lost: unaccounted, missing | W, top sums max | soft sides > 10⁻⁴ | χ² / ndf | pilot (chunk 0); pilot vs range | lepton outside | NaN rule: off; below cut; ±inf |
|---|---|---|---|---|---|---|---|---|
| t1rH0 | 50; 249 211 | 0, 0, 0; 0, 0 | 1.1e-7, 1.1e-7 | 933 / 166 097 = 0.562% ± 0.018% | 51.2 / 49 | 0.515%; −0.8σ | 0.52% | 0; 13; `near__dRmin` only |
| t1rH1 | 51; 254 149 | 0, 0, 0; 0, 1 | 1.1e-7, 0.38 (dipole recoil) | 159 895 / 167 235 = 95.6% ± 0.2% | 2.1 / 50 | 95.6%; −0.1σ | 0% | 0; 7; `near__dRmin`, `jets:dRV`, `jets:dRb` (the 3 jets of empty-truth events) |

- **Completeness:**
  - Both samples have every job at exit 0 and every (C, p) file and tar on EOS, with no size outliers.
  - Events plus counted losses equal the slices for t1rH0. It lost 413 events passed over by Herwig and 1 at a time
    limit: job 28_1 restarted after "no event within the time limit after LHE position 1971", and its second segment
    wrote 3 010 events.
  - t1rH1 is 4 events short of its slices, all identified:
    - 3 are lost in Herwig aborts (jobs 25_4, 97_0 and 151_3, each restarted as a second segment). The aborted event
      is not counted, as in t1H1.
    - 1 is a trailing pass-over: in job 153_1 the missing id is 15309970, the slice's last event. `LheMatcher`
      (`vpolshower.h`) counts an event as passed over only when a later event matches, so a dropped last event is
      neither written nor counted in `lhePassed`.
    - At t1rH1's pass-over rate (2.9 × 10⁻⁴ per event) 0.23 of the 805 jobs are expected to end on one, so a single
      case is unremarkable (P(≥ 1) = 0.21).
  - Jobs that ran twice:
    - t1rH0 22_2: its first run, on cmswn2245, was removed.
    - t1rH1 96_3 and 97_0: removed after 6 min on cmswn2167.
    - t1rH1 83_2 and 84_2: removed after 3.0 h on cmswn2231, against a median of 72.5 min, which I had flagged.
      They were resubmitted with the same seeds on lpcschedd5 (31379463 and 31379464), with cmswn2231 excluded, and
      took 56 and 73 min.
    - The CPU-h above counts each job's last run only. The removed runs add 7.4 CPU-h: 5.9 from the two on
      cmswn2231, 1.4 from t1rH0 22_2 and 0.1 from the two on cmswn2167.
- **Content** (the 50 random jobs; for t1rH1 also job 153_1, read for its missing event):
  - **H0 soft sides:** hadronic 933 of 82 911 = 1.13% ± 0.04%, against the pilot's 1.02% ± 0.11% (z +0.9). Leptonic
    0 of 83 186. Both meet their criteria (≤ 2%; 0).
  - **H1 dipole fraction above 1 GeV:** leptonic 30.4% and hadronic 30.4%, against the pilot's 29.9% and 30.5%;
    the criterion is 20–50%.
    - The soft-side rate (95.6%) has no criterion: the dipole moves nearly every decay. It equals the pilot's.
    - Top sums reach 0.38 by design (the recoil of the dipole shower); the W sums stay at 1.1 × 10⁻⁷.
  - **Empty truth:** 6 t1rH1 events of the 254 149 checked (2.4 × 10⁻⁵; t1H1 had 47 in 4.0M) have no truth tops.
    `ttRecords` drops them, as in t1H1.
    - Their 3 jets have no tt row.
    - They are exactly the rows with ±inf `jets:dRV` and `jets:dRb`, since there is no truth V or b.
    - The NaN rule holds on every other row.
  - **Lepton outside:** H0 0.52% (pilot 0.56%), H1 0% (pilot 0%).
- **Cost against the pilot's projection:**
  - t1rH0 396.8 CPU-h, against 378 projected (+5%).
  - t1rH1 983.9 CPU-h, against 904 (+9%). Its generation is slower than the pilot's 719 ms per event (median 848),
    which the pilot's 5 jobs could not pin down (their range was 695–1172).
  - The resolved tier 1 comes to 1 943 CPU-h (Pythia 562.7, H0 396.8, H1 983.9), against the 1 860 projected
    (+4%). With E1 and E3 (255, projected 271) the total is 2 198 CPU-h, against 2 131.
  - Memory 783 of 2 000 MB. Disk: the jobs' values are HTCondor's DiskUsage, which is rounded up (see the merges).
- **EOS:** t1rH0 18.04 + 6.91 GB and t1rH1 18.64 + 7.02 GB, against the projected 18.0 and 18.7 GB of files.
- **Merges:**
  - t1rH0 was submitted by the lead (lpcschedd6 86836494) and is inspected below.
  - t1rH1 was ready at 01:16 (σ `SR`, 805 tars, no `.r<N>`) and submitted by the lead (lpcschedd5 31380762). It
    peaked at 10.5 GB, as predicted (1.5 × 7.02 GB).
- **Proposal on the uncounted losses** (Herwig aborts and trailing pass-overs; documented here, no merged file
  changed):
  - They are about 1 per million events (4 in t1H1, 4 in t1rH1, 0 in t1H0 and t1rH0), below every statistical
    use.
  - `vpolhepmc` could drain the reader after its loop and count the rest of the slice as passed over.
  - The merge meta could record `lostCheck`'s `missing`.
  - Either is a code change for the lead to decide.

### The merges of the 13 samples

All 13 merges ended with exit 0. Each was read back as the boosted ones were: `merge_inspect.py` and `merge_hp.py`
(S `merge_hp.sh`), reading column subsets, since the whole LHE kind (3.9 GB) does not fit the login node. Disk peaks
are the unrounded values of the termination event in `merge.log`.

| Merge | events (LHE) | groups; sourceTars; superseded | σ_pb | tt: unique, ascending; Σw / σL − 1 | jet rows (jobs' sum) | join: tt rows paired; loadHP rows = jets in tt | CPU h; wall min | disk peak / request | memory MB | GB on EOS |
|---|---|---|---|---|---|---|---|---|---|---|
| t1rP0 | 4 012 281 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; 0e+00 | 759 189 (=) | 4 012 281 of 4 012 281; 759 189 of 759 189 | 0.45; 79 | 11.4 / 12.7 GB | 1071 | 7.74 |
| t1rP1 | 4 012 281 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; 0e+00 | 760 284 (=) | 4 012 281 of 4 012 281; 760 284 of 760 284 | 0.50; 89 | 10.6 / 11.5 GB | 333 | 6.95 |
| t1rP2 | 4 012 281 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; 0e+00 | 758 880 (=) | 4 012 281 of 4 012 281; 758 880 of 758 880 | 0.37; 106 | 10.6 / 11.5 GB | 334 | 6.95 |
| t1rP3 | 4 012 281 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; 0e+00 | 760 268 (=) | 4 012 281 of 4 012 281; 760 268 of 760 268 | 0.39; 116 | 10.7 / 11.5 GB | 334 | 6.96 |
| t1rP4 | 4 012 281 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; 0e+00 | 759 671 (=) | 4 012 281 of 4 012 281; 759 671 of 759 671 | 0.37; 110 | 10.6 / 11.5 GB | 334 | 6.95 |
| t1rP5 | 4 012 281 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; 0e+00 | 757 705 (=) | 4 012 281 of 4 012 281; 757 705 of 757 705 | 0.45; 183 | 10.5 / 11.5 GB | 337 | 6.95 |
| t1rP6 | 4 012 281 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; 0e+00 | 760 107 (=) | 4 012 281 of 4 012 281; 760 107 of 760 107 | 0.50; 126 | 10.7 / 11.5 GB | 334 | 6.96 |
| t1rP7 | 4 012 281 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; 0e+00 | 762 018 (=) | 4 012 281 of 4 012 281; 762 018 of 762 018 | 0.81; 91 | 10.6 / 11.5 GB | 341 | 6.96 |
| t1rP8 | 4 012 281 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; 0e+00 | 758 409 (=) | 4 012 281 of 4 012 281; 758 409 of 758 409 | 3.15; 283 | 10.7 / 11.5 GB | 341 | 6.95 |
| t1rH0 | 4 011 867 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; -3e-16 | 623 311 (=) | 4 011 867 of 4 011 867; 623 311 of 623 311 | 0.36; 143 | 10.3 / 14.5 GB | 321 | 6.68 |
| t1rH1 | 4 011 123 (4 012 281) | 805; 805; 0 | 161.5254299999459 | yes, yes; -2e-05 | 663 695 (=) | 4 011 031 of 4 011 031; 663 633 of 663 633 | 0.44; 63 | 10.5 / 14.7 GB | 326 | 6.79 |
| t1E1 | 4 002 382 (4 002 382) | 820; 820; 0 | 9.477358788052863 | yes, yes; -3e-16 | 4 139 318 (=) | 4 002 382 of 4 002 382; 4 139 318 of 4 139 318 | 0.52; 273 | 15.2 / 18.9 GB | 1501 | 12.08 |
| t1E3 | 4 028 965 (4 028 965) | 830; 830; 0 | 11.865463267616333 | yes, yes; 0e+00 | 4 118 922 (=) | 4 028 965 of 4 028 965; 4 118 922 of 4 118 922 | 0.40; 105 | 14.9 / 18.9 GB | 1083 | 12.05 |

- **Events and tars:**
  - Every merge has all its groups and tars (805, 820, 830), none superseded, and σ equal to the recipe's (`SR`,
    `S1`, `S3`).
  - The events equal step 2's counts. For the Herwig samples these are the slices less the losses: t1rH0 414 counted;
    t1rH1 1 154 counted plus the 4 uncounted.
  - The tt rows are unique and ascending.
- **Join:** `records.loadHP` pairs every tt row with its hard process, by id (since `bcfbf80`), and its rows equal the
  jets that have a tt row, in all 13 samples.
- **Events without a tt row:** in t1rH1, 92 events (2.3 × 10⁻⁵, as the 6 of 254 149 in the step-2 check) have an empty
  truth record, and `ttRecords` drops them.
  - Their 62 jets have no tt row.
  - Σw falls short of σL by the same 2.3 × 10⁻⁵.
  - This is t1H1's case (47 events), and the proposal there holds: document; do not change the files.
- **Cost:**
  - 8.7 CPU-h for the 13 merges, with wall times of 63–283 min.
  - t1rP8 took 283 min and 3.15 CPU-h on cmswn2245. Its process waited on the node's disk (state D; the LHE kind
    alone took 1 h 49 min). t1E1 took 273 min on cmswn2270.
  - Memory 321–1 501 MB of 2 000.
- **Disk:**
  - The resolved merges peak at 10.3–11.4 GB, about 1.48 × the tars, which is 92–93% of their 1.5 × + 1 GB requests.
    E1 and E3 peak at 15.2 and 14.9 GB (1.25 ×).
  - `condor_history`'s `DiskUsage` rounds these up in 2.5-GB steps (10.6 → 12.5 GB). That rounding, not an
    overrun, is the "1.74 ×" of commit `2556154`.
  - The 2 × default now in `submit_shower.py` (t1rH0 and t1rH1 ran with it: 10.3 of 14.5 and 10.5 of 14.7 GB) is
    conservative. Its comment now says 1.48 ×.
- **EOS:**
  - 101.0 GB of merged records: resolved 76.8 GB (projected about 78), E1 and E3 24.1 GB (projected about 25).
  - The step-2 tars stay on EOS; their deletion is the user's decision.
- **Tier 1 is complete and merged:** the 14 boosted samples and the 13 resolved, E1 and E3 ones.

## Batch use and files

118.3 CPU-hours (condor logs, `S/cpu_total.py`), plus 0.2 for the P8 reseed of the tier-1 pilots and 1.3 for the step-2 check, 2.1 for its reseed tests and 0.1 for the checks of the late chunks. Before the review 66.0 of the 90 budgeted: s56P0 27.3 (including
the attempts held at 1000 MB), s56P1 9.4, s56H0 6.4, s56H0r 6.1, fmtP1 6.0, s53 9.1, the rest 1.9. For the review
52.3: the Herwig reseed of item 6 (h40H0 16.4, h40H0r 27.8, authorised at about 40; h40H0r took 1.7 times longer,
four of its jobs ran 3.5–4.5 h on slow nodes cmswn2245 and cmswn2254), s56P1new 4.8, the rest 3.3 (production-chunk
pilots, MEC and dipole tests, costs, merges). The review's outputs on EOS: 2.8 GB more under the pilot directory, and
the merged records `s56H0eos`, `h40H0`, `h40H0r` in `/store/group/lpcpfnano/srothman/boostedV/vpolrecords/`; nothing
large on NFS (local reads in `/tmp`). Outputs on EOS under
`/store/group/lpcpfnano/srothman/boostedV/20261211_vpolshower-pilot/<pilot>/` (19.7 GB); merged records in
`scratch_claude/prod_shower/records/` (s56P0, s56P0c6, s56P1, s56H0, s56H0r, fmtP0*, fmtP1, fmtP1_raw); analysis
outputs in `scratch_claude/prod_shower/test/s56/`.
