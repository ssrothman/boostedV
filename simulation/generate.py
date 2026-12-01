#!/usr/bin/env python3
"""Regenerates the ZX_careful production configurations (configs/) and sample manifests (production/) in dependency order.

    python3 generate.py [--what configs|manifests|all] [--check]

Configs:   ZX_test.yaml -> ZX_careful_step1 (copy) and step2, step2b -> step3 (step1 + step2b) -> step4 -> step6.
Manifests: samples_ZX_careful_step1.yaml -> step2, step2b, step3 -> step4 -> step6. Job sizes come from planning/das_cache.json
           (else dasgoclient); step 6 needs the step-4 merge registry (production/work/20261124_zxcareful-step4) and is skipped
           without it.
--check regenerates into a temporary directory from the hand-written inputs (ZX_test.yaml, samples_ZX_careful_step1.yaml) and
compares every output with the committed file; exit status 1 on a difference. Without --check the files are rewritten in place.
"""
import argparse
import difflib
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
STEP1_HEADER = ('# ZX_careful step 1: the ZX_test setup as the baseline of the ZX_careful studies (see ../../ZX_careful.md). Copy of '
                'ZX_test.yaml;\n# later steps get their own configuration.\n')


def step1(d):
    """ZX_careful_step1.yaml: ZX_test.yaml verbatim (comments kept) under a header."""
    with open(os.path.join(d, 'ZX_test.yaml')) as f:
        text = f.read()
    with open(os.path.join(d, 'ZX_careful_step1.yaml'), 'w') as f:
        f.write(STEP1_HEADER + text)


def configSteps(d):
    """[(name, action, outputs)] of the configs in directory d; an action is a callable or a script argv."""
    p = lambda n: os.path.join(d, n)
    return [
        ('step1', lambda: step1(d), ['ZX_careful_step1.yaml']),
        ('step2', ['make_step2_config.py', p('ZX_test.yaml'), p('ZX_careful_step2.yaml')],
         ['ZX_careful_step2.yaml']),
        ('step2b', ['make_step2_config.py', '--set=nominal', p('ZX_test.yaml'), p('ZX_careful_step2b.yaml')],
         ['ZX_careful_step2b.yaml']),
        ('step3', ['make_step3_config.py', '--step2b', p('ZX_careful_step2b.yaml'), p('ZX_careful_step1.yaml'),
                   p('ZX_careful_step3.yaml')], ['ZX_careful_step3.yaml']),
        ('step4', ['make_step4_config.py', p('ZX_careful_step3.yaml'), p('ZX_careful_step4.yaml')],
         ['ZX_careful_step4.yaml']),
        ('step6', ['make_step6_config.py', p('ZX_careful_step4.yaml'), p('ZX_careful_step6.yaml')],
         ['ZX_careful_step6.yaml']),
    ]


def manifestSteps(d, registry):
    steps = [
        ('step2', ['make_step2_samples.py', '--dir', d], ['samples_ZX_careful_step2.yaml']),
        ('step2b', ['make_step2_samples.py', '--nominal', '--dir', d], ['samples_ZX_careful_step2b.yaml']),
        ('step3', ['make_step3_samples.py', '--dir', d], ['samples_ZX_careful_step3.yaml']),
        ('step4', ['make_step4_samples.py', '--dir', d], ['samples_ZX_careful_step4.yaml']),
    ]
    if os.path.isdir(registry):
        steps.append(('step6', ['make_step6_samples.py', '--dir', d, '--registry', registry], ['samples_ZX_careful_step6.yaml']))
    else:
        print('manifests step6: skipped, no step-4 merge registry %s' % registry)
    return steps


KINDS = {  # kind: (script directory, hand-written inputs, steps)
    'configs': ('configs', ['ZX_test.yaml'], lambda d, root: configSteps(d)),
    'manifests': ('production', ['samples_ZX_careful_step1.yaml'],
                  lambda d, root: manifestSteps(d, os.path.join(root, 'production', 'work', '20261124_zxcareful-step4'))),
}


def run(kind, root, outDir):
    """Runs the steps of kind with outDir as the input and output directory; returns the output file names."""
    sub, _, steps = KINDS[kind]
    scripts = os.path.join(root, sub)
    outs = []
    for name, action, files in steps(outDir, root):
        if callable(action):
            action()
        else:
            subprocess.run([sys.executable, os.path.join(scripts, action[0])] + action[1:], check=True, cwd=scripts,
                           stdout=subprocess.DEVNULL)
        print('%s %s: %s' % (kind, name, ' '.join(files)))
        outs += files
    return outs


def check(kind, root):
    """Number of generated files that differ from the committed ones."""
    sub, inputs, _ = KINDS[kind]
    committed = os.path.join(root, sub)
    with tempfile.TemporaryDirectory() as tmp:
        for f in inputs:
            shutil.copy(os.path.join(committed, f), tmp)
        bad = 0
        for f in run(kind, root, tmp):
            with open(os.path.join(tmp, f)) as a, open(os.path.join(committed, f)) as b:
                new, old = a.readlines(), b.readlines()
            if new != old:
                bad += 1
                print('DIFFERS %s/%s:' % (sub, f))
                sys.stdout.writelines(list(difflib.unified_diff(old, new, 'committed', 'generated', n=1))[:20])
        return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--what', choices=['configs', 'manifests', 'all'], default='all')
    ap.add_argument('--check', action='store_true', help='compare with the committed files instead of writing them')
    ap.add_argument('--root', default=HERE, help=argparse.SUPPRESS)   # a copy of simulation/, for the tests
    a = ap.parse_args()
    kinds = ['configs', 'manifests'] if a.what == 'all' else [a.what]
    if a.check:
        bad = sum(check(k, a.root) for k in kinds)
        print('%d generated files differ' % bad if bad else 'all generated files match')
        sys.exit(1 if bad else 0)
    for k in kinds:
        run(k, a.root, os.path.join(a.root, KINDS[k][0]))


if __name__ == '__main__':
    main()
