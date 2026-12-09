"""W pair spin state of tt l+jets at the hard-process level, per frame and bin: the state measured from the decay
angles of the MadGraph events against the LO prediction from the production kinematics (bvana.ttspin).

Environment: mambaforge dev or the coffea container (numpy, bvana). Usage:
    python3 wwState.py <out.npz> <sample>_lhe.npz [...] [--max N]
Inputs: records of lheTruth.py (with in1_id, in2_id). Output: for every frame of ttspin.FRAMES and every bin of BINS,
keys '<frame>|<bin>|n' (events), 'theta' and 'cov' (joint.truthTheta of the events) and 'rho' (the mean predicted
state); for every mode of MODES and bin, 'witness|<mode>|<bin>' = (events, sum of the predicted eigenvalue, sum and
sum of squares of the event-dependent witness of ttspin.witness evaluated on the decay angles).
"""
import argparse

import numpy as np

from bvana import joint, ttspin

import lheTruth

CHUNK = 100000
# rank-1 parameters used by the witness: of both W, of the leptonic W only, of neither
MODES = ('full', 'leptonic', 'none')
# name: function of the event quantities -> mask
BINS = {
    'all': lambda v: np.ones(len(v['mtt']), bool),
    'mtt<400': lambda v: v['mtt'] < 400,
    '400<mtt<500': lambda v: (v['mtt'] >= 400) & (v['mtt'] < 500),
    '500<mtt<800': lambda v: (v['mtt'] >= 500) & (v['mtt'] < 800),
    'mtt>800': lambda v: v['mtt'] >= 800,
    'mtt>800,|cosT|<0.4': lambda v: (v['mtt'] >= 800) & (np.abs(v['cosTheta']) < 0.4),
    'mtt<400,W transverse': lambda v: (v['mtt'] < 400) & (np.abs(v['cq1']) < 0.5) & (np.abs(v['cq2']) < 0.5),
    'mtt<400,W along': lambda v: (v['mtt'] < 400) & (np.abs(v['cq1']) > 0.8) & (np.abs(v['cq2']) > 0.8),
    'mtt<400,W back to back': lambda v: (v['mtt'] < 400) & (v['cqq'] < -0.5),
    'mtt<400,W parallel': lambda v: (v['mtt'] < 400) & (v['cqq'] > 0.5),
}
HIGH = lambda v: (v['mtt'] >= 800) & (np.abs(v['cosTheta']) < 0.4)
# the angle between the two W in four bins, at threshold
BINS.update({'mtt<400,cos(W,W) bin %d' % i: (lambda v, i=i: (v['mtt'] < 400) & (v['iqq'] == i)) for i in range(4)})
# the two W directions in 2 x 2 bins each of (cos to k, azimuth about k), at threshold and at high mass
BINS.update({'%s,W dirs %d,%d' % (r, i, j): (lambda v, i=i, j=j, sel=sel: sel(v) & (v['gp'] == i) & (v['gm'] == j))
             for r, sel in (('mtt<400', lambda v: v['mtt'] < 400), ('high', HIGH)) for i in range(4) for j in range(4)})
# cone pairs at threshold: W+ within cos > 0.5 of +axis, W- of -axis
BINS.update({'mtt<400,cones %s' % a: (lambda v, a=a: (v['mtt'] < 400) & (v['c' + a][0] > 0.5) & (v['c' + a][1] < -0.5))
             for a in ('n', 'r', 'k', 'beam')})


def events(d, sl):
    """Four-vectors (top, antitop, W+, W-, their fermions), the gg flag and whether the W+ is the hadronic one, for
    the records d in the slice sl."""
    P = {k: lheTruth.p4(d, k)[:, sl] for k in lheTruth.PARTS}
    hadPlus = d['Wh_id'][sl] > 0
    pick = lambda a, b: np.where(hadPlus, P[a], P[b])
    gg = (d['in1_id'][sl] == 21) & (d['in2_id'][sl] == 21)
    return pick('th', 'tl'), pick('tl', 'th'), pick('Wh', 'Wl'), pick('Wl', 'Wh'), pick('Wh_f', 'Wl_f'), \
        pick('Wl_f', 'Wh_f'), gg, hadPlus


