"""Tests of the step-7 additions to bvana: region jetChoice and extraLeptonVeto, ceec:<name> histograms, removeZLeptons
(run from analysis/ in the dev env). The file tests need a step-6-format NANO (default: testdata/step7_dev/DY400_step6b_1000ev.root,
1000 DY PTLL 400-600 events; ANALYSIS_TEST_STEP6NANO overrides) and are skipped without it.
"""
import os
import unittest

import awkward as ak
import numpy as np

from bvana import ceec, eecext
from bvana.config import Config, ConfigError

NANO = os.environ.get('ANALYSIS_TEST_STEP6NANO', os.path.join(os.path.dirname(__file__), '..', '..', 'testdata', 'step7_dev',
                                                              'DY400_step6b_1000ev.root'))
EDGES = np.geomspace(1e-3, 6.0, 31)
XEDGES = np.geomspace(1.0, 1000.0, 31)


def particle(pdgId, pt, eta, phi):
    return {'pdgId': pdgId, 'pt': pt, 'eta': eta, 'phi': phi}


class RemoveZLeptons(unittest.TestCase):
    def test_nearest_same_flavour_and_fsr_photons(self):
        lep = ak.Array([[{'eta': 0.0, 'phi': 0.0}, {'eta': 1.0, 'phi': 2.0}]])
        evp = ak.Array([[particle(13, 50.0, 0.0, 0.001),     # 0 lepton 1: nearest muon -> removed
                         particle(-13, 5.0, 0.0, 0.015),     # 1 a second muon within 0.02 but farther -> kept
                         particle(11, 40.0, 0.0, 0.0005),    # 2 wrong flavour -> kept
                         particle(22, 10.0, 0.05, 0.0),      # 3 FSR photon (dR/pt^2 = 5e-4) -> removed
                         particle(22, 1.5, 0.01, 0.0),       # 4 photon below 2 GeV -> kept
                         particle(22, 30.0, 0.45, 0.0),      # 5 photon beyond 0.4 -> kept
                         particle(22, 3.0, 0.3, 0.0),        # 6 dR/pt^2 = 0.033 < 0.05 -> removed
                         particle(22, 2.5, 0.35, 0.0),       # 7 dR/pt^2 = 0.056 > 0.05 -> kept
                         particle(-13, 30.0, 1.0, 2.0 + 0.019),  # 8 lepton 2 at dR 0.019 -> removed
                         particle(211, 20.0, 1.0, 2.0)]])    # 9 hadron at lepton 2 -> kept
        out = ceec.removeZLeptons(evp, lep, 'Zmumu')
        kept = [(p['pdgId'], p['pt']) for p in ak.to_list(out)[0]]
        self.assertEqual(kept, [(-13, 5.0), (11, 40.0), (22, 1.5), (22, 30.0), (22, 2.5), (211, 20.0)])

    def test_electron_channel_and_no_candidate(self):
        lep = ak.Array([[{'eta': 0.0, 'phi': 0.0}, {'eta': 2.0, 'phi': 0.0}]])
        evp = ak.Array([[particle(13, 50.0, 0.0, 0.0), particle(-11, 50.0, 0.0, 0.001), particle(11, 9.0, 2.03, 0.0)]])
        kept = [p['pdgId'] for p in ak.to_list(ceec.removeZLeptons(evp, lep, 'Zee'))[0]]
        self.assertEqual(kept, [13, 11])   # the second electron is 0.03 away: no candidate, nothing removed


class GenMatch(unittest.TestCase):
    def test_nearest_within_cut(self):
        jets = ak.Array([[{'eta': 0.0, 'phi': 0.0}, {'eta': 1.0, 'phi': 1.0}], [{'eta': 0.0, 'phi': 3.1}]])
        gen = ak.Array([[{'eta': 0.5, 'phi': 0.0}, {'eta': 0.1, 'phi': 0.1}, {'eta': 1.0, 'phi': 1.45}],   # 1.45: dR 0.45 > 0.4
                        [{'eta': 0.0, 'phi': -3.1}]])                                                   # across pi: dR 0.083
        self.assertEqual(ak.to_list(ceec.genMatch(jets, gen)), [[1, -1], [0]])


