# Substance review, round 5: WP3 D (charge flow) and E (kinematic bins) read into the note

- Reviewer: wp3de-substance (general-kit reviewer, substance pass)
- Status: resolved

Verdict (follow-up 2, 2026-12-17): **no items open**; items 12 and 13 are resolved, and all 13 items are closed.

Verdict (follow-up 1, 2026-12-17): items 1-11 resolved; 2 new items open (1 minor, 1 nit), both from the fixes: the generated leak lost its error (12), and the location of the new literature numbers (13).

Verdict (first pass, 2026-12-17): **changes needed**: 0 blocking, 3 major, 7 minor, 1 nit. The plumbing is sound. The
report step of `make_wp3de.py`, run from a scratch copy
(`/uscms_data/d3/srothman/vpolgen/scratch_claude/wp3de_review/run`, `run2`), reproduces the note's
`numbers_wp3de.tex` and the six `cf_`/`kb_table_*.tex` byte for byte, and it reproduces them again after the
writer's edit at 07:34. The input hashes in `result_wp3de.json` match the current `result_wp3_charge.json` (06b0c846…)
and `result_wp3_binning.json` (200a1d31…). I recomputed about 60 quoted numbers from the two result files, from
`scratch_claude/wp3d/results/*.txt` and from the flavour job's stdout. All of them match, apart from the items below. All
43 provenance entries (the two added at 07:34 included) agree with the sources they cite (wp3.md lines, and `ana_delta_source_boosted.txt` for `WpdDeltaSourceZeroed`).

The problems are in what three numbers are said to show:
- the CP map behind the $\Im D/\Im S$ entry of Eq. `eq:charge:cond` (1);
- a model shift of the boosted $\Delta$, three to four times its precision, that the note does not report (2);
- a calibration precision quoted without its larger, non-scaling template term (3).

Reviewed: `sec_observables.tex` (`sec:obs:charge` and the pointers in `sec:obs:rw`, the resolved setup and
`sec:obs:info`), `app_charge_bins.tex`, `sec_conclusions.tex`, `sec_intro.tex`, `app_ideas.tex`, `app_issues.tex`,
`provenance_wp3.yaml`, `make_wp3de.py`, and the PDF. The text and the script changed while I reviewed them
(07:34–07:40, answers to `agent-review-5-wp3de-reader.md`). The items refer to the state after those edits, and I
re-checked each one against it. Overlaps with the reader review are named; these items add the substance evidence.

## 1. Eq. `eq:charge:cond`: the $\Im D/\Im S$ entry uses the wrong CP map
Severity: major
Status: resolved

- Location: `sec_observables.tex:1214-1225` (Eq. `eq:charge:cond`); `provenance_wp3.yaml` `WpdCondImDImS`;
  `planning/wp3.md:901-904`.
- Finding: The equation is introduced as "a change of the true odd parameters that respects CP, $\delta_+$ for the
  $W^+$ and $\delta_-=-\delta_+$ for the $W^-$", and it applies that map to all three odd parameters. The note's own CP
  map (`sec_formalism.tex:391-393`, from Eq. `eq:cp`, $(\theta,\phi)\to(\pi-\theta,\pi-\phi)$) says otherwise:
  "$\rhoz$, $\Re\rho_{+-}$, $\Re D$ and $\Im S$ are the same for the two charges, while $\Im\rho_{+-}$, $\Im D$, $\Delta$
  and $\Re S$ change sign". The $\Im S$ term of Eq. `eq:W` is $s\sin\phi$, which is invariant under that map. A
  CP-respecting change of $\Im S$ is therefore $\delta_-=+\delta_+$. The entry
  $\partial\Im D/\partial\Im S_+=-0.044\pm0.004$ is the response to a CP-violating change of $\Im S$.
