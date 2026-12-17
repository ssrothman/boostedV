# Columnar analysis of the boostedV NANO (`bvana`)

coffea histograms and per-jet tables with regions, cuts and binnings declared in YAML. NANO contents:
`../simulation/NANO.md`. The module docstrings are the reference; this file lists the entry points.

## Environment and procedure
Setup (conda env, editable install, pybind build), permissions, the run → condor → collect → record procedure,
normalisation rules, condor caveats and test strategy: `.claude/skills/bvana-analysis/SKILL.md`.

## Run, normalise, plot
```
python3 run.py CONFIG --tag TAG [TAG ...] [--samples NAME ...] [--lumi PB] -o out.coffea [--export out.root]
python3 run.py CONFIG --files [NAME=]nano.root ... -o out.coffea
python3 rescale.py out.coffea --tag TAG --lumi PB -o out_lumi.coffea      # normalise an output made without --lumi
python3 plot.py out.coffea --hist NAME --region REGION [--samples ...] [--split AXIS] [--project AXIS ...] [--norm area] \
                [--stack] [--ratio LEGEND | --no-ratio] [--group NAME=PREFIX,... | --grouping NAME] [--logx] [--logy] -o plot.pdf
```
- `--tag` reads the merged samples (`simulation/production/merge.py` → `work/<tag>/<sample>/merged/sample.json`).
  `--lumi` (pb⁻¹) weights MC by xsec × lumi / genEventSumw (`xsec.yaml`); without it the weight is genWeight alone.
- Output: `hists[hist][region][sample]`, `cutflow[region][sample][cut]` (`n`, `sumw`, `jets`), `sumw[sample]`,
  `tables[table][region][sample][column]`, `lumi` (or None). `rescale.py` scales hists, cutflow, sumw and table weights.
- `plot.py --help` lists every option (overlays of samples, regions or axis bins, slices, ratios, maps). Plot rules,
  the `cmsplot` helpers (submodule `simon-cmsplot`) and the process registry `bvana/processes.yaml` (`--grouping`): the
  `cms-kit:cms-plotting` skill.

## Configuration
Top-level keys (`bvana/config.py`): `variables`, `binning`, `regions`, `histograms`, `tables`, `ceec`, `jetTables`.
Examples: `configs/zxtest.yaml` (kinematics and unbinned EECs), `configs/ZX_careful_step7.yaml` (settled selection, E2C).
- **Expressions** (`bvana/expr.py`): a restricted Python subset on the objects `boson`, `leptons`, `jets`, `met`, `event`,
  `eec`. The level of an expression decides what a region cut does:

  | Level | Example | As a region cut |
  |---|---|---|
  | event | `boson.pt > 200`, `num(jets) >= 1` | drops events |
  | jet | `jets.pt > 300`, `deltaR(jets, boson) > 2` | drops jets, with their EEC entries |
  | lepton | `leptons.mediumId` | drops events in which any selected lepton fails |
  | eec | `eec.dR > 0` | histogram cuts only |
- **Regions** (`bvana/region.py`): level, channel, cuts, weights; `jetChoice` (a `bvana/jetstudy.py` variant; `cf4_clean`
  is the settled ZX_careful jet) and `extraLeptonVeto`.
- **Histograms** (`bvana/histograms.py`): granularity event, jet, lepton, `eec:<observable>` (stored EEC entries; options
  `renormalise`, `restFrame` with `bvana/frames.py`) or `ceec:<name>` (correlators computed from stored constituents).
- **Per-jet tables** (`bvana/tables.py`): expression columns, EEC rows, AK4 summaries, truth match (`bvana/truth.py`),
  correlator rows. Correlator specs, particle filters and particle classes: `bvana/ceec.py`.

## LPC HTCondor (`condor.py`)
```
python3 run.py CONFIG --tag TAG --lumi PB -o out.coffea --backend condor [--files-per-job 20] [--memory 2500] [--dryrun]
python3 condor.py study -n NAME --tag TAG [--study jet|bkg]     # studies/jetSelectionStudy.py or bkgRejectionStudy.py
python3 condor.py scan SCANS.yaml -n NAME                       # studies/sensitivityScan.py
python3 condor.py status|resubmit|collect work/NAME [--allow-missing]
```
One work directory per submission; jobs run in the cvmfs coffea container on a snapshot of the code taken at submission
and need a grid proxy. Collect writes the run's `-o` path, `work/step3_results` / `step4_results` (studies) or the scan
file's `outBase`.

