"""SMEFT simulation checks of the vibegraph sample (WP6): the response of the single-W rho_00 (top frame, all events) to
the Wilson coefficients against the published Wtb formula, the C_phiq3 null, the vibegraph weights against the MadGraph
standalone of the same chain, and the production weights against the LO t tbar cross sections.
(a) TTsemi_vg (940k events of the SM point, 86 hypotheses of 23 coefficients): smeftState.py sums (20 event groups;
    errors by the delete-one-group jackknife). Per coefficient c and W charge: the slope of rho_00 at c = 0
    (eftweights.slopeAtZero), the shifts at c = +1 and -1 (the exact ratios), their even part (rho(+1) + rho(-1)) / 2
    - rho(0). Prediction: eftweights.wtbHelicityFractions (the widths of Sec. 2 of arXiv:1005.5382, with the form
    factors of its Eq. (5), massless b) with g_R = sqrt(2) v^2 / Lambda^2 C_tW, at the pole masses and averaged over
    the event masses (both decay rates of an event in its weight). The number of four-quark coefficients among the
    hypotheses, and the hadronic-W p_T of the sample (median, fraction below the generation cut of the boosted
    vibegraph samples, vg_cards.PRODUCTION).
    C_phiq3: the largest shift of any normalised matrix element (both frames, all bins; not a null in the
    electroweak q q~ -> t t~ events, where C_phiq3 also enters the Z coupling) and the per-event weight polynomial of
    gg events against (1 + c v^2 / Lambda^2)^4, v = (sqrt(2) G_F)^(-1/2).
(b) vibegraph against MadGraph: smeftStandalone.py outputs (max |vibegraph / MadGraph - 1| per coefficient group,
    initial state, top width and input file) and the CP-odd qq~ comparison of the vibegraph checks.
(c) Degrande et al., arXiv:1010.6304: the fits A, B of smeftKnown.fits on the 20k-event pilot (the production
    records have no alpha_s).

Two steps:
    python3 make_smeft.py --compute [SAMPLE] [--pilot P] [--standalone F ...] [--cpodd F]    analysis (minutes)
    python3 make_smeft.py                                                                   report (seconds)
Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>); the analysis
step calls smeftState.sums and smeftKnown.fits on the loaded arrays. The standalone inputs are made beforehand in the
LCG_109 view, for (M, F) in (ex, ex.lhe), (ev, ev.lhe.gz) and W in 1e-6 1.32:
    python3 smeftStandalone.py vgtest/F vgtest/reweight_card.dat mg_M_wtW.npz --n 100 --wt W
(vgtest: the local runs of the production card of 2026-12-09, 300 events with --reweight-exact (ex.lhe) and 1000
events (ev.lhe.gz); po.lhe there is byte-identical to ex.lhe).
Inputs: analysis: records <SAMPLE>_lhe.npz (records.readNpz: VPOL_RECORDS, else read over xrootd from EOS without
a local copy), the pilot record (records.readNpz: a path, or a name in VPOL_RECORDS), the standalone .npz and their LHE
files, the CP-odd comparison .npz (defaults below, under env VPOL_INPUTS, default INPUTS); report: result_smeft.json
(anResults.readResult).
Outputs: analysis: result_smeft.json (contents in compute()); report: numbers_smeft.tex, eft_table_rho.tex,
eft_table_known.tex.
"""
import argparse
import contextlib
import glob
import hashlib
import io
import os
import re
import time

import numpy as np

import anNumbers
import anResults
from bvana import eftweights
from vpolconst import MT, MW
# record modules load when the analysis step first uses them (reportguard.py)
rec = anResults.lazyImport('records')
smeftState = anResults.lazyImport('smeftState')
smeftKnown = anResults.lazyImport('smeftKnown')

