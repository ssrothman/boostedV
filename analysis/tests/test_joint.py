"""Tests of bvana.joint (python -m unittest tests.test_joint from analysis/, dev env)."""
import unittest

import numpy as np

from bvana import joint, polar, spin


def randomRho12(rng):
    G = rng.normal(size=(9, 9)) + 1j * rng.normal(size=(9, 9))
    r = G @ G.conj().T
    return r / np.trace(r).real


def sample(rho, n, rng):
    """Accept-reject toy decays (theta1, phi1, theta2, phi2) from the joint density of rho (W decays, pMinus = 1)."""
    Theta = joint.thetaFromRho12(rho)
    out, wmax = [], None
    while sum(len(o[0]) for o in out) < n:
        m = 4 * n
        t1, t2 = np.arccos(rng.uniform(-1, 1, m)), np.arccos(rng.uniform(-1, 1, m))
        p1, p2 = rng.uniform(-np.pi, np.pi, m), rng.uniform(-np.pi, np.pi, m)
        W = joint.generatorDensity(joint.basisDensities(t1, p1, 1.0), joint.basisDensities(t2, p2, 1.0), Theta)
        wmax = wmax or 1.5 * W.max()
        k = rng.uniform(0, wmax, m) < W
        out.append((t1[k], p1[k], t2[k], p2[k]))
    return [np.concatenate([o[i] for o in out])[:n] for i in range(4)]


class TestBasis(unittest.TestCase):
    def test_duality(self):
        x, wx = np.polynomial.legendre.leggauss(24)
        phi = (np.arange(48) + 0.5) * 2 * np.pi / 48
        T, P = np.meshgrid(np.arccos(x), phi, indexing='ij')
        wq = np.outer(wx, np.full(48, 2 * np.pi / 48))
        for pm in (1.0, 0.7):
            f, w = joint.dualFunctions(T, P, pm), joint.basisDensities(T, P, pm)
            I = np.einsum('aij,bij,ij->ab', f, w, wq)
            np.testing.assert_allclose(I, np.eye(9), atol=1e-10)

    def test_single_matches_theta(self):
        # B_0 + sum theta_a B_a is the rho of polar.thetaToParams
        t = np.array([0.4, 0.1, -0.05, 0.2, 0.03, -0.3, 0.1, 0.02])
        B = joint.basis()
        rho = B[0] + np.tensordot(t, B[1:], axes=1)
        np.testing.assert_allclose(rho, spin.rhoMatrix(polar.thetaToParams(t)), atol=1e-14)

    def test_roundtrip_and_marginals(self):
        rng = np.random.default_rng(1)
        rho = randomRho12(rng)
        Th = joint.thetaFromRho12(rho)
        np.testing.assert_allclose(joint.rho12(Th), rho, atol=1e-12)
        self.assertAlmostEqual(Th[0, 0], 1.0, places=12)
        B = joint.basis()
        r1 = np.einsum('ikjk->ij', rho.reshape(3, 3, 3, 3))
        np.testing.assert_allclose(B[0] + np.tensordot(Th[1:, 0], B[1:], axes=1), r1, atol=1e-12)
        r2 = np.einsum('kikj->ij', rho.reshape(3, 3, 3, 3))
        np.testing.assert_allclose(B[0] + np.tensordot(Th[0, 1:], B[1:], axes=1), r2, atol=1e-12)


