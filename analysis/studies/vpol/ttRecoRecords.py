"""Per-event records of tt l+jets candidates from the Vpol_tt_semi full-simulation NANO (one input file per call).

Per event passing Selection_Wmunu or Selection_Wenu (muon first): the selected lepton and the leptonic W with the
neutrino of the production's W-mass constraint (WmunuNeutrino/WenuNeutrino) and their lab-frame helicity angles (the
fermion is the neutrino for W+ and the charged lepton for W-); the leading AK8 RecoJet with pT > 200 GeV, |eta| < 2.4,
tight ID and no selected lepton within Delta R 0.8 (veto<ch>), with its taggers and E1C estimators (bvana.polar about the
jet and the true-W axes from its PUPPI-weighted constituents, recoRecords.estimatorRows); AK4 jets (pT > 30 GeV,
|eta| < 2.5, tight ID) outside Delta R 0.8 of the AK8 jet: their number and the two largest UParT b scores, and the
largest one inside. Truth: GenHadV (fermion = the daughter with pdgId > 0) matched within Delta R 0.6, the b quarks of
the top decays (GenPart: |pdgId| 5 with a top mother; nearest Delta R to the AK8 jet), and the generator leptonic W
(GenWmunu/GenWenu boson, leptons, neutrino) with its helicity angles. Weight inputs: genWeight, Pileup_weight; the
normalisation (sigma / sum of genEventSumw) is applied when the records are combined.

Environment: coffea container (analysis/condor.py IMAGE) or mambaforge dev, PYTHONPATH=analysis:analysis/studies/vpol.
Usage: python ttRecoRecords.py <nano file or root:// URL> <output.npz> [--bveto]
--bveto: the candidate is the leading AK8 jet without a medium b-tagged AK4 jet within Delta R 0.8 (instead of the leading
AK8 jet). Also stored: the four-vectors of the two most b-like AK4 jets outside the AK8 jet (b1_, b2_).
"""
import sys

import awkward as ak
import numpy as np
import uproot

from bvana import spin
import recoRecords
import vpolio

BWP = 0.1272      # UParTAK4 medium working point, 2024 (BTV correctionlib 2026-10-20, UParTAK4_wp_values)
TAGGERS = {'msoftdrop': 'msoftdrop', 'pnetW': 'particleNetWithMass_WvsQCD', 'pnetT': 'particleNetWithMass_TvsQCD',
           'pnetMDXqq': 'particleNetMD_Xqq', 'pnetMDQCD': 'particleNetMD_QCD', 'gptWvsQCD': 'globalParT3_WvsQCD',
           'gptXqq': 'globalParT3_Xqq', 'gptXcs': 'globalParT3_Xcs', 'gptQCD': 'globalParT3_QCD',
           'gptTopbWqq': 'globalParT3_TopbWqq', 'gptMassCorr': 'globalParT3_massCorrX2p', 'tau1': 'tau1',
           'tau2': 'tau2', 'tau3': 'tau3', 'nConst': 'nConstituents', 'mass': 'mass', 'sdPt': 'axisSoftDropPt',
           'sdEta': 'axisSoftDropEta', 'sdPhi': 'axisSoftDropPhi'}
FILTER = ['event', 'genWeight', 'Pileup_weight', 'Selection_*', 'nW*', 'Wmunu*', 'Wenu*', 'nGenW*', 'GenWmunu*',
          'GenWenu*', 'RecoJet_*', 'nRecoJet', 'RecoJetConstituents_*', 'nRecoJetConstituents', 'GenHadV_*', 'AK4Jet_*',
          'nAK4Jet', 'GenPart_*', 'nGenPart', 'MET_pt', 'MET_phi', 'PuppiMET_pt', 'PuppiMET_phi']


def first(a, dflt=np.nan):
    return ak.to_numpy(ak.fill_none(ak.firsts(a), dflt)).astype(float)


def p4(pt, eta, phi, m):
    return spin.p4(pt, eta, phi, m)


