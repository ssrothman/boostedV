"""WP3 D (planning/wp3.md): the charge flow of the hadronic W at generator level, per W charge and bin.

D1 (lab helicity frame, all eight parameters free, the fermion labelled, p- = 1): sigma per 100 fb^-1 of every
parameter (polar.projectedPrecision, data term and template term of the sample) per estimator set with charge
(odd) estimators; the analysing power of the charge tag (chargeFlow.analysingPower against the hard-process angles);
the no-information control (the odd estimators permuted between rows: no information on Delta, Re S, Im S).
D3: per variation sample or P0 shower weight the shift of the eight parameters with its paired bootstrap sigma
(records.shiftWithError, the seed and replica counts of study A); with --plant, the control reweighted to Delta +
DELTA (lab frame), which every set must recover.
D2 (--top, resolved only): the top-frame rho_00 and Delta (the others fixed at the generated state) of the dijet
charge set in the rest frame of the reconstructed top, with the transfer-form response (chargeFlow; acceptance per
cos theta bin from every LHE-joined event before the selection, resampled with the replicas): sigma per 100 fb^-1,
the fit of the nominal, its generated state; with --plant, the control reweighted by its top-frame angles to Delta
+- DELTA away from the boundary (the sign that raises the smaller of rho_++, rho_--); with --pe K, K disjoint
pseudo-samples of the nominal (by LHE id), each giving a response with which the full nominal is fitted: the spread
of the fits against the replica (template) sigma, for the transfer form and for the importance-weighted form (the
planted defect, polar.responseMatrix at the boundary); with --hold-response the shift replicas keep the central
transfer response (the event noise alone, against the default that resamples it).

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Inputs: records of the nominal and the variations (records.py: EOS through xrootd when VPOL_RECORDS is an empty
directory); resolved: <sample>_{tt,ak4,lhe}.npz; boosted: <sample>_{jets,variants,tt,lhe,pairs}.npz. VPOL_QUICK=1:
subsample mode.
Usage: python3 chargeRead.py resolved|boosted <nominal> [--variations S ...] [--controls S ...] [--weights W ...]
[--plant DELTA] [--top] [--pe K] [--hold-response] [--nboot N] [--out result.json]
Output: tables on stdout; with --out, JSON with every number and the replicas, keyed '<bin> | <charge> | <set>'.
Summary of several --out files: python3 chargeRead.py combine <run.json ...> --name wp3_charge writes
result_<name>.json through anResults.writeResult (VPOL_RESULTS): per section (resolved lab, resolved top, boosted)
and key the sigmas, analysing powers, nominal fit and every shift with its sigma, the pseudo-sample spreads, the
pull statistics of the controls and plants, and the runs' inputs.
"""
import argparse
import hashlib
import json
import os
import sys
import types

import numpy as np

import chargeFlow as cf
import lheTruth
import pairBenchmark as pb
import records as rec
import resolved
import showerio
from bvana import kinematics, polar, spin

THETA = list(polar.THETA)
ODD = ['Delta', 'Re_S', 'Im_S']
TOP_FREE = ['rho_00', 'Delta']
PT_EDGES = (0.0, 100.0, 200.0, 450.0)
COS_EDGES = np.linspace(-1, 1, 41)
CHARGES = ((1, 'W+'), (-1, 'W-'))
BOOST_COLUMNS = ('V_id', 'E3d__*', 'Qk0__*', 'Qk0.3__*', 'Qk0.5__*', 'Qk1__*', 'matched', 'pMinus', 'PSWeight')
BOOST_KEEP = pb.KEEP + ('V_id', 'PSWeight')


def resolvedSets(d, top=False):
    """[(label, estimators (K, n), number of odd rows at the end)] of the resolved candidates."""
    if top:
        return [('T2 + jet charge, top frame', np.array([d['T2_' + e] for e in resolved.R2_EST + resolved.ODD_EST],
                                                        float), 3),
                ('truth: top-frame harmonics', cf.truthSet(d['thetaTopF'], d['phiTopF']), 3)]
    return [('R2 + jet charge', np.array([d['R2_' + e] for e in resolved.R2_EST + resolved.ODD_EST], float), 3),
            ('truth: hard-process harmonics', cf.truthSet(d['thetaStar'], d['phiStar']), 3)]


