"""The open studies of work package WP3 (planning/wp3.md, reviewed in reviews/20261216-wp3-results.md), as Sections
5.5-5.7 of the note quote them:
(A) the resolved tier 1 (t1rP0 against every resolved tier-1 variation and the four P0 shower weights): the resolved
    candidate, the precision per 100 fb^-1 of the dijet sets R1 and R2 per bin of the LHE pT(W_had), the template
    term, the paired error of a shift, the reseed null, the injected truth and the shifts of the even parameters;
(B) the information of each estimator set against the bound of the response fit and against the parton level
    (boosted t1P0, 200-450 GeV; resolved t1rP0 per bin), and the decomposition of the boosted ratio into the yield
    fraction and the per-event ratio, with the parton-level acceptances of wider cones and of the resolved pair;
(C1) the irreducible difference of the hadronic and the leptonic W+ after the partner cuts, at the hard process of
    t1rP0, with its spin-correlation part, and its validations (weights, correlation test, exact null, decay-mode
    independence); (C2) the precision of the calibration model u - t = dc + M t and the part of C1's difference it
    absorbs; (C3) the top-frame rho_00 of the resolved candidates as a consistency test, its validation and shifts.

Two steps:
    python3 make_wp3.py --compute   analysis: reads the WP3 result files, records their sha256 and repackages
                                    them into result_wp3note.json (seconds, local; no record is read)
    python3 make_wp3.py             report: tables and macros from result_wp3note.json (seconds)
Environment: mambaforge dev (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: analysis: result_wp3_resolved_v2.json (A, with the estimator parts of every variation; resolvedSummary.py),
result_wp3_massless.json (A, the check with massless jets), result_wp3_matched_lhe_v2.json (A, the candidates matched
to the LHE quarks), result_wp3_noinfo.json (A, the azimuth-randomised control), result_wp3_information.json (B;
informationRead.py), result_wp3_calibration_v2.json (C1, C2; calibrationRead.py), result_wp3_top.json (C3) and
result_wp3_topb.json (C3, the top from the true b and the true top; all of A and C3 from resolvedSummary.py), from anResults.RESULTS or $VPOL_RESULTS. Report: result_wp3note.json (anResults.readResult).
The predictions of the method cards, written before the runs, are constants below (PRED), with their source.
Outputs: analysis: result_wp3note.json (anResults.writeResult; meta.samples = the inputs with size and sha256);
report: numbers_wp3.tex and the tables wp3_table_{sigma,shifts,azi,info_boosted,info_resolved,cones,calib_pt,
calib_fit,top}.tex; the figures wp3_resolved_shifts and wp3_resolved_null (PDF, PNG) in anPaths.FIGURES.
"""
import argparse
import hashlib
import math
import os

import numpy as np

import anNumbers
import anResults
from bvana import ttspin
from vpolconst import MT, MW

INPUTS = {'resolved': 'resolved_v2', 'massless': 'massless', 'matched': 'matched_lhe_v2', 'noinfo': 'noinfo',
          'information': 'information', 'calibration': 'calibration_v2', 'top': 'top', 'topb': 'topb'}
PRED = {
    # A, planning/wp3.md:79-91 (card A, Prediction): data-term sigma 100-200 GeV, both charges, +-30%; paired sigma of a
    # shift at 4M and its range (transfer factor 0.8-1.5); events for 0.0025 (M); FSR shifts of round 4 at 180-250 GeV,
    # signs flipped, +-50% (both charges: mu_R x 1/2 +0.035 and +0.044, x 2 -0.023 and -0.014); P5 (CR2) W+ and W-
    'sigmaMid': 0.0035, 'sigmaTol': 30, 'pairedMid': 0.008, 'pairedLo': 0.0055, 'pairedHi': 0.0105,
    'nMid': 42, 'nLo': 20, 'nHi': 75, 'fsrHalfLo': 0.035, 'fsrHalfHi': 0.044, 'fsrTwoLo': -0.014, 'fsrTwoHi': -0.023,
    'fsrTol': 50, 'pFivePlus': (0.008, 0.003), 'pFiveMinus': (0.009, 0.006),
    # B, planning/wp3.md:253-256: resolved R1 rho_00 at 100-200 GeV from the quick run, eps <= (0.0017/0.0033)^2; the
    # inferred boosted I_bound/I_parton
    'epsROneMid': 0.27, 'boundPartonLo': 0.6, 'boundPartonHi': 0.85,
    # C1, planning/wp3.md:368: [I] irreducible difference in the lab frame 1e-3 to 1e-2
    # C3, planning/wp3.md:617-619 (and reviews/20261216-wp3-design.md item 3): higher-order shift of F0 absent from every
    # shower (about -0.011 on the card); the recoil-map spread of the showers in the top frame (H1, -0.0135)
    'higherOrder': 0.011, 'recoilTop': 0.0135,
}
F0_HIGHER = 0.687         # F0 with the higher orders and the b mass (Czarnecki:2010gb), App. D.1
TOP_PULL = 1.5            # top-frame Pythia shifts above this pull are listed by name
TARGET = 0.0025          # paired error of a shift aimed at by a resolved step 2 (plan 4.7)
BINS = [('0-100', 'Low'), ('100-200', 'Mid'), ('200-450', 'High'), ('0-450', 'All')]
BINTEX = {'0-100': '0--100', '100-200': '100--200', '200-450': '200--450', '0-450': '0--450'}
EVEN = ['rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D']
PTEX = {'rho_00': '$\\rhoz$', 'Re_rho_pm': '$\\Re\\rho_{+-}$', 'Im_rho_pm': '$\\Im\\rho_{+-}$', 'Re_D': '$\\Re D$',
        'Im_D': '$\\Im D$'}
PMAC = {'rho_00': 'RhoZero', 'Re_rho_pm': 'ReRhoPM', 'Im_rho_pm': 'ImRhoPM', 'Re_D': 'ReD', 'Im_D': 'ImD'}
PYTHIA = ['P%d' % i for i in range(1, 9)]
VARS = PYTHIA + ['H0', 'H1']
VMAC = {'P1': 'Pone', 'P2': 'Ptwo', 'P3': 'Pthree', 'P4': 'Pfour', 'P5': 'Pfive', 'P6': 'Psix', 'P7': 'Pseven',
        'P8': 'Peight', 'H0': 'Hzero', 'H1': 'Hone'}
WEIGHTS = [('w:fsrdefhi', 'FsrHalf', 'FSR $\\mu_R\\times\\frac12$'), ('w:fsrdeflo', 'FsrTwo', 'FSR $\\mu_R\\times2$'),
           ('w:isrdefhi', 'IsrHalf', 'ISR $\\mu_R\\times\\frac12$'), ('w:isrdeflo', 'IsrTwo', 'ISR $\\mu_R\\times2$')]
R2 = 'R2 dijet decay angles'
R1 = 'R1 two-jet energy flow, finite boost'
HP = 'truth set: hard-process harmonics'
SETMAC = {'R1': 'Rone', 'R2': 'Rtwo'}
T2 = 'T2 dijet decay angles, top frame'


