"""Report of the production-LHE pilots (planning/Vpol_shower_production_plan.md 5.1 and 5.5) from the per-chunk outputs
of `gen/submit_vg.py --production` (<tag>_<C>_lhe.npz of lheTruth.py, <tag>_<C>_lhe.json of lheChain.py, <tag>_<C>.log).

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Usage:
    python3 lhePilotReport.py summary <dir> <tag> [--ptmin GEV]
        counts and normalisation (sigma, N_eff/N, repeated records), cost per chunk (CPU model, CPU s per written
        and per generated event, peak memory, bytes per event), the generation-cut guard (htj >= pT(W_had)), the W
        quarks (lowest pT, smallest Delta R, shares below 20 GeV and 0.4), the colour flow, the top line shape (IQR
        of the hadronic and leptonic top mass), rho_00 in the top frame at the SM and, with the ctWRe hypotheses,
        its slope and value at ctWRe = 1
    python3 lhePilotReport.py compare <dir> <tag> <nominal dir> <nominal tag> --hyp ID [--width-factor F]
        a dedicated EFT sample against the nominal reweighted to hypothesis ID: the rate (sigma of the sample
        against the nominal's sigma x mean weight x F), the colour flow per bin, the qq singlet share, the line
        shape, rho_00, and the shape chi2 of m_tt, pT(t_had) and cos theta* (the sample's 'sm' weight is not used)
Every check uses the event weights of the collapsed files (a copy group of M records is one event of weight M);
N_eff/N = (sum w)^2 / sum w^2 / N. Prints JSON.
"""
import argparse
import glob
import json
import os
import re
import sys

import numpy as np
from scipy.stats import chi2 as chi2dist

from bvana import eftweights

import lheTruth
import lhePilot

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen'))
import vg_cards  # noqa: E402


def chunkFiles(d, tag, suffix):
    rx = re.compile(r'%s_(\d+)%s$' % (re.escape(tag), re.escape(suffix)))
    out = [(int(rx.search(f).group(1)), f) for f in glob.glob(os.path.join(d, '%s_*%s' % (tag, suffix)))
           if rx.search(f)]
    return [f for _, f in sorted(out)]


def readLog(path):
    """{cpu, generate_user_s, generate_wall_s, generate_kB, lheChain_user_s, lheTruth_user_s, lhe_bytes,
    lhegz_bytes, peak_kB} of one chunk's job log."""
    out = {}
    for line in open(path):
        if line.startswith('model name'):
            out['cpu'] = line.split(':', 1)[1].strip()
        m = re.match(r'(generate|lheChain|lheTruth) (\S+) s user(?: .*)? (\S+) s wall (\d+) kB', line)
        if m:
            out['%s_user_s' % m.group(1)] = float(m.group(2))
            out['%s_wall_s' % m.group(1)] = float(m.group(3))
            out['%s_kB' % m.group(1)] = int(m.group(4))
        m = re.match(r'lhe(\.gz)? bytes (\d+)', line)
        if m:
            out['lhegz_bytes' if m.group(1) else 'lhe_bytes'] = int(m.group(2))
    out['peak_kB'] = max(v for k, v in out.items() if k.endswith('_kB'))
    return out


def load(d, tag):
    recs = chunkFiles(d, tag, '_lhe.npz')
    data = lhePilot.concat(recs)
    counts = [json.load(open(f)) for f in chunkFiles(d, tag, '_lhe.json')]
    logs = [readLog(f) for f in chunkFiles(d, tag, '.log')]
    return data, counts, logs, recs


def normalisation(counts):
    """Summed counts of the chunks; sigma = sum w / records generated, its error from the copy groups as independent
    draws (a group not kept contributes 0): sqrt(sum w^2 - (sum w)^2 / groups) / records."""
    s = {k: sum(c[k] for c in counts) for k in ('records_in', 'groups_in', 'records_out', 'events_out', 'sum_w',
                                                 'sum_w2')}
    s['chunks'] = sorted(c['chunk'] for c in counts)
    s['sigma_pb'] = s['sum_w'] / s['records_in']
    s['sigma_err_pb'] = float(np.sqrt(s['sum_w2'] - s['sum_w'] ** 2 / s['groups_in']) / s['records_in'])
    s['pass_fraction'] = s['records_out'] / s['records_in']
    s['repeated_record_rate'] = 1 - s['groups_in'] / s['records_in']
    s['neff'] = s['sum_w'] ** 2 / s['sum_w2']
    s['neff_over_n'] = s['neff'] / s['events_out']
    return s


