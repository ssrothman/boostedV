"""Known-answer tests of the event weights in the hard-process checks (the collapsed LHE files carry a copy group of m
records as one event of weight m): cpoddNull's weighted slope and its error, singleW's weighted mean error. The
weighted slope must equal the unweighted one on the rows repeated m times, and the errors must equal
sum w^2 (z - mean)^2 / (sum w)^2 computed directly (python -m unittest tests.test_copyWeights from analysis/, dev env)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import cpoddNull  # noqa: E402
import singleW  # noqa: E402


class Sums(dict):
    @property
    def files(self):
        return list(self)


class CopyWeights(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(4)
        self.n = 400
        self.a = rng.normal(size=self.n)
        self.f = rng.normal(size=(3, self.n)) + 0.3 * self.a
        self.m = rng.choice([1, 1, 1, 2, 5], size=self.n).astype(float)

    def test_slope_and_error(self):
        a, f, m = self.a, self.f, self.m
        s, C = cpoddNull.slopeCov(cpoddNull.moments(a, f, m))
        rep = np.repeat(np.arange(self.n), m.astype(int))
        s1, _ = cpoddNull.slopeCov(cpoddNull.moments(a[rep], f[:, rep]))
        np.testing.assert_allclose(s, s1, rtol=1e-12)
        ab, fb = m @ a / m.sum(), f @ m / m.sum()
        z = (a - ab) * (f - fb[:, None])
        sd = z @ m / m.sum()
        np.testing.assert_allclose(s, sd, rtol=1e-12)
        Cd = ((z - sd[:, None]) * m ** 2) @ (z - sd[:, None]).T / m.sum() ** 2
        np.testing.assert_allclose(C, Cd, rtol=1e-10)
        # a common scale of the weights changes nothing
        s2, C2 = cpoddNull.slopeCov(cpoddNull.moments(a, f, 15.97 * m))
        np.testing.assert_allclose(s2, s, rtol=1e-12)
        np.testing.assert_allclose(C2, C, rtol=1e-10)
        # without weights the per-event formula
        s0, C0 = cpoddNull.slopeCov({k: v for k, v in cpoddNull.moments(a, f).items() if not k.startswith('w2_')})
        z0 = (a - a.mean()) * (f - f.mean(axis=1)[:, None])
        np.testing.assert_allclose(C0, np.cov(z0, bias=True) / self.n, rtol=1e-10)

    def test_singleW_weighted_error(self):
        y, m = self.f, self.m
        sums = Sums({'x|top|n': m.sum(), 'x|top|sv': y @ m, 'x|top|slo': np.zeros(3), 'x|top|slo0': np.zeros(3),
                     'x|top|syy': (y * m) @ y.T, 'x|top|n2': m @ m, 'x|top|sy2': y @ (m * m),
                     'x|top|syy2': (y * m * m) @ y.T})
        N, mean, _, _, cov, _, _ = singleW.pooled(sums, ['x'], 'top')
        yb = y @ m / m.sum()
        np.testing.assert_allclose(mean, yb, rtol=1e-12)
        np.testing.assert_allclose(cov, ((y - yb[:, None]) * m ** 2) @ (y - yb[:, None]).T / m.sum() ** 2, rtol=1e-10)


if __name__ == '__main__':
    unittest.main()
