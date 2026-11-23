"""Tests of bvana.b2bselect against hand-computed cases and a scalar transcription of the JetSetup C++ (JetTools.cc)."""
import math
import unittest

import awkward as ak
import numpy as np

from bvana import b2bselect as b


def jets(*events):
    """events: lists of (pt, eta, phi, jetId, nConstituents) per jet."""
    return ak.zip({k: ak.Array([[j[i] for j in e] for e in events], with_name=None)
                   for i, k in enumerate(('pt', 'eta', 'phi', 'jetId', 'nConstituents'))})


def sel(js, vetoed, objPt, objPhi, flag=None, blocking=None, dPhiMin=2.8, asym=0.3, ptMin=200, etaMax=2.4, idMask=3, nMin=2):
    n = len(js)
    return b.selectBackToBack(js, ak.Array(vetoed), b.passesJetCuts(js, ptMin, etaMax, idMask, nMin), np.array(objPt, float),
                              np.array(objPhi, float), np.ones(n, bool) if flag is None else np.array(flag), dPhiMin, asym,
                              blocking)


class SelectBackToBack(unittest.TestCase):
    def test_leading_jet_selected(self):
        js = jets([(300, 0.1, 3.0, 3, 5), (250, 0.2, 3.1, 3, 5)])
        self.assertEqual(list(sel(js, [[False, False]], [280], [0.0])), [0])

    def test_vetoed_leading_is_skipped_but_failing_leading_has_no_fallback(self):
        js = jets([(300, 0.1, 3.0, 3, 5), (290, 0.2, 3.1, 3, 5)])
        self.assertEqual(list(sel(js, [[True, False]], [280], [0.0])), [1])
        # the leading jet is back to back with the object; the second would be too, but an unbalanced leader is not replaced
        js = jets([(600, 0.1, 3.0, 3, 5), (290, 0.2, 3.1, 3, 5)])
        self.assertEqual(list(sel(js, [[False, False]], [280], [0.0])), [-1])

    def test_failing_cut_jets_are_not_leading(self):
        # id, nConstituents, eta and pt cuts remove the 500 GeV jets; the 250 GeV jet leads
        js = jets([(500, 0.0, 3.0, 1, 5), (480, 0.0, 3.0, 3, 1), (470, 2.5, 3.0, 3, 5), (190, 0.0, 3.0, 3, 5), (250, 0.0, 3.1, 3, 5)])
        self.assertEqual(list(sel(js, [[False] * 5], [260], [0.0])), [4])

    def test_cut_values_are_inclusive(self):
        js = jets([(200, 2.4, 3.0, 3, 2)])
        self.assertEqual(list(sel(js, [[False]], [220], [0.0])), [0])         # pt == ptMin, |eta| == absEtaMax, n == nMin pass
        self.assertEqual(list(sel(jets([(199.9, 0.0, 3.0, 3, 2)]), [[False]], [220], [0.0])), [-1])
        self.assertEqual(list(sel(jets([(300, 2.41, 3.0, 3, 2)]), [[False]], [300], [0.0])), [-1])

    def test_boundaries(self):
        pi = math.pi
        # dphi exactly dPhiMin is rejected (<=), just above passes
        self.assertEqual(list(sel(jets([(300, 0.0, 2.8, 3, 5)]), [[False]], [300], [0.0])), [-1])
        self.assertEqual(list(sel(jets([(300, 0.0, 2.8 + 1e-6, 3, 5)]), [[False]], [300], [0.0])), [0])
        # wrap-around: phi -3.1 against 3.1 is 0.083 apart, not 6.2
        self.assertEqual(list(sel(jets([(300, 0.0, -3.1, 3, 5)]), [[False]], [300], [3.1])), [-1])
        self.assertEqual(list(sel(jets([(300, 0.0, 3.1, 3, 5)]), [[False]], [300], [-0.04])), [0])
        # asymmetry exactly asymmetryMax is rejected (>=): (300 - 300*(1-... ) ) use pt 130 vs 70: 60/200 = 0.3
        self.assertEqual(list(sel(jets([(130, 0.0, pi, 3, 5)]), [[False]], [70], [0.0], ptMin=100)), [-1])
        self.assertEqual(list(sel(jets([(129, 0.0, pi, 3, 5)]), [[False]], [70], [0.0], ptMin=100)), [0])

    def test_blocking_jet_and_channel_flag(self):
        js = jets([(300, 0.1, 3.0, 3, 5)])
        self.assertEqual(list(sel(js, [[False]], [290], [0.0], blocking=[301.0])), [-1])
        self.assertEqual(list(sel(js, [[False]], [290], [0.0], blocking=[300.0])), [0])     # equal pt does not block
        self.assertEqual(list(sel(js, [[False]], [290], [0.0], flag=[False])), [-1])

    def test_event_without_jets(self):
        js = jets([(300, 0.1, 3.0, 3, 5)], [])
        self.assertEqual(list(sel(js, [[False], []], [290, 290], [0.0, 0.0])), [0, -1])

    def test_blocking_pt(self):
        js = jets([(310, 0.0, 1.0, 3, 0), (320, 0.0, 1.0, 3, 0), (330, 0.0, 1.0, 3, 5)], [(200, 0.0, 1.0, 3, 0)])
        empty = (js.nConstituents == 0) & (js.pt >= 250)
        lep = ak.zip({'eta': ak.Array([[0.0], [0.0]]), 'phi': ak.Array([[1.0], [3.0]])})
        # event 0: both empty jets sit on the lepton (dR 0 < 0.8) -> no blocker; event 1: 200 GeV fails the pt cut
        np.testing.assert_allclose(b.blockingPt(js, empty, lep, 0.8), [0.0, 0.0])
        lep = ak.zip({'eta': ak.Array([[0.0], [0.0]]), 'phi': ak.Array([[-2.0], [3.0]])})
        np.testing.assert_allclose(b.blockingPt(js, empty, lep, 0.8), [320.0, 0.0])


