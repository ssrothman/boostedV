"""Confidence and credible intervals for the spin-density-matrix parameters (polar.THETA) within the physical region.

A density matrix is Hermitian, of unit trace and positive semidefinite (PSD); PSD implies |rho_ij| <= 1 and
|rho_ij|^2 <= rho_ii rho_jj. The fits here are restricted to that set, which is parametrised as rho = L L^H / tr(L L^H)
with L lower triangular (Cholesky; every PSD matrix has one). A flat prior in THETA is flat in the matrix elements
(the Hilbert-Schmidt measure on density matrices).

Likelihood: Gaussian in the estimator means, chi2(t) = (gbar - mu(t))^T C^-1 (gbar - mu(t)) with mu = polar.Response
.mean; C is the covariance of the means at the data yield, plus the template covariance (templateCovariance) when the
response is estimated from a finite simulated sample.
- Frequentist: profile likelihood ratio q(v) = min_{t_poi = v} chi2 - min chi2, both in the physical region, with a
  Neyman construction (critical values from toys at each tested value, Feldman-Cousins ordering by q); toys may use
  response replicas so that the template noise enters the critical values (neymanInterval, profileToys).
- Bayesian: Metropolis sampling of exp(-chi2/2) times a flat prior on the physical region (posteriorSample).
"""
import collections

import numpy as np
from scipy import optimize

from . import polar, spin

_r0, _T = polar.affineTheta()


def rhoOfTheta(t):
    """3x3 density matrix (basis +, 0, -) of THETA values t (8,)."""
    return spin.rhoMatrix(polar.thetaToParams(np.asarray(t, dtype=float)))


def thetaOfRho(rho):
    """THETA values (8,) of a 3x3 Hermitian matrix of unit trace."""
    r = [rho[0, 0].real, rho[1, 1].real, rho[2, 2].real, rho[0, 1].real, rho[0, 1].imag, rho[0, 2].real,
         rho[0, 2].imag, rho[1, 2].real, rho[1, 2].imag]
    return polar.paramsToTheta(np.array(r))


def minEigenvalue(t):
    return np.linalg.eigvalsh(rhoOfTheta(t))[0]


def isPhysical(t, tol=1e-9):
    return minEigenvalue(t) >= -tol


def _cholRho(x):
    L = np.array([[x[0], 0, 0], [x[3] + 1j * x[4], x[1], 0], [x[5] + 1j * x[6], x[7] + 1j * x[8], x[2]]])
    m = L @ L.conj().T
    return m / np.trace(m).real


def thetaOfCholesky(x):
    """THETA values of rho = L L^H / tr for the nine real Cholesky parameters x (always physical)."""
    return thetaOfRho(_cholRho(x))


def _rvec(m):
    return np.array([m[0, 0].real, m[1, 1].real, m[2, 2].real, m[0, 1].real, m[0, 1].imag, m[0, 2].real,
                     m[0, 2].imag, m[1, 2].real, m[1, 2].imag])


# d L / d x_k of the Cholesky factor of _cholRho, and the linear part of the map from the nine real numbers of a
# Hermitian matrix (as in thetaOfRho) to THETA
_DL = []
for _i, _j, _v in ((0, 0, 1), (1, 1, 1), (2, 2, 1), (1, 0, 1), (1, 0, 1j), (2, 0, 1), (2, 0, 1j), (2, 1, 1), (2, 1, 1j)):
    _e = np.zeros((3, 3), dtype=complex)
    _e[_i, _j] = _v
    _DL.append(_e)
_P = np.array([polar.paramsToTheta(e) - polar.paramsToTheta(np.zeros(9)) for e in np.eye(9)]).T


def choleskyJacobian(x):
    """d thetaOfCholesky / d x (8, 9)."""
    L = np.array([[x[0], 0, 0], [x[3] + 1j * x[4], x[1], 0], [x[5] + 1j * x[6], x[7] + 1j * x[8], x[2]]])
    m = L @ L.conj().T
    s = np.trace(m).real
    rho = m / s
    out = np.empty((8, 9))
    for k, e in enumerate(_DL):
        dm = e @ L.conj().T
        out[:, k] = _P @ _rvec((dm + dm.conj().T - 2 * x[k] * rho) / s)
    return out


