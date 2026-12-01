"""LPC HTCondor and grid-proxy helpers shared by the production (simulation/production) and the analysis (analysis/condor.py).
Python 3.9 compatible: the production runs it under cmsenv."""
import re
import subprocess


def condorCommand(*args, check=True):
    """stdout of an HTCondor command; run via sh because the LPC wrappers have no shebang line."""
    return subprocess.run(['sh', '-c', '"$0" "$@"'] + list(args), check=check, capture_output=True, text=True).stdout


def parseSubmit(out):
    """{'cluster', 'schedd'} from the LPC condor_submit wrapper's output; cluster ids are unique only per schedd."""
    m = re.search(r'submitted to cluster (\d+)', out)
    s = re.search(r'Attempting to submit jobs to (\S+)', out)
    if not m or not s:
        raise RuntimeError('condor_submit output not understood:\n' + out)
    return {'cluster': int(m.group(1)), 'schedd': s.group(1)}


def condorSubmit(jdlPath):
    return parseSubmit(condorCommand('condor_submit', jdlPath))


def proxyPath(minHours=24):
    """Path of the grid proxy; exits if it has less than minHours left."""
    left = int(subprocess.run(['voms-proxy-info', '-timeleft'], capture_output=True, text=True).stdout.strip() or 0)
    if left < minHours * 3600:
        raise SystemExit('grid proxy has %.1f h left; run voms-proxy-init -voms cms -valid 192:00' % (left / 3600))
    return subprocess.run(['voms-proxy-info', '-path'], check=True, capture_output=True, text=True).stdout.strip()
