# B. Hadronic polarimetry of W, Z and top

Eleven sources. Conventions are quoted as the sources state them. Numbers are copied, never converted.

## hep-ph_0205023 — QCD-corrected spin analysing power of jets in decays of polarized top quarks (2002)
- relevance: high; read: all (text, Tables 1-2 in src/main.tex)

Brandenburg, Si and Uwer compute the spin analysing power κ of the top-decay products, partons and jets, at order αs. The jets are clustered in the top rest frame with an energy-ordering (E) or Durham (D) algorithm. The spin analysers are the d̄ quark, the b quark, the u quark, the least energetic light jet j and the thrust axis T. The Born inputs are mt = 175 GeV and mb = 5 GeV, with the W width kept. The NLO inputs are αs(mt) = 0.108.

Q1 (observable and power). The least energetic light jet is the practical hadronic analyser. Its Born κj = 0.51021 (Table 1) drops to 0.4736 at NLO with the E-algorithm and 0.4734 with the D-algorithm. The paper motivates it by the probability that this jet holds the d̄ quark.

Q2 (rank-1 access). The sign of the polarisation enters through which top is analysed; the d̄ versus u identification is replaced by energy ordering. Charm tagging is mentioned as a way to identify the down-type quark, but with low efficiency. No charge method is studied.

Q3 (boosted regime). Not answered. The calculation is in the top rest frame.

Q4 (NLO and mass). The corrections range from +1.4% (bare u) to −7.2% (soft jet). The dependence on the jet algorithm is at most 0.7%. The Born results are almost independent of mb, but keeping ΓW moves κu by more than 2%. The authors attribute the large corrections of hadronic analysers to hard gluon emission from the analysing quark.

Q5 (calibration and systematics). Not answered in data terms. The authors say that the dependence on the jet "pre-clustering" should be studied in Monte Carlo.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| range of QCD corrections to κ | +1.4% to −7.2% | not stated | partons and jets, order αs | abstract | "receive QCD corrections in the range +1.4% to −7.2%" |
| κ of least energetic jet, NLO, E-algorithm | 0.4736(7) | MC stat in parentheses | αs(mt)=0.108 | Table 2 | "& $-$ & $0.4736(7)$ &" |
| δQCD of least energetic jet | −7.18 ± 0.13 % (E), −7.21 ± 0.13 % (D) | MC stat | as above | Table 2 | "& $-$ & $-7.18\pm  0.13$ &  $-7.21\pm" |
| κ of d̄ quark, NLO, partons / E-jets / D-jets | 0.9664(7) / 0.9379(8) / 0.9327(8) | MC stat | as above | Table 2 | "& $0.9664(7)$&  $0.9379(8)$ &" |
| κ of b, NLO, partons | −0.3925(6) | MC stat | as above | Table 2 | "& $-0.3925(6)$& $-0.3907(6)$ &" |
| κ of u, NLO, partons | −0.3167(6); δ = +1.39 ± 0.19 % | MC stat | as above | Table 2 | "& $-0.3167(6)$&  $-0.3032(6)$ &" |
| jet-algorithm dependence | at most 0.7% | not stated | E vs D algorithm | Sec. 3 | "We find only a small (at most 0.7%) dependence of the results on the jet algorithm." |
| summary values | κb ≈ −0.39, κj ≈ 0.47 | not stated | NLO | conclusions | "The QCD corrected results are κb ≈ −0.39 and κ j ≈ 0.47." |
| mass and width dependence (Born) | insensitive to mb; ΓW changes κu by >2% | not stated | Born | Sec. 2 | "the results are essentially insensitive to the bottom quark mass, while keeping the W width changes, e.g., κu by more than 2%" |
| origin of large hadronic corrections | hard gluon emission from the analysing quark | — | — | Sec. 3 | "The QCD corrections to the spin analysing power of a given quark are much larger due to hard gluon emission from that quark." |
| charm tagging for down-type identification | efficiency too low | — | — | Sec. 2 | "the efficiency of charm-tagging is quite low" |

## 1401.3021 — Better Hadronic Top Quark Polarimetry (2014)
- relevance: high; read: all (text, Tables I-V in src/thPol.tex)

Tweedie introduces the optimal hadronic polarimeter. It is the average of the two light-quark directions in the top rest frame, each weighted by the probability that the quark is the d-type. The weights depend only on the W-frame decay angle. The paper compares it with the soft jet and the b jet at LO, at NLO and with a parton shower, for three reconstructions. It then applies the analysers to boosted tops from a 2.5 TeV resonance and to stops.