# ---------------------------------------------------------------------------------------------------- analysis step
def compute():
    import json
    R = {'meta': {'script': os.path.basename(__file__), 'samples': [], 'quickStride': 1}}
    for name, stem in INPUTS.items():
        path = anResults.location('result_wp3_%s.json' % stem)
        with open(path, 'rb') as f:
            digest = hashlib.file_digest(f, 'sha256').hexdigest()
        R['meta']['samples'].append({'path': path, 'bytes': os.path.getsize(path), 'sha256': digest})
        with open(path) as f:
            R[name] = json.load(f)
        if R[name]['meta'].get('quickStride', 1) != 1:
            raise SystemExit('%s: quickStride %s, the note quotes full runs' % (path, R[name]['meta']['quickStride']))
    return R


# ------------------------------------------------------------------------------------------------------ report step
def decOf(e):
    """Decimals that show e to one significant digit, two when that digit is 1."""
    d = -math.floor(math.log10(abs(e)))
    return d + 1 if round(abs(e) * 10 ** d) < 2 else d


def num(x, dec=3, sign=False):
    x = 0.0 if abs(x) < 0.5 * 10 ** -dec else x
    return ('%+.*f' if sign else '%.*f') % (dec, x)


def pm(x, e, sign=True, dec=None):
    dec = dec if dec is not None else max(3, decOf(e))
    return '%s \\pm %s' % (num(x, dec, sign), num(e, dec))


def put(N, name, x, e=None, sign=True, dec=None, pull=True):
    """Macros name (x), nameErr (e) and namePull (x/e) at the decimals of e."""
    dec = dec if dec is not None else (max(3, decOf(e)) if e else 3)
    N[name] = num(x, dec, sign)
    if e is not None:
        N[name + 'Err'] = num(e, dec)
        if pull:
            N[name + 'Pull'] = '%.1f' % abs(x / e)


def pval(p):
    return '%.2f' % p if p >= 0.01 else '%.0e' % p


def shiftOf(row, v, p='rho_00', ref=False):
    """(shift, sigma) of variation v against P0 (ref: against P1)."""
    key = v if v.startswith('w:') else 't1r' + v
    if ref:
        return tuple(row['vsReference'][key][p])
    return row['shift'][key][p], row['shiftSigma'][key][p]


def cell(x, e):
    return '$%s$' % pm(x, e)


def reseedPulls(rows, sets):
    """P1 - P0 pulls of every set, bin and free parameter (pairBenchmark.pullControl)."""
    return np.array([r['shift']['t1rP1'][p] / r['shiftSigma']['t1rP1'][p] for r in rows.values()
                     if r['set'] in sets and r.get('shift') for p in r['free']])


