"""Reliability criterion of the flow-correction weight (planning/shower_production/pilot_lhe.md, "Method card ... the
flow-correction weight of qq~ events"): on files of the LHE pass, the written singlet flow of the qq~ events against
the generator's rule p_gen (colourFlow.generatedProbability), the weighted flow against p_true, the unit mean of the
weight, with the planted defects (colour factors swapped, the relation 2p/(9 - 7p), the weight on gg events evaluated
as u u~, the weight joined to the neighbouring event).

Environment: LCG_109 view (events, m2: the standalones' modules are built for it); dev env or LCG view (criterion).
Usage:
    python3 colourFlowCheck.py events <set dir> <lhe.gz>...       per l+jets event: qq or gg, written singlet, XWGTUP,
        m_tt, cos theta* (top in the tt rest frame against the incoming quark), quark flavour, LHE id; standalone
        inputs for the qq events and, as u u~, for the gg events -> <set dir>/events.npz
    python3 colourFlowCheck.py m2 <set dir> <standalone dir> <param card> <name> [--gg]
        |M|^2 of one standalone (the card used as it is) -> <set dir>/m2_<name>.npz (gg_m2_<name>.npz with --gg)
    python3 colourFlowCheck.py criterion <out.json> <set dir>... [--counting NAME...] [--tests N]
        the criterion per set (standalones full, g, a, z, ew; gg ones optional): closure, (c) with the planted
        defects and their power at the Bonferroni threshold 0.01/N, (a), (b), the shifted-join defect, the gg defect,
        the N_eff loss and the largest weight
"""
import argparse
import gzip
import json
import os
import sys
import time

import numpy as np

import colourFlow

NAMES = ('full', 'g', 'a', 'z', 'ew')


def boost(p, b):
    b2 = b @ b
    g = 1 / np.sqrt(1 - b2)
    bp = b @ p[1:]
    return np.concatenate([[g * (p[0] - bp)], p[1:] + ((g - 1) * bp / b2 - g * p[0]) * b])


def events(out, paths):
    import smeftStandalone
    cols = {k: [] for k in ('qq', 'singlet', 'w', 'mtt', 'cos', 'flav', 'lheEvent')}
    std = {'': ([], [], []), 'gg_': ([], [], [])}
    four = lambda r: np.array([float(r[9])] + [float(x) for x in r[6:9]])  # E px py pz
    for path in paths:
        blk = None
        for line in (gzip.open if path.endswith('.gz') else open)(path, 'rt'):
            if line.startswith('<event') and not line.startswith('<event num'):
                blk = []
                continue
            if line.startswith('</event>'):
                head = blk[0].split()
                rows = [x.split() for x in blk[1:1 + int(head[0])]]
                fin = sorted(abs(int(r[0])) for r in rows if r[1] == '1')
                if sum(f in (11, 13) for f in fin) == 1 and len(fin) == 6:
                    inc = [int(r[0]) for r in rows if r[1] == '-1']
                    qq = inc[0] != 21
                    lid = [int(x.split()[2]) for x in blk if x.startswith('#lheid')]
                    t, tb = four(next(r for r in rows if r[0] == '6')), four(next(r for r in rows if r[0] == '-6'))
                    tt = t + tb
                    ts = boost(t, tt[1:] / tt[0])
                    qrow = next(r for r in rows if r[1] == '-1' and int(r[0]) > 0) if qq else rows[0]
                    cols['mtt'].append(np.sqrt(tt[0] ** 2 - tt[1:] @ tt[1:]))
                    cols['cos'].append(np.sign(float(qrow[8])) * ts[3] / np.sqrt(ts[1:] @ ts[1:]))
                    cols['qq'].append(qq)
                    cols['singlet'].append(qq and colourFlow.flowOf([x + '\n' for x in blk]) == 'S')
                    cols['w'].append(float(head[2]))
                    cols['flav'].append(abs(inc[0]) if qq else 21)
                    cols['lheEvent'].append(lid[0] if lid else -1)
                    pd, Pm = smeftStandalone.processOrder(rows)
                    if not qq:
                        pd = [2, -2] + list(pd[2:])     # the planted defect: gg evaluated as u u~
                    for lst, v in zip(std['' if qq else 'gg_'], (pd, Pm, float(head[5]))):
                        lst.append(v)
                blk = None
                continue
            if blk is not None:
                blk.append(line.rstrip('\n'))
    res = {k: np.array(v) for k, v in cols.items()}
    for pre, (pd, Pm, aq) in std.items():
        res.update({pre + 'pdgs': np.array(pd), pre + 'P': np.array(Pm), pre + 'alphas': np.array(aq)})
    np.savez(out, **res)
    print('%d events, %d qq, %d written singlet' % (len(res['w']), res['qq'].sum(), res['singlet'].sum()))


