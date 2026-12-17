"""Wider-cone W candidates on the generator-level records (planning/wide_cone.md): the candidates W_R (both hard-process
quarks within R of the AK8 axis, the b quarks and the lepton beyond R) and their variants, the estimator sets of the
wide regions about the AK8 axis (eventRecords.ak8Variants).

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
Inputs: <sample>_{jets,variants,wide,tt,lhe}.npz and _meta.json (records.py).
"""
import numpy as np

import information
import lheTruth
import pairBenchmark as pb
import records as rec
from bvana import kinematics, polar

RADII = (0.8, 1.0, 1.2, 1.5)
PREFIX = {0.8: 'R08', 1.0: 'R10', 1.2: 'R12', 1.5: 'R15'}
PS_WEIGHTS = ('fsrdefhi', 'fsrdeflo', 'isrdefhi', 'isrdeflo')
B_TAG_PT, B_TAG_ETA = 30.0, 2.5
SD_RELAXED = 20.0       # GeV, the lower soft-drop mass cut of the relaxed selection 'sd>20'
NEAR_R = 1.2            # an AK4 jet (pT > eventRecords.NEAR_PT_MIN, outside 0.8) within this of the AK8 axis
RELAXED = ('window', 'no window', 'sd>20', 'window or AK4<1.2')
COLUMNS = ('E3d__*', 'R08__*', 'R10__*', 'R12__*', 'R15__*', 'R12jn__*', 'R15jn__*', 'matched', 'contained', 'pMinus',
           'tt_PSWeight', 'near__dRmin')
KEEP = pb.KEEP + ('contained', 'q1Eta', 'q1Phi', 'q2Eta', 'q2Phi', 'jet_eta', 'jet_phi', 'jet_sdMass', 'near__dRmin')
COMBINED = ('E3d', 'R12', 'R15')
TRUTH_SET = 'truth set: hard-process harmonics'
CONTROL_SET = 'control: R15 of permuted rows'
GUARD_PLANT_SET = 'guard plant: E3d, Im D estimators noise'


def firstPerEvent(event, mask):
    """The first row of each event among the rows of `mask` (rows ordered by event, then jetIdx)."""
    out = np.zeros(len(mask), bool)
    idx = np.flatnonzero(mask)
    out[idx[np.unique(event[idx], return_index=True)[1]]] = True
    return out


def candidates(d, R, rowChoice='truth', bAllowed=False):
    """Row mask of the candidate W_R (at most one row per event): the truth lepton (records.truthLepton) beyond R of
    the AK8 axis; the AK8 row with pT > 200 GeV and |eta| < 2.4; both hard-process quarks (q1, q2 columns) within R of
    the axis; the leptonic b beyond R and, unless bAllowed, the hadronic b too; a b with pT > B_TAG_PT, |eta| <
    B_TAG_ETA beyond R (the b tag); the LHE W with |eta| < 2.4 and pT in PT_RANGE. rowChoice 'truth': the first row of
    the event that passes everything; 'first': the first row that passes the lepton, pT and |eta| requirements,
    dropped if it fails the rest (as records.genSelection chooses its row)."""
    lepOk, leta, lphi = rec.truthLepton(d)
    eta, phi = d['jet_eta'], d['jet_phi']
    dr = lambda e, p: kinematics.deltaR(eta, phi, e, p)  # noqa: E731
    row = lepOk & (d['jet_pt'] > 200) & (np.abs(eta) < 2.4) & (dr(leta, lphi) > R) & \
        (d['V_pt'] >= rec.PT_RANGE[0]) & (d['V_pt'] < rec.PT_RANGE[1]) & (np.abs(d['V_eta']) < 2.4)
    rest = (dr(d['q1Eta'], d['q1Phi']) < R) & (dr(d['q2Eta'], d['q2Phi']) < R)
    out = {t: dr(d['tt_%s_d1Eta' % t], d['tt_%s_d1Phi' % t]) > R for t in ('th', 'tl')}
    rest &= out['tl'] & (out['th'] | bAllowed)
    tag = np.zeros(len(eta), bool)
    for t in ('th', 'tl'):
        tag |= (d['tt_%s_d1Pt' % t] > B_TAG_PT) & (np.abs(d['tt_%s_d1Eta' % t]) < B_TAG_ETA) & out[t]
    rest &= tag
    if rowChoice == 'truth':
        return firstPerEvent(d['event'], row & rest)
    if rowChoice == 'first':
        return firstPerEvent(d['event'], row) & rest
    raise ValueError(rowChoice)


def inJet(d):
    """B0, the in-jet selection of study B: records.genSelection (leading jet, window) and pairBenchmark.baseSelection
    (V_pt, V_eta: the hard-process W)."""
    return rec.genSelection(d) & pb.baseSelection(d)


