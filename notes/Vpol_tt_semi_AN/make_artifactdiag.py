"""Diagnostics of the generation artifact of the MadGraph decay chain (appendix "Generator and simulation issues",
app:issues:madevent; journal Vpol_tt_semi_JOURNAL.md of 2026-12-09): the single W at the hard process, top frame, all
events, both W bosons, against LO with each event's top, W and b masses, for three diagnostic samples of 2026-12-09:
the decay chain without helicity recycling, the decay chain with a massless b (where the physical wrong-helicity
population is exactly zero), and four MadSpin-decayed samples without cuts. The analysis is that of make_states.py
(its sampleSums and singleResult, i.e. singleW.frameSums, pooled and derived), so the numbers compare directly with
the samples of tab:truth:single. The report also quotes, from result_states.json (make_states.py), the numbers of the
issue records that make_states computes but does not turn into macros: the Legendre l = 7 moment of the MadSpin W-
(top frame) and the W- parameters Re rho_+- and Re S in the top frame for m_tt < 400 GeV of the decay-chain and
vibegraph W pair states.

Known-answer check (journal of 2026-12-09, the entry "W pair: substance review, all null controls, generator
diagnostics"): rho_wrong (both W) -0.0021 +- 0.0007 without helicity recycling and -0.0024 +- 0.0007 with a massless
b; MadSpin samples ms0..3: rho_wrong -0.0006 +- 0.0006, rho_00 0.6995 +- 0.0012, 2<cos theta> 0.3017 +- 0.0009 (LO
+0.0004, 0.6975, 0.3019). Asserted in the report step (KNOWN) to one unit of the recorded last digit; the LO 2<cos theta>
is generated as 0.3018 (0.30178).

Two steps:
    python3 make_artifactdiag.py --compute   analysis: reads the records (about 1.4M events over xrootd; minutes)
    python3 make_artifactdiag.py             report: macros from the result (seconds)
Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:
<this directory>; fsspec-xrootd for the records on EOS); the report reads no records.
Inputs: analysis: records.readNpz of TTsemi_incl_nohr_lhe.npz, TTsemi_incl_mb0_lhe.npz, TTsemi_incl_ms{0..3}_lhe.npz
(VPOL_RECORDS, else the group EOS vpolrecords, records.EOS_DIRS); report: result_artifactdiag.json and, for the
comparison with the nominal decay chain, result_states.json (anResults.readResult).
Outputs: analysis: result_artifactdiag.json; report: numbers_artifactdiag.tex (macros \\ad<Sample><Quantity>).
Known answers of the result_states part (journal of 2026-12-10, "Pair-records production" entry, and of 2026-12-11,
"MadSpin at 6M"): decay chain W-, m_tt < 400 GeV, e2 = Re rho_+- -0.0041 +- 0.0015 (-2.7 sigma) and Re S
-0.0025 +- 0.0010 (-2.6 sigma); vibegraph -0.0001 +- 0.0032 and +0.0002 +- 0.0020 (asserted likewise; the error of
Re S is generated as 0.0009, 0.000949). The MadSpin l = 7 pull was -2.7
sigma in the journal with errors from the scatter of the 40 samples; here the per-event errors of tab:truth:single.
"""
import argparse
import os

import numpy as np

import anNumbers
import anResults
import make_states as ms

# tag -> (label, record files); one group per file (the scatter error needs three or more)
# macro: value recorded in the journal (2026-12-09 to 12-11); a value with ' \\pm ' is compared part by part
KNOWN = {'adNohrWrong': '-0.0021 \\pm 0.0007', 'adMbzeroWrong': '-0.0024 \\pm 0.0007',
         'adMSfourWrong': '-0.0006 \\pm 0.0006', 'adMSfourRho': '0.6995 \\pm 0.0012',
         'adMSfourTwoCos': '0.3017 \\pm 0.0009', 'adMSfourRhoLO': '0.6975', 'adMSfourTwoCosLO': '0.3019',
         'adMGBinEtwoMinusThr': '-0.0041 \\pm 0.0015', 'adMGBinReSMinusThr': '-0.0025 \\pm 0.0010',
         'adVGBinEtwoMinusThr': '-0.0001 \\pm 0.0032', 'adVGBinReSMinusThr': '+0.0002 \\pm 0.0020'}
