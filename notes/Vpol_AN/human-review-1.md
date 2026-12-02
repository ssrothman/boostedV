# AN review

General: a description of the event selection procedure used for each channel is missing

## 2:

General: this section may need to be moved to after #3 so that it can quote results/closure tests obtained with the simulated samples. 

### 2.1: 

About the choice of reference frame:
 - Clarification: for jets with eta < 0, the x axis points towards -z direction right? 
 - To what extend does this definition agree with the pure-theory frame? Does it rely on some imperfect inference that the beam closest to the boson is the Drell-Yan production anti-quark? Is there any additional uncertainty associated with this? (which I imagine would be worst near |eta| -> 0...)

Please cite the sources for the formalism (e.g. eqn 1)

Please provide an equation relating the spin-density matrix elements and the real parameters in pmatrix form (ie something like (but with correct latex syntax) pmatrix(rho++, rho+0, rho+- ...) = pmatrix(rho00+delta, ...))
Please also provide a reference table for converseion between the spin-density matrix elements and the real parameters

Please also elaborate on the physical interpretation of the various real parameters. 

Please elaborate on the normalization difference in the D term between us and ref. 3. Is this real physics or just a convention? Where does the difference come from? 

Please add some discussion of the magnitude of A_f for Z and W decays of various flavors, and the influence (if any) of
 - photon interference
 - additional higher-order corrections
 - any other additional effects which can distort the analyzing power

Please add some discussion of how the parton showers modify the situation for the energy and charge flows. 


### 2.2

What energies do the boosts of 5 and 50 correspond to? How accessible are they? 

Can we add additional terms to our estimators to improve the extraction, and even extend it to larger angle? 

To what extent does working in terms of energies and 3D angles expose us to large systematic uncertainties, either from the experimental side or from PDFs? 

How would the picture change if we used pT instead of energy?

How would the picture change if we used angles in the (eta, phi) plane rather than 3D angles? 

### 2.3

Please elaborate in more detail the proposed extraction strategy, what assumptions it makes, how those assumptions have been checked, and what risks may exist from this strategy. 

Please elaborate more on the tests that have been performed for this formalism, including
 - How samples were generated
 - What quantities were extracted
 - The associated uncertainties
 - The closure
 - The degree to which the extraction is sensitive to the value of unmeasurable parameters 
 - The magnitudes of the various pulls 

## 3:

### 3.1:

Can we reproduce interference terms when we have an intermediate stable boson?

Can we produce MC with some given (not necessarily purely diagonal) spin density matrix? 

Style: separate the discussion of (a) generation with madgraph and Pythia (b) jet reconstruction (c) samples into separate paragraphs

## 4:

Why are the imaginary parts compatible with zero? Is that expected? Is it correct? 

Please elaborate a little more on how the truth polarization is extracted. 

Why do ttbar semileptonic and ttbar fully hadronic disagree? 

Do we treat both bosons in ttbar fully hadronic, or only one of them? 

## 5

### 5.1

We should also check if there is any bias on any of our estimators by looking at the delta eta and delta phi distributions (which should be unimodal and zero-centered)

I don't understand this sentence: "and the transverse momentum of the jet, of its groomed part and of the recoiling tagging object relative to pVT"

Please produce some plots of the relevant histograms in addition to Table 4. 

### 5.2

Same comments as from section 2: either here or in section 2 please add more discussion of what the estimators are, how they are designed, what assumptions we are making, and any associated risks. 

It would also be nice to see a comparison of various setups, including
 - charged vs all (already included)
 - various minimum pT thresholds for particles
 - use of pT instead of energy
 - use of angles in the (eta, phi) plane instead of 3D angles
 - anything else you might think of to try
 - different exponents? 

I was also expecting to see here a discussion of the charge flow observables, with the same variations as above. 

## 6

### 6.1

We need a lot more detail on this, and probably some plots. It is critical that we trust this procedure if we are to believe anything about our results. 

### 6.2

How are these precisions estimated? 

What would such a full likelihood extraction look like? I guess such a discussion would belong in section 5?

### 6.3

This needs more detail, although much of that detail probably rightly belongs in sections 2 and 5. 

Table 9: sure the charge estimator is much worse than ideal, but it seems like it is still clearly sensitive in some channels. We should not abandon this idea. 

Table 10: why does the sensitivity depend on the exponent? Is there any physical interpretation of the fact that the sqrt seems to be the best? Should we experiment with different exponents for the energy flow? How do these results change if we apply some minimum pT thresholds? Much of this discussion probably belongs earlier in the note. 

### 6.4

What about other elements of the joint matrix? Can we separate + from -? Can we see any of the off-diagonal elements? 

## 7

This section is misleadingly named --- I was expecting a description of the event selection procedure used for each channel. 

### 7.2

Re the tagger:
 - It's not surprising that the mass-correlated tagger sculpts things terribly
 - How about the mass-decorellated tagger?
 - Or even better: the GloParT tagger? 
 - How difficult would it be to design an explicity decay-angle-decorellated GloParT tagger extension? 

