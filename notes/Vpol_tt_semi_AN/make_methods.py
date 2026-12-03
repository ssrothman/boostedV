"""Comparison of extraction methods for the hadronic-W density matrix in tt l+jets at generator level: precision,
closure, and dependence on the simulation (hadronisation model, colour reconnection, FSR scale).

Environment: coffea container (analysis/condor.py IMAGE; scikit-learn), PYTHONPATH=<repo>/analysis:
<repo>/.claude/skills/cms-plotting:<this directory>. Run with apptainer on an interactive node (minutes) or on condor.
Inputs: vpolcommon.RECORDS/<sample>_jets.npz, _variants.npz, _tt.npz, _truth.npz of TEMPLATES and the variation
samples (CP5-CR2 reshowered from the same LHE events as the templates; Herwig 7 from the independent TTsemi sample) (ttcommon.loadJets: hadronic-W jets, true W pT 200-450 GeV, |eta| < 2.4). Per W charge:
- methods (all eight parameters free, ratio model of bvana.polar, response by reweighting the true decay angles to
  W_rho / W_rho_gen with rho_gen the production rho of the charge):
  'linear moments': the 7 energy-flow and 5 charge-flow (kappa = 0.5) E1C estimators;
  'quadratic moments': the same plus the products of each charge-flow with each energy-flow estimator;
  'binned likelihood': indicators of 48 bins (P2 hat: 4 quantiles x azimuth of (cos 2phi, sin 2phi) hat: 4 x Q_z:
  3 quantiles); a Poisson likelihood with templates linear in theta has the same expected precision as the moments
  of the bin indicators;
  'optimal observables': regressions t_a(x) of the per-jet score w_a(Omega) / W_gen(Omega) (bvana.joint basis) on
  the jet features x (all estimators above, kappa = 0.3, 1 charge flows, jet pT, eta, mass, groomed mass, M2), by
  gradient-boosted trees trained on a separate quarter of the events; the fit uses their moments;
- splits by event number: quarter 2 trains the regressions, quarters 0-1 give the response, quarter 3 the per-jet
  covariance and the closure pseudo-data;
- precision: projected covariance at the expected yield per ttcommon.LUMI; for the odd parameters also a no-information
  reference (all charge-flow columns permuted across jets), whose finite sigma is the template-noise floor;
- closure: quarter 3 reweighted to rho_gen + delta (each parameter shifted by 0.05 in turn), fit, pull with the
  pseudo-data covariance;
- simulation dependence: the variation samples fitted with the nominal response, shift from the fit of the nominal sample
  showered from the same LHE events (bootstrap errors of both in quadrature: conservative, the samples share partons); FSR:
  quarter 3 weighted with the shower weight FSR x2 (and x1/2), shift from its unweighted fit; MC uncertainty of each
  shift from a Poisson bootstrap of the shifted sample (NBOOT replicas).
Outputs: methods_table_sigma.tex, methods_table_robust.tex, numbers_methods.tex.
"""
import numpy as np

import anNumbers
import make_estimators as me
import ttcommon as tc
import vpolcommon as vc
from bvana import joint, polar

TEMPLATES = ['TTsemi_ext1']
# variation: (sample, nominal sample showered from the same LHE events); shifts are fit differences, because the
# Herwig truth record does not follow the Pythia decay-quark convention
VARIATIONS = {'Herwig 7': ('TTsemi_Herwig', 'TTsemi'), 'CP5-CR2': ('TTsemi_ext1_CP5CR2', 'TTsemi_ext1')}
FSR = {'FSR x2': 1, 'FSR x1/2': 0}          # PSWeight columns (fsr.murfac=2.0, 0.5)
NBOOT = 20
METHODS = ['linear moments', 'quadratic moments', 'binned likelihood', 'optimal observables']
SHOW = ['rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D', 'Delta', 'Re_S', 'Im_S']
LATEX = {'rho_00': '$\\rho_{00}$', 'Re_rho_pm': '$\\Re\\rho_{+-}$', 'Im_rho_pm': '$\\Im\\rho_{+-}$',
         'Re_D': '$\\Re D$', 'Im_D': '$\\Im D$', 'Delta': '$\\Delta$', 'Re_S': '$\\Re S$', 'Im_S': '$\\Im S$'}


def linear(d):
    return np.concatenate([me.cols(d, 'E3d', me.EVEN_EST, slice(None)),
                           me.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))])


def features(d):
    extra = [me.cols(d, 'Qk%g' % k, polar.CHARGE_ESTIMATORS, slice(None)) for k in (0.3, 1.0)]
    kin = np.array([d['jet_pt'], d['jet_eta'], d['jet_mass'], d['jet_sdMass'], d['jet_all_M2']], dtype=float)
    return np.concatenate([linear(d)] + extra + [kin])


