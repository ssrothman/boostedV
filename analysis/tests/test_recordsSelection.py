"""Known-answer tests of analysis/studies/vpol/records.py: genSelection on hand-built rows (each requirement failed by
one row alone), loadHP and lheMap on synthetic records with known permutations, productionRhoHP on decays drawn from
known density matrices (python -m unittest tests.test_recordsSelection from analysis/, dev env). Records are served
from memory by patching records.readNpz, records.exists and records.meta."""
import os
import sys
import unittest
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import lheTruth  # noqa: E402
import records  # noqa: E402
from bvana import spin  # noqa: E402

MW = 80.4


# ---- genSelection

BASE = {   # W- -> mu- nu~ (d1 = the muon); a jet at phi = pi, both b quarks well outside it
    'tt_Wl_d1Id': 13, 'tt_Wl_d2Id': -14,
    'tt_Wl_d1Pt': 40.0, 'tt_Wl_d1Eta': 0.5, 'tt_Wl_d1Phi': 0.0, 'tt_Wl_d1Mass': 0.1,
    'tt_Wl_d2Pt': 50.0, 'tt_Wl_d2Eta': 0.0, 'tt_Wl_d2Phi': 2.0, 'tt_Wl_d2Mass': 0.0,
    'tt_th_d1Pt': 50.0, 'tt_th_d1Eta': 0.0, 'tt_th_d1Phi': np.pi / 2, 'tt_th_d1Mass': 4.7,
    'tt_tl_d1Pt': 50.0, 'tt_tl_d1Eta': -1.0, 'tt_tl_d1Phi': -0.5, 'tt_tl_d1Mass': 4.7,
    'jet_pt': 300.0, 'jet_eta': 0.0, 'jet_phi': np.pi, 'jet_sdMass': 80.0, 'dRb': 1.5}
ELECTRON = {'tt_Wl_d1Id': 11, 'tt_Wl_d2Id': -12}
WPLUS_MU = {'tt_Wl_d1Id': 14, 'tt_Wl_d2Id': -13,    # W+ -> nu mu+: the lepton is d2
            'tt_Wl_d1Pt': 40.0, 'tt_Wl_d1Eta': 0.0, 'tt_Wl_d1Phi': 2.0, 'tt_Wl_d1Mass': 0.0,
            'tt_Wl_d2Pt': 30.0, 'tt_Wl_d2Eta': 0.5, 'tt_Wl_d2Phi': 0.0, 'tt_Wl_d2Mass': 0.1}
NEAR_LEPTON = {'jet_eta': 0.5, 'jet_phi': 0.5}       # Delta R 0.5 from the lepton; b quarks still outside
NO_B_OUT = {'tt_th_d1Pt': 29.0, 'tt_tl_d1Eta': -2.55}

# (event rows as overrides of BASE, expected mask for ('leading', window), ('leading', no window), ('bveto', window))
EVENTS = [
    ([{}], [1], [1], [1]),                                                       # passes everything
    ([{'tt_Wl_d1Pt': 26.9}], [0], [0], [0]),                                     # muon pT < 27
    ([{'tt_Wl_d1Pt': 30.0}], [1], [1], [1]),                                     # muon pT 30 > 27
    ([dict(ELECTRON, tt_Wl_d1Pt=30.0)], [0], [0], [0]),                         # electron pT 30 < 33
    ([dict(ELECTRON, tt_Wl_d1Pt=34.0)], [1], [1], [1]),
    ([dict(ELECTRON, tt_Wl_d1Eta=1.5)], [0], [0], [0]),                         # electron in the EB-EE gap
    ([{'tt_Wl_d1Eta': 1.5}], [1], [1], [1]),                                     # a muon there is fine
    ([{'tt_Wl_d1Eta': -2.45}], [0], [0], [0]),                                   # muon |eta| > 2.4
    ([dict(ELECTRON, tt_Wl_d1Eta=-2.45)], [1], [1], [1]),                       # electron |eta| < 2.5
    ([WPLUS_MU], [1], [1], [1]),                                                 # mu+ (d2) pT 30: muon threshold
    ([dict(WPLUS_MU, tt_Wl_d2Pt=20.0)], [0], [0], [0]),                         # mu+ pT 20, its neutrino 40
    ([{'jet_pt': 199.0}], [0], [0], [0]),
    ([{'jet_eta': -2.45}], [0], [0], [0]),
    ([NEAR_LEPTON], [0], [0], [0]),
    ([NO_B_OUT], [0], [0], [0]),                                                 # b pT 29, other b |eta| 2.55
    ([{'tt_th_d1Pt': 31.0, 'tt_tl_d1Eta': -2.55}], [1], [1], [1]),
    ([{'tt_th_d1Pt': 29.0, 'tt_tl_d1Eta': -2.45}], [1], [1], [1]),
    ([{'tt_th_d1Phi': np.pi - 0.5, 'tt_tl_d1Pt': 20.0}], [0], [0], [0]),       # the only b above 30 is inside
    ([{'dRb': 0.7}], [0], [0], [0]),                                             # a b quark inside the jet
    ([{'jet_sdMass': 64.0}], [0], [1], [0]),
    ([{'jet_sdMass': 106.0}], [0], [1], [0]),
    ([NEAR_LEPTON, {}], [0, 1], [0, 1], [0, 1]),                                 # first qualifying jet
    ([{}, {}], [1, 0], [1, 0], [1, 0]),                                          # only one jet per event
    ([{'jet_sdMass': 50.0}, {}], [0, 0], [1, 0], [0, 0]),                        # the window after the choice
    ([{'dRb': 0.5}, {}], [0, 0], [0, 0], [0, 1]),                                # 'bveto' skips the jet with a b
]


