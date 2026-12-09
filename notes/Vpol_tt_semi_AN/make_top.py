"""W bosons from top-quark decays in tt l+jets, per W charge: (1) the laboratory helicity-frame density matrix of the
hadronic W predicted from the top-rest-frame helicity fractions (F0, FL, FR) and the event kinematics, against the
simulated truth; (2) the neutrino longitudinal momentum of the leptonic W: decay-angle estimators and their statistical
power. Per charge because Delta (and the analysing power of the reconstructed leptonic-W angle, whose fermion is the
neutrino for W+ and the charged lepton for W-) differ between W+ and W-.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this
directory>). Inputs: vpolcommon.RECORDS/<sample>_lhe.npz of the 4M-event set (hard-process tops, Ws and fermions).
(1) For an unpolarized top the W density matrix in the W helicity frame reached through the top rest frame (axis z' =
W direction there) is diag(F+, F0, F-). The laboratory frame of the AN is reached by a pure boost from the laboratory;
the two W rest frames differ by a rotation, under which z' points opposite to the top's direction in the laboratory-path
W rest frame. Prediction: the rotated matrix averaged over the Ws (predictLab); F from the simulation (top-frame angles), the NNLO prediction or the ATLAS+CMS combination.
(2) Neutrino p_z from the W mass constraint (m_W = 80.4 GeV, p_T(nu) = generator neutrino): the smaller |p_z|, the
real part when the solutions are complex; the solution with m(l nu b) closest to m_t (true b of the same top); the
lepton projection L_P (transverse only). Projected sigma(rho_00) and sigma(Delta) of the leptonic W per estimator from
the response method (estimators P2(cos), cos of the fermion), equal yields, relative to the true angles.
Outputs: top_table.tex, nu_table.tex, numbers_top.tex.
"""
import numpy as np

import anNumbers
import lheTruth
import ttcommon as tc
import vpolcommon as vc
from bvana import polar, spin
from bvana.frames import axisKinematics

MW, MT = 80.4, 172.5
EDGES = (200, 300, 450, 700)
SAMPLES = ['TTsemi_tmpl%d_r4' % k for k in range(10)]   # the 4M-event set (hadronic W pT > 180 GeV at generation)
# W+ helicity fractions in the top rest frame (FR, F0, FL); for W- from tbar, FL <-> FR (CP).
F_NNLO = (0.0017, 0.687, 0.311)          # Czarnecki, Korner, Piclum (as quoted in 2005.03799, Sec. 1)
F_MEAS = (1 - 0.693 - 0.315, 0.693, 0.315)  # ATLAS+CMS 8 TeV combination (2005.03799)


def boostTo(p, ref):
    """Four-vectors p (4, n) in the rest frame of ref (4, n), by a pure boost."""
    beta = ref[1:] / ref[0]
    b2 = np.sum(beta * beta, axis=0)
    g = 1 / np.sqrt(1 - b2)
    bp = np.sum(beta * p[1:], axis=0)
    E = g * (p[0] - bp)
    return np.concatenate([E[None], p[1:] + ((g - 1) * bp / b2 - g * p[0]) * beta])


def truthWs(samples):
    """Per W (hadronic and leptonic) with the top of the same sign, from the LHE records of the samples: four-vectors
    (E, px, py, pz) of W, fermion, antifermion (W - fermion), top, b (top - W); W id, kind (0 hadronic, 1 leptonic), the
    fermion id class d1Id (12 for a neutrino, 11 otherwise, leptonic W only) and the W (pt, eta, phi)."""
    out = []
    for smp in samples:
        lhe = tc.loadLHE(smp)
        for side, kind, top in (('Wh', 0, 'th'), ('Wl', 1, 'tl')):
            W, f, t = lheTruth.p4(lhe, side), lheTruth.p4(lhe, side + '_f'), lheTruth.p4(lhe, top)
            ident = lhe[side + '_id'].astype(float)
            pt = np.hypot(W[1], W[2])
            out.append({'W': W, 'f': f, 'fb': W - f, 't': t, 'b': t - W, 'id': ident,
                        'kind': np.full(len(ident), float(kind)),
                        # the fermion of a leptonic W+ is the neutrino, of a W- the charged lepton
                        'd1Id': np.where((kind == 1) & (ident > 0), 12.0, 11.0),
                        'pt': pt, 'eta': np.arcsinh(W[3] / pt), 'phi': np.arctan2(W[2], W[1]),
                        'topPt': np.hypot(t[1], t[2])})
    return {k: np.concatenate([o[k] for o in out], axis=-1) for k in out[0]}


def labAxes(d):
    z, x = axisKinematics(d['pt'], d['eta'], d['phi'])
    return x, np.cross(z, x, axis=0), z


