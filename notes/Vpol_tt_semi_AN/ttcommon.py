"""Shared tt l+jets definitions of the Vpol_tt_semi AN scripts: hadronic-W jets joined with the event-level truth
(vpolio.ttRecords), the true harmonics of both W, and the generator-level leptonic-W reconstruction.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis).
"""
import os

import numpy as np

import vpolcommon as vc
from bvana import joint, neutrino, spin

LUMI = 100.0          # fb^-1: projections are quoted per 100 fb^-1 (statistical sigma scales as 1/sqrt(L))
vc.LUMI = LUMI        # the event weights of vpolcommon.load are per vc.LUMI
MT = 172.5            # top mass of the simulation (MadGraph sm param card)
MW = 80.399           # W mass of the MadGraph sm param card
PT_RANGE = (200.0, 450.0)
SAMPLES = {'nominal': 'TTsemi', 'reseed': 'TTsemi_reseed', 'CP5-CR2': 'TTsemi_CP5CR2', 'Herwig 7': 'TTsemi_Herwig'}


def loadTT(sample):
    """Event-level tt truth (vpolio.ttRecords) with 'w' (events per vc.LUMI), or None."""
    p = vc.fetch(sample + '_tt.npz')
    if not os.path.exists(p):
        return None
    with np.load(p) as f:
        d = {k: f[k] for k in f.files}
    vc.release(p)
    m = vc.meta(sample)
    d['w'] = np.full(len(d['event']), m['sigma_pb'] * 1e3 * vc.LUMI / m['nEvents'])
    return d


def loadLHE(sample):
    p = vc.fetch(sample + '_lhe.npz')
    with np.load(p) as f:
        d = {k: f[k] for k in f.files}
    vc.release(p)
    return d


def loadJets(sample, variants=True):
    """Hadronic-W jets (vc.bosonJets 'TTsemi': matched, b outside) with pT in PT_RANGE, |eta| < 2.4 (true W pT, as the
    Vpol AN), joined with the event-level truth (prefix tt_) and the estimator variants."""
    d = vc.loadSample(sample)
    if variants:
        mergeAligned(d, sample)
    t = loadTT(sample)
    k = vc.bosonJets('TTsemi', d) & (d['V_pt'] >= PT_RANGE[0]) & (d['V_pt'] < PT_RANGE[1]) & \
        (np.abs(d['V_eta']) < 2.4)
    d = {key: x[k] for key, x in d.items()}
    pos = np.searchsorted(t['event'], d['event'])
    ok = (pos < len(t['event'])) & (t['event'][np.minimum(pos, len(t['event']) - 1)] == d['event'])
    d = {key: x[ok] for key, x in d.items()}
    for key, x in t.items():
        if key not in ('event', 'w'):
            d['tt_' + key] = x[pos[ok]]
    return d


def p4(d, prefix):
    return spin.p4(d[prefix + 'pt'], d[prefix + 'eta'], d[prefix + 'phi'], d[prefix + 'mass']) if prefix + 'pt' in d \
        else spin.p4(d[prefix + 'Pt'], d[prefix + 'Eta'], d[prefix + 'Phi'], d[prefix + 'Mass'])


def leptonicSide(d, prefix='tt_'):
    """Lepton, neutrino and b four-vectors (4, n) of the leptonic top, and whether the fermion (d1) is the neutrino."""
    nuIsF = np.isin(np.abs(d[prefix + 'Wl_d1Id']), (12, 14, 16))
    f, fb = p4(d, prefix + 'Wl_d1'), p4(d, prefix + 'Wl_d2')
    nu, lep = np.where(nuIsF, f, fb), np.where(nuIsF, fb, f)
    return lep, nu, p4(d, prefix + 'tl_d1'), nuIsF


def anglesOf(W, f):
    """Helicity angles (theta, phi) of four-vector f in the rest frame of W (both (E, px, py, pz))."""
    pt = np.hypot(W[1], W[2])
    eta = np.arcsinh(W[3] / pt)
    phi = np.arctan2(W[2], W[1])
    m = np.sqrt(np.clip(W[0] ** 2 - W[1] ** 2 - W[2] ** 2 - W[3] ** 2, 0, None))
    fpt = np.hypot(f[1], f[2])
    return spin.helicityAngles((pt, eta, phi, m), (fpt, np.arcsinh(f[3] / fpt), np.arctan2(f[2], f[1]),
                                                     np.zeros_like(fpt)))


