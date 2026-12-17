"""Tests of the directly generated transverse sample (appendix "Generation of the top decays", the MadGraph decay
chain): rho_00 of the hadronic W (both charges, hard-process truth) in frame F, the top rest frame and the laboratory
helicity frame; in frame F for the generation variants (a reproduction with another seed, MadGraph's phase-space
strategy sde_strategy 2, the W-pT threshold at 120 instead of 180 GeV, helicity recycling off, Monte Carlo over
helicities, no weight truncation in the unweighting); the cos(theta) shape against the pure transverse form (direct and
untruncated); the longitudinal and the unpolarized samples without truncation, and the nominal unpolarized chain
(TTsemi_tmpl0, 1, 3); MadGraph's cross sections of the polarized and unpolarized samples (records meta.json); and the
exactness of MadGraph's polarized matrix elements (gen/me_purity.py).

Two steps:
    python3 make_mgtests.py --compute    analysis: records and LHE files (about two minutes, local: the LHE files are on
                                         NFS, which the condor workers do not mount)
    python3 make_mgtests.py              report: macros from the result (seconds)
Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:
<this directory>; fsspec-xrootd for the records on EOS); the report reads no records.
Inputs: analysis: records TTsemi_WT_lhe.npz, TTsemi_tmpl{0,1,3}_lhe.npz, the _meta.json of TTsemi_W0, TTsemi_WT and
TTsemi_chain, and me_purity.json (records.readNpz / meta / fetch: VPOL_RECORDS, else EOS records.EOS_DIRS); the
MadGraph LHE files of the variants and the *_notrunc samples (100k-200k events each), durable copies in
MGTESTS/<variant>/unweighted_events.lhe.gz (env VPOL_MGTESTS, else vpolinputs/mgtests/, MANIFEST.md there; the
originals are the MadGraph run directories /uscms_data/d3/srothman/vpolgen/<variant>/Events/run_01/). Report:
result_mgtests.json (anResults.readResult).
Outputs: analysis: result_mgtests.json; report: numbers_mgtests.tex.
"""
import argparse
import hashlib
import json
import os

import numpy as np

import anNumbers
import anResults
from bvana import polar, spin

rec = anResults.lazyImport('records')
L = anResults.lazyImport('lheTruth')

VARIANTS = {'TTsemi_WT_rep': 'Rep', 'TTsemi_WT_sde2': 'Sde', 'TTsemi_WT_cut120': 'Cut', 'TTsemi_WT_nohr': 'Nohr',
            'TTsemi_WT_nhel1': 'Nhel', 'TTsemi_WT_notrunc': 'Notrunc'}
# without MadGraph's weight truncation (gen/submit_lhe.py *_notrunc), and the nominal (truncated) unpolarized chain
NOTRUNC = {'TTsemi_W0_notrunc': 'LongNotrunc', 'TTsemi_chain_notrunc': 'ChainNotrunc'}
CHAIN = ['TTsemi_tmpl0', 'TTsemi_tmpl1', 'TTsemi_tmpl3']
MGTESTS = os.environ.get('VPOL_MGTESTS', '/uscms_data/d3/srothman/vpolgen/vpolinputs/mgtests')
INPUTS = []        # files read by the analysis step: {path, size, sha256}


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


def note(path):
    with open(path, 'rb') as f:
        INPUTS.append({'path': path, 'size': os.path.getsize(path), 'sha256': hashlib.file_digest(f, 'sha256').hexdigest()})
    return path


def lhe(sample):
    return L.read([note(os.path.join(MGTESTS, sample, 'unweighted_events.lhe.gz'))])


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


