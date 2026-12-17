"""Cards of the vibegraph SMEFT samples: pp -> tt~ -> l+jets in SMEFTsim topU3l_MwScheme, each event with the
matrix-element weight ratios of a list of coefficient hypotheses. Without --production: the WP6 sample (SM point,
NNPDF2.3 LO, no systematics weights). With --production SAMPLE: the samples of the shower production
(planning/Vpol_shower_production_plan.md 4.2, PRODUCTION below): NNPDF3.1 NNLO (325300), cut_decays F,
maxjetflavor 4; the 86 hypotheses and, with use_syst, the 211 systematics weights (SYSTEMATICS) for 'boosted'
(htjmin 180) and 'resolved' (no generation cut); the dedicated samples E1-E3 at their coefficient point from a model
restricted to that coefficient (restrict_<sample>.dat), boosted, without use_syst, each with one hypothesis back to
the SM point; qqS as E2 with the qq~ initial states only (the colour-singlet cross-check sample, pilot_lhe.md). The
validation samples of the colour-flow cards (VARIANTS) are these cards with one change: qqS_qcd (QCD-only production),
qqS_sm (the SM point), qqSM_res (the SM point without generation cut), qqE1 and qqE3 (E1, E3 with the qq~ initial
states only); so are the planted defects of the LHE checks (pilot_lhe.md, "Checks so far"): <E>_np0 (no EFT diagrams),
<E>_half (the coefficient at 0.5) for E1-E3, and boosted_cutdecays_np0 (cut_decays T, no EFT diagrams). boostedSM is the
SM control of issue MG8 (planning/mg8_control.md): the boosted cards with SM diagrams only and no reweight card (an NP=0
grid would write every EFT weight as 1); boostedEW is the same with electroweak qq~ -> tt~ alone (QCD=0, qq~ initial
states), the bounding sample of the electroweak share (vibegraph_checks.md section 7). Trap: with the same run card
(dynamical_scale_choice -1) its scale is sqrt(s_hat), but the SM samples' is (mT_t + mT_tbar)/2, so its PDFs differ;
compare it with the SM samples only after a PDF reweighting to their scale.

Environment: system python3. Usage:
    python3 vg_cards.py <outdir> [--production SAMPLE] [--vibegraph CLONE] [--banner BANNER]
Inputs: the UFO model shipped in the vibegraph clone (validation/ufo/SMEFTsim_topU3l_MwScheme_UFO, copied to
<outdir>/models with the restriction restrict_top.dat added) and the banner of a MadGraph inclusive sample (its run
card is reused; the parton densities become the LHAPDF grid of the same fit, which is what vibegraph reads). Outputs
in <outdir>: models/, proc_card.dat, run_card.dat, param_card.dat (the generation point, the masses and top width of
the MadGraph samples), reweight_card.dat, couplings.txt (the --reweight-couplings argument), with --production also
systematics.txt (the --systematics argument; absent for E1-E3), notes.txt for a sample at another top width (its
in-run 'sm' weight keeps that width; submit_vg.py writes the note into the files). Then, with the vibegraph binary:
    vibegraph integrate proc_card.dat --run-card run_card.dat --param-card param_card.dat --ufo-dir models --out grid
    vibegraph generate grid/grid.bin.zst --reweight-card reweight_card.dat --reweight-exact \
        [--systematics "$(cat systematics.txt)"]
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
# 1.32 x Gamma_LO(ctWRe = 1) / Gamma_LO(SM) = 1.32 x 1.247192 / 1.477393 (vibegraph's DECAY 6 Auto at the two points)
WIDTH_CTW1 = 1.32 * 1.247192 / 1.477393
# sample: (htjmin, generation point, top width); E1-E3 are generated from a model restricted to their coefficient
PRODUCTION = {'boosted': (180.0, {}, 1.32), 'resolved': (0.0, {}, 1.32), 'E1': (180.0, {'ctGRe': 1.0}, 1.32),
              'E2': (180.0, {'cQj11': 1.0}, 1.32), 'E3': (180.0, {'ctWRe': 1.0}, WIDTH_CTW1),
              'qqS': (180.0, {'cQj11': 1.0}, 1.32)}
# the colour-singlet cross-check sample: qq~-initiated events only (no b: the proton has none, maxjetflavor 4)
INITIAL = {'qqS': ('define qq = u c d s u~ c~ d~ s~', 'qq qq')}
ORDERS = 'NP<=1 SMHLOOP=0 NPprop=0'
# validation samples of the colour-flow cards (pilot_lhe.md): sample -> (parent, changes); the parent's model
# restriction is kept, so the cards equal the parent's but for the changes
VARIANTS = {'qqS_qcd': ('qqS', {'orders': 'QED=0 NP=0 SMHLOOP=0'}),     # V1's known answer: QCD-only production
            'qqS_sm': ('qqS', {'point': {'cQj11': 0.0}}),                # V2 and the counting sets: the SM point
            'qqSM_res': ('qqS', {'point': {'cQj11': 0.0}, 'htjmin': 0.0}),
            'qqE1': ('E1', {'initial': INITIAL['qqS']}), 'qqE3': ('E3', {'initial': INITIAL['qqS']}),
            'boosted_cutdecays_np0': ('boosted', {'np0': True, 'cut_decays': True}),
            'boostedSM': ('boosted', {'np0': True, 'noreweight': True}),
            'boostedEW': ('boosted', {'np0': True, 'noreweight': True, 'initial': INITIAL['qqS'],
                                      'orders': 'QCD=0 NP=0 SMHLOOP=0 NPprop=0'})}
VARIANTS.update({'%s_np0' % e: (e, {'np0': True}) for e in ('E1', 'E2', 'E3')})
VARIANTS.update({'%s_half' % e: (e, {'point': {c: 0.5 * v for c, v in PRODUCTION[e][1].items()}})
                 for e in ('E1', 'E2', 'E3')})
SYSTEMATICS = ('--start_id=1001 --pdf=errorset,NNPDF40_nnlo_hessian_pdfas,PDF4LHC21_40_pdfas --mur=1,2,0.5 '
               '--muf=1,2,0.5 --together=muf,mur')


def tag(v):
    return ('p' if v > 0 else 'm') + ('%g' % abs(v)).replace('.', '')


def widthFactor(hypothesis):
    """(Gamma_t(SM) / Gamma_t of the dedicated sample generated at the hypothesis's point)^2: the rate of that sample
    over the nominal reweighted to the point, whose top width stays the SM one (narrow width); 1 without such a
    sample."""
    point = dict(hypotheses()).get(hypothesis)
    for _, p, width in PRODUCTION.values():
        if p == point:
            return (SM[('decay', 6)] / width) ** 2
    return 1.0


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


def setRunCard(run, key, value):
    """The run card text with the value of `key` replaced (exactly one line '<value> = key' required)."""
    run, n = re.subn(r'^(\s*)\S+(\s*= %s\b)' % key, lambda m: '%s%s%s' % (m.group(1), value, m.group(2)), run,
                     flags=re.M)
    if n != 1:
        raise SystemExit('run card: %d lines for %s' % (n, key))
    return run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--production', choices=sorted(PRODUCTION) + sorted(VARIANTS))
    ap.add_argument('--vibegraph', default='/uscms_data/d3/srothman/vpolgen/tools/vibegraph')
    ap.add_argument('--banner', default='/uscms_data/d3/srothman/vpolgen/vg/pilot/banner.txt')
    a = ap.parse_args()
    sample, change = VARIANTS.get(a.production, (a.production, {}))
    htjmin, point, width = PRODUCTION.get(sample, (None, {}, SM[('decay', 6)]))
    restriction = sample if point else 'top'
    point = change.get('point', point)
    htjmin = change.get('htjmin', htjmin)
    model = os.path.join(a.out, 'models', MODEL)
    if not os.path.isdir(model):
        shutil.copytree(os.path.join(a.vibegraph, 'validation', 'ufo', MODEL), model)
    base = open(os.path.join(model, 'restrict_massless.dat')).read()
    free = point if point else DEGREE
    # distinct non-zero values: a restriction drops a zero parameter and merges equal ones
    open(os.path.join(model, 'restrict_%s.dat' % restriction), 'w').write(
        editCard(base, lambda name, k: 1e-3 * (1.37 + 0.011 * k) if name in free else 0.0))
    open(os.path.join(a.out, 'param_card.dat'), 'w').write(
        editCard(base, lambda name, k: point.get(name, 0.0), {**SM, ('decay', 6): width}))

    banner = open(a.banner).read()
    run = banner[banner.index('<MGRunCard>') + len('<MGRunCard>'):banner.index('</MGRunCard>')].strip('\n') + '\n'
    run, n1 = re.subn(r'^(\s*)nn23lo1(\s*= pdlabel)', r'\1lhapdf\2', run, flags=re.M)
    run, n2 = re.subn(r'^(\s*)\d+(\s*= lhaid)', r'\g<1>247000\2', run, flags=re.M)
    if (n1, n2) != (1, 1):
        raise SystemExit('run card of %s: pdlabel nn23lo1 and lhaid not found' % a.banner)
    if a.production:
        # cut_decays T would apply ptj and drjj to the W quarks and bias cos theta*
        # use_syst makes vibegraph write the default systematics weights; the E samples carry none
        for key, value in (('lhaid', 325300), ('use_syst', 'False' if point else 'True'),
                           ('cut_decays', 'True' if change.get('cut_decays') else 'False'),
                           ('maxjetflavor', 4), ('htjmin', htjmin)):
            run = setRunCard(run, key, value)
        if not point:
            open(os.path.join(a.out, 'systematics.txt'), 'w').write(SYSTEMATICS + '\n')
    open(os.path.join(a.out, 'run_card.dat'), 'w').write(run)

    # no QCD/QED orders on production: C_tG and the four-quark operators carry other orders in this model
    define, initial = change.get('initial', INITIAL.get(sample, ('define p = g u c d s u~ c~ d~ s~', 'p p')))
    chain = (initial + ' > t t~ ' + change.get('orders', ORDERS) + ', (t > w+ b NP<=1 NPprop=0, w+ > %s NP=0), '
             '(t~ > w- b~ NP<=1 NPprop=0, w- > %s NP=0)')
    if change.get('np0'):
        chain = chain.replace('NP<=1', 'NP=0')
    open(os.path.join(a.out, 'proc_card.dat'), 'w').write('\n'.join([
        'import model %s-%s' % (MODEL, restriction), define,
        'define wq = u c d s u~ c~ d~ s~', 'define l+ = e+ mu+', 'define l- = e- mu-', 'define vl = ve vm',
        'define vl~ = ve~ vm~', 'generate ' + chain % ('wq wq', 'l- vl~'), 'add process ' + chain % ('l+ vl', 'wq wq'),
        'output ttsemi_smeft']) + '\n')
    lines = ['change helicity False']
    hyps = [('sm', {c: 0.0 for c in point})] if point else hypotheses()
    for name, values in hyps:
        lines += ['launch --rwgt_name=' + name] + ['set %s %g' % kv for kv in values.items()]
    if not change.get('noreweight'):
        open(os.path.join(a.out, 'reweight_card.dat'), 'w').write('\n'.join(lines) + '\n')
    open(os.path.join(a.out, 'couplings.txt'), 'w').write(','.join(free) + '\n')
    if width != SM[('decay', 6)]:
        with open(os.path.join(a.out, 'notes.txt'), 'w') as f:
            f.write("note_sm_weight the in-run weight 'sm' sets the coefficients to 0 at this sample's top width %g "
                    "GeV: the SM with that width (rate x %.5f of the nominal's SM at %g GeV), not the nominal's SM\n"
                    % (width, (SM[('decay', 6)] / width) ** 2, SM[('decay', 6)]))
    print('%d coefficients, %d hypotheses' % (len(free), len(hyps)))


if __name__ == '__main__':
    main()
