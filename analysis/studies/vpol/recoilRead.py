"""Per-event read of the recoil maps of the shower samples (planning/shower_production/herwig_dipole.md, WP1, WP2):
for the leptonic and the hadronic W of every tt l+jets event, the LHE (i) and shower (ii) top, W and fermion (tt and
LHE records joined by lheTruth.join), and what each map of recoilMaps predicts.

    python3 recoilRead.py events <sample> <out.npz> [--lhe <lhe sample>]
        Per event and side (lep_, had_): residuals of the fermion at (ii) against the dipole map (resD) and the pure
        boost (resB) of (i), the Gram residual of the chain (t, W, f); lab helicity theta and phi changes and the
        predicted azimuth turn of the dipole map (dphiPred = dphi_ours + dphi_W, plus pi if p_z of the W changed sign;
        0 for an untouched decay); cos theta in the top frame at (i), (ii), with the dipole or pure-boost rule on this
        sample's (ii) momenta (cD, cB), and after the production recoil alone with dipole maps (cProd, the top moved to
        its (ii) momentum, the decay untouched) or pure boosts (cProdB); the production tilt
        (recoilMaps.dipoleProductionTilt); LHE pT, eta of the W, masses, the top's recoil; the record's first W copy
        against W^(a) (dipole or pure boost of the top move) rescaled in the top frame onto its b-side mass (WfRes,
        WfResB; below 1e-5 where the b did not radiate); cos phi of the charged lepton and the down-type quark in their
        top frames (via the ttbar zero-momentum frame) at (i) and (ii). Prints a summary.
    python3 recoilRead.py ids <sample> <events npz> <lab|top> <outdir>
        The WP3 categories: LHE ids (tt lheId, not the row-based event) of the events whose hadronic W decay angle
        was kept in that frame, of the rest, of a random split of the same sizes, and all ids (categoryIds).
The summary of the events outputs is herwigDipoleSummary.py.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol); records
from EOS (records.py; VPOL_QUICK for a tenth).
"""
import argparse
import sys

import numpy as np

import lheTruth
import recoilMaps as rm
import records as rec
from bvana import spin

KIN = ('pt', 'eta', 'phi', 'mass')


def cols():
    c = ['event', 'weight', 'Wh_id', 'Wl_id']
    for p in ('Wh', 'Wl', 'th', 'tl'):
        c += ['%s_%s' % (p, k) for k in KIN]
        for d in ('d1', 'd2'):
            c += ['%s_%s%s' % (p, d, k) for k in ('Pt', 'Eta', 'Phi', 'Mass', 'Id')]
    return c


def lheCols():
    c = ['%s_%s' % (p, k) for p in ('Wh', 'Wl', 'th', 'tl', 'Wh_f', 'Wl_f') for k in ('E', 'px', 'py', 'pz')]
    return c + ['Wh_id', 'Wl_id', 'weight', 'lheIndex', 'lheChunk', 'lheEvent']


def load(sample, lheSample):
    tc = cols()
    have = set(rec.npzColumns(sample + '_tt.npz'))
    if 'lheId' in have:
        tc.append('lheId')
    tt = rec.readNpz(sample + '_tt.npz', tc)
    lc = [c for c in lheCols() if c in set(rec.npzColumns(lheSample + '_lhe.npz'))]
    lhe = rec.readNpz(lheSample + '_lhe.npz', lc)
    iL, iT = lheTruth.join(lhe, tt)
    return tt, lhe, iL, iT


def fermion(tt, iT, W):
    """(4, n) of the W's daughter with pdgId > 0 at level ii."""
    g = lambda k: tt[k][iT].astype(np.float64)  # noqa: E731
    P = lambda d: spin.p4(g('%s_%sPt' % (W, d)), g('%s_%sEta' % (W, d)), g('%s_%sPhi' % (W, d)),  # noqa: E731
                          g('%s_%sMass' % (W, d)))
    first = tt['%s_d1Id' % W][iT] > 0
    return np.where(first, P('d1'), P('d2'))


def cTop(t, W, f):
    return np.cos(spin.helicityAnglesP4(W, f, t)[0])


