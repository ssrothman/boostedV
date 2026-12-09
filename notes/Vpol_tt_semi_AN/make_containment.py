"""W jets with incompletely contained decays (one decay quark farther than Delta R = 0.8 from the jet axis), tt l+jets at
generator level: their fraction against the true W pT, with and without the soft-drop mass window; their decay-angle
distribution; the precision of the even parameters with all W jets and with contained ones only; and the bias of the
extraction when the rate of uncontained jets in the pseudo-data differs from the simulation by +-20% (a proxy for a
mismodelling of this category), in units of the statistical uncertainty; and the precision with the rate of the
uncontained jets floating (a nuisance parameter marginalised, function floating).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/.claude/skills/cms-plotting:<this directory>).
Inputs: vpolcommon.RECORDS/TTsemi_chain_{jets,tt}.npz (ttcommon.loadJets; W jets = matched to the hadronic W, b quark
outside the jet, true W pT 200-450 GeV, |eta_W| < 2.4). Response from even event numbers, pseudo-data from odd ones
(debiased information of bvana.polar for the precision).
The degeneracy of the uncontained rate with rho_00 in the means of the energy flow, and with the jet masses and M2 pT^2
added as observables (window, all W jets): containment_table_mass.tex.
The configuration of the measurement (full selection with the lepton, all candidates, 4M-event set): measurementConfig.
Outputs: containment_table.tex, containment_table_mass.tex, numbers_containment.tex, <figures>/containment_fraction, containment_costheta (.pdf/.png).
"""
import os

import hist
import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import ttcommon as tc
from bvana import polar, spin

SAMPLE = 'TTsemi_chain'
EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
PT_EDGES = np.array([200, 225, 250, 280, 320, 370, 450])
WINDOW = (65.0, 105.0)
MEAS_SAMPLES = ['TTsemi_tmpl%d_r4' % k for k in range(10)]   # the 4M-event set (measurementConfig)


def frac(k, sub, w):
    n, m = w[k].sum(), w[k & sub].sum()
    f = m / n
    return f, np.sqrt(f * (1 - f) * (w[k] ** 2).sum()) / n


def floating(g, th, ph, w, u, r0, t0, cov, rng, nboot=30):
    """Precision of the even parameters with the rate of the uncontained jets (u) floating: a nuisance nu scales their
    weights by (1 + nu); its Jacobian column d<g>/dnu = sum w u (g - <g>) / sum w is appended to the response Jacobian,
    the debiased information (bvana.polar.fisherDebiased) of the joint parameters is inverted and nu marginalised."""
    idx = [polar.THETA.index(p) for p in polar.EVEN]
    one = np.ones(len(w))

    def jac(wt):
        resp = polar.responseMatrix(g, th, ph, one, r0, wt)
        gbar = np.average(g, axis=1, weights=wt)
        jn = ((g - gbar[:, None]) * wt * u).sum(axis=1) / wt.sum()
        return np.column_stack([resp.jacobian(t0)[:, idx], jn])

    J = jac(w)
    reps = [jac(w * rng.poisson(1.0, len(w))) for _ in range(nboot)]
    info = polar.fisherDebiased(J, reps, cov)
    sig = polar.precisionFromInformation(info)
    # an unconstrained rate is not a floating rate: the parameters degenerate with it are then unconstrained too
    return sig[:len(idx)] if np.isfinite(sig[-1]) else np.full(len(idx), np.inf)


