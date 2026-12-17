"""W bosons from top-quark decays in tt l+jets, per W charge: (1) the laboratory helicity-frame density matrix of the
hadronic W predicted from the top-rest-frame helicity fractions (F0, FL, FR) and the event kinematics, against the
simulated truth; (2) the neutrino longitudinal momentum of the leptonic W: decay-angle estimators and their statistical
power. Per charge because Delta (and the analysing power of the reconstructed leptonic-W angle, whose fermion is the
neutrino for W+ and the charged lepton for W-) differ between W+ and W-.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:<this
directory>; fsspec-xrootd for the records on EOS); the report reads no records. Samples: the 4M-event set (hard-process
tops, Ws and fermions).
(1) For an unpolarized top the W density matrix in the W helicity frame reached through the top rest frame (axis z' =
W direction there) is diag(F+, F0, F-). The laboratory frame of the AN is reached by a pure boost from the laboratory;
the two W rest frames differ by a rotation, under which z' points opposite to the top's direction in the laboratory-path
W rest frame. Prediction: the rotated matrix averaged over the Ws (predictLab); F from the simulation (top-frame angles), the NNLO prediction or the ATLAS+CMS combination.
(2) Neutrino p_z from the W mass constraint (m_W = 80.4 GeV, p_T(nu) = generator neutrino): the smaller |p_z|, the
real part when the solutions are complex; the solution with m(l nu b) closest to m_t (true b of the same top); the
lepton projection L_P (transverse only). Projected sigma(rho_00) and sigma(Delta) of the leptonic W per estimator from
the response method (estimators P2(cos), cos of the fermion), equal yields, relative to the true angles.
The simulated fractions (topFzeroMC) come from the MadEvent decay chain with the hadronic-W requirement and carry its
generation artifact (the note's section "A generation artifact of the MadGraph decay chain"): they are the
simulation's own fractions, against which the kinematic prediction is tested, not a physical F0.
Control (CONTROLS): the same prediction, each sample with its own fractions (vibegraph events weighted), on MadSpin
and on the boosted vibegraph tier 1. Issue MG8 asks whether it closes on vibegraph, where the expected rho_00 offset is
not zero but the shift by electroweak tt production, whose tops are polarised (delta_EW of the MG8 pilot). The
prediction with the NNLO fractions instead of the sample's own shows that the comparison responds to a change of the
prediction.
MG8 pilot (--pilot DIR): the outputs of the pilot of a hard-process SM-diagram vibegraph control
(planning/mg8_control.md: top_pilot.json, ew_exact.json and pilot_cost.json of its scripts in DIR/scripts), copied into
result_mg8pilot.json with their checksums. The report projects the offset error of a control of PILOT_TARGET passing
events pooled with tier 1, its significance at tier 1's central value, and its cost.
Same-event error (replicaDiffs): the fractions, the laboratory truth and the prediction come from the same events, so
the error of simulation minus prediction comes from NREP Poisson-bootstrap replicas that reweight all three at once;
chi2 over all bins with the replica covariance (Hartlap-corrected) and the rho_00 offset with the replica error.
Validated on MadSpin (scratch planted runs): the replica means reproduce the nominal differences (rms pull 0.9; not
exchanging F+ and F- for W- gives 380) and the replica spread the truth error (0.92-1.12; truth not reweighted gives
0.07-0.17); the report asserts the first.

Two steps:
    python3 make_top.py --compute    analysis: the LHE records (a few CPU-minutes; submit_an.py --lazy, or local)
    python3 make_top.py --pilot DIR  the MG8 pilot's outputs in DIR (seconds)
    python3 make_top.py              report: tables and macros from the results (seconds)
Inputs: analysis: <sample>_lhe.npz of SAMPLES and CONTROLS (records.readNpz: VPOL_RECORDS, else EOS records.EOS_DIRS);
pilot: DIR/{top_pilot,ew_exact,pilot_cost}.json; report: result_top.json and result_mg8pilot.json
(anResults.readResult).
Outputs: analysis: result_top.json; pilot: result_mg8pilot.json; report: top_table.tex, nu_table.tex, numbers_top.tex.
"""
import argparse
import hashlib
import json
import os

