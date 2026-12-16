"""Validations of the particle-level files of the shower production (plan Vpol_shower_production_plan.md 4.5): the
format (stored packed integers against an independent packing of the generator's double-precision particles; records
of the same events compared column by column), the truth after the shower (sums, the guard against an independent
HepMC reader, soft events, the dipole checks, the lepton), the stable species and the momentum flag. Each function
returns numbers; validate_shower.py applies the criteria.

Environment: coffea container, mambaforge dev or LCG view (uproot, awkward, numpy; PYTHONPATH with analysis and
analysis/studies/vpol).
"""
import awkward as ak
import numpy as np
import uproot

import showerio as sio
from bvana import kinematics, spin

PARTS = ('pt', 'eta', 'phi', 'mass')


# ---- format (a): the stored integers against the independent packing of the Raw tree

def rawPacking(raw):
    """Independent packing of the Raw tree (awkward): per event the packable particles in input order (the order of
    Part_) packed by showerio.pack, and the others in float32 (Fwd_)."""
    n = ak.num(raw.Raw_px)
    px, py, pz, m = (ak.to_numpy(ak.flatten(raw['Raw_' + c])) for c in ('px', 'py', 'pz', 'mass'))
    pid = ak.to_numpy(ak.flatten(raw.Raw_pdgId))
    pt, eta, phi = sio.ptEtaPhi(px, py, pz)
    ok = sio.packable(eta)
    p16 = sio.pack(pt[ok], eta[ok], phi[ok], m[ok])
    nOk = ak.sum(ak.unflatten(ok, n), axis=1)
    packed = {c: ak.unflatten(v, nOk) for c, v in zip(PARTS, p16)}
    packed['pdgId'] = ak.unflatten(pid[ok], nOk)
    fwd = {c: ak.unflatten(v[~ok].astype(np.float32), n - nOk) for c, v in zip(('px', 'py', 'pz', 'mass'),
                                                                              (px, py, pz, m))}
    fwd['pdgId'] = ak.unflatten(pid[~ok], n - nOk)
    return packed, fwd


def compareIntegers(path, entry_stop=None):
    """Counts of particles whose stored Part_ integers (and Fwd_ floats) differ from the independent packing."""
    f = uproot.open(path)
    ev = f['Events'].arrays(filter_name=['Part_*', 'Fwd_*'], entry_stop=entry_stop)
    raw = f['Raw'].arrays(entry_stop=entry_stop)
    packed, fwd = rawPacking(raw)
    out = {'events': len(ev), 'particles': int(ak.sum(ak.num(raw.Raw_px)))}
    if len(raw) != len(ev):
        out['rawEvents'] = len(raw)
        return out
    out['eventsCountDiffers'] = int(ak.sum(ak.num(ev.Part_pt) != ak.num(packed['pt'])) +
                                    ak.sum(ak.num(ev.Fwd_px) != ak.num(fwd['px'])))
    if out['eventsCountDiffers']:
        return out
    for c in PARTS + ('pdgId',):
        a, b = ak.to_numpy(ak.flatten(ev['Part_' + c])), ak.to_numpy(ak.flatten(packed[c]))
        out['Part_' + c] = int(np.sum(a != b))
        if c in ('pt', 'mass'):     # how far apart differing halves are, relative
            d = a != b
            out['Part_%s_maxRel' % c] = float(np.max(np.abs(sio.float16to32(a[d]) / sio.float16to32(b[d]) - 1))) \
                if d.any() else 0.0
    for c in ('px', 'py', 'pz', 'mass', 'pdgId'):
        out['Fwd_' + c] = int(np.sum(ak.to_numpy(ak.flatten(ev['Fwd_' + c])) != ak.to_numpy(ak.flatten(fwd[c]))))
    return out


