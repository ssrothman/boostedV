"""Tests of bvana/sensitivity.py."""
import unittest

import numpy as np

from bvana import sensitivity as sv
import scriptpaths  # noqa: F401


class StatsAndSignificance(unittest.TestCase):
    def test_stats_match_explicit_block_vectors(self):
        rng = np.random.default_rng(1)
        V, w = rng.random((50, 3)), rng.normal(1, 0.5, 50)
        pt = rng.choice([250.0, 350.0, 1500.0], 50)
        st = sv.Stats(V, w, pt)
        nS = len(sv.PT_SLICES) - 1
        full = np.zeros((50, nS * 3))
        sl = {250.0: 0, 350.0: 1, 1500.0: 4}
        for j in range(50):
            full[j, sl[pt[j]] * 3:(sl[pt[j]] + 1) * 3] = V[j]
        np.testing.assert_allclose(st.H, w @ full)
        np.testing.assert_allclose(st.C, full.T @ (full * w[:, None]))
        np.testing.assert_allclose(st.Cmc, full.T @ (full * (w ** 2)[:, None]))
        edge = sv.Stats(np.ones((1, 3)), np.ones(1), np.array([300.0]))   # a slice's lower edge belongs to it
        self.assertEqual(np.flatnonzero(edge.H).tolist(), [3, 4, 5])
        tot = st + st
        np.testing.assert_allclose(tot.C, 2 * st.C)

    def test_one_bin_per_jet_is_poisson(self):
        """Each jet fills one bin with 1: C is diagonal with C_ii = b_i, so Z^2 = sum s_i^2 / b_i."""
        b, s = np.array([100.0, 400.0, 25.0]), np.array([10.0, 20.0, 5.0])
        z, shape = sv.significance(s, b, np.diag(b))
        self.assertAlmostEqual(z, np.sqrt(np.sum(s ** 2 / b)))
        self.assertAlmostEqual(sv.significance(0.1 * b, b, np.diag(b))[1], 0.0, places=6)
        self.assertGreater(shape, 0)

    def test_fully_correlated_bins_reduce_to_counting(self):
        """Every jet has the same row u: only the jet count carries information, Z = S / sqrt(N)."""
        u = np.array([0.1, 0.5, 0.3])
        N, S = 1e4, 300.0
        z, shape = sv.significance(S * u, N * u, N * np.outer(u, u))
        self.assertAlmostEqual(z, S / np.sqrt(N), places=6)
        self.assertAlmostEqual(shape, 0.0, places=6)
        C = N * np.outer(u, u)   # dropping the correlations overstates Z by sqrt(number of bins)
        self.assertAlmostEqual(sv.significance(S * u, N * u, np.diag(np.diag(C)))[0], np.sqrt(3) * z, places=6)

    def test_merging_bins_never_increases_z(self):
        """With a well-conditioned covariance, a linear projection (bin merging) cannot add information."""
        rng = np.random.default_rng(3)
        V, w = rng.random((5000, 8)), np.full(5000, 0.7)
        st = sv.Stats(V, w, np.full(5000, 250.0), np.array([200.0, np.inf]))
        s = 0.01 * st.H * np.linspace(0.5, 1.5, 8)
        z8 = sv.significance(s, st.H, st.C)
        A = np.kron(np.eye(4), np.ones((1, 2)))   # merge pairs of bins
        z4 = sv.significance(A @ s, A @ st.H, A @ st.C @ A.T)
        self.assertLess(z4[0], z8[0])
        self.assertLess(z4[1], z8[1])
        self.assertGreater(z4[1], 0)

    def test_shape_chi2(self):
        H = np.array([100.0, 300.0])
        self.assertAlmostEqual(sv.shapeChi2(H, np.diag(H), 2 * H)[0], 0.0)
        # two Poisson bins: p1 = 0.25 with variance p1 (1 - p1) / n against 0.2
        chi2, ndf = sv.shapeChi2(H, np.diag(H), np.array([1.0, 4.0]))
        self.assertEqual(ndf, 1)
        self.assertAlmostEqual(chi2, 0.05 ** 2 / (0.25 * 0.75 / 400))
        # a pure normalisation fluctuation (C + a H H^T) does not change the normalised shape's covariance
        H3, ref = np.array([100.0, 300.0, 50.0]), np.array([1.0, 2.0, 1.0])
        M = np.array([[100.0, 40.0, 0.0], [40.0, 300.0, 30.0], [0.0, 30.0, 50.0]])   # correlated bins
        self.assertAlmostEqual(sv.shapeChi2(H3, M + 0.3 * np.outer(H3, H3), ref)[0], sv.shapeChi2(H3, M, ref)[0], places=6)


    def test_sliced_shape_chi2_ignores_the_pt_spectrum(self):
        """Rescaling whole pT slices (a different jet-pT spectrum, same Delta R shapes) gives 0; the unsliced chi2
        does not; a shape change inside one slice is seen."""
        H = np.array([100.0, 300.0, 50.0, 20.0, 80.0, 40.0])
        C = np.diag(H)
        scale = np.repeat([1.0, 3.0], 3)
        self.assertAlmostEqual(sv.slicedShapeChi2(H * scale, C * scale, H, 2)[0], 0.0)
        self.assertGreater(sv.shapeChi2(H * scale, C * scale, H)[0], 1.0)
        bent = H * np.array([1.0, 1.0, 1.0, 1.3, 1.0, 1.0])
        chi2, ndf = sv.slicedShapeChi2(bent, np.diag(bent), H, 2)
        self.assertEqual(ndf, 4)
        self.assertGreater(chi2, 1.0)
        self.assertEqual(sv.slicedShapeChi2(np.r_[H[:3], 0, 0, 0], np.diag(np.r_[H[:3], 0, 0, 0]), H, 2)[1], 2)


