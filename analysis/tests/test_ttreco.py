"""Known-answer tests of bvana.ttreco."""
import unittest

import numpy as np
from scipy.optimize import brentq

from bvana import spin, ttreco

MW = 80.4


def cMaxTransverse(pt, R=0.8):
    """|cos theta*| at which the backward quark of a W at y = 0 leaves the cone for phi* = pi/2 (purely azimuthal
    displacement, Delta R = the lab angle): tan R = sin theta / (gamma (beta - |cos theta|))."""
    E = np.hypot(pt, MW)
    g, b = E / MW, pt / E
    return brentq(lambda c: np.arctan2(np.sqrt(1 - c * c), g * (b - c)) - R, 0, b - 1e-9)


class Containment(unittest.TestCase):
    def test_transverse_edge(self):
        for pt, ref in [(200, 0.654), (300, 0.823), (450, 0.916)]:
            c0 = cMaxTransverse(pt)
            self.assertAlmostEqual(c0, ref, delta=0.001)
            ok = ttreco.contained(np.arccos([c0 - 1e-3, c0 + 1e-3]), np.pi / 2, MW, pt, 0.0, 0.0)
            self.assertEqual(list(ok), [True, False])

    def test_beam_side_edge_and_symmetry(self):
        # displacements toward the beam (phi* = 0, pi) leave the cone first: the band's lower end at 200 GeV is 0.588
        c = np.linspace(0, 1, 20001)
        for phi, vphi in [(0.0, 0.3), (np.pi, -2.0)]:
            ok = ttreco.contained(np.arccos(c), phi, MW, 200.0, 0.0, vphi)
            self.assertAlmostEqual(c[~ok].min(), 0.588, delta=0.002)


class ContainedForward(unittest.TestCase):
    def test_against_lab_decays(self):
        # lab decays of forward W (independent two-body decay), angles from spin.helicityAnglesP4, Delta R in (y, phi)
        rng = np.random.default_rng(6)
        n = 4000
        pt, eta, ph = rng.uniform(200, 400, n), rng.uniform(0.8, 2.2, n), rng.uniform(-np.pi, np.pi, n)
        Wv = np.column_stack([np.sqrt((pt * np.cosh(eta)) ** 2 + MWN ** 2), pt * np.cos(ph), pt * np.sin(ph),
                              pt * np.sinh(eta)])
        f, fb = decay(Wv, 0, 0, rng)
        th, phs = spin.helicityAnglesP4(Wv.T, f.T)
        rap = lambda P: 0.5 * np.log((P[:, 0] + P[:, 3]) / (P[:, 0] - P[:, 3]))
        dR = lambda P: np.hypot(rap(P) - rap(Wv), (np.arctan2(P[:, 2], P[:, 1]) - ph + np.pi) % (2 * np.pi) - np.pi)
        want = (dR(f) < 0.8) & (dR(fb) < 0.8)
        got = ttreco.contained(th, phs, MWN, pt, eta, ph)
        self.assertTrue(0.2 < want.mean() < 0.9)
        np.testing.assert_array_equal(got, want)


class MomentShift(unittest.TestCase):
    def test_step_efficiency(self):
        rng = np.random.default_rng(1)
        c, phi = rng.uniform(-1, 1, 400000), rng.uniform(0, 2 * np.pi, 400000)
        d = ttreco.momentShift(np.arccos(c), phi, np.abs(c) < 0.6)
        self.assertAlmostEqual(d[4], 0.6 ** 2 - 1, delta=0.01)             # 3c^2 - 1 under a step at 0.6
        np.testing.assert_allclose(np.delete(d, 4), 0, atol=0.01)

    def test_integer_weights_equal_duplicated_events(self):
        rng = np.random.default_rng(3)
        c, phi = rng.uniform(-1, 1, 2000), rng.uniform(0, 2 * np.pi, 2000)
        sel, w = c > 0.2, rng.integers(1, 4, 2000)
        rep = lambda x: np.repeat(x, w)
        np.testing.assert_allclose(ttreco.momentShift(np.arccos(c), phi, sel, w),
                                   ttreco.momentShift(np.arccos(rep(c)), rep(phi), rep(sel)), atol=1e-12)

    def test_flat_efficiency(self):
        rng = np.random.default_rng(2)
        c, phi = rng.uniform(-1, 1, 100000), rng.uniform(0, 2 * np.pi, 100000)
        d = ttreco.momentShift(np.arccos(c), phi, rng.uniform(size=100000) < 0.4)
        np.testing.assert_allclose(d, 0, atol=0.02)