def leptonicAngles(d, method, prefix='tt_'):
    """Fermion helicity angles of the leptonic W, true ('true') or with the neutrino p_z from the W-mass constraint
    and the true neutrino p_T ('small', 'top': bvana.neutrino.choose)."""
    lep, nu, b, nuIsF = leptonicSide(d, prefix)
    if method == 'true':
        nr = nu
    else:
        pz = neutrino.choose(lep, nu[1], nu[2], method, b=b, mTop=MT, mW=MW)
        nr = neutrino.p4(nu[1], nu[2], pz)
    return anglesOf(lep + nr, np.where(nuIsF, nr, lep))


def dual(theta, phi):
    """Dual functions f_a (9, n) of a W decay (pMinus = 1)."""
    return joint.dualFunctions(theta, phi, 1.0)


MU_PT, EL_PT = 27.0, 33.0     # offline lepton thresholds of the detector-level selection (Wmunu, Wenu channels)
WINDOW = (65.0, 105.0)        # soft-drop mass window


def mergeAligned(d, sample):
    """Adds the row-aligned records of the jets to d: the estimator variants, and where they exist (generator records v2)
    the wide-region/two-subjet variants (_wide) and the three-subjet records (_top3, keys prefixed top3_)."""
    for kind, prefix in (('variants', ''), ('wide', ''), ('top3', 'top3_')):
        v = vc.loadSample(sample, kind)
        if v is None:
            if kind == 'variants':
                raise FileNotFoundError('%s: no variants records' % sample)
            continue
        if not (np.array_equal(v['event'], d['event']) and np.array_equal(v['jetIdx'], d['jetIdx'])):
            raise ValueError('%s: %s rows not aligned with the jets' % (sample, kind))
        d.update({prefix + k: x for k, x in v.items() if k not in ('event', 'jetIdx', 'w')})


def loadAllJets(sample, variants=True):
    """All recorded jets (the two leading AK8 jets with pT > vpolio.PT_MIN) joined with the event-level truth (prefix
    tt_) and, optionally, the estimator variants; events without tt truth are dropped."""
    d = vc.loadSample(sample)
    if variants:
        mergeAligned(d, sample)
    t = loadTT(sample)
    pos = np.searchsorted(t['event'], d['event'])
    ok = (pos < len(t['event'])) & (t['event'][np.minimum(pos, len(t['event']) - 1)] == d['event'])
    d = {key: x[ok] for key, x in d.items()}
    for key, x in t.items():
        if key not in ('event', 'w'):
            d['tt_' + key] = x[pos[ok]]
    return d


def genSelection(d, choice='leading', window=True):
    """Generator-level selection mirroring the detector-level one (rows of loadAllJets): one charged lepton (muon
    pT > MU_PT, |eta| < 2.4; electron pT > EL_PT, |eta| < 2.5 outside 1.4442-1.566); the candidate AK8 jet with
    pT > 200 GeV, |eta| < 2.4, Delta R > 0.8 from the lepton: the leading such jet ('leading') or the leading one with no
    top-decay b quark within Delta R 0.8 ('bveto'); a top-decay b quark with pT > 30 GeV, |eta| < 2.5 outside the jet
    (the b tag, efficiency not modelled), and none inside; optionally the soft-drop mass WINDOW. Returns the row mask
    (at most one row per event)."""
    lep = leptonicSide(d)[0]
    lpt = np.hypot(lep[1], lep[2])
    leta = np.arcsinh(lep[3] / lpt)
    lphi = np.arctan2(lep[2], lep[1])
    lid = np.where(np.isin(np.abs(d['tt_Wl_d1Id']), (11, 13)), np.abs(d['tt_Wl_d1Id']), np.abs(d['tt_Wl_d2Id']))
    aeta = np.abs(leta)
    lepOk = np.where(lid == 13, (lpt > MU_PT) & (aeta < 2.4),
                     (lpt > EL_PT) & (aeta < 2.5) & ((aeta < 1.4442) | (aeta > 1.566)))
    dphi = np.angle(np.exp(1j * (d['jet_phi'] - lphi)))
    jetOk = (d['jet_pt'] > 200) & (np.abs(d['jet_eta']) < 2.4) & (np.hypot(d['jet_eta'] - leta, dphi) > 0.8)
    if choice == 'bveto':
        jetOk &= d['dRb'] > 0.8
    # the first qualifying jet of each event (rows are ordered by event, then jetIdx)
    cand = np.zeros(len(jetOk), bool)
    idx = np.flatnonzero(lepOk & jetOk)
    first = np.unique(d['event'][idx], return_index=True)[1]
    cand[idx[first]] = True
    bOut = np.zeros(len(cand), bool)
    for top in ('th', 'tl'):
        bpt, beta, bphi = d['tt_%s_d1Pt' % top], d['tt_%s_d1Eta' % top], d['tt_%s_d1Phi' % top]
        dr = np.hypot(beta - d['jet_eta'], np.angle(np.exp(1j * (bphi - d['jet_phi']))))
        bOut |= (bpt > 30) & (np.abs(beta) < 2.5) & (dr > 0.8)
    sel = cand & bOut & (d['dRb'] > 0.8)
    if window:
        sel &= (d['jet_sdMass'] > WINDOW[0]) & (d['jet_sdMass'] < WINDOW[1])
    return sel


