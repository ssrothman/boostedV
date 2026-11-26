"""A region: one channel at one level (reco or gen) of the boostedV NANO, narrowed by a list of cuts.

Objects seen by expressions (table names: simulation/NANO.md):
  boson    the channel's candidate (<p><ch>Boson, first row)      event level
  leptons  the channel's selected leptons (<p><ch>Leptons)         lepton level
  jets     the level's jets of ch: those with b2b<ch> if the NANO   jet level
           has back-to-back columns, else those without veto<ch>
  met      PuppiMET (reco) or GenMET (gen)                         event level
  event    the whole event record (event.PV.npvsGood, ...)         event level
  eec      entries of one EEC observable, [event][jet][entry]      eec level (histograms only)
A cut's level decides what it removes: event cuts drop events, jet cuts drop jets (and their EEC entries), lepton
cuts drop events in which any selected lepton fails.
Optional reco-level steps, applied after the channel flag and before the cuts:
  jetChoice        a bvana/jetstudy.py variant name (e.g. cf4_clean, the settled jet): keeps only the jet it chooses and
                   the events with one; adds the jet field isBoson (the jet is the generator-boson jet, GenHadV match)
  extraLeptonVeto  {ptMin, muonLevel, electronLevel, ip}: drops events with a VetoMuons/VetoElectrons object passing
                   the definition (bvana/bkgstudy.py levels and IP cuts) that is not one of the channel's leptons
Events must pass <flags>_<ch>, which includes the back-to-back requirement <ch>B2B when the configuration enables it;
such a NANO holds only back-to-back jets, so another channel's or level's event has none for ch.
"""
import awkward as ak
import numpy as np

from . import bkgstudy
from . import ceec as ceecTools
from . import eec as eecTools
from . import frames
from . import jetstudy
from . import settledjet
from .expr import MEMO, Expr, asBool

LEVELS = {'reco': dict(flags='Selection', prefix='', collection='Reco', met='PuppiMET'),
          'gen': dict(flags='GenSelection', prefix='Gen', collection='Gen', met='GenMET')}


class RegionError(ValueError):
    pass


class Region:
    def __init__(self, name, spec, variables, jetTables):
        self.name = name
        unknown = set(spec) - {'level', 'channel', 'cuts', 'weights', 'jetChoice', 'extraLeptonVeto'}
        if unknown:
            raise RegionError('region %s: unknown keys %s' % (name, sorted(unknown)))
        self.level = spec['level']
        if self.level not in LEVELS:
            raise RegionError('region %s: level must be reco or gen' % name)
        self.channel = spec['channel']
        self.jetTable = jetTables[self.level]
        self.jetChoice = spec.get('jetChoice')
        if self.jetChoice is not None:
            variants = jetstudy.buildVariants()
            if self.jetChoice not in variants:
                raise RegionError('region %s: unknown jetChoice variant %r' % (name, self.jetChoice))
            self.variant = variants[self.jetChoice]
        self.veto = spec.get('extraLeptonVeto')
        if self.veto is not None and set(self.veto) != {'ptMin', 'muonLevel', 'electronLevel', 'ip'}:
            raise RegionError('region %s: extraLeptonVeto needs ptMin, muonLevel, electronLevel, ip' % name)
        if (self.jetChoice or self.veto) and self.level != 'reco':
            raise RegionError('region %s: jetChoice and extraLeptonVeto are reco-level' % name)
        self.cuts = [Expr(c, variables) for c in spec.get('cuts', [])]
        for c in self.cuts:
            if c.level == 'eec':
                raise RegionError('region %s: cut %r is per EEC entry; use the histogram cuts' % (name, c.text))
        self.weights = [Expr(w, variables) for w in spec.get('weights', [])]
        for w in self.weights:
            if w.level != 'event':
                raise RegionError('region %s: weight %r is not event-level' % (name, w.text))

    def select(self, events, eventWeight):
        """Applies the cuts; returns (View, cutflow {cut: {'n', 'sumw', 'jets'}}: 'channel', then the cuts)."""
        L = LEVELS[self.level]
        flags = events[L['flags']]
        sel = asBool(flags[self.channel])
        view = View(self, events[sel], eventWeight[sel])
        for w in self.weights:
            view.weight = view.weight * w(view.namespace())
        flow = {'channel': view.count()}
        if self.jetChoice is not None:
            ok, chosen, isBoson = settledjet.choose(FlatEvents(view.events), self.channel, self.variant)
            # var-length [event][1]: a regular index array would select events, not jets
            one = lambda x: ak.from_regular(ak.Array(x[ok][:, None]), axis=1)
            view = View(self, view.events[ok], view.weight[ok], one(chosen), {'isBoson': one(isBoson)})
            flow['jetChoice'] = view.count()
        if self.veto is not None:
            view = view.keepEvents(extraLeptons(view.events, self.channel, self.veto) == 0)
            flow['extraLeptonVeto'] = view.count()
        for c in self.cuts:
            m = asBool(c(view.namespace()))
            if c.level == 'event':
                view = view.keepEvents(m)
            elif c.level == 'lepton':
                view = view.keepEvents(ak.all(m, axis=1))
            else:
                view = view.keepJets(m)
            flow[c.text] = view.count()
        return view, flow


class FlatEvents:
    """Flat branch names (RecoJet_pt, GenHadV_q1_pt) on NanoEvents, for bvana/settledjet.py."""

    def __init__(self, events):
        self.events = events

    def __getitem__(self, name):
        table, field = name.split('_', 1)
        return self.events[table][field]


