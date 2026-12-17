"""Wider-cone W candidates (planning/wide_cone.md): the information of the wide-region estimator sets against the
in-jet reference (info), their shifts under the tier-1 shower variations (shifts), and the report of both against the
card's predictions and decision rules (report).

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol); report
reads no record. Inputs: the records of widecone.load (EOS through xrootd when VPOL_RECORDS is an empty directory;
subsample mode with VPOL_QUICK=1). Usage:
    python3 wideConeRead.py info <sample> [--bins hp_pt 200 300 450] [--replicas N] [--first-replica I]
        [--no-nominal] [--inner N] --out DIR      (blocks of replicas in separate jobs share counts by index)
    python3 wideConeRead.py shifts <nominal> --variations ... [--controls ...] [--weights ...] [--plant ...]
        [--nboot N] --bins hp_pt 200 450 --out shifts.json      (pairBenchmark.main with the wide loader)
    python3 wideConeRead.py report --info DIR [DIR ...] --shifts JSON [JSON ...] [--name wide_cone]
Outputs: info: DIR/info.json (informationRead.boostedRun per bin, selection and set: sigma by the library rule, eps;
the containment-join check of validation 3) and DIR/matrices.npz (per cell and set the debiased information and its
template noise, the bound and parton informations; 'rep<i>|' the same for each Poisson replica per LHE event (seed
23, the whole pT range only); 'halves|' and 'inner|' the deciding cells with the response and covariance from
independent halves, and with --inner response replicas). report: result_<name>.json through anResults.writeResult
(VPOL_RESULTS, default the working directory) with every derived number of the card (plain-inverse sigma with the
guard, rho_00 alone, eps, G', kappa, the B0 -> W0.8 factor, the halves and inner-replica checks, G'' of the
record-level relaxed selections against the window, the decision of each candidate against E3d on W0.8 (the card's
rule) and, post hoc, on the window, nulls and plants).
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EVEN = ['rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D']
WHOLE = 'boosted 200-450'
RADII = (0.8, 1.0, 1.2, 1.5)
PREFIX = {0.8: 'R08', 1.0: 'R10', 1.2: 'R12', 1.5: 'R15'}
COMB = 'E3d+R12+R15'
TRUTH_SET = 'truth set: hard-process harmonics'
PYTHIA = ['t1P%d' % i for i in range(2, 9)]
WEIGHTS = ('fsrdefhi', 'fsrdeflo', 'isrdefhi', 'isrdeflo')
RELAXED = ('window', 'no window', 'sd>20', 'window or AK4<1.2')   # widecone.RELAXED; 'window' is their reference


# ---- info

def cellKey(sel):
    """The key of selection `sel` in the whole range 200-450 GeV (informationRead.boostedRun with --bins hp_pt ...
    450)."""
    return '%s hp_pt 200-450 | %s' % (WHOLE, sel)




def deciding():
    """(selection, set) of the cells that decide (2.2): E3d on B0, W0.8 and W0.8first; each region set on its W_R,
    W_R^first and W_R^b; the jn sets and the combination on their W_R."""
    out = [('B0', 'E3d'), ('W0.8', 'E3d'), ('W0.8first', 'E3d')]
    for R in RADII:
        out += [('W%g%s' % (R, v), PREFIX[R]) for v in ('', 'first', 'b')]
    return out + [('W1.2', 'R12jn'), ('W1.5', 'R15jn'), ('W1.5', COMB)]


def gprimeCells():
    """(selection, set) of every G' (the deciding cells and the E3d, jn and combined sets on each W_R)."""
    return deciding() + [('W%g' % R, x) for R in RADII for x in ('E3d', COMB, 'R12jn', 'R15jn')]


def replicaCells():
    """{selection: sets} every replica recomputes: those of G', kappa, the factors and the bound ratios."""
    out = {}
    for sl, s in gprimeCells() + [('W0.8', x) for x in ('R08', 'R10', 'R12', 'R15')] + [('W0.8b', 'E3d')] + \
            [(lab, 'E3d') for lab in RELAXED]:
        if s not in out.setdefault(sl, []):
            out[sl].append(s)
    return out


