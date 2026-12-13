"""CP-odd linear null test of the vibegraph SMEFT weights: slopes at c = 0 of the single-W parameters (the eight
estimators joint.dualFunctions of the W+ and of the W-) under a CP-odd coefficient c, per initial state (gg, qq) and
frame (ttspin.frameTriads 'top', 'lab'), with the chi2 of the slopes and their per-event covariance.

At tree level the linear weight is odd under CP and under naive T (all three-momenta reversed) event by event. Hence:
- 'T' null (frames '<frame>_T', slopes of (f + f_T)/2, the 10 T-even parameters): zero for gg and qq, each W charge,
  in any T-covariant frame (top, lab, tt; test_ttspin.test_images) and under any T-invariant selection.
- 'CP' null (frames '<frame>_CP', slopes of (f + f_CP)/2, 8 combinations of the W+ and W- parameters): zero for gg
  under a CP-symmetric selection; not a null for qq from pp (the quark carries the larger momentum fraction).
- The plain slopes of the 6 T-odd parameters (Im) need not vanish: a filter on the hadronic W turns the CP-odd tt
  spin correlation into a normal polarisation of the leptonic top, so the plain 16-parameter rows are a null only
  without any selection.

The slope is mean((a - <a>)(f - <f>)) of the per-event linear weight coefficient a and estimator f, and its covariance
the variance of that product over the events. Two definitions of a: 'odd', (r(+1) - r(-1))/2 of the stored ratios
(also a null quantity: the odd part in c of a CP-even mean), and 'poly', the c^1 coefficient of the polynomial
through all stored values (bvana.eftweights.polynomial; needs the six values of gen/vg_cards.VALUES for ctWIm).

The stopping rule of the production (pilot_lhe.md, "Stopping rule"): the 12 rows (T null of C_tGIm, C_tWIm in gg
and qq, CP null in gg, frames top and lab), their T and CP totals with thresholds calibrated by Gaussian toys from the
joint covariance of all rows' slopes (the rows share events), and the SM symmetry tests (unweighted means of
(f - f_T)/2 per initial state, frame and lepton charge, of (f - f_CP)/2 in gg); and its item 6, two samples of the
same physics compared in their non-null slopes and means (crossSample).

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Usage:
    python3 cpoddNull.py <sums.npz> <record.npz> [...]     moment sums per record (one record = one sample)
    python3 cpoddNull.py --report <sums.npz> [--group NAME=REGEX ...] [--coefficients ctWIm,ctGIm]
    python3 cpoddNull.py --events <events.npz> <record.npz> [...]     per-event a and estimators on the event and its
        T and CP images (one sample)
    python3 cpoddNull.py --cross <A.npz> <B.npz> [cross.json] [--ptmin GEV]     rule item 6: two samples of the same
        physics (boosted and resolved) with the W filter applied offline (crossSample); A and B are per-event arrays
        or the vectors of --cross-vectors. The json adds, as information outside the rule, the CP-odd parts of
        cpOddParts compared the same way.
    python3 cpoddNull.py --cross-vectors <events.npz> <vectors.npz> [--ptmin GEV]     one sample's vectors of item 6
        and its CP-odd parts (crossVectors, cpOddParts): small, for samples whose per-event arrays stay on a worker
    python3 cpoddNull.py --rule <events.npz> [rule.json] [--scale S] [--toys N]     the rule on the sample:
        calibrated thresholds, the statistics and the verdict, the false-alarm rates, and the 90% detectable slope of
        one T-even parameter per row at S times the sample's events
Input: lheTruth.py records with the 'rw_<c>_p1', 'rw_<c>_m1' ratios, weighted by the event weight 'weight' (unequal in
the collapsed files of the LHE pass). Output of the first form:
'<sample>|<c>|<def>|<frame>|<initial>|<moment>' sums; the report prints the slopes, their pulls, the chi2 per
coefficient and initial state, the per-sample scatter against the per-event error, and the totals.
"""
import argparse
import os
import re

