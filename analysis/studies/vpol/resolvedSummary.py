"""Summary of the resolved read (WP3 A and C3): the --out files of resolvedRead.py runs of one nominal with one
variation (or weight, or plant) each, merged; their replicas share the counts (seed and nIds), so shifts can be
subtracted across runs.

Environment: mambaforge dev (no record is read). Usage:
    python3 resolvedSummary.py <run.json ...> --control t1rP1 --reference t1rP1 --name wp3_resolved
Output: result_<name>.json through anResults.writeResult (VPOL_RESULTS, default the working directory): per bin, set
and free parameter the sigma per 100 fb^-1 (data and template terms), every variation's shift against the nominal
and against --reference (the difference of the two shifts, its error from the replica differences), for every
variation and weight also the shift minus the truth set's shift (the estimator part; the truth set's shift is the
selection's), with its error from the replica differences; the pull
statistics of --control (pairBenchmark.pullControl) and of every plant (plantControl); with --differences A:B ...
(keys of resolvedRead.ALL_SETS), per bin and variation the shift of set A minus that of set B with its error from
the replica differences; the runs' inputs.
"""
import argparse
import json
import os
import sys

import numpy as np

import pairBenchmark as pb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'notes', 'Vpol_tt_semi_AN', 'scripts'))
TRUTH = 'truth set: hard-process harmonics'


def merge(files):
    res, inputs = None, []
    for fn in files:
        with open(fn) as f:
            r = json.load(f)
        inputs.append(dict(r['_inputs'], file=fn))
        if res is None:
            res = r
            continue
        res['_events'].update(r.get('_events', {}))
        for b, x in r.get('_bins', {}).items():
            res['_bins'][b].setdefault('matchedOf', {}).update(x.get('matchedOf', {}))
        for lab, x in r.items():
            if lab.startswith('_'):
                continue
            if lab not in res:
                res[lab] = x
                continue
            for key in ('shift', 'shiftSigma', 'replicas'):
                res[lab][key].update(x[key])
    return res, inputs


def rows(res, reference):
    out = {}
    for lab, r in res.items():
        if lab.startswith('_'):
            continue
        reps = {v: np.array(x) for v, x in r['replicas'].items()}
        e = {'bin': r['bin'], 'set': r['set'], 'truth': r.get('truth', False), 'free': r['free'],
             'sigma': r.get('sigma'), 'sigmaTemplate': r.get('sigmaTemplate'), 'shift': r['shift'],
             'shiftSigma': r['shiftSigma'], 'vsReference': {}, 'minusTruthSet': {}}
        truth = res.get('%s | %s' % (r['bin'], TRUTH))
        for v in r['shift']:
            if reference in reps and v != reference and '@' not in v and not v.startswith('w:'):
                d = reps[v] - reps[reference]
                e['vsReference'][v] = {f: [r['shift'][v][f] - r['shift'][reference][f], float(np.std(d[:, i], ddof=1))]
                                       for i, f in enumerate(r['free'])}
            if '@' not in v and truth is not None and not e['truth']:
                d = reps[v] - np.array(truth['replicas'][v])[:, :len(r['free'])]
                e['minusTruthSet'][v] = {f: [r['shift'][v][f] - truth['shift'][v][f], float(np.std(d[:, i], ddof=1))]
                                         for i, f in enumerate(r['free'])}
        out[lab] = e
    return out


def differences(res, pairs):
    from resolvedRead import ALL_SETS
    out = {}
    for pair in pairs:
        A, B = (ALL_SETS[x][0] for x in pair.split(':'))
        for lab, r in res.items():
            if lab.startswith('_') or r['set'] != A:
                continue
            rb = res['%s | %s' % (r['bin'], B)]
            e = out['%s | %s' % (r['bin'], pair)] = {}
            for v in r['shift']:
                d = np.array(r['replicas'][v]) - np.array(rb['replicas'][v])
                e[v] = {f: [r['shift'][v][f] - rb['shift'][v][f], float(np.std(d[:, i], ddof=1))]
                        for i, f in enumerate(r['free'])}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--control', default='t1rP1')
    ap.add_argument('--reference', default='t1rP1')
    ap.add_argument('--name', required=True)
    ap.add_argument('--differences', nargs='+', default=[], metavar='A:B')
    a = ap.parse_args()
    res, inputs = merge(a.files)
    est = {k: r for k, r in res.items() if not k.startswith('_') and not r.get('truth')}
    R = {'meta': {'script': os.path.basename(__file__), 'samples': sorted({i['nominal'] for i in inputs} |
                                                                          {v for i in inputs for v in
                                                                           i['variations'] + i['controls']}),
                  'quickStride': inputs[0]['quickStride'], 'runs': inputs},
         'bins': res['_bins'], 'events': res['_events'], 'rows': rows(res, a.reference)}
    variations = sorted({v for r in est.values() for v in r['shift']})
    if any(a.control in r['shift'] for r in est.values()):
        R['control'] = pb.pullControl(est, a.control)
    R['plants'] = {}
    for v in variations:
        if '@' in v:
            base, spec = v.split('@')
            par, delta, mode = spec.split(':')
            R['plants'][v] = pb.plantControl(est, v, base, par, float(delta))
    R['differences'] = differences(res, a.differences)
    import anResults
    print(anResults.writeResult(a.name, R))


if __name__ == '__main__':
    main()
