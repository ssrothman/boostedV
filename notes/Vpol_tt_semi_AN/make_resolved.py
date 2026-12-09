"""The resolved category (a b-tagged AK4 jet and a pair of other AK4 jets with mass 60-100 GeV; the E1C observables of
the two jets taken as the two quarks; make_categories.candidates) as part of the measurement, at generator level with
hard-process truth: the events it gets in the exclusive assignment (priority boosted top > boosted W > resolved, top
threshold 400 GeV), per W charge and bin of the hard-process W pT:
  C1 precision of rho_00 and Re D per 100 fb^-1 (five even parameters, odd fixed; debiased information and, in
     quadrature, the template term) and the correlation of each observable with its harmonic;
  C2 closure: response from the first five samples, the other five fitted (pool bias in units of the data sigma, with
     the pool and template uncertainty);
  C3 the shifts of rho_00 and Re D for the same LHE events showered with other seeds, CP5-CR2, Herwig 7, Vincia, and the
     FSR scale x2 and x1/2 (weights), with their bootstrap MC uncertainty (one Poisson weight per LHE event, common to the
     nominal and the variation); only above 180 GeV, where the 4M-event set and its variations exist.
Environment: coffea container (condor, submit_an.py --lazy) or mambaforge dev (PYTHONPATH as make_categories.py).
Inputs: records (jets, variants, wide, top3, ak4, tt, lhe, meta) of TTsemi_incl0-9_r4 (below 180 GeV) and
TTsemi_tmpl0-9_r4 with their _reseed, _CP5CR2, _Herwig, _vincia1 variations.
Outputs: resolved_table.tex, resolved_table_syst.tex, numbers_resolved.tex.
"""
import numpy as np

import anNumbers
import make_categories as mc
import ttcommon as tc
import vpolcommon as vc
from bvana import polar, spin

INCL = ['TTsemi_incl%d_r4' % k for k in range(10)]
TMPL = ['TTsemi_tmpl%d_r4' % k for k in range(10)]
BINS = [(100, 180, INCL), (180, 250, TMPL), (250, 350, TMPL)]
VARIATIONS = [('reseed', 'reseed'), ('CP5CR2', 'CP5-CR2'), ('Herwig', 'Herwig~7'), ('vincia1', 'Vincia')]
MACRO = {'reseed': 'Reseed', 'CP5CR2': 'CPFiveCRtwo', 'Herwig': 'Herwig', 'vincia1': 'Vincia', 'fsrUp': 'FsrUp',
         'fsrDown': 'FsrDown'}
PT_TOP = 400.0
NBOOT = 20
VCACHE = {}     # the varied samples, loaded once for all bins and charges
IRD = polar.EVEN.index('Re_D')
HARM = {'P2': lambda c, p: 1.5 * c ** 2 - 0.5, 'cos2phi': lambda c, p: np.cos(2 * p),
        'sDcos': lambda c, p: np.sqrt(1 - c ** 2) * c * np.cos(p)}


