"""Why the joint fit measures the leptonic W less precisely than the single-W fit with the same observables
(Section "Joint matrix"): the two vary different directions of the joint density. The single-W response reweights the
leptonic decay angles only, so it keeps the hadronic decay's distribution given the leptonic one; the joint fit varies
Theta_0b with the other entries of Theta fixed. With hard-process angles (no jets, W+ of 200-450 GeV, |eta| < 2.4, two 4M
samples; a constant event weight, so only the ratio of the two sigmas is meaningful), the dual functions of the true
leptonic angles as observables and plain information, both give the same
sigma(rho_00) without a selection, and differ once the events are selected on the hadronic decay angle (|cos theta| < 0.7),
as the jet selection does.
Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>; VPOL_EOS).
Inputs: lhe records of TTsemi_tmpl0_r4, TTsemi_tmpl1_r4. Outputs: numbers_jointcheck.tex.
"""
import numpy as np

import anNumbers
import lheTruth as L
import ttcommon as tc
from bvana import joint, polar, spin


def main():
    numbers = {}
    smp = ['TTsemi_tmpl0_r4', 'TTsemi_tmpl1_r4']
    th, ph, tl, pl = [], [], [], []
    for s in smp:
        t = tc.loadLHE(s)
        W = L.p4(t, 'Wh'); pt = np.hypot(W[1], W[2])
        k = (np.sign(t['Wh_id']) == 1) & (pt >= 200) & (pt < 450) & (np.abs(np.arcsinh(W[3] / pt)) < 2.4)
        a, b = spin.helicityAnglesP4(W[:, k], L.p4(t, 'Wh_f')[:, k]); th.append(a); ph.append(b)
        a, b = spin.helicityAnglesP4(L.p4(t, 'Wl')[:, k], L.p4(t, 'Wl_f')[:, k]); tl.append(a); pl.append(b)
    th, ph, tl, pl = map(np.concatenate, (th, ph, tl, pl))
    w = np.full(len(th), 1e-1)
    lepAll = tc.dual(tl, pl)[1:]
    for name, sel in (('no selection', np.ones(len(th), bool)), ('hadronic |cos| < 0.7', np.abs(np.cos(th)) < 0.7)):
        o, wt = lepAll[:, sel], w[sel]
        # single-W: leptonic production rho of all events (before the selection), reweighting the leptonic angles
        r0 = spin.extract(tl, pl, 1.0)[0]
        resp = polar.responseMatrix(o, tl[sel], pl[sel], np.ones(sel.sum()), r0, wt)
        cov = polar.meanAndCov(o, wt)[1]
        s1 = np.sqrt(np.diag(polar.projectedCov(resp, polar.paramsToTheta(r0), cov, polar.THETA)))
        # joint: generator density from the joint truth of all events, leptonic entries free only
        lhe = joint.truthTheta(tc.dual(th, ph), tc.dual(tl, pl))[0]
        w1, w2 = joint.basisDensities(th[sel], ph[sel], 1.0), joint.basisDensities(tl[sel], pl[sel], 1.0)
        G, Nn = joint.ratioTemplates(o, w1, w2, joint.generatorDensity(w1, w2, lhe), wt)
        J = joint.ratioJacobian(G, Nn, lhe, np.arange(1, 9))
        s2 = np.sqrt(np.diag(np.linalg.inv(J.T @ np.linalg.solve(cov, J))))
        key = 'NoSel' if name == 'no selection' else 'Sel'
        numbers['jc%sSingle' % key], numbers['jc%sJoint' % key] = '%.5f' % s1[0], '%.5f' % s2[0]
        numbers['jc%sRatio' % key] = '%.2f' % (s2[0] / s1[0])
    anNumbers.writeNumbers('numbers_jointcheck.tex', numbers, __file__)


if __name__ == '__main__':
    main()
