"""The decay angles and the hadronic-W estimators at each simulation stage: (1) the true decay-angle distributions against
the spin-1 form with l <= 2, and the l = 3, 4 moments, which a spin-1 decay cannot have; (2) each energy-flow estimator
against its true harmonic for the two decay partons, after the parton shower (no hadronisation), after hadronisation
(full generator level) and at detector level, in three bins of the true W pT; (3) the one-dimensional distributions of
the estimators at the four stages, under the FSR scale variations, and reweighted to a longitudinal and a transverse W;
(4) the effect of a requirement on the estimator P2 hat; (5) why hadronisation raises the correlation of P2 hat
(hadronisationTest).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/.claude/skills/cms-plotting:<this directory>).
Inputs: vpolcommon.RECORDS/TTsemi_tmpl{0..9}_r4[_stageFSR, _stageHad]_{jets,tt}.npz (generator level: the 4M-event
nominal (hadron level, with ISR and MPI), and the same LHE events showered with final-state radiation only, without and
with hadronisation (stageFSR, stageHad); parton level = the estimators of the two decay quarks of the hard process
of the nominal W jets about the true W direction), TTsemi_ext1 (the P2-requirement study), the detector-level pilot records
make_fullsim.RECO/TAG/TTtoLNu2Q/nano_*.npz. W jets: matched to the hadronic W, b quark outside (vpolcommon.bosonJets;
detector level: matched, dRb > 0.8), true pT bins of PT_BINS, |eta_W| < 2.4. Truth angles: the fermion in the laboratory
helicity frame.
Outputs: stages_table_corr.tex (the correlation of each energy- and charge-flow estimator with its harmonic at each
stage), <figures>/stages_truth_angles, stages_scatter_<est>, stages_dist_<est>, stages_fsr_<est>, stages_pol_<est>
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
STAGES = ['two partons', 'shower, no hadronisation', 'shower and hadronisation', 'hadron level', 'detector level']
FSR = {r'FSR $\mu_R\times2$': 1, r'FSR $\mu_R\times\frac{1}{2}$': 0}     # PSWeight columns (fsr.murfac=2.0, 0.5)


def harmonics(c, phi):
    s = np.sqrt(np.clip(1 - c * c, 0, 1))
    return {'P2': (3 * c * c - 1) / 2, 'cos2': np.cos(2 * phi), 'scc': s * c * np.cos(phi), 'cc': c * np.cos(phi)}


CHARGE = (('k0.5_Qz', r'$Q_z$', 'c', r'$\cos\theta$ ($\Delta$)'),
          ('k0.5_Qdip_cos', r'$Q_{\mathrm{dip}}$', 'sc', r'$\sin\theta\cos\phi$ ($\Re S$)'))
NOMINAL = ['TTsemi_tmpl%d_r4' % k for k in range(10)]


def genJets(sample, prefix='jet_all_'):
    """W jets of one sample, or pooled over the 4M-event set when `sample` is a variation tag of NOMINAL ('' for the
    nominal, 'stageLO', ...), each sample's yield divided by the number of samples."""
    names = [sample] if sample.startswith('TTsemi') else [n + ('_' + sample if sample else '') for n in NOMINAL]
    parts = []
    for n in names:
        d = vc.loadSample(n)
        if d is None:
            return None
        k = vc.bosonJets('TTsemi', d) & (np.abs(d['V_eta']) < 2.4) & (d['V_pt'] >= PT_BINS[0][0]) & \
            (d['V_pt'] < PT_BINS[-1][1])
        out = {e: d[prefix + e][k] for e, *_ in EST}
        out.update({e: d[prefix + e][k] for e, *_ in CHARGE})
        out.update(pt=d['V_pt'][k], c=d['cosTheta'][k], phi=d['phiStar'][k], w=d['w'][k] / len(names),
                   PSWeight=d['PSWeight'][k], V_id=d['V_id'][k])
        parts.append(out)
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def quarkCharge(pdg):
    return np.where(np.abs(pdg) % 2 == 0, 2.0 / 3.0, -1.0 / 3.0) * np.sign(pdg)