def infoRun(a):
    import informationRead as ir
    import pairBenchmark as pb
    import records as rec
    import widecone
    from bvana import kinematics
    import information
    d, p = widecone.load(a.sample)
    load = lambda s, *x: (d, p)  # noqa: E731
    sel = lambda dd: widecone.selections(dd, 'info')  # noqa: E731
    bins = pb.binsOf(a.sample, d, a.bins)
    arrays = {}

    def put(prefix, store):
        for cell, m in store.items():
            for name, M in m.items():
                if name == 'sets':
                    for s, (I, N) in M.items():
                        arrays['%s%s|%s|info' % (prefix, cell, s)] = I
                        arrays['%s%s|%s|noise' % (prefix, cell, s)] = N
                else:
                    arrays['%s%s|%s' % (prefix, cell, name)] = M
    out = {}
    nIds = len(rec.readNpz(a.sample + '_lhe.npz', ['weight'])['weight'])

    def selRep(dd):
        cells = replicaCells()
        return [(lab, m, cells[lab]) for lab, m, _ in widecone.selections(dd, 'info') if lab in cells]
    for i in range(a.first_replica, a.first_replica + a.replicas):
        # the counts of replica i depend on i alone: blocks of replicas in separate jobs share them across sets
        c = np.random.default_rng([23, i]).poisson(1.0, nIds).astype(float)
        st = {}
        ir.boostedRun(a, load, selRep, widecone.sets, bins=[bins[-1]], store=st, counts=c, quiet=True)
        put('rep%03d|' % i, st)
        print('replica', i, flush=True)
    if not a.nominal:
        return finish(a, out, arrays, rec)
    store = {}
    out = ir.boostedRun(a, load, sel, widecone.sets, bins=bins, store=store)
    put('', store)
    # the deciding cells: independent halves (response from even LHE rows) and more response replicas
    sets = {lab: g for lab, g, _ in widecone.sets(d, p)}
    pm = d['pMinus'] if 'pMinus' in d else np.ones(len(d['w']))
    _, kb, rA = bins[-1]
    for sl, s in deciding():
        k = d['sel_' + sl] & kb
        g = sets[s]
        k &= np.all(np.isfinite(g), axis=0)
        args = (g[:, k], d['thetaStar'][k], d['phiStar'][k], d['w'][k], pm[k], rA, EVEN)
        for tag, kw in (('halves', dict(nboot=a.inner, response=d['lheRow'][k] % 2 == 0)),
                        ('inner', dict(nboot=a.inner))):
            I = information.setInformation(*args, rng=np.random.default_rng(17), **kw)
            arrays['%s|%s|%s|info' % (tag, cellKey(sl), s)] = np.asarray(I)
            arrays['%s|%s|%s|noise' % (tag, cellKey(sl), s)] = I.noise
    # validation 3: the hard-process containment at 0.8 against the records' `contained`, on rows where it is mixed
    k = d['sel_jcheck']
    dr = lambda i, q: kinematics.deltaR(d['jet_eta'][k], d['jet_phi'][k], d[q + 'Eta'][i], d[q + 'Phi'][i])  # noqa
    rows = np.flatnonzero(k)
    perm = rows[np.random.default_rng(5).permutation(len(rows))]
    cont = d['contained'][k].astype(bool)
    check = {}
    for name, idx in (('join', rows), ('defect: lheRow shuffled', perm), ('defect: always true', None)):
        lc = np.ones(len(rows), bool) if idx is None else (dr(idx, 'q1') < 0.8) & (dr(idx, 'q2') < 0.8)
        pc, pn = float(lc[cont].mean()), float(lc[~cont].mean())
        check[name] = {'pGivenContained': pc, 'pGivenNotContained': pn, 'difference': pc - pn,
                       'passes': bool(pc - pn >= 0.6), 'asPredicted': bool(pc >= 0.95 and pn <= 0.25)}
    check['rows'], check['containedFraction'] = int(len(rows)), float(cont.mean())
    print('containment join', json.dumps(check), flush=True)
    out['_containmentJoin'] = check
    return finish(a, out, arrays, rec)


