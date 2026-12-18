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


class ContainmentMoments(unittest.TestCase):
    def test_moment_table(self):
        # card A's table: mean of 3c^2 - 1 and s^2 cos 2phi over contained uniform decays at y = 0 (independent toy
        # S/tools/edge_toy.py, 2M decays)
        rng = np.random.default_rng(12)
        c, phi = rng.uniform(-1, 1, 400000), rng.uniform(0, 2 * np.pi, 400000)
        for pt, p2, c2 in [(200, -0.611, -0.016), (250, -0.460, -0.008), (300, -0.351, -0.004), (450, -0.178, -0.001)]:
            d = ttreco.momentShift(np.arccos(c), phi, ttreco.contained(np.arccos(c), phi, MW, pt, 0.0, 0.3))
            self.assertAlmostEqual(d[4], p2, delta=0.006)
            self.assertAlmostEqual(d[7], c2, delta=0.003)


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

    def test_jackknife_error(self):
        # a random 40% subset: Var(mean_sel - mean_all) = Var(c) (1/n_sel - 1/n) exactly; the jackknife must agree
        rng = np.random.default_rng(3)
        n, deltas, sigmas = 20000, [], []
        for _ in range(40):
            c, phi = rng.uniform(-1, 1, n), rng.uniform(0, 2 * np.pi, n)
            sel = rng.uniform(size=n) < 0.4
            d, e = ttreco.momentShift(np.arccos(c), phi, sel, groups=np.arange(n) % 20)
            deltas.append(d[1])
            sigmas.append(e[1])
        expect = np.sqrt((1 / 3) * (1 / (0.4 * n) - 1 / n))
        self.assertAlmostEqual(np.mean(sigmas) / expect, 1, delta=0.08)
        self.assertAlmostEqual(np.std(deltas, ddof=1) / expect, 1, delta=0.3)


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

    def test_calibration_dense_with_empty_cells(self):
        # null replicas of a factorised hard-edge selection (cells pinned at eps = 0) on fixed counts: uniform p
        from scipy.stats import kstest
        rng = np.random.default_rng(8)
        e = np.linspace(-1, 1, 7)
        c1, c2 = rng.uniform(-1, 1, (2, 20000))
        N = np.histogram2d(c1, c2, [e, e])[0]
        P = np.outer(np.where(np.abs(e[:-1] + 1 / 6) < 0.65, 0.7, 0.0), np.where(e[:-1] + 1 / 6 > -0.75, 0.8, 0.0))
        r = [ttreco.productTest(N, rng.binomial(N.astype(int), P), 30, thin=10, rng=rng) for _ in range(60)]
        self.assertGreater(kstest([x[1] for x in r], 'uniform').pvalue, 0.01)
        self.assertGreater(kstest([x[3] for x in r], 'uniform').pvalue, 0.01)

    def test_calibration_sparse(self):
        # about one event per cell and 0.6 selected events per fitted parameter (the pilot's occupancy): replicas of an
        # exact product must give uniform p-values; a parametric bootstrap from the fitted product gives p < 0.05 in
        # about half of them
        from scipy.stats import kstest
        rng = np.random.default_rng(21)
        I = 30
        P = np.outer(rng.uniform(0.05, 0.3, I), rng.uniform(0.3, 1.0, I))
        N = rng.poisson(1.0, (I, I)).astype(float)
        p = np.array([ttreco.productTest(N, rng.binomial(N.astype(int), P), 40, thin=20, rng=rng)[1]
                      for _ in range(50)])
        self.assertLess(np.mean(p < 0.05), 0.15)
        self.assertGreater(kstest(p, 'uniform').pvalue, 0.01)

    def test_null_passes_and_plant_fails(self):
        rng = np.random.default_rng(5)
        for C in (0.0, 0.3):
            D, p, _, _ = ttreco.productTest(*correlatedToy(300000, C, 0.0, rng), 40, thin=10, rng=rng)
            self.assertGreater(p, 0.01, (C, D))
        D, p, _, _ = ttreco.productTest(*correlatedToy(300000, 0.3, 0.1, rng), 40, thin=10, rng=rng)
        self.assertLess(p, 0.05, D)


