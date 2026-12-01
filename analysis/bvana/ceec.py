"""Per-jet correlator rows computed from stored constituents (table key `ceec`, SENSITIVITY_JOURNAL.md).

Spec {name: {source, N, n, bins, norm, select, eventTable, shape}}:
  source      jet: the jet's constituents (`<jet table>Constituents`; already PUPPI-weighted)
              event: the region channel's all-particle collection (`<eventTable><channel>Constituents`, or
              `<eventTable>Constituents` in productions without per-channel collections), the same row for every jet
              of the event unless select.dRJet is set
  N, n        tuple size (2-6) and energy-weight power; weights are pt
  bins        binning name (R_L for shape)
  norm        jetPt, zPt or sumPt (of the selected particles)
  shape       optional: xi or phi, the resolved E3C (N = 3) projected on (R_L, xi) or (R_L, phi), with
              binnings shapeBins (default xi: 5 bins in [0, 1], phi: 5 in [0, pi/2]); rows of R_L bins x (1 + shape
              bins), R_L fastest, without flow bins (unlike the 1D rows) except the first shape column, which holds
              the triples with R_S = 0 (eec::triangleShape puts them below every shape bin)
  select      particle filters, all optional:
              charged (true: charge != 0), ptMin, lostTracks (default false: packed PF candidates only, `source == 0`; true
              adds lostTracks, whose puppiWeightRaw is 0, so puppiWeighted drops them),
              minFromPV, maxAbsDz, maxAbsDxy, minAbsDxy (charged particles only; neutral ones pass),
              minPuppi (puppiWeightRaw >= value), puppiWeighted (scale pt and E by puppiWeightRaw; event source),
              dRJet (particles within this Delta R of the kept jet), hemisphere (|dphi| to the boson > pi/2),
              removeZLeptons (event source: drops the nearest same-flavour candidate within LEP_MATCH_DR of each of
              the channel's leptons and the photons the production FSR dressing would attach; for NANO whose event
              tables still hold the Z leptons, ZX_careful_step7_plan.md; on a fixed NANO it would drop real particles),
              classes (event source: a list of J, O, U; J = constituent of the kept jet, by srcIdx; for a Gen*
              eventTable the kept jet's gen jet, the nearest GenJet within GEN_MATCH_DR, none if there is none;
              O = not J and within AK4_DR of an AK4 jet (AK4Jet with jetId bit 2, or GenAK4Jet) with pt > AK4_PT_MIN
              that is AK4_DR or more from both channel leptons; U = the rest)
Jet-source particles get fromPV, dz, dxy, puppiWeightRaw from the event collection by srcIdx; a particle missing
there (|eta| > the collection's cut) fails every filter on those fields.
"""
import awkward as ak
import numpy as np

from . import eecext

SPEC_KEYS = {'source', 'N', 'n', 'bins', 'norm', 'select', 'eventTable', 'shape', 'shapeBins'}
SELECT_KEYS = {'charged', 'ptMin', 'lostTracks', 'minFromPV', 'maxAbsDz', 'maxAbsDxy', 'minAbsDxy', 'minPuppi',
               'puppiWeighted', 'dRJet', 'hemisphere', 'removeZLeptons', 'classes'}
CLASSES = ('J', 'O', 'U')
AK4_PT_MIN, AK4_DR, GEN_MATCH_DR = 30.0, 0.4, 0.4
DETAILS = ('fromPV', 'dz', 'dxy', 'puppiWeightRaw')
SHAPE_EDGES = {'xi': np.linspace(0.0, 1.0, 6), 'phi': np.linspace(0.0, np.pi / 2, 6)}


class CeecError(ValueError):
    pass


def check(name, spec):
    if set(spec) - SPEC_KEYS or not {'source', 'N', 'n', 'bins', 'norm'} <= set(spec):
        raise CeecError('ceec %s: needs source, N, n, bins, norm (optional select, eventTable, shape, shapeBins)' % name)
    if spec['source'] not in ('jet', 'event'):
        raise CeecError('ceec %s: source must be jet or event' % name)
    if spec['source'] == 'event' and 'eventTable' not in spec:
        raise CeecError('ceec %s: event source needs eventTable' % name)
    if spec['norm'] not in ('jetPt', 'zPt', 'sumPt'):
        raise CeecError('ceec %s: norm must be jetPt, zPt or sumPt' % name)
    sel = spec.get('select') or {}
    if set(sel) - SELECT_KEYS:
        raise CeecError('ceec %s: unknown select keys %s' % (name, sorted(set(sel) - SELECT_KEYS)))
    if spec['source'] == 'jet' and set(sel) & {'puppiWeighted', 'dRJet', 'lostTracks', 'removeZLeptons', 'classes'}:
        raise CeecError('ceec %s: puppiWeighted, dRJet, lostTracks, removeZLeptons and classes are for the event source' % name)
    if 'classes' in sel and (not sel['classes'] or set(sel['classes']) - set(CLASSES)):
        raise CeecError('ceec %s: classes must be a non-empty list of %s' % (name, ', '.join(CLASSES)))
    if 'shape' in spec and (spec['shape'] not in SHAPE_EDGES or spec['N'] != 3):
        raise CeecError('ceec %s: shape (xi or phi) needs N = 3' % name)


