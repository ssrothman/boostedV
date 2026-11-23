"""Offline back-to-back jet selection and extra-jet veto, with the semantics of the in-job JetSetup modules
(`jetsetup::selectBackToBack`, `jetsetup::extraJetVeto`, `jetsetup::leadingEmptyJetPt`, `BackToBackSelector`), so that
selection variants can be scanned on stored jets. All functions take jagged awkward arrays ([event][object]).

Cuts of the in-job selection that are not stated here: a jet passes `jetCuts` when pt >= ptMin, |eta| <= absEtaMax,
(jetId & idMask) == idMask and nConstituents >= minConstituents; a jet is `vetoed` when it lies within the channel's
cleaning radius of a selected lepton (the stored `veto<channel>` column).
"""
import awkward as ak
import numpy as np


def deltaPhi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def deltaR(eta1, phi1, eta2, phi2):
    return np.hypot(eta1 - eta2, deltaPhi(phi1, phi2))


def passesJetCuts(jets, ptMin, absEtaMax, idMask, minConstituents):
    return ((jets.pt >= ptMin) & (abs(jets.eta) <= absEtaMax) & ((jets.jetId & idMask) == idMask)
            & (jets.nConstituents >= minConstituents))


def minDeltaR(eta, phi, others):
    """Per object of [event][object], the smallest deltaR to `others` ([event][other] with eta, phi); inf if there are none."""
    d = deltaR(eta[:, :, None], phi[:, :, None], others.eta[:, None, :], others.phi[:, None, :])
    return ak.fill_none(ak.min(d, axis=2), np.inf)


def leadingIndex(pt, mask):
    """Index in the event of the highest-pt object with mask (the first one on a tie), -1 if none."""
    idx = ak.argmax(ak.where(mask, pt, -np.inf), axis=1)
    idx = ak.fill_none(idx, -1)
    return ak.to_numpy(ak.where(ak.any(mask, axis=1), idx, -1))


def take(x, idx):
    """Per event, x[event][idx[event]]; 0 where the event has no such entry."""
    return ak.to_numpy(ak.fill_none(ak.firsts(ak.pad_none(x, 1, axis=1)[ak.unflatten(idx, np.ones(len(idx), dtype=np.int64))]), 0.0))


def blockingPt(jets, empty, leptons, vetoDR):
    """Highest pt among the jets in `empty` (jagged bool: no constituents, passing the pt, eta and ID cuts) that are not
    within vetoDR of a lepton; 0 if there is none."""
    far = minDeltaR(jets.eta, jets.phi, leptons) >= vetoDR
    return ak.to_numpy(ak.fill_none(ak.max(ak.where(empty & far, jets.pt, 0.0), axis=1), 0.0))


def extraJetVeto(extra, jetEta, jetPhi, leptons, objPt, alphaMax, ptMin, absEtaMax, dRJet, dRLepton, idMask=0):
    """Per event, True if an `extra` jet (AK4: pt, eta, phi and, for idMask > 0, jetId) vetoes the event: pt > ptMin,
    |eta| < absEtaMax, pt >= alphaMax * objPt, deltaR >= dRJet from the selected jet (jetEta, jetPhi: one per event) and
    not within dRLepton of a lepton. alphaMax < 0 never vetoes."""
    if alphaMax < 0:
        return np.zeros(len(objPt), dtype=bool)
    ok = (extra.pt > ptMin) & (abs(extra.eta) < absEtaMax) & (extra.pt >= alphaMax * objPt)
    if idMask:
        ok = ok & ((extra.jetId & idMask) == idMask)
    ok = ok & (deltaR(extra.eta, extra.phi, jetEta, jetPhi) >= dRJet) & (minDeltaR(extra.eta, extra.phi, leptons) >= dRLepton)
    return ak.to_numpy(ak.any(ok, axis=1))


