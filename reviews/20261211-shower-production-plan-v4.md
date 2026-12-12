# Design check: shower production plan, fourth version (`planning/Vpol_shower_production_plan.md`)

Reviewer: general-kit:reviewer (design check of the method card, its evidence files and the replies in
`Vpol_shower_production_plan-human.md`; no code). 2026-12-11. Reviewed after the user's fix of the tier-1 list
(13 samples: 11 Pythia, 2 Herwig). The tier-1 membership is the user's decision and is not reviewed.

**Verdict: two major findings must be fixed before the user approves.** In all: 2 major, 9 minor and 1 nit item.
- Item 1: the claim that step 2 meets the 0.01 target rests on an outdated Herwig error scale, and it covers
  only the ρ₀₀ one-point estimator.
- Item 2: the EFT-weight validation cannot fail on its own planted defect, and one of its checks passes by
  construction.

Checked and clean (nothing found):
- **User instructions.** Every keep and every demotion of the user's review is carried out in sections 3.1–3.3, apart
  from the two readings in item 11. Also done as asked:
  - PDF variations as LHE weights;
  - partons stored in the nominal only;
  - a resolved-category nominal, and the cost of the full tier 1 on it;
  - the three tiers, as the user defined them.
- **Numbers.** About 45 numbers in the plan and in the replies agree with the evidence files. Among them:
  - the MadSpin value +0.00027 ± 0.00021 against +0.00037, and the MadEvent value −0.0020;
  - the gridpack and ×4 refine values; Herwig 193/12 000 and 0/26 200; ρ₀₀ −0.001 ± 0.004;
  - N_eff/N 0.66 and 0.90; the W-cone shifts +0.80 and +1.26, and −1.36 ± 0.22 against −1.61 ± 0.09;
  - 70% and 85% for q→qg; the W-cone shifts −0.92, +0.21, −0.04, +0.03, +1.33, −0.6/−1.3, −0.13 and ±0.1;
  - 193 of 200 events; the PDF uncertainty +2.31/−2.16%; 9 ms per event; the electroweak fractions 0.069% and 0.105%;
  - the duplicate rates 0.28% and 0.57%, and N_eff 0.983–0.993;
  - 6×10⁻⁸, 1.2×10⁻³ and 0.29 s for the EFT weights; the ρ₀₀ slope +0.0637 ± 0.0057 against +0.0608;
  - −15.6% for the top width; the Powheg values 762 pb, +0.00244 ± 0.00015, 8.0%, 40 ms, 1.17, −0.0026 ± 0.0004,
    −0.0066 ± 0.0007 and 2.5%;
  - the CR2 shift −0.031 ± 0.012 (journal, corrected benchmark); the 27% passing fraction;
  - the σ scaling of 4.7: 0.004 × √(4/12) = 0.0023 and 0.006 × √(4/12) = 0.0035.

  The budget rows of section 6 also recompute:
  - Pythia 400 CPU-h: the nominal 56, CR1 and CR2 122, eight rows at 28 each;
  - Herwig 1 544–1 889 CPU-h; records 13 × 27.8 = 361 CPU-h;
  - step 2, 5 420–6 120 CPU-h; tier 2 at 12M, 11 900–19 150 CPU-h and 3.5 TB (1.7 TB quantised);
  - storage 0.63, 0.24 and 0.14 TB; the tier-2 count 10 + 2 + 7 + 1 = 20.

  The exceptions are items 1, 3, 8 and 10.
- **Pairing with reordered LHE lines.** Valid. Every program reads the same rewritten file, and `lheswap.py`
  renumbers the mother indices of every line. The momenta, and hence the hard-process angles, are unchanged. The one
  gap is in item 7.
- **LO generation with NNPDF3.1 NNLO.** Sound. It is CMS practice for the Run 3 gridpacks, and the hard-process set is
  of the same family as CP5's shower and MPI PDF (`answers_pythia.md` §4). The checks are in item 5.

## 1. "Step 2 reaches the target for every tier-1 row" rests on an outdated Herwig σ and on one estimator only
Severity: major
Status: resolved

Where: plan §1 (lines 23–25), §2 "Scale" (lines 56–57), 4.7 (lines 196–198); human file, reply at line 157.

Failure scenario: the user approves step 2 (8 100–9 200 CPU-h) because "the target of section 1 [holds] for every
tier-1 row". The number of events this needs is not the one the plan gives:
- **Herwig σ is out of date.** The plan's [E] 0.006 at 4M comes from 0.019 at 400k in `design_inputs.md` §5.1.
  - The journal entry "WP3a benchmark corrected" (2026-12-11, line 1156 ff.) shows that this value came from a bootstrap
    that paired Herwig and Vincia by event number, not by LHE event. "Their σ was therefore that of independent samples."
  - Corrected, for the one-point jet-axis set at 400k: Herwig ±0.012 and Vincia ±0.012, the same as the Pythia
    rows. That is about 0.004 at 4M and 0.0022 at 12M.
  - The plan, the reply and 4.7 still quote 0.006/0.0035 and "a null result bounded at 0.012–0.018". These numbers are
    wrong in the conservative direction.
- **Not every parameter or estimator.** The target is set "on the spin-density-matrix parameters". The 0.004 is σ of
  ρ₀₀ from the one-point set only. In the same journal table, at 400k:
  - the charged and n = 0.5 spectra have σ 0.017–0.018, which gives about 0.0031 at 12M;
  - the n = 2 spectra have 0.021–0.025 (Vincia 0.039), which gives 0.0038–0.007 at 12M;
  - the pair moments have 0.014–0.018.

  For these sets, and for the other parameters (whose σ are not yet measured), 12M does not give ≤ 0.0035.
- **Open point.** The rms 1.9 of the reseed pulls in `answers_herwig.md` is still unresolved (pilot 5.6).

Fix:
- Replace the Herwig and Vincia σ by the corrected benchmark values.
- State the target per estimator set and parameter, or name the set to which it applies.
- Make the 12M claim conditional on pilot 5.6, as the tier-2 line of 4.7 already is.

> Claude: Accepted. §2 'Scale' now quotes the corrected benchmark (0.012 at 400k for Pythia, Herwig and Vincia rows: 0.004 at 4M, 0.0023 at 12M) and says the other sets are at 0.014–0.025 at 400k and the other parameters unmeasured. §1 names the quantity the event counts are sized for (ρ₀₀, one-point set, jet axis); 4.7 makes the size of step 2 conditional on pilot 5.6 and step 1; pilot 5.6 now covers every parameter and estimator set. The reply on the target in the human file is rewritten to match.

> Reviewer: resolved. I checked the fix in the plan and in the human file:
> - §2 "Scale" quotes 0.012 at 400k for the reseed, Herwig, recoilRF1, CP5CR2 and Vincia rows, as in the journal
>   table (0.011–0.013). This gives 0.004 at 4M and 0.0022–0.0023 at 12M.
> - The other sets at 12M: 0.014 × √(0.4/12) = 0.0026 and 0.025 × √(0.4/12) = 0.0046, as quoted.
> - §1 now names the quantity behind the event counts (ρ₀₀, one-point set, jet axis).
> - 4.7 fixes the size of step 2 only after pilot 5.6 and step 1. Pilot 5.6 covers every parameter and estimator set,
>   and the rms 1.9 point.
> - The reply at line 157 matches.
>
> One residue is in new item 14: the quoted range 0.014–0.025 leaves out Vincia's 0.039.

