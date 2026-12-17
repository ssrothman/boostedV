"""Design of the E1C estimators in tt l+jets at generator level: a comparison of estimator variants (particle weights,
angles, thresholds, exponents, core cuts, finite-boost forms, charge-weight exponents) by statistical precision and by
sensitivity to the FSR scale and the hadronisation model; loGamma (the accuracy of the leading-order relations against
the boost, toy decays) is drawn by make_lo.py.

Two steps:
    python3 make_estimators.py --compute   analysis: records and fits (condor with submit_an.py --lazy; quick.py)
    python3 make_estimators.py             report: tables and macros from the result (seconds)
Environment: coffea container (condor) or mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this
directory>); the report reads no records.
Inputs: analysis: records.RECORDS/TTsemi_tmpl{0..9}_r4[_<variation>]_{jets,variants,wide,tt,lhe}.npz (the 4M-event
nominal and its variations from the same LHE events; slim_records.py); report: result_estimators.json
(anResults.readResult: env VPOL_RESULTS, else anResults.RESULTS).
Variants that exist only in the variation samples (added after the nominal production) are evaluated on the reseeded
nominal.
Method: W jets among the candidates of the generator-level selection (records.genSelection: leading jet, soft-drop mass
window), 200 < pT_W < 450 GeV; nominal sample with the hard-process truth (records.loadHP), response reference = the
production rho (records.productionRhoHP); statistical precision at the expected yield per records.LUMI = 100 fb^-1
(LO cross section, generator level) from the debiased information (bvana.polar, 20 template replicas).
- Even (energy-flow) variants: both W charges pooled (the energy flow does not distinguish q from qbar, so the pooled
  reweighting is exact for these estimators). FSR: response recomputed with the shower weights (x2, x1/2), largest shift
  of the nominal fit; hadronisation: TTsemi reshowered (reseeded nominal, CP5-CR2, Herwig 7, Vincia), nominal response.
- Charge-weight (odd) variants and the staged shower's odd columns: per W charge (productionRho and jets of one
  charge), since Delta and Re S have opposite signs for W+ and W- and a pooled reweighting would change the charge mix.
- Staged shower: TTsemi with ISR, MPI, FSR and hadronisation switched off in steps (gen/variations/stage*.cmnd, same LHE
  events); rows whose records are missing are skipped.
Outputs: analysis: result_estimators.json (anResults.writeResult; contents in compute()); report:
estimators_table_even.tex, estimators_table_odd.tex, estimators_table_stage.tex, numbers_estimators.tex.
"""

import argparse
import os

import numpy as np

import anNumbers
import anPaths
import anResults
from bvana import closure, polar
from vpolconst import CHARGES, EVEN_EST, NOMINAL_4M
# record modules load when the analysis step first uses them (reportguard.py)
rec = anResults.lazyImport('records')
vc = anResults.lazyImport('vpolcommon')

