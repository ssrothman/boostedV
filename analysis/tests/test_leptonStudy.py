"""Tests of leptonStudy: pair categories, acceptance and the per-variant summary on hand-built events."""
import unittest

import awkward as ak
import numpy as np

import scriptpaths  # noqa: F401
import leptonStudy as ls


def genZ(found, flavour, postm, postp, dm=(50.0, 0.0, 0.0), dp=(40.0, 0.0, 3.14159)):
    return {'found': found, 'flavour': flavour, 'postm_pt': postm, 'postp_pt': postp, 'dressm_pt': dm[0], 'dressm_eta': dm[1],
            'dressm_phi': dm[2], 'dressp_pt': dp[0], 'dressp_eta': dp[1], 'dressp_phi': dp[2]}


def cand(cls, genPt, pt=40.0, dxy=0.0, dz=0.0):
    return {'genClass': cls, 'genPt': genPt, 'pt': pt, 'dxy': dxy, 'dz': dz}


def pair(variant, flavour, lead, sub, mass=90.0, pt=10.0, iso=(0.0, 0.0), isoNoPartner=(0.0, 0.0)):
    return {'variant': variant, 'flavour': flavour, 'lead': lead, 'sub': sub, 'pt': pt, 'eta': 0.0, 'phi': 0.0, 'mass': mass,
            'leadIso': iso[0], 'subIso': iso[1], 'leadIsoNoPartner': isoNoPartner[0], 'subIsoNoPartner': isoNoPartner[1]}


# Muon variants 0 and 1, electron variant 2. Event weights 2, 1, 4, 1, 1.
EVENTS = ak.Array([
    # 0: Z -> mumu (pt 49.9 / 40): variant 0 selects the true pair (genPt close to the Z leptons, crossed order for the check),
    #    variant 1 a pair with a non-lepton (class 0)
    {'weight': 2.0, 'GenZ': genZ(True, 13, 49.9, 40.0),
     'Var': [pair(0, 0, 0, 1), pair(1, 0, 2, 1)], 'Mu': [cand(1, 40.0), cand(1, 49.9), cand(0, 0.0)], 'El': []},
    # 1: Z -> mumu, nothing selected
    {'weight': 1.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'Var': [], 'Mu': [], 'El': []},
    # 2: no Z (WW-like), variant 0 selects two prompt muons from W decays: wrong leptons
    {'weight': 4.0, 'GenZ': genZ(False, 0, 0.0, 0.0, (0, 0, 0), (0, 0, 0)),
     'Var': [pair(0, 0, 0, 1)], 'Mu': [cand(2, 30.0), cand(2, 25.0)], 'El': []},
    # 3: Z -> ee, electron variant 2 selects the true pair
    {'weight': 1.0, 'GenZ': genZ(True, 11, 60.0, 30.0, (60, 0.0, 0.0), (30, 0.0, 3.14159)),
     'Var': [pair(2, 1, 0, 1)], 'Mu': [], 'El': [cand(1, 60.0), cand(1, 30.0)]},
    # 4: Z -> mumu, variant 0 selects two class-1 muons that are not the Z pair (a second Z in the event): wrong leptons
    {'weight': 1.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'Var': [pair(0, 0, 0, 1)],
     'Mu': [cand(1, 70.0), cand(1, 20.0)], 'El': []},
])
NAMES, FLAV = ['mu_a', 'mu_b', 'el_c'], [0, 0, 1]


class Categories(unittest.TestCase):
    def test_pair_category(self):
        cat = ls.pairCategory(ak.Array([1, 1, 2, 1, 1, 1, 3, 4]), ak.Array([1, 1, 2, 0, 1, 1, 1, 1]),
                              ak.Array([49.9, 40.0, 30.0, 49.9, 70.0, 49.9, 49.9, 49.9]),
                              ak.Array([40.0, 49.9, 25.0, 0.0, 20.0, 40.0, 40.0, 40.0]),
                              ak.Array([True, True, False, True, True, False, True, True]),
                              ak.Array([49.9] * 8), ak.Array([40.0] * 8))
        # straight, crossed, wrong (prompt, no Z), not a lepton, wrong (other leptons), matching pT but no Z in the event
        # (wrong), non-prompt (not a lepton), other flavour (not a lepton)
        self.assertEqual(cat.tolist(), [0, 0, 1, 2, 1, 1, 2, 2])

    def test_tolerance_is_relative(self):
        self.assertTrue(ls.isClose(49.9, 50.0))
        self.assertFalse(ls.isClose(45.0, 50.0))

    def test_acceptance(self):
        genz = ak.Array([genZ(True, 13, 49.9, 40.0), genZ(True, 13, 49.9, 40.0, dp=(10.0, 0.0, 0.0)),
                         genZ(True, 11, 49.9, 40.0), genZ(True, 13, 49.9, 40.0, dp=(40.0, 2.6, 0.0))])
        self.assertEqual(ls.inAcceptance(genz, 13, (45, 15), 2.5).tolist(), [True, False, False, False])
        self.assertEqual(ls.inAcceptance(genz, 13, (5, 5), 2.5).tolist(), [True, True, False, False])


