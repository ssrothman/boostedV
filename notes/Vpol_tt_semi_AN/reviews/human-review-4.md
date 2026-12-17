# Follow-up from human-review-3

Clarification: in Pythia and Herwig, does the parton shower and FSR move the W momentum? Is it clear whether we should consider the W before of after this radiation? Is this recoil handled differently in Pythia and Herwig? I seem to recall there are some various recoil settings one can toggle in both programs --- it may be useful to do a quick study of the imapct of these (maybe as an Appendix) 

Jets with incomplete containment: is there anything we can do to detect these without the mass window? Maybe by looking for additional jets nearby to the first jet? One could imagine adding a "resolved" category to cover lower top pT in addition to the "boosted W" category (main focus) and "boosted top" category (three prong jet).

Madgraph polarized samples: I am still very concerned that madgraph does not produce fully-polarized samples when asked for them. Are we sure we are considering the right reference frame? Or is this a bug in madgraph? We need to understand what is going on here. Is it related to the recoil from the parton shower? Or is it related to the fact that the ttbar frame is not exactly the production frame?  

> Claude: Solved: it is MadGraph's weight truncation in the unweighting, not the frame and not the shower. The deviation is
> already in the LHE momenta (no shower): `{T}` has f0 = 0.0212 ± 0.0025 in MadGraph's frame. That frame is the partonic
> c.m. frame (the `me_frame` default, Buarque Franzosi et al., 1912.01725 App. A.3), which for our decay chains is the
> tt̄ rest frame. In the top rest frame f0 is 0.20, so the top frame is not MadGraph's frame. The ME itself is exact (round
> 3). Turning off helicity recycling or sampling helicities by Monte Carlo leaves 0.013 (3.7σ). The cos θ shape of `{T}`
> has a deficit at both end bins (pulls −3.8, −4.7; χ² 83/18), exactly where |M_T|² is largest. MadGraph's unweighting
> caps the largest weights so that up to 1% of σ is not represented (`trunc_error = 1e-2`, and `trunc_max` in the Fortran).
> A decay-chain resonance's decay angle is sampled flat, so the largest weights sit at the peaks of |M_T|². With a patched
> MadGraph copy that does not truncate (`*_notrunc`), `{T}` gives f0 = −0.0008 ± 0.0035 with the pure shape (χ² 14.8/18),
> and `{0}` gives 1.0045 ± 0.0024. The SM chain is not affected (0.5765 ± 0.0031 untruncated vs 0.5776 ± 0.0013), so the
> nominal samples stand. AN Section "Polarized samples", new item 5 (`make_mgtests.py`); the untruncated direct samples
> are showered with the new records (r4).

# General

We should compare w.r.t. doing an explicit declustering of the boosted jet into two subjets and using their axes as the quark directions. 

> Claude: Done, with an interesting result (Section 7, Table `tab:variants`, row "two exclusive-kT subjets"; 4M samples).
> The jet is declustered into two exclusive-kT subjets, and their axes and energies are used as the two quarks.
> - Precision: the same as the nominal energy flow.
> - FSR shift: several times smaller (0.017/0.012 on ρ00/Re D, against 0.081/0.029 for the nominal, MC uncertainty 0.013).
> - Shifts under CP5-CR2, Herwig 7 and Vincia: as small as the nominal's or smaller.
> - Their finite-boost form, in contrast, is strongly FSR dependent.
>
> This makes the subjet observables the best candidate for the nominal. Changing the nominal is your call: the AN
> presents the comparison and leaves the choice open (it will be in the round report). Their charges carry little odd
> information (Table `tab:estodd`).

Workflow: Update the scheme for the two review passes (ie both the code review and the AN review) to work as follows:
 (a) The review agent makes it pass and writes up feedback as already implemented
 (b) Instead of reporting its feedback as a message, the agent writes it into a markdown file akin to the human-review.md files I have been writing.
 (c) The main agent responds to the feedback exactly as to the human-review.md feedback I have been writing
 (d) The review agent reads the responses, and offers additional feedback as needed. The review pass only completes when all items have been resolved to the review agent's satisfaction.
    
> Claude: Done. CLAUDE.md (workflow step 6), the an-writing skill (*Reviews*: steps 1–4, file names
> `agent-review-<N>-reader.md` and `agent-review-<N>-<topic>.md`, kept like the human reviews), `.claude/agents/reviewer.md`
> and `an-reader.md` (they now write their review file and append `> Reviewer: resolved` or a follow-up under each reply),
> pointers in the cmssw-dev and bvana-analysis skills, README. This round's passes use it
> (`agent-review-4-stats.md`, `agent-review-4-records.md`, and the reader pass).