VETO_COLUMNS = {'mu': ('VetoMuons', ['pt', 'eta', 'phi', 'looseId', 'mediumId', 'tightId', 'pfIsoId', 'dxy', 'dz']),
                'el': ('VetoElectrons', ['pt', 'eta', 'phi', 'cutBased', 'dxy', 'dz'])}
VETO_PAD = 20


def extraLeptons(events, channel, spec):
    """Number per event of veto objects passing spec that are not the channel's leptons (bvana/bkgstudy.countExtra)."""
    L = events[channel + 'Leptons']
    eta, phi = settledjet.pad(L.eta, 2), settledjet.pad(L.phi, 2)
    n = 0
    for flavour, (table, cols) in VETO_COLUMNS.items():
        t = events[table]
        c = {k: settledjet.pad(t[k], VETO_PAD) for k in cols}
        num = ak.to_numpy(ak.num(t.pt))
        if (num > VETO_PAD).any():
            raise ValueError('more than %d %s in an event' % (VETO_PAD, table))
        c['valid'] = np.arange(VETO_PAD)[None, :] < num[:, None]
        level = spec['muonLevel'] if flavour == 'mu' else spec['electronLevel']
        n = n + bkgstudy.countExtra(c, flavour, eta, phi, spec['ptMin'], level, spec['ip'])
    return n


class View:
    """Events of a region, the indices of their kept jets in the full jet table and extra jet fields aligned with them."""

    def __init__(self, region, events, weight, jetIdx=None, jetFields=None):
        self.region, self.events, self.weight = region, events, weight
        self.jetFields = jetFields or {}
        self._L = LEVELS[region.level]
        if jetIdx is None:
            jets = events[region.jetTable]
            idx = ak.local_index(jets.pt)
            b2bName, vetoName = 'b2b' + region.channel, 'veto' + region.channel
            if b2bName in jets.fields:
                jetIdx = idx[jets[b2bName]]
            else:
                jetIdx = idx[~jets[vetoName]] if vetoName in jets.fields else idx
        self.jetIdx = jetIdx
        self._eec = {}
        self._ns = {}
        self.cache = {}   # per-histogram-fill intermediates shared across histograms (bvana/histograms.py)

    def keepEvents(self, mask):
        return View(self.region, self.events[mask], self.weight[mask], self.jetIdx[mask],
                    {k: v[mask] for k, v in self.jetFields.items()})

    def keepJets(self, mask):
        """mask is aligned with the currently kept jets."""
        # awkward accepts a shorter jagged mask silently, so alignment is checked explicitly.
        if not ak.all(ak.num(mask) == ak.num(self.jetIdx)):
            raise ValueError('jet mask not aligned with the kept jets')
        return View(self.region, self.events, self.weight, self.jetIdx[mask], {k: v[mask] for k, v in self.jetFields.items()})

    def count(self):
        return {'n': int(len(self.weight)), 'sumw': float(ak.sum(self.weight)), 'jets': int(ak.sum(ak.num(self.jetIdx)))}

    def entries(self, observable):
        """([event][jet][entry] entries, [event][jet] per-jet table) of an EEC observable for the kept jets."""
        if observable not in self._eec:
            nested = eecTools.entriesByJet(self.events, self._L['collection'], observable)
            perJet = self.events[self._L['collection'] + observable]
            self._eec[observable] = (nested[self.jetIdx], perJet[self.jetIdx])
        return self._eec[observable]

    def namespace(self, observable=None, restFrame=None):
        """Built once per (observable, restFrame); the weight is not part of it, so reweighting a view keeps it valid.
        restFrame (axis, mass): eec gets the bvana/frames.py rest-frame fields."""
        key = (observable, restFrame)
        if key not in self._ns:
            ns = self._namespace(observable)
            if restFrame is not None:
                ns = dict(ns)
                ns[MEMO] = {}
                ns['eec'] = frames.addRestFrame(ns['eec'], self.entries(observable)[1], ns['jets'], *restFrame)
            self._ns[key] = ns
        return self._ns[key]

    def ceecNamespace(self, name, spec, edges):
        """The namespace with eec = the correlator rows of ceec `name` as entries [event][jet][bin] (dR: bin centre,
        weight: value), the flow bins left out."""
        key = ('ceec', name)
        if key not in self._ns:
            ns = dict(self._namespace(None))
            ns[MEMO] = {}
            rows = ceecTools.rows(self, spec, edges)[:, 1:-1].astype(np.float64)
            centre = np.sqrt(edges[1:] * edges[:-1]) if edges[0] > 0 else 0.5 * (edges[1:] + edges[:-1])
            perJet = ak.zip({'dR': ak.from_regular(np.broadcast_to(centre, rows.shape)), 'weight': ak.from_regular(rows)})
            ns['eec'] = ak.unflatten(perJet, ak.to_numpy(ak.num(ns['jets'].pt)))
            self._ns[key] = ns
        return self._ns[key]

    def _namespace(self, observable):
        ev, ch, p = self.events, self.region.channel, self._L['prefix']
        jets = ev[self.region.jetTable][self.jetIdx]
        for k, v in self.jetFields.items():
            jets = ak.with_field(jets, v, k)
        ns = {MEMO: {}, 'event': ev, 'jets': jets, 'met': ev[self._L['met']]}
        if p + ch + 'Boson' in ev.fields:
            ns['boson'] = ak.firsts(ev[p + ch + 'Boson'])
        if p + ch + 'Leptons' in ev.fields:
            ns['leptons'] = ev[p + ch + 'Leptons']
        if observable is not None:
            ns['eec'] = self.entries(observable)[0]
        return ns
