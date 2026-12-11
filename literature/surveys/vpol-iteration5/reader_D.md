# D. BSM and SMEFT in top decay and ttbar

Reader: survey reader for subtopic D (12 sources, full text from `literature/.cache/<id>/`). Values are as printed in
each source; no conversion between normalisation conventions has been made (they differ, see each source's
"conventions" line). "figure-only" marks a value read from a figure.

## 1802.07237 — Interpreting top-quark LHC measurements in the standard-model effective field theory (2018)
- relevance: high; read: Sects. 2–4 (operators, flavour), appendix "Two-heavy operators" (degrees of freedom), appendix
  "Indicative constraints" (Tables 4–5, EDM limits), Sect. 5 (analysis strategy, linear vs quadratic), Tables 10–11
  (linear dependences).

LHC Top Working Group note fixing the conventions used by later fits and by the `dim6top` UFO. Warsaw basis, tree
level, dimension six, operators containing a top quark; flavour baseline U(2)_q×U(2)_u×U(2)_d; "degrees of freedom"
defined as combinations of Warsaw coefficients that appear in interferences and in couplings to W, Z, t in the broken
phase. Lagrangian: non-Hermitian operators enter as (C/Λ²)O + h.c., Hermitian ones once; Λ = 1 TeV by convention.
Real and imaginary parts are separate parameters marked [I] (e.g. c_tW and c_tW^I ≡ Re/Im C_uW^(33)).

Conventions (as stated): c_tW ≡ Re{C_uW^(33)}, c_tW^I ≡ Im{C_uW^(33)}; c_bW ≡ Re/Im{C_dW^(33)};
c_φtb ≡ Re/Im{C_φud^(33)}; c_φQ^(3) ≡ C_φq^(3)(33) (Hermitian, real); c_φQ^- ≡ C_φq^(1)(33) − C_φq^(3)(33);
c_tZ ≡ Re/Im{−s_W C_uB^(33) + c_W C_uW^(33)}; c_tG ≡ Re/Im{C_uG^(33)} (no g_s or y_t factor in the operator).
Four-quark degrees of freedom c_Qq^(3,8), c_Qq^(1,8), c_tq^8, c_Qu^8, c_tu^8, c_Qd^8, c_td^8 and singlet analogues.
The note does not give the map to the anomalous couplings V_L, V_R, g_L, g_R, and does not discuss W helicity
fractions, top or W spin observables (not stated).

Linear dependences (Table 10, LO, 13 TeV, total rates, in permil of the SM rate): pp → tt̄ depends on c_tG at
2.7×10² ‰ per unit coefficient, on c_tW at 0.98 ‰, on c_φQ^(3) at 0.68 ‰, while c_φtb and c_bW have no entry (no
interference with m_b = 0) and c_tG^I gives −0.00098 ‰ (CP-odd parts do not interfere in rates). Single-top t-channel
(Table 11) depends on c_φQ^(3) at 1.2×10² ‰ and c_tW at 84 ‰.

Bounds: Table 4 lists "indicative" individual limits from pre-2018 fits (TopFitter, Englert et al.), e.g. c_tG
[−1.32, 1.24], c_tW [−4.0, 3.5], c_φQ^(3) [−4.1, 2.0]; no marginalised constraints existed. Table 5 lists EDM and
B → X_sγ limits on the CP-violating (imaginary) parts, one operator at a time, Λ = 1 TeV: these are at the
10⁻²–10⁻⁴ level for the top dipoles and c_φtb^I, and the note concludes collider CPV observables will struggle to
compete one at a time, but that in a global setting collider constraints on the CPV coefficients are necessary (it
cites the ATLAS CPV phase in t → bW).

Validity: recommends providing linear S_i and quadratic S_ij terms separately and repeating fits with and without
quadratic terms; notes that normalised distributions, ratios and the top width generate higher powers of C.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| non-Hermitian operators carry Re and Im parts | [I] superscript for Im parts | — | Warsaw basis, Λ = 1 TeV | Sect. 3 | "Non-Hermitian operators are marked with a double dagger (only in the above list)" |
| degrees of freedom tied to broken-phase W, Z, t couplings | c_tW, c_tZ, c_bW, c_φtb, c_tG, c_φQ^(3) | — | baseline flavour | App. "Two-heavy operators" | "we choose to use as degrees of freedom the combinations that involve charged W , Z bosons and tops in the broken phase" |
| c_φtb, c_bW in top-philic scenario | proportional to y_b | — | top-philic | Sect. 4.3 | "appear proportional to yb" |
| tt̄ rate, linear in c_tG | 2.7×10² ‰ | MC ≈15% | LO, 13 TeV | Table 10 | "$\ccc{}{tG}{}$	& \texttt{ctG}	& $2.7\times 10^{2}$" |
| tt̄ rate, linear in c_tG^I | −0.00098 ‰ | MC ≈15% | LO, 13 TeV | Table 10 | "$\ccc{I}{tG}{}$	& \texttt{ctGI}	& $-0.00098$" |
| tt̄ rate, linear in c_tW | 0.98 ‰ | MC ≈15% | LO, 13 TeV | Table 10 | "$\ccc{}{tW}{}$	& \texttt{ctW}	& $0.98$" |
| t-channel rate, linear in c_tW | 84 ‰ | MC ≈15% | LO, 13 TeV | Table 11 | "$\ccc{}{tW}{}$	& \texttt{ctW}	& $84$" |
| indicative c_tG | [−1.32, 1.24] | — | TopFitter, Λ = 1 TeV | Table 4 | "ctG [−1.32, 1.24] [45]" |
| indicative c_tW | [−4.0, 3.5] | — | TopFitter | Table 4 | "ctW [−4.0, 3.5] [45], [−4.1, 4.1] [46]" |
| c_tW^I (EDM; B → X_sγ) | [−8.1, 8.1]·10⁻³ (d_e); [−2.4, 4.5] | — | one at a time | Table 5 | "&$[-8.1,\,8.1]\cdot 10^{-3}$&($d_e$)&\quad$[-2.4,\, 4.5]$" |
| c_tG^I (neutron EDM) | [−6.9, 6.9]·10⁻³ | — | one at a time | Table 5 | "& $[-6.9,\,6.9]\cdot 10^{-3}$&($d_n$)" |
| c_bW^I | [−5.5, 5.5]·10⁻⁴ (d_n); [−4.3, 2.3]·10⁻² (B → X_sγ) | — | one at a time | Table 5 | "& $[-5.5,\, 5.5]\cdot 10^{-4}$&($d_n$)&\quad $[-4.3,\, 2.3]\cdot 10^{-2}$" |
| c_φtb^I | [−0.019, 0.019] (d_n); [−0.052, 0.052] (B → X_sγ) | — | one at a time | Table 5 | "&$[-0.019,\, 0.019]$&($d_n$)&\quad $[-0.052,\, 0.052]$" |
| CPV at LHC vs EDM | EDM stronger | — | individual | App. "Indicative constraints" | "As a result, it will be difficult to reach a similar sensitivity by studying CPV observables at the LHC." |
| CPV in a global fit | collider CPV constraints necessary | — | global | App. "Indicative constraints" | "In a global setting, collider constraints on the CPV Wilson coefficients are therefore necessary to bound unconstrained directions in the parameter space." |
| no marginalised constraints available (2018) | — | — | — | App. "Indicative constraints" | "We note that there is presently no study considering all the operators listed above" |
| quadratic terms from normalisation and width | — | — | — | Sect. 5 | "normalized distributions, ratios, asymmetries, or of the total width appearing in top-quark propagators also generates such higher powers" |

Relations: the conventions used by 2510.23372 (dim6top UFO); 2210.09330 uses its operator names with O_tG normalised
by g_S, and 2501.03311 also uses a g_s-normalised O_tG. Its indicative c_tW and c_tG bounds are much looser than those
of 2504.02958 and 2510.23372. The EDM limits on Im parts remain the reference against which the CP-odd collider
results (1707.05393, 2510.23372) should be compared.

## 1404.1264 — Effective field theory approach to top-quark decay at next-to-leading order in QCD (2014)
- relevance: high; read: Sect. II.A (operators), III.A (mixing), IV.A (t → bW), V.A–B (numerics, Table I).

