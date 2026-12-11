"""Joint helicity fractions of the diboson channels at generator level: f00, f0T, fT0, fTT of (leptonic, hadronic)
boson, from the products of per-decay helicity projectors (bvana.spin.helicityWeights; the hadronic projector of the
longitudinal state depends only on cos^2 theta, so it is flavour blind).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis). Inputs: vpolcommon.RECORDS/<sample>_jets.npz of the Z(ll)+V
and W(lnu)+V channels (true decay angles of both bosons; the leptonic W uses the true neutrino).
For boson jets with the channel selection and 200 < pT_V < 450 GeV: the true joint fractions and the ideal statistical
precision at vpolcommon.LUMI (true angles of both decays); the E1C precision is estimated by scaling the ideal one by
the ratio sigma(rho_00) E1C / ideal of the hadronic boson in the same jets (an estimate, not a fit).
Also all products of the leptonic boson's l = 1, 2 harmonics (8) with the hadronic boson's flavour-blind l = 2
harmonics (5): connected correlation <Y_lep Y_had> - <Y_lep><Y_had>, in units of its ideal statistical precision at
vpolcommon.LUMI, and with the hadronic harmonic replaced by its E1C estimator divided by the slope of the estimator on
the harmonic (an estimate that ignores the off-diagonal response).
Outputs: joint_table.tex, numbers_joint.tex, <figures>/joint_corr.pdf/png.
"""
import os

import matplotlib.pyplot as plt
import numpy as np

import anNumbers
import anPaths
import cmsplot
import make_extraction as mx
import vpolcommon as vc
from bvana import polar, spin

PT = (200, 450)
LEP = [r'$c$', r'$s\cos\phi$', r'$s\sin\phi$', r'$P_2$', r'$sc\cos\phi$', r'$sc\sin\phi$', r'$s^2\cos2\phi$',
       r'$s^2\sin2\phi$']
HAD = [(r'$P_2$', 'P2'), (r'$sc\cos\phi$', 'sDcos'), (r'$sc\sin\phi$', 'sDsin'), (r'$s^2\cos2\phi$', 'cos2phi'),
       (r'$s^2\sin2\phi$', 'sin2phi')]


def harmonics(th, ph, lep):
    """Real harmonics with l = 1, 2 (leptonic: all 8; hadronic: the 5 even ones)."""
    c, s = np.cos(th), np.sin(th)
    even = [(3 * c * c - 1) / 2, s * c * np.cos(ph), s * c * np.sin(ph), s * s * np.cos(2 * ph), s * s * np.sin(2 * ph)]
    return np.array(([c, s * np.cos(ph), s * np.sin(ph)] if lep else []) + even)


