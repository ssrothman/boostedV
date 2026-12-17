"""Containment of the hadronic W decay at the hard process: the fraction of hadronic W whose two decay quarks both lie
within Delta R = 0.8 of the W direction (bvana.ttreco.contained, Delta R in rapidity and azimuth), against the true
helicity-frame cos theta of the fermion, in bins of the true pT(W); tier-1 boosted LHE events (t1P0: pT(W_had) > 180
GeV at generation), |eta_W| < 2.4, both charges, weighted with the LHE event weight.
Two steps:
    python3 make_containment_costheta.py --compute [sample]
        analysis: the LHE record of the sample (default t1P0); minutes on the login node
    python3 make_containment_costheta.py
        report: the figure from the result
Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<repo>/simon-cmsplot/src:<this
directory>); the report reads no records.
Inputs: analysis: <sample>_lhe.npz and <sample>_meta.json (records); report: result_containment_costheta.json
(anResults.readResult: env VPOL_RESULTS, else anResults.RESULTS).
Outputs: analysis: result_containment_costheta.json (per pT bin: the fraction and its error per cos theta bin, and the
same fraction from the independent dR implementation of informationRead.partonAcceptances as a check); report:
<figures>/containment_costheta (.pdf/.png).
"""
import os
import sys

import hist
import numpy as np

import anPaths
import anResults
from bvana import kinematics, spin, ttreco

rec = anResults.lazyImport('records')
lheTruth = anResults.lazyImport('lheTruth')
infoRead = anResults.lazyImport('informationRead')

NAME = 'containment_costheta'
PT_EDGES = (200.0, 250.0, 300.0, 450.0)
COS_EDGES = np.linspace(-1.0, 1.0, 21)
COLUMNS = ['%s_%s' % (p, c) for p in ('Wh', 'Wh_f', 'th') for c in ('E', 'px', 'py', 'pz')] + ['weight']


def fraction(x, sel, w, edges):
    """Weighted fraction of sel per bin of x and its error, var = sum w^2 (sel - f)^2 / (sum w)^2."""
    i = np.digitize(x, edges) - 1
    f, e = np.full(len(edges) - 1, np.nan), np.full(len(edges) - 1, np.nan)
    for b in range(len(edges) - 1):
        k = i == b
        W = w[k].sum()
        if W > 0:
            f[b] = w[k & sel].sum() / W
            e[b] = np.sqrt(np.sum(w[k] ** 2 * (sel[k] - f[b]) ** 2)) / W
    return f, e


def compute(sample):
    lhe = rec.readNpz(sample + '_lhe.npz', COLUMNS)
    W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
    pt, eta, phi, m = kinematics.ptEtaPhiM(W)
    th, ph = spin.helicityAnglesP4(W, f)
    cont = ttreco.contained(th, ph, m, pt, eta, phi, R=0.8)
    other = infoRead.partonAcceptances(lhe)['inJet0.8']
    w = np.asarray(lhe['weight'], dtype=float)
    R = {'meta': {'script': os.path.basename(__file__), 'samples': [sample], 'quickStride': rec.quickStride()},
         'ptEdges': list(PT_EDGES), 'cosEdges': COS_EDGES.tolist(), 'bins': {}}
    for lo, hi in zip(PT_EDGES[:-1], PT_EDGES[1:]):
        k = (pt >= lo) & (pt < hi) & (np.abs(eta) < 2.4)
        fr, er = fraction(np.cos(th[k]), cont[k], w[k], COS_EDGES)
        fo, eo = fraction(np.cos(th[k]), other[k], w[k], COS_EDGES)
        R['bins']['%g-%g' % (lo, hi)] = {'n': int(k.sum()), 'fraction': fr.tolist(), 'error': er.tolist(),
                                          'fractionInclusive': float(np.average(cont[k], weights=w[k])),
                                          'fractionDeltaRCheck': fo.tolist(), 'errorDeltaRCheck': eo.tolist(),
                                          'disagreeFraction': float(np.average(cont[k] != other[k], weights=w[k]))}
    print(anResults.writeResult(NAME, R))


def report():
    import matplotlib.pyplot as plt  # noqa: F401
    import cmsplot
    R = anResults.readResult(NAME)
    edges = np.array(R['cosEdges'])
    ax_ = hist.axis.Regular(len(edges) - 1, edges[0], edges[-1])
    cmsplot.style()
    fig, ax, rax = cmsplot.figure()
    hs, ref = [], None
    for name, b in R['bins'].items():
        f, e = np.array(b['fraction']), np.array(b['error'])
        h = cmsplot.weighted(f, e ** 2, ax_)
        lo, hi = name.split('-')
        ax.errorbar((edges[1:] + edges[:-1]) / 2, f, yerr=e, xerr=np.diff(edges) / 2, fmt='o', ms=4,
                    label=r'$%s \leq p_T^W < %s$ GeV' % (lo, hi))
        if ref is None:
            ref = h
        else:
            hs.append(cmsplot.ratio(h, ref))
            cmsplot.ratioPoints(rax, *hs[-1], edges, color=ax.lines[-1].get_color())
    rax.axhline(1, color='gray', lw=1)
    rax.set_ylim(0.8, 3.0)      # the edge bins, where the lowest bin is near 0, leave the pad
    rax.set_ylabel(r'Ratio to $p_T^W<250$', fontsize=18)
    rax.set_xlabel(r'true $\cos\theta^*$ of the fermion (W helicity frame)')
    ax.set_ylabel('Contained fraction')
    ax.set_ylim(0, 1.0)
    ax.text(0.5, 0.08, '$t\\bar t$ hard process, hadronic W, $|\\eta_W| < 2.4$\nboth quarks within $\\Delta R < 0.8$ of the W',
            transform=ax.transAxes, ha='center', fontsize=18)
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, anPaths.figure(NAME))


if __name__ == '__main__':
    if '--compute' in sys.argv:
        args = [a for a in sys.argv[1:] if a != '--compute']
        compute(args[0] if args else 't1P0')
    else:
        report()
