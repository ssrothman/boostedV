# Substance review: shower writer, packed format, readers and tier-1 cards (before the 4M tier-1 production)

Review closed (2026-12-12): all 16 items are resolved; items 15 and 16 were fixed by the lead and checked.

Verdict, round 3 (2026-12-12): **tier 1 can be submitted with the recipe, H1 included.** Items 13 and 14 are
resolved: I reproduced the prodH1c evidence, and the new soft window still fails wrong matchings. The records' truth
is now the LHE angles for every program (decision c), which satisfies plan 4.3.

Two new minor items, both in text that can be fixed before or during the submission:
- **15.** The H0r Re D retest is pre-specified, so its threshold should be 2σ (or 3σ combined with the pilot), not 3σ.
- **16.** Recipe step 3 points at `vgQQSSO`/`vgQQSSS` files that do not exist.

Round-3 scratch: `/tmp/rv3/`.

Verdict, round 2 (2026-12-12): **tier 1 can be submitted with the recipe for P0-P8 and H0; H1 waits for item 13.**
Items 1-12 are resolved: each fix was read in the code at HEAD, and the main ones were re-run (tests, a planted
defect in `shiftWithError`, the soft criterion of 4.5 against two wrong Herwig matchings, the CMS provenance). Two new
items:
- **13 (major).** H1's b off-shell listing sends the top-decay b into the hadronisation at 3.47 GeV instead of the
  tune's constituent mass of 4.085 GeV. The pilot report says the opposite, and H1 is the costliest sample.
- **14 (minor).** The soft-event window is a fixed m_bX, but the production b mass is 4.18 GeV and not 4.7. This is
  the cause of decision (b), and the window should be restated relative to the b mass.

Decision (c) is reversible after the production. My views on (a)-(e) are at the end. Round-2 scratch: `/tmp/rv2/` on
the login node (scripts `softmut.py`, `hepmcTruth_mut.py`, `mbx.py`, `bmass.py`, `bhad.py`, `bchain.py`, `nodes.py`;
files fetched from EOS by xrootd).

Verdict, round 1: **not ready to submit as written.** The packing is MiniAOD's to the bit, the truth guard works for both Herwig
showers (also on vibegraph-format events), and the restart, pairing and event-weight paths I exercised are correct.
Four things must be settled before the jobs run, because they are written once and cannot be repaired afterwards:
items 2 (the nominal's Pythia settings differ from plan 4.1), 3 (Herwig's parton-system labels are wrong), 4 (Herwig
files get σ = 1 pb silently) and 8 (the H0 and guard pilot on a production chunk). Item 1 (the merge fills the NFS
quota) must be fixed before the merge step. Items 5 and 6 can be fixed while the jobs run. Scope: the files listed in
the brief. Reviewer scratch, with the runs quoted below: `/uscms_data/d3/srothman/vpolgen/scratch_claude/review_shower/`;
scripts in `/uscms/home/srothman/.claude/jobs/dcf05aa0/tmp/`.

## 1. The recipe's merge writes about 130 GB of records to an NFS area that is already over its soft quota
Severity: blocking (for the merge step of the recipe; submitting the shower jobs does not depend on it)
Status: resolved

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

> Claude: Fixed. `submit_shower.py --merge records --dest <EOS dir of the tars> --sigma <pb>` now writes one condor
> job (`merge()`, `MERGE_JOB`, `mergeJob()`): on the worker it copies and unpacks the tars one at a time, merges with
> `submit_templates.mergeDir(..., consume=True)`, which now streams one column at a time into the npz (zip) and
> deletes each group file once used, sets `sigma_pb`, and copies the merged files to `--records-eos` (default
> `/store/group/lpcpfnano/srothman/boostedV/vpolrecords`, one of the `EOS_DIRS` that `records.py` reads); it refuses to
> overwrite existing `<sample>_*` there. `--records-dir` is gone; nothing touches NFS but the job's logs. `--sigma` is
> required. Test on one pilot sample: s56H0 merged on condor as `s56H0eos` (cluster 31350504, 29 s, disk 152 MB of
> 1.2 GB requested, exit 0); the eight merged kinds fetched to `/tmp` are identical column by column to the earlier
> login-node merge `records/s56H0` (`tools/same_records.py`: jets 106, variants 113, wide 104, tt 76, lhe 38, ak4 9,
> top3 44, pairs 65 columns, all identical), meta 59 991 events, `sigma_pb` 13.49589, `sigmaSource` `--sigma`.

> Reviewer: resolved. I read `mergeJob` and `merge` (`submit_shower.py:356-427`). The tars are read from EOS one at
> a time, the output goes only to `--records-eos`, existing `<out>_*` files are refused, and `--sigma` is required
> (`:406`). Nothing touches NFS except the logs. I did not run a merge myself; the s56H0eos comparison stands.

## 2. The nominal Pythia settings omit two settings that plan 4.1 puts in the nominal
Severity: major
Status: resolved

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