class WitnessPlant(unittest.TestCase):
    """A smooth 20 x 20 table: omega has additive and interaction parts."""
    def setUp(self):
        c = np.linspace(-0.95, 0.95, 20)
        self.c = c
        self.N = np.full((20, 20), 2000.0)
        self.P = np.outer(0.05 + 0.25 * (1 + c) / 2, 0.4 + 0.5 * (1 - c ** 2))
        self.omega = 0.5 * c[:, None] + 0.3 * c[None, :] ** 2 + np.outer(c, c) + 0.6 * np.outer(c ** 2, c)

    def scaledNoncentrality(self, d):
        # noncentrality of the plant d rescaled to a shift of 0.01 after the refit (quadratic in the amplitude)
        shift, Pr = ttreco.selectedShift(self.N, self.P, d, self.omega)
        return ttreco.deviance(self.N, self.N * np.clip(self.P * (1 + d), 0, 1), Pr) * (0.01 / shift) ** 2

    def test_shift_after_refit(self):
        delta, kappa, h = ttreco.witnessPlant(self.N, self.P, self.omega)
        self.assertAlmostEqual(ttreco.selectedShift(self.N, self.P, delta, self.omega)[0], 0.01, delta=3e-4)

    def test_additive_part_is_absorbed(self):
        S = self.N * self.P
        g = self.omega - np.sum(S * self.omega) / S.sum()
        add = 0.02 * (g - ttreco.additiveResidual(g, S / (1 - self.P)))
        before = np.sum(S * add * self.omega) / S.sum() - np.sum(S * add) / S.sum() * np.sum(S * self.omega) / S.sum()
        self.assertGreater(abs(before), 2e-3)
        self.assertLess(abs(ttreco.selectedShift(self.N, self.P, add, self.omega)[0]), 0.03 * abs(before))

    def test_least_detectable(self):
        delta = ttreco.witnessPlant(self.N, self.P, self.omega)[0]
        lam = self.scaledNoncentrality(delta)
        c = self.c
        for d in (np.outer(c, c), np.outer(c ** 2, c), np.outer(c, c ** 2 - 0.3)):
            self.assertLess(lam, self.scaledNoncentrality(0.1 * d) * 0.999)

    def test_fisher_factor_at_high_efficiency(self):
        # at P up to 0.78 the plant without the (1 - P) factor is 8% more detectable; the factor must be kept
        c = self.c
        self.P = np.outer(0.05 + (0.8 / 0.9 - 0.05) * (1 + c) / 2, 0.4 + 0.5 * (1 - c ** 2))
        lam = self.scaledNoncentrality(ttreco.witnessPlant(self.N, self.P, self.omega)[0])
        plain = ttreco.additiveResidual(self.omega, self.N * self.P / (1 - self.P))
        self.assertLess(lam, 0.97 * self.scaledNoncentrality(0.01 * plain))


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
    (none). Rows 4-5: toy partons as AK4 jets (b quarks tagged; row 5 with only one tag), no AK8 candidate. Row 6:
    W-like whose only b tag outside the AK8 jet is the lepton's own jet (none)."""

    def records(self):
        rng = np.random.default_rng(4)
        lep, nu, bl, bh, q1, q2 = ttToy(400, rng)
        pt = np.array([ptEtaPhiM(q)[0] for q in (bl, bh, q1, q2)])
        k = np.flatnonzero(np.all(pt > 40, axis=0))[:2]          # two toy events with four jets above 30 GeV
        n = 7
        d = dict(r4_has=np.array([1, 1, 1, 1, 0, 0, 1], bool),
                 r4_jet_msoftdrop=np.array([170., 100., 85., 85., np.nan, np.nan, 85.]),
                 r4_jet_pt=np.array([500., 450., 300., 300., np.nan, np.nan, 300.]),
                 r4_top3_btag_mass=np.array([80., 80., np.nan, np.nan, np.nan, np.nan, np.nan]))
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
        rows = np.array([k[0]] * 4 + list(k) + [k[0]])            # the boosted rows reuse the first toy event's lepton
        d['lep_pt'], d['lep_eta'], d['lep_phi'] = (x[rows] for x in lp[:3])
        d['met_pt'], d['met_phi'] = np.hypot(nu[rows, 1], nu[rows, 2]), np.arctan2(nu[rows, 2], nu[rows, 1])
        # AK8 axis: opposite the lepton in rows 0, 1, 3, 6; in row 2 a point at Delta R > 1 from its jets and lepton
        le, lph = d['lep_eta'][0], d['lep_phi'][0]
        d['r4_jet_eta'], d['r4_jet_phi'] = np.full(n, np.nan), np.full(n, np.nan)
        d['r4_jet_eta'][[0, 1, 3, 6]], d['r4_jet_phi'][[0, 1, 3, 6]] = 0.0, lph + np.pi
        dist = lambda e, p, E, P: np.hypot(e - E, (p - P + np.pi) % (2 * np.pi) - np.pi)
        grid = [(e, p) for e in np.linspace(-2.3, 2.3, 24) for p in np.linspace(-3, 3, 31)]
        far = [g for g in grid if np.nanmin(dist(*g, np.r_[d['ak4_eta'][2, :4], le], np.r_[d['ak4_phi'][2, :4], lph]))
               > 1.0]
        d['r4_jet_eta'][2], d['r4_jet_phi'][2] = far[0]
        put = lambda r, col, e, p, b: [d['ak4_' + c].__setitem__((r, col), v) for c, v in
                                       (('pt', 60.), ('eta', e), ('phi', p), ('mass', 8.), ('b', b))]
        for r in (0, 1, 3):
            put(r, 0, 0.0, lph + np.pi + 1.5, .9)                # tagged, outside the AK8 jet and away from the lepton
        put(3, 1, 0.3, lph + np.pi + 0.3, .9)                     # tagged, inside the AK8 jet
        put(6, 0, le + 0.03, lph + 0.02, .9)                      # tagged, on the lepton
        return d

    def test_assignment_of_rows(self):
        d = self.records()
        c = ttreco.categories(d, SIG)
        self.assertEqual(list(np.flatnonzero(c['T'])), [0])
        self.assertEqual(list(np.flatnonzero(c['W'])), [1, 2])
        self.assertEqual(list(np.flatnonzero(c['R'])), [4])
        self.assertEqual(c['assignT']['jets'][0, 0], 0)                    # the tagged jet outside the AK8 jet
        self.assertTrue(np.isinf(c['assignW']['chi2'][1]))                 # one b candidate: no W hypothesis
        np.testing.assert_array_equal(np.sort(c['assignW']['jets'][2]), [0, 1])   # the two tagged jets of row 2
        rec = lambda c, r: c['order'][r][c['assign']['jets'][r]]          # record columns of the chosen jets
        np.testing.assert_array_equal(rec(c, 4)[:2], [0, 1])
        np.testing.assert_array_equal(np.sort(rec(c, 4)[2:]), [2, 3])
        c1 = ttreco.categories(d, SIG, nb=1)
        self.assertEqual(list(np.flatnonzero(c1['R'])), [4, 5])
        np.testing.assert_array_equal(rec(c1, 5)[:2], [0, 1])
        np.testing.assert_array_equal(np.sort(rec(c1, 5)[2:]), [2, 3])

    def test_reco_quantities_on_partons(self):
        # row 4: the partons as jets and MET = the neutrino, so the reconstruction equals the truth
        rng = np.random.default_rng(4)
        lep, nu, bl, bh, q1, q2 = ttToy(400, rng)
        pt = np.array([ptEtaPhiM(q)[0] for q in (bl, bh, q1, q2)])
        e = np.flatnonzero(np.all(pt > 40, axis=0))[0]
        d = self.records()
        for charge in (1.0, -1.0):
            d['lep_charge'] = np.full(7, charge)
            d['r4_top3_btag_pt'] = np.full(7, np.nan)
            q = ttreco.recoQuantities(d, ttreco.categories(d, SIG))
            self.assertEqual(q['cat'][4], 3)
            fl = nu[e] if charge > 0 else lep[e]
            T = lambda v: v[:, None]
            a = ttreco.decayAngles(T(bh[e] + q1[e] + q2[e]), T(lep[e] + nu[e] + bl[e]), T(q1[e] + q2[e]),
                                   T(lep[e] + nu[e]), T(q1[e]), T(fl), np.array([charge < 0]))
            for (w, frame), (th, ph) in a.items():
                got = q['%s_%s_c' % (w, frame)][4]
                if w == 'h':
                    self.assertAlmostEqual(abs(got), abs(np.cos(th[0])), delta=1e-6)
                else:
                    self.assertAlmostEqual(got, np.cos(th[0]), delta=1e-6)
                    self.assertAlmostEqual(np.cos(q['%s_%s_phi' % (w, frame)][4] - ph[0]), 1, delta=1e-9)
            self.assertAlmostEqual(q['mtt'][4], ptEtaPhiM(lep[e] + nu[e] + bl[e] + bh[e] + q1[e] + q2[e])[3], delta=1e-4)
            self.assertAlmostEqual(q['nu_pz'][4], nu[e, 3], delta=1e-6 * nu[e, 0])
            self.assertEqual(list(q['cat']), [1, 2, 2, 0, 3, 0, 0])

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