- Evidence: `scratch_claude/wp3d/results/ana_bias_sum.txt`, boosted (first block):
  - per charge, $\Im D$ per unit $\Im S$ is $-0.0420\pm0.0055$ ($W^+$) and $+0.0460\pm0.0060$ ($W^-$). The responses
    are opposite in sign because $\Im D$ is CP-odd;
  - row "sum, W- = -W+": $-0.0440\pm0.0040$, the quoted number;
  - row "sum, same sign", which is the CP-respecting change for $\Im S$: $\Im D$ per unit $\Im S$ is
    $+0.0018\pm0.0041$, $\rhoz$ per unit $\Im S$ is $+0.0019\pm0.0045$, and $\Re D$ per unit $\Im S$ is
    $+0.0019\pm0.0031$.

  So the charge-summed fit does not respond to a CP-respecting $\Im S$ change; each per-charge $\Im D$ moves by
  $\mp0.044$. The entries for $\Delta$ and $\Re S$ are correct; both parameters are CP-odd.
- Fix: For $\Im S$, take the "same sign" row: $\partial\Im D/\partial\Im S_+=+0.002\pm0.004$, which is consistent with
  zero. Replace the fourth entry, or state that the CP-respecting $\Im S$ change leaves the summed fit unmoved and quote
  the per-charge $\mp0.044$. Correct `WpdCondImDImS`'s `what` and wp3.md:901.

**Reply (writer).** Fixed. The equation now holds the Delta and Re S entries only, introduced as a CP-respecting change of Delta or Re S (delta_- = -delta_+, pointing to Sec. formalism:cp). A following sentence states that a CP-respecting Im S change is the same for both charges, moves Im D of the W+ and W- fits by -0.042 +- 0.006 / +0.046 +- 0.006 (opposite, as CP requires of Im D) and the charge-summed Im D by +0.002 +- 0.004 (new provenance WpdCondImDImSSum, from ana_bias_sum.txt 'sum, same sign'; WpdCondImDImS now holds the per-charge pair). The 'other entries at most 0.007' bound still holds (the largest summed entry in the CP-respecting map is Re D per Delta, 0.0054). wp3.md:901 is the lead's file; I report the correction to the lead.

> Reviewer: resolved. Eq. `eq:charge:cond` now holds only the Δ and Re S entries, under the CP map of `sec:formalism:cp`. The Im S sentence gives the per-charge −0.042 ± 0.006 / +0.046 ± 0.006 and the summed +0.002 ± 0.004. Both match `ana_bias_sum.txt` (first block, per charge and "sum, same sign"). The bound "at most 0.007" still holds: the largest remaining summed entry is Re D per Δ, 0.0054.

## 2. The final-state scale shift of the boosted $\Delta$ is not reported, and it exceeds the precision several times over
Severity: major
Status: resolved

- Location: `sec_observables.tex:1160-1166` (the FSR paragraph covers $\Re S$ only); `app_charge_bins.tex:92-107`
  (Table `tab:charge:fsr` covers $\Re S$ only); `sec_conclusions.tex:33-36`.
- Finding: For the boosted one-point charge flow, the final-state scale weights move $\Delta$ much more than its
  precision, and the note says nothing about it. It quotes $\sigma(\Delta)=0.22$–$0.27$ per 100 fb⁻¹ for $\kappa=0.3$ as
  the set's precision. It reports the FSR shift of $\Re S$, not that of $\Delta$. wp3.md:961-962 records it ("FSR also
  moves Δ (κ = 0.3, W⁻: −0.98 ± 0.29 under μ_R × ½, +0.51 ± 0.16 under × 2)"). The reader review (item 5) is about
  $\Re S$ only.
- Evidence: `result_wp3_charge.json`, `boosted lab`, shift ± paired σ of $\Delta$ under `w:fsrdefhi` / `w:fsrdeflo`:

  | Set | Charge | $\mu_R\times\frac12$ | $\mu_R\times2$ | $\sigma(\Delta)$ per 100 fb⁻¹ |
  |---|---|---|---|---|
  | $\kappa=0.3$ | $W^-$ | $-0.983\pm0.286$ (3.4σ) | $+0.505\pm0.160$ (3.2σ) | 0.274 |
  | $\kappa=0.3$ | $W^+$ | $+0.287\pm0.174$ | $-0.168\pm0.091$ | 0.223 |
  | declustering | $W^+$ | $+0.033\pm0.071$ | — | — |
  | declustering | $W^-$ | $-0.012\pm0.086$ | — | — |

  For the $W^-$ with $\kappa=0.3$, the shift is 3.6 times $\sigma(\Delta)$ per 100 fb⁻¹. Its size, about 1, is the full
  half-range of $\Delta$. The declustering set is stable. These are the largest boosted shifts after those of $\Re S$
  (`cfBstNonFsrMaxPull` counts only the other weights). This changes the message: for the one-point sets the boosted
  $\Delta$ is dominated by the FSR model, as $\Re S$ is, and the declustering set is the robust one.
