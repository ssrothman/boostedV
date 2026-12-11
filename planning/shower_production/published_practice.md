# Shower, hadronisation, UE and ME variations in published LHC practice (radiation inside top and W jets)

Survey for the generator-level shower production of the W spin-density-matrix study (2026-12-11, agent
shower-syst-survey). Question: which parton-shower (PS), hadronisation, underlying-event (UE), colour-reconnection
(CR) and matrix-element (ME) variations do LHC measurements use when the observable resolves the radiation and
particle content inside jets from top or W decays; how are they implemented; which dominated.

Evidence rules: every statement about a source names its location and carries a verbatim quote in double quotes,
checked with `quotecheck.py` against the cached text (`literature/.cache/<id>/text.txt`) or, for table rows and
prose with macros, the LaTeX source (`literature/.cache/<id>/src/*.tex`); the Pythia 8.317 documentation is quoted
from `/cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/share/Pythia8/xmldoc/` (the version of our
nominal). Text in square brackets or outside quotes is mine; an inference is marked as one.

## Contents
1. Verdict
2. Union list of variations (ranked)
3. Variations published practice has and we have not run
4. Matrix-element-level variations
5. Per-source summaries
6. Gaps, sources left out
7. Quote check

## 1. Verdict

- **FSR is the one variation every source uses, and in top/W jets it is usually the largest PS term.** Data
  prefer more FSR than the CMS CP5 and ATLAS A14 nominals: the CMS boosted-top fit finds f_FSR = 0.33 ± 0.02 for
  CP5 (αs^FSR(mZ) ≈ 0.142), ATLAS boosted-top substructure favours the 0.142 (FSR Down, i.e. more radiation)
  sample. The standard ×2/×½ variation of CP5 (0.115–0.122 in αs^FSR) is therefore centred on a value the data
  disfavour. CMS splits FSR by branching type (q→qg, g→gg, g→qq̄, X→Xg) plus non-singular terms, 32 weights in all;
  for the top mass, the q→qg term alone dominated.
- **The second large term is the alternative PS+hadronisation generator (Herwig 7, sometimes Sherpa).** It
  dominates the ATLAS jet-pull and tagger measurements and the CMS tagger scale factors (10–30%). It is also the
  term the experiments most often call double counting: CMS dropped it in the boosted jet mass, and ATLAS is
  working on removing the overlap.
- **Colour reconnection** (CR1 QCD-inspired, CR2 gluon-move, CR0/retuned MPI-based, and *early resonance decays*,
  ERD) is the third standard block. In top-mass measurements it costs 0.15–0.17 GeV. ERD is the switch that lets
  the W decay products reconnect: it moves the hadronic W mass by +0.40 GeV in CP5 and changes the W-daughter
  pull angle.
- **The recoil in t → bWg** (Pythia `recoilStrategyRF`, `weightRF`) came out of the ATLAS work as a leading
  uncertainty where B-hadron or b-jet kinematics enter: 1.07 GeV in the J/ψ top mass, 0.39 GeV in the dileptonic
  template, 0.07 GeV in the boosted top mass after an in-situ constraint. According to ATLAS, the Pythia authors now
  advise RTT vs RTW as the variation rather than RTB.
- **Smaller terms.** The UE eigentunes, hdamp, ISR, μR/μF, PDF and the ME/PS matching (pThard) are each below about
  0.1 GeV in the top-mass tables and secondary in the substructure measurements. Turning off ME corrections in top
  decay is a model test that the data reject (ATLAS Lund plane), not an uncertainty.
- **Hadronisation-parameter variations** inside Pythia (aLund, bLund, σpT, flavour) appear in published practice
  only as b-fragmentation (r_b, Peterson). Pythia 8.317 can now produce them as weights (labelled experimental).
  For a charge-flow observable this is the main hole in published practice, and in our list.

## 2. Union list of variations (ranked by how often used, then by size; sources by id, see Sec. 5)

