"""Why the energy-flow observables respond to Delta: the selection efficiency of the
hadronic W depends on which decay quark goes forward, and the fit then couples rho_00 to Delta.

(1) Efficiency asymmetry: the W jets of make_estimators.selection (generator-level selection with the mass window,
    200 <= pT_W < 450 GeV, |eta_W| < 2.4) over all hadronic W of the LHE events in the same range, for the fermion
    forward (cos theta > 0) and backward, in bins of |cos theta|, per W charge and decay flavour (ud, cs; from the tt
    records paired with the LHE events, lheTruth.join).
(2) Coupling: the seven energy-flow and five charge-flow (kappa 0.5) observables, all eight parameters free: the
    correlation of rho_00 with Delta (Fisher information without debiasing), the precision of rho_00 with Delta free and
    fixed, and drho_00/dDelta = V(rho_00, Delta) / V(Delta, Delta): the shift of the fitted rho_00 per unit change of
    the value at which Delta is fixed; and the same shift in the measurement's configuration (energy flow, even
    parameters free, odd fixed).

Two steps:
    python3 make_deltaresponse.py --compute [--tag NAME | --partons b|noB|containment] [samples...]
        analysis: records and fits (condor with submit_an.py --lazy; quick.py); default the 4M set; with --tag only
        (1), for model variations of the same LHE events (e.g. --tag Herwig TTsemi_tmpl0_r4_Herwig ...); --partons
        (1) with the selection core on the hard-process partons (NAME Partons, PartonsNoB, PartonsCont)
    python3 make_deltaresponse.py [--tag NAME | --partons ...]
        report: table and macros from the result of NAME, without an option from each result of REPORTED found
        (seconds)
Environment: coffea container (condor) or mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:
<this directory>); the report reads no records.
Inputs: analysis: records (jets, variants, tt, lhe) of the samples; report: result_deltaresp[_NAME].json
(anResults.readResult: env VPOL_RESULTS, else anResults.RESULTS).
Outputs: analysis: result_deltaresp[_NAME].json (anResults.writeResult; contents in compute()); report:
deltaresp_table[_NAME].tex, numbers_deltaresp[_NAME].tex (macros drespNAME...).
"""
import os
import sys

import numpy as np

import anNumbers
import anResults
from bvana import polar, spin
# record modules load when the analysis step first uses them (reportguard.py)
rec = anResults.lazyImport('records')
tc = anResults.lazyImport('ttcommon')
mi = anResults.lazyImport('make_intervals')
lheTruth = anResults.lazyImport('lheTruth')

EDGES = np.array([0.0, 0.3, 0.6, 0.8, 1.0])
FLAV = {'ud': (1, 2), 'cs': (3, 4)}
# record columns read here and in make_intervals.data besides the loaders' own (records.setColumns)
COLUMNS = ['tt_Wh_d1Id', 'tt_Wh_d2Id', 'matched']     # and make_intervals.COLUMNS
# the results the report step reads without an option ('' = the nominal)
REPORTED = ('', 'Herwig', 'stageFSR', 'stageHad', 'Partons', 'PartonsNoB', 'PartonsCont')


def counts(samples, partons=None):
    """{(sign, flavour, bin, 'F'/'B'): (all, selected)} summed over the samples; partons (None, 'b' or 'noB'): the
    selection of partonSelection on the hard process instead of the jet selection."""
    tot = {}
    for smp in samples:
        lhe = tc.loadLHE(smp)
        W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
        pt = np.hypot(W[1], W[2])
        inRange = (pt >= rec.PT_RANGE[0]) & (pt < rec.PT_RANGE[1]) & (np.abs(np.arcsinh(W[3] / pt)) < 2.4)
        c = np.cos(spin.helicityAnglesP4(W, f)[0])
        tt = tc.loadTT(smp)
        iL, iT = lheTruth.join(lhe, tt)
        up = np.zeros(len(c), int)           # the up-type quark of the decay (u or c); 0 if unmatched
        d1, d2 = np.abs(tt['Wh_d1Id'][iT]).astype(int), np.abs(tt['Wh_d2Id'][iT]).astype(int)
        up[iL] = np.where(np.isin(d1, (2, 4)), d1, d2)
        if partons is None:
            d = rec.withVariantsOne(smp, hp=True)
            k = rec.selection(d, 'E3d', rec.EVEN_EST)
            sel = np.zeros(len(c), bool)
            sel[d['lheRow'][k]] = True
        else:
            sel = partonSelection(lhe, 'containment' if partons == 'containment' else partons == 'b')
        for sgn in (1, -1):
            for flav, ids in FLAV.items():
                m = inRange & (np.sign(lhe['Wh_id']) == sgn) & (up == ids[1])
                for i, (lo, hi) in enumerate(zip(EDGES[:-1], EDGES[1:])):
                    for side, cs in (('F', (c > lo) & (c <= hi)), ('B', (c < -lo) & (c >= -hi))):
                        n, s = tot.get((sgn, flav, i, side), (0, 0))
                        tot[(sgn, flav, i, side)] = (n + np.sum(m & cs), s + np.sum(m & cs & sel))
    return tot