Q1 (observable and power). The optimal hadronic polarimeter has an LO power of 0.64; the power equals the W velocity in the top frame. NLO reduces the power to 0.574 (Durham), 0.594 (anti-Durham R=0.7) and 0.578 (C/A substructure at 1 TeV). It is 25–30% stronger than the soft jet in all simulations. In the boosted resonance study the effective power is 0.565 at particle level and 0.529 at calorimeter level, with a b-tag. The full likelihood ratio gains only a few parts per mil over the optimal direction.

Q2 (rank-1 access). The optimal direction uses only kinematics and needs no quark charge. Charge measurements exist, but the paper judges them weak at separating charge 1/3 from 2/3. Polarisation is measured without top charge because the antitop helicity is reversed. Spin correlations use an azimuthal-sum variable that also needs no charge.

Q3 (boosted regime). The analysers are tested on boosted tops at pT ≈ 1 TeV, using C/A R=1.2 and a modified HEPTopTagger. Losing the b-tag costs much more than detector effects. With 140 pileup interactions the reconstruction efficiency loses 5–10%, and the polarisation sensitivity weakens at the percent level. No measurement is reported.

Q4 (NLO). Radiative corrections reduce the hadronic powers by up to 10%. The parton shower predicts powers 0.01–0.02 higher than fixed-order NLO. Footnote 6 disagrees with hep-ph/0205023 at NLO for the bare u quark and the Durham soft jet.

Q5 (calibration and systematics). The analysers are compared across LO, NLO and shower. No data calibration is given.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| optimal hadronic power, LO | 64% | not stated | top rest frame, partons | abstract | "This paper introduces a simple and truly optimal hadronic spin analyzer, with a power of 64% at leading order." |
| power equals W velocity | βW ≃ 0.64 | — | LO | Sec. II | "This length is just the W ’s velocity, βW ≃ 0.64." |
| optimal hadronic: LO/NLO/shower, Durham; anti-Durham; C/A at 1 TeV | 0.638/0.574/0.583; 0.630/0.594/0.610; 0.617/0.578/0.591 | stat ≤ 0.001 | reco cuts of Sec. III | Table II | "optimal hadronic \ &      0.638      &     0.574     &   0.583   &      0.630     &     0.594     &   0.610   &     0.617      &     0.578     &   0.591 \\" |
| soft jet, same columns | 0.505/0.452/0.464; 0.492/0.465/0.484; 0.489/0.459/0.477 | stat ≤ 0.001 | as above | Table II | "soft-jet           &      0.505      &     0.452     &   0.464   &      0.492     &     0.465     &   0.484   &     0.489      &     0.459     &   0.477 \\" |
| MC statistical error | ≤ 0.001 | — | Table II | Table II caption | "Absolute monte carlo statistical errors on all numbers are 0.001 or smaller." |
| NLO reduction | up to 10% relative | — | all hadronic analysers | Sec. III | "the radiative corrections always reduce the analyzing powers, by as much as 10% relative to their leading-order values" |
| optimal vs soft jet | 25–30% more powerful | — | all simulations and reconstructions | Sec. III | "the optimal polarimeter is 25–30% more powerful than the soft-jet for all simulations and all reconstructions" |
| shower vs NLO | shower higher by 0.01–0.02 | — | — | Sec. III | "the parton shower always predicts slightly higher powers than what is obtained at fixed-order NLO, typically by 0.01–0.02" |
| boosted resonance, optimal hadronic: particle b-tag / binary W / ΣW; calorimeter same | 0.565/0.471/0.489; 0.529/0.400/0.425 | stat ≈ 0.002 | 2.5 TeV resonance, C/A R=1.2 | Table III | "optimal hadronic \ &      0.565       &      0.471     &      0.489      &      0.529      &      0.400     &       0.425     \\" |
| charge measurements | weak at separating 1/3 from 2/3 | — | — | footnote 2 | "Methods for measuring the charge of the progenitor quark do exist, but are not very statistically powerful for separating charge +1/3 from +2/3" |
| full likelihood vs optimal direction | gain of only a few per mil | — | LO | Sec. II | "only a few parts per mil" |

## 2407.07147 — Analytical Insights on Hadronic Top Quark Polarimetry (2024)
- relevance: high; read: all (text, Table I in src/jet-charge.tex)

Dong, Gonçalves, Kong, Larkoski and Navarro study analytically how the optimal hadronic polarimeter of the top improves with jet charge. They model the charge Qκ = Σ z_i^κ Q_i as a Gaussian conditioned on multiplicity. The model assumes isospin symmetry and pions only, with σz²N² = 1/4 or 1 and κ between 0.1 and 0.9.

Q1 (observable and power). The kinematic optimal polarimeter has a power of about 0.640 (0.638 at parton level in another expression). Jet charge applied to the soft or hard jet, and cuts on the W decay angle cW, raise the power. Table I (Ns=3) gives 0.646 without cuts, 0.649 and 0.695 with cW cuts at 50% and 20% efficiency, and 0.666 and 0.683 with soft-jet charge cuts at the same efficiencies (κ = 0.3, σzN = 1). With cuts at efficiency 0.5 (0.2), the cW cut raises the power by 1.4% (8.6%); the soft-jet charge raises it by about 4.0% (6.7%).