class Summary(unittest.TestCase):
    def setUp(self):
        accept = {13: ls.inAcceptance(EVENTS['GenZ'], 13, (5, 5), 2.5), 11: ls.inAcceptance(EVENTS['GenZ'], 11, (5, 5), 2.5)}
        self.rows = {r['variant']: r for r in ls.summarize(EVENTS, 10.0, NAMES, accept, FLAV)}

    def test_muon_variant_a(self):
        r = self.rows['mu_a']
        # den: events 0, 1, 4 (weights 2 + 1 + 1); true: event 0 (2); wrong: events 2 and 4 (4 + 1)
        self.assertEqual((r['den'], r['true'], r['wrong'], r['notLepton']), (4.0, 2.0, 5.0, 0.0))
        self.assertAlmostEqual(r['eff'], 0.5)
        self.assertAlmostEqual(r['wrongRate'], 0.5)
        self.assertAlmostEqual(r['effErr'], np.sqrt(0.25 * (4 + 1 + 1)) / 4)

    def test_muon_variant_b_and_electron(self):
        b = self.rows['mu_b']
        self.assertEqual((b['true'], b['wrong'], b['notLepton']), (0.0, 0.0, 2.0))
        self.assertAlmostEqual(b['notLeptonRate'], 0.2)
        e = self.rows['el_c']
        self.assertEqual((e['den'], e['true'], e['wrong'], e['notLepton']), (1.0, 1.0, 0.0, 0.0))
        self.assertAlmostEqual(e['eff'], 1.0)


class Resolution(unittest.TestCase):
    def test_true_pairs_only(self):
        # event 0's true pair has mass 90 against a dressed gen pair of 2 sqrt(50*40) = 89.4 (back to back, same eta)
        rows = {r['variant']: r for r in ls.resolution(EVENTS, NAMES, FLAV)}
        self.assertEqual(rows['mu_a']['n'], 1)
        self.assertAlmostEqual(rows['mu_a']['massMedian'], 90.0 / (2 * np.sqrt(2000.0)) - 1, places=3)
        self.assertEqual(rows['mu_b']['n'], 0)
        self.assertTrue(np.isnan(rows['mu_b']['massMedian']))
        self.assertEqual(ls.robustWidth([1.0, 1.0, 1.0])[1], 0.0)

    def test_resolution_histograms(self):
        h = ls.resolutionHists(EVENTS, NAMES, FLAV)
        r = {x['variant']: x for x in ls.resolution(EVENTS, NAMES, FLAV)}
        self.assertEqual(h['mu_a']['n'], 1)
        self.assertEqual(int(h['mu_a']['mass'].sum()), 1)
        # one entry: the median is the centre of the bin that holds the value to within the bin width
        med, _ = ls.histQuantiles(h['mu_a']['mass'])
        self.assertAlmostEqual(med, r['mu_a']['massMedian'], delta=2.0 / 2000 * 2)
        self.assertEqual(h['mu_b']['n'], 0)
        self.assertTrue(np.isnan(ls.histQuantiles(h['mu_b']['mass'])[0]))

    def test_hist_quantiles(self):
        x = np.random.RandomState(1).normal(0.01, 0.05, 20000)
        h = np.histogram(np.clip(x, -1, 1 - 1e-9), ls.RES_EDGES)[0]
        med, width = ls.histQuantiles(h)
        ref = ls.robustWidth(x)
        self.assertAlmostEqual(med, ref[0], delta=2e-3)
        self.assertAlmostEqual(width, ref[1], delta=2e-3)