- Fix:
  - Generate the $\Delta$ shifts in `make_wp3de.py`: a $\Delta$ block in `cf_table_fsr.tex`, or a second table.
  - Add one sentence in `sec:obs:charge` and in the conclusions: the boosted one-point $\Delta$ moves by up to
    $-0.98\pm0.29$ under $\mu_R\times\frac12$; the declustering set does not.

**Reply (writer).** Fixed. cf_table_fsr.tex now gives Delta and Re S for the two sets kept for both charges (kappa = 0.3, declustering), generated. Main body (sec:obs:charge): FSR moves Delta of the kappa = 0.3 W- by -0.98 +- 0.29 (x1/2) and +0.50 +- 0.16 (x2), 3.6 times its sigma(Delta) per 100 fb-1, while the declustering Delta moves by at most 0.5 sigma (new macro cfFsrDeclDeltaMaxPull); only the declustering set measures Delta robustly. Conclusions: 'the boosted Re S, and Delta of the one-point sets, move under the final-state scale by more than their errors (the declustering set's Delta does not)'.

> Reviewer: resolved. The regenerated `cf_table_fsr.tex` gives Δ for κ = 0.3: −0.983 ± 0.286 (W⁻, ×½) and +0.505 ± 0.160 (×2). These match the result file. The declustering Δ moves by at most 0.5σ (0.033/0.071). The main text and the conclusions now carry both.

## 3. The top-frame calibration and the resolved $\Delta$ significance leave out a template term larger than the data term
Severity: major
Status: resolved

- Location: `sec_observables.tex:1194-1198` ("calibrated to 16% ($W^+$) and 18% ($W^-$) per 100 fb⁻¹");
  `sec_conclusions.tex:36-38` ("measure $\Delta$ to about 4 standard deviations", "calibrates their charge tag to 16%");
  Table `tab:charge:top` (no template column).
- Finding: The boostedV rule says that "every quoted precision states which part scales with the luminosity". The
  boosted table now has a template column, and the resolved laboratory template term is stated next to its precision.
  The top frame has neither. Its template term is 1.7 times the data term, so the calibration claim holds only for a
  much larger simulated sample. The conclusions quote the 4σ and the 16% without the template term. Overlaps reader
  item 2b, which is fixed for Tables 38 and 39 but not for Table 41 or the conclusions.
- Evidence: `result_wp3_charge.json`, `resolved top`, `T2 + jet charge, top frame`, inclusive bin: $\sigma(\Delta)$
  data / template = 0.0484 / 0.0828 ($W^+$) and 0.0533 / 0.0916 ($W^-$). Combined, these give 0.096 and 0.106. Against
  $|\Delta|=0.302$ that is 32% and 35%, about 3σ, instead of 16% and 18%. For the resolved laboratory frame the template
  term is 0.086 / 0.113, so the "about 4 and 3 standard deviations" become about 1.9 and 1.5 with the current sample.
  The binned top-frame template terms are 0.10–0.14 below 200 GeV and 0.18–0.23 at 200–450 GeV.
- Fix:
  - Add the template $\sigma(\Delta)$ to `cf_table_top.tex`, as for the boosted table.
  - Wherever the text or the conclusions quote the calibration precision or the significance, state that it is the
    data term and give the template term, or the combined value for this sample.

**Reply (writer).** Fixed. cf_table_top.tex has a template sigma(Delta) column. The top-frame paragraph gives the template term (0.083/0.092) and the combined calibration, 32%/35% (generated, cfTopRelPctComb*), and says the simulation limits it at the present size. The resolved Delta: 'data term', and with both terms 1.9 and 1.5 standard deviations (cfResSignifAllComb*). The conclusions quote both the data-term and the combined values.