SAMPLE = 'TTsemi_vg'
INPUTS = os.environ.get('VPOL_INPUTS', '/uscms_data/d3/srothman/vpolgen/vpolinputs')
PILOT = INPUTS + '/vgknown/pilot_lhe.npz'
STANDALONE = sorted(glob.glob(INPUTS + '/writer/smeft/standalone/mg_*_wt*.npz'))
LHE = {'ex': INPUTS + '/vgtest/ex.lhe', 'ev': INPUTS + '/vgtest/ev.lhe.gz'}
CARD = INPUTS + '/vgtest/reweight_card.dat'
CPODD = INPUTS + '/vg_checks/cpodd/mgsa/qq300.npz'
COLUMNS = ['weight', 'in1_id', 'in2_id', 'Wh_id', 'rw_*'] + ['%s_%s' % (p, c) for c in ('E', 'px', 'py', 'pz')
                                                                 for p in ('th', 'tl', 'Wh', 'Wl', 'Wh_f', 'Wl_f')]
GF = 1.166379e-5       # GeV^-2, the param card of the sample
V = (np.sqrt(2) * GF) ** -0.5 * 1e-3   # TeV: the vev of SMEFTsim topU3l_MwScheme; coefficients are per TeV^-2
GR = np.sqrt(2) * V ** 2   # g_R per unit Re C_tW (sign fixed by the pilot, journal 2026-12-10)
RHO = {'Plus': 9, 'Minus': 1}   # rho_00 in the 81 products f_a(W+) f_b(W-): a = 1 (W+) or b = 1 (W-)
FOURQ = ('cQj11', 'cQj18', 'cQj31', 'cQj38', 'ctu1', 'ctu8', 'ctd1', 'ctd8', 'cQu1', 'cQu8', 'cQd1', 'cQd8', 'ctj1',
         'ctj8')
GROUPS = {'cHQ3': ('cHQ3',), 'cbW': ('cbWRe', 'cbWIm'), 'fourq': FOURQ, 'ctW': ('ctWRe', 'ctWIm'),
          'ctG': ('ctGRe', 'ctGIm'), 'cHtb': ('cHtbRe', 'cHtbIm')}
OCTETS = ('ctu8', 'ctd8', 'cQj18', 'cQj38', 'cQu8', 'cQd8', 'ctj8')


def fileInfo(path):
    """path, size and sha256 of a local file or of an xrootd URL (read where it is)."""
    h, size = hashlib.sha256(), 0
    if path.startswith('root://'):
        import fsspec
        opened = fsspec.open(path, 'rb')
    else:
        opened, path = open(path, 'rb'), os.path.realpath(path)
    with opened as f:
        for block in iter(lambda: f.read(1 << 24), b''):
            h.update(block)
            size += len(block)
    return {'path': path, 'size': size, 'sha256': h.hexdigest()}


def jackknife(f, x, n):
    """(f of all groups, delete-one-group jackknife error); x (W, G, ...), n (W, G)."""
    G = n.shape[1]
    jk = np.array([f(x.sum(1) - x[:, g], n.sum(1) - n[:, g]) for g in range(G)])
    return f(x.sum(1), n.sum(1)), np.sqrt((G - 1) / G * ((jk - jk.mean(0)) ** 2).sum(0))


def rhoResponse(S):
    """Measured rho_00 of each W in the top frame, all events: SM value and, per coefficient, slope at 0, shifts at
    +-1, even part; each (value, error)."""
    names = [str(w) for w in S['weights']]
    I = {w: i for i, w in enumerate(names)}
    x, n = S['x|top|all'], S['n|all']
    mean = lambda X, N, h: X[I[h]] / N[I[h]]
    out = {}
    for ch, k in RHO.items():
        r = {'SM': [float(v[k]) for v in jackknife(lambda X, N: mean(X, N, 'SM'), x, n)]}
        for c in sorted({w.split('|')[0] for w in names if w.endswith('|+1')}):
            def slope(X, N, c=c):
                return eftweights.slopeAtZero(np.stack([X[I['SM']], X[I[c + '|1']]]),
                                              np.array([N[I['SM']], N[I[c + '|1']]]))
            sp = lambda X, N, c=c: mean(X, N, c + '|+1') - mean(X, N, 'SM')
            sm = lambda X, N, c=c: mean(X, N, c + '|-1') - mean(X, N, 'SM')
            ev = lambda X, N, c=c: (sp(X, N) + sm(X, N)) / 2
            r[c] = {q: [float(v[k]) for v in jackknife(f, x, n)]
                    for q, f in (('slope', slope), ('shiftP', sp), ('shiftM', sm), ('even', ev))}
        out[ch] = r
    return out