def partonSelection(lhe, requireB):
    """The angular core of the selection applied to the hard-process partons (no shower): both decay quarks within
    Delta R = 0.8 of the W, the lepton (and, with requireB, the b of the same top) outside it; requireB =
    'containment': the quarks only."""
    def eta_phi(P):
        pt = np.hypot(P[1], P[2])
        return np.arcsinh(P[3] / np.maximum(pt, 1e-9)), np.arctan2(P[2], P[1])

    def dR(A, B):
        (ea, pa), (eb, pb) = eta_phi(A), eta_phi(B)
        return np.hypot(ea - eb, (pa - pb + np.pi) % (2 * np.pi) - np.pi)
    W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
    Wl, fl = lheTruth.p4(lhe, 'Wl'), lheTruth.p4(lhe, 'Wl_f')
    lep = np.where(lhe['Wl_id'] > 0, Wl - fl, fl)          # the fermion of a W+ -> l nu is the neutrino
    b = lheTruth.p4(lhe, 'th') - W
    k = (dR(f, W) < 0.8) & (dR(W - f, W) < 0.8)
    if requireB == 'containment':
        return k
    k &= dR(lep, W) > 0.8
    return k & (dR(b, W) > 0.8) if requireB else k


def coupling(samples, ch):
    G, th, ph, w, r0 = mi.data(samples, ch)
    g = G['All']
    t0 = polar.paramsToTheta(r0)
    resp = polar.responseMatrix(g, th, ph, np.ones(len(w)), r0, w)
    dg = g - np.average(g, axis=1, weights=w)[:, None]
    cov = (dg * w) @ dg.T / w.sum() / w.sum()
    J = resp.jacobian(t0)
    V = np.linalg.inv(J.T @ np.linalg.inv(cov) @ J)
    iR, iD = polar.THETA.index('rho_00'), polar.THETA.index('Delta')
    keep = [i for i in range(len(polar.THETA)) if i != iD]
    Vfix = np.linalg.inv((J.T @ np.linalg.inv(cov) @ J)[np.ix_(keep, keep)])
    # the measurement's configuration: energy flow, even parameters free, odd fixed; fixing Delta at a value off by
    # dDelta shifts the even fit by -(J_E' C^-1 J_E)^-1 J_E' C^-1 J_Delta dDelta
    gE = G['Even']
    respE = polar.responseMatrix(gE, th, ph, np.ones(len(w)), r0, w)
    dgE = gE - np.average(gE, axis=1, weights=w)[:, None]
    covE = (dgE * w) @ dgE.T / w.sum() / w.sum()
    JE = respE.jacobian(t0)
    iEven = [polar.THETA.index(p) for p in polar.EVEN]
    Ci = np.linalg.inv(covE)
    beta = np.linalg.solve(JE[:, iEven].T @ Ci @ JE[:, iEven], JE[:, iEven].T @ Ci @ JE[:, iD])
    return {'corr': V[iR, iD] / np.sqrt(V[iR, iR] * V[iD, iD]), 'sigFree': np.sqrt(V[iR, iR]),
            'sigFixed': np.sqrt(Vfix[keep.index(iR), keep.index(iR)]), 'slope': V[iR, iD] / V[iD, iD],
            'slopeMeas': -beta[polar.EVEN.index('rho_00')]}


def resultName(tag):
    return 'deltaresp' + ('_' + tag if tag else '')


