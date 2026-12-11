# Plan: generalize the boostedV skills into plugins

Status (2026-12-07): phases 0-4 built locally in `/uscms_data/d3/srothman/simon-claude-marketplace` and
`/uscms_data/d3/srothman/simon-cmsplot` (not committed or pushed yet; boostedV untouched by the user's request, so phase 2's
boostedV integration and phases 5-7 wait for the in-flight boostedV work). Names changed in the build: `condor-jobs`
→ `general-kit:batch-jobs`; HEP tools in `cms-kit:hep-sources` (not general-kit); EOS hook opt-in via
`.claude/cms_kit.json`. Deleted once implemented; what is kept goes to a journal.

## Goal
Move what is not specific to boostedV out of `.claude/` into Claude Code plugins that other projects can install,
and leave boostedV with thin skills that add only its paths and procedures. Nothing changes in behaviour for
boostedV: every skill still triggers in the same situations and gives the same instructions.

## Target layout
One public GitHub repo `simon-claude-marketplace`, a plugin marketplace (`.claude-plugin/marketplace.json`) holding two
plugins:

```
<repo>/
  .claude-plugin/marketplace.json
  plugins/
    general-kit/                        generic
      .claude-plugin/plugin.json
      skills/  research, review-dialogue, technical-note, mutation-testing, condor-jobs, project-scaffold
      agents/  reviewer, skeptical-reader, source-extractor, source-verifier
      hooks/   hooks.json, safe_commands.py (engine; rules from the project)
      tools/   inspire.py, hepdata_fetch.py (CLI tools Claude runs; with their tests)
      templates/ CLAUDE.md skeleton with the project roles table, journal, questions file, plan
    cms-kit/                            CMS / LPC
      skills/  cms-plotting, cms-datasets, pog-recommendations, cms-grid-production, cmssw-dev
      hooks/   block_eos_fuse.py
```

`cmsplot` leaves the skill directory and becomes the pip package `simon-cmsplot` (own GitHub repo; import name stays
`cmsplot`), a git submodule of boostedV installed editable (`pip install --no-deps -e <submodule>`), as the CMSSW
packages are.

### Project configuration
Generic skills must not name boostedV paths. They read a **project roles** table in the project's CLAUDE.md
(generalizing *Current study*; its template is published in `general-kit/templates/`): journal(s), questions file, plan directory, review-file directory, plots directory,
figures directory, document main file, environments table, safe-command rules file, process registry file. A skill
that needs a role the table lacks says so and asks, instead of guessing.

