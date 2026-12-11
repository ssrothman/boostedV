"""Generator-level performance of the even (energy-flow) E1C estimators and of the W direction and momentum estimators
in tt l+jets. Both W charges are pooled: the energy-flow estimators and the kinematics do not distinguish the quark
from the antiquark.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_jets.npz. Jets: hadronic-W
jets (vpolcommon.bosonJets: matched to the hadronic W within Delta R 0.6, b quark outside Delta R 0.8), pT > 200 GeV,
|eta| < 2.4.
Outputs: axes_table_corr.tex (correlation of each estimator with its true harmonic, per axis and particle set),
axes_table_kin.tex (direction and momentum estimators: bias and resolution; no recoil estimator, since the leptonic W
does not balance the hadronic one in tt), numbers_axes.tex,
<figures>/axes_residuals.pdf/png (signed direction residuals and momentum ratios, unit area,
Poisson errors), <figures>/axes_p2_<axis>.pdf/png (estimated vs true P2 for the jet axis), axes_corr_pt.pdf/png.
"""
import os

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm

import anNumbers
import anPaths
import cmsplot
import vpolcommon as vc
from bvana import kinematics

AXES = [('truth', 'true $W$'), ('jet', 'jet'), ('sd', 'soft drop'), ('wta', 'WTA')]
SETS = [('all', 'all'), ('sd', 'groomed'), ('charged', 'charged')]
EST = [('P2', r'$\hat P_2$'), ('cos2phi', r'$\cos2\phi$'), ('sin2phi', r'$\sin2\phi$'), ('sDcos', r'$sc\cos\phi$'),
       ('D_cos', r'$c\cos\phi$')]


def truthHarmonics(d):
    c, s, p = d['cosTheta'], np.sin(d['thetaStar']), d['phiStar']
    return {'P2': (3 * c * c - 1) / 2, 'cos2phi': np.cos(2 * p), 'sin2phi': np.sin(2 * p), 'sDcos': s * c * np.cos(p),
            'D_cos': c * np.cos(p)}


def corr(a, b, w):
    ok = np.isfinite(a) & np.isfinite(b)
    a, b, w = a[ok], b[ok], w[ok]
    ma, mb = np.average(a, weights=w), np.average(b, weights=w)
    return np.average((a - ma) * (b - mb), weights=w) / np.sqrt(np.average((a - ma) ** 2, weights=w) *
                                                                np.average((b - mb) ** 2, weights=w))


def selected(d):
    return d['matched'] & (d['jet_pt'] > 200) & (np.abs(d['jet_eta']) < 2.4)


def angle(eta1, phi1, eta2, phi2):
    v = lambda e, p: np.stack([np.cos(p) / np.cosh(e), np.sin(p) / np.cosh(e), np.tanh(e)])
    return np.arccos(np.clip(np.sum(v(eta1, phi1) * v(eta2, phi2), axis=0), -1, 1))


