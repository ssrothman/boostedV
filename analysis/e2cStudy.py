#!/usr/bin/env python3
"""ZX_careful step 7: E2C histograms of the six particle sets (jet / opposite hemisphere / whole event, charged only / all) on the step-6 NANO
(ZX_careful_step7_plan.md).

    python3 e2cStudy.py --sample NAME --out PREFIX FILE [FILE ...] [--step 5000] [--max-events N]

Events: the settled step-5 selection (notes/ZX_careful_AN/appendix_selection.tex): Selection_<ch> (Zmumu first), the settled jet (cf4_clean),
pT(ll) >= 150 and the extra-lepton veto VETO. Per selected jet and set the E2C row
sum_ij pT_i pT_j delta(dR - dR_ij) / pT(jet)^2 is accumulated, weighted by Generator_weight x Pileup_weight, in fine dR bins per pT(jet) bin
and, with x = pT(jet) dR, in x bins. Writes PREFIX.npz (axes: channel, class (1 = boson jet), ...; *2 are the sums of squared jet contributions) and
PREFIX_meta.json (genEventSumw of the files read, valid without --max-events). Event particles: the Z leptons (nearest same-flavour candidate within 0.02) and their FSR photons are removed (the step-6 table still contains them),
then PUPPI-weighted (puppiWeightRaw scales pT and E; weight 0 dropped).
"""
import argparse
import json

import awkward as ak
import numpy as np

import bkgStudy as bs
import jetStudy as st
from bvana import bkgstudy as bk
from bvana import eecext
from bvana import jetstudy as js

# Settled extra-lepton veto (AN appendix D): pT > 10, |dxy| < 0.2, |dz| < 0.5; muon loose ID + loose PF isolation (level 2),
# electron cut-based veto ID (level 1).
VETO = dict(pt=10.0, ip=1, muLevel=2, elLevel=1)
PTLL_MIN = 150.0
DR_EDGES = np.geomspace(1e-3, 6.0, 151)
X_EDGES = np.geomspace(1.0, 1000.0, 61)
PT_EDGES = np.array([200.0, 300.0, 400.0, 600.0, 1e9])
SETS = ['jet_ch', 'jet_all', 'hemi_ch', 'hemi_all', 'evt_ch', 'evt_all']
DR_CENTRE = np.sqrt(DR_EDGES[1:] * DR_EDGES[:-1])
NP, ND, NX = len(PT_EDGES) - 1, len(DR_EDGES) - 1, len(X_EDGES) - 1
LEP_EDGES = np.geomspace(1e-4, 1.0, 41)


def branches():
    b = bs.branches() + ['RecoJetConstituents_' + c for c in ('pt', 'eta', 'phi', 'E', 'charge', 'iJet')]
    for ch in st.CHANNELS:
        b += ['RecoEvtAllJet%sConstituents_%s' % (ch, c) for c in ('pt', 'eta', 'phi', 'E', 'charge', 'puppiWeightRaw', 'pdgId')]
    return b


def zipTable(a, prefix, fields):
    return ak.zip({f: a['%s_%s' % (prefix, f)] for f in fields})


LEP_PDG = {'Zmumu': 13, 'Zee': 11}
LEP_MATCH_DR = 0.02          # the table keeps the Z leptons (their sourceCandidatePtrs are not usable): the same-flavour candidate within this is the lepton
FSR_DR, FSR_DR_OVER_PT2, FSR_PT_MIN = 0.4, 0.05, 2.0   # production dressing (mode fsr, ZX_careful_step6.yaml)


def removeZLeptons(ev, ch, leta, lphi):
    """ev [event][particle] without the nearest same-flavour candidate to each Z lepton and without the FSR photons the production dressing attaches
    to them; also the numbers of leptons and photons removed."""
    idx = ak.local_index(ev.pt, axis=1)
    drop = ak.zeros_like(ev.pt, dtype=bool)
    nLep = np.zeros(len(ev), dtype=int)
    for i in range(2):
        dR = js.deltaR(ev.eta, ev.phi, ak.Array(leta[:, i]), ak.Array(lphi[:, i]))
        cand = (abs(ev.pdgId) == LEP_PDG[ch]) & (dR < LEP_MATCH_DR)
        best = ak.argmin(ak.where(cand, dR, np.inf), axis=1, keepdims=True)
        found = ak.any(cand, axis=1)
        drop = drop | ((idx == ak.fill_none(best, -1)) & found)
        nLep += ak.to_numpy(found).astype(int)
        drop = drop | ((ev.pdgId == 22) & (ev.pt > FSR_PT_MIN) & (dR < FSR_DR) & (dR < FSR_DR_OVER_PT2 * ev.pt ** 2))
    nPho = ak.to_numpy(ak.sum(drop & (ev.pdgId == 22), axis=1))
    return ev[~drop], nLep, nPho