def independentCopy(src, dst):
    """Copy of src whose Part_ and Fwd_ momenta come from the independent packing of its Raw tree (labels copied),
    with the branches vpolrecluster reads (format validation (a), second step); the Meta tree is copied with ROOT
    (rootcp), since uproot cannot write its Long_t and string branches."""
    f = uproot.open(src)
    ev = f['Events'].arrays()
    packed, fwd = rawPacking(f['Raw'].arrays())
    if not ak.all(ak.num(packed['pt']) == ak.num(ev.Part_pt)):
        raise ValueError('particle counts differ: compare the integers first')
    part = {c: packed[c] for c in PARTS + ('pdgId',)}
    part.update({c: ev['Part_' + c] for c in ('flags', 'string', 'system')})
    fw = dict(fwd)
    fw.update({c: ev['Fwd_' + c] for c in ('flags', 'string', 'system')})
    groups = {'Part': ak.zip(part), 'Fwd': ak.zip(fw)}
    for g in ('Hard', 'Truth', 'BHad'):
        groups[g] = ak.zip({k[len(g) + 1:]: ev[k] for k in ev.fields if k.startswith(g + '_')})
    scalars = {k: ev[k] for k in ('lheChunk', 'lheIndex', 'lheGroup', 'lheCopyK', 'lheCopyM', 'lheWeight',
                                  'genWeight', 'momImbalance')}
    with uproot.recreate(dst) as out:
        out['Events'] = dict(scalars, PSWeight=ev.PSWeight, **groups)


# ---- format (b): records of the same events

def recordColumns(a, b, keys=('event', 'jetIdx')):
    """Rows of two record dicts joined on keys: (columns compared, {column: (rms residual, max |residual|, max
    relative)}, rows only in a, rows only in b). Discrete columns (integers, bools) count differing rows."""
    ka = a[keys[0]].astype(np.int64) * 1000 + a[keys[1]] if len(keys) == 2 else a[keys[0]].astype(np.int64)
    kb = b[keys[0]].astype(np.int64) * 1000 + b[keys[1]] if len(keys) == 2 else b[keys[0]].astype(np.int64)
    common, ia, ib = np.intersect1d(ka, kb, return_indices=True)
    res = {}
    for c in sorted(set(a) & set(b)):
        if c in keys or a[c].ndim != 1 or len(a[c]) != len(ka) or len(b[c]) != len(kb):
            continue
        x, y = a[c][ia], b[c][ib]
        if x.dtype.kind in 'iub':
            res[c] = {'differ': int(np.sum(x != y))}
            continue
        if x.dtype.kind == 'c':
            x, y = np.abs(x), np.abs(y)
        x, y = x.astype(np.float64), y.astype(np.float64)
        fin = np.isfinite(x) & np.isfinite(y)
        d = (x - y)[fin]
        res[c] = {'rms': float(np.sqrt(np.mean(d ** 2))) if d.size else 0.0,
                  'max': float(np.max(np.abs(d))) if d.size else 0.0,
                  'maxRel': float(np.max(np.abs(d) / np.maximum(np.abs(x[fin]), 1e-12))) if d.size else 0.0,
                  'finiteDiffer': int(np.sum(np.isfinite(x) != np.isfinite(y)))}
    return res, len(ka) - len(common), len(kb) - len(common)


def residualRatios(cols, ref, bound=3.0):
    """Criterion (b) of the format: per continuous column the rms residual of cols (a packing against the unpacked
    particles, recordColumns) over that of ref (the nominal packing computed in memory against the same); the columns
    above bound, and those with a residual where ref has none; discrete columns: rows differing in each."""
    ratio, over, newRes, disc = {}, [], [], {}
    for c, x in cols.items():
        r = ref.get(c)
        if r is None:
            continue
        if 'differ' in x:
            disc[c] = (x['differ'], r['differ'])
            continue
        if r['rms'] > 0:
            ratio[c] = x['rms'] / r['rms']
            if ratio[c] > bound:
                over.append(c)
        elif x['rms'] > 0:
            newRes.append(c)
    worst = max(ratio, key=ratio.get) if ratio else None
    return {'columns': len(ratio), 'worst': worst, 'worstRatio': ratio.get(worst), 'over': over,
            'residualWhereRefNone': newRes,
            'discreteDiffer': {c: v for c, v in disc.items() if v[0] or v[1]}}


# ---- truth after the shower

def p4s(ev, role, side):
    return sio.truth(ev, role, side)


