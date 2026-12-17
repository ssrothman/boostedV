"""Known answers of studies/vpol/resolved.py: the estimators of two partons taken as the two jets (the decay angles
drawn), and the W candidate of random events against a brute-force choice written here."""
import itertools
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'studies', 'vpol'))
import resolved  # noqa: E402
from bvana import polar, spin  # noqa: E402


def partons(theta, phi, m, pt, eta, vphi):
    """(p_fermion, p_antifermion) (4, n) of a massless two-body decay with helicity-frame angles (theta, phi)."""
    (fx, fy, fz, fE), (ax, ay, az, aE) = polar.boostedPair(theta, phi, m, pt, eta, vphi)
    return np.stack([fE, fx, fy, fz]), np.stack([aE, ax, ay, az])


class TestTwoPartons(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(3)
        n = 400
        self.th, self.ph = np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)
        self.pt = rng.uniform(20, 400, n)
        self.p1, self.p2 = partons(self.th, self.ph, np.full(n, 80.4), self.pt, rng.uniform(-2.4, 2.4, n),
                                   rng.uniform(-np.pi, np.pi, n))
        self.q1, self.q2 = np.full(n, 2 / 3), np.full(n, 1 / 3)

    def test_decay_angles(self):
        g = resolved.estimators(self.p1, self.p2, self.q1, self.q2)
        c, s, e = np.cos(self.th), np.sin(self.th), np.exp(1j * self.ph)
        want = {'P2': 1.5 * c ** 2 - 0.5, 'cos2phi': (s ** 2 * e ** 2).real, 'sin2phi': (s ** 2 * e ** 2).imag,
                'D_cos': (c * e).real, 'D_sin': (c * e).imag, 'sDcos': (s * c * e).real, 'sDsin': (s * c * e).imag,
                'Qcos': c, 'Qdip_cos': (s * e).real, 'Qdip_sin': (s * e).imag}
        for k, v in want.items():
            np.testing.assert_allclose(g['R2_' + k], v, atol=1e-7, err_msg=k)

    def test_finite_boost_form(self):
        """R1: the energy flow of the two partons about their sum, finite-boost form: P2x = P2(cos theta*),
        Dx = cos theta* e^{i phi*}, alignment sin^2 theta* e^{2i phi*} in the small-angle form only at high boost."""
        g = resolved.estimators(self.p1, self.p2)
        c, e = np.cos(self.th), np.exp(1j * self.ph)
        np.testing.assert_allclose(g['R1_P2x'], 1.5 * c ** 2 - 0.5, atol=1e-7)
        np.testing.assert_allclose(g['R1_Dx_cos'], (c * e).real, atol=1e-7)
        np.testing.assert_allclose(g['R1_Dx_sin'], (c * e).imag, atol=1e-7)
        # the azimuth of the alignment is that of the decay plane at any boost
        a = g['R1_cos2phi'] + 1j * g['R1_sin2phi']
        np.testing.assert_allclose(np.angle(a * np.exp(-2j * self.ph)), 0, atol=1e-7)

    def test_swaps(self):
        """Exchanging the jets leaves the even estimators and flips the odd ones; exchanging jets and charges together
        leaves all."""
        g = resolved.estimators(self.p1, self.p2, self.q1, self.q2)
        h = resolved.estimators(self.p2, self.p1, self.q1, self.q2)
        k = resolved.estimators(self.p2, self.p1, self.q2, self.q1)
        for name in resolved.R2_EST:
            np.testing.assert_allclose(h['R2_' + name], g['R2_' + name], atol=1e-7)
        for name in resolved.R1_EST:
            np.testing.assert_allclose(h['R1_' + name], g['R1_' + name], atol=1e-7)
        for name in resolved.ODD_EST:
            np.testing.assert_allclose(h['R2_' + name], -g['R2_' + name], atol=1e-7)
            np.testing.assert_allclose(k['R2_' + name], g['R2_' + name], atol=1e-7)