Q2 (rank-1 access). Jet charge is the method studied for d/u discrimination. Appendix A proves that adding jet charge cannot reduce the power. Charm tagging is left for future work.

Q3 (boosted regime). Not answered. The study is analytic and in the top rest frame.

Q4 (NLO). Not answered.

Q5 (calibration and systematics). Multiplicities are taken from measurements. No calibration or shower comparison is given.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| power with cW cut | +1.4% (+8.6%) | — | efficiency 0.5 (0.2) | Sec. III | "it is possible to increase the spin analyzing power from 0.64 by 1.4% (8.6%) for 0.5 (0.2) efficiency" |
| power with soft-jet charge cut | about +4.0% (+6.7%) | — | efficiency 0.5 (0.2) | Sec. IV | "approximately 4.0% (6.7%) for 0.5 (0.2) efficiency" |
| power, Ns=3: no cut / cW 50% / cW 20% / soft-jet charge 50% / 20% | 0.646 / 0.649 / 0.695 / 0.666 / 0.683 | — | κ = 0.3, σzN = 1 | Table I | "for different efficiencies and soft jet multiplicities" |
| charged multiplicity input | ⟨Ncharged⟩ = 19.39 | not stated | measured, cited | Sec. IV | "⟨Ncharged ⟩ = 19.39" |

## 2407.01663 — Hadronic Top Quark Polarimetry with ParticleNet (2024)
- relevance: high; read: all (text, Table II in src/draft.tex)

The same authors train a DNN on kinematics and a ParticleNet GNN on subjet constituents, adding charge and particle-identification inputs, to tell the d-type subjet from the u-type subjet in hadronic tops. The samples are MG5 semileptonic tt̄ at 14 TeV with pTt > 200 GeV, showered with Pythia8 and without detector simulation. The tops are C/A R=1.5 jets with pTJ > 250 GeV, declustered into subjets in the HEPTopTagger manner.

Q1 (observable and power). The polarimeter is the optimal direction with the network's d-subjet probability as weight. The analytic kinematic baseline is ⟨|q_opt|²⟩ ≈ 0.643 + 0.163σ². The AUCs for the d/u separation are 0.59 (DNN on kinematics), 0.64 (GNN on kinematics), 0.66 (with charge) and 0.73 (with PID). The power βopt (tL/tR) is 0.622/0.625 for the DNN and 0.678/0.685 for the GNN at full efficiency, and 0.751/0.758 (0.863/0.869) at 50% (20%) efficiency.

Q2 (rank-1 access). d/u discrimination comes from substructure kinematics, charge and PID; the authors name kinematics and PID as the main sources. Charm tagging is left for future work.

Q3 (boosted regime). The study is at moderate boost (pT > 250 GeV, R=1.5) at particle level. No detector or pileup limits are given.

Q4 (NLO). Not answered. The jet flavour comes from LO matching to the parton shower.

Q5 (calibration and systematics). Not studied. No shower or hadronisation variation is shown.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| βopt, GNN, Eff=100% (tL, tR) | 0.678, 0.685 | not stated | particle level | Table II | "GNN$_\text{Eff=100\%}$  & 0.678  & 0.685 \\" |
| βopt, GNN, Eff=50% | 0.751, 0.758 | not stated | as above | Table II | "GNN$_\text{Eff=50\%}$   & 0.751  & 0.758 \\" |
| βopt, GNN, Eff=20% | 0.863, 0.869 | not stated | as above | Table II | "GNN$_\text{Eff=20\%}$   & 0.863  & 0.869 \\" |
| βopt, DNN on kinematics | 0.622, 0.625 | not stated | as above | Table II | "DNN$_\text{Eff=100\%}$  & ~~0.622~~ & ~~0.625~~ \\" |
| gain over kinematic approach | ≈20% (40%) | — | efficiency 0.5 (0.2) | abstract | "improve by approximately 20% (40%) compared to the kinematic approach, assuming an efficiency of 0.5 (0.2)" |
| source of the gain | substructure kinematics and PID | — | — | Sec. IV | "the major sources of improvement stem from jet substructure kinematics and PID information" |

## 2008.04318 — Measuring the polarization of boosted, hadronic W bosons with jet substructure observables (2020, v3 2025)
- relevance: high; read: all (text, src/wpol_JHEP_revised.tex)

