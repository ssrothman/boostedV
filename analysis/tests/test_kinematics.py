"""Tests of bvana.kinematics (python -m unittest tests.test_kinematics from analysis/, dev env)."""
import unittest

import numpy as np

from bvana import kinematics, spin


class TestDeltaR(unittest.TestCase):
    def test_analytic(self):
        # across the phi = +-pi seam dphi is 0.2, not 2 pi - 0.2; a phi difference of 4 wraps to 2 pi - 4
        eta1 = np.array([0.0, 1.0, -1.0])
        phi1 = np.array([np.pi - 0.1, 0.5, 0.0])
        eta2 = np.array([0.0, 4.0, -1.0])
        phi2 = np.array([-np.pi + 0.1, 4.5, -3.0])
        expect = np.array([0.2, np.hypot(3.0, 2 * np.pi - 4.0), 3.0])
        np.testing.assert_allclose(kinematics.deltaR(eta1, phi1, eta2, phi2), expect, rtol=0, atol=1e-12)
        np.testing.assert_allclose(kinematics.deltaR(eta2, phi2, eta1, phi1), expect, rtol=0, atol=1e-12)


class TestPtEtaPhiM(unittest.TestCase):
    def test_inverse_of_p4(self):
        rng = np.random.default_rng(3)
        n = 1000
        pt, eta = rng.uniform(1, 1000, n), rng.uniform(-5, 5, n)
        phi, m = rng.uniform(-np.pi, np.pi, n), rng.uniform(0, 200, n)
        out = kinematics.ptEtaPhiM(spin.p4(pt, eta, phi, m))
        for got, want, tol in zip(out, (pt, eta, phi, m), (1e-9, 1e-9, 1e-12, 1e-4)):
            np.testing.assert_allclose(got, want, rtol=tol, atol=tol)

    def test_rapidity(self):
        # y = eta for massless vectors; a boost along z by beta adds artanh(beta) to y whatever the mass
        rng = np.random.default_rng(4)
        n = 1000
        pt, eta, phi = rng.uniform(1, 500, n), rng.uniform(-4, 4, n), rng.uniform(-np.pi, np.pi, n)
        np.testing.assert_allclose(kinematics.rapidity(spin.p4(pt, eta, phi, 0 * pt)), eta, atol=1e-9)
        P = spin.p4(pt, eta, phi, rng.uniform(1, 200, n))
        beta = 0.6
        g = 1 / np.sqrt(1 - beta ** 2)
        Q = np.array([g * (P[0] + beta * P[3]), P[1], P[2], g * (P[3] + beta * P[0])])
        np.testing.assert_allclose(kinematics.rapidity(Q) - kinematics.rapidity(P), np.arctanh(beta), atol=1e-9)

    def test_massless_rounding(self):
        # a massless vector whose E^2 - p^2 rounds below zero has mass 0, not nan
        P = np.array([[np.nextafter(5.0, 0)], [3.0], [4.0], [0.0]])
        self.assertEqual(kinematics.ptEtaPhiM(P)[3][0], 0.0)


if __name__ == '__main__':
    unittest.main()
