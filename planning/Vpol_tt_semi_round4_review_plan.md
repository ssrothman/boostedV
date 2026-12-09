# Round 4: answering the reader and results reviews

Reviews: `notes/Vpol_tt_semi_AN/agent-review-4-reader.md` (19 items), `agent-review-4-results.md` (7 items).
User decisions (2026-12-07): nominal even fit with the odd parameters fixed, Δ-free fit as a cross-check, plus a study
locating the Δ response; run the swap-halves closure, FC coverage, odd-parameter no-information controls and the
factorisation fit; replace the constrained/unconstrained criterion by the physical-region intervals everywhere. No new MC.

## Code and reruns
1. Criterion → intervals. A cut on the physical range cannot separate noise from information (noise-level σ(Δ) spans
   0.14–0.45, real Re S is 0.07), so: even parameters are always quoted with the odd ones fixed (one configuration for both
   charges); odd-parameter σ in comparison tables is shown next to the σ of the same method's no-information control (no
   binary label); the quoted odd-parameter result is the physical-region interval (tab:intervals). Affects make_methods,
   make_precision, make_estimators; make_containment (rate fixed/floating) keeps its noise test, relabelled.
2. make_categories: add the lepton requirement (results item 3); rerun.
3. make_methods: record which "diverges" condition fired, rename to "unstable" with the rule in the caption (results 2);
   `--swap` (templates ↔ pool, reader 3); per-parameter replica widths and subsample pull distribution in macros.
4. make_estimators: no-information rows for the odd table (charges permuted across jets; results 4, reader 8);
   ρ00 columns for the model shifts (reader 13); rerun.
5. make_stages: macros for the two appendix statements (results 7); rerun.
6. make_syst: pair LHE events by content, not row, for samples merged with missing chunks (results 6); rerun.
7. make_intervals: `--part coverage`: pseudo-experiments from the independent pool fitted with the templates, coverage of
   the FC intervals at the generated value (reader 9).
8. Factorisation fit: fit TTsemi_W0 with the reweighted unpolarized response, ρ00 difference with uncertainty (reader 10).
9. Δ-response study: acceptance in cos θ (fermion forward/backward) before and after selection, per flavour (reader 2).
10. make_precision: rerun after 1 (job submitted 14:32 with the old criterion; replace it).
11. make_gensamples: every sample used, incl. the 4M set, incl0–9, notrunc (reader 1); Section 9 on the 4M set.

## Text
Reader 1, 2 (explain the ρ00–Δ correlation, Δ fixed in the nominal), 3, 4 (iteration claim removed; planned work in
future tense), 5 (uncontained fractions with configurations; 2% → per 310 fb⁻¹), 6 (define Fisher precision and
observables before Section 4 uses them), 7 (Table 34 complete), 11, 12 (k: open question 9 to the user), 13, 14, 15, 16
(CP power; single reseed stated as a limitation), 17, 18; results 1 (methods text from the table, macros), 5.

## Open after this round
- make_top.py (Appendix C tables top_table/nu_table) reads the round-2 ntuples, removed in the approved NFS cleanup: port
  it to the 4M records (tt records) before the tables can be regenerated (percent format already in the code).
- make_polsim.py: regenerate Table 4 with the bold-math fix; make_containment.py: relabel unconstr. → no inf.
- 2026-12-07 16:41: idle Herwig template jobs (schedd6) held to give the review AN jobs our fair share; release with condor_release -name lpcschedd6.fnal.gov -constraint 'Owner=="srothman" && JobStatus==5 && regexp("_r4_herwig", Cmd)'.
- 2026-12-08 01:3x: review jobs done; Herwig template jobs released.
