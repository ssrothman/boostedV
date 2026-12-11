# Steps

1. Commit and push the work from step 4
2. Change to use my factorized skill marketplace
3. Update the workflow, skills, etc for better performance
4. Do a fifth iteration on the Vpol_tt_semi study

# Details

## Step 1: commit and push

All of the details needed should be in the plan, journal, and/or git diffs. Commit in whatever number of commits seems appropriate, with useful messages. 

## Step 2: Upgrade to use the factorized skill marketplace

We built separately a personal skill marketplace and generalized skills. We should replace the relevant skills here with those from the marketplace. Details should be in the journal and plan file for the marketplace. 

## Step 3: Upgrade the workflow

We should perform a comprehensive review of the setup, skills and workflow and make upgrades. Record of how things have gone in the previous passes should be recorded in various plan and review markdown files, as well as in the journal(s). 


Things I like about the current setup:
 - The review passes catch a lot of mistakes 
 - The dialogue between main agent and review agents via markdown review files is effective and trackable
 - Much of the reusable functionality is correctly encoded in skills so we don't need to rediscover the wheel each time
 - Grid jobs are managed reliably and the /loop functionality tracks them, notices any problems, and makes corrections. This automates what would otherwise be a hugely painful process 
 - Automation with claude enables fast and effective prototyping of new ideas

Things I do not like about the current setup:
 - The main agent is too conservative and reluctant to make large updates, e.g. to the structure of the note
 - We waste a lot of time running grid jobs with broken/bugged code, which is only noticed on the review passes
 - In general too many mistakes make it through the main agent and are only caught after expensive reviews 
 - The structured test cases and mutation testing are a nice idea, and do catch a lot of bugs, but are also very expensive in terms of time and compute, and somehow still let through a large number of bugs/errors (especially conceptual errors). I think we spend too much time running structured tests of trivial functionality, and then writing large numbers of mutation tests to prove that the tests pass and discriminate, and not enough time writing code that is just correct from the start
 - We are too rigidly attached to a particular structure, study, and workflow through the CLAUDE.md and skills. It would be better if we were more agile. 
 - Documentation, READMEs, etc occasionally drift out of sync with code
 - We occasionally waste time reinveting the wheel and writing code that we have already written, maybe with only minor tweaks. We should instead write reusable backbone code/libraries etc, which is called by lightweight wrappers for each individual use case. 

Please review the entire setup, including the skills, READMEs, CLAUDE.md, and anywhere else that functionality and workflow is dictated, and suggest and make improvements. Please feel free to suggest additional improvements that I have not suggested, or any other ways to make our work more effective, efficient, and reliable. 

## Step 4: Vpol_tt_semi iteration five

This should be a global pass at the entire study, with updates, rewrites, rescoping, etc. Our main objectives are:

1. Measurement of SM spin density matrices for the hadronically- and leptonically-decaying W bosons in ttbar semileptonic events.
     a. Measurement of correlations between the two W bosons
     b. Measurement of entanglement between the two W bosons
     c. Measurement of any other Quantum Information quantities that are potentially interesting related to the individual and/or pairs of W bosons
     d. Assessment of what (if any) frame-independent statements we can make about the W bosons.

2. Benchmarking and calibration of EEC methods for hadronically-decaying vector bosons, including their sensitivity to interesting underlying physics, corrections to them from showering, hadronization, MPI, detector effects, ... For things like helicity sensitivity we can benchmark/calibrate against the better-understood leptonic decay. We could also potentially calibrate against the already-studied physics of the parent top quarks. 
     a. One-point energy flow observables
     b. One-point charge flow observables (cf the LEP studies as well)
     c. Two-point energy-energy correlations, including powers $n!=1$
     d. Other observables as interesting/appropriate/etc. 
     e. Explicit comparison w.r.t. more traditional methods such as explicit jet declustering/reclustering, using hadronic angles, soft drop mass, ... 

3. Search for BSM physics
     a. Study the impact of various BSM scenarios on our observables (eg on the spin density matrices, and/or the joint spin density matrix)
     b. Use SMEFT operators to quantify sensitivity
     c. CP even and CP odd pieces of the observables
     d. Other ideas you might suggest
     
4. Any other interesting/related pieces you might suggest

Explicity in-scope for this round:
A. Study use of different frames, observable definitions, etc to enhance sensitivity to WW correlations, BSM physics, etc. 
B. Review of the related literature
C. Reworking, rescoping, and rewriting of the AN document
D. Use of new tools to investigate the impact of various pieces of new physics. (Nick Smith's vibegraph for fast EFT operator evaluation?)
E. Revision of event selection, etc to optimize purity and minimize model-dependence
F. Your suggestions and ideas to improve the study and/or add interesting physics to the objectives above.

Our results should be binned as appropriate in quantities such as
 - The ttbar invariant mass
 - The W boson momentum
 - The W boson rapidity
 - The hadronic t->Wb topology, which breaks down into three groups:
    A. "Resolved" where we have three jets (b, q, q')
    B. "Boosted W" where we have two jets (b, W->qq)
    C. "Boosted top" where we have one jet (t->b(W->qq))

The three differfent topologies will probably have different sensitivities and different experimental considerations in different parts of the phase space. Our conclusions will probably have to be explicitely separated by topology classes.

All of our conclusions about sensitivity, resolution, etc., should include an realistic estimation of the impact of various systematic uncertainties.

We should make sure we are using robust and reliable statistical methods. 