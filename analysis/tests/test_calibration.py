"""Known answers of studies/vpol/calibration.py: the exact null of the top-frame diagonal (a W+ state given the
partner's decay, averaged over the W+ direction in its top's frame with the chain's rate, is the LO helicity fraction
at every kappa); the lab triad against spin.helicityAnglesP4; the linearised error of a combination of weighted means
against the same quantity computed event by event; the partner cuts on hand-built events."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'studies', 'vpol'))
import calibration as cal  # noqa: E402
from bvana import joint, spin, ttspin  # noqa: E402
from bvana.kinematics import mass  # noqa: E402

MT, MW = 172.5, 80.4


def sphere(n):
    """n nearly uniform unit vectors (Fibonacci lattice), (3, n)."""
    i = np.arange(n) + 0.5
    z = 1 - 2 * i / n
    phi = np.pi * (1 + 5 ** 0.5) * i
    r = np.sqrt(1 - z ** 2)
    return np.stack([r * np.cos(phi), r * np.sin(phi), z])


def decay(M, m1, direction, parent):
    """Four-vectors (in the frame of `parent`'s mother) of a two-body decay of `parent` (4, n) of mass M into a
    particle of mass m1 along `direction` (3, n) in parent's rest frame, and a massless partner."""
    p = (M ** 2 - m1 ** 2) / (2 * M)
    d = direction / np.linalg.norm(direction, axis=0)
    a = np.concatenate([np.sqrt(m1 ** 2 + p ** 2)[None] * np.ones((1, d.shape[1])), p * d])
    b = np.concatenate([p * np.ones((1, d.shape[1])), -p * d])
    beta = -parent[1:] / parent[0]                      # rest frame -> mother frame
    return spin.boost(a, beta), spin.boost(b, beta)


def events(wDirs, rng, nRep=1, labBoost=None):
    """tt events at rest in the tt frame (top along a fixed direction), the W+ along each of wDirs (3, n) in the top
    frame, every other direction fixed per replica; returns calibration.fourVectors-like tuple and gg flags."""
    n = wDirs.shape[1]
    E = 250.0
    k = np.array([0.3, -0.5, 0.81])[:, None] * np.ones((1, n))
    k /= np.linalg.norm(k, axis=0)
    pt = np.sqrt(E ** 2 - MT ** 2)
    top = np.concatenate([np.full((1, n), E), pt * k])
    antitop = np.concatenate([np.full((1, n), E), -pt * k])
    Wp, _ = decay(MT, MW, wDirs, top)
    wm = rng.normal(size=(3, 1)) * np.ones((1, n))
    Wm, _ = decay(MT, MW, wm, antitop)
    fpDir = rng.normal(size=(3, 1)) * np.ones((1, n))
    fp, _ = decay(MW, 0.0, fpDir, Wp)
    fmDir = rng.normal(size=(3, 1)) * np.ones((1, n))
    fm, _ = decay(MW, 0.0, fmDir, Wm)
    V = (top, antitop, Wp, Wm, fp, fm)
    if labBoost is not None:
        V = tuple(spin.boost(v, -labBoost[:, None] * np.ones((1, n))) for v in V)
    return V


def conditionalAverage(V, gg, kappa, normalise=False):
    """The W+ top-frame THETA state given the W- decay, averaged over the events (the W+ directions) with the rate
    of the chain into them; with normalise, the per-event normalised state averaged uniformly (the defect of
    review item 2)."""
    kin = ttspin.kinematics(*V)
    tr = ttspin.frameTriads(kin, 'top')
    masses = ((mass(V[0]), mass(V[1])), (mass(V[2]), mass(V[3])))
    Th = ttspin.theta(cal.chainRho(kin, gg, masses, tr, kappa))
    o = joint.basisDensities(*ttspin.angles(kin['m']['f'], tr[1]), 1.0)
    num = np.einsum('nab,bn->na', Th, o)
    if normalise:
        return np.mean(num[:, 1:] / num[:, :1], axis=0)
    return num[:, 1:].sum(axis=0) / num[:, 0].sum()


class TestExactNull(unittest.TestCase):
    def test_rate_weighted_average_is_F(self):
        """For gg and qq production at a fixed W- decay, the W+ top-frame (rho_00, Delta), averaged over its direction
        with the chain's rate, are (F0, -F-) at kappa = 0, 1/2, 1; the per-event normalised average is not (at
        kappa = 1)."""
        rng = np.random.default_rng(5)
        F = ttspin.wHelicityFractions(MT, MW)
        dirs = sphere(4000)
        iz, iD = cal.THETA.index('rho_00'), cal.THETA.index('Delta')
        for gg in (True, False):
            V = events(dirs, rng, labBoost=np.array([0.1, 0.2, 0.6]))
            g = np.full(dirs.shape[1], gg)
            for kappa in (0.0, 0.5, 1.0):
                t = conditionalAverage(V, g, kappa)
                self.assertAlmostEqual(t[iz], F[1], delta=2e-4)
                self.assertAlmostEqual(t[iD], F[0] - F[2], delta=2e-4)
            bad = conditionalAverage(V, g, 1.0, normalise=True)
            self.assertGreater(abs(bad[iz] - F[1]), 2e-3)


class TestFamily(unittest.TestCase):
    def test_kappa_family(self):
        """The chain state is linear in kappa, factorises at kappa = 0 (no tt spin correlation), and at kappa = 1 is
        ttspin.predictWW once normalised."""
        rng = np.random.default_rng(3)
        dirs = rng.normal(size=(3, 300))
        V = events(dirs, rng, labBoost=np.array([0.2, 0.1, -0.5]))
        kin = ttspin.kinematics(*V)
        tr = ttspin.frameTriads(kin, 'lab')
        masses = ((mass(V[0]), mass(V[1])), (mass(V[2]), mass(V[3])))
        gg = rng.uniform(size=300) < 0.5
        r = {k: cal.chainRho(kin, gg, masses, tr, k) for k in (0.0, 0.5, 1.0)}
        np.testing.assert_allclose(r[0.5], 0.5 * (r[0.0] + r[1.0]), atol=1e-12)
        T0 = ttspin.theta(r[0.0])
        np.testing.assert_allclose(T0, T0[:, :, :1] * T0[:, :1, :] / T0[:, :1, :1], atol=1e-10)
        T1 = ttspin.theta(r[1.0])
        self.assertGreater(np.abs(T1 - T1[:, :, :1] * T1[:, :1, :] / T1[:, :1, :1]).max(), 0.05)
        norm = r[1.0] / np.trace(r[1.0], axis1=1, axis2=2)[:, None, None]
        np.testing.assert_allclose(norm, ttspin.predictWW(kin, gg, tr, *masses), atol=1e-10)


class TestLabTriad(unittest.TestCase):
    def test_lab_triad_is_helicityAnglesP4(self):
        rng = np.random.default_rng(7)
        dirs = rng.normal(size=(3, 500))
        V = events(dirs, rng, labBoost=np.array([0.05, -0.3, 0.7]))
        kin = ttspin.kinematics(*V)
        th, ph = ttspin.angles(kin['p']['f'], ttspin.frameTriads(kin, 'lab')[0])
        th2, ph2 = spin.helicityAnglesP4(V[2], V[4])
        np.testing.assert_allclose(np.cos(th), np.cos(th2), atol=1e-9)
        np.testing.assert_allclose(np.angle(np.exp(1j * (ph - ph2))), 0, atol=1e-7)


class TestCombo(unittest.TestCase):
    def test_against_event_by_event(self):
        """Value and linearised sigma of a combination of weighted means over overlapping category sets and
        different kappa versions, against the influence functions computed event by event."""
        rng = np.random.default_rng(11)
        n, K, P = 5000, 3, 8
        x = rng.normal(size=(n, K, P)) + np.arange(K)[None, :, None]
        u = rng.uniform(0.5, 1.5, size=(n, K))
        cat = rng.integers(0, cal.NCAT, n)
        acc = {k: cal._rowSums(cat, cal.NCAT, v)[None] for k, v in cal.momentSums(x, u).items()}
        terms = [(1.0, (1,), 2), (-1.0, (0, 1, 2, 3), 2), (-1.0, (1,), 0), (1.0, (0, 1, 2, 3), 0), (0.5, (2, 3), 1)]
        val, sig = cal.combo(acc, terms)
        phi, ref = np.zeros((n, P)), 0
        for c, cats, v in terms:
            m = np.isin(cat, cats)
            U = u[m, v].sum()
            mean = (u[m, v, None] * x[m, v]).sum(axis=0) / U
            ref = ref + c * mean
            phi[m] += c * u[m, v, None] * (x[m, v] - mean) / U
        np.testing.assert_allclose(val[0], ref, rtol=1e-10)
        np.testing.assert_allclose(sig[0], np.sqrt((phi ** 2).sum(axis=0)), rtol=1e-8)


class TestPartnerPass(unittest.TestCase):
    def test_hand_built(self):
        """Each event: which W+ decays hadronically, the W+ side (f+, the other fermion, b) and the W- side (f-, the
        other fermion, b-bar) as massless (pT, eta, phi); f = the fermion of pdgId > 0 (u quark or neutrino for the
        W+, d quark or charged lepton for the W-). The expected pass of the partner of the W+ and of the W- is read off
        the cuts by hand, per partner choice: lepton pT > 30, quarks and b pT > 30, resolved quarks Delta R > 0.4,
        merged quarks within 0.8 of a W above 200 GeV with the b beyond 0.8, a boosted top above 400 GeV with its
        quarks and b within 0.8 (no b cut); the W's own decay products are not cut."""
        q1, q2, b = (60, 0.5, 1.0), (60, -0.5, 2.0), (50, 0.0, -2.0)
        lep, nu, soft = (40, 0.3, -1.0), (50, 1.0, 0.0), (20, 0.3, -1.0)
        qSoft = (20, -0.5, 2.0)
        c1, c2 = (50, 0.0, 0.15), (50, 0.0, -0.15)            # Delta R 0.3, W pT 99 GeV
        m1, m2, bFar, bNear = (200, 0.0, 0.15), (200, 0.0, -0.15), (50, 0.0, np.pi), (50, 0.0, 0.5)   # W pT 395
        bSoft, bNearSoft, bOut = (20, 0.0, -2.0), (20, 0.0, 0.5), (25, 0.0, 1.0)   # top pT 440, 413, 410
        T, F = True, False
        # hadPlus, W+ side, W- side, expected (W+, W-) for 'either', 'resolved', 'eitherOrTop', 'noDeltaR', 'bOnly'
        cases = [
            (T, (q1, q2, b), (lep, nu, b), (T, T), (T, T), (T, T), (T, T), (T, T)),
            (T, (q1, q2, b), (soft, nu, b), (F, T), (F, T), (F, T), (F, T), (F, T)),   # the l- is f-, not the nu-bar
            (F, (nu, soft, b), (q1, q2, b), (T, F), (T, F), (T, F), (T, F), (T, F)),   # the l+ is the W+'s antifermion
            (T, (c1, c2, b), (lep, nu, b), (T, F), (T, F), (T, F), (T, T), (T, T)),    # collinear, below 200 GeV
            (T, (m1, m2, bFar), (lep, nu, b), (T, T), (T, F), (T, T), (T, T), (T, T)),  # merged partner
            (T, (m1, m2, bNear), (lep, nu, b), (T, F), (T, F), (T, T), (T, T), (T, T)),  # its b inside the cone
            (F, (nu, lep, b), (m1, m2, bFar), (T, T), (F, T), (T, T), (T, T), (T, T)),
            (T, (q1, q2, bSoft), (lep, nu, b), (T, F), (T, F), (T, F), (T, F), (T, F)),
            (F, (nu, soft, b), (c1, c2, b), (F, F), (F, F), (F, F), (T, F), (T, F)),
            (T, (q1, qSoft, b), (lep, nu, b), (T, F), (T, F), (T, F), (T, F), (T, T)),  # a soft quark
            (T, (m1, m2, bNearSoft), (lep, nu, b), (T, F), (T, F), (T, T), (T, F), (T, F)),  # boosted top, soft b
            (F, (nu, lep, b), (m1, m2, bNearSoft), (F, T), (F, T), (T, T), (F, T), (F, T)),
            (T, (m1, m2, bOut), (lep, nu, b), (T, F), (T, F), (T, F), (T, F), (T, F))]     # b 0.95 from the top
        p4 = lambda x: spin.p4(*(np.array([v], float) for v in x), np.zeros(1))  # noqa: E731
        V, had = [], []
        for hadPlus, plus, minus, *_ in cases:
            sides = []
            for f, fbar, bq in (plus, minus):
                fv, W = p4(f), p4(f) + p4(fbar)
                sides.append((W + p4(bq), W, fv))
            (tp, Wp, fp), (tm, Wm, fm) = sides
            V.append((tp, tm, Wp, Wm, fp, fm))
            had.append(hadPlus)
        V = tuple(np.concatenate([v[i] for v in V], axis=1) for i in range(6))
        for col, partner in enumerate(('either', 'resolved', 'eitherOrTop', 'noDeltaR', 'bOnly'), start=3):
            got = cal.partnerPass(V, np.array(had), partner)
            for s, i in ((1, 0), (-1, 1)):
                np.testing.assert_array_equal(got[s], [c[col][i] for c in cases], err_msg='%s %+d' % (partner, s))


class TestCalibrationModel(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(13)
        self.B, self.P = 36, 5
        self.t = np.array([0.5, 0.1, 0.0, 0.05, 0.0]) + rng.normal(size=(self.B, self.P)) * [0.1, 0.05, 0.002, 0.04,
                                                                                           0.002]
        self.var = rng.uniform(0.5, 2.0, size=(self.B, self.P)) * 1e-4
        self.dc = rng.normal(size=self.P) * 0.01
        self.M = rng.normal(size=(self.P, self.P)) * 0.05

    def pulls(self, nPE=400, fitVar=None, offset=True, plantDc=True):
        rng = np.random.default_rng(17)
        truth = np.concatenate([self.dc if plantDc else np.zeros(self.P), self.M.T.ravel()])
        y0 = (self.dc if plantDc else 0) + self.t @ self.M.T
        out = []
        for _ in range(nPE):
            y = y0 + rng.normal(size=y0.shape) * np.sqrt(self.var)
            th, C = cal.glsFit(self.t, y, self.var if fitVar is None else fitVar, offset)
            ref = truth if offset else truth[self.P:]
            out.append((th - ref) / np.sqrt(np.diag(C)))
        return np.array(out)

    def test_pseudo_experiments(self):
        """A planted (dc, M) is recovered with unit pull widths; the Fisher covariance is the GLS one."""
        p = self.pulls()
        self.assertLess(np.abs(p.mean(axis=0)).max(), 0.25)
        np.testing.assert_allclose(p.std(axis=0).mean(), 1.0, atol=0.05)
        F = cal.calibrationFisher(self.t, self.var)
        _, C = cal.glsFit(self.t, np.zeros_like(self.t), self.var)
        np.testing.assert_allclose(np.linalg.inv(F), C, rtol=1e-8)

    def test_leave_one_out(self):
        """With few bins (leverages near 1): the prediction of a bin from the fit of the others misses its y by
        sqrt(var + sigma_loo^2) over pseudo-experiments; the in-sample leverages sum to the number of parameters."""
        rng = np.random.default_rng(19)
        t, var, B = self.t[:8], self.var[:8], 8
        s = cal.leaveOneOutSigma(t, var)
        _, C = cal.glsFit(t, np.zeros_like(t), var)
        X = cal.designMatrix(t)
        self.assertAlmostEqual(np.einsum('bpq,qr,bpr,bp->', X, C, X, 1 / var), self.P + self.P ** 2, places=8)
        y0 = self.dc + t @ self.M.T
        miss = []
        for _ in range(400):
            y = y0 + rng.normal(size=y0.shape) * np.sqrt(var)
            row = []
            for b in range(B):
                k = np.arange(B) != b
                th, _ = cal.glsFit(t[k], y[k], var[k])
                row.append(y[b] - X[b] @ th)
            miss.append(row)
        ratio = np.std(miss, axis=0) / np.sqrt(var + s ** 2)
        np.testing.assert_allclose(ratio.mean(), 1.0, atol=0.03)
        self.assertLess(np.abs(ratio - 1).max(), 0.2)

    def test_absorbed(self):
        """A shift inside the model (dc' + M' t_b) is taken in whole; the sigma of the absorbed part is its spread
        over shifts drawn from the noise."""
        rng = np.random.default_rng(23)
        inside = 0.01 + self.t @ (0.1 * np.eye(self.P))
        v, _ = cal.absorbed(self.t, self.var, inside, np.ones_like(self.t))
        np.testing.assert_allclose(v, inside, atol=1e-12)
        sig = rng.uniform(0.5, 2, size=self.t.shape) * 1e-3
        at = self.t.mean(axis=0, keepdims=True)
        draws = np.array([cal.absorbed(self.t, self.var, rng.normal(size=self.t.shape) * sig, sig, at=at)[0][0]
                          for _ in range(1000)])
        _, s = cal.absorbed(self.t, self.var, np.zeros_like(self.t), sig, at=at)
        np.testing.assert_allclose(draws.std(axis=0) / s[0], 1.0, atol=0.08)

    def test_residual_chi2(self):
        """A shift inside the model leaves chi2 0; with the fit weighted by the noise of the shift (var = sigma^2),
        the fit decouples per parameter (its dc and its row of M), so the noise-only chi2 of each parameter has the
        mean B - (1 + P) of a weighted least-squares residual."""
        rng = np.random.default_rng(29)
        inside = 0.01 + self.t @ (0.1 * np.eye(self.P))
        r = cal.residualChi2(self.t, self.var, inside, np.sqrt(self.var), rng, nDraws=10)
        np.testing.assert_allclose(r['chi2'], 0, atol=1e-12)
        n = 2000
        r = cal.residualChi2(self.t, self.var, inside, np.sqrt(self.var), rng, nDraws=n)
        k = self.B - 1 - self.P
        np.testing.assert_allclose(r['chi2Noise'].mean(axis=0), np.full(self.P, k), atol=4 * np.sqrt(2 * k / n))

    def test_defects_seen(self):
        """The variance mis-scaled by sqrt(B) in the fit gives the wrong pull width; the offset dropped biases M."""
        self.assertGreater(abs(self.pulls(nPE=200, fitVar=self.var * np.sqrt(self.B)).std(axis=0).mean() - 1), 0.3)
        self.assertGreater(np.abs(self.pulls(nPE=200, offset=False).mean(axis=0)).max(), 2.0)


if __name__ == '__main__':
    unittest.main()
