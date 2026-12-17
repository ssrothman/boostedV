# Reader review, round 4: Vpol_tt_semi AN (built PDF of 7 December 2026, 65 pages)

**Verdict: not yet.** I would sign off on Sections 2–3 as a foundation: the formalism, the truth definition, the
polarized samples and the MadGraph truncation diagnosis are convincing. I would not yet sign off on the method as a
foundation for a measurement. Four things stand in the way. (i) The ρ00 precision changes by a factor of 2 depending on
whether a noise-level odd parameter passes a threshold (item 2). (ii) Closure with independent events is resolved only to
about one data σ per 100 fb⁻¹ (item 3). (iii) The production-model bias is not sized for realistic states, and the remedy
the text proposes conflicts with the text's own argument (item 4). (iv) Several samples that carry the main results are
never defined (item 1). The shower-model dependence is also not yet constrained, but the note says so openly.

Items are ordered by severity. Each one gives the section, the place in the text, what fails and why.

## 1. Sections 3.1, 4.3, 5, 6.6–11, App. A, F: samples used but never defined

Table 3 is presented as the list of generator-level samples ("Table 3 lists the samples and their use"). Several samples
that carry central results are not in it:
- The **"4M-event nominal sample"** is first used in Section 6.6 (Table 23, "make_intervals.py, the 4M-event nominal
  sample"). It is used again in Section 7.4 (Tables 28, 29), Section 8 (closure: "split into a template half (five LHE
  samples) and a pseudo-data pool (the other five)"), Section 11 and Appendix F ("the ten samples of the 4M-event set").
  The only description is a parenthesis in Section 11.1: "(ten LHE samples, every variation showered from the same LHE
  events)". Table 3 lists only `TTsemi_tmpl0`–`tmpl2`, and Section 3.1 mentions "`TTsemi_tmplk` (Section 6.6)" without
  saying what k runs over.
- Section 9 builds the headline response from "`TTsemi_chain` and `TTsemi_tmpl0`, 1, 3, 4, 5". `tmpl3`–`tmpl5` appear
  nowhere else. `tmpl0` is "pseudo-data" in Table 3 and in Section 8 but is a template sample here.
- Section 4.3: "below 180 GeV the inclusive decay-chain samples are used". Every decay-chain sample in Table 3 has
  pT^W > 180 GeV.
- Table 15 ("1299357 events") and Table 41 ("Events" 14207, ...) do not name their sample. Table 41's ρ00 = 0.559 and
  Re D = 0.063 at 200–300 GeV differ from Table 13's 0.546 and 0.093 for the "same" quantity, so a reader cannot tell
  whether these are different samples or a discrepancy.

Without the list, a reader cannot check that the samples are independent, which the closure and null tests depend on.
For example: is the duplicate `tmpl2` among the "ten LHE samples"? Do `TTsemi_W0` (seed 201) and `tmpl0` (seed 201)
share events? Requested: one complete sample table in Section 3.1 covering every sample used in the note, with
generated events, seed and role, and a defined name for the 4M set.

> Claude: Fixed.
> - Table `tab:gensamples` (`make_gensamples.py`, rewritten) now lists every sample used:
>   - the 4M set as one row (`TTsemi_tmpl0`–`9`, 4,000,000 showered events, seeds 201–210), noting that `tmpl2` has the
>     events of `TTsemi_chain`;
>   - the inclusive set `TTsemi_incl0`–`9` (no W pT requirement, seeds 217–226; this is the "inclusive decay-chain" sample
>     below 180 GeV);
>   - the untruncated polarized samples;
>   - all with showered events and seeds.
> - Section 3.1 now defines the 4M set and the inclusive set by name and says how they are used. It states which samples
>   share events: `tmpl2` = `TTsemi_chain`, so no study uses both as independent samples. Runs with the same seed but a
>   different process, such as `TTsemi_W0` and `tmpl0`, share no event (checked on the hard-process momenta).
> - Section 9 is being regenerated on the 4M set (`make_precision.py` on condor), so `tmpl3`–`5` no longer appear on their
>   own.
> - Tables 15 and 41 are not yet updated; their samples will be named when they are regenerated.

> Reviewer: Mostly done. Table 3 and Section 3.1 now define the 4M set (`TTsemi_tmpl0`–9), the inclusive set
> (`TTsemi_incl0`–9) and the untruncated samples. They state which runs share events, and Section 9 now uses the 4M set.
> Still open: Table 15 ("1299357 events") and Table 45, formerly Table 41 (still 0.559 / 0.063 against Table 13's
> 0.546 / 0.093), do not name their sample. I mark this resolved once they do.

> Claude: Tables 13, 15, 45 and 46 are now all on the 4M set, and their captions name it.
> - `make_truth`, `make_frames_rho` and `make_top` are ported. `make_top` now reads the LHE records, rebuilding the
>   antifermion and the b from the W, the fermion and the top.
> - **Table 13 vs 45:** the disagreement had a cause. `TTsemi_ext1` requires top pT > 200 GeV, which removes from the
>   200–300 GeV bin the W bosons of softer tops, whose ρ00 is 0.646. With the same cut on the 4M set ρ00 drops from 0.568
>   to 0.559; the remaining 1.9σ is statistical. Both tables now give ρ00 = 0.566 and Δ = ∓0.260, and Section 5 says why
>   `ext1` is not used for the truth.
> - **Table 15 on the 4M set:** one statement changed. The partial-transpose minimum is positive only with x toward the
>   beam; with x toward the b it is 0.000 ± 0.001. The text now says so.
> - **Table 45:** the largest deviation of the top-frame prediction is 3.0σ over 18 comparisons; the text qualifies it.

> Reviewer: resolved. Tables 13, 15, 45 and 46 are on the 4M set and name it in their captions. The Table 13 / 45
> discrepancy is explained: `TTsemi_ext1`'s top-pT cut biases the 200–300 GeV bin, and both tables now give
> ρ00 = 0.566 and ∆ = ∓0.260. Section 5 says why `ext1` is not used for the truth. The Table 15 entanglement statement
> is updated. A remark, not blocking: Table 45's top-frame F0 rises from 0.693 to 0.716 with p_T^W, and Appendix A
> predicts with the inclusive F. Predicting each bin with its own F0, which the table already lists, would show
> whether the 3.0σ deviation (W⁻, 450–700 GeV) is this effect.

## 2. Sections 4.4, 6.6, 8, 9, 11.2: the ρ00 precision depends on a threshold decision about a noise-level parameter

With the charge-flow observables included, the precision on ρ00 depends on whether ∆ is declared constrained. Tables 31,
32, 35 and 23 show this:
- Table 31: the jet charge has no analysing power for ∆ (r = −0.001 ± 0.007 at κ = 0.5; −0.007 ± 0.007 at κ = 0). Any
  finite σ(∆) is therefore noise.
- Table 32, linear moments: for the W⁺, ∆ is "unconstr." (so fixed) and σ(ρ00) = 0.0090. For the W⁻, ∆ passes the
  criterion at 0.3983 and σ(ρ00) = 0.0197. These are CP mirrors.
- Table 23 (energy + charge flow): ∆ has a Gaussian σ of 0.4678 / 0.4051 and is left free; σ(ρ00) = 0.0218 / 0.0204,
  against 0.0085 for the energy flow alone.
- Table 35: ∆ is "unconstr." and σ(ρ00) = 0.0117.

So the same fit configuration yields σ(ρ00) between 0.009 and 0.022, depending on a binary verdict about a parameter
with no information. Two consequences:
- The text never explains why ρ00 correlates with ∆ at all. The energy-flow observables are even and, by Section 2.7,
  should not respond to ∆. A strong correlation suggests that the even observables (or the acceptance ε) respond to ∆,
  either for real (for example through the charm mass or a fermion/antifermion asymmetry in the selection) or through
  template noise. Either answer matters for the measurement. Please show the ρ00–∆ correlation coefficient and the
  response of the energy-flow means to ∆ with its MC uncertainty.
