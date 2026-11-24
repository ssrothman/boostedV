Throughout: can we add error bars to the plots?

A.5.1
 - I agree with the proposal for the trigger sets to use.
 - For thresholds lets use 27 (muons) and 33 (electrons) GeV as the leading-lepton thresholds (3 GeV above the lowest unprescaled single-lepton trigger)
 - For sub-leading thresholds I think 15 GeV is reasonable for both flavors. 
 - It would be nice to heave Figure 5 with finer binning to validate the threshold choice. 
> **Reply:** Done, agreed. Fig. 5 is replaced by `leptonTriggerFine.pdf` (1 GeV bins, 10-60 GeV, leading dressed gen lepton). Muon OR: 0.90 at 27 GeV, 0.94 at 30, 0.96 at 33, 0.98 above 40; Ele30 alone is 0.76 at 33 GeV, the OR of the six paths 0.88. The muon efficiency is still rising by ~0.06 between 27 and 33 GeV, so 27 sits on the shoulder of the turn-on, not on the plateau.

A.5.2
 - Fig 6: 
     - Can we also show the rate with which we get situations where at least one reco muon is not a prompt muon at all? 
     - Can we reproduce the dxy cut column with a baseline selection that doesn't crater at high pT?
> **Reply (Fig. 6):** Two items. (1) Done: split of the fake yield into prompt-but-not-the-Z-pair and with-a-non-prompt-lepton (separate rows of `leptonSel_mu.pdf`); the non-prompt pairs are what the loose ID removes, the prompt-wrong pairs do not change with ID. (2) Done: the dxy/dz study is on four baselines that do not crater (loose, medium, loose+MiniIso, high-pT+MiniIso; `leptonSelIP_mu.pdf`, Table muip). With the loose ID it costs 0.4 points at low pT and nothing above 100 GeV, and removes 0.7% of the fakes; on the high-pT ID it changes nothing.
 - What dxy/dz cuts did we use? 
> **Reply:** |dxy| < 0.2 cm and |dz| < 0.5 cm on both muons (the cuts contained in the high-pT ID, which is why they do nothing there). Applied to the stored pair (a second pair that would pass is not recovered).
 - Did we experiment with the partner-aware isolation? If we didn't, can we? Please add it
> **Reply:** We had not; now done (`leptonSelIP_mu.pdf` centre and right, Table mupart; PF iso < 0.25 and < 0.15, with and without the PF candidates within dR 0.1 of the other lepton). It changes the pair efficiency only above 400 GeV (loose ID, 0.25: 0.881 -> 0.897 at 600-1000 GeV), fakes unchanged. It does not make PF isolation competitive with mini-isolation (0.946 / 0.881 at 600-1000 GeV for the loose / high-pT ID).
 - Why do the electrons plateau nowhere near 1?
> **Reply:** Even with no ID the pair efficiency is 0.86-0.90. In 467 gen Z->ee events of the nominal acceptance in the MiniAOD test files, both gen electrons have a reco electron within dR 0.1 in 93.8%, SC acceptance 98.6%, charge 98.6%: 0.90 overall (muons 0.994). The ~6% reconstruction loss is not explained further (not studied).
 - Why are the electron IDs so inneficient? Is that expected?
> **Reply:** Yes, expected. EGM's MC efficiency of the medium WP is 0.87-0.90 per electron at 45 GeV; 0.86 x 0.88^2 = 0.67, the observed medium pair efficiency is 0.66-0.73.
 - Am I reading the plots correctly that the electron loose ID rejects more background than the electron medium ID?
> **Reply:** No: medium rejects more (0-100 GeV fake pairs/fb^-1: none 3253, veto 1863, loose 1675, medium 1395, tight 1057), at 9 points lower pair efficiency than loose (0.661 vs 0.754). 
 - It seems like the current best is:
     - muons: loose ID + dxy/dz cut, maybe + loose miniIso
     - electrons: just the loose ID?
     - Do you agree?
 - Obviously to be adjusted down the line if the background is overwhelming
> **Reply (nominal selection):** Muons: agree with loose + dxy/dz + MiniIso as one candidate, shown next to high-pT + MiniIso (A.5.5 asks for the latter) — loose+ip+MiniIsoLoose 0.963/0.963/0.965/0.961/0.946 efficiency, 2478 fakes in 0-100; high-pT+MiniIsoLoose 0.941/0.940/0.941/0.933/0.881, 2416 fakes. I have not chosen; the decision is yours. Electrons: loose has 9 points more efficiency than medium for 20% more fakes; A.5.5 says medium baseline and I follow that.

A.5.3
 - I think our choice of thresholds is just set by the triggers
 - Lets take a nominal mass window of +-20 GeV, and see if the nonresonant background forces us to narrow it. 
> **Reply:** Done, nominal +-20 GeV. Window scan +-10 to +-30 (Table win, `leptonPair_{mu,el}.pdf`): the fake yield is proportional to the window width (1249 / 1866 / 2478 / 3077 / 3662 for loose-ID muons, 0-100 GeV); +-20 -> +-10 loses 5.5 points of efficiency and halves the fakes. Whether to narrow is for the later steps.
 - Can we remake Fig 8 with a baseline selection that doesn't crater at high pT? 
