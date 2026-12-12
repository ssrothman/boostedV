"""Known-answer tests of analysis/studies/vpol/colourFlow.py on events in vibegraph's format and tag conventions: the
rewrite reproduces a generator event of its own flow byte for byte, the round trips octet -> singlet -> octet and back,
the tag balance (a t/t~ swap is refused, a balanced but wrong connection is refused by the convention check), the O/S
writer and its comparison (a reordered S file is refused), the flow draw from the event id, the singlet probability
and the per-event seed; for the flow-correction weight: the generator's probability on analytic points, the singlet
projection of pure gluon and pure photon JAMPs, the bound w <= 9 and its approach, the unit mean at fixed kinematics,
the side-record reader (shuffled ids, unknown ids and hypotheses, a non-finite N_eff/N refused), the #colourflow
fields of the writer, and the refusal of every writer mode to write over its input
(python -m unittest tests.test_colourFlow from analysis/, dev env)."""
import io
import json
import os
import sys
import tempfile
import unittest
import warnings

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import colourFlow  # noqa: E402

FMT = '%9d %2d %4d %4d %4d %4d %+.10e %+.10e %+.10e %.10e %.10e 0.0000e+00 %.4e\n'


def event(flow, qFirst=True, lheid=(3, 0), tags=None):
    """u u~ -> t t~ -> (b c s~)(b~ e- ve~) in vibegraph's line order, with its octet ('O') or singlet ('S') tags;
    tags overrides {line: (colour, anticolour)}."""
    q, qb = (501, 0) if flow == 'S' else (503, 0), (0, 501)
    tb = (0, 503) if flow == 'S' else (0, 501)
    rows = [(2, -1, 0, 0) + q + (0, 0, 500.0), (-2, -1, 0, 0) + qb + (0, 0, -400.0),
            (-6, 2, 1, 2) + tb + (-50, 10, -300), (-24, 2, 3, 3, 0, 0, -40, 5, -200),
            (6, 2, 1, 2, 503, 0, 50, -10, 400),
            (24, 2, 5, 5, 0, 0, 40, -5, 300), (4, 1, 6, 6, 502, 0, 20, 1, 150), (-3, 1, 6, 6, 0, 502, 20, -6, 150),
            (5, 1, 5, 5, 503, 0, 10, -5, 100), (11, 1, 4, 4, 0, 0, -20, 2, -100), (-12, 1, 4, 4, 0, 0, -20, 3, -100),
            (-5, 1, 3, 3) + tb + (-10, 5, -100)]
    if not qFirst:
        rows[0], rows[1] = rows[1][:2] + rows[0][2:4] + rows[1][4:], rows[0][:2] + rows[1][2:4] + rows[0][4:]
    for i, t in (tags or {}).items():
        rows[i] = rows[i][:4] + t + rows[i][6:]
    lines = ['%d 1 +1.5968708e+01 2.55e+02 7.55e-03 1.02e-01\n' % len(rows)]
    lines += [FMT % (r[:6] + (float(r[6]), float(r[7]), float(r[8]), abs(float(r[8])) + 1, 0.0, 9.0)) for r in rows]
    lines += ['<event num> %d </event num>\n' % (100000 * lheid[0] + lheid[1]),
              '#lheid %d %d %d 1 1\n' % (lheid[0], lheid[1], lheid[1]), '<rwgt>\n',
              "<wgt id='sm'> +1.0e+01 </wgt>\n", '</rwgt>\n']
    return lines


def text(events):
    head = ['<LesHouchesEvents version="3.0">\n', '<init>\n', '2212 2212 6.8e3 6.8e3 0 0 325300 325300 -4 1\n',
            '</init>\n']
    return head + [x for e in events for x in ['<event>\n'] + e + ['</event>\n']] + ['</LesHouchesEvents>\n']


