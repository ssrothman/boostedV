#!/usr/bin/env python3
"""ZX_careful step 3 jet study: efficiency, purity, failure categories and resolution columns of the hadronic-boson jet selection
variants (ZX_careful_step3_plan.md, ZX_careful_step3d_plan.md) on the NANO of simulation/configs/ZX_careful_step3.yaml.

    python3 jetStudy.py --sample NAME --out PREFIX FILE [FILE ...] [--step 20000] [--max-events N]
    python3 jetStudy.py --list-variants

Writes PREFIX_counts.npz (weighted sums, see bvana/jetstudy.py: key `<level>|<variant>|<binvar>` -> [channel][field][bin][sumw, sumw2, n];
`dist|<var>` -> [channel][category][bin][sumw, sumw2]; `meta|nread`, `meta|overflow`), PREFIX_cols.npz (per-event columns of the matched
boson jets for the resolution study) and PREFIX_variants.json. Channels are 0 Zmumu, 1 Zee. Reco-level weights are
Generator_weight x Pileup_weight; gen-level weights Generator_weight. Condor driver: jetStudyCondor.py.
"""
import argparse
import json

import awkward as ak
import numpy as np

from bvana import jetstudy as js

CHANNELS = ['Zmumu', 'Zee']
N8, N4 = 12, 24
JET_COLS_RECO = ['pt', 'eta', 'phi', 'mass', 'jetId', 'nConstituents', 'jecPt', 'rawPt', 'msoftdrop', 'axisSoftDropMass', 'tau1', 'tau2',
                 'n2b1'] + ['axis%s%s' % (a, f) for a in js.AXES for f in ('Eta', 'Phi', 'Status')]
JET_COLS_GEN = ['pt', 'eta', 'phi', 'mass', 'nConstituents', 'rawPt', 'axisSoftDropMass']
GENV = ['found', 'pdgId', 'pt', 'eta', 'phi', 'mass', 'q1_pt', 'q1_eta', 'q1_phi', 'q2_pt', 'q2_eta', 'q2_phi', 'dRqq']


def branches():
    b = ['Generator_weight', 'Pileup_weight', 'PV_npvsGood']
    b += ['GenHadV_' + c for c in GENV]
    b += ['RecoJet_' + c for c in JET_COLS_RECO] + ['GenJet_' + c for c in JET_COLS_GEN]
    b += ['AK4Jet_pt', 'AK4Jet_eta', 'AK4Jet_phi', 'AK4Jet_jetId', 'GenAK4Jet_pt', 'GenAK4Jet_eta', 'GenAK4Jet_phi']
    for ch in CHANNELS:
        b += ['Selection_' + ch, 'GenSelection_' + ch + 'Sel']
        for pre in ('', 'Gen'):
            b += ['%s%sBoson_%s' % (pre, ch, c) for c in ('pt', 'phi', 'eta')]
            b += ['%s%sLeptons_%s' % (pre, ch, c) for c in ('pt', 'eta', 'phi')]
    return b


def pad(x, n, fill=0.0, dtype=float):
    return ak.to_numpy(ak.fill_none(ak.pad_none(x, n, axis=1, clip=True), fill)).astype(dtype)


def first(x):
    return ak.to_numpy(ak.fill_none(ak.firsts(x), 0.0))


def jetsOf(a, gen):
    pre = 'GenJet_' if gen else 'RecoJet_'
    n = ak.to_numpy(ak.num(a[pre + 'pt']))
    over = int((n > N8).sum())
    f = lambda c, fill=0.0, dtype=float: pad(a[pre + c], N8, fill, dtype)
    J = dict(valid=np.arange(N8)[None, :] < n[:, None], pt=f('pt'), eta=f('eta'), phi=f('phi'), mass=f('mass'), nCon=f('nConstituents', 0, np.int64),
             rawPt=f('rawPt'), mSD=f('axisSoftDropMass'))
    z = np.zeros_like(J['pt'])
    if gen:
        J.update(jetId=np.zeros(J['pt'].shape, dtype=np.int64), jecPt=J['pt'], msd=z, tau1=z, tau2=z, n2=z)
    else:
        J.update(jetId=f('jetId', 0, np.int64), jecPt=f('jecPt'), msd=f('msoftdrop'), tau1=f('tau1'), tau2=f('tau2'), n2=f('n2b1'))
        for ax in js.AXES:
            bad = f('axis%sStatus' % ax, 2, np.int64) == 2
            J['ax' + ax + 'eta'] = np.where(bad, np.nan, f('axis%sEta' % ax))
            J['ax' + ax + 'phi'] = np.where(bad, np.nan, f('axis%sPhi' % ax))
    return J, over