## Studies and plots
Every script documents its inputs and outputs in its docstring (`--help`).
| Script | Purpose |
|---|---|
| `studies/jetSelectionStudy.py`, `leadingJetDiag.py` | ZX_careful step 3: boson-jet selection variants (`bvana/jetstudy.py`) |
| `studies/bkgRejectionStudy.py`, `bkgScan.py` | step 4: background-rejection columns and requirement scans (`bvana/bkgstudy.py`) |
| `studies/leptonStudy.py` | step 2: lepton-selection variants |
| `studies/sensitivityScan.py` (library `bvana/scan.py`), `ptResolution.py`, `vvTruthSplit.py`, `vvBosonLocation.py`, `jetfreeGenReco.py` | E2C sensitivity scans of the ZX_test era (`SENSITIVITY_JOURNAL.md`) |
| `studies/truthRho.py` | truth spin-density matrix from LHE NANO (`../simulation/configs/lheNano_cfg.py`; `bvana/spin.py`) |
| `studies/axisStudy.py`, `axisDeltaR.py` | jet-axis comparison (rest-frame E1C, ΔR to the truth) |
| `studies/jetVetoMapOccupancy.py`, `validateB2B.py` | jet veto map occupancy; offline vs in-job back-to-back selection |
| `plotting/e2cPlots.py`, `humpPlots.py`, `ptdRPlots.py` | plots of step-7 and jet-free E2C outputs |
| `studies/vpol/` | W polarization in tt̄: LHE and shower production (`gen/`: `make_lhe.py`, `submit_lhe.py`, `submit_templates.py`, the C++ `vpolgen`/`vpolhepmc`; the SMEFT sample of vibegraph: `vg_cards.py`, `submit_vg.py`; its coefficient-dependent W states: `smeftState.py`, `smeftKnown.py`; the CP-odd linear null test of its weights and the production's stopping rule: `cpoddNull.py`; the production LHE pass, with the W filter, event ids and copy groups: `lheChain.py`; its weight checks against LHAPDF, MadGraph's systematics module and the MadGraph standalone: `lheWeights.py`, `smeftStandalone.py`, `checkLheWeights.py`; the hard-process pilot checks: `lhePilot.py`, `lhePilotReport.py`; the colour flow of qq̄ events (the colour-singlet O/S pair, the flow-correction weight, its side record, reader and N_eff/N table): `colourFlow.py`, its MadGraph standalones `flow_standalones.sh` with `patch_projection.py`, the weight's reliability criterion and the chain's other validations `colourFlowCheck.py`, and the recipes of the chain `flow_validation.sh`; the recipes of the LHE chain's checks `lhe_validation.sh`, its per-chunk weight checks on condor `submit_weights.py`; the read of a production sample on condor (pilot checks, stopping rule, read-back, the flow weight's criterion) `submit_read.py`; the flow-correction weight's production steps on condor `submit_flow.py`; the shower production: `submit_shower.py`
(writers `vpolgen`, `vpolhepmc` through `vpolshower.h`, record chain from the particle files `vpolrecluster`), its
particle-file reader `showerio.py`, its validations `showerval.py` with `validate_shower.py` and the system-label check `labelCheck.py`, the independent HepMC
truth reader `hepmcTruth.py`, the reseed null test by LHE chunk `nullByChunk.py`, the shower-weight pilot
`showerWeightsPilot.py`), the benchmark of the pair correlators and declustering estimators (`pairBenchmark.py`), its condor submitters (`submit_vpolgen.py`, `submit_herwig.py`) and matrix-element tools (`me_weights.py`, `me_purity.py`); generator records (`vpolio.py`, `make_records.py`, `make_variants.py`, `make_merged.py`, `slim_records.py`, `eventRecords.py`, `lheTruth.py`, with `submit_records.py`, `submit_lheTruth.py`; `records.py`: loading, joining, pooling and the shared constants of the records for the AN scripts, `VPOL_QUICK` subsampling; `vpolconst.py`: those constants and the record locations without imports, for report steps and submitters), detector-level records (`ttRecoRecords.py`, `submit_ttreco.py`; ZX_careful-era `recoRecords.py`, `recoTruth.py`); the W pair spin state at the hard-process level against the LO prediction (`wwState.py` with `submit_wwState.py`, library `bvana/ttspin.py`) and the single-W decay angles against LO with the b mass, per sample (`singleW.py`), the electroweak tt̄ part of make_top's laboratory offset to first order in its share (`ewOffset.py`), the Legendre moments l = 3..8 of the W decay angles, a null for any sample (`legendreCheck.py`), and the helicity fractions of the leptonic W before and after the parton shower, paired by event (`showerHelicity.py`), the step-1 read of the shower production (`showerRead.py`: nch, soft sides,
all-event truth after the shower), the recoil maps of the showers on a decayed resonance (library `recoilMaps.py`, per-event read `recoilRead.py`, result file of the Herwig dipole study `herwigDipoleSummary.py`, its tests of the decay azimuth `azimuthTests.py`), the WP4 LHE pass over the pilot's MiniAOD files (efficiency denominators, `wp4Lhe.py`) and the WP4 per-event records of the pilot NANO (`wp4Records.py`, run by `submit_ttreco.py --script`), their inputs joined with the hard-process truth and weighted (`wp4Data.py`), the truth cache of the LHE pass (`wp4Truth.py`) and the results of the WP4 cards (`wp4Results.py`); library `analysis/bvana/ttreco.py`: containment, selection shift of the moments, the product-filter test, the χ² top reconstruction, migration matrices and the card-A categories, the WP3 studies: the resolved category (candidates and estimators `resolved.py`, read `resolvedRead.py`, merge of its runs `resolvedSummary.py`), the binning study (summary `binningSummary.py`, its known answer `binningCheck.py`), the information against the Cramér–Rao bound of the response family (`information.py`, `informationRead.py`) the calibration with the leptonic W (`calibration.py`, `calibrationRead.py`) and the charge flow (odd parameters; `chargeFlow.py`, `chargeRead.py`), the wider-cone W candidates (selections, estimator sets and the decision rules `widecone.py`; their information, shower shifts and report `wideConeRead.py`), and a condor submitter for any of these study scripts (`submit_study.py`);
statistics in `bvana/polar.py`, `bvana/spin.py`, `bvana/intervals.py` |
| `../notes/<AN>/scripts/make_*.py` | AN figures, tables and numbers (current AN: CLAUDE.md, *Project roles*) |

## Tests
```
python3 -m unittest discover -s tests     # ANALYSIS_TEST_NANO, ANALYSIS_TEST_EECNANO, ANALYSIS_TEST_STEP6NANO add real-file checks
```
