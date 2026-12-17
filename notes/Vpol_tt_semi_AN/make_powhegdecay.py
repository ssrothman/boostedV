"""The top decays that Powheg hvq (POWHEG-BOX-V2 r3987, the CMS 13.6 TeV TTtoLNu2Q gridpack) generates itself, from the
kept text reports of the study planning/shower_production/powheg_decay_cause.md (appendix "Generation of the top
decays", subsection on Powheg hvq): the violations of the hit-and-miss bound of ttdec.f, the W helicity offsets against
LO at bound 8 (instrumented build), bound 64 and without bound (bound-64 events reweighted with 16 extra trials per
production), the three-channel prototype, the CMS binary (9.5M events, bound 8) and Powheg+MadSpin (4.07M events);
prodcomp.txt of prodcomp.py, the on-shell exact-LO D difference after reweighting the productions; the
tt spin correlation D against MadSpin decays of the same production, the
validations of the rebuild (reproduction of the CMS binary, emulation in both directions, the planted bound 2), the
decayed matrix element against MG5_aMC, the on-shell D against exact LO on each sample's own events, the line shapes,
the cost of the decay step and of the overshoot weights; LO fractions at the gridpack masses (bvana.ttspin).

Known-answer check (rule 3 of the note's evidence rules), asserted in the analysis step: the parser must reproduce from
the same reports three numbers already recorded in powheg_decay_cause.md and the journal of 2026-12-11
(Vpol_tt_semi_JOURNAL.md, "Powheg hvq own decays: cause"): rho_wrong - LO without the bound +0.00026 +- 0.00045
(rep_h64_einf_vs_cms_own.txt), the planted bound 2 against bound 64 +0.0095 +- 0.0008 at 11.9 sigma
(rep_p2_raw_vs_h64_raw.txt), and the matrix-element ratio 8.2576e7 (mecheck.txt); and from every other parser the
numbers of powheg_decay_cause.md (lines in knownAnswer): the D differences of the validation table (E rows, dD), the
hgen closure of dlocomb with its defects and file scatter, the rat > 8 share and clipped weight (violations), the CPU
and trials per event (timing) and the overshoot weights (optw), each to the recorded digits. Every parser also checks
that it found all the fields it is expected to fill (complete).

Two steps:
    python3 make_powhegdecay.py --compute    analysis: parses the reports into result_powhegdecay.json (seconds)
    python3 make_powhegdecay.py              report: numbers and tables from the result (seconds)
Environment: any python3 with numpy (mambaforge dev or the coffea container; PYTHONPATH=<repo>/analysis:<repo>/analysis/
studies/vpol:<this directory>).
Inputs: analysis: the reports in INPUTS (env VPOL_POWHEG_DECAY, else the durable copies in
vpolinputs/powheg_decay/ana/, MANIFEST.md there): rep_*.txt (diagcause.py: per W, measured - LO of rho_00, rho_wrong,
2<cos> with per-event errors, and per event D = -3<cos phi>, C_kk, each with the difference to a second sample;
rep_cms_own_vs_madspin.txt and rep_madspin.txt were written by `diagcause.py report` from the kept sums cms_own.npz and
madspin.npz, see MANIFEST.md; rep_madspin.txt pools the sums of the pilot's two subsamples with per-event errors, while
powheg_madspin_pilot.md:682-684 combines the subsamples with errors from the scatter of 82 samples, so its rho_wrong
reproduces in value and to one unit of the last digit in its error (checked), and its rho_00 and 2<cos> differ by
0.00003, a tenth of their errors (not checked),
dlo_{hgen,ms,nom}.txt (dlocomb.py), mecheck.txt, lhecheck.txt, optw.txt, timing.txt, violations_l8.txt; report:
result_powhegdecay.json (anResults.readResult).
Outputs: report: numbers_powhegdecay.tex (prefix pwd), powhegdecay_table_rho.tex, powhegdecay_table_valid.tex,
powhegdecay_table_shape.tex.
"""
import argparse
import hashlib
import os
import re

import anNumbers
import anResults
from bvana import ttspin

INPUTS = os.environ.get('VPOL_POWHEG_DECAY', '/uscms_data/d3/srothman/vpolgen/vpolinputs/powheg_decay/ana')
REPORTS = ['rep_h64_raw_vs_cms_own.txt', 'rep_h64_einf_vs_cms_own.txt', 'rep_h64_e8_vs_cms_own.txt',
           'rep_h64_raw_vs_madspin.txt', 'rep_h64_einf_vs_madspin.txt', 'rep_l8_e64_vs_h64_raw.txt', 'rep_l8x.txt',
           'rep_p2_raw_vs_h64_raw.txt', 'rep_p2_e64_vs_h64_raw.txt', 'rep_mx64.txt', 'rep_mx64_vs_h64_einf.txt',
           'rep_mx64_vs_madspin.txt', 'rep_cms_own_vs_madspin.txt', 'rep_madspin.txt']
