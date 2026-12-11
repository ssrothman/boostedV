"""Known answers of polar.pairEstimators (two-point estimators with energy power n)."""
import unittest

import numpy as np

from bvana import polar, spin


def twoBody(gamma, cosStar, phiStar, m=80.4):
    """(z, theta, phi, scale) of a massless two-body decay boosted along the axis, flat over the two partons."""
    beta = np.sqrt(1 - 1 / gamma ** 2)
    sinStar = np.sqrt(1 - cosStar ** 2)
    out = []
    for sign in (1, -1):
        pz = gamma * m / 2 * (beta + sign * cosStar)
        pt = m / 2 * sinStar
        out.append((gamma * m / 2 * (1 + sign * beta * cosStar), np.arctan2(pt, pz),
                    phiStar + (0 if sign == 1 else np.pi)))
    z, theta, phi = (np.stack(c, axis=1).ravel() for c in zip(*out))
    return z, theta, phi, gamma / 2 * np.ones(len(cosStar))


class TestTwoBody(unittest.TestCase):
    def test_values(self):
        rng = np.random.default_rng(1)
        for gamma in (2.0, 4.0, 10.0):
            beta = np.sqrt(1 - 1 / gamma ** 2)
            cosStar, phiStar = rng.uniform(-0.6, 0.6, 50), rng.uniform(-np.pi, np.pi, 50)
            z, theta, phi, scale = twoBody(gamma, cosStar, phiStar)
            off = np.arange(0, 101, 2)
            z1z2 = (1 - beta ** 2 * cosStar ** 2) / 4
            u = np.sqrt(1 - cosStar ** 2) / (1 - beta ** 2 * cosStar ** 2)
            for n in (0.5, 1.0, 2.0):
                g = polar.pairEstimators(z, theta, phi, scale, n=n, charge=np.tile([2 / 3, 1 / 3], 50), offsets=off)
                b = np.searchsorted(polar.U_EDGES, u, side='right') - 1
                want = np.zeros((50, len(polar.U_EDGES) - 1))
                want[np.arange(50), b] = 2 * z1z2 ** n
                zs = (1 + np.array([[1], [-1]]) * beta * cosStar) / 2
                want[:, 0] += (zs ** (2 * n)).sum(axis=0)
                np.testing.assert_allclose(g['E2C'], want, atol=1e-12)
                np.testing.assert_allclose(g['A'].sum(axis=1), 2 * z1z2 ** n * np.exp(2j * phiStar), atol=1e-12)
                np.testing.assert_allclose(g['A2'] / g['S2'], np.exp(2j * phiStar), atol=1e-12)
                np.testing.assert_allclose(g['D'], beta * cosStar * np.exp(1j * phiStar), atol=1e-12)
                np.testing.assert_allclose(g['Qdip'], 1 / 3 * np.exp(1j * phiStar), atol=1e-12)
            g = polar.pairEstimators(z, theta, phi, scale, offsets=off)
            np.testing.assert_allclose(2 * g['S1'] ** 2 / g['S2'], 1 - beta ** 2 * cosStar ** 2, atol=1e-12)


class TestThreeParticles(unittest.TestCase):
    def test_byHand(self):
        # z = (0.5, 0.3, 0.2) at r = (0.1, 0), (0, 0.2), (-0.1, -0.1): distances sqrt(0.05), sqrt(0.05), sqrt(0.10);
        # with scale 5, u = 1.118, 1.118, 1.581 (bins 4, 4, 6)
        r = np.array([0.1 + 0j, 0.2j, -0.1 - 0.1j])
        g = polar.pairEstimators(np.array([5.0, 3.0, 2.0]), np.arcsin(np.abs(r)), np.angle(r), np.array([5.0]))
        self.assertAlmostEqual(g['S1'][0], 2 * (0.25 * np.sqrt(0.05) + 0.06 * np.sqrt(0.10)))
        self.assertAlmostEqual(g['S2'][0], 0.037)
        self.assertAlmostEqual(g['A2'][0], -0.0126 + 0.0032j)
        want = np.zeros(9)
        want[0], want[4], want[6] = 0.38, 0.5, 0.12
        np.testing.assert_allclose(g['E2C'][0], want, atol=1e-15)
        # the pair phases: (r1 - r2)^2 / 0.05, (r1 - r3)^2 / 0.05, (r2 - r3)^2 / 0.10
        self.assertAlmostEqual(g['A'][0, 4], 2 * (0.15 * (-0.6 - 0.8j) + 0.10 * (0.6 + 0.8j)))
        self.assertAlmostEqual(g['A'][0, 6], 2 * 0.06 * (-0.8 + 0.6j))


def randomJets(rng, sizes):
    off = np.concatenate([[0], np.cumsum(sizes)])
    k = off[-1]
    return rng.uniform(0.1, 5, k), rng.uniform(0.01, 0.3, k), rng.uniform(-np.pi, np.pi, k), off