def selectBackToBack(jets, vetoed, passing, objPt, objPhi, channelFlag, dPhiMin, asymmetryMax, blocking=None):
    """Index of the selected jet per event (-1: none). The leading jet is the highest-pt jet with `passing` and not
    `vetoed`; there is no fallback to the next jet. It is rejected when its pt is below `blocking` (per event), when
    |dphi(jet, object)| <= dPhiMin or when |jet pt - object pt| / (jet pt + object pt) >= asymmetryMax. Events without
    `channelFlag` select no jet."""
    lead = leadingIndex(jets.pt, passing & ~vetoed)
    safe = np.where(lead >= 0, lead, 0)
    n = ak.to_numpy(ak.num(jets.pt))
    has = (lead >= 0) & (n > 0) & ak.to_numpy(channelFlag)
    safe = np.where(has, safe, 0)
    jpt, jphi = np.where(has, take(jets.pt, safe), 0.0), np.where(has, take(jets.phi, safe), 0.0)
    objPt, objPhi = ak.to_numpy(objPt), ak.to_numpy(objPhi)
    dphi = np.abs(deltaPhi(jphi, objPhi))
    asym = np.abs(jpt - objPt) / np.where(has, jpt + objPt, 1.0)
    ok = has & (dphi > dPhiMin) & (asym < asymmetryMax)
    if blocking is not None:
        ok &= ~(jpt < np.asarray(blocking))
    return np.where(ok, lead, -1)


def offlineSelection(a, channel, level, cuts):
    """Back-to-back selection of one channel and level from the stored NANO columns `a` (an awkward record of the arrays of
    the event tree), as the in-job selection with `cuts`: jet (ptMin, absEtaMax, idMask, minConstituents), dPhiMin,
    asymmetryMax, alphaMax (negative: no extra-jet veto), extra (ptMin, absEtaMax, dRJet, dRLepton, idMask: the AK4 jets)
    and vetoDR (the radius of the stored lepton-overlap flags, also used for the jets that block the selection).
    Returns the index of the selected jet per event (-1: none). Reco: jets RecoJet, AK4 jets AK4Jet, flag Selection_<ch>Sel
    (the dilepton selection: the in-job selector does not look at the trigger, vertex, MET filters or jet veto map); gen: GenJet,
    GenAK4Jet and GenSelection_<ch>Sel."""
    gen = level == 'gen'
    pre = 'Gen' if gen else ''
    jetName = 'GenJet' if gen else 'RecoJet'
    col = lambda name, field: a['%s_%s' % (jetName, field)]
    jets = ak.zip({k: col(None, k) for k in ('pt', 'eta', 'phi')} |
                  {'jetId': ak.zeros_like(col(None, 'pt'), dtype=np.int64) if gen else col(None, 'jetId'),
                   'nConstituents': col(None, 'nConstituents')})
    leptons = ak.zip({'eta': a['%s%sLeptons_eta' % (pre, channel)], 'phi': a['%s%sLeptons_phi' % (pre, channel)]})
    boson = ak.zip({'pt': a['%s%sBoson_pt' % (pre, channel)], 'phi': a['%s%sBoson_phi' % (pre, channel)]})
    flag = ak.to_numpy(a[('Gen' if gen else '') + 'Selection_' + channel + 'Sel'])
    objPt = ak.to_numpy(ak.fill_none(ak.firsts(boson.pt), 0.0))
    objPhi = ak.to_numpy(ak.fill_none(ak.firsts(boson.phi), 0.0))
    flag = flag & ak.to_numpy(ak.num(boson.pt) > 0)
    j = cuts['jet']
    passing = passesJetCuts(jets, j['ptMin'], j['absEtaMax'], j['idMask'], j['minConstituents'])
    vetoed = col(None, 'veto' + channel)
    empty = (jets.nConstituents == 0) & passesJetCuts(jets, j['ptMin'], j['absEtaMax'], j['idMask'], 0)
    blocking = blockingPt(jets, empty, leptons, cuts['vetoDR'])
    idx = selectBackToBack(jets, vetoed, passing, objPt, objPhi, flag, cuts['dPhiMin'], cuts['asymmetryMax'], blocking)
    if cuts['alphaMax'] >= 0:
        e = cuts['extra']
        name = 'GenAK4Jet' if gen else 'AK4Jet'
        extra = ak.zip({k: a['%s_%s' % (name, k)] for k in ('pt', 'eta', 'phi')} | ({} if gen else {'jetId': a['AK4Jet_jetId']}))
        selected = idx >= 0
        safe = np.where(selected, idx, 0)
        veto = extraJetVeto(extra, take(jets.eta, safe), take(jets.phi, safe), leptons, objPt, cuts['alphaMax'], e['ptMin'], e['absEtaMax'],
                            e['dRJet'], e['dRLepton'], 0 if gen else e['idMask'])
        idx = np.where(selected & ~veto, idx, -1)
    return idx
