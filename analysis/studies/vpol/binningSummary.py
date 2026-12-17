"""Summary of WP3 E (planning/wp3.md, E): the binned reads of the resolved (resolvedRead.py --bins) and boosted
(pairBenchmark.py --bins) tier 1, their known-answer checks (binningCheck.py), the information per bin
(informationRead.py --bins) and the topology cross-check (pairBenchmark.py on t1rP0 against t1P0), into one result.

Environment: mambaforge dev (reads only the sample metas). Usage:
    python3 binningSummary.py --resolved R.json ... --boosted B.json ... --boosted-sample t1P0 --checks C.json ...
        --info I.json ... --cross T1R.json T1.json --control-resolved t1rP1 --control-boosted t1P1 --name wp3_binning
--checks: binningCheck outputs named <read name>.check.json (the read's file name with .json replaced).
Output: result_<name>.json through anResults.writeResult (VPOL_RESULTS, default the working directory): per topology,
bin variable, bin and set the sigma per 100 fb^-1, the yield, R = sigma_b sqrt(Y_b / Y_all) / sigma_all (1 for the
1/sqrt(N) scaling at fixed information per event), the paired shift sigma of the control at the MC luminosity and
f = that sigma / (sigma_100 sqrt(100 fb^-1 / L_MC)), every shift with its sigma; the control's pull statistics and
the plants' (pairBenchmark.pullControl, plantControl); the known-answer differences; eps per bin; the cross-check
pulls (unpaired). Tables on stdout.
"""
import argparse
import json
import os
import sys

import numpy as np

import pairBenchmark as pb
import records as rec
import resolvedSummary

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'notes', 'Vpol_tt_semi_AN', 'scripts'))
TRUTH = 'truth set: hard-process harmonics'
PARS = ('rho_00', 'Re_rho_pm', 'Re_D')


def lumiMC(sample, stride):
    """Luminosity (fb^-1) of the simulated sample read with the subsample stride."""
    m = rec.meta(sample)
    return m['nEvents'] / stride / m['sigma_pb'] / 1e3


def table(res, binsOf, yieldOf, control, lumi):
    """{bin: {set: row}} of one binned read (res merged over its runs); the whole range is the last bin."""
    bins = binsOf(res)
    whole = bins[-1]
    out = {}
    for b in bins:
        out[b] = {}
        for key, r in res.items():
            if key.startswith('_') or not key.startswith(b + ' | ') or 'sigma' not in r:
                continue
            s = key.split(' | ', 1)[1]
            ref = res[whole + ' | ' + s]
            y, yAll = yieldOf(res, b, key), yieldOf(res, whole, whole + ' | ' + s)
            row = {'sigma': r['sigma'], 'yieldPer100fb': y,
                   'R': {p: r['sigma'][p] * np.sqrt(y / yAll) / ref['sigma'][p] for p in r['sigma']},
                   'shift': {v: {p: [r['shift'][v][p], r['shiftSigma'][v][p]] for p in r['shift'][v]}
                             for v in r['shift']}}
            if control in r['shift']:
                row['controlShiftSigma'] = r['shiftSigma'][control]
                row['f'] = {p: r['shiftSigma'][control][p] / (r['sigma'][p] * np.sqrt(100 / lumi)) for p in r['sigma']}
            out[b][s] = row
    return out


def pulls(res, control):
    est = {k: r for k, r in res.items() if not k.startswith('_') and not r.get('truth')}
    out = {'control': pb.pullControl(est, control)}
    for v in sorted({v for r in est.values() for v in r['shift'] if '@' in v}):
        base = v.split('@')[0]
        par = 'rho_00' if 'rho_00' in v else v.split('@')[1].split(':')[0]
        delta = float(v.split(':')[1]) if ':' in v else float(v.split(par)[1])
        out['plant ' + v] = pb.plantControl(est, v, base, par, delta)
    return out