def mass(P):
    return np.sqrt(np.maximum(P[0] ** 2 - np.sum(P[1:] ** 2, axis=0), 0))


def unit(x):
    return x / np.linalg.norm(x, axis=0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('records', nargs='+')
    ap.add_argument('--max', type=int, default=None)
    a = ap.parse_args()
    acc = {(f, b): dict(n=0, sx=np.zeros(81), sxx=np.zeros((81, 81)), rho=np.zeros((9, 9), complex))
           for f in ttspin.FRAMES for b in BINS}
    wit = {(m, b): np.zeros(4) for m in MODES for b in BINS}
    for fn in a.records:
        d = np.load(fn)
        n = len(d['weight']) if a.max is None else min(a.max, len(d['weight']))
        for lo in range(0, n, CHUNK):
            top, antitop, Wp, Wm, fp, fm, gg, hadPlus = events(d, slice(lo, min(lo + CHUNK, n)))
            kin = ttspin.kinematics(top, antitop, Wp, Wm, fp, fm)
            k = kin['basis'][:, 2].T
            qp, qm = unit(kin['p']['q']), unit(kin['m']['q'])
            v = dict(mtt=mass(top + antitop), cosTheta=kin['cosTheta'], cq1=np.sum(qp * k, axis=0),
                     cq2=np.sum(qm * k, axis=0), cqq=np.sum(qp * qm, axis=0))
            comp = [np.einsum('nac,cn->an', kin['basis'], q) for q in (qp, qm)]         # along (n, r, k)
            v.update(cn=[c[0] for c in comp], cr=[c[1] for c in comp], ck=[c[2] for c in comp], cbeam=[qp[2], qm[2]],
                     iqq=np.minimum(((v['cqq'] + 1) * 2).astype(int), 3))
            v['gp'], v['gm'] = [2 * (c[2] > 0) + (c[1] > 0) for c in comp]
            masks = {b: sel(v) for b, sel in BINS.items()}
            for f in ttspin.FRAMES:
                tr = ttspin.frameTriads(kin, f)
                x = (joint.dualFunctions(*ttspin.angles(kin['p']['f'], tr[0]), 1.0)[:, None]
                     * joint.dualFunctions(*ttspin.angles(kin['m']['f'], tr[1]), 1.0)[None, :]).reshape(81, -1)
                rho = ttspin.predictWW(kin, gg, tr, mass(top), mass(Wp))
                for b, m in masks.items():
                    s = acc[(f, b)]
                    s['n'] += int(m.sum())
                    s['sx'] += x[:, m].sum(axis=1)
                    s['sxx'] += x[:, m] @ x[:, m].T
                    s['rho'] += rho[m].sum(axis=0)
                if f != 'top':
                    continue
                th = ttspin.theta(rho)
                yes = np.ones(len(gg), bool)
                for mode, (op, om) in zip(MODES, ((yes, yes), (~hadPlus, hadPlus), (~yes, ~yes))):
                    lam, c = ttspin.witness(th, ttspin.measurable(op, om))
                    w = np.sum(c.reshape(-1, 81) * x.T, axis=1)
                    for b, m in masks.items():
                        wit[(mode, b)] += [m.sum(), lam[m].sum(), w[m].sum(), np.sum(w[m] ** 2)]
    out = {}
    for (f, b), s in acc.items():
        n = max(s['n'], 1)
        mean = s['sx'] / n
        key = '%s|%s|' % (f, b)
        out[key + 'n'], out[key + 'theta'] = s['n'], mean.reshape(9, 9)
        out[key + 'cov'] = (s['sxx'] / n - np.outer(mean, mean)) / n
        out[key + 'rho'] = s['rho'] / n
    out.update({'witness|%s|%s' % k: v for k, v in wit.items()})
    np.savez_compressed(a.out, **out)


if __name__ == '__main__':
    main()
