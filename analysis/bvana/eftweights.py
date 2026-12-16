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


def wtbFormFactors(VL=1.0, VR=0.0, gL=0.0, gR=0.0, mt=172.5, mW=80.399, mb=0.0):
    """Form factors (A0, B0, B1, D1) of t -> W b for a general Wtb vertex, to first order in mb/mt
    (Aguilar-Saavedra and Bernabeu, arXiv:1005.5382, Eq. (5)). The partial widths into W helicity 0, +1, -1 are
    proportional to A0, B0 + (1 - xW^2) B1, B0 - (1 - xW^2) B1; D1 gives the normal polarisation."""
    a, xW, xb = mt / mW, mW / mt, mb / mt
    VL, VR, gL, gR = (complex(z) for z in (VL, VR, gL, gR))
    vv, gg = abs(VL) ** 2 + abs(VR) ** 2, abs(gL) ** 2 + abs(gR) ** 2
    common = (-4 * xb * (VL * VR.conjugate() + gL * gR.conjugate()).real
              - 2 * a * (VL * gR.conjugate() + VR * gL.conjugate()).real * (1 - xW ** 2)
              + 2 * a * xb * (VL * gL.conjugate() + VR * gR.conjugate()).real * (1 + xW ** 2))
    A0 = a ** 2 * vv * (1 - xW ** 2) + gg * (1 - xW ** 2) + common
    B0 = vv * (1 - xW ** 2) + a ** 2 * gg * (1 - xW ** 2) + common
    B1 = (-(abs(VL) ** 2 - abs(VR) ** 2) + a ** 2 * (abs(gL) ** 2 - abs(gR) ** 2)
          + 2 * a * (VL * gR.conjugate() - VR * gL.conjugate()).real
          + 2 * a * xb * (VL * gL.conjugate() - VR * gR.conjugate()).real)
    D1 = (-4 * xb * (VL * VR.conjugate() + gL * gR.conjugate()).imag
          - 2 * a * (VL * gR.conjugate() - VR * gL.conjugate()).imag * (1 - xW ** 2))
    return A0, B0, B1, D1


def wtbHelicityFractions(**couplings):
    """((F0, F+, F-) of the W in t -> W b from wtbFormFactors, the width relative to the SM one at the same masses)."""
    def widths(**kw):
        A0, B0, B1, _ = wtbFormFactors(**kw)
        xW = kw.get('mW', 80.399) / kw.get('mt', 172.5)
        return np.array([A0, B0 + (1 - xW ** 2) * B1, B0 - (1 - xW ** 2) * B1])
    g = widths(**couplings)
    sm = widths(**{k: v for k, v in couplings.items() if k in ('mt', 'mW', 'mb')})
    return g / g.sum(axis=0), g.sum(axis=0) / sm.sum(axis=0)


def ttbarLinear(s, cos, alphas, gluons, chg=0.0, cV=0.0, cA=0.0, mt=172.5, v=246.22):
    """Linear coefficient (per TeV^-2) of the spin-summed LO rate ratio of t tbar production at partonic s (GeV^2)
    and cos of the top against the first incoming parton (the quark in q qbar), from Degrande et al.,
    arXiv:1010.6304, Sec. 3.1: chg is the chromomagnetic coefficient c_hg, and cV, cA are c_Vv +- c'_Vv / 2 and
    c_Aa +- c'_Aa / 2 of the colour-octet four-quark operators (upper sign for up-type quarks; no four-quark term
    for `gluons`)."""
    rho = 4 * mt ** 2 / s
    beta = np.sqrt(np.clip(1 - rho, 0, None))
    t1, t2 = (1 - beta * cos) / 2, (1 + beta * cos) / 2
    gs2 = 4 * np.pi * alphas
    chromo = 4 * np.sqrt(2) * v * mt * chg / np.sqrt(gs2) * 1e-6
    gg = chromo / (rho + t1 ** 2 + t2 ** 2 - rho ** 2 / (4 * t1 * t2))
    G = t1 ** 2 + t2 ** 2 + rho / 2
    qq = (chromo + s * 1e-6 / gs2 * (cV * G + cA * (t2 - t1))) / G
    return np.where(gluons, gg, qq)
