# Columnar analysis of the boostedV NANO (`bvana`)

coffea-based kinematic and EEC histograms with regions, cuts and binnings declared in YAML. Design and decisions:
this file. NANO contents: `../simulation/NANO.md`.

## Environment
```
source /uscms/home/srothman/nobackup/mambaforge/bin/activate dev     # coffea 2026.11, awkward 2.14, hist, mplhep
cd analysis
```

## Run and plot
```
python3 run.py configs/zxtest.yaml --tag 20261113_zxtest [TAG ...] [--samples NAME ...] [--lumi PB] -o out.coffea [--export out.root]
python3 run.py configs/zxtest.yaml --files DY=nano_dy.root TT=nano_tt.root -o out.coffea
python3 plot.py out.coffea --hist bosonPt --region ZmumuReco --norm area --logy -o zpt.pdf
python3 plot.py out.coffea --hist E2Cn1 --region ZmumuReco --samples DY --split jetpt --project dR \
                --norm area --width log --logx -o e2c.pdf
python3 plot.py out.coffea --hist E1CHelicity --region ZmumuReco --samples TT -o e1c.pdf
```
- `--tag` reads the merged samples (`simulation/production/merge.py` → `merged/sample.json`). `--lumi` normalises MC to
  xsec × lumi / genEventSumw and needs every cross section in `xsec.yaml`; none is filled yet.
- `run.py` output: `hists[hist][region][sample]` (`hist.Hist`), `cutflow[region][sample][cut]` (`n`, `sumw`, `jets`),
  `sumw[sample]`.
- `plot.py`: overlay samples (default), regions (`--regions`), or the bins of an axis (`--split`); `--slice AXIS=LO:HI`
  (bin edges), `--project`, `--norm area`, `--width linear|log`, `--stack`, `--ratio LEGEND`, `--ratio-sum PREFIX` (pad: (D + X)/D per other sample and for their sum, D = samples starting with PREFIX), `--group NAME=PREFIX[,PREFIX...]` (sum the samples starting with any PREFIX into one curve; empty PREFIX = all), log axes. Ratio panels take their y range from the points with uncertainty < 0.2 (`RATIO_MAXERR`); more than six curves use the Petroff 10-colour cycle. Two remaining
  axes give a map. Label: "CMS Simulation Work in progress".

## LPC HTCondor (`condor.py`)
```
python3 run.py CONFIG --tag TAG --lumi PB -o out.coffea --backend condor [--files-per-job 20] [--cpus 1] [--memory 2500] [--condor-name NAME] [--dryrun]
python3 condor.py study -n NAME --tag TAG [--study jet|bkg] [--files-per-job 10]   # studies/jetSelectionStudy.py or bkgRejectionStudy.py
python3 condor.py scan SCANS.yaml -n NAME   # studies/sensitivityScan.py scans
python3 condor.py status work/NAME          # complete / running / idle / failed / unsubmitted per job
python3 condor.py resubmit work/NAME [--memory MB] [--chunksize N]   # failed or unsubmitted jobs
python3 condor.py collect work/NAME [--allow-missing]   # run: the -o path; study: work/step3_results (jet) or step4_results (bkg); scan: <outBase>/<scan>/
```
One work directory per submission, of any of the three kinds; jobs run in the cvmfs coffea container on a snapshot of
the code (and the config) taken at submission, and need a grid proxy. `--backend local` (default) runs on this machine. `work/` is git-ignored.

## Configuration (`configs/zxtest.yaml`)
- `variables`: named expressions, e.g. `tau21: jets.tau2 / jets.tau1`.
- `binning`: `{regular: [n, lo, hi]}`, `{log: [n, lo, hi]}`, `{edges: [...]}`, `{integer: [lo, hi]}`, optional `label`.
- `regions`: `level` (reco | gen), `channel`, `cuts` (in order; each is a cutflow step), optional `weights`
  (event-level factors).