def compute():
    R = {}
    d = rec.loadLHE('TTsemi_WT')
    R['frame'] = {key: rho00(d, frame) for frame, key in (('F', 'F'), ('top', 'Top'), ('lab', 'Lab'))}
    R['variants'] = {}
    for s, key in VARIANTS.items():
        dv = lhe(s)
        R['variants'][key] = rho00(dv, 'F')
        if key == 'Notrunc':
            R['deltaNotrunc'] = {ch: deltaF(dv, sgn) for sgn, ch in ((1, 'plus'), (-1, 'minus'))}
            R['shapeNotrunc'] = shapeChi2(dv, True)
    R['deltaDirect'] = {ch: deltaF(d, sgn) for sgn, ch in ((1, 'plus'), (-1, 'minus'))}
    R['shapeDirect'] = shapeChi2(d, True)
    R['notrunc'] = {key: rho00(lhe(s), 'F') for s, key in NOTRUNC.items()}
    R['chainTrunc'] = rho00({k: np.concatenate([x[k] for x in [rec.loadLHE(c) for c in CHAIN]]) for k in d}, 'F')
    R['sigma'] = {k: rec.meta(s)['sigma_pb'] for k, s in (('L', 'TTsemi_W0'), ('T', 'TTsemi_WT'), ('All', 'TTsemi_chain'))}
    R['purity'] = json.load(open(rec.fetch('me_purity.json')))
    R['meta'] = {'script': os.path.basename(__file__), 'quickStride': rec.quickStride(),
                 'samples': INPUTS + [{'path': 'record %s' % n, 'size': None, 'sha256': None} for n in
                                      ['TTsemi_WT_lhe.npz'] + ['%s_lhe.npz' % c for c in CHAIN] +
                                      ['%s_meta.json' % s for s in ('TTsemi_W0', 'TTsemi_WT', 'TTsemi_chain')] +
                                      ['me_purity.json']]}
    print(anResults.writeResult('mgtests', R))


def report():
    R = anResults.readResult('mgtests')
    numbers = {}
    for key, (v, e) in R['frame'].items():
        numbers['mgFrame' + key] = '%.3f' % v
        numbers['mgFrameErr' + key] = '%.3f' % e
    for key, (v, e) in R['variants'].items():
        numbers['mgVar' + key] = '%.4f' % v
        numbers['mgVarErr' + key] = '%.4f' % e
    for src, tag in (('deltaNotrunc', 'Notrunc'), ('deltaDirect', 'Direct')):
        for ch, (v_, e_) in R[src].items():
            numbers['mgDelta%sT%s' % (tag, ch)], numbers['mgDeltaErr%sT%s' % (tag, ch)] = '%+.4f' % v_, '%.4f' % e_
    c2, ndf, p1, p2 = R['shapeNotrunc']
    numbers['mgShapeChiNotrunc'], numbers['mgShapeNdf'] = '%.1f' % c2, '%d' % ndf
    c2, ndf, p1, p2 = R['shapeDirect']
    numbers['mgShapeChiDirect'] = '%.1f' % c2
    numbers['mgShapeEndLow'], numbers['mgShapeEndHigh'] = '%+.1f' % p1, '%+.1f' % p2
    for key, (v, e) in R['notrunc'].items():
        numbers['mg' + key] = '%.4f' % v
        numbers['mgErr' + key] = '%.4f' % e
    numbers['mgChainTrunc'], numbers['mgErrChainTrunc'] = '%.4f' % R['chainTrunc'][0], '%.4f' % R['chainTrunc'][1]
    sig = R['sigma']
    for k in ('L', 'T', 'All'):
        numbers['mgSigma' + k] = '%.2f' % sig[k]
    numbers['mgRatioT'] = '%.3f' % (sig['T'] / sig['All'])
    numbers['mgRatioL'] = '%.3f' % (sig['L'] / sig['All'])
    pur = R['purity']
    numbers['mgMeExactT'] = anNumbers.power10(pur['T'])
    numbers['mgMeExactL'] = anNumbers.power10(pur['L'])
    numbers['mgMePoints'] = '%d' % pur['T_points']
    anNumbers.writeNumbers('numbers_mgtests.tex', numbers, __file__)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--compute', action='store_true')
    compute() if ap.parse_args().compute else report()


if __name__ == '__main__':
    main()
