"""Tests of eventRecords: the jet-energy normalisation of the E1C estimators and the W pair excluding a subjet.

Environment: mambaforge dev or LCG_109 (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Run: python3 -m unittest test_eventRecords (from analysis/studies/vpol).
"""
import unittest

import numpy as np

import eventRecords as er
from bvana import polar


class TestJetNormalised(unittest.TestCase):
    def test_againstDirect(self):
        rng = np.random.default_rng(4)
        n, per = 50, 12
        z = rng.exponential(1.0, n * per)
        th = rng.uniform(0.01, 0.4, n * per)
        ph = rng.uniform(-np.pi, np.pi, n * per)
        off = np.arange(0, n * per + 1, per)
        g = polar.jetEstimators(z, th, ph, offsets=off)
        own = np.add.reduceat(z, off[:-1])
        Ejet = own * rng.uniform(1.1, 1.6, n)            # the jet holds more energy than the particles used
        out = er._jetNormalised(g, own / Ejet)
        idx = np.repeat(np.arange(n), per)
        zj = z / Ejet[idx]
        s = lambda v: np.bincount(idx, weights=v.real, minlength=n) + 1j * np.bincount(idx, weights=v.imag, minlength=n)
        M1, M2 = s(zj * th).real, s(zj * th ** 2).real
        D = s(zj * np.exp(1j * ph))
        Q2 = s(zj * th ** 2 * np.exp(2j * ph)) / M2
        sD = D * np.sqrt(M1 ** 2 / M2)
        np.testing.assert_allclose(out['P2'], 1 - 1.5 * M1 ** 2 / M2, rtol=1e-12)
        np.testing.assert_allclose(out['D_cos'], D.real, rtol=1e-12)
        np.testing.assert_allclose(out['D_sin'], D.imag, rtol=1e-12)
        np.testing.assert_allclose(out['sDcos'], sD.real, rtol=1e-12)
        np.testing.assert_allclose(out['sDsin'], sD.imag, rtol=1e-12)
        np.testing.assert_allclose(out['cos2phi'], Q2.real, rtol=1e-12)


class TestPairs(unittest.TestCase):
    def test_pairWithoutSubjet(self):
        # mergedVariants and ttRecoRecords.top3Rows take the pair without subjet s as PAIRS[2 - s]
        for s in range(3):
            self.assertNotIn(s, er.PAIRS[2 - s])


if __name__ == '__main__':
    unittest.main()
