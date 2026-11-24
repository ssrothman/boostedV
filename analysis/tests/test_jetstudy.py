import os
import sys

import numpy as np
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bvana import jetstudy as js  # noqa: E402

N = 6


def make(jets, ak4=(), zpt=300.0, zphi=0.0, boson=None):
    """One event. jets: [(pt, eta, phi, jetId, nCon)], ak4: [(pt, eta, phi)], boson: (eta, phi, q1(eta, phi), q2(eta, phi))."""
    J = {k: np.zeros((1, N)) for k in ('pt', 'eta', 'phi', 'mass', 'rawPt', 'mSD', 'msd', 'tau1', 'tau2', 'n2', 'jecPt')}
    J['jetId'] = np.zeros((1, N), dtype=np.int64)
    J['nCon'] = np.zeros((1, N), dtype=np.int64)
    J['valid'] = np.zeros((1, N), dtype=bool)
    for i, (pt, eta, phi, jid, nc) in enumerate(jets):
        J['pt'][0, i] = J['rawPt'][0, i] = J['jecPt'][0, i] = pt
        J['eta'][0, i], J['phi'][0, i], J['jetId'][0, i], J['nCon'][0, i], J['valid'][0, i] = eta, phi, jid, nc, True
    A = {k: np.zeros((1, 8)) for k in ('pt', 'eta', 'phi')}
    A['ok'] = np.zeros((1, 8), dtype=bool)
    for i, (pt, eta, phi) in enumerate(ak4):
        A['pt'][0, i], A['eta'][0, i], A['phi'][0, i], A['ok'][0, i] = pt, eta, phi, True
    L = dict(eta=np.array([[0.0, 0.0]]), phi=np.array([[0.3, -0.3]]))
    Z = dict(pt=np.array([zpt]), phi=np.array([zphi]))
    be, bp, q1, q2 = boson or (0.0, np.pi, (0.1, np.pi), (-0.1, np.pi))
    V = dict(eta=np.array([be]), phi=np.array([bp]), q1eta=np.array([q1[0]]), q1phi=np.array([q1[1]]), q2eta=np.array([q2[0]]),
             q2phi=np.array([q2[1]]), mV=np.array([js.MZ]), pdgId=np.array([23]))
    return J, A, L, Z, V


def run(name_or_params, *ev, **kw):
    J, A, L, Z, V = make(*ev, **kw)
    v = js.nominalVariant()
    v.update(name_or_params)
    bj, bf, bn = js.matchJets(J, V, js.MATCHES[v['match']])
    return js.selectVariant(J, A, L, Z, V, v, bj, bf, bn)


GOOD = (300.0, 0.0, np.pi, 3, 40)    # the boson jet, back to back with the Z
FAKE = (350.0, 1.0, 1.0, 3, 40)      # a harder jet elsewhere


