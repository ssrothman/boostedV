"""Shower recoil and the hadronic W (appendix "Shower recoil"): how much the parton shower moves the W of the hard process
in Pythia and Herwig, and how the recoil options change the measured density matrix.

Samples: the 4M-event nominal (ten LHE samples, records.NOMINAL_4M) and its variations showered from the same LHE
events: Pythia with the resonance-final recoil option 1 (recoilRF1), without matrix-element corrections (noMEC), with
global recoil (globalRecoil), Vincia (vincia1); Herwig 7 default, with the General kinematics reconstruction
(herwigGeneral), with the maximum-scale partner (herwigMaximum), and the dipole shower (herwigDipole); missing ones are
skipped.
Per sample, for the hadronic W of the W jets (records.selection, generator-level selection with the mass window,
200 < pT_W < 450 GeV): (1) the shift of the W between the hard process and the shower record, median |Delta pT|/pT and
median opening angle; (2) rho_00 from the shower-level W and fermion minus rho_00 from the hard process (the same
events); (3) the fitted shift of rho_00, Re rho_+-, Re D against the nominal, with the nominal response (energy-flow
observables, odd parameters fixed), and its MC uncertainty from a Poisson bootstrap paired by LHE event.

Two steps:
    python3 make_recoil.py --compute   analysis: records and fits (condor with submit_an.py --lazy; quick.py)
    python3 make_recoil.py             report: table and macros from the result (seconds)
Environment: coffea container (condor) or mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:
<this directory>); the report reads no records.
Inputs: analysis: records of the samples (jets, variants, tt, lhe); report: result_recoil.json (anResults.readResult:
env VPOL_RESULTS, else anResults.RESULTS).
Outputs: analysis: result_recoil.json (anResults.writeResult; contents in compute()); report: recoil_table.tex,
numbers_recoil.tex.
"""
import argparse
import os

import numpy as np

import anNumbers
import anResults
from bvana import closure, polar, spin
from vpolconst import EVEN_EST
# record modules load when the analysis step first uses them (reportguard.py)
rec = anResults.lazyImport('records')
me = anResults.lazyImport('make_estimators')

VARIATIONS = [('', 'Pythia CP5 (nominal)'), ('recoilRF1', 'Pythia, RF recoil option 1'),
              ('noMEC', 'Pythia, no ME corrections'), ('globalRecoil', 'Pythia, global recoil'),
              ('vincia1', 'Vincia'), ('Herwig', 'Herwig 7 (angular-ordered)'),
              ('herwigGeneral', 'Herwig, General reconstruction'), ('herwigMaximum', 'Herwig, maximum-scale partner'),
              ('herwigDipole', 'Herwig dipole shower')]
TAGS = {'': 'Nominal', 'recoilRF1': 'RecoilRF', 'noMEC': 'NoMEC', 'globalRecoil': 'Global', 'vincia1': 'Vincia',
        'Herwig': 'Herwig', 'herwigGeneral': 'HwGeneral', 'herwigMaximum': 'HwMaximum', 'herwigDipole': 'HwDipole'}
NBOOT = 30
SHOW = ('rho_00', 'Re_rho_pm', 'Re_D')
# record columns read here besides the loaders' own (records.setColumns)
COLUMNS = ['matched', 'V_id'] + ['E3d__' + e for e in EVEN_EST]


def wShift(d, k):
    """Median |Delta pT|/pT and median angle between the hard-process and the shower-level hadronic W."""
    ptS, etaS, phiS = d['V_pt_shower'][k], d['V_eta_shower'][k], d['V_phi_shower'][k]
    ptH, etaH = d['hp_Wh_pt'][k], d['hp_Wh_eta'][k]
    phiH = d['hp_Wh_phi'][k]
    v = lambda pt, eta, phi: np.stack([pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)])
    a, b = v(ptS, etaS, phiS), v(ptH, etaH, phiH)
    cosA = np.sum(a * b, axis=0) / np.linalg.norm(a, axis=0) / np.linalg.norm(b, axis=0)
    return np.median(np.abs(ptS - ptH) / ptH), np.median(np.arccos(np.clip(cosA, -1, 1)))


