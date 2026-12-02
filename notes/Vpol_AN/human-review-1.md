# AN review

General: a description of the event selection procedure used for each channel is missing

> Claude: New Section 3 (Event selection per channel) with Table 2: tagging object and jet requirements of every channel, generator and full simulation. The old Section 7 is renamed 'Purity and taggers' (now Section 8).

## 2:

General: this section may need to be moved to after #3 so that it can quote results/closure tests obtained with the simulated samples. 

> Claude: Done: the order is now Samples (2), Event selection (3), Formalism (4), Truth (5), Estimators (6), Extraction (7). The closure and validation tests, which need the samples, are in Section 7.2.

### 2.1: 

About the choice of reference frame:
 - Clarification: for jets with eta < 0, the x axis points towards -z direction right? 
 - To what extend does this definition agree with the pure-theory frame? Does it rely on some imperfect inference that the beam closest to the boson is the Drell-Yan production anti-quark? Is there any additional uncertainty associated with this? (which I imagine would be worst near |eta| -> 0...)

> Claude: Yes: for eta_V < 0 the x axis points toward -z_lab (Section 4.1 now says so explicitly). The frame uses only measured lab quantities: no proton is identified as the quark (unlike Collins-Soper), so there is no inference and no associated uncertainty; the measured rho is exactly what a generator predicts in the same frame (it is also the azimuth convention of the CMS WZ polarization measurement). Theory frames (diboson rest frame, top rest frame) differ by event-dependent rotations; Appendix A computes one. Your intuition about eta -> 0 is right in a different sense: by the z -> -z symmetry of pp, the elements odd in x (Re/Im D, Re/Im S) must vanish at eta_V = 0 and grow with |eta_V| (new Figure 1: Re D = -0.013 +- 0.014 at |eta_V| < 0.3). A jet whose eta sign differs from the boson's flips x; this affects 0.6-0.7% of boson jets, all with |eta_V| < 0.5 where those elements vanish, and is part of the response.

Please cite the sources for the formalism (e.g. eqn 1)

> Claude: Added: the Wigner form is cited to Aguilar-Saavedra & Bernabeu (1508.04592, read: Eq. 1 writes rho with the 3 polarization + 5 alignment components). I also added the operator form, (8pi/3) W = tr[rho (n.J)^2] - A_f tr[rho n.J] (Eq. 2), with a new unit test proving it equals the Wigner form for random rho.

Please provide an equation relating the spin-density matrix elements and the real parameters in pmatrix form (ie something like (but with correct latex syntax) pmatrix(rho++, rho+0, rho+- ...) = pmatrix(rho00+delta, ...))
Please also provide a reference table for converseion between the spin-density matrix elements and the real parameters

> Claude: Added Eq. (3) (pmatrix: rho in terms of rho00, Delta, rho_+-, D, S) and Table 3 (definitions, inverse relations).

Please also elaborate on the physical interpretation of the various real parameters. 

> Claude: Table 3 now gives each parameter as a spin-operator expectation value: rho00 = 1 - <Jz^2> (longitudinal fraction), Delta = <Jz> (helicity), Re/Im S = transverse vector polarization (<Jx> = sqrt2 Re S, <Jy> = -sqrt2 Im S), rho_+- = transverse alignment (<Jx^2 - Jy^2> = 2 Re rho_+-), D = tilt of the alignment axis (<{Jz,Jx}> = sqrt2 Re D). Odd = vector polarization, even = tensor polarization (alignment); this is why the unflavoured energy flow sees exactly the even ones.

Please elaborate on the normalization difference in the D term between us and ref. 3. Is this real physics or just a convention? Where does the difference come from? 

> Claude: Convention/typo, not physics. With the standard spin-1 matrices, tr[rho (n.J)^2] contains exactly sqrt2 sin cos Re[(rho_+0 - rho_0-) e^{i phi}], and <{Jz,Jx}> = sqrt2 Re D; all other coefficients of their Eq. (82) agree with ours. I verified this numerically (new test TestOperatorForm compares our decay density, which has sqrt2, with the trace form). Either Ref. 3 normalises the off-diagonal elements differently (not stated in the text) or the 2 is a typo. Section 4.2, last paragraph.

