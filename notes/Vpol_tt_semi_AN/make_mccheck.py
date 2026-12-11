"""Validation of the bootstrap MC uncertainty with independent samples: the ten LHE samples of the 4M-event set have no
common events, so the spread of a shift computed in each of them separately is a direct measurement of its MC
uncertainty. For each sample k and each variation (Herwig 7, CP5-CR2, reseed): the shift of the even parameters of the
nominal energy-flow fit (make_estimators.fitShift, charges pooled, response of the sample's own nominal showers) and its
bootstrap MC uncertainty (make_estimators.varErrors, Poisson weights per LHE event common to the nominal and the
variation). Compared: the standard deviation of the ten shifts against the root-mean-square of the ten bootstrap
uncertainties, for rho_00 and Re D.

Environment: coffea container (condor, submit_an.py --lazy) or mambaforge dev (PYTHONPATH as make_estimators.py).
Inputs: records (jets, variants, tt, lhe) of TTsemi_tmpl0-9_r4 and their _Herwig, _CP5CR2, _reseed variations.
Outputs: numbers_mccheck.tex (per variation: spread of the shifts, rms of the bootstrap uncertainties, and their ratio
with its statistical uncertainty from ten samples).
"""
import numpy as np

import anNumbers
import make_estimators as me
import records as rec
import ttcommon as tc
from bvana import polar

VARIATIONS = {'Herwig': 'Herwig', 'CP5CR2': 'CPFiveCRtwo', 'reseed': 'Reseed'}
# record columns read here besides the loaders' own (records.setColumns)
COLUMNS = ['matched', 'V_id'] + ['E3d__' + e for e in rec.EVEN_EST]


def main():
    rec.setColumns(COLUMNS)
    r = rec.halves(None)[0]
    shifts = {v: [] for v in VARIATIONS}
    errs = {v: [] for v in VARIATIONS}
    iRD = polar.EVEN.index('Re_D')
    for k in range(10):
        smp = 'TTsemi_tmpl%d_r4' % k
        d = rec.withVariantsOne(smp, hp=True)
        sel = rec.selection(d, 'E3d', rec.EVEN_EST)
        g = rec.cols(d, 'E3d', rec.EVEN_EST, sel)
        w = d['w'][sel]
        v0 = rec.fitShift(d, sel, g, w, w, r)
        for var in VARIATIONS:
            dv = rec.withVariantsOne(smp + '_' + var, hp=True)
            m = tc.lheMap(smp + '_' + var, smp)
            if m is not None:
                dv['lheRow'] = m[dv['lheRow']]
            kv = rec.selection(dv, 'E3d', rec.EVEN_EST)
            sh = rec.fitShift(d, sel, g, w, w, r, dv, kv, rec.cols(dv, 'E3d', rec.EVEN_EST, kv)) - v0
            shifts[var].append(sh[[0, iRD]])
            errs[var].append(me.varErrors(d, sel, g, w, r, dv, 'E3d', rec.EVEN_EST)[[0, iRD]])
            del dv
        print(smp, {v: np.round(shifts[v][-1], 4) for v in VARIATIONS}, flush=True)
        del d
    numbers = {}
    for var, key in VARIATIONS.items():
        s, e = np.array(shifts[var]), np.array(errs[var])
        spread, rms = np.std(s, axis=0, ddof=1), np.sqrt(np.mean(e ** 2, axis=0))
        ratio = spread / rms
        for i, par in enumerate(('RhoZero', 'ReD')):
            numbers['mcc%s%sSpread' % (key, par)] = '%.4f' % spread[i]
            numbers['mcc%s%sBoot' % (key, par)] = '%.4f' % rms[i]
            numbers['mcc%s%sRatio' % (key, par)] = '%.2f' % ratio[i]
        print(var, 'spread', np.round(spread, 4), 'bootstrap rms', np.round(rms, 4), 'ratio', np.round(ratio, 2))
    # the ratio of a standard deviation from n = 10 values scatters by about 1/sqrt(2(n-1))
    numbers['mccRatioErr'] = '%.2f' % (1 / np.sqrt(2 * 9))
    anNumbers.writeNumbers('numbers_mccheck.tex', numbers, __file__)


if __name__ == '__main__':
    main()