If we need to generate larger gen samples from which to extract templates, run studies, etc with appropriate MC precision then go ahead and do so (within reason).

> Claude: Done, 4M events per sample (your answer). Nominal: ten 400k LHE runs of the decay chain (tmpl0–9), each
> showered with records v2 (all particles, B hadrons, AK4 jets, subjet labels → AK4, wide-region, two-subjet and three-subjet
> records), about 7.6 GB per 4M set, on EOS (scope rule updated). Variations are showered from the same LHE events:
> - finished: reseed, CP5-CR2, RF recoil;
> - running: CP5 up/down, stages LO/FSR/Had, Vincia;
> - next: CR1, CR off, MPI off, no ME corrections, global recoil, and Herwig with three settings.
>
> A 4M inclusive decay chain without the W-pT cut is also generated for the resolved category.


Statistics: I'm not sure how appropriate gaussian statistics is here. The spin-density matrix elements are hard-bounded by -1 \leq rho_ij \leq +1, and also by the triangle inequality, and also by the requirement that the spin-density matrix be positive-semidefinite. Is there any way to encode these constraints in the fit? Can we extract robust non-guassian confidence intervals? How computationally expensive would that be? 

> Claude: Yes, done (`bvana/intervals.py`; Section "Confidence intervals in the physical region" and Table
> `tab:intervals`).
> - The density matrix is parametrised as ρ = LL†/tr(LL†) (Cholesky). That is positive semidefinite by construction,
>   which implies |ρ_ij| ≤ 1 and the triangle inequalities. The range of each parameter comes from the eigenvalues of
>   its matrix.
> - Frequentist: profile likelihood ratio with a Neyman (Feldman–Cousins) construction. The toys are drawn at each
>   tested value and fitted with Poisson replicas of the templates, so the template noise is in the interval. A unit test
>   reproduces Table X of Feldman–Cousins.
> - Bayesian: Metropolis sampling with a flat prior over the physical region (the uniform measure on density
>   matrices). A unit test checks it against rejection sampling, and the coverage is measured in 200 pseudo-experiments.
> - Cost: one fit takes about a millisecond. A full scan (21 tested values × 200 toys) takes a few CPU-hours per
>   parameter, about 9 CPU-hours for the slowest (Δ near the boundary), run as one condor job per tested value.


# AN review

General: the structure and style are greatly improved. 

## 1

"Why the hadronic W is hard" section should also acknolwedge the existence of a resolved topology where the two quarks are in two different jets. 

"Status and scope": there are no longer any missing cross-sections

> Claude: Both done. The introduction now names the three topologies (resolved: the two quarks in two jets, ΔR ≈ 2m_W/pT;
> boosted W; boosted top) and points to the new categories subsection (Section 4). The "missing cross sections" are
> removed from "Status and scope" and from the caption of the cross-section appendix.


## 2

### 2.1

Eqn 1: Is the second sigma in the denominator a typo? 

> Claude: Not a typo: the denominator sums over the helicity as well as over the unobserved quantities, which normalises the
> trace to one. Rewritten with the unobserved configuration written out ($\sum_\Phi$) and the helicity index named, plus a
> sentence saying what the denominator does.

Eqn 2: 
 - seems to run off the end of the page --- maybe reformat as multiple equations over multiple lines? 
 - Why do some of the matrix elements as Re[x] + Im[x], and others as just x and x*. I think lets prefer to write (inside the matrix) x and x*

> Claude: Split into the matrix (with $\rho_{+-}$, $\rho^*_{+-}$ inside) and a separate equation for $D$, $S$, $\Delta$
> (Eq. thetadefs); it fits the page now.


### 2.2

The matrix is diagonal in the top rest frame? Is that really true? This would be an interesting fact to see in simulation (and maybe even to measure). 

> Claude: Yes, to the precision of the simulation. In the top rest frame, with z along the W, all six off-diagonal parameters
> are compatible with zero (within ±0.008 at 0.002–0.004 per 400k sample; ρ00 = 0.69, Δ = ∓0.30). In the laboratory, Re D ≈ 0.09.
> The reason is that, with the top spin summed, each W helicity comes with a different top spin projection on the W axis, so interference between W
> helicities needs a polarized top. The off-diagonal elements in the top frame would therefore measure the top polarization
> transverse to the W direction (small in the SM): a possible measurement. New paragraph and Table `tab:framesrho` in
> Section "Truth" (`make_frames_rho.py`).

