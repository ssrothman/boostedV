"""Spin-density matrix of a boosted hadronic V from lab-frame one-point correlator (E1C) moments of its jet.

Coordinates of a particle about an axis (helicity frame of bvana.frames: z = axis, x toward the beam on the axis side):
theta (3D angle to the axis), phi (azimuth), z = E / sum E. For a massless two-body decay boosted along the axis, at
leading order in 1/gamma, with the fermion at rest-frame angles (theta*, phi*):
    M1 = sum z theta, M2 = sum z theta^2 = (m/E)^2:        M1^2 / M2 = sin^2 theta*
    sum z theta^2 e^{2i phi} / M2 = e^{2i phi*}
    sum z e^{i phi} = cos theta* e^{i phi*}
    sum Q z^k e^{i phi}, sum Q z^k                        (charge-weighted, q/qbar-odd)
so energy-weighted moments estimate the five l = 2 harmonics (q <-> qbar even) and charge-weighted ones the l = 1
harmonics (odd). Hadronisation, acceptance and detector effects are absorbed into a response matrix (responseMatrix).

Parametrisation of rho used for the fit (THETA): the eight real parameters split by q <-> qbar parity,
    even: rho_00, Re rho_+-, Im rho_+-, Re(rho_+0 - rho_0-), Im(rho_+0 - rho_0-)
    odd:  rho_++ - rho_--, Re(rho_+0 + rho_0-), Im(rho_+0 + rho_0-)
with tr rho = 1 (2610.38688 App. D, Eq. 82, gives the same split for the energy flow and the charge flux).
"""
import numpy as np

from . import spin
from .frames import axisKinematics

THETA = ['rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D', 'Delta', 'Re_S', 'Im_S']
EVEN = THETA[:5]
ODD = THETA[5:]


def thetaToParams(t):
    """spin.PARAMS values (9, ...) from THETA values (8, ...)."""
    zz, rpm, ipm, rD, iD, dl, rS, iS = t
    return np.array([(1 - zz + dl) / 2, zz, (1 - zz - dl) / 2, (rS + rD) / 2, (iS + iD) / 2, rpm, ipm,
                     (rS - rD) / 2, (iS - iD) / 2])


def paramsToTheta(r):
    """THETA values (8, ...) from spin.PARAMS values (9, ...)."""
    pp, zz, mm, rp0, ip0, rpm, ipm, r0m, i0m = r
    return np.array([zz, rpm, ipm, rp0 - r0m, ip0 - i0m, pp - mm, rp0 + r0m, ip0 + i0m])


def affineTheta():
    """(r0, T) with spin params r = r0 + T @ theta."""
    r0 = thetaToParams(np.zeros(8))
    T = np.stack([thetaToParams(np.eye(8)[a]) - r0 for a in range(8)], axis=1)
    return r0, T


def labCoordinates(axisPt, axisEta, axisPhi, px, py, pz):
    """theta, phi of particles about their axis. Axis arrays have one value per particle (broadcast beforehand)."""
    a, x = axisKinematics(axisPt, axisEta, axisPhi)
    y = np.cross(a, x, axis=0)
    p = np.stack([px, py, pz])
    pa, pxx, pyy = np.sum(p * a, axis=0), np.sum(p * x, axis=0), np.sum(p * y, axis=0)
    return np.arctan2(np.hypot(pxx, pyy), pa), np.arctan2(pyy, pxx)


def etaPhiCoordinates(axisEta, axisPhi, eta, phi):
    """Distance and azimuth of particles about their axis in the (eta, phi) plane, oriented as labCoordinates (x toward
    the beam on the axis side, i.e. +delta eta for eta >= 0); at small angles theta = Delta R / cosh(eta_axis)."""
    s = np.where(axisEta < 0, -1.0, 1.0)
    x = s * (eta - axisEta)
    y = -s * ((phi - axisPhi + np.pi) % (2 * np.pi) - np.pi)
    return np.hypot(x, y), np.arctan2(y, x)


def boostedPair(theta, phi, m, pt, eta, vphi):
    """Lab (px, py, pz, E) of the massless fermion and antifermion of a V (mass m, lab pt/eta/phi) whose fermion has
    helicity-frame angles (theta, phi) (frame of bvana.frames.axisKinematics)."""
    a, x = axisKinematics(pt, eta, vphi)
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


