"""Why the detector-level precision of rho_00 (make_fullsim, contained W jets after the mass window) is worse than the
generator-level one for the same population (make_containment, contSigRhoZeroWindowContained): the generator-level
calculation of make_containment repeated with one detector-level condition at a time, per W charge:
  nominal   as make_containment (templates: even events of TTsemi_chain; data yield of that sample);
  plain     the same without debiasing (sigma from the projected covariance, no template noise subtracted);
  sel       the data yield scaled to that of the same jets after the generator-level event selection (ttcommon.loadHP:
            genSelection with the window; contained W jets of the charge, hard-process W in PT_RANGE and |eta| < 2.4);
  yield     the data yield scaled to the detector-level yield (fsYield<ch>Mass);
  templ     in addition, the templates subsampled to the detector-level template count (half of fsNJets<ch>Mass, the even
            events of the pilot), mean and spread over NSUB subsamples (debiased);
  templPlain the subsampled templates without debiasing;
  templTerm the template term at that template count (spread of the replica fits of the expected means), and the step
            from templ to the detector-level sigma.
The generator-level yields are normalised to MadGraph's LO cross section, the pilot's to NNLO+NNLL; gapNormK is their
ratio for tt -> e/mu + jets, and gapSelEffNNLO the pilot's efficiency at equal normalisation (its numerator also contains
the tau -> e/mu events, which the generator-level samples lack).
Environment: coffea container (condor, submit_an.py --lazy) or mambaforge dev (PYTHONPATH as make_containment.py).
Inputs: records (jets, tt, lhe, variants) of TTsemi_chain; numbers_fullsim.tex, numbers_gensamples.tex. Outputs: numbers_detgap.tex.
"""
import numpy as np

import anNumbers
import make_containment as mc
import ttcommon as tc
from bvana import polar, spin

NSUB = 5
# tt -> l+jets with l = e, mu at NNLO+NNLL, the normalisation of the pilot's tt sample restricted to the flavours of the
# generator-level samples (analysis/xsec.yaml TTtoLNu2Q_powheg: 923.6 pb x 2 x (3 x 0.1086) x 0.6741, GEN wiki)
XS_NNLO_EMU = 923.6 * 2 * (2 * 0.1086) * 0.6741


def sigmas(g, th, ph, wt, A, r0, t0, yieldScale, rng, nTempl=None):
    """(debiased, plain) sigma of the even parameters: response from the events A (or a random nTempl of them), the
    covariance of the means from the others, scaled to yieldScale times the sample's yield."""
    idx = np.flatnonzero(A)
    if nTempl is not None:
        idx = rng.choice(idx, size=min(nTempl, len(idx)), replace=False)
    T = np.zeros(len(A), bool)
    T[idx] = True
    resp = polar.responseMatrix(g[:, T], th[T], ph[T], np.ones(T.sum()), r0, wt[T])
    gB, wB = g[:, ~A], wt[~A]
    dg = gB - np.average(gB, axis=1, weights=wB)[:, None]
    cov = (dg * wB) @ dg.T / wB.sum() / (wt.sum() * yieldScale)
    reps = polar.responseReplicas(g[:, T], th[T], ph[T], np.ones(T.sum()), r0, wt[T], nboot=30, rng=rng)
    deb = polar.precisionFromInformation(polar.debiasedInformation(resp, reps, t0, cov, polar.EVEN))
    plain = np.sqrt(np.diag(polar.projectedCov(resp, t0, cov, polar.EVEN)))
    # template term as make_precision.single: spread of the replica fits of the expected means
    fixed = dict(zip(polar.ODD, t0[5:]))
    templ = np.std([polar.fitTheta(resp.mean(t0), cov, r, polar.EVEN, fixed)[0] for r in reps], axis=0, ddof=1)
    return deb, plain, templ


