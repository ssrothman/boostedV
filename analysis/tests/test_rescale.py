"""rescale.py: every weighted quantity of a run.py output scales by its sample's factor, once."""
import os
import sys
import unittest

import hist
import numpy as np
from coffea.processor import column_accumulator

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rescale import rescale  # noqa: E402


def output():
    h = hist.Hist(hist.axis.Regular(2, 0, 2, name='x'), storage='weight')
    h.fill([0.5, 1.5, 1.5], weight=[1.0, 2.0, 3.0])
    return {'hists': {'h': {'R': {'A': h}}}, 'cutflow': {'R': {'A': {'channel': {'n': 3, 'sumw': 6.0, 'jets': 3}}}},
            'sumw': {'A': 6.0}, 'tables': {'t': {'R': {'A': {'weight': column_accumulator(np.array([1.0, 2.0])),
                                                             'pt': column_accumulator(np.array([300.0, 400.0]))}}}},
            'lumi': None}


class Rescale(unittest.TestCase):
    def test_scales_everything_weighted(self):
        out = rescale(output(), {'A': 10.0}, 5.0)
        v = out['hists']['h']['R']['A'].view(flow=False)
        self.assertEqual(list(v['value']), [10.0, 50.0])
        self.assertEqual(list(v['variance']), [100.0, 1300.0])
        self.assertEqual(out['cutflow']['R']['A']['channel']['sumw'], 60.0)
        self.assertEqual(out['sumw']['A'], 60.0)
        cols = out['tables']['t']['R']['A']
        self.assertEqual(list(cols['weight'].value), [10.0, 20.0])
        self.assertEqual(list(cols['pt'].value), [300.0, 400.0])
        self.assertEqual(out['lumi'], 5.0)

    def test_refuses_normalised_output(self):
        out = rescale(output(), {'A': 10.0}, 5.0)
        with self.assertRaisesRegex(ValueError, 'already normalised'):
            rescale(out, {'A': 10.0}, 5.0)

    def test_output_without_tables(self):
        out = output()
        del out['tables']
        self.assertEqual(rescale(out, {'A': 2.0}, 1.0)['sumw']['A'], 12.0)


if __name__ == '__main__':
    unittest.main()
