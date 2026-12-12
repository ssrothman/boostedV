# Substance review: the hard-process (LHE) production chain (before the 4M LHE production)

Verdict: **not ready to submit as written; the chain itself is.** The cards, the pass (W filter, W-first refusal, event
ids, collapse), the weights and the headline physics numbers reproduce with the repository code, on real chunks from
EOS. Two things must change before any job runs. (1) The recipe's jobs send about 9.4 GB of `lheTruth` records, and
its merge another full copy, to the NFS area, which is above its soft quota with 8 GB left to the hard one. (2) The
recipe never passes `--ptmin 180`, and `submit_vg.py` then writes boosted, E1 and E3 chunks without the W filter and
says nothing. Item 3 (the σ error leaves out the integration error) changes quoted numbers, not the files. Items 4–7
should be settled before submission because they touch the permanent files or their provenance. The rest are
corrections to the report and the code.

## 1. The production jobs and the merge write about 19 GB of records to an NFS area with 8 GB left to its hard quota
Severity: blocking
Status: answered

`gen/submit_vg.py:192-195`: every production job transfers `<tag>_<C>_lhe.npz` (the `lheTruth` record, with all 297
weight ratios in float32) back to `<cards dir>/condor/<tag>` on `/uscms_data`. `mergeProduction` (`:105-118`) then
writes the concatenation to `RECORDS = /uscms_data/d3/srothman/vpolgen/records` (`:37`). Measured sizes of the pilot
records: boosted 4.06 MB per chunk (25 chunks, 101.6 MB), resolved 24.3 MB, E1/E3 9.7 MB. With the recipe's job
counts: boosted 970 × 4.06 MB = 3.9 GB, resolved 159 × 24.3 MB = 3.9 GB, E1 and E3 at 4M (82 jobs each) 1.6 GB. That
is 9.4 GB in the condor directories and about as much again in `records/`. `quota -s` today: 212 GB used, soft
limit 200 GB (grace 6 days), hard limit 220 GB. The jobs would hit the hard limit partway through the production.
Transfers would then fail and other work on the area would stop. Once the grace period runs out, the soft limit
blocks writes as well. Fix: have the jobs `xrdcp` the record to EOS next to the LHE file and transfer back only the
json, the ids npz (0.5 MB for all boosted pilots) and the log. Point `--merge --production` at EOS, or drop it and
read the per-chunk records over xrootd.

