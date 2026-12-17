"""WP3 E known answer (planning/wp3.md, E; review item 11 of reviews/20261216-wp3-design.md): the inclusive shift of the
hard-process truth set rebuilt from the bins of a binned read, against the inclusive shift of the same read.

Per bin b the read fitted the variation's mean m_b^v of the truth harmonics with the nominal's response model m_b(t)
at the bin's r_gen; with as many harmonics as free parameters the fit is exact, so m_b^v = m_b(r_b + shift_b). The
inclusive mean is the yield-weighted mean of the bin means, m^v = sum_b s_b^v m_b^v (s_b^v: the variation's share of
the selected yield), and the inclusive fit solves m(t) = m^v with the inclusive model. The rebuilt shift equals the
read's inclusive shift to the fit tolerance when the bins partition the range and every bin's shift is that of its
rows. Reported next to it: the event-share combination sum_b s_b^0 shift_b and its difference to the inclusive shift
(nonzero by the bins' responses and the migration of the shares), and the inverse-variance combination. The bin
variable is recomputed here from the LHE four-vectors (not with the read's code). Planted defects (--defect, which
must fail): 'nominalShares' (s^0 for s^v), 'swap' (the shifts of the first two bins exchanged), 'drop' (the last
bin left out).

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol); the
same VPOL_QUICK as the read. Inputs: the read's --out JSON (resolvedRead.py, or pairBenchmark.py with --bins) and the
records of its samples. Usage:
    python3 binningCheck.py resolved|boosted <read.json> [--defect D] [--out check.json]
Output: per variation and parameter the inclusive shift, the rebuilt one and their difference, the event-share and
inverse-variance combinations; with --out as JSON.
"""
import argparse
import json

import numpy as np

import lheTruth
import pairBenchmark as pb
import records as rec
from bvana import polar

TRUTH = 'truth set: hard-process harmonics'
EVEN = list(polar.EVEN)


def lheValues(sample):
    """pT, eta, |y| of the LHE hadronic W and m(tt) per row of the LHE record (own formulas: an independent check of
    the read's bin variable)."""
    lhe = rec.readNpz(sample + '_lhe.npz', ['%s_%s' % (p, c) for p in ('Wh', 'th', 'tl') for c in ('E', 'px', 'py',
                                                                                                    'pz')])
    W = lheTruth.p4(lhe, 'Wh')
    T = lheTruth.p4(lhe, 'th') + lheTruth.p4(lhe, 'tl')
    pt = np.sqrt(W[1] ** 2 + W[2] ** 2)
    return {'hp_pt': pt, 'eta': np.arcsinh(W[3] / pt), 'hp_absy': np.abs(np.arctanh(W[3] / W[0])),
            'hp_mtt': np.sqrt(np.maximum(T[0] ** 2 - (T[1:] ** 2).sum(axis=0), 0))}


def rows(category, sample, psWeights=()):
    """Rows of the read's candidates with the true angles, w, lheRow, tt_lheId (and ps_<name>)."""
    if category == 'resolved':
        import resolved
        d = resolved.load(sample, psWeights=psWeights)
        d = {k: d[k] for k in ('thetaStar', 'phiStar', 'w', 'lheRow', 'tt_lheId') + tuple('ps_' + n for n in psWeights)}
        v = lheValues(sample)
        d['inRange'] = np.abs(v['eta'][d['lheRow']]) < 2.4
    else:
        d, _ = pb.loadSet(sample)
        d['inRange'] = pb.baseSelection(d)
        v = lheValues(sample)
    d['values'] = v
    return d


def binKeys(res, category):
    """[(bin label, lo, hi)] of the read in its order, the whole range last."""
    if category == 'resolved':
        return [(lab, *b['range']) for lab, b in res['_bins'].items()]
    out = []
    for key in res:
        if key.endswith(' | ' + TRUTH):
            lab = key.split(' | ')[0]
            lo, hi = lab.split(' ')[1].split('-')
            out.append((lab, float(lo), float(hi)))
    return out


def rGenOf(res, category, lab):
    return np.array(res['_bins'][lab]['rGen'] if category == 'resolved' else res[lab + ' | ' + TRUTH]['rGen'])


