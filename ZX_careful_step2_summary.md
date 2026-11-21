# ZX_careful step 2: summary for the decision (2026-11-21)

Production tag `20261120_zxcareful-step2v2`, 18 samples, all merged (inclusive DY 100/102 jobs, ZZ4L 218/222, ttbar 270/278, ggZH->cc 2/11 killed and accepted).
Per-sample numbers: `notes/ZX_careful_AN/step2_results/*.json`; all 95 variants: `step2_results/variant_scan.csv` and AN Tables `tab:scanmu`, `tab:scanel`; text: AN Appendix A.5.
Efficiency = true Z pair / gen Z->ll in acceptance (includes thresholds, |eta|, window). Fakes = events/fb^-1 of selected pairs in WW+ttbar+tW (no gen Z), "wrong" = prompt leptons, "notLep" = a non-lepton selected.

## Findings (all numbers measured; see AN for the rest)
- **Muon ID**: loose/medium cost <= 2.4 points vs none; tight costs 5 (DY 400-600) to 11.5 points (DY > 600). Isolation is what removes notLep (1519 -> 40-250).
- **Muon isolation at high pT**: `mu_highpt_TkIsoLoose` (the starting point) falls from 0.778 (DY 400-600) to 0.454 (DY > 600); `mu_highpt_MiniIsoLoose` keeps 0.808 / 0.776 and has similar notLep (231). Cause of the TkIso loss not established.
- **Electron ID**: medium cut-based has higher efficiency than `mvaNoIsoWP80` in all four columns (0.336/0.520/0.575/0.578 vs 0.314/0.491/0.535/0.539) and fewer notLep (46 vs 152); veto has higher efficiency than `mvaNoIsoWP90` at equal notLep (243 vs 240). The isolated MVA and the stored no-iso MVA collapse above 600 GeV (0.179 / 0.201).
- **Electron cut-based ladder** (ZZ eff / notLep per fb^-1): veto 0.416 / 243, loose 0.390 / 111, medium 0.336 / 46, tight 0.261 / 20.
- **Thresholds**: mu 26/15 -> 20/10: +2.9 points ZZ, +3.8 ZH, +9% wrong pairs. el 35/15 -> 25/10: +2.6 points, +13% wrong pairs (below ~35 GeV the Ele30 efficiency is 0.75).
- **Mass window** 61-121 -> 81-101: -8.6 points (mu) / -3.6 (el), wrong pairs /2.9.
- **No effect (<= 0.001)**: muon momentum collection (PF/hybrid/TuneP/no-corr), electron raw vs smeared, pair choice, dR > 0.1, dxy/dz cuts.
- **Charge**: dropping OS requirement: no efficiency change, muon notLep 69 -> 128.
- **Resolution** (DY): m_ll width mu 1.5 -> 3.2% with pT(ll), el 2.4 -> 1.3%; medians within 0.6%.
- **Triggers**: all stored paths unprescaled except Photon175 (excluded). Muon set 0.96-0.98 above 50 GeV. Ele30 alone 0.82 above 400 GeV (0.29 at 200-400 in DY > 600), Ele30|Photon200 0.96 / 0.98, full set 0.98-0.995.

## Decisions needed
1. **Muon ID + isolation**: proposal `mu_highpt_MiniIsoLoose` (or medium/loose ID + MiniIsoLoose): best efficiency across the pT range with notLep ~230/fb^-1. Caveat: MUO SFs are missing for mini-isolation over the high-pT ID (factor 1 applied). The alternative with SFs, `mu_tight_PFIsoTight`, costs 9-14 points in efficiency.
2. **Electron ID**: proposal medium cut-based (dominates the noIso MVA); or tight if the extra-lepton/jet steps cannot absorb notLep 46 vs 20. Needs your priority between efficiency and fake purity.
3. **Thresholds / window**: keep 26/15 and 35/15 with 61-121, or loosen (20/10, 25/10) for +3 points at +9-13% wrong pairs? A narrower window removes wrong pairs by 2.9 at 3.6-8.6 points; the final choice depends on later steps (back-to-back, jets).
4. **Trigger**: use the OR of all unprescaled paths (muons: IsoMu24|Mu50|Cascade100|TkMu100; electrons: Ele30|Photon200|Ele115|Ele50_PFJet165|Ele23_Ele12|DoubleEle33)? Ele30 alone is inefficient for boosted electrons.
5. **Open checks I have not done** (can do before step 3 if wanted): cause of the TkIso loss (stored NoPartner isolation); WZ->3lnu low efficiency (0.47); lower Ele30 efficiency in DY 200-400 than in signal; trigger bin of 1.002 in inclusive DY; CRAB exit codes 50663 / 8028 (8028 = xrootd input open error, seen in logs).
