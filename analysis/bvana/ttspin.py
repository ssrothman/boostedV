"""Spin state of a tt pair at leading order, and of the W pair it decays into.

Production: rho_tt = (1/4) sum_{mu,nu} C_{mu nu} sigma_mu (x) sigma_nu (top (x) antitop, C_00 = 1, C_i0 and C_0j the
polarisations), with the spin axes (x, y, z) = (n, r, k) of the tt rest frame: k the top direction, r = (p - cos(Theta)
k)/sin(Theta) with p the beam (+z), n = r x k. LO coefficients: Afik and de Nova, arXiv:2003.02280, appendix.

Decay t -> W+ b with a massless b and a V-A vertex: the b is left-handed, so the top spin along the W direction q
fixes the W helicity along q: +1/2 -> lambda = 0 (amplitude m_t/m_W), -1/2 -> lambda = -1 (amplitude sqrt(2)). For
the antitop: +1/2 -> lambda = +1 (sqrt(2)), -1/2 -> lambda = 0 (m_t/m_W). The W pair state is
(K1 (x) K2) rho_tt (K1 (x) K2)^dagger with the top spins expressed in the triads of the two W (z = q).

A triad is an array (..., 3, 3) of rows (x, y, z). Spin-1 states are 3x3 matrices in the helicity order (+1, 0, -1)
of bvana.spin, W pair states 9x9 with the W+ as the outer index (bvana.joint.rho12).
"""
import numpy as np

from . import joint, spin