| # | Variation | Implementation and values in the sources | Used by | Largest effect seen |
|---|---|---|---|---|
| 1 | FSR scale | Pythia weights μR^FSR ×2, ×½ (CMS, ATLAS LJP), or samples αs^FSR 0.115/0.142 (ATLAS boosted mt), μR ×√2 explicit (ATLAS J/ψ); CMS splits by branching type + cNS | 2302.01967, 2211.01456, 2502.18216, 2511.23091, 1808.07340, 2407.10879, 2312.03797, ins1868060; as 'radiation' with ME scales: 2005.03799, 2209.14903, 1808.07858 | mt(l+jets) 0.37 GeV (2D); dominant ttbar term in substructure, LJP |
| 2 | Alternative PS+hadronisation generator | Powheg+Herwig 7.0–7.2 (H7-UE, default tune; CMS CH3), Sherpa 2.2, Dire, Vincia | 2502.18216, 2511.23091, 1808.07340, 2402.13864, 2407.10879, 2312.03797, 1805.02935, 2004.08262, 1808.07858, 2005.03799, 2209.14903, ins3213966; rejected in 2211.01456 | taggers 10–30% (CMS), pull angle hadronisation largest (ATLAS), J/ψ mt 0.40 GeV |
| 3 | CR model | CR1 (QCD-inspired), CR2 (gluon move) tuned to UE (CMS CP5-CR1/CR2, ATLAS CR0/1/2); largest shift or each as nuisance | 2302.01967, 2211.01456, 2502.18216, 2511.23091, 1808.07340, ins1868060, 2205.02905; A14 Var1 in 1805.02935 | mt 0.15–0.17 GeV |
| 4 | Early resonance decays (CR including t/W decay products) | `PartonLevel:earlyResDec` on vs off, with CP5, CR1, CR2 | 2302.01967, 2205.02905, 1808.07340 (its CR term), 2502.18216 (robustness test) | mW(had) +0.40 GeV, mt 0.25–0.39 GeV (CMS GEN-17-002); mt 0.13 GeV (CMS TOP-20-008) |
| 5 | ISR | μR^ISR ×2 weights (CMS), A14 Var3c weights (ATLAS) | 2302.01967, 2211.01456, 2502.18216, 2511.23091, 1808.07340, 2407.10879, 2312.03797, 1805.02935, ins1868060 | small inside jets (mt ≤ 0.10 GeV) |
| 6 | hdamp | CMS 1.58 (+0.66, −0.59) mt; ATLAS 1.5 mt → 3 mt | 2302.01967, 2211.01456, 2502.18216, 2511.23091, 1808.07340, 2407.10879, 2312.03797, 1808.07858, 1805.02935, ins1868060 | 0.07–0.09 GeV in mt |
| 7 | UE tune eigentunes | CP5 up/down (MPI + CR range), A14 Var1 (MPI αs + reconnectRange), CH3 up/down | 2302.01967, 2211.01456, 2502.18216, 2511.23091, 1808.07340 (MPI tune), 1805.02935 | J/ψ mt 0.20 GeV, else ≤ 0.09 GeV |
| 8 | Recoil in t → bWg | RTB (`recoilStrategyRF=1`) vs RTT (`=0`, `weightRF=1`); RTW (`=0`, `weightRF=0`) | 2502.18216, 2511.23091, 2407.10879, ins3211267, ins3213966; theory 1907.08980 | J/ψ mt 1.07 GeV, dilepton 0.39, SMT 0.25, boosted 0.07 |
| 9 | b-fragmentation | Bowler–Lund r_b ± (ATLAS ±0.02 around 1.05; CMS from LEP/SLD), Peterson, semileptonic BR | 2302.01967, 2211.01456, 2511.23091, 1808.07340, ins3211267 | mt 0.11–0.15 GeV; ΔRg of b jets |
| 10 | ME/PS matching (POWHEG–Pythia) | pThard 0 → 1 (ATLAS); pTdef 1 vs 2 (ATLAS MiNNLOps) | 2502.18216, 2511.23091, 2407.10879, ins2705074, ins3213966 | ≤ 0.14 GeV |
| 11 | Hard-scattering generator | aMC@NLO vs Powheg (with MEC off for consistency) | 2312.03797, 1808.07858, 1805.02935, 2005.03799, 2209.14903 | dominant in ATLAS dilepton W helicity (0.009 on f0) |
| 12 | Top mass, top pT | ±1 GeV samples; NNLO reweighting | most | jet mass 0.41 GeV (choice of mt) |
| 13 | ME corrections off | `TimeShower:MEcorrections=off` (comparison only) | ATLAS LJP, theory | worst χ² for W jets; ~1 GeV peak shift (theory) |
| 14 | Hadronisation alternatives inside Pythia | rope hadronisation (CMS TOP-17-013); exotic colour-flipped W (ATLAS pull) | 1808.07340, 1805.02935 | αs^FSR +0.002; flipped ≈ dominant modelling term |
| 15 | Shower internals as tune parameters | `TimeShower:pTmin`, ISR `pT0Ref`, `pTdampFudge` (ATLAS recoil tunes) | ins3211267 | n/a (tuning) |
| 16 | Top decay lineshape / off-shell | Powheg built-in decay vs MadSpin; bb4l recommended for off-shell | 2511.23091, ins2705074, ins3213966 | 0.07 GeV (J/ψ) |

## 3. Variations published practice has and we have not run

Ours so far: CP5 up/down, CR1, CR2, CR off, MPI off, FSR/ISR scale weights, Pythia recoil options 0 and 1, global
recoil, no ME corrections, Vincia, Herwig 7.3 angular-ordered and dipole showers with two kinematics options
(our `variations/` files: `herwigGeneral.in` = kinematics reconstruction General, `herwigMaximum.in` = partner
method Maximum, `herwigDipole.in`). Ordered by expected relevance to energy and charge flow inside a W jet
(the ordering is my judgement, from the sizes above and the physics of each switch):

1. **Early resonance decays on** (`PartonLevel:earlyResDec = on`), with CP5 and with CR1 and CR2. This is the only
   standard switch that lets the W daughters' strings reconnect with the rest of the event. In CMS GEN-17-002 it
   moves the W mass by +0.40 GeV in CP5 and is the variation the pull-angle data are most sensitive to. Our CR
   variations run with ERD off: `PartonLevel:earlyResDec` defaults to off in Pythia 8.317 (`MasterSwitches.xml`),
   and neither `vpolgen.cc` nor `variations/*.cmnd` sets it. For the W jet they therefore probably test
   reconnection only outside the W system. That is an inference, settled by comparing the W-jet observables of CP5
   with ERD on and off.
2. **A data-calibrated FSR point.** CMS finds that CP5 needs αs^FSR(mZ) = 0.1416 (+0.0019, −0.0018) for boosted
   top jets, and ATLAS LJP and boosted substructure point the same way. That calls for at least one sample, or
   weight, at αs^FSR ≈ 0.14 (μR^FSR ≈ ⅓ in CP5): as a variation, or as a check of whether the nominal's spread
   covers the data-preferred FSR.
