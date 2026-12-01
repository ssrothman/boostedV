"""Tests of cmsplot (python3 -m unittest discover -s .claude/skills/cms-plotting/tests from the repository root)."""
import os
import sys
import tempfile
import unittest

import hist
import matplotlib
import numpy as np

matplotlib.use('Agg')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import cmsplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

EDGES = [0.0, 1.0, 3.0, 4.0]


def wh(values, variances, edges=EDGES):
    return cmsplot.weighted(np.asarray(values, float), np.asarray(variances, float), hist.axis.Variable(edges))


def toys(lam, w, n, rng):
    """n replicas of a histogram whose bin i holds Poisson(lam_i) entries of weight w_i."""
    return rng.poisson(lam, size=(n, len(lam))) * w


class Transform(unittest.TestCase):
    def test_area_variance_matches_toys(self):
        rng = np.random.default_rng(1)
        lam, w = np.array([100.0, 40.0, 10.0]), np.array([1.0, 2.5, 4.0])
        h = wh(lam * w, lam * w ** 2)
        t = toys(lam, w, 40000, rng)
        frac = t / t.sum(axis=1, keepdims=True)
        got = np.sqrt(cmsplot.transform(h, area=True).variances())
        np.testing.assert_allclose(got, frac.std(axis=0), rtol=0.03)
        naive = np.sqrt(lam * w ** 2) / (lam * w).sum()            # ignores the total's fluctuation
        self.assertFalse(np.allclose(naive, frac.std(axis=0), rtol=0.03))

    def test_width_and_area_compose(self):
        h = wh([2.0, 4.0, 2.0], [2.0, 4.0, 2.0])
        t = cmsplot.transform(h, area=True, width='linear')
        np.testing.assert_allclose(t.values(), [0.25, 0.25, 0.25])
        np.testing.assert_allclose(np.sum(t.values() * np.diff(EDGES)), 1.0)
        a = cmsplot.transform(h, area=True)
        np.testing.assert_allclose(t.variances(), a.variances() / np.diff(EDGES) ** 2)
        lg = cmsplot.transform(wh([1.0, 1.0], [1.0, 1.0], [1.0, 10.0, 100.0]), area=True, width='log')
        np.testing.assert_allclose(lg.values(), [0.5 / np.log(10)] * 2)

    def test_common_total(self):
        """A stack component divided by the stack total: toys of two independent components."""
        rng = np.random.default_rng(2)
        la, lb = np.array([50.0, 20.0, 5.0]), np.array([30.0, 60.0, 10.0])
        a, b = toys(la, 1.0, 40000, rng), toys(lb, 2.0, 40000, rng)
        S = a.sum(axis=1, keepdims=True) + b.sum(axis=1, keepdims=True)
        ha, hb = wh(la, la), wh(2 * lb, 4 * lb)
        tot = ((ha + hb).values().sum(), (ha + hb).variances().sum())
        got = np.sqrt(cmsplot.transform(ha, area=True, total=tot).variances())
        np.testing.assert_allclose(got, (a / S).std(axis=0), rtol=0.03)

    def test_rejects_unknown_variances(self):
        h = hist.Hist.new.Reg(2, 0, 2).Double()
        h.fill([0.5, 1.5], weight=[2.0, 3.0])
        with self.assertRaises(ValueError):
            cmsplot.transform(h)


