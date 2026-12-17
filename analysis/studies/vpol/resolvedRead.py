"""Step-1 read of the resolved tier 1 (planning/wp3.md, study A): per bin of the hard-process hadronic W, the
statistical precision of the even density-matrix parameters per estimator set of the resolved candidates
(resolved.py), and the shift of the parameters fitted to each variation's estimator means with the nominal's
response, with its paired bootstrap uncertainty.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Inputs: the records <sample>_{tt,ak4,lhe}.npz and _meta.json of the nominal and the variations (records.py; read
from EOS); subsample mode with VPOL_QUICK=1.
Usage: python3 resolvedRead.py <nominal> [--variations S ...] [--controls S ...] [--weights NAME ...]
[--bins VAR E0 E1 ...] [--frame lab|top] [--sets S ...] [--phi-random] [--split-control] [--matched shower|lhe]
[--nboot N] [--plant DELTA --plant-params P ... --plant-modes M ...] [--out result.json]
  --variations, --controls: samples showered from the nominal's LHE events (controls: no physics change);
  --weights: shower weights of the nominal (meta psWeightNames), each a variation of the same events;
  --bins: the variable (hp_pt, hp_absy, hp_mtt) and its edges; every bin and the whole range are read (default hp_pt
  0 100 200 450);
  --frame top (C3): the dijet decay angles in the rest frame of the reconstructed top (resolved.topEstimators)
  against the quark-blind hard-process angles in the top frame (resolved.symmetricFlip), r_gen the symmetrised
  top-frame state, rho_00 alone free;
  --sets: the estimator sets of ALL_SETS (default R1 R2, with --frame top T2);
  --phi-random: A's no-information control, sigma only: R2 with the dijet azimuth turned by a uniform angle per
  candidate (resolved.turnAzimuth; no information on Re rho+-, Im rho+-, Re D, Im D), and its planted defect (the
  angle within +-0.1: the information kept);
  --split-control: the nominal's events split in two by LHE id (records.partOf): half 0 is the nominal (response
  and replicas), half 1 a control named '<nominal>/half1' (the same shower, independent events), with the plant as
  for --controls;
  --matched shower|lhe: every sample restricted to the candidates whose jets are matched to both quarks of its
  shower record (whose definition differs between generators) or of the LHE record (common to all samples); which
  candidates are matched depends on the shower, so the truth row's shift is part of the matched-only shift.
Per bin and set: sigma per 100 fb^-1 (records.projectedSigma) of the five even parameters; per variation the shift
(records.shiftWithError: LHE-paired Poisson replicas with the response resampled, seed and nIds shared by every bin,
set and variation, so that any two replicas can be subtracted), the truth row (even parameters of the hard-process
angles of the selected candidates) and, with --plant, the injected-truth rows (pairBenchmark.plantWeights with the
bin's r_gen). Then the pull statistics of the controls (pairBenchmark.pullControl over bins, sets and parameters) and
of the plants (plantControl).
Output: tables on stdout; with --out, JSON with every number, the replicas, and the inputs (samples, bins, selection
constants, md5 of the code).
"""
import argparse
import hashlib
import json
import os

import numpy as np

import pairBenchmark as pb
import records as rec
import resolved
import showerio
from bvana import polar

ALL_SETS = {
    'R1': ('R1 two-jet energy flow, finite boost', 'R1_', resolved.R1_EST),
    'R2': ('R2 dijet decay angles', 'R2_', resolved.R2_EST),
    'R1m': ('R1m two-jet energy flow, finite boost, massless jets', 'R1m_', resolved.R1_EST),
    'R2m': ('R2m dijet decay angles, massless jets', 'R2m_', resolved.R2_EST),
    # C3: the dijet decay angles in the rest frame of a hadronic top, rho_00 alone free
    'T2': ('T2 dijet decay angles, top frame', 'T2_', resolved.R2_EST),
    'T2bj': ('T2bj dijet decay angles, top from the true-b jet', 'T2bj_', resolved.R2_EST),
    'T2t': ('T2t dijet decay angles, true top', 'T2t_', resolved.R2_EST)}
DEFAULT_SETS = {'lab': ('R1', 'R2'), 'top': ('T2',)}
SETS = tuple(ALL_SETS[k] for k in DEFAULT_SETS['lab'])
TRUTH = 'truth set: hard-process harmonics'


def estimatorSets(d, sets=None):
    """(label, estimators (K, n)) of the sets (default SETS) and the truth set."""
    out = [(lab, np.array([d[pre + e] for e in names], dtype=float)) for lab, pre, names in (sets or SETS)]
    return out + [(TRUTH, pb.harmonics(d['thetaStar'], d['phiStar']))]