import numpy as np
from scipy.stats import chi2 as chi2dist

from bvana import eftweights, joint, ttspin

import wwState

import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen'))
import vg_cards  # noqa: E402

FRAMES = ('top', 'lab')
# parameters per kind of row: all 16, the T-even ones (rho00, Re rho+-, Re D, Delta, Re S of each W), the 8 CP sums
COMPONENTS = {'': np.arange(16), 'T': np.array([0, 1, 3, 5, 6, 8, 9, 11, 13, 14]), 'CP': np.arange(8)}
COEFFICIENTS = ('ctWIm', 'ctGIm', 'cHtbIm', 'cbWIm')
MOMENTS = ('n', 'a', 'a2', 'f', 'af', 'a2f', 'ff', 'aff', 'a2ff')
W2_MOMENTS = tuple('w2_' + k for k in MOMENTS)
TODD = np.array([2, 4, 7, 10, 12, 15])       # Im rho+-, Im D, Im S of each W
# false-alarm rate of each total; p threshold of a row, of an SM test, of a cross-sample vector
RULE = {'total': 0.01, 'row': 0.001, 'sm': 0.001, 'cross': 0.001}


def linearCoefficients(d, c, sl):
    """{definition: a (n,)} of coefficient c for the records d in the slice sl."""
    out = {'odd': 0.5 * (d['rw_%s_p1' % c][sl] - d['rw_%s_m1' % c][sl])}
    vals = vg_cards.VALUES[:2 * vg_cards.DEGREE[c]]
    if all('rw_%s_%s' % (c, vg_cards.tag(v)) in d.files for v in vals) and len(vals) > 2:
        r = np.stack([d['rw_%s_%s' % (c, vg_cards.tag(v))][sl] for v in vals], axis=1)
        out['poly'] = eftweights.polynomial(vals, r)[:, 1]
    return out


def moments(a, f, w=None):
    """Sums over events of the products of a (n,) and f (K, n) that slopeCov() needs, weighted by w (default 1), and
    under the 'w2_' keys the same sums weighted by w^2 (for the error of a weighted mean)."""
    w = np.ones(len(a)) if w is None else np.asarray(w, dtype=float)
    a2 = a * a
    out = {}
    for pre, u in (('', w), ('w2_', w * w)):
        out.update({pre + 'n': u.sum(), pre + 'a': u @ a, pre + 'a2': u @ a2, pre + 'f': f @ u, pre + 'af': f @ (u * a),
                    pre + 'a2f': f @ (u * a2), pre + 'ff': (f * u) @ f.T, pre + 'aff': (f * (u * a)) @ f.T,
                    pre + 'a2ff': (f * (u * a2)) @ f.T})
    return out


def slopeCov(m):
    """(slope (K,), covariance (K, K)) from the summed moments m; with the 'w2_' sums the covariance is that of a
    weighted mean, sum w^2 (z - s)(z - s)^T / (sum w)^2 with z = (a - <a>)(f - <f>)."""
    n = m['n']
    E = {k: m[k] / n for k in MOMENTS if k != 'n'}
    ab, fb = E['a'], E['f']
    s = E['af'] - ab * fb
    G = {k: m['w2_' + k] for k in MOMENTS} if 'w2_n' in m else {k: m[k] for k in MOMENTS}
    gf = G['a2f'] - 2 * ab * G['af'] + ab ** 2 * G['f']
    szz = (G['a2ff'] - 2 * ab * G['aff'] + ab ** 2 * G['ff'] - np.outer(gf, fb) - np.outer(fb, gf) +
           (G['a2'] - 2 * ab * G['a'] + ab ** 2 * G['n']) * np.outer(fb, fb))
    sz = G['af'] - ab * G['f'] - fb * G['a'] + ab * fb * G['n']
    return s, (szz - np.outer(s, sz) - np.outer(sz, s) + G['n'] * np.outer(s, s)) / n ** 2


