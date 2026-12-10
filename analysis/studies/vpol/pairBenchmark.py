"""Benchmark of the pair correlators and the declustering estimators (plan WP3a) against the one-point estimators:
the projected statistical precision of the even density-matrix parameters per estimator set, for the candidate jets
of the generator-level selection of one showered sample, with the response from the hard-process decay angles.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Inputs: the records <sample>_{jets,variants,wide,tt,lhe,pairs}.npz and _meta.json (records.py; VPOL_EOS to read them
from EOS). Usage: python3 pairBenchmark.py <sample> [--out benchmark.json]
Output: a table on stdout (sigma per 100 fb^-1 and its ratio to the nominal one-point set) and, with --out, the
same numbers as JSON.
"""
import argparse
import json

import numpy as np

import records as rec
from bvana import polar

EXACT_EST = ('P2x', 'cos2phi', 'sin2phi', 'sDx_cos', 'sDx_sin', 'Dx_cos', 'Dx_sin')
DECL_EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
ALIGN = ('rho_00', 'Re_rho_pm', 'Im_rho_pm')     # what a pair correlator can constrain (the D-type ones fixed)


def joinPairs(d, pairs):
    """The rows of the pair records for the jets of d (matched on event and jetIdx)."""
    key = pairs['event'].astype(np.int64) * 2 + pairs['jetIdx']
    if np.any(np.diff(key) <= 0):
        raise ValueError('pair records not in ascending (event, jetIdx) order')
    pos = np.searchsorted(key, d['event'].astype(np.int64) * 2 + d['jetIdx'])
    if not np.array_equal(key[pos], d['event'].astype(np.int64) * 2 + d['jetIdx']):
        raise ValueError('jets without pair records')
    return {k: v[pos] for k, v in pairs.items() if k not in ('event', 'jetIdx')}


def spectrum(p, power, st, align=True, drop=None):
    """Estimators (K, n) of the separation spectrum (bins but `drop`) and, with align, Re and Im of the alignment
    per bin."""
    e = p['e2c%s_%s_E2C' % (power, st)].astype(float)
    keep = [i for i in range(e.shape[1]) if i != drop]
    g = [e[:, i] for i in keep]
    if align:
        a = p['e2c%s_%s_A' % (power, st)]
        g += [a[:, i].real.astype(float) for i in range(a.shape[1])] + [a[:, i].imag.astype(float)
                                                                         for i in range(a.shape[1])]
    return np.array(g)


def sets(d, p):
    """(label, estimators (K, n) for all rows of d, constrains the D-type parameters)."""
    one = lambda prefix, names: np.array([d['%s__%s' % (prefix, e)] for e in names], dtype=float)
    dec = lambda st: np.array([p['decl_%s_%s' % (st, e)] for e in DECL_EST], dtype=float)
    mom = lambda st: np.array([2 * p['e2c1_%s_S1' % st] ** 2 / p['e2c1_%s_S2' % st], p['e2c1_%s_A2' % st].real,
                               p['e2c1_%s_A2' % st].imag], dtype=float)
    out = [('one-point, jet axis (nominal)', one('E3d', rec.EVEN_EST), True),
           ('one-point, finite-boost form', one('E3d', EXACT_EST), True),
           ('one-point, charged only', one('E3dch', rec.EVEN_EST), True),
           ('two subjets as axes (round 4)', one('decl2', rec.EVEN_EST), True),
           ('declustering, pair frame', dec('all'), True),
           ('declustering, soft-drop constituents', dec('sd'), True),
           ('pair moments n=1 (s2, A)', mom('all'), False),
           ('pair moments n=1, charged', mom('charged'), False)]
    # the n = 1 spectrum sums to one per jet: one bin is dropped
    for power, drop in (('1', 0), ('0.5', None), ('2', None)):
        for st in ('all', 'charged'):
            out.append(('E2C n=%s %s: spectrum' % (power, st), spectrum(p, power, st, align=False, drop=drop), False))
            out.append(('E2C n=%s %s: spectrum + alignment' % (power, st), spectrum(p, power, st, drop=drop), False))
    out.append(('one-point nominal + E2C n=1 spectrum', np.vstack([one('E3d', rec.EVEN_EST),
                                                                    spectrum(p, '1', 'all', align=False, drop=0)]), True))
    out.append(('one-point nominal + declustering', np.vstack([one('E3d', rec.EVEN_EST), dec('all')]), True))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sample')
    ap.add_argument('--out')
    a = ap.parse_args()
    d = rec.withVariantsOne(a.sample, hp=True)
    p = joinPairs(d, rec.load(a.sample, 'pairs', weighted=False))
    rA, rB = rec.halves(nominal=[a.sample])
    base = d['matched'] & (d['dRb'] > 0.8) & (d['V_pt'] >= rec.PT_RANGE[0]) & (d['V_pt'] < rec.PT_RANGE[1]) & \
        (np.abs(d['V_eta']) < 2.4)
    res, ref = {}, None
    print('%s: %d candidate jets, %d W jets in the pT range' % (a.sample, len(base), base.sum()))
    print('%-40s %8s %5s | %s' % ('estimators', 'jets', 'K', '  '.join('%-16s' % x for x in polar.EVEN)))
    for lab, g, full in sets(d, p):
        k = base & np.all(np.isfinite(g), axis=0)
        free = list(polar.EVEN) if full else list(ALIGN)
        s = rec.projectedSigma(d, k, g[:, k], rA, rB, free, rng=np.random.default_rng(17))
        s = dict(zip(free, (float(x) for x in s)))
        if ref is None:
            ref = s
        res[lab] = {'jets': int(k.sum()), 'K': int(g.shape[0]), 'sigma': s}
        print('%-40s %8d %5d | %s' % (lab, k.sum(), g.shape[0], '  '.join(
            ('%.4f (%4.2f)' % (s[x], s[x] / ref[x])).ljust(16) if x in s else ' ' * 16 for x in polar.EVEN)))
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(res, f, indent=1)


if __name__ == '__main__':
    main()
