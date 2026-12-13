"""Validations of the colour-flow code (planning/shower_production/pilot_lhe.md): the reliability criterion of the
flow-correction weight of qq~ events (the written singlet flow against the generator's rule p_gen, the weighted flow
against p_true, the unit mean of the weight, with the planted defects: colour factors swapped, the relation
2p/(9 - 7p), the weight on gg events evaluated as u u~, the weight joined to the neighbouring event), the label check
I1, the known answers of the patched projection standalones, and V1-V4 of the colour-singlet cross-check.
gen/flow_validation.sh runs them with the inputs of the pilot report.

Environment: LCG_109 view (events, m2: the standalones' modules are built for it; singlet, labels); dev env or LCG
view (criterion, production, projection). PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol.
Usage:
    python3 colourFlowCheck.py events <set dir> <lhe.gz>...       per l+jets event: qq or gg, written singlet, XWGTUP,
        m_tt, cos theta* (top in the tt rest frame against the incoming quark), quark flavour, LHE id; standalone
        inputs for the qq events and, as u u~, for the gg events -> <set dir>/events.npz
    python3 colourFlowCheck.py m2 <set dir> <standalone dir> <param card> <name> [--gg] [--set C=v ...]
            [--projection] [--group COEF...] [--n N]
        |M|^2 of one standalone (colourFlow.evaluate: every SMEFT coefficient of the card zero but the --set ones),
        with --projection also the singlet projection sums, on the first N events -> <set dir>/m2_<name>.npz
        (gg_m2_<name>.npz with --gg); with --group every hypothesis of vg_cards inside the coefficients, the SM point
        first and last -> <set dir>/hyp_<name>.npz
    python3 colourFlowCheck.py criterion <out.json> <set dir>... [--counting NAME...] [--tests N]
        the criterion per set (standalones full, g, a, z, ew; gg ones optional): closure, (c) with the planted
        defects and their power at the Bonferroni threshold 0.01/N, (a), (b) on every event (gg included, with the
        weights of colourFlow.sideColumns), the shifted-join defect, the gg defect (b with the gg weights evaluated as
        u u~), the N_eff loss and the largest weight
    python3 colourFlowCheck.py production <out.json> <tag> <records dir> <side records dir> [--tests N]
        the same tests (without the closure, the swapped colour factors and the gg defect, which need the |M|^2) on a
        production sample: every chunk of the Pythia records <tag>_<C>_lhe.npz joined to the flow pass's side records
        <tag>F_<C>_ids.npz
    python3 colourFlowCheck.py labels S|O [--planted] <lhe.gz>...
        (I1) every event of qq~ files carries the flow S (or O); --planted reads it from the t~ colour (must fail)
    python3 colourFlowCheck.py projection <out.json> <set dir>
        item 7: the set's m2_prj_{sm,E1,E3,Qj11,Qj18,tu1,td1} (projection standalone) against m2_ref_<point>_<k>
        (flow standalones, point boosted, E1, E3; k full, g, ew) and m2_ref_pairqcd, and each hyp_<group> against
        the full projection standalone
    python3 colourFlowCheck.py singlet <out.json> <planted dir> --pairs DIR --sigma-c JSONDIR LOG [NEWLOG]
            --sigma-qcd JSONDIR LOG [NEWLOG] [--sigma-sm JSONDIR LOG --smset DIR] [--v3 EW.lhe.gz QCD.lhe.gz]
        V1-V4: <p> of the pairs (weighted by the copy groups of the side records in the sigma-c JSONDIR) against
        1 - sigma_QCD/sigma(c) (pass counts of the JSONDIRs, grid errors from the integrate.logs; NEWLOG rescales a
        sample to a grid integrated anew), the planted |M|^2 (full_c2, qcd_fixed in the planted dir), V2 on the SM
        set, V3 on all-singlet and all-octet generator files, V4 (seedO_0 of the planted dir, a swapped pair)
"""
import argparse
import json
import os
import time

import numpy as np

import colourFlow
from bvana import spin

NAMES = ('full', 'g', 'a', 'z', 'ew')


