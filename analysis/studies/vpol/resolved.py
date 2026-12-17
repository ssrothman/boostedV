"""The resolved category at generator level (planning/wp3.md, study A): the W candidate from two AK4 jets of the
generator records (eventRecords.ak4Records), its estimators, and the per-event table of candidates joined with the
hard-process truth.

Selection: the truth lepton as records.genSelection; AK4 jets with pT > JET_PT, |eta| < JET_ETA and Delta R > LEP_DR
from the lepton; b tag = a B hadron within Delta R 0.4 (nB > 0); at least one b-tagged jet; the W candidate = the pair
of non-b-tagged jets (the MAX_JETS leading ones) whose mass is closest to MW_PAIR, inside WINDOW.
Estimators of the pair (both jets as the two quarks): R1, the energy flow of the two jets about the pair axis in the
finite-boost form (polar.jetEstimators: P2x, cos2phi, sin2phi, sDx, Dx); R2, the decay angles of the first jet in the
rest frame of the pair, lab helicity frame (polar.subjetEstimators); the odd R2 estimators with the jet charges q05.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
"""
import itertools

import numpy as np

import lheTruth
import records as rec
from bvana import kinematics, polar, spin

JET_PT, JET_ETA, LEP_DR = 30.0, 2.5, 0.4
MW_PAIR = 80.4
WINDOW = (60.0, 100.0)
MAX_JETS = 8          # non-b jets per event tried for the pair (the leading ones)
MT_TOP = 172.5        # the b-tagged jet of the hadronic top: m(jjb) closest to it (C3)
R1_EST = ('P2x', 'cos2phi', 'sin2phi', 'sDx_cos', 'sDx_sin', 'Dx_cos', 'Dx_sin')
R2_EST = ('P2', 'cos2phi', 'sin2phi', 'sDcos', 'sDsin', 'D_cos', 'D_sin')
ODD_EST = ('Qcos', 'Qdip_cos', 'Qdip_sin')


def mass(P):
    return np.sqrt(np.clip(P[0] ** 2 - (P[1:] ** 2).sum(axis=0), 0, None))


def choosePair(ie, nEvents, p4, btag, good):
    """For jet rows (event row ie, ascending; within an event in pT order) with four-momenta p4 (4, nJets): (pair
    (nEvents, 2) of jet rows of the W candidate, -1 without one; number of good b-tagged jets per event). Candidate:
    the pair of good, non-b-tagged jets (the MAX_JETS leading of each event) with mass closest to MW_PAIR; the WINDOW
    is applied by the caller."""
    if np.any(np.diff(ie) < 0):
        raise ValueError('jet rows not in event order')
    nb = np.bincount(ie[good & btag], minlength=nEvents)
    cand = np.flatnonzero(good & ~btag)
    ev = ie[cand]
    starts = np.searchsorted(ev, np.arange(nEvents))
    cnt = np.minimum(np.searchsorted(ev, np.arange(nEvents), side='right') - starts, MAX_JETS)
    best = np.full(nEvents, np.inf)
    pair = np.full((nEvents, 2), -1)
    for i, j in itertools.combinations(range(MAX_JETS), 2):
        evs = np.flatnonzero(cnt > j)
        if not len(evs):
            continue
        a, b = cand[starts[evs] + i], cand[starts[evs] + j]
        dm = np.abs(mass(p4[:, a] + p4[:, b]) - MW_PAIR)
        better = dm < best[evs]
        best[evs[better]] = dm[better]
        pair[evs[better]] = np.stack([a, b], 1)[better]
    return pair, nb


