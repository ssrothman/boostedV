"""Choice of the x axis of the hadronic-W helicity frame, and binning in |eta_W|, tt l+jets at generator level.

Frames: z = the W direction in the laboratory (both); x toward the beam on the W side ('beam', the nominal frame), or x
along the component of the b quark of the same top transverse to z in the W rest frame ('b'). The azimuths differ by the
azimuth alpha of the b quark in the beam frame (bvana.spin.helicityAnglesP4), so the azimuthal estimators rotate
exactly: e^{i m phi} -> e^{i m phi} e^{-i m alpha}.
Per W charge, hadronic W with 200 <= pT < 450 GeV, |eta| < 2.4: the production density matrix in both frames (true decay
angles of all hadronic W in the window, before the jet selection), and the statistical precision of the five even
parameters per 100 fb^-1 with the seven energy-flow estimators of the selected W jets (response from a random half of the
jets with the production rho as reference, covariance from the other half, debiased information of bvana.polar with 40
template replicas); production rho_00 and Re D in three |eta_W| bins, and the precision of the |eta|-inclusive rho_00 from the three
bins combined against the inclusive fit.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<this directory>). Inputs: vpolcommon.RECORDS/TTsemi_chain_
{jets,tt}.npz (ttcommon.loadJets) and TTsemi_chain_tt.npz.
Outputs: xaxis_table.tex, numbers_xaxis.tex.
"""
import numpy as np

import anNumbers
import ttcommon as tc
from bvana import polar, spin

SAMPLE = 'TTsemi_chain'
EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
ETA_BINS = [(0.0, 0.8), (0.8, 1.6), (1.6, 2.4)]
NAMES = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
         '$\\Im S$']
J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)


def bAzimuth(d, prefix):
    """Azimuth of the b quark of the W's top in the W helicity frame (beam x axis)."""
    W = tc.p4(d, prefix + 'Wh_')
    b = tc.p4(d, prefix + 'th_d1')
    return spin.helicityAnglesP4(W, b)[1]


def rotate(cos_, sin_, m, alpha):
    c, s = np.cos(m * alpha), np.sin(m * alpha)
    return cos_ * c + sin_ * s, sin_ * c - cos_ * s


def estimators(d, alpha):
    g = {e: d['jet_all_' + e].astype(float) for e in EST}
    g['cos2phi'], g['sin2phi'] = rotate(g['cos2phi'], g['sin2phi'], 2, alpha)
    for a, b in (('sDcos', 'sDsin'), ('D_cos', 'D_sin')):
        g[a], g[b] = rotate(g[a], g[b], 1, alpha)
    return np.array([g[e] for e in EST])


def truth(th, ph, w):
    r, c = spin.extract(th, ph, 1.0, w)
    return J9 @ r, np.sqrt(np.diag(J9 @ c @ J9.T)), r


def precision(g, th, ph, w, r0, rng):
    A = np.zeros(len(w), bool)
    A[::2] = True
    rng.shuffle(A)
    resp = polar.responseMatrix(g[:, A], th[A], ph[A], np.ones(A.sum()), r0, w[A])
    gB, wB = g[:, ~A], w[~A]
    dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
    cov = (dg * wB) @ dg.T / wB.sum() / w.sum()
    reps = polar.responseReplicas(g[:, A], th[A], ph[A], np.ones(A.sum()), r0, w[A], nboot=40, rng=rng)
    t0 = polar.paramsToTheta(r0)
    sig = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t0, cov, polar.EVEN))
    return sig


