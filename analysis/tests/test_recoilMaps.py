"""Known-answer tests of analysis/studies/vpol/recoilMaps.py (python -m unittest tests.test_recoilMaps from analysis/,
dev env): the minimal rotation against Rodrigues' formula, the dipole map against the decay angles it must keep, its
limits (parallel parents: the pure boost), the production tilt on a decay along the old axis, the Gram residual against
a random Lorentz transformation, and the reweighting to another sample's cells against a function of the cell."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import recoilMaps as rm  # noqa: E402
from bvana import spin  # noqa: E402


def massive(rng, n, m, pmax=400.0):
    p = rng.normal(size=(3, n)) * pmax / 2
    return np.concatenate([np.sqrt(np.sum(p ** 2, axis=0) + m ** 2)[None], p])


def decay(rng, parent, m1, m2):
    """Two-body decay products of parent (isotropic in its rest frame), in the lab."""
    M = np.sqrt(rm.mass2(parent))
    n = parent.shape[1]
    q = np.sqrt((M ** 2 - (m1 + m2) ** 2) * (M ** 2 - (m1 - m2) ** 2)) / (2 * M)
    u = rng.normal(size=(3, n))
    u /= np.linalg.norm(u, axis=0)
    a = np.concatenate([np.sqrt(q ** 2 + m1 ** 2)[None], q * u])
    return spin.boost(a, -parent[1:] / parent[0])


def herwigPhi(V, f):
    """Azimuth of f in V's rest frame about the minimal-rotation x axis (Herwig's frame)."""
    Q = rm.restVector(f, V)
    return np.arctan2(Q[2], Q[1])


class MinRotation(unittest.TestCase):
    def test_rodrigues(self):
        rng = np.random.default_rng(1)
        p = rng.normal(size=(3, 50))
        R = rm.minRotation(p)
        n = p / np.linalg.norm(p, axis=0)
        for k in range(50):
            z = np.array([0, 0, 1.0])
            axis = np.cross(z, n[:, k])
            s, c = np.linalg.norm(axis), n[2, k]
            K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]]) / s
            Rr = np.eye(3) + s * K + (1 - c) * K @ K
            np.testing.assert_allclose(R[:, :, k], Rr, atol=1e-12)


class DipoleCarry(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(2)
        self.old = massive(rng, 200, 80.4)
        self.new = massive(rng, 200, 80.4)
        self.f = decay(rng, self.old, 0.0, 0.0)
        self.fb = self.old - self.f

    def test_keeps_lab_helicity_theta_and_herwig_phi(self):
        g = rm.dipoleCarry(self.f, self.old, self.new)
        t0, _ = spin.helicityAnglesP4(self.old, self.f)
        t1, _ = spin.helicityAnglesP4(self.new, g)
        np.testing.assert_allclose(t1, t0, atol=1e-9)
        d = np.angle(np.exp(1j * (herwigPhi(self.new, g) - herwigPhi(self.old, self.f))))
        np.testing.assert_allclose(d, 0, atol=1e-9)

    def test_our_phi_turns_against_the_parent_azimuth(self):
        g = rm.dipoleCarry(self.f, self.old, self.new)
        same = np.sign(self.old[3]) == np.sign(self.new[3])
        _, p0 = spin.helicityAnglesP4(self.old, self.f)
        _, p1 = spin.helicityAnglesP4(self.new, g)
        dV = np.arctan2(self.new[2], self.new[1]) - np.arctan2(self.old[2], self.old[1])
        d = np.angle(np.exp(1j * (p1 - p0 + dV)))
        np.testing.assert_allclose(d[same], 0, atol=1e-9)
        # our x axis points toward the beam on the parent's side, so it flips by pi with the sign of p_z
        np.testing.assert_allclose(np.abs(d[~same]), np.pi, atol=1e-9)
        self.assertGreater((~same).sum(), 10)
        self.assertGreater(np.abs(np.angle(np.exp(1j * (p1 - p0))))[same].mean(), 0.3)   # not trivially 0

    def test_children_sum_to_the_new_parent(self):
        g, gb = rm.dipoleCarry(self.f, self.old, self.new), rm.dipoleCarry(self.fb, self.old, self.new)
        np.testing.assert_allclose(g + gb, self.new, rtol=1e-10, atol=1e-8)

    def test_new_parent_takes_the_old_mass(self):
        heavier = massive(np.random.default_rng(7), 200, 85.0)
        g = rm.dipoleCarry(self.f, self.old, heavier) + rm.dipoleCarry(self.fb, self.old, heavier)
        np.testing.assert_allclose(g[1:], heavier[1:], rtol=1e-10, atol=1e-8)
        np.testing.assert_allclose(np.sqrt(rm.mass2(g)), 80.4, rtol=1e-9)

    def test_parallel_parent_is_the_pure_boost(self):
        par = np.concatenate([np.sqrt(np.sum((1.7 * self.old[1:]) ** 2, axis=0) + rm.mass2(self.old))[None],
                              1.7 * self.old[1:]])
        np.testing.assert_allclose(rm.dipoleCarry(self.f, self.old, par), rm.pureBoostCarry(self.f, self.old, par),
                                   atol=1e-9)

    def test_lab_z_rotation_of_the_parent(self):
        # D = Rz(a) R_p(-a) for a parent turned about the lab z axis (not Rz(a)); D = R for a turn about z x p
        a = 0.3
        c, s = np.cos(a), np.sin(a)
        Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        n = self.old.shape[1]
        rot = lambda R, P: np.concatenate([P[:1], np.einsum('ij,jn->in', R, P[1:])])  # noqa: E731
        p = self.old[1:] / np.linalg.norm(self.old[1:], axis=0)
        K = lambda u: np.array([[np.zeros(n), -u[2], u[1]], [u[2], np.zeros(n), -u[0]],  # noqa: E731
                                [-u[1], u[0], np.zeros(n)]])
        rodr = lambda u, ang: (np.eye(3)[:, :, None] + np.sin(ang) * K(u)  # noqa: E731
                               + (1 - np.cos(ang)) * np.einsum('ijn,jkn->ikn', K(u), K(u)))
        g = rm.dipoleCarry(self.f, self.old, rot(Rz, self.old))
        want = rot(Rz, np.concatenate([self.f[:1], rm.rotate(rodr(p, -a), self.f[1:])]))
        np.testing.assert_allclose(g, want, atol=1e-8)
        ax = np.cross(np.array([0, 0, 1.0])[:, None], p, axis=0)
        ax /= np.linalg.norm(ax, axis=0)
        Rx = rodr(ax, a)
        h = rm.dipoleCarry(self.f, self.old, np.concatenate([self.old[:1], rm.rotate(Rx, self.old[1:])]))
        np.testing.assert_allclose(h, np.concatenate([self.f[:1], rm.rotate(Rx, self.f[1:])]), atol=1e-8)

    def test_turned_parent_is_not_the_pure_boost(self):
        a, b = rm.dipoleCarry(self.f, self.old, self.new), rm.pureBoostCarry(self.f, self.old, self.new)
        self.assertGreater(rm.residual(a, b).mean(), 1e-2)


class ProductionTilt(unittest.TestCase):
    def test_top_frame_angle_is_the_angle_to_the_carried_back_axis(self):
        rng = np.random.default_rng(5)
        t1, t2 = massive(rng, 300, 172.5, 200), massive(rng, 300, 172.5, 200)
        W1 = decay(rng, t1, 80.4, 4.7)
        f1 = decay(rng, W1, 0.0, 0.0)
        Wa, tilt = rm.dipoleProductionTilt(t1, W1, t2)
        fa = rm.dipoleCarry(f1, W1, Wa)
        cNew = np.cos(spin.helicityAnglesP4(Wa, fa, t2)[0])
        axis = rm.dipoleCarry(t2, Wa, W1)       # the new top carried back into the frame of W1
        np.testing.assert_allclose(cNew, -np.cos(rm.angleInRest(f1, axis, W1)), atol=1e-9)
        self.assertGreater(np.median(tilt), 1e-3)

    def test_decay_along_the_old_axis_ends_at_the_tilt(self):
        # f along the W direction in the old top frame (cos theta* = 1): after the maps cos theta* = cos(tilt)
        rng = np.random.default_rng(7)
        t1, t2 = massive(rng, 300, 172.5, 200), massive(rng, 300, 172.5, 200)
        W1 = decay(rng, t1, 80.4, 4.7)
        beta = W1[1:] / W1[0]
        u = spin.boost(t1, beta)[1:]
        u /= np.linalg.norm(u, axis=0)
        f1 = spin.boost(np.concatenate([np.full((1, 300), 40.0), -40.0 * u]), -beta)
        Wa, tilt = rm.dipoleProductionTilt(t1, W1, t2)
        cNew = np.cos(spin.helicityAnglesP4(Wa, rm.dipoleCarry(f1, W1, Wa), t2)[0])
        np.testing.assert_allclose(cNew, np.cos(tilt), atol=1e-9)
        self.assertGreater(np.median(tilt), 1e-2)

    def test_no_recoil_no_tilt(self):
        rng = np.random.default_rng(6)
        t1 = massive(rng, 50, 172.5)
        W1 = decay(rng, t1, 80.4, 4.7)
        np.testing.assert_allclose(rm.dipoleProductionTilt(t1, W1, t1)[1], 0, atol=2e-7)


class RescaleInRest(unittest.TestCase):
    def test_masses_and_direction(self):
        rng = np.random.default_rng(10)
        t = massive(rng, 100, 172.5)
        W = decay(rng, t, 80.4, 4.18)
        W2 = rm.rescaleInRest(W, t, 4.085)
        np.testing.assert_allclose(np.sqrt(rm.mass2(t - W2)), 4.085, rtol=1e-7)
        np.testing.assert_allclose(np.sqrt(rm.mass2(W2)), 80.4, rtol=1e-9)
        np.testing.assert_allclose(rm.angleInRest(W2, W, t), 0, atol=2e-7)
        np.testing.assert_allclose(rm.rescaleInRest(W, t, 4.18), W, rtol=1e-9, atol=1e-7)


class Gram(unittest.TestCase):
    def test_lorentz_transformation_keeps_it(self):
        rng = np.random.default_rng(3)
        t = massive(rng, 100, 172.5)
        W = decay(rng, t, 80.4, 4.7)
        f = decay(rng, W, 0.0, 0.0)
        b1 = rng.uniform(-0.5, 0.5, size=(3, 100))
        R = rm.minRotation(rng.normal(size=(3, 100)))
        L = lambda P: spin.boost(np.concatenate([P[:1], rm.rotate(R, P[1:])]), b1)  # noqa: E731
        np.testing.assert_allclose(rm.gramResidual([t, W, f], [L(t), L(W), L(f)]), 0, atol=1e-10)

    def test_two_dipole_maps_break_it(self):
        rng = np.random.default_rng(4)
        t, t2 = massive(rng, 100, 172.5), massive(rng, 100, 172.5)
        W = decay(rng, t, 80.4, 4.7)
        f = decay(rng, W, 0.0, 0.0)
        W2 = rm.dipoleCarry(W, t, t2)
        f2 = rm.dipoleCarry(f, W, W2)
        self.assertGreater(np.median(rm.gramResidual([t, W, f], [t2, W2, f2])), 1e-4)


if __name__ == '__main__':
    unittest.main()


class Reweighting(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(11)
        self.a = [rng.uniform(0, 10, 20000), rng.normal(size=20000)]
        self.b = [rng.uniform(0, 10, 5000) ** 1.5 / 10 ** 0.5, rng.normal(0.7, 1, 5000)]
        self.edges = [np.linspace(0, 10, 6), np.array([-9, -1, 0, 1, 9.0])]

    def test_cell_function_takes_the_reference_mean(self):
        # x a function of the cell only: the reweighted mean is the reference's mean of it, exactly
        ca, n = rm.cellIndex(self.a, self.edges)
        cb, _ = rm.cellIndex(self.b, self.edges)
        value = np.sin(np.arange(n)) + 2
        m, e = rm.reweightedMean(value[ca], ca, cb, n)
        self.assertAlmostEqual(m, value[cb].mean(), places=12)
        self.assertGreater(e, 0)

    def test_onto_itself_is_the_plain_mean(self):
        ca, n = rm.cellIndex(self.a, self.edges)
        x = self.a[1] ** 2
        m, e = rm.reweightedMean(x, ca, ca, n)
        self.assertAlmostEqual(m, x.mean(), places=12)
        self.assertAlmostEqual(e, x.std() / np.sqrt(len(x)), places=12)

    def test_cell_index_is_row_major(self):
        idx, n = rm.cellIndex([np.array([0.5, 9.5, 12.0]), np.array([-2.0, 0.5, 50.0])], self.edges)
        self.assertEqual(n, 20)
        np.testing.assert_array_equal(idx, [0 * 4 + 0, 4 * 4 + 2, 4 * 4 + 3])


class AzimuthEfficiency(unittest.TestCase):
    """An efficiency injected as a function of the azimuth in two cells (uniform azimuth)."""
    def setUp(self):
        rng = np.random.default_rng(5)
        n = 4000000
        self.cells = rng.integers(0, 2, n)
        self.phi = rng.uniform(-np.pi, np.pi, n)
        self.shape = 1 + 0.3 * np.cos(2 * self.phi) - 0.1 * np.sin(self.phi)
        self.passed = rng.uniform(size=n) < np.where(self.cells == 0, 0.3, 0.2) * self.shape
        self.flatPassed = rng.uniform(size=n) < np.where(self.cells == 0, 0.3, 0.2)

    def test_injected_modulation_is_recovered(self):
        r = rm.azimuthEfficiency(self.cells, self.phi, self.passed, 2)
        truth = np.zeros(8)
        truth[1], truth[2] = -0.1, 0.3   # b1, a2
        pull = (r['relative'] - truth) / r['relativeSigma']
        self.assertLess(np.max(np.abs(pull)), 4, pull)
        self.assertLess(r['relativeSigma'][2], 0.002)

    def test_flat_efficiency_has_chi2_per_ndf_one(self):
        cells = self.cells * 25 + np.arange(len(self.cells)) % 25   # 50 cells: 750 degrees of freedom
        r = rm.azimuthEfficiency(cells, self.phi, self.flatPassed, 50)
        self.assertEqual(r['ndf'], 750)
        self.assertLess(abs(r['chi2'] / r['ndf'] - 1), 5 * np.sqrt(2 / r['ndf']))
        rm_ = rm.azimuthEfficiency(self.cells, self.phi, self.passed, 2)
        self.assertGreater(rm_['chi2'] / rm_['ndf'], 100)

    def test_flattening_weights_remove_the_modulation(self):
        r = rm.azimuthEfficiency(self.cells, self.phi, self.passed, 2)
        w = rm.flatteningWeights(self.cells[self.passed], self.phi[self.passed], r['coef'])
        c2 = np.cos(2 * self.phi[self.passed])
        self.assertGreater(c2.mean(), 0.1)
        m = np.average(c2, weights=w)
        se = np.sqrt(np.sum(w ** 2 * (c2 - m) ** 2)) / w.sum()
        self.assertLess(abs(m), 4 * se)