def selectionRows():
    rows = []
    for ev, (jets, *_) in enumerate(EVENTS):
        for j, over in enumerate(jets):
            rows.append(dict(BASE, event=ev, jetIdx=j, **over))
    return {k: np.array([r[k] for r in rows]) for k in rows[0]}


class GenSelection(unittest.TestCase):
    def test_requirements(self):
        d = selectionRows()
        for i, args in enumerate((('leading', True), ('leading', False), ('bveto', True))):
            expect = np.concatenate([e[1 + i] for e in EVENTS]).astype(bool)
            got = records.genSelection(d, *args)
            bad = sorted(set(d['event'][got != expect]))
            self.assertEqual(bad, [], 'selection %s: wrong rows in events %s' % (args, bad))


# ---- decays with known angles

def helicityDecay(W, theta, phi):
    """Massless fermion four-vectors (4, n) of the decays of W (4, n) with angles (theta, phi) in the lab helicity
    frame (z = W direction, x toward the beam on the W side, y = z x x), by an explicit boost."""
    p = W[1:]
    z = p / np.linalg.norm(p, axis=0)
    beam = np.zeros_like(z)
    beam[2] = np.where(z[2] < 0, -1.0, 1.0)
    x = beam - np.sum(beam * z, axis=0) * z
    x /= np.linalg.norm(x, axis=0)
    y = np.cross(z, x, axis=0)
    m = np.sqrt(W[0] ** 2 - np.sum(p * p, axis=0))
    n = np.sin(theta) * np.cos(phi) * x + np.sin(theta) * np.sin(phi) * y + np.cos(theta) * z
    E, q = m / 2, m / 2 * n
    b = p / W[0]
    g = W[0] / m
    bq = np.sum(b * q, axis=0)
    b2 = np.sum(b * b, axis=0)
    return np.concatenate([[g * (E + bq)], q + ((g - 1) * bq / b2 + g * E) * b])


def wMomenta(pt, eta, phi, m=MW):
    px, py, pz = pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)
    return np.stack([np.sqrt(px * px + py * py + pz * pz + m * m), px, py, pz])


def setP4(d, name, P):
    for c, v in zip(('E', 'px', 'py', 'pz'), P):
        d['%s_%s' % (name, c)] = v


class Store:
    """Patches records.readNpz, exists and meta to serve the dict `files` {name: {column: array}}."""
    def __init__(self, files):
        self.files = files

    def readNpz(self, name, columns=None, skip=()):
        d = self.files[name]
        return {k: np.array(d[k]) for k in (d if columns is None else columns) if not k.startswith(tuple(skip))}

    def __enter__(self):
        self.patches = [mock.patch.object(records, 'readNpz', self.readNpz),
                        mock.patch.object(records, 'exists', lambda name: name in self.files),
                        mock.patch.object(records, 'meta', lambda s: {'sigma_pb': 1.0, 'nEvents': 1000}),
                        mock.patch.dict(os.environ, {'VPOL_QUICK': '0'})]
        for p in self.patches:
            p.start()
        return self

    def __exit__(self, *exc):
        for p in self.patches:
            p.stop()