> Claude: Fixed: `BASE` (`vpolgen.cc`) now ends with `HadronLevel:QED = on` and `TimeShower:mMaxGamma = 4.0`, and
> `vpolgen` stops if Pythia refuses any `BASE` line (`readString` was unchecked).
> - QED: CMSSW_15_0_22 `Pythia8CommonSettings_cfi.py` sets `ParticleDecays:allowPhotonRadiation = on` (Pythia 8.311).
>   Pythia 8.317 has no such setting (`readString` refuses the name) and documents `HadronLevel:QED`
>   (`MasterSwitches.xml:183`, default off) as the QED shower in hadron decays. Shown to take effect
>   (`tools/qed_check.py`, J/ψ → ℓℓ decays): photons among the decay products in 0 of 78 decays with the default,
>   39 of 76 (51%) with `HadronLevel:QED = on`.
> - mMaxGamma: the repository now says 4.0 everywhere. The value CMS used for its tt̄ samples is 4.0: the
>   `processParameters` of the RunIII2024Summer24 `TTtoLNu2Q_TuneCP5` (nominal, ERD-On, CR1, CR2) MiniAOD
>   provenance (`edmProvDump`, `scratch_claude/showercat/web/prov_*.txt`: `'POWHEG:nFinal = 2','TimeShower:mMaxGamma =
>   4.0'`). The 1.0 of `powheg_pilot.md` is the release's generic `Hadronizer_TuneCP5_13TeV_powhegEmissionVeto2p`
>   file, which those samples did not use; that line now says so. **This differs from the 1.0 the lead expected**: I
>   took what the samples ran with; it is one line of `BASE` if the lead prefers 1.0.
> - Effect on the pilot observables: the old and new nominal on the same 400k tmpl0 events (s56P1 against s56P1new,
>   P1 card, same job seeds; `pairBenchmark.py s56P1 --variations s56P1new`, 200 replicas): nominal ρ₀₀ +0.0022 ±
>   0.0127, declustering +0.013 ± 0.013, E2C n=1 +0.012 ± 0.012, n=0.5 +0.021 ± 0.018; 70 pulls over the sets and
>   parameters rms 0.99, largest 2.3: no shift at the reseed scale. Per event, on 2000 production-chunk events (prodP0
>   new against prodP0old, same seed): photons 251.8 against 253.2, electrons 4.27 against 4.23, the same 18 species;
>   CPU 148 against 154 ms per event (P1 on tmpl0: 37 against 33 ms, medians over 40 jobs).
> - 4.5 checks rerun on the new nominal (prodP0, 2000 production events, `--raw`): format (a) 0 differences in every
>   column of 1.1M particles; truth sums ≤ 9e-8; lepton outside 0.35%; momentum flag 0; labels pass; species identical
>   to P0 before; ids 0 mismatches, lost 0. Soft events: q99 7.3e-5 (top side) and **1.3e-4 (antitop side: 6 of 456
>   sides above 1e-4)**, so the criterion fails on one side. The old build on the same events: 3 + 3 above, q99 2.8e-5
>   and 7.0e-5. All 15 outliers of both builds have m_bX between 4.7 and 5.5 GeV (radiation of the b just under the
>   soft cut, whose recoil moves the W), largest 1.6e-3; with the cut at 5.2 GeV the new nominal has 4 of 966 above,
>   q99 1.5e-5 and 2.2e-5. On tmpl0 (p52P0) the old build had 2 of 996. [I: the extra edge events of the new nominal
>   are 9 against 6, not a significant difference; the criterion's 1% tail is at the m_bX edge on production events.]
>   Decision for the lead: keep the criterion and accept the side at 1.3e-4, or fix the soft cut at m_bX < 5.2 GeV now.

> Reviewer: resolved. `BASE` (`vpolgen.cc:52`) now has both settings. I confirmed the value from the provenance dump:
> `scratch_claude/showercat/web/prov_nom.txt:2749`, a RunIII2024Summer24 TTtoLNu2Q sample (hvq gridpack path at
> `:2716`), has `processParameters = {'POWHEG:nFinal = 2','TimeShower:mMaxGamma = 4.0'}`. Its common settings (`:2751`)
> include `ParticleDecays:allowPhotonRadiation = on`. The ERD, CR1 and CR2 dumps carry the same line. The soft-event
> outliers on production events have a cause that is neither "accept" nor "5.2 GeV": the production LHE's b mass.
> That is new item 14.

## 3. Herwig's parton-system labels (`Part_system`) are wrong: ISR is never set, and the dipole shower loses the top-decay b and the leptonic W
Severity: major
Status: resolved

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

> Claude: Fixed; the labels stay, now correct by a check with known answers. Three errors in `vpolhepmc.cc`, found on
> the HepMC records of the guard pilot (`tools/hepmc_explore.py`, `hepmc_chain.py`, `hepmc_bclusters.py` in
> `scratch_claude/prod_shower/`):
> (a) ISR: the ancestors of the partons entering the top pair's production vertex (the spacelike chains, down to
> the beam) are now all the initial-state chain (`Labeller` constructor, set `isr_`), not only the two hard incoming
> partons; (b) dipole vertices: `parent()` takes the incoming particle of the same id, and the new `mother()` gives a
> particle without production vertex (the dipole shower lists the top's W and b, and the W's fermions, as orphan
> incoming particles of the recoil vertices `t W b -> W' b'`, `W f f' -> f f'`) the top, else the W, entering the same
> vertex; (c) found by the check below: a cluster made by fission (81 -> 81 81) took the system of only the first
> parton of its parent cluster; it now takes the OR over the partons of the cluster it came from, as Pythia ORs over a
> string. The walk is stated in `Meta.labelDefinition`.
> Check (`labelCheck.py`, library `showerval.labelChecks`, criteria in its docstring; also printed by
> `validate_shower.py truth`): the final-state lepton closest to the truth charged lepton carries lepW in at least 97%
> of events; the fraction of b-hadron decay products with bTop is within 0.03 of 2/⟨n_B⟩, the share of the two
> top-decay b quarks (the rest is g -> b b-bar); hadW and lepW particles per event within 30% of P0; ISR, MPI, remnant
> and bTop above 20% of P0 (Pythia ORs over long strings, so these populations are not comparable in size); other < 1
> and none unlabelled. Guard pilot files re-converted with the new binary (`tools/reconvert_guard.sh`):
>
> | | lepton lepW | bTop on fromB (expected) | hadW | lepW | bTop | ISR | MPI | remnant | other | pass |
> |---|---|---|---|---|---|---|---|---|---|---|
> | P0 (reference, 2000) | 1.00 | 0.944 (0.931) | 35.5 | 2.7 | 115.3 | 408.2 | 403.0 | 195.4 | 0.2 | |
> | P2 (2000) | 1.00 | 0.951 (0.941) | 35.5 | 2.5 | 113.4 | 408.5 | 402.9 | 201.0 | 0.2 | yes |
> | H0 new (1000) | 1.00 | 0.951 (0.951) | 45.1 | 2.8 | 54.6 | 181.8 | 246.8 | 132.2 | 0.0 | yes |
> | H1 new (500) | 1.00 | 0.867 (0.865) | 45.2 | 2.2 | 53.8 | 187.9 | 252.9 | 136.6 | 0.0 | yes |
> | H0 old walk (planted) | 1.00 | 0.814 (0.951) | 33.7 | 2.8 | 41.5 | **0.0** | 301.6 | 72.1 | 0.0 | no |
> | H1 old walk (planted) | **0.00** | **0.000** (0.864) | 46.8 | **0.2** | **0.0** | **0.0** | 302.1 | 74.8 | **39.6** | no |
>
> H1 has 2.31 b hadrons per event against 2.10 (H0) and 2.15 (P0): the dipole shower makes more g -> b b-bar, which is
> why its bTop share is lower, and the check predicts it. The H0 hadW population (45 against 35.5) sits near the 30%
> band; it rose with fix (c), which ORs over larger cluster families. Also on the production-chunk pilots (item 8).

> Reviewer: resolved. I read the new `parent()`, `mother()` and ISR set (`vpolhepmc.cc:61-99`). The criteria have
> known answers (lepton match, the 2/⟨n_B⟩ share), and the old walk fails them. One fragile point, not an item: H0's
> hadW sits at +27% against a ±30% band, so a production pilot can fail it by fluctuation or by node. If it does,
> widen the band with a stated reason; do not read that as a defect.

## 4. Herwig shower files get σ = 1 pb silently on the recipe's path (no `--stamp`, no `--sigma` at submission)
Severity: major
Status: resolved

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