def finish(a, out, arrays, rec):
    out['_meta'] = {'script': os.path.basename(__file__), 'samples': [a.sample], 'quickStride': rec.quickStride(),
                    'bins': a.bins, 'replicas': [a.first_replica, a.replicas], 'nominal': a.nominal, 'inner': a.inner,
                    'free': EVEN, 'code': codeHashes()}
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, 'info.json'), 'w') as f:
        json.dump(out, f)
    np.savez(os.path.join(a.out, 'matrices.npz'), **arrays)


def codeHashes():
    files = ('wideConeRead.py', 'widecone.py', 'informationRead.py', 'information.py', 'records.py', 'pairBenchmark.py',
             os.path.join('..', '..', 'bvana', 'polar.py'))
    return {os.path.basename(f): hashlib.md5(open(os.path.join(HERE, f), 'rb').read()).hexdigest() for f in files}


# ---- report

def boundSigma(M):
    return np.sqrt(np.diag(np.linalg.inv(M)))


class Info:
    """The stored matrices of the info runs of one sample (one with the nominal, any number of replica blocks): sigma
    of a set in a cell (prefix '' nominal, 'rep<i>|' replicas)."""

    def __init__(self, paths):
        self.m, self.json = {}, None
        for path in paths:
            with open(os.path.join(path, 'info.json')) as f:
                js = json.load(f)
            if js['_meta']['nominal']:
                self.json = js
            z = np.load(os.path.join(path, 'matrices.npz'))
            self.m.update({k: z[k] for k in z.files})
        self.reps_ = sorted({k.split('|')[0] for k in self.m if k.startswith('rep')})
        self.nrep = len(self.reps_)
        self.sample = self.json['_meta']['samples'][0]

    def has(self, cell, s, pre=''):
        return '%s%s|%s|info' % (pre, cell, s) in self.m

    def sigma(self, cell, s, pre=''):
        import widecone
        return widecone.plainSigma(self.m['%s%s|%s|info' % (pre, cell, s)], self.m['%s%s|%s|noise' % (pre, cell, s)])

    def bound(self, cell, name='bound', pre=''):
        return boundSigma(self.m['%s%s|%s' % (pre, cell, name)])

    def reps(self, f):
        """f(prefix) over the replicas (whole range only), as an array."""
        return np.array([f(r + '|') for r in self.reps_])


def withError(info, f):
    """(value, sigma over the replicas) of f(prefix)."""
    x = f('')
    r = info.reps(f) if info.nrep > 1 else None
    return x, (np.std(r, axis=0, ddof=1) if r is not None else None), r


