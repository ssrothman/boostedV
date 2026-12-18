"""Selection, efficiency and reconstruction tools of the Vpol_tt_semi WP4 cards (planning/wp4.md).

- contained: whether both massless decay products of a W lie within R of its direction in (y, phi);
- momentShift: Delta_a = E_sel[Y_a] - E_all[Y_a], the selection's bias of the l <= 2 moments (spin.testFunctions);
- productFit, productTest: the binomial product model eps_ij = a_i b_j of a selection in cells of two angles, its
  deviance and the parametric-bootstrap p-value (the non-factorisation test of card A);
- assign: the chi2 assignment of the b jets, the neutrino root and (resolved) the W jet pair (card B);
- migration: the response matrix of two binnings with its purity and stability;
- categories: the exclusive boosted-top, boosted-W and resolved categories of card A on WP4 records (wp4Records.py);
- decayAngles: the decay angles of both W in the lab helicity frame and in the top frame (card A conventions);
- recoQuantities: per event of the categories, the chosen assignment's tops, m(tt), the hadronic W and both W's decay
  angles and top-frame directions (card B);
- coreGauss: mean and width of a Gaussian core (iterated 2-sigma clipping);
- logLinkFit: the smooth summary log eps = alpha_0 + alpha.Y_h + beta.Y_l + gamma.(Y_h x Y_l) of a selection.
Four-vectors are (E, px, py, pz).
"""
import itertools

import numpy as np
from scipy.optimize import minimize

from bvana import neutrino, polar, spin, ttspin


def contained(theta, phi, m, pt, eta, vphi, R=0.8):
    """True where both decay products (polar.boostedPair, helicity-frame angles of the fermion) are within Delta R < R of
    the V direction, Delta R in (rapidity, azimuth)."""
    theta, phi, pt, eta, vphi = (np.asarray(v, dtype=float).ravel() for v in np.broadcast_arrays(theta, phi, pt, eta, vphi))
    P = pt * np.cosh(eta)
    E = np.sqrt(P * P + m * m)
    yV = 0.5 * np.log((E + pt * np.sinh(eta)) / (E - pt * np.sinh(eta)))
    ok = np.ones(theta.shape, dtype=bool)
    for px, py, pz, e in polar.boostedPair(theta, phi, m, pt, eta, vphi):
        y = 0.5 * np.log((e + pz) / (e - pz))
        dphi = (np.arctan2(py, px) - vphi + np.pi) % (2 * np.pi) - np.pi
        ok &= np.hypot(y - yV, dphi) < R
    return ok


def momentShift(theta, phi, sel, weights=None, groups=None, cov=False):
    """Delta_a (9,) = weighted mean of spin.testFunctions over the selected events minus that over all events; with
    groups (non-negative int per event), also its delete-a-group jackknife error: (Delta, sigma); with cov, its
    covariance (9, 9) from the per-event influence of independent events: (Delta, cov)."""
    Y = spin.testFunctions(theta, phi)
    w = np.ones(len(theta)) if weights is None else np.asarray(weights, dtype=float)
    sel = np.asarray(sel, dtype=bool)
    if cov:
        # asymptotic: anti-conservative for about 100 selected events (card E2's calibration)
        return (Y[:, sel] @ w[sel]) / w[sel].sum() - (Y @ w) / w.sum(), _influenceCov(Y, sel, w)
    if groups is None:
        return (Y[:, sel] @ w[sel]) / w[sel].sum() - (Y @ w) / w.sum()
    g = np.asarray(groups)
    G = int(g.max()) + 1
    Sa = np.stack([np.bincount(g, w * y, minlength=G) for y in Y])
    Ss = np.stack([np.bincount(g[sel], (w * y)[sel], minlength=G) for y in Y])
    Wa, Ws = np.bincount(g, w, minlength=G), np.bincount(g[sel], w[sel], minlength=G)
    full = Ss.sum(1) / Ws.sum() - Sa.sum(1) / Wa.sum()
    jk = np.stack([(Ss.sum(1) - Ss[:, k]) / (Ws.sum() - Ws[k]) - (Sa.sum(1) - Sa[:, k]) / (Wa.sum() - Wa[k])
                   for k in range(G)])
    return full, np.sqrt((G - 1) / G * np.sum((jk - jk.mean(0)) ** 2, axis=0))


def shiftPermutationTest(Y, sel, w, label, nPerm, rng, batch=16):
    """Permutation test that two samples share their selection shifts: Y (K, 9, N) spin.testFunctions of K angle sets
    over the pooled events of one stratum, sel the selection, w weights, label True for sample A. Statistic per set: the
    chi2 of the 8 non-constant Delta_A - Delta_B with the pooled sample's influence covariance scaled by
    N (1/n_A + 1/n_B). Returns (observed (K,), permuted (nPerm, K)); the labels are permuted with the count of A fixed."""
    Y = np.asarray(Y, dtype=float)
    K, _, N = Y.shape
    w = np.asarray(w, dtype=float)
    sel, label = np.asarray(sel, bool), np.asarray(label, bool)
    nA = int(label.sum())
    # label-free covariance: the statistic is one function of the labels, so the permutation p is exact
    scale = N * (1.0 / nA + 1.0 / (N - nA))
    Cinv = [np.linalg.inv(scale * _influenceCov(Y[k], sel, w)[1:, 1:]) for k in range(K)]
    Yw = (Y[:, 1:, :] * w).reshape(K * 8, N)
    tot, totS = Yw.sum(1), Yw[:, sel].sum(1)
    W, WS = w.sum(), w[sel].sum()

    def stat(masks):
        a, aS = Yw @ masks, Yw[:, sel] @ masks[sel]
        wa, waS = w @ masks, w[sel] @ masks[sel]
        dA = aS / waS - a / wa
        dB = (totS[:, None] - aS) / (WS - waS) - (tot[:, None] - a) / (W - wa)
        d = (dA - dB).reshape(K, 8, -1)
        return np.stack([np.einsum('in,ij,jn->n', d[k], Cinv[k], d[k]) for k in range(K)], 1)
    obs = stat(label[:, None].astype(float))[0]
    out = []
    for i in range(0, nPerm, batch):
        nb = min(batch, nPerm - i)
        masks = np.zeros((N, nb))
        for j in range(nb):
            masks[rng.choice(N, nA, replace=False), j] = 1.0
        out.append(stat(masks))
    return obs, np.concatenate(out)


