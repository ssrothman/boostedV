"""Result file of the Herwig dipole study (planning/shower_production/herwig_dipole.md): the recoil-map tests and the
top-frame rho_00 changes (WP1, WP2) from recoilRead.py events outputs, the decomposition of the estimator shifts
(WP3) from pairBenchmark.py outputs, and the lost-event, empty-truth and identity checks of the shower files (WP4).

    python3 herwigDipoleSummary.py --name herwigdipole \\
        --rr H1=rr_t1H1.npz H0=rr_t1H0.npz P0=rr_t1P0.npz TMPL=rr_tmpl0.npz,...,rr_tmpl9.npz --fold H1:TMPL \\
        --pb H1=pb_t1H1.json H0=pb_t1H0.json H1kept=... --recombine H1all=H1kept,H1changed \\
        --ids H1kept=ids_t1H1_kept.npz ... --id-check H1 t1H1 6 H1kept H1changed \\
        --lost t1H1 t1H0 --imbalance t1H1 t1H0 --herwig-log <log> --identity <regenerated.root> <production.root>
    python3 herwigDipoleSummary.py --name herwigdipole_v3 --base result_herwigdipole_v2.json \
        --azimuth selH1=az_sel_t1H1.json ...

Inputs:
- --rr LABEL=npz[,npz...]: recoilRead.py events outputs (parts of one sample pooled).
- --fold A:B: A reweighted to B's distribution of (pT(W_lep), tilt), (pT(W_lep), cos^2 theta(i)) and all three, and
  B to A's.
- --pb LABEL=json: pairBenchmark.py --out, one variation against the nominal.
- --recombine ALL=A,B,...: category runs whose jet-fraction-weighted sum of terms is compared with ALL's, and the
  planted equal-weight sum.
- --ids LABEL=npz: the category id files of recoilRead.py ids (their sizes are recorded).
- --id-check RR SAMPLE CHUNK KEPT CHANGED: the ids of chunk CHUNK in the id files KEPT and CHANGED (--ids labels)
  against 100000 CHUNK + lheIndex of the shower file's row, with the category recomputed from --rr RR's lab angles.
  A row-based mapping would fail.
- --lost SAMPLE ...: the LHE events without a tt row (records): their hard-process rho_00 (hadronic W, lab) against
  all events, the bias of the kept sample with its sigma, and the share of tt rows whose event differs from lheId.
- --imbalance SAMPLE ...: production shower files <dir>/<SAMPLE>/<SAMPLE>_<chunk>_0.root, chunks 0..--chunks-1, over
  xrootd.
- --herwig-log FILE: the exception summary and the "Too many tries" lines of a Herwig run log.
- --identity A B (repeatable): two shower files compared event by event (lheIndex, Part_pt, Part_pdgId, Truth_px).
- --base RESULT: start from an earlier result file of this script (its content kept, its meta under meta.base).
- --azimuth LABEL=json: azimuthTests.py outputs, stored as they are under 'azimuth'.

Output: result_<name>.json through anResults.writeResult (VPOL_RESULTS, default the working directory); meta holds the
command. Per --rr sample and side (lep: all events; had: the window 200-450 GeV, |eta| < 2.4):
- the fractions that follow the dipole map or the pure boost, keep cos theta*, the lab angle or the Gram matrix;
- the top-frame rho_00 (ii) - (i): actual, with the dipole rule, its production and decay parts, and on floor events
  (b did not radiate, Gram kept there too);
- the lab change;
- per LHE pT(W_lep) bin, the production part, the tilt model and the tilt rms;
- level-(i) rho_00 and masses.

Also the folds; per --pb run the terms (selection, decay angles, response, total) of rho_00 with sigma from the
replicas; and the WP4 counts. Every value is [mean, standard error] or a count.

Environment: mambaforge dev (records over xrootd for --lost; uproot for --imbalance, --identity, --id-check).
"""
import argparse
import json
import os
import re
import sys

import numpy as np

