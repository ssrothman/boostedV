"""Tests of analysis/studies/vpol/records.py on synthetic records (python -m unittest tests.test_records from analysis/,
dev env)."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import records  # noqa: E402


class Synthetic(unittest.TestCase):
    """Sample S: NEV events 0..NEV-1 with x ~ N(MU, 1) in the per-event table; jets: two rows per event with y = x of
    their event plus a jet-level offset 0.5 * jetIdx; sigma 2 pb, nEvents 1000 in the metadata."""
    NEV, MU = 20000, 0.3

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        rng = np.random.default_rng(8)
        ev = np.arange(cls.NEV)
        x = rng.normal(cls.MU, 1.0, cls.NEV)
        cls.x = x
        np.savez(os.path.join(cls.tmp.name, 'S_tt.npz'), event=ev, x=x)
        jev = np.repeat(ev, 2)
        idx = np.tile([0, 1], cls.NEV)
        np.savez(os.path.join(cls.tmp.name, 'S_jets.npz'), event=jev, jetIdx=idx, y=x[jev] + 0.5 * idx)
        np.savez(os.path.join(cls.tmp.name, 'S_lhe.npz'), lheIndex=np.arange(7))
        with open(os.path.join(cls.tmp.name, 'S_meta.json'), 'w') as f:
            json.dump({'sigma_pb': 2.0, 'nEvents': 1000}, f)
        cls.patch = mock.patch.object(records, 'RECORDS', cls.tmp.name)
        cls.patch.start()

    @classmethod
    def tearDownClass(cls):
        cls.patch.stop()
        cls.tmp.cleanup()

    def full(self):
        return mock.patch.dict(os.environ, {'VPOL_QUICK': '0'})

    def quick(self):
        return mock.patch.dict(os.environ, {'VPOL_QUICK': '1'})

    def test_weights(self):
        # sigma L / N = 2 pb * 1e3 * 100 fb^-1 / 1000 = 200 per row
        with self.full():
            d = records.load('S', 'jets')
        self.assertEqual(len(d['w']), 2 * self.NEV)
        np.testing.assert_array_equal(d['w'], 200.0)

    def test_quick_subsample(self):
        # every QUICK_STRIDE-th event, weights scaled so that the yield is the full one (exactly, events 0..NEV-1)
        with self.quick():
            d = records.load('S', 'jets')
            t = records.loadTT('S')
            lhe = records.loadLHE('S')
        s = records.QUICK_STRIDE
        self.assertTrue(np.all(d['event'] % s == 0))
        self.assertEqual(len(t['event']), self.NEV // s)
        self.assertAlmostEqual(d['w'].sum(), 2 * self.NEV * 200.0, places=6)
        self.assertEqual(len(lhe['lheIndex']), 7)          # LHE records are read whole

    def test_join(self):
        # every jet gets the x of its own event: y - tt_x is the jet offset 0.5 * jetIdx exactly
        with self.full():
            d = records.load('S', 'jets')
            t = records.loadTT('S')
        drop = np.arange(0, self.NEV, 7)                    # events missing from the table
        keep = ~np.isin(t['event'], drop)
        j = records.joinOnEvent(d, {k: v[keep] for k, v in t.items()}, 'tt_')
        self.assertFalse(np.any(np.isin(j['event'], drop)))
        self.assertEqual(len(j['event']), 2 * (self.NEV - len(drop)))
        np.testing.assert_allclose(j['y'] - j['tt_x'], 0.5 * j['jetIdx'], rtol=0, atol=1e-12)
        self.assertNotIn('tt_w', j)
        self.assertNotIn('tt_event', j)
        with self.assertRaises(ValueError):
            records.joinOnEvent(d, {k: v[::-1] for k, v in t.items()}, 'tt_')

    def test_quick_estimate(self):
        # the mean of the joined per-event x over jet 0: the subsample agrees with the full sample within the error of
        # their difference (nested samples: var = sigma^2 (1/n_sub - 1/n_full)), and both with the injected MU
        est = {}
        for mode, ctx in (('full', self.full), ('quick', self.quick)):
            with ctx():
                j = records.joinOnEvent(records.load('S', 'jets'), records.loadTT('S'), 'tt_')
            k = j['jetIdx'] == 0
            est[mode] = (np.average(j['tt_x'][k], weights=j['w'][k]), k.sum())
        (mF, nF), (mQ, nQ) = est['full'], est['quick']
        self.assertEqual(nQ, nF // records.QUICK_STRIDE)
        self.assertLess(abs(mQ - mF), 3 * np.sqrt(1 / nQ - 1 / nF))
        self.assertLess(abs(mQ - self.MU), 3 / np.sqrt(nQ))

    def test_pool(self):
        # weights divided by the number of parts; only the columns all parts have
        a = {'w': np.array([1.0, 1.0]), 'x': np.array([1, 2]), 'only': np.array([0, 0])}
        b = {'w': np.array([3.0]), 'x': np.array([3])}
        p = records.pool([a, b])
        self.assertEqual(set(p), {'w', 'x'})
        np.testing.assert_array_equal(p['w'], [0.5, 0.5, 1.5])
        np.testing.assert_array_equal(p['x'], [1, 2, 3])


if __name__ == '__main__':
    unittest.main()
