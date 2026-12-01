#!/usr/bin/env python3
"""ZX_careful step 7 part C: DY E2C split into the class-pair terms JJ, OO, UU, JO, JU, OU (J = selected AK8 jet, O = other
AK4 jets, U = rest; 2 X(A,B) = E(A+B) - E(A) - E(B)) from the coffea output of configs/ZX_careful_step7_hump.yaml.

    python3 plotting/humpPlots.py OUT.coffea -o PLOTDIR

Sums the regions (Zmumu, Zee) and samples; y = E2C per selected jet per unit ln dR. Plots per pT(jet) bin and inclusive:
terms_<set>  the six terms and their sum (sets evt, hemi, genEvt, genHemi)
recoGen_<set> reco / gen per term (set evt or hemi)
npv_<set>    each term integrated over dR > 0.8, per jet, in nPV bins
Errors (approximate): the Sum w^2 of E(A+B), E(A) and E(B) in quadrature, i.e. their correlation (shared particles)
and that of reco with gen ignored; the jet count is taken as exact. PDF + PNG, mplhep CMS style.
"""
import argparse
import os

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import mplhep as hep  # noqa: E402
import numpy as np  # noqa: E402
from coffea.util import load  # noqa: E402

import cmsplot  # noqa: E402

TERMS = ['JJ', 'OO', 'UU', 'JO', 'JU', 'OU']
LABELS = {'JJ': 'jet-jet', 'OO': 'other jets-other jets', 'UU': 'rest-rest', 'JO': 'jet-other jets', 'JU': 'jet-rest',
          'OU': 'other jets-rest'}
COLOURS = dict(zip(TERMS, plt.style.library['petroff6']['axes.prop_cycle'].by_key()['color']))
APPROX = 'errors: quadrature, correlations ignored'
SETS = {'evt': 'reco, whole event', 'hemi': 'reco, opposite hemisphere', 'genEvt': 'gen, whole event', 'genHemi': 'gen, opposite hemisphere'}
LARGE_DR = 0.8


def summed(hists, name):
    """The histogram summed over regions and samples."""
    out = None
    for bySample in hists[name].values():
        for h in bySample.values():
            out = h.copy() if out is None else out + h
    return out


def terms(hists, s):
    """{term: hist} for set s."""
    E = {c: summed(hists, 'H_%s_%s' % (s, c)) for c in ('J', 'O', 'U', 'JO', 'JU', 'OU')}
    t = {'JJ': E['J'], 'OO': E['O'], 'UU': E['U']}
    for a, b in ('JO', 'JU', 'OU'):
        t[a + b] = E[a + b] + (-1.0) * E[a] + (-1.0) * E[b]      # Weight storage: the variances add
    return t


def ptBins(h):
    edges = h.axes['jetPt'].edges
    out = [('', slice(None), 'all $p_T^{jet}$')]
    for i in range(len(edges) - 1):
        hi = '' if edges[i + 1] > 1e4 else '%d' % edges[i + 1]
        out.append(('_pt%d%s' % (edges[i], 'to' + hi if hi else ''), i, '$p_T^{jet}$ %d-%s GeV' % (edges[i], hi or 'inf')))
    return out


def project(h, ptSel, axis):
    """(values, variances) on `axis` (dR or nPV) summed over the other axes, the pT selection applied (int bin or
    slice)."""
    names = [a.name for a in h.axes]
    idx = (slice(None),) * names.index('jetPt') + (ptSel,)
    names = [n for n in names if n != 'jetPt' or isinstance(ptSel, slice)]
    keep = names.index(axis)
    other = lambda v: v.sum(axis=tuple(i for i in range(v.ndim) if i != keep))
    return other(h.values()[idx]), other(h.variances()[idx])


