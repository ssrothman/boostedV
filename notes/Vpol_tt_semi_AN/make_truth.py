"""Truth (production) spin-density matrix of the hadronic W in tt l+jets, per W charge and W pT bin, from the generator
hard-process decay angles (vpolcommon.productionRho: |eta_W| < 2.4, nothing that depends on the decays). Rows 'both' pool
the two charges; their q/qbar-odd parameters (Delta, Re S) average opposite-sign values (W+ from t, W- from tbar).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Inputs:
vpolcommon.RECORDS/<sample>_lhe.npz (hard-process truth) and _meta.json of the 4M-event set (hadronic W pT > 180 GeV at
generation, so the bins from 200 GeV are unbiased; TTsemi_ext1 requires top pT > 200 GeV, which removes Ws of softer
tops from the 200-300 GeV bin).
Outputs: truth_table.tex, numbers_truth.tex, <figures>/truth_rho.pdf/png (rho_00 per charge with the ratio W-/W+, and
Delta per charge with the sum W+ + W-, zero under CP; error bars: statistical, from the sample size).
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import ttcommon as tc
import vpolcommon as vc
from bvana import polar, spin

FMT = '%.3f'
CH = 'TTsemi'
SAMPLES = ['TTsemi_tmpl%d_r4' % k for k in range(10)]
EDGES = vc.PT_BINS + [np.inf]
XMAX = 1300                      # plotted upper edge of the overflow bin (not drawn while it has < 200 W)
COLS = ['rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D', 'Delta', 'Re_S', 'Im_S']
COLTEX = [r'$\rho_{00}$', r'$\Re\rho_{+-}$', r'$\Im\rho_{+-}$', r'$\Re D$', r'$\Im D$', r'$\Delta$', r'$\Re S$',
          r'$\Im S$']
J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)


def hardProcess(samples):
    """Truth rows of the hadronic W from the hard process (lheTruth): laboratory helicity angles of the fermion, W pT,
    eta and charge, in the layout vpolcommon.productionRho reads; 'fid' the fiducial acceptance of the event (the
    production-level requirements of the selection) and 'fidLep' that of the lepton requirement alone."""
    import lheTruth as L
    parts = []
    for sample in samples:
        t = tc.loadLHE(sample)
        W, f = L.p4(t, 'Wh'), L.p4(t, 'Wh_f')
        th, ph = spin.helicityAnglesP4(W, f)
        pt = np.hypot(W[1], W[2])
        n = len(pt)
        m = vc.meta(sample)
        Wl, fl = L.p4(t, 'Wl'), L.p4(t, 'Wl_f')
        lep = np.where(t['Wl_id'] > 0, Wl - fl, fl)       # the fermion of W+ -> l nu is the neutrino
        lpt = np.hypot(lep[1], lep[2])
        leta = np.arcsinh(lep[3] / np.maximum(lpt, 1e-9))
        weta, wphi = np.arcsinh(W[3] / pt), np.arctan2(W[2], W[1])

        def etaPhiPt(p):
            ppt = np.hypot(p[1], p[2])
            return np.arcsinh(p[3] / np.maximum(ppt, 1e-9)), np.arctan2(p[2], p[1]), ppt

        dRW = lambda e, p_: np.hypot(e - weta, (p_ - wphi + np.pi) % (2 * np.pi) - np.pi)
        # the production-level requirements of ttcommon.genSelection, with the W direction for the jet axis; the
        # samples have e and mu in equal shares with identical (massless) kinematics, and the records do not keep the
        # flavour, so the lepton requirement enters as the acceptance averaged over the two flavours
        ae = np.abs(leta)
        muOk = (lpt > tc.MU_PT) & (ae < 2.4)
        elOk = (lpt > tc.EL_PT) & (ae < 2.5) & ((ae < 1.4442) | (ae > 1.566))
        lepAcc = 0.5 * muOk + 0.5 * elOk
        bs = [etaPhiPt(L.p4(t, top) - L.p4(t, Wn)) for top, Wn in (('th', 'Wh'), ('tl', 'Wl'))]
        bTag = np.any([(bp > 30) & (np.abs(be) < 2.5) & (dRW(be, bph) > 0.8) for be, bph, bp in bs], axis=0)
        noBIn = np.all([dRW(be, bph) > 0.8 for be, bph, _ in bs], axis=0)
        fid = lepAcc * ((dRW(leta, np.arctan2(lep[2], lep[1])) > 0.8) & bTag & noBIn)
        parts.append({'V_pt': pt, 'V_eta': np.arcsinh(W[3] / pt), 'V_id': t['Wh_id'], 'thetaStar': th, 'phiStar': ph,
                      'pMinus': np.ones(n), 'rec_kind': np.zeros(n), 'fid': fid, 'fidLep': lepAcc,
                      'w': np.full(n, m['sigma_pb'] * 1e3 * vc.LUMI / m['nEvents'] / len(samples))})
    return {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}


def matchingCheck(samples):
    """The LHE events that the legacy mass join (lheTruth.matchByMass) cannot pair with a shower record against all:
    rho_00 of the hadronic W with 200 <= pT < 450 GeV, |eta| < 2.4, both charges, from the hard-process angles."""
    import lheTruth as L
    th, ph, ok, win = [], [], [], []
    for smp in samples:
        lhe, tt = tc.loadLHE(smp), tc.loadTT(smp)
        iL, _ = L.matchByMass(lhe, tt)
        W, f = L.p4(lhe, 'Wh'), L.p4(lhe, 'Wh_f')
        a, b = spin.helicityAnglesP4(W, f)
        pt = np.hypot(W[1], W[2])
        m = np.zeros(len(pt), bool)
        m[iL] = True
        th.append(a), ph.append(b), ok.append(m)
        win.append((pt >= 200) & (pt < 450) & (np.abs(np.arcsinh(W[3] / pt)) < 2.4))
    th, ph, ok, win = (np.concatenate(x) for x in (th, ph, ok, win))
    out = {'truthMatchFrac': '%.1f' % (100 * ok.mean())}
    for key, k in (('Matched', win & ok), ('Unmatched', win & ~ok)):
        r, c = spin.extract(th[k], ph[k], 1.0)
        out['truthRhoZero' + key] = '%.3f' % (J9 @ r)[0]
        out['truthRhoZeroErr' + key] = '%.3f' % np.sqrt((J9 @ c @ J9.T)[0, 0])
    return out


def fiducial(d, numbers):
    """The fiducial target, the hadronic W weighted with the fiducial acceptance of its event (hardProcess 'fid'), against
    the inclusive target, per charge and W pT bin (rho_00, Re D, Delta). The fiducial events are nearly a subset, so the
    uncertainty of the difference is taken as the quadrature difference of the two. Writes truth_table_fid.tex."""
    rows = []
    for charge, lab, key in [(c[0], c[1], c[2]) for c in vc.CHARGES]:
        for i, (lo, hi) in enumerate(zip(EDGES[:-1], EDGES[1:])):
            base = (np.abs(d['V_eta']) < 2.4) & (d['V_pt'] >= lo) & (d['V_pt'] < hi) & vc.chargeMask(d, charge)
            if base.sum() < 200:
                continue
            res = []
            for acc in (np.ones(len(base)), d['fid']):
                k = base & (acc > 0)
                r, c = spin.extract(d['thetaStar'][k], d['phiStar'][k], 1.0, weights=(d['w'] * acc)[k])
                res.append((J9 @ r, np.sqrt(np.diag(J9 @ c @ J9.T))))
            (ti, ei), (tf, ef) = res
            de = np.sqrt(np.maximum(ef ** 2 - ei ** 2, 0))
            cells = []
            for a in (0, polar.THETA.index('Re_D'), polar.THETA.index('Delta')):
                cells.append('$%.3f$ / $%.3f$ ($%+.4f\\pm%.4f$)' % (ti[a], tf[a], tf[a] - ti[a], de[a]))
            rows.append('%s & %s & %s \\\\' % (lab if i == 0 else '', vc.ptBinLabel(lo, hi), ' & '.join(cells)))
            if i == 0:
                kl = base & (d['fidLep'] > 0)
                rl = J9 @ spin.extract(d['thetaStar'][kl], d['phiStar'][kl], 1.0, weights=(d['w'] * d['fidLep'])[kl])[0]
                numbers['truthFidLepShiftRhoZero' + key] = '%+.4f' % (rl[0] - ti[0])
                numbers['truthFidShiftRhoZero' + key] = '%+.4f' % (tf[0] - ti[0])
                numbers['truthFidShiftRhoZeroErr' + key] = '%.4f' % de[0]
                numbers['truthFidFrac' + key] = '%.0f' % (100 * (d['w'] * d['fid'])[base].sum() / d['w'][base].sum())
        rows.append('\\addlinespace')
    with open('truth_table_fid.tex', 'w') as f:
        f.write('%% Generated by make_truth.py; do not edit.\n\\begin{tabular}{llccc}\n\\toprule\n')
        f.write('$W$ & $p_{\\mathrm{T}}^W$ [GeV] & $\\rho_{00}$ & $\\Re D$ & $\\Delta$ \\\\\n'
                ' & & \\multicolumn{3}{c}{inclusive / fiducial (difference)} \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')


def truthTheta(d, lo, hi, charge):
    r, cov = vc.productionRho(CH, d, lo, hi, charge=charge)
    return J9 @ r, J9 @ cov @ J9.T


def main():
    cmsplot.style()
    d = hardProcess(SAMPLES)
    base = np.abs(d['V_eta']) < 2.4
    rows, numbers, vals = [], {}, {}
    for charge, lab, key in [(c[0], c[1], c[2]) for c in vc.CHARGES] + [(None, 'both', '')]:
        vals[charge] = []
        for lo, hi in zip(EDGES[:-1], EDGES[1:]):
            sel = base & (d['V_pt'] >= lo) & (d['V_pt'] < hi) & vc.chargeMask(d, charge)
            if sel.sum() < 200:
                vals[charge].append(None)
                continue
            t, V = truthTheta(d, lo, hi, charge)
            e = np.sqrt(np.diag(V))
            vals[charge].append((t, e))
            cells = ['%s \\pm %s' % (FMT % t[polar.THETA.index(c)], FMT % e[polar.THETA.index(c)]) for c in COLS]
            rows.append('%s & %s & %d & %s \\\\' % (lab, vc.ptBinLabel(lo, hi), sel.sum(),
                                                     ' & '.join('$%s$' % c for c in cells)))
        rows.append('\\addlinespace')
        first = vals[charge][0][0]
        numbers['truthRhoFirstBin' + (key or CH)] = FMT % first[0]
        numbers['truthDeltaFirstBin' + (key or CH)] = FMT % first[polar.THETA.index('Delta')]

    fiducial(d, numbers)
    numbers.update(matchingCheck(SAMPLES[:3]))
    x = np.array([0.5 * (lo + min(hi, XMAX)) for lo, hi in zip(EDGES[:-1], EDGES[1:])])
    xe = np.array([0.5 * (min(hi, XMAX) - lo) for lo, hi in zip(EDGES[:-1], EDGES[1:])])
    fig, axs = plt.subplots(2, 2, figsize=(20, 9), sharex='col',
                            gridspec_kw={'height_ratios': [3, 1], 'hspace': 0.05, 'wspace': 0.3})
    ok = [i for i in range(len(x)) if all(vals[c][i] is not None for c, *_ in vc.CHARGES)]
    for col, p in enumerate(('rho_00', 'Delta')):
        i = polar.THETA.index(p)
        ax, rax = axs[0, col], axs[1, col]
        for c, lab, _, color in vc.CHARGES:
            ax.errorbar(x[ok], [vals[c][j][0][i] for j in ok], yerr=[vals[c][j][1][i] for j in ok], xerr=xe[ok],
                        fmt='o', color=color, label=lab)
        a = np.array([vals[1][j][0][i] for j in ok])
        b = np.array([vals[-1][j][0][i] for j in ok])
        ea = np.array([vals[1][j][1][i] for j in ok])
        eb = np.array([vals[-1][j][1][i] for j in ok])
        if p == 'rho_00':   # independent W+ and W- samples: uncorrelated ratio
            rax.errorbar(x[ok], b / a, yerr=np.abs(b / a) * np.hypot(ea / a, eb / b), xerr=xe[ok], fmt='o', color='k')
            rax.axhline(1, color='gray', lw=0.8)
            rax.set_ylabel(r'$W^-/W^+$')
            ax.set_ylabel(r'$\rho_{00}$ (lab helicity frame, truth)')
        else:
            rax.errorbar(x[ok], a + b, yerr=np.hypot(ea, eb), xerr=xe[ok], fmt='o', color='k')
            rax.axhline(0, color='gray', lw=0.8)
            rax.set_ylabel(r'$W^+ + W^-$')
            ax.axhline(0, color='gray', lw=0.8)
            ax.set_ylabel(r'$\Delta$ (lab helicity frame, truth)')
        rax.set_xlabel(r'$p_{T}^{W}$ [GeV]')
        cmsplot.label(ax)
        cmsplot.legend(ax)
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'truth_rho'))
    with open('truth_table.tex', 'w') as f:
        f.write('%% Generated by make_truth.py; do not edit.\n')
        f.write('\\begin{tabular}{llr%s}\n\\toprule\n' % ('c' * len(COLS)))
        f.write('$W$ charge & $p_{\\mathrm{T}}^W$ [GeV] & Bosons & %s \\\\\n\\midrule\n' % ' & '.join(COLTEX))
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_truth.tex', numbers, __file__)


if __name__ == '__main__':
    main()