## 2. The EFT-weight validation cannot fail on its planted defect, and "the SM point gives 1" holds by construction
Severity: major
Status: resolved

Where: plan 4.5 "Weights" (lines 181–184), pilot 5.5 (lines 213–214), 4.2 "EFT weights" (lines 138–145).

What 4.5 lists:
- checks: the SM point gives 1; the ρ₀₀ slope in C_tW reproduces +0.0608;
- planted defects: a shifted PDF member index; the physical top width in the standalone.

Why neither check can fail:
- **SM point.** The prototype computes `ratio = m2[1:] / m2[0]`, with the SM taken from the same standalone
  (`q6/smeft_lhe_rw.py:1, 133`). The SM point is therefore 1 by construction, at any width and with any parameter card.
- **Physical width on MadSpin events.** `answers_hardprocess.md` §6 measures the effect of the physical width: at most
  2.7×10⁻³ per event and 3.5×10⁻⁵ on average. "No number below moves at the precision quoted."
  - The slope check has σ 0.0057 at 1k events, and about 0.0006 at the 100k events of pilot 5.5.
  - So the slope check cannot see the planted width defect. It also cannot see a wrong label among the other
    85 hypotheses, for example two four-quark columns swapped.

The discriminating check exists, but neither 4.5 nor pilot 5.5 includes it:
- the event-by-event comparison of all 86 ratios with vibegraph's exact weights on `q3/results/rwref.lhe.gz`;
- tolerance 10⁻⁶; it showed the width defect at 1.2×10⁻³ (42 of 86 hypotheses outside).

Fix:
- Run that comparison with the production code, including the LHE parsing and the parameter card.
- Plant a width defect and a swapped hypothesis label.
- Drop "SM = 1" as a validation, or keep it as a sanity check only.

Also in this item:
- **Pilot 5.5.** It does not name the generator of the C_tW = 1 sample. If that sample is vibegraph, it differs
  from route A in m_b (4.18 against 4.7), the input scheme and electroweak production. The comparison then needs
  matched parameters or a stated tolerance.
- **4.2 limits.** "The rate carries a width factor" omits that the Breit–Wigner line shape changes too.
  `answers_hardprocess.md` §5: shapes are unaffected "except the Breit–Wigner line shape".

> Claude: Accepted. 4.5 now validates the EFT weights by the event-by-event comparison of all 86 ratios from the production code with vibegraph's exact weights on the reference file (10⁻⁶), with the physical width and two swapped hypothesis labels as planted defects; 'SM = 1' is dropped. Pilot 5.5 names the generator of the C_tW = 1 sample (the same chain: MadGraph with SMEFTsim, MadSpin, same masses and input scheme, width recomputed). 4.2 adds the Breit–Wigner line shape to the limits.

> Reviewer: resolved. I checked the fix in the plan:
> - 4.5 "Weights" now uses the discriminating check: all 86 ratios event by event against vibegraph's exact weights,
>   within 10⁻⁶, through the production code's parsing and parameter card.
> - Its planted defects can fail it: the physical width was seen at 1.2×10⁻³, and swapped labels give O(1) differences.
> - "SM = 1" is gone.
> - Pilot 5.5 names a matched chain (MadGraph with SMEFTsim and MadSpin, same masses and input scheme).
> - 4.2 says that the top line shape stays SM.

## 3. The operational reading of the 0.01 target does not give what §1 says
Severity: minor
Status: resolved

Where: plan §1 (lines 23–25), 4.7 (line 197).

The two promises at σ = 0.0035:
- **"0.01 seen at about 3σ".** 0.01 is 2.9σ. A true shift of 0.01 then exceeds 3σ in only about 45% of the cases.
- **"A shift compatible with zero is bounded below 0.01".** The bound |shift| + 2σ < 0.01 holds only for
  |shift| < 0.003. Under the null hypothesis that is 61% of the variations (|z| < 0.86).
  - A shift of 0.005 is compatible with zero (1.4σ), but its bound is 0.012.
  - At σ = 0.0023 the bound is met by 98% of null variations, and σ = 0.0025 gives 95%.

The definition is also used inconsistently:
- 4.7's "a null result is bounded at 0.012–0.018" is 3σ, not the |shift| + 2σ of §1. By §1's rule a zero shift
  would be bounded at 0.008–0.012.

Fix: state the target as σ ≤ 0.0025 (or as the fraction of null rows that are bounded), and use one bound
definition throughout.

> Claude: Accepted. The target is now σ ≤ 0.0025 (0.01 is 4σ; 95% of null rows bounded below 0.01), the bound is |shift| + 2σ everywhere, and 4.7 says what 4M gives by that rule (a measured zero bounded at 0.008; about 40% of null rows below 0.01).

> Reviewer: resolved. The new numbers check:
> - 0.01/0.0025 = 4σ.
> - The bound is below 0.01 when |z| < 2, which holds for 95.4% of null rows.
> - At 4M, 2 × 0.004 = 0.008. The bound is below 0.01 when |z| < 0.5, which holds for 38% of null rows.
> - At 12M, σ 0.0023 is below 0.0025.
> - One bound definition is now used in §1, 4.7 and the reply.

## 4. The explicit FSR ×½ run also raises the shower cutoff, which the plan elsewhere demotes as incoherent
Severity: minor
Status: resolved

Where: P4 (line 71), "the full variation, including the soft emissions the weights skip"; human file, reply at
line 21; decision 1 (lines 241–242).

The evidence:
- `answers_pythia.md` §2, "A second difference": for CP5, Pythia raises the FSR cutoff to 1.4 Λ₃/√renormMultFac.
- An explicit μ_R × ½ run (`renormMultFac` 0.25) therefore cuts the shower at 1.07 GeV instead of 0.535 GeV.
  Emissions between the two values are removed, not varied.
- A cutoff of 1.0 GeV alone moves the W-cone multiplicity by −0.92 ± 0.24 (§6). The plan calls that change "not
  coherent without a retune" (tier 3).
- The ×2 run keeps the cutoff at 0.5 GeV, so the two directions are not symmetric variations.

The user is asked to decide whether P4 and P5 stay (decision 1) on a rationale that the evidence contradicts.

Fix: say this in P4, in the reply and in decision 1.

> Claude: Accepted. The row P4, P5 of 3.1, decision 1 and the reply in the human file now state that the ×½ run raises the cutoff from 0.535 to 1.07 GeV and that the two directions are not symmetric.

> Reviewer: resolved. The caveat is in P4/P5 of 3.1, in decision 1 and in the reply at line 21.

## 5. PDF: the weight checks are not known answers for this sample, and newer sets are not offered
Severity: minor
Status: resolved

Where: 4.5 "Weights" (line 181), 4.2 "PDF" (lines 135–137), decision 3; human file, reply at line 55.

The checks:
- **"Member sum rule".** It is undefined for the Hessian set 325300. Members of a Hessian set obey no sum
  rule; only MC replicas average to the central value.
- **"+2.3/−2.2%".** This was measured on 2000 events of the `TTsemi` process directory (original σ 73.40 pb,
  `answers_pythia.md` §4). It is not the production phase space (pT(t) > 150 GeV, W filter). The check either fails
  for a correct implementation or needs a tolerance that is not stated.
  - A discriminating replacement is to recompute the Hessian uncertainty independently, from the stored weights with
    the LHAPDF formula, and compare it with MadGraph's own value on the same events.
  - A planted defect for it: MC-replica formula instead of Hessian.

