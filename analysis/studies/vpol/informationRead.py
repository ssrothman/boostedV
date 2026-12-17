"""WP3 B: the information of each estimator set against the information of the true decay angles (information.py).

Per bin, per 100 fb^-1, for the five even parameters (the odd ones fixed at r_gen): sigma of each estimator set (data
term, polar.projectedPrecision / records.projectedSigma as the reads quote it); sigma of the score set of the
selected candidates, Cov_sel[s] at r_gen, which is the Cramer-Rao bound of the response fit's family (every selected
event tilted by W_r / W_rGen); quark-blind (p- = 1/2, the bound for estimators that do not tell the quarks apart) and
labelled (p- as the read's response); the conditional bound (2 x 2 cells in pT x |eta| per bin, cell populations
fixed); and the bound of all hadronic W of the bin before any selection (I_parton, from the LHE record).

Environment: mambaforge dev or the coffea container. Inputs: resolved: <sample>_{tt,ak4,lhe}.npz (resolved.load);
boosted: the records of pairBenchmark.loadSet; EOS through xrootd when VPOL_RECORDS is an empty directory; subsample
mode with VPOL_QUICK=1. Usage:
    python3 informationRead.py resolved <sample> [--bins VAR E0 E1 ...] --out result.json
    python3 informationRead.py boosted <sample> [--bins VAR E0 E1 ...] --out result.json
    python3 informationRead.py decompose <sample> [--nboot N] --out result.json
Output: JSON per bin with every sigma, eps = (sigma_bound / sigma_set)^2 and I_bound / I_parton per parameter.
decompose (boosted, PT_RANGE): I_bound / I_parton of the selected W jets split into the yield fraction and the
per-event information ratio; that ratio predicted from the same events by the selection efficiency in |cos theta*|
alone (the all-parton set weighted by eff(|cos theta*|) = selected / all in 20 bins), and by parton-level
acceptances (both quarks within dR of the W: the in-jet requirement; the resolved two-jet requirement; their union);
errors from Poisson(1) replicas per LHE event shared by all sets.
"""
import argparse
import hashlib
import json
import os

import numpy as np

import information
import lheTruth
import records as rec
from bvana import kinematics, polar, spin

EVEN = list(polar.EVEN)
BLIND = 0.5


def sigmaOf(I):
    return np.sqrt(np.diag(np.linalg.inv(I)))


def boundMatrices(th, ph, w, r, pmLabelled, cells):
    """{name: information (5, 5)} per 100 fb^-1 (w are events per 100 fb^-1) of the score sets: quark-blind ('bound'),
    labelled, and within the cells ('boundConditional')."""
    N = w.sum()
    out = {}
    for name, pm in (('bound', BLIND), ('boundLabelled', pmLabelled)):
        s = information.scores(th, ph, r, EVEN, pm)
        out[name] = N * information.fisherOfSample(s, w)
        if name == 'bound':
            out['boundConditional'] = N * information.fisherOfSample(s, w, cells)
    return out


def bounds(th, ph, w, r, pmLabelled, cells):
    """{name: sigma (5,)} per 100 fb^-1 of the score sets of boundMatrices."""
    return {n: sigmaOf(M) for n, M in boundMatrices(th, ph, w, r, pmLabelled, cells).items()}


_PARTON = {}


def partonScores(sample, lo, hi, r):
    """(rows, {name: scores (5, m)}, w): the LHE rows of all hadronic W with LHE pT in [lo, hi), |eta| < 2.4, both
    charges, their score sets (quark-blind 'parton', labelled 'partonLabelled') at r and weights per 100 fb^-1
    (memoised: replicas reweight them)."""
    key = (sample, lo, hi, tuple(np.asarray(r, float)))
    if key not in _PARTON:
        _PARTON[key] = _partonScores(sample, lo, hi, r)
    return _PARTON[key]


def _partonScores(sample, lo, hi, r):
    lhe = rec.readNpz(sample + '_lhe.npz', [p + '_' + c for p in ('Wh', 'Wh_f') for c in ('E', 'px', 'py', 'pz')] +
                      ['weight', 'Wh_id'])
    W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
    pt, eta, _, _ = kinematics.ptEtaPhiM(W)
    k = (pt >= lo) & (pt < hi) & (np.abs(eta) < 2.4)
    th, ph = spin.helicityAnglesP4(W[:, k], f[:, k])
    m = rec.meta(sample)
    w = m['sigma_pb'] * 1e3 * rec.LUMI * lhe['weight'][k] / lhe['weight'].sum()
    return np.flatnonzero(k), {n: information.scores(th, ph, r, EVEN, pm)
                               for n, pm in (('parton', BLIND), ('partonLabelled', 1.0))}, w