3. **Decorrelated FSR weights by branching type**, plus the non-singular (cNS) weights. W jets are q→qg dominated,
   while the b in top jets is X→Xg. CMS found the per-branching terms pull apart and partly cancel in the
   correlated variation. Our weights are global only: `vpolgen.cc` sets `fsr:muRfac` and `isr:muRfac` at 0.5,
   0.707, 1.414 and 2, with no per-branching (`fsr:G2GG:muRfac`, `fsr:Q2QG:muRfac`, `fsr:G2QQ:muRfac`,
   `fsr:X2XG:muRfac`) or `fsr:cNS` entries. These are extra entries in the same `UncertaintyBands:List`, at no
   extra shower cost.
4. **RTW, and the pair RTT vs RTW.** Our option 0 runs with the default `weightRF = 1`, which is ATLAS's RTT; option
   1 is RTB. The pair the Pythia authors recommend according to ATLAS is RTT vs RTW (`weightRF = 0`), and
   `TimeShower:recoilRFUseParents = on` is documented as a further valid variation. ATLAS saw no difference between
   RTW and RTT in its observables, so this is cheap insurance, not an expected large effect. For the W jet the
   recoil decides how much momentum the W gives up to b-side radiation, which is why it can move ρ (option 0 vs
   option 1: −0.016 ± 0.004 in ρ₀₀, plan WP3c). Our option 0 has no explicit `weightRF`, so it is RTT.
5. **Hadronisation parameters as Pythia 8.317 weights** (`VariationFrag:List`: `frag:aLund`, `frag:bLund`,
   `frag:ptSigma`, and flavour `frag:rho` = probStoUD, `frag:xi` = probQQtoQ, `frag:x`, `frag:y`). No published
   top/W measurement uses them yet. They target what a charge-flow observable reads: particle multiplicity, the
   strange and baryon fractions, and fragmentation pT. Note that CP5-CR1 retunes aLund, bLund, probQQtoQ and
   probStoUD, so our CR1 already mixes CR and hadronisation changes.
6. **b-fragmentation r_b** (±0.02 around the tuned value, ATLAS; CMS measured r_b = 0.858 ± 0.037 (stat) ± 0.031 (syst) in ttbar) and
   Peterson. These act on the b jet, so for W jets they matter only through b contamination of the W jet or the
   b-side recoil. Low priority.
7. **Herwig internals**: CH3 tune and its up/down (MPI pTmin0, Power, InvRadius, ReconnectionProbability 0.191 to
   0.641); Herwig ME correction vs its internal POWHEG correction in top decay (244–356 MeV apart in the theory
   study); angular-ordered evolution scheme (pT, q², dot-product preserving); shower and hard-veto scale variations
   (×½, ×2, 27 combinations in the Herwig ttbar study, also as weights).
8. **Sherpa 2.2** as a third generator (CSS dipole shower + cluster hadronisation). It gives the best χ² for W jets in
   the ATLAS Lund plane (tied with Herwig 7.2), but needs a separate generator chain.
9. **Rope hadronisation** (CMS TOP-17-013) and an **exotic colour-flipped W** (ATLAS pull): bounds on colour-flow
   sensitivity rather than uncertainties.
10. **Shower cutoff `TimeShower:pTmin`**: a tune parameter in the ATLAS recoil tunes (0.474 vs 0.571 GeV RTB vs RTT
    5D). Relevant to the small-angle end of an EEC. No source varies it as an uncertainty.

## 4. Matrix-element-level variations for the same observables

- **hdamp** (POWHEG only): 0.07–0.09 GeV in mt; within uncertainties in the substructure measurements. Not
  applicable to MiNNLOps. Relevant to us only if a POWHEG ttbar sample is used.
- **μR, μF**: CMS keeps only the simultaneous variation, which had the largest effect; 0.02–0.10 GeV in mt. Small
  inside jets.
- **PDF**: negligible for in-jet observables (CMS jet mass dropped the set comparison for this reason).
- **Top mass**: ±1 GeV samples (CMS substructure), ±0.5–0.7 GeV elsewhere; the largest single model term in the CMS
  jet-mass measurement (0.41 GeV), negligible in ATLAS boosted substructure.
- **NLO in decay**: with Pythia, hvq + Pythia ME corrections reproduce NLO in decay "up to an irrelevant
  normalization factor" (theory, 1801.03944). With Herwig the MEC and the NLO-in-decay generators differ by up to
  0.7 GeV in mt, and bb4l + Herwig by up to 1.2 GeV. MEC off shifts the peak by about 1 GeV. ATLAS's Lund-plane data
  reject MEC off.
- **Off-shell, lineshape, MadSpin**: ATLAS uses Powheg built-in decay vs MadSpin as a lineshape uncertainty (0.07 GeV
  in J/ψ mt), warns that MadSpin is not suitable near threshold, and recommends bb4l for off-shell effects.
- **MadSpin vs the full MadGraph decay chain**: no source in this survey compares them for jet-internal observables
  (gap).
- **W helicity in top decays** (leptonic analyses): the ME generator choice dominates the modelling terms; CR was
  negligible in all Run 1 inputs to the ATLAS+CMS combination.

## 5. Per-source summaries

### Top-quark mass