def estimators(p1, p2, q1=None, q2=None):
    """{name: (n,)} of the jet pairs with four-momenta p1, p2 (4, n): R1 (keys 'R1_' + R1_EST), R2 ('R2_' + R2_EST),
    and with the jet charges q1, q2 the odd R2 estimators ('R2_' + ODD_EST, the jet of larger charge as the fermion)."""
    P = p1 + p2
    n = P.shape[1]
    pt, eta, phi, m = kinematics.ptEtaPhiM(P)
    E = np.stack([p1[0], p2[0]], 1).ravel()
    px, py, pz = (np.stack([p1[c], p2[c]], 1).ravel() for c in (1, 2, 3))
    th, ph = polar.labCoordinates(np.repeat(pt, 2), np.repeat(eta, 2), np.repeat(phi, 2), px, py, pz)
    g1 = polar.jetEstimators(E, th, ph, offsets=np.arange(0, 2 * n + 1, 2), mOverE=m / P[0],
                             beta=np.linalg.norm(P[1:], axis=0) / P[0])
    g2 = polar.subjetEstimators(p1, p2, q1, q2)
    out = {'R1_' + k: g1[k] for k in R1_EST}
    out.update({'R2_' + k: g2[k] for k in R2_EST + (ODD_EST if q1 is not None else ())})
    return out


def turnAzimuth(g, psi):
    """R2 estimators g (R2_EST order, (7, n)) with the dijet azimuth turned by psi (n,): the m = 2 pair by 2 psi, the
    m = 1 pairs by psi; P2 unchanged."""
    e = dict(zip(R2_EST, np.asarray(g, dtype=float)))
    out = {'P2': e['P2']}
    for m, (c, s) in ((2, ('cos2phi', 'sin2phi')), (1, ('sDcos', 'sDsin')), (1, ('D_cos', 'D_sin'))):
        z = (e[c] + 1j * e[s]) * np.exp(1j * m * psi)
        out[c], out[s] = z.real, z.imag
    return np.array([out[k] for k in R2_EST])


TT_COLUMNS = ('event', 'lheId', 'weight', 'Wh_mass', 'Wl_mass', 'Wl_d1Id', 'Wl_d1Pt', 'Wl_d1Eta', 'Wl_d1Phi',
              'Wl_d1Mass', 'Wl_d2Id', 'Wl_d2Pt', 'Wl_d2Eta', 'Wl_d2Phi', 'Wl_d2Mass', 'tl_d1Pt', 'tl_d1Eta', 'tl_d1Phi',
              'tl_d1Mass', 'Wh_d1Eta', 'Wh_d1Phi', 'Wh_d2Eta', 'Wh_d2Phi')
# the hadronic top and its b quark of the shower record (th_d1 is the b): the checks with the true b and top
TRUE_TOP_COLUMNS = ('th_pt', 'th_eta', 'th_phi', 'th_mass', 'th_d1Eta', 'th_d1Phi')
LHE_COLUMNS = ('Wh_E', 'Wh_px', 'Wh_py', 'Wh_pz', 'Wh_f_E', 'Wh_f_px', 'Wh_f_py', 'Wh_f_pz', 'Wh_id', 'Wl_E', 'Wl_px',
               'Wl_py', 'Wl_pz', 'Wl_f_E', 'Wl_f_px', 'Wl_f_py', 'Wl_f_pz', 'th_E', 'th_px', 'th_py', 'th_pz', 'tl_E',
               'tl_px', 'tl_py', 'tl_pz', 'weight', 'lheChunk', 'lheEvent', 'in1_id', 'in2_id')


def chooseTopB(ie, nEvents, p4, btag, good, pair):
    """Jet row (nEvents,) of the good b-tagged jet whose mass with the pair is closest to MT_TOP (-1: none or no
    pair)."""
    bj = np.flatnonzero(good & btag)
    ev = ie[bj]
    has = pair[ev, 0] >= 0
    bj, ev = bj[has], ev[has]
    dm = np.abs(mass(p4[:, pair[ev, 0]] + p4[:, pair[ev, 1]] + p4[:, bj]) - MT_TOP)
    order = np.lexsort((dm, ev))
    first = np.r_[True, np.diff(ev[order]) != 0]
    out = np.full(nEvents, -1)
    out[ev[order][first]] = bj[order][first]
    return out


def topEstimators(p1, p2, pb, q1=None, q2=None, prefix='T2_', top=None):
    """The R2 estimators of the pair in the rest frame of the top p1 + p2 + pb, or of `top` when given (prefix +
    R2_EST; with the jet charges q1, q2 also prefix + ODD_EST)."""
    T = p1 + p2 + pb if top is None else top
    beta = T[1:] / T[0]
    g = polar.subjetEstimators(spin.boost(p1, beta), spin.boost(p2, beta), q1, q2)
    return {prefix + k: g[k] for k in R2_EST + (ODD_EST if q1 is not None else ())}


