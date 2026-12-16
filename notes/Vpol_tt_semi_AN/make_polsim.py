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

Two steps:
    python3 make_polsim.py --compute   analysis: records and fits (condor with submit_an.py --lazy; quick.py)
    python3 make_polsim.py             report: tables, macros and the figure from the result (seconds)
Environment: coffea container (condor) or mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:
<repo>/simon-cmsplot/src:<this directory>); the report reads no records.
Inputs: analysis: vpolcommon.RECORDS/TTsemi_chain_{jets,variants,tt,lhe,me}.npz, TTsemi_{W0,WT}_lhe.npz and the records
that records.loadHP reads of TTsemi_W0 and TTsemi_W0_notrunc_r4; report: result_polsim.json (anResults.readResult: env
VPOL_RESULTS, else anResults.RESULTS).
Outputs: analysis: result_polsim.json (anResults.writeResult; contents in compute()); report: polsim_table_purity.tex,
polsim_table_dist.tex, polsim_table_fit.tex, polsim_table_fact.tex, numbers_polsim.tex,
<figures>/polsim_purity_pt.pdf/png.
"""
import argparse
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import anResults
import cmsplot
from bvana import polar, spin
from vpolconst import EVEN_EST
# record modules load when the analysis step first uses them (reportguard.py)
rec = anResults.lazyImport('records')
tc = anResults.lazyImport('ttcommon')
vc = anResults.lazyImport('vpolcommon')
L = anResults.lazyImport('lheTruth')

CHAIN = 'TTsemi_chain'
DIRECT = {'L': 'TTsemi_W0', 'T': 'TTsemi_WT'}
DIRECT_L_NOTRUNC = 'TTsemi_W0_notrunc_r4'     # an independent, untruncated longitudinal sample (factorisationFit)
ODD_ZERO = {q: 0.0 for q in polar.ODD}         # the odd parameters of a longitudinal W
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
NBOOT_FACT = 200        # replicas of the factorisation test (total and each side, to compare their spreads)
MIX = 0.4               # share of the other state in the intermediate states wL + MIX wT and wT + MIX wL
# record columns read here besides the loaders' own (records.setColumns)
COLUMNS = ['matched', 'V_id', 'jet_mass'] + ['jet_all_' + e for e in ('P2', 'cos2phi', 'D_cos', 'sDcos')] + \
    ['E3d__' + e for e in EVEN_EST] + ['Qk0.5__' + e for e in polar.CHARGE_ESTIMATORS]
# rows of the distribution table (part 2): observable, label
LABELS = {'cos_F': r'$\cos\theta$ (frame F)', 'phi_F': r'$\phi$ (frame F)', 'cos_lab': r'$\cos\theta$ (lab)',
          'phi_lab': r'$\phi$ (lab)', 'cos_top': r'$\cos\theta$ (top frame)',
          'cos_lep': r'leptonic $W$: $\cos\theta$ (lab)', 'phi_lep': r'leptonic $W$: $\phi$ (lab)',
          'W_pt': r'$p_T^W$', 'W_eta': r'$\eta^W$', 'top_pt': r'$p_T^t$', 'm_tt': r'$m_{t\bar t}$'}
LABELS.update({'jet_' + e: l + ' (W jets)' for e, l in (('P2', r'$\hat P_2$'), ('cos2phi', r'$g_{\cos2\phi}$'),
                                                        ('D_cos', r'$g_{c\cos\phi}$'))})
# columns of the factorisation table: record column, label
FACT_OBS = [('jet_all_P2', r'$\hat P_2$'), ('jet_all_cos2phi', r'$g_{\cos2\phi}$'),
            ('jet_all_D_cos', r'$g_{c\cos\phi}$'), ('jet_all_sDcos', r'$g_{sc\cos\phi}$'),
            ('jet_sdMass', r'$m_{\mathrm{SD}}$'), ('jet_mass', r'jet mass'), ('cosTheta', r'$\cos\theta$ (lab)'), ('hp_Wh_pt', r'$p_T^W$')]
POL = {'L': 'Long', 'T': 'Trans', 'M': 'Mix', 'N': 'MixT'}       # macro names of the states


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
    d = dict(np.load(vc.fetch(CHAIN + '_lhe.npz')))
    m = dict(np.load(vc.fetch(CHAIN + '_me.npz')))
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


def compute():
    """The result, unrounded. purity (part 1): per charge, state (L, T) and sample (direct, ME weights): v and e, the
    eight parameters in frame F and their errors; meanW (the mean ME weight per state), essPercent (the effective
    sample size of the ME weights in % of the events, per state), ptBins: rho_00 and its error per PT_BINS bin of the
    direct transverse sample (direct) and of the ME-weighted chain (me). Part 2: nMatched and nLHE (chain events
    matched to the tt record, all), distVars (the observables, in order), dist: per charge and state, the chi^2 of
    the uniform and the local reweighting per observable (None where not computed). fits (part 3, fits()) and
    factorisation (factorisation()). meta: samples, replicas, quick stride."""
    R = {'meta': {'script': os.path.basename(__file__), 'samples': [CHAIN, DIRECT['L'], DIRECT['T'], DIRECT_L_NOTRUNC],
                  'nboot': NBOOT, 'nbootFit': NBOOT_FIT, 'nbootFact': NBOOT_FACT, 'quickStride': rec.quickStride()}}
    rec.setColumns(COLUMNS)
    d = chain()
    thF, phF = frameAngles(d, 'F')
    thL, phL = frameAngles(d, 'lab')
    W = L.p4(d, 'Wh')
    ptW = np.hypot(W[1], W[2])
    etaW = np.arcsinh(W[3] / ptW)
    # ---------------------------------------------------------------------------------------------------------- 1
    R['purity'] = []
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        k = np.sign(d['Wh_id']) == sgn
        for pol in ('L', 'T'):
            dd = dict(np.load(vc.fetch(DIRECT[pol] + '_lhe.npz')))
            kd = np.sign(dd['Wh_id']) == sgn
            th, ph = frameAngles(dd, 'F')
            entries = [('direct', params(th[kd], ph[kd], dd['weight'][kd])),
                       ('ME weights', params(thF[k], phF[k], d['w' + pol][k]))]
            for name, (v, e) in entries:
                R['purity'].append({'charge': ch, 'pol': pol, 'name': name, 'v': v, 'e': e})
    R['meanW'] = {pol: d['w' + pol].mean() for pol in ('T', 'L')}
    R['essPercent'] = {}
    for pol in ('L', 'T'):
        w = d['w' + pol]
        R['essPercent'][pol] = 100 * w.sum() ** 2 / (w ** 2).sum() / len(w)
    # rho_00 against the W pT (both charges): direct and ME-weighted transverse
    dT = dict(np.load(vc.fetch(DIRECT['T'] + '_lhe.npz')))
    WT = L.p4(dT, 'Wh')
    ptT = np.hypot(WT[1], WT[2])
    thT_, _ = frameAngles(dT, 'F')
    r = lambda th, w: (np.sum(w * (2 - 5 * np.cos(th) ** 2)) / w.sum(),
                       np.sqrt(np.sum(w ** 2 * (2 - 5 * np.cos(th) ** 2 - np.sum(w * (2 - 5 * np.cos(th) ** 2)) /
                                                w.sum()) ** 2)) / w.sum())
    R['ptBins'] = {}
    for key, th, pt, w in (('direct', thT_, ptT, np.ones(len(ptT))), ('me', thF, ptW, d['wT'])):
        R['ptBins'][key] = [r(th[(pt >= a) & (pt < b)], w[(pt >= a) & (pt < b)])
                            for a, b in zip(PT_BINS[:-1], PT_BINS[1:])]
    # ---------------------------------------------------------------------------------------------------------- 2
    tt = vc.load(CHAIN, 'tt')
    iL, iT = L.join(d, tt)
    R['nMatched'], R['nLHE'] = len(iL), len(d['weight'])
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
    rng = np.random.default_rng(5)
    # row by row into uint8: the values of one (NBOOT, n) draw, 1/8 the memory
    boots = np.empty((NBOOT, len(d['weight'])), np.uint8)
    for b in boots:
        b[:] = rng.poisson(1.0, len(d['weight']))
    R['distVars'], R['dist'] = list(obs), []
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
                        cells[name].append(None)
                        continue
                    diff = h(wr) - ref
                    bd = np.array([h(wr * b) - h(wME * b) for b in boots])
                    err = bd.std(axis=0, ddof=1)
                    cells[name].append(float(np.sum((diff / err) ** 2)))
            R['dist'].append(dict(cells, charge=ch, pol=pol))
    # ---------------------------------------------------------------------------------------------------------- 3
    R['fits'] = fits(d, jets, okj, jl, thL, phL, ptW, etaW)
    R['factorisation'] = factorisation()
    return R


def report(R):
    """The tables, macros and the figure from the result of compute()."""
    cmsplot.style()
    numbers = {}
    # ---------------------------------------------------------------------------------------------------------- 1
    rows = []
    for i, P in enumerate(R['purity']):
        ch, pol, name = P['charge'], P['pol'], P['name']
        v, e = np.asarray(P['v'], float), np.asarray(P['e'], float)
        idx, ideal = FIXED[pol]
        pull = (v[idx] - ideal) / e[idx]
        cells = []
        for a in range(8):
            s = '$%+.4f\\pm%.4f$' % (v[a], e[a])
            cells.append(('{\\boldmath %s}' % s) if a in idx and abs(v[a] - ideal[list(idx).index(a)]) > 3 * e[a]
                         else s)
        rows.append('%s & %s & %s & $%.1f/%d$ \\\\' % (
            '$W^%s$, %s' % ('+-'[ch == 'minus'], {'L': 'longitudinal', 'T': 'transverse'}[pol]) if name == 'direct'
            else '', name, ' & '.join(cells), np.sum(pull ** 2), len(idx)))
        key = '%s%s%s' % (POL[pol], 'Direct' if name == 'direct' else 'Me', ch)
        numbers['psRhoZero' + key] = '%.4f' % v[0]
        numbers['psRhoZeroErr' + key] = '%.4f' % e[0]
        numbers['psChi' + key] = '%.1f' % np.sum(pull ** 2)
        numbers['psNdf' + key] = '%d' % len(idx)
        if i + 1 < len(R['purity']) and R['purity'][i + 1]['charge'] != ch:
            rows.append('\\addlinespace')
    numbers['psMeanWT'] = '%.3f' % R['meanW']['T']
    numbers['psMeanWL'] = '%.3f' % R['meanW']['L']
    for pol in ('L', 'T'):
        numbers['psEss' + POL[pol]] = '%.0f' % R['essPercent'][pol]
    with open('polsim_table_purity.tex', 'w') as f:
        f.write('%% Generated by make_polsim.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 8 + 'c}\n\\toprule\n')
        f.write('Sample & & %s & $\\chi^2/n$ \\\\\n\\midrule\n' % ' & '.join(NAMES))
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    # rho_00 against the W pT (both charges): direct and ME-weighted transverse
    fig, ax = plt.subplots(figsize=(10, 8))
    cen = [(a + min(b, 500)) / 2 for a, b in zip(PT_BINS[:-1], PT_BINS[1:])]
    for name, key, fmt in (('generated with MadGraph {T}', 'direct', 'o'),
                           ('unpolarized, ME weights $|M_T|^2/|M|^2$', 'me', 's')):
        vals = R['ptBins'][key]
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
    numbers['psMatchFrac'] = '%.1f' % (100 * R['nMatched'] / R['nLHE'])
    for D in R['dist']:
        for name in ('uniform', 'local'):
            for var, c2 in zip(R['distVars'], D[name]):
                if c2 is not None:
                    numbers['psChi%s%s%s%s' % (POL[D['pol']], name.capitalize(),
                                               var.replace('_', '').replace('2', 'Two'), D['charge'])] = '%.0f' % c2
    with open('polsim_table_dist.tex', 'w') as f:
        f.write('%% Generated by make_polsim.py; do not edit.\n\\begin{tabular}{l' + 'cc' * 4 + '}\n\\toprule\n')
        f.write(' & \\multicolumn{4}{c}{$W^+$} & \\multicolumn{4}{c}{$W^-$} \\\\\n')
        f.write(' & \\multicolumn{2}{c}{longitudinal} & \\multicolumn{2}{c}{transverse} & '
                '\\multicolumn{2}{c}{longitudinal} & \\multicolumn{2}{c}{transverse} \\\\\n')
        f.write('Observable & uniform & local & uniform & local & uniform & local & uniform & local \\\\\n\\midrule\n')
        for i, var in enumerate(R['distVars']):
            cells = []
            for D in R['dist']:
                cells += ['%.0f' % D[n][i] if D[n][i] is not None and np.isfinite(D[n][i]) else '--'
                          for n in ('uniform', 'local')]
            f.write('%s & %s \\\\\n' % (LABELS[var], ' & '.join(cells)))
        f.write('\\bottomrule\n\\end{tabular}\n')
    # ---------------------------------------------------------------------------------------------------------- 3
    numbers.update(fitsReport(R['fits']))
    numbers.update(factorisationReport(R['factorisation']))
    anNumbers.writeNumbers('numbers_polsim.tex', numbers, __file__)


def fits(d, jets, okj, jl, thL, phL, ptW, etaW):
    """Bias of the extraction of the ME-weighted samples with the response of the unpolarized chain (see docstring),
    unrounded: per charge (list in the order plus, minus): states, per state (L, T, M, N): configs (per configuration
    inclusive, pT bins, |eta| bins: bias, fit - truth over polar.THETA, and mc, its MC uncertainty), truth (the
    state's hard-process parameters), sig (statistical uncertainty per ttcommon.LUMI); chainRhoZero (the unpolarized
    sample's rho_00 in the window); split (splitTest); linearity per mixture (Mix, MixT): change (of rho_00 against
    the chain), dev and devErr (deviation from the linear interpolation and its replica spread), bias and pred (the
    mixture's bias and its linear prediction)."""
    out = []
    g = rec.cols(jets, 'E3d', rec.EVEN_EST, slice(None))
    g = np.concatenate([g, rec.cols(jets, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))])
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        C = {'charge': ch, 'states': [], 'linearity': {}}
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
        byPol = {}
        rhoChain = polar.paramsToTheta(spin.extract(thL[kW], phL[kW], 1.0)[0])[0]   # the unpolarized sample's rho_00
        for pol in ('L', 'T', 'M', 'N'):     # M: wL + MIX wT (longitudinal side), N: wT + MIX wL (transverse side)
            wME = {'M': d['wL'] + MIX * d['wT'], 'N': d['wT'] + MIX * d['wL']}.get(pol, d.get('w' + pol))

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
            byPol[pol] = (res['inclusive'], np.array([r_['inclusive'] for r_ in reps]), truth[0] - rhoChain)
            mc = {name: np.std([r[name] for r in reps], axis=0, ddof=1) for name in res}
            if pol == 'T':
                C['split'] = splitTest(G, th, ph, pt, li, wJet, wME, thL, phL, kW, ptW, rng)
            # statistical uncertainty per ttcommon.LUMI (inclusive fit, yield of the polarized hypothesis in the window)
            r0 = spin.extract(thL[kW], phL[kW], 1.0)[0]
            resp = polar.responseMatrix(G, th, ph, np.ones(len(th)), r0, wJet)
            dg = G - np.average(G, axis=1, weights=wJet * wME[li])[:, None]
            covJet = (dg * wJet * wME[li]) @ dg.T / np.sum(wJet * wME[li])
            sig = np.sqrt(np.diag(polar.projectedCov(resp, truth, covJet / np.sum(wJet * wME[li]), polar.THETA)))
            C['states'].append({'pol': pol, 'configs': [{'name': name, 'bias': bias, 'mc': mc[name]}
                                                        for name, bias in res.items()],
                                'truth': truth, 'sig': sig})
            C['chainRhoZero'] = polar.paramsToTheta(r0)[0]
        # linearity of the bias in the change of rho_00: each mixture's bias against the linear interpolation from the
        # pure state on its side (bias x change ratio), with the replica spread of the difference (same replicas)
        for mix, pure, key in (('M', 'L', 'Mix'), ('N', 'T', 'MixT')):
            f = byPol[mix][2] / byPol[pure][2]
            dev = byPol[mix][0][0] - f * byPol[pure][0][0]
            devReps = byPol[mix][1][:, 0] - f * byPol[pure][1][:, 0]
            C['linearity'][key] = {'change': byPol[mix][2], 'dev': dev, 'devErr': np.std(devReps, ddof=1),
                                   'bias': byPol[mix][0][0], 'pred': f * byPol[pure][0][0]}
        out.append(C)
    return out


