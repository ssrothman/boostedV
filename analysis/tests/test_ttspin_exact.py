"""bvana.ttspin against independent calculations: the LO tt spin correlations from explicit Dirac traces of
gg, qqbar -> tt, and the W pair state with its decays from the closed-form decay chain of polarised tops."""
import unittest

import numpy as np

from bvana import spin, ttspin

MT, MW = 172.5, 80.4
I2, Z2 = np.eye(2), np.zeros((2, 2))
PAULI = [np.array([[0, 1], [1, 0]], complex), np.array([[0, -1j], [1j, 0]]), np.array([[1, 0], [0, -1]], complex)]
G0 = np.block([[Z2, I2], [I2, Z2]]).astype(complex)
GAMMA = [G0] + [np.block([[Z2, s], [-s, Z2]]) for s in PAULI]
G5 = np.diag([-1, -1, 1, 1]).astype(complex)
METRIC = np.diag([1, -1, -1, -1])
E4 = np.eye(4)
# colour sums Tr(T^a T^b T^b T^a) and Tr(T^a T^b T^a T^b) of SU(3)
CAA, CAB = 16 / 3, -2 / 3


def slash(p):
    return sum(METRIC[m, m] * p[m] * GAMMA[m] for m in range(4))


def dot(a, b):
    return a[0] * b[0] - np.sum(a[1:] * b[1:], axis=0)


def spin4(shat, khat, beta):
    """Spin four-vector of a particle with velocity beta khat and rest-frame spin shat."""
    gam = 1 / np.sqrt(1 - beta ** 2)
    return np.concatenate([[gam * beta * (shat @ khat)], shat + (gam - 1) * (shat @ khat) * khat])


def momenta(beta, cosT):
    E = 1 / np.sqrt(1 - beta ** 2)
    k = np.array([0.0, 0.0, 1.0])
    beam = np.array([np.sqrt(1 - cosT ** 2), 0.0, cosT])
    P = lambda e, v: np.concatenate([[e], v])
    return k, beam, P(E, beta * E * k), P(E, -beta * E * k), P(E, E * beam), P(E, -E * beam)


def ggAmplitudes(p1, k1, k2, eA, eB):
    """The two colour-ordered amplitudes (as matrices between the top spinors); the three-gluon term has the sign
    that gauge invariance requires (test_gaugeInvariance)."""
    t, u, s = dot(p1 - k1, p1 - k1) - 1, dot(p1 - k2, p1 - k2) - 1, dot(k1 + k2, k1 + k2)
    X = slash(dot(eA, eB) * (k1 - k2) + 2 * dot(eA, k2) * eB - 2 * dot(eB, k1) * eA) / s
    return (slash(eA) @ (slash(p1 - k1) + E4) @ slash(eB) / t + X,
            slash(eB) @ (slash(p1 - k2) + E4) @ slash(eA) / u - X)


def correlation(beta, cosT, gg):
    """C_ij in the axes (n, r, k) from the rates with the top and antitop spins along +-axis_i, +-axis_j (m_t = 1)."""
    k, beam, p1, p2, k1, k2 = momenta(beta, cosT)
    r = (beam - cosT * k) / np.sqrt(1 - cosT ** 2)
    axes = [np.cross(r, k), r, k]
    e1 = np.array([0.0, 1.0, 0.0])
    pols = [np.concatenate([[0.0], v]) for v in (e1, np.cross(beam, e1))]
    bar = lambda M: G0 @ M.conj().T @ G0
    R = {}
    for si in (1, -1):
        for sj in (1, -1):
            res = np.zeros((3, 3))
            for i, ai in enumerate(axes):
                for j, aj in enumerate(axes):
                    P1 = (slash(p1) + E4) @ (E4 + G5 @ slash(spin4(si * ai, k, beta))) / 2
                    P2 = (slash(p2) - E4) @ (E4 + G5 @ slash(spin4(sj * aj, -k, beta))) / 2
                    amp = lambda A, B: np.trace(A @ P2 @ bar(B) @ P1)
                    tot = 0.0
                    if gg:
                        for eA in pols:
                            for eB in pols:
                                A1, A2 = ggAmplitudes(p1, k1, k2, eA, eB)
                                tot += (CAA * (amp(A1, A1) + amp(A2, A2)) + CAB * (amp(A1, A2) + amp(A2, A1))).real
                    else:
                        for mu in range(4):
                            for nu in range(4):
                                tot += (METRIC[mu, mu] * METRIC[nu, nu] * np.trace(GAMMA[mu] @ P2 @ GAMMA[nu] @ P1)
                                        * np.trace(GAMMA[nu] @ slash(k1) @ GAMMA[mu] @ slash(k2))).real
                    res[i, j] = tot
            R[(si, sj)] = res
    return (R[(1, 1)] - R[(1, -1)] - R[(-1, 1)] + R[(-1, -1)]) / sum(R.values())


class ProductionTracesTest(unittest.TestCase):
    def test_gaugeInvariance(self):
        """A colour-ordered amplitude vanishes for a longitudinal gluon (which fixes the sign of the s channel)."""
        k, beam, p1, p2, k1, k2 = momenta(0.6, 0.3)
        eB = np.concatenate([[0.0], np.cross(beam, [0, 1.0, 0])])
        A1, _ = ggAmplitudes(p1, k1, k2, k1, eB)
        self.assertLess(abs(np.trace(A1 @ (slash(p2) - E4) @ G0 @ A1.conj().T @ G0 @ (slash(p1) + E4))), 1e-10)

    def test_correlations(self):
        """All nine C_ij of gg and qqbar, including the sign of the gg C_rk term (0.09 here)."""
        for gg in (True, False):
            want = correlation(0.45, 0.6, gg)
            np.testing.assert_allclose(ttspin.correlationLO(0.45, 0.6, gg)[1:, 1:], want, atol=1e-12)
        self.assertGreater(abs(correlation(0.45, 0.6, True)[1, 2]), 0.05)