def nearestJet(ie, nEvents, eta, phi, allowed, tEta, tPhi, dRMax=0.4):
    """Jet row (nEvents,) of the allowed jet nearest to the direction (tEta, tPhi) of its event within dRMax
    (-1: none)."""
    rows = np.flatnonzero(allowed)
    dr = kinematics.deltaR(eta[rows], phi[rows], tEta[ie[rows]], tPhi[ie[rows]])
    rows, ev, dr = rows[dr < dRMax], ie[rows][dr < dRMax], dr[dr < dRMax]
    order = np.lexsort((dr, ev))
    first = np.r_[True, np.diff(ev[order]) != 0]
    out = np.full(nEvents, -1)
    out[ev[order][first]] = rows[order][first]
    return out


def table(tt, ak4):
    """Per tt row: the lepton requirement, the W candidate and its estimators. tt: rows of vpolio.ttRecords (ascending
    'event'); ak4: rows of eventRecords.ak4Records (ascending event, then idx). Returns {name: (n_tt,)} with 'lepOk',
    'nb', 'mjj', 'cand' (lepton, b tag, pair in the window), 'matched' (both jets within Delta R 0.4 of the two hard
    quarks of the shower record), the estimators (NaN without a pair), the jet rows 'j1', 'j2' and the pair jets'
    'jaeta', 'japhi', 'jbeta', 'jbphi'."""
    n = len(tt['event'])
    ev = tt['event']
    if np.any(np.diff(ev) <= 0):
        raise ValueError('tt rows not in ascending event order')
    pos = np.minimum(np.searchsorted(ev, ak4['event']), n - 1)
    has = ev[pos] == ak4['event']
    ie = pos[has]
    j = {k: np.asarray(ak4[k])[has] for k in ('pt', 'eta', 'phi', 'mass', 'q05', 'nB')}
    lepOk, leta, lphi = rec.truthLepton(tt, prefix='')
    clean = kinematics.deltaR(j['eta'], j['phi'], leta[ie], lphi[ie]) > LEP_DR
    good = (j['pt'] > JET_PT) & (np.abs(j['eta']) < JET_ETA) & clean
    p4 = spin.p4(j['pt'].astype(float), j['eta'].astype(float), j['phi'].astype(float), j['mass'].astype(float))
    pair, nb = choosePair(ie, n, p4, j['nB'] > 0, good)
    ok = pair[:, 0] >= 0
    out = {'lepOk': lepOk, 'nb': nb, 'j1': pair[:, 0], 'j2': pair[:, 1], 'mjj': np.full(n, np.nan)}
    a, b = pair[ok, 0], pair[ok, 1]
    out['mjj'][ok] = mass(p4[:, a] + p4[:, b])
    out['cand'] = lepOk & (nb > 0) & (out['mjj'] > WINDOW[0]) & (out['mjj'] < WINDOW[1])
    qa, qb = j['q05'][a].astype(float), j['q05'][b].astype(float)
    g = estimators(p4[:, a], p4[:, b], qa, qb)
    # R1m, R2m: the same pair with massless jets (R1m equals R2m but for the alignment term)
    massless = lambda r: spin.p4(j['pt'][r].astype(float), j['eta'][r].astype(float), j['phi'][r].astype(float),
                                 np.zeros(len(r)))
    gm = estimators(massless(a), massless(b))
    g.update({'R1m_' + k: gm['R1_' + k] for k in R1_EST})
    g.update({'R2m_' + k: gm['R2_' + k] for k in R2_EST})

    def addTop(gT, okT):
        for k in gT:
            g[k] = np.full(ok.sum(), np.nan)
            g[k][okT] = gT[k]
    tb = chooseTopB(ie, n, p4, j['nB'] > 0, good, pair)
    okT = tb[ok] >= 0
    addTop(topEstimators(p4[:, a[okT]], p4[:, b[okT]], p4[:, tb[ok][okT]], qa[okT], qb[okT]), okT)
    if 'th_d1Eta' in tt:
        inPair = np.zeros(len(ie), bool)
        inPair[pair[ok].ravel()] = True
        tbj = nearestJet(ie, n, j['eta'], j['phi'], good & ~inPair, tt['th_d1Eta'], tt['th_d1Phi'])[ok]
        okB = tbj >= 0
        addTop(topEstimators(p4[:, a[okB]], p4[:, b[okB]], p4[:, tbj[okB]], qa[okB], qb[okB], prefix='T2bj_'), okB)
        top = spin.p4(*(np.asarray(tt['th_' + c], dtype=float)[ok] for c in ('pt', 'eta', 'phi', 'mass')))
        addTop(topEstimators(p4[:, a], p4[:, b], None, qa, qb, prefix='T2t_', top=top), np.ones(ok.sum(), bool))
    out['mjjb'] = np.full(n, np.nan)
    out['mjjb'][np.flatnonzero(ok)[okT]] = mass(p4[:, a[okT]] + p4[:, b[okT]] + p4[:, tb[ok][okT]])
    for k, v in g.items():
        out[k] = np.full(n, np.nan)
        out[k][ok] = v
    near = lambda r, d: kinematics.deltaR(j['eta'][r], j['phi'][r], tt['Wh_%sEta' % d][ok], tt['Wh_%sPhi' % d][ok]) < 0.4
    out['matched'] = np.zeros(n, bool)
    out['matched'][ok] = (near(a, 'd1') & near(b, 'd2')) | (near(a, 'd2') & near(b, 'd1'))
    for c in ('eta', 'phi'):
        for jet, r in (('ja', a), ('jb', b)):
            out[jet + c] = np.full(n, np.nan)
            out[jet + c][ok] = j[c][r]
    return out


