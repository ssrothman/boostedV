"""Tests of block_eos_fuse.py (python3 -m unittest discover -s .claude/hooks from the repository root)."""
import json
import os
import subprocess
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'block_eos_fuse.py')
F = '/eos/uscms/store/user/x.root'


def denied(tool, **inp):
    out = subprocess.run([HOOK], input=json.dumps({'tool_name': tool, 'tool_input': inp}), capture_output=True, text=True,
                         check=True).stdout
    return bool(out) and json.loads(out)['hookSpecificOutput']['permissionDecision'] == 'deny'


class Hook(unittest.TestCase):
    def test_fuse_access_is_denied(self):
        for tool, inp in (('Bash', {'command': 'ls ' + F}), ('Bash', {'command': 'cd /eos && ls'}),
                          ('Bash', {'command': 'python3 - <<EOF\nopen("%s")\nEOF' % F}),
                          ('Bash', {'command': "python3 -c \"open('%s')\"" % F}), ('Monitor', {'command': 'tail -f ' + F}),
                          ('Read', {'file_path': F}), ('Write', {'file_path': F, 'content': 'x'}),
                          ('Edit', {'file_path': F, 'old_string': 'a', 'new_string': 'b'}),
                          ('Glob', {'pattern': '/eos/uscms/**/*.root'}), ('Glob', {'pattern': '*.root', 'path': '/eos/uscms'}),
                          ('Grep', {'pattern': 'x', 'path': '/eos/uscms/store'})):
            self.assertTrue(denied(tool, **inp), (tool, inp))

    def test_xrootd_and_text_are_allowed(self):
        for tool, inp in (('Bash', {'command': 'xrdcp root://cmseos.fnal.gov//store/user/a.root .'}),
                          ('Bash', {'command': 'xrdcp root://cmseos.fnal.gov/' + F + ' .'}),
                          ('Bash', {'command': 'xrdfs root://cmseos.fnal.gov ls /store/user/srothman'}),
                          ('Bash', {'command': 'grep -n eos README.md; echo cmseos'}), ('Bash', {}),
                          ('Write', {'file_path': '/tmp/x.md', 'content': 'never use ' + F}),
                          ('Edit', {'file_path': '/tmp/x.md', 'old_string': 'a', 'new_string': 'see ' + F}),
                          ('Grep', {'pattern': '/eos/uscms', 'path': '/uscms_data/d3'}),
                          ('Read', {'file_path': '/uscms/home/srothman/nobackup/eosfile.txt'})):
            self.assertFalse(denied(tool, **inp), (tool, inp))


if __name__ == '__main__':
    unittest.main()
