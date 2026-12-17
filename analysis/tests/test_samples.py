"""Known-answer tests of the event join and the stitch weights of bvana.samples."""
import unittest

import numpy as np

from bvana import samples


class JoinRows(unittest.TestCase):
    def test_shuffled_subset_and_missing_row(self):
        rng = np.random.default_rng(1)
        n = 5000
        table = dict(file=rng.integers(0, 20, n), run=np.ones(n, int), lumi=rng.integers(1, 2 ** 20, n),
                     event=rng.permutation(n) * 1000003 % 2 ** 32)
        pick = rng.choice(n, 1200, replace=False)
        rows = {k: v[pick] for k, v in table.items()}
        np.testing.assert_array_equal(samples.joinRows(table, rows), pick)
        rows['event'] = rows['event'].copy()
        rows['event'][7] += 1
        with self.assertRaises(ValueError):
            samples.joinRows(table, rows)

    def test_same_event_number_in_two_files(self):
        table = dict(file=np.array([0, 1]), run=np.array([1, 1]), lumi=np.array([5, 5]), event=np.array([9, 9]))
        np.testing.assert_array_equal(samples.joinRows(table, {k: v[::-1] for k, v in table.items()}), [1, 0])


class StitchWeights(unittest.TestCase):
    def test_window_sum_and_shares(self):
        rng = np.random.default_rng(2)
        x = rng.uniform(0, 2000, 10000)
        wI = np.full(10000, 2.0)
        wS = np.full(3000, 0.1)
        inW = (x >= 700) & (x < 1000)
        a, b, info = samples.stitchWeights(wI, x, wS, 700, 1000)
        np.testing.assert_allclose(a[~inW], wI[~inW])
        self.assertAlmostEqual(a[inW].sum() + b.sum(), wI[inW].sum())
        nI = inW.sum()
        self.assertAlmostEqual(a[inW].sum() / wI[inW].sum(), nI / (nI + 3000))


if __name__ == '__main__':
    unittest.main()
