"""Selection, efficiency and reconstruction tools of the Vpol_tt_semi WP4 cards (planning/wp4.md).

- contained: whether both massless decay products of a W lie within R of its direction in (y, phi);
- momentShift: Delta_a = E_sel[Y_a] - E_all[Y_a], the selection's bias of the l <= 2 moments (spin.testFunctions);
- productFit, productTest: the binomial product model eps_ij = a_i b_j of a selection in cells of two angles, its
  deviance and the parametric-bootstrap p-value (the non-factorisation test of card A);
- assign: the chi2 assignment of the b jets, the neutrino root and (resolved) the W jet pair (card B);
- migration: the response matrix of two binnings with its purity and stability;
- categories: the exclusive boosted-top, boosted-W and resolved categories of card A on WP4 records (wp4Records.py).
Four-vectors are (E, px, py, pz).
"""
import itertools

import numpy as np
from scipy.optimize import minimize

from bvana import neutrino, polar, spin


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


def momentShift(theta, phi, sel, weights=None):
    """Delta_a (9,) = weighted mean of spin.testFunctions over the selected events minus that over all events."""
    Y = spin.testFunctions(theta, phi)
    w = np.ones(len(theta)) if weights is None else np.asarray(weights, dtype=float)
    sel = np.asarray(sel, dtype=bool)
    return (Y[:, sel] @ w[sel]) / w[sel].sum() - (Y @ w) / w.sum()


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


def productTest(N, K, nboot=200, rng=None):
    """(D, p, P, pTail): deviance of the product model, its p-value from nboot parametric-bootstrap replicas
    (K ~ Binomial(N, P) refitted), which counts cells pinned at 0 or 1 correctly, the fitted P, and pTail, the p-value
    of a scaled chi2 matched to the mean and variance of the replicas' deviances, for levels below 1/(1 + nboot)."""
    from scipy.stats import chi2
    rng = np.random.default_rng(rng)
    P = productFit(N, K)
    D = deviance(N, K, P)
    Nint = np.asarray(N).astype(int)
    Db = np.array([deviance(N, Kb, productFit(N, Kb)) for Kb in (rng.binomial(Nint, P) for _ in range(nboot))])
    m, v = Db.mean(), Db.var(ddof=1)
    return D, (1 + np.sum(Db >= D)) / (1 + nboot), P, chi2.sf(D * 2 * m / v, 2 * m * m / v)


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


BWP = 0.1272      # UParTAK4 medium working point, 2024 (BTV correctionlib 2026-10-20)


def p4PtEtaPhiM(pt, eta, phi, m):
    """(..., 4) four-vectors from arrays of equal shape."""
    pz = pt * np.sinh(eta)
    return np.stack([np.sqrt(pt * pt + pz * pz + m * m), pt * np.cos(phi), pt * np.sin(phi), pz], axis=-1)


def categories(d, sigma, bwp=BWP, jetPt=30.0, nb=2, nJets=6, chunk=20000):
    """Card A categories on WP4 records d (mapping of arrays): masks 'T', 'W', 'R' (exclusive, in this priority) and
    the resolved chi2 assignment 'assign' (assign() over the nJets highest-pT AK4 jets above jetPt and Delta R > 0.4 from
    the lepton, 'jets' indexing that pT order, 'order' (n, nJets) the record columns of that order; filled for the
    events that can enter R, -1 / nan elsewhere). b candidates: the b-tagged jets, and in R1b (nb = 1) events with one
    tag also the untagged jet with the highest score; W-jet candidates: every jet (distinct from the two b).
    T: the round-4 AK8 candidate pT > 400, m_SD 140-220, its three-subjet W pair (without the most b-like subjet) mass
       60-100, a b tag outside the AK8 jet. W: m_SD 65-105, no b tag within Delta R 0.8 of it, one outside.
    R: at least four AK4 jets, nb b tags, the chi2 W pair mass 60-100."""
    has = np.asarray(d['r4_has'], bool)
    n = len(has)
    with np.errstate(invalid='ignore'):
        bOut = has & (d['r4_bScore1'] > bwp)
        msd = d['r4_jet_msoftdrop']
        T = bOut & (d['r4_jet_pt'] > 400) & (msd > 140) & (msd < 220) & (d['r4_top3_btag_mass'] > 60) & \
            (d['r4_top3_btag_mass'] < 100)
        W = bOut & ~T & (msd > 65) & (msd < 105) & ~(d['r4_bScoreIn'] > bwp)
        eta, phi = np.asarray(d['ak4_eta'], float), np.asarray(d['ak4_phi'], float)
        dphi = (phi - np.asarray(d['lep_phi'])[:, None] + np.pi) % (2 * np.pi) - np.pi
        clean = np.hypot(eta - np.asarray(d['lep_eta'])[:, None], dphi) > 0.4
        ptAll = np.asarray(d['ak4_pt'], float)
        okAll = (ptAll > jetPt) & clean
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
    return dict(T=T, W=W, R=R, assign=out, order=order)
