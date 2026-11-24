# ZX_careful step 3: summary and decisions needed before step 4

Date 2026-11-23. Production `20261123_zxcareful-step3` (8 signal samples; 3 samples with missing jobs, accepted). Analysis: `analysis/jetStudy.py` on condor (`jetStudyCondor.py`, 34 jobs), results in `analysis/work/step3_results/`; figures, tables and the AN appendix B (`appendix_jets.tex`) from `notes/ZX_careful_AN/make_step3_results.py`. Numbers and caveats are in AN appendix B; only the headline is repeated here.

## Findings
- Nominal selection (leading TightLepVeto jet, pT > 200, |eta| < 2.4, cleaning 0.8, dphi > 2.0, asymmetry < 0.3, no veto): efficiency over D1 0.125 (ZZ), 0.107 (WZ), 0.094 (ZH bb/cc), 0.123 (ZH gg), 0.037-0.053 (ggZH); gen equals reco within 0.005.
- 82-94% of D1 has no boson jet containing both quarks (boson pT below about 2m/0.8); the turn-on is 200-400 GeV. Recoverable losses are small integrated, but above 400 GeV the b2b category holds 0.10-0.48 of ZZ, WZ and ggZH (cut inside the category not isolated).
- The leading jet is next to a lepton in 65% of ZZ events (one file); TightLepVeto and cleaning each remove it, not additive.
- Strict extra-jet veto (alpha = 0) keeps 47% (ZZ), 42% (WZ), 30% (ggZH bb) of the efficiency.
- Boson pT: jet half-width 0.08-0.11 vs pT(ll) 0.09-0.19; combined 0.076-0.098. Closure with the 3b baseline (ZZ+WZ) within 0.001-0.011 in half-width.
- The boson-jet matching is the largest choice: dR(jet,V) < 0.4 alone gives 1.6-4.7 times the nominal efficiency.

## Decisions needed
1. Nominal jet selection for steps 4-5 (the numbers above scan around placeholders): keep dphi 2.0 and asymmetry 0.3? extra-jet veto off or alpha > 0?
2. Matching definition to quote for the efficiency (both quarks within 0.8, as nominal; or looser).
3. Cause of the high-pT b2b losses (ZZ, WZ, ggZH) and of the WZ cleaning loss: isolate with per-cut counts before step 4 or leave.
4. Not done from the plan: mass of the constituent sum (constituents not stored), PUPPI vs MiniAOD-floor comparison, ISR as a pT correction (only the widths of the jet + ISR estimator are given).
5. Whether to resubmit the 4 missing jobs (WZ 1, ggZH bb 2, ZH gg 1) under a new tag.

## Decisions (2026-11-24)
1. Settled selection: leading TightLepVeto AK8 jet, pT > 200, |eta| < 2.4, cleaning 0.8; no dphi, asymmetry or extra-jet cut. Their values are stored per jet (`dPhi<ch>`, `asym<ch>`, `alpha<ch>`; `storeVariables` in the channel `backToBack` config, step-3 config regenerated); test them for background rejection in step 4.
2. No mass or substructure cuts for now.
3. Baselines: fully corrected soft-drop mass and axis; fully corrected jet pT.
4. The new columns exist only in a new production (not resubmitted); checked locally on 300 DY events against an independent recomputation (dPhi, asym).
