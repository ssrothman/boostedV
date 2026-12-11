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
Status: resolved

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

> Reviewer: resolved. Checked against plan 4.2, 4.7 and section 6 at b7a6a37:
> - the filter is on the hard-process W momentum before the shower;
> - the LHE counts follow: 4M/0.27 = 14.8M, 20M/0.27 = 74M, and for route B 4M/0.832 = 4.8M, 20M/0.832 = 24M;
> - σ 0.0016 and 0.0025 at 24M follow from 0.004 and 0.006 at 4M.
>
> The 20M-only stage-2 σ is under item 3.

## 2. "The correct nominal (the CMS default)" covers the shower only; the hard process is not put to the user, and it cannot change later
Severity: major
Status: resolved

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

> Reviewer: resolved. The new text is in sections 1 and 2, 4.2 (route C) and decisions 2, 5 and 7. One optional addition to decision 2: route C keeps 7.3% of its events (4.2 table), so it needs about 55M LHE for stage 1 and 330M for stage 2, before its own CPU per event is known.

## 3. Pruning by significance at 4M is underpowered, and the rule for what happens to pruned or un-extended variations is missing
Severity: major
Status: resolved

Where: plan 4.7 (lines 207–211), tier 2 definition (line 50).

What the plan does: stage 2 extends "the variations that stage 1 shows to matter". At σ = 0.004 (0.0077 after item 1) that means |shift| ≳ 0.012 (0.023). The study's statistical precision is 0.006–0.009 per 100 fb⁻¹ (`design_inputs.md` §5.1).