ESTIMATORS = ['P2', 'cos2phi', 'sin2phi', 'D_cos', 'D_sin', 'sDcos', 'sDsin']
CHARGE_ESTIMATORS = ['Qz', 'Qdip_cos', 'Qdip_sin', 'sQdip_cos', 'sQdip_sin']
# m^2/E^2 below which a summed four-vector defines no boost: E^2 - p^2 of float32-stored particles carries a
# rounding of about 1e-7 E^2, so m/E above the cut (3.2e-3) is good to 0.4%
M2_OVER_E2_MIN = 1e-5


def massOverE(m2, E):
    """m/E of summed four-vectors from m^2 = E^2 - p^2 and E; NaN where m^2 < M2_OVER_E2_MIN E^2 (a single massless
    particle, or a mass below the rounding of the stored particles): the finite-boost forms of jetEstimators are
    then undefined (NaN) rather than infinite or rounding noise."""
    return np.where(m2 >= M2_OVER_E2_MIN * E ** 2, np.sqrt(np.clip(m2, 0, None)) / E, np.nan)


def jetEstimators(z, theta, phi, charge=None, kappa=1.0, offsets=None, mOverE=None, beta=None):
    """Per-jet estimators from flat particle arrays grouped by `offsets` (length nJets + 1; particle i of jet j has
    offsets[j] <= i < offsets[j+1]); z need not be normalised (it is, per jet). Returns {name: array[nJets]}:
    P2 = 1 - 1.5 M1^2/M2 (estimates P2(cos theta*)), cos2phi/sin2phi (alignment), D = sum z e^{i phi} (cos theta* e^{i
    phi*}), sD = D sqrt(M1^2/M2) (sin theta* cos theta* e^{i phi*}); with charges (units of e): Qz = sum Q z^kappa,
    Qdip = sum Q z^kappa e^{i phi}, sQdip = Qdip sqrt(M1^2/M2).
    With the jet's m/E and beta = p/E (per jet) and z = energies, also the finite-boost forms, exact for a two-body
    decay of massless partons about the V direction at any boost: sin^2 theta* = (sum z sin theta)^2 / (m/E)^2 (s2x,
    P2x) and cos theta* e^{i phi*} = D / beta (Dx, sDx = Dx sqrt(s2x))."""
    if offsets is None:
        offsets = np.array([0, len(z)])
    idx = np.repeat(np.arange(len(offsets) - 1), np.diff(offsets))
    n = len(offsets) - 1
    def s(v):
        if np.iscomplexobj(v):
            return s(v.real) + 1j * s(v.imag)
        return np.bincount(idx, weights=v, minlength=n)

    zn = z / s(z)[idx]
    M1, M2 = s(zn * theta), s(zn * theta ** 2)
    s2 = np.divide(M1 ** 2, M2, out=np.zeros(n), where=M2 > 0)
    Q2 = s(zn * theta ** 2 * np.exp(2j * phi))
    Q2 = np.divide(Q2, M2, out=np.zeros(n, complex), where=M2 > 0)
    D = s(zn * np.exp(1j * phi))
    sD = D * np.sqrt(s2)
    out = {'P2': 1 - 1.5 * s2, 'cos2phi': Q2.real, 'sin2phi': Q2.imag, 'D_cos': D.real, 'D_sin': D.imag,
           'sDcos': sD.real, 'sDsin': sD.imag, 'M2': M2, 's2': s2}
    if mOverE is not None:
        s2x = s(zn * np.sin(theta)) ** 2 / mOverE ** 2
        Dx = D / beta
        sDx = Dx * np.sqrt(s2x)
        out.update({'s2x': s2x, 'P2x': 1 - 1.5 * s2x, 'Dx_cos': Dx.real, 'Dx_sin': Dx.imag, 'sDx_cos': sDx.real,
                    'sDx_sin': sDx.imag})
    if charge is not None:
        w = charge * zn ** kappa
        Qd = s(w * np.exp(1j * phi))
        sQd = Qd * np.sqrt(s2)
        out.update({'Qz': s(w), 'Qdip_cos': Qd.real, 'Qdip_sin': Qd.imag, 'sQdip_cos': sQd.real,
                    'sQdip_sin': sQd.imag})
    return out


U_EDGES = (0.0, 0.5, 0.8, 1.0, 1.1, 1.25, 1.5, 2.0, 3.0, np.inf)


