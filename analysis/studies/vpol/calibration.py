"""WP3 C1: the production state of a W measured through its hadronic and its leptonic decay, at the hard process.

Per W charge, frame ('lab', 'top') and bin of the W's kinematics: the W's state over all events (rho_0), over the
events where it decays hadronically and the partner side passes its cuts (rho_H), and where it decays leptonically
and the partner passes (rho_L); and the same with the tt spin correlation scaled by kappa (chain density with the
correlation block of C times kappa, reweighted event by event). Two estimators of every state: 'meas', the dual
functions of the W's own decay angles; 'pred', the LO state of the W given the event's W directions and the partner's
decay angles (no decay-angle noise of the W itself). Errors are linearised (influence functions) from per-chunk sums,
so that chunks merge exactly (accumulate, merge, combo).
"""
import numpy as np
from scipy import sparse

from bvana import joint, kinematics, polar, ttspin

import lheTruth

COLUMNS = ['%s_%s' % (p, c) for p in lheTruth.PARTS for c in ('E', 'px', 'py', 'pz')] + \
    ['Wh_id', 'weight', 'in1_id', 'in2_id']
LEP_PT, LEP_ETA = 30.0, 2.4        # the LHE record has no lepton flavour: one proxy for the e and mu thresholds
JET_PT, JET_ETA, JET_DR = 30.0, 2.5, 0.4
BOOSTED_PT, BOOSTED_ETA, BOOSTED_DR = 200.0, 2.4, 0.8    # the AK8 candidate of records.genSelection
TOP_PT, TOP_ETA, TOP_DR = 400.0, 2.4, 0.8
PARTNERS = ('either', 'resolved', 'eitherOrTop', 'noDeltaR', 'bOnly')
W_ETA = 2.4
KAPPAS = (0.0, 0.5, 1.0)
FRAMES = ('lab', 'top')
ESTIMATORS = ('meas', 'pred', 'predF')     # predF: top frame only
CHARGES = (1, -1)
BINNINGS = {'all': None,
            'pt': np.array([0, 100, 200, 300, 450, np.inf]),
            'absy': np.array([0, 0.8, 1.6, 2.4]),
            'mtt': np.array([0, 400, 500, 700, np.inf])}
GRID = (np.array([0, 100, 200, 300, np.inf]), np.array([0, 0.8, 1.6, 2.4]), np.array([0, 450, 600, np.inf]))
# event categories per W charge: (mode, partner pass) = (had, fail), (had, pass), (lep, fail), (lep, pass)
NCAT = 4
SELECTIONS = {'0': (0, 1, 2, 3), 'had': (0, 1), 'lep': (2, 3), 'H': (1,), 'L': (3,)}
DEFECTS = (None, 'swap', 'kappa2', 'labtriads')
THETA = polar.THETA


def passes(P, ptMin, etaMax):
    pt, eta, _, _ = kinematics.ptEtaPhiM(P)
    return (pt > ptMin) & (np.abs(eta) < etaMax)


def deltaR(P, Q):
    _, e1, p1, _ = kinematics.ptEtaPhiM(P)
    _, e2, p2, _ = kinematics.ptEtaPhiM(Q)
    return kinematics.deltaR(e1, p1, e2, p2)


def fourVectors(d, sl=slice(None)):
    """(top, antitop, W+, W-, f+, f-) (4, n) each, the gg flag and whether the W+ decays hadronically; f = the fermion
    of pdgId > 0 (for the W+: the up-type quark or the neutrino; for the W-: the down-type quark or the lepton)."""
    P = {k: lheTruth.p4(d, k)[:, sl] for k in lheTruth.PARTS}
    hadPlus = d['Wh_id'][sl] > 0
    pick = lambda a, b: np.where(hadPlus, P[a], P[b])  # noqa: E731
    gg = (d['in1_id'][sl] == 21) & (d['in2_id'][sl] == 21)
    return (pick('th', 'tl'), pick('tl', 'th'), pick('Wh', 'Wl'), pick('Wl', 'Wh'), pick('Wh_f', 'Wl_f'),
            pick('Wl_f', 'Wh_f')), gg, hadPlus