def compute():
    """The result, unrounded: variations, per VARIATIONS tag with records: tag, dpt and angle (median |Delta pT|/pT and
    median angle in rad, wShift; nan without the shower-level W), dRho (rho_00 shower minus hard process), shift and
    err (fit shift against the nominal and its MC uncertainty, over polar.EVEN; zeros for the nominal). meta: nboot,
    quick stride."""
    R = {'meta': {'script': os.path.basename(__file__), 'nboot': NBOOT, 'quickStride': rec.quickStride()},
         'variations': []}
    rec.setColumns(COLUMNS)
    d = me.withVariants('', hp=True)
    k = rec.selection(d, 'E3d', rec.EVEN_EST)
    g = rec.cols(d, 'E3d', rec.EVEN_EST, k)
    w = d['w'][k]
    r, _ = rec.halves(None)
    v0 = rec.fitShift(d, k, g, w, w, r)
    rng = np.random.default_rng(41)
    for tag, _ in VARIATIONS:
        dv = d if tag == '' else me.withVariants(tag, hp=True)
        if dv is None:
            continue
        kv = rec.selection(dv, 'E3d', rec.EVEN_EST)
        dpt, ang = wShift(dv, kv) if 'V_pt_shower' in dv else (np.nan, np.nan)
        thS, phS = dv['thetaStar_shower'][kv], dv['phiStar_shower'][kv]
        thH, phH = dv['thetaStar'][kv], dv['phiStar'][kv]
        dRho = spin.extract(thS, phS, 1.0)[0][1] - spin.extract(thH, phH, 1.0)[0][1]
        sh = rec.fitShift(d, k, g, w, w, r, dv, kv, rec.cols(dv, 'E3d', rec.EVEN_EST, kv)) - v0 if tag else np.zeros(5)
        err = np.zeros(5)
        if tag:
            reps = []
            for _ in range(NBOOT):
                b = closure.pairedPoisson([d['lheRow'], dv['lheRow']], rng)
                wb = w * b(d['lheRow'][k])
                dvb = dict(dv, w=dv['w'] * b(dv['lheRow']))
                reps.append(rec.fitShift(d, k, g, wb, wb, r, dvb, kv, rec.cols(dv, 'E3d', rec.EVEN_EST, kv)) -
                            rec.fitShift(d, k, g, wb, wb, r))
            err = np.std(reps, axis=0, ddof=1)
        R['variations'].append({'tag': tag, 'dpt': dpt, 'angle': ang, 'dRho': dRho, 'shift': sh, 'err': err})
        if tag:
            del dv, dvb                 # one variation in memory at a time
    return R


def report(R):
    """The table and macros from the result of compute()."""
    numbers, rows = {}, []
    label = dict(VARIATIONS)
    idx = [polar.EVEN.index(p) for p in SHOW]
    for v in R['variations']:
        tag, dpt, ang = v['tag'], v['dpt'], v['angle']
        sh, err = np.asarray(v['shift'], float), np.asarray(v['err'], float)
        cells = ['%.3f' % dpt, '%.1f' % (1000 * ang), '%+.4f' % v['dRho']] + \
            ['%+.3f $\\pm$ %.3f' % (sh[i], err[i]) if tag else '--' for i in idx]
        rows.append('%s & %s \\\\' % (label[tag], ' & '.join(cells)))
        t = TAGS[tag]
        numbers['rcDpt' + t] = '%.3f' % dpt
        numbers['rcAngle' + t] = '%.1f' % (1000 * ang)
        numbers['rcDRhoZero' + t] = '%+.4f' % v['dRho']
        for i, p in zip(idx, ('RhoZero', 'RePM', 'ReD')):
            numbers['rcShift%s%s' % (p, t)] = '%+.3f' % sh[i]
            numbers['rcShiftErr%s%s' % (p, t)] = '%.3f' % err[i]
    with open('recoil_table.tex', 'w') as f:
        f.write('%% Generated by make_recoil.py; do not edit.\n\\begin{tabular}{lcccccc}\n\\toprule\n')
        f.write('shower & median $|\\Delta\\pt|/\\pt$ & median angle [mrad] & $\\Delta\\rhoz$ (shower $-$ hard) & '
                'fit shift $\\rhoz$ & fit shift $\\Re\\rho_{+-}$ & fit shift $\\Re D$ \\\\\n\\midrule\n')
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_recoil.tex', numbers, __file__)


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='fit the records and write result_recoil.json')
    if ap.parse_args().compute:
        print('wrote ' + anResults.writeResult('recoil', compute()))
        return
    R = anResults.readResult('recoil')
    print('read %s: %s' % (anResults.location('result_recoil.json'), R['meta']))
    report(R)


if __name__ == '__main__':
    main()