def _flatKeys(evIdx, src):
    return evIdx.astype(np.int64) * (1 << 32) + src.astype(np.int64)


def joinDetails(jetParts, evParts):
    """jetParts [event][jet][particle] with srcIdx, plus DETAILS from evParts [event][particle] (srcIdx, source) of
    the same event; NaN (fromPV -1) where there is no packed-PF match."""
    nJ = ak.num(jetParts, axis=1)
    perEvent = ak.flatten(jetParts.srcIdx, axis=2)                     # [event][particle]
    jEv = np.repeat(np.arange(len(perEvent)), ak.to_numpy(ak.num(perEvent)))
    jKey = _flatKeys(jEv, ak.to_numpy(ak.flatten(perEvent)))
    eSrc = ak.to_numpy(ak.flatten(evParts.srcIdx))
    eEv = np.repeat(np.arange(len(evParts)), ak.to_numpy(ak.num(evParts)))
    pf = ak.to_numpy(ak.flatten(evParts.source)) == 0
    eKey = _flatKeys(eEv[pf], eSrc[pf])
    order = np.argsort(eKey)
    eKey = eKey[order]
    pos = np.clip(np.searchsorted(eKey, jKey), 0, max(len(eKey) - 1, 0))
    found = (eKey[pos] == jKey) if len(eKey) else np.zeros(len(jKey), bool)
    out = jetParts
    counts = ak.flatten(ak.num(jetParts, axis=2))
    for f in DETAILS:
        v = ak.to_numpy(ak.flatten(evParts[f])).astype(np.float64)[pf][order]
        col = np.where(found, v[pos] if len(v) else np.nan, -1.0 if f == 'fromPV' else np.nan)
        out = ak.with_field(out, ak.unflatten(ak.unflatten(col, counts), nJ), f)
    return out


def select(p, sel, jets=None, boson=None):
    """Mask of the particles p ([event][jet][particle]) passing sel; jets [event][jet] and boson [event] broadcast."""
    keep = ak.ones_like(p.pt, dtype=bool)
    charged = p.charge != 0
    if sel.get('charged'):
        keep = keep & charged
    if 'ptMin' in sel:
        keep = keep & (p.pt > sel['ptMin'])
    # Only the reco event tables carry source; jet constituents and gen particles are never lostTracks.
    if 'source' in ak.fields(p) and not sel.get('lostTracks'):
        keep = keep & (p.source == 0)
    if 'minFromPV' in sel:
        keep = keep & (~charged | (p.fromPV >= sel['minFromPV']))
    if 'maxAbsDz' in sel:
        keep = keep & (~charged | (abs(p.dz) < sel['maxAbsDz']))
    if 'maxAbsDxy' in sel:
        keep = keep & (~charged | (abs(p.dxy) < sel['maxAbsDxy']))
    if 'minAbsDxy' in sel:
        keep = keep & (~charged | (abs(p.dxy) > sel['minAbsDxy']))
    if 'minPuppi' in sel:
        keep = keep & (p.puppiWeightRaw >= sel['minPuppi'])
    if sel.get('puppiWeighted'):
        keep = keep & (p.puppiWeightRaw > 0)
    if 'dRJet' in sel:
        deta = p.eta - jets.eta
        dphi = (p.phi - jets.phi + np.pi) % (2 * np.pi) - np.pi
        keep = keep & (deta ** 2 + dphi ** 2 < sel['dRJet'] ** 2)
    if sel.get('hemisphere'):
        keep = keep & (abs((p.phi - boson.phi + np.pi) % (2 * np.pi) - np.pi) > np.pi / 2)
    return ak.fill_none(keep, False)


LEP_PDG = {'Zmumu': 13, 'Zee': 11}
LEP_MATCH_DR = 0.02
FSR_DR, FSR_DR_OVER_PT2, FSR_PT_MIN = 0.4, 0.05, 2.0   # the production's FSR dressing (ZX_careful_step6.yaml, mode fsr)