EXACT_EST = ('P2x', 'cos2phi', 'sin2phi', 'sDx_cos', 'sDx_sin', 'Dx_cos', 'Dx_sin')
SHOW = ('rho_00', 'Re_rho_pm', 'Re_D')
# (label, column prefix, estimator names); the first is the nominal of the AN
EVEN_VARIANTS = [
    ('nominal: $E$, 3D angles', 'E3d', EVEN_EST),
    ('finite-boost form', 'E3d', EXACT_EST),
    ('$\\pt$ weights, 3D angles', 'pt3d', EVEN_EST),
    ('$E$, $(\\eta,\\phi)$ distances', 'Eetaphi', EVEN_EST),
    ('$\\pt$, $(\\eta,\\phi)$ distances', 'ptetaphi', EVEN_EST),
    ('charged particles only', 'E3dch', EVEN_EST),
    ('particles $\\pt>0.5\\GeV$', 'E3dpt0.5', EVEN_EST),
    ('particles $\\pt>1\\GeV$', 'E3dpt1', EVEN_EST),
    ('particles $\\pt>2\\GeV$', 'E3dpt2', EVEN_EST),
    ('particles $\\pt>4\\GeV$', 'E3dpt4', EVEN_EST),
    ('weights $E^{0.5}$', 'E3dk0.5', EVEN_EST),
    ('weights $E^{2}$', 'E3dk2', EVEN_EST),
    ('core $\\psi<1.5\\sqrt{M_2}$', 'E3dcore1.5', EVEN_EST),
    ('core $\\psi<2\\sqrt{M_2}$', 'E3dcore2', EVEN_EST),
    ('core $\\psi<3\\sqrt{M_2}$', 'E3dcore3', EVEN_EST),
    ('charged only, $z$ by the jet energy', 'E3dchjn', EVEN_EST),
    ('$\\pt>1\\GeV$, $z$ by the jet energy', 'E3dpt1jn', EVEN_EST),
    ('region $R<0.8$ about the axis', 'R08', EVEN_EST),
    ('region $R<1.0$', 'R10', EVEN_EST),
    ('region $R<1.2$', 'R12', EVEN_EST),
    ('region $R<1.5$', 'R15', EVEN_EST),
    ('region $R<1.2$, $z$ by the jet energy', 'R12jn', EVEN_EST),
    ('region $R<1.5$, $z$ by the jet energy', 'R15jn', EVEN_EST),
    ('adaptive region (to the next jet)', 'Rad', EVEN_EST),
    ('two exclusive-$k_{\\mathrm T}$ subjets', 'decl2', EVEN_EST),
    ('two subjets, finite-boost form', 'decl2', EXACT_EST),
    ('nominal, jets with $\\hat P_2>-0.4$', 'E3d', EVEN_EST, lambda d: d['E3d__P2'] > -0.4),
]
ODD_VARIANTS = [('$\\kappa=%g$' % k, 'Qk%g' % k) for k in (0.0, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5)] + [
    ('$\\kappa=0.5$, $\\pt>0.5\\GeV$', 'Qk0.5pt0.5'), ('$\\kappa=0.5$, $\\pt>1\\GeV$', 'Qk0.5pt1'),
    ('$\\kappa=0.5$, $\\pt>2\\GeV$', 'Qk0.5pt2'), ('$\\kappa=0.5$, $\\pt>4\\GeV$', 'Qk0.5pt4'),
    ('$\\kappa=0.5$, $\\pt$ weights', 'Qk0.5ptw'), ('$\\kappa=0$, $\\pt>1\\GeV$', 'Qk0pt1'),
    ('$\\kappa=0$, $\\pt>2\\GeV$', 'Qk0pt2'), ('$\\kappa=0$, $\\pt>4\\GeV$', 'Qk0pt4'),
    ('two subjets, subjet charges', 'decl2Q')]
CH = NOMINAL_4M[0]
HAD = (('reseed', 'reseed'), ('CP5CR2', 'CP5-CR2'), ('Herwig', 'Herwig 7'), ('vincia1', 'Vincia'))
STAGES = (('stageLO', 'partons, no shower'), ('stageFSR', '+ FSR (partons)'), ('stageHad', '+ hadronisation'),
          ('', '+ ISR and MPI (nominal)'))


def hadKey(tag):
    """Letters-only macro part of a hadronisation tag."""
    return {'CP5CR2': 'CPFiveCRtwo', 'vincia1': 'Vincia'}.get(tag, tag)


def usedPrefixes():
    return {v[1] for v in EVEN_VARIANTS} | {v[1] for v in ODD_VARIANTS} | {'E3d', 'Qk0.5'}


# record columns read here besides the loaders' own (records.setColumns); all columns of the used variants, which hasCols
# looks for
COLUMNS = ['%s__*' % p for p in sorted(usedPrefixes())] + ['matched', 'V_id', 'PSWeight', 'pMinus', 'contained']


def withVariants(tag, hp=False):
    """records.withVariants with only the columns of the variants used here."""
    return rec.withVariants(tag, hp, keep=usedPrefixes())


def stat(d, k, g, rA, rB, free, fixed, rng=np.random.default_rng(17)):
    """Projected sigma at the expected yield (debiased information; response and covariance from all selected jets)."""
    return rec.projectedSigma(d, k, g, rA, rB, free, rng=rng)


