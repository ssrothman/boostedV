# Verification report r4: 2608.15357, 2608.15367, 2209.13990, 1912.01725

Verifier: lit-verifier (adversarial). Sources re-opened from the cache:
- 1912.01725: `paper_pdf.txt` (v2 PDF) and `paper.txt` (HTML v2).
- 2209.13990: `pdf/paper.txt` (v4 PDF) and the LaTeX `alttext` of `src/paper.html` (v4).
- 2608.15357: `paper.txt` (HTML v2).
- 2608.15367: `paper.txt` (HTML v2).

Abstract pages were checked for versions and dates. INSPIRE record ids were checked with the public INSPIRE API (`/api/arxiv/<id>`), and all four match.

Independent mathematical check of 2209.13990 (numpy, script `/tmp/verif_r4_scripts/check_wigner.py`):
- Eq. (4.5): Π_{+,n̂} equals U|+⟩⟨+|U† with U = exp(−iS_zφ)exp(−iS_yθ). Max deviation 1e-15.
- Eq. (4.7): the Q symbols equal tr(λ_j Π_{±,n̂}) for the standard Gell-Mann matrices. Max deviation 1e-15.
- Eqs. (4.10)/(4.11): the P symbols of Eq. (4.15) satisfy (3/4π)∫P_i Q_j dΩ = 2δ_ij and ∫P_i dΩ = 0 for both signs. Max deviation 1e-13.
- Eqs. (4.16)/(4.17): a_j = ½∫p P_j dΩ for a random ρ. Max deviation 1e-14.
- Eq. (2.7): the expansion with a_i = ½tr(ρ λ_i⊗I) and c_ij = ¼tr(ρ λ_i⊗λ_j) reconstructs a random 9×9 ρ exactly.
- Eqs. (5.19)/(5.20): c_ij = ¼∫∫p P_i(n̂₁)P_j(n̂₂) for the W+W− (projective) case. Max deviation 3e-15.

## Results table

