"""Extra-lepton veto definitions and counting for the ZX_careful step-4 background study (AN Appendix C). Arrays are padded
numpy [event][object] with a `valid` mask. Driver: analysis/studies/bkgRejectionStudy.py.
"""
import numpy as np

from .kinematics import deltaR

PT_THRESHOLDS = [5.0, 7.0, 10.0, 15.0, 20.0]
LEVELS = [0, 1, 2, 3, 4]   # 0: no ID; muon 1 loose, 2 loose + loose PF isolation, 3 medium + iso, 4 tight + iso; electron cut-based veto/loose/medium/tight
IP_MAX_DXY, IP_MAX_DZ = 0.2, 0.5
PAIR_DR = 0.01   # DileptonSelector: a candidate within this of a selected lepton is that lepton
# NANO tables and columns of the veto candidates, per flavour, and the padding width of the [event][object] arrays.
VETO_COLUMNS = {'mu': ('VetoMuons', ['pt', 'eta', 'phi', 'looseId', 'mediumId', 'tightId', 'pfIsoId', 'dxy', 'dz']),
                'el': ('VetoElectrons', ['pt', 'eta', 'phi', 'cutBased', 'dxy', 'dz'])}
VETO_PAD = 20


def vetoName(pt, level, ip):
    return 'nx_pt%g_L%d_ip%d' % (pt, level, ip)


def vetoDefinitions():
    return [(vetoName(pt, lv, ip), pt, lv, ip) for pt in PT_THRESHOLDS for lv in LEVELS for ip in (0, 1)]


def passes(c, flavour, pt, level, ip):
    """Mask [event][object] of the objects of padded collection c passing the veto definition (pt strictly above, as the PAT cuts)."""
    m = c['valid'] & (c['pt'] > pt)
    if ip:
        m &= (np.abs(c['dxy']) < IP_MAX_DXY) & (np.abs(c['dz']) < IP_MAX_DZ)
    if level == 0:
        return m
    if flavour == 'mu':
        idok = {1: c['looseId'], 2: c['looseId'], 3: c['mediumId'], 4: c['tightId']}[level].astype(bool)
        if level >= 2:
            idok = idok & (c['pfIsoId'] >= 2)
        return m & idok
    return m & (c['cutBased'] >= level)


def countExtra(c, flavour, pairEta, pairPhi, pt, level, ip):
    """Number per event of objects passing the definition and not within PAIR_DR of either selected lepton (pairEta/pairPhi [event][2])."""
    own = (deltaR(c['eta'], c['phi'], pairEta[:, 0:1], pairPhi[:, 0:1]) < PAIR_DR) | (deltaR(c['eta'], c['phi'], pairEta[:, 1:2], pairPhi[:, 1:2]) < PAIR_DR)
    return (passes(c, flavour, pt, level, ip) & ~own).sum(axis=1).astype(np.int8)


# ---- requirement scans and figures of merit (columns of bkgRejectionStudy.py) ----
MZ = 91.1876
SIGNAL = {'ZZ->2l2q': ['ZZto2L2Q_powheg'], 'WZ->2l2q': ['WZto2L2Q_powheg'],
          'ZH': ['ZH_Hto2B_Zto2L_powheg', 'ZH_Hto2C_Zto2L_powheg', 'ZH_Hto2Glu_Zto2L_minlo'],
          'ggZH': ['ggZH_Hto2B_Zto2L_powheg', 'ggZH_Hto2C_Zto2L_powheg', 'ggZH_Hto2Glu_Zto2L_powheg']}
BACKGROUND = {'DY': ['DYto2L-4Jets_MLL-50_LHEVpt0to200_MLM', 'DYto2L-4Jets_MLL-50_PTLL-200to400_MLM',
                     'DYto2L-4Jets_MLL-50_PTLL-400to600_MLM', 'DYto2L-4Jets_MLL-50_PTLL-600_MLM'],
              'ZZ->4l': ['ZZto4L_powheg'], 'WZ->3lnu': ['WZto3LNu_powheg'], 'WW': ['WWto2L2Nu_powheg'], 'ttbar': ['TTto2L2Nu_powheg'],
              'tW': ['TWminusto2L2Nu_powheg', 'TbarWplusto2L2Nu_powheg']}
BANDS = [('all', 0.0, 1e9), ('200-300', 200.0, 300.0), ('300-400', 300.0, 400.0), ('>400', 400.0, 1e9)]
MIN_NEFF = 5.0   # a requirement set is not ranked if the surviving background has fewer effective entries


