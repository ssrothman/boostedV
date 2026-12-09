"""Exclusive categories of the hadronic top (resolved, boosted W, boosted top) and their combination, at generator level
with hard-process truth: which assignment of events to categories and which boundaries give the best precision on the
hadronic-W density matrix, per bin of the hadronic-W transverse momentum; and the boosted-W selection variants of the
review (two b tags, a veto of a third b, a veto of AK4 jets near the W jet).

Objects (generator records v2, slim_records.py): the leading AK8 jet (pT > 200 GeV, |eta| < 2.4) with its soft-drop
mass, E1C estimators (E3d energy flow, Qk0.5 charge flow), nearby AK4 jets and three-subjet records; the AK4 jets
(pT > 30 GeV, |eta| < 2.5) with b tags from B hadrons (nB > 0).
Category candidates:
  top: the AK8 jet with pT > PT_TOP and soft-drop mass 140-220 GeV; W = the three-subjet pair of mass closest to M_W;
       its estimators about the pair axis;
  W:   the AK8 jet with soft-drop mass 65-105 GeV and a b-tagged AK4 jet at Delta R > 0.8; the jet estimators;
  res: a b-tagged AK4 jet and a pair of other AK4 jets with mass 60-100 GeV (closest to M_W); the quark directions are the
       two jet axes: the E1C estimators of the two jets as particles (energies as weights, angles about the pair axis,
       finite-boost forms) and the charge flow of their jet charges (kappa 0.5 inside each jet).
An event qualifying for several categories is assigned by a priority ORDER; all six orders and PT_TOP in (300, 400, 500)
GeV are evaluated. Precision per 100 fb^-1 of rho_00 and Re D (the five even parameters free, odd fixed) from the
summed debiased Fisher information of the categories (bvana.polar; responses from the same events, NBOOT replicas),
per bin of the hard-process W pT. Samples: below 180 GeV the inclusive decay chains (TTsemi_incl*_r4), above the
W-pT-filtered ones (TTsemi_tmpl*_r4); each normalised with its MadGraph cross section (sigma L / N).
Boosted-W variants (W category alone, all pT >= 200 GeV): baseline; two b-tagged AK4 jets outside the W jet; no third b-tagged jet; no AK4
jet with pT > 30 GeV at 0.8 < Delta R < 1.5 of the W jet; with the purity (contained W jets among the candidates) and
sigma(rho_00).

Environment: coffea container or mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this
directory>); condor (submit_an.py --kinds jets variants tt lhe ak4 wide top3 meta).
Usage: python3 make_categories.py [--incl S ...] [--boosted S ...]. Outputs: categories_table.tex,
categories_table_wsel.tex, numbers_categories.tex.
"""
import argparse
import itertools
import os

import numpy as np

import anNumbers
import lheTruth
import ttcommon as tc
import vpolcommon as vc
from bvana import polar, spin

MW = 80.4
PT_TOPS = (300.0, 400.0, 500.0)
PT_BINS = [0, 100, 180, 250, 350, 500, 1e9]
NBOOT = 20
LUMI = 100.0
EVEN_EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')


def npz(sample, kind):
    p = vc.fetch('%s_%s.npz' % (sample, kind))
    with np.load(p) as f:
        d = {k: f[k] for k in f.files}
    vc.release(p)
    return d


def deltaR(e1, p1, e2, p2):
    return np.hypot(e1 - e2, (p1 - p2 + np.pi) % (2 * np.pi) - np.pi)


def eventTruth(sample):
    """Per tt event (vpolio event index, sorted): hard-process angles and kinematics of the hadronic W."""
    lhe, tt = npz(sample, 'lhe'), npz(sample, 'tt')
    iL, iT = lheTruth.match(lhe, tt)
    W, f = lheTruth.p4(lhe, 'Wh')[:, iL], lheTruth.p4(lhe, 'Wh_f')[:, iL]
    th, ph = spin.helicityAnglesP4(W, f)
    pt = np.hypot(W[1], W[2])
    order = np.argsort(tt['event'][iT])
    return {'event': tt['event'][iT][order], 'theta': th[order], 'phi': ph[order], 'pt': pt[order],
            'eta': np.arcsinh(W[3] / pt)[order], 'sgn': np.sign(lhe['Wh_id'][iL])[order], 'lheRow': iL[order]}