def partonJets(sample=''):
    """The W jets of genJets(sample) with the estimators computed from the two decay quarks of the hard process about
    the true W direction (both quarks always count, contained or not; charges from the quark flavours, kappa 0.5)."""
    out = genJets(sample)
    names = [n + ('_' + sample if sample else '') for n in NOMINAL]
    cols = []
    for n in names:
        d = vc.loadSample(n)
        k = vc.bosonJets('TTsemi', d) & (np.abs(d['V_eta']) < 2.4) & (d['V_pt'] >= PT_BINS[0][0]) & \
            (d['V_pt'] < PT_BINS[-1][1])
        cols.append({c: d[c][k] for c in d if c.startswith('V_')})
    v = {c: np.concatenate([x[c] for x in cols]) for c in cols[0]}
    nJ = len(v['V_pt'])
    q1 = quarkCharge(v['V_d1Id'])
    q = np.stack([q1, np.sign(v['V_id']) - q1], axis=1).ravel()
    pt = np.stack([v['V_d1Pt'], v['V_d2Pt']], axis=1).ravel()
    eta = np.stack([v['V_d1Eta'], v['V_d2Eta']], axis=1).ravel()
    phi = np.stack([v['V_d1Phi'], v['V_d2Phi']], axis=1).ravel()
    m = np.stack([v['V_d1Mass'], v['V_d2Mass']], axis=1).ravel()
    px, py, pz = pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)
    e = np.sqrt(px ** 2 + py ** 2 + pz ** 2 + m ** 2)
    ax = [np.repeat(v[c], 2) for c in ('V_pt', 'V_eta', 'V_phi')]
    th, ph = polar.labCoordinates(*ax, px, py, pz)
    off = np.arange(0, 2 * nJ + 1, 2)
    g = polar.jetEstimators(e, th, ph, q, kappa=0.5, offsets=off)
    for est, *_ in EST:
        out[est] = g[est]
    for est, *_ in CHARGE:
        out[est] = g[est.replace('k0.5_', '')]
    return out


def hadronisationTest(numbers):
    """Why hadronisation raises the correlation of P2 hat: the FSR-only and the FSR + hadronisation showers of the same
    LHE events (stageFSR, stageHad), the W jets selected at both stages, correlation with the hard-process P2(cos theta)
    for W decays contained at both stages and the others, and how often the jet mass crosses 60 GeV between the stages."""
    sums = {key: [] for key in ('P', 'f', 'h', 'cont', 'mf', 'mh', 'ptf', 'pth')}
    for smp in NOMINAL:
        D = {}
        for st in ('FSR', 'Had'):
            d = tc.loadHP('%s_stage%s' % (smp, st), selection=None)
            k = d['matched'] & (d['dRb'] > 0.8) & (d['hp_Wh_pt'] >= PT_BINS[0][0]) & \
                (d['hp_Wh_pt'] < PT_BINS[-1][1]) & (np.abs(d['hp_Wh_eta']) < 2.4)
            D[st] = {key: d[key][k] for key in ('lheRow', 'thetaStar', 'jet_all_P2', 'contained', 'jet_mass', 'jet_pt')}
        a, b = D['FSR'], D['Had']
        m = tc.lheMap('%s_stageHad' % smp, '%s_stageFSR' % smp)
        if m is not None:
            b['lheRow'] = m[b['lheRow']]
        _, ia, ib = np.intersect1d(a['lheRow'], b['lheRow'], return_indices=True)
        c = np.cos(a['thetaStar'][ia])
        sums['P'].append((3 * c * c - 1) / 2)
        sums['f'].append(a['jet_all_P2'][ia])
        sums['h'].append(b['jet_all_P2'][ib])
        sums['cont'].append(a['contained'][ia] & b['contained'][ib])
        sums['mf'].append(a['jet_mass'][ia])
        sums['mh'].append(b['jet_mass'][ib])
        sums['ptf'].append(a['jet_pt'][ia])
        sums['pth'].append(b['jet_pt'][ib])
    x = {key: np.concatenate(v) for key, v in sums.items()}
    corr = lambda e, m: np.corrcoef(x[e][m], x['P'][m])[0, 1]
    for lab, m in (('Cont', x['cont']), ('Uncont', ~x['cont'])):
        numbers['stHad%sCorrFSR' % lab] = '%.2f' % corr('f', m)
        numbers['stHad%sCorrHad' % lab] = '%.2f' % corr('h', m)
    numbers['stHadContFrac'] = '%.0f' % (100 * x['cont'].mean())
    low = x['mf'] < 60
    numbers['stHadMassUp'] = '%.0f' % (100 * np.mean(x['mh'][low] >= 60))
    numbers['stHadMassDown'] = '%.0f' % (100 * np.mean(x['mh'][~low] < 60))
    numbers['stHadPtRatio'] = '%.3f' % np.median(x['pth'] / x['ptf'])
    numbers['stHadUncontAsym'] = '%.0f' % (100 * np.mean(x['P'][~x['cont']] > 0.5))