> Claude: Fixed at all four places. (1) `Args` (`vpolshower.h`) takes the flags and the valued keys of each program
> and throws on a valued key without a value (end of line, empty, or followed by `--`), on a flag given a value and on
> an unknown option (`tools/args_check.sh` on the new build: `--sigma --settings run.in`, a trailing `--sigma`,
> `--sgima 3`, `vpolgen --raw 5`, `vpolrecluster --in` all abort with the message); `vpolhepmc` also requires σ > 0.
> (2) The job takes Herwig's σ from `$SIGMA`, else from `stamped_lhe.json` if it exists, else stops with exit 3 ("no
> cross section for Herwig: submit with --sigma"). (3) `submit_shower.py` refuses a Herwig submission without
> `--sigma` or `--stamp`, and `--merge` requires `--sigma` for every sample; the recipe passes σ at the submission of
> H0 and H1 and at every merge. (4) The recipe's exact path, once: prodH0, H0 on production chunk
> `vgBoosted_0.lhe.gz` by root://, no `--stamp`, `--sigma 11.863`, `--records`, `--dest`, plus `--guard --nevents
> 1000` (item 8): Meta `sigmaGen_mb` × 10⁹ = 11.863 pb, `program` "Herwig 7.3.0p1 (H0)", schema 2.

> Reviewer: resolved. I read all four places in the code:
> - `Args` (`vpolshower.h:718-736`) throws on a missing value and on an unknown key;
> - the job (`submit_shower.py:101-104`) exits 3 when no σ source exists, before `vpolhepmc` runs. It cannot be
>   mistaken for the timeout path, because `resume` is never reached;
> - the submission refuses Herwig without `--sigma` or `--stamp` (`:507`);
> - the merge requires `--sigma` (`:406`).

## 5. No test catches an unweighted `shiftWithError`; the event-weight test covers only the loader
Severity: major
Status: resolved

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

> Claude: Fixed. `tests/test_shiftError.py` `test_weight_is_copies`: integer weights 1-4 on the rows of a nominal and
> a variation; the same samples expanded into M copies of weight 1 that share the row's LHE id (one bootstrap count
> per id, `nIds`) must give the same shift and the same 20 bootstrap replicas to 1e-7; with 5 estimators and the 5 free
> parameters of `EVEN` the fit solves the means exactly, so the covariance (which treats copies differently) does not
> enter. It also asserts that ignoring the weights moves the shift by more than 0.1σ here, so the test can see the
> weights. Mutants in a scratch copy of `analysis/` (`tools/mutant_shift.sh`): yours (`wn, wv = ones` and `c[ev]` in
> the bootstrap), central only, bootstrap only: each fails `test_weight_is_copies` (13 tests of test_shiftError and
> test_records, 1 failure each); the unmutated code passes all 13. `nullByChunk.pairedPull` now takes the event
> weights (weighted mean of the paired differences, error sqrt(Σw²(d - m)²)/Σw), and the call passes `d['w']`.

> Reviewer: resolved. Reproduced:
> - unmutated code: `tests.test_records`, `test_showerio`, `test_shiftError` and `test_hepmcTruth` pass (21 tests);
> - my original mutant, unit weights at `records.py:502` in a `/tmp` copy, makes `test_shiftError` fail (1 failure
>   of 4).

## 6. Herwig error scale: the per-chunk test has no power, and tier 1 has no Herwig reseed to settle it
Severity: major
Status: resolved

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

> Claude: Agreed on the reading of the 6-chunk test, and settled with 34 more chunks. The report's sentence is
> replaced (`pilot_shower.md`, Verdict and 5.6): on 6 chunks the test had no power, 1.9 was disfavoured and up to
> about 1.3 allowed.
> - Run (authorised by the lead): H0 and its reseed (`--seed-offset 50`) on tmpl0 chunks 6-39, 5000 events each
>   (h40H0, h40H0r; 170k events, 31 803 W jets), merged on condor into the group records area; `tools/null_h40.sh`,
>   `combine_null.py`; outputs `test/s56/null_h40*.txt|json`. Pairing check passed (0 stored-vs-matched).
> - Per-chunk shiftWithError pulls, 200 replicas, over 34 chunks: rms 0.89 (ρ₀₀), 0.98, 0.94, 1.01, 1.03 (expected
>   1 ± 0.12); naive P2 1.10. With the 6 s56 chunks, 40 chunks: ρ₀₀ rms 0.99 and naive P2 1.04 (null 68% band
>   0.88-1.10). Full-sample reseed shift of ρ₀₀ −0.0038 ± 0.0188, σ at 4M 0.0038 (s56: 0.0037).
> - The test now discriminates: the planted defect (the reseed bootstrapped as if unpaired) gives pull rms 0.67-0.79
>   for the five parameters, below the null band.
> - Quoted errors k times too small: P(rms ≤ observed) for ρ₀₀ on 40 chunks is 0.016 at k = 1.3, 8e-4 at 1.5 and 1e-6
>   at 1.9 (the other parameters: 0.01-0.05 at 1.3). **The Herwig error is not underestimated by more than a factor
>   1.22 (95%); no factor is applied.** The factor 1.9 of `answers_herwig.md` does not recur on 40 chunks.
> - **Not explained: a coherent Re D reseed shift.** The full-sample controls (`pairBenchmark`, 70 pulls over sets
>   and parameters) have rms 1.22 (null 68% 0.73-1.21, 95% 0.57-1.51), driven by Re D of the one-point sets:
>   −0.049 ± 0.016 (−3.07σ; −3.0 to −3.4σ over the correlated one-point and declustering sets; largest |pull| 3.38,
>   probability 0.02 under the null for 7.8 effective pulls). Over the 34 chunks the Re D pulls have rms 1.01 but mean
>   −0.45 ± 0.17: a shift common to the chunks, not an error underestimate (the per-chunk σ are right). The s56 pair
>   has −0.017 ± 0.029; together −0.042 ± 0.014. The two samples have identical inputs (the same `code.tgz` md5, the
>   same binaries, card and LHE chunks; only the job seeds differ by 50), so no difference of configuration explains
>   it; ρ₀₀, Re ρ₊₋, Im ρ₊₋ and Im D shift by −0.2, +0.5, +0.9 and −0.75σ. [I: a 2.3σ fluctuation after the trial
>   factor; test: a second reseed of the same 34 chunks, `--seed-offset 70`, about 20-28 CPU-h, which shows whether
>   h40H0 or h40H0r is the odd one. Not submitted: beyond the authorised hours, and the grid proxy (under 4 h, not
>   renewable by me) would not cover jobs on slow nodes.]
> - Cost 44.2 CPU-hours (h40H0 16.4, h40H0r 27.8: four jobs ran 3.5-4.5 h on slow nodes). An H0 reseed inside tier 1,
>   to measure the same on production events (100 chunks: about 40-55 CPU-h), is listed in the recipe as the lead's
>   decision.

> Reviewer: resolved for the error scale, which was this item. The 40-chunk test has power: the planted unpaired
> bootstrap falls below the band. k < 1.22 follows from rms 0.99, and I recomputed the combined value as
> √((34·0.89² + 6·1.44²)/40) = 0.99. On the Re D shift, the five questions:
> - **Trial factor.** The p = 0.02 comes from `pairBenchmark.pullControl`, a simulation of the largest |pull| among
>   the 70 correlated pulls of this one comparison. It is therefore the trial factor within the comparison. As a
>   check, treating the 7.8 effective pulls as independent gives 0.017 for |z| = 3.07 and 0.006 for 3.38. The pilot
>   looked at about five such control sets (s56P0/P1, s56H0/H0r, fmtP1, s56P1/P1new, h40). Over all of them, the
>   chance of a 3.07 somewhere is about 0.08, so "2.3σ after the trial factor" is, if anything, on the strong side.
> - **Per-chunk against full sample.** The two statements are consistent, but they are one observation, not two. The
>   mean per-chunk pull, −0.45 × √34, gives −2.6σ, against −3.07σ for the full-sample fit, which weights the chunks
>   differently. "A shift common to the chunks" is what a fluctuation of the full sample looks like when it is cut
>   into chunks; it is not separate evidence of a cause.
> - **Cause.** The two samples have identical inputs and differ only in their seeds, so they are exchangeable and the
>   expected shift is exactly zero. The only non-exchangeable difference I could find is the worker nodes. I mapped
>   h40H0r's condor clusters to chunks, checked against the `.done` times. The four slow jobs (chunks 6, 7, 17 and 19,
>   2.8-4.4 h) have a mean Re D pull of −0.44, and the other 30 chunks −0.45, so the nodes do not explain it.
> - **Verdict.** It is a fluctuation unless shown otherwise. Nothing is built on it: the per-chunk Re D σ is right
>   (rms 1.01).
> - **What settles it.** Decision (d), an H0 reseed on 100 production chunks, about 80k W jets. Its σ(Re D) is about
>   0.016·√(31.8k/80k) ≈ 0.010, so a real −0.049 would show at about 5σ, and the same run measures the error scale on
>   production events. It is better value than a third reseed of tmpl0.

## 7. Herwig files copy all LHE weights into `PSWeight`, against plan 4.3, and the size estimate leaves them out
Severity: minor
Status: resolved

`vpolhepmc.cc:285-288, 311-313`. ThePEG passes the LHE `<wgt>` weights to HepMC as named weights, and the converter
stores every HepMC weight after the first as a "shower weight". On the collapsed E2 chunk (`test/seed/E2cH0`), H0 has
148 `PSWeight` columns named like `MUF=0.5`, `PDF=325300 MemberID=99`, `set cQj11 0`. Their sorted values equal the
event's LHE weights over XWGTUP (checked on 3 events), so the values are right, but the columns are in Herwig's order
under transformed names. They cost 457 B per event there, and with the production's 297 weights about 0.9 kB, roughly
+20% on H0 and H1, which the 5.2 sizes (measured on tmpl0 without weights) do not include. Plan 4.3 says the LHE weights
are not copied, and the records `tt` table carries them as `PSWeight` too. Keep only the weights Herwig adds itself (none
in H0 and H1 now), or drop the weights with an LHE id.

> Claude: Fixed: `vpolhepmc` keeps only the HepMC weights whose names the card declares with
> `ShowerHandler:AddVariation <name>` (parsed from the settings text, `variationNames()`), and stops (exit 5) if a
> declared variation is missing among the HepMC weights; every other weight (ThePEG's copies of the LHE weights) is
> dropped. On the production chunk (prodH0, 1000 events, 297 LHE weights per event in the input): `psWeightNames`
> empty, `nPSWeight` 0 in every event; file 4.6 kB per event. The 5.2 sizes were measured without weights, so they
> stand; the report's size table says so, and the Herwig PSWeight row of the format note states the rule.

> Reviewer: resolved (read `variationNames`, `vpolhepmc.cc:180`ff.; a missing declared variation stops the job).

## 8. The H0 soft-event check fails on vibegraph-format events, and the recipe's pilot covers neither H0 nor the guard
Severity: minor (major if left untested before the H0 submission)
Status: resolved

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

> Claude: Done; verdict: **Herwig's hard matrix-element correction in W → q q̄, not a truth-matching error.**
> - Pilots on production chunk `vgBoosted_0` by the recipe's path with `--guard --nevents 1000` (`tools/submit_pilots.sh
>   prod`, `prodh1`; one job each, request_disk 3 GB, the 1000-event HepMC 86 MB): H0 (prodH0) and H1 (prodH1b) pass
>   the guard (14 roles, 0 over 1e-4, 1000 paired), ids (0 mismatches), lost events (0 unaccounted, 0 missing),
>   lepton (0.3% and 0% outside), momentum flag 0, labels (item 3). **H1 first aborted on every event**: the
>   production LHE has b quarks at 4.18 GeV and the dipole tune 4.7, and the dipole shower asserts on an off-shell
>   coloured particle (`DipoleEventRecord.cc:498`). Fixed in `cards/H1.in` by listing ±5 in
>   `DipoleShowerHandler:OffShellInShower` (decision recorded: keeps the tune's b mass for the hadronisation). The
>   alternative, `b:NominalMass 4.18` (`cards/H1b418.in`, test only, dipH1b418 on the same 500 events), gives the
>   same dipole residuals (item 10), and the new card on tmpl0 (dipH1t, LHE b at 4.7, where the listing does
>   nothing) reproduces the guard pilot's; so the listing changes nothing that the checks see. H0 soft events: 3 of 309 hadronic sides above 1e-4
>   (0.63, 0.015, 0.016), 0 of 349 leptonic; q99 5e-7 per top side, so the criterion as written passes here.
> - Test: H0 with the hard MECs off (`cards/H0nohardmec.in`, `ShowerHandler:MECorrMode 3`, soft corrections only;
>   `QTildeShowerHandler.h` `hardMEC()`), on the same production events (other seeds): on 1000 + 8037 events
>   (chunks 0, 1, 2) the nominal has 26 of 2937 hadronic soft sides above 1e-4 and 0 of 3028 leptonic; without the
>   hard MEC 0 of 3043 hadronic and 0 of 3103 leptonic (Poisson probability of 0 at the nominal rate: 1e-11).
> - Record: in every outlier inspected (tmpl0 events 91, 483; prodH0 events 36, 404, 620) one W quark's first vertex
>   emits a gluon of 29-40 GeV, and the level-(ii) fermion is the q + g sum at that step (the moved momentum by the
>   rule). 34 of 1000 hadronic W of prodH0 (41 on tmpl0) have a first-vertex gluon above 0.2 of the pair mass
>   (`tools/hepmc_hardfirst.py`); every outlier is among them. The guard agrees with the independent parser on all of
>   them, so the writer reads the record as defined.
> - Which level is the truth: the hard MEC replaces the two-body W decay by a three-body one, so Herwig's level (ii)
>   on hadronic sides includes the hardest emission of the W decay, while Pythia's level (ii) is the W's daughters
>   before their shower. Size, all hadronic sides (8037 events of chunks 1-2): ρ₀₀ (ii) − (i) = −5 Δ⟨cos²θ*⟩ =
>   **−0.0054 ± 0.0020 with the hard MEC, −0.0007 ± 0.0007 without**; leptonic sides +0.0002 and +0.0001. The
>   records store level (ii) (`vpolrecluster`), so a Herwig hadronic-W truth carries this −0.005 that Pythia's does not.
>   The shower files keep both levels (`Hard_` and `Truth_`), so the definition the records use can still be changed
>   after the production by re-running `vpolrecluster` and `slim_records.py` from the files: for the polarisation of
>   the W as produced, the hard-process fermion direction taken into the last W's frame is the analogue of Pythia's
>   level (ii) [I: proposal, not implemented]. **Decision for the lead**: keep level (ii) for Herwig hadronic sides
>   (and quote the −0.005 as part of the Herwig difference), or define the hadronic truth as proposed. Criterion
>   restated for 4.5: soft events, q99 below 1e-4 on leptonic sides for every program and on hadronic sides for
>   Pythia; Herwig hadronic sides above 1e-4 at most 2% (measured 0.9%), each explained by the hard MEC.

> Reviewer: resolved: the item asked for the pilot and an explanation, and both are done. The H1 b-mass fix is
> taken up as new item 13. On the questions:
> - **Attribution.** It is established. `ShowerHandler:MECorrMode 3` turns off only the hard corrections
>   (`QTildeShowerHandler.h:269-278`: `hardMEC()` needs mode 1 or 2, `softMEC()` mode 1 or > 2). The on/off counts are
>   26/2937 against 0/3043 on the same events, and the event-level record pins the hard gluon on the W quark.
>   Strictly, mode 3 turns off the hard MEC of t → bW as well, but the leptonic sides are 0 in both runs and every
>   outlier has the W-quark gluon.
> - **Does the restated criterion still fail a wrong matching?** Yes. I planted two in a `/tmp` copy of
>   `hepmcTruth.py` and ran it on the guard pilot's `events_H0.hepmc`, with level (i) from `nominal_H0.root`
>   (`/tmp/rv2/softmut.py`):
>
>   | Fermions read as | Hadronic soft sides above 1e-4 |
>   |---|---|
>   | unmutated (reproduces the writer) | 1 of 157 and 1 of 173 |
>   | end-vertex particles at step 0, the hard-process momenta | 157 of 157 and 173 of 173 |
>   | last same-id copies | 110 of 157 (70%) and 136 of 173 (79%) |
>
>   The 2% allowance is far from both. The leptonic criterion alone would not catch the second: side 0 had 0 of 165
>   above.
> - **Is level (ii) with the MEC gluon the right truth?** Not as the records' truth. Plan 4.3 requires "identical in
>   definition for every program". Herwig's hadronic (ii) now contains the hardest W-decay emission, and Pythia's does
>   not, although Pythia also corrects that emission. The −0.0054 ± 0.0020 is larger than the 4M σ of a shift (0.004),
>   so it is not negligible in a Herwig − Pythia difference. Since `Hard_` and `Truth_` are both stored, the choice can
>   be made after the production. My view is under (c) at the end.

## 9. The FSR `q2qg`/`x2xg` cNS groups are 1 because of the matrix-element corrections, not `cNSpTmin`; no card change helps
Severity: minor
Status: resolved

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

> Claude: Accepted; recorded in `pilot_shower.md` (Pilot 5.3) with your three runs as the evidence: Pythia applies no
> non-singular-term variation to dipoles with MECs, so the FSR q2qg and x2xg cNS groups are 1 in these events; no card
> change recovers it while the nominal keeps its MECs; an FSR cNS variation of the W jets would need an explicit run,
> which none is planned. The verdict paragraph says the same.

> Reviewer: resolved (`pilot_shower.md` verdict item 2 and 5.3 read).

## 10. The dipole check top − (b + W) has lost its criterion
Severity: minor
Status: resolved

`pilot_shower.md:123`; plan 4.5 ("stays within the distribution measured on the existing records (median 0.55 GeV,
90% below 7.6 GeV), fixed before the production"). The new values are median 0.027 GeV (leptonic) and 0.071
(hadronic), with q90 5.7 and **11.3**. The hadronic q90 lies outside the plan's reference, and the medians are an
order of magnitude below it. The report sets the reference aside ("not recomputed"), so this check of 4.5 now has no
pass criterion. The guard covers the reading, but the plan says this check is fixed before the production: restate it
from the new reading (and say why the old reference differs) or drop it from 4.5.

> Claude: Restated. top − (b + W) on dipole events is the radiation of the decay vertex, so the criterion is on the
> shape of that distribution, fixed from the 500 guard events (`showerval.dipoleCheck`, `validate_shower.py truth
> --dipole`): per W decay, median of the largest component below 0.2 GeV and 20-50% of the sides above 1 GeV.
> Measured: median 0.027 (leptonic) and 0.071 GeV (hadronic), 30.6% and 39.0% above 1 GeV: passes. Planted defects
> (the mutant builds of the first round, `test/guard/`): angular-ordered reading on dipole events, medians 0.027 and
> 0.051 but 8.6% and 13.6% above 1 GeV: fails; hard-process copies, medians 0.44 and 0.76 GeV: fails. The plan's
> reference (median 0.55, q90 7.6 GeV) was taken in `helicity_after_shower.md` on the old dipole records, which stored
> no b at the decay; pooled over both sides the hard-process copies give median 0.62 and q90 9.1 GeV, close to it
> [I: that reference used the hard-process b and W; it cannot be recomputed on those records]. Report table row and
> plan 4.5 updated; also run on the production-chunk H1 (item 8).
>
> **Revised after the production-chunk run: the median criterion is dropped; the fraction criterion stays.** On
> prodH1b (1000 production events, correct reading by the guard) the hadronic median is 0.445 GeV and fails the
> median criterion, while the fractions above 1 GeV pass (0.29, 0.41). Tests (`tools/dipole_frame.py`,
> `dipole_resid.py`): not the boost (top pT medians 235-241 GeV in all samples); not the b mass (dipH1b418, b on
> shell at 4.18: hadronic median 0.524; dipH1t, the new card on tmpl0: 0.060); not a reading error (top = b + W to
> 1e-5 in the LHE, guard 0 over 1e-4). The cause: in the top rest frame the residual is anti-parallel to the b
> (median cos(r, b) = −1.00, q90 −0.94 to −0.99) and spacelike (m² −0.4 to −1.1 GeV²) in 42-55% of the sides of every
> sample, nominal included; a component transverse to the b above 1 GeV occurs in 1-4% only. So top − (b + W) is
> mostly a shift of b against W along their axis (it does not turn the W in the top frame), not the radiation of the
> decay vertex, and the median sits at the 50% transition: 0.002 or 0.152 GeV on the two hadronic sides of the same
> dipH1t file. `showerval.dipoleCheck` now tests only the fraction of sides above 1 GeV (20-50%): correct samples
> 0.29-0.42 (guard pilot, dipH1t, prodH1b, dipH1b418), the angular-ordered reading 0.09 and 0.14 (fails). The
> hard-process copies pass the fraction (0.39, 0.47); that defect is caught by the guard (240 of 500), which the
> plan already requires for the dipole, so 4.5 names it there. The W-turn check catches neither defect (q99 ≤ 4e-7
> rad on all); it stays as a property of the reading.

> Reviewer: resolved.
> - **Discrimination.** The fraction criterion separates the one defect that reaches it: the angular-ordered reading
>   gives 0.09 and 0.14, against 0.29-0.42 on correct samples. The other defect, the hard-process copies, is left to
>   the guard, which 4.5 requires for the dipole. This is a weak, secondary check, and 4.5 now says so.
> - **Recomputation.** With `showerval.truthSums`, the hadronic fraction above 1 GeV is 0.419 (prodH1b), 0.417
>   (dipH1b418), 0.388 (dipH1t) and 0.390 (guard pilot `nominal_H1.root`), matching the table.
> - **The explanation.** The b–W shift along their axis is a description, backed by cos(r, b) ≈ −1 and a spacelike
>   residual. It is not a cause, and the reply does not claim one.

## 11. The files do not carry their own units and codes
Severity: minor
Status: resolved

`vpolshower.h:522-575`. `Meta` records the packing rule, `vertexMinMm`, `momFlagGeV` and the truth definitions. It does
not record the momentum unit (GeV), the vertex unit beyond the branch name, the `Truth_role` codes, the `Part_flags`
bits, the `Part_system` bits, the `Junction_kind` meaning, or MiniAOD's unpack φ shift. These exist only in
`vpolshower.h` and `pilot_shower.md`. The files are meant to outlive both, and a one-string `Meta` branch with these
tables costs nothing now and cannot be added later.

> Claude: Fixed. Schema version 2: `Meta.conventions` (`vpolshower.h` `CONVENTIONS`, one string in every file) holds
> the units (momenta and masses GeV, vertices mm, `sigmaGen_mb` mb), the `Truth_role` and `Truth_top` codes, the
> `Part_flags` and `Part_system` bits, `Part_string`, `Junction_kind` (Pythia's codes 1-6, from
> `EventRecord.xml:369-392`) with the junctions' colour tags, MiniAOD's φ shift with its sign rule, and the meanings of
> `genWeight`, `PSWeight`, `lheWeight`. Per program also `labelDefinition` (the label walk, item 3) and
> `weightSumDefinition` (item 12). Read back from the prodP0 file of item 8.

> Reviewer: resolved (`vpolshower.h:34, 340-350, 585-587`).

## 12. Smaller points
Severity: nit
Status: resolved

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

> Claude: All five fixed, closed.
> - Seeds: the sentence now reads (`submit_shower.py` docstring, `pilot_shower.md` recipe) "distinct within a card,
>   different between two cards on the same chunk; two cards can share a seed on different chunks (different events,
>   never paired)". The 11 card bases are distinct (checked).
> - Version: the job writes `Herwig <version> (<card>)` with the version read from the installation path of the
>   `Herwig` executable: `7.3.0p1` in LCG_109 (`tools/herwig_version.sh`; `Herwig --version` prints 7.3.0).
> - `isBHadron` (`vpolntuple.h`) now excludes bottomonium (mesons with both quark digits 5: 553, 10551, 100553);
>   `test_vpolntuple` asserts 553, 10551, 100553 out and 541, 5332 in (passes; `build.sh <dir> test`). This also
>   changes `BHad` and `FROM_B` of the template ntuples written from now on (onia are rare in tt).
> - `lostCheck(meta, lheEvents)`: with the event count of the job's LHE input (`validate_shower.py ids` passes it)
>   it reports `missing` = input events neither written nor counted, which includes events past the last segment's
>   end; exercised in item 8.
> - `weightSum`: unchanged values, meaning now stated per file in `Meta.weightSumDefinition` (Pythia:
>   `Info::weightSum()`; Herwig: Σ genWeight of the written events) and in the format note: neither normalises.

> Reviewer: resolved. I checked `isBHadron` (`vpolntuple.h:143-148`) by hand: 553, 10551 and 100553 are out; 541
> and 5332 are in.

## 13. H1's off-shell b listing sends the top-decay b into the hadronisation at 3.47 GeV, not at the tune's 4.085
Severity: major
Status: resolved

`cards/H1.in` (`OffShellInShower` entries 4 and 5, the fix of item 8). `pilot_shower.md` (Herwig on the production LHE)
says the listing "keeps the tune's b for the hadronisation" and changes "nothing that the checks see". The first claim
is wrong.

The tune `Dipole_AutoTunes_gss.in` sets `b:NominalMass 4.700501` and `b:ConstituentMass 4.084889`. The last b copy
(`Truth_` role b_last) is the parton that enters the clusters. Its mass in each sample:

| Sample | b_last mass |
|---|---|
| prodH1b (H1 with the listing, 1000 production events) | 3.474 GeV (q10-q90 3.473-3.477) |
| dipH1t (the same card on tmpl0, LHE b at 4.7) | 4.085 |
| guard pilot `nominal_H1.root` | 4.085 |
| dipH1b418 (`b:NominalMass 4.18`, the same production events) | 4.085 |

3.474 GeV is exactly √(4.0849² − 4.7005² + 4.18²): the reshuffle to constituent masses subtracts the nominal−constituent
difference in m² from the b's actual 4.18 GeV instead of setting 4.085.

The HepMC record confirms it. On the first 60 events of `prodH1b_0_0_events.hepmc.gz` (`/tmp/rv2/bchain.py`), the 120
top-descended b quarks enter cluster (81) vertices at 3.47-3.48 GeV, while the b quarks from g → bb̄ elsewhere enter
at 4.08.

H0 is not affected: its b_last is 5.0 GeV on both tmpl0 and production events.

I see no effect on the observables I could measure on these events:

| Quantity | H1 with the listing | b418 |
|---|---|---|
| B-hadron energy over b_decay energy, matched within cos > 0.99 | 0.821 ± 0.005 | 0.822 ± 0.007 |
| charged particles within ΔR 0.8 of the W, 499 common events | 20.66 ± 0.34 | 20.77 ± 0.35 |

So the size at 4M is unknown and probably small. It is a major item for two reasons:
- H1 is the costliest sample (1390 CPU-h) and cannot be redone cheaply. An artefact in the hadronisation input of
  the top-decay b becomes part of every H1 − H0 and H1 − P0 difference.
- The report states the opposite of what the files show.

Options, the lead's choice:
- (1) Take `cards/H1b418.in`, which `pilot_shower.md` already reports as giving the same dipole residuals. It
  produces a regular hadronisation input; the cost is the shower's b mass at 4.18 for all b quarks (g → bb̄ included).
  That is a small departure from the tune, and the same mass the hard b gets in Pythia.
- (2) Keep the listing and state the 3.47-GeV b and its measured non-effect in the report and in `Meta`.

Either way, the pilot statement must be corrected. With (1), the guard, labels and dipole checks must be rerun on one
1000-event production job (about 21 min), and H1 must not be submitted before that.

> Claude: Option (1), the lead's decision; the pilot statement is corrected. `cards/H1.in` is now the production card
> with `b:NominalMass 4.18` and no b listed off shell (its comment says why and that LHE files with another b mass need
> the line changed); the listing is kept as the test card `cards/H1offshellb.in`, whose header names the 3.47-GeV b;
> `cards/H1b418.in` is merged into `H1.in`; `submit_shower.py` updated. `pilot_shower.md` (Herwig on the production
> LHE) now states the 3.474 GeV, your formula, and the fix.
> Run on one 1000-event job of production chunk `vgBoosted_0` with the production card (prodH1c, `--guard --records
> --sigma 11.863`; 1360 ms per event):
> - b quarks entering clusters (81) in the HepMC (`tools/hepmc_bmass.py`): 2036 from a top and 316 others, all at
>   4.085 GeV. The same tool on prodH1b (the listing, first 100 events): the 204 from a top at 3.473-3.477, the 26 others
>   at 4.085, as you found.
> - guard 14 roles, 0 over 1e-4, 1000 paired; ids 0 mismatches; lost events 0 unaccounted, 0 missing; lepton 0%
>   outside; momentum flag 0; W sums ≤ 8e-8; W turn q99 3e-7 rad; dipole fraction above 1 GeV 31% and 42% (passes;
>   medians 0.087 and 0.58 GeV, reported only, item 10); labels pass against prodP0 (lepton lepW 100%, bTop 86.3% of
>   b-hadron products against 2/⟨n_B⟩ = 85.2%, hadW 45.2, lepW 2.2, other 0 per event).
> - The soft-event check (item 14 window) does not apply to the dipole (plan 4.5): 599 of 649 soft sides above 1e-4, the
>   dipole's reshuffling of the decay (plan 4.4).
> H1 can be submitted with the recipe (its chunk-0 pilot first).

> Reviewer: resolved. I reproduced the evidence from the prodH1c outputs, fetched from EOS by xrootd into `/tmp/rv3/h1c`:
> - **Card.** `cards/H1.in` has `b:NominalMass 4.18` and lists only ±6 and ±24 off shell.
> - **HepMC record.** On all 1000 events (`/tmp/rv2/bchain.py`), 2036 top-descended b quarks and 316 others enter the
>   (81) cluster vertices, all at 4.08 GeV, the author's counts.
> - **Shower file.** `Truth_` b_last is 4.085 GeV in every event, and b_decay 4.180.
> - **Checks.** `validate_shower.py truth --dipole --hepmc` gives:
>   - guard: 1000 paired, 0 over 1e-4, 0 missing;
>   - dipole fraction above 1 GeV: 0.308 and 0.421 (passes);
>   - W-turn q99: 3.1e-7 and 2.7e-7 rad;
>   - lepton: 0 of 1000 outside.

## 14. The soft-event window is a fixed m_bX, but the production b mass is 4.18 GeV: the cause of decision (b)
Severity: minor
Status: resolved

`showerval.softEvents` (`mbx=5.5`) and plan 4.5 (soft events, m_bX < 5.5 GeV). The criterion and its reference ("a
correct Pythia record has 0.3% of such events above 1e-4") were calibrated on tmpl0, whose LHE b has 4.700 GeV
(`Hard_` b mass in `locP0_3_0.root` and the H1 guard pilot). The production LHE's b has 4.180 GeV in every event
(`Hard_` b mass of prodP0, prodP0old, prodH0 and prodH1b). Pythia keeps that mass, so m_bX starts at 4.18 GeV in
events without radiation. The window m_bX < 5.5 GeV therefore admits radiation up to m_bX² − m_b² = 12.8 GeV² on
production events, against 8.2 GeV² on tmpl0: 57% more phase space, which is where the outliers sit.

Recomputed on prodP0 and prodP0old (`/tmp/rv2/mbx.py`, the same 2000 events):

| Window | prodP0 sides above 1e-4 | q99 (side 0, side 1) | prodP0old sides above 1e-4 |
|---|---|---|---|
| m_bX < 5.5 GeV | 3 of 524 and 6 of 456 | 7.3e-5, 1.3e-4 | 3 and 3 |
| m_bX² − m_b(i)² < 8.2 GeV² (the tmpl0 window) | 0 of 516 and 3 of 449 (0.3%, the tmpl0 rate) | 1.5e-5, 1.45e-5 | 2 of 964 |

The outliers have m_bX² − m_b² of 4.6-12.7 GeV², and the largest ones are those above 8.2. A 5.2-GeV cut (9.6 GeV²) is
close to the tmpl0 window by accident and would be wrong again for any other b mass.

At 4M, the present criterion sits at its threshold: 9 of 980 sides, 0.92% against the 1% of a q99, so it would pass
or fail on noise.

Fix: define the soft window relative to the hard-process b mass (`Hard_`), m_bX² − m_b(i)² < 8.2 GeV², which equals
m_bX < 5.5 GeV for a 4.7-GeV b. Then restate the 4.5 text.

H0 puts its b at 5.0 GeV after the shower on both samples. With this window, H0's soft sides on production events lie
between m_bX 5.000 and 5.07 GeV. That still contains every side without radiation, but the counts of item 8 change and
should be recounted.

> Claude: Fixed as proposed. `showerval.softEvents(ev, dm2=8.2)`: soft means m_bX² − m_b(i)² < 8.2 GeV² with m_b(i) the
> `Hard_` b mass of the same side (docstring: 8.2 is m_bX < 5.5 GeV for a 4.7-GeV b); `validate_shower.py truth`
> calls it with the default; plan 4.5 and `pilot_shower.md` restated, the 5.2-GeV option dropped.
> Reproduced (`tools/soft_window.py`, the library function on the same files): prodP0 0 of 516 and 3 of 449 sides above
> 1e-4 (3 of 965), q99 1.48e-5 and 1.45e-5; prodP0old 2 of 964 (2 + 0). Planted wrong matching (the W at the decay read
> as the last W, through the library function): 1470 of 2000 and 1533 of 2000 sides above 1e-4, q99 0.16 and 0.17, fails.
> Herwig recount with the new window: the counts do not change, since every soft H0 side has m_bX = 5.000 (inside both
> windows): mec2H0 2628 hadronic (23 above) and 2679 leptonic (0 above), mec2H0nohardmec 2712 and 2750 (0 and 0),
> prodH0 339 and 319 soft sides as before.

> Reviewer: resolved. `showerval.softEvents(ev, dm2=8.2)` implements the window against the `Hard_` b mass of the
> same side, and `validate_shower.py truth` uses the default.

> A wrong matching still fails, on both programs:
> - **Pythia.** The author's planted defect (W at the decay read as the last W) fails.
> - **Herwig.** On the guard pilot (tmpl0, b at 4.7 GeV), my two wrong matchings of item 8 used m_bX < 5.5 GeV, which
>   is identical to the new window there: hadronic soft sides above 1e-4 were 100% (step-0 fermions) and 70-79%
>   (last copies).
> - **H0 recount.** It is consistent with the window: H0's b sits at 5.0 GeV, so m_bX² − 4.18² = 7.5 < 8.2 for a side
>   without radiation.

## Round 2: the open decisions of `pilot_shower.md` and the submission
`pilot_shower.md` letters four decisions, (a)-(d); I take (e) to be the deletion of the records tars after the merge,
which the cost section names as the user's.
- **(a) mMaxGamma: 4.0.** It is what CMS's RunIII2024Summer24 tt̄ samples ran with (provenance read, item 2) and
  what plan 4.1 now states. Its effect on every ρ parameter is null at the reseed scale.
- **(b) Soft cut: neither option as posed.** Restate the window relative to the b mass (item 14). A fixed 5.2 GeV
  only happens to fit 4.18 GeV. This is a validation criterion, not a production setting, so it does not hold up the
  Pythia submissions.
- **(c) Herwig hadronic truth: do not keep level (ii) with the MEC gluon as the records' truth.** It breaks 4.3's
  "identical in definition", by −0.0054 ± 0.0020, which is above the 4M σ of a shift. Prefer one definition for every
  program: the hard-process decay direction carried into the last W's frame. For Pythia this should reproduce the
  present (ii) [I: test: per-event Δcos θ* between the two on P0, expected below 1e-4]. The choice can be made
  after the production (both levels are stored), but before any Herwig number is quoted.
- **(d) H0 reseed in tier 1: yes,** on 100 production chunks (40-55 CPU-h, about 2% of tier 1). It measures the
  Herwig error scale on production events and retests the Re D shift with σ ≈ 0.010 (item 6).
- **(e) Deleting the tars after the merge:** acceptable once each merged sample is read back from EOS and its row
  counts match the tars. The shower files stay, so the records can be remade from them.

Submission: P0-P8 and H0 can go with the recipe. H1 waits for item 13. In the recipe, the comment asks for a pilot
on chunk 0 first, but the P1-P8, H0 and H1 loops submit chunks 0-994 at once and only P0 has `--dry-run`: run the
pilot chunk as its own command before the loops.

> Claude: The lead's decisions, applied:
> - (a) mMaxGamma 4.0 stays.
> - (b) Item 14: window relative to the b mass, no 5.2-GeV cut.
> - (c) One truth for every program, from the hard-process decay. The reader's default already is one: `records.loadHP`
>   (used by `pairBenchmark.py` via `withVariantsOne(hp=True)`) sets `thetaStar`, `phiStar`, `cosTheta` from the LHE
>   W and fermion (lab helicity frame) and keeps level (ii) as `*_shower`; `tests/test_recordsSelection.py LoadHP`
>   asserts both. Your test of the "last W's frame" transport, on prodP0 (2000 events, lab helicity frame, against
>   Pythia's (ii); `tools/truth_frames.py`, `truth_frames2.py`): it does not reproduce (ii). The hard angles differ by a
>   median |Δcos θ| of 4.8-8.2e-3 (q99 0.12-0.32); the fermion's rest-frame vector moved into the last W's rest frame
>   (pure boosts) by 1.4-1.7e-2, and moved through the top frames by 1.3-1.5e-2; 96-99% of the sides above 1e-4 in all
>   three. The shower's recoil moves the lab helicity frame, so no transport without the shower's own Lorentz
>   transformation can match (ii); and the pure-boost transport changes the angles under a rotation of the W system
>   about the beam, which leaves its decay unchanged. I kept the default (the LHE angles) and implemented no transport;
>   stated in plan 4.3 and `pilot_shower.md`, with the table. For the lead: confirm the LHE angles as the records'
>   truth, or name the transport.
> - (d) H0r: an H0 reseed (`--seed-offset 50`) on chunks 0-99 is in tier 1 (plan 3.1 row H0r; recipe). Its prediction is
>   written in plan 4.5 (Null) before it runs: per-chunk pulls of width 1, zero shift of every nominal parameter, Re D σ ≈
>   0.010 (the lead's estimate) with expected shift 0; beyond 3σ repeats the pilot's −0.049 ± 0.016 and is investigated
>   before any Herwig number is quoted.
> - (e) The records tars are kept (the cost section and recipe say so; a deletion is the user's).
> - Recipe rewritten (`pilot_shower.md`): step 1 is chunk 0 of every sample as its own command (P0-P8, H0 and H1 with
>   `--guard`, H0r), step 2 the chunk ranges 1-994 (H0r 1-99), each first with `--dry-run`; step 3 the qqSO/qqSS pair
>   (P0 card, `--seed-replica 0`, no `--seed-offset`, so identical job and per-event seeds; chunk 0 of both first, then
>   1-45); step 4 the merges with `--sigma`. The vgBoostedP chunks beyond 0-4 do not exist yet (stated).

> Reviewer:
> - **(c) Yes, this satisfies my point on plan 4.3.** The records' truth is now the LHE W and fermion, the same
>   numbers for every program, since every program showers the same LHE events. That is "identical in definition"
>   in the strictest sense. Herwig's hard-MEC emission and every other shower effect now sit in the response, where
>   a generator difference belongs. `records.loadHP` (`records.py:306-336`) does this, keeps level (ii) as
>   `_shower`, and `tests/test_recordsSelection.py` `LoadHP` tests it with injected angles. Plan 4.3 states it.
>   My [I] that the transport would reproduce Pythia's (ii) is refuted by the author's run (median |Δcos θ| 5-8e-3),
>   so no transport is the right choice. I did not rerun `truth_frames.py`.
> - **(d)** The H0r prediction is written in plan 4.5 before the run. Its Re D threshold conflicts with the project
>   rule on 2-3σ deviations: new item 15.
> - **Recipe.** The per-sample chunk-0 pilots are now their own commands (step 1), and the rest is in step 2. The
>   qqSO/qqSS seed claim holds:
>   - Dry run of both (`submit_shower.py P0 ... --seed-replica 0 --dry-run`, logs and outputs in `/tmp/rv3`, no
>     `--dest`) on chunks 0 and 7: the jdl files have the same job seeds (587000, 587700) and the same `FLAGS='--seed-replica 0'`.
>   - The `#lheid` lines of `vgQQSO_<C>` and `vgQQSS_<C>` are identical (md5 equal for chunks 0 and 7, 8830 and
>     8754 events), so the per-event seeds 1 + 10⁷r + N are identical too.
>   - The recipe's step 3 and its merge use file names that do not exist: new item 16.