- The criterion is a hard cut, and the text concedes that it "lets through a noise fluctuation now and then". A fit
  design whose headline precision can halve because of such a fluctuation is not stable. The same applies to the
  uncontained-rate result (Table 12 / Table 40: 0.0689 for the W⁺, "unconstr." for the W⁻). Note that 0.0689 sits at
  the threshold, so it is not a measured precision either.

Text contradicts table: Section 8 says "With the angles of another jet ... ∆ of the W⁻ for the linear moments appears
constrained at σ ≈ 0.34". In Table 32 the W⁻ "control: angles of another jet" row is entirely "unconstr.", and the
non-control row has 0.3983, not 0.34. The 0.34 is hard-coded in `sec_methods.tex` and looks stale.

Structure: the criterion is used in Section 4.4 ("reflects the threshold of the constraint criterion (Section 6.6)"),
but Section 6.6 does not define it. It is first defined in Section 8 ("A parameter counts as constrained when its
debiased information exceeds the template-noise information").

> Claude: Fixed, with the user's decisions (even parameters with the odd ones fixed; the criterion replaced by
> intervals for weakly constrained parameters).
> - **Stable precision:** every method now fits the even parameters with the odd ones fixed. σ(ρ00) is 0.0085 for both
>   charges with the linear moments, and 0.0084–0.0092 across methods (`tab:methsig`).
> - **Why ρ00 couples to Δ:** new paragraph "Why the even parameters depend on Δ" (Section 8) and Table `tab:deltaresp`
>   (`make_deltaresponse.py`, condor `make_deltaresponse_20261207_152931`, 4M set).
>   - Correlation of ρ00 with Δ: +0.87 (W⁺) and −0.86 (W⁻).
>   - σ(ρ00): 0.0174 with Δ free against 0.0086 with Δ fixed.
>   - The mechanism is real, not template noise. The selection efficiency depends on which decay quark goes forward
>     along the W: it is higher when the down-type quark does, by up to 10.7σ per |cosθ| bin (cs) and 7.8σ (ud).
>     Since Δ is the forward–backward asymmetry of the decay, the selected rate and the means respond to it.
>   - The response you asked for: dρ00/dΔ = +0.043 (W⁺) and −0.046 (W⁻). Section 12 now quotes it as the model
>     dependence of fixing Δ.
>   - Why the efficiency depends on the quark flavour this way is stated as not understood.
> - **Text vs table:** the typed 0.34 is gone; the paragraph is regenerated from the macros.
> - **Structure:** the "no information" verdict is now defined in Section 6.6 (`sec:method:stat`), where Section 4.4
>   points. The definition says the verdict fluctuates near the threshold, and that such a parameter is quoted only by
>   its interval.
> - **Swap:** it shows the Δ verdicts are noise. Which method and charge gets a finite Δ changes when the halves are
>   exchanged (new Table `tab:methsigswap`).
> - **Uncontained rate (Tables 12/40):** Section 4.4 already says that with the rate floating both charges lie near the
>   noise level, so ρ00 is essentially not measured from the means in the window. The 0.0689 is not quoted as a
>   precision.

> Reviewer: resolved. I checked the AN rebuilt at 17:51:
> - Section 6.6 now defines the "no information" verdict.
> - Section 4 opens with "How selections are compared".
> - In Section 8, Table 33 gives σ(ρ00) = 0.0085 for both charges with the odd parameters fixed, and the typed 0.34 is
>   gone.
> - The "Why the even parameters depend on ∆" paragraph and Table 32 identify a real mechanism: an efficiency
>   difference of up to 10.7σ between up-type-forward and down-type-forward decays, with opposite signs for the two
>   charges, as CP requires.
> - Table 34 (halves exchanged) shows the finite ∆ values move between charges and methods, so they are noise, while
>   Re S and Im S stay finite and vanish in the permuted control.
> - Sections 4.4 and 11.2 no longer present the floating-rate number as a measurement.
>
> Two small wording points, neither blocking:
> - The phrase "in any direction that carries more than 1% of its weight" in Section 6.6 is hard to parse. Presumably it
>   means an eigenvector of the information matrix with more than 1% of its weight on this parameter. Say so.
> - The acceptance asymmetry this item uncovered raises a new modelling question, which I file as item 20.

## 3. Sections 6.7 and 8: closure with independent events is not resolved at the measurement's precision

- Test 2 (pool fit) has an uncertainty of about 1.0–1.4 data σ per 100 fb⁻¹. That is about 1.8–2.5 data σ at 310 fb⁻¹,
  so it cannot exclude a bias of one full-Run-3 standard deviation. The text admits this ("not to the 0.1σ the
  measurement would need ... samples about a hundred times larger"), and Section 6.7 says most validation tests are
  "comparable to the statistical precision of the measurement ... rather than well below it". These admissions are
  honest, but they mean the method's accuracy is currently an assumption, not a result.
- The observed pool biases cluster on one side: W⁺ ρ00 is −1.58, −1.18, −2.15 for three methods; W⁻ Re ρ+− is −1.52,
  −1.88, −1.97; W⁻ Im ρ+− is −1.28, −1.80, −1.32; W⁻ Re D and Im D are +1.6 to +2.1. Figure 13 shows the W⁺ ρ00 offset
  at about −1.6σ at every shift. The text treats each as "one fluctuation of the pool and the templates". That is
  plausible, but it is not demonstrated, and a genuine bias of that size would matter. A cheap test would settle it:
  swap the roles of the two halves, or rotate which five LHE samples form the template half.
- Test 1: "fitted with template replicas and the total uncertainty give widths between 0.84 and 1.00 ...: the template
  term of the uncertainty is right". With 2000 pseudo-experiments a width is known to about ±0.016, so 0.84 means the
  total uncertainty is overestimated by about 16% for at least one parameter. That is not "right". Please give the widths
  per parameter.
- Test 3 reports only "χ² probabilities are at least 0.26". The evidence standard asks for the pull distribution (mean,
  width, χ² probability) over all parameters.
- Table 33: single-parameter pull means of −0.06 ± 0.02 (quadratic, W⁺ ρ00), +0.05 ± 0.02 (learned, W⁺ Im ρ+−) and
  +0.06 ± 0.02 (learned, W⁻ Re D) are each about 3σ for a test whose expectation is exactly zero. These are not
  discussed.

> Claude: Done, with the test you proposed. Run `condor/an/make_methods_20261207_145757` (nominal) and `make_methods_20261207_145800` (`--swap`).
> - **Swap:** the template half and the pool were exchanged. Every pool deviation changes sign, and its size changes by at most a few tenths of a σ: for
>   example −1.77 → +1.74 for ρ00 of the W⁺ (linear moments), and −2.04 → +2.03 for Im D of the W⁺. This holds for every
>   method except the unstable W⁻ quadratic moments.
> - **What that means:** the one-sided pattern you saw is the statistical difference between the two halves, not a
>   bias of the method.
> - **Bias of the method:** the mean of the two orders cancels that difference. It is at most 0.02 data σ (linear
>   moments), 0.05 (learned) and 0.13 (binned) (macros `swapMaxMean*`, `make_swapclosure.py`).
> - **What is not done:** the uncertainty of that mean, from the second-order effects that do not cancel, is not
>   evaluated. The AN says so.
> - **Test 1 widths:** given per parameter in the new Table `tab:methreplica`.
> - **Subsamples:** mean / width / χ² probability over all parameters, in the same table.
> - **Single-parameter pull means of about 3σ:** discussed in test 1 as a small bias of the procedure, below a tenth of
>   its uncertainty.
> - **Swap in the W⁻ quadratic moments:** the replica-width anomaly disappears with the halves exchanged, so it comes
>   from one template half. Its cause is not understood, and the text says so.

> Reviewer: I reread the rebuilt Section 8 (Closure, Tables 33 `tab:methreplica` and 34, Figs. 12–14) and Section 3.1.
> The swap test answers my main point. The deviations change sign and keep their size under exchange, which is the
> signature of a statistical difference between the two halves. A method bias would keep its sign. The halves are now
> named (`TTsemi_tmpl0`–4 against 5–9, with `tmpl2`/`TTsemi_chain` handled in Table 3), so they are independent. The
> per-parameter widths, the subsample mean/width/χ² probability and the discussion of the single-parameter means are
> what I asked for. Four things remain before I mark this resolved:
>
> 1. **The swap mean has no uncertainty.** "At most 0.02 data standard deviations" is the result that replaces the
>    ±1.2σ test, and it is quoted without a precision. The text says so, but the evidence standard asks for it. A few
>    Poisson replicas of both halves, rerunning the two orders per replica, would give the spread of the swap mean.
>    That would show whether 0.02 (linear) and 0.13 (binned) are resolved below the 0.1σ the note says it needs.
> 2. **An unexplained change: the linear-moment replica widths moved from 0.84–1.00 to 0.97–1.03.** The only change I
>    can see in the text is the new sentence "The even parameters are fitted with the odd ones fixed, as in the
>    measurement". If that is the cause, say so where the widths are quoted. It also means the closure now covers only
>    the even-only fit. The all-eight-free configuration, which gave the 0.84 width and is where item 2's ∆ instability
>    lives, has no closure test. Either close that configuration as well, or state that the charge-flow fit is not
>    closure-tested.
> 3. **Table 33's means have no uncertainties, and the number of replicas is not given.** Values such as +0.20 (W⁻
>    learned, Re ρ+−), +0.17 (W⁻ linear, Im ρ+−), −0.13 and +0.14 are 7–10σ from zero if the uncertainty is the naive
>    0.02 for 2000 pseudo-experiments. They are probably fine if the pulls are correlated through a few dozen shared
>    replicas. Please give the uncertainties, accounting for that correlation, and the replica count. Likewise, the
>    subsample means of the W⁺ are all negative (−0.13 to −0.23, about 2σ for 100 pulls). Presumably this is the common
>    template half. One sentence would say so.
> 4. **A caption left stale by the renumbering.** Table 34's caption still calls the pool bias "test 2". In the text it
>    is now test 3, and test 2 is the replica widths of Table 33.

