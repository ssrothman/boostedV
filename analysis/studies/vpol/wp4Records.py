"""Per-event records of the Vpol_tt_semi WP4 cards (planning/wp4.md, Records) from one NANO file of the production.

Rows: every event passing one of the CHANNELS selections (in that order), with no jet requirement. Columns:
- run, lumi, event, channelMu; weights genWeight, puWeight(Up, Down), muSF_<variation> (WmunuMuonSF; 1 in the electron
  channel), PSWeight (n, 4), LHEScaleWeight (n, 9); SelectionMET pt, phi;
- the lepton and the leptonic W, reconstructed and generator level, with their lab helicity angles
  (ttRecoRecords.leptonic);
- ak4_*: the first NAK4 AK4 jets in NANO order (pT > 20 GeV, |eta| < 2.5, tight ID; nan-padded): p4, UParT B, CvB, CvL scores,
  hadron flavour, Delta R to the two hadronic-W quarks and the two b quarks (ttRecoRecords.resolvedRows);
- ak8_*: the first two AK8 RecoJets in NANO order (|eta| < 2.4, tight ID, not vetoed by the selected lepton; any pT): p4 and the
  taggers of ttRecoRecords.TAGGERS; ak8all_*: the first four AK8 RecoJets with no requirement (p4, msoftdrop) and the
  flags ak8all_id (tight ID) and ak8all_overlap (the lepton overlap below); gak8all_*: the first four generator AK8 jets;
- channel: the first of CHANNELS passed (Wmunu, Wenu, WmunuNonIso, WenuNonIso); the lepton and leptonic W from that
  channel's collections; the AK8 lepton overlap from the NANO flag (isolated) or Delta R < 0.8 (non-isolated); muon SFs
  for the isolated muon only; without constituents the r4_ block lacks the E1C and three-subjet columns;
- r4_*: every column of ttRecoRecords.process (round 4: the leading AK8 jet above 200 GeV, its E1C estimators and
  three-subjet rows), nan where that candidate does not exist (r4_has);
- truth (level ii): GenHadV (V_*, the fermion q1_ and antifermion q2_ p4), the first-copy hard-process tops (top_*,
  atop_*; gen_mtt), the b quarks of the two top decays (bHad_*, bLep_*), the generator AK8 jets above 150 GeV (two
  leading, gak8_*), LHEPart (lhe_*, padded to 12);
- fileSumw (one entry), the sum of genEventSumw of the file.

Environment: coffea container (analysis/condor.py IMAGE) or mambaforge dev, PYTHONPATH=analysis:analysis/studies/vpol.
Usage: python wp4Records.py <nano file or root:// URL> <output.npz>
"""
import sys

import awkward as ak
import numpy as np
import uproot

import ttRecoRecords as r4
import vpolio

NAK4 = 10
NALL = 4
CHANNELS = ['Wmunu', 'Wenu', 'WmunuNonIso', 'WenuNonIso']   # priority order; 2, 3: this study's non-isolated leptons
NLHE = 12
AK4_PT = 20.0
STEP = 20000


def num(a, dtype=float, fill=np.nan):
    return ak.to_numpy(ak.fill_none(a, fill)).astype(dtype)


def padded(a, k, dtype=np.float32):
    return num(ak.pad_none(a, k, clip=True), dtype, 0 if np.issubdtype(dtype, np.integer) else np.nan)


def scatter(rows, prefix, sub, at, n):
    """Columns of sub (rows at positions at) into rows[prefix + key] of length n; missing: nan, False or -1."""
    for k, v in sub.items():
        v = np.asarray(v)
        fill = False if v.dtype == bool else (-1 if np.issubdtype(v.dtype, np.integer) else np.nan)
        out = np.full((n,) + v.shape[1:], fill, dtype=v.dtype)
        out[at] = v
        rows[prefix + k] = out


def channels(ev):
    """Per event the first of CHANNELS whose selection it passes (-1: none); channels absent from the file never pass."""
    ch = np.full(len(ev), -1)
    for i, c in reversed(list(enumerate(CHANNELS))):
        if 'Selection_' + c in ev.fields:
            ch = np.where(num(ev['Selection_' + c], bool), i, ch)
    return ch


