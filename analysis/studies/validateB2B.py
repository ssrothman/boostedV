#!/usr/bin/env python3
"""Compare the offline back-to-back selection (bvana/b2bselect.py) with the in-job one on the same MiniAOD events.

  python3 studies/validateB2B.py RELAXED.root INJOB.root --alpha 0.1 [--channels Zmumu Zee]

RELAXED.root: NANO of simulation/configs/ZX_careful_step3.yaml (all jets, back-to-back and extra-jet veto off).
INJOB.root:   NANO of the same events from `make_step3_config.py --in-job-alpha ALPHA` (production jet cuts, in-job selection).
Offline selection of RELAXED with the production cuts and ALPHA, per channel and level, against Selection_<ch>B2B /
GenSelection_<ch>B2B and the jet flagged b2b<ch> of INJOB, on the events both runs wrote. INJOB writes an event only if a full channel
flag (dilepton selection, trigger, vertex, MET filters, jet veto map and back-to-back) passes, so an event absent from INJOB must have
no channel for which the offline selection passes and the other flags of RELAXED pass. Prints the counts and exits 1 on any
disagreement.
"""
import argparse
import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # analysis/: bvana
from bvana import b2bselect  # noqa: E402

CUTS = {'reco': {'jet': dict(ptMin=200.0, absEtaMax=2.4, idMask=3, minConstituents=2)},
        'gen': {'jet': dict(ptMin=150.0, absEtaMax=2.4, idMask=0, minConstituents=2)}}


def read(path, channels, keys=()):
    t = uproot.open(path)['Events']
    names = [k for k in t.keys() if k.startswith(('RecoJet_', 'GenJet_', 'AK4Jet_', 'GenAK4Jet_', 'Selection_', 'GenSelection_'))
             or any(k.startswith(p + c) for c in channels for p in ('', 'Gen')) or k in ('run', 'luminosityBlock', 'event')]
    return t.arrays(names)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('relaxed')
    ap.add_argument('injob')
    ap.add_argument('--alpha', type=float, required=True)
    ap.add_argument('--channels', nargs='+', default=['Zmumu', 'Zee'])
    args = ap.parse_args()
    a, b = read(args.relaxed, args.channels), read(args.injob, args.channels)
    key = lambda x: (ak.to_numpy(x.run).astype(np.int64) << 40) ^ (ak.to_numpy(x.luminosityBlock).astype(np.int64) << 20) ^ ak.to_numpy(x.event).astype(np.int64)
    ka, kb = key(a), key(b)
    assert len(set(ka)) == len(ka) and len(set(kb)) == len(kb), 'event keys are not unique'
    inB = np.isin(ka, kb)
    if not np.isin(kb, ka).all():
        print('events of the in-job run missing from the relaxed run:', int((~np.isin(kb, ka)).sum()))
        return 1
    order = {k: i for i, k in enumerate(kb)}
    posB = np.array([order.get(k, -1) for k in ka])
    bad = 0
    writable = np.zeros(len(ka), dtype=bool)
    for level in ('reco', 'gen'):
        cuts = dict(CUTS[level], dPhiMin=2.8, asymmetryMax=0.3, alphaMax=args.alpha, vetoDR=0.8,
                    extra=dict(ptMin=20.0, absEtaMax=2.4, dRJet=1.2, dRLepton=0.4, idMask=2))
        for ch in args.channels:
            idx = b2bselect.offlineSelection(a, ch, level, cuts)
            pre = 'Gen' if level == 'gen' else ''
            writable |= (idx >= 0) & ak.to_numpy(a[pre + 'Selection_' + ch])
            flagB = ak.to_numpy(b[pre + 'Selection_' + ch + 'B2B'])
            want = flagB[posB[inB]]
            nDis = int(((idx[inB] >= 0) != want).sum())
            # identity of the selected jet: the srcIdx of the jet marked b2b<ch> in the in-job run
            jetsB = b[('Gen' if level == 'gen' else 'Reco') + 'Jet_srcIdx'][posB[inB]]
            marked = b[('Gen' if level == 'gen' else 'Reco') + 'Jet_b2b' + ch][posB[inB]]
            idB = ak.to_numpy(ak.fill_none(ak.firsts(jetsB[marked]), -1))
            idA = ak.to_numpy(ak.fill_none(ak.firsts(ak.pad_none(a[('Gen' if level == 'gen' else 'Reco') + 'Jet_srcIdx'], 1, axis=1)[
                ak.unflatten(np.where(idx >= 0, idx, 0), np.ones(len(idx), dtype=np.int64))]), -1))[inB]
            both = (idx[inB] >= 0) & (idB >= 0)
            nId = int((idA[both] != idB[both]).sum())
            print('%-4s %-5s alpha=%g: offline pass %5d, in-job pass %5d (common events), disagreeing events %d, different jet %d of %d common' %
                  (level, ch, args.alpha, int((idx[inB] >= 0).sum()), int(want.sum()), nDis, nId, int(both.sum())))
            bad += nDis + nId
    outside = int(writable[~inB].sum())
    print('events written only by the relaxed run: %d, of which would be writable in-job: %d' % (int((~inB).sum()), outside))
    return 1 if bad + outside else 0


if __name__ == '__main__':
    sys.exit(main())
