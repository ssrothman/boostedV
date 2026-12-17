"""Hard-process (LHE) truth of tt l+jets samples: four-vectors of the hadronic and leptonic W, their fermions and the
tops, as written by MadGraph, before any shower recoil.

Environment: coffea container or mambaforge dev (numpy, bvana). Usage:
    python3 lheTruth.py <out.npz> <chunk_0.lhe.gz> [<chunk_1.lhe.gz> ...]
The chunks are read in the order given; 'lheIndex' counts events over that concatenation (the order in which vpolgen
showers them). Events without exactly one hadronic and one leptonic W (and two tops) are skipped. Output keys
'<P>_<c>' for P in Wh, Wl, th, tl, Wh_f, Wl_f (f = the fermion, pdgId > 0) and c in E, px, py, pz; 'Wh_id', 'Wl_id',
'weight', 'lheIndex', 'alphas', 'in1_id', 'in2_id' (the incoming partons, the first along +z), the colour flow
'flowA' (the top carries the colour of the incoming parton moving along +z) and 'singlet' (the top's colour is the
antitop's anticolour); for events with an LHEF
<rwgt> block (vibegraph, MadGraph reweighting), 'rw_<id>' = the weight of hypothesis <id> over the event weight; for
files of the production LHE pass (lheChain.py, a '#lheid C I G K M' line per event), 'lheChunk', 'lheEvent', 'lheGroup',
'lheCopy', 'lheNcopies'.
"""
import gzip
import sys

import numpy as np

PARTS = ('Wh', 'Wl', 'th', 'tl', 'Wh_f', 'Wl_f')


def parseEvent(lines):
    """{name: (id, (E, px, py, pz))} for one LHE event block, or None if it is not tt l+jets."""
    head = lines[0].split()
    rows = [line.split() for line in lines[1:1 + int(head[0])]]
    pid = [int(r[0]) for r in rows]
    mother = [int(r[2]) - 1 for r in rows]
    mom = [(float(r[9]), float(r[6]), float(r[7]), float(r[8])) for r in rows]
    out, tops = {}, {}
    for i, p in enumerate(pid):
        if abs(p) == 6:
            tops[np.sign(p)] = i
        if abs(p) != 24:
            continue
        kids = [j for j in range(len(pid)) if mother[j] == i]
        if len(kids) != 2:
            return None
        f = kids[0] if pid[kids[0]] > 0 else kids[1]
        tag = 'Wh' if abs(pid[f]) <= 5 else 'Wl'
        if tag in out:
            return None
        out[tag] = (p, mom[i])
        out[tag + '_f'] = (pid[f], mom[f])
    if set(out) != set(('Wh', 'Wl', 'Wh_f', 'Wl_f')) or set(tops) != {1, -1}:
        return None
    sh = np.sign(out['Wh'][0])
    out['th'] = (6 * sh, mom[tops[sh]])
    out['tl'] = (-6 * sh, mom[tops[-sh]])
    out['in'] = [p for p, r in zip(pid, rows) if r[1] == '-1']
    out['alphas'] = float(head[5])
    inc = [r for r in rows if r[1] == '-1']
    plus = max(inc, key=lambda r: float(r[8]))
    t, tb = rows[tops[1]], rows[tops[-1]]
    out['flowA'] = int(t[4] == plus[4])
    out['singlet'] = int(t[4] == tb[5])
    return out, float(head[2])