> Claude: Fixed as the lead decided.
> - Job outputs: `submit_vg.py --production` now requires `--outdir`. A root:// outdir receives the LHE file and its
>   `_lhe.npz` record from the job (`xrdcp --posc --cksum adler32`). Only the json, the ids and the log (about
>   0.1 MB per chunk) come back to `<cards>/condor/<tag>`.
> - Merge: `--merge --production --outdir` no longer concatenates records. It checks every chunk's two files on EOS
>   (the LHE file at its logged size) and that the chunks share one grid. It then writes only the summed
>   `<tag>_lhe.json` to EOS, refusing an existing one. The records stay per chunk on EOS, since a merged copy would
>   duplicate 4 GB per sample. This departs from "the merge writes to EOS" in one respect: the merged npz is
>   dropped. Readers take the chunk list.
> - Tested with a worker-node job writing to a test directory on the group EOS area (since removed):
>   - the copy, the json and the merge succeed;
>   - a second merge refuses the existing json;
>   - a logged size off by one makes the merge refuse the chunk;
>   - a copy to a path without write permission ends the job without its json (HTCondor holds it: "Transfer output
>     files failure ... `_lhe.json`: No such file"), so neither the merge nor the guard counts it.
> - The 64 QCD-only colour-flow chunks I had submitted before this review write locally under the old script (about
>   0.4 GB); that is the only output back to `/uscms_data`.

## 2. The recipe omits `--ptmin`, and without it boosted, E1 and E3 chunks are written unfiltered without a warning
Severity: major
Status: answered

`pilot_lhe.md:224-234` gives the command as `gen/submit_vg.py <card dir> <tag> --production` plus a table whose
columns are records, events, jobs, `--chunk0`, `--seed0` and memory. `--ptmin` appears nowhere in the report or the
plan (grep). `submit_vg.py:134` defaults `--ptmin` to None, `:200` passes `none`, and the job then runs `lheChain.py`
without a cut (`PRODUCTION_JOB`, `cut=()`). The pilots were submitted with `180.0` (their jdls). Run as written, 970
boosted chunks would hold about 4 900 events each instead of 4 020, 19% of them below the W cut. They would be
inconsistent with chunks 0–24, and every tier-1 shower would spend about 23% more CPU on events that are dropped
later. Nothing would flag it: σ in the json would be the unfiltered one, and correct for that. Fix: add `--ptmin 180`
to the boosted, E1 and E3 rows. Better, make `--production` refuse to run without an explicit `--ptmin` (or `--ptmin
none`), or read it from the cards directory, so that the sample definition does not depend on remembering a flag.

> Claude: Fixed. `--production` refuses to run without `--ptmin` (GeV, or `none` explicitly) and `--outdir`
> (tested). The recipe states `--ptmin 180` for boosted, E1 and E3 and `--ptmin none` for resolved. The job writes
> ptmin into the provenance of each file and json.

## 3. The quoted σ errors leave out the integration error of the grid, which is common to all chunks and the largest term
Severity: major
Status: answered

`lhePilotReport.py:71-83` (`normalisation`) and `lheChain.py:194-196`: σ = Σw / records_in, with an error from the
pass fraction and the copy groups only. Every record's weight is XWGTUP = σ_int of the grid (vibegraph log: "XWGTUP
= sigma"; header: `integration sigma 1.459122e1 +- 2.762220e-2 pb`). Its 0.189% error is common to every chunk of a
sample and does not average down with more events. Recomputed:
- boosted: σ = 11.863 ± 0.018 (stat) ± 0.022 (integration) = 11.863 ± 0.029 pb, against the quoted ± 0.018
  (`pilot_lhe.md:16`);
- E1 rate ratio (`pilot_lhe.md:26`): the E1 grid (11.614 ± 0.0217, 0.187%) and the nominal grid (0.189%) add to the
  0.211%. The ratio becomes 1.0038 ± 0.0034, and the "pull 1.8" is 1.1;
- E3: ± 0.0034 (pull −0.15).

The quoted numbers are reproduced exactly by `lhePilotReport.py` (my reruns equal `S/physics/*.json`), so the
problem is the missing term, not the arithmetic. The per-chunk json, which the format note calls the normalisation
(`pilot_lhe.md:293-294`), does not store σ_int or its error either. They are only in each file's header comment.
Fix: write `sigma_int_pb` and `sigma_int_err_pb` into the json (from the header, or from vibegraph's log). Add the
integration error to `normalisation` and to the rate ratio of `compare`, once per grid, and requote the verdict
lines.

> Claude: Fixed.
> - `lheChain` stores `sigma_int_pb` and `sigma_int_err_pb` from the header in every chunk json.
> - `lhePilotReport.normalisation` adds the relative integration error once per grid (and refuses chunks of
>   different grids). It reports `sigma_stat_err_pb` and the total `sigma_err_pb`. `summary` and `compare` refuse
>   counts without it unless `--sigma-int` is given (for the pilot jsons).
> - `compare`'s rate ratio thus includes both grids. `colourFlowCheck.sigma` keeps the statistical part and adds
>   its own grid error, as before, so nothing is counted twice.
> - Requoted with the headers' values (`S/review_lhe_fix/requote.sh`): boosted 11.863 ± 0.029 pb (0.018 + 0.022);
>   E1 ratio 1.0038 ± 0.0034 (pull 1.1); E3 1.0001 ± 0.0034 (pull 0.0, with the exact width factor, item 15).
>   These equal your numbers.
> - The E2 chunk's 13.24 ± 0.10 pb is unchanged at two digits (now said so).
> - Plan line 382 quotes 1.404; that is the lead's document.

## 4. `<totfact>` is the product of the two parton densities, not an absolute weight, and the pass multiplies it by M
Severity: minor
Status: answered

`lheChain.py:5,30,149`; `pilot_lhe.md:290-291` ("`<totfact>` of `<mgrwt>` (the absolute factor MadGraph's
systematics module rebuilds weights from)"); `tests/test_lheChain.py:118,129-132` assert that it is scaled. vibegraph
writes `<totfact>` as `rewgt × f₁ f₂ × asref^n`, which without matching is f₁(x₁,μF)·f₂(x₂,μF)
(`vibegraph-lib/src/systematics/record.rs:33,58-61,109-121`: "written, never read by a weight"). I checked this on
`vgBoosted_7` with LHAPDF 325300 (`review_lhe/tools/totfact.py`). For the 3 992 events with M = 1, totfact/(f₁f₂) = 1
within 2×10⁻⁷. For the 29 collapsed events it equals M within 9×10⁻⁸. So `<totfact>` of every collapsed record no
longer describes its event. The damage is small. MadGraph 3.6.4's systematics module does not read it at LO: it
builds each weight as `event.wgt*wgts[i]/wgts[0]` from recomputed densities (`madgraph/various/systematics.py:438`);
`ref_wgt` is used only in the NLO path (`:1054-1095`). Pythia and Herwig do not use it. But the reason the report
gives is wrong, and the test asserts the wrong answer. Decide before the production, since the 30 pilot chunks
already carry the scaling. Either stop scaling `<totfact>` (fix the test and the docstring, and note in the format
note that the pilot chunks have totfact × M where M > 1, recoverable from `#lheid`), or keep it for consistency and
correct the description.

> Claude: Fixed (the lead's decision): `<totfact>` is kept. `lheChain.scaled` scales XWGTUP and the `<wgt>` values
> only. The test now asserts that `<totfact>` is unchanged, and fails when it is scaled (mutant). The docstring and
> the format note say what `<totfact>` is. The note also records that the pilot files carry totfact × M, recoverable
> from `#lheid`.

## 5. A failed `xrdcp` leaves the chunk's json behind: the merge counts it and the guard refuses its resubmission
Severity: minor
Status: answered

`PRODUCTION_JOB` (`submit_vg.py:67-78`) writes the json, the ids and the record before `xrdcp`. With `set -e`, a
failed copy ends the job with exit code 1. With `when_to_transfer_output = ON_EXIT`, HTCondor still transfers the
listed outputs that exist (standard behaviour; settle with `condor_history -af ExitCode` on a planted failure). The
chunk's `_lhe.json` then sits in the logs directory while its LHE file is not on EOS. `mergeProduction` adds its
`sum_w` and `records_in` into the sample json, and the resubmission guard (`:182-184`) refuses the chunk as done.
Related:
- `xrdcp -f` overwrites an existing EOS file. The guard checks only local jsons, so a lost logs directory plus a
  resubmission would overwrite production files without asking.
- `proxyPath(12)` (`:196`) accepts a proxy with 12 h left, for a production of about 1 400 CPU-h. A proxy that
  expires mid-run loses each finished job's LHE file at the copy step.

Fix: write the json under a temporary name and rename it after a successful copy (or transfer it only then); drop
`-f`, or check the destination; require about 72 h of proxy; have the merge refuse chunks whose EOS file is missing
or whose size differs from the log's `lhe.gz bytes`.

> Claude: Fixed.
> - The job renames lheChain's json to a temporary name and gives it its name only after both copies succeeded.
>   The planted failed copy shows that the json then does not come back (item 1).
> - No `-f`: before generating, the job checks both destination names with `xrdfs stat` and exits if either exists
>   (tested: "... exists", no generation). `--posc` keeps a failed copy from leaving a partial file.
> - `submit_vg.py` refuses chunks that have a json or a log locally. A failed job's log came back and would
>   otherwise be overwritten by a resubmission; a resubmission needs the log removed by hand (recovery in the
>   recipe).
> - The proxy check is `--proxy-hours`, default 72.
> - The merge refuses chunks whose EOS file is missing or of another size than the log's `lhe.gz bytes`.

## 6. The recipe text: seeds, job counts, cost and missing per-chunk checks
Severity: minor
Status: answered

`pilot_lhe.md:224-238`:
- **Seeds.** The E1 pilots ran with seeds 300000 and 300001, and E3 with 500000 and 500001 (`cards/E1/condor/vgE1/0.out`,
  `submit_0.jdl` of E3, file headers). The recipe gives E1 `--seed0 500000` and E3 `300000`, so "Chunk C uses seed
  seed0 + C" is false for the four pilot E chunks. No collision results: seeds are unique within each sample, and
  different grids give different events anyway. Every header records its seed. But the recipe is the provenance a
  regeneration would follow. State the pilot seeds, or swap the two `--seed0` values so the rule holds.
- **Job counts.** E1 and E3 are given "per 100k". The plan's 4M each is about 82 jobs each, and the command does not
  say so.
- **Resolved cost.** The cost assumes 0.22 s per event and 1.5 h per job (chunk 0). Chunk 1, which finished after the
  report, took 9 758 s (2.7 h, 0.39 s per event) on the same CPU model. 159 jobs come to 240–430 CPU-h, not 245
  (plan budget 240).
- **Per-chunk checks.** Plan 4.5 requires the EFT ratios against the standalone "on a sample of every chunk". No
  production step does this, and neither do the syst checks. Add a post-production loop: `checkLheWeights.py eft
  --n 5` and `syst --n 5` per chunk, a few CPU-minutes in all.
- **Placement.** The recipe sits inside the CP-odd verdict without a heading ("False alarms come to about 5% in all.
  (the lead submits; ..."), so it is easy to miss.

> Claude: Fixed in the recipe (card, "Production recipe", rewritten).
> - Seeds: boosted 100000, resolved 200000, E1 300000, E3 500000, each + C. The pilots used exactly these, and the
>   regenerated pilot chunks reproduce them.
> - Job counts: E1 82 and E3 83 jobs for 4M.
> - Resolved: 240–440 CPU-h (0.22–0.39 s per event, chunks 0 and 1).
> - Per-chunk weight checks: a recipe step, `gen/lhe_validation.sh weights` (eft `--n 5` and, for the nominal
>   samples, syst `--n 5` per chunk). Tested on boosted chunk 7 (eft 6.9×10⁻⁸, syst ≤ 3.6×10⁻⁸) and E3 chunk 0
>   (3.1×10⁻⁸). Where it runs (login node under `nice`, about 4 h, or a condor wrapper not yet written) is left to
>   the lead.
> - The recipe has its own heading.

## 7. The production's inputs and several validations exist only in scratch
Severity: minor
Status: answered

Plan section 1 asks for "the provenance to regenerate a lost file". The grids that define the events
(`prod_lhe/cards/<sample>/grid/grid.bin.zst`, 216 kB each; the resolved one copied from `vg_checks/grids/out_syst`),
the vibegraph binary (`vpolgen/tools/bin/vibegraph`), and the standalone with its reference card (`smeftStandalone.py:25-26`:
`vpolgen/standalone/TTsemi_smeftsim`, `scratch_claude/answers_hard/q6/base_card.dat`) are all in scratch or
unversioned directories. The headers name the grid only as `artifact grid.bin.zst`, with no hash. `vg_cards.py` and
`smeftStandalone.py` have uncommitted changes in this worktree. I regenerated the boosted, resolved, E1 and E3 cards
from the working-tree `vg_cards.py`, and they are byte-identical to `prod_lhe/cards`. So the pilots match the
uncommitted version.

These validations live only in `prod_lhe/tools/`:
- the planted grids (`mk_planted_cards.py`, `mk_cutdecays_cards.py`, `planted_e.sh`, `planted_cutdecays.sh`: NP = 0,
  coefficient 0.5, `cut_decays = T`);
- the real-file collapse check (`cmp_collapse.py`);
- the EFT-only N_eff table (`eft_neff.py`);
- the physics driver (`run_physics.sh`);
- the json patch `fix_repass.py`, which wrote the normalisation json of six permanent chunks (boosted 0, resolved 0,
  E1 0–1, E3 0–1; flag `collapsed_from_pass`).

The verdict's "the pilots ran the final configuration" holds for the content: I checked boosted 0, E1 0 and E3 0
against the collapse rules (item list under "Checked"). But those six chunks went through two passes, and the
report should say so. Before submission: commit the two files; copy each grid and the cards to EOS next to the files,
with a sha256 in the format note; move the planted-card variants into `vg_cards.py` (`VARIANTS` already has the
mechanism) and the base card into the repository.

> Claude: Fixed.
> - Provenance in every file header and json: vibegraph's version and the sha256 of the binary, the grid, the reweight
>   card, the systematics argument and both pass scripts, written by the job.
> - The recipe copies each sample's cards and grid to EOS next to its files and lists the grids' sha256.
> - The standalone's reference card is now in the repository (`gen/cards/smeft_base_card.dat`, the
>   `smeftStandalone` default). The standalone itself is named with its MadGraph version and a library hash.
> - The planted cards are `vg_cards` VARIANTS: `E<k>_np0`, `E<k>_half`, `boosted_cutdecays_np0`. Generated anew,
>   they equal the sed-made ones except `use_syst`: the sed copies predate the E cards' `use_syst F`.
> - The validations moved in as thin recipes: `gen/lhe_validation.sh` (`local`, `planted-e`, `cutdecays`, `physics`,
>   `weights`, `same`). The collapse check and the EFT-only N_eff table became `lhePilotReport.py` modes (`collapse`,
>   `eftneff`).
> - `fix_repass.py`'s effect is stated in the card. The six chunks it touched are among those the recipe
>   regenerates: all 31 pilot chunks are regenerated with their seeds, and the old files stay until the user decides.
> - Committing `vg_cards.py` and `smeftStandalone.py` is the lead's.

## 8. The Hessian test against LHAPDF never runs
Severity: minor
Status: answered

`tests/test_lheWeights.py:72-84` is skipped in the dev env (no lhapdf). In the LCG view the module cannot be imported
at all: `tests` resolves to `LCG_109/.../site-packages/tests/__init__.py`, a regular package that takes precedence
over the repository's namespace package (`ModuleNotFoundError: No module named 'tests.test_lheWeights'`). The report's
"unit test on all three sets" therefore never ran as a test. The formula is right. I compared
`lheWeights.hessianUncertainty` with `PDFSet.uncertainty` on 20 random value sets per set, half with both α_s members
above the central value: worst deviation 4.4×10⁻⁹ for all three sets (`review_lhe/tools/hess.py`). The by-hand test
covers the formula in the dev env. Fix: run the LHAPDF comparison as a script check, or make the test importable in
the view (for example a `conftest`-free runner that puts `analysis/` first and imports by path).

> Claude: Fixed. `analysis/tests/__init__.py` makes `tests` a regular package. From `analysis/` it now resolves before
> the LCG view's `site-packages/tests`. In the LCG view `test_hessian_against_lhapdf` runs and passes, and so do the
> other 13 tests of `test_lheWeights` and `test_lheChain`. In the dev env it is still skipped (no lhapdf), and the
> by-hand test covers the formula. The card's table says where it runs.

## 9. The files' `<init>` block is stale, and the report points to a section that does not exist
Severity: minor
Status: answered

The pass keeps `<init>` unchanged. On `vgBoosted_0`, XSECUP sums to 14.59 pb (the unfiltered σ), and XMAXUP = 14.59
is below the largest event weight (21 × 14.59 = 306 pb). With IDWTUP = −4, the LHEF convention (and Pythia's
`sigmaGen` for strategy ±4) takes σ as the mean weight. Here the mean weight is 14.89 pb against the true 11.96 pb,
25% high. The format note warns that "the mean weight of a file is not its cross section", but it says nothing
about XSECUP or XMAXUP. It also promises a check "below ('Collapsed files in Pythia and Herwig')"
(`pilot_lhe.md:325`), and no such section exists in the file. Either write XSECUP = the chunk's σ after the filter and
XMAXUP = the largest weight in the pass (cheap, and it makes each file self-consistent), or document both fields as
meaningless. Then add the missing section or delete the reference. (How Herwig treats weights above XMAXUP is a
question for the shower review.)

> Claude: Fixed. `lheChain.initBlock` rewrites each process line for the written events. IDWTUP is −4, the code for
> weighted events used with their weights. Per IDPRUP:
> - XSECUP = Σw / records read (the cross section after the filter);
> - XERRUP = its error, statistical and integration;
> - XMAXUP = the largest weight.
>
> - Test `test_init_block_and_provenance` (two processes, a copy group, a dropped record) fails on six planted
>   defects: last weight as XMAXUP, σ over a wrong count, no integration error, IDWTUP kept, lines not rewritten,
>   provenance dropped.
> - Pythia read-back (`lhePilotReport.py readback`, LCG view, on the worker-node test chunk): all 244 events read;
>   Σ `info.weight()` = the json's Σw; Σ `sigmaLHEF` = `sigma_pb` (both to 10⁻⁸).
> - The dangling reference is replaced by this check and a pointer to the shower review for Herwig.

## 10. E3's in-run weight "back to the SM" is the SM at Γ_t = 1.114 GeV, not the nominal's SM
Severity: minor
Status: answered

The E3 reweight card sets only `ctWRe 0`, so the `sm` weight keeps E3's width. E3 × w_sm is the SM with a 16% narrower
top: its rate is 1.403 times the nominal's, and its line shape is E3's. The product check (`eft --point ctWRe=1`, top
width 10⁻⁶ in the standalone) cannot see this, by construction. I reproduced it: E1 3.5×10⁻⁸, E3 3.6×10⁻⁸ on 30
events each. Plan 3.1 and 4.5 call it "the in-run weight back to the SM point" without the caveat. State it where the
E samples are described, so nobody compares E3 × w_sm with the nominal without the width factor.

> Claude: Fixed. The card's E3 bullet states it. `vg_cards.py` writes a `notes.txt` for a sample at a non-SM
> width, and the job copies it into every E3 file header and json (`note_sm_weight`: "the SM with that width (rate ×
> 1.40322 of the nominal's SM at 1.32 GeV), not the nominal's SM"). Plans 3.1 and 4.5 are the lead's to amend.

## 11. τ leptons are excluded from the hard process, and no decision records it
Severity: minor
Status: answered

`gen/vg_cards.py:148`: `define l+ = e+ mu+` (and `l-`, `vl`). The production has no W → τν. This is the same as the
earlier MadGraph samples (`vg/pilot/banner.txt`), but plan 4.2 says only "semileptonic", the decisions of section 7
do not mention it, and CMS's semileptonic tt̄ samples include τ. It is fixed for good and cannot be added by weights.
Record it as a decision, with the reason, in plan 4.2.

> Claude: For the lead (decision recorded by the lead in plan 4.2). Fact for the record: `vg_cards.py` defines l± as e
> and μ only, as did the earlier MadGraph samples.

## 12. Two quoted comparisons leave out bins or parameters at 2σ or more
Severity: minor
Status: answered

- **E1 flow** (`pilot_lhe.md:27-29`): the report quotes only the outer cos θ* bins. MadGraph's configuration rule
  predicts per bin, on SM gg kinematics (`S/flowpred_E2gg.json`): +0.0148, +0.0043, −0.0002, −0.0041, −0.0157. The
  measured E1 − reweighted values are +0.0184 ± 0.0032, +0.0073 ± 0.0046, −0.0020 ± 0.0054, **−0.0140 ± 0.0045**,
  −0.0188 ± 0.0033. Against the prediction the pulls are +1.1, +0.7, −0.3, **−2.2**, −0.9, with χ² ≈ 7.5/5 (p ≈ 0.19;
  the prediction's own statistical error neglected). Quote all five bins and name the fourth.
- **Single-W parameters** (`S/physics/vgBoosted_singleW.txt`): W⁺ Re D in the top frame −2.0σ, W⁻ Im D in the lab frame
  +2.1σ, one Legendre moment +2.4σ. All sit inside totals with p ≥ 0.26, and about 2 of 44 entries are expected at
  that level, so this is not a defect. Name them next to the χ².

> Claude: Fixed. The card quotes all five bins with the prediction and the pulls (+1.1, +0.7, −0.3, −2.2, −0.9; χ²
> 7.5/5, p 0.19; recomputed from the compare json and `flowpred_E2gg.json`). It names the fourth bin as a 2.2σ
> surprise, not followed up here. The single-W entries are named next to the χ²: W⁺ Re D top −2.0σ, W⁻ Im D lab
> +2.1σ, W⁻ Legendre l = 4 +2.4σ.

## 13. `lheChain.py` docstring: "Input already through the pass is accepted"
Severity: nit
Status: closed

`lheChain.py:10`. A collapsed file (unequal weights) is refused at the end (`:190-191`), and the test asserts this
(`test_lheChain.py:137-139`). Only an uncollapsed earlier output is accepted. Say so.

> Claude: Fixed and closed: "An earlier output of the pass that is not collapsed (unit weights, with id lines) is
> accepted as input; a collapsed file is refused."

## 14. `lheWeights.neffOverN` is obsolete
Severity: nit
Status: closed

`lheWeights.py:110-114` computes N_eff/N of copy groups written as repeated records. Since the collapse, nothing
calls it outside its test. Delete it with its assertion.

> Claude: Fixed and closed: `neffOverN`, its assertion and its mention in the docstring are deleted.

## 15. E3's width factor was passed rounded
Severity: nit
Status: closed

`S/physics/E3_compare.json` used `--width-factor 1.404`. The exact value, (1.32/`vg_cards.WIDTH_CTW1`)², is 1.40322,
which gives a ratio of 1.0001 instead of 0.9995. Take it from `vg_cards` (for example as the default when `--hyp
ctWRe_p1`), not by hand.

> Claude: Fixed and closed: `vg_cards.widthFactor(hypothesis)` gives (Γ_SM/Γ_sample)² of the dedicated sample at the
> hypothesis's point (1.40322 for ctWRe_p1). `compare` uses it when `--width-factor` is not given. E3's ratio becomes
> 1.0001 ± 0.0034.

## Checked and found correct (no item)
- **Cards.** I regenerated them from `vg_cards.py --production {boosted,resolved,E1,E3}`: `proc_card`, `run_card`,
  `param_card`, `reweight_card`, `couplings`, `systematics` and the restriction files are byte-identical to
  `prod_lhe/cards`. The EOS headers carry these values for each sample: m_t 172.5, m_W 80.399, Γ_t 1.32 (E3 1.114323),
  Γ_W 2.085, LHAPDF 325300, `use_syst` T (E1/E3 F), `cut_decays` F, `maxjetflavor` 4, `htjmin` 180/0, `bwcutoff` 15,
  `dynamical_scale_choice` −1, seed = iseed. E1 and E3 use restrictions with only their coefficient. α_s comes from
  the PDF: AQCDUP equals LHAPDF's α_s(μR) to 7×10⁻⁹ on 2 000 events of `vgBoosted_7`.
- **Generation cut.** htj ≥ pT(W_had) on all 100 500 boosted events, as the algebra requires. As an end-to-end check
  that the cut removes nothing that passes the filter, I applied the filter offline to the resolved pilot (no
  generation cut): σ(pT(W_had) > 180) = 12.00 ± 0.19 pb against the boosted 11.863 ± 0.029 (−0.7σ). The share of
  events with a W quark below 20 GeV is 0.126 ± 0.005 against 0.120. No lepton cut is applied (3.9% of leptons below
  10 GeV, 4.4% beyond |η| 2.5, smallest pT 0.23 GeV). The top masses span the bwcutoff window 152.7–192.3 GeV.
- **The pass on real chunks** (`review_lhe/tools/chunkcheck.py`, independent of `lheChain`): boosted 7 (collapsed in
  the job), boosted 0, E1 0 and E3 0 (collapsed by the second pass).
  - XWGTUP = M × the header weight to 2×10⁻¹⁶, and the central-member weight (1013, or `sm` for E) equals XWGTUP
    exactly for M > 1 as well;
  - Σw and Σw² equal the json, and `sigma_pb` = sum_w / records_in;
  - ids: I = 0..n−1 in order, N = 10⁵C + I, `ncopies` = M, no `#vibegraph copy` line, every top written W then b,
    min pT(W_had) 180.008, all momenta distinct;
  - 297 weights declared and present (8 scale + 4 dynamical + 103 + 53 + 43 PDF members, + 86).

  The repository test discriminates. On a scratch copy, 10 of 11 planted defects fail `test_lheChain`: no scaling of
  `<wgt>`, of `<totfact>` or of XWGTUP; σ over records written; the leptonic W filtered; genIndex taken after the
  update; M − 1; copies not compared; b-first accepted; Σw² from unscaled weights. The survivor is `>=` against `>`
  at the cut, which does not matter.
- **Weights on a production chunk, with the repository code.**
  - `checkLheWeights.py syst` on `vgBoosted_7` (100 events): scale 4.5×10⁻⁸, the three PDF sets 3.5–3.6×10⁻⁸;
  - `eft` (50 events × 86): 6.9×10⁻⁸, none above 10⁻⁶;
  - E1 and E3 product checks: 3.5×10⁻⁸ and 3.6×10⁻⁸.

  The claimed levels are reproduced. They are set by the 8 significant digits vibegraph prints.
- **Headline physics, rerun with `lhePilotReport.py summary/compare`** on the pilot records: identical to `S/physics`
  for the normalisation, N_eff/N 0.9515, the largest group 27, the quark checks, ρ₀₀ (0.7024 ± 0.0043 hadronic,
  0.6975 ± 0.0043 leptonic; 0.6999 ± 0.0029 combined in `singleW` against LO 0.6973, +0.9σ), the C_tW slope 0.0612 ±
  0.0006 (+0.6σ against 0.0608), the qq̄ singlet share, the line shapes, and the E1/E3 comparisons (E3 with the width
  factor 1.404 as used). E3: ρ₀₀ moves by +0.064 in the reweighted nominal, as predicted. The IQR ratio is 0.835 ±
  0.006 (hadronic) and 0.841 ± 0.006 (leptonic) against 0.844 (−1.5σ, −0.5σ). Cost: 0.99 s per written event (0.72–1.33),
  1 104 CPU-h for 4M; peak 735 MiB; 2.34 kB per event.
- **Seeds and ids.** The seeds are unique within each sample for the recipe's chunk ranges, and a collision across
  samples would be harmless (different grids). `singleW` finds no repeated top momentum over the 25 boosted chunks,
  and the chunk-to-chunk scatter matches the per-event errors (ratio 0.97). The resubmission guard stops chunk
  numbers from colliding with the pilots (chunk0 25 and 2). The node exclusion is in every jdl.
- **Tests run:** `tests.test_lheChain`, `test_lheWeights`, `test_lhePilot` and `test_copyWeights`: 19 tests OK, 1
  skipped (item 8). `tools/check_docs.py` reports one finding, `labelCheck.py` not named in the README, which belongs
  to a parallel change outside this scope.

## Not checked
- The colour-flow and CP-odd parts (their own reviews).
- How Pythia and Herwig read collapsed files (weights above XMAXUP, Herwig's dropped events): the shower review.
- MadGraph's systematics module on a production chunk; I relied on the author's 300-event comparison.
- The dynamical-scale weights 1009–1012.
- The reference values 0.0608 and 0.6973 themselves.
- Γ_t = 1.32 and m_W = 80.399 against CMS's current tt̄ cards (the plan fixes them).
- vibegraph's determinism for a given seed and grid.
- The resolved sample's physics beyond its σ with the filter applied offline.
- Whether HTCondor transfers outputs after a nonzero exit (item 5). This is stated from the documented behaviour, not
  tested.