def restFrameAngles(parent, other, W, f):
    """Independent top-frame angles: 4x4 boost matrices composed lab -> tt -> parent -> W applied to f; z = the W
    direction in the parent's rest frame, x toward the parent's direction in the tt frame."""
    def B(P):
        b = P[1:] / P[0]
        b2 = b @ b
        g = 1 / np.sqrt(1 - b2)
        L = np.eye(4)
        L[0, 0], L[0, 1:], L[1:, 0] = g, -g * b, -g * b
        L[1:, 1:] += (g - 1) * np.outer(b, b) / b2
        return L
    out = []
    for i in range(parent.shape[1]):
        Ltt = B(parent[:, i] + other[:, i])
        Lt = B(Ltt @ parent[:, i]) @ Ltt
        Wt = Lt @ W[:, i]
        p = (B(Wt) @ Lt @ f[:, i])[1:]
        z = Wt[1:] / np.linalg.norm(Wt[1:])
        k = (Ltt @ parent[:, i])[1:]
        x = k - (k @ z) * z
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        out.append((np.arccos(p @ z / np.linalg.norm(p)), np.arctan2(p @ y, p @ x)))
    return np.array(out).T


class DecayAngles(unittest.TestCase):
    def test_top_frame_and_lab(self):
        rng = np.random.default_rng(21)
        lep, nu, bl, bh, q1, q2 = (v.T for v in ttToy(300, rng))
        tl, th, Wl, Wh = lep + nu + bl, q1 + q2 + bh, lep + nu, q1 + q2
        hadPlus = rng.uniform(size=300) < 0.5
        a = ttreco.decayAngles(th, tl, Wh, Wl, q1, lep, hadPlus)
        for key, t, W, f in (('h', th, Wh, q1), ('l', tl, Wl, lep)):
            plus = hadPlus if key == 'h' else ~hadPlus
            ref = restFrameAngles(t, tl if key == 'h' else th, W, f)
            np.testing.assert_allclose(np.cos(a[key, 'top'][0]), np.cos(ref[0]), atol=1e-7)
            np.testing.assert_allclose(np.cos(a[key, 'top'][1] - ref[1]), 1, atol=1e-7)
            np.testing.assert_allclose(np.cos(a[key, 'top'][0]), np.cos(spin.helicityAnglesP4(W, f, frame=t)[0]),
                                       atol=1e-7)
            np.testing.assert_allclose(np.array(a[key, 'lab']), np.array(spin.helicityAnglesP4(W, f)), atol=1e-9)