def _dR(p, eta, phi):
    dphi = (p.phi - phi + np.pi) % (2 * np.pi) - np.pi
    return np.sqrt((p.eta - eta) ** 2 + dphi ** 2)


def removeZLeptons(evp, leptons, channel):
    """evp [event][particle] (pdgId, pt, eta, phi) without the nearest same-flavour candidate within LEP_MATCH_DR of each
    of the first two leptons [event][lepton] and without the photons with pt > FSR_PT_MIN within FSR_DR and dR/pt^2 <
    FSR_DR_OVER_PT2 of one of them."""
    idx = ak.local_index(evp.pt, axis=1)
    drop = ak.zeros_like(evp.pt, dtype=bool)
    for i in range(2):
        lep = ak.firsts(leptons[:, i:i + 1])
        dR = ak.fill_none(_dR(evp, lep.eta, lep.phi), np.inf)
        cand = (abs(evp.pdgId) == LEP_PDG[channel]) & (dR < LEP_MATCH_DR)
        best = ak.argmin(ak.where(cand, dR, np.inf), axis=1, keepdims=True)
        drop = drop | ((idx == ak.fill_none(ak.firsts(best), -1)) & ak.any(cand, axis=1))
        drop = drop | ((evp.pdgId == 22) & (evp.pt > FSR_PT_MIN) & (dR < FSR_DR) & (dR < FSR_DR_OVER_PT2 * evp.pt ** 2))
    return evp[~drop]


def ak4Jets(events, gen, leptons):
    """[event][jet] AK4 jets defining class O: pt > AK4_PT_MIN (reco: jetId bit 2), AK4_DR or more from the first two leptons."""
    t = events['GenAK4Jet' if gen else 'AK4Jet']
    ok = t.pt > AK4_PT_MIN
    if not gen:
        ok = ok & ((t.jetId & 2) == 2)
    for i in range(2):
        lep = ak.firsts(leptons[:, i:i + 1])
        ok = ok & ak.fill_none(_dR(t, lep.eta, lep.phi) >= AK4_DR, True)
    return t[ok]


def nearJets(evp, jets4):
    """[event][particle]: within AK4_DR of one of jets4 [event][jet]."""
    a, b = ak.unzip(ak.cartesian([evp[['eta', 'phi']], jets4[['eta', 'phi']]], nested=True))
    return ak.fill_none(ak.any(_dR(a, b.eta, b.phi) < AK4_DR, axis=2), False)


def genMatch(jets, genJets):
    """[event][kept jet] index of the nearest GenJet within GEN_MATCH_DR, -1 if none."""
    a, b = ak.unzip(ak.cartesian([jets[['eta', 'phi']], genJets[['eta', 'phi']]], nested=True))
    dR = _dR(a, b.eta, b.phi)
    best = ak.argmin(dR, axis=2, keepdims=True)
    ok = ak.fill_none(ak.firsts(dR[best], axis=2) < GEN_MATCH_DR, False)
    return ak.where(ok, ak.fill_none(ak.firsts(best, axis=2), -1), -1)


def inJet(perJet, target, constituents, packedOnly):
    """[event][jet][particle]: the particle's srcIdx is one of the constituents (iJet, srcIdx) [event][constituent] of jet
    target [event][jet] of its event (none for target -1); packedOnly: only particles with source 0 can match."""
    cc = constituents[:, None][ak.zeros_like(target, dtype=np.int64)]       # the event's constituents for each kept jet
    members = cc.srcIdx[cc.iJet == target]                                     # [event][jet][member]
    row = lambda x: np.repeat(np.arange(ak.sum(ak.num(target))), ak.to_numpy(ak.flatten(ak.num(x, axis=2))))
    mKey = _flatKeys(row(members), ak.to_numpy(ak.flatten(members, axis=None)))
    pSrc = ak.to_numpy(ak.flatten(perJet.srcIdx, axis=None))
    found = np.isin(_flatKeys(row(perJet.srcIdx), pSrc), mKey)
    if packedOnly:
        found = found & (ak.to_numpy(ak.flatten(perJet.source, axis=None)) == 0)
    return ak.unflatten(ak.unflatten(found, ak.flatten(ak.num(perJet.srcIdx, axis=2))), ak.num(target))


