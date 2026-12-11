# Decisions and follow-ups

Please fix the Herwig truth bug. In general, we should never just accept bugs, but should always either fix them or when this is not possible implement a workaround. 

> Claude: Fixed (`gen/vpolhepmc.cc`): Herwig writes each boson's decay products with their hard-process momenta even after the shower recoil has moved the boson; they are now moved with it by Pythia's convention (one boost taking the old onto the new momentum; the independent review caught a first version that added a Wigner rotation). The records now refuse any boson with W != d1 + d2 (was 20-270 GeV off, now 3e-4 GeV). The Herwig samples were reshowered. The truth used everywhere is now the hard process (LHE), identical for Pythia and Herwig (AN, Simulation).

You can try to install and run brilcalc, but I worry that it will not work. If you can get it to work that would be useful and exciting. 

> Claude: Installed (brilws 3.9.4) and run: 2022 34.8, 2023 28.3, 2024 109.9 fb^-1 recorded (golden JSONs, normtag_PHYSICS; AN appendix Luminosity, `make_lumi.py`). 2025 cannot be computed from the LPC: normtag_PHYSICS has no 2025 runs, the web cache has no 2025 data and the offline database needs lxplus (Oracle); the AN quotes 2022-2024 (173 fb^-1) and says so (QUESTIONS 5).

When we scale out for the next step give me a detailed list of all the cross-sections we need and I will look them up. 

> Claude: The list was AN appendix Cross sections (`make_xsec.py`). Your values are now in `analysis/xsec.yaml` (source: you, 2026-12-03) and all pilot samples are normalised; W+jets dominates the first selection step and is a few per cent after the b tag and the window.

Please incorporate those results/simulations/etc which you say were still in flight when this draft was finalized. 

> Claude: Done for the generator-level samples and the pilot samples that finished (single top t-channel and tbarW, W+jets 400/600, DY 200/600; DY 400-600 merged without the 3 failed jobs, as you decided). The m_tt 700-1000 slice and tW- (l+jets) pilot jobs are still running (one long job each, slow xrootd reads); the merged-regime detector-level study waits for them.

Jets with incomplete containment are probably very problematic. We should consider them carefully in our signal modeling/kinematic threhsolds/etc., and think of them as a type of background catagory. 

> Claude: Confirmed quantitatively (AN, Event selection): without a mass window 23% of the W jets are uncontained and they carry most of the apparent rho00 information (sigma 0.0028 with them, 0.0074 without); a 20% mismodelling of their rate would move rho00 by 32 sigma. With the mass window 3% remain (4.6 sigma per 20%). The window is now part of the baseline. The uncontained W jets cannot be fitted as a free category from the means alone: their rate is degenerate with rho00 (floating it costs a factor 10; adding the jet masses as observables a factor 3), so the rate needs ~2% external knowledge, from the mass sideband (AN, Systematic uncertainties).

In general take a more pedagogical approach everywhere --- it is not a sin to use more words to explain something more clearly. 

> Claude: The AN was rewritten section by section with this rule (an-writing skill, new 'Pedagogy and language' section).

Analysis notes are allowed to be long and detailed, and to use longer more pedagogical introductions and descriptions (especially in the introductory sections). In general we can be much more verbose than we would be in a published paper. 

> Claude: Applied (the AN is longer: formalism, method and simulation sections were expanded most).

In general content must be organized so that logically related sections are nearby, and each section relies only on the sections that came before it (but NOT on sections that come after). Do not be afraid to restructure the document or move sections/subsections around in order to achieve a cleaner structure. Forward references (ie to later in the text) for critical facts are never acceptable. 

> Claude: Restructured (sections in dependency order: formalism, simulation and its validation, selection, the truth, the method with the reweighting tests, the observables, the methods comparison, precision, systematics, plan). The rule is now in the an-writing skill ('Structure').

I think we need to update the AN writing skill to cover these common mistakes. I'm not sure of the right approach: should we add a dedicated structure and language review step to the AN process, maybe we a separate agent? Or are those two passes? Or can better instructions for the main agent be sufficient? 