### 2.5

Joint density matrix: 
 - What is xi here? Is it the same as xi from the prev section? 
 - What are these B matrices? This is just an alternative parameterization of rho12? 
 - Where do the connected correlations come from?  
 - General: where does this formalism come from? It would be nice to have a citation for more details. 
 - What are the dual f functions? 

> Claude: Rewritten in Section 2.5:
> - ξ is the same eight parameters as in Section 2.1 (now said explicitly).
> - $B_a$ are the coefficient matrices of ξ_a in Eq. 2, $\rho = B_0 + \sum_a \xi_a B_a$ (example $B_{\rho_{00}} =
>   \mathrm{diag}(-1/2, 1, -1/2)$). They are a basis of Hermitian 3×3 matrices, so $B_a\otimes B_b$ expand any joint matrix,
>   as Ashby-Pickering et al. (2209.13990, Eq. 2.7) do with Gell-Mann matrices.
> - The connected correlations are derived: a product state has $\Theta_{ab} = \Theta_{a0}\Theta_{0b}$.
> - The dual functions are written out (Eq. dual; for example $f_{\rho_{00}} = 2 - 5\cos^2\theta$, $f_\Delta = -2\cos\theta$) and
>   identified with the Wigner P symbols of that reference (its Eqs. 4.17, 5.20), including its condition of no selection,
>   which is why we need a response. Citations verified by the literature pipeline (`literature/notes/2209.13990.md`).

## 3

### 3.1

Is the "truth" before or after this parton shower recoil? 

> Claude: Before: the hard-process (LHE) momenta, before any shower recoil (now said explicitly in Section 3.1). The shower
> recoil is part of the response.

### 3.6

The first paragraph is typeset really weirdly, with the justification creating large gaps between words. Please fix

> Claude: Fixed: the configuration, manifest and tags are now an itemized list (the long unbreakable paths caused the
> gaps); also updated for 2025–2026 (the 2024 MC stands in per PPD).

## 4

General: I think we should adjust the strategy slightly: there are three signal categories:
 - "Resolved"
     - Two jets from the W, plus 1 b jet
 - "Boosted W"
     - One two-prong jet from the W, plus 1 b jet
 - "Boosted top"
     - One three-prong jet including the W and the b quark 
where we reconstruct the top quark as 1, 2, or 3 jets. 

> Claude: Adopted: new subsection "Exclusive categories: resolved, boosted W, boosted top" in Section 4
> (`make_categories.py` at generator level on the 4M samples, `make_reco_categories.py` on the 2024 pilot).
> - Generator level: all six priority orders and top-pT thresholds of 300/400/500 GeV are compared by the precision of
>   the summed information, per bin of the true W pT (Table `tab:categories`). The order hardly matters: the best of the
>   18 configurations is within 5% in σ(ρ00) of the fixed order top > W > resolved with 400 GeV, in every bin. The best
>   configuration is picked on the same events, so that small gain is an upper bound, and the fixed order is the
>   baseline. The boost decides which category carries the information: resolved below 250 GeV, boosted W at
>   250–500 GeV, boosted top about 40% of the events above 500 GeV.
> - Detector level (pilot): the resolved category has the best signal precision (σ(ρ00) 0.009 against 0.012 for the
>   boosted W, W⁺) at the lowest purity (43% against 57%); boosted top is the purest (76%) but small (Table `tab:recocat`).
>   The pilot records require an AK8 jet above 200 GeV, so the resolved yield there is a lower bound.


### 4.1

What if we required two b-tags. Would that help the purity? Or cost too much in signal? 

What if we vetoed a third b-tag? 

What if we selected merged jets by veoting additional nearby jets? 

> Claude: Studied on the 4M samples (Table `tab:catwsel`, W category alone, pT ≥ 200 GeV, W⁺):
> - two b tags outside the W jet: the fraction of contained W jets rises from 85% to 93%, but only 37% of the events stay,
>   and σ(ρ00) worsens from 0.0082 to 0.0125;
> - a veto of a third b tag: changes nothing (99% of the events stay, same purity and precision);
> - a veto of AK4 jets at 0.8 < ΔR < 1.5 of the W jet: keeps 57% of the events with no gain in containment (84%), σ(ρ00)
>   0.0113.
> The baseline (one b tag outside) is kept.