def boostedSets(d, p):
    one = lambda prefix, names: np.array([d['%s__%s' % (prefix, e)] for e in names], dtype=float)
    out = [('one-point + charge flow k=%s' % k, np.vstack([one('E3d', rec.EVEN_EST),
                                                           one('Qk' + k, polar.CHARGE_ESTIMATORS)]), 5)
           for k in ('0', '0.3', '0.5', '1')]
    if p is not None:
        out.append(('declustering + subjet charge', np.array(
            [p['decl_all_' + e] for e in pb.DECL_EST + ('Qcos', 'Qdip_cos', 'Qdip_sin')], dtype=float), 3))
    return out + [('truth: hard-process harmonics', cf.truthSet(d['thetaStar'], d['phiStar']), 3)]


def loadBoosted(sample):
    rec.setColumns(BOOST_COLUMNS)
    try:
        d = rec.withVariantsOne(sample, hp=True)
    finally:
        rec.setColumns(None)
    k = pb.baseSelection(d)
    d = {c: v[k] for c, v in d.items() if c in BOOST_KEEP or '__' in c}
    d['sgn'] = np.sign(d['V_id'])
    names = rec.meta(sample).get('psWeightNames') or []
    if 'PSWeight' in d and 'Baseline' in names:
        for nm, x in rec.psWeightRatios(d['PSWeight'], names).items():
            d['ps_' + nm] = x
    d.pop('PSWeight', None)
    p = None
    if rec.exists(sample + '_pairs.npz'):
        d, p = pb.joinPairs(d, sample)
    return d, p


def codeVersion():
    here = os.path.dirname(os.path.abspath(__file__))
    return {f: hashlib.md5(open(os.path.join(here, f), 'rb').read()).hexdigest()
            for f in ('chargeRead.py', 'chargeFlow.py', 'resolved.py', 'records.py', 'pairBenchmark.py')}


def commonIds(nominal, v):
    idsN = rec.readNpz(nominal + '_tt.npz', ['event', 'lheId'])['lheId']
    idsV = rec.readNpz(v + '_tt.npz', ['event', 'lheId'])['lheId']
    kn, _, counts = showerio.commonEvents(idsN, idsV)
    return idsN[kn], counts


def sameLHE(a, b):
    """lheRow of b's rows mapped to rows of a's LHE record (None: the same record)."""
    ia, ib = (rec.readNpz(s + '_lhe.npz', ['lheIndex'])['lheIndex'] for s in (a, b))
    return None if np.array_equal(ia, ib) else rec.lheMap(b, a)


