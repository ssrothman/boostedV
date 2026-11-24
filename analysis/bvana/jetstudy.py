"""Selection variants, truth matching, failure categories and per-event resolution columns of the ZX_careful step-3 jet study
(ZX_careful_step3_plan.md, ZX_careful_step3d_plan.md). All functions work on padded numpy arrays [event][object]; `valid` marks
the real objects. Driver: analysis/jetStudy.py.
"""
import numpy as np

MZ, MW, MH = 91.1876, 80.377, 125.25
MASS_OF = {23: MZ, 24: MW, 25: MH}
AXES = ['SoftDrop', 'SoftDropB1', 'SoftDropZ005', 'Trim', 'WtaCA', 'WtaKT', 'Truth']
CATEGORIES = ['no jet near the boson', 'boson not contained in a jet', 'boson jet fails jet cuts', 'boson jet removed by cleaning',
              'other jet selected', 'boson jet selected, fails b2b/veto/kinematics', 'selected (correct)']
FIELDS = ['D0', 'D1', 'D2', 'S1', 'SB1', 'S2', 'SB2'] + ['cat%d' % k for k in range(1, 8)]
BINS = {
    'all': [-1e9, 1e9],
    'bosonPt': [0, 100, 170, 200, 250, 300, 400, 600, 1000, 1e9],
    'bosonAbsEta': [0, 0.5, 1.0, 1.5, 2.0, 2.5, 1e9],
    'dRqq': [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.5, 1e9],
    'ptll': [0, 200, 250, 300, 400, 600, 1e9],
    'nPV': [0, 20, 30, 40, 50, 60, 1e9],
}
DIST_VARS = {
    'bosonPt': [0, 100, 170, 200, 250, 300, 400, 600, 1000, 1e9], 'bosonAbsEta': [0, 0.5, 1.0, 1.5, 2.0, 2.5, 1e9],
    'dRqq': [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.5, 1e9], 'ptll': [0, 200, 250, 300, 400, 600, 1e9],
    'nPV': [0, 20, 30, 40, 50, 60, 1e9], 'nExtra': [0, 1, 2, 3, 4, 5, 1e9],
    'alpha': [0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 1e9], 'selMsd': [0, 20, 40, 60, 80, 100, 120, 150, 200, 1e9],
    'selNDau': [0, 1, 2, 3], 'ptRatio': [0, 0.5, 0.8, 0.9, 1.1, 1.2, 1.5, 2.0, 1e9],
}


def deltaPhi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def deltaR(e1, p1, e2, p2):
    return np.hypot(e1 - e2, deltaPhi(p1, p2))


def take(x, idx):
    """x[event, idx[event]] of a padded array."""
    return np.take_along_axis(x, idx[:, None], axis=1)[:, 0]


def nominalVariant():
    return dict(ptKind='pt', ptMin=200.0, etaMax=2.4, idMask=2, noPF=False, minConst=0, cleanDR=0.8, selector='lead', dPhiMin=2.0,
                asymMax=0.3, alpha=-1.0, match='nom', msdWindow=None, tau21Max=None, n2Max=None, recoilMax=None, ratio=None,
                htMax=None, recoOnly=False)


MATCHES = {'nom': dict(dRV=0.8, dRd=0.8), 'v04': dict(dRV=0.4, dRd=None), 'd06': dict(dRV=0.8, dRd=0.6), 'd10': dict(dRV=0.8, dRd=1.0)}


