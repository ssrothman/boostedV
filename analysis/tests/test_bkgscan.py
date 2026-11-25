import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bvana import bkgstudy as bk  # noqa: E402


class Metrics(unittest.TestCase):
    def test_efficiency_and_error(self):
        w = np.array([1.0, 1.0, 2.0, 2.0])
        base = np.array([True, True, True, True])
        e, err = bk.efficiency(w, base, np.array([True, False, True, False]))
        self.assertAlmostEqual(e, 0.5)
        # unit weights: binomial error sqrt(e(1-e)/n)
        e, err = bk.efficiency(np.ones(100), np.ones(100, bool), np.arange(100) < 30)
        self.assertAlmostEqual(err, np.sqrt(0.3 * 0.7 / 100), places=6)

    def test_efficiency_respects_base(self):
        w = np.array([1.0, 1.0, 1.0, 1.0])
        e, _ = bk.efficiency(w, np.array([True, True, False, False]), np.array([True, False, True, True]))
        self.assertAlmostEqual(e, 0.5)

    def test_rejection_interpolation(self):
        # signal efficiency 0.8 with background 0.4, and 0.6 with 0.1
        r = bk.rejectionAt([(0.8, 0.4), (0.6, 0.1)], targets=(0.7, 0.5, 0.9))
        self.assertAlmostEqual(r[0.7], 0.25)
        self.assertTrue(np.isnan(r[0.5]))           # below the tightest scanned point
        self.assertAlmostEqual(r[0.9], 0.7)         # between (0.8, 0.4) and the unrestricted (1, 1)

    def test_rejection_ignores_dominated_points(self):
        # (0.8, 0.9) is worse than (0.85, 0.2) at any signal efficiency <= 0.85
        r = bk.rejectionAt([(0.85, 0.2), (0.8, 0.9)], targets=(0.8,))
        self.assertAlmostEqual(r[0.8], 0.2 * 0.8 / 0.85, places=6)

    def test_alpha_requirement(self):
        c = dict(alpha=np.array([0.0, 0.05, 0.2, 0.5]))
        f = dict((l, fn) for l, fn in bk.requirements()['alpha'])
        self.assertEqual(f['alpha<0.2'](c).tolist(), [True, True, False, False])
        self.assertEqual(f['alpha==0'](c).tolist(), [True, False, False, False])

    def test_greedy_picks_discriminating_cut_and_respects_neff(self):
        rng = np.random.RandomState(1)
        n = 4000
        sig = np.zeros(n, bool)
        sig[:400] = True
        c = dict(w=np.ones(n), ptll=rng.uniform(200, 600, n), mll=np.full(n, bk.MZ), dPhi=np.full(n, 3.1), asym=np.zeros(n), alpha=np.zeros(n),
                 met=np.where(sig, 10.0, rng.uniform(0, 200, n)), metSig=np.zeros(n))
        for name, *_ in bk.vetoDefinitions():
            c[name] = np.zeros(n, np.int8)
        steps = bk.greedy(c, sig, ~sig, bk.requirements())
        self.assertEqual(steps[0][0], 'met<30')       # only MET separates signal here
        self.assertEqual(len(steps), 1)               # nothing else helps
        # met < 30 would leave 3 background events (n_eff < MIN_NEFF): it is not ranked, a looser MET cut is
        c['met'] = np.where(sig, 10.0, 99.0)
        c['met'][-3:] = 10.0
        steps = bk.greedy(c, sig, ~sig, bk.requirements())
        self.assertTrue(all(x[3] >= bk.MIN_NEFF for x in steps))   # unit weights: B is the number of background events left
        self.assertNotIn('met<30', [x[0] for x in steps])


if __name__ == '__main__':
    unittest.main()