def choleskyOfTheta(t, eps=1e-6):
    """Cholesky parameters of the physical matrix closest to rho(t) (eigenvalues clipped at eps, renormalised)."""
    lam, V = np.linalg.eigh(rhoOfTheta(t))
    lam = np.clip(lam, eps, None)
    m = (V * lam) @ V.conj().T
    L = np.linalg.cholesky(m / lam.sum())
    return np.array([L[0, 0].real, L[1, 1].real, L[2, 2].real, L[1, 0].real, L[1, 0].imag, L[2, 0].real,
                     L[2, 0].imag, L[2, 1].real, L[2, 1].imag])


def templateCovariance(g, theta, phi, pMinus, rGen, t, weights=None):
    """Covariance (K, K) of the response mean mu(t) estimated from the simulated events (delta method for the
    weighted mean sum w(t) g / sum w(t), with w(t) the decay reweighting of polar.responseMatrix)."""
    w = np.ones(len(theta)) if weights is None else np.asarray(weights, dtype=float)
    wt = w * polar.decayDensity(theta, phi, polar.thetaToParams(np.asarray(t, dtype=float)), pMinus) / \
        polar.decayDensity(theta, phi, rGen, pMinus)
    sw = wt.sum()
    mu = (g * wt).sum(axis=1) / sw
    d = g - mu[:, None]
    return (d * wt ** 2) @ d.T / sw ** 2


AGREE = 1e-6     # chi2 difference below which two starts of Model.fitSLSQP count as the same minimum
MU_END = 1e-10   # last barrier weight of Model.fit relative to max(1, chi2): chi2 is within 3 times it of the minimum
# fit diagnostics of the process, for the job output: 'barrier' fits and 'slsqp' runs, of each the 'notConverged'
# ones (barrierNotConverged, notConverged), 'noInterior' (fits handed to SLSQP because the fixed values leave no
# strictly physical point), and 'constrainedBelowGlobal' (profileQ: a fit with the poi fixed ended below the global)
STATS = collections.Counter()
# rho is affine in THETA: rho(t) = _M0 + sum_i t_i _B[i]
_M0 = rhoOfTheta(np.zeros(8))
_B = np.array([rhoOfTheta(e) - _M0 for e in np.eye(8)])


def _logdet(M, D):
    """-log det M with its gradient and Hessian along the Hermitian directions D (k, 3, 3); None unless M > 0."""
    try:
        L = np.linalg.cholesky(M)
    except np.linalg.LinAlgError:
        return None
    P = np.linalg.inv(M) @ D
    return (-2 * np.sum(np.log(np.diag(L).real)), -np.trace(P, axis1=1, axis2=2).real,
            np.einsum('iab,jba->ij', P, P).real)


def _newton(value, x, maxIter, done):
    """Damped Newton minimisation: value(x) -> (F, gradient, Hessian) or None outside the domain. Stops when
    done(x, decrement) or after maxIter steps; returns (x, converged)."""
    cur = value(x)
    for _ in range(maxIter):
        F, g, H = cur
        try:
            d = -np.linalg.solve(H + 1e-14 * np.trace(H) / len(g) * np.eye(len(g)), g)
        except np.linalg.LinAlgError:
            return x, False
        dec = -g @ d
        if done(x, dec):
            return x, True
        alpha = 1.0
        while alpha > 1e-12:
            new = value(x + alpha * d)
            if new is not None and new[0] <= F - 1e-4 * alpha * dec:
                break
            alpha /= 2
        else:
            return x, dec < 1e-8
        x, cur = x + alpha * d, new
    return x, False