def truthSums(ev):
    """Per side: the largest |W_last - fermion - antifermion| and |top - b_decay - W_decay| over (E, p) components
    relative to the energy, per event (arrays); and per W decay (topMinusBW_lep, _had) the largest component of
    top - (b_decay + W_decay) in GeV (the dipole check; tools/topstar.py of helicity_after_shower.md)."""
    out, lep = {}, {}
    for s in (0, 1):
        W, f, fb = (p4s(ev, r, s) for r in ('W_last', 'fermion', 'antifermion'))
        t, b, w = (p4s(ev, r, s) for r in ('top', 'b_decay', 'W_decay'))
        out['W%d' % s] = np.abs(W - f - fb).max(axis=0) / W[0]
        out['top%d' % s] = np.abs(t - b - w).max(axis=0) / t[0]
        out['topMinusBW%d' % s] = np.abs(t - b - w).max(axis=0)
        t_ = sio.objects(ev, 'Truth')
        fid = ak.to_numpy(ak.firsts(t_.pdgId[(t_.role == sio.ROLES['fermion']) & (t_.top == s)]))
        lep[s] = np.abs(fid) >= 11
    out['topMinusBW_lep'] = np.where(lep[0], out['topMinusBW0'], out['topMinusBW1'])
    out['topMinusBW_had'] = np.where(lep[0], out['topMinusBW1'], out['topMinusBW0'])
    return out


def dipoleCheck(sums, above=(0.2, 0.5)):
    """Herwig dipole: per W decay (lep, had) the fraction of sides whose top - (b_decay + W_decay) has a component
    above 1 GeV must lie within `above` (0.29-0.42 on four correct samples; the angular-ordered reading 0.09 and 0.14).
    The median is reported, not tested: in about half of the sides the residual is a shift along the b axis in the top
    frame, so the median sits at that transition (0.03-0.52 GeV on correct samples)."""
    out = {}
    for k in ('lep', 'had'):
        x = sums['topMinusBW_' + k]
        med, frac = float(np.median(x)), float((x > 1.0).mean())
        out[k] = {'median': med, 'above1GeV': frac, 'pass': above[0] <= frac <= above[1]}
    out['pass'] = out['lep']['pass'] and out['had']['pass']
    return out


def guard(ev, parsed):
    """Event by event, writer truth (ii) against the independent HepMC reader (hepmcTruth.read) on the same file,
    paired by the LHE id (HepMC event numbers of EventNumbering LHE): per role and side the largest relative
    difference of (E, p) and the counts of events unpaired or with other pdgIds."""
    ids = sio.eventIds(ev)
    common, ia, ib = np.intersect1d(ids, parsed['event'], return_indices=True)
    out = {'writer': len(ids), 'parser': len(parsed['event']), 'paired': len(common)}
    sub = ev[ia]
    t = sio.objects(sub, 'Truth')
    for role, code in sio.ROLES.items():
        for s in (0, 1):
            key = '%s_%d' % (role, s)
            sel = t[(t.role == code) & (t.top == s)]
            have = ak.to_numpy(ak.num(sel) == 1)
            pid = np.zeros(len(sub), np.int64)
            P = np.full((4, len(sub)), np.nan)
            pid[have] = ak.to_numpy(ak.flatten(sel[have].pdgId))
            for i, c in enumerate(('E', 'px', 'py', 'pz')):
                P[i, have] = ak.to_numpy(ak.flatten(sel[have][c]))
            Q = np.stack([parsed['%s_%s' % (key, c)][ib] for c in ('E', 'px', 'py', 'pz')])
            both = have & np.isfinite(Q[0])
            rel = np.abs(P - Q)[:, both].max(axis=0) / np.abs(Q[0, both]) if both.any() else np.zeros(0)
            out[key] = {'missingWriter': int((~have & np.isfinite(Q[0])).sum()),
                        'missingParser': int((have & ~np.isfinite(Q[0])).sum()),
                        'pdgIdDiffer': int((pid[both] != parsed[key + '_id'][ib][both]).sum()),
                        'maxRel': float(rel.max()) if rel.size else 0.0,
                        'over1e-4': int((rel > 1e-4).sum())}
    return out


def hardLevel(ev):
    """Truth level (i) from the stored LHE lines: per side (0 top, 1 antitop) the W and its fermion (pdgId > 0) and
    antifermion as (4, n) arrays, and the top and b."""
    h = sio.objects(ev, 'Hard')
    out = {}
    for s, sign in ((0, 1), (1, -1)):
        def pick(mask):
            sel = h[mask]
            if not ak.all(ak.num(sel) == 1):
                raise ValueError('hard process without exactly one such line')
            return np.stack([ak.to_numpy(ak.flatten(sel[c])).astype(np.float64) for c in ('E', 'px', 'py', 'pz')]), \
                ak.to_numpy(ak.flatten(sel.pdgId))
        idx = ak.local_index(h.pdgId)
        wIdx = ak.firsts(idx[h.pdgId == 24 * sign])
        out['W%d' % s], _ = pick(h.pdgId == 24 * sign)
        out['top%d' % s], _ = pick(h.pdgId == 6 * sign)
        out['b%d' % s], _ = pick(h.pdgId == 5 * sign)
        kids = h.mother == wIdx
        out['f%d' % s], out['fid%d' % s] = pick(kids & (h.pdgId > 0))
        out['fb%d' % s], out['fbid%d' % s] = pick(kids & (h.pdgId < 0))
    return out