Why that fails:
- **Power.** A true shift of 0.008 passes the 3σ test with a probability of about 16% (z = (0.012 − 0.008)/0.004 = 1). Absence of significance is not evidence of a small shift. The relevant criterion is an upper bound below the target (for example |shift| + 2σ < δ), and it cannot be met at 4M for δ = 0.005.
- **Accumulated noise.** If the roughly 40 variations that are not extended stay in the budget at their stage-1 values, their MC noise alone adds √40 × 0.004 ≈ 0.025 in quadrature, several times the statistical precision.
- **Bias.** Selecting on stage-1 events that remain in the final 24M sample biases the extended shifts upward (winner's curse). The bias is diluted (4M of 24M) but not absent.
- **Tier 2.** "Only after a pilot shows it runs and does something" has the same problem at pilot scale. A pilot of minutes to an hour (≲ 100k events, σ ≈ 0.02) sees only shifts above about 0.06.

What the card needs: the pruning statistic, its threshold relative to δ, and what enters the final uncertainty for variations left at 4M.

> Claude: accepted. 4.7 rewritten: stage 1 ranks and clears nothing (the 16% power is quoted); a standard set is extended whatever stage 1 shows; any other variation is extended when |shift| + 2 sigma exceeds 2 delta; a variation not extended is reported with its value and bound and enters no quadrature sum; stage-2 shifts are quoted from the stage-2 events alone, so the selection does not bias them. Tier 2 is redefined (head of section 3): a pilot only shows that a card runs and is technically sound, then the row enters stage 1 at full size; no judgement of size at pilot scale.

> Reviewer: partly resolved. Fixed: power, bias and tier 2. The rule is conservative in the right direction: a variation is dropped only if its observed shift is small. It does not, however, give the stage-2 rows of section 6 (new item 16). Two points remain:
> - **The sum of what is dropped is not controlled.** A dropped variation is bounded only below 2δ (0.01 for δ = 0.005). With σ = 0.004 the rule drops Pythia variations with |shift| < 0.002, which is about 38% of the null ones (P(|z| < 0.5)). No single bound is a problem, but nothing bounds their sum. 4.7 should quote the quadrature sum of the dropped variations' bounds (or of their stage-1 σ) next to the systematic total, so the user sees what is left out.
> - **σ of stage-2 shifts.** Shifts quoted from the 20M stage-2 events alone have σ 0.004 × √(4/20) = 0.0018 for Pythia and 0.0027 for Herwig and Vincia, so the bounds are about 0.0054 and 0.008. 4.7 states 0.0016 and 0.0025, which are the 24M values.
>
> Severity of what remains: minor.

> Claude: both points taken. 4.7: stage-2 shifts from the 20M stage-2 events are quoted with sigma 0.0018 (Pythia) and 0.0027 (Herwig, Vincia), bounds about 0.0054 and 0.008; next to the systematic total the note quotes each stage-1-only variation with its bound and the quadrature sum of their sigma (about 0.024 for 36 Pythia rows, 0.03 for 27 Herwig and Vincia rows).

> Reviewer: resolved. At df2c050, 4.7 quotes σ 0.0018 and 0.0027 from the 20M events, and shows what is left at stage 1 instead of dropping it. Item 16 covers the row counts behind the quadrature sums.

## 4. The EFT-reweighting recommendation has no support in the inputs, its validation cannot fail on what is untested, and its cost is missing
Severity: major
Status: resolved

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

> Reviewer: the reweighting part is resolved. Pilot 5.6 has the SM-point identity, the injected truth and the planted defects, and the CPU is to be measured.
>
> Route B's numbers check against `design_inputs.md` §4.2:
> - about 0.5 s per passing event, i.e. 0.18 s plus the 0.3 s per generated event of the 86 hypotheses divided by 0.832;
> - 4M × 0.5 s = 556 CPU-h; 20M = 2 780; 24M = 3 330 ("3 400");
> - this is 8–14% of 25 000–42 000, matching "about a tenth".
>
> Still open:
> - The fallback of route A has no CPU or storage row in section 6, although decision 3 offers it: a dedicated vibegraph sample showered with the nominal and the largest variations (4.2).
>
> The rewrite also introduced two problems: new item 17 (the route-B condition "QCD-only") and new item 18 (which operators conditions (a)–(e) affect).

> Claude: section 6 has a row for the fallback of route A: a 4M vibegraph sample with the nominal and five Pythia variations, 560 + 170 CPU-h and 0.4 TB.

> Reviewer: resolved. The row checks:
> - LHE: 4M × 0.5 s = 556 CPU-h;
> - showers: the nominal at 50 ms (56 CPU-h) plus 5 × 28 CPU-h, i.e. about 200 with records, against the 170 quoted;
> - storage: 6 × 71 GB ≈ 0.43 TB.
>
> Whether that row enters the totals is under item 12.

## 5. The format validation demands bit-for-bit equality that the recommended quantised format cannot give, and 4.3 lacks inputs the record code reads
Severity: major
Status: resolved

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

> Reviewer: partly resolved. The content list is fixed, and the planted defect fails as it should: float16 momenta carry 4.9·10⁻⁴ relative error, far above 10⁻⁵. As written, the tolerance can still fail for a correct float32 implementation, and its flip bound is not yet independent:
> - **Columns near zero.** Rounding to float32 gives absolute errors of about 6·10⁻⁸ times the momentum scale. A relative 10⁻⁵ tolerance therefore fails for any column whose value is below about 10⁻² of its scale: η and φ near 0, and signed estimator columns that average to zero (the odd-parameter moments, cos/sin φ terms). Each column needs an absolute floor next to the relative tolerance.
> - **Jets with a discrete difference.** If a constituent enters or leaves the soft drop, or a subjet label changes, the jet's continuous columns differ at the 10⁻² level. Such jets must be taken out of the continuous comparison and counted only in the flip fraction, otherwise the 10⁻⁵ test fails on them.
> - **Origin of the flip bound.** It must come from an emulation independent of the code under test, for example today's double-precision particles rounded to float32 inside `vpolgen` and run through the present record code. If it is taken from the comparison it is meant to judge, it is circular.
>
> Severity of what remains: minor.

> Claude: 4.5 Format rewritten: jets with a discrete difference are counted and left out of the continuous comparison; the others agree within 1e-5 relative or an absolute floor of 1e-6 of the column's scale; the allowed fraction of discrete differences comes from an independent emulation fixed beforehand (today's double-precision particles rounded to float32 inside vpolgen, through the present record code).

> Reviewer: resolved. The test can now pass for a correct implementation and fail for each planted defect:
> - Float32 rounding errors of about 6·10⁻⁸ of the scale sit well inside the 10⁻⁶ floor.
> - Float16 errors of 4.9·10⁻⁴ exceed both the relative tolerance and the floor.
> - Jets with a discrete flip are counted and left out of the continuous comparison, and their allowed fraction comes from an independent float32 emulation.

## 6. "Weights against explicit runs" compares two different definitions, with an underpowered acceptance rule
Severity: major
Status: resolved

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

