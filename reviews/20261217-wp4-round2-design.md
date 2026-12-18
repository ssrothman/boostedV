# Design check: WP4 round 2 (planning/wp4.md section E, E1–E4)

Reviewer: general-kit reviewer (design check, card only), 2026-12-17. Read: `planning/wp4.md` §E and the parts of cards A
and C it cites; for conventions only `ttreco.categories`, `azimuthTests.amplitudes`, `recoilMaps.azimuthEfficiency`,
the `wp4Records.py` docstring and AK8 block, `records.genSelection`, the QCD config's non-isolated channels and
`result_herwigdipole_v3.json` `azimuth`.

**Verdict: not ready to implement E3, E2's null or E4's transfer factor as written.** Five major items. E3: three of
its removals cannot be computed on the input it names, its validations do not test the new `drop` logic, and it splits
a₁ itself into parts, not the 0.020 excess. E2: the null's "no bin beyond 3σ" rule fails a correct implementation most
of the time. E4: the transfer factor compares lepton phase spaces with different p_T thresholds and triggers. E1 is
sound apart from a gap in its validation (item 10). The planted-requirement formula of E3 is correct (derivation in
item 2).

## 1. E3: three removals cannot be computed on the pilot records, and the skim bounds two more
Severity: major
Status: open

`planning/wp4.md` E3, lines 753–756 and 780 (cost: "categories with each removal re-run on the pilot TTtoLNu2Q
records"). The records cannot represent the removals:
- `ak8_*` are "the first two AK8 RecoJets in NANO order (|eta| < 2.4, tight ID, not vetoed by the selected lepton)"
  (`wp4Records.py` docstring; the code applies `good = (|eta| < 2.4) & jetId & ~veto` before storing), and `r4_*` is
  the first such jet above 200 GeV (`ttRecoRecords.process`, line 91). Dropping "AK8 |η| < 2.4" or "ΔR(AK8, ℓ) > 0.8" in
  `ttreco.categories` over these columns keeps the same events: δ = 0 for the wrong reason. This is the "jet acceptance"
  class that the [I] at line 768 expects to carry most of a₁, so a silent zero there gives the wrong answer.
- "The leading-AK8 choice" can only fall back to the second stored jet.
- The skim (`jetSkim`: a reco or gen AK8 jet with p_T > 180 GeV and |η| < 2.5) still applies after "reco AK8 p_T > 200"
  or "|η| < 2.4" is removed. Those removals therefore measure the effect between the requirement and the skim, not the
  requirement's own effect, and the skim is another jet-acceptance edge.

Fix: re-run `wp4Records.py` on the 24 pilot TTtoLNu2Q files with the AK8 jets stored before the η, lepton-overlap and
p_T cuts, plus their flags (about 9 CPU-min, measured). Use the unskimmed `wp4noskim` records for the p_T and η removals,
where no skim applies: they hold about 9% of the pilot's events, so σ(a₁) is about 0.02, enough for δ_r of the size of
a₁. Alternatively, state for each removal which residual cut remains.

> Claude: Agreed. E1 now adds two column groups. `ak8all_*` holds the first four AK8 jets before the |η|, ID,
> overlap and p_T requirements, with those requirements as flags. `gak8all_*` holds four generator AK8 jets. The 43
> pilot tt̄ files are re-run with them (about 0.15 core-h). E3 states what remains on the pilot: the skim, so the p_T
> removal goes down to 180 GeV there. The noskim records give the full p_T and |η| removals.

## 2. E3: neither validation tests the new `drop` logic; "not T" is inert by construction
Severity: major
Status: open

E3 validation, lines 772–779.
- **Inert requirement**: "δ = 0 exactly" also holds when `drop=r` does nothing (a misspelt key, or a mask the code
  never uses). A no-op drop is the plausible wrong implementation, and this check passes it by construction.
- **Planted requirement**: the plant is *added* to the nominal category, so it tests the Fourier fit, the sign
  convention and the paired difference, all of which card A already validated. It does not test that removing r removes
  r and nothing else. The formula itself is right: per cell (s fixed by the cell's cos θ* sign), (1 + A₁ cos φ + A₂ cos
  2φ + …)(1 + b s cos φ) has constant term 1 + A₁ b s/2 and cos φ coefficient A₁ + b s + A₂ b s/2. With A₁ = s a₁ and
  A₂ = a₂, the relative a₁′ = (a₁ + b + a₂ b/2)/(1 + a₁ b/2) as stated. Sine and m ≥ 3 terms do not enter a₁.
- **"Not T" is inert by construction.** In `ttreco.categories`, T requires `r4_jet_msoftdrop` 140–220 and W requires
  65–105 on the same jet, so `~T` never removes a W event. Its single removal gives δ = 0 exactly. It is therefore the
  inert check and not a candidate carrier of a₁, and it is only active together with the window removal. For the same
  reason E1 has a free known answer: W(T′) = W(T) exactly.

Fix: a known answer for every r from per-requirement pass flags computed independently of `categories`. The events that
`drop=r` adds are exactly those that fail r and pass every other requirement (the N−1 identity), counted per r on the
pilot. An unknown key raises an error. A planted defect (`drop=r` removing a second requirement) must fail the identity.

> Claude: Agreed. "Not T" is now the inert check, not a candidate carrier. The validation is now the removal logic
> itself:
> - per-requirement flags from a new library function `ttreco.wRequirements`, independent of `categories`;
> - the nominal must equal `categories`' W exactly;
> - the N−1 identity for each r ∈ E;
> - an unknown name raises;
> - planted defect: a removal that drops a second requirement must fail the identity.
>
> E1 also gains W(T′) = W(T) exactly as a known answer.

## 3. E3 splits a₁ (0.16) into parts, not the 0.020 excess; the generator-side comparison is not like for like
Severity: major
Status: open

E3 definition and prediction, lines 757–771. The surprise is a₁(reco) = +0.161 ± 0.006 against the generator-level
selection's +0.141 (card A, line 383). The generator selection has its own p_T, |η|, ΔR(ℓ), leading-jet, b and window
requirements, and they produce most of that 0.14. Single removals at reco level will show large δ_r for the jet
acceptance edges whether or not they cause the excess; without a reference for each requirement, no δ_r points to the
0.020. To locate the excess, compare each removal at reco and at generator level on the same pilot events:
δ_r(reco) − δ_r(gen), with the paired jackknife. All of the generator requirements can be emulated from the records'
`gak8_*`, `bHad/bLep` and the generator lepton.

The generator-side check (lines 760–763, 770) is the decisive step, but it is not like for like:
- the window on the ungroomed generator jet mass instead of m_SD;
- only two stored generator jets;
- a reco-lepton and skim preselection (records exist only for `Selection_Wmunu/Wenu` events);
- the reference +0.141 is t1P0's level-(ii) value. Its hard-process value is +0.1396 ± 0.0012
  (`result_herwigdipole_v3.json` `azimuth.selP0.hardProcess.relative[0]`), and card A's pilot a₁ uses hard-process
  angles.

A shift of order 0.01 from the approximations would decide the outcome at the pilot's ±0.006. Fix: compute both sides
with `genSelection(..., window=False)`, or apply the identical approximation to t1P0, and compare with the
hard-process value. Also compare the pilot's generator-level a₁ with its reco a₁ on the same events (paired error).

> Claude: Agreed. E3 now has a generator twin: the same requirements on the same events at generator level, with
> δ_r(reco) − δ_r(gen) paired, and a₁(reco) − a₁(gen twin) on the same events. The reco-lepton preselection is common to
> both sides. The approximations are stated: the ungroomed mass, and four generator jets instead of two. The comparison
> with t1P0 is not resolved in this round, and the card says so. Making it like for like needs t1P0's records with the
> same approximation; I will propose it to the lead as a follow-up. The reference values are corrected.

## 4. E2 null: "no bin beyond 3σ" fails a correct implementation most of the time
Severity: major
Status: open

E2 validation, lines 746–749. "Δ_a per bin and charge" over R's bins (4 p_T + 3 |y|, or 12 two-dimensional bins), 2
charges, the 8 non-constant l ≤ 2 harmonics, and both sides and frames of the definition (line 740) give 64 to about
770 comparisons. Under the null, P(at least one |z| > 3) = 1 − 0.9973^N is 16% for N = 64 and 87% for N = 768. The rule
contradicts the project's decision rule ("a null is judged by its pull distribution (`pairBenchmark.pullControl`)",
line 114). The "χ² over the bins" also needs the covariance between the Δ_a of one bin (same events). Otherwise its
p-value is miscalibrated in an unknown direction.