class TruthQuantities(unittest.TestCase):
    def test_neutrino_mass_and_top_frame_direction(self):
        # leptonic W+: the fermion (pdgId > 0) is the neutrino; leptonic W-: the charged lepton, the neutrino the other
        rng = np.random.default_rng(22)
        lep, nu, bl, bh, q1, q2 = (v.T for v in ttToy(400, rng))
        tl, th, Wl, Wh = lep + nu + bl, q1 + q2 + bh, lep + nu, q1 + q2
        hadPlus = rng.uniform(size=400) < 0.5
        fLep = np.where(hadPlus, lep, nu)
        out = ttreco.truthQuantities(th, tl, Wh, Wl, q1, fLep, hadPlus)
        np.testing.assert_allclose(out['nu_pz'], nu[3], atol=1e-9)
        tt = th + tl
        np.testing.assert_allclose(out['mtt'], np.sqrt(tt[0] ** 2 - np.sum(tt[1:] ** 2, axis=0)), rtol=1e-9)
        np.testing.assert_allclose(out['Wl_pt'], np.hypot(Wl[1], Wl[2]), rtol=1e-12)
        # q: the W direction in its top's rest frame is opposite to the b's there
        for key, t, b in (('h', th, bh), ('l', tl, bl)):
            pb = spin.boost(b, t[1:] / t[0])[1:]
            pb /= np.linalg.norm(pb, axis=0)
            np.testing.assert_allclose(out['q%s_c' % key], -pb[2], atol=1e-9)
            np.testing.assert_allclose(np.cos(out['q%s_phi' % key] - np.arctan2(-pb[1], -pb[0])), 1, atol=1e-9)