def sampleSums(fn):
    d = np.load(fn)
    n = len(d['weight'])
    name = os.path.basename(fn).replace('_lhe.npz', '').replace('.npz', '')
    acc = {}
    for lo in range(0, n, wwState.CHUNK):
        sl = slice(lo, min(lo + wwState.CHUNK, n))
        top, antitop, Wp, Wm, fp, fm, gg, _ = wwState.events(d, sl)
        vecs = {'': (top, antitop, Wp, Wm, fp, fm), **ttspin.images(top, antitop, Wp, Wm, fp, fm)}
        kins = {k: ttspin.kinematics(*v) for k, v in vecs.items()}
        coeff = {c: linearCoefficients(d, c, sl) for c in COEFFICIENTS if 'rw_%s_p1' % c in d.files}
        w = d['weight'][sl].astype(float) if 'weight' in d.files else None
        for fr0, kind in [(f, k) for f in FRAMES for k in COMPONENTS]:
            est = {}
            for k in {'', kind}:
                tr = ttspin.frameTriads(kins[k], fr0)
                est[k] = np.concatenate([joint.dualFunctions(*ttspin.angles(kins[k][s]['f'], tr[i]), 1.0)[1:]
                                         for s, i in (('p', 0), ('m', 1))])
            f = est[''] if not kind else (est[''] + est[kind]) / 2
            fr = fr0 + ('_' + kind if kind else '')
            for ini, mask in (('gg', gg), ('qq', ~gg)):
                for c, defs in coeff.items():
                    for dn, a in defs.items():
                        m = moments(a[mask], f[:, mask], None if w is None else w[mask])
                        for k, x in m.items():
                            key = '%s|%s|%s|%s|%s|%s' % (name, c, dn, fr, ini, k)
                            acc[key] = acc.get(key, 0) + x
    return {k: np.asarray(v) for k, v in acc.items()}


def report(sums, groups, coefficients):
    keys = [k.split('|') for k in sums.files]
    samples = sorted({k[0] for k in keys}, key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)])
    combos = sorted({tuple(k[1:5]) for k in keys})
    for gname, rx in [('all', '.')] + groups:
        sel = [s for s in samples if re.search(rx, s)]
        if not sel:
            continue
        print('\n===== %s: %d samples (%s .. %s)' % (gname, len(sel), sel[0], sel[-1]))
        tot = {}
        for c, dn, fr, ini in combos:
            if coefficients and c not in coefficients:
                continue
            g = lambda s, k: sums['%s|%s|%s|%s|%s|%s' % (s, c, dn, fr, ini, k)]
            if not all('%s|%s|%s|%s|%s|n' % (s, c, dn, fr, ini) in sums.files for s in sel):
                continue
            keys = MOMENTS + (W2_MOMENTS if all('%s|%s|%s|%s|%s|w2_n' % (s, c, dn, fr, ini) in sums.files
                                                for s in sel) else ())
            kind = fr.split('_')[1] if '_' in fr else ''
            if kind == 'CP' and ini == 'qq':
                continue
            idx = COMPONENTS[kind]
            m = {k: sum(g(s, k) for s in sel) for k in keys}
            if m['n'] < 100:
                continue
            s_, C = slopeCov(m)
            s_, C = s_[idx], C[np.ix_(idx, idx)]
            if not np.all(np.diag(C) > 0):
                print('%-7s %-4s %-6s %-2s n=%8d: the linear coefficient is zero on every event' % (c, dn, fr, ini,
                                                                                                     m['n']))
                continue
            x2 = float(s_ @ np.linalg.solve(C, s_))
            pulls = s_ / np.sqrt(np.diag(C))
            line = '%-7s %-4s %-6s %-2s n=%8d chi2 %6.1f/%d (p %.3f) max|pull| %.1f' % (
                c, dn, fr, ini, m['n'], x2, len(idx), chi2dist.sf(x2, len(idx)), np.max(np.abs(pulls)))
            if len(sel) > 2:
                per = np.array([slopeCov({k: g(s, k) for k in keys})[0][idx] for s in sel])
                ns = np.array([float(g(s, 'n')) for s in sel])
                mean = ns @ per / ns.sum()
                sc = ((per - mean).T * ns) @ (per - mean) / (len(sel) - 1) / ns.sum()
                line += '; scatter/event error %.2f (median)' % np.median(np.sqrt(np.diag(sc) / np.diag(C)))
            print(line)
            print('        slopes 1e-4: ' + ' '.join('%+.2f(%+.1f)' % (1e4 * a, p) for a, p in zip(s_, pulls)))
            t = tot.setdefault((dn, fr), [0.0, 0])
            t[0] += x2
            t[1] += len(idx)
        for (dn, fr), (x2, k) in sorted(tot.items()):
            print('  total %s %s: chi2 %.1f/%d (p %.4f)' % (dn, fr, x2, k, chi2dist.sf(x2, k)))


