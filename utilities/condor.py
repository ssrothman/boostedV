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


# LPC nodes that failed jobs (2269) or ran them about 3x slower (the rest), 2026-12-13 to 12-16
BAD_NODES = ['cmswn2269', 'cmswn2245', 'cmswn2254', 'cmswn2235', 'cmswn2187', 'cmswn2170', 'cmswn2167', 'cmswn2231']


def requirements(exclude=None):
    """The JDL requirements line that keeps jobs off the nodes `exclude` (default BAD_NODES)."""
    nodes = BAD_NODES if exclude is None else exclude
    return 'requirements = ' + ' && '.join('(Machine != "%s.fnal.gov")' % n for n in nodes)


def jdl(executable, arguments, inputs, outputs, out, err, log, memory, cpus=1, disk=None, image=None, proxy=None,
        environment=None, remaps=None, exclude=None, queue='queue'):
    """Text of a vanilla-universe JDL: inputs and outputs are lists of file names (outputs transferred on exit, remapped
    by `remaps`, a dict name -> destination), memory in MB, disk in KB, image an apptainer image, environment a dict,
    exclude the nodes kept out (default BAD_NODES; [] for none), queue the queue statement."""
    lines = ['universe = vanilla', 'executable = %s' % executable, 'arguments = %s' % arguments]
    if image:
        lines.append('+ApptainerImage = "%s"' % image)
    lines += ['transfer_input_files = %s' % ', '.join(inputs), 'should_transfer_files = YES',
              'when_to_transfer_output = ON_EXIT']
    if outputs:
        lines.append('transfer_output_files = %s' % ', '.join(outputs))
    if remaps:
        lines.append('transfer_output_remaps = "%s"' % '; '.join('%s = %s' % kv for kv in remaps.items()))
    if proxy:
        lines.append('x509userproxy = %s' % proxy)
    if environment:
        lines.append('environment = "%s"' % ' '.join('%s=%s' % kv for kv in environment.items()))
    lines += ['request_cpus = %d' % cpus, 'request_memory = %d' % memory]
    if disk:
        lines.append('request_disk = %d' % disk)
    if exclude is None or exclude:
        lines.append(requirements(exclude))
    lines += ['output = %s' % out, 'error = %s' % err, 'log = %s' % log, queue, '']
    return '\n'.join(lines)


def writeJdl(path, **fields):
    """Writes jdl(**fields) to path; returns path."""
    with open(path, 'w') as f:
        f.write(jdl(**fields))
    return path


def proxyPath(minHours=24):
    """Path of the grid proxy; exits if it has less than minHours left."""
    left = int(subprocess.run(['voms-proxy-info', '-timeleft'], capture_output=True, text=True).stdout.strip() or 0)
    if left < minHours * 3600:
        raise SystemExit('grid proxy has %.1f h left; run voms-proxy-init -voms cms -valid 192:00' % (left / 3600))
    return subprocess.run(['voms-proxy-info', '-path'], check=True, capture_output=True, text=True).stdout.strip()
