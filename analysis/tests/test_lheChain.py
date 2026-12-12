"""Known-answer tests of analysis/studies/vpol/lheChain.py (the LHE pass of the shower production) on a hand-made
vibegraph-like file: the pT(W_had) filter, the collapse of copy groups into weighted events (sum w, sum w x and every
weight ratio unchanged, <totfact> kept), the event ids, the counts for the normalisation, the rewritten <init> block
and the provenance, the refusal of a b-first top decay, the line-order count, and lheTruth's reading of the ids
(python -m unittest tests.test_lheChain from analysis/, dev env)."""
import gzip
import io
import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studies', 'vpol'))
import lheChain  # noqa: E402
import lheTruth  # noqa: E402

HEAD = ['<LesHouchesEvents version="3.0">\n', '<header>\n', '<!--\n', 'integration sigma 1.5e1 +- 3.0e-2 pb\n',
        '-->\n', '</header>\n', '<init>\n', '2212 2212 6.8e3 6.8e3 0 0 325300 325300 -3 2\n',
        '7.5e0 1.0e-2 1.5e1 1\n', '7.5e0 1.0e-2 1.5e1 2\n', '<generator name="vibegraph" version="0.4.0"></generator>\n',
        '</init>\n']
W = 1.5e1


def event(px, bFirst=False, copy=None, colours=None, quarks=False, process=1):
    """g g -> t t~ (u u~ with quarks), t -> W+ (-> c s~) b, t~ -> W- (-> e- ve~) b~, W-first as vibegraph writes it;
    the W+ has transverse momentum (px, 0). bFirst lists the top's b before its W (Herwig's bad order); colours
    (+z parton, -z parton, t, t~) as (colour, anticolour) pairs, zero by default."""
    rows = [(21, -1, 0, 0, 0, 0, 300), (21, -1, 0, 0, 0, 0, -300), (6, 2, 1, 2, px, 0, 50), (24, 2, 3, 3, px, 0, 30),
            (-6, 2, 1, 2, -px, 0, -40), (-24, 2, 5, 5, -px / 2, 0, -20), (4, 1, 4, 4, px / 2, 1, 10),
            (-3, 1, 4, 4, px / 2, -1, 20), (5, 1, 3, 3, 0, 0, 20), (11, 1, 6, 6, -px / 4, 0, -10),
            (-12, 1, 6, 6, -px / 4, 0, -10), (-5, 1, 5, 5, -px / 2, 0, -20)]
    if quarks:
        rows[0], rows[1] = (2,) + rows[0][1:], (-2,) + rows[1][1:]
    col = [(0, 0)] * len(rows)
    for i, c in zip((0, 1, 2, 4), colours or ()):
        col[i] = c
    if bFirst:
        # swap the lines of the top's W (4) and b (9): the W+ daughters now name line 9 as mother
        rows[3], rows[8] = rows[8], rows[3]
        rows = [r if r[2] != 4 else (r[0], r[1], 9, 9) + r[4:] for r in rows]
    lines = ['%d %d %+.7e 1.8e2 7.5e-3 1.1e-1\n' % (len(rows), process, W)]
    lines += ['%d %d %d %d %d %d %+.6e %+.6e %+.6e %.6e 0.0 0.0 9.0\n' % (r[:4] + c + (r[4], r[5], r[6], 1000.0))
              for r, c in zip(rows, col)]
    if copy:
        lines.append('#vibegraph copy %d of %d\n' % copy)
    lines += ['<mgrwt>\n', '<rscale>  2 0.18E+03</rscale>\n', '<totfact> 0.23711669E+04</totfact>\n',
              '</mgrwt>\n', '<rwgt>\n', "<wgt id='ctWRe_p1'> +1.2e+01 </wgt>\n",
              "<wgt id='1'> %+.7e </wgt>\n" % (1.1 * W + px / 1000), '</rwgt>\n']
    return ['<event>\n'] + lines + ['</event>\n']


def lheText(events):
    return HEAD + [line for e in events for line in e] + ['</LesHouchesEvents>\n']


# pT(W+) of the records: 250 (kept), 100 (dropped), a copy group of 3 at 300 (kept), a group of 2 at 150 (dropped),
# 181 (kept)
RECORDS = [event(250), event(100), event(300), event(300, copy=(2, 3)), event(300, copy=(3, 3)), event(150),
           event(150, copy=(2, 2)), event(181)]


def run(records, chunk=7, ptmin=180.0, provenance=None):
    out = io.StringIO()
    counts, ids = lheChain.process(lheText(records), out.write, chunk, ptmin, provenance)
    return counts, ids, out.getvalue()