def load(sample, frame, psWeights=(), matched=None):
    """resolved.load; with frame 'top', thetaStar and phiStar are the quark-blind top-frame angles (C3); matched
    'shower' or 'lhe': only the candidates whose two jets are matched to the two quarks of the shower record or of the
    LHE record."""
    d = resolved.load(sample, psWeights=psWeights)
    if frame == 'top':
        d['thetaStar'], d['phiStar'] = d['thetaTop'], d['phiTop']
    if matched:
        keep = d[{'shower': 'matched', 'lhe': 'matchedLHE'}[matched]].astype(bool)
        full = {k: d[k] for k in ('matched', 'matchedLHE', 'w', 'hp_eta', 'hp_pt', 'hp_absy', 'hp_mtt')}
        d = {k: x[keep] for k, x in d.items()}
        d['_all'] = full
    return d


def matchedFractions(d, var, edges, blab):
    """Weighted fractions of the bin's candidates matched to the shower-record and to the LHE quarks, before any
    --matched restriction."""
    full = d.get('_all', d)
    kb = dict((b[0], b[2]) for b in binMasks(full, var, edges))[blab]
    return [float(np.average(full[c][kb], weights=full['w'][kb])) for c in ('matched', 'matchedLHE')]


def binMasks(d, var, edges):
    """[(label, (lo, hi), row mask)] of each bin and of the whole range, |eta(W)| < 2.4."""
    x = d[var]
    base = np.abs(d['hp_eta']) < 2.4
    bins = list(zip(edges[:-1], edges[1:])) + [(edges[0], edges[-1])]
    return [('%s %g-%g' % (var, lo, hi), (lo, hi), base & (x >= lo) & (x < hi)) for lo, hi in bins]


def sameLHE(a, b):
    """lheRow of b's candidates mapped to rows of a's LHE record (None: the same record)."""
    ia, ib = (rec.readNpz(s + '_lhe.npz', ['lheIndex'])['lheIndex'] for s in (a, b))
    return None if np.array_equal(ia, ib) else rec.lheMap(b, a)


def codeVersion():
    here = os.path.dirname(os.path.abspath(__file__))
    return {f: hashlib.md5(open(os.path.join(here, f), 'rb').read()).hexdigest()
            for f in ('resolved.py', 'resolvedRead.py', 'records.py', 'pairBenchmark.py')}