def partnerPass(V, hadPlus, partner='either'):
    """Whether the partner side of each W passes its cuts, as {charge: (n,) bool}. The partner of a hadronic W is
    leptonic (its charged lepton and its b cut), that of a leptonic W hadronic: its b cut and its quarks, by
    `partner`: 'resolved' (two quarks above the jet thresholds, Delta R(q, q') > JET_DR); 'either' (resolved, or
    merged: the W above the boosted thresholds with both quarks within BOOSTED_DR of it and its b beyond BOOSTED_DR);
    'eitherOrTop' ('either', or a boosted top: the top above TOP_PT, |eta| < TOP_ETA, its quarks and b within TOP_DR of
    it, without the b cut); 'noDeltaR' (both quarks above the jet thresholds); 'bOnly' (the b cut alone)."""
    if partner not in PARTNERS:
        raise ValueError(partner)
    top, antitop, Wp, Wm, fp, fm = V
    out = {}
    for s, (Wo, fo, parent) in ((1, (Wm, fm, antitop)), (-1, (Wp, fp, top))):
        bq = parent - Wo
        b = passes(bq, JET_PT, JET_ETA)
        # the charged lepton of a leptonic W- is its fermion, of a leptonic W+ its antifermion
        lep = passes(fo if s == 1 else Wo - fo, LEP_PT, LEP_ETA)
        q1, q2 = fo, Wo - fo
        quarks = passes(q1, JET_PT, JET_ETA) & passes(q2, JET_PT, JET_ETA)
        if partner == 'bOnly':
            quarks = np.ones_like(quarks)
        elif partner != 'noDeltaR':
            quarks &= deltaR(q1, q2) > JET_DR
        if partner in ('either', 'eitherOrTop'):
            quarks |= (passes(Wo, BOOSTED_PT, BOOSTED_ETA) & (deltaR(q1, Wo) < BOOSTED_DR) &
                       (deltaR(q2, Wo) < BOOSTED_DR) & (deltaR(bq, Wo) > BOOSTED_DR))
        hadThis = hadPlus if s == 1 else ~hadPlus
        out[s] = b & np.where(hadThis, lep, quarks)
        if partner == 'eitherOrTop':
            out[s] |= ~hadThis & (passes(parent, TOP_PT, TOP_ETA) & (deltaR(q1, parent) < TOP_DR) &
                                  (deltaR(q2, parent) < TOP_DR) & (deltaR(bq, parent) < TOP_DR))
    return out


def chainRho(kin, gg, masses, triads, kappa):
    """Unnormalised W pair state (n, 9, 9) of the tt chain with the correlation block of the LO C times kappa, in the
    triads (W+, W-); its trace is the rate into the two W directions."""
    C = ttspin.correlationLO(kin['beta'], kin['cosTheta'], gg).copy()
    C[..., 1:, 1:] *= kappa
    t0 = ttspin.frameTriads(kin, 'top')
    inBasis = lambda t: np.einsum('nac,njc->naj', t, kin['basis'])  # noqa: E731
    rho = ttspin.rhoWW(C, inBasis(t0[0]), inBasis(t0[1]), masses[0], masses[1], normalise=False)
    return ttspin.rotateWW(rho, ttspin.rotation(t0[0], triads[0]), ttspin.rotation(t0[1], triads[1]))


def chainTheta(kin, gg, masses, triads, kappas=KAPPAS, defect=None):
    """{kappa: unnormalised Theta (n, 9, 9)} of chainRho; linear in kappa, so built from kappa = 0 and 1.
    defect 'kappa2': kappa applied as kappa^2 (a planted defect of the validation)."""
    th0 = ttspin.theta(chainRho(kin, gg, masses, triads, 0.0))
    th1 = ttspin.theta(chainRho(kin, gg, masses, triads, 1.0))
    eff = lambda k: k * k if defect == 'kappa2' else k  # noqa: E731
    return {k: th0 + eff(k) * (th1 - th0) for k in kappas}


