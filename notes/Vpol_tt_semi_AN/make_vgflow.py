"""Colour flows written by vibegraph in the four 4M tier-1 LHE samples (appendix "Generator and simulation issues",
app:issues:vibegraph; planning/shower_production/pilot_lhe.md, "4M production: results", parts (A), (B, D) and the
flow weight): the qqbar colour-singlet share written against the generator's configuration rule (p_gen) and against
the exact colour-singlet probability (p_true); the effective sample size N_eff/N of the generation point and of the 86
EFT hypotheses after the flow-correction weight; the gg flow-A share per cos theta* bin against MadGraph's
configuration rule evaluated with the 2 -> 6 standalone ('rule26').

Known-answer check (KNOWN, asserted in the report step to one unit of the recorded last digit): the numbers of
pilot_lhe.md of 2026-12-15 from the same files. The boosted generation point with the flow weight is recorded as 0.942
and generated as 0.943 (0.94263; the record truncated it). Not reproduced: pilot_lhe.md gives the resolved written
singlet share at -1.4 sigma from p_gen, the result at -1.55 (cause not known), so that number is not in KNOWN.

Two steps:
    python3 make_vgflow.py --compute   analysis: reads the kept flow summaries (JSON; seconds)
    python3 make_vgflow.py             report: macros from the result (seconds)
Environment: any python3 with numpy (mambaforge dev, the coffea container); PYTHONPATH with this directory.
Inputs: analysis: in INPUTS (vpolinputs/prod_lhe/read4m, MANIFEST.md): out/<tag>_flow_criterion.json (the flow
criterion of the flow pass, all events), flow/<tag>/<tag>F_flow_neff.json (N_eff/N per hypothesis, correction weight
off and on), flow26_<tag>.json (gg flow A per cos theta* bin, 'measured' and 'rule26'), tags TAGS; report:
result_vgflow.json (anResults.readResult).
Outputs: analysis: result_vgflow.json; report: numbers_vgflow.tex (macros \\vgf<Sample><Quantity>).
"""
import argparse
import hashlib
import json
import os

import numpy as np

import anNumbers
import anResults

INPUTS = os.environ.get('VPOL_VGFLOW', '/uscms_data/d3/srothman/vpolgen/vpolinputs/prod_lhe/read4m')
TAGS = {'Boosted': 'vgBoostedP', 'Resolved': 'vgResolvedP', 'Eone': 'vgE1P', 'Ethree': 'vgE3P'}
NEFF_LOW = 0.5          # N_eff/N below which an EFT hypothesis is listed as degraded (pilot_lhe.md)
# macro: value recorded in pilot_lhe.md (2026-12-15); a value with ' \pm ' is compared part by part
KNOWN = {'vgfBoostedWritten': '0.152 \\pm 0.005', 'vgfBoostedPgen': '0.154', 'vgfBoostedNeffMin': '0.105',
         'vgfBoostedNeffBelow': '14', 'vgfResolvedNeffMin': '0.485', 'vgfResolvedNeffBelow': '3',
         'vgfBoostedNeffGenOff': '0.948', 'vgfBoostedNeffGenOn': '0.942', 'vgfEoneNeffGenOff': '0.968',
         'vgfEoneNeffGenOn': '0.961', 'vgfResolvedGgPullMin': '-3.9', 'vgfResolvedGgPullMax': '+4.5',
         'vgfResolvedGgMoved': '0.16'}


def knownAnswer(N):
    """Each generated value of KNOWN within one unit of the recorded last digit."""
    for k, rec in KNOWN.items():
        for g, r in zip(N[k].split(' \\pm '), rec.split(' \\pm ')):
            unit = 10 ** -len(r.split('.')[1]) if '.' in r else 1
            if abs(float(g) - float(r)) > unit * 1.0001:
                raise SystemExit('known-answer check failed: %s generated %s, recorded %s' % (k, N[k], rec))