De, Rentala and Shepherd define the energy-sharing proxy pθ = |ΔE|/p_W from two N-subjettiness subjets as an estimate of |cos θ*|. They build templates for longitudinal and transverse W bosons and fit the polarisation fractions. The benchmarks are scalar (L) and pseudoscalar (T) resonances decaying to WW. The jets are C/A R=1.0, groomed by soft drop (zcut=0.1, β=0), with 70–115 GeV mass and τ21 < 0.45 cuts, at pT 800–1000 GeV. There is no pileup and no detector simulation.

Q1 (observable and power). The observable is pθ, quoted in place of an analysing power. The paper prefers it to the opening-angle proxy qθ because pθ is a ratio, so the jet energy scale cancels. The tagging efficiencies are 75.2% (L) and 56.8% (T).

Q2 (rank-1 access). Without jet charge, only W⁺ and W⁻ combined, and fL versus fT, are measured. The paper says that jet charge measurements indicate some potential for identifying the charge of hadronic W bosons, albeit with large errors, and leaves this to future work.

Q3 (boosted regime). Soft drop removes the second prong for |cos θ*| > 0.8. R=1.0 loses prongs only above about 0.96 at 800 GeV, and R=0.4 above 0.87. pθ tracks |cos θ*| between 0 and 0.9. The templates hardly change over pT 200–1200 GeV. The HL-LHC VBS projection gives fL = 0.0079 ± 0.0082 and fT = 0.030 ± 0.010 at 3 ab⁻¹. No measured result is reported.

Q4 (NLO). Not answered.

Q5 (calibration and systematics). There is no detector simulation or pileup, and no data calibration. The authors warn that ML methods pick up shower and detector biases more easily than pθ. Trimming with D2 in Appendix C changes the transverse efficiency to 53.6%.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| tagging efficiencies | ϵL = 75.2%, ϵT = 56.8% | — | soft drop, mass and τ21 cuts | Sec. 4 | "$\epsilon_L = 75.2\%$ and that of transverse $W$ bosons in $\mathcal{S}_T^{\prime\prime}$ is  $\epsilon_T = 56.8\%$" |
| grooming limit | second prong removed above cos θ* magnitude 0.8 | — | soft drop zcut=0.1, β=0 | Sec. 4 | "would be removed by the grooming algorithm and thus the candidate fat-jet is expected" |
| clustering-radius limit | R=1.0 above ≈0.96; R=0.4 above ≈0.87 | — | pW = 800 GeV | Sec. 4 | "Even if we had used a more standard clustering radius R = 0.4, the clustering algorithm would have captured both prongs" |
| validity range of pθ | cos θ* magnitude from 0.0 to 0.9 | — | — | Sec. 5 | "lies in the range 0.0 to 0.9, however, there is some spill over" |
| HL-LHC fit, 3 ab⁻¹ | fL = 0.0079 ± 0.0082, fT = 0.030 ± 0.010, r = −0.94 | stat of pseudo-experiments | VBS, 2D template pθ–τ21 | Sec. 6 | "$\overline{f^{\textrm{fit}}_L}= 0.0079\pm 0.0082$, and $\overline{f^{\textrm{fit}}_T }= 0.030\pm 0.010$" |
| HL-LHC fit, 10 ab⁻¹ | fL = 0.0075 ± 0.0045, fT = 0.030 ± 0.006 | as above | as above | Sec. 6 | "$\overline{f^{\textrm{fit}}_L}= 0.0075\pm 0.0045$, and $\overline{f^{\textrm{fit}}_T }= 0.030 \pm 0.006$" |
| projected precision | fT within ±30% at 3 ab⁻¹ | — | SM rates | conclusions | "reconstruct the transverse polarization fraction to within a $\pm 30\%$ uncertainty" |
| no charge identification | W⁺ and W⁻ combined | — | — | Sec. 2 | "we would be measuring polarization fractions for a combined sample of W + and W −" |
| trimming + D2 | ϵT = 53.6% at ϵL = 75.2% | — | Rsub=0.2, fcut=0.05, D2<1.6 | App. C | "$\epsilon_T = 53.6\%$" |

## 2610.27346 — Pretraining on boosted boson decays for polarization tagging of hadronic W bosons (2026)
- relevance: high; read: all (text, Tables 2-5, appendices in src/polfm_paper.tex)

Bhattacharya trains polarisation taggers for boosted hadronic W bosons by pretraining on boson decays and then fine-tuning on helicity labels. The paper also derives the information limits. The samples are LO MG5 W+jet, showered with Pythia (Monash) and passed through the Delphes CMS card without pileup. The jets are R=0.8 and R=1.5.

Q1 (observable and power). The polarimeter is |cos θ*|, estimated by networks, a BDT on 21 observables, or the pθ proxy. An ideal tagger of the true decay angle reaches an AUC of 11/16 = 0.6875. Containment lowers it to 0.660 (R=0.8) and 0.677 (R=1.5) for the selected jets. With 5×10⁴ labels the best networks come within 0.003 of that. pθ reaches 0.625 (R=0.8) and 0.623 (R=1.5), 0.035 and 0.054 below the true angle.