def cosThetaStar(W, f, top):
    """cos theta* of the fermion in the W rest frame, z along the W in the top rest frame (Lorentz invariant)."""
    th, _ = spin.helicityAnglesP4(W, f, top)
    return np.cos(th)


def softEvents(ev, dm2=8.2):
    """Per side: |cos theta*(ii) - cos theta*(i)| (helicity frame in the top rest frame, the fermion) for the soft
    events, whose b plus decay radiation (top - W, level ii, as helicity_after_shower.md) has m_bX^2 - m_b(i)^2 below
    dm2 GeV^2, m_b(i) the hard-process b mass (8.2 is m_bX < 5.5 GeV for the 4.7-GeV b of the templates); whether
    each such side's W decays hadronically (had<side>); the indices of those events (index<side>); and the soft
    fraction."""
    hard = hardLevel(ev)
    out = {}
    for s in (0, 1):
        t, w = p4s(ev, 'top', s), p4s(ev, 'W_last', s)
        bx, b1 = t - w, hard['b%d' % s]
        m2 = bx[0] ** 2 - (bx[1:] ** 2).sum(axis=0)
        soft = m2 - (b1[0] ** 2 - (b1[1:] ** 2).sum(axis=0)) < dm2
        c2 = cosThetaStar(w, p4s(ev, 'fermion', s), t)
        c1 = cosThetaStar(hard['W%d' % s], hard['f%d' % s], hard['top%d' % s])
        out['dcos%d' % s] = np.abs(c2 - c1)[soft]
        out['had%d' % s] = (np.abs(hard['fid%d' % s]) < 11)[soft]
        out['index%d' % s] = np.flatnonzero(soft)
        out['softFraction%d' % s] = float(soft.mean())
    return out


def boost(P, beta):
    return spin.boost(P, beta)


def wTurn(ev):
    """Per side: the angle (rad) between the W directions at the decay (W_decay) and its last copy (W_last), both in
    the rest frame of the top (level ii)."""
    out = {}
    for s in (0, 1):
        t = p4s(ev, 'top', s)
        b = t[1:] / t[0]
        a, c = boost(p4s(ev, 'W_decay', s), b)[1:], boost(p4s(ev, 'W_last', s), b)[1:]
        cosang = (a * c).sum(axis=0) / np.linalg.norm(a, axis=0) / np.linalg.norm(c, axis=0)
        out['angle%d' % s] = np.arccos(np.clip(cosang, -1, 1))
    return out


def leptonMatch(ev, dr=0.4):
    """Fraction of events whose truth charged lepton (level ii) has no final-state lepton of the same pdgId within
    dr, and the count of events with a truth lepton."""
    parts = sio.particles(ev)
    miss, n = [], 0
    for s in (0, 1):
        for role in ('fermion', 'antifermion'):
            t = sio.objects(ev, 'Truth')
            sel = t[(t.role == sio.ROLES[role]) & (t.top == s)]
            lep = ak.firsts(sel[(abs(sel.pdgId) == 11) | (abs(sel.pdgId) == 13)])
            has = ak.to_numpy(~ak.is_none(lep))
            if not has.any():
                continue
            l = lep[has]
            px, py, pz = (ak.to_numpy(l[c]).astype(np.float64) for c in ('px', 'py', 'pz'))
            pt, eta, phi = sio.ptEtaPhi(px, py, pz)
            fs = parts[has]
            same = fs[fs.pdgId == ak.Array(ak.to_numpy(l.pdgId))]
            d = kinematics.deltaR(same.eta, same.phi, eta, phi)
            ok = ak.to_numpy(ak.fill_none(ak.min(d, axis=1), 99.0)) < dr
            miss.append(~ok)
            n += int(has.sum())
    m = np.concatenate(miss) if miss else np.zeros(0, bool)
    return {'leptons': n, 'outside': int(m.sum()), 'fraction': float(m.mean()) if m.size else 0.0}