NLO QCD calculation of t → bW and t → blν in the dimension-six SMEFT (Warsaw basis), including the colour dipole O_tG
(enters only at O(α_s)) and the semileptonic four-fermion operators. Conventions differ from 1802.07237: operators are
normalised with couplings, O_tW = y_t g_W (Q̄σ^{μν}τ^I t)φ̃W^I_{μν}, O_tG = y_t g_s(...), O_φQ^(3) = (i/2) y_t² (...),
O_φφ = i y_t² (φ̃†D_μφ)(t̄γ^μ b) (the right-handed charged current; by its field content the analogue of c_φtb in
1802.07237, our reading), O_bW = y_t g_W (...) (as stated in Sect. II.A); L = Σ (C_i O_i + C_i* O_i†)/Λ². The four
operators O_φQ^(3), O_φφ, O_tW, O_bW are in one-to-one correspondence with the anomalous tbW couplings, but the explicit
map is not written in the numerical section (it refers to Ref. [56] for the NLO width and helicity fractions in terms
of anomalous couplings). Finite W width and m_b ≠ 0 dimension-six effects at LO included; NNLO QCD for the SM part.
The numerical study keeps only O_tW and O_tG: the other operators are said to be tightly constrained by B decays or
not to change the W helicity fractions.

Key results: with Λ = 1 TeV, real coefficients, μ = m_t: F_0 = 0.689 − 0.039 C_tW + 0.0007 C_tG and
F_+ = [1.69 − 0.10 C_tW + 0.03 C_tG]×10⁻³. At O(Λ⁻²) and m_b = 0, F_+ vanishes at tree level for any tbW anomalous
coupling; C_tG (pure NLO) contributes to F_+ about 1/3 of C_tW. Running from Λ = 2 TeV enhances the C_tG effect in
F_0 by ~4 through mixing into C_tW. Helicity pattern of interference terms: SM×O_φQ^(3) gives F_+:F_0:F_− = 0:1:2x²
(same as SM, x = m_W/m_t), SM×O_tW gives 0:1:2. Four-fermion operators: scalar (O_leQt^(1), O_lebQ) give 1:1:1,
tensor O_leQt^(3) gives x²:2−x²:x² (x = m_lν/m_t); their interference is suppressed by a cancellation across the W
peak, so near m_lν ≈ m_W they matter only at O(Λ⁻⁴) (Table I); off-shell m_lν regions are where four-fermion
operators compete. NLO corrections to the partial widths are −8 to −9% (Table I). O(C_tG²) not computed (needs
dimension-eight counterterms).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| tbW operators ↔ anomalous couplings | 4 operators ↔ V_L,R, g_L,R | — | — | Sect. V.A | "These anomalous couplings are in one-to-one correspondence with the" |
| only O_tW, O_tG studied numerically | others B-constrained or no helicity effect | — | — | Sect. V.A | "constrained from B meson decay [79] or do not change the W -helicity fractions" |
| F_0 linear dependence | 0.689 − 0.039C_tW + 0.0007C_tG | scale fixed μ = m_t | Λ = 1 TeV, real C, NLO | Eq. (188) | "=0.689 − 0.039CtW + 0.0007CtG" |
| F_+ linear dependence | [1.69 − 0.10C_tW + 0.03C_tG]×10⁻³ | — | as above | Eq. (189) | "= [1.69 − 0.10CtW + 0.03CtG ] × 10−3" |
| total width | 1.311 + 0.146C_tW − 0.004C_tG GeV | — | as above | Eq. (187) | "= (1.311 + 0.146CtW − 0.004CtG) GeV" |
| F_+ zero at O(Λ⁻²), m_b = 0 | 0 at tree level | — | any tbW anomalous coupling | Sect. V.A | "F+ vanishes at tree level even if anomalous tbW couplings are present" |
| C_tG vs C_tW in F_+ | ~1/3 | — | NLO | Sect. V.A | "contribution from OtG is about 1/3 of that from OtW ," |
| RG mixing O_tG → O_tW | factor ~4 in F_0 | — | Λ = 2 TeV | Sect. V.A | "enhanced by a factor of ∼ 4 due to its mixing into OtW" |
| O_tW interference helicity pattern | F_+:F_0:F_− = 0:1:2 | — | LO | Eq. (192) | "note F+ is always zero" |
| scalar four-fermion pattern | 1:1:1 (flat cos θ) | — | squared terms | Eq. (193) | "differential decay rate has no dependence on cos θ" |
| four-fermion off-shell vs on-shell | O(Λ⁻⁴) comparable to O(Λ⁻²) off-shell | — | t → blν regions | Sect. V.B, Table I | "four-fermion contributions at order Λ−4 are comparable with the two-fermion contributions at order Λ−2" |
| helicity measurements require m_lν = m_W | limits not usable for 4-fermion | — | — | Sect. V.B | "the current limits on the helicity" |
| O(C_tG²) not consistent at dim 6 | needs dim-8 | — | — | Sect. IV.A | "requires counterterms from dimensioneight operators" |
| W width | included | — | — | Sect. V.A | "The off-shellness and finite-width effect of the W is taken into consider." |

Relations: the F_+ = 0 statement at O(Λ⁻²) for m_b = 0 is the same physics as 2610.04971 (V_R and g_L interfere only
∝ m_b in diagonal elements) and 2510.23372 (c_φtb, c_bW quadratic-dominated). Its SM-like helicity pattern for
O_φQ^(3) interference agrees with 2210.09330 and 2510.23372, where O_φQ^(3) only rescales the vertex. Normalisation differs from 1802.07237 (factors
y_t g_W, y_t g_s), so its C_tW is not numerically the dim6top c_tW (not converted here).

## 1508.05271 — A set of top quark spin correlation and polarization observables for the LHC: SM predictions and new physics contributions (2015)
- relevance: high; read: Sect. 3 (effective Lagrangian, decay, bounds), Sect. 4.2 (Table 6 classification, Tables 7–10), Sect. 5, App. A.

Defines a complete set of tt̄ spin observables in the (k, r, n) basis — C(a,b), B_1, B_2 and their sums/differences — with
their P, CP and absorptive properties (Table 6), computes them at NLO QCD + weak in the SM at 8, 13, 14 TeV, and adds
linear NP contributions from a dimension-six Lagrangian for tt̄ production: the chromo-magnetic μ̂_t and chromo-electric
d̂_t dipoles (CP-even / CP-odd), a CP-odd O^g_(−−) and a P-even CP-odd O^g_(−+), and four-quark isospin-0 couplings
ĉ_VV, ĉ_AA, ĉ_VA, ĉ_AV plus isospin-1 ĉ_1,2,3. Conventions: L_NP,g = −(g_s/2m_t)[μ̂_t t̄σG t + d̂_t t̄ iσγ_5 G t] + ...,
with v Re c_hg/(√2Λ²) = −g_s μ̂_t/(2m_t) relative to Degrande et al. (as stated). Lepton-only spin analysers, inclusive
in lepton energies, so top-decay anomalous couplings drop out at linear order.

Key results (13 TeV, inclusive): NP coefficients of C(k,k): ĉ_VV −1.218, μ̂_t 0.917 (SM 0.331);
C(n,n): μ̂_t 2.025; C(n,r)−C(r,n) (P- and CP-odd, related to the triple product ⟨(ℓ̂+×ℓ̂−)·k̂⟩) gets −1.226 ĉ_(−−) and
−4.143 d̂_t and is the most sensitive observable for the top CEDM; B_1(n) − B_2(n) is CP-odd and generated by O^g_(−+);
B_1−B_2 along k, r need absorptive parts (zero in their approximation). Bounds quoted: μ̂_t from cross sections
[−0.019, 0.018] (95%, NLO, d̂_t = 0), CMS 7 TeV Δφ_ℓℓ [−0.043, 0.117]; abs(d̂_t) ≤ 0.15 (68%, Ref. [50]) or ≤ 0.17
(95%, Ref. [55]). Linear approximation valid for abs(μ̂_t), abs(d̂_t) ≲ 0.15 and abs(ĉ_IJ) ≲ 0.1 (linear ≥ 2× bilinear).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| decay anomalous couplings drop out of lepton observables | linear order | — | lepton analysers, energy-inclusive | Sect. 3.2 | "that these observables are not affected by anomalous couplings from top-quark decay if these couplings are small, i.e., if a linear approximation is justified." |
| CP classification of chromo-dipoles | CMDM P,CP-even; CEDM and O_(−−) P,CP-odd; O_(−+) CP-odd | — | — | Sect. 3.1 | "dipole operator and O(−−) are both P- and CP-odd." |
| C(k,k) SM | 0.331 | +0.002 −0.002 scale | 13 TeV NLOW | Table 7 | "0.331+0.002" |
| C(k,k) ∝ ĉ_VV | −1.218 | +0.039 −0.040 scale | 13 TeV | Table 7 | "−1.218+0.039" |
| C(k,k) ∝ μ̂_t | 0.917 | +0.006 −0.006 | 13 TeV | Table 7 | "0.917+0.006" |
| C(n,n) ∝ μ̂_t | 2.025 | +0.025 −0.024 | 13 TeV | Table 7 | "2.025+0.025" |
| C(n,r)−C(r,n) ∝ ĉ_(−−) | −1.226 | +0.007 −0.004 | 13 TeV | Table 7 | "−1.226+0.007" |
| C(n,r)−C(r,n) ∝ d̂_t | −4.143 | +0.053 −0.056 | 13 TeV | Table 7 | "−4.143+0.053" |
| most CEDM-sensitive correlation | C(n,r)−C(r,n) | — | — | Sect. 4.2 item 8 | "show that C(n, r) − C(r, n) is the most sensitive spin correlation observable to search for a top-quark chromo-electric dipole moment" |
| μ̂_t bound (CMS 7 TeV Δφ) | [−0.043, 0.117] | 95% CL | dilepton 7 TeV | Sect. 3.3 | "CMS obtained the bound [9] −0.043 ≤ µ̂t ≤ 0.117 (95% CL)" |
| μ̂_t, d̂_t bound (cross sections) | −0.046 ≤ μ̂_t ≤ 0.024; abs(d̂_t) ≤ 0.17 | 95% CL | Ref. [55] | Sect. 3.3 | "Ref. [55] found a similar result: −0.046 ≤ µ̂t ≤ 0.024 and" |
| linear-approximation domain | abs(μ̂_t), abs(d̂_t) ≲ 0.15; abs(ĉ_IJ) ≲ 0.1 | — | linear ≥ 2× bilinear | Sect. 3.3 | "by requiring that the contributions linear in the anomalous couplings are at least twice as large in magnitude as the bilinear ones" |