**CMS TOP-20-008, 2302.01967 (l+jets profile likelihood, 13 TeV).**
- Implementation of FSR/ISR (Sec. 6): "32 decorrelated variations of the renormalization scale and nonsingular
  terms for each branching type" via event weights; "The scale variations correspond to a change of the respective
  PS scale in" Pythia by 2 and ½.
- hdamp (Sec. 6): "$h_{\text{damp}}=1.58^{+0.66}_{-0.59}$". b fragmentation: "fragmentation function is varied
  symmetrically within its uncertainties" plus the "Peterson fragmentation function" alternative.
- ERD (Sec. 6): "In the default sample, the top quark decay products are not included in the CR process." CR: QCD
  inspired and gluon move, "For each model, an individual nuisance parameter is introduced."
- Table 2 (2D, 5D columns, GeV): "FSR PS scale                        & 0.13 & 0.37 & 0.21"; "CR modeling
  & 0.31 & 0.15& 0.15"; "Early resonance decays              & 0.07 &0.13& 0.09"; "Underlying event
  & 0.07 &0.09& 0.04"; "ME/PS matching                      & 0.07 & 0.06 &  0.07"; "ISR PS scale
  & 0.07 & 0.01 & 0.01"; "JEC flavor             & 0.39 & 0.30& 0.20" (the Pythia 6 vs Herwig++ flavour response).
- Dominance and correlation (Sec. 7): "The largest effect on the measured mass value corresponds to the FSR scale
  of the" q→qg branching; fully correlated FSR scales "would also significantly reduce the overall uncertainty",
  but "we assume uncorrelated FSR PS scales for this measurement."

**CMS TOP-21-012, 2211.01456 (jet mass of boosted top, mt).**
- FSR calibration (Sec. 6): "The uncertainty in the modelling of FSR was the dominant model uncertainty" of the
  previous measurement, and "we find that the large uncertainty variations do not describe the data in the fiducial
  region of this measurement." CP5's 0.118 "which is not the optimal choice for the modelling of jet substructure
  observables in" ttbar. Fit to τ32: "We obtain the best fit values $\fFSR = 0.97 \pm 0.07$ for 2016," "and $\fFSR =
  0.33 \pm 0.02$ for the combined data of 2017 and 2018.", i.e. "$\asFSRZ = 0.1416_{-0.0018}^{+0.0019}$ for the
  combination of 2017 and 2018".
- Herwig excluded as double counting (Sec. 7): "We do not consider an additional uncertainty from a comparison to
  an alternative parton shower simulation"; it "would result in an overestimation of the parton shower uncertainty
  and in a double counting of uncertainty sources."
- CR: three models, "The model with the largest difference is chosen". b fragmentation: "It was found to have a
  negligible effect."
- Table 2 (model block, GeV): "Choice of \mtop & 0.41"; "Colour reconnection & 0.17"; "\hdamp & 0.09";
  "Underlying event tune & 0.09"; FSR and ISR 0.02 each after the calibration.

**ATLAS TOPQ-2022-24, 2502.18216 (high-pT top mass, 140 fb⁻¹).**
- Nominal (Sec. 3): recoil to the b, "This corresponds to setting \texttt{recoilToColor=on} in the
  \texttt{TimeShower} class in \PYTHIA."; ERD off.
- Samples (Sec. 3): "two samples are generated with alternative values of $\alpha_s^{\mathrm{FSR}}$, equal to 0.115
  for the down variation and 0.142 for the up variation"; hdamp 3 mt; pThard = 1; "addressed by generating a sample
  where the top quark takes part in the recoil (recoil-to-top)"; A14 Var1 for UE; CR0/CR1/CR2, with "a third sample
  (CR0) is generated with the nominal MPI-based CR model, but employing a dedicated CR tune"; Powheg+Herwig 7.2.1.
- FSR correlation choice (Sec. 6): "The change in scale is applied to all branchings in the parton shower,
  consistent with the expectation that at high" pT light and b quarks behave alike. "CR1 and CR2 are seen to have
  different impacts on the observables used in the measurement."
- Recoil constrained in situ through mR: "The increased wide-angle radiation in the alternative recoil model results
  in lower"; "The fitted value is found to be in excellent agreement with the model in the nominal" Pythia.
- Table 3 (GeV): "Radiation (ISR and FSR) & $\pm$ 0.17"; "Colour reconnection (CR1 and CR2) & $\pm$ 0.15";
  "Parton shower and hadronisation model & $\pm$ 0.14"; "Underlying event & $\pm$ 0.08"; "Recoil & $\pm$ 0.07";
  "Matrix element matching (\pthard~=~1) & $\pm$ 0.04".

**ATLAS TOPQ-2018-19, 2511.23091 (top mass from J/ψ in b-hadron decays).**
- Result (abstract): "$m_\textrm{top} = 172.17 \pm 0.80 \, \textrm{(stat)} \pm 0.81 \, \textrm{(syst)} \pm 1.07 \,
  \textrm{(recoil)}$"; "The third uncertainty arises from changing the dipole parton shower gluon-recoil scheme used
  in top-quark decays."
- FSR as explicit samples (Sec. 3, footnote): "Explicitly changing $\mu_\textrm{r, f}$ by a factor of $\sqrt{2}$
  corresponds approximately to an automated variation of a factor of two, thanks to the implementation of the \NLO\
  compensation terms in the latter case." r_b retuned per FSR point: "For these alternative settings, the
  appropriate \rb values were determined". Nominal r_b: "A value of $\rb=1.05\pm 0.02$ was found to be optimal".
  Lineshape: "where the top-quark decay was simulated with the \MADSPIN generator".
