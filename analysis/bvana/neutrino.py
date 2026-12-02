"""Neutrino longitudinal momentum in W -> l nu from the W mass constraint with the measured missing transverse momentum.

Massless lepton and neutrino: m_W^2 = 2 (E_l E_nu - p_l . p_nu) gives a quadratic in p_z(nu). Complex solutions (when
the transverse mass exceeds m_W) are replaced by their common real part, the usual convention.
"""
import numpy as np


def solutions(lep, metx, mety, mW=80.3692):
    """(pz1, pz2, complex) for leptons lep = (E, px, py, pz) arrays; pz1 >= pz2."""
    E, px, py, pz = lep
    ptl2 = px * px + py * py
    mu = mW * mW / 2 + px * metx + py * mety
    A = mu * pz / ptl2
    disc = A * A - (E * E * (metx * metx + mety * mety) - mu * mu) / ptl2
    root = np.sqrt(np.clip(disc, 0, None))
    return A + root, A - root, disc < 0


def p4(metx, mety, pz):
    return np.stack([np.sqrt(metx * metx + mety * mety + pz * pz), metx, mety, pz])


def mass(p):
    return np.sqrt(np.clip(p[0] ** 2 - p[1] ** 2 - p[2] ** 2 - p[3] ** 2, 0, None))


def choose(lep, metx, mety, method='small', b=None, mTop=172.5, mW=80.3692):
    """Chosen p_z: 'small' = smaller |p_z|; 'top' = the solution whose l + nu + b mass is closer to mTop (b = (E, px,
    py, pz) of the b on the leptonic side)."""
    pz1, pz2, _ = solutions(lep, metx, mety, mW)
    if method == 'small':
        return np.where(np.abs(pz1) < np.abs(pz2), pz1, pz2)
    if method == 'top':
        m1, m2 = (mass(lep + p4(metx, mety, z) + b) for z in (pz1, pz2))
        return np.where(np.abs(m1 - mTop) < np.abs(m2 - mTop), pz1, pz2)
    raise ValueError(method)
