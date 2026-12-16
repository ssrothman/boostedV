"""W and W pair spin parameters of the vibegraph SMEFT sample as functions of the Wilson coefficients: sums of the
dual functions of both decays (joint.dualFunctions, the estimators of Theta_ab) weighted with the per-event
polynomial coefficients of the matrix-element weight (bvana.eftweights).

Environment: mambaforge dev (numpy, bvana). Usage:
    python3 smeftState.py <out.npz> <records_lhe.npz> [--max N]
Input: records of lheTruth.py with the 'rw_<id>' ratios of gen/vg_cards.py. Output: 'weights' (names: 'SM';
'<c>|1', '<c>|2' the linear and quadratic polynomial coefficients of coefficient c; '<c>|+1', '<c>|-1' the full ratio
at c = +-1; '<a>*<b>|11' the mixed second-order coefficient of a pair), 'frames', 'bins', and for every frame and bin
'x|<frame>|<bin>' (weights, GROUPS, 81) = sums over events of weight * f_a(W+) f_b(W-), 'n|<bin>' (weights, GROUPS)
= sums of the weights. The events are split into GROUPS by their index (the spread over groups gives the errors, and
any two disjoint sets of groups are independent halves).
"""
import argparse
import os
import sys

import numpy as np

from bvana import eftweights, joint, ttspin

import wwState

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen'))
import vg_cards  # noqa: E402

GROUPS = 20
FRAMES = ('top', 'lab')
BINS = ('all', 'mtt<400', '400<mtt<500', '500<mtt<800', 'mtt>800', 'mtt>800,|cosT|<0.4')


def eventWeights(d, sl):
    """(names, weights (W, n)) of the docstring for the records d in the slice sl."""
    def poly(prefix, deg):
        v = vg_cards.VALUES[:2 * deg]
        return eftweights.polynomial(v, np.stack([d['rw_%s_%s' % (prefix, vg_cards.tag(x))][sl] for x in v], axis=1))
    names, cols, a = ['SM'], [np.ones(len(d['weight'][sl]))], {}
    for c, deg in vg_cards.DEGREE.items():
        a[c] = poly(c, deg)
        names += ['%s|%s' % (c, k) for k in ('1', '2', '+1', '-1')]
        cols += [a[c][:, 1], a[c][:, 2], d['rw_%s_p1' % c][sl], d['rw_%s_m1' % c][sl]]
    for p, q in vg_cards.PAIRS:
        diag = poly('%s_%s' % (p, q), max(vg_cards.DEGREE[p], vg_cards.DEGREE[q]))
        names.append('%s*%s|11' % (p, q))
        cols.append(eftweights.mixedQuadratic(a[p], a[q], diag))
    return names, np.array(cols, dtype=float)


def sums(d, n=None):
    """The output arrays of the docstring (a dict) of the records d (an NpzFile or dict of arrays), first n events."""
    n = len(d['weight']) if n is None else min(n, len(d['weight']))
    out, names = {}, None
    for lo in range(0, n, wwState.CHUNK):
        sl = slice(lo, min(lo + wwState.CHUNK, n))
        names, w = eventWeights(d, sl)
        group = np.arange(sl.start, sl.stop) % GROUPS
        top, antitop, Wp, Wm, fp, fm, gg, hadPlus = wwState.events(d, sl)
        kin = ttspin.kinematics(top, antitop, Wp, Wm, fp, fm)
        v = dict(mtt=wwState.mass(top + antitop), cosTheta=kin['cosTheta'])
        masks = {b: wwState.BINS[b](v) for b in BINS}
        for b, m in masks.items():
            out['n|' + b] = out.get('n|' + b, 0) + np.stack([w[:, m & (group == g)].sum(axis=1)
                                                             for g in range(GROUPS)], axis=1)
        for f in FRAMES:
            tr = ttspin.frameTriads(kin, f)
            x = (joint.dualFunctions(*ttspin.angles(kin['p']['f'], tr[0]), 1.0)[:, None]
                 * joint.dualFunctions(*ttspin.angles(kin['m']['f'], tr[1]), 1.0)[None, :]).reshape(81, -1)
            for b, m in masks.items():
                key = 'x|%s|%s' % (f, b)
                out[key] = out.get(key, 0) + np.stack([w[:, m & (group == g)] @ x[:, m & (group == g)].T
                                                       for g in range(GROUPS)], axis=1)
        print(lo, flush=True)
    return dict(weights=np.array(names), frames=np.array(FRAMES), bins=np.array(BINS), **out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('records')
    ap.add_argument('--max', type=int)
    a = ap.parse_args()
    np.savez_compressed(a.out, **sums(np.load(a.records), a.max))


if __name__ == '__main__':
    main()
