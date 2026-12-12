"""Weight checks of production LHE files (planning/Vpol_shower_production_plan.md 4.5 "Weights"), with the planted
defects that each check must fail on. Every mode prints one JSON line per file (key 'worst': the largest deviation).

Environment: LCG_109 view (lhapdf, and the MadGraph standalone for 'eft'). Usage:
    python3 checkLheWeights.py syst <lhe> [--n N] [--every K] [--shift K] [--central-alphas] [--x-momenta]
        scale, PDF and alpha_s weights recomputed with LHAPDF (lheWeights.systematicsRatio), per kind;
        planted: --shift K (member m+K), --central-alphas (every member with the central alpha_s)
    python3 checkLheWeights.py hessian <lhe> [<lhe> ...] [--mg-log LOG] [--replica]
        PDF+alpha_s uncertainty of the summed weights per set: own formula (lheWeights.hessianUncertainty) against
        LHAPDF's PDFSet.uncertainty and against the summary MadGraph's systematics module printed for the same file
        (--mg-log, 3 digits); planted: --replica (the replica formula as "own")
    python3 checkLheWeights.py eft <lhe> <reweight card> [--n N] [--every K] [--wt WT] [--point c=v,...]
        [--swap A,B] [--out NPZ]
        stored <wgt> ratios against the MadGraph standalone (smeftStandalone.ratios) event by event, with the base
        point of the file (--point, e.g. ctGRe=1 for E1, whose card has the one hypothesis 'sm'); planted: --wt 1.32
        (physical top width in the standalone), --swap A,B (two hypothesis labels exchanged in the file)
"""
import argparse
import json
import re
import sys

import numpy as np

import lheWeights as lw
import smeftStandalone

SETS = ((325300, 103, 'NNPDF31_nnlo_as_0118_mc_hessian_pdfas'), (331600, 53, 'NNPDF40_nnlo_hessian_pdfas'),
        (93300, 43, 'PDF4LHC21_40_pdfas'))


def syst(a):
    import lhapdf
    lhapdf.setVerbosity(0)
    head, _, lhaid0, events = lw.readFile(a.lhe[0], a.n, a.every)
    meta = lw.headerWeights(head)
    pdfs = {}
    pdf = lambda i: pdfs.setdefault(i, pdfs.get(i) or lhapdf.mkPDF(i))
    central = pdf(lhaid0)
    worst = {}
    for wid, at in meta.items():
        if 'PDF' not in at or at.get('DYN_SCALE', '-1') != '-1':
            continue                      # EFT hypotheses; dynamical-scale weights are compared with MadGraph only
        lid = int(at['PDF'])
        kR, kF = float(at.get('MUR', 1)), float(at.get('MUF', 1))
        m = pdf(lid)
        kind = 'scale' if lid == lhaid0 and (kR, kF) != (1, 1) else m.set().name
        if a.shift:
            k = m.memberID + a.shift
            m = pdf(lid + a.shift if k < m.set().size else lid - a.shift)
        for ev in events:
            if wid not in ev['w']:
                continue
            want = lw.systematicsRatio(ev, m, central, kR, kF, alphasOf=central if a.central_alphas else None,
                                       xFrom='momenta' if a.x_momenta else 'pdfrwt')
            dev = abs(ev['w'][wid] / ev['xwgtup'] / want - 1)
            w = worst.setdefault(kind, [0, 0.0])
            w[0] += 1
            w[1] = max(w[1], dev)
    return {'events': len(events), 'kinds': {k: {'comparisons': n, 'max_dev': d} for k, (n, d) in worst.items()},
            'worst': max(d for _, d in worst.values())}


def mgSummary(path):
    """{set name: (up %, down %)} from the summary of MadGraph's systematics module (the generation set under
    'PDF variation'), relative to the original cross section."""
    out, orig = {}, None
    for line in open(path):
        m = re.match(r'#\s*original cross-section:\s*(\S+)', line)
        if m:
            orig = float(m.group(1))
        m = re.match(r'# PDF variation: \+(\S+)% -(\S+)%', line)
        if m:
            out['generation'] = (float(m.group(1)), float(m.group(2)))
        m = re.match(r'#PDF (\S+): \S+ \+(\S+)% -(\S+)%', line)
        if m:
            out[m.group(1)] = (float(m.group(2)), float(m.group(3)))
    return orig, out


