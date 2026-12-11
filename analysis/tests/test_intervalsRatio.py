"""Known-answer tests of bvana.intervals with a ratio response (acceptance term a != 0): Model.fit and Model.profileQ
against exact data and an independent brute-force minimisation, and profileToys with response replicas (toyModels).
Run from analysis/: python -m unittest tests.test_intervalsRatio (dev env)."""
import unittest
import warnings

import numpy as np
from scipy import optimize

from bvana import intervals, polar

SIGMA = 0.01
T_IN = np.array([0.4, 0.05, -0.02, 0.1, 0.0, 0.1, 0.05, 0.0])     # deep inside the physical region


def ratioMean(c, R, a, t):
    return (c + R @ t) / (1 + a @ t)


def thetaFromRho(rho):
    """THETA (polar.THETA order) of a 3x3 density matrix in the basis (+, 0, -), from the definitions:
    rho_00, rho_+-, D = rho_+0 - rho_0-, Delta = rho_++ - rho_--, S = rho_+0 + rho_0-."""
    D, S = rho[0, 1] - rho[1, 2], rho[0, 1] + rho[1, 2]
    return np.array([rho[1, 1].real, rho[0, 2].real, rho[0, 2].imag, D.real, D.imag,
                     (rho[0, 0] - rho[2, 2]).real, S.real, S.imag])


def thetaOfA(y):
    """THETA of rho = A A^H / tr(A A^H) for a full complex 3x3 A from 18 reals (every density matrix is of this form)."""
    A = (y[:9] + 1j * y[9:]).reshape(3, 3)
    m = A @ A.conj().T
    return thetaFromRho(m / np.trace(m).real)


def bruteMin(c, R, a, Ci, gbar, rng, pinned=None, nStarts=4):
    """Minimum of chi2 over all density matrices (pinned = (index, value): with that THETA held), by trust-constr from
    random starts in the A A^H parametrisation."""
    def chi2(y):
        r = gbar - ratioMean(c, R, a, thetaOfA(y))
        return r @ Ci @ r
    cons = () if pinned is None else \
        [optimize.NonlinearConstraint(lambda y: thetaOfA(y)[pinned[0]], pinned[1], pinned[1])]
    best = np.inf
    for _ in range(nStarts):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)       # quasi-Newton updates with a zero step
            res = optimize.minimize(chi2, rng.normal(size=18), method='trust-constr', constraints=cons,
                                    options={'maxiter': 3000, 'gtol': 1e-10, 'xtol': 1e-12})
        if pinned is None or abs(thetaOfA(res.x)[pinned[0]] - pinned[1]) < 1e-6:
            best = min(best, chi2(res.x))
    return best


def ratioModel(seed, aScale=0.3, K=12):
    rng = np.random.default_rng(seed)
    R, c, a = rng.normal(size=(K, 8)), 0.1 * rng.normal(size=K), aScale * rng.normal(size=8)
    return intervals.Model(polar.Response(c, R, a), SIGMA ** 2 * np.eye(K)), (c, R, a)


def boundaryTheta():
    """A rank-2 density matrix (minimum eigenvalue 0): physical, on the boundary."""
    A = np.array([[0.7, 0.2 - 0.1j, 0.0], [0.3j, 0.5, 0.0], [-0.2, 0.4 + 0.2j, 0.0]])
    m = A @ A.conj().T
    return thetaFromRho(m / np.trace(m).real)


