"""Studies D and E of work package WP3 (planning/wp3.md sections D and E, reviewed in
reviews/20261216-wp3-charge-binning.md), as Section 5.8 (the odd parameters) and the appendix on charge flow and
kinematic bins quote them:
(D) the rank-1 parameters (Delta, Re S, Im S) of the hadronic W from charge-weighted estimators, all eight parameters
    free, per W charge: the analysing power, the precision per 100 fb^-1 (boosted t1P0 200-450 GeV, resolved t1rP0 per
    bin of the LHE pT(W_had)), the controls and plants, the shower-weight shifts, the top-frame Delta of the resolved
    candidates (the in-situ calibration of the analysing power: transfer-form response in 40 cos theta bins, plants,
    pseudo-samples), and the precision of rho_00 with the odd parameters free against the even-only one;
(E) the even parameters per bin of pT(W_had), |y(W_had)| and m(tt) (resolved R2, boosted one-point nominal set): the
    precision per 100 fb^-1 and its ratio R to the 1/sqrt(N) scaling, the information ratio eps, the paired error of a
    shift and its factor f, the shifts of H0, H1, P5, P6 (and, resolved m(tt), the FSR weights) per bin, the nulls and
    plants, the known answer (the inclusive shift rebuilt from the bins) and the event-share combination, and the
    boosted read of the resolved sample against the boosted sample.
The numbers that rest on offline analyses of the study's scratch outputs (the Jacobian of the even estimators in the
odd parameters, the flavour split, the noise-whitened eigenvalues, the held-response run, further pseudo-sample
partitions) are quoted with provenance (provenance_wp3.yaml), not generated here.

Two steps:
    python3 make_wp3de.py --compute   analysis: reads result_wp3_charge.json (chargeRead.py combine) and
                                      result_wp3_binning.json (binningSummary.py), records their sha256 and repackages
                                      them into result_wp3de.json (seconds, local; no record is read)
    python3 make_wp3de.py             report: tables and macros from result_wp3de.json (seconds)
Environment: mambaforge dev (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: analysis: result_wp3_charge.json, result_wp3_binning.json from anResults.RESULTS or $VPOL_RESULTS. Report:
result_wp3de.json (anResults.readResult).
The predictions of the method cards, written before the runs, and the cells the study withdrew are constants below,
with their source lines in planning/wp3.md.
Known-answer check (asserted, to half a unit of the last digit wp3.md prints): wp3.md:868-869 (boosted sigma per
100 fb^-1 of Delta / Re S / Im S, kappa = 0.3, and of Delta, declustering), :854 (resolved inclusive sigma(Delta) 0.049
and 0.065), :795 (top-frame sigma(Delta) 0.048 and 0.053), :799-800 (top-frame plant recovered by the charge set,
inclusive +0.0046 and -0.0035), :1077-1078 (resolved R2 sigma(rho_00) at 0-100 and 100-200 GeV, R at 0-100 and 300-450
GeV), :948 (FSR mu_R x 1/2, Re S of kappa = 0.3). Not reproduced from the file: the top-frame analysing power
0.008-0.020 of :794 (the file gives 0.008-0.027 over the three components, bins and charges) and the resolved plant
0.0200-0.0202 of :1116 (R2 gives 0.0198-0.0206 below 450 GeV; the truth set 0.0198-0.0202).
Outputs: analysis: result_wp3de.json (anResults.writeResult; meta.samples = the inputs with size and sha256);
report: numbers_wp3de.tex (macros \\cf<Quantity> for D, \\kb<Quantity> for E) and the tables
cf_table_{boosted,resolved,top,fsr}.tex, kb_table_{sigma,shifts}.tex.
"""
import argparse
import hashlib
import math
import os

import anNumbers
import anResults
from make_wp3 import num, pm, put

INPUTS = {'charge': 'charge', 'binning': 'binning'}
SETS_B = ['one-point + charge flow k=0', 'one-point + charge flow k=0.3', 'one-point + charge flow k=0.5',
          'one-point + charge flow k=1', 'declustering + subjet charge']
SETTEX = {'one-point + charge flow k=0': 'one-point + charge flow, $\\kappa=0$',
          'one-point + charge flow k=0.3': 'one-point + charge flow, $\\kappa=0.3$',
          'one-point + charge flow k=0.5': 'one-point + charge flow, $\\kappa=0.5$',
          'one-point + charge flow k=1': 'one-point + charge flow, $\\kappa=1$',
          'declustering + subjet charge': 'declustering + subjet charge',
          'truth: hard-process harmonics': 'truth set'}
TRUTH_B = 'truth: hard-process harmonics'
RES_SET = 'R2 + jet charge'
TOP_SET = 'T2 + jet charge, top frame'
TOP_TRUTH = 'truth: top-frame harmonics'
ODD = ['Delta', 'Re_S', 'Im_S']
CH = [('W+', 'Plus'), ('W-', 'Minus')]
RBINS = [('0-100', 'Low', '0--100'), ('100-200', 'Mid', '100--200'), ('200-450', 'High', '200--450'),
         ('0-450', 'All', '0--450')]
# Cells withdrawn by the study (wp3.md:918-926): the odd precisions rest on a Delta direction 1.2-2.1 times its
# template noise; for W+ kappa = 0.5 and 1 the two LHE-id halves leave Delta unconstrained, so sigma(rho_00) is withdrawn
# there too.
WITHDRAWN_ODD = {('W+', 'one-point + charge flow k=0.5'), ('W+', 'one-point + charge flow k=1'),
                 ('W-', 'one-point + charge flow k=0'), ('W-', 'one-point + charge flow k=0.5'),
                 ('W-', 'one-point + charge flow k=1')}