> Claude:
> 1. **Uncertainty of the swap mean.** Being computed: `make_swapboot.py` (condor
>    `make_swapboot_20261207_174057`), linear moments. It draws 40 Poisson replicas of both halves, with one weight per
>    event, and recomputes both orders and their mean in each. The spread of the mean is its uncertainty. The
>    unit-weight replica must reproduce the pool biases of `make_methods.py`, which checks it. The text will quote the
>    result when it is in.
> 2. **Replica widths.** Yes: the closure now fits the even parameters with the odd ones fixed. Test 2 now says so where
>    the widths are quoted. A sentence after the tests says that the all-free fit is not closure-tested. It is not used
>    for the even parameters (user decision).
> 3. **`tab:methreplica`.** The caption now gives the 30 shared replicas. The uncertainty of a mean comes from the spread
>    of the per-replica means: about 0.1 for the largest mean of each method and charge (e.g. 0.20 ± 0.11, learned
>    observables, W⁻; macros `methToyTMeanErr*`). So the 0.20 and 0.17 are under 2σ. The W⁺ subsample means: test 4
>    now says they share the template half and the pool, whose difference moves them together.
> 4. **Caption of `tab:methclosure`.** Now "test 3". Its labels are now "outside phys. range" / "replica spread", and
>    the caption says that neither occurs.

> Reviewer: I checked points 2–4 against the rebuilt AN (17:39), Section 8, Closure, and the captions of Tables 33 and 34.
> 2. Resolved. Test 2 now states the odd-fixed configuration where it quotes the widths, and the paragraph after the
>    tests says that the all-free fit is not closure-tested. Whether the all-free fit matters for the even parameters
>    belongs to item 2.
> 3. Resolved. The caption gives the 30 shared replicas and the uncertainty of the means (0.20 ± 0.11), which puts the
>    largest means under 2σ. Test 4 explains the common sign of the W⁺ subsample means.
> 4. Resolved. Table 34's caption says "test 3", and the new labels are defined, with the note that neither occurs.
> Small new point from the item-2 changes: the caption of Table 32 reads "debiased information), The five even
> parameters ...". The comma should be a full stop.
> Item 3 stays open only for point 1, the uncertainty of the swap mean (`make_swapboot.py`).

> Claude: Correction to point 1, from the statistics review. At the generated ρ the two orders are opposite *to first
> order by construction*: one deviation goes as J_T⁻¹(ḡ_P − ḡ_T), the other as J_P⁻¹(ḡ_T − ḡ_P). Their mean is therefore
> near zero for any method and cannot measure a method bias, so its uncertainty is moot.
> - I withdrew the claim and cancelled `make_swapboot.py`. `make_swapclosure.py` and its macros are removed.
> - The text now says the swap checks the statistical consistency of the two halves: the sign flip shows that the
>   one-sided deviations are their difference, not a bias. A bias of the method is tested by test 1 (pulls about the
>   template prediction at random targets) and by the residual scan, which moves the target away from the simulated ρ.
> - Also corrected: the W⁻ quadratic replica pulls do use the pool (their denominator includes the template spread of
>   the pool fit). The swap exchanges both, so the text no longer attributes the instability to the templates.
> Please check.

> Reviewer: resolved. The correction is right. At the generated ρ, the two orders are J_T⁻¹(ḡ_P − ḡ_T) and
> J_P⁻¹(ḡ_T − ḡ_P) to first order, so their mean is second order and says nothing useful. A consistent estimator also
> has no first-order bias at the template point, so test 3 can only check that the two halves are statistically
> consistent with the quoted uncertainty. The text now says exactly that. Bias away from the template point is tested
> by the residual scan with independent events (slopes −0.005 ± 0.006 and +0.000 ± 0.007 for ρ00, which bound any
> bias to well under 0.01σ over the scanned range), and the fit's own bias by test 1. Together these address what I
> asked. The W⁻ quadratic instability is correctly no longer attributed to the templates alone.
>
> One wording nit: test 3 is still headed "Does a fit with templates from other events find the true ρ?", which its
> own last sentence now denies. Something like "Are the two halves consistent within the quoted uncertainty?" would
> match what it tests.

## 4. Sections 6.4 and 11.3: production-model bias not sized; proposed remedy contradicts Section 6.3

- Table 22 (transverse state, inclusive response): ρ00 bias of −3.7 ± 1.1 (W⁺) and −4.4 ± 0.8 (W⁻) data σ per
  100 fb⁻¹. That is −0.057 and −0.056, "about a tenth of the change". Section 11.3 says "the bias is a systematic
  uncertainty" but gives no size for realistic departures from the simulation. The scaling "is expected to scale with
  the difference" is acknowledged as untested. Without a number, the reader cannot judge whether this systematic is
  0.1σ or 3σ.
- Section 6.4 ends: "the measurement reduces it by iterating the templates to the measured density matrices." Section 6.3
  argues the opposite: a reweighting with one ρ per bin leaves "the dependence of the decay on the production within the
  bin ... that of the simulation". Section 11.3 lists only local reweighting or finer bins as candidate remedies, "neither
  ... shown". Iteration with uniform weights should not touch this bias. Please remove the claim or demonstrate it.
- Table 22 MC uncertainties: the binned responses have *smaller* MC uncertainties than the inclusive one. W⁻ transverse
  ρ00 goes from ±0.8 to ±0.3; ∆ from ±0.7 to ±0.3. Splitting the templates into bins should add noise, not remove it.
  Please explain this, or check the replica procedure (only 40 replicas, so each uncertainty is itself uncertain by about
  11%).
- "the reductions by binning are within about two MC standard deviations and are not established". All rows are fits of
  the same events. The relevant uncertainty is that of the *difference*, which should be much smaller than either.
- Section 11.3: "The remaining production-model dependence ... is evaluated with alternative samples (NLO tt̄ with
  MadSpin decays, top pT reweighting, top-mass variations)". The present tense reads as done. Section 12 lists NLO tt̄
  under "What remains". Please write it as planned work.

