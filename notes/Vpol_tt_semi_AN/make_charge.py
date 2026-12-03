"""Charge analysing powers of the hadronic W (review item 4.3), tt l+jets at generator level.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_ext1_jets.npz, _variants.npz,
_tt.npz, _truth.npz (ttcommon.loadJets: hadronic-W jets, true W pT 200-450 GeV, |eta| < 2.4).
Definition: for each q/qbar-odd parameter (Delta, Re S, Im S), the effective analysing power of a method is
A = sigma(true fermion angles) / sigma(method), both from the fit of all eight parameters at the expected yield
(make_estimators.stat: response from even events, covariance from odd ones), with the even energy-flow estimators in
every fit. A^2 is the fraction of the events' odd information kept (the effective tagging power of flavour tagging).
Methods: parton-level charge flux of the two decay quarks about the true W (kappa = 1); hadron-level jet-charge
estimators about the jet axis for several kappa and a particle pT threshold; ideal identification of the charm quark
in W -> cs with the true angles (an upper bound for charm tagging; no information from ud decays).
A value is resolved only if it is clearly above the no-information reference (the charge-flow estimators permuted across
jets, NPERM permutations, largest A): template noise gives that reference a finite A.
Outputs: charge_table.tex, numbers_charge.tex.
"""
import numpy as np

import anNumbers
import make_estimators as me
import ttcommon as tc
import vpolcommon as vc
from bvana import polar

ODD = ('Delta', 'Re_S', 'Im_S')
SAMPLE = 'TTsemi_ext1'
NPERM = 3
UP = (2, 4)


def partonCharge(d):
    """Charge-flux estimators of the two decay quarks about the true W direction (kappa = 1)."""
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
    return np.array([g[e] for e in polar.CHARGE_ESTIMATORS])


def main():
    d0 = tc.loadJets(SAMPLE)
    truth0 = vc.load(SAMPLE, 'truth')
    lo, hi = tc.PT_RANGE
    rows, numbers = [], {}
    res = {}
    for charge, sgn in (('plus', 1), ('minus', -1)):
        # per W charge: in tt the two charges have different rho (Delta of opposite sign), so a common generator rho
        # in the reweighting would change the W+/W- mixture with the parameters
        d = {key: x[np.sign(d0['V_id']) == sgn] for key, x in d0.items()}
        t = {key: x[np.sign(truth0['V_id']) == sgn] for key, x in truth0.items()}
        rA, rB = (vc.productionRho('TTsemi', t, lo, hi, par)[0] for par in (0, 1))
        even = me.cols(d, 'E3d', me.EVEN_EST, slice(None))
        c, sn, p = d['cosTheta'], np.sin(d['thetaStar']), d['phiStar']
        ideal = np.array([(3 * c * c - 1) / 2, np.cos(2 * p), np.sin(2 * p), sn * c * np.cos(p), sn * c * np.sin(p),
                          c, sn * np.cos(p), sn * np.sin(p)])
        isCS = np.isin(np.abs(d['V_d1Id']), (3, 4))
        k0 = np.ones(len(c), bool)

        def sig(g):
            k = k0 & np.all(np.isfinite(g), axis=0)
            s_ = me.stat(d, k, g[:, k], rA, rB, polar.THETA, None)
            return np.array([s_[polar.THETA.index(q)] for q in ODD])

        base = sig(ideal)
        methods = [('parton level, charge flux ($\\kappa=1$)', np.concatenate([even, partonCharge(d)]))]
        for kap in (0.0, 0.3, 0.5, 1.0):
            methods.append(('jet charge, $\\kappa=%g$' % kap,
                            np.concatenate([even, me.cols(d, 'Qk%g' % kap, polar.CHARGE_ESTIMATORS, slice(None))])))
        methods += [
            ('jet charge, $\\kappa=0.5$, particles $\\pt>1\\GeV$',
             np.concatenate([even, me.cols(d, 'Qk0.5pt1', polar.CHARGE_ESTIMATORS, slice(None))])),
            ('ideal charm identification ($W\\to cs$), true angles',
             np.where(isCS | (np.arange(8)[:, None] < 5), ideal, 0.0)),
        ]
        # no-information reference: the charge-flow estimators permuted across jets keep their distribution but carry no
        # information; template noise still gives a finite projected sigma, the floor against which A is resolved
        q5 = me.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))
        rng = np.random.default_rng(1)
        floor = np.max([base / sig(np.concatenate([even, q5[:, rng.permutation(q5.shape[1])]])) for _ in range(NPERM)],
                       axis=0)
        res.setdefault('no information: jet charge ($\\kappa=0.5$) permuted across jets (largest of %d)' % NPERM,
                       {})[charge] = floor
        for lab, g in methods:
            res.setdefault(lab, {})[charge] = base / sig(g)
        numbers['chargeCSFraction'] = '%.2f' % isCS.mean()
    for lab, r in res.items():
        rows.append('%s & %s & %s \\\\' % (lab, ' & '.join('$%.3f$' % a for a in r['plus']),
                                             ' & '.join('$%.3f$' % a for a in r['minus'])))
    jet = res['jet charge, $\\kappa=0.5$']
    numbers['chargeAJetDelta'] = '%.3f' % ((jet['plus'][0] + jet['minus'][0]) / 2)
    numbers['chargeAJetReS'] = '%.3f' % ((jet['plus'][1] + jet['minus'][1]) / 2)
    par = res['parton level, charge flux ($\\kappa=1$)']
    numbers['chargeAPartonDelta'] = '%.2f' % ((par['plus'][0] + par['minus'][0]) / 2)
    numbers['chargeAPartonReS'] = '%.2f' % ((par['plus'][1] + par['minus'][1]) / 2)
    ch = res['ideal charm identification ($W\\to cs$), true angles']
    numbers['chargeACharmDelta'] = '%.2f' % ((ch['plus'][0] + ch['minus'][0]) / 2)
    fl = [v for k, v in res.items() if k.startswith('no information')][0]
    numbers['chargeAFloorDelta'] = '%.3f' % ((fl['plus'][0] + fl['minus'][0]) / 2)
    numbers['chargeAFloorMax'] = '%.3f' % max(fl['plus'].max(), fl['minus'].max())
    with open('charge_table.tex', 'w') as f:
        f.write('%% Generated by make_charge.py; do not edit.\n\\begin{tabular}{lcccccc}\n\\toprule\n')
        f.write(' & \\multicolumn{3}{c}{$W^+$} & \\multicolumn{3}{c}{$W^-$} \\\\\n')
        f.write('Method & $A(\\Delta)$ & $A(\\Re S)$ & $A(\\Im S)$ & $A(\\Delta)$ & $A(\\Re S)$ & $A(\\Im S)$ '
                '\\\\\n\\midrule\n')
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_charge.tex', numbers, __file__)


if __name__ == '__main__':
    main()
