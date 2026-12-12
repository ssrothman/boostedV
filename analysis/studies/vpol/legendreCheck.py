"""Legendre moments l = 3..8 of the W decay angles, a null for any sample in which the decay fermions come from one
vector boson and nothing selects on them (pilot_lhe.md, "Legendre moments l = 3..8 of the W decays").

cos theta is the angle of each W's fermion (pdgId > 0) in its rest frame, z along the W in the top rest frame
(ttspin 'top' triad, as singleW). Orderings of the moments: 'role' (hadronic W, leptonic W), 'charge' (W+, W-),
'full' (hadronic W+ = up-type quark, hadronic W- = down-type quark, leptonic W+ = neutrino, leptonic W- = charged
lepton). Records with identical momenta (uncollapsed copies) are merged with their summed weight; the covariance of
the moments is that of a ratio estimator over merged events, checked by a Poisson bootstrap and by the scatter of the
per-file moments.

The test fixed before looking (TEST): the sum over the test samples of the chi2 of each sample's 12 role-ordered
moments, against chi2(12 S); p below 0.01 is a defect of the decay sampling, otherwise a fluctuation.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Usage:
    python3 legendreCheck.py events <out.npz> <record.npz> [...]    per merged event of one sample: cosines, hadPlus,
        weight, charged-lepton pT and eta, quark-pair Delta R, smallest quark pT, file index, records merged
    python3 legendreCheck.py records <events.npz> [...]    the decay-product edges of each sample (a cut would show at
        lepton pT 10, |eta| 2.5, quark Delta R 0.4)
    python3 legendreCheck.py report <out.json> <name>=<events.npz> [...] [--control <name>=<events.npz> ...]
        [--boot B] [--epsilon E]     TEST on the samples, then per sample the moments, errors, bootstrap errors and
        the per-file scatter check, the combined moments and sums of chi2 by ordering and subset, the pulls, the
        planted defects (reweight 1 + E P_4(cos theta) of the hadronic W; lepton pT > 10 GeV and |eta| < 2.5), and
        the controls apart
    python3 legendreCheck.py lhe <events.lhe.gz> [--n N]     largest |p(W) - sum of its daughters| / E(W)
"""
import argparse
import gzip
import json

import numpy as np
from numpy.polynomial import legendre
from scipy.stats import chi2 as chi2dist, kstest

from bvana import ttspin

import lheTruth
import wwState

L = np.arange(3, 9)
NAMES = {'role': ('hadronic', 'leptonic'), 'charge': ('W+', 'W-'), 'full': ('had W+', 'had W-', 'lep W+', 'lep W-')}
TEST = {'ordering': 'role', 'statistic': 'sum over the samples of chi2 of the 12 moments', 'p_threshold': 0.01}
CHUNK = 100000


def cosines(d, sl):
    """(cos theta of the hadronic W's fermion, of the leptonic W's, hadPlus) of the records d in slice sl."""
    top, antitop, Wp, Wm, fp, fm, _, hadPlus = wwState.events(d, sl)
    kin = ttspin.kinematics(top, antitop, Wp, Wm, fp, fm)
    tr = ttspin.frameTriads(kin, 'top')
    cp, cm = (np.cos(ttspin.angles(kin[k]['f'], tr[i])[0]) for k, i in (('p', 0), ('m', 1)))
    return np.where(hadPlus, cp, cm), np.where(hadPlus, cm, cp), hadPlus


def _pt(p):
    return np.hypot(p[1], p[2])


def _eta(p):
    return np.arcsinh(p[3] / _pt(p))


