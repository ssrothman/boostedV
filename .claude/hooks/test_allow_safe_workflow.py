"""Tests of allow_safe_workflow.py (python3 -m unittest discover -s .claude/hooks from the repository root)."""
import json
import os
import subprocess
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, 'allow_safe_workflow.py')
REPO = os.path.realpath(os.path.join(HERE, '..', '..'))
PROD = os.path.join(REPO, 'simulation', 'production')
ANA = os.path.join(REPO, 'analysis')
AN = os.path.join(REPO, 'notes', 'ZX_careful_AN')
CMSENV = 'cd /uscms_data/d3/srothman/eecdev/CMSSW_15_0_22/src && eval $(scramv1 runtime -sh) && ' \
         'source /cvmfs/cms.cern.ch/common/crab-setup.sh && cd %s && ' % PROD
DEV = 'source /uscms/home/srothman/nobackup/mambaforge/bin/activate dev && '


def allowed(command, cwd=REPO):
    out = subprocess.run([HOOK], input=json.dumps({'tool_name': 'Bash', 'tool_input': {'command': command}, 'cwd': cwd}),
                         capture_output=True, text=True, check=True).stdout
    return bool(out) and json.loads(out)['hookSpecificOutput']['permissionDecision'] == 'allow'


class Hook(unittest.TestCase):
    def test_listed_commands_are_allowed(self):
        for cmd, cwd in (
                ('./submit.py samples.yaml --tag T --dryrun', PROD),
                ('python3 simulation/production/submit.py m.yaml --tag T --dryrun --only DY', REPO),
                (CMSENV + './status.py --tag T DY', REPO),
                (CMSENV + './status.py --tag T 2>&1 | tail -n 30', REPO),
                (CMSENV + './merge.py --tag T DY --stage', REPO),
                (DEV + 'cd analysis && python3 run.py c.yaml --files A=a.root -o x.coffea', REPO),
                ('python3 run.py c.yaml --tag T --backend condor --dryrun -o x.coffea', ANA),
                ('python3 run.py c.yaml --tag T --backend=local -o x.coffea', ANA),
                ('python3 rescale.py x.coffea --tag T --lumi 1 -o y.coffea', ANA),
                ('python3 condor.py status work/x', ANA), ('python3 condor.py collect work/x', ANA),
                ('python3 condor.py study -n x --tag T --dryrun', ANA),
                ('python3 condor.py resubmit work/x --memory 4000 --dryrun', ANA),
                ('PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_samples 2>&1 | grep -v ok', ANA),
                ('cd notes/ZX_careful_AN && latexmk ZX_careful_AN.tex', REPO),
                ('latexmk -r ../../.vscode/latexmkrc ZX_careful_AN.tex', AN),
                ('git -C ~/nobackup/cms-wikis/muo-wiki pull', REPO)):
            self.assertTrue(allowed(cmd, cwd), cmd)

    def test_everything_else_gets_no_decision(self):
        for cmd, cwd in (
                ('./submit.py samples.yaml --tag T', PROD),
                ('./submit.py samples.yaml --tag T --dryrun --allow-dirty', PROD),
                ('./submit.py samples.yaml --tag T --dry', PROD),
                (CMSENV + './status.py --tag T --resubmit', REPO), (CMSENV + './status.py --tag T --resub', REPO),
                ('./merge.py --tag T DY --allow-missing', PROD), ('./merge.py --tag T DY --allow', PROD),
                ('./merge.py --tag T DY --recover-tag R', PROD), ('./merge.py --dir d --out o', PROD), ('./merge.py --dir d', PROD),
                ('python3 run.py c.yaml --tag T --backend condor -o x.coffea', ANA),
                ('python3 run.py c.yaml --tag T --back condor -o x.coffea', ANA),
                ('python3 condor.py collect work/x --allow-missing', ANA),
                ('python3 condor.py study -n x --tag T', ANA), ('python3 condor.py scan s.yaml -n x', ANA),
                ('python3 condor.py resubmit work/x', ANA), ('python3 condor.py job study j o', ANA),
                ('python3 /tmp/status.py --tag T', REPO), ('./status.py --tag T', '/tmp'),
                ('python3 -m unittest discover', '/tmp'), ('python3 -c "import os"', ANA),
                ('python3 condor.py status w && rm -rf work', ANA), ('python3 condor.py status w; rm x', ANA),
                ('python3 condor.py status w | sh', ANA), ('python3 condor.py status w > out', ANA),
                ('python3 condor.py status $(rm x)', ANA), ('python3 condor.py status `rm x`', ANA),
                ('python3 condor.py status w\nrm x', ANA), ('LD_PRELOAD=x.so python3 condor.py status w', ANA),
                ('latexmk -e "system(1)" a.tex', AN), ('latexmk -r /tmp/rc a.tex', AN), ('latexmk -pdflatex=sh a.tex', AN), ('latexmk a.tex', '/tmp'),
                ('git -C ~/nobackup/cms-wikis/muo-wiki push', REPO), ('git -C /tmp/x pull', REPO),
                ('source /cvmfs/cms.cern.ch/common/crab-setup.sh', REPO), ('cd analysis', REPO),
                ('source /cvmfs/cms.cern.ch/common/crab-setup.sh x && python3 condor.py status w', ANA)):
            self.assertFalse(allowed(cmd, cwd), cmd)


if __name__ == '__main__':
    unittest.main()