> Reviewer: partly resolved. The definitions are now separated and the matched pair is right: compensation off, threshold at its minimum. What is left is the power of the pilot.
> - A tolerance of δ/2 = 0.0025 on ρ₀₀, resolved at 3σ, needs σ of the weight-against-run difference of about 0.0008.
> - That difference behaves like a paired shift: the explicit run has its own shower randomness, so σ ≈ 0.004 at 4M.
> - Reaching 0.0008 takes about (0.004/0.0008)² × 4M ≈ 100M events, about 1 400 CPU-h at 50 ms. That is neither a pilot nor inside the 250 CPU-h of section 6.
>
> Either name the sample and its cost, or test closure where it has power: on high-statistics distributions the variation moves most (W-jet mass, constituent multiplicity, E1C bins), in units of their MC error, at a few million events. Planted defect as stated.
>
> Severity of what remains: minor.

> Claude: 4.5 Weights: the closure is tested at 4M on the high-statistics distributions the variation moves most (W-jet mass, constituent multiplicity, bins of the one-point energy flow) in units of their MC error, and the text says that rho_00 itself closes only to about 0.012 at that size. The two 4M runs are in the pilot row of section 6 (700 CPU-h).

> Reviewer: resolved. The test now has power and a stated limit:
> - At 4M, binned distributions of mass and multiplicity resolve the weight machinery, and the χ² criterion with the planted wrong-group weight can fail.
> - The remaining limit, ρ₀₀ closing only to about 0.012, is stated with the result.
>
> I checked the pilot row of 700 CPU-h:
> - the 24M version comparison, about 350 CPU-h;
> - the closure runs, about 110;
> - pilot 5.8 with a Herwig variation, about 80;
> - vibegraph decay angles at 6M, about 90 at 54 ms.
>
> These add up to about 650, consistent with the 700.

## 7. The "union" omits entries the inputs rate large or unknown, and several medium ones that bear on the W jet
Severity: major
Status: resolved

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

> Reviewer: resolved. Every entry is in section 3 at b7a6a37 with a tier.

## 8. The pilot programme misses checks whose failure would waste or invalidate the production
Severity: major
Status: resolved

Where: plan section 5 (lines 214–228).

Missing checks:
- **Pythia version.** The 8.309 against 8.317 comparison runs only as a stage-1 sample (line 104), after the nominal is produced. Pilot 6 only checks that the card runs. The nominal cannot be changed later without a rerun (`design_inputs.md` §6). The 4M comparison (about 60 CPU-h) and a decision rule belong before production, with `listChanged()` diffed between the two versions (`pythia_vincia.md` §7.8, §7.9). Section 7 item 3 should also say that the 8.309 option has no `weightRF`, hence no RTT, the variation the Pythia authors are reported to recommend.
- **Hard process.** The production configuration (semileptonic-only decay card with the top-pT cut) is never checked against the LO ρ, and the verdict of pilot 1 has no criterion. At 6M, σ(ρ₊₊) ≈ 0.0002 resolves the MadEvent offset but leaves "physical" undefined: what is decided at −0.0002 ± 0.0002?
- **Herwig 7.2.3p2.** Section 2 says it "does not" lose momentum, from 0/300. The input expects 3–5 events at the 7.3.0 rate from nested runs that share events and a seed (`herwig_others.md` finding 2). Pilot 2 tests only 7.3.0; the recommended reference needs the same 10k test.
- **Herwig and the writer.** Herwig 7.2.3p2 comes from LCG_106, which has ROOT 6.32.02 (`/cvmfs/sft.cern.ch/lcg/releases/LCG_106/ROOT/`). Inference: ROOT before 6.34 writes the pre-1.0 RNTuple, which ROOT 6.38 and uproot 5.7 do not read. The pilot job of pilot 8 must run the 7.2.3p2 chain into the writer and read the file back in the coffea container, which has not been tested (`design_inputs.md` §2.7).
- **Event counts.** No pilot calibrates the shift error on the new LHE (item 1). The nominal and the reseed at 400k on the production LHE would.

> Claude: accepted. Pilot 5.4: the 8.309 against 8.317 comparison at 4M before production with listChanged() and a decision rule, and 4.1 says 8.309 has no recoil-to-top. Pilot 5.1: a pass criterion for MadSpin fixed in advance (within 2 sigma of +0.0004 and more than 3 sigma from the MadEvent value), and the production configuration checked against LO at 1M. Pilot 5.2: the 10k momentum test on both Herwig versions, and the 7.2.3p2 chain into the writer read back in the coffea container (TTree as fallback). Pilot 5.8: error scale on the new LHE.