def labelChecks(ev, dr=0.05):
    """Part_system labels against answers known from the truth record: the final-state lepton of the truth flavour
    closest to the truth charged lepton (within dr) carries lepW; the decay products of b hadrons (fromB flag) carry
    bTop in the fraction 2 / (b hadrons per event, BHad) that the two top-decay b quarks make (the rest come from
    g -> b b-bar). Also the mean number of final-state particles per event with each system bit and with none."""
    parts = sio.particles(ev)
    lep = []
    t = sio.objects(ev, 'Truth')
    for role in ('fermion', 'antifermion'):
        sel = t[t.role == sio.ROLES[role]]
        l = ak.firsts(sel[(abs(sel.pdgId) == 11) | (abs(sel.pdgId) == 13)])
        has = ak.to_numpy(~ak.is_none(l))
        if not has.any():
            continue
        l = l[has]
        pt, eta, phi = sio.ptEtaPhi(*(ak.to_numpy(l[c]).astype(np.float64) for c in ('px', 'py', 'pz')))
        fs = parts[has]
        same = fs[fs.pdgId == ak.Array(ak.to_numpy(l.pdgId))]
        d = kinematics.deltaR(same.eta, same.phi, eta, phi)
        k = ak.argmin(d, axis=1, keepdims=True)
        dmin, best = ak.firsts(d[k]), ak.firsts(same.system[k])
        ok = ak.to_numpy(ak.fill_none(dmin, 99.0)) < dr
        lep.append(ak.to_numpy(best)[ok])
    lep = np.concatenate(lep) if lep else np.zeros(0, int)
    sysAll = ak.to_numpy(ak.flatten(parts.system)).astype(int)
    fromB = (ak.to_numpy(ak.flatten(parts.flags)).astype(int) & sio.FLAGS['fromB']) > 0
    n = len(ev)
    return {'leptons': int(lep.size), 'leptonLepW': float(((lep & sio.SYSTEMS['lepW']) > 0).mean()) if lep.size else None,
            'fromB': int(fromB.sum()),
            'fromBbTop': float(((sysAll[fromB] & sio.SYSTEMS['bTop']) > 0).mean()) if fromB.any() else None,
            'fromBbTopExpected': float(2 / ak.mean(ak.num(ev.BHad_pdgId))),
            'perEvent': {k: float(((sysAll & b) > 0).sum() / n) for k, b in sio.SYSTEMS.items()},
            'noneperEvent': float((sysAll == 0).sum() / n)}


# ---- species and flags

def species(ev, minPerEvent=1e-3):
    """{|pdgId|: mean count per event} of the final-state particles at least minPerEvent per event."""
    pid = np.abs(np.concatenate([ak.to_numpy(ak.flatten(ev.Part_pdgId)), ak.to_numpy(ak.flatten(ev.Fwd_pdgId))]))
    u, c = np.unique(pid, return_counts=True)
    rate = c / len(ev)
    return {int(k): float(r) for k, r in zip(u, rate) if r >= minPerEvent}


def momentumFlag(ev, gev=1.0):
    imb = ak.to_numpy(ev.momImbalance)
    return {'events': len(imb), 'flagged': int((imb > gev).sum()), 'fraction': float((imb > gev).mean())}


# ---- colour flow of the top pair (validation V5 of the colour-singlet pair, run with MPI and colour reconnection off)

