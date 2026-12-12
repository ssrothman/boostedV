"""Records of fully merged hadronic top jets: the W candidate inside the top jet and its E1C estimators.

Environment: coffea container (fastjet), PYTHONPATH=analysis:analysis/studies/vpol. Usage:
    python make_merged.py <sample> [--dir DIR]
Inputs DIR/ntuples/<sample>/*.root; output DIR/records/<sample>_merged.npz, one row per kept jet (vpolio.records:
leading two AK8 jets with pT > 200 GeV) within Delta R 0.6 of the hadronic top whose three quarks are all within
Delta R 0.8 of the jet axis. The jet constituents are reclustered into exactly three exclusive kT subjets; the W
candidate is a pair of them, chosen either by the pair mass closest to M_W ('mass') or as the two subjets other than
the one closest to the true b quark ('bTruth', an ideal subjet b tag). For each choice: the candidate's constituents
give the bvana.polar estimators about the candidate axis (energy weights; charge weights kappa = 0.5; finite-boost
forms with the candidate m/E and beta), the candidate mass, and whether its subjets match the two W quarks
(Delta R < 0.3 each). Truth: the hadronic W's lab helicity angles and the event-level tt record (prefix tt_).
"""
import argparse
import glob
import os

import awkward as ak
import fastjet
import numpy as np

from bvana import polar
import make_variants
import vpolio

MW = 80.4
CHOICES = ('mass', 'bTruth')


def subjets3(c, rows):
    """Exclusive kT 3-subjet clustering of each jet's constituents: subjet four-vectors (n, 3, 4) and the subjet
    index (0-2) of every constituent."""
    n = len(rows['event'])
    counts = np.bincount(c['owner'], minlength=n)
    parts = ak.zip({'px': ak.unflatten(c['px'], counts), 'py': ak.unflatten(c['py'], counts),
                    'pz': ak.unflatten(c['pz'], counts), 'E': ak.unflatten(c['e'], counts)})
    cs = fastjet.ClusterSequence(parts, fastjet.JetDefinition(fastjet.kt_algorithm, 1.0))
    sj = cs.exclusive_jets(3)
    idx = cs.exclusive_jets_constituent_index(3)
    P = np.stack([ak.to_numpy(sj[k]) for k in ('E', 'px', 'py', 'pz')], axis=-1)          # (n, 3, 4)
    label = np.empty(len(c['owner']), int)
    start = np.concatenate([[0], np.cumsum(counts)])
    for s in range(3):
        inner = ak.flatten(idx[:, s]) + ak.flatten(ak.broadcast_arrays(start[:-1], idx[:, s])[0])
        label[ak.to_numpy(inner)] = s
    return P, label


def mass2(P):
    return P[..., 0] ** 2 - P[..., 1] ** 2 - P[..., 2] ** 2 - P[..., 3] ** 2


def mass(P):
    return np.sqrt(np.clip(mass2(P), 0, None))


def etaPhi(P):
    pt = np.hypot(P[..., 1], P[..., 2])
    return np.arcsinh(P[..., 3] / np.where(pt > 0, pt, 1e-9)), np.arctan2(P[..., 2], P[..., 1]), pt


PAIRS = [(0, 1), (0, 2), (1, 2)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sample')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    a = ap.parse_args()
    files = sorted(glob.glob(os.path.join(a.dir, 'ntuples', a.sample, '*.root')))
    rows, c = make_variants.jetConstituents(files)
    tt = vpolio.ttRecords(files)
    pos = np.searchsorted(tt['event'], rows['event'])
    has = (pos < len(tt['event'])) & (tt['event'][np.minimum(pos, len(tt['event']) - 1)] == rows['event'])
    pos = np.minimum(pos, len(tt['event']) - 1)
    T = lambda k: np.where(has, tt[k][pos], np.nan)
    dR = lambda e1, p1, e2, p2: vpolio.deltaR(e1, p1, e2, p2)
    merged = has & (dR(rows['eta'], rows['phi'], T('th_eta'), T('th_phi')) < 0.6)
    for q in ('th_d1', 'Wh_d1', 'Wh_d2'):
        merged &= dR(rows['eta'], rows['phi'], T(q + 'Eta'), T(q + 'Phi')) < 0.8
    merged &= np.bincount(c['owner'], minlength=len(rows['event'])) >= 3       # three exclusive subjets need 3 particles
    keepJets = np.flatnonzero(merged)
    keepC = np.isin(c['owner'], keepJets)
    remap = np.full(len(rows['event']), -1)
    remap[keepJets] = np.arange(len(keepJets))
    c = {k: v[keepC] for k, v in c.items()}
    c['owner'] = remap[c['owner']]
    rows = {k: v[keepJets] for k, v in rows.items()}
    n = len(keepJets)
    P, label = subjets3(c, rows)
    out = {'event': rows['event'], 'jetIdx': rows['jetIdx'], 'jet_pt': rows['pt'], 'jet_eta': rows['eta']}
    for k in tt:
        if k != 'event':
            out['tt_' + k] = tt[k][pos[keepJets]]
    out['tt_present'] = np.ones(n, bool)
    seta, sphi, _ = etaPhi(P)
    pairMass = np.stack([mass(P[:, i] + P[:, j]) for i, j in PAIRS], axis=1)
    dRb = dR(seta, sphi, out['tt_th_d1Eta'][:, None], out['tt_th_d1Phi'][:, None])
    choice = {'mass': np.argmin(np.abs(pairMass - MW), axis=1),
              'bTruth': 2 - np.argmin(dRb, axis=1)}       # the pair without subjet s is PAIRS[2 - s]
    q1 = dR(seta, sphi, out['tt_Wh_d1Eta'][:, None], out['tt_Wh_d1Phi'][:, None])
    q2 = dR(seta, sphi, out['tt_Wh_d2Eta'][:, None], out['tt_Wh_d2Phi'][:, None])
    for name, ch in choice.items():
        i = np.array([PAIRS[k][0] for k in ch])
        j = np.array([PAIRS[k][1] for k in ch])
        W = P[np.arange(n), i] + P[np.arange(n), j]
        weta, wphi, wpt = etaPhi(W)
        out['%s_mass' % name] = mass(W)
        out['%s_pt' % name] = wpt
        r = np.arange(n)
        out['%s_correct' % name] = ((q1[r, i] < 0.3) & (q2[r, j] < 0.3)) | ((q1[r, j] < 0.3) & (q2[r, i] < 0.3))
        inW = (label == i[c['owner']]) | (label == j[c['owner']])
        o = c['owner']
        th, ph = polar.labCoordinates(wpt[o], weta[o], wphi[o], c['px'], c['py'], c['pz'])
        Pw = np.linalg.norm(W[:, 1:], axis=1)
        g = make_variants.estimators(c, n, inW, c['e'], th, ph, mOverE=polar.massOverE(mass2(W), W[:, 0]),
                                     beta=Pw / W[:, 0])
        gq = make_variants.estimators(c, n, inW, c['e'], th, ph, charge=c['q'], kappa=0.5)
        for k in make_variants.EVEN + make_variants.EXACT:
            out['%s__%s' % (name, k)] = g[k].astype(np.float32)
        for k in polar.CHARGE_ESTIMATORS:
            out['%s__Q_%s' % (name, k)] = gq[k].astype(np.float32)
    np.savez_compressed(os.path.join(a.dir, 'records', a.sample + '_merged.npz'), **out)
    print(a.sample, n, 'merged top jets')


if __name__ == '__main__':
    main()