def resolvedBins(res):
    return list(res['_bins'])


def boostedBins(res):
    return [k.split(' | ')[0] for k in res if k.endswith(' | ' + TRUTH)]


def show(name, tab):
    print('\n== %s' % name)
    for b, sets in tab.items():
        for s, row in sets.items():
            if s.startswith('truth:') or s == 'T_hp':
                continue
            sh = '  '.join('%s %+.4f+-%.4f' % (v.split('@')[0][-3:] if '@' not in v else 'plant', x['rho_00'][0],
                                                 x['rho_00'][1]) for v, x in row['shift'].items())
            print('%-22s %-40.40s Y %9.0f  sigma %s  R %s  f %s | %s' % (
                b, s, row['yieldPer100fb'], ' '.join('%.4f' % row['sigma'][p] for p in PARS if p in row['sigma']),
                ' '.join('%.2f' % row['R'][p] for p in PARS if p in row['R']),
                ' '.join('%.2f' % row['f'][p] for p in PARS if p in row.get('f', {})), sh))


def crossCheck(fr, fb, variations, sets):
    """Unpaired comparison of the boosted read on the resolved sample (fr) with that on the boosted sample (fb):
    sigma per 100 fb^-1 and yields, and the pulls of the shifts (sigma in quadrature)."""
    a, b = (json.load(open(f)) for f in (fr, fb))
    out, pl = {}, []
    for s in sets:
        ka = s if s in a else next(k for k in a if k.endswith(' | ' + s) and k.split(' | ')[0].endswith('200-450'))
        kb = s if s in b else next(k for k in b if k.endswith(' | ' + s) and k.split(' | ')[0].endswith('200-450'))
        ra, rb = a[ka], b[kb]
        o = {'sigmaRatio': {p: ra['sigma'][p] / rb['sigma'][p] for p in ra['sigma']},
             'yieldRatio': ra['yieldPer100fb'] / rb['yieldPer100fb'] if 'yieldPer100fb' in ra else None, 'shifts': {}}
        for va, vb in variations:
            if va not in ra['shift'] or vb not in rb['shift']:
                continue
            o['shifts'][vb] = {}
            for p in ra['shift'][va]:
                d = ra['shift'][va][p] - rb['shift'][vb][p]
                e = np.hypot(ra['shiftSigma'][va][p], rb['shiftSigma'][vb][p])
                o['shifts'][vb][p] = [ra['shift'][va][p], ra['shiftSigma'][va][p], rb['shift'][vb][p],
                                      rb['shiftSigma'][vb][p], d / e]
                if p in PARS and not s.startswith('truth'):
                    pl.append(d / e)
        out[s] = o
    pl = np.array(pl)
    return {'sets': out, 'pulls': {'n': len(pl), 'rms': float(np.sqrt(np.mean(pl ** 2))) if len(pl) else None,
                                   'maxAbs': float(np.abs(pl).max()) if len(pl) else None}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--resolved', nargs='*', default=[])
    ap.add_argument('--boosted', nargs='*', default=[])
    ap.add_argument('--boosted-sample', default='t1P0')
    ap.add_argument('--checks', nargs='*', default=[])
    ap.add_argument('--info', nargs='*', default=[])
    ap.add_argument('--cross', nargs=2)
    ap.add_argument('--control-resolved', default='t1rP1')
    ap.add_argument('--control-boosted', default='t1P1')
    ap.add_argument('--name')
    a = ap.parse_args()
    R = {'resolved': {}, 'boosted': {}, 'knownAnswer': {}, 'epsilon': {}}
    samples, stride, inputs = set(), None, []
    groups = {}
    for fn in a.resolved:
        var = json.load(open(fn))['_inputs']['bins'][0]
        groups.setdefault(var, []).append(fn)
    for var, fns in groups.items():
        res, ins = resolvedSummary.merge(fns)
        stride = ins[0]['quickStride']
        samples |= {i['nominal'] for i in ins} | {v for i in ins for v in i['variations'] + i['controls']}
        inputs += ins
        lumi = lumiMC(ins[0]['nominal'], stride)
        tab = table(res, resolvedBins, lambda r, b, k: r['_bins'][b]['yieldPer100fb'], a.control_resolved, lumi)
        R['resolved'][var] = {'bins': res['_bins'], 'rows': tab, 'lumiMC': lumi, 'events': res['_events'],
                              'pulls': pulls(res, a.control_resolved)}
        show('resolved ' + var, tab)
    groups = {}
    for fn in a.boosted:
        var = next(k for k in json.load(open(fn)) if k.endswith(' | ' + TRUTH)).split(' ')[0]
        groups.setdefault(var, []).append(fn)
    for var, fns in groups.items():
        res = pb.combine(fns)
        inputs += [{'file': f} for f in fns]
        samples |= {a.boosted_sample} | {v for v in res['_events'] if '@' not in v}
        stride = stride or rec.quickStride()
        lumi = lumiMC(a.boosted_sample, stride)
        tab = table(res, boostedBins, lambda r, b, k: r[k]['yieldPer100fb'], a.control_boosted, lumi)
        R['boosted'][var] = {'rGen': {b: res[b + ' | ' + TRUTH]['rGen'] for b in boostedBins(res)}, 'rows': tab,
                             'lumiMC': lumi, 'events': res['_events'], 'pulls': pulls(res, a.control_boosted)}
        show('boosted ' + var, tab)
    for fn in a.checks:
        c = json.load(open(fn))
        R['knownAnswer'][os.path.basename(fn).replace('.check.json', '')] = {
            v: {'maxAbsRebuiltMinusInclusive': max(abs(x) for x in o['rebuiltMinusInclusive'].values()),
                'inclusiveMinusEventShare': o['inclusiveMinusEventShare'], 'inclusiveSigma': o['inclusiveSigma'],
                'sharesNominal': o['sharesNominal'], 'sharesVariation': o['sharesVariation']} for v, o in c.items()}
    print('\n== known answer: largest |rebuilt - inclusive| per read and variation; (inclusive - event share) / sigma '
          'for rho_00')
    for k, o in R['knownAnswer'].items():
        print('%-14s %s' % (k, '  '.join('%s %.1e %+.2f' % (v, x['maxAbsRebuiltMinusInclusive'],
                                                             x['inclusiveMinusEventShare']['rho_00'] /
                                                             x['inclusiveSigma']['rho_00']) for v, x in o.items())))
    for fn in a.info:
        r = json.load(open(fn))
        R['epsilon'][os.path.basename(fn)] = {b: {s: v['eps'] for s, v in e['sets'].items()} for b, e in r.items()
                                              if not b.startswith('_')}
    if a.cross:
        sets = ['one-point, jet axis (nominal)', 'declustering, pair frame', 'E2C n=1 all: spectrum + alignment', TRUTH]
        R['crossCheck'] = crossCheck(*a.cross, [('t1r' + v, 't1' + v) for v in ('P1', 'H0', 'H1', 'P5', 'P6')], sets)
        print('\n== cross-check t1rP0 against t1P0 (boosted, 200-450 GeV): pulls of the shifts %s' %
              R['crossCheck']['pulls'])
        for s, o in R['crossCheck']['sets'].items():
            print('%-40s sigma ratio %s yield ratio %s' % (s, ' '.join('%.3f' % o['sigmaRatio'][p] for p in PARS if p in o['sigmaRatio']),
                                                           o['yieldRatio']))
    R['meta'] = {'script': os.path.basename(__file__), 'samples': sorted(samples), 'quickStride': stride,
                 'inputs': inputs + [{'file': f} for f in a.checks + a.info + list(a.cross or [])]}
    if a.name:
        import anResults
        print(anResults.writeResult(a.name, R))


if __name__ == '__main__':
    main()