import numpy as np
from scipy import stats

import anNumbers
import anPaths
import anResults
from bvana import kinematics, neutrino, polar, spin
from bvana.frames import axisKinematics
from vpolconst import CHARGES

tc = anResults.lazyImport('ttcommon')
lheTruth = anResults.lazyImport('lheTruth')
rec = anResults.lazyImport('records')
ms = anResults.lazyImport('make_states')    # inputMeta: path, size, sha256 of a record file

MW, MT = 80.4, 172.5
EDGES = (200, 300, 450, 700)
NREP = 200               # Poisson-bootstrap replicas of simulation minus prediction
SAMPLES = ['TTsemi_tmpl%d_r4' % k for k in range(10)]   # the 4M-event set (hadronic W pT > 180 GeV at generation)
# controls of the laboratory prediction (Appendix issue MG8)
CONTROLS = {'MS': ['TTsemi_incl_ms0to39'],     # MadSpin, inclusive
            'VG': ['t1P0']}                    # vibegraph, boosted tier 1
# W+ helicity fractions in the top rest frame (FR, F0, FL); for W- from tbar, FL <-> FR (CP).
F_NNLO = (0.0017, 0.687, 0.311)          # Czarnecki, Korner, Piclum (as quoted in 2005.03799, Sec. 1)
F_MEAS = (1 - 0.693 - 0.315, 0.693, 0.315)  # ATLAS+CMS 8 TeV combination (2005.03799)
PILOT_FILES = ('top_pilot.json', 'ew_exact.json', 'pilot_cost.json')
PILOT_TARGET = 16e6      # passing events of the MG8 control (planning/mg8_control.md)


def truthWs(samples, kind):
    """Per W of one kind (0 hadronic, 1 leptonic) with the top of the same sign, from the LHE records of the samples:
    four-vectors (E, px, py, pz) of W, fermion, antifermion (W - fermion), top, b (top - W); W id, kind, the fermion id
    class d1Id (12 for a neutrino, 11 otherwise, leptonic W only), the W (pt, eta, phi) and the event weight w (vibegraph
    events are weighted; 1 where the record has no weight column)."""
    side, top = (('Wh', 'th'), ('Wl', 'tl'))[kind]
    out = []
    for smp in samples:
        lhe = tc.loadLHE(smp)
        W, f, t = lheTruth.p4(lhe, side), lheTruth.p4(lhe, side + '_f'), lheTruth.p4(lhe, top)
        ident = lhe[side + '_id'].astype(float)
        pt, eta, phi, _ = kinematics.ptEtaPhiM(W)
        out.append({'W': W, 'f': f, 'fb': W - f, 't': t, 'b': t - W, 'id': ident,
                    'kind': np.full(len(ident), float(kind)),
                    # the fermion of a leptonic W+ is the neutrino, of a W- the charged lepton
                    'd1Id': np.where((kind == 1) & (ident > 0), 12.0, 11.0),
                    'pt': pt, 'eta': eta, 'phi': phi,
                    'topPt': np.hypot(t[1], t[2]),
                    'w': lhe['weight'].astype(float) if 'weight' in lhe else np.ones(len(ident))})
    return {k: np.concatenate([o.pop(k) for o in out], axis=-1) for k in list(out[0])}


def anglesIn(p, d, Wp4=None):
    """(theta, phi) of four-vectors p in the laboratory-path helicity frame of the W (Wp4 default the true W)."""
    return spin.helicityAnglesP4(d['W'] if Wp4 is None else Wp4, p)