def cost(logs, counts):
    rows = []
    for g, c in zip(logs, counts):
        rows.append({'chunk': c['chunk'], 'cpu': g.get('cpu'), 'generate_user_s': g.get('generate_user_s'),
                     'cpu_s_per_written': (g['generate_user_s'] + g.get('lheChain_user_s', 0) +
                                           g.get('lheTruth_user_s', 0)) / max(c['events_out'], 1),
                     'cpu_s_per_generated': g['generate_user_s'] / c['records_in'],
                     'peak_MB': g['peak_kB'] / 1024, 'lhegz_bytes_per_written': g.get('lhegz_bytes', 0) /
                     max(c['events_out'], 1), 'lhe_bytes_per_generated': g.get('lhe_bytes', 0) / c['records_in']})
    per = np.array([r['cpu_s_per_written'] for r in rows])
    return {'chunks': rows, 'cpu_s_per_written_mean': float(per.mean()), 'cpu_s_per_written_min': float(per.min()),
            'cpu_s_per_written_max': float(per.max()), 'peak_MB_max': max(r['peak_MB'] for r in rows),
            'total_cpu_h': sum(r['generate_user_s'] for r in rows) / 3600}


def quarkChecks(d, ptmin):
    q = lhePilot.quarks(d)
    ptq = np.minimum(q['ptq1'], q['ptq2'])
    out = {'events': len(ptq), 'htj_below_ptW': int(np.sum(q['htj'] < q['ptW'] * (1 - 1e-6))),
           'min_ptq': float(ptq.min()), 'share_ptq_below_20': float(np.mean(ptq < 20)),
           'min_dRqq': float(q['dRqq'].min()), 'share_dRqq_below_0.4': float(np.mean(q['dRqq'] < 0.4))}
    if ptmin is not None:
        out['ptW_below_cut'] = int(np.sum(q['ptW'] <= ptmin))
        out['htj_below_ptmin'] = int(np.sum(q['htj'] < ptmin))
    return out


def flowTable(d, w=None):
    t, (fs, es) = lhePilot.colourFlow(d, w)
    return {'flowA': t[:, 0].tolist(), 'flowA_err': t[:, 1].tolist(), 'gg_share': t[:, 2].tolist(),
            'qq_singlet': fs, 'qq_singlet_err': es}


def lineShape(d, w=None):
    return {k: lhePilot.iqr(lhePilot.mass(lheTruth.p4(d, k)), w, nboot=50) for k in ('th', 'tl')}


def ctwSlope(d, m, nboot=50):
    """rho_00 (had, lep) at ctWRe = 0 and +1 with the row weights m, and the slope at 0 from the per-event
    polynomials through the stored ratios (eftweights), its error from a Poisson bootstrap of the rows."""
    vals = [v for v in vg_cards.VALUES if 'rw_ctWRe_%s' % vg_cards.tag(v) in d]
    if not vals:
        return None
    a = eftweights.polynomial(vals, np.stack([d['rw_ctWRe_%s' % vg_cards.tag(v)] for v in vals], axis=1))
    f = lhePilot.rhoFunctions(d)
    rng = np.random.default_rng(3)
    boot = [m * rng.poisson(1.0, len(m)) for _ in range(nboot)]
    sums = lambda w, x: ((a * w[:, None]).T @ x, (a * w[:, None]).sum(axis=0))
    out = {'values': vals}
    for k, x in f.items():
        sx, sn = sums(m, x)
        out[k] = {'rho00_sm': float(sn[0] and sx[0] / sn[0]), 'rho00_p1': float(eftweights.meanAt(sx, sn, 1.0)),
                  'slope': float(eftweights.slopeAtZero(sx, sn)),
                  'slope_err': float(np.std([eftweights.slopeAtZero(*sums(w, x)) for w in boot]))}
    return out


def summary(a):
    d, counts, logs, recs = load(a.dir, a.tag)
    m = d['weight'] / np.mean(d['weight'])
    out = {'tag': a.tag, 'files': len(recs), 'events': len(m), 'normalisation': normalisation(counts),
           'neff_over_n': float(m.sum() ** 2 / np.sum(m ** 2) / len(m)), 'largest_copy_group': int(d['lheNcopies'].max()), 'cost': cost(logs, counts) if logs else None,
           'quarks': quarkChecks(d, a.ptmin), 'flow': flowTable(d, m), 'line_shape_iqr': lineShape(d, m),
           'rho00': lhePilot.rho00(d, m), 'ctWRe': ctwSlope(d, m)}
    print(json.dumps(out, default=float))