| claim file | row/claim | verdict | evidence (quote + location) | suggested fix |
|---|---|---|---|---|
| 1912.01725 | header: authors, v2 21 Apr 2020, JHEP 04 (2020) 082, DOI, INSPIRE 1768399, "Available from version 2.7.0" | CONFIRMED | PDF p.1 "arXiv:1912.01725v2 [hep-ph] 21 Apr 2020". Footnote, PDF l.139: "Available from version 2.7.0". abs.html DOI 10.1007/JHEP04(2020)082. INSPIRE API control_number 1768399 | none |
| 1912.01725 | a1 (frame must be stipulated) | CONFIRMED | Sec. 3.1, PDF l.400-402: "Since helicity polarizations are reference frame-dependent, one must stipulate a reference frame when using eq. (3.9) or its variations." | none |
| 1912.01725 | a2, a3 (boost to user frame or default; amplitudes evaluated there) | CONFIRMED | Sec. 3.1, PDF l.406-410: "A point in phase space is first generated ... External momenta are then Lorentz boosted to a definite reference stipulated by the user or to a default option; see appendix (A.3). Helicity amplitudes are then evaluated numerically in this frame." | none |
| 1912.01725 | a4, a5 (me_frame in run_card; displayed only if a massive particle is polarized) | CONFIRMED | App. A.3, PDF l.2988-2991: "For LO processes, this is possible at the event-generation level using the new "matrix element frame" parameter me_frame ... The parameter is displayed by default only if at least one massive particle is polarized but can technically be used for any processes." | Optional: keep the leading "For LO processes," (see Omissions) |
| 1912.01725 | a6 (run_card template showing [1,2]) | CONFIRMED | App. A.3, PDF p.39 l.3009-3013: "# Frame where to evaluate the matrix element (not the cut!) # for particle polarization {X} ... [1,2] = me_frame ! list of particles to sum-up to define the rest frame ! in which to evaluate the matrix element" | none |
| 1912.01725 | a7, a8 ([1,2] = p1+p2 c.m., equivalent to [3,...,N]; [4] = rest frame of particle 4) | CONFIRMED | App. A.3, PDF l.3015-3018: quotes are verbatim | none |
| 1912.01725 | a9, a10 (p-CM and WW-CM syntax and definitions) | CONFIRMED | Sec. 4.1, PDF l.783-797: "[1, 2] = me_frame", "[3, 4, 5, 6] = me_frame", "[5, 6] = me_frame". The (i)/(ii) frame definitions are verbatim | none |
| 1912.01725 | a11 (me_frame = [1,2] for the Sec. 4.2 study) | CONFIRMED | Sec. 4.2, sub-heading "Production and Decay of Polarized W Bosons in mg5amc" (PDF l.1001), l.1027-1029: "We consider the polarizations defined in the p-CM frame, and thus in run_card.dat set me_frame = [1, 2]." | none |
| 1912.01725 | a12-a14 (MadSpin {X}: polarization in the production-level frame; MadSpin uses the event-generation frame and modified BW propagators) | CONFIRMED | App. A.2, PDF l.2925-2927 and l.2974-2978: quotes are verbatim ("defined in the same frame as the original, production-level events"; "automatically sets up the computation in the frame selected for event generation") | none |
| 1912.01725 | a15-a17 (footnote ‡‡: spinmode=none uses the rest frame of the primary decay particle; onshell inconsistent; discouraged) | CONFIRMED | App. A.2, footnote ‡‡, PDF p.38 l.2998-3002: quotes are verbatim | none |
| 1912.01725 | a18 (MG5 decay-chain examples; no frame statement specific to decay chains) | CONFIRMED | App. A.2, PDF l.2860-2861: "generate p p > t t~{L}, t~ > b~ w-" / "generate e+{L} e- > w+{0} w-{T}, w+ > e+ ve, w- > e- ve~". No frame sentence for MG5 decay chains was found | none |
| 1912.01725 | a19, a20 (re-weighting: default is the run_card frame; lambda syntax) | CONFIRMED | App. A.4, PDF l.3052-3053 and l.3089-3091: verbatim | none |
| 1912.01725 | b1, b2, b7, b9, b10 (A.1 syntax; meaning of 0/L/R/T; unpolarized = omitted label; identical particles; multi-particle labels) | CONFIRMED | App. A.1, PDF l.2721-2722, 2760-2763, 2768-2769, 2852-2853: verbatim | none |
| 1912.01725 | b3 (T coherent sum, Sec. 4.1 footnote) | CONFIRMED | Sec. 4.1 footnote, PDF l.772: "We note that the syntax T coherently sums over both LH and RH helicity states" | none |
| 1912.01725 | b4, b5 (Table 5 rows for spin 1 and spin ½) | CONFIRMED | Table 5, PDF p.34: "{0} 0 (Longitudinal; massive only) Yes (massive only)"; "{T} 1 and -1 (Transverse; coherent sum) Yes (massive only)"; "{L} {-} -1 No"; "{R} {+} +1 No"; "{A} Propagators only". Spin ½: "{L} {-} -1 (Left) Yes (massive only)", "{R} {+} +1 (Right) Yes (massive only)" | none |
| 1912.01725 | b6 ({A} callable explicitly) | CONFIRMED | App. A.2, PDF l.2869-2872: verbatim | none |
| 1912.01725 | b8 (sums only over the allowed polarizations) | CONFIRMED | App. A.1 bullet, PDF p.35: verbatim | none |
| 1912.01725 | b11 (ordered and unordered modes) | CONFIRMED | App. A.2, PDF l.2878-2879 and p.37: verbatim | none |
| 1912.01725 | b12 (X is a placeholder) | CONFIRMED | Sec. 4.1, PDF l.769: "Here, one should replace X and Y by all permutations of 0 (longitudinal helicity) and T" | none |
| 1912.01725 | b13 (0–T interference neglected; ±1 interference inside T) | CONFIRMED | Sec. 4.2, PDF l.1317-1320: "the λ = 0 polarization is only sensitive to φ through λ = T interference terms; these are neglected in polarized computations. Consistently, for λ = T, we observe the cos 2φ behavior that originates from the λ = ±1 interference, which is modeled since λ = ±1 modes are summed coherently." | none |
| 1912.01725 | c1 (Eq. 3.34: ε(q,λ) of the propagator momentum, BW denominator) | CONFIRMED | Eq. (3.34), PDF l.652-655: −iε(q,λ)ε*(q,λ)/(q² − M_V² + iM_VΓ_V) | none |
| 1912.01725 | c2, c3, c4 (full propagator from T + longitudinal "at a given virtuality" + auxiliary; Eq. 3.35; HELAS convention; Eq. 3.36) | CONFIRMED | Sec. 3.2, PDF l.660-686: verbatim, including "the longitudinal polarization at a given virtuality". Eq. (3.35) sums over λ∈{0,±1,A}. Eq. (3.36): ε^μ(q,A) = (q^μ/M_V)√((q²−M_V²)/q²) | none |
| 1912.01725 | c5 (fermion analogue) | CONFIRMED | Sec. 3.2, PDF l.637-638: verbatim; Eqs. (3.30)-(3.33) | none |
| 1912.01725 | c6 (abstract) | CONFIRMED | Abstract: "preserving both spin-correlation and off-shell effects" | none |
| 1912.01725 | c7 (Intro: NWA; auxiliary vanishes on shell) | CONFIRMED | Sec. 1, PDF l.121-124: "...into their respective transverse, longitudinal, and auxiliary ("scalar") components; the last of which necessarily vanishes in the on-shell limit." | none |
| 1912.01725 | c8 (MadSpin spin-correlated NWA) | CONFIRMED | Sec. 2, PDF l.161-162: verbatim | none |
| 1912.01725 | c9-c11 ({X} inserts spin-truncated propagators; auxiliary suppressed; Table 7 caption) | CONFIRMED | App. A.2, PDF l.2863-2876; Table 7 caption, PDF p.37: verbatim | none |
| 1912.01725 | c12 (Table 7 values) | CONFIRMED | Table 7, left column: 0.011, 6.4e-4, 0.0025, 0.0075, sum 0.011 (pb) | none |
| 1912.01725 | c13, c14 (OSP description) | CONFIRMED | Sec. 4.2, PDF l.924-933: verbatim | none |
| 1912.01725 | c15 (Table 3 values) | CONFIRMED | Table 3, PDF p.18: 3.818/3.243; T MadSpin 3.043, 79.7%, 2.567, 79.2%; T OSP 3.041, 79.6%, 2.568, 79.2%; 0 MadSpin 0.7824, 20.5%, 0.6527, 20.1%; 0 OSP 0.7797, 20.4%, 0.6514, 20.1%. λ defined in p-CM per the caption | none |
| 1912.01725 | c16 (Table 4 values) | CONFIRMED | Table 4, PDF p.26: 56.61/47.86; 48.01, 84.8%, 40.13, 83.8%; 47.92, 84.6%, 40.01, 83.6%; 8.26, 14.6%, 7.26, 15.2%; 8.28, 14.6%, 7.29, 15.2% | none |
| 1912.01725 | c17-c19 (sub-percent discrepancy with cuts; φ-integrated observables insensitive; largest difference in pT(e−)) | CONFIRMED | Sec. 4.2, PDF l.1541-1545, 1860-1863, 1913-1917: verbatim | none |
| 1912.01725 | c20 (LH–RH interference more important than T–0) | CONFIRMED | Sec. 5 Conclusions (paper.txt l.1586): verbatim | none |
| 1912.01725 | d1-d3 (LHE output; cuts in partonic c.m., rapidity in lab; footnote §) | CONFIRMED | Sec. 3.1, PDF l.410-413 and footnote §: verbatim | none |
| 1912.01725 | d4-d6 (θ definition; Eqs. 4.11, 4.12, 4.14) | CONFIRMED | Sec. 4.2, PDF l.934-994: "the angle between the W− flight direction in the p-CM frame and the e− flight direction in the W− rest frame"; Eqs. (4.11), (4.12), (4.14) match | none |
| 1912.01725 | d7-d9 (validation: sin²θ for λ=0; φ flat vs oscillating; MadSpin vs OSP agree) | CONFIRMED | Sec. 4.2, PDF l.1304-1316: verbatim | none |
| 1912.01725 | d10, d11 (Legendre fits; stat. uncertainty) | CONFIRMED | Eq. (4.22), PDF l.1379: "fL = 0.5264 ± 0.3%, fR = 0.2658 ± 0.6%, f0 = 0.2077 ± 1%." l.1381: "The uncertainty we report is statistical". Eq. (4.25): "fL = 0.5248 ± 0.3%, fR = 0.3307 ± 0.4%, f0 = 0.1445 ± 2%." | none |
| 1912.01725 | d12 (Legendre disagreement at endpoints for λ=0) | CONFIRMED | Sec. 4.2, PDF l.1383-1386: verbatim | none |
| 1912.01725 | d13 (closure) | CONFIRMED | Sec. 4.1, PDF l.847-849: verbatim | none |
| 1912.01725 | d14, d15 (Tables 1, 2 for LL in SM: 5.45 fb, 3% vs 6.93 fb, 4%; "Only a slight difference") | CONFIRMED | Table 1 l.736, Table 2 l.838, Sec. 4.1 l.845-846 | none |
| 1912.01725 | d16-d18 (vanishing-pT HELAS limit; Table 9 "lab frame by default"; MadSpin ignores LHE polarization info) | CONFIRMED | App. A.2, PDF l.2866-2867 and 2931-2934; Table 9 caption l.3075-3076: verbatim | none |
| 1912.01725 | d19 (100k events per simulation) | CONFIRMED | Sec. 4.1 footnote **, PDF l.822: verbatim | none |
| 1912.01725 | Caveats and open issues (default frame inferred from the template; no decay-chain frame sentence; numbering for me_frame; off-shell longitudinal vector only referenced to HELAS; Table 9 ambiguity) | CONFIRMED | Checked by full read of Sec. 3.1, 3.2 and App. A.1-A.4: no explicit "default is" sentence; no decay-chain frame sentence; Eq. (3.36) is the only explicit vector | none |
| 2209.13990 | header: v4 10 Mar 2026; comment on Eqs. 5.21/5.22 corrections; JHEP 05 (2023) 020; INSPIRE 2157995; HTML/PDF numbering map | CONFIRMED | abs.html: "[v4] Tue, 10 Mar 2026"; "Corrections (factor of 2) to equations 5.21 and 5.22, ... Removal of subsection 8.4"; DOI 10.1007/JHEP05(2023)020. INSPIRE API 2157995. HTML ids: S2.E7 = (7), S4.E27/28 = PDF (4.16)/(4.17), S5.E48 = (5.20) | none |
| 2209.13990 | header: decay angles in the parent rest frame; U convention; S_z basis (App. B); MC axes (Sec. 8.1) | CONFIRMED | Eq. (4.4); App. B l.2145: "the states {|+⟩, |0⟩, |−⟩} label the eigenstates of the Sz operator"; Sec. 8.1 l.1422-1435: "{x̂, ŷ, ẑ} ≡ {n̂, r̂, k̂′}", with k̂ the W+ direction in the diboson CM | none |
| 2209.13990 | (a) GGM basis; Eq. 2.3; Eq. 2.4; Eq. 2.6; footnote 5; Eqs. 2.8/2.9 | CONFIRMED | Sec. 2, PDF l.240-341; HTML alttext of (3), (4), (8), (9). Footnote 5: "Σ a_i² ≤ 1/4 for d = 2 ... The conditions for d > 2 are more complicated" | none |
| 2209.13990 | (a) GGM construction (A.3)-(A.6); d=3 matrices (A.9); ρ^(3) (A.10) | CONFIRMED | App. A; the (A.10) matrix was re-derived from the standard λ1-λ8 (e.g. ρ_33 = 1/3 − 2a8/√3, ρ_12 = a1 − i a2) | none |
| 2209.13990 | (a) B.6 expectation values (⟨S_z⟩, ⟨S_{zz}⟩, ⟨S_x⟩, ⟨S_y⟩, ⟨S_{xy}⟩) | CONFIRMED | (B.6), PDF l.2228-2236. Re-derived ⟨S_z⟩ = a3 + √3 a8 and ⟨S_{zz}⟩ = 2a3 − 2a8/√3 + 4/3 | none |
| 2209.13990 | (a) d=2 relation a_i = α_i/2 (footnote 12) | CONFIRMED | Footnote 12, PDF l.1083: verbatim | none |
| 2209.13990 | (b) Eq. 2.7 joint expansion; meaning of a_i, b_j, c_ij; multipartite sentence | CONFIRMED | HTML S2.E7 alttext is identical to the note. PDF Sec. 2 text is verbatim. Numerical reconstruction of a random 9×9 ρ is exact | none |
| 2209.13990 | (b) Fig. 4 caption (row/column display); 80 parameters; purities; identical parents | CONFIRMED | Fig. 4 caption, PDF l.1507-1509; Sec. 7.1 l.1252, 1284; Sec. 5.2: verbatim | none |
| 2209.13990 | (c) Q symbol (3.1), P symbol (3.2), procedure (Sec. 3), abstract | CONFIRMED | HTML S3.E10, S3.E11. PDF l.383-397: "From the Wigner Q symbols the corresponding set of Wigner P symbols are then obtained..." | none |
| 2209.13990 | (c) Eq. 4.1 pdf; chirality assumption; von Neumann statement | CONFIRMED | HTML S4.E12; Sec. 4.1 PDF l.422-447: verbatim | none |
| 2209.13990 | (c) Eqs. 4.10-4.14 (orthogonality; ∫P = 0; P = M⁻¹Q; M "same for the ± cases") | CONFIRMED | PDF l.639-680; HTML S4.E22, S4.E23. Orthogonality verified numerically for the Eq. (4.15) P symbols (|G − 2I| < 2e-13) | none |
| 2209.13990 | (c) Eq. 4.16 and the Eq. 4.17 mean relation â_i = ½⟨Φ^P_i⟩_av | CONFIRMED | HTML S4.E27, S4.E28; PDF l.700-716 "obtained by a simple angular average ... over the ensemble of decays". Verified numerically (1e-14) | none |
| 2209.13990 | (c) Eqs. 5.4, 5.6-5.9 (non-projective F_l; generalised Q) | CONFIRMED | HTML S5.E32, S5.E34; PDF l.728-848: "consistent with more than one spin hypothesis along that direction" | none |
| 2209.13990 | (c) Eqs. 5.10-5.15 (generalised P; "Provided that M is invertible"; â_j = ½⟨Φ̃^P⟩_av) | CONFIRMED | HTML S5.E38-S5.E43; PDF l.877 "Provided that M is invertible the P functions are given by" | none |
| 2209.13990 | (c) invertibility condition (M not guaranteed invertible; spin-independent decays) | CONFIRMED | Sec. 5.1, PDF l.901-908: verbatim | none |
| 2209.13990 | (c) Eqs. 5.16, 5.18, 5.19 and the Eq. 5.20 mean relation ĉ_ij = ¼⟨Φ̃^P_i Φ̃^P_j⟩_av; "respective parents' rest frames"; non-singular condition | CONFIRMED | HTML S5.E44, S5.E46-S5.E48; PDF l.940-975: verbatim. Verified numerically for W+W− (3e-15) | none |
| 2209.13990 | (c) multipartite generalisation; identical parents (5.21), (5.22) v4 | CONFIRMED | HTML S5.E49 (factor 1/4), S5.E50 (factor 1/8); Sec. 5.2 verbatim | none |
| 2209.13990 | (c) spin-½ (6.2), (6.4)-(6.6); P ∝ Q only for d=2; most general diagonal POVM | CONFIRMED | HTML S6.E52; Sec. 6.1 PDF l.1076: verbatim | none |
| 2209.13990 | (c) Z→ℓℓ (6.10)-(6.12), A-matrix prefactor 1/(\|c_R\|²−\|c_L\|²), \|c_L\| ≠ \|c_R\| condition; Z assumptions | CONFIRMED | HTML alttext #554 (A matrix), S6.E58, S6.E61, S6.E62; PDF l.1098-1100: "Neglecting the mass of the charged leptons, higher-order EW effects, and any photon propagator contribution". F_Z re-derived from K_Z (Eq. 6.9) | none |
| 2209.13990 | (c) spin-3/2 App. A.3 | CONFIRMED | PDF: "In d = 4 there are 15 GGM matrices calculable from (A.3)–(A.6)." | none |
| 2209.13990 | (d) Eq. 4.4 rotation; Eq. 4.5 Π_+; Π_− rule | CONFIRMED | HTML S4.E15, S4.E16; PDF l.482, 502. Π_+ verified equal to U\|+⟩⟨+\|U† (1e-15) | none |
| 2209.13990 | (d) Eq. 4.6 (index mismatch as printed) | CONFIRMED | HTML S4.E17: `\sum_{i=1}^{8}\Phi^{Q\pm}_{j}a_{j}` | none |
| 2209.13990 | (d) Eq. 4.7 explicit W± Q symbols (all eight) | CONFIRMED | HTML alttexts #247-262 match term by term. Recomputed tr(λ_j Π_±) matches (1e-15) | none |
| 2209.13990 | (d) Eq. 4.8 Q = tr(λ_j Π_±) | CONFIRMED | PDF l.560 | none |
| 2209.13990 | (d) Eq. 4.15 explicit W± P symbols (all eight); "not generally proportional" | CONFIRMED | HTML alttexts #325-340 match term by term. Duality with (4.7) verified numerically. PDF l.694-695 | none |
| 2209.13990 | (d) sign convention (+ for W+/ℓ+, − for W−/ℓ−) | CONFIRMED | Sec. 4.2 PDF l.591: "(or rather two such sets, one each for W+ and W−)" | none |
| 2209.13990 | (d) massive-lepton App. C: (C.6) F, (C.7) Φ̃^P = A Φ^P, (C.8) A, f_v = 4/(3+v), v→1 limit | CONFIRMED | PDF l.2276-2348; HTML alttexts #1194, #1220, #1222, #1229: verbatim | none |
| 2209.13990 | (d) usage in MC (Sec. 8.1) | CONFIRMED | PDF l.1438-1460: "For the bipartite systems of W+W− bosons the ĉij are found from (5.20), using the projective Wigner P symbols (4.15)." | none |
| 2209.13990 | (e) Eqs. 7.2, 7.4-7.9, 7.11, 7.12 and quotes | CONFIRMED | HTML S7.E64, E66-E71, E73, E74; PDF l.1186-1360: verbatim | none |
| 2209.13990 | Caveats (no selection cuts in Sec. 8.1; M invertibility; Sec. 7.2 "Sx ... Sx" typo; Eq. 7.2 indices) | CONFIRMED | Sec. 8.1 PDF l.1375-1378: "Care was taken not to introduce any selection cuts ... In a real experiment any such biases due to trigger and acceptance effects would have to be calculated and corrected for." Typo at PDF l.1347 | none |
| 2608.15357 | header: authors, v1 15 Aug 2026, v2 29 Sep 2026 "v2: minor updates", INSPIRE 3191624, refs [32], [39], [59] | CONFIRMED | abs.html submission history and comments; INSPIRE API 3191624; paper.txt references (32) 2608.14779, (39) 2608.15367, (59) 2609.13366 | none |
| 2608.15357 | header: luminosity 46 + 15 = 61 pb⁻¹; PYTHIA 8.3 gen-level comparison | CONFIRMED | Sec. 3: verbatim | none |
| 2608.15357 | header: topology, no jets, no hemispheres; τ control region | CONFIRMED | Abstract: "without reference to jets or a reconstructed quark direction"; Sec. 9: "it involves no jets, no thrust hemispheres" | none |
| 2608.15357 | header: track and event selection (Table 1); ~1.5 million events; τ selection (Table 2); TNP 40°–140° | CONFIRMED | Table 1, Sec. 3: "Approximately 1.5 million hadronic events are selected across both years." Table 2; Sec. 6.2 | none |
| 2608.15357 | header: observable (Eqs. 3-9); θ w.r.t. the e− beam; charge weight only (no energy or momentum weight, no κ); same gen-level selections | CONFIRMED | Eq. (4): Σ q_i δ(Ω−Ω_i). Eq. (6): (1/N_evt)ΣΣ q_i δ(θ−θ_i). Eqs. (7)-(9). Sec. 2: "θ is the polar angle of the outgoing quark with respect to the e− beam direction". Sec. 8: "evaluated with the same track momentum and polar-angle selections". No weight other than q_i appears anywhere | none |
| 2608.15357 | header: CP oddness; folding Eq. 11; jet-charge quotes (Sec. 1); N_θ = 14 | CONFIRMED | Sec. 2, Sec. 5 Eq. (11), Sec. 1, Sec. 7.3: verbatim | none |
| 2608.15357 | rows 1-6 (Figs. 1, 2, 6, 7 figure-only; agreement statement; sign; 1994/1995 consistency; folded is a cross-check) | CONFIRMED | Sec. 4 (Fig. 1), Sec. 5 (Fig. 2 caption, "Error bars are statistical"), Sec. 8: verbatim | none |
| 2608.15357 | rows 7-13 (Table 3: 10.34/12.99; 25.94/35.24; 5.67/6.58; 4.55/4.24; 0.69/1.62; total 27.61/35.58; stat 13.85/18.15) | CONFIRMED | Table 3 (combined 1994+1995, θ = 55°/125°): values identical. Sec. 7.3 text gives the rounded values | none |
| 2608.15357 | rows 14-16 (others <1%; ~67%; 10% residual) | CONFIRMED | Sec. 7.3 and Sec. 7.2: verbatim | none |
| 2608.15357 | rows 17-23 (high-pT removal <1%; δ_asym <2% and slopes; 1+3 leakage 1.7%, ~1%, ~5%; 23 thousand pairs, purity >98%; tag <0.08%, probe ~0.2%; τ purity >96%, >99%) | CONFIRMED | Secs. 7.2, 6.2, 6.1: verbatim | none |
| 2608.15357 | rows 24-29 (efficiency ~85%; misID+fake <1% to ~5%; Q_net by flavour O(10⁻³–10⁻²); species gen→reco values; material, scale and resolution checks) | CONFIRMED | Sec. 4 and Sec. 5: "(0.47±2.23)×10^-3 to (7.53±1.87)×10^-3", "(−0.28±0.91)×10^-3 to (14.78±0.79)×10^-3", "(0.87±0.62)×10^-3 to (31.13±0.48)×10^-3" | none |
| 2608.15357 | dominant systematics bullets (overall statement; 1st, 2nd, 3rd sources; contamination; generator; correction method; statistical method) | CONFIRMED | Sec. 7 opening; Sec. 7.2 "This is the dominant systematic source." / "second largest" / "third-largest"; Table 3 caption "16 uncorrelated components, eight per data-taking year"; Sec. 4 Hungarian matching 0.05 rad; Eqs. (16)-(18); Sec. 7.1 | none |
| 2608.15357 | caveats and open issues (no κ; A_FB proportionality; hadronisation sentence; 10 M gen-level events; pT-cut rationale; only PYTHIA 8.3; ISR and γ/Z; non-additive table; pT axis not stated; gen-level particle definition not stated) | CONFIRMED | Sec. 2, 3, 8, 7.3: verbatim. Absence of the pT axis and of the gen-level particle definition was confirmed by a full read | none |
| 2608.15367 | header: v1 15 Aug 2026, v2 28 Sep 2026; INSPIRE 3191661; companions [1], [2] named in the abstract | CONFIRMED | abs.html "[v2] Mon, 28 Sep 2026"; INSPIRE API 3191661; Abstract: "the companion experimental paper [1] and the joint theory–experiment Letter [2]"; refs (1) 2608.15357, (2) 2608.14779 | none |
| 2608.15367 | header: 61 pb⁻¹; selections (Table 1, "greater than 30 cm" vs "≥ 30 cm"); ~1.6 million events; edge suppression; τ CR (1+1, any e/μ veto); App. E cross-check selections | CONFIRMED | Sec. 3, Table 1 (caption: "The acceptance and transverse momentum cuts define the fiducial phase space"), Sec. 5.1, Table 2, App. E: verbatim | none |
| 2608.15367 | header: observable Eqs. 6-9 (N_a^± = Y_a^±/(N_evt Δθ_a)); charge-only weight; Feynman–Field Q_κ (Eq. 2); refs [37, 38], [39]; N_θ = 14 | CONFIRMED | Sec. 1 Eq. (2) and text "charge correlators with an energy weight were introduced in [37, 38], and measured in [39]"; Sec. 2 Eqs. (6)-(9); Sec. 6.3 | none |
| 2608.15367 | header: physics content; sign; "Precision extraction of A_FB is not yet possible" | CONFIRMED | Sec. 2, Sec. 7: verbatim | none |
| 2608.15367 | rows 1-6 (Figs. 27, 28 figure-only; agreement quote; luminosity; 1.6 M; N_θ = 14; ~1% of N_tot) | CONFIRMED | Sec. 7, Sec. 3, Sec. 6.3: verbatim | none |
| 2608.15367 | rows 7-15 (Table 4, 1994: 12.20/18.24; 30.15/48.52; 0.18/0.27; 7.01/9.68; 0.24/0.22; 0.57/0.38; 4.01/4.57; 31.85/49.08; stat 14.98/23.53) | CONFIRMED | Table 4: identical | none |
| 2608.15367 | rows 16-24 (Table 8, 1995: 16.74/13.13; 47.12/40.75; 0.23/0.16; 3.34/3.08; 1.39/1.17; 1.17/4.17; 6.79/3.55; 50.27/39.50; 34.87/27.18) | CONFIRMED | Table 8 (App. D): identical | none |
| 2608.15367 | rows 25-31 (Table 5, combined: same values as 2608.15357 Table 3) | CONFIRMED | Table 5: identical | none |
| 2608.15367 | rows 32-40 (factor of two; 67%; 10% residual; <1% high-pT; momentum scale 0.1%–2.5% <1%; 2% drop; 0.1% and 7.0%/9.7%; 1.7% and 10%; ~5%) | CONFIRMED | Sec. 6.3 Summary; Sec. 6.3 l.691; Sec. 6.2; Sec. 5.4: verbatim | none |
| 2608.15367 | rows 41-42 (Table 7: 96.87%/3.01%; 98.24%/1.73%) | CONFIRMED | Table 7: identical | none |
| 2608.15367 | rows 43-45 (purities; prong purity >98%; tag <0.08%, probe ~0.2%) | CONFIRMED | Secs. 5.1, 5.2: verbatim | none |
| 2608.15367 | rows 46-50 (Table 3: N_tag 1607/1497/1320/4371; b −1.50±1.20, +1.56±0.96, +0.92±0.96, +0.17±1.14; χ² 0.7/4, 4.7/4, 4.9/4, 2.1/4; c +1.35±4.67, −2.47±3.68, +0.97±1.79, −3.39±3.43; 2.3/5, 7.4/5, 5.8/5, 2.1/5; ≤1.7σ caption) | CONFIRMED | Table 3 and its caption: identical | none |
| 2608.15367 | rows 51-53 (residual <2%; ~85% and 1–5%; Q_net by flavour +3.2e-3 cc̄, +4.9e-3 bb̄, +1.3e-2 light) | CONFIRMED | Sec. 6.3 Summary; Sec. 4: verbatim | none |
| 2608.15367 | rows 54-55 (gen \|Q_net\| ≲ 9e-4; reco +7.5e-3, +1.5e-2, +3.1e-2) | CONFIRMED | Sec. 4: verbatim | none |
| 2608.15367 | rows 56-61 (conversions 5%/8%/1%; K0S 0.5 MeV, 4%, 2%; ISR 91.04 vs 91.25; d0 78/64/76 μm; 1426/1409 μm; MC sample sizes) | CONFIRMED | Sec. 3; App. B (Fig. 33 caption; d0 and z_PV text); Sec. 3: verbatim | none |
| 2608.15367 | row 62 (Table 6 final row 16,339; 256,151; 19,753; 2,855; 370) | CONFIRMED | Table 6 row 9 "Exact 1p+1p": identical | none |
| 2608.15367 | dominant-systematics bullets (δ_asym ×N_tot, Eq. 12; 8 eigenmodes per year; ~30%/49%; statistics-limited; ~12%/18%; 7–10%; 4–5%; sub-percent list; cubic, Eq. 19, Eqs. 20–24, central value not applied; between-year correlations) | CONFIRMED | Sec. 5.3 Eq. (12); Sec. 6.2; Sec. 6.3 Summary; Sec. 6.3 Eqs. (19)-(24) and "not applied, and only the covariance update of Equation 24 is retained"; "Combination": "PYTHIA-vs-KK2f generator-model difference and the non-closure of the bias-injection test, are propagated as fully correlated across years" | none |
| 2608.15367 | caveats and open issues (no κ; App. A.2 momentum-weighted Q_F, Q_B; Sec. 1 conserved-charge statement; threshold study, Fig. 1; hadronisation; not a matrix unfolding; generators; level; self-correction cross-checks; feasibility statement; underflow bin not tabulated; 10% vs 12/18% not reconciled) | CONFIRMED | Sec. 1, 3, 4, 5.2 ("1.0<pT<2.0 GeV bin is included as an underflow bin"), 6.2, 6.3, 7, App. A.2 l.1347, l.1367: verbatim | none |