def bChains(ev):
    """Pythia, files written with --partons: per event and top side (0 the top's b, 1 the antitop's b-bar) the colour
    chain (string, colour reconnection off) that the top-decay b quark at the end of its shower (Truth b_last,
    matched in Parton_ by momentum) ends in, followed through Parton_col/acol to its endpoint. Returns arrays (n, 2):
    found (the b_last parton found), withOther (the chain contains the other side's b_last: one string for both),
    remnant (it contains a beam-remnant parton, status 63)."""
    n = len(ev)
    found, other, remnant = np.zeros((n, 2), bool), np.zeros((n, 2), bool), np.zeros((n, 2), bool)
    bl = [sio.truth(ev, 'b_last', s) for s in (0, 1)]
    cols = [ak.to_list(ev['Parton_' + c]) for c in ('pdgId', 'status', 'col', 'acol', 'px', 'py', 'pz')]
    for i in range(n):
        pid, st, col, acol, px, py, pz = (c[i] for c in cols)
        idx = []
        for s in (0, 1):
            d = [abs(px[k] - bl[s][1, i]) + abs(py[k] - bl[s][2, i]) + abs(pz[k] - bl[s][3, i])
                 if pid[k] == (5 if s == 0 else -5) else np.inf for k in range(len(pid))]
            k = int(np.argmin(d)) if d else -1
            idx.append(k if k >= 0 and d[k] < 1e-3 * max(1.0, bl[s][0, i]) else -1)
        byAcol = {acol[k]: k for k in range(len(pid)) if acol[k] > 0}
        byCol = {col[k]: k for k in range(len(pid)) if col[k] > 0}
        for s, k in enumerate(idx):
            if k < 0:
                continue
            found[i, s] = True
            chain, j = {k}, k
            # the b carries colour: follow col -> the parton with that acol; the b-bar: acol -> col
            while True:
                tag = col[j] if s == 0 else acol[j]
                j = (byAcol if s == 0 else byCol).get(tag, -1) if tag > 0 else -1
                if j < 0 or j in chain:
                    break
                chain.add(j)
            other[i, s] = idx[1 - s] in chain
            remnant[i, s] = any(abs(st[x]) == 63 for x in chain)
    return found, other, remnant


def hardColourPartners(path):
    """Herwig: per HepMC2 event (number, the LHE id with EventNumbering LHE) the colour partner of the top and of the
    antitop at the hard vertex, from the HepMC colour flows (flow 1 colour, 2 anticolour; one code per colour line):
    'pair' when the top's colour line is the antitop's anticolour line (singlet), 'initial' when it is the line of an
    incoming parton (octet), else 'other'. Returns {event: (top, antitop)}."""
    out, ev = {}, None
    parts, endv = {}, {}

    def finish():
        if ev is None:
            return
        tops = [b for b, (pid, _, pv) in parts.items() if abs(pid) == 6 and
                not any(abs(parts[x][0]) == 6 for x in endv.get(pv, []))]
        res = {}
        for b in tops:
            pid, fl, pv = parts[b]
            inc = endv.get(pv, [])
            mine = fl.get(1) if pid > 0 else fl.get(2)
            other = [x for x in tops if parts[x][0] == -pid]
            if other and mine is not None and parts[other[0]][1].get(2 if pid > 0 else 1) == mine:
                res[pid] = 'pair'
            elif mine is not None and any(parts[x][1].get(1 if pid > 0 else 2) == mine for x in inc):
                res[pid] = 'initial'
            else:
                res[pid] = 'other'
        out[ev] = (res.get(6, 'none'), res.get(-6, 'none'))

    vert, orphans = 0, 0
    with open(path) as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            if t[0] == 'E':
                finish()
                ev, parts, endv = int(t[1]), {}, {}
            elif t[0] == 'V':
                vert, orphans = int(t[1]), int(t[7])
            elif t[0] == 'P':
                n = int(t[12])
                fl = {int(t[13 + 2 * k]): int(t[14 + 2 * k]) for k in range(n)}
                parts[int(t[1])] = (int(t[2]), fl, 0 if orphans > 0 else vert)   # orphans: incoming, no production
                orphans -= orphans > 0
                endv.setdefault(int(t[11]), []).append(int(t[1]))
    finish()
    return out


# ---- per-event seeding (vpolgen --seed-replica)

def identicalEvents(a, b, prefixes=('Part_', 'Fwd_', 'Truth_')):
    """Events of two files compared per LHE id: (ids in both, per id True where every Part_, Fwd_ and Truth_ array is
    identical, ids only in a, ids only in b)."""
    ia, ib = sio.eventIds(a), sio.eventIds(b)
    common, ka, kb = np.intersect1d(ia, ib, return_indices=True)
    same = np.ones(len(common), bool)
    for f in a.fields:
        if not f.startswith(prefixes) or f.startswith('n'):
            continue
        x, y = a[f][ka], b[f][kb]
        n = ak.num(x) == ak.num(y)
        same &= ak.to_numpy(n)
        eq = ak.all(x[n] == y[n], axis=1)
        same[ak.to_numpy(n)] &= ak.to_numpy(eq)
    return common, same, np.setdiff1d(ia, ib), np.setdiff1d(ib, ia)


# ---- the probe of the weight checks

