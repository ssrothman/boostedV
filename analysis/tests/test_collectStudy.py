"""condor.py collect for study work directories: per-sample sums and concatenations, read from each job's own archive."""
import io
import json
import os
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import condor  # noqa: E402
from bvana import samples  # noqa: E402


def npz(**arrays):
    b = io.BytesIO()
    np.savez(b, **arrays)
    return b.getvalue()


class CollectStudy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.work = os.path.join(self.tmp.name, 'work', 'w')
        self.prod = os.path.join(self.tmp.name, 'prod')
        for d in ('inputs', 'parts'):
            os.makedirs(os.path.join(self.work, d))
        os.makedirs(os.path.join(self.prod, 'TAG', 'S', 'merged'))
        with open(os.path.join(self.prod, 'TAG', 'S', 'merged', 'sample.json'), 'w') as f:
            json.dump({k: 1 for k in ('sample', 'tag', 'genEventCount', 'genEventSumw', 'genEventSumw2', 'eventsWritten',
                                      'missing')}, f)

    def tearDown(self):
        self.tmp.cleanup()

    def job(self, j, files):
        with open(os.path.join(self.work, 'inputs', 'job_%d.json' % j), 'w') as f:
            json.dump({'sample': 'S'}, f)
        with tarfile.open(os.path.join(self.work, 'parts', 'out_%d.tgz' % j), 'w:gz') as tar:
            for name, data in files.items():
                info = tarfile.TarInfo(name)
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))

    def collect(self, study, nJobs):
        state = {'kind': 'study', 'study': study, 'tag': 'TAG', 'nJobs': nJobs, 'clusters': []}
        with open(os.path.join(self.work, 'state.json'), 'w') as f:
            json.dump(state, f)
        out = os.path.join(self.tmp.name, 'out')
        with mock.patch.object(samples, 'WORK', self.prod):
            condor.collectStudy(self.work, state, False, out)
        return out

    def bkgJob(self, j, x, nread, withMeta=True):
        files = {'cols.npz': npz(x=np.array(x))}
        if withMeta:
            files['meta.json'] = json.dumps({'sample': 'S', 'nread': nread, 'nChannel': [nread, 0]}).encode()
        self.job(j, files)

    def test_bkg_sums_and_concatenates(self):
        self.bkgJob(0, [1.0, 2.0], 5)
        self.bkgJob(1, [3.0], 7)
        out = self.collect('bkg', 2)
        self.assertEqual(list(np.load(os.path.join(out, 'S_cols.npz'))['x']), [1.0, 2.0, 3.0])
        with open(os.path.join(out, 'S_meta.json')) as f:
            self.assertEqual(json.load(f), {'sample': 'S', 'nread': 12, 'nChannel': [12, 0]})

    def test_jet_counts_add(self):
        for j, n in ((0, 3), (1, 4)):
            self.job(j, {'cols.npz': npz(x=np.array([float(j)])), 'counts.npz': npz(**{'meta|nread': np.array([n])}),
                         'variants.json': b'{"v": 1}'})
        out = self.collect('jet', 2)
        self.assertEqual(int(np.load(os.path.join(out, 'S_counts.npz'))['meta|nread'][0]), 7)

    def test_a_job_missing_a_file_fails(self):
        self.bkgJob(0, [1.0], 5)
        self.bkgJob(1, [3.0], 7, withMeta=False)
        with self.assertRaises(KeyError):
            self.collect('bkg', 2)


if __name__ == '__main__':
    unittest.main()