def fsrErrors(d, k, g, w, r, psNames, nboot=30):
    """MC standard deviations of the nominal row's FSR shifts (Poisson bootstrap, one weight per LHE event)."""
    rng = np.random.default_rng(29)
    fsr = []
    for _ in range(nboot):
        b = closure.pairedPoisson([d['lheRow']], rng)
        wb = w * b(d['lheRow'][k])
        v0 = rec.fitShift(d, k, g, wb, wb, r)
        fsr.append([rec.fitShift(d, k, g, wb, wb * d['PSWeight'][k, psNames.index(nm)], r) - v0
                    for nm in ('fsr.murfac=0.5', 'fsr.murfac=2.0')])
    return np.std(fsr, axis=0, ddof=1).max(axis=0)


def varErrors(d, k, g, w, r, dv, prefix, names, nboot=30):
    """MC standard deviation of the nominal row's shift under one variation: Poisson bootstrap with one weight per LHE
    event, common to the nominal and the varied sample (paired by lheRow), so that only the independent showers
    contribute."""
    rng = np.random.default_rng(29)
    kv = rec.selection(dv, prefix, names)
    var = []
    for _ in range(nboot):
        b = closure.pairedPoisson([d['lheRow'], dv['lheRow']], rng)
        wb = w * b(d['lheRow'][k])
        dvb = dict(dv, w=dv['w'] * b(dv['lheRow']))
        var.append(rec.fitShift(d, k, g, wb, wb, r, dvb, kv, rec.cols(dv, prefix, names, kv)) -
                   rec.fitShift(d, k, g, wb, wb, r))
    return np.std(var, axis=0, ddof=1)


def loGamma():
    """Mean |estimator - truth| for exactly boosted decays against gamma, small-angle and finite-boost forms."""
    rng = np.random.default_rng(11)
    n, m = 20000, 80.4
    th, ph = np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)
    eta, vphi = rng.uniform(-2.4, 2.4, n), rng.uniform(-np.pi, np.pi, n)
    gammas = np.array([1.5, 2, 2.5, 3, 4, 5, 7, 10, 20, 50])
    out = {k: [] for k in ('P2', 'P2x', 'D', 'Dx')}
    for gam in gammas:
        P = m * np.sqrt(gam ** 2 - 1)
        pt = P / np.cosh(eta)
        f, fb = polar.boostedPair(th, ph, m, pt, eta, vphi)
        cat = lambda i: np.stack([f[i], fb[i]], axis=1).ravel()
        rep = lambda v: np.repeat(v, 2)
        t2, p2 = polar.labCoordinates(rep(pt), rep(eta), rep(vphi), cat(0), cat(1), cat(2))
        g = polar.jetEstimators(cat(3), t2, p2, offsets=2 * np.arange(n + 1), mOverE=np.full(n, 1 / gam),
                                beta=np.full(n, P / (m * gam)))
        c = np.cos(th)
        out['P2'].append(np.mean(np.abs(g['P2'] - (3 * c * c - 1) / 2)))
        out['P2x'].append(np.mean(np.abs(g['P2x'] - (3 * c * c - 1) / 2)))
        out['D'].append(np.mean(np.abs(g['D_cos'] - c * np.cos(ph))))
        out['Dx'].append(np.mean(np.abs(g['Dx_cos'] - c * np.cos(ph))))
    return gammas, {k: np.array(v) for k, v in out.items()}


