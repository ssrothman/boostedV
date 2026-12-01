"""generate.py --check on the configs (python3 -m unittest test_generate, from simulation/; needs PyYAML only)."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


class Check(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        shutil.copytree(os.path.join(HERE, 'configs'), os.path.join(self.root, 'configs'),
                        ignore=shutil.ignore_patterns('__pycache__'))

    def tearDown(self):
        self.tmp.cleanup()

    def check(self):
        return subprocess.run([sys.executable, os.path.join(HERE, 'generate.py'), '--what', 'configs', '--check', '--root', self.root],
                              capture_output=True, text=True)

    def edit(self, name, old, new):
        path = os.path.join(self.root, 'configs', name)
        with open(path) as f:
            text = f.read()
        self.assertEqual(text.count(old), 1)
        with open(path, 'w') as f:
            f.write(text.replace(old, new))

    def test_committed_configs_match(self):
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])

    def test_hand_edit_of_a_generated_config_fails(self):
        path = os.path.join(self.root, 'configs', 'ZX_careful_step4.yaml')
        with open(path, 'a') as f:
            f.write('# hand edit\n')
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertIn('DIFFERS configs/ZX_careful_step4.yaml', r.stdout)

    def test_unpropagated_source_change_fails(self):
        self.edit('ZX_test.yaml', '\nselection:\n', '\nselection:\n  # a new comment\n')
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertIn('DIFFERS configs/ZX_careful_step1.yaml', r.stdout)


if __name__ == '__main__':
    unittest.main()
