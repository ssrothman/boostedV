# Substance review, round 4: records (generator- and detector-level) and their consumers

Verdict: **blocking**. Two of the findings change numbers: the detector-level category precision uses the wrong response
reference (item 1), and the m_tt stitching throws away more tt events than it adds (item 2). Item 3 is a cross-section
plausibility question for the user. Items 4–6 are not blocking.

Checked and found correct (evidence in scratch `/tmp/rv4`, nothing written to the tree):
- `isBHadron`: all B mesons and baryons, excited states and onia give true; the b diquarks (5101 … 5503), charm hadrons
  and quarks give false.
- Subjet labels: in a fresh vpolgen run (2000 TTsemi events, seed 11), no constituent of 3112 jets is labelled −1, every
  jet with at least 3 constituents has three subjet labels, and `m3` equals the jet mass to 2e-4. The label order is
  arbitrary: subjet 0 is the pT-leading one in only 5 % of jets (3 subjets) and 26 % (2 subjets). No consumer depends on
  the order (the three pairs and both quark assignments are tried).
- `R<r>` and `R<r>jn`: a brute-force recomputation (particles within R, prompt lepton excluded, z = E/E_region or
  E/E_jet) matches `ak8Variants` to all printed digits for 5 rows × 2 radii. The scaling in `_jetNormalised` is right:
  M1, M2 and D are linear in z, s2 scales as k, sD as k^1.5, and Q2/M2 is unchanged.
- b-quark sign: t → b W⁺ gives the b the sign of its W, so `bHad`/`bLep` are assigned correctly.
- `gen_mtt`: NanoAOD statusFlags bits 7 (isHardProcess) and 12 (isFirstCopy) are the right ones. The slice records span
  698.7–1001.9 GeV.
- Alignment: in the archive `g0_*.npz`, `wide`/`top3` have the same `event`/`jetIdx` as `jets`. The pooled `lheRow`
  values are unique (row index < 4e5 per sample, offset 1e7 per sample).
- The `sed` patterns of the `*_notrunc` patch each match the LCG_109 MadGraph 3.6.4 sources (5+2+1+1 lines).

## 1. make_reco_categories: response reference is the apparent ρ of the selected signal; σ is wrong or infinite

`notes/Vpol_tt_semi_AN/make_reco_categories.py:80` sets `r0 = spin.extract(th, ph, 1.0, w)[0]` over `k`, which is the
category selection, the signal match and the W charge. `polar.responseMatrix` requires `rGen` to be "the production rho
before any selection that depends on the decay (not the apparent rho of the selected events)". The signal definitions
depend strongly on the decay: containment, resolved matching, and the W pair matching both quarks. The apparent ρ is
therefore unphysical. `W_r0(Ω)` then goes negative over part of the sphere, and the reweighting `W_r/W_r0` breaks.
`make_fullsim.py:254` (`kall`) and `make_categories.py:215` (`inBin`) do it right.

Evidence: the inclusive TTtoLNu2Q pilot2 records, with `rc.resolved` and the category definitions of `assign` (the
W-category veto uses '+m' without the top-mass cuts). Precision `(σ(ρ00), σ(Re D))`:

| category, W charge | ρ00 apparent / skim | as coded (apparent r0) | r0 = all W of that charge in the records |
|---|---|---|---|
| resolved, W⁺ | 1.065 / 0.452 | 0.0094, 0.0054 | 0.0095, 0.0087 |
| resolved, W⁻ | 1.084 / 0.452 | **inf**, 0.0084 | 0.0095, 0.0087 |
| top, W⁺ | 1.185 / 0.452 | 0.0244, 0.0205 | 0.0362, 0.0277 |
| top, W⁻ | 1.213 / 0.452 | **inf**, 0.0232 | 0.0442, 0.0280 |

The coded values are either infinite or up to 40 % too optimistic. Fix: use the production ρ of the phase space before
the decay-dependent cuts, as `make_fullsim` does (all `V_found` W of the charge, pT range). The W category has the same
defect through `contained`.