def reportResolved(R, N):
    A = R['resolved']
    rows = A['rows']
    sel = A['meta']['runs'][0]['selection']
    N['wptJetPt'] = '%g' % sel['JET_PT']
    N['wptJetEta'] = '%g' % sel['JET_ETA']
    N['wptLepDR'] = '%g' % sel['LEP_DR']
    N['wptMwPair'] = '%g' % sel['MW_PAIR']
    N['wptWindowLo'], N['wptWindowHi'] = ('%g' % w for w in sel['WINDOW'])
    N['wptReplicas'] = '%d' % A['meta']['runs'][0]['nboot']
    nLhe = A['events']['t1rP1']['common']
    N['wptNlhe'] = '{:,}'.format(nLhe).replace(',', '\\,')
    N['wptNlheM'] = '%.1f' % (nLhe / 1e6)
    lumi = []
    for b, m in BINS:
        bb = A['bins']['hp_pt ' + b]
        N['wptCand' + m] = '{:,}'.format(bb['candidates']).replace(',', '\\,')
        # both jets within 0.4 of the two LHE quarks (the matched run's count on the same P0 candidates)
        N['wptMatched' + m] = '%.2f' % R['matched']['bins']['hp_pt ' + b]['matchedLHEFraction']
        N['wptMatchedPct' + m] = '%.0f' % (100 * R['matched']['bins']['hp_pt ' + b]['matchedLHEFraction'])
        N['wptYield' + m] = '%.2f' % (bb['yieldPer100fb'] / 1e6)
        lumi.append(100 * bb['candidates'] / bb['yieldPer100fb'])
    lumiMC = float(np.mean(lumi))
    N['wptLumiMC'] = '%.1f' % lumiMC
    N['wptTmplExpected'] = '%.1f' % math.sqrt(100 / lumiMC)
    # precision per 100 fb^-1 (data term) and the template term of the 4M sample
    ratios = {R1: [], R2: []}
    trows = []
    for s, label in [(R2, 'R2'), (R1, 'R1'), (HP, 'truth set')]:
        for b, m in BINS:
            r = rows['hp_pt %s | %s' % (b, s)]
            cells = []
            for p in EVEN:
                d, t = r['sigma'][p], r['sigmaTemplate'][p]
                cells.append('%.4f (%.4f)' % (d, t))
                if s in ratios:
                    ratios[s].append(t / d)
                if s in (R1, R2):
                    N['wptSig%s%s%s' % (SETMAC[label], PMAC[p], m)] = '%.4f' % d
            trows.append('%s & %s & %s \\\\' % (label if b == '0-100' else '', BINTEX[b], ' & '.join(cells)))
        trows.append('\\addlinespace')
    anNumbers.writeTable('wp3_table_sigma.tex', 'llccccc', 'Set & $\\pt(W_\\mathrm{had})$ [GeV] & ' +
                         ' & '.join(PTEX[p] for p in EVEN) + ' \\\\', trows[:-1], __file__, resize=True)
    N['wptTmplRatioMin'] = '%.1f' % min(ratios[R2])
    N['wptTmplRatioMax'] = '%.1f' % max(ratios[R2])
    N['wptTmplRatioMean'] = '%.1f' % np.mean(ratios[R2])
    N['wptTmplRatioROneMax'] = '%.1f' % max(ratios[R1])
    for k in ('sigmaMid', 'pairedMid', 'pairedLo', 'pairedHi'):
        N['wptPred' + k[0].upper() + k[1:]] = '%g' % PRED[k]
    N['wptPredSigmaTol'] = '%d' % PRED['sigmaTol']
    N['wptPredNMid'], N['wptPredNLo'], N['wptPredNHi'] = ('%d' % PRED[k] for k in ('nMid', 'nLo', 'nHi'))
    # paired error of a shift at 4M: the median over the Pythia variations, R2 rho_00
    for b, m in BINS:
        r = rows['hp_pt %s | %s' % (b, R2)]
        paired = float(np.median([r['shiftSigma']['t1r' + v]['rho_00'] for v in PYTHIA]))
        N['wptPaired' + m] = '%.4f' % paired
        if m == 'Mid':
            N['wptTarget'] = '%g' % TARGET
            N['wptNforTarget'] = '%.0f' % (nLhe * (paired / TARGET) ** 2 / 1e6)
            N['wptTransfer'] = '%.1f' % (paired / (r['sigma']['rho_00'] * math.sqrt(100 / lumiMC)))
    # validation: reseed null and injected truth (pairBenchmark.pullControl, plantControl)
    c = A['control']
    N['wptNullN'] = '%d' % c['values']
    N['wptNullRms'] = '%.2f' % c['rms']
    N['wptNullBandLo'], N['wptNullBandHi'] = ('%.2f' % x for x in c['nullRms95'])
    N['wptNullMax'] = '%.1f' % c['maxAbs']
    N['wptNullMaxP'] = pval(c['pMaxAbs'])
    for p in ['rho_00', 'Re_rho_pm', 'Re_D']:
        q = A['plants']['t1rP1@%s:0.02:hp' % p]
        N['wptPlantRms' + PMAC[p]] = '%.2f' % q['rms']
        N['wptPlantBandLo' + PMAC[p]], N['wptPlantBandHi' + PMAC[p]] = ('%.2f' % x for x in q['nullRms95'])
        N['wptPlantP' + PMAC[p]] = pval(q['pMaxAbs'])
    N['wptPlantMinP'] = pval(min(A['plants'][k]['pMaxAbs'] for k in A['plants']))
    # the rho_00 shifts: R2 and the truth set per bin
    trows = []
    for v, label in [(v, v) for v in VARS] + [(w, label) for w, _, label in WEIGHTS]:
        cells = []
        for b, m in BINS:
            for s in (R2, HP):
                cells.append(cell(*shiftOf(rows['hp_pt %s | %s' % (b, s)], v)))
        trows.append('%s & %s \\\\' % (label, ' & '.join(cells)))
        if v == 'H1':
            trows.append('\\addlinespace')
    head = (' & ' + ' & '.join('\\multicolumn{2}{c}{%s GeV}' % BINTEX[b] for b, _ in BINS) + ' \\\\\n' +
            ''.join('\\cmidrule(lr){%d-%d}' % (2 + 2 * i, 3 + 2 * i) for i in range(4)) + '\n' +
            'Variation' + ' & R2 & truth set' * 4 + ' \\\\')
    anNumbers.writeTable('wp3_table_shifts.tex', 'l' + 'c' * 8, head, trows, __file__, resize=True)
    # Re rho_+- and Re D of R2
    trows = []
    for p in ['Re_rho_pm', 'Re_D']:
        trows.append('\\multicolumn{5}{l}{%s} \\\\' % PTEX[p])
        for v, label in [(v, v) for v in VARS] + [(w, label) for w, _, label in WEIGHTS]:
            cells = [cell(*shiftOf(rows['hp_pt %s | %s' % (b, R2)], v, p)) for b, _ in BINS]
            trows.append('\\quad %s & %s \\\\' % (label, ' & '.join(cells)))
    anNumbers.writeTable('wp3_table_azi.tex', 'lcccc', 'Variation & ' + ' & '.join('%s GeV' % BINTEX[b]
                                                                                    for b, _ in BINS) + ' \\\\',
                         trows, __file__, resize=True)
    # shifts quoted in the text
    big = (0, None, None)
    for v in PYTHIA:
        for b in ('100-200', '200-450'):
            x, e = shiftOf(rows['hp_pt %s | %s' % (b, R2)], v)
            if abs(x / e) > big[0]:
                big = (abs(x / e), v, b)
    N['wptPyTwoBinMaxPull'] = '%.1f' % big[0]
    for p in ['Re_rho_pm', 'Re_D']:
        pulls = [(abs(x / e), v) for v in PYTHIA[1:]
                 for x, e in [shiftOf(rows['hp_pt 200-450 | %s' % R2], v, p)]]
        N['wptPyHighMaxPull' + PMAC[p]], N['wptPyHighMaxName' + PMAC[p]] = '%.1f' % max(pulls)[0], max(pulls)[1]
    pulls = reseedPulls(rows, (R1, R2))
    if abs(np.sqrt(np.mean(pulls ** 2)) - A['control']['rms']) > 1e-6:
        raise SystemExit('reseed pulls: rms %.4f, the result file says %.4f' % (np.sqrt(np.mean(pulls ** 2)),
                                                                                A['control']['rms']))
    N['wptPyTwoBinMaxName'] = big[1]
    N['wptPyTwoBinMaxBin'] = BINTEX[big[2]]
    put(N, 'wptPyTwoBinMax', *shiftOf(rows['hp_pt %s | %s' % (big[2], R2)], big[1]))
    for b, m in BINS:
        r2 = rows['hp_pt %s | %s' % (b, R2)]
        r1 = rows['hp_pt %s | %s' % (b, R1)]
        hp = rows['hp_pt %s | %s' % (b, HP)]
        thp = rows['hp_pt %s | T_hp' % b]
        for v in VARS:
            put(N, 'wptRtwo%s%s' % (VMAC[v], m), *shiftOf(r2, v))
            put(N, 'wptTruth%s%s' % (VMAC[v], m), *shiftOf(hp, v))
            put(N, 'wptRone%s%s' % (VMAC[v], m), *shiftOf(r1, v))
            for p in ['Re_rho_pm', 'Re_D']:
                put(N, 'wptRtwo%s%s%s' % (VMAC[v], PMAC[p], m), *shiftOf(r2, v, p))
            if v != 'P1':
                put(N, 'wptRtwo%sVsPone%s' % (VMAC[v], m), *shiftOf(r2, v, ref=True))
                for q in ['Re_rho_pm', 'Re_D']:
                    put(N, 'wptRtwo%sVsPone%s%s' % (VMAC[v], PMAC[q], m), *shiftOf(r2, v, q, ref=True))
            # estimator part: R2 minus the truth set on the same events, error from the replica differences
            put(N, 'wptEstPart%s%s' % (VMAC[v], m), *r2['minusTruthSet']['t1r' + v]['rho_00'])
        put(N, 'wptThpPsix' + m, *shiftOf(thp, 'P6'))
        for w, wm, _ in WEIGHTS:
            put(N, 'wptRtwo%s%s' % (wm, m), *shiftOf(r2, w))
            put(N, 'wptRone%s%s' % (wm, m), *shiftOf(r1, w))
            put(N, 'wptTruth%s%s' % (wm, m), *shiftOf(hp, w))
            put(N, 'wptEstPart%s%s' % (wm, m), *r2['minusTruthSet'][w]['rho_00'])
    N['wptPredFsrHalfLo'], N['wptPredFsrHalfHi'] = ('+%.3f' % PRED[k] for k in ('fsrHalfLo', 'fsrHalfHi'))
    N['wptPredFsrTwoLo'], N['wptPredFsrTwoHi'] = ('%.3f' % PRED[k] for k in ('fsrTwoLo', 'fsrTwoHi'))
    N['wptPredFsrTol'] = '%d' % PRED['fsrTol']
    tol = PRED['fsrTol'] / 100
    N['wptPredFsrHalfLoTol'] = '+%.3f' % (PRED['fsrHalfLo'] * (1 - tol))
    N['wptPredFsrHalfHiTol'] = '+%.3f' % (PRED['fsrHalfHi'] * (1 + tol))
    N['wptPredFsrTwoLoTol'] = '%.3f' % (PRED['fsrTwoLo'] * (1 - tol))
    N['wptPredFsrTwoHiTol'] = '%.3f' % (PRED['fsrTwoHi'] * (1 + tol))
    # P5: the card's two charges combined by inverse variance, with the card's +-50% allowance as for FSR
    wv = [1 / e ** 2 for _, e in (PRED['pFivePlus'], PRED['pFiveMinus'])]
    p5 = sum(w * x for w, (x, _) in zip(wv, (PRED['pFivePlus'], PRED['pFiveMinus']))) / sum(wv)
    p5Err = 1 / math.sqrt(sum(wv))
    N['wptPredPfive'], N['wptPredPfiveErr'] = '+%.3f' % p5, '%.3f' % p5Err
    p5Lo, p5Hi = p5 * (1 - PRED['fsrTol'] / 100), p5 * (1 + PRED['fsrTol'] / 100)
    N['wptPredPfiveLo'], N['wptPredPfiveHi'] = '+%.3f' % p5Lo, '+%.3f' % p5Hi
    # FSR shifts against the predicted ranges widened by the allowance: distance outside the range in sigma
    tol = PRED['fsrTol'] / 100
    ranges = {'w:fsrdefhi': (PRED['fsrHalfLo'] * (1 - tol), PRED['fsrHalfHi'] * (1 + tol)),
              'w:fsrdeflo': (PRED['fsrTwoHi'] * (1 + tol), PRED['fsrTwoLo'] * (1 - tol))}
    for w, wm, _ in WEIGHTS[:2]:
        for b, m in BINS[1:3]:
            x, e = shiftOf(rows['hp_pt %s | %s' % (b, R2)], w)
            lo, hi = ranges[w]
            N['wpt%sOut%s' % (wm, m)] = '%.1f' % (max(lo - x, x - hi, 0) / e)
    for b, m in BINS[1:3]:
        # distance outside the widened range, in the shift's and the prediction's errors combined
        x, e = shiftOf(rows['hp_pt %s | %s' % (b, R2)], 'P5')
        N['wptPfiveVsPred' + m] = '%.1f' % (max(p5Lo - x, x - p5Hi, 0) / math.hypot(e, p5Err))
        x, e = rows['hp_pt %s | %s' % (b, R2)]['minusTruthSet']['t1rP5']['rho_00']
        N['wptEstPfiveVsPred' + m] = '%.1f' % (max(p5Lo - x, x - p5Hi, 0) / math.hypot(e, p5Err))