def prepare(d, sl=slice(None), defect=None, partner='either'):
    """Per-event quantities of the LHE rows sl: weights, categories (partnerPass with `partner`), bin variables, and
    for each charge, frame and estimator the per-kappa (x (n, K, 8), u (n, K)) of the W's state; plus the correlation
    test inputs."""
    V, gg, hadPlus = fourVectors(d, sl)
    top, antitop, Wp, Wm, fp, fm = V
    w = np.asarray(d['weight'][sl], dtype=float)
    kin = ttspin.kinematics(*V)
    mass = kinematics.mass
    masses = ((mass(top), mass(antitop)), (mass(Wp), mass(Wm)))
    part = partnerPass(V, hadPlus, partner)
    out = dict(w=w, mtt=mass(top + antitop), n=len(w))
    for s, W in ((1, Wp), (-1, Wm)):
        pt, eta, _, _ = kinematics.ptEtaPhiM(W)
        hadThis = hadPlus if s == 1 else ~hadPlus
        out[s] = dict(pt=pt, absy=np.abs(kinematics.rapidity(W)), fid=np.abs(eta) < W_ETA,
                      cat=np.where(hadThis, 0, 2) + part[s].astype(int))
    K = len(KAPPAS)
    weightTriads = ttspin.frameTriads(kin, 'lab' if defect == 'labtriads' else 'top')
    topTriads = ttspin.frameTriads(kin, 'top')
    for frame in FRAMES:
        tr = ttspin.frameTriads(kin, frame)
        ang = [ttspin.angles(kin[k]['f'], t) for k, t in zip('pm', tr)]
        bd = [joint.basisDensities(*a, 1.0) for a in ang]               # (9, n) each
        Th = chainTheta(kin, gg, masses, tr, defect=defect)
        if frame == 'top':
            # the event weight p_kappa / p_1 at the true decay angles (frame-independent: the top triads)
            wa = [joint.basisDensities(*ttspin.angles(kin[k]['f'], t), 1.0) for k, t in zip('pm', weightTriads)]
            if defect == 'swap':
                wa = wa[::-1]
            Tw = Th if defect != 'labtriads' else chainTheta(kin, gg, masses, topTriads, defect=None)
            p = np.array([np.einsum('an,nab,bn->n', wa[0], Tw[k], wa[1]) for k in KAPPAS])   # (K, n)
            out['p1min'] = float(p[-1].min()) if p.shape[1] else np.inf
            out['wk'] = p / p[-1]
            # the prediction of the correlation test from the chain density at each kappa directly, independent
            # of the (possibly defective) weights
            direct = {k: ttspin.theta(chainRho(kin, gg, masses, tr, k)) for k in KAPPAS}
            out['corr'] = correlationInputs(ang, direct, out['wk'], w)
        for s in CHARGES:
            i = 0 if s == 1 else 1
            duals = joint.dualFunctions(*ang[i], 1.0)[1:].T             # (n, 8)
            xm = np.repeat(duals[:, None, :], K, axis=1)
            o = bd[1 - i]
            num = np.stack([np.einsum('nab,bn->na', Th[k], o) if i == 0 else np.einsum('nba,bn->na', Th[k], o)
                            for k in KAPPAS], axis=1)                     # (n, K, 9)
            xp = num[..., 1:] / num[..., :1]
            out[s][(frame, 'meas')] = (xm, None)
            out[s][(frame, 'pred')] = (xp, num[..., 0] / num[:, -1:, 0])
            if frame == 'top':
                # minus the LO helicity fractions at the event's own masses: the exact null holds at fixed masses,
                # and the partner cuts select production kinematics that correlate with the masses
                F = ttspin.wHelicityFractions(masses[0][i], masses[1][i])            # (F+, F0, F-) of the W+
                fv = np.zeros((len(w), 8))
                fv[:, THETA.index('rho_00')] = F[1]
                fv[:, THETA.index('Delta')] = (F[0] - F[2]) * s
                out[s][(frame, 'predF')] = (xp - fv[:, None, :], num[..., 0] / num[:, -1:, 0])
    for s in CHARGES:
        for key in list(out[s]):
            if isinstance(key, tuple):
                x, rel = out[s][key]
                u = w[:, None] * (out['wk'].T if rel is None else rel)
                out[s][key] = (x, u)
    return out


def correlationInputs(ang, Th, wk, w):
    """Per-event inputs of the correlation test in the frame of ang: X = f_a(O1) f_b(O2) (n, 64) of the true angles
    with the weights w p_kappa / p_1, and the predicted normalised Theta_ab (n, K, 64) with the weights
    w tr_kappa / tr_1 (no decay-angle noise)."""
    f1, f2 = [joint.dualFunctions(*a, 1.0)[1:] for a in ang]
    X = (f1[:, None] * f2[None, :]).reshape(64, -1).T
    tr = np.stack([Th[k][:, 0, 0] for k in KAPPAS], axis=1)
    P = np.stack([(Th[k][:, 1:, 1:] / Th[k][:, :1, :1]).reshape(-1, 64) for k in KAPPAS], axis=1)
    return dict(X=X, uX=w[:, None] * wk.T, P=P, uP=w[:, None] * tr / tr[:, -1:])


