# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

boostedV: energy correlators of boosted hadronic bosons in CMS Run 3. The earlier studies used jets recoiling against a
Z→ℓℓ boson; the current one measures the spin-density matrix of the hadronic W in semileptonic tt̄ (*Current study*).
A CMSSW workflow (`simulation/`) writes a custom NANO with energy-correlator tables, the columnar analysis `bvana`
(`analysis/`) reads it, generator-level studies (`analysis/studies/vpol/`) produce their own samples, and the results go
into an analysis note (`notes/`). Layout: `README.md`. Our work list: `TODO.md`; questions for
POGs and open decisions: `OPEN_QUESTIONS.md`.

### Current study
Every pointer to the current study is in this table; skills and READMEs refer to these roles, not to the names. When
the study changes, update the table and the code pointers below it.
| Role | Now |
|---|---|
| study status file (steps, conventions, scope) | `Vpol_tt_semi.md` (plan `planning/Vpol_tt_semi_plan.md`, questions for the user `Vpol_tt_semi_QUESTIONS.md`) |
| analysis note (directory, main file) | `notes/Vpol_tt_semi_AN/`, `Vpol_tt_semi_AN.tex` |
| AN figures (git-ignored) | `plots/Vpol_tt_semi_AN/figures/` |
| base production configuration and its derived configs | `simulation/configs/Vpol_tt_semi_<step>.yaml` (the ZX_careful ones are `ZX_test.yaml` → `ZX_careful_<step>.yaml`) |
| sample manifests | `simulation/production/samples_Vpol_tt_semi_<step>.yaml` |
| settled analysis configuration | none yet (ZX_careful: `analysis/configs/ZX_careful_step7.yaml`) |
| journals | `Vpol_tt_semi_JOURNAL.md` (the study), `simulation/JOURNAL.md` (productions, CMSSW), `simulation/EECs/JOURNAL.md`, `analysis/SENSITIVITY_JOURNAL.md` (ZX_test-era sensitivity) |

Code pointers to the same: `notes/Vpol_tt_semi_AN/anPaths.py` (`FIGURES`), `\graphicspath` in the AN preamble, the
figures comment in the root `.gitignore`, the step chains in `simulation/generate.py` (ZX_careful only so far), and the
`an-writing` skill's description. The previous studies are Vpol (`Vpol.md`, `notes/Vpol_AN/`, frozen) and ZX_careful
(`ZX_careful.md`, `notes/ZX_careful_AN/`). Study-specific code (step
studies, `make_step*.py`) keeps its names.