def reportInformation(R, N):
    B = R['information']
    b = B['boosted']['boosted 200-450']
    N['wptInfoBoostedCand'] = '{:,}'.format(b['candidates']).replace(',', '\\,')
    sets = [(k, k.replace(' (round 4)', '').replace(' n=1', ' $n=1$')) for k in b['sets']]
    trows = ['%s & %s \\\\' % (label, ' & '.join('%.2f' % b['sets'][k]['eps'][p] for p in EVEN)) for k, label in sets]
    trows.append('\\midrule')
    trows.append('$\\sigma$ at the bound & %s \\\\' % ' & '.join('%.4f' % b['bound'][p] for p in EVEN))
    trows.append('$\\sigma$ at the parton level & %s \\\\' % ' & '.join('%.4f' % b['parton'][p] for p in EVEN))
    trows.append('$I_\\mathrm{bound}/I_\\mathrm{parton}$ & %s \\\\' % ' & '.join('%.2f' % b['boundOverParton'][p]
                                                                               for p in EVEN))
    anNumbers.writeTable('wp3_table_info_boosted.tex', 'lccccc', 'Estimator set & ' + ' & '.join(PTEX[p] for p in EVEN)
                         + ' \\\\', trows, __file__)
    nom = b['sets']['one-point, jet axis (nominal)']['eps']
    for p in ['rho_00', 'Re_rho_pm', 'Re_D']:
        N['wptEpsNom' + PMAC[p]] = '%.2f' % nom[p]
        N['wptBoundPartonBoosted' + PMAC[p]] = '%.2f' % b['boundOverParton'][p]
    N['wptBoundPartonBoostedPct'] = '%.0f' % (100 * b['boundOverParton']['rho_00'])
    comb = [b['sets'][k]['eps'][p] for k in b['sets'] if '+' in k for p in ['rho_00']]
    N['wptEpsCombMin'], N['wptEpsCombMax'] = '%.2f' % min(comb), '%.2f' % max(comb)
    # truth harmonics and the conditional bound, both categories
    harm, cond = [], []
    cats = [b] + [B['resolved']['hp_pt ' + x] for x, _ in BINS]
    for c in cats:
        harm += [c['sets'][HP]['eps'][p] for p in EVEN]
        cond += [(c['boundConditional'][p] / c['bound'][p]) ** 2 - 1 for p in EVEN]
    epsAll = [c['sets'][k]['eps'][p] for c in cats for k in c['sets'] for p in EVEN]
    N['wptHarmMin'], N['wptHarmMax'] = '%.2f' % min(harm), '%.2f' % max(harm)
    N['wptEpsMaxAll'] = '%.3f' % max(epsAll)
    N['wptCondMaxPct'] = '%.0f' % math.ceil(100 * max(cond))
    for k in ('epsROneMid', 'boundPartonLo', 'boundPartonHi'):
        N['wptPred' + k[0].upper() + k[1:]] = '%g' % PRED[k]
    # resolved per bin
    trows = []
    for x, m in BINS:
        c = B['resolved']['hp_pt ' + x]
        for k, label in [(R2, 'R2'), (R1, 'R1'), (HP, 'truth set')]:
            trows.append('%s & %s & %s \\\\' % (BINTEX[x] if k == R2 else '', label,
                                                ' & '.join('%.2f' % c['sets'][k]['eps'][p] for p in EVEN)))
            if k in (R1, R2):
                N['wptEps%s%s' % (SETMAC[label], m)] = '%.2f' % c['sets'][k]['eps']['rho_00']
        trows.append(' & $I_\\mathrm{bound}/I_\\mathrm{parton}$ & %s \\\\' %
                     ' & '.join('%.2f' % c['boundOverParton'][p] for p in EVEN))
        trows.append('\\addlinespace')
        N['wptBoundPartonRes' + m] = '%.2f' % c['boundOverParton']['rho_00']
    anNumbers.writeTable('wp3_table_info_resolved.tex', 'llccccc', '$\\pt(W_\\mathrm{had})$ [GeV] & & ' +
                         ' & '.join(PTEX[p] for p in EVEN) + ' \\\\', trows[:-1], __file__)
    # decomposition of the boosted ratio (quick mode)
    d = B['decompose']['boosted 200-450']
    N['wptDecStride'] = '%d' % B['meta']['runs']['decompose']['quickStride']
    put(N, 'wptDecRatio', *d['boundOverParton']['rho_00'], sign=False, pull=False)
    put(N, 'wptDecYield', *d['yieldFraction']['rho_00'], sign=False, pull=False)
    for p in ['rho_00', 'Re_rho_pm', 'Re_D']:
        put(N, 'wptDecPerEvent' + PMAC[p], *d['perEvent'][p], sign=False, pull=False)
        put(N, 'wptDecModel' + PMAC[p], *d['effCosModel'][p], sign=False, pull=False)
        put(N, 'wptDecDiff' + PMAC[p], *d['perEvent minus effCosModel'][p], pull=False)
    N['wptDecDiffPctRhoZero'] = '%.0f' % (100 * -d['perEvent minus effCosModel']['rho_00'][0] /
                                          d['effCosModel']['rho_00'][0])
    N['wptDecDiffPullRhoZero'] = '%.0f' % abs(d['perEvent minus effCosModel']['rho_00'][0] /
                                              d['perEvent minus effCosModel']['rho_00'][1])
    N['wptDecInJetA'] = '%.2f' % d['perEvent inJet0.8 dRb']['rho_00'][0]
    N['wptDecPerEventRhoZeroTwo'] = '%.2f' % d['perEvent']['rho_00'][0]
    put(N, 'wptDecInJetPred', *d['predicted inJet0.8 dRb']['rho_00'], sign=False, pull=False)
    trows = []
    for key, mac, label in [('inJet0.8 dRb', 'EightB', 'both quarks within $\\Delta R=0.8$ of the $W$, $b$ beyond'),
                            ('inJet0.8', 'Eight', 'both quarks within $\\Delta R=0.8$ of the $W$'),
                            ('inJet1.2', 'Twelve', 'both quarks within $\\Delta R=1.2$'),
                            ('inJet1.5', 'Fifteen', 'both quarks within $\\Delta R=1.5$'),
                            ('resolved', 'Res', 'resolved pair'),
                            ('inJet0.8 or resolved', 'EightOrRes', '$\\Delta R=0.8$ or resolved pair')]:
        f = d['fraction ' + key]['rho_00'][0]
        a = [d['perEvent ' + key][p][0] for p in ['rho_00', 'Re_rho_pm', 'Re_D']]
        trows.append('%s & %.2f & %s & %.2f \\\\' % (label, f, ' & '.join('%.2f' % x for x in a), f * a[0]))
        N['wptCone%sF' % mac] = '%.2f' % f
        N['wptCone%sA' % mac] = '%.2f' % a[0]
        N['wptCone%sProd' % mac] = '%.2f' % (f * a[0])
    N['wptConeGain'] = '%.1f' % (d['perEvent inJet1.5']['rho_00'][0] / d['perEvent inJet0.8']['rho_00'][0])
    # share of the W bosons with both quarks within 0.8 whose b of the same top lies within 0.8 as well
    N['wptConeBInsidePct'] = '%.0f' % (100 * (1 - d['fraction inJet0.8 dRb']['rho_00'][0] /
                                              d['fraction inJet0.8']['rho_00'][0]))
    anNumbers.writeTable('wp3_table_cones.tex', 'lccccc', 'Parton-level requirement & $f$ & $a(\\rhoz)$ & '
                         '$a(\\Re\\rho_{+-})$ & $a(\\Re D)$ & $f\\,a(\\rhoz)$ \\\\', trows, __file__, resize=True)


