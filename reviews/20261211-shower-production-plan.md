# Design check: one production of all shower variations (`planning/Vpol_shower_production_plan.md`)

Reviewer: general-kit:reviewer (design check, card and its four inputs only; no code). 2026-12-11.

**Verdict: not ready for the user's approval.** 8 major, 6 minor and 1 nit item. The largest problem is item 1: the event counts, the precisions and the budget assume that every generated event is a `tmpl` event, but the recommended LHE keeps only about 27% of its events in that region. Item 2: the CMS hard process is not offered as a decision. Item 3: the pruning rule is underpowered. Item 4: the EFT-reweighting recommendation rests on nothing measured. Items 5 and 6: two validations would fail, or pass, for reasons other than correctness.

Checked and found consistent (nothing found):
- the storage arithmetic of sections 4.7 and 6 (59 × 24 GB, 0.65 TB of records, stage 2 2.0 + 0.9 TB, the totals, the EOS fractions 96.2% → 96.8%);
- the Pythia and Vincia CPU rows;
- the nominal Pythia shower settings against `pythia_vincia.md` §2 and §6 (apart from item 9);
- pairing across shower programs and versions. It is valid: the shift is paired by the LHE event, the shower randomness of different programs is independent, and the Poisson bootstrap per LHE event covers any correlation of same-seed runs. Item 13 has the two conditions it needs;
- the stable-particle validation. It discriminates: Herwig without `MaxLifeTime` produces no K0S or Λ, so the lists differ.

## 1. The recommended LHE has about 27% of its events in the `tmpl` region: stage precisions and budget are off by a factor 3.7 in events
Severity: major
Status: open

Where: plan 4.2 (lines 154–157), 4.7 (lines 207–211), section 6 (line 234).

What the plan does: it scales every number from "0.004 at 4M", which is a `tmpl` number (`design_inputs.md` §5.1). In the `tmpl` samples every event has pT(qq̄′) > 180 GeV at the hard process (§1.3).

Why that is wrong: the recommended LHE is MadSpin with pT(t) > 150 GeV.
- `design_inputs.md` §6: this cut keeps 27% of all events.
- `design_inputs.md` §4.2: pT(W_had) > 180 GeV holds for 7.30% of the semileptonic events.
- So among the generated events, P(pT(W_had) > 180 | pT(t) > 150) = 0.0730 × 0.9995 / 0.27 ≈ 0.27.

Consequences, at equal shower cost per LHE event:
- 4M generated events are about 1.1M `tmpl`-equivalent events. σ_shift ≈ 0.004 × √(4/1.08) ≈ 0.0077, so stage 1 resolves about 0.023 at 3σ for Pythia, not 0.012.
- 24M are about 6.5M `tmpl`-equivalent: σ ≈ 0.0031, resolving about 0.009, not 0.005.
- The LHE line ("30M semileptonic with cut") gives about 8M `tmpl`-equivalent events, short of the 24M of stage 2.
- Independently of the cut, the plan's own section 2 says Herwig and Vincia need about 52M for 0.005. The three Herwig samples and the one Vincia sample extended to 24M therefore resolve 0.019 × √(0.4/24) × 3 ≈ 0.0074, not "0.005" (line 210).

Suggested fix:
- Filter LHE events on the hard-process pT(W_had) (≥ 180 GeV, from the LHE record) before the shower. This costs nothing in decay-angle bias, since the cut is on the W momentum, and the shower counts and budget then stand.
- Generate about 3.7× the LHE (85M for 23M showered; a few hundred CPU-hours [E] at about 10 ms per event).
- Correct the Herwig/Vincia stage-2 claim.

> Claude: accepted. Plan 4.2: events are filtered on the hard-process pT(W_had) > 180 GeV before the shower, and all counts are events passing that cut (4.7, 6). The LHE rows of section 6 are now 15M (stage 1) and 75M (stage 2) semileptonic MadSpin events at 27% efficiency, or 4.8M and 24M vibegraph events. Herwig and Vincia at 24M are stated as sigma 0.0025, a bound of about 0.0075 (4.7). Pilot 5.8 measures the error scale on the new LHE before the counts are fixed.