def compute(a):
    res = {'_inputs': {'category': a.category, 'nominal': a.nominal, 'variations': a.variations,
                       'controls': a.controls, 'weights': a.weights, 'plant': a.plant, 'top': a.top, 'pe': a.pe,
                       'nboot': a.nboot, 'holdResponse': a.hold_response, 'quickStride': rec.quickStride(),
                       'cosEdges': COS_EDGES.tolist(), 'code': codeVersion()}, '_events': {}}
    allEv = None
    if a.category == 'resolved':
        if a.top:
            d, allEv = resolved.load(a.nominal, psWeights=a.weights, allEvents=True)
        else:
            d = resolved.load(a.nominal, psWeights=a.weights)
        p = None
        bins = [(lo, hi) for lo, hi in zip(PT_EDGES[:-1], PT_EDGES[1:])] + [(PT_EDGES[0], PT_EDGES[-1])]
        ptKey, etaKey = 'hp_pt', 'hp_eta'
        setsOf = lambda x, px: resolvedSets(x, a.top)
    else:
        d, p = loadBoosted(a.nominal)
        bins = [rec.PT_RANGE]
        ptKey, etaKey = 'V_pt', 'V_eta'
        setsOf = boostedSets
    nIds = len(rec.readNpz(a.nominal + '_lhe.npz', ['weight'])['weight'])
    inBin = lambda x, lo, hi, s: (x[ptKey] >= lo) & (x[ptKey] < hi) & (np.abs(x[etaKey]) < 2.4) & (x['sgn'] == s)
    th, ph = ('thetaTopF', 'phiTopF') if a.top else ('thetaStar', 'phiStar')
    free = TOP_FREE if a.top else THETA
    sets = setsOf(d, p)
    cells = {}
    for lo, hi in bins:
        for s, cl in CHARGES:
            kb = inBin(d, lo, hi, s)
            if a.top:
                ka = (allEv['hp_pt'] >= lo) & (allEv['hp_pt'] < hi) & (np.abs(allEv['hp_eta']) < 2.4) & \
                    (allEv['sgn'] == s)
                r = cf.labelledRho(allEv[th][ka], allEv[ph][ka], allEv['w'][ka])
            elif a.category == 'resolved':
                ka = None
                r = resolvedRho(a.nominal, lo, hi, s)
            else:
                ka = None
                r = rec.productionRhoHP(a.nominal, s, (lo, hi))
            t0 = polar.paramsToTheta(r)
            blab = 'pt %g-%g | %s' % (lo, hi, cl)
            res['_bins'] = res.get('_bins', {})
            res['_bins'][blab] = {'rGen': r.tolist(), 'thetaGen': t0.tolist(), 'candidates': int(kb.sum()),
                                  'yieldPer100fb': float(d['w'][kb].sum())}
            print('\n%s: %d candidates, generated %s' % (blab, kb.sum(), ' '.join('%s %+.4f' % (n, x) for n, x in
                                                                               zip(THETA, t0))))
            for lab, g, nOdd in sets:
                k = kb & np.all(np.isfinite(g), axis=0)
                key = '%s | %s' % (blab, lab)
                out = res[key] = {'bin': [lo, hi], 'charge': s, 'set': lab, 'truth': lab.startswith('truth'),
                                  'n': int(k.sum()), 'free': free, 'shift': {}, 'shiftSigma': {}, 'replicas': {}}
                gk, w = g[:, k], d['w'][k]
                out['analysing'] = cf.analysingPower(gk[-nOdd:], d[th][k], d[ph][k], w)
                rng = np.random.default_rng(17)
                if a.top:
                    bSel, bAll = cf.cosBin(d[th][k], COS_EDGES), cf.cosBin(allEv[th][ka], COS_EDGES)
                    I = cf.binIntegrals(COS_EDGES)
                    resp = cf.transferResponse(gk, bSel, w, bAll, allEv['w'][ka], I)
                    reps = cf.transferReplicas(gk, bSel, w, d['lheRow'][k], bAll, allEv['w'][ka],
                                               allEv['lheRow'][ka], I, 20, rng, nIds)
                    sD, sT = cf.precision(resp, reps, gk, w, t0, free)
                    out['fitNominal'] = dict(zip(free, cf.fitFree(gk, w, resp, free, t0).tolist()))
                    cells[key] = (k, gk, r, (bSel, bAll, ka, I))
                else:
                    sD, sT, _, _ = polar.projectedPrecision(gk, d[th][k], d[ph][k], w, r, free=free, nboot=20,
                                                            rng=rng, template=True)
                    cells[key] = (k, gk, r, None)
                    # no-information control: the odd estimators of other rows
                    gp = gk.copy()
                    gp[-nOdd:] = gk[-nOdd:, np.random.default_rng(5).permutation(k.sum())]
                    sP, _, _, _ = polar.projectedPrecision(gp, d[th][k], d[ph][k], w, r, free=free, nboot=20,
                                                           rng=np.random.default_rng(17))
                    out['sigmaPermuted'] = dict(zip(free, (float(x) for x in sP)))
                    out['analysingPermuted'] = cf.analysingPower(gp[-nOdd:], d[th][k], d[ph][k], w)
                out['sigma'] = dict(zip(free, (float(x) for x in sD)))
                out['sigmaTemplate'] = dict(zip(free, (float(x) for x in sT)))
                an = out['analysing']
                print('  %-34s %7d | r %s, sign agreement %.3f | sigma %s | template %s' % (
                    lab, k.sum(), ' '.join('%+.4f' % x for x in an['r']), an['signAgreement'],
                    ' '.join('%s %.4f' % (n, out['sigma'][n]) for n in free if n in ODD + ['rho_00']),
                    ' '.join('%.4f' % out['sigmaTemplate'][n] for n in free if n in ODD + ['rho_00'])))
                if 'sigmaPermuted' in out:
                    print('  %34s         permuted: r %s | sigma(Delta) %.4f' % (
                        '', ' '.join('%+.4f' % x for x in out['analysingPermuted']['r']),
                        out['sigmaPermuted']['Delta']))
            if a.top and a.pe:
                res['_pseudo'] = res.get('_pseudo', {})
                res['_pseudo'][blab] = {lab: pseudoSamples(d, allEv, kb, ka, g, t0, r, a.pe, th, ph, nIds)
                                        for lab, g, _ in sets}

    def shifts(v, dv, ids, inN, inV, extra=None):
        print('\nshift for %s' % v)
        setsV = dict((lab, g) for lab, g, _ in setsOf(dv, dv.get('_pairs')))
        for key, (k, g, rr, tr) in cells.items():
            lo, hi = res[key]['bin']
            s = res[key]['charge']
            lab = res[key]['set']
            gv = setsV[lab]
            kv = inBin(dv, lo, hi, s) & np.all(np.isfinite(gv), axis=0) & inV
            dvp = dv
            if extra is not None:
                dvp = dict(dv, w=dv['w'] * extra(dv, res['_bins']['pt %g-%g | %s' % (lo, hi, dict(CHARGES)[s])]))
            kk = k & inN
            gg = g[:, inN[k]]
            rng = np.random.default_rng(23)
            if tr is None:
                sh, er, reps = rec.shiftWithError(d, kk, gg, rr, dvp, kv, gv[:, kv], free=free, nboot=a.nboot,
                                                  rng=rng, ids=ids, nIds=nIds, resampleResponse=True)
            else:
                bSel, bAll, ka, I = tr
                sh, er, reps = cf.transferShift(gg, bSel[inN[k]], d['w'][kk], ids[0][kk], gv[:, kv], dvp['w'][kv],
                                                ids[1][kv], bAll, allEv['w'][ka], allEv['lheRow'][ka], I,
                                                polar.paramsToTheta(rr), free, a.nboot, rng, nIds,
                                                resampleResponse=not a.hold_response)
            out = res[key]
            out['shift'][v] = dict(zip(free, (float(x) for x in sh)))
            out['shiftSigma'][v] = dict(zip(free, (float(x) for x in er)))
            out['replicas'][v] = reps.tolist()
            print('  %-14s %-34s %7d | %s' % (key.split(' | ')[0] + ' ' + key.split(' | ')[1], lab, kv.sum(),
                                              '  '.join('%s %+.4f +- %.4f' % (n, out['shift'][v][n],
                                                                              out['shiftSigma'][v][n])
                                                        for n in free if n in ODD + ['rho_00'])))

    allN = np.ones(len(d['w']), bool)
    for wn in a.weights:
        dv = dict(d, w=d['w'] * d['ps_' + wn])
        if p is not None:
            dv['_pairs'] = p
        shifts('w:' + wn, dv, (d['lheRow'], d['lheRow']), allN, allN)
    for v in a.variations + a.controls:
        if a.category == 'resolved':
            dv = resolved.load(v)
        else:
            dv, pv = loadBoosted(v)
            dv['_pairs'] = pv
        both, counts = commonIds(a.nominal, v)
        inN, inV = np.isin(d['tt_lheId'], both), np.isin(dv['tt_lheId'], both)
        res['_events'][v] = dict(counts, nominalRowsDropped=int((~inN).sum()), variationRowsDropped=int((~inV).sum()))
        m = sameLHE(a.nominal, v)
        ids = (d['lheRow'], dv['lheRow'] if m is None else m[dv['lheRow']])
        shifts(v, dv, ids, inN, inV)
        if a.plant is not None and v in a.controls:
            if a.top:
                def extra(x, b):
                    t = np.array(b['thetaGen'])
                    sign = 1.0 if b['rGen'][0] < b['rGen'][2] else -1.0      # raise the smaller of rho_++, rho_--
                    b['plantDelta'] = sign * a.plant
                    return cf.plantWeights(x['thetaTopF'], x['phiTopF'], polar.thetaToParams(t), 'Delta', sign * a.plant)
            else:
                def extra(x, b):
                    b['plantDelta'] = a.plant
                    return cf.plantWeights(x['thetaStar'], x['phiStar'], np.array(b['rGen']), 'Delta', a.plant)
            shifts('%s@Delta%+g' % (v, a.plant), dv, ids, inN, inV, extra)
        del dv
    return res