def _influenceCov(Y, sel, w):
    """Influence covariance of the shift Delta (selected minus all, weights w; w = 0 drops an event) from (9, N) Y."""
    Ws, Wa = w[sel].sum(), w.sum()
    ms, ma = (Y[:, sel] @ w[sel]) / Ws, (Y @ w) / Wa
    psi = w * ((Y - ms[:, None]) * sel / Ws - (Y - ma[:, None]) / Wa)
    return psi @ psi.T


def productFit(N, K):
    """Binomial maximum-likelihood fit of eps_ij = a_i b_j (all <= 1) to K selected of N events per cell; returns the
    fitted (I, J) probabilities."""
    N, K = np.asarray(N, dtype=float), np.asarray(K, dtype=float)
    I, J = N.shape
    occ = N > 0

    def nll(x):
        P = np.clip(np.outer(np.exp(x[:I]), np.exp(x[I:])), 1e-12, 1 - 1e-12)
        g = np.where(occ, (K / P - (N - K) / (1 - P)) * P, 0)
        f = np.where(occ, K * np.log(P) + (N - K) * np.log(1 - P), 0)
        return -f.sum(), -np.concatenate([g.sum(1), g.sum(0)])

    rows = np.where(N.sum(1) > 0, K.sum(1) / np.maximum(N.sum(1), 1), 1e-6)
    x0 = np.log(np.clip(np.concatenate([rows, np.full(J, 0.99)]), 1e-6, 0.99))
    x = minimize(nll, x0, jac=True, method='L-BFGS-B', bounds=[(-30, 0)] * (I + J)).x
    return np.clip(np.outer(np.exp(x[:I]), np.exp(x[I:])), 1e-12, 1 - 1e-12)


def deviance(N, K, P):
    """2 (log L(saturated) - log L(P)) of binomial counts K of N per cell."""
    N, K = np.asarray(N, dtype=float), np.asarray(K, dtype=float)
    Q = np.where(N > 0, K / np.maximum(N, 1), 0)

    def ll(p):
        return (np.where(K > 0, K * np.log(np.clip(p, 1e-300, 1)), 0)
                + np.where(N - K > 0, (N - K) * np.log(np.clip(1 - p, 1e-300, 1)), 0))
    return 2 * (ll(Q) - ll(P)).sum()


def productTest(N, K, nSamples=200, thin=40, rng=None):
    """(D, p, P, pTail) of the product test conditional on the margins (conditionalProductTest): the deviance, its
    empirical p-value, the margin fit and the scaled-chi2 tail p-value for levels below 1/(1 + nSamples)."""
    r = conditionalProductTest(N, K, nSamples, thin, 5 * thin, rng)
    return r['D'], r['p'], r['P'], r['pTail']


def marginFit(N, K, tol=1e-10, maxiter=10000):
    """Poisson maximum-likelihood fit of K ~ Poisson(N_ij a_i b_j): the fitted a_i b_j (I, J), a function of N and the
    margins of K only (iterative proportional fitting)."""
    N, K = np.asarray(N, dtype=float), np.asarray(K, dtype=float)
    R, C = K.sum(1), K.sum(0)
    a, b = np.ones(N.shape[0]), np.ones(N.shape[1])
    for _ in range(maxiter):
        a = np.where(R > 0, R / np.maximum(N @ b, 1e-300), 0)
        bNew = np.where(C > 0, C / np.maximum(a @ N, 1e-300), 0)
        if np.allclose(bNew, b, rtol=tol, atol=0):
            b = bNew
            break
        b = bNew
    return np.outer(a, b)


def _swapSweep(k, Nf, l1p, I, J, rng):
    """Metropolis sweep over the table k (I J,): disjoint random pairs of selected events exchange their columns."""
    cells = np.repeat(np.arange(I * J), k)
    row, col = cells // J, cells % J
    perm = rng.permutation(len(row))[:len(row) - len(row) % 2]
    e1, e2 = perm[0::2], perm[1::2]
    ok = (row[e1] != row[e2]) & (col[e1] != col[e2])
    e1, e2 = e1[ok], e2[ok]
    a, b = row[e1] * J + col[e1], row[e2] * J + col[e2]
    a2, b2 = row[e1] * J + col[e2], row[e2] * J + col[e1]
    allc = np.concatenate([a, b, a2, b2])
    once = (np.bincount(allc, minlength=I * J)[allc] == 1).reshape(4, -1).all(0)
    a, b, a2, b2 = a[once], b[once], a2[once], b2[once]
    with np.errstate(divide='ignore'):
        logr = (np.log(Nf[a2] - k[a2]) - l1p[a2] + np.log(Nf[b2] - k[b2]) - l1p[b2]
                - np.log(Nf[a] - k[a] + 1) + l1p[a] - np.log(Nf[b] - k[b] + 1) + l1p[b])
    acc = np.log(rng.uniform(size=len(a))) < logr
    for c, d in ((a, -1), (b, -1), (a2, 1), (b2, 1)):
        k[c[acc]] += d
    return acc.sum(), len(a)


