"""Density matrices of the two W bosons of tt l+jets in several frames, at the hard process (truth): which frame makes
the interference (off-diagonal) terms and the W-W spin correlations largest.

Frames (z = the W direction in the rest frame of the boost origin; x = the component of the reference vector
perpendicular to z; the W rest frame is reached by a pure boost from that frame, bvana.spin.helicityAnglesP4):
  lab/beam    laboratory, x toward the beam on the W side (the nominal frame of the note);
  lab/b       laboratory, x toward the b quark of the same top;
  tt/beam     tt rest frame (MadGraph's frame F), x toward the beam;
  tt/b        tt rest frame, x toward the b quark of the same top;
  top/beam    rest frame of the W's top, x toward the beam;
  top/tbar    rest frame of the W's top, x toward the other top.
Per frame and W charge configuration: the eight parameters of the hadronic and of the leptonic W (means of the dual
functions, bvana.joint), the interference norm sqrt(sum over off-diagonal |rho_ij|^2), the purity tr rho^2, the norm of
the connected correlations sqrt(sum_ab (Theta_ab - Theta_a0 Theta_0b)^2) of the joint matrix, and the smallest eigenvalue
of its partial transpose (negative: entangled, Peres criterion), with bootstrap uncertainties (NBOOT Poisson replicas).
Phase space: hadronic W pT 200-450 GeV, |eta| < 2.4 (hard process), no other selection.

Environment: mambaforge dev or coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this
directory>). Usage: python3 make_frames_rho.py [samples...] (default: the 4M-event set TTsemi_tmpl0-9_r4).
Inputs: vpolcommon.RECORDS/<sample>_lhe.npz. Outputs: frames_rho_table.tex, frames_rho_ctrl.tex (the null test: the leptonic W of another event), numbers_framesrho.tex.
"""
import sys

import numpy as np

import anNumbers
import lheTruth as L
import ttcommon as tc
import vpolcommon as vc
from bvana import joint, spin

FRAMES = ['lab/beam', 'lab/b', 'tt/beam', 'tt/b', 'top/beam', 'top/tbar']
TAGS = dict(zip(FRAMES, ['LabBeam', 'LabB', 'TtBeam', 'TtB', 'TopBeam', 'TopTbar']))
NBOOT = 20
NAMES = ['RhoZero', 'RePM', 'ImPM', 'ReD', 'ImD', 'Delta', 'ReS', 'ImS']


def load(samples):
    parts = [tc.loadLHE(s) for s in samples]
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def angles(W, f, top, otherTop, frame):
    """Decay angles (theta, phi) of f in the W helicity frame of `frame`."""
    origin, ref = frame.split('/')
    boost = {'lab': None, 'tt': top + otherTop, 'top': top}[origin]
    th, ph = spin.helicityAnglesP4(W, f, boost)
    if ref == 'beam':
        return th, ph
    vec = {'b': top - W, 'tbar': otherTop}[ref]
    _, phRef = spin.helicityAnglesP4(W, vec, boost)
    return th, ph - phRef


def summary(f1, f2, w):
    """Single-W parameters, interference norms, purities, connected-correlation norm, min eigenvalue of rho12^T2."""
    x = (f1[:, None] * f2[None, :]).reshape(81, -1)
    Th = (x @ w / w.sum()).reshape(9, 9)
    out = {'had': Th[1:, 0], 'lep': Th[0, 1:]}
    for k, xi in (('had', Th[:, 0]), ('lep', Th[0, :])):
        r = _rho(xi[1:])
        off = r - np.diag(np.diag(r))
        out[k + 'Int'] = np.sqrt(np.sum(np.abs(off) ** 2))
        out[k + 'Pur'] = np.real(np.trace(r @ r))
    conn = Th[1:, 1:] - np.outer(Th[1:, 0], Th[0, 1:])
    out['conn'] = np.sqrt(np.sum(conn ** 2))
    R = joint.rho12(Th)
    pt = R.reshape(3, 3, 3, 3).transpose(0, 3, 2, 1).reshape(9, 9)
    out['ptMin'] = np.linalg.eigvalsh((pt + pt.conj().T) / 2)[0]
    return out


def _rho(xi):
    from bvana import polar
    return spin.rhoMatrix(polar.thetaToParams(xi))