OTHER = ['dlo_hgen.txt', 'dlo_ms.txt', 'dlo_nom.txt', 'mecheck.txt', 'lhecheck.txt', 'optw.txt', 'timing.txt',
         'violations_l8.txt', 'prodcomp.txt']
GRIDPACK = (172.5, 80.4, 5.06)      # m_t, m_W, m_b of the gridpack's powheg.input (powheg_pilot.md, settings)

NUM = r'[+-]?(?:[\d.]+(?:e[+-]?\d+)?|nan)'
V = r'(%s)\+-(%s)' % (NUM, NUM)
P = r'\((%s)\)' % NUM
W_ROW = re.compile(r'^\s+(.+?)\s+nW\s+(\d+)\s+wfrac\s+([\d.]+)\s+%s\s+%s\s+%s(?:\s+\|\s+diff\s+%s%s\s+%s%s\s+%s%s)?\s*$'
                   % ((V,) * 3 + (V, P) * 3))
E_ROW = re.compile(r'^\s+(.+?)\s+n\s+(\d+)\s+wfrac\s+([\d.]+)\s+D\s+%s\s+C_kk\s+%s(?:\s+\|\s+dD\s+%s%s\s+dC\s+%s%s)?'
                   r'\s*$' % (V, V, V, P, V, P))
HEAD = re.compile(r'^== (\S+?): (\d+) events, sum w (\S+) \(unweighted (\S+)\)(?:; minus (\S+))?')
W_KEYS = ('rho00', 'wrong', 'twocos')


# ---------------------------------------------------------------- analysis step

def sample(path):
    """Sample name of a diagcause.py input path (h64_einf for .../h64_einf.npz)."""
    return os.path.basename(path)[:-len('.npz')]


def parseReport(text):
    """Blocks of a diagcause.py report: [{'a', 'b' (sample names; b None without a comparison), 'events', 'W': {category:
    {'nW', 'wfrac', <W_KEYS>: (value, error), 'diff': {<W_KEYS>: (value, error, pull)}}}, 'E': {category: {'n', 'wfrac',
    'D', 'Ckk': (value, error), 'dD', 'dC': (value, error, pull)}}}]; a repeated category keeps its first row."""
    blocks = []
    for line in text.splitlines():
        h = HEAD.match(line)
        if h:
            blocks.append({'a': sample(h.group(1)), 'b': sample(h.group(5)) if h.group(5) else None,
                           'events': int(h.group(2)), 'W': {}, 'E': {}})
            continue
        m = W_ROW.match(line)
        if m:
            g = m.groups()
            row = {'nW': int(g[1]), 'wfrac': float(g[2])}
            for i, k in enumerate(W_KEYS):
                row[k] = (float(g[3 + 2 * i]), float(g[4 + 2 * i]))
            if g[9] is not None:
                row['diff'] = {k: (float(g[9 + 3 * i]), float(g[10 + 3 * i]), float(g[11 + 3 * i]))
                               for i, k in enumerate(W_KEYS)}
            blocks[-1]['W'].setdefault(g[0], row)
            continue
        m = E_ROW.match(line)
        if m:
            g = m.groups()
            row = {'n': int(g[1]), 'wfrac': float(g[2]), 'D': (float(g[3]), float(g[4])),
                   'Ckk': (float(g[5]), float(g[6]))}
            if g[7] is not None:
                row['dD'] = (float(g[7]), float(g[8]), float(g[9]))
                row['dC'] = (float(g[10]), float(g[11]), float(g[12]))
            blocks[-1]['E'].setdefault(g[0], row)
            continue
        if line.strip() and not line.startswith('--'):
            raise ValueError('unparsed report line: %r' % line)
    return blocks


def parseDlo(text):
    """dlo_<sample>.txt (dlocomb.py): the 'all' row and every category row (n, D_meas, D_pred, its MC error, D_meas -
    D_pred with error and pull), the planted defects, the file scatter and the production difference to the other
    sample."""
    out = {'rows': {}, 'defects': {}, 'productions': {}}
    num = r'([+-]?[\d.]+)'
    for line in text.splitlines():
        m = re.match(r'^\s*(.+?)\s+n\s+(\d+)\s+D_meas ' + num + r'\s+D_pred ' + num + r' \(\+- ([\d.]+)\)\s+D_meas - '
                     r'D_pred ' + num + r' \+- ([\d.]+)\s+\(' + num + r' sigma\)', line)
        if m:
            g = m.groups()
            row = dict(n=int(g[1]), Dmeas=float(g[2]), Dpred=float(g[3]), DpredErr=float(g[4]), diff=float(g[5]),
                       diffErr=float(g[6]), pull=float(g[7]))
            if g[0].startswith('defect'):
                out['defects'][g[0].split()[1]] = row
            elif g[0] != 'same events, no defect':
                out['rows'].setdefault(g[0], row)
            continue
        m = re.match(r'^== (\w+): (\d+) files?, (\d+) on-shell events, (\d+) in an MG channel', line)
        if m:
            out.update(sample=m.group(1), files=int(m.group(2)), onShell=int(m.group(3)), inChannel=int(m.group(4)))
            continue
        m = re.match(r'^\s*file scatter of D_meas - D_pred: chi2 ([\d.]+) for (\d+) dof', line)
        if m:
            out['scatter'] = (float(m.group(1)), int(m.group(2)))
            continue
        m = re.match(r'^(all|gg)\s+D_pred ' + num + r' \+- ([\d.]+);\s+D_meas ' + num + r' \+- ([\d.]+)', line)
        if m:
            out['productions'][m.group(1)] = dict(Dpred=(float(m.group(2)), float(m.group(3))),
                                                  Dmeas=(float(m.group(4)), float(m.group(5))))
    return out


