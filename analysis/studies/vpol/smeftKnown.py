"""Known-answer check of the SMEFT weights in t tbar production: the linear coefficient of each weight ratio against
the LO cross sections of Degrande et al., arXiv:1010.6304 (bvana.eftweights.ttbarLinear).

Environment: mambaforge dev (numpy, bvana). Usage:
    python3 smeftKnown.py <records_lhe.npz>
Input: records of lheTruth.py with 'alphas' and the 'rw_<c>_p1', 'rw_<c>_m1' (or '_p', '_m') ratios at c = +-1.
Prints, for gg, u-type and d-type q qbar events and each coefficient with a prediction, the fitted factors A, B of
    linear coefficient = A * (prediction even in cos) + B * (prediction odd in cos)
(both 1 if the weights are right; the rate ratio per event depends on the decay angles, so only averages are
compared) and, for the coefficients of the decays and of the other initial state, the mean linear coefficient.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from bvana import eftweights  # noqa: E402
import lheTruth  # noqa: E402

# (c_hg, c_V, c_A) of arXiv:1010.6304 per unit SMEFTsim coefficient, for (u-type, d-type) quarks
MAP = {
    'ctGRe': ((-1, 0, 0), (-1, 0, 0)),
    'ctu8': ((0, .5, .5), (0, 0, 0)),
    'ctd8': ((0, 0, 0), (0, .5, .5)),
    'cQj18': ((0, .5, .5), (0, .5, .5)),
    'cQj38': ((0, .5, .5), (0, -.5, -.5)),
    'cQu8': ((0, .5, -.5), (0, 0, 0)),
    'cQd8': ((0, 0, 0), (0, .5, -.5)),
    'ctj8': ((0, .5, -.5), (0, .5, -.5)),
}


def main():
    d = np.load(sys.argv[1])
    suffix = ('_p1', '_m1') if 'rw_ctGRe_p1' in d.files else ('_p', '_m')
    names = sorted(k[3:-len(suffix[0])] for k in d.files if k.startswith('rw_') and k.endswith(suffix[0]))
    tt = lheTruth.p4(d, 'th') + lheTruth.p4(d, 'tl')
    top = np.where(d['Wh_id'] > 0, lheTruth.p4(d, 'th'), lheTruth.p4(d, 'tl'))
    s = tt[0] ** 2 - tt[1] ** 2 - tt[2] ** 2 - tt[3] ** 2
    bz = tt[3] / tt[0]
    pz = (top[3] - bz * top[0]) / np.sqrt(1 - bz ** 2)
    gluons = d['in1_id'] == 21
    cos = pz / np.sqrt(pz ** 2 + top[1] ** 2 + top[2] ** 2) * np.where(gluons, 1, np.sign(d['in1_id']))
    sets = (('gg', gluons, 0), ('u-type', ~gluons & (np.abs(d['in1_id']) % 2 == 0), 0),
            ('d-type', ~gluons & (np.abs(d['in1_id']) % 2 == 1), 1))
    for name in names:
        a1 = (d['rw_' + name + suffix[0]].astype(float) - d['rw_' + name + suffix[1]]) / 2
        for label, m, k in sets:
            n = m.sum()
            chg, cV, cA = MAP.get(name, ((0, 0, 0),) * 2)[k]
            even = eftweights.ttbarLinear(s[m], cos[m], d['alphas'][m], label == 'gg', chg=chg, cV=cV)
            odd = eftweights.ttbarLinear(s[m], cos[m], d['alphas'][m], label == 'gg', cA=cA)
            cols = [x for x in (even, odd) if np.any(x != 0)]
            if not cols:
                print('%-8s %-6s n %6d  no production term predicted: mean %+.5f +- %.5f' % (
                    name, label, n, a1[m].mean(), a1[m].std() / np.sqrt(n)))
                continue
            # the four-quark terms grow with s: fitted in units of s / gs^2, so that a few events do not dominate
            scale = s[m] * 1e-6 / (4 * np.pi * d['alphas'][m]) if cV or cA else 1.0
            X = np.stack(cols, axis=1) / np.reshape(scale, (-1, 1))
            y = a1[m] / scale
            fit, *_ = np.linalg.lstsq(X, y, rcond=None)
            H = np.linalg.inv(X.T @ X)
            cov = H @ (X.T * (y - X @ fit) ** 2) @ X @ H
            print('%-8s %-6s n %6d  ' % (name, label, n) + '  '.join(
                '%s = %.4f +- %.4f' % (lab, f, e) for lab, f, e in zip(
                    ('A', 'B') if len(cols) == 2 or np.any(even != 0) else ('B',), fit, np.sqrt(np.diag(cov)))))


if __name__ == '__main__':
    main()