def anglesIn(p, d, Wp4=None):
    """(theta, phi) of four-vectors p in the laboratory-path helicity frame of the W (Wp4 default the true W)."""
    r = boostTo(p, d['W'] if Wp4 is None else Wp4)[1:]
    x, y, z = labAxes(d) if Wp4 is None else labAxesOf(Wp4)
    return np.arctan2(np.hypot(np.sum(r * x, 0), np.sum(r * y, 0)), np.sum(r * z, 0)), \
        np.arctan2(np.sum(r * y, 0), np.sum(r * x, 0))


def labAxesOf(P):
    pt = np.hypot(P[1], P[2])
    z, x = axisKinematics(pt, np.arcsinh(P[3] / pt), np.arctan2(P[2], P[1]))
    return x, np.cross(z, x, axis=0), z


def topFrameCos(d):
    """cos of the fermion angle to the W direction in the top rest frame (rotation invariant: computed in the
    laboratory-path W rest frame against minus the top direction)."""
    fr = boostTo(d['f'], d['W'])[1:]
    tr = boostTo(d['t'], d['W'])[1:]
    return -np.sum(fr * tr, 0) / np.linalg.norm(fr, axis=0) / np.linalg.norm(tr, axis=0)


def predictLab(d, k, F):
    """Lab-frame THETA predicted from W+ fractions F = (FR, F0, FL). diag(F+, F0, F-) about z' equals
    F0 + (F+ - F-)/2 (n.J) + ((F+ + F-)/2 - F0) (n.J)^2 with n = z' (spin-1 matrices, basis +, 0, -), averaged over
    the Ws; for W- (from tbar) F+ and F- are exchanged."""
    r2 = np.sqrt(2)
    Jp = np.array([[0, r2, 0], [0, 0, r2], [0, 0, 0]], complex)
    J = [(Jp + Jp.conj().T) / 2, (Jp - Jp.conj().T) / 2j, np.diag([1.0, 0, -1]).astype(complex)]
    tr = boostTo(d['t'], d['W'])[1:, k]
    x, y, z = (a[:, k] for a in labAxes(d))
    zp = -tr / np.linalg.norm(tr, axis=0)
    n = np.array([np.sum(zp * x, 0), np.sum(zp * y, 0), np.sum(zp * z, 0)])
    nJ = np.einsum('ae,aij->eij', n, np.array(J))
    plus = d['id'][k] > 0
    Fp = np.where(plus, F[0], F[2])
    Fm = np.where(plus, F[2], F[0])
    rho = (F[1] * np.eye(3)[None] + ((Fp - Fm) / 2)[:, None, None] * nJ +
           ((Fp + Fm) / 2 - F[1])[:, None, None] * (nJ @ nJ)).mean(axis=0)
    return np.array([rho[1, 1].real, rho[0, 2].real, rho[0, 2].imag, (rho[0, 1] - rho[1, 2]).real,
                     (rho[0, 1] - rho[1, 2]).imag, (rho[0, 0] - rho[2, 2]).real, (rho[0, 1] + rho[1, 2]).real,
                     (rho[0, 1] + rho[1, 2]).imag])


def nuSolutions(lep, nu):
    """Neutrino p_z solutions from the W mass constraint with the true neutrino p_T: (pz1, pz2, complex flag)."""
    ptl2 = lep[1] ** 2 + lep[2] ** 2
    mu = MW ** 2 / 2 + lep[1] * nu[1] + lep[2] * nu[2]
    ptn2 = nu[1] ** 2 + nu[2] ** 2
    A = mu * lep[3] / ptl2
    disc = A ** 2 - (lep[0] ** 2 * ptn2 - mu ** 2) / ptl2
    root = np.sqrt(np.clip(disc, 0, None))
    return A + root, A - root, disc < 0


def nuP4(nu, pz):
    return np.stack([np.sqrt(nu[1] ** 2 + nu[2] ** 2 + pz ** 2), nu[1], nu[2], pz])