class ExtraLeptons(unittest.TestCase):
    def test_no_truncation(self):
        """25 veto muons, only the 23rd passes (pt 15, loose, pfIsoId 2, IP); the pair is elsewhere."""
        from bvana.region import extraLeptons
        mu = [{'pt': 6.0, 'eta': 0.1 * k, 'phi': 1.0, 'looseId': True, 'mediumId': False, 'tightId': False, 'pfIsoId': 2,
               'dxy': 0.0, 'dz': 0.0} for k in range(25)]
        mu[22]['pt'] = 15.0
        ev = ak.zip({'ZmumuLeptons': ak.Array([[{'eta': -2.0, 'phi': 0.0}, {'eta': 2.0, 'phi': 3.0}]]),
                     'VetoMuons': ak.Array([mu]),
                     'VetoElectrons': ak.Array([[{'pt': 50.0, 'eta': 0.0, 'phi': 0.0, 'cutBased': 0, 'dxy': 0.0, 'dz': 0.0}]])},
                    depth_limit=1)
        spec = {'ptMin': 10.0, 'muonLevel': 2, 'electronLevel': 1, 'ip': 1}
        self.assertEqual(list(extraLeptons(ev, 'Zmumu', spec)), [1])


def flatEvent(jets, ak4):
    """One-event flat columns for settledjet.choose: Zmumu with pT(ll) 300 at phi pi, a generator Z along phi 0, jets [(pt, eta, phi)]
    (tight ID, 10 constituents) and selected AK4 jets [(pt, eta, phi)]."""
    from bvana import settledjet as sj
    col = lambda v, dtype=float: ak.unflatten(np.asarray(v, dtype=dtype), [len(v)])
    a = {'RecoJet_' + c: col([0.0] * len(jets)) for c in sj.JET_COLS_RECO}
    for c, k in (('pt', 0), ('jecPt', 0), ('rawPt', 0), ('eta', 1), ('phi', 2)):
        a['RecoJet_' + c] = col([j[k] for j in jets])
    a['RecoJet_jetId'] = col([2] * len(jets), np.int64)
    a['RecoJet_nConstituents'] = col([10] * len(jets), np.int64)
    for c, k in (('pt', 0), ('eta', 1), ('phi', 2)):
        a['AK4Jet_' + c] = col([j[k] for j in ak4])
    a['AK4Jet_jetId'] = col([2] * len(ak4), np.int64)
    a.update({'ZmumuLeptons_eta': col([2.0, -2.0]), 'ZmumuLeptons_phi': col([3.0, 3.0]),
              'ZmumuBoson_pt': col([300.0]), 'ZmumuBoson_phi': col([np.pi])})
    gen = dict(found=1, pdgId=23, pt=300.0, eta=0.0, phi=0.0, mass=91.0, q1_pt=150.0, q1_eta=0.1, q1_phi=0.0, q2_pt=150.0,
               q2_eta=-0.1, q2_phi=0.0, dRqq=0.2)
    a.update({'GenHadV_' + c: ak.Array([gen[c]]) for c in sj.GENV})
    return a


