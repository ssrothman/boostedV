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


def p4(d, name):
    """(4, n) array (E, px, py, pz) of part `name`."""
    return np.stack([d['%s_%s' % (name, c)] for c in ('E', 'px', 'py', 'pz')])


def match(lhe, tt, tol=2e-3):
    """Indices (iLhe, iTT) pairing LHE events with vpolio.ttRecords rows of the same events: the hadronic- and
    leptonic-W masses, which shower recoil (a Lorentz transformation of the boson) leaves unchanged, agree within `tol`
    GeV (the records store float32). Pairs that are not unique are dropped."""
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