class SignalOnlyBins(unittest.TestCase):
    def test_mc_term_never_increases_z(self):
        """A bin with signal but no background MC: adding the MC covariance (signal included) must not let it count."""
        s, b = np.array([5.0, 2.0]), np.array([100.0, 0.0])
        C, Cmc, sigCmc = np.diag(b), np.diag([1.0, 0.0]), np.diag([0.5, 0.04])
        z = sv.significance(s, b, C)[0]
        zmc = sv.significance(s, b, C + Cmc + sigCmc, support=np.diag(C) > 0)[0]
        self.assertAlmostEqual(z, 0.5)
        self.assertAlmostEqual(zmc, 5 / np.sqrt(101.5))
        self.assertGreater(sv.significance(s, b, C + Cmc + sigCmc)[0], 10)   # without the support: inflated


class Kinematics(unittest.TestCase):
    def test_peak_window(self):
        m = sv.peakWindow(np.array([0.3, 0.6, 0.9, 1.5]), np.array([300.0]), 91.0)
        self.assertEqual(m.tolist(), [[False, True, True, False]])   # x = 0.49, 0.99, 1.48, 2.47

    def test_cos_theta_helicity(self):
        mZ, beta = 91.0, 0.95
        g = 1 / np.sqrt(1 - beta ** 2)
        for th in (0.3, 1.2, 2.5):
            # rest-frame lepton in the x-z plane at angle th to the Z direction (x), Z boosted along x
            E, px, pz = mZ / 2, mZ / 2 * np.cos(th), mZ / 2 * np.sin(th)
            pxL = g * (px + beta * E)
            pt, eta = abs(pxL), np.arcsinh(pz / abs(pxL))
            phi = 0.0 if pxL > 0 else np.pi
            c = sv.cosThetaHelicity(np.array([pt]), np.array([eta]), np.array([phi]), np.array([g * beta * mZ]),
                                    np.array([0.0]), np.array([0.0]), np.array([mZ]))
            self.assertAlmostEqual(c[0], np.cos(th), places=9)




class Thresholds(unittest.TestCase):
    def test_per_slice_threshold_flattens_the_dy_efficiency(self):
        import sensitivityScan
        rng = np.random.default_rng(5)
        n = 40000
        pt = rng.choice([250.0, 700.0, 1200.0], n)
        x = rng.random(n) ** np.where(pt > 1000, 4.0, np.where(pt > 600, 2.0, 1.0))   # DY tagger shape depends on pT
        isDY, base, w = np.ones(n, bool), np.ones(n, bool), np.ones(n)
        keep = sensitivityScan.slicedThresholdMask(x, pt, base, isDY, w, 0.1, sensitivityScan.TEN_SLICES)
        for p in (250.0, 700.0, 1200.0):
            self.assertAlmostEqual(keep[pt == p].mean(), 0.1, delta=0.002)
        c = sensitivityScan.thresholds(x, base, isDY, w, True, effs=(0.1,))[0]
        glob = x > c
        self.assertAlmostEqual(glob.mean(), 0.1, delta=0.002)
        self.assertGreater(np.ptp([glob[pt == p].mean() for p in (250.0, 700.0, 1200.0)]), 0.1)   # global cut is not flat


