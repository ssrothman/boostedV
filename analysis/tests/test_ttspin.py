"""Known answers for bvana.ttspin: limits of the LO tt state, the lepton analysing power through the decay map, the
covariance of the W decay density under a change of triad, an independent toy of the bin-averaged W pair state, the
T and CP parities of the single-W estimators on the event images."""
import unittest

import numpy as np

from bvana import joint, spin, ttspin

MT, MW = 172.5, 80.4
K = np.array([0.0, 0.0, 1.0])


def sphere(nTheta, nPhi):
    """Directions (3, n) and weights (sum 1) of a Gauss-Legendre x uniform grid."""
    x, w = np.polynomial.legendre.leggauss(nTheta)
    phi = (np.arange(nPhi) + 0.5) * 2 * np.pi / nPhi
    c, p = [a.ravel() for a in np.meshgrid(x, phi, indexing='ij')]
    s = np.sqrt(1 - c * c)
    return np.array([s * np.cos(p), s * np.sin(p), c]), np.repeat(w, nPhi) / (2 * nPhi)


def anchored(q, sign):
    return ttspin.triad(q, sign * np.tile(K[:, None], (1, q.shape[1])))


class ProductionTest(unittest.TestCase):
    def test_thresholdSinglet(self):
        rho = ttspin.rhoTT(ttspin.correlationLO(0.0, 0.3, True))
        singlet = np.zeros((4, 4))
        singlet[1:3, 1:3] = [[0.5, -0.5], [-0.5, 0.5]]
        np.testing.assert_allclose(rho, singlet, atol=1e-12)
        self.assertAlmostEqual(ttspin.minPartialTranspose(rho, 2), -0.5)

    def test_quarkThresholdAlongBeam(self):
        c = 0.3
        C = ttspin.correlationLO(0.0, c, False)[1:, 1:]
        p = np.array([0.0, np.sqrt(1 - c * c), c])       # the beam in (n, r, k)
        np.testing.assert_allclose(C, np.outer(p, p), atol=1e-12)

    def test_highEnergyTransverseTriplet(self):
        C = ttspin.correlationLO(1.0, 0.0, True)[1:, 1:]
        np.testing.assert_allclose(C, np.diag([-1.0, 1.0, 1.0]), atol=1e-12)

    def test_positive(self):
        b, c = np.meshgrid(np.linspace(0, 0.999, 40), np.linspace(-0.999, 0.999, 41))
        for gg in (True, False):
            e = np.linalg.eigvalsh(ttspin.rhoTT(ttspin.correlationLO(b, c, gg)))
            self.assertGreater(e.min(), -1e-12)


