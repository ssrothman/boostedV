"""Tests of bvana.intervals: the physical-region parametrisation, the constrained fit, the Neyman construction (against
Feldman & Cousins, physics/9711021, Table X) and the posterior sampler (against exact rejection sampling)."""
import unittest

import numpy as np

from bvana import intervals, polar

# Feldman & Cousins Table X (Gaussian mean mu >= 0, sigma = 1): x0 -> (68.27% interval, 90% interval)
FC_TABLE_X = {-1.0: ((0.00, 0.27), (0.00, 0.81)), 0.0: ((0.00, 1.00), (0.00, 1.64)),
              1.0: ((0.24, 2.00), (0.00, 2.64)), 1.5: ((0.56, 2.50), (0.22, 3.14)),
              2.0: ((1.00, 3.00), (0.58, 3.64))}


def linearModel(sigma):
    """Estimators equal to the THETA parameters (mu(t) = t), covariance sigma^2 1."""
    return intervals.Model(polar.Response(np.zeros(8), np.eye(8), np.zeros(8)), sigma ** 2 * np.eye(8))


def randomPhysical(rng, n):
    out = []
    for _ in range(n):
        x = rng.normal(size=9)
        x[:3] = np.abs(x[:3])
        out.append(intervals.thetaOfCholesky(x))
    return np.array(out)


class TestParametrisation(unittest.TestCase):
    def test_roundTrip(self):
        rng = np.random.default_rng(3)
        for t in randomPhysical(rng, 50):
            np.testing.assert_allclose(intervals.thetaOfCholesky(intervals.choleskyOfTheta(t, eps=1e-12)), t,
                                       atol=1e-6)

    def test_physical(self):
        # unpolarised is physical; rho_00 = 1.2 is not (a negative diagonal element)
        t0 = polar.paramsToTheta(polar.thetaToParams(np.zeros(8)))
        self.assertTrue(intervals.isPhysical(np.array([1 / 3, 0, 0, 0, 0, 0, 0, 0])))
        self.assertFalse(intervals.isPhysical(np.array([1.2, 0, 0, 0, 0, 0, 0, 0])))
        self.assertEqual(t0.shape, (8,))
        # exact ranges: rho_00 in [0, 1]; Delta = rho_++ - rho_-- in [-1, 1]; |Re rho_+-| <= 1/2; and no random
        # physical matrix falls outside
        rng = np.random.default_rng(2)
        pts = randomPhysical(rng, 3000)
        for name, (lo0, hi0) in (('rho_00', (0, 1)), ('Delta', (-1, 1)), ('Re_rho_pm', (-0.5, 0.5))):
            lo, hi = intervals.physicalRange(name)
            self.assertAlmostEqual(lo, lo0, places=9)
            self.assertAlmostEqual(hi, hi0, places=9)
        for name in polar.THETA:
            lo, hi = intervals.physicalRange(name)
            v = pts[:, polar.THETA.index(name)]
            self.assertTrue((v >= lo - 1e-9).all() and (v <= hi + 1e-9).all(), name)


class TestGradient(unittest.TestCase):
    def test_choleskyJacobian(self):
        # against central differences of thetaOfCholesky, at unnormalised x (the trace normalisation included)
        rng = np.random.default_rng(3)
        h = 1e-6
        for _ in range(20):
            x = rng.normal(size=9)
            num = np.array([(intervals.thetaOfCholesky(x + h * e) - intervals.thetaOfCholesky(x - h * e)) / (2 * h)
                            for e in np.eye(9)]).T
            np.testing.assert_allclose(intervals.choleskyJacobian(x), num, atol=1e-8)

    def test_fitWithAndWithoutGradient(self):
        # a ratio model (acceptance term) with a weakly constrained parameter: the fit with analytic gradients finds
        # the chi2 of the fit with finite differences and all starts
        rng = np.random.default_rng(4)
        R = rng.normal(size=(12, 8))
        R[:, 5] *= 0.05
        resp = polar.Response(rng.normal(size=12) * 0.1, R, rng.normal(size=8) * 0.1)
        t0 = np.array([0.57, -0.01, 0.0, 0.08, 0.0, -0.26, 0.03, 0.0])
        m = intervals.Model(resp, 0.01 ** 2 * np.eye(12))
        gbar = resp.mean(t0) + 0.01 * rng.normal(size=12)
        for poi, v in (('rho_00', 0.2), ('Delta', -0.6), ('Re_D', 0.3)):
            c2 = m.fitSLSQP(gbar, {poi: v})[1]
            m.analytic = False
            ref = m.fitSLSQP(gbar, {poi: v}, thorough=True)[1]
            m.analytic = True
            self.assertLess(abs(c2 - ref), 2e-3 + 1e-4 * ref)
            # the barrier method is at least as low as either, and not lower than SLSQP's known shortfall allows
            c2b = m.fit(gbar, {poi: v})[1]
            self.assertLess(c2b, min(c2, ref) + 1e-6 * (1 + ref))
            self.assertGreater(c2b, min(c2, ref) - 0.05)