def eventArrays(paths):
    """Per-event arrays of the records (one sample): a_<c> (odd definition), f_<image>_<frame> (16, n) on the event
    ('x') and its 'T' and 'CP' images, gg, hadPlus (the W+ is hadronic), weight, ptWh."""
    out = {}
    for fn in paths:
        d = np.load(fn)
        n = len(d['weight'])
        top, antitop, Wp, Wm, fp, fm, gg, hadPlus = wwState.events(d, slice(0, n))
        rec = {'gg': gg, 'hadPlus': hadPlus, 'weight': d['weight'].astype(float),
               'ptWh': np.hypot(d['Wh_px'], d['Wh_py'])}
        for c in COEFFICIENTS:
            if 'rw_%s_p1' % c in d.files:
                rec['a_' + c] = linearCoefficients(d, c, slice(0, n))['odd']
        vecs = {'x': (top, antitop, Wp, Wm, fp, fm), **ttspin.images(top, antitop, Wp, Wm, fp, fm)}
        for img, v in vecs.items():
            kin = ttspin.kinematics(*v)
            for fr in FRAMES:
                tr = ttspin.frameTriads(kin, fr)
                rec['f_%s_%s' % (img, fr)] = np.concatenate([joint.dualFunctions(
                    *ttspin.angles(kin[k]['f'], tr[i]), 1.0)[1:] for k, i in (('p', 0), ('m', 1))]).astype(np.float32)
        for k, v in rec.items():
            out.setdefault(k, []).append(v)
    return {k: np.concatenate(v, axis=-1) for k, v in out.items()}


def ruleRows(ev, coefficients=('ctGIm', 'ctWIm')):
    """{initial: [(row name, kind 'T' or 'CP', a (n,), G (K, n))]} of the rule on the events of that initial state."""
    rows = {'gg': [], 'qq': []}
    for ini in rows:
        m = ev['gg'] if ini == 'gg' else ~ev['gg']
        for c in coefficients:
            for fr in FRAMES:
                fx = ev['f_x_' + fr][:, m].astype(float)
                rows[ini].append(('T %s %s %s' % (c, ini, fr), 'T', ev['a_' + c][m],
                                  ((fx + ev['f_T_' + fr][:, m]) / 2)[COMPONENTS['T']]))
                if ini == 'gg':
                    rows[ini].append(('CP %s %s %s' % (c, ini, fr), 'CP', ev['a_' + c][m],
                                      ((fx + ev['f_CP_' + fr][:, m]) / 2)[COMPONENTS['CP']]))
    return rows


