"""Cards of the vibegraph SMEFT sample of WP6: pp -> tt~ -> l+jets at the SM point of SMEFTsim topU3l_MwScheme, each
event with the matrix-element weight ratios of a list of coefficient hypotheses.

Environment: system python3. Usage:
    python3 vg_cards.py <outdir> [--vibegraph CLONE] [--banner BANNER]
Inputs: the UFO model shipped in the vibegraph clone (validation/ufo/SMEFTsim_topU3l_MwScheme_UFO, copied to
<outdir>/models with the restriction restrict_top.dat added) and the banner of a MadGraph inclusive sample (its run
card is reused; the parton densities become the LHAPDF grid of the same fit, which is what vibegraph reads). Outputs
in <outdir>: models/, proc_card.dat, run_card.dat, param_card.dat (SM point, the masses and top width of the MadGraph
samples), reweight_card.dat, couplings.txt (the --reweight-couplings argument). Then, with the vibegraph binary:
    vibegraph integrate proc_card.dat --run-card run_card.dat --param-card param_card.dat --ufo-dir models --out grid
    vibegraph generate grid/grid.bin.zst --reweight-card reweight_card.dat --reweight-couplings $(cat couplings.txt)
"""
import argparse
import os
import re
import shutil

MODEL = 'SMEFTsim_topU3l_MwScheme_UFO'
# coefficient: the largest power with which it enters the amplitude of the chain (production and two top decays)
DEGREE = {'ctWRe': 3, 'ctWIm': 3, 'cHQ3': 3, 'cbWRe': 2, 'cbWIm': 2, 'cHtbRe': 2, 'cHtbIm': 2, 'ctGRe': 1, 'ctGIm': 1}
DEGREE.update((c, 1) for c in ('cQj11', 'cQj18', 'cQj31', 'cQj38', 'ctu1', 'ctu8', 'ctd1', 'ctd8', 'cQu1', 'cQu8',
                               'cQd1', 'cQd8', 'ctj1', 'ctj8'))
PAIRS = (('ctWRe', 'ctWIm'), ('ctWRe', 'ctGRe'), ('ctWIm', 'ctGIm'), ('ctGRe', 'ctGIm'))
VALUES = (1.0, -1.0, 0.5, -0.5, 2.0, -2.0)
SM = {('mass', 6): 172.5, ('yukawa', 6): 172.5, ('mass', 24): 80.399, ('sminputs', 1): 80.399, ('decay', 6): 1.32}


def tag(v):
    return ('p' if v > 0 else 'm') + ('%g' % abs(v)).replace('.', '')


def hypotheses():
    """[(name, {coefficient: value})]: per coefficient the 2 * degree non-zero values that fix the polynomial of the
    weight ratio (degree 2 * DEGREE) with the SM point; per pair the same along the diagonal."""
    out = []
    for c, deg in DEGREE.items():
        out += [('%s_%s' % (c, tag(v)), {c: v}) for v in VALUES[:2 * deg]]
    for a, b in PAIRS:
        n = 2 * max(DEGREE[a], DEGREE[b])
        out += [('%s_%s_%s' % (a, b, tag(v)), {a: v, b: v}) for v in VALUES[:n]]
    return out


def editCard(text, coefficient, other=None):
    """An SLHA card with each SMEFT coefficient set by coefficient(name, index) and the entries of `other`
    ({(block, code): value}, 'decay' for widths) replaced."""
    out, block, k = [], '', 0
    for line in text.splitlines(True):
        m = re.match(r'\s*block\s+(\S+)', line, re.I)
        if m:
            block = m.group(1).lower()
        m = re.match(r'(\s*)(\d+)(\s+)(\S+)(\s*#\s*(\S+).*)', line, re.S)
        d = re.match(r'(\s*decay\s+)(\d+)(\s+)(\S+)(.*)', line, re.I | re.S)
        if m and block in ('smeft', 'smeftcpv'):
            line = '%s%s%s%.6e%s' % (m.group(1), m.group(2), m.group(3), coefficient(m.group(6), k), m.group(5))
            k += 1
        elif m and other and (block, int(m.group(2))) in other:
            line = '%s%s%s%.6e%s' % (m.group(1), m.group(2), m.group(3), other[(block, int(m.group(2)))], m.group(5))
        elif d and other and ('decay', int(d.group(2))) in other:
            line = '%s%s%s%.6e%s' % (d.group(1), d.group(2), d.group(3), other[('decay', int(d.group(2)))], d.group(5))
        out.append(line)
    return ''.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--vibegraph', default='/uscms_data/d3/srothman/vpolgen/tools/vibegraph')
    ap.add_argument('--banner', default='/uscms_data/d3/srothman/vpolgen/vg/pilot/banner.txt')
    a = ap.parse_args()
    model = os.path.join(a.out, 'models', MODEL)
    if not os.path.isdir(model):
        shutil.copytree(os.path.join(a.vibegraph, 'validation', 'ufo', MODEL), model)
    base = open(os.path.join(model, 'restrict_massless.dat')).read()
    # distinct non-zero values: a restriction drops a zero parameter and merges equal ones
    open(os.path.join(model, 'restrict_top.dat'), 'w').write(
        editCard(base, lambda name, k: 1e-3 * (1.37 + 0.011 * k) if name in DEGREE else 0.0))
    open(os.path.join(a.out, 'param_card.dat'), 'w').write(editCard(base, lambda name, k: 0.0, SM))

    banner = open(a.banner).read()
    run = banner[banner.index('<MGRunCard>') + len('<MGRunCard>'):banner.index('</MGRunCard>')].strip('\n') + '\n'
    run, n1 = re.subn(r'^(\s*)nn23lo1(\s*= pdlabel)', r'\1lhapdf\2', run, flags=re.M)
    run, n2 = re.subn(r'^(\s*)\d+(\s*= lhaid)', r'\g<1>247000\2', run, flags=re.M)
    if (n1, n2) != (1, 1):
        raise SystemExit('run card of %s: pdlabel nn23lo1 and lhaid not found' % a.banner)
    open(os.path.join(a.out, 'run_card.dat'), 'w').write(run)

    # no QCD/QED orders on production: C_tG and the four-quark operators carry other orders in this model
    chain = ('p p > t t~ NP<=1 SMHLOOP=0 NPprop=0, (t > w+ b NP<=1 NPprop=0, w+ > %s NP=0), '
             '(t~ > w- b~ NP<=1 NPprop=0, w- > %s NP=0)')
    open(os.path.join(a.out, 'proc_card.dat'), 'w').write('\n'.join([
        'import model %s-top' % MODEL, 'define p = g u c d s u~ c~ d~ s~', 'define wq = u c d s u~ c~ d~ s~',
        'define l+ = e+ mu+', 'define l- = e- mu-', 'define vl = ve vm', 'define vl~ = ve~ vm~',
        'generate ' + chain % ('wq wq', 'l- vl~'), 'add process ' + chain % ('l+ vl', 'wq wq'),
        'output ttsemi_smeft']) + '\n')
    lines = ['change helicity False']
    for name, values in hypotheses():
        lines += ['launch --rwgt_name=' + name] + ['set %s %g' % kv for kv in values.items()]
    open(os.path.join(a.out, 'reweight_card.dat'), 'w').write('\n'.join(lines) + '\n')
    open(os.path.join(a.out, 'couplings.txt'), 'w').write(','.join(DEGREE) + '\n')
    print('%d coefficients, %d hypotheses' % (len(DEGREE), len(hypotheses())))


if __name__ == '__main__':
    main()
