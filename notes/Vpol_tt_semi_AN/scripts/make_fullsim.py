"""Detector level from the 2024 full-simulation pilot (production 20261202_vpolttsemi-pilot2; TWminustoLNu2Q from
20261204_vpolttsemi-pilot3, SAMPLE_TAG): selection and purity of the
hadronic-W jets for two choices of the candidate jet, the composition of the tt candidates, the detector cost of the
estimators, the leptonic W with the reconstructed neutrino, and the projected precision.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis; about 10 GB as a script). Inputs: /uscms_data/d3/srothman/vpolgen/reco/<tag>/<sample>/
nano_*.npz (analysis/studies/vpol/ttRecoRecords.py via submit_ttreco.py), analysis/xsec.yaml. Event weight: genWeight x
pileup weight x sigma L / (sum of genEventSumw of the processed files), L = ttcommon.LUMI. A sample without records is left out (stderr).
tt l+jets: the inclusive sample combined with the m_tt-binned sample (pilot3) for generator m_tt 700-1000 GeV
(stitchSamples: the slice normalised to the inclusive in-window yield after the skim, each sample weighted by its
effective number of events).
Candidate jet: the leading AK8 jet with pT > 200 GeV, |eta| < 2.4, tight ID, lepton-cleaned (records of the sample's tag), or
the leading such jet without a medium b-tagged AK4 jet within Delta R 0.8 (records of the tag + '_bveto').
Selections (cumulative): 'base' one muon or electron (Selection_W*) and the candidate; '+b' at least one AK4 jet outside
the AK8 jet with UParT score above the 2024 medium working point (0.1272, BTV correctionlib
Run3-24CDEReprocessingFGHIPrompt-Summer24-NanoAODv15/2026-10-20, UParTAK4_wp_values) and no such jet inside it; '+m'
soft-drop mass 65-105 GeV; '+top' reconstructed hadronic and leptonic top masses in TOP_HAD and TOP_LEP (topMasses);
'+tag' GloParT3 W vs QCD > 0.5 (illustrative working point).
tt candidate categories (categories): contained W jets (the signal: matched to the hadronic W within Delta R 0.6, both
quarks within 0.8, the top-decay b quarks outside 0.8), uncontained W jets, top jets (a top-decay b inside), other.
Precision: the even parameters per charge for the contained W jets after '+m' and after '+top', response from even event numbers
(true decay angles, production rho of the hadronic W from all recorded events in the pT window: the records are skimmed
on an AK8 jet, a weak decay dependence), covariance from odd ones, debiased information (bvana.polar).
Outputs: fullsim_table_cutflow.tex, fullsim_table_choice.tex, fullsim_table_corr.tex, numbers_fullsim.tex.
"""
import glob
import os
import sys

import numpy as np
import yaml

import anNumbers
import anPaths
import ttcommon as tc
import vpolcommon as vc
from bvana import polar, spin

