"""Closure statistics: summaries of pulls, and the Poisson bootstrap paired by event key.

A pull is (value - truth) / sigma; non-finite pulls (a failed fit, an entry without information) are left out of every
summary and counted out of n. The paired bootstrap gives every key (e.g. an LHE event shared by a nominal sample and
its variations) one Poisson(1) weight, so that samples generated from the same events fluctuate together and only
their independent parts contribute to the spread of a difference.
"""
import numpy as np


def pullSummary(values, truth, sigma):
    """dict of the finite pulls (values - truth) / sigma (any broadcastable shapes): mean, width (standard deviation,
    ddof=1), rms (about zero), chi2 (sum of squares), ndf (= n, the truth being fixed), maxAbs, n."""
    p = ((np.asarray(values, float) - truth) / sigma).ravel()
    p = p[np.isfinite(p)]
    n = len(p)
    chi2 = float(np.sum(p ** 2))
    return dict(mean=float(p.mean()) if n else np.nan, width=float(p.std(ddof=1)) if n > 1 else np.nan,
                rms=float(np.sqrt(chi2 / n)) if n else np.nan, chi2=chi2, ndf=n,
                maxAbs=float(np.max(np.abs(p))) if n else np.nan, n=n)


def pairedPoisson(keys, rng):
    """One bootstrap replica: a function mapping an array of keys to their Poisson(1) weights (float), one weight per
    distinct key among `keys` (a list of key arrays: every key that will be looked up)."""
    ids = np.unique(np.concatenate(keys))
    b = rng.poisson(1.0, len(ids)).astype(float)
    return lambda k: b[np.searchsorted(ids, k)]