def infoSummary(info):
    """Every derived information number of the card for one sample: per cell and set the plain sigma with the guard,
    rho_00 alone, the library sigma, eps, I_bound / I_parton, f and a, eta; and, in the whole range with replica
    errors, G', kappa and the B0 -> W0.8 factor."""
    out = {'cells': {}, 'whole': {}}
    for cell, e in info.json.items():
        if cell.startswith('_'):
            continue
        c = {'candidates': e['candidates'], 'yieldPer100fb': e['yieldPer100fb'], 'sets': {}}
        b = info.bound(cell)
        c['sigmaBound'] = dict(zip(EVEN, b.tolist()))
        if 'boundOverParton' in e:
            par = info.bound(cell, 'parton')
            c['boundOverParton'] = dict(zip(EVEN, ((par / b) ** 2).tolist()))
        for s, v in e['sets'].items():
            sig, ok, lam, alone = info.sigma(cell, s)
            c['sets'][s] = {'sigma': dict(zip(EVEN, sig.tolist())), 'constrained': ok, 'minEigenRatio': lam,
                            'sigmaRho00Alone': alone, 'sigmaLibrary': v['sigma'],
                            'eps': dict(zip(EVEN, ((b / sig) ** 2).tolist())),
                            'epsRho00Alone': float((b[0] / alone) ** 2)}
            if 'boundOverParton' in c:
                c['sets'][s]['eta'] = dict(zip(EVEN, ((par / sig) ** 2).tolist()))
        out['cells'][cell] = c
    # the whole range: information ratios with replica errors (rho_00 by five-free and alone; other parameters)
    ref = cellKey('W0.8')

    def ratio(cellA, setA, cellB, setB, par):
        """I(A) / I(B) of parameter `par` (an index of EVEN) or of rho_00 alone free ('alone')."""
        def f(pre):
            a, b = info.sigma(cellA, setA, pre), info.sigma(cellB, setB, pre)
            return (b[3] / a[3]) ** 2 if par == 'alone' else (b[0][par] / a[0][par]) ** 2
        return f

    TAGS = (('all5', 0), ('rho00Alone', 'alone'), ('Re_rho_pm', 1), ('Re_D', 3))

    W = {}
    for sl, s in gprimeCells():
        cell = cellKey(sl)
        if not info.has(cell, s):
            continue
        for tag, par in TAGS:
            x, e, r = withError(info, ratio(cell, s, ref, 'E3d', par))
            W.setdefault('Gprime', {}).setdefault('%s | %s' % (sl, s), {})[tag] = {
                'value': x, 'sigma': e, 'nominalConstrained': info.sigma(cell, s)[1]}
            W.setdefault('_GprimeReplicas', {})[('%s | %s' % (sl, s), tag)] = r
    for R in RADII[1:] + ('R12jn', 'R15jn'):
        s = PREFIX.get(R, R)
        for tag, par in TAGS:
            x, e, _ = withError(info, ratio(ref, s, ref, 'R08', par))
            W.setdefault('kappa', {}).setdefault(s, {})[tag] = {'value': x, 'sigma': e}
    for name, cell in (('B0 -> W0.8', cellKey('B0')), ('row choice W0.8 / W0.8first', cellKey('W0.8first'))):
        for tag, par in TAGS:
            x, e, _ = withError(info, ratio(ref, 'E3d', cell, 'E3d', par))
            W.setdefault('factors', {}).setdefault(name, {})[tag] = {'value': x, 'sigma': e}
    # the bound ratios I_bound(W_R) / I_bound(W_0.8) and of W_R^b against W_0.8 and W_0.8^b (rho_00)
    for R in RADII[1:]:
        for v, den in (('', 'W0.8'), ('b', 'W0.8'), ('b', 'W0.8b')):
            f = lambda pre, R=R, v=v, den=den: (info.bound(cellKey(den), pre=pre)[0] /  # noqa: E731
                                                info.bound(cellKey('W%g%s' % (R, v)), pre=pre)[0]) ** 2
            x, e, _ = withError(info, f)
            W.setdefault('boundRatio', {})['W%g%s / %s' % (R, v, den)] = {'value': x, 'sigma': e}
    # the record-level selections against the window: G'' = I(E3d, selection) / I(E3d, window), and against B0
    for lab in RELAXED:
        for den in ('window', 'B0'):
            for tag, par in TAGS:
                x, e, _ = withError(info, ratio(cellKey(lab), 'E3d', cellKey(den), 'E3d', par))
                W.setdefault('relaxed', {}).setdefault('%s / %s' % (lab, den), {})[tag] = {'value': x, 'sigma': e}
    # the information a set adds on the same rows: I(set) / I(E3d) on each W_R and on the relaxed selections
    for sl, s in [('W%g' % R, x) for R in RADII[1:] for x in (PREFIX[R], COMB, 'R12jn', 'R15jn')] + \
            [(lab, 'R12') for lab in RELAXED]:
        if not info.has(cellKey(sl), s):
            continue
        withReps = info.nrep > 1 and info.has(cellKey(sl), s, info.reps_[0] + '|')
        for tag, par in TAGS[:2]:
            f = ratio(cellKey(sl), s, cellKey(sl), 'E3d', par)
            x, e = withError(info, f)[:2] if withReps else (f(''), None)
            W.setdefault('sameRows', {}).setdefault('%s | %s / E3d' % (sl, s), {})[tag] = {'value': x, 'sigma': e}
    # the deciding cells recomputed with response and covariance from independent halves, and with more response
    # replicas: G' (rho_00) against the nominal, in units of its replica sigma
    for pre in ('halves', 'inner'):
        for sl, s in deciding():
            cell = cellKey(sl)
            if (sl, s) == ('W0.8', 'E3d') or not info.has(cell, s, pre + '|') or info.nrep <= 1:
                continue
            for tag, par in TAGS[:2]:
                x = ratio(cell, s, ref, 'E3d', par)(pre + '|')
                g = W['Gprime']['%s | %s' % (sl, s)][tag]
                W.setdefault(pre + 'Check', {}).setdefault('%s | %s' % (sl, s), {})[tag] = {
                    'value': x, 'nominal': g['value'], 'sigma': g['sigma'], 'pull': (x - g['value']) / g['sigma']}
    out['whole'] = W
    return out


