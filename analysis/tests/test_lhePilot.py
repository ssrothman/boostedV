"""Known-answer tests of analysis/studies/vpol/lhePilot.py: rho_00 recovered from tt events generated with a known W
helicity fraction (and moved by weights to another), the inter-quartile range of a Breit-Wigner, weighted fractions
and the shape chi2 against their sampling spread, and the W-quark kinematics of a hand-made event (python -m unittest
tests.test_lhePilot from analysis/, dev env)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
from bvana import spin  # noqa: E402
import lhePilot  # noqa: E402

MT, MW, MB = 172.5, 80.4, 4.7


def unit(n, rng):
    v = rng.normal(size=(3, n))
    return v / np.linalg.norm(v, axis=0)


def twoBody(M, m1, m2, direction):
    """Four-vectors (E, p) of the two daughters at rest in M, the first along `direction` (3, n)."""
    p = np.sqrt((M ** 2 - (m1 + m2) ** 2) * (M ** 2 - (m1 - m2) ** 2)) / (2 * M)
    e1, e2 = np.hypot(m1, p), np.hypot(m2, p)
    n = direction.shape[1]
    return np.vstack([np.full(n, e1), p * direction]), np.vstack([np.full(n, e2), -p * direction])


def sampleCos(f0, n, rng):
    """cos theta of the fermion for helicity fractions f0 and f_- = 1 - f0 (left-handed W)."""
    out = np.empty(0)
    while len(out) < n:
        c = rng.uniform(-1, 1, 2 * n)
        p = 0.75 * f0 * (1 - c ** 2) + 0.375 * (1 - f0) * (1 - c) ** 2
        out = np.concatenate([out, c[rng.uniform(0, 1.5, 2 * n) < p]])
    return out[:n]


def density(c, f0):
    return 0.75 * f0 * (1 - c ** 2) + 0.375 * (1 - f0) * (1 - c) ** 2


def topDecay(top, cos, rng):
    """(W, b, fermion) of tops `top` (4, n); the fermion's polar angle in the W frame against the W direction in the
    top frame is arccos(cos)."""
    n = top.shape[1]
    beta = top[1:] / top[0]
    wdir = unit(n, rng)
    W, b = twoBody(MT, MW, MB, wdir)
    # an axis orthogonal to wdir, then the fermion direction at polar angle theta around wdir
    a = np.cross(wdir.T, unit(n, rng).T).T
    a /= np.linalg.norm(a, axis=0)
    phi = rng.uniform(0, 2 * np.pi, n)
    a2 = np.cross(wdir.T, a.T).T
    fdir = cos * wdir + np.sqrt(1 - cos ** 2) * (np.cos(phi) * a + np.sin(phi) * a2)
    f, _ = twoBody(MW, 0.0, 0.0, fdir)
    f = spin.boost(f, -W[1:] / W[0])
    return tuple(spin.boost(x, -beta) for x in (W, b, f))


def records(n, f0, rng, f0lep=None):
    """lheTruth-like records of t t~ events with the hadronic W+ at fraction f0 and the leptonic W- at f0lep (default
    f0), and the fermions' cos theta."""
    tdir = unit(n, rng)
    p = rng.uniform(50, 400, n)
    top = np.vstack([np.hypot(MT, p), p * tdir])
    anti = np.vstack([top[0], -top[1:]])
    boostz = np.vstack([np.zeros(n), np.zeros(n), rng.uniform(-0.5, 0.5, n)])
    top, anti = spin.boost(top, boostz), spin.boost(anti, boostz)
    c1, c2 = sampleCos(f0, n, rng), sampleCos(f0 if f0lep is None else f0lep, n, rng)
    Wh, _, fh = topDecay(top, c1, rng)
    Wl, _, fl = topDecay(anti, c2, rng)
    d = {'weight': np.ones(n), 'Wh_id': np.full(n, 24), 'Wl_id': np.full(n, -24), 'in1_id': np.full(n, 21),
         'in2_id': np.full(n, 21)}
    for name, P in (('Wh', Wh), ('Wl', Wl), ('th', top), ('tl', anti), ('Wh_f', fh), ('Wl_f', fl)):
        for k, c in enumerate(('E', 'px', 'py', 'pz')):
            d['%s_%s' % (name, c)] = P[k]
    return d, c1, c2


