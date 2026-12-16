"""Single-W decay angles of tt l+jets at the hard-process level against LO with the b mass, per sample: the eight
spin parameters (polar.THETA) of the W+ and the W- in the top frame (z along the W in the top rest frame) and in the
helicity frame of the laboratory (ttspin.frameTriads 'top', 'lab'), rho_00, the wrong-helicity population (rho_++
of the W+, rho_-- of the W-) and 2<cos theta> (the dominant minus the wrong population), and the Legendre moments
l = 3..8 of cos theta in the top frame, which vanish for any spin-1 state. The LO state of each W is the diagonal
of ttspin.wHelicityFractions at the event's top, W and b masses (b = top - W) in the top frame, rotated into the
other frame; LO tops are unpolarised. Errors from the scatter of the per-sample means of measured minus LO, with the
per-event error beside them.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Usage:
    python3 singleW.py <sums.npz> <sample>_lhe.npz [...]          per-sample sums of the records of lheTruth.py
    python3 singleW.py --report <sums.npz> [--group NAME=REGEX ...] [--witness <wwState job sums> ...]
The first form writes, per record and frame, '<sample>|<frame>|<key>' for key n (events), sv, slo, slo0, syy (sums of
the per-event vector v of the measured estimators, of its LO with the b mass and with a massless b, and of the outer
product of v - LO), each weighted by the event weight 'weight', and n2, sy2, syy2
(the same with the squared weight, for the error); v is (theta of the W+, theta of the W-) and in the top frame also
(P_3..P_8 of the W+, of the W-); frame 'role' is the top frame ordered by role (the hadronic W, the leptonic W, then
their Legendre moments); and '<sample>|dupkey' a hash of each event's top momenta for the duplicate check. The
report prints all samples and each group of sample names; with --witness (per-sample sums of wwState.py --sums) also the witness statistics with
their per-sample scatter.
"""
import argparse
import os
import re
import hashlib

import numpy as np
from numpy.polynomial import legendre

from bvana import joint, polar, ttspin

import lheTruth
import wwState

CHUNK = 100000
FRAMES = ('top', 'lab')
LMAX = 8
IDX = {k: i for i, k in enumerate(polar.THETA)}


def mass(P):
    return np.sqrt(np.maximum(P[0] ** 2 - np.sum(P[1:] ** 2, axis=0), 0))


def loTheta(F, D):
    """THETA (8, n) of the W state diag(F) (F (3, n), helicities +1, 0, -1) in the top triad rotated by D (n, 3, 3)."""
    rho = np.einsum('nij,jn,nkj->nik', D, F + 0j, np.conj(D))
    r = np.array([rho[:, 0, 0].real, rho[:, 1, 1].real, rho[:, 2, 2].real, rho[:, 0, 1].real, rho[:, 0, 1].imag,
                  rho[:, 0, 2].real, rho[:, 0, 2].imag, rho[:, 1, 2].real, rho[:, 1, 2].imag])
    return polar.paramsToTheta(r)


def accumulate(s, v, lo_, lo0, w):
    """Adds the weighted sums of one block (K, n) of estimators v, their LO values lo_ and lo0 to s."""
    y = v - lo_
    for k, x in (('n', w.sum()), ('sv', v @ w), ('slo', lo_ @ w), ('slo0', lo0 @ w), ('syy', (y * w) @ y.T),
                 ('n2', w @ w), ('sy2', y @ (w * w)), ('syy2', (y * (w * w)) @ y.T)):
        s[k] = s.get(k, 0) + x


def byRole(x, hadPlus):
    """Top-frame rows (theta W+, theta W-, P_l W+, P_l W-) reordered per event as (hadronic W, leptonic W) for both
    blocks."""
    h = np.asarray(hadPlus, bool)
    th = np.where(h, x[:8], x[8:16]), np.where(h, x[8:16], x[:8])
    pl = np.where(h, x[16:22], x[22:28]), np.where(h, x[22:28], x[16:22])
    return np.concatenate(th + pl)