class ColourFlow(unittest.TestCase):
    def test_rewrite_and_round_trips(self):
        for qFirst in (True, False):
            o, s = event('O', qFirst), event('S', qFirst)
            self.assertEqual((colourFlow.flowOf(o), colourFlow.flowOf(s)), ('O', 'S'))
            self.assertEqual(colourFlow.rewrite(o, 'O'), o)
            self.assertEqual(colourFlow.rewrite(s, 'S'), s)
            self.assertEqual(colourFlow.rewrite(o, 'S'), s)
            self.assertEqual(colourFlow.rewrite(s, 'O'), o)
            self.assertEqual(colourFlow.rewrite(colourFlow.rewrite(o, 'S'), 'O'), o)
            self.assertEqual(colourFlow.rewrite(colourFlow.rewrite(s, 'O'), 'S'), s)

    def test_wrong_connections_are_refused(self):
        with self.assertRaises(ValueError):          # t and t~ tags swapped
            colourFlow.balance(event('S', tags={2: (503, 0), 4: (0, 503)}))
        bad = event('O', tags={4: (502, 0), 8: (502, 0), 6: (503, 0)})
        colourFlow.balance(bad)                      # balanced, but the b joined to the W's antiquark
        with self.assertRaises(ValueError):
            colourFlow.flowOf(bad)
        glu = event('O')
        glu[1] = glu[1].replace('        2 -1', '       21 -1', 1)
        with self.assertRaises(ValueError):          # a gluon initial state
            colourFlow.roles(glu)

    def test_pair_files(self):
        events = [event('O', lheid=(3, 0)), event('S', False, lheid=(3, 1)), event('O', False, lheid=(3, 2))]
        p = np.array([0.1, 0.9, 0.5])
        fo, fs = io.StringIO(), io.StringIO()
        res = colourFlow.writePair(text(events), fo.write, fs.write, p, 77)
        np.testing.assert_array_equal(res['flowIn'], [0, 1, 0])
        np.testing.assert_array_equal(res['lheEvent'], [0, 1, 2])
        np.testing.assert_array_equal(res['u'], [np.random.default_rng([77, 3, i]).random() for i in range(3)])
        self.assertEqual(fo.getvalue(), ''.join(text([event('O', lheid=(3, 0)), event('O', False, lheid=(3, 1)),
                                                        event('O', False, lheid=(3, 2))])))
        self.assertEqual(fs.getvalue(), ''.join(text([event('S', lheid=(3, 0)), event('S', False, lheid=(3, 1)),
                                                        event('S', False, lheid=(3, 2))])))
        with tempfile.TemporaryDirectory() as tmp:
            po, ps, pb = (os.path.join(tmp, x) for x in ('o.lhe', 's.lhe', 'b.lhe'))
            swapped = text([event('S', lheid=(3, 0)), event('S', False, lheid=(3, 2)), event('S', False, lheid=(3, 1))])
            for path, content in ((po, fo.getvalue()), (ps, fs.getvalue()), (pb, ''.join(swapped))):
                with open(path, 'w') as f:
                    f.write(content)
            self.assertEqual(colourFlow.comparePair(po, ps), 3)
            with self.assertRaises(ValueError):
                colourFlow.comparePair(po, pb)
        with self.assertRaises(ValueError):          # one probability too few
            colourFlow.writePair(text(events), io.StringIO().write, io.StringIO().write, p[:2], 77)

    def test_draw_probability_seed(self):
        u = [colourFlow.flowDraw(5, 2, i) for i in (7, 3, 7)]
        self.assertEqual(u[0], u[2])
        self.assertNotEqual(u[0], u[1])
        self.assertNotEqual(colourFlow.flowDraw(5, 2, 7), colourFlow.flowDraw(5, 7, 2))
        np.testing.assert_allclose(colourFlow.probability([1.0, 3.0], [4.0, 3.0]), [0.75, 0.0])
        self.assertEqual(colourFlow.pythiaSeed(0), 1)
        self.assertEqual(colourFlow.pythiaSeed(10 ** 7 - 1, 89), 900000000)
        self.assertEqual(colourFlow.pythiaSeed(5, 1), 10 ** 7 + 6)
        for bad in ((10 ** 7, 0), (0, 90), (-1, 0)):
            with self.assertRaises(ValueError):
                colourFlow.pythiaSeed(*bad)