class TestConstrainedFit(unittest.TestCase):
    def test_insideEqualsUnconstrained(self):
        m = linearModel(0.05)
        g = np.array([0.4, 0.05, -0.02, 0.1, 0.0, 0.1, 0.05, 0.0])
        self.assertTrue(intervals.isPhysical(g))
        t, c2 = m.fit(g)
        np.testing.assert_allclose(t, g, atol=1e-8)
        self.assertAlmostEqual(c2, 0.0, places=10)

    def test_outsideOnBoundaryAndMinimal(self):
        rng = np.random.default_rng(5)
        m = linearModel(0.05)
        g = np.array([0.95, 0.3, 0.0, 0.4, 0.0, 0.1, 0.0, 0.0])     # far outside: rho_00 0.95 with large coherences
        self.assertFalse(intervals.isPhysical(g))
        t, c2 = m.fit(g)
        self.assertTrue(intervals.isPhysical(t, tol=1e-7))
        self.assertLess(abs(intervals.minEigenvalue(t)), 1e-5)       # the minimum lies on the boundary
        brute = min(m.chi2(x, g) for x in randomPhysical(rng, 20000))
        self.assertLessEqual(c2, brute + 1e-6)
        # local optimality: no physical point nearby is better
        for _ in range(300):
            x = intervals.thetaOfCholesky(intervals.choleskyOfTheta(t) + 1e-3 * rng.normal(size=9))
            self.assertGreaterEqual(m.chi2(x, g), c2 - 1e-9)

    def test_randomStartsRescue(self):
        # when the unconstrained fit, the two default starts and the blends of those starts all fail, the random
        # Cholesky starts must still find the pinned physical solution
        from unittest import mock
        m = linearModel(0.05)
        g = np.array([0.95, 0.3, 0.0, 0.4, 0.0, 0.1, 0.0, 0.0])
        realMin, realFeasible = intervals.optimize.minimize, intervals.feasibleStart
        calls = {'min': 0, 'feas': 0}

        def minimize(fun, x0, **kw):
            calls['min'] += 1
            res = realMin(fun, x0, **kw)
            if calls['min'] <= 2:                    # the two default starts end at the unpolarised state (Delta 0)
                res.x = intervals.choleskyOfTheta(polar.paramsToTheta(intervals._r0))
            return res

        def feasible(*a, **k):
            calls['feas'] += 1
            return None if calls['feas'] <= 6 else realFeasible(*a, **k)    # blends of the two default starts

        with mock.patch.object(intervals.polar, 'fitTheta', side_effect=RuntimeError), \
                mock.patch.object(intervals.optimize, 'minimize', side_effect=minimize), \
                mock.patch.object(intervals, 'feasibleStart', side_effect=feasible):
            t, _ = m.fitSLSQP(g, {'Delta': -0.3})
        self.assertAlmostEqual(t[polar.THETA.index('Delta')], -0.3, places=4)
        self.assertTrue(intervals.isPhysical(t, tol=1e-7))

    def test_fixedAcrossPhysicalRange(self):
        # far-outside data, a parameter pinned anywhere in its physical range: a physical solution exists and is found
        m = linearModel(0.05)
        g = np.array([0.95, 0.3, 0.0, 0.4, 0.0, 0.1, 0.0, 0.0])
        for poi in ('Delta', 'Re_D', 'rho_00'):
            lo, hi = intervals.physicalRange(poi)
            for v in np.linspace(lo, hi, 7)[1:-1]:
                t, _ = m.fit(g, {poi: v})
                self.assertAlmostEqual(t[polar.THETA.index(poi)], v, places=5)
                self.assertTrue(intervals.isPhysical(t, tol=1e-7))

    def test_pinnedNearEdgeWeakParameter(self):
        # a response in which Delta is weakly constrained and the others strongly (as with the charge-flow observables):
        # pinning Delta far from the data needs starts that satisfy the constraint (feasibleStart); the case below is
        # one of those a random search found to fail without them
        rng = np.random.default_rng(1)
        t0 = np.array([0.57, -0.01, 0.0, 0.08, 0.0, -0.26, 0.03, 0.0])
        for trial in range(5):         # the fifth draw of this stream is the case
            R = rng.normal(size=(12, 8))
            R[:, 5] *= rng.choice([0.02, 0.05, 0.1])
            R[:, 6:] *= 0.1
            c = rng.normal(size=12) * 0.1
            a = rng.normal(size=8) * rng.choice([0.0, 0.05, 0.2])
            sigma = rng.choice([0.002, 0.01])
        resp = polar.Response(c, R, a)
        m = intervals.Model(resp, sigma ** 2 * np.eye(12))
        t, _ = m.fit(resp.mean(t0), {'Delta': -0.5})
        self.assertAlmostEqual(t[5], -0.5, places=5)
        self.assertTrue(intervals.isPhysical(t, tol=1e-7))

    def test_profileHoldsFixed(self):
        # data with Delta = 0.1; Delta held at 0.3: the global fit is the conditional one, so q at its rho_00 is 0
        m = linearModel(0.05)
        g = np.array([0.4, 0.05, -0.02, 0.1, 0.0, 0.1, 0.05, 0.0])
        q, tBest = m.profileQ(g, 'rho_00', [0.4, 0.45], fixed={'Delta': 0.3})
        self.assertAlmostEqual(tBest[5], 0.3, places=8)
        self.assertAlmostEqual(q[0], 0.0, places=8)
        self.assertAlmostEqual(q[1], 1.0, places=4)

    def test_profileFixedValue(self):
        m = linearModel(0.05)
        g = np.array([0.4, 0.05, -0.02, 0.1, 0.0, 0.1, 0.05, 0.0])
        q, _ = m.profileQ(g, 'rho_00', [0.4, 0.45])
        # linear model, inside: q = ((0.45 - 0.4) / 0.05)^2 = 1
        self.assertAlmostEqual(q[0], 0.0, places=8)
        self.assertAlmostEqual(q[1], 1.0, places=4)


