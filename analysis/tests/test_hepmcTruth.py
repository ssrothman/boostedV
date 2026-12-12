"""Known-answer tests of analysis/studies/vpol/hepmcTruth.py on hand-written HepMC2 events: the angular-ordered layout
(moved b and W on the next copies, a moved quark given as the products of its first branching) and the dipole layout
(top as an orphan incoming particle, decay products already moved) (python -m unittest tests.test_hepmcTruth from
analysis/, dev env)."""
import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import hepmcTruth  # noqa: E402


def P(bar, pid, e, px, py, pz, end):
    return 'P %d %d %g %g %g %g 0 2 0 0 %d 0' % (bar, pid, px, py, pz, e, end)


AO = '\n'.join([
    'E 7 -1 -1 -1 -1 0 0 9 1 2 0 1 1.0',
    'V -1 0 0 0 0 0 1 2 0', P(1, 21, 400, 10, 20, 300, -1), P(2, 6, 400, 10, 20, 300, -2), P(3, -6, 50, 0, 0, 0, 0),
    'V -2 0 0 0 0 0 0 2 0', P(4, 5, 100, 30, 0, 80, -3), P(5, 24, 300, -20, 20, 220, -4),
    'V -3 0 0 0 0 0 0 1 0', P(6, 5, 110, 35, 5, 90, 0),
    'V -4 0 0 0 0 0 0 1 0', P(7, 24, 290, -25, 15, 210, -5),
    'V -5 0 0 0 0 0 0 2 0', P(8, 2, 200, -30, 10, 150, -6), P(9, -1, 100, 10, 10, 70, -7),
    'V -6 0 0 0 0 0 0 2 0', P(10, 2, 150, -30, 5, 110, 0), P(11, 21, 45, -2, 3, 35, 0),
    'V -7 0 0 0 0 0 0 1 0', P(12, -1, 95, 7, 7, 65, 0), ''])
DIPOLE = '\n'.join([
    'E 8 -1 -1 -1 -1 0 0 2 1 2 0 1 1.0',
    'V -2 0 0 0 0 0 1 2 0', P(2, 6, 400, 10, 20, 300, -2), P(4, 5, 101, 31, 1, 81, 0), P(5, 24, 299, -21, 19, 219, -5),
    'V -5 0 0 0 0 0 0 2 0', P(8, 2, 199, -31, 9, 149, 0), P(9, -1, 100, 10, 10, 70, 0), ''])


class TestTruth(unittest.TestCase):
    def read(self, text):
        with tempfile.NamedTemporaryFile('w', suffix='.hepmc', delete=False) as f:
            f.write('HepMC::Version 2.06.09\nHepMC::IO_GenEvent-START_EVENT_LISTING\n' + text +
                    'HepMC::IO_GenEvent-END_EVENT_LISTING\n')
        try:
            return hepmcTruth.read(f.name)
        finally:
            os.remove(f.name)

    def p(self, d, key):
        return [float(d['%s_%s' % (key, c)][0]) for c in ('E', 'px', 'py', 'pz')]

    def test_angular_ordered(self):
        d = self.read(AO)
        self.assertEqual(d['event'].tolist(), [7])
        self.assertEqual(self.p(d, 'top_0'), [400, 10, 20, 300])
        self.assertEqual(self.p(d, 'b_decay_0'), [110, 35, 5, 90])
        self.assertEqual(self.p(d, 'W_decay_0'), [290, -25, 15, 210])
        self.assertEqual(self.p(d, 'W_last_0'), [290, -25, 15, 210])
        self.assertEqual(self.p(d, 'fermion_0'), [195, -32, 8, 145])       # u' + g of its first branching
        self.assertEqual(self.p(d, 'antifermion_0'), [95, 7, 7, 65])
        self.assertEqual(self.p(d, 'b_last_0'), [110, 35, 5, 90])
        self.assertEqual(int(d['fermion_0_id'][0]), 2)
        self.assertTrue(np.isnan(d['top_1_E'][0]))                         # the antitop does not decay here

    def test_dipole(self):
        d = self.read(DIPOLE)
        self.assertEqual(self.p(d, 'b_decay_0'), [101, 31, 1, 81])
        self.assertEqual(self.p(d, 'W_last_0'), [299, -21, 19, 219])
        self.assertEqual(self.p(d, 'fermion_0'), [199, -31, 9, 149])
        self.assertEqual(int(d['antifermion_0_id'][0]), -1)


if __name__ == '__main__':
    unittest.main()
