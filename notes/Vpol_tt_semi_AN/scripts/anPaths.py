"""Where the AN scripts (this directory, scripts/) read and write, relative to the AN directory AN: only the main .tex
at its top, the other hand-written .tex in sections/, the bibliography in bib/; generated .tex in GENERATED (anNumbers resolves a bare file name there);
hand-written inputs (provenance_*.yaml, lumi_brilcalc.txt) in DATA; review files in reviews/.
Figures: a figure the AN includes (\\includegraphics{figures/<name>.pdf} in the main .tex or sections/) goes to FIGURES,
notes/Vpol_tt_semi_AN/figures, whose PDFs are tracked; every other figure (work in progress, backup material for
slides) goes to the git-ignored PLOTS. AN_FIGURES, when set (quick runs, condor jobs), takes every figure."""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
AN = os.path.dirname(HERE)
REPO = os.path.normpath(os.path.join(AN, '..', '..'))
GENERATED = os.path.join(AN, 'generated')
DATA = os.path.join(AN, 'data')
FIGURES = os.path.join(AN, 'figures')
PLOTS = os.path.join(REPO, 'plots', os.path.basename(AN), 'figures')

# a fixed PDF creation date, so a regenerated figure differs from the committed one only when its content does
os.environ.setdefault('SOURCE_DATE_EPOCH', '0')


def included():
    """Names (no extension) of the figures the AN's .tex files include from figures/."""
    pat = re.compile(r'\\includegraphics\s*(?:\[[^\]]*\])?\s*\{figures/([^}]+?)(?:\.pdf)?\}')
    names = set()
    for f in glob.glob(os.path.join(AN, '*.tex')) + glob.glob(os.path.join(AN, 'sections', '*.tex')):
        names.update(pat.findall(open(f).read()))
    return names


def figure(name):
    """Base path (no extension) for the figure `name`, in AN_FIGURES, FIGURES or PLOTS; the directory is created."""
    d = os.environ.get('AN_FIGURES') or (FIGURES if name in included() else PLOTS)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)
