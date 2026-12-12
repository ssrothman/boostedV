# Powheg hvq without decays, decayed by MadSpin: pilot

Sub-agent "powheg-madspin-pilot", 2026-12-11. Question: is tt̄ from the CMS Powheg hvq gridpack, generated with
undecayed tops and then decayed by MadSpin (one top leptonic), a sound NLO hard process for the W-polarisation study?
It follows `powheg_pilot.md`, which found that hvq's own top decays are not LO-exact at our precision. Every number is
marked **[M]** (measured here, how stated) or **[E]** (estimate or inference, with the check that would settle it).
Scratch: `/uscms_data/d3/srothman/vpolgen/scratch_claude/powheg_madspin/` (below `S/`: scripts in `S/scripts/`, condor
files in `S/condor/`, job outputs in `S/out/`, analysis outputs in `S/ana/`, local test runs in `S/runs/`).

## Contents
- [Verdict](#verdict)
- [Method card](#method-card)
- [The chain and its traps](#the-chain-and-its-traps)
- [W helicity against LO](#w-helicity-against-lo)
- [Spin correlations, line shapes, weights](#spin-correlations-line-shapes-weights)
- [Production-quark masses and Pythia](#production-quark-masses-and-pythia)
- [Pre-filter on the undecayed top pT](#pre-filter-on-the-undecayed-top-pt)
- [Costs](#costs)
- [MadSpin cost](#madspin-cost)
- [Investigation of the open effects](#investigation-of-the-open-effects)
- [Not verified](#not-verified)
- [Batch use and reproduction](#batch-use-and-reproduction)

## Verdict
**Yes: Powheg hvq without decays, decayed by MadSpin, is a sound tier-2 NLO sample for the W polarisation.** The
two effects the first round left open are now settled.

- **Helicity** [M, 4.07M events in two independent samples, 8.1M W]. The W helicity agrees with LO at the precision
  that hvq's own decays miss:
  - ρ_wrong − LO = −0.00024 ± 0.00022, which is 11σ from hvq's own-decay bias of +0.00243;
  - ρ₀₀ − LO = +0.00016 ± 0.00047.
- **Open 1 was a fluctuation** [M]. The on-shell/off-shell split of ρ_wrong (3.6σ local, about 2.5σ after the
  look-elsewhere count) does not repeat in 2.42M new events (+0.0008 ± 0.0006 against −0.0028 ± 0.0008). It does
  not grow with MadSpin's reshuffle. The LO reference closes off shell on three LO samples.
- **Open 2: MadSpin's spin correlations are the right ones; hvq's own decays dilute them** [M].
  - MadSpin on MG LO reproduces the full LO decay chain: D −0.2306 against −0.2295 ± 0.0012, and every category
    within 1.6σ.
  - Against hvq's own decays, the difference repeats in an independent pair: combined −0.0100 ± 0.0012, 4.4 % of D.
    It is 6.6 % in events with an off-shell t or W, and 2.0 % (−2.6σ, a residual not resolved) on shell.
  - [E] The cause is hvq's off-shell decay or its hit-and-miss bound. A hvq rebuild would separate them; it was not
    attempted.
  - CMS's published predictions show the same ordering (arXiv:1907.03729: Powheg −0.226, MadSpin-decayed aMC@NLO
    −0.233, NLO −0.243).
- **New, real, and not from the decay**: the top-frame interference elements Re S and Re D of the W are non-zero
  in both samples. The two samples together give χ² 38.3/16 (p = 0.001), with Re S +3.4σ for the W⁺ and −3.8σ for
  the W⁻. hvq's own decays show the same pattern, and MadSpin at LO does not. [E] It is a property of the NLO
  production, possibly the top polarisation. It needs a theory check before these elements are interpreted.
- **Smaller surprises** of the first round, not called consistent:
  - 2⟨cos θ⟩ +1.8σ, which did not repeat (−0.4σ);
  - pre-filter shape −2.6σ;
  - pT(t_had) < 50 GeV +3.7σ.
- **The chain works** after seven fixes, listed with the traps below; [M] marks those checked. The important ones:
  - MadSpin banner blocks;
  - b relabelled as d for the four-flavour model;
  - production-quark masses restored for Pythia, with a known-answer check and a planted defect;
  - `lheTruth.py` reads MadSpin's indented weights.

  Scale weights survive MadSpin, and PDF weights are added afterwards by `rwl_add`, on the passing events only.
- **Pre-filter.** A cut at 130 GeV on the undecayed hadronic-top pT loses 7.7e-6 of the boosted weight and decays
  38 % of the events [M].
- **Cost.** As run it was 219 ms per boosted event (74 ms with a 140-GeV filter), dominated by MadSpin and scattering
  tenfold between jobs. The cause is MadSpin's maximum-weight estimate. With a fixed maximum weight (2× a stored
  estimate) and the 130-GeV pre-filter, [E] 35–60 ms per boosted event plus PDF weights. That fix is tested for
  speed, for the fraction of events above the maximum weight (2.2e-4) and for unchanged decay distributions.

## Method card
- *Definition*: the hard-process (LHE) W decay angles of tt̄ → (bℓν)(bqq̄) in the top rest frame, z along the W,
  estimated per W by `singleW.py` (dual functions of the eight spin parameters; ρ₀₀, the wrong-helicity population
  ρ_wrong = ρ₊₊ of the W⁺ and ρ₋₋ of the W⁻, and 2⟨cos θ⟩), each compared with LO (`ttspin.wHelicityFractions`) at the
  event's own t, W and b masses; signed weights; both W of each event, both charges pooled.
- *Prediction*: MadSpin decays with the full tree-level t → bW → bff̄ matrix element, so ρ_wrong − LO is within 2σ of 0
  (LO ρ_wrong ≈ +0.0004 from the b mass) and more than 3σ from hvq's own-decay value +0.00243; ρ₀₀ within 2σ of LO;
  the tt̄ spin correlations, which come from the production matrix element, agree with the gridpack's own decays.
- *Validations*: (i) planted defect: the same estimator on hvq's own decays must find the known +0.0024 (it does,
  below); (ii) MadSpin on MadGraph LO tt̄ must reproduce LO (it does: ρ_wrong − LO = −0.00010 ± 0.00021 on 6.0M
  events, `/uscms_data/d3/srothman/vpolgen/scratch_claude/madspin6M/singleW_ms0to39_report.txt`) [M].
- *Statistics*: ≥ 3M W bosons (1.5M events), from short condor jobs after an inspected pilot.

## The chain and its traps

One condor job (`S/scripts/job_pms.sh`, el9 default image, 1 core) runs five steps. Each trap below cost a failed
run or a wrong number before it was found [M].

1. **hvq without decays.** The CMS gridpack (`TTtoLNu2Q`, POWHEG-BOX-V2 rev 3987, recipe in `powheg_pilot.md`) with
   `topdecaymode 00000` and `semileptonic 0` (`S/scripts/undecayed.txt`) writes on-shell tops at 172.5 GeV. The
   shipped grids stay valid: the decay branching ratio enters only the event weight. Cross section 762.14 pb (the same
   as with decays, BR removed), 0 upper-bound violations; 9 scale weights (`scaleonly`) [M].
2. **Banner for MadSpin** (`S/scripts/ms_prep.py`). MadSpin's `spinmode full` needs three header blocks that Powheg
   does not write: `<MG5ProcCard>` (`import model sm`, `p` and `j` without b, `generate p p > t t~`,
   `add process p p > t t~ j`: each event is matched to its production matrix element by its partons, so the events
   with Powheg's emission get the tree-level tt̄j one), `<MGRunCard>` (else `KeyError: 'mgruncard'`) and `<slha>` with
   the full SM parameter card (a reduced card fails with `id (12,) is not in mass`).
3. **Four against five flavours.** The `sm` model has no b in the proton; hvq has b-initiated and b-emitting events
   (921 of 150k, 0.61 %). `ms_prep.py` relabels production b as d (the massless QCD tree amplitudes are the same) and
   `ms_post.py` restores the ids by position, after checking that every production line is where it was [M].
4. **MadSpin** (MG5_aMC 3.6.4 of LCG_109, `S/scripts/run_ms.sh`): `spinmode full`, one top to `w b, w > l vl`
   (e, μ, τ), the other to `w b, w > wq wq` (u, c, d, s); job modes `tlep` and `tbarlep` alternate. Branching
   ratio 0.222204, weights rescaled by it; 0 failures restoring Monte Carlo masses; events above the maximum weight
   11 of 150k (pilot), 3 of 10k, 0 of 2k [M]. **Trap**: `set max_running_process 1` (copied from a CMS card) makes
   MadSpin restart its `./check` process per event: 195 ms/event on a worker (pilot 31347952, removed). Without
   it the output is md5-identical and the decay phase costs 0.30–0.34 ms per trial point on the login node and on a
   worker alike; the trials per event (7.6 to 38) follow MadSpin's maximum-weight estimate, which grows with the
   number of events it probes (max(75, 3 N^1/3)), so larger jobs pay more per event [M]; see
   [MadSpin cost](#madspin-cost) for the cause and the fix.
5. **What MadSpin writes** [M]: all production partons massless (the b of Powheg had 4.8 GeV, c 1.5, s 0.5, u and d
   0.33), the b before the W in every top decay (all 300 000 tops of the pilot, `lheorder.py`), `<wgt>` lines
   indented, and Powheg's `#rwgt` line and `<initrwgt>` block intact.
6. **Restoration** (`S/scripts/ms_post.py`): b ids back, production-quark masses back (next section), momentum
   balance checked per event (≤ 1.1e-8 GeV as written, the job stops above 1e-6).
7. **Record** with the project's `lheTruth.py`. Its reader skipped indented `<wgt>` lines, so MadSpin files had no
   scale weights; the fix (`lstrip()`) is already committed in the repository.

For Herwig 7.3.0 the b-first order needs `lheswap.py` (`herwig_bug_note.md`); Pythia does not care.

## W helicity against LO

1.65M unfiltered events (pilot pms_0 and pms_2 to pms_7; 900k `tlep`, 750k `tbarlep`), 3.3M W, `singleW.py` on
33 samples of 50k; errors from the scatter of the samples, the per-event error beside them
(`S/ana/sw_pms_report.txt`) [M]:

| Both charges, top frame | Powheg+MadSpin − LO | hvq own decays − LO (9.5M ev.) | MG+MadSpin LO − LO (6.0M ev.) |
|---|---|---|---|
| ρ_wrong | **−0.00026 ± 0.00041** (0.00036) | +0.00243 ± 0.00010 | −0.00010 ± 0.00021 |
| ρ₀₀ | −0.00051 ± 0.00075 (0.00073) | −0.00187 ± 0.00025 | +0.00048 ± 0.00035 |
| 2⟨cos θ⟩ | +0.00103 ± 0.00057 (0.00054) | −0.00299 ± 0.00016 | −0.00029 ± 0.00029 |

- **The prediction holds for the verdict quantity.** ρ_wrong is −0.6σ from LO and 6.4σ from the own-decay value
  (difference −0.00269 ± 0.00042). 2⟨cos θ⟩ is 6.8σ from the own-decay value. ρ₀₀ is −0.7σ from LO, but only 1.7σ
  from the own-decay value: at this sample size ρ₀₀ does not discriminate. Per charge, ρ_wrong − LO is −0.00056 ±
  0.00056 (W⁺) and +0.00005 ± 0.00053 (W⁻); per mode it is −0.00005 ± 0.00064 (`tlep`) and −0.00050 ± 0.00050
  (`tbarlep`).
- **Surprises at 2–3σ** [M], not called consistent. These are the first-round readings; the on/off split and
  the 2⟨cos θ⟩ excess did not repeat in an independent sample, and the off-diagonal pattern did (see
  [Investigation of the open effects](#investigation-of-the-open-effects)).
  - **2⟨cos θ⟩ is +1.8σ (+2.1σ with per-event errors).** For the hadronic W alone it is +0.00194 ± 0.00077 (+2.5σ;
    leptonic +0.00035 ± 0.00076). In the on-shell/off-shell split (`pwdiag.py`), ρ_wrong − LO is −0.00115 ± 0.00043
    on shell (|m − m₀| < 3 GeV for t and W, 70 % of W) and +0.00170 ± 0.00066 off shell: opposite signs at ±2.6σ that
    cancel inclusively.
    - The on − off difference is −0.00285 ± 0.00079 (3.6σ).
    - In MG+MadSpin LO (2.4M events, the same split, `S/ana/dlo/diag.txt`) it is −0.00006 ± 0.00064, with on shell
      +0.00005 ± 0.00035 and off shell +0.00011 ± 0.00054.
    - So the split is specific to MadSpin on Powheg events, and it is unexplained.
    - Crossed with other variables (`S/scripts/pwdiag2.py`, `S/ana/d2ms/diag2.txt`, LO in `S/ana/d2lo/diag2.txt`):
      - pT(tt̄) bins: the split is the same below 30 GeV (on −0.00148 ± 0.00068, off +0.00164 ± 0.00105) and in
        30–100 GeV (−0.00146 ± 0.00066, +0.00213 ± 0.00101). Above 100 GeV it is +0.00030 ± 0.00100 on and
        +0.00084 ± 0.00153 off.
      - Initial state: it appears both in gg and in qq̄ + qg.
      - W type: it is mainly in the hadronic W (on −0.00137 ± 0.00060, off +0.00255 ± 0.00093). The leptonic W gives
        −0.00092 ± 0.00060 and +0.00086 ± 0.00093.
      - Which particle is off shell: the off-shell excess is in "t on, W off" (+0.00247 ± 0.00089), not in "t off,
        W on" (+0.00004 ± 0.00108).
    - [E] An effect confined to hard emissions would point to MadSpin's tree-level tt̄j matrix element. The split is
      present at small pT(tt̄), so that explanation is disfavoured. MadSpin's reshuffle of the Powheg kinematics
      into the off-shell configuration remains a candidate. So does a statistical fluctuation: the split is 3.6σ in
      one of several splits that were looked at.
    - Test: 3M more events. Until the split is understood, the inclusive agreement should not be read as agreement
      in every region of the line shape.
  - **χ² of the 16 top-frame parameters against LO is 29.0/16 (p = 0.024).** The off-diagonal elements carry it:
    Re S (W⁻ −3.2σ, W⁺ +2.0σ), Re D (W⁻ −2.7σ) and Im D (W⁺ +2.6σ). hvq's own decays show the same pattern at higher
    significance (Re S +9.8σ and −5.4σ, Re D −4.0σ and −3.0σ, Im D of the W⁻ +3.0σ), and MG+MadSpin LO does not (χ²
    13.1/16). [E] So it comes from the Powheg production events, which both decay methods share, and not from
    MadSpin; one test is to split these elements by initial state and by pT(tt̄). In the lab frame the χ² is 26.7/16
    (p = 0.044); Legendre l = 3–8, which vanish for any spin-1 state, give 18.7/12 (p = 0.095).

## Spin correlations, line shapes, weights

**tt̄ spin correlations: the prediction fails** [M]. They were expected to agree with hvq's own decays; MadSpin's
are about 4 % stronger (resolved in [Investigation of the open effects](#investigation-of-the-open-effects):
MadSpin is right, and hvq's own decays dilute D) (`pwana.py`, κ = 1 analysers; Powheg+MadSpin 1.65M against own decays 2M):

| | Powheg+MadSpin | hvq own decays | difference | MG LO (`powheg_pilot.md`) |
|---|---|---|---|---|
| D = −3⟨cos φ⟩ | −0.2332 ± 0.0013 | −0.2235 ± 0.0012 | −0.0097 ± 0.0018 (5.5σ) | −0.2295 ± 0.0012 |
| D, m_tt̄ < 400 GeV | −0.4414 ± 0.0028 | −0.4196 ± 0.0026 | −0.0218 ± 0.0038 (5.7σ) | −0.4900 ± 0.0026 |
| C_kk | −0.3255 ± 0.0023 | −0.3126 ± 0.0021 | −0.0129 ± 0.0031 (4.2σ) | −0.3384 ± 0.0021 |
| C_kk, m_tt̄ < 400 GeV | −0.5280 ± 0.0050 | −0.5030 ± 0.0045 | −0.025 ± 0.007 (3.7σ) | −0.602 ± 0.005 |

[E] Two candidate causes; neither is tested:
- **hvq's decay bound.** hvq decays by hit-and-miss against a hard-coded bound of 8 (`powheg_pilot.md`), and a bound
  that is sometimes exceeded dilutes correlations. The same mechanism is the candidate for its +0.0024 in ρ_wrong.
  MadSpin's bound is exceeded in < 3.5e-4 of events.
- **Kinematics.** The samples differ in the top line shape (below) and in MadSpin's reshuffle, both of which move
  events across m_tt̄ = 400 GeV.

The test that would separate the two is the same comparison restricted to |m_t − 172.5| < 3 GeV for both tops. Until
that is done, the claim that MadSpin's correlations are the right ones rests on its exact tree-level matrix element
and on the LO closure of MG+MadSpin.

**Line shapes** [M]:
- Powheg+MadSpin m_t has rms 3.17 GeV and spans 150.35–194.65 GeV, which is 172.5 ± 15 Γ_t with MadSpin's Γ_t =
  1.4766 GeV (`BW_cut` 15). m_W spans 49.7–111.1 GeV, ±15 Γ_W with Γ_W = 2.046 GeV.
- hvq's own decays have no cut: m_t rms 6.93 GeV, 1.5 % of tops outside 140–195 GeV, m_W from 0.9 to 200 GeV.
- Within 172.5 ± 1 GeV: 60.9 % (MadSpin) against 62.5 % (own).

The truncation is MadSpin's narrow-width setting; it removes the far off-shell tail on which hvq's decays were
furthest from LO (`powheg_pilot.md`).

**Kinematics against own decays** [M]:
- Boosted fraction pT(W_had) > 180 GeV: 0.07943 ± 0.00022 against 0.07985 ± 0.00020 (−1.4σ).
- The pT(W_had) shape agrees except at 300–400 GeV (ratio 0.969 ± 0.012, −2.6σ, one bin of 11).
- The pT(t_had) shape agrees except below 50 GeV, where MadSpin is higher by 1.1 ± 0.3 % (+3.7σ). [E] Cause:
  MadSpin's reshuffle, which moves low-pT tops most (rms 3.5 GeV in pT, see the pre-filter section).

**Weights** [M]:
- Negative-weight fraction 0.400 % (own decays 0.406 %).
- Kish N_eff/N 0.9841 overall, 0.9626 for pT(W_had) > 180 GeV.
- The 9 scale weights survive MadSpin. Their totals over nominal agree with the own-decay sample to ≤ 0.0006 (e.g.
  μ_R = μ_F = 2: 0.8796 against 0.8799).
- **PDF weights** are added after MadSpin by Powheg's `rwl_add 1` with the gridpack's grids (`compute_rwgt` is the
  old scheme and does nothing):
  - for weights 2000 (NNPDF3.1 member 0) and 1001 the recomputed weight equals the event weight to 2.3e-5;
  - the decayed momenta are rewritten unchanged up to 10-digit rounding (5e-7 GeV);
  - run on a subset (every 10th of 2000 events), it gives the same 20 600 PDF weights as the full run, byte for
    byte (`S/scripts/t_rwgt_sub.sh`), so it can run on the passing events only.

  Login-node CPU per event: 5.5 ms for the 103 NNPDF3.1 weights, 29 ms for the 570 of `PDF_variation1`, 45 ms for
  all 875 non-scale weights of the CMS list.

## Production-quark masses and Pythia

**The problem** [M]: Pythia 8.317 (CP5, CMS POWHEG veto: `POWHEG:veto 1`, `nFinal 2`, `pThard 0`, `pTdef 1`,
`vetoCount 100`, `emitted 0`, `pTemt 0`, `pTmaxMatch 2` for both showers; `S/scripts/msshower.cc`) printed "energy-momentum not quite
conserved" in 13 and 10 of 10k Powheg+MadSpin events (two shower seeds) against 0 and 1 of the same events
undecayed; 11 of the 13 and all 10 had a production b. The LHE itself balances to 1e-8 GeV. Cause [E, from the
pattern]: MadSpin writes production quarks massless, and Pythia's own mass assignment for massless c and b
(`LesHouches:setQuarkMass`) then reshuffles the event.

**The fix** (`ms_post.py`): every outgoing production quark whose Powheg mass was non-zero keeps its 3-momentum and
gets E = √(p² + m²) with Powheg's mass; the two incoming partons are recomputed massless on the beam axis from the
new total, E₁,₂ = (E_tot ± p_z,tot)/2. Top, W and decay-product lines are not touched, so every decay angle and every
t and W mass is unchanged exactly (checked line by line on 10k events, `S/scripts/xshift.py`: largest change of any
other line 0.00 GeV) [M]. Momentum balance as written ≤ 1.1e-8 GeV [M]. **The price is a shift of x**: on 10k events
(2458 with a restored mass) the largest relative change of an incoming x is 8.3e-3, for b (99 % quantile of the b
events 7.9e-3, median 9e-5); for c at most 7.1e-4, for u, d, s about 2e-4 [M]. Over the 12 production jobs (2.45M
decayed events) the largest is 0.027 (pmf_4) and the per-job largest 0.0095–0.027 [M, `ms_post.py` summaries]. No route restores Powheg's own
kinematics: MadSpin has already reshuffled every production momentum to put the tops off shell. The alternative
that keeps x fixed (rescale the final state in the partonic frame and boost each decay with its top) changes every
decay product, which the decay test must not see; the x route touches only the quark and the beams [E, a judgment;
an x change of < 1 % in 0.6 % of events is far below the PDF uncertainty].

**Known-answer check and planted defect** (the same 10k events, `S/runs/t10k/ms_tlep/sh_*.txt`) [M]:

| Events showered (10k each) | "not quite conserved", seed 1 | seed 2 |
|---|---|---|
| Powheg+MadSpin, massless quarks | 13 (11 with production b) | 10 (10 with b) |
| the same with the masses restored | 2 (0 with b) | 0 |
| hvq undecayed (reference) | 0 | 1 |
| planted defect: masses restored in even events only | 7: 6 odd events, all with b; 1 even gg event | – |
| MadGraph+MadSpin LO, 5000 events (no veto / veto) | 2 / 0 | – |

The rate returns to the undecayed level (2 in 20k against 1 in 20k), and the remaining events have no massive
production quark; with the defect the b events come back in the unfixed half only.

**The other messages** [M] are not MadSpin's: "xPDF = 0" in 1 and 1 of 10k Powheg+MadSpin events, 1 and 2
undecayed, 2 and 1 after the fix, 1 of 5000 MadGraph+MadSpin with the veto (0 without); "small daughter PDF" in 5 %
of events in every sample (5.3–5.7 % Powheg+MadSpin, 5.0–5.5 % undecayed, 5.4–6.2 % MadGraph+MadSpin); "stuck in
loop" in 2–9 per 10k everywhere.

**The POWHEG veto works on the decayed events** [M, 2000 events, `S/runs/t2k/shower_ms_2k.txt`]: ISR vetoes per
event 1.327 (decayed) against 1.337 (the same events undecayed), FSR vetoes 0.056 against 0.064; Pythia's pThard
equals SCALUP in every event; 0 failed events.

## Pre-filter on the undecayed top pT

**Method** (`S/scripts/prefilter.py`, `S/ana/prefilter_main.txt`) [M]: `ms_prep.py` writes, for every undecayed event,
the pT of t and t̄ (`prod.txt`). In the unfiltered jobs the decayed record holds the same events in the same order
(checked: no event skipped). The study compares the undecayed pT of the top that MadSpin decays hadronically with the
hard-process pT(W_had) after the decay. Data: 1.65M events, of which 132 518 pass pT(W_had) > 180 GeV (0.07943 of the
weight).

**Kinematics.** For an on-shell decay at nominal masses, pT(W) = 180 GeV needs pT(t) ≥ 149.3 GeV (W emitted along the
top); for m_t = 192.3 GeV it needs 139.7 GeV.

**MadSpin's reshuffle.** MadSpin moves the production momenta when it puts the tops off shell, so the decayed pT(t)
differs from the undecayed one:

| Shift of pT(t_had), decayed − undecayed | Value |
|---|---|
| rms | 3.5 GeV |
| 99 % quantile | 15.6 GeV |
| 99.99 % quantile | 49 GeV |
| largest | 80 GeV |

The largest shifts happen even when the hadronic top is on shell. They come from near-threshold pairs at large
pT(tt̄) whose other top went off shell (`S/scripts/reshuf.py`).

**Undecayed pT(t_had) of the passing events.** The minimum is 125.7 GeV (decayed 169.7 GeV, m_tt̄ 347 GeV). The
quantiles are 146.2 GeV (1e-4), 151.3 GeV (1e-3) and 158.0 GeV (1e-2). The weight fractions below 130, 140, 145 and
150 GeV are 1e-5, 4e-5, 9e-5 and 4e-4.

| Cut on undecayed pT(t_had) | events kept | of those passing pT(W_had) > 180 | passing weight lost | cost per passing event† |
|---|---|---|---|---|
| none | 1 | 0.0794 | 0 | 1 |
| 120 GeV | 0.4300 | 0.1855 | 0 of 132 518 (< 2.3e-5, 95 %) | 0.43 |
| 130 GeV | 0.3789 | 0.2106 | 1 event, 7.7e-6 | 0.38 |
| 140 GeV | 0.3326 | 0.2401 | 5 events, 3.9e-5 | 0.33 |
| 150 GeV | 0.2906 | 0.2749 | 54 events, 4.2e-4 | 0.29 |

† MadSpin and later steps only, relative to no cut; hvq still runs on every event.

**The cut biases nothing measurable.** It only removes events: a removed event that would have passed is lost, and
every kept event is decayed exactly as without the cut. The loss is the "lost" column. At 130 GeV it is below 1e-5
of the boosted weight, so no fraction of the boosted sample can move by more than 1e-5, far below any statistical
precision of the study. **Recommendation: 130 GeV** (120 GeV if a margin with zero observed loss is
wanted, at 13 % more MadSpin CPU). The pilot's filtered jobs used 140 GeV (loss 3.9e-5).

**Null test on independent jobs** (`S/scripts/filtcheck.py`, `S/ana/a1/filtcheck.txt`) [M]: 2.4M generated events in
five filtered jobs at 140 GeV (800 132 decayed, 33.3 % kept) against the 1.65M unfiltered ones, for pT(W_had) >
180 GeV.
- The W_had decay parameters agree: ρ₀₀ − LO +1.2σ, ρ_wrong − LO −0.0σ, 2⟨cos θ⟩ − LO −1.6σ.
- σ_pass per generated event is 13.541 ± 0.031 pb filtered against 13.453 ± 0.038 pb unfiltered (+1.8σ). That is
  the wrong sign for a loss: the filter can only lower it.
- **Surprise**: the normalised pT(W_had) shape differs by −2.6σ in 180–200 GeV. Per job (`S/ana/spec.txt`), the
  filtered jobs are higher by 1–2 % in every bin above 200 GeV and lower by 1.3 % in 180–190 GeV. A filter that only
  removes events cannot raise the cross section above 200 GeV, so this is either a fluctuation or a job-to-job effect.
  The job-to-job scatter per bin exceeds the per-event errors in a few bins of both samples (χ² 11–12.5 for 4–6 dof).
  [E] The test that would settle it is more jobs of both kinds. The event-by-event study above is the decisive one
  for the filter itself.
- Planted defect: a 165-GeV cut applied to the pilot's own events shows as −2.8 % in σ_pass and −2.7σ in the first
  shape bin with pilot statistics alone. A loss of that size would show at about 7σ in the full comparison.

## Costs

Worker CPU from the timing files of each job (user + sys; `S/scripts/costs.py`, `S/ana/costs.txt`) [M]:

| Per generated (undecayed) event | hvq | MadSpin | prep, post, record | total | MadSpin trials per event |
|---|---|---|---|---|---|
| unfiltered, 7 jobs | 1.8–2.8 ms | 9.3–26.4 ms | 0.3–1.0 ms | 12.7–29.8 ms, mean 17.4 | 30–45 |
| filtered at 140 GeV, 5 jobs | 1.9–2.6 ms | 1.4–6.4 ms | 0.2–0.3 ms | 3.5–9.4 ms, mean 5.9 | 12–40 |

The MadSpin time includes generating its matrix elements and probing for the maximum weight (3–4 min per job).
Divided by the boosted fraction (0.0794 of generated events), the cost per event passing pT(W_had) > 180 GeV is:
- unfiltered: **219 ms** (160–375 by job);
- filtered at 140 GeV: **74 ms** (43–118).

PDF weights by `rwl_add` on the passing events only add 5.5 ms (103 NNPDF3.1 weights) to 45 ms (all 875) per passing
event at login-node speed [M]. hvq runs 2–3× slower on these workers than on the login node (0.95 against 1.8–2.8
ms/event) [M], so [E] 11–135 ms on a worker.

**Full chain, per passing event, as run**: about 85–210 ms filtered at 140 GeV, 230–355 ms unfiltered [E: sums of the
measured pieces]. For comparison (`powheg_pilot.md`), hvq with its own decays costs 40 ms per passing event with 9
scale weights; MadSpin adds the decay matrix element per trial point. The next section shows how much of the spread is
avoidable.

## MadSpin cost

**Summary.** The tenfold job-to-job spread comes from MadSpin's estimate of the maximum weight. A fixed maximum weight
removes it, together with most of the cost:
- Mechanism: the trials per event are proportional to the estimated maximum weight, and that estimate scatters by
  up to 7× between jobs.
- Fix: MadSpin estimates the maximum weight once and saves it in its `ms_dir`; the stored value is set to twice that
  estimate, and every job reuses the directory.
- Result: 13.6 trials per event in every seed, against 12–45 in the production jobs. 1.8–4.1 ms per decayed event,
  against 4–26 ms. Events above the maximum weight: 2.2e-4.
- Expected production cost with the 130-GeV pre-filter: about **9–20 ms of MadSpin per passing event** and **35–60
  ms for the whole chain** without PDF weights, against 219 ms unfiltered as run [E: sums of measured pieces].

### Cause

What the MadSpin 3.6.4 source does (`MadSpin/interface_madspin.py`, `MadSpin/decay.py` of LCG_109):
- Before decaying, MadSpin probes the first `Nevents_for_max_weight` events of the file, with `max_weight_ps_point`
  (default 400) random decay phase-space points each, and keeps each event's largest weight per decay channel
  (`decay.py` 3290–3346).
- The maximum weight per channel is 1.05 × max(mean + `nb_sigma` · sd) over all probe events and over the 20, 30, 40
  and 50 largest. It is at least 1.05 × the largest probe weight.
- Defaults when the card sets neither: `Nevents_for_max_weight` = max(75, 3 N^1/3) and `nb_sigma` = max(4.5,
  log₇.₇ N), where N is `nevents` of the run card (`interface_madspin.py` 249–254). If `Nevents_for_max_weight` is
  set alone, `nb_sigma` stays 0.
- The `seed` fixes the probe's phase-space points. The probe events are the job's own first events.
- Decaying is hit-and-miss against this maximum, so the trials per event are proportional to it. A weight above the
  maximum is counted, and the event is written as if it were at the maximum. MadSpin stops with `MadSpinError` when
  more than max(0.5 %, 3) of the events, or 1 % in one channel, are above it (`decay.py` 2410–2419).
- `set max_weight` would fix the value, but in 3.6.4 it crashes with a `TypeError` in `do_set` (login test
  `S/scripts/t_mw.sh`).

**The estimate is driven by the few largest of heavy-tailed per-event maxima, so it scatters by large factors** [M].
MadSpin on five disjoint slices of 1000 of the same 50k undecayed events (`S/scripts/job_mwp.sh`, `S/condor/mwp.jdl`):
- Probing 200 events (`nb_sigma` 6.18; both are the defaults for the 300k-event filtered jobs), the trials per event were 144, 65, 20.6, 24.6
  and 20.3; the estimated maximum weights ranged from 2.1e9 to 2.2e10.
- Probing 500 events gave 95, 59, 59, 41 and 32 (3.0e9 to 1.6e10). The probe cost 8–24 min per job instead of
  4–6 min.

So option (b), a larger probe, does not stabilise the estimate. The largest values in the probe grow with its size,
and so does the median cost (25 against 59 trials). The production jobs (30–45 trials, 12–16 in pmf_3 and pmf_4) are
the same effect. The logs of the two removed slow jobs did not survive their removal.

**Trials are proportional to the maximum weight** [M]. With the stored maximum weight scaled by F = 1, 2 and 4, the
trials per event were 6.80, 13.6 and 27.0.

### Fix candidates, tested

Setup [M]:
- Input: the first 50k undecayed events of the pilot (`S/runs/mwtest/events50k.lhe`, `tlep`), and the 18 834 of them
  with pT(t̄) > 130 GeV (the pre-filter, `S/scripts/lhecut.py`).
- `ms_dir` estimate: one default MadSpin run on 300 events stored its maximum weights in `ms_dir/madspin.pkl`: 8.17e8
  for the e and μ channels, 9.58e8 for τ (`S/runs/mwtest/msd.tgz`, 4.6 MB).
- `S/scripts/mwpkl.py --scale F` multiplies the stored maximum weights by F. Several processes share one decay
  record, and an earlier version scaled shared records more than once. Those jobs (fA1–5, mwA) were discarded.
- Reusing the directory skips the matrix-element generation and the probe: 1.7 s instead of 54 s of setup.

| Candidate (`tlep`) | jobs × events | trials/event (spread over seeds) | MadSpin ms per decayed event | above max. weight |
|---|---|---|---|---|
| production default, pilot jobs | 12 × 100–300k decayed | 12–45 | 4–26 | 0.45–3.5e-4 |
| (b) probe 200 or 500 events | 10 × 1000 | 20–144 | (probe dominates) | 0 of 10 000 |
| (a) reuse of the saved estimate, F = 1 | 1 × 50k | 6.80 | 3.1 | **5.8e-4 (29)** |
| (a)+(c) fixed at F = 2 | 5 seeds × 50k | 13.57–13.62 | 1.8–4.1 | 2.2e-4 (55 of 250k) |
| same, pre-filtered events | 2 seeds × 18 834 | 13.4–13.6 | 3.8–4.0 | 2.9e-4 (11 of 37 668) |
| (a)+(c) fixed at F = 4 | 2 seeds × 50k | 27.0–27.4 | 6.9–9.6 | 0.9e-4 (9 of 100k) |
| same, pre-filtered events | 1 × 18 834 | 26.7 | 10.1 | 1.1e-4 (2) |
| planted defect, F = 0.1 | 1 × 5000 | – | – | MadSpin stops: 4 of 4 |

How to read the table:
- The CPU per event varies 2× by node. The trials per event do not.
- Reusing the saved estimate as it is (a) only freezes one draw of a scattering estimate. This one was low, and its
  fraction above the maximum, 5.8e-4, fails the 3.5e-4 limit.
- A fixed value (c) needs the saved estimate rescaled. Its fraction above the maximum falls roughly as 1/F.
- At F = 2 the fraction meets the limit on both samples. On the pre-filtered events it does so with little margin
  (2.9 ± 0.9e-4).

**Decay distributions are unchanged** [M] (`S/scripts/t_mwphys.sh`, `S/runs/mwtest/phys/`). The comparison is
between the five F = 2 seeds (250k decays) and the default decays of the same 50k events (the first 50k of pilot
pms_0, which used the default estimate). The production weights are identical event by event, so the production
events are the same.

| | F = 2 | default (pms_0) | difference |
|---|---|---|---|
| ρ_wrong − LO | −0.00041 ± 0.00092 | −0.00007 ± 0.00206 | −0.0003 ± 0.0023 |
| ρ₀₀ − LO | +0.0001 ± 0.0019 | +0.0026 ± 0.0042 | −0.0025 ± 0.0046 |
| D | −0.2304 ± 0.0035 | −0.2353 ± 0.0077 | +0.005 ± 0.008 |
| C_kk | −0.317 ± 0.006 | −0.330 ± 0.013 | +0.013 ± 0.015 |

All the differences are within 1σ. The test is coarse, though: 50k events resolve shifts of about 0.005 in ρ_wrong.
The tight bound comes from the mechanism instead. A fixed maximum weight changes only which events exceed it, and
those, 2.2e-4 of the events, are slightly under-weighted. The default production already has this at the same level
(up to 3.5e-4).

The planted defect (maximum weight 10× too low) does not pass silently: MadSpin stops after 4 events, all above the
maximum (`S/mwout/fP2/ms.log`).

### Recommendation

- Before the production, per decay mode (`tlep` and `tbarlep`), make one `ms_dir` and multiply its stored maximum
  weights by 2. For `tlep` that is the one used here, giving 1.63e9 (e, μ) and 1.92e9 (τ). Every job reuses it with
  `ms_dir`, so no job probes or generates matrix elements.
- Sum the count of events above the maximum (in `ms.log`) over the production and require it to be ≤ 3.5e-4 of the
  decayed events. A single 50k job expects 11 ± 3, so a per-job cut would reject good jobs.
- If the pre-filtered production exceeds the limit, F = 4 halves the fraction (1e-4, measured) and doubles the
  MadSpin time.
- Expected cost per passing event with F = 2 and the 130-GeV pre-filter (38 % of events decayed, 21 % of those
  passing):

  | Step | Cost per passing event |
  |---|---|
  | hvq | 23–35 ms [E: M per generated event / 0.0794] |
  | MadSpin | 9–20 ms [E: M per decayed event × 4.8] |
  | prep, post, record | 3–5 ms [E: M per event, scaled likewise] |
  | **total** | **35–60 ms** |
  | rwl_add PDF weights (passing events only) | +11–135 ms, depending on the number of PDF weights [E] |

  For comparison: 219 ms unfiltered and 74 ms filtered at 140 GeV as run. With MadSpin fixed, hvq becomes the
  largest cost.

## Investigation of the open effects

Requested after the first verdict ("investigate the two unexplained effects; they need not block the plan").
Budget: the 19 CPU-h left of the pilot's 40.

### Method card

**Open 1: ρ_wrong − LO splits by line shape.** On shell (t and W within 3 GeV of 172.5 and 80.4 GeV) it is
−0.00115 ± 0.00043; off shell it is +0.00170 ± 0.00066. The difference is 3.6σ.
- *Definition*: Δ_split = (ρ_wrong − LO)_on − (ρ_wrong − LO)_off, per W in the top frame, both charges, LO at the
  event's masses (`pwdiag2.py`).
- *Candidates, predictions and tests*:
  - (a) **Fluctuation.**
    - Prediction: an independent sample finds Δ_split consistent with 0. A real effect repeats at −0.0028.
    - Test, run first because it is decisive: 2.4M new unfiltered events (new seeds, half `tlep` and half
      `tbarlep`, fixed max weight F = 2 of the previous section). Expected error ±0.0006, so a real effect would show
      at about 4σ.
    - Also: the look-elsewhere count of the splits examined before this one was noticed.
  - (b) **MadSpin's reshuffle of the Powheg kinematics.**
    - Prediction: Δ_split grows with the size of the reshuffle R, the largest shift of a top pT between the
      undecayed and the decayed event (from `prod.txt`, `pwdiag3.py`). It vanishes for R → 0.
    - Test: Δ_split in bins of R, on the original and the new sample.
    - MadSpin on MadGraph tt̄+j LO events would test the emission part. It is made only if (a) and the R bins leave
      the effect standing.
  - (c) **The LO reference is wrong off shell** (event masses, b mass).
    - Prediction: full-chain LO samples, which have the exact off-shell matrix element, show the same split
      against the reference.
    - Test: `pwdiag2.py` on the MadGraph LO decay chain (`TTsemi_incl_notrunc0..4`, 2M events, m_b 4.7 GeV) and on
      vibegraph's full 2→6 SM events (`inclA_*`). MadSpin on MG LO already closes (on +0.00005 ± 0.00035, off
      +0.00011 ± 0.00054).
- *Validation*: the split statistic already separates hvq's own decays from LO. The replication uses the same code
  on new events.

**Open 2: tt̄ spin correlations.** D and C_kk with MadSpin decays are 4–6σ stronger than with hvq's own decays on
the same production (D −0.2332 ± 0.0013 against −0.2235 ± 0.0012).
- *Definition*: D = −3⟨cos φ⟩ and C_kk = 9⟨cos θ₁ cos θ₂⟩ (κ = 1 analysers, `pwana.py`), inclusive and in categories
  (`spincat.py`): m_tt̄, pT(tt̄), gg or not, and both tops and both W on shell.
- *Candidates, predictions and tests*:
  - (a) **Which is right.** No independent prediction exists at NLO-production kinematics with LO decays.
    - MadSpin is testable at LO. Prediction if it is right: MadSpin on MG LO equals the MG LO decay chain (and
      vibegraph) in D and C_kk within errors in every category. Test: `spincat.py` on the existing samples.
    - hvq's decays could be tested by raising the hard-coded bound of `ttdec.f` and rebuilding hvq. Feasibility is
      checked below.
    - Literature: the NLO value of the inclusive D at 13 TeV, as an order-of-magnitude anchor only, since the order
      differs.
  - (b) **hvq's hit-and-miss bound** (violated in 1.3 % of events). A violation clips the weight of the
    configurations with the largest decay weight.
    - Prediction: hvq's |D| is diluted most where the correlation is strongest (m_tt̄ near threshold, gg, small
      pT(tt̄)), and the dilution survives an on-shell selection.
  - (c) **Line shapes.** MadSpin cuts at ±15 Γ; hvq's decays have wide tails, and off-shell tops shift m_tt̄ and the
    rest frames.
    - Prediction: the difference vanishes when both samples are restricted to on-shell tops and W.
  - Test for (b) and (c): `spincat.py`, MadSpin against own decays, in the categories above.
- *Validation*: `spincat.py` reproduces `pwana.py`'s inclusive numbers on the same records. As a no-effect control,
  MadSpin F = 2 against MadSpin default on the same 50k events agrees.

*Cost*: replication 2.4M events ≈ 4–5 CPU-h; analysis jobs ≈ 1 CPU-h.

No separate design review was run for this card. It reuses the estimators of the pilot and only adds categories.

### Open 2: the spin correlations

Data: `S/scripts/spincat.py` in `S/scripts/job_inv.sh` (modes `o2a`, `o2b`); outputs `S/ana/inv/sc_*.txt` [M].

**(a) MadSpin's spin correlations are right at LO.** MadSpin on MG LO events (2.4M) was compared with the MG LO
decay chain (2M, MadEvent's full production × decay matrix element) in every category of the card:

| | MadSpin on MG LO | MG LO decay chain | difference |
|---|---|---|---|
| D | −0.2306 ± 0.0011 | −0.2295 ± 0.0012 | −0.0011 ± 0.0016 (−0.7σ) |
| C_kk | −0.3397 | −0.3384 | −0.0013 ± 0.0029 (−0.5σ) |
| D, m_tt̄ 350–400 GeV | −0.4859 | −0.4824 | −0.0035 ± 0.0036 (−1.0σ) |
| D, gg, m_tt̄ < 400 GeV | −0.6587 | −0.6577 | −0.0010 ± 0.0037 |
| D, on shell | −0.2317 | −0.2279 | −0.0038 ± 0.0023 (−1.6σ) |
| D, not on shell | −0.2296 | −0.2311 | +0.0015 ± 0.0023 |

- No category differs by more than 1.6σ.
- vibegraph's full 2→6 SM events (460k) agree with the decay chain too: D +0.0012 ± 0.0028.
- The Powheg difference, −0.0097, is 6× the error of this closure. So MadSpin's decay is exact at the level that
  matters here, on shell and off shell.

**Literature anchor** [cite-checked, arXiv:1907.03729, CMS 13 TeV dilepton, Table 3]. The parton-level D values are:
- measured: −0.237 ± 0.011;
- POWHEG v2 + Pythia8 (hvq with its own decays): −0.226;
- MG5_aMC@NLO FxFx with MadSpin decays: −0.233;
- NLO calculation of Bernreuther et al. [refs. 3, 4 there]: −0.243 (+0.003 −0.002).

The generators differ, so this is not a test. But the pattern is the same as ours: hvq's own decays give the weakest
correlation, MadSpin a stronger one, and fixed-order NLO the strongest. (CMS's C_kk has the opposite sign convention
to ours; only D is compared.)

**(b, c) The difference sits mostly in off-shell events, and it repeats.** Powheg+MadSpin was compared with hvq's
own decays on two independent pairs of samples:
- original: 1.65M MadSpin events against own-decay records `nom_0..3` (2M; `S/ana/inv/sc_pw.txt`);
- replication: 2.42M new MadSpin events against `nom_4..7` (2M; `S/ana/inv/sc_rep.txt`).

| Category (fraction of events) | D difference, original | replication | combined |
|---|---|---|---|
| all | −0.0097 ± 0.0018 (−5.3σ) | −0.0102 ± 0.0017 (−6.2σ) | −0.0100 ± 0.0012 |
| m_tt̄ < 350 GeV (0.008) | −0.164 ± 0.017 | −0.208 ± 0.015 | |
| m_tt̄ 350–400 (0.20) | −0.0164 ± 0.0040 | −0.0237 ± 0.0036 | |
| m_tt̄ 400–500 (0.37) | −0.0117 ± 0.0030 | −0.0076 ± 0.0027 | |
| m_tt̄ 500–700 (0.30) | −0.0044 ± 0.0034 | −0.0044 ± 0.0031 | |
| m_tt̄ > 700 (0.12) | −0.0020 ± 0.0053 | −0.0016 ± 0.0048 | |
| gg (0.69) | −0.0122 ± 0.0022 | −0.0121 ± 0.0020 | |
| not gg (0.31) | −0.0039 ± 0.0033 | −0.0063 ± 0.0030 | |
| pT(tt̄) > 100 GeV (0.18) | −0.0032 ± 0.0043 | −0.0074 ± 0.0039 | |
| **on shell** (t and W within 3 GeV; 0.49) | −0.0054 ± 0.0026 | −0.0039 ± 0.0024 | **−0.0046 ± 0.0018 (−2.6σ)** |
| **not on shell** (0.51) | −0.0131 ± 0.0025 | −0.0153 ± 0.0023 | **−0.0143 ± 0.0017 (−8.4σ)** |
| on shell, m_tt̄ < 400 GeV (0.11) | +0.0014 ± 0.0055 | −0.0092 ± 0.0050 | −0.0044 ± 0.0037 |
| on shell, m_tt̄ ≥ 400 GeV (0.39) | −0.0051 ± 0.0030 | −0.0004 ± 0.0027 | −0.0025 ± 0.0020 |

C_kk behaves the same way: −4.7σ and −6.4σ off shell, against −0.8σ and −0.7σ on shell. The D values themselves are
−0.2332 and −0.2348 with MadSpin, against −0.2235 and −0.2246 with own decays.

What this shows [M]:
- The difference repeats in the independent pair, at the same size: −0.0100 ± 0.0012 combined, 4.4 % of D.
- It is largest where the correlation is strongest: near threshold, in gg and at small pT(tt̄).
- Off shell, D is diluted by 6.6 % (−0.0143 ± 0.0017). On shell the dilution is 2.0 % (−0.0046 ± 0.0018).
- Near threshold on shell, where the correlation is strongest of all, the combined difference is −0.0044 ±
  0.0037. A 4 % dilution there would be −0.018, which is excluded at 3.7σ.
- **Surprise**: the on-shell residual of −2.6σ is not called consistent with zero. It is not resolved at this size.

**Interpretation** [E]:
- The card's line-shape candidate (c) fits the main part: the effect lives off shell.
- The bound candidate (b) is not separated from it by this test. The card assumed bound violations spread
  uniformly, but `ttdec.f` evaluates its ratio, full amplitude over the spin-summed product, with the production
  amplitude of the on-shell tops and the decay at the generated virtualities. The ratio, and with it the
  violations, can therefore concentrate off shell. A residual on shell fits (b) better than (c).
- In either case the defect is in hvq's decays. MadSpin reproduces the exact LO decay chain in the same off-shell
  category (+0.0015 ± 0.0023) and on shell (−0.0038 ± 0.0023).
- Hence: **MadSpin's correlations are the right ones, and hvq's own decays dilute D by 4.4 % (6.6 % off shell, 2.0 %
  on shell).** This is consistent with hvq's own-decay W helicity defect, which was also largest off shell
  (`powheg_pilot.md`).

**hvq rebuild with a larger bound: not done.**
- The gridpack ships binaries only, and the scratch area holds 6 of hvq's source files (`S/../powheg/src`).
- A rebuild needs the POWHEG-BOX-V2 core at the gridpack's revision 3987, fetched from the svn, and a build
  against the same LHAPDF, so that the shipped grids stay valid.
- Its result would separate (b) from (c) inside hvq. It would not change which decays to use, so it was not
  attempted.
- Counter from an earlier run (`powheg/out/nom_0/pwgcounters.dat`): 6281 bound violations in 500k events, against
  3.37M vetoed trials. The size of the clipped excess is not written anywhere.

### Open 1: the on-shell/off-shell split of ρ_wrong

**(a) Replication: the split does not repeat** [M]. Setup:
- 16 new jobs of 150k events plus a 20k pilot: 2.42M events, half `tlep`, half `tbarlep`, seeds 9001 and 9101–9116,
  no pre-filter.
- MadSpin ran with the fixed maximum weight of the previous section. A new `tbarlep` `ms_dir` was given the same
  values, 1.63e9 and 1.92e9 (`S/scripts/mk_msd.sh`; `mwpkl.py --setmax`).
- Events above the maximum: 647 of 2.42M = 2.7e-4, the same in both modes. Trials 13.52–13.65 per event.
- Outputs: `S/out/r/`, analysis `S/ana/rep/`.

| | ρ_wrong − LO, on shell | off shell | on − off |
|---|---|---|---|
| original (1.65M) | −0.00115 ± 0.00043 | +0.00170 ± 0.00066 | −0.00285 ± 0.00079 |
| replication (2.42M) | +0.00004 ± 0.00035 | −0.00079 ± 0.00054 | +0.00083 ± 0.00064 |

- If the original split were real, the replication would have seen −0.0028. It sees +0.0008, which excludes the
  original value at 5.7σ.
- The two samples differ from each other by 3.6σ. That is the original fluctuation measured against a sample
  without it.
- Nor do the other original surprises repeat:
  - 2⟨cos θ⟩ − LO is −0.00016 ± 0.00043 (original +1.8σ);
  - in the hadronic W, on − off is +0.0008 ± 0.0009;
  - in "t on, W off" ρ_wrong − LO is −0.0004 ± 0.0007 (original +2.8σ).

**Look-elsewhere count** [M, from the scripts]: before the on/off split was singled out, about 40 split
statistics had been examined:
- `pwdiag.py`: about 10 complementary subset pairs (charge of the hadronic W, lepton flavour, charm, line shape,
  emission, initial state, mass tail, pT(W) > 200 GeV, core) × 3 quantities;
- `pwmass.py`: 5 m_W bins × 2 quantities.

The local p of 3.6σ (3.2e-4, two-sided) then becomes a global p of about 0.013, or 2.5σ. The replication settles it
directly.

**Could the fixed maximum weight hide a real split?** [E, bounded] The replication differs from the original only in
MadSpin's maximum weight. That changes which events exceed the maximum: 2.7e-4 of events here, against 0.45–3.5e-4
in the original jobs. An event above the maximum is only under-weighted, and |ρ_wrong| per event is bounded by about
1, so for over-weights of order one the change can move the split by at most a few 1e-4, not by 0.0037.

**(b) Reshuffle size** [M] (`pwdiag3.py`, `S/ana/rep/d3_orig.txt`, `d3_rep.txt`; R in GeV):

| R | original, on − off | replication, on − off |
|---|---|---|
| < 0.5 | −0.0029 ± 0.0014 | +0.0003 ± 0.0011 |
| 0.5–2 | −0.0023 ± 0.0013 | −0.0001 ± 0.0011 |
| 2–5 | −0.0039 ± 0.0019 | +0.0017 ± 0.0016 |
| > 5 | −0.0013 ± 0.0025 | +0.0022 ± 0.0020 |

In the original, the split is already present where MadSpin hardly moved the event (R < 0.5 GeV), and it does not
grow with R. Candidate (b) is therefore excluded on its own data. MadSpin on MG tt̄+j was not made, since nothing is
left to explain.

**Conclusion on Open 1: a statistical fluctuation of the original sample**, about 2.5σ after look-elsewhere and
absent at 5.7σ in an independent sample. Candidates (b) and (c) are excluded by their own tests.

### Open 1, candidate (c): the off-shell LO reference

The same `pwdiag2.py` split on full-chain LO samples (`S/ana/inv/d2_chain.txt`, `d2_vg.txt`) [M]:

| Sample | ρ_wrong − LO, on shell | off shell | on − off |
|---|---|---|---|
| Powheg + MadSpin (original) | −0.00115 ± 0.00043 | +0.00170 ± 0.00066 | −0.00285 ± 0.00079 |
| MadSpin on MG LO | +0.00005 ± 0.00035 | +0.00011 ± 0.00054 | −0.00006 ± 0.00064 |
| MG LO decay chain (MadEvent) | −0.00225 ± 0.00038 | −0.00270 ± 0.00060 | +0.00045 ± 0.00071 |
| vibegraph 2→6 | −0.00025 ± 0.00080 | −0.00230 ± 0.00125 | +0.0021 ± 0.0015 |

- The MadEvent chain carries its known −0.0023 artifact (`answers_hardprocess.md`), but equally on and off shell.
- No LO sample shows a split of the Powheg sign. The reference at the event masses closes off shell to ±0.0007.
- **Candidate (c) is excluded** as the source of a −0.0028 split.

### W helicity with both samples

The verdict quantities on 4.07M events (8.1M W; `S/ana/sw_all_report.txt`, errors from the scatter of 82 samples) [M]:

| Both charges, top frame | original (1.65M) | replication (2.42M) | both |
|---|---|---|---|
| ρ_wrong − LO | −0.00026 ± 0.00041 | −0.00023 ± 0.00025 | **−0.00024 ± 0.00022** (−1.1σ) |
| ρ₀₀ − LO | −0.00051 ± 0.00075 | +0.00062 ± 0.00061 | +0.00016 ± 0.00047 |
| 2⟨cos θ⟩ − LO | +0.00103 ± 0.00057 | −0.00016 ± 0.00043 | +0.00032 ± 0.00035 |

ρ_wrong − LO is 11σ from hvq's own-decay value of +0.00243 ± 0.00010.

**The off-diagonal pattern repeats and is now significant** [M].
- In the top frame the replication alone gives χ² 28.2/16 (p = 0.030) against LO. The pulls: W⁺ Re D −3.0σ and
  Re S +2.7σ; W⁻ Re S −2.3σ.
- Both samples together: χ² 38.3/16 (p = 0.001), with W⁺ Re S +0.0015 (+3.4σ), W⁻ Re S −0.0013 (−3.8σ) and Re D
  −0.0021 (−2.7σ and −2.4σ).
- hvq's own decays show the same signs, larger (Re S +9.8σ and −5.4σ). MadSpin on MG LO does not (χ² 13.1/16).
- Legendre l = 3–8 stay null (χ² 7.1/12 in the replication).

These are interference elements of the W spin density matrix in the top frame. They vanish at LO, where QCD tt̄
tops are unpolarised. [E] They are a property of the Powheg production events, and the decays are not the cause:
both decay methods show them, and MadSpin's decay is exact at LO. One candidate is the small top polarisation that
NLO QCD produces (normal to the production plane), which feeds into these elements through the frame's x axis.
Test: the same elements against a prediction with the NLO polarisation, or in a Powheg sample with that
polarisation switched off. Until then these elements should not be read as a decay defect, nor as a known physics
effect.

## Not verified

- **Which hvq mechanism dilutes the spin correlations**: its off-shell decay or its hit-and-miss bound. Test: a hvq
  rebuild with a larger bound, which was not attempted.
- **The 2.0 % on-shell residual of D** (−2.6σ). It is not resolved at this sample size.
- **The origin of the off-diagonal Re S and Re D elements** (p = 0.001 combined). That they come from the NLO
  production, and perhaps the top polarisation, is an inference.
- **The look-elsewhere count of Open 1** is a count of the statistics examined, not a simulation of their
  correlations.
- **The fixed maximum weight.**
  - `tbarlep` got the `tlep` values. They gave 2.7e-4 events above the maximum in 1.22M `tbarlep` events of the
    replication, as in `tlep` [M].
  - On pre-filtered events the fraction above the maximum, 2.9 ± 0.9e-4, is close to the 3.5e-4 limit and rests on
    37 668 events.
  - The replication's helicity and spin correlations agree with the original's (default maximum weight), so they
    are a larger decay-distribution check than the 50k test.
- **PDF weights by `rwl_add`** were checked on the login node on 2000 events (identity of momenta and of subset
  weights). They were not run in a condor job, so the worker cost is an estimate.
- **Showering.**
  - Pythia was checked for energy-momentum conservation (10k events), messages and the POWHEG veto (2k events).
  - The W helicity after the shower was not measured on these events.
  - Herwig was not run on them; it needs `lheswap.py` for the b-first order.
- **The pre-filter null test's 2.6σ shape difference** (180–200 GeV) and the **+3.7σ pT(t_had) < 50 GeV excess**
  against hvq's own decays are unexplained. [E] The first is job-to-job scatter or a fluctuation, the second
  MadSpin's reshuffle.

## Batch use and reproduction

**CPU** (`condor_history`, user + sys, every job whose executable is under `S/`, `S/scripts/cpuall.sh`) [M]:
**27.75 CPU-h of the 40 budgeted**: 20.96 for the pilot and 6.79 for the investigation of the open effects. Nothing
was written to EOS; MG LO and own-decay records were read through xrootd. NFS scratch: 4.0 GB.

| Schedd, cluster | jobs | CPU-h | what |
|---|---|---|---|
| lpcschedd5 31347952 | 1 | 0.27 | first pilot, `max_running_process 1` trap, removed |
| lpcschedd5 31348238 | 1 | 0.71 | pilot pms_0 (150k) |
| lpcschedd5 31347954 | 18 | 0.03 | `singleW.py` sums of the own-decay records |
| lpcschedd5 31349511 | 1 | 0.06 | analysis job (`S/condor/ana.jdl`) |
| lpcschedd5 31349698, 31349749, 31349750 | 3 | 0.06 | on/off-shell diagnostics (`S/condor/diag.jdl`) |
| lpcschedd4 5195732 | 9 | 10.65 | main sample, `S/condor/q_main.txt` |
| lpcschedd4 5195927 | 4 | 3.54 | replacements, `S/condor/q_main2.txt` |
| lpcschedd5 31349647, 31349751, 31349818, 31349819, 31349824–6 | 40 | 5.65 | MadSpin cost tests |
| lpcschedd5 31350027, 31350030 | 17 | 6.65 | investigation: replication, 2.42M events (`S/condor/pmsx.jdl`, `q_pmr0.txt`, `q_pmr.txt`) |
| lpcschedd5 31350028–9, lpcschedd6 86808098–9 | 4 | 0.14 | investigation: analysis jobs (`S/condor/inv.jdl`) |

- **Two slow main jobs were removed and replaced.** 5195732.0 (pms_1, 300k) was running at 67 ms per event and
  5195732.5 (pmf_1, 600k) at 50 ms per event. They used 0.59 CPU-h each and left no output, so their logs did not
  survive. Cluster 5195927 replaced them with two 150k unfiltered and two 300k filtered jobs (pms_6, pms_7, pmf_5,
  pmf_6).
- **The MadSpin cost tests used 5.65 CPU-h against the ~5 asked for.** The first round of 50k-event jobs with the
  default estimate ran 10–70 min each before they were removed (2.81 CPU-h), and two rounds were discarded
  because of the double-scaling bug in `mwpkl.py` (0.36 CPU-h).

**Reproduction.** Every path is under `S/`.
- **Main sample.**
  - Run `condor_submit condor/pms.jdl qfile=condor/q_main.txt` (and `q_pilot.txt`, `q_main2.txt`). The job script
    is `scripts/job_pms.sh`; its arguments are tag, index, number of events, seed, mode, keep and pT cut.
  - Outputs go to `out/TAG_IDX.tgz`, unpacked in `out/x/`.
- **Analysis.**
  - Run `condor_submit condor/ana.jdl nown=… filtspec=…` (`scripts/job_ana.sh`: `singleW.py` on 50k chunks,
    `msextra.py`, `pwdiag.py`, `pwmass.py`, `pwana.py`, `filtcheck.py`), unpacked in `ana/a1/`.
  - Then run `scripts/sw_report.sh` (report `ana/sw_pms_report.txt`).
  - Diagnostics: `condor/diag.jdl label=… inputs=…` (`pwdiag2.py` included).
- **Pre-filter.** `scripts/run_prefilter.sh` writes `ana/prefilter_main.txt`. `scripts/spec.py` writes
  `ana/spec.txt`. The planted defect for `filtcheck.py` is `scripts/t_filtcheck.sh`.
- **Costs.** `python3 scripts/costs.py out/x/*` writes `ana/costs.txt`.
- **Shower checks.** `scripts/t_shower_fix.sh` and `scripts/t_shower10k.sh` (`msshower.cc`, `xshift.py`).
- **MadSpin cost.**
  - Probes: `condor/mwp.jdl` with `q_mwp1.txt`.
  - Fixed maximum weight: `scripts/sub_mw3.sh`, with `condor/mw.jdl`, `mwpf.jdl` and `mwp.jdl` and the queue files
    `q_mw3.txt`, `q_mwpf.txt` and `q_mwp3.txt`.
  - Summary table: `scripts/mwsum.sh`.
  - Physics check: `scripts/t_mwphys.sh`.
  - Inputs: `scripts/mk_mwinput.sh` and `scripts/lhecut.py`.
  - The stored estimate is `runs/mwtest/msd.tgz`.
- **Investigation of the open effects.**
  - Fixed-max-weight directories for both modes: `scripts/mk_msd.sh` (login, 1 min).
  - Replication: `condor_submit condor/pmsx.jdl qfile=condor/q_pmr.txt`. `job_pms.sh` reuses a transferred
    `msd_MODE.tgz`.
  - Unpacking: `scripts/stage_prod.sh`.
  - Analyses: `scripts/sub_inv.sh MODE` with MODE `o2a`, `o2b`, `o2r` or `rep` (`job_inv.sh`, `spincat.py`,
    `pwdiag2.py`, `pwdiag3.py`). Outputs are unpacked in `ana/inv/` and `ana/rep/`.
  - singleW reports: `scripts/sw_report_rep.sh`.
  - Literature: `literature/.cache/1907.03729/text.txt` (Table 3) in the worktree.