def reportCalibration(R, N):
    C = R['calibration']
    C1 = C['C1']
    cuts = C1['meta']['cuts']
    for k in cuts:
        N['wptCut' + k[0].upper() + k[1:]] = '%g' % cuts[k]
    w = C1['weights']
    N['wptNlheCalib'] = '{:,}'.format(w['n']).replace(',', '\\,')
    N['wptWeightMeanZero'], N['wptWeightMeanHalf'] = ('%.5f' % x for x in w['meanWeight'][:2])
    N['wptNeffZero'], N['wptNeffHalf'] = ('%.2f' % x for x in w['nEffOverN'][:2])
    for k, m in [('0', 'Zero'), ('0.5', 'Half'), ('1', 'One')]:
        t = C1['correlationTest'][k]
        N['wptCorrChi' + m] = '%.1f' % t['chi2']
        N['wptCorrP' + m] = pval(t['p'])
    N['wptCorrNdf'] = '%d' % C1['correlationTest']['1']['ndf']
    nofid = [v for k, v in C1['null']['meas'].items() if '_nofid|' in k]
    N['wptNullMeasN'] = '%d' % len(nofid)
    N['wptNullMeasPMin'] = pval(min(v['p'] for v in nofid))
    N['wptNullMeasPMax'] = pval(max(v['p'] for v in nofid))
    predF = C1['null']['predF']
    exact = [v['maxAbs'] for k, v in predF.items() if '_nofid|0|' in k]
    N['wptPredFExact'] = anNumbers.power10(max(exact))
    nz = [v['p'] for k, v in predF.items() if '_nofid|' in k and '|0|' not in k]
    N['wptPredFPMin'], N['wptPredFPMax'] = pval(min(nz)), pval(max(nz))
    fid = predF['-1|all|0.5|rho_00']
    N['wptPredFFidChi'] = '%.0f' % fid['chi2']
    N['wptPredFFidNdf'] = '%d' % fid['ndf']
    mi = [v['p'] for v in C1['modeIndependence'].values()]
    N['wptModePMin'], N['wptModePMax'] = pval(min(mi)), pval(max(mi))
    N['wptMeasPredPMin'] = pval(min(v['p'] for v in C1['measVsPred'].values()))
    # the partner cuts per bin of the W+ (W-) pT: estimator (b), lab frame, kappa = 1
    edges = C1['meta']['binnings']['pt']
    labels = ['%g--%g' % (edges[i], edges[i + 1]) if np.isfinite(edges[i + 1]) else '$>%g$' % edges[i]
              for i in range(len(edges) - 1)]
    macs = ['Low', 'Mid', 'Three', 'High', 'Top']
    trows = []
    reDmax = 0.0
    for ch, chtex, chm in [('+1', '$W^+$', 'Plus'), ('-1', '$W^-$', 'Minus')]:
        s = C1['states'][ch + '|lab|pred|pt']
        trows.append('\\multicolumn{6}{l}{%s} \\\\' % chtex)
        for i, lab in enumerate(labels):
            vals = []
            for key in ['delta_H|1', 'delta_L|1', 'irreducible|1', 'spinPart|irreducible', 'irreducible|0']:
                x, e = s[key]['value'][i][0], s[key]['sigma'][i][0]
                vals.append(cell(x, e))
                mac = {'irreducible|1': 'Irr', 'spinPart|irreducible': 'Spin', 'irreducible|0': 'Kin'}.get(key)
                if mac:
                    put(N, 'wpt%s%s%s' % (mac, chm, macs[i]), x, e)
            if np.isfinite(edges[i + 1]):
                reDmax = max(reDmax, abs(s['irreducible|1']['value'][i][3]))
            trows.append('\\quad %s & %s \\\\' % (lab, ' & '.join(vals)))
    N['wptIrrReDMax'] = '%.3f' % reDmax
    N['wptHighEdge'] = '%g' % edges[-2]
    anNumbers.writeTable('wp3_table_calib_pt.tex', 'lccccc', '$\\pt(W)$ [GeV] & $\\delta_H$ & $\\delta_L$ & '
                         '$\\rho_H-\\rho_L$ & spin-correlation part & kinematic part ($\\kappa=0$) \\\\', trows,
                         __file__, resize=True)
    irr = [abs(C1['states'][ch + '|lab|pred|pt']['irreducible|1']['value'][i][0])
           for ch in ('+1', '-1') for i in range(len(labels) - 1)]
    N['wptIrrBelowMax'] = '%.4f' % max(irr)
    # C2
    C2 = C['C2']
    L1, L3 = C2['L100'], C2['L300']
    N['wptCalBins'] = '%d' % L1['bins']
    N['wptCalQ'] = '%d' % L1['nParameters']
    N['wptCalObs'] = '%d' % L1['nObservations']
    N['wptCalLeverage'] = '%.3f' % L1['leverageSum']
    N['wptCalInSample'] = '%.2f' % math.sqrt(L1['nParameters'] / L1['nObservations'])
    N['wptCalRatioMedMin'] = '%.2f' % min(L1['ratioCalLooMedian'])
    N['wptCalRatioMedMax'] = '%.2f' % max(L1['ratioCalLooMedian'])
    N['wptCalRatioMaxMin'] = '%.2f' % min(L1['ratioCalLooMax'])
    N['wptCalRatioMaxMax'] = '%.2f' % max(L1['ratioCalLooMax'])
    N['wptCalStateMean'] = '%.3f' % L1['stateMean'][0]
    g = C1['meta']['grid']
    N['wptGridPt'] = ', '.join('%g' % x for x in g[0][:-1])
    N['wptGridY'] = ', '.join('%g' % x for x in g[1])
    N['wptGridMtt'] = ', '.join('%g' % x for x in g[2][:-1])
    sM = np.array(L1['sigmaM'])
    im = [2, 4]
    re = [0, 1, 3]
    N['wptSigMImMin'], N['wptSigMImMax'] = '%.1f' % sM[:, im].min(), '%.1f' % sM[:, im].max()
    N['wptSigMReMin'], N['wptSigMReMax'] = '%.2f' % sM[:, re].min(), '%.1f' % sM[:, re].max()
    a1, a3 = L1['absorbed'], L3['absorbed']
    trows = []
    for i, p in enumerate(EVEN):
        trows.append('%s & %.4f & %.4f & %.4f & $%s$ & $%s$ & %.4f (%.4f) \\\\' % (
            PTEX[p], L1['sigmaCalLooMedian'][i], L1['sigmaAtMean'][i], L3['sigmaAtMean'][i],
            pm(a1['irreducible']['atMean'][i], a1['irreducible']['atMeanSigma'][i], dec=4),
            pm(a1['spinPart']['atMean'][i], a1['spinPart']['atMeanSigma'][i], dec=4),
            L1['residualMax'][i], L1['residualMaxNoiseOnly']['median'][i]))
        N['wptCalLoo' + PMAC[p]] = '%.4f' % L1['sigmaCalLooMedian'][i]
        N['wptCalLooThree' + PMAC[p]] = '%.4f' % L3['sigmaCalLooMedian'][i]
        N['wptCalMean' + PMAC[p]] = '%.4f' % L1['sigmaAtMean'][i]
        N['wptCalMeanThree' + PMAC[p]] = '%.4f' % L3['sigmaAtMean'][i]
        put(N, 'wptAbs' + PMAC[p], a1['irreducible']['atMean'][i], a1['irreducible']['atMeanSigma'][i], dec=4)
        put(N, 'wptAbsSpin' + PMAC[p], a1['spinPart']['atMean'][i], a1['spinPart']['atMeanSigma'][i], dec=4)
        N['wptResMax' + PMAC[p]] = '%.4f' % L1['residualMax'][i]
        N['wptResNoise' + PMAC[p]] = '%.4f' % L1['residualMaxNoiseOnly']['median'][i]
        N['wptResNoiseQ' + PMAC[p]] = '%.4f' % L1['residualMaxNoiseOnly']['q95'][i]
        N['wptMeasMedThree' + PMAC[p]] = '%.3f' % L3['sigmaMeasMedian'][i]
    for i, p in [(0, 'rho_00'), (3, 'Re_D')]:
        N['wptAbsBinMin' + PMAC[p]] = '%+.4f' % a1['irreducible']['binMin'][i]
        N['wptAbsBinMax' + PMAC[p]] = '%+.4f' % a1['irreducible']['binMax'][i]
    N['wptAbsOverMeanThree'] = '%.1f' % (a1['irreducible']['atMean'][0] / L3['sigmaAtMean'][0])
    anNumbers.writeTable('wp3_table_calib_fit.tex', 'lcccccc',
                         'Parameter & $\\sigma_\\mathrm{cal}$, bin left out & \\multicolumn{2}{c}{'
                         '$\\sigma(\\delta c+M\\bar t)$} & \\multicolumn{2}{c}{part of $\\delta_b$ absorbed at $\\bar t$}'
                         ' & largest residual \\\\\n\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}\n'
                         ' & 100\\fbinv & 100\\fbinv & 300\\fbinv & $\\rho_H-\\rho_L$ & spin-correlation part &'
                         ' (noise only) \\\\', trows, __file__, resize=True)
    P3 = C['C2ptBelow300']['L100']
    N['wptCalBinsBelow'] = '%d' % P3['bins']
    for i, p in [(0, 'rho_00'), (3, 'Re_D')]:
        put(N, 'wptAbsBelow' + PMAC[p], P3['absorbed']['irreducible']['atMean'][i],
            P3['absorbed']['irreducible']['atMeanSigma'][i], dec=4)


