"""Shared tt l+jets definitions of the Vpol_tt_semi AN scripts: hadronic-W jets joined with the event-level truth
(vpolio.ttRecords), the true harmonics of both W, and the generator-level leptonic-W reconstruction.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis).
"""
import os

import numpy as np

import vpolcommon as vc
from bvana import joint, neutrino, spin

LUMI = 100.0          # fb^-1: projections are quoted per 100 fb^-1 (statistical sigma scales as 1/sqrt(L))
vc.LUMI = LUMI        # the event weights of vpolcommon.load are per vc.LUMI
MT = 172.5            # top mass of the simulation (MadGraph sm param card)
MW = 80.399           # W mass of the MadGraph sm param card
PT_RANGE = (200.0, 450.0)
SAMPLES = {'nominal': 'TTsemi', 'reseed': 'TTsemi_reseed', 'CP5-CR2': 'TTsemi_CP5CR2', 'Herwig 7': 'TTsemi_Herwig'}


def loadTT(sample):
    """Event-level tt truth (vpolio.ttRecords) with 'w' (events per vc.LUMI), or None."""
    p = os.path.join(vc.RECORDS, sample + '_tt.npz')
    if not os.path.exists(p):
        return None
    with np.load(p) as f:
        d = {k: f[k] for k in f.files}
    m = vc.meta(sample)
    d['w'] = np.full(len(d['event']), m['sigma_pb'] * 1e3 * vc.LUMI / m['nEvents'])
    return d


def loadJets(sample, variants=True):
    """Hadronic-W jets (vc.bosonJets 'TTsemi': matched, b outside) with pT in PT_RANGE, |eta| < 2.4 (true W pT, as the
    Vpol AN), joined with the event-level truth (prefix tt_) and the estimator variants."""
    d = vc.loadSample(sample)
    if variants:
        v = vc.loadSample(sample, 'variants')
        d.update({k: x for k, x in v.items() if k not in ('event', 'jetIdx', 'w')})
    t = loadTT(sample)
    k = vc.bosonJets('TTsemi', d) & (d['V_pt'] >= PT_RANGE[0]) & (d['V_pt'] < PT_RANGE[1]) & \
        (np.abs(d['V_eta']) < 2.4)
    d = {key: x[k] for key, x in d.items()}
    pos = np.searchsorted(t['event'], d['event'])
    ok = (pos < len(t['event'])) & (t['event'][np.minimum(pos, len(t['event']) - 1)] == d['event'])
    d = {key: x[ok] for key, x in d.items()}
    for key, x in t.items():
        if key not in ('event', 'w'):
            d['tt_' + key] = x[pos[ok]]
    return d


def p4(d, prefix):
    return spin.p4(d[prefix + 'pt'], d[prefix + 'eta'], d[prefix + 'phi'], d[prefix + 'mass']) if prefix + 'pt' in d \
        else spin.p4(d[prefix + 'Pt'], d[prefix + 'Eta'], d[prefix + 'Phi'], d[prefix + 'Mass'])


def leptonicSide(d, prefix='tt_'):
    """Lepton, neutrino and b four-vectors (4, n) of the leptonic top, and whether the fermion (d1) is the neutrino."""
    nuIsF = np.isin(np.abs(d[prefix + 'Wl_d1Id']), (12, 14, 16))
    f, fb = p4(d, prefix + 'Wl_d1'), p4(d, prefix + 'Wl_d2')
    nu, lep = np.where(nuIsF, f, fb), np.where(nuIsF, fb, f)
    return lep, nu, p4(d, prefix + 'tl_d1'), nuIsF


def anglesOf(W, f):
    """Helicity angles (theta, phi) of four-vector f in the rest frame of W (both (E, px, py, pz))."""
    pt = np.hypot(W[1], W[2])
    eta = np.arcsinh(W[3] / pt)
    phi = np.arctan2(W[2], W[1])
    m = np.sqrt(np.clip(W[0] ** 2 - W[1] ** 2 - W[2] ** 2 - W[3] ** 2, 0, None))
    fpt = np.hypot(f[1], f[2])
    return spin.helicityAngles((pt, eta, phi, m), (fpt, np.arcsinh(f[3] / fpt), np.arctan2(f[2], f[1]),
                                                     np.zeros_like(fpt)))


def leptonicAngles(d, method, prefix='tt_'):
    """Fermion helicity angles of the leptonic W, true ('true') or with the neutrino p_z from the W-mass constraint
    and the true neutrino p_T ('small', 'top': bvana.neutrino.choose)."""
    lep, nu, b, nuIsF = leptonicSide(d, prefix)
    if method == 'true':
        nr = nu
    else:
        pz = neutrino.choose(lep, nu[1], nu[2], method, b=b, mTop=MT, mW=MW)
        nr = neutrino.p4(nu[1], nu[2], pz)
    return anglesOf(lep + nr, np.where(nuIsF, nr, lep))


def dual(theta, phi):
    """Dual functions f_a (9, n) of a W decay (pMinus = 1)."""
    return joint.dualFunctions(theta, phi, 1.0)