def neutrinoStudy(d, rows, label, withTop, charge):
    lepW = (d['kind'] == 1) & (d['pt'] > 200) & (d['pt'] < 450) & (np.abs(d['eta']) < 2.4) & \
        (np.sign(d['id']) == charge)
    s = {k: (v[..., lepW] if np.ndim(v) else v) for k, v in d.items()}
    fIsNu = np.isin(np.abs(s['d1Id']), (12, 14, 16))
    nu = np.where(fIsNu, s['f'], s['fb'])
    lep = np.where(fIsNu, s['fb'], s['f'])
    pz1, pz2, cplx = nuSolutions(lep, nu)
    cands = {'small': np.where(np.abs(pz1) < np.abs(pz2), pz1, pz2)}
    if withTop:
        mt = lambda pz: np.sqrt(np.clip(np.sum(np.array([1, -1, -1, -1])[:, None] *
                                               (lep + nuP4(nu, pz) + s['b']) ** 2, 0), 0, None))
        cands['top'] = np.where(np.abs(mt(pz1) - MT) < np.abs(mt(pz2) - MT), pz1, pz2)
    est = {'true': np.cos(anglesIn(s['f'], s)[0])}
    for name, pz in cands.items():
        nr = nuP4(nu, pz)
        Wr = lep + nr
        fr = np.where(fIsNu, nr, lep)
        est[name] = np.cos(anglesIn(fr, s, Wr)[0])
    # L_P = pT(l).pT(W) / pT(W)^2 with pT(W) = pT(l) + MET; cos theta*(l+) = 2 (L_P - 1/2) at high pT; the fermion
    # (d1) is the neutrino for W+ (opposite direction) and the charged lepton for W-.
    WT = lep[1:3] + nu[1:3]
    LP = np.sum(lep[1:3] * WT, 0) / np.sum(WT * WT, 0)
    est['LP'] = np.where(fIsNu, -1, 1) * 2 * (LP - 0.5)
    th, ph = anglesIn(s['f'], s)
    w = np.ones(lepW.sum())
    r = spin.extract(th, ph, 1.0)[0]
    res = {}
    for name, c in est.items():
        c = np.clip(c, -1, 1)
        g = np.array([(3 * c * c - 1) / 2, c])
        resp = polar.responseMatrix(g, th, ph, np.ones_like(th), r, w)
        gbar, cov = polar.meanAndCov(g, w)
        sig = np.sqrt(np.diag(polar.projectedCov(resp, polar.paramsToTheta(r), cov, ['rho_00', 'Delta'])))
        res[name] = sig
    base = res['true']
    cells = []
    for name in ('small', 'top', 'LP'):
        if name in res:
            cells.append('%.2f & %.2f' % (res[name][0] / base[0], res[name][1] / base[1]))
        else:
            cells.append('-- & --')
    rightSmall = np.mean(np.abs(cands['small'] - nu[3]) <= np.abs(np.where(cands['small'] == pz1, pz2, pz1) - nu[3]))
    rows.append('%s & %d & %.0f\\%% & %.0f\\%% & %s \\\\' % (label, lepW.sum(), 100 * cplx.mean(), 100 * rightSmall,
                                                         ' & '.join(cells)))
    return cplx.mean(), rightSmall, res