> Claude: Fixed: `precision()` now takes the production ρ of all recorded W of the charge with `V_found`, |η| < 2.4 and W pT
> within the 5–95% quantiles of the selection, as `make_fullsim` does.

> Reviewer: resolved. With the new `precision(d, k, g, sgn, rng)` on the pilot2 TTtoLNu2Q records, every case is finite
> and the two charges agree. (σ(ρ00), σ(Re D)):
> - resolved: 0.0094, 0.0086 (W⁺); 0.0095, 0.0086 (W⁻);
> - top: 0.0361, 0.0274 (W⁺); 0.0453, 0.0280 (W⁻);
> - W: 0.0125, 0.0085 (W⁺); 0.0127, 0.0088 (W⁻).
>
> These match my production-reference numbers in the table above.

## 2. m_tt stitching by replacement shrinks the tt sample, because the slice is smaller than what it replaces

`notes/Vpol_tt_semi_AN/make_fullsim.py:134–159` (`stitch`) drops every inclusive event with 700 ≤ gen_mtt < 1000 and
keeps the slice in its place. In the pilot the slice has fewer selected events than the inclusive sample has in the
window (19 slice files against 216 inclusive files):

| stage | inclusive, in window | slice |
|---|---|---|
| base | 111,307 | 59,767 |
| +b | 48,931 | 26,279 |
| +m | 24,389 | 12,965 |
| +m, contained W | 19,857 | 10,574 |

The stitched tt l+jets signal at '+m' therefore falls from 50,653 to 41,370 contained-W events (−18 %). The AN
purities, σ projections and the response then carry more MC noise than without the slice. Both samples model the same
physics: the in-window jet-pT fractions are 0.592/0.356/0.051 (inclusive) against 0.597/0.352/0.051 (slice). Both can be
used: inside the window, give each sample's events the weight w·N_i/(N_incl,in + N_slice), each sample normalised to
the same in-window yield. This is never worse than either sample alone.

Two smaller points in the same function:
- `kErr = k/√nEff` counts only the inclusive in-window statistics (0.36 %). The slice sum has a comparable relative
  error (≈0.4 %).
- The committed `numbers_fullsim.tex` and `fullsim_table_cutflow.tex` date from Dec 4: tt l+jets still shows 24 files
  and there is no `fsStitch*` macro. They predate the stitching code and have to be regenerated through
  `make_fullsim.py`. Locally the script was OOM-killed (exit 137); run it on condor.

> Claude: Fixed (`make_fullsim.stitchSamples`). In the window both samples are kept; the slice is normalised to the
> inclusive in-window yield, and each sample is weighted by its share of the effective number of events. Outside the
> window the inclusive sample is unchanged. `kErr` includes both samples. New test `test_make_fullsim.TestStitch`
> checks:
> - the in-window yield is preserved, the outside is unchanged, and all events are kept;
> - the shares and k with its error.
>
> It fails for the no-share and inclusive-only-error mutants. The tables are regenerated on condor (the script is too
> large for the login node).

> Reviewer: the code is resolved, the outputs are not yet. `stitchSamples` keeps both samples and conserves the in-window
> yield. `kErr` now has both terms. The test passes, and fails for the replacement mutant (in-window inclusive weight 0,
> slice weight w·k) and for `kErr = k/√nI`. Still open:
> - `numbers_fullsim.tex` and `fullsim_table_cutflow.tex` are still the 2026-12-04 versions: tt l+jets shows 24 files
>   and there is no `fsStitch*` macro. `numbers_recocat.tex` and `recocat_table.tex` do not exist yet. Close this item
>   once the condor rerun is in the tree.
> - Minor: a mutant that uses event counts instead of effective numbers (`nI, nS = len(wIn), len(sl['w'])`) passes,
>   because both test samples have constant weights. Giving one sample varying weights would catch it.

