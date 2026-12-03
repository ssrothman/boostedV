"""The decay angles and the hadronic-W estimators at each simulation stage: (1) the true decay-angle distributions against
the spin-1 form with l <= 2, and the l = 3, 4 moments, which a spin-1 decay cannot have; (2) each energy-flow estimator
against its true harmonic for the two decay partons, after the parton shower (no hadronisation), after hadronisation
(full generator level) and at detector level, in three bins of the true W pT; (3) the one-dimensional distributions of
the estimators at the four stages, under the FSR scale variations, and reweighted to a longitudinal and a transverse W;
(4) the effect of a requirement on the estimator P2 hat.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/.claude/skills/cms-plotting:<this directory>).
Inputs: vpolcommon.RECORDS/{TTsemi_ext1,TTsemi,TTsemi_stageFSR}_{jets,variants,tt}.npz (generator level; parton level =
the estimators of the two decay quarks, truth_all_*, of TTsemi_ext1), the detector-level pilot records
make_fullsim.RECO/TAG/TTtoLNu2Q/nano_*.npz. W jets: matched to the hadronic W, b quark outside (vpolcommon.bosonJets;
detector level: matched, dRb > 0.8), true pT bins of PT_BINS, |eta_W| < 2.4. Truth angles: the fermion in the laboratory
helicity frame.
Outputs: <figures>/stages_truth_angles, stages_scatter_<est>, stages_dist_<est>, stages_fsr_<est>, stages_pol_<est>
(.pdf/.png), numbers_stages.tex.
"""
import glob
import os

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm
from scipy.special import lpmv

import anNumbers
import anPaths
import cmsplot
import make_fullsim as fs
import ttcommon as tc
import vpolcommon as vc
from bvana import polar, spin

PT_BINS = [(200, 250), (250, 320), (320, 450)]
# (column suffix, estimator label, harmonic key, harmonic label, axis range)
EST = [('P2', r'$\hat P_2$', 'P2', r'$P_2(\cos\theta)$', (-0.55, 1.0)),
       ('cos2phi', r'$g_{\cos2\phi}$', 'cos2', r'$\cos2\phi$', (-1.0, 1.0)),
       ('sDcos', r'$g_{sc\cos\phi}$', 'scc', r'$\sin\theta\cos\theta\cos\phi$', (-0.5, 0.5)),
       ('D_cos', r'$g_{c\cos\phi}$', 'cc', r'$\cos\theta\cos\phi$', (-1.0, 1.0))]
STAGES = ['two partons', 'shower, no hadronisation', 'hadron level', 'detector level']
FSR = {r'FSR $\mu_R\times2$': 1, r'FSR $\mu_R\times\frac{1}{2}$': 0}     # PSWeight columns (fsr.murfac=2.0, 0.5)


def harmonics(c, phi):
    s = np.sqrt(np.clip(1 - c * c, 0, 1))
    return {'P2': (3 * c * c - 1) / 2, 'cos2': np.cos(2 * phi), 'scc': s * c * np.cos(phi), 'cc': c * np.cos(phi)}


def genJets(sample, prefix='jet_all_'):
    d = vc.loadSample(sample)
    k = vc.bosonJets('TTsemi', d) & (np.abs(d['V_eta']) < 2.4) & (d['V_pt'] >= PT_BINS[0][0]) & \
        (d['V_pt'] < PT_BINS[-1][1])
    out = {e: d[prefix + e][k] for e, *_ in EST}
    out.update(pt=d['V_pt'][k], c=d['cosTheta'][k], phi=d['phiStar'][k], w=d['w'][k], PSWeight=d['PSWeight'][k],
               V_id=d['V_id'][k])
    return out


def recoJets():
    parts = [dict(np.load(f)) for f in sorted(glob.glob(os.path.join(fs.RECO, fs.TAG, 'TTtoLNu2Q', 'nano_*.npz')))]
    d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0] if k != 'fileSumw'}
    k = d['matched'] & (d['dRb'] > 0.8) & (np.abs(d['V_eta']) < 2.4) & (d['V_pt'] >= PT_BINS[0][0]) & \
        (d['V_pt'] < PT_BINS[-1][1])
    out = {e: d['jet_all_' + e][k] for e, *_ in EST}
    out.update(pt=d['V_pt'][k], c=np.cos(d['thetaStar'][k]), phi=d['phiStar'][k], w=d['genWeight'][k])
    return out


