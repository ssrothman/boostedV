import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scriptpaths  # noqa: F401,E402
import jetStudyCondor as jc  # noqa: E402


class MergeMeta(unittest.TestCase):
    A = dict(sample='x', nread=10, channels=['Zmumu', 'Zee'], nChannel=[1, 2], sumwChannel=[0.5, 1.5], overflow=[0, 1, 2], variant='cf4_clean')

    def test_sums_and_keeps_descriptive(self):
        b = dict(self.A, nread=5, nChannel=[3, 4], sumwChannel=[1.0, 1.0], overflow=[1, 1, 1])
        m = jc.mergeMeta(self.A, b)
        self.assertEqual((m['nread'], m['nChannel'], m['sumwChannel'], m['overflow']), (15, [4, 6], [1.5, 2.5], [1, 2, 3]))
        self.assertEqual((m['channels'], m['variant']), (['Zmumu', 'Zee'], 'cf4_clean'))

    def test_disagreeing_description_is_an_error(self):
        with self.assertRaises(ValueError):
            jc.mergeMeta(self.A, dict(self.A, variant='nominal'))


if __name__ == '__main__':
    unittest.main()
