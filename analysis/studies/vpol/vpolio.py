"""Per-jet records from vpolgen ntuples (generator level): truth decay angles of the hadronic V a jet is matched to,
the jet's E1C estimators (bvana.polar) about several axes and for several particle sets, and recoil objects.

Environment: mambaforge dev. Usage: python make_records.py (or import records()).
A jet is matched to the hadronic V closest in Delta R (< 0.6); 'contained' = both decay quarks within Delta R 0.8 of
the jet. The column prefixes of AXES name the axis only ('truth_all_*' = the jet's particles about the true V
direction), never the partons; axis-free estimators (the charge sum Qz) are identical for every prefix. Jets with pt > PT_MIN are kept, matched or not (non-boson jets of signal samples, and background jets).
"""
import sys

import awkward as ak
import numpy as np
import uproot

from bvana import polar, spin

SIN2_MG = 0.22263          # MadGraph sm: 1 - (mW/mZ)^2 with mW 80.399, mZ 91.1876 (param card)
PT_MIN = 200.0
AXES = ('truth', 'jet', 'sd', 'wta')
SETS = ('all', 'sd', 'charged')
KAPPAS = (0.0, 0.5, 1.0)


def deltaR(eta1, phi1, eta2, phi2):
    dphi = (phi1 - phi2 + np.pi) % (2 * np.pi) - np.pi
    return np.hypot(eta1 - eta2, dphi)