def predictedMarginals(r, cEdges, pEdges, n=400):
    """Unit-area cos(theta) and phi histograms of the decay density of the parameters r (spin.extract order)."""
    c = np.linspace(-1, 1, n + 1)[:-1] + 1 / n
    p = np.linspace(-np.pi, np.pi, n + 1)[:-1] + np.pi / n
    C, P = np.meshgrid(c, p, indexing='ij')
    W = polar.decayDensity(np.arccos(C).ravel(), P.ravel(), r, np.ones(C.size)).reshape(C.shape)
    hc = np.histogram(c, cEdges, weights=W.sum(axis=1))[0]
    hp = np.histogram(p, pEdges, weights=W.sum(axis=0))[0]
    return hc / hc.sum(), hp / hp.sum()


def higherMoments(c, phi, w):
    """chi2 of the 16 moments <P_l^m(c) (cos m phi, sin m phi)>, l = 3, 4, against zero, with their covariance."""
    f = []
    for l in (3, 4):
        for m in range(l + 1):
            P = lpmv(m, l, c)
            f.append(P * np.cos(m * phi))
            if m:
                f.append(P * np.sin(m * phi))
    f = np.array(f)
    mean, cov = polar.meanAndCov(f, w)
    return float(mean @ np.linalg.solve(cov, mean)), len(mean)


def unitHist(x, w, edges):
    v = np.histogram(x, edges, weights=w)[0]
    var = np.histogram(x, edges, weights=w * w)[0]
    import hist
    return cmsplot.transform(cmsplot.weighted(v, var, hist.axis.Regular(len(edges) - 1, edges[0], edges[-1])),
                             area=True)


def truthAngles(numbers):
    t = tc.loadTT('TTsemi_ext1')
    cE, pE = np.linspace(-1, 1, 21), np.linspace(-np.pi, np.pi, 21)
    fig, axes = plt.subplots(2, 4, figsize=(24, 9), sharex='col', gridspec_kw={'height_ratios': [3, 1], 'hspace': 0.05})
    for j, (sgn, ch) in enumerate(((1, 'plus'), (-1, 'minus'))):
        k = (np.sign(t['Wh_id']) == sgn) & (t['Wh_pt'] >= 200) & (t['Wh_pt'] < 450) & (np.abs(t['Wh_eta']) < 2.4)
        c, phi, w = t['Wh_cosTheta'][k], t['Wh_phiStar'][k], t['w'][k]
        r = spin.extract(np.arccos(c), phi, 1.0, w)[0]
        pc, pp = predictedMarginals(r, cE, pE)
        for i, (x, edges, pred, xl) in enumerate(((c, cE, pc, r'$\cos\theta$'), (phi, pE, pp, r'$\phi$ [rad]'))):
            ax, rax = axes[0, 2 * j + i], axes[1, 2 * j + i]
            h = unitHist(x, w, edges)
            ax.errorbar((edges[1:] + edges[:-1]) / 2, h.values(), yerr=np.sqrt(h.variances()), fmt='o', color='k',
                        label='simulated $W^%s$' % '+-'[sgn < 0])
            ax.stairs(pred, edges, color='C0', label=r'spin-1 density, $l\leq2$ moments')
            chi2 = float(np.sum((h.values() - pred) ** 2 / h.variances()))
            numbers['stTruthChi%s%s' % ('Cos' if i == 0 else 'Phi', ch)] = '%.0f' % chi2
            ax.set_ylabel('Fraction / bin')
            ax.set_ylim(0, 1.5 * h.values().max())
            cmsplot.label(ax)
            cmsplot.legend(ax, title=r'$\chi^2$ = %.0f / %d' % (chi2, len(pred) - 1))
            rax.errorbar((edges[1:] + edges[:-1]) / 2, h.values() / pred, yerr=np.sqrt(h.variances()) / pred, fmt='o',
                         color='k')
            rax.axhline(1, color='gray', lw=1)
            rax.set_ylim(0.9, 1.1)
            rax.set_xlabel(xl)
            rax.set_ylabel('Sim. / density')
        chi2, ndf = higherMoments(c, phi, w)
        numbers['stHigherChi' + ch] = '%.0f' % chi2
        numbers['stHigherNdf' + ch] = '%d' % ndf
        numbers['stTruthN' + ch] = '%d' % k.sum()
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'stages_truth_angles'))


