# Archive

Configurations whose productions or input tables no longer exist (on EOS or locally), kept for provenance; paths
mirror their original locations. The sensitivity-study scripts (`analysis/studies/sensitivityScan.py`, `condor.py scan`, ...)
still read them; rerunning needs the productions or tables regenerated first (`analysis/SENSITIVITY_JOURNAL.md`).

- `analysis/configs/`: the sensitivity tables (`sensitivity.yaml`, `jetfree_*.yaml` from `make_jetfree_tables.py`,
  `jetfree_ptdR_plots.yaml`), their scans (`scans_*.yaml`) and the ZX_test boosted / scaled-E2C configs.
- `simulation/production/`: manifests of `20261113_zxtest`, `20261115/16_zxb2b`, `20261117_zh`, `20261119_jetfree`
  and `20261119_jetfreefull`.