def _rectangleSweep(k, Nf, l1p, I, J, rng):
    """Heat-bath sweep over the table k (I J,): the cells, tiled into 2 x 2 rectangles by random row and column
    pairings, each redrawn from its exact distribution given the rectangle's row and column sums."""
    from scipy.special import gammaln
    rp, cp = rng.permutation(I)[:I - I % 2].reshape(-1, 2), rng.permutation(J)[:J - J % 2].reshape(-1, 2)
    r1, r2 = np.repeat(rp[:, 0], len(cp)), np.repeat(rp[:, 1], len(cp))
    c1, c2 = np.tile(cp[:, 0], len(rp)), np.tile(cp[:, 1], len(rp))
    A, B, C, D = r1 * J + c1, r1 * J + c2, r2 * J + c1, r2 * J + c2
    kA, kB, kC, kD = k[A], k[B], k[C], k[D]
    s, t, u = kA + kB, kA + kC, kD - kA
    lo = np.maximum.reduce([np.zeros_like(s), s - Nf[B], t - Nf[C], -u]).astype(np.int64)
    hi = np.minimum.reduce([Nf[A], s, t, Nf[D] - u]).astype(np.int64)
    act = np.flatnonzero(hi > lo)
    if len(act) == 0:
        return 0
    A, B, C, D, s, t, u, lo, hi = A[act], B[act], C[act], D[act], s[act], t[act], u[act], lo[act], hi[act]
    x = lo[:, None] + np.arange((hi - lo).max() + 1)[None, :]
    valid = x <= hi[:, None]
    x = np.where(valid, x, lo[:, None])
    logw = np.zeros(x.shape)
    for cell, kk in ((A, x), (B, s[:, None] - x), (C, t[:, None] - x), (D, u[:, None] + x)):
        n = Nf[cell][:, None]
        logw += gammaln(n + 1) - gammaln(kk + 1) - gammaln(n - kk + 1) - kk * l1p[cell][:, None]
    logw = np.where(valid, logw, -np.inf)
    pick = np.argmax(logw + rng.gumbel(size=logw.shape), axis=1)
    xn = x[np.arange(len(x)), pick]
    k[A], k[B], k[C], k[D] = xn, s - xn, t - xn, u + xn
    return len(act)


def conditionalProductTest(N, K, nSamples=200, thin=30, burn=150, rng=None):
    """Product test conditional on the margins of K, valid at any cell occupancy (no fitted parameter enters the null).
    Null: K_ij ~ Binomial(N_ij, a_i b_j). Given the row and column sums of K, its distribution is
    prop. to prod C(N_ij, K_ij) (1 - a_i b_j)^-K_ij, free of a, b up to the last factor, which is evaluated at the
    margin fit P (marginFit; exact in the Poisson limit). It is sampled by a Markov chain started at K whose step is two
    sweeps that keep the margins: disjoint random pairs of selected events exchange their columns (Metropolis; mixes
    sparse tables), and 2 x 2 rectangles tiling the table are redrawn given their own margins (heat bath; mixes dense
    tables). The statistic is the binomial deviance at P. Returns dict: D, nullD (the sampled deviances), p
    (empirical), pTail (tailP, for levels below 1/(1 + nSamples)), P, accept (the swap acceptance rate)."""
    rng = np.random.default_rng(rng)
    N, K = np.asarray(N, dtype=float), np.asarray(K, dtype=float)
    I, J = N.shape
    P = np.clip(marginFit(N, K), 0, 1 - 1e-12)
    Nf, l1p = N.ravel(), np.log1p(-P.ravel())
    k = K.ravel().astype(np.int64)
    nAcc = nProp = 0
    nullD = []
    for step in range(burn + nSamples * thin):
        acc, prop = _swapSweep(k, Nf, l1p, I, J, rng)
        nAcc, nProp = nAcc + acc, nProp + prop
        _rectangleSweep(k, Nf, l1p, I, J, rng)
        if step >= burn and (step - burn + 1) % thin == 0:
            nullD.append(deviance(N, k.reshape(I, J), P))
    D, nullD = deviance(N, K, P), np.array(nullD)
    return dict(D=D, nullD=nullD, p=(1 + np.sum(nullD >= D)) / (1 + len(nullD)), pTail=tailP(D, nullD), P=P,
                accept=nAcc / max(nProp, 1))


def additiveResidual(X, W, maxiter=1000, tol=1e-12):
    """X - (u_i + v_j): the residual of the weighted least-squares fit of an additive model u_i + v_j to X (I, J), cell
    weights W >= 0 (backfitting)."""
    X, W = np.asarray(X, dtype=float), np.asarray(W, dtype=float)
    u, v = np.zeros(X.shape[0]), np.zeros(X.shape[1])
    for _ in range(maxiter):
        u = np.sum(W * (X - v), 1) / np.maximum(W.sum(1), 1e-300)
        vNew = np.sum(W * (X - u[:, None]), 0) / np.maximum(W.sum(0), 1e-300)
        if np.max(np.abs(vNew - v)) < tol * max(1.0, np.max(np.abs(vNew))):
            v = vNew
            break
        v = vNew
    return X - u[:, None] - v


def selectedShift(N, P, delta, omega):
    """Change of the mean of omega (I, J) over the selected events, expected N P per cell, when the efficiency becomes
    P (1 + delta), with the product refitted to the changed expectation: mean over N P (1 + delta) minus mean over
    N P', P' = productFit(N, N P (1 + delta)). Also returns P'."""
    Pd = np.clip(P * (1 + delta), 0, 1)
    Pr = productFit(N, N * Pd)
    mean = lambda Q: np.sum(N * Q * omega) / np.sum(N * Q)
    return mean(Pd) - mean(Pr), Pr


def witnessPlant(N, P, omega, shift=0.01):
    """delta (I, J): the interaction (efficiency P -> P (1 + delta)) that moves the selected-event mean of omega (the
    cell mean of the single-event witness) by `shift` and is the hardest to detect with the product test: delta is
    proportional to the residual of (1 - P) omega from the additive model in the Fisher metric N P / (1 - P), which the
    refitted product cannot absorb, and which minimises the test's noncentrality at fixed shift (first order). Returns
    (delta, kappa, h): delta = kappa h, kappa from the first-order shift."""
    N, P, omega = (np.asarray(x, dtype=float) for x in (N, P, omega))
    W = np.where(P < 1, N * P / np.clip(1 - P, 1e-12, None), 0)
    h = np.where(W > 0, additiveResidual((1 - P) * omega, W), 0)
    S = N * P
    cov = np.sum(S * h * omega) / S.sum() - np.sum(S * h) / S.sum() * np.sum(S * omega) / S.sum()
    kappa = shift / cov
    return kappa * h, kappa, h


def tailP(D, Db):
    """p-value of D under a scaled chi2 matched to the mean and variance of the null deviances Db."""
    from scipy.stats import chi2
    m, v = Db.mean(), Db.var(ddof=1)
    return chi2.sf(D * 2 * m / v, 2 * m * m / v)


def _mass(P):
    return np.sqrt(np.clip(P[..., 0] ** 2 - np.sum(P[..., 1:] ** 2, axis=-1), 0, None))