class DecayTest(unittest.TestCase):
    def analysingPower(self, antitop):
        """3 <cos(charged lepton, spin axis)> in the parent's rest frame for a parent fully polarised along k."""
        C = np.zeros((4, 4))
        C[0, 0] = 1
        C[(0, 3) if antitop else (3, 0)] = 1
        q, wq = sphere(12, 24)
        f, wf = sphere(12, 24)
        tq = anchored(q, 1.0)
        tOther = np.tile(np.eye(3), (q.shape[1], 1, 1))
        t1, t2 = (tOther, tq) if antitop else (tq, tOther)
        rho = ttspin.rhoWW(C, t1, t2, MT, MW, normalise=False).reshape(-1, 3, 3, 3, 3)
        rhoW = np.einsum('nijkj->nik', rho) if not antitop else np.einsum('nijil->njl', rho)
        theta, phi = np.arccos(f[2]), np.arctan2(f[1], f[0])
        num = den = 0.0
        bW = (MT ** 2 - MW ** 2) / (MT ** 2 + MW ** 2)
        for i in range(q.shape[1]):
            dens = spin.decayDistribution(theta, phi, rhoW[i], 1.0)
            fW = np.einsum('ac,an->cn', tq[i], f)               # fermion direction, laboratory-aligned components
            lep = fW if antitop else -fW                        # W- -> l- (fermion), W+ -> l+ (antifermion)
            P = np.concatenate([np.ones((1, f.shape[1])), lep])
            lepTop = spin.boost(P, -bW * np.tile(q[:, i:i + 1], (1, f.shape[1])))
            cos = lepTop[3] / np.linalg.norm(lepTop[1:], axis=0)
            num += wq[i] * np.sum(wf * dens * cos)
            den += wq[i] * np.sum(wf * dens)
        return 3 * num / den

    def test_leptonFromTop(self):
        self.assertAlmostEqual(self.analysingPower(False), 1.0, places=6)

    def test_leptonFromAntitop(self):
        self.assertAlmostEqual(self.analysingPower(True), -1.0, places=6)

    def test_helicityFractions(self):
        C = np.zeros((1, 4, 4))
        C[0, 0, 0] = 1
        eye = np.eye(3)[None]
        rho = ttspin.rhoWW(C, eye, eye, MT, MW).reshape(3, 3, 3, 3)
        f0 = MT ** 2 / (MT ** 2 + 2 * MW ** 2)
        np.testing.assert_allclose(np.einsum('ijkj->ik', rho).real, np.diag([0, f0, 1 - f0]), atol=1e-12)
        np.testing.assert_allclose(np.einsum('ijil->jl', rho).real, np.diag([1 - f0, f0, 0]), atol=1e-12)

    @staticmethod
    def diracFractions(mt, mW, mb):
        """W+ helicity fractions from |u_b-bar gamma^mu P_L u_t eps*_mu|^2 with Dirac spinors, summed over the top
        and b spins (top at rest, W along +z)."""
        s = [np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.array([[1, 0], [0, -1]])]
        z2, e2 = np.zeros((2, 2)), np.eye(2)
        g = [np.block([[e2, z2], [z2, -e2]])] + [np.block([[z2, si], [-si, z2]]) for si in s]
        PL = (np.eye(4) - np.block([[z2, e2], [e2, z2]])) / 2
        p = np.sqrt((mt ** 2 - (mW + mb) ** 2) * (mt ** 2 - (mW - mb) ** 2)) / (2 * mt)
        Eb = np.sqrt(p ** 2 + mb ** 2)
        EW = mt - Eb
        sp = -p * s[2]                                   # sigma . p of the b, along -z
        chis = [np.array([1, 0]), np.array([0, 1])]
        eps = {1: np.array([0, -1, -1j, 0]) / np.sqrt(2), 0: np.array([p, 0, 0, EW]) / mW,
               -1: np.array([0, 1, -1j, 0]) / np.sqrt(2)}
        out = []
        for lam in (1, 0, -1):
            e = np.conj(eps[lam]) * np.array([1, -1, -1, -1])           # lower index
            V = sum(g[m] * e[m] for m in range(4)) @ PL
            tot = 0.0
            for ct in chis:
                ut = np.sqrt(2 * mt) * np.concatenate([ct, [0, 0]])
                for cb in chis:
                    ub = np.sqrt(Eb + mb) * np.concatenate([cb, sp @ cb / (Eb + mb)])
                    tot += abs(np.conj(ub) @ g[0] @ V @ ut) ** 2
            out.append(tot)
        return np.array(out) / sum(out)

    def test_massiveBFractions(self):
        for mt, mW, mb in ((172.5, 80.4, 4.7), (170.0, 79.0, 20.0)):
            np.testing.assert_allclose(ttspin.wHelicityFractions(mt, mW, mb), self.diracFractions(mt, mW, mb),
                                       rtol=0, atol=1e-12)
        f0 = MT ** 2 / (MT ** 2 + 2 * MW ** 2)
        np.testing.assert_allclose(ttspin.wHelicityFractions(MT, MW), [0, f0, 1 - f0], atol=1e-14)


