"""Known-answer tests of the jet m/E behind the finite-boost forms (bvana.polar.massOverE and its users
make_variants.variants, eventRecords.ak8Variants (decl2) and eventRecords.mergedVariants (W pair of three subjets))
on constituents stored in float32 as in the vpolgen ntuples: a boosted massless two-body decay recovers m/E and
P2x = P2(cos theta*); a muon jet, whose mass the stored precision does not resolve, and a one-photon jet give NaN
finite-boost forms, not infinities (python -m unittest tests.test_massOverE from analysis/, dev env)."""
import os
import sys
import unittest
from unittest import mock

import awkward as ak
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import eventRecords  # noqa: E402
import make_variants  # noqa: E402
from bvana import polar  # noqa: E402

MW, MMU = 80.4, 0.10566


def stored(parts):
    """Constituents and jet rows as make_variants.jetConstituents gives them: (pt, eta, phi, e) rounded to float32.
    parts: list of jets, each a list of four-vectors (px, py, pz, E) in double."""
    c = {k: [] for k in ('pt', 'eta', 'phi', 'e', 'owner')}
    rows = {k: [] for k in ('event', 'jetIdx', 'pt', 'eta', 'phi')}
    for j, jet in enumerate(parts):
        v = np.array(jet, dtype=float)
        pt = np.hypot(v[:, 0], v[:, 1])
        for k, x in (('pt', pt), ('eta', np.arcsinh(v[:, 2] / pt)), ('phi', np.arctan2(v[:, 1], v[:, 0])),
                     ('e', v[:, 3])):
            c[k].extend(np.float32(x).astype(float))
        c['owner'].extend([j] * len(v))
        s = v.sum(axis=0)
        spt = np.hypot(s[0], s[1])
        for k, x in (('event', j), ('jetIdx', 0), ('pt', spt), ('eta', np.arcsinh(s[2] / spt)),
                     ('phi', np.arctan2(s[1], s[0]))):
            rows[k].append(x)
    c = {k: np.array(v) for k, v in c.items()}
    c['owner'] = c['owner'].astype(int)
    c['q'] = np.zeros(len(c['pt']))
    c['px'], c['py'], c['pz'] = c['pt'] * np.cos(c['phi']), c['pt'] * np.sin(c['phi']), c['pt'] * np.sinh(c['eta'])
    rows = {k: np.array(v, dtype=np.float32 if k in ('pt', 'eta', 'phi') else int) for k, v in rows.items()}
    return rows, c


def massive(m, pt, eta, phi):
    p = np.array([pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)])
    return [*p, np.sqrt(m * m + p @ p)]


class TestMassOverE(unittest.TestCase):
    def test_boostedPair(self):
        """W -> two massless partons at pT 300-3000 GeV, |eta| < 2 (E up to 11 TeV, m/E down to 0.0077, inside a
        cut 20 times higher): m/E to 1e-3 and P2x = (3 cos^2 theta* - 1)/2 to 2e-3 (float32 angles)."""
        rng = np.random.default_rng(11)
        n = 200
        theta, phi = np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)
        pt, eta, vphi = rng.uniform(300, 3000, n), rng.uniform(-2, 2, n), rng.uniform(-np.pi, np.pi, n)
        f, fb = polar.boostedPair(theta, phi, MW, pt, eta, vphi)
        rows, c = stored([[[x[i] for x in f], [x[i] for x in fb]] for i in range(n)])
        out = make_variants.variants(rows, c)
        Ev = np.sqrt((pt * np.cosh(eta)) ** 2 + MW ** 2)
        np.testing.assert_allclose(out['jet_mOverE'], MW / Ev, rtol=1e-3)
        np.testing.assert_allclose(out['E3d__P2x'], (3 * np.cos(theta) ** 2 - 1) / 2, atol=2e-3)

    def test_unresolvedMass(self):
        """A 790-GeV muon with three soft photons (m = 0.106 GeV, m/E = 1.3e-4) and a single photon: the stored
        constituents do not resolve m^2 (rounding larger than m^2), so m/E and the finite-boost forms are NaN; the
        energy-weighted forms of the same jets stay finite."""
        mu = massive(MMU, 275.7531, 1.711537, 0.3)
        soft = [massive(0.0, pt, 1.711537 + de, 0.3 + dp) for pt, de, dp in
                ((0.522, 1e-4, 1e-4), (0.0101, -2e-4, 1e-4), (0.0013, 3e-4, -2e-4))]
        gamma = massive(0.0, 230.0, -0.4, 2.0)
        rows, c = stored([[mu, *soft], [gamma]])
        o = c['owner']
        E = np.bincount(o, weights=c['e'])
        P2 = sum(np.bincount(o, weights=c[k]) ** 2 for k in ('px', 'py', 'pz'))
        v = np.array([mu, *soft])
        m2 = v[:, 3].sum() ** 2 - (v[:, :3].sum(axis=0) ** 2).sum()
        self.assertGreater(abs(E[0] ** 2 - P2[0] - m2), m2)        # the premise: rounding exceeds m^2
        out = make_variants.variants(rows, c)
        for k in ('jet_mOverE', 'E3d__P2x', 'E3d__sDx_cos', 'E3d__sDx_sin'):
            self.assertTrue(np.isnan(out[k]).all(), k)
        self.assertTrue(np.isfinite(out['E3d__P2'][0]))
        np.testing.assert_allclose(polar.massOverE(np.array([MW ** 2, 0.0, -1.0]), np.array([500.0, 1.0, 1.0])),
                                   [MW / 500.0, np.nan, np.nan])