Q2 (rank-1 access). Only |cos θ*| is accessible because the quark and antiquark are not separated jet by jet. Identifying the quark prong would raise the limit to 0.700/0.673/0.690 (Table 4); the networks gain at most 0.014 from prong identity. The decay azimuth carries nothing.

Q3 (boosted regime). The containment edge c_max sets a ceiling (Table 2); for a W at 500 GeV with R=0.8 it is 0.92. Grooming removes the softer prong for |cos θ*| > 0.8, so R=1.5 jets are not groomed. The paper reports no boosted measurement. The ATLAS Open Data test uses reconstructed objects only and reaches an AUC of 0.605 with D2, mass and pT.

Q4 (NLO). Not answered. LO W+jet is used, and the generator bias in fL is noted.

Q5 (calibration and systematics). The paper proposes constraining the jet mass scale and resolution in a top control region. It has no generator variation; full simulation, pileup and higher-order generators are left as future checks.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| containment edge c_max, W, R=0.8 | 0.88, 0.92, 0.97, 0.98 | — | pT 400, 500, 800, 1000 GeV | Table 2 | "0.8 & $W$ ($m=80.4\GeV$) & 0.88 & 0.92 & 0.97 & 0.98 \\" |
| ideal-tagger AUC | 0.6875; 0.660 (R=0.8), 0.677 (R=1.5) | — | without / with containment of selected jets | Sec. 3 | "A perfect measurement of $\acth$ yields an AUC of $11/16=0.6875$. This drops to 0.660 and 0.677 with the containment edges found for the selected jets with $R=0.8$ and $R=1.5$, respectively" |
| maximal L enrichment | factor 2 | — | any cut on the decay angle | conclusions | "no selection can more than double the longitudinal fraction of a sample" |
| limit with the production angle | AUC 0.722 (0.700 and 0.715 with the R=0.8 and R=1.5 edges, Table 4) | ≈0.001 | matrix element, W+jet | Sec. 2 | "the two angles achieve an AUC of 0.722, which is 0.034" |
| limit with quark identified, one helicity | 0.800, 0.781, 0.793 | — | as above | Table 4 | "$\cth$, quark identified, one transverse helicity & 0.800 & 0.781 & 0.793 \\" |
| pθ proxy vs true angle | 0.035 (R=0.8), 0.054 (R=1.5) below | — | 5×10⁴ labels per class | conclusions | "The proxy pθ , which requires no training, stays 0.035 (R = 0.8) and 0.054 (R = 1.5) below the true decay angle" |
| pθ AUC | 0.625 | — | R=0.8 | Table 6 | "$p_\theta$ proxy & \multicolumn{6}{c}{0.625} \\" |
| best networks | within 0.003 of ideal | — | 5×10⁴ labels per class | conclusions | "the best networks come within 0.003 of the ideal decay-angle tagger" |
| quark/antiquark not separated | only the magnitude of cos θ* accessible | — | — | Sec. 2 | "the quark and the antiquark are not distinguished jet by jet (jet charge and flavor tagging separate them only statistically)" |
| truncation of ⟨cos²θ*⟩ | L 0.194; T 0.40 → 0.348 | stat < 0.001 | R=0.8, after Delphes | Sec. 4 | "The longitudinal jets keep $\langle\cos^2\theta^*\rangle=0.194$, while the transverse ones fall from 0.40 to 0.348" |
| ATLAS Open Data BDT | AUC 0.605 (D2 alone 0.596) | — | reconstructed objects, no constituents | App. D | "a gradient-boosted classifier on $D_2$, the jet mass and the jet $\pT$ reaches an AUC of 0.605 ($D_2$ alone 0.596)" |

## 2612.04515 — Machine learning for polarisation tagging of hadronic boosted bosons: a community roadmap (2026)
- relevance: high; read: all (text, src/sections)

A COMETA community roadmap. It reviews substructure and ML polarisation taggers for hadronic W/Z, their decorrelation, their modelling uncertainties, and recommendations for validation.

Q1 (observable and power). It surveys the taggers: D2, which is almost insensitive to polarisation; BDTs, which leave about 33% contamination at 50% efficiency; deep learning on energy correlators, a marginal improvement; the quantum Lund plane QTTN, AUC 0.64 ± 0.003; and an ATLAS ParT tagger that regresses cos θ* with a resolution of 0.10–0.15 and performs close to the truth-parton upper bound.

Q2 (rank-1 access). It names c-tagging in W → cs̄ as the route to separating up-type from down-type quarks, as in an H→WW* study. Otherwise only fL is targeted.