def particleSets(s, ch, chosen, zphi, leta, lphi, meta):
    """{set: [jet][particle] (pt, eta, phi, E)} of the selected events s with the chosen jet index, the dilepton phi and the lepton eta, phi."""
    jc = zipTable(s, 'RecoJetConstituents', ('pt', 'eta', 'phi', 'E', 'charge', 'iJet'))
    jc = jc[jc.iJet == ak.Array(chosen)]
    ev = zipTable(s, 'RecoEvtAllJet%sConstituents' % ch, ('pt', 'eta', 'phi', 'E', 'charge', 'puppiWeightRaw', 'pdgId'))
    ev, nLep, nPho = removeZLeptons(ev, ch, leta, lphi)
    meta['leptonsRemoved'][0] += int(nLep.sum())
    meta['leptonsRemoved'][1] += 2 * len(nLep)
    meta['photonsRemoved'] += int(nPho.sum())
    ev = ev[ev.puppiWeightRaw > 0]
    ev = ak.zip({'pt': ev.pt * ev.puppiWeightRaw, 'eta': ev.eta, 'phi': ev.phi, 'E': ev.E * ev.puppiWeightRaw, 'charge': ev.charge})
    dphi = (ev.phi - ak.Array(zphi) + np.pi) % (2 * np.pi) - np.pi
    hemi = ev[abs(dphi) > np.pi / 2]
    out = {}
    for name, p in (('jet', jc), ('hemi', hemi), ('evt', ev)):
        out[name + '_all'] = p
        out[name + '_ch'] = p[p.charge != 0]
    return out, ev


def newAcc():
    acc = {'jets': np.zeros((2, 2, NP, 2)), 'lepDR': np.zeros(len(LEP_EDGES) + 1)}
    for v in SETS:
        acc['dR_' + v] = np.zeros((2, 2, NP, ND + 2))
        acc['dR2_' + v] = np.zeros((2, 2, NP, ND + 2))
        acc['x_' + v] = np.zeros((2, 2, NP, NX + 2))
        acc['x2_' + v] = np.zeros((2, 2, NP, NX + 2))
        acc['mult_' + v] = np.zeros((2, 2))
    return acc


def fill(acc, ic, cls, pt, w, sets, ev, lep):
    pb = np.clip(np.searchsorted(PT_EDGES, pt, side='right') - 1, 0, NP - 1)
    for c in (0, 1):
        m = cls == c
        np.add.at(acc['jets'], (ic, c, pb[m], 0), w[m])
        np.add.at(acc['jets'], (ic, c, pb[m], 1), w[m] ** 2)
    for v, p in sets.items():
        norm = pt.astype(np.float64)
        rows = eecext.projectedENC(ak.zip({k: p[k] for k in ('pt', 'eta', 'phi', 'E')}), norm, 2, 1.0, DR_EDGES).astype(np.float64)
        wr = rows * w[:, None]
        for c in (0, 1):
            m = cls == c
            np.add.at(acc['dR_' + v], (ic, c, pb[m]), wr[m])
            np.add.at(acc['dR2_' + v], (ic, c, pb[m]), wr[m] ** 2)
            acc['mult_' + v][ic, c] += (w[m] * ak.to_numpy(ak.num(p, axis=1))[m]).sum()
            # flat index pT bin x (NX + 2) + x bin
            x = np.searchsorted(X_EDGES, DR_CENTRE[None, :] * pt[m][:, None]) + (NX + 2) * pb[m][:, None]
            for acc_name, val in (('x_', wr[m][:, 1:-1]), ('x2_', wr[m][:, 1:-1] ** 2)):
                acc[acc_name + v][ic, c] += np.bincount(x.ravel(), val.ravel(), minlength=NP * (NX + 2)).reshape(NP, NX + 2)
    acc['lepDR'] += np.bincount(np.searchsorted(LEP_EDGES, lep.ravel()), minlength=len(LEP_EDGES) + 1)