def hypotheses(k, mode):
    """Index tuples into k jets, all distinct: 'T' (b_lep,), 'W' (b_lep, b_had), 'R' (b_lep, b_had, j1, j2), j1 < j2."""
    n = {'T': 1, 'W': 2, 'R': 4}[mode]
    return np.array([h for h in itertools.permutations(range(k), n) if n < 4 or h[2] < h[3]], dtype=int).reshape(-1, n)


def assign(lep, metx, mety, jets, bOk, mode, sigma, had=None, wOk=None, mt=172.5, mW=80.3692):
    """Minimum over the hypotheses of chi2 = ((m_tlep - mt)/sigma['lep'])^2 + ((m_thad - mt)/sigma['had'])^2
    [+ ((m_jj - mW)/sigma['W'])^2 in 'R'] and over the two neutrino roots (neutrino.solutions).

    lep (n, 4); jets (n, k, 4) with bOk (n, k) the b candidates and, in 'R', wOk (n, k) the W-jet candidates;
    had (n, 4): the hadronic W ('W') or top ('T') jet. Returns a dict: chi2 (inf without a valid hypothesis), jets
    (n, m) the chosen indices (hypotheses order, -1 if none), nu, tlep, thad, Whad (n, 4)."""
    n, k = jets.shape[:2]
    H = hypotheses(k, mode)
    pz = np.stack(neutrino.solutions(lep.T, metx, mety, mW)[:2], axis=1)                  # (n, 2)
    nu = np.stack([np.sqrt(metx[:, None] ** 2 + mety[:, None] ** 2 + pz ** 2), np.broadcast_to(metx[:, None], pz.shape),
                   np.broadcast_to(mety[:, None], pz.shape), pz], axis=-1)              # (n, 2, 4)
    J = jets[:, H]                                                                      # (n, h, m, 4)
    ok = bOk[:, H[:, 0]]
    tlep = lep[:, None, None] + nu[:, None] + J[:, :, None, 0]                          # (n, h, 2, 4)
    chi2 = ((_mass(tlep) - mt) / sigma['lep']) ** 2
    if mode == 'T':
        Whad = np.full((n, len(H), 4), np.nan)
        thad = np.broadcast_to(had[:, None], (n, len(H), 4))
    else:
        ok = ok & bOk[:, H[:, 1]]
        Whad = np.broadcast_to(had[:, None], (n, len(H), 4)) if mode == 'W' else J[:, :, 2] + J[:, :, 3]
        thad = Whad + J[:, :, 1]
        if mode == 'R':
            ok = ok & wOk[:, H[:, 2]] & wOk[:, H[:, 3]]
            chi2 = chi2 + (((_mass(Whad) - mW) / sigma['W']) ** 2)[:, :, None]
    chi2 = chi2 + (((_mass(thad) - mt) / sigma['had']) ** 2)[:, :, None]
    chi2 = np.where(ok[:, :, None], chi2, np.inf).reshape(n, -1)
    best = np.argmin(chi2, axis=1)
    h, r = best // 2, best % 2
    ev = np.arange(n)
    found = np.isfinite(chi2[ev, best])
    nan = lambda v: np.where(found[:, None], v, np.nan)
    return dict(chi2=chi2[ev, best], jets=np.where(found[:, None], H[h], -1), nu=nan(nu[ev, r]),
                tlep=nan(tlep[ev, h, r]), thad=nan(thad[ev, h]), Whad=nan(Whad[ev, h]))


def migration(trueBin, recoBin, nBins, weights=None):
    """(M, purity, stability): M[i, j] the weight of events reconstructed in bin i and true in bin j (bins 0..nBins-1;
    other values are outside and enter neither); purity_i = M[i, i] / (all events reconstructed in i, whatever their
    true bin, including outside), stability_j = M[j, j] / (all events true in j)."""
    t, r = np.asarray(trueBin), np.asarray(recoBin)
    w = np.ones(len(t)) if weights is None else np.asarray(weights, dtype=float)
    inT, inR = (t >= 0) & (t < nBins), (r >= 0) & (r < nBins)
    both = inT & inR
    M = np.zeros((nBins, nBins))
    np.add.at(M, (r[both], t[both]), w[both])
    reco = np.bincount(r[inR], w[inR], minlength=nBins)
    true = np.bincount(t[inT], w[inT], minlength=nBins)
    d = np.diag(M)
    return M, d / np.where(reco > 0, reco, np.nan), d / np.where(true > 0, true, np.nan)


def migrationClosure(trueA, recoA, wA, trueB, recoB, wB, nTrue, nReco, transpose=False):
    """Closure of a response matrix between two independent halves of a sample: half A's response R (nReco,
    nTrue + 2), the probability that an event of true column k (0: true bin < 0, 1..nTrue, nTrue + 1: true bin >=
    nTrue) is reconstructed in reco bin i (0..nReco-1; other reco values are lost), predicts half B's reco yields from
    its true yields. The covariance of obs - pred has half B's part (per event, its weight times its reco indicator
    minus R of its true column) and half A's (the statistical error of R, columns independent). transpose: the planted
    defect, the true-bin block of R transposed (needs nTrue == nReco). Returns dict obs, pred, cov, chi2, ndf (the rank
    of cov)."""
    def cols(t):
        return np.clip(np.asarray(t), -1, nTrue) + 1

    def onehot(r):
        r = np.asarray(r)
        return (r[:, None] == np.arange(nReco)[None, :]).astype(float)
    kA, kB = cols(trueA), cols(trueB)
    wA, wB = np.asarray(wA, dtype=float), np.asarray(wB, dtype=float)
    XA, XB = onehot(recoA), onehot(recoB)
    WA = np.bincount(kA, wA, minlength=nTrue + 2)
    R = np.stack([np.bincount(kA, wA * XA[:, i], minlength=nTrue + 2) for i in range(nReco)]) / np.where(WA > 0, WA, np.inf)
    TB = np.bincount(kB, wB, minlength=nTrue + 2)
    Rp = R.copy()
    if transpose:
        Rp[:, 1:nTrue + 1] = R[:, 1:nTrue + 1].T
    obs, pred = XB.T @ wB, Rp @ TB
    dB = wB[:, None] * (XB - R[:, kB].T)
    cov = dB.T @ dB
    dA = (wA / np.where(WA > 0, WA, np.inf)[kA] * TB[kA])[:, None] * (XA - R[:, kA].T)
    cov += dA.T @ dA
    # where every event of a true column stays in the reco range, sum_i (obs - pred)_i = 0 and cov is singular:
    # chi2 on the eigenvectors of cov with non-zero eigenvalue, ndf their number
    lam, V = np.linalg.eigh(cov)
    keep = lam > 1e-9 * lam.max()
    x = V[:, keep].T @ (obs - pred)
    return dict(obs=obs, pred=pred, cov=cov, chi2=float(np.sum(x * x / lam[keep])), ndf=int(keep.sum()))