def compute(a):
    d = load(a.nominal, a.frame, a.weights, a.matched)
    half = None
    if a.split_control:
        part = rec.partOf(d['tt_lheId'], 2)
        half = {k: x[part == 1] for k, x in d.items()}
        d = {k: x[part == 0] for k, x in d.items()}
    if a.frame == 'top':
        free = ['rho_00']
    else:
        free = list(polar.EVEN)
    edges = [float(x) for x in a.bins[1:]]
    var = a.bins[0]
    bins = binMasks(d, var, edges)
    rgen = resolved.productionRho(a.nominal, [b[1] for b in bins], var=var, frame=a.frame)
    nIds = len(rec.readNpz(a.nominal + '_lhe.npz', ['weight'])['weight'])
    res = {'_inputs': {'nominal': a.nominal, 'variations': a.variations, 'controls': a.controls, 'sets': a.sets,
                       'weights': a.weights, 'matched': a.matched, 'phiRandom': a.phi_random, 'splitControl': a.split_control, 'bins': [var] + edges, 'frame': a.frame, 'nboot': a.nboot, 'quickStride': rec.quickStride(),
                       'selection': {'JET_PT': resolved.JET_PT, 'JET_ETA': resolved.JET_ETA,
                                     'LEP_DR': resolved.LEP_DR, 'MW_PAIR': resolved.MW_PAIR,
                                     'WINDOW': resolved.WINDOW, 'MAX_JETS': resolved.MAX_JETS},
                       'code': codeVersion()},
           '_bins': {}, '_events': {}}
    setsUsed = tuple(ALL_SETS[k] for k in (a.sets or DEFAULT_SETS[a.frame]))
    sets = estimatorSets(d, setsUsed)
    nom = {}
    phiSets = []
    if a.phi_random:
        g2, n = np.array([d['R2_' + e] for e in resolved.R2_EST], dtype=float), len(d['w'])
        rng = np.random.default_rng(29)
        phiSets = [('R2, azimuth randomised', resolved.turnAzimuth(g2, rng.uniform(-np.pi, np.pi, n))),
                   ('R2, azimuth turned within 0.1 (planted defect)', resolved.turnAzimuth(g2, rng.uniform(-0.1, 0.1, n)))]
    print('%s: %d candidates' % (a.nominal, len(d['w'])))
    for (blab, rng_, kb), r in zip(bins, rgen):
        res['_bins'][blab] = {'range': list(rng_), 'rGen': r.tolist(), 'candidates': int(kb.sum()),
                              'matchedFraction': matchedFractions(d, var, edges, blab)[0],
                              'matchedLHEFraction': matchedFractions(d, var, edges, blab)[1],
                              'yieldPer100fb': float(d['w'][kb].sum())}
        for nm in a.weights:
            x = d['ps_' + nm][kb]
            res['_bins'][blab]['neff_' + nm] = float(x.sum() ** 2 / (x ** 2).sum() / kb.sum())
        print('\n%s: %d candidates, matched %.3f, r_gen rho_00 %.4f' % (blab, kb.sum(),
                                                                         res['_bins'][blab]['matchedFraction'], r[1]))
        for lab, g in sets:
            k = kb & np.all(np.isfinite(g), axis=0)
            # sigma per 100 fb^-1 as records.projectedSigma, and the template term of this simulated sample
            s, st, _, _ = polar.projectedPrecision(g[:, k], d['thetaStar'][k], d['phiStar'][k], d['w'][k], r,
                                                   free=free, nboot=20, rng=np.random.default_rng(17), template=True)
            key = '%s | %s' % (blab, lab)
            res[key] = {'bin': blab, 'set': lab, 'truth': lab == TRUTH, 'jets': int(k.sum()), 'free': free,
                        'sigma': dict(zip(free, (float(x) for x in s))),
                        'sigmaTemplate': dict(zip(free, (float(x) for x in st))), 'shift': {}, 'shiftSigma': {},
                        'replicas': {}}
            nom[key] = (k, g[:, k], r)
            print('  %-40s %8d | %s | template %s' % (lab, k.sum(), '  '.join('%.4f' % x for x in s),
                                                      '  '.join('%.4f' % x for x in st)))
        for lab, g in phiSets:
            k = kb & np.all(np.isfinite(g), axis=0)
            s = polar.projectedPrecision(g[:, k], d['thetaStar'][k], d['phiStar'][k], d['w'][k], r, free=free,
                                         nboot=20, rng=np.random.default_rng(17))[0]
            res['%s | %s' % (blab, lab)] = {'bin': blab, 'set': lab, 'truth': False, 'control': 'noInformation',
                                            'jets': int(k.sum()), 'free': free,
                                            'sigma': dict(zip(free, (float(x) for x in s))), 'shift': {},
                                            'shiftSigma': {}, 'replicas': {}}
            print('  %-40s %8d | %s' % (lab, k.sum(), '  '.join('%.4f' % x for x in s)))
        res['%s | T_hp' % blab] = {'bin': blab, 'set': 'T_hp', 'truth': True, 'free': free, 'shift': {},
                                   'shiftSigma': {}, 'replicas': {}}

    def shifts(v, dv, ids, inN, inV):
        print('\nshift for %s' % v)
        setsV = dict(estimatorSets(dv, setsUsed))
        for (blab, rng_, kb), r in zip(bins, rgen):
            kbv = binMasks(dv, var, edges)[[b[0] for b in bins].index(blab)][2] & inV
            dvp = dv
            if '@' in v:
                par, delta, mode = v.split('@')[1].split(':')
                dvp = pb.plantWeights(dv, r, par, float(delta), mode)
            if '@' not in v and not v.startswith('w:'):
                res['_bins'][blab].setdefault('matchedOf', {})[v] = matchedFractions(dv, var, edges, blab)
            rows = [(lab, setsV[lab], None) for lab, _ in sets] + [('T_hp', np.array([dv['thetaStar'],
                                                                                       dv['phiStar']]), rec.truthEven)]
            for lab, gv, fit in rows:
                key = '%s | %s' % (blab, lab)
                if fit is None:
                    k, g, _ = nom[key]
                    g = g[:, inN[k]]
                    k = k & inN
                else:
                    k = kb & inN
                    g = np.array([d['thetaStar'][k], d['phiStar'][k]])
                kv = kbv & np.all(np.isfinite(gv), axis=0)
                sh, er, reps = rec.shiftWithError(d, k, g, r, dvp, kv, gv[:, kv], free=free, nboot=a.nboot,
                                                  rng=np.random.default_rng(23), ids=ids, nIds=nIds, fit=fit,
                                                  resampleResponse=fit is None)
                res[key]['shift'][v] = dict(zip(free, (float(x) for x in sh)))
                res[key]['shiftSigma'][v] = dict(zip(free, (float(x) for x in er)))
                res[key]['replicas'][v] = reps.tolist()
                print('  %-24s %-40s %8d | %s' % (blab, lab, kv.sum(), '  '.join(
                    '%+.4f +- %.4f' % (x, y) for x, y in zip(sh, er))))

    allN = np.ones(len(d['w']), bool)
    for v in a.weights:
        dv = dict(d, w=d['w'] * d['ps_' + v])
        shifts('w:' + v, dv, (d['lheRow'], d['lheRow']), allN, allN)
    for v in a.variations + a.controls:
        if half is not None and v == a.nominal + '/half1':
            dv = half
            inN, inV = np.ones(len(d['w']), bool), np.ones(len(dv['w']), bool)
            res['_events'][v] = {'nominalHalf': len(d['w']), 'controlHalf': len(dv['w'])}
            ids = (d['lheRow'], dv['lheRow'])        # one LHE record, disjoint rows: independent counts
        else:
            dv = load(v, a.frame, matched=a.matched)
            idsN = rec.readNpz(a.nominal + '_tt.npz', ['event', 'lheId'])['lheId']
            idsV = rec.readNpz(v + '_tt.npz', ['event', 'lheId'])['lheId']
            kn, _, counts = showerio.commonEvents(idsN, idsV)
            both = idsN[kn]
            inN, inV = np.isin(d['tt_lheId'], both), np.isin(dv['tt_lheId'], both)
            res['_events'][v] = dict(counts, nominalRowsDropped=int((~inN).sum()),
                                     variationRowsDropped=int((~inV).sum()))
            m = sameLHE(a.nominal, v)
            ids = (d['lheRow'], dv['lheRow'] if m is None else m[dv['lheRow']])
        shifts(v, dv, ids, inN, inV)
        if a.plant is not None and v in a.controls:
            for par in a.plant_params:
                for mode in a.plant_modes:
                    shifts('%s@%s:%g:%s' % (v, par, a.plant, mode), dv, ids, inN, inV)
        del dv
    return res, bins