WITHDRAWN_RHO = {('W+', 'one-point + charge flow k=0.5'), ('W+', 'one-point + charge flow k=1')}
# The note applies the same rule to the resolved cells whose smallest noise-whitened eigenvalue is in that range
# (wp3.md:930-932, lam_resolved.txt): W- 0-100 GeV (1.55, the Delta direction) and W- 200-450 GeV (Re S 1.3, Im S 1.94).
WITHDRAWN_RES = {('0-100', 'W-'): ODD, ('200-450', 'W-'): ['Re_S', 'Im_S']}
PRED = {
    # D, wp3.md:739-742 (round 4, boosted, energy + charge flow) and :787-791 (prediction for the 4M run)
    'roundFourDeltaPlus': 0.51, 'roundFourDeltaMinus': 0.45, 'roundFourSLo': 0.08, 'roundFourSHi': 0.09,
    'chargeDeltaLo': 0.05, 'chargeDeltaHi': 0.1, 'pePct': 25,
    # E, wp3.md:1026-1027: the factor f of the paired shift error
    'fResLo': 0.9, 'fResHi': 1.4, 'fBstLo': 1.0, 'fBstHi': 1.3,
    # E, wp3.md:1067-1068: |rebuilt - inclusive| / sigma_incl with the reduced (tenth) models
    'knownQuick': 0.1,
}
# E, wp3.md:1009-1022: the predicted R per bin (resolved 0-100 and 100-200 GeV: A's values, reproduced exactly)
PRED_R = {('resolved', 'hp_pt 0-100'): '1.35', ('resolved', 'hp_pt 100-200'): '0.89',
          ('resolved', 'hp_pt 200-300'): '0.65--0.85', ('resolved', 'hp_pt 300-450'): '0.45--0.7',
          ('resolved', 'hp_absy 0-0.8'): '0.8--1.2', ('resolved', 'hp_absy 0.8-1.6'): '0.8--1.2',
          ('resolved', 'hp_absy 1.6-2.4'): '1.0--1.4', ('resolved', 'hp_mtt 0-400'): '1.2--1.4',
          ('resolved', 'hp_mtt 400-500'): '1.0--1.3', ('resolved', 'hp_mtt 500-700'): '0.85--1.1',
          ('resolved', 'hp_mtt 700-inf'): '0.65--0.9', ('boosted', 'hp_pt 200-300'): '1.0--1.15',
          ('boosted', 'hp_pt 300-450'): '0.8--0.95'}
PRED_R_BOOSTED_OTHER = '0.85--1.15'
# (macro, recorded value, decimals): planning/wp3.md line in the docstring
KNOWN = [('cfBstSigDeltaKthreeMin', 0.22, 2), ('cfBstSigDeltaKthreeMax', 0.27, 2),
         ('cfBstSigReSKthreeMin', 0.053, 3), ('cfBstSigReSKthreeMax', 0.056, 3),
         ('cfBstSigImSKthreeMin', 0.044, 3), ('cfBstSigImSKthreeMax', 0.047, 3),
         ('cfBstSigDeltaDeclMin', 0.19, 2), ('cfBstSigDeltaDeclMax', 0.23, 2),
         ('cfResSigDeltaAllPlus', 0.049, 3), ('cfResSigDeltaAllMinus', 0.065, 3),
         ('cfTopSigDeltaAllPlus', 0.048, 3), ('cfTopSigDeltaAllMinus', 0.053, 3),
         ('cfTopPlantAllPlus', 0.0046, 4), ('cfTopPlantAllMinus', -0.0035, 4),
         ('kbResSigPtLow', 0.0047, 4), ('kbResSigPtMid', 0.0033, 4), ('kbResRPtLow', 1.38, 2), ('kbResRPtHighA', 0.59, 2),
         ('cfFsrReSHalfPlus', -0.076, 3), ('cfFsrReSHalfMinus', 0.109, 3), ('cfBstSigRhoEven', 0.0089, 4),
         ('cfBstSigRhoMinusMax', 0.0277, 4)]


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
def finite(x):
    return x is not None and math.isfinite(x)


def rng(N, name, values, dec, sign=False):
    """Macros nameMin and nameMax."""
    N[name + 'Min'], N[name + 'Max'] = num(min(values), dec, sign), num(max(values), dec, sign)


def sigCell(x, dec=3):
    return '$%s$' % num(x, dec) if finite(x) else 'u.'


