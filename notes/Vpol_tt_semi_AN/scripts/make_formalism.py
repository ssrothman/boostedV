"""Tree-level analysing powers of W decays per fermion: A_f (bvana.spin.asymmetryParameter, 1 for every W decay) and,
for hadronic decays, the q/qbar-odd charge factor (Q_f - Q_fbar)/2 of the parton-level charge flux (Q_fbar: charge of
the antifermion), which multiplies A_f in the analysing power of the charge-flow estimators (massless fermions).
Fermion: the particle (u for W+ -> u dbar, d for W- -> d ubar, nu for W+ -> l+ nu, l- for W- -> l- nubar).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). No inputs. Outputs: numbers_formalism.tex.
"""
import anNumbers
from bvana import spin

SIN2 = 0.22263                  # 1 - mW^2/mZ^2 of the MadGraph sm model; A_f of the W does not depend on it
# (label, fermion pdg id, Q_f, Q_fbar or None for leptonic decays)
DECAYS = [('$W^+\\to u\\bar d,\\ c\\bar s$', 2, 2 / 3, 1 / 3), ('$W^-\\to d\\bar u,\\ s\\bar c$', 1, -1 / 3, -2 / 3),
          ('$W^+\\to\\ell^+\\nu$', 12, None, None), ('$W^-\\to\\ell^-\\bar\\nu$', 11, None, None)]


def main():
    numbers = {}
    for lab, pdg, qf, qfb in DECAYS:
        if qf is not None:
            odd = spin.asymmetryParameter(pdg, 24, SIN2) * (qf - qfb) / 2
            numbers['afWhadOdd' + ('Plus' if pdg == 2 else 'Minus')] = '%+.3f' % odd
    anNumbers.writeNumbers('numbers_formalism.tex', numbers, __file__)


if __name__ == '__main__':
    main()