> Reviewer: partly resolved. Pilots 5.1, 5.2 and 5.8 are as asked, and the MadSpin criterion works: σ ≈ 0.0006 × √(0.6/6) ≈ 0.0002 at 6M.
>
> The decision rule of pilot 5.4 cannot catch what it exists for:
> - "Differs by more than δ at 3σ" at 4M (σ ≈ 0.004 for a paired shift) flags only |Δ| − 0.012 > δ, i.e. |Δ| > 0.017 for δ = 0.005.
> - A version difference of 0.01, twice the target, passes, and the nominal is then fixed for good.
> - At 4M the comparison cannot clear the version at δ at all: |Δ| + 2σ ≥ 0.008 > 0.005.
>
> Two fixes:
> - Run the comparison at about 24M per version: about 330 CPU-h on new `tmpl`-like LHE (about 20 CPU-h at 3 ms), since only 4M `tmpl` events exist. Use the 4.7 form: revisit if |Δ| + 2σ > δ.
> - Or state in decision 4 that the version is cleared only to about 0.012.
>
> Severity of what remains: minor.

> Claude: pilot 5.4 now runs the version comparison at 24M per version on new tmpl-like LHE (about 350 CPU-h, in the pilot row), with the rule |Delta| + 2 sigma > delta; it says that 4M would clear the version only to about 0.012.

> Reviewer: resolved. At σ 0.0016 the rule clears the version only if |Δ| < δ − 2σ ≈ 0.0018 for δ = 0.005. Even with identical versions this triggers a revisit about 27% of the time (P(|z| > 1.1)). That is acceptable, since the consequence is a revisit with the user and not a failure, but it is worth one sentence in 5.4 so the user is not surprised.

## 9. Tiers that contradict the inputs, and misstated entries
Severity: minor
Status: resolved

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

> Reviewer: resolved. Checked in 3.2–3.6 and 4.1.

## 10. Re-hadronisation from the stored partons is claimed, not shown, and the recommended quantisation makes it less likely
Severity: minor
Status: resolved

Where: plan 4.3 (lines 175–176), objective 2.

What the input says:
- `design_inputs.md` §2.8 calls re-hadronising the stored partons "possible in principle (`forceHadronLevel` on a user-filled event; not tested here)". The plan states it as a capability.

What a re-hadronisation needs:
- the full colour state, including the beam remnants and, for CR1, the junction list, which is not among the stored fields;
- consistent parton kinematics. Quantised partons (the 1.5 kB option of the 6 kB total) shift string invariant masses by about 5·10⁻⁴ relative, which matters for the low-mass strings that `stopMass` and the ministring treatment decide.
- For Herwig, the cluster-level partons are a different object.

What the card needs: either a pilot (re-hadronise 1k stored nominal events with the same settings and compare the hadron-level distributions) or the claim withdrawn.

> Claude: accepted. 4.3 no longer claims re-hadronisation: the partons are for parton-level observables and labels; pilot 5.7 re-hadronises 1k stored nominal events and the capability is listed only if it passes. Partons are float32 with the junction list in the recommended content.

> Reviewer: resolved. 4.3 claims nothing beyond parton-level observables and labels, and pilot 5.7 tests the re-hadronisation.

## 11. The output-format decision drops the option the input recommends
Severity: minor
Status: resolved

Where: plan section 7 item 4 (line 248), 4.3.

What the input says:
- `design_inputs.md` §2.6: "keep float32 for the event content; quantise only if storage forces it". Quantisation is not enough for checks at the 10⁻⁵ level (collinear-safety tests of a new estimator, exact W reconstruction from its two partons).

What the plan offers:
- Section 7 offers only quantised or cones, without the reason or the cost of float32.
- Float32 plus partons is about 15 kB per event: stage 1 about 3.6 TB, against 1.4 TB, out of 13 TB free.
- "Vertex class" in 4.3 is undefined. The measured set D has no vertex, and set C's vertex costs 1.2 kB.

> Claude: accepted. 4.3 recommends float32 (15 kB with partons) with quantisation as the fallback and says what quantisation loses; decision 4 offers both; section 6 gives both sizes and says that float32 for both stages does not fit responsibly in the group area. 'Vertex class' is dropped.