> Claude: As agreed: rules in the an-writing skill (Structure, Pedagogy, Evidence standard) plus two independent review passes: the substance reviewer (code and numbers) after each work package and a new `an-reader` agent that sees only the AN.

I liked that you had a separate agent perform a comprehensive review and find bugs: that seems to have been highly effective. Can we formalize this as the main procedure? 

> Claude: Formalised (CLAUDE.md workflow step 6, an-writing 'Reviews', reviewer agent with a plausibility item). It was used this round and found a real bug in the Herwig fix and a wrong reweighting reference in two scripts, all fixed.

We should also not mark a step as completed while there are still outstanding pieces that can be easily fixed (eg the Herwig bug, or waiting for in-flight productions/analyses, ...). Finish all pending items (that are in scope and do not require further decisions from me) before passing back control. The only exception is if you discover something that indicates a larger issue that needs fixing, or which would make the additional work unnecessary or redudant (eg because we need to change directions). 

> Claude: Added to CLAUDE.md ('A task is done only when ...') and to the an-writing review cycle.

Did we ever experiment with different xhat axes (eg the b quark direction)? Should we? 
Is it worthwhile to bin our results in |eta|? 

> Claude: Now yes (AN, Truth, `make_xaxis.py`): with x along the b quark of the same top, Re D is 0.26 instead of 0.08 and Re rho+- -0.06 instead of ~0, at the same precision; the b frame follows the top-decay plane and measures its interference directly. Both frames are measured; the beam frame is primary (no b assignment). Yes: three |eta| bins cost no precision on the inclusive parameters and Re D varies with |eta| (AN, Truth). Whether binning reduces the production-model bias is not established within the MC uncertainties (AN, Method).

We are also missing a discussion of the event selection, which must come before all results that rely on it. 

> Claude: A new Event selection section before all results: detector-level selection, a generator-level selection that mirrors it (used by all generator-level studies now), containment, backgrounds.

In general the standard of documentation and evidence must be that it should be convincing to a skeptical third party expert. 

> Claude: Now in the an-writing skill ('Evidence standard'): exact statements verified to well below the measurement precision, pull distributions instead of max pulls, a no-information control for every precision.

One other note: simple kinematic cuts are also allowed at truth level. And depending on our analysis goals it might even be reasonable to make more complex (eg decay angle) cuts at truth level. 

> Claude: Used: the generator-level selection mirrors the detector one (lepton, jet, b quark, mass window). Decay-angle cuts are possible but not used: the response handles decay-dependent selection and a cut on the angles would discard information.

# AN review

General: the formalism, samples, etc as outlines in sections 2-4 are the key foundation of the entire study. They need to be completely solid, with no room for doubt. Everything should be rigorous enough to convince even the most skeptical third party. Things like closure being within 3 sigma is not nearly convincing enough --- 3 sigma is quite far from perfect closure!

> Claude: The foundations were re-established at the level you ask (AN, Simulation): the polarized samples are exact (below), the truth is the hard process, the simulated decays contain exactly the l <= 2 harmonics (l = 3, 4 moments chi2 12/16, 19/16), the reweighting reproduces the decay distributions on the same events (chi2 per 20 bins as expected).

## 1

Is measuring the eight parameters of the hadronic W, the eight of the leptonic W, and the 64 correlations equivalent to measuring the 80 parameters of the joint system? 
Otherwise the goals should be
 (a) the eight parameters of the hadronic W
 (b) the eight parameters of the leptonic W
 (c) the 80 parameters of the joint system

> Claude: Yes: the joint 9x9 matrix has 81 - 1 = 80 parameters; its partial traces are the two single-W matrices, which are the row and column Theta_a0, Theta_0b, and the remaining 64 are the correlations (AN, Formalism). The goals are now stated as (a), (b), (c) with (a) and (b) also quoted from their own fits.

In principle (a) and (b) can be derived from (c), but should at least be quoted separately. 

## 2

I am concerned and alarmed that the polarized samples are not perfectly polarized. We need to have rho_00 = 1.0 in the purely longitudinal sample, and rho_00 = 0.0 in the purely transverse one, and in both cases we need to have all other parameters exactly equal to zero. Within 2.8sigma seems not good enough. What is the source of the problem here? Is it a weakness in the methodology, the analysis, the generation, ...? We need to have 100% confidence in this piece if we are to believe anything else about our results. 

