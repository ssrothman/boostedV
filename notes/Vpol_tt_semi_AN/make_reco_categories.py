"""Detector-level categories of the hadronic top from the full-simulation pilot (make_fullsim records, the tt l+jets m_tt
slice stitched): boosted top, boosted W and resolved, exclusive in this order, within the pilot records (an AK8 jet
above 200 GeV, so the resolved category covers only events that also have such a jet).

Common: one lepton (Selection_W*), the leading AK4 b score outside the AK8 jet above the 2024 medium working point
(make_fullsim.BWP).
  top: candidate AK8 jet pT > 400 GeV, soft-drop mass 140-220 GeV, GloParT3 TopbWqq > 0.5 (illustrative); W = the
       three-subjet pair without the most b-like subjet (top3 'btag'); signal = the pair matches both W quarks;
  W:   make_fullsim '+m' (b tag outside, none inside, soft-drop mass 65-105 GeV); signal = contained W jet;
  res: a b-tagged AK4 jet and the pair of other AK4 jets with mass closest to M_W within 60-100 GeV; signal = the two jets
       within Delta R 0.4 of the two W quarks; estimators of the two jets as quarks (make_categories.resolvedEstimators).
Per category: yield per 100 fb^-1 (all samples), purity (boosted top: also how often each subjet-pair choice is right
in the tt candidates, rcTopPair*), and sigma(rho_00), sigma(Re D) per 100 fb^-1 for the signal
(even parameters, odd fixed; response from the tt l+jets candidates of the category with the true decay angles and the
production rho of all recorded W in the category's W pT range as the reference, debiased information, bvana.polar).

Environment: mambaforge dev or coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this
directory>). Inputs: make_fullsim.RECO records. Outputs: recocat_table.tex, numbers_recocat.tex.
"""
import itertools

import numpy as np
import yaml

import anNumbers
import make_categories as mc
import make_fullsim as fs
from bvana import polar, spin

EVEN_EST = mc.EVEN_EST
NBOOT = 20


def resolved(d):
    """Mass of the best non-b pair and its estimators (nan without a pair)."""
    n = len(d['event'])
    pt, eta, phi, m, b = (d['ak4_' + k].astype(float) for k in ('pt', 'eta', 'phi', 'mass', 'b'))
    nonb = np.isfinite(pt) & ~(b > fs.BWP)
    p4 = np.stack([np.sqrt((pt * np.cosh(eta)) ** 2 + m ** 2), pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)])
    best, pair = np.full(n, np.inf), np.full((n, 2), -1)
    for i, j in itertools.combinations(range(pt.shape[1]), 2):
        ok = nonb[:, i] & nonb[:, j]
        P = p4[:, :, i] + p4[:, :, j]
        mm = np.sqrt(np.clip(P[0] ** 2 - (P[1:] ** 2).sum(axis=0), 0, None))
        better = ok & (np.abs(mm - mc.MW) < best)
        best[better] = np.abs(mm - mc.MW)[better]
        pair[better] = (i, j)
    has = pair[:, 0] >= 0
    r = np.arange(n)[has]
    i, j = pair[has, 0], pair[has, 1]
    j1 = {'p4': p4[:, r, i], 'q': np.zeros(has.sum())}
    j2 = {'p4': p4[:, r, j], 'q': np.zeros(has.sum())}
    g = np.full((len(EVEN_EST), n), np.nan)
    mass = np.full(n, np.nan)
    match = np.zeros(n, bool)
    if has.any():
        gg, mm = mc.resolvedEstimators(j1, j2)
        g[:, has] = np.stack([gg[k] for k in EVEN_EST])
        mass[has] = mm
        q1, q2 = d['ak4_dRq1'][r], d['ak4_dRq2'][r]
        match[has] = ((q1[np.arange(len(r)), i] < 0.4) & (q2[np.arange(len(r)), j] < 0.4)) | \
            ((q1[np.arange(len(r)), j] < 0.4) & (q2[np.arange(len(r)), i] < 0.4))
    return g, mass, match


def assign(d):
    bOut = d['bScore1'] > fs.BWP
    top = bOut & (d['jet_pt'] > 400) & (d['jet_msoftdrop'] > 140) & (d['jet_msoftdrop'] < 220) & \
        (d['jet_gptTopbWqq'] > 0.5) & np.isfinite(d['top3_btag__P2'])
    W = d['cuts']['+m'] & ~top
    gR, mR, matchR = resolved(d)
    res = bOut & (mR > 60) & (mR < 100) & ~top & ~W & np.all(np.isfinite(gR), axis=0)
    gT = np.stack([d['top3_btag__' + k] for k in EVEN_EST])
    gW = np.stack([d['jet_all_' + k] for k in EVEN_EST])
    sig = {'top': d['top3_btag_correct'] > 0, 'W': d['contained'] & (d['dRb'] > 0.8), 'res': matchR}
    return {'top': (top, gT, sig['top']), 'W': (W, gW, sig['W']), 'res': (res, gR, sig['res'])}