def nullShift(S, c):
    """Largest |shift| under c (slope at 0 and +-1) of: any normalised matrix element (frames, bins, 81 entries)
    'all', with its frame and bin; any element in the top frame, all events, 'topAll'; rho_00 of either W there,
    'rho'."""
    names = [str(w) for w in S['weights']]
    I = {w: i for i, w in enumerate(names)}
    out = {'all': 0.0}
    for f in S['frames']:
        for b in S['bins']:
            x, n = S['x|%s|%s' % (f, b)].sum(1), S['n|%s' % b].sum(1)
            m0 = x[I['SM']] / n[I['SM']]
            shifts = [eftweights.slopeAtZero(np.stack([x[I['SM']], x[I[c + '|1']]]),
                                             np.array([n[I['SM']], n[I[c + '|1']]]))]
            shifts = np.abs(shifts + [x[I[c + h]] / n[I[c + h]] - m0 for h in ('|+1', '|-1')])
            if shifts.max() > out['all']:
                out.update({'all': float(shifts.max()), 'frame': str(f), 'bin': str(b)})
            if (f, b) == ('top', 'all'):
                out['topAll'] = float(shifts.max())
                out['rho'] = float(shifts[:, list(RHO.values())].max())
    return out


def predictions(d):
    """rho_00 = F0 of eftweights.wtbHelicityFractions (massless b) against g_R: SM, slope at 0, shift at +1,
    (rho(+1) - rho(-1)) / 2, even part of Re C_tW = +-1 and of Im C_tW = +-1; at the pole masses and over the event
    masses of d (each event weighted with the decay-rate ratios of both tops)."""
    def mass(p):
        return np.sqrt(np.maximum(d[p + '_E'] ** 2 - d[p + '_px'] ** 2 - d[p + '_py'] ** 2 - d[p + '_pz'] ** 2, 0))

    hadPlus = d['Wh_id'] > 0
    th, tl, Wh, Wl = mass('th'), mass('tl'), mass('Wh'), mass('Wl')
    masses = {'pole': {'Plus': ([MT], [MW], [MT], [MW]), 'Minus': ([MT], [MW], [MT], [MW])},
              'event': {ch: (np.where(hadPlus == (ch == 'Plus'), th, tl), np.where(hadPlus == (ch == 'Plus'), Wh, Wl),
                             np.where(hadPlus == (ch == 'Plus'), tl, th), np.where(hadPlus == (ch == 'Plus'), Wl, Wh))
                        for ch in RHO}}
    out = {}
    for kind, per in masses.items():
        for ch, (mt, mW, mt2, mW2) in per.items():
            mt, mW, mt2, mW2 = (np.asarray(a, float) for a in (mt, mW, mt2, mW2))

            def rho(gR):
                F, rate = eftweights.wtbHelicityFractions(gR=gR, mt=mt, mW=mW)
                w = rate * eftweights.wtbHelicityFractions(gR=gR, mt=mt2, mW=mW2)[1]
                return float(np.sum(w * F[0]) / np.sum(w))
            h, sm = 1e-5, rho(0.0)
            out['%s%s' % (kind, ch)] = {
                'SM': sm, 'slope': (rho(GR * h) - rho(-GR * h)) / (2 * h), 'shiftP': rho(GR) - sm,
                'odd': (rho(GR) - rho(-GR)) / 2, 'even': (rho(GR) + rho(-GR)) / 2 - sm,
                'evenIm': (rho(1j * GR) + rho(-1j * GR)) / 2 - sm}
    return out


def ggPolynomial(d):
    """Per-event polynomial of the C_phiq3 weight in gg and qq~ events against (1 + c v^2)^4."""
    import vg_cards
    vals = vg_cards.VALUES[:2 * vg_cards.DEGREE['cHQ3']]
    a = eftweights.polynomial(vals, np.stack([d['rw_cHQ3_%s' % vg_cards.tag(v)] for v in vals], axis=1))
    gg = (d['in1_id'] == 21) & (d['in2_id'] == 21)
    mean = a[gg].mean(0)
    return {'nGG': int(gg.sum()), 'nQQ': int((~gg).sum()), 'mean': mean[1:], 'maxDev': np.abs(a[gg] - mean).max(0)[1:],
            'predicted': np.array([[4, 6, 4, 1, 0, 0, 0][k - 1] * V ** (2 * k) for k in range(1, a.shape[1])]),
            'qqPlusRange': [float(d['rw_cHQ3_p1'][~gg].min()), float(d['rw_cHQ3_p1'][~gg].max())],
            'ggPlusRange': [float(d['rw_cHQ3_p1'][gg].min()), float(d['rw_cHQ3_p1'][gg].max())]}


