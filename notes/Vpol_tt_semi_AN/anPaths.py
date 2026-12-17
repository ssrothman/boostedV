"""Where the make_*.py scripts write the AN figures. A figure the AN includes (\\includegraphics{figures/<name>.pdf} in a
.tex of this directory) goes to FIGURES, notes/Vpol_tt_semi_AN/figures, whose PDFs are tracked; every other figure
(work in progress, backup material for slides) goes to the git-ignored PLOTS. AN_FIGURES, when set (quick runs, condor
jobs), takes every figure."""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FIGURES = os.path.join(HERE, 'figures')
PLOTS = os.path.normpath(os.path.join(HERE, '..', '..', 'plots', 'Vpol_tt_semi_AN', 'figures'))

# a fixed PDF creation date, so a regenerated figure differs from the committed one only when its content does
os.environ.setdefault('SOURCE_DATE_EPOCH', '0')


def included():
    """Names (no extension) of the figures the AN's .tex files include from figures/."""
    pat = re.compile(r'\\includegraphics\s*(?:\[[^\]]*\])?\s*\{figures/([^}]+?)(?:\.pdf)?\}')
    names = set()
    for f in glob.glob(os.path.join(HERE, '*.tex')):
        names.update(pat.findall(open(f).read()))
    return names


def figure(name):
    """Base path (no extension) for the figure `name`, in AN_FIGURES, FIGURES or PLOTS; the directory is created."""
    d = os.environ.get('AN_FIGURES') or (FIGURES if name in included() else PLOTS)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)