def decideInformation(W, minG=1.3):
    """Criterion 1 per candidate (2.2, widecone.criterion1), b the bootstrap bias of the maximum over the candidates
    (rho_00, five free and alone separately), with the halves check where the cell has one."""
    import widecone
    cands = [k for k in W['Gprime'] if not k.startswith(('B0', 'W0.8 | E3d', 'W0.8first | E3d'))]
    out = {}
    for tag in ('all5', 'rho00Alone'):
        g = np.array([W['Gprime'][k][tag]['value'] for k in cands])
        b = widecone.biasOfMax(g, np.array([W['_GprimeReplicas'][(k, tag)] for k in cands]))
        for k, x in zip(cands, g):
            s = W['Gprime'][k][tag]['sigma']
            h = W.get('halvesCheck', {}).get(k, {}).get(tag, {}).get('pull')
            out.setdefault(k, {})[tag] = {'Gprime': float(x), 'sigma': float(s), 'biasOfMax': b, 'halvesPull': h,
                                          'outcome': widecone.criterion1(x, s, b, minG, h)}
    return out


def mergeShifts(files):
    import pairBenchmark as pb
    return pb.combine(files)


def shiftKey(sel, s):
    return '%s | hp_pt 200-450 | %s' % (sel, s)


def estimatorPart(res, sel, s, v):
    """(value, replicas) of set s minus the truth set on the same selection, rho_00, variation v."""
    a, t = res[shiftKey(sel, s)], res[shiftKey(sel, TRUTH_SET)]
    i, j = a['free'].index('rho_00'), t['free'].index('rho_00')
    ra, rt = np.array(a['replicas'][v])[:, i], np.array(t['replicas'][v])[:, j]
    return a['shift'][v]['rho_00'] - t['shift'][v]['rho_00'], ra - rt


def decideTotal(res, Gp, sigma0, variations, ref='W0.8'):
    """Criterion 2 (2.2) per candidate set on its W_R: Delta_v = sqrt(sigma0^2 / G' + e_set^2) - sqrt(sigma0^2 +
    e_E3d,ref^2) and its replica spread, for every variation; the outcome. ref: the selection of the reference E3d
    (W0.8; 'window' for the record-level selections, with G' their G''); the reference itself is skipped."""
    import widecone
    out = {}
    for key, g in Gp.items():
        sel, s = key.split(' | ')
        if shiftKey(sel, s) not in res or sel.endswith(('first', 'b')) or (sel, s) == (ref, 'E3d'):
            continue
        rows, verdicts = {}, []
        for v in variations:
            if v not in res[shiftKey(sel, s)]['shift']:
                continue
            e, re_ = estimatorPart(res, sel, s, v)
            e0, r0 = estimatorPart(res, ref, 'E3d', v)
            rows[v] = dict(widecone.criterion2(sigma0, g, e, re_, e0, r0), estimatorPart=float(e),
                           estimatorPartReference=float(e0), sigmaEstimatorPart=float(np.std(re_, ddof=1)))
            verdicts.append(rows[v]['verdict'])
        out[key] = {'variations': rows, 'outcome': 'fails' if 'fails' in verdicts else
                    'passes' if verdicts and all(x == 'passes' for x in verdicts) else 'not resolved'}
    return out