def resolvedEstimators(j1, j2):
    """E1C estimators of two jets taken as the two quarks: weights = jet energies, angles about the pair axis."""
    P = j1['p4'] + j2['p4']
    pt, phi = np.hypot(P[1], P[2]), np.arctan2(P[2], P[1])
    eta = np.arcsinh(P[3] / pt)
    n = len(pt)
    px = np.concatenate([j1['p4'][1], j2['p4'][1]])
    py = np.concatenate([j1['p4'][2], j2['p4'][2]])
    pz = np.concatenate([j1['p4'][3], j2['p4'][3]])
    E = np.concatenate([j1['p4'][0], j2['p4'][0]])
    q = np.concatenate([j1['q'], j2['q']])
    owner = np.concatenate([np.arange(n), np.arange(n)])
    order = np.argsort(owner, kind='stable')
    px, py, pz, E, q, owner = px[order], py[order], pz[order], E[order], q[order], owner[order]
    th, ph = polar.labCoordinates(pt[owner], eta[owner], phi[owner], px, py, pz)
    m = np.sqrt(np.clip(P[0] ** 2 - P[1] ** 2 - P[2] ** 2 - P[3] ** 2, 0, None))
    off = np.arange(0, 2 * n + 1, 2)
    g = polar.jetEstimators(E, th, ph, q, kappa=0.0, offsets=off, mOverE=m / P[0],
                            beta=np.sqrt(P[1] ** 2 + P[2] ** 2 + P[3] ** 2) / P[0])
    return g, m