class Groups(unittest.TestCase):
    def test_vv_jets_that_are_not_the_boson_are_background(self):
        import sensitivityScan
        d = {'weight': np.ones(4), 'truthStatus': np.array([0.0, 1.0, 3.0, 2.0])}
        self.assertEqual(sensitivityScan.groupColumn('ZZto2L2Q_powheg', d).tolist(), ['ZZ', 'VVother', 'VVother', 'VVother'])
        self.assertEqual(sensitivityScan.groupColumn('WZto2L2Q_powheg', d, split=False).tolist(), ['WZ'] * 4)
        self.assertEqual(sensitivityScan.groupColumn('ZH_Hto2B_Zto2L_powheg', d).tolist(), ['ZH', 'ZHother', 'ZHother', 'ZHother'])
        self.assertEqual(sensitivityScan.groupColumn('ZH_Hto2B_Zto2L_powheg', d, split=False).tolist(), ['ZH'] * 4)
        self.assertEqual(sensitivityScan.groupColumn('DYto2L-2Jets_MLL-50_PTLL-400to600', d).tolist(), ['DY'] * 4)
        with self.assertRaises(ValueError):
            sensitivityScan.groupColumn('WZto2L2Q_powheg', {'weight': np.ones(2)})
        with self.assertRaises(ValueError):
            sensitivityScan.groupColumn('ZH_Hto2B_Zto2L_powheg', {'weight': np.ones(2)})

    def test_load_tables_splits_unless_asked_not_to(self):
        import types
        from unittest import mock
        import sensitivityScan
        col = lambda x: types.SimpleNamespace(value=np.asarray(x, dtype=float))
        out = {'tables': {'mumu': {'r': {'WZto2L2Q_powheg': {'weight': col([1, 1]), 'truthStatus': col([0, 3])}}}}}
        with mock.patch.object(sensitivityScan, 'load', return_value=out):
            self.assertEqual(sensitivityScan.loadTables('x')['group'].tolist(), ['WZ', 'VVother'])
            self.assertEqual(sensitivityScan.loadTables('x', split=False)['group'].tolist(), ['WZ', 'WZ'])

    def test_vvother_is_background_of_the_evaluator(self):
        """Relabelling a WZ jet as VVother moves its yield from S to B."""
        import sensitivityScan
        rng = np.random.default_rng(5)
        n = 400
        g = np.where(np.arange(n) < 300, 'DY', 'WZ')
        t = {'group': g, 'weight': np.ones(n), 'pt': rng.uniform(200, 600, n), 'msd': rng.uniform(0, 200, n), 'absEta': np.zeros(n),
             'e2cn1': np.zeros((n, 42))}
        base = np.ones(n, bool)
        u = dict(t, group=np.where(np.arange(n) >= 390, 'VVother', g))
        a = sensitivityScan.Evaluator(t, base, 'msd', np.ones(40), 1.0).evaluate(base, 'VV')
        b = sensitivityScan.Evaluator(u, base, 'msd', np.ones(40), 1.0).evaluate(base, 'VV')
        self.assertEqual((a['S'], a['B']), (100, 300))
        self.assertEqual((b['S'], b['B']), (90, 310))
        v = dict(t, group=np.where(np.arange(n) >= 390, 'ZHother', g))
        c = sensitivityScan.Evaluator(v, base, 'msd', np.ones(40), 1.0).evaluate(base, 'VV')
        self.assertEqual((c['S'], c['B']), (90, 310))