def ak4Of(a, gen, L):
    pre = 'GenAK4Jet_' if gen else 'AK4Jet_'
    ok = (a[pre + 'pt'] > 20) & (abs(a[pre + 'eta']) < 2.4)
    if not gen:
        ok = ok & ((a[pre + 'jetId'] & 2) == 2)
    sel = lambda c: a[pre + c][ok]
    n = ak.to_numpy(ak.num(sel('pt')))
    A = dict(pt=pad(sel('pt'), N4), eta=pad(sel('eta'), N4), phi=pad(sel('phi'), N4))
    valid = np.arange(N4)[None, :] < n[:, None]
    far = (js.deltaR(A['eta'], A['phi'], L['eta'][:, 0:1], L['phi'][:, 0:1]) >= 0.4) & (js.deltaR(A['eta'], A['phi'], L['eta'][:, 1:2], L['phi'][:, 1:2]) >= 0.4)
    A['ok'] = valid & far
    return A, int((n > N4).sum())


def bosonOf(a):
    V = {c: ak.to_numpy(a['GenHadV_' + c]).astype(float) for c in GENV}
    V['q1eta'], V['q1phi'], V['q2eta'], V['q2phi'] = V['q1_eta'], V['q1_phi'], V['q2_eta'], V['q2_phi']
    V['pdgId'] = np.abs(V['pdgId'])
    V['mV'] = np.vectorize(lambda p: js.MASS_OF.get(int(p), js.MZ))(V['pdgId']) if len(V['pdgId']) else V['pdgId']
    return V


def process(a, variants, acc, cols, dists, over):
    E = len(a['Generator_weight'])
    gw = ak.to_numpy(a['Generator_weight']).astype(float)
    w = gw * ak.to_numpy(a['Pileup_weight']).astype(float)
    nPV = ak.to_numpy(a['PV_npvsGood']).astype(float)
    found = ak.to_numpy(a['GenHadV_found']).astype(bool)
    claimed = np.zeros(E, dtype=bool)
    for ic, ch in enumerate(CHANNELS):
        genSel = ak.to_numpy(a['GenSelection_' + ch + 'Sel']).astype(bool) & found
        reco = ak.to_numpy(a['Selection_' + ch]).astype(bool) & genSel & ~claimed
        claimed |= reco
        for level in ('reco', 'gen'):
            gen = level == 'gen'
            tier = genSel if gen else reco
            sub = np.where(tier)[0]
            pre = 'Gen' if gen else ''
            ptllFull = first(a['%s%sBoson_pt' % (pre, ch)])
            weight = gw if gen else w
            if not tier.any() and not genSel.any():
                continue
            vars_ = js.forLevel(variants, gen)
            gv = {c: ak.to_numpy(a['GenHadV_' + c]).astype(float) for c in ('pt', 'eta', 'dRqq')}
            ptllBin = np.where(tier, ptllFull, first(a['Gen%sBoson_pt' % ch]))
            binvals = {'all': np.zeros(E), 'bosonPt': gv['pt'], 'bosonAbsEta': np.abs(gv['eta']), 'dRqq': gv['dRqq'], 'ptll': ptllBin, 'nPV': nPV}
            D0 = genSel
            D1 = tier
            D2 = tier & (ptllFull >= 200)
            tiers = (D0, D1, D2)
            if len(sub) == 0:
                selF = {k: (np.zeros(E, bool), np.zeros(E, bool), np.zeros(E, np.int8)) for k in vars_}
                for k, (s, sb, c) in selF.items():
                    _store(acc, level, k, ic, js.aggregate(weight, tiers, binvals, s, sb, c))
                continue
            asub = a[sub]
            J, o1 = jetsOf(asub, gen)
            L = dict(eta=pad(asub['%s%sLeptons_eta' % (pre, ch)], 2), phi=pad(asub['%s%sLeptons_phi' % (pre, ch)], 2))
            A4, o2 = ak4Of(asub, gen, L)
            over['jets'] += o1
            over['ak4'] += o2
            Z = dict(pt=ptllFull[sub], phi=first(asub['%s%sBoson_phi' % (pre, ch)]))
            V = bosonOf(asub)
            ms = {k: js.matchJets(J, V, spec) for k, spec in js.MATCHES.items()}
            cache = {}
            for name, v in vars_.items():
                key = repr(sorted(v.items()))
                if key not in cache:
                    bj, bf, bn = ms[v['match']]
                    r = js.selectVariant(J, A4, L, Z, V, v, bj, bf, bn)
                    s, sb, c = (np.zeros(E, bool), np.zeros(E, bool), np.zeros(E, np.int8))
                    s[sub], sb[sub], c[sub] = r['selected'], r['selBoson'], r['cat']
                    cache[key] = (r, s, sb, c, js.aggregate(weight, tiers, binvals, s, sb, c))
                r, s, sb, c, agg = cache[key]
                _store(acc, level, name, ic, agg)
                if name == 'nominal':
                    nom = (r, bj, bf, J, A4, L, Z, V, s, sb, c)
            if not gen:
                _nominalOutputs(nom, sub, E, w, nPV, D1, dists, cols, ic, asub, ch)


def _store(acc, level, name, ic, agg):
    for binvar, arr in agg.items():
        key = '%s|%s|%s' % (level, name, binvar)
        if key not in acc:
            acc[key] = np.zeros((2,) + arr.shape)
        acc[key][ic] += arr