class Ratio(unittest.TestCase):
    def test_uncorrelated_and_split(self):
        n, d = wh([4.0, 9.0, 1.0], [4.0, 9.0, 1.0]), wh([2.0, 3.0, 0.0], [1.0, 4.0, 0.0])
        r, e = cmsplot.ratio(n, d)
        np.testing.assert_allclose(r[:2], [2.0, 3.0])
        np.testing.assert_allclose(e[:2], [np.sqrt(4 / 4 + 1 * 16 / 16), np.sqrt(9 / 9 + 4 * 81 / 81)])
        self.assertTrue(np.isnan(r[2]))
        _, es = cmsplot.ratio(n, d, 'split')
        np.testing.assert_allclose(es[:2], [1.0, 1.0])

    def test_subset_matches_toys(self):
        rng = np.random.default_rng(3)
        la, lb = np.array([30.0, 80.0, 5.0]), np.array([70.0, 20.0, 50.0])
        a, b = toys(la, 1.5, 40000, rng), toys(lb, 1.0, 40000, rng)
        A, D = wh(1.5 * la, 2.25 * la), wh(1.5 * la + lb, 2.25 * la + lb)
        r, e = cmsplot.ratio(A, D, 'subset')
        np.testing.assert_allclose(e, (a / (a + b)).std(axis=0), rtol=0.03)
        _, eu = cmsplot.ratio(A, D)                                  # treating them as independent is wrong
        self.assertFalse(np.allclose(eu, (a / (a + b)).std(axis=0), rtol=0.03))


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.reg = cmsplot.Registry()
        self.samples = {s: wh([w, w, w], [w, w, w]) for s, w in (
            ('DYto2L-4Jets_MLL-50_PTLL-200to400_MLM', 50.0), ('DYto2L-4Jets_MLL-50_PTLL-600_MLM', 5.0),
            ('TTto2L2Nu_powheg', 3.0), ('ZH_Hto2B_Zto2L_powheg', 1.0), ('ggZH_Hto2C_Zto2L_powheg', 0.5),
            ('WWto2L2Nu_powheg', 0.7), ('ZZto4L_powheg', 0.2))}

    def test_default_order_and_sums(self):
        procs = self.reg.group(self.samples)
        self.assertEqual([p.name for p in procs], ['ZZ4L', 'ZH', 'WW', 'TT', 'DY'])
        np.testing.assert_allclose(procs[-1].hist.values(), [55.0] * 3)
        np.testing.assert_allclose(procs[1].hist.values(), [1.5] * 3)
        self.assertEqual([p.signal for p in procs], [False, True, False, False, False])

    def test_other_at_bottom_and_colours_follow_the_process(self):
        procs = self.reg.group(self.samples, 'higgsSplit')
        self.assertEqual([p.name for p in procs], ['Other', 'ZHcc', 'ZHbb', 'TT', 'DY'])
        np.testing.assert_allclose(procs[0].hist.values(), [0.9] * 3)
        self.assertEqual(procs[0].color, cmsplot.OTHER_COLOR)
        sub = self.reg.group({k: v for k, v in self.samples.items() if not k.startswith('TT')})
        full = {p.name: p.color for p in self.reg.group(self.samples)}
        self.assertTrue(all(full[p.name] == p.color for p in sub))

    def test_tagged_keys(self):
        one = lambda w: wh([w] * 3, [w] * 3)
        hs = {('ZZto2L2Q_x', 'bosonJet'): one(1.0), ('ZZto2L2Q_x', 'otherJet'): one(2.0),
              ('DYto2L_x', 'bosonJet'): one(5.0), ('DYto2L_x', 'otherJet'): one(7.0)}
        procs = self.reg.group(hs, 'e2cFine')
        self.assertEqual([p.name for p in procs], ['ZZBosonJet', 'SignalOtherJet', 'DY'])
        np.testing.assert_allclose([p.hist.values()[0] for p in procs], [1.0, 2.0, 12.0])   # untagged DY takes both
        self.assertEqual([p.name for p in self.reg.group(hs, 'e2cGroup')], ['Other', 'SignalBosonJet', 'DY'])
        with self.assertRaises(ValueError):                    # a tagged process never matches an untagged key
            self.reg.group({'ZZto2L2Q_x': one(1.0)}, 'e2cFine')

    def test_unmatched_sample_is_an_error(self):
        with self.assertRaises(ValueError):
            self.reg.group(dict(self.samples, WWto4Q_powheg=wh([1, 1, 1], [1, 1, 1])))

    def _yaml(self, text):
        f = tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False)
        f.write(text)
        f.close()
        self.addCleanup(os.remove, f.name)
        return f.name

    def test_load_checks(self):
        procs = ''.join("  P%d: {label: p, color: '#%06x', samples: [P%d]}\n" % (k, k + 1, k) for k in range(11))
        head = 'processes:\n' + procs + "  S: {label: s, signal: true, color: '#abcdef', samples: [S_]}\ngroupings:\n"
        cmsplot.Registry(self._yaml(head + '  g: {order: [P0, P1]}\n'))
        for bad in ('  g: {order: [%s]}\n' % ', '.join('P%d' % k for k in range(11)),     # 11 colours
                    '  g: {order: [P0, P1], colors: {P1: "#000001"}}\n',                   # duplicate colour
                    '  g: {order: [P0], other: [S]}\n',                                    # signal in Other
                    '  g: {order: [P0, Q]}\n',                                             # unknown process
                    '  g: {order: [P0], colors: {P0: "#BBBBBB"}}\n'):                      # Other's gray
            with self.assertRaises(ValueError, msg=bad):
                cmsplot.Registry(self._yaml(head + bad))
        reg = cmsplot.Registry(self._yaml(head + '  g: {order: [P1, P10]}\n'))
        with self.assertRaises(ValueError):                                                # P1 is a prefix of P10_x
            reg.group({'P10_x': wh([1, 1, 1], [1, 1, 1])}, 'g')