Relations: an operator-by-operator LO+NLO-SM catalogue of tt̄ spin observables that precedes the SMEFT entanglement
studies 2203.05619 and 2210.09330 (same observables, different operator normalisation). Its statement that top-decay anomalies do not enter lepton-based
tt̄ spin observables linearly matches 2210.09330's α_ℓ(c_uW) = 1 − O(c²). Its CP-odd observables C(n,r)−C(r,n),
B_1(n)−B_2(n) are the tt̄ analogues of the imaginary off-diagonal SDM elements used in 2604.21857 for WZ. Not
SMEFT-Warsaw normalised; no Wtb-vertex operators in production.

## 2203.05619 — Quantum SMEFT tomography: top quark pair production at the LHC (2022)
- relevance: medium; read: Sects. III–IV, App. A–D (Fano coefficients, concurrence, probabilities).

LO QCD study of tt̄ spin density matrix (Fano coefficients) and entanglement (concurrence, Peres–Horodecki marker Δ) under
CP-even dimension-six operators: O_G, O_φG, O_tG and two-light-two-heavy four-quark octets and singlets; U(2)_q×U(2)_u×U(3)_d
flavour; linear O(Λ⁻²) and squared O(Λ⁻⁴) terms (squared terms called a subset of O(Λ⁻⁴), double insertions and
dimension 8 not included). No bounds derived; illustrative c_tG/Λ² = 0.1 and ±0.7 TeV⁻². No CP-odd operators, no
top-decay operators (not stated as studied).

Key results: at threshold in gg the linear O_tG contributions to individual Fano coefficients cancel in the concurrence
(top pairs stay maximally entangled); the triplet admixture p_gg = 72m_t²(3√2 m_t c_G + v c_tG)²/(7Λ⁴) is purely
quadratic with a flat direction in (c_G, c_tG); in qq̄ at threshold p_qq̄ = 1/2 − 4 c_VA^(8),u/Λ² (P-violating four-quark
combination); the squared dimension-six contribution to the concurrence is always negative; in pp (channel mixture)
the EFT changes entanglement already linearly through the gg/qq̄ balance (Ã).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| overall pattern | dim-6 lowers entanglement | — | LO, CP-even | Abstract | "In general, we find that higher-dimensional effects lower the entanglement predicted in the Standard Model." |
| linear c_tG at threshold (gg) | 0 in concurrence | — | β → 0 | Sect. III.A | "they cancel at the concurrence level, giving zero contribution to the entanglement." |
| triplet probability at threshold | quadratic only, flat direction c_G–c_tG | — | gg, β = 0 | Sect. IV.A | "the squares contribute. In particular, we find a flat direction for a specific combination of cG and ctG" |
| squared term sign | always lowers concurrence | — | all phase space | Sect. V | "contribution to the concurrence is always negative, regardless of the phase-space point." |
| pp mixture | linear effect via channel balance | — | threshold, pp | Sect. III.B | "EFT already at threshold, even at the linear level." |
| CP-even only | — | — | — | Sect. III | "where we restrict ourselves to CP -even operators at" |

Relations: LO precursor of 2210.09330, which studies the same observables at NLO. Normalisation of O_tG not checked
here. No sensitivity numbers; answers Q3 qualitatively only.

## 2210.09330 — Quantum entanglement and top spin correlations in SMEFT at higher orders (2022)
- relevance: high; read: Sect. 2 (operators), 3 (spin analysing powers incl. c_uW), 5 (results), 6 (bounds, Table 4), 7.

NLO QCD (MadGraph5_aMC@NLO + MadSpin, fixed order, 13 TeV, dilepton) study of all CP-even tt̄ spin observables
(B_i + B̄_i, C_ii, C_ij + C_ji, entanglement markers Δ±; D ≡ (Δ⁻+1)/3) for 15 operators — O_tG = g_S Q_uG,33 (note the g_S
factor relative to Warsaw/dim6top) and 14 four-quark operators (7 octets, 7 singlets, LHC Top WG names) — at linear
and quadratic order; inclusive and in a 3×3 (m_tt̄, cos θ) binning. Uses the CMS 35.9 fb⁻¹ spin-density measurement for
one-at-a-time χ² bounds (NLO, quadratic) and projects a binned Run-3 measurement (300 fb⁻¹, 13.6 TeV, present
systematics in each bin). Only CP-even observables and operators are studied.

Decay: O_φq^(3),33 only rescales the tWb vertex (no angular effect). O_uW,33 changes the analysing power of the Wb
pair (W direction) at O(c_uW v²/Λ²), but for the charged lepton the linear (and cubic) terms cancel:
α_ℓ(c_uW) = 1 − O(c_uW² v⁴/Λ⁴), numerically ≲ 10⁻³ for current bounds. Hence lepton-based tt̄ spin observables are clean
of decay-vertex effects; W-direction (hadronic-W) analysers are not.

