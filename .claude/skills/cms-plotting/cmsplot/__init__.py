"""CMS-style histogram plotting with mplhep: uncertainty-propagating transforms and ratios, the process registry
(processes.yaml: groupings with a fixed stack order and colours) and stacks with a total stat. uncertainty band.

Transformed histograms stay 1D `hist.Hist` with Weight storage, so mplhep's histplot and comp functions take them.
"""
import os
from collections import namedtuple

import hist
import matplotlib
import matplotlib.pyplot as plt
import mplhep as hep
import numpy as np
import yaml
from mplhep import comp

COM = 13.6
TEXT = 'Work in progress'
REGISTRY = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'processes.yaml')
OTHER = 'Other'
OTHER_COLOR = '#bbbbbb'          # neutral gray, outside the Petroff 10 set
MAX_COLORS = 10                  # Petroff 10, the largest CMS-recommended set
BAND = dict(hatch='////', facecolor='none', edgecolor='#555555', linewidth=0)


def style():
    hep.style.use('CMS')


def label(ax, data=False, lumi=None, com=COM, text=TEXT, **kw):
    """CMS label: 'CMS [Simulation] <text>' left, '<lumi> fb^-1 (<com> TeV)' right, above the frame; without an
    explicit loc, the left part moves inside the frame (loc 2) when it would overlap the right part."""
    args = dict(data=data, lumi=lumi, com=com, ax=ax, **kw)
    if 'loc' in kw:
        return hep.cms.label(text, **args)
    t = hep.cms.label(text, loc=0, **args)
    r = ax.figure.canvas.get_renderer()
    right = t[2]
    if right is not None and any(x is not None and x.get_window_extent(r).overlaps(right.get_window_extent(r))
                                 for x in t[:2]):
        for x in t:
            if x is not None:
                x.remove()
        t = hep.cms.label(text, loc=2, **args)
    ax._cmsLabel = [x for x in t if x is not None]
    return t


def legend(ax, gap=0.03, **kw):
    """Legend in the upper right, moved below the CMS label when they overlap, then y headroom so that no data
    reaches the band they occupy. Call after label() and after the y scale and lower limit are set."""
    if len(ax.get_legend_handles_labels()[0]) > 5:
        kw = dict(dict(ncol=2, fontsize='small'), **kw)
    leg = ax.legend(loc='upper right', **kw)
    r = ax.figure.canvas.get_renderer()
    toAxes = ax.transAxes.inverted()
    texts = [t for t in getattr(ax, '_cmsLabel', []) if toAxes.transform(t.get_window_extent(r))[0, 1] < 1]
    if any(leg.get_window_extent(r).overlaps(t.get_window_extent(r)) for t in texts):
        below = min(toAxes.transform(t.get_window_extent(r))[0, 1] for t in texts)
        leg.remove()
        leg = ax.legend(loc='upper right', bbox_to_anchor=(1, below - gap), **kw)
    bottom = min([toAxes.transform(leg.get_window_extent(r))[0, 1]]
                 + [toAxes.transform(t.get_window_extent(r))[0, 1] for t in texts]) - gap
    log = ax.get_yscale() == 'log'
    f = np.log10 if log else (lambda x: x)
    lo, top = ax.get_ylim()[0], ax.dataLim.y1
    if bottom > 0 and top > lo:
        hi = f(lo) + (f(top) - f(lo)) / bottom
        ax.set_ylim(lo, 10 ** hi if log else hi)
    return leg


def figure(ratio=True, **kw):
    """(fig, ax, rax): main pad over a 3:1 ratio pad sharing x; rax is None without ratio."""
    if not ratio:
        fig, ax = plt.subplots(**kw)
        return fig, ax, None
    fig, (ax, rax) = plt.subplots(2, 1, sharex=True, gridspec_kw={'height_ratios': [3, 1], 'hspace': 0.05}, **kw)
    return fig, ax, rax


def save(fig, base, exts=('pdf', 'png')):
    for ext in exts:
        fig.savefig('%s.%s' % (base, ext), bbox_inches='tight')
    plt.close(fig)