What if we selected on b or bb tags? 

What if we vetoed on b or bb tags? 


## 8

I think we need more discussion of a possible sideband strategy

## 9

Please elaborate on how we could cosntrain the FSR in situ

Hadronization/UE: this clearly deserves more detail and more investigation

Production model: I don't understand this point. Please elaborate. It seems critical

Does our list of uncertainties agree with those in the published ttbar spin density reults (which I think exist at minimum from CMS and ALTAS)? Can we learn anything from what has been done before us? If you flag potentially important CMS analyses I can grab their analysis notes. 

# Questions copied from Vpol_QUESTIONS.md


1. **The plan** (`planning/Vpol_plan.md`) was written and started without a review (user asked for autonomous work).
   Meanwhile: followed as written; please review the step order and the channel priorities.

> User: Fine

2. **Literature pipeline.** The literature skill wants your OK per extraction batch; to avoid blocking, I read the few
   sources directly and quote only checked locations (`Vpol_JOURNAL.md`). Meanwhile: no `lit-extractor` notes; say if you
   want the full pipeline run for the Vpol citations.

> User: No need for a full literature review, but feel free to pull particular papers that are needed

3. **EOS space for a reco production.** User EOS is at 94% (1.89/2.00 TB) and the lpcpfnano group node at 97%
   (340/350 TB, of which srothman 24.2 TB). A Vpol reco production (charge-weighted E1C, W(ℓν)+V, tt̄) would need a few
   hundred GB at most. Meanwhile: reco-level work reuses the existing ZX_careful step-6b NANO (energy-weighted E1C,
   Z(ℓℓ)+V); before any new production I will size it and keep it under ~300 GB. Can old productions be deleted?

> User: The productions so far have been well within limits. Lets hold off on deleting old productions until we know it is needed

4. **FSR systematic.** The Pythia FSR scale variation (×2, ×½) shifts ρ00 by ≈ 0.02, the leading systematic in most
   channels. A core cut on the constituents (θ < 2√M2) reduces it by ~40% at ~15% statistical cost. Meanwhile the AN
   uses all constituents and quotes the full shift; should the ×2 variation be the convention here, and is an in-situ
   constraint (jet mass, E1C radial profile) in scope?

> User: The x2 variation is the standard. We should investigate approaches to constrain it, and also the tradeoffs from migitagion strategies

5. **Next step: tt̄ (ℓ+jets) in full simulation.** It is the only channel with pure, large boson-jet samples and a
   known W density matrix (calibration of the response in data). It needs a new production (semileptonic tt̄ MiniAOD
   with a lepton+MET channel and AK8 constituents). Meanwhile nothing submitted (EOS quota, item 3). Go ahead, and with
   which size?

 > User: This will be the next step. Lets resolve all other open items first.

6. **Colour reconnection and the azimuthal estimators.** At fixed decay angles the beam-referenced cos2φ estimator moves
   with the CR model (CP5-CR2: 0.015 on Re ρ+−; CR off: 0.13). Is a study of in-situ constraints (or of a reference
   axis other than the beam) in scope? Meanwhile quoted as a systematic.

> User: I'm not sure we will be able to produce meaningful in-situ constrains for this, but I am open to be proven wrong. Use of a different reference axis is definitely in scope. 

7. **Decay-angle-decorrelated tagger.** The study finds this is the key development for the boson-tagged channels.
   In scope for this project? Meanwhile listed as a next step only.

> User: A short feasibility study might be appropriate, but definitely not yet. Lets first explore the existing mass-decorrelated taggers. 

8. **Joint fractions in W(ℓν)+V** use the true neutrino; the neutrino p_z ambiguity (TODO.md, W tag) is not treated.
   Meanwhile the AN says so.

> User: We will be interested in W(lnu) for ttbar semileptonic even if W+V is not viable (at least for now). We should explore the best way to treat the neutrino. We should check what has been done in previous work --- I seem to recall reading in one of the experimental papers that in some fraction of events the ambiguity is even lifted... 

9. **Literature check of the AN citations.** References are BibTeX from INSPIRE; claims attributed to 2610.38688 App. D,
   2008.04318 and 2110.02773 were read directly (Vpol_JOURNAL.md); the tool references (MadGraph, MadSpin, Pythia, CP5,
   FastJet, soft drop, WTA, polarized MadGraph) were not re-read. Run the literature pipeline on them?

> User: No need to run the literature pipeline. Just stick to reading only targetted important papers, validating bibtex against INSPIRE, and spot-checking claims against paper text. 

# Extra thoughts

General (maybe for an appendix): can we extract the expected spin density for t->W from the published results for the top quarks? 

What is the best way to select high-purity ttbar semileptonic and fully hadronic? 
Abhijith mentioned something about dalitz cuts for ttbar fully hadronic...
We should check what is done in the literature for the ttbar spin correlations/spin density/entanglement/etc papers... 