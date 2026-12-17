# Scope: literature survey for Vpol_tt_semi iteration five

Survey slug `vpol-iteration5`. Steps 1–3 of the research skill's survey procedure (scope, metadata-only discovery,
selection proposal); no full text has been read. Date of the harvest: 2026-12-09.

## Questions the survey must answer
The iteration-five objectives (`Vpol_tt_semi_step_5.md`) ask for the SM spin density matrices of the hadronic and
leptonic W in semileptonic ttbar, their correlation and entanglement and other quantum-information (QI) quantities,
frame-independent statements, EEC-based hadronic polarimetry benchmarked against leptons and against the parent tops,
and BSM/SMEFT sensitivity including CP-odd pieces. For each, the survey should say what is established, what has been
done in the closest systems, and what is open:

1. **A. Spin density matrix and QI in top and W systems.** The single-W density matrix from top decay (beyond helicity
   fractions: transverse and normal polarisation, phases); the joint W+W- matrix (qutrit pairs) and its QI
   quantities; ttbar entanglement and the full ttbar state as measured by ATLAS and CMS; the decay chain t→Wb as
   a carrier of entanglement; frames and bases (helicity, beam, optimised, "fictitious states"); critiques
   (locality, the meaning of entanglement claims at colliders); higher-order corrections to QI observables; LEP
   measurements of W-pair spin correlations.
2. **B. Hadronic polarimetry of W, Z and top.** The analysing power of hadronic decays (the up/down-type ambiguity,
   soft-quark and optimal-direction polarimeters, jet charge, ML taggers), boosted hadronic W polarisation, the limits
   set by jet containment, NLO and quark-mass corrections to hadronic analysing powers.
3. **C. Energy flow and energy correlators.** One-point energy and charge flow (LEP jet charge, conserved-charge
   correlators), EECs on boosted top and W jets, powers n ≠ 1, track-based correlators, spinning EECs (spin
   information in the correlator's angular dependence), parton-shower spin correlations, and the CMS, ATLAS and
   ALICE EEC measurements as method references.
4. **D. BSM and SMEFT in top decay and ttbar.** Anomalous Wtb couplings and their SMEFT map (O_tW, O_phiq3,
   O_phitb, O_bW), four-fermion and O_tG effects on production, CP-odd operators and CP-odd observables, SMEFT
   effects on the ttbar and diboson spin matrices and entanglement, current experimental constraints and global fits.
5. **E. Tools.** Generators that produce polarised or spin-density-aware output (MadGraph polarised legs, MadSpin and
   MadSpin2, MG5 spin-density output, Sherpa polarised, POWHEG polarised VV), SMEFT UFOs and reweighting, and Nick
   Smith's vibegraph (README only).

Out of scope: tau, B-meson, hyperon, photon or nucleon spin systems; heavy-ion and EIC energy correlators; top mass
measurements except where they use the W inside the top jet; FCNC, multi-top, ttV, ttH and dedicated BSM-model
searches; lepton- or photon-collider studies, unless they carry a method we can reuse.

## Reused material (not redone)
- `literature/corpus.md` (423 lines, from the dijet-resonance and polarisation survey): its rows are marked `corpus`
  in `candidates.md`. Several theory papers relevant here were marked "drop" there because that survey's scope was
  different; they are triaged afresh.
- Reading notes in `literature/notes/` (70 notes). Those relevant here (marked `note` in `candidates.md`): 2207.03511,
  2209.13990, 2409.16731, 2603.26463, 2610.38688, 2605.28934, 2608.15357, 2608.15367, 2005.03799, 2209.14903,
  1410.1154, 1202.5272, 1912.01725, 2203.11601, hep-ex/0301027, hep-ex/0305025, hep-ex/0312047, hep-ph/9406381,
  ins335604, 1104.3829, 1203.2165, 1902.05759, 2110.11231, 2211.09435, 2402.16365, 2310.04350, 2607.12879,
  2607.20246, 1504.03512, 1606.00689, 2604.25678, 2509.13759 and `CS_to_helicity_mapping.md`. These are listed, not
  read again.
- Syntheses `literature/spin_density_matrix.md`, `literature/polarization_fL.md`, `literature/limits.md`.
- AN bibliography (`notes/Vpol_tt_semi_AN/bib/references.bib`): eprints marked `AN` in `candidates.md`.
- Claims index (`~/nobackup/simon-claims-index/`): only `drell-yan-angular.md` exists; nothing on these topics.

## Seeds
Most-cited or anchor papers per subtopic, used for reference and citation routes: 2402.07972 (QI review), 2003.02280,
2311.07288, 2406.03976, 2409.11067, 2209.13990, 2302.00683, 1005.5382 (A); 1401.3021, 2305.07075, 2008.04318 (B);
2506.09119 (EEC review), 2004.11381, 2201.08393, 2308.00746, 2207.03511, 2610.38688 (C); 1802.07237, 0811.3842,
2203.05619, 2210.09330 (D); 1212.3460, 1912.01725, 2012.11343 (E).

## Method of discovery
INSPIRE API through the hep-sources `inspire.py` helpers, metadata only (titles, abstracts, citation counts,
collaborations), 0.5 s between requests. Seven rounds of routes:
1. title searches per subtopic (few hits; superseded by round 2);
2. free-text searches restricted to hep-ph/hep-ex, sorted by citations and by date;
3. reviews (`tc r`) and each experiment's own results (`cn CMS`, `cn ATLAS`, LEP collaborations);
4. references and citations of the seeds;
5. completeness pass: papers since 2024/2025 citing the most-cited papers;
6. targeted searches for gaps (authors, abstract phrases, hadronic W, Wtb ≥ 2018), which returned almost nothing new
   (saturation);
7. one missing seed (1802.07237).

Harvested records were classified by a script (topic-word combinations in title and abstract, then rule-based
exclusions, then 429 hand decisions by id, kept in the scratch file `overrides.tsv` of the harvest scripts). Every route, its hit count and its yield are tabulated at the end of
`candidates.md`. vibegraph is a code repository, not a paper: its README was read with `gh` and it is listed under E.
