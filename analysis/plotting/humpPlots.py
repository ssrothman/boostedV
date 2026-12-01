#!/usr/bin/env python3
"""ZX_careful step 7 part C: DY E2C split into the class-pair terms JJ, OO, UU, JO, JU, OU (J = selected AK8 jet, O = other
AK4 jets, U = rest; 2 X(A,B) = E(A+B) - E(A) - E(B)) from the coffea output of configs/ZX_careful_step7_hump.yaml.

    python3 plotting/humpPlots.py OUT.coffea -o PLOTDIR

Sums the regions (Zmumu, Zee) and samples; y = E2C per selected jet per unit ln dR. Plots per pT(jet) bin and inclusive:
terms_<set>  the six terms and their sum (sets evt, hemi, genEvt, genHemi)
recoGen_<set> reco / gen per term (set evt or hemi)
npv_<set>    each term integrated over dR > 0.8, per jet, in nPV bins
"""
import argparse
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from coffea.util import load

TERMS = ['JJ', 'OO', 'UU', 'JO', 'JU', 'OU']
LABELS = {'JJ': 'jet-jet', 'OO': 'other jets-other jets', 'UU': 'rest-rest', 'JO': 'jet-other jets', 'JU': 'jet-rest',
          'OU': 'other jets-rest'}
COLOURS = dict(zip(TERMS, ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#6250d6']))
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
        t[a + b] = E[a + b] + (-1.0) * E[a] + (-1.0) * E[b]
    return t


def ptBins(h):
    edges = h.axes['jetPt'].edges
    out = [('', slice(None), 'all $p_T^{jet}$')]
    for i in range(len(edges) - 1):
        hi = '' if edges[i + 1] > 1e4 else '%d' % edges[i + 1]
        out.append(('_pt%d%s' % (edges[i], 'to' + hi if hi else ''), i, '$p_T^{jet}$ %d-%s GeV' % (edges[i], hi or 'inf')))
    return out


def project(h, ptSel, axis):
    """Values on `axis` (dR or nPV) summed over the other axes, the pT selection applied (int bin or slice)."""
    v = h.values()
    names = [a.name for a in h.axes]
    v = v[(slice(None),) * names.index('jetPt') + (ptSel,)]
    names = [n for n in names if n != 'jetPt' or isinstance(ptSel, slice)]
    keep = names.index(axis)
    return v.sum(axis=tuple(i for i in range(v.ndim) if i != keep))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('coffea')
    ap.add_argument('-o', '--out', required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    hists = load(args.coffea)['hists']
    jets = summed(hists, 'jets')
    T = {s: terms(hists, s) for s in SETS}
    h0 = T['evt']['JJ']
    dRe = h0.axes['dR'].edges
    dRc = np.sqrt(dRe[1:] * dRe[:-1])
    width = np.diff(np.log(dRe))
    npvE = h0.axes['nPV'].edges
    for tag, ptSel, ptLabel in ptBins(h0):
        nJ = project(jets, ptSel, 'jetPt').sum() if isinstance(ptSel, slice) else jets.values()[ptSel].sum()
        for s, title in SETS.items():
            fig, ax = plt.subplots(figsize=(7, 5))
            tot = 0
            for t in TERMS:
                y = project(T[s][t], ptSel, 'dR') / nJ / width
                tot = tot + y
                ax.plot(dRc, y, color=COLOURS[t], lw=2, label=LABELS[t])
            ax.plot(dRc, tot, color='#333333', lw=2, ls='--', label='sum')
            ax.set_xscale('log'); ax.set_xlabel(r'$\Delta R$'); ax.set_ylabel(r'E2C per jet per unit $\ln\Delta R$')
            ax.axhline(0, color='#999999', lw=0.8)
            ax.set_title('DY, %s, %s' % (title, ptLabel), fontsize=10)
            ax.legend(fontsize=8, frameon=False)
            fig.tight_layout(); fig.savefig(os.path.join(args.out, 'terms_%s%s.png' % (s, tag)), dpi=120); plt.close(fig)
        for s, g in (('evt', 'genEvt'), ('hemi', 'genHemi')):
            fig, ax = plt.subplots(figsize=(7, 5))
            for t in TERMS:
                r, q = project(T[s][t], ptSel, 'dR'), project(T[g][t], ptSel, 'dR')
                with np.errstate(divide='ignore', invalid='ignore'):
                    ratio = np.where(abs(q) > 1e-3 * abs(q).max(), r / q, np.nan)
                ax.plot(dRc, ratio, color=COLOURS[t], lw=2, label=LABELS[t])
            ax.set_xscale('log'); ax.set_xlabel(r'$\Delta R$'); ax.set_ylabel('reco / gen'); ax.set_ylim(0, 3)
            ax.axhline(1, color='#999999', lw=0.8)
            ax.set_title('DY, %s, %s' % (SETS[s], ptLabel), fontsize=10)
            ax.legend(fontsize=8, frameon=False)
            fig.tight_layout(); fig.savefig(os.path.join(args.out, 'recoGen_%s%s.png' % (s, tag)), dpi=120); plt.close(fig)
        nJpv = project(jets, ptSel, 'nPV') if isinstance(ptSel, slice) else jets.values()[ptSel]
        large = dRc > LARGE_DR
        for s in SETS:
            fig, ax = plt.subplots(figsize=(7, 5))
            for t in TERMS:
                h = T[s][t].values()
                names = [a.name for a in T[s][t].axes]
                h = h[(slice(None),) * names.index('jetPt') + (ptSel,)]
                if not isinstance(ptSel, slice):
                    names = [n for n in names if n != 'jetPt']
                h = np.moveaxis(h, [names.index('dR'), names.index('nPV')], [0, 1])
                y = h[large].sum(axis=0)
                y = y.sum(axis=tuple(range(1, y.ndim))) / np.where(nJpv > 0, nJpv, np.nan)
                ax.plot(np.arange(len(y)), y, 'o-', color=COLOURS[t], lw=2, ms=8, label=LABELS[t])
            ax.set_xticks(np.arange(len(npvE) - 1))
            ax.set_xticklabels(['%d-%d' % (a, b) for a, b in zip(npvE[:-1], npvE[1:])])
            ax.set_xlabel(r'$N_{PV}^{good}$'); ax.set_ylabel(r'E2C per jet, $\Delta R > %.1f$' % LARGE_DR)
            ax.axhline(0, color='#999999', lw=0.8)
            ax.set_title('DY, %s, %s' % (SETS[s], ptLabel), fontsize=10)
            ax.legend(fontsize=8, frameon=False)
            fig.tight_layout(); fig.savefig(os.path.join(args.out, 'npv_%s%s.png' % (s, tag)), dpi=120); plt.close(fig)


if __name__ == '__main__':
    main()
