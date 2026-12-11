"""Effect on the measured rho_00 of the l = 3, 4 moments of the simulated decay distribution (Section "The decay
distribution of the simulation"): the selected W jets of the 4M-event set (make_precision.load), per charge, used as
pseudo-data with the 16 moments <f_lm> (f_lm = P_l^m(cos theta) cos/sin(m phi), hard-process angles, measured over all
hadronic W in the window) removed by reweighting, w = 1 - a.f with <f f^T> a = <f> on that population (exact), and
fitted with the nominal response, which keeps them (energy-flow observables, even parameters, odd fixed). A spin-1 data
sample would lack the moments that the templates have, so the shift of rho_00 against the unweighted fit (absolute and
in units of the statistical sigma per 100 fb^-1) is the bias their presence in the templates causes.
Environment: coffea container (condor, submit_an.py --lazy) or mambaforge dev (PYTHONPATH as make_precision.py).
Also the l = 3, 4 test (make_stages.higherMoments) per 4M sample and on the inclusive set TTsemi_incl0-9_r4.
Inputs: records (jets, variants, tt, lhe) of TTsemi_tmpl0-9_r4; lhe of TTsemi_incl0-9_r4. Outputs: numbers_spinres.tex.
"""
import numpy as np
from scipy.special import lpmv

import anNumbers
import make_precision as mp
import make_stages as ms
import records as rec
import ttcommon as tc
from bvana import polar

# record columns read here besides the loaders' own (records.setColumns)
COLUMNS = ['V_id'] + ['E3d__' + e for e in rec.EVEN_EST]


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


def main():
    numbers = {}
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
        sigStat = float(anNumbers.readNumbers('numbers_precision.tex')['precEvenRhoZero' + ch])
        numbers['srShiftRhoZero' + ch] = '%+.5f' % shift
        numbers['srShiftRel' + ch] = '%.2f' % (abs(shift) / sigStat)
        print(ch, 'shift', shift, 'rel', abs(shift) / sigStat, flush=True)
    # does the W- excess of the l = 3, 4 test reproduce: each 4M sample alone (summed chi2), and the independent
    # inclusive decay-chain set
    from scipy.stats import chi2 as chi2dist
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        per = []
        for smp in ms.NOMINAL + [None]:
            c_, p_, pt_, eta_, s_, w_ = ms.hardAngles([smp] if smp else ['TTsemi_incl%d_r4' % i for i in range(10)])
            kk = (s_ == sgn) & (pt_ >= 200) & (pt_ < 450) & (np.abs(eta_) < 2.4)
            per.append(ms.higherMoments(c_[kk], p_[kk], w_[kk]))
        c2, nd = map(sum, zip(*per[:-1]))
        numbers['srPerSampleChi' + ch], numbers['srPerSampleNdf' + ch] = '%.0f' % c2, '%d' % nd
        numbers['srPerSampleProb' + ch] = '%.2f' % chi2dist.sf(c2, nd)
        numbers['srInclChi' + ch], numbers['srInclProb' + ch] = '%.0f' % per[-1][0], '%.2f' % chi2dist.sf(*per[-1])
    anNumbers.writeNumbers('numbers_spinres.tex', numbers, __file__)


if __name__ == '__main__':
    main()
