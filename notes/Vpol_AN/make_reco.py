"""Full-simulation Z(ll)+V study on production 20261126_zxcareful-step6b (ZX_careful settled selection, leading jet).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/reco_<sample>_jets.npz from
analysis/studies/vpol/recoRecords.py (ZZto2L2Q, WZto2L2Q; DY PTLL-binned, a subset of files scaled to the full sample).
Signal: leading jets matched to the hadronic V (Delta R < 0.6); background: unmatched leading jets of the signal samples
and DY leading jets.
Outputs: reco_table_corr.tex (estimator-truth correlations, reco and generator jets), reco_table_sel.tex (tagging
options: yields, purity, rho_00 sculpting, precision without and with background), reco_table_det.tex (constituent
variations), numbers_reco.tex, <figures>/reco_tag_costheta.pdf/png (tagging efficiency against |cos theta*|; errors:
binomial with weights).
Taggers: mass-correlated ParticleNet (max of W, Z vs QCD); mass-decorrelated ParticleNet (max of Xqq, Xcc, Xbb vs QCD);
GloParT3 (Xqq+Xcs+Xcc+Xbb vs QCD; Xbb vs QCD for the bb tag and veto); the decorrelated ones at the Drell-Yan efficiency
of the mass-correlated working points.
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import vpolcommon as vc
from bvana import polar, spin

EST = ['P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin']
SIG = ['ZZto2L2Q_powheg', 'WZto2L2Q_powheg']
DY = ['DYto2L-4Jets_MLL-50_PTLL-200to400_MLM', 'DYto2L-4Jets_MLL-50_PTLL-400to600_MLM',
      'DYto2L-4Jets_MLL-50_PTLL-600_MLM']
PT = (200, 450)
COS_EDGES = np.linspace(0, 1, 11)
SHIFT = np.array([0.2, 0.1, 0.0, 0.05, 0.0, 0.0, 0.0, 0.0])   # closure target minus production, THETA order
MSD = lambda d: (d['jet_sdMass'] >= 65) & (d['jet_sdMass'] < 105)
PNET_MC = lambda d: np.maximum(d['jet_pnetW'], d['jet_pnetZ'])                        # mass-correlated
PNET_MD = lambda d: np.maximum.reduce([d['jet_pnetXqq'], d['jet_pnetXcc'], d['jet_pnetXbb']])   # mass-decorrelated
GPT_X = lambda d: d['jet_gptXqq'] + d['jet_gptXcs'] + d['jet_gptXcc'] + d['jet_gptXbb']
GPT_MD = lambda d: GPT_X(d) / (GPT_X(d) + d['jet_gptQCD'])                            # GloParT3, X(2 prong) vs QCD
GPT_BB = lambda d: d['jet_gptXbb'] / (d['jet_gptXbb'] + d['jet_gptQCD'])
# (label, numbers key, selection); the ParticleNet working points of the first study, then the other taggers at the
# Drell-Yan efficiency of mass window + mass-correlated ParticleNet > 0.95 and > 0.98 (thresholds found on DY jets)
TAGS = [('none', 'None', lambda d: np.ones(len(d['event']), bool)),
        ('$m_{\\mathrm{SD}}$ 65--105', 'Msd', MSD),
        ('$m$ 65--105', 'M', lambda d: (d['jet_mass'] >= 65) & (d['jet_mass'] < 105)),
        ('$m_{\\mathrm{SD}}$ + PNet $> 0.8$', 'PnetA', lambda d: MSD(d) & (PNET_MC(d) > 0.8)),
        ('$m_{\\mathrm{SD}}$ + PNet $> 0.95$', 'PnetB', lambda d: MSD(d) & (PNET_MC(d) > 0.95)),
        ('$m_{\\mathrm{SD}}$ + PNet $> 0.98$', 'PnetC', lambda d: MSD(d) & (PNET_MC(d) > 0.98))]
MATCHED = [('PNet MD', 'PnetMd', PNET_MD), ('GloParT MD', 'Gpt', GPT_MD)]
MATCH_REF = (('B', 0.95), ('C', 0.98))


def load(sample, kind='jets'):
    with np.load('%s/reco_%s_%s.npz' % (vc.RECORDS, sample, kind)) as f:
        return {k: f[k] for k in f.files}


def productionRho(t, lo, hi):
    """Production rho of the hadronic V (reco truth rows: leptonic selection only) with lo <= pT_V < hi, |eta_V| < 2.4."""
    k = (t['V_pt'] >= lo) & (t['V_pt'] < hi) & (np.abs(t['V_eta']) < 2.4)
    return spin.extract(t['thetaStar'][k], t['phiStar'][k], t['pMinus'][k], weights=t['w'][k])[0]


def cat(ds):
    keys = set.intersection(*(set(d) for d in ds))
    return {k: np.concatenate([d[k] for d in ds]) for k in keys}


def g(d, k, prefix='', axis='jet', st='all'):
    return np.array([d['%s%s_%s_%s' % (prefix, axis, st, e)][k] for e in EST])


def corr(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    return np.corrcoef(a[ok], b[ok])[0, 1]


def truthHarm(d):
    c, s, p = d['cosTheta'], np.sin(d['thetaStar']), d['phiStar']
    return {'P2': (3 * c * c - 1) / 2, 'cos2phi': np.cos(2 * p), 'sDcos': s * c * np.cos(p), 'D_cos': c * np.cos(p)}


def weightedCov(x, w):
    m = (x * w).sum(axis=1) / w.sum()
    dx = x - m[:, None]
    return m, (dx * w) @ dx.T / w.sum()


def main():
    numbers = {}
    s = cat([load(x) for x in SIG])
    b = cat([load(x) for x in DY])
    rGen = productionRho(cat([load(x, 'truth') for x in SIG]), *PT)
    tGen = polar.paramsToTheta(rGen)
    numbers['recoRhoZeroProduction'] = '%.3f' % rGen[1]
    inPt = lambda d: (d['jet_pt'] >= PT[0]) & (d['jet_pt'] < PT[1])
    # boson jets are binned in the true V pT, the bin of their production-rho reference; other jets in jet pT
    inPtV = lambda d: (d['V_pt'] >= PT[0]) & (d['V_pt'] < PT[1]) & (d['jet_pt'] >= 200)
    fin = lambda d, pre='': np.all(np.isfinite(g(d, slice(None), pre)), axis=0)
    bos = s['matched'].astype(bool)

    # estimator-truth correlations
    tru = truthHarm(s)
    rows = []
    k0 = bos & inPtV(s) & s['gen_found'].astype(bool)
    for pre, lab in (('', 'reco'), ('gen_', 'generator')):
        for ax in ('jet', 'truth'):
            for st in ('all', 'charged'):
                rows.append('%s & %s & %s & %s \\\\' % (lab, {'jet': 'jet', 'truth': 'true $V$'}[ax], st, ' & '.join(
                    '%.2f' % corr(s['%s%s_%s_%s' % (pre, ax, st, e)][k0], tru[e][k0]) for e in tru)))
    with open('reco_table_corr.tex', 'w') as f:
        f.write('%% Generated by make_reco.py; do not edit.\n\\begin{tabular}{lllcccc}\n\\toprule\n')
        f.write('Level & Axis & Particles & $\\hat P_2$ & $\\cos2\\phi$ & $sc\\cos\\phi$ & $c\\cos\\phi$ \\\\\n'
                '\\midrule\n' + '\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    numbers['recoCorrPTwo'] = '%.2f' % corr(s['jet_all_P2'][k0], tru['P2'][k0])
    numbers['recoCorrPTwoGen'] = '%.2f' % corr(s['gen_jet_all_P2'][k0], tru['P2'][k0])
    numbers['recoBosonFraction'] = '%.2f' % (s['w'][bos & inPt(s)].sum() / s['w'][inPt(s)].sum())

    # tagging options
    rows, ref = [], None
    inPtB = (b['jet_pt'] >= PT[0]) & (b['jet_pt'] < PT[1])
    tags = list(TAGS)
    for wpKey, wp in MATCH_REF:
        refEff = b['w'][inPtB & MSD(b) & (PNET_MC(b) > wp)].sum()
        for lab, key, score in MATCHED:
            sc = score(b)
            kk = inPtB & MSD(b)
            order = np.argsort(-sc[kk])
            cum = np.cumsum(b['w'][kk][order])
            thr = sc[kk][order][np.searchsorted(cum, refEff)]
            tags.append(('$m_{\\mathrm{SD}}$ + %s $> %.3f$' % (lab, thr), key + wpKey,
                         (lambda score_, thr_: lambda d: MSD(d) & (score_(d) > thr_))(score, thr)))
            numbers['recoThr' + key + wpKey] = '%.3f' % thr
            if wpKey == 'C':     # the same Drell-Yan efficiency without the mass window: the tagger's own sculpting
                order = np.argsort(-sc[inPtB])
                cum = np.cumsum(b['w'][inPtB][order])
                thr = sc[inPtB][order][np.searchsorted(cum, refEff)]
                tags.append(('%s $> %.3f$ (no mass window)' % (lab, thr), key + 'NoM',
                             (lambda score_, thr_: lambda d: score_(d) > thr_)(score, thr)))
    # Z -> bb tag and b veto (GloParT3 Xbb vs QCD), threshold 0.9 (not tuned)
    tags.append(('$m_{\\mathrm{SD}}$ + GloParT $X_{bb}>0.9$', 'Bb', lambda d: MSD(d) & (GPT_BB(d) > 0.9)))
    tags.append(('as GloParT MD (C), $X_{bb}<0.9$', 'Bveto',
                 lambda d: [t for t in tags if t[1] == 'GptC'][0][2](d) & (GPT_BB(d) < 0.9)))
    effs = {}
    for name, key, tag in tags:
        ks = bos & inPtV(s) & tag(s) & fin(s)
        kn = ~bos & inPt(s) & tag(s) & fin(s)
        kb = inPt(b) & tag(b) & fin(b)
        S, Bn, Bd = s['w'][ks].sum(), s['w'][kn].sum(), b['w'][kb].sum()
        r = spin.extract(s['thetaStar'][ks], s['phiStar'][ks], s['pMinus'][ks], s['w'][ks])[0]
        ref = r[1] if ref is None else ref
        resp = polar.responseMatrix(g(s, ks), s['thetaStar'][ks], s['phiStar'][ks], s['pMinus'][ks], rGen, s['w'][ks])
        sig = lambda cov: np.sqrt(np.diag(polar.projectedCov(resp, tGen, cov, polar.EVEN)))
        _, cS = weightedCov(g(s, ks), s['w'][ks])
        _, cT = weightedCov(np.concatenate([g(s, ks), g(s, kn), g(b, kb)], axis=1),
                            np.concatenate([s['w'][ks], s['w'][kn], b['w'][kb]]))
        sS, sSB = sig(cS / S), sig(cT * (S + Bn + Bd) / S ** 2)
        # ideal (true angles, flavour blind), same jets
        cc, ss, pp = s['cosTheta'][ks], np.sin(s['thetaStar'][ks]), s['phiStar'][ks]
        gi = np.array([(3 * cc * cc - 1) / 2, np.cos(2 * pp), np.sin(2 * pp), ss * cc * np.cos(pp), ss * cc * np.sin(pp)])
        respI = polar.responseMatrix(gi, s['thetaStar'][ks], s['phiStar'][ks], s['pMinus'][ks], rGen, s['w'][ks])
        _, cI = weightedCov(gi, s['w'][ks])
        sI = np.sqrt(np.diag(polar.projectedCov(respI, tGen, cI / S, polar.EVEN)))
        # reweighted closure: the odd-numbered jets reweighted (true decay angles) to a target rho away from the
        # production one, fitted with the response of the even-numbered jets; pulls of the ratio model and of the linear
        # model (a = 0)
        A, Bh = ks & (s['event'] % 2 == 0), ks & (s['event'] % 2 == 1)
        respA = polar.responseMatrix(g(s, A), s['thetaStar'][A], s['phiStar'][A], s['pMinus'][A], rGen, s['w'][A])
        tT = tGen + SHIFT
        rw = polar.decayDensity(s['thetaStar'][Bh], s['phiStar'][Bh], polar.thetaToParams(tT), s['pMinus'][Bh]) / \
            polar.decayDensity(s['thetaStar'][Bh], s['phiStar'][Bh], rGen, s['pMinus'][Bh])
        gB, cB = polar.meanAndCov(g(s, Bh), s['w'][Bh] * rw)
        fixedT = dict(zip(polar.ODD, tT[5:]))
        vB, VB = polar.fitTheta(gB, cB, respA, polar.EVEN, fixedT)
        vL, _ = polar.fitTheta(gB, cB, polar.Response(respA.c, respA.R, np.zeros(8)), polar.EVEN, fixedT)
        pull, pullLin = ((v[0] - tT[0]) / np.sqrt(VB[0, 0]) for v in (vB, vL))
        numbers['recoSigRePMSB' + key] = '%.3f' % sSB[1]
        rows.append('%s & %.0f & %.0f & %.0f & %.3f & %+.3f & %.3f & %.3f & %.3f & %.3f & %.3f & %+.1f & %+.1f \\\\' % (
            name, S, Bn, Bd, S / (S + Bn + Bd), r[1] - ref, sI[0], sS[0], sSB[0], sS[1], sSB[1], pull, pullLin))
        # tagging efficiency of boson jets against |cos theta*| (relative to the jets without tag)
        if key in ('Msd', 'PnetC', 'GptC', 'GptNoM'):
            k0 = bos & inPtV(s) & fin(s)
            ac = np.abs(s['cosTheta'][k0])
            num = np.histogram(ac, COS_EDGES, weights=s['w'][k0] * tag(s)[k0])[0]
            den = np.histogram(ac, COS_EDGES, weights=s['w'][k0])[0]
            n2 = np.histogram(ac, COS_EDGES, weights=(s['w'][k0] ** 2) * tag(s)[k0])[0]
            d2 = np.histogram(ac, COS_EDGES, weights=s['w'][k0] ** 2)[0]
            e = num / den
            effs[(name, key)] = (e, np.sqrt(np.clip(n2 * (1 - 2 * e) + e ** 2 * d2, 0, None)) / den)
        numbers['recoPurity' + key] = '%.3f' % (S / (S + Bn + Bd))
        numbers['recoSigRhoZeroSB' + key] = '%.3f' % sSB[0]
        numbers['recoSigRhoZeroS' + key] = '%.3f' % sS[0]
        numbers['recoSculpt' + key] = '%+.3f' % (r[1] - ref)
    with open('reco_table_sel.tex', 'w') as f:
        f.write('%% Generated by make_reco.py; do not edit.\n\\begin{tabular}{lrrrcrcccccrr}\n\\toprule\n')
        f.write('Tag & $S$ & $B_{\\mathrm{non}}$ & $B_{\\mathrm{DY}}$ & $S/(S+B)$ & $\\delta\\rho_{00}^{\\mathrm{app}}$ & '
                '\\multicolumn{3}{c}{$\\sigma(\\rho_{00})$} & \\multicolumn{2}{c}{$\\sigma(\\Re\\rho_{+-})$} & '
                '\\multicolumn{2}{c}{Closure pull} \\\\\n'
                ' & & & & & & ideal & $S$ & $S+B$ & $S$ & $S+B$ & ratio & linear \\\\\n\\midrule\n' + '\n'.join(rows) +
                '\n\\bottomrule\n\\end{tabular}\n')

    cmsplot.style()
    fig, ax = plt.subplots()
    x = 0.5 * (COS_EDGES[1:] + COS_EDGES[:-1])
    for (name, key), (e, err) in effs.items():
        ax.errorbar(x, e, yerr=err, xerr=0.5 * np.diff(COS_EDGES), fmt='o', label=name)
    ax.set_xlabel(r'$|\cos\theta^{*}|$ (true)')
    ax.set_ylabel('Tagging efficiency of boson jets')
    ax.set_ylim(0, 1.3)
    ax.text(0.04, 0.05, r'$Z(\ell\ell)+V$, $%d<p_{T}^{V}<%d$ GeV' % PT, transform=ax.transAxes, fontsize=16)
    cmsplot.label(ax, lumi=None)
    cmsplot.legend(ax)
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'reco_tag_costheta'))

    # constituent variations: nominal response, varied pseudo-data (same events)
    ks = bos & inPtV(s) & fin(s)
    resp = polar.responseMatrix(g(s, ks), s['thetaStar'][ks], s['phiStar'][ks], s['pMinus'][ks], rGen, s['w'][ks])
    fixed = dict(zip(polar.ODD, tGen[5:]))
    gbar, cov = polar.meanAndCov(g(s, ks), s['w'][ks])
    v0, V0 = polar.fitTheta(gbar, cov, resp, polar.EVEN, fixed)
    rows = []
    for var, lab in (('NhUp', 'neutral hadrons $+5\\%$'), ('PhUp', 'photons $+2\\%$'), ('ChUp', 'charged $+1\\%$'),
                     ('TrkLoss', 'charged-track loss $2\\%$')):
        gv = g(s, ks, prefix='var%s_' % var)
        ok = np.all(np.isfinite(gv), axis=0)
        gbv, covv = polar.meanAndCov(gv[:, ok], s['w'][ks][ok])
        vv, _ = polar.fitTheta(gbv, covv, resp, polar.EVEN, fixed)
        rows.append('%s & %s \\\\' % (lab, ' & '.join('%+.4f' % x for x in (vv - v0)[:3])))
        numbers['recoDet' + var] = '%.4f' % abs((vv - v0)[0])
    with open('reco_table_det.tex', 'w') as f:
        f.write('%% Generated by make_reco.py; do not edit.\n\\begin{tabular}{lccc}\n\\toprule\n')
        f.write('Variation & $\\delta\\rho_{00}$ & $\\delta\\Re\\rho_{+-}$ & $\\delta\\Im\\rho_{+-}$ \\\\\n\\midrule\n' +
                '\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_reco.tex', numbers, __file__)


if __name__ == '__main__':
    main()