def pairEstimators(z, theta, phi, scale, n=1.0, charge=None, offsets=None, edges=U_EDGES):
    """Two-point estimators with energy power n from flat particle arrays grouped by `offsets` (as jetEstimators).
    A particle sits at r = sin(theta) e^{i phi} in the plane transverse to the axis; an ordered pair has weight
    w = (z_i z_j)^n, separation d = |r_i - r_j|, azimuth arg(r_i - r_j) and scaled separation u = d * scale
    (`scale` per jet: E_jet / (2 m)). Returns {name: array[nJets, ...]}: E2C, A = the sums of w and of
    w e^{2i phi_ij} in the bins of u given by `edges`, E2C with the self-pairs z_i^(2n) in the first bin (without
    them it is not collinear safe at n = 1); S1, S2 = sums of w d, w d^2 and A2 = sum of w d^2 e^{2i phi_ij}
    (for n = 1 and two bodies 2 S1^2 / S2 = 1 - beta^2 cos^2 theta* and A2 / S2 = e^{2i phi*}); D = 2 sum
    z_i^(n+1) z_j^n d e^{i phi_ij} / S1 (collinear unsafe; two bodies: beta cos theta* e^{i phi*}); with charges
    Qdip = sum (Q_i - Q_j) w d e^{i phi_ij} / S1. Memory grows with the sum of squared multiplicities."""
    if offsets is None:
        offsets = np.array([0, len(z)])
    offsets = np.asarray(offsets)
    cnt = np.diff(offsets)
    nJ = len(cnt)
    jet = np.repeat(np.arange(nJ), cnt)
    zn = z / np.bincount(jet, weights=z, minlength=nJ)[jet]
    r = np.sin(theta) * np.exp(1j * phi)
    i = np.repeat(np.arange(len(z)), cnt[jet])
    first = np.repeat(offsets[:-1][jet], cnt[jet])
    j = first + np.arange(len(i)) - np.repeat(np.cumsum(cnt[jet]) - cnt[jet], cnt[jet])
    pj = jet[i]
    d = r[i] - r[j]
    dist = np.abs(d)
    w = (zn[i] * zn[j]) ** n
    ph2 = np.divide(d * d, dist ** 2, out=np.zeros(len(d), complex), where=dist > 0)
    nb = len(edges) - 1
    b = np.clip(np.searchsorted(edges, dist * np.asarray(scale)[pj], side='right') - 1, 0, nb - 1)
    def s(v, index=pj, size=nJ):
        if np.iscomplexobj(v):
            return s(v.real, index, size) + 1j * s(v.imag, index, size)
        return np.bincount(index, weights=v, minlength=size)

    flat = pj * nb + b
    S1 = s(w * dist)
    out = {'E2C': s(w, flat, nJ * nb).reshape(nJ, nb), 'A': s(w * ph2, flat, nJ * nb).reshape(nJ, nb),
           'S1': S1, 'S2': s(w * dist ** 2), 'A2': s(w * d * d)}
    safe = np.where(S1 > 0, S1, 1.0)
    out['D'] = 2 * s(w * zn[i] * d) / safe
    if charge is not None:
        out['Qdip'] = s((charge[i] - charge[j]) * w * d) / safe
    return out


def subjetCharge(E, charge, offsets, kappa=0.5):
    """Jet charge sum Q_i (E_i / sum E)^kappa of each group of particles given by `offsets`."""
    idx = np.repeat(np.arange(len(offsets) - 1), np.diff(offsets))
    tot = np.bincount(idx, weights=E, minlength=len(offsets) - 1)
    return np.bincount(idx, weights=charge * (E / tot[idx]) ** kappa, minlength=len(offsets) - 1)


def subjetEstimators(pa, pb, qa=None, qb=None):
    """Declustering estimators from two subjets with four-momenta pa, pb ((E, px, py, pz), shape (4, n)): the decay
    angles (theta, phi) of a in the rest frame of pa + pb, in the helicity frame of the pair. Returns {name:
    array[n]}: P2, cos2phi/sin2phi = sin^2 theta e^{2i phi}, D = cos theta e^{i phi}, sD = sin theta cos theta
    e^{i phi}, all unchanged under a <-> b; with the subjet charges qa, qb, for the subjet of larger charge (the
    fermion of a W of either sign), Qcos = cos theta and Qdip = sin theta e^{i phi}, which flip with the charges."""
    theta, phi = spin.helicityAnglesP4(pa + pb, pa)
    c, s, e = np.cos(theta), np.sin(theta), np.exp(1j * phi)
    A, D, sD = s ** 2 * e ** 2, c * e, s * c * e
    out = {'P2': 1.5 * c ** 2 - 0.5, 'cos2phi': A.real, 'sin2phi': A.imag, 'D_cos': D.real, 'D_sin': D.imag,
           'sDcos': sD.real, 'sDsin': sD.imag}
    if qa is not None:
        sign = np.where(qa >= qb, 1.0, -1.0)
        Qd = sign * s * e
        out.update({'Qcos': sign * c, 'Qdip_cos': Qd.real, 'Qdip_sin': Qd.imag})
    return out