- Recoil (Sec. 6): "A fully self-consistent variation of the recoil scheme would require a dedicated tuning of"
  Pythia; RTT "hardens the" B hadron; forcing the x_B spectrum of RTT to RTB "would reduce the recoil systematic
  uncertainty down to 0.10".
- Table 4 (GeV, ±stat. precision): "Parton shower and hadronisation                  & 0.40          & $\pm 0.19$";
  "Final-state QCD radiation                        & 0.21          & $\pm 0.05$"; "Underlying event
  & 0.20          & $\pm 0.12$"; "Colour reconnection                              & 0.04          & $\pm 0.28$";
  "\bquark fragmentation \rb                        & 0.15          & $\pm 0.04$"; "Top-quark decay lineshape
  & 0.07          & $\pm 0.02$"; "Matrix element matching                          & 0.14          & $\pm 0.20$";
  "Recoil uncertainty                                    & 1.07      & $\pm 0.22$".

**ATLAS ATL-PHYS-PUB-2026-024, ins3211267 (Pythia 8 recoil in top decays; text of record: INSPIRE PDF).**
- Settings (Sec. 2.1.3): "The TimeShower:recoilStrategyRF value is set to 0 (1) for RTW"; weightRF 0 gives RTW and
  1 gives RTT (Table 2).
- Recommendation reported (Sec. 1): "After recent discussion, Pythia 8 authors now advise against using the RTB
  scheme as nominal [14], and suggest that a comparison between RTT and RTW would form a more well-motivated
  systematic variation." RTB is expected to "affect the b-fragmentation in a theoretically inconsistent way by
  spoiling the logarithmic resummation".
- Interplay (Sec. 1): "the b-quark fragmentation function is also implicitly dependent on the final-state
  radiation (FSR) scale".
- Table 1, recoil impact in ATLAS mt measurements (J/ψ, SMT, boosted, dileptonic): "Recoil (GeV) 1.07 0.25 0.07
  0.39".
- Tunes (Tables 6, 9; αs^FSR, r_b, χ²): "RTB 0.1274 ± 0.0011 1.032 ± 0.019 176/266"; "RTT 0.1318 ± 0.0012 0.992 ±
  0.021 138/266"; RTB 5D (pT0Ref, pTdampFudge, αs^FSR, TimeShower:pTmin, r_b): "1.19 ± 0.05 1.213 ± 0.009 0.1289 ±
  0.0005 0.474 ± 0.012 1.025 ± 0.008 910/940".
- Conclusion (Sec. 5): "residual differences between RTB and RTT remain in the 13 TeV"; "In all the observables
  considered here RTW was indistinguishable from RTT, implying that this would result in a much smaller
  uncertainty."

**ATLAS ATL-PHYS-PUB-2026-025, ins3213966 (MiNNLOps ttbar baseline).**
- Table 6 lists PS+hadronisation (Herwig 7), ISR (Var3c), FSR (μR ×2), "Top-quark decay recoil" (RTB nominal, RTT
  variation), matching (pTdef, pThard), lineshape (built-in vs MadSpin).
- Double counting (Sec. 6.7): "ongoing efforts to define single generator uncertainties for the parton shower,
  hadronisation and underlying event to remove potential double counting of variations within Pythia 8 and the
  comparison with Herwig 7."
- Recoil (Sec. 6.3): "the predictions obtained with the different recoil prescriptions are generally very similar
  for both observables" (leading b-jet pT, ΔR(b, W)). MadSpin: "MadSpin is not suitable as a systematic variation
  for analyses" near threshold.

**ATLAS ATL-PHYS-PUB-2023-029, ins2705074 (matching uncertainty).** pThard replaces the two-generator comparison:
"The old method entangled all differences between the two setups in a single uncertainty while the new
prescription implements a focused uncertainty that avoids double-counting with other uncertainties on the
modelling of the top processes."

### Tunes and their variations

**CMS GEN-17-001, 1903.12179 (CP5).** CP5 up/down vary only MPI and CR range (Table 9): "\texttt{ColourReconnection:range}
& 8.15 & 3.96 & 7.93 & 6.88 & 4.88 & 4.69" (CP3, CP4, CP5 up/down; CP5 4.88/4.69); "\texttt{MultipartonInteractions:coreFraction}
& 0.35 & 0.25 & 0.36 & 0.33 & 0.43 & 0.73". FSR range fitted to UE (Table 11): "$\alpS^\mathrm{FSR}(m_\cPZ)$ value
& 0.119 & 0.122 & 0.115 & 0.78". On ttbar substructure (Sec. 6): "It is observed that tunes with higher
$\alpS^\mathrm{FSR}(m_\cPZ)$ (CUETP8M1, CP2, and CP5 FSR up) describe the data better."; "Therefore, in \ttbar
events, UE and jet substructure observables prefer different central $\alpS^\mathrm{FSR}(m_\cPZ)$ values, but they
are compatible within uncertainties." On hadronisation: "Analyses particularly sensitive to hadronization should
carefully evaluate the corresponding systematic uncertainties."