class Drawing(unittest.TestCase):
    def tearDown(self):
        plt.close('all')

    def test_stack_bottom_first_and_band(self):
        reg = cmsplot.Registry()
        procs = reg.group({'TTto2L2Nu_x': wh([1.0, 2.0, 3.0], [1.0, 2.0, 3.0]),
                           'DYto2L_x': wh([10.0, 20.0, 30.0], [5.0, 8.0, 9.0])})
        fig, ax, _ = cmsplot.figure(ratio=False)
        t = cmsplot.stack(ax, procs, area=True)
        steps = [p.get_data() for p in ax.patches if isinstance(p, matplotlib.patches.StepPatch)]
        bottom, = [s for s in steps if not np.any(s.baseline)]
        top, = [s for s in steps if np.any(s.baseline)]
        np.testing.assert_allclose(bottom.values, np.array([1.0, 2.0, 3.0]) / 66)    # TT (smaller) at the bottom
        np.testing.assert_allclose(top.values, np.array([11.0, 22.0, 33.0]) / 66)
        np.testing.assert_allclose(t.variances(), cmsplot.transform(procs[0].hist + procs[1].hist, True).variances())
        poly = ax.collections[-1].get_paths()[0].vertices
        half = np.sqrt(t.variances()[0])
        ys = sorted({round(y, 12) for x, y in poly if x == 0})
        np.testing.assert_allclose(ys, [t.values()[0] - half, t.values()[0] + half])

    def test_signal_over_background(self):
        reg = cmsplot.Registry()
        procs = reg.group({'DYto2L_x': wh([10.0, 20.0, 30.0], [10.0, 20.0, 30.0]),
                           'TTto2L2Nu_x': wh([10.0, 20.0, 30.0], [10.0, 20.0, 30.0]),
                           'ZZto2L2Q_x': wh([2.0, 4.0, 6.0], [2.0, 4.0, 6.0])})
        fig, ax, rax = cmsplot.figure()
        (r, e), = cmsplot.signalOverBackground(rax, procs)
        np.testing.assert_allclose(r, [0.1, 0.1, 0.1])
        np.testing.assert_allclose(e[0], np.sqrt(2 / 400 + 20 * 4 / 20 ** 4))

    def test_label(self):
        fig, ax, _ = cmsplot.figure(ratio=False)
        cmsplot.label(ax, lumi=300)
        text = ' '.join(t.get_text() for t in ax.texts)
        for s in ('CMS', 'Simulation', 'Work in progress', '300', '13.6 TeV'):
            self.assertIn(s, text)
        fig2, ax2, _ = cmsplot.figure(ratio=False)
        cmsplot.label(ax2, data=True, lumi=62.3, text='Preliminary')
        self.assertNotIn('Simulation', ' '.join(t.get_text() for t in ax2.texts))

    def test_label_moves_inside_when_it_collides_and_legend_clears_label_and_data(self):
        fig, ax, _ = cmsplot.figure(ratio=False)
        cmsplot.style()
        for k in range(3):
            ax.plot([0, 1], [k + 1, k + 2], label='a long legend entry number %d' % k)
        t = cmsplot.label(ax, lumi=300.0)
        r = fig.canvas.get_renderer()
        toAxes = ax.transAxes.inverted()
        y0 = lambda a: toAxes.transform(a.get_window_extent(r))[0, 1]
        self.assertLess(y0(t[1]), 1)                                              # moved inside the frame
        self.assertGreaterEqual(y0(t[2]), 1)                                      # lumi stays above
        leg = cmsplot.legend(ax)
        self.assertFalse(any(leg.get_window_extent(r).overlaps(x.get_window_extent(r)) for x in t[:2]))
        top = toAxes.transform(ax.transData.transform([(0, 4)]))[0, 1]           # highest data point
        self.assertLess(top, min(y0(leg), y0(t[1])))
        fig3, ax3, _ = cmsplot.figure(ratio=False)
        ax3.errorbar([0, 1], [1.0, 1.0], yerr=[0.1, 50.0], label='x')
        ax3.set_ylim(0, 3)
        cmsplot.label(ax3)
        leg3 = cmsplot.legend(ax3, top=1.1)
        r3 = fig3.canvas.get_renderer()
        self.assertLess(ax3.get_ylim()[1], 10)                                   # the long error bar is ignored
        self.assertLess(ax3.transAxes.inverted().transform(ax3.transData.transform([(0, 1.1)]))[0, 1],
                        ax3.transAxes.inverted().transform(leg3.get_window_extent(r3))[0, 1])
        fig2, ax2, _ = cmsplot.figure(ratio=False)
        t2 = cmsplot.label(ax2, lumi=None)
        self.assertGreaterEqual(ax2.transAxes.inverted().transform(t2[1].get_window_extent(r))[0, 1], 1)   # above

    def test_figure_label_spans_the_top_row(self):
        cmsplot.style()
        fig, axs = plt.subplots(2, 3, figsize=(30, 20))
        t = cmsplot.figureLabel(fig, list(axs[0]), lumi=300)
        r = fig.canvas.get_renderer()
        toFig = fig.transFigure.inverted()
        box = lambda a: toFig.transform(a.get_window_extent(r))
        left, right = axs[0][0].get_position(), axs[0][-1].get_position()
        self.assertAlmostEqual(box(t[0])[0, 0], left.x0, delta=0.01)             # 'CMS' over the left edge
        self.assertAlmostEqual(box(t[2])[1, 0], right.x1, delta=0.01)            # lumi over the right edge
        self.assertTrue(all(box(x)[0, 1] >= left.y1 - 1e-3 for x in t if x is not None))   # above the grid


if __name__ == '__main__':
    unittest.main()
