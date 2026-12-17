"""Step 1 of the shower production: the read of the boosted tier 1 (planning/shower_production/step1_read.md), as the
note quotes it. Every variation v of the tier 1 (P1-P8, H0, H1; Pythia 8.317 and Herwig 7.3 on the same 3 998 419
LHE events) against the nominal P0, paired by LHE event:
(a) estimator shifts v - P0 of the even parameters for every estimator set of pairBenchmark (the nominal's response;
    Poisson bootstrap over LHE events, 200 replicas, the response resampled), the truth sets, the raw hard-process
    and shower truths of the selected rows (T_hp, T_sh); E - (truth set), v - P1, pullControl, the sigma per set over
    the Pythia variations and its projection to 12M events; P2 and P5 against the WP3a predictions;
(b) the all-event truth after the shower (level (ii) - (i), lab and top frames) and the leptonic reshuffle of H1
    against the template dipole records, per LHE pT(W_lep) bin; the frame split of the recoil maps;
(c) charged particles in the W cone (nch) and the Herwig soft-side tail;
(d) the reseed nulls (P1 - P0, H0r - H0), the per-chunk nulls and the injected truth at 4M;
(e) D1: P0's and P1's cards on 80 604 events, Pythia's warning counts and paired emission observables.

Two steps:
    python3 make_showerread.py --compute   analysis: collects the step1_read outputs (seconds to a minute, local)
    python3 make_showerread.py             report: tables and macros from the result (seconds)
Environment: mambaforge dev (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>); the
analysis step imports pairBenchmark (pullControl, plantControl, nullOfPulls), the report reads no records and fits
nothing.
Inputs: analysis: the outputs of the step1_read study under S = $VPOL_STEP1 (default $VPOL_INPUTS/step1_read, with
VPOL_INPUTS default /uscms_data/d3/srothman/vpolgen/vpolinputs, the durable copies of its MANIFEST.md):
results/pb/{pb_t1<v>,plant_hp}.json, results/truth/truth{,U}_t1<v>/*.json,
results/restA/{helicity_t1P0,helicity_t1H1}/report.txt and helicity_t1H1.npz, results/restA/null_{P1,H0r,P1_unpaired}/*.json, results/tmpl/{report.txt,dip?.npz},
results/report_files{,_vsH0}.json, d1/{d1read.json,warnings.txt,redVsDef.txt}, and the review's frame split
$VPOL_STEP1_REVIEW/frame.log (default $VPOL_INPUTS/step1_review); the hard-process b masses are the column mb of
helicity_t1H1.npz (production LHE) and dip?.npz (template LHE); the predictions and the numbers that exist only
in step1_read.md are constants below (MARKDOWN). Report: result_showerread.json (anResults.readResult: env
VPOL_RESULTS, else anResults.RESULTS).
Outputs: analysis: result_showerread.json (anResults.writeResult; contents in compute()); report: numbers_showerread.tex
and the tables sr_table_{rho,even,pred,truth,nch,soft,recoil,hbins,frame,nulls,plant,done,sigma,vsPone}.tex.
"""
import argparse
import glob
import hashlib
import json
import os
import re

import numpy as np

import anNumbers
import anResults

# pairBenchmark loads the record modules: the analysis step only
pb = anResults.lazyImport('pairBenchmark')
rec = anResults.lazyImport('records')

