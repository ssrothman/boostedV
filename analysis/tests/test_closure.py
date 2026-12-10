"""Tests of bvana.closure (python -m unittest tests.test_closure from analysis/, dev env)."""
import unittest

import numpy as np

from bvana import closure


class TestPullSummary(unittest.TestCase):
    def test_analytic(self):
        # pulls -1, 0, 1, 2 (one nan entry left out): mean 1/2, sample variance 5/3, sum of squares 6
        sigma = np.array([2.0, 0.5, 1.0, 4.0, 1.0])
        truth = np.array([1.0, -3.0, 0.0, 2.0, 0.0])
        values = truth + sigma * np.array([-1.0, 0.0, 1.0, 2.0, np.nan])
        s = closure.pullSummary(values, truth, sigma)
        self.assertEqual(s['n'], 4)
        self.assertEqual(s['ndf'], 4)
        self.assertAlmostEqual(s['mean'], 0.5, places=14)
        self.assertAlmostEqual(s['width'], np.sqrt(5 / 3), places=14)
        self.assertAlmostEqual(s['chi2'], 6.0, places=14)
        self.assertAlmostEqual(s['rms'], np.sqrt(1.5), places=14)
        self.assertAlmostEqual(s['maxAbs'], 2.0, places=14)


class TestPairedPoisson(unittest.TestCase):
    def test_clustered_mean_error(self):
        # injected truth: nKey clusters of m rows with one common value x_k ~ N(0, 1) per cluster; the error of the row
        # mean is 1/sqrt(nKey) (a per-row bootstrap would give 1/sqrt(m nKey))
        rng = np.random.default_rng(5)
        nKey, m, nboot = 400, 4, 2000
        keys = np.repeat(rng.permutation(10 ** 6)[:nKey], m)
        x = np.repeat(rng.normal(size=nKey), m)
        means = []
        for _ in range(nboot):
            w = closure.pairedPoisson([keys], rng)(keys)
            means.append(np.sum(w * x) / np.sum(w))
        sd = np.std(means, ddof=1)
        expected = np.std(x[::m], ddof=1) / np.sqrt(nKey)
        self.assertLess(abs(sd / expected - 1), 0.08)          # 2000 replicas: relative error of sd ~ 0.016

    def test_paired_difference(self):
        # two samples of the same keys in different orders, the second with an independent part e (sd 0.1 per key):
        # the bootstrap spread of the difference of means is that of e alone, 0.1/sqrt(nKey)
        rng = np.random.default_rng(6)
        nKey, nboot = 500, 2000
        kA = np.arange(nKey) * 7 + 3
        perm = rng.permutation(nKey)
        kB = kA[perm]
        x = rng.normal(size=nKey)
        e = rng.normal(scale=0.1, size=nKey)
        xB = (x + e)[perm]
        diffs = []
        for _ in range(nboot):
            b = closure.pairedPoisson([kA, kB], rng)
            wA, wB = b(kA), b(kB)
            diffs.append(np.sum(wB * xB) / wB.sum() - np.sum(wA * x) / wA.sum())
        expected = np.std(e, ddof=1) / np.sqrt(nKey)
        self.assertLess(abs(np.std(diffs, ddof=1) / expected - 1), 0.08)


if __name__ == '__main__':
    unittest.main()