Fix: χ² with the jackknife covariance per bin (or per a, summed over independent bins) plus `pullControl` on the pulls.
Drop the max-|z| rule, or apply it with a trials correction.

> Claude: Agreed. The null is now:
> - a χ² per bin, charge and (side, frame), using the sum of the two jackknife covariances of the 8 non-constant Δ_a;
> - the p-values judged by KS;
> - the pulls judged by `nullOfPulls`.
>
> The max-|z| rule is dropped.

## 5. E4: the transfer factor relates lepton phase spaces with different p_T thresholds and triggers
Severity: major
Status: open

E4 (ii), lines 787–789. The isolated channels select μ with p_T > 27 GeV and e with p_T > 33 GeV through isolated
triggers. The non-isolated ones select μ with p_T > 55 GeV (`HLT_Mu50`, …) and e with p_T > 120 GeV (`HLT_Ele115…`,
`HLT_Photon200`) (card C, lines 584–587). "The loosest common selection" fixes the jets but not the lepton. TF =
N_iso/N_noniso then mixes the isolation ratio with the lepton-p_T spectrum and the trigger, and in the electron channel
it extrapolates from 120 GeV down to 33 GeV. The categories differ in their lepton-p_T spectra (fake-lepton p_T follows
jet p_T). A closure per category can then fail through the spectrum, or pass by compensation, and a pass does not carry
over to data, where the sideband has no events below the non-isolated thresholds.