class Templates(unittest.TestCase):
    """msd one-hot rows, '+'-joined observables and the (pT, |eta|) cells of the Evaluator."""

    def test_msd_rows(self):
        import sensitivityScan
        r = sensitivityScan.msdRows(np.array([-0.5, 0.0, 4.99, 5.0, 299.0, 300.0, 1e4]))
        np.testing.assert_array_equal(r.sum(axis=1), 1)
        self.assertEqual(r.argmax(axis=1).tolist(), [0, 0, 0, 1, 59, 60, 60])

    def test_vectors_join_and_rebin_only_e2c(self):
        import sensitivityScan
        rng = np.random.default_rng(2)
        t = {'e2cn1': rng.random((3, 42)), 'e2cn2': rng.random((3, 42)), 'msd': np.array([7.0, 90.0, 400.0]),
             'shape': rng.random((3, 100))}
        v = sensitivityScan.vectors(t, 'both+msd', rebin=2)
        self.assertEqual(v.shape, (3, 20 + 20 + 61))
        np.testing.assert_allclose(v[:, :20], t['e2cn1'][:, 1:-1].reshape(3, 20, 2).sum(axis=2))
        np.testing.assert_allclose(v[:, 20:40], t['e2cn2'][:, 1:-1].reshape(3, 20, 2).sum(axis=2))
        np.testing.assert_array_equal(v[:, 40:], sensitivityScan.msdRows(t['msd']))
        np.testing.assert_array_equal(sensitivityScan.vectors(t, 'shape'), t['shape'])   # no flow bins to strip
        with self.assertRaises(ValueError):
            sensitivityScan.vectors(t, 'shape', rebin=2)
        with self.assertRaises(ValueError):
            sensitivityScan.vectors(dict(t, e2cn1ptdR=t['e2cn1']), 'e2cn1ptdR', dRMin=0.01, centers=np.ones(8))
        with self.assertRaises(ValueError):
            sensitivityScan.vectors(dict(t, e2cn1ptlldR=t['e2cn1']), 'e2cn1ptlldR', dRMin=0.01, centers=np.ones(8))
        u = dict(t, e2cn1ptlldR=t['e2cn2'], e2cn2ptlldR=t['e2cn1'])
        np.testing.assert_array_equal(sensitivityScan.vectors(u, 'bothptlldR'), sensitivityScan.vectors(t, 'e2cn2+e2cn1'))

    def test_slice_var(self):
        """Z-pT slicing puts each jet in the slice of its zPt, not of its jet pT."""
        import sensitivityScan
        t = {'group': np.array(['DY', 'WZ', 'DY', 'WZ']), 'weight': np.ones(4), 'pt': np.array([250.0, 250, 450, 450]),
             'zPt': np.array([450.0, 450, 250, 250]), 'absEta': np.zeros(4), 'msd': np.array([10.0, 90, 10, 90]),
             'e2cn1': np.zeros((4, 42))}
        base, sl = np.ones(4, bool), np.array([200.0, 400.0, np.inf])
        jet = sensitivityScan.Evaluator(t, base, 'msd', None, 1.0, slices=sl)
        z = sensitivityScan.Evaluator(t, base, 'msd', None, 1.0, slices=sl, sliceVar='zPt')
        self.assertEqual(jet.key.tolist(), [0, 0, 1, 1])
        self.assertEqual(z.key.tolist(), [1, 1, 0, 0])

    def test_category(self):
        import sensitivityScan
        pt = np.array([250.0, 250.0, 350.0, 350.0, 150.0, 250.0, 300.0])
        eta = np.array([0.5, 1.5, 0.5, 1.0, 0.5, 2.5, 1.99])
        got = sensitivityScan.category(pt, eta, np.array([200.0, 300.0, np.inf]), np.array([0.0, 1.0, 2.0]))
        self.assertEqual(got.tolist(), [0, 1, 2, 3, -1, -1, 3])

    def test_eta_cells_in_the_evaluator(self):
        """msd templates in (pT x |eta|) cells: Z_tot^2 is the Poisson sum over the cell x mass bins."""
        import sensitivityScan
        rng = np.random.default_rng(3)
        n = 6000
        g = np.where(rng.random(n) < 0.8, 'DY', 'WZ')
        absEta = np.where(g == 'WZ', rng.random(n) * 0.8, rng.random(n) * 2.0)   # signal central
        t = {'group': g, 'weight': rng.uniform(0.5, 2.0, n), 'pt': rng.uniform(200, 600, n), 'absEta': absEta,
             'msd': np.where(g == 'WZ', rng.normal(90, 8, n), rng.exponential(40, n)), 'e2cn1': np.zeros((n, 42))}
        base = np.ones(n, bool)
        slices, etaS = np.array([200.0, 400.0, np.inf]), np.array([0.0, 1.0, 2.0])
        ev = sensitivityScan.Evaluator(t, base, 'msd', None, 1.0, slices=slices, etaSlices=etaS)
        st = ev.stats(base)
        cell = (np.searchsorted(slices, t['pt'], side='right') - 1) * 2 + (t['absEta'] >= 1.0)
        k = np.clip(np.searchsorted(sensitivityScan.MSD_EDGES, t['msd'], side='right') - 1, 0, 60)
        flat = cell * 61 + k
        hist = lambda m: np.bincount(flat[m], weights=t['weight'][m], minlength=4 * 61)
        s, b = hist(g == 'WZ'), hist(g == 'DY')
        np.testing.assert_allclose(st['WZ'].H, s)
        np.testing.assert_allclose(st['DY'].H, b)
        ok = b > 0
        z2 = (s[ok] ** 2 / b[ok]).sum()
        self.assertAlmostEqual(sv.significance(st['WZ'].H, st['DY'].H, st['DY'].C)[0] ** 2, z2, delta=1e-6 * z2)
        one = sensitivityScan.Evaluator(t, base, 'msd', None, 1.0, slices=slices).stats(base)
        z2one = sv.significance(one['WZ'].H, one['DY'].H, one['DY'].C)[0] ** 2
        self.assertGreater(z2, 1.2 * z2one)   # the |eta| cells separate the central signal


if __name__ == '__main__':
    unittest.main()