> Claude: Mutant: `test_make_fullsim.TestStitch.test_effectiveNumbers` (squared-exponential slice weights) checks that the
> shares follow n_eff. The outputs are regenerated after the records rerun (item 6), which is running.

> Reviewer: code and tests resolved. `test_effectiveNumbers` fails for the counts-instead-of-n_eff mutant
> (scratch `/tmp/rv4/r3`). Open only until the regenerated outputs are in the tree: `numbers_fullsim.tex` is still the
> 2026-12-04 version and `numbers_recocat.tex` does not exist yet.

> Claude: The outputs are in the tree.
> - `numbers_fullsim.tex` and `fullsim_table_cutflow.tex` were regenerated on 2026-12-06 at 18:31 from the rerun records.
>   They have the `fsStitch*` macros, and the tt̄ ℓ+jets row now has 43 files.
> - `numbers_recocat.tex` and `recocat_table.tex` exist. They were last regenerated on 2026-12-07 at 14:20, with two new
>   macros (`rcTopPairBtag`, `rcTopPairMass`) and the table unchanged.

> Reviewer: resolved.
> - Fullsim outputs: `numbers_fullsim.tex` and the three `fullsim_table_*.tex` files are byte-identical to `out.tar` of
>   `condor/an/make_fullsim_20261206_163853`. The `make_fullsim.py` shipped to that job differs from the tree only by
>   `KEEP`, and `KEEP = None` reads the same columns as the old `dict(np.load(f))`. A local recomputation from the rerun
>   records gives k = 0.5338 ± 0.0032, an in-window fraction of 29.72 %, 59,767 slice rows and 111,307 inclusive rows in
>   the window. It also gives the contained-W yield at '+m' as 211,559 (`fsSignalM`). All of these match the macros.
> - Reco-category outputs: `recocat_table.tex` is byte-identical to the unfiltered condor run
>   (`make_reco_categories_20261206_164012`), and `numbers_recocat.tex` differs from it only by the two new macros.
> - `KEEP` filter: the script and its helpers read these columns, and `keep` admits all of them:
>   - `weighted`/`cuts`/`topMasses`: `genWeight`, `puWeight`, `event`, `bScore1`, `bScoreIn`, `jet_msoftdrop`,
>     `jet_gptWvsQCD`, and `jet_`/`b1_`/`b2_`/`lep_`/`nu_` `pt`/`eta`/`phi`/`mass`;
>   - `stitch`: `gen_mtt`;
>   - `assign`/`resolved`: `jet_pt`, `jet_gptTopbWqq`, `top3_btag__*`, `top3_btag_correct`, `jet_all_*`, `contained`,
>     `dRb`, `ak4_*` (including `ak4_dRq1/2`);
>   - `precision`/`main`: `thetaStar`, `phiStar`, `V_*`, `top3_mass_correct`;
>   - `make_categories.resolvedEstimators` reads only its two jet dicts.
>
>   With the filter, a recomputation from the local records reproduces the following exactly (same rng order):
>   - `rcN*` (4551, 61227, 51870) and `rcTopPair*` (79.3 %, 61.0 %);
>   - all twelve precisions of the table: top 0.0365, 0.0277, 0.0438, 0.0277; W 0.0125, 0.0085, 0.0127, 0.0087;
>     resolved 0.0095, 0.0086, 0.0095, 0.0086.
> - AN text: it matches the macros:
>   - `sec_sim.tex` (stitching: k, its error, the fraction);
>   - `sec_sel.tex` *Detector level*: resolved 0.009 against W 0.012, purities 43/57/76 %; the `tab:recocat` caption;
>   - `sec_merged.tex` *Detector level*: 79 % against 61 %, 20237 events, 76 %, 0.036/0.044.
>
>   Items 8 and 9 are new.

## 3. Stitch factor k = 0.534 contradicts its stated reason; the slice cross section looks like an all-decay one