def nulls(res, control):
    """P1 - P0 nulls: pulls of rho_00 and Re rho_+- of every set and truth row; Re D against -0.010 +- 0.004; the
    same-row differences (set - E3d) on every parameter."""
    import pairBenchmark as pb
    out = {}
    for pars, name in ((('rho_00', 'Re_rho_pm'), 'rho00 and Re rho+-'),):
        pull, R = [], []
        for r in res.values():
            if not isinstance(r, dict) or control not in r.get('shift', {}):
                continue
            reps = np.array(r['replicas'][control])
            for i, f in enumerate(r['free']):
                if f in pars:
                    pull.append(r['shift'][control][f] / r['shiftSigma'][control][f])
                    R.append(reps[:, i])
        out[name] = pb.nullOfPulls(np.array(pull), np.array(R))
    out['Re D against -0.010 +- 0.004'] = {
        k: {'shift': r['shift'][control]['Re_D'], 'sigma': r['shiftSigma'][control]['Re_D'],
            'pull': (r['shift'][control]['Re_D'] + 0.010) / np.hypot(r['shiftSigma'][control]['Re_D'], 0.004)}
        for k, r in res.items() if isinstance(r, dict) and control in r.get('shift', {}) and 'Re_D' in r['free']}
    pull, R = [], []
    for k, r in res.items():
        if not isinstance(r, dict) or control not in r.get('shiftVsFirst', {}) or k.endswith('| E3d') or \
                r.get('truth') or k.endswith(TRUTH_SET):
            continue
        first = res[k.rsplit(' | ', 1)[0] + ' | E3d']
        reps = np.array(r['replicas'][control]) - np.array(first['replicas'][control])
        for i, f in enumerate(r['free']):
            pull.append(r['shiftVsFirst'][control][f] / r['shiftVsFirstSigma'][control][f])
            R.append(reps[:, i])
    out['same-row differences'] = pb.nullOfPulls(np.array(pull), np.array(R))
    return out


