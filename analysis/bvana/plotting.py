"""Plotting of Processor outputs (hists[hist][region][sample]) with mplhep, CMS Simulation Work in progress style.

reduce() slices and projects by axis name; plot1d() overlays or stacks 1D histograms with a ratio panel (cmsplot does
the uncertainty propagation and the stack band); plot2d() draws one 2D histogram. Normalisations: 'none', 'area' (unit integral over the visible bins);
bin-width division: 'none', 'linear' (per unit x) or 'log' (per unit ln x, e.g. dSigma/dln(dR)).
"""
import os

import hist
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import cmsplot  # noqa: E402
import mplhep as hep  # noqa: E402
import numpy as np  # noqa: E402

REGISTRY = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'processes.yaml')    # for cmsplot.Registry


def parseSlice(text):
    """'axis=lo:hi' (either bound may be empty) -> (axis, lo, hi)."""
    name, rng = text.split('=', 1)
    lo, hi = rng.split(':', 1)
    return name, (float(lo) if lo else None), (float(hi) if hi else None)


def reduce(h, slices=(), project=None):
    """Sum over [lo, hi) of each sliced axis (bin edges must match), then keep only the `project` axes (in order)."""
    idx = {}
    for name, lo, hi in slices:
        ax = h.axes[name]
        for v in (lo, hi):
            if v is not None and not np.any(np.isclose(ax.edges, v)):
                raise ValueError('slice %s: %g is not a bin edge of %s' % (name, v, list(ax.edges)))
        idx[name] = slice(hist.loc(lo) if lo is not None else None, hist.loc(hi) if hi is not None else None, sum)
    if idx:
        h = h[idx]
    if project:
        h = h.project(*project)
    return h


def group(curves, specs):
    """specs: 'NAME=PREFIX[,PREFIX...]' strings; the curves whose legend starts with any PREFIX are summed into NAME
    (others kept)."""
    out = dict(curves)
    for spec in specs:
        name, prefixes = spec.split('=', 1)
        members = [k for k in out if k.startswith(tuple(prefixes.split(',')))]
        if not members:
            raise ValueError('group %s: no curve starts with %r' % (name, prefixes))
        total = sum((out[k] for k in members[1:]), out[members[0]].copy())
        out = {(name if k == members[0] else k): (total if k == members[0] else v)
               for k, v in out.items() if k not in members[1:]}
    return out


def values(h, norm='none', width='none'):
    """(values, errors) of a 1D histogram after the requested normalisation and bin-width division (errors propagated
    by cmsplot.transform); a histogram with zero integral is not normalised."""
    if norm not in ('none', 'area'):
        raise ValueError('norm must be none or area')
    t = cmsplot.transform(h, area=norm == 'area' and h.values().sum() != 0, width=width)
    return t.values(), np.sqrt(t.variances())


RATIO_MAXERR = cmsplot.RATIO_MAXERR
ratioLimits = cmsplot.ratioLimits


def label(ax, lumi=None, fontsize=None):
    cmsplot.label(ax, lumi=lumi, fontsize=fontsize)


def colorCycle(n):
    """The CMS style's 6 colours, or Petroff's 10 (the CMS recommendation beyond 6)."""
    style = plt.style.library['petroff10'] if n > 6 else plt.rcParams
    return style['axes.prop_cycle'].by_key()['color']


