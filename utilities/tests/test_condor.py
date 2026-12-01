"""utilities.condor (python3 -m unittest discover -s utilities/tests from the repository root)."""
import subprocess
import unittest
from unittest import mock

from utilities import condor


class ParseSubmit(unittest.TestCase):
    def test_cluster_and_schedd(self):
        out = ('Querying the CMS LPC pool and trying to find an available schedd...\n\n'
               'Attempting to submit jobs to lpcschedd4.fnal.gov\n\n'
               'Submitting job(s)...\n3 job(s) submitted to cluster 4242.\n')
        self.assertEqual(condor.parseSubmit(out), {'cluster': 4242, 'schedd': 'lpcschedd4.fnal.gov'})
        with self.assertRaisesRegex(RuntimeError, 'not understood'):
            condor.parseSubmit('3 job(s) submitted to cluster 4242.\n')


class ProxyPath(unittest.TestCase):
    def run_with(self, timeleft):
        def fake(cmd, **kw):
            out = timeleft if cmd[1] == '-timeleft' else '/tmp/x509up_u1\n'
            return subprocess.CompletedProcess(cmd, 0, stdout=out)
        with mock.patch.object(condor.subprocess, 'run', side_effect=fake):
            return condor.proxyPath(minHours=24)

    def test_enough_time(self):
        self.assertEqual(self.run_with('86400\n'), '/tmp/x509up_u1')

    def test_too_little_or_none(self):
        for left in ('86399\n', ''):
            with self.assertRaisesRegex(SystemExit, 'grid proxy'):
                self.run_with(left)


if __name__ == '__main__':
    unittest.main()
