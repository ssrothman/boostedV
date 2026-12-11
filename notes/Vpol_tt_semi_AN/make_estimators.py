"""Design of the E1C estimators in tt l+jets at generator level: accuracy of the leading-order relations against the
boost (toy decays), and a comparison of estimator variants (particle weights, angles, thresholds, exponents, core cuts,
finite-boost forms, charge-weight exponents) by statistical precision and by sensitivity to the FSR scale and the
hadronisation model.

Environment: coffea container (condor, submit_an.py) or mambaforge dev (PYTHONPATH=<repo>/analysis:
<repo>/analysis/studies/vpol:<this directory>). Inputs: records.RECORDS/TTsemi_tmpl{0..9}_r4[_<variation>]_{jets,
variants,wide,tt,lhe}.npz (the 4M-event nominal and its variations from the same LHE events; slim_records.py).
Variants that exist only in the variation samples (added after the nominal production) are evaluated on the reseeded
nominal.
Method: W jets among the candidates of the generator-level selection (records.genSelection: leading jet, soft-drop mass
window), 200 < pT_W < 450 GeV; nominal sample with the hard-process truth (records.loadHP), response reference = the
production rho (records.productionRhoHP); statistical precision at the expected yield per records.LUMI = 100 fb^-1
(LO cross section, generator level) from the debiased information (bvana.polar, 20 template replicas).
- Even (energy-flow) variants: both W charges pooled (the energy flow does not distinguish q from qbar, so the pooled
  reweighting is exact for these estimators). FSR: response recomputed with the shower weights (x2, x1/2), largest shift
  of the nominal fit; hadronisation: TTsemi reshowered (reseeded nominal, CP5-CR2, Herwig 7), nominal response.
- Charge-weight (odd) variants and the staged shower's odd columns: per W charge (productionRho and jets of one
  charge), since Delta and Re S have opposite signs for W+ and W- and a pooled reweighting would change the charge mix.
- Staged shower: TTsemi with ISR, MPI, FSR and hadronisation switched off in steps (gen/variations/stage*.cmnd, same LHE
  events); rows whose records are missing are skipped.
Outputs: estimators_table_even.tex, estimators_table_odd.tex, estimators_table_stage.tex, numbers_estimators.tex,
<figures>/estimators_lo_gamma.pdf/png.
"""

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import records as rec
import vpolcommon as vc
from bvana import closure, polar
from records import EVEN_EST, cols, fitShift, hasCols, selection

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
CH = rec.NOMINAL_4M[0]
HAD = (('reseed', 'reseed'), ('CP5CR2', 'CP5-CR2'), ('Herwig', 'Herwig 7'), ('vincia1', 'Vincia'))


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
        v0 = fitShift(d, k, g, wb, wb, r)
        fsr.append([fitShift(d, k, g, wb, wb * d['PSWeight'][k, psNames.index(nm)], r) - v0
                    for nm in ('fsr.murfac=0.5', 'fsr.murfac=2.0')])
    return np.std(fsr, axis=0, ddof=1).max(axis=0)


def varErrors(d, k, g, w, r, dv, prefix, names, nboot=30):
    """MC standard deviation of the nominal row's shift under one variation: Poisson bootstrap with one weight per LHE
    event, common to the nominal and the varied sample (paired by lheRow), so that only the independent showers
    contribute."""
    rng = np.random.default_rng(29)
    kv = selection(dv, prefix, names)
    var = []
    for _ in range(nboot):
        b = closure.pairedPoisson([d['lheRow'], dv['lheRow']], rng)
        wb = w * b(d['lheRow'][k])
        dvb = dict(dv, w=dv['w'] * b(dv['lheRow']))
        var.append(fitShift(d, k, g, wb, wb, r, dvb, kv, cols(dv, prefix, names, kv)) - fitShift(d, k, g, wb, wb, r))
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


