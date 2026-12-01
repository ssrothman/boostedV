"""Angular helpers on numpy (or awkward) arrays."""
import numpy as np


def deltaPhi(a, b):
    """a - b wrapped into [-pi, pi)."""
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def deltaR(eta1, phi1, eta2, phi2):
    return np.hypot(eta1 - eta2, deltaPhi(phi1, phi2))
