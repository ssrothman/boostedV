"""Where the make_*.py scripts write the AN figures: plots/ZX_careful_AN/figures (git-ignored, like every plot); the AN
finds them through \\graphicspath in ZX_careful_AN.tex, which must name the same directory."""
import os

FIGURES = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'plots', 'ZX_careful_AN',
                                        'figures'))