def summary(res, a):
    out = {}
    sets_ = {k: r for k, r in res.items() if not k.startswith('_')}
    est = {k: r for k, r in sets_.items() if not r.get('truth')}
    for v in a.controls:
        out['control ' + v] = c = pb.pullControl(est, v)
        print('\ncontrol %s: %d pulls (bins x sets x parameters), rms %.3f (null 95%% [%.2f, %.2f]; %.1f effective), '
              'largest |pull| %.2f (null p %.3f)' % (v, c['values'], c['rms'], *c['nullRms95'], c['effective'],
                                                    c['maxAbs'], c['pMaxAbs']))
        if a.plant is None:
            continue
        for par in a.plant_params:
            for mode in a.plant_modes:
                lab = '%s@%s:%g:%s' % (v, par, a.plant, mode)
                out['plant ' + lab] = c = pb.plantControl(est, lab, v, par, a.plant)
                rec_ = [est[k]['shift'][lab][par] - est[k]['shift'][v][par] for k in est]
                print('plant %-40s recovered %s: %.4f-%.4f; %d pulls, rms %.2f (null 95%% [%.2f, %.2f]), largest '
                      '%.1f (p %.3f)' % (lab, par, min(rec_), max(rec_), c['values'], c['rms'], *c['nullRms95'],
                                         c['maxAbs'], c['pMaxAbs']))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('nominal')
    ap.add_argument('--variations', nargs='+', default=[])
    ap.add_argument('--controls', nargs='+', default=[])
    ap.add_argument('--weights', nargs='+', default=[])
    ap.add_argument('--bins', nargs='+', default=['hp_pt', '0', '100', '200', '450'])
    ap.add_argument('--nboot', type=int, default=200)
    ap.add_argument('--plant', type=float)
    ap.add_argument('--plant-params', nargs='+', default=['rho_00'], choices=polar.EVEN)
    ap.add_argument('--plant-modes', nargs='+', default=['hp'], choices=('hp', 'permuted', 'phi90'))
    ap.add_argument('--frame', choices=('lab', 'top'), default='lab')
    ap.add_argument('--sets', nargs='+', choices=sorted(ALL_SETS), help='estimator sets (default R1 R2; top: T2)')
    ap.add_argument('--phi-random', action='store_true')
    ap.add_argument('--matched', choices=('shower', 'lhe'))
    ap.add_argument('--split-control', action='store_true')
    ap.add_argument('--out')
    a = ap.parse_args()
    if a.split_control:
        if a.matched or a.weights:
            ap.error('--split-control: not with --matched or --weights')
        a.controls = a.controls + [a.nominal + '/half1']
    res, bins = compute(a)
    res['_summary'] = summary(res, a)
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(res, f)


if __name__ == '__main__':
    main()