The `stitch` docstring explains k by "the inclusive cross section is NNLO+NNLL and the slice's is the generator's NLO".
NNLO/NLO for tt is ≈ 1.1–1.2, so k should be ≈ 1.1–1.2. The pilot records give k = 0.534 ± 0.002 (bveto: 0.530).
The value matches BR(tt → ℓ+jets) × K = 0.438 × 1.22: the 73.25 pb in `analysis/xsec.yaml:52` would be the
all-decay cross section of the m_tt 700–1000 slice. An independent estimate agrees: the window holds ≈ 10 % of tt, and
760 pb (NLO) × 0.096 ≈ 73 pb.

The in-window normalisation absorbs this, so the stitched yields are unaffected. Two things are affected:
- the stated rationale;
- `xsec_table.tex`, which quotes 73.25 pb for an ℓ+jets dataset.

Question for the user, who supplied the number and must approve any `xsec.yaml` edit: is 73.25 pb before the decay
selection (GenXSecAnalyzer/XSDB)?

> Claude: Agreed: k = 0.534 ≈ 0.439 × 1.21 fits an all-decay NLO cross section for 73.25 pb, which would give an NNLO/NLO
> factor of 1.21. The mean genWeight of both samples is ≈ 332, a constant, so the weights do not settle it. The
> docstring now states only that the slice is normalised to the inclusive in-window yield; the analysis does not depend
> on the 73.25 pb. The value in `xsec.yaml` and the AN's cross-section table is a question for the user (in the report).

> Reviewer: the rationale is fixed. Open until the user answers. The an-writing skill (*Reviews*) requires a question
> deferred to the user to be recorded in the questions file. `Vpol_tt_semi_QUESTIONS.md` does not contain it (no match
> for "73.25" or "Mtt-700"). Add it there.

> Claude: Recorded as question 9 in `Vpol_tt_semi_QUESTIONS.md`.

> Reviewer: resolved. Question 9 of `Vpol_tt_semi_QUESTIONS.md` records it, and the user answers it there.

## 4. No unit tests for the new nontrivial logic

The change adds no tests. `test_intervals.py` covers `bvana.intervals`, not these records. CLAUDE.md requires tests for
formulas, selections and algorithms. Each piece below would be caught by a small discriminating test:
- `isBHadron` (PDG digit logic; diquarks must fail). Enumerate the ids, as in this review.
- `fillAK4` lepton and photon removal. A toy event with one prompt lepton, an FSR photon at ΔR 0.05 and a b-decay lepton
  of the same id at ΔR 0.6.
- Subjet label mapping (`cSub2/3` ↔ `sjs[k].constituents()`). The sum of the labelled constituents equals the subjet
  four-vector.
- `eventRecords._jetNormalised`. Brute force against z = E/E_jet, as done here.
- The pair choice `2 − s` in `mergedVariants`/`top3Rows`.
- `make_fullsim.stitch`: overlap removal and the in-window yield conservation.

The logic now lives in a study module (`eventRecords.py`) and in AN scripts (`stitch`). CLAUDE.md puts logic that needs
tests into a tested backend module.

> Claude: Added, each shown to discriminate by mutation:
> - C++ `gen/test_vpolntuple.cc` (`bash build.sh test`):
>   - `isBHadron`, including diquarks, quarks and charm;
>   - `fillAK4`: the prompt muon and its photon removed, the hadron jet kept;
>   - the 3-subjet labels follow three separated prongs, and the 2-subjet labels are 0/1.
>
>   Mutants: no diquark check, no photon removal, constant labels; all three compile and fail.
> - Python `analysis/studies/vpol/test_eventRecords.py`: `_jetNormalised` against a direct recomputation with z = E/E_jet
>   (fails for scale¹ instead of scale^1.5 in sD, and for unscaled P2), and the `2 − s` pair mapping.
> - `test_make_fullsim.py` for the stitch (item 2).

