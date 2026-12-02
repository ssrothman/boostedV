"""Reference frame of the azimuth and its consequences: (1) truth density matrix against |eta_V| (the x axis flips
between eta_V > 0 and < 0); (2) fraction of boson jets whose eta has the opposite sign to the boson's; (3) MadSpin
decays against matrix-element decay chains (Z+jet); (4) alternative references for the azimuth (beam: nominal; the
recoiling tagging object; a random one as control): truth, statistical precision, and shifts under the colour
reconnection and hadronisation variations of the Z(ll)+V ZZ sample; (5) the azimuthal energy flow of the jet periphery
(theta > 2 sqrt(M2)) as an in-situ control of those shifts.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/<sample>_truth.npz, _jets.npz,
_variants.npz (analysis/studies/vpol/make_variants.py).
Rotation: an azimuth reference at azimuth alpha about the axis (beam frame) gives phi' = phi - alpha, so the complex
estimators rotate exactly: Q2 -> Q2 e^{-2i alpha}, D -> D e^{-i alpha} (alpha about the jet axis for the estimators,
about the true V for the truth angles).
Outputs: frames_table_madspin.tex, frames_table_ref.tex, frames_table_halo.tex, numbers_frames.tex,
<figures>/frames_eta.pdf/png.
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import vpolcommon as vc
from bvana import polar, spin

PT = (200, 450)
EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
SHOW = ('rho_00', 'Re_rho_pm', 'Re_D', 'Delta', 'Re_S')
TEX = {'rho_00': r'$\rhoz$', 'Re_rho_pm': r'$\Re\rho_{+-}$', 'Im_rho_pm': r'$\Im\rho_{+-}$', 'Re_D': r'$\Re D$',
       'Im_D': r'$\Im D$', 'Delta': r'$\Delta$', 'Re_S': r'$\Re S$', 'Im_S': r'$\Im S$'}
J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)


def theta(th, ph, pm, w):
    r, c = spin.extract(th, ph, pm, weights=w)
    return J9 @ r, np.sqrt(np.diag(J9 @ c @ J9.T))


def refAzimuth(pt, eta, phi, rpt, reta, rphi):
    """Azimuth of a reference object about the axis (pt, eta, phi) in the beam-referenced helicity frame."""
    px, py, pz = rpt * np.cos(rphi), rpt * np.sin(rphi), rpt * np.sinh(reta)
    return polar.labCoordinates(pt, eta, phi, px, py, pz)[1]


def rotated(d, k, alpha):
    """Estimators (EST order) of rows k about the jet axis with the azimuth measured from alpha (per row)."""
    q2 = (d['jet_all_cos2phi'][k] + 1j * d['jet_all_sin2phi'][k]) * np.exp(-2j * alpha)
    sd = (d['jet_all_sDcos'][k] + 1j * d['jet_all_sDsin'][k]) * np.exp(-1j * alpha)
    dd = (d['jet_all_D_cos'][k] + 1j * d['jet_all_D_sin'][k]) * np.exp(-1j * alpha)
    return np.array([d['jet_all_P2'][k], q2.real, q2.imag, sd.real, sd.imag, dd.real, dd.imag])


def zzSelection(d):
    k = vc.channelSelection('ZllV', d) & vc.bosonJets('ZllV', d) & (d['V_pt'] >= PT[0]) & (d['V_pt'] < PT[1])
    return k & np.all(np.isfinite(np.array([d['jet_all_' + e] for e in EST])), axis=0)


def frameAngles(d, k, ref, rng):
    """(alpha about the jet axis, alpha about the true V) per row for reference `ref`."""
    if ref == 'beam':
        return np.zeros(k.sum()), np.zeros(k.sum())
    if ref == 'random':
        a = rng.uniform(-np.pi, np.pi, k.sum())
        return a, a
    args = (d['rec_pt'][k], d['rec_eta'][k], d['rec_phi'][k])
    aV = refAzimuth(d['V_pt'][k], d['V_eta'][k], d['V_phi'][k], *args)
    return (refAzimuth(d['jet_pt'][k], d['jet_eta'][k], d['jet_phi'][k], *args) if 'jet_pt' in d else None), aV


def main():
    cmsplot.style()
    numbers = {}
    rng = np.random.default_rng(5)

    # (1) truth against |eta_V|
    fig, axs = plt.subplots(1, 2, figsize=(16, 7))
    etaEdges = np.linspace(0, 2.4, 9)
    for ch in ('ZllV', 'WlnV', 'JV', 'TTsemi'):
        t = vc.loadChannel(ch, 'truth')
        base = vc.tagSelection(ch, t) & (t['V_pt'] >= PT[0]) & (t['V_pt'] < PT[1])
        vals = []
        for lo, hi in zip(etaEdges[:-1], etaEdges[1:]):
            k = base & (np.abs(t['V_eta']) >= lo) & (np.abs(t['V_eta']) < hi)
            vals.append(theta(t['thetaStar'][k], t['phiStar'][k], t['pMinus'][k], t['w'][k]))
        x = 0.5 * (etaEdges[1:] + etaEdges[:-1])
        for ax, p in zip(axs, ('Re_D', 'Re_rho_pm')):
            i = polar.THETA.index(p)
            ax.errorbar(x, [v[0][i] for v in vals], yerr=[v[1][i] for v in vals], xerr=0.15, fmt='o',
                        color=vc.CHANNELS[ch][3], label=vc.CHANNELS[ch][1])
        if ch == 'ZllV':
            numbers['frameReDEtaZeroZllV'] = '%.3f' % vals[0][0][polar.THETA.index('Re_D')]
            numbers['frameReDEtaZeroErrZllV'] = '%.3f' % vals[0][1][polar.THETA.index('Re_D')]
    for ax, p in zip(axs, ('Re_D', 'Re_rho_pm')):
        ax.axhline(0, color='gray', lw=0.8)
        ax.set_xlabel(r'$|\eta_V|$')
        ax.set_ylabel(TEX[p].replace(r'\rhoz', r'\rho_{00}') + ' (helicity frame, truth)')
        ax.text(0.04, 0.05, r'$%d<p_{T}^{V}<%d$ GeV' % PT, transform=ax.transAxes, fontsize=16)
    cmsplot.label(axs[0])
    cmsplot.label(axs[1])
    cmsplot.legend(axs[0])
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'frames_eta'))

    # (2) eta-sign flips of the frame for boson jets
    for ch in ('ZllV', 'TTsemi'):
        d = vc.loadChannel(ch, 'jets')
        k = vc.channelSelection(ch, d) & vc.bosonJets(ch, d) & (d['V_pt'] >= PT[0]) & (d['V_pt'] < PT[1])
        flip = np.sign(d['jet_eta'][k]) != np.sign(d['V_eta'][k])
        numbers['frameFlipFrac' + ch] = '%.4f' % np.average(flip, weights=d['w'][k])
        numbers['frameFlipEtaMax' + ch] = '%.2f' % np.max(np.abs(d['V_eta'][k][flip]))

    # (3) MadSpin (jet+V, Z only) against the matrix-element decay chain (Zj_chain)
    jv, ch_ = vc.load('JVqq', 'truth'), vc.load('Zj_chain', 'truth')
    mrows, pulls = [], []
    for lo, hi in ((200, 300), (300, 450), (450, 700)):
        cells = []
        res = []
        for d, extra in ((jv, jv['V_id'] == 23), (ch_, np.ones(len(ch_['V_id']), bool))):
            k = extra & (d['V_pt'] >= lo) & (d['V_pt'] < hi) & (np.abs(d['V_eta']) < 2.4)
            res.append(theta(d['thetaStar'][k], d['phiStar'][k], d['pMinus'][k], None))
        for p in SHOW:
            i = polar.THETA.index(p)
            pull = (res[0][0][i] - res[1][0][i]) / np.hypot(res[0][1][i], res[1][1][i])
            pulls.append(pull)
            cells.append('$%.3f$ & $%.3f$' % (res[0][0][i], res[1][0][i]))
        mrows.append('%d--%d & %s \\\\' % (lo, hi, ' & '.join(cells)))
    numbers['frameMadspinMaxPull'] = '%.1f' % np.max(np.abs(pulls))
    numbers['frameMadspinNPulls'] = '%d' % len(pulls)
    with open('frames_table_madspin.tex', 'w') as f:
        f.write('%% Generated by make_frames.py; do not edit.\n\\begin{tabular}{l' + 'cc' * len(SHOW) + '}\n\\toprule\n')
        f.write('$\\ptV$ [GeV] & ' + ' & '.join('\\multicolumn{2}{c}{%s}' % TEX[p] for p in SHOW) + ' \\\\\n & ' +
                ' & '.join(['MadSpin', 'chain'] * len(SHOW)) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(mrows) + '\n\\bottomrule\n\\end{tabular}\n')

    # (4) azimuth reference: Z(ll)+V ZZ sample and its reshowered variants
    nom = vc.load('ZllVqq_ZZ', 'jets')
    kn = zzSelection(nom)
    r = vc.productionRho('ZllV', vc.load('ZllVqq_ZZ', 'truth'), *PT)[0]
    variants = {t: vc.loadSample('ZllVqq_ZZ_' + t) for t in ('reseed', 'CP5CR2', 'Herwig', 'CRoff')}
    frows = []
    for ref, lab in (('beam', 'beam (nominal)'), ('recoil', r'recoiling $Z\to\ell\ell$'), ('random', 'random (control)')):
        aJ, aV = frameAngles(nom, kn, ref, rng)
        phV = nom['phiStar'][kn] - aV
        th, pm, w = nom['thetaStar'][kn], nom['pMinus'][kn], nom['w'][kn]
        # production rho in this frame: all bosons of the truth records (no decay-dependent selection)
        tr = vc.load('ZllVqq_ZZ', 'truth')
        kt = vc.tagSelection('ZllV', tr) & (np.abs(tr['V_eta']) < 2.4) & (tr['V_pt'] >= PT[0]) & (tr['V_pt'] < PT[1])
        _, aT = frameAngles(tr, kt, ref, rng)
        tTrue, _ = theta(tr['thetaStar'][kt], tr['phiStar'][kt] - aT, tr['pMinus'][kt], tr['w'][kt])
        rF = spin.extract(tr['thetaStar'][kt], tr['phiStar'][kt] - aT, tr['pMinus'][kt], weights=tr['w'][kt])[0]
        g = rotated(nom, kn, aJ)
        resp = polar.responseMatrix(g, th, phV, pm, rF, w)
        gbar, cov = polar.meanAndCov(g, w)
        fixed = dict(zip(polar.ODD, polar.paramsToTheta(rF)[5:]))
        v0, V = polar.fitTheta(gbar, cov, resp, polar.EVEN, fixed)
        cells = ['$%+.3f$' % tTrue[polar.THETA.index(p)] for p in ('Re_rho_pm', 'Re_D')]
        cells += ['%.3f' % np.sqrt(V[polar.EVEN.index(p), polar.EVEN.index(p)]) for p in ('Re_rho_pm', 'Re_D')]
        for tag in ('reseed', 'CP5CR2', 'Herwig', 'CRoff'):
            dv = variants[tag]
            kv = zzSelection(dv)
            aJv, _ = frameAngles(dv, kv, ref, rng)
            gb, cv = polar.meanAndCov(rotated(dv, kv, aJv), dv['w'][kv])
            sh = polar.fitTheta(gb, cv, resp, polar.EVEN, fixed)[0] - v0
            cells.append('$%+.3f$ / $%+.3f$' % (sh[1], sh[polar.EVEN.index('Re_D')]))
            if tag in ('CP5CR2', 'Herwig'):
                numbers['frameShift%s%s' % (ref.capitalize(), tag.replace('CP5CR2', 'CRtwo'))] = '%.3f' % abs(sh[1])
        frows.append('%s & %s \\\\' % (lab, ' & '.join(cells)))
    with open('frames_table_ref.tex', 'w') as f:
        f.write('%% Generated by make_frames.py; do not edit.\n\\begin{tabular}{lcccccccc}\n\\toprule\n')
        f.write('Azimuth reference & \\multicolumn{2}{c}{truth} & \\multicolumn{2}{c}{$\\sigma$ (sample)} & '
                '\\multicolumn{4}{c}{shift $\\Re\\rho_{+-}$ / $\\Re D$} \\\\\n & $\\Re\\rho_{+-}$ & $\\Re D$ & '
                '$\\Re\\rho_{+-}$ & $\\Re D$ & reseed & CP5-CR2 & Herwig & CR off \\\\\n\\midrule\n')
        f.write('\n'.join(frows) + '\n\\bottomrule\n\\end{tabular}\n')

    # (5) periphery azimuthal flow against the core estimator shifts (beam reference)
    nomV = vc.loadSample('ZllVqq_ZZ', 'variants')
    hrows = []
    halo = ('halo__cos2phi', 'halo__cosphi')
    def haloMeans(d, v, k):
        ok = k & np.isfinite(v['halo__cos2phi'])
        return np.array([np.average(v[h][ok], weights=d['w'][ok]) for h in halo]), \
            np.array([np.sqrt(np.cov(v[h][ok], aweights=d['w'][ok]) / ok.sum()) for h in halo]), ok
    m0, e0, ok0 = haloMeans(nom, nomV, kn)
    numbers['frameHaloFrac'] = '%.3f' % np.average(nomV['halo__zsum'][kn], weights=nom['w'][kn])
    numbers['frameHaloStatCosTwo'] = '%.4f' % (np.sqrt(np.cov(nomV['halo__cos2phi'][ok0], aweights=nom['w'][ok0])) /
                                               np.sqrt(nom['w'][ok0].sum()))
    aJ, aV = frameAngles(nom, kn, 'beam', rng)
    g = rotated(nom, kn, aJ)
    th, pm, w = nom['thetaStar'][kn], nom['pMinus'][kn], nom['w'][kn]
    resp = polar.responseMatrix(g, th, nom['phiStar'][kn], pm, r, w)
    fixed = dict(zip(polar.ODD, polar.paramsToTheta(r)[5:]))
    v0 = polar.fitTheta(*polar.meanAndCov(g, w), resp, polar.EVEN, fixed)[0]
    # periphery response to rho (reweighting) and the per-jet linear map of the core fit, for the correction below
    hv = np.array([nomV[h][kn] for h in halo])
    okh = np.all(np.isfinite(hv), axis=0)
    hv = np.where(okh, hv, 0.0)
    respH = polar.responseMatrix(hv, th, nom['phiStar'][kn], pm, r, w)
    gbar, cov = polar.meanAndCov(g, w)
    A = (resp.R - np.outer(gbar, resp.a))[:, [polar.THETA.index(q) for q in polar.EVEN]]
    Ci = np.linalg.inv(cov)
    L = np.linalg.inv(A.T @ Ci @ A) @ A.T @ Ci
    pairs = (('Re_rho_pm', 0), ('Re_D', 1))       # (parameter, periphery moment: cos 2phi, cos phi)
    sJet = {p: L[polar.EVEN.index(p)] @ g for p, _ in pairs}
    shifts = {}
    for tag, lab in (('reseed', 'reseed'), ('CP5CR1', 'CP5-CR1'), ('CP5CR2', 'CP5-CR2'), ('Herwig', 'Herwig 7'),
                     ('CRoff', 'CR off'), ('MPIoff', 'MPI off')):
        dv, vv = vc.loadSample('ZllVqq_ZZ_' + tag), vc.loadSample('ZllVqq_ZZ_' + tag, 'variants')
        if dv is None or vv is None:
            continue
        kv = zzSelection(dv)
        m, e, _ = haloMeans(dv, vv, kv)
        sh = polar.fitTheta(*polar.meanAndCov(rotated(dv, kv, np.zeros(kv.sum())), dv['w'][kv]), resp, polar.EVEN,
                            fixed)[0] - v0
        shifts[tag] = (lab, sh, m - m0, np.hypot(e, e0))
    # in-situ correction: s = drho + b nu, h = R_h drho + a nu; the ratio b/a from the other variations (least
    # squares through the origin, leave-one-out), then drho = (s - (b/a) h) / (1 - (b/a) R_h)
    models = [t for t in shifts if t != 'reseed']
    for tag, (lab, sh, dh, eh) in shifts.items():
        cells = []
        for p, i in pairs:
            ip = polar.EVEN.index(p)
            others = [t for t in models if t != tag]
            S = np.array([shifts[t][1][ip] for t in others])
            H = np.array([shifts[t][2][i] for t in others])
            ba = np.sum(S * H) / np.sum(H * H)
            Rh = respH.R[i, polar.THETA.index(p)]
            corr = (sh[ip] - ba * dh[i]) / (1 - ba * Rh)
            cells.append('$%+.4f \\pm %.4f$ & $%+.3f$ & $%+.3f$' % (dh[i], eh[i], sh[ip], corr))
        hrows.append('%s & %s \\\\' % (lab, ' & '.join(cells)))
    # statistical cost of the correction (per-jet covariance of the core fit and the periphery moment)
    for p, i in pairs:
        ip = polar.EVEN.index(p)
        S = np.array([shifts[t][1][ip] for t in models])
        H = np.array([shifts[t][2][i] for t in models])
        ba = np.sum(S * H) / np.sum(H * H)
        Rh = respH.R[i, polar.THETA.index(p)]
        sj, hj = sJet[p][okh], hv[i][okh]
        C = np.cov(np.array([sj, hj]), aweights=w[okh])
        inflation = np.sqrt(C[0, 0] + ba ** 2 * C[1, 1] - 2 * ba * C[0, 1]) / abs(1 - ba * Rh) / np.sqrt(C[0, 0])
        key = {'Re_rho_pm': 'RePM', 'Re_D': 'ReD'}[p]
        numbers['frameHaloRatio' + key] = '%.2f' % ba
        numbers['frameHaloResp' + key] = '%.3f' % Rh
        numbers['frameHaloInflation' + key] = '%.2f' % inflation
    numbers['frameCoreRespRePM'] = '%.3f' % resp.R[1, polar.THETA.index('Re_rho_pm')]
    # the same periphery moment in tt (l+jets) under CP5-CR2, against the reseeded nominal
    tt = {}
    for tag in ('', '_reseed', '_CP5CR2'):
        dt, vt = vc.loadSample('TTsemi' + tag), vc.loadSample('TTsemi' + tag, 'variants')
        if dt is None or vt is None:
            continue
        kt = vc.channelSelection('TTsemi', dt) & vc.bosonJets('TTsemi', dt) & (dt['V_pt'] >= PT[0]) & \
            (dt['V_pt'] < PT[1]) & np.isfinite(vt['halo__cos2phi'])
        x, wt = vt['halo__cos2phi'][kt], dt['w'][kt]
        tt[tag] = (np.average(x, weights=wt), np.sqrt(np.cov(x, aweights=wt) / kt.sum()),
                   np.sqrt(np.cov(x, aweights=wt) / wt.sum()))
    if len(tt) == 3:
        numbers['frameHaloTTShiftCRtwo'] = '%.4f' % (tt['_CP5CR2'][0] - tt[''][0])
        numbers['frameHaloTTShiftReseed'] = '%.4f' % (tt['_reseed'][0] - tt[''][0])
        numbers['frameHaloTTErr'] = '%.4f' % np.hypot(tt['_CP5CR2'][1], tt[''][1])
        numbers['frameHaloTTLumiErr'] = '%.4f' % tt[''][2]
    with open('frames_table_halo.tex', 'w') as f:
        f.write('%% Generated by make_frames.py; do not edit.\n\\begin{tabular}{lcccccc}\n\\toprule\n')
        f.write('Variation & $\\delta\\langle\\cos2\\phi\\rangle_{\\mathrm{periphery}}$ & $\\delta\\Re\\rho_{+-}$ & '
                'corrected & $\\delta\\langle\\cos\\phi\\rangle_{\\mathrm{periphery}}$ & $\\delta\\Re D$ & '
                'corrected \\\\\n\\midrule\n')
        f.write('\n'.join(hrows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_frames.tex', numbers, __file__)


if __name__ == '__main__':
    main()
