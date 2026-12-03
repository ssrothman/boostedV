"""Charge analysing powers of the hadronic W, tt l+jets at generator level.

Definition: the analysing power of a charge-flow observable g for an odd parameter is its correlation r(g, h) with the
true odd harmonic h that it targets (h = cos theta for Delta, sin theta cos phi for Re S, sin theta sin phi for Im S of
the fermion, hard-process truth): r = 1 for a perfect analyser (h itself), and r^2 is, for small polarizations, the
fraction of the information on the parameter that the observable keeps (the effective tagging power of a flavour tag).
Its statistical uncertainty is (1 - r^2)/sqrt(N). Observables: the charge flux of the two decay quarks about the true W
(Q z^kappa summed, kappa = 1); the jet charge (charge-weighted E1C estimators about the jet axis, all particles, kappa =
0, 0.3, 0.5, 1; kappa = 0.5 with particles above 1 GeV); control: the kappa = 0.5 observables permuted across jets (no
information: r compatible with 0); ideal identification of the charm quark of W -> cs (h itself for cs decays, 0 for ud:
r^2 = the cs fraction).
Pairs (g, h): Qz with cos theta, Qdip_cos with sin theta cos phi, Qdip_sin with sin theta sin phi.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: vpolcommon.RECORDS/TTsemi_ext1_{jets,variants,tt,lhe}.npz (ttcommon.loadHP: generator-level selection with the
mass window; W jets with 200 <= pT_W < 450 GeV, |eta_W| < 2.4).
Outputs: charge_table.tex, numbers_charge.tex.
"""
import numpy as np

import anNumbers
import ttcommon as tc
from bvana import polar

SAMPLE = 'TTsemi_ext1'
UP = (2, 4)
PAIRS = (('Qz', 'c'), ('Qdip_cos', 'scos'), ('Qdip_sin', 'ssin'))


def partonCharge(d):
    """Charge-flux observables of the two decay quarks about the true W direction (kappa = 1)."""
    n = len(d['V_pt'])
    f = (d['V_d1Pt'], d['V_d1Eta'], d['V_d1Phi'])
    fb = (d['V_d2Pt'], d['V_d2Eta'], d['V_d2Phi'])
    qf = np.where(np.isin(np.abs(d['V_d1Id']), UP), 2 / 3, -1 / 3)
    qfb = np.sign(d['V_id']) - qf
    pts = np.stack([f[0], fb[0]], 1).ravel()
    etas = np.stack([f[1], fb[1]], 1).ravel()
    phis = np.stack([f[2], fb[2]], 1).ravel()
    rep = lambda v: np.repeat(v, 2)
    th, ph = polar.labCoordinates(rep(d['V_pt']), rep(d['V_eta']), rep(d['V_phi']), pts * np.cos(phis),
                                  pts * np.sin(phis), pts * np.sinh(etas))
    g = polar.jetEstimators(pts * np.cosh(etas), th, ph, charge=np.stack([qf, qfb], 1).ravel(), kappa=1.0,
                            offsets=2 * np.arange(n + 1))
    return {e: g[e] for e in polar.CHARGE_ESTIMATORS}


def corr(g, h):
    ok = np.isfinite(g) & np.isfinite(h)
    r = np.corrcoef(g[ok], h[ok])[0, 1]
    return r, (1 - r * r) / np.sqrt(ok.sum())


def main():
    d0 = tc.loadHP(SAMPLE)
    k0 = d0['matched'] & (d0['dRb'] > 0.8) & (d0['hp_Wh_pt'] >= tc.PT_RANGE[0]) & (d0['hp_Wh_pt'] < tc.PT_RANGE[1]) & \
        (np.abs(d0['hp_Wh_eta']) < 2.4)
    d0 = {k: v[k0] for k, v in d0.items()}
    numbers, res = {}, {}
    rng = np.random.default_rng(1)
    for charge, sgn in (('plus', 1), ('minus', -1)):
        d = {key: x[np.sign(d0['V_id']) == sgn] for key, x in d0.items()}
        c, s, p = d['cosTheta'], np.sin(d['thetaStar']), d['phiStar']
        h = {'c': c, 'scos': s * np.cos(p), 'ssin': s * np.sin(p)}
        isCS = np.isin(np.abs(d['V_d1Id']), (3, 4))
        part = partonCharge(d)
        methods = [('parton level, charge flux ($\\kappa=1$)', part)]
        for kap in (0.0, 0.3, 0.5, 1.0):
            methods.append(('jet charge, $\\kappa=%g$' % kap, {e: d['Qk%g__%s' % (kap, e)] for e, _ in PAIRS}))
        methods.append(('jet charge, $\\kappa=0.5$, particles $\\pt>1\\GeV$',
                        {e: d['Qk0.5pt1__%s' % e] for e, _ in PAIRS}))
        perm = rng.permutation(len(c))
        methods.append(('control: jet charge ($\\kappa=0.5$) permuted across jets',
                        {e: d['Qk0.5__%s' % e][perm] for e, _ in PAIRS}))
        methods.append(('ideal charm identification ($W\\to cs$), true angles',
                        {e: np.where(isCS, h[t], 0.0) for e, t in PAIRS}))
        for lab, g in methods:
            res.setdefault(lab, {})[charge] = [corr(g[e].astype(float), h[t]) for e, t in PAIRS]
        numbers['chargeCSFraction' + charge] = '%.0f' % (100 * isCS.mean())
        numbers['chargeNJets' + charge] = '%d' % len(c)
    rows = []
    for lab, r in res.items():
        cells = ['$%+.3f\\pm%.3f$' % x for ch in ('plus', 'minus') for x in r[ch]]
        rows.append('%s & %s \\\\' % (lab, ' & '.join(cells)))
    tag = {'parton level, charge flux ($\\kappa=1$)': 'Parton', 'jet charge, $\\kappa=0.5$': 'Jet',
           'control: jet charge ($\\kappa=0.5$) permuted across jets': 'Ctrl',
           'ideal charm identification ($W\\to cs$), true angles': 'Charm'}
    for lab, key in tag.items():
        for i, pn in enumerate(('Delta', 'ReS', 'ImS')):
            for ch in ('plus', 'minus'):
                numbers['chargeA%s%s%s' % (key, pn, ch)] = '%.3f' % abs(res[lab][ch][i][0])
                numbers['chargeAErr%s%s%s' % (key, pn, ch)] = '%.3f' % res[lab][ch][i][1]
    with open('charge_table.tex', 'w') as f:
        f.write('%% Generated by make_charge.py; do not edit.\n\\begin{tabular}{lcccccc}\n\\toprule\n')
        f.write(' & \\multicolumn{3}{c}{$W^+$} & \\multicolumn{3}{c}{$W^-$} \\\\\n')
        f.write('Observable & $\\Delta$ & $\\Re S$ & $\\Im S$ & $\\Delta$ & $\\Re S$ & $\\Im S$ \\\\\n\\midrule\n')
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_charge.tex', numbers, __file__)


if __name__ == '__main__':
    main()