def reportRun(a):
    import pairBenchmark as pb
    sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'notes', 'Vpol_tt_semi_AN', 'scripts'))
    R = {'info': {}, 'meta': {'script': os.path.basename(__file__), 'samples': [], 'quickStride': None,
                              'inputs': {'info': a.info, 'shifts': a.shifts}}}
    groups = {}
    for p in a.info:
        with open(os.path.join(p, 'info.json')) as f:
            groups.setdefault(json.load(f)['_meta']['samples'][0], []).append(p)
    infos = [Info(v) for v in groups.values()]
    for info in infos:
        S = infoSummary(info)
        # the decision needs replica errors; samples without replicas (t1H0, t1H1) are reported only
        S['decisionInformation'] = decideInformation(S['whole']) if info.nrep > 1 else None
        S['whole'].pop('_GprimeReplicas')
        S['containmentJoin'] = info.json['_containmentJoin']
        R['info'][info.sample] = S
        R['meta']['samples'].append(info.sample)
        R['meta']['quickStride'] = info.json['_meta']['quickStride']
        R['meta'].setdefault('code', {})[info.sample] = info.json['_meta']['code']
    if a.shifts:
        res = mergeShifts(a.shifts)
        nom = infos[0]
        ref = cellKey('W0.8')
        sigma0 = nom.sigma(ref, 'E3d')[0][0]
        Gp = {k: v['all5']['value'] for k, v in R['info'][nom.sample]['whole']['Gprime'].items()}
        variations = [v for v in PYTHIA + ['t1H0'] + ['%s@%s' % (nom.sample, w) for w in WEIGHTS]
                      if any(v in r.get('shift', {}) for r in res.values() if isinstance(r, dict))]
        rw = R['info'][nom.sample]['whole']['relaxed']
        sigmaW = nom.sigma(cellKey('window'), 'E3d')[0][0]
        Grel = {'%s | E3d' % lab: rw['%s / window' % lab]['all5']['value'] for lab in RELAXED if lab != 'window'}
        R['shifts'] = {'sigma0': float(sigma0), 'variationsInRule': variations,
                       'decisionTotal': decideTotal(res, Gp, sigma0, variations),
                       'sigma0Window': float(sigmaW),
                       'decisionTotalRelaxed': decideTotal(res, Grel, sigmaW, variations, ref='window'),
                       # post hoc (added 2026-12-17 after the W0.8 shifts were seen; not in the card's rule): the W_R
                       # sets against E3d on the window, G' rescaled by I(E3d, W0.8) / I(E3d, window)
                       'decisionTotalVsWindowPostHoc': decideTotal(
                           res, {k: g * (sigmaW / sigma0) ** 2 for k, g in Gp.items()}, sigmaW, variations,
                           ref='window'),
                       'nulls': nulls(res, 't1P1') if any('t1P1' in r.get('shift', {}) for r in res.values()
                                                         if isinstance(r, dict)) else None,
                       'events': res.get('_events')}
        table = {}
        for k, r in res.items():
            if not isinstance(r, dict) or 'shift' not in r or k.startswith('_'):
                continue
            sel, _, s = k.split(' | ')
            for v in r['shift']:
                if '@' in v and not v.split('@')[1] in WEIGHTS:
                    continue
                row = {'shift': r['shift'][v], 'sigma': r['shiftSigma'][v]}
                if not r.get('truth') and s != TRUTH_SET and shiftKey(sel, TRUTH_SET) in res:
                    e, re_ = estimatorPart(res, sel, s, v)
                    row['estimatorPartRho00'] = [float(e), float(np.std(re_, ddof=1))]
                if 'shiftVsFirst' in r and v in r['shiftVsFirst']:
                    row['minusE3d'] = r['shiftVsFirst'][v]
                    row['minusE3dSigma'] = r['shiftVsFirstSigma'][v]
                table.setdefault(k, {})[v] = row
        R['shifts']['table'] = table
        # pairBenchmark.combine keeps the shifts only: the plant controls are read from each run's own summary
        R['shifts']['plants'] = {}
        for fn in a.shifts:
            with open(fn) as f:
                R['shifts']['plants'].update({k: v for k, v in json.load(f).get('_summary', {}).items()
                                              if k.startswith(('plant', 'control'))})
        R['shifts']['sigmaStatLibrary'] = {k: r.get('sigma') for k, r in res.items()
                                           if isinstance(r, dict) and 'sigma' in r}
    import anResults
    print(anResults.writeResult(a.name, R))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'shifts':
        import pairBenchmark as pb
        import widecone
        del sys.argv[1]
        pb.main(widecone.load, lambda d: widecone.selections(d, 'shifts'), widecone.sets)
        return
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    i = sub.add_parser('info')
    i.add_argument('sample')
    i.add_argument('--bins', nargs='+', default=['hp_pt', '200', '300', '450'])
    i.add_argument('--replicas', type=int, default=20, help='Poisson replicas per LHE event (whole range)')
    i.add_argument('--first-replica', type=int, default=0)
    i.add_argument('--no-nominal', dest='nominal', action='store_false', help='replicas only (a block of them)')
    i.add_argument('--inner', type=int, default=100, help='response replicas of the deciding cells')
    i.add_argument('--out', required=True)
    r = sub.add_parser('report')
    r.add_argument('--info', nargs='+', required=True)
    r.add_argument('--shifts', nargs='*', default=[])
    r.add_argument('--name', default='wide_cone')
    a = ap.parse_args()
    {'info': infoRun, 'report': reportRun}[a.cmd](a)


if __name__ == '__main__':
    main()
