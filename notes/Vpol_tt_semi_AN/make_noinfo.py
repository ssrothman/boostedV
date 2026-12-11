"""How often the no-information rule of bvana.polar.precisionFromInformation errs, with toys at the template-to-data
ratio of the 4M-event set (precTemplRatio): eight estimators of decays drawn from a spin-1 density, the five even
harmonics plus three odd estimators carrying an amount A of their harmonic (A h + unit noise, as in the
TestTemplateNoise toys), a response from ratio x NDATA template events with NBOOT replicas, the data covariance from
NDATA events. Per A: the mean ratio of the raw information of an odd parameter (debiased + noise) to its template noise,
and the fraction of odd parameters declared without information. A = 0 gives the rate of false "information" verdicts;
the others the rate of false "no information" verdicts at a given information-to-noise ratio.
Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/tests). Inputs: numbers_precision.tex.
Outputs: numbers_noinfo.tex.
"""
import numpy as np

import anNumbers
from bvana import polar
from test_polar import TestTemplateNoise, sampleDecays

NDATA, NTOY, NBOOT = 5000, 40, 30
AMPS = (0.0, 0.05, 0.1, 0.2)
NAMES = {0.0: 'Zero', 0.05: 'A', 0.1: 'B', 0.2: 'C'}


def main():
    ratio = float(anNumbers.readNumbers('numbers_precision.tex')['precTemplRatioplus'])
    th = np.array([0.55, 0.02, 0.0, 0.08, 0.0, -0.25, 0.03, 0.0])
    r = polar.thetaToParams(th)
    numbers = {'niRatio': '%.1f' % ratio, 'niToys': '%d' % NTOY}
    for A in AMPS:
        rng = np.random.default_rng(int(1000 * A) + 5)
        rel, none = [], []
        for _ in range(NTOY):
            tT, pT = sampleDecays(rng, r, 1.0, int(ratio * NDATA))
            g = TestTemplateNoise.estimators(rng, tT, pT, A)
            resp = polar.responseMatrix(g, tT, pT, 1.0, r)
            tD, pD = sampleDecays(rng, r, 1.0, NDATA)
            cov = polar.meanAndCov(TestTemplateNoise.estimators(rng, tD, pD, A))[1]
            reps = polar.responseReplicas(g, tT, pT, 1.0, r, nboot=NBOOT, rng=rng)
            info = polar.debiasedInformation(resp, reps, th, cov, polar.THETA)
            d, n = np.diag(np.asarray(info))[5:], np.diag(info.noise)[5:]
            rel.extend((d + n) / n)
            none.extend(~np.isfinite(polar.precisionFromInformation(info)[5:]))
        numbers['niRawOverNoise' + NAMES[A]] = '%.1f' % np.mean(rel)
        numbers['niNoInfoFrac' + NAMES[A]] = '%.0f' % (100 * np.mean(none))
        numbers['niVerdicts' + NAMES[A]] = '%d' % len(none)
        if A == 0.0:
            # 95% upper limit on the rate of false 'information' verdicts (Clopper-Pearson, zero or more failures)
            from scipy.stats import beta
            nf = int(np.sum(~np.array(none)))
            numbers['niFalseInfoLimit'] = '%.1f' % (100 * beta.ppf(0.95, nf + 1, len(none) - nf))
        print(A, 'raw/noise', round(np.mean(rel), 2), 'no-info fraction', round(np.mean(none), 3), flush=True)
    anNumbers.writeNumbers('numbers_noinfo.tex', numbers, __file__)


if __name__ == '__main__':
    main()
