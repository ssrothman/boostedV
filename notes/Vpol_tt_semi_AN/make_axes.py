"""Generator-level performance of the even (energy-flow) E1C estimators and of the W direction and momentum estimators
in tt l+jets. Both W charges are pooled: the energy-flow estimators and the kinematics do not distinguish the quark
from the antiquark.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_jets.npz. Jets: hadronic-W
jets (vpolcommon.bosonJets: matched to the hadronic W within Delta R 0.6, b quark outside Delta R 0.8), pT > 200 GeV,
|eta| < 2.4.
Outputs: axes_table_corr.tex (correlation of each estimator with its true harmonic, per axis and particle set),
axes_table_kin.tex (direction and momentum estimators: bias and resolution; no recoil estimator, since the leptonic W
does not balance the hadronic one in tt), numbers_axes.tex.
"""
import os

import numpy as np

import anNumbers
import vpolcommon as vc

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

    anNumbers.writeNumbers('numbers_axes.tex', numbers, __file__)


if __name__ == '__main__':
    main()