def events(out, paths):
    import smeftStandalone
    cols = {k: [] for k in ('qq', 'singlet', 'w', 'flav', 'lheEvent')}
    tops = ([], [], [])
    std = {'': ([], [], []), 'gg_': ([], [], [])}
    four = lambda r: [float(r[9])] + [float(x) for x in r[6:9]]  # noqa: E731 (E, px, py, pz)
    for path in paths:
        for pdgs, P, aqcd, _, lid, blk in smeftStandalone.readEvents(path, [], blocks=True):
            head = blk[0].split()
            rows = [x.split() for x in blk[1:1 + int(head[0])]]
            qq = pdgs[0] != 21
            tops[0].append(four(next(r for r in rows if r[0] == '6')))
            tops[1].append(four(next(r for r in rows if r[0] == '-6')))
            tops[2].append(np.sign(float(next(r for r in rows if r[1] == '-1' and int(r[0]) > 0)[8])) if qq else
                           np.sign(float(rows[0][8])))
            cols['qq'].append(qq)
            cols['singlet'].append(qq and colourFlow.flowOf(blk) == 'S')
            cols['w'].append(float(head[2]))
            cols['flav'].append(abs(pdgs[0]) if qq else 21)
            cols['lheEvent'].append(lid)
            if not qq:
                pdgs = [2, -2] + list(pdgs[2:])     # the planted defect: gg evaluated as u u~
            for lst, v in zip(std['' if qq else 'gg_'], (pdgs, P, aqcd)):
                lst.append(v)
    res = {k: np.array(v) for k, v in cols.items()}
    t, tb = np.array(tops[0]).T, np.array(tops[1]).T
    tt = t + tb
    ts = spin.boost(t, tt[1:] / tt[0])
    res['mtt'] = np.sqrt(tt[0] ** 2 - np.sum(tt[1:] ** 2, axis=0))
    res['cos'] = np.array(tops[2]) * ts[3] / np.linalg.norm(ts[1:], axis=0)
    for pre, (pd, Pm, aq) in std.items():
        res.update({pre + 'pdgs': np.array(pd), pre + 'P': np.array(Pm), pre + 'alphas': np.array(aq)})
    np.savez(out, **res)
    print('%d events, %d qq, %d written singlet' % (len(res['w']), res['qq'].sum(), res['singlet'].sum()))


def m2(setdir, standalone, card, name, gg, values, projection=False, group=None, n=None):
    """|M|^2 (and with projection the singlet projection sums) of the set's events at one point -> m2_<name>.npz; with
    group (coefficients), every hypothesis of vg_cards inside them, the SM point first and last -> hyp_<name>.npz."""
    pre = 'gg_' if gg else ''
    d = np.load(os.path.join(setdir, 'events.npz'))
    ev = list(zip(d[pre + 'pdgs'], d[pre + 'P'], d[pre + 'alphas']))[:n]
    hyps = [('', values)] if group is None else \
        [('SM_first', {})] + colourFlow.hypothesesOf(group) + [('SM_last', {})]
    t0 = time.process_time()
    res = colourFlow.evaluate(ev, standalone, card, hyps, projection=projection or group is not None)
    dt = time.process_time() - t0
    if group is not None:
        out = os.path.join(setdir, 'hyp_%s.npz' % name)
        np.savez(out, hypotheses=np.array([h for h, _ in hyps]),
                 **{'%s_%s' % (k, h): r[h] for k, r in zip(('m2', 'prj'), res) for h, _ in hyps})
    else:
        out = os.path.join(setdir, '%sm2_%s.npz' % (pre, name))
        np.savez(out, m2=res[0][''], prj=res[1]['']) if projection else np.savez(out, m2=res[''])
    print('%s: %d events, %d points, %.3g s per event and point' % (out, len(ev), len(hyps),
                                                                    dt / max(len(ev) * len(hyps), 1)))


def labels(expect, paths, planted=False):
    """(I1) events of qq~ files and how many do not carry flow `expect` by colourFlow.flowOf; planted: the label read
    from the t~ colour instead of its anticolour."""
    import lheChain
    n = bad = 0
    for path in paths:
        with lheChain.openText(path) as fin:
            for blk in lheChain.readBlocks(fin)[1]:
                if planted:
                    r = colourFlow.roles(blk)
                    f = 'S' if colourFlow.tags(blk[r['t']])[0] == colourFlow.tags(blk[r['tbar']])[0] else 'O'
                else:
                    f = colourFlow.flowOf(blk)
                n += 1
                bad += f != expect
    return {'events': n, 'not_' + expect: bad, 'pass': bad == 0}


