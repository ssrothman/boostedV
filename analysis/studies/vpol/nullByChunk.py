"""Reseed null test of the shower production (plan 4.5 'Null', pilot 5.6): a nominal and a reseeded sample showered
from the same LHE events, compared LHE chunk by LHE chunk. Per chunk (i) the shift of the parameters fitted to the
nominal one-point estimators with its error from records.shiftWithError (Poisson bootstrap over LHE events, paired)
and (ii) the paired mean difference of the one-point P2 estimator with the naive error std(d)/sqrt(n) over events
with a jet in both samples (the metric of answers_herwig.md, nullcheck.py); then the rms of the pulls. First, the
pairing check of plan 4.5: records.checkPairing on the LHE ids stored in each sample's shower files (tt 'lheId'),
with the hard-process decay angles of each sample's own records.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Inputs: the merged records <nominal>_* and <reseed>_* in VPOL_RECORDS (submit_shower.py --merge).
Rows carry their event weights (records 'w'); N_eff/N = (sum w)^2 / (N sum w^2) of the selected rows is reported.
Usage: python3 nullByChunk.py <nominal> <reseed> [--nboot N] [--out null.json] [--plant-unpaired]
(--plant-unpaired: the planted defect of the null test, the reseed's events bootstrapped independently; the pulls of
(i) must then fall well below width 1.)
Output: per chunk and in total, the table on stdout; with --out the same as JSON.
"""
import argparse
import json

import numpy as np

import pairBenchmark as pb
import records as rec
from bvana.bkgstudy import nEff
from lheChain import eventId


def storedIds(d, sample):
    """The LHE id stored in the shower file of each row of d, and the id of the LHE record the row was matched to."""
    tt, lhe = rec.loadTT(sample), rec.loadLHE(sample)
    pos = np.searchsorted(tt['event'], d['event'])
    return tt['lheId'][pos], eventId(lhe['lheChunk'][d['lheRow']], lhe['lheEvent'][d['lheRow']])


def pairedPull(x, ix, y, iy, wx=None):
    """(mean, naive error, pull, pairs, correlation of x and y) of y - x over the ids present once in both (ix, iy: the
    ids of the rows), weighted by the event weights wx of the x rows (the LHE weight, the same in both; default 1):
    mean sum(w d) / sum(w), error sqrt(sum(w^2 (d - mean)^2)) / sum(w); the correlation is that of two showers of the
    same hard event (unweighted)."""
    ux, cx = np.unique(ix, return_counts=True)
    uy, cy = np.unique(iy, return_counts=True)
    both = np.intersect1d(ux[cx == 1], uy[cy == 1])
    mx, my = np.isin(ix, both), np.isin(iy, both)
    ox = np.argsort(ix[mx])
    xs, ys = x[mx][ox], y[my][np.argsort(iy[my])]
    w = np.ones(len(xs)) if wx is None else np.asarray(wx, float)[mx][ox]
    diff = ys - xs
    m = (w * diff).sum() / w.sum()
    e = np.sqrt((w ** 2 * (diff - m) ** 2).sum()) / w.sum()
    return float(m), float(e), float(m / e), len(diff), float(np.corrcoef(xs, ys)[0, 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('nominal')
    ap.add_argument('reseed')
    ap.add_argument('--nboot', type=int, default=50)
    ap.add_argument('--out')
    ap.add_argument('--plant-unpaired', action='store_true', help='planted defect: an unpaired bootstrap')
    a = ap.parse_args()
    d, _ = pb.loadSet(a.nominal)
    dv, _ = pb.loadSet(a.reseed)
    out = {'pairing': {}}
    for s, x in ((a.nominal, d), (a.reseed, dv)):
        stored, matched = storedIds(x, s)
        out['pairing'][s] = {'rows': len(stored), 'storedVsMatched': int((stored != matched).sum())}
        x['lheIdStored'] = stored
    rec.checkPairing(np.concatenate([d['lheIdStored'], dv['lheIdStored']]),
                     np.concatenate([d['thetaStar'], dv['thetaStar']]), np.concatenate([d['phiStar'], dv['phiStar']]))
    print('pairing:', out['pairing'], '; checkPairing on the stored ids passed')
    m = rec.lheMap(a.reseed, a.nominal)
    rowsN = (d['lheRow'], dv['lheRow'] if m is None else m[dv['lheRow']])    # rows of the nominal's LHE record
    lhe = rec.loadLHE(a.nominal)
    cn, cv = lhe['lheChunk'][rowsN[0]], lhe['lheChunk'][rowsN[1]]
    ids = [eventId(lhe['lheChunk'][r], lhe['lheEvent'][r]) for r in rowsN]
    if a.plant_unpaired:     # planted defect: the reseed's events drawn independently of the nominal's
        ids[1] = ids[1] + 10 ** 10
    rA, _ = rec.halves(nominal=[a.nominal])
    lab, g, free = pb.sets(d, None)[0]
    _, gv, _ = pb.sets(dv, None)[0]
    k = pb.baseSelection(d) & np.all(np.isfinite(g), axis=0)
    kv = pb.baseSelection(dv) & np.all(np.isfinite(gv), axis=0)
    free = list(free)
    p2 = rec.EVEN_EST.index('P2')
    out['nEffOverN'] = {s: nEff(x['w'][kx]) / kx.sum() for s, x, kx in ((a.nominal, d, k), (a.reseed, dv, kv))}
    print('N_eff/N of the selected rows:', out['nEffOverN'])
    rows = []
    for c in [None] + sorted(set(cn[k])):
        kc = k & (cn == c) if c is not None else k
        kvc = kv & (cv == c) if c is not None else kv
        sh, er, _ = rec.shiftWithError(d, kc, g[:, kc], rA, dv, kvc, gv[:, kvc], free=free, nboot=a.nboot,
                                       rng=np.random.default_rng(23), ids=(ids[0], ids[1]))
        naive = pairedPull(g[p2, kc], ids[0][kc], gv[p2, kvc], ids[1][kvc], d['w'][kc])
        rows.append({'chunk': 'all' if c is None else int(c), 'rows': int(kc.sum()), 'rowsReseed': int(kvc.sum()),
                     'shift': dict(zip(free, sh.tolist())), 'sigma': dict(zip(free, er.tolist())),
                     'pull': dict(zip(free, (sh / er).tolist())),
                     'P2': dict(zip(('mean', 'error', 'pull', 'pairs', 'corr'), naive))})
        r = rows[-1]
        print('%-5s rows %6d | rho_00 %+.4f +- %.4f (pull %+.2f) | P2 %+.5f +- %.5f (pull %+.2f, %d pairs, '
              'corr %.3f)' % (r['chunk'], r['rows'], r['shift']['rho_00'], r['sigma']['rho_00'], r['pull']['rho_00'],
                              *naive))
    per = rows[1:]
    out['set'], out['rows'] = lab, rows
    out['rmsPull'] = {x: float(np.sqrt(np.mean([r['pull'][x] ** 2 for r in per]))) for x in free}
    out['rmsPull']['P2 naive'] = float(np.sqrt(np.mean([r['P2']['pull'] ** 2 for r in per])))
    out['chunks'] = len(per)
    print('rms of the pulls over %d chunks (expected 1 +- %.2f):' % (len(per), 1 / np.sqrt(2 * len(per))),
          {x: round(v, 2) for x, v in out['rmsPull'].items()})
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(out, f, indent=1)


if __name__ == '__main__':
    main()