def reportBoosted(R, N):
    S = R['charge']['boosted lab']
    rows = S['rows']
    row = lambda c, s: rows['pt 200-450 | %s | %s' % (c, s)]
    lines = []
    for c, cm in CH:
        for s in SETS_B + [TRUTH_B]:
            r = row(c, s)
            sg, a = r['sigma'], r['analysing']['r']
            odd = ['--' if (c, s) in WITHDRAWN_ODD else sigCell(sg[p], 3 if s != TRUTH_B else 4) for p in ODD]
            tmpl = '--' if (c, s) in WITHDRAWN_ODD else sigCell(r['sigmaTemplate']['Delta'], 3)
            rho = '--' if (c, s) in WITHDRAWN_RHO else sigCell(sg['rho_00'], 4)
            ana = '' if s == TRUTH_B else '$%s$, $%s$, $%s$' % tuple(num(x, 3) for x in a)
            lines.append('$%s$ & %s & %s & %s & %s & %s \\\\' % (c.replace('-', '^-').replace('+', '^+'), SETTEX[s],
                                                                 ' & '.join(odd), tmpl, rho, ana))
        lines.append('\\addlinespace')
    anNumbers.writeTable('cf_table_boosted.tex', 'llcccccc', 'Charge & Set & $\\sigma(\\Delta)$ & $\\sigma(\\Re S)$ & '
                         '$\\sigma(\\Im S)$ & template $\\sigma(\\Delta)$ & $\\sigma(\\rhoz)$ & analysing power \\\\',
                         lines[:-1], __file__, resize=True)
    for c, cm in CH:
        g = S['bins']['pt 200-450 | %s' % c]['thetaGen']
        N['cfBstGenDelta' + cm], N['cfBstGenReS' + cm] = num(g[5], 2, True), num(g[6], 2, True)
        N['cfBstGenImSAbs' + cm] = num(abs(g[7]), 3)
        N['cfBstGenDeltaAbs' + cm] = num(abs(g[5]), 2)
    rng(N, 'cfBstTmplDelta', [row(c, s)['sigmaTemplate']['Delta'] for c, _ in CH for s in SETS_B
                              if (c, s) not in WITHDRAWN_ODD], 2)
    kept = lambda s, p: [row(c, s)['sigma'][p] for c, _ in CH if (c, s) not in WITHDRAWN_ODD]
    v = {}
    for p, pm_ in (('Delta', 'Delta'), ('Re_S', 'ReS'), ('Im_S', 'ImS')):
        for s, sm in (('one-point + charge flow k=0.3', 'Kthree'), ('declustering + subjet charge', 'Decl')):
            vals = kept(s, p)
            v['cfBstSig%s%sMin' % (pm_, sm)], v['cfBstSig%s%sMax' % (pm_, sm)] = min(vals), max(vals)
            rng(N, 'cfBstSig%s%s' % (pm_, sm), vals, 2 if p == 'Delta' else 3)
        N['cfBstSig%sKzeroPlus' % pm_] = num(row('W+', SETS_B[0])['sigma'][p], 2 if p == 'Delta' else 3)
    rng(N, 'cfBstSigDeltaTruth', [row(c, TRUTH_B)['sigma']['Delta'] for c, _ in CH], 3)
    # analysing power: Q_z with cos theta (kappa <= 0.5), Q_dip with sin theta cos/sin phi at kappa = 0.3, declustering
    N['cfBstRQzMax'] = num(max(abs(row(c, s)['analysing']['r'][0]) for c, _ in CH for s in SETS_B[:3]), 3)
    rng(N, 'cfBstRQdip', [x for c, _ in CH for x in row(c, SETS_B[1])['analysing']['r'][1:]], 3)
    rng(N, 'cfBstRDecl', [x for c, _ in CH for x in row(c, SETS_B[4])['analysing']['r']], 3)
    # rho_00 with the odd parameters free, against the even-only fit of the same events (binning read, both charges,
    # scaled to one charge)
    for c, cm in CH:
        vals = [row(c, s)['sigma']['rho_00'] for s in SETS_B if (c, s) not in WITHDRAWN_RHO]
        rng(N, 'cfBstSigRho' + cm, vals, 4)
        v['cfBstSigRho%sMax' % cm] = max(vals)
    for c, cm, s in (('W+', 'Plus', SETS_B[2]), ('W+', 'Plus', SETS_B[3])):
        N['cfBstSigRhoWithdrawn' + ('Kfive' if s == SETS_B[2] else 'Kone')] = num(row(c, s)['sigma']['rho_00'], 4)
    even = R['binning']['boosted']['hp_pt']['rows']['hp_pt 200-450']['one-point, jet axis (nominal)']['sigma']['rho_00']
    N['cfBstSigRhoEven'] = num(even * math.sqrt(2), 4)
    v['cfBstSigRhoEven'] = even * math.sqrt(2)
    N['cfBstSigRhoEvenBoth'] = num(even, 4)
    # FSR shifts of Delta and Re S of the sets kept for both charges, with the parts equal and opposite between the
    # charges (independent events: errors in quadrature)
    lines = []
    for s in (SETS_B[1], SETS_B[4]):
        for p, pt in (('Delta', '$\\Delta$'), ('Re_S', '$\\Re S$')):
            cells = []
            for w in ('w:fsrdefhi', 'w:fsrdeflo'):
                a, ea = row('W+', s)['shift'][w][p], row('W+', s)['shiftSigma'][w][p]
                b, eb = row('W-', s)['shift'][w][p], row('W-', s)['shiftSigma'][w][p]
                e = 0.5 * math.hypot(ea, eb)
                cells += ['$%s$' % pm(a, ea), '$%s$' % pm(b, eb), '$%s$' % pm(0.5 * (a + b), e),
                          '$%s$' % pm(0.5 * (b - a), e)]
            lines.append('%s & %s & %s \\\\' % (SETTEX[s], pt, ' & '.join(cells)))
    anNumbers.writeTable('cf_table_fsr.tex', 'llcccccccc',
                         ' & & \\multicolumn{4}{c}{FSR $\\mu_R\\times\\frac12$} & \\multicolumn{4}{c}{FSR $\\mu_R\\times2$} '
                         '\\\\\nSet & & $W^+$ & $W^-$ & same & opposite & $W^+$ & $W^-$ & same & opposite \\\\', lines, __file__,
                         resize=True)
    for w, wm in (('w:fsrdefhi', 'Half'), ('w:fsrdeflo', 'Two')):
        r = row('W-', SETS_B[1])
        put(N, 'cfFsrDelta%sMinus' % wm, r['shift'][w]['Delta'], r['shiftSigma'][w]['Delta'], dec=2)
        r = row('W-', SETS_B[4])
        put(N, 'cfFsrDeclDelta%sMinus' % wm, r['shift'][w]['Delta'], r['shiftSigma'][w]['Delta'], dec=2)
    for w, wm in (('w:fsrdefhi', 'Half'), ('w:fsrdeflo', 'Two')):
        p, m = row('W+', SETS_B[1]), row('W-', SETS_B[1])
        put(N, 'cfFsrDeltaSame' + wm, 0.5 * (p['shift'][w]['Delta'] + m['shift'][w]['Delta']),
            0.5 * math.hypot(p['shiftSigma'][w]['Delta'], m['shiftSigma'][w]['Delta']), dec=2)
    N['cfFsrDeclDeltaMaxPull'] = '%.1f' % max(abs(row(c, SETS_B[4])['shift'][w]['Delta'] /
                                                  row(c, SETS_B[4])['shiftSigma'][w]['Delta'])
                                              for c, _ in CH for w in ('w:fsrdefhi', 'w:fsrdeflo'))
    N['cfFsrDeltaHalfMinusOverSigma'] = '%.1f' % abs(row('W-', SETS_B[1])['shift']['w:fsrdefhi']['Delta'] /
                                                     row('W-', SETS_B[1])['sigma']['Delta'])
    for w, wm in (('w:fsrdefhi', 'Half'), ('w:fsrdeflo', 'Two')):
        for c, cm in CH:
            r = row(c, SETS_B[1])
            put(N, 'cfFsrReS%s%s' % (wm, cm), r['shift'][w]['Re_S'], r['shiftSigma'][w]['Re_S'], dec=3)
            v['cfFsrReS%s%s' % (wm, cm)] = r['shift'][w]['Re_S']
        put(N, 'cfFsrDeclReS' + wm, row('W+', SETS_B[4])['shift'][w]['Re_S'],
            row('W+', SETS_B[4])['shiftSigma'][w]['Re_S'], dec=3)
    # largest |shift / sigma| of the non-FSR weights over sets, charges and odd parameters (kept cells)
    N['cfBstNonFsrMaxPull'] = '%.1f' % max(
        abs(row(c, s)['shift'][w][p] / row(c, s)['shiftSigma'][w][p]) for c, _ in CH for s in SETS_B
        if (c, s) not in WITHDRAWN_ODD for w in row(c, s)['shift'] if w.startswith('w:') and 'fsr' not in w
        for p in ODD if finite(row(c, s)['shiftSigma'][w][p]) and row(c, s)['shiftSigma'][w][p] > 0)
    # the boosted controls
    P = S['pulls']
    for c, cm in CH:
        cp = P['control t1P1 %s' % c]
        N['cfBstNull%sRms' % cm] = '%.2f' % cp['rms']
        N['cfBstNull%sBandLo' % cm], N['cfBstNull%sBandHi' % cm] = ('%.2f' % x for x in cp['nullRms95'])
        N['cfBstNull%sMax' % cm] = '%.1f' % cp['maxAbs']
        pp = P['plant t1P1@Delta+0.02 %s' % c]
        N['cfBstPlant%sRms' % cm] = '%.2f' % pp['rms']
    N['cfBstNullPlusP'] = '%.3f' % P['control t1P1 W+']['pMaxAbs']
    # the W+ null without the Re D rows: rms of shift / sigma over the estimator sets (truth rows left out)
    pulls = [row('W+', s)['shift']['t1P1'][p] / row('W+', s)['shiftSigma']['t1P1'][p] for s in SETS_B
             for p in row('W+', s)['shift']['t1P1'] if p != 'Re_D' and finite(row('W+', s)['shiftSigma']['t1P1'][p])
             and row('W+', s)['shiftSigma']['t1P1'][p] > 0]
    N['cfBstNullPlusNoReDRms'] = '%.2f' % math.sqrt(sum(x * x for x in pulls) / len(pulls))
    return v


