"""Inputs of the WP4 results (planning/wp4.md): the pilot records of wp4Records.py, the hard-process truth of every
generated tt l+jets event (the LHE pass of wp4Lhe.py, reduced by truthColumns), their join and their weights.

- recordFiles, loadRecords: the records of a sample (S/records*/<tag>/<sample>/nano_<j>.npz or <sample>.tar), with the
  NANO file index j ('file') and sumw (the sum of genEventSumw of the files); the round-2 records (R2/<tag>/<sample>.tar,
  card E1) for NOSKIM and the QCD samples always, for the pilot samples with r2=True;
- truthColumns: per LHE event, the level-(i) quantities of the cards: genWeight, the lepton flavour of the leptonic W
  (11, 13, 15), the hadronic-W charge, p_T, y, eta, phi of both W, m(tt), the true neutrino p_z, the W directions in
  their tops' rest frames (q, lab-aligned components) and both W's decay angles in the lab and top frames
  (ttreco.decayAngles; the fermion is the decay product with pdgId > 0);
- loadTruth: the cached truthColumns of a sample (TRUTH/<sample>/truth_<j>.npz, written by wp4Truth.py);
- ttTruth, joinTT: the inclusive tt l+jets sample and the m(tt) slice combined (truth-level stitch, below), and the
  truth row of every record row of the two samples (file by file: LHE job j holds the events of NANO file j);
- recordWeights: genWeight x pileup x muon SF x sigma L / sumw (L = vpolconst.LUMI); the electron and b-tag SFs are not
  applied.
Truth-level stitch: in LHE m(tt) in [700, 1000) GeV both samples are kept, the slice normalised to the inclusive
sample's in-window weight sum (factor k) and each weighted by its share of the effective number of events (as
make_fullsim.stitchSamples, on all generated events); outside, the inclusive sample alone. Every weight is applied to an
event's numerator and denominator alike.

Environment: mambaforge dev (PYTHONPATH=analysis:analysis/studies/vpol:notes/Vpol_tt_semi_AN/scripts), the proxy for EOS.
"""
import glob
import io
import os
import tarfile

import numpy as np

import lheTruth
from bvana import samples, spin, ttreco
from vpolconst import LUMI

S = '/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4'
TRUTH = '/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4b/truth_v2'
LHE = 'root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261217_wp4lhepass/'
TT, SLICE, SLICE_RANGE = 'TTtoLNu2Q', 'TTtoLNu2Q_Mtt-700to1000', (700.0, 1000.0)
TAG = {SLICE: '20261204_vpolttsemi-pilot3', 'TWminustoLNu2Q': '20261204_vpolttsemi-pilot3'}
NOSKIM = 'TTtoLNu2Q_noskim'      # the unskimmed TTtoLNu2Q production (card E): its own records, LHE pass and truth
NFILES = {TT: 24, SLICE: 19, NOSKIM: 20}
# record roots and tags of round 2 (card E1): new columns, the new productions
R2 = '/uscms_data/d3/srothman/vpolgen/scratch_claude/wp4b/r2/records_v2'
R2_TAG = {NOSKIM: '20261217_vpolttsemi-wp4noskim', TT: '20261202_vpolttsemi-pilot2', SLICE: '20261204_vpolttsemi-pilot3',
          'QCD': '20261217_vpolttsemi-wp4qcdall'}
LHE_SOURCE = {NOSKIM: ('root://cmseos.fnal.gov//store/group/lpcpfnano/srothman/boostedV/20261217_wp4lhepass_noskim/',
                       TT)}
XSEC_KEY = {TT: 'TTtoLNu2Q_powheg', SLICE: 'TTtoLNu2Q_Bin-Mtt-700to1000_powheg'}


def recordFiles(sample, r2=False):
    """{j: loader} of the record files of a sample; loader() returns an open NpzFile. r2: the round-2 records (R2;
    NOSKIM and the QCD samples only there)."""
    if r2 or sample == NOSKIM or sample.startswith('QCD'):
        name = TT if sample == NOSKIM else sample
        tars = [os.path.join(R2, R2_TAG['QCD' if sample.startswith('QCD') else sample], name + '.tar')]
        files = []
    else:
        tag = TAG.get(sample, '20261202_vpolttsemi-pilot2')
        files = glob.glob(os.path.join(S, 'records', tag, sample, 'nano_*.npz'))
        tars = glob.glob(os.path.join(S, 'records*', tag, sample + '.tar'))
    if files:
        return {int(f.rsplit('_', 1)[1][:-4]): (lambda f=f: np.load(f)) for f in files}
    if len(tars) != 1:
        raise FileNotFoundError('%s: %d record tars' % (sample, len(tars)))
    with tarfile.open(tars[0]) as t:
        names = [m.name for m in t.getmembers() if m.name.endswith('.npz')]

    def load(name):
        with tarfile.open(tars[0]) as t:
            return np.load(io.BytesIO(t.extractfile(name).read()))
    return {int(os.path.basename(m).split('_')[1][:-4]): (lambda m=m: load(m)) for m in names}


