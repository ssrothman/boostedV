"""Test of make_fullsim.stitchSamples (the m_tt slice combined with the inclusive sample).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Run: python3 -m unittest test_make_fullsim (from this directory).
"""
import unittest

import numpy as np

import make_fullsim as fs


def sample(rng, n, mtt, w, x):
    d = {'w': np.full(n, w), 'gen_mtt': mtt, 'x': x, 'event': np.arange(n), 'sumw': 1.0, 'nFiles': 1}
    d['cuts'] = {'base': np.ones(n, bool)}
    return d


class TestStitch(unittest.TestCase):
    def test_yieldsAndWeights(self):
        rng = np.random.default_rng(2)
        incl = sample(rng, 20000, rng.uniform(300, 2000, 20000), 2.0, rng.normal(size=20000))
        sl = sample(rng, 8000, rng.uniform(700, 1000, 8000), 0.3, rng.normal(size=8000))
        merged, info = fs.stitchSamples(incl, sl, 700.0, 1000.0)
        inW = (incl['gen_mtt'] >= 700) & (incl['gen_mtt'] < 1000)
        mIn = (merged['gen_mtt'] >= 700) & (merged['gen_mtt'] < 1000)
        # the in-window yield is the inclusive one, the outside is unchanged, and both samples are kept
        self.assertAlmostEqual(merged['w'][mIn].sum(), incl['w'][inW].sum(), places=6)
        self.assertAlmostEqual(merged['w'][~mIn].sum(), incl['w'][~inW].sum(), places=6)
        self.assertEqual(len(merged['w']), 28000)
        # equal-weight samples: shares proportional to the numbers of events
        nI = inW.sum()
        share = merged['w'][20000:].sum() / merged['w'][mIn].sum()
        self.assertAlmostEqual(share, 8000 / (8000 + nI), places=6)
        self.assertAlmostEqual(info['k'], incl['w'][inW].sum() / sl['w'].sum(), places=9)
        self.assertAlmostEqual(info['kErr'] / info['k'], np.sqrt(1 / nI + 1 / 8000), places=9)

    def test_effectiveNumbers(self):
        # unequal slice weights: the shares follow the effective numbers of events, not the counts
        rng = np.random.default_rng(3)
        incl = sample(rng, 20000, rng.uniform(300, 2000, 20000), 2.0, rng.normal(size=20000))
        sl = sample(rng, 8000, rng.uniform(700, 1000, 8000), 0.3, rng.normal(size=8000))
        sl['w'] = 0.3 * rng.exponential(1.0, 8000) ** 2
        merged, _ = fs.stitchSamples(incl, sl, 700.0, 1000.0)
        inW = (incl['gen_mtt'] >= 700) & (incl['gen_mtt'] < 1000)
        nS = sl['w'].sum() ** 2 / (sl['w'] ** 2).sum()
        share = merged['w'][20000:].sum() / merged['w'][(merged['gen_mtt'] >= 700) & (merged['gen_mtt'] < 1000)].sum()
        self.assertAlmostEqual(share, nS / (nS + inW.sum()), places=6)


if __name__ == '__main__':
    unittest.main()