def reportResolved(R, N):
    S = R['charge']['resolved lab']
    rows = S['rows']
    lines = []
    v = {}
    for b, bm, bt in RBINS:
        for c, cm in CH:
            r = rows['pt %s | %s | %s' % (b, c, RES_SET)]
            t = rows['pt %s | %s | truth: hard-process harmonics' % (b, c)]
            g = S['bins']['pt %s | %s' % (b, c)]['thetaGen']
            lines.append('%s & $%s$ & $%s$, $%s$ & %s & %s & %s & $%s$--$%s$ \\\\' % (
                bt, c.replace('-', '^-').replace('+', '^+'), num(g[5], 2, True), num(g[6], 3, True),
                ' & '.join('--' if p in WITHDRAWN_RES.get((b, c), ()) else sigCell(r['sigma'][p]) for p in ODD),
                sigCell(r['sigma']['rho_00'], 4), sigCell(t['sigma']['Delta'], 4),
                num(min(r['analysing']['r']), 3), num(max(r['analysing']['r']), 3)))
    anNumbers.writeTable('cf_table_resolved.tex', 'llccccccc', '$\\pt(W)$ [GeV] & Charge & generated $\\Delta$, $\\Re S$ & '
                         '$\\sigma(\\Delta)$ & '
                         '$\\sigma(\\Re S)$ & $\\sigma(\\Im S)$ & $\\sigma(\\rhoz)$ & truth $\\sigma(\\Delta)$ & '
                         'analysing power \\\\', lines, __file__, resize=True)
    for c, cm in CH:
        r = rows['pt 0-450 | %s | %s' % (c, RES_SET)]
        N['cfResSigDeltaAll' + cm] = num(r['sigma']['Delta'], 3)
        v['cfResSigDeltaAll' + cm] = r['sigma']['Delta']
        N['cfResTmplDeltaAll' + cm] = num(r['sigmaTemplate']['Delta'], 3)
        g = S['bins']['pt 0-450 | %s' % c]['thetaGen']
        N['cfResGenDeltaAll' + cm] = num(g[5], 2, True)
        N['cfResSignifAll' + cm] = '%.0f' % abs(g[5] / r['sigma']['Delta'])
        N['cfResSignifAllComb' + cm] = '%.1f' % abs(g[5] / math.hypot(r['sigma']['Delta'], r['sigmaTemplate']['Delta']))
    allRow = lambda c: rows['pt 0-450 | %s | %s' % (c, RES_SET)]
    rng(N, 'cfResSigReSAll', [allRow(c)['sigma']['Re_S'] for c, _ in CH], 3)
    rng(N, 'cfResSigImSAll', [allRow(c)['sigma']['Im_S'] for c, _ in CH], 3)
    rng(N, 'cfResSigDeltaLowMid', [rows['pt %s | %s | %s' % (b, c, RES_SET)]['sigma']['Delta']
                                   for b in ('0-100', '100-200') for c, _ in CH
                                   if 'Delta' not in WITHDRAWN_RES.get((b, c), ())], 3)
    rng(N, 'cfResSigDeltaTruthAll', [rows['pt 0-450 | %s | truth: hard-process harmonics' % c]['sigma']['Delta']
                                     for c, _ in CH], 4)
    rng(N, 'cfResR', [x for b, _, _ in RBINS[:3] for c, _ in CH for x in rows['pt %s | %s | %s' % (b, c, RES_SET)]
                      ['analysing']['r']], 3)
    rng(N, 'cfResSign', [rows['pt %s | %s | %s' % (b, c, RES_SET)]['analysing']['signAgreement']
                         for b, _, _ in RBINS[:3] for c, _ in CH], 3)
    rng(N, 'cfResSignPct', [100 * rows['pt %s | %s | %s' % (b, c, RES_SET)]['analysing']['signAgreement']
                            for b, _, _ in RBINS[:3] for c, _ in CH], 1)
    P = S['pulls']
    for c, cm in CH:
        N['cfResNull%sRms' % cm] = '%.2f' % P['control t1rP1 %s' % c]['rms']
        N['cfResNull%sMax' % cm] = '%.1f' % P['control t1rP1 %s' % c]['maxAbs']
        N['cfResPlant%sRms' % cm] = '%.2f' % P['plant t1rP1@Delta+0.02 %s' % c]['rms']
    # shower weights: the largest |shift / sigma| over bins, charges and odd parameters
    worst = max(abs(r['shift'][w][p] / r['shiftSigma'][w][p]) for k, r in rows.items() if RES_SET in k
                for w in r['shift'] if w.startswith('w:') for p in ODD
                if p not in WITHDRAWN_RES.get((k.split(' | ')[0][3:], k.split(' | ')[1]), ())
                and finite(r['shiftSigma'][w][p]) and r['shiftSigma'][w][p] > 0)
    N['cfResWeightMaxPull'] = '%.1f' % worst
    for w, wm in (('w:fsrdefhi', 'Half'), ('w:fsrdeflo', 'Two')):
        for c, cm in CH:
            r = allRow(c)
            put(N, 'cfResFsrDelta%s%s' % (wm, cm), r['shift'][w]['Delta'], r['shiftSigma'][w]['Delta'], dec=3)
    return v