class TestIdentities(unittest.TestCase):
    def test_centroid(self):
        # at n = 1 the pair moments are the one-point moments about the energy centroid
        rng = np.random.default_rng(2)
        sizes = rng.integers(3, 61, 40)
        z, theta, phi, off = randomJets(rng, sizes)
        g = polar.pairEstimators(z, theta, phi, np.ones(40), offsets=off)
        for k in range(40):
            sl = slice(off[k], off[k + 1])
            zn = z[sl] / z[sl].sum()
            r = np.sin(theta[sl]) * np.exp(1j * phi[sl])
            c = r - np.sum(zn * r)
            self.assertAlmostEqual(g['S2'][k], 2 * np.sum(zn * np.abs(c) ** 2))
            self.assertAlmostEqual(g['A2'][k], 2 * np.sum(zn * c ** 2))
            self.assertAlmostEqual(g['E2C'][k].sum(), 1.0)

    def test_massSumRule(self):
        # with the scale from the mass of the same massless particles, sum of w u^2 = 1/2 up to small-angle terms
        rng = np.random.default_rng(3)
        sizes = rng.integers(3, 61, 20)
        z, theta, phi, off = randomJets(rng, sizes)
        scale = np.empty(20)
        for k in range(20):
            sl = slice(off[k], off[k + 1])
            n = np.stack([np.sin(theta[sl]) * np.cos(phi[sl]), np.sin(theta[sl]) * np.sin(phi[sl]), np.cos(theta[sl])])
            P = (z[sl] * n).sum(axis=1)
            scale[k] = z[sl].sum() / (2 * np.sqrt(z[sl].sum() ** 2 - P @ P))
        g = polar.pairEstimators(z, theta, phi, scale, offsets=off)
        np.testing.assert_allclose(g['S2'] * scale ** 2, 0.5, rtol=0.03)

    def test_collinearSplitting(self):
        rng = np.random.default_rng(4)
        z, theta, phi, off = randomJets(rng, [12])
        q = rng.integers(-1, 2, 12).astype(float)
        split = [np.concatenate([[0.3 * v[0], 0.7 * v[0]] if scale else [v[0], v[0]], v[1:]])
                 for v, scale in ((z, True), (theta, False), (phi, False), (q, False))]
        change = {}
        for n in (0.5, 1.0, 2.0):
            a = polar.pairEstimators(z, theta, phi, np.array([3.0]), n=n, charge=q)
            b = polar.pairEstimators(*split[:3], np.array([3.0]), n=n, charge=split[3])
            change[n] = {k: np.max(np.abs(a[k] - b[k])) / np.max(np.abs(a[k])) for k in a}
        for k in ('E2C', 'A', 'S1', 'S2', 'A2'):
            self.assertLess(change[1.0][k], 1e-12)
            self.assertGreater(change[0.5][k], 1e-3)
            self.assertGreater(change[2.0][k], 1e-3)
        self.assertGreater(change[1.0]['D'], 1e-3)


class TestSubjets(unittest.TestCase):
    def setUp(self):
        # W of 300 GeV momentum in a general direction, decaying to massless a, b with a at (theta*, phi*) in the
        # helicity frame (z = W direction, x toward the beam on the W side)
        rng = np.random.default_rng(5)
        n = 200
        self.cos, self.phi = rng.uniform(-1, 1, n), rng.uniform(-np.pi, np.pi, n)
        z = rng.normal(size=(3, n))
        z /= np.linalg.norm(z, axis=0)
        beam = np.stack([np.zeros(n), np.zeros(n), np.where(z[2] < 0, -1.0, 1.0)])
        x = beam - np.sum(beam * z, axis=0) * z
        x /= np.linalg.norm(x, axis=0)
        y = np.cross(z, x, axis=0)
        sin = np.sqrt(1 - self.cos ** 2)
        k = 40.2 * (sin * np.cos(self.phi) * x + sin * np.sin(self.phi) * y + self.cos * z)
        beta = 300.0 / np.hypot(300.0, 80.4) * z
        rest = np.concatenate([np.full((1, n), 40.2), k])
        self.pa = spin.boost(rest, -beta)
        self.pb = spin.boost(np.concatenate([rest[:1], -k]), -beta)

    def test_angles(self):
        g = polar.subjetEstimators(self.pa, self.pb)
        sin = np.sqrt(1 - self.cos ** 2)
        np.testing.assert_allclose(g['P2'], 1.5 * self.cos ** 2 - 0.5, atol=1e-9)
        np.testing.assert_allclose(g['cos2phi'] + 1j * g['sin2phi'], sin ** 2 * np.exp(2j * self.phi), atol=1e-9)
        np.testing.assert_allclose(g['D_cos'] + 1j * g['D_sin'], self.cos * np.exp(1j * self.phi), atol=1e-9)
        np.testing.assert_allclose(g['sDcos'] + 1j * g['sDsin'], sin * self.cos * np.exp(1j * self.phi), atol=1e-9)

    def test_parity(self):
        qa, qb = np.full(200, 2 / 3), np.full(200, 1 / 3)
        g = polar.subjetEstimators(self.pa, self.pb, qa, qb)
        swapped = polar.subjetEstimators(self.pb, self.pa, qb, qa)
        charges = polar.subjetEstimators(self.pa, self.pb, qb, qa)
        for k in g:
            np.testing.assert_allclose(swapped[k], g[k], atol=1e-9)
            np.testing.assert_allclose(charges[k], -g[k] if k.startswith('Q') else g[k], atol=1e-9)
        np.testing.assert_allclose(g['Qcos'], self.cos, atol=1e-9)
        np.testing.assert_allclose(g['Qdip_cos'] + 1j * g['Qdip_sin'],
                                   np.sqrt(1 - self.cos ** 2) * np.exp(1j * self.phi), atol=1e-9)

    def test_charge(self):
        # energies (4, 4, 1) with charges (+1, -1, +1) at kappa = 0.5: 2/3 - 2/3 + 1/3; second group one particle
        q = polar.subjetCharge(np.array([4.0, 4.0, 1.0, 7.0]), np.array([1.0, -1.0, 1.0, -1 / 3]), np.array([0, 3, 4]))
        np.testing.assert_allclose(q, [1 / 3, -1 / 3], atol=1e-15)


if __name__ == '__main__':
    unittest.main()
