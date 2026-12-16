"""Known answers of studies/vpol/information.py: the Fisher information of the decay density by quadrature against
the second derivative of the log-likelihood (finite differences in the parameters, no scores), and the precision of
the score estimators through polar's response against the quadrature, without and with a kinematics-dependent
acceptance."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'studies', 'vpol'))
import information  # noqa: E402
from bvana import polar, spin, ttspin  # noqa: E402

R = np.array([0.2724, 0.4553, 0.2723, 0.038, -0.0001, -0.0286, 0.0007, -0.0379, 0.0005])
R_TOP = np.array([0.01, 0.69, 0.30, 0, 0, 0, 0, 0, 0])      # a top-frame-like state: large odd part
EVEN = list(polar.EVEN)


def fisherByCurvature(r, accept=None, n=300, h=1e-3):
    """-E[d^2 log(W / P_acc)] by central differences of the log of the renormalised density in the THETA
    parameters, midpoint grid."""
    c = (np.arange(n) + 0.5) / n * 2 - 1
    p = (np.arange(n) + 0.5) / n * 2 * np.pi - np.pi
    C, P = (x.ravel() for x in np.meshgrid(c, p, indexing='ij'))
    a = np.ones(len(C), bool) if accept is None else accept(C, P)
    th, ph, pm = np.arccos(C[a]), P[a], np.full(a.sum(), 0.5)
    t0 = polar.paramsToTheta(r)

    def logL(t):
        W = polar.decayDensity(th, ph, polar.thetaToParams(t), pm)
        return np.log(W / W.sum())
    W0 = polar.decayDensity(th, ph, r, pm)
    W0 = W0 / W0.sum()
    idx = [polar.THETA.index(x) for x in EVEN]
    out = np.zeros((5, 5))
    for i, a_ in enumerate(idx):
        for j, b_ in enumerate(idx):
            e = lambda k: np.eye(8)[k] * h  # noqa: E731
            d2 = (logL(t0 + e(a_) + e(b_)) - logL(t0 + e(a_) - e(b_)) - logL(t0 - e(a_) + e(b_))
                  + logL(t0 - e(a_) - e(b_))) / (4 * h * h)
            out[i, j] = -(W0 * d2).sum()
    return out


def sample(n, rng, r=R):
    rho = np.repeat(spin.rhoMatrix(r)[None], n, axis=0)
    return ttspin.sampleDecay(rho, rng, pMinus=0.5)


class TestQuadrature(unittest.TestCase):
    def test_against_curvature(self):
        for accept in (None, lambda C, P: np.abs(C) < 0.6):
            np.testing.assert_allclose(information.fisherQuadrature(R, accept=accept, nCos=300, nPhi=300),
                                       fisherByCurvature(R, accept), rtol=2e-3, atol=2e-4)


class TestScoreSet(unittest.TestCase):
    def test_full_range(self):
        """The score set through the response reaches the Fisher bound (sigma within 3%)."""
        rng = np.random.default_rng(11)
        n = 200000
        for r in (R, R_TOP):
            th, ph = sample(n, rng, r)
            s = information.scores(th, ph, r)
            sig = polar.projectedPrecision(s, th, ph, np.ones(n), r, free=EVEN, pMinus=np.full(n, 0.5), nboot=10,
                                           rng=rng)[0]
            want = np.sqrt(np.diag(np.linalg.inv(n * information.fisherQuadrature(r))))
            np.testing.assert_allclose(sig, want, rtol=0.03)

    def test_cells(self):
        """A selection |cos theta| < c_max(cell), cells equally populated before it. Known answers by quadrature: the
        information of the joint density of (cell, angles) after the selection, Cov[s] over all selected events
        (reached by the scores through the response, and by fisherOfSample); and the conditional one, the mean
        within-cell covariance (fisherOfSample with the cells)."""
        rng = np.random.default_rng(12)
        n = 300000
        th, ph = sample(n, rng)
        cell = rng.integers(0, 3, n)
        cmax = np.array([0.95, 0.6, 0.3])
        sel = np.abs(np.cos(th)) < cmax[cell]
        th, ph, cell = th[sel], ph[sel], cell[sel]
        mom = [information.momentsQuadrature(R, accept=lambda C, P, c=c: np.abs(C) < cmax[c]) for c in range(3)]
        f = np.array([x[0] for x in mom]) / sum(x[0] for x in mom)
        mean = sum(fc * x[1] for fc, x in zip(f, mom))
        joint = sum(fc * x[2] for fc, x in zip(f, mom)) - np.outer(mean, mean)
        cond = sum(fc * (x[2] - np.outer(x[1], x[1])) for fc, x in zip(f, mom))
        self.assertTrue(np.all(np.linalg.eigvalsh(joint - cond) > -1e-12))
        m = len(th)
        want = np.sqrt(np.diag(np.linalg.inv(m * joint)))
        s = information.scores(th, ph, R)
        for g in (s, information.cellScores(s, cell, 3)):
            sig = polar.projectedPrecision(g, th, ph, np.ones(m), R, free=EVEN, pMinus=np.full(m, 0.5), nboot=10,
                                           rng=rng)[0]
            np.testing.assert_allclose(sig, want, rtol=0.03)
        for got, ref in ((information.fisherOfSample(s, np.ones(m)), joint),
                         (information.fisherOfSample(s, np.ones(m), cell), cond)):
            np.testing.assert_allclose(np.sqrt(np.diag(np.linalg.inv(got))), np.sqrt(np.diag(np.linalg.inv(ref))),
                                       rtol=0.02)


if __name__ == '__main__':
    unittest.main()