def leptonOverlap(ev, ch, lepEta, lepPhi):
    """Per AK8 jet: the NANO flag of the isolated channel, Delta R(jet, lepton) < 0.8 for the non-isolated ones."""
    dR = vpolio.deltaR(ev.RecoJet_eta, ev.RecoJet_phi, ak.from_numpy(lepEta), ak.from_numpy(lepPhi))
    isoMu, isoEl = ak.from_numpy(ch == 0), ak.from_numpy(ch == 1)
    return ak.where(isoMu, ev.RecoJet_vetoWmunu, ak.where(isoEl, ev.RecoJet_vetoWenu, dR < 0.8))


def process(ev):
    ch = channels(ev)
    ev, ch = ev[ch >= 0], ch[ch >= 0]
    mu = ch == 0
    n = len(ev)
    rows = {'run': num(ev.run, np.uint32), 'lumi': num(ev.luminosityBlock, np.uint32), 'event': num(ev.event, np.uint64),
            'channel': ch.astype(np.int8), 'channelMu': mu, 'genWeight': num(ev.genWeight),
            'puWeight': num(ev.Pileup_weight), 'puWeightUp': num(ev.Pileup_weightUp),
            'puWeightDown': num(ev.Pileup_weightDown), 'PSWeight': padded(ev.PSWeight, 4),
            'LHEScaleWeight': padded(ev.LHEScaleWeight, 9) if 'LHEScaleWeight' in ev.fields else np.full((n, 9), np.nan, np.float32),
            'met_pt': num(ev.SelectionMET_pt), 'met_phi': num(ev.SelectionMET_phi)}
    for k in [f for f in ev.fields if f.startswith('WmunuMuonSF_')]:
        rows['muSF_' + k[len('WmunuMuonSF_'):]] = np.where(mu, num(ev[k]), 1.0)
    r4.leptonicChannels(ev, ch, CHANNELS, '', rows)
    r4.leptonic(ev, ch % 2 == 0, 'Gen', rows)
    veto = leptonOverlap(ev, ch, rows['lep_eta'], rows['lep_phi'])
    good = (abs(ev.RecoJet_eta) < 2.4) & ((ev.RecoJet_jetId & 2) > 0) & ~veto
    for k, b in [('pt', 'pt'), ('eta', 'eta'), ('phi', 'phi')] + list(r4.TAGGERS.items()):
        v = padded(ev['RecoJet_' + b][good], 2)
        rows['ak8_' + k] = v
    # the first NALL AK8 jets before any requirement, the requirements as flags (card E3)
    for k in ('pt', 'eta', 'phi', 'msoftdrop', 'mass'):
        rows['ak8all_' + k] = padded(ev['RecoJet_' + k], NALL)
    rows['ak8all_id'] = padded((ev.RecoJet_jetId & 2) > 0, NALL, np.int8)
    rows['ak8all_overlap'] = padded(veto, NALL, np.int8)
    for k in ('pt', 'eta', 'phi', 'mass'):
        rows['gak8all_' + k] = padded(ev['GenJet_' + k], NALL)
    # hadronic-W truth (GenHadV; fermion = the quark with pdgId > 0)
    vf = {k: num(ev['GenHadV_' + k]) for k in ('found', 'pdgId', 'pt', 'eta', 'phi', 'mass', 'q1_pdgId', 'q1_pt',
                                                'q1_eta', 'q1_phi', 'q2_pdgId', 'q2_pt', 'q2_eta', 'q2_phi')}
    f1 = vf['q1_pdgId'] > 0
    pick = lambda a, b: np.where(f1, vf[a], vf[b])
    rows.update({'V_found': vf['found'] > 0, 'V_id': vf['pdgId'], 'V_pt': vf['pt'], 'V_eta': vf['eta'],
                 'V_phi': vf['phi'], 'V_mass': vf['mass'], 'V_d1Id': pick('q1_pdgId', 'q2_pdgId')})
    d1 = (pick('q1_pt', 'q2_pt'), pick('q1_eta', 'q2_eta'), pick('q1_phi', 'q2_phi'))
    d2 = (pick('q2_pt', 'q1_pt'), pick('q2_eta', 'q1_eta'), pick('q2_phi', 'q1_phi'))
    for name, d in (('q1', d1), ('q2', d2)):
        rows[name + '_pt'], rows[name + '_eta'], rows[name + '_phi'] = d
    # AK4 jets with the distances to the four quarks (also bHad_eta/phi, bLep_eta/phi)
    a4 = (ev.AK4Jet_pt > AK4_PT) & (abs(ev.AK4Jet_eta) < 2.5) & ((ev.AK4Jet_jetId & 2) > 0)
    r4.resolvedRows(ev, rows, a4, d1, d2, n, nJets=NAK4)
    for k, b in (('CvB', 'btagUParTAK4CvB'), ('CvL', 'btagUParTAK4CvL'), ('flav', 'hadronFlavour')):
        rows['ak4_' + k] = padded(ev['AK4Jet_' + b][a4], NAK4)
    # tops: first copies of the hard process (statusFlags 12: isFirstCopy, 7: fromHardProcess)
    gp, flags = ev.GenPart_pdgId, ev.GenPart_statusFlags
    for name, sign in (('top', 1), ('atop', -1)):
        t = (gp == 6 * sign) & ((flags & (1 << 12)) > 0) & ((flags & (1 << 7)) > 0)
        for k in ('pt', 'eta', 'phi', 'mass'):
            rows[name + '_' + k] = num(ak.firsts(ev['GenPart_' + k][t]))
        rows[name + '_n'] = num(ak.sum(t, axis=1), np.int8)
    mom = ev.GenPart_genPartIdxMother
    momId = ak.where(mom >= 0, gp[ak.where(mom >= 0, mom, 0)], 0)
    for name, sel in (('bHad', True), ('bLep', False)):
        isB = (abs(gp) == 5) & (abs(momId) == 6) & ((np.sign(gp) == ak.from_numpy(np.sign(rows['V_id']))) == sel)
        rows[name + '_pt'] = num(ak.firsts(ev.GenPart_pt[isB]))
    # generator AK8 jets (stored above 150 GeV)
    for k in ('pt', 'eta', 'phi', 'mass'):
        rows['gak8_' + k] = padded(ev['GenJet_' + k], 2)
    for k in ('pdgId', 'status', 'pt', 'eta', 'phi', 'mass'):
        dt = np.int16 if k in ('pdgId', 'status') else np.float32
        rows['lhe_' + k] = padded(ev['LHEPart_' + k], NLHE, dt) if 'LHEPart_' + k in ev.fields else \
            np.full((n, NLHE), 0 if dt == np.int16 else np.nan, dt)
    sub = r4.process(ev, ch=ch, colls=CHANNELS, veto=veto,
                     constituents=any(f.startswith('RecoJetConstituents_') for f in ev.fields))
    at = np.searchsorted(rows['event'], sub['event'], sorter=np.argsort(rows['event']))
    at = np.argsort(rows['event'])[at]
    assert np.array_equal(rows['event'][at], sub['event'])
    rows['r4_has'] = np.isin(np.arange(n), at)
    scatter(rows, 'r4_', {k: v for k, v in sub.items() if k != 'event'}, at, n)
    return rows


def main():
    src, dst = sys.argv[1], sys.argv[2]
    f = uproot.open(src)
    t = f['Events']
    pats = r4.FILTER + ['run', 'luminosityBlock', 'Pileup_*', 'PSWeight', 'nPSWeight', 'LHEScaleWeight',
                        'nLHEScaleWeight', 'SelectionMET_*', 'WmunuMuonSF_*', 'GenJet_*', 'nGenJet', 'LHEPart_*',
                        'nLHEPart']
    keys = [k for k in t.keys() if any(k == p or (p.endswith('*') and k.startswith(p[:-1])) for p in pats)]
    parts = [process(ev) for ev in t.iterate(keys, step_size=STEP, library='ak')]   # chunks bound the memory
    rows = {k: np.concatenate([q[k] for q in parts]) for k in parts[0]}
    rows['fileSumw'] = np.array([float(np.sum(f['Runs']['genEventSumw'].array(library='np')))])
    np.savez_compressed(dst, **rows)
    print(src, len(rows['event']), 'rows')


if __name__ == '__main__':
    main()
