# Substance review: shower writer, packed format, readers and tier-1 cards (before the 4M tier-1 production)

Verdict: **not ready to submit as written.** The packing is MiniAOD's to the bit, the truth guard works for both Herwig
showers (also on vibegraph-format events), and the restart, pairing and event-weight paths I exercised are correct.
Four things must be settled before the jobs run, because they are written once and cannot be repaired afterwards:
items 2 (the nominal's Pythia settings differ from plan 4.1), 3 (Herwig's parton-system labels are wrong), 4 (Herwig
files get σ = 1 pb silently) and 8 (the H0 and guard pilot on a production chunk). Item 1 (the merge fills the NFS
quota) must be fixed before the merge step. Items 5 and 6 can be fixed while the jobs run. Scope: the files listed in
the brief. Reviewer scratch, with the runs quoted below: `/uscms_data/d3/srothman/vpolgen/scratch_claude/review_shower/`;
scripts in `/uscms/home/srothman/.claude/jobs/dcf05aa0/tmp/`.

## 1. The recipe's merge writes about 130 GB of records to an NFS area that is already over its soft quota
Severity: blocking (for the merge step of the recipe; submitting the shower jobs does not depend on it)
Status: open

`submit_shower.py:346-376` (`merge`), default `--records-dir` at `:438`, and the recipe in `pilot_shower.md:365-366`.
The merge copies every records tar from EOS into `<logs>/merge/<name>_<kind>` on NFS, unpacks it there, and writes the
merged npz to `--records-dir`, which defaults to `scratch_claude/prod_shower/records` on NFS. The report gives 11-12 GB
of records per sample, about 130 GB for tier 1, and the peak for one sample is two to three times its size (tars until
unpacked, unpacked groups, merged output). `quota -s` today: `/uscms/data3` at **209 G of 200 G soft / 220 G hard, grace 6 days**.
The first sample's merge reaches the hard limit, after which every NFS write fails, including the condor logs and other
sessions. That breaks the project memory rule "large data on EOS, not NFS; never fill a quota". The merge also runs
`mergeDir` on the login node and holds every part of a kind in memory (`submit_templates.py:176-178`), which breaks the
rule "long processes run on condor". The production needs the condor merge into EOS that `submit_templates.py merge
--eos` already has, or the same applied to `submit_shower.py --merge`, with `--records-dir` pointing at EOS.

## 2. The nominal Pythia settings omit two settings that plan 4.1 puts in the nominal
Severity: major
Status: open

`vpolgen.cc:38-49` (`BASE`), `cards/nominal.cmnd`. Plan 4.1 defines the nominal as "Pythia 8.317, CP5,
recoil-to-top, the CMS common settings (`tau0Max` 10 mm, CMS's QED setting and `mMaxGamma`)", and it lists the
nominal's settings among the things "fixed for good by the production". `BASE` reproduces CP5 (checked line by line
against `MCTunesRun3ECM13p6TeV/PythiaCP5Settings_cfi.py` of CMSSW_15_0_22) and seven of the eight lines of
`Pythia8CommonSettings_cfi.py`. Neither card nor `BASE` sets:
- `ParticleDecays:allowPhotonRadiation = on` (CMS common settings, line 12), whose 8.317 equivalent is
  `HadronLevel:QED = on` according to `pythia_vincia.md` (H4, and section 6 item 4). The 8.317 default is off
  (`MasterSwitches.xml:183`);
- `TimeShower:mMaxGamma`: 8.317 default 10 GeV. CMS uses 4.0 per `pythia_vincia.md` A16 and 1.0 per
  `powheg_pilot.md:227`. The repository disagrees with itself on the value.

`grep` finds neither setting anywhere in the code or cards, and I found no recorded decision to drop them. Both act
on soft charged particles (e⁺e⁻ pairs from γ* splitting; photons in hadron and τ decays), which is what the charge-flow
observables count. Before submission, either set them (and choose the mMaxGamma value) or record in the plan why the
nominal leaves them out. Once P0 to P8 are written this cannot be changed without rerunning everything.