SIGMA = np.array([[[1, 0], [0, 1]], [[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])


def correlationLO(beta, cosTheta, gg):
    """C (..., 4, 4) of the LO production state for top velocity beta and production angle Theta in the tt rest
    frame; gg (bool array): gluon fusion, else quark-antiquark annihilation."""
    beta, c, gg = np.broadcast_arrays(np.asarray(beta, float), np.asarray(cosTheta, float), np.asarray(gg, bool))
    b2, s2 = beta ** 2, 1 - c ** 2
    s2T = 2 * c * np.sqrt(s2)
    g = np.sqrt(1 - b2)
    q = dict(A=2 - b2 * s2, rr=(2 - b2) * s2, nn=-b2 * s2, kk=2 * c ** 2 + b2 * s2, rk=g * s2T)
    h = 1 + s2 ** 2
    G = dict(A=1 + 2 * b2 * s2 - b2 ** 2 * h, rr=-(1 - b2 * (2 - b2) * h), nn=-(1 - 2 * b2 + b2 ** 2 * h),
             kk=-(1 - b2 * s2T ** 2 / 2 - b2 ** 2 * h), rk=g * b2 * s2T * s2)
    v = {k: np.where(gg, G[k], q[k]) for k in q}
    C = np.zeros(beta.shape + (4, 4))
    C[..., 0, 0] = 1
    C[..., 1, 1], C[..., 2, 2], C[..., 3, 3] = v['nn'] / v['A'], v['rr'] / v['A'], v['kk'] / v['A']
    C[..., 2, 3] = C[..., 3, 2] = v['rk'] / v['A']
    return C


def rhoTT(C):
    """The 4x4 density matrix of C (..., 4, 4)."""
    return np.einsum('...mn,mab,ncd->...acbd', C, SIGMA, SIGMA).reshape(C.shape[:-2] + (4, 4)) / 4


def decayMaps(mt, mW):
    """(K1, K2), shape (..., 3, 2): top spin (+1/2, -1/2) along the W direction -> W helicity (+1, 0, -1), for the top
    and for the antitop. mt and mW: one value for both sides, or a pair (top side, antitop side)."""
    pair = lambda m: m if isinstance(m, (tuple, list)) else (m, m)
    h1, h2 = [np.asarray(a, float) / np.asarray(b, float) for a, b in zip(pair(mt), pair(mW))]
    K1, K2 = np.zeros(h1.shape + (3, 2)), np.zeros(h2.shape + (3, 2))
    K1[..., 1, 0], K1[..., 2, 1] = h1, np.sqrt(2)
    K2[..., 0, 0], K2[..., 1, 1] = np.sqrt(2), h2
    return K1, K2


def wHelicityFractions(mt, mW, mb=0.0):
    """(F+, F0, F-), shape (3, ...): LO fractions of the W+ helicities (along the W direction in the top rest frame)
    in t -> W+ b with a V-A vertex and a b of mass mb; for the W- of the antitop F+ and F- swap. mb = 0 gives
    F+ = 0 and F0 = mt^2 / (mt^2 + 2 mW^2)."""
    mt, mW, mb = np.broadcast_arrays(*(np.asarray(m, float) for m in (mt, mW, mb)))
    p = np.sqrt(np.maximum((mt ** 2 - (mW + mb) ** 2) * (mt ** 2 - (mW - mb) ** 2), 0)) / (2 * mt)
    Eb = (mt ** 2 + mb ** 2 - mW ** 2) / (2 * mt)
    EW = mt - Eb
    # the left-chiral part of a b of helicity h scales as sqrt(Eb - 2hp); lambda = +1 needs h = +1/2, -1 needs -1/2
    g = np.stack([2 * (Eb - p), (2 * Eb * (EW ** 2 + p ** 2) + 4 * EW * p ** 2) / mW ** 2, 2 * (Eb + p)])
    return g / g.sum(axis=0)


def rhoWW(C, t1, t2, mt=172.5, mW=80.4, normalise=True):
    """W pair state (..., 9, 9) in the triads t1, t2 (z = the W direction in its parent's rest frame), given in the
    axes of C. Without normalisation the trace is the decay rate into these W directions (up to a constant)."""
    R1, R2 = np.zeros(t1.shape[:-2] + (4, 4)), np.zeros(t2.shape[:-2] + (4, 4))
    R1[..., 0, 0] = R2[..., 0, 0] = 1
    R1[..., 1:, 1:], R2[..., 1:, 1:] = t1, t2
    rho = rhoTT(np.einsum('...am,...mn,...bn->...ab', R1, C, R2))
    K1, K2 = decayMaps(mt, mW)
    K = np.einsum('...ia,...jb->...ijab', K1, K2)
    K = K.reshape(K.shape[:-4] + (9, 4))
    out = np.einsum('...ia,...ab,...jb->...ij', K, rho, K)
    if normalise:
        out = out / np.trace(out, axis1=-2, axis2=-1)[..., None, None]
    return out


def polarisationVectors(triad):
    """eps (..., 3 helicities, 3 components) of the triad: -(x + iy)/sqrt(2), z, (x - iy)/sqrt(2)."""
    x, y, z = triad[..., 0, :], triad[..., 1, :], triad[..., 2, :]
    return np.stack([-(x + 1j * y) / np.sqrt(2), z + 0j, (x - 1j * y) / np.sqrt(2)], axis=-2)


def rotation(tFrom, tTo):
    """D (..., 3, 3) with rho' = D rho D^dagger the state in the triad tTo of a spin-1 state rho in the triad tFrom."""
    return np.einsum('...ac,...bc->...ab', np.conj(polarisationVectors(tTo)), polarisationVectors(tFrom))


def rotateWW(rho, D1, D2):
    """The W pair state with each W rotated (rotation())."""
    D = np.einsum('...ia,...jb->...ijab', D1, D2)
    D = D.reshape(D.shape[:-4] + (9, 9))
    return np.einsum('...ia,...ab,...jb->...ij', D, rho, np.conj(D))


def triad(z, anchor):
    """Triad (n, 3, 3) with the given z (3, n) and x in the plane of z and anchor (3, n), on the side of anchor."""
    z = z / np.linalg.norm(z, axis=0)
    x = anchor - np.sum(anchor * z, axis=0) * z
    x = x / np.linalg.norm(x, axis=0)
    return np.stack([x, np.cross(z, x, axis=0), z]).transpose(2, 0, 1)


def angles(direction, t):
    """(theta, phi) of direction (3, n) in the triad t (n, 3, 3)."""
    c = np.einsum('nac,cn->an', t, direction / np.linalg.norm(direction, axis=0))
    return np.arccos(np.clip(c[2], -1, 1)), np.arctan2(c[1], c[0])


def kinematics(top, antitop, Wp, Wm, fp, fm):
    """Per-event quantities of a tt event from four-vectors (E, px, py, pz), shape (4, n): the tops, the W+ and W-
    and their decay fermions (pdgId > 0). Frames are reached by pure boosts, laboratory -> tt -> top -> W. Returns
    beta, cosTheta (top in the tt frame), basis (n, 3, 3): rows (n, r, k) in laboratory-aligned components, and for
    each W ('p', 'm') three-vectors in its rest frame: f (the fermion), q (the W direction in its parent's rest frame,
    equal to minus the parent's direction), tt and lab (minus the directions of the tt system and of the laboratory:
    the helicity axes of those frames), beam (the proton on the W's laboratory side)."""
    tt = top + antitop
    bTT = tt[1:] / tt[0]
    inTT = lambda P: spin.boost(P, bTT)
    t1 = inTT(top)
    k = t1[1:] / np.linalg.norm(t1[1:], axis=0)
    cT = k[2]
    p = np.array([0.0, 0.0, 1.0])[:, None]
    r = (p - cT * k) / np.sqrt(1 - cT ** 2)
    out = dict(beta=np.linalg.norm(t1[1:], axis=0) / t1[0], cosTheta=cT,
               basis=np.stack([np.cross(r, k, axis=0), r, k]).transpose(2, 0, 1))
    n = top.shape[1]
    rest = np.concatenate([np.ones((1, n)), np.zeros((3, n))])
    for key, parent, W, f in (('p', top, Wp, fp), ('m', antitop, Wm, fm)):
        bP = inTT(parent)
        bP = bP[1:] / bP[0]
        inP = lambda P: spin.boost(inTT(P), bP)
        WP = inP(W)
        bW = WP[1:] / WP[0]
        inW = lambda P: spin.boost(inP(P), bW)
        side = np.where(W[3] < 0, -1.0, 1.0)
        beam = np.concatenate([np.ones((1, n)), np.zeros((2, n)), side[None]])
        out[key] = dict(f=inW(f)[1:], q=WP[1:], tt=-inW(tt)[1:], lab=-inW(rest)[1:], beam=inW(beam)[1:])
    return out


def images(top, antitop, Wp, Wm, fp, fm):
    """The four-vectors of kinematics() for the CP image ('CP': particles and antiparticles exchanged, three-momenta
    reversed; the fermion of each W is the image of the other W's antifermion) and the naive-T image ('T': every
    three-momentum reversed) of the events."""
    P = lambda v: np.concatenate([v[:1], -v[1:]])
    return {'CP': (P(antitop), P(top), P(Wm), P(Wp), P(Wm - fm), P(Wp - fp)),
            'T': tuple(P(v) for v in (top, antitop, Wp, Wm, fp, fm))}


def minPartialTranspose(rho, d=3):
    """Smallest eigenvalue of the partial transpose (second subsystem) of a (d*d, d*d) matrix: negative only for an
    entangled state."""
    r = np.asarray(rho).reshape(d, d, d, d).transpose(0, 3, 2, 1).reshape(d * d, d * d)
    return np.linalg.eigvalsh((r + np.conj(r.T)) / 2)[0]


FRAMES = ('top', 'topBeam', 'pair', 'fixed', 'tt', 'lab')


def frameTriads(kin, frame):
    """Triads (n, 3, 3) of the W+ and the W- (laboratory-aligned components, in each W rest frame of kinematics()):
    'top': z = q, x toward the parent's direction in the tt frame (+k for the top, -k for the antitop);
    'topBeam': z = q, x toward the beam; 'pair': z = q, x toward the q of the other W; 'fixed': (n, r, k) for both; 'tt', 'lab': z = the helicity axis of that
    frame, x toward the beam."""
    out = []
    for key, sign in (('p', 1.0), ('m', -1.0)):
        d = kin[key]
        if frame == 'fixed':
            out.append(kin['basis'])
        elif frame == 'pair':
            out.append(triad(d['q'], kin['m' if key == 'p' else 'p']['q']))
        elif frame == 'top':
            out.append(triad(d['q'], sign * kin['basis'][:, 2].T))
        else:
            out.append(triad(d[{'topBeam': 'q', 'tt': 'tt', 'lab': 'lab'}[frame]], d['beam']))
    return out


def predictWW(kin, gg, triads, mt=172.5, mW=80.4):
    """LO W pair state (n, 9, 9), normalised per event, in the given triads (frameTriads) for events with the
    kinematics of kinematics(); gg: the probability of gluon fusion given the production kinematics (1 or 0, or
    True or False, for a known initial state). The two initial states are mixed with their decay rates into the
    event's W directions."""
    t0 = frameTriads(kin, 'top')
    inBasis = lambda t: np.einsum('nac,njc->naj', t, kin['basis'])
    p = np.asarray(gg, float)[:, None, None]
    rho = sum(w * rhoWW(correlationLO(kin['beta'], kin['cosTheta'], g), inBasis(t0[0]), inBasis(t0[1]), mt, mW,
                        normalise=False) for w, g in ((p, True), (1 - p, False)))
    rho = rho / np.trace(rho, axis1=-2, axis2=-1)[..., None, None]
    return rotateWW(rho, rotation(t0[0], triads[0]), rotation(t0[1], triads[1]))


def _kron():
    B = joint.basis()
    return np.einsum('aij,bkl->abikjl', B, B).reshape(9, 9, 9, 9)


def theta(rho):
    """Theta (..., 9, 9) of W pair states (..., 9, 9) (joint.thetaFromRho12 for arrays)."""
    K = _kron().reshape(81, 81).T
    pinv = np.linalg.pinv(np.vstack([K.real, K.imag]))
    v = np.asarray(rho).reshape(rho.shape[:-2] + (81,))
    return (np.concatenate([v.real, v.imag], axis=-1) @ pinv.T).reshape(rho.shape[:-2] + (9, 9))


ODD = [6, 7, 8]     # joint-basis indices of Delta, Re S, Im S: the rank-1 parameters, which need the fermion's sign


def measurable(oddPlus, oddMinus):
    """Mask (n, 9, 9) of the Theta components that can be measured when the rank-1 parameters of the W+ (W-) are
    available only where oddPlus (oddMinus) (bool, (n,)) is true."""
    keep = np.ones((len(oddPlus), 9, 9), bool)
    odd = np.isin(np.arange(9), ODD)
    keep &= ~(~np.asarray(oddPlus)[:, None, None] & odd[None, :, None])
    keep &= ~(~np.asarray(oddMinus)[:, None, None] & odd[None, None, :])
    return keep


def witness(th, keep=None, tol=1e-9):
    """(lam (n,), c (n, 9, 9)) for predicted states Theta (n, 9, 9): c is zero outside keep, sum_ab c_ab Theta_ab is
    non-negative for every separable state, and equals lam for the predicted state (lam < 0: the witness detects
    it). Dropping the rank-1 parameters of one W is a positive trace-preserving map on that W (the average with its
    time reversal), which keeps separable states separable; the witness is the projector on the lowest eigenvector
    of the partial transpose of the reduced operator (or of the operator itself where that is lower). Where the
    prediction is not detected (lam > -tol) c and lam are zero: the lowest eigenvector is then an arbitrary null
    vector of the prediction, which carries no information and depends on the linear-algebra build."""
    n = th.shape[0]
    K = _kron()
    k = np.ones(th.shape, bool) if keep is None else keep
    red = np.einsum('nab,abij->nij', th * k, K)
    pt = red.reshape(n, 3, 3, 3, 3).transpose(0, 1, 4, 3, 2).reshape(n, 9, 9)
    l1, v1 = np.linalg.eigh((red + red.conj().transpose(0, 2, 1)) / 2)
    l2, v2 = np.linalg.eigh((pt + pt.conj().transpose(0, 2, 1)) / 2)
    P1 = np.einsum('ni,nj->nij', v1[:, :, 0], v1[:, :, 0].conj())
    P2 = np.einsum('ni,nj->nij', v2[:, :, 0], v2[:, :, 0].conj())
    P2 = P2.reshape(n, 3, 3, 3, 3).transpose(0, 1, 4, 3, 2).reshape(n, 9, 9)
    W = np.where((l2[:, 0] < l1[:, 0])[:, None, None], P2, P1)
    lam = np.minimum(l1[:, 0], l2[:, 0])
    found = lam < -tol
    c = np.real(np.einsum('nij,abji->nab', W, K)) * k * found[:, None, None]
    return np.where(found, lam, 0.0), c


def secondMoments(pMinus=1.0, nTheta=24, nPhi=48):
    """T (9, 9, 9): integral of f_a f_c w_e over the decay angles (f the dual functions, w the basis densities of
    bvana.joint), so that E[f_a f_c] = sum_e theta_e T[a, c, e] for one boson."""
    x, wx = np.polynomial.legendre.leggauss(nTheta)
    phi = (np.arange(nPhi) + 0.5) * 2 * np.pi / nPhi
    T, P = np.meshgrid(np.arccos(x), phi, indexing='ij')
    wgt = np.outer(wx, np.full(nPhi, 2 * np.pi / nPhi))
    f, w = joint.dualFunctions(T, P, pMinus), joint.basisDensities(T, P, pMinus)
    return np.einsum('aij,cij,eij,ij->ace', f, f, w, wgt)


def witnessVariance(c, th, T=None):
    """Variance (n,) of the single-event estimator sum_ab c_ab f_a f_b for events whose state is Theta th (n, 9, 9)."""
    T = secondMoments() if T is None else T
    second = np.empty(len(c))
    for lo in range(0, len(c), 5000):
        cc, tt = c[lo:lo + 5000], th[lo:lo + 5000]
        left = np.einsum('nab,ace->nbce', cc, T)
        right = np.einsum('ncd,nef,bdf->ncbe', cc, tt, T)
        second[lo:lo + 5000] = np.einsum('nbce,ncbe->n', left, right)
    return second - np.sum(c * th, axis=(1, 2)) ** 2


def witnessOperator(c):
    """O (n, 9, 9) with Tr(O rho) = sum_ab c_ab Theta_ab(rho) for every W pair state rho."""
    B = joint.basis()
    dual = np.einsum('ab,bij->aij', np.linalg.inv(np.einsum('aij,bji->ab', B, B).real), B)
    return np.einsum('nab,aij,bkl->nikjl', c, dual, dual).reshape(-1, 9, 9)


def tightProduct(O, rng, starts=4, iterations=40):
    """Product states |a>|b> (two arrays (n, 3)) minimising <ab|O|ab>, and the minimum (n,): alternating lowest
    eigenvectors from several random starts. For a witness the minimum is its tightness (0: a separable state on
    its boundary)."""
    n = O.shape[0]
    O4 = O.reshape(n, 3, 3, 3, 3)
    best = [None, None, np.full(n, np.inf)]
    for _ in range(starts):
        a = rng.normal(size=(n, 3)) + 1j * rng.normal(size=(n, 3))
        a /= np.linalg.norm(a, axis=1)[:, None]
        for _ in range(iterations):
            OB = np.einsum('ni,nikjl,nj->nkl', a.conj(), O4, a)
            b = np.linalg.eigh((OB + OB.conj().transpose(0, 2, 1)) / 2)[1][:, :, 0]
            OA = np.einsum('nk,nikjl,nl->nij', b.conj(), O4, b)
            val, vec = np.linalg.eigh((OA + OA.conj().transpose(0, 2, 1)) / 2)
            a = vec[:, :, 0]
        better = val[:, 0] < best[2]
        best = [np.where(better[:, None], x, y) if y is not None else x for x, y in ((a, best[0]), (b, best[1]))] + \
            [np.minimum(val[:, 0], best[2])]
    return best


def sampleDecay(rho, rng, pMinus=1.0):
    """Decay angles (theta, phi), one pair per state of rho (n, 3, 3), drawn from spin.decayDistribution."""
    n = rho.shape[0]
    theta, phi = np.empty(n), np.empty(n)
    todo = np.arange(n)
    bound = 3 / (4 * np.pi) * np.linalg.eigvalsh(rho)[:, -1]
    d = spin.d1
    while len(todo):
        t, p = np.arccos(rng.uniform(-1, 1, len(todo))), rng.uniform(-np.pi, np.pi, len(todo))
        lam = np.array([1, 0, -1])[:, None]
        D = np.exp(-1j * lam * p)[:, None] * d(t)                       # [l][s][n]
        dens = sum(P * np.real(np.einsum('in,nij,jn->n', np.conj(D[:, si]), rho[todo], D[:, si]))
                   for si, P in ((0, 1 - pMinus), (2, pMinus))) * 3 / (4 * np.pi)
        ok = rng.uniform(0, 1, len(todo)) * bound[todo] < dens
        theta[todo[ok]], phi[todo[ok]] = t[ok], p[ok]
        todo = todo[~ok]
    return theta, phi


def reduced(rho):
    """The single-W states (rho1, rho2), each (..., 3, 3), of W pair states (..., 9, 9)."""
    r = rho.reshape(rho.shape[:-2] + (3, 3, 3, 3))
    return np.einsum('...ikjk->...ij', r), np.einsum('...kikj->...ij', r)


def sampleHelicities(rho, rng):
    """Helicity indices (i1, i2) of the two W, one pair per state of rho (n, 9, 9), drawn from its diagonal: the
    classically correlated state with the populations of rho and no coherence."""
    p = np.real(np.einsum('nii->ni', rho))
    idx = (rng.uniform(0, 1, len(p))[:, None] > np.cumsum(p, axis=1) / p.sum(axis=1)[:, None]).sum(axis=1)
    idx = np.minimum(idx, 8)
    return idx // 3, idx % 3

