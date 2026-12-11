"""Joint spin-density matrix of two spin-1 bosons, and templates linear in its parameters for any observable.

Basis (bvana.polar THETA order, extended by an index 0): B_0 = rho(theta = 0) and B_a = rho(theta = e_a) - B_0, a = 1..8.
One boson: rho = B_0 + sum_a theta_a B_a. Two bosons: rho_12 = sum_{a,b=0..8} Theta_ab B_a (x) B_b with Theta_00 = 1,
Theta_a0 = theta_a of boson 1, Theta_0b = theta_b of boson 2, and 64 correlations Theta_ab (a, b >= 1): 80 parameters,
a complete parametrisation of the unit-trace Hermitian 9x9 matrices (the B_a span the Hermitian 3x3 matrices).
The decay density is linear in Theta: W(O1, O2) = sum_ab Theta_ab w_a(O1) w_b(O2), w_a = spin.decayDistribution of B_a.
The dual functions f_a (combinations of the nine harmonics with l <= 2) satisfy int f_a w_b dO = delta_ab, so
Theta_ab = E[f_a(O1) f_b(O2)] exactly for every rho_12; Theta_ab - Theta_a0 Theta_0b is the connected correlation.
"""
import numpy as np

from . import polar, spin

N = 9


def basisParams():
    """Spin parameters (spin.PARAMS, 9) of B_0..B_8 as columns (9, 9)."""
    r0, T = polar.affineTheta()
    return np.column_stack([r0, T])


def basis():
    """B_a as 3x3 matrices, shape (9, 3, 3)."""
    R = basisParams()
    return np.array([spin.rhoMatrix(R[:, a]) for a in range(N)])


def basisDensities(theta, phi, pMinus):
    """w_a(theta, phi), shape (9, ...); spin.decayDistribution is linear in rho, so these are its basis images."""
    return np.array([spin.decayDistribution(theta, phi, B, pMinus) for B in basis()])


def dualCoefficients(pMinus):
    """C (9, 9) with f_a = sum_k C[a, k] spin.testFunctions_k and int f_a w_b = delta_ab."""
    G = spin.momentMatrix(pMinus) @ basisParams()       # G[k, b] = int Y_k w_b
    return np.linalg.inv(G)


def dualFunctions(theta, phi, pMinus):
    """f_a(theta, phi), shape (9, ...); f_0 = 1."""
    return np.tensordot(dualCoefficients(pMinus), spin.testFunctions(theta, phi), axes=1)


def rho12(Theta):
    """The 9x9 joint density matrix of Theta (9, 9), boson 1 the outer index ((l1, l2) with l in (+1, 0, -1))."""
    B = basis()
    return np.einsum('ab,aij,bkl->ikjl', Theta, B, B).reshape(9, 9)


def weightedMeanCov(x, w):
    """Weighted mean (K,) of per-event rows x (K, n) and the covariance (K, K) of that mean."""
    return polar.meanAndCov(x, w)


def truthTheta(f1, f2, weights=None):
    """(Theta (9, 9), covariance (81, 81) of Theta.ravel()) from the dual functions of both decays of each event,
    f1, f2 (9, n) (dualFunctions at the true angles)."""
    x = (f1[:, None] * f2[None, :]).reshape(N * N, -1)
    w = np.ones(x.shape[1]) if weights is None else np.asarray(weights, dtype=float)
    m, c = weightedMeanCov(x, w)
    return m.reshape(N, N), c


def freeIndex():
    """Indices into Theta.ravel() of the 80 free parameters (all but Theta_00)."""
    return np.arange(1, N * N)


def generatorDensity(w1, w2, Theta):
    """W(O1, O2) per event from the basis densities w1, w2 (9, n) of the two decays."""
    return np.einsum('an,ab,bn->n', w1, Theta, w2)


def templates(obs, w1, w2, wGen, weights=None):
    """T (K, 9, 9): sum over events of weight * obs_k * w_a(O1) w_b(O2) / W_gen, i.e. the sum of obs_k over the sample
    reweighted to Theta is sum_ab Theta_ab T[k, a, b]. obs (K, n): observables (e.g. estimators, or bin indicators for
    binned templates), w1, w2: basis densities at the true angles, wGen: the density the events were generated with
    (generatorDensity at the generated Theta). Exact as long as the events' decay angles were drawn from wGen for all
    production configurations (a rho independent of the production kinematics); see the AN on the reweighting.
    wGen must be positive and bounded away from zero (a Theta estimated near the boundary of the physical region
    gives a density that crosses zero); a non-positive value is an error."""
    w = np.ones(obs.shape[1]) if weights is None else np.asarray(weights, dtype=float)
    if not np.all(np.asarray(wGen) > 0):          # also catches nan
        raise ValueError('templates: wGen is not positive for %d of %d events'
                         % (np.sum(~(np.asarray(wGen) > 0)), len(wGen)))
    return np.einsum('kn,an,bn->kab', obs * (w / wGen), w1, w2)


def templateMean(T, Theta):
    """sum_ab Theta_ab T[..., a, b]."""
    return np.tensordot(T, Theta, axes=([-2, -1], [0, 1]))


