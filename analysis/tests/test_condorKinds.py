"""Tests of the three job kinds of condor.py (dry runs): what each work directory ships, its JDL and job script, and
that the shipped scripts import in the flat job layout."""
import argparse
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

ANALYSIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ANALYSIS)
import condor  # noqa: E402
import bvana.samples  # noqa: E402


def members(workDir):
    with tarfile.open(os.path.join(workDir, 'inputs', 'analysis.tgz')) as tar:
        return {n.split('/')[0] for n in tar.getnames()}, tar.getnames()


class Kinds(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        self.work, prod = os.path.join(t, 'work'), os.path.join(t, 'production')
        merged = os.path.join(prod, 'TAG', 'S1', 'merged')
        os.makedirs(merged)
        with open(os.path.join(merged, 'sample.json'), 'w') as f:
            json.dump({'nanoFiles': ['root://x//a.root', 'root://x//b.root', 'root://x//c.root']}, f)
        self.patches = [mock.patch.object(condor, 'WORK', self.work), mock.patch.object(condor, 'proxyPath', lambda: '/proxy'),
                        mock.patch.object(bvana.samples, 'WORK', prod)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def jdl(self, d):
        with open(os.path.join(d, 'submit.jdl')) as f:
            return dict(l.split(' = ', 1) for l in f.read().splitlines() if ' = ' in l)

    def test_study(self):
        for study, scripts in (('jet', {'jetSelectionStudy.py'}), ('bkg', {'bkgRejectionStudy.py', 'jetSelectionStudy.py'})):
            d = condor.submitStudy(argparse.Namespace(name='s' + study, tag='TAG', study=study, samples=None, files_per_job=2,
                                                      memory=3000, dryrun=True))
            top, names = members(d)
            self.assertEqual(top, {'bvana', 'condor.py', 'condorBackend.py'} | scripts)
            self.assertFalse([n for n in names if '/_ext' in n or '__pycache__' in n])
            state = condor.load(d)
            self.assertEqual((state['kind'], state['nJobs']), ('study', 2))
            with open(os.path.join(d, 'inputs', 'job_1.json')) as f:
                self.assertEqual(json.load(f), {'sample': 'S1', 'files': ['root://x//c.root'], 'study': study})
            j = self.jdl(d)
            self.assertEqual((j['executable'], j['arguments'], j['transfer_output_files']),
                             (d + '/inputs/job.sh', '$(idx)', 'out_$(idx).tgz'))
            with open(os.path.join(d, 'inputs', 'queue.txt')) as f:
                self.assertEqual(f.read(), '0\n1\n')
            with open(os.path.join(d, 'inputs', 'job.sh')) as f:
                self.assertIn('python3 condor.py job study job_$1.json out_$1.tgz', f.read())

    def test_scan(self):
        scans = os.path.join(self.tmp.name, 'cfg', 'scans.yaml')
        os.makedirs(os.path.dirname(scans))
        with open(scans, 'w') as f:
            f.write('outBase: ../plots\ntables: {t: root://x//t.coffea}\n'
                    'scans: {s1: {tables: t, args: [--scan, cut], split: {signals: [VV, ZH], obs: [e2cn1]}}}\n')
        d = condor.submitScan(argparse.Namespace(scans=scans, name='sc', memory=12000, dryrun=True))
        self.assertEqual(members(d)[0], {'bvana', 'condor.py', 'condorBackend.py', 'sensitivityScan.py'})
        state = condor.load(d)
        self.assertEqual((state['kind'], state['nJobs'], state['outBase']), ('scan', 2, os.path.join(self.tmp.name, 'plots')))
        self.assertEqual(self.jdl(d)['request_memory'], '12000')

    def test_run(self):
        args = argparse.Namespace(files_per_job=1, condor_name='r', output='out.coffea', config=os.path.join(ANALYSIS, 'configs', 'zxtest.yaml'),
                                  tag=['T'], lumi=None, cpus=2, memory=2500, chunksize=1000, dryrun=True)
        fileset = {'S': {'files': {'a.root': 'Events', 'b.root': 'Events'}, 'metadata': {}}}
        d = condor.submit(fileset, args)
        top, names = members(d)
        self.assertEqual(top, {'bvana', 'run.py', 'config.yaml'})
        j = self.jdl(d)
        self.assertEqual((j['executable'], j['arguments'], j['transfer_output_files'], j['request_cpus']),
                         (d + '/inputs/condor_job.sh', '$(idx) 2 $(chunksize)', 'part_$(idx).coffea', '2'))
        with open(os.path.join(d, 'submit.jdl')) as f:
            self.assertIn('queue idx, chunksize from %s/inputs/queue.txt' % d, f.read())
        with open(os.path.join(d, 'inputs', 'queue.txt')) as f:
            self.assertEqual(f.read(), '0 1000\n1 1000\n')
        self.assertTrue(os.access(os.path.join(d, 'inputs', 'condor_job.sh'), os.X_OK))

    def test_shipped_scripts_import_in_the_job_layout(self):
        d = condor.submitStudy(argparse.Namespace(name='lay', tag='TAG', study='bkg', samples=None, files_per_job=5, memory=3000, dryrun=True))
        sandbox = os.path.join(self.tmp.name, 'sandbox')
        os.makedirs(sandbox)
        with tarfile.open(os.path.join(d, 'inputs', 'analysis.tgz')) as tar:
            tar.extractall(sandbox, filter='data')
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        for argv in (['condor.py', '--help'], ['bkgRejectionStudy.py', '--help'], ['jetSelectionStudy.py', '--list-variants']):
            r = subprocess.run([sys.executable] + argv, cwd=sandbox, capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, (argv, r.stderr[-500:]))


if __name__ == '__main__':
    unittest.main()