class LheChain(unittest.TestCase):
    def test_filter_ids_and_counts(self):
        counts, ids, text = run(RECORDS)
        np.testing.assert_array_equal(ids['index'], [0, 1, 2])
        np.testing.assert_array_equal(ids['group'], [0, 1, 2])
        np.testing.assert_array_equal(ids['copy'], [1, 1, 1])
        np.testing.assert_array_equal(ids['ncopies'], [1, 3, 1])
        np.testing.assert_array_equal(ids['genIndex'], [0, 2, 7])
        self.assertEqual((counts['records_in'], counts['groups_in'], counts['records_out'], counts['events_out']),
                         (8, 5, 5, 3))
        self.assertAlmostEqual(counts['sigma_pb'], W * 5 / 8)
        self.assertAlmostEqual(counts['sum_w'], 5 * W)
        self.assertAlmostEqual(counts['neff'], 25 / 11)
        self.assertAlmostEqual(counts['neff_over_n'], 25 / 33)
        with tempfile.TemporaryDirectory() as tmp:
            fn = os.path.join(tmp, 'x.lhe.gz')
            with gzip.open(fn, 'wt') as f:
                f.write(text)
            num, lheid = lheChain.readIds(fn)
            np.testing.assert_array_equal(num, 7 * lheChain.ID_STRIDE + np.arange(3))
            np.testing.assert_array_equal(lheid, [[7, 0, 0, 1, 1], [7, 1, 1, 1, 3], [7, 2, 2, 1, 1]])
            # lheTruth keeps reading the particles past the inserted lines and returns the ids
            d = lheTruth.read([fn])
            np.testing.assert_allclose(np.hypot(d['Wh_px'], d['Wh_py']), [250, 300, 181], rtol=1e-6)
            np.testing.assert_allclose(d['weight'], [W, 3 * W, W], rtol=1e-9)
            np.testing.assert_array_equal(d['lheEvent'], ids['index'])
            np.testing.assert_array_equal(d['lheGroup'], ids['group'])
            np.testing.assert_array_equal(d['lheChunk'], 7)
            np.testing.assert_allclose(d['rw_ctWRe_p1'], 12 / W, rtol=1e-6)
        # the id lines sit directly after the particle lines
        lines = text.splitlines()
        k = lines.index('<event>') + 1
        self.assertEqual(lines[k + 13], '<event num> 700000 </event num>')
        self.assertEqual(lines[k + 14], '#lheid 7 0 0 1 1')

    def test_no_cut_keeps_all(self):
        counts, ids, _ = run(RECORDS, ptmin=None)
        self.assertEqual((counts['records_out'], counts['events_out']), (8, 5))
        np.testing.assert_array_equal(ids['ncopies'], [1, 1, 3, 2, 1])
        np.testing.assert_array_equal(ids['genIndex'], [0, 1, 2, 5, 7])

    def test_collapse_keeps_weighted_sums_and_ratios(self):
        def weights(text):
            """Per event: XWGTUP, pT of the W+, the <wgt> values, <totfact>, read back from the text."""
            out = []
            for blk in text.split('<event>')[1:]:
                lines = blk.strip().splitlines()
                w = float(lines[0].split()[2])
                px = float(lines[4].split()[6])
                wg = [float(x.split('>')[1].split('<')[0]) for x in lines if x.startswith('<wgt')]
                tf = [float(x.split('>')[1].split('<')[0]) for x in lines if x.startswith('<totfact>')]
                out.append((w, px, wg, tf))
            return out
        records = RECORDS + [event(200), event(200, copy=(2, 4)), event(200, copy=(3, 4)), event(200, copy=(4, 4))]
        before = weights(''.join(line for r in records for line in r))
        _, _, text = run(records, ptmin=None)
        after = weights(text)
        self.assertEqual(len(after), 6)
        for k in (0, 1):
            x = (lambda e: 1.0) if k == 0 else (lambda e: e[1])
            self.assertAlmostEqual(sum(e[0] * x(e) for e in after) / sum(e[0] * x(e) for e in before), 1, places=12)
        ratio = lambda e: np.array(e[2]) / e[0]
        first = [before[i] for i in (0, 1, 2, 5, 7, 8)]
        for b, a in zip(first, after):
            np.testing.assert_allclose(ratio(a), ratio(b), rtol=1e-10)
            # <totfact> is the product of the parton densities: not a weight, not scaled
            self.assertEqual(a[3], b[3])
        # id lines of an earlier pass in the input are replaced, not duplicated
        stamped = [r[:14] + ['<event num> %d </event num>\n' % (99 + i), '#lheid 0 %d 0 1 1\n' % i] + r[14:]
                   for i, r in enumerate(records)]
        self.assertEqual(run(stamped, ptmin=None)[2], text)
        # its own (weighted) output is refused as input
        with self.assertRaises(ValueError):
            lheChain.process(text.splitlines(True), io.StringIO().write, 7, None)

    def test_init_block_and_provenance(self):
        # process 2: a group of 2 at 250 (kept) and one record at 120 (dropped); process 1 as RECORDS
        records = RECORDS + [event(250, process=2), event(250, copy=(2, 2), process=2), event(120, process=2)]
        counts, _, text = run(records, provenance={'grid_sha256': 'abc', 'vibegraph': 'vibegraph 762c7ed'})
        lines = text.splitlines()
        k = lines.index('<init>')
        self.assertEqual(lines[k + 1].split()[8:], ['-4', '2'])
        nIn, gIn, rel = 11, 7, 3.0e-2 / 1.5e1
        for line, sw, sw2, mx in ((lines[k + 2], 5 * W, 11 * W * W, 3 * W), (lines[k + 3], 2 * W, 4 * W * W, 2 * W)):
            x, err, xmax, proc = line.split()
            np.testing.assert_allclose(float(x), sw / nIn, rtol=1e-9)
            np.testing.assert_allclose(float(err), np.hypot(np.sqrt(sw2 - sw * sw / gIn) / nIn, rel * sw / nIn),
                                       rtol=1e-9)
            np.testing.assert_allclose(float(xmax), mx, rtol=1e-9)
        self.assertEqual(lines[k + 4], '<generator name="vibegraph" version="0.4.0"></generator>')
        self.assertAlmostEqual(sum(float(lines[k + j].split()[0]) for j in (2, 3)), counts['sigma_pb'])
        self.assertEqual((counts['sigma_int_pb'], counts['sigma_int_err_pb']), (15.0, 0.03))
        self.assertEqual(counts['provenance']['vibegraph'], 'vibegraph 762c7ed')
        h = lines.index('</header>')
        self.assertEqual(lines[h - 4:h], ['lheChain provenance', 'grid_sha256 abc', 'vibegraph vibegraph 762c7ed',
                                          '-->'])

    def test_b_first_is_refused_and_counted(self):
        with self.assertRaises(ValueError):
            run(RECORDS[:2] + [event(250, bFirst=True)])
        with tempfile.TemporaryDirectory() as tmp:
            fn = os.path.join(tmp, 'b.lhe')
            open(fn, 'w').writelines(lheText([event(250), event(250, bFirst=True), event(200)]))
            self.assertEqual(lheChain.lineOrder(fn), {'W first': 5, 'b first': 1})

    def test_broken_copy_groups_are_refused(self):
        with self.assertRaises(ValueError):          # copy 3 directly after the group's first record
            run([event(250), event(250, copy=(3, 3))])
        with self.assertRaises(ValueError):          # a copy that differs from its group's first record
            run([event(250), event(251, copy=(2, 2))])
        with self.assertRaises(ValueError):          # group size and flag disagree
            run([event(250), event(250, copy=(2, 3))])

    def test_colour_flow_flags(self):
        flows = [((501, 502), (502, 503), (501, 0), (0, 503)),     # gg, top colour from the +z gluon
                 ((501, 502), (503, 501), (503, 0), (0, 502)),     # gg, top colour from the -z gluon
                 ((501, 0), (0, 501), (502, 0), (0, 502)),         # u u~, singlet (top colour = t~ anticolour)
                 ((501, 0), (0, 502), (501, 0), (0, 502))]         # u u~, top colour from the +z quark
        events = [event(250, colours=c, quarks=i > 1) for i, c in enumerate(flows)]
        with tempfile.TemporaryDirectory() as tmp:
            fn = os.path.join(tmp, 'c.lhe.gz')
            with gzip.open(fn, 'wt') as f:
                f.writelines(lheText(events))
            d = lheTruth.read([fn])
        np.testing.assert_array_equal(d['flowA'], [1, 0, 0, 1])
        np.testing.assert_array_equal(d['singlet'], [0, 0, 1, 0])
        np.testing.assert_array_equal(d['in1_id'], [21, 21, 2, 2])

    def test_event_id(self):
        self.assertEqual(lheChain.eventId(21473, 99999), 2147399999)
        self.assertLess(lheChain.eventId(21473, 99999), 2 ** 31)
        with self.assertRaises(ValueError):
            lheChain.eventId(0, lheChain.ID_STRIDE)


if __name__ == '__main__':
    unittest.main()
