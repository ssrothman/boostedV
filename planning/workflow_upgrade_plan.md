# Workflow upgrade (step 3 of `Vpol_tt_semi_step_5.md`): proposal

Status 2026-12-09: proposal, applied on `study/vpol-step5` except F (library, in iteration five); review in
`reviews/20261209-workflow-upgrade.md`. Drafts: `workflow_upgrade/user_CLAUDE.md` (for
`~/.claude/CLAUDE.md`), `workflow_upgrade/project_CLAUDE.md` (for boostedV). Evidence: `workflow_upgrade/
review_history.md`, `workflow_upgrade/code_reuse.md` (two audit agents; headline counts spot-checked).

## Contents
1. What the record shows
2. Diagnosis
3. Changes proposed
4. What changes where
5. Kept as it is
6. Decisions for the user
7. Order and cost

## 1. What the record shows
Round 4 of Vpol_tt_semi is the only round whose agent reviews exist as files: 8 passes, 123 items.
- **Where the mistakes are.** 61% of the items, and 25 of the 28 most severe, are conceptual (16%), statistical
  (34%) or implementation errors (11%). Text that disagrees with a regenerated number is 17%, presentation 17%. Test
  quality and rule violations together are 4%.
- **Recurring patterns:**
  - validations that could not fail by construction (6, of which 4 severe);
  - an uncertainty term left out or counted twice (7);
  - a 2–3σ deviation called consistent (7, after the rule against it);
  - a script re-deriving a selection or reference instead of using the shared one (5; the production-ρ reference
    error three times);
  - text left stale after a regeneration (≥ 9);
  - 11 replies of the lead that the reviewer had to correct.
- **Batch.** 281 AN condor submissions in six days: 168 succeeded, 9 failed, 104 were aborted. `make_intervals`
  alone took 194. One job crashed after 5.0 h on a macro-name check at the end and was rerun for 4.2 h. The CPU cost
  is small (about 100 h); the cost is the turnaround and the review cycles around each rerun. 20 quoted results
  changed because of a bug (the abstract's efficiency 0.64 → 0.50, the resolved precision 0.0050 → 0.0134).
- **Tests.** No recorded case in this study of a unit test catching a real bug before review; 8 bugs sat in code whose
  tests passed. About 75 mutants were written in one week. The study's own tests are 87% numerical; the trivial ones
  are older (`test_analysisConfig`, `planning/test_make_samples_table`).
- **Review cost.** 185 reviewer replies; 36% of the items needed a follow-up (conceptual items 50%). Five items that
  the reader pass had closed were reopened by later code passes.
- **Reuse.** The 50 `make_*.py` (9,170 lines) share little text but retype the same recipes with small differences
  that have become differences of method between tables: the debiased-precision recipe at 16 sites (different event
  splits, 20/30/40 replicas, template term in or out), the data covariance at 21 sites, three values of the W mass.
  `make_estimators.py` is imported by 14 scripts and has no tests. `make_top.py` rewrites tested `bvana` functions.
  Seven scripts (1,196 lines) feed nothing into the AN.
- **Documentation.** About 20 stale statements; 11 scripts missing from the table that the skill says to check before
  writing a new script; the study file's step table stops at round 3; 27 generated `.tex` files are never `\input`.
- **Human reviews.** Structure and forward references in every round, terse prose, items raised two and three times.

## 2. Diagnosis
| Complaint | Cause in the setup |
|---|---|
| mistakes pass the lead, caught at review | the workflow starts at "write the code"; nothing asks for the definition, the expected answer or a discriminating validation beforehand; the review is the first place they are asked for |
| batch jobs with bugged code | the only gate before a submission is a dry run, which shows that jobs start, not that the answer is right; 48 of 50 AN scripts have no fast mode |
| tests and mutants expensive, conceptual errors pass | tests and mutants check that code does what it was written to do; the errors were in what it was written to do, and in validations that could not fail |
| too conservative | "never make high-level decisions", "smallest change", "ask when in any doubt", "a step's update extends the step's appendix" apply to documents and layouts as they do to library code |
| rigid | study names and procedures were hard-wired in CLAUDE.md and the skills (the roles table of step 2 removes most of it) |
| documentation drift | the same fact is written in several places by hand; nothing checks them |
| reinventing | no rule or index sends a script to the library first; AN scripts are the library |

## 3. Changes proposed
**A. Right the first time** (user-level draft, *Work packages*).
1. *Method card* before code: definition, prediction, validation, reuse, cost.
2. *Design check* of the card by a fresh reviewer for a new method, observable or statistical procedure.
3. *Planted-defect rule*: a validation counts once it has been seen to fail on a defective input. This takes the
   place of mutation testing, at the level where the errors were.
4. *Known-answer run* before any batch submission. In boostedV: `vpolcommon.load` honours `VPOL_MAXEVENTS`, a wrapper
   `quick.py make_X.py ...` runs any AN script locally on a subsample into a scratch directory and stamps the code
   state, and `submit_an.py` refuses to submit without a stamp for the current code (`--skip-quick "<reason>"`
   overrides and is recorded).
5. *Read the result against the prediction*; 2–3σ is a surprise; sentences quoting regenerated numbers are reread. A
   tool `numdiff.py` lists the macros of `numbers_*.tex` that changed between two commits.

**B. Tests** (your decision of today): library numerics only, each against a known answer; no tests for
configuration, wiring, formatting or scripts; mutation checks only when a specific test is doubted.

**C. Reviews**: the file dialogue stays. A design check is added at the start; the substance pass comes before
scale-out; the reader pass runs after the substance passes are closed; nits are fixed and closed in the reply.

**D. Decisions and boldness**: reversible decisions are made and recorded, irreversible or expensive ones are asked
(the list is in the draft). Each round of the AN starts from a new outline derived from the objectives.

**E. Agility**: CLAUDE.md is split into how to work (user level) and project facts (roles, environments, resources).
The study file owns objectives and scope; the plan is revised during an iteration.

**F. Library first.** A package for the study's physics and statistics inside `bvana` (ten items in
`code_reuse.md` §3: `dataCov`, `projectedPrecision` with the split, replicas and template term as arguments,
`fitFixed`, `pullSummary`, the records loader with pooling, one constants module, `writeTable`, one condor job
writer), with known-answer tests. `make_estimators`' shared functions move there. The seven dead scripts and the
scripts superseded by others are deleted. Done as the first work package of iteration five, since that iteration
rewrites most scripts anyway.