def groupOf(hid):
    coefs = hid.split('_')[:-1]
    if len(coefs) > 1:
        return 'pairs'
    return next(g for g, cs in GROUPS.items() if coefs[0] in cs)


def standaloneComparison(paths):
    """max and mean of vibegraph / MadGraph - 1 per coefficient group, initial state, weight mode and top width."""
    import smeftStandalone
    out, init = {}, {}
    for p in paths:
        m = re.match(r'mg_(\w+)_wt(.+)\.npz$', os.path.basename(p))
        mode, wt = m.group(1), m.group(2)
        S = np.load(p)
        ids = [str(i) for i in S['ids']]
        if mode not in init:
            ev = smeftStandalone.readEvents(LHE[mode], ids, len(S['ratio']))
            init[mode] = np.array([e[0][0] == 21 and e[0][1] == 21 for e in ev])
        dev = S['stored'] / S['ratio'] - 1
        grp = np.array([groupOf(i) for i in ids])
        for g in sorted(set(grp)):
            for ini, sel in (('gg', init[mode]), ('qq', ~init[mode])):
                x = dev[sel][:, grp == g]
                out['%s|%s|%s|%s' % (mode, wt, g, ini)] = {'max': float(np.abs(x).max()), 'mean': float(x.mean()),
                                                           'n': int(sel.sum())}
        out['%s|%s|cpu' % (mode, wt)] = float(np.mean(S['cpu'][1:]) / len(S['ratio']))
    return out


def coefficients(rw):
    """The coefficients with a single-coefficient hypothesis among the rw_<c>_<value> columns rw."""
    return sorted({k.split('_')[1] for k in rw if len(k.split('_')) == 3})


def whadPt(d, cut):
    """Median hadronic-W p_T and the fraction of events below cut (events counted; the SM weights are equal)."""
    pt = np.hypot(d['Wh_px'], d['Wh_py'])
    w = d['weight']
    return {'median': float(np.median(pt)), 'fracBelow': float(np.mean(pt < cut)), 'cut': float(cut),
            'weightSpread': float(w.max() / w.min() - 1)}


def compute(sample, pilot, standalone, cpodd):
    """result_smeft.json: rho (measured response per W), pred (predictions), nullHQ3, polyHQ3, nEvents, hypotheses,
    fourQuark (four-quark coefficients among them), whadPt, standalone (vibegraph against MadGraph), cpodd (the same
    for the CP-odd hypotheses on qq~ events), known (fits to arXiv:1010.6304), meta (script, samples with path or EOS
    URL, size and sha256, quickStride, cpuSeconds)."""
    rec.setColumns(COLUMNS)
    t0 = time.process_time()
    name = sample + '_lhe.npz'
    cols = rec.npzColumns(name)
    d = rec.readNpz(name, columns=[c for c in cols if any(re.fullmatch(p.replace('*', '.*'), c) for p in COLUMNS)])
    with contextlib.redirect_stdout(io.StringIO()):     # its progress lines
        S = smeftState.sums(d)
    names = [str(w) for w in S['weights']]
    import vg_cards
    rw = [c for c in cols if c.startswith('rw_')]
    R = {'rho': rhoResponse(S), 'pred': predictions(d), 'nullHQ3': nullShift(S, 'cHQ3'), 'polyHQ3': ggPolynomial(d),
         'nEvents': int(S['n|all'][0].sum()), 'nGroups': int(S['n|all'].shape[1]), 'gR': GR,
         'nCoefficients': len([w for w in names if w.endswith('|+1')]), 'hypotheses': len(rw),
         'fourQuark': [c for c in coefficients(rw) if c in FOURQ],
         'whadPt': whadPt(d, vg_cards.PRODUCTION['boosted'][0]),
         'standalone': standaloneComparison(standalone)}
    del d, S
    C = np.load(cpodd)
    R['cpodd'] = {'max': float(np.abs(C['vg'] / C['ratio'] - 1).max()), 'n': int(len(C['ratio'])),
                  'ids': [str(i) for i in C['ids']]}
    R['known'] = smeftKnown.fits(rec.readNpz(pilot))
    inputs = [rec.remote(name) or os.path.join(rec.RECORDS, name), pilot, cpodd, CARD] + list(standalone) + \
        [LHE[m] for m in sorted(LHE)]
    R['meta'] = {'script': os.path.basename(__file__), 'quickStride': 1,   # LHE records are read whole (records.py)
                 'samples': [dict(fileInfo(p), name=os.path.basename(p)) for p in inputs],
                 'cpuSeconds': time.process_time() - t0}
    return R


