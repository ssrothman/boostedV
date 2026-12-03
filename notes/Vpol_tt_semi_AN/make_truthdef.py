"""Definition of the truth (Section "Truth"): hard-process (LHE) against shower-level (Pythia bottom-copy W and its decay
products) decay angles of the same events. The shower moves the W (it absorbs the recoil of radiation from the b quark of
its top), and the decay products move with it, so the helicity angles change.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: vpolcommon.RECORDS/<sample>_{lhe,tt}.npz for the samples of SAMPLES (events paired by lheTruth.match).
Per sample: the fraction of events paired, the median and 99% quantile of |Delta cos theta| (lab helicity frame), and
the shift of rho_00 (lab frame, both charges) from the hard-process to the shower-level angles, with its statistical
uncertainty from the paired differences.
Outputs: numbers_truthdef.tex.
"""
import os

import numpy as np

import anNumbers
import lheTruth as L
import vpolcommon as vc
from bvana import spin

SAMPLES = {'TTsemi_chain': 'Chain', 'TTsemi_W0': 'Long', 'TTsemi_WT': 'Trans'}


def main():
    numbers = {}
    for s, key in SAMPLES.items():
        lhe = dict(np.load(os.path.join(vc.RECORDS, s + '_lhe.npz')))
        tt = dict(np.load(os.path.join(vc.RECORDS, s + '_tt.npz')))
        iL, iT = L.match(lhe, tt)
        th, _ = spin.helicityAnglesP4(L.p4(lhe, 'Wh')[:, iL], L.p4(lhe, 'Wh_f')[:, iL])
        cL, cS = np.cos(th), tt['Wh_cosTheta'][iT]
        d = 5 * (cL ** 2 - cS ** 2)                   # rho_00 = 2 - 5 <cos^2>, per-event difference shower - LHE
        numbers['tdMatch' + key] = '%.1f' % (100 * len(iL) / len(lhe['weight']))
        numbers['tdDcosMedian' + key] = '%.4f' % np.median(np.abs(cS - cL))
        numbers['tdDcosQ' + key] = '%.2f' % np.quantile(np.abs(cS - cL), 0.99)
        numbers['tdShift' + key] = '%+.4f' % d.mean()
        numbers['tdShiftErr' + key] = '%.4f' % (d.std() / np.sqrt(len(d)))
    anNumbers.writeNumbers('numbers_truthdef.tex', numbers, __file__)


if __name__ == '__main__':
    main()