class Trigger(unittest.TestCase):
    def test_or_and_binning(self):
        ev = ak.Array([{'weight': w, 'HLT': h} for w, h in
                       [(1.0, {'a': True, 'b': False}), (3.0, {'a': False, 'b': True}), (1.0, {'a': False, 'b': False}),
                        (2.0, {'a': True, 'b': False}), (5.0, {'a': True, 'b': True})]])
        mask = ak.Array([True, True, True, True, False])      # the last event is outside the denominator
        x = ak.Array([10.0, 10.0, 30.0, 30.0, 10.0])
        r = ls.triggerEfficiency(ev, mask, {'a': ['a'], 'a|b': ['a', 'b']}, x, [0, 20, 40])
        # bin 0: events 0 (w 1, a) and 1 (w 3, b); bin 1: events 2 (w 1, none) and 3 (w 2, a)
        np.testing.assert_allclose(r['a'][0], [1 / 4, 2 / 3])
        np.testing.assert_allclose(r['a|b'][0], [1.0, 2 / 3])
        np.testing.assert_allclose(r['a|b'][1][0], 0.0, atol=1e-12)   # efficiency 1 has no binomial error
        self.assertGreater(r['a'][1][1], 0)

    def test_chunk_counts_add_up(self):
        ev = ak.Array([{'weight': w, 'HLT': {'a': h}} for w, h in [(1.0, True), (3.0, False), (1.0, False), (2.0, True), (4.0, True)]])
        mask = ak.Array([True] * 5)
        x = ak.Array([10.0, 10.0, 30.0, 30.0, 30.0])
        whole = ls.triggerEfficiency(ev, mask, {'a': ['a']}, x, [0, 20, 40])['a']
        c1 = ls.triggerCounts(ev[:2], mask[:2], {'a': ['a']}, x[:2], [0, 20, 40])
        c2 = ls.triggerCounts(ev[2:], mask[2:], {'a': ['a']}, x[2:], [0, 20, 40])
        eff, err = ls.efficiencies(c1[0] + c2[0], c1[1] + c2[1], {'a': c1[2]['a'] + c2[2]['a']})['a']
        np.testing.assert_allclose(eff, whole[0])
        np.testing.assert_allclose(err, whole[1])
        self.assertGreater(err[1], 0)


def fullGenZ(dm, dp, post=None, found=True, flavour=13):
    """GenZ record with hard, post and dressed leptons given as (pt, eta, phi) of the negative (m) and positive (p) lepton."""
    post = post or (dm, dp)
    rec = {'found': found, 'flavour': flavour}
    for level, (m, p) in (('hard', (dm, dp)), ('post', post), ('dress', (dm, dp))):
        for sign, v in (('m', m), ('p', p)):
            for k, x in zip(('pt', 'eta', 'phi'), v):
                rec['%s%s_%s' % (level, sign, k)] = x
    return rec


def lepton(pt, eta, phi, genPt, cls=1, dxy=0.0, dz=0.0):
    return {'pt': pt, 'eta': eta, 'phi': phi, 'genClass': cls, 'genPt': genPt, 'dxy': dxy, 'dz': dz}


