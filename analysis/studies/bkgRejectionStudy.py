#!/usr/bin/env python3
"""ZX_careful step 4 background study: per-event columns of the events with a selected jet, for the scans of the extra-lepton veto, extra-jet alpha,
dphi, asymmetry, pT(ll), mass window and MET requirements (AN Appendix C) on the NANO of simulation/configs/ZX_careful_step4.yaml.

    python3 studies/bkgRejectionStudy.py --sample NAME --out PREFIX FILE [FILE ...] [--step 20000] [--max-events N]

Selected = reco channel passes (Selection_<ch>, as jetSelectionStudy.py: Zmumu first, an event is counted once) and the settled jet of step 3 (variant
cf4_clean of bvana/jetstudy.py: leading TightLepVeto jet, pT > 200, |eta| < 2.4, cleaning 0.8) exists. Writes PREFIX_cols.npz (per-event float32
columns, weight w = Generator_weight x Pileup_weight, ch 0 Zmumu / 1 Zee, isBoson: the jet is the generator-boson jet, signal only) and
PREFIX_meta.json (events read, the veto definitions, per-channel counts and weight sums of the events passing the channel selection).
The requirement scans and the figures of merit are made from the columns.
"""
import argparse
import json
import os
import sys

import awkward as ak
import numpy as np

import jetSelectionStudy as st
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # analysis/: bvana
from bvana import bkgstudy as bk  # noqa: E402
from bvana import jetstudy as js  # noqa: E402

NL = 20
MU = ['pt', 'eta', 'phi', 'looseId', 'mediumId', 'tightId', 'pfIsoId', 'dxy', 'dz']
EL = ['pt', 'eta', 'phi', 'cutBased', 'dxy', 'dz']


def branches():
    b = ['Generator_weight', 'Pileup_weight', 'PV_npvsGood', 'PuppiMET_pt', 'PuppiMET_phi', 'PuppiMET_significance']
    b += ['GenHadV_' + c for c in st.GENV]
    b += ['RecoJet_' + c for c in st.JET_COLS_RECO]
    b += ['AK4Jet_pt', 'AK4Jet_eta', 'AK4Jet_phi', 'AK4Jet_jetId']
    b += ['VetoMuons_' + c for c in MU] + ['VetoElectrons_' + c for c in EL]
    for ch in st.CHANNELS:
        b += ['Selection_' + ch, 'RecoJet_dPhi' + ch, 'RecoJet_asym' + ch, 'RecoJet_alpha' + ch]
        b += ['%sBoson_%s' % (ch, c) for c in ('pt', 'phi', 'eta', 'mass')]
        b += ['%sLeptons_%s' % (ch, c) for c in ('pt', 'eta', 'phi')]
    return b


def collection(a, name, cols, sub):
    c = {k: st.pad(a['%s_%s' % (name, k)][sub], NL) for k in cols}
    n = ak.to_numpy(ak.num(a[name + '_pt'][sub]))
    c['valid'] = np.arange(NL)[None, :] < n[:, None]
    return c, int((n > NL).sum())


def process(a, variant, rows, meta):
    E = len(a['Generator_weight'])
    w = ak.to_numpy(a['Generator_weight']).astype(float) * ak.to_numpy(a['Pileup_weight']).astype(float)
    found = ak.to_numpy(a['GenHadV_found']).astype(bool)
    claimed = np.zeros(E, dtype=bool)
    for ic, ch in enumerate(st.CHANNELS):
        reco = ak.to_numpy(a['Selection_' + ch]).astype(bool) & ~claimed
        claimed |= reco
        meta['nChannel'][ic] += int(reco.sum())
        meta['sumwChannel'][ic] += float(w[reco].sum())
        sub = np.where(reco)[0]
        if len(sub) == 0:
            continue
        s = a[sub]
        J, o1 = st.jetsOf(s, False)
        L = dict(eta=st.pad(s[ch + 'Leptons_eta'], 2), phi=st.pad(s[ch + 'Leptons_phi'], 2))
        A4, o2 = st.ak4Of(s, False, L)
        Z = dict(pt=st.first(s[ch + 'Boson_pt']), phi=st.first(s[ch + 'Boson_phi']))
        V = st.bosonOf(s)
        bj, bf, bn = js.matchJets(J, V, js.MATCHES[variant['match']])
        r = js.selectVariant(J, A4, L, Z, V, variant, bj, bf, bn)
        ok = r['selected']
        meta['overflow'][0] += o1
        meta['overflow'][1] += o2
        if not ok.any():
            continue
        k = np.where(ok)[0]
        ch_ = r['chosen'][k]
        per = lambda name: st.pad(s[name], st.N8)[k, ch_]
        row = dict(w=w[sub][k], ch=np.full(len(k), ic), event=sub[k], ptll=Z['pt'][k], mll=st.first(s[ch + 'Boson_mass'])[k],
                   ptJet=r['jpt'][k], etaJet=js.take(J['eta'], r['chosen'])[k], mSD=js.take(J['mSD'], r['chosen'])[k],
                   dPhi=per('RecoJet_dPhi' + ch), asym=per('RecoJet_asym' + ch), alpha=per('RecoJet_alpha' + ch),
                   met=ak.to_numpy(s['PuppiMET_pt']).astype(float)[k], metSig=ak.to_numpy(s['PuppiMET_significance']).astype(float)[k],
                   nPV=ak.to_numpy(s['PV_npvsGood']).astype(float)[k], isBoson=r['selBoson'][k], bosonFound=bf[k] & found[sub][k])
        M, om = collection(s, 'VetoMuons', MU, k)
        Ee, oe = collection(s, 'VetoElectrons', EL, k)
        meta['overflow'][2] += om + oe
        Lk = dict(eta=L['eta'][k], phi=L['phi'][k])
        for name, pt, lv, ip in bk.vetoDefinitions():
            row[name] = (bk.countExtra(M, 'mu', Lk['eta'], Lk['phi'], pt, lv, ip) + bk.countExtra(Ee, 'el', Lk['eta'], Lk['phi'], pt, lv, ip)).astype(np.int8)
        for key, x in row.items():
            x = np.asarray(x)
            rows.setdefault(key, []).append(x.astype(np.float32) if x.dtype.kind == 'f' else x)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--sample')
    ap.add_argument('--out', required=True)
    ap.add_argument('--step', type=int, default=20000)
    ap.add_argument('--max-events', type=int, default=0)
    args = ap.parse_args()
    import uproot
    variant = js.buildVariants()['cf4_clean']
    rows, nread = {}, 0
    meta = dict(nChannel=[0, 0], sumwChannel=[0.0, 0.0], overflow=[0, 0, 0])
    for path in args.files:
        with uproot.open(path)['Events'] as tree:
            for chunk in tree.iterate(branches(), step_size=args.step, library='ak'):
                process(chunk, variant, rows, meta)
                nread += len(chunk)
                if args.max_events and nread >= args.max_events:
                    break
        if args.max_events and nread >= args.max_events:
            break
    np.savez_compressed(args.out + '_cols.npz', **{k: np.concatenate(v) for k, v in rows.items()})
    with open(args.out + '_meta.json', 'w') as f:
        json.dump(dict(sample=args.sample, nread=nread, channels=st.CHANNELS, variant='cf4_clean', vetoDefinitions=bk.vetoDefinitions(), **meta), f)
    print('read %d events; selected %d; overflow (jets, ak4, veto leptons) %s' % (nread, sum(len(x) for x in rows.get('w', [])), meta['overflow']))


if __name__ == '__main__':
    main()