INPUTS = os.environ.get('VPOL_INPUTS', '/uscms_data/d3/srothman/vpolgen/vpolinputs')
S = os.environ.get('VPOL_STEP1', INPUTS + '/step1_read')
SREV = os.environ.get('VPOL_STEP1_REVIEW', INPUTS + '/step1_review')
VARS = ['P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'H0', 'H1']
PYTHIA = VARS[:8]
EVEN = ['rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D']
PTEX = {'rho_00': '$\\rho_{00}$', 'Re_rho_pm': '$\\Re\\rho_{+-}$', 'Im_rho_pm': '$\\Im\\rho_{+-}$',
        'Re_D': '$\\Re D$', 'Im_D': '$\\Im D$'}
PMAC = {'rho_00': 'RhoZero', 'Re_rho_pm': 'ReRhoPM', 'Im_rho_pm': 'ImRhoPM', 'Re_D': 'ReD', 'Im_D': 'ImD'}
VMAC = {'P0': 'Pzero', 'P1': 'Pone', 'P2': 'Ptwo', 'P3': 'Pthree', 'P4': 'Pfour', 'P5': 'Pfive', 'P6': 'Psix',
        'P7': 'Pseven', 'P8': 'Peight', 'H0': 'Hzero', 'H1': 'Hone', 'H0r': 'Hzeror'}
NOM = 'one-point, jet axis (nominal)'
HP = 'truth set: hard-process harmonics'
# rows of the rho_00 table (step1_read.md 2.1 "All variations"): json label, label in the note
SETS = [(NOM, 'one-point, jet axis (nominal)'), ('one-point, finite-boost form', 'one-point, finite-boost form'),
        ('one-point, charged only', 'one-point, charged only'), ('two subjets as axes (round 4)', 'two subjets as axes'),
        ('declustering, pair frame', 'declustering, pair frame'),
        ('declustering, soft-drop constituents', 'declustering, soft-drop constituents'),
        ('pair moments n=1 (s2, A)', 'pair moments $n=1$'), ('pair moments n=1, charged', 'pair moments $n=1$, charged'),
        ('E2C n=1 all: spectrum', 'E2C $n=1$ spectrum'),
        ('E2C n=1 all: spectrum + alignment', 'E2C $n=1$ spectrum + alignment'),
        ('E2C n=1 charged: spectrum + alignment', 'E2C $n=1$ charged, spectrum + alignment'),
        ('E2C n=0.5 all: spectrum + alignment', 'E2C $n=0.5$ spectrum + alignment'),
        ('E2C n=0.5 charged: spectrum + alignment', 'E2C $n=0.5$ charged, spectrum + alignment'),
        ('E2C n=2 all: spectrum + alignment', 'E2C $n=2$ spectrum + alignment'),
        ('E2C n=2 charged: spectrum + alignment', 'E2C $n=2$ charged, spectrum + alignment'),
        ('one-point nominal + E2C n=1 spectrum', 'one-point nominal + E2C $n=1$ spectrum'),
        ('one-point nominal + declustering', 'one-point nominal + declustering'),
        (HP, 'truth set: hard-process harmonics'), ('truth set: shower harmonics', 'truth set: shower harmonics'),
        ('truth: hard process, selected rows', '$T_\\mathrm{hp}$ (selected rows, raw)'),
        ('truth: after the shower, selected rows', '$T_\\mathrm{sh}$ (selected rows, raw)')]
# sets of the step-2 sigma table (step1_read.md 3): label, json labels pooled in the row
SIGMA_ROWS = [('one-point, jet axis (nominal)', [NOM]), ('one-point, finite-boost form', ['one-point, finite-boost form']),
              ('one-point, charged only', ['one-point, charged only']),
              ('two subjets as axes', ['two subjets as axes (round 4)']),
              ('declustering, pair frame', ['declustering, pair frame']),
              ('declustering, soft-drop constituents', ['declustering, soft-drop constituents']),
              ('pair moments $n=1$', ['pair moments n=1 (s2, A)']),
              ('pair moments $n=1$, charged', ['pair moments n=1, charged']),
              ('E2C $n=1$ (spectrum; + alignment)', ['E2C n=1 all: spectrum', 'E2C n=1 all: spectrum + alignment']),
              ('E2C $n=1$ charged', ['E2C n=1 charged: spectrum + alignment']),
              ('E2C $n=0.5$', ['E2C n=0.5 all: spectrum + alignment']),
              ('E2C $n=0.5$ charged', ['E2C n=0.5 charged: spectrum + alignment']),
              ('E2C $n=2$', ['E2C n=2 all: spectrum + alignment']),
              ('E2C $n=2$ charged', ['E2C n=2 charged: spectrum + alignment']),
              ('one-point nominal + E2C $n=1$ spectrum', ['one-point nominal + E2C n=1 spectrum']),
              ('one-point nominal + declustering', ['one-point nominal + declustering']),
              ('truth set: hard-process harmonics', [HP])]
# candidate sets of step 2 (step1_read.md 3)
CANDIDATES = [NOM, 'two subjets as axes (round 4)', 'declustering, pair frame', 'declustering, soft-drop constituents',
              'E2C n=1 all: spectrum', 'E2C n=1 all: spectrum + alignment', 'one-point nominal + E2C n=1 spectrum',
              'one-point nominal + declustering']
VSP1_SETS = [NOM, 'declustering, pair frame', 'two subjets as axes (round 4)', HP, 'truth: hard process, selected rows']
TRUTH_SAMPLES = ['t1P0', 't1P1', 't1P2', 't1P3', 't1P4', 't1P5', 't1P6', 't1P7', 't1P8', 't1H0', 't1H1', 't1H0r']
TRUTH_ROWS = ['had_lab all', 'had_lab pt200-450', 'had_top all', 'had_top pt200-450', 'lep_top all',
              'lep_top ptWl>180']
PTBINS = [0, 50, 100, 180, 300, 1e9]

# Predictions of the card (step1_read.md 1.2, lines 131-146; WP3a columns of the journal at 400k on the template LHE),
# and the few numbers of step1_read.md without a machine-readable output: inputs of the report, not results of this
# script. Source line after each. The H1 prediction (predHoneLepTop) is the pilot's unweighted mean over template
# events ("the pilot's convention", step1_read.md:21, 407): srHelHone and srTruthHoneLepTopU are in that convention,
# srTruthHoneLepTop (event weights, the convention of sr_table_truth) is not.
MARKDOWN = {
    'predP2': {NOM: (0.016, 0.004), 'one-point, finite-boost form': (0.036, 0.013),
               'one-point, charged only': (0.024, 0.014), 'two subjets as axes (round 4)': (0.008, 0.012),
               'declustering, pair frame': (-0.008, 0.012), 'declustering, soft-drop constituents': (-0.009, 0.012),
               'pair moments n=1 (s2, A)': (-0.062, 0.014), 'E2C n=1 all: spectrum': (-0.017, 0.012),
               'E2C n=1 all: spectrum + alignment': (-0.018, 0.012),
               'E2C n=1 charged: spectrum + alignment': (0.025, 0.017),
               'E2C n=0.5 all: spectrum + alignment': (0.024, 0.017), 'E2C n=2 all: spectrum + alignment': (0.016, 0.022),
               'one-point nominal + E2C n=1 spectrum': (0.004, 0.012), 'one-point nominal + declustering': (0.007, 0.012)},
    'predP5': {NOM: (-0.031, 0.012), 'one-point, finite-boost form': (-0.111, 0.012),
               'one-point, charged only': (-0.030, 0.013), 'two subjets as axes (round 4)': (-0.006, 0.012),
               'declustering, pair frame': (0.004, 0.012), 'declustering, soft-drop constituents': (-0.001, 0.011),
               'pair moments n=1 (s2, A)': (0.020, 0.015), 'E2C n=1 all: spectrum': (0.008, 0.011),
               'E2C n=1 all: spectrum + alignment': (0.009, 0.011),
               'E2C n=1 charged: spectrum + alignment': (0.006, 0.017),
               'E2C n=0.5 all: spectrum + alignment': (0.018, 0.018), 'E2C n=2 all: spectrum + alignment': (0.008, 0.021),
               'one-point nominal + E2C n=1 spectrum': (-0.017, 0.011), 'one-point nominal + declustering': (-0.015, 0.011)},
    'predSigmaNominal': 0.0035,                      # sigma of a rho_00 shift, nominal set, 4M (step1_read.md:133)
    'predFsrHi': (0.80, 0.05), 'predFsrLo': (-0.45, 0.02),          # nch FSR weights (step1_read.md:142)
    'predPsixNch': (-0.61, 0.34), 'predNchPzero': 22.5,             # step1_read.md:434, 145
    'predPzeroHadLabAll': (-0.0008, 0.0002), 'predPzeroHadLabWindow': (-0.0008, 0.0014),       # step1_read.md:139
    'predPzeroLepTop': (-0.0010, -0.0007), 'predHzeroLepTop': (-0.00032, 0.00015),             # step1_read.md:141
    'predHzeroHadTop': (-0.0054, 0.0020),                                                      # step1_read.md:140
    'predHoneLepTop': (-0.0087, 0.0002), 'predHoneLepTopHigh': (-0.00154, 0.00012),            # step1_read.md:141, 408
    'predSoftLow': 0.0089, 'predSoftHigh': 0.0157, 'softCriterion': 0.02,                      # step1_read.md:146
    'pilotHzeroReD': (-0.049, 0.016),                # Re D of H0 against its reseed, pilot 5.6 (step1_read.md:154, 578)
    'pilotTemplateHone': -0.00873,                   # the pilot's template dipole value (step1_read.md:478)
    # used core-hours of step 1 (step1_read.md:257; condor logs via jobstat.py, output not kept), and the D2 option:
    # CPU-h, EOS GB, sigma (step1_read.md:54-55, 684-685)
    'costStepOne': 21.0, 'costDtwo': 188.0, 'eosDtwo': 74.0, 'costDtwoHalf': 100.0, 'sigmaDtwo': 0.0033,
    'vpolReDFsr': 0.027,                             # frozen Vpol: FSR x2 shift of Re D (step1_read.md:775)
    'sigmaScaleUncertainty': 0.10,                   # precision of the quoted sigma (step1_read.md:633)
}


# ---------------------------------------------------------------------------------------------------- analysis step
def inputRecord(paths):
    out = []
    for p in paths:
        with open(p, 'rb') as f:
            out.append({'path': p, 'bytes': os.path.getsize(p), 'sha256': hashlib.file_digest(f, 'sha256').hexdigest()})
    return out


def even(d):
    return {p: float(d[p]) for p in EVEN if p in d}


def shiftTable(res, v):
    """{set: {'free', 'shift': {p: value}, 'sigma': {p: sigma}}} of variation v."""
    out = {}
    for lab, r in res.items():
        if lab.startswith('_') or v not in r['shift']:
            continue
        out[lab] = {'free': list(r['free']), 'truth': bool(r.get('truth')), 'shift': even(r['shift'][v]),
                    'sigma': even(r['shiftSigma'][v])}
    return out


def replicaDiff(a, va, b, vb, p):
    """Value and replica sigma of shift_a(va) - shift_b(vb) of parameter p (shared bootstrap counts)."""
    i, j = a['free'].index(p), b['free'].index(p)
    d = np.array(a['replicas'][va])[:, i] - np.array(b['replicas'][vb])[:, j]
    return [a['shift'][va][p] - b['shift'][vb][p], float(np.std(d, ddof=1))]


def control(c):
    return {k: c[k] for k in ('values', 'rms', 'maxAbs', 'effective', 'nullRms68', 'nullRms95', 'pMaxAbs',
                              'pRmsAtMostObservedIfSigmaTimes')}


def pullsWithout(sets_, v, drop):
    pull, R = [], []
    for x in sets_.values():
        if v not in x['shift']:
            continue
        reps = np.array(x['replicas'][v])
        for i, f in enumerate(x['free']):
            if f not in drop:
                pull.append(x['shift'][v][f] / x['shiftSigma'][v][f])
                R.append(reps[:, i])
    return control(pb.nullOfPulls(np.array(pull), np.array(R)))


def estimatorShifts(files):
    R = {'shift': {}, 'events': {}, 'pullControl': {}, 'eMinusTruth': {}, 'vsPone': {}}
    res = {}
    for v in VARS + ['H0r']:
        fn = '%s/results/pb/pb_t1%s.json' % (S, v)
        files.append(fn)
        with open(fn) as f:
            res[v] = {k: x for k, x in json.load(f).items()}
        tag = 't1' + v
        sets_ = {k: x for k, x in res[v].items() if not k.startswith('_')}
        R['shift'][v] = shiftTable(sets_, tag)
        R['events'][v] = res[v]['_events'][tag]
        R['pullControl'][v] = control(pb.pullControl(sets_, tag))
        hp = sets_[HP]
        R['eMinusTruth'][v] = {lab: replicaDiff(x, tag, hp, tag, 'rho_00') for lab, x in sets_.items()
                               if 'rho_00' in x['free'] and not x.get('truth') and lab != HP}
    p1 = res['P1']
    for v in VARS:
        if v == 'P1':
            continue
        R['vsPone'][v] = {lab: {p: replicaDiff(res[v][lab], 't1' + v, p1[lab], 't1P1', p) for p in res[v][lab]['free']}
                          for lab in VSP1_SETS}
    sets1 = {k: x for k, x in p1.items() if not k.startswith('_')}
    R['nullSplit'] = {'noReD': pullsWithout(sets1, 't1P1', ('Re_D',)),
                      'noReDImD': pullsWithout(sets1, 't1P1', ('Re_D', 'Im_D'))}
    return R


def planted(files):
    fn = S + '/results/pb/plant_hp.json'
    files.append(fn)
    with open(fn) as f:
        res = {k: x for k, x in json.load(f).items() if not k.startswith('_')}
    out = {'null': control(pb.pullControl(res, 't1P1')), 'plants': {}}
    for v in sorted({v for r in res.values() for v in r['shift'] if v.startswith('t1P1@')}):
        par, rest = v.split('@')[1].split('+', 1)
        delta = float(rest)
        c = control(pb.plantControl(res, v, 't1P1', par, delta))
        rows = {}
        for p in [par] + (['Im_D'] if par == 'Re_D' else []):
            rows[p] = {lab: replicaDiff(r, v, r, 't1P1', p) for lab, r in res.items()
                       if not r.get('truth') and p in r['free'] and v in r['shift']}
        out['plants'][par] = {'delta': delta, 'control': c, 'recovered': rows}
    return out


def truthRows(files):
    out = {}
    for s in TRUTH_SAMPLES + ['U_t1P0', 'U_t1H1']:
        name = ('truthU_' + s[2:]) if s.startswith('U_') else 'truth_' + s
        fn = '%s/results/truth/%s/%s.json' % (S, name, name)
        files.append(fn)
        with open(fn) as f:
            d = json.load(f)
        out[s] = {'nominal': d['nominal'], 'events': d['events'], 'weighted': d['weighted'], 'nboot': d['nboot'],
                  'rows': {reg: {'events': r['events'], **{k: {'shift': even(r[k]['shift']), 'sigma': even(r[k]['sigma'])}
                                                          for k in ('sample ii - i', 'nominal ii - i',
                                                                    'ii: sample - nominal', 'i: sample - nominal')}}
                           for reg, r in d['rows'].items()}}
    return out


HELI = re.compile(r'^-- (.*?): (\d+) events \(([\d.]+) of all\)\n.*?\n\s+rho_00\s+([-+\d.]+) \+- ([\d.]+)\s+([-+\d.]+) '
                  r'\+- ([\d.]+)\s+([-+\d.]+) \+- ([\d.]+) / ([\d.]+).*?\n\s+F\+\s+[-+\d.]+ \+- [\d.]+\s+[-+\d.]+ \+- '
                  r'[\d.]+\s+([-+\d.]+) \+- ([\d.]+)', re.M)


def helicityReport(fn):
    """The blocks of a showerHelicity.py report: label -> events, fraction, rho_00 (i), (ii), (ii) - (i) with its
    event and scatter errors, F+ (ii) - (i)."""
    with open(fn) as f:
        text = f.read()
    out = {}
    for m in HELI.finditer(text):
        g = m.groups()
        out[g[0]] = {'events': int(g[1]), 'fraction': float(g[2]), 'rhoI': float(g[3]), 'rhoII': float(g[5]),
                     'dRho': float(g[7]), 'dRhoErr': float(g[8]), 'dRhoScatter': float(g[9]), 'dFplus': float(g[10]),
                     'dFplusErr': float(g[11])}
    head = re.search(r'\|c2 - c1\|: mean ([\d.e+-]+)', text)
    return {'blocks': out, 'meanAbsDc': float(head.group(1))}


def ptBins(x, cols=('c1', 'c2', 'ptWl')):
    y = -5 * (x['c2'] ** 2 - x['c1'] ** 2)
    rows = []
    for lo, hi in zip(PTBINS[:-1], PTBINS[1:]):
        k = (x['ptWl'] >= lo) & (x['ptWl'] < hi)
        rows.append({'lo': lo, 'hi': hi, 'fraction': float(k.mean()), 'dRho': float(y[k].mean()),
                     'err': float(y[k].std() / np.sqrt(k.sum())),
                     'meanAbsDc': float(np.abs(x['c2'] - x['c1'])[k].mean())})
    return rows


def binsOf(x, name, edges):
    y = -5 * (x['c2'] ** 2 - x['c1'] ** 2)
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        k = (x[name] >= lo) & (x[name] < hi)
        out.append({'lo': lo, 'hi': hi, 'fraction': float(k.mean()), 'dRho': float(y[k].mean()),
                    'err': float(y[k].std() / np.sqrt(k.sum()))})
    return out


def recoil(files):
    """The H1 reshuffle (showerHelicity reports of t1P0, t1H1, the template dipole records) and its bins."""
    out = {}
    for tag, fn in (('P0', S + '/results/restA/helicity_t1P0/report.txt'),
                    ('H1', S + '/results/restA/helicity_t1H1/report.txt'), ('tmpl', S + '/results/tmpl/report.txt')):
        files.append(fn)
        out[tag] = helicityReport(fn)
    keys = ('c1', 'c2', 'ptWl', 'mt', 'mW', 'mb', 'mbX')
    tfiles = sorted(glob.glob(S + '/results/tmpl/dip?.npz'))
    hfile = S + '/results/restA/helicity_t1H1/helicity_t1H1.npz'
    files.extend(tfiles + [hfile])
    T = {k: np.concatenate([np.load(f)[k] for f in tfiles]).astype(float) for k in keys}
    with np.load(hfile) as h:
        H = {k: h[k].astype(float) for k in keys}
    yH = -5 * (H['c2'] ** 2 - H['c1'] ** 2)
    binsT, binsH = ptBins(T), ptBins(H)
    out['ptBins'] = {'template': binsT, 'H1': binsH,
                     'H1folded': float(np.dot([b['fraction'] for b in binsT], [b['dRho'] for b in binsH])),
                     'mbxLowShare': {'template': float((T['mbX'] < 5.5).mean()), 'H1': float((H['mbX'] < 5.5).mean())},
                     'H1all': [float(yH.mean()), float(yH.std() / np.sqrt(len(yH)))]}
    # hard-process b masses (level (i)) of the production LHE (H1's events) and of the template LHE
    out['bMass'] = {}
    for k, x in (('production', H), ('template', T)):
        med = float(np.median(x['mb']))
        out['bMass'][k] = {'median': med, 'maxDev': float(np.max(np.abs(x['mb'] - med)))}
    out['H1bins'] = {'mt': binsOf(H, 'mt', [0, 168, 171, 172.5, 174, 177, 999]),
                     'mW': binsOf(H, 'mW', [0, 78, 79.5, 80.4, 81.3, 83, 999]),
                     'c1': binsOf(H, 'c1', [-1, -0.6, -0.2, 0.2, 0.6, 1.0001]),
                     'mbX': binsOf(H, 'mbX', [0, 5.5, 10, 20, 40, 1e9])}
    out['frame'] = frameSplit(files)
    return out


FRAME = re.compile(r'^  (window all|window, top angle kept|window, top angle changed|window, lab angle kept|'
                   r'window, lab angle changed|lep all|lep ptWl>180)\s+(\d+)\s+lab ([-+\d.]+) \+- ([\d.]+)\s+top '
                   r'([-+\d.]+) \+- ([\d.]+)\s+\((?:frac ([\d.]+)|lab kept ([\d.]+), top kept ([\d.]+))\)', re.M)


def frameSplit(files):
    """The review's frame split (frame.log, quick sample): per sample and row, events, lab and top rho_00 (ii) - (i)
    with errors, the fraction."""
    fn = SREV + '/frame.log'
    files.append(fn)
    out, cur = {}, None
    with open(fn) as f:
        for line in f:
            m = re.match(r'^(t1\w+) events (\d+) window (\d+)', line)
            if m:
                cur = m.group(1)[2:]
                out[cur] = {'events': int(m.group(2)), 'window': int(m.group(3)), 'rows': {}}
                continue
            m = re.match(r'^  had window: frac \|dtheta_top\|<1e-6 ([\d.]+), \|dtheta_lab\|<1e-6 ([\d.]+)', line)
            if m:
                out[cur]['keptTop'], out[cur]['keptLab'] = float(m.group(1)), float(m.group(2))
                continue
            m = FRAME.match(line)
            if m:
                g = m.groups()
                out[cur]['rows'][g[0]] = {'events': int(g[1]), 'lab': [float(g[2]), float(g[3])],
                                          'top': [float(g[4]), float(g[5])],
                                          'fraction': float(g[6]) if g[6] else None,
                                          'labKept': float(g[7]) if g[7] else None,
                                          'topKept': float(g[8]) if g[8] else None}
    return out


def nchSoft(files):
    out = {}
    for key, fn in (('vsP0', S + '/results/report_files.json'), ('vsH0', S + '/results/report_files_vsH0.json')):
        files.append(fn)
        with open(fn) as f:
            out[key] = json.load(f)
    return out


def chunkNulls(files):
    out = {}
    for key in ('P1', 'H0r', 'P1_unpaired'):
        fn = '%s/results/restA/null_%s/null_%s.json' % (S, key, key)
        files.append(fn)
        with open(fn) as f:
            d = json.load(f)
        rows = [r for r in d['rows'] if r['chunk'] != 'all']
        tot = [r for r in d['rows'] if r['chunk'] == 'all'][0]
        reD = np.array([r['shift']['Re_D'] for r in rows])
        sD = np.array([r['sigma']['Re_D'] for r in rows])
        w = 1 / sD ** 2
        out[key] = {'groups': len(rows), 'rmsPull': d['rmsPull'], 'total': {'shift': tot['shift'], 'sigma': tot['sigma']},
                    'ReDInvVar': [float((w * reD).sum() / w.sum()), float(1 / np.sqrt(w.sum()))],
                    'ReDNegative': int((reD < 0).sum()),
                    'ReDMaxAbsPull': float(np.max(np.abs(reD / sD))),
                    'nEffOverN': d.get('nEffOverN'), 'pairing': d.get('pairing')}
    return out


def d1(files):
    fn = S + '/d1/d1read.json'
    files.append(fn)
    with open(fn) as f:
        out = json.load(f)
    fn = S + '/d1/warnings.txt'
    files.append(fn)
    warn = {}
    with open(fn) as f:
        lines = f.read().splitlines()
    m = re.match(r'P0: (\d+) jobs, (\d+) events, (\d+) s; P1: (\d+) jobs, (\d+) events, (\d+) s', lines[0])
    out['jobs'] = {'P0': [int(m.group(1)), int(m.group(2)), int(m.group(3))],
                   'P1': [int(m.group(4)), int(m.group(5)), int(m.group(6))]}
    for line in lines[1:]:
        m = re.match(r'\s*(\d+)\s+(\d+)\s+per 1000:\s+[\d.]+\s+[\d.]+\s+(.*)$', line)
        if m:
            warn[m.group(3)] = [int(m.group(1)), int(m.group(2))]
    out['warnings'] = warn
    fn = S + '/d1/redVsDef.txt'
    files.append(fn)
    dshift = {}
    with open(fn) as f:
        for line in f:
            m = re.match(r'(\w+) fsrredhi ([-+\d.]+)\+-([\d.]+) fsrdefhi ([-+\d.]+)\+-([\d.]+) isrredhi ([-+\d.]+)\+-([\d.]+) '
                         r'isrdefhi ([-+\d.]+)\+-([\d.]+)', line)
            if m:
                g = [float(x) for x in m.groups()[1:]]
                dshift[m.group(1)] = {'fsrredhi': g[0:2], 'fsrdefhi': g[2:4], 'isrredhi': g[4:6], 'isrdefhi': g[6:8]}
    out['defShift'] = dshift
    return out


def compute():
    """Top level: meta; est (estimator shifts, events, pullControl, E - truth set, v - P1, null split); plant;
    truth (all-event truth per sample and region); recoil (helicity reports, pT and other bins of the H1 reshuffle,
    frame split, hard-process b masses); nch (report_files: nch and soft sides); nulls (per-chunk nulls); d1; markdown (constants)."""
    files = []
    R = {'est': estimatorShifts(files), 'plant': planted(files), 'truth': truthRows(files), 'recoil': recoil(files),
         'nch': nchSoft(files), 'nulls': chunkNulls(files), 'd1': d1(files), 'markdown': MARKDOWN}
    R['meta'] = {'script': os.path.basename(__file__), 'samples': inputRecord(files), 'quickStride': rec.quickStride(),
                 'source': 'planning/shower_production/step1_read.md'}
    return R


# ------------------------------------------------------------------------------------------------------ report step
def pm(x, s, d=4):
    return '$%+.*f \\pm %.*f$' % (d, x, d, s)


def fmtN(n):
    """Events in millions as step1_read.md prints them: one decimal below 15M."""
    return '%.1f' % n if n < 15 else '%.0f' % n


def sgn(x, d=4):
    return '%+.*f' % (d, x)


def shiftFigure(R):
    """rho_00 shift v - P0 of the candidate sets and the hard-process truth set, per variation."""
    import matplotlib.pyplot as plt
    import anPaths
    import cmsplot
    cmsplot.style()
    E = R['est']
    labs = dict(SETS)
    series = CANDIDATES + [HP]
    # Petroff 10 (arXiv:2107.02270)
    colors = ['#3f90da', '#ffa90e', '#bd1f01', '#94a4a2', '#832db6', '#a96b59', '#e76300', '#b9ac70', '#717581',
              '#92dadd']
    fig, ax = plt.subplots(figsize=(16, 8))
    x = np.arange(len(VARS))
    ax.axhline(0, color='gray', lw=1)
    for i, lab in enumerate(series):
        y = [E['shift'][v][lab]['shift']['rho_00'] for v in VARS]
        e = [E['shift'][v][lab]['sigma']['rho_00'] for v in VARS]
        ax.errorbar(x + (i - (len(series) - 1) / 2) * 0.08, y, yerr=e, fmt='o' if lab != HP else 's', ms=4,
                    color=colors[i], label=labs[lab])
    ax.set_xticks(x, VARS)
    ax.set_xlabel('shower variation')
    ax.set_ylabel(r'$\rho_{00}$(variation) $-$ $\rho_{00}$(P0)')
    ax.text(0.02, 0.04, 'boosted tier 1, 4M events per sample', transform=ax.transAxes, fontsize=16)
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'showerread_shifts'))


