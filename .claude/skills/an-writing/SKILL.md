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
- Figures go to `<figures>` (`anPaths.FIGURES`, `\graphicspath` in the preamble; git-ignored, so the AN builds only
  where they exist). Figures whose inputs are gone (ZX_careful steps 3-4) exist only in `plots/` and in git history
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

## Known-answer runs
`python3 quick.py make_X.py [--args ...]` runs a script to the end as its condor job would (a scratch copy of what the
job receives, the coffea image) and lists the files it wrote; read them against the method card's prediction. A run
with `--compute` (the analysis step of a two-step script, below) is followed by the report step on its result.
It stamps the code state (the script, what it imports, its inputs in the repository, the libraries), and
`submit_an.py` refuses a script without a current stamp (`--skip-quick "<reason>"` overrides and is recorded in the
job directory) and prints the arguments of the quick run next to the submitted ones: a mode that the quick run did
not exercise is not validated. A script too slow for it needs reduced arguments or a subsample mode (`VPOL_QUICK`
is set in the run; the loaders of `analysis/studies/vpol/records.py` then read about 1 event in 10, chosen by a hash
of the event number (`records.quickKeep`), weights scaled by 10).

## Long scripts on condor
A `make_*.py` that runs longer than a few minutes goes to condor with `<AN>/submit_an.py` (its docstring has the
details), never to the login node:
```
python3 submit_an.py make_X.py --samples S1 S2 ... [--reco TAG ...] [--memory MB] --args <script arguments>
```
- `--samples` stages only the records of the samples listed (`<sample>_*.npz`, `_meta.json`): list every sample the
  script reads, including variation samples: one not listed is absent in the job.
- `--reco TAG` also stages the detector-level records (the job sets `VPOL_RECO`); such jobs get 40 GB of disk.
- `--memory` defaults to 16000 MB. The script's own options go after `--args`, and `submit_an.py`'s options before it.
- Scripts that read many 4M-event sets (estimators, stages, categories): `--kinds` with only the record kinds read, and
  `--lazy` (each `.npz` copied from EOS when read and deleted after it, so the disk holds one sample at a time).
- The job ships `analysis/bvana`, `analysis/studies/vpol`, `simon-cmsplot/src/cmsplot` and `<AN>` as they are at
  submission.
- Two-step scripts (`make_precision.py` so far): the job runs the analysis step (`--args --compute <samples>`), which
  writes the unrounded numbers to `result_<name>.json` (`anResults.py`); the job returns it in `out.tar`, from where it
  is copied to `anResults.RESULTS` (NFS), the results the note is built from. The report step (`python3 make_X.py`, no
  arguments; `VPOL_RESULTS=<dir>` reads another directory) writes the `.tex` and figures locally in seconds, so
  wording, rounding and style changes need no job. Submit with `--no-publish`: the EOS copies of the results
  (`anResults.EOSDIR`) predate the exact hard-process join of 2026-12-15, and the user area takes no writes.
- Macro names are checked only when `numbers_<step>.tex` is written, at the end of the job: map tags with digits
  to letters (`vincia1` → `Vincia`, `CP5CR2` → `CPFiveCRtwo`) before a multi-hour job.
- Long scans go one point per job (e.g. `make_intervals.py --points I`, merged by `--combine`): a fit that has to
  search harder near the physical boundary made one Δ scan need 1.6 h per grid point.
- Outputs: `/uscms_data/d3/srothman/vpolgen/condor/an/<script>_<time>/out.tar` holds only the `.tex`, `diag_*.npz` and
  `result_*` files the script wrote, and its figures. Unpack it into a temporary directory, then copy the `.tex` files to `<AN>`
  and the figures to `<figures>`. First check the job's exit code (`return value` in `condor.log`). A failed script
  still returns `out.tar`, with partial outputs that are not copied, and its traceback is in `job.err`.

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