> Claude: Source found (AN, Simulation): MadGraph's event generation. The analysis was cross-checked with an invariant computation (1e-12); MadGraph's polarized matrix elements are exact (sin^2 admixture < 1e-12 at 18 points, on/off shell); the unpolarized sample weighted with |M_T|^2/|M|^2 is exactly transverse (rho00 = 0.000 +- 0.005, chi2 5.4/5 and 3.4/5) and with |M_0|^2/|M|^2 exactly longitudinal; MadGraph's direct {T} sample is not (0.021 +- 0.0025 in its own frame; reproduced with another seed, with sde_strategy 2 and with another W-pT threshold; mechanism inside MadGraph not identified). The polarized samples are now the ME-weighted unpolarized samples, exact by construction.

## 3

Does our formalism/setup agree with the Gao et all appendix? Where does their a_E parameter come in? 
Is it useful to frame out formalism in their terms? 
Do we understand the rank 0 and rank 2 terms that they say appear in the charge flux for the W? Do we need to? 

> Claude: Yes. Their one-point energy flow is W^E = 1 - a_E[3(n.J)^2 - 2]; for two massless fermions our decay distribution, symmetrised, is exactly this with a_E = -1/2, the free-fermion value (Riembau and Son; QCD moves it toward zero). a_E is the analysing power of the energy flow; in our method the response plays its role after shower and hadronisation (AN, Formalism). For interpretation yes (rank 1 = vector polarization = odd = charge flow; rank 2 = tensor polarization = even = energy flow), now in Table 1 and the Formalism section; for the fit our parameters (one per harmonic) are more convenient. Yes: the W's charge flux splits into an antisymmetric part with charge (Q_f - Q_fbar)/2 = 1/6 (rank 1, the odd parameters) and a symmetric part with charge Q_W/2 (rank 0 and 2: the energy-flow pattern weighted by half the W charge). We need it in two places: it is why the two charges must not be pooled, and it makes the charge observables respond to the even parameters, which the 8-parameter fit absorbs (AN, Formalism).

Please elaborate on the interpretation of the various parameters. How can we think about them in terms of the orientation of the spin states, or in terms of interferences, or in terms of symmetries and symmetry violations, or in terms of quantum information. 
Please also elaborate what you mean about the imaginary parts and time reversal, and what you mean by an absorptive phase. 
Please also elaborate on the discussion of the joint density matrix. 
In general, make the discussion of the density matrices, their properties and interpretations more detailed and more pedagogical. 
Derive and/or give citations for important results and properties as appropriate. 

> Claude: New in the Formalism section: vector and tensor polarization, interference, the three discrete symmetries, quantum-information view (purity, entropy, tomography, partial transpose for the joint state), with checked citations. In the Formalism section: the imaginary parts are naive-T-odd; they need a relative phase between helicity amplitudes, which tree level with real couplings and narrow resonances does not provide. Absorptive phase = the imaginary part of a loop amplitude with on-shell intermediate states (optical theorem); e.g. one-loop QCD gives a small normal top polarization (Bernreuther et al.). Expanded (the Formalism section): definition, the basis, why it is complete, partial traces, connected correlations, entanglement. Done throughout the Formalism section. Derived in the text (decay distribution, l <= 2 completeness, linearity, CP relation) or cited after checking the cited location (four new citations, verified).

On the point of one measurement per W charge. Are the two Ws identical under the transformation + <-> -? If so can that be used to simplify the framework/design? 

> Claude: They are related by CP (the Formalism section): CP combined with a rotation by pi exchanging the beams acts as p_y -> -p_y, which maps the helicity angles as (theta, phi) -> (pi - theta, pi - phi); hence rho00, Re rho+-, Re D, Im S equal and Im rho+-, Im D, Delta, Re S opposite for W+ and W-. Verified on the hard process (chi2 11.4/8). Not exact in pp for q qbar initial states (valence quarks). Use: CP-averaged parameters with twice the statistics, CP-odd combinations as null tests; the two configurations are still measured separately.