def projectionChecks(setdir):
    """Item 7 known answers of the patched standalones on the set's qq~ events: the singlet projection s = prj0/prj2
    against independent standalones (m2_ref_<point>_<k>), the JAMP-exchanged projection prj1/prj2 (planted defect),
    the colour sum against |M|^2, and the group standalones (hyp_<group>) against the full one."""
    import glob
    ld = lambda name: np.load(os.path.join(setdir, name + '.npz'))  # noqa: E731
    n = len(ld('m2_prj_sm')['m2'])         # m2 --n: the first n events
    fl = np.abs(np.load(os.path.join(setdir, 'events.npz'))['pdgs'][:n, 0])
    ref = {(p, k): ld('m2_ref_%s_%s' % (p, k))['m2'] for p in ('boosted', 'E1', 'E3') for k in ('full', 'g', 'ew')}
    pairqcd = ld('m2_ref_pairqcd')['m2']
    out = {'identities': {}, 'group_vs_full': {}}

    def check(name, key, expect, sel=slice(None), m2ref=None):
        d = ld('m2_prj_' + key)
        prj, m2v = d['prj'][sel], d['m2'][sel]
        s, sx = prj[:, 0] / prj[:, 2], prj[:, 1] / prj[:, 2]
        e = expect(d['m2'])[sel] if callable(expect) else expect[sel]
        r = {'events': int(len(s)), 'max_abs': float(np.abs(s - e).max()), 'max_rel': float(np.abs(s / e - 1).max()),
             'mean_s': float(s.mean()), 'jamp_exchanged_max_abs': float(np.abs(sx - e).max()),
             'colour_sum_vs_m2': float(np.abs(m2v / (prj[:, 2] / 12) - 1).max())}
        if m2ref is not None:
            r['m2_vs_reference_standalone'] = float(np.abs(m2v / m2ref[sel] - 1).max())
        out['identities'][name] = r

    check('SM: 1 - g/full', 'sm', 1 - ref['boosted', 'g'] / ref['boosted', 'full'], m2ref=ref['boosted', 'full'])
    check('SM: ew/full', 'sm', ref['boosted', 'ew'] / ref['boosted', 'full'])
    check('C_Qj11=1: 1 - |M_QCD|^2/|M(h)|^2', 'Qj11', lambda m: 1 - ref['boosted', 'g'] / m)
    check('C_Qj11=1: same, QCD of the pair card', 'Qj11', lambda m: 1 - pairqcd / m)
    check('C_Qj18=1: |M_EW|^2/|M(h)|^2', 'Qj18', lambda m: ref['boosted', 'ew'] / m)
    check('E1: 1 - g/full (E1 standalones)', 'E1', 1 - ref['E1', 'g'] / ref['E1', 'full'], m2ref=ref['E1', 'full'])
    check('E1: |M_EW(SM)|^2/|M(E1)|^2', 'E1', lambda m: ref['boosted', 'ew'] / m)
    check('E3: 1 - g/full (E3 standalones)', 'E3', 1 - ref['E3', 'g'] / ref['E3', 'full'], m2ref=ref['E3', 'full'])
    sm = ld('m2_prj_sm')['prj']
    ssm = sm[:, 0] / sm[:, 2]
    for key, q, other in (('tu1', 2, 1), ('td1', 1, 2)):
        check('C_%s=1 on flavour %d: = SM' % (key[1:], other), key, ssm, sel=fl == other)
        check('C_%s=1 on flavour %d: 1 - QCD/|M(h)|^2' % (key[1:], q), key, lambda m: 1 - ref['boosted', 'g'] / m,
              sel=fl == q)
    full = {'SM': 'sm', 'ctGRe_p1': 'E1', 'cQj11_p1': 'Qj11', 'cQj18_p1': 'Qj18', 'ctu1_p1': 'tu1', 'ctd1_p1': 'td1'}
    for f in sorted(glob.glob(os.path.join(setdir, 'hyp_*.npz'))):
        d = np.load(f)
        grp = os.path.basename(f)[4:-4]
        hs = [str(h) for h in d['hypotheses']]
        out['group_vs_full'][grp + ' SM first vs last'] = float(np.abs(d['prj_SM_first'] / d['prj_SM_last'] - 1).max())
        for h in hs:
            key = full.get('SM' if h.startswith('SM') else h)
            if key:
                p = ld('m2_prj_' + key)['prj'][:len(d['prj_' + h])]
                out['group_vs_full']['%s %s' % (grp, h)] = float(np.abs(d['prj_' + h] / p - 1).max())
    return out


def gridError(log):
    """Relative integration error of a vibegraph grid from its integrate.log (the last 'sigma = v +- e' line)."""
    with open(log) as f:
        last = [x for x in f if 'σ =' in x][-1]
    v = last.split('σ =')[1].split()
    return float(v[2]) / float(v[0]), float(v[0])