# ---- loadHP: the join of jets, shower truth and LHE truth

class LoadHP(unittest.TestCase):
    """Events 0..N-1 with injected LHE helicity angles; the LHE rows are a permutation of the events plus LHE events
    never showered; event MISSING_TT has no shower truth, event MISSING_LHE neither an LHE row nor shower truth (with
    shower truth it is an error: test_shower_event_without_lhe); two jet rows per event; LHE ids of chunk 3."""
    N, MISSING_TT, MISSING_LHE = 60, 7, 11

    def setUp(self):
        rng = np.random.default_rng(21)
        N = self.N
        self.th = np.arccos(rng.uniform(-1, 1, (2, N)))
        self.ph = rng.uniform(-np.pi, np.pi, (2, N))
        mh = 79.0 + 0.01 * rng.permutation(N)       # W masses in distinct rounding cells
        ml = 79.0 + 0.01 * rng.permutation(N)
        self.Wh = wMomenta(rng.uniform(200, 450, N), rng.uniform(-2, 2, N), rng.uniform(-3, 3, N), mh)
        Wl = wMomenta(rng.uniform(50, 300, N), rng.uniform(-2, 2, N), rng.uniform(-3, 3, N), ml)
        fh, fl = helicityDecay(self.Wh, self.th[0], self.ph[0]), helicityDecay(Wl, self.th[1], self.ph[1])
        # LHE rows: the events except MISSING_LHE in the order perm, then 5 unshowered events
        perm = rng.permutation(np.setdiff1d(np.arange(N), [self.MISSING_LHE]))
        extra = wMomenta(np.full(5, 300.0), np.zeros(5), np.zeros(5), 85.0 + 0.01 * np.arange(5))
        lhe = {'weight': np.ones(len(perm) + 5), 'lheIndex': np.arange(len(perm) + 5),
               'lheChunk': np.full(len(perm) + 5, 3), 'lheEvent': np.arange(len(perm) + 5)}
        for name, P in (('Wh', self.Wh), ('Wl', Wl), ('Wh_f', fh), ('Wl_f', fl)):
            setP4(lhe, name, np.concatenate([P[:, perm], extra if name[:2] in ('Wh', 'Wl') else extra / 2], axis=1))
        self.lheRowOf = np.full(N, -1)
        self.lheRowOf[perm] = np.arange(len(perm))
        ev = np.setdiff1d(np.arange(N), [self.MISSING_TT, self.MISSING_LHE])
        tt = {'event': ev, 'Wh_mass': mh[ev].astype(np.float32), 'Wl_mass': ml[ev].astype(np.float32),
              'lheId': 300000 + self.lheRowOf[ev]}
        jev = np.repeat(np.arange(N), 2)
        jets = {'event': jev, 'jetIdx': np.tile([0, 1], N), 'thetaStar': 10.0 + jev, 'phiStar': 20.0 + jev,
                'cosTheta': 30.0 + jev}
        me = {'all': rng.uniform(1, 2, len(perm) + 5), 'T': rng.uniform(0, 1, len(perm) + 5),
              'L': rng.uniform(0, 1, len(perm) + 5),
              'Wh_mass': np.concatenate([mh[perm], 85.0 + 0.01 * np.arange(5)])}
        self.files = {'S_jets.npz': jets, 'S_tt.npz': tt, 'S_lhe.npz': lhe, 'S_me.npz': me}

    def test_rows_get_their_own_event(self):
        self.checkOwnEvents()

    def test_rows_get_their_own_event_without_ids(self):
        # template records: no ids on either side, the LHE rows a permutation of the shower order (matchOrdered)
        del self.files['S_tt.npz']['lheId']
        for k in ('lheChunk', 'lheEvent'):
            del self.files['S_lhe.npz'][k]
        self.checkOwnEvents()

    def checkOwnEvents(self):
        with Store(self.files):
            d = records.loadHP('S', variants=False, selection=None)
        ev = d['event']
        expect = np.setdiff1d(np.arange(self.N), [self.MISSING_TT, self.MISSING_LHE])
        np.testing.assert_array_equal(ev, np.repeat(expect, 2))
        np.testing.assert_array_equal(d['lheRow'], self.lheRowOf[ev])
        np.testing.assert_allclose(d['thetaStar'], self.th[0][ev], atol=1e-9)
        np.testing.assert_allclose(np.cos(d['phiStar'] - self.ph[0][ev]), 1, atol=1e-9)
        np.testing.assert_allclose(d['cosTheta'], np.cos(self.th[0][ev]), atol=1e-9)
        np.testing.assert_allclose(d['hp_Wl_theta'], self.th[1][ev], atol=1e-9)
        np.testing.assert_allclose(np.cos(d['hp_Wl_phi'] - self.ph[1][ev]), 1, atol=1e-9)
        np.testing.assert_allclose(d['hp_Wh_pt'], np.hypot(self.Wh[1], self.Wh[2])[ev], rtol=1e-12)
        np.testing.assert_array_equal(d['thetaStar_shower'], 10.0 + ev)      # the shower-level values are kept
        np.testing.assert_array_equal(d['phiStar_shower'], 20.0 + ev)
        me = self.files['S_me.npz']
        np.testing.assert_allclose(d['me_T'], (me['T'] / me['all'])[d['lheRow']], rtol=1e-12)
        np.testing.assert_allclose(d['me_L'], (me['L'] / me['all'])[d['lheRow']], rtol=1e-12)

    def test_misaligned_me_weights(self):
        me = self.files['S_me.npz']
        me['Wh_mass'] = me['Wh_mass'][::-1]
        with Store(self.files), self.assertRaises(ValueError):
            records.loadHP('S', variants=False, selection=None)

    def test_shower_event_without_lhe(self):
        tt = self.files['S_tt.npz']
        i = np.searchsorted(tt['event'], self.MISSING_LHE)
        self.files['S_tt.npz'] = {k: np.insert(v, i, {'event': self.MISSING_LHE, 'lheId': 399999}.get(k, 80.0))
                                  for k, v in tt.items()}
        with Store(self.files), self.assertRaisesRegex(ValueError, 'not in the LHE record'):
            records.loadHP('S', variants=False, selection=None)