def jointCovariance(rows, w, chunk=200000):
    """(stacked slopes, their joint covariance) of rows [(a (n,), G (K, n))] on the same events with weights w: the
    covariance of the weighted means of z = (a - <a>)(G - <G>), sum w^2 (z - s)(z' - s')^T / (sum w)^2, summed over
    blocks of `chunk` events (memory)."""
    W = w.sum()
    ctr = [(a - w @ a / W, G @ w / W) for a, G in rows]
    S = np.concatenate([((G - mG[:, None]) * (da * w)).sum(axis=1) / W for (da, mG), (_, G) in zip(ctr, rows)])
    C = np.zeros((len(S), len(S)))
    for lo in range(0, len(w), chunk):
        sl = slice(lo, lo + chunk)
        Z = np.concatenate([da[sl][None] * (G[:, sl] - mG[:, None]) for (da, mG), (_, G) in zip(ctr, rows)])
        Z -= S[:, None]
        C += (Z * w[sl] ** 2) @ Z.T
    return S, C / W ** 2


def rowChi2(x, C, sizes):
    """Chi2 of each row (own covariance block) for slope vectors x (..., sum sizes)."""
    out, lo = [], 0
    for k in sizes:
        blk, xs = C[lo:lo + k, lo:lo + k], x[..., lo:lo + k]
        out.append(np.einsum('...i,...i->...', xs, np.linalg.solve(blk, xs[..., None])[..., 0]))
        lo += k
    return np.array(out)


def toyChi2(C, sizes, ntoys, rng, batch=20000):
    """Row chi2 (rows, ntoys) of Gaussian toys of the stacked slopes with covariance C (zero mean)."""
    ev, U = np.linalg.eigh(C)
    L = U * np.sqrt(np.clip(ev, 0, None))
    out = []
    for lo in range(0, ntoys, batch):
        x = rng.normal(size=(min(batch, ntoys - lo), len(C))) @ L.T
        out.append(rowChi2(x, C, sizes))
    return np.concatenate(out, axis=1)


def calibrate(toys, kinds, sizes, rule=RULE):
    """Thresholds of the rule from toy row chi2 (rows, ntoys): each total (sum of its rows) at its (1 - rule['total'])
    quantile; each row at the chi2(k) p threshold rule['row'] (exact: a row's toy chi2 is chi2(k)). Returns the
    thresholds and the toys' false-alarm rates of each part and of the union."""
    kinds = np.asarray(kinds)
    thr = {'row': [float(chi2dist.isf(rule['row'], k)) for k in sizes]}
    alarm = {'row': np.any(toys > np.array(thr['row'])[:, None], axis=0)}
    for kind in ('T', 'CP'):
        tot = toys[kinds == kind].sum(axis=0)
        thr[kind] = float(np.quantile(tot, 1 - rule['total']))
        thr[kind + '_nominal'] = float(chi2dist.isf(rule['total'], sum(np.asarray(sizes)[kinds == kind])))
        thr[kind + '_variance'] = float(tot.var())
        alarm[kind] = tot > thr[kind]
    rates = {k: float(v.mean()) for k, v in alarm.items()}
    rates['union'] = float(np.mean(alarm['row'] | alarm['T'] | alarm['CP']))
    return thr, rates


def smTests(ev):
    """[(name, chi2, dof, p)] of the SM symmetry tests: unweighted means of (f - f_T)/2 (its T-odd components) per
    initial state, frame and lepton charge, and of (f - f_CP)/2 (W+ components) in gg."""
    out = []
    for ini in ('gg', 'qq'):
        m0 = ev['gg'] if ini == 'gg' else ~ev['gg']
        for fr in FRAMES:
            fx = ev['f_x_' + fr].astype(float)
            tests = [('l-', ev['hadPlus'], (fx - ev['f_T_' + fr]) / 2, TODD),
                     ('l+', ~ev['hadPlus'], (fx - ev['f_T_' + fr]) / 2, TODD)]
            if ini == 'gg':
                tests.append(('CP', np.ones(len(m0), bool), (fx - ev['f_CP_' + fr]) / 2, np.arange(8)))
            for lab, ml, G, idx in tests:
                m = m0 & ml
                mu, C = joint.weightedMeanCov(G[idx][:, m], ev['weight'][m])
                x = float(mu @ np.linalg.solve(C, mu))
                out.append(('SM %s %s %s' % (ini, fr, lab), x, len(idx), float(chi2dist.sf(x, len(idx)))))
    return out