def partonMatrices(scoreSets, w):
    """{name: information (5, 5)} per 100 fb^-1 of partonScores' score sets with weights w."""
    return {n: w.sum() * information.fisherOfSample(s, w) for n, s in scoreSets.items()}


def parton(sample, lo, hi, r):
    """Bounds of all hadronic W with LHE pT in [lo, hi), |eta| < 2.4, both charges, per 100 fb^-1."""
    _, S, w = partonScores(sample, lo, hi, r)
    return {n: sigmaOf(M) for n, M in partonMatrices(S, w).items()}


def cellsOf(pt, eta, k):
    """2 x 2 cells: above/below the median pT of the bin, |eta| below/above 1.2."""
    med = np.median(pt[k])
    return (pt[k] >= med).astype(int) * 2 + (np.abs(eta[k]) >= 1.2).astype(int)


def entry(sets, th, ph, w, pm, r, cells, partonSigma, k, rng, matrices=None):
    """Per-cell record: yield, bounds, and per set sigma and eps; with a dict `matrices`, each set's debiased
    information and template noise are put in it (label -> (info, noise))."""
    e = {'candidates': int(k.sum()), 'yieldPer100fb': float(w[k].sum()), 'rGen': list(map(float, r)), 'sets': {}}
    b = bounds(th[k], ph[k], w[k], r, pm[k], cells)
    b.update(partonSigma)
    e.update({n: dict(zip(EVEN, map(float, v))) for n, v in b.items()})
    for lab, g in sets:
        kk = np.all(np.isfinite(g[:, k]), axis=0)
        info = information.setInformation(g[:, k][:, kk], th[k][kk], ph[k][kk], w[k][kk], pm[k][kk], r, EVEN,
                                          nboot=20, rng=rng)
        s = polar.precisionFromInformation(info)
        if matrices is not None:
            matrices[lab] = (np.asarray(info), info.noise)
        e['sets'][lab] = {'sigma': dict(zip(EVEN, map(float, s))),
                          'eps': dict(zip(EVEN, map(float, (b['bound'] / s) ** 2))),
                          'epsLabelled': dict(zip(EVEN, map(float, (b['boundLabelled'] / s) ** 2)))}
    if 'parton' in b:
        e['boundOverParton'] = dict(zip(EVEN, map(float, (b['parton'] / b['bound']) ** 2)))
    return e


def resolvedRun(a):
    import resolved
    import resolvedRead as rr
    d = resolved.load(a.sample)
    var, edges = a.bins[0], [float(x) for x in a.bins[1:]]
    bins = rr.binMasks(d, var, edges)
    rgen = resolved.productionRho(a.sample, [b[1] for b in bins], var=var)
    sets = rr.estimatorSets(d)
    pm = np.ones(len(d['w']))
    out = {}
    for (lab, (lo, hi), k), r in zip(bins, rgen):
        rng = np.random.default_rng(17)
        cells = cellsOf(d['hp_pt'], d['hp_eta'], k)
        par = parton(a.sample, lo, hi, r) if var == 'hp_pt' else {}
        out[lab] = entry(sets, d['thetaStar'], d['phiStar'], d['w'], pm, r, cells, par, k, rng)
        print(lab, json.dumps({x: out[lab][x] for x in ('bound', 'boundConditional', 'parton') if x in out[lab]}), flush=True)
        for s, v in out[lab]['sets'].items():
            print('   %-40s sigma %s eps %s' % (s, ['%.4f' % x for x in v['sigma'].values()],
                                                ['%.2f' % x for x in v['eps'].values()]), flush=True)
    return out


