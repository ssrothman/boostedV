"""Per-event dependence of a matrix-element weight on Wilson coefficients, from weights at a few hypotheses.

The weight ratio r(c) = |M(c)|^2 / |M(0)|^2 of an event is a polynomial in a coefficient c, of degree twice the highest
power with which c enters the amplitude. Ratios at as many non-zero values as the degree fix it exactly (r(0) = 1).
"""
import numpy as np


def polynomial(values, ratios):
    """Coefficients a[:, k] of r(c) = sum_k a_k c^k, k = 0 .. len(values), for each event, from the ratios[:, j] at the
    distinct non-zero values[j]; a_0 = 1 by construction."""
    v = np.asarray(values, dtype=float)
    if len(set(v)) != len(v) or np.any(v == 0):
        raise ValueError('values must be distinct and non-zero')
    # r(c) - 1 = c * (a_1 + a_2 c + ...): a square Vandermonde system in the powers 1 .. n
    A = v[:, None] ** np.arange(1, len(v) + 1)[None, :]
    a = np.linalg.solve(A, (np.asarray(ratios, dtype=float) - 1.0).T).T
    return np.concatenate([np.ones((len(a), 1)), a], axis=1)


def evaluate(a, c, order=None):
    """r(c) of each event from the coefficients a[:, k], truncated after c^order if given."""
    k = a.shape[1] if order is None else order + 1
    return (a[:, :k] * c ** np.arange(k)[None, :]).sum(axis=1)


def mixedQuadratic(a1, a2, diagonal):
    """Coefficient of c1*c2 of each event, from the polynomials of c1 alone, of c2 alone and of the scan c1 = c2 = t:
    the t^2 coefficient of the latter is a1_2 + a2_2 + (the mixed term)."""
    return diagonal[:, 2] - a1[:, 2] - a2[:, 2]


def meanAt(sx, sn, c):
    """Mean of an observable in the sample reweighted to the coefficient value c: sx[k] (K, ...) and sn[k] (K,) are the
    sums over events of a_k * x and of a_k (polynomial); the K given orders are the truncation."""
    p = c ** np.arange(len(sn))
    return np.tensordot(p, sx, axes=1) / (p @ sn)


def slopeAtZero(sx, sn):
    """d(meanAt)/dc at c = 0."""
    return (sx[1] - sx[0] * sn[1] / sn[0]) / sn[0]