class TestRatioFit(unittest.TestCase):
    def test_exactDataInterior(self):
        # gbar = mu(t0) exactly at a physical t0: the fit returns t0 with chi2 0, q(t0_poi) = 0, q > 0 elsewhere and
        # the profile minimum on the grid is the injected value
        m, (c, R, a) = ratioModel(21)
        gbar = ratioMean(c, R, a, T_IN)
        t, c2 = m.fit(gbar)
        np.testing.assert_allclose(t, T_IN, atol=1e-7)
        self.assertLess(c2, 1e-12)
        grid = T_IN[0] + np.array([-0.02, -0.01, -0.005, 0.0, 0.005, 0.01, 0.02])
        q, _ = m.profileQ(gbar, 'rho_00', grid)
        self.assertTrue(np.all(q >= 0))
        self.assertEqual(int(np.argmin(q)), 3)
        self.assertLess(q[3], 1e-10)
        self.assertTrue(np.all(np.delete(q, 3) > 0.1))

    def test_exactDataOnBoundary(self):
        # exact data at a physical t0 on the boundary (rank 2): chi2 0 at t0, and pinning a parameter away from its
        # value costs chi2 (q > 0) on both sides
        m, (c, R, a) = ratioModel(22)
        t0 = boundaryTheta()
        self.assertLess(abs(np.linalg.eigvalsh(intervals.rhoOfTheta(t0))[0]), 1e-12)
        gbar = ratioMean(c, R, a, t0)
        t, c2 = m.fit(gbar)
        self.assertLess(c2, 1e-8)
        np.testing.assert_allclose(t, t0, atol=1e-5)
        i = polar.THETA.index('Delta')
        q, _ = m.profileQ(gbar, 'Delta', t0[i] + np.array([-0.01, 0.0, 0.01]))
        self.assertLess(q[1], 1e-8)
        self.assertTrue(q[0] > 1.0 and q[2] > 1.0)

    def test_boundaryAgainstBruteForce(self):
        # data whose unconstrained solution is unphysical: the global and the pinned minima of chi2 over the physical
        # region equal those of an independent minimisation (trust-constr over rho = A A^H / tr, random starts), and so
        # does q at the pinned value
        m, (c, R, a) = ratioModel(21)
        t0 = boundaryTheta()
        gbar = ratioMean(c, R, a, t0) + SIGMA * np.random.default_rng(103).normal(size=12)
        uncon, _ = polar.fitTheta(gbar, m.cov, m.resp, polar.THETA)
        self.assertLess(intervals.minEigenvalue(uncon), -1e-3)       # the physical constraint is active
        rng = np.random.default_rng(5)
        t, c2 = m.fit(gbar)
        self.assertTrue(intervals.isPhysical(t, tol=1e-7))
        ref = bruteMin(c, R, a, m.Ci, gbar, rng)
        self.assertAlmostEqual(c2, ref, delta=1e-6 * (1 + ref))
        i = polar.THETA.index('rho_00')
        v = t0[i] + 0.03
        q, tBest = m.profileQ(gbar, 'rho_00', [v])
        refPin = bruteMin(c, R, a, m.Ci, gbar, rng, pinned=(i, v))
        self.assertGreater(refPin - ref, 1.0)                          # a nontrivial q
        self.assertAlmostEqual(q[0], refPin - ref, delta=1e-6 * (1 + refPin))

    def test_twoParameterScan(self):
        # only rho_00 and Delta enter the response (with acceptance terms); over the physical set their range is the
        # triangle rho_00 >= 0, |Delta| <= 1 - rho_00, so the profile is a dense 1D scan in Delta and the global minimum
        # the minimum of that profile; data outside the triangle
        rng = np.random.default_rng(31)
        K = 6
        R = np.zeros((K, 8))
        a = np.zeros(8)
        R[:, [0, 5]] = rng.normal(size=(K, 2))
        a[[0, 5]] = (0.6, -0.4)
        c = 0.1 * rng.normal(size=K)
        cov = 0.02 ** 2 * np.eye(K)
        m = intervals.Model(polar.Response(c, R, a), cov)
        tOut = np.zeros(8)
        tOut[[0, 5]] = (0.35, 0.72)                                   # rho_00 + |Delta| > 1: unphysical
        gbar = ratioMean(c, R, a, tOut) + 0.02 * rng.normal(size=K)
        Ci = np.linalg.inv(cov)

        def chi2(zz, dl):                    # arrays of rho_00 and Delta
            t = np.zeros((8, len(zz)))
            t[0], t[5] = zz, dl
            r = gbar[:, None] - (c[:, None] + R @ t) / (1 + a @ t)
            return np.einsum('in,ij,jn->n', r, Ci, r)

        def profile(zz):
            d = np.linspace(-(1 - zz), 1 - zz, 20001)
            k = np.argmin(chi2(np.full(len(d), zz), d))
            lo, hi = d[max(k - 1, 0)], d[min(k + 1, len(d) - 1)]
            if hi - lo <= 0:
                return chi2(np.array([zz]), np.array([lo]))[0]
            res = optimize.minimize_scalar(lambda x: chi2(np.array([zz]), np.array([x]))[0], bounds=(lo, hi),
                                           method='bounded', options={'xatol': 1e-12})
            return min(res.fun, chi2(np.full(len(d), zz), d)[k])
        zGrid = np.linspace(0, 1, 401)
        prof = np.array([profile(z) for z in zGrid])
        k = np.argmin(prof)
        res = optimize.minimize_scalar(profile, bounds=(zGrid[max(k - 1, 0)], zGrid[min(k + 1, 400)]),
                                       method='bounded', options={'xatol': 1e-10})
        glob = min(res.fun, prof[k])
        t, c2 = m.fit(gbar)
        self.assertAlmostEqual(c2, glob, delta=1e-4 + 1e-5 * glob)
        values = [0.1, 0.25, res.x, 0.5]
        q, _ = m.profileQ(gbar, 'rho_00', values)
        self.assertTrue(np.all(q >= 0))
        for v, qv in zip(values, q):
            self.assertAlmostEqual(qv, profile(v) - glob, delta=1e-4 + 1e-5 * (profile(v) - glob), msg='rho_00 %g' % v)
        self.assertLess(q[2], 1e-4)                                   # q = 0 at the minimum