def decayDensity(theta, phi, r, pMinus):
    """Decay distribution W(theta, phi) of the fermion for spin params r (9,) with per-event pMinus."""
    return spin.decayDistribution(theta, phi, spin.rhoMatrix(r), pMinus)


class Response:
    """Mean of the estimators over selected events for rho given by THETA values t:
    E_rho[g | selected] = (c + R t) / (1 + a.t), a = relative change of the selected yield (acceptance) per parameter.
    The ratio form is exact when the selection depends on the decay angles."""

    def __init__(self, c, R, a):
        self.c, self.R, self.a = c, R, a

    def mean(self, t):
        return (self.c + self.R @ t) / (1 + self.a @ t)

    def jacobian(self, t):
        """d mean / d t at t (K, 8)."""
        return (self.R - np.outer(self.mean(t), self.a)) / (1 + self.a @ t)


def responseMatrix(g, theta, phi, pMinus, rGen, weights=None):
    """Response (c, R, a) from simulated selected events.

    g: (K, n) per-event estimators; theta, phi: true fermion angles; pMinus: per-event P(fermion helicity -1);
    rGen: spin params (9,) of the decay distribution the selected events were generated with, i.e. the production rho
    before any selection that depends on the decay (not the apparent rho of the selected events). Each event is
    reweighted by W_rho(Omega)/W_rGen(Omega): exact for the conditional mean of g and for the selection probability
    given the decay angles, as simulated (production kinematics given the angles are taken from the simulation).
    rGen must be a physical state whose density is bounded away from zero over the events: where it vanishes (the W
    in the top rest frame, rho_++ = 0) the weights have a divergent variance, which bootstrap replicas underestimate.
    A non-positive density is an error."""
    w = np.ones(len(theta)) if weights is None else np.asarray(weights, dtype=float)
    return _responseOfBasis(g, _densityBasis(theta, phi, pMinus, rGen), w)


def _densityBasis(theta, phi, pMinus, rGen):
    """(9, n) per-event density ratios W_r / W_rGen for r = the THETA origin and the origin plus each THETA unit
    step: what responseMatrix needs of the angles, independent of the event weights."""
    W0 = decayDensity(theta, phi, rGen, pMinus)
    if not np.all(W0 > 0):          # also catches nan
        raise ValueError('responseMatrix: the density of rGen is not positive for %d of %d events'
                         % (np.sum(~(W0 > 0)), len(W0)))
    r0, T = affineTheta()
    return np.array([decayDensity(theta, phi, r, pMinus) / W0 for r in [r0] + [r0 + T[:, i] for i in range(8)]])


def _responseOfBasis(g, basis, w):
    N = basis @ w
    G = (g * w) @ basis.T
    return Response(G[:, 0] / N[0], (G[:, 1:] - G[:, :1]) / N[0], (N[1:] - N[0]) / N[0])


def meanAndCov(g, weights=None):
    """Weighted mean (K,) of per-event estimators g (K, n) and the covariance of that mean (K, K)."""
    w = np.ones(g.shape[1]) if weights is None else np.asarray(weights, dtype=float)
    sw = w.sum()
    m = (g * w).sum(axis=1) / sw
    d = g - m[:, None]
    return m, (d * w ** 2) @ d.T / sw ** 2


