"""Per-event records of tt l+jets candidates from the Vpol_tt_semi full-simulation NANO (one input file per call).

Per event passing Selection_Wmunu or Selection_Wenu (muon first): the selected lepton and the leptonic W with the
neutrino of the production's W-mass constraint (WmunuNeutrino/WenuNeutrino) and their lab-frame helicity angles (the
fermion is the neutrino for W+ and the charged lepton for W-); the leading AK8 RecoJet with pT > 200 GeV, |eta| < 2.4,
tight ID and no selected lepton within Delta R 0.8 (veto<ch>), with its taggers and E1C estimators (bvana.polar about the
jet and the true-W axes from its PUPPI-weighted constituents, recoRecords.estimatorRows); AK4 jets (pT > 30 GeV,
|eta| < 2.5, tight ID) outside Delta R 0.8 of the AK8 jet: their number and the two largest UParT b scores, and the
largest one inside. Truth: GenHadV (fermion = the daughter with pdgId > 0) matched within Delta R 0.6, the b quarks of
the top decays (GenPart: |pdgId| 5 with a top mother; nearest Delta R to the AK8 jet), and the generator leptonic W
(GenWmunu/GenWenu boson, leptons, neutrino) with its helicity angles, and gen_mtt, the mass of the two first-copy
hard-process tops (nan unless exactly two), the variable on which the m_tt-binned samples are generated. Weight inputs: genWeight, Pileup_weight; the
normalisation (sigma / sum of genEventSumw) is applied when the records are combined.

Environment: coffea container (analysis/condor.py IMAGE) or mambaforge dev, PYTHONPATH=analysis:analysis/studies/vpol.
Usage: python ttRecoRecords.py <nano file or root:// URL> <output.npz> [--bveto]
Also (resolvedRows, top3Rows): the leading AK4 jets with their b scores and truth distances (ak4_*), the b quarks of
the two tops (bHad_, bLep_), and the three-subjet records of the candidate jet above 300 GeV (top3_*).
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
    leptonicChannels(ev, np.where(mu, 0, 1), [prefix + 'Wmunu', prefix + 'Wenu'], 'gen_' if prefix else '', rows)


def leptonicChannels(ev, ch, colls, tag, rows):
    """leptonic() with the collections colls[ch] per event (ch: index into colls)."""
    col = lambda f: first(ev[f]) if f in ev.fields else np.full(len(ch), np.nan)   # a channel absent from the file
    pick = lambda name, k: np.choose(ch, [col('%s%s_%s' % (c, name, k)) for c in colls])
    lep = {k: pick('Leptons', k) for k in ('pt', 'eta', 'phi')}
    charge = -np.sign(pick('Leptons', 'pdgId'))       # pdgId > 0 is the negative lepton
    nu = {k: pick('Neutrino', k) for k in ('pt', 'eta', 'phi')}
    L = p4(lep['pt'], lep['eta'], lep['phi'], np.zeros(len(ch)))
    N = p4(nu['pt'], nu['eta'], nu['phi'], np.zeros(len(ch)))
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


def process(ev, bveto=False, ch=None, colls=None, veto=None, constituents=True):
    """Round-4 rows of the leading good AK8 jet. Defaults: the isolated channels (ch 0 muon, 1 electron, -1 none) with
    the NANO's lepton-overlap flags; otherwise ch indexes colls (the reco lepton collections) and veto (per jet) is the
    lepton overlap. Without constituents the E1C and three-subjet rows are not made."""
    if ch is None:
        mu = ak.to_numpy(ev.Selection_Wmunu)
        el = ak.to_numpy(ev.Selection_Wenu) & ~mu
        ch, colls = np.where(mu, 0, np.where(el, 1, -1)), ['Wmunu', 'Wenu']
        veto = ak.where(ak.from_numpy(mu), ev.RecoJet_vetoWmunu, ev.RecoJet_vetoWenu)
    mu, el = ch == 0, ch > 0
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
    ev, idx, mu, ch = ev[sel], idx[sel], mu[sel], ch[sel]
    n = len(ev)
    at = lambda a, i: ak.to_numpy(ak.fill_none(ak.firsts(a[ak.local_index(a) == ak.from_numpy(i)]), np.nan)).astype(float)
    rows = {'event': ak.to_numpy(ev.event), 'channelMu': mu, 'genWeight': ak.to_numpy(ev.genWeight).astype(float),
            'puWeight': ak.to_numpy(ev.Pileup_weight).astype(float), 'met': ak.to_numpy(ev.PuppiMET_pt).astype(float)}
    for k in ('pt', 'eta', 'phi'):
        rows['jet_' + k] = at(ev['RecoJet_' + k], idx)
    for k, b in TAGGERS.items():
        rows['jet_' + k] = at(ev['RecoJet_' + b], idx)
    leptonicChannels(ev, ch, colls, '', rows)
    leptonic(ev, np.isin(ch, [c for c, x in enumerate(colls) if 'munu' in x]), 'Gen', rows)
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
    rows['q1_eta'], rows['q1_phi'], rows['q2_eta'], rows['q2_phi'] = d1[1], d1[2], d2[1], d2[2]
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
    # first copies: the hard-process tops before any shower recoil, on which the m_tt-binned samples are cut
    flags = ev.GenPart_statusFlags
    top = (abs(gp) == 6) & ((flags & (1 << 12)) > 0) & ((flags & (1 << 7)) > 0)
    tp = [ev['GenPart_' + k][top] for k in ('pt', 'eta', 'phi', 'mass')]
    px, py, pz = tp[0] * np.cos(tp[2]), tp[0] * np.sin(tp[2]), tp[0] * np.sinh(tp[1])
    E = np.sqrt(px ** 2 + py ** 2 + pz ** 2 + tp[3] ** 2)
    m2 = ak.sum(E, axis=1) ** 2 - ak.sum(px, axis=1) ** 2 - ak.sum(py, axis=1) ** 2 - ak.sum(pz, axis=1) ** 2
    rows['gen_mtt'] = np.where(ak.to_numpy(ak.sum(top, axis=1)) == 2, np.sqrt(np.clip(ak.to_numpy(m2), 0, None)), np.nan)
    if not constituents:
        resolvedRows(ev, rows, a4, d1, d2, n)
        return rows
    # E1C estimators of the AK8 jet
    cons = recoRecords.flatConstituents(ev, 'RecoJetConstituents', idx)
    axes = {'jet': (rows['jet_pt'], rows['jet_eta'], rows['jet_phi']),
            'truth': (np.where(matched, vf['pt'], rows['jet_pt']), np.where(matched, vf['eta'], rows['jet_eta']),
                      np.where(matched, vf['phi'], rows['jet_phi']))}
    recoRecords.estimatorRows(rows, '', axes, cons, n)
    resolvedRows(ev, rows, a4, d1, d2, n)
    top3Rows(rows, cons, n)
    return rows


NAK4 = 8
TOP3_PT = 300.0


def resolvedRows(ev, rows, a4, d1, d2, n, nJets=NAK4):
    """The leading nJets AK4 jets (selection a4, pT order; nan-padded) with their UParT b score and the Delta R to the two
    hadronic-W quarks and to the b quarks of the hadronic and leptonic tops (the resolved category)."""
    for k, b in (('pt', 'pt'), ('eta', 'eta'), ('phi', 'phi'), ('mass', 'mass'), ('b', 'btagUParTAK4B')):
        rows['ak4_' + k] = ak.to_numpy(ak.fill_none(ak.pad_none(ev['AK4Jet_' + b][a4], nJets, clip=True),
                                                    np.nan)).astype(np.float32)
    e, ph = rows['ak4_eta'], rows['ak4_phi']
    rows['ak4_dRq1'] = vpolio.deltaR(e, ph, d1[1][:, None], d1[2][:, None]).astype(np.float32)
    rows['ak4_dRq2'] = vpolio.deltaR(e, ph, d2[1][:, None], d2[2][:, None]).astype(np.float32)
    gp = ev.GenPart_pdgId
    mom = ev.GenPart_genPartIdxMother
    momId = ak.where(mom >= 0, gp[ak.where(mom >= 0, mom, 0)], 0)
    sV = np.sign(rows['V_id'])
    for name, same in (('bHad', True), ('bLep', False)):
        # t -> b W+: the b of the top carrying the hadronic W has the sign of that W's pdgId
        isB = (abs(gp) == 5) & (abs(momId) == 6) & ((np.sign(gp) == ak.from_numpy(sV)) == same)
        be = ak.to_numpy(ak.fill_none(ak.firsts(ev.GenPart_eta[isB]), np.nan)).astype(float)
        bp = ak.to_numpy(ak.fill_none(ak.firsts(ev.GenPart_phi[isB]), np.nan)).astype(float)
        rows['ak4_dR' + name] = vpolio.deltaR(e, ph, be[:, None], bp[:, None]).astype(np.float32)
        rows[name + '_eta'], rows[name + '_phi'] = be, bp


def top3Rows(rows, cons, n):
    """Three exclusive kT subjets of the candidate AK8 jet (pT > TOP3_PT, at least three constituents; make_merged.
    subjets3): the three-subjet mass, and for the W pair chosen by the mass closest to M_W ('mass') and as the pair
    without the most b-like subjet ('btag'; b-likeness of a subjet: the largest UParT score of the AK4 jets within
    Delta R 0.4 of it; 'mass' when no subjet has such a jet): its mass, pT, whether it matches the two W quarks
    (Delta R < 0.3 each), and its E1C estimators about the pair axis (energy, and charge kappa 0.5; finite-boost forms
    with the pair m/E and beta). Truth flag: the hadronic-top b and both W quarks within Delta R 0.8 of the jet."""
    import make_merged
    import make_variants
    from bvana import polar
    nC = np.bincount(cons['owner'], minlength=n)
    sel = np.flatnonzero((rows['jet_pt'] > TOP3_PT) & (nC >= 3))
    rows['top3_sel'] = np.isin(np.arange(n), sel)
    rows['top3_truthMerged'] = rows['contained'] & (vpolio.deltaR(rows['jet_eta'], rows['jet_phi'], rows['bHad_eta'],
                                                                  rows['bHad_phi']) < 0.8)
    keys = ['m3'] + ['%s_%s' % (c, k) for c in ('mass', 'btag') for k in ('mass', 'pt', 'correct')] + \
        ['%s__%s' % (c, k) for c in ('mass', 'btag') for k in make_variants.EVEN + make_variants.EXACT] + \
        ['%s__Q_%s' % (c, k) for c in ('mass', 'btag') for k in polar.CHARGE_ESTIMATORS]
    for k in keys:
        rows['top3_' + k] = np.full(n, np.nan, dtype=np.float32)
    if not len(sel):
        return
    keep = np.isin(cons['owner'], sel)
    remap = np.full(n, -1)
    remap[sel] = np.arange(len(sel))
    c = {'owner': remap[cons['owner'][keep]], 'e': cons['E'][keep], 'q': cons['charge'][keep]}
    pt, eta, phi = cons['pt'][keep], cons['eta'][keep], cons['phi'][keep]
    c['px'], c['py'], c['pz'] = pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)
    m = len(sel)
    P, label = make_merged.subjets3(c, {'event': np.arange(m)})
    put = lambda k, v: rows['top3_' + k].__setitem__(sel, np.asarray(v, dtype=np.float32))
    put('m3', make_merged.mass(P.sum(axis=1)))
    seta, sphi, _ = make_merged.etaPhi(P)
    pairMass = np.stack([make_merged.mass(P[:, i] + P[:, j]) for i, j in make_merged.PAIRS], axis=1)
    # b-likeness of a subjet: the largest UParT score of the AK4 jets within Delta R 0.4 of it (0 if none)
    dB = vpolio.deltaR(seta[:, :, None], sphi[:, :, None], rows['ak4_eta'][sel][:, None, :],
                       rows['ak4_phi'][sel][:, None, :])
    bs = np.where(dB < 0.4, np.nan_to_num(rows['ak4_b'][sel][:, None, :], nan=0.0), 0.0).max(axis=2)
    byMass = np.argmin(np.abs(pairMass - make_merged.MW), axis=1)
    choice = {'mass': byMass, 'btag': np.where(bs.max(axis=1) > 0, 2 - np.argmax(bs, axis=1), byMass)}
    r = np.arange(m)
    for name, ch in choice.items():
        i = np.array([make_merged.PAIRS[k][0] for k in ch])
        j = np.array([make_merged.PAIRS[k][1] for k in ch])
        W = P[r, i] + P[r, j]
        weta, wphi, wpt = make_merged.etaPhi(W)
        mW = make_merged.mass(W)
        put(name + '_mass', mW)
        put(name + '_pt', wpt)
        dq1 = vpolio.deltaR(seta, sphi, rows['q1_eta'][sel][:, None], rows['q1_phi'][sel][:, None])
        dq2 = vpolio.deltaR(seta, sphi, rows['q2_eta'][sel][:, None], rows['q2_phi'][sel][:, None])
        put(name + '_correct', ((dq1[r, i] < 0.3) & (dq2[r, j] < 0.3)) | ((dq1[r, j] < 0.3) & (dq2[r, i] < 0.3)))
        o = c['owner']
        inW = (label == i[o]) | (label == j[o])
        th, ph = polar.labCoordinates(wpt[o], weta[o], wphi[o], c['px'], c['py'], c['pz'])
        E = np.where(W[:, 0] > 0, W[:, 0], 1.0)
        g = make_variants.estimators(c, m, inW, c['e'], th, ph, mOverE=polar.massOverE(make_merged.mass2(W), E),
                                     beta=np.linalg.norm(W[:, 1:], axis=1) / E)
        gq = make_variants.estimators(c, m, inW, c['e'], th, ph, charge=c['q'], kappa=0.5)
        for k in make_variants.EVEN + make_variants.EXACT:
            put('%s__%s' % (name, k), g[k])
        for k in polar.CHARGE_ESTIMATORS:
            put('%s__Q_%s' % (name, k), gq[k])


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
