# Comments and questions on the shower production plan

 - Is it clear whether we should prefer to decay K0S, etc (as in Herwig) or not (as in Pythia)? Obviously in real life they do decay.... is that handled by geant in the detector sim? What charge/flavor would these be reconstructed as?
    > Claude: Stable, as CMS does (cτ > 10 mm), in every program; Herwig is made to match. Geant4 decays them in the detector simulation. Particle flow does not reconstruct V0s: a K0S → π⁺π⁻ inside the tracker gives two charged hadrons of net charge zero (π⁰π⁰ gives photons), and one that decays late, or a Λ, mostly a neutral hadron. A decayed truth can be made later by a decay-only pass over the stored particles (+10% charged particles, momentum conserved), so storing them stable loses nothing. `shower_production/answers_pythia.md` §1.
 - What do you mean Herwig "looses momentum"? Momentum is not conserved? This seems a major concern...
    > Claude: Momentum really was not conserved, and it is a bug of Herwig 7.3.0: in the hard matrix-element correction of t → bW one branch boosts the W through the wrong rest frame. It can only happen when the b precedes the W in the LHE record: 1.61 ± 0.11% of such events (193/12000), 0 of 26 200 with the W first, and swapping the two lines of the same events turns it on and off. The 4M Herwig samples behind the note's numbers are W-first and unaffected; the early re-showers of the b-first `TTsemi` sample are hit, with a ρ₀₀ effect of −0.001 ± 0.004. Herwig 7.2.3 shows nothing only because another bug there disables that correction altogether. The production writes every LHE W-first and checks it (plan 4.1, 4.5). The proposed one-line fix is not compiled or tested; reporting it to the Herwig authors is your decision (plan, decision 8). `shower_production/answers_herwig.md` §1.
 - How are the FSR weights so weak?
    > Claude: Because of our controls, not the method: with oversampling 3 and our threshold the ×½ weight had N_eff/N ≈ 0.1 (0.002 in the earlier test); with CMS's controls (oversampling 10, threshold factor 20) it is 0.66 (×½) and 0.90 (×2). The nominal uses CMS's controls. `shower_production/answers_pythia.md` §2.
 - Can/do we understand the defect with the hadronization weights and the ISR PDF weights?
    > Claude: Yes, both. Hadronisation: the weight is a product over the hundreds of string breaks of a tt̄ event, so ±10% variations are unusable while ±1–3% work; the flavour weights are biased while popcorn is on, and the z weights need `useOldAExtra`; the wild means of the first test were this, at ±10%. ISR PDF: the `isr:PDF:family` spelling silently returns 1, the member lists work, but they vary only the shower's PDF ratios and are not the PDF variation of the hard process. `shower_production/answers_pythia.md` §3.
 - Why are matrix element corrections not recommended? Naively they should be useful right? 
    > Claude: They are useful, they are on, and they stay on: my sentence was badly put. The manual's advice concerns only the global-recoil option, which should be run with them off; our old 'global recoil' sample had them on. Switching them off is a known-worse approximation (ATLAS data reject it; +1.33 ± 0.24 charged particles in the W cone) and remains only as one diagnostic in tier 2. `shower_production/answers_pythia.md` §10.
 - Can we fix the madgraph importance sampling somehow? Is this defect shared between madevent, madspin, vibegraph?
    > Claude: It can be removed empirically, not explained: a gridpack gives ρ₊₊ = −0.0001 ± 0.0004 (massless b, physical value 0) and four times more points per refine iteration +0.0002 ± 0.0003, against −0.0027 ± 0.0003 by default; `sde_strategy 2` and MadGraph 3.8.1 do not help, and the mechanism is still not identified. The defect is not shared: MadSpin draws decays with its own generator and accept–reject against the full matrix element (6M events: +0.00027 ± 0.00021 against the LO +0.00037), and vibegraph is separate code (within 0.0008 of LO). The plan uses MadSpin. `shower_production/answers_hardprocess.md` §1; journal 2026-12-11.

# Variations list

