"""How a parton shower moves the products of a decayed resonance when the resonance recoils: the three maps of the
generators of the shower production (planning/shower_production/herwig_dipole.md), applied to four-vectors (4, n)
(E, px, py, pz).

- dipoleCarry: Herwig 7 dipole shower (DipoleEventRecord::updateDecayMom, FIMassiveDecayKinematics::decayRecoil):
  ThePEG transformToCMS(old) then transformFromCMS(new), each the minimal rotation between the lab z axis and the
  parent's direction combined with a boost along it; keeps the decay angles in the parent's lab helicity frame.
- pureBoostCarry: the pure boost: rest frame of old, then out along new.
- gramResidual: zero iff one Lorentz transformation moves the whole chain (keeps every product of its four-vectors).
- cellIndex, reweightedMean: the mean of a per-event quantity of one sample reweighted to another sample's
  distribution over cells (the folds of the study).
- azimuthEfficiency, flatteningWeights: an efficiency's dependence on an azimuth within cells (Fourier fit of its
  binned values) and the per-event weights that remove it.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
"""
import numpy as np

from bvana import polar, spin


def mass2(P):
    return P[0] ** 2 - np.sum(P[1:] ** 2, axis=0)


def minRotation(p):
    """(3, 3, n) rotation matrices Rz(phi) Ry(theta) Rz(-phi) of the directions of the three-vectors p (3, n): the
    minimal rotation that takes the lab z axis onto p (ThePEG UtilityBase::transformFromCMS)."""
    p = np.asarray(p, dtype=np.float64)
    r = np.linalg.norm(p, axis=0)
    ct = np.clip(p[2] / r, -1, 1)
    st = np.sqrt(1 - ct ** 2)
    ph = np.arctan2(p[1], p[0])
    cp, sp = np.cos(ph), np.sin(ph)
    one, zero = np.ones_like(ct), np.zeros_like(ct)
    Rz = lambda c, s: np.array([[c, -s, zero], [s, c, zero], [zero, zero, one]])  # noqa: E731
    Ry = np.array([[ct, zero, st], [zero, one, zero], [-st, zero, ct]])
    return np.einsum('ijn,jkn,kln->iln', Rz(cp, sp), Ry, Rz(cp, -sp))


def rotate(R, v):
    return np.einsum('ijn,jn->in', R, v)


def restVector(P, parent):
    """P in the rest frame of `parent` reached as ThePEG's transformToCMS(parent): (4, n), axes those of the minimal
    rotation of the parent's direction (z = parent direction)."""
    Q = spin.boost(P, parent[1:] / parent[0])
    R = minRotation(parent[1:])
    return np.concatenate([Q[:1], np.einsum('jin,jn->in', R, Q[1:])])


def fromRest(Q, parent):
    """Inverse of restVector: the rest-frame vector Q (4, n) of a parent with four-momentum `parent` in the lab."""
    R = minRotation(parent[1:])
    return spin.boost(np.concatenate([Q[:1], rotate(R, Q[1:])]), -parent[1:] / parent[0])


def dipoleCarry(P, old, new):
    """P (a child of `old`) moved as Herwig's dipole shower moves it when its parent goes from old to new: the new
    parent keeps its three-momentum and takes the old mass (updateDecayMom)."""
    m2 = np.maximum(mass2(old), 0)
    target = np.concatenate([np.sqrt(np.sum(new[1:] ** 2, axis=0) + m2)[None], new[1:]])
    return fromRest(restVector(P, old), target)


def pureBoostCarry(P, old, new):
    """P moved by the single pure boost that takes old to rest and then to new."""
    return spin.boost(spin.boost(P, old[1:] / old[0]), -new[1:] / new[0])


def residual(P, Q):
    """Largest |component| of P - Q relative to the energy of Q, per column."""
    return np.abs(P - Q).max(axis=0) / np.abs(Q[0])