class TestTopFrame(unittest.TestCase):
    def test_top_frame_angles(self):
        """Partons of a boosted top decay t -> W b, W -> q q': the T2 estimators are the decay angles of q in the
        rest frame of the W reached from the top (cos theta of spin.helicityAnglesP4 with the top as frame)."""
        rng = np.random.default_rng(9)
        n = 300
        top = spin.p4(rng.uniform(0, 500, n), rng.uniform(-2, 2, n), rng.uniform(-np.pi, np.pi, n), np.full(n, 172.5))
        d = rng.normal(size=(3, n))
        d /= np.linalg.norm(d, axis=0)
        pW = (172.5 ** 2 - 80.4 ** 2) / (2 * 172.5)
        W = np.concatenate([np.sqrt(80.4 ** 2 + pW ** 2) * np.ones((1, n)), pW * d])
        b = np.concatenate([pW * np.ones((1, n)), -pW * d])
        e = rng.normal(size=(3, n))
        e /= np.linalg.norm(e, axis=0)
        q = np.concatenate([40.2 * np.ones((1, n)), 40.2 * e])
        q = spin.boost(q, -W[1:] / W[0])
        q2 = W - q
        lab = lambda P: spin.boost(P, -top[1:] / top[0])  # noqa: E731
        Wl, ql, q2l, bl = lab(W), lab(q), lab(q2), lab(b)
        g = resolved.topEstimators(ql, q2l, bl)
        th, ph = spin.helicityAnglesP4(Wl, ql, frame=top)
        np.testing.assert_allclose(g['T2_P2'], 1.5 * np.cos(th) ** 2 - 0.5, atol=1e-7)
        np.testing.assert_allclose(g['T2_D_cos'] ** 2 + g['T2_D_sin'] ** 2, np.cos(th) ** 2, atol=1e-7)

    def test_symmetric_flip(self):
        ids = np.arange(100000, 140000)
        f = resolved.symmetricFlip(ids)
        self.assertLess(abs(f.mean() - 0.5), 0.01)
        np.testing.assert_array_equal(f, resolved.symmetricFlip(ids.copy()))
        self.assertLess(abs(np.corrcoef(f[:-1], f[1:])[0, 1]), 0.02)


def randomEvents(rng, n):
    """tt and ak4 records of n random events (muon lepton; 0-9 jets; jets near the lepton and b tags included)."""
    ev = np.sort(rng.choice(10 * n, n, replace=False))
    tt = {'event': ev, 'Wl_d1Id': np.full(n, 13), 'Wl_d2Id': np.full(n, 14)}
    for d, ptRange in (('Wl_d1', (10, 80)), ('Wl_d2', (10, 80)), ('tl_d1', (30, 80)), ('Wh_d1', (30, 80)),
                       ('Wh_d2', (30, 80))):
        tt[d + 'Pt'] = rng.uniform(*ptRange, n)
        tt[d + 'Eta'] = rng.uniform(-2.6, 2.6, n)
        tt[d + 'Phi'] = rng.uniform(-np.pi, np.pi, n)
        tt[d + 'Mass'] = np.zeros(n)
    nj = rng.integers(0, 10, n)
    jev = np.repeat(ev, nj)
    m = len(jev)
    ak4 = {'event': jev, 'idx': np.concatenate([np.arange(k) for k in nj]),
           'pt': np.concatenate([np.sort(rng.uniform(20, 120, k))[::-1] for k in nj]),
           'eta': rng.uniform(-2.7, 2.7, m), 'phi': rng.uniform(-np.pi, np.pi, m), 'mass': rng.uniform(2, 15, m),
           'q05': rng.uniform(-1, 1, m), 'nB': (rng.uniform(size=m) < 0.2).astype(int)}
    # some jets on the lepton
    rows = np.flatnonzero(rng.uniform(size=m) < 0.1)
    pos = np.searchsorted(ev, jev[rows])
    ak4['eta'][rows] = tt['Wl_d1Eta'][pos] + 0.1
    ak4['phi'][rows] = tt['Wl_d1Phi'][pos]
    return tt, ak4


