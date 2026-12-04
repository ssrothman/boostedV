"""Polarized samples and the validation of the decay-angle reweighting (Sections "Polarized samples" and "Measurement
method"), tt l+jets at generator level, truth = the hard-process (LHE) decay angles.

Samples: the unpolarized decay-chain sample TTsemi_chain (hadronic-W pT > 180 GeV from its quarks); its events weighted by
|M_T|^2/|M|^2 and |M_0|^2/|M|^2 (gen/me_weights.py: exactly transverse and longitudinal hadronic W in MadGraph's frame,
the partonic = tt rest frame, 'frame F', with the production of a polarized W); the directly generated polarized samples
TTsemi_WT and TTsemi_W0 (same process and cut, MadGraph's {T}, {0}).
1. Purity: the eight parameters in frame F of the directly generated and the ME-weighted samples, per charge, against
   the definition (longitudinal: rho_00 = 1, all others 0; transverse: rho_00 = 0 and rho_{+0} = rho_{0-} = 0, i.e.
   rho_00 = Re D = Im D = Re S = Im S = 0, while Delta and rho_{+-} are free); rho_00 in bins of the W pT.
2. Reweighting on the same events: the chain reweighted with decay-angle weights (uniform: the ratio of the decay
   densities of the polarized and the unpolarized frame-F matrices; local, longitudinal only: rho^F_00(Phi) W_00 / W_top,
   the narrow-width ratio for the W of an unpolarized top with the measured helicity fractions F) compared with the exact
   ME weights, in
   decay angles (frame F, lab, top frame, leptonic W), production variables and the jet estimators of the W jets:
   differences of unit-area histograms with Poisson-bootstrap errors of the events (both weightings of the same
   replica), chi^2 / ndf.
3. Extraction bias: the ME-weighted samples fitted as pseudo-data (lab helicity frame, all eight parameters, the seven
   energy-flow and five charge-flow (kappa = 0.5) estimators of W jets with 200 <= pT < 450 GeV, |eta| < 2.4) with the
   response of the unpolarized chain, inclusive, in four W pT bins and in three |eta| bins; bias against the sample's own hard-process truth, in units of the statistical uncertainty of the measurement per
   100 fb^-1 (not of the simulation: pseudo-data and templates share events, so their noise largely cancels; the MC
   uncertainty of the bias is from a Poisson bootstrap of the events).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<repo>/.claude/skills/cms-plotting:
<this directory>). Inputs: vpolcommon.RECORDS/TTsemi_chain_{jets,variants,tt,lhe,me}.npz, TTsemi_{W0,WT}_lhe.npz.
Outputs: polsim_table_purity.tex, polsim_table_dist.tex, polsim_table_fit.tex, numbers_polsim.tex,
<figures>/polsim_<var>.pdf/png.
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import lheTruth as L
import make_estimators as me
import ttcommon as tc
import vpolcommon as vc
from bvana import polar, spin

CHAIN = 'TTsemi_chain'
DIRECT = {'L': 'TTsemi_W0', 'T': 'TTsemi_WT'}
NAMES = ['$\\rho_{00}$', '$\\Re\\rho_{+-}$', '$\\Im\\rho_{+-}$', '$\\Re D$', '$\\Im D$', '$\\Delta$', '$\\Re S$',
         '$\\Im S$']
J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)
# parameters fixed by the definition: L: all (rho_00 = 1, others 0); T: rho_00, D, S = 0
FIXED = {'L': (np.arange(8), np.r_[1.0, np.zeros(7)]), 'T': (np.array([0, 3, 4, 6, 7]), np.zeros(5))}
PT_BINS = [180, 210, 250, 320, 5000]
FIT_PT = [200, 250, 300, 360, 450]
FIT_ETA = [0.0, 0.8, 1.6, 2.4]
NBOOT = 200
NBOOT_FIT = 40          # Poisson replicas of the LHE events for the MC uncertainty of the extraction biases


def frameAngles(d, frame):
    W, f = L.p4(d, 'Wh'), L.p4(d, 'Wh_f')
    ref = {'F': L.p4(d, 'th') + L.p4(d, 'tl'), 'lab': None, 'top': L.p4(d, 'th')}[frame]
    return spin.helicityAnglesP4(W, f, ref)


def lepAngles(d):
    return spin.helicityAnglesP4(L.p4(d, 'Wl'), L.p4(d, 'Wl_f'))


def params(th, ph, w):
    r, c = spin.extract(th, ph, 1.0, w)
    return J9 @ r, np.sqrt(np.diag(J9 @ c @ J9.T))


def chain():
    """The chain's hard-process truth with the ME weights (aligned by construction; checked with the W masses)."""
    d = dict(np.load(os.path.join(vc.RECORDS, CHAIN + '_lhe.npz')))
    m = dict(np.load(os.path.join(vc.RECORDS, CHAIN + '_me.npz')))
    mass = lambda P: np.sqrt(np.maximum(P[0] ** 2 - (P[1:] ** 2).sum(axis=0), 0))
    assert len(m['all']) == len(d['weight'])
    assert np.allclose(m['Wh_mass'], mass(L.p4(d, 'Wh')), atol=1e-6) and \
        np.allclose(m['Wl_mass'], mass(L.p4(d, 'Wl')), atol=1e-6)
    d['wT'], d['wL'] = m['T'] / m['all'], m['L'] / m['all']
    return d