def main():
    numbers = {}
    cmsplot.style()
    rec.setColumns(COLUMNS)

    # even-parameter variants (charges pooled); the variations are loaded one at a time (memory)
    d = withVariants('', hp=True)
    rA, rB = rec.halves()
    r = rA
    psNames = vc.meta(CH)['psWeightNames']
    iRD = polar.EVEN.index('Re_D')
    rowsInfo, sigNom = [], None
    for lab, prefix, names, *cut in EVEN_VARIANTS:
        if not hasCols(d, prefix, names):
            continue
        extra = cut[0] if cut else (lambda x: True)
        k = selection(d, prefix, names) & extra(d)
        g = cols(d, prefix, names, k)
        s = stat(d, k, g, rA, rB, polar.EVEN, None)
        if sigNom is None:
            sigNom = s
        cells = [' / '.join('%.2f' % (s[polar.EVEN.index(p)] / sigNom[polar.EVEN.index(p)])
                            for p in ('rho_00', 'Re_rho_pm'))]
        w = d['w'][k]
        v0 = fitShift(d, k, g, w, w, r)
        sh = [fitShift(d, k, g, w, w * d['PSWeight'][k, psNames.index(nm)], r) - v0
              for nm in ('fsr.murfac=0.5', 'fsr.murfac=2.0')]
        fsr = np.max(np.abs(sh), axis=0)
        cells.append('%.3f / %.3f' % (fsr[0], fsr[iRD]))
        # g is not kept (memory): cols() gives the same array again
        rowsInfo.append(dict(lab=lab, prefix=prefix, names=names, extra=extra, k=k, w=w, v0=v0, cells=cells))
    first = rowsInfo[0]
    gFirst = cols(d, first['prefix'], first['names'], first['k'])
    sf = fsrErrors(d, first['k'], gFirst, first['w'], r, psNames)
    errCells = ['%.3f / %.3f' % (sf[0], sf[iRD])]
    for tag, _ in HAD:
        dv = withVariants(tag, hp=True)
        for ri in rowsInfo:
            if dv is None or not hasCols(dv, ri['prefix'], ri['names']):
                ri['cells'].append('--')
                continue
            kv = selection(dv, ri['prefix'], ri['names']) & ri['extra'](dv)
            g = cols(d, ri['prefix'], ri['names'], ri['k'])
            sh = fitShift(d, ri['k'], g, ri['w'], ri['w'], r, dv, kv, cols(dv, ri['prefix'], ri['names'], kv)) - ri['v0']
            ri['cells'].append('%+.3f / %+.3f / %+.3f' % (sh[0], sh[1], sh[iRD]))
            if ri is first:
                numbers['estHad%sRhoZero' % hadKey(tag)] = '%.3f' % abs(sh[0])
                numbers['estHad%sRePM' % hadKey(tag)] = '%.3f' % abs(sh[1])
                numbers['estHad%sReD' % hadKey(tag)] = '%.3f' % abs(sh[iRD])
        if dv is None:
            errCells.append('--')
        else:
            e = varErrors(d, first['k'], gFirst, first['w'], r, dv, first['prefix'], first['names'])
            errCells.append('%.3f / %.3f / %.3f' % (e[0], e[1], e[iRD]))
            numbers['estHad%sReDErr' % hadKey(tag)] = '%.3f' % e[iRD]
            numbers['estHad%sRhoZeroErr' % hadKey(tag)] = '%.3f' % e[0]
        del dv
    rows = []
    for ri in rowsInfo:
        rows.append('%s & %s \\\\' % (ri['lab'], ' & '.join(ri['cells'])))
        if ri is first:
            rows.append('\\quad MC uncertainty & & %s \\\\' % ' & '.join(errCells))
    del rowsInfo
    # of the variants, the odd-parameter rows read only E3d and the charge-flow ones (memory)
    oddKeep = {'E3d'} | {p for _, p in ODD_VARIANTS}
    d = {key: x for key, x in d.items() if '__' not in key or key.split('__')[0] in oddKeep}
    with open('estimators_table_even.tex', 'w') as f:
        f.write('%% Generated by make_estimators.py; do not edit.\n\\begin{tabular}{l' + 'c' * (2 + len(HAD)) + '}\n\\toprule\n')
        f.write(' & $\\sigma/\\sigma_{\\mathrm{nominal}}$ & FSR shift & \\multicolumn{%d}{c}{shift $\\rhoz$ / $\\Re\\rho_{+-}$ / ' % len(HAD) +
                '$\\Re D$} \\\\\n Variant & $\\rhoz$ / $\\Re\\rho_{+-}$ & $\\rhoz$ / $\\Re D$ & ' +
                ' & '.join(lab for _, lab in HAD) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')

    # odd-parameter variants, per W charge: precision on Delta and Re S, all eight parameters fitted
    halvesQ = {c: rec.halves(c) for c, *_ in vc.CHARGES}
    reseed = None                     # loaded only if a variant exists only in the reseeded sample
    orows = []
    for lab, prefix in ODD_VARIANTS:
        # variants added after the nominal production exist only in the variation samples: the reseeded nominal
        if not hasCols(d, prefix, polar.CHARGE_ESTIMATORS) and reseed is None:
            reseed = withVariants('reseed', hp=True)
        do = d if hasCols(d, prefix, polar.CHARGE_ESTIMATORS) else reseed
        if do is None or not hasCols(do, prefix, polar.CHARGE_ESTIMATORS):
            continue
        if do is not d:
            lab += ' (reseeded sample)'
        cells = []
        for c, *_ in vc.CHARGES:
            g = np.concatenate([cols(do, 'E3d', EVEN_EST, slice(None)), cols(do, prefix, polar.CHARGE_ESTIMATORS,
                                                                                slice(None))])
            k = selection(do, 'E3d', EVEN_EST, c) & np.all(np.isfinite(g), axis=0)
            s = stat(do, k, g[:, k], *halvesQ[c], polar.THETA, None)
            # no-information control: the charge-flow observables permuted across jets
            gc = g[:, k].copy()
            gc[len(EVEN_EST):] = gc[len(EVEN_EST):, np.random.default_rng(31).permutation(k.sum())]
            sc = stat(do, k, gc, *halvesQ[c], polar.THETA, None)
            iD, iS = polar.THETA.index('Delta'), polar.THETA.index('Re_S')
            fmt = lambda x: '%.3f' % x if np.isfinite(x) else '$\\infty$'
            cells.append('%s / %s (%s / %s)' % (fmt(s[iD]), fmt(s[iS]), fmt(sc[iD]), fmt(sc[iS])))
            if prefix == 'Qk0.5':
                key = [q[2] for q in vc.CHARGES if q[0] == c][0]
                numbers['estOddSigDelta' + key] = '%.3f' % s[polar.THETA.index('Delta')]
                numbers['estOddSigReS' + key] = '%.3f' % s[polar.THETA.index('Re_S')]
        orows.append('%s & %s \\\\' % (lab, ' & '.join(cells)))
    del d, do, reseed                 # the staged-shower samples are loaded without them (memory)
    with open('estimators_table_odd.tex', 'w') as f:
        f.write('%% Generated by make_estimators.py; do not edit.\n\\begin{tabular}{lcc}\n\\toprule\n')
        f.write(' & \\multicolumn{2}{c}{$\\sigma(\\Delta)$ / $\\sigma(\\Re S)$ (control), $%d<\\pt^W<%d\\GeV$} \\\\\n' % rec.PT_RANGE)
        f.write('Charge weights & ' + ' & '.join(q[1] for q in vc.CHARGES) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(orows) + '\n\\bottomrule\n\\end{tabular}\n')

    # staged shower: where the information is lost (even columns pooled, odd columns per W charge)
    srows = []
    for tag, lab in (('stageLO', 'partons, no shower'), ('stageFSR', '+ FSR (partons)'),
                     ('stageHad', '+ hadronisation'), ('', '+ ISR and MPI (nominal)')):
        ds = withVariants(tag, hp=True)
        if ds is not None:
            ds['pMinus'] = np.ones(len(ds['w']))
        if ds is None:
            continue
        g = np.concatenate([cols(ds, 'E3d', EVEN_EST, slice(None)), cols(ds, 'Qk0.5', polar.CHARGE_ESTIMATORS,
                                                                            slice(None))])
        cells = []
        for charge in (None,) + tuple(c for c, *_ in vc.CHARGES):
            # contained decays only: at parton level an uncontained decay leaves a one-parton jet, whose estimators
            # are 0/0 (no angular information)
            k = selection(ds, 'E3d', EVEN_EST, charge) & ds['contained'].astype(bool) & np.all(np.isfinite(g), axis=0)
            hA, hB = rec.halves(charge)
            c, sn, p_ = ds['cosTheta'][k], np.sin(ds['thetaStar'][k]), ds['phiStar'][k]
            ideal = np.array([(3 * c * c - 1) / 2, np.cos(2 * p_), np.sin(2 * p_), sn * c * np.cos(p_),
                              sn * c * np.sin(p_), c, sn * np.cos(p_), sn * np.sin(p_)])
            sI = stat(ds, k, ideal, hA, hB, polar.THETA, None)
            if charge is None:
                sE = stat(ds, k, g[:7, k], hA, hB, polar.EVEN, None)
                cells += ['%.2f' % (sE[polar.EVEN.index(q)] / sI[polar.THETA.index(q)])
                          for q in ('rho_00', 'Re_rho_pm', 'Re_D')]
            else:
                sQ = stat(ds, k, g[:, k], hA, hB, polar.THETA, None)
                cells += ['%.1f' % (sQ[polar.THETA.index(q)] / sI[polar.THETA.index(q)]) for q in ('Delta', 'Re_S')]
        srows.append('%s & %s \\\\' % (lab, ' & '.join(cells)))
    with open('estimators_table_stage.tex', 'w') as f:
        f.write('%% Generated by make_estimators.py; do not edit.\n\\begin{tabular}{lccccccc}\n\\toprule\n')
        f.write('Simulation stage & \\multicolumn{7}{c}{$\\sigma$(E1C) / $\\sigma$(true angles)} \\\\\n'
                ' & \\multicolumn{3}{c}{both charges} & \\multicolumn{2}{c}{%s} & \\multicolumn{2}{c}{%s} \\\\\n'
                ' & $\\rhoz$ & $\\Re\\rho_{+-}$ & $\\Re D$ & $\\Delta$ & $\\Re S$ & $\\Delta$ & $\\Re S$ \\\\\n'
                '\\midrule\n' % tuple(q[1] for q in vc.CHARGES))
        f.write('\n'.join(srows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_estimators.tex', numbers, __file__)


if __name__ == '__main__':
    main()