class MigrationClosure(unittest.TestCase):
    def toyHalves(self, rng, n=4000):
        # true column in -1..3 (under, 3 bins, over), reco = true - 1, true, true + 1 with probabilities 0.05, 0.7,
        # 0.25 (lost outside 0..2): an asymmetric response, so that its transpose differs; weights 0.5..1.5
        def half():
            t = rng.choice(np.arange(-1, 4), size=n, p=[0.1, 0.3, 0.3, 0.2, 0.1])
            r = t + rng.choice([-1, 0, 1], size=n, p=[0.05, 0.7, 0.25])
            return t, r, rng.uniform(0.5, 1.5, n)
        return half(), half()

    def test_chi2_follows_ndf(self):
        rng = np.random.default_rng(31)
        chi = [ttreco.migrationClosure(*A, *B, 3, 3)['chi2'] for A, B in (self.toyHalves(rng) for _ in range(300))]
        self.assertAlmostEqual(np.mean(chi) / 3, 1, delta=0.15)
        self.assertEqual(ttreco.migrationClosure(*self.toyHalves(rng)[0], *self.toyHalves(rng)[1], 3, 3)['ndf'], 3)

    def test_chi2_follows_ndf_without_losses(self):
        # every event reconstructed in range: sum_i (obs - pred)_i = 0, so ndf = 2
        rng = np.random.default_rng(33)
        out = [ttreco.migrationClosure(A[0], np.clip(A[1], 0, 2), A[2], B[0], np.clip(B[1], 0, 2), B[2], 3, 3)
               for A, B in (self.toyHalves(rng) for _ in range(300))]
        self.assertEqual(out[0]['ndf'], 2)
        self.assertAlmostEqual(np.mean([o['chi2'] for o in out]) / 2, 1, delta=0.15)

    def test_transposed_response_fails(self):
        rng = np.random.default_rng(32)
        A, B = self.toyHalves(rng, 20000)
        self.assertGreater(ttreco.migrationClosure(*A, *B, 3, 3, transpose=True)['chi2'], 30)