def records(files, maxJets=2):
    ev = uproot.concatenate([f + ':Events' for f in files], library='ak')
    nEv = len(ev)
    # one row per (event, jet) for the leading maxJets jets above PT_MIN
    jpt = ev.Jet_pt
    jidx = ak.local_index(jpt)
    keep = (jpt > PT_MIN) & (jidx < maxJets)
    evIdx = ak.broadcast_arrays(np.arange(nEv), jpt)[0]
    flat = lambda a: ak.to_numpy(ak.flatten(a[keep]))
    rows = {'event': flat(evIdx), 'jetIdx': flat(jidx), 'weight': flat(ak.broadcast_arrays(ev.weight, jpt)[0])}
    rows['PSWeight'] = ak.to_numpy(ev.PSWeight)[rows['event']]   # (n, nVariations), names in the sample's Meta
    for k in ('pt', 'eta', 'phi', 'mass', 'sdPt', 'sdEta', 'sdPhi', 'sdMass', 'wtaEta', 'wtaPhi', 'nConst'):
        rows['jet_' + k] = flat(ev['Jet_' + k])
    n = len(rows['event'])

    # truth: hadronic V (kind 0) closest to the jet
    had = ev.Truth_kind == 0
    V = {k: ev['Truth_' + k][had] for k in ('id', 'pt', 'eta', 'phi', 'mass', 'd1Id', 'd1Pt', 'd1Eta', 'd1Phi',
                                            'd1Mass', 'd2Pt', 'd2Eta', 'd2Phi', 'd2Mass')}
    e = rows['event']
    nMax = max(int(ak.max(ak.num(V['pt']))) if nEv else 0, 1)
    grid = {k: ak.to_numpy(ak.fill_none(ak.pad_none(a, nMax, clip=True), np.nan)) for k, a in V.items()}
    d = deltaR(rows['jet_eta'][:, None], rows['jet_phi'][:, None], grid['eta'][e], grid['phi'][e])
    d = np.where(np.isnan(d), np.inf, d)
    iV = np.argmin(d, axis=1)
    dr = d[np.arange(n), iV]
    matched = dr < 0.6
    rows['matched'] = matched
    rows['dRV'] = dr
    for k, a in grid.items():
        rows['V_' + k] = np.where(matched, a[e, iV], 0.0)
    vt = (rows['V_pt'], rows['V_eta'], rows['V_phi'], rows['V_mass'])
    ft = (rows['V_d1Pt'], rows['V_d1Eta'], rows['V_d1Phi'], rows['V_d1Mass'])
    safe = lambda t: tuple(np.where(matched, x, dflt) for x, dflt in zip(t, (100.0, 0.0, 0.0, 80.0)))
    th, ph = spin.helicityAngles(safe(vt), safe(ft))
    rows['cosTheta'], rows['phiStar'], rows['thetaStar'] = np.cos(th), ph, th
    Af = np.array([spin.asymmetryParameter(abs(int(q)), int(v), SIN2_MG) if m else 0.0
                   for q, v, m in zip(rows['V_d1Id'], rows['V_id'], matched)])
    rows['pMinus'] = (1 + Af) / 2
    rows['contained'] = matched & (deltaR(rows['jet_eta'], rows['jet_phi'], rows['V_d1Eta'], rows['V_d1Phi']) < 0.8) & \
        (deltaR(rows['jet_eta'], rows['jet_phi'], rows['V_d2Eta'], rows['V_d2Phi']) < 0.8)

    # nearest b quark from a top decay (tt samples): a W jet that also contains the b is a top jet
    tops = ev.Truth_kind == 3
    beta = ak.to_numpy(ak.fill_none(ak.pad_none(ev.Truth_d1Eta[tops], 2, clip=True), np.nan))[e]
    bphi = ak.to_numpy(ak.fill_none(ak.pad_none(ev.Truth_d1Phi[tops], 2, clip=True), np.nan))[e]
    db = deltaR(rows['jet_eta'][:, None], rows['jet_phi'][:, None], beta, bphi)
    rows['dRb'] = np.min(np.where(np.isnan(db), np.inf, db), axis=1)

    for k, v in recoilObject(ev).items():
        rows[k] = v[e]

    # constituents of the kept jets
    cnt = ev.Jet_nConst
    perJetConst = {k: ak.unflatten(ev['Const_' + k], ak.flatten(cnt), axis=1)
                   for k in ('pt', 'eta', 'phi', 'e', 'charge3', 'inSD')}
    C = {k: v[keep] for k, v in perJetConst.items()}
    nC = ak.to_numpy(ak.flatten(ak.num(C['pt'], axis=2)))
    cf = {k: ak.to_numpy(ak.flatten(v, axis=None)).astype(float) for k, v in C.items()}
    owner = np.repeat(np.arange(n), nC)
    px, py = cf['pt'] * np.cos(cf['phi']), cf['pt'] * np.sin(cf['phi'])
    pz = cf['pt'] * np.sinh(cf['eta'])
    q = cf['charge3'] / 3.0
    axes = {'jet': (rows['jet_pt'], rows['jet_eta'], rows['jet_phi']),
            'sd': (rows['jet_sdPt'], rows['jet_sdEta'], rows['jet_sdPhi']),
            'wta': (rows['jet_pt'], rows['jet_wtaEta'], rows['jet_wtaPhi']),
            'truth': tuple(np.where(matched, a, b) for a, b in zip(vt[:3], (rows['jet_pt'], rows['jet_eta'],
                                                                              rows['jet_phi'])))}
    masks = {'all': np.ones(len(q), bool), 'sd': cf['inSD'] > 0, 'charged': q != 0}
    for ax in AXES:
        theta, phi = polar.labCoordinates(*(a[owner] for a in axes[ax]), px, py, pz)
        for st in SETS:
            m = masks[st]
            off = np.concatenate([[0], np.cumsum(np.bincount(owner[m], minlength=n))])
            z = cf['e'][m]
            qs = q[m] if st != 'sd' else None
            g = _withEmpty(z, theta[m], phi[m], qs, off, n)
            for k, v in g.items():
                rows['%s_%s_%s' % (ax, st, k)] = v
            if st == 'all':
                for kap in KAPPAS:
                    gq = _withEmpty(z, theta[m], phi[m], q[m], off, n, kappa=kap)
                    for k in polar.CHARGE_ESTIMATORS:
                        rows['%s_%s_k%g_%s' % (ax, st, kap, k)] = gq[k]
    return rows


