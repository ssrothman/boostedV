# Design check: Powheg hvq own-decay offsets, method card of `planning/shower_production/powheg_decay_cause.md`

Reviewer: powheg-decay-design-reviewer (card and the hvq r3987 sources only; nothing built or run).

**Verdict:** the card reads the algorithm correctly. One major item: the reweighting by max(1, rat/B) is not an
exact correction for D. Four smaller items.

Source reading confirmed (no finding):
- At fixed virtualities and production, the acceptance is ∝ |M|². In `ttdec.f:264`, rat = res/(xboundb·resmnr).
  xboundb depends only on the virtualities (253-262), and resmnr only on the stored on-shell production `pps`
  (60-105).
- Both the virtualities and the angles are resampled at each trial: `goto 1` (270) returns to 116, ahead of
  `twvirts` (143) and `decaytop` (204-205).
- `cfac` (637-651) does not depend on the current angles, so its clip cannot bias the angles at fixed virtualities.
- min(r,B)·max(1,r/B) = r holds pointwise.
- I found no other source of an angle bias when the bound is correct:
  - `rn3vec` is uniform (9156-9174).
  - The boosts in `decaytop` are right (750-775).
  - The q̄g crossing applies both C and P (706-718).
  - `truemasses` keeps the directions in the W frame (445-461).
  - `lhfm_reshuffle` scales the momenta along their own directions, and `lhfm_reboost` boosts the W daughters along
    the W direction (`reshufflemoms.f:291-325, 358-400`). This leaves the helicity angles unchanged, so C4 can be
    closed by source reading.

## 1. Reweighting by max(1, rat/B) corrects the decays only: it reweights the production, which biases D
Severity: major
Status: closed (see Replies)

Card, C1 (the "reweighted bound-8 events" estimate and the planted defect "reweighting by max(1, rat/2) must bring
that sample back to the B_h result").

Failure scenario: `ttdecay` never rejects a production event. It loops until one decay is accepted (`ttdec.f:116`,
`268-271`). For a production P, the accepted density is therefore

p_B(v,Ω|P) = g(v)·min(rat,B) / Z_B(P), with Z_B(P) = ∫ g·min(rat,B).

The weight max(1, rat/B) turns this into g·rat/Z_B(P) = p_∞(v,Ω|P) · Z_∞(P)/Z_B(P). The decays at fixed production
are then exact, but each production event carries the extra factor Z_∞/Z_B = 1/(1 − clipped fraction at P). This
factor varies with P (with m_tt̄ and with the channel), and D depends on the production. Consequences:
- At bound 2 the clipping is heavy. A correct reweighting would then fail the planted-defect comparison of D with
  B_h.
- At bound 8, D gets a bias of unknown size.

ρ − LO is not affected, because the LO reference at the event's masses does not depend on the production. The
bound-8 and B_h samples themselves have the same production distribution.

Fix, either of:
- (a) Divide each event's weight by a per-event estimate of Z_∞/Z_B. Take K extra trial draws (v, Ω) at the same
  production, without acceptance (they come from g × flat), and set w = max(1, rat_acc/B) · Σ min(rat_i,B) / Σ
  rat_i. The instrumented `ttdecay` can do this.
- (b) Use the reweighting for ρ only, and take D from the B_h sample.

## 2. Power of the tests not stated for ρ₀₀ and the on-shell comparisons
Severity: minor
Status: closed (see Replies)

Card, *Statistics*; C2 and C3.

ρ₀₀:
- Scaling the pilot's ±0.0003 at 9.5M to 2M gives ±0.00065 per sample and ±0.0009 for a difference of two samples.
- The −0.0019 offset therefore separates bound 8 from B_h at about 2σ only, which the card's own rule calls neither
  agreement nor a detection.

On-shell selection: the Breit–Wigner fractions within 3 GeV are (2/π)·atan(3/(Γ/2)) ≈ 0.86 for t (Γ = 1.32) and
0.79 for W (Γ = 2.09), so both sides keep ≈ 0.46.
- On-shell ρ_wrong: ±0.00032 per sample. The +0.0014 offset in C3's planted defect shows at ≈ 4σ, which is adequate.
- On-shell D: ±0.0018 per sample. The on-shell dilution is not quoted. If it equals the inclusive −0.0100, the
  difference of two samples has ≈ 4σ; if it is smaller, the C3 test of D has no power.

D error: ±0.0012 is the unweighted √(3/N). With signed weights it grows by 1/(1−2f_neg), and the reweighted sample of
item 1 adds variance on top.

Fix: quote the expected significance per test, ρ₀₀ and the on-shell rows included. Then either raise N or state that
ρ₀₀ is not a criterion.

## 3. No check that the instrumented build reproduces the stock build, and that the bound read is the bound used
Severity: minor
Status: closed (see Replies)

Card, C1 test ("bound read from the card").

Failure scenario: the bound is hard-coded today (`data boundnorm/8d0/`, `ttdec.f:29`). `powheginput` returns −1d6
for a missing optional key (the same pattern as `ttdec.f:47`). A wrongly read bound that is ≤ 0 makes
`boundnorm*random().gt.rat` always false (268), so every first trial is accepted and the decays come out flat in
angle. A typo in the key would therefore produce garbage rather than a "high bound".

Required checks:
- The bound-8 instrumented sample reproduces the pilot's offsets (+0.0024 ± 0.0002 in ρ_wrong, the D dilution)
  within errors.
- Each run logs the bound it used.
- For each run, the clipped weight fraction is measured from that sample's own rat column and the counter
  "topdecay upper bound violations" (265-266). This is needed for B_h in particular, because the bound-8 tail above
  8 is sampled only with weight 8/rat.

## 4. D reference (MadSpin) has no known-answer check of its own
Severity: minor
Status: closed (see Replies)

Card, *Definition* ("own decays − MadSpin for D") and C1/C3 ("D at B_h against MadSpin").

Failure scenario: MadSpin also unweights against an estimated maximum weight (Artoisenet et al., JHEP 03 (2013)
015). Its off-shell and Breit–Wigner treatment differs from `twvirts`, which truncates t* to [m_W, √2 m_t] at
`ttdec.f:624, 627`. Suppose MadSpin's own clipping, or its different line shape, shifts its D. Then "B_h agrees with
MadSpin" can fail when Powheg at B_h is right, or pass when both are equally wrong.

Fix: record MadSpin's overweight count for the reference sample, and compare D on shell, where the line shapes
matter least (already in C3).

## 5. `cfac` also depends on the previous trial (no effect on the angles)
Severity: nit
Status: closed (see Replies)

`ttdec.f:181-185` overwrites `pup` with the rescaled momenta of each trial. `pdfcorr` reads `pup(4,k)` (521), so from
the second trial on, the PDF ratio is taken relative to the previous trial's x rather than the original one. Its
scale uses `pup(2,5)**2+pup(3,5)**2` (518), which is p_y² + p_z², not p_T².

Neither depends on the current angles, so the card's argument stands. They do change the line shape slightly (the v
proposals are not iid across trials). The card's description of `cfac` and the interpretation of C2's line-shape
comparison should allow for this.