def compare(a):
    e, ce, _, _ = load(a.dir, a.tag)
    n, cn, _, _ = load(a.nominal_dir, a.nominal_tag)
    me, mn = e['weight'] / np.mean(e['weight']), n['weight'] / np.mean(n['weight'])
    r = n['rw_' + a.hyp].astype(float)
    w = r * mn
    sE, sN = normalisation(ce), normalisation(cn)
    mw = float(np.sum(w) / np.sum(mn))
    mwErr = float(np.sqrt(np.sum(mn ** 2 * (r - mw) ** 2)) / np.sum(mn))
    pred = sN['sigma_pb'] * mw * a.width_factor
    predErr = pred * np.hypot(sN['sigma_err_pb'] / sN['sigma_pb'], mwErr / mw)
    rate = {'sigma_sample_pb': sE['sigma_pb'], 'sigma_sample_err_pb': sE['sigma_err_pb'], 'nominal_sigma_pb':
            sN['sigma_pb'], 'mean_weight': mw, 'mean_weight_err': mwErr, 'width_factor': a.width_factor,
            'predicted_pb': pred, 'predicted_err_pb': predErr,
            'ratio': sE['sigma_pb'] / pred, 'ratio_err': sE['sigma_pb'] / pred * np.hypot(
                sE['sigma_err_pb'] / sE['sigma_pb'], predErr / pred)}
    rate['pull'] = (rate['ratio'] - 1) / rate['ratio_err']
    fe, fn = flowTable(e, me), flowTable(n, w)
    flow = {'sample': fe, 'reweighted': fn,
            'pull': ((np.array(fe['flowA']) - fn['flowA']) / np.hypot(fe['flowA_err'], fn['flowA_err'])).tolist(),
            'diff': (np.array(fe['flowA']) - fn['flowA']).tolist(),
            'singlet_pull': (fe['qq_singlet'] - fn['qq_singlet']) / np.hypot(fe['qq_singlet_err'],
                                                                             fn['qq_singlet_err'])}
    le, ln = lineShape(e, me), lineShape(n, w)
    re_, rn = lhePilot.rho00(e, me), lhePilot.rho00(n, w)
    rho = {k: {'sample': re_[k], 'reweighted': rn[k], 'diff': re_[k][0] - rn[k][0],
               'pull': (re_[k][0] - rn[k][0]) / np.hypot(re_[k][1], rn[k][1])} for k in re_}
    shapes = {}
    obs = {'m_tt': (lambda d: lhePilot.mass(lheTruth.p4(d, 'th') + lheTruth.p4(d, 'tl')), np.linspace(340, 2000, 21)),
           'pt_thad': (lambda d: lhePilot.pt(lheTruth.p4(d, 'th')), np.linspace(0, 1000, 21)),
           'cos_theta_star': (lambda d: lhePilot.cosThetaStar(d)[0], np.linspace(-1, 1, 21))}
    for k, (f, edges) in obs.items():
        c, ndf = lhePilot.shapeChi2(f(e), me, f(n), w, edges)
        shapes[k] = {'chi2': c, 'ndf': ndf, 'p': float(chi2dist.sf(c, ndf))}
    out = {'tag': a.tag, 'nominal': a.nominal_tag, 'hyp': a.hyp, 'events': len(e['weight']),
           'nominal_events': len(n['weight']), 'rate': rate, 'flow': flow,
           'line_shape_iqr': {'sample': le, 'reweighted': ln}, 'rho00': rho, 'shapes': shapes}
    print(json.dumps(out, default=float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('summary', 'compare'))
    ap.add_argument('dir')
    ap.add_argument('tag')
    ap.add_argument('nominal_dir', nargs='?')
    ap.add_argument('nominal_tag', nargs='?')
    ap.add_argument('--ptmin', type=float)
    ap.add_argument('--hyp')
    ap.add_argument('--width-factor', type=float, default=1.0)
    a = ap.parse_args()
    {'summary': summary, 'compare': compare}[a.mode](a)


if __name__ == '__main__':
    main()