def corrTable(stages, numbers):
    """Correlation of each estimator with its harmonic at each stage, all W pT of PT_BINS: the energy-flow estimators
    (both charges), the charge-flow ones per W charge."""
    rows = []
    for est, lab, hk, hl, _ in EST:
        cells = []
        for name in STAGES:
            d = stages[name]
            k = np.isfinite(d[est])
            r = np.corrcoef(harmonics(d['c'][k], d['phi'][k])[hk], d[est][k])[0, 1]
            cells.append('%.3f' % r)
        rows.append('%s & %s & %s \\\\' % (lab, hl, ' & '.join(cells)))
    for est, lab, hk, hl in CHARGE:
        for sgn, ch in ((1, '+'), (-1, '-')):
            cells = []
            for name in STAGES:
                d = stages[name]
                k = np.isfinite(d[est]) & (np.sign(d['V_id']) == sgn) if 'V_id' in d else np.isfinite(d[est])
                s_ = np.sqrt(np.clip(1 - d['c'][k] ** 2, 0, 1))
                h = d['c'][k] if hk == 'c' else s_ * np.cos(d['phi'][k])
                r = np.corrcoef(h, d[est][k])[0, 1] if 'V_id' in d else np.nan
                cells.append('%.3f' % r if np.isfinite(r) else '--')
                key = 'stCorrQ%s%s%s' % ('z' if hk == 'c' else 'dip', ''.join(
                    w.capitalize() for w in name.replace(',', '').split()), 'plus' if sgn > 0 else 'minus')
                numbers[key] = cells[-1]
            rows.append('%s, $W^%s$ & %s & %s \\\\' % (lab, ch, hl, ' & '.join(cells)))
    with open('stages_table_corr.tex', 'w') as f:
        f.write('%% Generated by make_stages.py; do not edit.\n\\begin{tabular}{ll' + 'c' * len(STAGES) + '}\n'
                '\\toprule\n')
        f.write('estimator & harmonic & %s \\\\\n\\midrule\n' % ' & '.join(STAGES))
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')


def recoJets():
    parts = [dict(np.load(f)) for f in sorted(glob.glob(os.path.join(fs.RECO, fs.TAG, 'TTtoLNu2Q', 'nano_*.npz')))]
    d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0] if k != 'fileSumw'}
    k = d['matched'] & (d['dRb'] > 0.8) & (np.abs(d['V_eta']) < 2.4) & (d['V_pt'] >= PT_BINS[0][0]) & \
        (d['V_pt'] < PT_BINS[-1][1])
    out = {e: d['jet_all_' + e][k] for e, *_ in EST}
    out.update({e: d['jet_all_' + e][k] for e, *_ in CHARGE})
    out.update(pt=d['V_pt'][k], c=np.cos(d['thetaStar'][k]), phi=d['phiStar'][k], w=d['genWeight'][k],
               V_id=d['V_id'][k])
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


def higherMoments(c, phi, w, pulls=False):
    """chi2 of the 16 moments <P_l^m(c) (cos m phi, sin m phi)>, l = 3, 4, against zero, with their covariance (and the
    largest single-moment pull if pulls)."""
    f = []
    for l in (3, 4):
        for m in range(l + 1):
            P = lpmv(m, l, c)
            f.append(P * np.cos(m * phi))
            if m:
                f.append(P * np.sin(m * phi))
    f = np.array(f)
    mean, cov = polar.meanAndCov(f, w)
    chi2 = float(mean @ np.linalg.solve(cov, mean))
    if pulls:
        return chi2, len(mean), float(np.max(np.abs(mean / np.sqrt(np.diag(cov)))))
    return chi2, len(mean)


def unitHist(x, w, edges):
    v = np.histogram(x, edges, weights=w)[0]
    var = np.histogram(x, edges, weights=w * w)[0]
    import hist
    return cmsplot.transform(cmsplot.weighted(v, var, hist.axis.Regular(len(edges) - 1, edges[0], edges[-1])),
                             area=True)


def hardAngles(samples):
    """Hard-process (LHE) laboratory helicity angles of the hadronic W of the samples pooled: cos theta, phi, W pT, eta,
    charge sign, weight (each sample its cross section over its events, divided by the number of samples)."""
    import lheTruth as L
    parts = []
    for smp in samples:
        t = tc.loadLHE(smp)
        W, f = L.p4(t, 'Wh'), L.p4(t, 'Wh_f')
        th, ph = spin.helicityAnglesP4(W, f)
        pt = np.hypot(W[1], W[2])
        m = vc.meta(smp)
        parts.append((np.cos(th), ph, pt, np.arcsinh(W[3] / pt), np.sign(t['Wh_id']),
                      np.full(len(pt), m['sigma_pb'] * 1e3 * vc.LUMI / m['nEvents'] / len(samples))))
    return [np.concatenate(x) for x in zip(*parts)]