Key results: c_tG effects are ~10× larger than four-quark ones and change C_ij but not the polarisations B_i (both linear
and squared vanish at LO); B_n + B̄_n never moves (absorptive only); quadratic terms are almost always important for
four-quark operators (singlets interfere only at NLO); B_k + B̄_k probes the axial-vector four-quark combination
(−c_Qq^(8,3) − c_Qq^(8,1) − c_Qu^8 + c_tq^8 + c_tu^8 for uū) which does not enter σ_tt̄ at linear order (which sees
the VV combination); NLO shifts often exceed 3× LO scale variation for colour octets; LO is adequate for c_tG; an
m_tt̄ > 600 GeV cut raises sensitivity by ~10. Bounds (2σ, Λ = 1 TeV): c_tG [−0.18, 0.18] (CMS 36 fb⁻¹ inclusive),
[−0.03, 0.04] (Run-3 projection), global fit [0.00, 0.11] (SMEFiT, individual).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| W-direction analysing power, SM | α_W ≈ 0.394 | — | LO | Eq. (3.4) | "≈ 0.394," |
| c_uW in lepton analysing power | no linear term | — | t → bℓν on shell | Sect. 3 | "the on-shell conditions for final-state leptons remove the linear (and cubic) contribution" |
| c_uW in Wb analysing power | O(c_uW v²/Λ²) | — | — | Sect. 3 | "The spin analyzing power of the W b pair is modified at the cuW, 33 v 2 /Λ2 level" |
| size of c_uW effect on α_ℓ | ≲ 10⁻³ | — | recent bounds | Sect. 3 | "contribution to the lepton spin analyzing power of order 10−3 or less" |
| O_φq^(3) in decay | normalisation only | — | — | Sect. 3 | "The effect of Qϕq, 33 is to rescale the SM value of the tW b vertex" |
| c_tG vs four-quark | ~10× larger | — | inclusive | Sect. 5.1 | "the effect of ctG is approximately ten times larger than the effect of" |
| c_tG and polarisations | C_ij change, B_i unchanged | — | LO | Sect. 5.1 | "without modifying the SM values of each top’s polarization, Bi and B̄j" |
| B_n + B̄_n | not affected | — | all 15 operators | Sect. 5.1 | "never deviates appreciably from its SM value for any of the operators we" |
| quadratic terms | almost always important | — | four-quark | Sect. 5.1 | "of spin observables, are almost always important, and often leading with respect to the" |
| NLO vs LO scale variation | shift > 3× LO band | — | colour octets | Sect. 5.1 | "QCD and NLO QCD often exceeds 3× the LO scale variation" |
| differential gain | ×10 | — | m_tt̄ > 600 GeV | Sect. 5.2 | "physics by a factor of 10 over an inclusive measurement" |
| c_tG bound, CMS inclusive | [−0.18, 0.18] | 2σ | 35.9 fb⁻¹, NLO, quadratic, one at a time | Table 4 | "$\mathcal O_{tG}$ & $[-0.18,0.18]$ & $[-0.03,0.04]$ & $[0.00, 0.11]$" |
| c_tq^8 bound | [−4.2, 3.1] CMS inclusive; [−0.7, 0.5] Run-3 projection; [−0.5, 0.4] global fit | 2σ | as for O_tG | Table 4 | "$\mathcal O_{tq}^{8}$ & $[-4.2,3.1]$ & $[-0.7, 0.5]$ & $[-0.5, 0.4]$" |
| B_k + B̄_k probes AV four-quark combinations | linear, LO QCD | — | uū: −c_Qq^(8,3) − c_Qq^(8,1) − c_Qu^8 + c_tq^8 + c_tu^8 | Sect. 5.1, Eqs. (5.2)–(5.3) | "LO QCD the coupling of new physics to Bk + B k , at linear order, is only through the" |
| one binned spin measurement competitive with global fit | — | — | projection | Sect. 7 | "spin density matrix would yield constraints competitive with the current full global fit to" |
| LO adequate for c_tG | — | — | — | Sect. 7 | "moment operator OtG , for which a LO analysis is found to be adequate." |
| narrow-width check | 10⁻³ level | — | LO validation | Sect. 4 | "All our checks show deviations at the 10−3 level" |

Relations: confirms at NLO the LO patterns of 1508.05271 and 2203.05619. Its α_ℓ result explains why 1508.05271 can
neglect decay anomalies; the linear c_uW dependence of the W-direction analysing power is the tt̄-side counterpart of
the linear F_0(C_tW) of 1404.1264. Its c_tG bound from CMS spin correlations sits beside the CMS combined-fit c_tG
interval (2504.02958); the normalisations differ by g_s (not converted).

## 2307.09675 — Probing new physics through entanglement in diboson production (2023)
- relevance: medium; read: Sects. 2.2 (SMEFT couplings, Table 1), 3 (qutrit formalism), 5.2 (hadron collider), 6.

LO study of the two-qutrit spin density matrix of WW, ZZ, WZ at lepton and proton colliders (Gell-Mann/Fano
parametrisation, lower concurrence bound C_LB, purity, Bell indicator) under the CP-even dimension-six operators of its
Table 1 (among them O_φq^(3) and O_W), linear O(Λ⁻²) only. Not top physics: no top operators; relevant only as the
method reference for W–W spin correlations and for the argument that spin observables help most for operators that do
not interfere in differential cross sections. Bounds in Table 1 are taken from the SMEFiT O(Λ⁻⁴) fit.

Key results: in pp the entanglement pattern is diluted by summing partonic channels; the pure-BSM triple-gauge
coupling δλ_V (O_W) can be disruptive at high energy; ZZ is the least promising; at a proton collider the spin
observables probe nearly the same parameter-space directions as the differential cross section. pp WW SM reference at
m_WW = 500 GeV, θ = π/2: C_LB^SM = 0.73, purity 0.64 (Fig. 14 caption, "SM = 0.73 and P SM = 0.64 as a function of the").

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| main claim | gain for non-interfering operators | — | LO, Λ⁻² | Abstract | "operators whose contributions do not interfere with the Standard Model amplitudes at the" |
| pp: little gain over σ | — | — | WW, m_WW = 500 GeV, cos θ = 0 | Sect. 5.2 | "we do not find that we gain much from the chosen spinrelated observables" |
| ZZ | least promising | — | pp | Sect. 5.2 | "is the least promising process to probe dimension-6 effects at the level of the spin density" |
| channel dilution | strong | — | pp WW | Sect. 5.2 | "It is interesting to observe the strong dilution of the entanglement pattern," |
| c_φq^(3) bound used | [−0.21, 0.05] | 95% | SMEFiT O(Λ⁻⁴), light quarks | Table 1 | "\tau^{ I}q\big)$ & $\left[-0.21,0.05\right]$" |

Relations: same group and formalism as 2203.05619; 2604.21857 extends the WZ case to CP-odd O_W̃ via imaginary SDM
elements. Does not address W from top decay.

## 2501.03311 — The trace distance between density matrices, a nifty tool in new-physics searches (2025)
- relevance: medium; read: Sect. 2 (distances, χ²), Sect. 3 (top chromomagnetic dipole, Table 1).

Proposes the trace distance D^T(ρ_NP, ρ_SM) (and fidelity distance) between spin density matrices as a test
statistic, optionally plus the cross section. First application: top chromomagnetic moment μ_t, with
μ_t = −√2 m_t v c_tG/Λ² for O_tG = g_s(Q̄σT t)H̃G (c_tG/Λ² = 0.1 TeV⁻² gives μ_t = −0.006), linear in μ_t, using the CMS
138 fb⁻¹ tt̄ spin-correlation coefficients C_ij in the bin m_tt̄ > 800 GeV, abs(cos Θ) < 0.4. The top chromo-electric
dipole is not constrained. NLO QCD dipole contribution estimated as subdominant for abs(μ_t) ≤ 0.1.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| μ_t ↔ c_tG | c_tG/Λ² = 0.1 TeV⁻² ↔ μ_t = −0.006 | — | g_s-normalised O_tG | Sect. 3 | "so that ctG /Λ2 = 0.1/[1TeV]2 yields µt = −0.006. Notice the change of sign." |
| μ_t from trace distance | −0.025 ≤ abs(μ_t) ≤ 0.037 (as printed, with modulus bars) | 95% CL | CMS 138 fb⁻¹, m_tt̄ > 800 GeV, abs(cos Θ) < 0.4 | Table 1 ("This work") | "Table 1: 95% CL limits for the chromomagnetic dipole moment of the top quark µt" |
| benchmark from σ_tt̄ | −0.046 ≤ μ_t ≤ 0.040 | 95% CL | LHC + Tevatron | Table 1 | "$-0.046\leq\mu_{t} \leq 0.040 $" |
| global fit | −0.004 ≤ μ_t ≤ 0.007 | 95% CL | Brivio et al. | Table 1 | "current limit, −0.004 ≤ µt ≤ 0.007, is obtained by simultaneously using cross sections of many different processes" |
| spin correlations vs σ | comparable bound | — | spin data >10% vs σ ≈5% relative uncertainty | Sect. 3 | "bound on the chromomagnetic dipole moment comparable to that given by a combination of cross" |

Relations: same physics as 2210.09330's CMS-based c_tG bound but a different statistic, newer data and a single
high-mass bin. The printed interval for this work has modulus bars around μ_t with a negative lower edge, as in the
source.

## 2604.21857 — Odd Physics Off the Diagonal: Constraining CP-violating SMEFT with Quantum Tomography (2026)
- relevance: medium (method for (c)); read: Sects. 1–3 (SDM, Gell-Mann parameters), 5 (limits), 6, App. A.

