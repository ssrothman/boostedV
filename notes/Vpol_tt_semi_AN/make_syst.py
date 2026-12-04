"""Dependence of the hadronic-W measurement on the parton shower and hadronisation models, tt l+jets at generator level
(Section "Systematic uncertainties").

Nominal: TTsemi with the generator-level selection with the mass window (ttcommon.loadHP: leading jet, window), W jets
(matched, b outside) with 200 <= pT_W < 450 GeV, |eta_W| < 2.4, the seven energy-flow observables (E3d), the five even
parameters fitted with the odd ones fixed; response from the nominal sample reweighted with the hard-process decay angles,
reference = the production rho (ttcommon.productionRhoHP). Variations:
- FSR and ISR renormalisation scales x2 and x1/2 (shower weights of the same events): the response is recomputed with the
  weights and applied to the nominal pseudo-data, shift = fit - nominal fit;
- the same LHE events showered with other seeds (statistical reference), the CP5 eigentunes, CP5-CR1, CP5-CR2, without
  colour reconnection, without MPI, and Herwig 7: the variation is fitted as pseudo-data with the nominal response,
  shift = fit(variation) - fit(nominal).
MC uncertainty of each shift: Poisson bootstrap (NBOOT replicas) with the same weight for a given LHE event in the nominal and
the varied sample (paired through ttcommon.loadHP's lheRow), so that the shared events cancel.
Shifts are also given in units of the statistical precision per ttcommon.LUMI of the nominal (debiased information).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: vpolcommon.RECORDS/TTsemi{,_<variation>}_{jets,variants,tt}.npz and the hard-process truth TTsemi_lhe.npz (the
variations' *_lhe.npz link to it: same LHE events).
Outputs: syst_table_had.tex, numbers_syst.tex.
"""
import os

import numpy as np

import anNumbers
import make_estimators as me
import ttcommon as tc
import vpolcommon as vc
from bvana import polar

NOMINAL = 'TTsemi'
SHOWERS = [('reseed', 'other seeds'), ('CP5up', 'CP5 up'), ('CP5down', 'CP5 down'), ('CP5CR1', 'CP5-CR1'),
           ('CP5CR2', 'CP5-CR2'), ('CRoff', 'no colour reconnection'), ('MPIoff', 'no MPI'), ('Herwig', 'Herwig 7')]
WEIGHTS = [('fsr.murfac=2.0', 'FSR $\\mu_R\\times2$'), ('fsr.murfac=0.5', 'FSR $\\mu_R\\times\\frac12$'),
           ('isr.murfac=2.0', 'ISR $\\mu_R\\times2$'), ('isr.murfac=0.5', 'ISR $\\mu_R\\times\\frac12$')]
KEYS = {'FSR $\\mu_R\\times2$': 'FsrUp', 'FSR $\\mu_R\\times\\frac12$': 'FsrDown', 'ISR $\\mu_R\\times2$': 'IsrUp',
        'ISR $\\mu_R\\times\\frac12$': 'IsrDown', 'other seeds': 'Reseed', 'CP5 up': 'CpUp', 'CP5 down': 'CpDown',
        'CP5-CR1': 'CRone', 'CP5-CR2': 'CRtwo', 'no colour reconnection': 'CRoff', 'no MPI': 'MPIoff',
        'Herwig 7': 'Herwig'}           # macro names (letters only)
NBOOT = 50
SHOW = (0, 1, 3)        # rho_00, Re rho_+-, Re D


WINDOW = True


def wJets(sample):
    path = os.path.join(vc.RECORDS, sample + '_jets.npz')
    if not os.path.exists(path):
        return None
    d = tc.loadHP(sample, selection=('leading', WINDOW))
    k = d['matched'] & (d['dRb'] > 0.8) & (d['hp_Wh_pt'] >= tc.PT_RANGE[0]) & (d['hp_Wh_pt'] < tc.PT_RANGE[1]) & \
        (np.abs(d['hp_Wh_eta']) < 2.4)
    d = {key: x[k] for key, x in d.items()}
    g = me.cols(d, 'E3d', me.EVEN_EST, slice(None))
    ok = np.all(np.isfinite(g), axis=0)
    d = {key: x[ok] for key, x in d.items()}
    d['g'] = g[:, ok]
    return d


def fit(resp, g, w, fixed):
    gbar, cov = polar.meanAndCov(g, w)
    return polar.fitTheta(gbar, cov, resp, polar.EVEN, fixed)[0]


