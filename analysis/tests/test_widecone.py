"""Known answers of studies/vpol/widecone.py (the candidates W_R on a hand-built table) and of information.guard (the
constrained test of a debiased information against its template noise); planning/wide_cone.md, validations 4 and 7."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'studies', 'vpol'))
import information  # noqa: E402
import widecone  # noqa: E402


def table():
    """Five events of two AK8 rows (eta, phi of the axes; the hard-process quarks q1, q2; the b of the hadronic (th)
    and leptonic (tl) top; the muon), all with pT 300 GeV, the LHE W at pT 300 GeV, eta 0:
    E0: q2 at Delta R 1.1 from row 0;
    E1: row 0 at phi 3.1, the quarks across the phi = pi edge; the hadronic b at Delta R 1.3;
    E2: both rows contain the quarks;
    E3: only row 1 contains the quarks;
    E4: the muon at Delta R 1.1 from row 0, which contains the quarks."""
    jets = [((0, 2.0), (0, -2.0)), ((0, 3.1), (1.0, 0.0)), ((0, 1.0), (0.2, 1.0)), ((0, -1.0), (2.0, 1.0)),
            ((0, 0.5), (0, -2.5))]
    q = [((0, 2.0), (0, 3.1)), ((0, -3.1), (0.3, 3.1)), ((0.1, 1.0), (0.1, 1.2)), ((2.1, 1.0), (1.9, 1.1)),
         ((0.1, 0.5), (0, 0.7))]
    bh = [(2.0, -1.0), (1.3, 3.1), (-2.0, -2.0), (-2.0, -2.5), (2.0, -1.0)]
    bl = [(-2.0, -1.0), (-2.0, 0.5), (2.0, -2.0), (2.3, -2.0), (-2.0, -1.0)]
    lep = [(0, 0), (0, 0.5), (0, -2.0), (-2.0, 2.5), (0, 1.6)]
    n = 2 * len(jets)
    rep = lambda xs, i: np.repeat([x[i] for x in xs], 2).astype(float)  # noqa: E731
    d = {'event': np.repeat(np.arange(len(jets)), 2), 'jetIdx': np.tile([0, 1], len(jets)),
         'jet_pt': np.full(n, 300.0), 'jet_eta': np.array([j[r][0] for j in jets for r in (0, 1)], float),
         'jet_phi': np.array([j[r][1] for j in jets for r in (0, 1)], float),
         'V_pt': np.full(n, 300.0), 'V_eta': np.zeros(n)}
    for k, src in (('q1', [x[0] for x in q]), ('q2', [x[1] for x in q])):
        d[k + 'Eta'], d[k + 'Phi'] = rep(src, 0), rep(src, 1)
    for t, src in (('th', bh), ('tl', bl)):
        d['tt_%s_d1Eta' % t], d['tt_%s_d1Phi' % t] = rep(src, 0), rep(src, 1)
        d['tt_%s_d1Pt' % t], d['tt_%s_d1Mass' % t] = np.full(n, 40.0), np.full(n, 4.7)
    d['tt_Wl_d1Eta'], d['tt_Wl_d1Phi'] = rep(lep, 0), rep(lep, 1)
    d['tt_Wl_d1Pt'], d['tt_Wl_d1Mass'], d['tt_Wl_d1Id'] = np.full(n, 50.0), np.full(n, 0.106), np.full(n, 13)
    d['tt_Wl_d2Eta'], d['tt_Wl_d2Phi'] = -rep(lep, 0), rep(lep, 1) + np.pi
    d['tt_Wl_d2Pt'], d['tt_Wl_d2Mass'], d['tt_Wl_d2Id'] = np.full(n, 50.0), np.zeros(n), np.full(n, -14)
    return d


def chosen(mask):
    """{event: row index within the event} of the chosen rows."""
    return {int(i) // 2: int(i) % 2 for i in np.flatnonzero(mask)}


class Candidates(unittest.TestCase):
    def setUp(self):
        self.d = table()

    def test_truth_row_choice(self):
        got = {R: chosen(widecone.candidates(self.d, R)) for R in widecone.RADII}
        self.assertEqual(got[0.8], {1: 0, 2: 0, 3: 1, 4: 0})
        self.assertEqual(got[1.0], {1: 0, 2: 0, 3: 1, 4: 0})
        self.assertEqual(got[1.2], {0: 0, 1: 0, 2: 0, 3: 1})
        self.assertEqual(got[1.5], {0: 0, 2: 0, 3: 1})

    def test_hadronic_b_allowed(self):
        self.assertEqual(chosen(widecone.candidates(self.d, 1.5, bAllowed=True)), {0: 0, 1: 0, 2: 0, 3: 1})

    def test_first_row_choice(self):
        self.assertEqual(chosen(widecone.candidates(self.d, 1.2, 'first')), {0: 0, 1: 0, 2: 0})


class Relaxed(unittest.TestCase):
    """widecone.relaxed on the table: genSelection takes row 0 of every event; its soft-drop masses 80, 30, 10, 30, 10
    GeV and nearest outside AK4 jet at Delta R none, 1.0, 1.1, 1.4, none; row 1 (mass 80, an AK4 jet at 1.0) is never
    the candidate."""

    def test_selections(self):
        d = table()
        d['dRb'] = np.full(10, 2.0)
        d['jet_sdMass'] = np.array([80, 80, 30, 80, 10, 80, 30, 80, 10, 80], float)
        d['near__dRmin'] = np.array([np.inf, 1.0, 1.0, 1.0, 1.1, 1.0, 1.4, 1.0, np.inf, 1.0])
        got = {k: set(chosen(m)) for k, m in widecone.relaxed(d).items()}
        self.assertTrue(all(i % 2 == 0 for m in widecone.relaxed(d).values() for i in np.flatnonzero(m)))
        self.assertEqual(got, {'window': {0}, 'no window': {0, 1, 2, 3, 4}, 'sd>20': {0, 1, 3},
                               'window or AK4<1.2': {0, 1, 2}})


class Guard(unittest.TestCase):
    """information.guard: a direction whose information is 1.2 times its template noise is not constrained, one at 10
    times is. The noise is large (eigenvalues of the information alone all above 50), so that a guard that ignored the
    noise would call both constrained."""

    def matrix(self, smallest):
        rng = np.random.default_rng(4)
        noise = np.diag([100.0, 50.0, 200.0, 80.0, 150.0])
        Q, _ = np.linalg.qr(rng.normal(size=(5, 5)))
        L = np.linalg.cholesky(noise)
        return L @ Q @ np.diag([smallest, 10.0, 20.0, 50.0, 100.0]) @ Q.T @ L.T, noise

    def test_marginal_direction_flagged(self):
        info, noise = self.matrix(1.2)
        self.assertGreater(np.linalg.eigvalsh(info).min(), 50)
        ok, lam = information.guard(info, noise)
        self.assertFalse(ok)
        self.assertAlmostEqual(lam.min(), 1.2, places=8)

    def test_resolved_direction_kept(self):
        ok, lam = information.guard(*self.matrix(10.0))
        self.assertTrue(ok)
        np.testing.assert_allclose(lam, [10, 10, 20, 50, 100], rtol=1e-9)



class Rules(unittest.TestCase):
    """The decision rules of the card (2.2) on hand-computed cases."""

    def test_plain_sigma(self):
        # a correlated 2 x 2 information: sigma from the inverse, sigma of the first parameter alone 1 / sqrt(I_00)
        I = np.array([[4.0, 2.0], [2.0, 4.0]])
        s, ok, lam, alone = widecone.plainSigma(I, np.eye(2) * 0.5)
        np.testing.assert_allclose(s, np.sqrt([1 / 3, 1 / 3]), rtol=1e-12)
        self.assertAlmostEqual(alone, 0.5)
        self.assertAlmostEqual(lam, 4.0)       # eigenvalues of I / 0.5: 4, 12
        self.assertTrue(ok)
        self.assertFalse(widecone.plainSigma(I, np.eye(2))[1])   # smallest ratio 2 < 3

    def test_bias_of_max(self):
        # replica maxima 3, 4, 5 (mean 4) against the observed maximum 3.5
        g = np.array([3.5, 1.0])
        R = np.array([[3.0, 2.0, 5.0], [1.0, 4.0, 1.0]])
        self.assertAlmostEqual(widecone.biasOfMax(g, R), 0.5)

    def test_criterion1(self):
        self.assertEqual(widecone.criterion1(1.5, 0.05, 0.1), 'passes')            # 1.4 >= 1.3, (0.4) / 0.05 = 8
        self.assertEqual(widecone.criterion1(1.35, 0.05, 0.1), 'not resolved')     # 1.25 < 1.3 < 1.25 + 0.15
        self.assertEqual(widecone.criterion1(1.45, 0.12, 0.1), 'not resolved')     # 1.35 >= 1.3, 0.35 / 0.12 < 3
        self.assertEqual(widecone.criterion1(1.1, 0.05, 0.0), 'fails')             # 1.1 + 0.15 < 1.3
        self.assertEqual(widecone.criterion1(1.15, 0.06, 0.0), 'not resolved')     # 1.15 + 0.12 < 1.3 < 1.15 + 0.18
        self.assertEqual(widecone.criterion1(1.5, 0.05, 0.1, halvesPull=2.5), 'not resolved')
        self.assertEqual(widecone.criterion1(1.5, 0.05, 0.1, halvesPull=-1.9), 'passes')
        self.assertEqual(widecone.criterion1(1.5, 0.05, 0.1, halvesPull=-2.5), 'not resolved')
        self.assertEqual(widecone.criterion1(1.25, 0.03, 0.05), 'fails')            # 1.20 + 0.09 < 1.3 < 1.25 + 0.09

    def test_criterion2(self):
        # sigma0 3, G 1: Delta = sqrt(9 + 16) - sqrt(9 + 0) = 2; replicas give Delta 2 + (0, 2, -2) -> sigma 2
        e0r = np.zeros(3)
        er = np.sqrt((np.array([5.0, 7.0, 3.0])) ** 2 - 9)
        r = widecone.criterion2(3.0, 1.0, 4.0, er, 0.0, e0r)
        self.assertAlmostEqual(r['Delta'], 2.0)
        self.assertAlmostEqual(r['sigmaDelta'], 2.0)
        self.assertEqual(r['verdict'], 'not resolved')
        self.assertAlmostEqual(r['eventsFactorToResolve'], 4.0)    # (2 * 2 / 2)^2
        r = widecone.criterion2(3.0, 1.0, 4.0, np.sqrt([16.0, 33.25, 3.25]), 0.0, e0r)   # Delta 2, sigma 1.5
        self.assertEqual(r['verdict'], 'not resolved')
        # Delta = 3 - 4.5 = -1.5 with sigma 1 (reference replicas 4.5 + (0, -1, 1) in sqrt(9 + e0^2)): not resolved
        r = widecone.criterion2(3.0, 1.0, 0.0, np.zeros(3), np.sqrt(11.25), np.sqrt([11.25, 3.25, 21.25]))
        self.assertAlmostEqual(r['Delta'], -1.5)
        self.assertAlmostEqual(r['sigmaDelta'], 1.0)
        self.assertEqual(r['verdict'], 'not resolved')
        # G 4 and no estimator part against a reference with e0 4: Delta = 1.5 - 5 = -3.5, sigma 0 -> passes
        r = widecone.criterion2(3.0, 4.0, 0.0, np.zeros(3), 4.0, np.full(3, 4.0))
        self.assertAlmostEqual(r['Delta'], -3.5)
        self.assertEqual(r['verdict'], 'passes')
        r = widecone.criterion2(3.0, 1.0, 4.0, np.full(3, 4.0), 0.0, e0r)
        self.assertEqual(r['verdict'], 'fails')


if __name__ == '__main__':
    unittest.main()