def bruteForce(tt, ak4):
    """Per tt row the jet rows of the W candidate (or (-1, -1)), the number of b-tagged good jets and m(jjb) of the
    top candidate, by loops."""
    out, nbs, mtt = [], [], []

    def mass4(rs):
        p = [sum(c) for c in zip(*((np.sqrt((ak4['pt'][r] * np.cosh(ak4['eta'][r])) ** 2 + ak4['mass'][r] ** 2),
                                    ak4['pt'][r] * np.cos(ak4['phi'][r]), ak4['pt'][r] * np.sin(ak4['phi'][r]),
                                    ak4['pt'][r] * np.sinh(ak4['eta'][r])) for r in rs))]
        return np.sqrt(max(p[0] ** 2 - p[1] ** 2 - p[2] ** 2 - p[3] ** 2, 0))

    for i, e in enumerate(tt['event']):
        rows = np.flatnonzero(ak4['event'] == e)
        leta, lphi = tt['Wl_d1Eta'][i], tt['Wl_d1Phi'][i]
        good = [r for r in rows if ak4['pt'][r] > 30 and abs(ak4['eta'][r]) < 2.5 and
                np.hypot(ak4['eta'][r] - leta, (ak4['phi'][r] - lphi + np.pi) % (2 * np.pi) - np.pi) > 0.4]
        nbs.append(sum(ak4['nB'][r] > 0 for r in good))
        light = [r for r in good if ak4['nB'][r] == 0][:resolved.MAX_JETS]
        best, pair = np.inf, (-1, -1)
        for a, b in itertools.combinations(light, 2):
            p = [sum(c) for c in zip(*(
                (np.sqrt((ak4['pt'][r] * np.cosh(ak4['eta'][r])) ** 2 + ak4['mass'][r] ** 2),
                 ak4['pt'][r] * np.cos(ak4['phi'][r]), ak4['pt'][r] * np.sin(ak4['phi'][r]),
                 ak4['pt'][r] * np.sinh(ak4['eta'][r])) for r in (a, b)))]
            dm = abs(np.sqrt(max(p[0] ** 2 - p[1] ** 2 - p[2] ** 2 - p[3] ** 2, 0)) - resolved.MW_PAIR)
            if dm < best:
                best, pair = dm, (a, b)
        out.append(pair)
        nbs[-1] = int(nbs[-1])
        # the top's b jet: the good b-tagged jet whose mass with the pair is closest to 172.5
        mt = [(abs(mass4(pair + (r,)) - resolved.MT_TOP), r) for r in good if ak4['nB'][r] > 0] if pair[0] >= 0 else []
        mtt.append(mass4(pair + (min(mt)[1],)) if mt else np.nan)
    return np.array(out), np.array(nbs), np.array(mtt)


class TestMatchedTo(unittest.TestCase):
    def test_hand_built(self):
        # quarks f at (0, 0), fb at (1, 2); rows: straight, swapped, one jet off, both on f, straight with phi wrap
        d = {'fEta': np.array([0., 0., 0., 0., 0.]), 'fPhi': np.array([0., 0., 0., 0., 3.1]),
             'fbEta': np.array([1., 1., 1., 1., 1.]), 'fbPhi': np.array([2., 2., 2., 2., 2.])}
        ja = np.array([[0.1, 0.0], [1.0, 2.2], [0.0, 0.0], [0.0, 0.1], [0.0, -3.1]])
        jb = np.array([[1.0, 1.9], [0.2, 0.1], [1.0, 2.5], [0.1, 0.0], [1.0, 2.0]])
        expected = [True, True, False, False, True]
        d.update(jaeta=ja[:, 0], japhi=ja[:, 1], jbeta=jb[:, 0], jbphi=jb[:, 1])
        np.testing.assert_array_equal(resolved.matchedTo(d, 'f', 'fb'), expected)
        swapped = dict(d, jaeta=jb[:, 0], japhi=jb[:, 1], jbeta=ja[:, 0], jbphi=ja[:, 1])
        np.testing.assert_array_equal(resolved.matchedTo(swapped, 'f', 'fb'), expected)


class TestCandidate(unittest.TestCase):
    def test_against_brute_force(self):
        rng = np.random.default_rng(5)
        tt, ak4 = randomEvents(rng, 300)
        t = resolved.table(tt, ak4)
        pair, nb, mjjb = bruteForce(tt, ak4)
        np.testing.assert_array_equal(t['nb'], nb)
        np.testing.assert_allclose(t['mjjb'], mjjb, rtol=1e-4)
        self.assertGreater(np.isfinite(mjjb).sum(), 30)
        np.testing.assert_array_equal(np.stack([t['j1'], t['j2']], 1), pair)
        self.assertGreater((pair[:, 0] >= 0).sum(), 100)
        self.assertGreater(t['cand'].sum(), 10)
        ok = pair[:, 0] >= 0
        win = np.zeros(len(ok), bool)
        win[ok] = (t['mjj'][ok] > 60) & (t['mjj'][ok] < 100)
        lepOk = (tt['Wl_d1Pt'] > 27) & (np.abs(tt['Wl_d1Eta']) < 2.4)
        np.testing.assert_array_equal(t['cand'], win & (nb > 0) & lepOk)

    def test_refuses_unordered_jets(self):
        rng = np.random.default_rng(6)
        tt, ak4 = randomEvents(rng, 20)
        ak4 = {k: v[::-1] for k, v in ak4.items()}
        with self.assertRaises(ValueError):
            resolved.table(tt, ak4)


if __name__ == '__main__':
    unittest.main()