def boostedRun(a, load=None, select=None, setsOf=None, bins=None, store=None, counts=None, quiet=False):
    """Per bin of a.bins (pairBenchmark.binsOf) and selection, the entry of every set fitted for the five even
    parameters. load(sample) -> (d, p), default pairBenchmark.loadSet; select(d) -> [(label, mask, set patterns or
    None)], default the one selection pairBenchmark.baseSelection (label ''; keys as before); setsOf(d, p) -> [(label,
    g, free)], default pairBenchmark.sets; bins: precomputed binsOf. store: dict filled per key with the matrices
    ('sets': {set: (info, noise)}, the bound and parton informations); counts: per-LHE-row counts (a Poisson replica)
    multiplying the weights of the rows and of the parton W."""
    import pairBenchmark as pb
    d, p = (load or pb.loadSet)(a.sample)
    allSets = [(lab, g, free) for lab, g, free in (setsOf or pb.sets)(d, p) if list(free) == EVEN]
    sels = select(d) if select else [('', pb.baseSelection(d), None)]
    pm = d['pMinus'] if 'pMinus' in d else np.ones(len(d['w']))
    w = d['w'] if counts is None else d['w'] * counts[d['lheRow']]
    out = {}
    for prefix, kb, rA in (bins if bins is not None else pb.binsOf(a.sample, d, a.bins)):
        lo, hi = [float(x) for x in prefix.split(' ')[1].split('-')] if prefix.startswith('hp_pt') else rec.PT_RANGE
        hasParton = not prefix or prefix.startswith('hp_pt')
        if hasParton:
            rows, S, wp = partonScores(a.sample, lo, hi, rA)
            pmat = partonMatrices(S, wp if counts is None else wp * counts[rows])
        for sl, ks, pats in sels:
            k = ks & kb
            if not k.any():
                continue
            sets = [(lab, g) for lab, g, _ in pb.selectSets(allSets, pats)]
            cells = cellsOf(d['V_pt'], d['V_eta'], k)
            lab = 'boosted %g-%g' % tuple(rec.PT_RANGE) + (' ' + prefix[:-3] if prefix else '') + \
                (' | ' + sl if sl else '')
            mats = {} if store is not None else None
            par = {n: sigmaOf(M) for n, M in pmat.items()} if hasParton else {}
            out[lab] = entry(sets, d['thetaStar'], d['phiStar'], w, pm, rA, cells, par, k, np.random.default_rng(17),
                             mats)
            if store is not None:
                store[lab] = dict(boundMatrices(d['thetaStar'][k], d['phiStar'][k], w[k], rA, pm[k], cells),
                                  sets=mats, **(pmat if hasParton else {}))
            if quiet:
                continue
            print(lab)
            for s, v in out[lab]['sets'].items():
                print('   %-40s sigma %s eps %s' % (s, ['%.4f' % x for x in v['sigma'].values()],
                                                    ['%.2f' % x for x in v['eps'].values()]), flush=True)
    return out


ACCEPTANCES = ('inJet0.8', 'inJet0.8 dRb', 'inJet1.2', 'inJet1.5', 'resolved', 'inJet0.8 or resolved')


def partonAcceptances(lhe):
    """{name: bool (n,)} of the LHE hadronic W: both quarks within dR of the W direction (dRb: and the b of the
    hadronic top beyond 0.8), or both quarks pT > 30 GeV, |eta| < 2.5, dR(q, q') > 0.4 (the resolved jets)."""
    W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
    b = lheTruth.p4(lhe, 'th') - W
    _, eW, pW, _ = kinematics.ptEtaPhiM(W)
    out = {}
    q = [kinematics.ptEtaPhiM(f), kinematics.ptEtaPhiM(W - f)]
    _, eb, pb_, _ = kinematics.ptEtaPhiM(b)
    dR = [kinematics.deltaR(x[1], x[2], eW, pW) for x in q]
    for c in (0.8, 1.2, 1.5):
        out['inJet%g' % c] = (dR[0] < c) & (dR[1] < c)
    out['inJet0.8 dRb'] = out['inJet0.8'] & (kinematics.deltaR(eb, pb_, eW, pW) > 0.8)
    out['resolved'] = ((q[0][0] > 30) & (q[1][0] > 30) & (np.abs(q[0][1]) < 2.5) & (np.abs(q[1][1]) < 2.5) &
                       (kinematics.deltaR(q[0][1], q[0][2], q[1][1], q[1][2]) > 0.4))
    out['inJet0.8 or resolved'] = out['inJet0.8'] | out['resolved']
    return out


def ratioOf(sNum, wNum, sDen, wDen):
    """I_num / I_den per parameter (the diagonal of the inverse Fisher, per 100 fb^-1)."""
    return (sigmaOf(wDen.sum() * information.fisherOfSample(sDen, wDen)) /
            sigmaOf(wNum.sum() * information.fisherOfSample(sNum, wNum))) ** 2