### 4.2

Table 8: doesn't fit on the page :(

> Claude: Shorter column headings in `make_genselection.py` (the definitions moved into the caption); the table is
> regenerated with the 4M samples.

### 4.3

Can we use situations where there is an extra jet near the main jet to control the rate of uncontained jets? Or do something else clever from the event topology? 

> Claude: Partly answered by the categories: an uncontained W often has its second quark in a nearby AK4 jet, and such
> events now enter the resolved category when the pair passes its mass window. A veto of nearby jets does not raise the
> containment of the boosted-W category (item 4.1, 85% → 84%), so nearby jets do not identify the uncontained W jets
> there. A dedicated control (the rate of uncontained jets measured in events with a nearby jet) is not done yet.


### 4.4

I think more detail is needed about these different approaches. But I probably agree with the baseline appraoch.

## 5

I really like setup with the x axis along the b quark direction enhancing the interference terms. Are there any other frames that might have enhanced interference or entanglement setups? Some frame which aligns with the ttbar system? Or something else clever? 

> Claude: Studied with `make_frames_rho.py` (new paragraph in Section "Truth", Tables `tab:framesrho` and
> `tab:framesctrl`; LHE truth, 1.3M events):
> - Interference (the off-diagonal size): x toward the b quark maximises it, in the laboratory and in the tt̄ frame
>   (0.29 and 0.28 for the hadronic W, against 0.09 and 0.04 with x toward the beam). In the top rest frame the matrix
>   is diagonal (below 0.01), see 2.2.
> - Connected correlations of the joint matrix: largest in the tt̄ frame with x toward the beam (0.146, against 0.101
>   in the laboratory and at most 0.08 in the top frames); the null test (each hadronic W paired with the leptonic W of another event) gives 0.014–0.021.
> - Entanglement: none in any frame. The smallest eigenvalue of the partial transpose is compatible with the separable
>   null test everywhere (the slightly negative value in the top frame is reproduced by the null test).


To what extent is it possible to set up the measurement such that the selections on the leptonic and hadronic decays are symmetrical, so that they bias in the same way and the measurements are still comparable? I guess the pull is still not that large...?

> Claude: Done (Section "Truth", Table `tab:calibsym`). Without selection, the hadronic and leptonic ρ of the same
> charge agree (χ² = 18/16). The asymmetry comes from the requirement on the other W: a lepton for the hadronic W and a
> W jet for the leptonic W give χ² = 44/16 (largest pull 3.9σ). A symmetric requirement (both decay products of the other W, the neutrino included, within
> ΔR = 0.8 with pT > 27 GeV, and its b outside) restores the agreement (χ² 14/16, largest pull 2.1σ), but keeps only 49%
> of the hadronic events. As you suggested, I kept the asymmetric selection as the measurement and the symmetric one as
> the cross-check (Section "Plan"). Please confirm, since halving the hadronic sample is your call.


## 6

Eqn 11: it is confusing to use the letter a as both an index (in the numerator) and a quantity 9in the denominator). Please fix.

> Claude: Fixed: index $j$, acceptance coefficients $\varepsilon_j$ (Eq. 11 and the fit equations).

Please elaborate on how eqn 11 is derived, and how it relies on the production-model dependence assumption. 

> Claude: Added (Eq. linderiv): with $W_\xi = w_0 + \sum_j \xi_j w_j$ inserted in Eq. 10, the numerator is $N_0(c_k + \sum_j
> R_{kj}\xi_j)$ and the denominator $N_0(1 + \sum_j \varepsilon_j \xi_j)$ when every W in the bin has the same ρ. If ρ varies
> with the production kinematics, $\xi(\Phi) = \bar\xi + \delta\xi(\Phi)$, an extra term appears: the covariance over the bin
> of $\delta\xi(\Phi)$ with the local response $\int w_j G_k\,d\Omega$. That term is the production-model dependence. It vanishes
> if the response does not vary within the bin, and it is the same in data and simulation if $\delta\xi(\Phi)$ is.

How can I think about the situation xi=0? Isn't this the unphysical situation where the entire spin-density matrix is full of zeros, and the cross-section is exactly zero? 

> Claude: ξ = 0 is not the zero matrix: by Eq. 2 it is ρ = diag(1/2, 0, 1/2), a transverse W with equal ± fractions and no
> interference, a physical state with unit trace. It is only the origin of the parametrisation. $c_k$ is the mean for such
> W bosons, and the denominator is the yield relative to theirs (now in the text after Eq. 11).