class RotationTest(unittest.TestCase):
    def test_decayDensityCovariant(self):
        rng = np.random.default_rng(1)
        a = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))
        rho = a @ a.conj().T
        rho /= np.trace(rho).real
        n = 50
        t1 = ttspin.triad(rng.normal(size=(3, n)), rng.normal(size=(3, n)))
        t2 = ttspin.triad(rng.normal(size=(3, n)), rng.normal(size=(3, n)))
        f = rng.normal(size=(3, n))
        D = ttspin.rotation(t1, t2)
        for i in range(n):
            a1 = ttspin.angles(f[:, i:i + 1], t1[i:i + 1])
            a2 = ttspin.angles(f[:, i:i + 1], t2[i:i + 1])
            for pMinus in (1.0, 0.3):
                w1 = spin.decayDistribution(a1[0], a1[1], rho, pMinus)
                w2 = spin.decayDistribution(a2[0], a2[1], D[i] @ rho @ D[i].conj().T, pMinus)
                np.testing.assert_allclose(w1, w2, atol=1e-12)


class BinAverageTest(unittest.TestCase):
    """A tt spin singlet with helicity fractions 0.7 and 0.3 (amplitudes a, b), x toward +k for the top and -k for
    the antitop: smallest partial-transpose eigenvalue of the two-qubit W pair state."""
    C = np.diag([1.0, -1.0, -1.0, -1.0])
    H = np.sqrt(2 * 0.7 / 0.3), 1.0
    SEL = [3, 4, 6, 7]                                      # W+ helicities (0, -1) x W- helicities (+1, 0)

    def minPT(self, rho):
        self.assertAlmostEqual(np.trace(rho[np.ix_(self.SEL, self.SEL)]).real / np.trace(rho).real, 1.0)
        rho = rho[np.ix_(self.SEL, self.SEL)]
        return ttspin.minPartialTranspose(rho / np.trace(rho).real, 2)

    def test_oneEvent(self):
        """Parallel W: amplitudes (a^2, -b^2), eigenvalue -a^2 b^2/(a^4 + b^4); back to back: maximally entangled."""
        q = np.array([[0.3], [-0.5], [0.6]])
        par = ttspin.rhoWW(self.C, anchored(q, 1.0), anchored(q, 1.0), *self.H)[0]
        self.assertAlmostEqual(self.minPT(par), -0.21 / 0.58)
        anti = ttspin.rhoWW(self.C, anchored(q, 1.0), anchored(-q, -1.0), *self.H)[0]
        self.assertAlmostEqual(self.minPT(anti), -0.5)

    def test_isotropicAverage(self):
        """Rate-weighted average over both W directions: only the xx correlation survives, reduced by (pi/4)^2, so
        the state is separable: eigenvalue (a^2 + b^2)/2 - sqrt((a^2 - b^2)^2/4 + (a b pi^2/16)^2) with a^2 = 0.49,
        b^2 = 0.09 the diagonal elements."""
        q, w = sphere(16, 32)
        i, j = [a.ravel() for a in np.meshgrid(np.arange(q.shape[1]), np.arange(q.shape[1]), indexing='ij')]
        rho = ttspin.rhoWW(self.C, anchored(q[:, i], 1.0), anchored(q[:, j], -1.0), *self.H, normalise=False)
        rho = np.einsum('n,nij->ij', w[i] * w[j], rho)
        self.assertAlmostEqual(self.minPT(rho), 0.29 - np.hypot(0.2, 0.21 * np.pi ** 2 / 16), places=4)