class Binned(unittest.TestCase):
    def test_reco_acceptance(self):
        z = lambda dm, dp, flavour=13: fullGenZ(dm, dp, flavour=flavour)
        genz = ak.Array([z((50, 0, 0), (40, 0, np.pi)),          # in
                         z((50, 0, 0), (40, 2.5, np.pi)),        # |eta| above 2.4
                         z((20, 1.2, 0), (20, -1.2, np.pi)),     # lead below 27 (mass 72 inside the window)
                         z((26.5, 1.2, 0), (26.5, -1.2, np.pi)),  # lead between 26 and 27: out (nominal muon threshold 27)
                         z((50, 0, 0), (50, 0, 0.5)),            # mass 2 sqrt(...) too small
                         z((50, 0, 0), (40, 0, np.pi), flavour=11),   # electron lead above 35 in
                         z((50, 1.5, 0), (40, 0, np.pi), flavour=11)])   # electron in the ECAL gap
        self.assertEqual(ls.recoAcceptance(genz, 13).tolist(), [True, False, False, False, False, False, False])
        self.assertEqual(ls.recoAcceptance(genz, 11).tolist(), [False, False, False, False, False, True, False])
        self.assertEqual(ls.recoAcceptance(genz, 13, leadMin=10).tolist(), [True, False, True, True, False, False, False])

    def test_electron_lead_option(self):
        genz = ak.Array([fullGenZ((34, 0.8, 0), (34, -0.8, np.pi), flavour=11)])   # mass 91 GeV, lead 34
        old = (dict(ls.NOMINAL[11]), ls.RECO_ACCEPT[11])
        try:
            self.assertEqual(ls.recoAcceptance(genz, 11).tolist(), [False])
            ls.setElectronLead(33)
            self.assertEqual(ls.recoAcceptance(genz, 11).tolist(), [True])
            self.assertEqual(ls.NOMINAL[11]['lead'], 33)
            self.assertEqual(ls.RECO_ACCEPT[11][0], (33, 15))
        finally:
            ls.NOMINAL[11].update(old[0])
            ls.RECO_ACCEPT[11] = old[1]

    def test_summary_bins_denominator_by_gen_and_fakes_by_reco(self):
        # event 0: Z (gen pair pt 10, bin 0): true pair, reco pair pt 60 is irrelevant; event 1: no Z, wrong pair of reco pt 60 (bin 2)
        ev = ak.Array([
            {'weight': 2.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'Var': [pair(0, 0, 0, 1, pt=10.0)], 'Mu': [cand(1, 40.0), cand(1, 49.9)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]},
            {'weight': 3.0, 'GenZ': genZ(False, 0, 0.0, 0.0, (0, 0, 0), (0, 0, 0)), 'Var': [pair(0, 0, 0, 1, pt=60.0)],
             'Mu': [cand(2, 30.0), cand(2, 25.0)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]}])
        accept = {13: ls.inAcceptance(ev['GenZ'], 13, (5, 5), 2.5), 11: ls.inAcceptance(ev['GenZ'], 11, (5, 5), 2.5)}
        reco = {13: ak.Array([False, True]), 11: ak.Array([False, False])}      # only event 1 (no Z) is in the reco acceptance
        r = ls.binnedSummary(ev, ['mu_a'], accept, [0], reco)['mu_a']
        np.testing.assert_allclose(r['den'], [2.0] + [0] * 9)
        np.testing.assert_allclose(r['true'], [2.0] + [0] * 9)
        np.testing.assert_allclose(r['wrong'], [0, 0, 3.0] + [0] * 7)
        np.testing.assert_allclose(r['wrong2'], [0, 0, 9.0] + [0] * 7)
        # the reco-acceptance denominator holds event 1 only (gen pt 0: first bin) and event 1 has no true pair
        np.testing.assert_allclose(r['denReco'], [3.0] + [0] * 9)
        np.testing.assert_allclose(r['trueReco'], [0] * 10)

    def test_trigger_joint_counts(self):
        paths = sorted({p for ps in ls.TRIGGER_SETS[13].values() for p in ps} | {p for ps in ls.TRIGGER_SETS[11].values() for p in ps})
        def hlt(*fired):
            return {p: (p in fired) for p in paths}
        ev = ak.Array([
            {'weight': 2.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'HLT': hlt('HLT_Mu50')},
            {'weight': 1.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'HLT': hlt('HLT_Mu50', 'HLT_IsoMu24')},
            {'weight': 4.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'HLT': hlt('HLT_IsoMu24')},
            {'weight': 8.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'HLT': hlt()}])
        accept = {13: ak.Array([True, True, True, False]), 11: ak.Array([False] * 4)}     # the last event is outside the acceptance
        t = ls.triggerBinned(ev, accept)['13']
        i, j = t['paths'].index('HLT_Mu50'), t['paths'].index('HLT_IsoMu24')
        self.assertEqual(t['den'][0], 7.0)
        self.assertEqual((t['joint'][0, i, i], t['joint'][0, j, j], t['joint'][0, i, j]), (3.0, 5.0, 1.0))
        self.assertEqual((t['jointRaw'][0, i, i], t['jointRaw'][0, j, j], t['jointRaw'][0, i, j]), (2, 2, 1))
        self.assertEqual(t['sets']['IsoMu24|Mu50|Cascade100|TkMu100'][0], 7.0)
        self.assertEqual(t['sets']['Mu50'][0], 3.0)

    def test_resolution_known_values(self):
        # gen: negative lepton 50 GeV at phi 0 (post-radiation pt 49.9), positive 40 GeV at phi pi. Reco: lead 49 GeV (matches the
        # negative one through genPt) displaced by (eta 0.02, phi 0.01); sub 40 GeV at phi -pi + 0.0102 (the same as pi + 0.0102: wrap-around),
        # pair mass 95, pair axis displaced by (0.05, 0.03).
        gz = fullGenZ((50.0, 0.0, 0.0), (40.0, 0.0, np.pi), post=((49.9, 0.0, 0.0), (40.0, 0.0, np.pi)))
        row = pair(0, 0, 0, 1, mass=95.0, pt=11.0)
        row.update(eta=0.05, phi=0.03)
        ev = ak.Array([{'weight': 1.0, 'GenZ': gz, 'Var': [row],
                        'Mu': [lepton(49.0, 0.02, 0.01, 49.9), lepton(40.0, 0.0, -np.pi + 0.0102, 40.0)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]}])
        r = ls.resolutionBinned(ev, ['mu_a'], [0], {'mu_a'})['mu_a']
        edges = ls.QUANTITY_EDGES
        at = lambda q, value: np.searchsorted(edges[q], value, side='right') - 1
        # lead: -0.02 against the dressed 50 GeV lepton, filed in the bin of the generator pt [50, 100) (index 4), not of the reco pt (49)
        h = r['dress']['lepPt']
        self.assertEqual(h.sum(), 2)
        self.assertEqual(h[4, at('lepPt', -0.02)], 1)
        self.assertEqual(h[3, at('lepPt', 0.0)], 1)      # sub: dressed 40 GeV, bin [30, 50)
        # the lead lepton is 0.0224 and the sub 0.0102 from its generator lepton (the sub's phi wraps around)
        d = r['dress']['lepDR']
        self.assertEqual(d[4, at('lepDR', np.hypot(0.02, 0.01))], 1)
        self.assertEqual(d[3, at("lepDR", 0.0102)], 1)
        # pair: pt 11 against 10, mass 95 against 2 sqrt(2000)
        self.assertEqual(r['dress']['pairPt'][0, at('pairPt', 0.1)], 1)
        self.assertEqual(r['dress']['pairMass'][0, at('pairMass', 95.0 / np.sqrt(8000.0) - 1)], 1)
        self.assertEqual(r['dress']['pairDR'][0, at('pairDR', np.hypot(0.05, 0.03))], 1)
        a = np.array([49.0 * np.cos(0.01), 49.0 * np.sin(0.01), 49.0 * np.sinh(0.02)])
        b = np.array([40.0 * np.cos(np.pi + 0.0102), 40.0 * np.sin(np.pi + 0.0102), 0.0])
        angle = np.arccos(a @ b / np.linalg.norm(a) / np.linalg.norm(b))
        self.assertEqual(r['dress']['pairAngle'][0, at('pairAngle', angle - np.pi)], 1)
        # post-radiation reference: the lead lepton is 49 / 49.9 - 1 = -0.018
        self.assertEqual(r['post']['lepPt'][4, at('lepPt', 49 / 49.9 - 1)], 1)
        self.assertEqual(r['hard']['lepPt'].sum(), 2)

    def test_resolution_uses_the_dressed_lepton_columns_when_present(self):
        gz = fullGenZ((50.0, 0.0, 0.0), (40.0, 0.0, np.pi))
        mu = [dict(lepton(40.0, 0.5, 1.0, 49.9), dressPt=50.0, dressEta=0.0, dressPhi=0.0),
              dict(lepton(30.0, 0.5, 1.0, 40.0), dressPt=40.0, dressEta=0.0, dressPhi=np.pi)]
        ev = ak.Array([{'weight': 1.0, 'GenZ': gz, 'Var': [pair(0, 0, 0, 1)], 'Mu': mu, 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]}])
        r = ls.resolutionBinned(ev, ['mu_a'], [0], {'mu_a'})['mu_a']['dress']
        zero = np.searchsorted(ls.REL_EDGES, 0.0, side='right') - 1
        self.assertEqual(r['lepPt'][:, zero].sum(), 2)       # the dressed pt equals the generator's: no shift; the bare one would be -0.2
        self.assertEqual(r['lepDR'][:, 0].sum(), 2)          # and the dressed direction coincides with it

    def test_assignment_follows_the_gen_pt_match(self):
        # the lead reco lepton matches the positive gen lepton: its pt is compared with the 40 GeV lepton, not the 50 GeV one
        gz = fullGenZ((50.0, 0.0, 0.0), (40.0, 0.0, np.pi), post=((49.9, 0.0, 0.0), (39.9, 0.0, np.pi)))
        ev = ak.Array([{'weight': 1.0, 'GenZ': gz, 'Var': [pair(0, 0, 0, 1)],
                        'Mu': [lepton(41.0, 0.0, np.pi, 39.9), lepton(50.0, 0.0, 0.0, 49.9)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]}])
        r = ls.resolutionBinned(ev, ['mu_a'], [0], {'mu_a'})['mu_a']['dress']['lepPt']
        k = np.searchsorted(ls.REL_EDGES, 41 / 40 - 1, side='right') - 1
        self.assertEqual(r[:, k].sum(), 1)     # 41 against 40 (not against 50, which would be -0.18)
        self.assertEqual(r[:, np.searchsorted(ls.REL_EDGES, 0.0, side='right') - 1].sum(), 1)

    def test_counts_add_over_chunks(self):
        a = {'x': {'y': np.array([1.0, 2.0])}, 'p': ['a']}
        ls.addCounts(a, {'x': {'y': np.array([3.0, 4.0])}, 'p': ['a']})
        np.testing.assert_allclose(a['x']['y'], [4.0, 6.0])
        with self.assertRaises(ValueError):
            ls.addCounts(a, {'p': ['b']})