def fitsReport(F):
    """The fit table and the macros of part 3 from the result of fits()."""
    numbers, rows = {}, []
    lin = {'Mix': [], 'MixT': []}      # per charge: (deviation, its MC error, bias, linear prediction)
    for C in F:
        ch = C['charge']
        for S in C['states']:
            pol = S['pol']
            truth, sig = np.asarray(S['truth'], float), np.asarray(S['sig'], float)
            for cfg in S['configs']:
                name, bias, mc = cfg['name'], np.asarray(cfg['bias'], float), np.asarray(cfg['mc'], float)
                b, e = bias / sig, mc / sig
                rows.append('%s & %s & %s \\\\' % (
                    '$W^%s$, %s' % ('+-'[ch == 'minus'], {'L': 'longitudinal', 'T': 'transverse', 'M': 'intermediate (L side)', 'N': 'intermediate (T side)'}[pol]) if name == 'inclusive'
                    else '', name, ' & '.join('$%+.1f\\pm%.1f$' % (x, y) for x, y in zip(b, e))))
                key = '%s%s%s' % (POL[pol], {'inclusive': 'Incl', 'pT bins': 'Pt', '|eta| bins': 'Eta'}[name], ch)
                numbers['psBiasRhoZero' + key] = '%+.3f' % bias[0]
                numbers['psBiasRhoZeroMc' + key] = '%.3f' % mc[0]
                numbers['psBiasRhoZeroSig' + key] = '%+.1f' % b[0]
                numbers['psMaxBias' + key] = '%.1f' % np.max(np.abs(b))
                numbers['psMaxBiasSignif' + key] = '%.1f' % np.max(np.abs(bias / mc))
            numbers['psTruthRhoZero%s%s' % (POL[pol], ch)] = '%.3f' % truth[0]
            numbers['psSigRhoZero%s%s' % (POL[pol], ch)] = '%.4f' % sig[0]
        numbers['psTruthRhoZeroChain' + ch] = '%.3f' % C['chainRhoZero']
        for key, (val, mcSplit) in C['split'].items():
            numbers['psSplitBias%s%s' % (key, ch)] = '%+.3f' % val
            numbers['psSplitMc%s%s' % (key, ch)] = '%.3f' % mcSplit
        for key, Lin in C['linearity'].items():
            numbers['ps%sChange%s' % (key, ch)] = '%+.3f' % Lin['change']
            numbers['ps%sLinDev%s' % (key, ch)] = '%+.4f' % Lin['dev']
            numbers['ps%sLinDevErr%s' % (key, ch)] = '%.4f' % Lin['devErr']
            lin[key].append((Lin['dev'], Lin['devErr'], Lin['bias'], Lin['pred']))
        rows.append('\\addlinespace')
    # the charges are independent samples: their weighted mean deviation, and the bias as a fraction of the prediction
    for key, vals in lin.items():
        dv, er, bias, pred = np.array(vals).T
        wt = 1 / er ** 2
        numbers['ps%sLinDevComb' % key] = '%+.4f' % (np.sum(wt * dv) / np.sum(wt))
        numbers['ps%sLinDevCombErr' % key] = '%.4f' % (1 / np.sqrt(np.sum(wt)))
        numbers['ps%sBiasOverLin' % key] = '%.1f' % (np.sum(bias) / np.sum(pred))
    with open('polsim_table_fit.tex', 'w') as f:
        f.write('%% Generated by make_polsim.py; do not edit.\n\\begin{tabular}{ll' + 'c' * 8 + '}\n\\toprule\n')
        f.write('Sample & response & %s \\\\\n\\midrule\n' % ' & '.join(NAMES))
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    return numbers