class R1bRule(unittest.TestCase):
    def test_two_tag_events_unchanged(self):
        # smeared toy jets with both b tagged: R1b must not add an untagged b candidate; the event is chosen so that
        # allowing every jet as a b candidate changes the chi2 assignment
        rng = np.random.default_rng(31)
        parts = ttToy(3000, rng)
        lep, nu = parts[0], parts[1]
        J = np.stack(parts[2:], axis=1) * rng.normal(1, 0.15, (3000, 4, 1))
        tagged = np.zeros((3000, 4), bool)
        tagged[:, :2] = True
        a2 = ttreco.assign(lep, nu[:, 1], nu[:, 2], J, tagged, 'R', SIG, wOk=np.ones((3000, 4), bool))
        aAll = ttreco.assign(lep, nu[:, 1], nu[:, 2], J, np.ones((3000, 4), bool), 'R', SIG,
                             wOk=np.ones((3000, 4), bool))
        pt = np.array([ptEtaPhiM(J[:, i])[0] for i in range(4)]).T
        mjj = ptEtaPhiM(a2['Whad'])[3]
        lp = ptEtaPhiM(lep)
        far = np.all([np.hypot(ptEtaPhiM(J[:, i])[1] - lp[1], (ptEtaPhiM(J[:, i])[2] - lp[2] + np.pi) % (2 * np.pi) -
                               np.pi) > 0.5 for i in range(4)], axis=0)
        ok = far & (np.isfinite(a2['chi2']) & np.any(a2['jets'][:, :2] != aAll['jets'][:, :2], axis=1) &
              np.all(pt > 35, axis=1) & (mjj > 62) & (mjj < 98))
        e = np.flatnonzero(ok)[:3]
        self.assertEqual(len(e), 3)
        v = [ptEtaPhiM(J[e, i]) for i in range(4)]
        d = {'r4_has': np.zeros(3, bool)}
        for k in ('jet_eta', 'jet_phi', 'jet_msoftdrop', 'jet_pt', 'top3_btag_mass'):
            d['r4_' + k] = np.full(3, np.nan)
        for j, c in enumerate(('pt', 'eta', 'phi', 'mass')):
            d['ak4_' + c] = np.stack([x[j] for x in v], axis=1)
        d['ak4_b'] = np.tile([.9, .9, .02, .03], (3, 1))
        lp = ptEtaPhiM(lep[e])
        d['lep_pt'], d['lep_eta'], d['lep_phi'] = lp[:3]
        d['met_pt'], d['met_phi'] = np.hypot(nu[e, 1], nu[e, 2]), np.arctan2(nu[e, 2], nu[e, 1])
        c2, c1 = ttreco.categories(d, SIG, nb=2), ttreco.categories(d, SIG, nb=1)
        rec = lambda c: np.take_along_axis(c['order'], np.maximum(c['assign']['jets'], 0), axis=1)
        self.assertTrue(np.all(c2['R']))
        np.testing.assert_array_equal(c1['R'], c2['R'])
        np.testing.assert_array_equal(rec(c1), rec(c2))
        np.testing.assert_array_equal(np.sort(rec(c2)[:, :2], axis=1), np.tile([0, 1], (3, 1)))


class CoreGauss(unittest.TestCase):
    def test_core_with_tails(self):
        rng = np.random.default_rng(51)
        x = np.r_[rng.normal(173, 17, 200000), rng.uniform(50, 400, 40000)]
        m, s = ttreco.coreGauss(x)
        self.assertAlmostEqual(m, 173, delta=0.3)
        self.assertAlmostEqual(s, 17, delta=0.5)


class LogLink(unittest.TestCase):
    def test_planted_interaction(self):
        rng = np.random.default_rng(41)
        n = 400000
        th, ph = np.arccos(rng.uniform(-1, 1, (2, n))), rng.uniform(0, 2 * np.pi, (2, n))
        Yh, Yl = spin.testFunctions(th[0], ph[0])[1:], spin.testFunctions(th[1], ph[1])[1:]
        al = np.array([0.1, -0.05, 0.02, -0.15, 0.03, 0, 0.04, 0])
        be = np.array([0.2, 0, 0, 0.05, 0, 0, -0.03, 0])
        eps = np.exp(-1.2 + al @ Yh + be @ Yl + 0.1 * Yh[0] * Yl[0])
        g, err, x = ttreco.logLinkFit(Yh, Yl, rng.uniform(size=n) < eps)
        self.assertLess(abs(g[0, 0] - 0.1) / err[0, 0], 3.5)
        self.assertGreater(0.1 / err[0, 0], 5)
        pull = np.delete(g.ravel(), 0) / np.delete(err.ravel(), 0)
        self.assertLess(np.mean(pull ** 2), 1.6)
        np.testing.assert_allclose(x[1:9], al, atol=4 * err.max() * 3)


class Jackknife(unittest.TestCase):
    def test_mean_error(self):
        x = np.random.default_rng(3).normal(1.0, 2.0, 20000)
        full, sig = ttreco.jackknife(lambda k: x[k].mean(), np.arange(len(x)) % 20)
        self.assertAlmostEqual(float(full), x.mean())
        self.assertAlmostEqual(float(sig), x.std() / np.sqrt(len(x)), delta=0.35 * x.std() / np.sqrt(len(x)))