TAG = '20261202_vpolttsemi-pilot2'
SAMPLE_TAG = {'TWminustoLNu2Q': '20261204_vpolttsemi-pilot3'}   # samples not read from TAG
RECO = os.environ.get('VPOL_RECO', '/uscms_data/d3/srothman/vpolgen/reco')
XSEC = os.path.join(anPaths.REPO, 'analysis', 'xsec.yaml')
BWP = 0.1272
SAMPLES = [('TTtoLNu2Q', 'TTtoLNu2Q_powheg', r'$t\bar t$ ($\ell$+jets)'),
           ('TTto2L2Nu', 'TTto2L2Nu_powheg', r'$t\bar t$ (dilepton)'),
           ('TTto4Q', 'TTto4Q_powheg', r'$t\bar t$ (all-jets)'),
           ('TWminustoLNu2Q', 'TWminustoLNu2Q_powheg', r'$tW^-$ ($\ell$+jets)'),
           ('TbarWplustoLNu2Q', 'TbarWplustoLNu2Q_powheg', r'$\bar tW^+$ ($\ell$+jets)'),
           ('TWminusto2L2Nu', 'TWminusto2L2Nu_powheg', r'$tW^-$ (dilepton)'),
           ('TbarWplusto2L2Nu', 'TbarWplusto2L2Nu_powheg', r'$\bar tW^+$ (dilepton)'),
           ('TBbarQtoLNu-tchannel', 'TBbarQtoLNu-t-channel-4FS_powheg', r'$t$-channel $t$'),
           ('TbarBQtoLNu-tchannel', 'TbarBQtoLNu-t-channel-4FS_powheg', r'$t$-channel $\bar t$'),
           ('WWtoLNu2Q', 'WWtoLNu2Q_powheg', r'$WW\to\ell\nu qq$'),
           ('WZtoLNu2Q', 'WZtoLNu2Q_powheg', r'$WZ\to\ell\nu qq$'),
           ('WZto2L2Q', 'WZto2L2Q_powheg', r'$WZ\to\ell\ell qq$'),
           ('WtoLNu-2Jets_PTLNu-100', 'WtoLNu-2Jets_Bin-PTLNu-100_amcatnloFXFX', r'$W$+jets, $\pt^W$ 100--200'),
           ('WtoLNu-2Jets_PTLNu-200', 'WtoLNu-2Jets_Bin-PTLNu-200_amcatnloFXFX', r'$W$+jets, $\pt^W$ 200--400'),
           ('WtoLNu-2Jets_PTLNu-400', 'WtoLNu-2Jets_Bin-PTLNu-400_amcatnloFXFX', r'$W$+jets, $\pt^W$ 400--600'),
           ('WtoLNu-2Jets_PTLNu-600', 'WtoLNu-2Jets_Bin-PTLNu-600_amcatnloFXFX', r'$W$+jets, $\pt^W>600$'),
           ('DYto2L-2Jets_PTLL-200', 'DYto2L-2Jets_Bin-MLL-50-PTLL-200_amcatnloFXFX', r'DY, $\pt^{\ell\ell}$ 200--400'),
           ('DYto2L-2Jets_PTLL-400', 'DYto2L-2Jets_Bin-MLL-50-PTLL-400_amcatnloFXFX', r'DY, $\pt^{\ell\ell}$ 400--600'),
           ('DYto2L-2Jets_PTLL-600', 'DYto2L-2Jets_Bin-MLL-50-PTLL-600_amcatnloFXFX', r'DY, $\pt^{\ell\ell}>600$')]
CUTS = ['base', '+b', '+m', '+top', '+tag']
TOP_HAD, TOP_LEP = (120.0, 250.0), (110.0, 250.0)     # reconstructed top-mass windows, GeV
EST = [('P2', r'$\hat P_2$', 'P2'), ('cos2phi', r'$\widehat{\cos2\phi}$', 'cos2'), ('D_cos', r'$\hat D_{\cos}$', 'cc')]


KEEP = None     # optional predicate on column names: load() keeps only those, to save memory


def load(sample, tag=TAG):
    files = sorted(glob.glob(os.path.join(RECO, tag, sample, 'nano_*.npz')))
    if not files:
        return None
    parts = []
    for f in files:
        with np.load(f) as z:
            parts.append({k: z[k] for k in z.files if k == 'fileSumw' or KEEP is None or KEEP(k)})
    sumw = sum(float(p['fileSumw'][0]) for p in parts)
    keys = [k for k in parts[0] if k != 'fileSumw']
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    d['sumw'] = sumw
    d['nFiles'] = len(files)
    return d


def topMasses(d):
    """Hadronic (W jet + b) and leptonic (lepton + neutrino + b) top masses, with the assignment of the two most b-like
    AK4 jets outside the W jet that brings both closer to 172.5 GeV (soft-drop mass for the W jet)."""
    p = lambda pre, m: spin.p4(d[pre + 'pt'], d[pre + 'eta'], d[pre + 'phi'], m)
    J = p('jet_', d['jet_msoftdrop'])
    b1, b2 = p('b1_', d['b1_mass']), p('b2_', d['b2_mass'])
    lv = p('lep_', np.zeros(len(d['lep_pt']))) + p('nu_', np.zeros(len(d['nu_pt'])))
    m = lambda P: np.sqrt(np.maximum(P[0] ** 2 - (P[1:] ** 2).sum(axis=0), 0))
    h1, h2, l1, l2 = m(J + b1), m(J + b2), m(lv + b2), m(lv + b1)
    one = np.abs(h1 - 172.5) + np.abs(l1 - 172.5) < np.abs(h2 - 172.5) + np.abs(l2 - 172.5)
    return np.where(one, h1, h2), np.where(one, l1, l2)


def cuts(d):
    base = np.ones(len(d['event']), bool)
    b = base & (d['bScore1'] > BWP) & (d['bScoreIn'] < BWP)
    m = b & (d['jet_msoftdrop'] > 65) & (d['jet_msoftdrop'] < 105)
    mh, ml = topMasses(d)
    top = m & (mh > TOP_HAD[0]) & (mh < TOP_HAD[1]) & (ml > TOP_LEP[0]) & (ml < TOP_LEP[1])
    t = top & (d['jet_gptWvsQCD'] > 0.5)
    return dict(zip(CUTS, (base, b, m, top, t)))


