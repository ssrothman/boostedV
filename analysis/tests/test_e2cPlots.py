"""Tests of e2cPlots: the FINE categories refine the stack processes."""
import unittest

import scriptpaths  # noqa: F401
import e2cPlots

SAMPLES = ['DYto2L-4Jets_MLL-50_PTLL-600_MLM', 'TTto2L2Nu_powheg', 'TWminusto2L2Nu_powheg', 'TbarWplusto2L2Nu_powheg',
           'WWto2L2Nu_powheg', 'WZto2L2Q_powheg', 'WZto3LNu_powheg', 'ZH_Hto2B_Zto2L_powheg', 'ZH_Hto2C_Zto2L_powheg',
           'ZH_Hto2Glu_Zto2L_minlo', 'ZZto2L2Q_powheg', 'ZZto4L_powheg', 'ggZH_Hto2B_Zto2L_powheg',
           'ggZH_Hto2Glu_Zto2L_powheg']
COARSE = {'ZZ (boson jet)': 'VV->2l2q: boson jet', 'ZW (boson jet)': 'VV->2l2q: boson jet',
          'ZH, ggZH (boson jet)': 'ZH, ggZH: boson jet', 'ZV (not the boson jet)': 'VV, VH samples: not the boson jet'}


class Fine(unittest.TestCase):
    def test_boson_jets(self):
        expect = {'ZZto2L2Q_powheg': 'ZZ (boson jet)', 'WZto2L2Q_powheg': 'ZW (boson jet)',
                  'ZH_Hto2C_Zto2L_powheg': 'ZH, ggZH (boson jet)', 'ggZH_Hto2B_Zto2L_powheg': 'ZH, ggZH (boson jet)',
                  'ZZto4L_powheg': 'WW, WZ->3l, ZZ->4l', 'WZto3LNu_powheg': 'WW, WZ->3l, ZZ->4l'}
        for sample, cat in expect.items():
            self.assertEqual(e2cPlots.fine(sample, 1), cat, sample)
        self.assertEqual(e2cPlots.fine('ZH_Hto2B_Zto2L_powheg', 0), 'ZV (not the boson jet)')

    def test_refines_processes(self):
        names = {k for k, _ in e2cPlots.FINE}
        for sample in SAMPLES:
            for b in (0, 1):
                f = e2cPlots.fine(sample, b)
                self.assertIn(f, names)
                self.assertEqual(COARSE.get(f, f), e2cPlots.process(sample, b), (sample, b))


if __name__ == '__main__':
    unittest.main()