def interiorPoint(t, free):
    """A strictly physical point (rho > 0) reached from t by moving the THETA indices `free` only: (t, margin) with
    margin the smallest eigenvalue, or None if the smallest eigenvalue cannot be made positive (above 1e-9).
    Phase one of the barrier method: minimise s subject to rho + s > 0."""
    D = np.concatenate([_B[free], np.eye(3)[None]])
    x = np.append(np.asarray(t, dtype=float)[free], 1.0 - min(minEigenvalue(t), 0.0))
    base = _M0 + np.tensordot(np.delete(t, free), np.delete(_B, free, axis=0), axes=1)

    def at(x):
        out = np.array(t, dtype=float)
        out[free] = x[:-1]
        return out

    for tau in 10.0 ** np.arange(0, 11):
        def value(x):
            r = _logdet(base + np.tensordot(x[:-1], _B[free], axes=1) + x[-1] * np.eye(3), D)
            if r is None:
                return None
            g = r[1].copy()
            g[-1] += tau
            return tau * x[-1] + r[0], g, r[2]
        x, _ = _newton(value, x, 60, lambda x, dec: dec < 1e-6)
        if x[-1] < -1e-3 or (tau >= 1e4 and x[-1] < -3 / tau):
            break
    margin = minEigenvalue(at(x))
    return (at(x), margin) if margin > 1e-9 else None