def scatter(stages, numbers):
    for est, lab, hk, hl, rng in EST:
        fig, axes = plt.subplots(len(PT_BINS), len(STAGES), figsize=(6 * len(STAGES), 5.5 * len(PT_BINS)),
                                 sharex=True, sharey=True)
        fig.subplots_adjust(wspace=0.08, hspace=0.08, right=0.88)
        edges = np.linspace(rng[0], rng[1], 41)
        for i, (lo, hi) in enumerate(PT_BINS):
            for j, name in enumerate(STAGES):
                d = stages[name]
                k = (d['pt'] >= lo) & (d['pt'] < hi) & np.isfinite(d[est])
                h = harmonics(d['c'][k], d['phi'][k])[hk]
                ax = axes[i, j]
                H, _, _, im = ax.hist2d(h, d[est][k], bins=[edges, edges], density=True, cmap='viridis',
                                        norm=LogNorm(vmin=1e-2, vmax=1e2))
                prof = [np.mean(d[est][k][(h >= a) & (h < b)]) if np.sum((h >= a) & (h < b)) > 20 else np.nan
                        for a, b in zip(edges[:-1:4], edges[4::4])]
                ax.plot((edges[:-1:4] + edges[4::4]) / 2, prof, 'o', color='w', mec='k', ms=6, label='mean')
                ax.plot(rng, rng, '--', color='r', lw=1.5, label='$y=x$')
                r = np.corrcoef(h, d[est][k])[0, 1]
                ax.text(0.03, 0.97, '%s\n$%d<p_T^W<%d$ GeV\n$r=%.2f$' % (name, lo, hi, r), transform=ax.transAxes,
                        va='top', fontsize=13, bbox=dict(facecolor='w', alpha=0.85, edgecolor='none'))
                numbers['stCorr%s%s%s' % (est.replace('_', '').replace('2', 'Two'), ''.join(
                    w.capitalize() for w in name.replace(',', '').split()), 'ABC'[i])] = '%.2f' % r
                if i == len(PT_BINS) - 1:
                    ax.set_xlabel('true ' + hl)
                if j == 0:
                    ax.set_ylabel(lab)
        fig.colorbar(im, cax=fig.add_axes([0.9, 0.3, 0.015, 0.4]), label='Probability density')
        axes[-1, -1].legend(loc='lower right', fontsize=12)
        cmsplot.figureLabel(fig, axes[0])
        cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'stages_scatter_' + est))


def distributions(stages, ext, numbers):
    for est, lab, hk, hl, rng in EST:
        edges = np.linspace(rng[0], rng[1], 41)
        cen = (edges[1:] + edges[:-1]) / 2
        # (a) the four stages, ratio to hadron level
        fig, ax, rax = cmsplot.figure(figsize=(10, 9))
        ref = None
        hs = {}
        for name in STAGES:
            d = stages[name]
            k = np.isfinite(d[est])
            hs[name] = unitHist(d[est][k], d['w'][k], edges)
        ref = hs['hadron level']
        for i, name in enumerate(STAGES):
            h = hs[name]
            ax.errorbar(cen, h.values(), yerr=np.sqrt(h.variances()), fmt='o' if i else 's', ms=4, label=name)
            if name != 'hadron level':
                rr, ee = cmsplot.ratio(h, ref)
                rax.errorbar(cen, rr, yerr=ee, fmt='o', ms=3, color='C%d' % i)
        ax.set_ylabel('Fraction / bin')
        cmsplot.label(ax)
        cmsplot.legend(ax)
        rax.axhline(1, color='gray', lw=1)
        rax.set_ylim(0, 2)
        rax.set_xlabel(lab)
        rax.set_ylabel('Ratio to hadron')
        cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'stages_dist_' + est))
        # (b) FSR scale variations at hadron level (event weights), ratio to nominal
        k = np.isfinite(ext[est])
        fig, ax, rax = cmsplot.figure(figsize=(10, 9))
        nom = unitHist(ext[est][k], ext['w'][k], edges)
        ax.errorbar(cen, nom.values(), yerr=np.sqrt(nom.variances()), fmt='o', color='k', ms=4, label='nominal')
        for i, (name, col) in enumerate(FSR.items()):
            h = unitHist(ext[est][k], ext['w'][k] * ext['PSWeight'][k, col], edges)
            ax.stairs(h.values(), edges, color='C%d' % i, lw=2, label=name)
            # the variation and the nominal share all events: only the weight change is uncertain, so the ratio is
            # shown without errors and the size of its statistical fluctuation is read from the nominal's errors
            rax.stairs(h.values() / nom.values(), edges, color='C%d' % i, lw=2)
        ax.set_ylabel('Fraction / bin')
        cmsplot.label(ax)
        cmsplot.legend(ax)
        rax.axhline(1, color='gray', lw=1)
        rax.set_ylim(0.9, 1.1)
        rax.set_xlabel(lab + ' (hadron level)')
        rax.set_ylabel('Var. / nominal')
        cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'stages_fsr_' + est))
        # (c) reweighted to a purely longitudinal W (all other parameters 0) and a transverse one (rho_00 = 0 with the
        # production Delta, all other parameters 0); reference: the production rho of the charge
        out = {}
        fig, ax, rax = cmsplot.figure(figsize=(10, 9))
        for sgn in (1, -1):
            ks = k & (np.sign(ext['V_id']) == sgn)
            th, ph = np.arccos(ext['c'][ks]), ext['phi'][ks]
            r0 = tc.productionRho('TTsemi_ext1', sgn)
            t0 = polar.paramsToTheta(r0)
            wGen = polar.decayDensity(th, ph, r0, np.ones(ks.sum()))
            for name, rho00 in (('longitudinal', 1.0), ('transverse', 0.0)):
                tt = np.zeros(8)
                tt[0] = rho00
                if rho00 == 0:
                    tt[5] = t0[5]
                rw = polar.decayDensity(th, ph, polar.thetaToParams(tt), np.ones(ks.sum())) / wGen
                out.setdefault(name, []).append((ext[est][ks], ext['w'][ks] * rw))
        hs = {}
        for i, name in enumerate(('longitudinal', 'transverse')):
            x = np.concatenate([a for a, _ in out[name]])
            w = np.concatenate([b for _, b in out[name]])
            hs[name] = unitHist(x, w, edges)
            ax.errorbar(cen, hs[name].values(), yerr=np.sqrt(hs[name].variances()), fmt='o', ms=4, color='C%d' % i,
                        label='reweighted to a %s $W$' % name)
            numbers['stMean%s%s' % (est.replace('_', '').replace('2', 'Two'), name.capitalize())] = \
                '%.3f' % np.average(x, weights=w)
        rr, ee = cmsplot.ratio(hs['longitudinal'], hs['transverse'])
        rax.errorbar(cen, rr, yerr=ee, fmt='o', ms=3, color='k')
        ax.set_ylabel('Fraction / bin')
        cmsplot.label(ax)
        cmsplot.legend(ax)
        rax.axhline(1, color='gray', lw=1)
        rax.set_ylim(*cmsplot.ratioLimits([(rr, ee)]))
        rax.set_xlabel(lab + ' (hadron level)')
        rax.set_ylabel('Long. / transv.')
        cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'stages_pol_' + est))