def binIndex(binning, ev, sgn, mtt):
    """Bin of each event for the W of charge sgn (-1: outside), for the binning name or 'grid'; a name ending in
    '_nofid' without the fiducial cut on the W (the exact null of the top-frame diagonal needs the W's direction
    integrated over)."""
    v = ev[sgn]
    fid = v['fid']
    if binning.endswith('_nofid'):
        binning, fid = binning[:-len('_nofid')], np.ones_like(fid)
    if binning == 'all':
        idx = np.zeros(len(mtt), int)
    elif binning == 'grid':
        e = GRID
        ii = [np.searchsorted(edges, x, side='right') - 1 for edges, x in zip(e, (v['pt'], v['absy'], mtt))]
        ok = np.all([(i >= 0) & (i < len(edges) - 1) for i, edges in zip(ii, e)], axis=0)
        idx = np.where(ok, (ii[0] * (len(e[1]) - 1) + ii[1]) * (len(e[2]) - 1) + ii[2], -1)
    else:
        edges = BINNINGS[binning]
        x = mtt if binning == 'mtt' else v[binning]
        idx = np.searchsorted(edges, x, side='right') - 1
        idx = np.where((idx >= 0) & (idx < len(edges) - 1), idx, -1)
    return np.where(fid, idx, -1)


def nBins(binning):
    binning = binning.replace('_nofid', '')
    if binning == 'all':
        return 1
    if binning == 'grid':
        return int(np.prod([len(e) - 1 for e in GRID]))
    return len(BINNINGS[binning]) - 1


def _rowSums(idx, nCells, cols):
    """Sums of the rows of cols (n, ...) per cell idx (n,) (idx < 0 dropped), shape (nCells, ...)."""
    ok = idx >= 0
    flat = cols[ok].reshape(ok.sum(), -1)
    M = sparse.csr_matrix((np.ones(ok.sum()), (idx[ok], np.arange(ok.sum()))), shape=(nCells, ok.sum()))
    return np.asarray(M @ flat).reshape((nCells,) + cols.shape[1:])


def momentSums(x, u):
    """Per-event moment columns of (x (n, K, P), u (n, K)) whose sums give means and linearised covariances of every
    combination of weighted means: u, u x, u u', u u' x, u u' x x' (elementwise in the parameter)."""
    uu = u[:, :, None] * u[:, None, :]
    return dict(S1=u, Sx=u[..., None] * x, Suu=uu, Suux=uu[..., None] * x[:, :, None, :],
                Suuxx=uu[..., None] * x[:, :, None, :] * x[:, None, :, :])


def accumulate(ev, sums=None, binnings=('all', 'pt', 'absy', 'mtt', 'grid', 'all_nofid', 'mtt_nofid')):
    """Adds the moment sums of the prepared chunk ev to sums {(charge, frame, estimator, binning): {name: (bins, NCAT,
    ...)}} and the correlation-test sums; returns sums."""
    sums = {} if sums is None else sums
    for s in CHARGES:
        cat = ev[s]['cat']
        for b in binnings:
            nb = nBins(b)
            idx = binIndex(b, ev, s, ev['mtt'])
            cell = np.where(idx >= 0, idx * NCAT + cat, -1)
            for key in (k for k in ev[s] if isinstance(k, tuple)):
                x, u = ev[s][key]
                acc = sums.setdefault((s,) + key + (b,), {})
                for name, cols in momentSums(x, u).items():
                    r = _rowSums(cell, nb * NCAT, cols).reshape((nb, NCAT) + cols.shape[1:])
                    acc[name] = acc.get(name, 0) + r
    c = ev['corr']
    allIdx = np.zeros(ev['n'], int)
    cs = sums.setdefault('corr', {})
    X, uX, P, uP = c['X'], c['uX'], c['P'], c['uP']
    cols = dict(uX=uX, uP=uP, uXX=uX[..., None] * X[:, None, :], uPP=uP[..., None] * P,
                uXuX=uX ** 2, uPuP=uP ** 2, uXuP=uX * uP,
                uXuXX=(uX ** 2)[..., None] * X[:, None, :], uPuPP=(uP ** 2)[..., None] * P,
                uXuPX=(uX * uP)[..., None] * X[:, None, :], uXuPP=(uX * uP)[..., None] * P,
                uXuXXX=(uX ** 2)[..., None] * (X ** 2)[:, None, :], uPuPPP=(uP ** 2)[..., None] * P ** 2,
                uXuPXP=(uX * uP)[..., None] * X[:, None, :] * P)
    for name, col in cols.items():
        cs[name] = cs.get(name, 0) + _rowSums(allIdx, 1, col)[0]
    d = sums.setdefault('diag', {})
    d['n'] = d.get('n', 0) + ev['n']
    d['sw'] = d.get('sw', 0) + ev['w'].sum()
    d['swk'] = d.get('swk', 0) + (ev['w'][:, None] * ev['wk'].T).sum(axis=0)
    d['swk2'] = d.get('swk2', 0) + (ev['w'][:, None] * ev['wk'].T ** 2).sum(axis=0)
    d['p1min'] = min(d.get('p1min', np.inf), ev['p1min'])
    return sums


