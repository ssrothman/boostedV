"""Shared definitions of the Vpol_tt_semi AN scripts: the tt l+jets channel (samples of
analysis/studies/vpol/gen/make_lhe.py), its colour, the W pT bins, the W charges, and loading of the records written by
analysis/studies/vpol/make_records.py.

Environment: mambaforge dev.
"""
import json
import os
import subprocess

import numpy as np

RECORDS = os.environ.get('VPOL_RECORDS', '/uscms_data/d3/srothman/vpolgen/records')   # env: condor jobs
# condor jobs of submit_an.py --lazy: records missing from RECORDS are copied from this EOS directory when first read,
# and the .npz files are deleted after reading, so that a job needs disk for one sample at a time
EOS = os.environ.get('VPOL_EOS')


def fetch(name):
    """Path of the record file `name` in RECORDS, copied from EOS first when missing there (lazy jobs)."""
    p = os.path.join(RECORDS, name)
    if EOS and not os.path.exists(p):
        subprocess.run(['xrdcp', '-s', EOS + '/' + name, p], check=False)
    return p


def release(p):
    """Deletes a lazily fetched .npz after it has been read."""
    if EOS and p.endswith('.npz') and os.path.exists(p):
        os.remove(p)
LUMI = 100.0                      # fb^-1, the luminosity of the projections
PT_BINS = [200, 300, 450, 700, 1000]
# channel: (LaTeX label, matplotlib label, samples, Petroff-10 colour)
CHANNELS = {
    'TTsemi': (r'$t\bar t$ ($\ell$+jets)', r'$t\bar t$ ($\ell$+jets)', ['TTsemi'], '#832db6'),
}
# hadronic-W charge: (sign of V_id, LaTeX label, macro suffix, Petroff-10 colour)
CHARGES = ((1, '$W^+$', 'Plus', '#3f90da'), (-1, '$W^-$', 'Minus', '#bd1f01'))


def meta(sample):
    with open(fetch(sample + '_meta.json')) as f:
        return json.load(f)


def load(sample, kind):
    """dict of numpy arrays of <sample>_<kind>.npz (kind 'jets' or 'truth'), plus 'w' = sigma L / N per row
    (events per LUMI)."""
    p = fetch('%s_%s.npz' % (sample, kind))
    with np.load(p) as f:
        d = {k: f[k] for k in f.files}
    release(p)
    m = meta(sample)
    d['w'] = np.full(len(d['event']), m['sigma_pb'] * 1e3 * LUMI / m['nEvents'])
    return d


def loadChannel(channel, kind):
    """Concatenated records of a channel's samples (None if a sample is missing)."""
    parts = []
    for s in CHANNELS[channel][2]:
        if not os.path.exists(fetch('%s_%s.npz' % (s, kind))):
            return None
        parts.append(load(s, kind))
    keys = set.intersection(*(set(p) for p in parts))
    return {k: np.concatenate([p[k] for p in parts]) for k in keys}


def available(kind='jets'):
    return [c for c in CHANNELS if all(os.path.exists(os.path.join(RECORDS, '%s_%s.npz' % (s, kind)))
                                       for s in CHANNELS[c][2])]


def ptBinLabel(lo, hi):
    return '%d--%d' % (lo, hi) if np.isfinite(hi) else '$>%d$' % lo


def chargeMask(d, charge):
    """Rows whose hadronic W has the sign `charge` of V_id (+1, -1; None: all rows)."""
    return np.ones(len(d['V_id']), bool) if charge is None else np.sign(d['V_id']) == charge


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


def loadSample(sample, kind='jets'):
    return load(sample, kind) if os.path.exists(fetch('%s_%s.npz' % (sample, kind))) else None
