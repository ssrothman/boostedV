---
name: cms-plotting
description: Use BEFORE writing any plot, chart, graph, histogram, ratio plot, stack, 2D map or other data visualization in this repository (matplotlib, mplhep, hist, coffea outputs; also images for slides, notes or the AN). CMS style via mplhep, CMS labels (Simulation / Work in progress / Preliminary, lumi, sqrt(s)), the process registry (fixed stack order and colours per grouping), default ratio pads, and uncertainty propagation through normalisation and ratios. Replaces the generic dataviz skill.
---

# CMS plotting

Python + **mplhep with the CMS style**, always. Before writing a script, check `analysis/plot.py --help` and
`bvana/plotting.py` (`plot1d`, `plot2d`); both already follow these rules. New code uses the helpers in
`cmsplot/` (this folder, installed as package `cmsplot` by `pip install --no-deps -e .` at the repo root).

## Helpers (`import cmsplot`)
| Call | Does |
|---|---|
| `style()` | `hep.style.use('CMS')`, call before plotting |
| `label(ax, data=False, lumi=None, com=13.6, text='Work in progress')` | `hep.cms.label`; `data=False` adds "Simulation"; lumi in fb⁻¹ |
| `figure(ratio=True)` | `(fig, ax, rax)`, 3:1 main/ratio pads sharing x |
| `legend(ax, top=None)` | after `label`: legend upper right, below the CMS label if they collide, y headroom so neither covers data (`top`: highest y to keep clear) |
| `figureLabel(fig, topRowAxes, ...)` | grids: one CMS label above the whole grid (label()'s keywords) |
| `figureLegend(fig, ax, ncol, y)` | grids: one legend below all panels; each panel then gets `legend(panel, handles=[], title=name)` |
| `transform(h, area=False, width='none'\|'linear'\|'log', total=None)` | unit-area and/or per-bin-width histogram with propagated variances (area keeps the bin–total correlation) |
| `ratio(num, den, mode)` | `(values, errors)`; mode `uncorrelated` \| `split` \| `subset` (below) |
| `Registry().group(samples, grouping)` | `{key: hist}` → `[Process(name, label, color, signal, hist)]`, bottom of the stack first; key = sample or `(sample, tag)` |
| `Registry().assign(key, grouping)`, `order`, `describe` | process of one key; process names bottom→top; `(label, color, signal)` |
| `stack(ax, procs, area, width)` | filled stack plus a hatched total "Stat. unc." band; returns the transformed total |
| `signalOverBackground(rax, procs)` | each signal process / Σ background on the ratio pad |
| `band(ax, edges, center, err)`, `ratioPoints`, `ratioLimits` | MC band (e.g. around 1), ratio points, pad y-range |
| `save(fig, base)` | writes `base.pdf` and `base.png`, closes the figure |

Tests: `python3 -m unittest discover -s .claude/skills/cms-plotting/tests` (dev env).

## Rules
1. **Label** every pad-0 with `cmsplot.label`. Default text "Work in progress"; "Preliminary" or other text only when
   the user asks for it. Use `data=True` only if real data is drawn. Give the lumi when MC is normalised to σ×L; √s = 13.6 TeV.
2. **Processes**: stacks of xsec-weighted samples always go through `Registry.group` with a grouping from
   `cmsplot/processes.yaml`. Never hand-pick their colours or order. Each grouping fixes the order (ascending
   settled-selection yield: lowest at the bottom, 'Other' in gray below everything) and ≤ 10 Petroff-10 colours,
   unique within the grouping. Different groupings (e.g. `default` with all ZH vs `higgsSplit`) are expected.
   If a sample is unmatched, or a plot needs a new split, add a process or grouping to the yaml. Keep the yield
   order and each process's default colour, fold the tail into `other` past 10, and rerun the tests. Do not
   bypass the registry. **Whenever a plot splits samples in a way the registry cannot express** (e.g. by jet
   truth), extend the registry first rather than grouping in the script: add a tag (keys `(sample, tag)`, as the
   `bosonJet`/`otherJet` processes do) or a new matching field with its unit test.
3. **Ratio pad** whenever > 1 curve, unless the user says otherwise:
   overlays → ratio to the first (reference) curve, `uncorrelated`;
   MC stack → `signalOverBackground` (one line per signal process);
   data + MC → data/MC: `split` (data errors on the points) plus `band(rax, edges, 1, σ_MC/MC)`, or `hep.comp.data_model`.
   Draw a line at 1 for ratios; label the pad ("Data / MC", "S / B", "Ratio to X").
4. **Uncertainties on everything**, propagated through every operation and into the ratio pad:
   - Store `hist` with Weight storage (`storage='weight'`). `transform` refuses to guess variances.
   - Normalise with `transform`/`stack(area=True)`. Never use `sqrt(N)/S` or mplhep `density=True`, which ignore
     the error of the total. A stack is normalised by its common total.
   - Ratio mode follows the correlation: independent → `uncorrelated`; numerator ⊂ denominator (efficiency,
     pass fraction) → `subset`; data/MC → `split` plus the MC band. Never draw the same uncertainty twice.
   - Data points: Poisson errors (`histplot(..., w2method='poisson')`).
   - Any other operation: propagate to first order including correlations (or with toy replicas). Put nontrivial
     propagation in `cmsplot` (or another backend) with a unit test against toys, not in the plotting script, which
     needs no test of its own.
5. **2D maps** need no error bars (a relative-uncertainty map only on request). Use a sequential colormap
   (`viridis`), `LogNorm` when the values span decades, and for signed values a diverging `RdBu_r` with
   `TwoSlopeNorm(0)`. Always add a colorbar with a label.
6. **CMS conventions**: axis labels read `quantity [unit]` (e.g. `$p_{T}$ [GeV]`). The y-label states the
   normalisation ("Events / bin", "Fraction / GeV", "1/N dN/dln x"). No titles: put the selection as text inside
   the axes. The legend sits inside the axes without covering data (`hep.yscale_legend(ax)` or more y headroom).
   Tick labels only on the bottom pad. `label` moves "CMS …" inside the frame when it would collide with the
   lumi text; `legend` then places the legend and the headroom. Grids of panels: one CMS label above the whole grid (`figureLabel`),
   `figureLegend` below, panel names as handle-free legend titles, a ratio sub-pad per panel.
7. **Save** PDF and PNG (`cmsplot.save`), always under `plots/<name>/` at the repo root (git-ignored), never in the
   source tree: images are not committed (`.gitignore` ignores them repo-wide). AN figures: the AN's figures directory
   (CLAUDE.md, *Current study*; `anPaths.FIGURES` in the AN directory, found by the AN through `\graphicspath`).

## General visualization rules (kept from dataviz)
- Choose the form by the job: distribution → histogram; shape comparison → area-normalised overlay plus ratio;
  composition → stack; a single number → text or a table, not a chart. If the story is one curve, highlight it
  and gray the rest.
- Colour follows the entity, never its rank or position. Never generate or cycle an 11th colour: fold the tail
  into "Other" or split into small multiples. Categorical colours come from Petroff 6/8/10 (CVD-constrained;
  Petroff, arXiv:2107.02270). The CMS style cycles Petroff 6.
- One y-scale per pad; never twin y-axes.
- A legend for ≥ 2 series. No value printed on every bin. Text in black, not in series colours. Thin lines, a
  recessive grid or none.
- **Look at the result** before reporting: Read the PNG and check label and legend collisions, clipped or empty
  ratio pads, unreadable ticks, and a missing CMS label or errors.
