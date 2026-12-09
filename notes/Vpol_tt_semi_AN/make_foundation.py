"""The foundation tests of the method carried forward as systematic uncertainties of rho_00 of the hadronic W, each
compared with the statistical sigma of the full Run 3 luminosity. Two choices are open (Vpol_tt_semi_QUESTIONS.md), so
the table gives their options and the total for each combination:
- factorisation with independent showers (make_polsim factorisationFit): sqrt(shift^2 + MC error^2), the larger charge;
  option A: the direct longitudinal side pools TTsemi_W0 (truncated) and TTsemi_W0_notrunc; option B: TTsemi_W0_notrunc
  alone;
- MadGraph's weight truncation of the template samples (make_mgtests: rho_00 in frame F of the unpolarized chain with
  and without truncation): sqrt(difference^2 + errors^2);
- production-model bias of the reweighting (make_polsim extraction bias of the transverse state on independent halves
  relative to its change of rho_00, with its MC uncertainty in quadrature, the larger charge) times an assumed data-simulation difference of
  the laboratory rho_00, one of DELTA_PROD;
- the value at which Delta is fixed (make_deltaresponse slope in the measurement's configuration) times the difference
  of the predicted laboratory Delta with the measured and the simulated helicity fractions (make_top);
- the spin-1 form: the shift of rho_00 when pseudo-data without the l = 3, 4 moments are fitted with the templates,
  which have them (make_spinres), the larger charge.
Environment: any python3 (reads the generated macro files). Inputs: numbers_polsim.tex, numbers_mgtests.tex,
numbers_top.tex, numbers_deltaresp.tex, numbers_methods.tex, numbers_lumi.tex, numbers_spinres.tex in this directory.
Outputs: foundation_table.tex, numbers_foundation.tex.
"""
import numpy as np

import anNumbers

# assumed data-simulation differences of the laboratory rho_00 from the production model (NLO, top pT) until the NLO
# samples measure it; the value to carry is open
DELTA_PROD = (0.02, 0.05, 0.10)
NAMES = {0.02: 'Two', 0.05: 'Five', 0.10: 'Ten'}


def main():
    m = anNumbers.readNumbers('numbers_polsim.tex', 'numbers_mgtests.tex', 'numbers_top.tex', 'numbers_deltaresp.tex',
                              'numbers_methods.tex', 'numbers_lumi.tex', 'numbers_spinres.tex')
    v = lambda k: float(m[k])
    sig310 = v('methSigLinearMomentsRhoZeroplus') / np.sqrt(v('lumiTotal') / 100.0)
    fact = {opt: max(np.hypot(v(pre + 'RhoZero' + c), v(pre + 'RhoZeroErr' + c)) for c in ('plus', 'minus'))
            for opt, pre in (('A', 'psFactFit'), ('B', 'psFactNtFit'))}
    trunc = np.hypot(v('mgChainTrunc') - v('mgChainNotrunc'), np.hypot(v('mgErrChainTrunc'), v('mgErrChainNotrunc')))
    # the bias on independent halves (the shared-event bootstrap understates its MC uncertainty, make_polsim.splitTest)
    k = max(np.hypot(v('psSplitBiasIncl' + c), v('psSplitMcIncl' + c)) /
            abs(v('psTruthRhoZeroTrans' + c) - v('psTruthRhoZeroChain' + c)) for c in ('plus', 'minus'))
    model = {dp: k * dp for dp in DELTA_PROD}
    dDelta = max(abs(v('topPredMeasFineDelta' + c) - v('topPredSimDelta' + c)) for c in ('Plus', 'Minus'))
    slope = max(abs(v('drespSlopeMeas' + c)) for c in ('plus', 'minus'))
    delta = slope * dDelta
    spin1 = max(abs(v('srShiftRhoZero' + c)) for c in ('plus', 'minus'))
    rows = [('Factorisation, A: \\code{TTsemi\\_W0} and \\code{\\_notrunc} pooled', fact['A']),
            ('Factorisation, B: \\code{TTsemi\\_W0\\_notrunc} alone', fact['B']),
            ('Weight truncation of the templates', trunc)]
    rows += [('Production model of the reweighting, $\\delta\\rhoz=%.2f$ assumed' % dp, model[dp]) for dp in DELTA_PROD]
    rows.append(('Fixed $\\Delta$', delta))
    rows.append(('Spin-1 form: the $l=3,4$ moments of the templates', spin1))
    numbers = {'fdSigRun': '%.4f' % sig310, 'fdBiasPerChange': '%.2f' % k, 'fdDeltaDiff': '%.3f' % dDelta,
               'fdTrunc': '%.4f' % trunc, 'fdTruncRel': '%.1f' % (trunc / sig310), 'fdDelta': '%.4f' % delta,
               'fdDeltaRel': '%.1f' % (delta / sig310), 'fdSpin': '%.4f' % spin1, 'fdSpinRel': '%.1f' % (spin1 / sig310)}
    # sample-size factor (both sides) that brings the larger MC error of option B to half the Run 3 sigma
    mcB = max(v('psFactNtFitRhoZeroErr' + c) for c in ('plus', 'minus'))
    numbers['fdSampleFactor'] = '%.0f' % ((mcB / (0.5 * sig310)) ** 2)
    for opt in fact:
        numbers['fdFact' + opt] = '%.4f' % fact[opt]
        numbers['fdFact%sRel' % opt] = '%.1f' % (fact[opt] / sig310)
    for dp in DELTA_PROD:
        numbers['fdModel' + NAMES[dp]] = '%.4f' % model[dp]
        numbers['fdModel%sRel' % NAMES[dp]] = '%.1f' % (model[dp] / sig310)
    totals = {}
    for opt in fact:
        for dp in DELTA_PROD:
            t = np.sqrt(fact[opt] ** 2 + trunc ** 2 + model[dp] ** 2 + delta ** 2 + spin1 ** 2)
            totals[opt, dp] = t
            numbers['fdTotal%s%s' % (opt, NAMES[dp])] = '%.4f' % t
            numbers['fdTotal%s%sRel' % (opt, NAMES[dp])] = '%.1f' % (t / sig310)
    with open('foundation_table.tex', 'w') as f:
        f.write('%% Generated by make_foundation.py; do not edit.\n\\begin{tabular}{lcc}\n\\toprule\n')
        f.write(r'Test & $\delta\rhoz$ & $\delta\rhoz/\sigma_{%s}$ \\' % m['lumiTotal'] + '\n\\midrule\n')
        for name, x in rows:
            f.write('%s & %.4f & %.1f \\\\\n' % (name, x, x / sig310))
        f.write('\\midrule\n')
        for (opt, dp), t in totals.items():
            f.write('Total (in quadrature), factorisation %s, $\\delta\\rhoz=%.2f$ & %.4f & %.1f \\\\\n'
                    % (opt, dp, t, t / sig310))
        f.write('\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_foundation.tex', numbers, __file__)


if __name__ == '__main__':
    main()
