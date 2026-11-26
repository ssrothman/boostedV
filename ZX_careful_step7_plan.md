# ZX_careful step 7: E2C of jet constituents, opposite hemisphere and whole event

Status: DRAFT 2026-11-26; first stage (histograms + demo plots, user: "first just build the histograms and make some demo plots"). Inputs: step-6 merged NANO (`ZX_careful_step6_plan.md`), selection `ZX_careful_step4_summary.md`.

## Variants (6)
Particle sets: AK8 jet constituents (`RecoJetConstituents`, PUPPI weight applied), opposite hemisphere (`RecoEvtAllJet<ch>Constituents` with |dphi(particle, Z)| > pi/2), whole event (same table, no hemisphere cut). Each with charged only (`charge != 0`) and charged + neutral. The event tables already exclude the channel's selected leptons (check: min dR of the particles to the Z leptons).
Decisions (user, 2026-11-26): x = pT(jet) dR; E2C weights pT_i pT_j / pT(jet)^2 for all variants; hemisphere = dphi(particle, Z) > pi/2; reco, all 18 samples; first look = plots only.
Mine (to confirm): event-table particles are PUPPI-weighted (`puppiWeightRaw`, pT and E scaled, weight 0 dropped) like the jet constituents; without it the pileup would dominate the whole-event E2C.

## Selection
Step-4 settled: channel selection (Zmumu first), settled jet (`cf4_clean`, pT > 200, |eta| < 2.4), pT(ll) >= 150, extra-lepton veto `nx_pt10_L2_ip1` = 0. Signal = selected jet is the boson jet (`isBoson`); weight Generator_weight x Pileup_weight, normalised offline with sum w, xsec, lumi.

## Code
`analysis/e2cStudy.py` (per sample, fine-dR histograms and x = pT dR histograms per variant, per pT(jet) bin, signal/other class; condor-able like bkgStudy), `analysis/e2cPlots.py` (demo plots). Output of a local demo on a few files per sample first.