## 2. "The correct nominal (the CMS default)" covers the shower only; the hard process is not put to the user, and it cannot change later
Severity: major
Status: open

Where: plan section 7 (lines 242–252), 3.8 (line 137), 4.2.

The facts in the inputs:
- The CMS nominal tt̄ is Powheg hvq + Pythia CP5, and its shower runs with `pTmaxMatch 2` and the POWHEG veto (`pythia_vincia.md` C4, A14, D5; `design_inputs.md` §4.3).
- The proposed nominal is MadGraph LO QCD with MadSpin and nn23lo1. The ISR runs as a power shower dampened by `pTdampMatch 3`, so the ISR start and veto differ from CMS's.
- `design_inputs.md` §6 lists "a change of the hard process (… an NLO nominal …)" among what forces a rerun of every paired variation.

What is missing:
- Section 7, item 2, offers "MadSpin LO QCD" against vibegraph. It does not tell the user that neither matches the CMS default, or that this production fixes the hard process for good.
- The resolved category gets only "a smaller inclusive sample" (line 157). No shower variation is produced on it, so its shower systematics would need a rerun. That is a scope decision, and it is not listed.
- The precision target that defines "matters" (δ = 0.005 at 3σ) and the pruning rule of item 3 are also the user's decisions, and neither is listed.

> Claude: accepted. Section 1 lists what the production fixes for good; section 2 says the CMS hard process is Powheg hvq with the POWHEG veto and ours is not; 4.2 has route C (the CMS gridpack, feasibility not measured) and decision 2 puts LO against NLO to the user. New decisions 5 (the target delta and the pruning rule) and 7 (variations on an inclusive sample for the resolved category).

## 3. Pruning by significance at 4M is underpowered, and the rule for what happens to pruned or un-extended variations is missing
Severity: major
Status: open

Where: plan 4.7 (lines 207–211), tier 2 definition (line 50).

What the plan does: stage 2 extends "the variations that stage 1 shows to matter". At σ = 0.004 (0.0077 after item 1) that means |shift| ≳ 0.012 (0.023). The study's statistical precision is 0.006–0.009 per 100 fb⁻¹ (`design_inputs.md` §5.1).

