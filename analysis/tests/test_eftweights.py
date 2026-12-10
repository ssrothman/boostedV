"""Known answers of bvana.eftweights: the weight of an amplitude that is a known polynomial in the coefficients."""
import unittest

import numpy as np

from bvana import eftweights


class PolynomialTest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(3)
        n = 50
        # amplitudes A = s + c1 (p + c1 q + c1^2 u) + c2 d, complex vectors over 4 "helicities"
        self.s, self.p, self.q, self.u, self.d = (rng.normal(size=(5, n, 4)) + 1j * rng.normal(size=(5, n, 4)))

    def ratio(self, c1, c2=0.0):
        amp = self.s + c1 * (self.p + c1 * self.q + c1 ** 2 * self.u) + c2 * self.d
        return (abs(amp) ** 2).sum(axis=1) / (abs(self.s) ** 2).sum(axis=1)

    def test_degreeSix(self):
        values = (1.0, -1.0, 0.5, -0.5, 2.0, -2.0)
        a = eftweights.polynomial(values, np.stack([self.ratio(v) for v in values], axis=1))
        norm = (abs(self.s) ** 2).sum(axis=1)
        np.testing.assert_allclose(a[:, 0], 1.0)
        np.testing.assert_allclose(a[:, 1], 2 * (self.s.conj() * self.p).real.sum(axis=1) / norm, rtol=1e-9, atol=1e-9)
        np.testing.assert_allclose(a[:, 2], ((abs(self.p) ** 2).sum(axis=1)
                                             + 2 * (self.s.conj() * self.q).real.sum(axis=1)) / norm, rtol=1e-9, atol=1e-9)
        np.testing.assert_allclose(a[:, 6], (abs(self.u) ** 2).sum(axis=1) / norm, rtol=1e-8, atol=1e-9)
        # a value not used in the fit
        np.testing.assert_allclose(eftweights.evaluate(a, 1.3), self.ratio(1.3), rtol=1e-9)
        np.testing.assert_allclose(eftweights.evaluate(a, 0.01, order=1), 1 + 0.01 * a[:, 1])

    def test_mixed(self):
        v6, v2 = (1.0, -1.0, 0.5, -0.5, 2.0, -2.0), (1.0, -1.0)
        a1 = eftweights.polynomial(v6, np.stack([self.ratio(v) for v in v6], axis=1))
        a2 = eftweights.polynomial(v2, np.stack([self.ratio(0.0, v) for v in v2], axis=1))
        diag = eftweights.polynomial(v6, np.stack([self.ratio(v, v) for v in v6], axis=1))
        truth = 2 * (self.p.conj() * self.d).real.sum(axis=1) / (abs(self.s) ** 2).sum(axis=1)
        np.testing.assert_allclose(eftweights.mixedQuadratic(a1, a2, diag), truth, rtol=1e-8, atol=1e-9)
        # the four-corner combination is not the mixed term when c1 enters more than once
        corner = (self.ratio(1, 1) - self.ratio(1, -1) - self.ratio(-1, 1) + self.ratio(-1, -1)) / 4
        self.assertGreater(np.abs(corner - truth).max(), 0.1)

    def test_meanAt(self):
        # x = +1 or -1 with weight 1 + c x: mean = c, slope 1; with the quadratic term 1 + c x + c^2: c / (1 + c^2)
        x = np.array([1.0, -1.0] * 10)
        a = np.stack([np.ones(20), x, np.ones(20)], axis=1)
        sx, sn = (a * x[:, None]).sum(axis=0), a.sum(axis=0)
        self.assertAlmostEqual(eftweights.meanAt(sx[:2], sn[:2], 0.3), 0.3)
        self.assertAlmostEqual(eftweights.meanAt(sx, sn, 0.3), 0.3 / 1.09)
        self.assertAlmostEqual(eftweights.slopeAtZero(sx, sn), 1.0)

    def test_values(self):
        with self.assertRaises(ValueError):
            eftweights.polynomial((1.0, 1.0), np.ones((3, 2)))
        with self.assertRaises(ValueError):
            eftweights.polynomial((1.0, 0.0), np.ones((3, 2)))


if __name__ == '__main__':
    unittest.main()
