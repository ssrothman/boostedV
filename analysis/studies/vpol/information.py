"""The information on the density-matrix parameters that a perfect measurement of the decay angles would give, for
the information-against-the-in-jet-bound study (planning/wp3.md, study B).

scores: s_i = (dW/dtheta_i) / W of the decay density W(Omega | rho) at a reference state (W is affine in the THETA
parameters of bvana.polar, so the derivative is exact), usable as estimators through polar's response; fisherOfSample:
the information per event of a selected sample from its scores; momentsQuadrature and fisherQuadrature: the same for
the density restricted to an acceptance region and renormalised, by quadrature on a grid (the known answers);
cellScores: the scores times the indicators of kinematic cells.

Environment: mambaforge dev or the coffea container.
"""
import numpy as np

from bvana import polar


def scores(theta, phi, r, free=polar.EVEN, pMinus=0.5):
    """(len(free), n) score functions of the parameters `free` at spin params r (9,), density with P(fermion helicity
    -1) = pMinus (0.5: the fermion and antifermion not told apart, as for a hadronic decay)."""
    r0, T = polar.affineTheta()
    pm = np.full(np.shape(theta), pMinus, dtype=float)
    W = polar.decayDensity(theta, phi, r, pm)
    W0 = polar.decayDensity(theta, phi, r0, pm)
    return np.array([(polar.decayDensity(theta, phi, r0 + T[:, polar.THETA.index(p)], pm) - W0) / W for p in free])


def cellScores(s, cell, nCells):
    """(len(s) * nCells, n): each score times the indicator of each cell (cell: (n,) integers in [0, nCells))."""
    return np.concatenate([s * (cell == c) for c in range(nCells)])


def momentsQuadrature(r, free=polar.EVEN, accept=None, pMinus=0.5, nCos=400, nPhi=400):
    """(P_acc, E_acc[s], E_acc[s s^T]) of the decay density at r over the region accept(cosTheta, phi) (None:
    everywhere): its probability and the moments of the scores over it, renormalised; midpoint rule on nCos x nPhi
    cells."""
    c = (np.arange(nCos) + 0.5) / nCos * 2 - 1
    p = (np.arange(nPhi) + 0.5) / nPhi * 2 * np.pi - np.pi
    C, P = np.meshgrid(c, p, indexing='ij')
    C, P = C.ravel(), P.ravel()
    th = np.arccos(C)
    W = polar.decayDensity(th, P, r, np.full(len(C), pMinus))
    a = np.ones(len(C), bool) if accept is None else accept(C, P)
    s = scores(th[a], P[a], r, free, pMinus)
    w = W[a] / W[a].sum()
    return W[a].sum() / W.sum(), s @ w, (s * w) @ s.T


def fisherQuadrature(r, free=polar.EVEN, accept=None, pMinus=0.5, nCos=400, nPhi=400):
    """Fisher information per event of the decay density at r restricted to accept and renormalised:
    Cov_acc[s] (momentsQuadrature)."""
    _, m, S = momentsQuadrature(r, free, accept, pMinus, nCos, nPhi)
    return S - np.outer(m, m)


def fisherOfSample(s, w, cell=None):
    """Fisher information per event (len(s), len(s)) of the selected sample's decay angles, from the scores s (K, n)
    with weights w: the weighted covariance of s. It is the information of the joint density of (kinematics, angles)
    after the selection, the production kinematics as simulated (the assumption of polar's response), since the
    normalisation of that density is the only other term of its score. With `cell` (n,) integers, the covariance
    within each cell averaged over the cells: the information when the population of the cells is not used."""
    w = np.asarray(w, float)
    if cell is None:
        m = s @ w / w.sum()
        d = s - m[:, None]
        return (d * w) @ d.T / w.sum()
    return sum(w[cell == c].sum() * fisherOfSample(s[:, cell == c], w[cell == c]) for c in np.unique(cell)) / w.sum()


def setInformation(g, theta, phi, w, pMinus, r, free=polar.EVEN, nboot=20, rng=None, response=None):
    """Debiased information at the data yield sum(w) (polar.Information, with its template `noise`) of the estimator
    set g (K, n) for the parameters `free` at r: the steps of polar.projectedPrecision, stopping before
    polar.precisionFromInformation so that the matrix can be stored and inverted by another rule. response: mask of
    the events that give the response (the others the covariance: independent halves); None: all for both."""
    w, pMinus = np.asarray(w, float), np.asarray(pMinus, float)
    A = np.ones(len(w), bool) if response is None else np.asarray(response, bool)
    B = A if response is None else ~A
    resp = polar.responseMatrix(g[:, A], theta[A], phi[A], pMinus[A], r, w[A])
    reps = polar.responseReplicas(g[:, A], theta[A], phi[A], pMinus[A], r, w[A], nboot=nboot, rng=rng)
    cov = polar.dataCov(g[:, B], w[B], w.sum())
    return polar.debiasedInformation(resp, reps, polar.paramsToTheta(r), cov, list(free))


def guard(info, noise, minRatio=3.0):
    """(constrained, ratios): the generalised eigenvalues of (info, noise), ascending, and whether all reach minRatio
    (every direction carries at least minRatio times its template-noise information). A noise matrix that is not
    positive definite counts as unconstrained."""
    info, noise = (np.asarray(x, float) for x in (info, noise))
    info, noise = (info + info.T) / 2, (noise + noise.T) / 2
    try:
        L = np.linalg.cholesky(noise)
    except np.linalg.LinAlgError:
        return False, np.full(len(info), np.nan)
    Li = np.linalg.inv(L)
    lam = np.linalg.eigvalsh(Li @ info @ Li.T)
    return bool(lam.min() >= minRatio), lam