def files(tag):
    return dict(criterion='out/%s_flow_criterion.json' % tag, neff='flow/%s/%sF_flow_neff.json' % (tag, tag),
                gg='flow26_%s.json' % tag)


def meta(rel):
    p = os.path.join(INPUTS, rel)
    with open(p, 'rb') as f:
        return dict(path=p, size=os.path.getsize(p), sha256=hashlib.sha256(f.read()).hexdigest())


def compute():
    """Result: per sample 'criterion' (counts and shares), 'neff' (per hypothesis off/on), 'gg' (bins), and 'meta'."""
    R, samples = dict(samples={}), []
    for T, tag in TAGS.items():
        out = {}
        for k, rel in files(tag).items():
            with open(os.path.join(INPUTS, rel)) as f:
                out[k] = json.load(f)
            samples.append(dict(name=rel, **meta(rel)))
        out['criterion'].pop('tests', None)
        R['samples'][T] = out
    R['meta'] = dict(script=os.path.basename(__file__), samples=samples, quickStride=1)
    return R


def report(R):
    N = {}
    for T, s in R['samples'].items():
        c, P = s['criterion'], 'vgf' + T
        N[P + 'Qq'] = '{:,}'.format(c['qq']).replace(',', '\\,')
        N[P + 'Written'] = '%.3f \\pm %.3f' % (100 * c['share_written'], 100 * c['share_written_err'])
        N[P + 'Pgen'] = '%.3f' % (100 * c['share_p_gen'])
        N[P + 'Ptrue'] = '%.3f' % (100 * c['share_p_true'])
        N[P + 'TrueOverWritten'] = '%.1f' % (c['share_p_true'] / c['share_written'])
        N[P + 'GenPull'] = '%+.1f' % ((c['share_written'] - c['share_p_gen']) / c['share_written_err'])
        gen = s['neff']['generation']
        N[P + 'NeffGenOff'], N[P + 'NeffGenOn'] = '%.3f' % gen['off'], '%.3f' % gen['on']
        hyp = {k: v for k, v in s['neff'].items() if k != 'generation'}
        if hyp:
            name = min(hyp, key=lambda k: hyp[k]['off'])
            N[P + 'NeffMin'] = '%.3f' % hyp[name]['off']
            N[P + 'NeffMinName'] = '\\code{%s}' % name.replace('_', '\\_')
            N[P + 'NeffBelow'] = '%d' % sum(v['off'] < NEFF_LOW for v in hyp.values())
            N[P + 'NeffHyp'] = '%d' % len(hyp)
        b = s['gg']['bins']
        n = np.array([x['n'] for x in b], float)
        d = np.array([x['measured'] - x['rule26'] for x in b])
        z = d / np.array([x['measured_err'] for x in b])
        N[P + 'GgEvents'] = '{:,}'.format(int(n.sum())).replace(',', '\\,')
        N[P + 'GgMaxDiff'] = '%.4f' % np.abs(d).max()
        N[P + 'GgPullMin'], N[P + 'GgPullMax'] = '%+.1f' % z.min(), '%+.1f' % z.max()
        N[P + 'GgMoved'] = '%.2f' % (100 * (n * np.abs(d)).sum() / n.sum())
    N['vgfNeffLow'] = '%.1f' % NEFF_LOW
    knownAnswer(N)
    anNumbers.writeNumbers(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'numbers_vgflow.tex'), N,
                           __file__)
    for k in sorted(N):
        print(k, N[k])


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='read the kept flow summaries, write result_vgflow')
    a = ap.parse_args()
    if a.compute:
        print('wrote ' + anResults.writeResult('vgflow', compute()))
        return
    R = anResults.readResult('vgflow')
    print('read %s: %s' % (anResults.location('result_vgflow.json'),
                           {k: v for k, v in R['meta'].items() if k != 'samples'}))
    report(R)


if __name__ == '__main__':
    main()