def parseMecheck(text):
    """mecheck.txt: per channel and planted defect the evaluations, the median ratio R and the rms and maximum of
    |R/median - 1|."""
    out = []
    for line in text.splitlines():
        m = re.match(r'^(P\d+)\s+(\w+) nup (\d) defect (\w+):\s+(\d+) evaluations,\s+(\d+) productions; median R (\S+); '
                     r'\|R/median - 1\|: rms (\S+) max (\S+); within-production max/min - 1: median (\S+) max (\S+)$',
                     line)
        if m:
            g = m.groups()
            out.append(dict(proc=g[0], channel=g[1], defect=None if g[3] == 'None' else g[3], evaluations=int(g[4]),
                            productions=int(g[5]), median=float(g[6]), rms=float(g[7]), max=float(g[8]),
                            withinMax=float(g[10])))
    return out


def parseLhecheck(text):
    """lhecheck.txt: per sample the events, the per-top shares within 1, 3, 15 and 30 GeV of the pole (and of a
    Breit-Wigner), the shares beyond 15 GeV below and above, and the event shares (a top > 15 GeV off, m_tt < 340 GeV,
    radiation in decay)."""
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r'^== (\w+): (\d+) events', line)
        if m:
            cur = out[m.group(1)] = {'events': int(m.group(2))}
            continue
        m = re.match(r'^\s+per top: P\(.*\) = ([\d. ]+);\s+Breit-Wigner .*: ([\d. ]+)$', line)
        if m:
            cur['within'] = [float(x) for x in m.group(1).split()]
            cur['withinBW'] = [float(x) for x in m.group(2).split()]
            continue
        m = re.match(r'^\s+below / above the pole beyond 15 GeV \(per top\): ([\d.]+) / ([\d.]+)', line)
        if m:
            cur['below'], cur['above'] = float(m.group(1)), float(m.group(2))
            continue
        m = re.match(r'^\s+events: a top > 15 GeV off ([\d.]+) \+- ([\d.]+), > 30 GeV ([\d.]+) \+- ([\d.]+), m_tt < 340 '
                     r'GeV ([\d.]+) \+- ([\d.]+), radiation in decay ([\d.]+) \+- ([\d.]+)', line)
        if m:
            g = [float(x) for x in m.groups()]
            cur.update(off15=g[0:2], off30=g[2:4], mttLow=g[4:6], radDecay=g[6:8])
    return out


def parseOptw(text):
    """optw.txt: per bound the rat/b weights of the overshoots: <w>, the share weighted, q99.9, max, N_eff/N."""
    out, b = {}, None
    for line in text.splitlines():
        m = re.match(r'^bound (\d+),', line)
        if m:
            b = m.group(1)
            continue
        m = re.match(r'^rat/b\s+N (\d+)\s+<w> (\S+)\s+P\(w != 1\) (\S+)\s+q50/90/99/99.9/99.99 (\S+) (\S+) (\S+) (\S+) (\S+)'
                     r'\s+max (\S+)\s+N_eff/N (\S+)', line)
        if m and b:
            g = m.groups()
            out[b] = dict(n=int(g[0]), meanW=float(g[1]), weighted=float(g[2]), q999=float(g[6]), q9999=float(g[7]),
                          max=float(g[8]), neff=float(g[9]))
    return out


def parseTiming(text):
    """timing.txt: per run (undecayed, b<bound>) CPU seconds, vetoed trials and events."""
    out = {}
    for line in text.splitlines():
        m = re.match(r'^(\w+) cpu_s (\S+) vetoed (\S+) events (\d+)', line)
        if m:
            out[m.group(1)] = dict(cpu=float(m.group(2)), vetoed=float(m.group(3)), events=int(m.group(4)))
    return out