def precision(d, k, g, sgn, rng):
    """sigma(rho_00), sigma(Re D) of the selected events k; the reference is the production rho of all recorded W of the
    charge in the W pT range of the selection (5-95% quantiles), before the decay-dependent selection."""
    th, ph, w = d['thetaStar'][k], d['phiStar'][k], d['w'][k]
    lo, hi = np.quantile(d['V_pt'][k], [0.05, 0.95])
    kall = d['V_found'] & (np.sign(d['V_id']) == sgn) & (d['V_pt'] >= lo) & (d['V_pt'] < hi) & \
        (np.abs(d['V_eta']) < 2.4) & np.isfinite(d['thetaStar'])
    r0 = spin.extract(d['thetaStar'][kall], d['phiStar'][kall], 1.0, d['w'][kall])[0]
    one = np.ones(k.sum())
    resp = polar.responseMatrix(g[:, k], th, ph, one, r0, w)
    reps = polar.responseReplicas(g[:, k], th, ph, one, r0, w, nboot=NBOOT, rng=rng)
    dg = g[:, k] - np.average(g[:, k], axis=1, weights=w)[:, None]
    cov = (dg * w) @ dg.T / w.sum() / w.sum()
    s = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, polar.paramsToTheta(r0), cov, polar.EVEN))
    return s[0], s[3]


COLUMNS = {'event', 'genWeight', 'puWeight', 'gen_mtt', 'bScore1', 'bScoreIn', 'jet_msoftdrop', 'jet_gptWvsQCD',
           'jet_gptTopbWqq', 'contained', 'dRb', 'matched', 'cosTheta', 'thetaStar', 'phiStar', 'top3_btag_correct',
           'top3_mass_correct'} | {'%s_%s' % (o, v) for o in ('jet', 'b1', 'b2', 'lep', 'nu') for v in
                                   ('pt', 'eta', 'phi', 'mass')} | \
    {'jet_all_' + e for e in EVEN_EST} | {'top3_btag__' + e for e in EVEN_EST}


def keep(name):
    return name in COLUMNS or name.startswith(('ak4_', 'V_'))


def main():
    fs.KEEP = keep
    xs = yaml.safe_load(open(fs.XSEC))
    data = fs.weighted('', xs)
    rng = np.random.default_rng(31)
    cats = {s: assign(d) for s, d in data.items() if 'ak4_pt' in d}
    numbers, rows = {}, []
    tt = data['TTtoLNu2Q']
    for cat, lab in (('top', 'boosted top'), ('W', 'boosted $W$'), ('res', 'resolved')):
        tot = sum(data[s]['w'][cats[s][cat][0]].sum() for s in cats)
        k, g, sig = cats['TTtoLNu2Q'][cat]
        sigY = tt['w'][k & sig].sum()
        cells = []
        for sgn, ch in ((1, 'plus'), (-1, 'minus')):
            ks = k & sig & (np.sign(tt['V_id']) == sgn) & np.isfinite(tt['thetaStar'])
            sR, sD = precision(tt, ks, g, sgn, rng) if ks.sum() > 100 else (np.nan, np.nan)
            cells += ['%.3f' % sR, '%.3f' % sD]
            key = {'top': 'Top', 'W': 'W', 'res': 'Res'}[cat]
            numbers['rcSig%sRhoZero%s' % (key, ch)] = '%.3f' % sR
        key = {'top': 'Top', 'W': 'W', 'res': 'Res'}[cat]
        numbers['rcYield' + key] = '%.0f' % tot
        numbers['rcPurity' + key] = '%.0f' % (100 * sigY / tot)
        numbers['rcN' + key] = '%d' % int((k & sig).sum())
        if cat == 'top':                   # pair choice in the tt candidates: least b-like subjet out, or mass closest to M_W
            for choice in ('btag', 'mass'):
                numbers['rcTopPair%s' % choice.capitalize()] = '%.0f' % (
                    100 * np.average(tt['top3_%s_correct' % choice][k] > 0, weights=tt['w'][k]))
        rows.append('%s & %.0f & %.0f\\%% & %d & %s \\\\' % (lab, tot, 100 * sigY / tot, int((k & sig).sum()),
                                                            ' & '.join(cells)))
    with open('recocat_table.tex', 'w') as f:
        f.write('%% Generated by make_reco_categories.py; do not edit.\n\\begin{tabular}{lccccccc}\n\\toprule\n')
        f.write('category & events / $100\\fbinv$ & purity & signal (simulated) & $\\sigma(\\rhoz)$, $W^+$ & '
                '$\\sigma(\\Re D)$, $W^+$ & $\\sigma(\\rhoz)$, $W^-$ & $\\sigma(\\Re D)$, $W^-$ \\\\\n\\midrule\n')
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_recocat.tex', numbers, __file__)


if __name__ == '__main__':
    main()