def sigma(jsondir, log, newlog=None):
    """(sigma after the filter, error) of a sample from its pass counts (lhePilotReport.normalisation), the
    statistical error combined with the grid's integration error; with newlog the sample's weights are rescaled to the
    grid of newlog (same cards, integrated anew), whose error replaces the old grid's."""
    import glob
    import lhePilotReport
    counts = []
    for j in sorted(glob.glob(os.path.join(jsondir, '*_lhe.json'))):
        with open(j) as f:
            counts.append(json.load(f))
    nrm = lhePilotReport.normalisation(counts)
    rel, s0 = gridError(log)
    scale = 1.0
    if newlog:
        rel, s1 = gridError(newlog)
        scale = s1 / s0
    s, stat = nrm['sigma_pb'] * scale, nrm['sigma_stat_err_pb'] / nrm['sigma_pb']
    return {'sigma_pb': s, 'err_pb': s * float(np.hypot(stat, rel)), 'stat_rel': stat, 'grid_rel': rel,
            'chunks': len(counts),
            'records_in': nrm['records_in'], 'grid_scale': scale}


def ratioKnown(sq, sc):
    """1 - sigma_QCD / sigma(c) and its error."""
    r = sq['sigma_pb'] / sc['sigma_pb']
    return 1 - r, r * float(np.hypot(sq['err_pb'] / sq['sigma_pb'], sc['err_pb'] / sc['sigma_pb']))


def singlet(a, V):
    """V1-V4 of the colour-singlet cross-check (pilot_lhe.md) from the pairs (a.pairs), the planted inputs in V and the
    samples (a.sigma_c, a.sigma_qcd, a.sigma_sm with a.smset, a.v3)."""
    import glob
    import gzip
    import io
    import lheChain
    P = a.pairs
    out = {}
    flows = sorted(glob.glob(os.path.join(P, '*O_*_flow.npz')), key=lambda x: int(x.split('_')[-2]))
    p, w, clos, nS = [], [], [], 0
    for f in flows:
        d = np.load(f)
        c = int(f.split('_')[-2])
        ids = np.load(glob.glob(os.path.join(a.sigma_c[0], '*_%d_ids.npz' % c))[0])
        if not np.array_equal(ids['index'], d['lheEvent']):
            raise SystemExit('%s does not follow the side record of chunk %d' % (f, c))
        p.append(d['p'])
        w.append(ids['ncopies'].astype(float))
        clos.append(np.abs(d['closure']).max())
        nS += int((d['u'] < d['p']).sum())
    p, w = np.concatenate(p), np.concatenate(w)
    mean = float(w @ p / w.sum())
    err = float(np.sqrt(w ** 2 @ (p - mean) ** 2) / w.sum())
    sc, sq = sigma(*a.sigma_c), sigma(*a.sigma_qcd)
    known, kerr = ratioKnown(sq, sc)
    out['V1'] = {'chunks': len(flows), 'events': len(p), 'mean_p': [mean, err], 'known_1_minus_sigma_ratio':
                 [known, kerr], 'pull': (mean - known) / np.hypot(err, kerr), 'closure_max_abs': float(max(clos)),
                 'drawn_singlet_share': nS / len(p), 'sigma_c': sc, 'sigma_qcd': sq}
    ld = lambda d, n: np.load(os.path.join(d, n + '.npz'))['m2']  # noqa: E731
    q, full, ew, sm = (ld(P, 'm2%s_0' % k) for k in ('qcd', 'full', 'ew', 'sm'))
    c2, qf = ld(V, 'full_c2'), ld(V, 'qcd_fixed')
    out['V1_planted'] = {'c2_mean_p': float(colourFlow.probability(q, c2).mean()),
                         'sm_for_qcd_closure_max': float(np.abs((sm + ew) / sm - 1).max()),
                         'sm_for_qcd_mean_p_shift': float(colourFlow.probability(sm, full).mean()
                                                          - colourFlow.probability(q, full).mean()),
                         'fixed_alphas_closure_max': float(np.abs((qf + ew) / sm - 1).max())}
    if a.sigma_sm and a.smset:
        ev = np.load(os.path.join(a.smset, 'events.npz'))
        pt = 1 - ld(a.smset, 'm2_g') / ld(a.smset, 'm2_full')
        ws = ev['w'][ev['qq'].astype(bool)]
        m = float(ws @ pt / ws.sum())
        e = float(np.sqrt(ws ** 2 @ (pt - m) ** 2) / ws.sum())
        k2, k2e = ratioKnown(sq, sigma(*a.sigma_sm))
        out['V2'] = {'mean_p': [m, e], 'known': [k2, k2e], 'pull': (m - k2) / np.hypot(e, k2e)}
    for name, path in zip(('EW', 'QCD'), a.v3):
        with lheChain.openText(path) as f:
            lines = f.readlines()
        nev = sum(x.startswith('<event>') for x in lines)
        fo, fs = io.StringIO(), io.StringIO()
        r = colourFlow.writePair(lines, fo.write, fs.write, np.full(nev, 0.5), 1)
        same = (fs if name == 'EW' else fo).getvalue() == ''.join(lines)
        out['V3_' + name] = {'events': nev, 'flowIn_singlet': int(r['flowIn'].sum()), 'own_flow_file_identical': same}
    d1 = np.load(flows[0])
    d2 = np.load(os.path.join(V, 'seedO_0_flow.npz'))
    out['V4'] = {'draw_differs': int(((d1['u'] < d1['p']) != (d2['u'] < d2['p'])).sum()),
                 'share_seed1': float((d1['u'] < d1['p']).mean()), 'share_seed2': float((d2['u'] < d2['p']).mean())}
    pathO = flows[0][:-len('_flow.npz')] + '.lhe.gz'
    pathS = pathO.replace('O_0.lhe.gz', 'S_0.lhe.gz')
    with lheChain.openText(pathS) as f:
        lines = f.readlines()
    starts = [i for i, x in enumerate(lines) if x.startswith('<event>')]
    ends = [i for i, x in enumerate(lines) if x.startswith('</event>')]
    swapped = os.path.join(V, 'swappedS_0.lhe.gz')
    with gzip.open(swapped, 'wt') as f:
        f.writelines(lines[:starts[1]] + lines[starts[2]:ends[2] + 1] + lines[starts[1]:ends[1] + 1] +
                     lines[ends[2] + 1:])
    try:
        colourFlow.comparePair(pathO, swapped)
        out['V4']['swapped_refused'] = False
    except ValueError:
        out['V4']['swapped_refused'] = True
    return out