def localWeight(d, k):
    """rho^F_00(Phi) W_00(Omega_F) / W_top(Omega) for the hadronic W: the longitudinal ME weight of the narrow-width
    factorisation for an unpolarized top, with the helicity fractions of the chain's events k about the W direction in
    the top frame; alpha is the angle between that axis and the frame-F axis in the W rest frame."""
    thT, phT = frameAngles(d, 'top')
    thF, phF = frameAngles(d, 'F')
    t0 = polar.paramsToTheta(spin.extract(thT[k], phT[k], 1.0)[0])
    # helicity fractions, clipped at a small positive floor: a fraction measured slightly below zero (F+ of the top,
    # F- of the antitop, zero at LO up to O(m_b^2/m_t^2)) would make W_top vanish and the weights diverge
    F = np.clip([(1 - t0[0] + t0[5]) / 2, t0[0], (1 - t0[0] - t0[5]) / 2], 1e-3, None)
    F /= F.sum()
    t0 = np.r_[F[1], 0, 0, 0, 0, F[0] - F[2], 0, 0]
    rTop = polar.thetaToParams(t0)                                               # diag(F+, F0, F-)
    Wtop = polar.decayDensity(thT, phT, rTop, np.ones(len(thT)))
    W, top, tt = L.p4(d, 'Wh'), L.p4(d, 'th'), L.p4(d, 'th') + L.p4(d, 'tl')
    toW = W[1:] / W[0]
    nTop, nF = -spin.boost(top, toW)[1:], -spin.boost(tt, toW)[1:]      # the two z axes seen from the W rest frame
    cosA = np.sum(nTop * nF, axis=0) / np.linalg.norm(nTop, axis=0) / np.linalg.norm(nF, axis=0)
    rho00F = t0[0] * cosA ** 2 + 0.5 * (1 - t0[0]) * (1 - cosA ** 2)
    W00 = polar.decayDensity(thF, phF, polar.thetaToParams(np.r_[1.0, np.zeros(7)]), np.ones(len(thF)))
    return rho00F * W00 / Wtop