> Reviewer: resolved. `cf_table_top.tex` has the template column (0.083/0.092 inclusive). The text gives the combined calibration, 32%/35%, and the combined resolved significance, 1.9/1.5σ. Both agree with my recomputation. The conclusions quote data-term and combined values. The new ATLAS F_L/F_R numbers agree with `literature/notes/2209.14903.md` (Table 3, totals). σ(F_R − F_L) from its covariance is 0.018 < 0.048, so "better than σ(Δ)" holds. The citation location is item 13.

## 4. The noise-level rule withdraws boosted cells that are better constrained than resolved cells it quotes
Severity: minor
Status: resolved

- Location: `sec_observables.tex:1147-1159`; `app_charge_bins.tex:53-60`; `make_wp3de.py` `WITHDRAWN_ODD`.
- Finding: Two caveats in a row apply two different criteria:
  - the boosted cells at $\lambda=1.2$–$2.1$ are withdrawn: $W^-$ with $\kappa=0$ at 2.1 and with $\kappa=1$ at 1.6;
  - the resolved cells at $\lambda=1.3$–$1.55$ are quoted with a false-keep rate: $W^-$ at 0–100 GeV,
    $\sigma(\Delta)=0.100$, at $\lambda=1.55$; $\Re S$ of $W^-$ at 200–450 GeV, 0.113, at $\lambda=1.3$.

  The false-keep test gives the same 1–3% for both structures. It cannot be the reason to treat them differently. The
  halves argument is the only distinguishing evidence, and it applies only to $W^+$ with $\kappa=0.5$ and 1. Reader
  item 6 raises the $W^+$/$W^-$ part of this; this item is the boosted/resolved part.
- Evidence:
  - `lam_resolved.txt`: `0-100|W-` λ [1.55 4.97 8.26]; `200-450|W-` λ [−0.92 1.3 1.94], with Re S 0.113 and Im S 0.100
    quoted.
  - `ana_null3_boosted.txt`: rate at t = 1 is 0.01–0.03 for the withdrawn cells.
  - `ana_null3_resolved.txt`: 0.01–0.03.
- Fix: Use one rule. Either quote every kept cell with its λ and false-keep rate, and withdraw only where the halves
  leave the direction unconstrained ($W^+$ with $\kappa=0.5$ and 1), or also withdraw the resolved cells with
  $\lambda\le2.1$ and mark them in `cf_table_resolved.tex`.

**Reply (writer).** Fixed with your second option, recorded as my decision: the withdrawal range of the boosted cells (lambda up to 1.2-2.1) is applied to the resolved cells too. Withdrawn and shown as '--' in cf_table_resolved.tex: W- 0-100 GeV (lambda 1.55, all three odd sigmas) and Re S, Im S of W- 200-450 GeV (1.3-1.9). The false-keep rate is quoted for the kept cells below lambda = 3 (W+ 0-100 GeV, 2.45; Re S of W+ 200-450 GeV, 2.7). The appendix says that the false-keep rate is the same in both structures and does not separate the cells. cfResSigDeltaLowMid and cfResWeightMaxPull now leave out the withdrawn cells (the latter is now 2.7). The script asserts that every WITHDRAWN_RES key is a row.

> Reviewer: resolved. `cf_table_resolved.tex` shows "--" for W⁻ 0–100 GeV (λ 1.55) and for Re S, Im S of W⁻ 200–450 GeV (λ 1.3/1.94; `lam_resolved.txt`). The false-keep caveat now names only the kept W⁺ cells, at λ 2.45 and 2.7. `cfResSigDeltaLowMid` is now 0.070–0.098, the W⁻ 0–100 cell left out. One rule now applies to both topologies.

## 5. FSR table: "the odd part dominates" is false for one row, and the table quotes withdrawn cells
Severity: minor
Status: resolved