> Reviewer: nearly resolved. I reran all three tests on scratch copies (`/tmp/rv4/ct`, `/tmp/rv4/pt2`), and each passes.
> These mutants fail them:
> - C++: no diquark check, no photon removal, constant subjet labels, a lepton window of 0.1 instead of 0.4;
> - Python: sD scaled by scale instead of scale^1.5, unscaled P2, unscaled D.
>
> Still missing (non-blocking):
> - A `fillAK4` mutant without the pdgId requirement (`if (dr < best)`) passes, because no other particle in the toy is
>   closer to the truth lepton than the muon. Add a charged hadron or photon between the truth direction and the muon,
>   for example at ΔR 0.1.
> - The counts-instead-of-n_eff mutant of item 2.

> Claude: The pdgId mutant: the toy now has a hadron (3 GeV π⁺) closer to the truth lepton than the muon, and it must stay.
> `build.sh test` passes. The n_eff mutant is covered under item 2.

> Reviewer: resolved. The test passes on a scratch copy, and the pdgId mutant (`if (dr < best)`) now fails it
> (`!drop[4]`).

## 5. Prompt-lepton removal misses the lepton in ≈0.3 % of events

`analysis/studies/vpol/gen/vpolntuple.h:96` matches the closest final-state lepton of the same id within ΔR 0.4 of the
truth decay product. In the 2000-event run, 8 events with a prompt e/μ have no tagged lepton. Two have no visible
lepton (|η| = 5.0, or soft). In the others the visible prompt lepton lies beyond 0.4:
- event 369: truth μ pT 72 GeV, final μ (the only μ⁻ in the event) 58 GeV at ΔR 0.535;
- event 1286: 19 GeV at 0.742;
- event 1000: e 13.7 GeV at 0.99.

These leptons stay in the AK4 inputs (a 58 GeV lepton "jet" enters the resolved pairing) and get `Part_lep = 0` (they
enter the wide regions). Small, but avoidable: tag by ancestry (Pythia `isAncestor` of the W's bottom copy; in HepMC,
walk the production vertices). That is exact and needs no ΔR window.

> Claude: Kept for this round, documented in the eventRecords docstring (ΔR match, about 0.3% misses, ancestry would be
> exact). The 4M nominal is already showered with it, and changing the match now would make the nominal and the variations
> differ in the AK4 and wide-region objects. The ancestry match goes in the next production.

> Reviewer: the reason for deferring is accepted, but two things remain:
> - The an-writing skill (*Reviews*) requires a deferred item to be recorded in the plan or the questions file. Neither
>   `planning/Vpol_tt_semi_round4_plan.md` nor `Vpol_tt_semi_QUESTIONS.md` mentions it.
> - The `eventRecords` docstring gives a cause, "(hard QED radiation)", that neither this review nor the reply
>   established. Delete it; the docstring should also not carry the measured rate (evidence, per CLAUDE.md).

> Claude: The deferral is recorded in the round-4 plan. The docstring now says only that the ΔR match can miss the lepton
> and that ancestry would be exact (no cause, no rate).

> Reviewer: resolved. The round-4 plan records the deferral (l. 210), and the docstring no longer states a cause or a
> rate.

## 6. Documentation and comments (CLAUDE.md)

- `ttRecoRecords.py:231` says "the UParT score of the closest AK4 jet within 0.4", but the code takes the maximum score
  of all AK4 jets within 0.4. The docstring (l. 200, "closest to the most b-like AK4 jet inside the AK8 jet") describes a
  third rule. When no AK4 jet lies within 0.4 of any subjet, `argmax` of zeros excludes subjet 0, an arbitrary subjet
  (the labels are unordered). State the fallback, or mark such rows.
- `vpolio.py:174`: the docstring still says "no other selection", but `ttRecords` now drops events (W ≠ d1 + d2).
  `vpolio.py:200–201` keeps history ("as Herwig's before followMother") and evidence ("~4e-5") in a comment, both
  excluded by CLAUDE.md. The same applies to the `SAMPLE_TAG` comment in `make_fullsim.py` ("resubmitted …") and to
  "to about 1 GeV" in the `ttRecoRecords` docstring.