def measurementConfig(numbers, samples=MEAS_SAMPLES):
    """The uncontained W jets in the configuration of the measurement: the full generator-level selection (leading jet,
    lepton requirement), all candidates (W jets and others), the 4M-event set. Their fraction among all candidates and
    among the matched W jets, without and with the window; the window pass rates of uncontained and contained W jets;
    and, in the window, the shift of rho_00 for a +20% rate of the uncontained W jets (response from even events,
    pseudo-data from odd ones) and the rate knowledge that keeps it below half a standard deviation, per 100 fb^-1 and
    for the full Run 3 luminosity (the requirement scales with the statistical sigma, as 1/sqrt(L))."""
    cols = ['w', 'matched', 'dRb', 'contained', 'jet_sdMass', 'hp_Wh_pt', 'hp_Wh_eta', 'V_id', 'event', 'thetaStar',
            'phiStar'] + ['jet_all_' + e for e in EST]
    parts = []
    for smp in samples:                  # only the columns used, one sample at a time (memory)
        q = tc.loadHP(smp, selection=('leading', False))
        parts.append({c: q[c] for c in cols})
        parts[-1]['w'] = parts[-1]['w'] / len(samples)
        del q
    d = {k: np.concatenate([q[k] for q in parts]) for k in cols}
    del parts
    g = np.array([d['jet_all_' + e] for e in EST], dtype=float)
    ok = np.all(np.isfinite(g), axis=0) & (d['hp_Wh_pt'] >= 200) & (d['hp_Wh_pt'] < 450) & (np.abs(d['hp_Wh_eta']) < 2.4)
    d = {k: v[ok] for k, v in d.items()}
    g = g[:, ok]
    wjet = d['matched'] & (d['dRb'] > 0.8)
    unc = wjet & ~d['contained']
    win = (d['jet_sdMass'] > WINDOW[0]) & (d['jet_sdMass'] < WINDOW[1])
    w = d['w']
    for name, sel in (('NoWin', np.ones(len(w), bool)), ('Win', win)):
        numbers['contMeasUncFracAll' + name] = '%.1f' % (100 * frac(sel, unc, w)[0])
        numbers['contMeasUncFracW' + name] = '%.1f' % (100 * frac(sel & wjet, unc, w)[0])
    numbers['contMeasWindowEffUnc'] = '%.0f' % (100 * frac(unc, win, w)[0])
    numbers['contMeasWindowEffCont'] = '%.0f' % (100 * frac(wjet & ~unc, win, w)[0])
    lumiTotal = float(anNumbers.readNumbers(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                          'numbers_lumi.tex'))['lumiTotal'])
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        k = win & (np.sign(d['V_id']) == sgn)
        r0 = tc.productionRhoHP(samples[0], sgn)
        t0 = polar.paramsToTheta(r0)
        th, ph, wt, gk, uk = d['thetaStar'][k], d['phiStar'][k], w[k], g[:, k], unc[k]
        A = d['event'][k] % 2 == 0
        resp = polar.responseMatrix(gk[:, A], th[A], ph[A], np.ones(A.sum()), r0, wt[A])
        gB, wB = gk[:, ~A], wt[~A]
        dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
        cov = (dg * wB) @ dg.T / wB.sum() / wt.sum()
        fixed = dict(zip(polar.ODD, t0[5:]))
        sig = np.sqrt(np.diag(polar.projectedCov(resp, t0, cov, polar.EVEN)))
        base = polar.fitTheta(*polar.meanAndCov(gB, wB), resp, polar.EVEN, fixed=fixed)[0]
        val = polar.fitTheta(*polar.meanAndCov(gB, wB * np.where(uk[~A], 1.2, 1.0)), resp, polar.EVEN, fixed=fixed)[0]
        pull = (val[0] - base[0]) / sig[0]
        numbers['contMeasBiasRhoZero' + ch] = '%+.1f' % pull
        req = 0.5 * 20 / abs(pull)
        numbers['contMeasRateReq' + ch] = '%.1f' % req
        numbers['contMeasRateReqRun' + ch] = '%.1f' % (req / np.sqrt(lumiTotal / tc.LUMI))