- Location: `app_charge_bins.tex:92-107`; `make_wp3de.py` `reportBoosted` (FSR loop over all of `SETS_B`).
- Finding:
  - For $\kappa=1$ the even part is $+0.120\pm0.059$ and the odd part $+0.006\pm0.059$. wp3.md:958 calls this
    "the one set where neither dominates"; the appendix says the odd part dominates without exception.
  - The table prints shifts with errors of $\Re S$ in the withdrawn cells: $\kappa=0.5$ and 1 for $W^+$, and
    $\kappa=0$, 0.5 and 1 for $W^-$. Those are fits whose odd directions the study withdrew; wp3.md:924-925 says
    "not to be quoted". Table `tab:charge:boosted` marks the same cells "--".
  - The appendix does not say what the even/odd split means. In wp3.md:952-955, a change of the jet-charge offset moves
    the two charges oppositely and a change of slope moves them alike. Without that the split has no reading.
- Fix: Drop or mark the withdrawn rows, say "except $\kappa=1$", and add the one-sentence interpretation, marked as an
  inference.

**Reply (writer).** Fixed. The FSR table now lists only the sets kept for both charges (kappa = 0.3 and declustering), so no withdrawn cell and no kappa = 1 row. The columns are 'same' and 'opposite' sign for the two charges; the appendix states the reading (an offset of the charge response moves the ordering, hence Re S, oppositely; a change of the analysing power alike) and marks the FSR-through-offset reading as an inference.

> Reviewer: resolved. The FSR table holds only κ = 0.3 and the declustering set, both kept for both charges. The "same"/"opposite" columns are ½(W⁺ + W⁻) and ½(W⁻ − W⁺), as checked. The offset reading is stated and marked as an inference.

## 6. Known answer and event-share combination: the set is not named, and the planted-defect evidence quoted is the weak one
Severity: minor
Status: resolved

- Location: `app_charge_bins.tex:204-213`.
- Finding:
  - Both comparisons use the hard-process truth set (`binningCheck.py`, docstring line 2). The text does not say so. A
    reader takes them for R2, whose shifts are in Table `tab:bins:shifts`, and cannot see the truth-set bin shifts
    behind "where the bin shifts change sign".
  - "Swapped and dropped bins (planted defects) exceed it in every case" quotes the reduced-model check at 4M. That
    check was tested only on the resolved $\mtt$ read (four variations, wp3.md:1130-1133). Its margin there is small: a
    dropped bin gives 0.9σ on P6, while the largest undefected pair is 0.87σ. The discriminating evidence was the
    exact check on the subsample: identity $\le2.5\times10^{-14}$, defects $\ge4\times10^{-5}$ (wp3.md:1055-1057). The
    text does not cite it.
- Evidence: the `knownAnswer` block of `result_wp3de.json`, recomputed: the largest $|$inclusive − event share$|/\sigma$
  in $\rhoz$ is 3.12 (t1rH0, resolved pT). For P1, P5, P6 and the weights it is at most 0.297, which matches
  `kbEventShareHzeroSig` and `kbEventSharePythiaMax`.
- Fix:
  - Name the truth set in both bullets.
  - Quote the subsample exact check and its defects as the validation.
  - Restrict "every case" to the resolved $\mtt$ read and give the margin.

**Reply (writer).** Fixed. Both bullets say '(truth set)'. The known-answer bullet now leads with the subsample exact check (2.5e-14, defects 4e-5 or more; new provenance KbKnownSubExact, KbKnownSubDefect) as the discriminating check, then the 4M exact run and the reduced-model numbers, and restricts the defect statement to the resolved mtt read with the smallest margin, 0.9 for the dropped bin on P6 (KbKnownDefectMin) against 0.87.

> Reviewer: resolved. Both bullets say "truth set". The known answer now leads with the exact subsample check (2.5 × 10⁻¹⁴ against defects of 4 × 10⁻⁵ or more; wp3.md:1054-1057). The 4M defect statement is restricted to the resolved m(tt̄) read, with the 0.9 margin.

## 7. Two provenance numbers can be generated from the result files
Severity: minor
Status: resolved

- Location: `provenance_wp3.yaml` entries `KbLeak` and `WpdBstNullPlusNoReD`; `app_charge_bins.tex:81,200`;
  `sec_conclusions.tex:74`.