- `histograms`: `granularity` (event | jet | lepton | `eec:<observable>`), `axes` (`var`, `bins`, optional `name`),
  optional `cuts` (e.g. `eec.dR > 0`), `weight`, `renormalise` (EEC: weights × (E_jet/E′)^(nN)), `regions`.

**Expressions** are a restricted Python subset (`bvana/expr.py`): the objects `boson`, `leptons`, `jets`, `met`,
`event`, `eec` and their fields; numbers and booleans; `+ - * / ** %`; comparisons, chained or not; `and`, `or`, `not`;
`abs sqrt log log10 exp cos sin`; the reductions `num sum any all max min lead`; `deltaR(a, b)`.
Each expression has a level, which decides what a cut does:

| Level | Examples | As a region cut |
|---|---|---|
| event | `boson.pt > 200`, `num(jets) >= 1`, `met.pt < 50` | drops events |
| jet | `jets.pt > 300`, `deltaR(jets, boson) > 2` | drops jets, with their EEC entries |
| lepton | `leptons.mediumId` | drops events in which any selected lepton fails |
| eec | `eec.dR > 0` | histogram cuts only |

- A region requires its channel flag `<channel>`, which includes the back-to-back requirement `<channel>B2B` when the
  production enabled it. Its jets are those with `b2b<channel>` if the jet table has that column (a back-to-back NANO
  keeps only the selected jets), and otherwise the jets not vetoed for its channel (`veto<channel>`).
- A missing value, such as `max()` over no jets, fails a cut and goes to the overflow bin of an axis.
- EEC entries are filled with event weight × `weight` × `symfactor`.
- Columns present only at reco level (`msoftdrop`, taggers) need `regions:` limited to reco regions.- `restFrame: {axis: jet | <axis name>, mass: axis | <GeV>}` (EEC histograms of an E1C with weight Pt, n = 1, frame
  `jetAxis` about that axis, e.g. `E1CLabSoftDrop` with `axisSoftDrop`). Adds `eec.thetaRest`, `eec.phiRest`,
  `eec.cosThetaRest` and `eec.ERest` (rest-frame energy / M). `mass: axis` uses the axis' own mass; a number is the
  boson-mass hypothesis. Every particle is given m_π±. For rest-frame energy weights use
  `weight: eec.ERest / eec.weight`. See `bvana/frames.py`; the closure against the C++ `E1CHelicity` is in
  `tests/test_frames.py`.

- Region keys `jetChoice: <variant>` and `extraLeptonVeto: {ptMin, muonLevel, electronLevel, ip}` (reco only, applied after the
  channel flag, each a cutflow step): `jetChoice` keeps only the jet a `bvana/jetstudy.py` variant chooses (`cf4_clean` is the
  settled jet of ZX_careful, `bvana/settledjet.py`) and adds `jets.isBoson`; the veto drops events with a `VetoMuons`/`VetoElectrons`
  object passing the `bvana/bkgstudy.py` definition that is not a channel lepton.
- `ceec:` {name: spec} (spec as in `bvana/ceec.py`, no `shape`) and histograms with `granularity: ceec:<name>`: one entry per kept jet
  and correlator bin (flow bins left out), `eec.dR` the bin centre (geometric), weight = event weight x the jet's correlator value,
  e.g. axis `eec.dR * jets.pt`. Example: `configs/ZX_careful_step7.yaml` (plots: `e2cPlots.py`). The select key `removeZLeptons`
  removes the Z leptons from step-6 event tables, which still hold them (ZX_careful_step7_plan.md). The select key `classes`
  keeps event particles of the classes J (in the kept jet), O (in other AK4 jets), U (the rest); E2C cross terms between
  classes follow from E(A+B) - E(A) - E(B) (`configs/ZX_careful_step7_hump.yaml`). Reco event sets exclude lostTracks
  unless `lostTracks: true`; their MiniAOD PUPPI weight is always 0 (PATLostTracks never sets it).