def p10(x):
    return '0' if x == 0 else anNumbers.power10(x)


def pm(v, e, digits=5, sign='+'):
    return ('%' + sign + '.*f \\pm %.*f') % (digits, v, digits, e)


def report(R):
    num, P = {}, R['pred']
    num['eftNEvents'] = '%d' % R['nEvents']
    num['eftNHyp'] = '%d' % R['hypotheses']
    num['eftNCoef'] = '%d' % R['nCoefficients']
    num['eftNFourQuark'] = '%d' % len(R['fourQuark'])
    num['eftWhadPtCut'] = '%.0f' % R['whadPt']['cut']
    num['eftWhadPtFracBelow'] = '%.1f' % (100 * R['whadPt']['fracBelow'])
    num['eftWhadPtMedian'] = '%.0f' % R['whadPt']['median']
    num['eftNGroups'] = '%d' % R['nGroups']
    num['eftgR'] = '%.4f' % R['gR']
    rows = []
    for ch, lab in (('Plus', '$W^+$'), ('Minus', '$W^-$')):
        r, pp, pe = R['rho'][ch], P['pole' + ch], P['event' + ch]
        num['eftSM' + ch] = pm(*r['SM'], digits=4, sign='')
        num['eftSMPred' + ch] = '%.4f' % pp['SM']
        num['eftSMPredEv' + ch] = '%.4f' % pe['SM']
        for key, (q, val, pred) in {'Slope': ('ctWRe', r['ctWRe']['slope'], 'slope'),
                                    'Shift': ('ctWRe', r['ctWRe']['shiftP'], 'shiftP'),
                                    'ReEven': ('ctWRe', r['ctWRe']['even'], 'even'),
                                    'ImEven': ('ctWIm', r['ctWIm']['even'], 'evenIm')}.items():
            num['eftCtW%s%s' % (key, ch)] = pm(*val)
            num['eftCtW%sPred%s' % (key, ch)] = '%+.5f' % pp[pred]
            num['eftCtW%sPredEv%s' % (key, ch)] = '%+.5f' % pe[pred]
            num['eftCtW%sPull%s' % (key, ch)] = '%+.1f' % ((val[0] - pp[pred]) / val[1])
            num['eftCtW%sPullEv%s' % (key, ch)] = '%+.1f' % ((val[0] - pe[pred]) / val[1])
        for c, tag in (('ctGRe', 'CtG'), ('ctu8', 'Ctu'), ('cbWRe', 'CbW'), ('cHtbRe', 'CHtb')):
            num['eft%sSlope%s' % (tag, ch)] = pm(*r[c]['slope'])
        rows.append('%s & SM & $%s$ & $%.4f$ & $%.4f$ \\\\' % (lab, num['eftSM' + ch], pp['SM'], pe['SM']))
        for c, q, desc, pred in (('ctWRe', 'slope', 'slope at 0', 'slope'),
                                 ('ctWRe', 'shiftP', 'shift at $+1$', 'shiftP'),
                                 ('ctWRe', 'even', 'even part at $\\pm1$', 'even'),
                                 ('ctWIm', 'even', 'even part at $\\pm1$', 'evenIm')):
            rows.append(' & %s %s & $%s$ & $%+.5f$ & $%+.5f$ \\\\' % (TEX[c], desc, pm(*r[c][q]), pp[pred], pe[pred]))
        for c in ('cbWRe', 'cHtbRe', 'ctGRe', 'ctu8'):
            rows.append(' & %s slope at 0 & $%s$ & -- & -- \\\\' % (TEX[c], pm(*r[c]['slope'])))
        rows.append('\\addlinespace')
    anNumbers.writeTable('eft_table_rho.tex', 'llccc',
                         '$W$ & coefficient, quantity & vibegraph & prediction, pole masses & prediction, event masses \\\\',
                         rows[:-1], __file__)
    N = R['nullHQ3']
    num['eftHQNullMax'], num['eftHQNullTop'], num['eftHQNullRho'] = (p10(N[k]) for k in ('all', 'topAll', 'rho'))
    H = R['polyHQ3']
    for k, word in enumerate(('One', 'Two', 'Three', 'Four')):
        num['eftHQCoef' + word] = '%.7f' % H['mean'][k]
        num['eftHQCoefPred' + word] = '%.7f' % H['predicted'][k]
    num['eftHQCoefMaxDev'] = p10(max(H['maxDev']))
    num['eftHQNGG'] = '%d' % H['nGG']
    num['eftHQQQMin'], num['eftHQQQMax'] = ('%.4f' % x for x in H['qqPlusRange'])
    # vibegraph against MadGraph, all input files together
    A = R['standalone']
    files = sorted({k.split('|')[0] for k in A})
    sel = lambda widths, groups, inits: [A['%s|%s|%s|%s' % (f, w, g, i)] for f in files for w in widths
                                         for g in groups for i in inits if '%s|%s|%s|%s' % (f, w, g, i) in A]
    big = lambda *k: max(x['max'] for x in sel(*k))
    num['eftMGNoTop'] = p10(big(('1e-6', '1.32'), ('cHQ3', 'cbW', 'fourq'), ('gg', 'qq')))
    num['eftMGZero'] = p10(big(('1e-6',), list(GROUPS) + ['pairs'], ('gg', 'qq')))
    num['eftMGZeroSingle'] = p10(big(('1e-6',), list(GROUPS), ('gg', 'qq')))
    num['eftMGWidthQQ'] = p10(big(('1.32',), list(GROUPS) + ['pairs'], ('qq',)))
    for g, tag in (('ctW', 'CtW'), ('ctG', 'CtG'), ('cHtb', 'CHtb'), ('pairs', 'Pairs')):
        num['eftMGWidth' + tag] = p10(big(('1.32',), (g,), ('gg',)))
        num['eftMGWidthMean' + tag] = p10(max(abs(x['mean']) for x in sel(('1.32',), (g,), ('gg',))))
    num['eftMGNEvents'] = '%d' % sum(A['%s|1e-6|cHQ3|%s' % (f, i)]['n'] for f in files for i in ('gg', 'qq'))
    num['eftMGNGG'] = '%d' % sum(A['%s|1e-6|cHQ3|gg' % f]['n'] for f in files)
    num['eftMGNFiles'] = '%d' % len(files)
    num['eftMGCPU'] = '%.1f' % (1e3 * np.mean([A[k] for k in A if k.endswith('|cpu')]))
    num['eftMGCPodd'] = p10(R['cpodd']['max'])
    num['eftMGCPoddN'] = '%d' % R['cpodd']['n']
    # arXiv:1010.6304
    K = R['known']
    krows = []
    for c in ('ctGRe',) + OCTETS:
        cells = []
        for s in ('gg', 'u-type', 'd-type'):
            k = K.get('%s|%s' % (c, s), {})
            digits = 4 if c == 'ctGRe' else 3
            cells += ['$%s$' % pm(k[q], k['e' + q], digits, '') if q in k else '--' for q in ('A', 'B')]
        krows.append('%s & %s \\\\' % (TEX[c], ' & '.join(cells)))
    anNumbers.writeTable('eft_table_known.tex', 'lcccccc',
                         'coefficient & \\multicolumn{2}{c}{$gg$} & \\multicolumn{2}{c}{$u\\bar u$, $c\\bar c$} & '
                         '\\multicolumn{2}{c}{$d\\bar d$, $s\\bar s$} \\\\\n & $A$ & $B$ & $A$ & $B$ & $A$ & $B$ \\\\',
                         krows, __file__)
    g = K['ctGRe|gg']
    num['eftKnownCtGgg'] = pm(g['A'], g['eA'], 4, '')
    num['eftKnownCtGNgg'] = '%d' % g['n']
    for s, tag in (('u-type', 'U'), ('d-type', 'D')):
        num['eftKnownCtG' + tag] = pm(K['ctGRe|' + s]['A'], K['ctGRe|' + s]['eA'], 4, '')
        num['eftKnownN' + tag] = '%d' % K['ctGRe|' + s]['n']
    fits = [K['%s|%s' % (c, s)] for c in OCTETS for s in ('u-type', 'd-type') if 'A' in K.get('%s|%s' % (c, s), {})]
    for q in ('A', 'B'):
        vals = [f[q] for f in fits if q in f]
        errs = [f['e' + q] for f in fits if q in f]
        num['eftKnownOct%sMin' % q], num['eftKnownOct%sMax' % q] = '%.3f' % min(vals), '%.3f' % max(vals)
        num['eftKnownOct%sErrMin' % q], num['eftKnownOct%sErrMax' % q] = '%.3f' % min(errs), '%.3f' % max(errs)
    allFits = fits + [K['ctGRe|' + s] for s in ('gg', 'u-type', 'd-type')]
    num['eftKnownMaxPull'] = '%.1f' % max(abs(f[q] - 1) / f['e' + q] for f in allFits for q in ('A', 'B') if q in f)
    num['eftKnownNPilot'] = '%d' % sum(K['ctGRe|' + s]['n'] for s in ('gg', 'u-type', 'd-type'))
    for ch in ('Plus', 'Minus'):
        r, pp = R['rho'][ch], P['pole' + ch]
        num['eftCtWSlopeRelErr' + ch] = '%.1f' % (100 * r['ctWRe']['slope'][1] / r['ctWRe']['slope'][0])
        num['eftCtWImEvenDev' + ch] = '%.1f' % (100 * (r['ctWIm']['even'][0] - pp['evenIm']) / abs(pp['evenIm']))
        for c, tag in (('ctGRe', 'CtG'), ('ctu8', 'Ctu')):
            num['eft%sSlopePull%s' % (tag, ch)] = '%+.1f' % (r[c]['slope'][0] / r[c]['slope'][1])
        for c, tag in (('cbWRe', 'CbW'), ('cHtbRe', 'CHtb'), ('ctu8', 'Ctu')):
            num['eftCtWOver%s%s' % (tag, ch)] = '%.0f' % abs(r['ctWRe']['slope'][0] / r[c]['slope'][0])
    anNumbers.writeNumbers('numbers_smeft.tex', num, __file__)


