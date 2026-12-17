---
name: an-writing
description: Use when writing or editing the boostedV analysis note (the current AN, CLAUDE.md Project roles) — its layout and macros, generated tables, figures and numbers (make_*.py, anNumbers), long make_*.py scripts on condor (submit_an.py), settled content, and the review rounds. Adds the boostedV specifics to general-kit technical-note and review-dialogue; figures follow cms-kit cms-plotting.
---

# Analysis note (boostedV)

Load `general-kit:technical-note` (layout, numbers as macros, build and log checks, `texlint.py`, structure, pedagogy,
the evidence standard) and `general-kit:review-dialogue` (human rounds `human-review-N.md`, agent review files, replies
and follow-ups). This skill adds only what is specific to boostedV. `<AN>` is the current AN directory, `<main>.tex` its
main file and `<figures>` its figures directory (CLAUDE.md, *Project roles*).

## Layout
- `<main>.tex`: preamble (unit and symbol macros, `\code`), the abstract with its status block, the body; sections and appendices in their own files via `\input`.
- Figures: a make script saves every figure at `anPaths.figure(<name>)`. A figure the AN includes
  (`\includegraphics{figures/<name>.pdf}`) lands in `<figures>` (`anPaths.FIGURES`), whose PDFs are tracked so every
  checkout builds the AN; every other figure (work in progress, sections not yet written, backup material such as
  extra bins, kept for slides) lands in the git-ignored `plots/Vpol_tt_semi_AN/figures` (`anPaths.PLOTS`). A figure
  with no use is not produced at all. Including a new figure: add the `\includegraphics`, rerun its script, commit
  the PDF with the script and numbers that made it (`check_docs` fails when the tracked PDFs and the included ones
  differ; `anPaths` fixes `SOURCE_DATE_EPOCH`, so a PDF only differs when its content does). Figures whose inputs are gone (ZX_careful steps 3-4) exist only in `plots/` and in git history
  before 2026-12-01: never delete them.
- `references.bib`: biblatex + biber, numeric-comp; entries through `general-kit:bibliography`.
- Numbers: the module is `anNumbers.py` in `<AN>` (the technical-note template plus `readNumbers` and `power10`);
  `python3 -m unittest test_anNumbers` (`TEX_TEST=1` also compiles).

## Build
`cd <AN> && latexmk <main>.tex`; the `latexmkrc` there is a symlink to `.vscode/latexmkrc` (the one LaTeX Workshop
passes with `-r`), and a new document directory gets the same symlink. TeX Live is `~/nobackup/texlive-install` (on
PATH).

## Outline
Each round starts from the outline the study's current objectives call for (status file); existing sections are moved
into it, rewritten or dropped, and generated files and scripts that no longer feed the note are deleted with them.

## Two-step scripts (analysis, then report)
Every `make_*.py` that reads records is written in two steps; the scripts that read none (metadata tables, analytic
numbers) stay in one.
- **Analysis step**, `python3 make_X.py --compute [samples ...]`: reads the records, fits, and writes the unrounded
  numbers with `anResults.writeResult('<name>', R[, arrays])` (`result_<name>.json`, large arrays in
  `result_<name>.npz`). `R['meta']` holds at least `script` (`os.path.basename(__file__)`), `samples` (every sample
  read) and `quickStride` (`records.quickStride()`); `writeResult` adds the code version, the job and the time. The
  sample names are arguments (default in the script), not edits. Declare the record columns read in a module-level
  `COLUMNS` and call `records.setColumns(COLUMNS)` first; random streams are seeded per quantity, so that adding one
  does not move the others.
- **Report step**, `python3 make_X.py`: `anResults.readResult('<name>')`, then every format, table
  (`anNumbers.writeTable`), macro (`anNumbers.writeNumbers`) and figure. It reads result files only: no record module
  is loaded (`records`, `lheTruth`, `ttcommon`, `vpolcommon`, and the scripts that import them) and no record file
  (`<sample>_<kind>.npz`, `<sample>_meta.json`) is opened. Import those modules with
  `rec = anResults.lazyImport('records')` (they load when the analysis step first uses them) and the shared constants
  from `vpolconst` (`EVEN_EST`, `NOMINAL_4M`, `THETA_TEX`, `CHARGES`, `LUMI`, `PT_RANGE`, ...); `bvana` constants and
  closed forms are allowed. `reportguard.py` enforces this (also when the script catches the ImportError) in the report
  step that `quick.py` runs after a run with `--compute`.
- Results are read from `anResults.RESULTS` (NFS), or from `VPOL_RESULTS=<dir>`; the result of a job is copied there
  from its `out.tar`. A wording, rounding or style change is then a local report run of seconds, without a job.