def thetaFromRho12(rho):
    """Theta (9, 9) of a unit-trace Hermitian 9x9 matrix (inverse of rho12)."""
    B = basis()
    K = np.array([np.kron(B[a], B[b]).ravel() for a in range(N) for b in range(N)]).T    # (81 complex, 81)
    A = np.vstack([K.real, K.imag])
    y = np.concatenate([np.asarray(rho).ravel().real, np.asarray(rho).ravel().imag])
    return np.linalg.lstsq(A, y, rcond=None)[0].reshape(N, N)


def ratioTemplates(obs, w1, w2, wGen, weights=None):
    """(G (K, 9, 9), Nn (9, 9)) for the selected events: the mean of obs_k over the selected sample reweighted to Theta
    is templateMean(G, Theta) / templateMean(Nn, Theta); the selection may depend on the decay angles."""
    T = templates(np.vstack([obs, np.ones(obs.shape[1])]), w1, w2, wGen, weights)
    return T[:-1], T[-1]


def _split(G, Nn, free):
    K = G.shape[0]
    Gf, nf = G.reshape(K, -1)[:, free], Nn.ravel()[free]
    fixed = np.setdiff1d(np.arange(N * N), free)
    return Gf, nf, fixed


def ratioMean(G, Nn, Theta):
    return templateMean(G, Theta) / templateMean(Nn, Theta)


def ratioJacobian(G, Nn, Theta, free=None):
    """d mean / d Theta.ravel()[free] (K, len(free))."""
    free = freeIndex() if free is None else np.asarray(free)
    Gf, nf, _ = _split(G, Nn, free)
    return (Gf - np.outer(ratioMean(G, Nn, Theta), nf)) / templateMean(Nn, Theta)


def fitRatio(gbar, cov, G, Nn, free=None, start=None, maxIter=100, tol=1e-6):
    """Least-squares fit of Theta.ravel()[free] (the others fixed at `start`, default Theta_00 = 1 and 0) to the
    measured means gbar (covariance cov) with the ratio model ratioMean, by Gauss-Newton with step halving started from
    the linearised solution of gbar (Nn . Theta) = G . Theta (which alone is biased: gbar enters its design matrix).
    Returns (Theta (9, 9), covariance of the free entries)."""
    free = freeIndex() if free is None else np.asarray(free)
    Theta = np.zeros((N, N)) if start is None else np.array(start, dtype=float, order='C')
    if start is None:
        Theta[0, 0] = 1.0
    Gf, nf, fixed = _split(G, Nn, free)
    K = G.shape[0]
    t0 = Theta.ravel()[fixed]
    A = Gf - np.outer(gbar, nf)
    y = gbar * (Nn.ravel()[fixed] @ t0) - G.reshape(K, -1)[:, fixed] @ t0
    Ci = np.linalg.inv(cov)
    Theta.ravel()[free] = np.linalg.solve(A.T @ Ci @ A, A.T @ Ci @ y)

    def chi2(T):
        r = gbar - ratioMean(G, Nn, T)
        return r @ Ci @ r

    c2 = chi2(Theta)
    for _ in range(maxIter):
        J = ratioJacobian(G, Nn, Theta, free)
        H = J.T @ Ci @ J
        step = np.linalg.solve(H, J.T @ Ci @ (gbar - ratioMean(G, Nn, Theta)))
        for _ in range(40):                    # halve until chi2 does not increase
            trial = Theta.copy()
            trial.ravel()[free] += step
            c2t = chi2(trial)
            if c2t <= c2 * (1 + 1e-12):
                break
            step /= 2
        Theta, c2 = trial, c2t
        if np.all(np.abs(step) <= tol * np.sqrt(np.diag(np.linalg.inv(H)))):
            break
    else:
        raise RuntimeError('fitRatio: Gauss-Newton did not converge in %d iterations' % maxIter)
    J = ratioJacobian(G, Nn, Theta, free)
    return Theta, np.linalg.inv(J.T @ Ci @ J)


def projectedCov(G, Nn, Theta, cov, free=None):
    """Covariance of Theta.ravel()[free] expected for means with covariance cov at the true Theta."""
    J = ratioJacobian(G, Nn, Theta, free)
    return np.linalg.inv(J.T @ np.linalg.solve(cov, J))


def ratioTemplateReplicas(obs, w1, w2, wGen, weights=None, nboot=20, rng=None):
    """Poisson-bootstrap replicas [(G, Nn)] of ratioTemplates (the statistical spread of templates from a finite
    simulated sample)."""
    rng = np.random.default_rng() if rng is None else rng
    w = np.ones(obs.shape[1]) if weights is None else np.asarray(weights, dtype=float)
    return [ratioTemplates(obs, w1, w2, wGen, w * rng.poisson(1.0, len(w))) for _ in range(nboot)]


def debiasedInformation(G, Nn, replicas, Theta, cov, free=None):
    """Fisher information of Theta.ravel()[free] with the bias from the template noise removed (polar.fisherDebiased),
    from the replicas of ratioTemplateReplicas."""
    from .polar import fisherDebiased
    return fisherDebiased(ratioJacobian(G, Nn, Theta, free), [ratioJacobian(g, n, Theta, free) for g, n in replicas],
                          cov)