SAMPLES = {
    'Nohr': ('MadGraph decay chain, no helicity recycling', ['TTsemi_incl_nohr_lhe.npz']),
    'Mbzero': ('MadGraph decay chain, massless $b$', ['TTsemi_incl_mb0_lhe.npz']),
    'MSfour': ('MadSpin, four samples without cuts', ['TTsemi_incl_ms%d_lhe.npz' % i for i in range(4)]),
}
COLUMNS = ms.COLUMNS
DERIVED = ((6, 'Rho'), (7, 'Wrong'), (8, 'TwoCos'))      # rows 'both ...' of singleW.derived
LEG_SEVEN_MINUS = 16 + 6 + 4        # top-frame v: 16 parameters, then l = 3..8 of the W+, then of the W-
BIN_THR = 'top|mtt<400'
BIN_PARAMS = (('Etwo', 1), ('ReS', 6))     # polar.THETA indices of Re rho_+- (e2) and Re S


def compute():
    """Result dict: 'single' (per tag of SAMPLES: make_states.singleResult), 'labels', 'meta'."""
    ms.rec.setColumns(COLUMNS)
    stride = ms.rec.quickStride()
    R = dict(single={}, labels={k: v[0] for k, v in SAMPLES.items()})
    samples = []
    for tag, (_, files) in SAMPLES.items():
        R['single'][tag] = ms.singleResult(*ms.sampleSums(files, None, stride))
        samples += [dict(name=f, **ms.inputMeta(f)) for f in files]
    R['meta'] = dict(script=os.path.basename(__file__), samples=samples, quickStride=stride)
    return R


def report(R, S):
    """Macros: per sample the events, rho_00, rho_wrong and 2<cos theta> of both W with per-event errors, their LO and
    pulls; the MadSpin samples against the nominal decay chain (result_states 'MG')."""
    N = {}
    for tag, s in R['single'].items():
        dv, T = s['top']['derived'], 'ad' + tag
        N[T + 'Events'] = '%d' % s['rows']
        for i, q in DERIVED:
            x, e = dv['value'][i], dv['err'][i]
            N[T + q] = ms.pm(x, e, q == 'Wrong')
            N[T + q + 'LO'] = ms.num(dv['lo'][i], 5 if q == 'Wrong' else 4, q == 'Wrong')
            N[T + q + 'Pull'] = ms.pull(x, dv['lo'][i], e)
    mg = S['single']['MG']['top']['derived']
    s = R['single']['MSfour']['top']['derived']
    for i, q in DERIVED:
        d = (s['value'][i] - s['lo'][i]) - (mg['value'][i] - mg['lo'][i])
        N['adMSfourVsChain' + q + 'Pull'] = '%.1f' % abs(d / np.hypot(s['err'][i], mg['err'][i]))
    t = S['single']['MS']['top']
    N['adMSLegSevenMinusPull'] = '%+.1f' % (t['v'][LEG_SEVEN_MINUS] / t['err'][LEG_SEVEN_MINUS])
    for tag in ('MG', 'VG'):
        w = S['ww'][tag]['frames'][BIN_THR]['minus']
        for q, i in BIN_PARAMS:
            N['ad%sBin%sMinusThr' % (tag, q)] = ms.pm(w['v'][i], w['err'][i], True)
            N['ad%sBin%sMinusThrPull' % (tag, q)] = ms.pull(w['v'][i], w['lo'][i], w['err'][i])
    for k, rec in KNOWN.items():          # one unit of the recorded last digit
        for g, r in zip(N[k].split(' \\pm '), rec.split(' \\pm ')):
            if abs(float(g) - float(r)) > 10 ** -len(r.split('.')[1]) * 1.0001:
                raise SystemExit('known-answer check failed: %s generated %s, recorded %s' % (k, N[k], rec))
    anNumbers.writeNumbers(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'numbers_artifactdiag.tex'), N,
                           __file__)
    for k in sorted(N):
        print(k, N[k])


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='read the diagnostic records, write result_artifactdiag')
    a = ap.parse_args()
    if a.compute:
        print('wrote ' + anResults.writeResult('artifactdiag', compute()))
        return
    R = anResults.readResult('artifactdiag')
    print('read %s: %s' % (anResults.location('result_artifactdiag.json'),
                           {k: v for k, v in R['meta'].items() if k != 'samples'}))
    report(R, anResults.readResult('states'))


if __name__ == '__main__':
    main()
