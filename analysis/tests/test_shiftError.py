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



class TruthShift(unittest.TestCase):
    """shiftWithError with fit=records.truthEven: the shift of the density matrix of true angles between two samples of
    the same events, with the paired bootstrap of the estimator fits."""

    def experiment(self, rng, delta, nboot=40, same=False):
        # the variation: the nominal's events and angles (a 90% subset of them in another order, or with `same` the
        # nominal's own rows), reweighted to rho_00 + delta (exact in expectation)
        d, _, [(dv, _, perm)] = samples(rng)
        if same:
            dv, perm = dict(d), np.arange(N)
        r1 = R0 + np.array([-delta / 2, delta, -delta / 2, 0, 0, 0, 0, 0, 0])
        from bvana import spin
        dens = lambda r, th, ph: spin.decayDistribution(th, ph, spin.rhoMatrix(r), 1.0)
        dv = dict(dv, w=dens(r1, dv['thetaStar'], dv['phiStar']) / dens(R0, dv['thetaStar'], dv['phiStar']))
        x, xv = np.array([d['thetaStar'], d['phiStar']]), np.array([dv['thetaStar'], dv['phiStar']])
        k, kv = np.ones(len(d['w']), bool), np.ones(len(dv['w']), bool)
        return rec.shiftWithError(d, k, x, R0, dv, kv, xv, ids=(d['lheRow'], perm[dv['lheRow']]),
                                  rng=np.random.default_rng(int(rng.integers(1 << 30))), nboot=nboot, nIds=N,
                                  fit=rec.truthEven)

    def test_same_angles_give_zero(self):
        sh, sig, _ = self.experiment(np.random.default_rng(21), 0.0, same=True)
        np.testing.assert_allclose(sh, 0, atol=1e-12)
        np.testing.assert_allclose(sig, 0, atol=1e-12)

    def test_injected_shift_and_sigma(self):
        # 100 pseudo-experiments: the mean shift is the injected +0.05 in rho_00 and 0 elsewhere, and the bootstrap
        # sigma is the spread of the shift (known to 7%; 3 sigma 0.21)
        rng = np.random.default_rng(22)
        r = [self.experiment(rng, 0.05) for _ in range(100)]
        x, s = np.array([a[0] for a in r]), np.array([a[1] for a in r])
        spread = x.std(axis=0, ddof=1)
        np.testing.assert_allclose(s.mean(axis=0), spread, rtol=0.21)
        pull = (x.mean(axis=0) - np.array([0.05, 0, 0, 0, 0])) / (spread / np.sqrt(len(x)))
        self.assertLess(np.max(np.abs(pull)), 3.5, pull)

    def test_injected_estimator_shift_with_response_noise(self):
        # an injected rho_00 + 0.3 on a variation (by reweighting): (planted - unplanted) shift of the estimator fit
        # is 0.3, and with resampleResponse the sigma of that difference (replica differences) is its spread over
        # 120 pseudo-experiments (known to 6.5%; 3 sigma 0.2); with the response fixed it is 1.28 times the spread
        rng = np.random.default_rng(31)
        from bvana import spin
        dens = lambda r, th, ph: spin.decayDistribution(th, ph, spin.rhoMatrix(r), 1.0)
        r1 = R0 + np.array([-0.15, 0.3, -0.15, 0, 0, 0, 0, 0, 0])
        x, s = [], []
        for _ in range(120):
            d, g, [(dv, gv, perm)] = samples(rng)
            dp = dict(dv, w=dens(r1, dv['thetaStar'], dv['phiStar']) / dens(R0, dv['thetaStar'], dv['phiStar']))
            k, kv = np.ones(len(d['w']), bool), np.ones(len(dv['w']), bool)
            seed = int(rng.integers(1 << 30))
            a, b = (rec.shiftWithError(d, k, g, R0, y, kv, gv, ids=(d['lheRow'], perm[dv['lheRow']]),
                                       rng=np.random.default_rng(seed), nboot=40, nIds=N, resampleResponse=True)
                    for y in (dp, dv))
            x.append(a[0] - b[0])
            s.append(np.std(a[2] - b[2], axis=0, ddof=1))
        x, s = np.array(x), np.array(s)
        spread = x.std(axis=0, ddof=1)
        np.testing.assert_allclose(s.mean(axis=0), spread, rtol=0.2)
        pull = (x.mean(axis=0) - np.array([0.3, 0, 0, 0, 0])) / (spread / np.sqrt(len(x)))
        self.assertLess(np.max(np.abs(pull)), 3.5, pull)

    def test_even_parameters_do_not_depend_on_pMinus(self):
        from bvana import polar, spin
        th, ph = sampleDecays(R0, 2000, np.random.default_rng(23))
        a = polar.paramsToTheta(spin.extract(th, ph, 1.0)[0])[:5]
        b = polar.paramsToTheta(spin.extract(th, ph, 0.3)[0])[:5]
        np.testing.assert_allclose(a, b, atol=1e-12)
        np.testing.assert_allclose(rec.truthEven(np.array([th, ph]), np.ones(len(th))), a, atol=1e-12)

    def test_truth_from_moments_equals_extract(self):
        from bvana import spin
        th, ph = sampleDecays(R0, 2000, np.random.default_rng(29))
        w = np.random.default_rng(30).uniform(0.2, 2.0, len(th))
        np.testing.assert_allclose(rec.truthEvenOfMoments(spin.testFunctions(th, ph), w),
                                   rec.truthEven(np.array([th, ph]), w), atol=1e-12)