def cosPhi(t1, a, t2, b):
    """cos of the angle between a (in the rest frame of t1) and b (in that of t2), each top frame reached from the
    ttbar zero-momentum frame by a pure boost (the convention of the spin-correlation measurements)."""
    tt = t1 + t2
    z = lambda P: spin.boost(P, tt[1:] / tt[0])  # noqa: E731
    T1, A, T2, B = z(t1), z(a), z(t2), z(b)
    A, B = spin.boost(A, T1[1:] / T1[0])[1:], spin.boost(B, T2[1:] / T2[0])[1:]
    return np.sum(A * B, axis=0) / np.linalg.norm(A, axis=0) / np.linalg.norm(B, axis=0)


def drho(c2, c1, sel=None):
    d = -5 * (c2 ** 2 - c1 ** 2)
    if sel is not None:
        d = d[sel]
    return d.mean(), d.std() / np.sqrt(len(d)), len(d)


def categoryIds(sample, npz, frame, outdir, seed=20261216):
    """The LHE ids (tt record's lheId) of the events whose hadronic W decay angle the sample's map kept, and of the
    rest, from an `events` output: frame 'lab' (|cos theta_lab (ii) - (i)| < 1e-5) or 'top' (the same for cos
    theta*); plus a random split of the same sizes (the null) and all ids. Writes <outdir>/ids_<sample>_<part>.npz."""
    tt = rec.readNpz(sample + '_tt.npz', ['event', 'lheId'])
    q = np.load(npz)
    ev = q['event']
    pos = np.searchsorted(tt['event'], ev)
    if not np.array_equal(tt['event'][np.minimum(pos, len(tt['event']) - 1)], ev):
        raise ValueError('events of %s not in the tt record of %s' % (npz, sample))
    lhe = tt['lheId'][pos]
    a, b = (q['had_cLab1'], q['had_cLab2']) if frame == 'lab' else (q['had_c1'], q['had_c2'])
    kept = np.abs(b.astype(np.float64) - a.astype(np.float64)) < 1e-5
    rk = np.zeros(len(ev), bool)
    rk[np.random.default_rng(seed).permutation(len(ev))[:kept.sum()]] = True
    for name, s in (('kept', kept), ('changed', ~kept), ('randA', rk), ('randB', ~rk), ('all', np.ones(len(ev), bool))):
        np.savez('%s/ids_%s_%s.npz' % (outdir, sample, name), lheId=np.sort(lhe[s]))
    print('%s: %d events, %s angle kept %.4f; event != lheId in %.4f' % (sample, len(ev), frame, kept.mean(),
                                                                        np.mean(ev != lhe)))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'ids':
        return categoryIds(*sys.argv[2:6])
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('events',))
    ap.add_argument('sample')
    ap.add_argument('out')
    ap.add_argument('--lhe')
    a = ap.parse_args()
    tt, lhe, iL, iT = load(a.sample, a.lhe or a.sample)
    g = lambda k: tt[k][iT].astype(np.float64)  # noqa: E731
    L = lambda n: lheTruth.p4(lhe, n)[:, iL].astype(np.float64)  # noqa: E731
    out = {'event': tt['event'][iT]}
    vec = {}
    print('%s: %d events joined' % (a.sample, len(iT)), file=sys.stderr)
    for side, W, t in (('lep', 'Wl', 'tl'), ('had', 'Wh', 'th')):
        W1, f1, t1 = L(W), L(W + '_f'), L(t)
        W2 = spin.p4(g(W + '_pt'), g(W + '_eta'), g(W + '_phi'), g(W + '_mass'))
        t2 = spin.p4(g(t + '_pt'), g(t + '_eta'), g(t + '_phi'), g(t + '_mass'))
        f2 = fermion(tt, iT, W)
        if not np.array_equal(np.sign(lhe[W + '_id'][iL]), np.sign(tt[W + '_id'][iT])):
            raise ValueError('W charges differ')
        fD, fB = rm.dipoleCarry(f1, W1, W2), rm.pureBoostCarry(f1, W1, W2)
        wMinus = lhe[W + '_id'][iL] < 0
        # the charged lepton (leptonic side) or the down-type quark (hadronic side): f for a W-, W - f for a W+
        for lev, (WW, ff, tt_) in (('1', (W1, f1, t1)), ('2', (W2, f2, t2))):
            vec[side + lev] = (tt_, np.where(wMinus, ff, WW - ff))
        out[side + '_resD'] = rm.residual(fD, f2)
        out[side + '_resB'] = rm.residual(fB, f2)
        out[side + '_gram'] = rm.gramResidual([t1, W1, f1], [t2, W2, f2])
        th1, ph1 = spin.helicityAnglesP4(W1, f1)
        th2, ph2 = spin.helicityAnglesP4(W2, f2)
        dphiW = np.arctan2(W2[2], W2[1]) - np.arctan2(W1[2], W1[1])
        out[side + '_dthLab'] = th2 - th1
        out[side + '_dphiLab'] = np.angle(np.exp(1j * (ph2 - ph1)))
        same = np.sign(W1[3]) == np.sign(W2[3])
        # our x axis points toward the beam on the W's side: it flips by pi when p_z changes sign
        out[side + '_dphiPred'] = np.angle(np.exp(1j * (ph2 - ph1 + dphiW + np.pi * ~same)))
        out[side + '_dphiW'] = np.angle(np.exp(1j * dphiW))
        out[side + '_sameHemi'] = same
        c1, c2 = cTop(t1, W1, f1), cTop(t2, W2, f2)
        out[side + '_c1'], out[side + '_c2'] = c1, c2
        out[side + '_cD'] = cTop(t2, W2, fD)          # H1's rule on this sample's kinematics
        out[side + '_cB'] = cTop(t2, W2, fB)          # the pure boost's rule on this sample's kinematics
        # production / decay split with the dipole maps: the top moved, its decay untouched
        Wa = rm.dipoleCarry(W1, t1, t2)
        out[side + '_cProd'] = cTop(t2, Wa, rm.dipoleCarry(f1, W1, Wa))
        out[side + '_WaRes'] = rm.residual(Wa, W2)
        out[side + '_tilt'] = rm.dipoleProductionTilt(t1, W1, t2)[1]
        Wb = rm.pureBoostCarry(W1, t1, t2)
        out[side + '_cProdB'] = cTop(t2, Wb, rm.pureBoostCarry(f1, W1, Wb))
        # the record's first W copy (child of the last top): the partition point where the b did not radiate
        Wf = spin.p4(g(t + '_d2Pt'), g(t + '_d2Eta'), g(t + '_d2Phi'), g(t + '_d2Mass'))
        if not np.all(np.abs(tt[t + '_d2Id'][iT]) == 24):
            raise ValueError(t + '_d2 is not the W')
        mbF = np.sqrt(np.maximum(rm.mass2(t2 - Wf), 0))
        out[side + '_mbFirst'] = mbF
        out[side + '_WfRes'] = rm.residual(rm.rescaleInRest(Wa, t2, mbF), Wf)
        out[side + '_WfResB'] = rm.residual(rm.rescaleInRest(Wb, t2, mbF), Wf)
        out[side + '_cLabProdD'] = np.cos(spin.helicityAnglesP4(Wa, rm.dipoleCarry(f1, W1, Wa))[0])
        out[side + '_cLabProdB'] = np.cos(spin.helicityAnglesP4(Wb, rm.pureBoostCarry(f1, W1, Wb))[0])
        out[side + '_ptW1'] = np.hypot(W1[1], W1[2])
        out[side + '_etaW1'] = np.arcsinh(W1[3] / np.hypot(W1[1], W1[2]))
        out[side + '_dtop'] = np.abs(t2 - t1).max(axis=0)
        out[side + '_mt1'] = np.sqrt(rm.mass2(t1))
        out[side + '_mW1'] = np.sqrt(rm.mass2(W1))
        out[side + '_mbX'] = np.sqrt(np.maximum(rm.mass2(t2 - W2), 0))
        out[side + '_cLab1'], out[side + '_cLab2'] = np.cos(th1), np.cos(th2)
    for lev in ('1', '2'):
        (tl_, l_), (th_, d_) = vec['lep' + lev], vec['had' + lev]
        out['cosphi' + lev] = cosPhi(tl_, l_, th_, d_)
    np.savez_compressed(a.out, **{k: v.astype(np.float32) if v.dtype == np.float64 else v
                                  for k, v in out.items()})
    d = out['cosphi2'] - out['cosphi1']
    mtt = np.sqrt(rm.mass2(vec['lep1'][0] + vec['had1'][0]))
    for lab, sel in (('all', np.ones(len(d), bool)), ('m_tt < 380', mtt < 380)):
        print('cos phi (lepton, down-type quark; top frames via ttbar ZMF): level i %.5f, ii - i %+.5f +- %.5f '
              '(%s, %d)' % (
            out['cosphi1'][sel].mean(), d[sel].mean(), d[sel].std() / np.sqrt(sel.sum()), lab, sel.sum()))
    for side in ('lep', 'had'):
        n = len(out['event'])
        sel = np.ones(n, bool) if side == 'lep' else (out['had_ptW1'] >= 200) & (out['had_ptW1'] < 450) & \
            (np.abs(out['had_etaW1']) < 2.4)
        print('== %s (%d events%s)' % (side, sel.sum(), '' if side == 'lep' else ', window'))
        for k in ('resD', 'resB', 'gram'):
            x = out[side + '_' + k][sel]
            print('  %-5s median %.1e  q99 %.1e  below 1e-5 %.4f  below 1e-3 %.4f' % (
                k, np.median(x), np.quantile(x, 0.99), (x < 1e-5).mean(), (x < 1e-3).mean()))
        sh = sel & (out[side + '_resD'] < 1e-5)
        if sh.any():
            print('  D-events: |dphi_ours + dphi_W| median %.1e q99 %.1e; |dphi_ours| median %.1e; |dth_lab| q99 '
                  '%.1e' % (
                np.median(np.abs(out[side + '_dphiPred'][sh])), np.quantile(np.abs(out[side + '_dphiPred'][sh]), 0.99),
                np.median(np.abs(out[side + '_dphiLab'][sh])), np.quantile(np.abs(out[side + '_dthLab'][sh]), 0.99)))
        c1 = out[side + '_c1']
        for lab, c in (('actual', out[side + '_c2']), ('D rule', out[side + '_cD']), ('B rule', out[side + '_cB']),
                       ('prod only (D maps)', out[side + '_cProd']), ('prod only (B maps)', out[side + '_cProdB'])):
            m, e, k = drho(c, c1, sel)
            print('  top frame rho00 ii-i %-20s %+.5f +- %.5f (%d)' % (lab, m, e, k))
        m, e, k = drho(out[side + '_cLab2'], out[side + '_cLab1'], sel)
        print('  lab frame rho00 ii-i actual %+.5f +- %.5f' % (m, e))
        for lab in ('D', 'B'):
            m, e, k = drho(out[side + '_cLabProd' + lab], out[side + '_cLab1'], sel)
            print('  lab frame rho00 ii-i prod only (%s maps) %+.5f +- %.5f' % (lab, m, e))
        m, e, k = drho(out[side + '_cLab2'], out[side + '_cLab1'], sel & (out[side + '_gram'] < 1e-5))
        print('  lab frame rho00 ii-i, events whose chain Gram matrix is kept (1e-5): %+.5f +- %.5f (%d)' % (m, e, k))
        mb = out[side + '_mbX']
        floor = sel & (np.abs(mb - np.quantile(mb[sel], 0.01)) < 0.01)
        for k in ('WfRes', 'WfResB'):
            x = out[side + '_' + k][floor]
            print('  floor events (%.4f): first W copy = W^(a) rescaled (%s) below 1e-5 %.4f, median %.1e' % (
                floor.sum() / sel.sum(), 'dipole' if k == 'WfRes' else 'pure boost', (x < 1e-5).mean(), np.median(x)))
        x = out[side + '_dtop'][sel]
        print('  max|t_ii - t_i| median %.1f GeV, mean %.1f; m_bX median %.2f; W_a = W_ii (1e-5) %.3f' % (
            np.median(x), x.mean(), np.median(out[side + '_mbX'][sel]), (out[side + '_WaRes'][sel] < 1e-5).mean()))


if __name__ == '__main__':
    main()