def classMask(view, spec, evp, perJet):
    """[event][jet][particle]: the particle's class (J, O, U) is in spec select.classes."""
    ns = view.namespace()
    gen = spec['eventTable'].startswith('Gen')
    if gen:
        target = genMatch(ns['jets'], view.events['GenJet'])
        J = inJet(perJet, target, view.events['GenJetConstituents'], False)
    else:
        J = inJet(perJet, view.jetIdx, view.events[view.region.jetTable + 'Constituents'], True)
    near = nearJets(evp, ak4Jets(view.events, gen, ns['leptons']))
    O = near[:, None][ak.zeros_like(ns['jets'].pt, dtype=np.int64)] & ~J
    cls = {'J': J, 'O': O, 'U': ~J & ~O}
    m = ak.zeros_like(J)
    for c in spec['select']['classes']:
        m = m | cls[c]
    return m


def eventCollection(events, table, channel):
    for name in (table + channel + 'Constituents', table + 'Constituents'):
        if name in events.fields:
            return events[name]
    raise CeecError('no %s(%s)Constituents in the events' % (table, channel))


def particlesPerJet(view, spec):
    """[event][kept jet][particle] after the spec's selection (pt and E PUPPI-scaled if requested)."""
    ns = view.namespace()
    jets, sel = ns['jets'], spec.get('select') or {}
    boson = ns.get('boson')
    if spec['source'] == 'jet':
        c = view.events[view.region.jetTable + 'Constituents']
        nAll = ak.num(view.events[view.region.jetTable])
        byJet = ak.unflatten(eecext.byJet(c, nAll), ak.to_numpy(nAll))[view.jetIdx]
        if set(sel) & {'minFromPV', 'maxAbsDz', 'maxAbsDxy', 'minAbsDxy', 'minPuppi'}:
            evp = eventCollection(view.events, spec.get('eventTable', 'RecoEvtAllJet'), view.region.channel)
            byJet = joinDetails(byJet, evp)
        p = byJet[select(byJet, sel, jets, boson)]
    else:
        evp = eventCollection(view.events, spec['eventTable'], view.region.channel)
        if sel.get('removeZLeptons'):
            evp = removeZLeptons(evp, ns['leptons'], view.region.channel)
        perJet = evp[:, None][ak.zeros_like(jets.pt, dtype=np.int64)]       # the event's particles for each jet
        keep = select(perJet, sel, jets, boson)
        if 'classes' in sel:
            keep = keep & classMask(view, spec, evp, perJet)
        p = perJet[keep]
        if sel.get('puppiWeighted'):
            p = ak.with_field(p, p.pt * p.puppiWeightRaw, 'pt')
            p = ak.with_field(p, p.E * p.puppiWeightRaw, 'E')
    return p


def rows(view, spec, edges, shapeEdges=None):
    """(kept jets, columns) float32 correlator rows of the spec."""
    p = particlesPerJet(view, spec)
    ns = view.namespace()
    flat = ak.flatten(p, axis=1)                                              # [jet][particle]
    if spec['norm'] == 'jetPt':
        norm = ak.to_numpy(ak.flatten(ns['jets'].pt)).astype(np.float64)
    elif spec['norm'] == 'zPt':
        norm = ak.to_numpy(ak.flatten(ak.broadcast_arrays(ns['boson'].pt, ns['jets'].pt)[0])).astype(np.float64)
    else:
        norm = ak.to_numpy(ak.sum(flat.pt, axis=1)).astype(np.float64)
    norm = np.where(norm > 0, norm, 1.0)                                      # empty lists give zero rows anyway
    return correlatorRows(ak.zip({k: flat[k] for k in ('pt', 'eta', 'phi', 'E')}), norm, spec, edges, shapeEdges)


def correlatorRows(cols, norm, spec, edges, shapeEdges=None):
    """rows() from the selected particles cols [jet][particle] (pt, eta, phi, E) and the per-jet norm."""
    if 'shape' not in spec:
        return eecext.projectedENC(cols, norm, spec['N'], spec['n'], edges).astype(np.float32)
    se = SHAPE_EDGES[spec['shape']] if shapeEdges is None else shapeEdges
    xi, phi = (se, np.array([0.0, 1.0])) if spec['shape'] == 'xi' else (np.array([0.0, 1.0]), se)
    full = eecext.resolvedE3C(cols, norm, spec['n'], edges, xi, phi)          # (jets, RL, xi, phi), flow bins
    proj = (full.sum(axis=3) if spec['shape'] == 'xi' else full.sum(axis=2))[:, 1:-1, :-1]   # shape underflow: R_S = 0
    return proj.transpose(0, 2, 1).reshape(len(proj), -1).astype(np.float32)   # R_L fastest