Q3 (boosted regime). It states that all LHC polarisation results use fully leptonic decays, so no boosted hadronic measurement exists. It mentions 3D DDT decorrelation against mSD, pT and |cos θ*|. ATLAS shows data-simulation agreement of the tagger in 2023 data (28 fb⁻¹), but no polarisation measurement.

Q4 (NLO). Hadronic decays are limited to LO accuracy in all generators. For polarised templates in general (not specifically hadronic), LO MadGraph templates can bias fractions by 10–50%; NLO-accurate templates come from reweighting.

Q5 (calibration and systematics). Constituent-based approaches carry PS and hadronisation uncertainties of up to about 40%. The roadmap recommends training on Pythia and testing on Herwig, and comparing taggers by σ(fL).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| status of LHC measurements | all fully leptonic | — | — | Sec. 1 | "All LHC results to date use fully leptonic decays" |
| LO template bias | 10–50% | — | polarised templates for diboson fits in general, not hadronic-specific | Sec. 2 | "MadGraph_aMC@NLO templates can bias fractions by 10–50%, so NLO-accurate templates are obtained by DNN-based multi-dimensional reweighting" |
| BDT contamination | ≈33% at 50% efficiency | — | refs [64], [65] | Sec. 3 | "jet-substructure BDTs leave approximately 33% contamination at 50% efficiency [64], and deep learning on energy correlators improves on this only marginally [65]" |
| ATLAS ParT tagger | close to truth-parton upper bound | — | ATLAS simulation | Sec. 3 | "performs close to the upper bound obtained from the truth-parton-level cos θ∗" |
| regressed cos θ* resolution | 0.10–0.15 | — | ATLAS ParT | Sec. 3 | "(regressed minus target), is 0.10–0.15. This is significantly better than reclustered subjets" |
| shower/hadronisation uncertainty | up to ∼40% | — | constituent-based approaches | Sec. 4 | "QCD-modeling (PS, hadronisation) uncertainties of up to ∼40%" |
| generator accuracy of hadronic decays | LO | — | all tools | Sec. 2 | "in the modeling of hadronic decays, such tools are limited to LO accuracy." |

## 2305.07075 — When the Machine Chimes the Bell: Entanglement and Bell Inequalities with Boosted tt̄ (2023)
- relevance: medium; read: all (text, Table II in src/v2.tex)

Dong, Gonçalves, Kong and Navarro project entanglement and Bell tests in boosted semileptonic tt̄ at 14 TeV. The hadronic top uses the optimal polarimeter (βopt ≈ 0.64) inside a HEPTopTagger with C/A R=1.5. A Lorentz Boost Network picks the b subjet and reconstructs the neutrino. The results are unfolded with TSVD.

Q1 (observable and power). The optimal hadronic polarimeter, with βopt ≈ 0.64. The LBN raises the b-subjet efficiency and purity to 75% and 96%.

Q2 (rank-1 access). Not addressed. Bi = B̄i = 0 is assumed for QCD tt̄, and only correlations are fitted.

Q3 (boosted regime). mtt > 800 GeV and |cos θCM| < 0.6. The Bell variables B1 and B2 are unfolded to 0.274 ± 0.057 and 0.272 ± 0.058 at 3 ab⁻¹, with parton-level values 0.267 ± 0.023 and 0.204 ± 0.023. This is a projection.

Q4 (NLO). Not answered.

Q5 (calibration and systematics). Validated by unfolding closure against parton level. No shower variation.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| B1: parton / unfolded / significance | 0.267 ± 0.023 / 0.274 ± 0.057 / 4.8 | as stated | 3 ab⁻¹, boosted | Table II | "$\mathcal{B}_{1}$ & $0.267\pm 0.023$ & $0.274\pm 0.057$  & $4.8$ \\" |
| B2: parton / unfolded / significance | 0.204 ± 0.023 / 0.272 ± 0.058 / 4.7 | as stated | as above | Table II | "$\mathcal{B}_{2}$ & $0.204\pm 0.023$ & $0.272\pm 0.058$ & $4.7$ \\" |
| closure | parton profiles retained | — | — | Sec. IV | "the profiles of parton-level distributions are very well retained at each stage of the analysis" |

## 2310.17696 — Quantum Entanglement and Bell Inequality Violation in Semi-Leptonic Top Decays (2023)
- relevance: medium; read: all (text, Table 10 and App. E in src/main.tex)

Han, Low and Wu project entanglement and Bell tests in semileptonic tt̄. The hadronic top uses the optimal polarimeter. They unfold the κopt distribution and compare charm tagging with the kinematic method. The boosted selection uses anti-kT R=0.2 subjets in an R=1.5 fat jet with pT > 300 GeV and mtt > 800 GeV.

Q1 (observable and power). κopt = 0.638 in theory, 0.640 ± 0.004 at parton level, 0.654 ± 0.037 unfolded and 0.642 ± 0.030 from a parametric fit. The semileptonic channel is 60% more sensitive to entanglement than the dileptonic one.

