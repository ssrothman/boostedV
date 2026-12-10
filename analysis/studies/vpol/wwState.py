"""W pair spin state of tt l+jets at the hard-process level, per frame and bin: the state measured from the decay
angles of the MadGraph events against the LO prediction from the production kinematics (bvana.ttspin).

Environment: mambaforge dev or the coffea container (numpy, bvana). Usage:
    python3 wwState.py <out.npz> <sample>_lhe.npz [...] [--max N] [--sums] [--table <counts.npz>]
    python3 wwState.py <out.npz> --merge <sums.npz> [...]
    python3 wwState.py <counts.npz> --counts <sample>_lhe.npz [...]
Inputs: records of lheTruth.py (with in1_id, in2_id). Output: for every frame of ttspin.FRAMES and every bin of BINS,
keys '<frame>|<bin>|n' (events), 'theta' and 'cov' (joint.truthTheta of the events) and 'rho' (the mean predicted
state); for every initial-state treatment ('truth': the event's own, 'mix': the probability of gluon fusion given
beta, |cos Theta| and |y(tt)|, from the records of --table other than those analysed (the file of --counts), or from
the analysed records themselves without --table), mode of MODES and bin, 'witness|<initial>|<mode>|<bin>' = sums
over events of (1, lam, w, w^2, h, h lam, h w, h^2 w^2) with lam and w the predicted eigenvalue and the estimator of
ttspin.witness on the decay angles, and h = max(0, -lam)/Var(w) the weight of the weighted mean; for the mixture,
'control|<kind>|<mode>|<bin>' = sums of (1, w, w^2, w' - w, (w' - w)^2, e, (w - e)^2) for the null controls, each a
separable state per event with the witness's exact expectation e on it: 'a' the product state that minimises the
event's witness (ttspin.tightProduct), 'b' the predicted state without its coherences (classically correlated
helicities), 'c' the product of the predicted single-W states (no spin correlation), all with decay angles drawn from
the state; 'd' the event's W+ with the W- of the previous event (e not known: 0). w' has the rank-2 terms of the hadronic
W scaled by 1.05 (the planted defect a control must see). With --sums the
file holds the sums of one job ('n', 'sx', 'sxx', 'rho' as sums) and --merge adds such files into the output
above. The random numbers of the controls are seeded from the names of the records.
"""
import argparse
import os
import zlib

import numpy as np

from bvana import joint, spin, ttspin

import lheTruth

CHUNK = 100000
# rank-1 parameters used by the witness: of both W, of the leptonic W only, of neither
MODES = ('full', 'leptonic', 'none')
# name: function of the event quantities -> mask
MT = 172.5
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
# how far the tops are from their mass shell (the LO prediction is for on-shell tops of equal mass)
BINS.update({'%s,tops off shell %s' % (r, name): (lambda v, sel=sel, a=a, b=b: sel(v) & (v['off'] >= a) & (v['off'] < b))
             for r, sel in (('all', lambda v: v['mtt'] > 0), ('mtt<400', lambda v: v['mtt'] < 400))
             for name, a, b in (('< 1 GeV', 0, 1), ('1 to 3 GeV', 1, 3), ('> 3 GeV', 3, np.inf))})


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


GG_EDGES = (np.linspace(0, 1, 26), np.linspace(0, 1, 6), np.array([0, 0.5, 1.0, 1.5, 2.0, 10.0]))


def production(top, antitop):
    """(beta, |cos Theta|, |y|) of the tt system from the top four-vectors."""
    tt = top + antitop
    t = spin.boost(top, tt[1:] / tt[0])
    p = np.linalg.norm(t[1:], axis=0)
    return p / t[0], np.abs(t[3]) / p, np.abs(0.5 * np.log((tt[0] + tt[3]) / (tt[0] - tt[3])))


def ggIndex(top, antitop):
    return tuple(np.clip(np.searchsorted(e, x, side='right') - 1, 0, len(e) - 2)
                 for e, x in zip(GG_EDGES, production(top, antitop)))


def ggCounts(fn, nmax=None):
    """(gluon-fusion events, all events) in the bins of GG_EDGES, of one record file."""
    num, den = [np.zeros([len(e) - 1 for e in GG_EDGES]) for _ in range(2)]
    d = np.load(fn)
    sl = slice(0, nmax)
    idx = ggIndex(lheTruth.p4(d, 'th')[:, sl], lheTruth.p4(d, 'tl')[:, sl])
    np.add.at(den, idx, 1)
    np.add.at(num, idx, (d['in1_id'][sl] == 21) & (d['in2_id'][sl] == 21))
    return np.stack([num, den])


