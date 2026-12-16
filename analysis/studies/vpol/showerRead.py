"""Step-1 read of the shower production (planning/shower_production/step1_read.md): the quantities that pairBenchmark.py
does not give.

    python3 showerRead.py files <out.npz> <shower.root> ... [--groups fsrdefhi fsrdeflo]
        Per event of the shower files: the LHE id, w_LHE, nch (showerval.wConeCharged: charged particles within
        Delta R 0.8 of the hadronic W's last copy), the ratios of the shower-weight groups `--groups` present in the
        file; per soft side (showerval.softEvents): |Delta cos theta*| between levels (i) and (ii), hadronic or
        leptonic, the event id. Events with an empty truth record are counted and left out.
    python3 showerRead.py truth <out.json> <sample> --nominal <nominal> [--nboot N]
        All tt l+jets events, no selection, from the tt and LHE records joined by id (lheTruth.join): the even
        density-matrix parameters (records.truthEven) of the W decays at level (i) (LHE) and (ii) (after the
        shower) for: the hadronic W in the lab helicity frame and in the top frame, all events and LHE pT(W_had) in
        records.PT_RANGE with |eta| < 2.4; the leptonic W in the top frame and in the lab helicity frame, all events
        and LHE pT(W_lep) > 180 GeV.
        Per region: level (ii) - (i) of the sample and of the nominal, and (ii) of the sample - (ii) of the nominal,
        each with its paired Poisson-bootstrap sigma (records.shiftWithError with fit=truthEven; the counts per LHE
        event shared by every quantity: seed 23, ids = rows of the nominal's LHE record). Weighted by the records'
        event weights; with --unweighted, unit weights (the convention of showerHelicity.py).
    python3 showerRead.py report-files <files.npz> ... --nominal-tag t1P0
        The tables of nch and of the soft sides, from the outputs of `files` (sample = the file-name stem before the
        last '_<job>').

Environment: coffea container or mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol); shower files
and records read over xrootd (records: VPOL_EOS, records.py).
"""
import argparse
import json
import os
import re
import sys

import numpy as np

import lheTruth
import records as rec
import showerio
from bvana import kinematics, spin


# ---- files: one pass over the shower files

def filesPass(paths, groups):
    import awkward as ak
    import showerio as sio
    import showerval as sv
    out = {k: [] for k in ('id', 'w', 'nch', 'ps', 'chunk')}
    soft = {k: [] for k in ('id', 'dcos', 'had', 'side')}
    meta = {'files': [], 'emptyTruth': 0, 'events': 0, 'softSides': [0, 0], 'sides': 0}
    for p in paths:
        ev = sio.events(p)
        meta['events'] += len(ev)
        names = sio.meta(p)[0]['psWeightNames']
        names = names.split(',') if isinstance(names, str) else list(names)
        full = ak.to_numpy(ak.num(ev.Truth_role)) > 0
        meta['emptyTruth'] += int((~full).sum())
        ev = ev[full]
        ids = sio.eventIds(ev)
        out['id'].append(ids)
        out['w'].append(ak.to_numpy(ev.lheWeight).astype(np.float64))
        out['nch'].append(sv.wConeCharged(ev).astype(np.int32))
        ps = ak.to_numpy(ev.PSWeight).astype(np.float64) if any(g in names for g in groups) else None
        out['ps'].append(np.stack([ps[:, names.index(g)] if g in names else np.full(len(ev), np.nan) for g in groups],
                                  axis=1) if groups else np.zeros((len(ev), 0)))
        out['chunk'].append(ak.to_numpy(ev.lheChunk).astype(np.int32))
        s = sv.softEvents(ev)
        for side in (0, 1):
            dcos = s['dcos%d' % side]
            soft['dcos'].append(dcos)
            soft['had'].append(s['had%d' % side])
            soft['side'].append(np.full(len(dcos), side, np.int8))
            soft['id'].append(ids[s['index%d' % side]])
            meta['softSides'][side] += len(dcos)
        meta['sides'] += 2 * len(ev)
        meta['files'].append(os.path.basename(p))
    d = {k: np.concatenate(v) for k, v in out.items()}
    d.update({'soft_' + k: np.concatenate(v) for k, v in soft.items()})
    d['groups'] = np.array(groups)
    d['meta'] = np.array(json.dumps(meta))
    return d


# ---- truth: all events, levels (i) and (ii), from the records

