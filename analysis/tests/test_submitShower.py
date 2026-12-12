"""Known-answer tests of the records-tar choice of the shower merge, analysis/studies/vpol/gen/submit_shower.py
selectTars: the job's tar of a chunk unless remade records exist, then the highest revision (numerically), with the
others reported as superseded; other kinds, other names, other files and filtered chunks are never taken
(python -m unittest tests.test_submitShower from analysis/, dev env)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol', 'gen'))
import submit_shower  # noqa: E402

D = '/store/x/t1P4/'
NAMES = [D + n for n in (
    't1P4_0_0.root', 't1P4_0_0_records.tar', 't1P4_0_0_records.r1.tar',        # chunk 0: remade once
    't1P4_1_0_records.tar',                                                     # chunk 1: the job's only
    't1P4_2_0_records.tar', 't1P4_2_0_records.r9.tar', 't1P4_2_0_records.r10.tar',   # chunk 2: r10 above r9
    't1P4_3_0_records_raw.tar', 't1P4_3_0_records_raw.r1.tar',                 # another kind only
    't1P44_0_0_records.r9.tar', 'xt1P4_6_0_records.tar', 't1P4_4_0_records.r2.tar',   # other names; chunk 4
    't1P4_5_1_records.tar', 't1P4_5_0_records.tar', 't1P4_0_0_records.r1.tar.part')]


class TestSelectTars(unittest.TestCase):
    def test_records(self):
        sel, sup = submit_shower.selectTars(NAMES, 't1P4', 'records')
        self.assertEqual([os.path.basename(n) for n in sel],
                         ['t1P4_0_0_records.r1.tar', 't1P4_1_0_records.tar', 't1P4_2_0_records.r10.tar',
                          't1P4_4_0_records.r2.tar', 't1P4_5_0_records.tar', 't1P4_5_1_records.tar'])
        self.assertEqual([os.path.basename(n) for n in sup],
                         ['t1P4_0_0_records.tar', 't1P4_2_0_records.tar', 't1P4_2_0_records.r9.tar'])

    def test_kindAndChunks(self):
        sel, sup = submit_shower.selectTars(NAMES, 't1P4', 'records_raw')
        self.assertEqual([os.path.basename(n) for n in sel], ['t1P4_3_0_records_raw.r1.tar'])
        self.assertEqual([os.path.basename(n) for n in sup], ['t1P4_3_0_records_raw.tar'])
        sel, sup = submit_shower.selectTars(NAMES, 't1P4', 'records', chunks=[1, 5])
        self.assertEqual([os.path.basename(n) for n in sel],
                         ['t1P4_1_0_records.tar', 't1P4_5_0_records.tar', 't1P4_5_1_records.tar'])
        self.assertEqual(sup, [])
        self.assertEqual(submit_shower.selectTars(NAMES, 't1P', 'records'), ([], []))


if __name__ == '__main__':
    unittest.main()
