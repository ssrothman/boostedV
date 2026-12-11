"""Known-answer tests of bvana.joint.debiasedInformation and joint.ratioTemplateReplicas (python -m unittest
tests.test_jointDebiased from analysis/, dev env)."""
import unittest

import numpy as np

from bvana import joint, polar

N = joint.N


def ratioJacobianRef(G, Nn, Theta, free):
    """d/dTheta_f of (G . Theta) / (Nn . Theta) by the quotient rule, written independently of joint."""
    num = np.einsum('kab,ab->k', G, Theta)
    den = np.sum(Nn * Theta)
    Gf = G.reshape(G.shape[0], -1)[:, free]
    nf = Nn.ravel()[free]
    return (Gf * den - np.outer(num, nf)) / den ** 2


def randomCov(rng, K):
    L = rng.normal(size=(K, K))
    return L @ L.T + K * np.eye(K)


def uniformDecays(rng, n):
    return np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)


def randomTheta(rng):
    G = rng.normal(size=(9, 9)) + 1j * rng.normal(size=(9, 9))
    r = G @ G.conj().T
    return joint.thetaFromRho12(r / np.trace(r).real)


class TestDebiasedAlgebra(unittest.TestCase):
    """Synthetic templates (G, Nn) with a non-default, non-contiguous set of free parameters."""
    K = 6
    FREE = np.array([3, 10, 22, 40, 71])

    def setUp(self):
        self.rng = np.random.default_rng(31)
        self.G = self.rng.normal(size=(self.K, N, N))
        self.Nn = self.rng.uniform(0.5, 1.5, (N, N))
        self.cov = randomCov(self.rng, self.K)

    def test_identicalReplicas(self):
        """Replicas equal to the nominal carry no noise: the debiased information is J^T C^-1 J exactly."""
        Theta = 0.1 * self.rng.normal(size=(N, N))
        Theta[0, 0] = 1.0
        info = joint.debiasedInformation(self.G, self.Nn, [(self.G, self.Nn)] * 4, Theta, self.cov, self.FREE)
        J = ratioJacobianRef(self.G, self.Nn, Theta, self.FREE)
        np.testing.assert_allclose(np.asarray(info), J.T @ np.linalg.solve(self.cov, J), rtol=1e-10, atol=1e-12)
        np.testing.assert_allclose(info.noise, 0.0, atol=1e-12)

    def test_injectedNoise(self):
        """Replicas G + eps with eps ~ N(0, s_a^2) iid in the free columns only, at a Theta that is zero on the free
        entries (so the replica means do not move): dJ = eps / D exactly, and the removed term has the expectation
        E[dJ^T C^-1 dJ] = diag(s_a^2) tr(C^-1) / D^2, D = Nn . Theta; the debiased plus removed term is J^T C^-1 J."""
        Theta = 0.1 * self.rng.normal(size=(N, N))
        Theta[0, 0] = 1.0
        Theta.ravel()[self.FREE] = 0.0
        s = np.array([0.05, 0.1, 0.2, 0.3, 0.4])          # a different scale per parameter: the order matters
        R = 2000
        reps = []
        for _ in range(R):
            g = self.G.copy().reshape(self.K, -1)
            g[:, self.FREE] += self.rng.normal(size=(self.K, len(self.FREE))) * s
            reps.append((g.reshape(self.K, N, N), self.Nn))
        info = joint.debiasedInformation(self.G, self.Nn, reps, Theta, self.cov, self.FREE)
        Ci = np.linalg.inv(self.cov)
        D = np.sum(self.Nn * Theta)
        expect = np.diag(s ** 2) * np.trace(Ci) / D ** 2
        # sd of the replica estimate: var(eps^T Ci eps) = 2 s^4 tr(Ci^2), off-diagonal s_a^2 s_b^2 tr(Ci^2)
        sd = np.sqrt(np.outer(s ** 2, s ** 2) * np.trace(Ci @ Ci) * (1 + np.eye(len(s))) / (R - 1)) / D ** 2
        self.assertLess(np.max(np.abs(info.noise - expect) / sd), 5.0, (info.noise, expect))
        J = ratioJacobianRef(self.G, self.Nn, Theta, self.FREE)
        np.testing.assert_allclose(np.asarray(info) + info.noise, J.T @ Ci @ J, rtol=1e-9, atol=1e-12)

    def test_injectedMeanNoise(self):
        """Replicas with eps_k ~ N(0, s^2) iid added to one fixed column c of G: the means move by eps Theta_c / D and
        dJ = -eps Theta_c nf^T / D^2 exactly (the Jacobian taken at Theta, not at a refit), so the removed term has
        the expectation s^2 Theta_c^2 tr(C^-1) nf nf^T / D^4."""
        Theta = 0.1 * self.rng.normal(size=(N, N))
        Theta[0, 0] = 1.0
        c, s, R = 0, 0.3, 2000
        reps = []
        for _ in range(R):
            g = self.G.copy().reshape(self.K, -1)
            g[:, c] += self.rng.normal(size=self.K) * s
            reps.append((g.reshape(self.K, N, N), self.Nn))
        info = joint.debiasedInformation(self.G, self.Nn, reps, Theta, self.cov, self.FREE)
        Ci = np.linalg.inv(self.cov)
        D = np.sum(self.Nn * Theta)
        nf = self.Nn.ravel()[self.FREE]
        scale = s ** 2 * Theta.ravel()[c] ** 2 / D ** 4
        expect = scale * np.trace(Ci) * np.outer(nf, nf)
        # rank one: noise_ab = nf_a nf_b q, q = scale * mean over replicas of eps^T Ci eps / s^2, var 2 tr(Ci^2)/(R-1)
        sd = scale * np.abs(np.outer(nf, nf)) * np.sqrt(2 * np.trace(Ci @ Ci) / (R - 1))
        self.assertLess(np.max(np.abs(info.noise - expect) / sd), 5.0, (info.noise, expect))


