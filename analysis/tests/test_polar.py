"""Tests of bvana.polar: leading-order E1C-moment relations for boosted two-body decays, and the closure of the
moment fit on toy decays generated with a density matrix different from the template sample's."""
import unittest

import numpy as np

from bvana import polar, spin


def sampleDecays(rng, r, pMinus, n):
    """Fermion rest-frame angles (theta, phi) drawn from W for spin params r (accept-reject)."""
    rho = spin.rhoMatrix(r)
    out_t, out_p = [], []
    bound = 1.05 * np.max(spin.decayDistribution(np.arccos(np.linspace(-1, 1, 201))[:, None],
                                                 np.linspace(0, 2 * np.pi, 201)[None, :], rho, pMinus))
    while sum(len(t) for t in out_t) < n:
        c = rng.uniform(-1, 1, 4 * n)
        p = rng.uniform(-np.pi, np.pi, 4 * n)
        t = np.arccos(c)
        keep = rng.uniform(0, bound, 4 * n) < spin.decayDistribution(t, p, rho, pMinus)
        out_t.append(t[keep])
        out_p.append(p[keep])
    return np.concatenate(out_t)[:n], np.concatenate(out_p)[:n]


def boostedPair(theta, phi, m, pt, eta, vphi):
    """Lab (px, py, pz, E) of the massless fermion and antifermion of a V (mass m, lab pt/eta/phi) whose fermion has
    helicity-frame angles (theta, phi) (frame of bvana.frames.axisKinematics)."""
    a, x = polar.axisKinematics(pt, eta, vphi)
    y = np.cross(a, x, axis=0)
    P = pt * np.cosh(eta)
    E = np.sqrt(P * P + m * m)
    gamma, bg = E / m, P / m
    k = m / 2
    out = []
    for sgn in (1, -1):
        n = sgn * (np.sin(theta) * np.cos(phi) * x + np.sin(theta) * np.sin(phi) * y + np.cos(theta) * a)
        pPar = gamma * k * np.sum(n * a, axis=0) + bg * k
        pPerp = k * (n - np.sum(n * a, axis=0) * a)
        p = pPar * a + pPerp
        out.append((p[0], p[1], p[2], gamma * k + bg * k * np.sum(n * a, axis=0)))
    return out


class TestTheta(unittest.TestCase):
    def test_roundTrip(self):
        r = np.random.default_rng(1).normal(size=9)
        r[0] = 1 - r[1] - r[2]
        np.testing.assert_allclose(polar.thetaToParams(polar.paramsToTheta(r)), r, atol=1e-14)