def m2(setdir, standalone, card, name, gg):
    pre = 'gg_' if gg else ''
    d = np.load(os.path.join(setdir, 'events.npz'))
    here, card = os.getcwd(), os.path.abspath(card)
    os.chdir(os.path.join(standalone, 'Cards'))
    sys.path.insert(0, os.path.join(standalone, 'SubProcesses'))
    import allmatrix2py as M
    M.initialise(card)
    t0 = time.process_time()
    v = np.array([M.smatrixhel(list(p), -1, np.asarray(P), a, 0.0, -1)
                  for p, P, a in zip(d[pre + 'pdgs'], d[pre + 'P'], d[pre + 'alphas'])])
    dt = time.process_time() - t0
    os.chdir(here)
    np.savez(os.path.join(setdir, '%sm2_%s.npz' % (pre, name)), m2=v)
    print('%s %s: %d events, %.3g s per event' % (setdir, name, len(v), dt / max(len(v), 1)))


def merge(b, mu, nmin=10):
    """Neighbouring bins (label order) merged until each expects >= nmin singlet events; a short tail joins the last."""
    groups, cur, acc, last = {}, [], 0.0, None
    for lab in np.unique(b):
        cur.append(lab)
        acc += mu[b == lab].sum()
        if acc >= nmin:
            groups.update({c: cur[0] for c in cur})
            last, cur, acc = cur[0], [], 0.0
    groups.update({c: last if last is not None else cur[0] for c in cur})
    return np.array([groups[x] for x in b])


def chi2test(b, n, mu, var, threshold):
    from scipy.stats import chi2
    terms = [(n[b == l].sum() - mu[b == l].sum()) ** 2 / var[b == l].sum() for l in np.unique(b)]
    c, k = float(sum(terms)), len(terms)
    p = float(chi2.sf(c, k))
    return {'chi2': c, 'ndf': k, 'prob': p, 'pass': p > threshold}


def power(b, w, truth, alt, threshold):
    """Probability that the alternative `alt` is rejected at `threshold` if `truth` is the rule (non-central chi2)."""
    from scipy.stats import chi2, ncx2
    labs = np.unique(b)
    lam = sum((w[b == l] @ (truth[b == l] - alt[b == l])) ** 2 / (w[b == l] ** 2 @ (alt[b == l] * (1 - alt[b == l])))
              for l in labs)
    crit = chi2.isf(threshold, len(labs))
    return float(ncx2.sf(crit, len(labs), lam)), float(lam)


