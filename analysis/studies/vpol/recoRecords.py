"""Per-jet records (the vpolio.records format) from full-simulation NANO of production 20261126_zxcareful-step6b:
Z(ll)+V with the ZX_careful settled selection (ZX_careful.md, "Settled selection").

Per event passing Selection_Zmumu or Selection_Zee (Zmumu first) with pT(ll) >= 150 GeV: the leading RecoJet with
pT > 200 GeV, |eta| < 2.4, TightLeptonVeto ID and no selected lepton within Delta R 0.8 (veto<ch> false). E1C
estimators (bvana.polar) about the reco jet, soft-drop, WTA (C/A) and true-V axes from its PUPPI-weighted constituents,
all and charged only; the same about the matched generator jet (Delta R < 0.4) from its constituents, prefixed gen_.
Truth from GenHadV (fermion = the daughter with pdgId > 0). Weight: genWeight * pileup * sigma L / genEventSumw.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Usage:
    python recoRecords.py <sample> [--max-files N] [--lumi 300] [--out DIR]
Inputs: simulation/production/work/20261126_zxcareful-step6b/<sample>/merged/sample.json (nanoFiles, genEventSumw),
analysis/xsec.yaml. Output: DIR/reco_<sample>_jets.npz (DIR default /uscms_data/d3/srothman/vpolgen/records).
"""
import argparse
import json
import os

import awkward as ak
import numpy as np
import uproot
import yaml

from bvana import polar, spin

import vpolio

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TAG = '20261126_zxcareful-step6b'


# Constituent variations (placeholder sizes of the boostedV constituent variations, OPEN_QUESTIONS.md): energy factor per
# constituent from (|pdgId|, charge, rng); 0 drops it. The jet axis is kept fixed.
VARIATIONS = {
    'NhUp': lambda a, q, r: np.where(a == 130, 1.05, 1.0),
    'PhUp': lambda a, q, r: np.where(a == 22, 1.02, 1.0),
    'ChUp': lambda a, q, r: np.where(q != 0, 1.01, 1.0),
    'TrkLoss': lambda a, q, r: np.where((q != 0) & (r.uniform(size=len(a)) < 0.02), 0.0, 1.0),
}


def estimatorRows(rows, prefix, axes, cons, n):
    """Adds <prefix><axis>_<set>_<estimator> for jets with constituents `cons` (flat arrays + owner index)."""
    owner = cons['owner']
    px, py = cons['pt'] * np.cos(cons['phi']), cons['pt'] * np.sin(cons['phi'])
    pz = cons['pt'] * np.sinh(cons['eta'])
    masks = {'all': np.ones(len(owner), bool), 'charged': cons['charge'] != 0}
    for ax, (apt, aeta, aphi) in axes.items():
        theta, phi = polar.labCoordinates(apt[owner], aeta[owner], aphi[owner], px, py, pz)
        for st, m in masks.items():
            off = np.concatenate([[0], np.cumsum(np.bincount(owner[m], minlength=n))])
            g = vpolio._withEmpty(cons['E'][m], theta[m], phi[m], cons['charge'][m], off, n)
            for k, v in g.items():
                rows['%s%s_%s_%s' % (prefix, ax, st, k)] = v
            if st == 'all':
                for kap in vpolio.KAPPAS:
                    gq = vpolio._withEmpty(cons['E'][m], theta[m], phi[m], cons['charge'][m], off, n, kappa=kap)
                    for k in polar.CHARGE_ESTIMATORS:
                        rows['%s%s_%s_k%g_%s' % (prefix, ax, st, kap, k)] = gq[k]


def flatConstituents(ev, table, jetIndex):
    """Constituents of the chosen jet per event: <table>_* (jagged per event) with iJet == jetIndex (per event)."""
    keep = ev[table + '_iJet'] == jetIndex
    out = {k: ak.to_numpy(ak.flatten(ev['%s_%s' % (table, k)][keep])).astype(float)
           for k in ('pt', 'eta', 'phi', 'E', 'charge', 'pdgId')}
    out['owner'] = np.repeat(np.arange(len(jetIndex)), ak.to_numpy(ak.sum(keep, axis=1)))
    return out


