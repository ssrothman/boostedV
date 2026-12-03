"""Tests of the directly generated transverse sample (Section "Polarized samples"): rho_00 of the hadronic W (both
charges, hard-process truth) in frame F, the top rest frame and the laboratory helicity frame; in frame F for the
generation variants (a reproduction with another seed, MadGraph's phase-space strategy sde_strategy 2, the W-pT
threshold at 120 instead of 180 GeV); MadGraph's cross sections of the polarized and unpolarized samples (records
meta.json); and the exactness of MadGraph's polarized matrix elements (gen/me_purity.py).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: vpolcommon.RECORDS/TTsemi_WT_lhe.npz and me_purity.json; /uscms_data/d3/srothman/vpolgen/<variant>/Events/run_01/
unweighted_events.lhe.gz for the variants (100k events each).
Outputs: numbers_mgtests.tex.
"""
import glob
import json
import os

import numpy as np

import anNumbers
import lheTruth as L
import vpolcommon as vc
from bvana import spin

VARIANTS = {'TTsemi_WT_rep': 'Rep', 'TTsemi_WT_sde2': 'Sde', 'TTsemi_WT_cut120': 'Cut'}
GEN = '/uscms_data/d3/srothman/vpolgen'


def rho00(d, frame):
    W, f = L.p4(d, 'Wh'), L.p4(d, 'Wh_f')
    ref = {'F': L.p4(d, 'th') + L.p4(d, 'tl'), 'top': L.p4(d, 'th'), 'lab': None}[frame]
    th, _ = spin.helicityAnglesP4(W, f, ref)
    x = 2 - 5 * np.cos(th) ** 2
    return x.mean(), x.std() / np.sqrt(len(x))


def main():
    numbers = {}
    d = dict(np.load(os.path.join(vc.RECORDS, 'TTsemi_WT_lhe.npz')))
    for frame, key in (('F', 'F'), ('top', 'Top'), ('lab', 'Lab')):
        v, e = rho00(d, frame)
        numbers['mgFrame' + key] = '%.3f' % v
        numbers['mgFrameErr' + key] = '%.3f' % e
    for s, key in VARIANTS.items():
        dv = L.read(glob.glob(os.path.join(GEN, s, 'Events', 'run_*', 'unweighted_events.lhe.gz')))
        v, e = rho00(dv, 'F')
        numbers['mgVar' + key] = '%.3f' % v
        numbers['mgVarErr' + key] = '%.3f' % e
    sig = {k: vc.meta(s)['sigma_pb'] for k, s in (('L', 'TTsemi_W0'), ('T', 'TTsemi_WT'), ('All', 'TTsemi_chain'))}
    for k in ('L', 'T', 'All'):
        numbers['mgSigma' + k] = '%.2f' % sig[k]
    numbers['mgRatioT'] = '%.3f' % (sig['T'] / sig['All'])
    numbers['mgRatioL'] = '%.3f' % (sig['L'] / sig['All'])
    pur = json.load(open(os.path.join(vc.RECORDS, 'me_purity.json')))
    numbers['mgMeExactT'] = '%.0e' % pur['T']
    numbers['mgMeExactL'] = '%.0e' % pur['L']
    numbers['mgMePoints'] = '%d' % pur['T_points']
    anNumbers.writeNumbers('numbers_mgtests.tex', numbers, __file__)


if __name__ == '__main__':
    main()