class Model:
    """chi2 of estimator means against a response (polar.Response) with covariance cov, and its minimisation in the
    physical region."""

    analytic = True     # analytic gradients in fitSLSQP (False: finite differences, for comparison)

    def __init__(self, resp, cov):
        self.resp, self.Ci = resp, np.linalg.inv(cov)
        self.cov = cov

    def chi2(self, t, gbar):
        r = gbar - self.resp.mean(t)
        return float(r @ self.Ci @ r)

    def fit(self, gbar, fixed=None, starts=(), thorough=False):
        """Minimum of chi2 over physical t with fixed {THETA name: value}: (t (8,), chi2). The unconstrained
        Gauss-Newton solution (polar.fitTheta) is used when physical. Otherwise the minimum lies on the boundary of
        the physical region and is found by a barrier method in the free THETA, in which rho is affine: chi2 - mu
        log det rho is minimised by damped Gauss-Newton steps for mu decreasing by factors of ten to MU_END max(1,
        chi2), from a strictly physical point (interiorPoint). The fixed values hold exactly. Without an acceptance
        term the problem is convex and the result is the minimum within 3 mu; with one (a ratio model) it is a
        local minimum reached along the central path. `starts` are not needed and ignored. If the fixed values leave
        no strictly physical point (a value at the end of its range), fitSLSQP is used; with `thorough`, or when the
        barrier steps did not converge, the lower of the two."""
        fixed = fixed or {}
        free = [i for i, p in enumerate(polar.THETA) if p not in fixed]
        t0 = np.array([fixed.get(p, 0.0) for p in polar.THETA])
        try:
            vals, _ = polar.fitTheta(gbar, self.cov, self.resp, [polar.THETA[i] for i in free], fixed)
            tu = t0.copy()
            tu[free] = vals
            if isPhysical(tu):
                return tu, self.chi2(tu, gbar)
        except (RuntimeError, np.linalg.LinAlgError):
            pass
        start = interiorPoint(t0, free)
        if start is None:
            STATS['noInterior'] += 1
            return self.fitSLSQP(gbar, fixed, starts, thorough)
        t = start[0]
        Bf = _B[free]
        base = _M0 + np.tensordot(np.delete(t0, free), np.delete(_B, free, axis=0), axes=1)
        STATS['barrier'] += 1
        # a step may shrink the smallest eigenvalue by at most a factor 20: a full step from far away would otherwise
        # land on the boundary, where the barrier Hessian leaves no way back
        mu, ok, floor = max(1.0, self.chi2(t, gbar)), True, [0.0]

        def done(x, dec):
            floor[0] = 0.05 * np.linalg.eigvalsh(base + np.tensordot(x, Bf, axes=1))[0]
            return dec < 1e-3 * mu

        while True:
            def value(x):
                tt = t.copy()
                tt[free] = x
                M = base + np.tensordot(x, Bf, axes=1)
                if 1 + self.resp.a @ tt <= 0 or np.linalg.eigvalsh(M)[0] < floor[0]:
                    return None
                r = _logdet(M, Bf)
                if r is None:
                    return None
                res = gbar - self.resp.mean(tt)
                J = self.resp.jacobian(tt)[:, free]
                CJ = self.Ci @ J
                return res @ self.Ci @ res + mu * r[0], -2 * CJ.T @ res + mu * r[1], 2 * J.T @ CJ + mu * r[2]
            floor[0] = 0.0
            x, ok = _newton(value, t[free], 100, done)
            t[free] = x
            end = MU_END * max(1.0, self.chi2(t, gbar))
            if mu <= end:
                break
            mu = max(mu / 10, end)
        STATS['barrierNotConverged'] += not ok
        best = (t, self.chi2(t, gbar))
        if thorough or not ok:
            try:
                other = self.fitSLSQP(gbar, fixed, starts, True)
                best = min(best, other, key=lambda f: f[1])
            except RuntimeError:
                pass
        return best

    def fitSLSQP(self, gbar, fixed=None, starts=(), thorough=False):
        """The same minimum by SLSQP over Cholesky parameters (rho = L L^H / tr), an independent method kept for the
        fixed values without a strictly physical point and as a cross-check: slower, and on the boundary, where the
        parametrisation is singular, often short of the minimum by 1e-3 to 1e-2 in chi2. The unconstrained
        Gauss-Newton solution (polar.fitTheta) is used when physical; otherwise SLSQP with the
        trace and the fixed values as equality constraints, from several starts: the projected unconstrained solution,
        the unpolarised matrix and `starts`; with one fixed parameter, starts on the constraint (feasibleStart) are
        added when fewer than two of the former end on the constraint at the same chi2 (within AGREE), or always if
        `thorough`. Agreement of two starts is a heuristic: with an acceptance term the model is a ratio and the
        problem is not convex."""
        fixed = fixed or {}
        free = [p for p in polar.THETA if p not in fixed]
        t0 = np.array([fixed.get(p, 0.0) for p in polar.THETA])
        try:
            vals, _ = polar.fitTheta(gbar, self.cov, self.resp, free, fixed)
            t0[[polar.THETA.index(p) for p in free]] = vals
            if isPhysical(t0):
                return t0, self.chi2(t0, gbar)
        except (RuntimeError, np.linalg.LinAlgError):
            pass
        idx = [polar.THETA.index(p) for p in fixed]
        target = np.array([fixed[p] for p in fixed])
        cons = [{'type': 'eq', 'fun': lambda x: np.array([np.sum(x ** 2) - 1.0]), 'jac': lambda x: 2 * x[None, :]}]
        if idx:
            cons.append({'type': 'eq', 'fun': lambda x: thetaOfCholesky(x)[idx] - target,
                         'jac': lambda x: choleskyJacobian(x)[idx]})

        def gradient(x):
            t = thetaOfCholesky(x)
            return -2 * choleskyJacobian(x).T @ (self.resp.jacobian(t).T @ (self.Ci @ (gbar - self.resp.mean(t))))
        best = (None, np.inf)
        guesses = [t0, np.array([fixed.get(p, v) for p, v in zip(polar.THETA, polar.paramsToTheta(_r0))])]
        guesses += [np.asarray(s, dtype=float) for s in starts]

        def run(guesses):
            found = []
            for g0 in guesses:
                x0 = choleskyOfTheta(g0)
                x0 /= np.sqrt(np.sum(x0 ** 2))
                res = optimize.minimize(lambda x: self.chi2(thetaOfCholesky(x), gbar), x0, method='SLSQP',
                                        jac=gradient if self.analytic else None,
                                        constraints=cons if self.analytic else [{k: c[k] for k in ('type', 'fun')}
                                                                                for c in cons],
                                        options={'maxiter': 500, 'ftol': 1e-10})
                STATS['slsqp'] += 1
                STATS['notConverged'] += not res.success
                t = thetaOfCholesky(res.x)
                if not (idx and np.max(np.abs(t[idx] - target)) > 1e-4):
                    found.append((t, self.chi2(t, gbar)))
            return sorted(found, key=lambda f: f[1])

        found = run(guesses)
        if len(idx) == 1 and (thorough or len(found) < 2 or found[1][1] - found[0][1] > AGREE):
            # starts that satisfy the constraint: blends of guesses with extreme states
            rng = np.random.default_rng(0)
            seeds = [t0, guesses[1]] + [thetaOfCholesky(rng.normal(size=9)) for _ in range(4)]
            extra = [feasibleStart(polar.THETA[idx[0]], target[0], x, (alpha,)) for x in seeds for alpha in (0.5, 0.2, 0.0)]
            found = sorted(found + run([g for g in extra if g is not None]), key=lambda f: f[1])
        if found:
            best = found[0]
        if best[0] is None:
            raise RuntimeError('Model.fitSLSQP: no physical solution with %s' % fixed)
        return best

    def profileQ(self, gbar, poi, values, fixed=None):
        """q(v) = min chi2 (poi = v) - min chi2, both physical and with the parameters in `fixed` held, for each v in
        values; and the global best fit t. The minimum is the lowest chi2 found, the fits at fixed values included
        (one of them below the global fit is a failure of that fit, counted in STATS)."""
        fixed = fixed or {}
        tBest, c2 = self.fit(gbar, fixed)
        q = np.full(len(values), np.nan)
        for k, v in enumerate(values):
            try:
                q[k] = self.fit(gbar, dict(fixed, **{poi: v}), starts=[tBest])[1] - c2
            except RuntimeError:            # no converged physical fit at this value: left untested (nan)
                pass
        low = np.nanmin(q) if np.isfinite(q).any() else 0.0
        if low < -AGREE:
            STATS['constrainedBelowGlobal'] += 1
        return q - min(low, 0.0), tBest


