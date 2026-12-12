"""Generator-level records beyond the AK8 E1C records, from the ntuple branches AK4_*, Part_*, BHad_* and Const_sub2/3
(vpolgen and vpolhepmc since 2026-12-05): the AK4 jets (resolved category), wide-region and two-subjet E1C variants and
nearby-jet observables of the AK8 jets, and the merged-top (three-subjet) records.

Environment: LCG_109 view or coffea container (uproot, awkward, numpy; PYTHONPATH with analysis and this directory).
Used by slim_records.py on the template workers. The prompt lepton is removed by a Delta R match (vpolntuple.h
fillAK4: the closest final lepton of the same pdgId within 0.4 of the truth lepton), which can miss it; a match by
ancestry would be exact. 'event' indexes the concatenation of `files`, as vpolio.records;
the AK8 functions return arrays row-aligned with make_variants.jetConstituents(files).
"""
import awkward as ak
import numpy as np
import uproot

from bvana import polar
import make_variants
import vpolio

MW = 80.4
B_PT_MIN = 5.0                 # B hadrons used for b tagging
NEAR_PT_MIN = 30.0             # AK4 jets that count as other jets near an AK8 jet
RADII = (0.8, 1.0, 1.2, 1.5)   # geometric regions about the AK8 axis
R_MAX = max(RADII)
PAIRS = [(0, 1), (0, 2), (1, 2)]


def dR(eta1, phi1, eta2, phi2):
    return np.hypot(eta1 - eta2, (phi1 - phi2 + np.pi) % (2 * np.pi) - np.pi)


def _events(files, fields):
    return uproot.concatenate([f + ':Events' for f in files], fields, library='ak')


def ak4Records(files):
    """One row per AK4 jet: event, idx (pT order), kinematics, q05, nConst, nB (B hadrons with pT > B_PT_MIN within
    Delta R 0.4)."""
    ev = _events(files, ['AK4_pt', 'AK4_eta', 'AK4_phi', 'AK4_mass', 'AK4_q05', 'AK4_nConst', 'BHad_pt', 'BHad_eta',
                         'BHad_phi'])
    b = ev.BHad_pt > B_PT_MIN
    pair = ak.cartesian({'j': ak.zip({'eta': ev.AK4_eta, 'phi': ev.AK4_phi}),
                         'b': ak.zip({'eta': ev.BHad_eta[b], 'phi': ev.BHad_phi[b]})}, nested=True)
    d = dR(pair.j.eta, pair.j.phi, pair.b.eta, pair.b.phi)
    nB = ak.sum(d < 0.4, axis=2)
    out = {'event': ak.to_numpy(ak.flatten(ak.broadcast_arrays(np.arange(len(ev)), ev.AK4_pt)[0])),
           'idx': ak.to_numpy(ak.flatten(ak.local_index(ev.AK4_pt))), 'nB': ak.to_numpy(ak.flatten(nB))}
    for k in ('pt', 'eta', 'phi', 'mass', 'q05', 'nConst'):
        out[k] = ak.to_numpy(ak.flatten(ev['AK4_' + k]))
    return out


def _subjets(c, label, n, nSub):
    """Four-vectors (n, nSub, 4: E, px, py, pz) of the subjets given by the constituent labels."""
    P = np.zeros((n, nSub, 4))
    ok = label >= 0
    for k, comp in enumerate(('e', 'px', 'py', 'pz')):
        np.add.at(P[..., k], (c['owner'][ok], label[ok]), c[comp][ok])
    return P


def _mass2(P):
    return P[..., 0] ** 2 - P[..., 1] ** 2 - P[..., 2] ** 2 - P[..., 3] ** 2


def _mass(P):
    return np.sqrt(np.clip(_mass2(P), 0, None))


def _etaPhiPt(P):
    pt = np.hypot(P[..., 1], P[..., 2])
    return np.arcsinh(P[..., 3] / np.where(pt > 0, pt, 1e-9)), np.arctan2(P[..., 2], P[..., 1]), pt


def _jetNormalised(g, scale):
    """Estimators with z normalised to the AK8 jet energy instead of the summed energy of the particles used:
    z -> z * scale, so M1, M2 and D scale by `scale`, s2 = M1^2/M2 by `scale`, sD = D sqrt(s2) by scale^1.5, and the
    M2-normalised alignment is unchanged."""
    out = dict(g)
    for k in ('D_cos', 'D_sin'):
        out[k] = g[k] * scale
    for k in ('sDcos', 'sDsin'):
        out[k] = g[k] * scale ** 1.5
    out['P2'] = 1 - 1.5 * g['s2'] * scale
    return out


def subjetLabels(files):
    """Const_sub2 and Const_sub3 of the constituents in make_variants.jetConstituents order."""
    ev = _events(files, ['Jet_pt', 'Jet_nConst', 'Const_sub2', 'Const_sub3'])
    keep = (ev.Jet_pt > vpolio.PT_MIN) & (ak.local_index(ev.Jet_pt) < 2)
    nC = ak.flatten(ev.Jet_nConst)
    return [ak.to_numpy(ak.flatten(ak.unflatten(ev['Const_sub%d' % k], nC, axis=1)[keep], axis=None)) for k in (2, 3)]