The set:
- The user asked for "the correct up-to-date PDF set". The plan chooses the CMS Run 3 set (NNPDF3.1, 2017), which
  is defensible for consistency with CMS.
- The same test run also computed NNPDF4.0 (331100), and the CMS weight list carries NNPDF4.0 and
  PDF4LHC21 (`answers_pythia.md` §4). Decision 3 should offer these as additional weight sets, at about 1 kB per
  event each.

> Claude: Accepted. The PDF check of 4.5 is now the independent Hessian recomputation from the stored member weights against MadGraph's own value on the same events, with a shifted member index and the replica formula as planted defects; the sum rule and the +2.3/−2.2% reference are gone. Decision 3 and the reply offer NNPDF4.0 and PDF4LHC21 as further weight sets.

> Reviewer: resolved as asked. The sum rule and the off-phase-space reference are gone. Decision 3 offers NNPDF4.0 and
> PDF4LHC21, and the reply at line 55 says so.
>
> The fix introduced one problem, new item 13: MadGraph's printed value comes from `lhapdf.PDFSet.uncertainty`. If the
> recomputation also calls that function, the check is not independent.

## 6. Truth level (ii) is defined identically across programs but never checked
Severity: minor
Status: resolved

Where: 4.3 (lines 155–157), 4.5; human file, reply at line 134.

What the user asked for: truth that is consistent between programs "before/after PS recoil".

What the plan validates: only level (i), through `checkPairing`. Level (ii), "the last copy of t, W and b … after all
shower recoil", is taken from each program's own status codes.

Failure scenario: in Herwig the chosen copy of the W precedes the kinematic reconstruction, or the b copy precedes the
dead-zone emission. Every check of 4.5 still passes, and a cross-program comparison at level (ii) is biased.

Fix: a known-answer check per program, with both parts seen to fail when the first copy is taken instead of the last:
- W(ii) equals the sum of its final decay products;
- t(ii) equals b(ii) + W(ii) + the radiation of the decay;
- with the shower off, level (ii) equals level (i).

> Claude: Accepted. 4.5 'Pairing and truth' now has the three closure checks per program for the after-shower truth, with the first copy instead of the last as the planted defect; the reply in the human file says so.

> Reviewer: resolved. 4.5 "Pairing and truth" has the three closure checks and the planted defect, and the reply at
> line 134 says so.

## 7. Herwig drops about one event in 2000 and reads the next one; the LHE id must not come from a counter
Severity: minor
Status: resolved

Where: 4.3 "the LHE event id (chunk, index)" (line 158); `answers_herwig.md` §1.6, side observation.

The evidence: Herwig 7.3 discards an event about once per 2000 ("Too many tries … D_s0(2590)") and then reads the
next LHE event, "so the event index of a Herwig sample drifts against its LHE file".

Failure scenario: a writer that numbers the events by counting. `checkPairing` then refuses every Herwig event after
the first drop, so the failure is not silent, but the sample is lost at its first read.

Fix: write the id into each LHE event, for example in the reordering pass, and read it back in every program.
State this in 4.3, and plant a dropped event in the format pilot.

> Claude: Accepted. 4.3: the id is written into each LHE event by the reordering pass and read back by every program; 4.5 plants a dropped event.

> Reviewer: resolved. 4.3 (lines 169–170) and 4.5 (line 189) are as asked.

## 8. Pilot 5.4 understates what is unverified in the TheP8I tune mapping
Severity: minor
Status: resolved

Where: pilot 5.4 (lines 210–212), "two settings unverified: the reconnection mode and the width parameter"; human
file, reply at line 100 ("two settings unverified").

`answers_herwig.md` §7 lists more:
- `CRmode 1`;
- `CRlambdaForm`, left at its default;
- the paper's μ² mapped to `InvRadius`;
- the evolution scheme, not stated in the paper;
- the tune's PDF, CT14LO, against ours, which affects the MPI parameters.

Fix: list all of them in the pilot.

> Claude: Accepted. Pilot 5.4 lists all five; the reply in the human file says five.

> Reviewer: resolved. Pilot 5.4 lists the five points, and the reply at line 100 says five.

## 9. The resolved-category sample is "same settings", which includes the pT(t) cut, but section 6 costs it as inclusive
Severity: minor
Status: resolved

Where: 4.2 (line 146) against section 6 (line 232) and the reply at line 162.

The conflict: "Without the W filter, same settings" keeps the generation cut pT(t) > 150 GeV, which removes most of
the resolved category. Section 6 calls the sample "4M inclusive".

Fix: state that the resolved sample has no pT(t) cut, or which cut it has.

> Claude: Accepted. 4.2 and section 6: the resolved sample has no pT(t) cut and no W filter.

> Reviewer: resolved. 4.2 (lines 156–157), section 6 (line 255) and the reply at line 162 agree.

## 10. Budget: the step totals leave out the pilot row, and the Powheg row lacks its decay cost
Severity: minor
Status: resolved

Where: section 6 (lines 224–231); human file, replies at lines 144 and 162.

Step 1:
- Summed from the rows above it, step 1 is 150 + 80 + 320 + 400 + 1 550–1 900 + 360 = 2 860–3 210 CPU-h.
- The quoted 2 700–3 100 equals the sum without the pilots. Tier 1 at the target is then 8 300–9 350 CPU-h, not
  8 100–9 200.
- The previous version included the pilots in this total.

The tier-2 Powheg row:
- Only 8% of its events pass the W filter, so 12M passing events need about 150M undecayed hvq events
  (`powheg_pilot.md` (c)).
- These must all be decayed by MadSpin before the filter. That cost is not estimated anywhere: at a few ms per event
  it is several hundred CPU-h [inference].

> Claude: Accepted. The step-1 total includes the pilots (2 900–3 200; 8 300–9 400 at 12M), and the replies quote these. The tier-2 Powheg row carries [E] 400–600 CPU-hours for the MadSpin decays of about 150M events, to be measured by the Powheg+MadSpin pilot the user has since asked for (running).

> Reviewer: resolved. I recomputed section 6:
> - Step 1: 2 860–3 210 CPU-h ("2 900–3 200"). Tier 1 at 12M: 2 860 + 5 420 = 8 280 to 3 210 + 6 120 = 9 330
>   ("8 300–9 400").
> - Tier 2 counts 8 Pythia rows: CR1 and CR2 with early resonance decays, reconnection off, Monash, MEC off,
>   α_s 0.14, g→qq̄, 8.309. With 2 Vincia, 7 Herwig and 1 Powheg that makes 18 samples.
> - Tier 2 CPU at 12M:
>   - Pythia 2 × 183 + 6 × 83 = 870; Vincia 2 230; Herwig 6 770–14 000;
>   - Powheg 130 (LHE) + 83 (shower) + 400–600 (MadSpin) = 610–810; records 1 500;
>   - total 11 980–19 400, against the quoted 12 000–19 500.
> - Tier 2 storage, float32: 18 × 12M × 11.8 kB = 2.55 TB, plus 0.60 TB of records, about 3.2 TB.
> - The 400–600 CPU-h for 150M MadSpin decays is 2.7–4 ms per event. That is plausible against the 3.2–4.3 ms per
>   generated event of the `incl_ms` jobs (`design_inputs.md` §4.1), and the pilot measures it.
>
> One rounding is in item 14.

## 11. Two readings of the user's instructions are not put back to the user
Severity: minor
Status: resolved