def _hermitianBasis():
    """Orthonormal basis of 3x3 Hermitian matrices under tr(A B)."""
    out = []
    for i in range(3):
        for j in range(i, 3):
            m = np.zeros((3, 3), complex)
            if i == j:
                m[i, i] = 1
                out.append(m)
            else:
                m[i, j] = m[j, i] = 1 / np.sqrt(2)
                out.append(m)
                m = np.zeros((3, 3), complex)
                m[i, j], m[j, i] = -1j / np.sqrt(2), 1j / np.sqrt(2)
                out.append(m)
    return out


def physicalRange(poi):
    """[min, max] of a THETA parameter over the density matrices. The parameter is a linear functional tr(A rho) with
    A Hermitian, so its range over the convex set of density matrices is [lambda_min(A), lambda_max(A)]."""
    i = polar.THETA.index(poi)
    A = sum(thetaOfRho(H)[i] * H for H in _hermitianBasis())
    lam = np.linalg.eigvalsh(A)
    return lam[0], lam[-1]


def feasibleStart(poi, value, t, alphas=(0.5, 0.2, 0.0)):
    """A density matrix with poi = value: a blend of the projection of t on the physical set and a mixture of the extreme
    eigenprojectors of the poi's operator A (poi = tr(A rho)); None if no such blend exists. Near the edge of the
    poi's range the other starts can leave SLSQP unable to reach the equality constraint."""
    i = polar.THETA.index(poi)
    A = sum(thetaOfRho(H)[i] * H for H in _hermitianBasis())
    lam, V = np.linalg.eigh(A)
    rb = _cholRho(choleskyOfTheta(t))
    for alpha in alphas:
        need = (value - alpha * thetaOfRho(rb)[i]) / (1 - alpha)
        if lam[0] - 1e-12 <= need <= lam[-1] + 1e-12:
            p = 0.0 if lam[-1] == lam[0] else (need - lam[0]) / (lam[-1] - lam[0])
            ext = p * np.outer(V[:, -1], V[:, -1].conj()) + (1 - p) * np.outer(V[:, 0], V[:, 0].conj())
            return thetaOfRho(alpha * rb + (1 - alpha) * ext)
    return None