def main():
    samples = sys.argv[1:] or ['TTsemi_tmpl%d_r4' % k for k in range(10)]
    d = load(samples)
    P = lambda k: L.p4(d, k)
    Wh, Wl, th, tl, fh, fl = P('Wh'), P('Wl'), P('th'), P('tl'), P('Wh_f'), P('Wl_f')
    pt = np.hypot(Wh[1], Wh[2])
    eta = np.arcsinh(Wh[3] / pt)
    k = (pt >= 200) & (pt < 450) & (np.abs(eta) < 2.4)
    rng = np.random.default_rng(3)
    numbers, rows, ctrl = {}, [], []
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        kc = k & (np.sign(d['Wh_id']) == sgn)
        sub = lambda a: a[:, kc]
        boots = [rng.poisson(1.0, kc.sum()).astype(float) for _ in range(NBOOT)]
        for fr in FRAMES:
            a1 = angles(sub(Wh), sub(fh), sub(th), sub(tl), fr)
            a2 = angles(sub(Wl), sub(fl), sub(tl), sub(th), fr)
            f1, f2 = joint.dualFunctions(*a1, 1.0), joint.dualFunctions(*a2, 1.0)
            s0 = summary(f1, f2, np.ones(kc.sum()))
            bs = [summary(f1, f2, b) for b in boots]
            err = lambda key: np.std([b[key] for b in bs], axis=0, ddof=1)
            tag = TAGS[fr] + ch
            for key in ('hadInt', 'lepInt', 'hadPur', 'conn', 'ptMin'):
                numbers['fr%s%s' % (key[0].upper() + key[1:], tag)] = '%.3f' % s0[key]
                numbers['fr%sErr%s' % (key[0].upper() + key[1:], tag)] = '%.3f' % err(key)
            eh = err('had')
            for i in (0, 1, 3, 6):
                numbers['fr%s%s' % (NAMES[i], tag)] = '%.3f' % s0['had'][i]
            cells = ['%.3f' % s0['had'][i] for i in (0, 1, 3, 5, 6)]
            rows.append('%s & %s & %s & %.3f $\\pm$ %.3f & %.3f $\\pm$ %.3f & %.3f $\\pm$ %.3f & %.4f $\\pm$ %.4f \\\\' % (
                '$W^%s_{\\mathrm{had}}$' % '+-'[sgn < 0] if fr == FRAMES[0] else '', fr, ' & '.join(cells),
                s0['hadInt'], err('hadInt'), s0['lepInt'], err('lepInt'), s0['conn'], err('conn'), s0['ptMin'],
                err('ptMin')))
            numbers['frErrParam%s' % tag] = '%.3f' % eh.max()
            # null test: the leptonic W of another event (a separable joint state with the same statistics); the
            # smallest eigenvalue of a noisy partial transpose is biased low
            perm = rng.permutation(kc.sum())
            c0 = summary(f1, f2[:, perm], np.ones(kc.sum()))
            cb = [summary(f1, f2[:, perm], b)['ptMin'] for b in boots]
            numbers['frPtMinCtrl%s' % tag] = '%.4f' % c0['ptMin']
            numbers['frPtMinCtrlErr%s' % tag] = '%.4f' % np.std(cb, ddof=1)
            numbers['frConnCtrl%s' % tag] = '%.3f' % c0['conn']
            ctrl.append('%s & %s & %.3f & %.4f $\\pm$ %.4f \\\\' % (
                '$W^%s_{\\mathrm{had}}$' % '+-'[sgn < 0] if fr == FRAMES[0] else '', fr, c0['conn'], c0['ptMin'],
                np.std(cb, ddof=1)))
        rows.append('\\addlinespace')
    numbers['frNEvents'] = '%d' % k.sum()
    with open('frames_rho_table.tex', 'w') as f:
        f.write('%% Generated by make_frames_rho.py; do not edit.\n\\begin{tabular}{llccccccccc}\n\\toprule\n')
        f.write('$W$ & frame & $\\rhoz$ & $\\Re\\rho_{+-}$ & $\\Re D$ & $\\Delta$ & $\\Re S$ & interference (had) & '
                'interference (lep) & connected & $\\lambda_{\\min}(\\rho_{12}^{T_2})$ \\\\\n\\midrule\n')
        f.write('\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
    with open('frames_rho_ctrl.tex', 'w') as f:
        f.write('%% Generated by make_frames_rho.py; do not edit.\n\\begin{tabular}{llcc}\n\\toprule\n')
        f.write('$W$ & frame & connected & $\\lambda_{\\min}(\\rho_{12}^{T_2})$ \\\\\n\\midrule\n')
        f.write('\n'.join(ctrl) + '\n\\bottomrule\n\\end{tabular}\n')
    anNumbers.writeNumbers('numbers_framesrho.tex', numbers, __file__)


if __name__ == '__main__':
    main()