class Pilot(unittest.TestCase):
    def test_rho00_recovers_the_helicity_fraction(self):
        rng = np.random.default_rng(5)
        d, c1, c2 = records(40000, 0.7, rng, f0lep=0.6)
        r = lhePilot.rho00(d)
        for k, f0 in (('had', 0.7), ('lep', 0.6)):
            self.assertLess(abs(r[k][0] - f0) / r[k][1], 4)
            self.assertLess(r[k][1], 0.02)
        # weights to f0 = 0.5 move both to 0.5
        w = density(c1, 0.5) / density(c1, 0.7) * density(c2, 0.5) / density(c2, 0.6)
        r = lhePilot.rho00(d, w)
        for k in ('had', 'lep'):
            self.assertLess(abs(r[k][0] - 0.5) / r[k][1], 4)

    def test_iqr_of_a_breit_wigner_is_its_width(self):
        rng = np.random.default_rng(2)
        vals, errs = [], []
        for _ in range(20):
            x = 172.5 + 0.5 * 1.32 * rng.standard_cauchy(20000)
            v, e = lhePilot.iqr(x, nboot=50, rng=rng)
            vals.append(v)
            errs.append(e)
        self.assertLess(abs(np.mean(vals) - 1.32), 3 * np.std(vals) / np.sqrt(20))
        self.assertAlmostEqual(np.mean(errs) / np.std(vals), 1, delta=0.35)
        # weights from a width of 2 to 1.32
        bw = lambda x, g: g / ((x - 172.5) ** 2 + g ** 2 / 4)
        x = 172.5 + rng.standard_cauchy(200000)
        v, e = lhePilot.iqr(x, bw(x, 1.32) / bw(x, 2.0), nboot=30, rng=rng)
        self.assertLess(abs(v - 1.32), 4 * e)

    def test_weighted_fraction_and_shape_chi2(self):
        rng = np.random.default_rng(3)
        fr, er, chi, chiShift = [], [], [], []
        for _ in range(200):
            w = rng.exponential(1.0, 3000)
            flag = rng.uniform(size=3000) < 0.3
            f, e = lhePilot.weightedFraction(flag, w)
            fr.append(f)
            er.append(e)
            x1, x2 = rng.normal(size=3000), rng.normal(size=3000)
            edges = np.linspace(-3, 3, 13)
            c, ndf = lhePilot.shapeChi2(x1, w, x2, np.ones(3000), edges)
            chi.append(c / ndf)
            chiShift.append(lhePilot.shapeChi2(x1 + 0.2, w, x2, np.ones(3000), edges)[0] / ndf)
        self.assertLess(abs(np.mean(fr) - 0.3), 3 * np.std(fr) / np.sqrt(200))
        self.assertAlmostEqual(np.mean(er) / np.std(fr), 1, delta=0.15)
        self.assertAlmostEqual(np.mean(chi), 1, delta=0.1)
        self.assertGreater(np.mean(chiShift), 3)

    def test_quark_kinematics(self):
        q1 = np.array([30.0, 0.0, 0.0])                     # (pT, eta, phi)
        q2 = np.array([40.0, 0.3, 0.4])
        P = lambda pt, eta, phi: np.array([pt * np.cosh(eta), pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)])
        a, b = P(*q1), P(*q2)
        d = {}
        for name, v in (('Wh', a + b), ('Wh_f', a)):
            for k, c in enumerate(('E', 'px', 'py', 'pz')):
                d['%s_%s' % (name, c)] = np.array([v[k]])
        q = lhePilot.quarks(d)
        self.assertAlmostEqual(q['dRqq'][0], 0.5, places=9)
        self.assertAlmostEqual(q['htj'][0], 70.0, places=9)
        self.assertLessEqual(q['ptW'][0], q['htj'][0])
        a, b = P(30.0, 0.0, 3.0), P(40.0, 0.0, -3.0)          # across phi = pi
        for name, v in (('Wh', a + b), ('Wh_f', a)):
            for k, c in enumerate(('E', 'px', 'py', 'pz')):
                d['%s_%s' % (name, c)] = np.array([v[k]])
        self.assertAlmostEqual(lhePilot.quarks(d)['dRqq'][0], 2 * np.pi - 6, places=9)


if __name__ == '__main__':
    unittest.main()