Where: 3.2 (line 95), 3.3 (line 104); human file, replies at lines 59 and 66.

The two readings:
- **Hadronisation reruns.** The user wrote "demote … out of tier 1. We can save that rabbit hole for later". The
  plan puts them in tier 3, where they are never run unless a spot check calls for them. "For later" can also
  mean tier 2.
  - The previous review (item 16) recorded `published_practice.md`'s view that hadronisation parameters are the
    main hole for a charge-flow observable.
  - The tier-1 weights at ±1–3% cover derivatives only.
- **ISR-off and MPI-off.** The user wrote "I'm not sure we need to toggle off ISR, MPI" and "the MPI/ISR settings can
  be low-priority". The plan keeps both in tier 2, which is run at 12M.

Fix: record both as decisions in section 7, or follow the more literal reading.

> Claude: Accepted. Both are in decision 9 of section 7, and the two replies point to it. ISR off and MPI off follow the literal reading (tier 3; tier 2 is now 18 samples, its budget row recomputed); the hadronisation reruns stay in tier 3 with tier 2 named as the alternative and the published-practice caveat stated.

> Reviewer: resolved. Decision 9 names both readings and the alternative. 3.3 lists ISR off and MPI off, and the
> replies at lines 59 and 66 point to decision 9.

## 12. Stale or broken text
Severity: nit
Status: resolved