def reportTop(R, N):
    S = R['charge']['resolved top']
    rows, bins = S['rows'], S['bins']
    lines = []
    v = {}
    for b, bm, bt in RBINS:
        for c, cm in CH:
            r, t = rows['pt %s | %s | %s' % (b, c, TOP_SET)], rows['pt %s | %s | %s' % (b, c, TOP_TRUTH)]
            plant = lambda x: x['shift']['t1rP1@Delta+0.005']['Delta'] - x['shift']['t1rP1']['Delta']
            pe = S['pseudo']['pt %s | %s' % (b, c)][TOP_SET]['transfer']
            peCell = ('$%s$, $%s$' % tuple(num(a / e, 2) for a, e in zip(pe['spread'], pe['replicaSigma']))
                      if 'spread' in pe else 'n.a.')
            lines.append('%s & $%s$ & $%s$ & %s & %s & %s & %s & %s & $%s$ & %s \\\\' % (
                bt, c.replace('-', '^-').replace('+', '^+'), num(bins['pt %s | %s' % (b, c)]['thetaGen'][5], 4, True),
                sigCell(r['sigma']['rho_00'], 4), sigCell(r['sigma']['Delta'], 3), sigCell(r['sigmaTemplate']['Delta'], 3),
                sigCell(t['sigma']['Delta'], 4),
                ('$%s$' % num(plant(r), 4, True)) if finite(r['sigma']['Delta']) else '--', num(plant(t), 5, True),
                peCell))
            if b == '0-450':
                N['cfTopPlantAll' + cm] = num(plant(r), 4, True)
                v['cfTopPlantAll' + cm] = plant(r)
                N['cfTopSigDeltaAll' + cm] = num(r['sigma']['Delta'], 3)
                N['cfTopTmplDeltaAll' + cm] = num(r['sigmaTemplate']['Delta'], 3)
                N['cfTopRelPctComb' + cm] = '%.0f' % (100 * math.hypot(r['sigma']['Delta'], r['sigmaTemplate']['Delta'])
                                                      / abs(bins['pt %s | %s' % (b, c)]['thetaGen'][5]))
                N['cfTopSignif' + cm] = '%.0f' % abs(bins['pt %s | %s' % (b, c)]['thetaGen'][5] / r['sigma']['Delta'])
                N['cfTopRelPct' + cm] = '%.0f' % (100 * r['sigma']['Delta'] / abs(bins['pt %s | %s' % (b, c)]['thetaGen'][5]))
                v['cfTopSigDeltaAll' + cm] = r['sigma']['Delta']
    anNumbers.writeTable('cf_table_top.tex', 'llcccccccc', '$\\pt(W)$ [GeV] & Charge & generated $\\Delta$ & '
                         '$\\sigma(\\rhoz)$ & $\\sigma(\\Delta)$ & template $\\sigma(\\Delta)$ & truth $\\sigma(\\Delta)$ & '
                         'plant, charge set & '
                         'plant, truth set & spread / $\\sigma$ \\\\', lines, __file__, resize=True)
    gen = {c: [bins['pt %s | %s' % (b, c)]['thetaGen'][5] for b, _, _ in RBINS] for c, _ in CH}
    rng(N, 'cfTopGenDeltaPlus', gen['W+'], 3, True)
    rng(N, 'cfTopGenDeltaMinus', gen['W-'], 3, True)
    rng(N, 'cfTopSigDeltaLowMid', [rows['pt %s | %s | %s' % (b, c, TOP_SET)]['sigma']['Delta']
                                   for b in ('0-100', '100-200') for c, _ in CH], 3)
    rng(N, 'cfTopSigRho', [rows['pt %s | %s | %s' % (b, c, TOP_SET)]['sigma']['rho_00'] for b, _, _ in RBINS
                           for c, _ in CH], 4)
    rng(N, 'cfTopR', [rows['pt %s | %s | %s' % (b, c, TOP_SET)]['analysing']['r'][0] for b, _, _ in RBINS[:3]
                      for c, _ in CH], 3)
    tplant = [abs(rows['pt %s | %s | %s' % (b, c, TOP_TRUTH)]['shift']['t1rP1@Delta+0.005']['Delta'] -
                  rows['pt %s | %s | %s' % (b, c, TOP_TRUTH)]['shift']['t1rP1']['Delta'])
              for b, _, _ in RBINS for c, _ in CH]
    rng(N, 'cfTopPlantTruth', tplant, 5)
    cplant = {c: [rows['pt %s | %s | %s' % (b, c, TOP_SET)]['shift']['t1rP1@Delta+0.005']['Delta'] -
                  rows['pt %s | %s | %s' % (b, c, TOP_SET)]['shift']['t1rP1']['Delta'] for b, _, _ in RBINS[:2]]
              for c, _ in CH}
    rng(N, 'cfTopPlantLowMidPlus', cplant['W+'], 4, True)
    rng(N, 'cfTopPlantLowMidMinus', cplant['W-'], 4, True)
    P = S['pulls']
    for c, cm in CH:
        pp = P['plant t1rP1@Delta+0.005 %s' % c]
        N['cfTopPlant%sRms' % cm] = '%.2f' % pp['rms']
        N['cfTopPlant%sMax' % cm] = '%.1f' % pp['maxAbs']
        N['cfTopNull%sRms' % cm] = '%.2f' % P['control t1rP1 %s' % c]['rms']
    N['cfTopPlantBandLo'], N['cfTopPlantBandHi'] = ('%.2f' % x for x in P['plant t1rP1@Delta+0.005 W+']['nullRms95'])
    ratios = [a / e for b, _, _ in RBINS for c, _ in CH
              for pe in [S['pseudo']['pt %s | %s' % (b, c)][TOP_SET]['transfer']] if 'spread' in pe
              for a, e in zip(pe['spread'], pe['replicaSigma'])]
    rng(N, 'cfTopPeTransfer', ratios, 2)
    return v


