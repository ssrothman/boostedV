"""Does the dipole shower's turn of the hadronic decay azimuth reach the measurement (planning/shower_production/
herwig_dipole.md, section 2.7)? Hard-process and shower decay angles in the lab helicity frame (spin.helicityAnglesP4).

    python3 azimuthTests.py selection <sample> <out.json> --events EV.npz [--plant] [--nboot N] [--ids IDS.npz]
        (a) Efficiency of pairBenchmark.baseSelection among the LHE events of the measurement window (hard-process
        W pT in PT_RANGE, |eta| < 2.4) that have a shower event, in cells of pT x |eta| x cos theta and 16 bins of phi
        (recoilMaps.azimuthEfficiency), once with the level-(ii) angles (the recoilRead events output EV.npz: cLab2,
        the hard-process phi plus dphiLab), once with the hard-process ones: chi2 against flat, and the cell-averaged
        relative Fourier amplitudes. Then, on the selected rows, the shift of the five parameters fitted to the
        hard-process harmonics (records.shiftWithError, response of the reweighted rows) when the rows are weighted
        by c0 / eff(phi_ii) (the phi part of the selection) and by eff(phi_hp) / eff(phi_ii) at the same level-(ii)
        cell (the azimuth-change part: the rows as if the azimuth had not changed) and by eff(phi_ii + undo) /
        eff(phi_ii) (the turn part: as if the dipole map had not turned it; undo = +dphi_W, + pi where p_z changed
        sign). --ids: both parts also on the rows of these LHE ids (the azimuth-change part also on those whose
        azimuth changed by less than pi/2). --plant drops each selected row with probability 0.05 (1 + cos 2 phi_ii)
        first, and records its expectation (the unplanted rows weighted by their keep probability) and the flattened
        planted rows against the flattened unplanted ones (paired by LHE id; 0 if the reweighting removes the plant).
        The noise of the
        efficiency model: the spread of the turn part over draws of the m <= 2 coefficients from their covariance;
        its binning: the turn part with finer and with coarse |eta| cells.
    python3 azimuthTests.py fit <sample> <ids.npz> <out.json> --events EV.npz [--nboot N]
        (b) On the selected rows of the LHE ids (lheId): the five parameters fitted to the shower harmonics minus those
        fitted to the hard-process harmonics, one response (the hard-process harmonics of these rows); the moment
        -5 Delta<cos^2 theta>, the turn's distribution, the raw harmonic means' shifts; the checks: null (shower
        angles = hard-process angles), theta plant (shower cos theta scaled by 0.998), phi plant (hard-process phi
        rotated by pi/4); the mechanism check: the same shift with the rows weighted by c0 / eff(phi_ii) of the
        selection test (both fits); and the turn undone (phi_ii + dphi_W, + pi where p_z changed sign) and refitted:
        on these rows against the shower fit (and the check that the undone azimuth is the hard-process one), and on
        all selected rows (turnUndoneAllRows: shower minus hard process, and shower minus shower with the turn undone).
Outputs JSON; herwigDipoleSummary.py --azimuth folds them into the study's result file.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol); records
from EOS (records.py; VPOL_QUICK for a tenth).
"""
import argparse
import json

import numpy as np

import lheTruth
import pairBenchmark as pb
import recoilMaps as rm
import records as rec
from bvana import kinematics, polar, spin

PT_EDGES = np.array([200, 300, 450.0])
# fine near eta = 0, where p_z(W) changes sign and the cos phi term must vanish (z -> -z symmetry of the selection)
ETA_EDGES = np.array([0, 0.1, 0.2, 0.3, 0.45, 0.6, 1.2, 1.8, 2.4])
ETA_EDGES_FINER = np.array([0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.45, 0.6, 0.9, 1.2, 1.8, 2.4])
ETA_EDGES_COARSE = np.array([0, 0.6, 1.2, 1.8, 2.4])
C_EDGES = np.linspace(-1, 1, 11)
PLANT_SEED = 20261216
MODEL_DRAWS = 20


def selectedRows(sample):
    """Rows of baseSelection (hard-process W kinematics) with both angle levels."""
    rec.setColumns(('matched',))
    try:
        d = rec.withVariantsOne(sample, hp=True)
    finally:
        rec.setColumns(None)
    k = pb.baseSelection(d)
    return {c: d[c][k] for c in ('thetaStar', 'phiStar', 'thetaStar_shower', 'phiStar_shower', 'w', 'lheRow',
                                 'tt_lheId', 'V_pt', 'V_eta')}


