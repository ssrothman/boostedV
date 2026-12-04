"""Comparison of extraction methods for the hadronic-W density matrix and their closure (Section "Extraction methods"),
tt l+jets at generator level, per W charge.

Samples (independent MadGraph runs of the same unpolarized decay chain): TEMPLATES give the response, PSEUDO the
pseudo-data, TRAIN the training of the learned observables. Selection: ttcommon.genSelection (leading jet, mass window)
through ttcommon.loadHP (hard-process truth), W pT 200-450 GeV, |eta_W| < 2.4, all candidates of the selection (W jets
and others: the response contains them, the pseudo-data have the same composition).
Methods (all with the response of bvana.polar from the TEMPLATES reweighted with the hard-process decay angles, reference
= the production rho; all eight parameters free when charge observables are used, else the odd ones fixed):
  'linear moments': the seven energy-flow (E3d) and five charge-flow (kappa = 0.5) E1C observables;
  'quadratic moments': the same and the products of each charge-flow with each energy-flow observable;
  'binned (energy flow)': indicators of NBIN_P2 quantile bins of P2 hat x NBIN_Q2 bins of the azimuth of Q2 x NBIN_D bins
      of the azimuth of D (one bin left out); the moments of bin indicators have the expected precision of a Poisson
      likelihood of the bin counts with templates linear in rho;
  'learned observables': gradient-boosted regressions t_a(x) of the per-jet score w_a(Omega)/W_gen(Omega) (bvana.joint
      basis densities) on the jet features x (the observables above, kappa = 0.3 and 1 charge flows, jet pT, eta, mass,
      soft-drop mass, M2), trained on TRAIN; their moments are fitted.
Precision: debiased Fisher information at the expected yield per ttcommon.LUMI (30 template replicas); no-information
controls: the charge observables permuted across jets (odd parameters) and all observables of a jet paired with the decay
angles of another jet (all parameters).
Closure: NPSEUDO independent pseudo-experiments (disjoint subsamples of PSEUDO by event number), each reweighted to a
density matrix with every even parameter shifted from the production by a random amount in [-0.05, 0.05] (odd parameters
at the production values), fitted with the TEMPLATES response; pulls with the total uncertainty (fit plus the
template-replica spread); mean, width and chi^2 probability per parameter (the template noise is common to the
pseudo-experiments, a small correlation for templates much larger than a subsample). Residual against the distance from the template: the
pseudo-data reweighted to rho_00, Re rho_+-, Re D shifted by s in [-0.15, 0.25], with the template-replica band.
Generalisation of the learned observables: trained on TRAIN, the precision with the response from TEMPLATES (independent
events) and the closure on PSEUDO (independent events).

Environment: coffea container (analysis/condor.py IMAGE; scikit-learn) or mambaforge dev with scikit-learn,
PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<repo>/.claude/skills/cms-plotting:<this directory>.
Inputs: vpolcommon.RECORDS/<sample>_{jets,variants,tt,lhe}.npz of TEMPLATES, PSEUDO, TRAIN.
Outputs: methods_table_sigma.tex, methods_table_closure.tex, numbers_methods.tex, <figures>/methods_residuals.pdf/png,
methods_pulls.pdf/png.
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import make_estimators as me
import ttcommon as tc
from bvana import joint, polar, spin

# independent hard-process events in each role (TTsemi_tmpl2 repeats TTsemi_chain's MadGraph seed and is not used)
TEMPLATES = ['TTsemi_tmpl1', 'TTsemi_chain']
PSEUDO = 'TTsemi_tmpl0'
TRAIN = 'TTsemi_ext1'
NBOOT = 30
NPSEUDO = 20
NBIN_P2, NBIN_Q2, NBIN_D = 5, 6, 4
METHODS = ['linear moments', 'quadratic moments', 'binned (energy flow)', 'learned observables']
NAMES = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
         '$\\Im S$']


def load(samples):
    parts = [tc.loadHP(s) for s in samples]
    for p in parts:
        p['w'] = p['w'] / len(parts)
    keys = set.intersection(*(set(p) for p in parts))
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    k = (d['hp_Wh_pt'] >= tc.PT_RANGE[0]) & (d['hp_Wh_pt'] < tc.PT_RANGE[1]) & (np.abs(d['hp_Wh_eta']) < 2.4)
    k &= np.all(np.isfinite(features(d)), axis=0)
    return {key: x[k] for key, x in d.items()}


def linear(d):
    return np.concatenate([me.cols(d, 'E3d', me.EVEN_EST, slice(None)),
                           me.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))])


def quadratic(g):
    e, q = g[:7], g[7:12]
    return np.concatenate([g, (q[:, None] * e[None]).reshape(-1, g.shape[1])])


def features(d):
    extra = [me.cols(d, 'Qk%g' % k, polar.CHARGE_ESTIMATORS, slice(None)) for k in (0.3, 1.0)]
    kin = np.array([d['jet_pt'], d['jet_eta'], d['jet_mass'], d['jet_sdMass'], d['jet_all_M2']], dtype=float)
    return np.concatenate([linear(d)] + extra + [kin])


class Binning:
    def __init__(self, g):
        self.p2 = np.quantile(g[0], np.linspace(0, 1, NBIN_P2 + 1)[1:-1])

    def __call__(self, g):
        a = np.digitize(g[0], self.p2)
        b = np.clip(((np.arctan2(g[2], g[1]) + np.pi) / (2 * np.pi / NBIN_Q2)).astype(int), 0, NBIN_Q2 - 1)
        c = np.clip(((np.arctan2(g[6], g[5]) + np.pi) / (2 * np.pi / NBIN_D)).astype(int), 0, NBIN_D - 1)
        idx = (a * NBIN_Q2 + b) * NBIN_D + c
        n = NBIN_P2 * NBIN_Q2 * NBIN_D
        return (idx[None, :] == np.arange(1, n)[:, None]).astype(float)


class Learned:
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


def covOfMeans(g, w):
    dg = g - np.average(g, axis=1, weights=w)[:, None]
    return (dg * w) @ dg.T / w.sum() / w.sum()


def precision(g, d, r0, free, rng):
    th, ph, w = d['thetaStar'], d['phiStar'], d['w']
    one = np.ones(len(w))
    resp = polar.responseMatrix(g, th, ph, one, r0, w)
    reps = polar.responseReplicas(g, th, ph, one, r0, w, nboot=NBOOT, rng=rng)
    return polar.precisionFromInformation(polar.debiasedInformation(resp, reps, polar.paramsToTheta(r0), covOfMeans(g, w),
                                                                     free)), resp, reps


def fitTotal(gP, wP, resp, reps, free, fixed, gT, wT):
    """Fit and its total variance: the fit covariance plus the spread over the template replicas. The covariance of the
    pseudo-data means is the expected one: the per-jet covariance of the templates (wT: weighted to the same target)
    scaled by the effective size of the pseudo-data, so that sparse bins of a small pseudo-experiment do not make it
    singular."""
    gbar = np.average(gP, axis=1, weights=wP)
    dg = gT - np.average(gT, axis=1, weights=wT)[:, None]
    cov = (dg * wT) @ dg.T / wT.sum() * (wP ** 2).sum() / wP.sum() ** 2
    val, V = polar.fitTheta(gbar, cov, resp, free, fixed)
    alt = np.array([polar.fitTheta(gbar, cov, r, free, fixed)[0] for r in reps])
    return val, np.diag(V) + alt.var(axis=0, ddof=1)


def main():
    cmsplot.style()
    rng = np.random.default_rng(5)
    numbers, srows, crows = {}, [], []
    T, P, R = load(TEMPLATES), load([PSEUDO]), load([TRAIN])
    numbers['methNTempl'] = '%d' % len(T['w'])
    numbers['methNPseudo'] = '%d' % len(P['w'])
    resid, allPulls, oddSig = {}, {}, []
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        sel = lambda d: {k: v[np.sign(d['V_id']) == sgn] for k, v in d.items()}
        t, p, r = sel(T), sel(P), sel(R)
        r0 = tc.productionRhoHP(TEMPLATES[0], sgn)
        t0 = polar.paramsToTheta(r0)
        scoreR = joint.basisDensities(r['thetaStar'], r['phiStar'], 1.0)[1:] / \
            polar.decayDensity(r['thetaStar'], r['phiStar'], r0, np.ones(len(r['w'])))
        learned = Learned(features(r), scoreR, r['w'])
        binning = Binning(linear(t))
        obs = {'linear moments': (linear, polar.THETA), 'quadratic moments': (lambda d: quadratic(linear(d)), polar.THETA),
               'binned (energy flow)': (lambda d: binning(linear(d)), polar.EVEN),
               'learned observables': (lambda d: learned(features(d)), polar.THETA)}
        permQ = rng.permutation(len(t['w']))
        tq = dict(t)
        for e in polar.CHARGE_ESTIMATORS:
            for kap in ('0.3', '0.5', '1'):                  # every charge flow, also those of the learned features
                tq['Qk%s__%s' % (kap, e)] = t['Qk%s__%s' % (kap, e)][permQ]
        permA = rng.permutation(len(t['w']))
        ta = dict(t)
        ta['thetaStar'], ta['phiStar'] = t['thetaStar'][permA], t['phiStar'][permA]
        for m in METHODS:
            fn, free = obs[m]
            gT = fn(t)
            s, resp, reps = precision(gT, t, r0, free, rng)
            sQ = precision(fn(tq), t, r0, free, rng)[0] if free is polar.THETA else None
            sA = precision(gT, ta, r0, free, rng)[0]
            # the closure fits free only the parameters the observables constrain (as the precision does)
            free = [q for q, x in zip(free, s) if np.isfinite(x)]
            fixed = {q: t0[polar.THETA.index(q)] for q in polar.THETA if q not in free}
            fmt = lambda x: '$%.4f$' % x if np.isfinite(x) else 'unconstr.'
            full = lambda v: list(v) + [np.nan] * (8 - len(v))
            srows.append('%s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if m == METHODS[0] else '', m,
                                                 ' & '.join(fmt(x) if not np.isnan(x) or x == np.inf else '--'
                                                            for x in full(s))))
            if sQ is not None:
                srows.append(' & \\quad control: charge permuted & %s \\\\' % ' & '.join(
                    fmt(x) if not np.isnan(x) else '--' for x in full(sQ)))
            srows.append(' & \\quad control: angles of another jet & %s \\\\' % ' & '.join(
                fmt(x) if not np.isnan(x) else '--' for x in full(sA)))
            key = ''.join(w_.capitalize() for w_ in m.replace('(', '').replace(')', '').split())
            numbers['methSig%sRhoZero%s' % (key, ch)] = '%.4f' % s[0]
            numbers['methSig%sReD%s' % (key, ch)] = '%.4f' % s[3]
            numbers['methCtrlUnc%s%s' % (key, ch)] = '%d' % int(np.sum(~np.isfinite(sA)))
            if m in ('linear moments', 'quadratic moments'):
                oddSig += [x for x in s[5:] if np.isfinite(x)]
            # closure: NPSEUDO independent pseudo-experiments (disjoint subsamples of PSEUDO by event number), each
            # reweighted to a target with every even parameter shifted by a random amount in [-0.05, 0.05]
            gP = fn(p)
            pulls = []
            idx = [polar.THETA.index(q) for q in polar.EVEN]
            dens0 = polar.decayDensity(p['thetaStar'], p['phiStar'], r0, np.ones(len(p['w'])))
            densT0 = polar.decayDensity(t['thetaStar'], t['phiStar'], r0, np.ones(len(t['w'])))
            part = p['event'] % NPSEUDO
            for i in range(NPSEUDO):
                ki = part == i
                target = t0.copy()
                target[:5] += rng.uniform(-0.05, 0.05, 5)
                rw = polar.decayDensity(p['thetaStar'][ki], p['phiStar'][ki], polar.thetaToParams(target),
                                        np.ones(ki.sum())) / dens0[ki]
                rwT = polar.decayDensity(t['thetaStar'], t['phiStar'], polar.thetaToParams(target),
                                         np.ones(len(t['w']))) / densT0
                val, var = fitTotal(gP[:, ki], p['w'][ki] * rw, resp, reps, free, fixed, gT, t['w'] * rwT)
                full_ = np.zeros(8)
                full_[[polar.THETA.index(q) for q in free]] = val
                vv = np.full(8, np.nan)
                vv[[polar.THETA.index(q) for q in free]] = var
                pulls.append([(full_[a] - target[a]) / np.sqrt(vv[a]) for a in idx])
            pulls = np.array(pulls)
            mu, sd = pulls.mean(axis=0), pulls.std(axis=0, ddof=1)
            from scipy.stats import chi2
            c2 = np.sum(pulls ** 2, axis=0)
            prob = chi2.sf(c2, len(pulls))
            crows.append('%s & %s & %s \\\\' % ('$W^%s$' % '+-'[sgn < 0] if m == METHODS[0] else '', m, ' & '.join(
                '$%+.2f$ / $%.2f$' % (a, b) for a, b in zip(mu, sd))))
            numbers['methPullMaxMean%s%s' % (key, ch)] = '%.2f' % np.max(np.abs(mu))
            numbers['methPullMinWidth%s%s' % (key, ch)] = '%.2f' % sd.min()
            numbers['methPullMaxWidth%s%s' % (key, ch)] = '%.2f' % sd.max()
            numbers['methPullMinProb%s%s' % (key, ch)] = '%.2f' % prob.min()
            allPulls.setdefault(key, []).append(pulls.ravel())
            if m == 'linear moments':
                resid[ch] = residuals(gP, p, resp, reps, free, t0, dens0)
                resid[ch + 'pulls'] = pulls
    numbers['methOddMin'], numbers['methOddMax'] = '%.2f' % min(oddSig), '%.2f' % max(oddSig)
    for key, v in allPulls.items():
        v = np.concatenate(v)
        numbers['methPullAllMean' + key] = '%+.2f' % v.mean()
        numbers['methPullAllMeanErr' + key] = '%.2f' % (v.std(ddof=1) / np.sqrt(len(v)))
        numbers['methPullAllWidth' + key] = '%.2f' % v.std(ddof=1)
        numbers['methPullAllN' + key] = '%d' % len(v)
    with open('methods_table_sigma.tex', 'w') as f:
        f.write('%% Generated by make_methods.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 8 + '}\n\\toprule\n')
        f.write('$W$ & method & %s \\\\\n\\midrule\n' % ' & '.join(NAMES))
        f.write('\n'.join(srows) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('methods_table_closure.tex', 'w') as f:
        f.write('%% Generated by make_methods.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 5 + '}\n\\toprule\n')
        f.write('$W$ & method & %s \\\\\n\\midrule\n' % ' & '.join(NAMES[:5]))
        f.write('\n'.join(crows) + '\n\\bottomrule\n\\end{tabular}\n')
    plotResiduals(resid)
    anNumbers.writeNumbers('numbers_methods.tex', numbers, __file__)


def residuals(gP, p, resp, reps, free, t0, dens0):
    """(fit - target)/sigma against the shift s of rho_00, Re rho_+- (s/2), Re D (s/2), and the template-replica band."""
    out = {}
    shifts = np.linspace(-0.15, 0.25, 9)
    for a, scale in ((0, 1.0), (1, 0.5), (3, 0.5)):
        rows = []
        for s in shifts:
            target = t0.copy()
            target[a] += scale * s
            rw = polar.decayDensity(p['thetaStar'], p['phiStar'], polar.thetaToParams(target),
                                    np.ones(len(p['w']))) / dens0
            gbar, cov = polar.meanAndCov(gP, p['w'] * rw)
            fixed = {q: t0[polar.THETA.index(q)] for q in polar.THETA if q not in free}
            i = free.index(polar.THETA[a])
            val, V = polar.fitTheta(gbar, cov, resp, free, fixed)
            alt = np.array([polar.fitTheta(gbar, cov, r, free, fixed)[0][i] for r in reps])
            sig = np.sqrt(V[i, i])
            rows.append(((val[i] - target[a]) / sig, alt.std(ddof=1) / sig))
        out[a] = (shifts * scale, np.array(rows))
    return out


def plotResiduals(resid):
    fig, axes = plt.subplots(1, 3, figsize=(24, 7))
    for j, (a, lab) in enumerate(((0, r'$\rho_{00}$'), (1, r'$\Re\rho_{+-}$'), (3, r'$\Re D$'))):
        ax = axes[j]
        for ch, color, name in (('plus', 'C0', r'$W^+$'), ('minus', 'C1', r'$W^-$')):
            s, r = resid[ch][a]
            ax.fill_between(s, r[:, 0] - r[:, 1], r[:, 0] + r[:, 1], color=color, alpha=0.25)
            ax.plot(s, r[:, 0], 'o-', color=color, label=name + ' (band: template statistics)')
        ax.axhline(0, color='gray', lw=1)
        ax.set_xlabel('shift of ' + lab + ' from the template')
        ax.set_ylabel('(fit $-$ target) / $\\sigma$, ' + lab)
        if j == 0:
            cmsplot.label(ax)
        ax.legend(loc='upper right', fontsize=13)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'methods_residuals'))
    fig, axes = plt.subplots(1, 5, figsize=(30, 6))
    for a in range(5):
        ax = axes[a]
        for ch, color in (('plus', 'C0'), ('minus', 'C1')):
            ax.hist(resid[ch + 'pulls'][:, a], bins=np.linspace(-4, 4, 21), histtype='step', color=color, lw=2,
                    label=r'$W^%s$' % ('+' if ch == 'plus' else '-'))
        x = np.linspace(-4, 4, 200)
        ax.plot(x, NPSEUDO * 0.4 * np.exp(-x * x / 2) / np.sqrt(2 * np.pi), 'k--', lw=1, label='unit Gaussian')
        ax.set_xlabel('pull, ' + NAMES[a])
        ax.set_ylabel('Pseudo-experiments / 0.4')
        if a == 0:
            cmsplot.label(ax)
        ax.legend(fontsize=12)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'methods_pulls'))


if __name__ == '__main__':
    main()