def main():
    numbers = {}
    rng = np.random.default_rng(3)
    trows = []
    maxPull = maxPullBin = 0.0
    pullsMC, offRho, pullsBin = [], [], []          # simulation minus prediction (simulation's F): pulls of all comparisons, rho_00 offsets
    d = truthWs(SAMPLES)
    had = d['kind'] == 0
    cT = topFrameCos(d)
    th, ph = anglesIn(d['f'], d)
    J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)
    SHOWN = [polar.THETA.index(p) for p in ('rho_00', 'Re_D', 'Delta')]
    # simulated top-frame fractions, inclusive (W+; for an unpolarized top they do not depend on the W direction)
    kp = had & (d['id'] > 0)
    rp = spin.extract(np.arccos(cT[kp]), rng.uniform(-np.pi, np.pi, kp.sum()), 1.0)[0]
    Fmc = (rp[0], rp[1], rp[2])
    numbers['topFzeroMC'] = '%.3f' % Fmc[1]
    for charge, clab, ckey, _ in vc.CHARGES:
        for lo, hi in zip(EDGES[:-1], EDGES[1:]):
            k = had & (d['pt'] >= lo) & (d['pt'] < hi) & (np.abs(d['eta']) < 2.4) & (np.sign(d['id']) == charge)
            rT, cT9 = spin.extract(th[k], ph[k], 1.0)
            truth, tErr = J9 @ rT, np.sqrt(np.diag(J9 @ cT9 @ J9.T))
            # F0 in this bin, from the top-frame angle (the same for W+ and W-)
            F0bin = spin.extract(np.arccos(cT[k]), rng.uniform(-np.pi, np.pi, k.sum()), 1.0)
            cells = ['$%+.3f$' % truth[i] for i in SHOWN] + ['$%.3f \\pm %.3f$' % (F0bin[0][1], np.sqrt(F0bin[1][1, 1]))]
            # the simulation's F of this bin, from its W+ (the W- fractions follow by CP, as predictLab assumes)
            kb = had & (d['pt'] >= lo) & (d['pt'] < hi) & (np.abs(d['eta']) < 2.4) & (d['id'] > 0)
            rb = spin.extract(np.arccos(cT[kb]), rng.uniform(-np.pi, np.pi, kb.sum()), 1.0)[0]
            prBin = predictLab(d, k, (rb[0], rb[1], rb[2]))
            for i in SHOWN:
                maxPullBin = max(maxPullBin, abs(prBin[i] - truth[i]) / tErr[i])
                pullsBin.append((truth[i] - prBin[i]) / tErr[i])
            for F in (Fmc, F_NNLO, F_MEAS):
                pr = predictLab(d, k, F)
                if F is Fmc:
                    for i in SHOWN:
                        maxPull = max(maxPull, abs(pr[i] - truth[i]) / tErr[i])
                        pullsMC.append((truth[i] - pr[i]) / tErr[i])
                    offRho.append((truth[0] - pr[0], tErr[0]))
                cells += ['$%+.3f$' % pr[i] for i in SHOWN]
            trows.append('%s & %d--%d & %d & %s \\\\' % (clab, lo, hi, k.sum(), ' & '.join(cells)))
            if lo == 200:
                numbers['topTruthRhoZero' + ckey] = '%.3f' % truth[0]
                numbers['topTruthRhoZeroErr' + ckey] = '%.3f' % tErr[0]
                numbers['topTruthDelta' + ckey] = '%+.3f' % truth[polar.THETA.index('Delta')]
                pr = predictLab(d, k, F_MEAS)
                numbers['topPredMeasRhoZero' + ckey] = '%.3f' % pr[0]
                numbers['topPredMeasDelta' + ckey] = '%+.3f' % pr[polar.THETA.index('Delta')]
                numbers['topPredNNLORhoZero' + ckey] = '%.3f' % predictLab(d, k, F_NNLO)[0]
                for F, key in ((Fmc, 'Sim'), (F_MEAS, 'MeasFine')):
                    numbers['topPred%sDelta%s' % (key, ckey)] = '%+.4f' % predictLab(d, k, F)[polar.THETA.index('Delta')]
        trows.append('\\addlinespace')
    numbers['topMaxPull'] = '%.1f' % maxPull
    numbers['topMaxPullBinF'] = '%.1f' % maxPullBin
    pm = np.array(pullsMC)
    numbers['topChiTwo'], numbers['topNdf'] = '%.0f' % np.sum(pm ** 2), '%d' % len(pm)
    numbers['topPullMean'], numbers['topPullWidth'] = '%+.2f' % pm.mean(), '%.2f' % pm.std(ddof=1)
    o, e = np.array(offRho).T
    wt = 1 / e ** 2                   # error-weighted: the low-pT bins dominate, as they do the measurement
    numbers['topRhoZeroOffset'] = '%+.4f' % (np.sum(wt * o) / wt.sum())
    numbers['topRhoZeroOffsetErr'] = '%.4f' % (1 / np.sqrt(wt.sum()))
    numbers['topRhoZeroOffsetPositive'] = '%d' % int(np.sum(o > 0))
    numbers['topChiTwoBinF'] = '%.0f' % np.sum(np.array(pullsBin) ** 2)
    numbers['topRhoZeroOffsetN'] = '%d' % len(offRho)
    with open('top_table.tex', 'w') as f:
        f.write('%% Generated by make_top.py; do not edit.\n\\begin{tabular}{llr' + 'c' * 13 + '}\n\\toprule\n')
        f.write(' & & & \\multicolumn{4}{c}{simulation} & \\multicolumn{3}{c}{pred., $F$ of simulation} & '
                '\\multicolumn{3}{c}{pred., NNLO $F$} & \\multicolumn{3}{c}{pred., measured $F$} \\\\\n')
        f.write('$W$ & $\\pt^W$ [GeV] & Events & ' + ' & '.join(['$\\rhoz$', '$\\Re D$', '$\\Delta$']) + ' & $F_0$ & ' +
                ' & '.join(['$\\rhoz$', '$\\Re D$', '$\\Delta$'] * 3) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(trows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')

    nrows, worst = [], []
    for charge, clab, ckey, _ in vc.CHARGES:
        c, rs, res = neutrinoStudy(d, nrows, 'leptonic ' + clab, True, charge)
        worst.append(max(res[n][i] / res['true'][i] for n in ('small', 'top') for i in (0, 1)))
        numbers['nuComplex' + ckey] = '%.0f' % (100 * c)
        numbers['nuSmallRight' + ckey] = '%.0f' % (100 * rs)
    numbers['nuMaxLoss'] = '%.0f' % (100 * (max(worst) - 1))
    with open('nu_table.tex', 'w') as f:
        f.write('%% Generated by make_top.py; do not edit.\n\\begin{tabular}{lrcc' + 'cc' * 3 + '}\n\\toprule\n')
        f.write(' & & & & \\multicolumn{2}{c}{smaller $|p_z|$} & \\multicolumn{2}{c}{$m_t$ constraint} & '
                '\\multicolumn{2}{c}{$L_P$} \\\\\n$W$ & Events & complex & smaller right & ' +
                ' & '.join(['$\\rhoz$', '$\\Delta$'] * 3) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(nrows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_top.tex', numbers, __file__)


if __name__ == '__main__':
    main()