For sec 6.6:
 - Is this used to actually correct the precision, or just to convert unphysical constraints into "no constraint"? We need to be able to do the former, in order to report covariances and/or confidence intervals which are physically meaningful.
 - Can we somehow just adjust the uncertainties to absorb this effect? 

> Claude: Replaced by intervals that are physically meaningful (reply to *Statistics* above). The quoted intervals are the
> Feldman–Cousins ones. They include the template noise (toys fitted with template replicas) and never leave the physical
> region. The "Gaussian σ" column of Table `tab:intervals` is only the data-statistics reference. The template noise is
> therefore not absorbed by a correction factor: it is in the construction.


 ## 7

 What changes if we use the total jet energy in the denominator of $z$ rather than the sum over particle energies? From a first-principles perspective this would be prefered. 

> Claude: Studied (Table `tab:variants`, rows "z by the jet energy"). For particles above 1 GeV and for the larger
> regions it brings no improvement: same or worse precision, and a larger FSR shift. For charged particles only it fails.
> Every observable becomes proportional to the charged energy fraction of the jet. That fraction varies widely from event
> to event (10–90% quantiles 0.39–0.86) and between generators (median 0.63 in Pythia, 0.68 in Herwig). The precision on
> ρ00 halves, and the Herwig shift of Re D (0.92) is outside the physical range. The AN says the variant is not usable.

Do we use the finite-boost forms? Or the boost-insensitive forms? 

> Claude: The nominal observables are the small-angle forms (now stated in Section 7). The finite-boost forms are a
> variant. On the 4M samples they have larger FSR, CP5-CR2 and Herwig shifts, so the small-angle forms stay.

How can it be that our estimators of theta are boost-insensitive? Surely this quantity is strongly changed by the boost?? 

> Claude: Clarified in Section 7. Every laboratory angle depends on the boost, but in the small-angle limit all of them
> scale with the same factor m_W/E. The observables are ratios of angular moments (for example M1²/M2), so the factor
> cancels: the boost sets the size of the angular pattern, and the decay angles set its shape. The approximation is
> quantified (deviation of P̂2 0.028 at γ = 2.5 and 0.007 at γ = 5). The finite-boost forms are exact at any boost.

Does the discussion of the boston momentum estimate belong here as well (maybe after the axis paragraph)?

> Claude: Yes, moved: paragraph "Momentum" after the axis discussion in Section 7.

Given that the main loss of information is related to energy moving in/out of the jet from the shower, what if we reclustered even larger jets (AK12? AK15?) for the E1C calculations (still using the AK8 jet for the energy and axis etc pieces, as it is already well calibrated). Does that help? Or do we just run into more extraneous energy flow, e.g. from the b quark? 
Alternatively, could we somehow inteliigently chose a radius per event past which we hit other jets/other energy patterns, and compute the E1C as far out as possible? 
Or something else clever along these lines? 

> Claude: Studied on the 4M samples (Table `tab:variants`): regions R < 1.0, 1.2 and 1.5 about the AK8 axis (AK8 axis
> and energy kept), and an event-adaptive region that extends to 0.4 before the nearest other AK4 jet (between 0.8 and
> 1.5).
> - Precision: they all lose precision, increasingly with R (σ(ρ00) 1.12, 1.28 and 1.57 times the nominal; adaptive
>   region 1.26).
> - Model shifts: the Vincia shift grows with R, and the FSR shift decreases only at R < 1.5.
> - So they do not pay, and are not used.
>
> The idea that does work, with the same motivation, is the two-subjet declustering (reply under *General*): it reduces
> the FSR dependence at no cost in precision.

It would be nice to have a table of the correlation for each harmonic at each stage. 

> Claude: Added: Table `tab:stagecorr` in Section 7 (two quarks, FSR only, FSR + hadronisation, full generator level,
> detector level).
> This also exposed a mislabel. The old "two partons" row was the jet's hadrons about the true W direction, not the
> partons. The parton stage is now computed from the two decay quarks, and it agrees with jets of unshowered partons
> event by event. The energy-flow correlations are 1.00 at parton level; the shower causes the main loss.

We should also perform exactly the same analysis for the charge-flow observables. 