## 4

I am again worried that reproducing results within 3 sigma is not good enough. 

> Claude: The 3-sigma statements were replaced: the polarized samples now agree with their definition (chi2 per constraint as expected), the reweighting identity is shown on the same events (no statistical noise) and the closure is a pull distribution over independent pseudo-experiments with the template statistics in the uncertainty (AN, Extraction methods compared). Every bias and shift now carries its MC uncertainty. One method (the binned fit) fails its closure (rho00 pulls at -3); it is reported as such and not used.

## 5

5.1: 
 - This is now in the signal samples right?
 - This is for generator-level Ws? What about at detector level? Does the story change at all?

> Claude: Both: generator-level W in tt (signal sample) and now also detector level (the Event selection section, Table: P2 hat correlates 0.86 with the truth at detector level after the full selection vs 0.86-0.91 at hadron level). The story does not change.

5.2:
 - I think the original definition of the E1C moments should be moved here. 
 - I'm also not 100% convinced that the method of moments is the right approach here. We need at least a few plots of the 1D distributions we are taking moments over to convince ourselves that the spherical harmonics even describe the distribution. 
 - Also critically this whole concept ignores the fact that the W->qq partons undergo parton showers, which I expect should dramatically change the distributions. Maybe some plots of the 1D distributions before and after showering would be instructive, maybe even with some parton shower systematic variations. 

> Claude: E1C definitions moved to the Observables section. Plots of the estimator distributions at four stages, with FSR variations and for longitudinal vs transverse W, are in the Observables section. The method does not assume that the estimator distributions are harmonics: only the decay distribution is (verified, the Simulation section), and the mean of any observable is then linear in rho (the Method section). The shower is part of the response; the stage plots show it is the main dilution.

5.3:
 - Again, these are in the signal samples now, right? 
 - I think we need plots like Fig 5, left for all of the estimators, in a few bins of the W pT, at the following levels:
     - Before shower
     - After shower but before hadronization
     - After shower and hadronization
     - Detector level
 - Said plots need a dashed line along y=x
 - Observation: from Fig 5 it looks like the reliability of the P2 estimator better if we make some cut like P2 > -0.4. Is that true or useful? 

> Claude: Yes, signal samples. The plots you asked for are Figs. stages_scatter (four stages: two partons, shower without hadronisation, hadrons, detector; three pT bins; y = x dashed; means overlaid). P2 > -0.4: the correlation is 0.86 above and 0.10 below, but the cut does not improve the precision (0.0036 vs 0.0034): the response already uses those jets correctly.

5.4:
 - I like these linearity plots
 - I don't understand this point about how the linearity doesn't matter.Why is it the case that the mean of each estimator is guarenteed to be linear in rho? Where does this guarentee come from? Please elaborate on this, with a more pedagogical approach. 
 - I think maybe we will benefit from a dedicated discussion of the proposed methodology: how and why we construct the moments; what properties we need them to have; why we expect them to have those properties; how we leverage those properties to perform a measurement; how we model the "response"; and how we use the response to go from moments to entries in the spin density matrix. 

> Claude: The new Method section explains it from the start: the event density factorises into production x decay x evolution; the evolution does not depend on rho for massless quarks (helicities fixed by V-A); the decay density is linear in rho; so the mean of any observable is a ratio of linear functions of rho, whatever the observable. The method section covers construction, properties, response, fit and the template-statistics correction.

5.6
 - Lets use this information to settle on a prefered variant. It seems like the following choices are smart:
     - pT weights
     - minimum pT thresholds
     - all particles (incl neutrals), if we can still control/inderstand the detector response
 - What should we prefer between 3D angles and (eta, phi) angles? 
 - What other variations are useful? 
 - Any other ideas or choices to make here?

> Claude: Settled (the Observables section): energy weights (pT weights are equivalent; E keeps the exact relations), particles above 1 GeV, all particles, 3D angles (equivalent precision; exact relations hold in 3D), no core cut. With the mass window the response is FSR-sensitive; the model comparison of the variants is limited by sample size (the table now shows the MC uncertainty); the large template samples (AN, Systematic uncertainties) show shower/hadronisation shifts of 5-10 statistical sigma, the dominant issue.