## 3. Herwig's parton-system labels (`Part_system`) are wrong: ISR is never set, and the dipole shower loses the top-decay b and the leptonic W
Severity: major
Status: open

`vpolhepmc.cc:197-234` (`Labeller::system`), `:59-62` (`parent` = first incoming particle). Mean number of
final-state particles per event carrying each bit (`tmp/sys_bits.py`; P0 300 events of tmpl0, H0 1000 and H1 500 guard
pilot events):

| | hadW | lepW | bTop | top | ISR | MPI | remnant | other |
|---|---|---|---|---|---|---|---|---|
| P0 | 35.7 | 2.7 | 112.3 | 13.2 | 396.4 | 391.8 | 181.5 | 0.2 |
| H0 | 33.7 | 2.8 | 41.4 | 9.6 | **0.0** | 278.0 | 59.4 | 0.0 |
| H1 | 46.6 | **0.2** | **0.0** | 12.9 | **0.0** | 281.3 | 62.0 | **39.5** |

ISR is set only when the walk reaches one of the particles entering the top's production vertex. An ISR emission's
first-parent chain instead climbs the spacelike chain to the proton, which line 226 labels MPI. In the dipole shower,
vertices have several incoming partons, so the first parent is often not the emitter (the comment at `:64` says so),
and the b of the top and the leptonic-W products fall through to 'other'. Plan 4.3 stores these labels as the parton
system behind each particle, and no validation in 4.5 checks them, so the error is silent. Before H0 and H1 are
submitted, either fix the walk (for ISR: test whether the chain reaches a hard incoming parton before the beam; for the
dipole: follow the same-flavour or colour-connected incoming particle, not `front()`), with a check against the P0
rates as above, or stop writing the labels for Herwig and record that in `Meta`.

## 4. Herwig shower files get σ = 1 pb silently on the recipe's path (no `--stamp`, no `--sigma` at submission)
Severity: major
Status: open