def splitTest(G, th, ph, pt, li, wJet, wME, thL, phL, kW, ptW, rng):
    """The extraction bias of a polarized state with independent template and pseudo-data events (templates: even LHE
    events, pseudo-data and truth: odd ones), inclusive and in pT bins, each half bootstrapped on its own: its MC
    uncertainty, against the bootstrap of the shared-event bias (psBiasRhoZeroMc*), tests whether sharing the events
    is what makes the binned MC uncertainty smaller than the inclusive one. Returns {'Incl'|'Pt': (bias of rho_00,
    its MC uncertainty)}."""
    ev = np.arange(len(wME))
    tE, dE = ev % 2 == 0, ev % 2 == 1
    tJ, dJ = tE[li], dE[li]

    def bias(bt, bd, binned):
        truth = polar.paramsToTheta(spin.extract(thL[kW & dE], phL[kW & dE], 1.0, (wME * bd)[kW & dE])[0])
        edges = list(zip(FIT_PT[:-1], FIT_PT[1:])) if binned else [(-np.inf, np.inf)]
        ests, wts = [], []
        for a, b in edges:
            p, pw = (pt >= a) & (pt < b), (ptW >= a) & (ptW < b)
            r0 = spin.extract(thL[pw & kW & tE], phL[pw & kW & tE], 1.0, bt[pw & kW & tE])[0]
            T, D = p & tJ, p & dJ
            if not (T.any() and D.any()):
                raise ValueError('splitTest: %d template and %d pseudo-data W jets in pT [%g, %g)'
                                 % (T.sum(), D.sum(), a, b))
            resp = polar.responseMatrix(G[:, T], th[T], ph[T], np.ones(T.sum()), r0, wJet[T] * bt[li[T]])
            gbar, cov = polar.meanAndCov(G[:, D], wJet[D] * (wME * bd)[li[D]])
            ests.append(polar.fitTheta(gbar, cov, resp, polar.THETA)[0])
            wts.append(np.sum((wME * bd)[pw & kW & dE]))
        wts = np.array(wts) / np.sum(wts)
        return (np.sum([w_ * v for w_, v in zip(wts, ests)], axis=0) - truth)[0]

    one = np.ones(len(wME))
    out = {}
    for binned, key in ((False, 'Incl'), (True, 'Pt')):
        val = bias(one, one, binned)
        reps = [bias(rng.poisson(1.0, len(wME)).astype(float), rng.poisson(1.0, len(wME)).astype(float), binned)
                for _ in range(NBOOT_FIT)]
        out[key] = (val, np.std(reps, ddof=1))
    return out