**CMS GEN-17-002, 2205.02905 (CR tunes CP5-CR1, CP5-CR2).**
- CR1 retunes hadronisation too (Table 4): "\texttt{StringZ:aLund}                              &\NA  & 0.38
&\NA"; "\texttt{StringFlav:probQQtoQ}                       &\NA  & 0.078   &\NA".
- Jet multiplicity: "The predictions of the CR tunes are comparable, and produce roughly 5\% fewer charged particles".
- Pull angle and ERD (Sec. 6): "The pull angle is particularly sensitive to the setting of the ERD option." χ²
  (Table 6; columns λ⁰₀ incl/b/light/g, ndof, ΔRg incl/b/light/g, ndof, pull, ndof): "CP5 & 18.4 & 26.6 & 30.7 &
  11.8 & 8 & 28.2 & 18.3 & 10.6 & 8.1 & 10 & 4.7 & 3"; "CP5 ERD & 19.6 & 28.7 & 32.2 & 12.2 & 8 & 26.9 & 15.0 &
  10.7 & 8.7 & 10 & 2.4 & 3"; "CP5 FSR up & 28.4 & 43.7 & 33.0 & 14.6 & 8 & 13.3 & 4.2 & 5.8 & 5.7 & 10 & 5.9 &
  3"; "CP5-CR1 ERD & 11.7 & 24.4 & 27.8 & 3.8 & 8 & 32.7 & 13.4 & 21.1 & 27.0 & 10 & 1.4 & 3".
- mt and mW shifts (Table 7): "CP5 ERD       & $172.18\pm0.03$ & $ 0.25$ & $80.15\pm0.02$ & $ 0.40$ & $ 0.05$";
  "CP5-CR2 ERD   & $172.32\pm0.03$ & $ 0.39$ & $79.90\pm0.02$ & $ 0.14$ & $ 0.32$"; "CP5-CR1       &
  $171.97\pm0.02$ & $ 0.04$ & $79.74\pm0.02$ & $-0.02$ & $ 0.05$". Pruning: "However, CP5-CR2 ERD is not able to
  describe the available colour flow data, and can therefore be excluded from the list of modelling uncertainties."

**CMS GEN-19-001, 2011.03422 (Herwig 7 CH tunes).** CH3 down/central/up (Table 3): "\ptmino (\GeVns) & 2.349 &
3.040 & 3.382"; "\preco & 0.641 & 0.471 & 0.191". ttbar substructure: "The choice of tune has little effect on most
of the jet substructure observables."

**ATLAS ATL-PHYS-PUB-2014-021, ins1795399 (A14).** Five eigentune pairs (Table 4, printed p. 13; page image
checked): "VAR1: MPI+CR (UE activity and incl jet shapes)" (reconnectRange 1.73/1.69, MPI αs 0.131/0.121); "VAR2:
ISR/FSR (jet shapes and substructure)" with pT0Ref, pTdampFudge, TimeShower:alphaSvalue "1.60 1.04 0.139 1.50 1.08
0.111" (+ then − variation); Var3c varies SpaceShower:alphaSvalue 0.140/0.115. Usage: "We do not prescribe an
approach, and in general all five variation pairs should be used in" quadrature, or a reduced set "by choosing to
use only one of the three VAR3 variations".

**CMS PAS TOP-18-012, ins1868060 (b fragmentation in ttbar).** "A value of rb = 0.858 ± 0.037(stat) ± 0.031(syst)
is obtained." and "no evidence for an environmental dependence of the fragmentation function is observed".

### Jet substructure, energy correlators, colour flow, tagging

**CMS TOP-17-013, 1808.07340 (substructure in ttbar l+jets, 13 TeV).** CR uncertainty (Sec. 4): "For estimating the
uncertainty due to color reconnection (CR), we consider the difference between including and excluding (default)
the top quark decay products in the default model". The αs^FSR extraction (Sec. 8): "This extraction of \asmz is
currently limited by the FSR scale uncertainties of ${}_{-0.012}^{+0.014}$."; "Other relevant model uncertainties
stem from the b fragmentation (${}^{+0.003}_{-0.006}$) and the alternative rope hadronization model ($+0.002$)."
χ² (Table 3, columns nominal, QCD, move, rope, soft, hard, Peterson): λ⁰₀ "& Inclusive & 88.0 & 42.1 & 57.0 & 51.6 &
120.7 & 78.5 & 158.7"; ΔRg "& Bottom & 18.4 & 18.6 & 15.8 & 9.1 & 60.1 & 8.6 & 55.4"; "The $\Delta R_\mathrm{g}$
observable is also shown to be sensitive to the b fragmentation function, and shows better agreement with harder
fragmentation."

**CMS SMP-22-015, 2402.13864 (E2C, E3C in jets; αs).** MC-model differences treated as one-sided uncertainties:
"These differences are not covered by the renormalization scale uncertainty nor by varying the underlying event (UE)
in \PYTHIA{8}."; "The variations in MC modeling contribute the largest source of uncertainty," "2--10\% depending on
\xL and \pt,". Alternatives (supplement): Vincia and Dire with CP5, "\HERWIG{7.1.4} using dipole showers, with the
CH3 tune;", Sherpa 2.2. Non-perturbative uncertainty on the theory: "The difference between the \PYTHIA{8} and
\HERWIG{7} correction factors is considered as the nonperturbative theoretical uncertainty".

**ATLAS STDM-2020-31, 2407.10879 (Lund jet plane of top and W jets).**
- FSR by weights (Sec. 3): "Changing the $\muR^\textrm{FSR}$ scale results in $\alphas^\textrm{FSR}(m_{Z})$ values of
  0.114 and 0.142 for the \emph{FSR Up} and \emph{FSR Down} samples, respectively." "All components of this
  uncertainty are obtained by applying the \PYTHIA[8] internal reweighting feature."