**G. Documentation**: `tools/check_docs.py` as a git pre-commit hook: paths in backticks exist, section references
exist, every script is in its table, every generated `.tex` has a generator and is `\input`, docstrings name
environment, inputs and outputs. Script tables are generated from docstrings.

**H. Marketplace** (`general-kit` 0.8.0, on a branch for you to merge): the CLAUDE.md template follows the
user-level draft; `review-dialogue` (design check, order of passes, nits); `reviewer` agent (card and validation
evidence in place of test-evidence); `mutation-testing` (on demand); `batch-jobs` (known-answer run, pilot output
inspected); `technical-note` (outline per round, `numdiff.py`); `project-scaffold` (`check_docs.py` template).

**I. Rest of step 2** (blocked for me in this session, needs your go-ahead): remove the 22 superseded files (4
agents, 2 hooks and their tests, the skills `cms-datasets`, `cms-plotting` with the old `cmsplot` copy,
`pog-recommendations`, `literature`, and `literature/{tools,prompts,tests}`), unwire the old hooks in
`.claude/settings.json`, and replace CLAUDE.md.

## 4. What changes where
| File | Change |
|---|---|
| `~/.claude/CLAUDE.md` | new, from the draft |
| `CLAUDE.md` | replaced by the project draft (195 → about 75 lines) |
| `.claude/skills/{an-writing,bvana-analysis,cms-production,cmssw-dev}` | already thinned (commit `4e77b41`); an-writing gets the outline rule and `quick.py`; bvana-analysis the library map |
| `.claude/agents`, `.claude/hooks`, four skills, `literature/{tools,prompts,tests}` | removed (I) |
| `notes/Vpol_tt_semi_AN/{vpolcommon.py,submit_an.py}`, new `quick.py` | A.4 |
| `tools/check_docs.py`, `.githooks/pre-commit` | G |
| `analysis/bvana/` | F, in iteration five |
| marketplace | H |
| `README.md`, `analysis/README.md`, `Vpol_tt_semi.md` | drift items of `code_reuse.md` §5 fixed |

## 5. Kept as it is
Review file dialogues and the separate reviewer and reader agents; skills for reusable procedure; `/loop` job
monitoring and job sizing; journals; generated numbers; the evidence standard; Opus sub-agents; commit rules.

## 6. Decisions for the user
1. Approve A–H as a whole, or strike items.
2. Approve I (the removals and the CLAUDE.md replacement).
3. `submit_an.py` refusing without a quick-run stamp: enforce (proposed), or a rule only.
4. Marketplace changes on a branch for you to merge (proposed), or directly on its `main`.
5. The dev environment: `pip install --no-deps -e simon-cmsplot` is needed once after this branch is merged; until
   then the worktree runs with `PYTHONPATH`. I do it at the merge, or you do.

## 7. Order and cost
After approval: I, the two CLAUDE.md files, A.4 and G in boostedV (about half a day with a reviewer pass), H in the
marketplace, then the step-4 plan (literature survey, objectives, outline of the note, productions and budget) as the
next checkpoint. F is the first work package of that plan.