TEX = {'ctWRe': '$\\Re C_{tW}$', 'ctWIm': '$\\Im C_{tW}$', 'cbWRe': '$\\Re C_{bW}$', 'cHtbRe': '$\\Re C_{\\varphi tb}$',
       'ctGRe': '$\\Re C_{tG}$', 'ctu8': '$C_{tu}^{(8)}$', 'ctd8': '$C_{td}^{(8)}$', 'cQj18': '$C_{Qj}^{(1,8)}$',
       'cQj38': '$C_{Qj}^{(3,8)}$', 'cQu8': '$C_{Qu}^{(8)}$', 'cQd8': '$C_{Qd}^{(8)}$', 'ctj8': '$C_{tj}^{(8)}$'}


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', nargs='*', metavar='SAMPLE',
                    help='analyse the vibegraph record (default %s) and write result_smeft.json' % SAMPLE)
    ap.add_argument('--pilot', default=PILOT, help='LHE record with alpha_s for smeftKnown.py')
    ap.add_argument('--standalone', nargs='*', default=STANDALONE,
                    help='smeftStandalone.py outputs mg_<file>_wt<width>.npz')
    ap.add_argument('--cpodd', default=CPODD, help='CP-odd comparison (ids, ratio, vg) of the vibegraph checks')
    a = ap.parse_args()
    if a.compute is not None:
        print('wrote ' + anResults.writeResult('smeft', compute((a.compute or [SAMPLE])[0], a.pilot, a.standalone,
                                                                a.cpodd)))
        return
    R = anResults.readResult('smeft')
    print('read %s: %s' % (anResults.location('result_smeft.json'), R['meta']))
    report(R)


if __name__ == '__main__':
    main()
