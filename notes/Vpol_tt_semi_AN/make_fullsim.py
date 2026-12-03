"""Detector level from the 2024 full-simulation pilot (production 20261202_vpolttsemi-pilot2): selection and purity of the
hadronic-W jets, detector cost of the estimators, and the leptonic W with the reconstructed neutrino.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: /uscms_data/d3/srothman/vpolgen/reco/<tag>/<sample>/
nano_*.npz (analysis/studies/vpol/ttRecoRecords.py via submit_ttreco.py), analysis/xsec.yaml. Event weight: genWeight x
pileup weight x sigma L / (sum of genEventSumw of the processed files), L = ttcommon.LUMI; samples without a cross section
(W+jets, DY) are listed by their unnormalised selected counts.
Selections (cumulative): 'base' one muon or electron (Selection_W*), leading AK8 jet pT > 200 GeV, |eta| < 2.4, tight
ID, lepton-cleaned; '+b' at least one AK4 jet outside the AK8 jet with UParT score above the 2024 medium working point
(0.1272, BTV correctionlib Run3-24CDEReprocessingFGHIPrompt-Summer24-NanoAODv15/2026-10-20, UParTAK4_wp_values) and no
such jet inside it; '+m' soft-drop mass 65-105 GeV; '+tag' GloParT3 W vs QCD > 0.5 (illustrative working point).
Signal W jets: matched to the hadronic W (Delta R < 0.6), both quarks within 0.8, the top-decay b quarks outside 0.8.
Outputs: fullsim_table_cutflow.tex, fullsim_table_corr.tex, numbers_fullsim.tex.
"""
import glob
import os

import numpy as np
import yaml

import anNumbers
import ttcommon as tc
import vpolcommon as vc
from bvana import polar, spin

TAG = '20261202_vpolttsemi-pilot2'
RECO = '/uscms_data/d3/srothman/vpolgen/reco'
XSEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'analysis', 'xsec.yaml')
BWP = 0.1272
SAMPLES = [('TTtoLNu2Q', 'TTtoLNu2Q_powheg', r'$t\bar t$ ($\ell$+jets)'),
           ('TTto2L2Nu', 'TTto2L2Nu_powheg', r'$t\bar t$ (dilepton)'),
           ('TTto4Q', 'TTto4Q_powheg', r'$t\bar t$ (all-jets)'),
           ('TWminusto2L2Nu', 'TWminusto2L2Nu_powheg', r'$tW^-$ (dilepton)'),
           ('TbarWplusto2L2Nu', 'TbarWplusto2L2Nu_powheg', r'$\bar tW^+$ (dilepton)'),
           ('WWtoLNu2Q', 'WWtoLNu2Q_powheg', r'$WW\to\ell\nu qq$'),
           ('WZtoLNu2Q', 'WZtoLNu2Q_powheg', r'$WZ\to\ell\nu qq$'),
           ('WZto2L2Q', 'WZto2L2Q_powheg', r'$WZ\to\ell\ell qq$'),
           ('WtoLNu-2Jets_PTLNu-100', None, r'$W$+jets, $\pt^W$ 100--200'),
           ('WtoLNu-2Jets_PTLNu-200', None, r'$W$+jets, $\pt^W$ 200--400')]
CUTS = ['base', '+b', '+m', '+tag']
EST = [('P2', r'$\hat P_2$', 'P2'), ('cos2phi', r'$\widehat{\cos2\phi}$', 'cos2'), ('D_cos', r'$\hat D_{\cos}$', 'cc')]


def load(sample):
    files = sorted(glob.glob(os.path.join(RECO, TAG, sample, 'nano_*.npz')))
    if not files:
        return None
    parts = [dict(np.load(f)) for f in files]
    sumw = sum(float(p['fileSumw'][0]) for p in parts)
    keys = [k for k in parts[0] if k != 'fileSumw']
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    d['sumw'] = sumw
    d['nFiles'] = len(files)
    return d


def cuts(d):
    base = np.ones(len(d['event']), bool)
    b = base & (d['bScore1'] > BWP) & (d['bScoreIn'] < BWP)
    m = b & (d['jet_msoftdrop'] > 65) & (d['jet_msoftdrop'] < 105)
    t = m & (d['jet_gptWvsQCD'] > 0.5)
    return dict(zip(CUTS, (base, b, m, t)))


def signal(d):
    return d['matched'] & d['contained'] & (d['dRb'] > 0.8)


def harmonics(d, k):
    c, p = d['cosTheta'][k], d['phiStar'][k]
    return {'P2': (3 * c * c - 1) / 2, 'cos2': np.cos(2 * p), 'cc': c * np.cos(p)}