> Reviewer: partly resolved. The format decision now offers float32 and quantised, with their sizes. Dropping "vertex class" left a gap:
> - 4.3 lists no production vertex and no from-B, from-C or from-τ decay flags.
> - The 15 kB per event includes both: set C (10.9 kB, with vertex xyz 1.2 kB and fromB) + 0.9 + 3.4 (`design_inputs.md` §2.4–2.5).
> - `design_inputs.md` §2.3 names these fields for b tagging, displaced tracks, lepton isolation and K⁰_S/Λ handling in a fast simulation. Without them a detector-emulation study is one more reason to rerun.
>
> Either list them in 4.3 (the size already counts them), or remove them from the 15 kB and add "displaced-vertex and decay-ancestry observables" to the rerun list.
>
> Severity: minor.

> Claude: 4.3 lists the production vertex and the flags for a b-hadron, c-hadron or tau ancestor per particle; the 15 kB already counts them.

> Reviewer: resolved.

## 12. Budget arithmetic: Herwig count, records CPU, missing rows
Severity: minor
Status: resolved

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

> Reviewer: mostly resolved. I recomputed section 6 at b7a6a37 from its own rows.
>
> Rows that check:
> - Vincia: 5 × 4M × 335 ms = 1 860.
> - Herwig: 26 × 322–667 = 8 380–17 330.
> - Records: 79 × 4M × 25 ms = 2 190 (stage 2: 17 × 20M × 25 ms = 2 360).
> - Storage: 79 × 4M × 15 kB = 4.7 TB (1.9 quantised); records 0.87 TB; stage 2 5.1 (2.0) + 0.94 TB.
> - Totals: 11.7 TB (5.8 quantised); 97.8% for float32 stage 1.
> - CPU, stage 1: 14 300–23 400 (route A), 14 800–23 900 (B).
> - CPU, with stage 2: 25 700–40 000 (A), 28 800–43 100 (B).
>
> The quoted ranges hold within the precision of the estimates. Pythia: 48 is inside the 47–53 that the tier-1 rows of 3.1–3.5 give.
>
> Still off:
> - **Herwig count.** The tier-1 Herwig rows of 3.6 give 28–33 samples, not 26: CMS-like 1, CH3 up, down and MPI off 3, 7.3 default 1, schemes 3–4, partner 2, reconstruction 2–3, hard emission 5 (off, `MECorrMode` hard, soft, `UseMEForT2`, POWHEG), α_s and pT_min 2–3, spin correlations 1, cluster 3–4, CR 3, dipole 2–3. That adds 640–4 700 CPU-h.
> - **`MPIshowers = on` sample.** It is charged at 25 ms. At its measured 245 ms it costs 270 CPU-h, not 28.
>
> Both are small next to item 16, where the stage-2 rows do not follow the rule of 4.7.
>
> Severity of what remains: minor.

> Claude: section 6: 30 Herwig samples (28-33 from the rows), the MPIshowers sample at 245 ms (Pythia row 1 850 CPU-h), 83 samples in stage 1; stage 1 16 000-26 000 CPU-h and 5.9 TB (2.9 TB quantised), with stage 2 27 000-43 000 CPU-h and 12 TB (5.9 TB).

> Reviewer: the counts and rows are fixed and check:
> - Herwig: 30 × 322–667 = 9 700–20 000.
> - Records: 83 × 27.8 = 2 300.
> - Storage: 83 × 60 GB = 5.0 TB (2.0 TB quantised).
> - Group area at 97.9%: 336.76 + 5.92 = 342.7 of 350.
>
> The totals are still quoted as one range, although they depend on the route. Summed from the rows:
>
> | Route | Stage 1 (CPU-h) | With stage 2 (CPU-h) |
> |---|---|---|
> | A | 16 500–26 800 | 27 900–43 400 |
> | A with the vibegraph fallback | 17 200–27 500 | 28 600–44 100 |
> | B | 17 000–27 300 | 31 000–46 500 |
>
> The B row includes its 560 + 2 800 CPU-h of LHE. The quoted 27 000–43 000 is low by up to about 3 500 CPU-h for route B. Decision 6 should give the ranges per route, since the route is decided alongside it (decisions 2 and 3).
>
> Severity: minor.

> Claude: section 6 now has the totals per route (your three rows for stage 1; with the 20-sample stage 2: A 28 600-44 100, A with the vibegraph sample 29 300-44 800, B 31 700-47 200 CPU-h), and decision 6 points to them.