def reportTop(R, N):
    T = R['top']
    rows = T['rows']
    for b, m in BINS:
        bb = T['bins']['hp_pt ' + b]
        N['wptTopRgen' + m] = '%.4f' % bb['rGen'][1]
        r = rows['hp_pt %s | %s' % (b, T2)]
        N['wptTopSig' + m] = '%.4f' % r['sigma']['rho_00']
        N['wptTopTmpl' + m] = '%.4f' % r['sigmaTemplate']['rho_00']
    c = T['control']
    N['wptTopNullN'] = '%d' % c['values']
    N['wptTopNullRms'] = '%.2f' % c['rms']
    N['wptTopNullBandLo'], N['wptTopNullBandHi'] = ('%.2f' % x for x in c['nullRms95'])
    N['wptTopNullMax'] = '%.1f' % c['maxAbs']
    q = T['plants']['t1rP1@rho_00:0.02:hp']
    N['wptTopPlantRms'] = '%.2f' % q['rms']
    N['wptTopPlantBandLo'], N['wptTopPlantBandHi'] = ('%.2f' % x for x in q['nullRms95'])
    N['wptTopPermutedRms'] = '%.0f' % T['plants']['t1rP1@rho_00:0.02:permuted']['rms']
    rec = []
    for b, m in BINS:
        r = rows['hp_pt %s | %s' % (b, T2)]
        x1 = r['shift']['t1rP1']['rho_00']
        xp = r['shift']['t1rP1@rho_00:0.02:hp']['rho_00']
        rec.append(xp - x1)
    N['wptTopRecMin'], N['wptTopRecMax'] = '%.4f' % min(rec), '%.4f' % max(rec)
    trows = []
    pyMax, beyond = 0.0, []
    for v, label in [(v, v) for v in VARS] + [(w, label) for w, _, label in WEIGHTS]:
        cells = []
        for b, m in BINS:
            r = rows['hp_pt %s | %s' % (b, T2)]
            x, e = shiftOf(r, v)
            cells.append(cell(x, e))
            put(N, 'wptTop%s%s' % (VMAC.get(v) or dict((w, wm) for w, wm, _ in WEIGHTS)[v], m), x, e)
            if v in PYTHIA[1:] and b != '0-100':
                pyMax = max(pyMax, abs(x))
                if abs(x / e) > TOP_PULL:
                    beyond.append((abs(x / e), v, b, x, e))
            if v in VARS and v != 'P1':
                put(N, 'wptTop%sVsPone%s' % (VMAC[v], m), *shiftOf(r, v, ref=True))
        trows.append('%s & %s \\\\' % (label, ' & '.join(cells)))
        if v == 'H1':
            trows.append('\\addlinespace')
    N['wptTopPyMax'] = '%.3f' % pyMax
    # the shower weights in the top frame: truth set (selection part), estimator part (T2 minus the truth set, replica
    # differences) and the raw hard-process rho_00 of the selected candidates (T_hp)
    for b, m in BINS:
        t2, hp, thp = (rows['hp_pt %s | %s' % (b, k)] for k in (T2, HP, 'T_hp'))
        for w, wm, _ in WEIGHTS:
            put(N, 'wptTopTruth%s%s' % (wm, m), *shiftOf(hp, w))
            put(N, 'wptTopEst%s%s' % (wm, m), *t2['minusTruthSet'][w]['rho_00'])
            put(N, 'wptTopThp%s%s' % (wm, m), *shiftOf(thp, w))
    N['wptTopPull'] = '%.1f' % TOP_PULL
    where = {'100-200': 'in 100--200\\GeV{}', '200-450': 'in 200--450\\GeV{}', '0-450': 'inclusively'}
    items = ['%s %s ($%s$, $%.1f\\sigma$)' % (v, where[b], pm(x, e), p) for p, v, b, x, e in sorted(beyond, reverse=True)]
    N['wptTopPyBeyond'] = (', '.join(items[:-1]) + ' and ' + items[-1]) if len(items) > 1 else (items[0] if items else 'none')
    anNumbers.writeTable('wp3_table_top.tex', 'lcccc', 'Variation & ' + ' & '.join('%s GeV' % BINTEX[b]
                                                                                  for b, _ in BINS) + ' \\\\',
                         trows, __file__, resize=True)
    # the floor uses the higher-order shift computed from its inputs (LO with a massless b, as the samples follow it);
    # the card's rounder value is kept as the prediction
    higher = float(ttspin.wHelicityFractions(MT, MW)[1]) - F0_HIGHER
    floor = math.hypot(higher, PRED['recoilTop'])
    N['wptPredHigherOrder'] = '%.3f' % higher
    N['wptPredHigherOrderCard'] = '%.3f' % PRED['higherOrder']
    N['wptPredRecoilTop'] = '%.4f' % PRED['recoilTop']
    N['wptTopFloor'] = '%.3f' % floor
    x = rows['hp_pt 0-450 | %s' % T2]['shift']['t1rH1']['rho_00']
    N['wptTopHoneOverFloor'] = '%.1f' % abs(x / floor)
    # bins in which H1 moves the top-frame T2 by more (less) than the laboratory-frame R2
    more, less = [], []
    for b, m in BINS:
        t = abs(rows['hp_pt %s | %s' % (b, T2)]['shift']['t1rH1']['rho_00'])
        r = abs(R['resolved']['rows']['hp_pt %s | %s' % (b, R2)]['shift']['t1rH1']['rho_00'])
        (more if t > r else less).append('inclusively' if b == '0-450' else 'in %s\\GeV{}' % BINTEX[b])
    N['wptTopHoneMoreBins'] = ' and '.join(more)
    N['wptTopHoneLessBins'] = ' and '.join(less)


