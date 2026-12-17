"""Sample registry for merged production outputs (simulation/production/merge.py writes work/<tag>/<sample>/merged/sample.json).

MC normalisation: weight = Generator_weight * xsec * lumi / genEventSumw, with genEventSumw from sample.json, which
sums the Runs tree over exactly the jobs whose NANO files are listed. Cross sections come from xsec.yaml and are never
defaulted: a sample without one can only be used unnormalised.
"""
import json
import os

import numpy as np
import yaml

ANALYSIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(os.path.dirname(ANALYSIS), 'simulation', 'production', 'work')
XSEC = os.path.join(ANALYSIS, 'xsec.yaml')
# Luminosity at which projected yields and significances are quoted (300 fb^-1), not that of any dataset.
PROJECTED_LUMI_PB = 300000.0


class Sample:
    def __init__(self, name, info, xsec):
        self.name = name
        self.info = info
        self.isMC = info['isMC']
        self.files = info['nanoFiles']
        self.xsec = xsec  # pb, or None

    @property
    def sumw(self):
        return self.info['genEventSumw']

    def lumiScale(self, lumi):
        """Per-event factor multiplying Generator_weight for `lumi` in pb^-1."""
        if not self.isMC:
            return 1.0
        if self.xsec is None:
            raise ValueError('%s: no cross section in xsec.yaml' % self.name)
        return self.xsec * lumi / self.sumw

    def fileset(self):
        """coffea fileset entry."""
        return {'files': {f: 'Events' for f in self.files}, 'metadata': {'sample': self.name, 'isMC': self.isMC}}


def xsecs(path=XSEC):
    """{sample: cross section in pb} for the samples of xsec.yaml that have one."""
    with open(path) as f:
        xs = yaml.safe_load(f) or {}
    return {k: v['xsec'] for k, v in xs.items() if v and v.get('xsec')}


def load(tag, names=None, work=WORK, xsecFile=XSEC, required=True):
    """Samples of a production tag that have been merged; names restricts the list (all must exist if required)."""
    xs = xsecs(xsecFile)
    base = os.path.join(work, tag)
    out = {}
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name, 'merged', 'sample.json')
        if (names and name not in names) or not os.path.exists(path):
            continue
        with open(path) as f:
            info = json.load(f)
        out[name] = Sample(name, info, xs.get(name))
    missing = set(names or ()) - set(out)
    if missing and required:
        raise ValueError('not merged under %s: %s' % (tag, sorted(missing)))
    return out


def eventKey(d):
    """uint64 key of each row of d (arrays 'file', 'lumi', 'event'): file in the top 6 bits, lumi in bits 32-57, event in
    the low 32 bits (unique while file < 64, lumi < 2**26, event < 2**32)."""
    return (np.asarray(d['file']).astype(np.uint64) << np.uint64(58)) ^ \
        (np.asarray(d['lumi']).astype(np.uint64) << np.uint64(32)) ^ np.asarray(d['event']).astype(np.uint64)


def joinRows(table, rows):
    """Index into table of every row of rows (both dicts with 'file', 'run', 'lumi', 'event'); raises unless every row
    joins with the same run."""
    kT, kR = eventKey(table), eventKey(rows)
    order = np.argsort(kT)
    pos = np.clip(np.searchsorted(kT, kR, sorter=order), 0, len(kT) - 1)
    idx = order[pos]
    bad = (kT[idx] != kR) | (np.asarray(table['run'])[idx] != np.asarray(rows['run']))
    if bad.any():
        raise ValueError('%d rows without a matching row' % bad.sum())
    return idx


def stitchWeights(wIncl, xIncl, wSlice, lo, hi):
    """Weights of an inclusive sample and a slice sample generated in lo <= x < hi of a variable x, combined: outside
    the window the inclusive sample alone; inside, the slice normalised to the inclusive sample's in-window weight sum
    (factor k) and each sample weighted by its share of the effective number of events. Returns (wIncl', wSlice',
    {k, nIncl, nSlice}); the combined in-window weight sum equals the inclusive one."""
    wIncl, wSlice = np.asarray(wIncl, dtype=float), np.asarray(wSlice, dtype=float)
    inW = (np.asarray(xIncl) >= lo) & (np.asarray(xIncl) < hi)
    neff = lambda w: w.sum() ** 2 / (w ** 2).sum()
    k = wIncl[inW].sum() / wSlice.sum()
    nI, nS = neff(wIncl[inW]), neff(wSlice)
    return np.where(inW, wIncl * nI / (nI + nS), wIncl), wSlice * k * nS / (nI + nS), dict(k=k, nIncl=nI, nSlice=nS)