def candidates(sample):
    """Per event of the sample with a matched hard process: the truth and the estimators/flags of each category."""
    tr = eventTruth(sample)
    meta = vc.meta(sample)
    w = meta['sigma_pb'] * 1000 * LUMI / meta['nEvents']
    ne = len(tr['event'])
    pos = lambda ev: np.searchsorted(tr['event'], ev)
    has = lambda ev: (pos(ev) < ne) & (tr['event'][np.minimum(pos(ev), ne - 1)] == ev)
    out = {'theta': tr['theta'], 'phi': tr['phi'], 'pt': tr['pt'], 'eta': tr['eta'], 'sgn': tr['sgn'],
           'w': np.full(ne, w), 'lheRow': tr['lheRow']}
    # leading AK8 jet
    J, V, Wd, T3 = npz(sample, 'jets'), npz(sample, 'variants'), npz(sample, 'wide'), npz(sample, 'top3')
    lead = (J['jetIdx'] == 0) & (np.abs(J['jet_eta']) < 2.4) & has(J['event'])
    ie = pos(J['event'][lead])
    jet = lambda a: _scatter(ne, ie, a[lead])
    out['ak8pt'], out['ak8sd'] = jet(J['jet_pt']), jet(J['jet_sdMass'])
    out['ak8eta'], out['ak8phi'] = jet(J['jet_eta']), jet(J['jet_phi'])
    out['contained'] = jet(J['contained'].astype(float)) > 0
    # the lepton requirement of the generator-level selection (ttcommon.genSelection), on the hard-process lepton
    T = tc.loadTT(sample)
    it = has(T['event'])
    lep = tc.leptonicSide(T, prefix='')[0]
    lpt = np.hypot(lep[1], lep[2])
    leta, lphi = np.arcsinh(lep[3] / lpt), np.arctan2(lep[2], lep[1])
    lid = np.where(np.isin(np.abs(T['Wl_d1Id']), (11, 13)), np.abs(T['Wl_d1Id']), np.abs(T['Wl_d2Id']))
    aeta = np.abs(leta)
    ok = np.where(lid == 13, (lpt > tc.MU_PT) & (aeta < 2.4),
                  (lpt > tc.EL_PT) & (aeta < 2.5) & ((aeta < 1.4442) | (aeta > 1.566)))
    out['lepOk'] = _scatter(ne, pos(T['event'][it]), ok[it].astype(float)) > 0
    if 'PSWeight' in T and T['PSWeight'].shape[1]:   # per-event parton-shower weights (make_resolved.py); Herwig has none
        out['psw'] = np.stack([_scatter(ne, pos(T['event'][it]), T['PSWeight'][it, i])
                               for i in range(T['PSWeight'].shape[1])])
    out['dRlep'] = deltaR(_scatter(ne, pos(T['event'][it]), leta[it]), _scatter(ne, pos(T['event'][it]), lphi[it]),
                          out['ak8eta'], out['ak8phi'])
    out['nRing'] = jet(Wd['near__nRing'].astype(float))
    out['gW'] = np.stack([jet(V['E3d__' + k]) for k in EVEN_EST])
    out['gT'] = np.stack([jet(T3['mass__' + k]) for k in EVEN_EST])
    out['m3'], out['mWpair'] = jet(T3['m3']), jet(T3['mass_mass'])
    # AK4 jets
    A = npz(sample, 'ak4')
    a = (A['pt'] > 30) & (np.abs(A['eta']) < 2.5) & has(A['event'])
    ia = pos(A['event'][a])
    for k in ('pt', 'eta', 'phi', 'mass', 'q05', 'nB'):
        A[k] = A[k][a]
    b = A['nB'] > 0
    out['nb'] = np.bincount(ia[b], minlength=ne)
    dr8 = deltaR(A['eta'], A['phi'], out['ak8eta'][ia], out['ak8phi'][ia])
    out['nbOut'] = np.bincount(ia[b & ~(dr8 < 0.8)], minlength=ne)
    # resolved: the non-b pair with mass closest to M_W
    p4 = np.stack([np.sqrt((A['pt'] * np.cosh(A['eta'])) ** 2 + A['mass'] ** 2), A['pt'] * np.cos(A['phi']),
                   A['pt'] * np.sin(A['phi']), A['pt'] * np.sinh(A['eta'])])
    nonb = np.flatnonzero(~b)
    ev = ia[nonb]
    best = np.full(ne, np.inf)
    pair = np.full((ne, 2), -1)
    starts = np.searchsorted(ev, np.arange(ne))
    ends = np.searchsorted(ev, np.arange(ne), side='right')
    cnt = ends - starts
    for nj in range(2, min(cnt.max(), 8) + 1):
        evs = np.flatnonzero(cnt == nj)
        if not len(evs):
            continue
        for i, j in itertools.combinations(range(nj), 2):
            ii, jj = nonb[starts[evs] + i], nonb[starts[evs] + j]
            P = p4[:, ii] + p4[:, jj]
            m = np.sqrt(np.clip(P[0] ** 2 - (P[1:] ** 2).sum(axis=0), 0, None))
            better = np.abs(m - MW) < best[evs]
            best[evs[better]] = np.abs(m - MW)[better]
            pair[evs[better]] = np.stack([ii, jj], 1)[better]
    okR = (pair[:, 0] >= 0) & (out['nb'] > 0)
    out['gR'] = np.full((len(EVEN_EST), ne), np.nan)
    out['mR'] = np.full(ne, np.nan)
    if okR.any():
        j1 = {'p4': p4[:, pair[okR, 0]], 'q': A['q05'][pair[okR, 0]]}
        j2 = {'p4': p4[:, pair[okR, 1]], 'q': A['q05'][pair[okR, 1]]}
        g, m = resolvedEstimators(j1, j2)
        out['gR'][:, okR] = np.stack([g[k] for k in EVEN_EST])
        out['mR'][okR] = m
    return out