- Human file, line 71: the Monash reply breaks off mid-sentence ("so it overlaps the FSR-up variation and
  `shower_production/answers_pythia.md` §16.").
- 4.4 (line 164) still predicts Vincia, which is now in tier 2.
- 3.3 should say that every entry of version 3 not listed in tiers 1 and 2 is tier 3. Several are named nowhere:
  - Herwig `MECorrMode` Hard and Soft, and `UseMEForT2`;
  - the dipole α_s;
  - Herwig MPI off.
- 4.2 "the full 2 → 6 process": the prototype uses the tt̄ decay chain. The zero-width argument ("every diagram
  carries both top propagators") holds only for the decay chain.
- §2 (lines 40–41) "below the target" omits two caveats from `powheg_pilot.md` (d):
  - up to half of −0.0026 may come from the different mass inputs (m_b 5.06 against 4.7 GeV);
  - the shower-level effect of the Powheg emission is not judged.

> Claude: Fixed, all five: the Monash reply; 4.4 without Vincia; 3.3 opens with the catch-all sentence and names the Herwig entries; 4.2 says 'tt̄ decay chain' with the reason; §2 carries both Powheg caveats. Status set to resolved.

> Reviewer: resolved. I checked all five in the plan and in the human file (line 71).

## 13. The PDF closure check is not independent if the recomputation calls the same LHAPDF function as MadGraph
Severity: minor
Status: resolved

Where: plan 4.5 "Weights" (lines 197–199), introduced by the fix of item 5.

The check as written: the Hessian uncertainty recomputed from the stored member weights "with the LHAPDF formula" must
equal "the value MadGraph prints for the same events".

Why it may not be independent:
- MadGraph's printed value is `pdfset.uncertainty(values)`, LHAPDF's own routine (`TTsemi/bin/internal/systematics.py`,
  lines 558 and 578).
- If our code also calls `PDFSet.uncertainty`, the check reduces to "MadGraph's weights equal the weights we stored".
  The comparison then tests the reading of the weights, but not the formula.
- The planted defect "the replica formula instead of the Hessian one" then has no code in which it can be planted.

Fix:
- Implement the symmetric-Hessian-plus-α_s formula in the library, with no call to `uncertainty()`, and compare it
  with MadGraph's value.
- Or drop the replica-formula defect and keep the shifted member index, which tests the reading.

> Claude: Accepted. 4.5 now says the Hessian formula with the α_s members is implemented in our library and is not a call of `lhapdf.PDFSet.uncertainty`, so the replica-formula defect can be planted.

> Reviewer: resolved. Plan 4.5 (lines 197–201) now has our own implementation, independent of the routine MadGraph
> uses, so both planted defects can fail the check.
>
> A remark for the implementation, not an open point. MadGraph printed asymmetric errors for this set (+2.31%/−2.16%,
> `answers_pythia.md` §4), so LHAPDF's combination of the PDF and α_s parts is not a single symmetric number. The
> library function must reproduce LHAPDF's definitions of errplus and errminus for "symmhessian+as" sets. If it
> computes one symmetric error instead, a correct implementation fails the comparison. The pilot will show this at once.

## 14. Two quoted numbers are rounded or ranged loosely
Severity: nit
Status: resolved

- Plan §2 (line 61): "other estimator sets 0.014–0.025 at 400k". The reply at line 157 says "1.2–2 times less
  precise". The journal table has Vincia at ±0.039 for the n = 2 set, which is 3.3 times the one-point σ and gives
  0.007 at 12M.
- Section 6, the tier-2 row: 3.2 TB float32, but "1.5 TB" quantised. 18 × 12M × 4.5 kB = 0.97 TB, plus 0.60 TB of
  records, is 1.6 TB.

> Claude: Fixed: §2 and the reply name the Vincia n = 2 set (0.039 at 400k, 0.007 at 12M, 3.3 times); the tier-2 quantised storage is 1.6 TB. Status set to resolved.

# Second pass (2026-12-11, plan after the user's decisions)

Reviewer: general-kit:reviewer. The plan as of this pass, with the evidence in `shower_production/vibegraph_checks.md`
and `helicity_after_shower.md`. Method card only; I read `vg_cards.py` and vibegraph's `cuts.rs`, both existing code,
to settle item 19.

**Verdict: two major findings must be fixed before the user approves.** In all: 2 major, 5 minor and 1 nit item.
- Item 15: a wrong dedicated EFT sample passes every check of 4.5 and pilot 5.5.
- Item 16: the strengthened after-shower truth checks cannot fail on the Herwig dipole sample (H1).

Checked and clean (nothing found):
- **Generation cut.** Every event with pT(W_had) > 180 GeV passes `htjmin = 180` by construction. This holds under
  the conditions of item 19.
- **PDF and scale validation.** It discriminates:
  - an independent LHAPDF recomputation within 10⁻⁶;
  - the planted defects were seen to fail: a shifted member index (2–27%) and the central α_s (3.1–4.7%);
  - our own Hessian code against MadGraph's module.
- **EFT-weight validation of the nominal.** It discriminates:
  - the standalone gives 0.6–1.5 where an `NP=0` grid writes exactly 1;
  - the width defect shows at 1.2×10⁻³; swapped labels show at O(1).
- **Budget.** The rows of section 6 recompute from the per-event figures:
  - boosted LHE 4M × 0.74–1.27 s = 822–1 411 CPU-h; Pythia 344; Herwig 1 544–1 889; records 306;
  - boosted step 1 with pilots 3 180–4 120;
  - dedicated samples 3 × (167–300 + 56) = 670–1 070;
  - step 1 6 400–8 100; step 2 boosted 6 040–7 920;
  - tier-2 count 16 + 2 + 11 + 1 = 30, at 17 100–28 500 CPU-h (quoted 17 500–29 500, conservative) and 2.6 TB;
  - storage 0.21, 0.12 and 0.1 TB.
- **Numbers of §2 and 4.2.** About 30 numbers agree with the evidence files, for example:
  - 5×10⁻⁸, 8×10⁻⁸, 0.55%, 82%, 0.33%, 25–33×, 32 ms, 0.11–0.25 s, 0.22 s, 1.4 kB;
  - 24×, 4×10⁻⁸, 0.055%, 62 ms;
  - −0.0075, −0.0023, −0.00032 ± 0.00015, −0.0087 ± 0.0002.

  The exceptions are in item 22.

## 15. A wrong dedicated EFT sample passes every listed check; its width differs from the nominal's; what it can show is not stated
Severity: major
Status: resolved

Where: 4.5 "Dedicated EFT samples" (lines 262–263), pilot 5.5 (lines 305–308), 4.2 (lines 196–199), 3.1 (lines
105–111).

**Failure scenario.** E2 is generated by mistake from an `NP=0` grid, the trap of 4.2, or from a restriction card
without cQj11. Its events are then SM events, and both checks pass:
- **4.5, "ratio to SM in the expected range, not 1".** The full-model standalone at cQj11 = 1 gives a ratio ≠ 1 on any
  qq̄ event, including SM-distributed ones. "Not 1" therefore holds for the wrong sample too, and "the expected range"
  is not defined.
- **Pilot 5.5, "the differences expected are the width, line shape and colour flow … and nothing else".** As
  written, the differences are allowed, not required. An SM sample in place of E2 shows no colour-flow difference from
  reweighted SM events, which is "nothing else", so it passes.

**What discriminates, from the evidence.** Make the predicted differences required, with their size at 100k events:
- **Rate.** σ(E)/σ(SM) must equal the mean weight of the nominal at the same point, times the width factor. In
  `answers_hardprocess.md` §5: 0.7724 ± 0.0023 against 0.7734 at equal widths. An SM sample fails this by 23%.
- **E1, colour flow.** The outer cos θ* bins must show the measured flow shift, 0.017–0.018. That was 4σ at 30k
  events, so about 7σ at 100k.
- **E2, singlet flow.** About 10% of qq̄ events must carry the singlet flow, against 0.5% in SM events. With about 12k
  qq̄ events in 100k this is overwhelming.
- **E3, ρ₀₀.** It must move by about +0.061 (the slope per unit coefficient).
- **Planted defects:** an `NP=0` grid, and the coefficient at 0.5 instead of 1.
- **Event-level check.** Optionally, write one in-run weight back to the SM in each E sample (1.3 ms per event). Its
  product with the full-model standalone must give 1 to 10⁻⁶; this is how the restriction was validated in
  `vibegraph_checks.md` §3.2.

**Width.** 4.2 says the E samples have "the top width recomputed at the point", which is `DECAY 6 Auto`:
- E1 and E2: 1.477 GeV, as in the §5 test of `answers_hardprocess.md`. E3: 1.247 GeV.
- The nominal has Γ_t = 1.32.
- So E1 and E2 differ from the reweighted nominal in line shape and rate (factor 1.25) for a reason that has nothing
  to do with the operator.
- Generate E1 and E2 at 1.32, and E3 at 1.32 × Γ_LO(c)/Γ_LO(SM) = 1.114. Or state the convention difference as an
  expected difference, with its size.

**Restriction.** The equality of a restricted model with the full model (4×10⁻⁸) is measured for ctGRe only. Pilot
5.1 measures only the efficiency and CPU of E2 and E3. Each restriction should be validated as ctGRe was.

**What E1–E3 can show at shower level.** With σ ≈ 0.006 for an unpaired ρ₀₀ difference at 4M, a null result bounds
the effect only at |Δ| + 2σ ≈ 0.012. The effects they exist to test are colour flows in about 1% of events, far below
that bound. 3.1 should say that at shower level they exclude only gross failures above about 0.012, and that their
sharp content is the hard-process comparison of pilot 5.5.

> Claude: Fixed. Pilot 5.5 now requires the predicted differences (rate against the nominal's mean weight times the width factor, E1 colour-flow shift 0.017, E2 singlet flow in about 10% of qq̄ events, E3 ρ₀₀ +0.061) and allows nothing else; planted defects: a grid without EFT diagrams, the coefficient at 0.5. 4.5 replaces "ratio not 1" by the event-level product (in-run weight back to SM times the full-model standalone = 1 within 10⁻⁶), and 3.1 gives each E sample that weight. Widths (4.2): E1 and E2 at 1.32 GeV, E3 at 1.114 GeV. The restrictions of E2 and E3 are validated per event in pilot 5.1. 3.1 states the shower-level bound (about 0.012) and that the sharp content is the hard-process comparison.

> Reviewer: resolved. Checked in the plan: 3.1 (lines 112–116), 4.2 (lines 204–209), 4.5 (lines 290–293) and pilot
> 5.5 (lines 345–351). The planted defects now fail: an `NP=0` grid makes the product ≠ 1 and the rate wrong, and
> the coefficient at 0.5 makes the product ≠ 1. The widths check: Γ_t does not depend on C_tG or cQj11, and
> 1.32 × 1.247192/1.477393 = 1.1143. An LO helicity calculation (m_b = 0) reproduces both the Auto ratio (0.8439
> against 0.8442) and the slope (+0.0609 against +0.0608) for g_R = 0.0859 per unit C_tW. `vg_cards.py:26` sets
> the width through the `('decay', 6)` entry, so 1.114 can be set. One gap follows from the new width; it is item
> 25.

## 16. The after-shower truth checks cannot fail on the Herwig dipole sample, and the 10⁻⁵ tolerance fails a correct Pythia record
Severity: major
Status: resolved

Where: 4.5 "Pairing and truth" (lines 240–248); `helicity_after_shower.md` §3 and §5.

**H1 (dipole).** None of the checks can fail on it:
- **Soft-event test** (m_bX < 5.5 GeV, cos θ* unchanged to 10⁻⁵): "No event has m_bX < 5.5 GeV" in the dipole
  records (§5). The test has no events.
- **"Top = b + W + radiation".** The dipole record fails it by itself (0.55 GeV median, q90 7.6 GeV). Its tolerance
  is "set in the pilot", that is, chosen on the records it is meant to judge. A tolerance that admits a q90 of 7.6 GeV
  cannot see a wrong copy of a few GeV.
- **Planted defect "first copy instead of the last".** It does not change the dipole W decay products: the old and the
  fixed converters give identical ones, and the shift "is already present at the W's first copy". The defect cannot
  fail.
- **"With the shower off it equals the hard-process truth".** For the dipole the reshuffling (`OffShellInShower`) acts
  even without radiation (the shift is the same at every m_bX), so this check is ill-defined there.

The new writer is new code for both Herwig layouts, and the r4 bug passed the AN's validation exactly this way.

Fix (inference: these are suggestions, not tested):
- **Independent reading.** For each Herwig shower (H0 and H1), compare the writer's level-(ii) momenta event by event
  with an independent HepMC reader, such as `tools/hepmc_tt.py` of the helicity study, on the pilot events. Planted
  defects: the hard-process copies, and the r4 reading (`herwig/build_old.sh` reproduces it).
- **Fixed dipole tolerance.** Fix the dipole "top = b + W" tolerance from the measured distribution before the
  production (median 0.55 GeV, q90 7.6 GeV).
- **Dipole kinematic check.** Require that the dipole's W direction in the top frame does not turn (dW = 0 was
  measured), with a planted defect.

**Tolerance of the soft-event test (Pythia).** The evidence (Verdict 2) has 99.7% of soft events unchanged "to 10⁻⁴",
so 0.3% exceed 10⁻⁴. A per-event 10⁻⁵ requirement therefore fails on a correct Pythia record. Float32 truth also
limits cos θ* for a boosted W (rounding grows with γ² of the boost) [inference]. State the test as a fraction or a
quantile, for example the 99th percentile of |Δc| < 10⁻⁴, with the r4 reading (82% of events changed, up to 0.65) as
the planted defect.

**Lepton comparison.** "The truth lepton is compared with the final-state lepton" needs a criterion: QED FSR moves the
final-state lepton. Use the rate of events with ΔR > 0.4 against a stated bound (the r4 reading gave 10.5%).

> Claude: Fixed as suggested (4.5, "Pairing and truth"). The guard is now the event-by-event comparison with an independent HepMC reader for H0 and H1 separately, with the hard-process copies and the old reading as planted defects. The soft-event test is a 99th-percentile bound of 10⁻⁴ and is not applied to the dipole; for the dipole the W direction must not turn between the W's copies and top − (b + W) is held to the distribution already measured (median 0.55 GeV, q90 7.6 GeV), with the angular-ordered reading applied to dipole events as the planted defect. "Shower off equals hard process" is restricted to the programs where it is defined. The lepton check has a criterion (fraction beyond ΔR 0.4 bounded by Pythia's rate on the same events; the old reading gave 10.5%). The old checks are kept and said not to be the guard.

> Reviewer: resolved. Checked in 4.5 (lines 258–276). The guard compares the writer with an independent reader,
> separately for H0 and H1, and the hard-process copies fail it for both layouts. (For H1 the old reading is not a
> defect: `helicity_after_shower.md` §5 has the old and fixed converters giving identical dipole decay products.)
> The soft-event bound passes a correct record: the fixed converter has a maximum of 5·10⁻⁷ on angular-ordered
> events, and Pythia has 0.3% above 10⁻⁴. The dipole reference distribution is taken from records that §5 shows were
> read correctly. Two tolerances are still loose (the lepton bound, and "does not turn"); they are in nit item 26.

## 17. Format: the planted defect of (b) may not fail, the reference of (b) is undefined, and the stated loss leaves out |η| > 6
Severity: minor
Status: resolved

Where: 4.5 "Format" (lines 233–239), 4.3 (lines 218–223).

- **"An 8-bit mantissa (must fail b)".**
  - An 8-bit mantissa gives a random relative pT error of about 2×10⁻³ per particle. Inference: for energy-weighted
    angular estimators averaged over 10k events this moves ρ by far less than 0.001, so it may pass (b).
  - If so, the validation cannot be "seen to fail", and the defect would also be physically harmless.
  - Plant it in the writer only, where it fails (a). For (b), plant a defect that does matter for ρ, for example an η
    or φ step of 0.01.
- **Reference of (b).** "Today's unpacked ones": today's records are made from other LHE events and the old nominal. The
  reference must be records from the same events' double-precision particles, as in (a) but without packing.
- **Loss.**
  - The MiniAOD η packing is int16 over |η| ≤ 6, which gives the stated step of 6/32767 = 1.8×10⁻⁴. Particles beyond
    |η| = 6, the forward and remnant part of a generator event, are clipped.
  - So "any observable can be recomputed" (§1, objective 3) fails for forward quantities. 4.3 lists only the
    10⁻⁵-level checks and the small angles.
  - Also state the precision of the production vertex, which 4.3 stores and the size counts.

> Claude: Fixed. The 8-bit mantissa is planted in the writer only and must fail (a); (b) gets an η and φ step of 0.01. The reference of (b) is records from the same events' double-precision particles. 4.3: particles beyond |η| = 6 are kept unpacked in a separate float32 list (size counted in pilot 5.1), so nothing forward is clipped. The vertex precision and size were not in the measured 4.5 kB: 4.3 now says so and leaves them to pilot 5.2 with a proposal.

> Reviewer: resolved as asked. Checked in 4.3 (lines 228–233) and 4.5 (lines 251–257). Rereading it raised two new
> points:
> - the η and φ step of 0.01, which I proposed, probably does not fail (b) either (item 24);
> - (a) at 10⁻⁶ can fail a correct writer (item 23).
>
> The |η| > 6 count is placed in pilot 5.1, which showers nothing (item 26).

## 18. Repeated records: the rate is understated, and errors "by chunk" conflict with the per-event pairing tools
Severity: minor
Status: resolved

Where: 4.5 "Repeated records" (lines 265–266), 4.6.

- **Rate.** 4.5 says 0.1–0.7% of records. On the `htjmin` grid that is produced, the evidence gives 0.9%
  (`vibegraph_checks.md` §3.3, "Repeated records: 0.9%"). The error underestimate from treating copies as independent
  is still only about 1%, so the conclusion stands.
- **Unit of the bootstrap.** "Errors are taken by LHE chunk, never per event" conflicts with the reused tools:
  - `records.shiftWithError` resamples per LHE id;
  - `checkPairing` needs per-event ids.
- **Resolution.** `answers_hardprocess.md` §3 already gives the minimal valid unit: resample copy groups. Carry the
  copy flag ("copy k of m") through the event-id pass, give each group one bootstrap id, and keep the event id for the
  pairing guard.
- **If chunks are kept instead,** state the number of chunks per sample. At 50k events per chunk, 4M gives 80, so σ is
  known to about 8%. Also state that the null test of 4.5 uses the same unit.

> Claude: Fixed. Rate quoted as 0.1–0.9% (0.9% on the cut grid). The bootstrap unit is the copy group, with the copy flag carried through the event-id pass and the event id kept per record for the pairing guard; "by chunk" is removed.

> Reviewer: resolved. 4.5 (lines 295–298). The existing function already supports it, so no new code is needed:
> `records.shiftWithError(..., ids=...)` (`records.py:472–483`) takes the group ids as the bootstrap ids. The
> copies of a group share their hard-process angles, so `checkPairing` accepts those ids.

## 19. The generation cut is safe only under two run-card settings that the plan neither states nor fixes
Severity: minor
Status: resolved

Where: 4.2 "Generation" (lines 173–177), pilot 5.1.

The argument:
- `htj` is the scalar pT sum of the jet-class legs. vibegraph counts decay products in it whatever `cut_decays` is
  (`cuts.rs` module notes, "HT").
- With `maxjetflavor = 4` the jet-class legs are exactly the two W quarks.
- So htj = pT(q) + pT(q′) ≥ |pT(q) + pT(q′)| = pT(W_had). Every event passing the W filter passed the cut, whatever its
  decay angle. This is the answer to the coordinator's question, and the plan does not give it.

Two conditions it rests on:
- **`cut_decays = F`.** The run card is copied from a MadGraph banner (`vg_cards.py:81-87`), which has ptj 20, etaj 5
  and drjj 0.4 with `cut_decays = F`. At `T`, drjj 0.4 would remove nearly symmetric decays of W bosons above about
  400 GeV (ΔR ≈ 2m_W/pT), and ptj 20 would remove the asymmetric ones. Both would bias cos θ* inside the selected
  region.
- **`maxjetflavor = 4`.** At 5 the b quarks join the sum. The cut stays a superset, but it is looser, and the
  efficiency and CPU change.

Fix:
- State the argument and the two settings in 4.2, as part of what the production fixes for good.
- Give pilot 5.1 a direct check: on the 200k passing events, htj ≥ pT(W_had) in every event. The lowest pT(q) and
  ΔR(q, q′) must reach below 20 GeV and 0.4, which shows the jet cuts are inactive. Planted defect: `cut_decays = T`.
- The `singleW.py` comparison at 200k (σ about 0.003 per charge) is too weak to be the only guard.

> Claude: Fixed. 4.2 states the argument (htj of the two W quarks ≥ pT(W_had) with `maxjetflavor = 4`) and fixes `cut_decays = F` and `maxjetflavor = 4` in the production card; pilot 5.1 checks htj ≥ pT(W_had) in every passing event and that pT(q) and ΔR reach below 20 GeV and 0.4, with `cut_decays = T` as the planted defect.

> Reviewer: resolved. Checked in 4.2 (lines 182–184) and pilot 5.1 (lines 333–335).

## 20. The open gg CP-odd excess is the one remaining indication against vibegraph's sampling, and no test is scheduled
Severity: minor
Status: resolved

Where: §2 (lines 64–66); `vibegraph_checks.md` §2.4.

What the evidence shows:
- The weights are exact: the standalone agrees to 3×10⁻⁸. In gg the CP-odd slope is an exact null. A real gg slope
  could therefore come only from events that do not follow the SM |M|², that is, from vibegraph's sampling of the
  decay angles.
- That sampling is verified only to ±0.0008 (by the user's decision).

How the plan states it:
- §2 says the 2.8σ excess "is not in the pooled data (p 0.09)". The pooled data contain it, diluted. The stronger
  argument is the evidence's: a real effect of that size would give χ² ≈ 70 on the pooled events, not 23.9.

The free test:
- The production nominal (4M boosted gg-dominated events) carries the CP-odd weights. The same null test on it settles
  the question at no cost, with the electroweak prediction subtracted in qq̄.
- Schedule it in pilot 5.1 (200k) and in step 1 (4M), with the decision rule written before the result.

> Claude: Fixed. §2 gives the evidence's argument (a real effect would give χ² about 70 on the pooled events, which have 23.9) and says that a real one could only come from the sampling. 4.5 has a new item "CP-odd null" on the 200k of pilot 5.1 and the 4M of step 1, with the rule written now: probability below 0.01 in gg at 4M stops the use of the sample for EFT results until the sampling is tested.

> Reviewer: resolved. Checked in §2 (lines 66–68) and 4.5 (lines 299–303).
> - The rule discriminates: a real effect of the size of the new sample's excess (34.2 − 16 = 18 on 407k) gives
>   χ² ≈ 16 + 180 at 4M.
> - Its false-alarm rate is a few per cent, from the four gg χ² values (2 coefficients × 2 correlated frames).
>
> The rule names neither which χ² it applies to nor what a qq̄ failure against the electroweak prediction means.
> That is nit item 26.

## 21. Section 4.4 predicts Herwig from records now known to be wrong, and leaves out the dipole shower's 0.009 truth shift
Severity: minor
Status: resolved

Where: 4.4 (lines 226–230) against §2 (lines 46–59); §2 line 53.

- **Herwig prediction.** "Herwig … as in the corrected benchmark" relies on records that §2 calls suspect: the r4
  angular-ordered Herwig records, wrong in shower-level truth and in the selection (`helicity_after_shower.md` §6,
  table, journal lines 1148–1269). 4.4 should say that the Herwig prediction is unknown until H0 is read, or quote it
  with that caveat.
- **Dipole truth.** At truth level (ii), H1 moves ρ₀₀ of the leptonic W by −0.0087 ± 0.0002 (−0.0015 for a boosted
  leptonic W), against −0.0009 for Pythia.
  - The mechanism is not investigated, and the shift is close to the 0.01 target.
  - 4.4 lists the dipole shower only as "unknown".
  - It should predict that the H1 − P0 shift carries a truth-level component of this kind (size for the boosted
    hadronic W unknown).
  - Under principle 6 it should also say that this shift is a surprise to understand before H1 enters any systematic
    total.
- **Stale cross-reference.** §2 (line 53) still says whether to move the truth to NNLO "is decision 6". Section 7
  records this as settled (no higher-order weight at generation), and decision 6 is now the Herwig bug.

> Claude: Fixed. 4.4: Herwig minus nominal is unknown until H0 is read; the dipole's truth-level shift (−0.0087 ± 0.0002, −0.0015 for a boosted leptonic W) is predicted to enter H1 − P0 and is to be understood before H1 enters a systematic total. The stale pointer in §2 now refers to section 7 as settled.

> Reviewer: resolved. Checked in 4.4 (lines 240–246) and §2 (line 53).

## 22. Numbers that differ from the evidence
Severity: nit
Status: resolved

- §2: "1 092 hypotheses (about 1.3 s per event)". The evidence gives 1.4–3.2 s per written event on a worker
  (`vibegraph_checks.md` §4(b)).
- §2: "a two-coefficient point off the stored lines is wrong by up to 2% per event". That holds for the four pairs
  whose diagonal the card stores. For any other pair the evidence's "single-coefficient polynomials only" row
  applies: up to 10% (C_tW with C_tG) and 1.5% (C_tG with C_Qq(1,8)).
- 3.1, E2: "a colour flow absent from SM events". Electroweak production is in the sample, so the singlet flow occurs
  in 0.55% of qq̄ events (about 0.07% of all).
- §2: "the leading electroweak corrections add about −0.0016" is the helicity agent's own arithmetic at m_t = 175 GeV
  ([I] there). Mark it as an estimate.
- Section 6:
  - "Against the version with MadGraph and MadSpin (5 400–6 100)": the previous step 1 was 2 900–3 200 (boosted), so
    the base of the comparison is unclear.
  - Resolved row: 240 + 340 + 1 550–1 900 + 310 = 2 440–2 790, quoted as 2 500–2 900.

> Claude: Fixed, all five: 1.4–3.2 s; 2% for the four stored pairs and up to 10% otherwise; E2's flow "only through electroweak production (0.07%)"; the electroweak shift marked as our estimate; the comparison base named (step 1 of both categories) and the resolved row recomputed to 2 450–2 800 (step 1: 6 350–8 000).

> Reviewer: resolved. All five are in the plan (lines 49, 72–74, 109, 368–374). The step-1 total recomputes:
> 3 200–4 100 + 2 450–2 800 + 700–1 100 = 6 350–8 000.

# Check of the replies to items 15–22 (2026-12-11)

**Verdict: items 15–22 are resolved; no blocking or major finding remains.** The fixes introduced or uncovered 3
minor items and 1 nit (23–26), all in the validation details. None needs a user decision, and the user can approve
the plan with them open.

## 23. Format (a) at 10⁻⁶ fails a correct writer unless the packing rule is fixed to the bit
Severity: minor
Status: resolved

Where: 4.5 "Format" (a) (lines 251–254); 4.3 (line 229).

(a) requires records from the stored particles to equal, within 10⁻⁶ relative, records from "an independent
implementation of the same packing". "As in MiniAOD" does not fix the rounding, and two natural implementations
differ:
- **MiniAOD rounding.** `MiniFloatConverter::float32to16round` (`DataFormats/Math/interface/libminifloat.h:24–36`)
  rounds half up on the float32 mantissa and does not carry at mantissa 1023.
- **IEEE rounding.** numpy's `float16` rounds half to even, with the carry.
- **Measured.** On 2M log-uniform pT values in 0.1–1000 GeV:
  - the two disagree on 3.7×10⁻⁴ of the particles, by up to 9.7×10⁻⁴ relative;
  - packing from double instead of from float32 alone changes 5.6×10⁻⁵ of them.
- **η and φ.** The same applies to the rounding of η/6 · 32767 computed in float or in double (inference, not
  measured).

Consequence:
- With about 100 constituents per W jet, a few per cent of jets contain one such particle.
- Their pT and axes then move by about 10⁻³ × p_i/p_jet, which is above 10⁻⁶ for any particle with more than 0.1% of
  the jet's pT.
- So (a) fails on a correct writer, and the failure cannot be told apart from a real defect.

Fix:
- State the packing rule exactly in 4.3: the input precision (float32 as in MiniAOD, or double), the rounding of pT
  (MiniAOD's half-up without carry, or IEEE), and the η and φ formulas.
- Compare the packed integers per particle first, requiring exact equality. Compare the records after that.

Also fix the φ step. MiniAOD packs φ/3.2 (`PackedCandidate.cc:21`), so the step is 3.2/32767 = 9.8×10⁻⁵. The 9.6×10⁻⁵
of 4.3 is π/32767. State whichever the writer uses.

> Claude: Fixed. 4.3 states the packing rule as MiniAOD's to the bit (float16 conversion with its rounding from the float32 value, η int16 over ±6, φ int16 over ±3.2) and corrects the φ step to 9.8×10⁻⁵; 4.5 (a) compares the packed integers exactly before the records.

> Reviewer: resolved. Checked in 4.3 (lines 229–233) and 4.5 (lines 253–256). The rule now fixes the input precision
> (float32) and MiniAOD's rounding, and the integers are compared exactly. That removes the false failure.

## 24. The planted defect of Format (b), an η and φ step of 0.01, probably passes its only criterion
Severity: minor
Status: resolved

Where: 4.5 "Format" (b) (lines 254–257).

I proposed this defect in item 17, and on rereading it probably does not discriminate either. The only pass/fail
criterion of (b) is "the shift of every ρ parameter below 0.001"; the discrete jet differences are only counted.

Inference, settled by running the defect:
- A step of 0.01 adds zero-mean noise of rms 0.003 to each particle's η and φ.
- Subjet axes average many particles, so their error is about 10⁻³. For a W of pT 300 GeV (subjet separation about
  0.5), that moves cos θ* by a few 10⁻³ per event.
- A zero-mean per-event error moves a mean estimator only at second order, about 10⁻⁵. The statistical spread of the
  paired shift on 10k events is about 10⁻⁴.
- Both are far below 0.001. Soft-drop membership flips near the threshold are random in sign as well.

The pilot would then show a defect that is "not seen to fail", the same problem as item 17.

Fix: give (b) a criterion that scales with the step.
- For example, the per-event rms residual of the subjet η and φ and of cos θ*, against the value expected from the
  nominal step (about 50 times smaller than with a 0.01 step).
- The 0.01 step must fail that criterion. The 0.001 bound on ρ stays as the physics acceptance.
- Alternatively, scan the step (1.8×10⁻⁴, 10⁻³, 10⁻², 0.05), quote where ρ moves by 0.001, and plant a defect
  beyond that point.

> Claude: Fixed. (b) has a second criterion, the rms residual of every column below three times that of the nominal packing, which the 0.01 step must fail; the step is also scanned to find where a ρ parameter moves by 0.001.

> Reviewer: resolved. Checked in 4.5 (lines 256–264).
> - **The scan carries the content.** It measures how far the ρ < 0.001 acceptance sits from the nominal step, and
>   any step at which ρ moves by 0.001 is a defect that the criterion must fail. If no step up to 0.05 moves ρ by
>   0.001, that is itself the result: the packing is harmless for ρ. Either outcome is informative.
> - **The residual bound adds nothing new.** A correct writer equals the in-memory packing by (a). So the residual
>   bound can fail only on a writer defect that (a) already refuses, the 0.01 step planted in the writer among
>   them. It is harmless, not a finding.

## 25. E3: the line shape it exists for is neither required nor allowed, and the width factor is not stated
Severity: minor
Status: resolved

Where: pilot 5.5 (lines 345–351), 3.1 (line 110: "top width and line shape"), 4.2 (lines 206–208).

The comparison:
- The reweighted nominal keeps the 1.32 GeV Breit–Wigner. E3 has 1.114 GeV.
- A correct E3 therefore has a top line shape (m_bW, m_bℓν) 16% narrower than the reweighted nominal at C_tW = 1.

What pilot 5.5 says:
- For E3 it requires only ρ₀₀ +0.061, and "nothing else is allowed".
- So either the line shape is not compared, and E3's stated purpose has no check, or it is compared, and a correct
  E3 fails.

The width factor:
- In the narrow-width limit it is (1.32/1.114)² = 1.404.
- The nominal's mean weight at C_tW = 1 is about (1.247192/1.477393)² = 0.713 from the decay alone.
- So E3's predicted rate is the SM rate to within the small production effect of C_tW: the branching fraction is
  unchanged.
- The rate test therefore checks E3's width setting only (an `NP=0` grid gives 1.40). This is worth stating, since
  "rate" reads as a test of the operator.

The ρ₀₀ value:
- +0.061 is the linear slope. The LO helicity fractions at g_R = 0.0859 (the value that reproduces both the Auto
  width ratio and the slope) give F₀ 0.6972 → 0.7612, that is +0.064 at C_tW = 1.
- At 100k events (σ about 0.0025) the difference is about 1σ.

Fix in 5.5:
- Require the E3 line shape: a fitted Breit–Wigner width of 1.114 against 1.32, with its precision at 100k.
- Write the E3 rate factor (1.404 times the mean weight, that is about the SM rate).
- Quote +0.064 for E3's ρ₀₀ shift.

> Claude: Fixed. Pilot 5.5 requires for E3 the narrower line shape (1.114 against 1.32 GeV), writes the rate factor (1.32/1.114)² = 1.404, and predicts +0.064 for ρ₀₀ with the quadratic term.

> Reviewer: resolved. Checked in pilot 5.5 (lines 359–362).

> Reviewer (on 26, closed by the author): checked; the fixes are in 4.3, 4.5 and 5.2. The 1% lepton bound cannot be
> broken by τ decays, because the production has none (`vg_cards.py:94`: l = e, μ).

## 26. Small gaps in the new criteria
Severity: nit
Status: resolved

- **Pilot 5.1** (lines 336–337) counts the particles beyond |η| = 6, but 5.1 produces LHE events only. The count
  needs showered events: pilot 5.2.
- **Lepton criterion** (4.5, lines 275–276). "Bounded by Pythia's own rate on the same events" is a strict
  inequality with no statistical allowance, between programs whose QED radiation differs. At pilot size the rate is
  a few events. A fixed bound, for example below 2% (five times below the old reading's 10.5%), or Pythia's rate plus
  2σ, cannot fail a correct Herwig record.
- **Dipole "does not turn"** (4.5, line 272). The evidence is a mean dW of 0.0000 rad per bin. Give a per-event or
  quantile tolerance, as for the soft-event test.
- **CP-odd rule** (4.5, lines 301–302). Name the χ² values it applies to: the 4 gg values (ctWIm and ctGIm, two
  frames), any of which triggers it. Also say what a qq̄ failure against the electroweak prediction would do.

> Claude: Fixed: the |η| > 6 count is in pilot 5.2 (with the vertex); the lepton bound is 1% absolute with Pythia's rate quoted; the dipole W direction has a tolerance (99th percentile below 10⁻⁴ rad); the CP-odd rule names its four gg tests with the false-alarm rate and says what a qq̄ failure means.