Q2 (rank-1 access). Charm tagging would need ϵc > 0.95 to beat the optimal method; the operating points are 30–40%. Jet charge is called challenging.

Q3 (boosted regime). The boosted fat-jet selection above is used in a projection only.

Q4 (NLO). Not answered.

Q5 (calibration and systematics). κopt is validated by unfolding against parton level. No shower variation.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| κopt: theory / parton / unfolded / fit | 0.638 / 0.640 ± 0.004 / 0.654 ± 0.037 / 0.642 ± 0.030 | as stated | polarized MG5 tops | Table 10 | "$\kappa_{\rm opt}$ &  $0.638$ & $0.640\pm 0.004$ & $0.654 \pm 0.037$ & $0.642 \pm 0.030$ \\" |
| charm tagging vs optimal | charm rate not high enough | — | App. E | App. E | "It turns out that the charm tagging rate is not high enough for this to be better than the optimal hadronic method that we use." |
| sensitivity vs dileptonic | 60% more for entanglement, factor 3 for Bell | — | — | abstract | "semi-leptonic channel is 60% more sensitive to quantum entanglement and a factor of 3 more sensitive to Bell inequality violation" |

## 2608.21982 — Down-Type Jet Identification in Fully Hadronic tt̄ Events (2026)
- relevance: medium; read: all (text; tables from text)

Guo and Peng build a two-stage network for fully hadronic tt̄. The first stage assigns jets to the two tops; the second chooses among the four down/up hypotheses, with an auxiliary diffusion branch. The samples are Delphes CMS at 13 TeV with R=0.3 resolved jets and an ATLAS-like baseline.

Q1 (observable and power). The polarimeter is the predicted down-jet direction. Its quality is ηκ, an effective spin-analysis factor that combines direction matching and background. At a representative working point the network raises ηκ from 0.152 (random down/up labels) to 0.255, and the purity-weighted six-parton fraction from 0.139 to 0.218.

Q2 (rank-1 access). Down/up identification is learned from jet features. The spin correlation D is reconstructed as −0.439 ± 0.143 against a truth value of −0.233 ± 0.055 (calibrated weights). The soft-jet reference gives 0.157 ± 0.052.

Q3 (boosted regime). Not answered. The analysis is resolved.

Q4 (NLO). Not answered.

Q5 (calibration and systematics). Not studied beyond the truth comparison.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| ηκ and purity-weighted fraction | 0.152 → 0.255; 0.139 → 0.218 | — | Q_ST1^avg ≥ −0.0889, Nbkg/Nsig = 0.631 | conclusions | "increases ηκ from 0.152 to 0.255, a factor of 1.68, and the purity-weighted six-parton exact fraction" |
| D truth vs ML (calibrated weights) | Dtrue = −0.233 ± 0.055, DML = −0.439 ± 0.143 | std of 4000 samples | BATL + Vspin | conclusions | "the calibrated component weights give Dtrue = −0.233 ± 0.055" |
| soft-jet D | 0.157 ± 0.052 | as above | signal + unmatched | Table V | "−0.233 ± 0.055 −0.378 ± 0.052 0.157 ± 0.052 −0.439 ± 0.143" |
| closeness to truth | ML 0.145, soft jet 0.390 absolute difference | — | signal + unmatched | Sec. IV C | "the absolute differences are 0.145 and 0.390, respectively" |

## 2604.16218 — Quantum Tomography and Entanglement in Semi-Leptonic h → VV* Decays at Higher Orders (2026)
- relevance: medium; read: Secs. 1-2, 4.1, 4.2, 5, App. A-B (text, Table V in src/main.tex)

Gonçalves, Kaladharan and Navarro compute the angular coefficients of semileptonic h → VV* at LO, with quark masses, at NLO QCD and at NLO EW, using MG5_aMC at fixed order. The hadronic analyser is the down-type quark (s) for W and the b or c quark for Z. Ideal knowledge of the final-state momenta and charges is assumed.

Q1 (observable and power). The hadronic analyser is the quark direction, with ηd = +1 for W⁻. Z analysing powers follow from the chiral couplings (Table VIII).

Q2 (rank-1 access). For W, charm tagging identifies the analyser. For Z → bb̄/cc̄, charge tagging is needed. Without charge identification all L=1 coefficients vanish, and the density matrix is no longer well defined (App. B).

Q3 (boosted regime). Not answered. The study is a decay at rest with anti-kT R=0.4 and R=1 jets.

Q4 (NLO and mass). A charm mass of 1.3 GeV changes the W-channel moments by O(2%) inclusively, and by less than a percent with |m_cs − mW| < 10 GeV. NLO QCD shifts the W-channel coefficients by less than O(4%) with R=0.4 and O(2%) with R=1, and the Z channel by up to O(10%) and O(5%). For example, A¹₂,₀ goes from −0.564(1) to −0.5433(8) (R=0.4).