def read(files):
    cols = {'%s_%s' % (p, c): [] for p in PARTS for c in ('E', 'px', 'py', 'pz')}
    cols.update(Wh_id=[], Wl_id=[], weight=[], lheIndex=[], in1_id=[], in2_id=[], alphas=[], flowA=[], singlet=[])
    n, rw, lheid = 0, {}, []
    for fn in files:
        block = None
        for line in gzip.open(fn, 'rt'):
            # the production LHE pass writes a '<event num>' line inside the event
            if block is None and line.startswith('<event'):
                block = []
                continue
            if line.startswith('</event>'):
                res = parseEvent([x for x in block if x.strip() and not x.lstrip().startswith(('#', '<'))])
                if res is not None:
                    ev, w = res
                    for p in PARTS:
                        for c, v in zip(('E', 'px', 'py', 'pz'), ev[p][1]):
                            cols['%s_%s' % (p, c)].append(v)
                    cols['Wh_id'].append(ev['Wh'][0])
                    cols['Wl_id'].append(ev['Wl'][0])
                    cols['in1_id'].append(ev['in'][0])
                    cols['in2_id'].append(ev['in'][1])
                    cols['alphas'].append(ev['alphas'])
                    cols['flowA'].append(ev['flowA'])
                    cols['singlet'].append(ev['singlet'])
                    cols['weight'].append(w)
                    cols['lheIndex'].append(n)
                    lheid.append([x.split()[1:] for x in block if x.startswith('#lheid')])
                    for x in block:
                        x = x.lstrip()  # MadSpin indents the weight lines
                        if x.startswith('<wgt'):
                            rw.setdefault(x.split("'")[1], []).append(float(x.split('>')[1].split('<')[0]) / w)
                n += 1
                block = None
                continue
            if block is not None:
                block.append(line)
    cols.update(('rw_' + k, np.array(v, dtype=np.float32)) for k, v in rw.items())
    if any(lheid):
        if not all(len(x) == 1 for x in lheid):
            raise ValueError('%d events without exactly one #lheid line' % sum(len(x) != 1 for x in lheid))
        c, i, g, k, m = np.array([x[0] for x in lheid], dtype=np.int64).T
        cols.update(lheChunk=c, lheEvent=i, lheGroup=g, lheCopy=k, lheNcopies=m)
    return {k: np.array(v) for k, v in cols.items()}


def fromLhePass(L):
    """From a WP4 LHE-pass record (wp4Lhe.py: flat particle arrays, mother = index among the stored particles of the
    event): the PARTS four-vectors '<P>_<c>' of read(), 'Wh_id', 'Wl_id', the fermion ids 'Wh_fid', 'Wl_fid', 'weight'
    (genWeight), 'lheIndex' (the row in the record), run, lumi, event; events without exactly one hadronic and one
    leptonic W (tau included) and two tops are dropped. No incoming partons, alphas or colour flow."""
    n = L['n'].astype(np.int64)
    off = np.concatenate([[0], np.cumsum(n)])
    ev = np.repeat(np.arange(len(n)), n)
    pid, mom = L['pdgId'].astype(np.int64), L['mother'].astype(np.int64)
    gm = np.where(mom >= 0, off[ev] + mom, -1)                      # global index of the mother
    P = np.stack([L[c].astype(np.float64) for c in ('E', 'px', 'py', 'pz')])
    out, ok = {}, np.ones(len(n), bool)

    def one(mask):
        """Global index of the single particle per event satisfying mask (-1 and ok = False otherwise)."""
        cnt = np.bincount(ev[mask], minlength=len(n))
        idx = np.full(len(n), -1)
        idx[ev[mask]] = np.flatnonzero(mask)
        return idx, cnt == 1
    momId = np.where(gm >= 0, pid[np.maximum(gm, 0)], 0)
    for tag, quark in (('Wh', True), ('Wl', False)):
        fMask = (pid > 0) & (np.abs(momId) == 24) & ((pid <= 5) == quark)
        f, okf = one(fMask)
        W = np.where(okf, gm[np.maximum(f, 0)], -1)
        ok &= okf & (W >= 0)
        out[tag], out[tag + '_f'] = W, f
    top = {}
    for sign in (1, -1):
        top[sign], okt = one(pid == 6 * sign)
        ok &= okt
    sh = np.sign(pid[np.maximum(out['Wh'], 0)])
    out['th'] = np.where(sh > 0, top[1], top[-1])
    out['tl'] = np.where(sh > 0, top[-1], top[1])
    keep = np.flatnonzero(ok)
    d = {}
    for name in PARTS:
        g = out[name][keep]
        for k, c in enumerate(('E', 'px', 'py', 'pz')):
            d['%s_%s' % (name, c)] = P[k, g]
    d['Wh_id'], d['Wl_id'] = pid[out['Wh'][keep]], pid[out['Wl'][keep]]
    d['Wh_fid'], d['Wl_fid'] = pid[out['Wh_f'][keep]], pid[out['Wl_f'][keep]]
    d['weight'] = L['genWeight'][keep].astype(np.float64)
    d['lheIndex'] = keep
    for k in ('run', 'lumi', 'event'):
        d[k] = L[k][keep]
    return d