def decomposeRun(a):
    import pairBenchmark as pb
    d, _ = pb.loadSet(a.sample)
    r, _ = rec.halves(nominal=[a.sample])
    lhe = rec.readNpz(a.sample + '_lhe.npz', [p + '_' + c for p in ('Wh', 'Wh_f', 'th') for c in ('E', 'px', 'py', 'pz')]
                      + ['weight'])
    W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
    pt, eta, _, _ = kinematics.ptEtaPhiM(W)
    P = (pt >= rec.PT_RANGE[0]) & (pt < rec.PT_RANGE[1]) & (np.abs(eta) < 2.4)
    th, ph = spin.helicityAnglesP4(W, f)
    wL = rec.meta(a.sample)['sigma_pb'] * 1e3 * rec.LUMI * lhe['weight'] / lhe['weight'].sum()
    # the selected jets' hard-process angles are those of their LHE row (up to the fermion label)
    cRow = np.abs(np.cos(th[d['lheRow']]))
    check = float(np.max(np.abs(cRow - np.abs(np.cos(d['thetaStar'])))))
    sAll = information.scores(th, ph, r, EVEN, BLIND)
    sSel = information.scores(d['thetaStar'], d['phiStar'], r, EVEN, BLIND)
    acc = partonAcceptances(lhe)
    edges = np.linspace(0, 1, 21)
    binAll = np.clip(np.digitize(np.abs(np.cos(th)), edges) - 1, 0, 19)
    binSel = binAll[d['lheRow']]
    rng = np.random.default_rng(23)

    def one(u):
        wa, ws = wL * u, d['w'] * u[d['lheRow']]
        sel = ratioOf(sSel, ws, sAll[:, P], wa[P])
        frac = ws.sum() / wa[P].sum()
        eff = np.bincount(binSel, ws, 20) / np.maximum(np.bincount(binAll[P], wa[P], 20), 1e-300)
        wEff = wa[P] * eff[binAll[P]]
        o = {'boundOverParton': sel, 'yieldFraction': np.full(len(EVEN), frac), 'perEvent': sel / frac,
             'effCosModel': ratioOf(sAll[:, P], wEff, sAll[:, P], wa[P]) / (wEff.sum() / wa[P].sum())}
        for n, m in acc.items():
            k = P & m
            o['fraction ' + n] = np.full(len(EVEN), wa[k].sum() / wa[P].sum())
            o['perEvent ' + n] = ratioOf(sAll[:, k], wa[k], sAll[:, P], wa[P]) / o['fraction ' + n]
        o['predicted inJet0.8 dRb'] = frac * o['perEvent inJet0.8 dRb']
        return o, eff

    nom, eff = one(np.ones(len(wL)))
    reps = [one(rng.poisson(1.0, len(wL)).astype(float))[0] for _ in range(a.nboot)]
    out = {'cosThetaCheck': check, 'effCos': {'edges': edges.tolist(), 'eff': eff.tolist()}, 'rGen': list(map(float, r))}
    for key, v in nom.items():
        R = np.array([x[key] for x in reps])
        out[key] = {p: [float(v[i]), float(np.std(R[:, i], ddof=1))] for i, p in enumerate(EVEN)}
    # the tests: the ratio against its predictions, the error of the difference from the shared replicas
    for pred in ('effCosModel', 'perEvent inJet0.8 dRb'):
        D = np.array([x['perEvent'] - x[pred] for x in reps])
        out['perEvent minus ' + pred] = {p: [float(nom['perEvent'][i] - nom[pred][i]), float(np.std(D[:, i], ddof=1))]
                                         for i, p in enumerate(EVEN)}
    for key in ('boundOverParton', 'yieldFraction', 'perEvent', 'effCosModel', 'perEvent inJet0.8 dRb',
                'predicted inJet0.8 dRb', 'perEvent minus effCosModel', 'perEvent minus perEvent inJet0.8 dRb'):
        print('%-40s %s' % (key, ' '.join('%.3f(%.3f)' % tuple(out[key][p]) for p in EVEN)), flush=True)
    for n in ACCEPTANCES:
        print('%-40s frac %.3f  perEvent %s' % (n, out['fraction ' + n]['rho_00'][0],
                                                ' '.join('%.3f(%.3f)' % tuple(out['perEvent ' + n][p]) for p in EVEN)))
    print('cos theta* check', check)
    return {'boosted %g-%g' % tuple(rec.PT_RANGE): out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('category', choices=('resolved', 'boosted', 'decompose'))
    ap.add_argument('sample')
    ap.add_argument('--bins', nargs='+', help='VAR E0 E1 ... (resolved default hp_pt 0 100 200 450; boosted: '
                    'pairBenchmark.binsOf, default the whole PT_RANGE)')
    ap.add_argument('--nboot', type=int, default=30)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    if a.category == 'resolved' and a.bins is None:
        a.bins = ['hp_pt', '0', '100', '200', '450']
    res = {'resolved': resolvedRun, 'boosted': boostedRun, 'decompose': decomposeRun}[a.category](a)
    res['_meta'] = {'script': os.path.basename(__file__), 'samples': [a.sample], 'quickStride': rec.quickStride(),
                    'category': a.category, 'bins': a.bins, 'free': EVEN,
                    'code': {f: hashlib.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), 'rb')
                                            .read()).hexdigest()
                             for f in ('informationRead.py', 'information.py', 'records.py', 'resolved.py')}}
    with open(a.out, 'w') as f:
        json.dump(res, f)


if __name__ == '__main__':
    main()