class FlowWeight(unittest.TestCase):
    def amplitudes(self, n, seed=1):
        rng = np.random.default_rng(seed)
        c = lambda: rng.normal(size=n) + 1j * rng.normal(size=n)
        return c(), c() * rng.choice([0.0, 1.0, 10.0], size=n), c() * rng.choice([0.0, 0.1, 30.0], size=n)

    def test_generated_probability(self):
        # colour-summed |M|^2 = 9 x uncoloured for the photon and Z, 2 x for the gluon
        np.testing.assert_allclose(colourFlow.generatedProbability([9.0, 0.0, 9.0], [0.0, 0.0, 9.0], [2.0, 2.0, 0.0]),
                                   [0.5, 0.0, 1.0])

    def test_projection(self):
        A = np.array([1.0 + 2.0j, -0.5j])
        gluon = colourFlow.projectionSums(-A / 2, A / 6)     # T^a T^a = (flow O - flow S / N_c) / 2
        photon = colourFlow.projectionSums(0 * A, A)
        self.assertAlmostEqual(colourFlow.singletProjection(gluon), 0.0, places=15)
        self.assertAlmostEqual(colourFlow.singletProjection(photon), 1.0, places=15)
        self.assertAlmostEqual(gluon[2], 2 * np.sum(np.abs(A) ** 2), places=12)   # colour sums 2 and 9
        self.assertAlmostEqual(photon[2], 9 * np.sum(np.abs(A) ** 2), places=12)
        # gluon plus photon: no interference after the colour sum, singlet share 9|B|^2 / (9|B|^2 + 2|A|^2)
        B = np.array([0.3 - 1.0j, 2.0 + 0.1j])
        both = colourFlow.projectionSums(-A / 2, A / 6 + B)
        b, a = np.sum(np.abs(B) ** 2), np.sum(np.abs(A) ** 2)
        self.assertAlmostEqual(colourFlow.singletProjection(both), 9 * b / (9 * b + 2 * a), places=14)

    def test_contact_identities(self):
        # gluon G, photon B, singlet contact K (C_Qj11-like), octet contact L (C_Qj18-like, colour as the gluon)
        rng = np.random.default_rng(3)
        G, B, K, L = (rng.normal(size=16) + 1j * rng.normal(size=16) for _ in range(4))
        colourSum = lambda jO, jS: colourFlow.projectionSums(jO, jS)[2]  # noqa: E731
        singlet = colourFlow.projectionSums(-G / 2, G / 6 + B + K)
        self.assertAlmostEqual(colourFlow.singletProjection(singlet),
                               1 - colourSum(-G / 2, G / 6) / singlet[2], places=14)
        octet = colourFlow.projectionSums(-(G + L) / 2, (G + L) / 6 + B)
        self.assertAlmostEqual(colourFlow.singletProjection(octet), colourSum(0 * B, B) / octet[2], places=14)
        # the two JAMPs exchanged
        self.assertGreater(abs(singlet[1] / singlet[2] - (1 - colourSum(-G / 2, G / 6) / singlet[2])), 0.05)

    def test_weight_bound_and_mean(self):
        ag, az, ac = self.amplitudes(200000)
        b, a, g = np.abs(ag + az) ** 2, np.abs(ag) ** 2 + np.abs(az) ** 2, np.abs(ac) ** 2
        keep = (a > 0) & (g > 0)         # p = 0 or 1 leaves one of the two weights undefined (never drawn)
        pTrue = (9 * b / (9 * b + 2 * g))[keep]
        pGen = colourFlow.generatedProbability(9 * np.abs(ag) ** 2, 9 * np.abs(az) ** 2, 2 * g)[keep]
        w1, w0 = colourFlow.flowWeightOf(True, pTrue, pGen), colourFlow.flowWeightOf(False, pTrue, pGen)
        self.assertLessEqual(w1.max(), 9.0)
        np.testing.assert_allclose(pGen * w1 + (1 - pGen) * w0, 1.0, rtol=1e-12)
        # the bound is reached for equal photon and Z amplitudes and a dominant gluon
        A = np.array([1.0 + 0.0j])
        pT = 9 * 4 / (9 * 4 + 2 * 1e8)
        pG = colourFlow.generatedProbability(9 * np.abs(A) ** 2, 9 * np.abs(A) ** 2, 2 * 1e8)
        self.assertAlmostEqual(float(colourFlow.flowWeightOf(True, pT, pG)[0]), 9.0, places=5)
        self.assertEqual(float(colourFlow.flowWeightOf(False, 0.0, 0.0)), 1.0)      # gg events

    def test_side_reader(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = {3: dict(index=np.arange(4), flowSinglet=np.array([1, 0, 0, 0]),
                            pTrue=np.array([0.02, 0.02, 0.0, 0.5]), pGen=np.array([0.004, 0.004, 0.0, 0.1]),
                            pTrue_h=np.array([0.04, 0.04, 0.0, 0.5])),
                    7: dict(index=np.arange(2), flowSinglet=np.array([0, 1]), pTrue=np.array([0.01, 0.3]),
                            pGen=np.array([0.002, 0.1]), pTrue_h=np.array([0.01, 0.2]))}
            paths = []
            for c, d in rows.items():
                d['wFlow'] = colourFlow.flowWeightOf(d['flowSinglet'], d['pTrue'], d['pGen'])
                paths.append(os.path.join(tmp, 'vgX_%d_ids.npz' % c))
                np.savez(paths[-1], **d)
            neff = os.path.join(tmp, 'vgX_flow_neff.json')
            with open(neff, 'w') as f:
                json.dump({h: {'expected': v} for h, v in (('generation', 0.9), ('h', 0.6), ('other', 0.9),
                                                           ('low', 0.05), ('mid', 0.3))}, f)
            side = colourFlow.readSide(paths[::-1], neff=neff)
            ids = np.array([700001, 300000, 300003, 300002, 700000, 300001])
            np.testing.assert_allclose(colourFlow.flowWeight(side, ids), [3.0, 5.0, 0.5 / 0.9, 1.0, 0.99 / 0.998,
                                                                           0.98 / 0.996])
            np.testing.assert_allclose(colourFlow.flowWeight(side, ids, 'h'), [2.0, 10.0, 0.5 / 0.9, 1.0,
                                                                                0.99 / 0.998, 0.96 / 0.996])
            with self.assertRaises(KeyError):
                colourFlow.flowWeight(side, ids, 'other')
            for bad in ([300004], [500000], [800000]):
                with self.assertRaises(KeyError):
                    colourFlow.flowWeight(side, bad)
            side['pTrue_low'] = side['pTrue_mid'] = side['pTrue_h']
            with self.assertRaises(ValueError):          # N_eff/N below 0.1: unusable
                colourFlow.flowWeight(side, ids, 'low')
            with self.assertWarns(UserWarning):
                colourFlow.flowWeight(side, ids, 'low', allowUnusable=True)
            with self.assertWarns(UserWarning):
                colourFlow.flowWeight(side, ids, 'mid')
            with warnings.catch_warnings():
                warnings.simplefilter('error')
                colourFlow.flowWeight(side, ids, 'h')
            for bad in (np.nan, np.inf):                  # N_eff/N not finite: unknown
                side['neffOverN']['h'] = bad
                with self.assertRaises(KeyError):
                    colourFlow.flowWeight(side, ids, 'h')
            del side['neffOverN']
            with self.assertRaises(KeyError):            # no N_eff/N stored
                colourFlow.flowWeight(side, ids)

    def test_neff_table(self):
        # two gg events of weight 1, one qq event of weight 1 drawn singlet with p_true 0.5, p_gen 0.1 (factor 5)
        w, s, pg = np.ones(3), [0, 0, 1], np.array([0.0, 0.0, 0.1])
        rw = {'generation': np.ones(3), 'h': np.array([1.0, 1.0, 2.0])}
        pt = {'generation': np.array([0.0, 0.0, 0.5]), 'h': np.array([0.0, 0.0, 0.5])}
        t = colourFlow.neffTable([colourFlow.neffSums(w, rw, s, pg, pt)])
        self.assertAlmostEqual(t['generation']['off'], 1.0)
        self.assertAlmostEqual(t['generation']['on'], 7 ** 2 / (3 * 27))
        self.assertAlmostEqual(t['h']['on'], 12 ** 2 / (3 * 102))
        e2 = 0.25 / 0.1 + 0.25 / 0.9
        self.assertAlmostEqual(t['generation']['expected'], 9 / (3 * (2 + e2)))
        # two chunks combine to the value of the concatenated sample, not to the mean of the chunks' values
        split = [colourFlow.neffSums(w[a], {h: r[a] for h, r in rw.items()}, np.array(s)[a], pg[a],
                                     {h: p[a] for h, p in pt.items()}) for a in (slice(0, 2), slice(2, 3))]
        two = colourFlow.neffTable(split)
        for h in t:
            for k in ('off', 'on', 'expected'):
                self.assertAlmostEqual(two[h][k], t[h][k], places=14)

    def test_side_columns_and_writer(self):
        # colour-summed |M|^2: photon 9, Z 9, gluon 2 x 100 -> p_gen = 2/102; full = 18 + 200 + interference-free
        qq = np.array([True, True, False])
        cols = colourFlow.sideColumns(qq, [1, 0, 0], [218.0, 218.0, 5.0], [200.0, 200.0, 7.0], [9.0, 9.0, 1.0],
                                      [9.0, 9.0, 1.0])
        pt, pg = 18.0 / 218.0, 2.0 / 102.0
        np.testing.assert_allclose(cols['pTrue'], [pt, pt, 0.0])
        np.testing.assert_allclose(cols['pGen'], [pg, pg, 0.0])
        np.testing.assert_allclose(cols['wFlow'], [pt / pg, (1 - pt) / (1 - pg), 1.0])
        with self.assertRaises(ValueError):          # a gg event labelled singlet
            colourFlow.sideColumns(qq, [0, 0, 1], *([np.ones(3)] * 4))
        gg = event('O', lheid=(3, 2))
        gg[1] = gg[1].replace('        2 -1', '       21 -1', 1)
        gg[2] = gg[2].replace('       -2 -1', '       21 -1', 1)
        events = [event('S', lheid=(3, 0)), event('O', False, lheid=(3, 1)), gg]
        lines = text(events)
        lines[1:1] = ['<header>\n', '<initrwgt>\n', "<weightgroup name='x'>\n", "<weight id='sm'> sm </weight>\n",
                      '</weightgroup>\n', '</initrwgt>\n', '</header>\n']
        side = dict(index=np.arange(3), **cols)
        out = io.StringIO()
        self.assertEqual(colourFlow.addFlowWeight(lines, out.write, side), 3)
        res = out.getvalue()
        self.assertEqual(res.count("<weight id='flow_ew'>"), 1)
        self.assertLess(res.index("<weight id='flow_ew'>"), res.index('</initrwgt>'))
        got = [float(x.split()[2]) for x in res.splitlines() if x.startswith("<wgt id='flow_ew'>")]
        np.testing.assert_allclose(got, 15.968708 * cols['wFlow'], rtol=1e-7)
        flows = [x.split() for x in res.splitlines() if x.startswith('#colourflow')]
        self.assertEqual([int(f[1]) for f in flows], [1, 0, 0])
        np.testing.assert_allclose([float(f[2]) for f in flows], cols['pTrue'], rtol=1e-10)
        np.testing.assert_allclose([float(f[3]) for f in flows], cols['pGen'], rtol=1e-10)
        # removing the two added lines of every event and the group gives back the input
        back = [x for x in res.splitlines(True) if not x.startswith(("<wgt id='flow_ew'>", '#colourflow'))]
        k = back.index(colourFlow.FLOW_GROUP[0])
        self.assertEqual(back[k:k + 3], colourFlow.FLOW_GROUP)
        self.assertEqual(back[:k] + back[k + 3:], lines)
        for bad in (dict(side, index=np.array([1, 0, 2])),                 # joined to the wrong event
                    dict(side, flowSinglet=np.array([0, 0, 0])),           # flow label not the file's
                    dict(side, index=np.arange(2))):                       # one entry short
            with self.assertRaises(ValueError):
                colourFlow.addFlowWeight(lines, io.StringIO().write, bad)
        with self.assertRaises(ValueError):          # the weight added twice
            colourFlow.addFlowWeight(res.splitlines(True), io.StringIO().write, side)


if __name__ == '__main__':
    unittest.main()


class Overwrite(unittest.TestCase):
    def test_writer_modes_refuse_their_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            j = lambda n: os.path.join(tmp, n)  # noqa: E731
            for n in ('x.lhe.gz', 'y_ids.npz', 'q.npz', 'c.json'):
                with open(j(n), 'w') as f:
                    f.write(n)
            os.link(j('x.lhe.gz'), j('hard.lhe.gz'))
            os.link(j('q.npz'), j('hardq.npz'))
            calls = [['m2', j('x.lhe.gz'), tmp, j('q.npz'), j('q.npz')],
                     ['pair', j('x.lhe.gz'), j('hard.lhe.gz'), j('s.lhe.gz'), '--qcd', j('q.npz')],
                     ['pair', j('x.lhe.gz'), j('o.lhe.gz'), j('o.lhe.gz'), '--qcd', j('q.npz')],
                     ['pair', j('x.lhe.gz'), j('q.lhe.gz'), j('s.lhe.gz'), '--qcd', j('q_flow.npz')],
                     ['weight', j('x.lhe.gz'), j('y_ids.npz'), j('y.lhe.gz'), '--full', j('q.npz')],
                     ['weight', j('x.lhe.gz'), j('y_ids.npz'), os.path.join(tmp, '.', 'x.lhe.gz')],
                     ['hyp', j('x.lhe.gz'), tmp, j('q.npz'), j('hardq.npz')],
                     ['side', j('x.lhe.gz'), j('y_ids.npz'), j('y_ids.npz'), j('s.json')],
                     ['side', j('x.lhe.gz'), j('y_ids.npz'), j('z.npz'), j('s.json'), '--hyp', j('s.json')],
                     ['neff', j('c.json'), j('c.json')],
                     # np.savez appends .npz to the npz outputs of m2, hyp and side
                     ['side', j('x.lhe.gz'), j('y_ids.npz'), j('y_ids'), j('s.json')],
                     ['m2', j('x.lhe.gz'), tmp, j('q.npz'), j('q')],
                     ['hyp', j('x.lhe.gz'), tmp, j('q.npz'), j('q')]]
            argv = sys.argv
            try:
                for args in calls:
                    sys.argv = ['colourFlow.py'] + args
                    with self.assertRaises(SystemExit, msg=args) as cm:
                        colourFlow.main()
                    self.assertIn('output', str(cm.exception.code), args)
            finally:
                sys.argv = argv
            for n in ('x.lhe.gz', 'y_ids.npz', 'q.npz', 'c.json'):
                with open(j(n)) as f:
                    self.assertEqual(f.read(), n)
            colourFlow.refuseOverwrite([j('x.lhe.gz')], [j('new.lhe.gz'), j('new_ids.npz')])   # distinct paths pass