def detectable(C, sizes, kinds, names, scale, components, power=0.9, rule=RULE):
    """Per row, the slope of one T-even parameter that the row alone rejects at p < rule['row'] with probability
    `power`, at `scale` times the sample's events: sqrt(lambda / (C_row^-1)_jj) with ncx2 non-centrality lambda."""
    from scipy.optimize import brentq
    from scipy.stats import ncx2
    out, lo = {}, 0
    for name, kind, k in zip(names, kinds, sizes):
        crit = chi2dist.isf(rule['row'], k)
        lam = brentq(lambda x: ncx2.sf(crit, k, x) - power, 1e-3, 1e4)
        Ci = np.diag(np.linalg.inv(C[lo:lo + k, lo:lo + k] / scale))
        if kind == 'T':
            d = np.sqrt(lam / Ci)
            out[name] = {'lambda': float(lam), 'median': float(np.median(d)), 'min': float(d.min()),
                         'max': float(d.max()), 'per_parameter': dict(zip(components, d.tolist()))}
        lo += k
    return out


def rule(ev, ntoys=200000, scale=1.0, seed=1, coefficients=('ctGIm', 'ctWIm')):
    """The stopping rule on one sample's per-event arrays: rows, totals, SM tests, calibrated thresholds, false-alarm
    rates and the detectable slopes at `scale` times the sample."""
    rng = np.random.default_rng(seed)
    rows = ruleRows(ev, coefficients)
    names, kinds, sizes, stats, toys, Cs = [], [], [], [], [], []
    for ini, rr in rows.items():
        m = ev['gg'] if ini == 'gg' else ~ev['gg']
        s, C = jointCovariance([(a, G) for _, _, a, G in rr], ev['weight'][m])
        sz = [len(G) for _, _, _, G in rr]
        stats.append(rowChi2(s, C, sz))
        toys.append(toyChi2(C, sz, ntoys, rng))
        names += [r[0] for r in rr]
        kinds += [r[1] for r in rr]
        sizes += sz
        Cs.append(C)
    stats, toys = np.concatenate(stats), np.concatenate(toys)
    C = np.zeros((sum(sizes), sum(sizes)))
    lo = 0
    for c in Cs:
        C[lo:lo + len(c), lo:lo + len(c)] = c
        lo += len(c)
    thr, rates = calibrate(toys, kinds, sizes)
    sm = smTests(ev)
    names16 = ['%s%s' % (n, w) for w in ('+', '-') for n in ('rho00', 'ReRpm', 'ImRpm', 'ReD', 'ImD', 'Delta',
                                                              'ReS', 'ImS')]
    res = {'rows': {n: {'chi2': float(x), 'dof': k, 'p': float(chi2dist.sf(x, k)), 'threshold': t}
                    for n, x, k, t in zip(names, stats, sizes, thr['row'])},
           'totals': {kind: {'chi2': float(stats[np.asarray(kinds) == kind].sum()),
                             'dof': int(sum(k for k, q in zip(sizes, kinds) if q == kind)),
                             'threshold': thr[kind], 'nominal_threshold': thr[kind + '_nominal'],
                             'toy_variance': thr[kind + '_variance']} for kind in ('T', 'CP')},
           'sm': [{'test': n, 'chi2': x, 'dof': k, 'p': p} for n, x, k, p in sm],
           'false_alarm': {**rates, 'sm_bound': 1 - (1 - RULE['sm']) ** len(sm)}, 'rule': RULE, 'toys': ntoys,
           'detectable_slope': detectable(C, sizes, kinds, names, scale, [names16[j] for j in COMPONENTS['T']])}
    res['alarm'] = {'rows': [n for n, r in res['rows'].items() if r['chi2'] > r['threshold']],
                    'totals': [k for k, t in res['totals'].items() if t['chi2'] > t['threshold']],
                    'sm': [t['test'] for t in res['sm'] if t['p'] < RULE['sm']]}
    res['false_alarm']['sample_bound'] = res['false_alarm']['union'] + res['false_alarm']['sm_bound']
    return res