def plot1d(hists, norm='none', width='none', stack=False, ratio='auto', logx=False, logy=False, xlabel=None,
           ylabel=None, lumi=None, ratioSum=None, ylimRel=None, colors=None, signals=()):
    """hists: {legend: 1D Hist}, all with the same binning and statistically independent; colors: one per curve
    (default: the style cycle); signals: the legends that are signal.

    ratio: the legend of the denominator; 'auto': the first curve for overlays, each signal over the sum of the
    backgrounds for a stack with signals (no pad for a stack without), None or False: no pad. Errors in quadrature.
    The stack is normalised by its common total and carries the total stat. uncertainty band.
    ylimRel: (lo, hi) of the main-panel y axis as multiples of the largest bin of the (stacked) total.
    ratioSum: (label, legends); the ratio panel shows (D + X) / D for each remaining curve X and for their sum, with D
    the sum of those legends; it needs norm 'none' and excludes `ratio`."""
    cmsplot.style()
    names = list(hists)
    if ratioSum is not None and (ratio not in ('auto', None, False) or norm != 'none'):
        raise ValueError('ratioSum needs norm none and no ratio')
    if ratioSum is not None:
        pad = 'sum'
    elif ratio == 'auto':
        hasSB = any(n in signals for n in names) and any(n not in signals for n in names)
        pad = ('sb' if hasSB else None) if stack else ('curve' if len(names) > 1 else None)
        ratio = names[0] if pad == 'curve' else None
    else:
        pad = 'curve' if ratio else None
    colors = list(colors) if colors is not None else colorCycle(len(names))
    colorOf = {n: colors[k % len(colors)] for k, n in enumerate(names)}
    fig, ax, rax = cmsplot.figure(ratio=pad is not None)
    first = hists[names[0]]
    edges = first.axes[0].edges
    vals = {n: values(hists[n], norm, width) for n in names}
    procs = [cmsplot.Process(n, n, colorOf[n], n in signals, hists[n]) for n in names]
    if stack:
        total = cmsplot.stack(ax, procs, area=norm == 'area', width=width)
    else:
        for n in names:
            hep.histplot(vals[n][0], edges, yerr=vals[n][1], label=n, ax=ax, color=colorOf[n])
    r = []
    if pad == 'sum':
        rlabel, denNames = ratioSum
        den = sum((hists[n] for n in denNames[1:]), hists[denNames[0]].copy())
        rest = [n for n in names if n not in denNames]
        lines = [(n, hists[n], colorOf[n]) for n in rest]
        if len(rest) > 1:
            lines.append(('all', sum((hists[n] for n in rest[1:]), hists[rest[0]].copy()), 'black'))
        # (D + X) / D = 1 + X / D with X independent of D
        for n, h, c in lines:
            x, err = cmsplot.ratio(h, den)
            hep.histplot(1 + x, edges, yerr=err, ax=rax, color=c)
            r.append((1 + x, err))
        rax.set_ylabel('(%s + X) / %s' % (rlabel, rlabel))
    elif pad == 'sb':
        cmsplot.signalOverBackground(rax, procs)
    elif pad == 'curve':
        # stacked curves share one normalisation, which cancels in their ratio
        curve = (lambda n: hists[n]) if stack else (lambda n: cmsplot.weighted(vals[n][0], vals[n][1] ** 2, first.axes[0]))
        for n in names:
            if n == ratio:
                continue
            r.append(cmsplot.ratio(curve(n), curve(ratio)))
            hep.histplot(r[-1][0], edges, yerr=r[-1][1], ax=rax, label=n, color=colorOf[n])
        rax.set_ylabel('ratio to %s' % ratio)
    if r:
        rax.axhline(1, color='gray', lw=1)
        rax.set_ylim(*ratioLimits(r))
    (rax if rax is not None else ax).set_xlabel(xlabel or first.axes[0].label)
    ax.set_ylabel(ylabel or defaultYLabel(norm, width))
    if ylimRel is not None:
        top = total.values().max() if stack else max(vals[n][0].max() for n in names)
        ax.set_ylim(ylimRel[0] * top, ylimRel[1] * top)
    for a in (ax, rax):
        if a is not None and logx:
            a.set_xscale('log')
    if logy:
        ax.set_yscale('log')
    label(ax, lumi)
    if ylimRel is None:
        cmsplot.legend(ax)
    else:
        ax.legend(loc='upper right')
    return fig


def plot2d(h, norm='none', logz=False, lumi=None):
    cmsplot.style()
    fig, ax = plt.subplots()
    v = h.values()
    if norm == 'area' and v.sum():
        v = v / v.sum()
    x, y = h.axes[0].edges, h.axes[1].edges
    mesh = ax.pcolormesh(x, y, v.T, norm=matplotlib.colors.LogNorm() if logz else None)
    fig.colorbar(mesh, ax=ax)
    ax.set_xlabel(h.axes[0].label)
    ax.set_ylabel(h.axes[1].label)
    if x[0] > 0 and np.allclose(np.diff(np.log(x)), np.diff(np.log(x))[0]) and not np.allclose(np.diff(x), np.diff(x)[0]):
        ax.set_xscale('log')
    label(ax, lumi, fontsize=16)
    return fig


def defaultYLabel(norm, width):
    base = 'fraction' if norm == 'area' else 'weighted entries'
    return base + {'none': '', 'linear': ' / bin width', 'log': r' / $\Delta\ln x$'}[width]