BVARS = [('hp_pt', 'Pt', '$\\pt(W)$'), ('hp_absy', 'Y', '$|y(W)|$'), ('hp_mtt', 'Mtt', '$\\mtt$')]
RES_R2 = 'R2 dijet decay angles'
NOM = 'one-point, jet axis (nominal)'
LETTERS = ['A', 'B', 'C', 'D', 'E', 'F']


def binTex(key):
    lo, hi = key.split(' ')[1].split('-')
    if hi == 'inf':
        return '$>%s$' % lo if lo != '0' else 'all'
    return '%s--%s' % (lo, hi)


def predR(cat, var, k, whole):
    if k == whole:
        return '--'
    if cat == 'boosted' and var != 'hp_pt':
        return PRED_R_BOOSTED_OTHER
    return PRED_R.get((cat, k), '$\\sigma>0.02$' if k.endswith('450-inf') else '--')


def reportBins(R, N):
    B = R['binning']
    v = {}
    lines = []
    shiftLines = []
    for var, vm, vt in BVARS:
        rr, rb = B['resolved'][var], B['boosted'][var]
        rkeys, bkeys = list(rr['rows']), list(rb['rows'])
        epsR = B['epsilon']['e_i_r_%s.json' % var.split('_')[1]]
        epsB = B['epsilon']['e_i_b_%s.json' % var.split('_')[1]]
        for i, k in enumerate(rkeys):
            row = rr['rows'][k][RES_R2]
            eps = epsR[k][RES_R2]['rho_00']
            sh = row['shift']
            lines.append('%s & %s & %s & $%s$ & $%s$ & %s & $%s$ & $%s$ & $%s$ \\\\' % (
                'resolved' if i == 0 else '', vt if i == 0 else '', binTex(k), num(row['sigma']['rho_00'], 4),
                num(row['R']['rho_00'], 2), predR('resolved', var, k, rkeys[-1]), num(eps, 2),
                num(row['controlShiftSigma']['rho_00'], 3), num(row['f']['rho_00'], 2)))
            cells = []
            for s in ('t1rH0', 't1rH1', 't1rP5', 't1rP6'):
                cells.append('$%s$' % num(sh[s]['rho_00'][0], 3, True))
            shiftLines.append('%s & %s & %s & %s \\\\' % ('resolved' if i == 0 else '', vt if i == 0 else '', binTex(k),
                                                         ' & '.join(cells)))
            tag = 'kbRes%s%s' % (vm, LETTERS[i])
            N[tag + 'Sig'] = num(row['sigma']['rho_00'], 4)
            N[tag + 'R'] = num(row['R']['rho_00'], 2)
            N[tag + 'TruthR'] = num(rr['rows'][k]['truth set: hard-process harmonics']['R']['rho_00'], 2)
            N[tag + 'Eps'] = num(eps, 2)
            for s, sm in (('t1rH0', 'Hzero'), ('t1rH1', 'Hone'), ('t1rP5', 'Pfive'), ('t1rP6', 'Psix')):
                N[tag + sm] = num(sh[s]['rho_00'][0], 3, True)
        for i, k in enumerate(bkeys):
            row = rb['rows'][k][NOM]
            eps = epsB['boosted 200-450 ' + k][NOM]['rho_00']
            sh = row['shift']
            lines.append('%s & %s & %s & $%s$ & $%s$ & %s & $%s$ & $%s$ & $%s$ \\\\' % (
                'boosted' if i == 0 else '', vt if i == 0 else '', binTex(k) if not k.endswith('200-450') else 'all',
                num(row['sigma']['rho_00'], 4), num(row['R']['rho_00'], 2), predR('boosted', var, k, bkeys[-1]),
                num(eps, 2), num(row['controlShiftSigma']['rho_00'], 4), num(row['f']['rho_00'], 2)))
            cells = [('$%s$' % num(sh[s]['rho_00'][0], 3, True)) if s in sh else '--'
                     for s in ('t1H0', 't1H1', 't1P5', 't1P6')]
            shiftLines.append('%s & %s & %s & %s \\\\' % ('boosted' if i == 0 else '', vt if i == 0 else '',
                                                              binTex(k) if not k.endswith('200-450') else 'all',
                                                              ' & '.join(cells)))
            tag = 'kbBst%s%s' % (vm, LETTERS[i])
            N[tag + 'Sig'] = num(row['sigma']['rho_00'], 4)
            N[tag + 'R'] = num(row['R']['rho_00'], 2)
            N[tag + 'TruthR'] = num(rb['rows'][k]['truth set: hard-process harmonics']['R']['rho_00'], 2)
            for s, sm in (('t1H0', 'Hzero'), ('t1H1', 'Hone'), ('t1P5', 'Pfive'), ('t1P6', 'Psix')):
                if s in sh:
                    N[tag + sm] = num(sh[s]['rho_00'][0], 3, True)
        lines.append('\\addlinespace')
        shiftLines.append('\\addlinespace')
    anNumbers.writeTable('kb_table_sigma.tex', 'lllcccccc', 'Category & Variable & Bin & $\\sigma(\\rhoz)$ & $R$ & '
                         'predicted $R$ & $\\varepsilon(\\rhoz)$ & $\\sigma$ of a shift & $f$ \\\\', lines[:-1], __file__,
                         resize=True)
    anNumbers.writeTable('kb_table_shifts.tex', 'lllcccc', 'Category & Variable & Bin & H0 & H1 & P5 & P6 \\\\',
                         shiftLines[:-1], __file__)
    # values the text and the known answers use
    pt = B['resolved']['hp_pt']['rows']
    v['kbResSigPtLow'] = pt['hp_pt 0-100'][RES_R2]['sigma']['rho_00']
    v['kbResSigPtMid'] = pt['hp_pt 100-200'][RES_R2]['sigma']['rho_00']
    v['kbResRPtLow'] = pt['hp_pt 0-100'][RES_R2]['R']['rho_00']
    v['kbResRPtHighA'] = pt['hp_pt 300-450'][RES_R2]['R']['rho_00']
    N['kbResYieldAboveFourFiftyPct'] = num(100 * B['resolved']['hp_pt']['bins']['hp_pt 450-inf']['candidates'] /
                                           B['resolved']['hp_pt']['bins']['hp_pt 0-inf']['candidates'], 2)
    fRes = [r[RES_R2]['f']['rho_00'] for var, _, _ in BVARS for r in B['resolved'][var]['rows'].values()]
    fBst = [r[NOM]['f']['rho_00'] for var, _, _ in BVARS for r in B['boosted'][var]['rows'].values()]
    rng(N, 'kbResF', fRes, 2)
    dev = [abs(r[s]['sigma']['rho_00'] / r[NOM]['sigma']['rho_00'] - 1) for var, _, _ in BVARS
           for r in B['boosted'][var]['rows'].values() for s in r if s.startswith(('declustering', 'E2C'))]
    N['kbBstSetsMaxDevPct'] = '%.0f' % math.ceil(100 * max(dev))
    rng(N, 'kbBstF', fBst, 2)
    # resolved m(tt) FSR weights per bin and inclusive
    mtt = B['resolved']['hp_mtt']['rows']
    for w, wm in (('w:fsrdefhi', 'Half'), ('w:fsrdeflo', 'Two')):
        for i, k in enumerate(mtt):
            if w in mtt[k][RES_R2]['shift']:
                x, e = mtt[k][RES_R2]['shift'][w]['rho_00']
                put(N, 'kbResMttFsr%s%s' % (wm, LETTERS[i]), x, e, dec=3, pull=False)
    # nulls and plants
    for cat, cm, ref in (('resolved', 'Res', 'control'), ('boosted', 'Bst', 'control')):
        for var, vm, _ in BVARS:
            p = B[cat][var]['pulls'][ref]
            N['kb%sNull%sRms' % (cm, vm)] = '%.2f' % p['rms']
            N['kb%sNull%sMax' % (cm, vm)] = '%.1f' % p['maxAbs']
            N['kb%sNull%sP' % (cm, vm)] = '%.2f' % p['pMaxAbs']
    N['kbResPlantMttMax'] = '%.1f' % B['resolved']['hp_mtt']['pulls']['plant t1rP1@rho_00:0.02:hp']['maxAbs']
    N['kbResPlantMttP'] = '%.3f' % B['resolved']['hp_mtt']['pulls']['plant t1rP1@rho_00:0.02:hp']['pMaxAbs']
    lr = B['resolved']['hp_mtt']['rows']['hp_mtt 500-700'][RES_R2]['shift']
    leak = lr['t1rP1@rho_00:0.02:hp']['Im_rho_pm'][0] - lr['t1rP1']['Im_rho_pm'][0]
    # the largest pull of the plant is this row; its error is not kept in the file
    leakPull = B['resolved']['hp_mtt']['pulls']['plant t1rP1@rho_00:0.02:hp']['maxAbs']
    N['kbLeak'] = '(%+.1f\\pm%.1f)\\times10^{-4}' % (1e4 * leak, 1e4 * abs(leak) / leakPull)
    N['kbLeakPull'] = '%.1f' % leakPull
    rec = [r[RES_R2]['shift']['t1rP1@rho_00:0.02:hp']['rho_00'][0] - r[RES_R2]['shift']['t1rP1']['rho_00'][0]
           for var, _, _ in BVARS for k, r in B['resolved'][var]['rows'].items() if not k.endswith('450-inf')]
    rng(N, 'kbResPlantRec', rec, 4)
    # boosted Re D of P1 - P0 per bin
    for var, vm, _ in BVARS:
        for i, k in enumerate(B['boosted'][var]['rows']):
            x, e = B['boosted'][var]['rows'][k][NOM]['shift']['t1P1']['Re_D']
            put(N, 'kbBstReD%s%s' % (vm, LETTERS[i]), x, e, dec=4, pull=False)
    # event-share combination against the inclusive shift, in units of the inclusive statistical sigma
    worst = []
    for run, d in B['knownAnswer'].items():
        for var, x in d.items():
            for p, diff in x['inclusiveMinusEventShare'].items():
                worst.append((abs(diff / x['inclusiveSigma'][p]), diff, run, var, p))
    worst.sort(reverse=True)
    rho = [(abs(x['inclusiveMinusEventShare']['rho_00'] / x['inclusiveSigma']['rho_00']), run, var)
           for run, d in B['knownAnswer'].items() for var, x in d.items()]
    hz = B['knownAnswer']['e_r_pt_b']['t1rH0']
    put(N, 'kbEventShareHzero', hz['inclusiveMinusEventShare']['rho_00'], None, dec=4)
    N['kbEventShareHzeroSig'] = '%.1f' % abs(hz['inclusiveMinusEventShare']['rho_00'] / hz['inclusiveSigma']['rho_00'])
    pyth = [r for r in rho if any(s in r[2] for s in ('P5', 'P6', 'P1', 'w:'))]
    N['kbEventSharePythiaMax'] = '%.1f' % max(r[0] for r in pyth)
    N['kbEventShareMaxSig'] = '%.1f' % worst[0][0]
    N['kbKnownPairs'] = '%d' % sum(len(d) for d in B['knownAnswer'].values())
    # topology cross-check
    X = B['crossCheck']
    rng(N, 'kbCrossSigmaRatio', [x for s in X['sets'].values() if 'sigmaRatio' in s for x in s['sigmaRatio'].values()],
        2)
    N['kbCrossYield'] = '%.4f' % X['sets'][NOM]['yieldRatio']
    N['kbCrossPulls'] = '%d' % X['pulls']['n']
    N['kbCrossRms'] = '%.2f' % X['pulls']['rms']
    N['kbCrossMax'] = '%.2f' % X['pulls']['maxAbs']
    return v


