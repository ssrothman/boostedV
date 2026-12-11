"""Production truth of the hadronic V in full-simulation NANO of 20261126_zxcareful-step6b: one row per written event
with a hadronic V (GenHadV, opposite-sign quark pair) and the reco Z(ll) selection (Selection_Zmumu or Selection_Zee,
pT(ll) >= 150 GeV). Event writing and this selection use leptons only, so the rows sample the production rho without any
dependence on the hadronic decay.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Usage: python recoTruth.py <sample> [--lumi 300] [--out DIR]
Inputs: the sample's merged/sample.json (nanoFiles, genEventSumw), analysis/xsec.yaml.
Output: DIR/reco_<sample>_truth.npz (DIR default /uscms_data/d3/srothman/vpolgen/records).
"""
import argparse
import json
import os

import awkward as ak
import numpy as np
import uproot
import yaml

from bvana import spin

import vpolio
from recoRecords import REPO, TAG

BRANCHES = ['event', 'genWeight', 'Pileup_weight', 'Selection_Zmumu', 'Selection_Zee', 'ZmumuBoson_pt', 'ZeeBoson_pt']
V = ['found', 'pdgId', 'pt', 'eta', 'phi', 'mass', 'q1_pdgId', 'q1_pt', 'q1_eta', 'q1_phi', 'q2_pdgId', 'q2_pt',
     'q2_eta', 'q2_phi']


def process(ev):
    mu = ak.to_numpy(ev.Selection_Zmumu)
    ee = ak.to_numpy(ev.Selection_Zee) & ~mu
    first = lambda a: ak.to_numpy(ak.fill_none(ak.firsts(a), 0.0)).astype(float)
    ptll = np.where(mu, first(ev.ZmumuBoson_pt), first(ev.ZeeBoson_pt))
    v = {k: ak.to_numpy(ev['GenHadV_' + k]).astype(float) for k in V}
    k = (mu | ee) & (ptll >= 150) & (v['found'] > 0) & (v['q1_pdgId'] * v['q2_pdgId'] < 0)
    v = {a: b[k] for a, b in v.items()}
    f1 = v['q1_pdgId'] > 0
    pick = lambda a, b: np.where(f1, v[a], v[b])
    th, ph = spin.helicityAngles((v['pt'], v['eta'], v['phi'], v['mass']),
                                 (pick('q1_pt', 'q2_pt'), pick('q1_eta', 'q2_eta'), pick('q1_phi', 'q2_phi'),
                                  np.zeros(k.sum())))
    d1 = pick('q1_pdgId', 'q2_pdgId')
    return {'event': ak.to_numpy(ev.event)[k], 'genWeight': ak.to_numpy(ev.genWeight)[k].astype(float),
            'puWeight': ak.to_numpy(ev.Pileup_weight)[k].astype(float), 'V_id': v['pdgId'], 'V_pt': v['pt'],
            'V_eta': v['eta'], 'V_d1Id': d1, 'cosTheta': np.cos(th), 'thetaStar': th, 'phiStar': ph,
            'pMinus': (1 + np.array([spin.asymmetryParameter(abs(int(q)), int(b), vpolio.SIN2_MG)
                                     for q, b in zip(d1, v['pdgId'])])) / 2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sample')
    ap.add_argument('--lumi', type=float, default=300.0)
    ap.add_argument('--out', default='/uscms_data/d3/srothman/vpolgen/records')
    a = ap.parse_args()
    reg = json.load(open(os.path.join(REPO, 'simulation', 'production', 'work', TAG, a.sample, 'merged', 'sample.json')))
    xsec = yaml.safe_load(open(os.path.join(REPO, 'analysis', 'xsec.yaml')))[a.sample]['xsec']
    parts = []
    for f in reg['nanoFiles']:
        parts.append(process(uproot.open(f)['Events'].arrays(BRANCHES + ['GenHadV_' + k for k in V], library='ak')))
    rows = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    rows['w'] = rows['genWeight'] * rows['puWeight'] * xsec * 1e3 * a.lumi / reg['genEventSumw']
    np.savez_compressed(os.path.join(a.out, 'reco_%s_truth.npz' % a.sample), **rows)
    print('wrote', len(rows['event']), 'rows')


if __name__ == '__main__':
    main()