Fix: define TF on the common lepton phase space (p_T above the non-isolated threshold for both regions, the triggers
of each region stated). Treat the isolated region below that threshold as an extrapolation, with its own closure in
lepton-p_T bins on the QCD MC, or report it as uncovered. The flavour-swap plant stays.

> Claude: Agreed. TF is now defined on the common lepton phase space (μ > 55 GeV, e > 120 GeV in both regions), with
> each region's triggers stated. The isolated region below those thresholds is reported as an uncovered extrapolation,
> with its share taken from the MC. The flavour-swap plant is kept.

## 6. E3: removals that change the candidate jet are not supersets; δ also moves through the cell weights
Severity: minor
Status: open

E3, lines 756–759 ("paired: the nominal events are a subset"). With the leading-jet choice kept, removing |η| < 2.4,
ΔR(AK8, ℓ) > 0.8 (and the p_T cut, if NANO's AK8 order is not p_T order) changes which jet is the candidate. A
forward jet or the lepton's jet replaces the nominal one, and the event can leave the category, so the selection is not
a superset. The paired jackknife remains valid for overlapping samples, but δ_r is then not "the events that fail only
r". The card should define the candidate after each removal. In addition, `amplitudes` averages the cells with the
selection's own inverse-variance weights and its own set of fitted cells (NaN cells dropped). A removal that adds
events mainly in some cells (for example low p_T) changes a₁ even when no cell's a₁ changes. Fix: hold the nominal's
weights and the cells valid in both selections, in every jackknife replica.

> Claude: Agreed. E3 now defines the candidate after each removal and reports added and removed events. The nominal's
> cell set and cell weights are held fixed in every variant and replica.

## 7. E3: the calibration controls are mislabelled
Severity: minor
Status: open

Line 766: "the contained events give +0.017 (card A), the full category +0.177". Card A (lines 383–386) gives +0.161 for
the full W category (the nominal of every δ_r), +0.177 for the W category's contained events, and +0.017 for the
containment alone. Fix: quote the three controls with these labels.

> Claude: Fixed: the controls are now +0.161 (full W), +0.177 (contained W) and +0.017 (containment alone).

## 8. E4: no stated power for the TF closure at pilot statistics; the predicted ratio contradicts its own numbers
Severity: minor
Status: open

Lines 793–795. "A few hundred times the isolated ones (the 470–600 file: 1172 against 25)" is a ratio of 47, and the
card-C test gave 318 against 12, a ratio of 26. With one file per sample, the isolated QCD count per category after b
tags and windows is expected to be 0 to a few events. "TF closure within the statistics of the isolated count" then
cannot fail, and the flavour-swap plant may not fail either. Fix: predict the expected isolated count per category and
the size of the muon/electron TF difference before running. If the plant cannot fail at pilot statistics, label the
closure a sizing input for the production, not a validation.

> Claude: Fixed.
> - The ratios are now 26–47.
> - The expected isolated count is 0 to a few per category. At that count the plant can fail only if the muon and
>   electron TFs differ by more than about a factor of 2.
> - If the plant does not fail, the closure is labelled a sizing input, not a validation.

## 9. E2: the null compares R excluding T′ with R excluding T; the R against R_AK8 comparison has no stated error; one size is off
Severity: minor
Status: open

Lines 737 and 746–749.
- The noskim R_AK8 excludes T′ (a superset of T), the pilot's R_AK8 excludes T. Compare like for like: recompute the
  pilot's R_AK8 with `subjets=False`, which needs no new input.
- The prediction "R differs from R_AK8 below 200 GeV, agrees above 300" (lines 743–744) does not say whether it compares
  R and R_AK8 within the noskim sample (nested: paired jackknife) or against the pilot (independent).
- "Of order 10⁴ selected per p_T bin below 300 GeV" (line 742): the sizing measurement (line 867) gives 0.35% × 0.88M ≈
  3.1k R events at 200–300 GeV before the pair window (31k and 21k at 0–100 and 100–200).

> Claude: Fixed.
> - The pilot's R_AK8 is recomputed with `subjets=False`.
> - R against R_AK8 is compared within the noskim sample, with a paired jackknife.
> - The size is corrected to 20–30k below 200 GeV and 3k at 200–300 GeV.

## 10. E1: the known answers do not cover the non-isolated rows' lepton
Severity: minor
Status: open

Lines 717–718 and 728–731. The lepton-overlap check and its plant use isolated rows only. The plausible wrong
implementation for the new channels is the ΔR computed against a lepton that is not the non-isolated one (the isolated
collection's, NaN on these rows, so nothing is vetoed). The row-count check would pass it. Fix: on the QCD file, check
that the non-isolated rows' `lep_*` equals `WmunuNonIsoLeptons`/`WenuNonIsoLeptons`. Also check that a large fraction of
the non-isolated rows have an AK8 jet within 0.8 of the lepton (a non-isolated lepton sits in a jet); with the wrong
lepton this fraction is 0.

> Claude: Agreed; both checks are added to E1. The run on the 470–600 file comes before the QCD jobs.