def fitTheta(gbar, cov, resp, free, fixed=None, maxIter=100, tol=1e-6):
    """Fit of the THETA parameters named in `free` to the measured means gbar (covariance cov); the others are fixed to
    `fixed` ({name: value}, default 0). Least squares of the ratio model resp.mean(t) = (c + R t) / (1 + a.t), by
    Gauss-Newton with step halving, started from the linearised solution of gbar (1 + a.t) = c + R t. The linearised
    solution alone is biased when a != 0: the noise of gbar enters its design matrix, and the bias grows with the number
    of observables. Converged when every step is below tol standard deviations of its parameter.
    Returns (values (len(free),), covariance at the solution)."""
    fixed = fixed or {}
    iFree = [THETA.index(p) for p in free]
    iFix = [i for i in range(8) if i not in iFree]
    t = np.zeros(8)
    t[iFix] = [fixed.get(THETA[i], 0.0) for i in iFix]
    Ci = np.linalg.inv(cov)
    M = resp.R - np.outer(gbar, resp.a)
    y = gbar - resp.c - (M[:, iFix] @ t[iFix] if iFix else 0)
    A = M[:, iFree]
    t[iFree] = np.linalg.solve(A.T @ Ci @ A, A.T @ Ci @ y)

    def chi2(x):
        r = gbar - resp.mean(x)
        return r @ Ci @ r

    c2 = chi2(t)
    for _ in range(maxIter):
        J = resp.jacobian(t)[:, iFree]
        H = J.T @ Ci @ J
        step = np.linalg.solve(H, J.T @ Ci @ (gbar - resp.mean(t)))
        for _ in range(40):                    # halve until chi2 does not increase
            trial = t.copy()
            trial[iFree] += step
            c2t = chi2(trial)
            if c2t <= c2 * (1 + 1e-12):
                break
            step /= 2
        t, c2 = trial, c2t
        if np.all(np.abs(step) <= tol * np.sqrt(np.diag(np.linalg.inv(H)))):
            break
    else:
        raise RuntimeError('fitTheta: Gauss-Newton did not converge in %d iterations' % maxIter)
    J = resp.jacobian(t)[:, iFree]
    return t[iFree].copy(), np.linalg.inv(J.T @ Ci @ J)


def responseReplicas(g, theta, phi, pMinus, rGen, weights=None, nboot=20, rng=None):
    """Poisson-bootstrap replicas of responseMatrix: the statistical spread of a response estimated from a finite
    simulated sample."""
    rng = np.random.default_rng() if rng is None else rng
    w = np.ones(len(theta)) if weights is None else np.asarray(weights, dtype=float)
    basis = _densityBasis(theta, phi, pMinus, rGen)
    return [_responseOfBasis(g, basis, w * rng.poisson(1.0, len(w))) for _ in range(nboot)]


def debiasedInformation(resp, replicas, t, cov, free):
    """Fisher information J^T C^-1 J of the parameters `free` (C = cov of the estimator means at the data yield), with
    the bias from the noise of an estimated Jacobian removed: E[Jhat^T C^-1 Jhat] = J^T C^-1 J + E[dJ^T C^-1 dJ], the
    second term from the replica spread. Without the correction, estimators that carry no information about a
    parameter still give it a finite precision, of the size of the template noise."""
    idx = [THETA.index(p) for p in free]
    return fisherDebiased(resp.jacobian(t)[:, idx], [r.jacobian(t)[:, idx] for r in replicas], cov)


def fisherDebiased(J, replicas, cov):
    """J^T C^-1 J minus the replica estimate of E[dJ^T C^-1 dJ] (J: (K, P) estimated Jacobian, replicas: its bootstrap
    replicas, cov: (K, K) covariance of the means at the data yield)."""
    Ci = np.linalg.inv(cov)
    Js = np.asarray(replicas)
    dJ = Js - Js.mean(axis=0)
    noise = np.einsum('rka,kl,rlb->ab', dJ, Ci, dJ) / (len(Js) - 1)
    return Information(J.T @ Ci @ J - noise, noise)


class Information(np.ndarray):
    """A debiased information matrix that carries the template-noise information it was corrected for (`noise`), the
    scale below which its directions are not distinguishable from noise (used by precisionFromInformation)."""

    def __new__(cls, info, noise):
        obj = np.asarray(info, dtype=float).view(cls)
        obj.noise = np.asarray(noise, dtype=float)
        return obj

    def __array_finalize__(self, obj):
        self.noise = getattr(obj, 'noise', None)