# ---- lheMap

class LheMap(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(22)
        n = 300
        self.nominal = {c: rng.normal(0, 100, n) for c in ('th_px', 'Wh_px', 'tl_py', 'Wl_pz')}
        self.nominal['lheIndex'] = np.arange(n)
        self.perm = rng.permutation(n)[:250]          # a sample with some chunks missing, in another order

    def test_known_permutation(self):
        smp = {k: v[self.perm] for k, v in self.nominal.items()}
        smp['lheIndex'] = np.arange(len(self.perm))
        with Store({'N_lhe.npz': self.nominal, 'V_lhe.npz': smp}):
            np.testing.assert_array_equal(records.lheMap('V', 'N'), self.perm)
            self.assertIsNone(records.lheMap('N', 'N'))
        smp['Wh_px'] = smp['Wh_px'] + np.where(np.arange(len(self.perm)) == 3, 0.1, 0.0)  # one event not in N
        with Store({'N_lhe.npz': self.nominal, 'V_lhe.npz': smp}), self.assertRaises(RuntimeError):
            records.lheMap('V', 'N')


# ---- productionRhoHP

def rhoParams(fp, f0, fm, re, im):
    """The nine spin parameters with only the diagonal and rho_{+-} = re + i im."""
    return np.array([fp, f0, fm, 0, 0, re, im, 0, 0], float)


def sampleDecays(r, n, rng):
    """(theta, phi) of left-handed fermions from a W with parameters r (rhoParams), by accept-reject on
    3/(4 pi) [f+ (1-c)^2/4 + f0 s^2/2 + f- (1+c)^2/4 + s^2/2 (Re rho_{+-} cos 2phi - Im rho_{+-} sin 2phi)], which is
    at most 3/(4 pi)."""
    fp, f0, fm, re, im = r[0], r[1], r[2], r[5], r[6]
    out = []
    while sum(len(o[0]) for o in out) < n:
        c, ph = rng.uniform(-1, 1, 4 * n), rng.uniform(-np.pi, np.pi, 4 * n)
        s2 = 1 - c * c
        W = fp * (1 - c) ** 2 / 4 + f0 * s2 / 2 + fm * (1 + c) ** 2 / 4 + s2 / 2 * (re * np.cos(2 * ph) -
                                                                                   im * np.sin(2 * ph))
        k = rng.uniform(0, 1, 4 * n) < W
        out.append((np.arccos(c[k]), ph[k]))
    return np.concatenate([o[0] for o in out])[:n], np.concatenate([o[1] for o in out])[:n]


class ProductionRho(unittest.TestCase):
    """Classes of LHE events: A and A2 (W+, in range, eta < 0 and > 0, LHE weight 1), B (W+, in range, LHE weight
    0), C (W-, in range), D (W+, pT 150 or 460), E (W+, pT in range, |eta| 2.6); each class decays with its own
    density matrix."""
    RHO = {'A': rhoParams(0.2, 0.7, 0.1, 0.1, -0.08), 'A2': rhoParams(0.3, 0.3, 0.4, -0.1, 0.12), 'B': rhoParams(0.1, 0.1, 0.8, 0.0, 0.0),
           'C': rhoParams(0.6, 0.3, 0.1, -0.15, 0.1), 'D': rhoParams(0.45, 0.1, 0.45, 0.2, 0.15),
           'E': rhoParams(0.1, 0.3, 0.6, -0.2, -0.15)}
    N = 20000

    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(23)
        N = cls.N
        kin = {'A': (rng.uniform(200, 450, N), rng.uniform(-2.4, 0, N)),
               'A2': (rng.uniform(200, 450, N), rng.uniform(0, 2.4, N)),
               'B': (rng.uniform(200, 450, N), rng.uniform(-2.4, 2.4, N)),
               'C': (rng.uniform(200, 450, N), rng.uniform(-2.4, 2.4, N)),
               'D': (np.where(rng.uniform(size=N) < 0.5, 150.0, 460.0), rng.uniform(-2.4, 2.4, N)),
               'E': (rng.uniform(200, 450, N), 2.6 * rng.choice([-1, 1], N))}
        parts = []
        for c, (pt, eta) in kin.items():
            W = wMomenta(pt, eta, rng.uniform(-np.pi, np.pi, N))
            f = helicityDecay(W, *sampleDecays(cls.RHO[c], N, rng))
            parts.append((W, f, np.full(N, -24 if c == 'C' else 24), np.full(N, 0.0 if c == 'B' else 1.0)))
        lhe = {'Wh_id': np.concatenate([p[2] for p in parts]), 'weight': np.concatenate([p[3] for p in parts])}
        setP4(lhe, 'Wh', np.concatenate([p[0] for p in parts], axis=1))
        setP4(lhe, 'Wh_f', np.concatenate([p[1] for p in parts], axis=1))
        cls.files = {'S_lhe.npz': lhe}
        cls.cls = np.repeat(list(kin), N)

    def check(self, r, truth):
        with Store(self.files):
            got = r()
        # statistical error of each parameter from the extraction on the selected class alone
        th = spin.helicityAnglesP4(*(lheTruth.p4(self.files['S_lhe.npz'], n)[:, self.sel] for n in ('Wh', 'Wh_f')))
        cov = spin.extract(*th, 1.0)[1]
        err = np.sqrt(np.maximum(np.diag(cov), 1e-12))
        pull = (got - truth) / err
        self.assertLess(np.max(np.abs(pull)), 4.0, 'pulls %s' % np.round(pull, 1))

    def test_charge_and_lhe_weight(self):
        self.sel = np.isin(self.cls, ('A', 'A2'))         # equal numbers: the mean of their density matrices
        self.check(lambda: records.productionRhoHP('S', +1), 0.5 * (self.RHO['A'] + self.RHO['A2']))

    def test_weights_argument(self):
        w = (self.cls == 'B').astype(float)
        self.sel = self.cls == 'B'
        self.check(lambda: records.productionRhoHP('S', +1, weights=w), self.RHO['B'])

    def test_negative_charge(self):
        self.sel = self.cls == 'C'
        self.check(lambda: records.productionRhoHP('S', -1), self.RHO['C'])

    def test_pt_and_eta_ranges(self):
        self.sel = (self.cls == 'D') & (self.files['S_lhe.npz']['Wh_px'] ** 2 +
                                        self.files['S_lhe.npz']['Wh_py'] ** 2 > 400 ** 2)
        self.check(lambda: records.productionRhoHP('S', +1, ptRange=(450.0, 500.0)), self.RHO['D'])
        self.sel = self.cls == 'E'
        self.check(lambda: records.productionRhoHP('S', +1, etaRange=(2.5, 3.0)), self.RHO['E'])


if __name__ == '__main__':
    unittest.main()
