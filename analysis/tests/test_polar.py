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
        f, fb = polar.boostedPair(self.theta, self.phi, m, pt, self.eta, self.vphi)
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


class TestExactBoost(unittest.TestCase):
    """Finite-boost forms are exact for two massless partons about the V direction; the small-angle forms are not."""

    def test_lowBoost(self):
        rng = np.random.default_rng(5)
        n, m, pt = 2000, 91.0, 60.0
        theta, phi = np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)
        eta, vphi = rng.uniform(-2, 2, n), rng.uniform(-np.pi, np.pi, n)
        f, fb = polar.boostedPair(theta, phi, m, pt, eta, vphi)
        cat = lambda i: np.stack([f[i], fb[i]], axis=1).ravel()
        px, py, pz, E = cat(0), cat(1), cat(2), cat(3)
        rep = lambda v: np.repeat(v, 2)
        th, ph = polar.labCoordinates(rep(np.full(n, pt)), rep(eta), rep(vphi), px, py, pz)
        P = pt * np.cosh(eta)
        Ev = np.sqrt(P * P + m * m)
        g = polar.jetEstimators(E, th, ph, offsets=2 * np.arange(n + 1), mOverE=m / Ev, beta=P / Ev)
        c, s = np.cos(theta), np.sin(theta)
        np.testing.assert_allclose(g['P2x'], (3 * c * c - 1) / 2, atol=1e-9)
        np.testing.assert_allclose(g['Dx_cos'], c * np.cos(phi), atol=1e-9)
        np.testing.assert_allclose(g['sDx_sin'], s * c * np.sin(phi), atol=1e-9)
        self.assertGreater(np.max(np.abs(g['P2'] - (3 * c * c - 1) / 2)), 0.1)


class TestEtaPhi(unittest.TestCase):
    def test_smallAngle(self):
        """At small angles the (eta, phi) coordinates are the 3D ones scaled by cosh(eta) with the same azimuth."""
        rng = np.random.default_rng(6)
        n = 1000
        aeta, aphi = rng.uniform(-2.5, 2.5, n), rng.uniform(-np.pi, np.pi, n)
        eta, phi = aeta + rng.normal(0, 1e-3, n), aphi + rng.normal(0, 1e-3, n)
        pt = np.ones(n)
        th, ph = polar.labCoordinates(np.ones(n), aeta, aphi, pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta))
        dr, ph2 = polar.etaPhiCoordinates(aeta, aphi, eta, phi)
        np.testing.assert_allclose(dr / np.cosh(aeta), th, rtol=1e-2)
        np.testing.assert_allclose(np.angle(np.exp(1j * (ph2 - ph))), 0, atol=1e-2)


class TestOperatorForm(unittest.TestCase):
    def test_decayDensity(self):
        """(8 pi / 3) W = Tr[rho (n.J)^2] - A_f Tr[rho n.J] with the standard spin-1 matrices (basis +, 0, -)."""
        r2 = np.sqrt(2)
        Jp = np.array([[0, r2, 0], [0, 0, r2], [0, 0, 0]], complex)
        Jx, Jy, Jz = (Jp + Jp.conj().T) / 2, (Jp - Jp.conj().T) / 2j, np.diag([1.0, 0, -1]).astype(complex)
        rng = np.random.default_rng(7)
        for _ in range(5):
            a = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
            rho = a @ a.conj().T
            rho /= np.trace(rho).real
            r = polar.thetaToParams(np.array([rho[1, 1].real, rho[0, 2].real, rho[0, 2].imag,
                                              (rho[0, 1] - rho[1, 2]).real, (rho[0, 1] - rho[1, 2]).imag,
                                              (rho[0, 0] - rho[2, 2]).real, (rho[0, 1] + rho[1, 2]).real,
                                              (rho[0, 1] + rho[1, 2]).imag]))
            t, p = rng.uniform(0, np.pi, 50), rng.uniform(-np.pi, np.pi, 50)
            pMinus = rng.uniform(0, 1)
            nJ = [np.sin(ti) * np.cos(pi) * Jx + np.sin(ti) * np.sin(pi) * Jy + np.cos(ti) * Jz for ti, pi in zip(t, p)]
            ref = np.array([np.trace(rho @ m @ m).real - (2 * pMinus - 1) * np.trace(rho @ m).real for m in nJ])
            np.testing.assert_allclose(8 * np.pi / 3 * polar.decayDensity(t, p, r, np.full(50, pMinus)), ref,
                                       atol=1e-12)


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


