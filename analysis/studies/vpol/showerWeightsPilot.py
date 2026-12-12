"""Pilot 5.3 of the shower production: the shower weights of a sample.
  neff: per weight group of the merged records <sample>_tt.npz (names from <sample>_meta.json) N_eff/N =
        (sum w)^2 / (N sum w^2) of w = event weight x group ratio, and the mean ratio; groups below N_eff/N 0.1 are
        unusable (plan 4.5).
  cone: the W-cone charged multiplicity nch (showerval.wConeCharged) of a weighted sample, unweighted and under each
        weight group, against samples run with the variation set explicitly on the same LHE events (independent
        showers): does the weight reproduce the explicit shift?

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Usage:
    python3 showerWeightsPilot.py neff <sample>                       (records in VPOL_RECORDS)
    python3 showerWeightsPilot.py cone <weighted.root ...> --explicit NAME=<a.root>,<b.root> ... [--groups G ...]
Output: tables on stdout.
"""
import argparse

import awkward as ak
import numpy as np

import records as rec
import showerio as sio
import showerval as sv
from bvana.bkgstudy import nEff


def neff(sample):
    tt, names = rec.readNpz(sample + '_tt.npz', ['PSWeight', 'weight']), rec.meta(sample)['psWeightNames']
    w = tt['PSWeight'].astype(np.float64)
    ev = tt['weight'].astype(np.float64)        # the LHE event weight (collapsed copy groups: not all equal)
    if w.shape[1] != len(names):
        raise ValueError('%d weight columns, %d names' % (w.shape[1], len(names)))
    print('%s: %d events, %d weight groups; N_eff/N of the event weights %.4f' % (sample, len(w), len(names),
                                                                              nEff(ev) / len(ev)))
    print('%-28s %10s %10s' % ('group', 'N_eff/N', 'mean'))
    for i, n in enumerate(names):
        r = nEff(ev * w[:, i]) / len(w)
        print('%-28s %10.4f %10.4f%s' % (n, r, w[:, i].mean(), '  UNUSABLE' if r < 0.1 else ''))


def weightedMean(x, w):
    """Weighted mean and its error, (sum w^2 (x - m)^2)^(1/2) / sum w."""
    m = np.sum(w * x) / np.sum(w)
    return m, np.sqrt(np.sum(w ** 2 * (x - m) ** 2)) / np.sum(w)


def cone(a):
    ev = sio.events(a.files)
    names = sio.meta(a.files[0])[0]['psWeightNames']
    x = sv.wConeCharged(ev).astype(np.float64)
    lw = ak.to_numpy(ev.lheWeight).astype(np.float64)       # the event weight; the groups are ratios to it
    w = ak.to_numpy(ev.PSWeight).astype(np.float64) * lw[:, None]
    m0, e0 = weightedMean(x, lw)
    print('weighted sample: %d events, nch %.3f +- %.3f' % (len(x), m0, e0))
    for name, files in (s.split('=') for s in a.explicit):
        evy = sio.events(files.split(','))
        y = sv.wConeCharged(evy).astype(np.float64)
        my, ey = weightedMean(y, ak.to_numpy(evy.lheWeight).astype(np.float64))
        print('explicit %-12s %d events, nch %.3f +- %.3f, shift %+.3f +- %.3f' % (
            name, len(y), my, ey, my - m0, np.hypot(e0, ey)))
    print('%-28s %10s %16s %8s' % ('weight group', 'N_eff/N', 'shift of nch', ''))
    for i, n in enumerate(names):
        if a.groups and n not in a.groups:
            continue
        m, _ = weightedMean(x, w[:, i])
        # paired: the shift is the group-weighted minus the nominal-weighted mean on the same events
        d = (w[:, i] / w[:, i].sum() - lw / lw.sum()) * (x - m0) * len(x)
        print('%-28s %10.4f %+8.3f +- %.3f' % (n, nEff(w[:, i]) / len(x), m - m0, d.std(ddof=1) / np.sqrt(len(x))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what', choices=('neff', 'cone'))
    ap.add_argument('files', nargs='+')
    ap.add_argument('--explicit', nargs='+', default=[])
    ap.add_argument('--groups', nargs='+')
    a = ap.parse_args()
    if a.what == 'neff':
        return neff(a.files[0])
    cone(a)


if __name__ == '__main__':
    main()
