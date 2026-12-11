"""Shared definitions of the Vpol_tt_semi AN scripts: the tt l+jets channel (samples of
analysis/studies/vpol/gen/make_lhe.py), its colour, the W pT bins, the W charges; the records written by
analysis/studies/vpol/make_records.py are read with analysis/studies/vpol/records.py.

Environment: mambaforge dev.
"""
import os

import numpy as np

# record input and weights (re-exported for the scripts)
from records import LUMI, RECORDS, chargeMask, fetch, load, loadSample, meta, release  # noqa: F401

PT_BINS = [200, 300, 450, 700, 1000]
# channel: (LaTeX label, matplotlib label, samples, Petroff-10 colour)
CHANNELS = {
    'TTsemi': (r'$t\bar t$ ($\ell$+jets)', r'$t\bar t$ ($\ell$+jets)', ['TTsemi'], '#832db6'),
}
# hadronic-W charge: (sign of V_id, LaTeX label, macro suffix, Petroff-10 colour)
CHARGES = ((1, '$W^+$', 'Plus', '#3f90da'), (-1, '$W^-$', 'Minus', '#bd1f01'))


def loadChannel(channel, kind):
    """Concatenated records of a channel's samples (None if a sample is missing)."""
    parts = []
    for s in CHANNELS[channel][2]:
        if not os.path.exists(fetch('%s_%s.npz' % (s, kind))):
            return None
        parts.append(load(s, kind))
    keys = set.intersection(*(set(p) for p in parts))
    return {k: np.concatenate([p.pop(k) for p in parts]) for k in keys}     # parts released column by column


def available(kind='jets'):
    return [c for c in CHANNELS if all(os.path.exists(os.path.join(RECORDS, '%s_%s.npz' % (s, kind)))
                                       for s in CHANNELS[c][2])]


def ptBinLabel(lo, hi):
    return '%d--%d' % (lo, hi) if np.isfinite(hi) else '$>%d$' % lo


def tagSelection(ch, d):
    """Generator-level acceptance proxy of the channel's tagging object; none in tt l+jets (no lepton kinematics in the
    records), an approximation stated in the AN."""
    if ch == 'TTsemi':
        return np.ones(len(d['rec_kind']), bool)
    raise KeyError(ch)


def channelSelection(ch, d):
    """Per jet row: the tag selection and an AK8 jet with pT > 200 GeV, |eta| < 2.4."""
    jet = (d['jet_pt'] > 200) & (np.abs(d['jet_eta']) < 2.4)
    return jet & tagSelection(ch, d)


def productionRho(ch, truth, lo, hi, parity=None, charge=None):
    """Spin params (9,) of the hadronic W before any decay-dependent selection: all bosons of the channel's truth
    records with the tag selection, |eta_V| < 2.4 and lo <= pT_V < hi (optionally only events of one event-number
    parity, and only W of one charge). This is the target of the extraction and the denominator of the response
    reweighting."""
    from bvana import spin
    k = tagSelection(ch, truth) & (np.abs(truth['V_eta']) < 2.4) & (truth['V_pt'] >= lo) & (truth['V_pt'] < hi)
    k &= chargeMask(truth, charge)
    if parity is not None:
        k &= truth['event'] % 2 == parity
    return spin.extract(truth['thetaStar'][k], truth['phiStar'][k], truth['pMinus'][k], weights=truth['w'][k])


def bosonJets(ch, d, charge=None):
    """Signal jets: matched to the hadronic W (Delta R < 0.6), not containing the b quark (Delta R > 0.8), optionally
    of one W charge."""
    m = d['matched'].astype(bool)
    if ch.startswith('TT'):
        m &= d['dRb'] > 0.8
    return m & chargeMask(d, charge)


# Background samples per channel (generator level); non-boson jets of the channel's own samples are added separately.
BACKGROUNDS = {'TTsemi': ['Wj']}
BKG_LABEL = {'Wj': r'$W(\ell\nu)$+jet'}

