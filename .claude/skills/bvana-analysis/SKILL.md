---
name: bvana-analysis
description: Use when running or changing the columnar analysis in analysis/ (bvana) — writing a bvana YAML config, run.py over production tags or local NANO, cross-section normalisation (--lumi, rescale.py, xsec.yaml), analysis HTCondor jobs (condor.py run/study/scan), the studies/ scripts, and the analysis unit tests. Plots: cms-plotting skill; producing the NANO: cms-production.
---

# bvana analysis

Reference: `analysis/README.md` (entry points, config keys, expression levels, output structure, scripts table) and
each module's / script's docstring (`--help`). This skill is the operating procedure. Check the scripts table before
writing a new script.

## Permissions
- **Without asking:** local `run.py` (on `--files` or a `--tag`), `rescale.py`, studies and plotting scripts writing to
  scratch or `plots/`, unit tests; condor with `--dryrun`, `condor.py status`, `condor.py collect` with no job missing.
- **Ask first, every time:** real condor submissions (`run.py --backend condor`, `condor.py study|scan`),
  `condor.py resubmit`, `collect --allow-missing`, editing `xsec.yaml` values, deleting anything under `analysis/work/`
  or `plots/`.
- **Never:** the EOS FUSE mount; inputs come from the production registry `simulation/production/work/<tag>/<sample>/
  merged/sample.json` (never delete it) or via `xrdcp root://cmseos.fnal.gov//store/...`.

## Environment
```
source /uscms/home/srothman/nobackup/mambaforge/bin/activate dev      # coffea, awkward, hist, mplhep
cd /uscms_data/d3/srothman/boostedV/analysis
pip install --no-deps -e ..    # once per environment, and after pyproject.toml changes (bvana, utilities, cmsplot)
./build_eecs_py.sh             # once, and after changing simulation/EECs (pybind module in bvana/_ext/)
```
uproot's XRootD reads can fail in this env (`TypeError: integer argument expected for offset`): `xrdcp` the file to
scratch, or use the CMSSW python with `handler=uproot.source.xrootd.XRootDSource`; never fall back to FUSE.

## Procedure
1. **Config:** start from the closest file in `analysis/configs/` (`ZX_careful_step7.yaml` is the settled selection);
   expression levels decide what a region cut drops (README table).
2. **Smoke test** on one local NANO: `python3 run.py CONFIG --files NAME=nano.root -o scratch.coffea` (xrdcp a merged
   file first); check the cutflow and a histogram before a full run.
3. **Full run** over tags: `python3 run.py CONFIG --tag TAG [...] --lumi PB -o OUT.coffea`. Large inputs: the same with
   `--backend condor [--files-per-job N --memory MB] --dryrun`, then (after OK) without `--dryrun`; `condor.py status
   work/NAME`, then `collect` (writes the `-o` path).
4. **Plots:** cms-plotting skill (`plot.py`, `plotting/`).
5. **Record:** step results in `ZX_careful.md` (and the AN when it is a step deliverable), ZX_test-era sensitivity work in
   `SENSITIVITY_JOURNAL.md`: the config, input tags, lumi, command, output location, and the numbers. Outputs live under
   `plots/<name>/` (git-ignored).

## Normalisation
- `--lumi` (pb⁻¹) weights MC by σ·L / genEventSumw; every sample needs a cross section in `analysis/xsec.yaml` (13.6 TeV,
  with a cited `source`; `null` blocks normalisation on purpose: never fill a value without a source).
- Without `--lumi` the weight is genWeight alone; `rescale.py OUT --tag TAG --lumi PB -o OUT_lumi` normalises later and
  refuses an already-normalised output.
- Projections use `bvana.samples.PROJECTED_LUMI_PB` (300 fb⁻¹). Plot labels take fb⁻¹.

## Analysis condor (`condor.py`)
- Needs a valid proxy (`voms-proxy-init -voms cms`; ask the user to run it as `! ...`).
- The code is snapshotted at submission (bvana and the script; `run` jobs also ship `bvana/_ext`, `study`/`scan` jobs do
  not): finish edits, and for `run` rebuild the pybind module first; later edits do not reach submitted jobs.
- A finished job's output can take up to 10 min (NFS) to appear on the submit host: `status` may list it as missing
  meanwhile. Resubmit options: `--memory`, `--chunksize` (peak memory grows with the chunk size).

## Tests
- Run the affected test modules: `python3 -m unittest tests.test_<module>` (from `analysis/`). Real-file checks:
  `ANALYSIS_TEST_NANO`, `ANALYSIS_TEST_EECNANO`, `ANALYSIS_TEST_STEP6NANO`.
- The full suite (`python3 -m unittest discover -s tests`) peaks at ~4.8 GB and is OOM-killed on a loaded LPC node:
  exit 137, output stops mid-dots, no `Ran N tests` line. Capture the output to a file and check the exit code; on 137
  check `free -g` and rerun before suspecting the code.
- **Mutation checks:** Python validates `.pyc` by mtime (whole seconds) and size, so a same-size mutation restored within
  a second leaves the mutant's bytecode in use. Run with `PYTHONDONTWRITEBYTECODE=1` and delete `bvana/__pycache__`,
  `tests/__pycache__` before each run; better, mutate a copy in scratch.