def sampleEvents(paths):
    """Per merged event of the records: had, lep (cosines), hadPlus, weight, ptLep, etaLep, drQQ, ptQmin, fileIndex,
    records."""
    out = {k: [] for k in ('had', 'lep', 'hadPlus', 'weight', 'ptLep', 'etaLep', 'drQQ', 'ptQmin', 'fileIndex',
                           'records')}
    for i, fn in enumerate(paths):
        d = np.load(fn)
        n = len(d['weight'])
        mom = np.stack([d['%s_%s' % (p, c)] for p in ('th', 'tl', 'Wh_f', 'Wl_f') for c in ('E', 'px', 'py', 'pz')], 1)
        _, first, inv = np.unique(mom, axis=0, return_index=True, return_inverse=True)
        inv = inv.ravel()
        out['weight'].append(np.bincount(inv, weights=d['weight'].astype(float)))
        out['records'].append(np.bincount(inv))
        P = {k: lheTruth.p4(d, k)[:, first].astype(float) for k in ('Wh', 'Wl', 'Wh_f', 'Wl_f')}
        lep = np.where(d['Wl_id'][first] > 0, P['Wl'] - P['Wl_f'], P['Wl_f'])
        q1, q2 = P['Wh_f'], P['Wh'] - P['Wh_f']
        dphi = np.angle(np.exp(1j * (np.arctan2(q1[2], q1[1]) - np.arctan2(q2[2], q2[1]))))
        out['ptLep'].append(_pt(lep))
        out['etaLep'].append(_eta(lep))
        out['drQQ'].append(np.hypot(_eta(q1) - _eta(q2), dphi))
        out['ptQmin'].append(np.minimum(_pt(q1), _pt(q2)))
        for lo in range(0, len(first), CHUNK):
            idx = first[lo:lo + CHUNK]
            h, l_, hp = cosines({k: d[k][idx] for k in d.files if d[k].shape[:1] == (n,)}, slice(None))
            out['had'].append(h)
            out['lep'].append(l_)
            out['hadPlus'].append(hp)
        out['fileIndex'].append(np.full(len(first), i))
    return {k: np.concatenate(v) for k, v in out.items()}


def records(ev):
    """The decay-product edges of one sample's events."""
    return {'events': int(len(ev['weight'])), 'records': int(ev['records'].sum()),
            'lepton_pt_min': float(ev['ptLep'].min()), 'frac_lepton_pt_below_10': float(np.mean(ev['ptLep'] < 10)),
            'lepton_abs_eta_max': float(np.abs(ev['etaLep']).max()),
            'frac_lepton_abs_eta_above_2.5': float(np.mean(np.abs(ev['etaLep']) > 2.5)),
            'quark_dr_min': float(ev['drQQ'].min()), 'frac_quark_dr_below_0.4': float(np.mean(ev['drQQ'] < 0.4)),
            'quark_pt_min': float(ev['ptQmin'].min()), 'frac_quark_pt_below_20': float(np.mean(ev['ptQmin'] < 20))}


def design(ev, ordering):
    """(P (n, 6 k) Legendre values per category block, I (n, k) category indicators) of an ordering."""
    hp = ev['hadPlus'].astype(bool)
    vh, vl = legendre.legvander(ev['had'], 8)[:, 3:], legendre.legvander(ev['lep'], 8)[:, 3:]
    one = np.ones((len(hp), 1))
    if ordering == 'role':
        return np.concatenate([vh, vl], 1), np.concatenate([one, one], 1)
    if ordering == 'charge':
        return np.concatenate([np.where(hp[:, None], vh, vl), np.where(hp[:, None], vl, vh)], 1), \
            np.concatenate([one, one], 1)
    I = np.stack([hp, ~hp, ~hp, hp], 1).astype(float)
    return np.concatenate([vh * I[:, :1], vh * I[:, 1:2], vl * I[:, 2:3], vl * I[:, 3:]], 1), I


def moments(P, I, w):
    """(m, covariance) of the ratio estimators m_k = sum w I_k P / sum w I_k over the events."""
    Ik = np.repeat(I, len(L), axis=1)
    Wk = w @ Ik
    m = (w @ P) / Wk
    z = w[:, None] * Ik * (P - m) / Wk
    return m, z.T @ z


def bootstrap(P, I, w, nboot, rng, chunk=50000):
    """Standard deviations of the moments over Poisson(1) resamplings of the events."""
    Ik = np.repeat(I, len(L), axis=1)
    num, den = np.zeros((nboot, P.shape[1])), np.zeros((nboot, P.shape[1]))
    for lo in range(0, len(w), chunk):
        b = rng.poisson(1.0, (nboot, min(chunk, len(w) - lo))) * w[lo:lo + chunk]
        num += b @ P[lo:lo + chunk]
        den += b @ Ik[lo:lo + chunk]
    return (num / den).std(axis=0, ddof=1)