class WSelect(unittest.TestCase):
    """Three events, two jets each. 0: jet 0 passes everything. 1: jet 0 fails the window, jet 1 passes everything.
    2: jet 0 fails |eta|, jet 1 passes everything."""
    def setUp(self):
        T, F = True, False
        f = {k: np.array([[T, T], [T, T], [T, T]]) for k in ('pt200', 'eta', 'id', 'noOverlap', 'window', 'noBIn', 'bOut',
                                                            'floor')}
        f['window'] = np.array([[T, T], [F, T], [T, T]])
        f['eta'] = np.array([[T, T], [T, T], [F, T]])
        self.f = f

    def test_candidate_and_removals(self):
        sel, cand = ttreco.wSelect(self.f)
        self.assertEqual(sel.tolist(), [True, False, True])
        self.assertEqual(cand.tolist(), [0, 0, 1])
        self.assertEqual(ttreco.wSelect(self.f, ['window'])[0].tolist(), [True, True, True])
        self.assertEqual(ttreco.wSelect(self.f, ['leading'])[0].tolist(), [True, True, True])
        sel, cand = ttreco.wSelect(self.f, ['eta'])
        self.assertEqual(sel.tolist(), [True, False, True])
        self.assertEqual(cand.tolist(), [0, 0, 0])
        with self.assertRaises(KeyError):
            ttreco.wSelect(self.f, ['windw'])

    def test_requirements_flags(self):
        nan = np.nan
        jets = dict(pt=np.array([[250.0, 150.0]]), eta=np.array([[0.0, 2.45]]), phi=np.array([[0.0, 1.0]]),
                    mass=np.array([[80.0, 120.0]]), id=np.array([[True, True]]), overlap=None)
        b = (np.array([[0.5, 0.0, nan]]), np.array([[0.0, 3.0, nan]]), np.array([[True, True, False]]))
        f = ttreco.wRequirements(jets, (np.array([0.0]), np.array([0.3])), b, ptFloor=180)
        self.assertEqual(f['pt200'].tolist(), [[True, False]])
        self.assertEqual(f['eta'].tolist(), [[True, False]])
        self.assertEqual(f['noOverlap'].tolist(), [[False, True]])
        self.assertEqual(f['window'].tolist(), [[True, False]])
        self.assertEqual(f['noBIn'].tolist(), [[False, True]])
        self.assertEqual(f['bOut'].tolist(), [[True, True]])
        self.assertEqual(f['floor'].tolist(), [[True, False]])


class MomentShiftCovariance(unittest.TestCase):
    def test_covariance_matches_replicas(self):
        # the influence covariance of one sample against the spread of Delta over independent samples
        rng = np.random.default_rng(11)
        draws = []
        for k in range(400):
            n = 4000
            th, ph = np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)
            sel = rng.uniform(size=n) < 0.3 + 0.4 * np.cos(th) ** 2
            w = rng.exponential(1.0, n)
            d, c = ttreco.momentShift(th, ph, sel, w, cov=True)
            draws.append(d)
            if k == 0:
                c0 = c
        emp = np.cov(np.array(draws)[:, 1:].T)
        ratio = np.diag(c0)[1:] / np.diag(emp)
        self.assertTrue(np.all(np.abs(ratio - 1) < 0.25), ratio)
        corr = lambda m: m / np.sqrt(np.outer(np.diag(m), np.diag(m)))
        self.assertLess(np.max(np.abs(corr(c0[1:, 1:]) - corr(emp))), 0.2)