def categories(d):
    """Categories of the tt candidate jets: contained W jets (the signal), uncontained W jets (one decay quark outside
    the jet), top jets (the W with a top-decay b quark inside), other jets."""
    w = d['matched'] & (d['dRb'] > 0.8)
    return {'contained $W$': w & d['contained'], 'uncontained $W$': w & ~d['contained'],
            'top jet ($b$ inside)': d['matched'] & (d['dRb'] <= 0.8), 'other': ~d['matched']}


def harmonics(d, k):
    c, p = d['cosTheta'][k], d['phiStar'][k]
    return {'P2': (3 * c * c - 1) / 2, 'cos2': np.cos(2 * p), 'cc': c * np.cos(p)}


def weighted(suffix, xs):
    data = {}
    for sample, key, lab in SAMPLES:
        d = load(sample, SAMPLE_TAG.get(sample, TAG) + suffix)
        if d is None:
            print('make_fullsim: no records for %s%s, left out' % (sample, suffix), file=sys.stderr)
            continue
        d['w'] = d['genWeight'] * d['puWeight'] * xs[key]['xsec'] * 1e3 * tc.LUMI / d['sumw'] if key is not None \
            else np.ones(len(d['event']))
        d['cuts'] = cuts(d)
        data[sample] = d
    stitch(data, suffix, xs)
    return data


SLICE = ('TTtoLNu2Q_Mtt-700to1000', '20261204_vpolttsemi-pilot3', 'TTtoLNu2Q_Bin-Mtt-700to1000_powheg', (700.0, 1000.0))
STITCH = {}


def stitch(data, suffix, xs):
    """Combines the inclusive tt l+jets sample with the m_tt-binned one (SLICE) in the slice's generator m_tt range."""
    name, tag, key, (lo, hi) = SLICE
    if 'TTtoLNu2Q' not in data:
        return
    sl = load(name, tag + suffix)
    if sl is None or 'gen_mtt' not in data['TTtoLNu2Q']:
        print('make_fullsim: no m_tt slice or no gen_mtt, not stitched', file=sys.stderr)
        return
    sl['w'] = sl['genWeight'] * sl['puWeight'] * xs[key]['xsec'] * 1e3 * tc.LUMI / sl['sumw']
    sl['cuts'] = cuts(sl)
    data['TTtoLNu2Q'], info = stitchSamples(data['TTtoLNu2Q'], sl, lo, hi)
    STITCH.update(info)


def stitchSamples(d, sl, lo, hi):
    """In the window lo <= gen_mtt < hi both samples are kept, the slice normalised to the inclusive in-window yield
    (factor k: the slice cross section need not match the inclusive one's normalisation) and each weighted by its share
    of the effective number of events; outside, the inclusive sample alone. Returns the merged records and
    {k, kErr, fracIn, nSlice, nInclIn}."""
    inW = (d['gen_mtt'] >= lo) & (d['gen_mtt'] < hi)
    neff = lambda w: w.sum() ** 2 / (w ** 2).sum()
    wIn = d['w'][inW]
    k = wIn.sum() / sl['w'].sum()
    nI, nS = neff(wIn), neff(sl['w'])
    info = dict(k=k, kErr=k * np.sqrt(1 / nI + 1 / nS), fracIn=wIn.sum() / d['w'].sum(), nSlice=len(sl['w']),
                nInclIn=int(inW.sum()))
    wIncl = np.where(inW, d['w'] * nI / (nI + nS), d['w'])
    wSl = sl['w'] * k * nS / (nI + nS)
    keys = [x for x in d if x in sl and isinstance(d[x], np.ndarray) and d[x].shape[:1] == d['w'].shape[:1]]
    merged = {x: np.concatenate([d[x], sl[x]]) for x in keys if x not in ('cuts', 'w')}
    merged['w'] = np.concatenate([wIncl, wSl])
    merged['cuts'] = {c: np.concatenate([d['cuts'][c], sl['cuts'][c]]) for c in d['cuts']}
    merged['sumw'], merged['nFiles'] = d['sumw'], d['nFiles'] + sl['nFiles']
    return merged, info