def factorisationFit(A, B):
    """The same state with independent showers fitted with the same response: the directly generated longitudinal sample
    A (TTsemi_W0 and TTsemi_W0_notrunc) and the unpolarized chain B weighted with |M_0|^2/|M|^2, both fitted with the
    response of the unpolarized chain at its production rho: the even parameters, the odd
    ones fixed at their value for a longitudinal W (zero), as in the measurement; energy and charge flow. Their
    difference is what the shower history adds beyond the decay angles (the factorisation), in units of the data sigma
    per ttcommon.LUMI of A; MC
    uncertainty from NBOOT_FACT Poisson replicas of both samples (B's replica also in the response). Returns, per charge
    (charges: plus, minus), over polar.EVEN: d0 (A - B), mc (its MC uncertainty), mcA and mcB (each sample bootstrapped
    alone), sig (the data sigma of A)."""
    out, rng = {}, np.random.default_rng(17)
    obs = lambda d: np.concatenate([rec.cols(d, 'E3d', rec.EVEN_EST, slice(None)),
                                    rec.cols(d, 'Qk0.5', polar.CHARGE_ESTIMATORS, slice(None))])
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        a = {k: v[np.sign(A['V_id']) == sgn] for k, v in A.items()}
        b = {k: v[np.sign(B['V_id']) == sgn] for k, v in B.items()}
        gA, gB = obs(a), obs(b)
        ka, kb = np.all(np.isfinite(gA), axis=0), np.all(np.isfinite(gB), axis=0)
        r0 = tc.productionRhoHP(CHAIN, sgn)

        def diff(wa, wb):
            resp = polar.responseMatrix(gB[:, kb], b['thetaStar'][kb], b['phiStar'][kb], np.ones(kb.sum()), r0, wb[kb])
            fA = polar.fitTheta(*polar.meanAndCov(gA[:, ka], wa[ka]), resp, polar.EVEN, ODD_ZERO)[0]
            fB = polar.fitTheta(*polar.meanAndCov(gB[:, kb], (wb * b['me_L'])[kb]), resp, polar.EVEN, ODD_ZERO)[0]
            return fA - fB, resp, fA

        d0, resp, fA = diff(a['w'], b['w'])
        reps = [diff(a['w'] * rng.poisson(1.0, len(a['w'])), b['w'] * rng.poisson(1.0, len(b['w'])))[0]
                for _ in range(NBOOT_FACT)]
        mc = np.std(reps, axis=0, ddof=1)
        # which side limits the test: each sample bootstrapped alone (own stream, the total above keeps its draws)
        rs = np.random.default_rng([17, sgn + 1])
        mcA = np.std([diff(a['w'] * rs.poisson(1.0, len(a['w'])), b['w'])[0] for _ in range(NBOOT_FACT)], axis=0, ddof=1)
        mcB = np.std([diff(a['w'], b['w'] * rs.poisson(1.0, len(b['w'])))[0] for _ in range(NBOOT_FACT)], axis=0, ddof=1)
        dg = gA[:, ka] - np.average(gA[:, ka], axis=1, weights=a['w'][ka])[:, None]
        cov = (dg * a['w'][ka]) @ dg.T / a['w'][ka].sum() / a['w'][ka].sum()
        tA = np.concatenate([fA, np.zeros(len(polar.ODD))])
        sig = np.sqrt(np.diag(polar.projectedCov(resp, tA, cov, polar.EVEN)))
        out[ch] = {'d0': d0, 'mc': mc, 'mcA': mcA, 'mcB': mcB, 'sig': sig}
    return out


