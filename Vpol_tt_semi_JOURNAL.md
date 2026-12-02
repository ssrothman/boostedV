# Vpol_tt_semi journal

Newest entries at the end. Earlier history: `Vpol_JOURNAL.md` (Vpol, frozen 2026-12-02).

## Contents
- [2026-12-02 Setup and review round 2](#2026-12-02-setup-and-review-round-2)
- [2026-12-02 WP4 full-sim pilot prepared](#2026-12-02-wp4-full-sim-pilot-prepared)

## 2026-12-02 Setup and review round 2
User review `notes/Vpol_AN/human-review-2.md`: move to a tt̄ ℓ+jets–specific study with a new AN, copied from
Vpol_AN with the other channels dropped; keep the imaginary elements; measure W_had (8), W_lep (8) and joint (80 in total);
full covariances; merged-top regime; several extraction approaches. User answers 2026-12-02:
- EOS: deleted ZX_careful step6 + step6-recover (superseded by step6b), `crab/thresholds_Oct_27_2026`,
  `condor_production/{May_26,Jun_09}_2026` (3.7 TB; May_26 needed per-subdirectory `eos rm -r`, the tree exceeded
  the EOS query limit).
- MC: pilot first, scale out gradually; private gen MC where possible. Lumi: Run 3 including 2025.
- Joint: all 80 parameters ("35" was a typo).
- Plan accepted with changes (try several extraction approaches; experiment generally).

## 2026-12-02 WP4 full-sim pilot prepared
- Config `simulation/configs/Vpol_tt_semi_pilot.yaml`, manifest `simulation/production/samples_Vpol_tt_semi_pilot.yaml`
  (20 RunIII2024Summer24 samples, <= 2% of the files of each). Details, tests and local measurements:
  `simulation/JOURNAL.md` 2026-12-02. Two code changes were needed: the 2024 JEC `JetPhi` input (JetSetup) and the
  `selection.jetSkim` output filter.
- Per written event ~5–7 kB; TTtoLNu2Q writes 10% of its events (Mtt-700to1000 28%). Projections at the full nominal
  TTtoLNu2Q (484M events): ~48M written, ~300 GB; the pilot ~75 GB in all.
- Open: `Vpol_tt_semi_QUESTIONS.md` 2–3 (missing 2024 MET XY and high-pT muon corrections; skim choices).

