"""Binnings and quantiles of the ZX_careful step-2 lepton study, shared by studies/leptonStudy.py and the AN scripts
(notes/ZX_careful_AN/make_step2*.py)."""
import numpy as np

RES_EDGES = np.linspace(-1.0, 1.0, 2001)
PTLL_EDGES = np.array([0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 1000.0])
PTL_EDGES = np.array([5, 10, 20, 30, 50, 100, 200, 400, 1000.0])
REL_EDGES, DR_EDGES, ANGLE_EDGES = np.linspace(-0.4, 0.4, 401), np.linspace(0, 0.2, 801), np.linspace(-0.1, 0.1, 801)
QUANTITY_EDGES = {'lepPt': REL_EDGES, 'lepDR': DR_EDGES, 'pairPt': REL_EDGES, 'pairMass': REL_EDGES, 'pairDR': DR_EDGES,
                  'pairAngle': ANGLE_EDGES}


def histQuantiles(counts, edges=RES_EDGES):
    """Median and half the 16-84% interval from histogram counts (linear interpolation inside the bin)."""
    counts = np.asarray(counts, dtype=float)
    if counts.sum() == 0:
        return float('nan'), float('nan')
    cdf = np.concatenate([[0.0], np.cumsum(counts)]) / counts.sum()
    lo, med, hi = np.interp([0.1587, 0.5, 0.8413], cdf, edges)
    return float(med), float((hi - lo) / 2)
