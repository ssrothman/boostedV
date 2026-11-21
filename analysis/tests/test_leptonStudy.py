"""Tests of leptonStudy: pair categories, acceptance and the per-variant summary on hand-built events."""
import unittest

import awkward as ak
import numpy as np

import leptonStudy as ls


def genZ(found, flavour, postm, postp, dm=(50.0, 0.0, 0.0), dp=(40.0, 0.0, 3.14159)):
    return {'found': found, 'flavour': flavour, 'postm_pt': postm, 'postp_pt': postp, 'dressm_pt': dm[0], 'dressm_eta': dm[1],
            'dressm_phi': dm[2], 'dressp_pt': dp[0], 'dressp_eta': dp[1], 'dressp_phi': dp[2]}


def cand(cls, genPt):
    return {'genClass': cls, 'genPt': genPt}


def pair(variant, flavour, lead, sub, mass=90.0, pt=10.0):
    return {'variant': variant, 'flavour': flavour, 'lead': lead, 'sub': sub, 'pt': pt, 'eta': 0.0, 'phi': 0.0, 'mass': mass}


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


if __name__ == '__main__':
    unittest.main()