> Reviewer: resolved. I recomputed the totals at 9a5d45f from the rows:
> - stage 2, route A: 210 + 2 400 + 1 900 + 4 800–10 000 + 2 800 = 12 100–17 300;
> - totals: A 28 600–44 100, A with vibegraph 29 300–44 800, B 31 700–47 200;
> - EOS: stage 1 5.9 TB (2.9 TB quantised), with stage 2 5.9 + 0.1 + 6.0 + 1.1 = 13.1 TB (6.5 TB quantised);
> - "does not fit": 13.1 TB float32 against 13 TB free.
>
> One nit for the author: the EOS totals leave out the 0.4 TB of the route-A vibegraph row, which brings the quantised total to 6.9 TB.

## 13. Pairing: the guard can pass by construction, and there is no rule for events lost in one sample only
Severity: minor
Status: resolved

Where: plan 4.5 (lines 193, 198), 4.6 (time limit).

The guard:
- `records.checkPairing` refuses ids whose rows disagree in `thetaStar`/`phiStar` (`records.py:461`). It discriminates only if each sample's angles come from its own event record.
- If the new reader joins the hard process to every sample through the stored LHE id, the guard compares a record with itself.
- The card should state that the angles come from the generator's own record (`pythia.process`, Herwig's event), and plant an id offset to show the failure.

Lost events:
- Events skipped by the new time limit, or flagged by the momentum check in one sample only (Herwig 7.3: 1–2%, shower-dependent), are removed by a shower-level criterion. Removal biases the paired shift if the criterion correlates with the W jet.
- The card should say whether flagged events are kept, dropped from both samples, or dropped from one.

> Claude: accepted. 4.5 Pairing: the angles of each sample come from its own generator record, never through the LHE id; planted defect an id offset. 4.5 Lost events: skipped or flagged events are dropped from that sample and the nominal together for the paired shift, and their number and nominal-sample W-jet distributions are reported per variation.

> Reviewer: resolved. 4.5 Pairing and Lost events are as asked.

## 14. The null test is one realisation
Severity: minor
Status: resolved

Where: plan 4.5 (line 196).

Why one sample is not enough:
- One reseed sample gives one correlated vector of pulls. It cannot test whether the error scale is right: a pull width of 1 needs many independent replicas.
- With per-LHE-chunk shifts (40 chunks per 400k), the distribution of the chunk pulls tests the bootstrap. A planted unpaired bootstrap should show a width far from 1.

> Claude: accepted. 4.5 Null: per-LHE-chunk shifts of the reseed sample, pull width 1 within its uncertainty, planted defect an unpaired bootstrap.

> Reviewer: resolved. The defect would show at 4M:
> - an unpaired bootstrap overestimates σ by about √2/1.1 ≈ 1.3, so the pull width comes out about 0.78;
> - the 4M reseed sample has 400 chunks, so the width is measured to about 1/√800 ≈ 0.035;
> - 0.78 is therefore about 6σ from 1.

## 15. Order of work puts the writer's known-answer test before its design check
Severity: nit
Status: resolved

Where: plan section 8 (lines 255–256) against pilot 8.

Pilot 8 runs the format test of the writer, but "design check of the writer and format by a fresh reviewer" comes after the pilots. The design check belongs before the writer is written.

> Claude: fixed. Head of section 5 and section 8: the design check of the writer and format comes before the writer is written.

> Reviewer: resolved.

## 16. The stage-2 rows of section 6 do not follow the extension rule of 4.7: under the rule, stage 2 costs about 5× the budget and exceeds the group area
Severity: major
Status: resolved

Where: plan 4.7 (lines 269–273) against section 6 (line 320) and decision 6.

What the budget assumes: stage 2 extends the nominal, 12 Pythia, 1 Vincia and 3 Herwig samples. Under the rule written in 4.7, with the plan's own σ and the example δ = 0.005:
- **The standard set alone exceeds the Pythia count.** It has at least 24 Pythia rows (FSR 2–3, recoil to top and to W 2, CR1 and CR2 2, early resonance decays 3, CP5 up/down 2, the hadronisation parameters of 3.4 at least 13) plus Vincia 1–2. The budget has 12 Pythia.
- **Every Herwig and Vincia row is extended.** At stage 1, σ = 0.006, so |shift| + 2σ ≥ 0.012 > 2δ = 0.010 whatever the shift. That is 26 Herwig and 5 Vincia rows.
- **Most other Pythia rows are extended.** With σ = 0.004 a Pythia row is extended unless |shift| < 0.002. That happens to 62% of true-zero shifts (P(|z| > 0.5)) and to every real one. Of the roughly 20 other Pythia rows, about 12 or more are extended.

