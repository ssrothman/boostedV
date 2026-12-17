"""Truth (production) spin-density matrix of the hadronic W in tt l+jets, per W charge and W pT bin, from the generator
hard-process decay angles (vpolcommon.productionRho: |eta_W| < 2.4, nothing that depends on the decays). Rows 'both' pool
the two charges; their q/qbar-odd parameters (Delta, Re S) average opposite-sign values (W+ from t, W- from tbar).

The samples are the MadEvent decay chain with the hadronic-W requirement, whose decay angles carry the generation
artifact of the note's section "A generation artifact of the MadGraph decay chain" (rho_00 of the hadronic W in the top
frame about 0.004 below LO): the numbers describe these samples, not LO.

Two steps:
    python3 make_truth.py --compute    analysis: the LHE records (a few CPU-minutes; submit_an.py --lazy, or local)
    python3 make_truth.py              report: tables, macros and the figure from the result (seconds)
Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:
<this directory>; fsspec-xrootd for the records on EOS); the report reads no records.
Inputs: analysis: <sample>_lhe.npz (hard-process truth) and _meta.json of the 4M-event set SAMPLES (hadronic W pT > 180
GeV at generation, so the bins from 200 GeV are unbiased), records.readNpz/meta (VPOL_RECORDS, else EOS
records.EOS_DIRS); report: result_truth.json (anResults.readResult).
Outputs: analysis: result_truth.json; report: truth_table.tex, truth_table_fid.tex, numbers_truth.tex,
<figures>/truth_rho.pdf/png (rho_00 per charge with the ratio W-/W+, and Delta per charge with the sum W+ + W-, zero
under CP; error bars: statistical, from the sample size).
"""
import argparse
import os

import numpy as np

import anNumbers
import anResults
from bvana import polar, spin
from vpolconst import CHARGES, PT_BINS, ptBinLabel

tc = anResults.lazyImport('ttcommon')
vc = anResults.lazyImport('vpolcommon')
L = anResults.lazyImport('lheTruth')
rec = anResults.lazyImport('records')
ms = anResults.lazyImport('make_states')    # inputMeta: path, size, sha256 of a record file

FMT = '%.3f'
CH = 'TTsemi'
SAMPLES = ['TTsemi_tmpl%d_r4' % k for k in range(10)]
EDGES = PT_BINS + [np.inf]
XMAX = 1300                      # plotted upper edge of the overflow bin (not drawn while it has < 200 W)
COLS = ['rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D', 'Delta', 'Re_S', 'Im_S']
COLTEX = [r'$\rho_{00}$', r'$\Re\rho_{+-}$', r'$\Im\rho_{+-}$', r'$\Re D$', r'$\Im D$', r'$\Delta$', r'$\Re S$',
          r'$\Im S$']
J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)


def hardProcess(samples):
    """Truth rows of the hadronic W from the hard process (lheTruth): laboratory helicity angles of the fermion, W pT,
    eta and charge, in the layout vpolcommon.productionRho reads; 'fid' the fiducial acceptance of the event (the
    production-level requirements of the selection) and 'fidLep' that of the lepton requirement alone."""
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


def fiducial(d):
    """The fiducial target, the hadronic W weighted with the fiducial acceptance of its event (hardProcess 'fid'), against
    the inclusive target, per charge and W pT bin (rho_00, Re D, Delta): {charge key: [{lo, hi, inclusive, fiducial,
    diffErr (THETA), and for the first bin the lepton-only shift and the fiducial share}]}. The fiducial events are
    nearly a subset, so the uncertainty of the difference is taken as the quadrature difference of the two."""
    out = {}
    for charge, lab, key in [(c[0], c[1], c[2]) for c in CHARGES]:
        out[key] = []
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
            row = dict(lo=lo, hi=hi, inclusive=ti, fiducial=tf, diffErr=np.sqrt(np.maximum(ef ** 2 - ei ** 2, 0)))
            if i == 0:
                kl = base & (d['fidLep'] > 0)
                rl = J9 @ spin.extract(d['thetaStar'][kl], d['phiStar'][kl], 1.0, weights=(d['w'] * d['fidLep'])[kl])[0]
                row['lepShiftRho'] = rl[0] - ti[0]
                row['fidShare'] = (d['w'] * d['fid'])[base].sum() / d['w'][base].sum()
            out[key].append(row)
    return out


def truthTheta(d, lo, hi, charge):
    r, cov = vc.productionRho(CH, d, lo, hi, charge=charge)
    return J9 @ r, J9 @ cov @ J9.T