Q5 (calibration and systematics). Not answered. The results are a theoretical benchmark.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| charm-mass effect, W channel | O(2%) inclusive, sub-percent on-shell | — | mc = 1.3 GeV | Sec. 4.1.1 | "charm quark mass, mc = 1.3 GeV, modifies the angular moments at the O(2%) level or below in the inclusive setup" |
| NLO QCD, W channel | below O(4%) for R=0.4 | — | hadronic mass within 10 GeV of mW | Sec. 4.2 | "the QCD corrections to the nonzero LO coefficients remain below O(4%) for R = 0.4" |
| A¹₂,₀: LO / NLO R=0.4 / ratio / NLO R=1 / ratio | −0.564(1) / −0.5433(8) / 0.963(2) / −0.556(4) / 0.986(7) | stat + scale | W channel | Table V | "$A^{1}_{2,0}$ & $-0.564(1)$ & $-0.5433(8)$ & $0.963(2)$ & $-0.556(4)$ & $0.986(7)$ \\" |
| NLO QCD, Z channel | up to O(10%) (R=0.4), O(5%) (R=1) | — | hadronic mass within 10 GeV of mZ, mℓℓ > 20 GeV | Sec. 4.2 | "corrections reach up to O(10%) for R = 0.4 and are suppressed to O(5%) for R = 1" |
| charge tagging for W | charm tagging suffices | — | W → cs̄ | App. B | "charm tagging efficiently distinguishes the charm quark from the strange quark" |
| no charge identification | L=1 coefficients vanish | — | random analyser | App. B | "all contributions that are odd in cos θ vanish, and the angular coefficients with L = 1 in Eq. (2.9) and Eq. (2.10) are zero" |

## Cross-source observations

- The kinematic optimal hadronic top polarimeter has a power of about 0.64 at LO in every source that computes it: 1401.3021 (0.638), 2407.07147 (≈0.640), 2407.01663 (0.643 in its analytic form), 2310.17696 (0.638 theory, 0.640 ± 0.004 parton level) and 2305.07075. At NLO it falls to 0.574–0.594 (1401.3021).
- 1401.3021 footnote 6 disagrees with hep-ph/0205023 at NLO: −0.2927 ± 0.0007 against −0.3167(6) for the bare u quark, and 0.4592 ± 0.0007 against 0.4734(7) for the Durham soft jet. Neither source resolves the difference.
- For hadronic W or Z without quark identification, only |cos θ*| is measurable, so only fL versus fT is accessed (2008.04318, 2610.27346, 2604.16218 App. B). The tt̄ studies reach the rank-1 terms through d-type weighting: kinematics in 1401.3021, jet charge in 2407.07147, GNN with PID in 2407.01663 and 2608.21982, and charm tagging (2310.17696 says it needs ϵc > 0.95 to win; 2604.16218 assumes it works for W → cs̄).
- On the pθ proxy, 2008.04318 calls it a good proxy for |cos θ*| up to 0.9. 2610.27346 finds it 0.035–0.054 AUC below the true angle.
- Grooming removes |cos θ*| > 0.8 (2008.04318, and 2610.27346 for the soft-drop mass). Containment truncates at c_max (0.88–0.98 for R=0.8 between 400 and 1000 GeV, 2610.27346).
- No measured boosted hadronic W/Z polarisation exists (2612.04515). The ATLAS ParT tagger is shown only as data-simulation agreement.
- The size of the modelling uncertainty differs between sources: up to ∼40% shower/hadronisation uncertainty for constituent methods and 10–50% LO template bias (2612.04515); 0.01–0.02 shower-NLO difference in power (1401.3021); no generator variation in 2610.27346, 2008.04318, 2407.01663, 2305.07075 and 2310.17696.

## Gaps

- No source measures a hadronic W/Z polarisation, or a hadronic top analysing power, in data. No calibration of a hadronic polarimeter against leptonic decays exists in these sources.
- The NLO QCD correction to the power of a boosted hadronic W polarimeter (pθ, subjet angles) is not computed. hep-ph/0205023 and 1401.3021 cover the top rest frame, and 2604.16218 covers h → VV* at rest.
- No source gives a measured analysing power for W jet charge or charm tagging in the boosted regime.
- The impact of energy-correlator observables on hadronic polarimetry is mentioned only as a marginal gain (2612.04515, citing [65]).
- Candidates found through the reference list of 2612.04515 (not read): Dey and Samui, arXiv:2110.02773 (BDT on substructure); Ricci and Riembau, arXiv:2207.03511 (deep learning on energy correlators); Fabbri, Howarth and Maurin, arXiv:2307.13783 (c-tagging in H → WW*).