BWP = 0.1272      # UParTAK4 medium working point, 2024 (BTV correctionlib 2026-10-20)


def p4PtEtaPhiM(pt, eta, phi, m):
    """(..., 4) four-vectors from arrays of equal shape."""
    pz = pt * np.sinh(eta)
    return np.stack([np.sqrt(pt * pt + pz * pz + m * m), pt * np.cos(phi), pt * np.sin(phi), pz], axis=-1)


def categories(d, sigma, bwp=BWP, jetPt=30.0, nb=2, nJets=6, chunk=20000, sigmaBoosted=None, subjets=True):
    """Card A categories on WP4 records d (mapping of arrays): masks 'T', 'W', 'R' (exclusive, in this priority) and
    the resolved chi2 assignment 'assign' (assign() over the nJets highest-pT AK4 jets above jetPt and Delta R > 0.4 from
    the lepton, 'jets' indexing that pT order, 'order' (n, nJets) the record columns of that order; filled for the
    events that can enter R, -1 / nan elsewhere). b candidates: the b-tagged jets, and in R1b (nb = 1) events with one
    tag also the untagged jet with the highest score; W-jet candidates: every jet (distinct from the two b).
    T: the round-4 AK8 candidate pT > 400, m_SD 140-220, its three-subjet W pair (without the most b-like subjet) mass
       60-100, a b tag outside the AK8 jet (Delta R > 0.8). W: m_SD 65-105, no b tag within Delta R 0.8 of it, one
       outside. The T and W b tags count the same jets as R (above jetPt, Delta R > 0.4 from the lepton).
    R: at least four AK4 jets, nb b tags, the chi2 W pair mass 60-100.
    Also 'assignT', 'assignW': assign() of the T and W events ('T', 'W' modes, the AK8 jet with its m_SD as the hadronic
    top or W) over the stored AK4 jets ('jets' index the record columns); b candidates: the tagged jets above jetPt,
    Delta R > 0.4 from the lepton and > 0.8 from the AK8 jet, and with exactly one such tag also the untagged one with
    the highest score; widths sigmaBoosted (default sigma). subjets=False (records without constituents): T without the
    three-subjet W mass (T', a superset of T)."""
    has = np.asarray(d['r4_has'], bool)
    n = len(has)
    with np.errstate(invalid='ignore'):
        eta, phi = np.asarray(d['ak4_eta'], float), np.asarray(d['ak4_phi'], float)
        dR = lambda e, p: np.hypot(eta - np.asarray(e)[:, None],
                                   (phi - np.asarray(p)[:, None] + np.pi) % (2 * np.pi) - np.pi)
        clean = dR(d['lep_eta'], d['lep_phi']) > 0.4
        ptAll = np.asarray(d['ak4_pt'], float)
        okAll = (ptAll > jetPt) & clean
        tagAll = okAll & (np.asarray(d['ak4_b'], float) > bwp)
        dJ = dR(d['r4_jet_eta'], d['r4_jet_phi'])
        bOut = has & np.any(tagAll & (dJ > 0.8), axis=1)
        bIn = np.any(tagAll & (dJ < 0.8), axis=1)
        msd = d['r4_jet_msoftdrop']
        T = bOut & (d['r4_jet_pt'] > 400) & (msd > 140) & (msd < 220)
        if subjets:
            T &= (d['r4_top3_btag_mass'] > 60) & (d['r4_top3_btag_mass'] < 100)
        W = bOut & ~T & (msd > 65) & (msd < 105) & ~bIn
        order = np.argsort(np.where(okAll, -ptAll, np.inf), axis=1, kind='stable')[:, :nJets]
        take = lambda k: np.take_along_axis(np.asarray(d['ak4_' + k], float), order, axis=1)
        good = np.take_along_axis(okAll, order, axis=1)
        score = take('b')
        tag = good & (score > bwp)
        bOk = tag.copy()
        if nb < 2:
            one = tag.sum(1) == 1
            second = np.argmax(np.where(good & ~tag, score, -np.inf), axis=1)
            bOk[np.arange(n), second] |= one & (good & ~tag).any(1)
        cand = ~T & ~W & (good.sum(1) >= 4) & (tag.sum(1) >= nb)
    out = dict(chi2=np.full(n, np.inf), jets=np.full((n, 4), -1), nu=np.full((n, 4), np.nan),
               tlep=np.full((n, 4), np.nan), thad=np.full((n, 4), np.nan), Whad=np.full((n, 4), np.nan))
    idx = np.flatnonzero(cand)
    for lo in range(0, len(idx), chunk):
        e = idx[lo:lo + chunk]
        jets = p4PtEtaPhiM(*(np.nan_to_num(take(k)[e]) for k in ('pt', 'eta', 'phi', 'mass')))
        lep = p4PtEtaPhiM(d['lep_pt'][e], d['lep_eta'][e], d['lep_phi'][e], np.zeros(len(e)))
        mx, my = d['met_pt'][e] * np.cos(d['met_phi'][e]), d['met_pt'][e] * np.sin(d['met_phi'][e])
        a = assign(lep, mx, my, jets, bOk[e], 'R', sigma, wOk=good[e])
        for k, v in a.items():
            out[k][e] = v
    with np.errstate(invalid='ignore'):
        mjj = _mass(out['Whad'])
        R = cand & np.isfinite(out['chi2']) & (mjj > 60) & (mjj < 100)
        outside = okAll & (dJ > 0.8)
        bB = tagAll & outside
        cand2 = outside & ~bB
        extra = np.argmax(np.where(cand2, np.asarray(d['ak4_b'], float), -np.inf), axis=1)
        bB[np.arange(n), extra] |= (bB.sum(1) == 1) & cand2.any(1)
    res = dict(T=T, W=W, R=R, assign=out, order=order)
    for mode, mask in (('T', T), ('W', W)):
        o = dict(chi2=np.full(n, np.inf), jets=np.full((n, 1 if mode == 'T' else 2), -1), nu=np.full((n, 4), np.nan),
                 tlep=np.full((n, 4), np.nan), thad=np.full((n, 4), np.nan), Whad=np.full((n, 4), np.nan))
        e = np.flatnonzero(mask)
        if len(e):
            jets = p4PtEtaPhiM(*(np.nan_to_num(np.asarray(d['ak4_' + k], float)[e]) for k in ('pt', 'eta', 'phi', 'mass')))
            lep = p4PtEtaPhiM(d['lep_pt'][e], d['lep_eta'][e], d['lep_phi'][e], np.zeros(len(e)))
            mx, my = d['met_pt'][e] * np.cos(d['met_phi'][e]), d['met_pt'][e] * np.sin(d['met_phi'][e])
            had = p4PtEtaPhiM(d['r4_jet_pt'][e], d['r4_jet_eta'][e], d['r4_jet_phi'][e], msd[e])
            for k, v in assign(lep, mx, my, jets, bB[e], mode, sigmaBoosted or sigma, had=had).items():
                o[k][e] = v
        res['assign' + mode] = o
    return res


