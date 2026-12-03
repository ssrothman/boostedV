# Decisions and follow-ups

Please fix the Herwig truth bug. In general, we should never just accept bugs, but should always either fix them or when this is not possible implement a workaround. 

You can try to install and run brilcalc, but I worry that it will not work. If you can get it to work that would be useful and exciting. 

When we scale out for the next step give me a detailed list of all the cross-sections we need and I will look them up. 

Please incorporate those results/simulations/etc which you say were still in flight when this draft was finalized. 

Jets with incomplete containment are probably very problematic. We should consider them carefully in our signal modeling/kinematic threhsolds/etc., and think of them as a type of background catagory. 

In general take a more pedagogical approach everywhere --- it is not a sin to use more words to explain something more clearly. 

Analysis notes are allowed to be long and detailed, and to use longer more pedagogical introductions and descriptions (especially in the introductory sections). In general we can be much more verbose than we would be in a published paper. 

In general content must be organized so that logically related sections are nearby, and each section relies only on the sections that came before it (but NOT on sections that come after). Do not be afraid to restructure the document or move sections/subsections around in order to achieve a cleaner structure. Forward references (ie to later in the text) for critical facts are never acceptable. 

I think we need to update the AN writing skill to cover these common mistakes. I'm not sure of the right approach: should we add a dedicated structure and language review step to the AN process, maybe we a separate agent? Or are those two passes? Or can better instructions for the main agent be sufficient? 

I liked that you had a separate agent perform a comprehensive review and find bugs: that seems to have been highly effective. Can we formalize this as the main procedure? 

We should also not mark a step as completed while there are still outstanding pieces that can be easily fixed (eg the Herwig bug, or waiting for in-flight productions/analyses, ...). Finish all pending items (that are in scope and do not require further decisions from me) before passing back control. The only exception is if you discover something that indicates a larger issue that needs fixing, or which would make the additional work unnecessary or redudant (eg because we need to change directions). 

Did we ever experiment with different xhat axes (eg the b quark direction)? Should we? 
Is it worthwhile to bin our results in |eta|? 

We are also missing a discussion of the event selection, which must come before all results that rely on it. 

In general the standard of documentation and evidence must be that it should be convincing to a skeptical third party expert. 

One other note: simple kinematic cuts are also allowed at truth level. And depending on our analysis goals it might even be reasonable to make more complex (eg decay angle) cuts at truth level. 

# AN review

General: the formalism, samples, etc as outlines in sections 2-4 are the key foundation of the entire study. They need to be completely solid, with no room for doubt. Everything should be rigorous enough to convince even the most skeptical third party. Things like closure being within 3 sigma is not nearly convincing enough --- 3 sigma is quite far from perfect closure!

## 1

Is measuring the eight parameters of the hadronic W, the eight of the leptonic W, and the 64 correlations equivalent to measuring the 80 parameters of the joint system? 
Otherwise the goals should be
 (a) the eight parameters of the hadronic W
 (b) the eight parameters of the leptonic W
 (c) the 80 parameters of the joint system

In principle (a) and (b) can be derived from (c), but should at least be quoted separately. 

## 2

I am concerned and alarmed that the polarized samples are not perfectly polarized. We need to have rho_00 = 1.0 in the purely longitudinal sample, and rho_00 = 0.0 in the purely transverse one, and in both cases we need to have all other parameters exactly equal to zero. Within 2.8sigma seems not good enough. What is the source of the problem here? Is it a weakness in the methodology, the analysis, the generation, ...? We need to have 100% confidence in this piece if we are to believe anything else about our results. 

## 3

Does our formalism/setup agree with the Gao et all appendix? Where does their a_E parameter come in? 
Is it useful to frame out formalism in their terms? 
Do we understand the rank 0 and rank 2 terms that they say appear in the charge flux for the W? Do we need to? 

Please elaborate on the interpretation of the various parameters. How can we think about them in terms of the orientation of the spin states, or in terms of interferences, or in terms of symmetries and symmetry violations, or in terms of quantum information. 
Please also elaborate what you mean about the imaginary parts and time reversal, and what you mean by an absorptive phase. 
Please also elaborate on the discussion of the joint density matrix. 
In general, make the discussion of the density matrices, their properties and interpretations more detailed and more pedagogical. 
Derive and/or give citations for important results and properties as appropriate. 

On the point of one measurement per W charge. Are the two Ws identical under the transformation + <-> -? If so can that be used to simplify the framework/design? 

## 4

I am again worried that reproducing results within 3 sigma is not good enough. 

## 5

5.1: 
 - This is now in the signal samples right?
 - This is for generator-level Ws? What about at detector level? Does the story change at all?

5.2:
 - I think the original definition of the E1C moments should be moved here. 
 - I'm also not 100% convinced that the method of moments is the right approach here. We need at least a few plots of the 1D distributions we are taking moments over to convince ourselves that the spherical harmonics even describe the distribution. 
 - Also critically this whole concept ignores the fact that the W->qq partons undergo parton showers, which I expect should dramatically change the distributions. Maybe some plots of the 1D distributions before and after showering would be instructive, maybe even with some parton shower systematic variations. 

5.3:
 - Again, these are in the signal samples now, right? 
 - I think we need plots like Fig 5, left for all of the estimators, in a few bins of the W pT, at the following levels:
     - Before shower
     - After shower but before hadronization
     - After shower and hadronization
     - Detector level
 - Said plots need a dashed line along y=x
 - Observation: from Fig 5 it looks like the reliability of the P2 estimator better if we make some cut like P2 > -0.4. Is that true or useful? 