def factorisationFitReport(F, prefix):
    """The macros (named with `prefix`) of a result of factorisationFit()."""
    numbers = {}
    for ch in ('plus', 'minus'):
        d0, mc, mcA, mcB, sig = (np.asarray(F[ch][k], float) for k in ('d0', 'mc', 'mcA', 'mcB', 'sig'))
        numbers[prefix + 'RhoZeroErrDirect' + ch] = '%.4f' % mcA[0]
        numbers[prefix + 'RhoZeroErrWeighted' + ch] = '%.4f' % mcB[0]
        numbers[prefix + 'RhoZero' + ch] = '%+.4f' % d0[0]
        numbers[prefix + 'RhoZeroErr' + ch] = '%.4f' % mc[0]
        numbers[prefix + 'RhoZeroSig' + ch] = '%.1f' % (d0[0] / sig[0])
        numbers[prefix + 'MaxSignif' + ch] = '%.1f' % np.max(np.abs(d0 / mc))
        numbers[prefix + 'SigRhoZero' + ch] = '%.4f' % sig[0]
    return numbers


def factorisation():
    """Independently showered samples of the same state: the directly generated longitudinal sample (consistent with its
    definition, part 1) against the unpolarized sample weighted with |M_0|^2/|M|^2. W jets (matched, b outside),
    hard-process 200 <= pT_W < 450 GeV, |eta_W| < 2.4, per charge: chi^2 of the unit-area histograms (20 quantile bins,
    Poisson errors of both samples; expectation about 19, the unit-area constraint removes one degree of freedom).
    Returns chi2 (per charge, the chi^2 per FACT_OBS column), fit and fitNotrunc (factorisationFit of both direct
    samples and of the untruncated one alone) and nDirect (the W jets of TTsemi_W0)."""
    out = {'chi2': {}}
    sel = lambda d: d['matched'] & (d['dRb'] > 0.8) & (d['hp_Wh_pt'] >= 200) & (d['hp_Wh_pt'] < 450) & \
        (np.abs(d['hp_Wh_eta']) < 2.4)
    A = tc.loadHP(DIRECT['L'], selection=None)
    An = tc.loadHP(DIRECT_L_NOTRUNC, selection=None)
    B = tc.loadHP(CHAIN, selection=None)
    A, B, An = ({k: v[sel(x)] for k, v in x.items()} for x in (A, B, An))
    A['wt'], B['wt'] = A['w'], B['w'] * B['me_L']
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        out['chi2'][ch] = []
        for col, _ in FACT_OBS:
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
            out['chi2'][ch].append(float(np.sum((ha / sa - hb / sb) ** 2 / (va / sa ** 2 + vb / sb ** 2))))
    keys = set(A) & set(An)                # both direct longitudinal samples, each weighted to half the cross section
    both = {k: np.concatenate([A[k], An[k]]) for k in keys}
    both['w'] = np.concatenate([A['w'] / 2, An['w'] / 2])
    out['fit'] = factorisationFit(both, B)
    out['fitNotrunc'] = factorisationFit(An, B)      # the untruncated sample alone (no truncation bias)
    out['nDirect'] = len(A['w'])
    return out