- RTT (Sec. 3): "In the nominal setting, only the $b$-quark makes up the recoil system, while the RTT configuration
  uses the on-shell $W$ boson and the top quark itself".
- Dominance (Sec. 6): "The leading component depends on the region of the plane considered and is generally either
  the FSR, ME-matching or PS+Hadronisation uncertainty." "The average size of the uncertainty in these slices is
  $15\%$ and $25\%$ for the top and $W$ jets, respectively".
- W jets (Table 3, χ², χ²/NDF, NDF = 121): "Powheg + Pythia 8 & 233 & 1.92 &"; "Powheg + Herwig 7.2 & 168 & 1.39
  &"; "Sherpa 2.2.10 & 168 & 1.39 &"; "Powheg + Pythia 8 MEC Off & 240 & 1.99 &"; "Powheg + Pythia 8 RTT & 227 &
  1.88 &"; "Powheg + Pythia 8 FSR Up & 230 & 1.90 &"; "Powheg + Pythia 8 FSR Down & 213 & 1.76 &". "For the $W$
  jets, disagreement is observed between all the tested predictions and the measurement, as the $p$-values are less
  than $1\%$." "The greatest disagreement is again observed for \POWPY[8] (MEC Off)."

**ATLAS TOPQ-2019-22, 2312.03797 (substructure of boosted top jets, 140 fb⁻¹).** "The \emph{Parton Shower}
uncertainty arises from the choice of parton-shower, hadronization, underlying-event, and color-reconnection
models." For the hard-scattering comparison: "To exclude the differences arising from the matrix-element corrections
applied to all emissions in the nominal \POWPY[8]\ sample,". Result: "The FSR and the parton-shower and
hadronization models are the sources of the largest signal-modeling uncertainties,"; "Overall, the measured
distributions  favor a lower FSR scale, corresponding to a higher \alphaFSR value."

