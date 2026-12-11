"""Dependence of the hadronic-W measurement on the parton shower and hadronisation models, tt l+jets at generator level
(Section "Systematic uncertainties").

Nominal: the 4M-event set (make_estimators.NOMINAL, ten LHE samples pooled) with the generator-level selection with the mass window (ttcommon.loadHP: leading jet, window), W jets
(matched, b outside) with 200 <= pT_W < 450 GeV, |eta_W| < 2.4, the seven energy-flow observables (E3d), the five even
parameters fitted with the odd ones fixed; response from the nominal sample reweighted with the hard-process decay angles,
reference = the mean production rho of the ten samples (ttcommon.productionRhoHP). Variations:
- FSR and ISR renormalisation scales x2 and x1/2 (shower weights of the same events): the response is recomputed with the
  weights and applied to the nominal pseudo-data, shift = fit - nominal fit;
- the same LHE events showered with other seeds (statistical reference), the CP5 eigentunes, CP5-CR1, CP5-CR2, without
  colour reconnection, without MPI, Herwig 7 and Vincia: the variation is fitted as pseudo-data with the nominal response,
  shift = fit(variation) - fit(nominal).
MC uncertainty of each shift: Poisson bootstrap (NBOOT replicas) with the same weight for a given LHE event in the nominal and
the varied sample (paired through the LHE event: lheRow offset per sample by lheOffsets), so that the shared events
cancel.
Shifts are also given in units of the statistical precision per ttcommon.LUMI of the nominal (debiased information).

Environment: coffea container on condor (submit_an.py --lazy) or mambaforge dev (PYTHONPATH=<repo>/analysis:
<repo>/analysis/studies/vpol:<this directory>). Inputs: vpolcommon.RECORDS/TTsemi_tmpl{0..9}_r4{,_<variation>}_{jets,
variants,tt,lhe}.npz.
Outputs: syst_table_had.tex, numbers_syst.tex.
"""
import os

import numpy as np

import anNumbers
import records as rec
import ttcommon as tc
import vpolcommon as vc
from bvana import polar

NOMINAL = rec.NOMINAL_4M
SHOWERS = [('reseed', 'other seeds'), ('CP5up', 'CP5 up'), ('CP5down', 'CP5 down'), ('CP5CR1', 'CP5-CR1'),
           ('CP5CR2', 'CP5-CR2'), ('CRoff', 'no colour reconnection'), ('MPIoff', 'no MPI'), ('Herwig', 'Herwig 7'),
           ('vincia1', 'Vincia')]
WEIGHTS = [('fsr.murfac=2.0', 'FSR $\\mu_R\\times2$'), ('fsr.murfac=0.5', 'FSR $\\mu_R\\times\\frac12$'),
           ('isr.murfac=2.0', 'ISR $\\mu_R\\times2$'), ('isr.murfac=0.5', 'ISR $\\mu_R\\times\\frac12$')]
KEYS = {'FSR $\\mu_R\\times2$': 'FsrUp', 'FSR $\\mu_R\\times\\frac12$': 'FsrDown', 'ISR $\\mu_R\\times2$': 'IsrUp',
        'ISR $\\mu_R\\times\\frac12$': 'IsrDown', 'other seeds': 'Reseed', 'CP5 up': 'CpUp', 'CP5 down': 'CpDown',
        'CP5-CR1': 'CRone', 'CP5-CR2': 'CRtwo', 'no colour reconnection': 'CRoff', 'no MPI': 'MPIoff',
        'Herwig 7': 'Herwig', 'Vincia': 'Vincia'}           # macro names (letters only)
NBOOT = 50
SHOW = (0, 1, 3)        # rho_00, Re rho_+-, Re D
# record columns read here besides the loaders' own (records.setColumns); wJets looks for PSWeight
COLUMNS = ['matched', 'V_id', 'PSWeight'] + ['E3d__' + e for e in rec.EVEN_EST]


WINDOW = True


def lheOffsets():
    """First global LHE index of each nominal sample: an LHE event is OFFSET[i] + its row in sample i, the same in every
    variation (showered from the same LHE events)."""
    n = [len(tc.loadLHE(smp)['weight']) for smp in NOMINAL]
    return np.concatenate([[0], np.cumsum(n)])