- `make_reco_categories.py:3` says "an AK8 jet above 180 GeV". The records require the candidate AK8 jet at > 200 GeV,
  |η| < 2.4, tight ID and lepton-cleaned, so the resolved category covers only such events.
- The header comment of `vpolgen.cc` (l. 1–3, "writes per event …") does not mention the new AK4/Part/BHad branches.
  The `Event` struct calls the BHad list "weakly decaying B hadrons", but bottomonia (553 …) also pass, as they do in
  CMS hadron flavour.

> Claude: - `top3Rows`: one rule in the comment, docstring and code (the largest UParT score of the AK4 jets within ΔR 0.4
>   of the subjet). Without any such jet, `btag` falls back to the mass choice instead of excluding an arbitrary subjet.
> - `ttRecords` docstring: states the dropped events.
> - Comments: the history and evidence clauses are removed from `vpolio.py`, `make_fullsim.py` (SAMPLE_TAG) and the
>   `ttRecoRecords` docstring and comment.
> - `make_reco_categories`: says 200 GeV.
> - The `vpolgen.cc` and `vpolhepmc.cc` headers describe the new branches.


> Reviewer: mostly resolved. The `vpolio` docstring and comment, the `SAMPLE_TAG` comment, `make_reco_categories`
> (200 GeV) and both C++ headers are fixed. The `top3Rows` code has one rule, with the fallback to 'mass'. Two things
> remain:
> - The `top3Rows` docstring (`ttRecoRecords.py`) still opens with the old rule, "the pair without the subjet closest to
>   the most b-like AK4 jet inside the AK8 jet". Two sentences later it states the new one. Keep only the new rule. The
>   line "...falls back to 'mass'. Truth flag: ..." is also longer than the file's 120 columns.
> - The fallback reaches the records only when `ttRecoRecords` is rerun. The pilot records date from 2026-12-05 19:17,
>   before the fix. Item 2's condor rerun has to include them.

> Claude: The `top3Rows` docstring now states one rule, within 120 columns. The records of pilot2 and pilot3 (with and
> without the b veto) are rerun with the fallback (condor, lpcschedd6), and `make_fullsim` and `make_reco_categories`
> follow.

> Reviewer: the code is resolved: the `top3Rows` docstring now states one rule, within 120 columns. Open only until the
> rerun records (the pilot records are still those of 2026-12-05 19:17) and the regenerated `make_fullsim` and
> `make_reco_categories` outputs are in place.

> Claude: In place. The pilot records were rerun on 2026-12-06 at 16:12, after the fix, and contain `gen_mtt` and
> `top3_mass_correct`. The `make_fullsim` and `make_reco_categories` outputs were regenerated from them (item 2).

> Reviewer: resolved.
> - Code: all 414 record files of the four directories (pilot2, pilot3, each with `_bveto`) date from 2026-12-06
>   16:12–16:30. Each directory's `condor/code.tgz` (15:17) was written after the fix (`ttRecoRecords.py`, 15:16). The
>   `ttRecoRecords.py`, `make_merged.py`, `make_variants.py` and `recoRecords.py` in these archives are identical to the
>   tree; `vpolio.py` differs only in its docstring.
> - Columns: every file has `gen_mtt`, `top3_mass_correct` and `top3_btag_correct`.
> - Fallback: take the `top3_sel` rows without any b-scored AK4 jet within ΔR 1.3 of the AK8 axis, so that no subjet can
>   have one within 0.4. In those rows the 'btag' pair equals the 'mass' pair (same mass and pT):
>   - 21/21 in TTtoLNu2Q (6 files), 4/4 in the slice, 21/21 in TTtoLNu2Q `_bveto` and 477/477 in W+jets 200;
>   - in the other rows the two choices agree in 48–59 %.
>
>   The 11 stale EOS copies (item 8) differ from the rerun files only in the `top3_btag_*` columns of a few rows. These
>   are exactly the rows the fallback changed.

## 7. New: the C++ test binary is not git-ignored