def meanCov(G, w):
    """(weighted mean of the rows G (K, n), its covariance sum w^2 (G - m)(G - m)^T / (sum w)^2)."""
    W = w.sum()
    m = G @ w / W
    d = G - m[:, None]
    return m, (d * w ** 2) @ d.T / W ** 2


def crossVectors(ev, ptmin, coefficients):
    """{name: (vector, covariance)} of one sample with pT(W_had) > ptmin: per initial state and frame the slope of the
    16 single-W parameters in each coefficient's a, and their unweighted (EFT-free) means."""
    out = {}
    keep = ev['ptWh'] > ptmin
    for ini in ('gg', 'qq'):
        m = keep & (ev['gg'] if ini == 'gg' else ~ev['gg'])
        w = ev['weight'][m]
        for fr in FRAMES:
            G = ev['f_x_' + fr][:, m].astype(float)
            for c in coefficients:
                out['slope %s %s %s' % (c, ini, fr)] = jointCovariance([(ev['a_' + c][m], G)], w)
            out['mean %s %s' % (ini, fr)] = meanCov(G, w)
    return out


def cpOddParts(ev, ptmin, coefficients):
    """{name: (slopes, covariance)} of the CP-odd part (f - f_CP)/2 (its 8 independent components, the W+ ones) in
    each coefficient's a, gg events with pT(W_had) > ptmin, frames top and lab. Not a null under the filter
    (pilot_lhe.md, CP-odd null (f)); compared between samples as information."""
    m = ev['gg'].astype(bool) & (ev['ptWh'] > ptmin)
    out = {}
    for fr in FRAMES:
        G = ((ev['f_x_' + fr][:, m].astype(float) - ev['f_CP_' + fr][:, m]) / 2)[COMPONENTS['CP']]
        for c in coefficients:
            out['cpodd %s gg %s' % (c, fr)] = jointCovariance([(ev['a_' + c][m], G)], ev['weight'][m])
    return out


def differences(a, b):
    """{name: chi2, dof, p} of the difference of two samples' vectors {name: (vector, covariance)}, summed
    covariance."""
    out = {}
    for k in a:
        d, C = a[k][0] - b[k][0], a[k][1] + b[k][1]
        x = float(d @ np.linalg.solve(C, d))
        out[k] = {'chi2': x, 'dof': len(d), 'p': float(chi2dist.sf(x, len(d)))}
    return out


def crossSample(evA, evB, ptmin=180.0, coefficients=('ctGIm', 'ctWIm'), rule=RULE):
    """Rule item 6: two independent samples of the same physics after the filter (boosted, and resolved with the
    filter applied offline) compared vector by vector (8 slope rows of 16 parameters, 4 mean vectors): chi2 of the
    difference with the summed covariance, each tested at p < rule['cross']. The vectors are not nulls; their
    difference is."""
    out = differences(crossVectors(evA, ptmin, coefficients), crossVectors(evB, ptmin, coefficients))
    return {'vectors': out, 'false_alarm_bound': 1 - (1 - rule['cross']) ** len(out),
            'alarm': [k for k, v in out.items() if v['p'] < rule['cross']]}


def saveVectors(path, vectors):
    np.savez(path, names=np.array(list(vectors)), **{'v%d' % i: v for i, (v, _) in enumerate(vectors.values())},
             **{'C%d' % i: C for i, (_, C) in enumerate(vectors.values())})