class TestReplicas(unittest.TestCase):
    def test_poissonBootstrap(self):
        """One-hot basis densities: event n fills only the cell (a_n, b_n), so the replica cell of Nn is
        c_n w_n / wGen_n with c_n the event's Poisson count, and that of G is obs_kn times it. The counts are
        integers >= 0, with mean 1 and variance 1 over replicas, and independent between events."""
        rng = np.random.default_rng(5)
        cells = [(0, 0), (1, 4), (3, 2), (8, 8), (5, 7), (2, 6)]
        n = len(cells)
        w1, w2 = np.zeros((N, n)), np.zeros((N, n))
        for i, (a, b) in enumerate(cells):
            w1[a, i] = w2[b, i] = 1.0
        obs = rng.normal(size=(2, n))
        weights = np.array([0.7, 1.3, 2.1, 0.45, 1.9, 0.85])
        wGen = np.array([1.6, 0.8, 2.4, 1.1, 0.55, 3.0])
        a, b = np.array(cells).T
        G0, N0 = joint.ratioTemplates(obs, w1, w2, wGen, weights)
        np.testing.assert_allclose(N0[a, b], weights / wGen)
        np.testing.assert_allclose(G0[:, a, b], obs * weights / wGen)
        nboot = 4000
        reps = joint.ratioTemplateReplicas(obs, w1, w2, wGen, weights, nboot=nboot, rng=np.random.default_rng(9))
        self.assertEqual(len(reps), nboot)
        other = np.ones((N, N), bool)
        other[a, b] = False
        c = []
        for G, Nn in reps:
            self.assertTrue(np.all(Nn[other] == 0) and np.all(G[:, other] == 0))
            ci = Nn[a, b] * wGen / weights
            np.testing.assert_allclose(G[:, a, b], obs * ci * weights / wGen, rtol=1e-12, atol=1e-14)
            c.append(ci)
        c = np.array(c)
        np.testing.assert_allclose(c, np.round(c), atol=1e-9)
        self.assertTrue(np.all(np.round(c) >= 0))
        se = 1 / np.sqrt(nboot)
        np.testing.assert_array_less(np.abs(c.mean(0) - 1), 5 * se)
        np.testing.assert_array_less(np.abs(c.var(0, ddof=1) - 1), 5 * np.sqrt(3.0 / nboot))   # mu4 = 4 for Poisson(1)
        corr = np.corrcoef(c.T)[np.triu_indices(n, 1)]
        np.testing.assert_array_less(np.abs(corr), 5 * se)