> Claude: Done, in the same table (Q_z and Q_dip per charge). The charge flow correlates 0.86 (Q_z) and 0.76 (Q_dip)
> with its harmonic for the two quarks, 0.32 and 0.54 after FSR, and −0.01 and 0.05 after hadronisation. The charge
> information is lost in the hadronisation, not in the shower. Table `tab:eststage` shows the same for the precision.

Fig 9: interesting that hadronization actually brings the P2 distribution back closer to the unshowered partons. Is that expected or understood? 

> Claude: The new stage table confirms it. With the same LHE events, the correlation of P̂2 with its harmonic is 0.857
> after FSR alone and 0.889 after FSR and hadronisation, and similarly for the other energy-flow observables.
> Tested as you asked (tmpl0, the same events at both stages, LHE truth):
> - Not a selection or truth effect: the gap remains on the events selected at both stages, with identical truth angles.
> - It comes entirely from uncontained W decays. Where both quarks are inside the jet at both stages (78%), nothing
>   changes (0.89 → 0.90). Where one is outside, the correlation rises from 0.21 to 0.33, mostly for asymmetric decays.
> - The jet regains angular spread, not energy. Of the jets below 60 GeV at parton level, 22% are above it after
>   hadronisation (4% the other way), while the jet pT does not change.
>
> Interpretation (not isolated): the W is a colour singlet, so its string spans the two quarks. When the soft quark is
> outside the jet, part of the hadrons from that string fall inside it, and the jet regains part of the angular
> pattern that the parton-level jet, holding only the hard quark, had lost. `make_stages.py` now computes this on the
> 4M samples. The finding is documented in a new appendix, "Hadronisation and the uncontained W decays"
> (`app_hadronisation.tex`), with a pointer from the stages paragraph of Section 7.

Re: the requirement on P2: It might be worth checking whether such a requirement would reduce (or increase) the systematic uncertainties. 

> Claude: Checked (Table `tab:variants`, last row). P̂2 > −0.4 costs a little precision (σ 1.05/1.09 times the nominal)
> and reduces the FSR shift of ρ00 about four-fold (0.019 against 0.081). Its other model shifts are similar to the
> nominal's. It removes the most symmetric decays (cos θ ≈ 0).

I thought we saw earlier that pT weights dramatically reduced the hadronization/color reconnection uncertainties. Was this incorrect? What changed? 

> Claude: Partly right. On the 4M samples, pT weights halve the Herwig shift (−0.006/+0.006 against −0.014/+0.015) and
> reduce the CP5-CR2 shift. But they increase the FSR shift (0.093/0.044 against 0.081/0.029) and the Vincia shift of
> Re D (−0.029 against −0.007). The earlier result came from a much smaller sample, whose MC uncertainty (about 0.03 on
> these shifts) was larger than the differences. Energy weights stay nominal, because the exact relations hold for them.

Sec 7.5: oh here is the discussion fo the charge-flow observables. I think separating the energy-flow and charge-flow is fine, but the structure needs to be made more clear. 

> Claude: The charge flow is in its own subsection ("Charge-flow observables and the odd parameters"), with its stage
> comparison (Table `tab:eststage`) and its own variant table (`tab:estodd`). The energy-flow part ends with the stage
> correlations, which now include the charge flow, so the two meet in one table. Please say if you want a different split.

For the jet charge observables: interesting that we see that they contain no information. They have been measured usefully in LEP data: https://arxiv.org/abs/2608.15367; https://arxiv.org/abs/2608.15357
What are they doing differently? Can we learn anything from what they are doing to improve our strategy? 

> Claude: Read and verified (literature notes `2608.15357`, `2608.15367`). Their observable is not a jet charge: it is the
> charge flux of all tracks against the polar angle to the beam, each track weighted by its charge alone (no momentum
> weight), and only tracks with pT > 2 GeV. Their stated reason for the threshold: charge-symmetric tracks from soft
> fragmentation add to the fluctuations without adding to the mean.
> We tried the same (Table `tab:estodd`, new paragraph in Section 7, citation added). Unweighted charges (κ = 0) of the
> particles above 2–4 GeV give σ(Δ) of 0.13–0.18, against 0.45/0.40 for the nominal κ = 0.5, and σ(Re S) of
> 0.036–0.048, against 0.073/0.079. That is the best charge flow we have, but still not a useful measurement of Δ.
> Caveat: these variants exist only in the reseeded sample, and the precision of a weakly constrained parameter is noisy.

## 8