> **Reply:** Done (loose+MiniIso+dxy/dz and high-pT+MiniIso muons, medium electrons; thresholds dropped from the study). Note: all muon window variants show a 2-4 point efficiency dip in the 150-200 GeV bin; not investigated (coincides with the inclusive/PTLL slice hand-over).
 - Seems clear we should keep the charge requirement
> **Reply:** Kept. Removing it gained at most 0.009 efficiency for +1.6% (mu) / +1.2% (e) fakes on the old baseline; second production (DY pairs without a true Z, candidate A muons, medium electrons): removing it leaves the muon efficiency unchanged and adds 6% fakes in the first pTll bin (29% in the second); for electrons +0.7 to +1.4 points of efficiency for +26% fakes (first bin). Kept (Table pairb).
 - 

A.5.4
 - Fig 10 is a bit hard to parse. 
    - I don't see the mu_pf curves anywhere, is that a bug?
> **Reply:** Not a bug: in MiniAOD the pat::Muon momentum is the TuneP momentum (agrees with tunePMuonBestTrack() to <1e-7; 589 muons), so mu_pf and the uncorrected hybrid are the same quantity and the curves coincide.
    - Is the bvest setup the ***uncorrected*** hybrid scheme? This is highly surprising
> **Reply:** Yes, and it is expected: the POG corrections smear the simulation to the data resolution, so the corrected collections are wider than the uncorrected one against the generator. Uncorrected is the narrowest, not the one to use. (That the corrections are what adds the smearing is consistent with the curves but was not checked separately.)
    - Are the pF and tuneP curves corrected or uncorrected?
> **Reply:** mu_pf: uncorrected. mu_tunep: corrected (mu_hybrid uses tune-P above 200 GeV, so they agree there). mu_hybrid: corrected. mu_hybrid_nocorr: uncorrected.
    - Are we taking just the tuneP pT? Or also the tuneP direction? ***Can*** we test the tuneP direction?
> **Reply:** The whole four-vector: pt, eta, phi of the pat::Muon equal the TuneP ones, so a direction test is moot.
    - I think it might be clearer to have fewer curves per figure. Maybe by divinding the current Fig 10 into multiple figures. 
> **Reply:** Done: schemes and reference levels in separate figures (width and median each; at most 4 curves).
 - Does the EGM setup also apply a correction or is it only a smearing? 
> **Reply:** Smearing only in MC (the scale correction is data only and is not implemented in ElectronCorrectionProducer).
 - Are we dressing the reco leptons? If so with which scheme? This is something that clearly needs to be studied and is a gap in the current study. 
> **Reply:** No: the first production's reco leptons are bare. Gap closed in the design: the second production (CRAB tag 20261122_zxcareful-step2b2, DY only) stores none / PF-photon cone 0.1 and 0.3 / POG FSR recovery, with the pair four-vector from the dressed leptons and thresholds/ID/iso on the bare ones. Analysed (162 of 169 jobs merged): against the dressed generator pair, cone 0.1 and FSR recovery move the muon pair-mass median from -0.19% to -0.08% / -0.11% (100-150 GeV) and reduce the 600-1000 GeV widths by ~5%; cone 0.3 over-corrects (+0.56%, width 2.08% vs 1.65%); electrons change <0.07 points. No effect on efficiency (<= 0.003). Which scheme to use is not decided (AN A.5.5).


A.5.5
 - Trigger: I agree
> **Reply:** Trigger sets recorded in A.5.5.
 - Muons: I agree. high-PT + mini iso, plus a dxy/dz cut (unless such a cut is already embedded in the high-pT ID?)
> **Reply:** The high-pT ID already contains |dxy| < 0.2, |dz| < 0.5 (measured: identical to the digit with and without). A.5.5 lists both muon candidates; decision open.
 - Electrons: Lets take the medium as the baseline for now
 - Pair: Lets take: 
     - Thresholds from the trigger
     - Window +-20 GeV
     - Pair choice: closest to the Z mass
     - muon collection: whatever fully-corrected best collection is from A.5.4 once the gaps in that study have been closed
> **Reply:** Corrected hybrid; the second production shows the uncorrected and corrected tune-P collections give the same pair efficiency within 0.001. Dressing comparison: see A.5.4 reply above.
     - impact parameter cut: yes
     - Charge requirement: yes
     - Delta-R requirement: no 


Main open items:
 - We should do a small study of the partner-aware isolation
> **Reply:** Done (A.5.2, Table mupart).
 - We need to investigate dressing and different dressing schemes
> **Reply:** Done (AN A.5.5, per-lepton rates and dressing). The production was stopped with 7 of 169 jobs missing. Electron thresholds are now 33/15 GeV in the reco-level acceptance of the second production (`leptonStudy.py --electron-lead 33`); medium efficiency unchanged, DY fakes +6% in the first bin vs 35 GeV.
 -
New finding (second production): the |dxy|<0.2, |dz|<0.5 cm cut removes 21% (muons, loose ID) and 28% (electrons, loose ID) of the prompt candidates at 5-20 GeV, almost all by |dz| (inclusive DY; both leptons of an event fail together in 96% of the cases). A wrongly chosen primary vertex would do this; not tested. At pair level it costs 0.4 points.
