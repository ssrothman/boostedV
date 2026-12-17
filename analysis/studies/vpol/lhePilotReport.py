"""Report of the production-LHE pilots (planning/Vpol_shower_production_plan.md 5.1 and 5.5) from the per-chunk outputs
of `gen/submit_vg.py --production` (<tag>_<C>_lhe.npz of lheTruth.py, <tag>_<C>_lhe.json of lheChain.py, <tag>_<C>.log).

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Usage:
    python3 lhePilotReport.py summary <dir> <tag> [--ptmin GEV] [--sigma-int PB ERR]
        counts and normalisation (sigma, N_eff/N, repeated records), cost per chunk (CPU model, CPU s per written
        and per generated event, peak memory, bytes per event), the generation-cut guard (htj >= pT(W_had)), the W
        quarks (lowest pT, smallest Delta R, shares below 20 GeV and 0.4), the colour flow, the top line shape (IQR
        of the hadronic and leptonic top mass), rho_00 in the top frame at the SM and, with the ctWRe hypotheses,
        its slope and value at ctWRe = 1
    python3 lhePilotReport.py compare <dir> <tag> <nominal dir> <nominal tag> [--hyp ID] [--width-factor F]
                              [--sigma-int PB ERR] [--nominal-sigma-int PB ERR]
        a dedicated EFT sample against the nominal reweighted to hypothesis ID, or without --hyp a sample against the
        nominal as it is (the SM control of planning/mg8_control.md): the rate (sigma of the sample against the
        nominal's sigma x mean weight x F; F defaults to (Gamma_t / Gamma_t(ID))^2 of vg_cards, 1 without --hyp), the
        colour flow per bin, the qq singlet share, the line shape, rho_00, and the shape chi2 of m_tt, pT(t_had),
        pT(W_had) and cos theta* (the sample's 'sm' weight is not used)
    python3 lhePilotReport.py collapse <records before> <records after>
        the lheTruth records of a chunk before and after the collapse: sum w and sum w x unchanged, every rw_ ratio
        and momentum of an event equal to its group's first record, the weight = M x the record's
    python3 lhePilotReport.py eftneff <out.json> <lhe.gz>...
        whole-sample N_eff/N of every EFT hypothesis with the flow toggle off (colourFlow.neffSums, neffTable)
    python3 lhePilotReport.py readback <file.lhe.gz> <its _lhe.json>
        Pythia 8 (LCG view) reads the file: every event, the sum of its weights and the <init> cross sections against
        the counts of the pass
The sigma errors include the grid's integration error (from the counts; --sigma-int for counts written before they
carried it).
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
    """{cpu, <step>_user_s, <step>_sys_s (0 where the log has none), <step>_wall_s, <step>_kB for the steps generate,
    lheChain and lheTruth, lhe_bytes, lhegz_bytes, lhenpz_bytes, peak_kB} of one chunk's job log."""
    out = {}
    for line in open(path):
        if line.startswith('model name'):
            out['cpu'] = line.split(':', 1)[1].strip()
        m = re.match(r'(generate|lheChain|lheTruth) (\S+) s user(?: (\S+) s sys)?(?: .*)? (\S+) s wall (\d+) kB', line)
        if m:
            out['%s_user_s' % m.group(1)] = float(m.group(2))
            out['%s_sys_s' % m.group(1)] = float(m.group(3) or 0)
            out['%s_wall_s' % m.group(1)] = float(m.group(4))
            out['%s_kB' % m.group(1)] = int(m.group(5))
        m = re.match(r'lhe(\.gz|\.npz)? bytes (\d+)', line)
        if m:
            out[{'.gz': 'lhegz_bytes', '.npz': 'lhenpz_bytes', None: 'lhe_bytes'}[m.group(1)]] = int(m.group(2))
    out['peak_kB'] = max(v for k, v in out.items() if k.endswith('_kB'))
    return out


