"""Known-answer tests of analysis/studies/vpol/lheTruth.py: parseEvent on a hand-written LHE event and match on
synthetic LHE and shower records with a known permutation (python -m unittest tests.test_lheTruth from analysis/,
dev env)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import lheTruth  # noqa: E402

# u ubar -> t tbar, t -> b W+ (-> e+ nu_e), tbar -> bbar W- (-> d ubar); the antifermion of each W is listed first.
# Columns: id status mother1 mother2 col1 col2 px py pz E m lifetime spin; header: n idprup weight scale aqed aqcd.
EVENT = '''12 1 +3.25e+00 2.0e+02 7.5e-03 1.12e-01
2 -1 0 0 501 0 0.0 0.0 610.0 610.0 0.0 0. 1.
-2 -1 0 0 0 501 0.0 0.0 -290.0 290.0 0.0 0. -1.
6 2 1 2 501 0 110.0 -40.0 400.0 450.1 172.6 0. 1.
-6 2 1 2 0 501 -110.0 40.0 -80.0 449.9 172.4 0. -1.
24 2 3 3 0 0 70.0 -20.0 250.0 272.2 80.1 0. 1.
5 1 3 3 502 0 40.0 -20.0 150.0 177.9 4.7 0. -1.
-24 2 4 4 0 0 -60.0 30.0 -50.0 118.3 80.6 0. 1.
-5 1 4 4 0 502 -50.0 10.0 -30.0 331.6 4.7 0. 1.
-11 1 5 5 0 0 30.0 -5.0 100.0 104.5 0.0 0. 1.
12 1 5 5 0 0 40.0 -15.0 150.0 167.7 0.0 0. -1.
-2 1 7 7 0 503 -10.0 25.0 -20.0 33.5 0.0 0. 1.
1 1 7 7 503 0 -50.0 5.0 -30.0 84.8 0.0 0. -1.'''.splitlines()


# g g -> t tbar, t -> b W+ (-> c sbar), tbar -> bbar W- (-> e- nubar_e)
EVENT_GG = '''12 1 +7.8e+00 0.28e+03 0.75e-02 0.10e+00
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


class ParseEvent(unittest.TestCase):
    def test_leptonic_Wplus_hadronic_Wminus(self):
        ev, w = lheTruth.parseEvent(EVENT)
        self.assertEqual(w, 3.25)
        self.assertEqual(ev['alphas'], 0.112)
        self.assertEqual(ev['in'], [2, -2])
        expect = {'Wh': (-24, (118.3, -60.0, 30.0, -50.0)),       # the W- decays to quarks
                  'Wh_f': (1, (84.8, -50.0, 5.0, -30.0)),         # its fermion is the d, listed after the ubar
                  'Wl': (24, (272.2, 70.0, -20.0, 250.0)),
                  'Wl_f': (12, (167.7, 40.0, -15.0, 150.0)),      # the neutrino, not the e+
                  'th': (-6, (449.9, -110.0, 40.0, -80.0)),       # the hadronic top has the sign of the hadronic W
                  'tl': (6, (450.1, 110.0, -40.0, 400.0))}
        for name, (pid, mom) in expect.items():
            self.assertEqual(ev[name][0], pid, name)
            np.testing.assert_array_equal(ev[name][1], mom, err_msg=name)

    def test_hadronic_Wplus_gluon_initial_state(self):
        ev, w = lheTruth.parseEvent(EVENT_GG)
        self.assertAlmostEqual(w, 7.8)
        self.assertEqual(ev['in'], [21, 21])
        expect = {'Wh': (24, (360.0, 41.9, -241.3, 249.9)),       # W+ -> c sbar is the hadronic one
                  'Wh_f': (4, (188.3, -16.7, -117.9, 145.9)),     # the c, not the sbar
                  'Wl_f': (11, (191.1, -16.1, 114.0, -152.5)),    # the e- of W- -> e- nubar
                  'th': (6, (384.5, 32.5, -221.7, 260.2)),
                  'tl': (-6, (412.4, -32.5, 221.7, -300.0))}
        for tag, (pid, p4) in expect.items():
            self.assertEqual(ev[tag][0], pid, tag)
            np.testing.assert_allclose(ev[tag][1], p4, err_msg=tag)

    def test_all_hadronic_rejected(self):
        lines = [l.replace('11 1 4 4', '1 1 4 4').replace('-12 1 4 4', '-2 1 4 4') for l in EVENT_GG]
        self.assertIsNone(lheTruth.parseEvent(lines))

    def test_not_lepton_plus_jets_rejected(self):
        lines = [l.replace('-2 1 7 7 0 503', '13 1 7 7 0 0').replace('1 1 7 7 503 0', '-14 1 7 7 0 0')
                 for l in EVENT]
        self.assertIsNone(lheTruth.parseEvent(lines))
        # no hadronic W (rows 7, 11, 12 removed)
        lines = ['9' + EVENT[0][2:]] + [l for i, l in enumerate(EVENT[1:], 1) if i not in (7, 11, 12)]
        self.assertIsNone(lheTruth.parseEvent(lines))


def lheRecord(mh, ml, rng):
    """LHE-like record with hadronic and leptonic W of masses mh, ml and random momenta."""
    d = {}
    for name, m in (('Wh', mh), ('Wl', ml)):
        p = rng.normal(0, 150, (3, len(m)))
        d.update({name + '_E': np.sqrt(m ** 2 + (p ** 2).sum(0)), name + '_px': p[0], name + '_py': p[1],
                  name + '_pz': p[2]})
    return d


class Match(unittest.TestCase):
    def test_permutation_and_shared_cells(self):
        rng = np.random.default_rng(11)
        n = 400
        mh, ml = 79.0 + 0.002 * rng.permutation(n) + 3e-4, rng.uniform(79.0, 79.8, n)   # one Wh cell per event
        # events 0 and 1 share both rounding cells (tol 2e-3) and are not unique: both dropped; events 2 and 3 share
        # the hadronic-W cell only and are both paired
        mh[:4] = 80.0001, 80.0003, 80.5001, 80.5003
        ml[:4] = 81.0001, 81.0002, 81.2, 81.4
        lhe = lheRecord(mh, ml, rng)
        perm = rng.permutation(n)                                  # shower record row i is LHE event perm[i]
        tt = {'Wh_mass': mh[perm].astype(np.float32), 'Wl_mass': ml[perm].astype(np.float32)}
        iL, iT = lheTruth.match(lhe, tt)
        np.testing.assert_array_equal(perm[iT], iL)
        np.testing.assert_array_equal(np.sort(iL), np.arange(2, n))

    def test_record_in_cell_of_other_event(self):
        # LHE events A (80.0019) and B (80.0119); the only shower record is that of an event C absent from the LHE
        # record whose masses fall in the cells of A (80.0021): unique on both sides, rejected by the 1e-4 GeV check.
        # Its float32 twin of A itself is accepted.
        rng = np.random.default_rng(12)
        lhe = lheRecord(np.array([80.0019, 80.0119]), np.array([79.3, 79.3]), rng)
        for mass, expect in ((80.0021, []), (80.0019, [0])):
            tt = {'Wh_mass': np.array([mass], np.float32), 'Wl_mass': np.array([79.3], np.float32)}
            iL, iT = lheTruth.match(lhe, tt)
            np.testing.assert_array_equal(iL, expect)
            np.testing.assert_array_equal(iT, [0] * len(expect))

    def test_duplicates_dropped(self):
        # two shower records in the cell of one LHE event: not unique, the event is not paired; the others are
        rng = np.random.default_rng(13)
        lhe = lheRecord(np.array([80.1, 80.2, 80.3]), np.array([79.1, 79.2, 79.3]), rng)
        tt = {'Wh_mass': np.array([80.3, 80.2, 80.2004, 80.1], np.float32),
              'Wl_mass': np.array([79.3, 79.2, 79.2003, 79.1], np.float32)}
        iL, iT = lheTruth.match(lhe, tt)
        self.assertEqual(sorted(zip(iL.tolist(), iT.tolist())), [(0, 3), (2, 0)])
        # and the mirror case: two LHE events in one cell, the shower record of one of them
        lhe = lheRecord(np.array([80.1, 80.2, 80.2004, 80.3]), np.array([79.1, 79.2, 79.2003, 79.3]), rng)
        tt = {'Wh_mass': np.array([80.3, 80.2004, 80.1], np.float32),
              'Wl_mass': np.array([79.3, 79.2003, 79.1], np.float32)}
        iL, iT = lheTruth.match(lhe, tt)
        self.assertEqual(sorted(zip(iL.tolist(), iT.tolist())), [(0, 2), (3, 0)])


if __name__ == '__main__':
    unittest.main()
