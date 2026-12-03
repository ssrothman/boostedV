"""Tests of lheTruth.parseEvent and lheTruth.match (mambaforge dev; python3 -m unittest test_lheTruth)."""
import unittest

import numpy as np

import lheTruth as L

EVENT = '''12 1 +7.8e+00 0.28e+03 0.75e-02 0.10e+00
21 -1 0 0 502 503 0 0 378.5 378.5 0 0. 1.
21 -1 0 0 503 504 0 0 -418.4 418.4 0 0. -1.
-6 2 1 2 0 504 -32.5 221.7 -300.0 412.4 172.7 0. 9.
-24 2 3 3 0 0 -34.1 220.2 -194.4 306.7 81.2 0. 9.
6 2 1 2 502 0 32.5 -221.7 260.2 384.5 172.9 0. 9.
24 2 5 5 0 0 41.9 -241.3 249.9 360.0 84.9 0. 9.
4 1 6 6 501 0 -16.7 -117.9 145.9 188.3 0 0. -1.
-3 1 6 6 0 501 58.7 -123.4 104.0 171.8 0 0. 1.
5 1 5 5 502 0 -9.4 19.5 10.3 24.5 4.7 0. -1.
11 1 4 4 0 0 -16.1 114.0 -152.5 191.1 0 0. -1.
-12 1 4 4 0 0 -18.0 106.2 -41.9 115.5 0 0. 1.
-5 1 3 3 0 504 1.6 1.5 -105.6 105.7 4.7 0. 1.'''.splitlines()


class ParseTest(unittest.TestCase):
    def test_assignment(self):
        ev, w = L.parseEvent(EVENT)
        self.assertEqual(ev['Wh'][0], 24)              # W+ -> c s~ is the hadronic one
        self.assertEqual(ev['Wh_f'][0], 4)             # fermion = c, not s~
        self.assertEqual(ev['Wl_f'][0], 11)            # e- is the fermion of W- -> e- ve~
        self.assertEqual(ev['th'][0], 6)               # hadronic top has the hadronic W's sign
        self.assertEqual(ev['tl'][0], -6)
        self.assertAlmostEqual(w, 7.8)
        np.testing.assert_allclose(ev['Wh'][1], (360.0, 41.9, -241.3, 249.9))     # (E, px, py, pz) of the W+
        np.testing.assert_allclose(ev['Wh_f'][1], (188.3, -16.7, -117.9, 145.9))  # the c quark
        np.testing.assert_allclose(ev["th"][1], (384.5, 32.5, -221.7, 260.2))     # the top, not the antitop
        np.testing.assert_allclose(ev['tl'][1], (412.4, -32.5, 221.7, -300.0))

    def test_all_hadronic_rejected(self):
        lines = [l.replace('11 1 4 4', '1 1 4 4').replace('-12 1 4 4', '-2 1 4 4') for l in EVENT]
        self.assertIsNone(L.parseEvent(lines))


class MatchTest(unittest.TestCase):
    def test_permuted_records(self):
        rng = np.random.default_rng(1)
        n = 1000
        mh, ml = rng.normal(80.4, 2, n), rng.normal(80.4, 2, n)
        lhe = {}
        for name, m in (('Wh', mh), ('Wl', ml)):
            p = rng.normal(0, 100, (3, n))
            lhe.update({name + '_E': np.sqrt(m ** 2 + (p ** 2).sum(0)), name + '_px': p[0], name + '_py': p[1],
                        name + '_pz': p[2]})
        perm = rng.permutation(n)
        tt = {'Wh_mass': mh[perm].astype(np.float32), 'Wl_mass': ml[perm].astype(np.float32)}
        iL, iT = L.match(lhe, tt)
        self.assertGreater(len(iL), 0.99 * n)
        np.testing.assert_array_equal(perm[iT], iL)   # each pair is the same event
        # a record whose rounding moved it into the cell of another event whose own record is absent is not paired
        def event(mh, ml):
            return {'Wh_E': [mh], 'Wh_px': [0.0], 'Wh_py': [0.0], 'Wh_pz': [0.0],
                    'Wl_E': [ml], 'Wl_px': [0.0], 'Wl_py': [0.0], 'Wl_pz': [0.0]}
        two = {k: np.array(event(80.0, 80.0)[k] + event(80.0024, 80.0)[k]) for k in event(0, 0)}   # A, B
        recA = {'Wh_mass': np.array([80.0021]), 'Wl_mass': np.array([80.0])}                      # A, in B's cell
        self.assertEqual(len(L.match(two, recA)[0]), 0)
        tt['Wl_mass'] = tt['Wl_mass'] + 1.0           # no common events -> no pairs
        self.assertEqual(len(L.match(lhe, tt)[0]), 0)


if __name__ == '__main__':
    unittest.main()
