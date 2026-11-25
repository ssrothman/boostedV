# ZX_careful step 4: summary and decisions needed before step 5

Date 2026-11-24. Production `20261124_zxcareful-step4` (18 samples; 36 of 1145 jobs lost, accepted). Analysis: `analysis/bkgStudy.py` on condor (`jetStudyCondor.py --study bkg`, 118 jobs), scans `analysis/bkgScan.py` (`work/step4_results/summary_{both,Zmumu,Zee}.json`), figures/tables `notes/ZX_careful_AN/make_step4_results.py`, AN Appendix C (`appendix_bkg.tex`). Yields at 300 fb^-1 (a projection). Numbers and limits are in the appendix.

## Findings
- Baseline (settled lepton + jet selection, pT(ll) >= 150, signal = selected jet is the boson jet): S = 4.7k, B = 935k events; S/sqrt(B) = 4.87 (Zmumu 3.71, Zee 3.16), falling from 3.23 (pT(ll) 200-300) to 2.67 (>400).
- DY is 98% of the background in every band. ttbar + tW are 1.2%, ZZ->4l + WZ->3lnu 0.6%.
- No requirement improves S/sqrt(B): best single point +0.3% (merged), +0.6% (one channel); the greedy sequence adds nothing (1% gain threshold). Signal and DY efficiencies agree within a few percent for dphi, asymmetry, alpha, MET, MET significance, mass window.
- pT(ll) threshold is the only family with background efficiency below signal efficiency (0.33/0.55/0.83 at signal 0.5/0.7/0.9), but S/sqrt(B) still falls (pT(ll) >= 250: 4.44).
- alpha and the extra-lepton veto remove ttbar/tW (alpha < 0.3 keeps 0.29/0.44) and, for the veto at pT > 10 with loose ID, ZZ->4l/WZ->3lnu (keeps 0.36/0.38), but those are 1.8% of the background.
- Extra-lepton veto without identification (pT > 5-20) removes 34-63% of the signal (leptons inside the boson jet); from loose isolation on it costs the signal 0.4-3%.
- Validation: fraction of selected jets that are the boson jet equals the step-3 purity (ZZ 0.327, WZ 0.226, ...); weighted counts agree with step 3; stored dphi/asym/alpha equal an independent recomputation (dev file).

## Decisions needed for step 5
1. Jet mass (soft-drop mass window) or a tagger is needed to reject DY; kinematic requirements do not help. Which mass/substructure variables to test?
2. Extra-lepton veto: drop it, or keep a loose-isolated definition (pT > 10) for the diboson/ttbar backgrounds; no value against DY.
3. Keep the stored dphi/asym/alpha unused (step 3 settled no requirement) or apply alpha to remove ttbar/tW; neither changes S/sqrt(B) measurably.
4. DY statistics: DY 200-400 has 13 of 28 jobs, inclusive DY 10%; resubmit before step 5 if the DY tail matters.
5. Luminosity: the 300 fb^-1 projection is not the Summer22EE luminosity.

## Limits
MC only, one era, no systematics, signal counts only matched boson-jet events, requirement list not exhaustive (no b-tag veto, pT(jet)/pT(ll), dR(jet, recoil)), MET not re-derived, electron veto uses cut-based IDs only.

## Decisions (2026-11-24, user)
1. No jet-mass or substructure requirement to reject DY; not before the impact on the EECs is observed.
2. Extra-lepton veto: loose isolated, with the impact-parameter cut. Grid point for step 5: pT > 10 GeV, level 2 (muon loose ID + loose PF isolation; electron cut-based loose in the scan; the selection uses the cut-based veto WP), |dxy| < 0.2 and |dz| < 0.5 (`nx_pt10_L2_ip1`: signal efficiency 0.994, background 0.993, S/sqrt(B) 4.86). Decision (user, 2026-11-24): the selection uses the electron cut-based `veto` working point, assumed to behave like `loose`; not measured (the stored counts add muons and electrons, so it would need a rerun with per-flavour counts).
3. DY tail statistics: no resubmission.
