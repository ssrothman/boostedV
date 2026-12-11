"""Known-answer test of records.shiftWithError (analysis/studies/vpol): the quoted uncertainty of a variation's shift
against the spread of the shift over independent pseudo-experiments (python -m unittest tests.test_shiftError from
analysis/, dev env)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import records as rec  # noqa: E402
from bvana import polar  # noqa: E402
from tests.test_recordsSelection import rhoParams, sampleDecays  # noqa: E402

R0 = rhoParams(0.25, 0.55, 0.20, 0.05, 0.0)
NOISE = 0.3


def harmonics(th, ph):
    s2 = np.sin(th) ** 2
    return np.array([1.5 * np.cos(th) ** 2 - 0.5, s2 * np.cos(2 * ph), s2 * np.sin(2 * ph),
                     np.sin(2 * th) * np.cos(ph), np.sin(2 * th) * np.sin(ph)])


def experiment(rng, n, shuffle=False):
    """A nominal sample and a variation of the same events: the same decay angles, independent estimator noise, and
    each sample without a random tenth of the events."""
    th, ph = sampleDecays(R0, n, rng)
    f = harmonics(th, ph)
    out = []
    for _ in range(2):
        keep = rng.random(n) > 0.1
        out.append(({'thetaStar': th[keep], 'phiStar': ph[keep], 'w': np.ones(keep.sum()),
                     'event': np.flatnonzero(keep)}, f[:, keep] + NOISE * rng.normal(size=(5, keep.sum()))))
    (d, g), (dv, gv) = out
    if shuffle:
        dv['event'] = rng.permutation(dv['event'])
    return rec.shiftWithError(d, np.ones(len(d['w']), bool), g, R0, dv, np.ones(len(dv['w']), bool), gv, nboot=30,
                              rng=rng)[:2]


class ShiftError(unittest.TestCase):
    def test_sigma_is_the_spread_of_the_shift(self):
        rng = np.random.default_rng(11)
        res = [experiment(rng, 3000) for _ in range(40)]
        shifts, sig = np.array([r[0] for r in res]), np.array([r[1] for r in res])
        spread = shifts.std(axis=0, ddof=1)
        # 40 experiments: the spread is known to 11%; the bootstrap sigma of 30 replicas to 13% each, 2% in the mean
        np.testing.assert_allclose(sig.mean(axis=0), spread, rtol=0.35)
        # no shift was injected
        self.assertLess(np.max(np.abs(shifts.mean(axis=0)) / (spread / np.sqrt(40))), 3.5)

    def test_shared_events_cancel(self):
        # with the pairing destroyed the fluctuations of the shared decays no longer cancel: larger uncertainty
        rng = np.random.default_rng(12)
        paired = np.mean([experiment(rng, 3000)[1] for _ in range(6)], axis=0)
        unpaired = np.mean([experiment(rng, 3000, shuffle=True)[1] for _ in range(6)], axis=0)
        self.assertTrue(np.all(unpaired > 1.3 * paired), (paired, unpaired))


if __name__ == '__main__':
    unittest.main()