class Offline(unittest.TestCase):
    def events(self, variants):
        """Z events (true pair) whose pair has the given nominal quantities, as (weight, lead pt, sub pt, mass)."""
        out = []
        for w, lead, sub, mass in variants:
            out.append({'weight': w, 'GenZ': genZ(True, 13, 49.9, 40.0), 'Var': [pair(0, 0, 0, 1, mass=mass, pt=10.0)],
                        'Mu': [cand(1, 49.9, pt=lead), cand(1, 40.0, pt=sub)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]})
        return out

    def test_nominal_cuts_apply_to_reco_pairs_of_the_reco_family(self):
        ev = self.events([(1.0, 50.0, 40.0, 90.0),    # nominal
                          (2.0, 26.5, 40.0, 90.0),    # lead below 27
                          (4.0, 50.0, 14.0, 90.0),    # sub below 15
                          (8.0, 50.0, 40.0, 115.0),   # mass outside 71.2-111.2
                          (16.0, 50.0, 40.0, 72.0)])  # inside
        ev = ak.Array(ev + [
            {'weight': 32.0, 'GenZ': genZ(False, 0, 0.0, 0.0, (0, 0, 0), (0, 0, 0)), 'Var': [pair(0, 0, 0, 1, pt=60.0)],
             'Mu': [cand(2, 30.0, pt=30.0), cand(2, 25.0, pt=20.0)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]},
            {'weight': 64.0, 'GenZ': genZ(False, 0, 0.0, 0.0, (0, 0, 0), (0, 0, 0)), 'Var': [pair(0, 0, 0, 1, pt=60.0)],
             'Mu': [cand(2, 30.0, pt=30.0), cand(0, 0.0, pt=10.0)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]},   # sub below 15 and not a lepton
            {'weight': 128.0, 'GenZ': genZ(False, 0, 0.0, 0.0, (0, 0, 0), (0, 0, 0)), 'Var': [pair(0, 0, 0, 1, pt=60.0)],
             'Mu': [cand(2, 30.0, pt=30.0), cand(2, 25.0, pt=10.0)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]}])   # wrong pair, sub below 15
        accept = {13: ls.inAcceptance(ev['GenZ'], 13, (5, 5), 2.5), 11: ls.inAcceptance(ev['GenZ'], 11, (5, 5), 2.5)}
        reco = {13: ak.Array([True] * 5 + [False] * 3), 11: ak.Array([False] * 8)}
        r = ls.binnedSummary(ev, ['mu_a'], accept, [0], reco)['mu_a']
        self.assertEqual(r['denReco'][0], 31.0)                 # the five Z events
        self.assertEqual(r['true'][0], 31.0)                    # the variant's own pairs: all true
        self.assertEqual(r['trueReco'][0], 1.0 + 16.0)          # only the pairs passing the nominal cuts
        self.assertEqual(r['wrongReco'][2], 32.0)               # nominal wrong pair at reco pt 60 (bin 2)
        self.assertEqual(r['notLeptonReco'].sum(), 0.0)         # the non-lepton pair fails the sub threshold
        self.assertEqual(r['wrong'][2], 32.0 + 128.0)
        self.assertEqual(r['wrongReco'].sum(), 32.0)            # the second wrong pair fails the nominal sub threshold
        self.assertEqual(r['notLepton'][2], 64.0)               # the variant's own count is not cut

    def test_derived_selections(self):
        base = [pair(0, 0, 0, 1, iso=(0.1, 0.1), isoNoPartner=(0.1, 0.1)),
                pair(0, 0, 0, 1, iso=(0.3, 0.1), isoNoPartner=(0.1, 0.1)),    # the partner spoils the isolation
                pair(0, 0, 0, 1, iso=(0.3, 0.1), isoNoPartner=(0.3, 0.1))]    # isolated in neither
        base.append(pair(0, 0, 0, 1, iso=(0.1, 0.3), isoNoPartner=(0.1, 0.3)))       # only the subleading muon is not isolated
        base.append(pair(0, 0, 0, 1, iso=(0.1, 0.1), isoNoPartner=(0.1, 0.1)))
        good = cand(1, 49.9)
        bads = [cand(1, 40.0, dxy=0.3), cand(1, 40.0, dz=0.9)]
        ev = ak.Array([{'weight': 1.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'Var': [b], 'Mu': [good, good], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]}
                       for b in base[:4]] + [{'weight': 1.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'Var': [base[0]], 'Mu': mu,
                                              'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]}
                                             for mu in ([good, bads[0]], [good, bads[1]], [cand(1, 49.9, dxy=0.3), good], [cand(1, 49.9, dz=0.9), good])])
        derived = [(1, 0, ls.ipPass), (2, 0, lambda r: ls.isoPass(r, 0.25, False)), (3, 0, lambda r: ls.isoPass(r, 0.25, True))]
        rows = ls.pairRows(ev, 0, derived)
        count = lambda v: ak.num(rows[rows['variant'] == v]).tolist()
        self.assertEqual(count(0), [1] * 8)
        self.assertEqual(count(1), [1, 1, 1, 1, 0, 0, 0, 0])      # |dxy| or |dz| out of range for the subleading, then the leading muon
        self.assertEqual(count(2), [1, 0, 0, 0, 1, 1, 1, 1])      # the last base pair is the fourth entry (index 3): only sub not isolated
        self.assertEqual(count(3), [1, 1, 0, 0, 1, 1, 1, 1])
        names, flav, d = ls.expandDerived(['mu_id_loose', 'mu_id_highpt', 'el_x'], [0, 0, 1])
        self.assertIn('mu_id_loose+ip+pfIso25NP', names)
        self.assertEqual(flav[names.index('mu_id_loose+ip')], 0)
        self.assertEqual(sorted(i for i, _, _ in d), list(range(3, len(names))))
        names, flav, d = ls.expandDerived(['el_id33_medium'], [1])
        self.assertEqual((names, flav), (['el_id33_medium', 'el_id33_medium+ip'], [1, 1]))
        self.assertEqual(sorted(i for i, _, _ in d), [1])

    def test_window_scan_selections(self):
        nom = ls.NOMINAL[13]
        pairs = [pair(0, 0, 0, 1, mass=m) for m in (91.0, 100.0, 108.0, 65.0)]
        cands = [cand(1, 49.9, pt=40.0), cand(1, 40.0, pt=30.0)]
        ev = ak.Array([{'weight': 1.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'Var': [p], 'Mu': cands, 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]}
                       for p in pairs] + [{'weight': 1.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'Var': [pair(0, 0, 0, 1, mass=91.0)],
                                           'Mu': [cand(1, 49.9, pt=26.5), cand(1, 40.0, pt=30.0)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]},
                      {'weight': 1.0, 'GenZ': genZ(True, 13, 49.9, 40.0), 'Var': [pair(0, 0, 0, 1, mass=91.0)],
                       'Mu': [cand(1, 49.9, pt=40.0), cand(1, 40.0, pt=14.0)], 'El': [lepton(10.0, 0.0, 0.0, 0.0, 0)]}])
        derived = [(1, 0, lambda r, h=h: ls.windowPass(r, h, nom)) for h in (10, 20)]
        rows = ls.pairRows(ev, 0, [derived[0]] + [(2, 0, derived[1][2])])
        count = lambda v: ak.num(rows[rows['variant'] == v]).tolist()
        self.assertEqual(count(1), [1, 1, 0, 0, 0, 0])   # 91 and 100 (within 10), not 108 or 65; lead 26.5 fails 27; sub 14 fails 15
        self.assertEqual(count(2), [1, 1, 1, 0, 0, 0])   # 108 is within 20, 65 is not

    def test_fine_trigger_bins(self):
        paths = sorted({p for ps in ls.TRIGGER_SETS[13].values() for p in ps} | {p for ps in ls.TRIGGER_SETS[11].values() for p in ps})
        hlt = lambda *f: {p: (p in f) for p in paths}
        z = lambda lead, sub: fullGenZ((lead, 1.2, 0.0), (sub, -1.2, np.pi))
        ev = ak.Array([{'weight': 2.0, 'GenZ': z(30.0, 30.0), 'HLT': hlt('HLT_IsoMu24')},
                       {'weight': 3.0, 'GenZ': z(30.5, 30.0), 'HLT': hlt()},
                       {'weight': 5.0, 'GenZ': z(9.0, 9.0), 'HLT': hlt('HLT_IsoMu24')},       # lead below 10 (and sub below 15): out
                       {'weight': 7.0, 'GenZ': z(60.0, 14.0), 'HLT': hlt('HLT_IsoMu24')}])    # sub below 15: out
        t = ls.triggerFine(ev)['13']
        k = np.searchsorted(ls.FINE_EDGES, 30.0, side='right') - 1
        self.assertEqual(t['den'][k], 5.0)
        self.assertEqual(t['den'].sum(), 5.0)
        self.assertEqual(t['num']['HLT_IsoMu24'][k], 2.0)
        self.assertEqual(t['sets']['IsoMu24|Mu50|Cascade100|TkMu100'][k], 2.0)
        self.assertEqual(t['den2'][k], 13.0)