- `tables:` {name: {regions, columns, eec, ak4, truth, ceec}}: per-jet tables, one row per kept jet (`bvana/tables.py`). `columns`
  are event- or jet-level expressions; `eec` gives each jet's EEC histogram as one row (flow bins included, weight ×
  symfactor, no event weight); `ak4` adds `ak4N`, `ak4HT`, `ak4MaxBtag` (AK4 jets away from the jet and the leptons);
  `truth: {dRMax}` adds the jet's GenPart truth match (`bvana/truth.py`, the rules of the production `axisTruth`:
  `truthPt`, `truthEta`, `truthPhi`, `truthMass`, `truthPdgId`, `truthStatus` 0 boson / 1 decay quark / 3 other
  hard-process parton / 2 none); `ceec: {name: spec}` adds correlator rows computed from the stored constituents of
  `writeConstituents` productions (jet or all-particle event collections, particle filters, projected ENC or resolved
  E3C projections; spec in `bvana/ceec.py`). Each
  table has the event weight `weight`. Output `tables[table][region][sample][column]` (column accumulators).

## Sensitivity scans (`sensitivityScan.py`, results: `SENSITIVITY_JOURNAL.md`)
```
python3 run.py ../archive/analysis/configs/sensitivityScan.yaml --tag 20261116_zxb2b 20261117_zxb2bbkg 20261117_zh --lumi 326030 -o tables.coffea --backend condor
python3 studies/sensitivityScan.py tables.coffea -o outdir [--obs e2cn1 e2cn2 both] [--signals VV ZH]
python3 studies/sensitivityScan.py tables.coffea -o outdir --scan tagger [--taggers VV:gpV ...] [--obs ...] [--rebin 1 2 4]
    [--nslices 1 5 10] [--eta-slices 0 1 2] [--slice-var pt|zPt]
```
Signal VV (WZ + ZZ) or ZH, the rest background. For each cut and E2C binning: efficiencies, peak-window S/B, the
stat-only Z of the E2C in (Delta R, jet pT) bins with the jet-by-jet covariance (with and without the MC statistical
covariance; `bvana/sensitivity.py`) and the DY shape distortion. Output `outdir/scan.md`, `scan.json`.
`--obs`: `e2cn1`, `e2cn2`, `both`, the `pT Delta R` binned `e2cn1ptdR`, `e2cn2ptdR`, `bothptdR` (jet pT) and
`e2cn1ptlldR`, `e2cn2ptlldR`, `bothptlldR` (Z pT), the soft drop mass
`msd` (one-hot, 5 GeV bins to 300 GeV and an overflow), or `+`-joined (e.g. `e2cn1+msd`, one concatenated row per
jet). The tagger mode scans the signal tagger's working points with the half-sample stability check, per E2C rebin
factor, pT slicing (jet pT, or Z pT with `--slice-var zPt`; the per-slice tagger thresholds stay in jet pT) and `|eta|`
slicing (the pT and `|eta|` slices are crossed into independent blocks).

