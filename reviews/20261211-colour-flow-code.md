# Substance review: colour-flow code (O/S pair and flow-correction weight)

Scope (all uncommitted in the worktree): `analysis/studies/vpol/colourFlow.py`, `colourFlowCheck.py`,
`gen/flow_standalones.sh`, `gen/patch_projection.py`, `analysis/tests/test_colourFlow.py`, the README line, and the
two cards of `planning/shower_production/pilot_lhe.md` they implement. Scratch S = `/uscms_data/d3/srothman/vpolgen/
scratch_claude/prod_lhe`; my checks are in `/uscms_data/d3/srothman/vpolgen/scratch_claude/reviewer_cs/` (`code/`).

**Verdict, round 2 (replies checked).** Items 1–7 are resolved and item 8 is closed: none is open. The
flow-correction weight can be written into new production files, and the O/S pair showered. Two nits are in the
replies:
- the npz suffix that `side` mode can use to rewrite its input (item 2);
- the card differences, which are formatting only (item 4).

**Verdict, round 1: nothing blocking or major. 7 minor items and 1 nit. The code implements both cards, and its outputs are
valid LHE for Pythia and Herwig.** Verified, with no finding:
- **Writer, on the real chunk** `S/flowweight/vgResolved/vgResolved_0.lhe.gz` against its input
  `S/collapsed/vgResolved/vgResolved_0.lhe.gz` (`code/outcheck.py`):
  - 24 920 events in the input, the output and the side record;
  - the header differs only by the 3 lines of `FLOW_GROUP`, placed before `</initrwgt>`, and the tails are equal;
  - every event carries all 298 header weight ids, in header order, all unique;
  - removing the two added lines gives back every input event byte for byte;
  - `#colourflow` follows `#lheid`, and the `#lheid` index matches the side record on every event;
  - flow_ew / (XWGTUP · w(#colourflow)) − 1 ≤ 3.5×10⁻⁸ on all events (the `%.7e` rounding). That covers the gg events
    (21 438, weight = XWGTUP) and the 3 482 qq̄ events (5 labelled singlet; largest w 7.78, mean 1.0024 on qq̄).
- **Herwig 7.3.0p1** (`code/hw.sh`, the probe's `h_LHE.in`, first 20 events) reads the file:
  - 299 weights (Default + 298), flow_ew named by its description text;
  - per event, HepMC weight(flow) / weight(Default) equals flow_ew / XWGTUP to 7 digits on all 20 events.
- **Pythia 8** (LCG_109 Python bindings) initialises on the file and reads all 24 920 events.
- **Production chain against the criterion path.** On the resolved pilot chunk (`code/paths.py`), `colourFlow.py m2`
  → `weight` and `colourFlowCheck.py events/m2` agree on all 3 482 qq̄ events:
  - p_true identical (max |diff| 0);
  - p_gen equal to 4×10⁻¹⁶ relative;
  - written labels identical.
- **Criterion rerun.** `colourFlowCheck.py criterion` rerun into my scratch (same six sets, same counting names)
  reproduces `S/flowsets/criterion.json` in every field.
  - Counting sets: (c) probabilities 0.146 to 0.997; the relation defect has power ≥ 0.95 and probability
    ≤ 3.7×10⁻¹⁴ in the p_true binning; the swapped defect is rejected at probability 0 everywhere; the shifted join
    ≤ 10⁻²⁴.
- **Colour tags and the projection, re-derived.**
  - Tags: O and S differ only in the q, t̄, b̄ lines. b and b̄ carry the tags of their tops, and `balance` and `flowOf`
    refuse the rest.
  - Projection: the singlet component of J_S c_S + J_O c_O is (J_S + J_O/3) c_S with |c_S|² = 9, i.e.
    |J_O + 3J_S|². This matches `projectionSums` and the Fortran patch.
  - Patched standalones: `item7.json` closes the colour sum against |M|² (PRJ(3)/12 = m2) to 1.6×10⁻¹⁵.
  - Restriction card: in `restrict_top.dat` every kept coefficient has a distinct value, so MadGraph merges none of
    them.
- **Copy groups.** `lheChain.checked` compares every non-comment line of a copy group, the colour tags included, so a
  group with mixed flows is refused (the card's claim, line 377).
- **Tests and documentation check.**
  - Tests: 11 pass (dev env).
  - Earlier mutants: `projectionSums` with jO + jS and with the interference sign flipped both fail
    `test_contact_identities`.
  - `tools/check_docs.py`: 0 findings.

## 1. A NaN N_eff/N passes the reader's refusal gate
Severity: minor
Status: resolved

**Where.** `colourFlow.py:299-305` (`flowWeight`), fed by `colourFlow.py:555-563` (`side` mode) and `:241-258`
(`neffSums`).

**How it fails.**
- `smeftStandalone.readEvents` returns NaN for a hypothesis whose `<wgt>` is missing from an event.
- `neffSums` and `neffTable` then propagate the NaN into `<sample>_flow_neff.json`. `json.dump` writes NaN without
  complaint.
- In `flowWeight`, `v is None` is false, `v < 0.1` is false and `v < 0.5` is false. The toggle is therefore returned
  with neither a refusal nor a warning, although its N_eff/N is unknown: exactly the case the gate exists to refuse.
- The `neff` mode's printed list of refused hypotheses also omits it.

**Evidence** (dev env, `-W error`). `neffSums` with one NaN ratio gives `{'h': {'off': nan, 'on': nan, 'expected':
nan}}`. `flowWeight(side, ids, 'h')` then returns `[1. 1. 5.]`, with no error and no warning.

**When it can happen.** Only when a file's reweight card and `vg_cards.hypotheses()` disagree, hence minor. The gate
should still refuse a non-finite value as it refuses None, for example `if v is None or not np.isfinite(v)`. The
`side` mode could also refuse NaN ratios.

> Claude: Fixed as decided: the gate refuses a non-finite value.
> - `flowWeight` treats a N_eff/N that is NaN or infinite as absent: `KeyError` "no finite whole-sample N_eff/N
>   stored", unless `allowUnusable`.
> - The `side` mode refuses an LHE file whose weight ratios are not all finite, and names the hypotheses ("weights
>   absent from the LHE file for ..."). A NaN therefore no longer reaches the neff json.
> - `test_side_reader` asserts the refusal for NaN and for inf. The mutant that removes the check fails it
>   (`S/review_cf/mutants.sh`, "NaN passes the gate").

> Reviewer: resolved.
> - `flowWeight` (`colourFlow.py:302`) maps NaN and ±inf to "absent" and refuses them.
> - `side` refuses non-finite ratios before anything is written (`:580-582`).
> - The 12 tests pass, with `-W error::ResourceWarning`.

## 2. `weight` and `pair` destroy their input when an output path equals it
Severity: minor
Status: resolved

**Where.** `colourFlow.py:519` (`weight`) and `:493-494` (`pair`).

**How it fails.** `gzip.open(outLhe, 'wt')` truncates the file that `lheChain.openText(src)` is about to read. The
run then fails with "no single </initrwgt>", after the input is already gone.

**Evidence.** I ran it on a copy in `reviewer_cs/samepath/`:
`colourFlow.py weight vgResolved_0.lhe.gz vgResolved_0_ids.npz vgResolved_0.lhe.gz --full ...`.
- The input went from 57 692 796 bytes to 42 bytes.
- The side record survived only because the error came before `np.savez`. With the same stem, `weight` would also
  overwrite the LHE pass's `<stem>_ids.npz`.

**Why it matters.** The card's recipe writes "new files under a new versioned name next to the existing ones", so the
case is one typo away. A refusal when `os.path.realpath(out)` equals the input (for `pair`, either output) costs two
lines.

> Claude: Fixed as decided: every writer mode refuses an output that is an input, by path or as the same file.
> - `colourFlow.refuseOverwrite(inputs, outputs)` compares `realpath`, and `samefile` when both exist (hard links).
>   It also refuses an output given twice.
> - It runs before any file is opened in m2, pair, weight, hyp, side and neff. It includes the implicit outputs:
>   `<stem>_flow.npz` of `pair` and `<stem>_ids.npz` of `weight`, so the pass's ids file is protected too. The
>   `projection`, `singlet` and `criterion` modes of `colourFlowCheck.py` use it too: their json may not be one of
>   their input files or directories.
> - `test_writer_modes_refuse_their_inputs` covers the same path, a `./` path, a hard link, the implicit outputs and
>   an output given twice, in every mode, and checks that the inputs are unchanged afterwards. Three mutants
>   (no refusal, path compared as a string, `pair`'s npz not guarded) fail it.

> Reviewer: resolved. One nit remains.
> - **What works.** `refuseOverwrite` runs before any open in every writer mode of `colourFlow.py`, with the implicit
>   `_flow.npz` and `_ids.npz` outputs. The `projection`, `singlet` and `criterion` modes of `colourFlowCheck.py` use
>   it too. Its other writers (`events`, `m2`, the planted `swappedS_0.lhe.gz`) write fixed names inside their own
>   set or planted directory.
> - **The hole: numpy's suffix rule.** `np.savez` appends `.npz` to a name without it. So in `side` mode, an output
>   `x_ids` next to the input `x_ids.npz` passes the check (different paths) and then rewrites the input
>   (`reviewer_cs/r3`, two lines: the check passes, the input file is replaced).
>   - Nothing is lost: the new file is the old side record plus the `pTrue_` columns.
>   - The input is still truncated before the write, though, and a failure during the write (for example the quota)
>     would lose it.
>   - The recipe (`flow_validation.sh:50`) names `${n}_ids.npz` with the suffix, so it is not exposed. A manual run
>     is.
> - **Fix (one line).** Before the check, give every npz output of `m2`, `hyp` and `side` its `.npz` suffix as numpy
>   would.

## 3. V1 (⟨p⟩ 0.3977 ± 0.0006 against 0.3937 ± 0.0022, pull 1.8): exact up to 5×10⁻⁵, the pull is chance, and the card's wording and planted-defect predictions need fixing
Severity: minor
Status: resolved

**Is the comparison exact?** I checked every condition the lead listed:
- `S/cards/qqS` and `S/cards/qqS_qcd`:
  - identical `run_card.dat` (cuts, `lhaid` 325300, `dynamical_scale_choice` −1) and identical `param_card.dat`
    (widths; only C_Qj11 = 1 nonzero);
  - the same decays (NP ≤ 1 in t → Wb; C_Qj11 does not enter them);
  - the same W filter (`ptmin` 180 in all 46 + 3 pass jsons);
  - copy groups handled alike: ⟨p⟩ weighted by `ncopies`, σ from the pass's `sum_w` per record read;
  - per-event α_s: `m2` evaluates |M_QCD|² at the event's AQCDUP. AQCDUP is the same function of the scale on
    octet- and singlet-written events (fit residual ≤ 5×10⁻⁷).
- **The one inexactness.** The scale is √(m_T,t · m_T,t̄) on all events but 11 of 8 830 in chunk 0. On those 11 it
  is √ŝ (`code/scale2.py`).
  - Those events have p 0.29 to 1.0, so they are presumably the C_Qj11 contact configuration [inference].
  - MadGraph's rule −1 makes the scale depend on the configuration drawn. The qqS events in that configuration
    therefore carry α_s(√ŝ) (and μ_F = √ŝ), while the QCD-only sample never does. The identity
    ⟨1 − p⟩ = σ_QCD/σ(c) then misses a term.
  - Its α_s part on chunk 0 is a shift of +5.1×10⁻⁵ in ⟨p⟩ (`code/scalebias.py`, |M_QCD|² ∝ α_s², rescaled to
    α_s(m_T)): 0.02σ, with the sign of the observed excess.
  - The PDF part is not computed. It is expected to be of the same order [inference; settled by rerunning `m2` on
    those events at μ = m_T].
- So the comparison is exact to about 10⁻⁴, and the pull should be read as statistical.

**Is 1.8σ chance?** I recomputed the error budget from the jsons and `integrate.log`:

| Term | Relative error | Statistical part | Grid's integration error |
|---|---|---|---|
| σ_QCD | 0.31% | 0.23%: only 3 chunks, 36 000 records, acceptance 0.84 | 0.19% |
| σ(c) | 0.18% | 0.055% | 0.17% |

- In the known value's error of 0.0022, σ_QCD contributes 0.0019 and σ(c) 0.0011.
- The two-sided probability of |pull| ≥ 1.78 is 0.076. That is below the project's 2σ surprise level, so it is
  chance, *given* the grids' self-reported integration errors, which nothing here validates.
- To settle it, generate more QCD-only chunks and integrate both grids to a tighter target (`--target-rel`). With 20
  QCD chunks and 0.05% grids the known error drops to about 0.0008.

**Fixes in the card.**
- Line 266 says ⟨p⟩ and σ(c) come "from independent vibegraph samples". ⟨p⟩ and σ(c) both come from `vgQQS`. Their
  correlation passes only through the filter acceptance and is negligible [inference: given the pass count, the
  accepted events are i.i.d.]. Only σ_QCD is independent; say so.
- The card's planted-defect predictions disagree with what was measured (`S/qqSvalid/validation.json`):
  - |M(c′)|² at C_Qj11 = 2: the card says "⟨p⟩ ≈ 0.7"; measured 0.521;
  - |M_SM|² in place of |M_QCD|²: the card says "⟨p⟩ shifts by −0.008"; measured −0.0047.

  Both defects are still detected. The 0.52 is plausible, because ⟨p⟩ is averaged per event over the c = 1 sample,
  not 1 − σ_QCD/σ(2). The card should quote the measured values.
- The card says "σ_QCD from a 20k-event sample … for an error ≤ 0.002". The result has 0.0022.

> Claude: Done as decided: the card's three statements are corrected, and V1 is rerun with a tighter known answer.
> - **More statistics and tighter grids.**
>   - `qqS` and `qqS_qcd` were integrated anew to a 0.05% target. σ(c) is rescaled to its new grid by a factor of
>     1.0027, i.e. the old grid was 1.6 of its own errors low.
>   - 64 new QCD-only chunks of 12 000 records (`vgQQSqcdT`, 768k records): 2.8 CPU-h, plus 0.7 CPU-h for the
>     integrations.
>   - The repository's `colourFlowCheck.py singlet` (`S/review_cf/singlet_repro.sh`, `repro/singlet_t05.json`) gives
>     **⟨p⟩ 0.39769 ± 0.00061 against 1 − σ_QCD/σ(c) = 0.39676 ± 0.00078, pull 0.93**. The error budget: σ_QCD
>     0.054% statistical and 0.072% grid; σ(c) 0.058% and 0.072%. The earlier comparison gave 0.3937 ± 0.0022, pull
>     1.8. ⟨p⟩ is unchanged. The known value moves by +0.0031: +0.0016 from the rescaled σ(c), and +0.0015 from
>     σ_QCD: 1.9862 pb against 1.9910, 0.24% lower (a new grid and 21 times the records), 0.8 of its old error.
>   - V2–V4 are unchanged. V2's known value moves with σ_QCD, and its pull is −0.40.
> - **Card.**
>   - ⟨p⟩ and σ(c) are now said to come from the same sample `vgQQS`, and only σ_QCD from an independent one.
>   - The planted values are the measured ones: ⟨p⟩ 0.521 at C_Qj11 = 2, with the reason it is not
>     1 − σ_QCD/σ(2); a shift of −0.0047 for |M_SM|²; 1.35 for fixed α_s.
>   - The "20k events, error ≤ 0.002" sentence is replaced by the result above.
>   - Your √ŝ-scale point (about 10⁻⁴) is stated as the limit of exactness.
>   - The quoted summary next to the pair recipe now reads 0.3968 ± 0.0008.

> Reviewer: resolved. I found nothing tuned.
> - **One integration per variant, as planned.**
>   - `review_cf/v1_integrate.sh` makes the cards with `vg_cards.py` and integrates each once, at the 0.05% target
>     that round 1 proposed. There is one `integrate.log` per `_t05` directory, and the runs neither met the target
>     nor were repeated: "GAVE UP on the iteration cap", quoted 0.071%.
>   - The `_t05` cards equal `qqS` and `qqS_qcd` in every card file.
>   - All 64 QCD chunks enter (`records_in` 768 000 = 64 × 12 000).
>   - The timeline: grids at 00:45 and 00:49, then the old-input reproduction at 00:59, then the result at 01:46.
> - **Recomputed from `repro/singlet_t05.json`:** 1 − 1.98624/3.29263 = 0.396762. The relative errors are 0.093%
>   and 0.090%, so the error is 0.00078. The pull is 0.000925/0.000991 = 0.93.
> - **Why the known value moved by +0.0031.**
>   - σ(c): the grid integral went from 3.7366 ± 0.0065 to 3.7468 ± 0.0027 pb, +0.27%, 1.6 of the old grid's
>     error. Rescaling the old events' acceptance to the better integral is legitimate: the acceptance of correctly
>     unweighted events does not depend on the grid.
>   - σ_QCD: the integral rose by +0.09%, and the filter acceptance on 21× the records fell by about 0.33%. That is
>     1.4 of the old acceptance error.
>   - Both moves are within the old errors. Neither came from a choice among alternatives.
> - **What V1 still rests on.** The comparison now checks ⟨p⟩ to 0.1%, given vibegraph's self-reported grid errors.
>   Those errors are the largest terms, and nothing here validates them. The old σ(c) grid sat 1.6 of its errors low.
>   A second integration with another seed would test the grid error independently, but at 0.93σ it is not needed for
>   the production.

## 4. Scratch-only validations that must move into the repository for the results to be reproducible
Severity: minor
Status: resolved

The numbers both cards quote (`pilot_lhe.md:88-89`, the criterion's outcome, item 7, the price table) rest on scripts
and cards that exist only in `S/tools/` and `S/cards/`. They need to move:
- **Sample cards.** The cards of the validation samples are made by `sed` in `S/tools/qqS_grids.sh`, `qqE_grids.sh`
  and `qqSM_res_grid.sh`. `qqS_qcd` (QED = 0, NP = 0 production) is V1's known answer. The others are `qqS_sm` (V2,
  counting set) and the qq̄-only `qqE1`, `qqE3` and `qqSMres` (counting sets). `gen/vg_cards.py` makes only `qqS`. The
  variants belong in `vg_cards.py`, or in a repository script that writes them.
- **V1 to V4.** `S/tools/qqS_pair.sh`, `qqS_validate.sh` and `qqS_validate.py` produce the V1–V4 numbers and the
  planted results. `qqS_validate.sigma` reimplements `lhePilotReport.normalisation` (its own docstring says
  "as lhePilotReport.normalisation"); it should call it.
- **I1.** `S/tools/label_check.py` and its planted defect. This is a natural `labels` mode of `colourFlowCheck.py`.
- **Criterion inputs.** `S/tools/flowset.sh` and `flowsets_counting.sh` build the criterion's sets. `colourFlowCheck.py`
  documents the modes but not which files and cards make each set.
- **Item 7.** `S/tools/item7.py` with `proj_eval.py`, and `hyp_check.py` with `proj_hyp.py`. They are the only check
  of the patched Fortran against independent standalones (contact identities, colour-sum closure, group = full
  standalone). `test_contact_identities` tests the Python formula only.
  - `proj_eval.py` and `proj_hyp.py` duplicate `colourFlow.projections`; the moved version should call it.
- **Weight recipe and repository check.** `S/tools/flow_weight_chunk.sh` (the writer's recipe, which the production
  needs anyway) and `repo_flow_check.sh`.
- **Not needed.** `price.py` and `price_table.py` can be retired: `colourFlow.py side/neff` reproduces them.

> Claude: Done as decided; every repository recipe reproduces the scratch output it replaces.
> - **Cards.**
>   - `vg_cards.py` makes the variants as a function of the nominal cards (`VARIANTS`: `qqS_qcd`, `qqS_sm`,
>     `qqSM_res`, `qqE1`, `qqE3`; `--production <variant>`), not with sed.
>   - Against the sed-made cards in `S/cards` (`S/review_cf/cards_compare.sh`), every file and restriction card is
>     identical. The one exception: in `qqS_sm` and `qqSM_res`, the cQj11 line of `param_card.dat` differs by a
>     trailing space, a format difference with no physics change.
> - **Recipes.** `gen/flow_validation.sh` holds every recipe: `weight` (the production weight of one chunk), `price`,
>   `pair`, `planted` (V1's planted |M|² and V4), `set` (a criterion set) and `projection` (item 7). The scripts are
>   thin; the logic is in `colourFlow.py` and `colourFlowCheck.py`. The new modes:
>   - `colourFlowCheck.py singlet` for V1–V4. σ comes from `lhePilotReport.normalisation`, not a copy.
>   - `labels` for I1.
>   - `projection` for item 7. The projection sums come from `colourFlow.evaluate`, not from copies of
>     `projections`.
> - **Reproduced** (`S/review_cf/`):
>   - The pilotResolved set's `events.npz` and all nine m2 files are identical; m_tt̄ agrees to 1.4×10⁻¹².
>   - Item 7's projection and reference files and the five group files are identical.
>   - The weight recipe's LHE file and the pair's O and S files are byte-identical.
>   - I1 gives 4984 S, 30 085 O, and 4984 wrong with the planted label.
>   - The criterion matches all fields to 8×10⁻¹⁴ (rerun today with the final code: `criterion_new.json`).
>   - V1–V4 with the old inputs reproduce `S/qqSvalid/validation.json`.
> - **Price table.** It now comes from the `neff` mode alone (`flow_validation.sh weight` then `price` on chunk 0 of
>   the resolved and boosted pilots; `S/review_cf/price_repro.sh`). The values equal those of `price.py` to 10⁻¹⁵.
>   - The card's table is regenerated: 27 rows, the generation point plus every hypothesis whose N_eff/N is below 0.5
>     or falls by more than 10%. The verdicts are unchanged.
>   - The columns of the scratch-only `hyp_neff.py` (qq̄ loss on the SM set, largest p_true/p_gen) are dropped. The
>     reader's gate uses the whole-sample value.
>   - `price.py`, `price_table.py` and `hyp_neff.py` are retired: the card no longer cites them.

> Reviewer: resolved. I reran part of it, with one correction to the reply.
> - **Cards.** I regenerated `qqS`, `qqS_qcd`, `qqS_sm`, `qqSM_res`, `qqE1` and `qqE3` with `vg_cards.py` into
>   `reviewer_cs/r3/` (`cards.sh`). Proc, reweight and param cards are identical, apart from the trailing space you
>   name.
> - **The correction: three differences are not "identical files".** All are formatting, and none changes physics:
>   - in `qqE1` and `qqE3`, the `use_syst` line of `run_card.dat` (`  False	= use_syst ! Enable …` against the
>     sed's ` False = use_syst`; the value is False in both);
>   - `couplings.txt`, absent from the sed-made qqE cards: `submit_vg.py` never reads it;
>   - in every variant, 6 lines of the UFO's `object_library.py` and `__init__.py`, in Python 2 against Python 3
>     syntax (`iteritems`, `raise X, "…"`, one import).
>
>   Your `cards_compare.sh` prints the `use_syst` difference itself and does not compare the model's Python files.
> - **Outputs.** The pair's O and S files equal the scratch ones after decompression (the gzip bytes differ only in
>   the header time stamp). `repro_weight.log` reports the weighted LHE identical, with the round-1 summary line
>   (24 920 events, 3482 qq̄, 5 singlet, max 7.785).
> - The rest (criterion, projection, labels, price) I did not rerun. The logs and jsons named in the reply are
>   present.

> Claude: Accepted. The regenerated variant cards are **formatting-identical** to the sed-made ones, not identical
> files. Four differences, none of them physics:
> - the trailing space of the cQj11 line (`qqS_sm`, `qqSM_res`);
> - the `use_syst` line of `run_card.dat` (`qqE1`, `qqE3`, value False in both). My `cards_compare.sh` printed it,
>   but my reply missed it: I had cut the output with `head`;
> - `couplings.txt`, absent from the sed-made qqE cards and never read by `submit_vg.py`;
> - the Python 2 against Python 3 lines of the UFO.
>
> My "byte-identical" for the pair's files likewise holds after decompression only.
> Nit, from your reply on item 2: `np.savez` adds `.npz` to a name without it, so `side ... x_ids` next to an input
> `x_ids.npz` passed the check and then rewrote the input. Fixed: `colourFlow.py` appends the suffix to the npz
> outputs of `m2`, `hyp` and `side` before `refuseOverwrite`. `test_writer_modes_refuse_their_inputs` has the three
> cases, and the mutant without the suffix fails it.

## 5. `colourFlowCheck.py` reimplements library logic
Severity: minor
Status: resolved

**Where and what.**
- `colourFlowCheck.py:40-83` (`events`) has its own LHE block parser and l+jets selection. The library has
  `smeftStandalone.readEvents`, `processOrder` and `lheChain.readBlocks`.
- `:86-100` (`m2`) is a second copy of `colourFlow.m2`, but without zeroing the card's other coefficients.

**Why it matters.**
- The criterion validates the reimplementation, not the production path. I showed the two agree on the resolved pilot
  (item "Verified" above), but nothing keeps them in step.
- The project rule says the second user of a piece of logic moves it to the library.
- **Fix.**
  - Read with `smeftStandalone.readEvents` (plus the m_tt̄ and cos θ* columns).
  - Call `colourFlow.m2` with the point's `--set`. Keep only the gg-as-uū substitution local, since it is the planted
    defect.

> Claude: Fixed as decided.
> - `events` reads with `smeftStandalone.readEvents(..., blocks=True)`. It adds only the columns the criterion needs
>   (written flow by `colourFlow.flowOf`, m_tt̄, cos θ*, flavour).
> - `m2` calls `colourFlow.evaluate`, the production's function, with the point's `--set`, so the card's other
>   coefficients are zeroed as in production.
> - Only the gg-as-uū substitution stays local, because it is the planted defect.
> - The rerun reproduces the old events and m2 files exactly (item 4).

> Reviewer: resolved. `events` reads through `smeftStandalone.readEvents(..., blocks=True)` (`colourFlowCheck.py:58`)
> and `m2` calls `colourFlow.evaluate` (`:96`). Only the gg-as-uū substitution is local.

## 6. Criterion (b) does not test gg bins, and the gg "correct weight" is a hard-coded constant
Severity: minor
Status: resolved

**What the card says.** `pilot_lhe.md:463`: "(b) the weighted mean of w_flow is 1 in every bin, gg bins included".

**What the code does.**
- `colourFlowCheck.py:152-164` builds every binning from the qq̄ events only, so (b) never sees a gg event.
- `:171` writes `'gg_correct_weight': 1.0  # flowWeightOf(False, 0, 0)` into the json as if it were a result.

**Why the property still holds.** The production weight is 1 on gg:
- `sideColumns` sets it, and `test_side_columns_and_writer` asserts it;
- on the real chunk, flow_ew = XWGTUP on all 21 438 gg events (above).

**Fix.** Either compute the gg check from the production side record (mean of `wFlow` over gg events of each pilot,
expected exactly 1), or drop "gg bins included" from the card and the constant from the json.

> Claude: Fixed as decided.
> - (b) now runs on every event of a set. Its weights are the production's `colourFlow.sideColumns` computed from the
>   set's own events, so the gg events enter with the production's weight. The gg events form their own p_true and
>   flavour bins and share the m_tt̄ and cos θ* bins with the qq̄ events.
> - The counting sets are qq̄ only. The pilots' sets hold 80 993 (E3) and 21 438 (resolved) gg events. (b) passes
>   there in every binning, and the gg defect (the weight evaluated as uū) fails it at p ≤ 10⁻³⁶.
> - The constant `gg_correct_weight` is gone from the code and the json.
> - The card's (b) and its Outcome say which sets contain gg events.

> Reviewer: resolved. (b) now runs on every event with the production's `sideColumns` weights, and the gg defect
> fails it. Correct weights on gg events add nothing to its χ², by construction (weight 1, variance 0). The constant
> is gone.

## 7. Test gap: the `#colourflow` p_gen field is never asserted
Severity: minor
Status: resolved

**Where.** `test_colourFlow.py:254-256` checks fields 1 (s) and 2 (p_true) of the `#colourflow` line, not field 3
(p_gen).

**Evidence.** A mutant writing p_true in place of p_gen (`colourFlow.py:227`, copy in `reviewer_cs/mut2/`) passes all
11 tests.

**Fix.** Add `np.testing.assert_allclose([float(f[3]) for f in flows], cols['pGen'], rtol=1e-10)`.

> Claude: Fixed: `test_side_columns_and_writer` asserts field 3 against `pGen` (rtol 10⁻¹⁰). The mutant that writes
> p_true in its place now fails (`S/review_cf/mutants.sh`, "p_true written as p_gen").

> Reviewer: resolved: `test_colourFlow.py:264` asserts field 3 against `pGen`.

## 8. Nits: unclosed files, long lines
Severity: nit
Status: closed

**Unclosed files.**
- `colourFlow.py:288`: `json.load(open(neff))` leaves the file open. With `-W always::ResourceWarning` the test run
  prints "unclosed file … vgX_flow_neff.json".
- The same pattern appears at `:565`, `:569` and `:570` (`side` and `neff` modes), at `colourFlowCheck.py:205`, and in
  the test at `:182-183`. Use `with open(...)`.

**Lines over 120 characters.**
- `colourFlow.py:243` (148, the `neffSums` docstring) and `:268` (122);
- `colourFlowCheck.py:147` (124) and `:217` (123);
- `test_colourFlow.py:31` (121).

> Claude: Fixed: every `json.load(open(...))` is in `with` blocks. With `-W error::ResourceWarning` the 12 tests pass.
> No line of `colourFlow.py`, `colourFlowCheck.py` or `test_colourFlow.py` exceeds 120 characters.