5.4:
 - I like these linearity plots
 - I don't understand this point about how the linearity doesn't matter.Why is it the case that the mean of each estimator is guarenteed to be linear in rho? Where does this guarentee come from? Please elaborate on this, with a more pedagogical approach. 
 - I think maybe we will benefit from a dedicated discussion of the proposed methodology: how and why we construct the moments; what properties we need them to have; why we expect them to have those properties; how we leverage those properties to perform a measurement; how we model the "response"; and how we use the response to go from moments to entries in the spin density matrix. 

5.6
 - Lets use this information to settle on a prefered variant. It seems like the following choices are smart:
     - pT weights
     - minimum pT thresholds
     - all particles (incl neutrals), if we can still control/inderstand the detector response
 - What should we prefer between 3D angles and (eta, phi) angles? 
 - What other variations are useful? 
 - Any other ideas or choices to make here?

5.7
 - We should make the similar decisions to settle on a prefered variant for the odd terms. 
 - I don't understand this point about products of estimators. Further, why is the relevant study in section 7 instead of here where it is needed? 

## 6

This section belongs a lot earlier in the AN, with the discussion of the generation step. This is another critical piece that we need 100% confidence in before we can trust any of our results. 

6.1:
 - Again we are missing the detailed discussion of the proposed extraction method which this section relies on. As things stand the reader does not have any idea what is meant by "reweighting simulated events with their true decay angles": surely the simulated events already have their "true decay angles"? 
 - "Its validity rests on three statements..."  what is "it" in this sentence? The reweighting? The extraction? ...? 
 - "The decay marginal": these two sentences are very confusing. What do you mean by this? The decay angles must follow W_rho_gen by construction, right? 
 - "The event given the decay": this is probably not a true assumption: isn't spin information propagated from the decay into the parton shower through spin correlations? The spin correlations effect is probably small though... Are spin correlations enabled in Pythia (and Herwig)? Can they be? 
 - "Production and decay": I think I understand this, but it is again unnecessarily confusing and densely worded. 

The second "consequence" is not clearly described. And it refers to a table in section 11. 

6.2:
 - It seems like this section addressed a lot of questions about the generation --- why is it so much later in the text? This is not acceptable. 
 - General structure problem: do not list several tests and then list several results. Instead, interleave tests and results, so that one can clearly understand without needed to refer back and forth across the page. 
 - In bullet two: what is mean by the parenthetical (statement 1)? 
 - Bullet three is completely opaque to me. What is the test? What did you do? Why are we describing something you tried which didn't work due to a bug?
 - Bullet four is written as though you are being charged money for each word. Write something longer and clearer. 
 - Bullet five: again I think I understand what you mean here, but there is no reason to be using incomplete sentences and terse language. 
 - Where does the large extraction bias in the pure transverse sample? Can we do anything to reduce it? 

## 7

7.1:
 - I suppose this is intended to be the description of the method? If so it must be much earlier and much more detailed. 
 - Which are the observables g_k? Why must it be the ratio of two linear functions? What are the parameters c, R, theta? Where does this function come from? 
 - How are (c, R, a) estimated from the reweighted simulation?
 - What are the thetas? 

7.2:
 - The residuals seem to be very much NOT flag in the residuals in the middle and right panel!!! Do we need to add an additional "verification" step to the workflow? 
 - The shifts of O(10^-2) seem to be not negligible, given the estimated precisions from 7.3! I suppose this may be okay given that the full fit floats all eight parameters ...? 

7.3:
 - How can a precision of around +-0.06 be "unresolved" and achievable with a random no-information setup? This stinks of a bug somewhere.
 - Also, here is another example of unnecessary and unacceptable forward and background referencing. 
 - Is it just a statistical fluctuation that the estimated precision on the W+ and W- are different? 

7.4
 - Again, the idea that we can obtain a precision of 0.04 in the "no information" limit is completely absurd. This stinks of a bug, and is extremely concerning. How could we trust any measurement if this is a true property of the method? 
 - Is there a possible "zero-information" cross-check we can do for the energy flow as well?
 - How well do the "learned optimal observables" generalize? 
 - It seems a bit unfair to the binned likelihood to have not chosen any appropriate binning observables for some of the target parameters. I think we should seriously consider template fits in the estimator distributions rather than just using their means. At minimum I would like some plots of the distributions for the estimators. 
 - Closing within 3 sigma is simply not good enough. And failing to close within 3 sigma is completely unacceptable. This needs to be debugged, and if it can not be fixed it may be an indication of a fundamental problem with the method. 
 - Do I understand correctly that these studies are repeated in larger stats in section 11? Why is that study not here? Why are we repeating ourselves? :( 

## 9

Style: write e.g. 53% rather than 0.53.

## 10

Oh here is the information about selections: why is this section 10????? 

10.1:
 - Does the "leading jet" purity improve if we first veto b-tagged jets? 
 - Again with the forward-references :(

10.2:
 - General: the gen-level selection should look more like the reco-level one
 - Do we have single-top backgrounds too?
 - Can we add W mass and top mass constraints to the event/jet selection? Should we? 

# 12

I don't agree with this measurement plan, at least not yet (pending the various updates and fixes described above). I would really like to have the hadronic piece also be a measurement, not just a calibration. 