def frameSums(d, name):
    """The sums '<name>|<frame>|<key>' of the first usage form for the loaded record columns d (an NpzFile or a dict of
    arrays: the parts of lheTruth.PARTS, Wh_id, in1_id, in2_id, weight), without the dupkey."""
    n = len(d['weight'])
    acc = {}
    for lo in range(0, n, CHUNK):
        sl = slice(lo, min(lo + CHUNK, n))
        top, antitop, Wp, Wm, fp, fm, _, hadPlus = wwState.events(d, sl)
        kin = ttspin.kinematics(top, antitop, Wp, Wm, fp, fm)
        t0 = ttspin.frameTriads(kin, 'top')
        F, F0 = [], []
        for t, W in ((top, Wp), (antitop, Wm)):
            F.append(ttspin.wHelicityFractions(mass(t), mass(W), mass(t - W)))
            F0.append(ttspin.wHelicityFractions(mass(t), mass(W)))
        # the W- of the antitop: the wrong helicity is -1
        F[1], F0[1] = F[1][::-1], F0[1][::-1]
        for f in FRAMES:
            tr = ttspin.frameTriads(kin, f)
            v, lo_, lo0 = [], [], []
            for key, i in (('p', 0), ('m', 1)):
                th, ph = ttspin.angles(kin[key]['f'], tr[i])
                v.append(joint.dualFunctions(th, ph, 1.0)[1:])
                D = ttspin.rotation(t0[i], tr[i])
                lo_.append(loTheta(F[i], D))
                lo0.append(loTheta(F0[i], D))
            if f == 'top':
                for key, i in (('p', 0), ('m', 1)):
                    c = np.cos(ttspin.angles(kin[key]['f'], tr[i])[0])
                    v.append(np.array([legendre.legval(c, np.eye(LMAX + 1)[l]) for l in range(3, LMAX + 1)]))
                    lo_.append(np.zeros_like(v[-1]))
                    lo0.append(np.zeros_like(v[-1]))
            v, lo_, lo0 = np.concatenate(v), np.concatenate(lo_), np.concatenate(lo0)
            w = d['weight'][sl].astype(float)
            accumulate(acc.setdefault(f, {}), v, lo_, lo0, w)
            if f == 'top':
                accumulate(acc.setdefault('role', {}), *(byRole(x, hadPlus) for x in (v, lo_, lo0)), w)
    return {'%s|%s|%s' % (name, f, k): np.asarray(x) for f, s in acc.items() for k, x in s.items()}


def sampleSums(fn):
    d = np.load(fn)
    name = os.path.basename(fn).replace('_lhe.npz', '')
    out = frameSums(d, name)
    mom = np.stack([d['th_px'], d['th_py'], d['th_pz'], d['tl_px'], d['tl_py'], d['tl_pz']], axis=1)
    out[name + '|dupkey'] = np.array([int.from_bytes(hashlib.blake2b(r.tobytes(), digest_size=8).digest(), 'little')
                                      for r in mom], dtype=np.uint64)
    return out


def derived(nW=8):
    """Rows (names, L) of the derived quantities as linear maps of theta (W+ first, then W-): rho_00, the
    wrong-helicity population, 2<cos theta> signed so that the dominant helicity counts positive."""
    names, rows = [], []
    for w, sgn in (('W+', 1), ('W-', -1)):
        off = 0 if w == 'W+' else nW
        r00, dl = np.zeros(2 * nW), np.zeros(2 * nW)
        r00[off + IDX['rho_00']], dl[off + IDX['Delta']] = 1, 1
        # Delta = rho_++ - rho_--: W+ wrong = rho_++ = (1 - rho_00 + Delta)/2; W- wrong = rho_-- = (1 - rho_00 - Delta)/2
        names += ['%s rho_00' % w, '%s rho_wrong' % w, '%s 2<cos>' % w]
        rows += [r00, (-r00 + sgn * dl) / 2, -sgn * dl]
    L = np.array(rows)
    both = (L[:3] + L[3:]) / 2
    return names + ['both rho_00', 'both rho_wrong', 'both 2<cos>'], np.vstack([L, both]), [0, 0.5, 0] * 3


def pooled(sums, samples, frame):
    """(N, mean v, mean LO, mean LO0, per-event cov of mean(v - LO), per-sample means of v - LO (k, K), counts)."""
    g = lambda s, k: sums['%s|%s|%s' % (s, frame, k)]
    n = np.array([g(s, 'n') for s in samples], float)
    N = n.sum()
    sv, slo, slo0, syy = [sum(g(s, k) for s in samples) for k in ('sv', 'slo', 'slo0', 'syy')]
    ybar = (sv - slo) / N
    if all('%s|%s|syy2' % (s, frame) in sums.files for s in samples):
        # error of a weighted mean: sum w^2 (y - ybar)(y - ybar)^T / (sum w)^2
        n2, sy2, syy2 = [sum(g(s, k) for s in samples) for k in ('n2', 'sy2', 'syy2')]
        cov = (syy2 - np.outer(ybar, sy2) - np.outer(sy2, ybar) + n2 * np.outer(ybar, ybar)) / N ** 2
    else:
        cov = (syy / N - np.outer(ybar, ybar)) / N
    per = np.array([(g(s, 'sv') - g(s, 'slo')) / g(s, 'n') for s in samples])
    return N, sv / N, slo / N, slo0 / N, cov, per, n


