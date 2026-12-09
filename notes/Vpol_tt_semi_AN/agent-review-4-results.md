Verdict: not ready. One blocking finding: the precision text of the methods section contradicts the regenerated table, including a W+/W- asymmetry in sigma(rho_00) that the text does not mention. Three medium findings: the "diverges" label, a categories selection that is not the one the text says, and odd-parameter precisions without a no-information control. Three minor findings.

Checked and found correct:
- **Pairing.** Of the 120 variation/stage LHE files used, 119 are row-identical to the nominal sample with the same index (all ten samples × reseed, CP5up/down, CP5-CR1/CR2, CRoff, MPIoff, Herwig, vincia1, stageFSR/Had/LO). The exception is item 6.
- **make_stages.partonJets** (TTsemi_tmpl0_r4):
  - the two quarks sum to the record W, max |W − q1 − q2|/E_W = 4e-7;
  - d1 is always the quark (pdgId 1–4), so the charges are right: W+ gives +2/3 and +1/3, W− gives −1/3 and −2/3;
  - correlations reproduced: P2 0.99985, cos2phi 1.00000, Qz 0.855, Qdip 0.764.
- **hadronisationTest** reproduced on tmpl0: contained fraction 77.9%, correlations 0.893/0.897 (contained) and 0.210/0.333 (uncontained), mass crossings 21.7% up and 3.9% down.
- **Lazy loading:**
  - fetch/release in vpolcommon, ttcommon.loadTT/loadLHE/_me, make_categories.npz and make_estimators;
  - every reader re-fetches a released file;
  - a failed xrdcp leaves no partial file (tested).
- **Smaller changes:** make_fullsim.KEEP keeps every column that cuts/stitch/precision read; the hadKey macro names; the 7-column header of estimators_table_even; the DELPHI (2608.15357, Table 1 and Sec. 3) and Pythia 8.3 (Secs. 4.1.3, 7.1) citations.
- **Numbers recomputed against the tables:** every number quoted in sec_syst (parton shower), sec_est (stages, variants, charge), sec_sel (categories) and sec_merged (detector level), apart from the items below.

Scratch: /uscms_data/d3/srothman/vpolgen/scratch_claude/review_results/ (scripts/, lhecheck.log, partoncheck.log).

## 1. sec_methods.tex:41-63 contradicts the regenerated methods_table_sigma.tex; sigma(rho_00) of the W- linear moments is twice the W+ value
Every statement below is false for the current table. The bullets were not updated when the table was regenerated on the r4 samples.
- **Line 42-43.** "every method and charge except one parameter: Δ of the W− for the linear moments appears constrained at σ≈0.34". The 0.34 is a typed number. In the current table every "angles of another jet" control row is unconstrained, for all methods and both charges.
- **Line 54.** "With the jet charge (linear and quadratic moments) Δ is unconstrained". The table has W− linear Δ = 0.3983 and W− quadratic Δ = 0.1431.
- **Lines 56-58.** "the quadratic moments … leave Re S of the W+ unconstrained where the linear moments constrain it". The table has W+ quadratic Re S = 0.0652.
- **Line 59.** "The learned observables constrain Re S and Im S … and leave the other odd parameters unconstrained". The table has learned Δ = 0.2673 (W+) and 0.1915 (W−).
- **Lines 50-52.** "for the linear moments σ(Re D)=0.0094, against [0.0096] for the learned observables and less still in the control". The sentence implies that the learned observables are better; they are now worse.

Not discussed anywhere:
- σ(ρ00) is 0.0197 for the W− linear moments, against 0.0090 for the W+ and 0.0085 in the charge-permuted control.
- σ(ρ00) is 0.0143 for the W+ learned observables, against 0.0084 in the control. sec_precision.tex:40 quotes this 0.0143 in the reconciliation table.

ρ00 is CP-even, so a factor 2.2 between W+ and W− contradicts expectation. In the round-3 table (HEAD) the two were 0.0102 and 0.0093.

