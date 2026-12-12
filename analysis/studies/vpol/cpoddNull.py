"""CP-odd linear null test of the vibegraph SMEFT weights: the slope at c = 0 of the 16 single-W parameters (the eight
estimators joint.dualFunctions of the W+ and of the W-) under a CP-odd coefficient c, per initial state (gg, qq) and
frame (ttspin.frameTriads 'top', 'lab'). For tops that are unpolarised (and without absorptive parts) every slope
vanishes; the chi2 of the 16 slopes with their per-event covariance is the test statistic.

The slope is mean((a - <a>)(f - <f>)) of the per-event linear weight coefficient a and estimator f, and its covariance
the variance of that product over the events. Two definitions of a: 'odd', (r(+1) - r(-1))/2 of the stored ratios
(also a null quantity: the odd part in c of a CP-even mean), and 'poly', the c^1 coefficient of the polynomial
through all stored values (bvana.eftweights.polynomial; needs the six values of gen/vg_cards.VALUES for ctWIm).

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Usage:
    python3 cpoddNull.py <sums.npz> <record.npz> [...]     moment sums per record (one record = one sample)
    python3 cpoddNull.py --report <sums.npz> [--group NAME=REGEX ...] [--coefficients ctWIm,ctGIm]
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
COEFFICIENTS = ('ctWIm', 'ctGIm', 'cHtbIm', 'cbWIm')
MOMENTS = ('n', 'a', 'a2', 'f', 'af', 'a2f', 'ff', 'aff', 'a2ff')
W2_MOMENTS = tuple('w2_' + k for k in MOMENTS)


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
        kin = ttspin.kinematics(top, antitop, Wp, Wm, fp, fm)
        coeff = {c: linearCoefficients(d, c, sl) for c in COEFFICIENTS if 'rw_%s_p1' % c in d.files}
        w = d['weight'][sl].astype(float) if 'weight' in d.files else None
        for fr in FRAMES:
            tr = ttspin.frameTriads(kin, fr)
            f = np.concatenate([joint.dualFunctions(*ttspin.angles(kin[k]['f'], tr[i]), 1.0)[1:]
                                for k, i in (('p', 0), ('m', 1))])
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
            m = {k: sum(g(s, k) for s in sel) for k in keys}
            if m['n'] < 100:
                continue
            s_, C = slopeCov(m)
            if not np.all(np.diag(C) > 0):
                print('%-7s %-4s %-3s %-2s n=%8d: the linear coefficient is zero on every event' % (c, dn, fr, ini,
                                                                                                  m['n']))
                continue
            x2 = float(s_ @ np.linalg.solve(C, s_))
            pulls = s_ / np.sqrt(np.diag(C))
            line = '%-7s %-4s %-3s %-2s n=%8d chi2 %6.1f/16 (p %.3f) max|pull| %.1f' % (
                c, dn, fr, ini, m['n'], x2, chi2dist.sf(x2, 16), np.max(np.abs(pulls)))
            if len(sel) > 2:
                per = np.array([slopeCov({k: g(s, k) for k in keys})[0] for s in sel])
                ns = np.array([float(g(s, 'n')) for s in sel])
                mean = ns @ per / ns.sum()
                sc = ((per - mean).T * ns) @ (per - mean) / (len(sel) - 1) / ns.sum()
                line += '; scatter/event error %.2f (median)' % np.median(np.sqrt(np.diag(sc) / np.diag(C)))
            print(line)
            print('        slopes 1e-4: ' + ' '.join('%+.2f(%+.1f)' % (1e4 * a, p) for a, p in zip(s_, pulls)))
            t = tot.setdefault((dn, fr), [0.0, 0])
            t[0] += x2
            t[1] += 16
        for (dn, fr), (x2, k) in sorted(tot.items()):
            print('  total %s %s: chi2 %.1f/%d (p %.4f)' % (dn, fr, x2, k, chi2dist.sf(x2, k)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', nargs='?')
    ap.add_argument('records', nargs='*')
    ap.add_argument('--report')
    ap.add_argument('--group', action='append', default=[])
    ap.add_argument('--coefficients', default='ctWIm,ctGIm')
    a = ap.parse_args()
    if a.report:
        return report(np.load(a.report), [tuple(g.split('=', 1)) for g in a.group], a.coefficients.split(','))
    out = {}
    for fn in a.records:
        print(fn, flush=True)
        out.update(sampleSums(fn))
    np.savez_compressed(a.out, **out)


if __name__ == '__main__':
    main()