class TestEventRecordsSites(unittest.TestCase):
    """decl2 (two kT subjets of the jet, the jet's m/E) and the top3 W pair (subjets 0 and 1, the pair's m/E) on three
    jets: a W -> qq (decl2 subjets = the quarks), a W -> qq plus a b (subjets q, q, b; the true b on subjet 2, so the
    'bTruth' pair is the W), and the muon jet of TestMassOverE (all its forms NaN). The ntuple readers are mocked."""

    def test_decl2AndTop3(self):
        th, ph = np.array([1.1, 0.6]), np.array([0.7, -2.0])
        f, fb = polar.boostedPair(th, ph, MW, np.array([700.0, 500.0]), np.array([0.3, -0.5]), np.array([1.0, -1.0]))
        quarks = [([x[i] for x in f], [x[i] for x in fb]) for i in range(2)]
        b = massive(0.0, 90.0, -0.5 + 0.45, -1.0 - 0.4)
        mu = massive(MMU, 275.7531, 1.711537, 0.3)
        soft = [massive(0.0, pt, 1.711537 + de, 0.3 + dp) for pt, de, dp in
                ((0.522, 1e-4, 1e-4), (0.0101, -2e-4, 1e-4), (0.0013, 3e-4, -2e-4))]
        rows, c = stored([list(quarks[0]), [*quarks[1], b], [mu, *soft]])
        sub2 = np.array([0, 1, 0, 1, 1, 0, 1, 1, 1])
        sub3 = np.array([0, 1, 0, 1, 2, 0, 1, 2, 2])
        o = c['owner']
        part = ak.Array([{k: c[x][o == j].astype(np.float32) for k, x in (('Part_pt', 'pt'), ('Part_eta', 'eta'),
                                                                         ('Part_phi', 'phi'), ('Part_e', 'e'))}
                         for j in range(3)])
        part = ak.with_field(part, ak.zeros_like(part.Part_pt, dtype=np.int32), 'Part_lep')
        ak4 = {'event': np.zeros(0, int), 'pt': np.zeros(0), 'eta': np.zeros(0), 'phi': np.zeros(0)}
        bEta, bPhi = np.arcsinh(b[2] / np.hypot(b[0], b[1])), np.arctan2(b[1], b[0])
        tt = {'event': np.arange(3)}
        for k, v in (('th_eta', rows['eta']), ('th_phi', rows['phi']), ('th_d1Eta', np.full(3, bEta)),
                     ('th_d1Phi', np.full(3, bPhi))):
            tt[k] = np.asarray(v, float)
        for k in ('Wh_d1Eta', 'Wh_d1Phi', 'Wh_d2Eta', 'Wh_d2Phi'):
            tt[k] = np.zeros(3)
        with mock.patch.object(eventRecords, 'subjetLabels', lambda files: [sub2, sub3]), \
                mock.patch.object(eventRecords, '_events', lambda files, fields: part):
            wide = eventRecords.ak8Variants(['x'], rows, c, ak4)
            top3 = eventRecords.mergedVariants(['x'], rows, c, tt)
        p2 = (3 * np.cos(th) ** 2 - 1) / 2
        np.testing.assert_allclose(wide['decl2__P2x'][0], p2[0], atol=1e-3)
        np.testing.assert_allclose(top3['bTruth__P2x'][1], p2[1], atol=1e-3)
        for k in ('decl2__P2x', 'decl2__sDx_cos', 'decl2__sDx_sin'):
            self.assertTrue(np.isnan(wide[k][2]), k)
        for k in ('bTruth__P2x', 'mass__P2x', 'bTruth__sDx_cos', 'mass__sDx_sin'):
            self.assertTrue(np.isnan(top3[k][2]), k)


if __name__ == '__main__':
    unittest.main()