def reportMassless(R, N):
    """The check of the R1 cause: R1m-R2m, R2m-R2 and R1-R2 in rho_00 with both jets made massless."""
    D = R['massless']['differences']
    keys = [('w:fsrdefhi', 'FsrHalf'), ('w:fsrdeflo', 'FsrTwo'), ('t1rP5', 'Pfive'), ('t1rH0', 'Hzero')]
    pairs = [('R1m:R2m', 'RonemRtwom'), ('R2m:R2', 'RtwomRtwo'), ('R1:R2', 'RoneRtwo')]
    others = []
    for b, m in BINS:
        for pair, pm_ in pairs:
            for k, km in keys:
                x, e = D['hp_pt %s | %s' % (b, pair)][k]['rho_00']
                put(N, 'wptMl%s%s%s' % (pm_, km, m), x, e, dec=max(4, decOf(e)))
                if pair == 'R1m:R2m' and not (k == 't1rH0' and m == 'Low'):
                    others.append(abs(x))
    N['wptMlOtherMax'] = num(max(others), 4)


def reportMatched(R, N):
    """R2 rho_00 on the candidates matched to the LHE quarks: shift = selection part (truth set) + estimator part."""
    A = R['matched']
    rows = A['rows']
    for b, m in BINS:
        r2, hp = rows['hp_pt %s | %s' % (b, R2)], rows['hp_pt %s | %s' % (b, HP)]
        for v in ['P6', 'H0', 'H1']:
            put(N, 'wptMt%s%s' % (VMAC[v], m), *shiftOf(r2, v))
            put(N, 'wptMtSel%s%s' % (VMAC[v], m), *shiftOf(hp, v))
            put(N, 'wptMtEst%s%s' % (VMAC[v], m), *r2['minusTruthSet']['t1r' + v]['rho_00'])
            N['wptMtFrac%s%s' % (VMAC[v], m)] = '%.2f' % A['bins']['hp_pt ' + b]['matchedOf']['t1r' + v][1]