def productionRho(sample, sgn):
    """Spin params (9,) of the production density matrix of the hadronic W of charge sgn with pT in PT_RANGE and
    |eta| < 2.4, from all events (before any decay-dependent selection): the reference of the response reweighting."""
    t = loadTT(sample)
    k = (np.sign(t['Wh_id']) == sgn) & (t['Wh_pt'] >= PT_RANGE[0]) & (t['Wh_pt'] < PT_RANGE[1]) & \
        (np.abs(t['Wh_eta']) < 2.4)
    return spin.extract(np.arccos(t['Wh_cosTheta'][k]), t['Wh_phiStar'][k], 1.0, t['w'][k])[0]


def loadHP(sample, variants=True, selection=('leading', True)):
    """Candidate jets (genSelection with `selection` = (choice, window); None: all jets) joined with the hard-process
    truth: thetaStar, phiStar, cosTheta of the hadronic W and hp_Wl_theta, hp_Wl_phi of the leptonic W are the
    laboratory helicity angles of the LHE W and fermion (lheTruth; the shower-level values are kept with suffix
    _shower); hp_Wh_pt, hp_Wh_eta the LHE W kinematics; me_T, me_L the ME weights when <sample>_me.npz exists. Events
    whose LHE record cannot be matched (W masses at rounding edges, independent of the decay angles) are dropped."""
    import lheTruth
    d = loadAllJets(sample, variants)
    if selection is not None:
        k = genSelection(d, *selection)
        d = {key: x[k] for key, x in d.items()}
    lhe = loadLHE(sample)
    me = vc.fetch(sample + '_me.npz')
    if os.path.exists(me):
        m = dict(np.load(me))
        vc.release(me)
        mass = lambda P: np.sqrt(np.maximum(P[0] ** 2 - (P[1:] ** 2).sum(axis=0), 0))
        if len(m['all']) != len(lhe['weight']) or not np.allclose(m['Wh_mass'], mass(lheTruth.p4(lhe, 'Wh')), atol=1e-6):
            raise ValueError(sample + ': ME weights not aligned with the LHE truth')
        lhe['me_T'], lhe['me_L'] = m['T'] / m['all'], m['L'] / m['all']
    tt = loadTT(sample)
    iL, iT = lheTruth.match(lhe, tt)
    rowOf = np.full(len(tt['event']), -1)
    rowOf[iT] = iL
    pos = np.searchsorted(tt['event'], d['event'])
    li = rowOf[pos]
    d = {key: x[li >= 0] for key, x in d.items()}
    li = li[li >= 0]
    for key in ('thetaStar', 'phiStar', 'cosTheta'):
        d[key + '_shower'] = d[key]
    th, ph = spin.helicityAnglesP4(lheTruth.p4(lhe, 'Wh')[:, li], lheTruth.p4(lhe, 'Wh_f')[:, li])
    d['thetaStar'], d['phiStar'], d['cosTheta'] = th, ph, np.cos(th)
    th, ph = spin.helicityAnglesP4(lheTruth.p4(lhe, 'Wl')[:, li], lheTruth.p4(lhe, 'Wl_f')[:, li])
    d['hp_Wl_theta'], d['hp_Wl_phi'] = th, ph
    W = lheTruth.p4(lhe, 'Wh')[:, li]
    d['hp_Wh_pt'] = np.hypot(W[1], W[2])
    d['hp_Wh_eta'] = np.arcsinh(W[3] / d['hp_Wh_pt'])
    d['hp_Wh_phi'] = np.arctan2(W[2], W[1])
    for key in ('me_T', 'me_L'):
        if key in lhe:
            d[key] = lhe[key][li]
    d['lheRow'] = li
    return d


