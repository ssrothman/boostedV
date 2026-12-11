"""Known-answer tests of vpolio.pairRecordsOf (analysis/studies/vpol) on a hand-made ntuple written with uproot: the
within-subjet part of the n = 1 two-point spectrum (intra_E2C), the subjet four-momenta and charges behind the
declustering estimators, and their NaN masking when a subjet is empty (python -m unittest tests.test_pairRecords from
analysis/, dev env)."""
import os
import sys
import tempfile
import unittest

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import vpolio  # noqa: E402
from bvana import polar  # noqa: E402

# Per jet: (pt, eta, phi, [(dEta, dPhi, pt, charge3, inSD, sub2), ...]); constituents are massless.
EVENTS = [
    [(300.0, 0.2, 0.5, [(0.05, 0.02, 80.0, 3, 1, 0), (-0.3, 0.25, 60.0, -3, 1, 1),
                        (0.15, -0.05, 40.0, 0, 1, 0), (-0.6, -0.3, 20.0, 3, 1, 1)]),       # A: subjets interleaved
     (150.0, 0.0, -1.0, [(0.0, 0.0, 100.0, 3, 1, 0), (0.1, 0.1, 50.0, -3, 1, 1)])],        # below PT_MIN
    [(400.0, -1.0, -2.0, [(0.02, 0.03, 120.0, -3, 1, 0), (0.5, -0.5, 15.0, 3, 1, -1),
                          (-0.25, -0.2, 90.0, 3, 0, 1), (0.1, -0.08, 50.0, -3, 1, 0),
                          (0.3, 0.2, 10.0, 0, 0, 0)]),         # C: subjet 1 without soft-drop particles, one outside
     (250.0, 1.0, 2.5, [(0.0, 0.05, 100.0, 3, 1, 0), (0.2, -0.1, 70.0, -3, 1, 0),
                        (-0.35, 0.3, 30.0, 0, 1, 0)]),                               # D: subjet 1 empty
     (260.0, 0.5, 0.0, [(0.0, 0.0, 200.0, 3, 1, 0), (0.1, 0.0, 60.0, 3, 1, 1)])],    # third jet: not kept
]
KEPT = [(0, 0), (1, 0), (1, 1)]   # (event, jet) of the rows


def particles(jet):
    """(E, px, py, pz), charge, inSD, sub2 of the constituents of a jet."""
    pt, eta, phi, cons = jet
    c = np.array(cons, float)
    cpt, ceta, cphi = c[:, 2], eta + c[:, 0], phi + c[:, 1]
    P = np.stack([cpt * np.cosh(ceta), cpt * np.cos(cphi), cpt * np.sin(cphi), cpt * np.sinh(ceta)])
    return P, c[:, 3] / 3, c[:, 4] > 0, c[:, 5].astype(int)


def writeNtuple(path):
    jets = {k: [] for k in ('pt', 'eta', 'phi', 'nConst')}
    cons = {k: [] for k in ('pt', 'eta', 'phi', 'e', 'charge3', 'inSD', 'sub2')}
    for ev in EVENTS:
        for k in jets:
            jets[k].append([])
        for k in cons:
            cons[k].append([])
        for pt, eta, phi, cs in ev:
            jets['pt'][-1].append(pt)
            jets['eta'][-1].append(eta)
            jets['phi'][-1].append(phi)
            jets['nConst'][-1].append(len(cs))
            for de, dp, cpt, q3, sd, sub in cs:
                cons['pt'][-1].append(cpt)
                cons['eta'][-1].append(eta + de)
                cons['phi'][-1].append(phi + dp)
                cons['e'][-1].append(cpt * np.cosh(eta + de))
                cons['charge3'][-1].append(q3)
                cons['inSD'][-1].append(sd)
                cons['sub2'][-1].append(sub)
    with uproot.recreate(path) as f:
        f['Events'] = dict([('Jet_' + k, ak.Array(v)) for k, v in jets.items()] +
                           [('Const_' + k, ak.Array(v)) for k, v in cons.items()])