TT_COLS = ['event', 'lheId', 'weight'] + ['%s_%s' % (p, c) for p in ('Wh', 'Wl', 'th', 'tl')
                                          for c in ('pt', 'eta', 'phi', 'mass')] + \
    ['%s_d1%s' % (p, c) for p in ('Wh', 'Wl') for c in ('Pt', 'Eta', 'Phi', 'Mass')]


def eventAngles(sample):
    """Per event of the sample (rows of its tt record joined to its LHE record): the LHE row, the weight, and the
    (theta, phi) of each (W, frame, level), with the LHE pT and eta of both W."""
    tt = rec.readNpz(sample + '_tt.npz', TT_COLS)
    lhe = rec.loadLHE(sample)
    iL, iT = lheTruth.join(lhe, tt)
    g = {k: v[iT].astype(np.float64) for k, v in tt.items() if k not in ('event', 'lheId')}
    P2 = lambda pre: rec.p4(g, pre)
    L = lambda name: lheTruth.p4(lhe, name)[:, iL].astype(np.float64)
    W1h, f1h, t1h, W1l, f1l, t1l = L('Wh'), L('Wh_f'), L('th'), L('Wl'), L('Wl_f'), L('tl')
    W2h, f2h, t2h, W2l, f2l, t2l = P2('Wh_'), P2('Wh_d1'), P2('th_'), P2('Wl_'), P2('Wl_d1'), P2('tl_')
    out = {'lheRow': iL, 'w': rec.weights(sample, len(iT), tt['weight'][iT])}
    for lev, (Wh, fh, th, Wl, fl, tl) in (('i', (W1h, f1h, t1h, W1l, f1l, t1l)), ('ii', (W2h, f2h, t2h, W2l, f2l, t2l))):
        out['had_lab_' + lev] = np.array(spin.helicityAnglesP4(Wh, fh))
        out['had_top_' + lev] = np.array(spin.helicityAnglesP4(Wh, fh, th))
        out['lep_top_' + lev] = np.array(spin.helicityAnglesP4(Wl, fl, tl))
        out['lep_lab_' + lev] = np.array(spin.helicityAnglesP4(Wl, fl))
    out['ptWh'], out['etaWh'], _, _ = kinematics.ptEtaPhiM(W1h)
    out['ptWl'], _, _, _ = kinematics.ptEtaPhiM(W1l)
    return out


REGIONS = {
    'had_lab': {'all': lambda e: np.ones(len(e['w']), bool),
                'pt200-450': lambda e: (e['ptWh'] >= rec.PT_RANGE[0]) & (e['ptWh'] < rec.PT_RANGE[1]) &
                (np.abs(e['etaWh']) < 2.4)},
    'lep_top': {'all': lambda e: np.ones(len(e['w']), bool), 'ptWl>180': lambda e: e['ptWl'] > 180}}
REGIONS['had_top'] = REGIONS['had_lab']
REGIONS['lep_lab'] = REGIONS['lep_top']


def truthShift(a, ka, xa, b, kb, xb, nIds, nboot):
    """records.shiftWithError with fit=truthEven of the angles xb at rows kb of b against xa at rows ka of a; the
    pairing check uses the hadronic-W LHE angles of each row."""
    da = {'thetaStar': a['had_lab_i'][0], 'phiStar': a['had_lab_i'][1], 'w': a['w']}
    db = {'thetaStar': b['had_lab_i'][0], 'phiStar': b['had_lab_i'][1], 'w': b['w']}
    sh, er, _ = rec.shiftWithError(da, ka, spin.testFunctions(*xa[:, ka]), None, db, kb,
                                   spin.testFunctions(*xb[:, kb]), nboot=nboot, rng=np.random.default_rng(23),
                                   ids=(a['lheRow'], b['lheRow']), nIds=nIds, fit=rec.truthEvenOfMoments)
    return dict(zip(('rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D'), sh.tolist())), \
        dict(zip(('rho_00', 'Re_rho_pm', 'Im_rho_pm', 'Re_D', 'Im_D'), er.tolist()))