Please add some discussion of the magnitude of A_f for Z and W decays of various flavors, and the influence (if any) of
 - photon interference
 - additional higher-order corrections
 - any other additional effects which can distort the analyzing power

> Claude: New Section 4.3 and Table 4 (make_formalism.py): A_f per flavour at the simulation's sin^2 (0.22263) and at the effective 0.23152. W: A = 1. Z: leptons 0.216 vs 0.147 (big scheme dependence; matters for leptonic Z tags and their +/- separation), u-type 0.70/0.67, d-type 0.94. The parity-odd charge analysing power of a hadronic Z is -0.047 per decay (up/down cancellation) vs +1/6 for the W. Effects: EW scheme/corrections (absorbed in sin^2_eff; ATLAS corrects LO templates for it), gamma* interference (makes leptonic-Z fractions 'effective'; our MadSpin Z has no gamma*, and its size in a jet-mass window is NOT evaluated - honest gap), QCD radiation in the decay (does not change the couplings; enters through the shower = FSR systematic). The even parameters do not depend on A_f at all.

Please add some discussion of how the parton showers modify the situation for the energy and charge flows. 

> Claude: New Section 6.4 with a staged-shower study (new condor samples: ZZ showered from the same LHE as partons only / +FSR / +hadronisation / full), Table 9. For contained decays the energy-flow estimators are exact for two partons; FSR costs ~10% on rho00 and Re D; hadronisation, ISR, MPI add little (colour-singlet coherence keeps radiation in the decay cone). The charge flow is already far from ideal at parton level for the Z (up/down averaging), and hadronisation spreads it further (jet charge is not IRC safe, Krohn et al.).


### 2.2

What energies do the boosts of 5 and 50 correspond to? How accessible are they? 

> Claude: For m_W, gamma = 5 and 50 are E = 400 GeV and 4 TeV. Our range pT 200-1000 GeV is gamma 2.5-13, so gamma = 50 is not accessible and the high-boost limit is not reached. New Figure 4: the small-angle forms deviate as 1/gamma^2 (mean |P2hat - P2| = 0.028 at gamma 2.5, 0.007 at 5). The response absorbs it.

Can we add additional terms to our estimators to improve the extraction, and even extend it to larger angle? 

> Claude: Yes. New finite-boost forms (Section 6.2, Eq. 7/9): sum_i z_i sin(theta_i) = (m/E) sin(theta*) and D = beta cos(theta*) e^{i phi*} hold EXACTLY for two massless partons at any boost and any angle (p_perp and azimuth are boost invariant along the axis), using the jet's own m, E, beta. Implemented in bvana.polar.jetEstimators (mOverE, beta) with a test (exact to 1e-9 at pT = 60 GeV, where the small-angle form fails by > 0.1). On simulation: same statistical precision, 25-35% smaller FSR shift of rho00, slightly smaller hadronisation shifts -> now the preferred form. Higher moments and a full likelihood are discussed (Sections 6.2, 7.4) but not evaluated.

To what extent does working in terms of energies and 3D angles expose us to large systematic uncertainties, either from the experimental side or from PDFs? 

> Claude: Energies enter only via the weights z_i, so a common scale cancels; species-dependent scales were tested (Table 13: <= 3e-3; neutral hadrons +5% -> 1.0e-3 on rho00). Angles of PF candidates are precise. PDFs do not enter the estimators; they enter through the production kinematics of the template, which turned out to matter (see Section 9 production model reply / Section 10.3).

How would the picture change if we used pT instead of energy?

> Claude: Table 10 (estimator variants): same precision; Herwig and CP5-CR2 shifts of Re rho_+- are 3-5x smaller, Re D shifts unchanged. pT weights reweight particles along the eta direction, which is the frame's x axis where the colour-reconnection effect acts.

How would the picture change if we used angles in the (eta, phi) plane rather than 3D angles? 

> Claude: At small angles Delta R = theta cosh(eta) with the same azimuth (new test TestEtaPhi), so the boost-invariant ratios agree at leading order. Table 10: (eta,phi) with E weights is 1-3% less precise and twice as sensitive to the hadronisation model; with pT weights it is equivalent to the nominal.

### 2.3

