"""Tests of the directly generated transverse sample (Section "Polarized samples"): rho_00 of the hadronic W (both
charges, hard-process truth) in frame F, the top rest frame and the laboratory helicity frame; in frame F for the
generation variants (a reproduction with another seed, MadGraph's phase-space strategy sde_strategy 2, the W-pT
threshold at 120 instead of 180 GeV, helicity recycling off, Monte Carlo over helicities, no weight truncation in the
unweighting); the cos(theta) shape against the pure transverse form (direct and untruncated); the longitudinal and the
unpolarized samples without truncation, and the nominal unpolarized chain (TTsemi_tmpl0, 1, 3); MadGraph's cross sections of the polarized and unpolarized samples (records
meta.json); and the exactness of MadGraph's polarized matrix elements (gen/me_purity.py).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: vpolcommon.RECORDS/TTsemi_WT_lhe.npz and me_purity.json; /uscms_data/d3/srothman/vpolgen/<variant>/Events/run_01/
unweighted_events.lhe.gz for the variants (100k-200k events each) and the *_notrunc samples; the records
TTsemi_tmpl{0,1,3}_lhe.npz.
Outputs: numbers_mgtests.tex.
"""
import glob
import json
import os

import numpy as np

import anNumbers
import lheTruth as L
import vpolcommon as vc
from bvana import polar, spin

VARIANTS = {'TTsemi_WT_rep': 'Rep', 'TTsemi_WT_sde2': 'Sde', 'TTsemi_WT_cut120': 'Cut', 'TTsemi_WT_nohr': 'Nohr',
            'TTsemi_WT_nhel1': 'Nhel', 'TTsemi_WT_notrunc': 'Notrunc'}
# without MadGraph's weight truncation (gen/submit_lhe.py *_notrunc), and the nominal (truncated) unpolarized chain
NOTRUNC = {'TTsemi_W0_notrunc': 'LongNotrunc', 'TTsemi_chain_notrunc': 'ChainNotrunc'}
CHAIN = ['TTsemi_tmpl0', 'TTsemi_tmpl1', 'TTsemi_tmpl3']
GEN = '/uscms_data/d3/srothman/vpolgen'


def rho00(d, frame):
    W, f = L.p4(d, 'Wh'), L.p4(d, 'Wh_f')
    ref = {'F': L.p4(d, 'th') + L.p4(d, 'tl'), 'top': L.p4(d, 'th'), 'lab': None}[frame]
    th, _ = spin.helicityAnglesP4(W, f, ref)
    x = 2 - 5 * np.cos(th) ** 2
    return x.mean(), x.std() / np.sqrt(len(x))


def deltaF(d, sgn):
    """Delta of the hadronic W of charge sign sgn in frame F with its statistical uncertainty (bvana.spin.extract of the
    LHE angles; Delta is opposite for the two charges, so they are not pooled)."""
    k = np.sign(d['Wh_id']) == sgn
    th, ph = spin.helicityAnglesP4(*(L.p4(d, x)[:, k] for x in ('Wh', 'Wh_f')), (L.p4(d, 'th') + L.p4(d, 'tl'))[:, k])
    r, c = spin.extract(th, ph, 1.0)
    J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)
    i = polar.THETA.index('Delta')
    return (J9 @ r)[i], np.sqrt((J9 @ c @ J9.T)[i, i])


def lhe(sample):
    return L.read(glob.glob(os.path.join(GEN, sample, 'Events', 'run_*', 'unweighted_events.lhe.gz')))


def shapeChi2(d, transverse):
    """chi2 of the 20-bin cos(theta) distribution in frame F against the pure shape (transverse: 1 + c^2 + a c with a
    free; longitudinal: 1 - c^2), and the pulls of the two end bins."""
    th, _ = spin.helicityAnglesP4(L.p4(d, 'Wh'), L.p4(d, 'Wh_f'), L.p4(d, 'th') + L.p4(d, 'tl'))
    h, e = np.histogram(np.cos(th), 20, (-1, 1))
    x, bw = (e[1:] + e[:-1]) / 2, e[1] - e[0]
    # bin averages of c^2 add bw^2/12
    B = np.stack([1 + x ** 2 + bw ** 2 / 12, x], 1) if transverse else np.stack([1 - x ** 2 - bw ** 2 / 12], 1)
    coef = np.linalg.lstsq(B / np.sqrt(h)[:, None], h / np.sqrt(h), rcond=None)[0]
    pull = (h - B @ coef) / np.sqrt(B @ coef)
    return (pull ** 2).sum(), 20 - B.shape[1], pull[0], pull[-1]


def main():
    numbers = {}
    d = dict(np.load(vc.fetch('TTsemi_WT_lhe.npz')))
    for frame, key in (('F', 'F'), ('top', 'Top'), ('lab', 'Lab')):
        v, e = rho00(d, frame)
        numbers['mgFrame' + key] = '%.3f' % v
        numbers['mgFrameErr' + key] = '%.3f' % e
    for s, key in VARIANTS.items():
        dv = lhe(s)
        v, e = rho00(dv, 'F')
        numbers['mgVar' + key] = '%.4f' % v
        numbers['mgVarErr' + key] = '%.4f' % e
        if key == 'Notrunc':
            for sgn, ch in ((1, 'plus'), (-1, 'minus')):
                v_, e_ = deltaF(dv, sgn)
                numbers['mgDeltaNotruncT' + ch], numbers['mgDeltaErrNotruncT' + ch] = '%+.4f' % v_, '%.4f' % e_
            c2, ndf, p1, p2 = shapeChi2(dv, True)
            numbers['mgShapeChiNotrunc'], numbers['mgShapeNdf'] = '%.1f' % c2, '%d' % ndf
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        v_, e_ = deltaF(d, sgn)
        numbers['mgDeltaDirectT' + ch], numbers['mgDeltaErrDirectT' + ch] = '%+.4f' % v_, '%.4f' % e_
    c2, ndf, p1, p2 = shapeChi2(d, True)
    numbers['mgShapeChiDirect'] = '%.1f' % c2
    numbers['mgShapeEndLow'], numbers['mgShapeEndHigh'] = '%+.1f' % p1, '%+.1f' % p2
    for s, key in NOTRUNC.items():
        v, e = rho00(lhe(s), 'F')
        numbers['mg' + key] = '%.4f' % v
        numbers['mgErr' + key] = '%.4f' % e
    v, e = rho00({k: np.concatenate([x[k] for x in [dict(np.load(vc.fetch(c + '_lhe.npz')))
                                                         for c in CHAIN]]) for k in d}, 'F')
    numbers['mgChainTrunc'], numbers['mgErrChainTrunc'] = '%.4f' % v, '%.4f' % e
    sig = {k: vc.meta(s)['sigma_pb'] for k, s in (('L', 'TTsemi_W0'), ('T', 'TTsemi_WT'), ('All', 'TTsemi_chain'))}
    for k in ('L', 'T', 'All'):
        numbers['mgSigma' + k] = '%.2f' % sig[k]
    numbers['mgRatioT'] = '%.3f' % (sig['T'] / sig['All'])
    numbers['mgRatioL'] = '%.3f' % (sig['L'] / sig['All'])
    pur = json.load(open(vc.fetch('me_purity.json')))
    numbers['mgMeExactT'] = anNumbers.power10(pur['T'])
    numbers['mgMeExactL'] = anNumbers.power10(pur['L'])
    numbers['mgMePoints'] = '%d' % pur['T_points']
    anNumbers.writeNumbers('numbers_mgtests.tex', numbers, __file__)


if __name__ == '__main__':
    main()