I am still a bit nervous about this spurrious constraint. If we got a measurement e.g. Delta = 0.6 +- 0.34 we might report a 96% confidence that Delta > 0 despite the fact that there is actually no constraint. Simply flagging individual quantities as "unconstrained" is not a sufficient approach: we need to produce confidence intervals which are actually robust. 

> Claude: This is now what the intervals do (Section "Confidence intervals in the physical region"). Your example is
> exactly the Δ case: its Gaussian σ is 0.47 (W⁺, energy + charge flow), larger than the physical bound
> |Δ| ≤ 1 − ρ00 ≈ 0.43. The FC 95% intervals, [−0.41, 0.40] for the W⁺ and [−0.40, 0.41] for the W⁻, run to that
> bound, so no spurious constraint is reported. The 68% intervals, [−0.40, 0.14] and [−0.11, 0.40], reflect the
> opposite sign of Δ for the two charges. The Bayesian intervals cover the generated value in 62–78% of the
> pseudo-experiments (expected 68 ± 3%).


Closure: I am concerned that the means are reasonably far from zero. E.g the mean +0.12 indicates a bias of ~10% right? This seems like a big problem. 
Okay looking at Fig 12 the problem seems to be that there is just huge noise in the histograms. We need to do many more pseudoexperiments so that we can produce pull distributions which have any hope of looking gaussian. 
It would also be nice to have a plot of the mean bias as a function of the shift for each observable. Ah such a plot is in Fig 13 --- Okay I am again concerned that these responses are not flat. I am also concerned that the W+ and W- are so different (unless you have an explanation for this). It might be nice to have versions of this plot where the y axis is not divided by sigma (in addition to plots in the style of Fig 13). 
But in general these pulls look on average nonzero, which seems like a big problem to me --- I do not think this demonstrates sufficient closure. 

> Claude: Redone on the 4M samples (Section "Closure", rewritten). Templates and pseudo-data come from independent
> events: five LHE samples each. There are three tests:
> - Fit procedure: 2000 Gaussian pseudo-experiments per charge at the data yield, about the template prediction, at
>   shifted targets. The pull means are between −0.01 and 0.00 (each ± 0.01) and the widths 1.00–1.01 over 20 000 pulls
>   per method. With template replicas and the total uncertainty the widths are 0.84–1.03 (the W⁻ quadratic moments
>   excepted, below). The large noise you saw in Figure 12 was too few
>   pseudo-experiments (20).
> - Bias on independent events: the whole pool fitted with the template response. The deviations scatter as expected
>   for their uncertainties (the largest is about 2 of them). The pool is only 1.5 times the data yield, so a bias is
>   resolved to about one data σ, not to 0.1σ; resolving 0.1σ needs samples about 100 times the data. That is a decision
>   for you (it will be in the round report).
> - Subsamples without the Gaussian assumption: χ² probabilities of at least 0.08.
>
> Residual against shift (Figure `fig:methresid`, plus an absolute version, `fig:methresidabs`): flatness is now judged
> by the slope, and every slope is compatible with zero (within 1.4σ). The W⁺ and W⁻ curves come from independent events,
> and all points of one curve share those events. Their offsets are therefore one fluctuation of the pool and the
> templates, which is the W⁺/W⁻ difference you saw. The W⁻ quadratic moments do not converge on template replicas and are
> marked "diverges".


When we fit only the even parameters are we holding the odd parameters fixed to their MC values? 

> Claude: Yes: fixed to the generated values (the production density matrix of the template sample). The table
> captions say "odd fixed".


Which approach are we taking as the nominal? 

> Claude: The linear moments (paragraph "Choice" in Section "Methods"). They close in all three tests, they are as
> precise as the other methods for the even parameters, and their response is the easiest to understand and vary.


## 9

Cf comments from section 8

For the joint matrix: are the correlations more aparent in a different basis? This would be very important to know. Please experiment and find out (cf comments from sec 5)

> Claude: Yes: the tt̄ rest frame with x toward the beam gives the largest connected correlations (0.146 against 0.101
> in the laboratory; the top rest frames give at most 0.08), see the reply to Section 5. No frame shows entanglement.


## 10

Please update with the results of the pilot runs. 