def main():
    cmsplot.style()
    numbers = {}
    d = chain()
    thF, phF = frameAngles(d, 'F')
    thL, phL = frameAngles(d, 'lab')
    W = L.p4(d, 'Wh')
    ptW = np.hypot(W[1], W[2])
    etaW = np.arcsinh(W[3] / ptW)
    # ---------------------------------------------------------------------------------------------------------- 1
    rows = []
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        k = np.sign(d['Wh_id']) == sgn
        for pol in ('L', 'T'):
            dd = dict(np.load(os.path.join(vc.RECORDS, DIRECT[pol] + '_lhe.npz')))
            kd = np.sign(dd['Wh_id']) == sgn
            th, ph = frameAngles(dd, 'F')
            entries = [('direct', params(th[kd], ph[kd], dd['weight'][kd])),
                       ('ME weights', params(thF[k], phF[k], d['w' + pol][k]))]
            idx, ideal = FIXED[pol]
            for name, (v, e) in entries:
                pull = (v[idx] - ideal) / e[idx]
                cells = []
                for a in range(8):
                    s = '$%+.4f\\pm%.4f$' % (v[a], e[a])
                    cells.append(('\\textbf{%s}' % s) if a in idx and abs(v[a] - ideal[list(idx).index(a)]) > 3 * e[a]
                                 else s)
                rows.append('%s & %s & %s & $%.1f/%d$ \\\\' % (
                    '$W^%s$, %s' % ('+-'[sgn < 0], {'L': 'longitudinal', 'T': 'transverse'}[pol]) if name == 'direct'
                    else '', name, ' & '.join(cells), np.sum(pull ** 2), len(idx)))
                key = '%s%s%s' % ({'L': 'Long', 'T': 'Trans'}[pol], 'Direct' if name == 'direct' else 'Me', ch)
                numbers['psRhoZero' + key] = '%.4f' % v[0]
                numbers['psRhoZeroErr' + key] = '%.4f' % e[0]
                numbers['psChi' + key] = '%.1f' % np.sum(pull ** 2)
                numbers['psNdf' + key] = '%d' % len(idx)
        rows.append('\\addlinespace')
    numbers['psMeanWT'] = '%.3f' % d['wT'].mean()
    numbers['psMeanWL'] = '%.3f' % d['wL'].mean()
    for pol in ('L', 'T'):
        w = d['w' + pol]
        numbers['psEss' + {'L': 'Long', 'T': 'Trans'}[pol]] = '%.0f' % (100 * w.sum() ** 2 / (w ** 2).sum() / len(w))
    with open('polsim_table_purity.tex', 'w') as f:
        f.write('%% Generated by make_polsim.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 8 + 'c}\n\\toprule\n')
        f.write('Sample & & %s & $\\chi^2/n$ \\\\\n\\midrule\n' % ' & '.join(NAMES))
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    # rho_00 against the W pT (both charges): direct and ME-weighted transverse
    dT = dict(np.load(os.path.join(vc.RECORDS, DIRECT['T'] + '_lhe.npz')))
    WT = L.p4(dT, 'Wh')
    ptT = np.hypot(WT[1], WT[2])
    thT_, _ = frameAngles(dT, 'F')
    r = lambda th, w: (np.sum(w * (2 - 5 * np.cos(th) ** 2)) / w.sum(),
                       np.sqrt(np.sum(w ** 2 * (2 - 5 * np.cos(th) ** 2 - np.sum(w * (2 - 5 * np.cos(th) ** 2)) /
                                                w.sum()) ** 2)) / w.sum())
    fig, ax = plt.subplots(figsize=(10, 8))
    cen = [(a + min(b, 500)) / 2 for a, b in zip(PT_BINS[:-1], PT_BINS[1:])]
    for name, th, pt, w, fmt in (('generated with MadGraph {T}', thT_, ptT, np.ones(len(ptT)), 'o'),
                                 ('unpolarized, ME weights $|M_T|^2/|M|^2$', thF, ptW, d['wT'], 's')):
        vals = [r(th[(pt >= a) & (pt < b)], w[(pt >= a) & (pt < b)]) for a, b in zip(PT_BINS[:-1], PT_BINS[1:])]
        ax.errorbar(cen, [v for v, _ in vals], yerr=[e for _, e in vals], fmt=fmt, label=name)
        if fmt == 'o':
            for i, (v, e) in enumerate(vals):
                numbers['psTransDirectPtBin%s' % 'ABCD'[i]] = '%.4f' % v
                numbers['psTransDirectPtBinErr%s' % 'ABCD'[i]] = '%.4f' % e
    ax.axhline(0, color='gray', lw=1)
    ax.set_xlabel(r'$p_T^W$ [GeV]')
    ax.set_ylabel(r'$\rho_{00}$ in the $t\bar t$ rest frame')
    cmsplot.label(ax)
    cmsplot.legend(ax)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'polsim_purity_pt'))
    # ---------------------------------------------------------------------------------------------------------- 2
    tt = vc.load(CHAIN, 'tt')
    iL, iT = L.match(d, tt)
    numbers['psMatchFrac'] = '%.1f' % (100 * len(iL) / len(d['weight']))
    obs = {}
    thTop, _ = frameAngles(d, 'top')
    thl, phl = lepAngles(d)
    obs['cos_F'], obs['phi_F'] = np.cos(thF), phF
    obs['cos_lab'], obs['phi_lab'] = np.cos(thL), phL
    obs['cos_top'] = np.cos(thTop)
    obs['cos_lep'], obs['phi_lep'] = np.cos(thl), phl
    obs['W_pt'], obs['W_eta'] = ptW, etaW
    top = L.p4(d, 'th')
    obs['top_pt'] = np.hypot(top[1], top[2])
    TT = L.p4(d, 'th') + L.p4(d, 'tl')
    obs['m_tt'] = np.sqrt(np.maximum(TT[0] ** 2 - (TT[1:] ** 2).sum(0), 0))
    labels = {'cos_F': r'$\cos\theta$ (frame F)', 'phi_F': r'$\phi$ (frame F)', 'cos_lab': r'$\cos\theta$ (lab)',
              'phi_lab': r'$\phi$ (lab)', 'cos_top': r'$\cos\theta$ (top frame)',
              'cos_lep': r'leptonic $W$: $\cos\theta$ (lab)', 'phi_lep': r'leptonic $W$: $\phi$ (lab)',
              'W_pt': r'$p_T^W$', 'W_eta': r'$\eta^W$', 'top_pt': r'$p_T^t$', 'm_tt': r'$m_{t\bar t}$'}
    # jet estimators of the W jets, mapped onto the LHE events
    jets = tc.loadJets(CHAIN)
    pos = {e: i for i, e in enumerate(tt['event'][iT])}
    jrow = np.array([pos.get(e, -1) for e in jets['event']])
    okj = jrow >= 0
    jl = iL[jrow[okj]]                      # LHE index of each matched jet
    for e in ('P2', 'cos2phi', 'D_cos'):
        x = np.full(len(d['weight']), np.nan)
        x[jl] = jets['jet_all_' + e][okj]
        obs['jet_' + e] = x
        labels['jet_' + e] = {'P2': r'$\hat P_2$', 'cos2phi': r'$g_{\cos2\phi}$', 'D_cos': r'$g_{c\cos\phi}$'}[e] + \
            ' (W jets)'
    rng = np.random.default_rng(5)
    boots = rng.poisson(1.0, (NBOOT, len(d['weight'])))
    rows = []
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        k = np.sign(d['Wh_id']) == sgn
        rChain = params(thF[k], phF[k], np.ones(k.sum()))[0]
        wLoc = localWeight(d, k)
        for pol, wLocal in (('L', wLoc), ('T', None)):
            wME = d['w' + pol]
            rPol = params(thF[k], phF[k], wME[k])[0]
            uni = polar.decayDensity(thF, phF, polar.thetaToParams(rPol), np.ones(len(thF))) / \
                polar.decayDensity(thF, phF, polar.thetaToParams(rChain), np.ones(len(thF)))
            cells = {'uniform': [], 'local': []}
            for var, x in obs.items():
                kk = k & np.isfinite(x)
                edges = np.quantile(x[kk], np.linspace(0, 1, 21))
                edges[-1] += 1e-9
                def h(w):
                    v = np.histogram(x[kk], edges, weights=w[kk])[0]
                    return v / v.sum()
                ref = h(wME)
                for name, wr in (('uniform', uni), ('local', wLocal)):
                    if wr is None:
                        cells[name].append((var, np.nan))
                        continue
                    diff = h(wr) - ref
                    bd = np.array([h(wr * b) - h(wME * b) for b in boots])
                    err = bd.std(axis=0, ddof=1)
                    c2 = float(np.sum((diff / err) ** 2))
                    cells[name].append((var, c2))
                    numbers['psChi%s%s%s%s' % ({'L': 'Long', 'T': 'Trans'}[pol], name.capitalize(),
                                               var.replace('_', '').replace('2', 'Two'), ch)] = '%.0f' % c2
            rows.append((ch, pol, cells))
    vars_ = list(obs)
    with open('polsim_table_dist.tex', 'w') as f:
        f.write('%% Generated by make_polsim.py; do not edit.\n\\begin{tabular}{l' + 'cc' * 4 + '}\n\\toprule\n')
        f.write(' & \\multicolumn{4}{c}{$W^+$} & \\multicolumn{4}{c}{$W^-$} \\\\\n')
        f.write(' & \\multicolumn{2}{c}{longitudinal} & \\multicolumn{2}{c}{transverse} & '
                '\\multicolumn{2}{c}{longitudinal} & \\multicolumn{2}{c}{transverse} \\\\\n')
        f.write('Observable & uniform & local & uniform & local & uniform & local & uniform & local \\\\\n\\midrule\n')
        for i, var in enumerate(vars_):
            cells = []
            for ch, pol, c in rows:
                cells += ['%.0f' % c[n][i][1] if np.isfinite(c[n][i][1]) else '--' for n in ('uniform', 'local')]
            f.write('%s & %s \\\\\n' % (labels[var], ' & '.join(cells)))
        f.write('\\bottomrule\n\\end{tabular}\n')
    # ---------------------------------------------------------------------------------------------------------- 3
    numbers.update(fits(d, jets, okj, jl, thL, phL, ptW, etaW))
    numbers.update(factorisation())
    anNumbers.writeNumbers('numbers_polsim.tex', numbers, __file__)


