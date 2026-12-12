"""Independent reader of the after-shower truth of tt events in HepMC2 ASCII files (Herwig), for the guard of plan 4.5:
the writer's truth level (ii) (gen/vpolhepmc.cc through HepMC3) must equal, event by event, what this parser finds
in the same file. Standard library and numpy only; it parses the text itself (orphan incoming particles of a vertex
have no production vertex).

Definition (truthDefinition of vpolhepmc's Meta): t = the top copy without a same-id child; at its end vertex b and
W; along both lineages together (step k + 1: the summed momenta out of the end vertex of the step-k particle, whose
single same-id particle is the next), the first step k >= 1 at which the pair sums to the t (1e-4 of its energy) gives
the b and W at the decay (Herwig's angular-ordered shower writes moved momenta on later copies or as the products of
the first branching), else step 0, the end-vertex particles themselves (dipole shower); W last = the end of the W's single-same-id-child chain; its end-vertex fermion
pair, moved by the same rule; b last = the end of the b's chain.

Environment: coffea container, mambaforge dev or LCG view (numpy).
Usage: python3 hepmcTruth.py <events.hepmc> <out.npz>
Output keys: 'event' (HepMC event number), '<role>_<side>_<c>' for role in top, b_decay, W_decay, W_last, fermion,
antifermion, b_last, side 0 (top) and 1 (antitop), c in id, E, px, py, pz (NaN and id 0 where missing).
"""
import sys

import numpy as np

ROLES = ('top', 'b_decay', 'W_decay', 'W_last', 'fermion', 'antifermion', 'b_last')


def parse(path):
    """Yields (event number, particles {barcode: (pid, (E, px, py, pz), endVertex)}, production vertex {barcode: v},
    outgoing particles {vertex: [barcodes]})."""
    ev, parts, prod, out, vert, orphans = None, {}, {}, {}, 0, 0
    with open(path) as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            if t[0] == 'E':
                if ev is not None:
                    yield ev, parts, prod, out
                ev, parts, prod, out = int(t[1]), {}, {}, {}
            elif t[0] == 'V':
                vert, orphans = int(t[1]), int(t[7])
            elif t[0] == 'P':
                bar, pid = int(t[1]), int(t[2])
                px, py, pz, e = (float(x) for x in t[3:7])
                parts[bar] = (pid, (e, px, py, pz), int(t[11]))
                if orphans > 0:          # an incoming particle without production vertex
                    orphans -= 1
                    prod[bar] = 0
                else:
                    prod[bar] = vert
                    out.setdefault(vert, []).append(bar)
    if ev is not None:
        yield ev, parts, prod, out


def truth(parts, out):
    """{(role, side): (pid, (E, px, py, pz))} of one event."""
    def child(b):
        same = [k for k in out.get(parts[b][2], []) if parts[k][0] == parts[b][0]] if parts[b][2] else []
        return same[0] if len(same) == 1 else None

    def last(b):
        for _ in range(10000):
            c = child(b)
            if c is None:
                return b
            b = c
        raise RuntimeError('same-id chain too long')

    def steps(b):
        """[(particle or None, (E, px, py, pz))] along the lineage of b: b itself, then per end vertex the sum of its
        outgoing momenta and its single same-id particle."""
        st = [(b, parts[b][1])]
        while b is not None and parts[b][2] and len(st) < 100:
            kids = out.get(parts[b][2], [])
            st.append((child(b), tuple(np.sum([parts[k][1] for k in kids], axis=0)) if kids else (0.0,) * 4))
            b = st[-1][0]
        return st

    def moved(m, a, b):
        sa, sb = steps(a), steps(b)
        for (pa, qa), (pb, qb) in list(zip(sa, sb))[1:]:
            if np.max(np.abs(np.add(qa, qb) - parts[m][1])) < 1e-4 * parts[m][1][0]:
                return (pa, qa), (pb, qb)
        return sa[0], sb[0]

    res = {}
    for bar, (pid, p, endv) in parts.items():
        if abs(pid) != 6 or endv == 0 or child(bar) is not None:
            continue
        side = 0 if pid > 0 else 1
        res[('top', side)] = (pid, p)
        kids = out.get(endv, [])
        b = [k for k in kids if abs(parts[k][0]) == 5]
        w = [k for k in kids if abs(parts[k][0]) == 24]
        if len(b) != 1 or len(w) != 1:
            continue
        (pb, qb), (pw, qw) = moved(bar, b[0], w[0])
        res[('b_decay', side)], res[('W_decay', side)] = (parts[b[0]][0], qb), (parts[w[0]][0], qw)
        wl = last(pw if pw is not None else w[0])
        res[('W_last', side)] = parts[wl][:2]
        f = out.get(parts[wl][2], []) if parts[wl][2] else []
        if len(f) == 2 and parts[f[0]][0] * parts[f[1]][0] < 0:
            fp, fm = (f[0], f[1]) if parts[f[0]][0] > 0 else (f[1], f[0])
            (_, qp), (_, qm) = moved(wl, fp, fm)
            res[('fermion', side)], res[('antifermion', side)] = (parts[fp][0], qp), (parts[fm][0], qm)
        res[('b_last', side)] = parts[last(pb if pb is not None else b[0])][:2]
    return res


def read(path):
    rows = []
    for ev, parts, prod, out in parse(path):
        rows.append((ev, truth(parts, out)))
    d = {'event': np.array([r[0] for r in rows], dtype=np.int64)}
    for role in ROLES:
        for side in (0, 1):
            key = '%s_%d' % (role, side)
            d[key + '_id'] = np.array([r[1].get((role, side), (0, None))[0] for r in rows], dtype=np.int64)
            for i, c in enumerate(('E', 'px', 'py', 'pz')):
                d['%s_%s' % (key, c)] = np.array([r[1][(role, side)][1][i] if (role, side) in r[1] else np.nan
                                                  for r in rows])
    return d


if __name__ == '__main__':
    np.savez_compressed(sys.argv[2], **read(sys.argv[1]))