- A regeneration lists the numbers that moved before they are quoted: `python3 tools/numdiff.py HEAD:<AN> <dir with the
  new .tex> [--rel TOL]` (macros of `numbers_*.tex` and cells of the generated tables; exit 1 on a difference).

## Known-answer runs
`python3 quick.py make_X.py [--args ...]` runs a script to the end as its condor job would (a scratch copy of what the
job receives, the coffea image) and lists the files it wrote; read them against the method card's prediction. A run
with `--compute` is followed by the report step on its result, through `reportguard.py`.
It stamps the code state (the script, what it imports, its inputs in the repository, the libraries), and
`submit_an.py` refuses a script without a current stamp (`--skip-quick "<reason>"` overrides and is recorded in the
job directory) and prints the arguments of the quick run next to the submitted ones: a mode that the quick run did
not exercise is not validated. A script too slow for it needs reduced arguments or a subsample mode (`VPOL_QUICK`
is set in the run; the loaders of `analysis/studies/vpol/records.py` then read about 1 event in 10, chosen by a hash
of the event number (`records.quickKeep`), weights scaled by 10). Local runs of agents set a private `VPOL_RECORDS`
(a directory of symlinks to the NFS records will do): a record copied by a run then never lands in the shared one.

## Long scripts on condor
The analysis step of a script that runs longer than a few minutes goes to condor with `<AN>/submit_an.py` (its
docstring has the details), never to the login node:
```
python3 submit_an.py make_X.py --samples S1 S2 ... --kinds jets tt ... --lazy --no-publish [--memory MB] \
    --args --compute S1 S2 ...
```
- `--samples` names every sample the script reads, including variation samples: one not listed is absent in the job.
  Records are found on NFS or in either EOS area of `vpolconst.EOS_RECORD_DIRS` (the shower productions, e.g.
  `t1P0`, are in the group area).
- `--lazy` for every script on large records (the shower productions: 8-18 GB per sample): the job copies no `.npz`,
  and the loaders read only the declared columns over xrootd (three 4M-row columns of t1P0 in 0.6 s). Without
  it the records listed by `--kinds` are copied to the job's disk first.
- `--no-publish`: the job writes nothing on EOS (the user area takes no writes; its result copies predate the exact
  hard-process join of 2026-12-15).
- `--reco TAG` also stages the detector-level records (the job sets `VPOL_RECO`); such jobs get 40 GB of disk.
- `--memory` defaults to 16000 MB: give the measured peak with a margin. The script's own options go after `--args`,
  and `submit_an.py`'s options before it. `--dryrun` writes the job directory and submits nothing.
- Jobs stay off the slow or failing nodes of `utilities.condor.BAD_NODES`. `xrdfs`/`xrdcp` come from the LCG view when
  the login node lacks them.
- The job ships `analysis/bvana`, `analysis/studies/vpol`, `simon-cmsplot/src/cmsplot` and `<AN>` as they are at
  submission.
- Macro names are checked only when `numbers_<step>.tex` is written: map tags with digits to letters (`vincia1` →
  `Vincia`, `CP5CR2` → `CPFiveCRtwo`).
- Long scans go one point per job (an option such as `--points I`), merged by a separate step (`--combine`).
- Outputs: `/uscms_data/d3/srothman/vpolgen/condor/an/<script>_<time>/out.tar` holds only the `.tex`, `diag_*.npz` and
  `result_*` files the script wrote, and its figures. First check the job's exit code (`return value` in
  `condor.log`; a failed script still returns `out.tar`, its traceback is in `job.err`). Then copy the `result_*`
  files to `anResults.RESULTS` and run the report step locally.

## Reviews
- Substance pass: `general-kit:reviewer`, file `<AN>/agent-review-<N>-<topic>.md`. Reader pass:
  `general-kit:skeptical-reader` with the field "collider physics", given only `<AN>`, file
  `<AN>/agent-review-<N>-reader.md`. Changes outside a study: `reviews/<YYYYMMDD>-<topic>.md`.
- Results that contradict expectation are bugs until shown otherwise: a finite precision without information,
  structured residuals, non-closure, a "pure" sample that is not pure.

## boostedV rules on top of technical-note
- Every quoted precision states which part scales with the luminosity: the template-statistics term does not.
- Every POG recommendation followed is cited from the local mirror (`cms-kit:pog-recommendations`); every deviation is
  stated with its reason.
- Settled content (frozen at a step review, e.g. `tab:finalsel`, `tab:jetsettled`, the `app:selection` appendix of
  ZX_careful) changes only when the user asks.
- Numbers quoted from the literature cite the note or paper location they came from (`general-kit:research`).