W_CANDIDATE = ('pt200', 'eta', 'id', 'noOverlap')
W_ON_CANDIDATE = ('window', 'noBIn', 'bOut')
W_REMOVABLE = W_CANDIDATE + W_ON_CANDIDATE + ('leading',)


def wRequirements(jets, lep, bObjects, ptFloor=0.0):
    """Per-jet pass flags (n, J) of the boosted-W requirements of card A, for the jets of each event in their stored
    order: jets = dict pt, eta, phi, mass (m_SD at reco), id (bool), overlap (bool, the lepton overlap; None: Delta R
    < 0.8 from lep = (eta, phi)); bObjects = (eta, phi, ok) (n, K) of the b-tagged jets (or the generator b quarks) that
    count. Flags: 'pt200', 'eta' (|eta| < 2.4), 'id', 'noOverlap', 'window' (65-105), 'noBIn' (no b object within
    Delta R 0.8), 'bOut' (one outside 0.8), and 'floor' (pt > ptFloor: the residual requirement, never removed)."""
    pt, eta, phi, mass = (np.asarray(jets[k], float) for k in ('pt', 'eta', 'phi', 'mass'))
    dphi = lambda a, b: (a - b + np.pi) % (2 * np.pi) - np.pi
    with np.errstate(invalid='ignore'):
        overlap = jets.get('overlap')
        if overlap is None:
            overlap = np.hypot(eta - np.asarray(lep[0])[:, None], dphi(phi, np.asarray(lep[1])[:, None])) < 0.8
        be, bp, bok = (np.asarray(x) for x in bObjects)
        dR = np.hypot(eta[:, :, None] - be[:, None, :], dphi(phi[:, :, None], bp[:, None, :]))
        ok = bok[:, None, :].astype(bool)
        return dict(pt200=pt > 200, eta=np.abs(eta) < 2.4, id=np.asarray(jets['id'], bool),
                    noOverlap=~np.asarray(overlap, bool), window=(mass > 65) & (mass < 105),
                    noBIn=~np.any(ok & (dR < 0.8), axis=2), bOut=np.any(ok & (dR > 0.8), axis=2),
                    floor=pt > ptFloor)


def wSelect(flags, drop=()):
    """Events (n,) passing the W requirements of wRequirements' flags with the requirements `drop` removed: the
    candidate is the first jet passing the candidate requirements (W_CANDIDATE and the floor) and must pass
    W_ON_CANDIDATE; with 'leading' dropped any jet passing both sets selects the event. Also returns the candidate's
    index (-1: none)."""
    drop = set(drop)
    bad = drop - set(W_REMOVABLE)
    if bad:
        raise KeyError('unknown requirements %s' % sorted(bad))
    cand = flags['floor'].copy()
    for r in W_CANDIDATE:
        if r not in drop:
            cand &= flags[r]
    on = np.ones_like(cand)
    for r in W_ON_CANDIDATE:
        if r not in drop:
            on &= flags[r]
    if 'leading' in drop:
        good = cand & on
        return good.any(1), np.where(good.any(1), np.argmax(good, 1), -1)
    has = cand.any(1)
    first = np.argmax(cand, 1)
    return has & on[np.arange(len(first)), first], np.where(has, first, -1)


def pairMass(a, b):
    """Invariant mass of the sum of two (pt, eta, phi, m) tuples of equal-shape arrays."""
    v = p4PtEtaPhiM(*a) + p4PtEtaPhiM(*b)
    return np.sqrt(np.clip(v[..., 0] ** 2 - np.sum(v[..., 1:] ** 2, axis=-1), 0, None))


def wPartner(axis, jet, ak4, lep, rMax, bwp=BWP):
    """Card E5 (b): per event the AK4 jet nearest the AK8 axis = (eta, phi) (n,) with p_T > 30 GeV, |eta| < 2.4,
    Delta R > 0.4 from the lepton, 0.8 < Delta R(AK4, axis) < rMax and b score <= bwp, and the mass of the four-vector
    jet = (pt, eta, phi, m) (n,) plus it; ak4 = (pt, eta, phi, m, b) (n, K); lep = (eta, phi). Returns (index, -1: none;
    pair mass, nan: none)."""
    pt, eta, phi, m, b = (np.asarray(x, float) for x in ak4)
    dphi = lambda x, y: (x - y + np.pi) % (2 * np.pi) - np.pi
    with np.errstate(invalid='ignore'):
        dJ = np.hypot(eta - np.asarray(axis[0], float)[:, None], dphi(phi, np.asarray(axis[1], float)[:, None]))
        dL = np.hypot(eta - np.asarray(lep[0], float)[:, None], dphi(phi, np.asarray(lep[1], float)[:, None]))
        ok = (pt > 30) & (np.abs(eta) < 2.4) & (dL > 0.4) & (dJ > 0.8) & (dJ < rMax) & ~(b > bwp)
    idx = np.where(ok.any(1), np.argmin(np.where(ok, dJ, np.inf), 1), -1)
    r = np.arange(len(idx))
    k = np.maximum(idx, 0)
    mass = pairMass(tuple(np.asarray(x, float) for x in jet), (pt[r, k], eta[r, k], phi[r, k], m[r, k]))
    return idx, np.where(idx >= 0, mass, np.nan)