def process(ev):
    mu = ak.to_numpy(ev.Selection_Zmumu)
    ee = ak.to_numpy(ev.Selection_Zee) & ~mu
    first = lambda a, dflt=0.0: ak.to_numpy(ak.fill_none(ak.firsts(a), dflt)).astype(float)
    ptll = np.where(mu, first(ev.ZmumuBoson_pt), first(ev.ZeeBoson_pt))
    veto = ak.where(ak.from_numpy(mu), ev.RecoJet_vetoZmumu, ev.RecoJet_vetoZee)
    good = (ev.RecoJet_pt > 200) & (abs(ev.RecoJet_eta) < 2.4) & ((ev.RecoJet_jetId & 2) > 0) & ~veto
    idx = first(ak.local_index(ev.RecoJet_pt)[good], -1).astype(int)
    evsel = (mu | ee) & (ptll >= 150) & (idx >= 0)
    ev, idx, mu, ptll = ev[evsel], idx[evsel], mu[evsel], ptll[evsel]
    n = len(ev)
    at = lambda a, i: ak.to_numpy(ak.fill_none(ak.firsts(a[ak.local_index(a) == ak.from_numpy(i)]), np.nan)).astype(float)
    rows = {'event': ak.to_numpy(ev.event), 'channelMu': mu, 'ptll': ptll, 'jetIdx': np.zeros(n, int),
            'genWeight': ak.to_numpy(ev.genWeight).astype(float),
            'puWeight': ak.to_numpy(ev.Pileup_weight).astype(float)}
    names = {'pt': 'pt', 'eta': 'eta', 'phi': 'phi', 'mass': 'mass', 'sdPt': 'axisSoftDropPt',
             'sdEta': 'axisSoftDropEta', 'sdPhi': 'axisSoftDropPhi', 'sdMass': 'axisSoftDropMass',
             'wtaEta': 'axisWtaCAEta', 'wtaPhi': 'axisWtaCAPhi', 'nConst': 'nConstituents', 'msoftdrop': 'msoftdrop',
             'pnetW': 'particleNetWithMass_WvsQCD', 'pnetZ': 'particleNetWithMass_ZvsQCD', 'tau2': 'tau2',
             'tau1': 'tau1', 'pnetXqq': 'particleNet_XqqVsQCD', 'pnetXcc': 'particleNet_XccVsQCD',
             'pnetXbb': 'particleNet_XbbVsQCD', 'pnetMassCorr': 'particleNet_massCorr', 'gptXqq': 'globalParT3_Xqq',
             'gptXcs': 'globalParT3_Xcs', 'gptXcc': 'globalParT3_Xcc', 'gptXbb': 'globalParT3_Xbb',
             'gptQCD': 'globalParT3_QCD', 'gptWvsQCD': 'globalParT3_WvsQCD',
             'gptMassCorr': 'globalParT3_massCorrX2p'}
    for k, b in names.items():
        rows['jet_' + k] = at(ev['RecoJet_' + b], idx)
    rows['jet_tau21'] = np.divide(rows['jet_tau2'], rows['jet_tau1'], out=np.full(n, np.nan), where=rows['jet_tau1'] > 0)

    cons = flatConstituents(ev, 'RecoJetConstituents', idx)
    rng = np.random.default_rng(12345)
    for name, scale in VARIATIONS.items():
        f = scale(np.abs(cons['pdgId']), cons['charge'], rng)
        keep = f > 0
        v = {k: a[keep] for k, a in cons.items()}
        v['pt'], v['E'] = v['pt'] * f[keep], v['E'] * f[keep]
        estimatorRows(rows, 'var%s_' % name, {'jet': (rows['jet_pt'], rows['jet_eta'], rows['jet_phi'])}, v, n)

    # truth
    vf = {k: ak.to_numpy(ev['GenHadV_' + k]).astype(float) for k in ('found', 'pdgId', 'pt', 'eta', 'phi', 'mass', 'q1_pdgId', 'q1_pt', 'q1_eta',
                                    'q1_phi', 'q2_pdgId', 'q2_pt', 'q2_eta', 'q2_phi')}
    dr = vpolio.deltaR(rows['jet_eta'], rows['jet_phi'], vf['eta'], vf['phi'])
    matched = (vf['found'] > 0) & (dr < 0.6) & (vf['q1_pdgId'] * vf['q2_pdgId'] < 0)
    rows['matched'], rows['dRV'] = matched, dr
    f1 = vf['q1_pdgId'] > 0
    pick = lambda a, b: np.where(f1, vf[a], vf[b])
    rows.update({'V_id': vf['pdgId'], 'V_pt': vf['pt'], 'V_eta': vf['eta'], 'V_phi': vf['phi'], 'V_mass': vf['mass'],
                 'V_d1Id': pick('q1_pdgId', 'q2_pdgId'), 'V_d1Pt': pick('q1_pt', 'q2_pt'),
                 'V_d1Eta': pick('q1_eta', 'q2_eta'), 'V_d1Phi': pick('q1_phi', 'q2_phi'),
                 'V_d2Pt': pick('q2_pt', 'q1_pt'), 'V_d2Eta': pick('q2_eta', 'q1_eta'), 'V_d2Phi': pick('q2_phi', 'q1_phi')})
    safe = lambda a, dflt: np.where(matched, a, dflt)
    th, ph = spin.helicityAngles((safe(vf['pt'], 100.), safe(vf['eta'], 0.), safe(vf['phi'], 0.), safe(vf['mass'], 80.)),
                                 (safe(rows['V_d1Pt'], 10.), safe(rows['V_d1Eta'], 0.), safe(rows['V_d1Phi'], 0.),
                                  np.zeros(n)))
    rows['cosTheta'], rows['phiStar'], rows['thetaStar'] = np.cos(th), ph, th
    rows['pMinus'] = (1 + np.array([spin.asymmetryParameter(abs(int(q)), int(v), vpolio.SIN2_MG) if m else 0.0
                                    for q, v, m in zip(rows['V_d1Id'], rows['V_id'], matched)])) / 2
    rows['contained'] = matched & (vpolio.deltaR(rows['jet_eta'], rows['jet_phi'], rows['V_d1Eta'], rows['V_d1Phi']) < 0.8) \
        & (vpolio.deltaR(rows['jet_eta'], rows['jet_phi'], rows['V_d2Eta'], rows['V_d2Phi']) < 0.8)
    rows['rec_kind'] = np.ones(n)
    rows['rec_id'] = np.full(n, 23.0)
    rows['rec_pt'] = ptll
    rows['rec_eta'] = np.zeros(n)

    axes = {'jet': (rows['jet_pt'], rows['jet_eta'], rows['jet_phi']),
            'sd': (rows['jet_sdPt'], rows['jet_sdEta'], rows['jet_sdPhi']),
            'wta': (rows['jet_pt'], rows['jet_wtaEta'], rows['jet_wtaPhi']),
            'truth': (np.where(matched, vf['pt'], rows['jet_pt']), np.where(matched, vf['eta'], rows['jet_eta']),
                      np.where(matched, vf['phi'], rows['jet_phi']))}
    estimatorRows(rows, '', axes, cons, n)

    # matched generator jet (Delta R < 0.4) and its constituents
    gdr = vpolio.deltaR(ev.GenJet_eta, ev.GenJet_phi, ak.from_numpy(rows['jet_eta']), ak.from_numpy(rows['jet_phi']))
    gi = ak.to_numpy(ak.fill_none(ak.argmin(gdr, axis=1), -1)).astype(int)
    gmin = ak.to_numpy(ak.fill_none(ak.min(gdr, axis=1), np.inf))
    gi = np.where(gmin < 0.4, gi, -1)
    rows['gen_found'] = gi >= 0
    for k in ('pt', 'eta', 'phi', 'mass'):
        rows['gen_jet_' + k] = np.where(gi >= 0, at(ev['GenJet_' + k], gi), np.nan)
    gaxes = {'jet': (np.nan_to_num(rows['gen_jet_pt'], nan=100.), np.nan_to_num(rows['gen_jet_eta']),
                     np.nan_to_num(rows['gen_jet_phi'])), 'truth': axes['truth']}
    estimatorRows(rows, 'gen_', gaxes, flatConstituents(ev, 'GenJetConstituents', gi), n)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sample')
    ap.add_argument('--max-files', type=int, default=-1)
    ap.add_argument('--lumi', type=float, default=300.0)
    ap.add_argument('--out', default='/uscms_data/d3/srothman/vpolgen/records')
    a = ap.parse_args()
    reg = json.load(open(os.path.join(REPO, 'simulation', 'production', 'work', TAG, a.sample, 'merged', 'sample.json')))
    xsec = yaml.safe_load(open(os.path.join(REPO, 'analysis', 'xsec.yaml')))[a.sample]['xsec']
    files = reg['nanoFiles'] if a.max_files < 0 else reg['nanoFiles'][:a.max_files]
    frac = len(files) / len(reg['nanoFiles'])   # files are equal-size jobs: the processed fraction of genEventSumw
    filt = ['event', 'genWeight', 'Selection_*', 'ZmumuBoson_*', 'ZeeBoson_*', 'nZmumuBoson', 'nZeeBoson', 'RecoJet_*',
            'nRecoJet', 'RecoJetConstituents_*', 'nRecoJetConstituents', 'GenHadV_*', 'GenJet_pt', 'GenJet_eta',
            'GenJet_phi', 'GenJet_mass', 'nGenJet', 'GenJetConstituents_*', 'nGenJetConstituents', 'Pileup_weight']
    parts = []
    for i, f in enumerate(files):
        t = uproot.open(f)['Events']
        keys = [k for k in t.keys() if any(k == p or (p.endswith('*') and k.startswith(p[:-1])) for p in filt)]
        arr = t.arrays(keys, library='ak')
        parts.append(process(arr))
        print('%d/%d %s: %d rows' % (i + 1, len(files), os.path.basename(f), len(parts[-1]['event'])), flush=True)
    rows = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    rows['w'] = rows['genWeight'] * rows['puWeight'] * xsec * 1e3 * a.lumi / (reg['genEventSumw'] * frac)
    rows['weight'] = rows['w']
    os.makedirs(a.out, exist_ok=True)
    np.savez_compressed(os.path.join(a.out, 'reco_%s_jets.npz' % a.sample), **rows)
    print('wrote', len(rows['event']), 'rows')


if __name__ == '__main__':
    main()