import recoilMaps as rm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'notes', 'Vpol_tt_semi_AN', 'scripts'))
SHOWER = 'root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261212_vpolshower'
NOM = 'one-point, jet axis (nominal)'
HP, SH = 'truth set: hard-process harmonics', 'truth set: shower harmonics'
TIGHT = 1e-5
PT_EDGES = np.array([0, 50, 100, 180, 300, 1e9])
C2_EDGES = np.linspace(0, 1, 6)


def pool(spec):
    lab, files = spec.split('=')
    parts = [np.load(f) for f in files.split(',')]
    keys = [k for k in parts[0].files if k.startswith(('lep_', 'had_', 'cosphi')) or k == 'event']
    d = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    return lab, files.split(','), {k: v if k == 'event' else v.astype(np.float64) for k, v in d.items()}


def ms(x):
    return [float(x.mean()), float(x.std() / np.sqrt(len(x)))]


def drho(c2, c1):
    return -5 * (c2 ** 2 - c1 ** 2)


def tiltModel(c1, tilt):
    """First order in the production tilt: (rho_00(i) - 1/3)(<P2(cos tilt)> - 1)."""
    return float(((2 - 5 * c1 ** 2).mean() - 1 / 3) * (np.mean(1.5 * np.cos(tilt) ** 2 - 0.5) - 1))


def side(d, s):
    n = len(d['lep_c1'])
    sel = np.ones(n, bool) if s == 'lep' else ((d['had_ptW1'] >= 200) & (d['had_ptW1'] < 450) &
                                               (np.abs(d['had_etaW1']) < 2.4))
    g = lambda k: d[s + '_' + k][sel]  # noqa: E731
    c1, c2 = g('c1'), g('c2')
    tot, prod, dD = drho(c2, c1), drho(g('cProd'), c1), drho(g('cD'), c1)
    fD = g('resD') < TIGHT
    mb = g('mbX')
    floor = np.quantile(mb, 0.01)
    fl = np.abs(mb - floor) < 0.01
    gram = g('gram') < TIGHT
    out = {'events': int(sel.sum()), 'followsD': float(fD.mean()), 'followsB': float((g('resB') < TIGHT).mean()),
           'keepsCosTheta': float((np.abs(c2 - c1) < TIGHT).mean()),
           'keepsLabAngle': float((np.abs(g('cLab2') - g('cLab1')) < TIGHT).mean()),
           'gramKept': float(gram.mean()),
           'azimuthOnD': float((np.abs(g('dphiPred'))[fD] < TIGHT).mean()) if fD.any() else None,
           'plantedDKeepsCosTheta': float((np.abs(g('cD') - c1) < TIGHT).mean()),
           'plantedBKeepsCosTheta': float((np.abs(g('cB') - c1) < TIGHT).mean()),
           'topFrame': {'actual': ms(tot), 'dipoleRule': ms(dD), 'actualMinusDipoleRule': float((tot - dD).mean()),
                        'production': ms(prod), 'decay': ms(tot - prod)},
           'lab': ms(drho(g('cLab2'), g('cLab1'))),
           'floor': {'mass': float(floor), 'share': float(fl.mean()), 'total': ms(tot[fl]),
                     'production': ms(prod[fl]), 'decay': ms((tot - prod)[fl]), 'gramKept': float(gram[fl].mean()),
                     'gramKeptOffFloor': float(gram[~fl].mean()),
                     'firstWPartitionD': float((g('WfRes')[fl] < TIGHT).mean()),
                     'firstWPartitionB': float((g('WfResB')[fl] < TIGHT).mean())}}
    if s == 'had':
        dth = np.abs(g('dthLab'))
        ch = np.abs(g('cLab2') - g('cLab1')) >= TIGHT
        if ch.any():
            out['labAngleChange'] = {q: float(np.quantile(dth[ch], v)) for q, v in
                                     (('median', 0.5), ('q90', 0.9), ('q99', 0.99), ('max', 1.0))}
    if s == 'lep':
        bins = []
        for lo, hi in zip(PT_EDGES[:-1], PT_EDGES[1:]):
            b = (g('ptW1') >= lo) & (g('ptW1') < hi)
            bins.append({'ptW': [float(lo), float(hi)], 'share': float(b.mean()), 'total': ms(tot[b]),
                         'production': ms(prod[b]), 'model': tiltModel(c1[b], g('tilt')[b]),
                         'tiltRms': float(np.sqrt(np.mean(g('tilt')[b] ** 2)))})
        r1 = 2 - 5 * c1 ** 2
        out.update(bins=bins, model=tiltModel(c1, g('tilt')), tiltRms=float(np.sqrt(np.mean(g('tilt') ** 2))),
                   topRecoilMedian=float(np.median(g('dtop'))), levelI={
                       'rho00': ms(r1), 'mt': float(g('mt1').mean()), 'mW': float(g('mW1').mean())})
    return out


