#!/usr/bin/python3
"""PreToolUse hook (Bash): approves the commands the skills list as allowed without asking, which prefix permission
rules cannot express (e.g. "has --dryrun", "no --resubmit"). Anything it does not recognise gets no decision and goes
through the normal permission flow.

Approved, each optionally after setup segments (cd, cmsenv, crab-setup, the dev env, the LCG view) joined by `&&`, and
optionally piped into head/tail/grep:
- simulation/production: submit.py --dryrun; status.py without --resubmit; merge.py without --allow-missing,
  --recover-tag, --dir, --out;
- analysis: run.py local or with --dryrun; rescale.py; condor.py status, collect without --allow-missing, and
  study/scan/resubmit with --dryrun;
- python -m unittest inside the repository; latexmk on .tex files with the repository's latexmkrc;
- git -C <POG doc mirror> pull.
Scripts must resolve to the repository's own files.
"""
import json
import os
import re
import shlex
import sys

REPO = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SCRIPTS = {os.path.join(REPO, p): p for p in ('simulation/production/submit.py', 'simulation/production/status.py',
                                              'simulation/production/merge.py', 'analysis/run.py',
                                              'analysis/rescale.py', 'analysis/condor.py')}
LATEXMKRC = os.path.join(REPO, '.vscode', 'latexmkrc')
MIRRORS = {os.path.realpath(os.path.expanduser('~/nobackup/cms-wikis/' + m))
           for m in ('muo-wiki', 'egmdocs', 'gen_documentation', 'cms-ppd', 'cms-analysis-corrections')}

SETUP = {'eval $(scramv1 runtime -sh)': 'scram', 'eval `scramv1 runtime -sh`': 'scram',
         'source /cvmfs/cms.cern.ch/common/crab-setup.sh': 'crab',
         'source /uscms/home/srothman/nobackup/mambaforge/bin/activate dev': 'dev',
         'source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh': 'lcg'}
ENV = re.compile(r'(PYTHONDONTWRITEBYTECODE|TEX_TEST|ANALYSIS_TEST_[A-Z0-9_]+)=[\w./:-]*$')
PIPE_TO = {'head', 'tail', 'grep'}


def inside(path, root):
    return path == root or path.startswith(root + os.sep)


def has(args, flag):
    """args contain flag or an argparse abbreviation of it (allow_abbrev is on in every script)."""
    for a in args:
        name = a.split('=', 1)[0]
        if name.startswith('--') and len(name) > 2 and flag.startswith(name):
            return True
    return False


def value(args, flag):
    """Values given to flag (or an abbreviation of it)."""
    out = []
    for i, a in enumerate(args):
        name, eq, v = a.partition('=')
        if name.startswith('--') and len(name) > 2 and flag.startswith(name):
            out.append(v if eq else (args[i + 1] if i + 1 < len(args) else ''))
    return out


def scriptOk(rel, args):
    if rel == 'simulation/production/submit.py':
        return '--dryrun' in args and not has(args, '--allow-dirty')
    if rel == 'simulation/production/status.py':
        return not has(args, '--resubmit')
    if rel == 'simulation/production/merge.py':
        return not any(has(args, f) for f in ('--allow-missing', '--recover-tag', '--dir', '--out'))
    if rel == 'analysis/rescale.py':
        return True
    if rel == 'analysis/run.py':
        return '--dryrun' in args or all(v == 'local' for v in value(args, '--backend'))
    if rel == 'analysis/condor.py':
        if not args:
            return False
        sub, rest = args[0], args[1:]
        if sub == 'status':
            return True
        if sub == 'collect':
            return not has(rest, '--allow-missing')
        return sub in ('study', 'scan', 'resubmit') and '--dryrun' in rest
    return False


def commandOk(words, cwd):
    while words and ENV.match(words[0]):
        words = words[1:]
    if not words:
        return False
    cmd, args = words[0], words[1:]
    if cmd in ('python3', 'python'):
        if args[:2] == ['-m', 'unittest']:
            return inside(cwd, REPO)
        if not args or args[0].startswith('-'):
            return False
        cmd, args = args[0], args[1:]
    elif not cmd.startswith(('.', '/')) and '/' not in cmd:
        if cmd == 'latexmk':
            return latexmkOk(args, cwd)
        if cmd == 'git':
            return (len(args) == 3 and args[0] == '-C' and args[2] == 'pull'
                    and os.path.realpath(os.path.join(cwd, os.path.expanduser(args[1]))) in MIRRORS)
        return False
    rel = SCRIPTS.get(os.path.realpath(os.path.join(cwd, os.path.expanduser(cmd))))
    return rel is not None and scriptOk(rel, args)


def latexmkOk(args, cwd):
    if not inside(cwd, REPO):
        return False
    i = 0
    while i < len(args):
        a = args[i]
        if a == '-r' and i + 1 < len(args) and os.path.realpath(os.path.join(cwd, args[i + 1])) == LATEXMKRC:
            i += 2
            continue
        if not (a in ('-c', '-C', '-g') or (a.endswith('.tex') and not a.startswith('-'))):
            return False
        i += 1
    return True


def pipeOk(words):
    return bool(words) and words[0] in PIPE_TO and all(not w.startswith('-') or re.match(r'-[\w-]+$', w) for w in words)


def approved(command, cwd):
    if '\n' in command:
        return False
    for text in SETUP:
        command = command.replace(text, ' __setup__ ')
    if '$' in command or '`' in command:
        return False
    try:
        lex = shlex.shlex(command, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        tokens = list(lex)
    except ValueError:
        return False
    # split into &&-joined segments, each a pipeline
    segments, cur = [], [[]]
    for t in tokens:
        if t == '&&':
            segments.append(cur)
            cur = [[]]
        elif t == '|':
            cur.append([])
        elif t == '>&' and cur[-1][-1:] == ['2']:
            cur[-1].pop()
            cur[-1].append('__2>&__')
        elif re.fullmatch(r'[();<>&|]+', t):
            return False
        else:
            cur[-1].append(t)
    segments.append(cur)
    main = 0
    for seg in segments:
        first = [w for i, w in enumerate(seg[0]) if w != '__2>&__' and not (i and seg[0][i - 1] == '__2>&__' and w == '1')]
        if '__2>&__' in seg[0] and seg[0][seg[0].index('__2>&__') + 1:seg[0].index('__2>&__') + 2] != ['1']:
            return False
        if len(seg) > 1 and not all(pipeOk(p) for p in seg[1:]):
            return False
        if first == ['__setup__']:
            continue
        if len(first) == 2 and first[0] == 'cd':
            cwd = os.path.realpath(os.path.join(cwd, os.path.expanduser(first[1])))
            continue
        if not commandOk(first, cwd):
            return False
        main += 1
    return main >= 1


def main():
    event = json.load(sys.stdin)
    if event.get('tool_name') != 'Bash':
        return
    command = event.get('tool_input', {}).get('command', '')
    cwd = os.path.realpath(event.get('cwd') or os.getcwd())
    if command and approved(command, cwd):
        print(json.dumps({'hookSpecificOutput': {
            'hookEventName': 'PreToolUse', 'permissionDecision': 'allow',
            'permissionDecisionReason': 'allow_safe_workflow.py: listed as allowed without asking in the skills'}}))


if __name__ == '__main__':
    main()
