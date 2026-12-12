"""Known-answer test of the role ordering of analysis/studies/vpol/singleW.py (python -m unittest tests.test_singleW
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


if __name__ == '__main__':
    unittest.main()
