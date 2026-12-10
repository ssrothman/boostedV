"""Premise of the calibration with the leptonic W (Section "Measurement plan"): the W of the top (or antitop) has the same
density matrix whether it decays hadronically or leptonically, in the same W kinematic window.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Inputs:
records.RECORDS/TTsemi_ext1_lhe.npz (hard-process truth; TTsemi_ext1 is generated with a requirement on both tops'
pT, symmetric between the two W, not on one W). Per W charge, the lab-frame density matrix (bvana.spin.extract) of the
hadronic W and of the leptonic W of the same charge, both with 200 <= pT < 450 GeV and |eta| < 2.4, from different
events of the same sample.
The same with the selection of the other W (twoSided).
The same with a symmetric requirement on the other W (symmetric).
Outputs: calib_table.tex, calib_table_sel.tex, calib_table_sym.tex, numbers_calib.tex.
"""
import numpy as np

import anNumbers
import lheTruth as L
import records as rec
from bvana import closure, kinematics, polar, spin

SAMPLE = 'TTsemi_ext1'


def main():
    t = rec.loadLHE(SAMPLE)
    J = np.stack([polar.paramsToTheta(np.eye(9)[a]) for a in range(9)], axis=1)
    rows, pulls = [], []
    for sgn, lab in ((1, '$W^+$'), (-1, '$W^-$')):
        res = {}
        for W in ('Wh', 'Wl'):
            P = L.p4(t, W)
            pt, eta, _ = kin(P)
            k = (np.sign(t[W + '_id']) == sgn) & (pt >= rec.PT_RANGE[0]) & (pt < rec.PT_RANGE[1]) & (np.abs(eta) < 2.4)
            th, ph = spin.helicityAnglesP4(P[:, k], L.p4(t, W + '_f')[:, k])
            r, c = spin.extract(th, ph, 1.0)
            res[W] = (J @ r, np.sqrt(np.diag(J @ c @ J.T)))
        p = (res['Wh'][0] - res['Wl'][0]) / np.hypot(res['Wh'][1], res['Wl'][1])
        pulls.append(p)
        for W, name in (('Wh', 'hadronic'), ('Wl', 'leptonic')):
            rows.append('%s & %s & %s \\\\' % (lab if W == 'Wh' else '', name, ' & '.join(
                '$%+.3f \\pm %.3f$' % (v, e) for v, e in zip(*res[W]))))
        rows.append(' & pull & %s \\\\' % ' & '.join('$%+.1f$' % x for x in p))
        rows.append('\\addlinespace')
    pulls = np.concatenate(pulls)
    ps = closure.pullSummary(pulls, 0.0, 1.0)
    sel = twoSided(t, J)
    sel.update(symmetric(t, J))
    anNumbers.writeTable('calib_table.tex', 'll' + 'c' * 8, '$W$ & decay & %s \\\\' % ' & '.join(rec.THETA_TEX), rows[:-1],
                         __file__)
    anNumbers.writeNumbers('numbers_calib.tex', {
        'calibMaxPull': '%.1f' % ps['maxAbs'],
        'calibNWithinTwo': '%d' % np.sum(np.abs(pulls) < 2),
        'calibChiTwo': '%.0f' % ps['chi2'], 'calibN': '%d' % len(t['weight']), **sel}, __file__)


def kin(P):
    return kinematics.ptEtaPhiM(P)[:3]


def dR(A, B):
    _, ea, pa = kin(A)
    _, eb, pb = kin(B)
    return kinematics.deltaR(ea, pa, eb, pb)


def twoSided(t, J):
    """The equality with the selection of the other W applied, at hard-process level: the hadronic W of charge s in
    events whose charged lepton has pT > MU_PT, |eta| < 2.4 (the muon thresholds for every flavour); the leptonic W of
    charge s in events whose hadronic W (charge -s) has pT > 200 GeV, |eta| < 2.4, both quarks within Delta R 0.8 of it
    and its b quark outside (a proxy of the jet selection without the shower). Both in the same W window as main();
    the requirements on the measured W's own decay are not applied (the response handles them). Writes
    calib_table_sel.tex, returns the macros."""
    Wl, fl, Wh, fh = L.p4(t, 'Wl'), L.p4(t, 'Wl_f'), L.p4(t, 'Wh'), L.p4(t, 'Wh_f')
    lep = np.where(t['Wl_id'] > 0, Wl - fl, fl)
    lpt, leta, _ = kin(lep)
    lepOk = (lpt > rec.MU_PT) & (np.abs(leta) < 2.4)
    hpt, heta, _ = kin(Wh)
    bh = L.p4(t, 'th') - Wh
    hadOk = (hpt > 200) & (np.abs(heta) < 2.4) & (dR(fh, Wh) < 0.8) & (dR(Wh - fh, Wh) < 0.8) & (dR(bh, Wh) > 0.8)
    rows, pulls, out = [], [], {}
    for sgn, lab, ch in ((1, '$W^+$', 'plus'), (-1, '$W^-$', 'minus')):
        res = {}
        for W, other, name in (('Wh', lepOk, 'hadronic, lepton requirements'),
                               ('Wl', hadOk, 'leptonic, jet requirements')):
            P = L.p4(t, W)
            pt, eta, _ = kin(P)
            win = (np.sign(t[W + '_id']) == sgn) & (pt >= rec.PT_RANGE[0]) & (pt < rec.PT_RANGE[1]) & (np.abs(eta) < 2.4)
            th, ph = spin.helicityAnglesP4(P[:, win & other], L.p4(t, W + '_f')[:, win & other])
            r, c = spin.extract(th, ph, 1.0)
            thA, phA = spin.helicityAnglesP4(P[:, win], L.p4(t, W + '_f')[:, win])
            res[W] = (J @ r, np.sqrt(np.diag(J @ c @ J.T)), (J @ r)[0] - (J @ spin.extract(thA, phA, 1.0)[0])[0],
                      int((win & other).sum()))
            rows.append('%s & %s & %s \\\\' % (lab if W == 'Wh' else '', name, ' & '.join(
                '$%+.3f \\pm %.3f$' % (v, e) for v, e in zip(res[W][0], res[W][1]))))
        p = (res['Wh'][0] - res['Wl'][0]) / np.hypot(res['Wh'][1], res['Wl'][1])
        pulls.append(p)
        rows.append(' & pull & %s \\\\' % ' & '.join('$%+.1f$' % x for x in p))
        rows.append('\\addlinespace')
        out['calibSelShiftHad' + ch] = '%+.4f' % res['Wh'][2]
        out['calibSelShiftLep' + ch] = '%+.4f' % res['Wl'][2]
        out['calibSelNHad' + ch] = '%d' % res['Wh'][3]
        out['calibSelNLep' + ch] = '%d' % res['Wl'][3]
    ps = closure.pullSummary(np.concatenate(pulls), 0.0, 1.0)
    anNumbers.writeTable('calib_table_sel.tex', 'll' + 'c' * 8,
                         '$W$ & decay, other side & %s \\\\' % ' & '.join(rec.THETA_TEX), rows[:-1], __file__)
    out.update({'calibSelChiTwo': '%.0f' % ps['chi2'], 'calibSelMaxPull': '%.1f' % ps['maxAbs']})
    return out