class TestNeyman(unittest.TestCase):
    def test_feldmanCousinsTableX(self):
        rng = np.random.default_rng(11)
        grid = np.round(np.arange(0.0, 4.5, 0.01), 2)
        nToys = 40000

        def q(x, mu):                # -2 ln of the likelihood ratio with mu >= 0
            return (x - mu) ** 2 - (x - np.maximum(x, 0.0)) ** 2

        toys = [q(rng.normal(mu, 1.0, nToys), mu) for mu in grid]
        for x0, ivs in FC_TABLE_X.items():
            for cl, (lo, hi) in zip((0.6827, 0.90), ivs):
                l, h, _, _ = intervals.neymanInterval(grid, q(x0, grid), toys, cl)
                self.assertAlmostEqual(l, lo, delta=0.025, msg='x0 %g CL %g' % (x0, cl))
                self.assertAlmostEqual(h, hi, delta=0.025, msg='x0 %g CL %g' % (x0, cl))


class TestNeymanCoarse(unittest.TestCase):
    def test_interpolatedEnds(self):
        # no boundary, grid step 0.4 sigma: the interpolated ends are +-1.00 (68.27%) and +-1.96 (95%), where the
        # outermost accepted grid values would be +-0.8 and +-1.6
        rng = np.random.default_rng(12)
        grid = np.arange(-4.0, 4.01, 0.4)
        toys = [(rng.normal(mu, 1.0, 40000) - mu) ** 2 for mu in grid]
        qObs = grid ** 2                             # x0 = 0
        for cl, half in ((0.6827, 1.0), (0.95, 1.96)):
            lo, hi, _, edge = intervals.neymanInterval(grid, qObs, toys, cl)
            self.assertAlmostEqual(lo, -half, delta=0.05)
            self.assertAlmostEqual(hi, half, delta=0.05)
            self.assertFalse(edge)
        lo, hi, _, edge = intervals.neymanInterval(grid[8:13], qObs[8:13], toys[8:13], 0.95)
        self.assertTrue(edge)
        # failed fits: a nan q next to the lower end is left out (the end is interpolated to the next tested value,
        # in sqrt q: still -1.0 for q = x^2 between -0.8 and -1.6), and a failed toy (nan) does not change the critical
        # values
        qBad = qObs.copy()
        qBad[7] = np.nan                             # grid -1.2
        lo2, hi2, _, _ = intervals.neymanInterval(grid, qBad, toys, 0.6827)
        lo1, hi1, _, _ = intervals.neymanInterval(grid, qObs, toys, 0.6827)
        self.assertAlmostEqual(lo2, -1.0, delta=0.03)
        self.assertAlmostEqual(hi2, hi1, places=9)
        lo3, hi3, _, _ = intervals.neymanInterval(grid, qObs, [np.append(t, np.nan) for t in toys], 0.6827)
        self.assertAlmostEqual(lo3, lo1, places=9)
        self.assertAlmostEqual(hi3, hi1, places=9)