def main():
    """Usage: make_syst.py [nominal tag ...]: default TTsemi with all SHOWERS (outputs syst_table_had.tex,
    numbers_syst.tex, macros syst*); with arguments, that nominal and those variation tags (outputs
    syst_table_had_<nominal>.tex, numbers_syst_<nominal>.tex, macros systLarge*). --nowindow: the selection without the
    mass window and only the weight variations (suffix _nowindow, macro prefix systNoWin / systLargeNoWin)."""
    import sys
    global NOMINAL, SHOWERS, WINDOW
    suffix, prefix = '', 'syst'
    if '--nowindow' in sys.argv:
        sys.argv.remove('--nowindow')
        WINDOW = False
        SHOWERS = []
        suffix, prefix = '_nowindow', 'systNoWin'
    if len(sys.argv) > 1:
        NOMINAL = sys.argv[1]
        SHOWERS = [(t, l) for t, l in SHOWERS if t in sys.argv[2:]]
        suffix, prefix = '_' + NOMINAL + suffix, 'systLarge' + prefix[4:]
    numbers, rows = {}, []
    nom = wJets(NOMINAL)
    names = vc.meta(NOMINAL)['psWeightNames']
    rng = np.random.default_rng(23)
    with np.load(os.path.join(vc.RECORDS, NOMINAL + '_lhe.npz')) as f:
        nLhe = len(f['weight'])                   # every LHE event, also those the nominal selection misses
    boots = rng.poisson(1.0, (NBOOT, nLhe)).astype(float)
    byCharge = {}
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        r0 = tc.productionRhoHP(NOMINAL, sgn)
        t0 = polar.paramsToTheta(r0)
        fixed = dict(zip(polar.ODD, t0[5:]))
        k = np.sign(nom['V_id']) == sgn
        g, th, ph, w, row = nom['g'][:, k], nom['thetaStar'][k], nom['phiStar'][k], nom['w'][k], nom['lheRow'][k]
        one = np.ones(k.sum())
        resp = polar.responseMatrix(g, th, ph, one, r0, w)
        base = fit(resp, g, w, fixed)
        reps = polar.responseReplicas(g, th, ph, one, r0, w, nboot=30, rng=rng)
        dg = g - np.average(g, axis=1, weights=w)[:, None]
        sig = polar.precisionFromInformation(polar.debiasedInformation(
            resp, reps, t0, (dg * w) @ dg.T / w.sum() / w.sum(), polar.EVEN))
        numbers[prefix + 'StatRhoZero' + ch] = '%.4f' % sig[0]
        res = []
        for nm, lab in WEIGHTS:
            pw = nom['PSWeight'][k, names.index(nm)]
            shift = fit(polar.responseMatrix(g, th, ph, one, r0, w * pw), g, w, fixed) - base
            bs = []
            for b in boots:
                wb = w * b[row]
                rb = polar.responseMatrix(g, th, ph, one, r0, wb)
                bs.append(fit(polar.responseMatrix(g, th, ph, one, r0, wb * pw), g, wb, fixed) - fit(rb, g, wb, fixed))
            res.append((lab, shift, np.std(bs, axis=0, ddof=1)))
        for tag, lab in SHOWERS:
            v = wJets(NOMINAL + '_' + tag)
            if v is None:
                continue
            kv = np.sign(v['V_id']) == sgn
            gv, wv, rowv = v['g'][:, kv], v['w'][kv], v['lheRow'][kv]
            shift = fit(resp, gv, wv, fixed) - base
            numbers['%s%sMeanPTwo%s' % (prefix, KEYS[lab], ch)] = '%+.4f' % (
                np.average(gv[0], weights=wv) - np.average(g[0], weights=w))
            bs = []
            for b in boots:
                wb = w * b[row]
                rb = polar.responseMatrix(g, th, ph, one, r0, wb)
                bs.append(fit(rb, gv, wv * b[rowv], fixed) - fit(rb, g, wb, fixed))
            res.append((lab, shift, np.std(bs, axis=0, ddof=1)))
        byCharge[ch] = {lab: (shift, err) for lab, shift, err in res}
        for lab, shift, err in res:
            rows.append('%s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if lab == res[0][0] else '', lab, ' & '.join(
                '$%+.3f\\pm%.3f$ (%.1f)' % (shift[a], err[a], abs(shift[a]) / sig[a]) for a in SHOW)))
            key = KEYS[lab]
            numbers['%s%sRhoZero%s' % (prefix, key, ch)] = '%+.3f' % shift[0]
            numbers['%s%sRhoZeroErr%s' % (prefix, key, ch)] = '%.3f' % err[0]
            numbers['%s%sReD%s' % (prefix, key, ch)] = '%+.3f' % shift[3]
            numbers['%s%sReDErr%s' % (prefix, key, ch)] = '%.3f' % err[3]
        rows.append('\\addlinespace')
    # the two charges are disjoint events, so their shifts are independent
    for lab, (sp, ep) in byCharge['plus'].items():
        sm, em = byCharge['minus'][lab]
        numbers['%s%sChargeDiff' % (prefix, KEYS[lab])] = '%.1f' % (abs(sp[0] - sm[0]) / np.hypot(ep[0], em[0]))
    with open('syst_table_had%s.tex' % suffix, 'w') as f:
        f.write('%% Generated by make_syst.py; do not edit.\n\\begin{tabular}{llccc}\n\\toprule\n')
        f.write('$W$ & variation & $\\rhoz$ & $\\Re\\rho_{+-}$ & $\\Re D$ \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_syst%s.tex' % suffix, numbers, __file__)


if __name__ == '__main__':
    main()
