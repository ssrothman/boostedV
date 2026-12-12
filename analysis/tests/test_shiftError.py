"""Known-answer tests of records.shiftWithError (analysis/studies/vpol): the quoted uncertainty of a variation's shift,
and of the difference of the shifts of two variations, against their spread over independent pseudo-experiments,
with the variations' rows paired to the nominal through an LHE map (as for a variation merged in another order); and
the refusal of ids that do not name the same LHE events (python -m unittest tests.test_shiftError from analysis/,
dev env)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import records as rec  # noqa: E402
from tests.test_recordsSelection import rhoParams, sampleDecays  # noqa: E402

R0 = rhoParams(0.25, 0.55, 0.20, 0.05, 0.0)
NOISE = 0.3
N = 3000


def harmonics(th, ph):
    s2 = np.sin(th) ** 2
    return np.array([1.5 * np.cos(th) ** 2 - 0.5, s2 * np.cos(2 * ph), s2 * np.sin(2 * ph),
                     np.sin(2 * th) * np.cos(ph), np.sin(2 * th) * np.sin(ph)])


def samples(rng, nvar=1):
    """A nominal sample and nvar variations of the same N LHE events: the same decay angles, independent estimator
    noise, each sample without a random tenth of the events. A variation's LHE record is the nominal's in another
    order (perm: nominal row of each of its rows, what lheMap returns); its rows and 'event' follow its own order, so
    that 'event' does not name the same LHE event as in the nominal. Returns (d, g, [(dv, gv, perm), ...])."""
    th, ph = sampleDecays(R0, N, rng)
    f = harmonics(th, ph)
    out = []
    for order in [np.arange(N)] + [rng.permutation(N) for _ in range(nvar)]:
        keep = np.flatnonzero(rng.random(N) > 0.1)          # rows of this sample's own LHE record
        lhe = order[keep]                                   # the nominal LHE rows of these events
        out.append(({'thetaStar': th[lhe], 'phiStar': ph[lhe], 'w': np.ones(len(keep)), 'event': keep,
                     'lheRow': keep}, f[:, lhe] + NOISE * rng.normal(size=(5, len(keep))), order))
    return out[0][0], out[0][1], out[1:]


def shift(d, g, dv, gv, ids, rng, frac=1.0, **kw):
    # frac < 1 selects a part of the rows of each sample: ids applied to other rows than the selected ones do not pair
    sel = np.random.default_rng(len(d['w']) + len(dv['w']))
    k, kv = sel.random(len(d['w'])) < frac, sel.random(len(dv['w'])) < frac
    return rec.shiftWithError(d, k, g[:, k], R0, dv, kv, gv[:, kv], ids=ids, rng=rng, **kw)


class ShiftError(unittest.TestCase):
    def test_sigma_is_the_spread_of_the_shift(self):
        # also of the difference of the shifts of two variations, whose replicas share the counts through nIds
        rng = np.random.default_rng(11)
        shifts, sig, diff, sigDiff = [], [], [], []
        for _ in range(150):
            d, g, var = samples(rng, nvar=2)
            seed = int(rng.integers(1 << 30))
            r = [shift(d, g, dv, gv, (d['lheRow'], perm[dv['lheRow']]), np.random.default_rng(seed), nboot=40,
                       nIds=N, frac=0.8) for dv, gv, perm in var]
            shifts.append(r[0][0])
            sig.append(r[0][1])
            diff.append(r[0][0] - r[1][0])
            sigDiff.append(np.std(r[0][2] - r[1][2], axis=0, ddof=1))
        # 150 experiments: a spread is known to 6% (3 sigma: 0.18), the mean of the bootstrap sigma to 1%
        for x, s in ((shifts, sig), (diff, sigDiff)):
            x = np.array(x)
            spread = x.std(axis=0, ddof=1)
            np.testing.assert_allclose(np.mean(s, axis=0), spread, rtol=0.18)
            # no shift was injected
            self.assertLess(np.max(np.abs(x.mean(axis=0)) / (spread / np.sqrt(len(x)))), 3.5)

    def test_shared_events_cancel(self):
        # ids that pair no event (the variation's LHE rows offset out of range): the fluctuations of the shared
        # decays no longer cancel, so the uncertainty is larger
        rng = np.random.default_rng(12)
        paired, unpaired = [], []
        for _ in range(6):
            d, g, [(dv, gv, perm)] = samples(rng)
            paired.append(shift(d, g, dv, gv, (d['lheRow'], perm[dv['lheRow']]), rng, nboot=30)[1])
            unpaired.append(shift(d, g, dv, gv, (d['lheRow'], perm[dv['lheRow']] + N), rng, nboot=30)[1])
        paired, unpaired = np.mean(paired, axis=0), np.mean(unpaired, axis=0)
        self.assertTrue(np.all(unpaired > 1.3 * paired), (paired, unpaired))

    def test_weight_is_copies(self):
        # a row of weight M is M rows of weight 1 that share its LHE id (one bootstrap count), in the shift and in
        # every replica; with 5 estimators and 5 free parameters the fit solves the means exactly, so the covariance
        # (which treats copies differently) does not enter
        rng = np.random.default_rng(15)
        d, g, [(dv, gv, perm)] = samples(rng)
        ids = (d['lheRow'], perm[dv['lheRow']])
        w = (rng.integers(1, 5, len(d['w'])), rng.integers(1, 5, len(dv['w'])))

        def run(a, ga, b, gb, idsAB):
            return rec.shiftWithError(a, np.ones(len(a['w']), bool), ga, R0, b, np.ones(len(b['w']), bool), gb,
                                      ids=idsAB, rng=np.random.default_rng(3), nboot=20, nIds=N)

        def expand(x, gx, idx, wx):
            rows = np.repeat(np.arange(len(wx)), wx)
            return dict({k: v[rows] for k, v in x.items()}, w=np.ones(len(rows))), gx[:, rows], idx[rows]

        weighted = run(dict(d, w=w[0].astype(float)), g, dict(dv, w=w[1].astype(float)), gv, ids)
        (dn, gn, idn), (dw, gw, idw) = expand(d, g, ids[0], w[0]), expand(dv, gv, ids[1], w[1])
        copies = run(dn, gn, dw, gw, (idn, idw))
        np.testing.assert_allclose(weighted[0], copies[0], rtol=0, atol=1e-7)
        np.testing.assert_allclose(weighted[2], copies[2], rtol=0, atol=1e-7)
        # the weights matter here: ignoring them moves the shift
        unweighted = run(d, g, dv, gv, ids)
        self.assertGreater(np.max(np.abs(unweighted[0] - weighted[0]) / weighted[1]), 0.1)

    def test_refuses_ids_of_other_events(self):
        rng = np.random.default_rng(14)
        d, g, [(dv, gv, perm)] = samples(rng)
        bad = {'event numbers of the two samples': (d['event'], dv['event']),
               'LHE map shifted by one event': (d['lheRow'], perm[dv['lheRow']] + 1),
               "the variation's own LHE rows, not mapped": None}
        for what, ids in bad.items():
            with self.subTest(what), self.assertRaises(ValueError):
                shift(d, g, dv, gv, ids, rng, nboot=2)
        rec.checkPairing(np.concatenate([d['lheRow'], perm[dv['lheRow']]]),
                         np.concatenate([d['thetaStar'], dv['thetaStar']]),
                         np.concatenate([d['phiStar'], dv['phiStar']]))


if __name__ == '__main__':
    unittest.main()