def relaxed(d):
    """{label: row mask} of the record-level selections that accept partly contained W (RELAXED): the leading
    records.genSelection jet without the soft-drop window, the hard-process W in PT_RANGE with |eta| < 2.4, and
    'window': the window (B0 without the truth `matched`); 'no window'; 'sd>20': soft-drop mass > SD_RELAXED;
    'window or AK4<1.2': the window, or an AK4 jet outside 0.8 and within NEAR_R of the axis."""
    base = rec.genSelection(d, 'leading', window=False) & (d['V_pt'] >= rec.PT_RANGE[0]) & \
        (d['V_pt'] < rec.PT_RANGE[1]) & (np.abs(d['V_eta']) < 2.4)
    win = (d['jet_sdMass'] > rec.WINDOW[0]) & (d['jet_sdMass'] < rec.WINDOW[1])
    return {'window': base & win, 'no window': base, 'sd>20': base & (d['jet_sdMass'] > SD_RELAXED),
            'window or AK4<1.2': base & (win | (d['near__dRmin'] < NEAR_R))}


def selectionMasks(d):
    """{label: row mask} of B0, W_R, W_R^first (label 'W<R>first') and W_R^b ('W<R>b'), and of the rows of the
    containment-join check ('jcheck': matched rows with the truth lepton and the hard-process W in PT_RANGE, |eta| <
    2.4, no mass window)."""
    m = {'B0': inJet(d)}
    for R in RADII:
        m['W%g' % R] = candidates(d, R)
        m['W%gfirst' % R] = candidates(d, R, 'first')
        m['W%gb' % R] = candidates(d, R, bAllowed=True)
    m['jcheck'] = d['matched'] & rec.truthLepton(d)[0] & (d['V_pt'] >= rec.PT_RANGE[0]) & \
        (d['V_pt'] < rec.PT_RANGE[1]) & (np.abs(d['V_eta']) < 2.4)
    m.update(relaxed(d))
    return m


def load(sample, lheChunks=None, keepIds=None):
    """(d, None): every recorded AK8 row that is in one of selectionMasks, with the hard-process truth
    (records.loadHP; V_pt, V_eta the LHE W), the hard-process quark directions q1 (the fermion), q2, the selection
    masks as 'sel_<label>', the columns of COLUMNS and, where the meta has them, the shower weights PS_WEIGHTS relative
    to the nominal as 'ps_<name>'. lheChunks, keepIds as pairBenchmark.loadSet."""
    rec.setColumns(COLUMNS)
    try:
        d = rec.loadHP(sample, variants=True, selection=None)
    finally:
        rec.setColumns(None)
    d['V_pt'], d['V_eta'] = d['hp_Wh_pt'], d['hp_Wh_eta']
    lhe = rec.readNpz(sample + '_lhe.npz', [p + '_' + c for p in ('Wh', 'Wh_f') for c in ('E', 'px', 'py', 'pz')])
    W, f = lheTruth.p4(lhe, 'Wh')[:, d['lheRow']], lheTruth.p4(lhe, 'Wh_f')[:, d['lheRow']]
    _, d['q1Eta'], d['q1Phi'], _ = kinematics.ptEtaPhiM(f)
    _, d['q2Eta'], d['q2Phi'], _ = kinematics.ptEtaPhiM(W - f)
    masks = selectionMasks(d)
    keep = np.any(list(masks.values()), axis=0)
    if lheChunks is not None:
        chunk = rec.readNpz(sample + '_lhe.npz', ['lheChunk'])['lheChunk'][d['lheRow']]
        keep &= (chunk >= lheChunks[0]) & (chunk <= lheChunks[1])
    if keepIds is not None:
        keep &= np.isin(d['tt_lheId'], keepIds)
    names = rec.meta(sample).get('psWeightNames') or []
    if 'tt_PSWeight' in d and all(n in names for n in PS_WEIGHTS):
        for nm, x in rec.psWeightRatios(d['tt_PSWeight'][keep], names, PS_WEIGHTS).items():
            d['ps_' + nm] = x
    out = {c: v[keep] for c, v in d.items() if (c in KEEP or '__' in c) and len(v) == len(keep)}
    out.update({c: d[c] for c in d if c.startswith('ps_')})
    out.update({'sel_' + lab: v[keep] for lab, v in masks.items()})
    return out, None


def sets(d, p=None):
    """[(label, estimators (K, n) over all rows, free)]: E3d, the regions R08 ... R15 and R12jn, R15jn, the combination
    of COMBINED, the truth set, the control (R15 of permuted rows) and the guard plant (E3d with its two Im D estimators
    D_sin, sDsin replaced by Gaussian noise of their mean and spread)."""
    one = lambda prefix: np.array([d['%s__%s' % (prefix, e)] for e in rec.EVEN_EST], dtype=float)  # noqa: E731
    even = tuple(polar.EVEN)
    out = [('E3d', one('E3d'), even)]
    out += [(PREFIX[R], one(PREFIX[R]), even) for R in RADII]
    out += [(x, one(x), even) for x in ('R12jn', 'R15jn')]
    out.append(('+'.join(COMBINED), np.vstack([one(x) for x in COMBINED]), even))
    out.append((TRUTH_SET, pb.harmonics(d['thetaStar'], d['phiStar']), even))
    out.append((CONTROL_SET, one('R15')[:, np.random.default_rng(99).permutation(len(d['w']))], even))
    g = one('E3d')
    rng = np.random.default_rng(98)
    for e in ('D_sin', 'sDsin'):
        i = rec.EVEN_EST.index(e)
        ok = np.isfinite(g[i])
        g[i] = rng.normal(g[i][ok].mean(), g[i][ok].std(), len(g[i]))
    out.append((GUARD_PLANT_SET, g, even))
    return out


