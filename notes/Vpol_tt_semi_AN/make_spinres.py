"""Effect on the measured rho_00 of the l = 3, 4 moments of the simulated decay distribution (Section "The decay
distribution of the simulation"): the selected W jets of the 4M-event set (make_precision.load), per charge, used as
pseudo-data with the 16 moments <f_lm> (f_lm = P_l^m(cos theta) cos/sin(m phi), hard-process angles, measured over all
hadronic W in the window) removed by reweighting, w = 1 - a.f with <f f^T> a = <f> on that population (exact), and
fitted with the nominal response, which keeps them (energy-flow observables, even parameters, odd fixed). A spin-1 data
sample would lack the moments that the templates have, so the shift of rho_00 against the unweighted fit (absolute and
in units of the statistical sigma per 100 fb^-1) is the bias their presence in the templates causes.
Also the l = 3, 4 test (make_stages.higherMoments) per 4M sample and on the inclusive set TTsemi_incl0-9_r4.

Two steps:
    python3 make_spinres.py --compute   analysis: records and fits (condor with submit_an.py --lazy; quick.py)
    python3 make_spinres.py             report: macros from the result (seconds)
Environment: coffea container (condor) or mambaforge dev (PYTHONPATH as make_precision.py); the report reads no
records.
Inputs: analysis: records (jets, variants, tt, lhe) of TTsemi_tmpl0-9_r4, lhe of TTsemi_incl0-9_r4; report:
result_spinres.json (anResults.readResult: env VPOL_RESULTS, else anResults.RESULTS) and numbers_precision.tex (the
statistical sigma).
Outputs: analysis: result_spinres.json (anResults.writeResult; contents in compute()); report: numbers_spinres.tex.
"""
import argparse
import os

import numpy as np
from scipy.special import lpmv
from scipy.stats import chi2 as chi2dist

import anNumbers
import anResults
from bvana import polar
from vpolconst import EVEN_EST
# record modules load when the analysis step first uses them (reportguard.py)
rec = anResults.lazyImport('records')
tc = anResults.lazyImport('ttcommon')
mp = anResults.lazyImport('make_precision')
ms = anResults.lazyImport('make_stages')

# record columns read here besides the loaders' own (records.setColumns)
COLUMNS = ['V_id'] + ['E3d__' + e for e in EVEN_EST]


def basis(c, phi):
    """The 16 functions f_lm = P_l^m(c) cos/sin(m phi), l = 3, 4."""
    f = []
    for l in (3, 4):
        for m in range(l + 1):
            P = lpmv(m, l, c)
            f.append(P * np.cos(m * phi))
            if m:
                f.append(P * np.sin(m * phi))
    return np.array(f)


def compute():
    """The result, unrounded. Per W charge (charges: plus, minus): shift (fitted rho_00 with the moments removed minus
    the unweighted fit), perSample ([chi2, ndf] of the
    l = 3, 4 test per sample of make_stages.NOMINAL, in order) and incl ([chi2, ndf] on TTsemi_incl0-9_r4). meta:
    samples, quick stride."""
    R = {'meta': {'script': os.path.basename(__file__), 'samples': list(ms.NOMINAL), 'quickStride': rec.quickStride()},
         'charges': {}}
    mp.TEMPLATES[:] = ms.NOMINAL
    rec.setColumns(COLUMNS)
    d = mp.load()
    E = rec.cols(d, 'E3d', rec.EVEN_EST, slice(None))
    ok = np.all(np.isfinite(E), axis=0)
    cA, pA, ptA, etaA, sA, wA = ms.hardAngles(ms.NOMINAL)
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        kA = (sA == sgn) & (ptA >= 200) & (ptA < 450) & (np.abs(etaA) < 2.4)
        fA = basis(cA[kA], pA[kA])
        moments = np.average(fA, axis=1, weights=wA[kA])
        a = np.linalg.solve((fA * wA[kA]) @ fA.T / wA[kA].sum(), moments)
        k = ok & (np.sign(d['V_id']) == sgn)
        th, ph, w = d['thetaStar'][k], d['phiStar'][k], d['w'][k]
        g = E[:, k]
        r0 = tc.productionRhoHP(mp.TEMPLATES[0], sgn)
        t0 = polar.paramsToTheta(r0)
        resp = polar.responseMatrix(g, th, ph, np.ones(len(th)), r0, w)
        fixed = dict(zip(polar.ODD, t0[5:]))
        f = basis(np.cos(th), ph)
        rw = 1 - a @ f
        nom = polar.fitTheta(*polar.meanAndCov(g, w), resp, polar.EVEN, fixed)
        alt = polar.fitTheta(*polar.meanAndCov(g, w * rw), resp, polar.EVEN, fixed)[0]
        shift = alt[0] - nom[0][0]
        R['charges'][ch] = {'shift': shift}
        print(ch, 'shift', shift, flush=True)
    # does the W- excess of the l = 3, 4 test reproduce: each 4M sample alone (summed chi2), and the independent
    # inclusive decay-chain set
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        per = []
        for smp in ms.NOMINAL + [None]:
            c_, p_, pt_, eta_, s_, w_ = ms.hardAngles([smp] if smp else ['TTsemi_incl%d_r4' % i for i in range(10)])
            kk = (s_ == sgn) & (pt_ >= 200) & (pt_ < 450) & (np.abs(eta_) < 2.4)
            per.append(ms.higherMoments(c_[kk], p_[kk], w_[kk]))
        R['charges'][ch].update(perSample=per[:-1], incl=per[-1])
    return R


def report(R):
    """The macros from the result of compute()."""
    numbers = {}
    for ch in ('plus', 'minus'):
        C = R['charges'][ch]
        numbers['srShiftRhoZero' + ch] = '%+.5f' % C['shift']
        sigStat = float(anNumbers.readNumbers('numbers_precision.tex')['precEvenRhoZero' + ch])
        numbers['srShiftRel' + ch] = '%.2f' % (abs(C['shift']) / sigStat)
        c2, nd = map(sum, zip(*C['perSample']))
        numbers['srPerSampleChi' + ch], numbers['srPerSampleNdf' + ch] = '%.0f' % c2, '%d' % nd
        numbers['srPerSampleProb' + ch] = '%.2f' % chi2dist.sf(c2, nd)
        numbers['srInclChi' + ch], numbers['srInclProb' + ch] = '%.0f' % C['incl'][0], '%.2f' % chi2dist.sf(*C['incl'])
    anNumbers.writeNumbers('numbers_spinres.tex', numbers, __file__)


def main():
    ap = argparse.ArgumentParser(description='analysis step with --compute, else the report step')
    ap.add_argument('--compute', action='store_true', help='fit the records and write result_spinres.json')
    if ap.parse_args().compute:
        print('wrote ' + anResults.writeResult('spinres', compute()))
        return
    R = anResults.readResult('spinres')
    print('read %s: %s' % (anResults.location('result_spinres.json'), R['meta']))
    report(R)


if __name__ == '__main__':
    main()