def fold(a, b):
    """a reweighted to b's distribution in (pT(W_lep), tilt), (pT(W_lep), cos^2 theta(i)) and all three; the tilt
    edges are b's 5-95% quantiles in steps of 5%."""
    tE = np.r_[0, np.quantile(b['lep_tilt'], np.linspace(0.05, 0.95, 19)), 1e9]
    out = {}
    for what, names, edges in (('pT, tilt', ('lep_ptW1', 'lep_tilt'), (PT_EDGES, tE)),
                               ('pT, cos2(i)', ('lep_ptW1', 'c2'), (PT_EDGES, C2_EDGES)),
                               ('pT, tilt, cos2(i)', ('lep_ptW1', 'lep_tilt', 'c2'), (PT_EDGES, tE, C2_EDGES))):
        val = lambda d: [d['lep_c1'] ** 2 if k == 'c2' else d[k] for k in names]  # noqa: E731
        ca, n = rm.cellIndex(val(a), edges)
        cb, _ = rm.cellIndex(val(b), edges)
        out[what] = {k: list(rm.reweightedMean(drho(a[key], a['lep_c1']), ca, cb, n))
                     for k, key in (('total', 'lep_c2'), ('production', 'lep_cProd'))}
    return out


def terms(path):
    with open(path) as f:
        a = json.load(f)
    v = list(a[NOM]['shift'])[0]
    r = {k: np.array(a[k]['replicas'][v])[:, 0] for k in (NOM, HP, SH)}
    s = {k: a[k]['shift'][v]['rho_00'] for k in (NOM, HP, SH)}
    t = {'selection': (s[HP], r[HP]), 'decayAngles': (s[SH] - s[HP], r[SH] - r[HP]),
         'response': (s[NOM] - s[SH], r[NOM] - r[SH]), 'total': (s[NOM], r[NOM])}
    return {'variation': v, 'jets': a[NOM]['jets'], 'replicas': len(r[NOM]), 'events': a['_events'][v],
            'terms': {k: [float(x), float(rr.std(ddof=1))] for k, (x, rr) in t.items()}}


def recombine(pb, spec):
    al, parts = spec.split('=')
    parts = parts.split(',')
    n = np.array([pb[p]['jets'] for p in parts], float)
    out = {}
    for lab, w in (('jetFractions', n / n.sum()), ('plantedEqualWeights', np.full(len(parts), 1 / len(parts)))):
        out[lab] = {k: float(sum(wi * pb[p]['terms'][k][0] for wi, p in zip(w, parts))) for k in pb[al]['terms']}
    out['all'] = {k: v[0] for k, v in pb[al]['terms'].items()}
    out['parts'] = parts
    return out