def correlatedToy(n, C, planted, rng):
    """Two cos theta with density 1 + C c1 c2, selected by the factorised hard-edge eps = 1(|c1| < 0.65) 1(c2 > -0.75)
    times (1 + planted c1 c2)."""
    out = np.empty((0, 2))
    while len(out) < n:
        x = rng.uniform(-1, 1, (2 * n, 2))
        out = np.vstack([out, x[rng.uniform(0, 1 + abs(C), 2 * n) < 1 + C * x[:, 0] * x[:, 1]]])
    c1, c2 = out[:n].T
    eps = (np.abs(c1) < 0.65) * (c2 > -0.75) * (1 + planted * c1 * c2)
    sel = rng.uniform(size=n) < eps
    e = np.linspace(-1, 1, 11)
    N = np.histogram2d(c1, c2, [e, e])[0]
    K = np.histogram2d(c1[sel], c2[sel], [e, e])[0]
    return N, K


class ProductTest(unittest.TestCase):
    def test_exact_product_is_recovered(self):
        a, b = np.linspace(0.2, 1, 6), np.linspace(0.5, 0.9, 5)
        N = np.full((6, 5), 1e6)
        P = ttreco.productFit(N, N * np.outer(a, b))
        np.testing.assert_allclose(P, np.outer(a, b), rtol=1e-4)

    def test_bootstrap_calibration(self):
        # null replicas of a factorised hard-edge selection (cells pinned at eps = 0) on fixed counts: uniform p
        from scipy.stats import kstest
        rng = np.random.default_rng(8)
        e = np.linspace(-1, 1, 7)
        c1, c2 = rng.uniform(-1, 1, (2, 20000))
        N = np.histogram2d(c1, c2, [e, e])[0]
        P = np.outer(np.where(np.abs(e[:-1] + 1 / 6) < 0.65, 0.7, 0.0), np.where(e[:-1] + 1 / 6 > -0.75, 0.8, 0.0))
        r = [ttreco.productTest(N, rng.binomial(N.astype(int), P), nboot=30, rng=rng) for _ in range(60)]
        self.assertGreater(kstest([x[1] for x in r], 'uniform').pvalue, 0.01)
        self.assertGreater(kstest([x[3] for x in r], 'uniform').pvalue, 0.01)

    def test_null_passes_and_plant_fails(self):
        rng = np.random.default_rng(5)
        for C in (0.0, 0.3):
            D, p, _, _ = ttreco.productTest(*correlatedToy(300000, C, 0.0, rng), nboot=40, rng=rng)
            self.assertGreater(p, 0.01, (C, D))
        D, p, _, _ = ttreco.productTest(*correlatedToy(300000, 0.3, 0.1, rng), nboot=40, rng=rng)
        self.assertLess(p, 0.05, D)


MT, MWN = 172.5, 80.3692


def decay(P, m1, m2, rng):
    """Isotropic two-body decay of four-vectors P (n, 4) into masses m1, m2 (lab four-vectors, (n, 4) each)."""
    M = np.sqrt(P[:, 0] ** 2 - np.sum(P[:, 1:] ** 2, axis=1))
    q = np.sqrt((M * M - (m1 + m2) ** 2) * (M * M - (m1 - m2) ** 2)) / (2 * M)
    c, ph = rng.uniform(-1, 1, len(P)), rng.uniform(0, 2 * np.pi, len(P))
    s = np.sqrt(1 - c * c)
    d = np.stack([s * np.cos(ph), s * np.sin(ph), c], axis=1) * q[:, None]
    out = []
    for m, sign in ((m1, 1), (m2, -1)):
        rest = np.column_stack([np.sqrt(m * m + q * q), sign * d])
        out.append(spin.boost(rest.T, -P[:, 1:].T / P[:, :1].T).T)
    return out


def ttToy(n, rng):
    """Semileptonic tt partons: (lep, nu, bl, bh, q1, q2), each (n, 4), massless decay products, on-shell W and t."""
    Mtt = rng.uniform(400, 1500, n)
    pT, y = rng.exponential(80, n), rng.uniform(-1.5, 1.5, n)
    E = np.sqrt(Mtt ** 2 + pT ** 2) * np.cosh(y)
    ph = rng.uniform(0, 2 * np.pi, n)
    tt = np.column_stack([E, pT * np.cos(ph), pT * np.sin(ph), np.sqrt(Mtt ** 2 + pT ** 2) * np.sinh(y)])
    tl, th = decay(tt, MT, MT, rng)
    Wl, bl = decay(tl, MWN, 0, rng)
    Wh, bh = decay(th, MWN, 0, rng)
    lep, nu = decay(Wl, 0, 0, rng)
    q1, q2 = decay(Wh, 0, 0, rng)
    return lep, nu, bl, bh, q1, q2


