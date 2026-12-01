#!/usr/bin/env python3
"""How often the leading AK8 jet (pT >= 200, |eta| <= 2.4) of the D1 events is within dR < 0.8 of a selected lepton and fails TightLepVeto
(jetId bit 1), in one step-3 NANO file; both dilepton channels. Evidence for the cut-flow discussion of appendix_jets.tex.

    python3 studies/leadingJetDiag.py NANO.root [--max-events N]
"""
import argparse
import os
import sys

import awkward as ak
import numpy as np
import uproot

import jetSelectionStudy as S
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # analysis/: bvana
from bvana import jetstudy as js  # noqa: E402
from bvana.kinematics import deltaR  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('file')
ap.add_argument('--max-events', type=int, default=40000)
args = ap.parse_args()
a = uproot.open(args.file)['Events'].arrays(S.branches(), entry_stop=args.max_events)
n = {'events': 0, 'near': 0, 'failsTLV': 0, 'both': 0}
for ch in S.CHANNELS:
    reco = ak.to_numpy(a['Selection_' + ch]) & ak.to_numpy(a['GenSelection_%sSel' % ch]) & ak.to_numpy(a['GenHadV_found']).astype(bool)
    sub = np.where(reco)[0]
    asub = a[sub]
    J, _ = S.jetsOf(asub, False)
    L = dict(eta=S.pad(asub['%sLeptons_eta' % ch], 2), phi=S.pad(asub['%sLeptons_phi' % ch], 2))
    dRl = np.minimum(deltaR(J['eta'], J['phi'], L['eta'][:, 0:1], L['phi'][:, 0:1]), deltaR(J['eta'], J['phi'], L['eta'][:, 1:2], L['phi'][:, 1:2]))
    base = J['valid'] & (J['pt'] >= 200) & (abs(J['eta']) <= 2.4)
    i = np.argmax(np.where(base, J['pt'], -1), axis=1)
    has = base.any(axis=1)
    near = js.take(dRl, i) < 0.8
    fails = (js.take(J['jetId'], i) & 2) == 0
    n['events'] += int(has.sum())
    n['near'] += int((has & near).sum())
    n['failsTLV'] += int((has & fails).sum())
    n['both'] += int((has & near & fails).sum())
print(n)