class TestInformationControls(unittest.TestCase):
    """Decays drawn uniformly (wGen = 1: the ratio does not depend on its normalisation), reweighted to a physical
    Theta. Free parameters Theta_10 (ravel index 9) and Theta_02 (index 2), and two more."""
    FREE = np.array([9, 2, 30, 50])

    @classmethod
    def setUpClass(cls):
        cls.Theta = randomTheta(np.random.default_rng(3))

    def events(self, rng, n):
        t1, p1 = uniformDecays(rng, n)
        t2, p2 = uniformDecays(rng, n)
        return t1, p1, t2, p2, joint.basisDensities(t1, p1, 1.0), joint.basisDensities(t2, p2, 1.0)

    def test_pairedObservables(self):
        """obs = (f_1(O1), f_2(O2), noise): the reweighted means are Theta_10, Theta_02 and a constant, so the exact
        Jacobian on (Theta_10, Theta_02, ...) is [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]] and the debiased
        precision of Theta_10, Theta_02 at a large template sample is that of J^T C^-1 J."""
        rng = np.random.default_rng(12)
        t1, p1, t2, p2, w1, w2 = self.events(rng, 200000)
        obs = np.vstack([joint.dualFunctions(t1, p1, 1.0)[1], joint.dualFunctions(t2, p2, 1.0)[2],
                         rng.normal(size=len(t1))])
        G, Nn = joint.ratioTemplates(obs, w1, w2, np.ones(len(t1)))
        reps = joint.ratioTemplateReplicas(obs, w1, w2, np.ones(len(t1)), nboot=20, rng=rng)
        cov = np.diag([0.02, 0.03, 0.05]) ** 2
        info = joint.debiasedInformation(G, Nn, reps, self.Theta, cov, self.FREE[:2])
        Jtrue = np.array([[1.0, 0.0], [0.0, 1.0], [0.0, 0.0]])
        exact = np.sqrt(np.diag(np.linalg.inv(Jtrue.T @ np.linalg.solve(cov, Jtrue))))
        np.testing.assert_allclose(polar.precisionFromInformation(info), exact, rtol=0.05)

    def test_noInformation(self):
        """Observables independent of the decays carry no information: the debiased diagonal scatters about zero
        over independent template samples, while the plain J^T C^-1 J is positive."""
        vals, plain = [], []
        cov = np.diag([0.02, 0.03, 0.05]) ** 2
        for seed in range(8):
            rng = np.random.default_rng(200 + seed)
            t1, p1, t2, p2, w1, w2 = self.events(rng, 5000)
            obs = rng.normal(size=(3, len(t1)))
            G, Nn = joint.ratioTemplates(obs, w1, w2, np.ones(len(t1)))
            reps = joint.ratioTemplateReplicas(obs, w1, w2, np.ones(len(t1)), nboot=30, rng=rng)
            info = joint.debiasedInformation(G, Nn, reps, self.Theta, cov, self.FREE)
            vals.append(np.diag(np.asarray(info)))
            plain.append(np.diag(np.asarray(info) + info.noise))
        # the debiased values scatter about zero (skewed: 2 to 19 of 32 positive over 50 seed sets), the plain ones
        # are all positive; the size of the removed term is pinned by test_injectedNoise, not here
        self.assertLessEqual(np.sum(np.ravel(vals) > 0), 22)
        self.assertTrue(np.all(np.ravel(plain) > 0))

if __name__ == '__main__':
    unittest.main()
