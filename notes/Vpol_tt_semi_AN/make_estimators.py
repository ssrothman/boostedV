"""Design of the E1C estimators in tt l+jets at generator level: accuracy of the leading-order relations against the
boost (toy decays), and a comparison of estimator variants (particle weights, angles, thresholds, exponents, core cuts,
finite-boost forms, charge-weight exponents) by statistical precision and by sensitivity to the FSR scale and the
hadronisation model.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/TTsemi*_jets.npz, _variants.npz
(analysis/studies/vpol/make_variants.py), _truth.npz. Method: hadronic-W jets (vpolcommon.bosonJets) with the channel
selection, 200 < pT_W < 450 GeV; statistical precision projected to the expected yield per vpolcommon.LUMI = 100 fb^-1
(LO cross section, generator level) as make_extraction.py (response from even events, projected covariance of the odd
ones).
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
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import vpolcommon as vc
from bvana import polar

EVEN_EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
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
    ('core $\\theta<1.5\\sqrt{M_2}$', 'E3dcore1.5', EVEN_EST),
    ('core $\\theta<2\\sqrt{M_2}$', 'E3dcore2', EVEN_EST),
    ('core $\\theta<3\\sqrt{M_2}$', 'E3dcore3', EVEN_EST),
]
ODD_VARIANTS = [('$\\kappa=%g$' % k, 'Qk%g' % k) for k in (0.0, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5)] + [
    ('$\\kappa=0.5$, $\\pt>0.5\\GeV$', 'Qk0.5pt0.5'), ('$\\kappa=0.5$, $\\pt>1\\GeV$', 'Qk0.5pt1'),
    ('$\\kappa=0.5$, $\\pt>2\\GeV$', 'Qk0.5pt2'), ('$\\kappa=0.5$, $\\pt$ weights', 'Qk0.5ptw')]
CH = 'TTsemi'
PT = (200, 450)
HAD = (('reseed', 'reseed'), ('CP5CR2', 'CP5-CR2'), ('Herwig', 'Herwig 7'))


def withVariants(sample):
    d = vc.loadSample(sample)
    v = vc.loadSample(sample, 'variants')
    if d is None or v is None:
        return None
    d.update({k: x for k, x in v.items() if k not in ('event', 'jetIdx', 'w')})
    return d


def channelData(ch):
    parts = [withVariants(s) for s in vc.CHANNELS[ch][2]]
    if any(p is None for p in parts):
        return None
    keys = set.intersection(*(set(p) for p in parts))
    return {k: np.concatenate([p[k] for p in parts]) for k in keys}


def selection(d, prefix, names, charge=None):
    """Hadronic-W jets of one charge (None: both) in PT with finite estimators."""
    k = vc.channelSelection(CH, d) & vc.bosonJets(CH, d, charge) & (d['V_pt'] >= PT[0]) & (d['V_pt'] < PT[1])
    return k & np.all(np.isfinite(cols(d, prefix, names, slice(None))), axis=0)


def halves(t, charge=None):
    """Production rho of the even- and odd-numbered events (response and pseudo-data of stat())."""
    return [vc.productionRho(CH, t, *PT, par, charge=charge)[0] for par in (0, 1)]


def cols(d, prefix, names, k):
    return np.array([d['%s__%s' % (prefix, e)][k] for e in names], dtype=float)


def stat(d, k, g, rA, rB, free, fixed):
    """Projected sigma at the expected yield: response from even events, per-jet covariance of the odd ones."""
    A, B = k & (d['event'] % 2 == 0), k & (d['event'] % 2 == 1)
    gA, gB = g[:, A[k]], g[:, B[k]]
    resp = polar.responseMatrix(gA, d['thetaStar'][A], d['phiStar'][A], d['pMinus'][A], rA, d['w'][A])
    wB = d['w'][B]
    dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
    perJet = (dg * wB) @ dg.T / wB.sum()
    t = polar.paramsToTheta(rB)
    return np.sqrt(np.diag(polar.projectedCov(resp, t, perJet / d['w'][k].sum(), free)))


def fitShift(d, k, g, w, wResp, r, dv=None, kv=None, gv=None):
    """Fit of the even parameters with the response from weights wResp; pseudo-data: (dv, kv, gv) or the nominal."""
    resp = polar.responseMatrix(g, d['thetaStar'][k], d['phiStar'][k], d['pMinus'][k], r, wResp)
    if dv is None:
        gbar, cov = polar.meanAndCov(g, w)
    else:
        gbar, cov = polar.meanAndCov(gv, dv['w'][kv])
    t = polar.paramsToTheta(r)
    return polar.fitTheta(gbar, cov, resp, polar.EVEN, dict(zip(polar.ODD, t[5:])))[0]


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
    gammas, dev = loGamma()
    fig, ax = plt.subplots()
    for k, lab, ls in (('P2', r'$\hat P_2$', 'o-'), ('D', r'$\mathcal{D}$', 's-')):
        ax.plot(gammas, dev[k], ls, label=lab + ' (small-angle form)')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.set_xticks([2, 5, 10, 20, 50], ['2', '5', '10', '20', '50'])
    ax.text(0.04, 0.12, 'finite-boost forms: deviation < %.0e' % max(dev['P2x'].max(), dev['Dx'].max(), 1e-12),
            transform=ax.transAxes, fontsize=14)
    ax.set_xlabel(r'Boost $\gamma = E_W/m_W$')
    ax.set_ylabel('Mean |estimator - true harmonic|')
    ax.text(0.04, 0.05, r"$W\to q\bar q'$ partons, exact kinematics, $m=80.4$ GeV", transform=ax.transAxes,
            fontsize=14)
    cmsplot.label(ax)
    cmsplot.legend(ax)
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'estimators_lo_gamma'))
    for gam in (2.5, 5.0):
        i = list(gammas).index(gam)
        tag = {2.5: 'TwoHalf', 5.0: 'Five'}[gam]
        numbers['estLoDevPtwo' + tag] = '%.3f' % dev['P2'][i]
        numbers['estLoDevD' + tag] = '%.3f' % dev['D'][i]
    numbers['estLoMaxExact'] = '%.0e' % max(dev['P2x'].max(), dev['Dx'].max(), 1e-12)

    # even-parameter variants (charges pooled)
    d = withVariants(CH)
    t = vc.load(CH, 'truth')
    rA, rB = halves(t)
    r = vc.productionRho(CH, t, *PT)[0]
    had = {tag: withVariants(CH + '_' + tag) for tag, _ in HAD}
    psNames = vc.meta(CH)['psWeightNames']
    rows, sigNom = [], None
    for lab, prefix, names in EVEN_VARIANTS:
        k = selection(d, prefix, names)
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
        cells.append('%.3f / %.3f' % (fsr[0], fsr[polar.EVEN.index('Re_D')]))
        for tag, _ in HAD:
            dv = had[tag]
            if dv is None:
                cells.append('--')
                continue
            kv = selection(dv, prefix, names)
            sh = fitShift(d, k, g, w, w, r, dv, kv, cols(dv, prefix, names, kv)) - v0
            cells.append('%+.3f / %+.3f' % (sh[1], sh[polar.EVEN.index('Re_D')]))
            if prefix == 'E3d' and names == EVEN_EST:
                numbers['estHad%sRePM' % tag.replace('5', 'Five').replace('CR2', 'CRtwo')] = '%.3f' % abs(sh[1])
        rows.append('%s & %s \\\\' % (lab, ' & '.join(cells)))
    with open('estimators_table_even.tex', 'w') as f:
        f.write('%% Generated by make_estimators.py; do not edit.\n\\begin{tabular}{l' + 'c' * 5 + '}\n\\toprule\n')
        f.write(' & $\\sigma/\\sigma_{\\mathrm{nominal}}$ & FSR shift & \\multicolumn{3}{c}{shift $\\Re\\rho_{+-}$ / '
                '$\\Re D$} \\\\\n Variant & $\\rhoz$ / $\\Re\\rho_{+-}$ & $\\rhoz$ / $\\Re D$ & ' +
                ' & '.join(lab for _, lab in HAD) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')

    # odd-parameter variants, per W charge: precision on Delta and Re S, all eight parameters fitted
    halvesQ = {c: halves(t, c) for c, *_ in vc.CHARGES}
    orows = []
    for lab, prefix in ODD_VARIANTS:
        cells = []
        for c, *_ in vc.CHARGES:
            g = np.concatenate([cols(d, 'E3d', EVEN_EST, slice(None)), cols(d, prefix, polar.CHARGE_ESTIMATORS,
                                                                               slice(None))])
            k = vc.channelSelection(CH, d) & vc.bosonJets(CH, d, c) & (d['V_pt'] >= PT[0]) & (d['V_pt'] < PT[1])
            k &= np.all(np.isfinite(g), axis=0)
            s = stat(d, k, g[:, k], *halvesQ[c], polar.THETA, None)
            cells.append('%.3f / %.3f' % (s[polar.THETA.index('Delta')], s[polar.THETA.index('Re_S')]))
            if prefix == 'Qk0.5':
                key = [q[2] for q in vc.CHARGES if q[0] == c][0]
                numbers['estOddSigDelta' + key] = '%.3f' % s[polar.THETA.index('Delta')]
                numbers['estOddSigReS' + key] = '%.3f' % s[polar.THETA.index('Re_S')]
        orows.append('%s & %s \\\\' % (lab, ' & '.join(cells)))
    with open('estimators_table_odd.tex', 'w') as f:
        f.write('%% Generated by make_estimators.py; do not edit.\n\\begin{tabular}{lcc}\n\\toprule\n')
        f.write(' & \\multicolumn{2}{c}{$\\sigma(\\Delta)$ / $\\sigma(\\Re S)$, $%d<\\pt^W<%d\\GeV$} \\\\\n' % PT)
        f.write('Charge weights & ' + ' & '.join(q[1] for q in vc.CHARGES) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(orows) + '\n\\bottomrule\n\\end{tabular}\n')

    # staged shower: where the information is lost (even columns pooled, odd columns per W charge)
    srows = []
    for tag, lab in (('stageLO', 'partons, no shower'), ('stageFSR', '+ FSR (partons)'),
                     ('stageHad', '+ hadronisation'), ('', '+ ISR and MPI (nominal)')):
        ds = withVariants(CH + ('_' + tag if tag else ''))
        if ds is None:
            continue
        g = np.concatenate([cols(ds, 'E3d', EVEN_EST, slice(None)), cols(ds, 'Qk0.5', polar.CHARGE_ESTIMATORS,
                                                                            slice(None))])
        cells = []
        for charge in (None,) + tuple(c for c, *_ in vc.CHARGES):
            # contained decays only: at parton level an uncontained decay leaves a one-parton jet, whose estimators
            # are 0/0 (no angular information)
            k = vc.channelSelection(CH, ds) & vc.bosonJets(CH, ds, charge) & (ds['V_pt'] >= PT[0]) & \
                (ds['V_pt'] < PT[1]) & ds['contained'].astype(bool) & np.all(np.isfinite(g), axis=0)
            hA, hB = halves(t, charge)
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