class PerLepton(unittest.TestCase):
    FIELDS = dict(dxy=0.0, dz=0.0, idLoose=0, idMedium=0, idTight=0, idGlobalHighPt=0, idTrkHighPt=0, isoMiniLoose=0, isoPFLoose=0, isoTkLoose=0)

    def mu(self, source, cls, genPt, pt, **kw):
        return dict(self.FIELDS, source=source, genClass=cls, genPt=genPt, pt=pt, **kw)

    def test_prompt_nonprompt_and_generator_lepton_counts(self):
        ev = ak.Array([{'weight': 2.0, 'GenZ': fullGenZ((50.0, 0.0, 0.0), (40.0, 0.0, np.pi), post=((49.9, 0.0, 0.0), (39.9, 0.0, np.pi))),
                        'Mu': [self.mu(0, 1, 49.9, 51.0, idLoose=1), self.mu(0, 1, 39.9, 40.0), self.mu(0, 0, 0.0, 12.0, idLoose=1),
                               self.mu(0, 3, 8.0, 9.0), self.mu(1, 1, 49.9, 49.0, idLoose=1)]}])
        r = ls.perLepton(ev, {13: 0}, flavours=(13,))['13']
        bin_ = lambda x: np.searchsorted(ls.PTL_EDGES, x, side='right') - 1
        np.testing.assert_allclose(r['prompt']['candidate'][bin_(40)], 4.0)               # two prompt candidates of weight 2, genPt bin [30, 50)
        np.testing.assert_allclose(r['prompt']['candidate'].sum(), 4.0)
        np.testing.assert_allclose(r['prompt']['loose'][bin_(40)], 2.0)                    # only the first passes
        np.testing.assert_allclose(r['prompt']['loose2'][bin_(40)], 4.0)
        np.testing.assert_allclose(r['nonprompt']['candidate'][bin_(12)], 2.0)             # filed by the reco pt: 12 and 9 GeV, bins [10, 20) and [5, 10)
        np.testing.assert_allclose(r['nonprompt']['candidate'][bin_(9)], 2.0)
        np.testing.assert_allclose(r['nonprompt']['loose'][bin_(12)], 2.0)
        np.testing.assert_allclose(r['nonprompt']['loose'][bin_(9)], 0.0)
        # generator leptons: dressed 50 (bin [50, 100)) and 40 GeV (bin [30, 50)), both reconstructed; only the 50 GeV one passes loose
        np.testing.assert_allclose(r['gen']['den'][bin_(50)], 2.0)
        np.testing.assert_allclose(r['gen']['den'][bin_(40)], 2.0)
        np.testing.assert_allclose(r['gen']['reco'][bin_(50)], 2.0)
        np.testing.assert_allclose(r['gen']['reco'][bin_(40)], 2.0)
        np.testing.assert_allclose(r['gen']['loose'][bin_(50)], 2.0)
        np.testing.assert_allclose(r['gen']['loose'][bin_(40)], 0.0)

    def test_gen_lepton_outside_the_acceptance_or_without_a_candidate(self):
        ev = ak.Array([{'weight': 1.0, 'GenZ': fullGenZ((50.0, 2.6, 0.0), (40.0, 0.0, np.pi), post=((49.9, 2.6, 0.0), (39.9, 0.0, np.pi))),
                        'Mu': [self.mu(0, 1, 49.9, 49.0, idLoose=1)]}])
        r = ls.perLepton(ev, {13: 0}, flavours=(13,))['13']['gen']
        self.assertEqual(r['den'].sum(), 1.0)       # the |eta| 2.6 muon is outside; the other one has no candidate
        self.assertEqual(r['reco'].sum(), 0.0)


