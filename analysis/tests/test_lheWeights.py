"""Known-answer tests of the weight checks of the production LHE (analysis/studies/vpol/lheWeights.py,
smeftStandalone.processOrder, lheChain copy groups as bootstrap units of records.shiftWithError):
- systematicsRatio on a toy PDF whose ratio is analytic, with the member's and with the central alpha_s;
- hessianUncertainty against hand-computed values, against LHAPDF's PDFSet.uncertainty (when lhapdf imports, i.e.
  in the LCG view), and the replica formula as a planted defect;
- processOrder: the standalone's particle order and the boost to the partonic rest frame;
- copy groups: a Poisson bootstrap over group ids reproduces the spread of a shift over pseudo-experiments when every
  event is written twice; over record ids it is too small by sqrt(2).
(python -m unittest tests.test_lheWeights from analysis/, dev env or LCG view.)"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import lheChain  # noqa: E402
import lheWeights as lw  # noqa: E402
import records as rec  # noqa: E402
import smeftStandalone  # noqa: E402
from tests.test_lheChain import event  # noqa: E402
from tests.test_recordsSelection import rhoParams, sampleDecays  # noqa: E402
from tests.test_shiftError import harmonics  # noqa: E402

try:
    import lhapdf
except ImportError:
    lhapdf = None


class ToyPDF:
    """x f(x, Q) = c x Q for every parton, alpha_s(Q) = d / Q."""
    def __init__(self, c, d):
        self.c, self.d = c, d

    def xfxQ(self, pid, x, Q):
        return self.c * x * Q

    def alphasQ(self, Q):
        return self.d / Q


EV = dict(pdfrwt={1: (21, 0.1, 200.0), 2: (2, 0.03, 200.0)}, xmom={1: (21, 0.1), 2: (2, 0.03)}, muR=180.0, n=2)


class Weights(unittest.TestCase):
    def test_systematics_ratio(self):
        c0, cm, d0, dm = ToyPDF(1.0, 20.0), ToyPDF(1.3, 23.0), 20.0, 23.0
        for kR, kF in ((1, 1), (2, 1), (0.5, 2)):
            want = (1.3 * kF) ** 2 * (dm / d0 / kR) ** 2
            self.assertAlmostEqual(lw.systematicsRatio(EV, cm, c0, kR, kF), want, places=12)
            # the planted defect: every member with the central alpha_s
            self.assertAlmostEqual(lw.systematicsRatio(EV, cm, c0, kR, kF, alphasOf=c0), (1.3 * kF) ** 2 / kR ** 2,
                                   places=12)
        ew = dict(EV, n=0)              # electroweak qq -> tt: no alpha_s power
        self.assertAlmostEqual(lw.systematicsRatio(ew, cm, c0, 2, 1), 1.3 ** 2, places=12)

    def test_hessian_by_hand(self):
        v = [10.0, 10.3, 9.6, 10.0, 10.1, 10.4, 9.7]      # 4 eigenvector members, alpha_s members 10.4 and 9.7
        u = lw.hessianUncertainty(v)
        pdf = np.sqrt(0.09 + 0.16 + 0 + 0.01)
        self.assertAlmostEqual(u['pdf'], pdf)
        self.assertAlmostEqual(u['as_up'], 0.4)
        self.assertAlmostEqual(u['as_down'], 0.3)
        self.assertAlmostEqual(u['up'], np.hypot(pdf, 0.4))
        self.assertAlmostEqual(u['down'], np.hypot(pdf, 0.3))
        # both alpha_s members above the central: no downward alpha_s error
        self.assertEqual(lw.hessianUncertainty(v[:5] + [10.4, 10.2])['as_down'], 0.0)
        # the replica formula is not the Hessian one (planted defect)
        self.assertGreater(abs(lw.replicaUncertainty(v[:5]) - lw.hessianUncertainty(v[:5], 0)['pdf']), 0.1)

    @unittest.skipIf(lhapdf is None, 'lhapdf not importable (run in the LCG view)')
    def test_hessian_against_lhapdf(self):
        lhapdf.setVerbosity(0)
        rng = np.random.default_rng(3)
        for name in ('NNPDF31_nnlo_as_0118_mc_hessian_pdfas', 'NNPDF40_nnlo_hessian_pdfas', 'PDF4LHC21_40_pdfas'):
            s = lhapdf.getPDFSet(name)
            for _ in range(5):
                v = 100 * (1 + 0.02 * rng.normal(size=s.size))
                ref, own = s.uncertainty(list(v)), lw.hessianUncertainty(v)
                # LHAPDF's values differ from the exact formula by up to 4e-9 relative
                self.assertAlmostEqual(own['up'], ref.errplus, delta=1e-7 * ref.errplus)
                self.assertAlmostEqual(own['down'], ref.errminus, delta=1e-7 * ref.errminus)
                self.assertGreater(abs(lw.replicaUncertainty(v) - ref.errplus), 0.5 * ref.errplus)

    def test_neff_and_compare(self):
        # groups of 1, 3, 1 records: N_eff = 25 / 11
        self.assertAlmostEqual(lw.neffOverN([1, 3, 3, 3, 1]), 5 / 11)
        per, worst = lw.compareRatios([[1.0, 2.0], [1.5, 1.0]], [[1.0, 2.0 * (1 + 1e-3)], [1.5, 1.0]])
        self.assertAlmostEqual(worst, 1e-3 / (1 + 1e-3))
        self.assertEqual(per[0], 0.0)

    def test_process_order(self):
        rows = [line.split() for line in event(250)[2:14]]
        pdgs, P = smeftStandalone.processOrder(rows)
        self.assertEqual(pdgs, [21, 21, 4, -3, 5, 11, -12, -5])
        self.assertAlmostEqual(P[3, 0] + P[3, 1], 0.0, places=9)
        # the boost keeps the transverse momenta and the masses
        self.assertAlmostEqual(P[1, 2], 125.0)
        m2 = lambda p: p[0] ** 2 - p[1] ** 2 - p[2] ** 2 - p[3] ** 2
        self.assertAlmostEqual(m2(P[:, 4]), 1000.0 ** 2 - 20.0 ** 2, places=6)


class CopyGroups(unittest.TestCase):
    def test_group_ids_are_the_bootstrap_unit(self):
        r0 = rhoParams(0.25, 0.55, 0.20, 0.05, 0.0)
        rng = np.random.default_rng(21)
        n, shifts, sigGroup, sigRecord = 1500, [], [], []
        for _ in range(120):
            th, ph = sampleDecays(r0, n, rng)
            th, ph = np.repeat(th[:n], 2), np.repeat(ph[:n], 2)          # every event written as 2 copies
            group = lheChain.eventId(3, 2 * (np.arange(2 * n) // 2))      # (chunk, first record of the group)
            record = lheChain.eventId(3, np.arange(2 * n))
            f = harmonics(th, ph)
            d = {'thetaStar': th, 'phiStar': ph, 'w': np.ones(2 * n)}
            # no shower noise: the shift moves with the shared decay angles only, which the copies repeat
            g, gv = f, 1.2 * f
            k = np.ones(2 * n, bool)
            seed = int(rng.integers(1 << 30))
            out = [rec.shiftWithError(d, k, g, r0, d, k, gv, nboot=40, rng=np.random.default_rng(seed), ids=(i, i))
                   for i in (group, record)]
            shifts.append(out[0][0])
            sigGroup.append(out[0][1])
            sigRecord.append(out[1][1])
        spread = np.std(shifts, axis=0, ddof=1)
        big = spread > 0.2 * spread.max()          # parameters the angles move
        # 120 experiments: the spread is known to 6.5%, the mean bootstrap sigma to about 1%
        np.testing.assert_allclose(np.mean(sigGroup, axis=0)[big], spread[big], rtol=0.2)
        np.testing.assert_allclose(np.mean(sigRecord, axis=0)[big] * np.sqrt(2), spread[big], rtol=0.2)


if __name__ == '__main__':
    unittest.main()