def fits(d, jets, okj, jl, thL, phL, ptW, etaW):
    """Bias of the extraction of the ME-weighted samples with the response of the unpolarized chain (see docstring)."""
    numbers, rows = {}, []
    g = me.cols(jets, 'E3d', me.EVEN_EST, slice(None))
    g = np.concatenate([g, me.cols(jets, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))])
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        kj = okj & (np.sign(jets['V_id']) == sgn) & np.all(np.isfinite(g), axis=0)
        li = np.full(len(okj), -1)
        li[okj] = jl
        li = li[kj]
        G = g[:, kj]
        th, ph = thL[li], phL[li]
        pt, eta = ptW[li], etaW[li]
        win = (pt >= 200) & (pt < 450) & (np.abs(eta) < 2.4)
        G, th, ph, pt, eta, li = G[:, win], th[win], ph[win], pt[win], eta[win], li[win]
        # production truth and reference: all hadronic W of the charge in the window
        kW = (np.sign(d['Wh_id']) == sgn) & (ptW >= 200) & (ptW < 450) & (np.abs(etaW) < 2.4)
        wJet = jets['w'][kj][win]
        rng = np.random.default_rng(13)
        boots = [rng.poisson(1.0, len(d['weight'])).astype(float) for _ in range(NBOOT_FIT)]
        for pol in ('L', 'T'):
            wME = d['w' + pol]

            def biases(bw):
                """(fit - truth) per configuration with per-LHE-event weights bw (1: nominal; Poisson: a replica)."""
                truth = polar.paramsToTheta(spin.extract(thL[kW], phL[kW], 1.0, (wME * bw)[kW])[0])
                out = {}
                for name, bins in (('inclusive', None), ('pT bins', ('pt', FIT_PT)), ('|eta| bins', ('eta', FIT_ETA))):
                    var_, varW = (pt, ptW) if bins is None or bins[0] == 'pt' else (np.abs(eta), np.abs(etaW))
                    edges = [(-np.inf, np.inf)] if bins is None else list(zip(bins[1][:-1], bins[1][1:]))
                    ests, wts = [], []
                    for a, b in edges:
                        p, pw = (var_ >= a) & (var_ < b), kW & (varW >= a) & (varW < b)
                        r0 = spin.extract(thL[pw], phL[pw], 1.0, bw[pw])[0]
                        wj = wJet[p] * bw[li[p]]
                        resp = polar.responseMatrix(G[:, p], th[p], ph[p], np.ones(p.sum()), r0, wj)
                        gbar, cov = polar.meanAndCov(G[:, p], wj * wME[li[p]])
                        ests.append(polar.fitTheta(gbar, cov, resp, polar.THETA)[0])
                        wts.append(np.sum((wME * bw)[pw]))     # the bin's share of the polarized W
                    wts = np.array(wts) / np.sum(wts)
                    out[name] = np.sum([w_ * v for w_, v in zip(wts, ests)], axis=0) - truth
                return out, truth

            res, truth = biases(np.ones(len(d['weight'])))
            reps = [biases(b)[0] for b in boots]
            mc = {name: np.std([r[name] for r in reps], axis=0, ddof=1) for name in res}
            # statistical uncertainty per ttcommon.LUMI (inclusive fit, yield of the polarized hypothesis in the window)
            r0 = spin.extract(thL[kW], phL[kW], 1.0)[0]
            resp = polar.responseMatrix(G, th, ph, np.ones(len(th)), r0, wJet)
            dg = G - np.average(G, axis=1, weights=wJet * wME[li])[:, None]
            covJet = (dg * wJet * wME[li]) @ dg.T / np.sum(wJet * wME[li])
            sig = np.sqrt(np.diag(polar.projectedCov(resp, truth, covJet / np.sum(wJet * wME[li]), polar.THETA)))
            for name, bias in res.items():
                b, e = bias / sig, mc[name] / sig
                rows.append('%s & %s & %s \\\\' % (
                    '$W^%s$, %s' % ('+-'[sgn < 0], {'L': 'longitudinal', 'T': 'transverse'}[pol]) if name == 'inclusive'
                    else '', name, ' & '.join('$%+.1f\\pm%.1f$' % (x, y) for x, y in zip(b, e))))
                key = '%s%s%s' % ({'L': 'Long', 'T': 'Trans'}[pol], {'inclusive': 'Incl', 'pT bins': 'Pt',
                                                                     '|eta| bins': 'Eta'}[name], ch)
                numbers['psBiasRhoZero' + key] = '%+.3f' % bias[0]
                numbers['psBiasRhoZeroMc' + key] = '%.3f' % mc[name][0]
                numbers['psBiasRhoZeroSig' + key] = '%+.1f' % b[0]
                numbers['psMaxBias' + key] = '%.1f' % np.max(np.abs(b))
                numbers['psMaxBiasSignif' + key] = '%.1f' % np.max(np.abs(bias / mc[name]))
            numbers['psTruthRhoZero%s%s' % ({'L': 'Long', 'T': 'Trans'}[pol], ch)] = '%.3f' % truth[0]
            numbers['psTruthRhoZeroChain' + ch] = '%.3f' % polar.paramsToTheta(r0)[0]
            numbers['psSigRhoZero%s%s' % ({'L': 'Long', 'T': 'Trans'}[pol], ch)] = '%.4f' % sig[0]
        rows.append('\\addlinespace')
    with open('polsim_table_fit.tex', 'w') as f:
        f.write('%% Generated by make_polsim.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 8 + '}\n\\toprule\n')
        f.write('Sample & response & %s \\\\\n\\midrule\n' % ' & '.join(NAMES))
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    return numbers


