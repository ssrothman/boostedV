---
name: an-writing
description: Use when writing or editing the analysis note (the current AN, now notes/Vpol_tt_semi_AN) — review cycles (human-review-N.md), prose, sections and appendices, generated tables and figures (make_*.py), numbers quoted in the text, citations, the abstract status block, and building the PDF. Figures follow the cms-plotting skill.
---

# Analysis note

`<AN>` is the current AN directory and `<main>.tex` its main file, `<figures>` its figures directory (CLAUDE.md,
*Current study*).

## Layout
- `<main>.tex`: preamble (macros `\pt`, `\GeV`, `\TeV`, `\ptll`, `\ptj`, `\code`), the abstract with its status
  block, the main body; appendices `appendix_<topic>.tex` via `\input`.
- Generated, committed, never edited by hand: `appendix_<topic>_table_*.tex`, `samples_table.tex`,
  `numbers_<step>.tex`. Figures are generated but not committed: `<figures>` (git-ignored;
  `anPaths.FIGURES`, `\graphicspath` in the preamble), so the AN builds only where they exist. Each comes from a
  `make_*.py` whose docstring names its inputs, environment and outputs; to change one, change the script and rerun it.
  Figures whose inputs are gone (ZX_careful steps 3-4) exist only in `plots/` and in git history before 2026-12-01: never delete
  them.
- `references.bib` (biblatex + biber, numeric-comp).

## Review cycles
The AN evolves in rounds; round N is:
1. Claude writes the draft, optionally with a markdown file of questions for the user (the study's questions file).
2. The user writes `<AN>/human-review-N.md`: comments on the AN, answers to the questions, further ideas.
3. Claude reads it and makes the updates, corrections and new studies it calls for, then builds the next draft. Every
   comment, question, answer and idea gets an inline reply, also when no AN change is needed: a new paragraph directly
   after the item, starting `> Claude:`, saying what changed (section, table, figure) or why nothing did. The
   human-written text is never modified, reordered or deleted; replies are the only edits to the file.
4. The next round reviews the new draft and the replies (`human-review-<N+1>.md`).

Review files are committed and kept for the project's lifetime (never deleted or moved). Items deferred to a later
round are replied to with the reason and recorded in the questions file or the plan.

## Build
```
cd <AN> && latexmk <main>.tex      # latexmkrc here is a symlink to .vscode/latexmkrc
```
Every latexmk call uses `.vscode/latexmkrc` (as LaTeX Workshop does via `-r`): from elsewhere, or for a new document
directory without the symlink, `latexmk -r <repo>/.vscode/latexmkrc path/DOC.tex`; never pass `-pdf`/`-outdir`/`-auxdir`
by hand. A new LaTeX document gets a `latexmkrc` symlink to `.vscode/latexmkrc` in its directory (intermediates,
PDFs and images are ignored by extension repo-wide). Intermediate
files go to `.latex-build/`, the log is `.latex-build/<main>.log`; only the PDF and its
SyncTeX file (git-ignored, read by LaTeX Workshop) appear beside the source. TeX Live is `~/nobackup/texlive-install`
(on PATH). After every edit, build and report from the log: errors, undefined references or citations, and multiply
defined labels must be zero; report new overfull boxes. Read the changed pages of the PDF when a figure or table
changed.

## Numbers in the text
- Every number that comes from a result is a macro from a generated `numbers_<step>.tex`, never typed: the script calls
  `anNumbers.writeNumbers('numbers_<step>.tex', {'stepFourSigEff': '%.2f' % eff, ...}, __file__)` (sibling module, works
  in any of the scripts' environments; names letters only, a step prefix keeps them unique, values pre-formatted with
  units via the macros), and the preamble has `\input{numbers_<step>.tex}`.
- A name defined in two files is a LaTeX error (`\newcommand`), which is intended.
- Typed numbers that predate this are converted when their section is next edited.
- Numbers that are not results (cuts, settings, POG values) are typed and cite their source (config key, POG page).
- `python3 -m unittest test_anNumbers` (`TEX_TEST=1` also compiles).

## A step's update
Per the study file's conventions (CLAUDE.md, *Current study*): update the main body, add (or extend) the step's appendix,
update the abstract's status block and the step table in the study file. Each appendix states the method, tools, POG recommendations followed,
validation, and results with their production tag and inputs.

## Figures
New or changed figures follow the cms-plotting skill (mplhep CMS style, label, error bars, ratio pads, registry colours),
made by a `make_*.py` writing to `anPaths.FIGURES`. Existing figures that predate it are converted when their script is next changed. Every figure
has a caption that states the selection, normalisation and what the error bars are.

## Style
- Precise and terse: one claim per sentence, the result before the explanation, no filler.
- Every POG recommendation followed is cited (local mirror `~/nobackup/cms-wikis`); every deviation is stated with its
  reason.
- Settled content (frozen at a step review: e.g. `tab:finalsel`, `tab:jetsettled`, the `app:selection` appendix)
  changes only when the user asks.
- Macros for units and symbols (`$\pt$`, `150\GeV`); `Fig.~\ref`, `Table~\ref`, `Section~\ref`, `Appendix~\ref` with
  non-breaking spaces; every acronym defined at first use; `\code{}` for file, key and module names.
- Citations: check that the cited source actually supports the sentence before adding it (CLAUDE.md); prefer the
  original paper or the POG page over a secondary source.