**ATLAS TOPQ-2016-09, 1805.02935 (jet pull, colour flow of the W daughters, 8 TeV).** Radiation via "the A14.v3c up
and down tune variations"; CR via "two samples generated with the A14.v1 tune variations are used". Table 4 orders
sources by mean size: "Hadronisation Generator b-tagging Background model Colour reconnection JER" ("Uncertainties
are ordered by the mean value of the uncertainty across all bins and are expressed in percent of the measured
value."). Exotic colour-flipped W sample as extra variation: "It has a similar size to the dominant
signal-modelling uncertainties."

**CMS JME-18-002, 2004.08262 (W/top tagger scale factors).** "Parton shower uncertainties for signal jets are
evaluated using samples with the same event generators but a different choice for the modeling of the parton
showering." "The magnitude of this source of systematic uncertainty is from 10--30\%." "The statistical and parton
shower uncertainties dominate the SF measurement."

**ATLAS JETM-2018-03, 1808.07858 (top and W tagging, Run 2).** "Estimates of the parton showering, hadronisation
modelling and underlying-event uncertainty are derived by comparing results obtained with the" Powheg+Herwig++
sample; "the contribution of the uncertainty in the modelling of parton shower and hadronisation is dominant in all
cases".

### W polarisation in top decays and boosted hadronic W

**ATLAS+CMS combination, 2005.03799 (8 TeV).** "In all input measurements, the uncertainty in the modelling of colour
reconnection was found to be negligible and therefore was not considered."

**ATLAS TOPQ-2018-28, 2209.14903 (dilepton, 13 TeV; σ(f0), σ(fL), σ(fR)).** Table 3: "$t\bar{t}$ generator choice &
0.009 & 0.004 & 0.004"; "$t\bar{t}$ parton shower/hadronisation & 0.003 & 0.001 & 0.002"; "$t\bar{t}$ radiation &
0.007 & 0.002 & 0.007".

**2110.02773 (phenomenology, boosted hadronic W polarisation with substructure).** Single generator chain ("We then
used Pythia8 [24, 25] to shower and hadronize these parton level events"); no modelling variation quoted.

### Theory and tools

**Brooks, Skands, 1907.08980 (coherent showers in decays of coloured resonances).** "We find that the differences are
primarily driven by (a) the choice of recoil strategy, and (b) underlying event." "Our recommendation therefore is
that variations of these aspects of event generation should be performed in order to obtain trustworthy
uncertainties". Trap for LHE files that already contain a decay gluon: the recoil flag "has no effect for nlowhich =
0." and "at present there is no mechanism by which such a variation may be performed" (Sec. V; Pythia 8.240).

**Ferrario Ravasio, Ježo, Nason, Oleari, 1801.03944 (+ addendum 1906.09166).** With Pythia, hvq+MEC ≈ NLO in decay:
"It turns out, however, that the Pythia8.2 handling of top decay in hvq, improved with the matrix-element
corrections, does in practice achieve NLO accuracy up to an irrelevant normalization factor." With Herwig: "leading
to values of the extracted top mass that can differ up to about 700 MeV."; recommendation weighed: "Consider the
Herwig7.1 result as a variation to be included as theoretical error."; "it is difficult to trust the theoretical
errors currently given in the top quark mass determination if alternative NLO+PS and shower generators combinations
are not considered." Herwig decay options: "it allows to optionally replace the MEC with its internal" POWHEG
correction (Table 11, 244–356 MeV from MEC). MEC off in Pythia: "When MEC are switched off, we see a considerable
shift, near 1 GeV, in the hvq result for" the mWbj peak.

**Mrenna, Skands, 1605.08352 (automated Pythia shower variations).** "we recommend using the uncertainty weights
instead, since the renormalisation-scale compensation term is only available for the latter"; non-singular terms
are complementary because "nonsingular terms vary the radiation functions themselves", range "taking cNS = ±2 as a
first guess at a reasonable range of variation".

**Bellm et al., 1605.08256 (Herwig reweighting).** "We report on the possibility of reweighting parton-shower Monte
Carlo predictions for scale variations in the parton-shower algorithm." "Implementations are available for both the
parton-shower modules in the Herwig 7 event generator."

**Cormier et al., 1810.06493 (Herwig 7 ttbar matching and shower uncertainties).** Hard scale, hard veto scale and
shower scale each varied: "We apply multiplicative factors of 0.5, 1 and 2 to each of"; "variations consists of 27
different scale combinations".

**Bewick et al., 1904.11866 (angular-ordered recoil schemes).** The then-default q²-preserving scheme: "it breaks the
formal logarithmic accuracy of the parton shower"; Appendix B shows "the current default recoil scheme implemented
in Herwig 7 only correctly describes the double-logarithmically enhanced terms". [The dot-product preserving scheme
is the alternative; which is the default in Herwig 7.3 was not checked here.]

**Bierlich et al., 2308.13459 and the Pythia 8.317 documentation (fragmentation weights).** Parameters: "The default
parameter names and values as implemented in Pythia 8 are StringZ:aLund = 0.68,". Pythia 8.317
`HadronizationVariations.xml`: "It is currently possible to vary a number of parameters relating to kinematics and
flavour selection"; "Be particularly aware that the code will not warn you, in case you have no statistical coverage
for the values you are attempting to reweight to."; flavour keyword frag:xi is "the suppression of diquark
production relative to quark production".

**Pythia 8.317 `TimelikeShowers.xml` (recoil options).** Option 0: the W "act as recoiler when the parton with the top
colour radiates. Before version 8.160 this was the only possibility, which could give too much wide-angle
radiation." Option 1: b as recoiler for both colour "lines of the first emitted gluon, i.e. also the one with the top
colour."; "This option was the default between versions 8.160 and 8.313." weightRF: "allows to smoothly interpolate
between applying the full RF eikonal reweighting factor (obtained with the default value of" weightRF = 1; for
weightRF = 0 "the radiation pattern is uncorrected (and then corresponds to that for the" W as recoiler).
recoilRFUseParents = on "still represents a valid variation."

## 6. Gaps, sources left out

Not opened (listed, not reported):
- The ATLAS/CMS common ttbar modelling notes of the LHC top WG, ATL-PHYS-PUB-2016-004/-2017-007/-2017-008/-2020-023
  and CMS-PAS-TOP-16-021 (hdamp tune). Values from them are reported only as quoted by the papers above.
- Les Houches 2015 and 2017 SM working-group reports (1605.04692, 1803.07977), the Herwig LO uncertainty benchmarks
  (1605.01338), the Pythia recoil mini-workshop talk (Scyboz, Skands). The Pythia-author recommendation (RTT vs RTW)
  is known here only through the ATLAS note.
- bb4l and ttb_NLO_dec papers (only through 1801.03944); ATLAS 8 TeV substructure (1903.02942) and 7 TeV jet
  shapes (1307.5749); CMS UE in ttbar (1807.02810); ALICE/STAR EEC (not needed: no new variation expected).

Not found:
- A measurement of the polarisation of a hadronically decaying boosted W with substructure: none (only the
  phenomenology 2110.02773, with no variations). No CMS W-helicity measurement at 13 TeV turned up.
- Any published comparison of MadSpin with the full MadGraph decay chain for jet-internal observables.
- Any published use of hadronisation-parameter weights (aLund, bLund, σpT, flavour) or of `TimeShower:pTmin` as an
  uncertainty in top/W-jet measurements.
- Herwig CR-model variants and cluster-parameter variations as uncertainties (only CH3 up/down, i.e. the
  reconnection probability).

Budget: 30 texts read (28 papers or notes and the Pythia documentation), above the ~20 planned, because the
ATLAS recoil notes and the ATLAS J/ψ paper were needed to pin down the recoil options. Fetched under
`literature/.cache/`: 2302.01967, 2211.01456, 2502.18216, 2511.23091, 1903.12179, 2205.02905, 2011.03422,
1808.07340, 2402.13864, 2407.10879, 1805.02935, 2312.03797, 2004.08262, 1808.07858, 1907.08980, 1906.09166,
1801.03944, 1605.08352, 1605.08256, 2308.13459, 1810.06493, 1904.11866, 2005.03799, 2209.14903, 2110.02773,
ins3211267, ins3213966, ins2705074, ins1795399, ins1868060. No claims-index entries were added.

## 7. Quote check

Run from the worktree root, with as `--text` every `literature/.cache/<id>/text.txt` of the ids listed in Sec. 6,
their `src/*.tex` (author lists excluded), and the Pythia 8.317 `TimelikeShowers.xml` and
`HadronizationVariations.xml`:
`python3 <general-kit>/skills/research/tools/quotecheck.py --text ... planning/shower_production/published_practice.md`.
Result 2026-12-11: every quote is `found`, none missing or unchecked, no unpaired quote mark. Each quote was checked
to be found in the text of the source it is attributed to (the tool names the file).