def load(sample, psWeights=(), allEvents=False):
    """The resolved candidates of `sample` (one row per tt event with a candidate) with the hard-process truth:
    thetaStar, phiStar (lab helicity frame of the LHE hadronic W and its fermion), thetaTopF, phiTopF (top frame,
    the fermion labelled), thetaTop, phiTop (top frame, quark-blind), hp_pt, hp_eta, hp_absy, hp_mtt (m(tt)), sgn of the
    hadronic W, lheRow (row of the LHE record), tt_lheId, w (records.weights), the estimators of table(), and the P0
    shower weights `psWeights` (names of the meta's psWeightNames) as 'ps_<name>' relative to the nominal weight.
    allEvents: also returns, as a second value, the same truth columns (and w, lheRow, tt_lheId) of every tt row
    joined to the LHE record, before any selection."""
    cols = TT_COLUMNS + TRUE_TOP_COLUMNS + (('PSWeight',) if psWeights else ())
    tt = rec.readNpz(sample + '_tt.npz', list(cols))
    ak4 = rec.readNpz(sample + '_ak4.npz', ['event', 'pt', 'eta', 'phi', 'mass', 'q05', 'nB'])
    t = table(tt, ak4)
    del ak4
    lhe = rec.readNpz(sample + '_lhe.npz', list(LHE_COLUMNS))
    iL, iT = lheTruth.join(lhe, tt)
    keep = np.zeros(len(tt['event']), bool)
    keep[iT] = t['cand'][iT]
    li = np.full(len(tt['event']), -1)
    li[iT] = iL
    out = {k: v[keep] for k, v in t.items()}
    out.update(truth(sample, tt, lhe, li[keep], keep, psWeights))
    out['matchedLHE'] = matchedTo(out, 'f', 'fb')
    if not allEvents:
        return out
    joined = np.zeros(len(tt['event']), bool)
    joined[iT] = True
    return out, truth(sample, tt, lhe, li[joined], joined, psWeights)


def matchedTo(d, q1, q2, dRMax=0.4):
    """Both pair jets (jaeta, japhi, jbeta, jbphi) within dRMax of the two quarks q1, q2 (columns q+'Eta', q+'Phi'),
    either assignment."""
    near = lambda jet, q: kinematics.deltaR(d[jet + 'eta'], d[jet + 'phi'], d[q + 'Eta'], d[q + 'Phi']) < dRMax
    return (near('ja', q1) & near('jb', q2)) | (near('ja', q2) & near('jb', q1))


