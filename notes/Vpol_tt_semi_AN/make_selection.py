"""Event selection, purity and jets not from the hadronic W in tt l+jets, at generator level: the leading AK8 jet, with
optional jet-mass windows; signal = jets of the hadronic W (vpolcommon.bosonJets), background = non-W leading jets of
TTsemi and leading jets of W(l nu)+jet (vpolcommon.BACKGROUNDS). Only rho_00 is used (an even parameter), so the two W
charges are pooled.

For each selection: yields per vpolcommon.LUMI = 100 fb^-1 (LO cross sections, generator level), purity, the shift of the signal's true rho_00 caused by the selection,
the statistical precision on rho_00 without and with background subtraction (covariance of the signal mean
(S+B)/S^2 times the per-jet covariance of the mixture), the rho_00 a background-only sample would give (pseudo-rho),
and the rho_00 shift from the background model: the background estimator means varied by the FSR scale (factor 2,
shower weights) and by replacing them with those of another background sample of a different quark/gluon mix.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi_jets.npz, _truth.npz,
Wj_jets.npz.
Outputs: selection_table.tex, numbers_selection.tex.
"""
import numpy as np

import anNumbers
import vpolcommon as vc
from bvana import polar, spin

AXIS, SET = 'jet', 'all'
EST = ['P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin']
WINDOWS = [('none', None, None), ('$m_{\\mathrm{SD}}$ 65--105', 'jet_sdMass', (65, 105)),
           ('$m$ 65--105', 'jet_mass', (65, 105))]
PT = [(200, 450), (450, np.inf)]


def g(d, k):
    return np.array([d['%s_%s_%s' % (AXIS, SET, e)][k] for e in EST])


def rows(ch, d, lo, hi, window, ptKey='jet_pt'):
    """Leading jets in the channel selection with lo <= d[ptKey] < hi (boson jets: the true V pT, the bin of their
    production-rho reference; other jets: the jet pT) and the mass window."""
    k = vc.channelSelection(ch, d) & (d['jetIdx'] == 0) & (d[ptKey] >= lo) & (d[ptKey] < hi)
    if window[1] is not None:
        k &= (d[window[1]] >= window[2][0]) & (d[window[1]] < window[2][1])
    return k & np.all(np.isfinite(g(d, slice(None))), axis=0)


def weightedCov(x, w):
    m = (x * w).sum(axis=1) / w.sum()
    dx = x - m[:, None]
    return m, (dx * w) @ dx.T / w.sum()


def sigma(resp, t, cov):
    """Standard deviations of the five even parameters (odd ones fixed) for a covariance `cov` of the means."""
    return np.sqrt(np.diag(polar.projectedCov(resp, t, cov, polar.EVEN)))


def psWeightIndex(sample, name):
    names = vc.meta(sample)['psWeightNames']
    return names.index(name)