Please elaborate in more detail the proposed extraction strategy, what assumptions it makes, how those assumptions have been checked, and what risks may exist from this strategy. 

> Claude: Section 7.1 rewritten: the five assumptions (factorisation of kinematics and decay given rho; production rho as denominator; correct simulation of the jet given the decay; known fixed parameters; linearity), how each is checked, and the risks. The most important new risk found in this round: with a mass window the response depends steeply on pT_V inside a bin, so the template kinematics must match the data (Section 10.3).

Please elaborate more on the tests that have been performed for this formalism, including
 - How samples were generated
 - What quantities were extracted
 - The associated uncertainties
 - The closure
 - The degree to which the extraction is sensitive to the value of unmeasurable parameters 
 - The magnitudes of the various pulls 

> Claude: Section 7.2 now lists all tests: unit tests (toys), reweighted closure on every channel/bin (95 pulls, rms 0.84), new linearity scan (Figure 7: ratio model flat within 1.5 sigma; linear model fails with a mass window), new pseudo-experiments (Figure 8: 50 per configuration, pull means <= 0.20, widths 0.77-1.19), polarized samples (Table 15), and the detector-level closure (Table 20). Dependence on the unmeasurable (fixed) parameters: new Table 14 - moving Delta by 0.3 or Re S by 0.2 shifts the even parameters by < 0.012 (below the statistical precision except in ttbar). Samples, quantities and uncertainties are described with each test.

## 3:

### 3.1:

Can we reproduce interference terms when we have an intermediate stable boson?

> Claude: Yes. MadSpin decays with the full decay matrix element, so helicity interference (off-diagonal rho) and the correlations of the two bosons are kept; dropped are non-resonant diagrams and gamma*. New check (Table 6): the Z of the jet+V sample (MadSpin) vs Z+jet decayed in the matrix element - all 15 compared values agree within 2.2 sigma, off-diagonal elements included; a trend in Re D at the 2 sigma level per bin would need larger samples to resolve.

Can we produce MC with some given (not necessarily purely diagonal) spin density matrix? 

> Claude: Yes, exactly, by reweighting each event with W_rho/W_rho_gen at its true decay angles (valid whenever W_rho_gen > 0, true for all our samples). This is how all closure tests generate pseudo-data with arbitrary (including off-diagonal) rho. MadGraph's polarized syntax gives only pure helicity states without interference, in its own frame. Section 2.1.

Style: separate the discussion of (a) generation with madgraph and Pythia (b) jet reconstruction (c) samples into separate paragraphs

> Claude: Done: Section 2 now has subsections Generation, Shower and hadronisation, Jets, Sample list, Full simulation.

## 4:

Why are the imaginary parts compatible with zero? Is that expected? Is it correct? 

> Claude: Expected and correct: Im parts are naive-T-odd, so without CP violation they need an absorptive phase, which LO amplitudes with narrow bosons do not have; in the SM they come only from loops/widths and are small. They serve as null tests. Section 5.

Please elaborate a little more on how the truth polarization is extracted. 

> Claude: Section 5 'Method': method of moments on the generator decay angles (bvana.spin.extract): the means of the 9 real harmonics with l <= 2 are linear in rho with a matrix from exact quadrature of Eq. (5), inverted; selection = tagging object, |eta_V| < 2.4, pT bin, nothing decay dependent.

Why do ttbar semileptonic and ttbar fully hadronic disagree? 

> Claude: Generator cuts: the LHE requires top pT > 200 GeV (l+jets) vs > 300 GeV (all-jets). A 200-300 GeV W from a > 300 GeV top is emitted backwards in the top rest frame, which changes the rotation between the top and lab frames. Proof: Appendix A predicts the lab rho from (F0, FL, FR) and the kinematics only, and reproduces both (0.452 vs 0.459 all-jets; 0.546 vs 0.560 l+jets at 200-300 GeV); the top-frame F0 is the same in both. Above 300 GeV they agree.

Do we treat both bosons in ttbar fully hadronic, or only one of them? 

> Claude: Both W bosons (each is a row in the truth and jet records). Stated in Table 2 and Section 5.

## 5

### 5.1

We should also check if there is any bias on any of our estimators by looking at the delta eta and delta phi distributions (which should be unimodal and zero-centered)