class WitnessTest(unittest.TestCase):
    def states(self, n, rng):
        a = rng.normal(size=(n, 3, 3)) + 1j * rng.normal(size=(n, 3, 3))
        r = a @ a.conj().transpose(0, 2, 1)
        return r / np.trace(r, axis1=1, axis2=2)[:, None, None]

    def test_detectsPrediction(self):
        """The W pair state of a tt singlet with back-to-back W is maximally entangled: lam = -1/2 = c . Theta."""
        q = np.array([[0.3], [-0.5], [0.6]])
        rho = ttspin.rhoWW(np.diag([1.0, -1, -1, -1]), anchored(q, 1.0), anchored(-q, -1.0), MT, MW)
        th = ttspin.theta(rho)
        np.testing.assert_allclose(ttspin.joint.rho12(th[0]), rho[0], atol=1e-12)
        lam, c = ttspin.witness(th)
        self.assertAlmostEqual(lam[0], -0.5)
        self.assertAlmostEqual(np.sum(c * th), -0.5)

    def test_undetectedIsZero(self):
        """A separable prediction (no tt spin correlation) has no witness: lam = 0 and c = 0."""
        q = np.array([[0.3], [-0.5], [0.6]])
        th = ttspin.theta(ttspin.rhoWW(np.diag([1.0, 0, 0, 0]), anchored(q, 1.0), anchored(-q, -1.0), MT, MW))
        lam, c = ttspin.witness(th)
        self.assertEqual(lam[0], 0)
        self.assertEqual(np.abs(c).max(), 0)

    def test_nonNegativeOnSeparable(self):
        """Witnesses of entangled predictions, with and without the rank-1 parameters of either W, on random
        product states (separable states are their mixtures, and the witness is linear)."""
        rng = np.random.default_rng(3)
        q, _ = sphere(4, 6)
        i, j = [a.ravel() for a in np.meshgrid(np.arange(q.shape[1]), np.arange(q.shape[1]), indexing='ij')]
        C = ttspin.correlationLO(0.3, 0.4, True)
        th = ttspin.theta(ttspin.rhoWW(C, anchored(q[:, i], 1.0), anchored(q[:, j], -1.0), MT, MW))
        n = th.shape[0]
        sep = ttspin.theta(np.einsum('mij,mkl->mikjl', self.states(400, rng), self.states(400, rng)).reshape(-1, 9, 9))
        for oddPlus, oddMinus in ((True, True), (False, True), (True, False), (False, False)):
            keep = ttspin.measurable(np.full(n, oddPlus), np.full(n, oddMinus))
            lam, c = ttspin.witness(th, keep)
            if oddPlus or oddMinus:
                self.assertLess(lam.min(), -0.05)
            self.assertGreater(np.einsum('nab,mab->nm', c, sep).min(), -1e-10)
            np.testing.assert_allclose(np.sum(c * th, axis=(1, 2)), lam, atol=1e-10)


    def test_tightControl(self):
        """The product state on the witness's boundary has expectation 0, computed from the operator and from decay
        angles drawn from the state; a 5% scale error of the rank-2 terms of the W+ moves it below zero."""
        rng = np.random.default_rng(6)
        q, _ = sphere(4, 6)
        i, j = [x.ravel() for x in np.meshgrid(np.arange(q.shape[1]), np.arange(q.shape[1]), indexing='ij')]
        C = ttspin.correlationLO(0.25, 0.3, True)
        th = ttspin.theta(ttspin.rhoWW(C, anchored(q[:, i], 1.0), anchored(q[:, j], -1.0), MT, MW))
        n = th.shape[0]
        lam, c = ttspin.witness(th, ttspin.measurable(np.zeros(n, bool), np.ones(n, bool)))
        O = ttspin.witnessOperator(c)
        rho = ttspin.joint.rho12(th[0])
        self.assertAlmostEqual(np.trace(O[0] @ rho).real, lam[0])
        a, b, val = ttspin.tightProduct(O, rng)
        self.assertGreater(val.min(), -1e-9)
        self.assertLess(val.max(), 1e-3)
        rep = 400
        ra = np.repeat(np.einsum('ni,nj->nij', a, a.conj()), rep, axis=0)
        rb = np.repeat(np.einsum('ni,nj->nij', b, b.conj()), rep, axis=0)
        f1 = ttspin.joint.dualFunctions(*ttspin.sampleDecay(ra, rng), 1.0)
        f2 = ttspin.joint.dualFunctions(*ttspin.sampleDecay(rb, rng), 1.0)
        cc = np.repeat(c, rep, axis=0)
        w = np.einsum('an,nab,bn->n', f1, cc, f2)
        self.assertLess(abs(w.mean()), 4 * w.std() / np.sqrt(len(w)))
        scale = np.ones(9)
        scale[1:6] = 1.05
        shift = np.einsum('an,nab,bn->n', f1 * (scale - 1)[:, None], cc, f2)
        self.assertLess(shift.mean(), -4 * shift.std() / np.sqrt(len(w)))

    def test_sidesAndControls(self):
        """Each decay side has its own masses (helicity fractions m_t^2/(m_t^2 + 2 m_W^2) per side); the reduced states
        of a product are its factors; helicities drawn from the diagonal have its populations."""
        rng = np.random.default_rng(8)
        eye = np.eye(3)[None]
        rho = ttspin.rhoWW(np.diag([1.0, 0, 0, 0])[None], eye, eye, (172.5, 160.0), (80.4, 90.0))
        r1, r2 = ttspin.reduced(rho)
        self.assertAlmostEqual(r1[0, 1, 1].real, 172.5 ** 2 / (172.5 ** 2 + 2 * 80.4 ** 2))
        self.assertAlmostEqual(r2[0, 1, 1].real, 160.0 ** 2 / (160.0 ** 2 + 2 * 90.0 ** 2))
        a = rng.normal(size=(2, 3, 3)) + 1j * rng.normal(size=(2, 3, 3))
        f = [x @ x.conj().T / np.trace(x @ x.conj().T) for x in a]
        g1, g2 = ttspin.reduced(np.kron(f[0], f[1])[None])
        np.testing.assert_allclose(g1[0], f[0], atol=1e-12)
        np.testing.assert_allclose(g2[0], f[1], atol=1e-12)
        p = np.array([0.0, 0.1, 0.05, 0.3, 0.0, 0.2, 0.05, 0.3, 0.0])
        i1, i2 = ttspin.sampleHelicities(np.repeat(np.diag(p)[None], 200000, axis=0), rng)
        freq = np.bincount(3 * i1 + i2, minlength=9) / 200000
        self.assertLess(np.abs(freq - p).max(), 5 * np.sqrt(0.25 / 200000))
        self.assertEqual(freq[0] + freq[4] + freq[8], 0)

    def test_variance(self):
        """The variance of the estimator against a weighted Monte Carlo over the decay angles."""
        rng = np.random.default_rng(4)
        q = np.array([[0.3], [-0.5], [0.6]])
        q2 = np.array([[0.1], [0.7], [-0.2]])
        rho = ttspin.rhoWW(ttspin.correlationLO(0.3, 0.4, True), anchored(q, 1.0), anchored(q2, -1.0), MT, MW)
        th = ttspin.theta(rho)
        lam, c = ttspin.witness(th, ttspin.measurable(np.array([False]), np.array([True])))
        n = 400000
        ang = [(np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)) for _ in range(2)]
        f = [ttspin.joint.dualFunctions(a[0], a[1], 1.0) for a in ang]
        w = [ttspin.joint.basisDensities(a[0], a[1], 1.0) for a in ang]
        dens = np.einsum('an,ab,bn->n', w[0], th[0], w[1])
        est = np.einsum('an,ab,bn->n', f[0], c[0], f[1])
        mean = np.sum(dens * est) / np.sum(dens)
        var = np.sum(dens * est ** 2) / np.sum(dens) - mean ** 2
        self.assertAlmostEqual(mean, lam[0], delta=0.02)
        self.assertAlmostEqual(ttspin.witnessVariance(c, th)[0] / var, 1.0, delta=0.03)