def parseProdcomp(text):
    """prodcomp.txt (prodcomp.py): the exact-LO D difference of the on-shell productions of A minus B, raw and with B
    reweighted to A in channel x m_tt x pT(tt) x extra-parton energy (value, error)."""
    m = re.search(r'-- D_pred A - B: raw ([+-][\d.]+); B reweighted to A in [^:]*: ([+-][\d.]+) \+- ([\d.]+)', text)
    if m is None:
        raise ValueError('prodcomp.txt: no D_pred line')
    return {'raw': float(m.group(1)), 'reweighted': (float(m.group(2)), float(m.group(3)))}


def parseViolations(text):
    """violations_l8.txt: the share of events with rat above the bound and the clipped weight fraction, overall and per
    category."""
    out = {'categories': {}}
    for line in text.splitlines():
        m = re.match(r'^bound (\d+), (\d+) events: rat > bound in (\S+) of events, clipped weight fraction (\S+)', line)
        if m:
            out.update(bound=int(m.group(1)), events=int(m.group(2)), rate=float(m.group(3)), clipped=float(m.group(4)))
            continue
        m = re.match(r'^\s+(.+?)\s+frac (\S+)\s+rat > bound (\S+)\s+clipped weight fraction (\S+)', line)
        if m:
            out['categories'][m.group(1)] = dict(frac=float(m.group(2)), rate=float(m.group(3)),
                                                 clipped=float(m.group(4)))
    return out


def near(got, want, digits):
    """got equals the recorded want to one unit of its last digit (digits after the decimal point)."""
    return abs(got - want) <= 10 ** -digits * 1.0001


def complete(R):
    """Every parser found all the fields it is expected to fill (a changed line format must not drop a value)."""
    need = {'lhecheck': ('within', 'withinBW', 'below', 'above', 'off15', 'off30', 'mttLow', 'radDecay')}
    for smp, d in R['lhecheck'].items():
        if set(need['lhecheck']) - set(d):
            raise ValueError('lhecheck %s: missing %s' % (smp, set(need['lhecheck']) - set(d)))
    for smp, d in R['dlo'].items():
        if 'all' not in d['rows'] or 'sample' not in d or (d['files'] > 1 and 'scatter' not in d):
            raise ValueError('dlo %s: incomplete' % smp)
    if set(R['optw']) != {'8', '64'} or set(R['timing']) != {'undec', 'b2', 'b8', 'b64', 'b512'}:
        raise ValueError('optw or timing: runs %s, %s' % (sorted(R['optw']), sorted(R['timing'])))
    if not {'rate', 'clipped'} <= set(R['violations']) or not R['violations']['categories']:
        raise ValueError('violations: incomplete')