CHARGED = {11, 13, 211, 321, 2212, 3112, 3222, 3312, 3334}
# f0(1370) and Sigma_b0: each seen once undecayed in 200k events (t1P2, t1P3)
NEUTRAL = {12, 14, 16, 22, 130, 310, 2112, 3122, 3322, 10221, 5212}


def wConeCharged(ev, dr=0.8):
    """Per event the number of charged final-state particles within dr of the hadronic W (truth level (ii), last copy;
    the side whose fermion is a quark), the probe `nch` of answers_pythia.md (wtest.py wCone)."""
    parts = sio.particles(ev)
    pid = np.abs(ak.to_numpy(ak.flatten(parts.pdgId)))
    unknown = set(np.unique(pid)) - CHARGED - NEUTRAL
    if unknown:
        raise ValueError('final-state species of unknown charge: %s' % sorted(unknown))
    t = sio.objects(ev, 'Truth')
    f = t[t.role == sio.ROLES['fermion']]
    if not ak.all(ak.sum(abs(f.pdgId) <= 5, axis=1) == 1):
        raise ValueError('events without exactly one hadronic W')
    hadTop = ak.firsts(f.top[abs(f.pdgId) <= 5])
    w = ak.firsts(t[(t.role == sio.ROLES['W_last']) & (t.top == hadTop)])
    _, weta, wphi = sio.ptEtaPhi(*(ak.to_numpy(w[c]).astype(np.float64) for c in ('px', 'py', 'pz')))
    isCh = ak.unflatten(np.isin(pid, list(CHARGED)), ak.num(parts.pdgId))
    charged = parts[isCh]
    d = kinematics.deltaR(charged.eta, charged.phi, weta, wphi)
    return ak.to_numpy(ak.sum(d < dr, axis=1))


# ---- pairing: the stored LHE ids against the LHE file, and the lost events

def idCheck(ev, lhe, tol=1e-3):
    """Events whose stored id (lheChunk, lheIndex) names an LHE event (lheTruth.read of the stamped file: lheChunk,
    lheEvent) whose top 3-momentum differs from the stored hard-process top (Hard_, pdgId 6) by more than
    tol (1 + |p|) GeV (float32 storage); events whose id is not in the file; repeated ids."""
    from lheChain import eventId
    ids = sio.eventIds(ev)
    lid = eventId(lhe['lheChunk'], lhe['lheEvent'])
    order = np.argsort(lid)
    pos = np.minimum(np.searchsorted(lid[order], ids), len(lid) - 1)
    found = lid[order][pos] == ids
    row = order[pos]
    pos6 = lhe['Wh_id'] > 0
    lp = np.stack([np.where(pos6, lhe['th_' + c], lhe['tl_' + c]) for c in ('px', 'py', 'pz')])[:, row]
    sel = ev.Hard_pdgId == 6
    if not ak.all(ak.sum(sel, axis=1) == 1):
        raise ValueError('events without exactly one hard top')
    sp = np.stack([ak.to_numpy(ak.flatten(ev['Hard_' + c][sel])).astype(np.float64) for c in ('px', 'py', 'pz')])
    d = np.abs(sp - lp).max(axis=0)
    bad = found & (d > tol * (1 + np.sqrt((sp ** 2).sum(axis=0))))
    return {'events': len(ids), 'notInLhe': int((~found).sum()), 'mismatch': int(bad.sum()),
            'repeated': int(len(ids) - len(np.unique(ids)))}


def lostCheck(meta, lheEvents=None):
    """LHE events read minus the events written and the losses the writer counted (passed over, failed, timed out),
    summed over the segments of a file (positions are ordinals in each segment's LHE file); nonzero means events lost
    without a count. With lheEvents, the number of events of the LHE input of the job: 'missing', the events of the
    input neither written nor counted, which also catches the events a segment never reached (a Herwig run that ended
    early, up to 10 events before the end of the file, which the job's resume accepts as done)."""
    tot = {k: int(sum(m[k] for m in meta)) for k in ('nEvents', 'lhePassed', 'nFailed', 'timeout')}
    read = int(sum(m['lheLastPos'] + 1 for m in meta))
    out = dict(tot, segments=len(meta), read=read, unaccounted=read - sum(tot.values()))
    if lheEvents is not None:
        out.update(lheEvents=int(lheEvents), missing=int(lheEvents) - sum(tot.values()))
    return out