def main():
    cmsplot.style()
    numbers, rows, flowWin = {}, [], {}
    d = tc.loadJets(SAMPLE, variants=False)
    g = np.array([d['jet_all_' + e] for e in EST], dtype=float)
    ok = np.all(np.isfinite(g), axis=0)
    d = {k: v[ok] for k, v in d.items()}
    g = g[:, ok]
    unc = ~d['contained']
    win = (d['jet_sdMass'] > WINDOW[0]) & (d['jet_sdMass'] < WINDOW[1])
    w = np.ones(len(unc))
    # fraction against pT
    cen = (PT_EDGES[1:] + PT_EDGES[:-1]) / 2
    fig, ax = plt.subplots(figsize=(10, 8))
    for name, sel, fmt in (('all W jets', np.ones(len(w), bool), 'o'), ('soft-drop mass window', win, 's')):
        f = [frac(sel & (d['V_pt'] >= a) & (d['V_pt'] < b), unc, w) for a, b in zip(PT_EDGES[:-1], PT_EDGES[1:])]
        ax.errorbar(cen, [100 * x for x, _ in f], yerr=[100 * e for _, e in f], xerr=np.diff(PT_EDGES) / 2, fmt=fmt,
                    label=name)
    ax.set_xlabel(r'true $p_T^W$ [GeV]')
    ax.set_ylabel('Uncontained W jets [%]')
    ax.set_ylim(0, None)
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'containment_fraction'))
    for name, sel in (('All', np.ones(len(w), bool)), ('Window', win)):
        numbers['contUncFrac' + name] = '%.0f' % (100 * frac(sel, unc, w)[0])
        lo = frac(sel & (d['V_pt'] < 250), unc, w)[0]
        hi = frac(sel & (d['V_pt'] >= 370), unc, w)[0]
        numbers['contUncFracLow' + name] = '%.0f' % (100 * lo)
        numbers['contUncFracHigh' + name] = '%.0f' % (100 * hi)
    numbers['contWindowEffUnc'] = '%.0f' % (100 * frac(unc, win, w)[0])
    numbers['contWindowEffCont'] = '%.0f' % (100 * frac(~unc, win, w)[0])
    measurementConfig(numbers)
    # decay angle of contained and uncontained jets
    edges = np.linspace(-1, 1, 21)
    ax_ = hist.axis.Regular(20, -1, 1)
    fig, ax, rax = cmsplot.figure(figsize=(10, 9))
    hs = {}
    for name, sel in (('contained', ~unc), ('uncontained', unc)):
        v = np.histogram(d['cosTheta'][sel], edges)[0].astype(float)
        hs[name] = cmsplot.transform(cmsplot.weighted(v, v, ax_), area=True)
        ax.errorbar((edges[1:] + edges[:-1]) / 2, hs[name].values(), yerr=np.sqrt(hs[name].variances()), fmt='o',
                    label=name + ' W jets')
    r, e = cmsplot.ratio(hs['uncontained'], hs['contained'])
    rax.errorbar((edges[1:] + edges[:-1]) / 2, r, yerr=e, fmt='o', color='k')
    rax.axhline(1, color='gray', lw=1)
    rax.set_ylim(*cmsplot.ratioLimits([(r, e)]))
    rax.set_xlabel(r'true $\cos\theta$ of the fermion')
    rax.set_ylabel('Unc. / cont.')
    ax.set_ylabel('Fraction / bin')
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'containment_costheta'))
    # precision and the bias from a mismodelled uncontained rate, per charge, with and without the mass window
    rng = np.random.default_rng(3)
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        for selName, sel in (('all', np.ones(len(w), bool)), ('window', win)):
            for subName, sub in (('all', np.ones(len(w), bool)), ('contained', ~unc)):
                k = sel & sub & (np.sign(d['V_id']) == sgn)
                th, ph, wt = d['thetaStar'][k], d['phiStar'][k], d['w'][k]
                kp = (np.sign(d['V_id']) == sgn)
                r0 = spin.extract(d['thetaStar'][kp], d['phiStar'][kp], 1.0, d['w'][kp])[0]
                t0 = polar.paramsToTheta(r0)
                A = d['event'][k] % 2 == 0
                gk = g[:, k]
                resp = polar.responseMatrix(gk[:, A], th[A], ph[A], np.ones(A.sum()), r0, wt[A])
                gB, wB = gk[:, ~A], wt[~A]
                dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
                cov = (dg * wB) @ dg.T / wB.sum() / wt.sum()
                reps = polar.responseReplicas(gk[:, A], th[A], ph[A], np.ones(A.sum()), r0, wt[A], nboot=30, rng=rng)
                sig = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t0, cov, polar.EVEN))
                cells = ['$%.4f$' % sig[0], '$%.4f$' % sig[3]]
                floatCell = '--'
                if subName == 'all':
                    sigF = floating(gk[:, A], th[A], ph[A], wt[A], unc[k][A], r0, t0, cov, rng)
                    if selName == 'window':
                        flowWin[ch] = (sig[0], sigF[0])
                    floatCell = '$%.4f$' % sigF[0] if np.isfinite(sigF[0]) else 'no inf.'
                    numbers['contSigFloat%s%s' % (selName.capitalize(), ch)] = (
                        '%.4f' % sigF[0] if np.isfinite(sigF[0]) else 'no information')
                if subName == 'all':
                    uB = unc[k][~A]
                    base = polar.fitTheta(*polar.meanAndCov(gB, wB), resp, polar.EVEN,
                                          fixed=dict(zip(polar.ODD, t0[5:])))[0]
                    for scale in (1.2, 0.8):
                        val = polar.fitTheta(*polar.meanAndCov(gB, wB * np.where(uB, scale, 1.0)), resp, polar.EVEN,
                                             fixed=dict(zip(polar.ODD, t0[5:])))[0]
                        cells.append('$%+.2f$ / $%+.2f$' % ((val[0] - base[0]) / sig[0], (val[3] - base[3]) / sig[3]))
                        if scale == 1.2:
                            numbers['contBiasRhoZero%s%s' % (selName.capitalize(), ch)] = '%+.1f' % (
                                (val[0] - base[0]) / sig[0])
                            # rate knowledge (per cent) that keeps the shift below half a standard deviation
                            numbers['contRateReq%s%s' % (selName.capitalize(), ch)] = '%.0f' % (
                                0.5 * 20 / abs((val[0] - base[0]) / sig[0]))
                else:
                    cells += ['--', '--']
                cells.append(floatCell)
                numbers['contSigRhoZero%s%s%s' % (selName.capitalize(), subName.capitalize(), ch)] = '%.4f' % sig[0]
                rows.append('%s & %s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if selName == 'all' and
                                                       subName == 'all' else '',
                                                       {'all': 'no window', 'window': '$m_{\\mathrm{SD}}$ window'}[selName],
                                                       {'all': 'all', 'contained': 'contained only'}[subName],
                                                       ' & '.join(cells)))
        rows.append('\\addlinespace')
    # the degeneracy of the rate of uncontained jets with rho_00 in the means of the energy flow, and its removal by
    # observables that see the containment (jet masses, M2 pT^2): window, all W jets, rate fixed and floating
    mrows = []
    extra = np.array([d['jet_sdMass'], d['jet_mass'], d['jet_all_M2'] * d['jet_pt'] ** 2], dtype=float)
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        k = win & (np.sign(d['V_id']) == sgn)
        kp = np.sign(d['V_id']) == sgn
        r0 = spin.extract(d['thetaStar'][kp], d['phiStar'][kp], 1.0, d['w'][kp])[0]
        t0 = polar.paramsToTheta(r0)
        A = d['event'][k] % 2 == 0
        th, ph, wt = d['thetaStar'][k], d['phiStar'][k], d['w'][k]
        cells = []
        for name, G in (('energy flow', g[:, k]), ('energy flow and jet masses', np.vstack([g[:, k], extra[:, k]]))):
            if name == 'energy flow':          # the same configuration as the window row of the main table
                fix, flo = flowWin[ch]
                cells += ['$%.4f$' % fix, '$%.4f$' % flo if np.isfinite(flo) else 'no inf.']
                numbers['contDegFlowFixed' + ch] = '%.4f' % fix
                numbers['contDegFlowFloat' + ch] = '%.4f' % flo if np.isfinite(flo) else 'no information'
                continue
            gB, wB = G[:, ~A], wt[~A]
            dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
            cov = (dg * wB) @ dg.T / wB.sum() / wt.sum()
            resp = polar.responseMatrix(G[:, A], th[A], ph[A], np.ones(A.sum()), r0, wt[A])
            reps = polar.responseReplicas(G[:, A], th[A], ph[A], np.ones(A.sum()), r0, wt[A], nboot=30, rng=rng)
            fix = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t0, cov, polar.EVEN))[0]
            flo = floating(G[:, A], th[A], ph[A], wt[A], unc[k][A], r0, t0, cov, rng)[0]
            cells += ['$%.4f$' % fix, '$%.4f$' % flo if np.isfinite(flo) else 'no inf.']
            key = 'Mass' if 'masses' in name else 'Flow'
            numbers['contDeg%sFixed%s' % (key, ch)] = '%.4f' % fix
            numbers['contDeg%sFloat%s' % (key, ch)] = '%.4f' % flo if np.isfinite(flo) else 'no information'
        mrows.append('$W^%s$ & %s \\\\' % ('+-'[sgn < 0], ' & '.join(cells)))
    with open('containment_table_mass.tex', 'w') as f:
        f.write('%% Generated by make_containment.py; do not edit.\n\\begin{tabular}{lcccc}\n\\toprule\n')
        f.write(' & \\multicolumn{2}{c}{energy flow} & \\multicolumn{2}{c}{energy flow and jet masses} \\\\\n')
        f.write('$W$ & rate fixed & rate floating & rate fixed & rate floating \\\\\n\\midrule\n')
        f.write('\n'.join(mrows) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('containment_table.tex', 'w') as f:
        f.write('%% Generated by make_containment.py; do not edit.\n\\begin{tabular}{lllllllll}\n\\toprule\n')
        f.write('$W$ & selection & $W$ jets & $\\sigma(\\rhoz)$ & $\\sigma(\\Re D)$ & '
                'uncontained $\\times1.2$ & uncontained $\\times0.8$ & $\\sigma(\\rhoz)$, rate floating \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_containment.tex', numbers, __file__)


if __name__ == '__main__':
    main()