def main():
    out, numbers = [], {}
    for ch in vc.available('jets'):
        sig = vc.loadChannel(ch, 'jets')
        tru = vc.loadChannel(ch, 'truth')
        bkgs = {b: vc.loadSample(b) for b in vc.BACKGROUNDS[ch]}
        bkgs = {b: x for b, x in bkgs.items() if x is not None}
        for lo, hi in PT:
            ref = None
            rGen = vc.productionRho(ch, tru, lo, hi)[0]
            tGen = polar.paramsToTheta(rGen)
            for window in WINDOWS:
                wname = window[0]
                bos = rows(ch, sig, lo, hi, window, 'V_pt') & vc.bosonJets(ch, sig)
                non = rows(ch, sig, lo, hi, window) & ~vc.bosonJets(ch, sig)
                S, Bn = sig['w'][bos].sum(), sig['w'][non].sum()
                if bos.sum() < 1000:
                    continue
                r = spin.extract(sig['thetaStar'][bos], sig['phiStar'][bos], sig['pMinus'][bos], sig['w'][bos])[0]
                rho00 = r[1]
                if ref is None:
                    ref = rho00
                resp = polar.responseMatrix(g(sig, bos), sig['thetaStar'][bos], sig['phiStar'][bos],
                                            sig['pMinus'][bos], rGen, sig['w'][bos])
                J = np.linalg.pinv(resp.jacobian(tGen)[:, :5])
                mS, cS = weightedCov(g(sig, bos), sig['w'][bos])
                parts = [(g(sig, non), sig['w'][non])]
                Bs, means = {}, {}
                for b, db in bkgs.items():
                    kb = rows(ch, db, lo, hi, window)
                    Bs[b] = db['w'][kb].sum()
                    parts.append((g(db, kb), db['w'][kb]))
                    if kb.sum() > 50:
                        means[b] = (db, kb)
                B = Bn + sum(Bs.values())
                allg = np.concatenate([g(sig, bos)] + [p[0] for p in parts], axis=1)
                allw = np.concatenate([sig['w'][bos]] + [p[1] for p in parts])
                _, cT = weightedCov(allg, allw)
                sS = sigma(resp, tGen, cS / S)[0]
                sSB = sigma(resp, tGen, cT * (S + B) / S ** 2)[0]
                # background-only pseudo-rho and model shifts (main background sample)
                pseudo, dFsr, dFsrErr = np.nan, np.nan, np.nan
                if means:
                    b0 = max(means, key=lambda b: Bs[b])
                    db, kb = means[b0]
                    gb = g(db, kb)
                    mB = np.average(gb, axis=1, weights=db['w'][kb])
                    _, cB = weightedCov(gb, db['w'][kb])
                    pseudo = polar.fitTheta(mB, cB / kb.sum(), resp, polar.EVEN, dict(zip(polar.ODD, tGen[5:])))[0][0]
                    ps = db.get('PSWeight')
                    shifts = []
                    if ps is not None:
                        errs = []
                        for nm in ('fsr.murfac=0.5', 'fsr.murfac=2.0'):
                            pw = ps[kb, psWeightIndex(b0, nm)]
                            wv = db['w'][kb] * pw
                            shifts.append((J @ ((np.average(gb, axis=1, weights=wv) - mB) * Bs[b0] / S))[0])
                            # MC-statistical error of the shift: the varied mean minus the nominal one is
                            # sum w (pw - 1)(g - mB) / sum w to first order
                            dg = (gb - mB[:, None]) * (db['w'][kb] * (pw - 1))
                            covd = dg @ dg.T / db['w'][kb].sum() ** 2
                            errs.append(np.sqrt((J @ covd @ J.T)[0, 0]) * Bs[b0] / S)
                        i = int(np.argmax(np.abs(shifts)))
                        dFsr, dFsrErr = abs(shifts[i]), errs[i]
                out.append('%s & %s & %s & %.0f & %.0f & %.0f & %.3f & %+.3f & %.3f & %.3f & %.2f & %s \\\\' % (
                    vc.CHANNELS[ch][0], vc.ptBinLabel(lo, hi), wname, S, Bn, B - Bn, S / (S + B), rho00 - ref, sS, sSB,
                    pseudo, '$%.2f \\pm %.2f$' % (dFsr, dFsrErr) if np.isfinite(dFsr) else '--'))
                if lo == 200 and wname == 'none':
                    numbers['selPurityNone' + ch] = '%.2f' % (S / (S + B))
                if lo == 200 and window[1] == 'jet_sdMass':
                    numbers['selPuritySd' + ch] = '%.2f' % (S / (S + B))
                    numbers['selSigmaSB' + ch] = '%.3f' % sSB
    with open('selection_table.tex', 'w') as f:
        f.write('%% Generated by make_selection.py; do not edit.\n\\begin{tabular}{lllrrrcrcccc}\n\\toprule\n')
        f.write('Channel & Jet $p_{\\mathrm T}$ & Mass window & $S$ & $B_{\\mathrm{non}}$ & $B_{\\mathrm{bkg}}$ & '
                '$S/(S+B)$ & $\\delta\\rho_{00}^{\\mathrm{app}}$ & $\\sigma_S$ & $\\sigma_{S+B}$ & '
                '$\\rho_{00}^{\\mathrm{bkg}}$ & $\\delta_{\\mathrm{FSR}}$ \\\\\n\\midrule\n')
        f.write('\n'.join(out) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_selection.tex', numbers, __file__)


if __name__ == '__main__':
    main()