def load(d, tag, weights=None):
    """Records, counts, logs and record paths of a sample; `weights`: the prefixes of the rw_ ratios to keep (all if
    None)."""
    recs = chunkFiles(d, tag, '_lhe.npz')
    data = lhePilot.concat(recs, None if weights is None else
                           lambda k: not k.startswith('rw_') or k.startswith(tuple(weights)))
    counts = [json.load(open(f)) for f in chunkFiles(d, tag, '_lhe.json')]
    logs = [readLog(f) for f in chunkFiles(d, tag, '.log')]
    return data, counts, logs, recs


def normalisation(counts, sigmaInt=None):
    """Summed counts of the chunks; sigma = sum w / records generated, its statistical error from the copy groups as
    independent draws (a group not kept contributes 0): sqrt(sum w^2 - (sum w)^2 / groups) / records, and the total
    with the grid's relative integration error, common to every chunk. sigmaInt = (sigma, error) of the grid, else
    taken from the counts (one grid required); without either the total error is None."""
    s = {k: sum(c[k] for c in counts) for k in ('records_in', 'groups_in', 'records_out', 'events_out', 'sum_w',
                                                 'sum_w2')}
    s['chunks'] = sorted(c['chunk'] for c in counts)
    s['sigma_pb'] = s['sum_w'] / s['records_in']
    s['sigma_stat_err_pb'] = float(np.sqrt(s['sum_w2'] - s['sum_w'] ** 2 / s['groups_in']) / s['records_in'])
    if sigmaInt is None:
        grids = {(c.get('sigma_int_pb'), c.get('sigma_int_err_pb')) for c in counts}
        if len(grids) > 1:
            raise ValueError('chunks of different grids: %s' % sorted(grids, key=str))
        sigmaInt = grids.pop() if None not in next(iter(grids), (None,)) else None
    s['sigma_int_rel'] = sigmaInt[1] / sigmaInt[0] if sigmaInt else None
    s['sigma_err_pb'] = (float(np.hypot(s['sigma_stat_err_pb'], s['sigma_int_rel'] * s['sigma_pb'])) if sigmaInt
                         else None)
    s['pass_fraction'] = s['records_out'] / s['records_in']
    s['repeated_record_rate'] = 1 - s['groups_in'] / s['records_in']
    s['neff'] = s['sum_w'] ** 2 / s['sum_w2']
    s['neff_over_n'] = s['neff'] / s['events_out']
    return s