def ggTable(records, nmax, table=None):
    """Fraction of gluon fusion in the bins of GG_EDGES: from the counts file without the analysed records, or from
    the analysed records."""
    if table is None:
        num, den = sum(ggCounts(fn, nmax) for fn in records)
    else:
        t = np.load(table)
        own = {os.path.basename(fn) for fn in records}
        num, den = sum(t[k] for k in t.files if k not in own)
    return np.where(den > 0, num / np.maximum(den, 1), num.sum() / den.sum())


def unit(x):
    return x / np.linalg.norm(x, axis=0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('records', nargs='+')
    ap.add_argument('--max', type=int, default=None)
    ap.add_argument('--sums', action='store_true')
    ap.add_argument('--merge', action='store_true')
    ap.add_argument('--counts', action='store_true')
    ap.add_argument('--table', default=None)
    a = ap.parse_args()
    if a.merge:
        return merge(a.out, a.records)
    if a.counts:
        return np.savez_compressed(a.out, **{os.path.basename(fn): ggCounts(fn) for fn in a.records})
    acc = {(f, b): dict(n=0, sx=np.zeros(81), sxx=np.zeros((81, 81)), rho=np.zeros((9, 9), complex))
           for f in ttspin.FRAMES for b in BINS}
    wit = {(i, m, b): np.zeros(8) for i in ('truth', 'mix') for m in MODES for b in BINS}
    table = ggTable(a.records, a.max, a.table)
    control = {(k, m, b): np.zeros(7) for k in 'abcd' for m in MODES for b in BINS}
    proj = np.einsum('ia,ja->aij', np.eye(3), np.eye(3))
    duals = lambda r: joint.dualFunctions(*ttspin.sampleDecay(r, rng), 1.0)
    rng = np.random.default_rng(zlib.crc32(' '.join(os.path.basename(fn) for fn in a.records).encode()))
    rank2 = np.isin(np.arange(9), [1, 2, 3, 4, 5])
    T = ttspin.secondMoments()
    for fn in a.records:
        d = np.load(fn)
        n = len(d['weight']) if a.max is None else min(a.max, len(d['weight']))
        for lo in range(0, n, CHUNK):
            print(fn, lo, flush=True)
            top, antitop, Wp, Wm, fp, fm, gg, hadPlus = events(d, slice(lo, min(lo + CHUNK, n)))
            kin = ttspin.kinematics(top, antitop, Wp, Wm, fp, fm)
            k = kin['basis'][:, 2].T
            qp, qm = unit(kin['p']['q']), unit(kin['m']['q'])
            v = dict(mtt=mass(top + antitop), cosTheta=kin['cosTheta'], cq1=np.sum(qp * k, axis=0),
                     cq2=np.sum(qm * k, axis=0), cqq=np.sum(qp * qm, axis=0),
                     off=np.maximum(np.abs(mass(top) - MT), np.abs(mass(antitop) - MT)))
            comp = [np.einsum('nac,cn->an', kin['basis'], q) for q in (qp, qm)]         # along (n, r, k)
            v.update(cn=[c[0] for c in comp], cr=[c[1] for c in comp], ck=[c[2] for c in comp], cbeam=[qp[2], qm[2]],
                     iqq=np.minimum(((v['cqq'] + 1) * 2).astype(int), 3))
            v['gp'], v['gm'] = [2 * (c[2] > 0) + (c[1] > 0) for c in comp]
            masks = {b: sel(v) for b, sel in BINS.items()}
            for f in ttspin.FRAMES:
                tr = ttspin.frameTriads(kin, f)
                x = (joint.dualFunctions(*ttspin.angles(kin['p']['f'], tr[0]), 1.0)[:, None]
                     * joint.dualFunctions(*ttspin.angles(kin['m']['f'], tr[1]), 1.0)[None, :]).reshape(81, -1)
                rho = ttspin.predictWW(kin, gg, tr, (mass(top), mass(antitop)), (mass(Wp), mass(Wm)))
                for b, m in masks.items():
                    s = acc[(f, b)]
                    s['n'] += int(m.sum())
                    s['sx'] += x[:, m].sum(axis=1)
                    s['sxx'] += x[:, m] @ x[:, m].T
                    s['rho'] += rho[m].sum(axis=0)
                if f != 'top':
                    continue
                yes = np.ones(len(gg), bool)
                mixed = ttspin.predictWW(kin, table[ggIndex(top, antitop)], tr, (mass(top), mass(antitop)),
                                         (mass(Wp), mass(Wm)))
                # the controls' states and decay angles (the same for every mode); a is drawn per mode
                r1, r2 = ttspin.reduced(mixed)
                i1, i2 = ttspin.sampleHelicities(mixed, rng)
                diag = np.einsum('ni,ij->nij', np.real(np.einsum('nii->ni', mixed)), np.eye(9))
                xp, xm = [joint.dualFunctions(*ttspin.angles(kin[s_]['f'], t_), 1.0) for s_, t_ in zip('pm', tr)]
                drawn = {'b': (duals(proj[i1]), duals(proj[i2]), ttspin.theta(diag)),
                         'c': (duals(r1), duals(r2), ttspin.theta(np.einsum('nij,nkl->nikjl', r1, r2).reshape(-1, 9, 9))),
                         'd': (xp, np.roll(xm, 1, axis=1), None)}
                for initial, th in (('truth', ttspin.theta(rho)), ('mix', ttspin.theta(mixed))):
                    for mode, (op, om) in zip(MODES, ((yes, yes), (~hadPlus, hadPlus), (~yes, ~yes))):
                        lam, c = ttspin.witness(th, ttspin.measurable(op, om))
                        w = np.sum(c.reshape(-1, 81) * x.T, axis=1)
                        h = np.where(lam < 0, -lam / np.maximum(ttspin.witnessVariance(c, th, T), 1e-300), 0.0)
                        cols = np.array([np.ones(len(w)), lam, w, w ** 2, h, h * lam, h * w, (h * w) ** 2])
                        for b, m in masks.items():
                            wit[(initial, mode, b)] += cols[:, m].sum(axis=1)
                        if initial != 'mix':
                            continue
                        sa, sb, low = ttspin.tightProduct(ttspin.witnessOperator(c), rng, starts=3, iterations=25)
                        drawn['a'] = (duals(np.einsum('ni,nj->nij', sa, sa.conj())),
                                      duals(np.einsum('ni,nj->nij', sb, sb.conj())), low)
                        had = np.where(hadPlus[:, None, None], rank2[None, :, None], rank2[None, None, :])
                        for kind, (g1, g2, e) in drawn.items():
                            wc = np.einsum('an,nab,bn->n', g1, c, g2)
                            shift = 0.05 * np.einsum('an,nab,bn->n', g1, c * had, g2)
                            e = np.zeros(len(wc)) if e is None else e if e.ndim == 1 else np.einsum('nab,nab->n', c, e)
                            cols = np.array([np.ones(len(wc)), wc, wc ** 2, shift, shift ** 2, e, (wc - e) ** 2])
                            for b, m in masks.items():
                                control[(kind, mode, b)] += cols[:, m].sum(axis=1)
    out = {'%s|%s|%s' % (f, b, k): v for (f, b), s in acc.items() for k, v in s.items()}
    out.update({'witness|%s|%s|%s' % k: v for k, v in wit.items()})
    out.update({'control|%s|%s|%s' % k: v for k, v in control.items()})
    np.savez_compressed(a.out, **(out if a.sums else finish(out)))


def finish(sums):
    """The output of the module docstring from summed job contents."""
    done = ('witness', 'control')
    out = {k: v for k, v in sums.items() if k.startswith(done)}
    for key in {k.rsplit('|', 1)[0] for k in sums if not k.startswith(done)}:
        n = max(int(sums[key + '|n']), 1)
        mean = sums[key + '|sx'] / n
        out[key + '|n'], out[key + '|theta'] = sums[key + '|n'], mean.reshape(9, 9)
        out[key + '|cov'] = (sums[key + '|sxx'] / n - np.outer(mean, mean)) / n
        out[key + '|rho'] = sums[key + '|rho'] / n
    return out


def merge(out, parts):
    total = {}
    for fn in parts:
        d = np.load(fn)
        for k in d.files:
            total[k] = total.get(k, 0) + d[k]
    np.savez_compressed(out, **finish(total))


if __name__ == '__main__':
    main()