def selections(d, kind='info'):
    """[(label, mask, set patterns)] for informationRead.boostedRun (kind 'info') or pairBenchmark.compute
    ('shifts'), from the sel_ columns of load."""
    def own(R):
        return [PREFIX[R]]
    if kind == 'shifts':
        pats = {0.8: ['R08'], 1.0: ['R10'], 1.2: ['R12', 'R12jn'], 1.5: ['R15', 'R15jn', '+'.join(COMBINED)]}
        return [('W%g' % R, d['sel_W%g' % R], ['E3d'] + pats[R] + [TRUTH_SET]) for R in RADII] + \
            [(lab, d['sel_' + lab], ['E3d', TRUTH_SET]) for lab in RELAXED]
    allSets = ['E3d', 'R08', 'R10', 'R12', 'R15', 'R12jn', 'R15jn', '+'.join(COMBINED), TRUTH_SET, CONTROL_SET]
    out = [('B0', d['sel_B0'], allSets)]
    out += [('W%g' % R, d['sel_W%g' % R], allSets + ([GUARD_PLANT_SET] if R == 0.8 else [])) for R in RADII]
    out += [('W%g%s' % (R, v), d['sel_W%g%s' % (R, v)], ['E3d'] + own(R) + [TRUTH_SET])
            for v in ('first', 'b') for R in RADII]
    out += [(lab, d['sel_' + lab], ['E3d', 'R12', TRUTH_SET]) for lab in RELAXED]
    return out



# ---- the decision rules of the card (2.2)

def plainSigma(I, N, minRatio=3.0):
    """(sigma (n,), constrained, smallest generalised eigenvalue of (I, N), sigma of the first parameter alone free)
    from an information I and its template noise N: the plain inverse (inf if I is not positive definite) with the
    guard information.guard."""
    ok, lam = information.guard(I, N, minRatio)
    I = (np.asarray(I, float) + np.asarray(I, float).T) / 2
    s = np.sqrt(np.diag(np.linalg.inv(I))) if np.all(np.linalg.eigvalsh(I) > 0) else np.full(len(I), np.inf)
    return s, ok, float(lam[0]), float(I[0, 0] ** -0.5) if I[0, 0] > 0 else float('inf')


def biasOfMax(g, R):
    """The bootstrap bias of the maximum of the values g (n,) whose replicas are R (n, nrep): the mean over replicas
    of the replica maximum minus the observed maximum."""
    return float(np.asarray(R).max(axis=0).mean() - np.max(g))


def criterion1(g, sigma, b, minG=1.3, halvesPull=None):
    """Criterion 1 of one candidate: 'passes' if G' - b >= minG, (G' - b - 1) / sigma >= 3 and (if given) the
    independent-halves recomputation is within 2 sigma; 'fails' if G' - b + 3 sigma < minG; else 'not resolved'."""
    x = g - b
    if x >= minG and (x - 1) / sigma >= 3 and (halvesPull is None or abs(halvesPull) <= 2):
        return 'passes'
    return 'fails' if x + 3 * sigma < minG else 'not resolved'


def criterion2(sigma0, G, e, eRep, e0, e0Rep):
    """Criterion 2 for one variation: Delta = sqrt(sigma0^2 / G + e^2) - sqrt(sigma0^2 + e0^2) of a set with gain G
    and estimator part e against the reference's e0, sigma_Delta the spread of Delta over the paired replicas (eRep,
    e0Rep); verdict 'passes' if Delta + 2 sigma <= 0, 'fails' if Delta - 2 sigma > 0, else 'not resolved' with the
    factor on the events at which the replica sigma would resolve it, (2 sigma / |Delta|)^2."""
    D = float(np.sqrt(sigma0 ** 2 / G + e ** 2) - np.sqrt(sigma0 ** 2 + e0 ** 2))
    Dr = np.sqrt(sigma0 ** 2 / G + np.asarray(eRep) ** 2) - np.sqrt(sigma0 ** 2 + np.asarray(e0Rep) ** 2)
    sD = float(np.std(Dr, ddof=1))
    verdict = 'passes' if D + 2 * sD <= 0 else 'fails' if D - 2 * sD > 0 else 'not resolved'
    return {'Delta': D, 'sigmaDelta': sD, 'verdict': verdict,
            'eventsFactorToResolve': (2 * sD / abs(D)) ** 2 if verdict == 'not resolved' and D != 0 else None}