def criterion(setdir, threshold):
    ev = np.load(os.path.join(setdir, 'events.npz'))
    m = {k: np.load(os.path.join(setdir, 'm2_%s.npz' % k))['m2'] for k in NAMES}
    qq = ev['qq'].astype(bool)
    w, s = ev['w'][qq], ev['singlet'][qq].astype(float)
    pt = 1 - m['g'] / m['full']
    pg = colourFlow.generatedProbability(m['a'], m['z'], m['g'])
    defects = {'swapped': colourFlow.generatedProbability(m['a'] * 9 / 2, m['z'] * 9 / 2, m['g'] * 2 / 9),
               'relation': 2 * pt / (9 - 7 * pt)}
    wf = colourFlow.flowWeightOf(s, pt, pg)
    neff = lambda x: x.sum() ** 2 / (x * x).sum()
    res = {'events': int(len(ev['w'])), 'qq': int(qq.sum()), 'written_singlet': int(s.sum()),
           'closure_max_abs': float(np.abs((m['g'] + m['ew']) / m['full'] - 1).max()),
           'share_written': float(w @ s / w.sum()), 'share_written_err': float(np.sqrt(w ** 2 @ (pg * (1 - pg))) / w.sum()),
           'share_p_gen': float(w @ pg / w.sum()), 'share_p_true': float(w @ pt / w.sum()),
           'w_max': float(wf.max()), 'neff_loss_qq': float(1 - neff(w * wf) / neff(w)),
           'neff_loss_all': float(1 - neff(np.r_[ev['w'][~qq], w * wf]) / neff(ev['w'])), 'tests': {}}
    res['closure_pass'] = res['closure_max_abs'] < 1e-6
    bins = {'p_true': np.digitize(pt, np.quantile(pt, np.linspace(0, 1, 11)[1:-1])),
            'mtt': np.digitize(ev['mtt'][qq], np.quantile(ev['mtt'][qq], np.linspace(0, 1, 6)[1:-1])),
            'cos': np.digitize(ev['cos'][qq], np.linspace(-1, 1, 6)[1:-1]), 'flavour': ev['flav'][qq]}
    vw = pt ** 2 / pg + (1 - pt) ** 2 / (1 - pg) - 1
    for name, b in bins.items():
        b = merge(b, pg)
        t = {'c': chi2test(b, w * s, w * pg, w ** 2 * pg * (1 - pg), threshold)}
        for dn, d in defects.items():
            t['c_' + dn] = chi2test(b, w * s, w * d, w ** 2 * d * (1 - d), threshold)
            t['c_' + dn]['power'], t['c_' + dn]['noncentrality'] = power(b, w, pg, d, threshold)
        t['a'] = chi2test(b, w * wf * s, w * pt, w ** 2 * pt * (pt / pg - pt), threshold)
        t['b'] = chi2test(b, w * wf, w, w ** 2 * vw, threshold)
        t['a_shifted_join'] = chi2test(b, w * np.roll(wf, 1) * s, w * pt, w ** 2 * pt * (pt / pg - pt), threshold)
        res['tests'][name] = t
    if all(os.path.exists(os.path.join(setdir, 'gg_m2_%s.npz' % k)) for k in ('full', 'g', 'a', 'z')) and (~qq).any():
        g = {k: np.load(os.path.join(setdir, 'gg_m2_%s.npz' % k))['m2'] for k in ('full', 'g', 'a', 'z')}
        wgg = colourFlow.flowWeightOf(False, 1 - g['g'] / g['full'], colourFlow.generatedProbability(g['a'], g['z'],
                                                                                                    g['g']))
        res['gg_defect_max_abs_mean_minus_1'] = float(abs(ev['w'][~qq] @ wgg / ev['w'][~qq].sum() - 1))
        res['gg_correct_weight'] = 1.0       # flowWeightOf(False, 0, 0)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('events', 'm2', 'criterion'))
    ap.add_argument('args', nargs='+')
    ap.add_argument('--gg', action='store_true')
    ap.add_argument('--counting', nargs='*', default=[])
    ap.add_argument('--tests', type=int, default=16)
    a = ap.parse_args()
    if a.mode == 'events':
        os.makedirs(a.args[0], exist_ok=True)
        events(os.path.join(a.args[0], 'events.npz'), a.args[1:])
    elif a.mode == 'm2':
        m2(*a.args[:4], a.gg)
    else:
        threshold = 0.01 / a.tests
        out = {'threshold': threshold, 'sets': {}}
        for d in a.args[1:]:
            r = criterion(d, threshold)
            name = os.path.basename(os.path.normpath(d))
            r['counting'] = name in a.counting
            if r['counting']:
                r['power_ok'] = r['tests']['p_true']['c_relation']['power'] >= 0.9
            out['sets'][name] = r
        cs = [r for r in out['sets'].values() if r['counting']]
        out['implementation_ok'] = all(r['closure_pass'] for r in out['sets'].values())
        out['c_pass'] = all(t['c']['pass'] for r in cs for t in r['tests'].values())
        out['defects_fail'] = all(not t['c_relation']['pass'] and not t['c_swapped']['pass']
                                  for r in cs for t in [r['tests']['p_true']])
        out['ab_pass'] = all(t['a']['pass'] and t['b']['pass'] for r in out['sets'].values()
                             for t in r['tests'].values())
        json.dump(out, open(a.args[0], 'w'), indent=1)
        for n, r in out['sets'].items():
            print('%-10s %s qq %6d singlet %4d written %.5f +- %.5f p_gen %.5f p_true %.5f w_max %.2f '
                  'Neff loss qq %.4f all %.4f' % (n, 'count' if r['counting'] else 'info ', r['qq'],
                                                   r['written_singlet'], r['share_written'], r['share_written_err'],
                                                   r['share_p_gen'], r['share_p_true'], r['w_max'], r['neff_loss_qq'],
                                                   r['neff_loss_all']))
            for b, t in r['tests'].items():
                print('    %-8s c %.3g  relation %.2g (power %.2f)  swapped %.2g  a %.3g  b %.3g  shifted %.2g' % (
                    b, t['c']['prob'], t['c_relation']['prob'], t['c_relation']['power'], t['c_swapped']['prob'],
                    t['a']['prob'], t['b']['prob'], t['a_shifted_join']['prob']))
            if 'gg_defect_max_abs_mean_minus_1' in r:
                print('    gg defect: |mean w - 1| = %.3g on gg events (correct: 0)' % r['gg_defect_max_abs_mean_minus_1'])
        print({k: out[k] for k in ('threshold', 'implementation_ok', 'c_pass', 'defects_fail', 'ab_pass')})


if __name__ == '__main__':
    main()