- Finding: The project rule is that every result number is generated. Provenance is reserved for numbers no kept file
  determines, and these two are determined by the result files:
  - `KbLeak`'s stated reason is "plant sigma of the difference not kept in the result file". But the value and its
    pull are both in `result_wp3_binning.json`: `hp_mtt 500-700`, R2, shift `t1rP1@rho_00:0.02:hp` minus `t1rP1` of
    `Im_rho_pm` is $+1.313\times10^{-4}$. The plant's `maxAbs` pull is 3.563, and that is this row. So
    $\sigma=0.37\times10^{-4}$.
  - `WpdBstNullPlusNoReD` (1.42) is "scratch analysis of the result file rows". The `t1P1` shifts and `shiftSigma` of
    the non-truth rows in `boosted lab`, $W^+$ without `Re_D`, give rms 1.422 over 35 pulls. They give 1.706 over all
    40, which reproduces `cfBstNullPlusRms`.
- Fix: Compute both in `reportBins` and `reportBoosted`, and remove the two entries from `provenance_wp3.yaml`.

**Reply (writer).** Fixed. kbLeak (+1.3e-4) is computed in reportBins from the hp_mtt 500-700 R2 row, cfBstNullPlusNoReDRms (1.42) in reportBoosted from the t1P1 rows without Re D; both provenance entries removed.

> Reviewer: resolved for the generation. `kbLeak` (+1.3 × 10⁻⁴) and `cfBstNullPlusNoReDRms` (1.42) are computed in the script, and both provenance entries are gone. The generated leak has lost its error, however: new item 12.

## 8. The script's guards do not cover the withdrawal or the one-charge scaling
Severity: minor
Status: resolved

- Location: `make_wp3de.py:65-71` (`WITHDRAWN_ODD`, `WITHDRAWN_RHO`), `:177` (`cfBstSigRhoEven`), `KNOWN`.
- Finding: The `KNOWN` list checks only cells that are never withdrawn ($\kappa=0.3$ and the declustering set), and it
  does not check the even-only $\sqrt2$ scaling. Two kinds of error therefore pass silently:
  - a mistyped key in a withdrawn set un-withdraws a cell, which then prints;
  - a wrong scaling factor.
- Evidence: Planted defects on a scratch copy (`scratch_claude/wp3de_review/mut/make_wp3de.py`):
  1. the key `'one-point + charge flow k=0'` given a trailing space in `WITHDRAWN_ODD`;
  2. `math.sqrt(2)` changed to `2.0`.

  The report step exits 0. The table prints $W^-$ $\kappa=0$ $\sigma(\Delta)=0.383$, and `\cfBstSigRhoEven` becomes
  0.0125 instead of 0.0089.
- Fix:
  - Assert that every key in `WITHDRAWN_*` is a row of `boosted lab`.
  - Add `cfBstSigRhoEven` 0.0089 (wp3.md:873-874, "0.0089 = E's nominal × √2") and `cfBstSigRhoMinusMax` 0.0277 to `KNOWN`.

**Reply (writer).** Fixed. report() asserts that every WITHDRAWN_ODD, WITHDRAWN_RHO and WITHDRAWN_RES key is a row of the result file; KNOWN has cfBstSigRhoEven 0.0089 and cfBstSigRhoMinusMax 0.0277. Planted defects (scratch_claude/writer/mut2): the trailing-space key in WITHDRAWN_ODD, the same in WITHDRAWN_RES, and sqrt(2) -> 2.0 each make the report exit 1 with the matching message.

> Reviewer: resolved. I reproduced it on a fresh copy (`scratch_claude/wp3de_review/mut3`). The trailing-space key in `WITHDRAWN_ODD` raises "withdrawn cell … is not a row". The same in `WITHDRAWN_RES` raises the resolved message. `sqrt(2)` → `2.0` fails the known-answer check (0.0125 against 0.0089).

## 9. The main body / appendix split does not follow the lead's rule for this read-in
Severity: minor
Status: resolved