def weighted(values, variances, axis):
    h = hist.Hist(axis, storage=hist.storage.Weight())
    h.view()['value'] = values
    h.view()['variance'] = variances
    return h


def _vv(h):
    if h.ndim != 1:
        raise ValueError('1D histograms only; project first')
    var = h.variances()
    if var is None:
        raise ValueError('histogram has no variances (weighted fill into Double storage); use Weight storage')
    return h.values(), var


def widths(edges, width):
    if width == 'none':
        return np.ones(len(edges) - 1)
    if width == 'linear':
        return np.diff(edges)
    if width == 'log':
        return np.diff(np.log(edges))
    raise ValueError("width must be 'none', 'linear' or 'log'")


def transform(h, area=False, width='none', total=None):
    """h scaled to unit area over the visible bins (area) and divided by the bin width ('linear': per unit x, 'log':
    per unit ln x), with propagated variances.

    The area normalisation keeps the correlation of each bin with the total it is divided by:
    var(v_i/S) = [(S - v_i)^2 var_i + v_i^2 (V - var_i)] / S^4, S = sum v, V = sum var.
    total: (S, V) of a larger independent-entry sum containing h (e.g. a stack total) to normalise by instead."""
    v, var = _vv(h)
    if area:
        S, V = (v.sum(), var.sum()) if total is None else total
        if S == 0:
            raise ValueError('cannot normalise a histogram with zero integral')
        var = ((S - v) ** 2 * var + v ** 2 * (V - var)) / S ** 4
        v = v / S
    d = widths(h.axes[0].edges, width)
    return weighted(v / d, var / d ** 2, h.axes[0])


def ratio(num, den, mode='uncorrelated'):
    """(values, errors) of num/den per bin; nan where den is 0.

    'uncorrelated': independent num and den, errors in quadrature (mplhep comp).
    'split': num errors only; draw the den relative error as a band at 1 (data/MC convention; see band()).
    'subset': num is a subset of den's entries (pass fraction, efficiency):
    var = [(D - A)^2 var_A + A^2 (var_D - var_A)] / D^4."""
    if mode in ('uncorrelated', 'split'):
        with np.errstate(divide='ignore', invalid='ignore'):
            r, lo, hi = comp.get_ratio(num, den, 'sqrt', mode)
        return r, (lo + hi) / 2
    if mode != 'subset':
        raise ValueError("mode must be 'uncorrelated', 'split' or 'subset'")
    a, va = _vv(num)
    d, vd = _vv(den)
    with np.errstate(divide='ignore', invalid='ignore'):
        r = np.where(d != 0, a / d, np.nan)
        e = np.sqrt(np.where(d != 0, ((d - a) ** 2 * va + a ** 2 * (vd - va)) / d ** 4, np.nan))
    return r, e


def ratioPoints(rax, r, e, edges, **kw):
    """Ratio points with errors on the ratio pad (an errorbar histplot)."""
    return hep.histplot(r, edges, yerr=e, histtype='errorbar', ax=rax, **kw)


def band(ax, edges, center, err, label=None):
    """Hatched band center +- err (e.g. the stack stat. uncertainty, or err/den around 1 on the ratio pad)."""
    lo, hi = np.append(center - err, 0), np.append(center + err, 0)
    return ax.fill_between(edges, lo, hi, step='post', label=label, **BAND)


RATIO_MAXERR = 0.2


def ratioLimits(points):
    """Ratio-pad y range from [(ratio, error)] arrays: the points with error < RATIO_MAXERR (all finite points if
    none), and 1, padded by 10%; less precise points may leave the pad."""
    r = np.concatenate([x for x, _ in points]) if points else np.array([])
    e = np.concatenate([x for _, x in points]) if points else np.array([])
    ok = np.isfinite(r) & np.isfinite(e)
    use = r[ok & (e < RATIO_MAXERR)]
    if not len(use):
        use = r[ok]
    if not len(use):
        return 0.0, 2.0
    lo, hi = min(use.min(), 1.0), max(use.max(), 1.0)
    pad = 0.1 * max(hi - lo, 0.02)
    return lo - pad, hi + pad