def fitShift(d, g, gv, rGen, nboot, wNom=None, wVar=None):
    """Parameters fitted to gv (weights wVar) minus those fitted to g (weights wNom) on the same rows d, with the
    response of g; sigma from paired replicas (records.shiftWithError)."""
    n = len(d['w'])
    dn = dict(d, w=d['w'] * (1 if wNom is None else wNom))
    dv = dict(d, w=d['w'] * (1 if wVar is None else wVar))
    ones = np.ones(n, bool)
    sh, er, _ = rec.shiftWithError(dn, ones, g, rGen, dv, ones, gv, free=polar.EVEN, nboot=nboot,
                                   rng=np.random.default_rng(23), ids=(d['lheRow'], d['lheRow']))
    return {p: [float(a), float(b)] for p, a, b in zip(polar.EVEN, sh, er)}


def eventAngles(sample, events):
    """Per LHE-joined event of the window: LHE row, pT, |eta| of the hard-process W, the hard-process (theta, phi) and
    the level-(ii) ones (phi_ii = phi + the recoilRead events output's dphiLab, cos theta_ii its cLab2), and the
    rotation that undoes the dipole map's turn, undo = +dphi_W (+ pi where p_z(W) changed sign) = dphiPred - dphiLab."""
    lhe = rec.loadLHE(sample)
    tt = rec.readNpz(sample + '_tt.npz', ['event', 'lheId', 'Wh_mass', 'Wl_mass'])
    iL, iT = lheTruth.join(lhe, tt)
    q = np.load(events)
    pos = np.minimum(np.searchsorted(tt['event'], q['event']), len(tt['event']) - 1)
    known = tt['event'][pos] == q['event']
    rowOf = np.full(len(tt['event']), -1)
    rowOf[iT] = iL
    row = np.where(known, rowOf[pos], -1)
    keep = row >= 0
    row = row[keep]
    W, f = lheTruth.p4(lhe, 'Wh')[:, row], lheTruth.p4(lhe, 'Wh_f')[:, row]
    th, ph = spin.helicityAnglesP4(W, f)
    pt, eta, _, _ = kinematics.ptEtaPhiM(W)
    if not np.allclose(np.cos(th), q['had_cLab1'][keep], atol=1e-4):
        raise ValueError(events + ': hard-process angles differ from the events output')
    win = (pt >= rec.PT_RANGE[0]) & (pt < rec.PT_RANGE[1]) & (np.abs(eta) < 2.4)
    dphi = q['had_dphiLab'][keep].astype(np.float64)
    e = dict(row=row, pt=pt, aeta=np.abs(eta), c=np.cos(th), phi=ph, c2=q['had_cLab2'][keep].astype(np.float64),
             phi2=np.angle(np.exp(1j * (ph + dphi))),
             undo=np.angle(np.exp(1j * (q['had_dphiPred'][keep].astype(np.float64) - dphi))))
    return {k: v[win] for k, v in e.items()}


def cellsOf(pt, aeta, c, etaEdges=ETA_EDGES):
    return rm.cellIndex([pt, aeta, c], [PT_EDGES, etaEdges, C_EDGES])


def poorCells(coef):
    """Cells without a fit, or whose m <= 2 fit is not above a quarter of its mean at every phi."""
    grid = np.linspace(-np.pi, np.pi, 361)[:, None, None]
    eff = coef[None, :, 0] + np.sum(coef[None, :, 1::2] * np.cos(grid * [1, 2]) + coef[None, :, 2::2] *
                                    np.sin(grid * [1, 2]), axis=2)
    return ~np.isfinite(coef[:, 0]) | np.any(~(eff > 0.25 * coef[None, :, 0]), axis=0)