SIG = dict(lep=20.0, had=15.0, W=10.0)


class Assignment(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(11)
        self.n = 2000
        self.lep, self.nu, self.bl, self.bh, self.q1, self.q2 = ttToy(self.n, self.rng)

    def shuffled(self, parts):
        """jets (n, k, 4) in a random order per event, and the position of each input part."""
        J = np.stack(parts, axis=1)
        order = np.argsort(self.rng.uniform(size=J.shape[:2]), axis=1)
        J = np.take_along_axis(J, order[:, :, None], axis=1)
        return J, np.argsort(order, axis=1)

    def check(self, out, pos, which):
        np.testing.assert_array_equal(out['jets'], pos[:, which])
        self.assertLess(out['chi2'].max(), 1e-6)
        np.testing.assert_allclose(out['nu'][:, 3], self.nu[:, 3], atol=1e-6 * self.nu[:, 0].max())
        np.testing.assert_allclose(out['tlep'], self.lep + self.nu + self.bl, atol=1e-6 * self.nu[:, 0].max())

    def test_resolved(self):
        extra = decay(self.bl + self.bh, 0, 0, self.rng)[0]
        J, pos = self.shuffled([self.bl, self.bh, self.q1, self.q2, extra])
        ok = np.ones(J.shape[:2], bool)
        out = ttreco.assign(self.lep, self.nu[:, 1], self.nu[:, 2], J, ok, 'R', SIG, wOk=ok)
        w = np.sort(pos[:, 2:4], axis=1)
        np.testing.assert_array_equal(out['jets'][:, 2:], w)
        self.check(dict(out, jets=out['jets'][:, :2]), pos, [0, 1])
        np.testing.assert_allclose(out['thad'], self.bh + self.q1 + self.q2, atol=1e-6)

    def test_boosted_W_and_top(self):
        J, pos = self.shuffled([self.bl, self.bh])
        ok = np.ones(J.shape[:2], bool)
        out = ttreco.assign(self.lep, self.nu[:, 1], self.nu[:, 2], J, ok, 'W', SIG, had=self.q1 + self.q2)
        self.check(out, pos, [0, 1])
        J, pos = self.shuffled([self.bl, decay(self.bl + self.bh, 0, 0, self.rng)[0]])
        out = ttreco.assign(self.lep, self.nu[:, 1], self.nu[:, 2], J, ok, 'T', SIG, had=self.q1 + self.q2 + self.bh)
        self.check(out, pos, [0])

    def test_candidate_mask(self):
        J, pos = self.shuffled([self.bl, self.bh])
        ok = np.ones(J.shape[:2], bool)
        ok[np.arange(self.n), pos[:, 0]] = False
        ok[0] = False
        out = ttreco.assign(self.lep, self.nu[:, 1], self.nu[:, 2], J, ok, 'W', SIG, had=self.q1 + self.q2)
        self.assertTrue(np.all(out['jets'] == -1) and np.all(np.isinf(out['chi2'])))
        self.assertTrue(all(np.all(np.isnan(out[k])) for k in ('nu', 'tlep', 'thad', 'Whad')))


class Migration(unittest.TestCase):
    def test_known_matrix(self):
        t = np.array([0, 0, 0, 1, 1, 2, -1, 1, 3])
        r = np.array([0, 1, 0, 1, -1, 2, 0, 1, 1])
        M, pur, stab = ttreco.migration(t, r, 3)
        np.testing.assert_array_equal(M, [[2, 0, 0], [1, 2, 0], [0, 0, 1]])
        np.testing.assert_allclose(pur, [2 / 3, 2 / 4, 1])
        np.testing.assert_allclose(stab, [2 / 3, 2 / 3, 1])


def ptEtaPhiM(P):
    pt = np.hypot(P[..., 1], P[..., 2])
    return pt, np.arcsinh(P[..., 3] / pt), np.arctan2(P[..., 2], P[..., 1]), \
        np.sqrt(np.clip(P[..., 0] ** 2 - np.sum(P[..., 1:] ** 2, axis=-1), 0, None))


class Categories(unittest.TestCase):
    """Rows 0-3 boosted: T, W (m_SD 100, pT 450: not T), W that also qualifies for R (W wins), W-like with a b tag inside
    (none). Rows 4-5: toy partons as AK4 jets (b quarks tagged; row 5 with only one tag), no AK8 candidate."""

    def records(self):
        rng = np.random.default_rng(4)
        lep, nu, bl, bh, q1, q2 = ttToy(400, rng)
        pt = np.array([ptEtaPhiM(q)[0] for q in (bl, bh, q1, q2)])
        k = np.flatnonzero(np.all(pt > 40, axis=0))[:2]          # two toy events with four jets above 30 GeV
        n = 6
        d = dict(r4_has=np.array([1, 1, 1, 1, 0, 0], bool), r4_bScore1=np.array([.9, .9, .9, .9, np.nan, np.nan]),
                 r4_jet_msoftdrop=np.array([170., 100., 85., 85., np.nan, np.nan]),
                 r4_jet_pt=np.array([500., 450., 300., 300., np.nan, np.nan]),
                 r4_top3_btag_mass=np.array([80., 80., np.nan, np.nan, np.nan, np.nan]),
                 r4_bScoreIn=np.array([.9, .01, .01, .5, np.nan, np.nan]))
        for c in ('pt', 'eta', 'phi', 'mass', 'b'):
            d['ak4_' + c] = np.full((n, 10), np.nan)
        for r, e in zip((4, 5), k):
            v = ptEtaPhiM(np.stack([bl[e], bh[e], q1[e], q2[e]]))
            for c, x in zip(('pt', 'eta', 'phi', 'mass'), v):
                d['ak4_' + c][r, :4] = x
            d['ak4_b'][r, :4] = [.9, .9 if r == 4 else .05, .02, .03]
        for c in ('pt', 'eta', 'phi', 'mass', 'b'):
            d['ak4_' + c][2] = d['ak4_' + c][4]
        lp = ptEtaPhiM(lep)
        rows = np.array([k[0]] * 4 + list(k))                    # the boosted rows reuse the first toy event's lepton
        d['lep_pt'], d['lep_eta'], d['lep_phi'] = (x[rows] for x in lp[:3])
        d['met_pt'], d['met_phi'] = np.hypot(nu[rows, 1], nu[rows, 2]), np.arctan2(nu[rows, 2], nu[rows, 1])
        return d

    def test_assignment_of_rows(self):
        d = self.records()
        c = ttreco.categories(d, SIG)
        self.assertEqual(list(np.flatnonzero(c['T'])), [0])
        self.assertEqual(list(np.flatnonzero(c['W'])), [1, 2])
        self.assertEqual(list(np.flatnonzero(c['R'])), [4])
        rec = lambda c, r: c['order'][r][c['assign']['jets'][r]]          # record columns of the chosen jets
        np.testing.assert_array_equal(rec(c, 4)[:2], [0, 1])
        np.testing.assert_array_equal(np.sort(rec(c, 4)[2:]), [2, 3])
        c1 = ttreco.categories(d, SIG, nb=1)
        self.assertEqual(list(np.flatnonzero(c1['R'])), [4, 5])
        np.testing.assert_array_equal(rec(c1, 5)[:2], [0, 1])
        np.testing.assert_array_equal(np.sort(rec(c1, 5)[2:]), [2, 3])

    def test_cleaning_order_and_tagged_W_jets(self):
        d = self.records()
        rec = lambda c, r: c['order'][r][c['assign']['jets'][r]]
        lead = lambda: np.argmax(np.nan_to_num(d['ak4_pt'][4, :4]))
        # a tagged jet on the lepton makes row 5 two-tag only without the Delta R > 0.4 cleaning
        for k, v in (('pt', 300.), ('eta', d['lep_eta'][5]), ('phi', d['lep_phi'][5]), ('mass', 5.), ('b', .9)):
            d['ak4_' + k][5, 4] = v
        # row 4: two soft untagged jets in the first columns; with nJets = 4 the four partons survive only by pT order
        for c in ('pt', 'eta', 'phi', 'mass', 'b'):
            d['ak4_' + c][4] = np.r_[[np.nan, np.nan], d['ak4_' + c][4, :4], np.full(4, np.nan)]
        d['ak4_pt'][4, :2], d['ak4_eta'][4, :2], d['ak4_phi'][4, :2] = 31., 2.3, [0., 3.]
        d['ak4_mass'][4, :2], d['ak4_b'][4, :2] = 1., .01
        d['ak4_b'][4, 4] = .9                                  # q1 b-tagged: must still be usable as a W jet
        c = ttreco.categories(d, SIG, nJets=4)
        self.assertEqual(list(np.flatnonzero(c['R'])), [4])
        np.testing.assert_array_equal(rec(c, 4)[:2], [2, 3])
        np.testing.assert_array_equal(np.sort(rec(c, 4)[2:]), [4, 5])


if __name__ == '__main__':
    unittest.main()