def scatterCov(per, n):
    """Covariance of the pooled mean from the scatter of per-sample means (k, K) with counts n."""
    N = n.sum()
    mean = n @ per / N
    dev = per - mean
    return (dev.T * n) @ dev / (len(n) - 1) / N


def chi2(x, C):
    from scipy.stats import chi2 as dist
    val = float(x @ np.linalg.solve(C, x))
    return val, len(x), float(dist.sf(val, len(x)))


def ruleChi2(sums, samples):
    """Statistics of the production's stopping rule against LO, per-event covariance; {name: (chi2, dof, p)}.
    'selected' (needs the 'role' sums), a null under a selection on the direction of one W (the hadronic one, as the
    W filter) and nothing on the other side: the hadronic W's 8 top-frame parameters (its top is unpolarised, since
    nothing selects on the leptonic side), the leptonic W's rho_00 and Delta (its top is polarised through the spin
    correlation, which leaves them unchanged once its W direction is integrated over) and the Legendre moments
    l = 3..8 of both (zero for any spin-1 state); 22 dof. A cut on both W directions breaks it. 'top' (all 16
    parameters and the Legendre moments) and 'lab' (16 parameters) are nulls only for unpolarised tops, i.e. without
    selection."""
    out = {}
    if all('%s|role|n' % s in sums.files for s in samples):
        N, v, lo, _, cov, _, _ = pooled(sums, samples, 'role')
        x = v - lo
        idx = np.r_[np.arange(8), [8 + IDX['rho_00'], 8 + IDX['Delta']], np.arange(16, len(x))]
        out['selected'] = chi2(x[idx], cov[np.ix_(idx, idx)])
    N, v, lo, _, cov, _, _ = pooled(sums, samples, 'top')
    out['top'] = chi2(v - lo, cov)
    N, v, lo, _, cov, _, _ = pooled(sums, samples, 'lab')
    out['lab'] = chi2((v - lo)[:16], cov[:16, :16])
    return out