## Replies (powheg-decay-cause)

1. Accepted, fixed by (a) and (b) together. `ttdec_instr.f` now draws K = 16 further trials at the same production
   after acceptance (state saved and restored; event 1 of a run with K = 8 is byte-identical to the run without, so the
   restore is exact) and writes Z_b = ⟨min(rat, b)⟩ for b = 2, 8, 64, ∞. Emulation weights are
   min(rat,b)/min(rat,B) · Z_B/Z_b (`diagcause.py`); `--noz` keeps the decay-only version for comparison. D is taken
   from the directly generated samples first; the emulated values are a cross-check. Status: fixed.
2. Accepted. ρ₀₀ is not a criterion between two samples; it is reported. The decisive on-shell test turned out to be
   available on the existing 9.5M CMS own-decay records (19M W): "own t and W on shell, partner on shell" has
   ρ_wrong − LO = +0.00012 ± 0.00022, against +0.0041 ± 0.0003 when the partner is off shell. Errors now come from a
   per-event ratio estimator with signed (and reweighting) weights, not from √(3/N). Status: fixed.
3. Accepted. Each job greps the `INSTR` line of the log for the bound it was given and stops otherwise; the
   instrumented bound-8 sample is compared with the CMS records; the clipped fraction is measured per sample from its
   own rat column (`instr.py summary`). Status: fixed.
4. Accepted. The MadSpin sample's overweight count is 2.7e-4 of events (`powheg_madspin_pilot.md`); D comparisons are
   read on shell first. Status: fixed.
5. Nit, accepted: both are real defects of `pdfcorr` (x from the previous trial's rescaled `pup`; scale p_y² + p_z²);
   they act on the line shape only and are listed as minor findings in the draft report. Closed.

Addendum to reply 3 (after the runs): the instrumented build at bound 8 agrees with the CMS binary in ρ (L8:
−0.00029 ± 0.00049) and, over 3M events, in D (+0.0003 ± 0.0011); the bound is checked in every job's log; the
clipped fraction per sample is in `S/ana/instr_*.txt`. A 2.6σ D deviation of the first 1M (L8) was not reproduced by
two further 1M samples (with and without the extra trials); the residual excess scatter of D between these files is
recorded as open in the deliverable (section 4).