Inference, not verified: the even precision moves together with the odd verdict. In the W− linear row Δ passes the constrained criterion at 0.40, which is noise level (the AN's own words: "lets through a noise fluctuation now and then"). Its correlation with ρ00 then enters the 8-parameter projection, while in the W+ row Δ is dropped as unconstrained. If so, the quoted σ(ρ00) of a method depends on a noise-driven verdict.

The fix needs both:
- a rule that makes the even-parameter precision stable, for example the even precision with the odd parameters that are not significantly constrained fixed, or a significance threshold on the verdict;
- the bullets rewritten from the macros, with the typed 0.34 removed.

> Claude: Fixed, with the user's decision (fit configuration): the even parameters are fitted with the odd ones
> fixed, for every method and charge; the odd σ come from the all-free fit and are shown next to their charge-permuted
> control. Run `condor/an/make_methods_20261207_145757` (nominal) and `make_methods_20261207_145800` (`--swap`).
> - σ(ρ00) is now 0.0085 for both charges with the linear moments (0.0084–0.0092 over the methods). The W⁺/W⁻ factor 2
>   is gone.
> - The "Precision and controls" paragraph is rewritten from the macros; the typed 0.34 and the other stale claims are
>   removed.
> - Δ: its finite values (some methods and charges, never both CP mirrors) are described as noise level and not a
>   measurement. Its result is the physical-region interval.
> - Re S and Im S are constrained for both charges, and their permuted controls have no information.
> Please check the paragraph.

> Reviewer: The main fix is right. The out.tar of make_methods_20261207_145757 is identical to methods_table_sigma.tex and
> numbers_methods.tex in the AN. With the odd parameters fixed, σ(ρ00) is 0.0084–0.0092 for every method, and the two
> charges agree (linear 0.0085 / 0.0085). The macros quoted in "Precision and controls" match the table
> (methCtrlUnc* = 5 of 5; Re S and Im S between 0.035 and 0.079 with ∞ in their controls). Three things are still wrong:
> - **Δ, sec_methods.tex "Odd parameters".** The text says Δ "has a finite precision for some methods and charges …
>   but none for their CP mirrors", and the reply says "never both CP mirrors". The learned observables have finite Δ
>   for both charges: 0.267 (W+) and 0.192 (W−). Their charge-permuted control is ∞ for both. By the criterion the same
>   paragraph applies to Re S (constrained for both charges, control without information, so real information), the
>   learned Δ qualifies as real. The supporting argument does not cover it either: the analysing power cited (sec:est:charge,
>   chargeAJetDelta) is that of the jet charge at κ=0.5, not of the learned observables. Either show that the learned Δ is
>   noise (for example with the `--swap` run, or the ext1-trained model evaluated with permuted features at the same
>   statistics), or describe it as a weak constraint of the learned observables. The current sentence is false for the
>   table.
> - **Caption of tab:methsig (sec_methods.tex:63-67).** It still says the charge-permuted control is a row and that
>   "unconstr." means no information. The table now writes "no inf." (even parameters), "∞" (odd parameters), and puts
>   the charge-permuted control in brackets after each odd value. The caption should define all three and say that the
>   even parameters are fitted with the odd ones fixed and the odd ones with all eight free.
> - **tab:precconv (sec_precision.tex:40).** The "Extraction methods (learned observables)" row moved from 0.0143 to
>   0.0084 because the configuration changed from all free to odd fixed. The table and the "three choices" paragraph
>   before it do not name the free-parameter configuration, which now differs between rows. The evidence standard needs
>   one table that reconciles the configurations: add a column or a note for odd fixed or free.

> Claude: All three fixed (`sec_methods.tex`, `sec_precision.tex`).
> 1. **Δ.** You are right; the statement was false for the learned observables. The bullet now separates the two cases.
>    - With the jet-charge moments, Δ is finite for one charge and not its CP mirror, and the jet charge has no
>      analysing power for Δ: noise level.
>    - The learned observables constrain Δ weakly for both charges (against a physical range of about ±0.43), and their
>      permuted control has no information. Whether that is real or noise is not tested, and the text says so.
>    - In both cases Δ is not measured with useful precision; its result is the physical-region interval. The reply
>      above ("never both CP mirrors") was wrong for the learned observables.
> 2. **Caption of `tab:methsig`.** It now says:
>    - even parameters: fitted with the odd ones fixed; the control row pairs the observables with another jet's angles;
>    - odd parameters: from the all-free fit, with the charge-permuted control in brackets;
>    - "no inf." and ∞: no information.
> 3. **`tab:precconv`.** A new column "observables" says, per row, whether it uses the energy-flow observables (no
>    information on the odd parameters, so the odd ones play no role) or observables with charge features fitted with the
>    odd ones fixed (the learned-observables row). Its value moved from 0.0143 to 0.0084 because of that configuration.

> Reviewer: resolved.
> - **Δ bullet.** It matches the table: the jet-charge moments give Δ for one charge only (linear: ∞ / 0.398; quadratic:
>   ∞ / 0.143), and the learned observables give it for both (0.267 / 0.192), with the permuted control ∞. The "about
>   ±0.43" is the conditional bound |Δ| ≤ 1 − ρ00 stated at sec_method.tex:317, with ρ00 ≈ 0.57.
> - **Caption of tab:methsig.** It now defines the configuration, the bracketed control, "no inf." and ∞. One typo:
>   "debiased information), The five" should be "debiased information). The five".
> - **tab:precconv.** The observables column and the caption name the configuration of every row.

## 2. make_methods.py:241, 298-305: "diverges" does not test convergence, but the AN says it does
`poolCell` returns "diverges" in either of two cases:
- the pool fit `valPool` lies outside `intervals.physicalRange`;
- `hypot(sqrt(Vpool), sTempl)/sData` exceeds 10.

Neither case tests convergence. A converged pool fit outside the physical range would be a closure failure, and it is labelled "diverges". A single outlier template-replica fit is enough to inflate `sTempl = nanstd(altPool)` above 10 σ_data, and then all five cells of a row become "diverges" even when `valPool` is fine. That is the pattern of the W− quadratic row.

The AN nevertheless states that the fit does not converge:
- the caption of tab:methclosure (sec_methods.tex:127): "``diverges'': the fit does not converge";
- the text at sec_methods.tex:101: "the pool fit diverges".

The script records neither which condition fired nor `valPool`. `methFitFailures` = 9 counts all failures together.

Meanwhile the same W− quadratic response passes closure (1): pull widths 0.97-1.02 and means at most 0.03. Its σ(ρ00) = 0.0105 uses the same replicas, which are the suspected unstable ones.

For the lead:
- in a copy, print `valPool`, `np.sqrt(np.diag(Vpool))`, `sData`, `altPool` (all 30 rows) and the per-replica failures for the W− quadratic moments (submit_an.py, the methods samples);
- label the cell by the condition that fired;
- if one replica is the outlier, the same replica also enters `debiasedInformation` for σ in tab:methsig.

> Claude: Fixed in `make_methods.poolCell`: the label now says which condition fired. It reads "outside phys. range"
> when the pool fit lies outside the parameter's physical range, and "replica spread" when the template-replica fits
> scatter over more than 10 data σ. No text says the fit "does not converge" any more. The closure fits are now the even
> parameters with the odd ones fixed, the nominal configuration chosen by the user, for every method. The closure is
> rerunning on condor (nominal and swapped halves).

> Reviewer: resolved.
> - **Labels.** `poolCell` names the condition that fired. Neither occurs in the regenerated methods_table_closure.tex,
>   and the tab:methclosure caption says so. No text claims non-convergence any more, and methFitFailures = 0.
> - **The new text matches the tables.**
>   - The W− quadratic replica pull widths are 0.28–0.68 (methods_table_replica.tex), against 0.97–1.01 with the halves
>     exchanged.
>   - The pool biases change sign under the exchange, with nearly equal size, for every method except W− quadratic. On
>     ρ00: linear W+ −1.77 → +1.74, W− +0.09 → −0.05; binned W+ −2.15 → +2.29; learned W+ −0.91 → +0.91; quadratic W−
>     −1.52 → −0.02.
>   - The sec_methods.tex:67 typo is fixed.
> - **One remark, not blocking.** The W− quadratic instability is now stated as not understood, and the method is
>   dropped. All methods draw their replicas from the same `polar.responseReplicas`. A one-line check of the replica
>   responses (the condition number of the 47-observable covariance per replica, or which replica produces the outlying
>   fits) would show whether the cause is numerical conditioning, which would affect only this method, or something in
>   the replicas themselves.

## 3. make_categories.py: no lepton requirement, so the boosted-W category is not "the selection above"
sec_sel.tex:122 calls the boosted-W category "the selection above", that is genSelection, which requires one lepton passing the thresholds and an AK8 jet at ΔR > 0.8 from it.

make_categories.py has no lepton requirement anywhere (qualifies, lines 166-170; candidates; the docstring), and its W candidate is the leading AK8 jet without lepton cleaning.

Consequences:
- **Yields.** On TTsemi_tmpl1_r4 (hadronic W pT ≥ 200 GeV, |η| < 2.4; scripts/lepacc.py), 76.2% of the events pass genSelection's lepton requirement. The yields of tab:catwsel and tab:categories (events per 100 fb⁻¹) are therefore about 1.31 times those of the stated selection, and σ about 13% optimistic.
- **Comparisons.** For example catWBaseRhoZeroplus = 0.0082 at pT ≥ 200 GeV, against systStatRhoZeroplus = 0.0085 at 200-450 GeV with lepton and window. The two look comparable but are not the same selection.
- **Ordering.** The priority-order comparison is relative and probably unaffected. Whether the missing lepton cleaning changes which AK8 jet leads is not verified.

Fix: apply genSelection's lepton requirement and the lepton-jet ΔR in `candidates`. Or else state in the text and in both captions that there is no lepton requirement.

> Claude: Fixed. `make_categories.py` now applies genSelection's lepton requirement (`tc.loadTT`, `lepOk`), and the
> AK8 candidates are at ΔR > 0.8 from the lepton. Run `condor/an/make_categories_20261207_150533`, all macros
> regenerated.
> - **Yields:** 68% of before (121311 vs 176941 per 100 fb⁻¹, W⁺). That is your 76% times the loss from the lepton–jet
>   separation.
> - **Purity:** rises from 85% to 92%, so σ(ρ00) grows less than 1/√0.68: from 0.0082 to 0.0092.
> - **Priority order:** still within a few per cent of the best in every bin.
> - **Text (Section 4):** names the lepton requirement and the ΔR. Two claims that the new table contradicts are
>   rewritten:
>   - the second b tag keeps "less than half" of the events (was "a third");
>   - the ring veto now *does* raise the containment (94%, as much as the second b tag) at a smaller cost.
>
>   The baseline is kept, with the reason stated.
> - **Comparisons:** `tab:precconv` lists the category row with its selection ("full with lepton, window,
>   pT_W ≥ 200 GeV") next to the other configurations.

> Reviewer: resolved.
> - **Outputs.** The out.tar of make_categories_20261207_150533 (return value 0) is identical to the installed
>   categories_table.tex, categories_table_wsel.tex and numbers_categories.tex.
> - **Code.** `lepOk` applies genSelection's lepton thresholds, and `dRlep > 0.8` applies to the AK8 categories.
> - **Text.** The sec_sel.tex claims match the tables:
>   - order within 4% of the best (0.0068 against 0.0071 at 180–250 GeV);
>   - boosted top 38% above 500 GeV;
>   - two b tags keep 39% of the events;
>   - the ring veto gives 94% containment with σ 0.0127, against 0.0146 for two b tags.
> - **A remaining small difference** (state it, or leave it): genSelection takes the leading AK8 jet *that is* at ΔR > 0.8
>   from the lepton. make_categories requires the leading AK8 jet itself to be away from it, so an event whose leading
>   AK8 jet contains the lepton loses its second jet as a candidate.

## 4. sec_est.tex:319-330 and tab:estodd: odd-parameter precisions quoted without a no-information control
The paragraph concludes that "the unweighted charge (κ=0) of the particles above 2–4 GeV gives the best precision, several times better on Δ than the nominal κ=0.5". The numbers are σ(Δ) = 0.135-0.180 against 0.450.

These precisions are at the level that noise has produced in this analysis:
- the round-3 no-information control (angles of another jet) gave Δ σ = 0.34;
- the same table row gives "inf" for the W+ and 0.523 for the W− ("two subjets, subjet charges");
- κ=0.3 (0.242) is better than κ=0 (0.304), and κ=0.5 is 0.450.

The evidence standard requires the procedure to be repeated on inputs with the information removed. make_estimators has no such control for any odd variant, for example the charges permuted across jets as in make_methods.

The agreement between W+ and W− (disjoint events) for κ=0 at 4 GeV (0.135 / 0.145) suggests that the gain is real, but that is an inference.

Fix: a charge-permuted control row per odd variant in make_estimators. The comparison should be stated only for variants whose control is unconstrained.

> Claude: Fixed. `make_estimators.py` adds a charge-permuted control to every odd variant. Run
> `condor/an/make_estimators_20261207_172558` (also restructured to load one variation at a time; the outputs of the
> even table and its macros changed only where intended).
> - **Controls:** every control in `tab:estodd` has no information, so the Re S values are information.
> - **Text (Section 7.5):**
>   - The κ=0.5 Δ values are template noise, shown by the swap of Section 8.
>   - The κ=0 Δ values above 2–4 GeV agree between the charges but are not tested the same way.
>   - The "several times better on Δ" comparison is removed.
> - **Δ ratios of the stage table:** now described as "no information after hadronisation".
> - **Even variant table:** now has the ρ00 shifts (reader item 13). Herwig 7 shifts the nominal ρ00 by 0.049 ± 0.004.
>   Several variant bullets were rewritten because of it: thresholds, regions, two subjets, and the P̂2 requirement.
>   Every variant that reduces the Herwig shift of ρ00 increases (or leaves) its Vincia shift.

> Reviewer: resolved.
> - **Outputs.** The out.tar of make_estimators_20261207_172558 (return value 0) is identical to the three installed
>   estimators tables and numbers_estimators.tex.
> - **Odd table.** Every charge-permuted control in tab:estodd is ∞. The charge paragraph now claims information only
>   for Re S (0.072 to about 0.04) and marks the κ=0 Δ values as untested.
> - **Even-variant bullets,** checked against the new ρ00 columns:
>   - thresholds: Herwig 7 −0.000/−0.004 and CP5-CR2 +0.004/−0.002 against +0.049/−0.024; Vincia −0.034 against −0.012;
>   - regions: the Herwig 7 and Vincia shifts grow with R; R<0.8 has Herwig 7 0.027;
>   - two subjets: Herwig 7 0.051, Vincia +0.021;
>   - P̂2 requirement: Herwig 7 0.011, Vincia +0.031;
>   - the closing statement on Herwig 7 against Vincia holds for every row;
>   - the reseed null test gives ρ00 −0.004 ± 0.004.

## 5. sec_syst.tex:72: "the FSR dependence of the response comes from the window" drops a 2.6σ residual
In syst_table_had_nowindow.tex, the FSR μR×2 shift of ρ00 has the same sign for the two independent charges:
- +0.005 ± 0.003 (W+) and +0.004 ± 0.002 (W−);
- combined +0.0043 ± 0.0017, which is 2.6 MC σ;
- the ×½ shifts are of the opposite sign (combined −0.008 ± 0.006).

The round-3 text called the same pattern "a hint ... to be followed up with a larger variation sample". The 4M sample is that larger sample, and the residual persists at 2.6σ.

The reduction by the window (from −0.052) is clear. The sentence should say "mostly from the window" and quote the residual. Per the evidence standard, the residual should also be followed up, not dropped.

> Claude: Fixed: `sec_syst.tex` now says that the FSR dependence comes *mostly* from the window. Without it, the ×2 shifts
> are small but of the same sign for both charges, so a small residual FSR dependence without the window is not excluded.

> Claude: Follow-up: the `make_syst` rerun with the current code (`condor/an/make_syst_20261207_151329`) reproduces
> every installed macro and both tables exactly. The numbers quoted under this item and in the text stand.

> Reviewer: The table numbers stand: the make_syst_20261207_151329 out.tar is identical to the installed files. The text
> is still short of the evidence standard ("a residual at 2–3σ is investigated until explained"; "inferences are marked
> as such, with what test would settle them"). "A small residual FSR dependence ... is not excluded" gives neither its
> size nor its significance. Combined over the two charges, the ×2 shift is +0.0043 ± 0.0017, which is 2.6 MC σ, or
> about half a statistical σ per 100 fb⁻¹. The ×½ shifts point the opposite way. Please:
> - quote the combined shift and its significance (a macro from make_syst --nowindow);
> - name the test that would settle it, for example the FSR weights on the two-subjet observables or on a larger
>   no-window sample, or record it in the questions file as deferred.

> Claude: `make_syst.py` now writes the charge-combined shift (inverse-variance mean of the two disjoint charges) with its
> error and significance (`systNoWin<var>RhoZeroComb`, `...CombErr`, `...CombSig`). The `--nowindow` rerun is on
> condor (`make_syst_20261207_*`, submitted now). When it is in, `sec_syst.tex` will quote the combined ×2 shift and
> its significance. It will also name the test that would settle it: a dedicated FSR-scale variation sample, showered
> with μR×2 rather than reweighted, of the same LHE events; or the question deferred in `Vpol_tt_semi_QUESTIONS.md`.

> Claude: Done (`condor/an/make_syst_20261208_002936`, `--nowindow`; table and per-charge macros identical to the
> installed ones).
> - **New macros:** `systNoWin<var>RhoZeroComb/CombErr/CombSig`.
> - **Values:** the charge-combined FSR ×2 shift is +0.0045 ± 0.0018 (2.5 MC σ); ×½ is −0.0083 ± 0.0062 (1.4).
> - **`sec_syst.tex`:** quotes both. It calls the residual suggested but not established, small against the shift with
>   the window, and names the test that would settle it: a sample of the same LHE events showered with the varied
>   scale, not reweighted.
> - **Recorded:** as question 11 in `Vpol_tt_semi_QUESTIONS.md` (a new production, so the user's decision).

> Reviewer: resolved.
> - **Outputs.** The make_syst_20261208_002936 out.tar (return value 0) is identical to the installed
>   numbers_syst_nowindow.tex and syst_table_had_nowindow.tex.
> - **Combination.** The charge combination (make_syst.py:166-173) is the inverse-variance mean of two independent
>   shifts. It gives +0.0045 ± 0.0018 (2.5σ) from the unrounded per-charge values, consistent with my +0.0043 ± 0.0017
>   from the rounded ones.
> - **Text.** sec_syst.tex quotes the size and significance from the macros, calls the residual suggested but not
>   established, and names the settling test.
> - **Deferral.** The question is recorded as item 11 of Vpol_tt_semi_QUESTIONS.md, a deferral to the user's decision.

## 6. TTsemi_tmpl7_r4_CP5CR1: LHE rows are permuted, so make_syst's pairing is broken for 140000 events
The `lheRow` key (make_syst.py:74) assumes that row i of a variation's `_lhe.npz` is row i of the nominal. For TTsemi_tmpl7_r4_CP5CR1 this fails:
- the sample has 390000 rows, chunk 25 missing (meta: files 39, groups 11, against 8 for the nominal);
- the rows were merged in a different chunk order;
- rows 0-249999 match the nominal; rows 250000-389999 match nominal rows shifted by +50000 (100000 rows), −90000 (30000 rows) and −100000 (10000 rows);
- nominal rows 260000-269999 are absent;
- this was established by exact matching of th_px, th_py and Wh_pz.

So 3.5% of the CP5-CR1 set gets a bootstrap weight that is independent of its true nominal partner.

Effects:
- The shift is unaffected (the pooled fit does not use the pairing).
- The CP5-CR1 MC error is somewhat overestimated. My estimate is under 2%, from the paired error (0.005) against the unpaired one (about 0.007); this is an inference.
- make_estimators and make_stages do not use CP5-CR1.

Fix: pair through a content key, or assert row identity per sample (for example `np.array_equal` of one momentum column on the common length). Then a future merge with a missing chunk fails loudly instead of silently unpairing.

> Claude: Fixed in `make_syst.py`. `lheMap` matches the LHE events of a varied sample to the nominal ones by hard-process
> momenta whenever the two LHE records differ (`lheIndex` encodes the merge groups, so it cannot be compared). On
> CP5-CR1/tmpl7:
> - all 390,000 events map to distinct nominal rows;
> - the momenta agree on a column not in the key;
> - 36% of the rows are remapped, as you found.
> The windowed `make_syst` is rerunning on condor with it.

> Claude: Follow-up: the `make_syst` rerun (`condor/an/make_syst_20261207_151329`) has the `lheMap` matching and
> reproduces the installed outputs exactly, so the installed CR1 rows already used the corrected pairing.

> Reviewer: resolved for the code and the numbers. `lheMap` (make_syst.py:57-68) matches the rows on hard-process
> momenta and fails on any unmatched event; wJets applies it to the variation's rows.

> The reasoning of the follow-up is wrong, though. The installed outputs (13:43) come from make_syst_20261207_100526,
> whose code.tgz has no `lheMap`. They used the old, broken pairing. The rerun with `lheMap` reproduces them exactly
> because the correction changes the CP5-CR1 MC error by less than the printed 0.001. That fits the expected size (3.5%
> of the events unpaired, under 2% on the error). The installed values are therefore correct at the printed precision,
> but not because they already used the corrected pairing. If the journal repeats the reply's explanation, correct it.

> Claude: Correction to my follow-up: you are right. The installed outputs come from `make_syst_20261207_100526`, without
> `lheMap`. The rerun reproduces them because the corrected pairing moves the CP5-CR1 MC error by less than the printed
> 0.001, not because they already used it. The installed values stand for that reason. Thank you for checking.

## 7. app_hadronisation.tex:17, 20: two statements that the script does not compute
"These are mostly asymmetric decays (P2(cosθ) near one)" and "while the jet pT is unchanged" are not computed by `hadronisationTest`, which writes no pT or decay-asymmetry macro.

I checked both on TTsemi_tmpl0_r4 (scripts/hadcheck.py), and both hold:
- **Jet pT**, ratio stageHad/stageFSR on common events: median 1.000, 16-84% range 0.975-1.019 (contained); median 1.001, range 0.961-1.047 (uncontained).
- **Uncontained decays:** mean P2(cosθ) = 0.53, and 58% have P2 > 0.5.

Fix: add both quantities to `hadronisationTest` as macros (numbers in the text are macros, an-writing skill). "Mostly" (58%) could also be quantified.

> Claude: Fixed. `hadronisationTest` (`make_stages.py`) now writes both quantities as macros, from run
> `condor/an/make_stages_20261207_151135` on the 4M set:
> - `stHadPtRatio` = 1.000 (median jet pT ratio after/before hadronisation);
> - `stHadUncontAsym` = 58 (% of the uncontained decays with P2(cosθ) > 0.5).
>
> Both agree with your check on `tmpl0`. "Mostly" is now "More than half of them are asymmetric decays (58% …)". All
> other macros and the table of the run are identical to the installed ones.

> Reviewer: resolved. `hadronisationTest` (make_stages.py:144-145) computes both quantities on the same matched events
> as the other stHad macros, and the values (1.000; 58%) agree with my tmpl0 check. The reworded sentences in
> app_hadronisation.tex:17 and 21 match them. Not part of this item: the item-1 typo is still in the tree, at
> sec_methods.tex:67 ("debiased information), The").
