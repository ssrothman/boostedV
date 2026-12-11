"""Uncertainty budget of rho_00 of the hadronic W+ (per charge configuration) at 100 fb^-1 and the full Run 3
luminosity, assembled from the results of the other scripts, each row marked evaluated, assumed or open:
  statistics (generator level, energy flow, odd fixed; data and template terms, make_precision);
  detector level: the efficiency scale of the pilot (make_detgap) and the backgrounds subtracted at known normalisation
  (make_bkgreq), both applied to the statistical term;
  background normalisations constrained by the jet-mass shapes only (make_bkgreq, the uncontained W jets among them; a
  data constraint, so it scales with the luminosity);
  shower and hadronisation model, unconstrained (largest of Herwig 7 and the FSR scale, make_syst);
  foundation tests (make_foundation; the range over the open options);
  production model of the inclusive target (the fiducial-inclusive difference at its full size, make_truth).
Environment: any python3. Inputs: numbers_precision, _detgap, _bkgreq, _syst, _foundation, _truth, _lumi .tex in this
directory. Outputs: budget_table.tex, numbers_budget.tex.
"""
import numpy as np

import anNumbers


def main():
    m = anNumbers.readNumbers('numbers_precision.tex', 'numbers_detgap.tex', 'numbers_bkgreq.tex', 'numbers_syst.tex',
                              'numbers_foundation.tex', 'numbers_truth.tex', 'numbers_lumi.tex')
    v = lambda k: float(m[k])
    scale = np.sqrt(v('lumiTotal') / 100.0)
    s100 = v('precEvenRhoZeroplus')
    sT = s100 * np.sqrt(v('precTemplFracRhoZeroplus') / 100.0)          # template term, does not scale
    sD = np.sqrt(s100 ** 2 - sT ** 2)
    stat = lambda f: (f * s100, f * np.hypot(sD / scale, sT))
    det = v('gapEffScaleplus') * v('bkgSigBkgplus') / v('bkgSigSigplus')
    norm = v('bkgSigNormplus')
    shower = max(abs(v('systHerwigRhoZeroplus')), abs(v('systFsrUpRhoZeroplus')), abs(v('systFsrDownRhoZeroplus')))
    rows = [('Statistics, generator level (data and templates)', stat(1.0), 'evaluated'),
            ('Statistics at detector level: efficiency and backgrounds at known normalisation', stat(det), 'evaluated (pilot)'),
            ('Background normalisations, constrained by the jet-mass shapes only', (norm, norm / scale), 'evaluated (pilot); constraint open'),
            ('Shower and hadronisation model, unconstrained', (shower, shower), 'open (in-situ constraint)'),
            ('Foundation tests of the method', (v('fdTotalATwo'), v('fdTotalATwo')), 'evaluated; options open'),
            ('', (v('fdTotalBTen'), v('fdTotalBTen')), '(largest option)'),
            ('Production model, inclusive target only', (abs(v('truthFidShiftRhoZeroPlus')),) * 2, 'assumed (full size)')]
    numbers = {'budDetFactor': '%.1f' % det, 'budStatDetRun': '%.4f' % stat(det)[1], 'budStatDet': '%.4f' % stat(det)[0],
               'budShower': '%.3f' % shower}
    anNumbers.writeTable('budget_table.tex', 'lccl', 'Source & $100\\fbinv$ & $%s\\fbinv$ & status \\\\' % m['lumiTotal'],
                         ['%s & %.4f & %.4f & %s \\\\' % (name, a, b, status) for name, (a, b), status in rows], __file__)
    anNumbers.writeNumbers('numbers_budget.tex', numbers, __file__)


if __name__ == '__main__':
    main()
