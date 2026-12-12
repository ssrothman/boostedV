"""Known-answer tests of analysis/studies/vpol/showerio.py: MiniAOD's float16 rounding against hand-computed bit
patterns and against IEEE half (numpy) away from ties, the eta/phi packing and unpacking with its phi shift, and the
lost-events rule (python -m unittest tests.test_showerio from analysis/, dev env)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import showerio  # noqa: E402


class TestHalf(unittest.TestCase):
    def test_bit_patterns(self):
        x = np.array([1.0, 0.5, -2.0, 65504.0, 2.0 ** -14, 2.0 ** -20, 1.00048828125, 1.99951171875, 1e6, 0.0],
                     dtype=np.float32)
        want = [0x3C00, 0x3800, 0xC000, 0x7BFF, 0x0400, 0x0010, 0x3C01, 0x3FFF, 0x7C00, 0x0000]
        self.assertEqual(showerio.float32to16round(x).tolist(), want)

    def test_nearest_away_from_ties(self):
        # off ties and below mantissa 1023 the rule is round to nearest, which numpy's IEEE conversion also is
        rng = np.random.default_rng(1)
        x = (rng.uniform(-14, 15, 200000)).astype(np.float32)
        x = np.float32(2.0) ** x * rng.choice([-1, 1], x.size).astype(np.float32)
        u = x.view(np.uint32)
        tie = (u & 0x1FFF) == 0x1000
        top = ((u >> 13) & 0x3FF) == 0x3FF
        k = ~tie & ~top
        np.testing.assert_array_equal(showerio.float32to16round(x[k]), x[k].astype(np.float16).view(np.uint16))
        # exactly half way: half up (IEEE: to even)
        self.assertTrue(np.all(showerio.float32to16round(x[tie & ~top]) >= x[tie & ~top].astype(np.float16).view(np.uint16)))

    def test_decode(self):
        self.assertEqual(showerio.float16to32(0x0001), np.float32(2.0 ** -24))
        self.assertEqual(showerio.float16to32(0x7BFF), np.float32(65504.0))


class TestPacking(unittest.TestCase):
    def test_angles(self):
        pt, eta, phi, m = showerio.pack(np.array([50.0, 1e6]), np.array([2.5, -6.0]), np.array([np.pi, -1.0]),
                                        np.array([0.13957, 0.0]))
        self.assertEqual(eta.tolist(), [13653, -32767])
        self.assertEqual(phi.tolist(), [32169, -10240])
        self.assertEqual(pt[1], 0x7BFF)
        np.testing.assert_array_equal(showerio.packable(np.array([6.00009, 6.0001, -7.0, np.inf])),
                                      [True, False, False, False])
        self.assertEqual(showerio._round(np.array([-2.5, 2.5, 0.5]))[0:3].tolist(), [-3.0, 3.0, 1.0])

    def test_unpack_shift_and_steps(self):
        rng = np.random.default_rng(2)
        n = 100000
        pt0, eta0, phi0 = np.exp(rng.uniform(-3, 7, n)), rng.uniform(-5.9, 5.9, n), rng.uniform(-np.pi, np.pi, n)
        pt, eta, phi, m = showerio.unpack(*showerio.pack(pt0, eta0, phi0, np.full(n, 0.13957)))
        self.assertLess(np.max(np.abs(eta - eta0)), 0.5 * 6 / 32767 + 1e-6)  # + float32 rounding of the unpacked eta
        shift = np.where(pt < 1, 0.1 * pt, 0.1 / pt) * 3.2 / 32767
        self.assertLess(np.max(np.abs(phi - phi0) - shift), 0.5 * 3.2 / 32767 + 1e-6)
        self.assertLess(np.max(np.abs(pt / pt0 - 1)), 2.0 ** -11 * 1.0001)
        # the shift: +0.1 pT for even int(10 pT) below 1 GeV, -0.1 pT for odd
        p, _, f, _ = showerio.unpack(showerio.float32to16round(np.float32([0.05, 0.15])), np.zeros(2, np.int16),
                                     np.zeros(2, np.int16), np.zeros(2, np.uint16))
        np.testing.assert_allclose(f, [0.1 * p[0] * 3.2 / 32767, -0.1 * p[1] * 3.2 / 32767], rtol=1e-12)


class TestLost(unittest.TestCase):
    def test_common(self):
        kn, kv, c = showerio.commonEvents(np.array([1, 2, 3, 5]), np.array([5, 3, 4]))
        self.assertEqual(kn.tolist(), [False, False, True, True])
        self.assertEqual(kv.tolist(), [True, True, False])
        self.assertEqual(c, {'common': 2, 'onlyNominal': 2, 'onlyVariation': 1})
        with self.assertRaises(ValueError):
            showerio.commonEvents(np.array([1, 1]), np.array([1]))


if __name__ == '__main__':
    unittest.main()