def leptonic(ev, mu, prefix, rows):
    """Lepton, neutrino, W four-vectors of channel prefix ('' reco, 'Gen' generator) and the fermion helicity angles."""
    pick = lambda name, k: np.where(mu, first(ev['%sWmunu%s_%s' % (prefix, name, k)]),
                                    first(ev['%sWenu%s_%s' % (prefix, name, k)]))
    tag = 'gen_' if prefix else ''
    lep = {k: pick('Leptons', k) for k in ('pt', 'eta', 'phi')}
    charge = np.where(mu, first(ev['%sWmunuLeptons_pdgId' % prefix]), first(ev['%sWenuLeptons_pdgId' % prefix]))
    charge = -np.sign(charge)                         # pdgId > 0 is the negative lepton
    nu = {k: pick('Neutrino', k) for k in ('pt', 'eta', 'phi')}
    L = p4(lep['pt'], lep['eta'], lep['phi'], np.zeros(len(mu)))
    N = p4(nu['pt'], nu['eta'], nu['phi'], np.zeros(len(mu)))
    W = L + N
    ok = np.isfinite(W[0]) & (W[0] > 0)
    f = np.where(charge > 0, N, L)
    Wsafe = np.where(ok, W, np.array([[100.], [0.], [0.], [50.]]))
    fsafe = np.where(ok, f, np.array([[10.], [1.], [0.], [0.]]))
    th, ph = spin.helicityAnglesP4(Wsafe, fsafe)
    rows[tag + 'lep_pt'], rows[tag + 'lep_eta'], rows[tag + 'lep_phi'] = lep['pt'], lep['eta'], lep['phi']
    rows[tag + 'lep_charge'] = charge
    rows[tag + 'nu_pt'], rows[tag + 'nu_eta'], rows[tag + 'nu_phi'] = nu['pt'], nu['eta'], nu['phi']
    Wpt = np.hypot(W[1], W[2])
    rows[tag + 'Wl_pt'], rows[tag + 'Wl_eta'] = Wpt, np.arcsinh(W[3] / np.where(Wpt > 0, Wpt, 1))
    rows[tag + 'Wl_phi'] = np.arctan2(W[2], W[1])
    rows[tag + 'Wl_cosTheta'] = np.where(ok, np.cos(th), np.nan)
    rows[tag + 'Wl_phiStar'] = np.where(ok, ph, np.nan)