def wJets(tag, offsets):
    """W jets of the 4M-event set of a variation (tag '' = the nominal), pooled over its samples with each sample's
    yield divided by their number; None if a sample is missing."""
    names = rec.sampleSet(tag)
    parts = []
    for i, smp in enumerate(names):
        if not os.path.exists(vc.fetch(smp + '_jets.npz')):
            return None
        d = tc.loadHP(smp, selection=('leading', WINDOW))
        m = tc.lheMap(smp, NOMINAL[i]) if tag else None
        k = d['matched'] & (d['dRb'] > 0.8) & (d['hp_Wh_pt'] >= tc.PT_RANGE[0]) & (d['hp_Wh_pt'] < tc.PT_RANGE[1]) & \
            (np.abs(d['hp_Wh_eta']) < 2.4)
        g = rec.cols(d, 'E3d', rec.EVEN_EST, k)
        ok = np.all(np.isfinite(g), axis=0)
        sel = np.flatnonzero(k)[ok]
        parts.append({'g': g[:, ok], 'thetaStar': d['thetaStar'][sel], 'phiStar': d['phiStar'][sel],
                      'w': d['w'][sel] / len(names), 'V_id': d['V_id'][sel],
                      'PSWeight': d['PSWeight'][sel] if 'PSWeight' in d else np.ones((len(sel), 1)),
                      'lheRow': offsets[i] + (d['lheRow'][sel] if m is None else m[d['lheRow'][sel]])})
    return {key: np.concatenate([p_[key] for p_ in parts], axis=1 if key == 'g' else 0) for key in parts[0]}


def fit(resp, g, w, fixed):
    gbar, cov = polar.meanAndCov(g, w)
    return polar.fitTheta(gbar, cov, resp, polar.EVEN, fixed)[0]


def main():
    """Usage: make_syst.py [--nowindow]: the 4M-event nominal set and all SHOWERS (outputs syst_table_had.tex,
    numbers_syst.tex, macros syst*); --nowindow: the selection without the mass window and only the weight variations
    (suffix _nowindow, macro prefix systNoWin)."""
    import sys
    global SHOWERS, WINDOW
    suffix, prefix = '', 'syst'
    if '--nowindow' in sys.argv:
        WINDOW = False
        SHOWERS = []
        suffix, prefix = '_nowindow', 'systNoWin'
    numbers, rows = {}, []
    rec.setColumns(COLUMNS)
    offsets = lheOffsets()
    nom = wJets('', offsets)
    names = vc.meta(NOMINAL[0])['psWeightNames']
    rng = np.random.default_rng(23)
    # every LHE event, also those not selected; row by row into uint8: the values of one (NBOOT, n) draw, 1/8 the memory
    boots = np.empty((NBOOT, offsets[-1]), np.uint8)
    for b in boots:
        b[:] = rng.poisson(1.0, offsets[-1])
    byCharge = {}
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        r0 = np.mean([tc.productionRhoHP(smp, sgn) for smp in NOMINAL], axis=0)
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
            v = wJets(tag, offsets)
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
        wp, wm = 1 / ep[0] ** 2, 1 / em[0] ** 2           # inverse-variance mean of the two charges (rho_00)
        comb, combErr = (wp * sp[0] + wm * sm[0]) / (wp + wm), 1 / np.sqrt(wp + wm)
        numbers['%s%sRhoZeroComb' % (prefix, KEYS[lab])] = '%+.4f' % comb
        numbers['%s%sRhoZeroCombErr' % (prefix, KEYS[lab])] = '%.4f' % combErr
        numbers['%s%sRhoZeroCombSig' % (prefix, KEYS[lab])] = '%.1f' % (abs(comb) / combErr)
    with open('syst_table_had%s.tex' % suffix, 'w') as f:
        f.write('%% Generated by make_syst.py; do not edit.\n\\begin{tabular}{llccc}\n\\toprule\n')
        f.write('$W$ & variation & $\\rhoz$ & $\\Re\\rho_{+-}$ & $\\Re D$ \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_syst%s.tex' % suffix, numbers, __file__)


if __name__ == '__main__':
    main()