Why that fails:
- **Power.** A true shift of 0.008 passes the 3σ test with a probability of about 16% (z = (0.012 − 0.008)/0.004 = 1). Absence of significance is not evidence of a small shift. The relevant criterion is an upper bound below the target (for example |shift| + 2σ < δ), and it cannot be met at 4M for δ = 0.005.
- **Accumulated noise.** If the roughly 40 variations that are not extended stay in the budget at their stage-1 values, their MC noise alone adds √40 × 0.004 ≈ 0.025 in quadrature, several times the statistical precision.
- **Bias.** Selecting on stage-1 events that remain in the final 24M sample biases the extended shifts upward (winner's curse). The bias is diluted (4M of 24M) but not absent.
- **Tier 2.** "Only after a pilot shows it runs and does something" has the same problem at pilot scale. A pilot of minutes to an hour (≲ 100k events, σ ≈ 0.02) sees only shifts above about 0.06.

What the card needs: the pruning statistic, its threshold relative to δ, and what enters the final uncertainty for variations left at 4M.

> Claude: accepted. 4.7 rewritten: stage 1 ranks and clears nothing (the 16% power is quoted); a standard set is extended whatever stage 1 shows; any other variation is extended when |shift| + 2 sigma exceeds 2 delta; a variation not extended is reported with its value and bound and enters no quadrature sum; stage-2 shifts are quoted from the stage-2 events alone, so the selection does not bias them. Tier 2 is redefined (head of section 3): a pilot only shows that a card runs and is technically sound, then the row enters stage 1 at full size; no judgement of size at pilot scale.

## 4. The EFT-reweighting recommendation has no support in the inputs, its validation cannot fail on what is untested, and its cost is missing
Severity: major
Status: open

Where: plan 4.2 (lines 160–168), pilot 7 (line 227), section 6.

No support:
- `design_inputs.md` contains no measurement of MadGraph's reweight module. On reweighting it says only that vibegraph "cannot reweight an existing LHE file" (§4.2, Maturity).

Cost:
- The case against vibegraph is CPU (3 200 CPU-h per 23M), but the CPU of option (a) is not estimated anywhere. The LHE row of section 6 (150 CPU-h) is generation only.
- If 86 hypotheses through `reweight` cost anything like vibegraph's own 0.3 s per event [inference], 30M events cost about 2 500 CPU-h, the same order as the route rejected.
- The fallback (b) has no CPU or storage line either.

Parts of the ratio that nothing has tested:
- **Models and parameters.** The ratio goes from the `sm`-model QCD-only sample (nn23lo1; m_b 4.7 per `design_inputs.md`, unchecked there) to SMEFTsim `topU3l_MwScheme` with electroweak production, m_b = 4.18 and the m_W scheme. At the SM point the weight is not 1: σ is 187.6 against 184.5 pb, and the ME is evaluated on kinematics generated with another m_b. Each EFT ratio has to be taken to the SMEFTsim SM point, with the model's masses matched to the generation.
- **Decays.** The operators that move ρ act at the Wtb vertex in the decay. Whether `reweight` evaluates the decayed final state of MadSpin events, or the production only, is not established in the inputs. If it is the production only, the weights miss exactly the decay effect the study needs.
- **Statistical coverage.** It is not discussed.

Why pilot 7 cannot fail on these:
- vibegraph cannot reweight the nominal's events, and the 940k vibegraph LHE files were not kept (`design_inputs.md` §4.1).
- The comparison feasible "on a common sample" (MG `reweight` run on vibegraph events) repeats the ME agreement already shown (86 hypotheses, 100 events, 4·10⁻⁸). It would pass while leaving every part above untested.

Discriminating checks:
1. SM-point identity on the production LHE with matched parameters.
2. An injected truth: the reweighted SM sample against a sample generated directly at a non-SM point, in ρ (against the known C_tW decay formulas of `smeftKnown.py`) and in m_tt̄ and pT(t).
3. Each check seen to fail on a planted defect: decay not reweighted, wrong parameter card.

Caveats dropped:
- "Weights attached to the LHE events serve all variations" (line 164) drops the validity conditions (a)–(e) of `design_inputs.md` §4.2: SM-sampled colour flow, SM-vertex MEC in t → bWg, SCALUP.
- With a QCD-only original sample, the colour-singlet qq̄ → γ*/Z flow never occurs, so EW and four-quark operator effects are always showered with the octet flow.
- The plan should state these conditions and name the coefficients they affect.

> Claude: accepted; the recommendation is withdrawn. 4.2 now calls reweighting of MadSpin events unsupported (no measurement, unknown CPU, decays not established) and keeps it only as pilot 5.6 with your three discriminating checks and planted defects. The CPU argument against vibegraph is also withdrawn: route B costs about 560 CPU-h per 4M and 3 400 for 24M, a tenth of the production. 4.2 states the validity conditions (a)-(e) and which operators they affect most, and recommends deciding between A and B after pilots 5.1 and 5.6; decision 3 puts it to the user.

## 5. The format validation demands bit-for-bit equality that the recommended quantised format cannot give, and 4.3 lacks inputs the record code reads
Severity: major
Status: open

Where: plan 4.5 (lines 191–192), 4.3 (lines 172–178), 4.4 (line 185).

Bit-for-bit cannot hold:
- The recommended format is quantised (pt float16, η and φ int16, 6 kB per event, section 7 item 4). Its pt is good to 4.9·10⁻⁴ relative (`design_inputs.md` §2.6).
- Jets re-clustered from such particles cannot reproduce today's records "bit for bit". Today's records come from double-precision particles in `vpolgen`.
- Even float32 does not reproduce them exactly: jet kinematics differ at 10⁻⁷, and discrete outputs near thresholds (soft-drop membership, exclusive-kT labels, the 200 GeV `PT_MIN`) flip.

Consequence: the test as written fails for a correct implementation. Relaxed afterwards without a stated tolerance, it can pass a wrong one; the planted defect "quantisation too coarse" already presumes a tolerance.

What the card needs:
- the tolerance per record column;
- the allowed rate of discrete flips, derived from the quantisation step;
- the planted defect at a step just above the stated one.

Missing inputs:
- 4.3 stores the hard process from the LHE, but not the shower-level resonance copies (`Truth_*` "after recoil", `design_inputs.md` §1.2) or the weakly decaying B hadrons. The present ntuple has both, and the record code may read them (W matching, `ak4`).
- If it does, the test will show it, but the content list should include them up front.

> Claude: accepted. 4.5 Format: tolerance 1e-5 relative on continuous columns for float32, a bound on the fraction of discrete flips derived from the float32 step in the pilot and stated before the comparison, planted defect float16 momenta. 4.4 no longer says 'exactly'. 4.3 adds the shower-level resonance copies (Truth_*), the weakly decaying B hadrons, and the junction list.

## 6. "Weights against explicit runs" compares two different definitions, with an underpowered acceptance rule
Severity: major
Status: open

Where: plan 4.5 (lines 194–195), 3.1 (line 55), pilot 3.

The weights and the explicit runs are different variations:
- **Compensation term.** The UncertaintyBands weights include the renormalisation-scale compensation term (`muSoftCorr`, default on; `pythia_vincia.md` A4). An explicit `renormMultFac` run does not. Mrenna–Skands: "the renormalisation-scale compensation term is only available for the latter". ATLAS: an explicit ×√2 ≈ an automated ×2 (`published_practice.md` §5).
- **Threshold.** With `pTmin2Fac` 20 the weights vary only branchings above √20 × pTmin ≈ 2.2 GeV, while the run varies all of them. The input notes "it changes the definition of the variation, not only its noise" (`design_inputs.md` §3).

Consequences:
- A correct weight need not close against the run. "Used only where it closes within the uncertainty" then turns a definitional difference into the decision.
- With poor N_eff, "within the uncertainty" passes by default.

What the card needs:
- the matched pair (weights with `muSoftCorr = off` against the explicit run, or a stated expectation for the compensated difference);
- a closure tolerance set relative to δ;
- a test with the statistical power to resolve it, shown to fail on a planted defect (for example the weight of the wrong group).

The same applies to the Herwig weights (row at line 118). For those, `herwig_others.md` open check 2 (whether "Hard" covers the decay showers) is in no pilot.

> Claude: accepted. 4.5 Weights: stored weights keep the CMS definition; explicit runs are separate variations and are not expected to agree; the machinery is tested in a matched pilot (compensation term off, threshold at its minimum) with tolerance delta/2 on a sample that resolves it; a weight with N_eff/N < 0.1 is unusable whatever the comparison says; planted defect the weight of another group. Pilot 5.3 adds the Herwig check (whether 'Hard' covers the decay showers).

## 7. The "union" omits entries the inputs rate large or unknown, and several medium ones that bear on the W jet
Severity: major
Status: open

Where: plan section 3 (lines 46–140), which calls itself "their union".

Omitted, large or unknown:
- Pythia CP1–CP4 (`pythia_vincia.md` I2, M-L).
- The toy CR models "to probe the potential worst-case spread" (F7, U), and ATLAS's exotic colour-flipped W, "similar size to the dominant signal-modelling uncertainties" (`published_practice.md` §3 item 9; only rope hadronisation is listed).
- Herwig `MECorrMode` (Hard/Soft; large/medium) and `UseMEForT2` (medium).
- The Herwig dipole shower's α_s (`NLOAlphaS`, large).
- Herwig `Fission`/`MassMeasure` (unknown) and `BaryonicMesonic` reconnection (unknown).

Omitted, medium, with a direct W-jet argument:
- `SpaceShower:pTdampFudge`/`pTmaxMatch` (D5). It is the Pythia analogue of hdamp for LO tt̄ (`pythia_vincia.md` finding 9), and hdamp is used by 10 published sources (`published_practice.md` table row 6). Row 3.8 puts hdamp in tier 3 only through Powheg.
- Charm fragmentation (G11 `rFactC`, a `VariationFrag` weight; Herwig charm clusters, medium): W → cs is about half of W → hadrons.
- Herwig `ClSmrLight`/`ClDirLight` (medium, "the angular memory of the W quarks"), the closest Herwig knob to the decay-angle observable.
- The Vincia analogue of the recoil option (J6, M).
- The FSR start scale (A14, M for the W kinematics).
- ISR and MPI α_s (D4, E3, M).

Each should be listed, with a tier and a reason when it is not proposed.

> Claude: accepted; all listed. 3.5 CP2, CP4 (tier 1); 3.2 toy reconnection and the colour-flipped W (tier 2: hooks that have never run); 3.6 MECorrMode, UseMEForT2, dipole alpha_s, ClSmrLight/ClDirLight, charm clusters (tier 1), fission and mass measure (tier 2), BaryonicMesonic; 3.3 the ISR dampening as the LO analogue of hdamp (tier 1), ISR and MPI alpha_s (tier 2); 3.4 charm fragmentation (tier 1); 3.5 Vincia recoil option (tier 2); 3.1 FSR start scale (tier 1).

## 8. The pilot programme misses checks whose failure would waste or invalidate the production
Severity: major
Status: open

Where: plan section 5 (lines 214–228).

Missing checks:
- **Pythia version.** The 8.309 against 8.317 comparison runs only as a stage-1 sample (line 104), after the nominal is produced. Pilot 6 only checks that the card runs. The nominal cannot be changed later without a rerun (`design_inputs.md` §6). The 4M comparison (about 60 CPU-h) and a decision rule belong before production, with `listChanged()` diffed between the two versions (`pythia_vincia.md` §7.8, §7.9). Section 7 item 3 should also say that the 8.309 option has no `weightRF`, hence no RTT, the variation the Pythia authors are reported to recommend.
- **Hard process.** The production configuration (semileptonic-only decay card with the top-pT cut) is never checked against the LO ρ, and the verdict of pilot 1 has no criterion. At 6M, σ(ρ₊₊) ≈ 0.0002 resolves the MadEvent offset but leaves "physical" undefined: what is decided at −0.0002 ± 0.0002?
- **Herwig 7.2.3p2.** Section 2 says it "does not" lose momentum, from 0/300. The input expects 3–5 events at the 7.3.0 rate from nested runs that share events and a seed (`herwig_others.md` finding 2). Pilot 2 tests only 7.3.0; the recommended reference needs the same 10k test.
- **Herwig and the writer.** Herwig 7.2.3p2 comes from LCG_106, which has ROOT 6.32.02 (`/cvmfs/sft.cern.ch/lcg/releases/LCG_106/ROOT/`). Inference: ROOT before 6.34 writes the pre-1.0 RNTuple, which ROOT 6.38 and uproot 5.7 do not read. The pilot job of pilot 8 must run the 7.2.3p2 chain into the writer and read the file back in the coffea container, which has not been tested (`design_inputs.md` §2.7).
- **Event counts.** No pilot calibrates the shift error on the new LHE (item 1). The nominal and the reseed at 400k on the production LHE would.

> Claude: accepted. Pilot 5.4: the 8.309 against 8.317 comparison at 4M before production with listChanged() and a decision rule, and 4.1 says 8.309 has no recoil-to-top. Pilot 5.1: a pass criterion for MadSpin fixed in advance (within 2 sigma of +0.0004 and more than 3 sigma from the MadEvent value), and the production configuration checked against LO at 1M. Pilot 5.2: the 10k momentum test on both Herwig versions, and the 7.2.3p2 chain into the writer read back in the coffea container (TTree as fallback). Pilot 5.8: error scale on the new LHE.

## 9. Tiers that contradict the inputs, and misstated entries
Severity: minor
Status: open

Where: plan section 3, 4.1.

Tiers:
- **Herwig MPI (CH3 parameters), line 125.** Tier 3 "(small)", but the input rates MPI on/off as medium and the parameters small–medium. CH3 up/down is the standard Herwig UE variation (`published_practice.md` §3 item 7). Its values are in CMS GEN-19-001 Table 3 (pT_min0 2.349/3.382, reconnection probability 0.641/0.191), even though CMSSW has no file for them.
- **Vincia FSR scale, line 102.** J3 is rated L, but the row is tier 2 under a criterion ("only after a pilot shows it runs") that does not apply to it.

Misstated entries:
- **Line 148.** "The 44 CMS groups plus the per-branching cNS groups": the 44 already contain the 32 per-branching μ_R and cNS variations (`published_practice.md`, TOP-20-008 quote).
- **Line 79.** ISR PDF members are listed as tier-1 weights, but they "produced a single weight equal to 1 in our setup" (`design_inputs.md` §3).
- **Line 94.** EvtGen as "CMS values in the nominal": the CMS nominal uses Pythia decays, and EvtGen is a separate CMS sample (`pythia_vincia.md` H2).
- **Line 71.** "Corrections off … in resonance decays only" does not separate the W-decay from the top-decay MEC (`skipFirstMECinResDecIDs` {24} or {6}, B9), which is the informative split.

"All weights saved":
- The `VariationFrag` weights cost no CPU and do not change the events (`design_inputs.md` §2.8, §3).
- They are not stored unless the pilot closes (line 89). Storing them keeps the option open once the cause of the bad means is found.

> Claude: accepted. 3.6 CH3 up/down and MPI off in tier 1 with the GEN-19-001 values; 3.5 Vincia FSR scale in tier 1; 4.1 'the 44 CMS groups (they contain the per-branching variations)'; 3.3 ISR PDF members tier 2 with the reason; 3.4 EvtGen as a separate CMS sample, tier 2; 3.2 the corrections split by W decay and top decay (skipFirstMECinResDecIDs); 4.1 the VariationFrag weights are stored in the nominal.

## 10. Re-hadronisation from the stored partons is claimed, not shown, and the recommended quantisation makes it less likely
Severity: minor
Status: open

Where: plan 4.3 (lines 175–176), objective 2.

What the input says:
- `design_inputs.md` §2.8 calls re-hadronising the stored partons "possible in principle (`forceHadronLevel` on a user-filled event; not tested here)". The plan states it as a capability.

What a re-hadronisation needs:
- the full colour state, including the beam remnants and, for CR1, the junction list, which is not among the stored fields;
- consistent parton kinematics. Quantised partons (the 1.5 kB option of the 6 kB total) shift string invariant masses by about 5·10⁻⁴ relative, which matters for the low-mass strings that `stopMass` and the ministring treatment decide.
- For Herwig, the cluster-level partons are a different object.

What the card needs: either a pilot (re-hadronise 1k stored nominal events with the same settings and compare the hadron-level distributions) or the claim withdrawn.

> Claude: accepted. 4.3 no longer claims re-hadronisation: the partons are for parton-level observables and labels; pilot 5.7 re-hadronises 1k stored nominal events and the capability is listed only if it passes. Partons are float32 with the junction list in the recommended content.

## 11. The output-format decision drops the option the input recommends
Severity: minor
Status: open

Where: plan section 7 item 4 (line 248), 4.3.

What the input says:
- `design_inputs.md` §2.6: "keep float32 for the event content; quantise only if storage forces it". Quantisation is not enough for checks at the 10⁻⁵ level (collinear-safety tests of a new estimator, exact W reconstruction from its two partons).

What the plan offers:
- Section 7 offers only quantised or cones, without the reason or the cost of float32.
- Float32 plus partons is about 15 kB per event: stage 1 about 3.6 TB, against 1.4 TB, out of 13 TB free.
- "Vertex class" in 4.3 is undefined. The measured set D has no vertex, and set C's vertex costs 1.2 kB.

> Claude: accepted. 4.3 recommends float32 (15 kB with partons) with quantisation as the fallback and says what quantisation loses; decision 4 offers both; section 6 gives both sizes and says that float32 for both stages does not fit responsibly in the group area. 'Vertex class' is dropped.

## 12. Budget arithmetic: Herwig count, records CPU, missing rows
Severity: minor
Status: open

Where: plan line 140, section 6 (lines 235–238).

Herwig count:
- The tier-1 Herwig rows of 3.6 give 18–22 samples, not 16: CMS-like 1, 7.3 default 1, schemes 3–4, partner 2, reconstruction 1–2, MEC/POWHEG 2, α_s/pT_min 2–3, spin correlations 1, cluster 2–3, CR 2, dipole 1.
- At 320–670 CPU-h each, that adds 640–4 000 CPU-h.

Records CPU:
- The row's 600 CPU-h for 236M events is 9 ms per event.
- `design_inputs.md` §1.4 puts the Python records at roughly half of a 49 ms job, about 25 ms per event, before the jet clustering that now moves into the same job. That is about 1 600 CPU-h.
- Stage 2's records CPU is not listed (about 340M events).

Ranges and inconsistencies:
- The upper ends are truncated: 16 × 670 = 10 700 and 3 × 20M × 600 ms = 10 000, against 10 000 and 9 000.
- 4.1 puts the weights in the nominal run, while the budget charges oversampling to all 40 Pythia runs. One of the two is wrong.

Corrected stage 1: about 11 000–20 000 CPU-h, against 9 000–14 000.

> Claude: accepted. Counts are now 48 Pythia, 5 Vincia, 26 Herwig (3.8); records at 25 ms per event for both stages; Herwig ranges not truncated; weights (oversampling) charged to the nominal only, as 4.1 says. Stage 1: 14 000-23 000 CPU-h; with stage 2: 25 000-42 000.

## 13. Pairing: the guard can pass by construction, and there is no rule for events lost in one sample only
Severity: minor
Status: open

Where: plan 4.5 (lines 193, 198), 4.6 (time limit).

The guard:
- `records.checkPairing` refuses ids whose rows disagree in `thetaStar`/`phiStar` (`records.py:461`). It discriminates only if each sample's angles come from its own event record.
- If the new reader joins the hard process to every sample through the stored LHE id, the guard compares a record with itself.
- The card should state that the angles come from the generator's own record (`pythia.process`, Herwig's event), and plant an id offset to show the failure.