def _withEmpty(z, theta, phi, q, off, n, kappa=1.0):
    """jetEstimators for jets given by offsets `off`, NaN for jets without particles."""
    nonEmpty = np.diff(off) > 0
    idx = np.flatnonzero(nonEmpty)
    off2 = np.concatenate([[0], np.cumsum(np.diff(off)[nonEmpty])])
    g = polar.jetEstimators(z, theta, phi, q, kappa=kappa, offsets=off2)
    out = {}
    for k, v in g.items():
        full = np.full(n, np.nan, dtype=v.dtype)
        full[idx] = v
        out[k] = full
    return out


def truthRecords(files):
    """One row per hadronic V of every event (no selection): kinematics, fermion helicity angles, pMinus, and the
    event's other truth objects (for channel selections at generator level)."""
    ev = uproot.concatenate([f + ':Events' for f in files], library='ak')
    had = ev.Truth_kind == 0
    flat = lambda a: ak.to_numpy(ak.flatten(a[had]))
    rows = {'event': flat(ak.broadcast_arrays(np.arange(len(ev)), ev.Truth_kind)[0]),
            'weight': flat(ak.broadcast_arrays(ev.weight, ev.Truth_kind)[0])}
    for k in ('id', 'pt', 'eta', 'phi', 'mass', 'd1Id', 'd1Pt', 'd1Eta', 'd1Phi', 'd1Mass', 'd2Pt', 'd2Eta', 'd2Phi',
              'd2Mass'):
        rows['V_' + k] = flat(ev['Truth_' + k])
    th, ph = spin.helicityAngles((rows['V_pt'], rows['V_eta'], rows['V_phi'], rows['V_mass']),
                                 (rows['V_d1Pt'], rows['V_d1Eta'], rows['V_d1Phi'], rows['V_d1Mass']))
    rows['cosTheta'], rows['phiStar'], rows['thetaStar'] = np.cos(th), ph, th
    rows['pMinus'] = (1 + np.array([spin.asymmetryParameter(abs(int(q)), int(v), SIN2_MG)
                                    for q, v in zip(rows['V_d1Id'], rows['V_id'])])) / 2
    rows['dRqq'] = deltaR(rows['V_d1Eta'], rows['V_d1Phi'], rows['V_d2Eta'], rows['V_d2Phi'])
    for k, v in recoilObject(ev).items():
        rows[k] = v[rows['event']]
    return rows


def recoilObject(ev):
    """Per event: the tagging (recoil) object, the leading leptonic boson or hard photon if any, else the leading
    other non-hadronic-V truth object: rec_id, rec_kind, rec_pt, rec_eta, rec_phi, rec_mass, and its decay fermion
    rec_d1* (pdgId > 0; zero if none)."""
    other = ev.Truth_kind != 0
    tagLike = (ev.Truth_kind == 1) | (ev.Truth_kind == 2)
    order = ak.argsort(ev.Truth_pt + 1e6 * tagLike, ascending=False)
    return {'rec_' + k: ak.to_numpy(ak.fill_none(ak.pad_none(ev['Truth_' + k][order][other[order]], 1)[:, 0], 0))
            for k in ('id', 'kind', 'pt', 'eta', 'phi', 'mass', 'd1Id', 'd1Pt', 'd1Eta', 'd1Phi', 'd1Mass')}


def eventTruth(files):
    """Per event: the other (non-hadronic-V) truth objects, as awkward arrays (for generator-level selections)."""
    ev = uproot.concatenate([f + ':Events' for f in files], library='ak')
    return ev[[k for k in ev.fields if k.startswith('Truth_')] + ['weight']]


MAX_BAD_FRACTION = 1e-3
TT_KEYS = ('pt', 'eta', 'phi', 'mass', 'id', 'd1Id', 'd1Pt', 'd1Eta', 'd1Phi', 'd1Mass', 'd2Id', 'd2Pt', 'd2Eta',
           'd2Phi', 'd2Mass')