class ChooseNoTruncation(unittest.TestCase):
    def test_jet_beyond_padding(self):
        """12 leading jets outside |eta| < 2.4; the 13th is the only candidate."""
        from bvana import jetstudy, settledjet
        jets = [(500.0 - k, 3.0, 0.0) for k in range(12)] + [(300.0, 0.0, 0.0)]
        ok, chosen, isB = settledjet.choose(flatEvent(jets, []), 'Zmumu', jetstudy.buildVariants()['cf4_clean'])
        self.assertEqual((list(ok), list(chosen), list(isB)), ([True], [12], [True]))

    def test_ak4_beyond_padding(self):
        """25 AK4 jets; only the 25th is farther than 1.2 from the chosen jet, so only it can veto (alpha 0)."""
        from bvana import jetstudy, settledjet
        ak4 = [(30.0, 0.0, 0.02 * k) for k in range(24)] + [(30.0, 0.0, 2.0)]
        v = jetstudy.buildVariants()
        ok, _, _ = settledjet.choose(flatEvent([(300.0, 0.0, 0.0)], ak4), 'Zmumu', v['alpha0'])
        self.assertEqual(list(ok), [False])
        ok, _, _ = settledjet.choose(flatEvent([(300.0, 0.0, 0.0)], ak4[:24]), 'Zmumu', v['alpha0'])
        self.assertEqual(list(ok), [True])


def config(select=None, source='jet', eventTable='RecoEvtAllJet'):
    spec = {'source': source, 'N': 2, 'n': 1.0, 'bins': {'edges': EDGES.tolist()}, 'norm': 'jetPt'}
    if source == 'event':
        spec['eventTable'] = eventTable
    if select:
        spec['select'] = select
    return Config({
        'regions': {'R': {'level': 'reco', 'channel': 'Zmumu', 'jetChoice': 'cf4_clean',
                          'extraLeptonVeto': {'ptMin': 10.0, 'muonLevel': 2, 'electronLevel': 1, 'ip': 1}}},
        'ceec': {'c': spec},
        'histograms': {'h': {'granularity': 'ceec:c', 'axes': [{'var': 'eec.dR * jets.pt', 'bins': {'edges': XEDGES.tolist()}, 'name': 'x'},
                                                                 {'var': 'jets.isBoson', 'bins': {'integer': [0, 2]}, 'name': 'b'}]}}})


class ConfigChecks(unittest.TestCase):
    def test_errors(self):
        with self.assertRaisesRegex(ConfigError, 'unknown jetChoice'):
            Config({'regions': {'R': {'level': 'reco', 'channel': 'Zmumu', 'jetChoice': 'nope'}}})
        with self.assertRaisesRegex(ConfigError, 'reco-level'):
            Config({'regions': {'R': {'level': 'gen', 'channel': 'Zmumu', 'jetChoice': 'cf4_clean'}}})
        with self.assertRaisesRegex(ConfigError, 'unknown ceec'):
            Config({'regions': {'R': {'level': 'reco', 'channel': 'Zmumu'}},
                    'histograms': {'h': {'granularity': 'ceec:x', 'axes': [{'var': 'eec.dR', 'bins': {'regular': [2, 0, 1]}}]}}})
        with self.assertRaisesRegex(ConfigError, 'removeZLeptons'):
            config({'removeZLeptons': True})
        with self.assertRaisesRegex(ConfigError, 'classes must be'):
            config({'classes': ['J', 'X']}, 'event')