Condor: `python3 condor.py scan ../archive/analysis/configs/scans_20261119.yaml -n NAME`, then `status`, `resubmit`, `collect work/NAME`
(one job per tagger pair or signal and observable, tables read from EOS by xrootd; collect writes each scan's
`scan.md`, `scan.json`, `run.log` under the scan file's `outBase`, in local-run section order).

Truth studies of the scan tables and NANOs (docstrings give the details):
```
python3 studies/ptResolution.py tables.coffea -o outdir       # jet pT and Z pT vs the true pT of the jet's truth particle
python3 studies/vvTruthSplit.py tables.coffea -o outdir       # VV jets that are not the boson vs DY (needs ~20 GB: condor)
python3 studies/vvBosonLocation.py nano*.root -o out.md [--label WZ]   # where the hadronic V is, per selected-jet truth
```

## Correlators from stored constituents (`bvana/eecext.py`)
`eecext.projectedENC(constituents, norms, N, n, edges, weight='Pt', angle='DeltaR')`: the production's projected ENC
calculator (`simulation/EECs`, pybind11 module) on [jet][particle] arrays with pt, eta, phi, E; returns (jets,
len(edges) + 1) with the flow bins. `eecext.byJet` regroups a NANO `<table>Constituents` by `iJet`. Build the module
once (and after changing `simulation/EECs`) with `./build_eecs_py.sh` (dev env and condor-container versions in
`bvana/_ext/`, git-ignored, shipped with `bvana/` to condor). Tests: `tests/test_eecext.py`
(`ANALYSIS_TEST_EECNANO=<NANO>` adds the closure against production tables).

## Truth spin-density matrix (`truthRho.py`)
```
cmsRun ../simulation/configs/lheNano_cfg.py inputFiles=file:in.root outputFile=lhe.root   # LHE tables, every event
python3 studies/truthRho.py lhe*.root -o rho.json [--window self|both|leptonic|none] [--joint] [--absy-max 0.5] [--pt-edges ...]
```
ρ of each LHE W/Z (helicity frame, fermion = the decay product with pdgId > 0, boosted with its LHE mass) per boson,
decay mode (lep/had) and V pT bin, by spherical-harmonic moments (`bvana/spin.py`). `--window`: `self` (default, the
boson in its window: Z 66–116, W 60–100 GeV), `both` (every boson of the event in it), `leptonic` (every leptonic boson
in the selection's 61.19–121.19 GeV window, nothing on the hadronic one: the truth of the measurement) or `none`.
`--joint` adds the diagonal of the joint (hadronic, leptonic) helicity density per hadronic-boson pT bin.

## Jet-axis study (`axisStudy.py`, `axisDeltaR.py`)
```
python3 studies/axisStudy.py nano*.root --rho-json rho.json [--level Reco|Gen] -o axes.md   # rest-frame E1C moments per axis
python3 studies/axisDeltaR.py nano*.root -o outdir [--truth vw|higgs|parton]                 # dR(axis, truth) plots and table
```
Signal NANOs with the axis columns and `E1CLab<axis>` tables. Jets matched to a truth W/Z inside its mass window
(low-mass gamma* would dominate the rest-frame weights). `axisStudy.py` also needs LHEPart and the unselected truth rho
of `truthRho.py` (hadronic bins of the same bosons) for the L/T reweighting; it prints paired differences of the
sensitivity between axes. `axisDeltaR.py --truth` selects the reference: a W/Z in its window (default), a Higgs boson
(120-130 GeV; ZH samples) or a hard-process parton not from a boson (QCD jets, e.g. Drell-Yan). Documented in the
ZX_test AN, Appendix B.

## Tests
```
python3 -m unittest discover -s tests            # ANALYSIS_TEST_NANO=<ZX_test NANO> adds the real-file comparison
```

## Jet study (ZX_careful step 3)
```
python3 studies/jetSelectionStudy.py --sample NAME --out PREFIX NANO.root [...]        # counts, per-event columns, variants (docstring)
python3 condor.py study -n NAME --tag 20261123_zxcareful-step3 [--files-per-job 10]
python3 condor.py status work/NAME | resubmit work/NAME | collect work/NAME [--allow-missing]   # -> work/step3_results/
python3 studies/leadingJetDiag.py NANO.root                                    # leading jet next to a lepton (cut-flow evidence)
cd ../notes/ZX_careful_AN && python3 make_step3_results.py              # figures/jet*.pdf, appendix_jets_table_*.tex
```
Selection variants, truth matching and failure categories: `bvana/jetstudy.py` (tests: `tests/test_jetstudy.py`). Results: AN Appendix B (`../notes/ZX_careful_AN/appendix_jets.tex`).