class WPartner(unittest.TestCase):
    def test_pair_mass_massless(self):
        pt1, pt2, deta, dphi = 300.0, 50.0, 0.7, 0.9
        m = ttreco.pairMass((np.array([pt1]), np.array([0.2]), np.array([0.1]), np.array([0.0])),
                            (np.array([pt2]), np.array([0.2 + deta]), np.array([0.1 - dphi]), np.array([0.0])))
        self.assertAlmostEqual(m[0], np.sqrt(2 * pt1 * pt2 * (np.cosh(deta) - np.cos(dphi))), places=6)

    def test_pair_mass_massive_at_rest(self):
        # two equal masses, opposite pT at eta 0: M = 2 sqrt(pT^2 + m^2)
        m = ttreco.pairMass((np.array([30.0]), np.array([0.0]), np.array([0.0]), np.array([40.0])),
                            (np.array([30.0]), np.array([0.0]), np.array([np.pi]), np.array([40.0])))
        self.assertAlmostEqual(m[0], 100.0, places=6)

    def test_nearest_eligible(self):
        # AK4 jets by Delta R from the axis: 0.5 (inside), 0.85 (on the lepton), 0.9 (|eta| 2.6), 1.0 (b-tagged),
        # 1.1 (eligible), 1.3 (eligible, farther), 0.95 (pt 20); the axis (eta 1.7) is not the mass four-vector's
        eta0 = 1.7
        dr = np.array([[0.5, 0.85, 0.9, 1.0, 1.1, 1.3, 0.95]])
        ak4 = (np.array([[50.0, 61, 62, 63, 64, 65, 20]]), eta0 - dr, np.zeros((1, 7)), np.full((1, 7), 5.0),
               np.array([[0.0, 0, 0, 0.9, 0, 0, 0]]))
        ak4[1][0, 2] = eta0 + 0.9
        ak4[1][0, 1], ak4[2][0, 1] = eta0, 0.85
        jet = (np.array([300.0]), np.array([eta0 + 0.3]), np.array([0.0]), np.array([30.0]))
        axis = (np.array([eta0]), np.array([0.0]))
        lep = (np.array([eta0]), np.array([0.9]))
        idx, m = ttreco.wPartner(axis, jet, ak4, lep, 1.2)
        self.assertEqual(idx[0], 4)
        want = ttreco.pairMass(tuple(np.array([x]) for x in (300.0, eta0 + 0.3, 0.0, 30.0)),
                               tuple(np.array([x]) for x in (64.0, eta0 - 1.1, 0.0, 5.0)))
        self.assertAlmostEqual(m[0], want[0], places=6)
        self.assertEqual(ttreco.wPartner(axis, jet, ak4, lep, 1.05)[0][0], -1)


class MomentShiftCovarianceSelected(unittest.TestCase):
    def test_covariance_with_large_shift(self):
        # selection on cos(theta): Delta(c) about 0.4, so the selected-term centring matters
        rng = np.random.default_rng(12)
        draws = []
        for k in range(400):
            n = 4000
            th, ph = np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)
            sel = rng.uniform(size=n) < 0.05 + 0.9 * (np.cos(th) > 0.3)
            w = rng.exponential(1.0, n)
            d, c = ttreco.momentShift(th, ph, sel, w, cov=True)
            draws.append(d)
            if k == 0:
                c0 = c
        self.assertGreater(np.mean(draws, 0)[1], 0.3)
        ratio = np.diag(c0)[1:] / np.diag(np.cov(np.array(draws)[:, 1:].T))
        self.assertTrue(np.all(np.abs(ratio - 1) < 0.25), ratio)


class ShiftPermutationTest(unittest.TestCase):
    def pValue(self, rng, nA, nB, eff, nPerm, planted=False):
        n = nA + nB
        c, ph = rng.uniform(-1, 1, n), rng.uniform(-np.pi, np.pi, n)
        if planted:
            pr = np.where(np.arange(n) < nA, eff * (1 + c), eff)
        else:
            # the same angle-dependent selection in both samples: a large common shift
            pr = eff * 2.5 * ((c > 0.2) & (np.cos(ph) > -0.3))
        sel = rng.uniform(size=n) < pr
        from bvana import spin
        obs, perm = ttreco.shiftPermutationTest(spin.testFunctions(np.arccos(c), ph)[None], sel, np.ones(n),
                                                np.arange(n) < nA, nPerm, rng)
        return (1 + np.sum(perm[:, 0] >= obs[0])) / (1 + nPerm)

    def test_exact_at_forty_selected(self):
        # about 40 selected events in A against 10 times more: the exact null has mean p 26/51 and P(p <= 0.05) 2/51;
        # bounds at 3.5 sigma of 1000 nulls
        rng = np.random.default_rng(13)
        p = np.array([self.pValue(rng, 1000, 10000, 0.04, 50) for _ in range(1000)])
        self.assertLess(abs(p.mean() - 26 / 51), 3.5 * 0.29 / np.sqrt(1000))
        self.assertLess(np.mean(p <= 0.05), 2 / 51 + 3.5 * np.sqrt(2 / 51 * 49 / 51 / 1000))

    def test_planted_difference(self):
        # selection 0.05 (1 + cos theta) in A only: Delta(c) of A shifted by 1/3, about 6 sigma at 100 events
        rng = np.random.default_rng(14)
        self.assertLess(np.median([self.pValue(rng, 2000, 10000, 0.05, 200, planted=True) for _ in range(10)]), 0.01)


if __name__ == '__main__':
    unittest.main()