def main():
    cmsplot.style()
    chans = vc.available('jets')
    data = {ch: vc.loadChannel(ch, 'jets') for ch in chans}
    keys = set.intersection(*(set(data[c]) for c in chans))
    keep = {c: selected(data[c]) & vc.bosonJets(c, data[c]) for c in chans}
    d = {k: np.concatenate([data[c][k][keep[c]] for c in chans]) for k in keys}
    w = np.ones(len(d['event']))   # per-jet comparison: unweighted
    tru = truthHarmonics(d)
    numbers = {'axesNJets': '%d' % len(w)}

    lines = []
    for ax, axl in AXES:
        for st, stl in SETS:
            cells = []
            for e, _ in EST:
                key = '%s_%s_%s' % (ax, st, e)
                cells.append('%.2f' % corr(d[key], tru[e], w))
            lines.append('%s & %s & %s \\\\' % (axl, stl, ' & '.join(cells)))
        lines.append('\\addlinespace')
    anNumbers.writeTable('axes_table_corr.tex', 'll' + 'c' * len(EST),
                         'Axis & Particles & %s \\\\' % ' & '.join(l for _, l in EST), lines[:-1], __file__)
    numbers['axesCorrPTwoJetAll'] = '%.2f' % corr(d['jet_all_P2'], tru['P2'], w)
    numbers['axesCorrPTwoSdSd'] = '%.2f' % corr(d['sd_sd_P2'], tru['P2'], w)
    numbers['axesCorrDcosWtaAll'] = '%.2f' % corr(d['wta_all_D_cos'], tru['D_cos'], w)
    numbers['axesCorrDcosJetAll'] = '%.2f' % corr(d['jet_all_D_cos'], tru['D_cos'], w)

    # direction (angle to the true V) and momentum (pT ratio to the true V)
    kin = []
    dirs = [('jet', d['jet_eta'], d['jet_phi']), ('soft drop', d['jet_sdEta'], d['jet_sdPhi']),
            ('WTA', d['jet_wtaEta'], d['jet_wtaPhi'])]
    for name, eta, phi in dirs:
        a = angle(eta, phi, d['V_eta'], d['V_phi']) * d['V_pt'] / d['V_mass']
        kin.append('%s & direction: $(p_{\\mathrm T}^W/m_W)\\,\\Delta\\theta$ & %.3f & %.3f \\\\' % (name, np.median(a),
                                                                                      np.percentile(a, 84)))
    pts = [('jet', d['jet_pt']), ('soft drop', d['jet_sdPt'])]
    for name, pt in pts:
        r = pt / d['V_pt']
        r = r[np.isfinite(r)]
        q16, q50, q84 = np.percentile(r, [16, 50, 84])
        kin.append('%s & $p_{\\mathrm T}/p_{\\mathrm T}^W$ & %.3f & %.3f \\\\' % (name, q50, 0.5 * (q84 - q16)))
    anNumbers.writeTable('axes_table_kin.tex', 'llcc', 'Estimator & Quantity & Median & Spread \\\\', kin, __file__)

    # signed direction residuals and momentum ratios (the distributions behind axes_table_kin)
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    fig, axs = plt.subplots(1, 3, figsize=(24, 8))
    fig.subplots_adjust(wspace=0.3)
    scale = d['V_pt'] / d['V_mass']
    resid = [(axs[0], r'$(p_{T}^{W}/m_W)\,\Delta\eta$ (axis $-$ true $W$)', np.linspace(-1, 1, 41),
              [(n, (e - d['V_eta']) * scale) for n, e, _ in dirs]),
             (axs[1], r'$(p_{T}^{W}/m_W)\,\Delta\phi$ (axis $-$ true $W$)', np.linspace(-1, 1, 41),
              [(n, kinematics.deltaPhi(p, d['V_phi']) * scale) for n, _, p in dirs]),
             (axs[2], r'$p_{T}/p_{T}^{W}$', np.linspace(0.5, 1.5, 41), [(n, pt / d['V_pt']) for n, pt in pts])]
    meanResid = []
    for a, xlab, edges, series in resid:
        for n, x in series:
            x = x[np.isfinite(x)]
            cnt = np.histogram(x, edges)[0]
            norm = len(x) * np.diff(edges)
            a.errorbar(0.5 * (edges[1:] + edges[:-1]), cnt / norm, yerr=np.sqrt(cnt) / norm, xerr=0.5 * np.diff(edges),
                       fmt='o', ms=4, label=n)
            if a is not axs[2]:
                meanResid.append(abs(np.mean(x)))
        a.set_xlabel(xlab)
        a.set_ylabel('Fraction of jets / unit')
        cmsplot.legend(a)
    numbers['axesMaxMeanResid'] = '%.4f' % max(meanResid)
    cmsplot.figureLabel(fig, list(axs))
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'axes_residuals'))

    for ax in ('jet', 'sd'):
        fig, a = plt.subplots()
        h = a.hist2d(tru['P2'], np.clip(d['%s_all_P2' % ax], -0.6, 1.199), bins=[30, 36], range=[[-0.5, 1], [-0.6, 1.2]],
                     cmap='viridis', norm=LogNorm(), rasterized=True)
        a.grid(False)
        a.set_ylim(-0.6, 1.6)   # headroom for the CMS label
        fig.colorbar(h[3], ax=a, label='Jets / bin')
        a.set_xlabel(r'$P_2(\cos\theta^*)$ (true)')
        a.set_ylabel(r'$\hat P_2$ (%s axis, all particles)' % dict(AXES)[ax])
        cmsplot.label(a)
        cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'axes_p2_%s' % ax))

    # correlation vs V pT, jet axis, all particles
    edges = vc.PT_BINS + [np.inf]
    fig, a = plt.subplots()
    for e, el in EST[:4]:
        xs, ys, es = [], [], []
        for lo, hi in zip(edges[:-1], edges[1:]):
            k = (d['V_pt'] >= lo) & (d['V_pt'] < hi)
            if k.sum() < 200:
                continue
            c = corr(d['jet_all_' + e][k], tru[e][k], w[k])
            xs.append(0.5 * (lo + min(hi, 1300)))
            ys.append(c)
            es.append((1 - c * c) / np.sqrt(k.sum()))
        a.errorbar(xs, ys, yerr=es, fmt='o-', label=el)
    a.set_xlabel(r'$p_{T}^{W}$ [GeV]' + (r' (last bin: $>1000$)' if max(xs) > 1000 else ''))
    a.set_ylabel('Correlation with true harmonic')
    a.set_ylim(0, 1.25)
    cmsplot.label(a)
    cmsplot.legend(a)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'axes_corr_pt'))
    anNumbers.writeNumbers('numbers_axes.tex', numbers, __file__)


if __name__ == '__main__':
    main()