def ttEvents(rng, n, pT=0.0):
    """Four-vectors (top, antitop, W+, W-, their fermions) of n random tt events of mass 500 GeV, isotropic decays."""
    def twoBody(parent, m1, m2):
        M = np.sqrt(parent[0] ** 2 - np.sum(parent[1:] ** 2, axis=0))
        p = np.sqrt((M ** 2 - (m1 + m2) ** 2) * (M ** 2 - (m1 - m2) ** 2)) / (2 * M)
        d = rng.normal(size=(3, n))
        d *= p / np.linalg.norm(d, axis=0)
        a = np.concatenate([np.sqrt(p ** 2 + m1 ** 2)[None], d])
        b = np.concatenate([np.sqrt(p ** 2 + m2 ** 2)[None], -d])
        beta = -parent[1:] / parent[0]
        return spin.boost(a, beta), spin.boost(b, beta)

    pz = rng.normal(scale=300, size=n)
    px = rng.normal(scale=pT, size=n)
    tt = np.array([np.sqrt(px ** 2 + pz ** 2 + 500.0 ** 2), px, 0 * pz, pz])
    top, antitop = twoBody(tt, MT, MT)
    Wp, _ = twoBody(top, MW, 0.0)
    Wm, _ = twoBody(antitop, MW, 0.0)
    fp, _ = twoBody(Wp, 0.0, 0.0)
    fm, _ = twoBody(Wm, 0.0, 0.0)
    return top, antitop, Wp, Wm, fp, fm