def efficiencyModel(sample, d, events, etaEdges=ETA_EDGES):
    """The efficiency of the selected rows d among the window's events against the level-(ii) azimuth per cell of
    (pT, |eta|, cos theta (ii)), and the same against the hard-process azimuth and angle; checks that the selected
    rows' level-(ii) angles in the records equal those of the events output. Returns (fit against level (ii) up to
    m = 4, the same against the hard process, the m <= 2 coefficients for the weights, the level-(ii) cells of d, the
    count of cells and selected rows whose weights were taken flat, the undo rotation of d's rows); the coefficients
    come with their covariance (cov, 0 in the flat cells)."""
    e = eventAngles(sample, events)
    if len(np.unique(d['lheRow'])) != len(d['lheRow']):
        raise ValueError('more than one selected row per LHE event')
    pos = np.searchsorted(e['row'], d['lheRow']) if np.all(np.diff(e['row']) > 0) else None
    if pos is None:
        order = np.argsort(e['row'])
        e = {k: v[order] for k, v in e.items()}
        pos = np.searchsorted(e['row'], d['lheRow'])
    pos = np.minimum(pos, len(e['row']) - 1)
    if not np.array_equal(e['row'][pos], d['lheRow']):
        raise ValueError('selected rows outside the window of joined events')
    dphi = np.angle(np.exp(1j * (e['phi2'][pos] - d['phiStar_shower'])))
    if np.max(np.abs(np.cos(d['thetaStar_shower']) - e['c2'][pos])) > 1e-4 or np.max(np.abs(dphi)) > 1e-3:
        raise ValueError('level-(ii) angles of the records and the events output differ')
    passed = np.zeros(len(e['row']), bool)
    passed[pos] = True
    cells, nCells = cellsOf(e['pt'], e['aeta'], e['c2'], etaEdges)
    # the weights use m <= 2 only: higher harmonics are noise in the sparse cells and can make eff < 0
    r2 = rm.azimuthEfficiency(cells, e['phi2'], passed, nCells, mMax=2)
    coef, cov = r2['coef'], r2['cov']
    bad = poorCells(coef)
    coef[bad, 1:] = 0
    coef[bad, 0] = 1
    cov[bad] = 0
    cellsHP, _ = cellsOf(e['pt'], e['aeta'], e['c'], etaEdges)
    flat = dict(cells=int(bad.sum()), selectedRows=int(np.isin(cells[pos], np.flatnonzero(bad)).sum()))
    return (rm.azimuthEfficiency(cells, e['phi2'], passed, nCells),
            rm.azimuthEfficiency(cellsHP, e['phi'], passed, nCells), (coef, cov), cells[pos], flat, e['undo'][pos])


def weights(cs, phi, coef):
    w = rm.flatteningWeights(cs, phi, coef)
    if not np.all(np.isfinite(w) & (w > 0)):
        raise ValueError('flattening weights not finite and positive')
    return w