Pythia FSR shower:

 - Why do we need separate FSR runs (ie vs just using the weights)? 
    > Claude: The weights and a run are different variations: the weights leave emissions below the threshold (2.4 GeV with CMS's controls) unvaried and include a compensation term, so ×½ gives +0.80 charged particles in the W cone as a weight and +1.26 as a run. With those two differences removed the weight reproduces the run (−1.36 ± 0.22 against −1.61 ± 0.09 for ×2). Tier 1 has the weights; the explicit runs are deferred to tier 2, as you then decided, with a note that their form needs thought: for CP5 the ×½ run also raises the shower cutoff from 0.535 to 1.07 GeV, and the two published cases with explicit FSR samples (both ATLAS) use α_s points or μ_R ×√2, not ×½ and ×2. `shower_production/answers_pythia.md` §2.
 - What might we learn from the per-branching FSR? Is it physically meaningful/realistic? 
    > Claude: Which branching carries the scale dependence: q→qg carries about 70% of the ×½ shift in the W cone (85% in the decay showers), as CMS found in TOP-20-008. Physically meaningful as a decomposition, free in CPU (they are among the 44 CMS weight groups). The non-singular-term weights are probably inert where matrix-element corrections act (inference). `shower_production/answers_pythia.md` §5.
 - Is it coherent to change the shower cutoff without retuning everything else? Maybe we demote this?
    > Claude: Not coherent: it is tuned together with hadronisation. Demoted to tier 3. (CP5 already sets it to 0.535 GeV; 1.0 GeV moves the W-cone multiplicity by −0.92 ± 0.24.) `shower_production/answers_pythia.md` §6.
 - How physically meaningful is it to play with the g->qq kernel/scale? Maybe we demote this?
    > Claude: One alternative is documented as physical (kernel option 1, against the nominal 4): +0.21 ± 0.20 charged particles; the scale parameter barely matters. One run in tier 2, the scale variation to tier 3. `shower_production/answers_pythia.md` §7.
 - I think we can demote phiPolAsym from Tier 1 --- I am confident the impact will be very small. 
    > Claude: Done: tier 3.
 - What do we expect from the FSR start scale in resonance decays setting? Maybe we demote this too?
    > Claude: Nothing: no setting moves it (decay showers always start at half the resonance mass; the candidate switches give identical events or −0.04 ± 0.06). Tier 3. `shower_production/answers_pythia.md` §8.
 - I agree that the tier 2 and 3 pieces are low-priority
    > Claude: Kept in tier 3.

Pythia recoil, decays, corrections:

 - We definitely need the recoil variations (I wonder whether we should use as default something that is actually recommended...)
    > Claude: Done as you then decided: recoil-to-top is the nominal, the CMS default (recoil to b) and recoil-to-W are tier-1 variations. `shower_production/answers_pythia.md` §17; `Vpol_tt_semi_QUESTIONS.md`.
 - What is "recoilRFUseParents"? 
    > Claude: It chooses which momenta enter the eikonal ratio of the recoil-to-top weight. +0.03 ± 0.06 charged particles with recoil-to-top, no effect otherwise. Tier 3. `shower_production/answers_pythia.md` §9.
 - Do we need the full matrix of ME corrections on/off? 
    > Claude: No: one diagnostic with the correction off in the W decay only (tier 2). `shower_production/answers_pythia.md` §10.
 - Is this global recoil with corrections off piece important? What do you mean by it? 
    > Claude: Global recoil shares the recoil among all final-state partons; it is a device for MC@NLO matching and loses colour coherence, and the manual wants it run without matrix-element corrections. Not a model of our process: tier 3. `shower_production/answers_pythia.md` §10.
 - Is it physically coherent to ever have the "early resonance decays" toggle OFF? 
    > Claude: Neither setting is 'correct' (the manual calls the option 'still primitive'). Off means the W decay products never take part in reconnection; on lets them, which is arguably the more physical extreme, since t and W decay long before hadronisation (inference). On moves the W-cone multiplicity by −0.6 ± 0.3 (default reconnection) and −1.3 ± 0.3 (gluon move). Tier 1 with CP5; with CR1 and CR2 in tier 2. `shower_production/answers_pythia.md` §11.
 - What is the "forceResonance" toggle? 
    > Claude: A second reconnection among the resonance-decay partons only, meant for H → WW → 4q and, per the manual, not for coloured resonances. −0.13 ± 0.22 with the gluon-move model, nothing with the default. Tier 3. `shower_production/answers_pythia.md` §12.
 - I wonder whether the "worst case" reconnection is a good idea... 
    > Claude: Agreed: they are stress tests (the manual's 'worst-case spread'; ATLAS data disfavour the colour-flipped W). Tier 3, outside any uncertainty total. `shower_production/answers_pythia.md` §13.

Pythia: ISR, MPI, beam, color reconnection

 - I think we do need PDF variations. We should figure out how to get them (CMSSW does this). And we should make sure to use the correct up-to-date PDF set
    > Claude: From MadGraph's systematics weights at generation (`use_syst`): they survive MadSpin (checked to 10⁻⁸) but cannot be added to existing LHE. CMS Run 3 uses NNPDF3.1 NNLO (LHAPDF 325300; +2.3/−2.2% on σ); our LHE was NNPDF2.3 LO. The plan regenerates with 325300 and stores its 100 members, the two α_s members and the 7-point scales (plan 4.2). NNPDF4.0 and PDF4LHC21, which CMS also carries, are stored as further weight sets, as you then decided (about 1 kB per LHE event each). Cost 9 ms per generated event. `shower_production/answers_pythia.md` §4.
 - What is this ISR dampening? I'm guessing we can demote (expect ISR effects to be very small)
    > Claude: The Pythia analogue of hdamp: it damps ISR above the hard scale. ±0.1 charged particles in the W cone, 82–89% of events identical. Tier 3. `shower_production/answers_pythia.md` §14.
 - A hadronization off variation seems useful (although I guess it's just covered if we save the pre-hadronization partons in the nominal sample right?), but I'm not sure we need to toggle off ISR, MPI
    > Claude: Right: stored partons with the correct selection reproduce a hadronisation-off run (193 of 200 events identical, the rest explained), so no sample; the selection of the prototype was the wrong one. ISR-off and MPI-off cannot be emulated from labels (the evolution is interleaved); given your doubt they are in tier 3. `shower_production/answers_pythia.md` §15.
 - I think the MPI/ISR settings can be low-priority (beyond the basic ISR scale variations) as we expect very small impact
    > Claude: Done: tier 3; the ISR scale weights are in the nominal.

Pythia: hadronization/decays

 - Lets demote hadronization reruns with tweaked parameters out of tier 1. We can save that rabbit hole for later 
    > Claude: Tier 2, as you then decided; the hadronisation weights at ±1–3% are stored in the nominal at no cost.

Pythia: tunes/showers

 - I think an alt tune might be a good idea, and Monash would be sound. But I don't think we need the monash variations
    > Claude: Monash is in tier 2 (your later decision) without variations. Its hadronisation is identical to CP5's; it differs in FSR α_s (about CP5 with μ_R ×½), PDF, MPI and reconnection range, so it overlaps the FSR-up variation. `shower_production/answers_pythia.md` §16.
 - Lets hold off on the CPN tunes 
    > Claude: Done: tier 3.
 - I think MPI shower weights can be demoted
    > Claude: Done: tier 3.
 - Keep Vincia as a shower comparison, but I don't think we need the full suite of Vincia variations 
    > Claude: Done: Vincia with its own default tune and with CP5 hadronisation in tier 2 (your later decision), no Vincia variations.

Herwig: 

 - I think we can demote the Herwig evolution scheme variations for sure
    > Claude: Done: tier 3.
 - What is this colour-partner variation? How important do we expect it to be? 
    > Claude: Which colour-connected partner sets the angular-ordering scale of an emission. `Maximum` takes the widest-angle partner; it is untuned and disfavoured by data according to the release note. Its extra jet mass and constituents (+3.2 GeV, +2.4) come from wider-angle ISR and vanish without ISR; a one-moment proxy (+0.06 ± 0.06) does not reproduce the earlier −0.13 fit shift, which would need the full fit. Tier 3. `shower_production/answers_herwig.md` §2.
 - What do these kinematics reconstruction variations do? Do we expect them to be important? 
    > Claude: How the momenta are put on shell after the shower. The defaults are right for LHE input; the alternative set exists for MC@NLO matching (`General` measured −0.012). One sample in tier 2. `shower_production/answers_herwig.md` §3.
 - Is there a recommendation about the ME corrections in Herwig? 
    > Claude: Keep the default (on, hard plus soft). The analogue of Pythia's corrections-off test is `HardEmission None` (tier 2); the POWHEG-style decays give weight problems and are unusable as they are. `shower_production/answers_herwig.md` §4.
 - Cf questions from Pythia about cutoff scale
    > Claude: Same answer: pT_min is tuned jointly with α_s and the cluster parameters. Tier 3. `shower_production/answers_herwig.md` §5.
 - Lets demote spin correlations, for the same reason as Pythia. 
    > Claude: Done: tier 3.
 - Similarly lets demote the detailed Hadronization tune variations
    > Claude: Done: tier 3.
 - Color reconnection is probably important, lets keep that
    > Claude: Kept. Only Baryonic (the default) is tuned in 7.3; the alternative with a tune is Plain with the CMS CH3 parameters; it and reconnection off are in tier 2 (your later decision). Neither card has run standalone yet (pilot 5.4). `shower_production/answers_herwig.md` §8.
 - Dipole shower (with the appropriate tune for an apples-to-apples) is a good idea
    > Claude: Tier 1. The card runs (2000 events, none flagged, 1.1 s per event, three times the angular-ordered shower). Caveat: its tune is the 7.2 dipole tune on top of the 7.3 cluster model, so it is not fully apples to apples. `shower_production/answers_herwig.md` §6.
 - If we can get the tune for angular-order + lund hadronization, that would be another good idea
    > Claude: A tune exists (Divisova et al., arXiv:2509.02348) and the card runs, but our mapping of it is a draft with five points unverified (plan, pilot 5.4). Tier 2 (your later decision), after pilot 5.4 verifies the mapping. `shower_production/answers_herwig.md` §7.

Other programs: I think we hold off for now

> Claude: On hold: tier 3.


ME level:
 - PDF variations very important
    > Claude: In: see the reply on PDF variations above (plan 4.2).
 - Vibegraph:
     - It seems like including EW ttbar is probably a pro not a con for vibegraph (is EW production included in the CMS POWHEG?). What is the rate for it? I imagine very smalll.
        > Claude: Small: 0.069% of the LO rate inclusively and 0.105% for pT(t) > 200 GeV, with zero interference with QCD at tree level. Not in CMS's Powheg hvq (from memory, not checked). Neither a pro nor a con for the SM measurement; a pro for the EFT weights, since the colour-singlet four-quark operators interfere only with it. `shower_production/answers_hardprocess.md` §2.
     - Are the duplicated events a bug? If so write a small report so that we can share with the vibegraph authors
        > Claude: Not a bug: a documented feature. vibegraph writes an event above its channel maximum floor(w) or floor(w)+1 times to keep σ unbiased, and flags the copies. 0.28% of records inclusively, 0.57% with the cut; N_eff 0.983–0.993 N; no effect on paired showering. No report. `shower_production/answers_hardprocess.md` §3.
     - Is the communication with Herwig a bug? If so same as above
        > Claude: Not a vibegraph bug: Herwig sums XMAXUP over the processes of the `<init>` block and doubles a MadGraph file with two subprocesses in the same way. Only Herwig's quoted σ is affected; our scripts take σ from the LHE. No report. `shower_production/answers_hardprocess.md` §4.
     - Is it possible for the EFT pieces to impact also the colour flow, top width, ME corrections? 
        > Claude: Yes, all three. Top width: every operator in the decay changes it (C_tW = 1: −15.6%), so fixed-width weights carry a rate factor, correctable per hypothesis; normalised decay shapes are unaffected. Colour flow: changes for C_tG (about 1% of the gg events at c = 1; a sample generated there differs from reweighted SM events by 4σ in the forward and backward bins) and for the colour-singlet four-quark operators (an estimated 1% of all events at c = 1); reweighted SM events keep the SM flow. Matrix-element corrections of the shower stay SM: order α_s of the operator's effect, not measured. These limits are stated in plan 4.2. `shower_production/answers_hardprocess.md` §5.
     - Can we just use vibegraph for reweighting against shared LHE events? That might be the biggest win... 
        > Claude: Yes, and it is the route the plan takes. vibegraph's command line cannot reweight an existing file, but the MadGraph standalone of the same SMEFTsim process reproduces vibegraph's exact weights for the 86 hypotheses to 6×10⁻⁸ (with the top width set to zero; at the physical width it is off by up to 1.2×10⁻³), and on MadSpin events it gives the ρ₀₀ slope in C_tW +0.0637 ± 0.0057 against the analytic +0.0608. Cost 0.29 s per event for the 86 hypotheses. So: MadSpin events, every shower variation, EFT weights on all of them. `shower_production/answers_hardprocess.md` §6.
 - Powheg: lets do a quick pilot check that (a) we can run powheg with a reasonable runcard (b) the outputs make physical sense and (c) evaluate the costs, available cuts, ... 
    > Claude: Done. (a) The CMS Run 3 gridpack runs as shipped (9.5M events). (b) Production sensible (762 pb), but the decays Powheg generates itself miss LO: wrong-helicity population +0.00244 ± 0.00015, ρ₀₀ −0.0019 ± 0.0003. (c) 8.0% pass the W cut, about 40 ms per passing event with 9 weights ([E] 0.55 s with CMS's 884); no generation cut that helps, so filter before the shower. Your follow-up (undecayed Powheg with MadSpin decays) is running as a pilot. `shower_production/powheg_pilot.md`.
 - It would also be nice to have a rough sense of whether the NLO corrections in powheg are important
    > Claude: Large for spectra (Powheg/LO shape ratio 1.17 at pT(W) 300–400 GeV), small for the W spin: the kinematic-truth ρ₀₀ of the boosted W moves by −0.0026 ± 0.0004, Re D by −0.0066 ± 0.0007, below the 0.01 target. Not judged: the Powheg emission falls inside the W cone in 2.5% of boosted events. `shower_production/powheg_pilot.md` (d).
 - I'm guessing we can't do any EFT stuff at NLO? 
    > Claude: Partly possible, not usefully: SMEFT@NLO gives NLO QCD production with MC@NLO matching, but no CP-odd operators, tree-level decays only and another flavour and input scheme; nothing gives Powheg hvq with EFT. An NLO/LO k-factor of the leading interference terms at fixed order is a cheap option, not planned. `shower_production/answers_hardprocess.md` §7.
 - Can we use Powheg to just get per-event k factors from the madgraph LHE (or something along those lines)? 
    > Claude: No: Powheg's reweighting works only on its own events. The substitute, a 2D kinematic reweighting of the LO events to Powheg, changes ρ₀₀ by at most 0.0004 and does not reproduce the −0.0026. `shower_production/powheg_pilot.md` (e).

Outputs:
 - Do we need to store the detailed hadronization history? I imagine we could save a lot of space if we do not...
    > Claude: No history is stored. Per particle there are two small integers (its string or cluster, and the parton system behind it) inside the 11.8 kB per event; the partons entering hadronisation (+3.4 kB) only in the nominal. The real lever on space is the precision: 4.5 kB per event quantised as in MiniAOD, which you then chose (truth, weights and the nominal's partons stay in float32).
 - We should make sure our truth information is consistent between all programs (ie before/after PS recoil, ...)
    > Claude: Two levels, defined identically for every program (plan 4.3): the hard process as in the LHE record, before any shower (the reference of ρ and of the pairing guard), and the last copy of t, W and b after all recoil. The first is checked to agree between programs event by event, the second by closure tests in each program (plan 4.5).
 - We probably only need to store the pre-hadronization partons in the nominal sample
    > Claude: Done: nominal only.

Staging:

I think we should restructure the staging as follows:

Tier 1: A subset of today's tier 1 (modulo the above comments) which establishes a ***minimal*** set of variations that we can start work with. This probably includes only:

> Claude: As you then fixed it (plan 3.1), 11 samples: Pythia nominal, reseed, recoil to b (CMS), recoil to W, CR1, CR2, early resonance decays, CP5 up and down; Herwig nominal and the dipole shower with its tune. Vincia, Monash, the Herwig reconnection sample and Lund after Herwig are in tier 2. All weights (FSR global and per branching, ISR, hadronisation, PDF, scales, EFT) ride on the nominal. First at 4M passing events: 2 800–3 100 CPU-hours with the pilots, and 0.35 TB quantised.

Tier 2: The remainder of today's tier 1 (modulo the above comments) with the expanded set of variations to fully cover and understand all of the possible systematics 

> Claude: Plan 3.2: 29 samples.

Tier 3 and below: the rest, with the expectation we never run them unless they are needed as spot checks based on what we learn from tiers 1 and 2. 

> Claude: Plan 3.3.


Our target should be to understand every effect to approx 0.01 on the relevant spin density matrix parameters. 

> Claude: Taken as: σ of each paired shift at most 0.0025, so that 0.01 is a 4σ effect and 95% of the rows without a true effect are bounded below 0.01. For ρ₀₀ from the one-point set that needs about 12M passing events per row (σ 0.0023; 4M gives 0.004), for Pythia and Herwig rows alike. For the other parameters and estimator sets the σ is not measured yet (the other sets are 1.2–2 times less precise at 400k, one Vincia set 3.3 times), so the size of the second step is fixed after the error-scale pilot and step 1. Proposed: 4M first, then extend (plan 4.7; each further 8M events for tier 1 cost 5 200–5 900 CPU-hours).


Resolved category: I think we should at least generate some nominal MC for the resolved category. Please give a quick estimate also of the cost of running the full Tier 1 on the resolved category. 

> Claude: As you then decided, the full tier 1 runs on it in step 1, on 4M inclusive events (no pT(t) cut, no W filter). The nominal alone would be 110 CPU-hours and 60 GB (430 with EFT weights). The full tier 1 on it costs the same as for the boosted category per event: 2 600–3 000 CPU-hours and 0.35 TB at 4M, and 5 200–5 900 CPU-hours and 0.7 TB for each further 8M. Caveat: no estimator has been benchmarked in the resolved category, so the events it needs for 0.01 are not known; the nominal sample is what will tell (plan 6, decision 6).

# Follow ups

 - Do we understand why POWHEG decays don't agree with expectation? Are there actual NLO corrections to the decays that are worth worrying about? 

    > Claude: Two different things. (1) The offset of Powheg's own decays is not understood and is not NLO physics: hvq decays its tops at tree level (`ttdec.f`: hit-and-miss on the tree-level production × decay amplitude), so it should reproduce LO, and for an on-shell top the helicity fractions cannot depend on the production. Excluded: lepton and quark masses. Suspected, not shown: the hit-and-miss bound, hard-coded and exceeded in 1.3% of the events, and the sampling of the virtualities (`shower_production/powheg_pilot.md` (b)). The undecayed-Powheg-plus-MadSpin pilot is the settling check for 'is it the decay generation'; isolating the line in `ttdec.f` would need a rebuild of hvq with a larger bound, which I have not planned. (2) Real higher-order corrections to the decay exist and are of the size of our target: at tree level F₀ = 0.7025, F₋ = 0.2971, F₊ = 0.00036 (m_t = 175 GeV), and at NNLO in QCD F₀ = 0.687, F₋ = 0.311, F₊ = 0.0017 (m_t = 172.8 GeV), as quoted in arXiv:1005.5382 from the NNLO calculation of Czarnecki, Körner and Piclum (I read the quotation, not yet the original). After allowing for the different m_t that is about −0.011 on ρ₀₀ (my arithmetic). None of our hard processes has it (MadSpin, vibegraph and Powheg hvq all decay at tree level). Part of it is real gluon emission in t → bWg, which the shower generates with its matrix-element correction, so the W helicity measured after the shower may already carry some of it; how much is not known. I am measuring that on the existing samples (leptonic W, before and after the shower, against LO) and will report; it bears on what we call the truth, not on the list of variations.

 - Does the POWHEG + madspin setup miss out on NLO corrections to the decay/decay products that would otherwise be simulated by powheg? 

    > Claude: No. Powheg hvq has no NLO correction in the decay: its decays are tree level with spin correlations, the same approximation MadSpin makes (both take the tree-level tt̄+jet matrix element at the event's kinematics when the Powheg emission is there). Radiation in the decay comes from Pythia with its matrix-element correction in both cases. NLO corrections in the decay need other generators (Powheg's `ttb_NLO_dec` or `bb4l`; from memory, not checked, and neither is the CMS nominal).

 - Please make a fix to put the b back on mass in the powheg+madspin flow. 

    > Claude: In progress: the pilot's agent has the instruction (restore the b mass of the production b after MadSpin with momentum conserved to 10⁻⁶ GeV and the top decay angles untouched; verified by the Pythia warning rate going back to that of undecayed events, 0–1 per 10k). Result with the pilot report.

 - Do we need to worry about the Pythia xPDF=0 messages? 

    > Claude: No. The message comes from `SimpleSpaceShower::pT2nearThreshold` (Pythia 8.317 source, line 1580): when the backward evolution of an incoming c or b quark reaches its mass threshold and the gluon PDF it should turn into is zero at that x, the routine returns without a branching for that step. One event in 5 000–10 000, the same for Powheg events with and without MadSpin and for MadGraph events when showered with the veto; the event is kept and only that ISR step is affected.

 - Can we run the (a) filter before the madspin decay -> save a lot of compute? 

    > Claude: Not the W filter itself (the W momentum exists only after the decay), but a cut on the pT of the top that will decay hadronically does most of it: pT(W) > 180 GeV needs pT(t) above about 153 GeV for on-shell t and W (my kinematics: the largest pT(W) is γ(p* + βE*) with p* = 65 GeV, E* = 105 GeV). The MadGraph route already cuts at pT(t) > 150 GeV at generation. For Powheg the same cut on the undecayed events, with a margin for the off-shell tails and for the small momentum reshuffling MadSpin does, would cut its cost per passing event by about three (27% of such events pass, against 8% without the cut). The pilot is asked to measure the safe threshold: the lowest undecayed pT(t) among the events that pass the W cut.

 - Can we use the CH3 tune for Herwig instead of the nominal one? 

    > Claude: Possible, with a caveat that makes it your call. CH3 is CMS's tune of Herwig 7.1/7.2: the MPI parameters and the Plain reconnection probability, with the 7.1 hadronisation. Three ways to have it: (a) Herwig 7.3.0 with its own default tune (what tier 1 has now: self-consistent, the authors' tune, Baryonic reconnection); (b) Herwig 7.3.0 with a CMS-like card (CH3 MPI parameters and PDF, Plain reconnection at the CH3 probability, the Q² scheme, α_s 0.118): it runs (10 000 events, none flagged), but it is a hybrid, CH3 parameters on top of the 7.3 cluster model they were not tuned with, and not validated against underlying-event data; (c) Herwig 7.2.x with CH3, exactly CMS's setup, but there the hard correction of t → bW and W → qq̄′ is switched off by a bug (7.2.3 minus 7.3: W-jet mass +1.6 ± 0.5 GeV, constituents +4.3 ± 0.4), which is a poor reference for W jets. My recommendation: keep (a) as the Herwig of tier 1 and add (b) to tier 2 as the CMS-like point (it is also the centre the CH3 up and down samples need); if consistency with the CMS Herwig samples matters more to you than the authors' tune, swap them. `shower_production/answers_herwig.md` §1.1, §4, §8.

 - For the EFT just a check of my understanding: we can reweight post-hoc, but we will be missing some of the effects (eg different color flow), and those missing effects would only be visible in dedicated runs? 

    > Claude: Yes, with one refinement: the width effect on the rate does not need a dedicated run. The rate factor from the top width is a known number per hypothesis and is corrected in the weights. Not in the weights, and visible only in a sample generated at the non-SM point: the colour flow (C_tG: about 1% of gg events at c = 1; the colour-singlet four-quark operators: an estimated 1% of all events) and the top line shape. Correction to my first version of this reply: the shower's matrix-element corrections (order α_s of the operator's effect) stay SM in a dedicated sample too, since they are Pythia's own SM matrix element; no run of ours recovers them. A dedicated run is cheap: vibegraph generates at a non-SM point with the right width and colour flow in about 2 CPU-hours, plus the shower. `shower_production/answers_hardprocess.md` §5.