LO MadGraph study (SMEFTsim U35, m_W scheme) of pp → W⁺Z → e⁺ν μ⁺μ⁻ at 13 TeV, reconstructing the full 9×9 WZ spin
density matrix (Wigner-P moments a_i, b_j, c_ij) to separate CP-even O_W from CP-odd O_W̃. Interference with CP-even
amplitudes is real, with CP-odd amplitudes purely imaginary, so O_W̃ populates imaginary off-diagonal SDM elements;
quadratic terms of O_W and O_W̃ have distinct off-diagonal patterns although the azimuthal angle φ is degenerate.
Asimov χ² at 140 fb⁻¹, no backgrounds or systematics, neutrino two-fold ambiguity included in the fiducial setup.
Not top physics; method reference for CP-odd observables in a W spin density matrix.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| CP-odd interference is imaginary | — | — | amplitude relation | Sect. 1 | "interference with CP-even BSM amplitudes results in a real contribution to the matrix element, while interference with CP-odd BSM amplitudes produces purely imaginary ones," |
| SDM separates even/odd | real vs imaginary off-diagonal | — | interference | Sect. 6 | "part, while the CP-odd contribution generates characteristic imaginary off-diagonal structure." |
| SDM (shape+yield) limits c_W; c_W̃ | [−0.087, +0.089]; [−0.270, +0.264] | 95% CL, stat only | 140 fb⁻¹ Asimov, fiducial, profiled | App. A, profiled-limits table | "& $[-0.087,\;+0.089]$ & $[-0.270,\;+0.264]$" |
| p_T^Z (shape+yield) limits | [−0.106, +0.112]; [−0.139, +0.138] | 95% CL | same | App. A, profiled-limits table | "& $[-0.106,\;+0.112]$ & $[-0.139,\;+0.138]$" |
| neutrino ambiguity | degrades some SDM components | — | fiducial | Sect. 6 | "degrades sensitivity to a subset of SDM components" |

Relations: the diboson analogue of 1508.05271's CP-odd tt̄ correlations and of the Im c_tW phase measured in single top
(1707.05393, 2510.23372). Extends 2307.09675 to CP-odd operators and to quadratic terms.

## 2610.04971 — Probing anomalous Wtb couplings through bW spin correlations in top-quark pair production at the HL-LHC (2026)
- relevance: high; read: Sects. 2 (Lagrangian, bW density matrix, coupling dependence), 6 (results, Table IV), 7.

Builds the 6×6 bW spin density matrix of t → bW (b polarisation B̃_i, W vector polarisation d̃_i and tensor
alignment q̃_ij, correlations C̃_ij, C̃^i_jk) from an unpolarised top, with the anomalous-coupling Lagrangian
L = −(g_W/√2) b̄γ^μ(V_L P_L + V_R P_R) t W⁻ − (g_W/√2) b̄ (iσ^{μν}p_ν/M_W)(g_L P_L + g_R P_R) t W⁻ + h.c. (SM V_L = 1).
b polarisation via semileptonic Λ_b decay (retention factor r = 0.5–0.8), W via leptons; tt̄ semileptonic at 14 TeV,
3000 fb⁻¹, N_t ≃ N_t̄ ≃ 6600 effective events; statistical only, one coupling at a time. No SMEFT map given.

Key results: for m_b → 0 the terms linear in V_R sit only in off-diagonal elements that vanish when either the b spin
or the W polarisation is traced over, so the decay rate and W helicity fractions are only quadratic in V_R; the same
holds for g_L; g_R interferes linearly with the SM in conventional W polarisation observables. Projected 95% intervals:
Re/Im V_R [−0.037, 0.037], Re/Im g_L [−0.028, 0.028], Re g_R [−0.021, 0.021], Im g_R [−0.13, 0.13], i.e. ×8 (V_R)
and ×~6 (g_L) better than a previous projection based on single-top rates and helicity fractions.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| V_R not linear in helicity fractions | quadratic only | — | m_b → 0 | Sect. II.C | "no linear sensitivity to VR and depend" |
| linear V_R needs joint bW | off-diagonal bW | — | — | Sect. II.C | "or the W-boson polarization is traced over. Their linear sensitivity to VR is therefore accessible" |
| g_R linear in W observables | unsuppressed | — | — | Sect. II.C | "amplitude without suppression by the b-quark mass, thereby generating potentially sizable linear" |
| projected V_R | Re, Im ∈ [−0.037, 0.037] | 95% CL, stat | HL-LHC 3 ab⁻¹, r = 0.5 | Sect. 6, Table IV | "Re(VR ) ∈ [−0.037, 0.037], Im(VR ) ∈ [−0.037, 0.037]," |
| projected g_R | Re [−0.021, 0.021]; Im [−0.13, 0.13] | 95% CL, stat | same | Sect. 6 | "Re(gR ) ∈ [−0.021, 0.021], Im(gR ) ∈ [−0.13, 0.13]." |
| projected g_L and previous | [−0.028, 0.028]; prev. Re V_R [−0.28, 0.32] | — | same | Table IV | "Our method [-0.037 , 0.037] [-0.037 , 0.037] [-0.028 , 0.028] [-0.028 , 0.028] [-0.021 , 0.021] [-0.13 , 0.13]" |
| gain factors | V_R ×8, g_L ×~6 | — | — | Abstract | "with the sensitivity to VR enhanced by a factor of 8 and that to gL by a factor of about 6." |

Relations: generalises 1404.1264's statement that F_+ vanishes at O(Λ⁻²) for m_b = 0 to the full bW matrix and shows where the missing
linear terms live; agrees with 2510.23372 that c_φtb (∝ V_R) and c_bW (∝ g_L) are quadratic-dominated in W-only
observables. Relevant negative result for our analysis: a W-only density matrix from an unpolarised top has no
linear V_R or g_L sensitivity (m_b → 0).

## 1707.05393 — Analysis of the Wtb vertex from the measurement of triple-differential angular decay rates of single top quarks produced in the t-channel at √s = 8 TeV with the ATLAS detector (2017)
- relevance: high; read: Sects. 1–2 (Lagrangian, helicity amplitudes, generalised fractions and phases), 11–12.

Measurement (20.2 fb⁻¹, 8 TeV) of the triple-differential decay rate of polarised t-channel single tops in (θ, θ*, φ*),
analysed in a Fourier-dual space, giving the generalised helicity fractions and phases f_1, f_1⁺, f_0⁺, δ_+, δ_− and the
polarisation P, then limits on complex anomalous couplings with no assumptions on the other couplings. Lagrangian as
in 2610.04971 (g/√2 normalisation, V_L = V_tb in the SM); the four complex couplings "can be identified with the
dimension-six operators’" Wilson coefficients (map not written). At LO with m_b = 0 the squared helicity amplitudes are
2 abs(x_W V_R − g_L)², abs(V_R − x_W g_L)², 2 abs(x_W V_L − g_R)², abs(V_L − x_W g_R)² (up to a common factor), for
(λ_W, λ_b) = (1, 1/2), (0, 1/2), (−1, −1/2), (0, −1/2). δ_− is fixed by the relative phase of V_L and g_R, so Im g_R is
measured through δ_−; the interference terms carrying the phases are multiplied by P sin θ, i.e. need a polarised
top. F_R = f_1 f_1⁺, F_0 = 1 − f_1, F_L = f_1(1 − f_1⁺). B-physics bounds are tight only one coefficient at a time
(a V_R–g_L combination).

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| phases ↔ couplings | δ_+ ↔ arg(V_R, g_L), δ_− ↔ arg(V_L, g_R) | — | LO | Sect. 2 | "determined by the relative phases between VR and gL and between VL and gR , respectively." |
| f_1 | 0.30 | ±0.05 (total) | 8 TeV, 20.2 fb⁻¹ | Abstract | "The fraction of decays containing transversely polarised W bosons is measured to be f1 = 0.30±0.05." |
| Re g_R/V_L, Im g_R/V_L | [−0.12, 0.17], [−0.07, 0.06] | 95% CL | no assumption on other couplings | Abstract | "95% CL on the ratio of the complex coupling parameters Re gR /VL ∈ [−0.12, 0.17] and" |
| abs(V_R/V_L), abs(g_L/V_L), P | < 0.37, < 0.29, P > 0.72 | 95% CL | same | Sect. 12 | "Constraints at 95% CL are also placed on the magnitudes of the ratios" |
| P sin θ multiplies phase-carrying interference | — | — | LO | Sect. 2 | "P sin θ sin θ* (1 − cos θ* ) Re e−iφ A−1,− 1 A∗0,− 1" |
| B physics bounds | tight only one at a time | — | — | Sect. 1 | "Considering one coefficient at a time results in very tight constraints on a particular combination of VR and gL" |
| f_0⁺ needs polarised tops | — | — | — | Sect. 11 | "The contributions can only be separated in an analysis with polarised top" |
| helicity fractions see only magnitudes | real couplings assumed | — | earlier measurements | Sect. 1 | "are sensitive to the magnitude of combinations of anomalous couplings, which are assumed" |
| EDM vs direct Im g_R | direct competitive in global fit | — | — | Sect. 1 | "cannot constrain Im gR better than direct" |