def quadratic(g):
    """The linear estimators and the products of each charge-flow estimator with each energy-flow one (rows 0-6
    energy flow, 7-11 charge flow): the charge information depends on the decay configuration. All pairwise products
    make the covariance nearly singular and the fit unstable."""
    e, q = g[:7], g[7:12]
    return np.concatenate([g, (q[:, None] * e[None]).reshape(-1, g.shape[1])])


class Binning:
    def __init__(self, g):
        self.p2 = np.quantile(g[0], [0.25, 0.5, 0.75])
        self.qz = np.quantile(g[7], [1 / 3, 2 / 3])

    def __call__(self, g):
        a = np.digitize(g[0], self.p2)
        b = np.clip(((np.arctan2(g[2], g[1]) + np.pi) / (np.pi / 2)).astype(int), 0, 3)
        c = np.digitize(g[7], self.qz)
        idx = (a * 4 + b) * 3 + c
        return (idx[None, :] == np.arange(1, 48)[:, None]).astype(float)       # 47: one bin is implied


class Optimal:
    """Gradient-boosted regressions of the eight scores on the jet features."""

    def __init__(self, x, score, w):
        from sklearn.ensemble import HistGradientBoostingRegressor
        self.models = []
        for s in score:
            m = HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05, max_leaf_nodes=31,
                                              early_stopping=True, random_state=1)
            m.fit(x.T, s, sample_weight=w)
            self.models.append(m)

    def __call__(self, x):
        return np.array([m.predict(x.T) for m in self.models])


def chargeData(sample, sgn):
    d = tc.loadJets(sample)
    d = {k: v[np.sign(d['V_id']) == sgn] for k, v in d.items()}
    t = vc.load(sample, 'truth')
    # l+jets events only: the Herwig sample is not filtered at generation and also holds all-jets events
    t = {k: v[(np.sign(t['V_id']) == sgn) & np.isin(t['event'], tc.loadTT(sample)['event'])] for k, v in t.items()}
    return d, t


def concat(parts):
    keys = set.intersection(*(set(p) for p in parts))
    return {k: np.concatenate([p[k] for p in parts]) for k in keys}