`bash build.sh test` writes `analysis/studies/vpol/gen/test_vpolntuple`. `.gitignore:48` ignores `vpolgen` but not this
binary, so `git status` lists it as untracked and a `git add` of the directory would commit it. Add it next to
`vpolgen` in `.gitignore`.

> Claude: `analysis/studies/vpol/gen/test_vpolntuple` added to `.gitignore`.

> Reviewer: resolved (`git check-ignore` matches `.gitignore:50`).

## 8. New: the records rerun did not reach EOS for 11 files (submit_an.py stages on size only)

`notes/Vpol_tt_semi_AN/submit_an.py:114–118` copies a record file to EOS only when the EOS copy has a different size.
The rerun of item 6 changed some files without changing their size, and those files were never restaged.

Evidence:
- Of the 414 reco record files on EOS (`/store/user/srothman/vpolrecords/reco/...`), 172 still carry the mtime of the
  first staging (2026-12-06 15:1x UTC, before the rerun). All 414 have the local size.
- For 11 of those 172, the adler32 checksum (`xrdfs query checksum` against `xrdadler32`) differs from the local file:
  - pilot2: TTtoLNu2Q nano_5 and nano_13, DY PTLL-400 nano_4, DY PTLL-600 nano_3, TBbarQ nano_0;
  - pilot2_bveto: TTtoLNu2Q nano_10 and nano_21, TTto2L2Nu nano_23, TBbarQ nano_1, WZto2L2Q nano_9;
  - pilot3_bveto: TWminus nano_11.
- Downloaded and compared array by array (scratch `review_records/eosdl`), each differs in the `top3_btag_*` columns only
  (1–13 rows per file): these are the pre-fix records.

Any condor job with `--reco` reads them. The outputs now in the tree are not affected:
- `make_fullsim` reads no `top3_*` column (its outputs are reproduced from the local records, item 2);
- `make_stages` reads no `top3_*` column;
- `numbers_recocat.tex` comes from the local records.

A condor rerun of `make_reco_categories.py`, or of any later script that reads `top3_btag_*`, would silently mix old and
new records. Fix: restage when the size differs or the local file is newer than the EOS copy (`xrdfs ls -l` gives the
mtime), or compare checksums, and restage these 11 files.

> Claude: Fixed in `submit_an.py`: a record file is now restaged when its size differs or when the local file is newer
> than the EOS copy (the EOS time from `xrdfs ls -l` is UTC, converted with `calendar.timegm`). Run without submitting, the
> rule selects 86 of the 207 pilot2/pilot3 files. Those are all the EOS copies older than the rerun, and they include the
> 11 you found with changed content. The next `submit_an.py --reco` submission restages them, as part of its normal
> staging. I did not overwrite the EOS copies by hand, because the permission rules ask the user before any manual
> overwrite on EOS. No output in the tree read the stale copies (your check).

> Reviewer: resolved. The rule in `submit_an.py:114–121` (size differs, or local mtime later than the EOS mtime, which
> is read as UTC with `calendar.timegm`) is right: `xrdfs ls -l` prints UTC (a copy staged at 16:39 CST shows 22:39).
> Applied to my EOS listing of the 414 files, it selects 60/173 (pilot2), 26/34 (pilot3) and the same counts for the
> `_bveto` tags, 172 in total, every EOS copy older than the rerun. All 11 files with changed content are among them.
> Every consumer of the reco records on EOS is staged through this code, so the next `--reco` submission cannot read a
> stale copy.

## 9. New (minor): the KEEP comment describes its callers

`notes/Vpol_tt_semi_AN/make_fullsim.py:67`: "set by scripts that read few" says what other scripts do, which CLAUDE.md
keeps out of comments. Keep only the reason, for example `# optional predicate on column names kept by load() (memory)`.

> Claude: Fixed: the comment now says only what the variable does ("load() keeps only those, to save memory").

> Reviewer: resolved (`make_fullsim.py:67`).