def knownAnswer(R):
    """The reproduction of numbers recorded in powheg_decay_cause.md from the same reports (docstring)."""
    complete(R)
    rep = lambda name, a: next(b for b in R['reports'][name] if b['a'] == a)
    dD = lambda name, a, cat: rep(name, a)['E'][cat]['dD']
    hgen = R['dlo']['hgen']
    cpu = lambda run: 1e3 * R['timing'][run]['cpu'] / R['timing'][run]['events']
    trials = lambda run: (R['timing'][run]['vetoed'] + R['timing'][run]['events']) / R['timing'][run]['events']
    # (what, parsed, recorded, decimals): powheg_decay_cause.md line
    more = [('D, all 3M bound-8 against CMS (:187)', dD('rep_l8x.txt', 'l8all_raw', 'all')[:2], (0.0003, 0.0011), 4),
            ('D on shell, idem (:187)', dD('rep_l8x.txt', 'l8all_raw', 'on shell')[:2], (-0.0008, 0.0017), 4),
            ('D, H64 -> 8 against CMS (:188)', dD('rep_h64_e8_vs_cms_own.txt', 'h64_e8', 'all')[:2], (0.0022, 0.0014), 4),
            ('D on shell, idem (:188)', dD('rep_h64_e8_vs_cms_own.txt', 'h64_e8', 'on shell')[:2], (0.0019, 0.0020), 4),
            ('D on shell, planted P2 (:190)', dD('rep_p2_raw_vs_h64_raw.txt', 'p2_raw', 'on shell')[:2], (0.0163, 0.0044),
             4),
            ('D, recovery P2 -> 64 (:191)', dD('rep_p2_e64_vs_h64_raw.txt', 'p2_e64', 'all')[:2], (-0.0021, 0.0038), 4),
            ('CMS binary rho_wrong - LO, all (:224)', rep('rep_cms_own_vs_madspin.txt', 'cms_own')['W']['all']['wrong'],
             (0.00244, 0.00015), 5),
            ('D, CMS binary - MadSpin, all / on shell / not both within 15 GeV (:243-246)',
             tuple(dD('rep_cms_own_vs_madspin.txt', 'cms_own', c)[i] for c in ('all', 'on shell', 'not both within 15 GeV')
                   for i in (0, 1)), (0.0111, 0.0010, 0.0067, 0.0015, 0.0605, 0.0064), 4),
            ('D, bound 64 - MadSpin, not both within 15 GeV (:246)',
             dD('rep_h64_raw_vs_madspin.txt', 'h64_raw', 'not both within 15 GeV')[:2], (0.0919, 0.0074), 4),
            ('Powheg+MadSpin rho_wrong - LO (powheg_madspin_pilot.md:682)',
             rep('rep_madspin.txt', 'madspin')['W']['all']['wrong'][:2], (-0.00024, 0.00022), 5),
            ('hgen D_meas (:433)', (hgen['rows']['all']['Dmeas'],), (-0.2297,), 4),
            ('on-shell D_pred, MadSpin reweighted to hvq (:449)', R['prodcomp']['reweighted'], (0.0046, 0.0015), 4),
            ('hgen D_meas - D_pred (:433)', (hgen['rows']['all']['diff'], hgen['rows']['all']['diffErr']), (0.0011, 0.0012),
             4),
            ('hgen defects, sigma (:436-437)', tuple(abs(hgen['defects'][k]['pull']) for k in ('enswap', 'flat')),
             (38, 43), 0),
            ('hgen file scatter chi2, dof (:441)', tuple(hgen['scatter']), (8.9, 19), 1),
            ('rat > 8 share, clipped weight, % (:144)', (100 * R['violations']['rate'], 100 * R['violations']['clipped']),
             (1.26, 7.6), 1),
            ('CPU per event, ms (:481)', (cpu('undec'), cpu('b8'), cpu('b64')), (0.40, 0.76, 2.93), 2),
            ('trials per event (:482)', (trials('b8'), trials('b64')), (7.57, 60.1), 1),
            ('trials per event, bound 512 (:482)', (trials('b512'),), (473,), 0),
            ('optw N_eff/N (:499-500)', (R['optw']['8']['neff'], R['optw']['64']['neff']), (0.092, 0.40), 2),
            ('optw <w> (:499-500)', (R['optw']['8']['meanW'], R['optw']['64']['meanW']), (1.079, 1.046), 3),
            ('optw max (:499-500)', (R['optw']['8']['max'], R['optw']['64']['max']), (1897, 525), 0),
            ('top within 1/3/15 GeV, bound 64 (:595)', tuple(R['lhecheck']['proto64']['within'][:3]), (0.610, 0.833, 0.944),
             3),
            ('top within 1/3/15 GeV, CMS (:595)', tuple(R['lhecheck']['orig8_cms']['within'][:3]), (0.625, 0.856, 0.969), 3),
            ('top within 1/3/15 GeV, Breit-Wigner (:595)', tuple(R['lhecheck']['madspin']['withinBW'][:3]),
             (0.631, 0.863, 0.972), 3),
            ('top > 15 GeV below / above, % (:596)',
             tuple(100 * R['lhecheck'][s][k] for s in ('proto64', 'b512', 'orig8_cms', 'madspin') for k in ('below', 'above')),
             (4.6, 1.0, 3.8, 1.0, 2.1, 0.9, 0.35, 0.69), 1),
            ('events with a top > 15 GeV off, % (:597)',
             tuple(100 * R['lhecheck'][s]['off15'][0] for s in ('proto64', 'b512', 'orig8_cms', 'madspin')),
             (11.0, 9.5, 6.1, 2.1), 1),
            ('events with m_tt < 340 GeV, % (:598)',
             tuple(100 * R['lhecheck'][s]['mttLow'][0] for s in ('proto64', 'b512', 'orig8_cms', 'madspin')),
             (1.12, 0.95, 0.53, 0.01), 2)]
    for what, got, want, digits in more:
        if not all(near(g, w, digits) for g, w in zip(got, want)):
            raise ValueError('known-answer check failed: %s parsed as %s, recorded %s' % (what, got, want))
    einf = R['reports']['rep_h64_einf_vs_cms_own.txt'][0]['W']['all']['wrong']
    plant = R['reports']['rep_p2_raw_vs_h64_raw.txt'][0]['W']['all']['diff']['wrong']
    ratio = [r['median'] for r in R['mecheck'] if r['defect'] is None]
    checks = [('rho_wrong - LO without bound', einf, (0.00026, 0.00045)),
              ('planted bound 2 - bound 64', (round(plant[0], 4), round(plant[1], 4), plant[2]), (0.0095, 0.0008, 11.9)),
              ('matrix-element ratio (1e7)', (round(min(ratio) / 1e7, 4), round(max(ratio) / 1e7, 4)), (8.2576, 8.2576))]
    for what, got, want in checks:
        if tuple(got) != want:
            raise ValueError('known-answer check failed: %s parsed as %s, recorded %s' % (what, got, want))
    return [c[0] for c in checks] + [m[0] for m in more]