def reportNoinfo(R, N):
    """Precision per 100 fb^-1 of R2 with the azimuth randomised (no information on the azimuthal parameters) and
    with the planted defect (azimuth turned within 0.1, which must keep the information)."""
    rows = R['noinfo']['rows']
    az = ['Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D']
    dev, finite = 0.0, []
    for b, m in BINS:
        ref = rows['hp_pt %s | %s' % (b, R2)]['sigma']
        rnd = rows['hp_pt %s | R2, azimuth randomised' % b]['sigma']
        pl = rows['hp_pt %s | R2, azimuth turned within 0.1 (planted defect)' % b]['sigma']
        N['wptNiRhoZero' + m] = num(rnd['rho_00'], 4 if rnd['rho_00'] < 0.01 else 2)
        N['wptNiRhoZeroRef' + m] = num(ref['rho_00'], 4)
        finite += [(m, p, rnd[p], ref[p]) for p in az if math.isfinite(rnd[p])]
        dev = max(dev, max(abs(pl[p] / ref[p] - 1) for p in EVEN))
    N['wptNiPlantMaxPct'] = '%.0f' % math.ceil(100 * dev)
    N['wptNiFiniteN'] = '%d' % len(finite)
    for m, p, x, r in finite:
        N['wptNi%s%s' % (PMAC[p], m)] = '%.2f' % x
        N['wptNi%s%sRatio' % (PMAC[p], m)] = '%.0f' % (x / r)


def reportTopb(R, N):
    """C3 check: the top-frame dijet angles with the top from the true-b jet (T2bj) and the true top (T2t), their
    differences to T2 (errors from the replica differences), and the P1 null and +0.02 plant of the new sets."""
    C = R['topb']
    rows, D = C['rows'], C['differences']
    sets = {'Rec': T2, 'True': 'T2t dijet decay angles, true top', 'Bjet': 'T2bj dijet decay angles, top from the true-b jet'}
    rec = []
    for b, m in BINS:
        for sm, name in sets.items():
            r = rows['hp_pt %s | %s' % (b, name)]
            for v in ['H0', 'H1']:
                put(N, 'wptTb%s%s%s' % (sm, VMAC[v], m), *shiftOf(r, v))
            rec.append(r['shift']['t1rP1@rho_00:0.02:hp']['rho_00'] - r['shift']['t1rP1']['rho_00'])
        hp = rows['hp_pt %s | %s' % (b, HP)]
        for v in ['H0', 'H1']:
            put(N, 'wptTbTruth%s%s' % (VMAC[v], m), *shiftOf(hp, v))
            for d, dm in [('T2t:T2', 'TtMinusT'), ('T2bj:T2', 'TbjMinusT')]:
                put(N, 'wptTb%s%s%s' % (dm, VMAC[v], m), *D['hp_pt %s | %s' % (b, d)]['t1r' + v]['rho_00'])
    N['wptTbPlantMin'], N['wptTbPlantMax'] = '%+.4f' % min(rec), '%+.4f' % max(rec)
    N['wptTbPlantRms'] = '%.2f' % C['plants']['t1rP1@rho_00:0.02:hp']['rms']
    N['wptTbNullRms'] = '%.2f' % C['control']['rms']
    N['wptTbNullBandLo'], N['wptTbNullBandHi'] = ('%.2f' % x for x in C['control']['nullRms95'])
    N['wptTbNullMax'] = '%.1f' % C['control']['maxAbs']


def figures(R):
    """The rho_00 shifts of R2 and the truth set per variation and bin, and the reseed pulls against a unit Gaussian."""
    import matplotlib.pyplot as plt
    from scipy import stats
    import anPaths
    import cmsplot
    cmsplot.style()
    rows = R['resolved']['rows']
    # Petroff 10 (arXiv:2107.02270): one colour per series, as in the boosted shift figure
    colors = {R2: '#3f90da', HP: '#94a4a2'}
    labels = {R2: 'R2, dijet decay angles', HP: 'truth set (hard-process harmonics)'}
    fig, axes = plt.subplots(3, 1, figsize=(14, 15), sharex=True)
    x = np.arange(len(VARS))
    for ax, (b, _) in zip(axes, BINS[:3]):
        ax.axhline(0, color='gray', lw=1)
        for i, s in enumerate((R2, HP)):
            y, e = zip(*[shiftOf(rows['hp_pt %s | %s' % (b, s)], v) for v in VARS])
            ax.errorbar(x + (i - 0.5) * 0.15, y, yerr=e, fmt='o' if s == R2 else 's', ms=5, color=colors[s],
                        label=labels[s])
        ax.set_ylabel(r'$\Delta\rho_{00}$ (variation $-$ P0)')
        cmsplot.legend(ax, handles=[], title=r'$p_{T}(W_\mathrm{had})$ %s GeV' % b.replace('-', '$-$'))
    axes[-1].set_xticks(x, VARS)
    axes[-1].set_xlabel('shower variation')
    fig.subplots_adjust(hspace=0.08, bottom=0.12)
    cmsplot.figureLabel(fig, [axes[0]])
    cmsplot.figureLegend(fig, axes[0], ncol=2, y=0.06)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'wp3_resolved_shifts'))
    # reseed null: P1 - P0 pulls of R1 and R2 (all bins and parameters)
    pulls = reseedPulls(rows, (R1, R2))
    edges = np.linspace(-4, 4, 17)
    n, _ = np.histogram(pulls, edges)
    centers = 0.5 * (edges[1:] + edges[:-1])
    lo, hi = stats.poisson.interval(0.6827, n)
    lo, hi = np.nan_to_num(lo), hi
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.errorbar(centers, n, yerr=[n - lo, hi - n], fmt='o', color='black',
                label='P1 $-$ P0, R1 and R2 (%d pulls)' % len(pulls))
    fine = np.linspace(-4, 4, 200)
    ax.plot(fine, len(pulls) * (edges[1] - edges[0]) * stats.norm.pdf(fine), color='#3f90da',
            label='unit Gaussian, same number')
    ax.set_xlabel('pull (shift / paired error)')
    ax.set_ylabel('Pulls / %.1f' % (edges[1] - edges[0]))
    ax.set_ylim(0, None)
    ax.text(0.03, 0.72, 'resolved tier 1, 4M events', transform=ax.transAxes, fontsize=16, va='top')
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'wp3_resolved_null'))


def report(R):
    N = {}
    reportResolved(R, N)
    reportMassless(R, N)
    reportMatched(R, N)
    reportNoinfo(R, N)
    reportTopb(R, N)
    reportInformation(R, N)
    reportCalibration(R, N)
    reportTop(R, N)
    figures(R)
    anNumbers.writeNumbers('numbers_wp3.tex', N, __file__)
    print('wrote numbers_wp3.tex (%d macros) and the wp3_table_*.tex' % len(N))


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='read the four WP3 result files, write result_wp3note')
    a = ap.parse_args()
    if a.compute:
        print('wrote ' + anResults.writeResult('wp3note', compute()))
        return
    R = anResults.readResult('wp3note')
    print('read %s: %s' % (anResults.location('result_wp3note.json'),
                           [(s['path'], s['sha256'][:12]) for s in R['meta']['samples']]))
    report(R)


if __name__ == '__main__':
    main()