Lost events:
- Events skipped by the new time limit, or flagged by the momentum check in one sample only (Herwig 7.3: 1–2%, shower-dependent), are removed by a shower-level criterion. Removal biases the paired shift if the criterion correlates with the W jet.
- The card should say whether flagged events are kept, dropped from both samples, or dropped from one.

> Claude: accepted. 4.5 Pairing: the angles of each sample come from its own generator record, never through the LHE id; planted defect an id offset. 4.5 Lost events: skipped or flagged events are dropped from that sample and the nominal together for the paired shift, and their number and nominal-sample W-jet distributions are reported per variation.

## 14. The null test is one realisation
Severity: minor
Status: open

Where: plan 4.5 (line 196).

Why one sample is not enough:
- One reseed sample gives one correlated vector of pulls. It cannot test whether the error scale is right: a pull width of 1 needs many independent replicas.
- With per-LHE-chunk shifts (40 chunks per 400k), the distribution of the chunk pulls tests the bootstrap. A planted unpaired bootstrap should show a width far from 1.

> Claude: accepted. 4.5 Null: per-LHE-chunk shifts of the reseed sample, pull width 1 within its uncertainty, planted defect an unpaired bootstrap.

## 15. Order of work puts the writer's known-answer test before its design check
Severity: nit
Status: resolved

Where: plan section 8 (lines 255–256) against pilot 8.

Pilot 8 runs the format test of the writer, but "design check of the writer and format by a fresh reviewer" comes after the pilots. The design check belongs before the writer is written.

> Claude: fixed. Head of section 5 and section 8: the design check of the writer and format comes before the writer is written.