def chi2(x, C):
    v = float(x @ np.linalg.solve(C, x))
    return v, len(x), float(chi2dist.sf(v, len(x)))


def scatter(P, I, w, files):
    """Spread of the per-file moments against their per-event covariances: sum_f (m_f - m)^T C_f^-1 (m_f - m) with m
    their inverse-covariance mean, and its dof (files - 1) x moments; None for one file."""
    fs = np.unique(files)
    if len(fs) < 2:
        return None
    per = [moments(P[files == f], I[files == f], w[files == f]) for f in fs]
    A = sum(np.linalg.inv(C) for _, C in per)
    m = np.linalg.solve(A, sum(np.linalg.solve(C, x) for x, C in per))
    h = sum(chi2(x - m, C)[0] for x, C in per)
    k = (len(fs) - 1) * P.shape[1]
    return {'chi2': h, 'dof': k, 'p': float(chi2dist.sf(h, k)), 'files': int(len(fs))}


def analyse(ev, ordering, nboot=0, rng=None, weight=None, files=False):
    P, I = design(ev, ordering)
    w = ev['weight'] if weight is None else weight
    m, C = moments(P, I, w)
    r = {'m': m, 'cov': C, 'err': np.sqrt(np.diag(C)), 'chi2': chi2(m, C)}
    if nboot:
        r['boot_err'] = bootstrap(P, I, w, nboot, rng)
    if files:
        r['scatter'] = scatter(P, I, w, ev['fileIndex'])
    return r


def subsets(ordering):
    k = len(NAMES[ordering])
    out = {'all': np.arange(6 * k), **{'l=%d' % l: np.arange(k) * 6 + i for i, l in enumerate(L)}}
    out.update({c: np.arange(6) + 6 * j for j, c in enumerate(NAMES[ordering])})
    return out


def pooled(res, ordering):
    """Per subset: the sum of chi2 over the samples, and the chi2 of the combined (inverse-covariance) moments."""
    out = {}
    for name, idx in subsets(ordering).items():
        blocks = [(r['m'][idx], r['cov'][np.ix_(idx, idx)]) for r in res.values()]
        tot = sum(chi2(x, C)[0] for x, C in blocks)
        A = sum(np.linalg.inv(C) for _, C in blocks)
        Cc = np.linalg.inv(A)
        c = chi2(Cc @ sum(np.linalg.solve(C, x) for x, C in blocks), Cc)
        k = len(idx) * len(blocks)
        out[name] = {'sum_chi2': tot, 'sum_dof': k, 'sum_p': float(chi2dist.sf(tot, k)),
                     'combined_chi2': c[0], 'combined_dof': c[1], 'combined_p': c[2]}
    return out


def test(res):
    """TEST on role-ordered results {sample: analyse(...)}."""
    t = pooled(res, 'role')['all']
    return {**TEST, 'chi2': t['sum_chi2'], 'dof': t['sum_dof'], 'p': t['sum_p'],
            'verdict': 'defect' if t['sum_p'] < TEST['p_threshold'] else 'fluctuation'}


def lepCut(ev):
    """Weights with the planted lepton selection pT > 10 GeV and |eta| < 2.5."""
    return ev['weight'] * ((ev['ptLep'] > 10) & (np.abs(ev['etaLep']) < 2.5))


def p4Reweight(ev, eps):
    """Weights with the planted moment: 1 + eps P_4(cos theta of the hadronic W)."""
    return ev['weight'] * (1 + eps * legendre.legval(ev['had'], np.eye(9)[4]))


def summary(r):
    out = {'m': r['m'].tolist(), 'err': r['err'].tolist(), 'chi2': r['chi2']}
    for k in ('boot_err', 'scatter'):
        if k in r:
            out[k] = r[k].tolist() if isinstance(r[k], np.ndarray) else r[k]
    if 'boot_err' in r:
        out['boot_over_analytic'] = (r['boot_err'] / r['err']).tolist()
    return out