def amplitudes(r):
    """Cell-averaged relative amplitudes with the q <-> qbar symmetry of the selection, eff(theta, phi) =
    eff(pi - theta, phi + pi): the odd-m amplitudes enter with the sign of cos theta."""
    nC = len(C_EDGES) - 1
    cSign = np.where(np.arange(r['coef'].shape[0]) % nC < nC // 2, -1.0, 1.0)
    sign = np.where(np.array([1, 1, 0, 0, 1, 1, 0, 0], bool)[None], cSign[:, None], 1.0)
    rel, rs = r['relativeCells'] * sign, r['relativeCellsSigma']
    good = np.all(np.isfinite(rel), axis=1)
    wv = 1 / rs[good] ** 2
    return dict(chi2=r['chi2'], ndf=r['ndf'], relative=(np.sum(wv * rel[good], axis=0) / wv.sum(axis=0)).tolist(),
                relativeSigma=(1 / np.sqrt(wv.sum(axis=0))).tolist(), events=int(r['n'].sum()),
                selected=int(r['k'].sum()))


def selection(a):
    d = selectedRows(a.sample)
    rGen = rec.halves(nominal=[a.sample])[0]
    expected = flatDiff = None
    if a.plant:
        # on the level-(ii) azimuth, which the selection sees; its expectation: the rows weighted by the keep
        # probability
        keepP = 1 - 0.05 * (1 + np.cos(2 * d['phiStar_shower']))
        g0 = pb.harmonics(d['thetaStar'], d['phiStar'])
        expected = fitShift(d, g0, g0, rGen, a.nboot, wVar=keepP)
        _, _, (coef0, _), cs0, _, _ = efficiencyModel(a.sample, d, a.events)
        d0 = dict(d, w=d['w'] * weights(cs0, d['phiStar_shower'], coef0))
        drop = np.random.default_rng(PLANT_SEED).uniform(size=len(d['w'])) > keepP
        d = {c: x[~drop] for c, x in d.items()}
    r, rHP, (coef, cov), cs, flat, undo = efficiencyModel(a.sample, d, a.events)
    wFlat = weights(cs, d['phiStar_shower'], coef)
    if a.plant:
        # the flattened planted rows against the flattened unplanted ones: 0 if the reweighting removes the plant
        dv = dict(d, w=d['w'] * wFlat)
        sh, er, _ = rec.shiftWithError(d0, np.ones(len(d0['w']), bool), g0, rGen, dv, np.ones(len(dv['w']), bool),
                                       pb.harmonics(d['thetaStar'], d['phiStar']), free=polar.EVEN, nboot=a.nboot,
                                       rng=np.random.default_rng(23), ids=(d0['lheRow'], dv['lheRow']))
        flatDiff = {p: [float(x), float(y)] for p, x, y in zip(polar.EVEN, sh, er)}
    # eff(phi_hp) / eff(phi_ii) at the same level-(ii) theta: the rows as if the azimuth had not changed
    wSame = wFlat / weights(cs, d['phiStar'], coef)
    # eff(phi_ii + undo) / eff(phi_ii): as if the dipole map had not turned the azimuth (H1)
    wUndo = wFlat / weights(cs, d['phiStar_shower'] + undo, coef)
    g = pb.harmonics(d['thetaStar'], d['phiStar'])
    out = dict(sample=a.sample, plant=a.plant, levelII=amplitudes(r), hardProcess=amplitudes(rHP),
               amplitudes=['a1 sgn(c)', 'b1 sgn(c)', 'a2', 'b2', 'a3 sgn(c)', 'b3 sgn(c)', 'a4', 'b4'],
               weightQuantiles=np.quantile(wSame, [0, 0.001, 0.5, 0.999, 1]).tolist(), cellsTakenFlat=flat,
               phiPart=fitShift(d, g, g, rGen, a.nboot, wNom=wFlat),
               azimuthChangePart=fitShift(d, g, g, rGen, a.nboot, wNom=wSame),
               turnPart=fitShift(d, g, g, rGen, a.nboot, wNom=wUndo), plantExpected=expected,
               plantFlattenedDifference=flatDiff)
    if a.ids:
        k = np.isin(d['tt_lheId'], np.load(a.ids)['lheId'])
        turn = np.abs(np.angle(np.exp(1j * (d['phiStar_shower'] - d['phiStar']))))
        part = dict(ids=a.ids, rows=int(k.sum()), fractionTurnAbovePiHalf=float(np.mean(turn[k] > np.pi / 2)))
        for name, m in (('azimuthChangePart', k), ('azimuthChangePartTurnBelowPiHalf', k & (turn < np.pi / 2))):
            dk = {c: x[m] for c, x in d.items()}
            part[name] = fitShift(dk, g[:, m], g[:, m], rGen, a.nboot, wNom=wSame[m])
        dk = {c: x[k] for c, x in d.items()}
        part['turnPart'] = fitShift(dk, g[:, k], g[:, k], rGen, a.nboot, wNom=wUndo[k])
        out['idPart'] = part
    # the noise of the efficiency model, which the replicas do not hold: the turn part with the coefficients drawn
    # from their covariance
    rng = np.random.default_rng(PLANT_SEED)
    draws = []
    for _ in range(MODEL_DRAWS):
        c = coef + np.einsum('cij,cj->ci', np.linalg.cholesky(cov + 1e-30 * np.eye(cov.shape[1])),
                             rng.standard_normal(coef.shape))
        # a drawn cell that dips below a quarter of its mean keeps its central fit
        poor = poorCells(c)
        c[poor] = coef[poor]
        wF = rm.flatteningWeights(cs, d['phiStar_shower'], c)
        wU = wF / rm.flatteningWeights(cs, d['phiStar_shower'] + undo, c)
        if np.all(np.isfinite(wU) & (wU > 0)):
            draws.append([fitShift(d, g, g, rGen, 2, wNom=wU)[p][0] for p in polar.EVEN])
    out['turnPartModelSpread'] = dict(draws=len(draws), sigma=dict(zip(polar.EVEN, np.std(draws, axis=0, ddof=1)
                                                                         .tolist())))
    # the binning of the model: the turn part with finer and with the earlier coarse |eta| cells
    for name, edges in (('finer', ETA_EDGES_FINER), ('coarse', ETA_EDGES_COARSE)):
        _, _, (cb, _), csb, flatb, _ = efficiencyModel(a.sample, d, a.events, edges)
        wU = weights(csb, d['phiStar_shower'], cb) / weights(csb, d['phiStar_shower'] + undo, cb)
        out['turnPartCells_' + name] = dict(etaEdges=edges.tolist(), cellsTakenFlat=flatb,
                                            shift=fitShift(d, g, g, rGen, a.nboot, wNom=wU))
    return out


def harmonicShift(g, gv, w):
    """Weighted mean of gv - g per harmonic and its standard error (the same rows)."""
    x = gv - g
    m = (x * w).sum(axis=1) / w.sum()
    se = np.sqrt(((x - m[:, None]) ** 2 * w ** 2).sum(axis=1)) / w.sum()
    return [[float(a), float(b)] for a, b in zip(m, se)]


def fitTest(a):
    dAll = selectedRows(a.sample)
    kId = np.isin(dAll['tt_lheId'], np.load(a.ids)['lheId'])
    d = {c: x[kId] for c, x in dAll.items()}
    th, ph, ths, phs = d['thetaStar'], d['phiStar'], d['thetaStar_shower'], d['phiStar_shower']
    dc = np.abs(np.cos(ths) - np.cos(th))
    turn = np.angle(np.exp(1j * (phs - ph)))
    g, gs = pb.harmonics(th, ph), pb.harmonics(ths, phs)
    rGen = rec.halves(nominal=[a.sample])[0]
    w = d['w']
    c2 = lambda c: float(np.sum(w * c ** 2) / w.sum())
    cPlant = np.clip(0.998 * np.cos(ths), -1, 1)
    out = dict(sample=a.sample, ids=a.ids, rows=len(w), maxAbsDeltaCos=float(dc.max()),
               fractionAbsDeltaCosAbove1e5=float(np.mean(dc > 1e-5)),
               fractionTurnAbovePiHalf=float(np.mean(np.abs(turn) > np.pi / 2)),
               meanCos2Turn=float(np.sum(w * np.cos(2 * turn)) / w.sum()),
               turnQuantiles=dict(zip(('5', '50', '95'), np.percentile(np.abs(turn), [5, 50, 95]).tolist())),
               momentRho00=-5 * (c2(np.cos(ths)) - c2(np.cos(th))),
               momentRho00PlantTheta=-5 * (c2(cPlant) - c2(np.cos(th))),
               harmonics=['P2', 's2 cos 2phi', 's2 sin 2phi', 'sin 2theta cos phi', 'sin 2theta sin phi'],
               harmonicShift=harmonicShift(g, gs, w))
    out['shift'] = fitShift(d, g, gs, rGen, a.nboot)
    out['null'] = fitShift(d, g, g, rGen, a.nboot)
    out['plantTheta'] = fitShift(d, g, pb.harmonics(np.arccos(cPlant), phs), rGen, a.nboot)
    out['plantRotation'] = fitShift(d, g, pb.harmonics(th, ph + np.pi / 4), rGen, a.nboot)
    # the mechanism check: the same rows with the selection's azimuth dependence weighted out
    _, _, (coef, _), cs, out['cellsTakenFlat'], undo = efficiencyModel(a.sample, dAll, a.events)
    wFlat = weights(cs[kId], phs, coef)
    # the turn undone (+dphi_W, + pi where p_z changed sign) and refitted, on these rows and on all selected rows
    undone = phs + undo[kId]
    dUn = np.abs(np.angle(np.exp(1j * (undone - ph))))
    out['undoneEqualsHardProcess'] = dict(fraction1e3=float(np.mean(dUn < 1e-3)), max=float(dUn.max()))
    out['turnUndone'] = fitShift(d, pb.harmonics(ths, undone), gs, rGen, a.nboot)
    gAll = pb.harmonics(dAll['thetaStar'], dAll['phiStar'])
    out['turnUndoneAllRows'] = dict(rows=len(dAll['w']), shift=fitShift(
        dAll, gAll, pb.harmonics(dAll['thetaStar_shower'], dAll['phiStar_shower']), rGen, a.nboot),
        turnEffect=fitShift(dAll, pb.harmonics(dAll['thetaStar_shower'], dAll['phiStar_shower'] + undo),
                            pb.harmonics(dAll['thetaStar_shower'], dAll['phiStar_shower']), rGen, a.nboot))
    out['shiftFlattened'] = fitShift(d, g, gs, rGen, a.nboot, wNom=wFlat, wVar=wFlat)
    out['harmonicShiftFlattened'] = harmonicShift(g, gs, w * wFlat)
    # what the fit of the hard-process harmonics returns (the response's origin): the reference of the rotation plant
    out['rGen'] = dict(zip(polar.EVEN, polar.paramsToTheta(rGen)[:5].tolist()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('selection', 'fit'))
    ap.add_argument('sample')
    ap.add_argument('args', nargs='+')
    ap.add_argument('--plant', action='store_true')
    ap.add_argument('--nboot', type=int, default=100)
    ap.add_argument('--ids', help='selection: also the azimuth-change part on the rows of these LHE ids')
    ap.add_argument('--events', required=True, help='recoilRead events output of the sample (needs event, '
                    'had_cLab1, had_cLab2, had_dphiLab)')
    a = ap.parse_args()
    if a.mode == 'selection':
        a.out, = a.args
        res = selection(a)
    else:
        a.ids, a.out = a.args
        res = fitTest(a)
    with open(a.out, 'w') as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ('efficiencyPerCell',)}, indent=1))


if __name__ == '__main__':
    main()