def compute():
    """The result, unrounded. sigma: projected sigma per records.LUMI over polar.EVEN (even fits) or polar.THETA (all
    eight free; inf: unconstrained); shifts: fit minus the nominal fit, over polar.EVEN.
    even: per row of EVEN_VARIANTS whose columns exist: variant (its index), sigma, fsrShifts (FSR mu_R x1/2, x2), had
      (per HAD tag the shift under that shower, None without its records or columns);
    evenErr: MC uncertainties of the first row's shifts: fsr (largest of the two FSR shifts), had (per HAD tag, None
      without its records);
    odd: per row of ODD_VARIANTS whose columns exist: variant (index), reseeded (evaluated on the reseeded nominal),
      charges (per vpolcommon.CHARGES: sigma, control with the charge flow permuted);
    stage: per STAGES tag with records: tag, pooled (sigma of the even fit, ideal over polar.THETA), charges (per
      vpolcommon.CHARGES: sigma, ideal);
    meta: ptRange, quick stride."""
    R = {'meta': {'script': os.path.basename(__file__), 'ptRange': rec.PT_RANGE, 'quickStride': rec.quickStride()}}
    rec.setColumns(COLUMNS)

    # even-parameter variants (charges pooled); the variations are loaded one at a time (memory)
    d = withVariants('', hp=True)
    rA, rB = rec.halves()
    r = rA
    psNames = vc.meta(CH)['psWeightNames']
    rowsInfo = []
    for i, (lab, prefix, names, *cut) in enumerate(EVEN_VARIANTS):
        if not rec.hasCols(d, prefix, names):
            continue
        extra = cut[0] if cut else (lambda x: True)
        k = rec.selection(d, prefix, names) & extra(d)
        g = rec.cols(d, prefix, names, k)
        s = stat(d, k, g, rA, rB, polar.EVEN, None)
        w = d['w'][k]
        v0 = rec.fitShift(d, k, g, w, w, r)
        sh = [rec.fitShift(d, k, g, w, w * d['PSWeight'][k, psNames.index(nm)], r) - v0
              for nm in ('fsr.murfac=0.5', 'fsr.murfac=2.0')]
        # g is not kept (memory): cols() gives the same array again
        rowsInfo.append(dict(prefix=prefix, names=names, extra=extra, k=k, w=w, v0=v0,
                             out={'variant': i, 'sigma': s, 'fsrShifts': np.array(sh), 'had': {}}))
    first = rowsInfo[0]
    gFirst = rec.cols(d, first['prefix'], first['names'], first['k'])
    R['evenErr'] = {'fsr': fsrErrors(d, first['k'], gFirst, first['w'], r, psNames), 'had': {}}
    for tag, _ in HAD:
        dv = withVariants(tag, hp=True)
        for ri in rowsInfo:
            if dv is None or not rec.hasCols(dv, ri['prefix'], ri['names']):
                ri['out']['had'][tag] = None
                continue
            kv = rec.selection(dv, ri['prefix'], ri['names']) & ri['extra'](dv)
            g = rec.cols(d, ri['prefix'], ri['names'], ri['k'])
            ri['out']['had'][tag] = rec.fitShift(d, ri['k'], g, ri['w'], ri['w'], r, dv, kv,
                                                 rec.cols(dv, ri['prefix'], ri['names'], kv)) - ri['v0']
        R['evenErr']['had'][tag] = None if dv is None else \
            varErrors(d, first['k'], gFirst, first['w'], r, dv, first['prefix'], first['names'])
        del dv
    R['even'] = [ri['out'] for ri in rowsInfo]
    del rowsInfo
    # of the variants, the odd-parameter rows read only E3d and the charge-flow ones (memory)
    oddKeep = {'E3d'} | {p for _, p in ODD_VARIANTS}
    d = {key: x for key, x in d.items() if '__' not in key or key.split('__')[0] in oddKeep}

    # odd-parameter variants, per W charge: precision on Delta and Re S, all eight parameters fitted
    halvesQ = {c: rec.halves(c) for c, *_ in CHARGES}
    reseed = None                     # loaded only if a variant exists only in the reseeded sample
    R['odd'] = []
    for i, (lab, prefix) in enumerate(ODD_VARIANTS):
        # variants added after the nominal production exist only in the variation samples: the reseeded nominal
        if not rec.hasCols(d, prefix, polar.CHARGE_ESTIMATORS) and reseed is None:
            reseed = withVariants('reseed', hp=True)
        do = d if rec.hasCols(d, prefix, polar.CHARGE_ESTIMATORS) else reseed
        if do is None or not rec.hasCols(do, prefix, polar.CHARGE_ESTIMATORS):
            continue
        charges = []
        for c, *_ in CHARGES:
            g = np.concatenate([rec.cols(do, 'E3d', EVEN_EST, slice(None)),
                                rec.cols(do, prefix, polar.CHARGE_ESTIMATORS, slice(None))])
            k = rec.selection(do, 'E3d', EVEN_EST, c) & np.all(np.isfinite(g), axis=0)
            s = stat(do, k, g[:, k], *halvesQ[c], polar.THETA, None)
            # no-information control: the charge-flow observables permuted across jets
            gc = g[:, k].copy()
            gc[len(EVEN_EST):] = gc[len(EVEN_EST):, np.random.default_rng(31).permutation(k.sum())]
            sc = stat(do, k, gc, *halvesQ[c], polar.THETA, None)
            charges.append({'sigma': s, 'control': sc})
        R['odd'].append({'variant': i, 'reseeded': do is not d, 'charges': charges})
    del d, do, reseed                 # the staged-shower samples are loaded without them (memory)

    # staged shower: where the information is lost (even columns pooled, odd columns per W charge)
    R['stage'] = []
    for tag, _ in STAGES:
        ds = withVariants(tag, hp=True)
        if ds is not None:
            ds['pMinus'] = np.ones(len(ds['w']))
        if ds is None:
            continue
        g = np.concatenate([rec.cols(ds, 'E3d', EVEN_EST, slice(None)),
                            rec.cols(ds, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))])
        row = {'tag': tag, 'charges': []}
        for charge in (None,) + tuple(c for c, *_ in CHARGES):
            # contained decays only: at parton level an uncontained decay leaves a one-parton jet, whose estimators
            # are 0/0 (no angular information)
            k = rec.selection(ds, 'E3d', EVEN_EST, charge) & ds['contained'].astype(bool) & \
                np.all(np.isfinite(g), axis=0)
            hA, hB = rec.halves(charge)
            c, sn, p_ = ds['cosTheta'][k], np.sin(ds['thetaStar'][k]), ds['phiStar'][k]
            ideal = np.array([(3 * c * c - 1) / 2, np.cos(2 * p_), np.sin(2 * p_), sn * c * np.cos(p_),
                              sn * c * np.sin(p_), c, sn * np.cos(p_), sn * np.sin(p_)])
            sI = stat(ds, k, ideal, hA, hB, polar.THETA, None)
            if charge is None:
                row['pooled'] = {'sigma': stat(ds, k, g[:7, k], hA, hB, polar.EVEN, None), 'ideal': sI}
            else:
                row['charges'].append({'sigma': stat(ds, k, g[:, k], hA, hB, polar.THETA, None), 'ideal': sI})
        R['stage'].append(row)
    return R