def _scatter(n, idx, vals):
    out = np.full(n, np.nan)
    out[idx] = vals
    return out


def qualifies(d, ptTop):
    ak8 = d['dRlep'] > 0.8                       # the AK8 jet away from the lepton, as in ttcommon.genSelection
    top = ak8 & (d['ak8pt'] > ptTop) & (d['ak8sd'] > 140) & (d['ak8sd'] < 220) & np.all(np.isfinite(d['gT']), axis=0)
    W = ak8 & (d['ak8pt'] > 200) & (d['ak8sd'] > 65) & (d['ak8sd'] < 105) & (d['nbOut'] > 0) & \
        np.all(np.isfinite(d['gW']), axis=0)
    res = (d['mR'] > 60) & (d['mR'] < 100) & np.all(np.isfinite(d['gR']), axis=0)
    return {'top': top, 'W': W, 'res': res}


def information(g, d, k, r0, rng):
    th, ph, w = d['theta'][k], d['phi'][k], d['w'][k]
    one = np.ones(k.sum())
    resp = polar.responseMatrix(g[:, k], th, ph, one, r0, w)
    reps = polar.responseReplicas(g[:, k], th, ph, one, r0, w, nboot=NBOOT, rng=rng)
    dg = g[:, k] - np.average(g[:, k], axis=1, weights=w)[:, None]
    cov = (dg * w) @ dg.T / w.sum() / w.sum()
    return np.asarray(polar.debiasedInformation(resp, reps, polar.paramsToTheta(r0), cov, polar.EVEN))


