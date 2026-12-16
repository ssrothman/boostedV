"""Known-answer tests of the role ordering and of the Legendre sums of analysis/studies/vpol/singleW.py (python -m unittest tests.test_singleW
from analysis/, dev env, PYTHONPATH=.:studies/vpol)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import singleW  # noqa: E402


class Role(unittest.TestCase):
    def test_by_role(self):
        # rows: theta W+ (8), theta W- (8), P_l W+ (6), P_l W- (6); values code the W (+1 / -1) and the row
        rows = np.r_[np.arange(8), np.arange(8), 8 + np.arange(6), 8 + np.arange(6)]
        sign = np.r_[np.ones(8), -np.ones(8), np.ones(6), -np.ones(6)]
        x = (sign * (rows + 1))[:, None] * np.ones(3)
        hadPlus = np.array([True, False, True])
        y = singleW.byRole(x, hadPlus)
        had = np.r_[np.arange(8), 16 + np.arange(6)]
        lep = np.r_[8 + np.arange(8), 22 + np.arange(6)]
        for i, h in enumerate(hadPlus):
            # the hadronic W's rows carry its charge, the leptonic W's the other, in the same parameter order
            s = 1 if h else -1
            np.testing.assert_array_equal(y[had, i], s * (np.r_[rows[:8], rows[16:22]] + 1))
            np.testing.assert_array_equal(y[lep, i], -s * (np.r_[rows[:8], rows[16:22]] + 1))


def toLab(P, beta):
    """P (4, n) given in a frame that moves with velocity beta (3, n) in the lab, in the lab."""
    b2 = np.sum(beta ** 2, axis=0)
    g = 1 / np.sqrt(1 - b2)
    bp = np.sum(beta * P[1:], axis=0)
    return np.vstack([g * (P[0] + bp), P[1:] + ((g - 1) * bp / b2 + g * P[0]) * beta])


def decay(M, m1, n):
    """Four-vectors in the rest frame of M of the daughters (mass m1, massless) of a two-body decay along unit n."""
    p = (M ** 2 - m1 ** 2) / (2 * M)
    e1 = np.full(n.shape[1], np.sqrt(p ** 2 + m1 ** 2))
    return np.vstack([e1, p * n]), np.vstack([np.full(n.shape[1], p), -p * n])


class FrameSums(unittest.TestCase):
    def test_legendre_of_collinear_fermions(self):
        # each W's fermion moves along the W direction of the top rest frame (cos theta = +1) for the W+, against it
        # (cos theta = -1) for the W-; the top-frame Legendre sums are then sum(w) and sum(w) (-1)^l
        rng = np.random.default_rng(3)
        n, mt, mW = 7, 172.5, 80.4
        unit = lambda x: x / np.linalg.norm(x, axis=0)
        d = {}
        tops = {}
        for t, sgn in (('t', 1), ('tbar', -1)):
            beta = unit(rng.normal(size=(3, n))) * rng.uniform(0.1, 0.9, n)
            nW = unit(rng.normal(size=(3, n)))
            W, b = decay(mt, mW, nW)
            f, fbar = decay(mW, 0.0, sgn * nW)            # f along the W axis for the W+, against it for the W-
            bW = W[1:] / W[0]
            tops[t] = [toLab(x, beta) for x in (np.vstack([np.full(n, mt), np.zeros((3, n))]), W,
                                                 toLab(f, bW), toLab(fbar, bW))]
        hadPlus = np.arange(n) % 2 == 0
        for i, c in enumerate(('E', 'px', 'py', 'pz')):
            for part, j in (('', 0), ('W', 1), ('Wf', 2)):
                had = np.where(hadPlus, tops['t'][j][i], tops['tbar'][j][i])
                lep = np.where(hadPlus, tops['tbar'][j][i], tops['t'][j][i])
                names = {'': ('th', 'tl'), 'W': ('Wh', 'Wl'), 'Wf': ('Wh_f', 'Wl_f')}[part]
                d['%s_%s' % (names[0], c)], d['%s_%s' % (names[1], c)] = had, lep
        d['Wh_id'] = np.where(hadPlus, 24, -24)
        d['in1_id'] = d['in2_id'] = np.full(n, 21)
        d['weight'] = rng.uniform(-0.5, 2.0, n)
        chunk, singleW.CHUNK = singleW.CHUNK, 3          # several blocks
        try:
            sums = singleW.frameSums(d, 's')
        finally:
            singleW.CHUNK = chunk
        w = d['weight']
        alt = (-1.0) ** np.arange(3, 9)
        np.testing.assert_allclose(sums['s|top|n'], w.sum())
        np.testing.assert_allclose(sums['s|top|sv'][16:22], w.sum() * np.ones(6), atol=1e-9)
        np.testing.assert_allclose(sums['s|top|sv'][22:28], w.sum() * alt, atol=1e-9)
        np.testing.assert_allclose(sums['s|role|sv'][16:22], w[hadPlus].sum() + w[~hadPlus].sum() * alt, atol=1e-9)
        np.testing.assert_allclose(sums['s|role|sv'][22:28], w[~hadPlus].sum() + w[hadPlus].sum() * alt, atol=1e-9)


if __name__ == '__main__':
    unittest.main()