def main():
    rows, numbers, sigs = [], {}, {}
    for ch in ('ZllV', 'WlnV'):
        if ch not in vc.available():
            continue
        d = vc.loadChannel(ch, 'jets')
        t = vc.loadChannel(ch, 'truth')
        sel = vc.channelSelection(ch, d) & vc.bosonJets(ch, d) & (d['V_pt'] >= PT[0]) & (d['V_pt'] < PT[1]) & \
            (d['rec_d1Id'] != 0)
        w = d['w'][sel]
        thL, phL = spin.helicityAngles((d['rec_pt'][sel], d['rec_eta'][sel], d['rec_phi'][sel], d['rec_mass'][sel]),
                                     (d['rec_d1Pt'][sel], d['rec_d1Eta'][sel], d['rec_d1Phi'][sel],
                                      d['rec_d1Mass'][sel]))
        aL = np.array([spin.asymmetryParameter(abs(int(q)), int(b), 0.22263)
                       for q, b in zip(d['rec_d1Id'][sel], d['rec_id'][sel])])
        fL = spin.helicityWeights(thL, aL)                       # (+, 0, -) of the leptonic boson
        f0H = spin.helicityWeights(d['thetaStar'][sel], np.ones(sel.sum()))[1]
        lep = np.array([fL[1], fL[0] + fL[2]])                   # (0, T)
        had = np.array([f0H, 1 - f0H])
        x = (lep[:, None] * had[None, :]).reshape(4, -1)          # 00, 0T, T0, TT
        m = np.average(x, axis=1, weights=w)
        sIdeal = np.sqrt(np.average((x - m[:, None]) ** 2, axis=1, weights=w) / w.sum())   # per-jet variance / yield
        # hadronic E1C / ideal efficiency on rho_00 in the same jets
        rA, rB = (vc.productionRho(ch, t, *PT, parity)[0] for parity in (0, 1))
        _, Ve, _, _ = mx.fit(d, d['w'], sel, 'even', polar.EVEN, rA, rB)
        _, Vi, _, _ = mx.fit(d, d['w'], sel, 'idealEven', polar.EVEN, rA, rB)
        ratio = np.sqrt(Ve[0, 0] / Vi[0, 0])
        cells = ' & '.join('$%.3f$ & %.3f & %.3f' % (m[i], sIdeal[i], sIdeal[i] * ratio) for i in range(4))
        rows.append('%s & %.0f & %s \\\\' % (vc.CHANNELS[ch][0], w.sum(), cells))
        # connected correlations of the leptonic and hadronic harmonics
        YL = harmonics(thL, phL, True)
        YH = harmonics(d['thetaStar'][sel], d['phiStar'][sel], False)
        GH = []
        for i, (_, est) in enumerate(HAD):
            gE = d['jet_all_' + est][sel]
            slope = np.cov(gE, YH[i], aweights=w)[0, 1] / np.cov(YH[i], aweights=w)
            GH.append(np.nan_to_num(gE) / slope)
        GH = np.array(GH)
        sig = np.zeros((2, 8, 5))
        for i in range(8):
            for j in range(5):
                for mi, H in enumerate((YH, GH)):
                    x = (YL[i] - np.average(YL[i], weights=w)) * (H[j] - np.average(H[j], weights=w))
                    sig[mi, i, j] = np.average(x, weights=w) / np.sqrt(np.cov(x, aweights=w) / w.sum())
        sigs[ch] = sig
        numbers['jointNSigE' + ch] = '%d' % np.sum(np.abs(sig[1]) > 5)
        numbers['jointFzz' + ch] = '%.3f' % m[0]
        numbers['jointSigFzz' + ch] = '%.3f' % (sIdeal[0] * ratio)
    with open('joint_table.tex', 'w') as f:
        f.write('%% Generated by make_joint.py; do not edit.\n\\begin{tabular}{lr' + 'ccc' * 4 + '}\n\\toprule\n')
        f.write('Channel & Jets & ' + ' & '.join('\\multicolumn{3}{c}{$f_{%s}$}' % k for k in ('00', '0T', 'T0', 'TT')) +
                ' \\\\\n & & ' + ' & '.join(['truth', '$\\sigma$ ideal', '$\\sigma$ E1C'] * 4) + ' \\\\\n\\midrule\n')
        f.write('\n'.join(rows) + '\n\\bottomrule\n\\end{tabular}\n')
    cmsplot.style()
    fig, axs = plt.subplots(1, len(sigs), figsize=(10 * len(sigs), 9))
    for ax, (ch, sig) in zip(np.atleast_1d(axs), sigs.items()):
        lim = 20
        im = ax.imshow(np.clip(sig[1], -lim, lim), cmap='RdBu_r', vmin=-lim, vmax=lim, aspect='auto')
        for i in range(8):
            for j in range(5):
                ax.text(j, i, '%.0f' % sig[1, i, j], ha='center', va='center', fontsize=12)
        ax.set_xticks(range(5), [h for h, _ in HAD], rotation=30, fontsize=14)
        ax.set_yticks(range(8), LEP, fontsize=14)
        ax.set_xlabel('hadronic boson (E1C estimate), ' + vc.CHANNELS[ch][1], fontsize=20)
        ax.set_ylabel('leptonic boson')
        cb = fig.colorbar(im, ax=ax)
        cb.set_label(r'correlation / $\sigma$ (clipped at $\pm%d$)' % lim, fontsize=16)
    fig.subplots_adjust(top=0.86, wspace=0.35)
    cmsplot.figureLabel(fig, list(np.atleast_1d(axs)), lumi=int(vc.LUMI))
    os.makedirs(anPaths.FIGURES, exist_ok=True)
    cmsplot.save(fig, os.path.join(anPaths.FIGURES, 'joint_corr'))
    anNumbers.writeNumbers('numbers_joint.tex', numbers, __file__)


if __name__ == '__main__':
    main()