def compute():
    d = hardProcess(SAMPLES)
    base = np.abs(d['V_eta']) < 2.4
    bins = {}
    for charge, lab, key in [(c[0], c[1], c[2]) for c in CHARGES] + [(None, 'both', 'Both')]:
        bins[key] = []
        for lo, hi in zip(EDGES[:-1], EDGES[1:]):
            sel = base & (d['V_pt'] >= lo) & (d['V_pt'] < hi) & vc.chargeMask(d, charge)
            if sel.sum() < 200:
                bins[key].append(dict(lo=lo, hi=hi, n=int(sel.sum())))
                continue
            t, V = truthTheta(d, lo, hi, charge)
            bins[key].append(dict(lo=lo, hi=hi, n=int(sel.sum()), theta=t, err=np.sqrt(np.diag(V))))
    R = {'theta': list(polar.THETA), 'bins': bins, 'fid': fiducial(d),
         'meta': {'script': os.path.basename(__file__), 'quickStride': rec.quickStride(),
                  'samples': [ms.inputMeta(n) for s in SAMPLES for n in ('%s_lhe.npz' % s, '%s_meta.json' % s)]}}
    print(anResults.writeResult('truth', R))


def report():
    import matplotlib.pyplot as plt
    import anPaths
    import cmsplot
    R = anResults.readResult('truth')
    TH = R['theta']
    rows, numbers, vals = [], {}, {}
    for charge, lab, key in [(c[0], c[1], c[2]) for c in CHARGES] + [(None, 'both', 'Both')]:
        mkey = CH if key == 'Both' else key
        vals[charge] = []
        for b in R['bins'][key]:
            if 'theta' not in b:
                vals[charge].append(None)
                continue
            t, e = np.array(b['theta']), np.array(b['err'])
            vals[charge].append((t, e))
            cells = ['%s \\pm %s' % (FMT % t[TH.index(c)], FMT % e[TH.index(c)]) for c in COLS]
            rows.append('%s & %s & %d & %s \\\\' % (lab, ptBinLabel(b['lo'], b['hi']), b['n'],
                                                     ' & '.join('$%s$' % c for c in cells)))
        rows.append('\\addlinespace')
        first = vals[charge][0][0]
        numbers['truthRhoFirstBin' + mkey] = FMT % first[0]
        numbers['truthDeltaFirstBin' + mkey] = FMT % first[TH.index('Delta')]

    frows = []
    for charge, lab, key in [(c[0], c[1], c[2]) for c in CHARGES]:
        for i, f in enumerate(R['fid'][key]):
            ti, tf, de = (np.array(f[x]) for x in ('inclusive', 'fiducial', 'diffErr'))
            cells = ['$%.3f$ / $%.3f$ ($%+.4f\\pm%.4f$)' % (ti[a], tf[a], tf[a] - ti[a], de[a])
                     for a in (0, TH.index('Re_D'), TH.index('Delta'))]
            frows.append('%s & %s & %s \\\\' % (lab if i == 0 else '', ptBinLabel(f['lo'], f['hi']), ' & '.join(cells)))
            if i == 0:
                numbers['truthFidLepShiftRhoZero' + key] = '%+.4f' % f['lepShiftRho']
                numbers['truthFidShiftRhoZero' + key] = '%+.4f' % (tf[0] - ti[0])
                numbers['truthFidShiftRhoZeroErr' + key] = '%.4f' % de[0]
                numbers['truthFidFrac' + key] = '%.0f' % (100 * f['fidShare'])
        frows.append('\\addlinespace')
    with open(os.path.join(anPaths.GENERATED, 'truth_table_fid.tex'), 'w') as f:
        f.write('%% Generated by make_truth.py; do not edit.\n\\begin{tabular}{llccc}\n\\toprule\n')
        f.write('$W$ & $p_{\\mathrm{T}}^W$ [GeV] & $\\rho_{00}$ & $\\Re D$ & $\\Delta$ \\\\\n'
                ' & & \\multicolumn{3}{c}{inclusive / fiducial (difference)} \\\\\n\\midrule\n')
        f.write('\n'.join(frows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')

    cmsplot.style()
    EDGES_ = [b['lo'] for b in R['bins']['Both']] + [np.inf]
    x = np.array([0.5 * (lo + min(hi, XMAX)) for lo, hi in zip(EDGES_[:-1], EDGES_[1:])])
    xe = np.array([0.5 * (min(hi, XMAX) - lo) for lo, hi in zip(EDGES_[:-1], EDGES_[1:])])
    fig, axs = plt.subplots(2, 2, figsize=(20, 9), sharex='col',
                            gridspec_kw={'height_ratios': [3, 1], 'hspace': 0.05, 'wspace': 0.3})
    ok = [i for i in range(len(x)) if all(vals[c][i] is not None for c, *_ in CHARGES)]
    for col, p in enumerate(('rho_00', 'Delta')):
        i = TH.index(p)
        ax, rax = axs[0, col], axs[1, col]
        for c, lab, _, color in CHARGES:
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
    cmsplot.save(fig, anPaths.figure('truth_rho'))
    with open(os.path.join(anPaths.GENERATED, 'truth_table.tex'), 'w') as f:
        f.write('%% Generated by make_truth.py; do not edit.\n')
        f.write('\\begin{tabular}{llr%s}\n\\toprule\n' % ('c' * len(COLS)))
        f.write('$W$ charge & $p_{\\mathrm{T}}^W$ [GeV] & Bosons & %s \\\\\n\\midrule\n' % ' & '.join(COLTEX))
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_truth.tex', numbers, __file__)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--compute', action='store_true')
    compute() if ap.parse_args().compute else report()


if __name__ == '__main__':
    main()