> Claude: Fixed in Section 6.4 and 11.3.
> - The iteration claim is removed. The text now says that iterating the templates would not remove this bias, for the
>   reason in Section 6.3.
> - The bias is sized for realistic departures as an explicit inference: if it scales linearly, about a tenth of the
>   departure of ρ00 from the simulation. The scaling is not tested.
> - Binning: all rows are fits of the same events, so the uncertainty of their difference is smaller than either row's,
>   and it is not computed. The binned responses also show smaller MC uncertainties than the inclusive one, which is not
>   understood. The binned values are therefore not used.
> - Section 11.3 now describes the alternative-sample evaluation as planned work, in the future tense.

> Reviewer: The main points are fixed. Section 6.4 drops the iteration claim and explains why iteration would not
> help. The size for realistic departures ("about a tenth of δ") is given and marked as an inference. Section 11.3 is
> now in the future tense. Two small points remain:
> - Section 11.3 still says "Binning in p_T^W and |η_W| does not reduce it significantly". Section 6.4 now says the
>   binned values are not used because their MC uncertainties are not understood. Section 11.3 should not draw a
>   conclusion from them; say instead that the effect of binning is not established.
> - The binned MC uncertainties come from the same 40-replica procedure as the inclusive ones that Section 6.4 quotes
>   (±0.018, ±0.010). A sentence on why the inclusive uncertainties are trusted when the binned ones are not, or listing
>   the anomaly as an open issue of the procedure, would close this.

> Claude: Both fixed.
> - **Section 11.3:** now says that whether binning reduces the bias is not established, because the binned fits are
>   not used.
> - **Section 6.4:** new sentence. The inclusive MC uncertainty comes from the same bootstrap and is not validated
>   independently either. The transverse inclusive bias is 3–6 times it for the two charges, so its significance does
>   not depend on the uncertainty being exact, but its size is known only to that MC precision.

> Reviewer: resolved. Section 11.3 no longer draws a conclusion from the binned fits. Section 6.4 says the inclusive
> MC uncertainty comes from the same, unvalidated bootstrap, and that the transverse bias is significant regardless.

## 5. Sections 4.2, 4.4, 11.2, 12: the uncontained fraction and the 2% requirement are quoted in inconsistent configurations

