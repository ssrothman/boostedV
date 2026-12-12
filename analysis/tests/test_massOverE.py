"""Known-answer tests of the jet m/E behind the finite-boost forms (bvana.polar.massOverE, make_variants.variants)
on constituents stored in float32 as in the vpolgen ntuples: a boosted massless two-body decay recovers m/E and
P2x = P2(cos theta*); a muon jet, whose mass the stored precision does not resolve, and a one-photon jet give NaN
finite-boost forms, not infinities (python -m unittest tests.test_massOverE from analysis/, dev env)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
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
        """W -> two massless partons at pT 300-1500 GeV: m/E to 1e-3 and P2x = (3 cos^2 theta* - 1)/2 to 1e-3."""
        rng = np.random.default_rng(11)
        n = 200
        theta, phi = np.arccos(rng.uniform(-1, 1, n)), rng.uniform(-np.pi, np.pi, n)
        pt, eta, vphi = rng.uniform(300, 1500, n), rng.uniform(-2, 2, n), rng.uniform(-np.pi, np.pi, n)
        f, fb = polar.boostedPair(theta, phi, MW, pt, eta, vphi)
        rows, c = stored([[[x[i] for x in f], [x[i] for x in fb]] for i in range(n)])
        out = make_variants.variants(rows, c)
        Ev = np.sqrt((pt * np.cosh(eta)) ** 2 + MW ** 2)
        np.testing.assert_allclose(out['jet_mOverE'], MW / Ev, rtol=1e-3)
        np.testing.assert_allclose(out['E3d__P2x'], (3 * np.cos(theta) ** 2 - 1) / 2, atol=1e-3)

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


if __name__ == '__main__':
    unittest.main()