def p2Cut(ext, numbers):
    """Correlation of P2 hat with the true P2 above and below -0.4, and the projected sigma(rho_00) with and without the
    requirement (response from half of the events, covariance from the other half; all seven energy-flow estimators)."""
    d = tc.loadJets('TTsemi_ext1')
    est = np.array([d['jet_all_' + e] for e in ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')])
    ok = np.all(np.isfinite(est), axis=0)
    h = harmonics(d['cosTheta'], d['phiStar'])['P2']
    cut = est[0] > -0.4
    numbers['stPTwoCutFrac'] = '%.0f' % (100 * np.mean(cut[ok]))
    numbers['stPTwoCorrAbove'] = '%.2f' % np.corrcoef(h[ok & cut], est[0][ok & cut])[0, 1]
    numbers['stPTwoCorrBelow'] = '%.2f' % np.corrcoef(h[ok & ~cut], est[0][ok & ~cut])[0, 1]
    numbers['stPTwoCorrAll'] = '%.2f' % np.corrcoef(h[ok], est[0][ok])[0, 1]
    for name, sel in (('All', ok), ('Cut', ok & cut)):
        sig = []
        for sgn in (1, -1):
            k = sel & (np.sign(d['V_id']) == sgn)
            th, ph, w = d['thetaStar'][k], d['phiStar'][k], d['w'][k]
            r0 = tc.productionRho('TTsemi_ext1', sgn)
            A = d['event'][k] % 2 == 0
            g = est[:, k]
            resp = polar.responseMatrix(g[:, A], th[A], ph[A], np.ones(A.sum()), r0, w[A])
            gB, wB = g[:, ~A], w[~A]
            dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
            cov = (dg * wB) @ dg.T / wB.sum() / w.sum()
            sig.append(np.sqrt(polar.projectedCov(resp, polar.paramsToTheta(r0), cov, polar.EVEN)[0, 0]))
        numbers['stPTwoSig' + name] = '%.4f' % np.mean(sig)


def main():
    cmsplot.style()
    numbers = {}
    truthAngles(numbers)
    ext = genJets('TTsemi_ext1')
    parton = genJets('TTsemi_ext1', 'truth_all_')
    stages = {'two partons': parton, 'shower, no hadronisation': genJets('TTsemi_stageFSR'),
              'hadron level': ext, 'detector level': recoJets()}
    for name, d in stages.items():
        numbers['stNJets' + ''.join(w.capitalize() for w in name.replace(',', '').split())] = '%d' % len(d['pt'])
    scatter(stages, numbers)
    distributions(stages, ext, numbers)
    p2Cut(ext, numbers)
    anNumbers.writeNumbers('numbers_stages.tex', numbers, __file__)


if __name__ == '__main__':
    main()