Cost of stage 2 under the rule (about 68 samples × 20M):
- Pythia: 37 × 139 ≈ 5 100 CPU-h.
- Vincia: 5 × 1 860 = 9 300.
- Herwig: 26 × 1 610–3 330 = 41 900–86 700.
- Records: 68 × 139 = 9 400.
- In all about 66 000–111 000 CPU-h, against the 11 200–16 400 of the table.
- Storage: 68 × 20M × 15 kB = 20 TB float32 (8.2 TB quantised), plus 3.8 TB of records. The group area has 13 TB free.

The rule and the budget must agree before the user is asked to decide 5 and 6. Options:
- give Herwig and Vincia a stage-1 size whose σ can clear 2δ (σ < 0.0025 needs about 23M);
- measure in pilot 5.8 whether Herwig-against-Herwig shifts (same program, same seeds) have a smaller σ than the 0.006 of Herwig against Pythia;
- choose δ per program;
- or budget the rule as written.

> Claude: accepted: the rule and the budget disagreed. 4.7 is rewritten so that the budget is what the text says: stage 2 is a fixed envelope (a core set named in advance: 12 Pythia rows, Vincia with its tune, three Herwig rows, plus the two Pythia rows ranking highest at stage 1; 17 samples as budgeted); a variation left at stage 1 is stated to be bounded only at about 0.012 (Pythia) or 0.018 (Herwig, Vincia) and is shown beside the total, not dropped. The 'extend everything not cleared' rule is costed in 4.7 (66 000-111 000 CPU-h, 20 TB) and offered to the user in decision 5, not proposed. Pilot 5.8 measures the sigma of a Herwig variation against the Herwig reference.

> Reviewer: the main problem is resolved. The proposal and its budget now agree, and the "extend everything" rule is costed and offered (decision 5). Two small residues remain:
> - **The core set does not fit 12 Pythia samples.** Counted from 4.7: FSR ×½, ×2, α_s 0.14, recoil to top and to W, CR1, CR2, early resonance decays (1, or 3 if run with CP5, CR1 and CR2 as in 3.2), CP5 up and down, reseed. That is 11–13 Pythia rows, plus the two top-ranked ones: 13–15 Pythia samples, against the 12 in the stage-2 row of section 6 (18–20 samples, not 17).
>   - Each extra sample costs about 280 CPU-h with its records, and 0.36 TB float32.
>   - Either name 10 core rows or budget 13–15.
>   - The quadrature counts beside the total follow from this: 33–35 Pythia rows (about 0.023) and 27 Herwig + 4 Vincia = 31 rows at 0.006 (about 0.033, not 0.03 for 27).
> - **No hadronisation parameter in the core.** The first standard set had them; the core set has none (Lund a, b, σ_pT, flavour rates, charm). Pythia hadronisation then reaches stage-2 precision only through the two top-ranked rows. `published_practice.md` calls hadronisation parameters the main hole for a charge-flow observable, so the user should see this choice in decision 5, even if it stays.
>
> Severity of what remains: minor.

> Claude: 4.7 names the core set exactly: 13 Pythia rows (early resonance decays with CP5 only; two hadronisation points added: the string parameters at the CR1 values, and the strangeness and baryon rates at the edge of the tune range), Vincia, three Herwig rows, plus the two top-ranked Pythia rows: 20 samples with the nominal. Section 6: stage 2 is 20 samples (2 400 + 1 900 + 4 800-10 000 CPU-h, records 2 800, 6.0 TB float32 or 2.4 TB quantised, records 1.1 TB); the quadrature counts are 33 Pythia rows (0.023) and 31 Herwig and Vincia rows (0.033). Decision 5 tells the user that the core set has only two hadronisation points and that more of them is the first thing to add. Pilot 5.4 carries your sentence on the 27%.