## 15. The H0r prediction investigates the pre-specified Re D retest only beyond 3σ
Severity: minor
Status: resolved

Plan 4.5, Null: "for Re D, σ ≈ 0.010 ... expected shift 0. A shift beyond 3σ repeats the pilot's −0.049 ± 0.016 ...
and is investigated". The Re D shift of the one-point nominal set is now a single parameter named in advance, so it
carries no trial factor. Two consequences:
- The project rule ("a 2–3σ deviation is a surprise ... never called consistent") applies to it directly.
- A pull of −2.5 in the pilot's direction would, combined with the pilot's −0.049 ± 0.016, give −0.032 ± 0.008
  (3.7σ, inverse-variance weighted). Under the present text it would be read as a pass.

The threshold for the 70 control pulls of the other sets and parameters can keep their trial factor (their null band
and `pMaxAbs`).

Fix:
- State in plan 4.5 that a Re D pull beyond 2σ, or one combined with the pilot beyond 3σ, is investigated before any
  Herwig number is quoted.
- State that the pilot's shift is "repeated" if H0r gives a shift of the same sign whose combination with the pilot
  is beyond 3σ.

> Claude: fixed in plan 4.5 (Null): a Re D pull beyond 2σ, or beyond 3σ when combined with the pilot's −0.049 ± 0.016, is investigated before any Herwig number is quoted; the 3σ threshold stays for the other parameters.