class KinematicsTest(unittest.TestCase):
    def test_images(self):
        # naive T reverses the triad's x and z and the fermion, keeping y: phi -> -phi, so the sin(phi) and
        # sin(2 phi) parameters (Im rho+-, Im D, Im S) flip; CP maps the W+ fermion onto the W- antifermion with
        # (theta, phi) -> (pi - theta, pi - phi) in the W- triad: the parity of each parameter's harmonic
        tParity = np.array([1, 1, -1, 1, -1, 1, 1, -1] * 2)
        cpParity = np.array([1, 1, -1, 1, -1, -1, -1, 1])
        vecs = ttEvents(np.random.default_rng(5), 300, pT=150.0)
        sets = {'x': vecs, **ttspin.images(*vecs)}
        for frame in ('top', 'lab', 'tt'):
            f = {}
            for k, v in sets.items():
                kin = ttspin.kinematics(*v)
                tr = ttspin.frameTriads(kin, frame)
                f[k] = np.concatenate([joint.dualFunctions(*ttspin.angles(kin[s]['f'], tr[i]), 1.0)[1:]
                                       for s, i in (('p', 0), ('m', 1))])
            np.testing.assert_allclose(f['T'], tParity[:, None] * f['x'], atol=1e-9)
            np.testing.assert_allclose(f['CP'][:8], cpParity[:, None] * f['x'][8:], atol=1e-9)
            np.testing.assert_allclose(f['CP'][8:], cpParity[:, None] * f['x'][:8], atol=1e-9)

    def test_labHelicityAngles(self):
        top, antitop, Wp, Wm, fp, fm = ttEvents(np.random.default_rng(2), 200)
        kin = ttspin.kinematics(top, antitop, Wp, Wm, fp, fm)
        for key, W, f in (('p', Wp, fp), ('m', Wm, fm)):
            d = kin[key]
            got = ttspin.angles(d['f'], ttspin.triad(d['lab'], d['beam']))
            want = spin.helicityAnglesP4(W, f)
            np.testing.assert_allclose(np.cos(got[0]), np.cos(want[0]), atol=1e-9)
            np.testing.assert_allclose(np.exp(1j * got[1]), np.exp(1j * want[1]), atol=1e-7)
        np.testing.assert_allclose(kin['beta'], np.sqrt(1 - 4 * MT ** 2 / 500.0 ** 2), atol=1e-9)


if __name__ == '__main__':
    unittest.main()