def hessian(a):
    sums, sigma0, n = {}, 0.0, 0
    meta = None
    for fn in a.lhe:
        head, _, lhaid0, events = lw.readFile(fn)
        meta = meta or lw.headerWeights(head)
        for ev in events:
            sigma0 += ev['xwgtup']
            n += 1
            for i, v in ev['w'].items():
                sums[i] = sums.get(i, 0.0) + v
    sigma0 /= n
    try:
        import lhapdf
        lhapdf.setVerbosity(0)
    except ImportError:
        lhapdf = None
    orig, mg = mgSummary(a.mg_log) if a.mg_log else (None, {})
    out, worst = {'events': n, 'sigma_pb': sigma0, 'sets': {}}, 0.0
    for lid, size, name in SETS:
        ids = lw.setMembers(meta, lid, size)
        vals = np.array([sums[i] / n if i else sigma0 for i in ids])
        own = lw.hessianUncertainty(vals)
        if a.replica:
            own['up'] = own['down'] = lw.replicaUncertainty(vals)
        rec = {'central': vals[0], 'own_up_%': 100 * own['up'] / sigma0, 'own_down_%': 100 * own['down'] / sigma0,
               'pdf_%': 100 * own['pdf'] / sigma0, 'as_up_%': 100 * own['as_up'] / sigma0,
               'as_down_%': 100 * own['as_down'] / sigma0}
        if lhapdf is not None:
            u = lhapdf.getPDFSet(name).uncertainty(list(vals))
            rec.update(lhapdf_up_rel_dev=own['up'] / u.errplus - 1, lhapdf_down_rel_dev=own['down'] / u.errminus - 1)
            worst = max(worst, abs(rec['lhapdf_up_rel_dev']), abs(rec['lhapdf_down_rel_dev']))
        key = 'generation' if lid == 325300 else name
        if key in mg:
            # MadGraph prints 3 significant digits, relative to its original cross section
            up, dn = mg[key]
            half = lambda x: 0.5 * 10 ** (np.floor(np.log10(x)) - 2) * (1 + 1e-6)
            rec.update(mg_up_pct=up, mg_down_pct=dn, mg_orig_pb=orig,
                       mg_up_diff=rec['own_up_%'] - up, mg_down_diff=rec['own_down_%'] - dn,
                       mg_digits_ok=bool(abs(rec['own_up_%'] - up) <= half(up) and
                                         abs(rec['own_down_%'] - dn) <= half(dn)))
        out['sets'][name] = rec
    out['worst'] = worst
    out['mg_all_ok'] = all(r.get('mg_digits_ok', True) for r in out['sets'].values()) if mg else None
    return out


def eft(a):
    hyps = smeftStandalone.readCard(a.card)
    ids = [h[0] for h in hyps]
    base = {kv.split('=')[0]: float(kv.split('=')[1]) for kv in a.point.split(',') if kv}
    events = smeftStandalone.readEvents(a.lhe[0], ids, a.n, a.every)
    stored = np.array([e[3] for e in events])
    if a.swap:
        i, j = (ids.index(x) for x in a.swap.split(','))
        stored[:, [i, j]] = stored[:, [j, i]]
    ref, cpu = smeftStandalone.ratios(events, hyps, base, a.wt)
    per, worst = lw.compareRatios(stored, ref)
    if a.out:
        np.savez(a.out, ids=np.array(ids), ratio=ref, stored=stored, lheEvent=np.array([e[4] for e in events]))
    return {'events': len(events), 'hypotheses': len(ids), 'worst': worst,
            'hypotheses_above_1e-6': int(np.sum(per > 1e-6)), 'ms_per_event_hypothesis':
            1e3 * float(np.mean(cpu[1:] if len(cpu) > 1 else cpu)) / max(len(events), 1),
            'stored_range': [float(np.nanmin(stored)), float(np.nanmax(stored))]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('syst', 'hessian', 'eft'))
    ap.add_argument('lhe', nargs='+')
    ap.add_argument('--n', type=int)
    ap.add_argument('--every', type=int, default=1)
    ap.add_argument('--shift', type=int, default=0)
    ap.add_argument('--central-alphas', action='store_true')
    ap.add_argument('--x-momenta', action='store_true')
    ap.add_argument('--mg-log')
    ap.add_argument('--replica', action='store_true')
    ap.add_argument('--wt', type=float, default=1e-6)
    ap.add_argument('--point', default='')
    ap.add_argument('--swap')
    ap.add_argument('--out')
    a = ap.parse_args()
    if a.mode == 'eft':
        a.card = a.lhe.pop()
    res = {'syst': syst, 'hessian': hessian, 'eft': eft}[a.mode](a)
    res.update(mode=a.mode, files=a.lhe, argv=sys.argv[2:])
    print(json.dumps(res, default=float))


if __name__ == '__main__':
    main()