def minDRToLeptons(ev, a_eta, a_phi):
    """[jet-event][2] min dR (over the event's particles) to each selected lepton, wide windows capped at 10."""
    out = []
    for i in range(2):
        d = js.deltaR(ev.eta, ev.phi, ak.Array(a_eta[:, i]), ak.Array(a_phi[:, i]))
        out.append(ak.to_numpy(ak.fill_none(ak.min(d, axis=1), 10.0)))
    return np.stack(out, axis=1)


def process(a, variant, acc, meta):
    E = len(a['Generator_weight'])
    w = ak.to_numpy(a['Generator_weight']).astype(float) * ak.to_numpy(a['Pileup_weight']).astype(float)
    claimed = np.zeros(E, dtype=bool)
    for ic, ch in enumerate(st.CHANNELS):
        reco = ak.to_numpy(a['Selection_' + ch]).astype(bool) & ~claimed
        claimed |= reco
        sub = np.where(reco)[0]
        if len(sub) == 0:
            continue
        s = a[sub]
        J, _ = st.jetsOf(s, False)
        L = dict(eta=st.pad(s[ch + 'Leptons_eta'], 2), phi=st.pad(s[ch + 'Leptons_phi'], 2))
        A4, _ = st.ak4Of(s, False, L)
        Z = dict(pt=st.first(s[ch + 'Boson_pt']), phi=st.first(s[ch + 'Boson_phi']))
        V = st.bosonOf(s)
        bj, bf, bn = js.matchJets(J, V, js.MATCHES[variant['match']])
        r = js.selectVariant(J, A4, L, Z, V, variant, bj, bf, bn)
        ok = r['selected'] & (Z['pt'] >= PTLL_MIN)
        k = np.where(ok)[0]
        if len(k) == 0:
            continue
        M, _ = bs.collection(s, 'VetoMuons', bs.MU, k)
        El, _ = bs.collection(s, 'VetoElectrons', bs.EL, k)
        Lk = dict(eta=L['eta'][k], phi=L['phi'][k])
        nx = (bk.countExtra(M, 'mu', Lk['eta'], Lk['phi'], VETO['pt'], VETO['muLevel'], VETO['ip'])
              + bk.countExtra(El, 'el', Lk['eta'], Lk['phi'], VETO['pt'], VETO['elLevel'], VETO['ip']))
        k = k[nx == 0]
        if len(k) == 0:
            continue
        Lk = dict(eta=L['eta'][k], phi=L['phi'][k])
        meta['nSelected'][ic] += len(k)
        sk = s[k]
        sets, ev = particleSets(sk, ch, r['chosen'][k], Z['phi'][k], Lk['eta'], Lk['phi'], meta)
        pt_j = r['jpt'][k]
        cls = r['selBoson'][k].astype(int)
        fill(acc, ic, cls, pt_j, w[sub][k], sets, ev, minDRToLeptons(ev, Lk['eta'], Lk['phi']))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--sample')
    ap.add_argument('--out', required=True)
    ap.add_argument('--step', type=int, default=5000)
    ap.add_argument('--max-events', type=int, default=0)
    args = ap.parse_args()
    import uproot
    variant = js.buildVariants()['cf4_clean']
    acc, nread, meta = newAcc(), 0, dict(nSelected=[0, 0], leptonsRemoved=[0, 0], photonsRemoved=0)
    sumw = 0.0
    for path in args.files:
        with uproot.open(path) as f:
            sumw += float(f['Runs']['genEventSumw'].array(library='np').sum())
        with uproot.open(path)['Events'] as tree:
            for chunk in tree.iterate(branches(), step_size=args.step, library='ak'):
                process(chunk, variant, acc, meta)
                nread += len(chunk)
                if args.max_events and nread >= args.max_events:
                    break
        if args.max_events and nread >= args.max_events:
            break
    np.savez_compressed(args.out + '.npz', **acc, drEdges=DR_EDGES, xEdges=X_EDGES, ptEdges=PT_EDGES, lepEdges=LEP_EDGES)
    with open(args.out + '_meta.json', 'w') as f:
        json.dump(dict(sample=args.sample, nread=nread, genEventSumw=sumw, complete=not args.max_events, sets=SETS, veto=VETO, ptllMin=PTLL_MIN, **meta), f)
    print('read %d events; selected jets %s' % (nread, meta['nSelected']))


if __name__ == '__main__':
    main()