def loadVectors(path):
    d = np.load(path)
    return {str(n): (d['v%d' % i], d['C%d' % i]) for i, n in enumerate(d['names'])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', nargs='?')
    ap.add_argument('records', nargs='*')
    ap.add_argument('--report')
    ap.add_argument('--group', action='append', default=[])
    ap.add_argument('--coefficients', default='ctWIm,ctGIm')
    ap.add_argument('--events')
    ap.add_argument('--rule')
    ap.add_argument('--cross', nargs=2)
    ap.add_argument('--cross-vectors', nargs=2)
    ap.add_argument('--ptmin', type=float, default=180.0)
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--toys', type=int, default=200000)
    a = ap.parse_args()
    if a.events:
        return np.savez(a.events, **eventArrays([a.out] + a.records))
    coefficients = ('ctGIm', 'ctWIm')
    if a.cross_vectors:
        ev = dict(np.load(a.cross_vectors[0]))
        return saveVectors(a.cross_vectors[1], {**crossVectors(ev, a.ptmin, coefficients),
                                                **cpOddParts(ev, a.ptmin, coefficients)})
    if a.cross:
        import json
        vec = []
        for path in a.cross:
            if 'names' in np.load(path).files:
                vec.append(loadVectors(path))
            else:
                ev = dict(np.load(path))
                vec.append({**crossVectors(ev, a.ptmin, coefficients), **cpOddParts(ev, a.ptmin, coefficients)})
        ruleNames = [k for k in vec[0] if not k.startswith('cpodd')]
        out = differences(*({k: v[k] for k in ruleNames} for v in vec))
        res = {'vectors': out, 'false_alarm_bound': 1 - (1 - RULE['cross']) ** len(out),
               'alarm': [k for k, v in out.items() if v['p'] < RULE['cross']],
               'information': {k: {**r, 'A': vec[0][k][0].tolist(), 'A_err': np.sqrt(np.diag(vec[0][k][1])).tolist(),
                                   'B': vec[1][k][0].tolist(), 'B_err': np.sqrt(np.diag(vec[1][k][1])).tolist()}
                               for k, r in differences(*({k: v[k] for k in v if k.startswith('cpodd')}
                                                         for v in vec)).items()}}
        if a.out:
            with open(a.out, 'w') as f:
                json.dump(res, f, indent=1)
        for n, r in res['vectors'].items():
            print('%-22s chi2 %6.1f/%d (p %.4f)' % (n, r['chi2'], r['dof'], r['p']))
        print('false alarms <= %.4f; alarm: %s' % (res['false_alarm_bound'], res['alarm']))
        for n, r in res['information'].items():
            print('information: %-20s chi2 %6.1f/%d (p %.4f)' % (n, r['chi2'], r['dof'], r['p']))
        return
    if a.rule:
        import json
        res = rule(dict(np.load(a.rule)), a.toys, a.scale)
        if a.out:
            with open(a.out, 'w') as f:
                json.dump(res, f, indent=1)
        for n, r in res['rows'].items():
            print('%-20s chi2 %6.1f/%-2d (p %.4f) threshold %.1f' % (n, r['chi2'], r['dof'], r['p'], r['threshold']))
        for k, t in res['totals'].items():
            print('%s total %.1f/%d: threshold %.1f (nominal %.1f), toy variance %.0f (nominal %d)' % (
                k, t['chi2'], t['dof'], t['threshold'], t['nominal_threshold'], t['toy_variance'], 2 * t['dof']))
        for t in res['sm']:
            print('%-16s chi2 %5.1f/%d (p %.4f)' % (t['test'], t['chi2'], t['dof'], t['p']))
        print('false alarms:', res['false_alarm'])
        for n, d in res['detectable_slope'].items():
            print('%-20s 90%% detectable slope at x%g: median %.2e (%.2e .. %.2e)' % (n, a.scale, d['median'],
                                                                                    d['min'], d['max']))
        print('alarm:', res['alarm'])
        return
    if a.report:
        return report(np.load(a.report), [tuple(g.split('=', 1)) for g in a.group], a.coefficients.split(','))
    out = {}
    for fn in a.records:
        print(fn, flush=True)
        out.update(sampleSums(fn))
    np.savez_compressed(a.out, **out)


if __name__ == '__main__':
    main()