def requirements():
    """{family: [(label, mask function of the columns)]}, each family ordered from loose to tight. Every function returns the passing events."""
    fam = {
        'ptll': [('ptll>=%g' % t, lambda c, t=t: c['ptll'] >= t) for t in (150, 175, 200, 250, 300, 400)],
        'massWindow': [('|mll-mZ|<%g' % h, lambda c, h=h: np.abs(c['mll'] - MZ) < h) for h in (20, 15, 10, 5)],
        'dPhi': [('dPhi>%g' % t, lambda c, t=t: c['dPhi'] > t) for t in (2.0, 2.4, 2.8, 3.0)],
        'asym': [('asym<%g' % t, lambda c, t=t: c['asym'] < t) for t in (0.5, 0.4, 0.3, 0.2)],
        # extra-jet veto: an extra jet with pT >= alpha x pT(ll) vetoes; alpha == 0 means no extra jet at all
        'alpha': [('alpha<%g' % t, lambda c, t=t: c['alpha'] < t) for t in (0.5, 0.3, 0.2, 0.1)] + [('alpha==0', lambda c: c['alpha'] <= 0)],
        'met': [('met<%g' % t, lambda c, t=t: c['met'] < t) for t in (100, 75, 50, 30)],
        'metSig': [('metSig<%g' % t, lambda c, t=t: c['metSig'] < t) for t in (20, 10, 5)],
    }
    for name, pt, lv, ip in vetoDefinitions():
        fam.setdefault('extraLepton', []).append((name + '==0', lambda c, n=name: c[n] == 0))
    return fam


def efficiency(w, base, passed):
    """(eff, error) of the weighted selection `passed` among `base` events: sum w[passed] / sum w[base], error from the sum of squares of the
    weights (the passed events are a subset of the base, so this is the usual weighted binomial error)."""
    n = w[base].sum()
    if n <= 0:
        return float('nan'), float('nan')
    k = w[base & passed].sum()
    e = k / n
    return float(e), float(np.sqrt(max(((w[base & passed] ** 2).sum() * (1 - 2 * e) + e * e * (w[base] ** 2).sum()), 0.0)) / n)


def nEff(w):
    s2 = (w ** 2).sum()
    return float(w.sum() ** 2 / s2) if s2 > 0 else 0.0


def sOverSqrtB(s, b):
    """Weighted S/sqrt(B) from the yields s, b (arrays of event weights); nan if B is empty."""
    B = b.sum()
    return float(s.sum() / np.sqrt(B)) if B > 0 else float('nan')


def rejectionAt(points, targets=(0.5, 0.7, 0.9)):
    """Lowest background efficiency reachable at the given signal efficiencies from scan points [(sigEff, bkgEff)] (any number of
    definitions: dominated points are dropped), linearly interpolated through (0, 0) and the unrestricted (1, 1). Targets below the
    loosest-to-tightest scanned range give nan."""
    pts = sorted(set(points) | {(0.0, 0.0), (1.0, 1.0)}, reverse=True)
    best, front = float('inf'), []
    for s, b in pts:
        if b < best:
            front.append((s, b))
            best = b
    front.sort()
    xs, ys = np.array([p[0] for p in front]), np.array([p[1] for p in front])
    lo = min(p[0] for p in points)
    return {t: (float(np.interp(t, xs, ys)) if t >= lo else float('nan')) for t in targets}


def greedy(c, sig, bkg, fams, maxSteps=6, gain=1.01):
    """Sequentially adds the scan point (one per family) that raises S/sqrt(B) most, as long as it improves by `gain` and leaves the
    background n_eff >= MIN_NEFF. c: columns of all events with weight w; sig, bkg: bool masks. Returns [(label, S/sqrtB, S, B)]."""
    cur = np.ones(len(c['w']), bool)
    out, used = [], set()
    best = sOverSqrtB(c['w'][sig & cur], c['w'][bkg & cur])
    for _ in range(maxSteps):
        cand = None
        for f, pts in fams.items():
            if f in used:
                continue
            for label, fn in pts:
                m = cur & fn(c)
                b = c['w'][bkg & m]
                if nEff(b) < MIN_NEFF:
                    continue
                v = sOverSqrtB(c['w'][sig & m], b)
                if np.isfinite(v) and (cand is None or v > cand[0]):
                    cand = (v, label, f, m)
        if cand is None or cand[0] < best * gain:
            break
        best, label, f, cur = cand[0], cand[1], cand[2], cand[3]
        used.add(f)
        out.append((label, best, float(c['w'][sig & cur].sum()), float(c['w'][bkg & cur].sum())))
    return out