def precisionFromInformation(info):
    """Standard deviations from an information matrix that may have unconstrained directions. A direction counts as
    constrained only if its information exceeds the template-noise information it was corrected for (info.noise of a
    debiased Information; zero for a plain matrix), i.e. if v^T (info - noise) v > 0. While the unconstrained directions
    carry more than 1% of some parameter's weight, the parameter with the largest such weight is declared unconstrained
    (inf) and removed; the others are computed from info restricted to the remaining parameters, i.e. with the
    unconstrained ones fixed (the caller must say so)."""
    noise = getattr(info, 'noise', None)
    info = np.asarray(info, dtype=float)
    info = (info + info.T) / 2
    crit = info if noise is None else info - (noise + noise.T) / 2
    keep = np.arange(len(info))
    while len(keep):
        lam, V = np.linalg.eigh(crit[np.ix_(keep, keep)])
        weight = (V[:, lam <= 0] ** 2).sum(axis=1)
        if not (weight > 0.01).any():
            out = np.full(len(info), np.inf)
            out[keep] = np.sqrt(np.diag(np.linalg.inv(info[np.ix_(keep, keep)])))
            return out
        # one at a time: a well-measured parameter coupled to an unconstrained one also has weight on its direction
        keep = np.delete(keep, np.argmax(weight))
    return np.full(len(info), np.inf)


def projectedCov(resp, t, cov, free):
    """Covariance of the THETA parameters `free` for estimator means with covariance cov, at the true values t (8,)."""
    J = resp.jacobian(t)[:, [THETA.index(p) for p in free]]
    return np.linalg.inv(J.T @ np.linalg.inv(cov) @ J)


def dataCov(g, weights=None, nData=None):
    """Covariance (K, K) of the estimator means expected in data: the weighted per-event covariance of g (K, n) divided
    by the data yield nData (default: the sum of the weights, i.e. weights normalised to the luminosity). Not
    meanAndCov, which is the statistical covariance of the simulated sample's own mean."""
    w = np.ones(g.shape[1]) if weights is None else np.asarray(weights, dtype=float)
    d = g - np.average(g, axis=1, weights=w)[:, None]
    return (d * w) @ d.T / w.sum() / (w.sum() if nData is None else nData)


def fitFixed(gbar, cov, resp, free, t0, tolerant=False):
    """fitTheta of the parameters `free` with every other parameter fixed to its value in t0 (8,). tolerant: a fit
    that does not converge returns NaN values and covariance instead of raising."""
    fixed = {p: t0[THETA.index(p)] for p in THETA if p not in free}
    try:
        return fitTheta(gbar, cov, resp, list(free), fixed)
    except RuntimeError:
        if not tolerant:
            raise
        return np.full(len(free), np.nan), np.full((len(free), len(free)), np.nan)


def projectedPrecision(g, theta, phi, weights, rGen, free=EVEN, pMinus=None, response=None, nboot=30, rng=None,
                       nData=None, template=False):
    """Expected precision of the parameters `free` (the others fixed) at the truth rGen, for selected simulated events
    with estimators g (K, n), true angles and weights normalised to the luminosity.

    response: boolean mask (n,) of the events that give the response and its replicas, the others giving the covariance
    of the means (independent halves); None uses every event for both. nData: data yield of the covariance (default:
    the sum of all weights). Returns (sData, sTempl, resp, replicas): sData from the debiased information (inf where the
    estimators do not constrain a parameter); sTempl, if `template`, the spread over the replica responses of the fits
    of the expected means with the unconstrained parameters fixed (the statistical uncertainty of the templates), else
    None. The total is their sum in quadrature."""
    w = np.asarray(weights, dtype=float)
    pm = np.ones(len(w)) if pMinus is None else np.asarray(pMinus, dtype=float)
    A = np.ones(len(w), bool) if response is None else np.asarray(response, bool)
    B = A if response is None else ~A
    free = list(free)
    t0 = paramsToTheta(rGen)
    resp = responseMatrix(g[:, A], theta[A], phi[A], pm[A], rGen, w[A])
    reps = responseReplicas(g[:, A], theta[A], phi[A], pm[A], rGen, w[A], nboot=nboot, rng=rng)
    cov = dataCov(g[:, B], w[B], w.sum() if nData is None else nData)
    sData = precisionFromInformation(debiasedInformation(resp, reps, t0, cov, free))
    if not template:
        return sData, None, resp, reps
    con = [p for p, s in zip(free, sData) if np.isfinite(s)]
    sTempl = np.full(len(free), np.inf)
    if con:
        fits = [fitFixed(resp.mean(t0), cov, r, con, t0)[0] for r in reps]
        sTempl[[free.index(p) for p in con]] = np.std(fits, axis=0, ddof=1)
    return sData, sTempl, resp, reps