Process = namedtuple('Process', 'name label color signal hist')


class Registry:
    """processes.yaml: `processes` (label, color, signal, sample-name prefixes) and `groupings` (stack order bottom->top,
    optional `other` folded into a gray 'Other' at the bottom, optional per-grouping `colors` overrides)."""

    def __init__(self, path=REGISTRY):
        with open(path) as f:
            cfg = yaml.safe_load(f)
        self.processes = cfg['processes']
        self.groupings = cfg['groupings']
        for name in self.groupings:
            self._check(name)

    def _check(self, name):
        g = self.groupings[name]
        members = list(g['order']) + list(g.get('other', []))
        unknown = [p for p in members if p not in self.processes]
        if unknown:
            raise ValueError('grouping %s: unknown processes %s' % (name, unknown))
        if len(set(members)) != len(members):
            raise ValueError('grouping %s: a process is listed twice' % name)
        if any(self.processes[p].get('signal') for p in g.get('other', [])):
            raise ValueError('grouping %s: a signal process cannot be folded into Other' % name)
        colors = [self.color(name, p) for p in g['order']]
        if len(colors) > MAX_COLORS:
            raise ValueError('grouping %s: %d coloured processes; at most %d, fold the rest into other'
                             % (name, len(colors), MAX_COLORS))
        if len({c.lower() for c in colors + [OTHER_COLOR]}) != len(colors) + 1:
            raise ValueError('grouping %s: colours are not unique' % name)

    def color(self, grouping, process):
        return self.groupings[grouping].get('colors', {}).get(process, self.processes[process]['color'])

    def _match(self, sample, members):
        hits = [p for p in members if sample.startswith(tuple(self.processes[p]['samples']))]
        if len(hits) != 1:
            raise ValueError('sample %s matches %s of the grouping (needs exactly one)' % (sample, hits or 'none'))
        return hits[0]

    def group(self, samples, grouping='default'):
        """{sample name: hist} -> [Process], bottom of the stack first; processes without samples are left out."""
        g = self.groupings[grouping]
        other = list(g.get('other', []))
        sums = {}
        for s, h in samples.items():
            p = self._match(s, list(g['order']) + other)
            key = OTHER if p in other else p
            sums[key] = h.copy() if key not in sums else sums[key] + h
        out = []
        if OTHER in sums:
            out.append(Process(OTHER, OTHER, OTHER_COLOR, False, sums[OTHER]))
        for p in g['order']:
            if p in sums:
                d = self.processes[p]
                out.append(Process(p, d['label'], self.color(grouping, p), bool(d.get('signal')), sums[p]))
        return out


def stack(ax, procs, area=False, width='none'):
    """Filled stack of [Process] (bottom first) with the hatched total stat. band; returns the transformed total.
    With area, every component and the total are divided by the common total."""
    total = sum((p.hist for p in procs[1:]), procs[0].hist.copy())
    tv, tvar = _vv(total)
    norm = (tv.sum(), tvar.sum())
    comps = [transform(p.hist, area, width, total=norm) for p in procs]
    edges = total.axes[0].edges
    hep.histplot([c.values() for c in comps], edges, stack=True, histtype='fill', label=[p.label for p in procs],
                 color=[p.color for p in procs], ax=ax)
    t = transform(total, area, width)
    band(ax, edges, t.values(), np.sqrt(t.variances()), label='Stat. unc.')
    return t


def signalOverBackground(rax, procs):
    """Ratio pad of each signal process over the sum of the background ones (independent samples); returns the
    [(ratio, error)] drawn."""
    bkg = [p.hist for p in procs if not p.signal]
    if not bkg:
        raise ValueError('no background process')
    B = sum(bkg[1:], bkg[0].copy())
    edges, drawn = B.axes[0].edges, []
    for p in procs:
        if p.signal:
            r, e = ratio(p.hist, B)
            ratioPoints(rax, r, e, edges, color=p.color, label=p.label)
            drawn.append((r, e))
    rax.set_ylabel('S / B')
    return drawn
