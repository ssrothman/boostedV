"""Angular and kinematic helpers on numpy (or awkward) arrays."""
import numpy as np


def deltaPhi(a, b):
    """a - b wrapped into [-pi, pi)."""
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def deltaR(eta1, phi1, eta2, phi2):
    return np.hypot(eta1 - eta2, deltaPhi(phi1, phi2))


def ptEtaPhiM(P):
    """(pt, eta, phi, mass) of four-vectors P = (E, px, py, pz) (4, ...); the mass is 0 where E^2 < p^2 (rounding)."""
    pt = np.hypot(P[1], P[2])
    return pt, np.arcsinh(P[3] / pt), np.arctan2(P[2], P[1]), mass(P)


def mass(P):
    """Invariant mass of four-vectors P = (E, px, py, pz) (4, ...); 0 where E^2 < p^2 (rounding)."""
    return np.sqrt(np.clip(P[0] ** 2 - P[1] ** 2 - P[2] ** 2 - P[3] ** 2, 0, None))


def rapidity(P):
    """Rapidity of four-vectors P = (E, px, py, pz) (4, ...)."""
    return 0.5 * np.log((P[0] + P[3]) / (P[0] - P[3]))