def flatten(sums):
    """The sums as a flat dict of arrays (for np.savez); unflatten inverts it."""
    out = {}
    for key, acc in sums.items():
        k = key if isinstance(key, str) else '|'.join(str(x) for x in key)
        for name, v in acc.items():
            out['%s|%s' % (k, name)] = np.asarray(v)
    return out


def unflatten(flat):
    sums = {}
    for key, v in flat.items():
        parts = key.split('|')
        k = parts[0] if len(parts) == 2 else (int(parts[0]),) + tuple(parts[1:-1])
        sums.setdefault(k, {})[parts[-1]] = np.asarray(v)
    return sums


def merge(flats):
    """Sum of several flattened sums (chunks); 'p1min' by minimum."""
    out = {}
    for f in flats:
        for k, v in f.items():
            if k.endswith('|p1min'):
                out[k] = np.minimum(out[k], v) if k in out else v
            else:
                out[k] = out[k] + v if k in out else v
    return out


def combo(acc, terms):
    """(value (bins, P), sigma (bins, P)) of sum_t c_t m_t, m_t the weighted mean over the categories cats_t at kappa
    index v_t; terms = [(c, cats, v), ...]; linearised error over independent events."""
    means = []
    for c, cats, v in terms:
        cats = list(cats)
        U = acc['S1'][:, cats, v].sum(axis=1)
        means.append(acc['Sx'][:, cats, v].sum(axis=1) / U[:, None])
    val = sum(c * m for (c, _, _), m in zip(terms, means))
    var = 0
    for (c1, cats1, v1), m1 in zip(terms, means):
        U1 = acc['S1'][:, list(cats1), v1].sum(axis=1)
        for (c2, cats2, v2), m2 in zip(terms, means):
            common = sorted(set(cats1) & set(cats2))
            if not common:
                continue
            U2 = acc['S1'][:, list(cats2), v2].sum(axis=1)
            sxx = acc['Suuxx'][:, common, v1, v2].sum(axis=1)
            sx1 = acc['Suux'][:, common, v1, v2].sum(axis=1)       # sum u1 u2 x(v1)
            sx2 = acc['Suux'][:, common, v2, v1].sum(axis=1)       # sum u1 u2 x(v2)
            suu = acc['Suu'][:, common, v1, v2].sum(axis=1)[:, None]
            cross = sxx - sx1 * m2 - m1 * sx2 + m1 * m2 * suu
            var = var + c1 * c2 * cross / (U1 * U2)[:, None]
    return val, np.sqrt(np.maximum(var, 0))


def selectionMean(acc, sel, k):
    return combo(acc, [(1.0, SELECTIONS[sel], k)])


def correlationTest(cs):
    """Per kappa: (measured Theta_ab (64,), predicted (64,), sigma of the difference (64,)) of the correlation test."""
    out = []
    for k in range(len(KAPPAS)):
        UX, UP = cs['uX'][k], cs['uP'][k]
        mX, mP = cs['uXX'][k] / UX, cs['uPP'][k] / UP
        vX = (cs['uXuXXX'][k] - 2 * mX * cs['uXuXX'][k] + mX ** 2 * cs['uXuX'][k]) / UX ** 2
        vP = (cs['uPuPPP'][k] - 2 * mP * cs['uPuPP'][k] + mP ** 2 * cs['uPuP'][k]) / UP ** 2
        cXP = (cs['uXuPXP'][k] - mP * cs['uXuPX'][k] - mX * cs['uXuPP'][k] + mX * mP * cs['uXuP'][k]) / (UX * UP)
        out.append((mX, mP, np.sqrt(np.maximum(vX + vP - 2 * cXP, 0))))
    return out