def loadRecords(sample, keep=None, rows=None, r2=False):
    """Concatenated records of a sample (keep: predicate on column names; rows: a function of the open file returning
    the mask of the rows to keep), with 'file' (the NANO index j) and 'sumw'."""
    parts, sumw = [], 0.0
    for j, load in sorted(recordFiles(sample, r2).items()):
        z = load()
        m = slice(None) if rows is None else rows(z)
        cols = {k: z[k][m] for k in z.files if k != 'fileSumw' and (keep is None or keep(k))}
        cols['file'] = np.full(len(cols['event']) if 'event' in cols else len(z['event'][m]), j, np.int16)
        sumw += float(z['fileSumw'][0])
        parts.append(cols)
    d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    d['sumw'] = sumw
    return d


def recordWeights(d, xsecPb):
    return d['genWeight'] * d['puWeight'] * d['muSF_nominal'] * xsecPb * 1e3 * LUMI / d['sumw']


def truthColumns(L):
    """Level-(i) columns (module docstring) of a WP4 LHE-pass record L (wp4Lhe.py)."""
    d = lheTruth.fromLhePass(L)
    P = {k: lheTruth.p4(d, k) for k in lheTruth.PARTS}
    hadPlus = d['Wh_id'] > 0
    fl = np.abs(d['Wl_fid'])
    out = dict(run=d['run'], lumi=d['lumi'], event=d['event'], genWeight=d['weight'].astype(np.float32),
               lepFlav=(fl - (fl % 2 == 0)).astype(np.int8), hadPlus=hadPlus)
    q = ttreco.truthQuantities(P['th'], P['tl'], P['Wh'], P['Wl'], P['Wh_f'], P['Wl_f'], hadPlus)
    out.update({k: np.asarray(v, np.float32) for k, v in q.items()})
    return out


def lheRecord(sample, j):
    import fsspec
    root, name = LHE_SOURCE.get(sample, (LHE, sample))
    with fsspec.open('%s%s/lhe_%d.npz' % (root, name, j), 'rb') as f:
        return dict(np.load(io.BytesIO(f.read())))


def loadTruth(sample, keep=None):
    """Concatenated cached truth of a sample with 'file' (the LHE job j)."""
    parts = []
    for j in range(NFILES[sample]):
        z = np.load(os.path.join(TRUTH, sample, 'truth_%d.npz' % j))
        cols = {k: z[k] for k in z.files if keep is None or keep(k) or k in ('run', 'lumi', 'event', 'genWeight')}
        cols['file'] = np.full(len(z['event']), j, np.int16)
        parts.append(cols)
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def ttTruth(xsecPb, keep=None):
    """(truth, info): the inclusive sample and the slice concatenated, 'sample' 0 or 1, 'w' the stitched event weight
    per LUMI (sigma L genWeight / sum genWeight x the stitch factor)."""
    T = {s: loadTruth(s, keep) for s in (TT, SLICE)}
    wI = T[TT]['genWeight'] * xsecPb * 1e3 * LUMI / T[TT]['genWeight'].astype(float).sum()
    wS = T[SLICE]['genWeight'] / T[SLICE]['genWeight'].astype(float).sum()
    wI, wS, info = samples.stitchWeights(wI, T[TT]['mtt'], wS, *SLICE_RANGE)
    info['sliceOutside'] = float(np.mean((T[SLICE]['mtt'] < SLICE_RANGE[0]) | (T[SLICE]['mtt'] >= SLICE_RANGE[1])))
    info['n'] = {s: len(T[s]['event']) for s in T}
    info['sumGenWeight'] = {s: float(T[s]['genWeight'].astype(float).sum()) for s in T}
    truth = {k: np.concatenate([T[TT][k], T[SLICE][k]]) for k in T[TT]}
    truth['sample'] = np.repeat([0, 1], [len(wI), len(wS)]).astype(np.int8)
    truth['w'] = np.concatenate([wI, wS])
    return truth, info


def joinTT(truth, tables):
    """Index into truth of every row of tables = {TT: rows, SLICE: rows} (each with file, run, lumi, event)."""
    out = []
    for i, s in enumerate((TT, SLICE)):
        m = truth['sample'] == i
        sub = {k: truth[k][m] for k in ('file', 'run', 'lumi', 'event')}
        out.append(samples.joinRows(sub, tables[s]) + np.flatnonzero(m)[0])
    return out