def check(res, category, var, defect=None):
    inputs = res['_inputs'] if category == 'resolved' else None
    nominal = inputs['nominal'] if inputs else res['_sample']
    bins = binKeys(res, category)
    *parts, whole = bins
    variations = list(res[whole[0] + ' | ' + TRUTH]['shift'])
    weights = [v[2:] for v in variations if v.startswith('w:')]
    d = rows(category, nominal, weights)
    x = d['values'][var][d['lheRow']]
    out = {}
    for v in variations:
        if '@' in v:
            continue        # plants: the bins and the inclusive range are reweighted with different r_gen
        if v.startswith('w:'):
            dv, xv = dict(d, w=d['w'] * d['ps_' + v[2:]]), x
            inN = inV = np.ones(len(d['w']), bool)
        else:
            dv = rows(category, v)
            xv = dv['values'][var][dv['lheRow']]
            both, _ = pb.commonEvents(nominal, v)
            inN, inV = np.isin(d['tt_lheId'], both), np.isin(dv['tt_lheId'], both)
        th = pb.harmonics(d['thetaStar'], d['phiStar'])
        models, shares0, sharesV, shifts, sig = [], [], [], [], []
        for lab, lo, hi in bins:
            k = d['inRange'] & inN & (x >= lo) & (x < hi)
            kv = dv['inRange'] & inV & (xv >= lo) & (xv < hi)
            r = rGenOf(res, category, lab)
            resp = polar.responseMatrix(th[:, k], d['thetaStar'][k], d['phiStar'][k], np.ones(k.sum()), r, d['w'][k])
            row = res[lab + ' | ' + TRUTH]
            models.append((resp, polar.paramsToTheta(r)))
            shares0.append(d['w'][k].sum())
            sharesV.append(dv['w'][kv].sum())
            shifts.append(np.array([row['shift'][v][p] for p in EVEN]))
            sig.append(np.array([row['shiftSigma'][v][p] for p in EVEN]))
        s0 = np.array(shares0[:-1]) / sum(shares0[:-1])
        sv = np.array(sharesV[:-1]) / sum(sharesV[:-1])
        binShifts = list(shifts[:-1])
        use = list(range(len(parts)))
        if defect == 'nominalShares':
            sv = s0
        elif defect == 'swap':
            binShifts[0], binShifts[1] = binShifts[1], binShifts[0]
        elif defect == 'drop':
            use = use[:-1]
        mv = 0
        for i in use:
            resp, t0 = models[i]
            t = t0.copy()
            t[:5] += binShifts[i]
            mv = mv + sv[i] * resp.mean(t)
        mv = mv / sv[use].sum()
        resp, t0 = models[-1]
        rebuilt = polar.fitFixed(mv, np.eye(5), resp, EVEN, t0)[0] - t0[:5]
        incl = shifts[-1]
        share = (s0[:, None] * np.array(shifts[:-1])).sum(axis=0)
        iv = (np.array(shifts[:-1]) / np.array(sig[:-1]) ** 2).sum(axis=0) / (1 / np.array(sig[:-1]) ** 2).sum(axis=0)
        out[v] = {'inclusive': dict(zip(EVEN, incl.tolist())), 'rebuilt': dict(zip(EVEN, rebuilt.tolist())),
                  'rebuiltMinusInclusive': dict(zip(EVEN, (rebuilt - incl).tolist())),
                  'eventShare': dict(zip(EVEN, share.tolist())),
                  'inclusiveMinusEventShare': dict(zip(EVEN, (incl - share).tolist())),
                  'inverseVariance': dict(zip(EVEN, iv.tolist())), 'inclusiveSigma': dict(zip(EVEN, sig[-1].tolist())),
                  'sharesNominal': s0.tolist(), 'sharesVariation': sv.tolist()}
        print('%-14s %-10s %s' % (v, 'incl', ' '.join('%+.6f' % y for y in incl)))
        print('%-14s %-10s %s' % ('', 'rebuilt', ' '.join('%+.6f' % y for y in rebuilt)))
        print('%-14s %-10s %s   (largest |diff| %.2e)' % ('', 'diff', ' '.join('%+.6f' % y for y in rebuilt - incl),
                                                           np.abs(rebuilt - incl).max()))
        print('%-14s %-10s %s' % ('', 'evShare', ' '.join('%+.6f' % y for y in share)))
        print('%-14s %-10s %s' % ('', 'invVar', ' '.join('%+.6f' % y for y in iv)))
        print('%-14s %-10s %s   shares %s -> %s' % ('', 'sigma', ' '.join('%.6f' % y for y in sig[-1]),
                                                     np.round(s0, 4).tolist(), np.round(sv, 4).tolist()))
        del dv
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('category', choices=('resolved', 'boosted'))
    ap.add_argument('read')
    ap.add_argument('--sample', help='nominal of a pairBenchmark read (its JSON does not name it)')
    ap.add_argument('--defect', choices=('nominalShares', 'swap', 'drop'))
    ap.add_argument('--out')
    a = ap.parse_args()
    with open(a.read) as f:
        res = json.load(f)
    if a.category == 'resolved':
        var = res['_inputs']['bins'][0]
    else:
        res['_sample'] = a.sample
        var = next(k for k in res if k.endswith(' | ' + TRUTH)).split(' ')[0]
    out = check(res, a.category, var, a.defect)
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(out, f)


if __name__ == '__main__':
    main()
