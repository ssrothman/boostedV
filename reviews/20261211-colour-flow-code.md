# Substance review: colour-flow code (O/S pair and flow-correction weight)

Scope (all uncommitted in the worktree): `analysis/studies/vpol/colourFlow.py`, `colourFlowCheck.py`,
`gen/flow_standalones.sh`, `gen/patch_projection.py`, `analysis/tests/test_colourFlow.py`, the README line, and the
two cards of `planning/shower_production/pilot_lhe.md` they implement. Scratch S = `/uscms_data/d3/srothman/vpolgen/
scratch_claude/prod_lhe`; my checks are in `/uscms_data/d3/srothman/vpolgen/scratch_claude/reviewer_cs/` (`code/`).

**Verdict: nothing blocking or major. 7 minor items and 1 nit. The code implements both cards, and its outputs are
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
Status: open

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

## 2. `weight` and `pair` destroy their input when an output path equals it
Severity: minor
Status: open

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

## 3. V1 (⟨p⟩ 0.3977 ± 0.0006 against 0.3937 ± 0.0022, pull 1.8): exact up to 5×10⁻⁵, the pull is chance, and the card's wording and planted-defect predictions need fixing
Severity: minor
Status: open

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

## 4. Scratch-only validations that must move into the repository for the results to be reproducible
Severity: minor
Status: open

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

## 5. `colourFlowCheck.py` reimplements library logic
Severity: minor
Status: open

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

## 6. Criterion (b) does not test gg bins, and the gg "correct weight" is a hard-coded constant
Severity: minor
Status: open

**What the card says.** `pilot_lhe.md:463`: "(b) the weighted mean of w_flow is 1 in every bin, gg bins included".

**What the code does.**
- `colourFlowCheck.py:152-164` builds every binning from the qq̄ events only, so (b) never sees a gg event.
- `:171` writes `'gg_correct_weight': 1.0  # flowWeightOf(False, 0, 0)` into the json as if it were a result.

**Why the property still holds.** The production weight is 1 on gg:
- `sideColumns` sets it, and `test_side_columns_and_writer` asserts it;
- on the real chunk, flow_ew = XWGTUP on all 21 438 gg events (above).

**Fix.** Either compute the gg check from the production side record (mean of `wFlow` over gg events of each pilot,
expected exactly 1), or drop "gg bins included" from the card and the constant from the json.

## 7. Test gap: the `#colourflow` p_gen field is never asserted
Severity: minor
Status: open

**Where.** `test_colourFlow.py:254-256` checks fields 1 (s) and 2 (p_true) of the `#colourflow` line, not field 3
(p_gen).

**Evidence.** A mutant writing p_true in place of p_gen (`colourFlow.py:227`, copy in `reviewer_cs/mut2/`) passes all
11 tests.

**Fix.** Add `np.testing.assert_allclose([float(f[3]) for f in flows], cols['pGen'], rtol=1e-10)`.

## 8. Nits: unclosed files, long lines
Severity: nit
Status: open

**Unclosed files.**
- `colourFlow.py:288`: `json.load(open(neff))` leaves the file open. With `-W always::ResourceWarning` the test run
  prints "unclosed file … vgX_flow_neff.json".
- The same pattern appears at `:565`, `:569` and `:570` (`side` and `neff` modes), at `colourFlowCheck.py:205`, and in
  the test at `:182-183`. Use `with open(...)`.

**Lines over 120 characters.**
- `colourFlow.py:243` (148, the `neffSums` docstring) and `:268` (122);
- `colourFlowCheck.py:147` (124) and `:217` (123);
- `test_colourFlow.py:31` (121).