> Claude: Done: new paragraph "Detector level" in Section 10 (`make_reco_categories.py` on the 2024 pilot, with the
> m_tt slice stitched to the inclusive sample). The merged regime is the boosted-top category of Section 4: an AK8 jet
> above 400 GeV, soft-drop mass 140–220 GeV, GloParT top score above 0.5.
> - The W pair is chosen as the two subjets without the most b-like one, using the UParT score of nearby AK4 jets. That
>   choice is right in 79% of the tt̄ candidates, against 61% for the pair with mass closest to M_W.
> - The category has 20k events per 100 fb⁻¹ at 76% purity, and σ(ρ00) of 0.036 (W⁺) and 0.044 (W⁻), signal only.
> - That is a small addition at the pT of the pilot, growing with pT (Table `tab:categories`).
> The resolved and boosted-W categories of the pilot are in Table `tab:recocat` (Section 4).

## 11

Who cares about the identical study on a smaller sample? Just quote the highest-statistics results available. 

> Claude: Agreed and done. Section 11 now quotes only the 4M-event set (`make_syst.py` ported to the ten pooled LHE
> samples). The `TTsemi` and `tmpl0` tables are removed from the AN. The larger sample also settled the round-3 open point:
> - The charge tension is gone. Every W⁺/W⁻ difference is within 1.4 MC standard deviations (Herwig 0.2). It was a
>   fluctuation of the 400k sample.
> - The FSR hint without the window is not confirmed: the shifts there are compatible with zero.

I think we need to study the observable design choices (eg the pT vs energy weights) in the context of these modeling uncertainties. And we need to do so in as large MC statistics as practical. 

> Claude: Done in Section 7 (Table `tab:variants`). Every variant of the observables is evaluated on the 4M samples under
> the FSR scale, CP5-CR2, Herwig 7 and Vincia, with a reseed null test and a paired-bootstrap MC uncertainty of about
> 0.003 on the shifts.
> - The two-subjet observables have the smallest FSR dependence at equal precision (reply under *General*).
> - pT weights trade a smaller Herwig and CR shift for a larger FSR and Vincia shift.
> - The choice of the nominal is for the end of this stage, as you said.

We should also include the CP5 eigentunes in the variations list. Ah it is! On the smaller sample. Drop the studies on the smaller sample, and rerun all of the variations on the largest sample available/practically generateable. 

> Claude: Done: CP5 up and down, CP5-CR1, CP5-CR2, no CR, no MPI, Herwig 7, Vincia and a reseed, all showered from the
> same 4M LHE events (Table `tab:systhad`). The CP5 eigentunes and CR1 move ρ00 by at most about two statistical standard
> deviations per 100 fb⁻¹. Herwig moves it by about six (+0.050/+0.049 for W⁺/W⁻).

We can also study the Vincia shower to change only one thing at a time w.r.t. parton shower vs hadronization. 

> Claude: Done: Vincia with the same Lund hadronisation (Tables `tab:systhad` and `tab:variants`). It moves ρ00 by
> −0.007 ± 0.006 (W⁺) and −0.017 ± 0.005 (W⁻), much less than Herwig 7 (+0.05), which changes both the shower and the
> hadronisation.
> This points to the hadronisation (cluster against string) as the main part of the Herwig difference, an inference
> consistent with the hadronisation appendix. A Herwig sample with the Lund string would test it directly.

It seems clear that if we can find any way to mitigate the uncontained stuff without the mass window we should try to do so. 

> Claude: Three handles studied this round:
> - The exclusive categories (Section 4): an uncontained W whose second quark forms its own AK4 jet can enter the
>   resolved category.
> - The requirement P̂2 > −0.4: a small loss of precision, and the FSR dependence of ρ00 cut about four-fold.
> - The two-subjet observables: an FSR dependence several times smaller at equal precision.
>
> Vetoing nearby jets does not raise the containment (Section 4.1). Without the window the FSR dependence is compatible
> with zero (Section 11), so the window is what makes the response FSR dependent. Whether to drop the window in favour of
> a fitted uncontained rate is open: with the rate floating, σ(ρ00) worsens by a factor of about three (Section 11).

# Responses to Vpol_tt_semi_QUESTIONS

1. The initial pilot without the various corrections is fine. 
2. Seems reasonable. Do we really not need the QCD background? 
3. We should fix the matching, but it is okay to have no dressing in the scaled-up production
4. Run the pilot and then we can discuss how much to scale up.
5. See my comments on the AN. If we can without too much cost symmetrize the selections that is ideal. Otherwise we can just quote them both, with the test w.r.t. prediction being a cross-check. 
6. See my comments on the AN. We need to do something more robust than just labeling a quantity as "constrained" or "unconstrained".

> Claude: Done: Feldman–Cousins and Bayesian intervals in the physical region (replies to *Statistics*, 6.6 and 8).
 