class MergeJson(unittest.TestCase):
    def part(self, k):
        rec = {'variant': 'v', 'flavour': 13, 'den': 4.0 * k, 'den2': 8.0 * k, 'true': 2.0 * k, 'true2': 4.0 * k, 'wrong': 1.0 * k, 'wrong2': 1.0 * k,
               'notLepton': 0.0, 'notLepton2': 0.0}
        return {'sample': 's', 'sumw': 10.0 * k, 'nEvents': 3 * k, 'ptEdges': [0, 1], 'rows': [ls.withRates(dict(rec), 10.0 * k)], 'resolution': {'v': {'n': k}},
                'trigger': {'13': {'den': [1.0 * k, 2.0 * k], 'den2': [1.0 * k, 2.0 * k], 'num': {'a': [1.0 * k, 0.0]}, 'note': {}}},
                'binned': {'ptllEdges': [0, 1, 2], 'edges': {'x': [0, 1]}, 'trigger': {'13': {'paths': ['p', 'q'], 'joint': [[[1.0 * k]]]}}}}

    def test_counts_add_and_metadata_is_kept(self):
        m = ls.mergeJsons([self.part(1), self.part(2)])
        self.assertEqual((m['sumw'], m['nEvents']), (30.0, 9))
        self.assertEqual(m['trigger']['13']['den'], [3.0, 6.0])
        self.assertEqual(m['trigger']['13']['num']['a'], [3.0, 0.0])
        self.assertEqual(m['binned']['ptllEdges'], [0, 1, 2])             # not doubled
        self.assertEqual(m['binned']['trigger']['13']['paths'], ['p', 'q'])
        self.assertEqual(m['binned']['trigger']['13']['joint'], [[[3.0]]])
        self.assertEqual(m['ptEdges'], [0, 1])
        self.assertEqual(m['sample'], 's')

    def test_rows_are_summed_and_rates_recomputed(self):
        r = ls.mergeJsons([self.part(1), self.part(2)])['rows'][0]
        self.assertEqual((r['den'], r['true'], r['wrong']), (12.0, 6.0, 3.0))
        self.assertAlmostEqual(r['eff'], 0.5)
        self.assertAlmostEqual(r['wrongRate'], 3.0 / 30.0)                # the summed sum of weights, not one part's
        self.assertAlmostEqual(r['effErr'], np.sqrt(0.25 * 24.0) / 12.0)


if __name__ == '__main__':
    unittest.main()