def compute(samples, tag, partons):
    """The result, unrounded: tag, partons, counts (per W sign, flavour, |cos theta| bin and side F/B: all, selected)
    and, for the nominal (tag ''), coupling per W charge (corr, sigFree, sigFixed, slope, slopeMeas of coupling()).
    meta: samples, quick stride."""
    R = {'meta': {'script': os.path.basename(__file__), 'samples': list(samples), 'quickStride': rec.quickStride()},
         'tag': tag, 'partons': partons, 'coupling': {}}
    rec.setColumns(COLUMNS + mi.COLUMNS)
    tot = counts(samples, partons)
    R['counts'] = [{'sign': sgn, 'flavour': flav, 'bin': i, 'side': side, 'all': n, 'selected': s}
                   for (sgn, flav, i, side), (n, s) in tot.items()]
    if not tag:
        for sgn, ch in ((1, 'plus'), (-1, 'minus')):
            R['coupling'][ch] = coupling(samples, ch)
    return R


def report(R):
    """The table and macros from the result of compute()."""
    tag = R['tag']
    numbers, rows = {}, []
    # numpy integers, as counts() returns them (an empty bin gives nan, not an error)
    tot = {(c['sign'], c['flavour'], c['bin'], c['side']): tuple(np.array([c['all'], c['selected']]))
           for c in R['counts']}
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        for flav in FLAV:
            cells, pulls = [], []
            for i in range(len(EDGES) - 1):
                nF, sF = tot[(sgn, flav, i, 'F')]
                nB, sB = tot[(sgn, flav, i, 'B')]
                eF, eB = sF / nF, sB / nB
                err = np.hypot(np.sqrt(eF * (1 - eF) / nF), np.sqrt(eB * (1 - eB) / nB))
                cells.append('$%.1f$ / $%.1f$ ($%+.1f$)' % (100 * eF, 100 * eB, (eF - eB) / err))
                pulls.append((eF - eB) / err)
            rows.append('%s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if flav == 'ud' else '', flav, ' & '.join(cells)))
            numbers['dresp%s%sMaxPull' % (flav.capitalize(), ch)] = '%.1f' % pulls[int(np.argmax(np.abs(pulls)))]
        if tag:
            continue
        c = R['coupling'][ch]
        numbers['drespCorr' + ch] = '%.2f' % c['corr']
        numbers['drespSigFree' + ch] = '%.4f' % c['sigFree']
        numbers['drespSigFixed' + ch] = '%.4f' % c['sigFixed']
        numbers['drespSlope' + ch] = '%+.3f' % c['slope']
        numbers['drespSlopeMeas' + ch] = '%+.3f' % c['slopeMeas']
    if tag:
        numbers = {'dresp' + tag + k[5:]: v for k, v in numbers.items()}
    with open('deltaresp_table%s.tex' % ('_' + tag if tag else ''), 'w') as f:
        f.write('%% Generated by make_deltaresponse.py; do not edit.\n\\begin{tabular}{ll' + 'c' * (len(EDGES) - 1) +
                '}\n\\toprule\n')
        f.write('$W$ & decay & %s \\\\\n\\midrule\n' % ' & '.join(
            '$%.1f<|\\cos\\theta|\\leq%.1f$' % (lo, hi) for lo, hi in zip(EDGES[:-1], EDGES[1:])))
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_deltaresp%s.tex' % ('_' + tag if tag else ''), numbers, __file__)


def main():
    args = sys.argv[1:]
    analysis = args[:1] == ['--compute']
    if analysis:
        args = args[1:]
    tag = ''
    partons = None
    given = args[:1] in (['--tag'], ['--partons'])
    if args[:1] == ['--tag']:
        tag, args = args[1], args[2:]
    if args[:1] == ['--partons']:              # the hard-process selection core, with ('b') or without ('noB') the b
        partons, args = args[1], args[2:]
        tag = 'Partons' + {'b': '', 'noB': 'NoB', 'containment': 'Cont'}[partons]
    if analysis:
        print('wrote ' + anResults.writeResult(resultName(tag), compute(args or rec.NOMINAL_4M, tag, partons)))
        return
    if args:
        raise SystemExit('samples select the analysis step (--compute): the report step reads results only')
    found = 0
    for name in [resultName(tag)] if given else [resultName(t) for t in REPORTED]:
        where = anResults.location('result_%s.json' % name)
        try:
            R = anResults.readResult(name)
        except OSError as e:
            if given or (not isinstance(e, FileNotFoundError) and '[3011]' not in str(e)):   # 3011: no such file
                raise
            print('no %s: its outputs not written' % where)
            continue
        print('read %s: %s' % (where, R['meta']))
        report(R)
        found += 1
    if not found:
        raise SystemExit('no result of make_deltaresponse.py found')


if __name__ == '__main__':
    main()