def idCheck(d, sample, chunk, kept, changed, base):
    import uproot
    li = uproot.open('%s/%s/%s_%d_0.root' % (base, sample, sample, chunk))['Events'].arrays(
        ['lheIndex'], library='np')['lheIndex']
    s = d['event'] // 100000 == chunk
    rows = d['event'][s] % 100000
    ch = np.abs(d['had_cLab2'][s] - d['had_cLab1'][s]) >= TIGHT
    lo, hi = chunk * 100000, (chunk + 1) * 100000
    out = {'chunk': chunk, 'events': int(s.sum())}
    for name, ids, sel in (('kept', kept, ~ch), ('changed', changed, ch)):
        have = ids[(ids >= lo) & (ids < hi)]
        want = np.sort(lo + li[rows[sel]].astype(np.int64))
        rowBased = np.sort(lo + rows[sel].astype(np.int64))
        out[name] = {'n': int(len(want)), 'equal': bool(np.array_equal(have, want)),
                     'rowBasedDiffers': float(1 - np.isin(rowBased, have).mean())}
    return out


def lost(sample):
    import lheTruth
    import records as rec
    from bvana import kinematics, spin
    lhe = rec.readNpz(sample + '_lhe.npz', ['%s_%s' % (p, c) for p in ('Wh', 'Wh_f') for c in ('E', 'px', 'py', 'pz')]
                      + ['lheChunk', 'lheEvent'])
    tt = rec.readNpz(sample + '_tt.npz', ['event', 'lheId'])
    kept = np.isin(lheTruth.eventIds(lhe), tt['lheId'])
    th, ph = spin.helicityAnglesP4(lheTruth.p4(lhe, 'Wh'), lheTruth.p4(lhe, 'Wh_f'))
    pt, eta, _, _ = kinematics.ptEtaPhiM(lheTruth.p4(lhe, 'Wh'))
    win = (pt >= rec.PT_RANGE[0]) & (pt < rec.PT_RANGE[1]) & (np.abs(eta) < 2.4)
    out = {'lhe': int(len(kept)), 'lost': int((~kept).sum()), 'ttRows': int(len(tt['event'])),
           'eventNotLheId': float(np.mean(tt['event'] != tt['lheId']))}
    for reg, s in (('all', np.ones(len(kept), bool)), ('window', win)):
        e = 2 - 5 * np.cos(th[s]) ** 2
        k = kept[s]
        bias = e[k].mean() - e.mean()
        sig = (~k).sum() / len(k) * e[~k].std() / np.sqrt((~k).sum())
        out[reg] = {'n': int(len(k)), 'nLost': int((~k).sum()), 'keptMinusAll': [float(bias), float(sig)],
                    'bound': float(abs(bias) + 2 * sig)}
    return out


def imbalance(sample, chunks, base):
    import uproot
    cols, rows, unread = ('lheIndex', 'momImbalance', 'nTruth'), [], []
    for c in range(chunks):
        try:
            a = uproot.open('%s/%s/%s_%d_0.root' % (base, sample, sample, c))['Events'].arrays(cols, library='np')
        except (OSError, KeyError):
            unread.append(c)
            continue
        rows.append(np.c_[np.full(len(a['lheIndex']), c), np.arange(len(a['lheIndex'])), a['lheIndex'],
                          a['momImbalance'], a['nTruth']])
    x = np.concatenate(rows)
    flag, empty = x[:, 3] > 1, x[:, 4] == 0
    return {'events': len(x), 'imbalanceAbove1GeV': int(flag.sum()), 'emptyTruth': int(empty.sum()),
            'both': int((flag & empty).sum()), 'chunksWithFlag': int(len(np.unique(x[flag, 0]))),
            'unreadChunks': unread,
            'flagged': [{'chunk': int(r[0]), 'row': int(r[1]), 'lheIndex': int(r[2]), 'momImbalance': float(r[3])}
                        for r in x[flag]]}


def herwigLog(path):
    text = open(path, errors='replace').read()
    return {'file': path,
            'exceptions': {m.group(1): int(m.group(2)) for m in
                           re.finditer(r'ThePEG::Exception (\w+) \((\d+) times\)', text)},
            'tooManyTries': sorted(set(re.findall(r'Too many tries \d+\s*to generate decay of (\S+)', text)))}