def symmetric(t, J):
    """The equality with a symmetric requirement on the other W: the same function of its decay products whatever its
    decay mode (both products within Delta R 0.8 of it with pT > MU_PT, the neutrino counting as a product, and its b
    quark outside 0.8), so that its acceptance as a function of the other W's density matrix is the same for a hadronic
    and a leptonic decay (both decay fermions left-handed, the same angular distribution). Both measured W in the window of
    main(). Writes calib_table_sym.tex, returns the macros (pulls, and the fraction of events kept relative to the
    two-sided selection of twoSided)."""
    def ok(W, top):
        P, f = L.p4(t, W), L.p4(t, W + '_f')
        fb = P - f
        b = L.p4(t, top) - P
        pf, _, _ = kin(f)
        pb, _, _ = kin(fb)
        return (dR(f, P) < 0.8) & (dR(fb, P) < 0.8) & (pf > rec.MU_PT) & (pb > rec.MU_PT) & (dR(b, P) > 0.8)
    other = {'Wh': ok('Wl', 'tl'), 'Wl': ok('Wh', 'th')}
    Wl, fl, Wh = L.p4(t, 'Wl'), L.p4(t, 'Wl_f'), L.p4(t, 'Wh')
    lep = np.where(t['Wl_id'] > 0, Wl - fl, fl)
    lpt, leta, _ = kin(lep)
    hpt, heta, _ = kin(Wh)
    fh = L.p4(t, 'Wh_f')
    bh = L.p4(t, 'th') - Wh
    asym = {'Wh': (lpt > rec.MU_PT) & (np.abs(leta) < 2.4),
            'Wl': (hpt > 200) & (np.abs(heta) < 2.4) & (dR(fh, Wh) < 0.8) & (dR(Wh - fh, Wh) < 0.8) & (dR(bh, Wh) > 0.8)}
    rows, pulls, out = [], [], {}
    for sgn, lab, ch in ((1, '$W^+$', 'plus'), (-1, '$W^-$', 'minus')):
        res = {}
        for W, name in (('Wh', 'hadronic'), ('Wl', 'leptonic')):
            P = L.p4(t, W)
            pt, eta, _ = kin(P)
            win = (np.sign(t[W + '_id']) == sgn) & (pt >= rec.PT_RANGE[0]) & (pt < rec.PT_RANGE[1]) & (np.abs(eta) < 2.4)
            th, ph = spin.helicityAnglesP4(P[:, win & other[W]], L.p4(t, W + '_f')[:, win & other[W]])
            r, c = spin.extract(th, ph, 1.0)
            res[W] = (J @ r, np.sqrt(np.diag(J @ c @ J.T)), (win & other[W]).sum() / max((win & asym[W]).sum(), 1))
            rows.append('%s & %s, symmetric requirement on the other $W$ & %s \\\\' % (
                lab if W == 'Wh' else '', name, ' & '.join('$%+.3f \\pm %.3f$' % (v, e) for v, e in
                                                           zip(res[W][0], res[W][1]))))
            out['calibSymFrac%s%s' % ('Had' if W == 'Wh' else 'Lep', ch)] = '%.0f' % (100 * res[W][2])
        p = (res['Wh'][0] - res['Wl'][0]) / np.hypot(res['Wh'][1], res['Wl'][1])
        pulls.append(p)
        rows.append(' & pull & %s \\\\' % ' & '.join('$%+.1f$' % x for x in p))
        rows.append('\\addlinespace')
    ps = closure.pullSummary(np.concatenate(pulls), 0.0, 1.0)
    anNumbers.writeTable('calib_table_sym.tex', 'll' + 'c' * 8, '$W$ & decay & %s \\\\' % ' & '.join(rec.THETA_TEX),
                         rows[:-1], __file__)
    out.update({'calibSymChiTwo': '%.0f' % ps['chi2'], 'calibSymNdf': '%d' % ps['ndf'],
                'calibSymMaxPull': '%.1f' % ps['maxAbs']})
    return out


if __name__ == '__main__':
    main()