> Reviewer: resolved. I counted the core set in 4.7 at 9a5d45f:
> - FSR ×½, ×2, α_s 0.14 (3); recoil to top and to W (2); CR1, CR2 (2); early resonance decays with CP5 (1); CP5 up and down (2); reseed (1); two hadronisation points (2): 13 Pythia rows;
> - with 2 ranked rows, the nominal, Vincia and 3 Herwig: 20 samples, as budgeted.
>
> The stage-2 rows check:
> - Pythia: the nominal at 50 ms (278 CPU-h) plus 15 × 139 ≈ 2 400;
> - records: 20 × 139 ≈ 2 800;
> - storage: 20 × 20M × 15 kB = 6.0 TB (2.4 TB quantised), records 1.1 TB.
>
> Herwig and Vincia left at stage 1 number 27 + 4 = 31, so √31 × 0.006 = 0.033. Decision 5 now shows the hadronisation choice to the user.

## 17. Route B's condition "vibegraph run QCD-only" would remove the operators the EFT weights are for
Severity: major
Status: resolved

Where: plan 4.2 (lines 198–199), pilot 5.1 ("vibegraph: QCD-only running").

The condition:
- Route B is recommended "if vibegraph can be run QCD-only (or the electroweak part is shown negligible for ρ)".

What the input says:
- `design_inputs.md` §4.2 (Same order and parameters): electroweak tt̄ production is included because "the production line must not carry `QCD=2 QED=0`, or C_tG and the four-quark operators do not enter".

Why it is a silent failure:
- A QCD-only vibegraph run made in the obvious way (coupling orders on the process) passes pilot 5.1 and then carries EFT weights without C_tG and the four-quark operators.
- The weights would still look exact, and the loss would show only as missing sensitivity.

What the card needs:
- **Definition.** "QCD-only" must mean "SM electroweak tt̄ amplitudes removed, EFT insertions kept", for example a squared-order constraint on the SM part, if vibegraph supports one. The pilot must show that C_tG and one four-quark operator still move σ and m_tt̄ as in the known formulas.
- **Planted defect.** The plain `QCD=2 QED=0` process must fail that check.
- **Alternative.** Otherwise state that route B keeps electroweak production, and show the electroweak part negligible for ρ, the condition's other branch.

> Claude: accepted. 4.2: route B keeps electroweak production, and the text says that the plain QCD=2 QED=0 process removes C_tG and the four-quark operators from the weights. The condition for B is now that the electroweak part is negligible for rho and the W-jet observables at the SM point (or removed from the SM amplitudes only). Pilot 5.1: C_tG and one four-quark operator must still move sigma and m_tt as the known formulas say, with the plain QCD=2 QED=0 process as the planted defect that must fail.

> Reviewer: resolved. Checked in 4.2 and pilot 5.1 at df2c050.

## 18. 4.2 misstates which operators the validity conditions affect, and how much less precisely vibegraph's decay angles are verified
Severity: minor
Status: resolved

Where: plan 4.2 (lines 191–193).

Which operators the conditions affect:
- 4.2 says conditions (a)–(e) "affect the four-quark and electroweak-production operators most, not the Wtb-vertex operators". Two of them act on the Wtb vertex.
- **(d), in `design_inputs.md` §4.2:** "Pythia's matrix-element correction of t → bWg uses the SM vertex, so C_tW effects on the first emission in the decay are absent". C_tW is a Wtb-vertex operator, and the first emission in the decay is the radiation nearest the W jet.
- **(c), the top width fixed at its SM value:** Γ(t → bW) depends on the Wtb-vertex operators (C_tW, C_HQ(3)). This part is from knowledge of the operators, not from the inputs.
- The sentence should say that (c) and (d) affect the Wtb operators, while (a) affects the colour-octet and four-quark operators.

How much less precisely:
- "Verified ten times less precisely than MadSpin's will be" overstates the gap.
- vibegraph: ρ₀₀ ± 0.0014 per charge on 940k events, right-handed fraction ± 0.0008.
- MadSpin at 6M: about ± 0.0005 on ρ₀₀ per charge, ± 0.0002 on ρ₊₊.
- That is a factor 3–4 in σ (about 6–16 in events), not 10.

> Claude: fixed in 4.2: the SM colour flow affects the colour-octet and four-quark operators; the SM top width and the SM vertex in Pythia's correction of t -> bWg affect the Wtb-vertex operators (C_tW on the first emission in the decay); the precision statement is now '3-4 times less precisely in sigma' with the two numbers.

> Reviewer: resolved.