class TestFitBias(unittest.TestCase):
    """The fit of many observables with an acceptance term (a != 0) must be unbiased: multinomial bin fractions of N
    events, K bins, fixed expected covariance, mean pull over toys. The linearised solution (the fit's starting point)
    is biased by about -0.6 sigma at K=119; the test checks both, so it discriminates."""

    def test_manyObservables(self):
        rng = np.random.default_rng(1)
        N, K, nToy = 2000, 119, 1500
        c = rng.uniform(0.2, 1.0, K)
        c /= c.sum() * 1.05
        R = np.zeros((K, 8))
        R[:, 0] = rng.normal(0, 0.3, K) * c
        a = np.zeros(8)
        a[0] = 0.3
        resp = polar.Response(c, R, a)
        t = np.zeros(8)
        t[0] = 0.02
        mu = resp.mean(t)
        cov = (np.diag(mu) - np.outer(mu, mu)) / N
        L = np.linalg.cholesky(cov)
        Ci = np.linalg.inv(cov)
        pulls, linPulls = [], []
        for _ in range(nToy):
            g = mu + L @ rng.normal(size=K)
            v, V = polar.fitTheta(g, cov, resp, ['rho_00'], {})
            pulls.append((v[0] - t[0]) / np.sqrt(V[0, 0]))
            A = (resp.R - np.outer(g, resp.a))[:, :1]
            lin = np.linalg.solve(A.T @ Ci @ A, A.T @ Ci @ (g - resp.c))[0]
            linPulls.append((lin - t[0]) / np.sqrt(V[0, 0]))
        err = 1 / np.sqrt(nToy)
        self.assertLess(abs(np.mean(pulls)), 3 * err)
        self.assertLess(np.mean(linPulls), -10 * err)
        self.assertAlmostEqual(np.std(pulls), 1.0, delta=0.08)


class TestTemplateNoise(unittest.TestCase):
    """Precision from a response estimated with as many simulated events as data events: the naive projection gives
    parameters a finite precision even from estimators without information about them; the debiased information does
    not, and agrees with the precision of an almost exact response where there is information."""

    @staticmethod
    def estimators(rng, theta, phi, A):
        c, s = np.cos(theta), np.sin(theta)
        even = [(3 * c * c - 1) / 2, np.cos(2 * phi), np.sin(2 * phi), s * c * np.cos(phi), s * c * np.sin(phi)]
        odd = [A * h + rng.normal(0, 1, len(c)) for h in (c, s * np.cos(phi), s * np.sin(phi))]
        return np.array(even + odd)

    def sigmas(self, A, nTempl, nboot=30):
        rng = np.random.default_rng(11)
        th = np.array([0.55, 0.02, 0.0, 0.08, 0.0, -0.25, 0.03, 0.0])
        r = polar.thetaToParams(th)
        tT, pT = sampleDecays(rng, r, 1.0, nTempl)
        g = self.estimators(rng, tT, pT, A)
        resp = polar.responseMatrix(g, tT, pT, 1.0, r)
        tD, pD = sampleDecays(rng, r, 1.0, 20000)
        cov = polar.meanAndCov(self.estimators(rng, tD, pD, A))[1]
        naive = np.sqrt(np.diag(polar.projectedCov(resp, th, cov, polar.THETA)))
        reps = polar.responseReplicas(g, tT, pT, 1.0, r, nboot=nboot, rng=rng)
        info = polar.debiasedInformation(resp, reps, th, cov, polar.THETA)
        return naive, polar.precisionFromInformation(info)

    def test_noInformation(self):
        naive, deb = self.sigmas(0.0, 20000)
        self.assertTrue(np.all(np.isfinite(naive[5:])))             # the artefact: odd parameters look constrained
        self.assertTrue(np.all((deb[5:] == np.inf) | (deb[5:] > 5 * naive[5:])), (naive, deb))
        self.assertTrue(np.all(np.isfinite(deb[:5])))              # the even parameters keep their information

    def test_unconstrainedFixed(self):
        """A parameter without information is unconstrained and the others are given with it fixed, whether its noise
        information falls just below or just above the threshold of its own weight."""
        for eps in (-1e-3, -1e-6):
            s = polar.precisionFromInformation(np.array([[1.0, 0.05], [0.05, eps]]))
            self.assertEqual(s[1], np.inf)
            self.assertAlmostEqual(s[0], 1.0)
        for c in (0.15, 0.3):           # a well-measured parameter strongly coupled to the unconstrained one stays
            s = polar.precisionFromInformation(np.array([[1.0, c], [c, -1e-3]]))
            self.assertEqual(s[1], np.inf)
            self.assertAlmostEqual(s[0], 1.0)
        # information at the noise level is not a constraint, even if its debiased value is positive
        noisy = polar.Information(np.array([[1.0, 0.0], [0.0, 0.01]]), np.array([[0.001, 0.0], [0.0, 0.02]]))
        s = polar.precisionFromInformation(noisy)
        self.assertEqual(s[1], np.inf)
        self.assertAlmostEqual(s[0], 1.0)
        s = polar.precisionFromInformation(np.array([[1.0, 0.05], [0.05, 0.5]]))
        self.assertTrue(np.all(np.isfinite(s)))
        self.assertAlmostEqual(s[0], np.sqrt(np.linalg.inv([[1.0, 0.05], [0.05, 0.5]])[0, 0]))

    def test_noInformationScale(self):
        """Without information the debiased diagonal of the odd parameters averages to zero over independent template
        samples: the subtraction has the right size (half or twice the noise term fails)."""
        th = np.array([0.55, 0.02, 0.0, 0.08, 0.0, -0.25, 0.03, 0.0])
        r = polar.thetaToParams(th)
        vals = []
        for seed in range(8):
            rng = np.random.default_rng(100 + seed)
            tT, pT = sampleDecays(rng, r, 1.0, 20000)
            g = self.estimators(rng, tT, pT, 0.0)
            resp = polar.responseMatrix(g, tT, pT, 1.0, r)
            tD, pD = sampleDecays(rng, r, 1.0, 20000)
            cov = polar.meanAndCov(self.estimators(rng, tD, pD, 0.0))[1]
            reps = polar.responseReplicas(g, tT, pT, 1.0, r, nboot=30, rng=rng)
            vals.append(np.diag(polar.debiasedInformation(resp, reps, th, cov, polar.ODD)))
        v = np.ravel(vals)
        self.assertLess(abs(v.mean()) / (v.std() / np.sqrt(len(v))), 3.0, v)

    def test_information(self):
        _, deb = self.sigmas(0.3, 20000)
        exact, _ = self.sigmas(0.3, 400000, nboot=2)
        np.testing.assert_allclose(deb, exact, rtol=0.25)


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


