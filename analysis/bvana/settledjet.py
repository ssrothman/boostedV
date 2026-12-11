"""The settled boson-jet choice of ZX_careful steps 3-5 (bvana/jetstudy.py variants) on flat NANO columns: padded jet, AK4-jet and
generator-boson arrays, and `choose`, which runs one variant per event. Inputs `a` map flat branch names (e.g. RecoJet_pt) to
awkward arrays (an uproot chunk, or bvana.region.FlatEvents for NanoEvents). Used by jetSelectionStudy.py, bkgRejectionStudy.py and bvana regions.
"""
import awkward as ak
import numpy as np

from . import jetstudy as js
from .kinematics import deltaR

CHANNELS = ['Zmumu', 'Zee']
N8, N4 = 12, 24
JET_COLS_RECO = ['pt', 'eta', 'phi', 'mass', 'jetId', 'nConstituents', 'jecPt', 'rawPt', 'msoftdrop', 'axisSoftDropMass', 'tau1', 'tau2',
                 'n2b1'] + ['axis%s%s' % (a, f) for a in js.AXES for f in ('Eta', 'Phi', 'Status')]
JET_COLS_GEN = ['pt', 'eta', 'phi', 'mass', 'nConstituents', 'rawPt', 'axisSoftDropMass']
GENV = ['found', 'pdgId', 'pt', 'eta', 'phi', 'mass', 'q1_pt', 'q1_eta', 'q1_phi', 'q2_pt', 'q2_eta', 'q2_phi', 'dRqq']


def studyBranches():
    """NANO branches read by the jet and background studies (studies/jetSelectionStudy.py, leadingJetDiag.py)."""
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


def width(n, default):
    """Padding width: default, or every object of the busiest event if default is None."""
    return default if default is not None else max(1, int(n.max()) if len(n) else 1)


def jetsOf(a, gen, n8=N8):
    """Padded jets (n8 per event; None: no truncation) and the number of events with more jets than kept."""
    pre = 'GenJet_' if gen else 'RecoJet_'
    n = ak.to_numpy(ak.num(a[pre + 'pt']))
    n8 = width(n, n8)
    over = int((n > n8).sum())
    f = lambda c, fill=0.0, dtype=float: pad(a[pre + c], n8, fill, dtype)
    J = dict(valid=np.arange(n8)[None, :] < n[:, None], pt=f('pt'), eta=f('eta'), phi=f('phi'), mass=f('mass'), nCon=f('nConstituents', 0, np.int64),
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


def ak4Of(a, gen, L, n4=N4):
    """Padded selected AK4 jets (n4 per event; None: no truncation) and the number of events with more than kept."""
    pre = 'GenAK4Jet_' if gen else 'AK4Jet_'
    ok = (a[pre + 'pt'] > 20) & (abs(a[pre + 'eta']) < 2.4)
    if not gen:
        ok = ok & ((a[pre + 'jetId'] & 2) == 2)
    sel = lambda c: a[pre + c][ok]
    n = ak.to_numpy(ak.num(sel('pt')))
    n4 = width(n, n4)
    A = dict(pt=pad(sel('pt'), n4), eta=pad(sel('eta'), n4), phi=pad(sel('phi'), n4))
    valid = np.arange(n4)[None, :] < n[:, None]
    far = (deltaR(A['eta'], A['phi'], L['eta'][:, 0:1], L['phi'][:, 0:1]) >= 0.4) & (deltaR(A['eta'], A['phi'], L['eta'][:, 1:2], L['phi'][:, 1:2]) >= 0.4)
    A['ok'] = valid & far
    return A, int((n > n4).sum())


def bosonOf(a):
    V = {c: ak.to_numpy(a['GenHadV_' + c]).astype(float) for c in GENV}
    V['q1eta'], V['q1phi'], V['q2eta'], V['q2phi'] = V['q1_eta'], V['q1_phi'], V['q2_eta'], V['q2_phi']
    V['pdgId'] = np.abs(V['pdgId'])
    V['mV'] = np.vectorize(lambda p: js.MASS_OF.get(int(p), js.MZ))(V['pdgId']) if len(V['pdgId']) else V['pdgId']
    return V


def choose(a, channel, variant):
    """(selected, chosen jet index into the jet table, isBoson) per event of `a` for the reco channel and a jetstudy variant dict.
    Every jet and AK4 jet is considered (no padding truncation)."""
    J, _ = jetsOf(a, False, None)
    L = dict(eta=pad(a[channel + 'Leptons_eta'], 2), phi=pad(a[channel + 'Leptons_phi'], 2))
    A4, _ = ak4Of(a, False, L, None)
    Z = dict(pt=first(a[channel + 'Boson_pt']), phi=first(a[channel + 'Boson_phi']))
    V = bosonOf(a)
    bj, bf, bn = js.matchJets(J, V, js.MATCHES[variant['match']])
    has = V['found'] > 0        # without a hadronic boson the GenHadV columns are zero, not a direction
    bf, bn = bf & has, bn & has
    r = js.selectVariant(J, A4, L, Z, V, variant, bj, bf, bn)
    return r['selected'], r['chosen'], r['selBoson']