Relations: the CP-odd Im g_R (↔ Im c_tW) bound here is the collider counterpart of the EDM limit in 1802.07237, and
the text states that in a global fit the EDMs do not beat it. Superseded in EFT language by 2510.23372. The need for
a polarised top to see the phases is the single-top analogue of the tt̄ situation, where the transverse (n̂) top
polarisation is about 0.5% in the SM (1508.05271), so the spin reference would have to come from the correlated partner
top (inference; not studied in any source).

## 2510.23372 — Constraints on effective field theories via quadruple-differential angular decay rates from t-channel single-top-quark production at √s = 13 TeV with the ATLAS detector (2025/2026)
- relevance: high; read: Sects. 1–2 (WC choice and anomalous-coupling map), 8.2 (morphing), 9 (Tables 6–7, Figs. 10–12), 10.

ATLAS 140 fb⁻¹ analysis of the fourfold angular distribution (θ, φ, θ*, φ*) of polarised t-channel single tops,
projected on M-functions, fitted with yields in two p_T regions, interpreted with the dim6top UFO (LHC Top WG
conventions) at up to fourth order in the WCs (production and decay both depend on them), with an LO→NLO correction.
Seven parameters: C_φQ (= c_φQ^(3)), Re/Im c_tW, Re/Im c_bW, c_φtb (taken real positive, the phase being carried by
c_bW), C_Qq (= c_Qq^(3,1)). Physical-basis content: O_φQ^(3) modifies V_L (V_L = V_tb(1 + v²/Λ² C_φQ)), O_φtb gives a
right-handed vector coupling, O_tW and O_bW right- and left-handed tensor couplings; Im parts are CP violating. O_φQ^(3)
has the SM Lorentz structure and affects only the rate; normalised angular data constrain only ratios to V_L. c_φtb and
c_bW feed right-handed-b amplitudes with no sizeable SM interference (quadratic-dominated). Im c_tW is constrained by the
imaginary parts of the M-function coefficients. A real-part-only ATLAS W-helicity interpretation is cited as earlier.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| V_L ↔ C_φQ | V_L = V_tb(1 + v²C_φQ/Λ²) | — | — | Sect. 2 | "V_\text{L} &= V_{tb}\left(1 + \frac{v^2}{\Lambda^2} \cpq\right)" |
| Lorentz structures | O_φtb: right-handed vector; O_bW, O_tW: left/right tensor | — | — | Sect. 2 | "while O 𝜑𝑡 𝑏 induces a right-handed vector coupling and O𝑏𝑊 and O𝑡𝑊 contribute as left-handed and right-handed tensor couplings, respectively." |
| φQ in shapes | ratios only | — | — | Sect. 2 | "angular distributions only constrains the ratios of coefficients" |
| Re c_tW | [−0.12, +0.26] profiled; [+0.02, +0.34] individual | 95% CL, stat+syst | 140 fb⁻¹, 13 TeV | Table 7 | "& \([-0.03, +0.17]\) & \([-0.12, +0.26]\)  & \([+0.10, +0.26]\) & \([+0.02, +0.34]\)" |
| Im c_tW | [−0.10, +0.13] profiled; [−0.08, +0.12] individual | 95% CL | same | Table 7 | "& \([-0.04, +0.07]\) & \([-0.10, +0.13]\) \ & \([-0.03, +0.07]\) & \([-0.08, +0.12]\)" |
| c_φtb | [−5.8, +4.8] profiled; [−4.6, +2.6] individual | 95% CL | same | Table 7 | "& \([-4.6, -2.3] \cup [+0.5, +3.8]\) & \([-5.8, +4.8]\) & \([-3.6, +1.0]\) & \([-4.6, +2.6]\)" |
| Re c_bW | [−1.4, +1.8] profiled; [−0.5, +0.7] individual | 95% CL | same | Table 7 | "& \([-1.0, 0.0] \cup [+0.2, +1.4]\) & \([-1.4, +1.8]\) & \([-0.2, +0.4]\) & \([-0.5, +0.7]\)" |
| Im c_bW | [−0.9, +0.9] profiled; [−0.6, +0.6] individual | 95% CL | same | Table 7 | "& \([-0.4, +0.5]\) & \([-0.9, +0.9]\)  & \([-0.3, +0.3]\) & \([-0.6, +0.6]\)" |
| C_φQ | [−0.19, +1.2] profiled; [−0.75, +0.41] individual | 95% CL | same | Table 7 | "& \([+0.17, +0.86]\) & \([-0.19, +1.2]~~\)  & \([-0.45, +0.13]\) & \([-0.75, +0.41]\)" |
| C_Qq (c_Qq^(3,1)) | [+0.08, +0.50] profiled (2.8σ from SM) | 95% CL | same | Table 7, Sect. 9 | "The fitted result of 𝐶𝑄𝑞 , which corresponds to a 2.8𝜎 deviation from the SM" |
| quadratic-dominated WCs | c_φtb, Re/Im c_bW | — | — | Sect. 9 | "Reduced fit: WCs that are dominated by quadratic dependencies" |
| order of polynomial | up to 4th order | — | production × decay | Sect. 8.2 | "most fourth-order, as the amplitude is at most quadratic in the WCs and the cross-section is obtained from" |
| earlier W-helicity input | real parts only | — | ATLAS W helicity | Sect. 1 | "have also been obtained from an ATLAS" |

Relations: the current direct bounds on Re/Im c_tW, c_bW, c_φtb in the LHC Top WG convention. Its Re c_tW interval
[−0.12, +0.26] sits beside the CMS combined-fit interval [−0.30, 0.03] (2504.02958, H → γγ-driven per its Fig. 11);
the two use different UFO conventions and flavour schemes (not compared numerically here). Its Im c_tW interval
[−0.10, +0.13] compares with the electron-EDM one-at-a-time interval [−8.1, 8.1]·10⁻³ of 1802.07237. Confirms 1404.1264/2610.04971 on which WCs
interfere.

## 2504.02958 — Combined effective field theory interpretation of Higgs boson, electroweak vector boson, top quark, and multijet measurements (CMS, 2025)
- relevance: medium; read: Sects. 1, 3 (input analyses, tt̄ and tt̄X), 5 (parameterisation), 7 (results), App. E (Tables E.2–E.3), Fig. 11.

CMS global fit (13 TeV, 36.3–138 fb⁻¹) of H → γγ STXS, Wγ, Z → νν, WW, tt̄ (lepton+jets, differential m_tt̄), tt̄X
(multilepton EFT analysis) and inclusive jets, plus LEP/SLD EWPO. SMEFTsim, topU3l flavour symmetry, {m_W, m_Z, G_F}
scheme, 129 CP-even operators (CP-violating variants excluded: no CP-sensitive observables); 64 WCs constrained
individually, 43 eigen-directions simultaneously. Linear-only main results, linear+quadratic also given; propagator
corrections linear only; no double insertions. No W-helicity, no single-top, no spin-correlation inputs (inputs listed
in Sect. 3). Fig. 11 lower panel gives each measurement's share of each individual constraint.

| result | value | uncertainties | conditions | location | quote |
|---|---|---|---|---|---|
| CP-odd operators excluded | 129 CP-even WCs | — | topU3l | Sect. 1 | "can distinguish between CP-conserving and CP-violating effects. This leaves a total of 129" |
| Re c_tW | exp [−0.16, 0.15]; obs [−0.30, 0.03] (linear); obs [−0.26, 0.03] (lin+quad) | 95% CL | individual | Table E.2 | "\ctwre$/\Lambda^2$ & $[-0.16, 0.15]$ & $[-0.30, 0.03]$ & $-0.13$ & $[-0.15, 0.15]$ & $[-0.26, 0.03]$ & $-0.11$" |
| Re c_tG | exp [−0.17, 0.16]; obs [−0.27, 0.07] (linear); obs [−0.19, 0.07] (lin+quad) | 95% CL | individual | Table E.3 | "\ctgre$/\Lambda^2$ & $[-0.17, 0.16]$ & $[-0.27, 0.07]$ & $-0.09$ & $[-0.15, 0.17]$ & $[-0.19, 0.07]$ & $-0.07$" |
| c_HQ^(3) | obs [−0.024, 0.056] | 95% CL | individual, linear | Table E.2 | "\chq{3}$/\Lambda^2$ & $[-0.040, 0.040]$ & $[-0.024, 0.056]$ & $+0.016$" |
| Re c_tB | obs [−0.161, 0.015] | 95% CL | individual, linear | Table E.2 | "\ctbre$/\Lambda^2$ & $[-0.087, 0.078]$ & $[-0.161, 0.015]$ & $-0.068$" |
| c_qt^(8) | obs [−0.23, 0.08] | 95% CL | individual, linear | Table E.2 | "\ctj{8}$/\Lambda^2$ & $[-0.15, 0.15]$ & $[-0.23, 0.08]$ & $-0.08$" |
| c_Qq^(1,8) | obs [−0.31, 0.08] | 95% CL | individual, linear | Table E.3 | "\cqj{1}{8}$/\Lambda^2$ & $[-0.20, 0.20]$ & $[-0.31, 0.08]$ & $-0.12$" |
| c_Qq^(3,1) | obs [−0.54, 0.15] lin; [−0.062, 0.049] lin+quad | 95% CL | individual | Table E.3 | "\cqj{3}{1}$/\Lambda^2$ & $[-0.35, 0.35]$ & $[-0.54, 0.15]$ & $-0.20$ & $[-0.102, 0.084]$ & $[-0.062, 0.049]$" |
| dominant input for c_tW | H → γγ ≈ 1 (read from Fig. 11, approximate) | figure-only | Fig. 11 | Fig. 11 | figure-only, Fig. 11 (no quote) |
| dominant inputs for c_tG | H → γγ ≈ 0.6 (read from Fig. 11, approximate), remainder tt̄ and tt̄X | figure-only | Fig. 11 | Fig. 11 | figure-only, Fig. 11 (no quote) |
| propagator/double insertions | linear only; avoided | — | — | Sect. 5 | "that double insertions—the inclusion of multiple new physics interactions—in a single diagram" |
| tt̄-dominated WCs best fit < 0 | — | — | — | Sect. 7 | "operators generally have positive interference terms" |

