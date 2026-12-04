"""Where the make_*.py scripts write the AN figures: plots/Vpol_tt_semi_AN/figures (git-ignored, like every plot); the AN
finds them through \\graphicspath in Vpol_tt_semi_AN.tex, which must name the same directory."""
import os

FIGURES = os.environ.get('AN_FIGURES') or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'plots', 'Vpol_tt_semi_AN',
                                        'figures'))
