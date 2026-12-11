# Comments and questions on the shower production plan

 - Is it clear whether we should prefer to decay K0S, etc (as in Herwig) or not (as in Pythia)? Obviously in real life they do decay.... is that handled by geant in the detector sim? What charge/flavor would these be reconstructed as?
 - What do you mean Herwig "looses momentum"? Momentum is not conserved? This seems a major concern...
 - How are the FSR weights so weak?
 - Can/do we understand the defect with the hadronization weights and the ISR PDF weights?
 - Why are matrix element corrections not recommended? Naively they should be useful right? 
 - Can we fix the madgraph importance sampling somehow? Is this defect shared between madevent, madspin, vibegraph?

# Variations list

Pythia FSR shower:

 - Why do we need separate FSR runs (ie vs just using the weights)? 
 - What might we learn from the per-branching FSR? Is it physically meaningful/realistic? 
 - Is it coherent to change the shower cutoff without retuning everything else? Maybe we demote this?
 - How physically meaningful is it to play with the g->qq kernel/scale? Maybe we demote this?
 - I think we can demote phiPolAsym from Tier 1 --- I am confident the impact will be very small. 
 - What do we expect from the FSR start scale in resonance decays setting? Maybe we demote this too?
 - I agree that the tier 2 and 3 pieces are low-priority

Pythia recoil, decays, corrections:

 - We definitely need the recoil variations (I wonder whether we should use as default something that is actually recommended...)
 - What is "recoilRFUseParents"? 
 - Do we need the full matrix of ME corrections on/off? 
 - Is this global recoil with corrections off piece important? What do you mean by it? 
 - Is it physically coherent to ever have the "early resonance decays" toggle OFF? 
 - What is the "forceResonance" toggle? 
 - I wonder whether the "worst case" reconnection is a good idea... 

Pythia: ISR, MPI, beam, color reconnection

 - I think we do need PDF variations. We should figure out how to get them (CMSSW does this). And we should make sure to use the correct up-to-date PDF set
 - What is this ISR dampening? I'm guessing we can demote (expect ISR effects to be very small)
 - A hadronization off variation seems useful (although I guess it's just covered if we save the pre-hadronization partons in the nominal sample right?), but I'm not sure we need to toggle off ISR, MPI
 - I think the MPI/ISR settings can be low-priority (beyond the basic ISR scale variations) as we expect very small impact

Pythia: hadronization/decays

 - Lets demote hadronization reruns with tweaked parameters out of tier 1. We can save that rabbit hole for later 

Pythia: tunes/showers

 - I think an alt tune might be a good idea, and Monash would be sound. But I don't think we need the monash variations
 - Lets hold off on the CPN tunes 
 - I think MPI shower weights can be demoted
 - Keep Vincia as a shower comparison, but I don't think we need the full suite of Vincia variations 

Herwig: 

 - I think we can demote the Herwig evolution scheme variations for sure
 - What is this colour-partner variation? How important do we expect it to be? 
 - What do these kinematics reconstruction variations do? Do we expect them to be important? 
 - Is there a recommendation about the ME corrections in Herwig? 
 - Cf questions from Pythia about cutoff scale
 - Lets demote spin correlations, for the same reason as Pythia. 
 - Similarly lets demote the detailed Hadronization tune variations
 - Color reconnection is probably important, lets keep that
 - Dipole shower (with the appropriate tune for an apples-to-apples) is a good idea
 - If we can get the tune for angular-order + lund hadronization, that would be another good idea

Other programs: I think we hold off for now

ME level:
 - PDF variations very important
 - Vibegraph:
     - It seems like including EW ttbar is probably a pro not a con for vibegraph (is EW production included in the CMS POWHEG?). What is the rate for it? I imagine very smalll.
     - Are the duplicated events a bug? If so write a small report so that we can share with the vibegraph authors
     - Is the communication with Herwig a bug? If so same as above
     - Is it possible for the EFT pieces to impact also the colour flow, top width, ME corrections? 
     - Can we just use vibegraph for reweighting against shared LHE events? That might be the biggest win... 
 - Powheg: lets do a quick pilot check that (a) we can run powheg with a reasonable runcard (b) the outputs make physical sense and (c) evaluate the costs, available cuts, ... 
 - It would also be nice to have a rough sense of whether the NLO corrections in powheg are important
 - I'm guessing we can't do any EFT stuff at NLO? 
 - Can we use Powheg to just get per-event k factors from the madgraph LHE (or something along those lines)? 

Outputs:
 - Do we need to store the detailed hadronization history? I imagine we could save a lot of space if we do not...
 - We should make sure our truth information is consistent between all programs (ie before/after PS recoil, ...)
 - We probably only need to store the pre-hadronization partons in the nominal sample

Staging:

I think we should restructure the staging as follows:

Tier 1: A subset of today's tier 1 (modulo the above comments) which establishes a ***minimal*** set of variations that we can start work with. This probably includes only:
Tier 2: The remainder of today's tier 1 (modulo the above comments) with the expanded set of variations to fully cover and understand all of the possible systematics 
Tier 3 and below: the rest, with the expectation we never run them unless they are needed as spot checks based on what we learn from tiers 1 and 2. 

Our target should be to understand every effect to approx 0.01 on the relevant spin density matrix parameters. 

Resolved category: I think we should at least generate some nominal MC for the resolved category. Please give a quick estimate also of the cost of running the full Tier 1 on the resolved category. 