def report(R):
    rowsB = R['charge']['boosted lab']['rows']
    for c, s in WITHDRAWN_ODD | WITHDRAWN_RHO:
        if 'pt 200-450 | %s | %s' % (c, s) not in rowsB:
            raise ValueError('withdrawn cell %r is not a row of the result file' % ((c, s),))
    for b, c in WITHDRAWN_RES:
        if 'pt %s | %s | %s' % (b, c, RES_SET) not in R['charge']['resolved lab']['rows']:
            raise ValueError('withdrawn resolved cell %r is not a row of the result file' % ((b, c),))
    N = {}
    v = {}
    v.update(reportBoosted(R, N))
    v.update(reportResolved(R, N))
    v.update(reportTop(R, N))
    v.update(reportBins(R, N))
    for name, want, d in KNOWN:
        if abs(v[name] - want) > 0.5001 * 10 ** -d:
            raise ValueError('known-answer check failed: %s = %r, recorded %r' % (name, v[name], want))
    for k, x in PRED.items():
        N['wpdePred' + k[0].upper() + k[1:]] = '%g' % x
    anNumbers.writeNumbers('numbers_wp3de.tex', N, __file__)
    print('wrote numbers_wp3de.tex (%d macros) and the cf_table_*.tex, kb_table_*.tex' % len(N))


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='read the two WP3 D/E result files, write result_wp3de')
    a = ap.parse_args()
    if a.compute:
        print('wrote ' + anResults.writeResult('wp3de', compute()))
        return
    R = anResults.readResult('wp3de')
    print('read %s: %s' % (anResults.location('result_wp3de.json'),
                           [(s['path'], s['sha256'][:12]) for s in R['meta']['samples']]))
    report(R)


if __name__ == '__main__':
    main()
