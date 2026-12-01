#!/usr/bin/env python3
"""ZX_careful step 4 requirement scans and figures of merit from the columns of bkgStudy.py (AN Appendix C).

    python3 studies/bkgScan.py --results work/step4_results --out work/step4_results/summary.json [--lumi 300000] [--channel both|Zmumu|Zee]

Weights: w x xsec x lumi / genEventSumw per sample (<sample>_sample.json, xsec.yaml); --lumi in pb^-1 (default 300000: estimates are quoted at
300 fb^-1, a projection; S/sqrt(B) scales with sqrt(lumi), the MC statistical errors do not). Signal = the selected jet is the generator-boson jet (isBoson) of the signal samples; background = every
selected event of the background samples (selected events of signal samples without the boson jet are in neither). Samples not found in the
results directory are skipped and listed. Per requirement scan point: efficiency of every group relative to the selected-jet baseline, total
signal and background efficiency, S/sqrt(B) per pT(ll) band; per family the background efficiency at signal efficiencies 0.5/0.7/0.9; and a
greedy sequence of requirements (one per family, maximising S/sqrt(B), background n_eff >= 5).
"""
import argparse
import json
import os
import sys

import numpy as np
import yaml

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # analysis/: bvana
from bvana import bkgstudy as bk  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CHANNELS = {'both': (0, 1), 'Zmumu': (0,), 'Zee': (1,)}


def loadAll(results, lumi):
    xs = {k: (v or {}).get('xsec') for k, v in yaml.safe_load(open(os.path.join(os.path.dirname(HERE), 'xsec.yaml'))).items()}
    cols, missing = {}, []
    for group in (bk.SIGNAL, bk.BACKGROUND):
        for samples in group.values():
            for s in samples:
                path = os.path.join(results, s + '_cols.npz')
                if not os.path.exists(path):
                    missing.append(s)
                    continue
                info = json.load(open(os.path.join(results, s + '_sample.json')))
                if not xs.get(s):
                    raise SystemExit('%s: no cross section in xsec.yaml' % s)
                c = dict(np.load(path))
                c['w'] = c['w'].astype(float) * xs[s] * lumi / info['genEventSumw']
                cols[s] = c
    return cols, missing


def stack(cols, groups, signal):
    """Concatenated columns of the samples of `groups` and the group index of every row; for signal, only rows with the boson jet."""
    names = list(groups)
    parts, gid = [], []
    for i, g in enumerate(names):
        for s in groups[g]:
            if s not in cols:
                continue
            c = cols[s]
            keep = c['isBoson'].astype(bool) if signal else np.ones(len(c['w']), bool)
            parts.append({k: v[keep] for k, v in c.items()})
            gid.append(np.full(int(keep.sum()), i))
    if not parts:
        return None, names
    c = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    c['group'] = np.concatenate(gid)
    return c, names


def summarize(cols, channel, bands=bk.BANDS):
    sig, sn = stack(cols, bk.SIGNAL, True)
    bkg, bn = stack(cols, bk.BACKGROUND, False)
    if sig is None or bkg is None:
        raise SystemExit('need at least one signal and one background sample')
    n = len(sig['w']) + len(bkg['w'])
    c = {k: np.concatenate([sig[k], bkg[k]]) for k in sig if k in bkg and k not in ('group',)}
    isSig = np.concatenate([np.ones(len(sig['w']), bool), np.zeros(len(bkg['w']), bool)])
    group = np.concatenate([sig['group'], bkg['group']])
    inCh = np.isin(c['ch'], CHANNELS[channel])
    out = dict(channel=channel, signalGroups=sn, backgroundGroups=bn, bands=[b[0] for b in bands], baseline={}, scans={}, rejection={}, greedy={})
    fams = bk.requirements()
    for bname, lo, hi in bands:
        band = inCh & (c['ptll'] >= lo) & (c['ptll'] < hi)
        base = dict(sig={g: float(c['w'][band & isSig & (group == i)].sum()) for i, g in enumerate(sn)},
                    bkg={g: float(c['w'][band & ~isSig & (group == i)].sum()) for i, g in enumerate(bn)},
                    nSigRaw=int((band & isSig).sum()), nBkgRaw=int((band & ~isSig).sum()))
        base['sOverSqrtB'] = bk.sOverSqrtB(c['w'][band & isSig], c['w'][band & ~isSig])
        out['baseline'][bname] = base
        scan, rej = {}, {}
        for f, pts in fams.items():
            rows, curve = [], []
            for label, fn in pts:
                p = fn(c)
                ts, ts_e = bk.efficiency(c['w'], band & isSig, p)
                tb, tb_e = bk.efficiency(c['w'], band & ~isSig, p)
                rows.append(dict(label=label, sigEff=ts, sigErr=ts_e, bkgEff=tb, bkgErr=tb_e,
                                 sigGroups={g: bk.efficiency(c['w'], band & isSig & (group == i), p)[0] for i, g in enumerate(sn)},
                                 bkgGroups={g: bk.efficiency(c['w'], band & ~isSig & (group == i), p)[0] for i, g in enumerate(bn)},
                                 sOverSqrtB=bk.sOverSqrtB(c['w'][band & isSig & p], c['w'][band & ~isSig & p]),
                                 nEffBkg=bk.nEff(c['w'][band & ~isSig & p])))
                if np.isfinite(ts) and np.isfinite(tb):
                    curve.append((ts, tb))
            scan[f] = rows
            rej[f] = {str(t): v for t, v in bk.rejectionAt(curve).items()} if curve else {}
        out['scans'][bname], out['rejection'][bname] = scan, rej
        cc = {k: v[band] for k, v in c.items()}
        out['greedy'][bname] = [dict(label=l, sOverSqrtB=v, S=s, B=b) for l, v, s, b in bk.greedy(cc, isSig[band], ~isSig[band], fams)]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--results', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--lumi', type=float, default=300000.0)
    ap.add_argument('--channel', choices=sorted(CHANNELS), default='both')
    a = ap.parse_args()
    cols, missing = loadAll(a.results, a.lumi)
    res = summarize(cols, a.channel)
    res.update(lumi=a.lumi, samplesUsed=sorted(cols), samplesMissing=missing)
    json.dump(res, open(a.out, 'w'), indent=1)
    print('samples used %d, missing %d; baseline S/sqrt(B) all bands: %.4g' % (len(cols), len(missing), res['baseline']['all']['sOverSqrtB']))
    for r in res['greedy']['all']:
        print('  greedy: %-14s S/sqrtB %.4g  S %.4g  B %.4g' % (r['label'], r['sOverSqrtB'], r['S'], r['B']))


if __name__ == '__main__':
    main()