def main():
    rng = np.random.default_rng(7)
    numbers, rows = {}, []
    d = tc.loadJets(SAMPLE, variants=False)
    ok = np.all(np.isfinite([d['jet_all_' + e] for e in EST]), axis=0)
    d = {k: v[ok] for k, v in d.items()}
    alpha = bAzimuth(d, 'tt_')
    tt = tc.loadTT(SAMPLE)
    alphaT = bAzimuth(tt, '')
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        k = np.sign(d['V_id']) == sgn
        th, w = d['thetaStar'][k], d['w'][k]
        # production: all hadronic W of the charge in the window, before the decay-dependent jet selection
        kt = (np.sign(tt['Wh_id']) == sgn) & (tt['Wh_pt'] >= tc.PT_RANGE[0]) & (tt['Wh_pt'] < tc.PT_RANGE[1]) & \
            (np.abs(tt['Wh_eta']) < 2.4)
        for frame, a, aT in (('beam', np.zeros(k.sum()), np.zeros(kt.sum())), ('b', alpha[k], alphaT[kt])):
            ph = np.angle(np.exp(1j * (d['phiStar'][k] - a)))
            val, err, r0 = truth(np.arccos(tt['Wh_cosTheta'][kt]), np.angle(np.exp(1j * (tt['Wh_phiStar'][kt] - aT))),
                                 tt['w'][kt])
            sig = precision(estimators({'jet_all_' + e: d['jet_all_' + e][k] for e in EST}, a), th, ph, w, r0, rng)
            rows.append('%s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if frame == 'beam' else '',
                                               {'beam': 'beam', 'b': '$b$ quark'}[frame], ' & '.join(
                '$%+.3f\\pm%.3f$' % (v, e) for v, e in zip(val, err))))
            rows.append(' & \\quad $\\sigma$ per $100\\fbinv$ & %s & \\multicolumn{3}{c}{} \\\\' % ' & '.join(
                '$%.4f$' % s for s in sig))
            key = {'beam': 'Beam', 'b': 'B'}[frame]
            numbers['xaxRhoZero%s%s' % (key, ch)] = '%.3f' % val[0]
            numbers['xaxRePM%s%s' % (key, ch)] = '%+.3f' % val[1]
            numbers['xaxReD%s%s' % (key, ch)] = '%+.3f' % val[3]
            numbers['xaxImD%s%s' % (key, ch)] = '%+.3f' % val[4]
            numbers['xaxSigRePM%s%s' % (key, ch)] = '%.4f' % sig[1]
            numbers['xaxSigReD%s%s' % (key, ch)] = '%.4f' % sig[3]
        rows.append('\\addlinespace')
        # |eta| bins (beam frame): production rho_00 and Re D per bin, and the precision of rho_00 from the bins combined
        inv = 0.0
        for i, (lo, hi) in enumerate(ETA_BINS):
            ke = kt & (np.abs(tt['Wh_eta']) >= lo) & (np.abs(tt['Wh_eta']) < hi)
            val, err, rBin = truth(np.arccos(tt['Wh_cosTheta'][ke]), tt['Wh_phiStar'][ke], tt['w'][ke])
            numbers['xaxEtaRhoZero%s%s' % ('ABC'[i], ch)] = '%.3f' % val[0]
            numbers['xaxEtaReD%s%s' % ('ABC'[i], ch)] = '%+.3f' % val[3]
            numbers['xaxEtaReDErr%s%s' % ('ABC'[i], ch)] = '%.3f' % err[3]
            kj = k & (np.abs(d['V_eta']) >= lo) & (np.abs(d['V_eta']) < hi)
            thj, phj, wj = d['thetaStar'][kj], d['phiStar'][kj], d['w'][kj]
            s = precision(np.array([d['jet_all_' + e][kj] for e in EST]), thj, phj, wj, rBin, rng)
            inv += 1 / s[0] ** 2
        rIncl = truth(np.arccos(tt['Wh_cosTheta'][kt]), tt['Wh_phiStar'][kt], tt['w'][kt])[2]
        incl = precision(np.array([d['jet_all_' + e][k] for e in EST]), th, d['phiStar'][k], w, rIncl, rng)
        numbers['xaxEtaSigBinned' + ch] = '%.4f' % (1 / np.sqrt(inv))
        numbers['xaxEtaSigIncl' + ch] = '%.4f' % incl[0]
    with open('xaxis_table.tex', 'w') as f:
        f.write('%% Generated by make_xaxis.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 8 + '}\n\\toprule\n')
        f.write('$W$ & $x$ axis & %s \\\\\n\\midrule\n' % ' & '.join(NAMES))
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_xaxis.tex', numbers, __file__)


if __name__ == '__main__':
    main()