def ak8Variants(files, rows, c, ak4):
    """Per AK8 row: E1C estimators of geometric regions (R in RADII; z normalised to the region's energy, 'R<r>', and
    to the AK8 jet energy, 'R<r>jn'), of an event-adaptive region (out to 0.4 before the nearest other AK4 jet,
    0.8 <= R <= 1.5, 'Rad'), of the two exclusive kT subjets as the two quarks ('decl2', with subjet charges kappa 0.5),
    and the nearby AK4 jets (pT > NEAR_PT_MIN)."""
    n = len(rows['event'])
    o = c['owner']
    sub2, _ = subjetLabels(files)
    s = lambda v, idx=o: np.bincount(idx, weights=v, minlength=n)
    Ejet = s(c['e'])
    P = np.sqrt(s(c['px']) ** 2 + s(c['py']) ** 2 + s(c['pz']) ** 2)
    mOverE, beta = polar.massOverE(Ejet ** 2 - P ** 2, Ejet), P / Ejet
    out = {}

    def put(name, g, keys):
        for k in keys:
            out['%s__%s' % (name, k)] = g[k].astype(np.float32)

    # nearby AK4 jets: Delta R of every AK4 jet of the row's event to the AK8 axis
    first = np.searchsorted(ak4['event'], rows['event'])
    cnt = np.searchsorted(ak4['event'], rows['event'], side='right') - first
    jr = np.repeat(np.arange(n), cnt)
    ji = np.concatenate([np.arange(a, a + m) for a, m in zip(first, cnt)]) if n else np.zeros(0, int)
    d4 = dR(rows['eta'][jr], rows['phi'][jr], ak4['eta'][ji], ak4['phi'][ji])
    hard = ak4['pt'][ji] > NEAR_PT_MIN
    outside = hard & (d4 > 0.8)
    out['near__nInside'] = np.bincount(jr[hard & (d4 < 0.8)], minlength=n).astype(np.int16)
    out['near__nRing'] = np.bincount(jr[outside & (d4 < 1.5)], minlength=n).astype(np.int16)
    dmin = np.full(n, np.inf)
    np.minimum.at(dmin, jr[outside], d4[outside])
    out['near__dRmin'] = dmin.astype(np.float32)
    ptNear = np.zeros(n)
    sel = outside & (d4 == dmin[jr])
    ptNear[jr[sel]] = ak4['pt'][ji][sel]
    out['near__ptNearest'] = ptNear.astype(np.float32)
    rAd = np.clip(dmin - 0.4, 0.8, R_MAX)
    out['Rad__R'] = rAd.astype(np.float32)

    # event particles within R_MAX of the AK8 axis, without the prompt lepton
    ev = _events(files, ['Part_pt', 'Part_eta', 'Part_phi', 'Part_e', 'Part_lep'])
    eIdx = rows['event']
    cnts = ak.to_numpy(ak.num(ev.Part_pt))[eIdx]
    pr = np.repeat(np.arange(n), cnts)
    flat = {k: ak.to_numpy(ak.flatten(ev['Part_' + k][eIdx])) for k in ('pt', 'eta', 'phi', 'e', 'lep')}
    d = dR(rows['eta'][pr], rows['phi'][pr], flat['eta'], flat['phi'])
    m = (d < R_MAX) & (flat['lep'] == 0)
    p = {k: v[m] for k, v in flat.items()}
    p['owner'], d = pr[m], d[m]
    p['px'], p['py'] = p['pt'] * np.cos(p['phi']), p['pt'] * np.sin(p['phi'])
    p['pz'] = p['pt'] * np.sinh(p['eta'])
    th, ph = polar.labCoordinates(rows['pt'][p['owner']], rows['eta'][p['owner']], rows['phi'][p['owner']],
                                  p['px'], p['py'], p['pz'])
    for r in RADII:
        inR = d < r
        g = make_variants.estimators(p, n, inR, p['e'], th, ph)
        put('R%02d' % round(10 * r), g, make_variants.EVEN)
        put('R%02djn' % round(10 * r), _jetNormalised(g, s(p['e'] * inR, p['owner']) / Ejet), make_variants.EVEN)
    put('Rad', make_variants.estimators(p, n, d < rAd[p['owner']], p['e'], th, ph), make_variants.EVEN)
    th3, ph3 = polar.labCoordinates(rows['pt'][o], rows['eta'][o], rows['phi'][o], c['px'], c['py'], c['pz'])
    for name, sel in (('E3dchjn', c['q'] != 0), ('E3dpt1jn', c['pt'] > 1.0)):
        g = make_variants.estimators(c, n, sel, c['e'], th3, ph3)
        put(name, _jetNormalised(g, s(c['e'] * sel) / Ejet), make_variants.EVEN)

    # two exclusive kT subjets as the quark directions
    S = _subjets(c, sub2, n, 2)
    q = c['q'] * np.sqrt(c['e'] / np.maximum(S[o, sub2.clip(0), 0], 1e-9))
    Q = np.zeros((n, 2))
    np.add.at(Q, (o[sub2 >= 0], sub2[sub2 >= 0]), q[sub2 >= 0])
    sEta, sPhi, sPt = _etaPhiPt(S)
    sub = {'e': S[..., 0].ravel(), 'px': S[..., 1].ravel(), 'py': S[..., 2].ravel(), 'pz': S[..., 3].ravel(),
           'owner': np.repeat(np.arange(n), 2), 'q': Q.ravel()}
    sth, sph = polar.labCoordinates(rows['pt'][sub['owner']], rows['eta'][sub['owner']], rows['phi'][sub['owner']],
                                    sub['px'], sub['py'], sub['pz'])
    ok = sub['e'] > 0
    put('decl2', make_variants.estimators(sub, n, ok, sub['e'], sth, sph, mOverE=mOverE, beta=beta),
        make_variants.EVEN + make_variants.EXACT)
    put('decl2Q', make_variants.estimators(sub, n, ok, sub['e'], sth, sph, charge=sub['q'], kappa=0.0),
        polar.CHARGE_ESTIMATORS)
    out['decl2__dR12'] = dR(sEta[:, 0], sPhi[:, 0], sEta[:, 1], sPhi[:, 1]).astype(np.float32)
    out['decl2__zMin'] = (S[..., 0].min(axis=1) / np.maximum(S[..., 0].sum(axis=1), 1e-9)).astype(np.float32)
    out['jet_E'] = Ejet.astype(np.float32)
    return out