def jackknife(f, groups, cov=False):
    """(f(all), delete-a-group jackknife sigma) of a statistic f(keep), keep a boolean mask over events; groups:
    non-negative ints per event. f may return an array; cov=True: its covariance instead of sigma."""
    g = np.asarray(groups)
    G = int(g.max()) + 1
    full = np.asarray(f(np.ones(len(g), bool)), float)
    jk = np.stack([np.asarray(f(g != k), float) for k in range(G)])
    dev = jk - jk.mean(0)
    if cov:
        return full, (G - 1) / G * np.einsum('ki,kj->ij', dev, dev)
    return full, np.sqrt((G - 1) / G * np.sum(dev ** 2, axis=0))


def decayAngles(tHad, tLep, WHad, WLep, fHad, fLep, hadPlus):
    """{('h' | 'l', 'lab' | 'top'): (theta, phi)} of the hadronic and leptonic W: 'lab' the lab helicity frame
    (spin.helicityAnglesP4), 'top' the top frame of ttspin (lab -> tt -> top -> W, frameTriads 'top'). Four-vectors
    (4, n); f is the decay product taken as the fermion (pdgId > 0 at truth level); hadPlus: the hadronic W is the W+."""
    pick = lambda a, b: np.where(hadPlus, a, b)
    kin = ttspin.kinematics(pick(tHad, tLep), pick(tLep, tHad), pick(WHad, WLep), pick(WLep, WHad), pick(fHad, fLep),
                            pick(fLep, fHad))
    tr = ttspin.frameTriads(kin, 'top')
    p, m = ttspin.angles(kin['p']['f'], tr[0]), ttspin.angles(kin['m']['f'], tr[1])
    out = {}
    for key, W, f, plus in (('h', WHad, fHad, hadPlus), ('l', WLep, fLep, ~np.asarray(hadPlus))):
        out[key, 'lab'] = spin.helicityAnglesP4(W, f)
        out[key, 'top'] = (np.where(plus, p[0], m[0]), np.where(plus, p[1], m[1]))
    return out


def truthQuantities(tHad, tLep, WHad, WLep, fHad, fLep, hadPlus):
    """Level-(i) quantities of tt l+jets events from the four-vectors (4, n) of decayAngles (f: the decay product with
    pdgId > 0): p_T, y, eta, phi of both W ('Wh_*', 'Wl_*'), 'mtt', 'nu_pz' (the neutrino of the leptonic W: its
    fermion for a leptonic W+, the other product for a leptonic W-), the decay angles '<h|l>_<lab|top>_<c|phi>', and
    the W direction in its top's rest frame (direct boost from the lab, lab-aligned components) 'q<h|l>_<c|phi>'."""
    hadPlus = np.asarray(hadPlus, dtype=bool)
    out = {}
    for k, P in (('Wh', WHad), ('Wl', WLep)):
        pt = np.hypot(P[1], P[2])
        out[k + '_pt'], out[k + '_y'] = pt, 0.5 * np.log((P[0] + P[3]) / (P[0] - P[3]))
        out[k + '_eta'], out[k + '_phi'] = np.arcsinh(P[3] / pt), np.arctan2(P[2], P[1])
    tt = tHad + tLep
    out['mtt'] = np.sqrt(np.maximum(tt[0] ** 2 - np.sum(tt[1:] ** 2, axis=0), 0))
    out['nu_pz'] = np.where(hadPlus, WLep[3] - fLep[3], fLep[3])
    for (w, frame), (th, ph) in decayAngles(tHad, tLep, WHad, WLep, fHad, fLep, hadPlus).items():
        out['%s_%s_c' % (w, frame)], out['%s_%s_phi' % (w, frame)] = np.cos(th), ph
    for w, t, W in (('h', tHad, WHad), ('l', tLep, WLep)):
        q = spin.boost(W, t[1:] / t[0])[1:]
        q = q / np.linalg.norm(q, axis=0)
        out['q%s_c' % w], out['q%s_phi' % w] = q[2], np.arctan2(q[1], q[0])
    return out


def logLinkFit(Yh, Yl, sel, weights=None, maxiter=2000):
    """Bernoulli maximum likelihood of log eps = alpha_0 + alpha.Yh + beta.Yl + gamma.(Yh x Yl) for selection flags sel
    (n,), with Yh (a, n), Yl (b, n) the functions of the two W's angles (no constant). Returns (gamma (a, b), its
    standard errors (a, b) from the expected information, the full parameter vector)."""
    Yh, Yl = np.asarray(Yh, float), np.asarray(Yl, float)
    a, b, n = len(Yh), len(Yl), Yh.shape[1]
    X = np.vstack([np.ones((1, n)), Yh, Yl, (Yh[:, None] * Yl[None]).reshape(a * b, n)])
    s = np.asarray(sel, float)
    w = np.ones(n) if weights is None else np.asarray(weights, float)
    cap = -1e-6

    def nll(x):
        eta = np.minimum(x @ X, cap)
        e = np.exp(eta)
        f = w * (s * eta + (1 - s) * np.log1p(-e))
        g = w * (s - (1 - s) * e / (1 - e))
        return -f.sum(), -(X @ g)
    x0 = np.zeros(len(X))
    x0[0] = np.log(np.clip(np.average(s, weights=w), 1e-6, 0.99))
    x = minimize(nll, x0, jac=True, method='L-BFGS-B', options=dict(maxiter=maxiter)).x
    e = np.exp(np.minimum(x @ X, cap))
    info = (X * (w * e / (1 - e))) @ X.T
    err = np.sqrt(np.diag(np.linalg.inv(info)))
    return x[1 + a + b:].reshape(a, b), err[1 + a + b:].reshape(a, b), x


