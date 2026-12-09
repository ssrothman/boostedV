"""Backgrounds in the detector-level measurement (2024 full-simulation pilot, make_fullsim inputs and selection with the
mass window, '+m'): what each non-signal category costs and how well its normalisation must be known. Per hadronic-W
charge (minus the lepton charge, for every process), signal = contained W jets of tt l+jets with the true W in the
measured bin (PT_RANGE, |eta| < 2.4); categories: contained W jets outside that bin, uncontained W
jets, top jets and other jets of tt l+jets, other tt (dilepton, all-jets), single top, W+jets, rest (VV, DY).
For the even parameters (energy flow, odd fixed; response from the signal's even events, plain information, data
covariance of all selected candidates):
  sigSig   sigma(rho_00) per 100 fb^-1 with the signal alone (response from the signal's even events, plain
           information);
  sigBkg   with the backgrounds subtracted at known normalisation (the signal mean estimated as
           (N gbar - sum_j B_j g_j) / (N - sum_j B_j), N Poisson: covariance sum_i w_i (g_i - g_S)(g_i - g_S)^T / S^2);
  shift_j  the shift of rho_00 in units of sigBkg per unit relative change eps_j of category j's normalisation: the
           subtracted mean moves by eps_j (B_j/S)(g_S - g_j); req_j: the eps_j that gives half a sigma at the full Run 3
           luminosity (sigma scaled by sqrt(100/lumiTotal));
  meanShift_j  the shift (in sigma) when category j's mean of P2 hat moves by one per cent of its spread;
  constrained  the precision of all normalisations from a Poisson fit of the soft-drop mass distributions (30-250 GeV,
           after the b tag, all categories free), propagated to rho_00 with its correlations and added to sigBkg.
The MC statistical uncertainty of the background templates is not included.
Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: as make_fullsim.py; numbers_lumi.tex. Outputs: bkgreq_table.tex, numbers_bkgreq.tex.
"""
import numpy as np
import yaml

import anNumbers
import make_fullsim as mf
import ttcommon as tc
from bvana import polar, spin

EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
GROUPS = {'single top': ('TWminustoLNu2Q', 'TbarWplustoLNu2Q', 'TWminusto2L2Nu', 'TbarWplusto2L2Nu',
                         'TBbarQtoLNu-tchannel', 'TbarBQtoLNu-tchannel'),
          '$W$+jets': ('WtoLNu-2Jets_PTLNu-100', 'WtoLNu-2Jets_PTLNu-200', 'WtoLNu-2Jets_PTLNu-400',
                       'WtoLNu-2Jets_PTLNu-600'),
          'other $t\\bar t$': ('TTto2L2Nu', 'TTto4Q'),
          'rest (VV, DY)': ('WWtoLNu2Q', 'WZtoLNu2Q', 'WZto2L2Q', 'DYto2L-2Jets_PTLL-200', 'DYto2L-2Jets_PTLL-400',
                            'DYto2L-2Jets_PTLL-600')}
KEYS = {'contained $W$ outside the bin': 'Out', 'uncontained $W$ ($t\\bar t$)': 'Unc', 'top jets ($t\\bar t$)': 'Top', 'other jets ($t\\bar t$)': 'Oth',
        'other $t\\bar t$': 'TTx', 'single top': 'ST', '$W$+jets': 'WJ', 'rest (VV, DY)': 'Rest'}
MBINS = np.linspace(30, 250, 23)


def candidates(data, stage):
    """{category: (g (7, n), weight, soft-drop mass, hadronic-W charge proxy)} after `stage`; signal under 'signal'."""
    out = {}

    def add(name, d, k):
        g = np.array([d['jet_all_' + e][k] for e in EST], dtype=float)
        ok = np.all(np.isfinite(g), axis=0)
        prev = out.get(name)
        part = (g[:, ok], d['w'][k][ok], d['jet_msoftdrop'][k][ok], -np.sign(d['lep_charge'][k][ok]))
        out[name] = part if prev is None else tuple(np.concatenate([a, b], axis=-1) for a, b in zip(prev, part))

    tt = data['TTtoLNu2Q']
    c, cat = tt['cuts'][stage], mf.categories(tt)
    inBin = (tt['V_pt'] >= tc.PT_RANGE[0]) & (tt['V_pt'] < tc.PT_RANGE[1]) & (np.abs(tt['V_eta']) < 2.4)
    add('signal', tt, c & cat['contained $W$'] & inBin)
    add('contained $W$ outside the bin', tt, c & cat['contained $W$'] & ~inBin)
    add('uncontained $W$ ($t\\bar t$)', tt, c & cat['uncontained $W$'])
    add('top jets ($t\\bar t$)', tt, c & cat['top jet ($b$ inside)'])
    add('other jets ($t\\bar t$)', tt, c & cat['other'])
    for name, samples in GROUPS.items():
        for smp in samples:
            if smp in data:
                add(name, data[smp], data[smp]['cuts'][stage])
    return out