def purity(data):
    """Contained-W purity of the normalised processes per cut, and the composition of the tt l+jets candidates."""
    tt = data['TTtoLNu2Q']
    cat = categories(tt)
    tot = {n: sum(data[s]['w'][data[s]['cuts'][n]].sum() for s, key, _ in SAMPLES if key is not None and s in data)
           for n in CUTS}
    pur = {n: tt['w'][tt['cuts'][n] & cat['contained $W$']].sum() / tot[n] for n in CUTS}
    comp = {n: {c: tt['w'][tt['cuts'][n] & m].sum() / tt['w'][tt['cuts'][n]].sum() for c, m in cat.items()} for n in CUTS}
    return pur, comp, tot


def main():
    xs = yaml.safe_load(open(XSEC))
    numbers = {}
    data = weighted('', xs)
    if STITCH:
        numbers['fsStitchK'] = '%.3f' % STITCH['k']
        numbers['fsStitchKErr'] = '%.3f' % STITCH['kErr']
        numbers['fsStitchFracIn'] = '%.1f' % (100 * STITCH['fracIn'])
        numbers['fsStitchNSlice'] = '%d' % STITCH['nSlice']
        numbers['fsStitchNInclIn'] = '%d' % STITCH['nInclIn']
    dataV = weighted('_bveto', xs)
    pur, comp, tot = purity(data)
    purV, compV, totV = purity(dataV)
    # cutflow (leading-jet choice)
    rows = []
    for sample, key, lab in SAMPLES:
        if sample not in data:
            continue
        d = data[sample]
        cells = [('%.0f' % (d['w'][d['cuts'][n]].sum() + 0.0) if abs(d['w'][d['cuts'][n]].sum()) >= 0.5 else '0')
                 if key is not None else '(%d)' % d['cuts'][n].sum()
                 for n in CUTS]
        rows.append('%s & %d & %s \\\\' % (lab, d['nFiles'], ' & '.join(cells)))
    rows.append('\\midrule')
    rows.append('contained $W$ jets / all normalised & & %s \\\\' % ' & '.join('%.0f\\%%' % (100 * pur[n]) for n in CUTS))
    for c in comp['base']:
        rows.append('\\quad %s, share of $t\\bar t$ ($\\ell$+jets) & & %s \\\\' % (
            c, ' & '.join('%.0f\\%%' % (100 * comp[n][c]) for n in CUTS)))
    with open(os.path.join(anPaths.GENERATED, 'fullsim_table_cutflow.tex'), 'w') as f:
        f.write('%% Generated by make_fullsim.py; do not edit.\n\\begin{tabular}{lr' + 'c' * len(CUTS) + '}\n\\toprule\n')
        f.write('Process & files & %s \\\\\n\\midrule\n' % ' & '.join(['1$\\ell$ + AK8', '+ $b$ tag', '+ $m_{SD}$',
                                                                         '+ $m_t$', '+ $W$ tag']))
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    keyOf = dict(zip(CUTS, ('Base', 'B', 'M', 'Top', 'Tag')))
    tt, ttV = data['TTtoLNu2Q'], dataV['TTtoLNu2Q']
    sig, sigV = categories(tt)['contained $W$'], categories(ttV)['contained $W$']
    for n in CUTS:
        numbers['fsPurity' + keyOf[n]] = '%.0f' % (100 * pur[n])
        numbers['fsPurityVeto' + keyOf[n]] = '%.0f' % (100 * purV[n])
        numbers['fsSignal' + keyOf[n]] = '%.0f' % tt['w'][tt['cuts'][n] & sig].sum()
        numbers['fsSignalVeto' + keyOf[n]] = '%.0f' % ttV['w'][ttV['cuts'][n] & sigV].sum()
        numbers['fsUncont' + keyOf[n]] = '%.0f' % (100 * comp[n]['uncontained $W$'])
    # the two candidate choices side by side
    rows = []
    for n in CUTS:
        s1, s2 = tt['w'][tt['cuts'][n] & sig].sum(), ttV['w'][ttV['cuts'][n] & sigV].sum()
        rows.append('%s & %.0f & %.0f\\%% & %.0f & %.0f\\%% \\\\' % (
            {'base': '1$\\ell$ + AK8', '+b': '+ $b$ tag', '+m': '+ $m_{SD}$', '+top': '+ $m_t$', '+tag': '+ $W$ tag'}[n],
            s1, 100 * pur[n], s2, 100 * purV[n]))
    with open(os.path.join(anPaths.GENERATED, 'fullsim_table_choice.tex'), 'w') as f:
        f.write('%% Generated by make_fullsim.py; do not edit.\n\\begin{tabular}{lcccc}\n\\toprule\n')
        f.write(' & \\multicolumn{2}{c}{leading AK8 jet} & \\multicolumn{2}{c}{leading AK8 jet without $b$ tag} \\\\\n')
        f.write('Selection & contained $W$ jets & purity & contained $W$ jets & purity \\\\\n\\midrule\n')
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    # detector cost: correlation of the reco estimators with the true harmonics, contained W jets
    c = tt['cuts']
    crow = []
    for n in ('base', '+top'):
        k = c[n] & sig & (tt['V_pt'] >= tc.PT_RANGE[0]) & (tt['V_pt'] < tc.PT_RANGE[1])
        h = harmonics(tt, k)
        cells = []
        for est, _, tgt in EST:
            g = tt['jet_all_' + est][k]
            ok = np.isfinite(g)
            cells.append('%.2f' % np.corrcoef(h[tgt][ok], g[ok])[0, 1])
        ok = np.isfinite(tt['Wl_cosTheta'][k]) & np.isfinite(tt['gen_Wl_cosTheta'][k])
        cells.append('%.2f' % np.corrcoef(tt['Wl_cosTheta'][k][ok], tt['gen_Wl_cosTheta'][k][ok])[0, 1])
        crow.append('%s & %d & %s \\\\' % ({'base': '1$\\ell$ + AK8', '+top': '+ $b$ tag + $m_{SD}$ + $m_t$'}[n], k.sum(),
                                           ' & '.join(cells)))
        tagn = 'Base' if n == 'base' else 'Top'
        numbers['fsCorrPTwo' + tagn] = cells[0]
        numbers['fsCorrLep' + tagn] = cells[-1]
    with open(os.path.join(anPaths.GENERATED, 'fullsim_table_corr.tex'), 'w') as f:
        f.write('%% Generated by make_fullsim.py; do not edit.\n\\begin{tabular}{lrcccc}\n\\toprule\n')
        f.write('Selection & $W$ jets & %s & $\\cos\\theta_\\ell$ (reco vs gen) \\\\\n\\midrule\n' %
                ' & '.join(l for _, l, _ in EST))
        f.write('\n'.join(crow) + '\n\\bottomrule\n\\end{tabular}\n')
    # projected precision of the even parameters, contained W jets after +top, per charge
    rng = np.random.default_rng(4)
    for (charge, sgn), stage in [(cs, st) for cs in (('plus', 1), ('minus', -1)) for st in ('+m', '+top')]:
        kall = tt['V_found'] & (np.sign(tt['V_id']) == sgn) & (tt['V_pt'] >= tc.PT_RANGE[0]) & \
            (tt['V_pt'] < tc.PT_RANGE[1]) & (np.abs(tt['V_eta']) < 2.4)
        rgen = spin.extract(tt['thetaStar'][kall], tt['phiStar'][kall], 1.0, tt['w'][kall])[0]
        k = c[stage] & sig & kall
        charge0, charge = charge, charge + ('' if stage == '+top' else 'Mass')
        g = np.array([tt['jet_all_' + e][k] for e in ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')])
        ok = np.all(np.isfinite(g), axis=0)
        g = g[:, ok]
        th, ph, w = tt['thetaStar'][k][ok], tt['phiStar'][k][ok], tt['w'][k][ok]
        A = tt['event'][k][ok] % 2 == 0
        resp = polar.responseMatrix(g[:, A], th[A], ph[A], np.ones(A.sum()), rgen, w[A])
        gB, wB = g[:, ~A], w[~A]
        dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
        cov = (dg * wB) @ dg.T / wB.sum() / w.sum()
        reps = polar.responseReplicas(g[:, A], th[A], ph[A], np.ones(A.sum()), rgen, w[A], nboot=30, rng=rng)
        t = polar.paramsToTheta(rgen)
        s = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t, cov, polar.EVEN))
        numbers['fsSigRhoZero' + charge] = '%.4f' % s[0]
        numbers['fsSigRePM' + charge] = '%.4f' % s[1]
        numbers['fsSigReD' + charge] = '%.4f' % s[3]
        numbers['fsNJets' + charge] = '%d' % ok.sum()
        numbers['fsYield' + charge] = '%.0f' % w.sum()
        charge = charge0
    anNumbers.writeNumbers('numbers_fullsim.tex', numbers, __file__)


if __name__ == '__main__':
    KEEP = lambda k: not k.startswith(('truth_', 'jet_charged_', 'top3_', 'ak4_'))   # columns this script never reads
    main()