def truth(a):
    nom = eventAngles(a.nominal)
    smp = nom if a.sample == a.nominal else eventAngles(a.sample)
    if a.sample != a.nominal:
        m = rec.lheMap(a.sample, a.nominal)
        if m is not None:
            smp['lheRow'] = m[smp['lheRow']]
    # plan 4.5: events present in one sample only leave both
    kn, ks, c = showerio.commonEvents(nom['lheRow'], smp['lheRow'])
    counts = {'common': c['common'], 'nominalOnly': c['onlyNominal'], 'sampleOnly': c['onlyVariation']}
    nom = {k: v[..., kn] for k, v in nom.items()}
    smp = nom if a.sample == a.nominal else {k: v[..., ks] for k, v in smp.items()}
    if a.unweighted:
        nom['w'], smp['w'] = np.ones(len(nom['w'])), np.ones(len(smp['w']))
    nIds = len(rec.readNpz(a.nominal + '_lhe.npz', ['weight'])['weight'])
    out = {'sample': a.sample, 'nominal': a.nominal, 'events': counts, 'weighted': not a.unweighted,
           'nboot': a.nboot, 'rows': {}}
    print('events:', counts)
    for wf, regions in REGIONS.items():
        for reg, sel in regions.items():
            ks, kn = sel(smp), sel(nom)
            row = {'events': int(ks.sum())}
            for lab, (x, kx, y, ky, dx, dy) in {
                    'sample ii - i': (smp[wf + '_i'], ks, smp[wf + '_ii'], ks, smp, smp),
                    'nominal ii - i': (nom[wf + '_i'], kn, nom[wf + '_ii'], kn, nom, nom),
                    'ii: sample - nominal': (nom[wf + '_ii'], kn, smp[wf + '_ii'], ks, nom, smp),
                    'i: sample - nominal': (nom[wf + '_i'], kn, smp[wf + '_i'], ks, nom, smp)}.items():
                sh, er = truthShift(dx, kx, x, dy, ky, y, nIds, a.nboot)
                row[lab] = {'shift': sh, 'sigma': er}
            row['level i'] = rec.truthEven(smp[wf + '_i'][:, ks], smp['w'][ks]).tolist()
            out['rows']['%s %s' % (wf, reg)] = row
            r = row
            print('%-20s %9d | ii-i %+.5f +- %.5f | nominal ii-i %+.5f +- %.5f | ii vs nominal %+.5f +- %.5f | '
                  'i vs nominal %+.6f' % ('%s %s' % (wf, reg), r['events'], r['sample ii - i']['shift']['rho_00'],
                                          r['sample ii - i']['sigma']['rho_00'],
                                          r['nominal ii - i']['shift']['rho_00'], r['nominal ii - i']['sigma']['rho_00'],
                                          r['ii: sample - nominal']['shift']['rho_00'],
                                          r['ii: sample - nominal']['sigma']['rho_00'],
                                          r['i: sample - nominal']['shift']['rho_00']))
    with open(a.out, 'w') as f:
        json.dump(out, f, indent=1)


# ---- report of the files outputs

MAX_UNPAIRED = 0.002     # Herwig passes over about 1 event in 4000, H1 also has 1.2e-5 with an empty truth record

def sampleOf(path):
    return re.sub(r'_\d+$', '', os.path.basename(path)[:-len('.npz')])


def loadFiles(paths):
    by = {}
    for p in paths:
        with np.load(p) as f:
            d = {k: f[k] for k in f.files}
        s = sampleOf(p)
        by.setdefault(s, []).append(d)
    out = {}
    for s, parts in by.items():
        out[s] = {k: np.concatenate([p[k] for p in parts]) for k in parts[0] if k not in ('groups', 'meta')}
        out[s]['groups'] = list(parts[0]['groups'])
        out[s]['meta'] = [json.loads(str(p['meta'])) for p in parts]
    return out