5.7
 - We should make the similar decisions to settle on a prefered variant for the odd terms. 
 - I don't understand this point about products of estimators. Further, why is the relevant study in section 7 instead of here where it is needed? 

> Claude: Settled differently: the analysing powers (correlation definition, Table charge) show the jet charge carries no measurable information on Delta and ~0.2% on S; the odd parameters need charm tagging. The products study is now in the methods comparison (the Extraction methods compared section), where all methods are compared in one place.

## 6

This section belongs a lot earlier in the AN, with the discussion of the generation step. This is another critical piece that we need 100% confidence in before we can trust any of our results. 

> Claude: Moved: the polarized samples are in the Simulation section, the reweighting tests in the Method section, right after the method they test.

6.1:
 - Again we are missing the detailed discussion of the proposed extraction method which this section relies on. As things stand the reader does not have any idea what is meant by "reweighting simulated events with their true decay angles": surely the simulated events already have their "true decay angles"? 
 - "Its validity rests on three statements..."  what is "it" in this sentence? The reweighting? The extraction? ...? 
 - "The decay marginal": these two sentences are very confusing. What do you mean by this? The decay angles must follow W_rho_gen by construction, right? 
 - "The event given the decay": this is probably not a true assumption: isn't spin information propagated from the decay into the parton shower through spin correlations? The spin correlations effect is probably small though... Are spin correlations enabled in Pythia (and Herwig)? Can they be? 
 - "Production and decay": I think I understand this, but it is again unnecessarily confusing and densely worded. 

> Claude: Rewritten in the Method section with the full derivation. On spin correlations in the shower: for massless quarks the helicities are fixed by V-A whatever rho is, so even a shower with spin correlations (Herwig has them) has no information about rho beyond the momenta; Pythia passes none. This is now tested twice: the ME-weighted and the locally reweighted samples agree in the jet observables (with moderate residuals of the approximation, chi2 25-42 for 20 bins in some distributions), and the independently showered direct longitudinal sample agrees with the ME-weighted chain in all jet observables (chi2 8-27 for 20 bins).

The second "consequence" is not clearly described. And it refers to a table in section 11. 

6.2:
 - It seems like this section addressed a lot of questions about the generation --- why is it so much later in the text? This is not acceptable. 
 - General structure problem: do not list several tests and then list several results. Instead, interleave tests and results, so that one can clearly understand without needed to refer back and forth across the page. 
 - In bullet two: what is mean by the parenthetical (statement 1)? 
 - Bullet three is completely opaque to me. What is the test? What did you do? Why are we describing something you tried which didn't work due to a bug?
 - Bullet four is written as though you are being charged money for each word. Write something longer and clearer. 
 - Bullet five: again I think I understand what you mean here, but there is no reason to be using incomplete sentences and terse language. 
 - Where does the large extraction bias in the pure transverse sample? Can we do anything to reduce it? 

> Claude: Restructured (tests interleaved with results). Bias of the transverse sample: it comes from the production structure (the polarized W has different top kinematics); it is ~10% of the change of rho00 (3.7 and 4.4 statistical sigma, with MC uncertainty ~1); the reduction by pT or |eta| bins is within the MC uncertainties, so not established. It is removed by iterating the templates (AN, Method and Systematic uncertainties).

## 7

7.1:
 - I suppose this is intended to be the description of the method? If so it must be much earlier and much more detailed. 
 - Which are the observables g_k? Why must it be the ratio of two linear functions? What are the parameters c, R, theta? Where does this function come from? 
 - How are (c, R, a) estimated from the reweighted simulation?
 - What are the thetas? 

> Claude: This is now the Method section (before the observables), with all definitions.

7.2:
 - The residuals seem to be very much NOT flag in the residuals in the middle and right panel!!! Do we need to add an additional "verification" step to the workflow? 
 - The shifts of O(10^-2) seem to be not negligible, given the estimated precisions from 7.3! I suppose this may be okay given that the full fit floats all eight parameters ...? 