## Counts per verdict

Granularity: one count per table row of the four claim files, plus each "Dominant systematics" bullet, plus one header block and one caveats/open-issues block per file.
- 1912.01725: 72 rows + 2 blocks = 74.
- 2209.13990: 65 rows + 2 blocks = 67.
- 2608.15357: 29 rows + 8 bullets + 2 blocks = 39.
- 2608.15367: 63 rows + 6 bullets + 2 blocks = 71.

Every row was checked (100%), including all rows in the priority areas (a), (b) and (c).

| verdict | count |
|---|---|
| CONFIRMED | 251 |
| MISMATCH | 0 |
| WRONG_LOCATION | 0 |
| MISLABELED | 0 |
| UNSUPPORTED | 0 |
| UNVERIFIABLE | 0 |

## Omissions (content in the sources that is more relevant to the scopes than what was extracted)

1. **1912.01725, the frame option is LO only.** App. A.3 (PDF p.38) says "As stressed throughout this text, scattering particles with fixed helicity polarizations requires one to fix a reference frame ... For LO processes, this is possible at the event-generation level using the new "matrix element frame" parameter me_frame". App. A.1 says "At LO, the bracket polarization syntax can be used for any initial-state (IS) or final-state (FS) particle in any scattering process." Row a4 drops "For LO processes,". The restriction of me_frame and {X} to LO is relevant to scope (a).
2. **1912.01725, the default MG5 decay-chain treatment (not MadSpin).** Sec. 3.2, PDF p.11-12, says "In the default usage of mg5amc, the production and decay syntax trigger the so-called spin-correlated NWA [102]." It continues: mg5amc "replaces the outgoing polarization vectors ε*_μ(p_W+, λ_W+) and ε*_ν(p_W−, λ_W−) ... each replaced by a bosonic BW propagator and a contracted 1 → 2 decay current." This is the only description of how MG5 (not MadSpin) decay chains are built. It bears on Open issue 2 (decay chain `t > w+{0} b`) and on scope (c), together with c9.
3. **2209.13990, Sec. 8.1, PDF p.~20 (l.1462-1471).** The paper says "For these initial studies we do not apply experimental selections and we assume that the parent rest frames can be reconstructed with sufficient precision to calculate the generalised Wigner P symbols." It also says "After applying trigger and experimental selection requirement the experimentalist may wish to obtain GGM parameters from fits to data, rather than from simple averages, in order to reduce bias caused by the selection requirements". This is the paper's own statement of the limits of the mean-of-P-symbol extraction under cuts, which bears directly on the "conditions" scope. A related Sec. 8 statement (PDF l.1712-1713): "When selection cuts are applied to the diboson processes the contributions of different Feynman diagrams with different spin structures differ, and so the density matrix varies." Production-level cuts change ρ itself, which is separate from the decay-acceptance bias.
4. **2608.15357, Sec. 5: how hemisphere charges were used at LEP and SLC (scope: "what is measured with the charge of ... hemispheres ... and how").** The paper says "The LEP and SLC measurements of the inclusive hadronic charge asymmetry ... are based on the difference of the forward and backward hemisphere charges, ⟨Q_F − Q_B⟩. The forward–backward-symmetric part of the detector response cancels in the difference, while the sum ⟨Q_F + Q_B⟩ monitors its size." It continues: "The charge separation between the quark and antiquark hemispheres, which converts the measured charge flow into the quark-level asymmetry, was extracted from the data through the correlation of the two hemisphere charges, ⟨Q_F Q_B⟩, with the hemisphere correlation taken from simulation [10, 19]." The note says jet charge appears only in Sec. 1.
5. **2608.15367, Sec. 3: the statistical argument for the threshold (scope: thresholds).** The note says "σ_stat(Q) ∼ √(2N), so the achievable per-bin significance scales as εN/√(2N) = ε√(N/2) and is set by the degree of input track sample self-cancelling". It adds: "Each g → qq̄ or q → qg → qq′q̄′ branching produces a charged pair of equal and opposite charge, so by construction these contributions cancel exactly in Q(θ) on average and contribute only through Poisson fluctuations." The caveat on the threshold paraphrases Fig. 1 but not this scaling argument.
6. **Disagreements between the two DELPHI sources (each row is extracted correctly from its own source).** These should be recorded so the notes are not cited interchangeably:
   - Selected events: 2608.15357 Sec. 3 has "Approximately 1.5 million", while 2608.15367 Sec. 3 has "Approximately 1.6 million".
   - Flavour dependence of the simulated imbalance: 2608.15357 Sec. 4 says "showing no dependence on the primary flavor". 2608.15367 Sec. 4 gives +3.2e-3 / +4.9e-3 / +1.3e-2 and says "The imbalance is therefore not strictly flavor-universal: it spans a factor of about four across the three classes".
   - Sources correlated between years: 2608.15357 Sec. 7.3 has "the generator-model difference and the TNP sample-contamination modeling", while 2608.15367 Sec. 6.3 has "the PYTHIA-vs-KK2f generator-model difference and the non-closure of the bias-injection test".