_RHO = {}


def resolvedRho(sample, lo, hi, s):
    """The labelled lab-frame production state of the hadronic W of charge s, LHE pT in [lo, hi), |eta| < 2.4, from
    all events of the LHE record."""
    if sample not in _RHO:
        lhe = rec.readNpz(sample + '_lhe.npz', [c for c in resolved.LHE_COLUMNS if c.startswith('Wh')] + ['weight'])
        W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
        pt, eta, _, _ = kinematics.ptEtaPhiM(W)
        t, p = spin.helicityAnglesP4(W, f)
        _RHO[sample] = (pt, eta, t, p, np.sign(lhe['Wh_id']), lhe['weight'])
    pt, eta, t, p, sg, w = _RHO[sample]
    k = (pt >= lo) & (pt < hi) & (np.abs(eta) < 2.4) & (sg == s)
    return cf.labelledRho(t[k], p[k], w[k])


def pseudoSamples(d, allEv, kb, ka, g, t0, r, K, th, ph, nIds):
    """K disjoint pseudo-samples of the nominal (by LHE id): each gives a response (transfer form and importance-
    weighted form) with which the whole nominal's means are fitted; the spread of the K fits against the mean
    replica sigma of the response (template term) within a pseudo-sample."""
    k = kb & np.all(np.isfinite(g), axis=0)
    gk, w = g[:, k], d['w'][k]
    partSel, partAll = rec.partOf(d['tt_lheId'][k], K), rec.partOf(allEv['tt_lheId'][ka], K)
    I = cf.binIntegrals(COS_EDGES)
    bSel, bAll = cf.cosBin(d[th][k], COS_EDGES), cf.cosBin(allEv[th][ka], COS_EDGES)
    cov = polar.dataCov(gk, w)
    gbar = np.average(gk, axis=1, weights=w)
    out = {}
    for form in ('transfer', 'importance'):
        fits, sig = [], []
        for j in range(K):
            ps, pa = partSel == j, partAll == j
            rng = np.random.default_rng(100 + j)
            try:
                if form == 'transfer':
                    resp = cf.transferResponse(gk[:, ps], bSel[ps], w[ps], bAll[pa], allEv['w'][ka][pa], I)
                    reps = cf.transferReplicas(gk[:, ps], bSel[ps], w[ps], d['lheRow'][k][ps], bAll[pa],
                                               allEv['w'][ka][pa], allEv['lheRow'][ka][pa], I, 20, rng, nIds)
                else:
                    one = np.ones(ps.sum())
                    resp = polar.responseMatrix(gk[:, ps], d[th][k][ps], d[ph][k][ps], one, r, w[ps])
                    reps = polar.responseReplicas(gk[:, ps], d[th][k][ps], d[ph][k][ps], one, r, w[ps], nboot=20,
                                                  rng=rng)
            except ValueError as e:
                out[form] = {'error': str(e)}
                break
            fits.append(polar.fitFixed(gbar, cov, resp, TOP_FREE, t0, tolerant=True)[0])
            sig.append(np.nanstd([polar.fitFixed(gbar, cov, rr, TOP_FREE, t0, tolerant=True)[0] for rr in reps],
                                 axis=0, ddof=1))
        else:
            fits, sig = np.array(fits), np.array(sig)
            out[form] = {'fits': fits.tolist(), 'spread': np.nanstd(fits, axis=0, ddof=1).tolist(),
                         'replicaSigma': np.nanmean(sig, axis=0).tolist(), 'free': TOP_FREE}
            print('  pseudo-samples (%s, K=%d): spread %s against replica sigma %s' % (
                form, K, ' '.join('%.4f' % x for x in out[form]['spread']),
                ' '.join('%.4f' % x for x in out[form]['replicaSigma'])))
    return out