class TestToys(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(7)
        cls.rhoGen, cls.rhoNew = randomRho12(rng), randomRho12(rng)
        cls.ev = sample(cls.rhoGen, 150000, rng)

    def pullChi2(self, est, cov, truth):
        i = joint.freeIndex()
        d = (est.ravel() - truth.ravel())[i]
        return d @ np.linalg.solve(cov[np.ix_(i, i)], d)

    def test_truth_extraction(self):
        t1, p1, t2, p2 = self.ev
        Th, cov = joint.truthTheta(joint.dualFunctions(t1, p1, 1.0), joint.dualFunctions(t2, p2, 1.0))
        chi2 = self.pullChi2(Th, cov, joint.thetaFromRho12(self.rhoGen))
        self.assertLess(chi2, 80 + 4 * np.sqrt(160))          # 80 dof, 4 sigma
        self.assertGreater(chi2, 80 - 4 * np.sqrt(160))
        # wrong truth (another state) is rejected
        self.assertGreater(self.pullChi2(Th, cov, joint.thetaFromRho12(self.rhoNew)), 1000)

    def reweighted(self, wGenTheta):
        t1, p1, t2, p2 = self.ev
        w1, w2 = joint.basisDensities(t1, p1, 1.0), joint.basisDensities(t2, p2, 1.0)
        f1, f2 = joint.dualFunctions(t1, p1, 1.0), joint.dualFunctions(t2, p2, 1.0)
        obs = (f1[:, None] * f2[None, :]).reshape(81, -1)
        wGen = joint.generatorDensity(w1, w2, wGenTheta)
        T = joint.templates(np.vstack([obs, np.ones(obs.shape[1])]), w1, w2, wGen)
        S = joint.templateMean(T, joint.thetaFromRho12(self.rhoNew))
        return (S[:-1] / S[-1]).reshape(9, 9)

    def test_template_reweighting(self):
        new = joint.thetaFromRho12(self.rhoNew)
        got = self.reweighted(joint.thetaFromRho12(self.rhoGen))
        i = joint.freeIndex()
        self.assertLess(np.max(np.abs(got.ravel()[i] - new.ravel()[i])), 0.05)
        # the generator density must be the joint one: the product of the marginals reweights to a wrong state
        g = joint.thetaFromRho12(self.rhoGen)
        prod = np.outer(g[:, 0], g[0, :])
        bad = self.reweighted(prod)
        self.assertGreater(np.max(np.abs(bad.ravel()[i] - new.ravel()[i])), 0.1)



class TestRatioFit(unittest.TestCase):
    """Acceptance depending on the decay angles and smeared observables: the fit to an independent pseudo-data sample
    recovers its Theta with pulls of unit width, and ignoring the acceptance (the ratio) biases it."""

    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(11)
        cls.rhoMC, cls.rhoData = randomRho12(rng), randomRho12(rng)
        cls.mc = cls.observe(sample(cls.rhoMC, 200000, rng), rng)
        cls.data = cls.observe(sample(cls.rhoData, 20000, rng), rng)   # small against the MC: template statistics negligible

    @staticmethod
    def observe(ev, rng):
        t1, p1, t2, p2 = ev
        acc = (np.cos(t1) < 0.6) | (np.cos(t2) > -0.3)
        f1 = joint.dualFunctions(t1, p1, 1.0) + rng.normal(0, 0.5, (9, len(t1)))
        f2 = joint.dualFunctions(t2, p2, 1.0) + rng.normal(0, 0.5, (9, len(t1)))
        f1[0], f2[0] = 1, 1
        obs = (f1[:, None] * f2[None, :]).reshape(81, -1)[1:]
        return {'obs': obs[:, acc], 'w1': joint.basisDensities(t1, p1, 1.0)[:, acc],
                'w2': joint.basisDensities(t2, p2, 1.0)[:, acc], 'ev': [x[acc] for x in ev], 'all': ev}

    def fit(self):
        mc, data = self.mc, self.data
        thGen = joint.thetaFromRho12(self.rhoMC)
        G, Nn = joint.ratioTemplates(mc['obs'], mc['w1'], mc['w2'], joint.generatorDensity(mc['w1'], mc['w2'], thGen))
        gbar, cov = joint.weightedMeanCov(data['obs'], np.ones(data['obs'].shape[1]))
        return joint.fitRatio(gbar, cov, G, Nn)

    def test_pulls(self):
        Th, V = self.fit()
        truth = joint.thetaFromRho12(self.rhoData)
        i = joint.freeIndex()
        pulls = (Th.ravel()[i] - truth.ravel()[i]) / np.sqrt(np.diag(V))
        self.assertLess(abs(pulls.mean()), 0.4)
        self.assertGreater(pulls.std(), 0.75)
        self.assertLess(pulls.std(), 1.3)
        chi2 = (Th.ravel()[i] - truth.ravel()[i]) @ np.linalg.solve(V, Th.ravel()[i] - truth.ravel()[i])
        self.assertLess(chi2, 80 + 5 * np.sqrt(160))

    def test_no_ratio_biased(self):
        # pseudo-data = the MC itself reweighted to the data state (no statistical difference to the templates): the
        # ratio fit returns that state almost exactly, the fit without the acceptance ratio is far off
        mc = self.mc
        thGen, thNew = joint.thetaFromRho12(self.rhoMC), joint.thetaFromRho12(self.rhoData)
        wGen = joint.generatorDensity(mc['w1'], mc['w2'], thGen)
        rw = joint.generatorDensity(mc['w1'], mc['w2'], thNew) / wGen
        gbar, cov = joint.weightedMeanCov(mc['obs'], rw)
        G, Nn = joint.ratioTemplates(mc['obs'], mc['w1'], mc['w2'], wGen)
        flat = np.zeros_like(Nn)
        flat[0, 0] = joint.templateMean(Nn, thGen)
        i = joint.freeIndex()
        chi2 = []
        for norm in (Nn, flat):
            Th, V = joint.fitRatio(gbar, cov, G, norm)
            d = Th.ravel()[i] - thNew.ravel()[i]
            chi2.append(d @ np.linalg.solve(V, d))
        self.assertLess(chi2[0], 1.0)
        self.assertGreater(chi2[1], 100.0)

    def test_stationary(self):
        # the fit minimises chi2 of the ratio model: its gradient vanishes at the result (the linearised start, in which
        # the noisy means enter the design matrix, does not satisfy this)
        mc, data = self.mc, self.data
        thGen = joint.thetaFromRho12(self.rhoMC)
        G, Nn = joint.ratioTemplates(mc['obs'], mc['w1'], mc['w2'], joint.generatorDensity(mc['w1'], mc['w2'], thGen))
        gbar, cov = joint.weightedMeanCov(data['obs'], np.ones(data['obs'].shape[1]))
        free = joint.freeIndex()[:40]        # over-determined (80 means): with 80 free the system is exact for any solver
        start = thGen.copy()
        Th, V = joint.fitRatio(gbar, cov, G, Nn, free=free, start=start)
        J = joint.ratioJacobian(G, Nn, Th, free)
        grad = J.T @ np.linalg.solve(cov, gbar - joint.ratioMean(G, Nn, Th))
        self.assertLess(np.max(np.abs(grad * np.sqrt(np.diag(V)))), 1e-4)   # in units of the parameter sigma

    def test_projected_cov(self):
        mc, data = self.mc, self.data
        thGen = joint.thetaFromRho12(self.rhoMC)
        G, Nn = joint.ratioTemplates(mc['obs'], mc['w1'], mc['w2'], joint.generatorDensity(mc['w1'], mc['w2'], thGen))
        gbar, cov = joint.weightedMeanCov(data['obs'], np.ones(data['obs'].shape[1]))
        _, V = joint.fitRatio(gbar, cov, G, Nn)
        P = joint.projectedCov(G, Nn, joint.thetaFromRho12(self.rhoData), cov)
        r = np.sqrt(np.diag(V) / np.diag(P))
        self.assertLess(np.max(np.abs(r - 1)), 0.15)
if __name__ == '__main__':
    unittest.main()