def productionRhoHP(sample, sgn, ptRange=PT_RANGE, etaRange=(0.0, 2.4), weights=None):
    """Spin params (9,) of the production density matrix of the hadronic W of charge sgn from the hard-process truth
    of all events of the sample (lab helicity frame), in a pT and |eta| range; weights: per-LHE-event weights (e.g. the
    ME weights of a polarized hypothesis)."""
    import lheTruth
    lhe = loadLHE(sample)
    W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
    pt = np.hypot(W[1], W[2])
    aeta = np.abs(np.arcsinh(W[3] / pt))
    k = (np.sign(lhe['Wh_id']) == sgn) & (pt >= ptRange[0]) & (pt < ptRange[1]) & (aeta >= etaRange[0]) & \
        (aeta < etaRange[1])
    th, ph = spin.helicityAnglesP4(W[:, k], f[:, k])
    w = lhe['weight'][k] if weights is None else weights[k]
    return spin.extract(th, ph, 1.0, w)[0]


def _hpAngles(sample, sgn, ptRange=PT_RANGE):
    """Hard-process lab helicity angles of the hadronic and the leptonic W, for all events with the hadronic W of charge
    sgn in ptRange and |eta| < 2.4 (before any selection on the decays)."""
    import lheTruth
    lhe = loadLHE(sample)
    W = lheTruth.p4(lhe, 'Wh')
    pt = np.hypot(W[1], W[2])
    k = (np.sign(lhe['Wh_id']) == sgn) & (pt >= ptRange[0]) & (pt < ptRange[1]) & (np.abs(np.arcsinh(W[3] / pt)) < 2.4)
    th, ph = spin.helicityAnglesP4(W[:, k], lheTruth.p4(lhe, 'Wh_f')[:, k])
    tl, pl = spin.helicityAnglesP4(lheTruth.p4(lhe, 'Wl')[:, k], lheTruth.p4(lhe, 'Wl_f')[:, k])
    return th, ph, tl, pl


def productionRhoLepHP(sample, sgn):
    """Spin params (9,) of the production density matrix of the leptonic W in the events of productionRhoHP."""
    _, _, tl, pl = _hpAngles(sample, sgn)
    return spin.extract(tl, pl, 1.0)[0]


def productionJointHP(sample, sgn):
    """Theta (9, 9) of the production joint density matrix (hadronic x leptonic W) in the events of productionRhoHP."""
    th, ph, tl, pl = _hpAngles(sample, sgn)
    return joint.truthTheta(dual(th, ph), dual(tl, pl))[0]


def hpByEvent(sample, events):
    """Hard-process lab helicity angles (theta, phi) of the hadronic W for the record events `events` (vpolio event
    index), via lheTruth.match; nan where the event is not matched."""
    import lheTruth
    lhe = loadLHE(sample)
    tt = loadTT(sample)
    iL, iT = lheTruth.match(lhe, tt)
    th, ph = spin.helicityAnglesP4(lheTruth.p4(lhe, 'Wh')[:, iL], lheTruth.p4(lhe, 'Wh_f')[:, iL])
    ev = tt['event'][iT]
    order = np.argsort(ev)
    ev, th, ph = ev[order], th[order], ph[order]
    pos = np.clip(np.searchsorted(ev, events), 0, len(ev) - 1)
    ok = ev[pos] == events
    return np.where(ok, th[pos], np.nan), np.where(ok, ph[pos], np.nan)


def _hpRho(sample, sgn):
    """Production spin params of the hadronic W of charge sgn, all pT, |eta| < 2.4, hard process."""
    th, ph, _, _ = _hpAngles(sample, sgn, (0.0, np.inf))
    return spin.extract(th, ph, 1.0)[0]


def lheMap(smp, nominal):
    """Row of the nominal sample's LHE record for each row of `smp`'s (the same LHE events; the order differs when a
    sample was merged with other groups or without some chunks): matched on hard-process momenta."""
    a, b = loadLHE(nominal), loadLHE(smp)
    if len(a['lheIndex']) == len(b['lheIndex']) and np.array_equal(a['lheIndex'], b['lheIndex']):
        return None
    key = lambda d: [tuple(r) for r in np.round(np.stack([d[c] for c in ('th_px', 'Wh_px', 'tl_py', 'Wl_pz')], axis=1), 3)]
    pos = {k: i for i, k in enumerate(key(a))}
    out = np.array([pos.get(k, -1) for k in key(b)])
    if np.any(out < 0):
        raise RuntimeError('%d LHE events of %s not in %s' % (np.sum(out < 0), smp, nominal))
    return out