def main():
    lo, hi = tc.PT_RANGE
    sigRows, robRows, numbers = [], [], {}
    for charge, sgn in (('plus', 1), ('minus', -1)):
        parts = [chargeData(s, sgn) for s in TEMPLATES]
        d, t = concat([p[0] for p in parts]), concat([p[1] for p in parts])
        g0 = linear(d)
        ok = np.all(np.isfinite(features(d)), axis=0)
        d = {k: v[ok] for k, v in d.items()}
        rgen = vc.productionRho('TTsemi', t, lo, hi)[0]
        tgen = polar.paramsToTheta(rgen)
        q = d['event'] % 4
        th, ph = d['thetaStar'], d['phiStar']
        pm = np.ones(len(th))
        wGen = polar.decayDensity(th, ph, rgen, pm)
        score = joint.basisDensities(th, ph, 1.0)[1:] / wGen
        x = features(d)
        opt = Optimal(x[:, q == 2], score[:, q == 2], d['w'][q == 2])
        binning = Binning(linear(d)[:, q < 2])
        obsFn = {'linear moments': linear, 'quadratic moments': lambda dd: quadratic(linear(dd)),
                 'binned likelihood': lambda dd: binning(linear(dd)), 'optimal observables': lambda dd: opt(features(dd))}
        tmpl, cv = q < 2, q == 3
        perm = np.random.default_rng(2).permutation(len(th))
        dPerm = {k: (v[perm] if k.startswith('Qk') else v) for k, v in d.items()}
        variations = {}
        for name, (smp, ref) in VARIATIONS.items():
            pair = []
            for s_ in (smp, ref):
                dv, _ = chargeData(s_, sgn)
                okv = np.all(np.isfinite(features(dv)), axis=0)
                pair.append({k: v[okv] for k, v in dv.items()})
            variations[name] = pair
        for m in METHODS:
            g = obsFn[m](d)
            resp = polar.responseMatrix(g[:, tmpl], th[tmpl], ph[tmpl], pm[tmpl], rgen, d['w'][tmpl])
            gC, wC = g[:, cv], d['w'][cv]
            dg = gC - np.average(gC, axis=1, weights=wC)[:, None]
            perJet = (dg * wC) @ dg.T / wC.sum()
            sig = np.sqrt(np.diag(polar.projectedCov(resp, tgen, perJet / d['w'].sum(), polar.THETA)))
            sigRows.append('%s & %s & %s \\\\' % ('$W^+$' if sgn > 0 else '$W^-$', m,
                                                  ' & '.join('$%.4f$' % s for s in sig)))
            # no-information reference for the odd parameters: all charge-flow columns permuted across jets (one
            # permutation), same response pipeline; an odd sigma is resolved only if clearly below it
            gP = obsFn[m](dPerm)
            respP = polar.responseMatrix(gP[:, tmpl], th[tmpl], ph[tmpl], pm[tmpl], rgen, d['w'][tmpl])
            gPC = gP[:, cv]
            dgP = gPC - np.average(gPC, axis=1, weights=wC)[:, None]
            covP = (dgP * wC) @ dgP.T / wC.sum() / d['w'].sum()
            sigP = np.sqrt(np.diag(polar.projectedCov(respP, tgen, covP, polar.THETA)))
            sigRows.append(' & \\quad no information & %s \\\\' % ' & '.join(
                '--' if a < 5 else '$%.4f$' % sigP[a] for a in range(8)))
            numbers['methFloor%sDelta%s' % (''.join(w.capitalize() for w in m.split()), charge)] = '%.4f' % sigP[5]
            # closure: quarter 3 reweighted to shifted rho, pulls with the pseudo-data covariance
            pulls = []
            for a in range(8):
                tt_ = tgen.copy()
                tt_[a] += 0.05
                rw = polar.decayDensity(th[cv], ph[cv], polar.thetaToParams(tt_), pm[cv]) / wGen[cv]
                gbar, cov = polar.meanAndCov(gC, wC * rw)
                val, vcov = polar.fitTheta(gbar, cov, resp, polar.THETA)
                pulls.append((val[a] - tt_[a]) / np.sqrt(vcov[a, a]))
            # simulation dependence: shifts with their MC uncertainty (Poisson bootstrap of the shifted sample)
            rng = np.random.default_rng(5)

            def fitW(gv, w):
                gbar, cov = polar.meanAndCov(gv, w)
                return polar.fitTheta(gbar, cov, resp, polar.THETA)[0]

            shifts = {}
            for name, (dv, dr) in variations.items():
                gv, gr = obsFn[m](dv), obsFn[m](dr)
                val = fitW(gv, dv['w']) - fitW(gr, dr['w'])
                bv = np.array([fitW(gv, dv['w'] * rng.poisson(1.0, len(dv['w']))) for _ in range(NBOOT)])
                br = np.array([fitW(gr, dr['w'] * rng.poisson(1.0, len(dr['w']))) for _ in range(NBOOT)])
                shifts[name] = (val, np.hypot(bv.std(axis=0, ddof=1), br.std(axis=0, ddof=1)))
            for name, col in FSR.items():
                fw = d['PSWeight'][cv, col]
                val = fitW(gC, wC * fw) - fitW(gC, wC)
                boot = []
                for _ in range(NBOOT):
                    pw = rng.poisson(1.0, len(wC))
                    boot.append(fitW(gC, wC * fw * pw) - fitW(gC, wC * pw))
                shifts[name] = (val, np.std(boot, axis=0, ddof=1))
            cells = ['$%.1f$' % np.max(np.abs(pulls))]
            for name in list(VARIATIONS) + list(FSR):
                val, err = shifts[name]
                signif = np.abs(val) > 3 * err
                big = int(np.argmax(np.where(signif, np.abs(val), -1))) if signif.any() else None
                cells.append('$%+.3f \\pm %.3f$; %d%s' % (val[0], err[0], signif.sum(), '' if big is None else
                                                          ' (%s $%+.3f$)' % (LATEX[SHOW[big]], val[big])))
                if m == 'linear moments':
                    key = {'Herwig 7': 'Herwig', 'CP5-CR2': 'CRTwo', 'FSR x2': 'FSRup', 'FSR x1/2': 'FSRdown'}[name]
                    numbers['methShiftRhoZero%s%s' % (key, charge)] = '%+.3f' % val[0]
                    numbers['methShiftRhoZeroErr%s%s' % (key, charge)] = '%.3f' % err[0]
            robRows.append('%s & %s & %s \\\\' % ('$W^+$' if sgn > 0 else '$W^-$', m, ' & '.join(cells)))
            key = ''.join(w.capitalize() for w in m.split())
            numbers['methSig%sRhoZero%s' % (key, charge)] = '%.4f' % sig[0]
            numbers['methSig%sDelta%s' % (key, charge)] = '%.4f' % sig[5]
            numbers['methSig%sReD%s' % (key, charge)] = '%.4f' % sig[3]
        sigRows.append('\\addlinespace')
        robRows.append('\\addlinespace')
    with open('methods_table_sigma.tex', 'w') as f:
        f.write('%% Generated by make_methods.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 8 + '}\n\\toprule\n')
        f.write('$W$ & Method & %s \\\\\n\\midrule\n' % ' & '.join(LATEX[p] for p in SHOW))
        f.write('\n'.join(sigRows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('methods_table_robust.tex', 'w') as f:
        f.write('%% Generated by make_methods.py; do not edit.\n\\begin{tabular}{llccccc}\n\\toprule\n')
        f.write('$W$ & Method & closure: max $|$pull$|$ & \\multicolumn{4}{c}{shift of $\\rho_{00}$; number of '
                'parameters shifted by $>3$ MC s.d. (largest)} \\\\\n & & & %s \\\\\n\\midrule\n' %
                ' & '.join(list(VARIATIONS) + list(FSR)))
        f.write('\n'.join(robRows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_methods.tex', numbers, __file__)


if __name__ == '__main__':
    main()