def report(sums, groups, witness):
    samples = sorted({k.split('|')[0] for k in sums.files}, key=lambda s: [int(x) if x.isdigit() else x
                                                                       for x in re.split(r'(\d+)', s)])
    keys = np.concatenate([sums[s + '|dupkey'] for s in samples])
    print('samples: %d, events: %d, top-momentum hashes seen more than once: %d (expected for no duplicates: %.1f)' % (
        len(samples), len(keys), len(keys) - len(np.unique(keys)), len(keys) ** 2 / 2 / 2 ** 64))
    names, L, const = derived()
    for gname, rx in [('all', '.')] + groups:
        sel = [s for s in samples if re.search(rx, s)]
        if not sel:
            continue
        print('\n===== %s: %d samples (%s .. %s)' % (gname, len(sel), sel[0], sel[-1]))
        N, v, lo, lo0, cov, per, n = pooled(sums, sel, 'top')
        sc = scatterCov(per, n) if len(sel) > 2 else cov
        print('events %d; per sample %s' % (N, ' '.join('%d' % x for x in n)))
        print('%-16s %10s %10s %10s %10s %18s %7s %7s' % ('quantity', 'measured', 'LO(mb)', 'LO(mb=0)', 'meas-LO',
                                                              'err scatter/event', 'pull', 'pull0'))
        for name, row, c in zip(names, L, const):
            m, p, p0 = c + row @ v[:16], c + row @ lo[:16], c + row @ lo0[:16]
            e, es = np.sqrt(row @ cov[:16, :16] @ row), np.sqrt(row @ sc[:16, :16] @ row)
            print('%-16s %10.5f %10.5f %10.5f %+10.5f %9.5f/%8.5f %+7.1f %+7.1f' % (name, m, p, p0, m - p, es, e,
                                                                                   (m - p) / es, (m - p0) / es))
        if len(sel) > 2:
            wr = per[:, :16] @ L[-2].T
            print('both rho_wrong per sample: ' + ' '.join('%+.4f' % x for x in wr))
            r0 = per[:, :16] @ L[-3].T
            print('both rho_00 - LO per sample: ' + ' '.join('%+.4f' % x for x in r0))
        for frame in FRAMES:
            N, v, lo, lo0, cov, per, n = pooled(sums, sel, frame)
            sc = scatterCov(per, n) if len(sel) > 2 else cov
            print('-- %s frame, 16 single-W parameters' % frame)
            for w, off in (('W+', 0), ('W-', 8)):
                print('   %s ' % w + ' '.join('%s %+.4f [%+.4f|%+.4f] (%+.1f)' % (
                    polar.THETA[a], v[off + a], lo[off + a], lo0[off + a],
                    (v[off + a] - lo[off + a]) / np.sqrt(sc[off + a, off + a])) for a in range(8)))
            for tag, ref in (('LO(mb)', lo), ('LO(mb=0)', lo0)):
                x = v[:16] - ref[:16]
                print('   chi2 vs %s: per-event cov %.1f/%d (p %.3f); scatter diag %.1f; scatter/event error ratio '
                      '%.2f (median)' % ((tag,) + chi2(x, cov[:16, :16]) + (float(np.sum(x ** 2 / np.diag(sc)[:16])),
                                                                             float(np.median(np.sqrt(np.diag(sc)[:16] / np.diag(cov)[:16]))))))
            if frame == 'top':
                k = 2 * (LMAX - 2)
                x = v[16:16 + k]
                print('-- top frame, Legendre l = 3..%d (W+, then W-): ' % LMAX + ' '.join(
                    '%+.5f(%+.1f)' % (a, a / np.sqrt(sc[16 + i, 16 + i])) for i, a in enumerate(x)))
                print('   chi2 per-event cov %.1f/%d (p %.3f)' % chi2(x, cov[16:16 + k, 16:16 + k]))
        print('-- stopping-rule statistics against LO: ' + '; '.join(
            '%s %.1f/%d (p %.4f)' % ((k,) + v) for k, v in ruleChi2(sums, sel).items()))
        if witness:
            witnessReport([w for w in witness if any(os.path.basename(w) == s + '.npz' for s in sel)])


def witnessReport(files):
    """Witness statistics of the summed wwState job files, with the per-sample scatter of the weighted ones."""
    if not files:
        return
    parts = [np.load(f) for f in files]
    print('-- witness, %d samples' % len(parts))
    for b in ('all', 'mtt<400'):
        for mode in ('full', 'leptonic', 'none'):
            row = []
            for ini in ('truth', 'mix'):
                key = 'witness|%s|%s|%s' % (ini, mode, b)
                n, sl, sw, sww, sh, shl, shw, shw2 = sum(p[key] for p in parts)
                m, e = sw / n, np.sqrt((sww / n - (sw / n) ** 2) / n)
                mw, pw, ew = shw / sh, shl / sh, np.sqrt(shw2) / sh
                per = np.array([[(p[key][6] - p[key][5]) / p[key][4], np.sqrt(p[key][7]) / p[key][4]] for p in parts])
                wt = 1 / per[:, 1] ** 2
                dbar = wt @ per[:, 0] / wt.sum()
                c2 = float(np.sum(wt * (per[:, 0] - dbar) ** 2))
                row.append('%s unw %+.4f vs %+.4f +- %.4f (%+.1f) | wtd %+.4f vs %+.4f +- %.4f (%+.1f; %.0f sig; '
                           'sample chi2 %.1f/%d)' % (ini, m, sl / n, e, (m - sl / n) / e, mw, pw, ew, (mw - pw) / ew,
                                                    -mw / ew, c2, len(parts) - 1))
            print('   %-8s %-8s n=%d  ' % (b, mode, n) + ' || '.join(row))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', nargs='?')
    ap.add_argument('records', nargs='*')
    ap.add_argument('--report', default=None)
    ap.add_argument('--group', action='append', default=[])
    ap.add_argument('--witness', nargs='*', default=[])
    a = ap.parse_args()
    if a.report:
        return report(np.load(a.report), [tuple(g.split('=', 1)) for g in a.group], a.witness)
    out = {}
    for fn in a.records:
        print(fn, flush=True)
        out.update(sampleSums(fn))
    np.savez_compressed(a.out, **out)


if __name__ == '__main__':
    main()
