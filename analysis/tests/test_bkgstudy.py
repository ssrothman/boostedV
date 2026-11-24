import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bvana import bkgstudy as bk  # noqa: E402


def coll(rows, flavour):
    """One event; rows: dicts with pt, eta, phi and optional ids."""
    keys = ['pt', 'eta', 'phi', 'dxy', 'dz'] + (['looseId', 'mediumId', 'tightId', 'pfIsoId'] if flavour == 'mu' else ['cutBased'])
    c = {k: np.zeros((1, 4)) for k in keys}
    c['valid'] = np.zeros((1, 4), dtype=bool)
    for i, r in enumerate(rows):
        for k, v in r.items():
            c[k][0, i] = v
        c['valid'][0, i] = True
    return c


PAIR = (np.array([[0.0, 1.0]]), np.array([[0.0, 2.0]]))


def count(c, flavour, **kw):
    d = dict(pt=10.0, level=0, ip=0)
    d.update(kw)
    return int(bk.countExtra(c, flavour, PAIR[0], PAIR[1], d['pt'], d['level'], d['ip'])[0])


class Veto(unittest.TestCase):
    def test_pair_removed_within_radius_only(self):
        pair = dict(pt=40, eta=0.0, phi=0.0)
        nearPair = dict(pt=40, eta=0.005, phi=0.0)     # within 0.01: the pair lepton itself
        other = dict(pt=40, eta=0.05, phi=0.0)         # beyond 0.01: a different lepton
        self.assertEqual(count(coll([pair], 'mu'), 'mu'), 0)
        self.assertEqual(count(coll([nearPair], 'mu'), 'mu'), 0)
        self.assertEqual(count(coll([other], 'mu'), 'mu'), 1)

    def test_pt_threshold_is_strict(self):
        c = coll([dict(pt=10.0, eta=2.0, phi=-2.0), dict(pt=10.1, eta=-2.0, phi=1.0)], 'mu')
        self.assertEqual(count(c, 'mu', pt=10.0), 1)

    def test_muon_levels(self):
        base = dict(pt=30, eta=2.0, phi=-2.0, looseId=1, mediumId=0, tightId=0, pfIsoId=2)
        self.assertEqual([count(coll([dict(base, looseId=0, pfIsoId=0)], 'mu'), 'mu', level=l) for l in range(5)], [1, 0, 0, 0, 0])
        self.assertEqual([count(coll([base], 'mu'), 'mu', level=l) for l in range(5)], [1, 1, 1, 0, 0])
        self.assertEqual([count(coll([dict(base, pfIsoId=1)], 'mu'), 'mu', level=l) for l in range(5)], [1, 1, 0, 0, 0])
        self.assertEqual([count(coll([dict(base, mediumId=1, tightId=1)], 'mu'), 'mu', level=l) for l in range(5)], [1, 1, 1, 1, 1])

    def test_electron_levels_and_ip(self):
        e = dict(pt=30, eta=2.0, phi=-2.0, cutBased=2, dxy=0.0, dz=0.0)
        self.assertEqual([count(coll([e], 'el'), 'el', level=l) for l in range(5)], [1, 1, 1, 0, 0])
        far = dict(e, dxy=0.3)
        self.assertEqual((count(coll([far], 'el'), 'el', ip=0), count(coll([far], 'el'), 'el', ip=1)), (1, 0))
        farZ = dict(e, dz=0.6)
        self.assertEqual(count(coll([farZ], 'el'), 'el', ip=1), 0)

    def test_definitions_unique(self):
        names = [d[0] for d in bk.vetoDefinitions()]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(names), len(bk.PT_THRESHOLDS) * len(bk.LEVELS) * 2)


if __name__ == '__main__':
    unittest.main()