def report(samples, controls, nboot, eps, seed=1):
    rng = np.random.default_rng(seed)
    ev = {k: dict(np.load(v)) for k, v in samples.items()}
    role = {k: analyse(e, 'role', nboot, rng, files=True) for k, e in ev.items()}
    out = {'test': test(role), 'samples': {}}
    for k, e in ev.items():
        w = e['weight']
        out['samples'][k] = {'records': records(e), 'neff_over_n': float(w.sum() ** 2 / (w @ w) / len(w)),
                             'max_weight_share': float(w.max() / w.sum()), 'role': summary(role[k])}
    out['pooled'] = {'role': pooled(role, 'role')}
    for o in ('charge', 'full'):
        out['pooled'][o] = pooled({k: analyse(e, o) for k, e in ev.items()}, o)
    pulls = np.concatenate([r['m'] / r['err'] for r in role.values()])
    out['pulls'] = {'n': len(pulls), 'mean': float(pulls.mean()), 'std': float(pulls.std(ddof=1)),
                    'ks_p': float(kstest(pulls, 'norm').pvalue), 'above_3': int((np.abs(pulls) > 3).sum()),
                    'above_3_expected': float(len(pulls) * 2 * chi2dist.sf(9, 1) / 2)}
    if nboot:
        ratio = np.concatenate([r['boot_err'] / r['err'] for r in role.values()])
        out['boot_over_analytic'] = {'mean': float(ratio.mean()), 'min': float(ratio.min()),
                                     'max': float(ratio.max())}
    out['planted'] = {'p4_reweight': {'epsilon': eps, **test({k: analyse(e, 'role', weight=p4Reweight(e, eps))
                                                               for k, e in ev.items()})},
                      'lepton_cut': test({k: analyse(e, 'role', weight=lepCut(e)) for k, e in ev.items()})}
    if controls:
        cev = {k: dict(np.load(v)) for k, v in controls.items()}
        cres = {k: analyse(e, 'role', nboot, rng, files=True) for k, e in cev.items()}
        out['controls'] = {'test': test(cres), 'samples': {k: {'records': records(cev[k]), 'role': summary(r)}
                                                           for k, r in cres.items()},
                           'pooled': pooled(cres, 'role')}
    return out


def lheCheck(path, nmax=None):
    """Largest |p(W) - sum of its daughters| / E(W) over the W bosons of the first nmax events of an LHE file."""
    worst, n = 0.0, 0
    with gzip.open(path, 'rt') as f:
        block = None
        for line in f:
            if line.startswith('<event') and '</event' not in line:
                block = []
            elif line.startswith('</event>'):
                block = [ln for ln in block if ln.strip() and not ln.lstrip().startswith(('#', '<'))]
                nup = int(block[0].split()[0])
                parts = [ln.split() for ln in block[1:1 + nup]]
                for i, p in enumerate(parts):
                    if abs(int(p[0])) == 24:
                        dau = [q for q in parts if int(q[2]) == i + 1]
                        mom = np.array([float(x) for x in p[6:10]])
                        s = sum(np.array([float(x) for x in q[6:10]]) for q in dau)
                        worst = max(worst, float(np.abs(mom - s).max() / mom[3]))
                n += 1
                block = None
                if nmax and n >= nmax:
                    break
            elif block is not None:
                block.append(line)
    return {'events': n, 'max_rel_diff': worst}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('events', 'records', 'report', 'lhe'))
    ap.add_argument('out')
    ap.add_argument('inputs', nargs='*')
    ap.add_argument('--control', action='append', default=[])
    ap.add_argument('--boot', type=int, default=200)
    ap.add_argument('--epsilon', type=float, default=0.02)
    ap.add_argument('--n', type=int)
    a = ap.parse_args()
    if a.mode == 'events':
        return np.savez(a.out, **sampleEvents(a.inputs))
    if a.mode == 'records':
        for p in [a.out] + a.inputs:
            print(p, json.dumps(records(np.load(p))))
        return
    if a.mode == 'lhe':
        return print(json.dumps(lheCheck(a.out, a.n)))
    res = report(dict(s.split('=', 1) for s in a.inputs), dict(s.split('=', 1) for s in a.control), a.boot,
                 a.epsilon)
    with open(a.out, 'w') as f:
        json.dump(res, f, indent=1)


if __name__ == '__main__':
    main()
