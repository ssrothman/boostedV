"""Shared definitions of the Vpol AN scripts: channels (samples of analysis/studies/vpol/gen/make_lhe.py), their
colours, the V pT bins, and loading of the records written by analysis/studies/vpol/make_records.py.

Environment: mambaforge dev.
"""
import json
import os

import numpy as np

RECORDS = '/uscms_data/d3/srothman/vpolgen/records'
LUMI = 300.0                      # fb^-1, the luminosity of the projections
PT_BINS = [200, 300, 450, 700, 1000]
# channel: (LaTeX label, matplotlib label, samples, Petroff-10 colour)
CHANNELS = {
    'ZllV': (r'$Z(\ell\ell)+V$', r'$Z(\ell\ell)+V$', ['ZllVqq_ZZ', 'ZllVqq_WZ'], '#3f90da'),
    'WlnV': (r'$W(\ell\nu)+V$', r'$W(\ell\nu)+V$', ['WlnVqq_WZ', 'WlnVqq_WW'], '#ffa90e'),
    'AV': (r'$\gamma+V$', r'$\gamma+V$', ['AVqq'], '#bd1f01'),
    'JV': (r'jet$+V$', r'jet$+V$', ['JVqq'], '#94a4a2'),
    'TTsemi': (r'$t\bar t$ ($\ell$+jets)', r'$t\bar t$ ($\ell$+jets)', ['TTsemi'], '#832db6'),
    'TThad': (r'$t\bar t$ (all-jets)', r'$t\bar t$ (all-jets)', ['TThad'], '#a96b59'),
    'VBSZllV': (r'VBS $Z(\ell\ell)+V$', r'VBS $Z(\ell\ell)+V$', ['VBS_ZllVqq_ZZ', 'VBS_ZllVqq_WZ'], '#e76300'),
    'VBSWlnV': (r'VBS $W(\ell\nu)+V$', r'VBS $W(\ell\nu)+V$', ['VBS_WlnVqq_WZ', 'VBS_WlnVqq_WW'], '#b9ac70'),
}
POLARIZED = {'Zj_chain': 'unpolarized', 'Zj_pol0': 'longitudinal', 'Zj_polT': 'transverse'}


def meta(sample):
    with open(os.path.join(RECORDS, sample + '_meta.json')) as f:
        return json.load(f)


def load(sample, kind):
    """dict of numpy arrays of <sample>_<kind>.npz (kind 'jets' or 'truth'), plus 'w' = sigma L / N per row
    (events per LUMI)."""
    with np.load(os.path.join(RECORDS, '%s_%s.npz' % (sample, kind))) as f:
        d = {k: f[k] for k in f.files}
    m = meta(sample)
    d['w'] = np.full(len(d['event']), m['sigma_pb'] * 1e3 * LUMI / m['nEvents'])
    return d


def loadChannel(channel, kind):
    """Concatenated records of a channel's samples (None if a sample is missing)."""
    parts = []
    for s in CHANNELS[channel][2]:
        if not os.path.exists(os.path.join(RECORDS, '%s_%s.npz' % (s, kind))):
            return None
        parts.append(load(s, kind))
    keys = set.intersection(*(set(p) for p in parts))
    return {k: np.concatenate([p[k] for p in parts]) for k in keys}


def available(kind='jets'):
    return [c for c in CHANNELS if all(os.path.exists(os.path.join(RECORDS, '%s_%s.npz' % (s, kind)))
                                       for s in CHANNELS[c][2])]


def ptBinLabel(lo, hi):
    return '%d--%d' % (lo, hi) if np.isfinite(hi) else '$>%d$' % lo


def tagSelection(ch, d):
    """Generator-level acceptance proxy of the channel's tagging object (from the truth record: leptonic boson or
    photon before its decay); independent of the hadronic V decay. Lepton-level cuts are not applied (no lepton
    kinematics in the records), an approximation stated in the AN."""
    if ch.startswith('VBS'):
        return tagSelection(ch[3:], d)
    rid, rk, rpt, reta = np.abs(d['rec_id']), d['rec_kind'], d['rec_pt'], np.abs(d['rec_eta'])
    if ch == 'ZllV':
        return (rk == 1) & (rid == 23) & (rpt > 150) & (reta < 2.4)
    if ch == 'WlnV':
        return (rk == 1) & (rid == 24) & (rpt > 150) & (reta < 2.4)
    if ch == 'AV':
        return (rk == 2) & (rpt > 200) & (reta < 1.44)
    if ch in ('JV', 'TThad', 'TTsemi'):
        return np.ones(len(rk), bool)
    raise KeyError(ch)


def channelSelection(ch, d):
    """Per jet row: the tag selection and an AK8 jet with pT > 200 GeV, |eta| < 2.4; jet+V and all-jets tt use an AK8
    trigger proxy (jet pT > 450 GeV)."""
    jet = (d['jet_pt'] > 200) & (np.abs(d['jet_eta']) < 2.4)
    if ch in ('JV', 'TThad'):
        jet &= d['jet_pt'] > 450
    return jet & tagSelection(ch, d)


def productionRho(ch, truth, lo, hi, parity=None):
    """Spin params (9,) of the hadronic V before any decay-dependent selection: all bosons of the channel's truth
    records with the tag selection, |eta_V| < 2.4 and lo <= pT_V < hi (optionally only events of one event-number
    parity). This is the target of the extraction and the denominator of the response reweighting."""
    from bvana import spin
    k = tagSelection(ch, truth) & (np.abs(truth['V_eta']) < 2.4) & (truth['V_pt'] >= lo) & (truth['V_pt'] < hi)
    if parity is not None:
        k &= truth['event'] % 2 == parity
    return spin.extract(truth['thetaStar'][k], truth['phiStar'][k], truth['pMinus'][k], weights=truth['w'][k])


def bosonJets(ch, d):
    """Signal jets: matched to the hadronic V (Delta R < 0.6) and, in tt, not containing the b quark (Delta R > 0.8)."""
    m = d['matched'].astype(bool)
    if ch.startswith('TT'):
        m &= d['dRb'] > 0.8
    return m


# Background samples per channel (generator level); non-boson jets of the channel's own samples are added separately.
BACKGROUNDS = {'ZllV': ['DYj'], 'WlnV': ['Wj', 'TTsemi'], 'AV': ['Aj'], 'JV': ['QCDjj'], 'TTsemi': ['Wj'],
               'TThad': ['QCDjj'], 'VBSZllV': ['DYj'], 'VBSWlnV': ['Wj', 'TTsemi']}
BKG_LABEL = {'DYj': r'$Z(\ell\ell)$+jet', 'Wj': r'$W(\ell\nu)$+jet', 'Aj': r'$\gamma$+jet', 'QCDjj': 'multijet',
             'TTsemi': r'$t\bar t$ ($\ell$+jets)'}


def loadSample(sample, kind='jets'):
    return load(sample, kind) if os.path.exists(os.path.join(RECORDS, '%s_%s.npz' % (sample, kind))) else None