def p4(d, name):
    """(4, n) array (E, px, py, pz) of part `name`."""
    return np.stack([d['%s_%s' % (name, c)] for c in ('E', 'px', 'py', 'pz')])


MASS_TOL = 1e-4   # GeV: an LHE W mass against its float32 copy in the shower records


def wMasses(lhe):
    """(hadronic-W, leptonic-W) masses of the LHE rows."""
    m = lambda P: np.sqrt(np.maximum(P[0] ** 2 - (P[1:] ** 2).sum(axis=0), 0))  # noqa: E731
    return m(p4(lhe, 'Wh')), m(p4(lhe, 'Wl'))


def eventIds(lhe):
    """LHE id (lheChain.eventId of the #lheid chunk and index) of each row of a record of read()."""
    from lheChain import eventId
    if 'lheChunk' not in lhe or 'lheEvent' not in lhe:
        raise ValueError('LHE record without #lheid columns (lheChunk, lheEvent)')
    return eventId(lhe['lheChunk'], lhe['lheEvent'])


def massCheck(lhe, tt, iL, iT, tol=MASS_TOL):
    """Raises ValueError unless every pair (iL, iT) has both W masses equal within tol GeV: shower recoil is a Lorentz
    transformation of each W, so a pair of different events fails."""
    mh, ml = wMasses(lhe)
    bad = (np.abs(mh[iL] - tt['Wh_mass'][iT]) > tol) | (np.abs(ml[iL] - tt['Wl_mass'][iT]) > tol)
    if bad.any():
        raise ValueError('%d of %d pairs with W masses that differ by more than %g GeV' % (bad.sum(), len(bad), tol))


def match(lhe, tt, tol=MASS_TOL):
    """Indices (iLhe, iTT) pairing every vpolio.ttRecords row with the LHE row of the same id (tt 'lheId' against
    eventIds(lhe)), iTT = 0..n-1; LHE rows without a shower row (passed over by Herwig, failed, not tt l+jets after the
    shower) are left out. ValueError: ids missing on either side, a repeated id, a shower id absent from the LHE record
    (records of another chunk or sample), or a pair failing massCheck(tol)."""
    if 'lheId' not in tt:
        raise ValueError('shower records without lheId: use matchOrdered for records without LHE ids')
    lid, sid = eventIds(lhe), np.asarray(tt['lheId'], dtype=np.int64)
    for ids, side in ((lid, 'LHE'), (sid, 'shower')):
        if len(np.unique(ids)) != len(ids):
            raise ValueError('repeated ids in the %s records' % side)
    order = np.argsort(lid)
    pos = np.minimum(np.searchsorted(lid[order], sid), len(lid) - 1)
    missing = lid[order][pos] != sid
    if missing.any():
        raise ValueError('%d of %d shower ids not in the LHE record' % (missing.sum(), len(sid)))
    iL, iT = order[pos], np.arange(len(sid))
    massCheck(lhe, tt, iL, iT, tol)
    return iL, iT