class TestToys(unittest.TestCase):
    def test_dataCovUsed(self):
        # pseudo-data with twice the fit's standard deviation: q = (2 x)^2 with x unit normal, mean 4
        rng = np.random.default_rng(13)
        m = linearModel(0.01)
        t = np.array([0.4, 0.05, -0.02, 0.1, 0.0, 0.1, 0.05, 0.0])
        q = intervals.profileToys(m, [], t, 'rho_00', t[0], 600, rng, dataCov=4 * m.cov)
        self.assertAlmostEqual(q.mean(), 4.0, delta=0.5)


class TestTemplateCovariance(unittest.TestCase):
    def test_againstBootstrap(self):
        # the covariance of the reweighted mean against the spread of Poisson replicas of the sample
        rng = np.random.default_rng(14)
        n = 20000
        th, ph = np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)
        c = np.cos(th)
        g = np.array([(3 * c * c - 1) / 2 + rng.normal(0, 0.5, n), np.sin(th) ** 2 * np.cos(2 * ph)])
        rGen = polar.thetaToParams(np.array([1 / 3, 0, 0, 0, 0, 0, 0, 0]))
        t = np.array([0.6, 0.1, 0.0, 0.05, 0.0, -0.2, 0.0, 0.0])
        t[0], t[5] = 0.85, -0.12                     # far from the generated (unpolarized) state: weights vary
        ew = rng.exponential(1.0, n)                 # unequal event weights
        g[0] += 2 * ew                               # observables correlated with the weights
        C = intervals.templateCovariance(g, th, ph, np.ones(n), rGen, t, ew)
        reps = []
        for _ in range(600):
            b = rng.poisson(1.0, n)
            reps.append(polar.responseMatrix(g, th, ph, np.ones(n), rGen, ew * b).mean(t))
        B = np.cov(np.array(reps).T)
        np.testing.assert_allclose(np.diag(C), np.diag(B), rtol=0.12)


class TestPosterior(unittest.TestCase):
    def test_againstRejection(self):
        rng = np.random.default_rng(7)
        sigma = 0.12
        m = linearModel(sigma)
        g = np.array([0.85, 0.1, 0.0, 0.2, 0.0, 0.05, 0.0, 0.0])    # near the rho_00 = 1 corner: truncation matters
        s = intervals.posteriorSample(m, g, 20000, rng, thin=10)
        self.assertTrue(all(intervals.isPhysical(x, tol=1e-9) for x in s[::50]))
        exact = []
        while sum(len(e) for e in exact) < 20000:
            x = g + sigma * rng.normal(size=(20000, 8))
            exact.append(x[[intervals.isPhysical(v) for v in x]])
        exact = np.concatenate(exact)
        for i in (0, 3, 5):
            qa = np.quantile(s[:, i], [0.16, 0.5, 0.84])
            qb = np.quantile(exact[:, i], [0.16, 0.5, 0.84])
            np.testing.assert_allclose(qa, qb, atol=0.012, err_msg=polar.THETA[i])
        # the truncation is visible: the posterior median of rho_00 lies well below the observed 0.85
        self.assertLess(np.median(s[:, 0]), 0.80)

    def test_fixedHeld(self):
        rng = np.random.default_rng(8)
        m = linearModel(0.1)
        g = np.array([0.4, 0.05, -0.02, 0.1, 0.0, 0.1, 0.05, 0.0])
        s = intervals.posteriorSample(m, g, 3000, rng, fixed={'Delta': -0.2, 'Re_S': 0.0, 'Im_S': 0.0})
        np.testing.assert_array_equal(s[:, 5], -0.2)
        np.testing.assert_array_equal(s[:, 6:], 0.0)
        self.assertGreater(s[:, 0].std(), 0.05)


if __name__ == '__main__':
    unittest.main()