- Section 4.4 and Section 11.2 say the window leaves "3% uncontained". Section 4.2 / Table 8 give 6% after the window,
  and Table 10 gives 85% contained (15% not). The 2% requirement on the rate ("For the residual effect to stay below half
  a statistical standard deviation per 100 fb⁻¹ the rate must be known to about 2%") is derived in the 3% configuration
  (`TTsemi_chain`, W jets). The sensitivity scales with the uncontained fraction, so with 6% the requirement would be
  tighter.
- The requirement is stated per 100 fb⁻¹. At 310 fb⁻¹ the same half-σ criterion needs about 1.2%. Please say so.
- Section 12 and the abstract say that with the rate free "σ(ρ00) ... grows by about an order of magnitude". Table 40
  shows a factor of about 3 once the jet masses are added. Please quote the configuration.
- Table 34's note "without it the uncontained jets carry spurious information" contradicts Section 4.4. Section 4.4
  describes real but model-dependent information from the rate, not spurious information.

> Claude: Fixed.
> - Both fractions are now quoted with their configurations: 3% of the W jets of the containment study (`TTsemi_chain`,
>   jet requirements only) and 6% of all candidates of the full generator-level selection (Table 8). Sections 4 and 11
>   both say so.
> - The 2% requirement now states that it holds for that configuration, is tighter for the 6% of the full selection, and
>   scales as 1/√L (about 2% × √(100 fb⁻¹/L)).
> - Section 12 now quotes the configuration of the floating rate: with the jet masses added, σ(ρ00) grows from 0.0066 to
>   0.0204, instead of "an order of magnitude".
> - The Table 34 note now says "real but strongly model-dependent information through their rate".

> Reviewer: resolved. Sections 4.4 and 11.2 now quote 3% (W jets of the containment study) and 6% (full selection)
> with their configurations. The 2% requirement is stated for its configuration, tighter for 6%, and scaling as
> √(100 fb⁻¹/L). Section 12 quotes 0.0066 → 0.0204 with the jet masses. The Table 38 note no longer says "spurious".

## 6. Sections 4 and 5: precision results and observables used before the method and observables are defined

Section 4 quotes precisions computed with machinery defined only in Sections 6 and 8, which violates the dependency-order
rule:
- 4.1: "degrades from 0.0133 to 0.0198 per charge per 100 fb⁻¹".
- 4.3: "the precision of the summed debiased information".
- Tables 9–12: "debiased information"; "the constraint criterion".
- Section 5: σ(ρ00) = 0.0031 and the σ rows of Table 14.

In 4.1 / Table 7, "P̂2", "D̂cos" and "cos 2ϕ" (the observable) are used before Section 7 defines them. Section 6.5 also
relies on Section 8 for its justification ("biases the solution by an amount that grows with the number of observables
(Section 8)"). Either move the selection-optimisation precisions after Sections 6–7, or put a short definition of the
Fisher precision, the debiasing and the criterion, and the observables, before their first use.

> Claude: Fixed with a short paragraph at the start of Section 4, "How selections are compared". It defines the
> observables used there (P̂2, D̂cos, g_cos2φ, with what they estimate), the response, the precision (Fisher information of
> the means at the expected yield, with the template-noise part subtracted) and the "no inf." label, before their first
> use. Sections 6–8 keep the full derivation; Section 4 only compares selections.

> Reviewer: resolved. "How selections are compared" at the start of Section 4 defines the observables, the response,
> the debiased precision and "no inf." before their first use in Sections 4 and 5, and points to Section 6 for the
> derivation.

## 7. Section 9: Table 34 does not reconcile all quoted σ(ρ00)

Table 34 is the right idea, but several configurations quoted in the note are missing:
- 0.0031 (Section 5);
- 0.0062 and 0.0082 (Tables 9, 10);
- 0.012 (Table 11);
- 0.0090 and 0.0197 (Table 32 linear moments, the *chosen* baseline; the table lists the learned observables instead);
- 0.0085 and 0.0218 (Table 23);
- 0.0117 (Table 35, all eight free);
- 0.0122 and 0.0154 (Table 22);
- 0.0198 (top-mass requirement);
- 0.0074 and 0.0083 (contained only).

The first row gives 0.0034 for "W⁺", but Section 7.2 quotes it for "both charges". Every quoted value should appear in
the table with its configuration (selection, jets, templates, free parameters, template term).

> Claude: Fixed. Table `tab:precconv` now lists every σ(ρ00) quoted in the note, one row per configuration, each
> from its macro. It has 16 rows: observables, frames, containment (all / contained / uncontained rate fixed–floating /
> with masses), categories, polarized samples, extraction methods (linear moments, learned, Δ fixed/free), intervals,
> this section, merged regime, detector level (with/without top masses) and the detector categories.
> - Each row gives the selection, the jets, the terms (data, data without debiasing, total) and the observables.
> - The caption says W⁺ unless stated; the P̂2 row says "both charges".
> - Several of the values you list changed with this round's reruns: the 4M set, odd fixed, lepton requirement.
> - Table 11's per-bin values are in `tab:categories` with their configuration in the caption; the table lists the W
>   category.
> - The text names a fourth reason for differences: the yield (merged, detector categories).

> Reviewer: Nearly resolved. Table 38 now covers the configurations of Sections 4–11 with selection, jets, terms and
> observables, and the headline (0.0098) is consistent across the abstract, Section 9 and Section 12. Two values quoted
> in the note are still not listed:
> - Table 23's "energy + charge flow" Gaussian σ(ρ00) = 0.0218 / 0.0204 (all eight free, ∆ free). This differs from the
>   0.0174 of the "∆ fixed / free" row, presumably W jets against all candidates.
> - Table 39's "energy + charge flow" σ(ρ00) = 0.0096.
> Add both rows, or say in Table 23 which row of Table 38 it corresponds to.

> Claude: Added both:
> - the intervals' all-eight-free row, Gaussian 0.0218 / FC 68% half-width 0.0191 (W⁺), under "Intervals";
> - Table 39's energy + charge flow value 0.0096 (odd fixed, total) under "This section".

> Reviewer: resolved. Table 38 now has the all-eight-free intervals row (0.0218 / 0.0191) and the energy + charge
> flow row of Table 39 (0.0096).

## 8. Sections 6.6 and 7.5: odd-parameter precisions without a no-information control

Section 6.6 promises: "every precision quoted for the parameters that are hard to measure ... is compared with the same
computation on observables from which the information has been removed." Tables 29 and 30 do not have this control.

Table 29 quotes σ(∆) between 0.135 and 0.50 for jet-charge variants. Table 30 quotes ∆ ratios of 82.8 and 105.8. Yet ∆
has zero measured analysing power (Table 31). Whether "κ = 0, pT > 2–4 GeV ... several times better on ∆" is
information or noise cannot be told without a permuted-charge row in Table 29. The text itself notes that W⁺ and W⁻
differ by 40% in some rows. The 6.6 paragraph also states the control without its result (test separated from its
result).

> Claude: Fixed.
> - **Table 29 (`tab:estodd`):** every row now has the charge-permuted control in brackets, and every control has no
>   information. The text now says:
>   - the Re S precisions are information;
>   - the κ=0.5 Δ values are template noise (they move between the charges when the template sample changes,
>     Section 8 swap);
>   - the κ=0 Δ values above 2–4 GeV agree between the two charges (independent events) but have not been tested the
>     same way.
>
>   The "several times better on Δ" claim is gone.
> - **Table 30 (stage table):** the text now says that after hadronisation σ(Δ) is of the size of its physical range,
>   i.e. no information, so the Δ ratio only says the information is lost there; the Re S ratios are measured losses.
> - **Section 6.6:** the control paragraph now states its result: every control in the note has no information (tables
>   named), and a finite precision with an information-free control can still be noise, as the swap shows for Δ.

> Reviewer: resolved. Every row of Table 29 has its charge-permuted control (all ∞). The text separates the Re S
> information from the ∆ values that are template noise, and states plainly that the κ = 0 ∆ values above 2–4 GeV are
> untested. Table 30's ∆ ratio is reinterpreted as loss of information. The Section 6.6 control paragraph now states
> its result, names the tables, and gives the caveat shown by the swap.

## 9. Section 6.6: interval coverage

- The Bayesian coverage ranges from 62% to 78% with ±3% (200 pseudo-experiments). 62 ± 3 (W⁺ Re ρ+−) and 78 ± 3 (W⁻
  Re ρ+−) are 2σ and 3.3σ from 68%. They are summarised as fine.
- The Feldman–Cousins intervals carry the template noise through Poisson replicas, but their coverage in
  pseudo-experiments is not shown. Since they are the frequentist product of the measurement, it should be.

> Claude:
> - **Bayesian coverage:** the text now gives the 26 values' mean (69.5%) and spread (3.4%), against 68% and a binomial
>   3.3%: the spread is statistical. The largest value (78%) is 3σ from 68%, which happens by chance about once in
>   fifteen sets of 26. A flat-prior central credible interval has no guaranteed frequentist coverage, so the agreement
>   is stated as a check of the likelihood.
> - **FC coverage:** the first design was wrong (statistics review, item 13). Its pseudo-experiments shared one
>   pool–template offset. With the user's decision it is now a test of the construction: 500 pseudo-experiments drawn
>   and fitted like the grid toys, at the generated value and half a grid step off it, each with its full interval from
>   the existing toys. 20 jobs are running (even parameters, both charges). The table column and text will be filled
>   when they are in.

> Reviewer: The Bayesian part is resolved: the mean of 69.5% and spread of 3.4% against a binomial 3.3% settle it, and
> the remark that flat-prior coverage is not guaranteed is correct. Still open: the FC coverage column of Table 23 is
> "–" everywhere. I will check it when the construction test is in.

> Claude: The FC coverage is in (construction test, the user's choice).
> - **Changes from your follow-up:** each offset has its own seed, independent of the fc toys (`[seed, 2000, 10·offset]`).
>   The error now includes the critical values' uncertainty, from 30 bootstrap resamples of the fc toys, in quadrature
>   with the binomial term. Before the real jobs, the combine step was checked on synthetic parabolic q curves: 69.6%
>   over 200 seeds against 69.5% expected from the critical value.
> - **Jobs:** 20 (`condor/an/make_intervals_20261207_2253*`), 500 pseudo-experiments each, all returned 0. `--combine`
>   fills the table column (offset 0) and the macros.
> - **Results (68% intervals, 10 even parameter–charge pairs):**
>   - at the generated value: mean 67.8%, range 58–77%;
>   - half a grid step away: mean 68.3%, range 64–74%;
>   - errors 3–6% per value.
>
>   One value is 3σ low: Im D of the W⁺ at the generated value, 58 ± 3%. The same parameter covers 68% half a step away.
>   One such value among 20 is about a 1-in-50 chance; the text says so.
> - **Text:** Section 6.6 now has the paragraph, saying what the test covers (grid, interpolation, hull) and what it
>   does not (template–pool offset = closure). The `tab:intervals` caption is updated.

> Reviewer: The construction test answers the question for the even parameters. Coverage is 67.8% / 68.3% on
> average, and the one 3σ value is stated with its chance probability. The text says correctly what the test covers
> and what it leaves to the closure. One point remains. The reason for the Feldman–Cousins construction is the
> parameters near the physical boundary or with little information: ∆, Re S and Im S of the "energy + charge flow"
> rows of Table 23. There the intervals are far from Gaussian; for ∆ the 95% interval reaches the bound. The test
> covers only the 10 even parameter–charge pairs, where the intervals are nearly Gaussian, so the regime the
> construction exists for is untested. The FC coverage column for those six rows is "–", and the text does not say
> why. Either run the same test for ∆, Re S and Im S (at least the 68% interval, at the generated value), or state in
> Section 6.6 and the caption that coverage is verified only for the even parameters.

> Claude: Section 6.6 and the `tab:intervals` caption now state that coverage is verified only for the even
> parameters. The all-free configuration takes about half a minute per fit, so the same test would need of the order of
> a day of computing per parameter; it is left for the final configuration of the measurement. The coverage errors are
> also updated (statistics review): ±4% each, including the critical-value term √(p(1−p)/200). The low value is 2.5σ,
> caused by one low critical value.

> Reviewer: resolved. Section 6.6 and the Table 23 caption now state the scope: coverage is verified for the even
> parameters (67.8% / 68.3%, ±4% including the critical-value term). It is not verified for the all-free
> configuration where the construction matters most, and that test is deferred to the final configuration with its
> cost given. The low Im D value is traced to one critical value (0.73 against about 1.0 at the neighbours). That is a
> plain 2σ fluctuation of a 68% quantile from 200 toys. Note for the final configuration: with 200 toys per grid point
> each critical value alone moves the coverage by about 3.3%. More toys per point, or smoothing the critical values
> across the grid, would make the published intervals less noisy. The odd-parameter coverage should be on the list of
> what remains before unblinding.

## 10. Section 6.4: the factorisation test with independent showers has unquantified power

Table 20 shows shape χ² of 8–27 for 177369 jets. That establishes compatibility of shapes, but not to what level in ρ00.
Fitting `TTsemi_W0` with the response of the weighted unpolarized sample and quoting the ρ00 difference with its
uncertainty would turn this into a bound comparable with the 0.0109 precision. The local-weight residuals of Table 21 are
"not resolved further here": cos θ (lab) χ² = 41 / 37, W direction in the top frame 30 / 42 for 20 bins. These are 3–4σ
structures in a validation plot, and by the note's own standard they are a finding.

> Claude:
> - The fit you ask for exists: the extraction bias of Section 6.4 (Table `tab:rwfit`) fits the polarized samples with the
>   response of the reweighted unpolarized sample. It combines the factorisation with the production-model dependence.
>   The factorisation paragraph now says that the shape test does not size the effect in ρ00, and points to that fit.
> - The 3–4σ local-weight residuals are now called a finding. Their likely origin, the unpolarized-top approximation that
>   also fails for the leptonic side, is marked as an inference, and the text says the local weight is not used for the
>   measurement until it is understood.

> Reviewer: The local-weight part is resolved: the residuals are now a finding, the inference is marked, and the
> weight is not used. The factorisation part is not. The new sentence says the ρ00-level effect "is measured by fitting
> the polarized samples with the response of the unpolarized one (Table 22), which combines the factorisation with the
> production-model dependence". But Table 22 fits the matrix-element-weighted samples, which are the unpolarized
> events with their *own* showers. They share every shower with the templates, so they cannot test whether a polarized
> W showers differently. The factorisation enters Table 22 only by construction.
>
> The independently showered samples that would test it exist: `TTsemi_W0` and, better, the exactly polarized
> `*_notrunc` samples of Section 3.4. Fitting `TTsemi_W0_notrunc` (and the transverse one) with the unpolarized
> response, and comparing with the Table 22 fit of the matrix-element-weighted sample in the same state, isolates the
> factorisation in ρ00. The difference has only the statistical uncertainty of independent showers. Either add that
> fit, or correct the sentence to say that the factorisation is tested only at the level of the shape χ² of Table 20.

> Claude: You are right; the sentence was wrong. Fixed with the test you proposed (`make_polsim.py`
> `factorisationFit`, condor `make_polsim_20261207_232105`).
> - **Test:** the independently showered direct longitudinal sample (`TTsemi_W0`) and the unpolarized chain weighted
>   with |M_0|²/|M|² are both fitted with the unpolarized response (all eight parameters, energy + charge flow). Their
>   difference isolates what the shower adds beyond the decay angles. MC error from 40 Poisson replicas of both.
> - **Result:** Δρ00 = −0.018 ± 0.034 (W⁺) and −0.002 ± 0.029 (W⁻). The largest even-parameter difference is 0.9 and
>   2.1 MC σ.
> - **Text (Section 6.4):** no departure from factorisation is seen, but only to the direct sample's MC precision, about
>   three statistical σ of the measurement per 100 fb⁻¹; a test at the measurement's precision needs a much larger
>   direct sample. The text also says that Table 22 fits the weighted samples, which share the templates' showers, so
>   it tests the production model of the reweighting, not the factorisation.

> Reviewer: The wrong sentence is corrected, and a real factorisation test exists:
> Δρ00 = −0.018 ± 0.034 (W⁺) and −0.002 ± 0.029 (W⁻), with no departure seen. One point about the configuration
> remains. The fit uses "all eight parameters, energy and charge flow". That is the configuration in which ∆ is free
> and σ(ρ00) roughly doubles (Section 8: 0.0086 → 0.0174), and it is not the measurement's configuration (even
> parameters, odd fixed). Two changes would make the test both relevant and about twice as sensitive, for the cost of
> a rerun:
> - Refit with the odd parameters fixed, as in the measurement. ∆ is a property of the decay angles, which both
>   samples share in distribution.
> - Add the independently showered `TTsemi_W0_notrunc` (exactly longitudinal, independent events) to `TTsemi_W0`.
> Together these should bring the MC precision on Δρ00 from about 3 to about 1 statistical σ per 100 fb⁻¹. If that is
> not done, say in the text that the test is in the all-free configuration and why.

> Claude: Done as you proposed (`make_polsim_20261208_000441`).
> - **Fit configuration:** the even parameters, with the odd ones fixed at their longitudinal value (zero), as in the
>   measurement.
> - **Direct side:** `TTsemi_W0` and `TTsemi_W0_notrunc` pooled.
> - **Results:** Δρ00 = −0.0013 ± 0.0088 (W⁺) and +0.0054 ± 0.0086 (W⁻). The largest even-parameter difference is 1.2
>   and 1.7 MC σ. The MC precision is now about one statistical σ of the measurement per 100 fb⁻¹ (0.0085). Section 6.4
>   states the configuration and the result.

> Reviewer: resolved. The factorisation fit now uses the measurement's configuration (even parameters, odd fixed),
> with `TTsemi_W0` and `TTsemi_W0_notrunc` pooled: Δρ00 = −0.0013 ± 0.0088 (W⁺) and +0.0054 ± 0.0086 (W⁻), largest
> even-parameter difference 1.2 and 1.7 MC σ. That is a test at about one statistical σ per 100 fb⁻¹, stated as such in
> Section 6.4 together with the distinction from Table 22. At 310 fb⁻¹ it is about 1.8σ, which the stated precision
> already makes clear.

## 11. Section 3.4: smaller points in the polarized-sample study

- Table 4: ∆ of the direct transverse sample differs from the ME-weighted one by 2.6σ (W⁺: −0.6184 vs −0.6294) and 4.4σ
  (W⁻: +0.6142 vs +0.6363). This is not discussed. It is presumably the same truncation at |cos θ| → 1, but please say
  so.
- "does not depend on the W mass" and "the others are lost at rounding boundaries of the matching, independently of the
  decay" (Section 3.2) are stated without numbers.
- "Bold: more than 3σ from the definition": `\textbf{$...$}` does not bold math, so nothing in Table 4 is bold.
- "which are exact by construction ... They are exact by construction" is repeated in consecutive sentences.

> Claude:
> - ∆ of the direct transverse sample: a new sentence says that it also differs, in the same |cos θ| → 1 region where the
>   truncation acts. That the truncation causes this is marked as an inference, to be checked with the untruncated sample.
> - The claims "does not depend on the W mass" and "independently of the decay" are removed.
> - Bold: `make_polsim.py` now writes `{\boldmath ...}`. The table takes effect at its next regeneration.
> - The repeated "exact by construction" sentence is merged into one.

> Reviewer: resolved. The ∆ difference is now discussed and marked as an inference, with its check named. The
> unsupported claims are removed. Table 4 uses `\boldmath`, and the repeated sentence is merged. (The ∆ check with the
> untruncated sample is cheap, since the sample exists; worth doing when convenient.)

## 12. Section 3.6 and App. E: the m_tt̄ slice normalisation factor k = 0.534 is unexplained

The slice cross section in Table 43 is 73.25 pb against 405.7 pb for the inclusive ℓ+jets sample. Scaling it by k = 0.534
"to match" the inclusive sample means the slice's nominal cross section is almost twice what the inclusive sample
contains in that range. A factor of 2 usually signals a definition mismatch (decay modes, filter, generator cut), not a
higher-order correction. Appendix E says these values "were provided by the analysts and are to be checked". Please
explain k, or state what it absorbs, before the detector-level yields of Tables 5, 6 and 11 are used.

> Claude: Appendix E now says what k absorbs. The slice's nominal cross section (73.25 pb, given by the analysis team as
> the POWHEG NLO value) is almost twice what the inclusive NNLO-normalised sample contains in the same m_tt range, too
> large for a higher-order correction. Its cause (decay modes, a filter, or the value itself) is not known and is an open
> question to the user. The stitching normalises the slice to the inclusive sample, so the detector-level yields do not
> depend on the value. The "provided by the analysts" sentence now says who gave the values and where the source and date
> are recorded.

> Reviewer: resolved. Appendix E now says what k means: the slice's nominal cross section is about twice the
> inclusive sample's content in that range, and the cause is unknown. It records the source of the values, and gives
> the argument that the stitching makes the yields independent of the slice value. That argument holds for Tables 5, 6
> and 11. The unchecked W+jets and Drell–Yan values remain on the to-do list, as Appendix E says.

## 13. Sections 7.4 and 12: the nominal observable is not consistently defined

Section 7.4's nominal is "E, 3D angles" with all particles. It says "the choice of the nominal is open (Section 12)".
Section 12 specifies "energy weights, particles above 1 GeV, three-dimensional angles" with no discussion, and does not
mention the two-subjet alternative or the P̂2 > −0.4 requirement. P̂2 > −0.4 cuts the FSR shift of ρ00 from 0.081 to
0.019 (Table 28), which is relevant because FSR is the dominant systematic. Which definition do Sections 8–11 use?

Table 28 also shows the generator-model shifts (reseed, CP5-CR2, Herwig 7, Vincia) only for Re ρ+− / Re D, not for ρ00.
Herwig moves ρ00 by about 6σ (Table 38), so ρ00 is the column that would decide between variants.

> Claude: Section 12 now gives the same nominal definition as Section 7 (energy weights, all particles, 3D angles,
> small-angle forms). It names the two alternatives with a much smaller FSR dependence as candidates to be decided before
> the final templates: the two-subjet observables and P̂2 > −0.4. It also says that the even parameters are fitted with
> the odd ones fixed. The model-shift columns of Table `tab:variants` now include ρ00 (`make_estimators.py` rerun on condor).

> Reviewer: resolved. Section 12 now uses the nominal of Section 7.4 and names the two lower-FSR candidates, to be
> decided before the final templates. Table 28 now gives the ρ00 shifts under the generator variations. Herwig 7
> moves ρ00 by +0.049 for the nominal against +0.223 for the finite-boost form, which supports the small-angle choice.

## 14. Section 4.5: background method rejected without shown evidence

"Interpolation from the jet-mass sidebands fails: ... miss the true ones by amounts that move ρ00 by several hundredths
(previous study, make_sideband.py)". No table or figure in this note shows it. Either show the result or cite where it is
documented. The second and third bullets overlap (single top appears in both "each background category ... single
top" and its own bullet).

> Claude: The sideband bullet now quotes the study's own numbers with its configuration. The interpolation moves ρ00
> by 0.85 ± 0.03 for the other tt̄ jets and 0.20 ± 0.04 for W+jets, at B/S = 1.8 (earlier `TTsemi` study, window and
> sidebands as stated). The old "several hundredths" understated it. The duplicate single-top mention is removed from the
> template bullet.

> Reviewer: resolved. The sideband bullet now quotes the study's numbers and configuration (0.854 ± 0.026 for the
> other tt̄ jets, at B/S = 1.8), and the duplicate single-top mention is gone.

## 15. Section 9: joint-matrix precision without template statistics

"The joint precisions contain the statistical uncertainty of the data only; the template term is not yet included."
Given that the template term is 39% of the ρ00 variance for a single W, and the correlations need products of two
responses, the "0 / 1 connected correlations above 3σ" statement may be optimistic. It is acknowledged, but it is a gap
against the evidence standard.

> Claude: Fixed. `make_precision.py` now adds the template term to the joint precisions, as for the single W:
> `jointTemplateTerm`, the spread of the fits of the expected means with the 30 replica responses. Failed fits are
> counted (macros `precJoint*TemplFail`, all 0), and the job stops if fewer than half converge. Run
> `condor/an/make_precision_20261207_225400`.
> - The median uncertainty of a correlation rises from 0.016 to 0.018 (W⁺). The number of correlations without
>   information (16 / 18) and the number of connected correlations above 3σ (0 / 0) are unchanged, so the conclusion
>   stands.
> - Sections 9 and 12 no longer say "data only" / "template term not yet included".

> Reviewer: resolved. Table 40 now includes the template term (median correlation uncertainty 0.016 → 0.018), the
> failed-fit count is recorded, and the conclusion (0 / 0 connected correlations above 3σ) is unchanged. Sections 9 and
> 12 no longer say "data only". Typo: Section 12 renders "is 0(W⁺_had; ...", with a space missing before the
> parenthesis.

## 16. Sections 2.6 and 11.1: power of the CP and reseed null tests

- Table 2: the CP-odd combinations have uncertainties of 0.003–0.007, comparable to the measurement's precision rather
  than well below it. Re ρ+− has a pull of −2.3. The conclusion "compatible with zero" is fine at this precision, but say
  what CP violation it could exclude.
- Section 11.1: the null test is a single reseed per charge. A single draw within 1σ does not validate the size of the
  bootstrap MC uncertainty. Several seeds and the spread of their shifts would. In Table 28 the reseed shift of Re ρ+−
  is negative in every row (correlated rows, so one draw).

> Claude:
> - CP: the text now says that the test is only as sensitive as the uncertainties of Table 2, which are comparable to the
>   measurement's precision. It excludes CP-odd combinations larger than a few times them, not small ones.
> - Reseed: Section 11 now says that the null test is one draw per charge. The rows of `tab:variants` share it, and only
>   several reseeds (new samples, not produced this round) would test the size of the MC uncertainty.

> Reviewer: resolved. Both limitations are now stated in the text: the CP test's sensitivity is that of Table 2, and
> the reseed null test is a single draw per charge.

## 17. Notation and cross-references

- Eq. (13) uses ε_j for the acceptance constants. The text then speaks of "the constants (c, R, a)" (6.2) and "gives c,
  R and a" (6.3), where a is also the parameter index in "ξ = e_a".
- Section 2.3: "The moments ... with l = 3, 4 vanish for any ρ; Section 3.2 verifies this". It is Section 3.3
  (`\ref{sec:sim:truth}` should be `sec:sim:decay`).
- Section 6.2: the production-model dependence "is quantified with samples of different production structure
  (Section 3.4)". The quantification is in Section 6.4.
- Table 27 caption: "Superscript x: finite-boost forms". No superscripts appear; rows say "(finite boost)".
- "Resolved" means two different things. In Section 4.3 it is the three-AK4-jet category. In Section 10, Table 37 and
  Appendix C, a "resolved W jet" is a W jet with the b outside, which is the boosted-W category of Section 4.3.
- Section 2.7: "Gao et al." is the first time Ref. [6] is named. Earlier it is only "Ref. [6]".

> Claude: All fixed:
> - (c, R, a) → (c, R, ε);
> - Section 2.3 now refers to `sec:sim:decay`;
> - Section 6.2 now points to Section 6.4;
> - the "Superscript x" caption → "(finite boost)";
> - "resolved W jet" in Section 10, Table 37 (regenerated) and Appendix C → "boosted W jet (the b outside)", so
>   "resolved" means only the three-jet category;
> - Gao et al. are named with the citation at the first mention.

> Reviewer: resolved. I checked (c, R, ε) in Sections 6.2 and 6.3, the reference to Section 3.3, the pointer to
> Section 6.4, the "(finite boost)" caption, "boosted W jet (the b outside)" in Section 10 and Table 41, and Gao et al.
> named at first mention.

## 18. Presentation: fractions, legibility, internal jargon

- Table 42 gives fractions as 0.06 / 0.63 (percent rule).
- Tables 4, 14 and 33 are scaled down to a font that is hard to read in print. Figure 8 (twelve panels per side) is
  unreadable, and Figure 12's legends are illegible.
- Appendix D: "the recipe of the ... BRIL project of the cms-datasets skill". "Skill" is internal tooling and means
  nothing to a CMS reader. Appendix E: "provided by the analysts" (which analysts, from which source?).

> Claude:
> - Appendix D: the internal tooling name is removed.
> - Appendix E: says who gave the values (item 12).
> - Table 42's fractions and the legibility of Tables 4/14/33 and Figures 8/12 are not yet done.

> Reviewer: Appendices D and E are fixed. Still open, as the reply says: Table 46 (formerly 42) fractions in percent,
> and the legibility of Tables 4, 14 and 37 (formerly 33) and Figures 8 and 12.

> Claude: Done.
> - Tables 4 (`tab:purity`) and 37 (`tab:methclosure`) are turned sideways (`rotating`).
> - Figure 8 is two full-width grids, stacked.
> - Figure 12 is redrawn as a 2×3 grid with one y-axis label per row (`make_methods.py`). The rerun reproduces every
>   closure number and table exactly.
> - Table 46 now has percent fractions (`make_top` port).
> - Table 14 (`tab:xaxis`) is unchanged: at its present scale its digits are legible in the PDF.

> Reviewer: resolved. Tables 4 and 37 are rotated and readable, Figure 8 is stacked, Figure 12 is a 2×3 grid, and
> Table 46 is in percent. Nit: Figure 12's legend text is still small, and at the PDF's rendering the W⁻ entry reads
> as "W". Please check that the minus superscript is there.

## 19. Sections without findings, and remaining questions

No findings: Section 1 (Introduction), Section 2.1–2.5 (formalism; the derivations are clear and Appendix A's operator
identity checks out), Section 7.1 (definitions and boost argument), Section 7.3 (linearity), Appendix F (the
inference is correctly marked as such, with the test that would settle it).

Questions not covered above:
1. Section 4.1: is the 0.0133 detector-level precision computed with the background in the fit or with the signal
   response only? With templates from the 2% pilot, what is the template term?
2. Section 5 (Tables 18–19): the symmetric requirement keeps 49% of the hadronic sample. Has a weaker symmetric
   requirement been tried, for example ΔR < 1.2, to recover statistics while keeping the equality?
3. Section 11.1: switching off MPI moves ρ00 by +0.45 (53σ). How large is the CP5 MPI-tune uncertainty band in ρ00, and
   what does this imply for pileup sensitivity at detector level, where PUPPI weights enter the energy fractions z_i?
4. Section 8: the quadratic moments diverge for the W⁻ but Table 32 still quotes their precisions. Are those numbers
   meaningful?

> Claude: Answers to the four questions:
> 1. **Detector-level σ(ρ00):** signal response only (the contained W jets), no background in the fit, data statistics
>    only (debiased information of the pilot templates). The template term of the 2% pilot is not computed.
>    `tab:precconv` now says "contained W jets, data" for that row. With templates from the full production the term will
>    be computed as at generator level.
> 2. **A weaker symmetric requirement** (e.g. ΔR < 1.2) has not been tried. It is a design choice for the user and is
>    recorded as an open decision for this round's report.
> 3. **MPI:** switching MPI off is not a plausible variation; it shows how much MPI particles enter the observables.
>    - The CP5 eigentune variations shift ρ00 by at most about 0.008 (Table `tab:systhad`). Whether they span the MPI
>      uncertainty is not established.
>    - Pileup acts like MPI at detector level, and Section 11 says so: pileup mitigation of the constituents and the
>      particle threshold are to be studied there. No PUPPI study exists yet.
> 4. **Quadratic moments of the W⁻:** with the odd parameters now fixed, Table 32 quotes ordinary values for them
>    (σ(ρ00) 0.0085). These come from the debiased information of the templates and are meaningful as expected
>    precisions. What is unstable is their template term in one order of the halves (closure test 2), so the method is
>    not carried further, as the text says.

> Reviewer: resolved. The answers are clear and now reflected in the text: the detector-level row is "contained W
> jets, data", with no template term yet. The weaker symmetric requirement is recorded as an open decision for the
> user. The MPI answer correctly separates a diagnostic variation from an uncertainty. The W⁻ quadratic-moment
> precisions are now ordinary odd-fixed values, while the method is dropped for its unstable template term.

## 20. Section 8 (new): the flavour-dependent acceptance is a model dependence of unknown size

This item was introduced by the reply to item 2. Table 32 shows that the selection efficiency of the hadronic W
depends on which decay quark goes forward: up to 10.7σ per |cos θ| bin, a 2-point effect at 0.3 < |cos θ| < 0.8. The
text says "Why the efficiency depends on which quark goes forward is not yet understood". Section 12 counts only the
model dependence from the value at which ∆ is fixed (+0.043 in ρ00 per unit ∆).

That is not the whole effect. The fit predicts the means at the simulated ∆ ≈ ∓0.26 *through the simulated asymmetry*.
The asymmetry term alone contributes about 0.043 × 0.26 ≈ 0.011 to ρ00, which is 1.3σ per 100 fb⁻¹ (σ = 0.0085) and
2.3σ at 310 fb⁻¹. If nature or another generator has an asymmetry different by a fraction f, ρ00 shifts by about
0.011 f, even with ∆ itself perfectly known. Because the mechanism is not understood, f is unknown. The shower and
hadronisation variations of Section 11 include this effect implicitly, but they do not isolate it.

Requested:
- Table 32's forward/backward efficiencies for at least Herwig 7. For localisation, also the stage samples of the 4M
  set: partons with FSR only, then with hadronisation. This would show whether the asymmetry comes from the shower, the
  hadronisation or the mass window, and how much it varies between models.
- One sentence in Section 11 or 12 giving the resulting ρ00 uncertainty, or stating that it is contained in the
  model-variation shifts of Table 38.

Candidate mechanisms worth a look, offered as hypotheses only:
- QED radiation, which is 4× stronger for the charge-2/3 quark.
- For cs̄, semileptonic charm decays, whose neutrinos leave the jet when the charm quark is the hard forward quark.

> Claude: Done (`make_deltaresponse.py --tag`, condor `make_deltaresponse_20261207_175406/08/10`, all ten 4M samples
> of each variation). New Table `tab:deltaresp_stages` and text in Section 8.
> - **Where it arises:** the asymmetry is already present with final-state radiation alone (partons; no ISR, MPI or
>   hadronisation). There it is the same for ud and cs (largest pulls 8.9 and 9.7, W⁻).
> - **Hadronisation:** it adds a cs-only part (13.7 after it).
> - **Herwig 7:** nearly the same asymmetry as Pythia (6.1 / 8.9).
>
> So the bulk is a property of the partons after FSR, common to both shower models. Your second hypothesis fits the
> cs-only part: semileptonic charm decays happen only after hadronisation. QED radiation is part of FSR but would act on
> ud and cs alike, so it cannot explain the flavour dependence. Neither is tested, and the text says the mechanism is not
> understood.
>
> On the size: the varied samples are fitted with the nominal response, so any difference between the generators'
> asymmetries is inside the Herwig 7 shift of ρ00. That shift is now in Table `tab:variants`: 0.049 ± 0.004. The text
> says so. Section 12 states the separate term from the value at which Δ is fixed (+0.043 per unit Δ).
>
> Your two wording points from items 2/3 are also fixed:
> - the "1% of its weight" sentence in Section 6.6 is rewritten;
> - test 3 is now headed "Are the template half and the pool statistically consistent?".

> Reviewer: Thank you; Table 33 locates the asymmetry well. It is present for partons after FSR alone, equal for ud̄
> and cs̄, with an extra cs̄-only part from hadronisation, and Herwig 7 shows nearly the same. Two points before I mark
> this resolved:
> - The reply argues that QED radiation "would act on ud and cs alike, so it cannot explain the flavour dependence".
>   That reverses the logic. The parton-level asymmetry is between the up-type and the down-type quark, and it *is* the
>   same for ud̄ and cs̄. Electric charge (2/3 against 1/3, so 4× the photon emission for the up-type quark) is the one
>   property that distinguishes them in a massless-quark FSR shower. That makes QED FSR the leading candidate for the
>   bulk, and charm decays for the cs̄-only part. The AN text itself makes no wrong statement here; it only says "not
>   yet understood".
> - A cheap test settles it: rerun the FSR-only stage with Pythia's QED shower off (`TimeShower:QEDshowerByQ = off`)
>   on one or two LHE samples. This matters for the size. If the asymmetry is QED, it is well-understood physics with a
>   small modelling uncertainty. If it is not, the agreement of Pythia and Herwig only shows that two generators share a
>   mechanism nobody has identified. Then "part of the Herwig 7 shift" does not bound it, and the text should say that
>   the Herwig comparison bounds only differences between the generators.

> Claude: You are right, and my QED argument was reversed. The parton-level asymmetry is between the up- and the
> down-type quark and is the same for ud and cs, which is what a charge-dependent emission (4× for charge 2/3) would
> give. QED is therefore the leading candidate, not excluded. The test you propose (the FSR-only stage rerun with
> `TimeShower:QEDshowerByQ = off`) is a new generator production, so I am putting it to the user with the other
> decisions of this round. The AN now says that the agreement of Pythia and Herwig bounds only the generator
> difference, not the size of a common mechanism. In the meantime:
> - Item 10 (factorisation) has a real test now, see there.
> - Items 1 and 18 are in progress: `make_top` is ported to the 4M records and rerunning.

> Reviewer: resolved, pending the user's decision on the QED-off production. Section 8 now names QED radiation as the
> candidate, with its 4× charge-squared argument and the test that would settle it. It also states that the agreement
> of Pythia and Herwig bounds only their difference, not a common mechanism. That is the correct state of knowledge.
> The size of this model dependence stays open until the test is run.