def merge(b, mu, nmin=10):
    """Neighbouring bins (label order) merged until each expects >= nmin singlet events; a short tail joins the last."""
    groups, cur, acc, last = {}, [], 0.0, None
    for lab in np.unique(b):
        cur.append(lab)
        acc += mu[b == lab].sum()
        if acc >= nmin:
            groups.update({c: cur[0] for c in cur})
            last, cur, acc = cur[0], [], 0.0
    groups.update({c: last if last is not None else cur[0] for c in cur})
    return np.array([groups[x] for x in b])


def chi2test(b, n, mu, var, threshold):
    from scipy.stats import chi2
    terms = [(n[b == l].sum() - mu[b == l].sum()) ** 2 / var[b == l].sum() for l in np.unique(b)]
    c, k = float(sum(terms)), len(terms)
    p = float(chi2.sf(c, k))
    return {'chi2': c, 'ndf': k, 'prob': p, 'pass': p > threshold}


def power(b, w, truth, alt, threshold):
    """Probability that the alternative `alt` is rejected at `threshold` if `truth` is the rule (non-central chi2)."""
    from scipy.stats import chi2, ncx2
    labs = np.unique(b)
    lam = sum((w[b == l] @ (truth[b == l] - alt[b == l])) ** 2 / (w[b == l] ** 2 @ (alt[b == l] * (1 - alt[b == l])))
              for l in labs)
    crit = chi2.isf(threshold, len(labs))
    return float(ncx2.sf(crit, len(labs), lam)), float(lam)


def criterion(setdir, threshold):
    ev = np.load(os.path.join(setdir, 'events.npz'))
    qq = ev['qq'].astype(bool)
    m = {}
    for k in NAMES:
        m[k] = np.zeros(len(qq))
        m[k][qq] = np.load(os.path.join(setdir, 'm2_%s.npz' % k))['m2']
    # the production's columns (gg events: weight 1 whatever their |M|^2 entries hold)
    side = colourFlow.sideColumns(qq, ev['singlet'], *(m[k] for k in ('full', 'g', 'a', 'z')))
    m = {k: v[qq] for k, v in m.items()}
    ggDefect = None
    if all(os.path.exists(os.path.join(setdir, 'gg_m2_%s.npz' % k)) for k in ('full', 'g', 'a', 'z')) and (~qq).any():
        g = {k: np.load(os.path.join(setdir, 'gg_m2_%s.npz' % k))['m2'] for k in ('full', 'g', 'a', 'z')}
        ggDefect = colourFlow.flowWeightOf(False, 1 - g['g'] / g['full'],
                                           colourFlow.generatedProbability(g['a'], g['z'], g['g']))
    return criterionTests(ev, side, threshold, m, ggDefect)