def compute():
    R, files = {'reports': {}}, []
    for name in REPORTS + OTHER:
        path = os.path.join(INPUTS, name)
        with open(path, 'rb') as f:
            raw = f.read()
        files.append({'path': path, 'size': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
        text = raw.decode()
        if name in REPORTS:
            R['reports'][name] = parseReport(text)
        elif name.startswith('dlo_'):
            R.setdefault('dlo', {})[name[4:-4]] = parseDlo(text)
        else:
            key = name[:-4].split('_')[0]
            R[key] = {'mecheck': parseMecheck, 'lhecheck': parseLhecheck, 'optw': parseOptw, 'timing': parseTiming,
                      'violations': parseViolations, 'prodcomp': parseProdcomp}[key](text)
    R['knownAnswer'] = knownAnswer(R)
    R['meta'] = {'script': os.path.basename(__file__), 'samples': files, 'quickStride': 1}
    print(anResults.writeResult('powhegdecay', R))


# ---------------------------------------------------------------- report step

def pm(v, nd=5):
    return '%+.*f \\pm %.*f' % (nd, v[0], nd, v[1])


def block(R, report, a=None):
    blocks = R['reports'][report]
    return blocks[0] if a is None else next(b for b in blocks if b['a'] == a)


def report():
    R = anResults.readResult('powhegdecay')
    N = {}
    put = lambda k, v: N.__setitem__('pwd' + k, v)  # noqa: E731

    # LO at the gridpack masses
    lo = ttspin.wHelicityFractions(*GRIDPACK)
    put('LOFplus', '%.5f' % lo[0])
    put('LOFzero', '%.4f' % lo[1])

    # the bound and where it fails
    v = R['violations']
    put('ViolEvents', '%.2f' % (100 * v['rate']))
    put('ViolClipped', '%.2f' % (100 * v['clipped']))
    put('ViolSample', '{:,}'.format(int(v['events'])).replace(',', '\\,'))
    far = v['categories']['further top |dm| [30,1e+09) GeV']
    near = v['categories']['further top |dm| [0,2) GeV']
    put('ViolFarShare', '%.1f' % (100 * far['frac']))
    put('ViolFarRate', '%.0f' % (100 * far['rate']))
    put('ViolFarClipped', '%.0f' % (100 * far['clipped']))
    put('ViolNearShare', '%.0f' % (100 * near['frac']))
    put('ViolNearRate', '%.3f' % (100 * near['rate']))

    # cost of the decay step and of the overshoot weights
    t = R['timing']
    for run, key in (('undec', 'Undec'), ('b8', 'Eight'), ('b64', 'SixtyFour'), ('b512', 'FiveTwelve')):
        put('Cpu' + key, '%.2f' % (1e3 * t[run]['cpu'] / t[run]['events']))
        if run != 'undec':
            put('Trials' + key, '%.1f' % (1 + t[run]['vetoed'] / t[run]['events']))
    for b, key in (('8', 'Eight'), ('64', 'SixtyFour')):
        o = R['optw'][b]
        put('OptwNeff' + key, '%.2f' % o['neff'])
        put('OptwMeanW' + key, '%.3f' % o['meanW'])
        put('OptwMax' + key, '%.0f' % o['max'])
        put('OptwWeighted' + key, '%.2f' % (100 * o['weighted']))

    # W helicity offsets against LO
    cms = block(R, 'rep_cms_own_vs_madspin.txt')
    h64 = block(R, 'rep_h64_raw_vs_cms_own.txt')
    einf = block(R, 'rep_h64_einf_vs_cms_own.txt')
    mx = block(R, 'rep_mx64.txt')
    cols = (('Eight', cms), ('SixtyFour', h64), ('Inf', einf), ('Proto', mx))
    cats = (('all', 'All', 'all $W$ bosons'), ('own on, partner on', 'OnOn', 'own $t$, $W$ on shell, partner $t$ on shell'),
            ('own on, partner > 15 GeV off', 'OnFar', 'own on shell, partner $t$ $>15$~GeV off'),
            ('own > 15 GeV off', 'Far', 'own $t$ $>15$~GeV off'),
            ('both tops within 15 GeV', 'Both', 'both $t$ within 15~GeV'))
    rows = []
    for cat, ckey, label in cats:
        cells = []
        for key, b in cols:
            x = b['W'][cat]['wrong']
            cells.append('$%s$' % pm(x, 4 if abs(x[0]) > 0.01 or x[1] > 0.002 else 5))
            put('Wrong%s%s' % (key, ckey), pm(x, 5))
        rows.append('%s & %s \\\\' % (label, ' & '.join(cells)))
    cells = []
    for key, b in cols:
        x = b['W']['all']['rho00']
        cells.append('$%s$' % pm(x))
        put('RhoZero%sAll' % key, pm(x))
    rows.append('$\\rho_{00}-\\mathrm{LO}$, all $W$ bosons & %s \\\\' % ' & '.join(cells))
    rows.append('\\midrule')
    for key, b in cols:
        put('Events' + key, thousands(b['events']))
    put('OnOnShare', '%.0f' % (100 * h64['W']['own on, partner on']['nW'] / h64['W']['all']['nW']))
    put('OnFarShare', '%.1f' % (100 * h64['W']['own on, partner > 15 GeV off']['nW'] / h64['W']['all']['nW']))
    # D against MadSpin decays of the same production
    ms = {'Eight': cms, 'SixtyFour': block(R, 'rep_h64_raw_vs_madspin.txt'),
          'Inf': block(R, 'rep_h64_einf_vs_madspin.txt'), 'Proto': block(R, 'rep_mx64_vs_madspin.txt')}
    for cat, ckey, label in (('all', 'All', '$D$ minus MadSpin, all events'),
                             ('on shell', 'On', '$D$ minus MadSpin, $t$ and $W$ on shell'),
                             ('not on shell', 'Off', '$D$ minus MadSpin, not on shell'),
                             ('not both within 15 GeV', 'Far', '$D$ minus MadSpin, a $t$ $>15$~GeV off')):
        cells = []
        for key in ('Eight', 'SixtyFour', 'Inf', 'Proto'):
            x = ms[key]['E'][cat]['dD']
            cells.append('$%s$' % pm(x, 4))
            put('DvsMS%s%s' % (key, ckey), pm(x, 4))
        rows.append('%s & %s \\\\' % (label, ' & '.join(cells)))
    for cat, ckey in (('all', 'All'), ('on shell', 'On'), ('not on shell', 'Off')):
        put('DFrac%s' % ckey, '%.0f' % (100 * cms['E'][cat]['wfrac']))
    # the CMS binary and Powheg+MadSpin themselves
    msb = block(R, 'rep_madspin.txt')
    put('CmsD', pm(cms['E']['all']['D'], 4))
    put('MSD', pm(msb['E']['all']['D'], 4))
    put('MSEvents', thousands(msb['events']))
    for k, mk in (('wrong', 'Wrong'), ('rho00', 'RhoZero'), ('twocos', 'TwoCos')):
        put('MS%s' % mk, pm(msb['W']['all'][k]))
        put('CmsVsMS%s' % mk, pm(cms['W']['all']['diff'][k]))
    put('CmsVsMSWrongPull', '%+.1f' % cms['W']['all']['diff']['wrong'][2])
    anNumbers.writeTable('powhegdecay_table_rho.tex', 'lcccc',
                         'Category & bound 8 (CMS) & bound 64 & no bound & three channels, bound 64 \\\\',
                         ['$\\rho_\\mathrm{wrong}-\\mathrm{LO}$: & & & & \\\\'] + rows, __file__)

    # validations
    def diff(rep, cat, k, a=None, kind='W'):
        b = block(R, rep, a)
        return b[kind][cat]['diff'][k] if kind == 'W' else b[kind][cat][k]
    V = [('Instrumented bound 8 against the CMS binary', '$\\rho_\\mathrm{wrong}$, all',
          diff('rep_l8x.txt', 'all', 'wrong', 'l8all_raw'), 'BuildWrong'),
         ('', '$D$, all', diff('rep_l8x.txt', 'all', 'dD', 'l8all_raw', 'E'), 'BuildD'),
         ('Bound 64 emulated at 8, against the CMS binary', '$\\rho_\\mathrm{wrong}$, all',
          diff('rep_h64_e8_vs_cms_own.txt', 'all', 'wrong'), 'EmuEightWrong'),
         ('', '$D$, all', diff('rep_h64_e8_vs_cms_own.txt', 'all', 'dD', None, 'E'), 'EmuEightD'),
         ('Bound 8 emulated at 64, against bound 64', '$\\rho_\\mathrm{wrong}$, all',
          diff('rep_l8_e64_vs_h64_raw.txt', 'all', 'wrong'), 'EmuSixtyFourWrong'),
         ('Planted: bound 2 against bound 64', '$\\rho_\\mathrm{wrong}$, all',
          diff('rep_p2_raw_vs_h64_raw.txt', 'all', 'wrong'), 'PlantWrong'),
         ('', '$\\rho_\\mathrm{wrong}$, both on shell',
          diff('rep_p2_raw_vs_h64_raw.txt', 'own on, partner on', 'wrong'), 'PlantWrongOn'),
         ('Planted bound 2 emulated at 64, against bound 64', '$\\rho_\\mathrm{wrong}$, all',
          diff('rep_p2_e64_vs_h64_raw.txt', 'all', 'wrong'), 'RecoverWrong'),
         ('Three channels against the no-bound emulation', '$\\rho_\\mathrm{wrong}$, all',
          diff('rep_mx64_vs_h64_einf.txt', 'all', 'wrong'), 'ProtoVsInfWrong'),
         ('', '$D$, all', diff('rep_mx64_vs_h64_einf.txt', 'all', 'dD', None, 'E'), 'ProtoVsInfD')]
    vrows = []
    for what, q, x, key in V:
        put('Val' + key, pm(x[:2], 4 if key.endswith('D') else 5))
        put('Val%sPull' % key, '%+.1f' % x[2])
        vrows.append('%s & %s & $%s$ & $%+.1f$ \\\\' % (what, q, pm(x[:2], 4 if key.endswith('D') else 5), x[2]))
    anNumbers.writeTable('powhegdecay_table_valid.tex', 'p{0.42\\textwidth}lcc',
                         'Comparison & quantity & difference & pull \\\\', vrows, __file__)

    # the decayed matrix element against MG5_aMC
    good = [r for r in R['mecheck'] if r['defect'] is None]
    put('MeChannels', '%d' % len(good))
    put('MeRatio', '%.4f\\times10^{7}' % (good[0]['median'] / 1e7))
    put('MeRmsMax', anNumbers.power10(float('%.1g' % max(r['rms'] for r in good))))
    put('MeMax', anNumbers.power10(float('%.1g' % max(r['max'] for r in good))))
    put('MeEvaluations', thousands(sum(r['evaluations'] for r in good)))
    for r in R['mecheck']:
        if r['defect']:
            put('MeDefect' + r['defect'].capitalize(), anNumbers.power10(float('%.1g' % r['rms'])))

    # on-shell D against exact LO on each sample's own events
    for s, key in (('hgen', 'Own'), ('nom', 'Cms'), ('ms', 'MS')):
        d = R['dlo'][s]
        a = d['rows']['all']
        put('Dlo%sN' % key, thousands(a['n']))
        put('Dlo%sMeas' % key, '%+.4f' % a['Dmeas'])
        put('Dlo%sPred' % key, '%+.4f' % a['Dpred'])
        put('Dlo%sDiff' % key, '%+.4f \\pm %.4f' % (a['diff'], a['diffErr']))
    own = R['dlo']['hgen']
    put('DloOwnFiles', '%d' % own['files'])
    put('DloOwnScatter', '%.1f' % own['scatter'][0])
    put('DloOwnScatterDof', '%d' % own['scatter'][1])
    for k, key in (('enswap', 'Swap'), ('flat', 'Flat')):
        put('DloDefect%sPull' % key, '%.0f' % own['defects'][k]['pull'])
    p = own['productions']['all']['Dpred']
    put('DloProdDiff', '%+.4f \\pm %.4f' % tuple(p))
    put('DloProdDiffRew', '%+.4f \\pm %.4f' % tuple(R['prodcomp']['reweighted']))

    # line shapes
    L = R['lhecheck']
    srows = []
    names = (('orig8_cms', 'hvq, bound 8 (CMS binary)', 'Cms'), ('b512', 'hvq, bound 512', 'FiveTwelve'),
             ('proto64', 'three channels, bound 64', 'Proto'), ('madspin', 'MadSpin', 'MS'))
    for s, label, key in names:
        x = L[s]
        share = lambda v, nd: ('$%.*f \\pm %.*f$' % (nd, 100 * v[0], nd, 100 * v[1]) if 100 * v[1] >= 0.5 * 10 ** -nd
                               else '$%.*f$ (error $<%s$)' % (nd, 100 * v[0], 10 ** -nd))  # noqa: E731
        srows.append('%s & %s & %.1f / %.1f & %s & %s & %s \\\\' % (
            label, thousands(x['events']), 100 * x['below'], 100 * x['above'], share(x['off15'], 1),
            share(x['mttLow'], 2), share(x['radDecay'], 2)))
        put('ShapeOff%s' % key, '%.1f' % (100 * x['off15'][0]))
        put('ShapeRad%s' % key, '%.2f' % (100 * x['radDecay'][0]))
        put('ShapeBelow%s' % key, '%.1f' % (100 * x['below']))
    bw = 1 - L['madspin']['withinBW'][2]
    srows.append('Breit--Wigner ($\\Gamma_t=1.311$~GeV) & & %.1f / %.1f & & & \\\\' % (50 * bw, 50 * bw))
    put('ShapeBelowBW', '%.1f' % (100 * bw / 2))
    put('ShapeBelowRatio', '%.1f' % (L['proto64']['below'] / (bw / 2)))
    anNumbers.writeTable('powhegdecay_table_shape.tex', 'lrcccc',
                         'Sample & events & tops $>15$~GeV & events with a top & $m_{t\\bar t}<340$~GeV & radiation \\\\\n'
                         ' & & below / above [\\%] & $>15$~GeV off [\\%] & [\\%] & in the decay [\\%] \\\\', srows,
                         __file__)
    anNumbers.writeNumbers('numbers_powhegdecay.tex', N, __file__)


def thousands(n):
    return '{:,}'.format(int(n)).replace(',', '\\,')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--compute', action='store_true')
    a = ap.parse_args()
    compute() if a.compute else report()


if __name__ == '__main__':
    main()