def main():
    xs = yaml.safe_load(open(XSEC))
    rows, numbers = [], {}
    data = {}
    for sample, key, lab in SAMPLES:
        d = load(sample)
        if d is None:
            continue
        data[sample] = d
        if key is not None:
            w = d['genWeight'] * d['puWeight'] * xs[key]['xsec'] * 1e3 * tc.LUMI / d['sumw']
        else:
            w = np.ones(len(d['event']))
        d['w'] = w
        c = cuts(d)
        sig = signal(d)
        cells = []
        for name in CUTS:
            k = c[name]
            if key is None:
                cells.append('(%d)' % k.sum())
            else:
                cells.append('%.0f' % w[k].sum())
            if sample == 'TTtoLNu2Q':
                cells[-1] += ' (%.2f)' % (w[k & sig].sum() / w[k].sum())
        rows.append('%s & %d & %s \\\\' % (lab, d['nFiles'], ' & '.join(cells)))
    tt = data['TTtoLNu2Q']
    c = cuts(tt)
    sig = signal(tt)
    tot = {name: sum(data[s]['w'][cuts(data[s])[name]].sum() for s, key, _ in SAMPLES if key is not None and s in data)
           for name in CUTS}
    rows.append('\\midrule')
    rows.append('purity: signal $W$ jets / all normalised & & %s \\\\' % ' & '.join(
        '%.2f' % (tt['w'][c[n] & sig].sum() / tot[n]) for n in CUTS))
    for n, key in zip(CUTS, ('Base', 'B', 'M', 'Tag')):
        numbers['fsPurity' + key] = '%.2f' % (tt['w'][c[n] & sig].sum() / tot[n])
        numbers['fsSignal' + key] = '%.0f' % tt['w'][c[n] & sig].sum()
    with open('fullsim_table_cutflow.tex', 'w') as f:
        f.write('%% Generated by make_fullsim.py; do not edit.\n\\begin{tabular}{lr' + 'c' * len(CUTS) + '}\n\\toprule\n')
        f.write('Process & files & %s \\\\\n\\midrule\n' % ' & '.join(['1$\\ell$ + AK8', '+ $b$ tag', '+ $m_{SD}$',
                                                                         '+ W tag']))
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    # detector cost: correlation of the reco estimators with the true harmonics, signal W jets, base and +m selection
    crow = []
    for n in ('base', '+m'):
        k = c[n] & sig & (tt['V_pt'] >= tc.PT_RANGE[0]) & (tt['V_pt'] < tc.PT_RANGE[1])
        h = harmonics(tt, k)
        cells = []
        for est, _, tgt in EST:
            g = tt['jet_all_' + est][k]
            ok = np.isfinite(g)
            cells.append('%.2f' % np.corrcoef(h[tgt][ok], g[ok])[0, 1])
        ok = np.isfinite(tt['Wl_cosTheta'][k]) & np.isfinite(tt['gen_Wl_cosTheta'][k])
        cl = np.corrcoef(tt['Wl_cosTheta'][k][ok], tt['gen_Wl_cosTheta'][k][ok])[0, 1]
        cells.append('%.2f' % cl)
        crow.append('%s & %d & %s \\\\' % ({'base': '1$\\ell$ + AK8', '+m': '+ $b$ tag + $m_{SD}$'}[n], k.sum(),
                                           ' & '.join(cells)))
        tagn = 'Base' if n == 'base' else 'Mass'
        numbers['fsCorrPTwo' + tagn] = cells[0]
        numbers['fsCorrLep' + tagn] = cells[-1]
    with open('fullsim_table_corr.tex', 'w') as f:
        f.write('%% Generated by make_fullsim.py; do not edit.\n\\begin{tabular}{lrcccc}\n\\toprule\n')
        f.write('Selection & $W$ jets & %s & $\\cos\\theta_\\ell$ (reco vs gen) \\\\\n\\midrule\n' %
                ' & '.join(l for _, l, _ in EST))
        f.write('\n'.join(crow) + '\n\\bottomrule\n\\end{tabular}\n')
    # projected precision of the even parameters, signal W jets after +m, per charge (response by reweighting the true
    # angles; production rho from all recorded events with the hadronic W in the window: the recorded events are
    # skimmed on an AK8 jet, which depends weakly on the decay)
    for charge, sgn in (('plus', 1), ('minus', -1)):
        kall = tt['V_found'] & (np.sign(tt['V_id']) == sgn) & (tt['V_pt'] >= tc.PT_RANGE[0]) & \
            (tt['V_pt'] < tc.PT_RANGE[1]) & (np.abs(tt['V_eta']) < 2.4)
        rgen = spin.extract(tt['thetaStar'][kall], tt['phiStar'][kall], 1.0, tt['w'][kall])[0]
        k = c['+m'] & sig & kall
        g = np.array([tt['jet_all_' + e][k] for e in ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')])
        ok = np.all(np.isfinite(g), axis=0)
        g = g[:, ok]
        th, ph, w = tt['thetaStar'][k][ok], tt['phiStar'][k][ok], tt['w'][k][ok]
        A = tt['event'][k][ok] % 2 == 0
        resp = polar.responseMatrix(g[:, A], th[A], ph[A], np.ones(A.sum()), rgen, w[A])
        gB, wB = g[:, ~A], w[~A]
        dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
        cov = (dg * wB) @ dg.T / wB.sum() / w.sum()
        t = polar.paramsToTheta(rgen)
        s = np.sqrt(np.diag(polar.projectedCov(resp, t, cov, polar.EVEN)))
        numbers['fsSigRhoZero' + charge] = '%.4f' % s[0]
        numbers['fsSigRePM' + charge] = '%.4f' % s[1]
        numbers['fsSigReD' + charge] = '%.4f' % s[3]
        numbers['fsNJets' + charge] = '%d' % ok.sum()
        numbers['fsYield' + charge] = '%.0f' % w.sum()
    anNumbers.writeNumbers('numbers_fullsim.tex', numbers, __file__)


if __name__ == '__main__':
    main()