def buildVariants():
    """{name: parameter dict}: the nominal point, the one-at-a-time scans of the step-3 plan, the cut-flow stages (cf_*) and the
    nominal with one cut removed (ex_*)."""
    nom = nominalVariant()
    out = {'nominal': dict(nom)}

    def add(name, **kw):
        out[name] = dict(nom, **kw)

    for v in (170, 185, 250, 300, 350, 400):
        add('ptMin%d' % v, ptMin=float(v))
    for v in (1.5, 2.0, 2.5):
        add('eta%g' % v, etaMax=v)
    for s in ('dphi', 'ptbal', 'mass'):
        add('sel_' + s, selector=s)
    add('id_none', idMask=0, recoOnly=True)
    add('id_nonePF', idMask=0, noPF=True, recoOnly=True)
    add('id_tight', idMask=1, recoOnly=True)
    for v in (1, 2):
        add('nconst%d' % v, minConst=v)
    for v in (0.4, 1.0, 0.0):
        add('clean%g' % v, cleanDR=v)
    for v in (-1.0, 2.4, 2.8, 3.0):
        add('dphi%g' % v, dPhiMin=v)
    for v in (0.2, 0.5, 0.8, None):
        add('asym%s' % ('none' if v is None else '%g' % v), asymMax=v)
    for v in (0.0, 0.1, 0.2, 0.3, 0.5):
        add('alpha%g' % v, alpha=v)
    for kind, key in (('msd', 'msd'), ('axisSD', 'axisSD')):
        for w in (10, 15, 20, 30):
            add('mass_%s_%d' % (kind, w), msdWindow=(key, float(w)), recoOnly=(kind == 'msd'))
    for v in (0.3, 0.4, 0.5, 0.6):
        add('tau21_%g' % v, tau21Max=v, recoOnly=True)
    for v in (0.2, 0.25, 0.3):
        add('n2_%g' % v, n2Max=v, recoOnly=True)
    for v in (0.1, 0.2, 0.4):
        add('recoil%g' % v, recoilMax=v)
    for lo, hi in ((0.7, 1.3), (0.8, 1.2), (0.9, 1.1)):
        add('ratio%g_%g' % (lo, hi), ratio=(lo, hi))
    for v in (50.0, 100.0, 200.0):
        add('ht%g' % v, htMax=v)
    add('jec_only', ptKind='jecPt', recoOnly=True)
    add('uncorrected', ptKind='rawPt', recoOnly=True)
    for m in ('v04', 'd06', 'd10'):
        add('match_' + m, match=m)
    off = dict(ptMin=100.0, etaMax=2.5, idMask=0, cleanDR=0.0, dPhiMin=-1.0, asymMax=None, alpha=-1.0)
    add('cf0_floor', **off)
    add('cf1_pt', **dict(off, ptMin=200.0))
    add('cf2_eta', **dict(off, ptMin=200.0, etaMax=2.4))
    add('cf3_id', **dict(off, ptMin=200.0, etaMax=2.4, idMask=2))
    add('cf4_clean', **dict(off, ptMin=200.0, etaMax=2.4, idMask=2, cleanDR=0.8))
    add('cf5_dphi', **dict(off, ptMin=200.0, etaMax=2.4, idMask=2, cleanDR=0.8, dPhiMin=2.0))
    add('cf6_asym', **dict(off, ptMin=200.0, etaMax=2.4, idMask=2, cleanDR=0.8, dPhiMin=2.0, asymMax=0.3))
    add('cf7_veto', alpha=0.0)
    add('ex_pt', ptMin=100.0)
    add('ex_eta', etaMax=2.5)
    add('ex_id', idMask=0, recoOnly=True)
    add('ex_clean', cleanDR=0.0)
    add('ex_dphi', dPhiMin=-1.0)
    add('ex_asym', asymMax=None)
    return out


def forLevel(variants, gen):
    """Variants evaluated at a level: at gen level those needing reco-only columns are dropped, and no jet ID applies."""
    if not gen:
        return variants
    return {k: dict(v, idMask=0) for k, v in variants.items() if not v['recoOnly']}


def matchJets(J, V, spec):
    """Boson jet per event: the jet closest to the generator boson with dR(jet, V) < dRV and, if dRd is set, both daughters within
    dRd of the jet axis. Returns (index, found, nearAny) with nearAny: some jet within dRV of the boson."""
    dV = deltaR(J['eta'], J['phi'], V['eta'][:, None], V['phi'][:, None])
    near = J['valid'] & (dV < spec['dRV'])
    ok = near
    if spec['dRd'] is not None:
        for q in ('q1', 'q2'):
            ok = ok & (deltaR(J['eta'], J['phi'], V[q + 'eta'][:, None], V[q + 'phi'][:, None]) < spec['dRd'])
    idx = np.argmin(np.where(ok, dV, np.inf), axis=1)
    return idx, ok.any(axis=1), near.any(axis=1)


def extraJets(A4, jetEta, jetPhi, minDR=1.2):
    """Mask [event][jet] of the AK4 jets (already selected for pt, eta, ID and lepton overlap) farther than minDR from the jet."""
    return A4['ok'] & (deltaR(A4['eta'], A4['phi'], jetEta[:, None], jetPhi[:, None]) >= minDR)