def matchOrdered(lhe, tt, tol=MASS_TOL, window=1000, block=4096, maxJumps=1000):
    """match for records without LHE ids whose shower wrote the LHE events in their order, each at most once, in
    groups that may be concatenated in another order than the LHE chunks (the template productions): each tt row, in
    'event' order, is paired with the first unused LHE row (in 'lheIndex' order) within `window` rows after the
    previous pair whose two W masses agree within tol GeV, else with the only unused LHE row anywhere that agrees (the
    start of another group); the LHE rows passed over have no shower row. ValueError if 'event' or 'lheIndex' is not
    ascending, a row has no such partner or several, or more than maxJumps rows need the search anywhere (the order
    is not kept)."""
    if np.any(np.diff(tt['event']) <= 0) or np.any(np.diff(lhe['lheIndex']) <= 0):
        raise ValueError('tt events or LHE indices not ascending')
    mh, ml = wMasses(lhe)
    th, tl = np.asarray(tt['Wh_mass'], float), np.asarray(tt['Wl_mass'], float)
    agree = lambda a, b: (np.abs(mh[a] - th[b]) <= tol) & (np.abs(ml[a] - tl[b]) <= tol)  # noqa: E731
    nT, nL = len(th), len(mh)
    iL, used = np.empty(nT, np.int64), np.zeros(nL, bool)
    i, off, jumps = 0, 0, 0                         # tt row i is tried against LHE row i + off
    while i < nT:
        r = np.arange(i, min(nT, i + block, max(i, nL - off)))
        ok = agree(r + off, r) & ~used[r + off]
        n = len(r) if ok.all() else int(np.argmin(ok))
        iL[i:i + n] = r[:n] + off
        used[r[:n] + off] = True
        i += n
        if i == nT or (len(r) and n == len(r)):
            continue
        c = np.arange(i + off + 1, min(nL, i + off + 1 + window))
        hit = c[agree(c, i) & ~used[c]]
        if not len(hit):
            jumps += 1
            if jumps > maxJumps:
                raise ValueError('more than %d shower rows out of LHE order' % maxJumps)
            hit = np.flatnonzero(agree(np.arange(nL), i) & ~used)
            if len(hit) != 1:
                raise ValueError('shower row %d (event %d): %d unused LHE rows with its W masses' %
                                 (i, tt['event'][i], len(hit)))
        off = hit[0] - i
    return iL, np.arange(nT)


def join(lhe, tt):
    """The exact pairing of these records: match when either side carries LHE ids, else matchOrdered."""
    return match(lhe, tt) if 'lheId' in tt or 'lheChunk' in lhe else matchOrdered(lhe, tt)


def matchByMass(lhe, tt, tol=2e-3):
    """Legacy pairing of records whose events are neither identified nor in LHE order: the two W masses in cells of
    tol GeV, cells shared by several events dropped, which loses a share growing with the sample (28% of 4M events,
    most near the W peak). Use join where it applies."""
    def mass(P):
        return np.sqrt(np.maximum(P[0] ** 2 - (P[1:] ** 2).sum(axis=0), 0))
    key = lambda a, b: np.round(a / tol).astype(np.int64) * 10 ** 9 + np.round(b / tol).astype(np.int64)
    kL = key(mass(p4(lhe, 'Wh')), mass(p4(lhe, 'Wl')))
    kT = key(tt['Wh_mass'], tt['Wl_mass'])
    uL, cL = np.unique(kL, return_counts=True)
    uT, cT = np.unique(kT, return_counts=True)
    good = np.intersect1d(uL[cL == 1], uT[cT == 1])
    iL = np.flatnonzero(np.isin(kL, good))
    iT = np.flatnonzero(np.isin(kT, good))
    iL, iT = iL[np.argsort(kL[iL])], iT[np.argsort(kT[iT])]
    # a record whose own event fell across a rounding edge can land in the cell of another event: require agreement
    same = (np.abs(mass(p4(lhe, 'Wh'))[iL] - tt['Wh_mass'][iT]) < 1e-4) & \
        (np.abs(mass(p4(lhe, 'Wl'))[iL] - tt['Wl_mass'][iT]) < 1e-4)
    return iL[same], iT[same]


if __name__ == '__main__':
    np.savez_compressed(sys.argv[1], **read(sys.argv[2:]))