class TestProjectedPrecision(unittest.TestCase):
    """One estimator, P2(cos theta) of the true angle, for an unpolarized spin-1 decay: <P2> = 0.1 - 0.3 rho_00 and
    var(P2) = 1/5, so sigma(rho_00) = sqrt(0.2 / N) / 0.3 for N events, from data or from templates."""

    def setUp(self):
        rng = np.random.default_rng(11)
        self.n = 200000
        self.r0 = polar.thetaToParams(np.array([1 / 3, 0, 0, 0, 0, 0, 0, 0]))
        self.th, self.ph = sampleDecays(rng, self.r0, 1.0, self.n)
        self.g = (1.5 * np.cos(self.th) ** 2 - 0.5)[None, :]
        self.w = np.full(self.n, 0.25)              # a data yield of n / 4

    def expected(self, n):
        return np.sqrt(0.2 / n) / 0.3

    def test_dataCov(self):
        g = np.array([[1.0, -1.0] * 500])
        np.testing.assert_allclose(polar.dataCov(g, np.full(1000, 0.5)), [[1 / 500]])
        np.testing.assert_allclose(polar.dataCov(g, np.full(1000, 0.5), nData=50), [[1 / 50]])

    def test_dataTerm(self):
        s = polar.projectedPrecision(self.g, self.th, self.ph, self.w, self.r0, ['rho_00'],
                                     rng=np.random.default_rng(1))[0]
        np.testing.assert_allclose(s, [self.expected(self.n / 4)], rtol=0.03)

    def test_split(self):
        """Response from one half, covariance from the other, at the yield of the whole sample."""
        A = np.arange(self.n) % 2 == 0
        s = polar.projectedPrecision(self.g, self.th, self.ph, self.w, self.r0, ['rho_00'], response=A,
                                     rng=np.random.default_rng(2))[0]
        np.testing.assert_allclose(s, [self.expected(self.n / 4)], rtol=0.04)

    def test_templateTerm(self):
        """The template term is the precision at the number of simulated events, whatever their weight."""
        k = np.arange(self.n) < 20000
        sT = polar.projectedPrecision(self.g[:, k], self.th[k], self.ph[k], self.w[k], self.r0, ['rho_00'], nboot=200,
                                      rng=np.random.default_rng(3), template=True)[1]
        np.testing.assert_allclose(sT, [self.expected(20000)], rtol=0.2)

    def test_unconstrained(self):
        """P2 carries no information on Re rho_pm (an azimuthal harmonic): infinite, in both terms."""
        sD, sT = polar.projectedPrecision(self.g, self.th, self.ph, self.w, self.r0, ['Re_rho_pm'],
                                          rng=np.random.default_rng(4), template=True)[:2]
        self.assertTrue(np.isinf(sD[0]) and np.isinf(sT[0]))


class TestFitFixed(unittest.TestCase):
    def test_fixedValues(self):
        """Exact means of a linear response: the free parameter is recovered only with the others fixed at t0."""
        rng = np.random.default_rng(5)
        resp = polar.Response(rng.normal(size=7), rng.normal(size=(7, 8)), np.zeros(8))
        t0 = rng.normal(size=8) * 0.1
        val, _ = polar.fitFixed(resp.mean(t0), np.eye(7), resp, ['rho_00', 'Re_D'], t0)
        np.testing.assert_allclose(val, t0[[0, 3]], atol=1e-9)

if __name__ == '__main__':
    unittest.main()