def _nominalOutputs(nom, sub, E, w, nPV, D1, dists, cols, ic, asub, ch):
    r, bj, bf, J, A4, L, Z, V, s, sb, c = nom
    ws = w[sub]
    jeta, jphi = js.take(J['eta'], r['chosen']), js.take(J['phi'], r['chosen'])
    dau = sum((js.deltaR(jeta, jphi, V[q + 'eta'], V[q + 'phi']) < 0.8).astype(int) for q in ('q1', 'q2'))
    exPt = np.max(np.where(r['extra'], A4['pt'], 0.0), axis=1)
    ptll = np.where(Z['pt'] > 0, Z['pt'], 1.0)
    vals = dict(bosonPt=V['pt'], bosonAbsEta=np.abs(V['eta']), dRqq=V['dRqq'], ptll=Z['pt'], nPV=nPV[sub], nExtra=r['nExtra'],
                alpha=exPt / ptll, selMsd=js.take(J['msd'], r['chosen']), selNDau=dau, ptRatio=r['jpt'] / ptll)
    d = js.distributions(ws, np.ones(len(sub), bool), r['cat'], vals)
    for k, arr in d.items():
        dists.setdefault(k, np.zeros((2,) + arr.shape))[ic] += arr
    m = bf
    px = js.take(J['pt'], bj) * np.cos(js.take(J['phi'], bj))
    py = js.take(J['pt'], bj) * np.sin(js.take(J['phi'], bj))
    jb_eta, jb_phi = js.take(J['eta'], bj), js.take(J['phi'], bj)
    exb = js.extraJets(A4, jb_eta, jb_phi)
    sx, sy = px + np.sum(np.where(exb, A4['pt'] * np.cos(A4['phi']), 0.0), axis=1), py + np.sum(np.where(exb, A4['pt'] * np.sin(A4['phi']), 0.0), axis=1)
    q1 = (V['q1_pt'] * np.cos(V['q1_phi']), V['q1_pt'] * np.sin(V['q1_phi']))
    q2 = (V['q2_pt'] * np.cos(V['q2_phi']), V['q2_pt'] * np.sin(V['q2_phi']))
    row = dict(w=ws, ch=np.full(len(sub), ic), event=sub, genPt=V['pt'], genEta=V['eta'], genPhi=V['phi'], genMass=V['mass'], pdgId=V['pdgId'],
               dRqq=V['dRqq'], ptqq=np.hypot(q1[0] + q2[0], q1[1] + q2[1]), ptll=Z['pt'], phill=Z['phi'], nPV=nPV[sub], nExtra=exb.sum(axis=1),
               ptJet=js.take(J['pt'], bj), ptJEC=js.take(J['jecPt'], bj), ptRaw=js.take(J['rawPt'], bj), jetMass=js.take(J['mass'], bj),
               msd=js.take(J['msd'], bj), mAxisSD=js.take(J['mSD'], bj), jetEta=jb_eta, jetPhi=jb_phi, ptJetISR=np.hypot(sx, sy),
               selected=s[sub], selBoson=sb[sub], cat=c[sub])
    for ax in js.AXES:
        row['ax%sEta' % ax] = js.take(J['ax' + ax + 'eta'], bj)
        row['ax%sPhi' % ax] = js.take(J['ax' + ax + 'phi'], bj)
    for k, x in row.items():
        x = np.asarray(x)[m]
        cols.setdefault(k, []).append(x.astype(np.float32) if x.dtype.kind == 'f' else x)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='*')
    ap.add_argument('--sample')
    ap.add_argument('--out')
    ap.add_argument('--step', type=int, default=20000)
    ap.add_argument('--max-events', type=int, default=0)
    ap.add_argument('--list-variants', action='store_true')
    args = ap.parse_args()
    variants = js.buildVariants()
    if args.list_variants:
        for k, v in variants.items():
            print(k, {x: y for x, y in v.items() if y != js.nominalVariant()[x]})
        return
    import uproot
    acc, cols, dists, over = {}, {}, {}, {'jets': 0, 'ak4': 0}
    nread = 0
    names = branches()
    for path in args.files:
        with uproot.open(path)['Events'] as tree:
            for chunk in tree.iterate(names, step_size=args.step, library='ak'):
                process(chunk, variants, acc, cols, dists, over)
                nread += len(chunk)
                if args.max_events and nread >= args.max_events:
                    break
        if args.max_events and nread >= args.max_events:
            break
    out = {k: v for k, v in acc.items()}
    out.update({'dist|' + k: v for k, v in dists.items()})
    out['meta|nread'] = np.array([nread])
    out['meta|overflow'] = np.array([over['jets'], over['ak4']])
    np.savez_compressed(args.out + '_counts.npz', **out)
    np.savez_compressed(args.out + '_cols.npz', **{k: np.concatenate(v) if v else np.zeros(0) for k, v in cols.items()})
    with open(args.out + '_variants.json', 'w') as f:
        json.dump({'variants': variants, 'sample': args.sample, 'fields': js.FIELDS, 'bins': js.BINS, 'distBins': js.DIST_VARS,
                   'categories': js.CATEGORIES, 'channels': CHANNELS}, f)
    print('read %d events; overflow jets %d ak4 %d' % (nread, over['jets'], over['ak4']))


if __name__ == '__main__':
    main()