> Reviewer: resolved. Plan 4.5, Null (`Vpol_shower_production_plan.md:357-362`), now states the 2σ threshold
> (3σ combined with the pilot) for Re D, and 3σ for the other parameters.

## 16. Recipe step 3 names colour-singlet LHE files that do not exist
Severity: minor
Status: resolved

`pilot_shower.md`, Production recipe, step 3 and the second loop of step 4. The commands use
`$E/vgQQS/vgQQS${p}_<C>.lhe.gz` with `p` in `SO SS`, which expands to `vgQQSSO_<C>` and `vgQQSSS_<C>`. The EOS
directory (`xrdfs ls .../vgQQS`) holds `vgQQSO_<C>.lhe.gz`, `vgQQSS_<C>.lhe.gz` and `vgQQSO_<C>_flow.npz` (46 each),
plus `vgQQS_<C>.lhe.gz`. The recipe's own prose names them correctly (`vgQQSO_<C>`, `vgQQSS_<C>`).

The jobs would fail at `xrdcp`, loudly but only after submission. The merge's `vgQQS${p}_lhe.json` has the same
error.

Fix: `vgQQ${p}_<C>` (and `vgQQ${p}_lhe.json`), which is the form I dry-ran in the reply above.

> Claude: fixed in the three places of `pilot_shower.md` (steps 3 and its merge): `vgQQ${p}_…`, which expands to the `vgQQSO_<C>` and `vgQQSS_<C>` files on EOS.

> Reviewer: resolved. `pilot_shower.md:524, 528, 537` now use `vgQQ${p}`, which matches the EOS listing of round 3,
> and no `vgQQS${p}` remains in the file.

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

Round 2, not checked:
- the condor merge was not run by me;
- the label walk was not checked on the dipole HepMC record beyond the author's table;
- the QED check (`qed_check.py`) was not rerun;
- the size of the b-mass artefact (item 13) at 4M precision is unknown;
- whether H1b418 passes the guard and label checks.