### Environments
| Environment | Setup | For |
|---|---|---|
| mambaforge `dev` | `source /uscms/home/srothman/nobackup/mambaforge/bin/activate dev` | `bvana`, `cmsplot`, analysis and plotting scripts and tests, `correction summary` |
| cmsenv | `cd /uscms_data/d3/srothman/eecdev/CMSSW_15_0_22/src && eval $(scramv1 runtime -sh)` | scram, cmsRun, `test_analysisConfig`, `edmProvDump`; with `source /cvmfs/cms.cern.ch/common/crab-setup.sh` after it: `status.py`, `merge.py`, crab |
| coffea container | `/cvmfs/unpacked.cern.ch/registry.hub.docker.com/coffeateam/coffea-almalinux9:2026.11.0-py3.13` (`IMAGE` in `analysis/condor.py`) | every analysis condor job (`condor.py`, `run.py --backend condor`, the AN's `submit_an.py`, `submit_ttreco.py`) |
| LCG view | `source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh` | generator jobs (`analysis/studies/vpol/gen/`: vpolgen, vpolhepmc, `submit_templates.py`); `notes/ZX_careful_AN/make_step4_results.py` |
| system `python3` | none | the hooks, `test_generate`, `literature/tools/` |

Code that runs on condor must work in an environment shipped on cvmfs (normally the coffea container, else an LCG view):
the dev env lives in `~/nobackup` and is not on the workers. A script's docstring names its environment; when it does
not, add it.

Batch work (condor, CRAB) is split into several parallel short jobs (about 1–2 h each), never one long job, even for a
small test. Running jobs are checked against their expected time and CPU efficiency, not only for failures. A large
submission (including generator and AN jobs) is followed by a self-paced `/loop`, requests the minimum resources sized
from measured use, and its idle jobs get their requests lowered when that is what keeps them from matching
(cms-production skill, *Job sizing*).

EOS is read only through xrootd (`root://cmseos.fnal.gov//store/...`, `xrdfs`, `xrdcp`), never through the FUSE mount
`/eos/uscms` (a hook enforces it).

## Behavior

All claims should be backed up by clear evidence (tests, references, etc.). NEVER report guesses as fact. ALWAYS ask
clarifying questions when there is any doubt or ambiguity about the question or task. Only return to the user when you
are >= 95% certain that the answer, script, or similar is correct.

NEVER make high-level decisions without consultation.

A regenerated result that moves much more than its uncertainty, or than the change that caused it explains, is
investigated before it replaces the old one in the AN, a table or a reply: find the cause (a definition change, a bug,
a new sample) and say it where the number is quoted.

Every reply to a review (human or agent) is checked against the current AN text and code before it is written: each
number, label and claim in it must match what the AN and the code actually say and do.

A task is done only when every in-scope item that needs no decision from the user is finished: bugs are fixed or worked
around (never only documented), in-flight jobs are waited for and their results used. Return early only for a decision,
or for a finding that changes the direction or makes the remaining work moot.

Keep reports to the user focused on information that is not obvious. Text should value the reader's time. Prefer terse,
exact user-facing communications unless exposition is required to convey instructions to the user.

NON-NEGOTIABLE Before working in an area, load its skill (*Tooling*) and check that it still matches the repo.

## Development workflow

When code is added:

1. **Write the minimal program or edit** that achieves the goal.
2. **Add unit tests only for nontrivial behavior**: logic that is complex or easy to get wrong (a formula, an algorithm,
   a selection, a parser, error propagation).
   - Obvious behavior needs no test: a configuration value, a rename, a one-line wiring change, a straightforward call
     into tested code.
   - Simple ad-hoc scripts (plotting wrappers, one-off studies, table or report generators) need no tests. Nontrivial
     logic they need belongs in a backend module (e.g. `cmsplot`, `bvana`), and that is what gets tested.
3. **Carefully review the written code** (including the unit tests!) WITHOUT running it for logical correctness,
   efficiency, and bugs.
4. **Run the code and the tests that could plausibly fail** because of the change, and validate the behavior. Run a
   pre-existing test only if the change could plausibly break it; do not rerun the full suite for a minor or
   configuration-only change.
5. **IF THERE ARE ANY BUGS**: return to step one and loop
6. **Independent review**: every nontrivial work package (code and the results it produces) is reviewed by a fresh
   `reviewer` agent; AN drafts also get the `an-reader` pass. Each review is a file dialogue (an-writing skill,
   *Reviews*): the agent writes its findings to a review file in the style of `human-review-N.md`, I reply inline to
   each item as to a human review, the same agent reads the replies and follows up, and the pass ends only when the
   agent has marked every item resolved.
7. **Return to me only if**:
   - There are no known issues with the new code.
   - The only known issues relate to other pieces of the codebase that are not related to the task at hand.
   - We have agreed that the known issues are not breaking.
   - Any clarification is needed about the desired behavior, architecture, etc.
   - The edits have exposed any issues that we did not know about previously and that require new decisions.

ALWAYS consult documentation for unknown libraries and tools. 

BEFORE writing a new script, check if there already exists a script to achieve your goals.

When running a script, ALWAYS examine the expected inputs and outputs for the script, and any other clear documentation
for it.

A comment is a claim the compiler never checks, so write fewer and shorter. When you add or rewrite a comment, it says
one thing the code beneath it cannot: the reason for this choice over the obvious alternative, the invariant kept here,
the rule or spec implemented, or a trap for the next editor. One concise and focused sentence is the default. If the
comment is outgrowing the code it sits on, cut it; do not polish it. Drop what does not fit; do not move it to a commit
message or PR body. Four kinds of content stay out: what other functions, callers, or tests do; what the code used to
do, or why it changed; evidence (measurements, probe results, commands); and restatement of the code. If you catch
yourself arguing in a comment that a hazard is tolerable, stop: say in a line what in the code prevents it, and if
nothing prevents it, that is a code finding, handled as code. A wrong comment is repaired by deleting the false
sentence, not by writing a more careful one.

- Ensure that it is completely clear what the desired behavior should be. If it is unclear or ambiguous, ask additional
  questions.
- For large tasks write a clear plan and confer with the human about whether the plan is correct. The plan goes in
  `planning/<topic>_plan.md` (not in context) and is deleted once implemented; what is kept goes to the journal.
- Make only the SMALLEST change that achieves the clear objective. Do not touch any code that is not related to the task
  at hand.
- All new behavior should be documented.

## Research documentation

All claims should be backed by references either to literature or our own experiments/studies. All references to
literature should be double-checked to ensure that the cited article actually supports the cited claim. When possible a
variety of sources should be considered in order to determine the extent to which important claims are controversial.

Ideas and results should be documented clearly in human-readable markdown files. When investigating and planning work,
write down concise, summarized findings in a journal for an additional dual memory in the current working area. Make
sure this file has a table of contents so that it can be easily sliced with `grep` and remains token efficient despite
size. As work progresses, compact the log by making summaries of older work. The newest entries should be at the end so
that `tail` can be used effectively.

## Project memory

Durable project memory is for facts about this project that are expensive to rediscover: build quirks, tooling traps,
architectural decisions and the reasons behind them. Do not record general lessons about how to reason, verify, review,
or run agents—that is reasoning you should redo, not state you should carry. Before writing a memory, name what would
make it retirable; if nothing ever could, it is a belief rather than a fact and does not belong. Project memory that is
mostly about how to be an agent has stopped being about the project, and should be pruned rather than extended.

## Tooling

Skills in `.claude/skills/` (overview in `README.md`): `cmssw-dev`, `cms-production`, `cms-datasets`, `bvana-analysis`,
`cms-plotting`, `an-writing`, `pog-recommendations`, `literature`. Load the matching skill before working in its area.
`.claude/settings.json` turns off the generic `dataviz` skill, holds a read-only command allowlist, and runs two hooks:
`block_eos_fuse.py` denies any access to the EOS FUSE mount, and `allow_safe_workflow.py` approves the commands the
skills list as allowed without asking (dry runs, status, tests, ...), which prefix rules cannot express. A change to a
skill's permission list needs the same change in that hook and its test (`.claude/hooks/`). Sub-agent types in
`.claude/agents/`: `lit-extractor` and `lit-verifier` (literature skill), `reviewer` (independent review of a nontrivial
change and its results), `an-reader` (the AN read as a skeptical external expert, an-writing skill). When adding or
removing a skill, hook, agent or tool, update this list and the README's tooling table.

## Agent workflows

- Sub-agents may spawn further sub-agents. ALWAYS give sub-agents meaningful, concise names if able. Use Opus with high
  thinking for every sub-agent (planners, reviewers and implementers).
- The default name of the lead agent session for messaging is "team-lead", not "main". Never message "main" in
  multi-agent workflows unless an agent actually needs to message itself.
- In agent-to-agent communications, all agents will be referred to by their session name. If a session does not have a
  name, use its uuid.
- There is no need to respond or report when receiving a bare idle ping from a sub-agent.

## Git and commits

My github email address is simon.rothman@cern.ch. Use my github details when authoring commits.

NON-NEGOTIABLE If you make a commit, follow conventional commits and add a trailer: `Assisted-by:
<harness>:<model-string>`, where `<harness>` is the current agent harness (like ClaudeCode), and `<model-string>` is the
AI model and version descriptor string of the model that wrote the code (like `claude-<model>-<version>`). You don't
need to add a coauthored-by claude when you have this.

Prefix PR descriptions and comments on PRs with the line `:robot: AI text below :robot:` to indicate you are an agent
speaking on a user's behalf.

## Code review and testing

NON-NEGOTIABLE Tests that you do write shall always be provably non-vacuous and discriminating. Provide evidence of
these properties in your reports. A report leads with the verdict and carries evidence only for the claims its reader
must act on.

NON-NEGOTIABLE When reviewing code: verify findings adversarially. A single finding is not enough to conclude a fix is
correct—ensure the fix actually addresses the root cause and doesn't introduce new issues.

