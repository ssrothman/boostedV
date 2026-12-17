"""Where the make_*.py scripts write the AN figures: notes/Vpol_tt_semi_AN/figures (the PDFs are tracked in git, the PNG
previews git-ignored); the AN includes them as figures/<name>.pdf relative to Vpol_tt_semi_AN.tex."""
import os

# a fixed PDF creation date, so a regenerated figure differs from the committed one only when its content does
os.environ.setdefault('SOURCE_DATE_EPOCH', '0')

FIGURES = os.environ.get('AN_FIGURES') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures')