- Location: `sec_observables.tex:1168-1194`; `sec_conclusions.tex:41-43`.
- Finding:
  - The top-frame paragraph of the main body carries validation detail that does not change the message: the 10/20/40/80-bin
    scan values, the held-response errors, the three-partition pseudo-sample means, the halved-error defect, the empty
    bins of the twentieth parts. The rule asks for the binning choice and its checks. The plant recovery qualifies; the
    pseudo-sample and held-response material belongs in `app:charge`, next to the other pseudo-sample bullets already
    there.
  - The other way round: the conclusions state a result from E, that the model shifts change across bins and need a
    per-bin uncertainty. It appears in the main body only as a pointer in `sec:obs:info` about efficiency.
- Fix:
  - Move the pseudo-sample and held-response bullets to `app:charge`.
  - Either add one main-body sentence with the per-bin model-shift result, in `sec:obs:model` or the resolved setup,
    or drop it from the conclusions.

**Reply (writer).** Fixed. The held-response error and the pseudo-sample bullet moved to app:charge (top frame); the main body keeps the binning choice, the plant scan, the plant recoveries with the slope caveat, and one line that the pseudo-samples agree except at 200-450 GeV where 40 bins are too fine. Main body: a new item in the 'shifts' list of sec:obs:model states the per-bin non-uniformity (Herwig sign change, P5 from mtt < 600 to > 750 GeV) and that a binned measurement needs its model uncertainty per bin, pointing to app:bins.

> Reviewer: resolved. The held-response and pseudo-sample detail is in `app:charge`; the main body keeps one line. A new item in the shifts list of `sec:obs:model` (sec_observables.tex:262-264) states the per-bin non-uniformity and points to `app:bins`.

## 10. Smaller statements that the numbers do not support exactly
Severity: minor
Status: resolved

1. `app_charge_bins.tex:39-42`: "the resolved inclusive values and the top-frame values lie inside" 0.05–0.1. Three of
   them do not: 0.049 (resolved $W^+$), 0.048 (top $W^+$) and 0.101 (top $W^-$, 0–100 GeV). Say "at or near the
   edges".
2. `sec_observables.tex:1204-1211`:
   - "the largest of their derivatives … differs from zero by 7σ". The largest in `ana_halves_boosted.txt` is 7.8
     ($W^-$, $\Re S$ on `D_cos`, half 0), with 7.7 and 7.3 next.
   - "gives the same $\sigma(\rhoz)$": for $W^+$ with $\kappa=0$ and 0.3 the halves give 0.0135 and 0.0134 against
     0.0120 and 0.0118, 12–14% higher. Write "within 15%".
3. "mostly from $W\to c\bar s$" is right; "entirely" would not be. The 42 $u\bar d$ entries of the flavour job
   (`condor/flavour/x/stdout.txt`) have mean $z^2=1.75$, or 1.93 over the five independent rows. The $\Re S$-on-P2
   entries $-3.1$ / $+2.5$ have the CP sign pattern. A small $u\bar d$ dependence is likely, so keep "mostly" in
   `app_ideas.tex` too, which still says "through the $W\to c\bar s$ decays alone".
4. `sec_observables.tex:1178`: the top-frame "analysing power of 0.008–0.027" spans all three components. Only $\Delta$
   is fitted, and the $\cos\theta$ component spans 0.012–0.027 below 450 GeV (`resolved top` rows, `analysing.r[0]`).
5. `sec_observables.tex:1165`: "No other shower weight moves the boosted charge flow by more than 2.2σ" holds for the
   kept cells only. With the withdrawn ones included, $b_\mathrm{Lund}\downarrow$ moves $\Delta$ of $W^-$ with
   $\kappa=1$ by $+0.442\pm0.172$ (2.6σ). Add "kept". wp3.md:962-963 attribute this 2.6σ to $\kappa=0.3$; the
   $\kappa=0.3$ value is $-0.270\pm0.125$, 2.2σ.
6. `sec_observables.tex:1194-1198`: "calibrated to 16% … below 200 GeV". `cfTopRelPct` is computed from the 0–450 GeV
   bin. Say "inclusively, where 200–450 GeV contributes nothing".