def unitVectors(rng, n):
    v = rng.normal(size=(3, n))
    return v / np.linalg.norm(v, axis=0)


def side(q, u):
    """b, fermion and antifermion momenta in the parent rest frame: W along q, the fermion along u in the W rest
    frame."""
    n = q.shape[1]
    pW = (MT ** 2 - MW ** 2) / (2 * MT)
    W = np.concatenate([np.full((1, n), np.sqrt(pW ** 2 + MW ** 2)), pW * q])
    b = np.concatenate([np.full((1, n), pW), -pW * q])
    f = np.concatenate([np.full((1, n), MW / 2), MW / 2 * u])
    fb = np.concatenate([np.full((1, n), MW / 2), -MW / 2 * u])
    return b, spin.boost(f, -W[1:] / W[0]), spin.boost(fb, -W[1:] / W[0])


def decayVector(theta, phi):
    lam = np.array([1, 0, -1])[:, None]
    return np.exp(-1j * lam * phi) * spin.d1(theta)[:, 2, :]


class DecayChainTest(unittest.TestCase):
    def test_closedForm(self):
        """Tr[rho_WW (decay x decay)] is |M|^2 ~ C_mu,nu a_mu b_nu with a = (p_b.p_nu)(E, p)(l+) in the top frame and
        b = (p_bbar.p_nubar)(E, -p)(l-) in the antitop frame: for gg, qqbar, their mixture and a generic C with
        polarisations, in random triads about the W directions."""
        rng = np.random.default_rng(11)
        n = 500
        generic = np.eye(4) + 0.15 * rng.normal(size=(4, 4))
        generic[0, 0] = 1
        mix = 0.7 * ttspin.correlationLO(0.5, 0.3, True) + 0.3 * ttspin.correlationLO(0.5, 0.3, False)
        for C in (ttspin.correlationLO(0.5, 0.3, True), ttspin.correlationLO(0.8, -0.6, False), mix, generic):
            q1, q2, u1, u2 = [unitVectors(rng, n) for _ in range(4)]
            t1, t2 = ttspin.triad(q1, rng.normal(size=(3, n))), ttspin.triad(q2, rng.normal(size=(3, n)))
            rho = ttspin.rhoWW(np.tile(C, (n, 1, 1)), t1, t2, MT, MW, normalise=False)
            v = np.einsum('in,jn->nij', decayVector(*ttspin.angles(u1, t1)),
                          decayVector(*ttspin.angles(u2, t2))).reshape(n, 9)
            pred = np.real(np.einsum('ni,nij,nj->n', v.conj(), rho, v))
            b1, nu, lp = side(q1, u1)
            b2, lm, nub = side(q2, u2)
            a = dot(b1, nu) * lp
            b = dot(b2, nub) * np.concatenate([lm[:1], -lm[1:]])
            ratio = pred / np.einsum('mk,mn,kn->n', C, a, b)
            self.assertLess(ratio.std() / ratio.mean(), 1e-10)

    def test_predictionOfEvents(self):
        """predictWW with a probability of gluon fusion, in the triads of every frame, against the closed form with
        the mixed C of each event's production kinematics (which runs the rotation between triads). The state is
        normalised per event, so the comparison is between two fermion configurations of the same tops and W."""
        rng = np.random.default_rng(5)
        n = 60
        P = lambda m, v: np.concatenate([np.sqrt(m ** 2 + np.sum(v ** 2, axis=0))[None], v])
        twice = lambda x: np.concatenate([x, x], axis=1)
        v = twice(rng.normal(scale=60, size=(3, n // 2)))
        parts = [P(MW, twice(rng.normal(scale=40, size=(3, n // 2)))) for _ in range(2)] + \
            [P(0, rng.normal(scale=40, size=(3, n))) for _ in range(2)]
        kin = ttspin.kinematics(P(MT, v), P(MT, -v), *parts)
        C = 0.7 * ttspin.correlationLO(kin['beta'], kin['cosTheta'], True) \
            + 0.3 * ttspin.correlationLO(kin['beta'], kin['cosTheta'], False)
        inC = lambda x: np.einsum('njc,cn->jn', kin['basis'], x / np.linalg.norm(x, axis=0))
        b1, nu, lp = side(inC(kin['p']['q']), inC(kin['p']['f']))
        b2, lm, nub = side(inC(kin['m']['q']), inC(kin['m']['f']))
        exact = np.einsum('nmk,mn,kn->n', C, dot(b1, nu) * lp, dot(b2, nub) * np.concatenate([lm[:1], -lm[1:]]))
        for frame in ttspin.FRAMES:
            tr = ttspin.frameTriads(kin, frame)
            w = np.einsum('in,jn->nij', decayVector(*ttspin.angles(kin['p']['f'], tr[0])),
                          decayVector(*ttspin.angles(kin['m']['f'], tr[1]))).reshape(n, 9)
            ratio = np.real(np.einsum('ni,nij,nj->n', w.conj(), ttspin.predictWW(kin, np.full(n, 0.7), tr), w)) / exact
            np.testing.assert_allclose(ratio[:n // 2], ratio[n // 2:], rtol=1e-9, err_msg=frame)


if __name__ == '__main__':
    unittest.main()