class PairedPull(unittest.TestCase):
    """records.pairedPull: y - x per LHE id, weighted by the x rows' weights, over the ids present once in both."""

    @staticmethod
    def pair(rng, n=4000, shift=0.0, noise=1.0):
        """x and y of the same n ids, each in its own random order, with an id only in x, one only in y and one repeated in y;
        y = x + shift * (1 + id/n) + noise; weights depend on the id."""
        ids = np.arange(n)
        x = rng.normal(5.0, 2.0, n)
        w = 0.5 + ids / n
        d = shift * (1 + ids / n) + rng.normal(0, noise, n)
        perm, px = rng.permutation(n), rng.permutation(n)
        ix = np.append(ids[px], n + 1)
        xx, wx = np.append(x[px], 99.0), np.append(w[px], 1.0)
        iy = np.concatenate([ids[perm], [n + 2, 7]])
        yy = np.concatenate([(x + d)[perm], [-99.0, 1e6]])
        return xx, ix, yy, iy, wx, d, w, ids

    def test_injected_shift_known_mean(self):
        xx, ix, yy, iy, wx, d, w, ids = self.pair(np.random.default_rng(41), shift=0.3, noise=0.0)
        keep = ids != 7     # id 7 appears twice in y: dropped
        m, e, _, n, _ = rec.pairedPull(xx, ix, yy, iy, wx)
        self.assertEqual(n, keep.sum())
        self.assertAlmostEqual(m, (w[keep] * d[keep]).sum() / w[keep].sum(), places=12)
        self.assertAlmostEqual(e, np.sqrt((w[keep] ** 2 * (d[keep] - m) ** 2).sum()) / w[keep].sum(), places=12)

    def test_error_is_the_spread(self):
        means, errs = [], []
        for k in range(200):
            xx, ix, yy, iy, wx, *_ = self.pair(np.random.default_rng(100 + k), n=1000, shift=0.2)
            m, e, *_ = rec.pairedPull(xx, ix, yy, iy, wx)
            means.append(m)
            errs.append(e)
        expected = 0.2 * np.average(1 + np.arange(1000) / 1000, weights=0.5 + np.arange(1000) / 1000)
        self.assertLess(abs(np.mean(means) - expected), 4 * np.std(means) / np.sqrt(200))
        self.assertAlmostEqual(np.std(means, ddof=1) / np.mean(errs), 1.0, delta=0.15)


if __name__ == '__main__':
    unittest.main()