def truthAngles(numbers):
    """The decay distribution of the template set (hard process): its cos theta and phi against the spin-1 density
    with the same moments, and the l = 3, 4 moments against zero."""
    from scipy.stats import chi2 as chi2dist
    cA, pA, ptA, etaA, sA, wA = hardAngles(NOMINAL)
    tot = []
    cE, pE = np.linspace(-1, 1, 21), np.linspace(-np.pi, np.pi, 21)
    fig, axes = plt.subplots(4, 2, figsize=(16, 20), sharex='col',
                             gridspec_kw={'height_ratios': [3, 1, 3, 1], 'hspace': 0.08, 'wspace': 0.3})
    for j, (sgn, ch) in enumerate(((1, 'plus'), (-1, 'minus'))):
        k = (sA == sgn) & (ptA >= 200) & (ptA < 450) & (np.abs(etaA) < 2.4)
        c, phi, w = cA[k], pA[k], wA[k]
        r = spin.extract(np.arccos(c), phi, 1.0, w)[0]
        pc, pp = predictedMarginals(r, cE, pE)
        for i, (x, edges, pred, xl) in enumerate(((c, cE, pc, r'$\cos\theta$'), (phi, pE, pp, r'$\phi$ [rad]'))):
            ax, rax = axes[2 * j, i], axes[2 * j + 1, i]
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
            if j == 1:                     # shared x per column: only the bottom ratio pad is labelled
                rax.set_xlabel(xl)
            rax.set_ylabel('Sim. / density')
        chi2, ndf, pmax = higherMoments(c, phi, w, pulls=True)
        tot.append((chi2, ndf))
        numbers['stHigherMaxPull' + ch] = '%.1f' % pmax
        numbers['stHigherChi' + ch] = '%.0f' % chi2
        numbers['stHigherNdf' + ch] = '%d' % ndf
        numbers['stHigherProb' + ch] = '%.2f' % chi2dist.sf(chi2, ndf)
        numbers['stTruthN' + ch] = '%d' % k.sum()
    c2, nd = map(sum, zip(*tot))
    numbers['stHigherProbComb'] = '%.2f' % chi2dist.sf(c2, nd)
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
                ax.plot((edges[:-1:4] + edges[4::4]) / 2, prof, 'o', color='#e42536', mec='k', mew=1.5, ms=13, label='mean')
                ax.plot(rng, rng, '--', color='r', lw=1.5, label='$y=x$')
                r = np.corrcoef(h, d[est][k])[0, 1]
                # lower right: the lowest-density corner, clear of the mean points
                ax.text(0.97, 0.03, '%s\n$%d<p_T^W<%d$ GeV\n$r=%.2f$' % (name, lo, hi, r), transform=ax.transAxes,
                        va='bottom', ha='right', fontsize=22, bbox=dict(facecolor='w', alpha=0.85, edgecolor='none'))
                numbers['stCorr%s%s%s' % (est.replace('_', '').replace('2', 'Two'), ''.join(
                    w.capitalize() for w in name.replace(',', '').split()), 'ABC'[i])] = '%.2f' % r
                if i == len(PT_BINS) - 1:
                    ax.set_xlabel('true ' + hl)
                if j == 0:
                    ax.set_ylabel(lab)
        fig.colorbar(im, cax=fig.add_axes([0.9, 0.3, 0.015, 0.4]), label='Probability density')
        axes[0, 0].legend(loc='upper left', fontsize=20)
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
    ext = genJets('')
    # parton level from the quarks themselves: a stageLO jet holds one quark when the W is not contained
    stages = {'two partons': partonJets(), 'shower, no hadronisation': genJets('stageFSR'),
              'shower and hadronisation': genJets('stageHad'), 'hadron level': ext, 'detector level': recoJets()}
    for name, d in stages.items():
        numbers['stNJets' + ''.join(w.capitalize() for w in name.replace(',', '').split())] = '%d' % len(d['pt'])
    corrTable(stages, numbers)
    scatter(stages, numbers)
    distributions(stages, ext, numbers)
    p2Cut(ext, numbers)
    hadronisationTest(numbers)
    anNumbers.writeNumbers('numbers_stages.tex', numbers, __file__)


if __name__ == '__main__':
    main()