def topFrameCos(d):
    """cos of the fermion angle to the W direction in the top rest frame (rotation invariant: computed in the
    laboratory-path W rest frame against minus the top direction)."""
    beta = d['W'][1:] / d['W'][0]
    fr, tr = spin.boost(d['f'], beta)[1:], spin.boost(d['t'], beta)[1:]
    return -np.sum(fr * tr, 0) / np.linalg.norm(fr, axis=0) / np.linalg.norm(tr, axis=0)


def axisSpin(d, k):
    """Per W of the selection k, n.J (n, 3, 3): n = z', the top-frame helicity axis, in the laboratory helicity frame."""
    r2 = np.sqrt(2)
    Jp = np.array([[0, r2, 0], [0, 0, r2], [0, 0, 0]], complex)
    J = [(Jp + Jp.conj().T) / 2, (Jp - Jp.conj().T) / 2j, np.diag([1.0, 0, -1]).astype(complex)]
    tr = spin.boost(d['t'], d['W'][1:] / d['W'][0])[1:, k]
    z, x = axisKinematics(d['pt'][k], d['eta'][k], d['phi'][k])
    y = np.cross(z, x, axis=0)
    zp = -tr / np.linalg.norm(tr, axis=0)
    n = np.array([np.sum(zp * x, 0), np.sum(zp * y, 0), np.sum(zp * z, 0)])
    return np.einsum('ae,aij->eij', n, np.array(J))


def rhoTheta(rho):
    """THETA of the single W (rho_00, Re/Im rho_+-, Re/Im D, Delta, Re/Im S) from rho (..., 3, 3)."""
    return np.stack([rho[..., 1, 1].real, rho[..., 0, 2].real, rho[..., 0, 2].imag, (rho[..., 0, 1] - rho[..., 1, 2]).real,
                     (rho[..., 0, 1] - rho[..., 1, 2]).imag, (rho[..., 0, 0] - rho[..., 2, 2]).real,
                     (rho[..., 0, 1] + rho[..., 1, 2]).real, (rho[..., 0, 1] + rho[..., 1, 2]).imag], axis=-1)


def predictLab(d, k, F):
    """Lab-frame THETA predicted from W+ fractions F = (FR, F0, FL). diag(F+, F0, F-) about z' equals
    F0 + (F+ - F-)/2 (n.J) + ((F+ + F-)/2 - F0) (n.J)^2 with n = z' (spin-1 matrices, basis +, 0, -), averaged over
    the Ws; for W- (from tbar) F+ and F- are exchanged."""
    nJ = axisSpin(d, k)
    plus = d['id'][k] > 0
    Fp = np.where(plus, F[0], F[2])
    Fm = np.where(plus, F[2], F[0])
    rho = np.average(F[1] * np.eye(3)[None] + ((Fp - Fm) / 2)[:, None, None] * nJ +
                     ((Fp + Fm) / 2 - F[1])[:, None, None] * (nJ @ nJ), axis=0, weights=d['w'][k])
    return rhoTheta(rho)


def replicaDiffs(d, bins, rng, nRep=None, chunk=10):
    """Poisson-bootstrap replicas of simulation minus prediction (the sample's own fractions) per bin, (nRep, 8) each:
    every replica reweights the events once, so the fractions, the laboratory truth and the prediction of a replica
    come from the same reweighted events and their correlation is kept."""
    nRep = NREP if nRep is None else nRep
    had = d['kind'] == 0
    kp = had & (d['id'] > 0)
    gF = (np.arccos(topFrameCos(d)[kp]), rng.uniform(-np.pi, np.pi, kp.sum()))
    th, ph = anglesIn(d['f'], d)
    J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)
    parts = []
    for k in bins:
        sign = np.sign(d['id'][k])
        if not np.all(sign == sign[0]):
            raise ValueError('a bin of both charges')
        nJ = axisSpin(d, k).astype(np.complex64)
        parts.append((k, sign[0] > 0, nJ.reshape(-1, 9), (nJ @ nJ).reshape(-1, 9)))
    out = [[] for _ in bins]
    for start in range(0, nRep, chunk):
        P = rng.poisson(1.0, (min(chunk, nRep - start), len(d['w']))) * d['w']
        F = spin.extractReplicas(gF[0], gF[1], 1.0, P[:, kp])[:, :3]     # (r, 3): F+, F0, F- of the W+
        for i, (k, plus, A1, A2) in enumerate(parts):
            Wr = P[:, k]
            truth = spin.extractReplicas(th[k], ph[k], 1.0, Wr) @ J9.T
            sw = Wr.sum(axis=1)[:, None]
            a1, a2 = (Wr @ A1) / sw, (Wr @ A2) / sw
            Fp, Fm = (F[:, 0], F[:, 2]) if plus else (F[:, 2], F[:, 0])
            rho = (F[:, 1, None] * np.eye(3).reshape(1, 9) + ((Fp - Fm) / 2)[:, None] * a1 +
                   ((Fp + Fm) / 2 - F[:, 1])[:, None] * a2).reshape(-1, 3, 3)
            out[i].append(truth - rhoTheta(rho))
    return [np.concatenate(o) for o in out]