def reportFiles(a):
    data = loadFiles(a.files)
    nom = data[a.nominal_tag]
    print('nch (charged within Delta R 0.8 of the hadronic W): weighted mean, and the paired shift against %s on the '
          'same events' % a.nominal_tag)
    res = {'nch': {}, 'soft': {}}
    for s, d in sorted(data.items()):
        w = d['w']
        m = (w * d['nch']).sum() / w.sum()
        e = np.sqrt((w ** 2 * (d['nch'] - m) ** 2).sum()) / w.sum()
        row = {'events': len(w), 'mean': m, 'error': e}
        if s != a.nominal_tag:
            # on the LHE chunks both have, every id of either sample must be in the other, up to the events lost or
            # passed over (MAX_UNPAIRED)
            both = np.intersect1d(d['chunk'], nom['chunk'])
            ids, idn = d['id'][np.isin(d['chunk'], both)], nom['id'][np.isin(nom['chunk'], both)]
            unpaired = (len(np.setdiff1d(ids, idn)) / max(len(ids), 1), len(np.setdiff1d(idn, ids)) / max(len(idn), 1))
            if not len(both):
                raise ValueError('%s: no LHE chunk in common with %s' % (s, a.nominal_tag))
            if max(unpaired) > MAX_UNPAIRED:
                raise ValueError('%s: %.4f of its events not in %s, %.4f of those not in it: not the same events' % (
                    s, unpaired[0], a.nominal_tag, unpaired[1]))
            pm = rec.pairedPull(nom['nch'].astype(float), nom['id'], d['nch'].astype(float), d['id'], nom['w'])
            row['shift'], row['shiftError'], row['pairs'], row['unpaired'] = pm[0], pm[1], pm[3], unpaired
        print('  %-10s %8d events  nch %.3f +- %.3f%s' % (s, len(w), m, e, '' if s == a.nominal_tag else
                                                          '  shift %+.3f +- %.3f (%d pairs)' % (
                                                              row['shift'], row['shiftError'], row['pairs'])))
        for i, g in enumerate(d['groups']):
            r = d['ps'][:, i]
            if np.all(np.isnan(r)):
                continue
            wg = w * r
            mg = (wg * d['nch']).sum() / wg.sum()
            # paired: the group-weighted minus the nominal-weighted mean on the same events
            dd = (wg / wg.sum() - w / w.sum()) * (d['nch'] - m) * len(w)
            row['weight ' + g] = {'shift': mg - m, 'error': dd.std(ddof=1) / np.sqrt(len(w)),
                                  'NeffOverN': wg.sum() ** 2 / (wg ** 2).sum() / len(w)}
            print('      weight %-10s shift %+.3f +- %.3f (N_eff/N %.3f)' % (g, mg - m, row['weight ' + g]['error'],
                                                                         row['weight ' + g]['NeffOverN']))
        res['nch'][s] = row
    print('soft sides with |Delta cos theta*| > 1e-4 (levels i, ii; top frame)')
    for s, d in sorted(data.items()):
        sides = {}
        for kind, hmask in (('hadronic', d['soft_had']), ('leptonic', ~d['soft_had'])):
            n, k = int(hmask.sum()), int((d['soft_dcos'][hmask] > 1e-4).sum())
            sides[kind] = {'soft': n, 'above': k, 'rate': k / max(n, 1), 'error': np.sqrt(max(k, 1)) / max(n, 1)}
        chunk = d['soft_id'] // 100000
        hk = d['soft_had']
        uc = np.unique(chunk[hk])
        # homogeneity over chunks of the hadronic rate: chi2 of the counts against the pooled rate
        p = sides['hadronic']['rate']
        nc = np.array([(hk & (chunk == c)).sum() for c in uc])
        kc = np.array([(hk & (chunk == c) & (d['soft_dcos'] > 1e-4)).sum() for c in uc])
        chi2 = float(np.sum((kc - p * nc) ** 2 / np.maximum(p * nc * (1 - p), 1e-12))) if p > 0 else 0.0
        sides['hadronicChunks'] = {'chunks': len(uc), 'chi2': chi2}
        res['soft'][s] = sides
        print('  %-10s hadronic %6d / %8d = %.4f%% +- %.4f%%   leptonic %5d / %8d   (chunks %d, chi2 %.1f)' % (
            s, sides['hadronic']['above'], sides['hadronic']['soft'], 100 * sides['hadronic']['rate'],
            100 * sides['hadronic']['error'], sides['leptonic']['above'], sides['leptonic']['soft'], len(uc), chi2))
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(res, f, indent=1, default=float)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('files', 'truth', 'report-files'))
    ap.add_argument('args', nargs='+')
    ap.add_argument('--groups', nargs='*', default=['fsrdefhi', 'fsrdeflo'])
    ap.add_argument('--nominal')
    ap.add_argument('--nominal-tag', default='t1P0')
    ap.add_argument('--nboot', type=int, default=200)
    ap.add_argument('--unweighted', action='store_true')
    ap.add_argument('--out')
    a = ap.parse_intermixed_args()
    if a.mode == 'files':
        d = filesPass(a.args[1:], a.groups)
        np.savez_compressed(a.args[0], **d)
        m = json.loads(str(d['meta']))
        print('%d files, %d events (%d with empty truth, left out), soft sides %s of %d' % (
            len(m['files']), m['events'], m['emptyTruth'], m['softSides'], m['sides']), file=sys.stderr)
    elif a.mode == 'truth':
        a.out, a.sample = a.args
        truth(a)
    else:
        a.files = a.args
        reportFiles(a)


if __name__ == '__main__':
    main()