def summary(res, a):
    """Pull statistics (pairBenchmark.pullControl, plantControl) of the estimator sets, per W charge: the controls
    against the nominal, and the plants against their control."""
    out = {}
    for s, cl in CHARGES:
        est = {k: r for k, r in res.items() if not k.startswith('_') and not r['truth'] and r['charge'] == s}
        for v in a.controls:
            c = out['control %s %s' % (v, cl)] = pb.pullControl(est, v)
            print('control %s %s: %d pulls, rms %.2f (null 95%% [%.2f, %.2f]), largest %.2f (p %.3f)' % (
                v, cl, c['values'], c['rms'], *c['nullRms95'], c['maxAbs'], c['pMaxAbs']))
            signs = {np.sign(b['plantDelta']) for k, b in res['_bins'].items() if k.endswith(cl) and 'plantDelta' in b}
            if len(signs) != 1:
                continue
            sign = signs.pop()
            for plant in ([] if a.plant is None else np.atleast_1d(a.plant)):
                lab = '%s@Delta%+g' % (v, plant)
                c = out['plant %s %s' % (lab, cl)] = pb.plantControl(est, lab, v, 'Delta', sign * plant)
                print('plant %s %s: %d pulls, rms %.2f (null 95%% [%.2f, %.2f]), largest %.2f (p %.3f)' % (
                    lab, cl, c['values'], c['rms'], *c['nullRms95'], c['maxAbs'], c['pMaxAbs']))
    return out