def neutrinoStudy(d, withTop, charge):
    lepW = (d['kind'] == 1) & (d['pt'] > 200) & (d['pt'] < 450) & (np.abs(d['eta']) < 2.4) & \
        (np.sign(d['id']) == charge)
    s = {k: (v[..., lepW] if np.ndim(v) else v) for k, v in d.items()}
    fIsNu = np.isin(np.abs(s['d1Id']), (12, 14, 16))
    nu = np.where(fIsNu, s['f'], s['fb'])
    lep = np.where(fIsNu, s['fb'], s['f'])
    pz1, pz2, cplx = neutrino.solutions(lep, nu[1], nu[2], MW)
    cands = {'small': neutrino.choose(lep, nu[1], nu[2], 'small', mW=MW)}
    if withTop:
        cands['top'] = neutrino.choose(lep, nu[1], nu[2], 'top', b=s['b'], mTop=MT, mW=MW)
    est = {'true': np.cos(anglesIn(s['f'], s)[0])}
    for name, pz in cands.items():
        nr = neutrino.p4(nu[1], nu[2], pz)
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
    rightSmall = np.mean(np.abs(cands['small'] - nu[3]) <= np.abs(np.where(cands['small'] == pz1, pz2, pz1) - nu[3]))
    return dict(n=int(lepW.sum()), complex=float(cplx.mean()), rightSmall=float(rightSmall),
                sigma={k: [float(x) for x in v] for k, v in res.items()})


def hadronicBins(d, rng):
    """Simulated top-frame fractions Fmc (W+) and, per charge and pT bin of the hadronic W, the laboratory truth and
    its predictions from the top-frame fractions (the bin's own, Fmc, NNLO, measured)."""
    had = d['kind'] == 0
    cT = topFrameCos(d)
    th, ph = anglesIn(d['f'], d)
    J9 = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)
    # simulated top-frame fractions, inclusive (W+; for an unpolarized top they do not depend on the W direction)
    kp = had & (d['id'] > 0)
    w = d['w']
    rp = spin.extract(np.arccos(cT[kp]), rng.uniform(-np.pi, np.pi, kp.sum()), 1.0, w[kp])[0]
    Fmc = (rp[0], rp[1], rp[2])
    out, masks = {}, []
    for charge, clab, ckey, _ in CHARGES:
        out[ckey] = []
        for lo, hi in zip(EDGES[:-1], EDGES[1:]):
            k = had & (d['pt'] >= lo) & (d['pt'] < hi) & (np.abs(d['eta']) < 2.4) & (np.sign(d['id']) == charge)
            masks.append((ckey, len(out[ckey]), k))
            rT, cT9 = spin.extract(th[k], ph[k], 1.0, w[k])
            # F0 in this bin, from the top-frame angle (the same for W+ and W-)
            F0bin = spin.extract(np.arccos(cT[k]), rng.uniform(-np.pi, np.pi, k.sum()), 1.0, w[k])
            # the simulation's F of this bin, from its W+ (the W- fractions follow by CP, as predictLab assumes)
            kb = had & (d['pt'] >= lo) & (d['pt'] < hi) & (np.abs(d['eta']) < 2.4) & (d['id'] > 0)
            rb = spin.extract(np.arccos(cT[kb]), rng.uniform(-np.pi, np.pi, kb.sum()), 1.0, w[kb])[0]
            out[ckey].append(dict(
                lo=lo, hi=hi, n=int(k.sum()), wSpread=float(np.std(w[k]) / np.mean(w[k])), truth=J9 @ rT, truthErr=np.sqrt(np.diag(J9 @ cT9 @ J9.T)),
                F0=F0bin[0][1], F0Err=np.sqrt(F0bin[1][1, 1]), predBin=predictLab(d, k, (rb[0], rb[1], rb[2])),
                predSim=predictLab(d, k, Fmc), predNNLO=predictLab(d, k, F_NNLO), predMeas=predictLab(d, k, F_MEAS)))
    # replicas from their own generator, so that the nominal numbers above do not depend on them
    reps = replicaDiffs(d, [m[2] for m in masks], np.random.default_rng(5))
    for (ckey, i, _), r in zip(masks, reps):
        out[ckey][i]['repDiff'] = r
    return Fmc, out


