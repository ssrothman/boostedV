"""Charge flow of the hadronic W (planning/wp3.md, study D): the estimator sets with charge-weighted (odd)
estimators, the per-charge production state with the fermion labelled, the analysing power of a charge tag, and the
transfer-form response of D2.

Transfer form (D2, top frame, where the labelled state is on the boundary rho_++ ~ 3e-4 and the importance weights of
polar.responseMatrix have a divergent variance): E_r[g | sel] = sum_b I_b(r) A_b gbar_b / sum_b I_b(r) A_b over bins b of
the true cos theta, I_b(r) = the integral of W_r over the bin (all phi), A_b = P(selected | bin) from all events before
the selection, gbar_b the mean estimator of the selected events of the bin. It equals polar's ratio form with the
per-event basis I_b(r_j) / D_b (D_b = the weight of all events of the event's bin) in place of W_rj / W_rGen. Exact
for parameters that change W only through cos theta (rho_00, Delta) when the others stay at the generated state; its
price is the binning (gbar_b and A_b vary within a bin).

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
"""
import numpy as np

import pairBenchmark as pb
from bvana import polar, spin

THETA = list(polar.THETA)


def oddHarmonics(th, ph):
    """The three odd l = 1 harmonics (cos theta, sin theta cos phi, sin theta sin phi)."""
    s = np.sin(th)
    return np.array([np.cos(th), s * np.cos(ph), s * np.sin(ph)])


def truthSet(th, ph):
    """All eight harmonics of the true angles: the even ones of pairBenchmark.harmonics and the odd ones."""
    return np.vstack([pb.harmonics(th, ph), oddHarmonics(th, ph)])


def labelledRho(th, ph, w):
    """Spin params (9,) of the state of fermion-labelled angles (p- = 1)."""
    return spin.extract(th, ph, 1.0, w)[0]


def correlation(x, y, w):
    """Weighted correlation of x and y."""
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def analysingPower(q, th, ph, w):
    """Correlations of the three odd estimators q (3, n) (the cos theta, sin theta cos phi, sin theta sin phi
    analysers) with the odd harmonics of the true angles, the effective number of events sum(w)^2 / sum(w^2) (the
    null spread of a correlation is about 1/sqrt of it), and the sign agreement P(sign q_0 = sign cos theta)."""
    h = oddHarmonics(th, ph)
    agree = float(np.sum(w * (np.sign(q[0]) == np.sign(h[0]))) / w.sum())
    return {'r': [correlation(q[i], h[i], w) for i in range(3)], 'nEff': float(w.sum() ** 2 / (w ** 2).sum()),
            'signAgreement': agree}


def binIntegrals(edges, nCos=40, nPhi=64):
    """(9, nBins): the integral over each cos theta bin (edges) and all phi of W_r (p- = 1) for r = the THETA origin
    and the origin plus each THETA unit step (polar.affineTheta), by the midpoint rule."""
    r0, T = polar.affineTheta()
    phi = (np.arange(nPhi) + 0.5) * 2 * np.pi / nPhi
    out = np.empty((9, len(edges) - 1))
    for b, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
        c = lo + (np.arange(nCos) + 0.5) * (hi - lo) / nCos
        C, P = np.meshgrid(c, phi, indexing='ij')
        th, ph = np.arccos(C).ravel(), P.ravel()
        dA = (hi - lo) / nCos * 2 * np.pi / nPhi
        for j, r in enumerate([r0] + [r0 + T[:, i] for i in range(8)]):
            out[j, b] = polar.decayDensity(th, ph, r, np.ones(len(th))).sum() * dA
    return out


def cosBin(th, edges):
    """Bin index of cos theta in edges (the last edge included)."""
    return np.clip(np.searchsorted(edges, np.cos(th), side='right') - 1, 0, len(edges) - 2)


def transferResponse(g, binSel, wSel, binAll, wAll, I):
    """polar.Response of the transfer form: g (K, nSel) and bins binSel of the selected events with weights wSel;
    binAll, wAll of all events before the selection (the denominators of the acceptance); I = binIntegrals."""
    D = np.bincount(binAll, weights=wAll, minlength=I.shape[1])
    if np.any(D <= 0):
        raise ValueError('transferResponse: %d cos theta bins without events' % np.sum(D <= 0))
    return polar._responseOfBasis(g, I[:, binSel] / D[binSel], wSel)


def transferReplicas(g, binSel, wSel, idSel, binAll, wAll, idAll, I, nboot, rng, nIds):
    """Poisson replicas of transferResponse, one count per LHE id (integers in [0, nIds)) shared by the selected
    events and the denominators."""
    out = []
    for _ in range(nboot):
        c = rng.poisson(1.0, nIds)
        out.append(transferResponse(g, binSel, wSel * c[idSel], binAll, wAll * c[idAll], I))
    return out


def fitFree(x, w, resp, free, t0):
    return polar.fitFixed(*polar.meanAndCov(x, w), resp, free, t0)[0]


def precision(resp, reps, g, w, t0, free, template=True):
    """(sData, sTempl) per 100 fb^-1 of the parameters `free` (the others at t0) for the response and its replicas:
    as polar.projectedPrecision, for any response."""
    cov = polar.dataCov(g, w)
    sData = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t0, cov, free))
    if not template:
        return sData, None
    fits = [polar.fitFixed(resp.mean(t0), cov, r, free, t0, tolerant=True)[0] for r in reps]
    return sData, np.nanstd(fits, axis=0, ddof=1)


def transferShift(g, binN, wN, idN, gv, wV, idV, binAll, wAll, idAll, I, t0, free, nboot, rng, nIds,
                  resampleResponse=True):
    """Shift of the parameters `free` fitted to the means of gv (weights wV) against those of g (wN), both with the
    transfer response of the nominal events, and its uncertainty from Poisson replicas with one count per LHE id
    shared by the two samples and the response (as records.shiftWithError with resampleResponse; False keeps the
    central response in every replica: the event noise alone): (shift, sigma, replicas)."""
    resp = transferResponse(g, binN, wN, binAll, wAll, I)
    central = fitFree(gv, wV, resp, free, t0) - fitFree(g, wN, resp, free, t0)
    reps = []
    for _ in range(nboot):
        c = rng.poisson(1.0, nIds)
        rc = transferResponse(g, binN, wN * c[idN], binAll, wAll * c[idAll], I) if resampleResponse else resp
        reps.append(fitFree(gv, wV * c[idV], rc, free, t0) - fitFree(g, wN * c[idN], rc, free, t0))
    reps = np.array(reps)
    return central, np.std(reps, axis=0, ddof=1), reps


def plantWeights(th, ph, r, param, delta):
    """Per-event weight factors W_r' / W_r of the fermion-labelled angles (p- = 1), r' = r with the THETA parameter
    `param` + delta: an injected truth."""
    r1 = polar.thetaToParams(polar.paramsToTheta(r) + delta * np.eye(8)[THETA.index(param)])
    one = np.ones(len(th))
    return polar.decayDensity(th, ph, r1, one) / polar.decayDensity(th, ph, r, one)