def selectVariant(J, A4, L, Z, V, v, bj, bjFound, bjNear):
    """Evaluates one variant. J, A4 jets (padded), L leptons (eta, phi: [event][2]), Z (pt, phi), V generator boson, bj/bjFound/bjNear
    of the variant's match. Returns dict: selected (a jet is chosen and passes every cut), selBoson (it is the boson jet), cat
    (1-7, failure analysis), chosen (index), hasCand, extra (AK4 mask), allOK."""
    E = len(Z['pt'])
    ptk = J[v['ptKind']]
    base = J['valid'] & (ptk >= v['ptMin']) & (np.abs(J['eta']) <= v['etaMax'])
    idm = v['idMask']
    idok = ((J['jetId'] & idm) == idm) if idm else np.ones_like(base)
    if v['noPF']:
        idok = idok & ((J['jetId'] & 4) == 0)
    ncok = J['nCon'] >= v['minConst']
    dRl = np.minimum(deltaR(J['eta'], J['phi'], L['eta'][:, 0:1], L['phi'][:, 0:1]), deltaR(J['eta'], J['phi'], L['eta'][:, 1:2], L['phi'][:, 1:2]))
    near = (dRl < v['cleanDR']) if v['cleanDR'] else np.zeros_like(base)
    cand = base & idok & ncok & ~near
    sel = v['selector']
    if sel == 'lead':
        score = ptk
    elif sel == 'dphi':
        score = np.abs(deltaPhi(J['phi'], Z['phi'][:, None]))
    elif sel == 'ptbal':
        score = -np.abs(ptk - Z['pt'][:, None])
    else:
        score = -np.abs(J['mSD'] - V['mV'][:, None])
    chosen = np.argmax(np.where(cand, score, -np.inf), axis=1)
    hasC = cand.any(axis=1)
    jpt, jeta, jphi = take(ptk, chosen), take(J['eta'], chosen), take(J['phi'], chosen)
    ptll = Z['pt']
    ok = hasC.copy()
    if sel == 'lead':
        empty = J['valid'] & (J['nCon'] == 0) & base & idok & (dRl >= (v['cleanDR'] or 0.8))
        blocking = np.max(np.where(empty, ptk, 0.0), axis=1)
        ok &= ~(jpt < blocking)
    dphi = np.abs(deltaPhi(jphi, Z['phi']))
    if v['dPhiMin'] >= 0:
        ok &= dphi > v['dPhiMin']
    if v['asymMax'] is not None:
        ok &= np.abs(jpt - ptll) / np.where(jpt + ptll > 0, jpt + ptll, 1.0) < v['asymMax']
    ex = extraJets(A4, jeta, jphi)
    nExtra = ex.sum(axis=1)
    if v['alpha'] >= 0:
        ok &= ~(ex & (A4['pt'] >= v['alpha'] * ptll[:, None])).any(axis=1)
    if v['msdWindow'] is not None:
        key, w = v['msdWindow']
        m = take(J['msd'] if key == 'msd' else J['mSD'], chosen)
        ok &= np.abs(m - V['mV']) < w
    if v['tau21Max'] is not None:
        t1, t2 = take(J['tau1'], chosen), take(J['tau2'], chosen)
        ok &= (t1 > 0) & (t2 / np.where(t1 > 0, t1, 1.0) < v['tau21Max'])
    if v['n2Max'] is not None:
        ok &= take(J['n2'], chosen) < v['n2Max']
    if v['recoilMax'] is not None:
        ok &= np.abs(np.pi - dphi) < v['recoilMax']
    if v['ratio'] is not None:
        r = jpt / np.where(ptll > 0, ptll, 1.0)
        ok &= (r > v['ratio'][0]) & (r < v['ratio'][1])
    if v['htMax'] is not None:
        ok &= np.sum(np.where(ex, A4['pt'], 0.0), axis=1) < v['htMax']
    isB = bjFound & hasC & (chosen == bj)
    cat = np.full(E, 7, dtype=np.int8)
    cat[~isB] = 5
    cat[isB & ~ok] = 6
    bjc = take(cand, bj) & bjFound
    bjpass = take(base & idok & ncok, bj) & bjFound
    cat[~bjc & ~isB] = 4
    cat[~bjpass] = 3
    cat[~bjFound & bjNear] = 2
    cat[~bjFound & ~bjNear] = 1
    return dict(selected=ok & hasC, selBoson=ok & hasC & isB, cat=cat, chosen=chosen, hasCand=hasC, extra=ex, nExtra=nExtra,
                jpt=jpt, ptll=ptll)


def aggregate(w, tiers, binvals, sel, selB, cat):
    """Weighted sums per bin variable and field. tiers: (D0, D1, D2) bool [event]; sel/selB/cat refer to D1 events.
    Returns {binvar: array [field][bin][sumw, sumw2, n]}."""
    D0, D1, D2 = tiers
    masks = [D0, D1, D2, sel & D1, selB & D1, sel & D2, selB & D2] + [D1 & (cat == k) for k in range(1, 8)]
    out = {}
    for name, edges in BINS.items():
        nb = len(edges) - 1
        ib = np.clip(np.digitize(binvals[name], edges) - 1, 0, nb - 1)
        res = np.zeros((len(FIELDS), nb, 3))
        for f, m in enumerate(masks):
            if m.any():
                res[f, :, 0] = np.bincount(ib[m], weights=w[m], minlength=nb)
                res[f, :, 1] = np.bincount(ib[m], weights=w[m] ** 2, minlength=nb)
                res[f, :, 2] = np.bincount(ib[m], minlength=nb)
        out[name] = res
    return out


def distributions(w, D1, cat, vals):
    """Nominal-variant histograms per failure category: {var: array [category 1..7][bin][sumw, sumw2]} on D1 events."""
    out = {}
    for name, edges in DIST_VARS.items():
        nb = len(edges) - 1
        ib = np.clip(np.digitize(vals[name], edges) - 1, 0, nb - 1)
        res = np.zeros((7, nb, 2))
        for k in range(1, 8):
            m = D1 & (cat == k)
            if m.any():
                res[k - 1, :, 0] = np.bincount(ib[m], weights=w[m], minlength=nb)
                res[k - 1, :, 1] = np.bincount(ib[m], weights=w[m] ** 2, minlength=nb)
        out[name] = res
    return out