`submit_shower.py:97`: `--sigma ${SIGMA:-$(python3 -c "...json.load(open('stamped_lhe.json'))...")}`. Without
`--stamp`, `stamped_lhe.json` does not exist (the job only links the LHE file, and the chunk json is not transferred).
The command substitution then fails, after `set +e`, to an empty word, and `vpolhepmc` receives `--sigma --settings
run.in`. `Args` (`vpolshower.h:701`) treats a key followed by another `--key` as a flag with value "1", and
`a.has("sigma")` (`:716`) accepts it. Shown with the job's own expansion (`tmp/sigma_fallback.sh`): `[--sigma]
[--settings] [run.in]`. So every H0 and H1 file records `sigmaGen_mb = 1e-9`, and the group metas from
`slim_records.groupMeta` record `sigma_pb = 1`. The merge's `--sigma` overrides the records' value, but the shower
files' `Meta` keeps the wrong σ for good, and a merge without `--sigma` normalises Herwig to 1 pb with no error. The
pilots used `--stamp`, so this path never ran. Fix: make the job fail when no σ source exists (or require `--sigma` at
submission for Herwig), and make `Args` refuse a value-taking key followed by `--`.

## 5. No test catches an unweighted `shiftWithError`; the event-weight test covers only the loader
Severity: major
Status: open

`records.py:502,514`; `tests/test_records.py` `EventWeights`; `tests/test_shiftError.py` (all rows `w = 1`). I planted,
in a scratch copy, a `shiftWithError` that ignores the event weights entirely: `wn, wv = ones` for the central fit and
`c[ev]` instead of `wv * c[ev]` in the bootstrap. `tests.test_records` and `tests.test_shiftError` both pass (12 tests,
OK). The report says the EventWeights test "fails when the event weights are ignored". That holds for
`records.weights` and `polar.meanAndCov`, not for the estimator that produces every quoted shift and σ. The production
LHE is weighted, but the error-scale pilot ran on unit weights (s56: N_eff/N = 1.0000), so no pilot exercised the
weighted path either. The current code is correct (read): this is a missing test. Needed: a known-answer case in
`test_shiftError` with non-unit weights. For example, a collapsed group of weight M must give the same shift as M
identical rows that share one id, and the same σ as the bootstrap of the expanded set in which the copies share one
count. Related, smaller: `nullByChunk.pairedPull` (the naive P2 metric) is unweighted. On weighted samples it should
take the weights or say that it does not.

## 6. Herwig error scale: the per-chunk test has no power, and tier 1 has no Herwig reseed to settle it
Severity: major
Status: open

`pilot_shower.md:336-343`; `test/s56/null_H0_H0r.txt`, `null_H0_H0r_planted.txt`, `bench_H0_H0r.txt`. The direct test
of the brief (shiftWithError pulls per chunk) gives ρ₀₀ pulls −1.69, +1.25, −0.81, −0.20, +1.93, −1.89: rms 1.44 on 6
chunks (χ² 12.4 for 6, p ≈ 0.05). The planted defect (unpaired bootstrap) gives 1.09 on ρ₀₀, so this test does not
separate a correct σ from a wrong one, and by the report's own rule it is not a validation. What does argue against
1.9: the naive P2 metric (rms 0.61, the metric of `answers_herwig.md`) and the full-sample control pulls (rms 0.895,
7.7 effective; P(rms ≤ observed) = 0.04 if σ were 1.5 times the quoted). Together they disfavour 1.9 and leave a factor
up to about 1.3 allowed (P = 0.11). The text "Neither tool underestimates the Herwig errors either" is therefore
stronger than the evidence. Tier 1 contains no Herwig reseed, so the production never measures this, although H0 and
H1 are the largest systematic rows. Cheap remedy: an H0 reseed on about 40 production chunks (400k events × 0.36 s ≈
40 CPU-hours, under 2% of step 1) in step 1. Until then, quote Herwig σ with the open factor.

## 7. Herwig files copy all LHE weights into `PSWeight`, against plan 4.3, and the size estimate leaves them out
Severity: minor
Status: open

`vpolhepmc.cc:285-288, 311-313`. ThePEG passes the LHE `<wgt>` weights to HepMC as named weights, and the converter
stores every HepMC weight after the first as a "shower weight". On the collapsed E2 chunk (`test/seed/E2cH0`), H0 has
148 `PSWeight` columns named like `MUF=0.5`, `PDF=325300 MemberID=99`, `set cQj11 0`. Their sorted values equal the
event's LHE weights over XWGTUP (checked on 3 events), so the values are right, but the columns are in Herwig's order
under transformed names. They cost 457 B per event there, and with the production's 297 weights about 0.9 kB, roughly
+20% on H0 and H1, which the 5.2 sizes (measured on tmpl0 without weights) do not include. Plan 4.3 says the LHE weights
are not copied, and the records `tt` table carries them as `PSWeight` too. Keep only the weights Herwig adds itself (none
in H0 and H1 now), or drop the weights with an LHE id.

## 8. The H0 soft-event check fails on vibegraph-format events, and the recipe's pilot covers neither H0 nor the guard
Severity: minor (major if left untested before the H0 submission)
Status: open

I ran H0 locally with `--guard` on the 200 collapsed, W-first vibegraph events of `E2c_0.lhe.gz`
(`review_shower/guardE2c`). The guard passes (14 roles, 0 over 1e-4, `nIdMismatch` 0), the lepton check gives 0%,
every LHE event is showered once, and the lost-events count is 0. The soft-event criterion of 4.5 (q99 of |Δcos θ*|
below 1e-4) **fails**: 3 of 124 soft sides lie above it (Δcos θ* 0.26, 0.54, 0.62; q99 of side 0 0.39). On the tmpl0
events of the guard pilot, 2 of 650 do (0.12, 0.15). All five outliers are hadronic-W sides (3 of 55 against 2 of 330),
and all soft Herwig sides sit at m_bX = 5.000 (b on its shower mass). My inference, not tested: Herwig's hard
matrix-element correction in W → qq̄ regenerates the decay. The pilot ran the check only on tmpl0, so the plan's
criterion and Herwig's truth (ii) have not been confronted on production-format events. The recipe's pilot job
(`pilot_shower.md:377`) covers P0 and H1, without `--guard`. Needed: an H0 and an H1 pilot on a production chunk with
`--guard --nevents 1000`. A full chunk's HepMC file (223 kB per event, so 3.7 GB for 16.6k) exceeds `request_disk`
3 GB. Then the outliers explained, or the criterion restated for hadronic sides, before H0 is submitted.

## 9. The FSR `q2qg`/`x2xg` cNS groups are 1 because of the matrix-element corrections, not `cNSpTmin`; no card change helps
Severity: minor
Status: open

`pilot_shower.md:257-261` leaves the cause open, with "[I: ... cNSpTmin; test: a run with cNSpTmin 0]". I ran
that test on 300 tmpl0 events (`tmp/cns_runs.sh`, `cns_ana.py`):

| run | fsr_q2qg_cns ≠ 1 | fsr_x2xg_cns ≠ 1 | fsr_g2gg_cns ≠ 1 |
|---|---|---|---|
| P0 as is | 0% | 0% | 81% |
| P0 + `cNSpTmin = 0` | 0% | 0% | 98% |
| P0 + `TimeShower:MEcorrections = off` | 100% | 100% | 84% |

So Pythia applies no non-singular-term variation to dipoles with matrix-element corrections. With `MEafterFirst` on,
that covers every emission of the W- and t-decay dipoles, and in these events every q → qg and X → Xg FSR emission.
`TimelikeShowers.xml:812-817` documents the MEC in t → bW. This is not a card error. CMS's card should behave the same
[I: same MEC logic in 8.309, not run]. No weight setting recovers an FSR cNS variation of the W jets: it needs an
explicit run, since the nominal must keep its MECs. The report and plan should state this cause and that consequence. The other two claims of the brief hold:
`fsrconhi` (N_eff/N 0.0526 in `test/s56/neff_P0.txt`) is CMS's ×0.25 group and is unusable as reported, and the
Herwig shower-scale weights are unusable as configured (N_eff/N ≤ 0.008 in 9 of 10 groups, non-finite ratios, explicit
shifts not reproduced). Producing H0 without them loses nothing.

## 10. The dipole check top − (b + W) has lost its criterion
Severity: minor
Status: open

`pilot_shower.md:123`; plan 4.5 ("stays within the distribution measured on the existing records (median 0.55 GeV,
90% below 7.6 GeV), fixed before the production"). The new values are median 0.027 GeV (leptonic) and 0.071
(hadronic), with q90 5.7 and **11.3**. The hadronic q90 lies outside the plan's reference, and the medians are an
order of magnitude below it. The report sets the reference aside ("not recomputed"), so this check of 4.5 now has no
pass criterion. The guard covers the reading, but the plan says this check is fixed before the production: restate it
from the new reading (and say why the old reference differs) or drop it from 4.5.

## 11. The files do not carry their own units and codes
Severity: minor
Status: open

`vpolshower.h:522-575`. `Meta` records the packing rule, `vertexMinMm`, `momFlagGeV` and the truth definitions. It does
not record the momentum unit (GeV), the vertex unit beyond the branch name, the `Truth_role` codes, the `Part_flags`
bits, the `Part_system` bits, the `Junction_kind` meaning, or MiniAOD's unpack φ shift. These exist only in
`vpolshower.h` and `pilot_shower.md`. The files are meant to outlive both, and a one-string `Meta` branch with these
tables costs nothing now and cannot be added later.

## 12. Smaller points
Severity: nit
Status: open

- Seeds: `pilot_shower.md:372` and `submit_shower.py:28` say "distinct per card and chunk". With 240 chunks, `100 C`
  spans 24 000, while P7 and P0 bases differ by 19 000 (568 000, 587 000), so P7 chunk c + 190 has P0 chunk c's seed.
  This is harmless (different events, never paired) but the sentence is false.
- `--program "Herwig 7.3.0 ($card)"` (`submit_shower.py:98`); the view's Herwig is 7.3.0p1.
- `isBHadron` (`vpolntuple.h:142`) counts bottomonium. H1's `BHad` list holds a χ_b0 (10551) and `FROM_B` marks onium
  decay products, while plan 4.3 says "weakly decaying B hadrons".
- `lostCheck` compares with `lheLastPos`, and for Herwig `resume` accepts up to 10 unshowered events at the end of a
  file as done (`submit_shower.py` `resume`), so those losses are invisible to the accounting (the pairing rule still
  drops them).
- `vpolhepmc` `Meta.weightSum` is Σ of Herwig's HepMC weights, and `vpolgen`'s is Pythia's `weightSum()`: same name,
  different meaning in the permanent files (`vpolrecluster` recomputes it correctly).

## Checked and found correct (no item)
- Packing against CMSSW_15_0_22 source, line by line: `float32to16round` and `filltables`
  (`libminifloat.h:24-36`, `libminifloat.cc:20-82`), `pack`/`unpack` (`PackedCandidate.cc:17-22, 60-70`), in the writer
  and in `showerio`. The |η| > 6 list, vertices (mm, HepMC converted with `set_units`) and neutrinos are kept.
- `PSWeight` of P0 is a ratio independent of the LHE weight: on E2c, `Baseline` = 1 and the medians do not scale with
  `lheWeight` (16-128).
- Tier-1 cards against CMS: P4/P5 equal `PythiaCP5CR1/CR2Settings_cfi.py`, and P7/P8 equal the CP5 Up/Down files.
  P2/P3 match `TimelikeShowers.xml` (weightRF has no effect for option 1). H0 keeps the default tune's shower and MPI
  PDFs (CT14lo; `p+:PDF` is the hard-process PDF).
- P3-P6 run 300 events each with no failures. Their truth sums (≤ 9e-8), soft events (q99 ≤ 6e-5) and lepton check
  (0%) pass, P6 (early resonance decays) included (`review_shower/cards`).
- The time-limit restart path, which the pilots never exercised: a forced timeout (limit 0.025 s) gave 2 segments,
  stuck event 181 dropped, 399 ids correct, none repeated, lost-events count 0, and records made from the hadd'ed file
  (`review_shower/restart`).
- Weighted normalisation: `records.weights`, the merge's `--sigma`, and `mergeAligned` loading the weight-less aligned
  kinds unweighted are correct. The aligned kinds never supply `w`, the jets and tt kinds carry `weight`, and a missing
  weight column raises.
- Quoted numbers recomputed: σ(ρ₀₀) 0.0112/√10 = 0.0035; Herwig 0.028·√(11512/791000) = 0.0034; costs 113 + 8×(37-60)
  + 396 + 1474 + 98 ≈ 2400 CPU-h; storage 4M × 8192 B = 33 GB (P0).

## Not checked
The LHE-chain code (out of scope); H1's card against the Herwig authors' recommendations; the CPU of P4/P5 on workers
(locally P4 took about twice P2's time on 300 events); the 4.5 weight checks of the LHE side; the per-event-seed checks
beyond reading the code; whether `VariationFrag:z/pT = on` (documented as storage for post-hoc reweighting) accounts for
part of P0's 102 ms.
