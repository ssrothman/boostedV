"""Known-answer tests of analysis/studies/vpol/ewOffset.py: B against the prediction difference of an explicit
two-component mixture (F = (1 - f) F_QCD + f F_EW solved for F_QCD independently), A against its definition on
hand-set bins, the null cases (F_EW = F gives B = 0; D_EW = D_b gives A = 0), and the errors against finite-difference
propagation (python -m unittest tests.test_ewOffset from analysis/, dev env)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import ewOffset  # noqa: E402


class TestDecompose(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(4)
        self.F = np.array([0.002, 0.696, 0.302])
        self.FEW = np.array([0.003, 0.557, 0.440])
        self.CEW = np.diag([3e-3, 7e-3, 5e-3]) ** 2
        self.f, self.fErr = 0.0013, 0.00002
        self.rows = [dict(omega=om, f=fb, fErr=0.03 * fb, DEW=dew, DEWerr=0.02, Db=db, g=rng.normal(0, 1, 3))
                     for om, fb, dew, db in ((900., 0.0012, -0.26, 0.0006), (250., 0.0019, -0.26, -0.0007),
                                             (40., 0.0031, -0.31, 0.0094))]

    def run_(self, **kw):
        a = dict(rows=self.rows, F=self.F, FEW=self.FEW, CEW=self.CEW, f=self.f, fErr=self.fErr)
        a.update(kw)
        return ewOffset.decompose(**a)

    def test_B_is_the_mixture_prediction_difference(self):
        FQ = np.linalg.solve(np.eye(3) * (1 - self.f), self.F - self.f * self.FEW)
        om = np.array([r['omega'] for r in self.rows])
        pa = np.array([r['g'] @ self.F for r in self.rows])
        pq = np.array([r['g'] @ FQ for r in self.rows])
        res = self.run_()
        self.assertAlmostEqual(res['B'], -np.sum(om * (pa - pq)) / om.sum(), places=14)
        np.testing.assert_allclose(res['F_QCD'], FQ, atol=1e-15)
        np.testing.assert_allclose(res['predShift'], pa - pq, atol=1e-15)

    def test_A_definition(self):
        om = np.array([r['omega'] for r in self.rows])
        val = sum(r['omega'] * r['f'] * (r['DEW'] - r['Db']) for r in self.rows) / om.sum()
        self.assertAlmostEqual(self.run_()['A'], val, places=15)

    def test_nulls(self):
        self.assertEqual(self.run_(FEW=self.F)['B'], 0.0)
        rows = [dict(r, DEW=r['Db']) for r in self.rows]
        self.assertEqual(self.run_(rows=rows)['A'], 0.0)

    def test_errors_by_finite_differences(self):
        h = 1e-7
        base = self.run_()
        grad = np.array([(self.run_(FEW=self.FEW + h * e)['B'] - base['B']) / h for e in np.eye(3)])
        dBdf = (self.run_(f=self.f + h)['B'] - base['B']) / h
        Berr = np.hypot(np.sqrt(grad @ self.CEW @ grad), dBdf * self.fErr)
        self.assertAlmostEqual(base['B_err'] / Berr, 1.0, places=5)
        om = np.array([r['omega'] for r in self.rows])
        gA = []
        for i in range(3):
            for key, err in (('DEW', 'DEWerr'), ('f', 'fErr')):
                rows = [dict(r) for r in self.rows]
                rows[i][key] += h
                gA.append(((self.run_(rows=rows)['A'] - base['A']) / h) * self.rows[i][err])
        self.assertAlmostEqual(base['A_err'] / np.sqrt(np.sum(np.square(gA))), 1.0, places=5)


if __name__ == '__main__':
    unittest.main()