> Claude: New Figure 3: signed Delta eta and Delta phi of the jet, soft-drop and WTA axes to the true V (in units of m_V/pT_V): unimodal, zero-centred, |mean| < 5e-4 for all axes.

I don't understand this sentence: "and the transverse momentum of the jet, of its groomed part and of the recoiling tagging object relative to pVT"

> Claude: Rewritten (Section 6.1): it meant the ratio pT(estimator)/pT_V for three momentum estimators: the jet pT, the soft-drop groomed pT, and the pT of the recoiling tagging object (Z, W or photon).

Please produce some plots of the relevant histograms in addition to Table 4. 

> Claude: Figure 3 (right) shows those pT-ratio distributions; left/centre the direction residuals.

### 5.2

Same comments as from section 2: either here or in section 2 please add more discussion of what the estimators are, how they are designed, what assumptions we are making, and any associated risks. 

> Claude: Section 6.2 'Estimator design' (new): what each estimator is, the derivation, four assumptions and their risks (two-body small-angle kinematics; energy follows the partons; axis = boson direction; containment), plus the finite-boost forms.

It would also be nice to see a comparison of various setups, including
 - charged vs all (already included)
 - various minimum pT thresholds for particles
 - use of pT instead of energy
 - use of angles in the (eta, phi) plane instead of 3D angles
 - anything else you might think of to try
 - different exponents? 

> Claude: New Section 6.5 and Table 10 (make_variants.py/make_estimators.py, ~30 variants on all samples): pT vs E weights, (eta,phi) vs 3D, particle pT > 0.5/1/2/4 GeV, E^0.5 and E^2 weights, core cuts, finite-boost form, charged only; each with stat precision (4 channels), FSR shift and Herwig/CR2 shifts. Highlights: finite-boost form is free and reduces FSR by 25-35%; pT weights or pT > 1 GeV remove most of the CR/Herwig shift on Re rho_+- (not Re D); pT > 2 GeV cuts FSR by ~40% at 6-8% stat cost. No single variant removes all model sensitivity.

I was also expecting to see here a discussion of the charge flow observables, with the same variations as above. 

> Claude: New Section 6.6 and Table 11: kappa = 0 ... 1.5, particle thresholds, pT weights, for Delta and Re S in four channels. Thresholds and pT weights change little.

## 6

### 6.1

We need a lot more detail on this, and probably some plots. It is critical that we trust this procedure if we are to believe anything about our results. 

> Claude: Section 7 expanded (assumptions, all validation tests, two new figures: linearity and pull distributions, plus fixed-parameter and production-model tables). The method passes every closure; the one weakness found is the kinematic dependence of the response under a mass window (Section 10.3), which requires narrow pT bins and reweighting.

### 6.2

How are these precisions estimated? 

> Claude: Section 7.3: sqrt(diag[(J^T C^-1 J)^-1]) with J the Jacobian of the response at the true point and C the per-jet covariance of the pseudo-data divided by the expected number of boson jets at 300 fb^-1 (LO).

What would such a full likelihood extraction look like? I guess such a discussion would belong in section 5?

> Claude: New Section 7.4: per-jet templates of the multidimensional estimator distribution are linear in rho via the same reweighting, so a binned likelihood (template) fit with the acceptance term is straightforward, and extends naturally to backgrounds/nuisances; a per-jet regression of the decay angles would act as better estimators. Not implemented this round.

### 6.3

This needs more detail, although much of that detail probably rightly belongs in sections 2 and 5. 

> Claude: Done: the detail is now in Sections 4.2-4.4 (formalism) and 6.2-6.6 (estimators), referenced from 7.

Table 9: sure the charge estimator is much worse than ideal, but it seems like it is still clearly sensitive in some channels. We should not abandon this idea. 

> Claude: Agreed, kept as part of the study (Section 6.6). It is clearly sensitive in the large samples: ttbar sigma(Delta) ~ 0.007, jet+V sigma(Re S) ~ 0.01 at 300 fb^-1 (no background). For the Z the obstacle is the up/down cancellation (-0.047 vs +1/6 for W); a Z -> bb flavour tag removes it (A_b = 0.94); listed as a next step.