def identity(pa, pb_):
    import uproot
    cols = ['lheIndex', 'Part_pt', 'Part_pdgId', 'Truth_px']
    a, b = (uproot.open(p)['Events'].arrays(cols, library='np') for p in (pa, pb_))
    n = min(len(a['lheIndex']), len(b['lheIndex']))
    same = sum(all(np.array_equal(a[k][i], b[k][i]) for k in cols[1:]) for i in range(n))
    return {'files': [pa, pb_], 'events': [len(a['lheIndex']), len(b['lheIndex'])], 'identical': int(same),
            'lheIndexEqual': bool(np.array_equal(a['lheIndex'], b['lheIndex']))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', required=True)
    ap.add_argument('--rr', nargs='*', default=[])
    ap.add_argument('--fold', nargs='*', default=[], metavar='A:B')
    ap.add_argument('--pb', nargs='*', default=[])
    ap.add_argument('--recombine', nargs='*', default=[], metavar='ALL=A,B')
    ap.add_argument('--ids', nargs='*', default=[])
    ap.add_argument('--id-check', nargs=5, default=None, metavar=('RR', 'SAMPLE', 'CHUNK', 'KEPT', 'CHANGED'))
    ap.add_argument('--lost', nargs='*', default=[])
    ap.add_argument('--imbalance', nargs='*', default=[])
    ap.add_argument('--chunks', type=int, default=995)
    ap.add_argument('--shower-dir', default=SHOWER)
    ap.add_argument('--herwig-log')
    ap.add_argument('--identity', nargs=2, action='append', default=[])
    ap.add_argument('--base')
    ap.add_argument('--azimuth', nargs='*', default=[])
    a = ap.parse_args()
    R = {'maps': {}, 'folds': {}, 'decomposition': {}, 'recombination': {}, 'ids': {}, 'lost': {}, 'imbalance': {},
         'identity': []}
    if a.base:
        with open(a.base) as f:
            R.update(json.load(f))
        R['meta'] = {'base': dict(R['meta'], file=a.base)}
    R.setdefault('meta', {}).update(script=os.path.basename(__file__),
                                    study='planning/shower_production/herwig_dipole.md', command=' '.join(sys.argv))
    for spec in a.azimuth:
        lab, path = spec.split('=')
        with open(path) as f:
            R.setdefault('azimuth', {})[lab] = dict(json.load(f), file=path)
    print(R['meta']['command'], file=sys.stderr)
    data = {}
    for spec in a.rr:
        lab, files, d = pool(spec)
        data[lab] = d
        R['maps'][lab] = {'files': files, 'lep': side(d, 'lep'), 'had': side(d, 'had'),
                          'cosPhi': ms(d['cosphi2'] - d['cosphi1'])}
        print('%s: %d events' % (lab, len(d['lep_c1'])), file=sys.stderr)
    for spec in a.fold:
        x, y = spec.split(':')
        R['folds']['%s to %s' % (x, y)] = fold(data[x], data[y])
        R['folds']['%s to %s' % (y, x)] = fold(data[y], data[x])
    for spec in a.pb:
        lab, path = spec.split('=')
        R['decomposition'][lab] = dict(terms(path), file=path)
    for spec in a.recombine:
        R['recombination'][spec] = recombine(R['decomposition'], spec)
    ids = {}
    for spec in a.ids:
        lab, path = spec.split('=')
        ids[lab] = np.load(path)['lheId']
        R['ids'][lab] = {'file': path, 'n': int(len(ids[lab]))}
    if a.id_check:
        rr, sample, chunk, kept, changed = a.id_check
        R['idCheck'] = idCheck(data[rr], sample, int(chunk), ids[kept], ids[changed], a.shower_dir)
    for s in a.lost:
        R['lost'][s] = lost(s)
        print('lost %s done' % s, file=sys.stderr)
    for s in a.imbalance:
        R['imbalance'][s] = imbalance(s, a.chunks, a.shower_dir)
    if a.herwig_log:
        R['herwigLog'] = herwigLog(a.herwig_log)
    for pa, pb_ in a.identity:
        R['identity'].append(identity(pa, pb_))
    import anResults
    print(anResults.writeResult(a.name, R))


if __name__ == '__main__':
    main()