def finish(ax, title, path, ylabel, xlabel=r'$\Delta R$', top=None):
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    cmsplot.label(ax)
    cmsplot.legend(ax, title=title + '\n' + APPROX, top=top, fontsize='x-small', title_fontsize='x-small')
    cmsplot.save(ax.figure, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('coffea')
    ap.add_argument('-o', '--out', required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    cmsplot.style()
    hists = load(args.coffea)['hists']
    jets = summed(hists, 'jets')
    T = {s: terms(hists, s) for s in SETS}
    h0 = T['evt']['JJ']
    dRe = h0.axes['dR'].edges
    dRc = np.sqrt(dRe[1:] * dRe[:-1])
    width = np.diff(np.log(dRe))
    npvE = h0.axes['nPV'].edges
    for tag, ptSel, ptLabel in ptBins(h0):
        nJ = project(jets, ptSel, 'jetPt')[0].sum() if isinstance(ptSel, slice) else jets.values()[ptSel].sum()
        for s, title in SETS.items():
            fig, ax = plt.subplots()
            tot, totVar = 0, 0
            for t in TERMS:
                v, var = project(T[s][t], ptSel, 'dR')
                tot, totVar = tot + v, totVar + var
                hep.histplot(v / nJ / width, dRe, yerr=np.sqrt(var) / nJ / width, ax=ax, color=COLOURS[t],
                             label=LABELS[t])
            hep.histplot(tot / nJ / width, dRe, yerr=np.sqrt(totVar) / nJ / width, ax=ax, color='black', ls='--',
                         label='sum')
            ax.set_xscale('log')
            ax.axhline(0, color='gray', lw=0.8)
            finish(ax, 'DY, %s, %s' % (title, ptLabel), os.path.join(args.out, 'terms_%s%s' % (s, tag)),
                   r'E2C per jet per unit $\ln\Delta R$')
        for s, g in (('evt', 'genEvt'), ('hemi', 'genHemi')):
            fig, ax = plt.subplots()
            for t in TERMS:
                (r, rv), (q, qv) = project(T[s][t], ptSel, 'dR'), project(T[g][t], ptSel, 'dR')
                ratio, err = cmsplot.ratio(cmsplot.weighted(r, rv, h0.axes['dR']), cmsplot.weighted(q, qv, h0.axes['dR']))
                small = ~(abs(q) > 1e-3 * abs(q).max())
                ratio[small], err[small] = np.nan, np.nan
                hep.histplot(ratio, dRe, yerr=err, ax=ax, color=COLOURS[t], label=LABELS[t])
            ax.set_xscale('log')
            ax.set_ylim(0, 3)
            ax.axhline(1, color='gray', lw=0.8)
            finish(ax, 'DY, %s, %s' % (SETS[s], ptLabel), os.path.join(args.out, 'recoGen_%s%s' % (s, tag)), 'reco / gen',
                   top=3)
        nJpv = project(jets, ptSel, 'nPV')[0] if isinstance(ptSel, slice) else jets.values()[ptSel]
        large = dRc > LARGE_DR
        for s in SETS:
            fig, ax = plt.subplots()
            for k, t in enumerate(TERMS):
                h = T[s][t]
                names = [a.name for a in h.axes]
                idx = (slice(None),) * names.index('jetPt') + (ptSel,)
                if not isinstance(ptSel, slice):
                    names = [n for n in names if n != 'jetPt']
                y = []
                for arr in (h.values()[idx], h.variances()[idx]):
                    a = np.moveaxis(arr, [names.index('dR'), names.index('nPV')], [0, 1])[large].sum(axis=0)
                    y.append(a.sum(axis=tuple(range(1, a.ndim))) / np.where(nJpv > 0, nJpv, np.nan) ** [1, 2][len(y)])
                x = np.arange(len(y[0])) + 0.06 * (k - 2.5)         # offsets keep the error bars apart
                ax.errorbar(x, y[0], yerr=np.sqrt(y[1]), fmt='o-', color=COLOURS[t], lw=2, ms=8, label=LABELS[t])
            ax.set_xticks(np.arange(len(npvE) - 1))
            ax.set_xticklabels(['%d-%d' % (a, b) for a, b in zip(npvE[:-1], npvE[1:])])
            ax.axhline(0, color='gray', lw=0.8)
            finish(ax, 'DY, %s, %s' % (SETS[s], ptLabel), os.path.join(args.out, 'npv_%s%s' % (s, tag)),
                   r'E2C per jet, $\Delta R > %.1f$' % LARGE_DR, r'$N_{PV}^{good}$')


if __name__ == '__main__':
    main()