def process(ev, bveto=False):
    mu = ak.to_numpy(ev.Selection_Wmunu)
    el = ak.to_numpy(ev.Selection_Wenu) & ~mu
    veto = ak.where(ak.from_numpy(mu), ev.RecoJet_vetoWmunu, ev.RecoJet_vetoWenu)
    good = (ev.RecoJet_pt > 200) & (abs(ev.RecoJet_eta) < 2.4) & ((ev.RecoJet_jetId & 2) > 0) & ~veto
    a4 = (ev.AK4Jet_pt > 30) & (abs(ev.AK4Jet_eta) < 2.5) & ((ev.AK4Jet_jetId & 2) > 0)
    if bveto:
        # candidate = the leading AK8 jet without a medium b-tagged AK4 jet within Delta R 0.8
        pairs = ak.cartesian([ak.zip({'eta': ev.RecoJet_eta, 'phi': ev.RecoJet_phi}),
                              ak.zip({'eta': ev.AK4Jet_eta[a4], 'phi': ev.AK4Jet_phi[a4],
                                      'b': ev.AK4Jet_btagUParTAK4B[a4]})], nested=True)
        near = vpolio.deltaR(pairs['0'].eta, pairs['0'].phi, pairs['1'].eta, pairs['1'].phi) < 0.8
        good = good & ~ak.any(near & (pairs['1'].b > BWP), axis=2)
    idx = ak.to_numpy(ak.fill_none(ak.firsts(ak.local_index(ev.RecoJet_pt)[good]), -1)).astype(int)
    sel = (mu | el) & (idx >= 0)
    ev, idx, mu = ev[sel], idx[sel], mu[sel]
    n = len(ev)
    at = lambda a, i: ak.to_numpy(ak.fill_none(ak.firsts(a[ak.local_index(a) == ak.from_numpy(i)]), np.nan)).astype(float)
    rows = {'event': ak.to_numpy(ev.event), 'channelMu': mu, 'genWeight': ak.to_numpy(ev.genWeight).astype(float),
            'puWeight': ak.to_numpy(ev.Pileup_weight).astype(float), 'met': ak.to_numpy(ev.PuppiMET_pt).astype(float)}
    for k in ('pt', 'eta', 'phi'):
        rows['jet_' + k] = at(ev['RecoJet_' + k], idx)
    for k, b in TAGGERS.items():
        rows['jet_' + k] = at(ev['RecoJet_' + b], idx)
    leptonic(ev, mu, '', rows)
    leptonic(ev, mu, 'Gen', rows)
    # AK4 b tagging outside / inside the AK8 jet
    a4 = (ev.AK4Jet_pt > 30) & (abs(ev.AK4Jet_eta) < 2.5) & ((ev.AK4Jet_jetId & 2) > 0)
    d4 = vpolio.deltaR(ev.AK4Jet_eta, ev.AK4Jet_phi, ak.from_numpy(rows['jet_eta']), ak.from_numpy(rows['jet_phi']))
    sc = ev.AK4Jet_btagUParTAK4B
    out = sc[a4 & (d4 > 0.8)]
    srt = ak.sort(out, ascending=False)
    rows['nAK4out'] = ak.to_numpy(ak.num(out)).astype(float)
    rows['bScore1'] = ak.to_numpy(ak.fill_none(ak.pad_none(srt, 2)[:, 0], -1)).astype(float)
    rows['bScore2'] = ak.to_numpy(ak.fill_none(ak.pad_none(srt, 2)[:, 1], -1)).astype(float)
    rows['bScoreIn'] = ak.to_numpy(ak.fill_none(ak.max(sc[a4 & (d4 < 0.8)], axis=1), -1)).astype(float)
    # four-vectors of the two most b-like AK4 jets outside the AK8 jet (top-mass reconstruction)
    order = ak.argsort(sc[a4 & (d4 > 0.8)], ascending=False)
    for k in ('pt', 'eta', 'phi', 'mass'):
        v = ak.pad_none(ev['AK4Jet_' + k][a4 & (d4 > 0.8)][order], 2)
        rows['b1_' + k] = ak.to_numpy(ak.fill_none(v[:, 0], np.nan)).astype(float)
        rows['b2_' + k] = ak.to_numpy(ak.fill_none(v[:, 1], np.nan)).astype(float)
    # hadronic-W truth
    vf = {k: ak.to_numpy(ev['GenHadV_' + k]).astype(float) for k in (
        'found', 'pdgId', 'pt', 'eta', 'phi', 'mass', 'q1_pdgId', 'q1_pt', 'q1_eta', 'q1_phi', 'q2_pdgId', 'q2_pt',
        'q2_eta', 'q2_phi')}
    dr = vpolio.deltaR(rows['jet_eta'], rows['jet_phi'], vf['eta'], vf['phi'])
    matched = (vf['found'] > 0) & (dr < 0.6) & (vf['q1_pdgId'] * vf['q2_pdgId'] < 0)
    rows['matched'], rows['dRV'] = matched, dr
    f1 = vf['q1_pdgId'] > 0
    pick = lambda a, b: np.where(f1, vf[a], vf[b])
    rows.update({'V_found': vf['found'] > 0, 'V_id': vf['pdgId'], 'V_pt': vf['pt'], 'V_eta': vf['eta'],
                 'V_phi': vf['phi'], 'V_mass': vf['mass'], 'V_d1Id': pick('q1_pdgId', 'q2_pdgId')})
    d1 = (pick('q1_pt', 'q2_pt'), pick('q1_eta', 'q2_eta'), pick('q1_phi', 'q2_phi'))
    d2 = (pick('q2_pt', 'q1_pt'), pick('q2_eta', 'q1_eta'), pick('q2_phi', 'q1_phi'))
    okV = vf['found'] > 0
    safe = lambda a, dflt: np.where(okV, a, dflt)
    th, ph = spin.helicityAngles((safe(vf['pt'], 100.), safe(vf['eta'], 0.), safe(vf['phi'], 0.), safe(vf['mass'], 80.)),
                                 (safe(d1[0], 10.), safe(d1[1], 0.), safe(d1[2], 0.), np.zeros(n)))
    rows['cosTheta'], rows['phiStar'], rows['thetaStar'] = (np.where(okV, np.cos(th), np.nan),
                                                          np.where(okV, ph, np.nan), np.where(okV, th, np.nan))
    rows['contained'] = matched & (vpolio.deltaR(rows['jet_eta'], rows['jet_phi'], d1[1], d1[2]) < 0.8) & \
        (vpolio.deltaR(rows['jet_eta'], rows['jet_phi'], d2[1], d2[2]) < 0.8)
    # b quarks of the top decays
    gp = ev.GenPart_pdgId
    mom = ev.GenPart_genPartIdxMother
    momId = ak.where(mom >= 0, gp[ak.where(mom >= 0, mom, 0)], 0)
    isB = (abs(gp) == 5) & (abs(momId) == 6)
    db = vpolio.deltaR(ev.GenPart_eta[isB], ev.GenPart_phi[isB], ak.from_numpy(rows['jet_eta']),
                       ak.from_numpy(rows['jet_phi']))
    rows['dRb'] = ak.to_numpy(ak.fill_none(ak.min(db, axis=1), np.inf)).astype(float)
    rows['nTopB'] = ak.to_numpy(ak.sum(isB, axis=1)).astype(float)
    # E1C estimators of the AK8 jet
    cons = recoRecords.flatConstituents(ev, 'RecoJetConstituents', idx)
    axes = {'jet': (rows['jet_pt'], rows['jet_eta'], rows['jet_phi']),
            'truth': (np.where(matched, vf['pt'], rows['jet_pt']), np.where(matched, vf['eta'], rows['jet_eta']),
                      np.where(matched, vf['phi'], rows['jet_phi']))}
    recoRecords.estimatorRows(rows, '', axes, cons, n)
    return rows


def main():
    src, dst = sys.argv[1], sys.argv[2]
    f = uproot.open(src)
    t = f['Events']
    keys = [k for k in t.keys() if any(k == p or (p.endswith('*') and k.startswith(p[:-1])) for p in FILTER)]
    rows = process(t.arrays(keys, library='ak'), bveto='--bveto' in sys.argv[3:])
    rows['fileSumw'] = np.array([float(np.sum(f['Runs']['genEventSumw'].array(library='np')))])
    np.savez_compressed(dst, **rows)
    print(src, len(rows['event']), 'rows')


if __name__ == '__main__':
    main()
