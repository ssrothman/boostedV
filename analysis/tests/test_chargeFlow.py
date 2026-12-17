"""Known answers of the transfer-form response and its replicas (analysis/studies/vpol/chargeFlow.py, planning/wp3.md
D2)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'studies', 'vpol'))
import chargeFlow as cf  # noqa: E402
from bvana import polar  # noqa: E402

EDGES = np.linspace(-1, 1, 11)
# a labelled top-frame-like state on the boundary: rho_++ = 3e-4
T_GEN = np.array([0.70, 0.0, 0.0, 0.0, 0.0, -0.2994, 0.0, 0.0])


def draw(t, n, rng):
    """Fermion angles drawn from W_r (p- = 1) by accept-reject."""
    r = polar.thetaToParams(t)
    out = []
    while sum(x.shape[1] for x in out) < n:
        c, ph = rng.uniform(-1, 1, 4 * n), rng.uniform(0, 2 * np.pi, 4 * n)
        th = np.arccos(c)
        W = polar.decayDensity(th, ph, r, np.ones(len(c)))
        keep = rng.uniform(0, 0.5, len(c)) < W
        out.append(np.stack([th[keep], ph[keep]]))
    a = np.concatenate(out, axis=1)[:, :n]
    return a[0], a[1]


class TestTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(3)
        cls.I = cf.binIntegrals(EDGES)
        cls.th, cls.ph = draw(T_GEN, 1_000_000, rng)
        cls.b = cf.cosBin(cls.th, EDGES)
        nb = len(EDGES) - 1
        cls.A = 0.3 + 0.06 * np.arange(nb)                  # acceptance, constant within a bin
        cls.f = np.array([np.arange(nb) / 10, (np.arange(nb) % 3).astype(float)])
        cls.sel = rng.uniform(size=len(cls.th)) < cls.A[cls.b]
        cls.g = cls.f[:, cls.b[cls.sel]] + rng.normal(0, 0.5, (2, cls.sel.sum()))

    def test_integrals(self):
        np.testing.assert_allclose(self.I.sum(axis=1), 1.0, atol=1e-5)
        frac = np.bincount(self.b, minlength=len(EDGES) - 1) / len(self.b)
        # I is affine in theta: I(r) = I(r0) + sum_i t_i (I(r0 + T_i) - I(r0))
        Ir = self.I[0] + (self.I[1:] - self.I[0]).T @ T_GEN
        np.testing.assert_allclose(frac, Ir, atol=4 * np.sqrt(Ir / len(self.b)).max())

    def test_mean_matches_analytic(self):
        resp = cf.transferResponse(self.g, self.b[self.sel], np.ones(self.sel.sum()), self.b, np.ones(len(self.b)),
                                   self.I)
        for dt in (np.zeros(8), 0.005 * np.eye(8)[5], 0.05 * np.eye(8)[0] - 0.02 * np.eye(8)[5]):
            t = T_GEN + dt
            Ir = self.I[0] + (self.I[1:] - self.I[0]).T @ t
            exact = (self.f * Ir * self.A).sum(axis=1) / (Ir * self.A).sum()
            np.testing.assert_allclose(resp.mean(t), exact, atol=0.004)
        # planted defect: the acceptance left out (denominators from the selected events)
        bad = cf.transferResponse(self.g, self.b[self.sel], np.ones(self.sel.sum()), self.b[self.sel],
                                  np.ones(self.sel.sum()), self.I)
        Ir = self.I[0] + (self.I[1:] - self.I[0]).T @ T_GEN
        exact = (self.f * Ir * self.A).sum(axis=1) / (Ir * self.A).sum()
        self.assertGreater(np.abs(bad.mean(T_GEN) - exact).max(), 0.02)

    def test_plant_recovered(self):
        """An independent sample reweighted to Delta + 0.005 (away from the boundary) is fitted to the plant."""
        rng = np.random.default_rng(4)
        th, ph = draw(T_GEN, 1_000_000, rng)
        b = cf.cosBin(th, EDGES)
        sel = rng.uniform(size=len(th)) < self.A[b]
        g = self.f[:, b[sel]] + rng.normal(0, 0.5, (2, sel.sum()))
        w = cf.plantWeights(th[sel], ph[sel], polar.thetaToParams(T_GEN), 'Delta', 0.005)
        resp = cf.transferResponse(self.g, self.b[self.sel], np.ones(self.sel.sum()), self.b, np.ones(len(self.b)),
                                   self.I)
        free = ['rho_00', 'Delta']
        x0 = cf.fitFree(g, np.ones(sel.sum()), resp, free, T_GEN)
        x1 = cf.fitFree(g, w, resp, free, T_GEN)
        self.assertAlmostEqual(x1[1] - x0[1], 0.005, delta=0.0006)
        self.assertAlmostEqual(x1[0] - x0[0], 0.0, delta=0.0006)


class TestTransferReplicas(unittest.TestCase):
    """The replica spreads of transferReplicas and transferShift against the spread over M independent samples (known
    answer: equal). Replicas: the boundary state with an acceptance up to 0.9 per cos theta bin, so that the binomial
    noise of the acceptance matters (denominators held fixed in the replicas give A / D instead of A (1 - A) / D).
    Shift: a plant Delta + 0.005 on the same events, at a state away from the boundary (rho_++ = 0.05: at the boundary
    the plant weights reach 9 and the replica sigma of a sample is heavy-tailed); its numerator noise is correlated
    with the response slope, which a response held fixed in the replicas loses."""
    M, N = 60, 30000
    T_MID = np.array([0.70, 0.0, 0.0, 0.0, 0.0, -0.2, 0.0, 0.0])

    @classmethod
    def sample(cls, t, seed):
        rng = np.random.default_rng(seed)
        th, ph = draw(t, cls.M * cls.N, rng)
        b = cf.cosBin(th, EDGES)
        nb = len(EDGES) - 1
        sel = rng.uniform(size=len(th)) < (0.45 + 0.05 * np.arange(nb))[b]
        return th, ph, b, sel, np.array([np.arange(nb) / 10, (np.arange(nb) % 3).astype(float)])[:, b], rng

    @classmethod
    def setUpClass(cls):
        cls.I = cf.binIntegrals(EDGES)
        cls.part = np.arange(cls.M * cls.N) // cls.N
        cls.ids = np.arange(cls.M * cls.N)

    def test_replicas(self):
        _, _, b, sel, f, rng = self.sample(T_GEN, 8)
        g = f + rng.normal(0, 0.05, f.shape)
        free = ['rho_00', 'Delta']
        gbar = np.average(g[:, sel], axis=1)
        cov = 25 * polar.meanAndCov(g[:, sel])[1]
        fits, sig = [], []
        for m in range(self.M):
            s, a = sel & (self.part == m), self.part == m
            one = np.ones(s.sum())
            resp = cf.transferResponse(g[:, s], b[s], one, b[a], np.ones(a.sum()), self.I)
            fits.append(polar.fitFixed(gbar, cov, resp, free, T_GEN)[0])
            if m < 10:
                reps = cf.transferReplicas(g[:, s], b[s], one, self.ids[s], b[a], np.ones(a.sum()), self.ids[a],
                                           self.I, 30, np.random.default_rng(m), len(self.ids))
                sig.append(np.std([polar.fitFixed(gbar, cov, r, free, T_GEN)[0] for r in reps], axis=0, ddof=1))
        ratio = np.mean(sig, axis=0) / np.std(fits, axis=0, ddof=1)
        np.testing.assert_array_less(np.abs(ratio - 1), 0.25, ratio)

    def test_shift(self):
        th, ph, b, sel, f, rng = self.sample(self.T_MID, 9)
        g = f + rng.normal(0, 3.0, f.shape)
        plant = cf.plantWeights(th, ph, polar.thetaToParams(self.T_MID), 'Delta', 0.005)
        free = ['rho_00', 'Delta']
        central, sig = [], []
        for m in range(self.M):
            s, a = sel & (self.part == m), self.part == m
            sh, er, _ = cf.transferShift(g[:, s], b[s], np.ones(s.sum()), self.ids[s], g[:, s], plant[s], self.ids[s],
                                         b[a], np.ones(a.sum()), self.ids[a], self.I, self.T_MID, free,
                                         20 if m < 20 else 2, np.random.default_rng(m), len(self.ids))
            central.append(sh)
            if m < 20:
                sig.append(er)
        central = np.array(central)
        self.assertAlmostEqual(central[:, 1].mean(), 0.005, delta=3 * central[:, 1].std() / np.sqrt(self.M))
        ratio = np.mean(sig, axis=0) / central.std(axis=0, ddof=1)
        np.testing.assert_array_less(np.abs(ratio - 1), 0.25, ratio)

if __name__ == '__main__':
    unittest.main()