def pairSpectrum(jet, within):
    """Brute-force E2C histogram (U_EDGES) of a jet over ordered pairs (i, j) with within(i, j), self-pairs included:
    weight E_i E_j / E_jet^2, u = |n_i,perp - n_j,perp| E_jet / (2 M_SCALE), n = unit momentum, perp to the axis."""
    pt, eta, phi, _ = jet
    P, _, _, sub = particles(jet)
    axis = np.array([np.cos(phi) / np.cosh(eta), np.sin(phi) / np.cosh(eta), np.tanh(eta)])
    n = P[1:] / np.linalg.norm(P[1:], axis=0)
    perp = n - axis[:, None] * (axis @ n)
    Ejet = P[0].sum()
    edges = np.array(polar.U_EDGES)
    h = np.zeros(len(edges) - 1)
    for i in range(P.shape[1]):
        for j in range(P.shape[1]):
            if within(sub[i], sub[j]):
                u = np.linalg.norm(perp[:, i] - perp[:, j]) * Ejet / (2 * vpolio.M_SCALE)
                h[np.searchsorted(edges, u, side='right') - 1] += P[0, i] * P[0, j] / Ejet ** 2
    return h


def subjetDecay(jet, sdOnly):
    """(cos theta, sign) of the declustering: theta = angle of subjet 0 in the rest frame of the two subjets to their
    direction; sign = +1 if the charge sum q (E/E_subjet)^0.5 of subjet 0 is at least that of subjet 1. None if a
    subjet is empty."""
    P, q, sd, sub = particles(jet)
    use = sd if sdOnly else np.ones(len(q), bool)
    S, Q = [], []
    for k in (0, 1):
        m = use & (sub == k)
        if not m.any():
            return None
        S.append(P[:, m].sum(axis=1))
        Q.append(np.sum(q[m] * np.sqrt(P[0, m] / P[0, m].sum())))
    T = S[0] + S[1]
    b = T[1:] / T[0]
    g = 1 / np.sqrt(1 - b @ b)
    pa = S[0][1:] + ((g - 1) * (b @ S[0][1:]) / (b @ b) - g * S[0][0]) * b
    return pa @ b / np.linalg.norm(pa) / np.linalg.norm(b), 1.0 if Q[0] >= Q[1] else -1.0


class PairRecordsOf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        path = os.path.join(cls.tmp.name, 'tiny.root')
        writeNtuple(path)
        cls.rows, cls.nEvents = vpolio.pairRecordsOf(path)
        cls.jets = [EVENTS[e][j] for e, j in KEPT]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_rows(self):
        self.assertEqual(self.nEvents, 2)
        np.testing.assert_array_equal(self.rows['event'], [e for e, _ in KEPT])
        np.testing.assert_array_equal(self.rows['jetIdx'], [j for _, j in KEPT])

    def test_intra_E2C(self):
        for r, jet in enumerate(self.jets):
            intra = pairSpectrum(jet, lambda a, b: a >= 0 and a == b)
            full = pairSpectrum(jet, lambda a, b: True)
            np.testing.assert_allclose(self.rows['intra_E2C'][r], intra, rtol=1e-6, atol=1e-7, err_msg='row %d' % r)
            np.testing.assert_allclose(self.rows['e2c1_all_E2C'][r], full, rtol=1e-6, atol=1e-7, err_msg='row %d' % r)
            self.assertGreater(np.count_nonzero(intra), 1)          # pairs in several bins
        # D: all its particles in subjet 0, so every pair is within a subjet
        np.testing.assert_allclose(self.rows['intra_E2C'][2], self.rows['e2c1_all_E2C'][2], rtol=1e-6)

    def test_declustering(self):
        for st, sdOnly in (('all', False), ('sd', True)):
            for r, jet in enumerate(self.jets):
                expect = subjetDecay(jet, sdOnly)
                keys = [k for k in self.rows if k.startswith('decl_%s_' % st)]
                self.assertEqual(len(keys), 10)
                if expect is None:      # an empty subjet: every estimator NaN
                    self.assertTrue(all(np.isnan(self.rows[k][r]) for k in keys), (st, r))
                    continue
                c, sign = expect
                self.assertAlmostEqual(self.rows['decl_%s_P2' % st][r], 1.5 * c * c - 0.5, places=5)
                self.assertAlmostEqual(self.rows['decl_%s_Qcos' % st][r], sign * c, places=5)
                self.assertAlmostEqual(np.hypot(self.rows['decl_%s_D_cos' % st][r],
                                                self.rows['decl_%s_D_sin' % st][r]), abs(c), places=5)
        # the configurations cover both charge orderings and both kinds of empty subjet
        self.assertEqual([subjetDecay(j, False) is None for j in self.jets], [False, False, True])
        self.assertEqual([subjetDecay(j, True) is None for j in self.jets], [False, True, True])
        self.assertEqual({subjetDecay(j, False)[1] for j in self.jets[:2]}, {1.0, -1.0})


if __name__ == '__main__':
    unittest.main()