class TestJetStudy(unittest.TestCase):
    def test_categories(self):
        assert run({}, [GOOD])['cat'][0] == 7
        assert run({}, [FAKE, GOOD])['cat'][0] == 5
        assert run({}, [(300.0, 0.0, np.pi, 3, 40)], ak4=[(100.0, 1.0, 1.0)], ) ['cat'][0] == 7
        assert run({'alpha': 0.0}, [GOOD], ak4=[(40.0, 1.0, 1.0)])['cat'][0] == 6
        assert run({}, [(150.0, 0.0, np.pi, 3, 40)])['cat'][0] == 3
        assert run({'etaMax': 0.5}, [(300.0, 0.7, np.pi, 3, 40)], boson=(0.7, np.pi, (0.8, np.pi), (0.6, np.pi)))['cat'][0] == 3
        assert run({}, [(300.0, 0.0, 0.3, 3, 40)], zphi=0.0, boson=(0.0, 0.3, (0.1, 0.3), (-0.1, 0.3)))['cat'][0] == 4
        assert run({}, [(300.0, 0.0, np.pi, 3, 40)], boson=(0.0, np.pi, (0.1, np.pi), (1.5, np.pi)))['cat'][0] == 2
        assert run({}, [FAKE])['cat'][0] == 1


    def test_selected_flags(self):
        r = run({'dPhiMin': -1.0, 'asymMax': None}, [FAKE, GOOD])
        assert r['selected'][0] and not r['selBoson'][0]
        assert not run({}, [FAKE, GOOD])['selected'][0]      # no fallback to the next jet
        r = run({'dPhiMin': 3.1}, [(300.0, 0.0, np.pi - 0.2, 3, 40)], boson=(0.0, np.pi - 0.2, (0.1, np.pi - 0.2), (-0.1, np.pi - 0.2)))
        assert not r['selected'][0]
        assert run({'dPhiMin': 2.0}, [(300.0, 0.0, np.pi - 0.2, 3, 40)], boson=(0.0, np.pi - 0.2, (0.1, np.pi - 0.2), (-0.1, np.pi - 0.2)))['selBoson'][0]


    def test_asymmetry_and_ratio(self):
        jets = [(300.0, 0.0, np.pi, 3, 40)]
        assert run({'asymMax': 0.3}, jets, zpt=300.0)['selected'][0]
        assert not run({'asymMax': 0.3}, jets, zpt=700.0)['selected'][0]
        assert run({'asymMax': None}, jets, zpt=700.0)['selected'][0]
        assert not run({'ratio': (0.9, 1.1)}, jets, zpt=400.0)['selected'][0]
        assert run({'ratio': (0.7, 1.1)}, jets, zpt=400.0)['selected'][0]


    def test_selectors_choose_differently(self):
        jets = [(400.0, 0.0, 2.0, 3, 40), (300.0, 0.0, np.pi, 3, 40)]
        assert run({'selector': 'lead', 'dPhiMin': -1.0}, jets)['chosen'][0] == 0
        assert run({'selector': 'dphi', 'dPhiMin': -1.0}, jets)['chosen'][0] == 1
        assert run({'selector': 'ptbal', 'dPhiMin': -1.0, 'asymMax': None}, jets, zpt=310.0)['chosen'][0] == 1


    def test_extra_jet_veto_geometry(self):
        jets = [GOOD]
        near = [(60.0, 0.5, np.pi, )]      # within dR 1.2 of the jet: ignored
        far = [(60.0, 1.0, 0.5)]
        assert run({'alpha': 0.0}, jets, ak4=near)['selected'][0]
        assert not run({'alpha': 0.0}, jets, ak4=far)['selected'][0]
        assert run({'alpha': 0.3}, jets, ak4=far, zpt=300.0)['selected'][0]      # 60 < 0.3 x 300
        assert not run({'alpha': 0.1}, jets, ak4=far, zpt=300.0)['selected'][0]


    def test_cleaning_and_id(self):
        near = (300.0, 0.0, 0.3, 3, 40)    # on a lepton (phi 0.3)
        assert run({'cleanDR': 0.8, 'dPhiMin': -1.0}, [near, GOOD])['chosen'][0] == 1
        assert run({'cleanDR': 0.0, 'dPhiMin': -1.0}, [near, GOOD])['chosen'][0] == 0
        assert not run({'idMask': 2}, [(300.0, 0.0, np.pi, 1, 40)])['hasCand'][0]
        assert run({'idMask': 1}, [(300.0, 0.0, np.pi, 1, 40)])['hasCand'][0]
        assert not run({'noPF': True, 'idMask': 0}, [(300.0, 0.0, np.pi, 4, 40)])['hasCand'][0]


    def test_matching_variants(self):
        boson = (0.0, np.pi, (0.1, np.pi), (0.9, np.pi))
        J, A, L, Z, V = make([(300.0, 0.0, np.pi, 3, 40)], boson=boson)
        assert not js.matchJets(J, V, js.MATCHES['nom'])[1][0]      # second daughter 0.9 away
        assert not js.matchJets(J, V, js.MATCHES['d06'])[1][0]
        assert js.matchJets(J, V, js.MATCHES['d10'])[1][0]
        assert js.matchJets(J, V, js.MATCHES['v04'])[1][0]


    def test_blocking_jet(self):
        blocker = (500.0, 0.0, 2.0, 0, 0)    # no constituents, harder than the selected jet
        r = run({'idMask': 0, 'dPhiMin': -1.0, 'minConst': 2}, [GOOD, blocker])
        assert run({'idMask': 0, 'dPhiMin': -1.0, 'minConst': 2}, [GOOD])['selected'][0]
        assert not r['selected'][0]


    def test_aggregate_fields_and_category_sum(self):
        n = 6
        w = np.arange(1.0, n + 1)
        D0 = np.ones(n, bool)
        D1 = np.array([1, 1, 1, 1, 0, 0], bool)
        cat = np.array([7, 5, 6, 1, 0, 0], np.int8)
        sel = np.array([1, 1, 0, 0, 0, 0], bool)
        selB = np.array([1, 0, 0, 0, 0, 0], bool)
        bv = {k: np.full(n, 250.0) for k in js.BINS}
        out = js.aggregate(w, (D0, D1, D1), bv, sel, selB, cat)['bosonPt']
        f = {name: out[i].sum(axis=0) for i, name in enumerate(js.FIELDS)}
        assert f['D0'][0] == 21 and f['D1'][0] == 10 and f['S1'][0] == 3 and f['SB1'][0] == 1 and f['cat7'][0] == 1
        assert sum(f['cat%d' % k][0] for k in range(1, 8)) == f['D1'][0]
        assert f['D1'][1] == 10 ** 0 * (1 + 4 + 9 + 16)


    def test_variants_are_unique_and_nominal_first(self):
        v = js.buildVariants()
        assert list(v)[0] == 'nominal'
        assert v['nominal']['dPhiMin'] == 2.0 and v['nominal']['ptMin'] == 200.0
        assert v['cf6_asym'] == v['nominal'] and v['ex_clean'] == v['clean0'] and v['ex_asym'] != v['nominal']
        gen = js.forLevel(v, True)
        assert 'id_none' not in gen and all(p['idMask'] == 0 for p in gen.values())


if __name__ == '__main__':
    unittest.main()