def shifted(model, i, eps):
    """Replica whose mean is the model's with parameter i shifted: mu'(t) = mu(t - eps e_i), exactly (c, R, a scaled
    by 1 / (1 - eps a_i))."""
    c, R, a = model.resp.c, model.resp.R, model.resp.a
    s = 1 - eps * a[i]
    return intervals.Model(polar.Response((c - eps * R[:, i]) / s, R / s, a / s), model.cov)


class TestToyReplicas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m, _ = ratioModel(21)
        cls.i = polar.THETA.index('rho_00')
        J = cls.m.resp.jacobian(T_IN)
        cls.sig = np.sqrt(np.linalg.inv(J.T @ cls.m.Ci @ J)[cls.i, cls.i])    # profile sigma of rho_00 at T_IN

    def test_equalReplicasReproduce(self):
        # replicas equal to the model: the same toy q as without replicas for the same random stream
        n = 40
        q0 = intervals.profileToys(self.m, [], T_IN, 'rho_00', T_IN[0], n, np.random.default_rng(3))
        reps = [intervals.Model(polar.Response(self.m.resp.c.copy(), self.m.resp.R.copy(), self.m.resp.a.copy()),
                                self.m.cov.copy()) for _ in range(3)]
        q1 = intervals.profileToys(self.m, reps, T_IN, 'rho_00', T_IN[0], n, np.random.default_rng(3))
        np.testing.assert_allclose(q1, q0, rtol=1e-9, atol=1e-12)
        self.assertAlmostEqual(q0.mean(), 1.0, delta=4 * np.sqrt(2 / n))          # chi2 with one dof

    def test_shiftedReplicas(self):
        # pseudo-data from the model at T_IN, fitted with a replica whose response is shifted by eps in rho_00 (inside
        # the physical region, far from its boundary): toy by toy, q of the replica at the value + eps equals q of the
        # model at the value; at the value itself q grows to a noncentral chi2 with mean 1 + (eps / sigma)^2
        n, eps = 200, 2 * self.sig
        rep = shifted(self.m, self.i, eps)
        np.testing.assert_allclose(ratioMean(rep.resp.c, rep.resp.R, rep.resp.a, T_IN + eps * np.eye(8)[self.i]),
                                   self.m.resp.mean(T_IN), atol=1e-13)            # the premise
        q0 = intervals.profileToys(self.m, [], T_IN, 'rho_00', T_IN[0], n, np.random.default_rng(4))
        qs = intervals.profileToys(self.m, [rep], T_IN, 'rho_00', T_IN[0] + eps, n, np.random.default_rng(4))
        np.testing.assert_allclose(qs, q0, rtol=1e-6, atol=1e-8)
        qn = intervals.profileToys(self.m, [rep], T_IN, 'rho_00', T_IN[0], n, np.random.default_rng(4))
        lam = (eps / self.sig) ** 2
        self.assertAlmostEqual(qn.mean(), 1 + lam, delta=4 * np.sqrt(2 * (1 + 2 * lam) / n))
        self.assertGreater(np.mean(qn > q0), 0.75)                   # larger toy by toy, mostly

    def test_replicasCycled(self):
        # toy k is fitted with replica k mod len(toyModels): [model, shifted] changes only the odd toys
        n, eps = 40, 2 * self.sig
        q0 = intervals.profileToys(self.m, [], T_IN, 'rho_00', T_IN[0], n, np.random.default_rng(6))
        q1 = intervals.profileToys(self.m, [self.m, shifted(self.m, self.i, eps)], T_IN, 'rho_00', T_IN[0], n,
                                   np.random.default_rng(6))
        np.testing.assert_allclose(q1[0::2], q0[0::2], rtol=1e-9, atol=1e-12)
        self.assertGreater(np.mean(q1[1::2] - q0[1::2]), 1.0)


if __name__ == '__main__':
    unittest.main()