class ExtraJetVeto(unittest.TestCase):
    def run_(self, extra, jetEta=0.0, jetPhi=0.0, leptons=((2.0, 2.0),), objPt=100.0, alpha=0.0, idMask=0):
        ex = ak.zip({'pt': ak.Array([[e[0] for e in extra]]), 'eta': ak.Array([[e[1] for e in extra]]),
                     'phi': ak.Array([[e[2] for e in extra]]), 'jetId': ak.Array([[e[3] if len(e) > 3 else 3 for e in extra]])})
        lep = ak.zip({'eta': ak.Array([[l[0] for l in leptons]]), 'phi': ak.Array([[l[1] for l in leptons]])})
        return bool(b.extraJetVeto(ex, np.array([jetEta]), np.array([jetPhi]), lep, np.array([objPt]), alpha, 20.0, 2.4, 1.2,
                                   0.4, idMask)[0])

    def test_any_jet_vetoes_at_alpha_zero_and_thresholds(self):
        self.assertTrue(self.run_([(30, 0.0, 3.0)]))
        self.assertFalse(self.run_([(20, 0.0, 3.0)]))                    # pt > ptMin is strict
        self.assertFalse(self.run_([(30, 2.4, 3.0)]))                    # |eta| < absEtaMax is strict
        self.assertFalse(self.run_([]))
        self.assertFalse(self.run_([(30, 0.0, 3.0)], alpha=-1.0))        # negative alpha disables the veto

    def test_alpha_threshold_is_inclusive(self):
        self.assertTrue(self.run_([(30, 0.0, 3.0)], alpha=0.3, objPt=100.0))
        self.assertFalse(self.run_([(29.9, 0.0, 3.0)], alpha=0.3, objPt=100.0))

    def test_overlaps_are_ignored(self):
        self.assertFalse(self.run_([(50, 0.0, 1.19)]))                   # dR 1.19 < 1.2 from the selected jet
        self.assertTrue(self.run_([(50, 0.0, 1.2)]))                     # dR == dRJet is kept
        self.assertFalse(self.run_([(50, 0.0, 3.0)], leptons=((0.0, 3.0 + 0.39),)))   # within 0.4 of a lepton
        self.assertTrue(self.run_([(50, 0.0, 3.0)], leptons=((0.0, 3.0 + 0.41),)))
        # near one lepton and far from the other: ignored (the nearest lepton counts)
        self.assertFalse(self.run_([(50, 0.0, 3.0)], leptons=((0.0, 3.1), (2.0, -2.0))))

    def test_id_mask(self):
        self.assertFalse(self.run_([(50, 0.0, 3.0, 1)], idMask=2))
        self.assertTrue(self.run_([(50, 0.0, 3.0, 2)], idMask=2))


def scalarSelect(jets_, vetoed, objPt, objPhi, dPhiMin, asym, blocking):
    """Transcription of jetsetup::selectBackToBack for one event; jets_ are (pt, phi) of the jets passing the cuts."""
    lead = None
    for i, (pt, phi) in enumerate(jets_):
        if not vetoed[i] and (lead is None or pt > jets_[lead][0]):
            lead = i
    if lead is None or jets_[lead][0] < blocking:
        return -1
    pt, phi = jets_[lead]
    dphi = abs(math.remainder(phi - objPhi, 2 * math.pi))
    if dphi <= dPhiMin or abs(pt - objPt) / (pt + objPt) >= asym:
        return -1
    return lead


class AgainstScalarTranscription(unittest.TestCase):
    def test_random_events(self):
        rng = np.random.default_rng(7)
        n = 4000
        events, vetoed, objPt, objPhi, blocking, expect = [], [], [], [], [], []
        for _ in range(n):
            k = int(rng.integers(0, 5))
            e = [(float(rng.uniform(150, 600)), float(rng.uniform(-3, 3)), float(rng.uniform(-math.pi, math.pi)),
                  int(rng.choice([1, 3, 3, 3])), int(rng.choice([0, 2, 3, 4]))) for _ in range(k)]
            v = [bool(rng.random() < 0.2) for _ in range(k)]
            # the object is, on average, back to back with a random jet and of similar pt
            ref = e[int(rng.integers(0, k))] if k else (300.0, 0.0, 0.0, 3, 3)
            op = float(ref[0] * rng.uniform(0.6, 1.4))
            ph = float(ref[2] + math.pi + rng.normal(0, 0.4))
            blk = float(rng.choice([0.0, 0.0, rng.uniform(150, 600)]))
            events.append(e), vetoed.append(v), objPt.append(op), objPhi.append(ph), blocking.append(blk)
            idx = [i for i, j in enumerate(e) if j[0] >= 200 and abs(j[1]) <= 2.4 and (j[3] & 3) == 3 and j[4] >= 2]
            r = scalarSelect([(e[i][0], e[i][2]) for i in idx], [v[i] for i in idx], op, ph, 2.8, 0.3, blk)
            expect.append(idx[r] if r >= 0 else -1)
        js = jets(*events)
        got = sel(js, vetoed, objPt, objPhi, blocking=np.array(blocking))
        # the vectorised version excludes vetoed jets after the cuts; the transcription indexes the passing jets
        self.assertEqual(list(got), expect)
        self.assertGreater(np.sum(np.array(expect) >= 0), 100)      # the comparison is not vacuous: selections occur
        self.assertGreater(np.sum(np.array(expect) < 0), 100)        # and so do rejections


if __name__ == '__main__':
    unittest.main()