def cost(logs, counts):
    """Per chunk and summed: CPU per written event of the user time of the three steps (cpu_s_per_written) and of
    user plus system time (cpu_all_s, the *_all summaries: total over total, and the per-chunk range), CPU per
    generated event of generation, peak memory, bytes per written or generated event."""
    rows = []
    for g, c in zip(logs, counts):
        steps = ('generate', 'lheChain', 'lheTruth')
        rows.append({'cpu_all_s': sum(g.get('%s_user_s' % s, 0) + g.get('%s_sys_s' % s, 0) for s in steps),
                     'events_out': c['events_out'], 'lhenpz_bytes_per_written': g.get('lhenpz_bytes', 0) /
                     max(c['events_out'], 1),
                     'chunk': c['chunk'], 'cpu': g.get('cpu'), 'generate_user_s': g.get('generate_user_s'),
                     'cpu_s_per_written': (g['generate_user_s'] + g.get('lheChain_user_s', 0) +
                                           g.get('lheTruth_user_s', 0)) / max(c['events_out'], 1),
                     'cpu_s_per_generated': g['generate_user_s'] / c['records_in'],
                     'peak_MB': g['peak_kB'] / 1024, 'lhegz_bytes_per_written': g.get('lhegz_bytes', 0) /
                     max(c['events_out'], 1), 'lhe_bytes_per_generated': g.get('lhe_bytes', 0) / c['records_in']})
    per = np.array([r['cpu_s_per_written'] for r in rows])
    perAll = np.array([r['cpu_all_s'] / max(r['events_out'], 1) for r in rows])
    return {'chunks': rows, 'cpu_s_per_written_mean': float(per.mean()), 'cpu_s_per_written_min': float(per.min()),
            'cpu_s_per_written_all': sum(r['cpu_all_s'] for r in rows) / max(sum(r['events_out'] for r in rows), 1),
            'cpu_s_per_written_all_min': float(perAll.min()), 'cpu_s_per_written_all_max': float(perAll.max()),
            'total_cpu_h_all': sum(r['cpu_all_s'] for r in rows) / 3600,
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


def normalised(counts, sigmaInt):
    s = normalisation(counts, tuple(sigmaInt) if sigmaInt else None)
    if s['sigma_err_pb'] is None:
        raise SystemExit('the counts carry no integration sigma: give --sigma-int (the header of the LHE files)')
    return s


def pythiaReadback(path):
    """(events, sum of the event weights, [sigma of each <init> process]) as Pythia 8 reads an LHE file (no shower,
    no hadronisation)."""
    import pythia8
    p = pythia8.Pythia('', False)
    for x in ('Beams:frameType = 4', 'Beams:LHEF = %s' % path, 'PartonLevel:all = off', 'HadronLevel:all = off',
              'Check:event = off', 'Next:numberCount = 0', 'Next:numberShowEvent = 0', 'Next:numberShowProcess = 0',
              'Next:numberShowInfo = 0'):
        p.readString(x)
    p.init()
    info = p.infoPython()
    n, sw = 0, 0.0
    while p.next():
        n, sw = n + 1, sw + info.weight()
    return n, sw, [info.sigmaLHEF(i) for i in range(info.nProcessesLHEF())]


def readback(a):
    with open(a.tag) as f:
        c = json.load(f)
    n, sw, xs = pythiaReadback(a.dir)
    out = {'events': n, 'events_out': c['events_out'], 'sum_weight': sw, 'sum_w': c['sum_w'], 'sigma_init_pb': xs,
           'sigma_pb': c['sigma_pb']}
    out['pass'] = bool(n == c['events_out'] and abs(sw / c['sum_w'] - 1) < 1e-8 and
                       abs(sum(xs) / c['sigma_pb'] - 1) < 1e-8)
    print(json.dumps(out))
    if not out['pass']:
        raise SystemExit(1)


def collapseCheck(old, new):
    """Records of one chunk before (copy groups as records, 'lheCopy') and after the collapse: the largest relative
    changes of sum w x (x = 1 and three momenta), of the rw_ ratios and of the momenta against each group's first
    record, and whether each weight is M x the first record's."""
    first = old['lheCopy'] == 1
    out = {'records': len(old['weight']), 'events': len(new['weight']), 'groups': int(first.sum())}
    out['sum_wx'] = max(abs(new['weight'] @ (np.ones(len(new['weight'])) if x == 'one' else new[x]) /
                            (old['weight'] @ (np.ones(len(old['weight'])) if x == 'one' else old[x])) - 1)
                        for x in ('one', 'Wh_px', 'th_pz', 'tl_E'))
    out['ratios'] = max(float(np.max(np.abs(new[k] / old[k][first] - 1))) for k in new if k.startswith('rw_'))
    out['momenta'] = max(float(np.max(np.abs(new[k] - old[k][first]))) for k in ('Wh_px', 'th_pz', 'tl_E'))
    out['weight_is_M_times'] = bool(np.allclose(new['weight'] / old['weight'][first], old['lheNcopies'][first],
                                                rtol=1e-9))
    return out


def eftNeff(files):
    """{'events', 'neff_over_n_off': {h: N_eff/N}} of the EFT weights alone over the collapsed LHE files of a
    sample (only l+jets e/mu events, as all are)."""
    import colourFlow
    import lheChain
    import smeftStandalone
    hyps = [h for h, _ in colourFlow.hypothesesOf()]
    sums, n = [], 0
    for f in files:
        rows = smeftStandalone.readEvents(f, hyps)
        with lheChain.openText(f) as fin:
            w = np.array([float(b[0].split()[2]) for b in lheChain.readBlocks(fin)[1]])
        if len(w) != len(rows):
            raise SystemExit('%s: %d events, %d l+jets (e, mu)' % (f, len(w), len(rows)))
        r = np.array([x[3] for x in rows])
        z = np.zeros(len(w))
        sums.append(colourFlow.neffSums(w, {h: r[:, k] for k, h in enumerate(hyps)}, z, z, {h: z for h in hyps}))
        n += len(w)
    return {'files': files, 'events': n,
            'neff_over_n_off': {h: v['off'] for h, v in colourFlow.neffTable(sums).items()}}


def summary(a):
    d, counts, logs, recs = load(a.dir, a.tag, weights=('rw_ctWRe_',))
    m = d['weight'] / np.mean(d['weight'])
    out = {'tag': a.tag, 'files': len(recs), 'events': len(m), 'normalisation': normalised(counts, a.sigma_int),
           'neff_over_n': float(m.sum() ** 2 / np.sum(m ** 2) / len(m)),
           'largest_copy_group': int(d['lheNcopies'].max()), 'cost': cost(logs, counts) if logs else None,
           'quarks': quarkChecks(d, a.ptmin), 'flow': flowTable(d, m), 'line_shape_iqr': lineShape(d, m),
           'rho00': lhePilot.rho00(d, m), 'ctWRe': ctwSlope(d, m)}
    print(json.dumps(out, default=float))


def compare(a):
    e, ce, _, _ = load(a.dir, a.tag, weights=())
    n, cn, _, _ = load(a.nominal_dir, a.nominal_tag, weights=('rw_%s' % a.hyp,) if a.hyp else ())
    me, mn = e['weight'] / np.mean(e['weight']), n['weight'] / np.mean(n['weight'])
    r = n['rw_' + a.hyp].astype(float) if a.hyp else np.ones(len(mn))
    w = r * mn
    sE, sN = normalised(ce, a.sigma_int), normalised(cn, a.nominal_sigma_int)
    if a.width_factor is None:
        a.width_factor = vg_cards.widthFactor(a.hyp) if a.hyp else 1.0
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
           'pt_whad': (lambda d: lhePilot.pt(lheTruth.p4(d, 'Wh')), np.linspace(180, 1000, 21)),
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
    ap.add_argument('mode', choices=('summary', 'compare', 'readback', 'collapse', 'eftneff'))
    ap.add_argument('dir')
    ap.add_argument('tag')
    ap.add_argument('rest', nargs='*', help='compare: <nominal dir> <nominal tag>; eftneff: more LHE files')
    ap.add_argument('--ptmin', type=float)
    ap.add_argument('--hyp')
    ap.add_argument('--width-factor', type=float)
    ap.add_argument('--sigma-int', type=float, nargs=2)
    ap.add_argument('--nominal-sigma-int', type=float, nargs=2)
    a = ap.parse_args()
    if a.mode == 'collapse':
        print(json.dumps(collapseCheck(np.load(a.dir), np.load(a.tag))))
        return
    if a.mode == 'eftneff':
        out = eftNeff([a.tag] + a.rest)
        with open(a.dir, 'w') as f:
            json.dump(out, f, indent=1)
        v = out['neff_over_n_off']
        print('%d events; N_eff/N off: min %.3f (%s); below 0.1: %s; 0.1-0.5: %s' % (
            out['events'], min(v.values()), min(v, key=v.get), sorted(h for h, x in v.items() if x < 0.1),
            sorted(h for h, x in v.items() if 0.1 <= x < 0.5)))
        return
    if a.mode == 'compare':
        a.nominal_dir, a.nominal_tag = a.rest
    {'summary': summary, 'compare': compare, 'readback': readback}[a.mode](a)


if __name__ == '__main__':
    main()
