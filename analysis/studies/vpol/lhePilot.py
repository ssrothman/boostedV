"""Hard-process checks of the production LHE (planning/Vpol_shower_production_plan.md pilots 5.1 and 5.5) on the
records of lheTruth.py: the generation-cut guard (htj >= pT(W_had)), the W-quark kinematics that cut_decays = T would
cut, the colour flow, the top line shape, rho_00 of the W in the top frame, and weighted shape comparisons between a
sample and a reweighted one. Library functions; the report is lhePilotReport.py.

Environment: mambaforge dev or the coffea container (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol).
"""
import numpy as np

from bvana import joint, polar, spin, ttspin

import lheTruth
import wwState

COS_EDGES = np.linspace(-1, 1, 6)


def concat(files, keys=None):
    """The records of several lheTruth.py files as one dict: the keys present in every file, those of them for which
    `keys` is true if it is a function, or the list `keys`. One file is open at a time."""
    if keys is None or callable(keys):
        common = None
        for f in files:
            with np.load(f) as d:
                common = set(d.files) if common is None else common & set(d.files)
        keys = sorted(k for k in common if keys is None or keys(k))
    parts = {k: [] for k in keys}
    for f in files:
        with np.load(f) as d:
            for k in keys:
                parts[k].append(d[k])
    return {k: np.concatenate(v) for k, v in parts.items()}


def pt(P):
    return np.hypot(P[1], P[2])


def mass(P):
    return np.sqrt(np.maximum(P[0] ** 2 - np.sum(P[1:] ** 2, axis=0), 0))


def deltaR(a, b):
    eta = lambda P: np.arcsinh(P[3] / pt(P))
    dphi = np.angle(np.exp(1j * (np.arctan2(a[2], a[1]) - np.arctan2(b[2], b[1]))))
    return np.hypot(eta(a) - eta(b), dphi)


def quarks(d):
    """pT(W_had), pT of its two quarks, their scalar sum htj (the run card's jet HT: with maxjetflavor = 4 and no
    extra parton the W quarks are the only jets) and their Delta R."""
    W, q1 = lheTruth.p4(d, 'Wh'), lheTruth.p4(d, 'Wh_f')
    q2 = W - q1
    return {'ptW': pt(W), 'ptq1': pt(q1), 'ptq2': pt(q2), 'htj': pt(q1) + pt(q2), 'dRqq': deltaR(q1, q2)}


def cosThetaStar(d):
    """cos of the top's polar angle in the tt rest frame against +z, and the gg flag."""
    top, antitop, _, _, _, _, gg, _ = wwState.events(d, slice(None))
    tt = top + antitop
    t = spin.boost(top, tt[1:] / tt[0])
    return t[3] / np.linalg.norm(t[1:], axis=0), gg


def weightedFraction(flag, w):
    """(fraction, error) of a 0/1 flag with weights w; the error binomial with N_eff = (sum w)^2 / sum w^2."""
    w = np.asarray(w, dtype=float)
    f = np.sum(w * flag) / np.sum(w)
    neff = np.sum(w) ** 2 / np.sum(w ** 2)
    return f, np.sqrt(f * (1 - f) / neff)


def colourFlow(d, w=None, edges=COS_EDGES):
    """gg events: (fraction of flow A, its error, share of the gg weight) per cos theta* bin, shape (nbins, 3);
    qq events: (singlet share, error)."""
    w = np.ones(len(d['weight'])) if w is None else np.asarray(w, dtype=float)
    cos, gg = cosThetaStar(d)
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        s = gg & (cos >= lo) & (cos < hi)
        out.append(weightedFraction(d['flowA'][s], w[s]) + (np.sum(w[s]) / np.sum(w[gg]),))
    return np.array(out), weightedFraction(d['singlet'][~gg], w[~gg])


def weightedQuantile(x, w, q):
    i = np.argsort(x)
    c = np.cumsum(w[i]) - 0.5 * w[i]
    return np.interp(q, c / np.sum(w), x[i])


def iqr(x, w=None, nboot=0, rng=None):
    """Inter-quartile range of x (weights w; a Breit-Wigner of width Gamma has IQR Gamma), and its error from
    `nboot` Poisson-bootstrap replicas (0: no error)."""
    x = np.asarray(x, dtype=float)
    w = np.ones(len(x)) if w is None else np.asarray(w, dtype=float)
    f = lambda ww: np.diff(weightedQuantile(x, ww, [0.25, 0.75]))[0]
    if not nboot:
        return f(w), None
    rng = rng or np.random.default_rng(1)
    return f(w), np.std([f(w * rng.poisson(1.0, len(w))) for _ in range(nboot)])


def rhoFunctions(d):
    """{'had', 'lep': per-event dual function of rho_00 of that W in the top frame}, from the hard-process angles."""
    top, antitop, Wp, Wm, fp, fm, _, hadPlus = wwState.events(d, slice(None))
    kin = ttspin.kinematics(top, antitop, Wp, Wm, fp, fm)
    tr = ttspin.frameTriads(kin, 'top')
    f = {k: joint.dualFunctions(*ttspin.angles(kin[k]['f'], tr[i]), 1.0)[1 + polar.THETA.index('rho_00')]
         for k, i in (('p', 0), ('m', 1))}
    return {name: np.where(sel, f['p'], f['m']) for name, sel in (('had', hadPlus), ('lep', ~hadPlus))}


def rho00(d, w=None):
    """rho_00 of the hadronic and of the leptonic W in the top frame (weighted mean of the dual function), each
    (value, error)."""
    w = np.ones(len(d['weight'])) if w is None else np.asarray(w, dtype=float)
    out = {}
    for name, x in rhoFunctions(d).items():
        m, c = joint.weightedMeanCov(x[None], w)
        out[name] = (float(m[0]), float(np.sqrt(c[0, 0])))
    return out


def shapeChi2(x1, w1, x2, w2, edges):
    """chi2 and ndf of two normalised weighted histograms (independent samples; bins with content in both)."""
    h1, _ = np.histogram(x1, edges, weights=w1)
    h2, _ = np.histogram(x2, edges, weights=w2)
    v1, _ = np.histogram(x1, edges, weights=np.asarray(w1) ** 2)
    v2, _ = np.histogram(x2, edges, weights=np.asarray(w2) ** 2)
    s1, s2 = h1.sum(), h2.sum()
    ok = (v1 > 0) & (v2 > 0)
    d = h1 / s1 - h2 / s2
    var = v1 / s1 ** 2 + v2 / s2 ** 2
    return float(np.sum(d[ok] ** 2 / var[ok])), int(ok.sum() - 1)