def coreGauss(x, iterations=20):
    """(mean, sigma) of the Gaussian core of x: iterated clipping at 2 sigma, the clipped standard deviation divided by
    0.880 (that of a Gaussian truncated at 2 sigma)."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    m, s = np.median(x), np.std(x)
    for _ in range(iterations):
        y = x[np.abs(x - m) < 2 * s]
        m, s = y.mean(), y.std() / 0.880
    return m, s


def recoQuantities(d, c):
    """Per event (arrays of length n; nan outside the categories): 'cat' (0 none, 1 T, 2 W, 3 R), 'chi2', the masses
    'mtlep', 'mthad', 'mjj' (R), 'mtt', the hadronic W 'Wh_pt', 'Wh_y' (W: the AK8 jet; T: p_T of the three-subjet pair,
    y of the AK8 jet; R: the jet pair), the neutrino 'nu_pz', 'complex' (no real root), the record columns of the
    chosen jets 'bLep', 'bHad', 'j1', 'j2' (-1 where absent), and from decayAngles on the reconstructed four-vectors
    '<w>_<frame>_c', '<w>_<frame>_phi' (w = h, l; the leptonic fermion is the neutrino for a positive lepton and the
    lepton otherwise; the hadronic one is the first W jet, R only) and the W directions in their tops' rest frames
    'qh_c', 'qh_phi' (W, R), 'ql_c', 'ql_phi'. c: categories(d, ...)."""
    n = len(c['T'])
    cat = np.where(c['T'], 1, np.where(c['W'], 2, np.where(c['R'], 3, 0)))
    out = {'cat': cat.astype(np.int8)}
    nanv = lambda: np.full((n, 4), np.nan)
    tlep, thad, Wh, nu, fh = nanv(), nanv(), nanv(), nanv(), nanv()
    chi2 = np.full(n, np.nan)
    cols = {k: np.full(n, -1, np.int16) for k in ('bLep', 'bHad', 'j1', 'j2')}
    jetP4 = lambda rows, col: p4PtEtaPhiM(*(np.asarray(d['ak4_' + k], float)[rows, col]
                                             for k in ('pt', 'eta', 'phi', 'mass')))
    for code, a, names, rec in ((1, c['assignT'], ('bLep',), None), (2, c['assignW'], ('bLep', 'bHad'), None),
                                (3, c['assign'], ('bLep', 'bHad', 'j1', 'j2'), c['order'])):
        e = np.flatnonzero((cat == code) & np.isfinite(a['chi2']))
        j = a['jets'][e]
        if rec is not None:
            j = np.take_along_axis(rec[e], j, axis=1)
        for i, k in enumerate(names):
            cols[k][e] = j[:, i]
        chi2[e] = a['chi2'][e]
        tlep[e], thad[e], nu[e] = a['tlep'][e], a['thad'][e], a['nu'][e]
        Wh[e] = a['Whad'][e]
        if code == 3:
            fh[e] = jetP4(e, j[:, 2])
    e = np.flatnonzero((cat == 1) & np.isfinite(chi2))
    Wh[e] = np.nan
    lep = p4PtEtaPhiM(d['lep_pt'], d['lep_eta'], d['lep_phi'], np.zeros(n))
    Wl = lep + nu
    plus = np.asarray(d['lep_charge']) > 0
    fl = np.where(plus[:, None], nu, lep)
    ok = np.isfinite(chi2)
    with np.errstate(invalid='ignore', divide='ignore'):
        out.update(chi2=chi2, mtlep=_mass(tlep), mthad=_mass(thad), mjj=np.where(cat == 3, _mass(Wh), np.nan),
                   mtt=_mass(tlep + thad), nu_pz=nu[:, 3])
        msd = np.asarray(d['r4_jet_msoftdrop'], float)
        jet = p4PtEtaPhiM(d['r4_jet_pt'], d['r4_jet_eta'], d['r4_jet_phi'], np.nan_to_num(msd))
        yJ = 0.5 * np.log((jet[:, 0] + jet[:, 3]) / (jet[:, 0] - jet[:, 3]))
        yW = 0.5 * np.log((Wh[:, 0] + Wh[:, 3]) / (Wh[:, 0] - Wh[:, 3]))
        out['Wh_pt'] = np.where(cat == 1, d['r4_top3_btag_pt'], np.hypot(Wh[:, 1], Wh[:, 2]))
        out['Wh_y'] = np.where(cat == 1, yJ, yW)
        out['Wh_pt'], out['Wh_y'] = np.where(ok, out['Wh_pt'], np.nan), np.where(ok, out['Wh_y'], np.nan)
        lepT = lambda P: np.asarray(P).T
        pz = neutrino.solutions(lep[ok].T, *(np.asarray(d['met_pt'])[ok] * f(np.asarray(d['met_phi'])[ok])
                                              for f in (np.cos, np.sin)))
        out['complex'] = np.zeros(n, bool)
        out['complex'][ok] = pz[2]
        safe = lambda P, dflt: np.where(np.isfinite(P).all(1, keepdims=True), P, dflt)
        whS = safe(Wh, np.array([100., 30., 0., 20.]))
        fhS = safe(fh, np.array([30., 10., 25., 5.]))
        a = decayAngles(lepT(safe(thad, np.array([300., 0., 100., 50.]))), lepT(safe(tlep, np.array([300., 0., -100., 50.]))),
                        lepT(whS), lepT(safe(Wl, np.array([100., 0., -30., 20.]))), lepT(fhS),
                        lepT(safe(fl, np.array([30., 5., -20., 5.]))), ~plus)
        for (w, frame), (th, ph) in a.items():
            good = ok & ((w == 'l') | (cat == 3))
            out['%s_%s_c' % (w, frame)] = np.where(good, np.cos(th), np.nan)
            out['%s_%s_phi' % (w, frame)] = np.where(good, ph, np.nan)
        for w, t, W, good in (('h', thad, Wh, ok & (cat != 1)), ('l', tlep, Wl, ok)):
            q = spin.boost(lepT(safe(W, np.array([100., 30., 0., 20.]))),
                           lepT(safe(t, np.array([300., 0., 100., 50.])))[1:] /
                           lepT(safe(t, np.array([300., 0., 100., 50.])))[:1])[1:]
            q /= np.linalg.norm(q, axis=0)
            out['q%s_c' % w], out['q%s_phi' % w] = np.where(good, q[2], np.nan), np.where(good, np.arctan2(q[1], q[0]),
                                                                                         np.nan)
    out.update(cols)
    return out
