# ZX_careful step 2: summary for the decision (updated 2026-11-21, after the rework)

Production tag `20261120_zxcareful-step2v2`, 18 samples, all analysed (inclusive DY 100/102 jobs, ZZ4L 218/222, ttbar 270/278, ggZH->cc 2/11 killed and accepted).
Text, figures and tables: AN Appendix A.5 (A.5.1 trigger, A.5.2 single-lepton selections at pair level, A.5.3 dilepton selection, A.5.4 resolutions, A.5.6 all 95 variants).
Per-sample numbers: `notes/ZX_careful_AN/step2_results/*.json.gz` (`binned_numbers.json` for the resolution and overlap numbers); plan of the rework: `ZX_careful_step2_rework_plan.md`.
Efficiency = true Z pair / generator Z->ll in the reco-level acceptance (ID, isolation, trigger) or in the loose acceptance (thresholds, window), DY all slices, against the generator pT(ll), in five bins 0-100 / 100-200 / 200-400 / 400-600 / 600-1000 GeV.
Fakes = selected pairs per fb^-1 in WW+ttbar+tW (no generator Z).

## Findings
- **Trigger overlap** (pairwise, all samples): Ele32 and Ele35 never fire without Ele30; Ele135 never without Ele115; Ele23_Ele12_DZ never without Ele23_Ele12. The OR of Ele30|Photon200|Ele115|Ele50_PFJet165|Ele23_Ele12|DoubleEle33 equals the OR of all unprescaled paths in every pT(ll) bin (0.949, 0.965, 0.986, 0.993, 0.994). Muons: OR of the four paths 0.975-0.988; CascadeMu100 / HighPtTkMu100 fire without Mu50 in 0.3% / 0.2% of their events (what they add to IsoMu24|Mu50 together is not measured).
- **Isolated electron paths at 600-1000 GeV**: Ele30/32/35 0.55, Ele23_Ele12 0.50; non-isolated paths 0.97-0.98 (cause not studied).
- **Muon ID** (pair efficiency, 0-100 ... 600-1000): none 0.985 ... 0.972; loose 0.983 ... 0.965; medium 0.966 ... 0.945; tight 0.940 ... 0.840; high-pT 0.954 ... 0.899; tracker high-pT 0.955 ... 0.948. Fake yield in the first bin changes by <= 15%.
- **Muon isolation**: `mu_highpt_TkIsoLoose` 0.905-0.916 up to 600 GeV but 0.521 at 600-1000; `mu_highpt_MiniIsoLoose` 0.942 ... 0.889 (fakes 3585 vs 3122 per fb^-1 in the first bin). Cause of the TkIso loss not established.
- **Electron ID** (0-100 ... 600-1000): medium 0.662 ... 0.711 (2030 fakes); tight 0.514 ... 0.621 (1538); noIso MVA WP80 0.597 ... 0.661 (1996), less efficient than medium at the same fake yield; isolated MVA 0.583 ... 0.221.
- **Thresholds**: mu 26/15 -> 20/10: +4.4 / +6.4 / +4.1 / +2.1 points (first four bins), +8.8% fakes; el 35/15 -> 25/10: +6.4 / +3.6 / +2.3 / +1.2, +14% fakes.
- **Mass window** 61-121 -> 81-101: -7.6 points (mu), -2.9 (el), fakes /2.9.
- **No effect (<= 0.001)**: muon momentum collection, electron raw vs smeared, pair choice, dR > 0.1, dxy/dz. Dropping the charge requirement: <= 0.009 efficiency, +1.2-1.6% fakes.
- **Resolution** (DY, dressed reference): muon pT 1.4% (10-20 GeV) to 5.6% (400-1000); electron pT 4.4% to 1.6% (smeared); dilepton mass mu 1.5% -> 3.3%, el 2.4% -> 1.3%; opening angle 2.0-2.3e-4 rad (mu), 2.5-3.6e-4 (el). Hard-process-level widths of the DY slices are biased below the slice edge (cause not investigated); the figures use each slice only above its edge.

## Decisions needed
1. **Muon ID + isolation**: candidates `mu_highpt_MiniIsoLoose` (flat efficiency, but no MUO scale factors for mini-isolation over high-pT ID, factor 1 applied) or `mu_highpt_TkIsoLoose` (has scale factors, loses efficiency above 600 GeV).
2. **Electron ID**: medium cut-based (higher efficiency) or tight (fewer fakes: 1538 vs 2030 per fb^-1 in the first bin).
3. **Thresholds / window**: keep 26/15, 35/15 and 61-121, or loosen/narrow as above; depends on later steps.
4. **Trigger**: the reduced electron OR (six paths) and the four-path muon OR proposed above.
5. **Unchecked** (before step 3 if wanted): cause of the TkIso loss (stored NoPartner isolation) and of the isolated-electron-path loss; WZ->3lnu low pair efficiency; lower Ele30 efficiency in DY 200-400; trigger bin of 1.002 in inclusive DY; the slice-edge artefact of the hard-process level; CRAB exit codes 50663 / 8028.
