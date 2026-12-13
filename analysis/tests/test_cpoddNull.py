"""Known-answer tests of the stopping rule of analysis/studies/vpol/cpoddNull.py: the joint covariance of rows that
share events against the moment expansion of slopeCov (an independent implementation), the toy calibration of a total
for independent rows (the chi2 quantile) and for fully correlated rows (twice the chi2 quantile of one row), the
detectable slope for a known covariance, and the SM symmetry test on a sample closed under T (exactly zero)
(python -m unittest tests.test_cpoddNull from analysis/, dev env, PYTHONPATH=.:studies/vpol)."""
import os
import sys
import unittest

import numpy as np
from scipy.stats import chi2, ncx2

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import cpoddNull  # noqa: E402


class Rule(unittest.TestCase):
    def test_joint_covariance_blocks(self):
        rng = np.random.default_rng(3)
        n = 5000
        w = rng.uniform(0.5, 2.0, n)
        a1, a2 = rng.normal(size=n), rng.normal(size=n)
        G1, G2 = rng.normal(size=(3, n)) + 0.3 * a1, rng.normal(size=(2, n))
        s, C = cpoddNull.jointCovariance([(a1, G1), (a2, G2)], w)
        for lo, a, G in ((0, a1, G1), (3, a2, G2)):
            s0, C0 = cpoddNull.slopeCov(cpoddNull.moments(a, G, w))
            k = len(G)
            np.testing.assert_allclose(s[lo:lo + k], s0, rtol=1e-10)
            np.testing.assert_allclose(C[lo:lo + k, lo:lo + k], C0, rtol=1e-8, atol=1e-14)
        # summed in blocks of events: the same
        sb, Cb = cpoddNull.jointCovariance([(a1, G1), (a2, G2)], w, chunk=777)
        np.testing.assert_allclose(sb, s, rtol=1e-12)
        np.testing.assert_allclose(Cb, C, rtol=1e-10, atol=1e-16)
        # a row repeated on the same events is fully correlated with itself
        _, Cd = cpoddNull.jointCovariance([(a1, G1), (a1, G1)], w)
        np.testing.assert_allclose(Cd[:3, 3:], Cd[:3, :3], rtol=1e-12)

    def test_calibration(self):
        rng = np.random.default_rng(5)
        k, n = 6, 200000
        # independent rows with correlated parameters: each row is chi2(k), the total chi2(2k)
        A = rng.normal(size=(k, k))
        C = np.kron(np.eye(2), A @ A.T + k * np.eye(k))
        toys = cpoddNull.toyChi2(C, [k, k], n, rng)
        thr, rates = cpoddNull.calibrate(toys, ['T', 'T'], [k, k])
        self.assertAlmostEqual(thr['T'] / chi2.isf(0.01, 2 * k), 1, delta=0.015)
        self.assertAlmostEqual(toys[0].mean() / k, 1, delta=0.01)
        self.assertAlmostEqual(np.mean(toys[0] > chi2.isf(0.001, k)), 0.001, delta=0.0003)
        # the same row twice: the total is 2 chi2(k), well above the nominal chi2(2k) quantile
        Cd = np.kron(np.ones((2, 2)), np.eye(k))
        toys = cpoddNull.toyChi2(Cd, [k, k], n, rng)
        thr, rates = cpoddNull.calibrate(toys, ['T', 'T'], [k, k])
        self.assertAlmostEqual(thr['T'] / (2 * chi2.isf(0.01, k)), 1, delta=0.015)
        self.assertGreater(thr['T'], 1.2 * thr['T_nominal'])
        self.assertAlmostEqual(rates['T'], 0.01, delta=0.001)
        self.assertAlmostEqual(rates['row'], 0.001, delta=0.0003)   # the two rows alarm together

    def test_detectable(self):
        k, sigma, scale = 10, 2e-3, 40.0
        C = sigma ** 2 * np.eye(k)
        d = cpoddNull.detectable(C, [k], ['T'], ['row'], scale, list(range(k)))['row']
        delta = sigma / np.sqrt(scale) * np.sqrt(d['lambda'])
        np.testing.assert_allclose(d['median'], delta, rtol=1e-12)
        self.assertAlmostEqual(ncx2.sf(chi2.isf(0.001, k), k, (d['median'] / (sigma / np.sqrt(scale))) ** 2), 0.9,
                               places=6)

    def test_cross_sample(self):
        def sample(rng, n, ptlo=170, flat=True, slope=0.0, shift=0.0):
            """Weighted events of the same physics above pT(W_had) 180 in every draw (density 2x of a latent x, drawn
            flat with weight 2x or from 2x with weight 1), other means and slopes below; slope adds a spurious slope of
            parameter 7 in a_ctWIm, shift moves the mean of parameter 0."""
            x = rng.random(n) if flat else np.sqrt(rng.random(n))
            ev = {'gg': rng.random(n) < 0.6, 'ptWh': rng.uniform(ptlo, 400, n), 'weight': 2 * x if flat else 1 + 0 * x,
                  'a_ctGIm': rng.normal(size=n), 'a_ctWIm': rng.normal(size=n)}
            low = (ev['ptWh'] < 180)[None]
            for fr in cpoddNull.FRAMES:
                ev['f_x_' + fr] = (rng.normal(size=(16, n)) + (0.2 + 0.5 * low) * ev['a_ctGIm'] - 0.1 * ev['a_ctWIm']
                                   + 0.3 + 0.5 * low + 0.5 * x + shift * (np.arange(16) == 0)[:, None])
            ev['a_ctWIm'] = ev['a_ctWIm'] + slope * ev['f_x_top'][7]
            return ev
        rng = np.random.default_rng(11)
        chis, ps = [], []
        for _ in range(150):
            r = cpoddNull.crossSample(sample(rng, 4000), sample(rng, 3000, ptlo=0, flat=False))['vectors']
            chis += [v['chi2'] for v in r.values()]
            ps += [v['p'] for v in r.values()]
        # the difference of two samples of the same physics is chi2(16) with the summed covariance
        self.assertLess(abs(np.mean(chis) - 16), 0.8)
        self.assertLess(np.mean(np.array(ps) < 0.01), 0.025)
        # planted: a spurious slope in one sample, a shifted mean
        r = cpoddNull.crossSample(sample(rng, 3000), sample(rng, 3000, slope=0.4))
        self.assertTrue(all(k in r['alarm'] for k in ('slope ctWIm gg top', 'slope ctWIm qq top')))
        r = cpoddNull.crossSample(sample(rng, 3000), sample(rng, 3000, shift=0.3))
        self.assertTrue(all(k in r['alarm'] for k in ('mean gg top', 'mean gg lab', 'mean qq top', 'mean qq lab')))
        self.assertAlmostEqual(r['false_alarm_bound'], 1 - 0.999 ** 12)

    def test_sm_test_on_a_T_closed_sample(self):
        rng = np.random.default_rng(7)
        n = 400
        ev = {'gg': np.ones(2 * n, bool), 'hadPlus': np.tile(rng.uniform(size=n) > 0.5, 2),
              'weight': np.tile(rng.uniform(0.5, 2, n), 2)}
        for fr in cpoddNull.FRAMES:
            f, fT, fC = (rng.normal(size=(16, n)) for _ in range(3))
            ev['f_x_' + fr] = np.concatenate([f, fT], axis=1)
            ev['f_T_' + fr] = np.concatenate([fT, f], axis=1)        # every event's T image is in the sample
            ev['f_CP_' + fr] = np.concatenate([fC, fC], axis=1)
        for name, x, dof, p in cpoddNull.smTests(ev):
            if name.startswith('SM gg') and 'CP' not in name:     # no qq events here
                self.assertLess(x, 1e-20, name)


if __name__ == '__main__':
    unittest.main()