## What moves where
| Source in boostedV | Destination | Stays in boostedV |
|---|---|---|
| an-writing *Reviews*; `reviewer.md` | `general-kit:review-dialogue` + generic `reviewer` agent (checklist from the project's skill of the area) | the physics-plausibility checklist |
| an-writing *Review cycles*, *Build*, *Numbers in the text*, *Structure*, *Pedagogy*, *Evidence standard*; `an-reader.md`; `anNumbers.py` | `general-kit:technical-note` + `skeptical-reader` agent; `anNumbers` as a template module | AN macros, `submit_an.py` staging, settled tables, step-update rules |
| literature skill, `lit-extractor`/`lit-verifier`, `literature/prompts/`, `literature/tools/` | `general-kit:research` (modes *survey* and *verified*), `source-extractor`/`source-verifier`, HEP sources as a reference file | `literature/` data (corpus, notes, reports, synthesis files) |
| cmssw-dev and bvana *Mutation checks* | `general-kit:mutation-testing` (Python `.pyc` trap, stale binaries, mtime) | scram-specific steps go to `cms-kit:cmssw-dev` |
| CLAUDE.md batch rules, cms-production *Job sizing* (generic part), LPC condor quirks | `general-kit:condor-jobs` (generic); LPC quirks to `cms-kit:cms-grid-production` | measured sizes for boostedV configs |
| CLAUDE.md *Behavior*, *Development workflow*, comments, tests, commits, *Research documentation*, *Project memory* | `~/.claude/CLAUDE.md` (user level) + `project-scaffold` templates | *Current study* table → project roles table; environments |
| `allow_safe_workflow.py` | engine in `general-kit/hooks`; boostedV keeps a rules file | the rules (scripts, flags, mirrors) |
| `block_eos_fuse.py` | `cms-kit/hooks` | — |
| cms-plotting | `cms-kit:cms-plotting`; `cmsplot` → own package | `processes.yaml` (the project's registry) |
| cms-datasets, pog-recommendations | `cms-kit` (paths to das cache, mirrors, questions file via roles) | — |
| cms-production | `cms-kit:cms-grid-production` (proxies, CRAB exit-code triage, CRAB→condor recovery, rucio, xrootd efficiency) | `submit.py`/`merge.py` procedure, manifests, registry rules |
| bvana-analysis | — | all |

## Phases
Each phase ends with its tests and a `reviewer` file-dialogue pass; boostedV keeps working after each phase.

0. **Verify plugin mechanics** (Claude Code docs, `claude-code-guide`), and record the answers here before building:
   skill and agent namespacing (`plugin:skill`), whether a project skill can extend or override a plugin skill,
   hooks with `${CLAUDE_PLUGIN_ROOT}` (seen in the official marketplace's `hookify`), whether one plugin can declare
   a dependency on another, install scopes and `enabledPlugins` in the project's `.claude/settings.json`, how a
   plugin update is picked up, and a local or git marketplace.
1. **Repo and skeleton:** marketplace, two empty plugins, installed for boostedV via project settings; check that
   they load.
2. **simon-cmsplot package:** own repo, `pyproject.toml` (distribution `simon-cmsplot`, import `cmsplot`, `processes.yaml`
   from `Registry(path)` or `$CMSPLOT_REGISTRY`, `Registry()` without either raises), tests moved, version tag; boostedV
   keeps `processes.yaml` in the repo and its callers pass the path (`analysis/plot.py:75`,
   `analysis/plotting/e2cPlots.py:37` at import time, and any `make_*.py`), since condor jobs do not inherit
   `$CMSPLOT_REGISTRY`; a submodule of boostedV
   installed editable, root `pyproject.toml` drops `cmsplot`; check `pip install` from the repo URL in a clean venv; `submit_an.py` (which now tars
   `.claude/skills/cms-plotting/cmsplot`) and the other condor tarballs ship the pinned copy. Check: unit tests,
   one AN figure regenerated bit-identical (`cmp` of the PNG or a pixel diff), one condor `submit_an.py` job.
3. **general-kit:** review-dialogue, technical-note, research, mutation-testing, condor-jobs, project-scaffold;
   agents; tools and their tests; safe-command engine with boostedV's rules file and the existing hook tests
   ported. boostedV skills shrink to their project part and reference the plugin skills.
4. **cms-kit:** the five skills and the EOS hook, with its tests.
5. **boostedV cleanup:** project roles table in CLAUDE.md; remove moved text from CLAUDE.md and the skills; update
   the *Tooling* section and README tooling table; `.claude/settings.json` enables the plugins and drops moved hooks.
6. **User-level CLAUDE.md** from the generic CLAUDE.md sections (shown to the user before writing it).
7. **Parity check:** for a fixed set of prompts (a plot, a production status, a literature question, an AN review
   item, a test-writing task), a fresh session loads the same instructions as before (the plugin skill plus the
   project skill); hook tests pass; a review pass over the whole change.

## Phase 0 results (Claude Code docs, code.claude.com/docs/en/plugins/*, read 2026-12-07)
- Layout: `.claude-plugin/marketplace.json` (`name`, `owner.name`, `plugins[{name, source: "./plugins/<p>"}]`); per
  plugin `.claude-plugin/plugin.json` (`name` required; `version`, `dependencies`); `skills/`, `agents/`,
  `hooks/hooks.json` at the plugin root. A plugin's own CLAUDE.md is not loaded. Check with
  `claude plugin validate <path> --strict`.
- Names: plugin skills and agents are namespaced (`general-kit:review-dialogue`, `general-kit:reviewer`); a project
  skill with the same bare name loads alongside without conflict.
- No include/extend mechanism between skills: project skills reference plugin skills by name; an agent can preload
  skills (`skills:` field), so the reviewer agents preload `general-kit:review-dialogue`.
- `cms-kit` declares `"dependencies": ["general-kit"]` (same marketplace; installed automatically).
- boostedV's `.claude/settings.json`: `extraKnownMarketplaces` (github source) and `enabledPlugins`
  (`general-kit@simon-claude-marketplace`). A plugin enabled only in project settings is not fetched: each clone
  runs `claude plugin install <p>@simon-claude-marketplace --scope project` once (in the README).
- Versions: `version` in plugin.json pins users until it changes; auto-update is off for third-party marketplaces;
  `claude plugin update`, then `/reload-plugins`. Tag releases with `claude plugin tag`.
- Hooks: `${CLAUDE_PLUGIN_ROOT}` (changes per version), `${CLAUDE_PLUGIN_DATA}` (persistent),
  `${CLAUDE_PROJECT_DIR}` (the safe-command engine reads the project's rules file from there). Plugin hooks merge with
  project hooks and run in parallel.
- Installed copies: `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`. Names must not start with `claude-`
  or `anthropic-`.

## Decisions (user, 2026-12-07)
1. Code: `cmsplot` → separate pip package `simon-cmsplot`, developed as a boostedV submodule; CLI tools only Claude
   runs stay in the plugin.
2. Two plugins, `general-kit` and `cms-kit`, in one marketplace repo `simon-claude-marketplace` on the user's GitHub.
3. Everything public.
4. A CLAUDE.md template with the project roles table is published in general-kit.