def productionEvents(records, sides):
    """(ev, side) of criterionTests from a production sample: its Pythia records <tag>_<C>_lhe.npz and the side
    records <tag>F_<C>_ids.npz of the flow pass, given in the same chunk order; every event (the files are collapsed:
    one record per copy group). Refuses records and side records that do not join event by event."""
    import lhePilot
    import lheTruth
    keys = ['weight', 'in1_id', 'in2_id', 'lheChunk', 'lheIndex', 'Wh_id'] + ['%s_%s' % (p, c) for p in ('th', 'tl')
                                                                               for c in ('E', 'px', 'py', 'pz')]
    d = lhePilot.concat(records, keys)
    parts = [dict(np.load(p)) for p in sides]
    side = {k: np.concatenate([p[k] for p in parts]) for k in ('index', 'flowSinglet', 'pTrue', 'pGen', 'wFlow')}
    chunk = np.concatenate([np.full(len(p['index']), int(f.rsplit('_', 2)[-2])) for p, f in zip(parts, sides)])
    if len(chunk) != len(d['weight']) or (chunk != d['lheChunk']).any() or (side['index'] != d['lheIndex']).any():
        raise SystemExit('records and side records do not join event by event')
    qq = (d['in1_id'] != 21) & (d['in2_id'] != 21)
    if ((side['pGen'] > 0) != qq).any():
        raise SystemExit('side record pGen > 0 on an event that is not qq~ (or the reverse)')
    th, tl = lheTruth.p4(d, 'th'), lheTruth.p4(d, 'tl')
    tt = th + tl
    t = np.where(d['Wh_id'] > 0, th, tl)     # the top quark: the hadronic top when its W is a W+
    ts = spin.boost(t, tt[1:] / tt[0])
    # the first incoming parton moves along +z: the quark direction is +z when it is the quark, as in events()
    sign = np.where(qq & (d['in1_id'] < 0), -1.0, 1.0)
    ev = {'qq': qq, 'singlet': side['flowSinglet'].astype(bool), 'w': d['weight'].astype(float),
          'flav': np.where(qq, np.abs(d['in1_id']), 21), 'mtt': lhePilot.mass(tt),
          'cos': sign * ts[3] / np.linalg.norm(ts[1:], axis=0)}
    return ev, {k: side[k] for k in ('pTrue', 'pGen', 'wFlow')}