def main():
    fs = anNumbers.readNumbers('numbers_fullsim.tex')
    kNorm = XS_NNLO_EMU / float(anNumbers.readNumbers('numbers_gensamples.tex')['gsXsecIncl'])
    d = tc.loadJets(mc.SAMPLE, variants=False)
    g = np.array([d['jet_all_' + e] for e in mc.EST], dtype=float)
    ok = np.all(np.isfinite(g), axis=0)
    d = {k: v[ok] for k, v in d.items()}
    g = g[:, ok]
    win = (d['jet_sdMass'] > mc.WINDOW[0]) & (d['jet_sdMass'] < mc.WINDOW[1])
    hp = tc.loadHP(mc.SAMPLE, variants=False)
    numbers, rng = {}, np.random.default_rng(41)
    for sgn, ch in ((1, 'plus'), (-1, 'minus')):
        k = win & d['contained'] & (np.sign(d['V_id']) == sgn)
        kp = np.sign(d['V_id']) == sgn
        r0 = spin.extract(d['thetaStar'][kp], d['phiStar'][kp], 1.0, d['w'][kp])[0]
        t0 = polar.paramsToTheta(r0)
        th, ph, wt, gk = d['thetaStar'][k], d['phiStar'][k], d['w'][k], g[:, k]
        A = d['event'][k] % 2 == 0
        detYield, detTempl = float(fs['fsYield%sMass' % ch]), int(fs['fsNJets%sMass' % ch]) // 2
        scale = detYield / wt.sum()
        inWin = (hp['hp_Wh_pt'] >= tc.PT_RANGE[0]) & (hp['hp_Wh_pt'] < tc.PT_RANGE[1]) & (np.abs(hp['hp_Wh_eta']) < 2.4)
        selYield = hp['w'][hp['contained'] & (np.sign(hp['V_id']) == sgn) & inWin].sum()
        deb, plain, _ = sigmas(gk, th, ph, wt, A, r0, t0, 1.0, rng)
        debS = sigmas(gk, th, ph, wt, A, r0, t0, selYield / wt.sum(), rng)[0]
        debY = sigmas(gk, th, ph, wt, A, r0, t0, scale, rng)[0]
        sub = [sigmas(gk, th, ph, wt, A, r0, t0, scale, rng, detTempl) for _ in range(NSUB)]
        sd, sp, st = (np.array([s[i][0] for s in sub]) for i in range(3))
        out = {'Nominal': deb[0], 'Plain': plain[0], 'Sel': debS[0], 'Yield': debY[0], 'Templ': sd.mean(), 'TemplPlain': sp.mean()}
        for key, x in out.items():
            numbers['gap%s%s' % (key, ch)] = '%.4f' % x
        numbers['gapTemplSpread' + ch] = '%.4f' % sd.std(ddof=1)
        # the template term of a response from the pilot's number of templates (not in the data-term sigma)
        numbers['gapTemplTerm' + ch] = '%.4f' % st.mean()
        numbers['gapTemplTermRatio' + ch] = '%.1f' % (st.mean() / sd.mean())
        numbers['gapDetStep' + ch] = '%.0f' % (100 * (float(fs['fsSigRhoZero%sMass' % ch]) / sd.mean() - 1))
        numbers['gapGenTempl' + ch] = '%d' % A.sum()
        numbers['gapGenYield' + ch] = '%.0f' % wt.sum()
        numbers['gapDetTempl' + ch] = '%d' % detTempl
        numbers['gapSelYield' + ch] = '%.0f' % selYield
        numbers['gapDetYield' + ch] = '%.0f' % detYield
        numbers['gapSelEff' + ch] = '%.2f' % (detYield / selYield)
        numbers['gapEffScale' + ch] = '%.2f' % np.sqrt(selYield / detYield)
        # at equal normalisation: the generator-level yield scaled from LO to the NNLO e/mu cross section
        numbers['gapSelEffNNLO' + ch] = '%.2f' % (detYield / (selYield * kNorm))
        print(ch, {k_: round(v, 4) for k_, v in out.items()}, 'spread', round(sd.std(ddof=1), 4), flush=True)
    numbers['gapNormK'] = '%.2f' % kNorm
    numbers['gapNNLOGain'] = '%.2f' % np.sqrt(kNorm)
    anNumbers.writeNumbers('numbers_detgap.tex', numbers, __file__)


if __name__ == '__main__':
    main()
