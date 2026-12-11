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