def factorisation():
    """Independently showered samples of the same state: the directly generated longitudinal sample (consistent with its
    definition, part 1) against the unpolarized sample weighted with |M_0|^2/|M|^2. W jets (matched, b outside),
    hard-process 200 <= pT_W < 450 GeV, |eta_W| < 2.4, per charge: chi^2 of the unit-area histograms (20 quantile bins,
    Poisson errors of both samples; expectation about 19, the unit-area constraint removes one degree of freedom)."""
    numbers, rows = {}, []
    sel = lambda d: d['matched'] & (d['dRb'] > 0.8) & (d['hp_Wh_pt'] >= 200) & (d['hp_Wh_pt'] < 450) & \
        (np.abs(d['hp_Wh_eta']) < 2.4)
    A = tc.loadHP(DIRECT['L'], selection=None)
    B = tc.loadHP(CHAIN, selection=None)
    A, B = ({k: v[sel(x)] for k, v in x.items()} for x in (A, B))
    A['wt'], B['wt'] = A['w'], B['w'] * B['me_L']
    obs = [('jet_all_P2', r'$\hat P_2$'), ('jet_all_cos2phi', r'$g_{\cos2\phi}$'), ('jet_all_D_cos', r'$g_{c\cos\phi}$'),
           ('jet_all_sDcos', r'$g_{sc\cos\phi}$'), ('jet_sdMass', r'$m_{\mathrm{SD}}$'), ('jet_mass', r'jet mass'),
           ('cosTheta', r'$\cos\theta$ (lab)'), ('hp_Wh_pt', r'$p_T^W$')]
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        cells = []
        for col, lab in obs:
            a = {k: v[np.sign(A['V_id']) == sgn] for k, v in A.items()}
            b = {k: v[np.sign(B['V_id']) == sgn] for k, v in B.items()}
            xa, xb = a[col].astype(float), b[col].astype(float)
            oka, okb = np.isfinite(xa), np.isfinite(xb)
            edges = np.quantile(np.concatenate([xa[oka], xb[okb]]), np.linspace(0, 1, 21))
            edges[-1] += 1e-9
            h = lambda x, w: (np.histogram(x, edges, weights=w)[0], np.histogram(x, edges, weights=w * w)[0])
            ha, va = h(xa[oka], a['wt'][oka])
            hb, vb = h(xb[okb], b['wt'][okb])
            sa, sb = ha.sum(), hb.sum()
            c2 = float(np.sum((ha / sa - hb / sb) ** 2 / (va / sa ** 2 + vb / sb ** 2)))
            cells.append('%.0f' % c2)
            numbers['psFact%s%s' % (''.join(ch_ for ch_ in col.title() if ch_.isalpha()), ch)] = '%.0f' % c2
        rows.append((ch, cells))
    vals = [int(c) for _, cells in rows for c in cells]
    numbers['psFactMin'], numbers['psFactMax'] = '%d' % min(vals), '%d' % max(vals)
    numbers['psFactNDirect'] = '%d' % len(A['w'])
    with open('polsim_table_fact.tex', 'w') as f:
        f.write('%% Generated by make_polsim.py; do not edit.\n\\begin{tabular}{l' + 'c' * len(obs) + '}\n\\toprule\n')
        f.write('$W$ & %s \\\\\n\\midrule\n' % ' & '.join(l for _, l in obs))
        for ch, cells in rows:
            f.write('$W^%s$ & %s \\\\\n' % ('+' if ch == 'plus' else '-', ' & '.join(cells)))
        f.write('\\bottomrule\n\\end{tabular}\n')
    return numbers


if __name__ == '__main__':
    main()
