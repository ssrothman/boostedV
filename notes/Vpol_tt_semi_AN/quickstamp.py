"""Stamps of local known-answer runs of the AN scripts: quick.py writes one when a script has run to the end locally,
and submit_an.py submits a script only if its stamp matches the current code.

Environment: any python3 (standard library).
"""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
STAMPS = '/uscms_data/d3/srothman/vpolgen/condor/an/.quick'
LIBRARIES = ('analysis/bvana', 'analysis/studies/vpol')


def sources(script):
    """Files whose content decides what `script` computes: the script, the make_*.py it imports (transitively), every
    other module of this directory, and the library packages."""
    todo, scripts = [os.path.basename(script)], set()
    while todo:
        s = todo.pop()
        if s in scripts:
            continue
        scripts.add(s)
        with open(os.path.join(HERE, s)) as f:
            text = f.read()
        todo += [m + '.py' for m in re.findall(r'^\s*(?:import|from)\s+(make_\w+)', text, re.M)
                 if os.path.exists(os.path.join(HERE, m + '.py'))]
    out = [os.path.join(HERE, s) for s in scripts]
    out += [os.path.join(HERE, f) for f in os.listdir(HERE) if f.endswith('.py') and not f.startswith(('make_', 'test_'))]
    for lib in LIBRARIES:
        for d, _, files in os.walk(os.path.join(REPO, lib)):
            out += [os.path.join(d, f) for f in files if f.endswith(('.py', '.yaml', '.h', '.cc'))]
    return sorted(set(out))


def codeHash(script):
    h = hashlib.sha1()
    for p in sources(script):
        h.update(os.path.relpath(p, REPO).encode())
        with open(p, 'rb') as f:
            h.update(hashlib.sha1(f.read()).digest())
    return h.hexdigest()


def stampPath(script):
    return os.path.join(STAMPS, os.path.splitext(os.path.basename(script))[0] + '.json')


def write(script, args, seconds, outputs):
    os.makedirs(STAMPS, exist_ok=True)
    with open(stampPath(script), 'w') as f:
        json.dump({'code': codeHash(script), 'args': args, 'seconds': seconds, 'outputs': outputs}, f, indent=1)


def current(script):
    """The stamp of `script` if it was written with the current code, else None."""
    try:
        with open(stampPath(script)) as f:
            stamp = json.load(f)
    except FileNotFoundError:
        return None
    return stamp if stamp['code'] == codeHash(script) else None