def report(R):
    E, mdc = R['est'], R['markdown']
    N = {}
    sh = lambda v, lab, p='rho_00': (E['shift'][v][lab]['shift'][p], E['shift'][v][lab]['sigma'][p])  # noqa: E731

    def put(name, value, err=None, d=4, signed=True):
        N['sr' + name] = sgn(value, d) if signed else '%.*f' % (d, value)
        if err is not None:
            N['sr' + name + 'Err'] = '%.*f' % (d, err)

    # T1: rho_00, every set and variation
    rows = []
    for lab, tex in SETS:
        cells = [pm(*sh(v, lab)) if lab in E['shift'][v] and 'rho_00' in E['shift'][v][lab]['free'] else '' for v in VARS]
        rows.append('%s & %s \\\\' % (tex, ' & '.join(cells)))
    anNumbers.writeTable('sr_table_rho.tex', 'l' + 'c' * len(VARS), 'Estimator set & %s \\\\' % ' & '.join(VARS), rows,
                         __file__, resize=True)
    # T2: the even parameters of the nominal set
    rows = ['%s & %s \\\\' % (v, ' & '.join(pm(*sh(v, NOM, p)) for p in EVEN)) for v in VARS]
    anNumbers.writeTable('sr_table_even.tex', 'lccccc', '$v - P0$ & %s \\\\' % ' & '.join(PTEX[p] for p in EVEN), rows,
                         __file__, resize=True)
    # P2 and P5 against WP3a
    rows, pulls = [], {}
    for v, key in (('P2', 'predP2'), ('P5', 'predP5')):
        pulls[v] = []
        rows.append('\\multicolumn{4}{l}{%s $-$ P0} \\\\' % v)
        for lab, tex in SETS:
            if lab not in mdc[key]:
                continue
            m, s = mdc[key][lab]
            x, e = sh(v, lab)
            pulls[v].append((x - m) / np.hypot(e, s))
            rows.append('\\quad %s & %s & %s & $%+.1f$ \\\\' % (tex, pm(x, e), pm(m, s, 3), pulls[v][-1]))
    anNumbers.writeTable('sr_table_pred.tex', 'lccc', 'Estimator set & shift at 4M & prediction (WP3a) & pull \\\\',
                         rows, __file__)
    for v in ('P2', 'P5'):
        x, e = sh(v, NOM)
        m, s = mdc['pred' + v][NOM]
        put(VMAC[v] + 'Nom', x, e)
        put(VMAC[v] + 'Pred', m, s, 3)
        put(VMAC[v] + 'Pull', pulls[v][0], d=1)
        N['sr%sMaxPull' % VMAC[v]] = '%.1f' % max(abs(p) for p in pulls[v])
    # every variation, nominal set, all parameters
    for v in VARS + ['H0r']:
        for p in EVEN:
            put('%s%s' % (VMAC[v], PMAC[p]), *sh(v, NOM, p))
    x, e = sh('P5', NOM, 'Re_rho_pm')
    # sigma of the nominal set at 4M and the step-2 projection
    sig = {lab: [E['shift'][v][lab]['sigma']['rho_00'] for v in PYTHIA] for lab in E['shift']['P1']
           if 'rho_00' in E['shift']['P1'][lab]['free']}
    med = {lab: float(np.median(s)) for lab, s in sig.items()}
    put('SigmaNom', med[NOM], d=4, signed=False)
    put('SigmaNomMin', min(sig[NOM]), d=4, signed=False)
    put('SigmaNomMax', max(sig[NOM]), d=4, signed=False)
    put('SigmaNomPred', mdc['predSigmaNominal'], d=4, signed=False)
    tw = {lab: med[lab] * np.sqrt(4 / 12) for lab in med}
    put('SigmaTwelveMin', min(tw[c] for c in CANDIDATES), signed=False)
    put('SigmaTwelveMax', max(tw[c] for c in CANDIDATES), signed=False)
    put('SigmaTwelveLow', med[NOM] * (1 + mdc['sigmaScaleUncertainty']) * np.sqrt(4 / 12), signed=False)
    put('NforTarget', 4 * (med[NOM] / 0.0025) ** 2, d=1, signed=False)
    put('NforTargetLow', 4 * (med[NOM] * (1 + mdc['sigmaScaleUncertainty']) / 0.0025) ** 2, d=1, signed=False)
    rows = []
    for tex, labs in SIGMA_ROWS:
        cells = []
        s = med[labs[0]]
        n = [fmtN(4 * (med[lab] / 0.0025) ** 2) for lab in labs]
        cells += ['%.4f' % s, '--'.join(sorted(set(n), key=float)) + 'M', '%.4f' % (s * np.sqrt(4 / 12))]
        reD = [E['shift'][v][labs[0]]['sigma'].get('Re_D') for v in PYTHIA]
        if reD[0] is not None:
            m = float(np.median(reD))
            o = [float(np.median([E['shift'][v][labs[0]]['sigma'][p] for v in PYTHIA])) for p in ('Re_rho_pm', 'Im_D')]
            cells += ['%.4f' % m, fmtN(4 * (m / 0.0025) ** 2) + 'M', '%.4f, %.4f' % tuple(o)]
        else:
            cells += ['', '', '']
        rows.append('%s & %s \\\\' % (tex, ' & '.join(cells)))
    anNumbers.writeTable('sr_table_sigma.tex', 'lcccccc',
                         'Estimator set & $\\sigma(\\rho_{00})$, 4M & $N$ for 0.0025 & $\\sigma(\\rho_{00})$, 12M & '
                         '$\\sigma(\\Re D)$, 4M & $N$ for $\\Re D$ 0.0025 & $\\sigma(\\Re\\rho_{+-}, \\Im D)$ \\\\', rows,
                         __file__, resize=True)
    # E - truth set
    for v in ('P2', 'H0'):
        put(VMAC[v] + 'EminusTruth', *E['eMinusTruth'][v][NOM])
    put('PtwoEminusTruthDecl', *E['eMinusTruth']['P2']['declustering, pair frame'])
    put('PtwoTruthSet', *sh('P2', HP))
    put('PfiveTruthSet', *sh('P5', HP))
    put('HzeroTruthSet', *sh('H0', HP), d=3)
    put('PoneTruthSetReD', *sh('P1', HP, 'Re_D'))
    # pullControl of every variation against 0
    for v in VARS:
        N['sr%sPullRms' % VMAC[v]] = '%.1f' % E['pullControl'][v]['rms']
    # every Pythia variation moves some set by more than this many sigma (rho_00)
    pythiaMin = min(max(abs(E['shift'][v][lab]['shift']['rho_00'] / E['shift'][v][lab]['sigma']['rho_00'])
                        for lab, _ in SETS[:17]) for v in PYTHIA[1:])
    N['srPythiaMinMaxSetPull'] = '%.1f' % pythiaMin
    # v - P1, nominal set
    rows = []
    for v in VARS[1:]:
        for lab in VSP1_SETS:
            x = E['vsPone'][v][lab]
            rows.append('%s & %s & %s \\\\' % (v if lab == NOM else '', dict(SETS)[lab],
                                                 ' & '.join(pm(*x[p]) if p in x else '' for p in EVEN)))
    anNumbers.writeTable('sr_table_vsPone.tex', 'llccccc', '$v$ & set ($v - P1$) & %s \\\\' %
                         ' & '.join(PTEX[p] for p in EVEN), rows, __file__, resize=True)
    for v in VARS[1:]:
        put('%sVsPoneRhoZero' % VMAC[v], *E['vsPone'][v][NOM]['rho_00'])
        put('%sVsPoneReD' % VMAC[v], *E['vsPone'][v][NOM]['Re_D'])
    # P1 Re D in the sets that fit it
    reDsets = [(lab, sh('P1', lab, 'Re_D')) for lab, _ in SETS[:17] if 'Re_D' in E['shift']['P1'][lab]['free']]
    vals = [x for _, (x, e) in reDsets]
    zs = [x / e for _, (x, e) in reDsets]
    put('PoneReDSetsMin', min(vals), d=3)
    put('PoneReDSetsMax', max(vals), d=3)
    put('PoneReDSetsPullMin', min(zs), d=1)
    put('PoneReDSetsPullMax', max(zs), d=1)
    put('PoneReDPull', zs[0], d=1)
    put('PoneEtwoChargedRho', *sh('P1', 'E2C n=2 charged: spectrum + alignment'))
    put('PoneEtwoAllRho', *sh('P1', 'E2C n=2 all: spectrum + alignment'))
    for key, lab in (('EtwoCharged', 'E2C n=2 charged: spectrum + alignment'), ('EtwoAll', 'E2C n=2 all: spectrum + alignment')):
        x, e = sh('P1', lab)
        put('Pone%sPull' % key, x / e, d=1)
    # mean of P2-P8 Re D and P0, P1 against it (2.6)
    reD = np.array([sh(v, NOM, 'Re_D')[0] for v in PYTHIA[1:]])
    put('PtwoPeightReDMean', reD.mean())
    put('PtwoPeightReDSpread', reD.std(ddof=1), signed=False)
    # events
    for v in ('H0', 'H1'):
        N['sr%sCommon' % VMAC[v]] = '%d' % E['events'][v]['common']
        N['sr%sDropped' % VMAC[v]] = '%d' % E['events'][v]['nominalOnly']
    N['srCommonEvents'] = '%d' % E['events']['P1']['common']
    N['srHzerorCommon'] = '%d' % E['events']['H0r']['common']
    N['srHzerorOnly'] = '%d' % E['events']['H0r']['variationOnly']

    # nulls
    c = E['pullControl']['P1']
    N['srNullPulls'] = '%d' % c['values']
    N['srNullRms'] = '%.2f' % c['rms']
    N['srNullBandLo'], N['srNullBandHi'] = ('%.2f' % x for x in c['nullRms95'])
    N['srNullMaxPull'] = '%.2f' % c['maxAbs']
    N['srNullMaxP'] = '%.3f' % c['pMaxAbs']
    c2 = R['plant']['null']
    N['srNullPlantRms'] = '%.2f' % c2['rms']
    N['srNullPlantMaxPull'] = '%.2f' % c2['maxAbs']
    N['srNullPlantMaxP'] = '%.2f' % c2['pMaxAbs']
    ns = E['nullSplit']
    N['srNullRmsNoReD'] = '%.2f' % ns['noReD']['rms']
    N['srNullPullsNoReD'] = '%d' % ns['noReD']['values']
    N['srNullRmsNoReDImD'] = '%.2f' % ns['noReDImD']['rms']
    N['srNullPullsNoReDImD'] = '%d' % ns['noReDImD']['values']
    ch = E['pullControl']['H0r']
    N['srHzerorRms'] = '%.2f' % ch['rms']
    N['srHzerorMaxPull'] = '%.2f' % ch['maxAbs']
    N['srHzerorMaxP'] = '%.2f' % ch['pMaxAbs']
    N['srHzerorPRmsLow'] = '%.2f' % ch['pRmsAtMostObservedIfSigmaTimes']['1.15']
    x, e = sh('H0r', NOM, 'Re_D')
    m, s = mdc['pilotHzeroReD']
    w1, w2 = 1 / e ** 2, 1 / s ** 2
    comb, combE = (w1 * x + w2 * m) / (w1 + w2), 1 / np.sqrt(w1 + w2)
    put('HzerorReDShort', x, e, d=3)
    put('HzerorReDComb', comb, combE, d=3)
    put('HzerorReDCombPull', comb / combE, d=1, signed=False)
    put('HzerorReDPull', x / e, d=1)
    nl = R['nulls']
    for key, mac in (('P1', 'Pone'), ('H0r', 'Hzeror'), ('P1_unpaired', 'Unpaired')):
        for p in EVEN + ['P2 naive']:
            if p in nl[key]['rmsPull'] and nl[key]['rmsPull'][p] == nl[key]['rmsPull'][p]:
                N['srChunk%s%s' % (mac, PMAC.get(p, 'PtwoNaive'))] = '%.2f' % nl[key]['rmsPull'][p]
    t = nl['P1']['total']
    put('ChunkPoneReD', t['shift']['Re_D'], t['sigma']['Re_D'])
    put('ChunkPoneRho', t['shift']['rho_00'], t['sigma']['rho_00'])
    put('ChunkPoneReDInvVar', *nl['P1']['ReDInvVar'])
    N['srChunkPoneReDNegative'] = '%d' % nl['P1']['ReDNegative']
    N['srChunkPoneReDMaxPull'] = '%.2f' % nl['P1']['ReDMaxAbsPull']
    rows = ['P1 $-$ P0, all sets (200 replicas) & %d & %d pulls, rms %.2f (band %.2f--%.2f), largest %.2f ($p$ %.3f) \\\\'
            % (E['events']['P1']['common'], c['values'], c['rms'], *c['nullRms95'], c['maxAbs'], c['pMaxAbs']),
            'P1 $-$ P0, all sets (plant job, 100 replicas) & %d & rms %.2f (band %.2f--%.2f), largest %.2f ($p$ %.2f) \\\\'
            % (E['events']['P1']['common'], c2['rms'], *c2['nullRms95'], c2['maxAbs'], c2['pMaxAbs']),
            'P1 $-$ P0, nominal set, $\\Re D$ & & %s ($%+.1f\\sigma$) \\\\' % (pm(*sh('P1', NOM, 'Re_D')), zs[0]),
            'P1 $-$ P0, E2C $n=2$ charged, $\\rho_{00}$ & & %s ($%+.1f\\sigma$) \\\\' % (
                pm(*sh('P1', 'E2C n=2 charged: spectrum + alignment')), sh('P1', 'E2C n=2 charged: spectrum + alignment')[0]
                / sh('P1', 'E2C n=2 charged: spectrum + alignment')[1]),
            'H0r $-$ H0, all sets & %d & %d pulls, rms %.2f (band %.2f--%.2f), largest %.2f ($p$ %.2f) \\\\'
            % (E['events']['H0r']['common'], ch['values'], ch['rms'], *ch['nullRms95'], ch['maxAbs'], ch['pMaxAbs']),
            'H0r $-$ H0, nominal set, $\\Re D$ & & %s; with the pilot %s \\\\' % (pm(x, e, 4), pm(comb, combE, 3)),
            'H0r $-$ H0, nominal set, other & & %s \\\\' % ', '.join('%s %s' % (PTEX[p], pm(*sh('H0r', NOM, p)))
                                                                    for p in EVEN if p != 'Re_D')]
    for key, tex in (('H0r', 'H0r $-$ H0 per group of 10 chunks (%d groups)'), ('P1', 'P1 $-$ P0 per group of 10 chunks (%d groups)'),
                     ('P1_unpaired', 'planted defect: P1 unpaired bootstrap (%d groups)')):
        rp = nl[key]['rmsPull']
        rows.append((tex % nl[key]['groups']) + ' & & rms of the pulls: %s \\\\' % ', '.join(
            '%s %.2f' % (PTEX.get(p, '$P_2$ naive'), rp[p]) for p in EVEN + ['P2 naive'] if rp.get(p) == rp.get(p)))
    anNumbers.writeTable('sr_table_nulls.tex', 'lcl', 'Null & common events & result \\\\', rows, __file__,
                         resize=True)
    # injected truth at 4M
    rows = []
    for par in ('rho_00', 'Re_rho_pm', 'Re_D'):
        pl = R['plant']['plants'][par]
        rc = pl['recovered'][par]
        nom = rc[NOM]
        vals = [x for x, _ in rc.values()]
        cc = pl['control']
        extra = ' ($\\Im D$ %+.4f)' % pl['recovered']['Im_D'][NOM][0] if par == 'Re_D' else ''
        rows.append('%s $+ %.3f$ & %s%s & $%+.4f$ to $%+.4f$ & %d, rms %.2f (band %.2f--%.2f), largest %.1f ($p$ %.2f) \\\\'
                    % (PTEX[par], pl['delta'], pm(*nom), extra, min(vals), max(vals), cc['values'], cc['rms'],
                       *cc['nullRms95'], cc['maxAbs'], cc['pMaxAbs']))
        put('Plant%s' % PMAC[par], nom[0], nom[1])
        N['srPlant%sRms' % PMAC[par]] = '%.2f' % cc['rms']
    anNumbers.writeTable('sr_table_plant.tex', 'lccl', 'Plant & recovered, nominal set & range over sets & pulls '
                         'against the injected value \\\\', rows, __file__, resize=True)

    # T3: all-event truth
    T = R['truth']
    rows = []
    cols = ['had_lab all', 'had_lab pt200-450', 'had_top all', 'lep_top all', 'lep_top ptWl>180']
    nomRow = T['t1P1']['rows']        # P0's own (ii) - (i), from a paired file
    rows.append('P0 & %s \\\\' % ' & '.join(pm(nomRow[c]['nominal ii - i']['shift']['rho_00'],
                                                nomRow[c]['nominal ii - i']['sigma']['rho_00'], 5) for c in cols))
    for s in TRUTH_SAMPLES[1:9]:
        r = T[s]['rows']
        rows.append('%s $-$ P0 & %s \\\\' % (s[2:], ' & '.join(pm(r[c]['ii: sample - nominal']['shift']['rho_00'],
                                                                     r[c]['ii: sample - nominal']['sigma']['rho_00'], 5)
                                                                  for c in cols)))
    for s in ('t1H0', 't1H1'):
        r = T[s]['rows']
        rows.append('%s (ii $-$ i) & %s \\\\' % (s[2:], ' & '.join(pm(r[c]['sample ii - i']['shift']['rho_00'],
                                                                      r[c]['sample ii - i']['sigma']['rho_00'], 5) for c in cols)))
    r = T['t1H0r']['rows']
    rows.append('H0r $-$ H0 (%d common) & %s \\\\' % (T['t1H0r']['events']['common'], ' & '.join(
        pm(r[c]['ii: sample - nominal']['shift']['rho_00'], r[c]['ii: sample - nominal']['sigma']['rho_00'], 5)
        for c in cols)))
    anNumbers.writeTable('sr_table_truth.tex', 'lccccc', 'Sample & had, lab, all & had, lab, window & had, top, all & '
                         'lep, top, all & lep, top, $p_T(W_\\ell) > 180$ \\\\', rows, __file__, resize=True)
    g = lambda s, c, k='ii: sample - nominal', p='rho_00': (T[s]['rows'][c][k]['shift'][p], T[s]['rows'][c][k]['sigma'][p])  # noqa: E731
    put('TruthPzeroHadLab', *g('t1P1', 'had_lab all', 'nominal ii - i'), d=5)
    put('TruthPzeroHadWindow', *g('t1P1', 'had_lab pt200-450', 'nominal ii - i'), d=5)
    put('TruthPzeroLepTop', *g('t1P1', 'lep_top all', 'nominal ii - i'), d=5)
    m, s = mdc['predPzeroHadLabAll']
    x, e = g('t1P1', 'had_lab all', 'nominal ii - i')
    put('TruthPzeroHadLabPull', (x - m) / np.hypot(e, s), d=1)
    put('TruthPtwoHadLab', *g('t1P2', 'had_lab all'), d=5)
    put('TruthPtwoHadLabPull', g('t1P2', 'had_lab all')[0] / g('t1P2', 'had_lab all')[1], d=2, signed=False)
    put('TruthPeightHadLab', *g('t1P8', 'had_lab all'), d=5)
    bound = max(abs(g(s, 'had_lab all')[0]) + 2 * g(s, 'had_lab all')[1] for s in TRUTH_SAMPLES[1:9])
    boundW = max(abs(g(s, 'had_lab pt200-450')[0]) + 2 * g(s, 'had_lab pt200-450')[1] for s in TRUTH_SAMPLES[1:9])
    put('TruthPythiaBound', bound, d=5, signed=False)
    put('TruthPythiaBoundWindow', boundW, d=5, signed=False)
    for s, mac in (('t1H0', 'Hzero'), ('t1H1', 'Hone')):
        for c, cm in (('had_lab all', 'HadLab'), ('had_lab pt200-450', 'HadWindow'), ('had_top all', 'HadTop'),
                      ('lep_top all', 'LepTop'), ('lep_top ptWl>180', 'LepTopHigh')):
            put('Truth%s%s' % (mac, cm), *g(s, c, 'sample ii - i'), d=5)
    x, e = g('t1H1', 'lep_top all', 'sample ii - i')
    xu, eu = g('U_t1H1', 'lep_top all', 'sample ii - i')
    m, s = mdc['predHoneLepTop']
    put('TruthHoneLepTopU', xu, eu, d=5)
    put('TruthHoneLepTopPull', (x - m) / np.hypot(e, s), d=1)
    put('TruthHoneLepTopUPull', (xu - m) / np.hypot(eu, s), d=1)
    put('TruthHonePred', m, s)
    x, e = g('t1H0', 'had_top all', 'sample ii - i')
    m, s = mdc['predHzeroHadTop']
    put('TruthHzeroHadTopPull', (x - m) / np.hypot(e, s), d=1)
    x, e = g('t1H0', 'lep_top all', 'sample ii - i')
    m, s = mdc['predHzeroLepTop']
    put('TruthHzeroLepTopPull', (x - m) / np.hypot(e, s), d=1)
    put('TruthHoneReDLab', *g('t1H1', 'had_lab all', p='Re_D'))
    put('TruthPoneReDWindow', *g('t1P1', 'had_lab pt200-450', p='Re_D'))
    put('TruthHoneMinusHzeroWindow', g('t1H1', 'had_lab pt200-450')[0] - g('t1H0', 'had_lab pt200-450')[0])
    put('TruthUPzeroLepTop', *g('U_t1P0', 'lep_top all', 'sample ii - i'), d=5)
    put('TruthUPzeroLepTopHigh', *g('U_t1P0', 'lep_top ptWl>180', 'sample ii - i'), d=5)
    put('TruthUHoneLepTopHigh', *g('U_t1H1', 'lep_top ptWl>180', 'sample ii - i'), d=5)

    # recoil maps: the reshuffle table, bins, frame split
    rc = R['recoil']
    hb = lambda t, lab='all': rc[t]['blocks'][lab]  # noqa: E731
    rows = []
    for t, tex in (('P0', 't1P0'), ('H1', 't1H1'), ('tmpl', 'template dipole, same code')):
        hi = rc[t]['blocks'].get('LHE ptWl > 180 GeV')
        rows.append('%s & %s & %s & %s \\\\' % (tex, pm(hb(t)['dRho'], hb(t)['dRhoErr'], 5),
                                               pm(hi['dRho'], hi['dRhoErr'], 5) if t != 'tmpl' else '',
                                               pm(hb(t)['dFplus'], hb(t)['dFplusErr'], 5)))
    anNumbers.writeTable('sr_table_recoil.tex', 'lccc', 'Sample & $\\rho_{00}$ (ii) $-$ (i), all & LHE $p_T(W_\\ell) > '
                         '180$~GeV & $F_+$ (ii) $-$ (i) \\\\', rows, __file__)
    put('HelPzero', hb('P0')['dRho'], hb('P0')['dRhoErr'], d=5)
    put('HelPzeroHigh', hb('P0', 'LHE ptWl > 180 GeV')['dRho'], hb('P0', 'LHE ptWl > 180 GeV')['dRhoErr'], d=5)
    put('HelHone', hb('H1')['dRho'], hb('H1')['dRhoErr'], d=5)
    m, s = mdc['predHoneLepTop']
    put('HelHonePull', (hb('H1')['dRho'] - m) / np.hypot(hb('H1')['dRhoErr'], s), d=1)
    put('HelHoneHigh', hb('H1', 'LHE ptWl > 180 GeV')['dRho'], hb('H1', 'LHE ptWl > 180 GeV')['dRhoErr'], d=5)
    put('HelHoneFirst', hb('H1', 'first W copy (lepton carried back) instead of the last')['dRho'], d=5)
    put('HelHoneFplus', hb('H1')['dFplus'], hb('H1')['dFplusErr'], d=5)
    put('HelTmpl', hb('tmpl')['dRho'], hb('tmpl')['dRhoErr'], d=5)
    put('HelTmplFplus', hb('tmpl')['dFplus'], hb('tmpl')['dFplusErr'], d=5)
    put('HelTmplPilot', mdc['pilotTemplateHone'], d=5)
    dd = hb('H1')['dRho'] - hb('tmpl')['dRho']
    put('HelHoneVsTmplPull', dd / np.hypot(hb('H1')['dRhoErr'], hb('tmpl')['dRhoErr']), d=1, signed=False)
    put('HelHoneVsTmplFplusPull', (hb('H1')['dFplus'] - hb('tmpl')['dFplus']) / np.hypot(hb('H1')['dFplusErr'],
                                                                                         hb('tmpl')['dFplusErr']),
        d=1, signed=False)
    put('HelHoneMeanAbsDc', rc['H1']['meanAbsDc'], d=3, signed=False)
    p = rc['ptBins']
    rows = []
    for bT, bH in zip(p['template'], p['H1']):
        lab = '$>%d$' % bT['lo'] if bT['hi'] > 1e8 else '%d--%d' % (bT['lo'], bT['hi'])
        rows.append('%s & %.3f & %s & %.3f & %s & %.3f \\\\' % (lab, bT['fraction'], pm(bT['dRho'], bT['err'], 4),
                                                              bH['fraction'], pm(bH['dRho'], bH['err'], 4),
                                                              bH['meanAbsDc']))
    for name, tex in (('c1', '$\\cos\\theta^*_\\mathrm{(i)}$'), ('mt', 'LHE $m_t$'), ('mW', 'LHE $m_W$'),
                      ('mbX', '$m_{bX}$')):
        for b in rc['H1bins'][name]:
            lab = '%s $\\geq %g$' % (tex, b['lo']) if b['hi'] > 900 else '%s $[%g, %g)$' % (tex, b['lo'], min(b['hi'], 1))\
                if name == 'c1' else '%s $[%g, %g)$' % (tex, b['lo'], b['hi'])
            rows.append('%s & & & %.3f & %s & \\\\' % (lab, b['fraction'], pm(b['dRho'], b['err'], 4)))
    anNumbers.writeTable('sr_table_hbins.tex', 'lccccc', 'LHE $p_T(W_\\ell)$ [GeV] or bin & template fraction & '
                         'template $\\Delta\\rho_{00}$ & H1 fraction & H1 $\\Delta\\rho_{00}$ & H1 '
                         '$\\langle|c_2-c_1|\\rangle$ \\\\', rows, __file__, resize=True)
    put('HbinLowHone', p['H1'][0]['dRho'], p['H1'][0]['err'])
    put('HbinLowTmpl', p['template'][0]['dRho'], p['template'][0]['err'])
    put('HbinLowPull', (p['H1'][0]['dRho'] - p['template'][0]['dRho']) / np.hypot(p['H1'][0]['err'], p['template'][0]['err']),
        d=1, signed=False)
    put('HbinFolded', p['H1folded'], d=5)
    put('HbinMbxLowShare', p['mbxLowShare']['H1'], d=2, signed=False)
    put('HbinMbxLowShareTmpl', p['mbxLowShare']['template'], d=3, signed=False)
    put('HbinFiftyHone', p['H1'][1]['dRho'], p['H1'][1]['err'])
    put('HbinFiftyTmpl', p['template'][1]['dRho'], p['template'][1]['err'])
    for i, mac in ((0, 'Low'), (2, 'Mid'), (4, 'High')):
        put('HbinDc%s' % mac, p['H1'][i]['meanAbsDc'], d=3, signed=False)
        put('HbinRho%s' % mac, p['H1'][i]['dRho'], p['H1'][i]['err'], d=4)
    hbn = rc['H1bins']
    put('HbinCOneLow', hbn['c1'][0]['dRho'], d=3)
    put('HbinCOneCentral', hbn['c1'][2]['dRho'], d=3)
    put('HbinCOneHigh', hbn['c1'][-1]['dRho'], d=3)
    put('HbinMtLow', hbn['mt'][0]['dRho'])
    put('HbinMtHigh', hbn['mt'][-1]['dRho'])
    put('HbinMwLow', hbn['mW'][0]['dRho'])
    put('HbinMwHigh', hbn['mW'][-1]['dRho'])
    upTo40 = [b['dRho'] for b in hbn['mbX'][:-1]]
    put('HbinMbxMax', max(upTo40))
    put('HbinMbxMin', min(upTo40))
    put('HbinMbxHigh', hbn['mbX'][-1]['dRho'])
    fr = rc['frame']
    rows = []
    for smp in ('H0', 'H1', 'P0'):
        r = fr[smp]['rows']
        kept = 'window, top angle kept' if smp != 'H1' else 'window, lab angle kept'
        rest = 'window, top angle changed' if smp != 'H1' else 'window, lab angle changed'
        # H1 moves nearly every top-frame angle: its kept column is the lab angle, unchanged by construction
        keptCell = ('(lab angle kept, %.1f\\%%: 0.0000)' % (100 * r[kept]['fraction']) if smp == 'H1' else
                    '%s (%.1f\\%%)' % (pm(*r[kept]['lab']), 100 * r[kept]['fraction']))
        rows.append('%s & %s & %s & %s (%.1f\\%%) & %s \\\\' % (
            smp, pm(*r['window all']['lab']), keptCell, pm(*r[rest]['lab'], 4 if smp == 'P0' else 3),
            100 * r[rest]['fraction'], pm(*r['window all']['top'])))
    anNumbers.writeTable('sr_table_frame.tex', 'lcccc', 'Sample & lab, all & lab, angle kept & lab, the rest & '
                         'top frame, all \\\\', rows, __file__, resize=True)
    put('FrameHzeroLab', *fr['H0']['rows']['window all']['lab'])
    put('FrameHzeroKept', *fr['H0']['rows']['window, top angle kept']['lab'])
    put('FrameHzeroKeptShare', 100 * fr['H0']['keptTop'], d=1, signed=False)
    put('FrameHzeroKeptPart', fr['H0']['keptTop'] * fr['H0']['rows']['window, top angle kept']['lab'][0])
    hzRest = fr['H0']['rows']['window, top angle changed']
    put('FrameHzeroRestPart', hzRest['fraction'] * hzRest['lab'][0], hzRest['fraction'] * hzRest['lab'][1])
    put('FrameHzeroWindowEvents', fr['H0']['window'], d=0, signed=False)
    put('FrameHzeroLepLab', *fr['H0']['rows']['lep all']['lab'])
    put('FrameHoneLab', *fr['H1']['rows']['window all']['lab'])
    put('FrameHoneKeptShare', 100 * fr['H1']['keptLab'], d=1, signed=False)
    put('FrameHoneTop', *fr['H1']['rows']['window all']['top'])
    put('FramePzeroKept', *fr['P0']['rows']['window, top angle kept']['lab'])
    put('FramePzeroKeptShare', 100 * fr['P0']['keptTop'], d=0, signed=False)
    put('FrameHzeroLepHighLab', *fr['H0']['rows']['lep ptWl>180']['lab'])
    put('FrameHoneLepHighTop', *fr['H1']['rows']['lep ptWl>180']['top'])

    # nch and soft sides
    nc = R['nch']['vsP0']['nch']
    pz = nc['t1P0']
    rows = ['P0 $n_\\mathrm{ch}$ & $%.3f \\pm %.3f$ & %d events \\\\' % (pz['mean'], pz['error'], pz['events'])]
    for wk, tex in (('weight fsrdefhi', 'P0 weight FSR $\\mu_R\\times\\frac12$'), ('weight fsrdeflo', 'P0 weight FSR $\\mu_R\\times2$')):
        x = pz[wk]
        rows.append('%s & %s & $N_\\mathrm{eff}/N$ %.2f \\\\' % (tex, pm(x['shift'], x['error'], 3), x['NeffOverN']))
    for v, tex in (('P1', 'reseed'), ('P2', 'recoil to $b$'), ('P3', 'recoil to $W$'), ('P4', 'CR1'), ('P5', 'CR2'),
                   ('P6', 'early resonance decays'), ('P7', 'CP5 up'), ('P8', 'CP5 down'), ('H0', 'Herwig angular ordered'),
                   ('H1', 'Herwig dipole')):
        x = nc['t1' + v]
        rows.append('%s $-$ P0 (%s) & %s & %d pairs \\\\' % (v, tex, pm(x['shift'], x['shiftError'], 3), x['pairs']))
    xr = R['nch']['vsH0']['nch']['t1H0r']
    rows.append('H0r $-$ H0 (chunks 0--99) & %s & %d pairs \\\\' % (pm(xr['shift'], xr['shiftError'], 3), xr['pairs']))
    anNumbers.writeTable('sr_table_nch.tex', 'lcc', 'Quantity & measured & \\\\', rows, __file__)
    put('NchPzero', pz['mean'], pz['error'], d=3, signed=False)
    put('NchFsrHi', pz['weight fsrdefhi']['shift'], pz['weight fsrdefhi']['error'], d=3)
    put('NchFsrLo', pz['weight fsrdeflo']['shift'], pz['weight fsrdeflo']['error'], d=3)
    put('NchFsrHiTwo', pz['weight fsrdefhi']['shift'], d=2)
    put('NchFsrLoTwo', pz['weight fsrdeflo']['shift'], d=2)
    for key, wk in (('FsrHi', 'weight fsrdefhi'), ('FsrLo', 'weight fsrdeflo')):
        m, s = mdc['pred' + key]
        x = pz[wk]
        put('Nch%sPred' % key, m, s, d=2)
        put('Nch%sPull' % key, (x['shift'] - m) / np.hypot(x['error'], s), d=1)
        N['srNch%sNeff' % key] = '%.2f' % x['NeffOverN']
    for v in VARS:
        x = nc['t1' + v]
        put('Nch%s' % VMAC[v], x['shift'], x['shiftError'], d=3)
    m, s = mdc['predPsixNch']
    put('NchPsixTwo', nc['t1P6']['shift'], nc['t1P6']['shiftError'], d=2)
    put('NchPsixPull', (nc['t1P6']['shift'] - m) / np.hypot(nc['t1P6']['shiftError'], s), d=2)
    put('NchHzeror', xr['shift'], xr['shiftError'], d=3)
    N['srNchEvents'] = '%d' % pz['events']
    so = R['nch']['vsP0']['soft']
    rows = []
    for smp, tex in (('t1H0', 't1H0, all 995 chunks'), ('t1H0r', 't1H0r, chunks 0--99'), ('t1P0', 't1P0, chunks 0--49'),
                     ('t1H1', 't1H1, chunks 0--49')):
        x = so[smp]
        h, l = x['hadronic'], x['leptonic']
        if h['rate'] > 0.5:       # H1: the dipole reshuffle moves nearly every side
            rows.append('%s & %d / %d = %.0f\\%% & %d / %d = %.0f\\%% & (every side moved) \\\\' % (
                tex, h['above'], h['soft'], 100 * h['rate'], l['above'], l['soft'], 100 * l['above'] / l['soft']))
            continue
        rows.append('%s & %d / %d = %.3f\\%% $\\pm$ %.3f\\%% & %d / %d & $\\chi^2$ %.0f for %d dof \\\\' % (
            tex, h['above'], h['soft'], 100 * h['rate'], 100 * h['error'], l['above'], l['soft'],
            x['hadronicChunks']['chi2'], x['hadronicChunks']['chunks'] - 1))
    anNumbers.writeTable('sr_table_soft.tex', 'lccc', 'Sample & hadronic & leptonic & homogeneity (hadronic) \\\\',
                         rows, __file__)
    h0 = so['t1H0']['hadronic']
    put('SoftHzero', 100 * h0['rate'], 100 * h0['error'], d=3, signed=False)
    put('SoftHzeroTwo', 100 * h0['rate'], 100 * h0['error'], d=2, signed=False)
    N['srSoftHzeroAbove'] = '%d' % h0['above']
    N['srSoftHzeroSides'] = '%d' % h0['soft']
    N['srSoftHzeroLepSides'] = '%d' % so['t1H0']['leptonic']['soft']
    N['srSoftHzeroChi'] = '%.0f' % so['t1H0']['hadronicChunks']['chi2']
    put('SoftHzeror', 100 * so['t1H0r']['hadronic']['rate'], 100 * so['t1H0r']['hadronic']['error'], d=3, signed=False)
    pyH = [100 * so['t1' + v]['hadronic']['rate'] for v in ['P0'] + PYTHIA]
    pyL = [100 * so['t1' + v]['leptonic']['rate'] for v in ['P0'] + PYTHIA]
    put('SoftPythiaHadMin', min(pyH), d=2, signed=False)
    put('SoftPythiaHadMax', max(pyH), d=2, signed=False)
    put('SoftPythiaLepMin', min(pyL), d=2, signed=False)
    put('SoftPythiaLepMax', max(pyL), d=2, signed=False)
    put('SoftPredLow', 100 * mdc['predSoftLow'], d=2, signed=False)
    put('SoftPredHigh', 100 * mdc['predSoftHigh'], d=2, signed=False)

    # D1
    D = R['d1']
    rows = []
    # observable: label, decimals of the P0 mean, of the scale shifts, the shift that scales the exclusion
    D1ROWS = [('W_n', '$W_n$', 2, 3, 'FSR'), ('W_outside2', '$W_\\mathrm{outside2}$', 4, 4, 'FSR'),
              ('W_xg', '$W_{x_g}$', 4, None, None), ('b_n', '$b_n$', 2, 3, 'FSR'),
              ('b_outside1', '$b_\\mathrm{outside1}$', 4, 4, 'FSR'), ('isr_n', 'ISR $n$', 1, 2, 'ISR'),
              ('isr_ptmax', 'ISR $p_T^{\\max}$ [GeV]', 1, None, None), ('ttbar_pt', '$p_T(t\\bar t)$ [GeV]', 1, 2, 'ISR'),
              ('n_all', '$n_\\mathrm{all}$', 1, None, None)]
    for k, tex, dm, ds_, kind in D1ROWS:
        r = D['rows'][k]
        ds = D['defShift'].get(k)
        de = 4 if r['err'] < 0.01 else int(1 - np.floor(np.log10(r['err'])))
        exc = ''
        if kind:
            ref = ds['fsrdefhi' if kind == 'FSR' else 'isrdefhi'][0]
            exc = '%.2f (%s)' % ((abs(r['diff']) + 3 * r['err']) / abs(ref), kind)
        rows.append('%s & %.*f & %s & $%+.1f$ & %s & %s & %s \\\\' % (
            tex, dm, r['meanP0'], pm(r['diff'], r['err'], de), r['pull'],
            '$%+.*f$' % (ds_, ds['fsrdefhi'][0]) if kind else '', '$%+.*f$' % (ds_, ds['isrdefhi'][0]) if kind else '',
            exc))
        put('Done%s' % k.replace('_', '').replace('2', 'two').replace('1', 'one').replace('ttbar', 'tt'),
            r['diff'], r['err'], d=de)
    anNumbers.writeTable('sr_table_done.tex', 'lcccccc', 'Observable & P0 & P1 $-$ P0 & pull & P0 FSR $\\mu_R\\times\\frac12$ '
                         '& P0 ISR $\\mu_R\\times\\frac12$ & excluded at $3\\sigma$ \\\\', rows, __file__, resize=True)
    N['srDoneEvents'] = '%d' % D['nP0']
    put('DoneWnPull', D['rows']['W_n']['pull'], d=1)
    put('DonebnPull', D['rows']['b_n']['pull'], d=1)
    ex = []
    for k in ('W_n', 'W_outside2', 'b_n', 'b_outside1'):
        r = D['rows'][k]
        ex.append((abs(r['diff']) + 3 * r['err']) / abs(D['defShift'][k]['fsrdefhi'][0]))
    put('DoneBoundMin', min(ex), d=2, signed=False)
    put('DoneBoundMax', max(ex), d=2, signed=False)
    put('DoneReDBound', max(ex) * mdc['vpolReDFsr'], d=3, signed=False)
    isr = 'Warning in SimpleSpaceShower::pT2nextQCD: weight above unity'
    n0, n1 = D['warnings'][isr]
    e0, e1 = D['jobs']['P0'][1], D['jobs']['P1'][1]
    r0, r1 = 1000 * n0 / e0, 1000 * n1 / e1
    put('DoneIsrCapPzero', r0, 1000 * np.sqrt(n0) / e0, d=1, signed=False)
    put('DoneIsrCapPone', r1, 1000 * np.sqrt(n1) / e1, d=1, signed=False)
    put('DoneIsrCapPull', (r1 - r0) / np.hypot(1000 * np.sqrt(n0) / e0, 1000 * np.sqrt(n1) / e1), d=0, signed=False)
    sm = 'Warning in SimpleSpaceShower::pT2nextQCD: small daughter PDF'
    put('DoneSmallPdfPzero', 1000 * D['warnings'][sm][0] / e0, d=0, signed=False)
    put('DoneSmallPdfPone', 1000 * D['warnings'][sm][1] / e1, d=0, signed=False)
    st = 'Error in SimpleSpaceShower::pT2nearThreshold: stuck in loop'
    put('DoneStuckPzero', 1000 * D['warnings'][st][0] / e0, d=1, signed=False)
    put('DoneStuckPone', 1000 * D['warnings'][st][1] / e1, d=1, signed=False)
    put('DoneCpu', (D['jobs']['P0'][2] + D['jobs']['P1'][2]) / 3600, d=1, signed=False)
    put('DoneCpuPzero', D['jobs']['P0'][2] / 3600, d=1, signed=False)
    put('DoneCpuPone', D['jobs']['P1'][2] / 3600, d=1, signed=False)
    corr = [abs(r['corr']) for k, r in D['rows'].items() if k != 'W_mass']
    put('DoneMaxCorr', max(corr), d=2, signed=False)
    put('DoneWmassCorr', D['rows']['W_mass']['corr'], d=2, signed=False)
    put('DoneWmass', D['rows']['W_mass']['diff'], D['rows']['W_mass']['err'], d=3)
    rr = [D['defShift'][k]['fsrredhi'][0] / D['defShift'][k]['fsrdefhi'][0] for k in ('W_n', 'W_outside2', 'b_n', 'b_outside1')]
    put('DoneRedOverDef', float(np.mean(rr)), d=2, signed=False)

    bm = R['recoil']['bMass']
    put('BMassProd', bm['production']['median'], d=2, signed=False)
    put('BMassTmpl', bm['template']['median'], d=1, signed=False)
    # constants quoted from the markdown
    put('MdCostStepOne', mdc['costStepOne'], d=0, signed=False)
    put('MdCostDtwo', mdc['costDtwo'], d=0, signed=False)
    put('MdEosDtwo', mdc['eosDtwo'], d=0, signed=False)
    put('MdCostDtwoHalf', mdc['costDtwoHalf'], d=0, signed=False)
    put('MdSigmaDtwo', mdc['sigmaDtwo'], d=4, signed=False)
    put('MdPilotHzeroReD', *mdc['pilotHzeroReD'], d=3)
    anNumbers.writeNumbers('numbers_showerread.tex', N, __file__)
    shiftFigure(R)
    return N


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='collect the step1_read outputs into result_showerread.json')
    a = ap.parse_args()
    if a.compute:
        print('wrote ' + anResults.writeResult('showerread', compute()))
        return
    R = anResults.readResult('showerread')
    print('read %s: %s' % (anResults.location('result_showerread.json'),
                           {k: v for k, v in R['meta'].items() if k != 'samples'}))
    report(R)


if __name__ == '__main__':
    main()
