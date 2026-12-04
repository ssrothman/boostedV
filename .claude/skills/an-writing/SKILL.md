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
3. Claude reads it and makes the updates, corrections and new studies it calls for, then builds the next draft (each
   work package closed by the substance review below). Every
   comment, question, answer and idea gets an inline reply, also when no AN change is needed: a new paragraph directly
   after the item, starting `> Claude:`, saying what changed (section, table, figure) or why nothing did. The
   human-written text is never modified, reordered or deleted; replies are the only edits to the file.
4. Before reporting the draft, two independent reviews by fresh agents, fixed and re-run until clean (*Reviews* below).
5. The round is reported only when it is done: every in-scope item that needs no decision from the user is finished
   (bugs fixed or worked around, in-flight jobs waited for and their results used). Exception: a finding that changes
   the direction or makes the remaining work moot, which is reported at once.
6. The next round reviews the new draft and the replies (`human-review-<N+1>.md`).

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

## Long scripts on condor
A `make_*.py` that runs longer than a few minutes goes to condor with `<AN>/submit_an.py` (its docstring has the details),
never to the login node:
```
python3 submit_an.py make_X.py --samples S1 S2 ... [--reco TAG ...] [--memory MB] --args <script arguments>
```
- `--samples` stages only the records of the samples listed (`<sample>_*.npz`, `_meta.json`): list every sample the
  script reads, including variation samples: one not listed is absent in the job.
- `--reco TAG` also stages the detector-level records (the job sets `VPOL_RECO`); such jobs get 40 GB of disk.
- `--memory` defaults to 16000 MB. The script's own options go after `--args`, and `submit_an.py`'s options before it.
- Outputs: `/uscms_data/d3/srothman/vpolgen/condor/an/<script>_<time>/out.tar` holds only the `.tex` and `diag_*.npz` files the script wrote, and its
  figures. Unpack it into a temporary directory, then copy the `.tex` files to `<AN>` and the figures to `<figures>`.
  First check the job's exit code (`return value` in `condor.log`). A failed script still returns `out.tar`, with partial
  outputs that are not copied, and its traceback is in `job.err`.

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

## Reviews
Two passes, by different fresh agents, because they need different context:
- **Substance** (`reviewer` agent, Opus, high effort): at the end of every work package of code and results, over its
  code, tests and numbers: bugs, and results that contradict expectation (a finite precision without information,
  structured residuals, non-closure, a "pure" sample that is not pure), which are bugs until shown otherwise.
- **Reader** (`an-reader` agent): over the built AN only (it is not given code, journals, plans or review files), as a
  skeptical external expert: structure, definitions, clarity and evidence against the rules below.
Every finding is fixed or answered with evidence; the pass is repeated until it reports no new blocking finding. The
report to the user says which findings were fixed and which were not, with the reason.

## Structure
- Dependency order: each section uses only what came before it. Formalism, samples and their validation, and the event
  selection come before any result that uses them; a method is described before (or together with) its first use.
- No forward references for anything the text relies on. A forward pointer is allowed only as an aside ("the systematic
  uncertainty is evaluated in Section~X") and never to supply a definition, a method or evidence.
- Related material sits together; a study is not split or repeated across sections. When a study is redone (more
  statistics, a fix), the new version replaces the old in its place.
- Each test is followed directly by its result and its interpretation (motivation → what was done → result → what it
  means). Never a list of tests followed by a list of results.
- Section titles name the content, never the review item that asked for it; the text never narrates failed attempts,
  bugs or the history of the study (that is in the journal).

## Pedagogy and language
- An AN is not a paper: length is not a constraint. Explain for an expert who does not know this study: why each
  quantity is used, what it means physically, how it is computed, and what would go wrong without it. Introductions and
  the formalism in particular are allowed to be long.
- Full sentences and paragraphs; no telegraphic style, no unexplained parentheticals or shorthand ("statement 1").
- Every symbol, observable, sample, frame and acronym is defined before its first use, where it is used.
- Important results are derived or cited; properties the method relies on (e.g. linearity in ρ) are derived in the text.
- Fractions and efficiencies are written in percent (53%, not 0.53).
- Every POG recommendation followed is cited (local mirror `~/nobackup/cms-wikis`); every deviation is stated with its
  reason.
- Settled content (frozen at a step review: e.g. `tab:finalsel`, `tab:jetsettled`, the `app:selection` appendix)
  changes only when the user asks.
- Macros for units and symbols (`$\pt$`, `150\GeV`); `Fig.~\ref`, `Table~\ref`, `Section~\ref`, `Appendix~\ref` with
  non-breaking spaces; every acronym defined at first use; `\code{}` for file, key and module names.
- Citations: check that the cited source actually supports the sentence before adding it (CLAUDE.md); prefer the
  original paper or the POG page over a secondary source.

## Evidence standard
The text must convince a skeptical third-party expert.
- Exact statements (a pure polarized sample, an identity, closure of a method on its own templates) are verified to the
  precision of the test, with enough statistics that the test's precision is well below the measurement's; a residual
  at 2–3σ is investigated until explained or fixed, never reported as "within 3σ".
- Closure and validation tests use samples independent of the templates and report the pull distribution over all
  parameters (mean, width, χ² probability), not only the largest pull.
- Every claimed precision is compared with a no-information control (the same procedure on inputs with the information
  removed), which must give no constraint; a finite precision there is a bug.
- Plots that test an assumption (residuals, closure, linearity) are read, and the text states what they show; a
  structure in them is a finding.
- Every quoted precision includes the statistical uncertainty of the simulation it relies on (templates, response) and
  states which part scales with the luminosity: the template term does not.
- A shift under a model variation is interpreted as physics only after its MC uncertainty is validated. The test is a null
  test: the same procedure with the nominal model and other random seeds, whose shifts must be compatible with zero.
- When one quantity is quoted in several configurations (luminosity, templates, free parameters, level), each quotation
  names its configuration, and one table reconciles them.
- Statements that are inferences are marked as such, with what test would settle them.