class TestLeadingOrder(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(2)
        self.n = 2000
        self.theta = np.arccos(rng.uniform(-1, 1, self.n))
        self.phi = rng.uniform(-np.pi, np.pi, self.n)
        self.eta = rng.uniform(-2, 2, self.n)
        self.vphi = rng.uniform(-np.pi, np.pi, self.n)

    def estimators(self, pt, charges=None):
        m = 91.0
        f, fb = boostedPair(self.theta, self.phi, m, pt, self.eta, self.vphi)
        px = np.stack([f[0], fb[0]], axis=1).ravel()
        py = np.stack([f[1], fb[1]], axis=1).ravel()
        pz = np.stack([f[2], fb[2]], axis=1).ravel()
        E = np.stack([f[3], fb[3]], axis=1).ravel()
        rep = lambda v: np.repeat(v, 2)
        th, ph = polar.labCoordinates(rep(np.full(self.n, pt)), rep(self.eta), rep(self.vphi), px, py, pz)
        q = None if charges is None else np.tile(charges, self.n)
        return polar.jetEstimators(E, th, ph, q, kappa=1.0, offsets=2 * np.arange(self.n + 1))

    def test_relations(self):
        """Small-angle relations hold up to O(1/gamma^2) away from |cos theta*| = 1, where the soft quark leaves
        the small-angle regime."""
        c, s = np.cos(self.theta), np.sin(self.theta)
        core = np.abs(c) < 0.9
        for pt, tol in ((450.0, 0.05), (4500.0, 5e-4)):
            g = self.estimators(pt)
            dev = lambda a, b: np.max(np.abs(a - b)[core])
            self.assertLess(dev(g['P2'], (3 * c * c - 1) / 2), tol, pt)
            self.assertLess(dev(g['cos2phi'], np.cos(2 * self.phi)), tol, pt)
            self.assertLess(dev(g['sin2phi'], np.sin(2 * self.phi)), tol, pt)
            self.assertLess(dev(g['D_cos'], c * np.cos(self.phi)), tol, pt)
            self.assertLess(dev(g['D_sin'], c * np.sin(self.phi)), tol, pt)
            self.assertLess(dev(g['sDsin'], s * c * np.sin(self.phi)), tol, pt)

    def test_charge(self):
        q1, q2 = 2 / 3, 1 / 3   # W+ -> u dbar
        g = self.estimators(4500.0, charges=np.array([q1, q2]))
        c, s = np.cos(self.theta), np.sin(self.theta)
        k = np.abs(c) < 0.9
        np.testing.assert_allclose(g['Qz'][k], ((q1 + q2) / 2 + (q1 - q2) / 2 * c)[k], atol=5e-4)
        np.testing.assert_allclose(g['Qdip_cos'][k], ((q1 * (1 + c) / 2 - q2 * (1 - c) / 2) * np.cos(self.phi))[k],
                                   atol=5e-4)
        np.testing.assert_allclose(g['sQdip_sin'][k],
                                   (s * (q1 * (1 + c) / 2 - q2 * (1 - c) / 2) * np.sin(self.phi))[k], atol=5e-4)


class TestClosure(unittest.TestCase):
    """Templates from a sample with rho_MC; pseudo-data from rho_true; parton-level estimators (exact LO functions)."""

    def toyEstimators(self, theta, phi, q):
        c, s = np.cos(theta), np.sin(theta)
        e = np.exp(1j * phi)
        z1, z2 = (1 + c) / 2, (1 - c) / 2
        qd = (q[0] * z1 - q[1] * z2) * e
        return np.array([(3 * c * c - 1) / 2, np.cos(2 * phi), np.sin(2 * phi), (c * e).real, (c * e).imag,
                         (s * c * e).real, (s * c * e).imag, q[0] * z1 + q[1] * z2, qd.real, qd.imag,
                         (s * qd).real, (s * qd).imag])

    def test_fit(self):
        rng = np.random.default_rng(3)
        pMinus = 1.0   # W
        q = (2 / 3, 1 / 3)
        thMC = np.array([0.10, 0.02, 0.0, -0.05, 0.0, 0.30, 0.04, 0.0])
        thTrue = np.array([0.30, -0.08, 0.05, 0.06, -0.04, -0.10, -0.06, 0.03])
        tM, pM = sampleDecays(rng, polar.thetaToParams(thMC), pMinus, 200000)
        tT, pT = sampleDecays(rng, polar.thetaToParams(thTrue), pMinus, 200000)
        resp = polar.responseMatrix(self.toyEstimators(tM, pM, q), tM, pM, pMinus, polar.thetaToParams(thMC))
        gbar, cov = polar.meanAndCov(self.toyEstimators(tT, pT, q))
        val, V = polar.fitTheta(gbar, cov, resp, polar.THETA)
        pulls = (val - thTrue) / np.sqrt(np.diag(V))
        self.assertLess(np.max(np.abs(pulls)), 4.0, pulls)
        self.assertLess(np.max(np.sqrt(np.diag(V))), 0.02)
        # Discriminating: the template sample's own values are excluded.
        self.assertGreater(np.max(np.abs((val - thMC) / np.sqrt(np.diag(V)))), 10)
        # Without charge estimators the odd parameters are not constrained: the even-only fit still closes.
        k = list(range(7))
        sub = polar.Response(resp.c[k], resp.R[k], resp.a)
        val2, V2 = polar.fitTheta(gbar[k], cov[np.ix_(k, k)], sub, polar.EVEN, fixed=dict(zip(polar.ODD, thTrue[5:])))
        self.assertLess(np.max(np.abs((val2 - thTrue[:5]) / np.sqrt(np.diag(V2)))), 4.0)
        self.assertLess(np.max(np.abs(resp.R[:7, 5:])), 0.02)   # energy-weighted estimators are blind to the odd ones
        self.assertLess(np.max(np.abs(resp.a)), 1e-2)   # no selection: the yield does not depend on rho

    def test_acceptance(self):
        """A selection that depends on the decay angle (here 1 - 0.95 cos^4 theta) changes the selected yield with rho;
        the ratio model recovers the production rho, the linear one (a = 0) does not."""
        rng = np.random.default_rng(4)
        pMinus = 1.0
        thMC = np.array([0.10, 0.02, 0.0, -0.05, 0.0, 0.30, 0.04, 0.0])
        thTrue = np.array([0.35, -0.08, 0.05, 0.06, -0.04, -0.10, -0.06, 0.03])

        def selected(th, n):
            t, p = sampleDecays(rng, polar.thetaToParams(th), pMinus, 3 * n)
            keep = rng.uniform(size=len(t)) < 1 - 0.95 * np.cos(t) ** 4
            return t[keep][:n], p[keep][:n]
        q = (2 / 3, 1 / 3)
        tM, pM = selected(thMC, 200000)
        tT, pT = selected(thTrue, 200000)
        resp = polar.responseMatrix(self.toyEstimators(tM, pM, q), tM, pM, pMinus, polar.thetaToParams(thMC))
        self.assertGreater(abs(resp.a[0]), 0.1)
        gbar, cov = polar.meanAndCov(self.toyEstimators(tT, pT, q))
        val, V = polar.fitTheta(gbar, cov, resp, polar.THETA)
        err = np.sqrt(np.diag(V))
        self.assertLess(np.max(np.abs((val - thTrue) / err)), 4.0)
        lin = polar.Response(resp.c, resp.R, np.zeros(8))
        valLin, _ = polar.fitTheta(gbar, cov, lin, polar.THETA)
        self.assertGreater(abs(valLin[0] - thTrue[0]) / err[0], 5.0)
        # projectedCov reproduces the fitted uncertainty
        np.testing.assert_allclose(np.sqrt(np.diag(polar.projectedCov(resp, thTrue, cov, polar.THETA))), err, rtol=0.03)


    def test_mixedSamples(self):
        """Two flavour classes (per-event pMinus, charges), two samples with different event weights, a selection that is
        not symmetric under q <-> qbar (so the odd parameters and A_f enter the even fit through the yield), and the odd
        parameters fixed to non-zero true values: the even parameters close, their errors match projectedCov, and
        replacing per-event pMinus by its mean, dropping the weights or fixing the odd ones to other values biases it."""
        rng = np.random.default_rng(5)
        thMC = np.array([0.15, 0.03, 0.0, -0.04, 0.01, 0.20, 0.05, 0.0])
        thTrue = np.array([0.30, -0.06, 0.04, 0.05, -0.03, -0.25, -0.08, 0.04])
        classes = [(0.6, (-1 / 3, 1 / 3), 3.0), (1.0, (2 / 3, 1 / 3), 1.0)]   # (pMinus, charges, weight)

        def sample(th, n):
            parts = []
            for pm, q, w in classes:
                t, p = sampleDecays(rng, polar.thetaToParams(th), pm, 3 * n)
                keep = rng.uniform(size=len(t)) < (1.5 - 0.9 * np.cos(t) ** 4 - 0.5 * np.cos(t)) / 2
                t, p = t[keep][:n], p[keep][:n]
                parts.append((t, p, np.full(n, pm), self.toyEstimators(t, p, q), np.full(n, w)))
            return [np.concatenate([x[i] for x in parts], axis=-1) for i in range(5)]
        tM, pM, pmM, gM, wM = sample(thMC, 150000)
        tT, pT, pmT, gT, wT = sample(thTrue, 150000)
        fixed = dict(zip(polar.ODD, thTrue[5:]))
        resp = polar.responseMatrix(gM, tM, pM, pmM, polar.thetaToParams(thMC), wM)
        gbar, cov = polar.meanAndCov(gT, wT)
        val, V = polar.fitTheta(gbar, cov, resp, polar.EVEN, fixed)
        err = np.sqrt(np.diag(V))
        self.assertLess(np.max(np.abs((val - thTrue[:5]) / err)), 4.0)
        np.testing.assert_allclose(np.sqrt(np.diag(polar.projectedCov(resp, thTrue, cov, polar.EVEN))), err, rtol=0.03)
        biased = lambda v, cut=5.0: np.max(np.abs((v - thTrue[:5]) / err)) > cut
        respMean = polar.responseMatrix(gM, tM, pM, np.full(len(tM), pmM.mean()), polar.thetaToParams(thMC), wM)
        self.assertTrue(biased(polar.fitTheta(gbar, cov, respMean, polar.EVEN, fixed)[0], 3.0))
        respNoW = polar.responseMatrix(gM, tM, pM, pmM, polar.thetaToParams(thMC))
        self.assertTrue(biased(polar.fitTheta(gbar, cov, respNoW, polar.EVEN, fixed)[0]))
        self.assertTrue(biased(polar.fitTheta(gbar, cov, resp, polar.EVEN, dict(zip(polar.ODD, thMC[5:])))[0]))


class TestFitAlgebra(unittest.TestCase):
    def test_exactMeans(self):
        """Noise-free means of a synthetic response with large yield terms, including for fixed parameters: the fit
        returns the truth exactly and its covariance equals the Jacobian form of projectedCov."""
        rng = np.random.default_rng(7)
        K = 10
        resp = polar.Response(rng.normal(size=K), rng.normal(size=(K, 8)), np.array([0.3, 0.1, 0, 0.2, 0, 0.6, -0.5, 0.4]))
        t = np.array([0.2, -0.1, 0.05, 0.1, -0.05, -0.3, 0.2, 0.1])
        L = rng.normal(size=(K, K))
        cov = L @ L.T + K * np.eye(K)
        val, V = polar.fitTheta(resp.mean(t), cov, resp, polar.EVEN, dict(zip(polar.ODD, t[5:])))
        np.testing.assert_allclose(val, t[:5], atol=1e-12)
        np.testing.assert_allclose(V, polar.projectedCov(resp, t, cov, polar.EVEN), rtol=1e-10)

class TestMeanAndCov(unittest.TestCase):
    def test_weights(self):
        """Covariance of a weighted mean: var/N_eff with N_eff = (sum w)^2 / sum w^2, independent of a common scale."""
        rng = np.random.default_rng(6)
        g = rng.normal(size=(2, 4000))
        w = np.where(np.arange(4000) < 1000, 4.0, 1.0)
        _, c1 = polar.meanAndCov(g, w)
        _, c2 = polar.meanAndCov(g, 7 * w)
        np.testing.assert_allclose(c1, c2)
        neff = w.sum() ** 2 / (w ** 2).sum()
        m = np.average(g, axis=1, weights=w)
        var = np.average((g - m[:, None]) ** 2, axis=1, weights=w)
        np.testing.assert_allclose(np.diag(c1), var / neff, rtol=0.05)   # equal in expectation

if __name__ == '__main__':
    unittest.main()