def factorisationReport(F):
    """The factorisation table and macros from the result of factorisation()."""
    numbers, rows = {}, []
    for ch in ('plus', 'minus'):
        cells = []
        for (col, _), c2 in zip(FACT_OBS, F['chi2'][ch]):
            cells.append('%.0f' % c2)
            numbers['psFact%s%s' % (''.join(ch_ for ch_ in col.title() if ch_.isalpha()), ch)] = '%.0f' % c2
        rows.append((ch, cells))
    vals = [int(c) for _, cells in rows for c in cells]
    numbers['psFactMin'], numbers['psFactMax'] = '%d' % min(vals), '%d' % max(vals)
    numbers.update(factorisationFitReport(F['fit'], 'psFactFit'))
    numbers.update(factorisationFitReport(F['fitNotrunc'], 'psFactNtFit'))
    numbers['psFactNDirect'] = '%d' % F['nDirect']
    with open('polsim_table_fact.tex', 'w') as f:
        f.write('%% Generated by make_polsim.py; do not edit.\n\\begin{tabular}{l' + 'c' * len(FACT_OBS) +
                '}\n\\toprule\n')
        f.write('$W$ & %s \\\\\n\\midrule\n' % ' & '.join(l for _, l in FACT_OBS))
        for ch, cells in rows:
            f.write('$W^%s$ & %s \\\\\n' % ('+' if ch == 'plus' else '-', ' & '.join(cells)))
        f.write('\\bottomrule\n\\end{tabular}\n')
    return numbers


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='fit the records and write result_polsim.json')
    if ap.parse_args().compute:
        print('wrote ' + anResults.writeResult('polsim', compute()))
        return
    R = anResults.readResult('polsim')
    print('read %s: %s' % (anResults.location('result_polsim.json'), R['meta']))
    report(R)


if __name__ == '__main__':
    main()