def minkowski(A, B):
    return A[0] * B[0] - np.sum(A[1:] * B[1:], axis=0)


def gramResidual(level1, level2):
    """Largest relative change of the Minkowski products of the four-vectors (each (4, n)) of a chain between two
    levels, normalised by E_a E_b of the first level: 0 iff one Lorentz transformation takes level1 to level2 (up to
    reflections)."""
    worst = np.zeros(level1[0].shape[1])
    for i in range(len(level1)):
        for j in range(i, len(level1)):
            d = np.abs(minkowski(level2[i], level2[j]) - minkowski(level1[i], level1[j]))
            worst = np.maximum(worst, d / (level1[i][0] * level1[j][0]))
    return worst


def rescaleInRest(P, frame, mOther):
    """P moved along its direction in the rest frame of `frame` so that frame - P has mass mOther (P keeps its mass):
    the two-body momentum of frame -> P + X; the dipole shower's constituent reshuffle of a decay's b side."""
    beta = frame[1:] / frame[0]
    A = spin.boost(P, beta)
    M, m = np.sqrt(mass2(frame)), np.sqrt(np.maximum(mass2(P), 0))
    q = np.sqrt((M ** 2 - (m + mOther) ** 2) * (M ** 2 - (m - mOther) ** 2)) / (2 * M)
    u = A[1:] / np.linalg.norm(A[1:], axis=0)
    return spin.boost(np.concatenate([np.sqrt(q ** 2 + m ** 2)[None], q * u]), -beta)


def angleInRest(a, b, frame):
    """Angle (rad) between the three-momenta of a and b in the rest frame of `frame` (pure boost from the lab)."""
    A, B = spin.boost(a, frame[1:] / frame[0])[1:], spin.boost(b, frame[1:] / frame[0])[1:]
    c = np.sum(A * B, axis=0) / np.linalg.norm(A, axis=0) / np.linalg.norm(B, axis=0)
    return np.arccos(np.clip(c, -1, 1))


def dipoleProductionTilt(t1, W1, t2):
    """The production-shower part of the dipole map on a top's W decay: the W after the top moved from t1 to t2
    (Wa = dipoleCarry(W1, t1, t2)), and the tilt (rad) of the top-frame helicity axis that the W's own map then
    applies to its decay: in the rest frame of W1, the angle between the old top t1 and the new top carried back by
    the W's map (dipoleCarry(t2, Wa, W1)). A decay vector keeps its angles about that carried-back axis, so the
    top-frame angle at (t2, Wa) is the angle about a tilted axis; tilt 0 means the top-frame angle is kept."""
    Wa = dipoleCarry(W1, t1, t2)
    return Wa, angleInRest(t1, dipoleCarry(t2, Wa, W1), W1)


def cellIndex(values, edges):
    """Flat cell index of the events in the grid of the variables `values` (list of (n,) arrays) binned by `edges`
    (list of increasing arrays; values outside the outer edges go to the outer cells), and the number of cells."""
    idx, n = 0, 1
    for v, e in zip(values, edges):
        k = len(e) - 1
        idx = idx * k + np.clip(np.digitize(v, e) - 1, 0, k - 1)
        n *= k
    return idx, n


def reweightedMean(x, cells, cellsRef, n):
    """Mean of x and its standard error with the events reweighted so that their distribution over the n cells equals
    that of cellsRef (events in cells that the reference lacks get weight 0)."""
    f = np.bincount(cells, minlength=n) / len(cells)
    fr = np.bincount(cellsRef, minlength=n) / len(cellsRef)
    w = fr[cells] / f[cells]
    m, c = polar.meanAndCov(np.asarray(x, dtype=np.float64)[None], w)
    return float(m[0]), float(np.sqrt(c[0, 0]))