def sigma(info):
    s = polar.precisionFromInformation(info)
    return s[0], s[3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--incl', nargs='*', default=['TTsemi_incl%d_r4' % k for k in range(10)])
    ap.add_argument('--boosted', nargs='*', default=['TTsemi_tmpl%d_r4' % k for k in range(10)])
    a = ap.parse_args()
    rng = np.random.default_rng(17)

    def pool(samples, keepPt):
        parts = [candidates(s) for s in samples]
        for p in parts:
            p['w'] = p['w'] / len(parts)
        d = {}
        for key in parts[0]:
            ax = 1 if parts[0][key].ndim == 2 else 0
            d[key] = np.concatenate([p[key] for p in parts], axis=ax)
        k = keepPt(d['pt']) & (np.abs(d['eta']) < 2.4) & d['lepOk']
        return {key: (v[:, k] if v.ndim == 2 else v[k]) for key, v in d.items()}

    D = {'incl': pool(a.incl, lambda pt: pt < 180), 'boosted': pool(a.boosted, lambda pt: pt >= 180)}
    numbers, rows, wrows = {}, [], []
    orders = list(itertools.permutations(('top', 'W', 'res')))
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        best, first = {}, True
        for lo, hi in zip(PT_BINS[:-1], PT_BINS[1:]):
            d = D['incl' if hi <= 180 else 'boosted']
            inBin = (d['pt'] >= lo) & (d['pt'] < hi) & (d['sgn'] == sgn)
            if inBin.sum() < 1000:
                continue
            th, ph = d['theta'][inBin], d['phi'][inBin]
            r0 = spin.extract(th, ph, 1.0, d['w'][inBin])[0]
            results, memo = [], {}
            for ptTop in PT_TOPS:
                q = qualifies(d, ptTop)
                for order in orders:
                    taken = np.zeros(len(d['w']), bool)
                    info, frac = np.zeros((5, 5)), {}
                    for i, cat in enumerate(order):
                        k = q[cat] & ~taken & inBin
                        taken |= k
                        frac[cat] = d['w'][k].sum() / d['w'][inBin].sum()
                        # the events of a category depend only on the categories before it (and the top threshold)
                        before = frozenset(order[:i])
                        key = (cat, before, ptTop if 'top' in before | {cat} else None)
                        if key not in memo:
                            memo[key] = information({'top': d['gT'], 'W': d['gW'], 'res': d['gR']}[cat], d, k, r0,
                                                    rng) if k.sum() > 200 else np.zeros((5, 5))
                        info = info + memo[key]
                    results.append((sigma(info), ptTop, order, frac))
            (sR, sD), ptTop, order, frac = min(results, key=lambda x: x[0][0])
            base = [x for x in results if x[1] == 400.0 and x[2] == ('top', 'W', 'res')][0]
            tag = 'Bin%s%s' % ('ABCDEF'[PT_BINS.index(lo)], ch)
            numbers['catBestRhoZero' + tag] = '%.4f' % sR
            numbers['catBaseRhoZero' + tag] = '%.4f' % base[0][0]
            best[(lo, hi)] = (order, ptTop)
            rows.append('%s & %s & %s & %.0f & %s & %s & %s & %.4f & %.4f & %.4f \\\\' % (
                '$W^%s$' % '+-'[sgn < 0] if first else '',
                '%g--%s' % (lo, '%g' % hi if hi < 1e8 else '$\\infty$'), ' $>$ '.join(order), ptTop,
                '%.0f\\%%' % (100 * frac.get('top', 0)), '%.0f\\%%' % (100 * frac.get('W', 0)),
                '%.0f\\%%' % (100 * frac.get('res', 0)), sR, sD, base[0][0]))
            first = False
        rows.append('\\addlinespace')
        # boosted-W selection variants
        d = D['boosted']
        k0 = (d['sgn'] == sgn) & (d['pt'] >= 200)
        q = qualifies(d, 400.0)['W'] & k0
        r0 = spin.extract(d['theta'][k0], d['phi'][k0], 1.0, d['w'][k0])[0]
        variants = {'baseline (one $b$ outside)': q, 'two $b$ tags outside': q & (d['nbOut'] >= 2),
                    'no third $b$': q & (d['nb'] <= 2), 'no AK4 jet at $0.8<\\Delta R<1.5$': q & (d['nRing'] == 0)}
        for name, k in variants.items():
            s = sigma(information(d['gW'], d, k, r0, rng))[0]
            pur = d['w'][k & d['contained']].sum() / d['w'][k].sum()
            wrows.append('%s & %s & %.0f & %.0f\\%% & %.4f \\\\' % ('$W^%s$' % '+-'[sgn < 0] if not wrows or
                                                                     name.startswith('baseline') else '', name,
                                                                     d['w'][k].sum(), 100 * pur, s))
            key = {'baseline (one $b$ outside)': 'Base', 'two $b$ tags outside': 'TwoB', 'no third $b$': 'NoThirdB',
                   'no AK4 jet at $0.8<\\Delta R<1.5$': 'NoRing'}[name]
            numbers['catW%sPur%s' % (key, ch)] = '%.0f' % (100 * pur)
            numbers['catW%sRhoZero%s' % (key, ch)] = '%.4f' % s
            numbers['catW%sYield%s' % (key, ch)] = '%.0f' % d['w'][k].sum()
        wrows.append('\\addlinespace')
    with open('categories_table.tex', 'w') as f:
        f.write('%% Generated by make_categories.py; do not edit.\n\\begin{tabular}{llllcccccc}\n\\toprule\n')
        f.write('$W$ & $\\ptW$ [GeV] & best order & $p_{\\mathrm T}^{\\mathrm{top}}$ cut & top & $W$ & resolved & '
                '$\\sigma(\\rhoz)$ & $\\sigma(\\Re D)$ & $\\sigma(\\rhoz)$, top $>$ $W$ $>$ res., 400 \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('categories_table_wsel.tex', 'w') as f:
        f.write('%% Generated by make_categories.py; do not edit.\n\\begin{tabular}{llccc}\n\\toprule\n')
        f.write('$W$ & selection & events / $100\\fbinv$ & contained $W$ & $\\sigma(\\rhoz)$ \\\\\n\\midrule\n')
        f.write('\n'.join(wrows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_categories.tex', numbers, __file__)


if __name__ == '__main__':
    main()