def chi2p(z):
    from scipy import stats
    z = np.asarray(z, float).ravel()
    z = z[np.isfinite(z)]
    c = float(np.sum(z ** 2))
    return c, len(z), float(stats.chi2.sf(c, len(z)))



def designMatrix(t, offset=True):
    """X (B, P, Q) of the linear calibration model y_b = dc + M t_b (P parameters per bin): columns dc (P, if offset)
    and vec(M) in column-major order, vec(M t) = (t^T kron I) vec(M)."""
    B, P = t.shape
    I = np.eye(P)
    blocks = [np.repeat(I[None], B, axis=0)] if offset else []
    blocks.append(np.einsum('bj,ik->bijk', t, I).reshape(B, P, P * P))
    return np.concatenate(blocks, axis=2)


def calibrationFisher(t, var, offset=True):
    """Fisher information (Q, Q) of (dc, vec M) from bins with states t (B, P) and noise variances var (B, P) of
    y_b = u_b - t_b (independent parameters)."""
    X = designMatrix(t, offset)
    return np.einsum('bpq,bp,bpr->qr', X, 1 / var, X)


def glsFit(t, y, var, offset=True):
    """(dc, vec M) by generalised least squares of y (B, P), and its covariance."""
    X = designMatrix(t, offset)
    F = np.einsum('bpq,bp,bpr->qr', X, 1 / var, X)
    C = np.linalg.inv(F)
    return C @ np.einsum('bpq,bp,bp->q', X, 1 / var, y), C


def leaveOneOutSigma(t, var, offset=True):
    """sigma (B, P) of the model's prediction dc + M t_b for each bin b from the fit of the other bins: the
    calibration uncertainty of a bin whose data are not in the fit."""
    X = designMatrix(t, offset)
    out = np.empty(t.shape)
    for b in range(len(t)):
        k = np.arange(len(t)) != b
        _, C = glsFit(t[k], np.zeros_like(t[k]), var[k], offset)
        out[b] = np.sqrt(np.einsum('pq,qr,pr->p', X[b], C, X[b]))
    return out


def absorbed(t, var, delta, sigma, at=None, offset=True):
    """The part dc + M t of a shift delta (B, P) of the y_b of the fit that the fit takes into (dc, M), at the states
    t (or at the states `at` (A, P)), and its sigma when delta carries independent noise of sigma (B, P):
    (value (A, P), sigma (A, P))."""
    X = designMatrix(t, offset)
    C = np.linalg.inv(np.einsum('bpq,bp,bpr->qr', X, 1 / var, X))
    G = np.einsum('qr,bpr,bp->qbp', C, X, 1 / var)
    L = np.einsum('apq,qbr->apbr', X if at is None else designMatrix(at, offset), G)
    return np.einsum('apbr,br->ap', L, delta), np.sqrt(np.einsum('apbr,br->ap', L ** 2, sigma ** 2))


def residualChi2(t, var, delta, sigma, rng, nDraws=500, offset=True):
    """The residual delta - (dc + M t) that the fit of a shift delta (B, P) of the y_b leaves, in units of the
    independent noise sigma (B, P) of delta: its chi2 and rms over the bins per parameter, and the same for nDraws
    shifts drawn from that noise alone (the distribution without structure), as {'chi2', 'rms': (P,),
    'chi2Noise', 'rmsNoise': (nDraws, P)}."""
    def resid(d):
        return absorbed(t, var, d, sigma, offset=offset)[0] - d
    r = resid(delta)
    rn = np.array([resid(z) for z in rng.normal(size=(nDraws,) + delta.shape) * sigma])
    return dict(chi2=((r / sigma) ** 2).sum(0), rms=np.sqrt((r ** 2).mean(0)), chi2Noise=((rn / sigma) ** 2).sum(1),
                rmsNoise=np.sqrt((rn ** 2).mean(1)))
