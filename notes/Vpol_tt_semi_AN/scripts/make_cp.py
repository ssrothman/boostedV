"""Test of the CP relation between the hadronic W+ and W- (Section "The W+ and the W-"): CP combined with a rotation by pi
about the lab y axis acts on momenta as p_y -> -p_y and maps the W+ antifermion onto the W- fermion, so the helicity
angles map as (theta, phi) -> (pi - theta, pi - phi). The script first checks this map on the events (exact, to rounding),
then compares the parameters of the two charges: CP-odd combination = W+ - W- for rho_00, Re rho_+-, Re D, Im S and
W+ + W- for Im rho_+-, Im D, Delta, Re S.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Input: records.RECORDS/
TTsemi_chain_lhe.npz (hard-process four-vectors, lheTruth.py). Hadronic W with 200 <= pT < 450 GeV, |eta| < 2.4,
laboratory helicity frame. Outputs: cp_table.tex, numbers_cp.tex.
"""
import numpy as np

import anNumbers
import lheTruth as L
import records as rec
from bvana import closure, kinematics, polar, spin

SAMPLE = 'TTsemi_chain'
SAME = np.array([1, 1, 0, 1, 0, 0, 0, 1], bool)       # rho_00, Re rho_+-, Re D, Im S
J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)


def mirror(P):
    return P * np.array([1, 1, -1, 1])[:, None]


def main():
    d = rec.loadLHE(SAMPLE)
    W, f = L.p4(d, 'Wh'), L.p4(d, 'Wh_f')
    th, ph = spin.helicityAnglesP4(W, f)
    # the map on the events: image W = mirror(W), image fermion = mirror(antifermion)
    thI, phI = spin.helicityAnglesP4(mirror(W), mirror(W - f))
    assert np.allclose(np.cos(thI), -np.cos(th), atol=1e-9)
    assert np.allclose(np.exp(1j * phI), np.exp(1j * (np.pi - ph)), atol=1e-9)
    pt, eta, _, _ = kinematics.ptEtaPhiM(W)
    win = (pt >= 200) & (pt < 450) & (np.abs(eta) < 2.4)
    res = {}
    for sgn in (1, -1):
        k = win & (np.sign(d['Wh_id']) == sgn)
        r, c = spin.extract(th[k], ph[k], 1.0, d['weight'][k])
        res[sgn] = (J9 @ r, J9 @ c @ J9.T)
    comb = np.where(SAME, res[1][0] - res[-1][0], res[1][0] + res[-1][0])
    err = np.sqrt(np.diag(res[1][1]) + np.diag(res[-1][1]))
    pull = comb / err
    ps = closure.pullSummary(comb, 0.0, err)
    rows = []
    for sgn in (1, -1):
        rows.append('$W^%s$ & %s \\\\' % ('+-'[sgn < 0], ' & '.join(
            '$%+.4f\\pm%.4f$' % (v, e) for v, e in zip(res[sgn][0], np.sqrt(np.diag(res[sgn][1]))))))
    rows.append('\\midrule')
    rows.append('CP-odd combination & %s \\\\' % ' & '.join(
        '$%s%+.4f\\pm%.4f$' % ('' if s else '', v, e) for s, v, e in zip(SAME, comb, err)))
    rows.append('(difference: $-$, sum: $+$) & %s \\\\' % ' & '.join('$-$' if s else '$+$' for s in SAME))
    rows.append('pull & %s \\\\' % ' & '.join('$%+.1f$' % p for p in pull))
    anNumbers.writeTable('cp_table.tex', 'l' + 'c' * 8, ' & %s \\\\' % ' & '.join(rec.THETA_TEX), rows, __file__)
    anNumbers.writeNumbers('numbers_cp.tex', {
        'cpNEvents': '%d' % win.sum(), 'cpMaxPull': '%.1f' % ps['maxAbs'], 'cpChiTwo': '%.1f' % ps['chi2'],
        'cpDeltaPlus': '%+.3f' % res[1][0][5], 'cpDeltaMinus': '%+.3f' % res[-1][0][5]}, __file__)


if __name__ == '__main__':
    main()