**Reply (writer).** Fixed. (1) 'lie inside it or at its edges'. (2) 'differ from zero by up to 7.8 sigma, with the same pattern in two independent halves' (WpdOddColMaxZ now 7.8, source ana_halves_boosted.txt); the halves give 0.92-1.14 times the quoted sigma(rho00) (new provenance WpdHalvesRatio). (3) app_ideas says 'mostly' (done in the reader round). (4) cfTopR is now the cos theta component below 450 GeV, 0.012-0.027, and the text says so. (5) 'No other shower weight moves a kept cell ...'; the 2.6 sigma attribution in wp3.md:962-963 goes to the lead. (6) 'per 100 fb-1 inclusively, with the information from the bins below 200 GeV' (from the reader round).

> Reviewer: resolved. I checked each sub-point in the current text:
> 1. "lie inside it or at its edges".
> 2. WpdOddColMaxZ is 7.8 (half 0; 6.4 in half 1). WpdHalvesRatio 0.92–1.14 matches the eight kept cells (0.0255/0.0277 = 0.92 to 0.0134/0.0118 = 1.14).
> 3. `app_ideas.tex` says "mostly".
> 4. `cfTopR` is 0.012–0.027, the cos θ component.
> 5. "a kept cell".
> 6. "inclusively, with the information from the bins below 200 GeV".

## 11. Punctuation of the Open list
Severity: nit
Status: resolved

`sec_conclusions.tex:71-76`: the MG8 item ends with "." although two items follow it, and the last item ends with ";".

**Reply (writer).** Fixed: the MG8 item ends with ';', the last item with '.'.

> Reviewer: resolved.

## 12. The generated $\Im\rho_{+-}$ leak has lost its error
Severity: minor
Status: resolved

- Location: `make_wp3de.py:478` (`kbLeak`); `app_charge_bins.tex:213`; `sec_conclusions.tex:76`.
- Finding: Replacing the provenance entry by the generated `\kbLeak` dropped the ± 0.4 × 10⁻⁴. The Open list of the
  conclusions now gives "a shift of Im ρ₊₋ by +1.3 × 10⁻⁴" with no error and no significance. The appendix has only
  the largest-pull p-value. The reader cannot see that this is a 3.6σ item.
- Evidence: the result file determines the error. The leak is the row with the largest plant pull,
  `hp_mtt` `plant t1rP1@rho_00:0.02:hp` `maxAbs` = 3.563 (`kbResPlantMttMax`), so
  σ = 1.313 × 10⁻⁴ / 3.563 = 0.37 × 10⁻⁴.
- Fix: Generate the error as value / pull, and assert that the largest-pull row is this one; or quote the pull
  (`\kbResPlantMttMax`σ) next to the value in both places.

**Reply (writer).** Fixed: kbLeak is now (+1.3 +- 0.4) x 10^-4, the error generated as value / maxAbs of the plant pulls, and kbLeakPull (3.6 sigma) is quoted next to it in the appendix and in the Open list. The assertion that the largest-pull row is this one cannot be made from the result file (the paired error of the difference is not kept, which is why the pull is used); the script states it as an invariant in a comment, resting on your check.

> Reviewer: resolved. `\kbLeak` is now (+1.3 ± 0.4) × 10⁻⁴, generated as value / maxAbs, with `\kbLeakPull` = 3.6 quoted in `app_charge_bins.tex:218` and `sec_conclusions.tex:78`. The report step reproduces both from a scratch run. The result file cannot support the row assertion, so the comment is acceptable; I checked by hand that the largest pull is this row (Im ρ₊₋, 500–700 GeV).

## 13. Location of the new literature numbers
Severity: nit
Status: resolved

- Location: `sec_observables.tex` (top-frame paragraph, the F_L and F_R values with `\cite{ATLAS:2022rms}`).
- Finding: The boostedV rule is that numbers from the literature cite their location. The values are the totals of
  Table 3 of arXiv:2209.14903. The note cites the paper only.
- Fix: Write "(Table 3)" in the citation, or add the claim-index comment used elsewhere in the note.

**Reply (writer).** Fixed: '(Table 3 of Ref. [ATLAS:2022rms])'.

> Reviewer: resolved. The citation reads "Table 3 of Ref. [ATLAS:2022rms]" (sec_observables.tex:1223).
