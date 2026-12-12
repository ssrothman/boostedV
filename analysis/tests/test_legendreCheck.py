"""Known-answer tests of analysis/studies/vpol/legendreCheck.py: weighted events drawn from a spin-1 decay
distribution have Legendre moments l = 3..8 consistent with zero, with a per-event covariance equal to the scatter
over independent toys and a chi2 of mean dof; a planted P_4 term is flagged by the test
(python -m unittest tests.test_legendreCheck from analysis/, dev env, PYTHONPATH=.:studies/vpol)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import legendreCheck  # noqa: E402


def draw(rng, n, a, b, c4=0.0):
    """n values of cos theta with density proportional to 1 + a c + b c^2 + c4 P_4(c) (rejection sampling)."""
    out = []
    top = 1 + abs(a) + abs(b) + abs(c4)
    while sum(len(x) for x in out) < n:
        c = rng.uniform(-1, 1, 2 * n)
        f = 1 + a * c + b * c * c + c4 * (35 * c ** 4 - 30 * c ** 2 + 3) / 8
        out.append(c[rng.uniform(0, top, 2 * n) < f])
    return np.concatenate(out)[:n]


def sample(rng, n, c4=0.0):
    """Events of two Ws with different spin-1 states; weights unrelated to the angles."""
    hp = rng.random(n) < 0.5
    return {'had': draw(rng, n, 0.3, 0.4, c4), 'lep': draw(rng, n, -0.6, 0.2), 'hadPlus': hp,
            'weight': rng.uniform(0.2, 3.0, n), 'fileIndex': rng.integers(0, 5, n)}


class Legendre(unittest.TestCase):
    def test_null_and_covariance(self):
        rng = np.random.default_rng(2)
        ms, errs, chis = [], [], []
        for _ in range(200):
            r = legendreCheck.analyse(sample(rng, 4000), 'role')
            ms.append(r['m'])
            errs.append(r['err'])
            chis.append(r['chi2'][0])
        ms = np.array(ms)
        # the moments are null; the per-event error equals the scatter over toys
        np.testing.assert_allclose(ms.mean(0), 0, atol=4 * ms.std(0).max() / np.sqrt(len(ms)))
        np.testing.assert_allclose(ms.std(0, ddof=1) / np.mean(errs, 0), 1, atol=0.15)
        self.assertLess(abs(np.mean(chis) - 12), 0.8)
        # the full ordering on the same events: 24 moments, still null
        self.assertEqual(len(legendreCheck.analyse(sample(rng, 4000), 'full')['m']), 24)

    def test_scatter_and_planted(self):
        rng = np.random.default_rng(4)
        ev = {k: sample(rng, 20000) for k in 'abc'}
        res = {k: legendreCheck.analyse(e, 'role', files=True) for k, e in ev.items()}
        self.assertGreater(min(r['scatter']['p'] for r in res.values()), 1e-3)
        self.assertEqual(legendreCheck.test(res)['dof'], 36)
        # a P_4 term of 0.3 in the hadronic W of one sample (moment 0.3 (2/9) / 2.27 = 0.029, error about 0.0026)
        bad = dict(ev, b=sample(rng, 20000, c4=0.3))
        t = legendreCheck.test({k: legendreCheck.analyse(e, 'role') for k, e in bad.items()})
        self.assertEqual(t['verdict'], 'defect')
        # the reweighting plant moves the hadronic l = 4 moment by eps <P_4^2>, about eps/9
        e = ev['a']
        r0 = legendreCheck.analyse(e, 'role')['m'][1]
        r1 = legendreCheck.analyse(e, 'role', weight=legendreCheck.p4Reweight(e, 0.05))['m'][1]
        self.assertAlmostEqual((r1 - r0) / (0.05 / 9), 1, delta=0.15)


if __name__ == '__main__':
    unittest.main()