> Claude: The slope you saw is the statistical error of the response: a relative error of the response biases the fit in proportion to the distance from the template point. The new figure shows the residuals with the template-statistics band: offsets within the band, change over the scan < 0.5 sigma (AN, Extraction methods compared). And yes: the reviewer agent now checks that such plots are read and that structure is a finding.

7.3:
 - How can a precision of around +-0.06 be "unresolved" and achievable with a random no-information setup? This stinks of a bug somewhere.
 - Also, here is another example of unnecessary and unacceptable forward and background referencing. 
 - Is it just a statistical fluctuation that the estimated precision on the W+ and W- are different? 

> Claude: You were right, it was a bug in the method: template noise biases the Fisher information upward, so parameters without information got a finite precision. Fixed with a debiased information (bvana.polar.debiasedInformation, tested with a negative control); the no-information controls are now unconstrained and the jet-charge odd parameters are unconstrained or 0.1-0.7. A second effect of the same kind remains: an odd parameter whose information is near zero flips between weakly constrained and unconstrained, and when free it costs the even parameters a factor 2-3; the even parameters are therefore quoted with the odd ones fixed.

7.4
 - Again, the idea that we can obtain a precision of 0.04 in the "no information" limit is completely absurd. This stinks of a bug, and is extremely concerning. How could we trust any measurement if this is a true property of the method? 
 - Is there a possible "zero-information" cross-check we can do for the energy flow as well?
 - How well do the "learned optimal observables" generalize? 
 - It seems a bit unfair to the binned likelihood to have not chosen any appropriate binning observables for some of the target parameters. I think we should seriously consider template fits in the estimator distributions rather than just using their means. At minimum I would like some plots of the distributions for the estimators. 
 - Closing within 3 sigma is simply not good enough. And failing to close within 3 sigma is completely unacceptable. This needs to be debugged, and if it can not be fixed it may be an indication of a fundamental problem with the method. 
 - Do I understand correctly that these studies are repeated in larger stats in section 11? Why is that study not here? Why are we repeating ourselves? :( 

> Claude: All addressed in the Extraction methods compared section: debiased precision; no-information controls for the energy flow too (observables paired with the decay angles of another jet: everything unconstrained); a binned template fit in the 3D space of the observables (it does not close: open); learned observables trained on an independent sample; closure as pull distributions over independent pseudo-experiments. The large-statistics repetition is now the only version (no repetition).

## 9

Style: write e.g. 53% rather than 0.53.

> Claude: Done (rule in the an-writing skill).

## 10

Oh here is the information about selections: why is this section 10????? 

> Claude: Selection is now the Event selection section.

10.1:
 - Does the "leading jet" purity improve if we first veto b-tagged jets? 
 - Again with the forward-references :(

> Claude: Choosing the leading AK8 jet without a b tag: after the b-tag requirement both choices are equivalent (purity 26% vs 25%, +2% signal after the mass window); the leading jet is kept (Table fschoice).

10.2:
 - General: the gen-level selection should look more like the reco-level one
 - Do we have single-top backgrounds too?
 - Can we add W mass and top mass constraints to the event/jet selection? Should we? 

> Claude: Generator-level selection now mirrors the detector one. Single top (tW and t-channel) is in the pilot and the tables. Top-mass constraints: they raise the purity from 63% to 73% but halve the signal (sigma(rho00) 0.013 -> 0.020), so they are used as control variables, not cuts; the W-mass constraint is the soft-drop window.

# 12

I don't agree with this measurement plan, at least not yet (pending the various updates and fixes described above). I would really like to have the hadronic piece also be a measurement, not just a calibration. 

> Claude: Rewritten (the Measurement plan section): the hadronic W is a measurement in its own right with the simulated response and its systematics; the equality of the hadronic and leptonic W of the same charge holds without a selection on the other top (chi2 18/16), but the other W's selection, which each measurement needs, breaks it (chi2 44/16, leptonic rho00 +0.03). How to use the leptonic W is therefore your decision (QUESTIONS 6); the hadronic measurement is quoted without it.