def neymanInterval(values, qObs, qToys, cl):
    """Neyman construction with likelihood-ratio ordering on a grid of tested values: a value is accepted if its observed
    q does not exceed the cl quantile of its toy distribution (qToys[i] at values[i]). The interval ends are where
    sqrt(qObs) - sqrt(critical value) crosses zero, linearly interpolated between grid points (a value is in the
    interval when the difference is <= 0). Values whose q or toys are nan (failed fits) are left out. Returns (lower,
    upper, accepted mask over the tested values, atEdge); atEdge: the interval reaches the first or last tested value
    (the true end may lie beyond); (nan, nan, ...) if no value is accepted."""
    values = np.asarray(values, dtype=float)
    crit = np.array([np.nanquantile(q, cl) if np.isfinite(q).any() else np.nan for q in qToys])
    # sqrt q: linear in the distance for a Gaussian likelihood, so the interpolated crossing is exact there
    diff = np.sqrt(np.maximum(np.asarray(qObs, dtype=float), 0.0)) - np.sqrt(np.maximum(crit, 0.0))
    tested = np.isfinite(diff)                 # values whose fit or toys failed are left out
    values, diff = values[tested], diff[tested]
    acc = diff <= 0
    if not acc.any():
        return np.nan, np.nan, acc, False
    i0, i1 = np.flatnonzero(acc)[[0, -1]]

    def cross(i, j):            # zero of the difference between grid points i (accepted) and j (rejected)
        return values[i] + (values[j] - values[i]) * diff[i] / (diff[i] - diff[j])

    lo = cross(i0, i0 - 1) if i0 > 0 else values[0]
    hi = cross(i1, i1 + 1) if i1 < len(values) - 1 else values[-1]
    return lo, hi, acc, bool(i0 == 0 or i1 == len(values) - 1)


def profileToys(model, toyModels, tTrue, poi, value, nToys, rng, dataCov=None, fixed=None):
    """Toy distribution of q(value) for pseudo-data gbar ~ N(mu(tTrue), dataCov) drawn from `model` (the best
    estimate of the truth); each toy is fitted with the next of `toyModels` (response replicas about the same model:
    template noise), or with `model` if toyModels is empty; the parameters in `fixed` are held."""
    cov = model.cov if dataCov is None else dataCov
    Lc = np.linalg.cholesky(cov)
    mu = model.resp.mean(tTrue)
    out = np.empty(nToys)
    for k in range(nToys):
        m = toyModels[k % len(toyModels)] if toyModels else model
        gbar = mu + Lc @ rng.normal(size=len(mu))
        try:
            out[k] = m.profileQ(gbar, poi, [value], fixed)[0][0]
        except RuntimeError:
            out[k] = np.nan
    return out


def posteriorSample(model, gbar, nSamples, rng, start=None, scale=None, burn=2000, thin=5, fixed=None):
    """Metropolis samples (nSamples, 8) of exp(-chi2/2) times a flat prior on the physical region; the parameters in
    `fixed` ({THETA name: value}) are held at their values. The Gaussian proposal in the free parameters has the
    covariance of the inverse Fisher information at the start (scaled by 2.4^2/n_free unless `scale`), regularised so
    that unconstrained directions move across the physical region."""
    fixed = fixed or {}
    iFree = [i for i, p in enumerate(polar.THETA) if p not in fixed]
    t = model.fit(gbar, fixed)[0] if start is None else np.array(start, dtype=float)
    for p, v in fixed.items():
        t[polar.THETA.index(p)] = v
    J = model.resp.jacobian(t)[:, iFree]
    F = J.T @ model.Ci @ J + np.eye(len(iFree))   # a prior-width regulariser: physical |theta| <~ 1
    P = np.linalg.cholesky(np.linalg.inv(F)) * (2.4 / np.sqrt(len(iFree)) if scale is None else scale)
    c2 = model.chi2(t, gbar)
    out = np.empty((nSamples, 8))
    k, n, acc = 0, 0, 0
    while k < nSamples:
        trial = t.copy()
        trial[iFree] += P @ rng.normal(size=len(iFree))
        if isPhysical(trial):
            c2t = model.chi2(trial, gbar)
            if np.log(rng.uniform()) < (c2 - c2t) / 2:
                t, c2 = trial, c2t
                acc += 1
        n += 1
        if n > burn and (n - burn) % thin == 0:
            out[k] = t
            k += 1
    posteriorSample.acceptance = acc / n
    return out


def credibleInterval(samples, cl):
    """Central credible interval (lower, upper) of 1D samples."""
    return tuple(np.quantile(samples, [(1 - cl) / 2, (1 + cl) / 2]))
