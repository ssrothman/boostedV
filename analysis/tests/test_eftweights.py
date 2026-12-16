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

    def test_wtb(self):
        # tree-level SM values quoted in arXiv:1005.5382 for mt = 175, MW = 80.4, mb = 4.8 (they keep mb^2 terms of
        # order 1e-3, which Eq. (5) drops): F0 = 0.7025, F- = 0.2971, F+ = 0.000359, FN0 = 0.1487
        kw = dict(mt=175.0, mW=80.4, mb=4.8)
        F, rate = eftweights.wtbHelicityFractions(**kw)
        np.testing.assert_allclose(F, [0.7025, 0.000359, 0.2971], atol=1.5e-3)
        self.assertAlmostEqual(rate, 1.0)
        A0, B0, B1, D1 = eftweights.wtbFormFactors(**kw)
        self.assertAlmostEqual(B0 / (A0 + 2 * B0), 0.1487, delta=1e-3)
        self.assertEqual(D1, 0.0)
        # massless b, real gR: helicity amplitudes (mt/MW - gR) and sqrt(2) (1 - gR mt/MW), no right-handed W
        a, g = 172.5 / 80.399, 0.0857
        F, rate = eftweights.wtbHelicityFractions(gR=g)
        lon, left = (a - g) ** 2, 2 * (1 - g * a) ** 2
        np.testing.assert_allclose(F, [lon / (lon + left), 0.0, left / (lon + left)], atol=1e-12)
        self.assertAlmostEqual(rate, (lon + left) / (a ** 2 + 2))
        # an imaginary gR changes the fractions only quadratically and gives D1 linear in it
        Fp, _ = eftweights.wtbHelicityFractions(gR=0.01j)
        Fm, _ = eftweights.wtbHelicityFractions(gR=-0.01j)
        np.testing.assert_allclose(Fp, Fm, atol=1e-15)
        self.assertAlmostEqual(eftweights.wtbFormFactors(gR=0.01j)[3], 2 * a * 0.01 * (1 - 1 / a ** 2))

    def test_wtbArrays(self):
        # SM, massless b: F0 = mt^2 / (mt^2 + 2 mW^2), F+ = 0, width ratio 1, per event for array masses
        mt, mW = np.array([172.5, 172.5, 160.0]), np.array([80.399, 80.399, 79.0])
        F, rate = eftweights.wtbHelicityFractions(mt=mt, mW=mW)
        self.assertEqual(F.shape, (3, 3))
        np.testing.assert_allclose(F[0], mt ** 2 / (mt ** 2 + 2 * mW ** 2), rtol=1e-12)
        np.testing.assert_allclose(F[1], 0.0, atol=1e-15)
        np.testing.assert_allclose(rate, 1.0, rtol=1e-12)
        # with a coupling (two identical events and a third): each column is the scalar result at its masses
        F, rate = eftweights.wtbHelicityFractions(gR=0.0857, mt=mt, mW=mW)
        single = [eftweights.wtbHelicityFractions(gR=0.0857, mt=t, mW=w) for t, w in zip(mt, mW)]
        np.testing.assert_allclose(F.sum(axis=0), 1.0, rtol=1e-12)
        np.testing.assert_allclose(F, np.stack([s[0] for s in single], axis=1), rtol=1e-12)
        np.testing.assert_allclose(rate, [s[1] for s in single], rtol=1e-12)

    def test_ttbarLinear(self):
        # massless top, one chirality pair (RR or LL: cV = cA = c/2; LR: cV = -cA = c/2): the contact term rescales
        # one of the four helicity amplitudes of gluon exchange by (1 + c s / gs^2), whose share of the rate is
        # (1 +- cos)^2 / (4 (1 + cos^2))
        s, al = 4e6, 0.1
        cos = np.array([-0.9, -0.3, 0.0, 0.5, 0.8])
        gs2 = 4 * np.pi * al
        for sign in (1, -1):
            got = eftweights.ttbarLinear(s, cos, al, False, cV=0.5, cA=0.5 * sign, mt=1e-3)
            np.testing.assert_allclose(got, 2 * s * 1e-6 / gs2 * (1 + sign * cos) ** 2 / (4 * (1 + cos ** 2)),
                                       rtol=1e-6)
        # chromomagnetic term at threshold: the SM angular factors are 1 (q qbar) and 1/2 (gg)
        mt, v = 172.5, 246.22
        base = 4 * np.sqrt(2) * v * mt / np.sqrt(gs2) * 1e-6
        self.assertAlmostEqual(float(eftweights.ttbarLinear(4 * mt ** 2, 0.3, al, False, chg=1.0)), base)
        self.assertAlmostEqual(float(eftweights.ttbarLinear(4 * mt ** 2, 0.3, al, True, chg=1.0)), 2 * base)
        # gg is blind to the four-quark terms, and the axial term is odd in cos
        self.assertEqual(float(eftweights.ttbarLinear(3e5, 0.4, al, True, cV=1.0, cA=1.0)), 0.0)
        odd = eftweights.ttbarLinear(3e5, np.array([0.4, -0.4]), al, False, cA=1.0)
        self.assertAlmostEqual(odd[0], -odd[1])
        self.assertGreater(odd[0], 0)

    def test_values(self):
        with self.assertRaises(ValueError):
            eftweights.polynomial((1.0, 1.0), np.ones((3, 2)))
        with self.assertRaises(ValueError):
            eftweights.polynomial((1.0, 0.0), np.ones((3, 2)))


if __name__ == '__main__':
    unittest.main()