def compute():
    rng = np.random.default_rng(3)
    R = {'theta': list(polar.THETA), 'nu': {}, 'control': {}}
    d = truthWs(SAMPLES, 0)           # one kind of W at a time (memory)
    R['Fmc'], R['had'] = hadronicBins(d, rng)
    del d
    for tag, samples in CONTROLS.items():
        d = truthWs(samples, 0)
        Fmc, had = hadronicBins(d, rng)
        R['control'][tag] = {'Fmc': Fmc, 'had': had}
        del d
    d = truthWs(SAMPLES, 1)
    for charge, clab, ckey, _ in CHARGES:
        R['nu'][ckey] = neutrinoStudy(d, True, charge)
    R['meta'] = {'script': os.path.basename(__file__), 'quickStride': rec.quickStride(),
                 'samples': [ms.inputMeta('%s_lhe.npz' % s)
                             for s in SAMPLES + [x for v in CONTROLS.values() for x in v]]}
    print(anResults.writeResult('top', R))


def computePilot(d):
    R = {}
    inputs = []
    for name in PILOT_FILES:
        path = os.path.join(d, name)
        with open(path, 'rb') as f:
            raw = f.read()
        R[name[:-5]] = json.loads(raw)
        inputs.append({'path': path, 'size': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    R['meta'] = {'script': os.path.basename(__file__), 'inputs': inputs, 'producers': os.path.join(d, 'scripts')}
    print(anResults.writeResult('mg8pilot', R))


def pilotNumbers(S):
    """MG8: tier 1 (S, its labStats) against delta_EW, the pilot, and the projected control pooled with tier 1."""
    P = anResults.readResult('mg8pilot')
    t, ew, c = P['top_pilot'], P['ew_exact'], P['pilot_cost']
    d, dErr = ew['t1P0']['delta'], ew['delta_err_stat']
    o, e = S['offsetRep'], S['offsetRepErr']
    ctl = t['offsetRepErr'] * np.sqrt(c['events_out'] / PILOT_TARGET)     # Ws per passing event as in the pilot
    pooled = (ctl ** -2 + e ** -2) ** -0.5
    hours = PILOT_TARGET / 3600
    return {'topEWDelta': '%+.5f' % d, 'topEWDeltaErr': '%.5f' % dErr,
            'topEWEvents': '%d' % ew['events'], 'topEWShare': '%.2f' % (100 * ew['p_mean']),
            'topEWFzero': '%.3f' % ew['t1P0']['F_EW'][1], 'topEWFzeroErr': '%.3f' % ew['t1P0']['F_EW_err'][1],
            'topCtlVGVsEWPull': '%.1f' % ((o - d) / e),
            'topPilotPassing': '%d' % c['events_out'], 'topPilotWs': '%d' % t['nW'],
            'topPilotRhoZeroOffsetRep': '%+.4f' % t['offsetRep'],
            'topPilotRhoZeroOffsetRepErr': '%.4f' % t['offsetRepErr'],
            'topProjEventsM': '%.0f' % (PILOT_TARGET / 1e6),
            'topProjCtlErr': '%.5f' % ctl, 'topProjErr': '%.5f' % pooled,
            'topProjZeroPull': '%.1f' % (o / pooled), 'topProjEWPull': '%.1f' % ((o - d) / pooled),
            'topProjCPU': '%.0f' % (c['s_per_passing'] * hours),
            'topProjCPUMin': '%.0f' % (c['s_per_passing_chunk_min'] * hours),
            'topProjCPUMax': '%.0f' % (c['s_per_passing_chunk_max'] * hours),
            'topProjGB': '%.0f' % ((c['lhegz_B_per_passing'] + c['npz_B_per_passing']) * PILOT_TARGET / 1e9)}


def labStats(had, TH, key='predSim'):
    """Simulation minus the prediction `key` over the bins of `had` (rho_00, Re D, Delta): pulls (truth errors) and
    the error-weighted mean rho_00 offset."""
    SHOWN = [TH.index(p) for p in ('rho_00', 'Re_D', 'Delta')]
    pulls, off = [], []
    for charge, clab, ckey, _ in CHARGES:
        for b in had[ckey]:
            truth, tErr, pr = np.array(b['truth']), np.array(b['truthErr']), np.array(b[key])
            pulls += [(truth[i] - pr[i]) / tErr[i] for i in SHOWN]
            off.append((truth[0] - pr[0], tErr[0]))
    pm = np.array(pulls)
    o, e = np.array(off).T
    wt = 1 / e ** 2                   # error-weighted: the low-pT bins dominate, as they do the measurement
    S = {'chi2': float(np.sum(pm ** 2)), 'ndf': len(pm), 'pullMean': pm.mean(), 'pullWidth': pm.std(ddof=1),
         'maxPull': np.abs(pm).max(), 'offset': np.sum(wt * o) / wt.sum(), 'offsetErr': 1 / np.sqrt(wt.sum()),
         'nPositive': int(np.sum(o > 0)), 'nBins': len(off)}
    bins = [b for c in had.values() for b in c]
    if key == 'predSim' and all('repDiff' in b for b in bins):
        # the same-event replicas: covariance of simulation minus prediction over all bins (the fractions are shared)
        delta = np.concatenate([np.array(b['truth'])[SHOWN] - np.array(b['predSim'])[SHOWN] for b in bins])
        R = np.concatenate([np.array(b['repDiff'])[:, SHOWN] for b in bins], axis=1)
        nR, p = R.shape
        mp = (R.mean(axis=0) - delta) / (R.std(axis=0, ddof=1) / np.sqrt(nR))
        if np.sqrt(np.mean(mp ** 2)) > 1.5:     # the replicas must average to the nominal difference
            raise ValueError('replica means differ from simulation minus prediction (rms pull %.1f)'
                             % np.sqrt(np.mean(mp ** 2)))
        C = np.cov(R, rowvar=False)
        S['chi2Rep'] = float(delta @ np.linalg.solve(C, delta)) * (nR - p - 2) / (nR - 1)    # Hartlap correction
        S['nRep'] = nR
        o0 = delta[0::len(SHOWN)]
        r0 = R[:, 0::len(SHOWN)]
        wr = 1 / r0.var(axis=0, ddof=1)
        S['offsetRep'] = float(np.sum(wr * o0) / wr.sum())
        S['offsetRepErr'] = float(np.std(r0 @ wr / wr.sum(), ddof=1))
        S['errRatio'] = (np.sqrt(r0.var(axis=0, ddof=1)) / np.array([b['truthErr'][0] for b in bins]))
    return S


def report():
    R = anResults.readResult('top')
    TH = R['theta']
    SHOWN = [TH.index(p) for p in ('rho_00', 'Re_D', 'Delta')]
    iD = TH.index('Delta')
    numbers = {'topFzeroMC': '%.3f' % R['Fmc'][1]}
    trows = []
    maxPull = maxPullBin = 0.0
    pullsBin = []                     # simulation minus prediction (the bin's own F): pulls
    for charge, clab, ckey, _ in CHARGES:
        for b in R['had'][ckey]:
            truth, tErr = np.array(b['truth']), np.array(b['truthErr'])
            prBin, prSim = np.array(b['predBin']), np.array(b['predSim'])
            cells = ['$%+.3f$' % truth[i] for i in SHOWN] + ['$%.3f \\pm %.3f$' % (b['F0'], b['F0Err'])]
            for i in SHOWN:
                maxPullBin = max(maxPullBin, abs(prBin[i] - truth[i]) / tErr[i])
                pullsBin.append((truth[i] - prBin[i]) / tErr[i])
                maxPull = max(maxPull, abs(prSim[i] - truth[i]) / tErr[i])
            for key in ('predSim', 'predNNLO', 'predMeas'):
                cells += ['$%+.3f$' % b[key][i] for i in SHOWN]
            trows.append('%s & %d--%d & %d & %s \\\\' % (clab, b['lo'], b['hi'], b['n'], ' & '.join(cells)))
            if b['lo'] == 200:
                numbers['topTruthRhoZero' + ckey] = '%.3f' % truth[0]
                numbers['topTruthRhoZeroErr' + ckey] = '%.3f' % tErr[0]
                numbers['topTruthDelta' + ckey] = '%+.3f' % truth[iD]
                numbers['topPredMeasRhoZero' + ckey] = '%.3f' % b['predMeas'][0]
                numbers['topPredMeasDelta' + ckey] = '%+.3f' % b['predMeas'][iD]
                numbers['topPredNNLORhoZero' + ckey] = '%.3f' % b['predNNLO'][0]
                numbers['topPredSimDelta' + ckey] = '%+.4f' % b['predSim'][iD]
                numbers['topPredMeasFineDelta' + ckey] = '%+.4f' % b['predMeas'][iD]
        trows.append('\\addlinespace')
    numbers['topMaxPull'] = '%.1f' % maxPull
    numbers['topMaxPullBinF'] = '%.1f' % maxPullBin
    numbers['topChiTwoBinF'] = '%.0f' % np.sum(np.array(pullsBin) ** 2)
    for tag, had, Fmc in [('', R['had'], R['Fmc'])] + [('Ctl' + t, c['had'], c['Fmc'])
                                                        for t, c in R.get('control', {}).items()]:
        S = labStats(had, TH)
        numbers['top%sChiTwo' % tag], numbers['top%sNdf' % tag] = '%.0f' % S['chi2'], '%d' % S['ndf']
        numbers['top%sPullMean' % tag], numbers['top%sPullWidth' % tag] = '%+.2f' % S['pullMean'], '%.2f' % S['pullWidth']
        numbers['top%sRhoZeroOffset' % tag] = '%+.4f' % S['offset']
        numbers['top%sRhoZeroOffsetErr' % tag] = '%.4f' % S['offsetErr']
        numbers['top%sRhoZeroOffsetPositive' % tag] = '%d' % S['nPositive']
        numbers['top%sRhoZeroOffsetN' % tag] = '%d' % S['nBins']
        if 'chi2Rep' in S:
            numbers['top%sChiTwoRep' % tag] = '%.0f' % S['chi2Rep']
            numbers['top%sChiTwoRepP' % tag] = '%.2g' % stats.chi2.sf(S['chi2Rep'], S['ndf'])
            numbers['top%sRhoZeroOffsetRep' % tag] = '%+.4f' % S['offsetRep']
            numbers['top%sRhoZeroOffsetRepErr' % tag] = '%.4f' % S['offsetRepErr']
            numbers['top%sRhoZeroOffsetRepPull' % tag] = '%.1f' % abs(S['offsetRep'] / S['offsetRepErr'])
            numbers['top%sRepErrRatioMin' % tag] = '%.2f' % S['errRatio'].min()
            numbers['top%sRepErrRatioMax' % tag] = '%.2f' % S['errRatio'].max()
            numbers['topNRep'] = '%d' % S['nRep']
        if tag:
            numbers['top%sFzero' % tag] = '%.4f' % Fmc[1]
            numbers['top%sChiTwoP' % tag] = '%.2f' % stats.chi2.sf(S['chi2'], S['ndf'])
            numbers['top%sMaxPull' % tag] = '%.1f' % S['maxPull']
            numbers['top%sEvents' % tag] = '%d' % sum(b['n'] for c in had.values() for b in c)
            # planted defect: the NNLO fractions instead of the sample's own must fail
            P = labStats(had, TH, 'predNNLO')
            numbers['top%sChiTwoNNLO' % tag] = '%.0f' % P['chi2']
            if tag == 'CtlVG':
                numbers.update(pilotNumbers(S))
    with open(os.path.join(anPaths.GENERATED, 'top_table.tex'), 'w') as f:
        f.write('%% Generated by make_top.py; do not edit.\n\\begin{tabular}{llr' + 'c' * 13 + '}\n\\toprule\n')
        f.write(' & & & \\multicolumn{4}{c}{simulation} & \\multicolumn{3}{c}{pred., $F$ of simulation} & '
                '\\multicolumn{3}{c}{pred., NNLO $F$} & \\multicolumn{3}{c}{pred., measured $F$} \\\\\n')
        f.write('$W$ & $\\pt^W$ [GeV] & Events & ' + ' & '.join(['$\\rhoz$', '$\\Re D$', '$\\Delta$']) + ' & $F_0$ & ' +
                ' & '.join(['$\\rhoz$', '$\\Re D$', '$\\Delta$'] * 3) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(trows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')

    nrows, worst = [], []
    for charge, clab, ckey, _ in CHARGES:
        x = R['nu'][ckey]
        res = {k: np.array(v) for k, v in x['sigma'].items()}
        base = res['true']
        cells = ['%.2f & %.2f' % (res[n][0] / base[0], res[n][1] / base[1]) if n in res else '-- & --'
                 for n in ('small', 'top', 'LP')]
        nrows.append('%s & %d & %.0f\\%% & %.0f\\%% & %s \\\\' % ('leptonic ' + clab, x['n'], 100 * x['complex'],
                                                                   100 * x['rightSmall'], ' & '.join(cells)))
        worst.append(max(res[n][i] / base[i] for n in ('small', 'top') for i in (0, 1)))
        numbers['nuComplex' + ckey] = '%.0f' % (100 * x['complex'])
        numbers['nuSmallRight' + ckey] = '%.0f' % (100 * x['rightSmall'])
    numbers['nuMaxLoss'] = '%.0f' % (100 * (max(worst) - 1))
    with open(os.path.join(anPaths.GENERATED, 'nu_table.tex'), 'w') as f:
        f.write('%% Generated by make_top.py; do not edit.\n\\begin{tabular}{lrcc' + 'cc' * 3 + '}\n\\toprule\n')
        f.write(' & & & & \\multicolumn{2}{c}{smaller $|p_z|$} & \\multicolumn{2}{c}{$m_t$ constraint} & '
                '\\multicolumn{2}{c}{$L_P$} \\\\\n$W$ & Events & complex & smaller right & ' +
                ' & '.join(['$\\rhoz$', '$\\Delta$'] * 3) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(nrows) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_top.tex', numbers, __file__)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--compute', action='store_true')
    ap.add_argument('--pilot', metavar='DIR')
    a = ap.parse_args()
    computePilot(a.pilot) if a.pilot else compute() if a.compute else report()


if __name__ == '__main__':
    main()
