"""Tests of bvana.neutrino (python -m unittest tests.test_neutrino from analysis/, dev env)."""
import unittest

import numpy as np

from bvana import neutrino, polar


def onShellW(rng, n, mW):
    """Massless lepton and neutrino of on-shell W of mass mW with random boosts and decay angles."""
    th, ph = np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)
    pt, eta, vphi = rng.uniform(20, 800, n), rng.uniform(-2.5, 2.5, n), rng.uniform(-np.pi, np.pi, n)
    (lx, ly, lz, le), (nx, ny, nz, ne) = polar.boostedPair(th, ph, mW, pt, eta, vphi)
    return np.stack([le, lx, ly, lz]), np.stack([ne, nx, ny, nz])


class TestSolutions(unittest.TestCase):
    def test_one_solution_is_true(self):
        rng = np.random.default_rng(2)
        lep, nu = onShellW(rng, 20000, 80.3692)
        pz1, pz2, cplx = neutrino.solutions(lep, nu[1], nu[2])
        self.assertLess(cplx.mean(), 1e-3)                      # on shell: mT <= mW, real up to rounding
        err = np.minimum(np.abs(pz1 - nu[3]), np.abs(pz2 - nu[3])) / (1 + np.abs(nu[3]))
        self.assertLess(np.max(err[~cplx]), 1e-6)
        # wrong W mass: the true pz is no longer a solution
        q1, q2, _ = neutrino.solutions(lep, nu[1], nu[2], mW=70.0)
        self.assertGreater(np.median(np.minimum(np.abs(q1 - nu[3]), np.abs(q2 - nu[3]))), 1.0)
        # both solutions give the W mass when real
        for z in (pz1, pz2):
            m = neutrino.mass(lep + neutrino.p4(nu[1], nu[2], z))
            np.testing.assert_allclose(m[~cplx], 80.3692, rtol=1e-6)

    def test_complex_real_part(self):
        rng = np.random.default_rng(3)
        lep, nu = onShellW(rng, 5000, 80.3692)
        # a larger MET makes mT exceed mW: complex, both returned values equal the real part
        pz1, pz2, cplx = neutrino.solutions(lep, 3 * nu[1], 3 * nu[2])
        self.assertGreater(cplx.mean(), 0.1)
        np.testing.assert_allclose(pz1[cplx], pz2[cplx])

    def test_choose_top(self):
        rng = np.random.default_rng(4)
        lep, nu = onShellW(rng, 2000, 80.3692)
        pz1, pz2, cplx = neutrino.solutions(lep, nu[1], nu[2])
        # a b quark such that the true solution gives exactly mTop: the 'top' method must pick it
        W = lep + nu
        b = np.stack([np.full(2000, 60.0), np.zeros(2000), np.zeros(2000), np.zeros(2000)])
        mTop = neutrino.mass(W + b)
        z = neutrino.choose(lep, nu[1], nu[2], 'top', b=b, mTop=mTop)
        ok = ~cplx & (np.abs(pz1 - pz2) > 1)
        np.testing.assert_allclose(z[ok], nu[3][ok], rtol=1e-6, atol=1e-6)
        small = neutrino.choose(lep, nu[1], nu[2], 'small')
        np.testing.assert_array_equal(np.abs(small) <= np.maximum(np.abs(pz1), np.abs(pz2)), True)


if __name__ == '__main__':
    unittest.main()