def truth(sample, tt, lhe, li, keep, psWeights=()):
    """The hard-process truth, weights and shower weights of the tt rows `keep` (mask) joined to the LHE rows li
    (the columns of load besides the estimators)."""
    out = {}
    W, f = lheTruth.p4(lhe, 'Wh')[:, li], lheTruth.p4(lhe, 'Wh_f')[:, li]
    out['thetaStar'], out['phiStar'] = spin.helicityAnglesP4(W, f)
    th, ph = spin.helicityAnglesP4(W, f, frame=lheTruth.p4(lhe, 'th')[:, li])
    out['thetaTopF'], out['phiTopF'] = th, ph
    # top frame, quark-blind: the fermion label drawn per LHE event (a fixed function of its id, so that the
    # variations share it), so that the angles follow the symmetrised density (p- = 1/2) and the response needs no
    # odd parameters (C3; the boundary rho_++ = 0 of the labelled density is avoided)
    flip = symmetricFlip(tt['lheId'][keep])
    out['thetaTop'] = np.where(flip, np.pi - th, th)
    out['phiTop'] = np.where(flip, ph + np.pi, ph)
    out['hp_pt'], out['hp_eta'], _, _ = kinematics.ptEtaPhiM(W)
    out['hp_absy'] = np.abs(0.5 * np.log((W[0] + W[3]) / (W[0] - W[3])))
    out['hp_mtt'] = mass(lheTruth.p4(lhe, 'th')[:, li] + lheTruth.p4(lhe, 'tl')[:, li])
    out['sgn'] = np.sign(lhe['Wh_id'][li])
    out['fEta'], out['fPhi'] = kinematics.ptEtaPhiM(f)[1:3]
    out['fbEta'], out['fbPhi'] = kinematics.ptEtaPhiM(W - f)[1:3]
    out['lheRow'] = li
    out['tt_lheId'] = tt['lheId'][keep]
    out['w'] = rec.weights(sample, keep.sum(), tt['weight'][keep])
    if psWeights:
        for nm, x in rec.psWeightRatios(tt['PSWeight'][keep], rec.meta(sample)['psWeightNames'], psWeights).items():
            out['ps_' + nm] = x
    return out


def symmetricFlip(lheId):
    """A pseudo-random bit per LHE id (the splitmix64 finaliser, the same in every sample showered from the event)."""
    z = np.asarray(lheId).astype(np.uint64) + np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z & np.uint64(1)).astype(bool)


def productionRho(sample, bins, var='hp_pt', etaMax=2.4, frame='lab'):
    """Spin params (9,) of the production density matrix of the hadronic W in each bin (lo, hi) of its LHE `var`
    ('hp_pt', 'hp_absy' or 'hp_mtt'), |eta| < etaMax, from all events of the LHE record, the two charges averaged (as
    records.halves)."""
    lhe = rec.readNpz(sample + '_lhe.npz', [c for c in LHE_COLUMNS if c.startswith(('Wh', 'th_', 'tl_'))] + ['weight'])
    W, f = lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f')
    pt, eta, _, _ = kinematics.ptEtaPhiM(W)
    x = {'hp_pt': pt, 'hp_absy': np.abs(0.5 * np.log((W[0] + W[3]) / (W[0] - W[3]))),
         'hp_mtt': mass(lheTruth.p4(lhe, 'th') + lheTruth.p4(lhe, 'tl'))}[var]
    if frame == 'top':
        th, ph = spin.helicityAnglesP4(W, f, frame=lheTruth.p4(lhe, 'th'))
    else:
        th, ph = spin.helicityAnglesP4(W, f)
    out = []
    for lo, hi in bins:
        rs = []
        for sgn in (1, -1):
            k = (np.sign(lhe['Wh_id']) == sgn) & (x >= lo) & (x < hi) & (np.abs(eta) < etaMax)
            rs.append(spin.extract(th[k], ph[k], 1.0, lhe['weight'][k])[0])
        r = 0.5 * (rs[0] + rs[1])
        if frame == 'top':
            # the symmetrised state (p- = 1/2): the odd parameters do not enter
            t = polar.paramsToTheta(r)
            t[[polar.THETA.index(p) for p in polar.ODD]] = 0.0
            r = polar.thetaToParams(t)
        out.append(r)
    return out