def mergedVariants(files, rows, c, tt):
    """Per AK8 row: the three exclusive kT subjets (Const_sub3), the W candidate pair (mass closest to M_W, 'mass'; the
    pair without the subjet closest to the true hadronic-side b, 'bTruth'), its mass, pT, whether it matches the two W
    quarks (Delta R < 0.3 each), its E1C estimators about the pair axis (energy and charge kappa 0.5), the three-subjet
    mass and the truth-merged flag (hadronic top within 0.6 and its three quarks within 0.8)."""
    n = len(rows['event'])
    o = c['owner']
    _, sub3 = subjetLabels(files)
    P = _subjets(c, sub3, n, 3)
    out = {'m3': _mass(P.sum(axis=1)).astype(np.float32)}
    pos = np.searchsorted(tt['event'], rows['event'])
    pos = np.minimum(pos, max(len(tt['event']) - 1, 0))
    has = (len(tt['event']) > 0) & (tt['event'][pos] == rows['event'])
    T = lambda k: np.where(has, tt[k][pos], np.nan)
    merged = has & (dR(rows['eta'], rows['phi'], T('th_eta'), T('th_phi')) < 0.6)
    for qk in ('th_d1', 'Wh_d1', 'Wh_d2'):
        merged &= dR(rows['eta'], rows['phi'], T(qk + 'Eta'), T(qk + 'Phi')) < 0.8
    out['truthMerged'] = merged
    seta, sphi, _ = _etaPhiPt(P)
    pairMass = np.stack([_mass(P[:, i] + P[:, j]) for i, j in PAIRS], axis=1)
    dRb = dR(seta, sphi, T('th_d1Eta')[:, None], T('th_d1Phi')[:, None])
    choice = {'mass': np.argmin(np.abs(pairMass - MW), axis=1),
              'bTruth': 2 - np.argmin(np.where(np.isnan(dRb), np.inf, dRb), axis=1)}   # pair without subjet s: 2 - s
    q1 = dR(seta, sphi, T('Wh_d1Eta')[:, None], T('Wh_d1Phi')[:, None])
    q2 = dR(seta, sphi, T('Wh_d2Eta')[:, None], T('Wh_d2Phi')[:, None])
    r = np.arange(n)
    for name, ch in choice.items():
        i = np.array([PAIRS[k][0] for k in ch], dtype=int)
        j = np.array([PAIRS[k][1] for k in ch], dtype=int)
        W = P[r, i] + P[r, j]
        weta, wphi, wpt = _etaPhiPt(W)
        out['%s_mass' % name] = _mass(W).astype(np.float32)
        out['%s_pt' % name] = wpt.astype(np.float32)
        out['%s_correct' % name] = ((q1[r, i] < 0.3) & (q2[r, j] < 0.3)) | ((q1[r, j] < 0.3) & (q2[r, i] < 0.3))
        inW = (sub3 == i[o]) | (sub3 == j[o])
        th, ph = polar.labCoordinates(wpt[o], weta[o], wphi[o], c['px'], c['py'], c['pz'])
        Pw = np.linalg.norm(W[:, 1:], axis=1)
        E = np.where(W[:, 0] > 0, W[:, 0], 1.0)
        g = make_variants.estimators(c, n, inW, c['e'], th, ph, mOverE=polar.massOverE(_mass2(W), E), beta=Pw / E)
        gq = make_variants.estimators(c, n, inW, c['e'], th, ph, charge=c['q'], kappa=0.5)
        for k in make_variants.EVEN + make_variants.EXACT:
            out['%s__%s' % (name, k)] = g[k].astype(np.float32)
        for k in polar.CHARGE_ESTIMATORS:
            out['%s__Q_%s' % (name, k)] = gq[k].astype(np.float32)
    return out
