"""Known-answer tests of bvana.spin.helicityAnglesP4 with a `frame` (python -m unittest tests.test_helicityFrame from
analysis/, dev env): the decay is built in the rest frame of `frame` with injected (theta, phi) about the documented
axes (z = V direction there, x toward the lab beam on the V side in that frame), then carried to the lab by an
explicit boost matrix; the function must return the injected angles."""
import unittest

import numpy as np

from bvana import spin


def boostMatrix(beta):
    """4x4 pure boost that gives a body at rest the velocity beta (3,)."""
    beta = np.asarray(beta, float)
    b2 = beta @ beta
    L = np.eye(4)
    if b2 == 0:
        return L
    g = 1 / np.sqrt(1 - b2)
    L[0, 0] = g
    L[0, 1:] = L[1:, 0] = g * beta
    L[1:, 1:] += (g - 1) * np.outer(beta, beta) / b2
    return L


def helicityAxes(direction):
    """(z, x, y) of the helicity frame of a body moving along `direction` (3,): x toward the beam (+-z) on its side."""
    z = np.asarray(direction, float) / np.linalg.norm(direction)
    beam = np.array([0.0, 0.0, 1.0 if z[2] >= 0 else -1.0])
    x = beam - (beam @ z) * z
    x /= np.linalg.norm(x)
    return z, x, np.cross(z, x)


def decay(direction, p, m, theta, phi):
    """Four-vectors (E, px, py, pz) of V (mass m, momentum p along `direction`) and of its massless decay fermion with
    rest-frame angles (theta, phi) about helicityAxes(direction)."""
    z, x, y = helicityAxes(direction)
    E = np.sqrt(p * p + m * m)
    V = np.concatenate([[E], p * z])
    n = np.sin(theta) * np.cos(phi) * x + np.sin(theta) * np.sin(phi) * y + np.cos(theta) * z
    fRest = np.concatenate([[m / 2], m / 2 * n])
    return V, boostMatrix(V[1:] / V[0]) @ fRest


# (V direction in the frame, |p_V| in the frame, frame mass, frame velocity in the lab)
CONFIGS = [
    ((1.0, 0.5, 0.8), 150.0, 400.0, (0.3, -0.2, -0.9)),    # V forward in the frame, backward in the lab
    ((0.2, -0.9, -0.4), 90.0, 350.0, (0.0, 0.1, 0.85)),    # V backward in the frame, forward in the lab
    ((0.0, 1.0, 0.3), 200.0, 500.0, (0.7, 0.0, 0.0)),      # transverse frame velocity
    ((-0.6, 0.3, 0.1), 60.0, 345.0, (-0.2, 0.5, 0.3)),
]
ANGLES = [(0.4, 2.0), (1.2, -1.0), (2.5, 0.3), (1.9, -2.8)]
MW = 80.4


def build(configs=CONFIGS, angles=ANGLES):
    """Lab four-vectors (4, n) of V, f and the frame for every configuration and injected angle, and the angles."""
    Vs, fs, frames, th, ph = [], [], [], [], []
    for direction, p, M, beta in configs:
        L = boostMatrix(beta)
        for t, f in angles:
            V, fr = decay(direction, p, MW, t, f)
            Vs.append(L @ V)
            fs.append(L @ fr)
            frames.append(L @ np.array([M, 0.0, 0.0, 0.0]))
            th.append(t)
            ph.append(f)
    return np.array(Vs).T, np.array(fs).T, np.array(frames).T, np.array(th), np.array(ph)


class HelicityFrame(unittest.TestCase):
    def test_injected_angles_in_boosted_frame(self):
        V, f, frame, th, ph = build()
        # the configurations discriminate: in the first two the V side differs between frame and lab, so the lab
        # beam side would give other angles
        k = len(ANGLES)
        for c in (0, 1):
            self.assertTrue(np.all(np.sign(V[3, c * k:(c + 1) * k]) != np.sign(CONFIGS[c][0][2])))
        t, p = spin.helicityAnglesP4(V, f, frame)
        np.testing.assert_allclose(t, th, atol=1e-9)
        np.testing.assert_allclose(np.angle(np.exp(1j * (p - ph))), 0, atol=1e-9)

    def test_frame_at_rest_is_lab(self):
        V, f, _, th, ph = build([(d, p, M, (0.0, 0.0, 0.0)) for d, p, M, _ in CONFIGS])
        frame = np.stack([np.full(V.shape[1], 300.0), np.zeros(V.shape[1]), np.zeros(V.shape[1]),
                          np.zeros(V.shape[1])])
        for fr in (frame, None):
            t, p = spin.helicityAnglesP4(V, f, fr)
            np.testing.assert_allclose(t, th, atol=1e-9)
            np.testing.assert_allclose(np.angle(np.exp(1j * (p - ph))), 0, atol=1e-9)


if __name__ == '__main__':
    unittest.main()
