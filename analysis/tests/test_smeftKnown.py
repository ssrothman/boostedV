"""Known-answer test of the fits of analysis/studies/vpol/smeftKnown.py: injected factors A, B of the LO linear
coefficient are recovered from records built in the t tbar rest frame (python -m unittest tests.test_smeftKnown from
analysis/, dev env, PYTHONPATH=.:studies/vpol)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
from bvana import eftweights  # noqa: E402
import smeftKnown  # noqa: E402

MT = 172.5
TRUTH = {'ctGRe': (1.3, 0.0), 'cQu8': (0.8, 1.2), 'cQd8': (0.6, 1.4), 'cX': (0.0, 0.0)}   # (A, B); cX: no prediction
MEAN = 0.25


def records(n, seed):
    """Records with the top at the partonic s and cos (against the quark) of the returned truth."""
    rng = np.random.default_rng(seed)
    in1 = rng.choice([21, 2, -2, 4, 1, -1, -3], n)
    s = rng.uniform(400, 1500, n) ** 2
    cosq = rng.uniform(-0.99, 0.99, n)
    alphas = rng.uniform(0.09, 0.12, n)
    cosz = cosq * np.where(in1 == 21, 1, np.sign(in1))       # the first parton moves along +z
    phi = rng.uniform(0, 2 * np.pi, n)
    p = np.sqrt(s / 4 - MT ** 2)
    sin = np.sqrt(1 - cosz ** 2)
    t = np.stack([np.sqrt(s) / 2, p * sin * np.cos(phi), p * sin * np.sin(phi), p * cosz])
    tbar = t * np.array([[1], [-1], [-1], [-1]])
    bz = rng.uniform(-0.8, 0.8, n)                           # longitudinal boost of the t tbar system
    g = 1 / np.sqrt(1 - bz ** 2)
    lab = lambda P: np.stack([g * (P[0] + bz * P[3]), P[1], P[2], g * (P[3] + bz * P[0])])
    t, tbar = lab(t), lab(tbar)
    hadPlus = rng.random(n) < 0.5
    d = {'Wh_id': np.where(hadPlus, 24, -24), 'in1_id': in1, 'alphas': alphas}
    for i, c in enumerate(('E', 'px', 'py', 'pz')):
        d['th_' + c] = np.where(hadPlus, t[i], tbar[i])
        d['tl_' + c] = np.where(hadPlus, tbar[i], t[i])
    gluons = in1 == 21
    sets = {'gg': gluons, 'u-type': ~gluons & (np.abs(in1) % 2 == 0), 'd-type': ~gluons & (np.abs(in1) % 2 == 1)}
    a1 = {}
    for name, (A, B) in TRUTH.items():
        a1[name] = np.zeros(n)
        for label, m in sets.items():
            chg, cV, cA = smeftKnown.MAP.get(name, ((0, 0, 0),) * 2)[label == 'd-type']
            even = eftweights.ttbarLinear(s[m], cosq[m], alphas[m], label == 'gg', chg=chg, cV=cV)
            odd = eftweights.ttbarLinear(s[m], cosq[m], alphas[m], label == 'gg', cA=cA)
            a1[name][m] = A * even + B * odd if np.any(even != 0) or np.any(odd != 0) else MEAN
        quad = rng.uniform(0, 0.1, n)                        # even in c: cancels in the linear coefficient
        d['rw_%s_p1' % name], d['rw_%s_m1' % name] = 1 + a1[name] + quad, 1 - a1[name] + quad
    return d, sets


class Fits(unittest.TestCase):
    def test_injected_factors(self):
        d, sets = records(3000, 5)
        out = smeftKnown.fits(d)
        self.assertEqual(sorted(out), sorted('%s|%s' % (c, s) for c in TRUTH for s in sets))
        for name, (A, B) in TRUTH.items():
            for label, m in sets.items():
                r = out['%s|%s' % (name, label)]
                self.assertEqual(r['n'], m.sum())
                chg, cV, cA = smeftKnown.MAP.get(name, ((0, 0, 0),) * 2)[label == 'd-type']
                gg = label == 'gg'
                hasEven, hasOdd = chg != 0 or (cV != 0 and not gg), cA != 0 and not gg
                if not (hasEven or hasOdd):
                    self.assertEqual(sorted(r), ['emean', 'mean', 'n'])
                    self.assertAlmostEqual(r['mean'], MEAN, places=9)
                    continue
                if hasEven:
                    self.assertAlmostEqual(r['A'], A, places=6)
                if hasOdd:
                    self.assertAlmostEqual(r['B'], B, places=6)
                self.assertEqual(sorted(k for k in r if k in 'AB'), ['A'] * hasEven + ['B'] * hasOdd)


if __name__ == '__main__':
    unittest.main()