@unittest.skipUnless(os.path.exists(NANO), 'no step-6 dev NANO %s' % NANO)
class OnFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import uproot
        from coffea.nanoevents import NanoEventsFactory

        from bvana.schema import BoostedVSchema
        cls.events = NanoEventsFactory.from_root({NANO: 'Events'}, schemaclass=BoostedVSchema, mode='eager').events()
        cls.flat = uproot.open(NANO)['Events'].arrays(library='ak')

    def select(self, cfg):
        sel = self.events[self.events.Selection.Zmumu]
        return cfg.regions['R'].select(sel, sel.genWeight)

    def test_jet_choice_is_the_leading_candidate(self):
        """Independent of jetstudy: the chosen jet is the leading jet with pt >= 200, |eta| <= 2.4, TightLepVeto and dR >= 0.8 to
        both leptons (jetId bit 2, the production's TightLepVeto); one jet per event."""
        view, flow = self.select(config())
        self.assertGreater(flow['jetChoice']['n'], 100)
        jets, idx = view.namespace()['jets'], view.jetIdx
        self.assertTrue(ak.all(ak.num(idx) == 1))
        ev = view.events
        J, L = ev.RecoJet, ev.ZmumuLeptons
        dRl = np.minimum(J.delta_r(L[:, 0]), J.delta_r(L[:, 1]))
        cand = (J.pt >= 200) & (abs(J.eta) <= 2.4) & ((J.jetId & 2) == 2) & (dRl >= 0.8)
        lead = ak.argmax(ak.where(cand, J.pt, -1.0), axis=1)
        self.assertEqual(ak.to_list(ak.flatten(idx)), ak.to_list(lead))
        self.assertEqual(ak.to_list(ak.flatten(jets.pt)), ak.to_list(J.pt[ak.local_index(J.pt) == lead][:, 0]))

    def test_isBoson_follows_the_events(self):
        """jets.isBoson after the veto equals settledjet.choose on the flat columns of the same events."""
        from bvana import jetstudy, settledjet
        view, _ = self.select(config())
        evt = ak.to_numpy(view.events.event)
        flat = self.flat[np.isin(ak.to_numpy(self.flat['event']), evt)]
        ok, _, isB = settledjet.choose(flat, 'Zmumu', jetstudy.buildVariants()['cf4_clean'])
        order = {e: i for i, e in enumerate(ak.to_numpy(flat['event']))}
        exp = [bool(isB[order[e]]) for e in evt]
        got = ak.to_list(ak.flatten(view.namespace()['jets'].isBoson))
        self.assertEqual(got, exp)
        self.assertTrue(any(exp) and not all(exp))

    def test_veto_matches_an_explicit_count(self):
        cfg = config()
        sel = self.events[self.events.Selection.Zmumu]
        view, flow = cfg.regions['R'].select(sel, sel.genWeight)
        before = flow['jetChoice']['n']
        nExtra = []
        # recompute on the jetChoice events: muon loose + pfIsoId >= 2, electron cutBased >= 1, pt > 10, IP; not the pair
        cfgNoVeto = Config({'regions': {'R': {'level': 'reco', 'channel': 'Zmumu', 'jetChoice': 'cf4_clean'}}})
        v0, _ = cfgNoVeto.regions['R'].select(sel, sel.genWeight)
        for e in ak.to_list(v0.events[['VetoMuons', 'VetoElectrons', 'ZmumuLeptons']]):
            pair = [(l['eta'], l['phi']) for l in e['ZmumuLeptons'][:2]]
            def own(o):
                return any(np.hypot(o['eta'] - a, (o['phi'] - b + np.pi) % (2 * np.pi) - np.pi) < 0.01 for a, b in pair)
            ip = lambda o: abs(o['dxy']) < 0.2 and abs(o['dz']) < 0.5
            n = sum(1 for m in e['VetoMuons'] if m['pt'] > 10 and ip(m) and m['looseId'] and m['pfIsoId'] >= 2 and not own(m))
            n += sum(1 for x in e['VetoElectrons'] if x['pt'] > 10 and ip(x) and x['cutBased'] >= 1 and not own(x))
            nExtra.append(n)
        self.assertEqual(flow['extraLeptonVeto']['n'], sum(1 for n in nExtra if n == 0))
        self.assertLess(flow['extraLeptonVeto']['n'], before)   # the veto acts on this file

    def check(self, select, source, particles, eventTable='RecoEvtAllJet'):
        cfg = config(select, source, eventTable)
        view, _ = self.select(cfg)
        h = cfg.histograms['h'].fill(view)
        ns = view.namespace()
        jets = ns['jets']
        parts = particles(view, ns)
        rows = eecext.projectedENC(parts, ak.to_numpy(ak.flatten(jets.pt)).astype(float), 2, 1.0, EDGES)[:, 1:-1]
        centre = np.sqrt(EDGES[1:] * EDGES[:-1])
        x = centre[None, :] * ak.to_numpy(ak.flatten(jets.pt))[:, None]
        w = rows * ak.to_numpy(view.weight)[:, None]
        isB = ak.to_numpy(ak.flatten(jets.isBoson)).astype(int)
        for b in (0, 1):
            m = isB == b
            exp, _ = np.histogram(x[m].ravel(), bins=XEDGES, weights=w[m].ravel())
            np.testing.assert_allclose(h.values()[:, b], exp, rtol=2e-6, atol=1e-9)
        self.assertGreater(h.values().sum(), 0)

    def test_jet_charged(self):
        def parts(view, ns):
            c = view.events.RecoJetConstituents
            c = c[(c.iJet == ak.flatten(view.jetIdx)) & (c.charge != 0)]
            return ak.zip({k: c[k] for k in ('pt', 'eta', 'phi', 'E')})
        self.check({'charged': True}, 'jet', parts)

    def test_event_hemisphere_puppi(self):
        def parts(view, ns):
            c = view.events.RecoEvtAllJetZmumuConstituents
            dphi = abs((c.phi - ns['boson'].phi + np.pi) % (2 * np.pi) - np.pi)
            c = c[(c.puppiWeightRaw > 0) & (dphi > np.pi / 2)]
            return ak.zip({'pt': c.pt * c.puppiWeightRaw, 'eta': c.eta, 'phi': c.phi, 'E': c.E * c.puppiWeightRaw})
        self.check({'hemisphere': True, 'puppiWeighted': True}, 'event', parts)

    def classParts(self, view, ns, classes, gen):
        """Per-event loop: J = srcIdx in the kept jet (gen: the nearest GenJet within 0.4 of it), O = not J and within 0.4 of
        an AK4 jet with pt > 30 (reco: jetId bit 2) at least 0.4 from both leptons, U = the rest."""
        pre = 'Gen' if gen else 'Reco'
        cols = ['%sEvtAllJetZmumuConstituents' % pre, '%sJetConstituents' % pre, 'GenJet', 'GenAK4Jet' if gen else 'AK4Jet', 'ZmumuLeptons']
        evs = ak.to_list(view.events[cols])
        kept = ak.to_list(ak.flatten(view.jetIdx))
        jets = ak.to_list(ak.flatten(ns['jets'][['eta', 'phi']]))
        dr = lambda a, b: np.hypot(a['eta'] - b['eta'], (a['phi'] - b['phi'] + np.pi) % (2 * np.pi) - np.pi)
        out, counts = [], dict(J=0, O=0, U=0)
        for e, k, j in zip(evs, kept, jets):
            if gen:
                d = [dr(j, g) for g in e['GenJet']]
                k = int(np.argmin(d)) if d and min(d) < 0.4 else -1
            members = {c['srcIdx'] for c in e[cols[1]] if c['iJet'] == k}
            ak4 = [a for a in e[cols[3]] if a['pt'] > 30 and (gen or a['jetId'] & 2) and all(dr(a, l) >= 0.4 for l in e['ZmumuLeptons'][:2])]
            sel = []
            for p in e[cols[0]]:
                if p['srcIdx'] in members and (gen or p['source'] == 0):
                    c = 'J'
                elif any(dr(p, a) < 0.4 for a in ak4):
                    c = 'O'
                else:
                    c = 'U'
                counts[c] += 1
                if c in classes:
                    sel.append({f: p[f] for f in ('pt', 'eta', 'phi', 'E')})
            out.append(sel)
        self.assertTrue(all(counts.values()), counts)
        return ak.Array(out)

    def test_classes_reco(self):
        for classes in (['J'], ['O'], ['U'], ['O', 'U']):
            with self.subTest(classes=classes):
                self.check({'classes': classes, 'lostTracks': True}, 'event', lambda v, ns: self.classParts(v, ns, classes, False))

    def test_classes_gen(self):
        for classes in (['J'], ['O']):
            with self.subTest(classes=classes):
                self.check({'classes': classes}, 'event', lambda v, ns: self.classParts(v, ns, classes, True), 'GenEvtAllJet')


if __name__ == '__main__':
    unittest.main()
