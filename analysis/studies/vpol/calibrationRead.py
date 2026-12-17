"""WP3 C1: the state of a W through its hadronic and its leptonic decay at the hard process (calibration.py).

Environment: coffea container or mambaforge dev. Inputs: <sample>_lhe.npz (records.py; EOS through xrootd when
VPOL_RECORDS is an empty directory). Usage:
    python3 calibrationRead.py compute <sample> --start I --stop J --out sums.npz [--defect swap|kappa2|labtriads]
        [--partner either|resolved]
    python3 calibrationRead.py summarise <sums.npz ...> --out result.json
    python3 calibrationRead.py precision <C1 result.json> <A result.json> --sigma-pb S --out c2.json [--set NAME]
        [--pt-below PT]
    python3 calibrationRead.py partners <sample> [--pt-min PT] --out partners.json
    python3 calibrationRead.py compare <C1 result.json> <C1 result.json> --out compare.json
    python3 calibrationRead.py result <name> KEY=FILE ... [--inputs TEXT ...]
compute writes the moment sums of the LHE rows [I, J) (calibration.accumulate; chunks merge exactly), the hadronic
partner of a leptonic W chosen by --partner (calibration.PARTNERS, calibration.partnerPass; default resolved or
merged); summarise merges them and writes JSON: per W charge, frame, estimator and binning the states of every
selection and kappa, delta_H, delta_L, the irreducible delta_H - delta_L and their spin-correlation parts with errors,
the validation tests (the exact null, decay-mode independence, the correlation test, estimator (a) against (b)) and the
weights. partners (local, about a minute) takes the LHE rows with a W above PT (default 450 GeV) and writes, for every
partner choice, per charge and pT bin of the C1 binning above PT (lab frame, estimator (b), kappa = 1), the pass
fraction of the leptonic W's partner, the irreducible delta and its spin-correlation part; and why the leptonic Ws of
those bins fail the 'either' partner (the fractions of the failures with each cause). compare writes the differences of
two summarise outputs (the same sample with two partner choices): the largest change of every validation test and of
delta_H, delta_L, the irreducible delta and its spin-correlation part of rho_00 and Re D per pT bin (lab frame).
result packs the JSON outputs above, each under its KEY, into result_<name>.json through anResults.writeResult
(VPOL_RESULTS, default the working directory; meta: each file with its sha256 and its own meta, and the --inputs
texts).
precision (C2) takes the leptonic states t_b of the grid bins (estimator (b), selection L, lab frame, both charges)
and the noise of u_b - t_b per bin at 100 and 300 fb^-1 (leptonic: estimator (a)'s sigma of selection L at the
bin's yield, true neutrino; hadronic: A's sigma per candidate of the set in the bin's pT range, at the bin's
expected candidates = C1's H yield times A's candidates per H event in that pT range), and writes the Fisher
covariance of the calibration model y_b = dc + M t_b (calibration.glsFit), its eigenvalues on M, the propagated
sigma_cal per bin in the sample (its leverages sum to the parameter count) and for a bin left out of the fit
(calibration.leaveOneOutSigma), the sigma of dc + M t at the mean state; the part of C1's irreducible delta_b, and of
its spin-correlation part, that the fit absorbs into dc + M t (calibration.absorbed, with the MC sigma of delta_b), at
the mean state and per bin; the largest residual delta_b - (dc + M t_b) over the bins against the same for delta_b
replaced by its MC noise (500 draws); the chi2 and rms of that residual in units of delta_b's MC sigma against their
distribution for delta_b replaced by its MC noise (calibration.residualChi2, 500 draws: median, 95% quantile, p); the
delta_b of the fitted bins; also with M free per pT row of the grid.
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np

import calibration as cal

HERE = os.path.dirname(os.path.abspath(__file__))

CHUNK = 50000
EXACT = 1e-10
# at LO in the top frame estimator (b) has Delta = -+(1 - rho_00): one of the two is tested
TESTED = {'meas': ('rho_00', 'Delta'), 'pred': ('rho_00',), 'predF': ('rho_00',)}


def compute(a):
    import records
    d = records.readNpz(a.sample + '_lhe.npz', cal.COLUMNS)
    stop = min(a.stop, len(d['weight']))
    sums = None
    for lo in range(a.start, stop, CHUNK):
        sums = cal.accumulate(cal.prepare(d, slice(lo, min(lo + CHUNK, stop)), defect=a.defect, partner=a.partner),
                              sums)
        print(lo, flush=True)
    flat = cal.flatten(sums)
    flat['meta|start'], flat['meta|stop'] = np.array(a.start), np.array(stop)
    np.savez(a.out, **flat)


def table(val, err):
    return {'value': val.tolist(), 'sigma': err.tolist()}


def nullTest(S, est):
    """chi2 of delta_H and delta_L of the top-frame diagonal per charge, binning, kappa and tested parameter: the
    test on all W ('_nofid' binnings), and with the fiducial cut the size of the violation."""
    out = {}
    for s in cal.CHARGES:
        for b in ('all_nofid', 'mtt_nofid', 'all', 'mtt'):
            acc = S[(s, 'top', est, b)]
            for k, kap in enumerate(cal.KAPPAS):
                for par in TESTED[est]:
                    i = cal.THETA.index(par)
                    z, d = [], {}
                    for sel in ('H', 'L'):
                        v, e = cal.combo(acc, [(1, cal.SELECTIONS[sel], k), (-1, cal.SELECTIONS['0'], k)])
                        z.append(v[:, i] / e[:, i])
                        d['delta_' + sel] = table(v[:, i], e[:, i])
                    vals = np.array([d['delta_' + x]['value'] for x in 'HL'])
                    errs = np.array([d['delta_' + x]['sigma'] for x in 'HL'])
                    if np.all(errs < EXACT):
                        # every event's value is the same (predF at kappa = 0, by construction): no test
                        out['%+d|%s|%g|%s' % (s, b, kap, par)] = dict(exact=True, maxAbs=float(np.abs(vals).max()), **d)
                        continue
                    c, n, p = cal.chi2p(z)
                    out['%+d|%s|%g|%s' % (s, b, kap, par)] = dict(chi2=c, ndf=n, p=p, **d)
    return out


def terms(spec):
    return [(c, cal.SELECTIONS[sel], k) for c, sel, k in spec]


def summarise(a):
    S = cal.unflatten(cal.merge([dict(np.load(f)) for f in a.files]))
    S.pop('meta', None)
    d = S.pop('diag')
    R = {'meta': {'script': os.path.basename(__file__), 'files': a.files, 'kappas': list(cal.KAPPAS),
                  'theta': cal.THETA, 'rows': int(d['n']),
                  'cuts': dict(lepPt=cal.LEP_PT, lepEta=cal.LEP_ETA, jetPt=cal.JET_PT, jetEta=cal.JET_ETA,
                               jetDR=cal.JET_DR, wEta=cal.W_ETA, boostedPt=cal.BOOSTED_PT,
                               boostedEta=cal.BOOSTED_ETA, boostedDR=cal.BOOSTED_DR),
                  'binnings': {k: (None if v is None else v.tolist()) for k, v in cal.BINNINGS.items()},
                  'grid': [g.tolist() for g in cal.GRID]}}
    R['weights'] = dict(n=int(d['n']), sumWeights=float(d['sw']), meanWeight=(d['swk'] / d['sw']).tolist(),
                        nEffOverN=(d['swk'] ** 2 / d['swk2'] / d['sw']).tolist(), p1min=float(d['p1min']))
    R['correlationTest'] = {}
    for kap, (mX, mP, sg) in zip(cal.KAPPAS, cal.correlationTest(S.pop('corr'))):
        c, n, p = cal.chi2p((mX - mP) / sg)
        R['correlationTest']['%g' % kap] = dict(measured=mX.tolist(), predicted=mP.tolist(), sigma=sg.tolist(),
                                                chi2=c, ndf=n, p=p)
    R['null'] = {est: nullTest(S, est) for est in cal.ESTIMATORS}
    R['modeIndependence'], R['measVsPred'], R['states'] = {}, {}, {}
    last = len(cal.KAPPAS) - 1
    for (s, frame, est, b), acc in S.items():
        key = '%+d|%s|%s|%s' % (s, frame, est, b)
        st = R['states'][key] = {'yield': acc['S1'][:, :, last].sum(axis=1).tolist(),
                                 'catYield': acc['S1'][:, :, last].tolist()}
        for sel, cats in cal.SELECTIONS.items():
            c = list(cats)
            st['nEff|' + sel] = (acc['S1'][:, c, last].sum(axis=1) ** 2 /
                                 acc['Suu'][:, c, last, last].sum(axis=1)).tolist()
        for k, kap in enumerate(cal.KAPPAS):
            for sel in cal.SELECTIONS:
                st['rho|%s|%g' % (sel, kap)] = table(*cal.selectionMean(acc, sel, k))
            for name, x, y in (('delta_H', 'H', '0'), ('delta_L', 'L', '0'), ('irreducible', 'H', 'L')):
                st['%s|%g' % (name, kap)] = table(*cal.combo(acc, terms([(1, x, k), (-1, y, k)])))
        for name, x, y in (('delta_H', 'H', '0'), ('delta_L', 'L', '0'), ('irreducible', 'H', 'L')):
            st['spinPart|' + name] = table(*cal.combo(acc, terms([(1, x, last), (-1, y, last), (-1, x, 0),
                                                                  (1, y, 0)])))
        if est == 'meas' and frame == 'lab' and b in ('pt', 'absy', 'mtt'):
            v, e = cal.combo(acc, terms([(1, 'had', last), (-1, 'lep', last)]))
            R['modeIndependence'][key] = dict(zip(('chi2', 'ndf', 'p'), cal.chi2p(v / e)))
        if est == 'meas' and b in ('pt', 'absy', 'mtt') and (s, frame, 'pred', b) in S:
            other = S[(s, frame, 'pred', b)]
            for sel in ('0', 'H', 'L'):
                va, ea = cal.selectionMean(acc, sel, last)
                vp, ep = cal.selectionMean(other, sel, last)
                # the two share the events: the hypot overstates the error of the difference (a loose check)
                R['measVsPred']['%s|%s' % (key, sel)] = dict(zip(('chi2', 'ndf', 'p'),
                                                                 cal.chi2p((va - vp) / np.hypot(ea, ep))))
    with open(a.out, 'w') as f:
        json.dump(R, f)


EVEN_IDX = [cal.THETA.index(p) for p in ('rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D')]


def gridCenters():
    """(pT lo, pT hi) of each grid bin, in calibration.binIndex order."""
    e = cal.GRID
    return [(e[0][i], e[0][i + 1]) for i in range(len(e[0]) - 1) for _ in range(len(e[1]) - 1)
            for _ in range(len(e[2]) - 1)]


def aPerCandidate(A, setName, lo):
    """(sigma^2 x yield per 100 fb^-1) per even parameter, and the range, of A's narrow pT bin containing lo (the
    last narrow bin above its upper edge); the bin of the whole range is not used."""
    narrow = sorted((b['range'], lab) for lab, b in A['_bins'].items()
                    if b['range'] != [min(x['range'][0] for x in A['_bins'].values()),
                                      max(x['range'][1] for x in A['_bins'].values())])
    (a, c), lab = next(((r, l) for r, l in narrow if r[0] <= lo < r[1]), narrow[-1])
    sig = A['%s | %s' % (lab, setName)]['sigma']
    s2 = np.array([sig[p] for p in ('rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D')]) ** 2
    return s2 * A['_bins'][lab]['yieldPer100fb'], (a, c)


def precision(a):
    C1 = json.load(open(a.c1))
    A = json.load(open(a.aresult))
    sw = C1['weights']['sumWeights']
    rows = []
    for s in ('+1', '-1'):
        pred = C1['states']['%s|lab|pred|grid' % s]
        meas = C1['states']['%s|lab|meas|grid' % s]
        t = np.array(pred['rho|L|1']['value'])[:, EVEN_IDX]
        irr = np.array(pred['irreducible|1']['value'])[:, EVEN_IDX]
        irrS = np.array(pred['irreducible|1']['sigma'])[:, EVEN_IDX]
        spin = np.array(pred['spinPart|irreducible']['value'])[:, EVEN_IDX]
        spinS = np.array(pred['spinPart|irreducible']['sigma'])[:, EVEN_IDX]
        sMC = np.array(meas['rho|L|1']['sigma'])[:, EVEN_IDX]
        cy = np.array(meas['catYield'])
        yL = cy[:, list(cal.SELECTIONS['L'])].sum(axis=1)
        yH = cy[:, list(cal.SELECTIONS['H'])].sum(axis=1)
        nEff = np.array(meas['nEff|L'])
        for b, (lo, hi) in enumerate(gridCenters()):
            rows.append(dict(charge=s, bin=b, lo=lo, t=t[b], irr=irr[b], irrS=irrS[b], spin=spin[b], spinS=spinS[b],
                             sMC=sMC[b], yL=yL[b], yH=yH[b], nEff=nEff[b]))
    # A's candidates per H event of C1, per A pT bin (both charges)
    out = {'meta': {'script': os.path.basename(__file__), 'c1': a.c1, 'a': a.aresult, 'set': a.set,
                    'sigmaPb': a.sigma_pb, 'ptBelow': a.pt_below, 'theta': ['rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D']}}
    ok = [r for r in rows if r['yL'] > 0 and r['yH'] > 0 and np.all(np.isfinite(r['t'])) and r['lo'] < a.pt_below]
    perHev = {}
    for r in ok:
        s2y, rng_ = aPerCandidate(A, a.set, r['lo'])
        r['s2yA'], r['rangeA'] = s2y, rng_
    for rng_ in {r['rangeA'] for r in ok}:
        # C1's H yield in A's pT range (W pT of the hadronic W, both charges), per 100 fb^-1
        yH = sum(r['yH'] for r in ok if r['rangeA'] == rng_) / sw * a.sigma_pb * 1e3 * 100.0
        yA = [b['yieldPer100fb'] for b in A['_bins'].values() if tuple(b['range']) == rng_][0]
        perHev[rng_] = yA / yH
    out['candidatesPerHEvent'] = {'%g-%g' % k: v for k, v in perHev.items()}
    out['fitBins'] = [dict(charge=r['charge'], bin=r['bin'], ptLo=r['lo']) for r in ok]
    out['irreducible'] = {'value': [r['irr'].tolist() for r in ok], 'sigma': [r['irrS'].tolist() for r in ok]}
    for L in (100.0, 300.0):
        t, var = [], []
        for r in ok:
            nL = r['yL'] / sw * a.sigma_pb * 1e3 * L                 # leptonic events (true neutrino) at L
            nA = r['yH'] / sw * a.sigma_pb * 1e3 * L * perHev[r['rangeA']]
            vLep = r['sMC'] ** 2 * r['nEff'] / nL
            vHad = r['s2yA'] / nA                                      # sigma^2 = (sigma^2 x yield) / yield
            t.append(r['t']); var.append(vLep + vHad)
        t, var = map(np.array, (t, var))
        irr, irrS, spin, spinS = (np.array([r[k] for r in ok]) for k in ('irr', 'irrS', 'spin', 'spinS'))
        th, C = cal.glsFit(t, np.zeros_like(t), var)
        X = cal.designMatrix(t)
        P = t.shape[1]
        CM = C[P:, P:]
        sCal = np.sqrt(np.einsum('bpq,qr,bpr->bp', X, C, X))
        bias = C @ np.einsum('bpq,bp,bp->q', X, 1 / var, irr)
        sLoo = cal.leaveOneOutSigma(t, var)
        tMean = t.mean(axis=0, keepdims=True)
        xm = cal.designMatrix(tMean)[0]
        absorbed = {}
        for lab, dl, ds in (('irreducible', irr, irrS), ('spinPart', spin, spinS)):
            vb, sb = cal.absorbed(t, var, dl, ds)
            vm, sm = cal.absorbed(t, var, dl, ds, at=tMean)
            absorbed[lab] = {'atMean': vm[0].tolist(), 'atMeanSigma': sm[0].tolist(), 'binMin': vb.min(0).tolist(),
                             'binMax': vb.max(0).tolist(), 'binSigmaMedian': np.median(sb, 0).tolist(),
                             'binZMax': np.abs(vb / sb).max(0).tolist()}
        # the largest residual of the delta over the bins, against the same for delta = its MC noise alone
        resid = np.abs(np.einsum('bpq,q->bp', X, bias) - irr).max(axis=0)
        noise = np.random.default_rng(1).normal(size=(500,) + irr.shape) * irrS
        nres = np.array([np.abs(cal.absorbed(t, var, z, irrS)[0] - z).max(axis=0) for z in noise])
        rc = cal.residualChi2(t, var, irr, irrS, np.random.default_rng(3))
        res = {'bins': len(t), 'sigmaDc': np.sqrt(np.diag(C[:P, :P])).tolist(),
               'nParameters': int(C.shape[0]), 'nObservations': int(t.size),
               'leverageSum': float(np.sum(sCal ** 2 / var)),
               'sigmaCalLooMedian': np.median(sLoo, axis=0).tolist(), 'sigmaCalLooMax': sLoo.max(axis=0).tolist(),
               'ratioCalLooMedian': np.median(sLoo / np.sqrt(var), axis=0).tolist(),
               'ratioCalLooMax': (sLoo / np.sqrt(var)).max(axis=0).tolist(),
               'sigmaAtMean': np.sqrt(np.einsum('pq,qr,pr->p', xm, C, xm)).tolist(), 'stateMean': tMean[0].tolist(),
               'absorbed': absorbed, 'residualMax': resid.tolist(),
               'residualMaxNoiseOnly': {'median': np.median(nres, 0).tolist(),
                                        'q95': np.quantile(nres, 0.95, axis=0).tolist()},
               'residualChi2': {'chi2': rc['chi2'].tolist(), 'noiseMedian': np.median(rc['chi2Noise'], 0).tolist(),
                                'noiseQ95': np.quantile(rc['chi2Noise'], 0.95, axis=0).tolist(),
                                'p': (rc['chi2Noise'] >= rc['chi2']).mean(0).tolist(), 'draws': len(rc['chi2Noise']),
                                'rms': rc['rms'].tolist(), 'rmsNoiseMedian': np.median(rc['rmsNoise'], 0).tolist(),
                                'rmsNoiseQ95': np.quantile(rc['rmsNoise'], 0.95, axis=0).tolist()},
               'sigmaM': np.sqrt(np.diag(CM)).reshape(P, P, order='F').tolist(),
               'eigCovM': np.sqrt(np.linalg.eigvalsh(CM)).tolist(),
               'sigmaCalMedian': np.median(sCal, axis=0).tolist(), 'sigmaCalMax': sCal.max(axis=0).tolist(),
               'sigmaMeasMedian': np.median(np.sqrt(var), axis=0).tolist(),
               'biasDc': bias[:P].tolist(), 'biasM': bias[P:].reshape(P, P, order='F').tolist()}
        # M free per pT row of the grid: identified only by |y| x m(tt) at fixed pT
        perRow = {}
        los = np.array([r['lo'] for r in ok])
        for lo in np.unique(los):
            k = los == lo
            if k.sum() * P <= P + P * P:
                perRow['%g' % lo] = 'underdetermined (%d bins)' % k.sum()
                continue
            _, Ck = cal.glsFit(t[k], np.zeros_like(t[k]), var[k])
            perRow['%g' % lo] = {'eigCovM': np.sqrt(np.linalg.eigvalsh(Ck[P:, P:])).tolist(),
                                 'sigmaM': np.sqrt(np.diag(Ck[P:, P:])).reshape(P, P, order='F').tolist()}
        res['perPtRow'] = perRow
        out['L%g' % L] = res
    with open(a.out, 'w') as f:
        json.dump(out, f)


def partners(a):
    import records
    from bvana import kinematics
    d = records.readNpz(a.sample + '_lhe.npz', cal.COLUMNS)
    rows = np.flatnonzero(np.maximum(np.hypot(d['Wh_px'], d['Wh_py']), np.hypot(d['Wl_px'], d['Wl_py'])) > a.pt_min)
    edges = cal.BINNINGS['pt']
    bins = [i for i in range(len(edges) - 1) if edges[i] >= a.pt_min]
    out = {'meta': {'script': os.path.basename(__file__), 'sample': a.sample, 'rowsTotal': len(d['weight']),
                    'rows': len(rows), 'ptMin': a.pt_min, 'bins': [[edges[i], edges[i + 1]] for i in bins],
                    'theta': cal.THETA, 'frame': 'lab', 'estimator': 'pred', 'kappa': cal.KAPPAS[-1]}}
    last = len(cal.KAPPAS) - 1
    sel = lambda x, y, k: [(1, cal.SELECTIONS[x], k), (-1, cal.SELECTIONS[y], k)]  # noqa: E731
    for partner in cal.PARTNERS:
        acc0 = cal.accumulate(cal.prepare(d, rows, partner=partner), None, binnings=('pt',))
        out[partner] = {}
        for s in cal.CHARGES:
            acc = acc0[(s, 'lab', 'pred', 'pt')]
            y = acc['S1'][bins][:, :, last]
            irr = cal.combo(acc, sel('H', 'L', last))
            spin = cal.combo(acc, sel('H', 'L', last) + sel('L', 'H', 0))
            out[partner]['%+d' % s] = {'passLep': (y[:, 3] / y[:, 2:].sum(axis=1)).tolist(),
                                       'irreducible': table(irr[0][bins], irr[1][bins]),
                                       'spinPart': table(spin[0][bins], spin[1][bins])}
    # the leptonic Ws of these bins whose partner fails 'either', by cause
    V, _, hadPlus = cal.fourVectors(d, rows)
    top, antitop, Wp, Wm, fp, fm = V
    either = cal.partnerPass(V, hadPlus, 'either')
    out['eitherFailures'] = {}
    for s, (Wo, fo, parent, Wme) in ((1, (Wm, fm, antitop, Wp)), (-1, (Wp, fp, top, Wm))):
        pt, eta, _, _ = kinematics.ptEtaPhiM(Wme)
        lepThis = (~hadPlus if s == 1 else hadPlus) & (pt > edges[bins[0]]) & (np.abs(eta) < cal.W_ETA)
        fail = lepThis & ~either[s]
        bq, q1, q2 = parent - Wo, fo, Wo - fo
        boosted = np.hypot(Wo[1], Wo[2]) > cal.BOOSTED_PT
        quarksCut = cal.passes(q1, cal.JET_PT, cal.JET_ETA) & cal.passes(q2, cal.JET_PT, cal.JET_ETA)
        causes = {'bFails': ~cal.passes(bq, cal.JET_PT, cal.JET_ETA),
                  'partnerWBelowBoostedPt': ~boosted,
                  'bWithinBoostedDR': boosted & (cal.deltaR(bq, Wo) < cal.BOOSTED_DR),
                  'quarkOutsideBoostedDR': boosted & ((cal.deltaR(q1, Wo) > cal.BOOSTED_DR) |
                                                      (cal.deltaR(q2, Wo) > cal.BOOSTED_DR)),
                  'quarkBelowJetCuts': ~quarksCut}
        out['eitherFailures']['%+d' % s] = dict(leptonic=int(lepThis.sum()), fail=int(fail.sum()),
                                                **{k: float(np.mean(v[fail])) for k, v in causes.items()})
    with open(a.out, 'w') as f:
        json.dump(out, f)


def compare(a):
    R = [json.load(open(f)) for f in (a.first, a.second)]
    out = {'meta': {'script': os.path.basename(__file__), 'files': [a.first, a.second]}}
    d = lambda f: float(np.nanmax(np.abs(np.subtract(*[f(r) for r in R]))))  # noqa: E731
    out['weights'] = {k: d(lambda r: r['weights'][k]) for k in ('meanWeight', 'nEffOverN')}
    out['correlationTest'] = {k: {x: d(lambda r: r['correlationTest'][k][x]) for x in ('chi2', 'p')}
                              for k in R[0]['correlationTest']}
    for name in ('modeIndependence', 'measVsPred'):
        out[name] = {'maxAbsDeltaP': d(lambda r: [v['p'] for _, v in sorted(r[name].items())]),
                     'minP': [min(v['p'] for v in r[name].values()) for r in R]}
    out['null'] = {}
    for est in R[0]['null']:
        keys = sorted(k for k, v in R[0]['null'][est].items() if 'p' in v and 'p' in R[1]['null'][est][k])
        nofid = [k for k in keys if '_nofid|' in k]
        out['null'][est] = {'maxAbsDeltaP': d(lambda r: [r['null'][est][k]['p'] for k in keys]),
                            'maxAbsDeltaPNofid': d(lambda r: [r['null'][est][k]['p'] for k in nofid]),
                            'rangePNofid': [[f([r['null'][est][k]['p'] for k in nofid]) for f in (min, max)]
                                            for r in R]}
    edges = R[0]['meta']['binnings']['pt']
    out['ptEdges'] = edges
    out['states'] = {}
    for s in ('+1', '-1'):
        for est in ('pred', 'meas'):
            for q in ('delta_H|1', 'delta_L|1', 'irreducible|1', 'spinPart|irreducible'):
                for par in ('rho_00', 'Re_D'):
                    i = R[0]['meta']['theta'].index(par)
                    v = [np.array(r['states']['%s|lab|%s|pt' % (s, est)][q]['value'])[:, i] for r in R]
                    out['states']['%s|%s|%s|%s' % (s, est, q, par)] = {'absDiff': np.abs(v[1] - v[0]).tolist(),
                                                                       'values': [x.tolist() for x in v]}
    with open(a.out, 'w') as f:
        json.dump(out, f)


def result(a):
    sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'notes', 'Vpol_tt_semi_AN', 'scripts'))
    import anResults
    R = {'meta': {'script': os.path.basename(__file__), 'inputs': a.inputs, 'parts': {}}}
    for part in a.parts:
        key, f = part.split('=', 1)
        with open(f, 'rb') as fh:
            raw = fh.read()
        R[key] = json.loads(raw)
        R['meta']['parts'][key] = {'file': os.path.abspath(f), 'sha256': hashlib.sha256(raw).hexdigest(),
                                   'meta': R[key].get('meta')}
    print(anResults.writeResult(a.name, R))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('compute')
    c.add_argument('sample')
    c.add_argument('--start', type=int, default=0)
    c.add_argument('--stop', type=int, default=sys.maxsize)
    c.add_argument('--defect', choices=[x for x in cal.DEFECTS if x])
    c.add_argument('--partner', choices=cal.PARTNERS, default='either')
    c.add_argument('--out', required=True)
    m = sub.add_parser('summarise')
    m.add_argument('files', nargs='+')
    m.add_argument('--out', required=True)
    p = sub.add_parser('precision')
    p.add_argument('c1')
    p.add_argument('aresult')
    p.add_argument('--sigma-pb', type=float, required=True)
    p.add_argument('--set', default='R2 dijet decay angles')
    p.add_argument('--pt-below', type=float, default=np.inf, help='only the grid rows with lower pT edge below this')
    p.add_argument('--out', required=True)
    q = sub.add_parser('partners')
    q.add_argument('sample')
    q.add_argument('--pt-min', type=float, default=450.0, help='rows with a W above this; bins above it')
    q.add_argument('--out', required=True)
    r = sub.add_parser('compare')
    r.add_argument('first')
    r.add_argument('second')
    r.add_argument('--out', required=True)
    o = sub.add_parser('result')
    o.add_argument('name')
    o.add_argument('parts', nargs='+', help='KEY=FILE')
    o.add_argument('--inputs', nargs='*', default=[], help='where the parts come from, recorded in the meta')
    a = ap.parse_args()
    {'compute': compute, 'summarise': summarise, 'precision': precision, 'partners': partners,
     'compare': compare, 'result': result}[a.cmd](a)


if __name__ == '__main__':
    main()