def criterionTests(ev, side, threshold, m=None, ggDefect=None):
    """The criterion on events ev (qq, singlet, w, mtt, cos, flav per event) with their side columns (pTrue, pGen,
    wFlow); m, the qq~ events' |M|^2 per standalone, adds the closure and the swapped colour factors; ggDefect, the
    gg events' weight evaluated as u u~, adds the gg defect."""
    qq = ev['qq'].astype(bool)
    w, s = ev['w'][qq], ev['singlet'][qq].astype(float)
    pt, pg, wf = side['pTrue'][qq], side['pGen'][qq], side['wFlow'][qq]
    defects = {'relation': 2 * pt / (9 - 7 * pt)}
    if m is not None:
        defects = {'swapped': colourFlow.generatedProbability(m['a'] * 9 / 2, m['z'] * 9 / 2, m['g'] * 2 / 9),
                   **defects}
    neff = lambda x: x.sum() ** 2 / (x * x).sum()  # noqa: E731
    res = {'events': int(len(ev['w'])), 'qq': int(qq.sum()), 'written_singlet': int(s.sum())}
    if m is not None:
        res['closure_max_abs'] = float(np.abs((m['g'] + m['ew']) / m['full'] - 1).max())
    res.update({'share_written': float(w @ s / w.sum()),
                'share_written_err': float(np.sqrt(w ** 2 @ (pg * (1 - pg))) / w.sum()),
                'share_p_gen': float(w @ pg / w.sum()), 'share_p_true': float(w @ pt / w.sum()),
                'w_max': float(wf.max()), 'neff_loss_qq': float(1 - neff(w * wf) / neff(w)),
                'neff_loss_all': float(1 - neff(ev['w'] * side['wFlow']) / neff(ev['w'])), 'tests': {}})
    if m is not None:
        res['closure_pass'] = res['closure_max_abs'] < 1e-6
    ptEdges = np.quantile(pt, np.linspace(0, 1, 11)[1:-1])
    mttEdges = np.quantile(ev['mtt'][qq], np.linspace(0, 1, 6)[1:-1])
    # the qq~ bins of (a) and (c); (b) on every event, gg (p_true bin -1, flavour 21) with zero variance
    bins = {'p_true': np.where(qq, np.digitize(side['pTrue'], ptEdges), -1), 'mtt': np.digitize(ev['mtt'], mttEdges),
            'cos': np.digitize(ev['cos'], np.linspace(-1, 1, 6)[1:-1]), 'flavour': ev['flav']}
    wAll, vw = ev['w'], np.zeros(len(qq))
    vw[qq] = pt ** 2 / pg + (1 - pt) ** 2 / (1 - pg) - 1
    wfAll = {'b': side['wFlow']}
    if ggDefect is not None:
        wfAll['b_gg_defect'] = side['wFlow'].copy()
        wfAll['b_gg_defect'][~qq] = ggDefect
    for name, ball in bins.items():
        ball = merge(ball, side['pGen'])
        b = ball[qq]
        t = {'c': chi2test(b, w * s, w * pg, w ** 2 * pg * (1 - pg), threshold)}
        for dn, d in defects.items():
            t['c_' + dn] = chi2test(b, w * s, w * d, w ** 2 * d * (1 - d), threshold)
            t['c_' + dn]['power'], t['c_' + dn]['noncentrality'] = power(b, w, pg, d, threshold)
        t['a'] = chi2test(b, w * wf * s, w * pt, w ** 2 * pt * (pt / pg - pt), threshold)
        for k, x in wfAll.items():
            t[k] = chi2test(ball, wAll * x, wAll, wAll ** 2 * vw, threshold)
            t[k]['gg_events'] = int((~qq).sum())
        t['a_shifted_join'] = chi2test(b, w * np.roll(wf, 1) * s, w * pt, w ** 2 * pt * (pt / pg - pt), threshold)
        res['tests'][name] = t
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('events', 'm2', 'criterion', 'production', 'labels', 'projection', 'singlet'))
    ap.add_argument('args', nargs='+')
    ap.add_argument('--gg', action='store_true')
    ap.add_argument('--set', nargs='*', default=[])
    ap.add_argument('--projection', action='store_true')
    ap.add_argument('--group', nargs='*')
    ap.add_argument('--n', type=int)
    ap.add_argument('--counting', nargs='*', default=[])
    ap.add_argument('--tests', type=int, default=16)
    ap.add_argument('--planted', action='store_true')
    ap.add_argument('--pairs')
    ap.add_argument('--sigma-c', nargs='+')
    ap.add_argument('--sigma-qcd', nargs='+')
    ap.add_argument('--sigma-sm', nargs='+')
    ap.add_argument('--smset')
    ap.add_argument('--v3', nargs=2, default=[])
    a = ap.parse_intermixed_args()
    if a.mode in ('projection', 'singlet', 'criterion', 'production'):
        colourFlow.refuseOverwrite(a.args[1:] + (a.sigma_c or []) + (a.sigma_qcd or []) + (a.sigma_sm or []) + a.v3
                                   + [x for x in (a.pairs, a.smset) if x], a.args[:1])
    if a.mode == 'events':
        os.makedirs(a.args[0], exist_ok=True)
        events(os.path.join(a.args[0], 'events.npz'), a.args[1:])
    elif a.mode == 'm2':
        m2(*a.args[:4], a.gg, {k: float(v) for k, v in (x.split('=') for x in a.set)}, a.projection, a.group, a.n)
    elif a.mode == 'labels':
        r = labels(a.args[0], a.args[1:], a.planted)
        print('%s%s: %s' % (a.args[0], ' (planted)' if a.planted else '', r))
    elif a.mode == 'production':
        import glob
        import re
        out, tag, recdir, sidedir = a.args
        rx = re.compile(r'_(\d+)_lhe\.npz$')
        chunks = sorted(int(rx.search(f).group(1)) for f in glob.glob(os.path.join(recdir, '%s_*_lhe.npz' % tag)))
        sides = [os.path.join(sidedir, '%sF_%d_ids.npz' % (tag, c)) for c in chunks]
        missing = [c for c, f in zip(chunks, sides) if not os.path.exists(f)]
        if missing:
            raise SystemExit('chunks without a side record: %s' % missing)
        threshold = 0.01 / a.tests
        ev, side = productionEvents([os.path.join(recdir, '%s_%d_lhe.npz' % (tag, c)) for c in chunks], sides)
        r = {'threshold': threshold, 'sample': tag, 'chunks': len(chunks), **criterionTests(ev, side, threshold)}
        r['c_pass'] = all(t['c']['pass'] for t in r['tests'].values())
        r['ab_pass'] = all(t['a']['pass'] and t['b']['pass'] for t in r['tests'].values())
        with open(out, 'w') as fo:
            json.dump(r, fo, indent=1)
        print('%s: %d chunks, qq %d singlet %d written %.5f +- %.5f p_gen %.5f p_true %.5f w_max %.2f Neff loss qq '
              '%.4f all %.4f' % (tag, len(chunks), r['qq'], r['written_singlet'], r['share_written'],
                                 r['share_written_err'], r['share_p_gen'], r['share_p_true'], r['w_max'],
                                 r['neff_loss_qq'], r['neff_loss_all']))
        for b, t in r['tests'].items():
            print('    %-8s c %.3g  relation %.2g (power %.2f)  a %.3g  b %.3g  shifted %.2g' % (
                b, t['c']['prob'], t['c_relation']['prob'], t['c_relation']['power'], t['a']['prob'],
                t['b']['prob'], t['a_shifted_join']['prob']))
        print({k: r[k] for k in ('threshold', 'c_pass', 'ab_pass')})
    elif a.mode in ('projection', 'singlet'):
        r = singlet(a, a.args[1]) if a.mode == 'singlet' else projectionChecks(a.args[1])
        with open(a.args[0], 'w') as fo:
            json.dump(r, fo, indent=1)
        print(json.dumps(r, indent=1))
    else:
        threshold = 0.01 / a.tests
        out = {'threshold': threshold, 'sets': {}}
        for d in a.args[1:]:
            r = criterion(d, threshold)
            name = os.path.basename(os.path.normpath(d))
            r['counting'] = name in a.counting
            if r['counting']:
                r['power_ok'] = r['tests']['p_true']['c_relation']['power'] >= 0.9
            out['sets'][name] = r
        cs = [r for r in out['sets'].values() if r['counting']]
        out['implementation_ok'] = all(r['closure_pass'] for r in out['sets'].values())
        out['c_pass'] = all(t['c']['pass'] for r in cs for t in r['tests'].values())
        out['defects_fail'] = all(not t['c_relation']['pass'] and not t['c_swapped']['pass']
                                  for r in cs for t in [r['tests']['p_true']])
        out['ab_pass'] = all(t['a']['pass'] and t['b']['pass'] for r in out['sets'].values()
                             for t in r['tests'].values())
        out['gg_defect_fails'] = all(not t['b_gg_defect']['pass'] for r in out['sets'].values()
                                     for t in r['tests'].values() if 'b_gg_defect' in t)
        with open(a.args[0], 'w') as fo:
            json.dump(out, fo, indent=1)
        for n, r in out['sets'].items():
            print('%-10s %s qq %6d singlet %4d written %.5f +- %.5f p_gen %.5f p_true %.5f w_max %.2f '
                  'Neff loss qq %.4f all %.4f' % (n, 'count' if r['counting'] else 'info ', r['qq'],
                                                   r['written_singlet'], r['share_written'], r['share_written_err'],
                                                   r['share_p_gen'], r['share_p_true'], r['w_max'], r['neff_loss_qq'],
                                                   r['neff_loss_all']))
            for b, t in r['tests'].items():
                print('    %-8s c %.3g  relation %.2g (power %.2f)  swapped %.2g  a %.3g  b %.3g (%d gg)  '
                      'gg defect %.2g  shifted %.2g' % (
                          b, t['c']['prob'], t['c_relation']['prob'], t['c_relation']['power'],
                          t['c_swapped']['prob'], t['a']['prob'], t['b']['prob'], t['b']['gg_events'],
                          t['b_gg_defect']['prob'] if 'b_gg_defect' in t else np.nan, t['a_shifted_join']['prob']))
        print({k: out[k] for k in ('threshold', 'implementation_ok', 'c_pass', 'defects_fail', 'ab_pass',
                                   'gg_defect_fails')})


if __name__ == '__main__':
    main()