def ttRecords(files):
    """One row per tt l+jets event (exactly one hadronic and one leptonic W, two tops; events whose W does not equal its
    two decay products are dropped, at most MAX_BAD_FRACTION of them), no other selection: for the
    hadronic W (Wh_), leptonic W (Wl_) and their tops (th_, tl_; d1 = b): kinematics and decay products (d1 = the
    fermion, pdgId > 0), and the fermion helicity angles of both W: lab helicity frame (cosTheta, phiStar), z along the W
in the tt rest frame (cosThetaTT, phiTT) and in its top's rest frame (cosThetaTop, phiTop). 'event' indexes the
    same concatenation of `files` as records() and truthRecords()."""
    ev = uproot.concatenate([f + ':Events' for f in files], filter_name=['weight', 'PSWeight', 'Truth_*'],
                            library='ak')
    k = ev.Truth_kind
    ok = (ak.sum(k == 0, axis=1) == 1) & (ak.sum(k == 1, axis=1) == 1) & (ak.sum(k == 3, axis=1) == 2)
    idx = np.flatnonzero(ak.to_numpy(ok))
    ev = ev[ok]
    k = ev.Truth_kind
    sHad = ak.to_numpy(np.sign(ak.flatten(ev.Truth_id[k == 0])))
    topSign = np.sign(ev.Truth_id)
    pick = {'Wh': k == 0, 'Wl': k == 1, 'th': (k == 3) & (topSign == sHad[:, None]),
            'tl': (k == 3) & (topSign == -sHad[:, None])}
    rows = {'event': idx, 'weight': ak.to_numpy(ev.weight), 'PSWeight': ak.to_numpy(ev.PSWeight)}
    for name, m in pick.items():
        for key in TT_KEYS:
            rows['%s_%s' % (name, key)] = ak.to_numpy(ak.flatten(ev['Truth_' + key][m])).astype(np.float64)
    P = {name: spin.p4(*(rows['%s_%s' % (name, x)] for x in ('pt', 'eta', 'phi', 'mass')))
         for name in ('Wh', 'Wl', 'th', 'tl')}
    ttbar = P['th'] + P['tl']
    for W, top in (('Wh', 'th'), ('Wl', 'tl')):
        f = spin.p4(*(rows['%s_d1%s' % (W, x)] for x in ('Pt', 'Eta', 'Phi', 'Mass')))
        fb = spin.p4(*(rows['%s_d2%s' % (W, x)] for x in ('Pt', 'Eta', 'Phi', 'Mass')))
        # helicity angles are meaningless unless the decay products sum to the boson (float32 storage); a broken truth
        # record fails many events, which MAX_BAD_FRACTION turns into an error
        bad = np.abs(P[W] - f - fb).max(axis=0) > 1e-3 * P[W][0]
        if bad.mean() > MAX_BAD_FRACTION:
            raise ValueError('%s: %d of %d events with W != d1 + d2' % (W, bad.sum(), bad.size))
        badAll = bad if W == 'Wh' else badAll | bad
        th, ph = spin.helicityAnglesP4(P[W], f)
        rows[W + '_cosTheta'], rows[W + '_phiStar'] = np.cos(th), ph
        # helicity frames of MadGraph's polarized decays (tt rest frame) and of the top decay (top rest frame)
        th, ph = spin.helicityAnglesP4(P[W], f, ttbar)
        rows[W + '_cosThetaTT'], rows[W + '_phiTT'] = np.cos(th), ph
        th, ph = spin.helicityAnglesP4(P[W], f, P[top])
        rows[W + '_cosThetaTop'], rows[W + '_phiTop'] = np.cos(th), ph
    if badAll.any():
        print('vpolio.ttRecords: %d of %d events dropped (W != d1 + d2)' % (badAll.sum(), badAll.size), file=sys.stderr)
        rows = {k: v[~badAll] for k, v in rows.items()}
    return rows