Relations: the only CMS global constraint on Re c_tW, Re c_tG and c_HQ^(3) among the sources; does not use any top-decay
angular or spin information, so the spin-based results (2210.09330, 2501.03311, 1707.05393, 2510.23372) are
complementary inputs. SMEFTsim conventions (Warsaw, no g_s on O_uG) differ from SMEFTatNLO (g_s on O_tG).

## Cross-source observations
- Wtb interference structure is consistent across 1404.1264, 2610.04971, 2510.23372, 1707.05393: at O(Λ⁻²) and m_b → 0
  only the left-handed-b amplitudes interfere with the SM, i.e. c_φQ^(3) (↔ V_L, normalisation only, no angular
  effect: 1404.1264, 2210.09330, 2510.23372) and c_tW (↔ g_R, changes F_0/F_L and the W-direction analysing power
  linearly); c_φtb (↔ V_R) and c_bW (↔ g_L) enter W-helicity observables only quadratically (2510.23372 "dominated by
  quadratic dependencies"; 2610.04971 linear terms only in joint bW off-diagonals; 1404.1264 F_+ = 0).
- CP-odd parts: Im c_tW (↔ Im g_R) appears as a phase between W helicity amplitudes (δ_− in 1707.05393, imaginary
  M-function coefficients in 2510.23372); both analyses rely on the large polarisation of t-channel tops. In tt̄ the
  SM transverse (n̂) top polarisation is about 0.5% (1508.05271), so a single-W SDM from tt̄ would need the partner top
  as the spin reference (inference); no source computes this (Gaps). Im c_tG (CEDM) is accessed through C(n,r)−C(r,n),
  equivalently the triple product ⟨(ℓ̂+×ℓ̂−)·k̂⟩ (1508.05271). Off-diagonal imaginary SDM entries as the generic CP-odd signature: 2604.21857 (WZ, O_W̃).
- Decay-vertex leakage into tt̄ spin observables: lepton analysers are insensitive to c_tW at linear order
  (1508.05271 general statement; 2210.09330 α_ℓ = 1 − O(c²)), but the W-direction analysing power (α_W ≈ 0.394) shifts
  linearly with c_uW (2210.09330). For a hadronic-W-based analysis this means c_tW enters both the W SDM and any
  W-based top-spin reconstruction at linear order (inference from 2210.09330, Sect. 3).
- tt̄ production: c_tG is the dominant linear operator for spin correlations (≈10× four-quark, 2210.09330), changes C_ij
  but not B_i; four-quark octets enter C_ij via VV combinations and B_k + B̄_k via AV combinations (2210.09330,
  1508.05271, 2203.05619); singlets only quadratically at LO.
- c_tG bounds across sources (normalisations differ, not converted): CMS 36 fb⁻¹ spin [−0.18, 0.18] (2210.09330, g_s
  normalised), SMEFiT individual [0.00, 0.11] (quoted in 2210.09330), CMS combined obs [−0.27, 0.07] (2504.02958,
  SMEFTsim), μ_t from CMS 138 fb⁻¹ spin correlations −0.025…0.037 (2501.03311), TopFitter [−1.32, 1.24] (1802.07237, 2018).
- Re c_tW: ATLAS single top [−0.12, +0.26] profiled (2510.23372, dim6top) and CMS combined obs [−0.30, 0.03]
  (2504.02958, SMEFTsim, H → γγ-dominated, figure-only); best fits on opposite sides of zero (ATLAS reduced fit central
  0.12; CMS linear best fit −0.13). Im c_tW: ATLAS [−0.10, +0.13] vs electron EDM [−8.1, 8.1]·10⁻³ (1802.07237, one at a
  time; 1707.05393 states EDMs in a global fit do not beat direct Im g_R).
- Where helicity fractions / spin correlations already enter fits: W helicity → ATLAS real-part interpretation (cited in
  2510.23372), old anomalous-coupling fits (1404.1264, 1707.05393 Sect. 1); tt̄ spin correlations → only one-at-a-time
  reinterpretations (2210.09330, 2501.03311). The CMS global fit (2504.02958) and the 2018 indicative table (1802.07237)
  contain neither.
- Validity: quadratic terms important for four-quark operators in spin observables (2210.09330), small for c_tG
  (2210.09330, 2501.03311, linear validity abs(μ̂_t) ≲ 0.15 in 1508.05271); O(C_tG²) in the decay needs dim-8 counterterms
  (1404.1264); propagator/width corrections only linear (2504.02958) and normalised observables generate higher powers
  (1802.07237); polynomial up to fourth order when production and decay share the vertex (2510.23372). NLO QCD: decay
  widths −8 to −9% (1404.1264), C_tG enters t → bW only at NLO with 1/3 of C_tW's F_+ effect and ×4 RG enhancement in
  F_0; for tt̄ spin observables LO is adequate for c_tG but LO scale bands underestimate the NLO shifts of the colour
  octets (2210.09330).

## Gaps
- No source computes the SMEFT dependence of the full single-W spin density matrix in tt̄ (off-diagonal elements,
  normal/transverse W polarisation relative to the partner top, tensor alignment) for either hadronic or leptonic W;
  the closest are 1707.05393/2510.23372 (single top, polarised) and 2610.04971 (bW, unpolarised top, needs Λ_b).
- No source studies W–W or W–top spin correlations in tt̄ (the 3×3 or 3×2 joint matrices) in SMEFT, nor CP-odd
  W–W observables in tt̄. Which operators enter them at O(Λ⁻²) is therefore unknown from these sources; an inference is
  that production operators (c_tG, four-quark) enter through the tt̄ correlation matrix and decay operators (c_tW) through
  the t → W b transfer matrix (to be checked by a computation, e.g. MadGraph reweighting of tt̄ with dim6top).
- Explicit numerical map V_R, g_L, g_R ↔ c_φtb, c_bW, c_tW (with normalisation factors) is not written in any source read
  (1404.1264 asserts one-to-one, 2510.23372 gives only V_L and the Lorentz structures).
- No global fit with CP-odd top operators at the LHC among the sources (2504.02958 excludes them); Im c_tG collider
  bounds in Warsaw normalisation not given (only d̂_t in 1508.05271's convention).
- NLO QCD effects on off-diagonal/CP-odd W SDM elements and on W-direction analysing powers with c_tW: not covered.
- Hadronic W specifics (W → qq̄' analysing power with EFT) are not addressed by any source.
- Candidates (not read): 0811.3842 (Aguilar-Saavedra, "A minimal set of top anomalous couplings", the Wtb ↔ operator map;
  found as a scope seed and in 1802.07237's bibliography); 1008.3869 (Zhang & Willenbrock, "Effective-Field-Theory
  Approach to Top-Quark Production and Decay"; cited as Zhang:2010dr in 2210.09330 and 1508.05271 for decay-vertex
  operators); 2105.00006 (SMEFiT, "Combined SMEFT interpretation of Higgs, diboson, and top quark data from the LHC";
  source of the current-global-fit column in 2210.09330 Table 4 and 2307.09675 Table 1).

## Operators ranked for this analysis
Ranking (from the sources only): order of interference in the observables of (a) single-W SDM in t → Wb, (b) W–W/W–top
correlations in tt̄, (c) CP-odd combinations; then size of the present bound relative to the expected effect.

1. **Re c_tW** (O_uW^(33); ↔ g_R). (a) linear: F_0, F_L change at O(Λ⁻²) with interference pattern F_+:F_0:F_− = 0:1:2
   (1404.1264, "note F+ is always zero"); W-direction analysing power shifts at O(c_uW v²/Λ²) while the lepton's does not
   (2210.09330, "The spin analyzing power of the W b pair is modified at the cuW, 33 v 2 /Λ2 level"); g_R interferes
   linearly in W polarisation observables (2610.04971). (b) enters tt̄ spin observables through the decay only (inference).
   Bounds: ATLAS 13 TeV, 140 fb⁻¹, single top, profiled 95% [−0.12, +0.26] ("& \([-0.03, +0.17]\) & \([-0.12, +0.26]\)  &
   \([+0.10, +0.26]\) & \([+0.02, +0.34]\)", 2510.23372 Table 7); CMS combined, individual, linear, observed [−0.30, 0.03]
   ("\ctwre$/\Lambda^2$ & $[-0.16, 0.15]$ & $[-0.30, 0.03]$ & $-0.13$ & $[-0.15, 0.15]$ & $[-0.26, 0.03]$ & $-0.11$",
   2504.02958 Table E.2), constraint ≈ 1 from H → γγ (read from Fig. 11, approximate).
2. **Im c_tW** (CP-odd; ↔ Im g_R). (c) linear, but only through phases between W helicity amplitudes (δ_−), i.e.
   off-diagonal/normal-polarisation terms that need a top spin reference ("determined by the relative phases between VR
   and gL and between VL and gR , respectively.", 1707.05393). Bounds: ATLAS 13 TeV profiled [−0.10, +0.13] ("& \([-0.04,
   +0.07]\) & \([-0.10, +0.13]\) \ & \([-0.03, +0.07]\) & \([-0.08, +0.12]\)", 2510.23372); ATLAS 8 TeV Im g_R/V_L
   [−0.07, 0.06] (1707.05393 abstract); electron EDM, one at a time, [−8.1, 8.1]·10⁻³ ("&$[-8.1,\,8.1]\cdot
   10^{-3}$&($d_e$)&\quad$[-2.4,\, 4.5]$", 1802.07237 Table 5); HL-LHC bW projection Im g_R [−0.13, 0.13] ("Re(gR ) ∈
   [−0.021, 0.021], Im(gR ) ∈ [−0.13, 0.13].", 2610.04971).
3. **Re c_tG** (O_uG^(33), chromo-magnetic). (b) linear and large in tt̄ correlations C_ij, D, Δ (≈10× four-quark), not
   in single-top polarisations ("without modifying the SM values of each top’s polarization, Bi and B̄j", 2210.09330);
   (a) only at NLO in t → bW, F_+ contribution ~1/3 of C_tW, and RG mixing into C_tW ("enhanced by a factor of ∼ 4 due to
   its mixing into OtW", 1404.1264). Bounds: CMS spin correlations 36 fb⁻¹ [−0.18, 0.18], SMEFiT individual [0.00, 0.11],
   Run-3 projection [−0.03, 0.04] ("$\mathcal O_{tG}$ & $[-0.18,0.18]$ & $[-0.03,0.04]$ & $[0.00, 0.11]$", 2210.09330,
   g_s-normalised); CMS combined observed linear [−0.27, 0.07] ("\ctgre$/\Lambda^2$ & $[-0.17, 0.16]$ & $[-0.27, 0.07]$ &
   $-0.09$ & $[-0.15, 0.17]$ & $[-0.19, 0.07]$ & $-0.07$", 2504.02958; H → γγ ≈ 0.6 of the constraint, read from
   Fig. 11, approximate).
4. **Im c_tG** (CP-odd chromo-electric, d̂_t). (c) linear in C(n,r)−C(r,n) of tt̄ ("show
   that C(n, r) − C(r, n) is the most sensitive spin correlation observable to search for a top-quark chromo-electric
   dipole moment", 1508.05271); no CP-even rate interference (tt̄ rate −0.00098 ‰, 1802.07237). Bounds: abs(d̂_t) ≤ 0.17 at
   95% from σ_tt̄ ("Ref. [55] found a similar result: −0.046 ≤ µ̂t ≤ 0.024 and", 1508.05271, Sect. 3.3; d̂_t is a
   chromo-electric coupling in that paper's normalisation, not c_tG^I); neutron EDM, one at a time, [−6.9,
   6.9]·10⁻³ ("& $[-6.9,\,6.9]\cdot 10^{-3}$&($d_n$)", 1802.07237).
5. **Colour-octet four-quark** (c_Qq^(8,1), c_Qq^(8,3), c_tq^8, c_tu^8, c_td^8, c_Qu^8, c_Qd^8). (b) linear: C_ij via VV,
   B_k + B̄_k via AV combinations, the latter absent from σ_tt̄ at linear order; quadratic terms often leading (2210.09330,
   "of spin observables, are almost always important, and often leading with respect to the"). Bounds e.g. c_tq^8 CMS
   spin [−4.2, 3.1], SMEFiT [−0.5, 0.4] ("$\mathcal O_{tq}^{8}$ & $[-4.2,3.1]$ & $[-0.7, 0.5]$ & $[-0.5, 0.4]$",
   2210.09330); CMS combined c_qt^(8) [−0.23, 0.08] ("\ctj{8}$/\Lambda^2$ & $[-0.15, 0.15]$ & $[-0.23, 0.08]$ & $-0.08$",
   2504.02958). Colour singlets: quadratic only at LO (2210.09330).
6. **c_φQ^(3)** (↔ V_L). (a) no angular/SDM effect, normalisation only ("The effect of Qϕq, 33 is to rescale the SM value
   of the tW b vertex", 2210.09330) — not a target for shape observables. Bounds: CMS combined c_HQ^(3) observed [−0.024,
   0.056] ("\chq{3}$/\Lambda^2$ & $[-0.040, 0.040]$ & $[-0.024, 0.056]$ & $+0.016$", 2504.02958); ATLAS C_φQ profiled [−0.19, +1.2] ("& \([+0.17, +0.86]\) & \([-0.19, +1.2]~~\)  & \([-0.45, +0.13]\) &
   \([-0.75, +0.41]\)", 2510.23372).
7. **c_bW, c_φtb** (right-handed b; ↔ g_L, V_R; Re and Im). (a) quadratic only in W helicity/SDM for m_b → 0; linear
   only in joint bW off-diagonals ("no linear sensitivity to VR and depend", 2610.04971) — W-only analysis sees them at
   O(Λ⁻⁴). Bounds: Re c_bW profiled [−1.4, +1.8] ("& \([-1.0, 0.0] \cup [+0.2, +1.4]\) & \([-1.4, +1.8]\) & \([-0.2, +0.4]\)
   & \([-0.5, +0.7]\)", 2510.23372), c_φtb [−5.8, +4.8] (same table); Im c_bW, Im c_φtb from EDM / B → X_sγ at 10⁻⁴–10⁻²
   ("& $[-5.5,\, 5.5]\cdot 10^{-4}$&($d_n$)&\quad $[-4.3,\, 2.3]\cdot 10^{-2}$", 1802.07237).
8. **Semileptonic four-fermion with top** (c_lQ^(3) ≡ c_Ql^3, scalar c_leQt^(1)/c_lebQ, tensor c_leQt^(3)). Leptonic W
   only; mimic helicity-fraction shifts, interference suppressed near m_lν ≈ m_W, quadratic terms compete off-shell
   ("four-fermion contributions at order Λ−4 are comparable with the two-fermion contributions at order Λ−2", 1404.1264).
   Not relevant for the hadronic W. Bounds in the sources: only on the electron-flavour imaginary parts from d_e,
   one at a time, e.g. Im C_lequ^(3)(1133) [−8.0, 8.0]·10⁻¹¹ ("& $[-8.0,\, 8.0]\cdot 10^{-11}$&($d_e$)", 1802.07237
   Table 5); no collider bound given in the sources.
9. **Diboson operators c_W, c_W̃, c_φq^(3)** (not top). Method references only for W SDM entanglement and imaginary
   off-diagonal CP-odd signatures (2307.09675, 2604.21857: "& $[-0.087,\;+0.089]$ & $[-0.270,\;+0.264]$", Asimov
   140 fb⁻¹ WZ).