def azimuthEfficiency(cells, phi, passed, nCells, nPhi=16, mMax=4):
    """Efficiency of `passed` (bool, n) per cell and azimuth bin (nPhi equal bins of phi in [-pi, pi)), and per cell
    the Fourier series of the efficiency in phi up to mMax, fitted to the bins (binomial errors from the cell's mean)
    and corrected for the bin averaging (amplitude m divided by sinc(m pi / nPhi)). Returns a dict: 'n', 'k' (nCells,
    nPhi) counts; 'chi2', 'ndf' of the bins against each cell's mean; 'coef' (nCells, 2 mMax + 1) = [c0, a1, b1, ...,
    a_mMax, b_mMax] with eff = c0 + sum a_m cos m phi + b_m sin m phi; 'cov' (nCells, 2 mMax + 1, 2 mMax + 1);
    'relativeCells', 'relativeCellsSigma' (nCells, 2 mMax): (a_m, b_m) / c0 per cell (NaN without a fit); 'relative',
    'relativeSigma' (2 mMax,): their inverse-variance average over the cells."""
    width = 2 * np.pi / nPhi
    ib = np.clip(((np.asarray(phi) + np.pi) // width).astype(int), 0, nPhi - 1)
    flat = np.asarray(cells) * nPhi + ib
    n = np.bincount(flat, minlength=nCells * nPhi).reshape(nCells, nPhi).astype(np.float64)
    k = np.bincount(flat[passed], minlength=nCells * nPhi).reshape(nCells, nPhi).astype(np.float64)
    centre = -np.pi + width * (np.arange(nPhi) + 0.5)
    m = np.arange(1, mMax + 1)
    sinc = np.sin(m * width / 2) / (m * width / 2)
    X = np.ones((nPhi, 2 * mMax + 1))
    X[:, 1::2] = np.cos(np.outer(centre, m)) * sinc
    X[:, 2::2] = np.sin(np.outer(centre, m)) * sinc
    coef = np.full((nCells, 2 * mMax + 1), np.nan)
    cov = np.full((nCells, 2 * mMax + 1, 2 * mMax + 1), np.nan)
    chi2, ndf = 0.0, 0
    for c in range(nCells):
        ok = n[c] > 0
        mean = k[c].sum() / max(n[c].sum(), 1)
        if ok.sum() <= 2 * mMax + 1 or mean <= 0 or mean >= 1:
            continue
        var = mean * (1 - mean) / n[c, ok]
        eff = k[c, ok] / n[c, ok]
        chi2 += float(np.sum((eff - mean) ** 2 / var))
        ndf += int(ok.sum()) - 1
        A = X[ok] / var[:, None]
        cov[c] = np.linalg.inv(X[ok].T @ A)
        coef[c] = cov[c] @ (A.T @ eff)
    rel = coef[:, 1:] / coef[:, :1]
    relSigma = np.sqrt(np.diagonal(cov, axis1=1, axis2=2)[:, 1:]) / coef[:, :1]
    good = np.isfinite(coef[:, 0]) & (coef[:, 0] > 0)
    wv = 1 / relSigma[good] ** 2
    return dict(n=n, k=k, chi2=chi2, ndf=ndf, coef=coef, cov=cov, relativeCells=rel, relativeCellsSigma=relSigma,
                relative=np.sum(wv * rel[good], axis=0) / wv.sum(axis=0), relativeSigma=1 / np.sqrt(wv.sum(axis=0)))


def flatteningWeights(cells, phi, coef):
    """Per-event weight c0 / eff(phi) of its cell (coef of azimuthEfficiency): the weight that makes the efficiency of
    every cell independent of phi (NaN in cells without a fit)."""
    coef = np.asarray(coef)[np.asarray(cells)]
    mMax = (coef.shape[1] - 1) // 2
    m = np.arange(1, mMax + 1)
    phi = np.asarray(phi)[:, None]
    eff = coef[:, 0] + np.sum(coef[:, 1::2] * np.cos(m * phi) + coef[:, 2::2] * np.sin(m * phi), axis=1)
    return coef[:, 0] / eff
