# Step 2 rework plan (from step-2-human-review-1.md)

Status: executed 2026-11-21 (all steps done; AN A.5.1-A.5.6 filled, first-pass results removed). Approved 2026-11-21. Step 1 (A.2 inventory table, A.3 trigger table, A.5 skeleton) done; ZZ resolutions dropped (LHE_Vpt unusable there); "hard" is its own reference level, no LHE-level leptons; pT(l) bins 5,10,20,30,50,100,200,400,1000.

## Contents
1. Conventions
2. Findings that constrain the plan
3. Work items per AN section
4. Order of work
5. Open questions

## 1. Conventions
- Selection efficiencies and fake rates (including the single-lepton ID/isolation variants, evaluated on pairs) vs pT(ll); only the single-lepton resolutions (true-pair leptons) are in pT(l).
- Trigger and ID/selection efficiencies use one common denominator, defined to equal the reco-level acceptance
  (kinematic cuts of the nominal pair), so they can be multiplied.
- Resolutions, for each reference level (hard, dressed, undressed) and for single leptons (in pT(l) bins) and dileptons (in pT(ll) bins):
  (reco - gen)/gen of pT; DeltaR(reco, gen) of the lepton direction, resp. of the dilepton axis (direction of the dilepton
  3-momentum); dilepton only: (reco - gen)/gen of the mass and the resolution of the lab-frame opening angle between the two leptons.
- Single-lepton pT thresholds follow the trigger choice: a few GeV above the threshold of the lowest-threshold trigger in the OR,
  i.e. on the trigger plateau. The threshold scan of A.5.2/A.5.3 is therefore done after A.5.1.
- Reference levels: dressed, undressed (post-FSR), hard-process (see 2.).

## 2. Findings that constrain the plan
- LHE leptons are NOT stored (`storeLHEParticles=False`; only LHE Vpt). `GenZllProducer` stores "hard" (Z daughter before FSR,
  from the gen record), "post" (undressed) and "dress" leptons. So the LHE-level reference is available only as LHE Vpt (pT of the
  dilepton); hard-process leptons are the closest lepton-level proxy. To be stated in the AN as such. Real LHE leptons would need
  re-production (storeLHEParticles) - not proposed unless you want it.
- "hard" vs LHE: not identical. In DY 400-600 (first NANO file, 200k events) hard-pair pT / LHE_Vpt has median 1.000 and
  5-95% range 0.976-1.029; only 16% of events agree to 1e-3. Cause not verified (hypothesis: Pythia recoil from the shower
  changes the hard-process copy). LHE_Vpt is not comparable in ZZ (ratio 5-95%: 0.35-4.4), presumably because it is defined for a
  single V in a two-boson event (not verified).
- Current trigger efficiency is vs leading dressed gen lepton pT, with a per-flavour gen acceptance not tied to the reco one;
  only trigger-set sums and per-path counts exist, no joint bit patterns.
- (Superseded by the pair-level decision in A.5.2 below.) Per-lepton tables (LepStudyMu/El) hold only leptons that are in the selected
  pair of at least one variant, and gen leptons are stored only for the Z (GenZ). Earlier decision (user, 2026-11-21): the single-lepton study (A.5.2) uses the stored population, i.e. all
  leptons that pass the loosest selection (the selected pair of mu_id_none / el_id_none), prompt or not, and NOT only leptons of true Z
  pairs; no new production. The text must state this: efficiencies are conditional on the lepton being in the loosest variant's pair
  (thresholds, mass window, pair choice, object cut pT > 5 and |eta| < 2.4/2.5), and leptons outside it (below threshold, not chosen
  in multi-lepton events) are not counted. Prompt = genClass 1 or 2; efficiency = prompt candidates passing / prompt candidates;
  misID rate = non-prompt (genClass 0, 3, 4) candidates passing / non-prompt candidates, plus the yield per event.
- Stored per-lepton decisions: muon idLoose/Medium/Tight/GlobalHighPt/TrkHighPt, tkRelIso, pfRelIso04, dxy, dz, pT collections;
  electron cbVeto/Loose/Medium/Tight, sieie, hoe, r9, scEta. NOT stored per lepton: muon mini-isolation and the electron MVA decisions
  (they exist only as pair variants), so the single-lepton plots cannot show them.
- Resolution histograms exist for the pair pT and mass vs dressed gen only; no lepton-level, DeltaR or opening-angle ones.

## 3. Work items per AN section
A.3: triggers as a table (no analysis needed).
A.2: open with a table of the sample inventory (xsec, events, jobs, missing).
A.5.1 trigger:
 - efficiency vs pT(ll), denominator = reco acceptance; one curve per path + OR curve(s) per flavour;
 - joint bit-pattern counts over all 15 paths -> overlap matrix (does path B ever fire without A?), inclusive and in pT(ll) bins;
 - proposal: lowest-threshold member of each overlapping family.
A.5.2 single-lepton selections (DECISION 2026-11-21, supersedes the per-lepton study): studied at pair level with the existing
 production. The ID, isolation and dxy/dz variants (one lepton cut changed at a time, pair setup fixed) are shown as efficiency
 (true Z pair / generator Z in the reco acceptance, vs dressed generator pT(ll)) and fake rates (wrong, not-lepton pairs, vs reco
 pT(ll), per event of the sample, for the backgrounds without a Z). Several variants per plot. Variants whose decision is not
 stored per lepton (mini-isolation, MVA) are therefore included. The text states that the selection is evaluated on pairs.
A.5.3 dilepton selection: Z(ll) efficiency and fake rate vs pT(ll) for pair choice, thresholds, mass windows, jets/b2b/extra-lepton
 vetoes, per sample group. Existing per-sample tables go here.
A.5.4 resolutions: leptons in pT(l) bins (pT, DeltaR); dileptons in pT(ll) bins (pT, DeltaR, mass); muon momentum collection and
 electron smearing schemes; effect of those on efficiency/fakes; references dressed / undressed / hard (+ LHE Vpt for pT(ll)).
 The "DeltaR > 0.1" item (gen-reco matching and dressing cone) goes here as a matching-sensitivity check.
A.5.5 proposed final setup (after your decisions).
A.5.6 (follow-up) full 95-variant tables (existing).

## 4. Order of work
1. A.3 table, A.2 inventory table, AN restructure into A.5.1-5.6 skeleton (no analysis) - commit.
2. Extend leptonStudy.py `--json`: pT(ll)/pT(l) binning, joint trigger bits, per-lepton rows, DeltaR and multi-reference resolution
   histograms; unit tests with mutation checks; chunked and additive as now.
3. Rerun the 18 samples (no new production; ~hours); regenerate JSON.
4. Plot scripts (make_step2_results.py) per section; AN text; commit per section; check in before A.5.5.

## 5. Open questions
- Is hard-process lepton level (not LHE record) acceptable as the "LHE-level" lepton reference, with LHE Vpt for pT(ll)?
- DeltaR(reco, gen) for dileptons = DeltaR of the reco pair axis to the gen pair axis (assumed).
- pT(l) bins for leptons (open): same edges as pT(ll) (0,30,50,100,200,400,1000)? Proposal: finer at low pT (e.g. 5,10,20,30,50,100,200,400,1000).