def report(R):
    """The tables and macros from the result of compute()."""
    numbers = {}
    iRD = polar.EVEN.index('Re_D')
    arr = lambda x: np.asarray(x, float)
    sigNom = arr(R['even'][0]['sigma'])
    rows = []
    for j, row in enumerate(R['even']):
        s = arr(row['sigma'])
        cells = [' / '.join('%.2f' % (s[polar.EVEN.index(p)] / sigNom[polar.EVEN.index(p)])
                            for p in ('rho_00', 'Re_rho_pm'))]
        fsr = np.max(np.abs(arr(row['fsrShifts'])), axis=0)
        cells.append('%.3f / %.3f' % (fsr[0], fsr[iRD]))
        for tag, _ in HAD:
            if row['had'][tag] is None:
                cells.append('--')
                continue
            sh = arr(row['had'][tag])
            cells.append('%+.3f / %+.3f / %+.3f' % (sh[0], sh[1], sh[iRD]))
            if j == 0:
                numbers['estHad%sRhoZero' % hadKey(tag)] = '%.3f' % abs(sh[0])
                numbers['estHad%sRePM' % hadKey(tag)] = '%.3f' % abs(sh[1])
                numbers['estHad%sReD' % hadKey(tag)] = '%.3f' % abs(sh[iRD])
        rows.append('%s & %s \\\\' % (EVEN_VARIANTS[row['variant']][0], ' & '.join(cells)))
        if j == 0:
            sf = arr(R['evenErr']['fsr'])
            errCells = ['%.3f / %.3f' % (sf[0], sf[iRD])]
            for tag, _ in HAD:
                if R['evenErr']['had'][tag] is None:
                    errCells.append('--')
                    continue
                e = arr(R['evenErr']['had'][tag])
                errCells.append('%.3f / %.3f / %.3f' % (e[0], e[1], e[iRD]))
                numbers['estHad%sReDErr' % hadKey(tag)] = '%.3f' % e[iRD]
                numbers['estHad%sRhoZeroErr' % hadKey(tag)] = '%.3f' % e[0]
            rows.append('\\quad MC uncertainty & & %s \\\\' % ' & '.join(errCells))
    with open(os.path.join(anPaths.GENERATED, 'estimators_table_even.tex'), 'w') as f:
        f.write('%% Generated by make_estimators.py; do not edit.\n\\begin{tabular}{l' + 'c' * (2 + len(HAD)) + '}\n\\toprule\n')
        f.write(' & $\\sigma/\\sigma_{\\mathrm{nominal}}$ & FSR shift & \\multicolumn{%d}{c}{shift $\\rhoz$ / $\\Re\\rho_{+-}$ / ' % len(HAD) +
                '$\\Re D$} \\\\\n Variant & $\\rhoz$ / $\\Re\\rho_{+-}$ & $\\rhoz$ / $\\Re D$ & ' +
                ' & '.join(lab for _, lab in HAD) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')

    iD, iS = polar.THETA.index('Delta'), polar.THETA.index('Re_S')
    fmt = lambda x: '%.3f' % x if np.isfinite(x) else '$\\infty$'
    orows = []
    for row in R['odd']:
        lab, prefix = ODD_VARIANTS[row['variant']]
        if row['reseeded']:
            lab += ' (reseeded sample)'
        cells = []
        for (_, _, key, *_), q in zip(CHARGES, row['charges']):
            s, sc = arr(q['sigma']), arr(q['control'])
            cells.append('%s / %s (%s / %s)' % (fmt(s[iD]), fmt(s[iS]), fmt(sc[iD]), fmt(sc[iS])))
            if prefix == 'Qk0.5':
                numbers['estOddSigDelta' + key] = '%.3f' % s[iD]
                numbers['estOddSigReS' + key] = '%.3f' % s[iS]
        orows.append('%s & %s \\\\' % (lab, ' & '.join(cells)))
    with open(os.path.join(anPaths.GENERATED, 'estimators_table_odd.tex'), 'w') as f:
        f.write('%% Generated by make_estimators.py; do not edit.\n\\begin{tabular}{lcc}\n\\toprule\n')
        f.write(' & \\multicolumn{2}{c}{$\\sigma(\\Delta)$ / $\\sigma(\\Re S)$ (control), $%d<\\pt^W<%d\\GeV$} \\\\\n'
                % tuple(R['meta']['ptRange']))
        f.write('Charge weights & ' + ' & '.join(q[1] for q in CHARGES) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(orows) + '\n\\bottomrule\n\\end{tabular}\n')

    srows = []
    for row in R['stage']:
        sE, sI = arr(row['pooled']['sigma']), arr(row['pooled']['ideal'])
        cells = ['%.2f' % (sE[polar.EVEN.index(q)] / sI[polar.THETA.index(q)]) for q in ('rho_00', 'Re_rho_pm', 'Re_D')]
        for qc in row['charges']:
            sQ, sI = arr(qc['sigma']), arr(qc['ideal'])
            cells += ['%.1f' % (sQ[polar.THETA.index(q)] / sI[polar.THETA.index(q)]) for q in ('Delta', 'Re_S')]
        srows.append('%s & %s \\\\' % (dict(STAGES)[row['tag']], ' & '.join(cells)))
    with open(os.path.join(anPaths.GENERATED, 'estimators_table_stage.tex'), 'w') as f:
        f.write('%% Generated by make_estimators.py; do not edit.\n\\begin{tabular}{lccccccc}\n\\toprule\n')
        f.write('Simulation stage & \\multicolumn{7}{c}{$\\sigma$(E1C) / $\\sigma$(true angles)} \\\\\n'
                ' & \\multicolumn{3}{c}{both charges} & \\multicolumn{2}{c}{%s} & \\multicolumn{2}{c}{%s} \\\\\n'
                ' & $\\rhoz$ & $\\Re\\rho_{+-}$ & $\\Re D$ & $\\Delta$ & $\\Re S$ & $\\Delta$ & $\\Re S$ \\\\\n'
                '\\midrule\n' % tuple(q[1] for q in CHARGES))
        f.write('\n'.join(srows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_estimators.tex', numbers, __file__)


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='fit the records and write result_estimators.json')
    if ap.parse_args().compute:
        print('wrote ' + anResults.writeResult('estimators', compute()))
        return
    R = anResults.readResult('estimators')
    print('read %s: %s' % (anResults.location('result_estimators.json'), R['meta']))
    report(R)


if __name__ == '__main__':
    main()