Table 10: why does the sensitivity depend on the exponent? Is there any physical interpretation of the fact that the sqrt seems to be the best? Should we experiment with different exponents for the energy flow? How do these results change if we apply some minimum pT thresholds? Much of this discussion probably belongs earlier in the note. 

> Claude: New Table 11 with kappa = 0, 0.2, 0.3, 0.5, 0.7, 1, 1.5: the optimum is channel and parameter dependent (Delta in Z/W+V: large kappa; Delta in ttbar: 0.3-0.5; Re S in jet+V: large kappa) - so sqrt is not universally best. Interpretation: at kappa = 0 sum Q_i is the total jet charge (the boson's charge, no decay-angle information); larger kappa weights the leading hadrons that carry the harder parton's charge, at the cost of larger hadronisation fluctuations. Krohn et al. (1209.2421, read) find kappa ~ 0.3 best for W'/Z' discrimination and note that for kappa > 0 the charge is dominated by collinear radiation. Energy-flow exponents (E^0.5, E^2): no precision gain (Table 10). Thresholds up to 2 GeV: little change for charge; for energy flow see Table 10.

### 6.4

What about other elements of the joint matrix? Can we separate + from -? Can we see any of the off-diagonal elements? 

> Claude: New in Section 7.5: the measurable joint part is the 8 leptonic harmonics x 5 hadronic even harmonics (+ singles). + vs -: for the leptonic boson yes, with power A_l (fully for W, weakly for Z: 0.15-0.22); for the hadronic boson only through the charge flow. Off-diagonal: new Figure 10 shows all 40 connected correlations in units of their precision at 300 fb^-1 with E1C estimators: the decay-plane alignment correlations (s^2 cos2phi x s^2 cos2phi, s^2 sin2phi x s^2 sin2phi) reach 15 sigma in W(lnu)+V (5 entries > 5 sigma), none > 5 sigma in Z(ll)+V. Without background.

## 7

This section is misleadingly named --- I was expecting a description of the event selection procedure used for each channel. 

> Claude: Agreed. Renamed 'Purity and taggers' (Section 8); the per-channel selection is the new Section 3.

### 7.2

Re the tagger:
 - It's not surprising that the mass-correlated tagger sculpts things terribly
 - How about the mass-decorellated tagger?
 - Or even better: the GloParT tagger? 
 - How difficult would it be to design an explicity decay-angle-decorellated GloParT tagger extension? 

> Claude: Studied in full simulation (Section 8.2, Table 20, new Figure 11). At equal Drell-Yan efficiency the mass-decorrelated ParticleNet and GloParT3 (X(qq+cs+cc+bb) vs QCD) have lower signal efficiency than the mass-correlated ParticleNet and the SAME sculpting; even without a mass window GloParT3's efficiency falls by 10x from |cos| = 0 to 1. Mass decorrelation is not decay-angle decorrelation: the taggers learn the two-prong energy sharing. Best sigma_S+B(rho00) stays 0.152 (mass-correlated PNet > 0.98). A decorrelated GloParT extension: standard techniques (flat reweighting, adversarial/DisCo penalty on the true cos theta) apply; the open question is the rejection achievable when the asymmetric decays look one-prong. Discussed in Section 8.2; per your answer to Q7 not started.

What if we selected on b or bb tags? 

> Claude: GloParT3 Xbb > 0.9 (Z -> bb): purity 0.42 but only ~130 boson jets at 300 fb^-1 in Z(ll)+V, sigma 0.41 on rho00; same sculpting. Its real value is for the odd parameters: Z -> bb has no up/down cancellation (Section 4.3).

What if we vetoed on b or bb tags? 

> Claude: A b veto (Xbb < 0.9 on top of GloParT) changes nothing: purity 0.206 vs 0.214, same precision (Table 20).


## 8

I think we need more discussion of a possible sideband strategy

> Claude: New Section 9.1, Table 21, Figure 12: background estimator means vary strongly with m_SD (P2hat falls by ~0.3 from 40 to 140 GeV, since m_SD and the radial moments both measure the angular spread). A linear sideband interpolation misses the window mean of P2hat by 0.0135 (DY, full sim) and 0.072 (multijet); times B/S ~ 23 that is a shift of 3.5 on rho00 - unusable at current purities. Alternatives discussed: tagger-score sidebands at fixed mass (needs a decay-angle-decorrelated tagger), and same-process control regions.

## 9

Please elaborate on how we could cosntrain the FSR in situ

> Claude: New in Section 10.1, Table 22 (make_fsr.py): observables of the same boson jets (jet mass, m_SD, groomed pT fraction, multiplicity, periphery energy fraction): slope with the FSR nuisance, precision at 300 fb^-1, response to rho00, residual rho00 uncertainty. Statistically ttbar constrains nu so well that the residual is < 1e-3 (Z(ll)+V alone ~ 0.015). Limits: (i) at detector level the jet-mass scale (~1%) is as large as the whole FSR variation; (ii) each observable also moves under Herwig/CR2 by 1-10 units of nu, so FSR and hadronisation must be fitted together with several observables (multiplicity least confused). Proposal: a combined FSR+hadronisation fit to the ttbar W-jet substructure with the W rho fixed by Appendix A. Mitigation trade-offs are in Table 10 (finite-boost form: -25-35% at no cost).

Hadronization/UE: this clearly deserves more detail and more investigation

> Claude: Expanded (Section 10.2, Tables 23, 24, 27). New: (a) ttbar reshowered with CP5-CR2 (rho00 0.018, Re rho_+- 0.015 vs floor 0.002-0.004) and Herwig (still running at the time of writing; will be added); (b) alternative azimuth references (your Q6): recoil reference = no change; random reference kills the Herwig shift (confirming it is beam-correlated) but also kills the physics; the b-quark reference in ttbar is the promising next test; (c) jet-periphery azimuthal flow (theta > 2 sqrt(M2)) tracks every variation (3-20 sigma in the ZZ sample) - a sensitive in-situ monitor/tuning observable; as a correction it removes 90-97% of the extreme shifts of Re rho_+- but not Herwig/CR2 (model-dependent ratio 1.1 vs 1.8), and fails for Re D. So: partially proving your doubt right for a correction, but a constraint on the models is realistic. (d) pT weights / pT > 1 GeV remove the Re rho_+- CR shift (not Re D).

> Claude: Update: the Herwig ttbar sample has finished: rho00 shifts by 0.005, Re rho_+- by 0.012 and Re D by 0.043 (floor 0.002-0.011), the same pattern as in ZZ: the hadronisation model enters through the azimuthal estimators (Table 27). The ttbar periphery flow also moves by 0.015 under CP5-CR2, against 0.0004 precision at 300 fb^-1 (Section 10.2).

Production model: I don't understand this point. Please elaborate. It seems critical

> Claude: Rewritten (Section 10.3) - and you were right that it is critical. The response averages over the template's kinematics within a bin. New test (Table 25): tilt the pT_V or |eta_V| spectrum by 20% across the bin (truth and jets), fit with the nominal response. Without mass window: bias < 0.006. With the mass window: a pT tilt biases rho00 by 0.064 in one 200-450 GeV bin, 0.009 in four ~60 GeV bins, because the window's loss of asymmetric decays depends steeply on pT. Consequences: narrow pT bins or a pT-differential response, template kinematics reweighted to data, |eta| bins for Re D, and the pT unfolding is part of the extraction. Also listed in the Summary and Next steps.

Does our list of uncertainties agree with those in the published ttbar spin density reults (which I think exist at minimum from CMS and ALTAS)? Can we learn anything from what has been done before us? If you flag potentially important CMS analyses I can grab their analysis notes. 

> Claude: New Section 10.5, from our verified literature notes (8 TeV ATLAS+CMS W-helicity combination 2005.03799, ATLAS 13 TeV dilepton 2209.14903): their lists (stat/bkg, MC size, JES/JER, b tag, pileup, top mass, model choice, radiation and scales, top pT, PDF) map onto ours; missing on our side and needed for ttbar: top mass and the top pT spectrum (both act through the kinematics/rotation); ours has the CR dependence of the azimuthal estimators, absent there because they use only the polar angle. Analysis notes worth grabbing: CMS W helicity in top decays at 13 TeV (l+jets) if it exists, CMS TOP-18-006 (top polarization and spin correlations, 1907.03729) and the CMS ttbar entanglement analysis (2406.03976) for their ttbar modelling systematics treatment.

# Questions copied from Vpol_QUESTIONS.md


1. **The plan** (`planning/Vpol_plan.md`) was written and started without a review (user asked for autonomous work).
   Meanwhile: followed as written; please review the step order and the channel priorities.

> User: Fine

> Claude: Noted; plan extended with the review-round items (planning/Vpol_plan.md).

2. **Literature pipeline.** The literature skill wants your OK per extraction batch; to avoid blocking, I read the few
   sources directly and quote only checked locations (`Vpol_JOURNAL.md`). Meanwhile: no `lit-extractor` notes; say if you
   want the full pipeline run for the Vpol citations.

> User: No need for a full literature review, but feel free to pull particular papers that are needed

> Claude: Followed: targeted reading only. This round: 1508.04592 (formalism), 1209.2421 (jet charge), 1006.2833 (HEPTopTagger mass ratios), plus our existing verified notes for the W-helicity and neutrino treatments.

3. **EOS space for a reco production.** User EOS is at 94% (1.89/2.00 TB) and the lpcpfnano group node at 97%
   (340/350 TB, of which srothman 24.2 TB). A Vpol reco production (charge-weighted E1C, W(ℓν)+V, tt̄) would need a few
   hundred GB at most. Meanwhile: reco-level work reuses the existing ZX_careful step-6b NANO (energy-weighted E1C,
   Z(ℓℓ)+V); before any new production I will size it and keep it under ~300 GB. Can old productions be deleted?

> User: The productions so far have been well within limits. Lets hold off on deleting old productions until we know it is needed

> Claude: Noted. Nothing was written to EOS this round (all new samples are generator level on /uscms_data).

4. **FSR systematic.** The Pythia FSR scale variation (×2, ×½) shifts ρ00 by ≈ 0.02, the leading systematic in most
   channels. A core cut on the constituents (θ < 2√M2) reduces it by ~40% at ~15% statistical cost. Meanwhile the AN
   uses all constituents and quotes the full shift; should the ×2 variation be the convention here, and is an in-situ
   constraint (jet mass, E1C radial profile) in scope?

> User: The x2 variation is the standard. We should investigate approaches to constrain it, and also the tradeoffs from migitagion strategies

> Claude: Done: x2 is used (Section 10.1). Constraint approaches and mitigation trade-offs are in Table 22 and Table 10 (see reply at Section 9 above).

5. **Next step: tt̄ (ℓ+jets) in full simulation.** It is the only channel with pure, large boson-jet samples and a
   known W density matrix (calibration of the response in data). It needs a new production (semileptonic tt̄ MiniAOD
   with a lepton+MET channel and AK8 constituents). Meanwhile nothing submitted (EOS quota, item 3). Go ahead, and with
   which size?

 > User: This will be the next step. Lets resolve all other open items first.

> Claude: Understood; this round resolved the other items. The ttbar full-sim production is the proposed next step (Section 11, item 1); I will size it before submitting.

6. **Colour reconnection and the azimuthal estimators.** At fixed decay angles the beam-referenced cos2φ estimator moves
   with the CR model (CP5-CR2: 0.015 on Re ρ+−; CR off: 0.13). Is a study of in-situ constraints (or of a reference
   axis other than the beam) in scope? Meanwhile quoted as a systematic.

> User: I'm not sure we will be able to produce meaningful in-situ constrains for this, but I am open to be proven wrong. Use of a different reference axis is definitely in scope. 

> Claude: Studied (Section 10.2): recoil and random references, and an in-situ periphery control. Summary: the random reference proves the effect is beam-correlated; the recoil reference does not help; the periphery monitors the CR/hadronisation model strongly but corrects only the extreme variations. Next: the b-quark reference in ttbar (natural, beam-decoupled physics plane).

7. **Decay-angle-decorrelated tagger.** The study finds this is the key development for the boson-tagged channels.
   In scope for this project? Meanwhile listed as a next step only.

> User: A short feasibility study might be appropriate, but definitely not yet. Lets first explore the existing mass-decorrelated taggers. 

> Claude: Done (Section 8.2, Table 20, Figure 11): mass-decorrelated ParticleNet and GloParT3, also without a mass window - both sculpt like the mass-correlated tagger. The decorrelated-tagger feasibility study stays deferred (recorded in Vpol_QUESTIONS.md).

8. **Joint fractions in W(ℓν)+V** use the true neutrino; the neutrino p_z ambiguity (TODO.md, W tag) is not treated.
   Meanwhile the AN says so.

> User: We will be interested in W(lnu) for ttbar semileptonic even if W+V is not viable (at least for now). We should explore the best way to treat the neutrino. We should check what has been done in previous work --- I seem to recall reading in one of the experimental papers that in some fraction of events the ambiguity is even lifted... 

> Claude: New Appendix B, Table 30: literature treatments (smaller |p_z| with real part for complex solutions - ATLAS WZ; random choice - ATLAS W angular coefficients, which states that no real solution exists in ~15% of events at low pT and up to ~60% at high pT, so the ambiguity is absent there - probably what you recall; the transverse L_P variable - CMS W polarization papers; top-mass constraint in ttbar). Gen-level test on the leptonic W of semileptonic ttbar (200-450 GeV): complex solutions in 6%, smaller |p_z| correct in 63%, and all methods lose only 2-7% in sigma(rho00), sigma(Delta) vs the true neutrino - at this boost both solutions give similar decay angles. Detector MET resolution, not included, will dominate.

9. **Literature check of the AN citations.** References are BibTeX from INSPIRE; claims attributed to 2610.38688 App. D,
   2008.04318 and 2110.02773 were read directly (Vpol_JOURNAL.md); the tool references (MadGraph, MadSpin, Pythia, CP5,
   FastJet, soft drop, WTA, polarized MadGraph) were not re-read. Run the literature pipeline on them?

> User: No need to run the literature pipeline. Just stick to reading only targetted important papers, validating bibtex against INSPIRE, and spot-checking claims against paper text. 

> Claude: Followed: new BibTeX entries are from INSPIRE; each new citation's claim was checked against the paper text (1508.04592, 1209.2421, 1006.2833) or our verified notes (2005.03799, 2209.14903, 1902.05759, 2509.13759, 1104.3829/2110.11231). One unverifiable claim about Pythia's resonance-decay ME corrections was replaced by the documented setting.

# Extra thoughts

General (maybe for an appendix): can we extract the expected spin density for t->W from the published results for the top quarks? 

> Claude: Yes - new Appendix A (make_top.py). For an unpolarized top, the W rho in the top-rest-frame helicity frame is diag(FR, F0, FL); our lab helicity frame differs by a rotation whose axis follows from the top and W momenta, and the rotated matrix is F0 + (F+ - F-)/2 n.J + ((F+ + F-)/2 - F0)(n.J)^2 averaged over events. With the simulation's F this reproduces the simulated lab rho (max deviation 2.0 sigma); with the measured ATLAS+CMS F0 = 0.693, FL = 0.315 it predicts rho00 = 0.543 at 200-300 GeV (simulation 0.560 +- 0.008). So the ttbar lab-frame W rho is predicted from published top results at the 0.01-0.02 level.

What is the best way to select high-purity ttbar semileptonic and fully hadronic? 
Abhijith mentioned something about dalitz cuts for ttbar fully hadronic...
We should check what is done in the literature for the ttbar spin correlations/spin density/entanglement/etc papers... 

> Claude: Appendix C (brief). Semileptonic: lepton + MET + two b tags is standard and pure. All-jets: the 'Dalitz' cuts are most likely the HEPTopTagger mass-ratio criteria (1006.2833, read: Rmin < m23/m123 < Rmax with R = (0.85, 1.15) m_W/m_t, 0.2 < arctan(m13/m12) < 1.3 and two alternatives; the paper itself does not say 'Dalitz') - they identify the W subjet pair inside a merged top jet, which would recover the high-pT all-jets tops our b-separation discards. Caveat: the subjet/mass-ratio requirements themselves sculpt the W decay. A literature survey of the ttbar spin/entanglement selections was not done this round (targeted reading only); the analysis notes of TOP-18-006 and the ttbar entanglement analysis would be the place.