def main():
    mf.KEEP = lambda k: not k.startswith(('truth_', 'jet_charged_', 'top3_', 'ak4_')) and \
        not (k.startswith('jet_all_') and k[len('jet_all_'):] not in EST)
    xs = yaml.safe_load(open(mf.XSEC))
    lumi = float(anNumbers.readNumbers('numbers_lumi.tex')['lumiTotal'])
    data = mf.weighted('', xs)
    tt = data['TTtoLNu2Q']
    cand, candB = candidates(data, '+m'), candidates(data, '+b')
    numbers, rows = {}, []
    sigTruthCharge = np.mean(np.sign(tt['V_id'][tt['cuts']['+m'] & mf.categories(tt)['contained $W$']]) ==
                             -np.sign(tt['lep_charge'][tt['cuts']['+m'] & mf.categories(tt)['contained $W$']]))
    numbers['bkgChargeAgree'] = '%.1f' % (100 * sigTruthCharge)
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        cat = {n: tuple(x[..., v[3] == sgn] for x in v) for n, v in cand.items()}
        catB = {n: tuple(x[..., v[3] == sgn] for x in v) for n, v in candB.items()}
        # signal response: contained W jets of the true charge in the true-W window, truth angles
        kall = tt['V_found'] & (np.sign(tt['V_id']) == sgn) & (tt['V_pt'] >= tc.PT_RANGE[0]) & \
            (tt['V_pt'] < tc.PT_RANGE[1]) & (np.abs(tt['V_eta']) < 2.4)
        k = tt['cuts']['+m'] & mf.categories(tt)['contained $W$'] & kall
        rgen = spin.extract(tt['thetaStar'][kall], tt['phiStar'][kall], 1.0, tt['w'][kall])[0]
        t0 = polar.paramsToTheta(rgen)
        g = np.array([tt['jet_all_' + e][k] for e in EST], dtype=float)
        ok = np.all(np.isfinite(g), axis=0)
        A = tt['event'][k][ok] % 2 == 0
        resp = polar.responseMatrix(g[:, ok][:, A], tt['thetaStar'][k][ok][A], tt['phiStar'][k][ok][A],
                                    np.ones(A.sum()), rgen, tt['w'][k][ok][A])
        J = resp.jacobian(t0)[:, [polar.THETA.index(p) for p in polar.EVEN]]
        S = cat['signal'][1].sum()
        gS = np.average(cat['signal'][0], axis=1, weights=cat['signal'][1])
        allG = np.concatenate([v[0] for v in cat.values()], axis=1)
        allW = np.concatenate([v[1] for v in cat.values()])
        N = allW.sum()

        def covOf(G, W, n):
            dg = G - np.average(G, axis=1, weights=W)[:, None]
            return (dg * W) @ dg.T / W.sum() / n

        Cs = covOf(*cat['signal'][:2], S)
        # signal mean (N gbar - sum_j B_j g_j) / (N - sum_j B_j) with the observed count N Poisson: to first order it
        # moves by (d sum_i g_i - g_S dN) / S, so its covariance is the second moment about the signal mean / S^2
        dS = allG - gS[:, None]
        Cb = (dS * allW) @ dS.T / S ** 2
        lin = lambda C: np.linalg.solve(J.T @ np.linalg.solve(C, J), J.T @ np.linalg.inv(C))   # d theta / d gbar
        sigS = np.sqrt(np.linalg.inv(J.T @ np.linalg.solve(Cs, J))[0, 0])
        sigB = np.sqrt(np.linalg.inv(J.T @ np.linalg.solve(Cb, J))[0, 0])
        L = lin(Cb)
        run = sigB * np.sqrt(100.0 / lumi)
        numbers['bkgSigSig' + ch], numbers['bkgSigBkg' + ch] = '%.4f' % sigS, '%.4f' % sigB
        numbers['bkgPurity' + ch] = '%.0f' % (100 * S / N)
        # normalisation precision from the soft-drop mass shapes (+b selection, all categories free)
        names = [n for n in cat if n != 'signal']
        # contained W jets outside the bin have the signal's mass shape: they join the signal template in the fit (their
        # normalisation comes from measuring the neighbouring bins together) and stay out of the propagated term
        fitNames = [n for n in names if KEYS[n] != 'Out']
        hist = lambda n: np.histogram(catB[n][2], MBINS, weights=catB[n][1])[0]
        tmpl = np.array([hist('signal') + hist('contained $W$ outside the bin')] + [hist(n) for n in fitNames])
        mu = tmpl.sum(axis=0)
        okb = mu > 0
        F = (tmpl[:, okb] / mu[okb]) @ tmpl[:, okb].T        # Fisher information of the yield scale factors
        covEps = np.linalg.inv(F)
        V = []
        for n in names:
            gj, wj = cat[n][0], cat[n][1]
            Bj = wj.sum()
            mj = np.average(gj, axis=1, weights=wj) if Bj > 0 else gS
            v = L @ ((Bj / S) * (gS - mj))                  # d theta / d eps_j
            if n in fitNames:
                V.append(v[0])
            j = fitNames.index(n) if n in fitNames else None
            nerr = np.sqrt(covEps[j + 1, j + 1]) if j is not None else np.nan
            spread = np.sqrt(np.average((gj[0] - mj[0]) ** 2, weights=wj)) if Bj > 0 else 0.0
            dmean = np.zeros(len(EST))
            dmean[0] = 0.01 * spread
            mshift = (L @ (-(Bj / S) * dmean))[0] / sigB
            req = 0.5 * run / abs(v[0]) if v[0] != 0 else np.inf
            key = KEYS[n]
            numbers['bkgFrac%s%s' % (key, ch)] = '%.1f' % (100 * Bj / N)
            numbers['bkgShift%s%s' % (key, ch)] = '%+.2f' % (v[0] / sigB)
            numbers['bkgReq%s%s' % (key, ch)] = '%.1f' % (100 * req)
            numbers['bkgNormErr%s%s' % (key, ch)] = '%.1f' % (100 * nerr) if j is not None else '--'
            numbers['bkgMeanShift%s%s' % (key, ch)] = '%+.2f' % mshift
            rows.append('%s & %s & %.1f & %+.2f & %.1f & %s & %+.2f \\\\' % (
                '$W^%s$' % '+-'[sgn < 0] if n == names[0] else '', n, 100 * Bj / N, v[0] / sigB, 100 * req,
                '%.1f' % (100 * nerr) if j is not None else '--', mshift))
        errs = [np.sqrt(covEps[j + 1, j + 1]) for j, n in enumerate(fitNames) if KEYS[n] != 'Rest']
        numbers['bkgNormErrMin' + ch], numbers['bkgNormErrMax' + ch] = '%.0f' % (100 * min(errs)), '%.0f' % (100 * max(errs))
        V = np.array(V)
        sigNorm = np.sqrt(V @ covEps[1:, 1:] @ V)
        numbers['bkgSigNorm' + ch] = '%.4f' % sigNorm
        numbers['bkgSigConstrained' + ch] = '%.4f' % np.hypot(sigB, sigNorm)
        rows.append('\\addlinespace')
        print(ch, 'sigS', round(sigS, 4), 'sigB', round(sigB, 4), 'sigNorm', round(sigNorm, 4), flush=True)
    with open('bkgreq_table.tex', 'w') as f:
        f.write('%% Generated by make_bkgreq.py; do not edit.\n\\begin{tabular}{llrrrrr}\n\\toprule\n')
        f.write('$W$ & category & share [\\%] & $\\delta\\rhoz/\\sigma$ per $\\epsilon=1$ & required $\\epsilon$ [\\%] & '
                '$\\sigma(\\epsilon)$ from $m_{\\mathrm{SD}}$ [\\%] & mean shift [$\\sigma$] \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_bkgreq.tex', numbers, __file__)


if __name__ == '__main__':
    main()