def combine(files, name):
    sections, inputs = {}, []
    for fn in files:
        with open(fn) as f:
            run = json.load(f)
        i = run['_inputs']
        inputs.append(i)
        sec = '%s %s' % (i['category'], 'top' if i['top'] else 'lab')
        if sec not in sections:
            sections[sec] = {'res': run, 'controls': set(i['controls']), 'plant': {i['plant']} - {None}}
            continue
        m = sections[sec]
        m['controls'] |= set(i['controls'])
        m['plant'] |= {i['plant']} - {None}
        for k, r in run.items():
            if k == '_bins':
                for b, x in r.items():
                    m['res'][k].setdefault(b, {}).update(x)
            elif k in ('_events', '_pseudo'):
                m['res'].setdefault(k, {}).update(r)
            elif not k.startswith('_'):
                for f in ('shift', 'shiftSigma', 'replicas'):
                    m['res'][k][f].update(r[f])
    R = {'meta': {'script': os.path.basename(__file__), 'runs': inputs, 'quickStride': inputs[0]['quickStride'],
                  'samples': sorted({i['nominal'] for i in inputs} | {v for i in inputs
                                                                      for v in i['variations'] + i['controls']})}}
    for sec, m in sections.items():
        res = m['res']
        rows = {k: {f: r[f] for f in ('n', 'free', 'sigma', 'sigmaTemplate', 'analysing', 'fitNominal', 'shift',
                                      'shiftSigma', 'truth') if f in r}
                for k, r in res.items() if not k.startswith('_')}
        a = types.SimpleNamespace(controls=sorted(m['controls']), plant=sorted(m['plant']) or None)
        R[sec] = {'rows': rows, 'bins': res['_bins'], 'events': res.get('_events'), 'pseudo': res.get('_pseudo'),
                  'pulls': summary(res, a)}
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'notes',
                                    'Vpol_tt_semi_AN', 'scripts'))
    import anResults
    print(anResults.writeResult(name, R))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'combine':
        ap = argparse.ArgumentParser()
        ap.add_argument('files', nargs='+')
        ap.add_argument('--name', required=True)
        a = ap.parse_args(sys.argv[2:])
        return combine(a.files, a.name)
    ap = argparse.ArgumentParser()
    ap.add_argument('category', choices=('resolved', 'boosted'))
    ap.add_argument('nominal')
    ap.add_argument('--variations', nargs='+', default=[])
    ap.add_argument('--controls', nargs='+', default=[])
    ap.add_argument('--weights', nargs='+', default=[])
    ap.add_argument('--plant', type=float)
    ap.add_argument('--top', action='store_true')
    ap.add_argument('--pe', type=int, default=0)
    ap.add_argument('--hold-response', action='store_true')
    ap.add_argument('--nboot', type=int, default=100)
    ap.add_argument('--out')
    a = ap.parse_args()
    if a.top and a.category != 'resolved':
        ap.error('--top: resolved only (the boosted records have no top reconstruction)')
    res = compute(a)
    res['_summary'] = summary(res, a)
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(res, f)


if __name__ == '__main__':
    main()