def load(samples, nominal=None):
    """Resolved candidates (exclusive) and all matched events of the samples; key: sample index and LHE row, the row of
    the nominal sample's LHE record when `nominal` (the nominal samples of a variation) is given."""
    parts = []
    for i, smp in enumerate(samples):
        d = mc.candidates(smp)
        m = tc.lheMap(smp, nominal[i]) if nominal else None
        if m is not None:
            d['lheRow'] = m[d['lheRow']]
        q = mc.qualifies(d, PT_TOP)
        d['res'] = q['res'] & ~q['top'] & ~q['W'] & d['lepOk']
        d['key'] = i * 10 ** 8 + d['lheRow']
        d['w'] = d['w'] / len(samples)
        keep = ('theta', 'phi', 'pt', 'eta', 'sgn', 'w', 'gR', 'res', 'key') + (('psw',) if 'psw' in d else ())
        parts.append({k: d[k] for k in keep})
    out = {k: np.concatenate([p[k] for p in parts], axis=-1) for k in parts[0]}
    out['half'] = np.concatenate([np.full(len(p['w']), j >= len(parts) // 2) for j, p in enumerate(parts)])
    return out


def inBin(d, sgn, lo, hi):
    return (d['sgn'] == sgn) & (d['pt'] >= lo) & (d['pt'] < hi) & (np.abs(d['eta']) < 2.4)


def production(d, k):
    return spin.extract(d['theta'][k], d['phi'][k], 1.0, d['w'][k])[0]


def fitEven(gbar, cov, resp, t0):
    return polar.fitTheta(gbar, cov, resp, polar.EVEN, dict(zip(polar.ODD, t0[5:])))[0]


def main():
    numbers, rows, srows, corrs = {}, [], [], []
    rng = np.random.default_rng(19)
    cache = {}
    for lo, hi, samples in BINS:
        key = samples[0]
        if key not in cache:
            cache[key] = load(samples)
        d = cache[key]
        for sgn, ch in ((1, 'plus'), (-1, 'minus')):
            kb = inBin(d, sgn, lo, hi)
            k = kb & d['res']
            r0 = production(d, kb)
            t0 = polar.paramsToTheta(r0)
            g, th, ph, w = d['gR'][:, k], d['theta'][k], d['phi'][k], d['w'][k]
            one = np.ones(k.sum())
            resp = polar.responseMatrix(g, th, ph, one, r0, w)
            reps = polar.responseReplicas(g, th, ph, one, r0, w, nboot=NBOOT, rng=rng)
            dg = g - np.average(g, axis=1, weights=w)[:, None]
            cov = (dg * w) @ dg.T / w.sum() / w.sum()
            sData = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t0, cov, polar.EVEN))
            # template term as make_precision.single: spread of the replica fits of the expected means
            sTempl = np.std([fitEven(resp.mean(t0), cov, rr, t0) for rr in reps], axis=0, ddof=1)
            sig = np.hypot(sData, sTempl)
            c = np.cos(th)
            corr = {e: np.corrcoef(g[mc.EVEN_EST.index(e)], HARM[e](c, ph))[0, 1] for e in HARM}
            corrs.extend(corr.values())
            # C2: the first half as templates, the second as pseudo-data
            A, B = d['half'][k] == 0, d['half'][k] == 1
            rA = production(d, kb & (d['half'] == 0))
            rB = production(d, kb & (d['half'] == 1))
            respA = polar.responseMatrix(g[:, A], th[A], ph[A], np.ones(A.sum()), rA, w[A])
            repsA = polar.responseReplicas(g[:, A], th[A], ph[A], np.ones(A.sum()), rA, w[A], nboot=NBOOT, rng=rng)
            gbarB, covB = polar.meanAndCov(g[:, B], w[B])
            tB = polar.paramsToTheta(rB)
            val = fitEven(gbarB, covB, respA, polar.paramsToTheta(rA))
            alt = np.array([fitEven(gbarB, covB, rr, polar.paramsToTheta(rA)) for rr in repsA])
            _, Vb = polar.fitTheta(gbarB, covB, respA, polar.EVEN, dict(zip(polar.ODD, polar.paramsToTheta(rA)[5:])))
            err = np.hypot(np.sqrt(np.diag(Vb)), np.nanstd(alt, axis=0, ddof=1))
            bias = (val - tB[:5]) / sData[:5]
            berr = err / sData[:5]
            numbers['resSigRhoZero' + tagName(lo) + ch] = '%.4f' % sig[0]
            numbers['resTemplFracRhoZero' + tagName(lo) + ch] = '%.0f' % (100 * sTempl[0] ** 2 / sig[0] ** 2)
            numbers['resBiasRhoZero' + tagName(lo) + ch] = '%+.1f' % bias[0]
            numbers['resBiasRhoZeroErr' + tagName(lo) + ch] = '%.1f' % berr[0]
            rows.append('%s & %d--%d & %d & %.4f / %.4f & %.2f / %.2f / %.2f & $%+.1f\\pm%.1f$ / $%+.1f\\pm%.1f$ \\\\' % (
                '$W^%s$' % '+-'[sgn < 0], lo, hi, k.sum(), sig[0], sig[IRD],
                corr['P2'], corr['cos2phi'], corr['sDcos'], bias[0], berr[0], bias[IRD], berr[IRD]))
            # C3: model shifts (only where the variations exist)
            if samples is TMPL:
                srows.append(shifts(d, k, kb, r0, t0, resp, lo, hi, sgn, numbers, rng, sig[0]))
        rows.append('\\addlinespace')
    with open('resolved_table.tex', 'w') as f:
        f.write('%% Generated by make_resolved.py; do not edit.\n\\begin{tabular}{llrccc}\n\\toprule\n')
        f.write('$W$ & $\\ptW$ [GeV] & candidates & $\\sigma(\\rhoz)$ / $\\sigma(\\Re D)$ & '
                '$r(\\hat P_2)$ / $r(g_{\\cos2\\phi})$ / $r(g_{sc\\cos\\phi})$ & pool bias $\\rhoz$ / $\\Re D$ \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('resolved_table_syst.tex', 'w') as f:
        f.write('%% Generated by make_resolved.py; do not edit.\n\\begin{tabular}{ll' + 'c' * (len(VARIATIONS) + 2) +
                '}\n\\toprule\n')
        f.write('$W$, $\\ptW$ [GeV] & & %s & FSR $\\times2$ & FSR $\\times\\frac12$ \\\\\n\\midrule\n' %
                ' & '.join(lab for _, lab in VARIATIONS))
        f.write('\n'.join(srows) + '\n\\bottomrule\n\\end{tabular}\n')
    numbers['resCorrMin'], numbers['resCorrMax'] = '%.2f' % min(corrs), '%.2f' % max(corrs)
    anNumbers.writeNumbers('numbers_resolved.tex', numbers, __file__)


def tagName(lo):
    return {100: 'Low', 180: 'Mid', 250: 'High'}[lo]


def shifts(d, k, kb, r0, t0, resp, lo, hi, sgn, numbers, rng, sig):
    """Shifts of the fit of the varied samples (and of the FSR-weighted nominal response) against the nominal, in
    absolute units of rho_00 / Re D, with bootstrap MC uncertainties; sig: the total sigma(rho_00) per 100 fb^-1."""
    g, w = d['gR'][:, k], d['w'][k]
    ch = 'plus' if sgn > 0 else 'minus'
    base = fitEven(*polar.meanAndCov(g, w), resp, t0)
    cells = []
    for tag, _ in VARIATIONS:
        if tag not in VCACHE:
            VCACHE[tag] = load(['%s_%s' % (s, tag) for s in TMPL], TMPL)
        dv = VCACHE[tag]
        kv = inBin(dv, sgn, lo, hi) & dv['res']
        sh = fitEven(*polar.meanAndCov(dv['gR'][:, kv], dv['w'][kv]), resp, t0) - base
        ids = np.unique(np.concatenate([d['key'][k], dv['key'][kv]]))
        boot = []
        for _ in range(NBOOT):
            b = rng.poisson(1.0, len(ids)).astype(float)
            bn, bv = b[np.searchsorted(ids, d['key'][k])], b[np.searchsorted(ids, dv['key'][kv])]
            boot.append(fitEven(*polar.meanAndCov(dv['gR'][:, kv], dv['w'][kv] * bv), resp, t0) -
                        fitEven(*polar.meanAndCov(g, w * bn), resp, t0))
        e = np.std(boot, axis=0, ddof=1)
        cells.append('$%+.3f\\pm%.3f$ / $%+.3f\\pm%.3f$' % (sh[0], e[0], sh[IRD], e[IRD]))
        numbers['resShift%s%s%s' % (MACRO[tag], tagName(lo), ch)] = '%+.3f' % sh[0]
        numbers['resShiftErr%s%s%s' % (MACRO[tag], tagName(lo), ch)] = '%.3f' % e[0]
        numbers['resShiftSig%s%s%s' % (MACRO[tag], tagName(lo), ch)] = '%.0f' % abs(sh[0] / sig)
    # FSR scale: the nominal events fitted with the response of the FSR-weighted nominal
    names = vc.meta(TMPL[0])['psWeightNames']
    for nm, tag in (('fsr.murfac=2.0', 'fsrUp'), ('fsr.murfac=0.5', 'fsrDown')):
        pw = d['psw'][names.index(nm), k]
        respV = polar.responseMatrix(g, d['theta'][k], d['phi'][k], np.ones(k.sum()), r0, w * pw)
        sh = fitEven(*polar.meanAndCov(g, w), respV, t0) - base
        ids = np.unique(d['key'][k])
        boot = []
        for _ in range(NBOOT):
            b = rng.poisson(1.0, len(ids)).astype(float)[np.searchsorted(ids, d['key'][k])]
            rB = polar.responseMatrix(g, d['theta'][k], d['phi'][k], np.ones(k.sum()), r0, w * b)
            rV = polar.responseMatrix(g, d['theta'][k], d['phi'][k], np.ones(k.sum()), r0, w * b * pw)
            gb = polar.meanAndCov(g, w * b)
            boot.append(fitEven(*gb, rV, t0) - fitEven(*gb, rB, t0))
        e = np.std(boot, axis=0, ddof=1)
        cells.append('$%+.3f\\pm%.3f$ / $%+.3f\\pm%.3f$' % (sh[0], e[0], sh[IRD], e[IRD]))
        numbers['resShift%s%s%s' % (MACRO[tag], tagName(lo), ch)] = '%+.3f' % sh[0]
        numbers['resShiftErr%s%s%s' % (MACRO[tag], tagName(lo), ch)] = '%.3f' % e[0]
    return '%s %d--%d & & %s \\\\' % ('$W^%s$,' % '+-'[sgn < 0], lo, hi, ' & '.join(cells))


if __name__ == '__main__':
    main()
