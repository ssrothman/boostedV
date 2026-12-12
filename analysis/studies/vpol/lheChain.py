"""LHE pass of the shower production (planning/Vpol_shower_production_plan.md 4.2, 4.3, 4.5): reads one vibegraph
file (one generation job = one LHE chunk), keeps the events whose hard-process hadronic W has pT above a cut, refuses
any top decay written b before W (Herwig 7.3 loses momentum on those), collapses each vibegraph copy group (an
overweight event written as M identical consecutive records, the 2nd..Mth flagged '#vibegraph copy K of M') into ONE
record whose weights (XWGTUP and every <wgt> of <rwgt>) are multiplied by M (<totfact> of <mgrwt>, the product of
the parton densities, is kept), and writes into every kept event its LHE id, in the format of
planning/shower_production/pilot_lhe.md ("Event-id format"):
    <event num> N </event num>          N = ID_STRIDE * chunk + index (ThePEG's EventNumbering LHE reads it)
    #lheid C I I 1 M                    chunk, index in the written file, (group = index, copy = 1), multiplicity M
directly after the particle lines. Sum w and sum w x over the file are unchanged by the collapse, and so is every
weight ratio of an event. The <init> block is rewritten for the written events (initBlock), and the provenance
(--provenance: 'key value' lines) goes into a header comment and the json. An earlier output of the pass that is not
collapsed (unit weights, with id lines) is accepted as input: its id lines are replaced; a collapsed file is refused.

Environment: LCG view or coffea container or mambaforge dev (numpy). Usage:
    python3 lheChain.py --order <file.lhe[.gz]> [...]       line order of the top decays (W first / b first)
    python3 lheChain.py --same <a.lhe[.gz]> <b.lhe[.gz]>     the events of two files identical (sameEvents)
    python3 lheChain.py <in.lhe[.gz]> <out.lhe.gz> --chunk C [--ptmin GEV] [--provenance FILE]
Outputs of the first form, beside <out>: <stem>_lhe.json (counts for the normalisation: records and copy groups read,
records represented and events written, the common input weight XWGTUP, the cross section sigma_pb = sum w / records
read, sum_w, sum_w2, N_eff = (sum w)^2 / sum w^2 and N_eff over the events written, the grid's integration sigma and
its error from the header, the provenance) and <stem>_ids.npz (per written event: index, ncopies, genIndex = position
of the group's first record in the input file; group = index, copy = 1).
"""
import argparse
import gzip
import json
import re
import shutil
import tempfile

import numpy as np

ID_STRIDE = 100000
COPY = re.compile(r'#vibegraph copy (\d+) of (\d+)')
WGT = re.compile(r"^(\s*<wgt id='[^']*'>\s*)(\S+)(\s*</wgt>.*)$", re.S)
INTEGRATION = re.compile(r'integration sigma\s+(\S+)\s+\+-\s+(\S+)\s+pb')
ID_LINES = ('<event num>', '#lheid')


def eventId(chunk, index):
    """The LHE id N of record `index` of chunk `chunk` (scalars or arrays; int32 for chunk <= 21473). With the group
    index G of lheTruth's 'lheGroup' in place of the record index it names the copy group, the bootstrap unit."""
    if np.any((np.asarray(index) < 0) | (np.asarray(index) >= ID_STRIDE)):
        raise ValueError('index outside [0, %d)' % ID_STRIDE)
    return ID_STRIDE * np.asarray(chunk, dtype=np.int64) + np.asarray(index, dtype=np.int64)


def openText(path, mode='rt'):
    return gzip.open(path, mode) if path.endswith('.gz') else open(path, mode)


def particles(block):
    """(pid, status, mother1, mother2 (0-based, -1 none), px, py, pz) of the particle lines of an event block (the
    lines between <event> and </event>), as an array of shape (NUP, 7)."""
    nup = int(block[0].split()[0])
    rows = [line.split() for line in block[1:1 + nup]]
    return np.array([(int(r[0]), int(r[1]), int(r[2]) - 1, int(r[3]) - 1, float(r[6]), float(r[7]), float(r[8]))
                     for r in rows])


def wFirst(p):
    """Per top line: True when its W daughter's line comes before its b daughter's."""
    out = []
    for t in np.flatnonzero(np.abs(p[:, 0]) == 6):
        kids = np.flatnonzero(p[:, 2] == t)
        w = kids[np.abs(p[kids, 0]) == 24]
        b = kids[np.abs(p[kids, 0]) == 5]
        if len(w) != 1 or len(b) != 1:
            raise ValueError('top on line %d without one W and one b daughter' % (t + 1))
        out.append(bool(w[0] < b[0]))
    return out


def hadronicWpt(p):
    """pT of the W whose two daughters are quarks; exactly one such W is required."""
    had = [i for i in np.flatnonzero(np.abs(p[:, 0]) == 24)
           if np.all((np.abs(p[p[:, 2] == i, 0]) >= 1) & (np.abs(p[p[:, 2] == i, 0]) <= 5))]
    if len(had) != 1:
        raise ValueError('%d hadronically decaying W bosons' % len(had))
    return float(np.hypot(p[had[0], 4], p[had[0], 5]))


def copyFlag(block):
    """(K, M) of a record flagged '#vibegraph copy K of M', else None."""
    for line in block:
        m = COPY.match(line.strip())
        if m:
            return int(m.group(1)), int(m.group(2))
    return None


def readBlocks(lines):
    """Splits LHE text lines into (head lines up to and including </init>, iterator of event blocks, tail lines).
    The head is returned at once; the blocks and then the tail list are produced lazily: the tail list is filled when
    the iterator is exhausted."""
    head, tail = [], []
    it = iter(lines)
    for line in it:
        head.append(line)
        if line.strip() == '</init>':
            break

    def blocks():
        block = None
        for line in it:
            s = line.strip()
            if block is None and s.startswith('<event'):
                block = []
            elif s == '</event>':
                yield block
                block = None
            elif block is not None:
                block.append(line)
            elif s:
                tail.append(line)
    return head, blocks(), tail


def copyGroups(blocks):
    """Yields lists of consecutive event blocks forming one vibegraph copy group (an unflagged record followed by its
    flagged copies 2..M); raises on an inconsistent flag sequence."""
    group = []
    for b in blocks:
        f = copyFlag(b)
        if f is None:
            if group:
                yield checked(group)
            group = [b]
        else:
            if not group or f[0] != len(group) + 1:
                raise ValueError('copy %d of %d does not follow %d records of its group' % (f[0], f[1], len(group)))
            group.append(b)
    if group:
        yield checked(group)


def checked(group):
    flags = [copyFlag(b) for b in group[1:]]
    if any(f[1] != len(group) for f in flags):
        raise ValueError('a copy group of %d records flagged as of %s' % (len(group), [f[1] for f in flags]))
    body = [[line.split() for line in b if not line.lstrip().startswith('#')] for b in group]
    if any(x != body[0] for x in body[1:]):
        raise ValueError('the records of a copy group differ')
    return group


def scaled(block, m):
    """The event block with XWGTUP and each <wgt> multiplied by m; m = 1 returns it unchanged."""
    if m == 1:
        return list(block)
    f = block[0].split()
    out = [' '.join(f[:2] + ['%+.10e' % (m * float(f[2]))] + f[3:]) + '\n']
    for line in block[1:]:
        x = WGT.match(line)
        out.append('%s%+.10e%s' % (x.group(1), m * float(x.group(2)), x.group(3)) if x else line)
    return out


def withId(block, chunk, index, m):
    nup = int(block[0].split()[0])
    return (block[:1 + nup] + ['<event num> %d </event num>\n' % eventId(chunk, index),
                               '#lheid %d %d %d 1 %d\n' % (chunk, index, index, m)] + block[1 + nup:])


def integration(head):
    """(sigma, error) in pb of the grid from vibegraph's header comment 'integration sigma S +- E pb', else (None,
    None)."""
    for line in head:
        m = INTEGRATION.search(line)
        if m:
            return float(m.group(1)), float(m.group(2))
    return None, None


def initBlock(head, procs, recordsIn, groupsIn, sigmaInt, provenance=None):
    """The head with each process line of <init> describing the written events of its IDPRUP: XSECUP = sum w / records
    read (the cross section after the filter), XERRUP = its error (copy groups as independent draws, a group not kept
    contributing 0, and the grid's relative integration error), XMAXUP = the largest weight written (0 0 0 without
    events). IDWTUP is set to -4: weighted events, used with their weights; their mean is not the cross section.
    procs: {IDPRUP: [sum w, sum w^2, max w]}; sigmaInt: (sigma, error) of integration() or (None, None); provenance:
    {key: value}, written as a comment before </header>."""
    out = list(head)
    k = next(i for i, line in enumerate(out) if line.strip() == '<init>') + 1
    beam = out[k].split()
    beam[8] = '-4'
    out[k] = ' '.join(beam) + '\n'
    rel = sigmaInt[1] / sigmaInt[0] if sigmaInt[0] else 0.0
    for i in range(k + 1, k + 1 + int(beam[9])):
        f = out[i].split()
        sw, sw2, mx = procs.get(int(f[3]), (0.0, 0.0, 0.0))
        x = sw / recordsIn if recordsIn else 0.0
        stat = np.sqrt(max(sw2 - sw * sw / groupsIn, 0.0)) / recordsIn if groupsIn else 0.0
        out[i] = '%.10e %.10e %.10e %s\n' % (x, np.hypot(stat, rel * x), mx, f[3])
    if provenance:
        h = next((i for i, line in enumerate(out) if line.strip() == '</header>'), None)
        if h is None:
            raise ValueError('no </header> for the provenance')
        out[h:h] = ['<!--\nlheChain provenance\n'] + ['%s %s\n' % kv for kv in provenance.items()] + ['-->\n']
    return out


def process(lines, write, chunk, ptmin=None, provenance=None):
    """Runs the pass over LHE text `lines`, calling write(text) for the output. Returns (counts dict, ids dict of
    arrays). ptmin None keeps every event; provenance: {key: value} for the header and the counts."""
    head, blocks, tail = readBlocks(lines)
    body = tempfile.SpooledTemporaryFile(max_size=1 << 26, mode='w+t')
    blocks = ([x for x in b if not x.lstrip().startswith(ID_LINES)] for b in blocks)
    ids = {k: [] for k in ('index', 'group', 'copy', 'ncopies', 'genIndex')}
    nIn = gIn = rOut = 0
    weights = set()
    sw = sw2 = 0.0
    procs = {}
    for grp in copyGroups(blocks):
        p = particles(grp[0])
        if not all(wFirst(p)):
            raise ValueError('record %d of the input lists a top decay b before W' % nIn)
        weights.add(grp[0][0].split()[2])
        start, nIn, gIn = nIn, nIn + len(grp), gIn + 1
        if ptmin is not None and not hadronicWpt(p) > ptmin:
            continue
        i, m = len(ids['index']), len(grp)
        rOut += m
        b = scaled(grp[0], m)
        w = float(b[0].split()[2])
        sw, sw2 = sw + w, sw2 + w * w
        p = procs.setdefault(int(b[0].split()[1]), [0.0, 0.0, 0.0])
        p[0], p[1], p[2] = p[0] + w, p[1] + w * w, max(p[2], w)
        for line in ['<event>\n'] + withId(b, chunk, i, m) + ['</event>\n']:
            body.write(line)
        for key, v in zip(ids, (i, i, 1, m, start)):
            ids[key].append(v)
    if len(weights) > 1:
        raise ValueError('input event weights differ (%d values): not a unit-weight vibegraph file' % len(weights))
    sigmaInt = integration(head)
    for line in initBlock(head, procs, nIn, gIn, sigmaInt, provenance):
        write(line)
    body.seek(0)
    shutil.copyfileobj(body, _Writer(write))
    for line in tail:
        write(line)
    nOut = len(ids['index'])
    neff = sw * sw / sw2 if sw2 else 0.0
    counts = dict(chunk=chunk, ptmin=ptmin, records_in=nIn, groups_in=gIn, records_out=rOut, events_out=nOut,
                  xwgtup=float(weights.pop()) if weights else 0.0, sigma_pb=sw / nIn if nIn else 0.0, sum_w=sw,
                  sum_w2=sw2, neff=neff, neff_over_n=neff / nOut if nOut else 0.0, sigma_int_pb=sigmaInt[0],
                  sigma_int_err_pb=sigmaInt[1], provenance=provenance or {})
    return counts, {k: np.array(v, dtype=np.int64) for k, v in ids.items()}


class _Writer:
    def __init__(self, write):
        self.write = write


def lineOrder(path):
    """{'W first': n, 'b first': n} over the top decays of an LHE file."""
    out = {'W first': 0, 'b first': 0}
    with openText(path) as f:
        _, blocks, _ = readBlocks(f)
        for b in blocks:
            for w in wFirst(particles(b)):
                out['W first' if w else 'b first'] += 1
    return out


def sameEvents(a, b):
    """{'events_a', 'events_b', 'identical', 'first_difference'} of two LHE files compared event by event on the
    event line, the particle lines, the <wgt> values and the #lheid line (not <totfact>, not the head)."""
    def events(path):
        with openText(path) as f:
            _, blocks, _ = readBlocks(f)
            for blk in blocks:
                nup = int(blk[0].split()[0])
                yield ([x.split() for x in blk[:1 + nup]] +
                       [x.split() for x in blk[1 + nup:] if x.lstrip().startswith(('<wgt', '#lheid'))])
    out = {'events_a': 0, 'events_b': 0, 'identical': 0, 'first_difference': None}
    ea, eb = events(a), events(b)
    while True:
        x, y = next(ea, None), next(eb, None)
        out['events_a'] += x is not None
        out['events_b'] += y is not None
        if x is None or y is None:
            for _ in (ea if y is None else eb):
                out['events_a' if y is None else 'events_b'] += 1
            return out
        if x == y:
            out['identical'] += 1
        elif out['first_difference'] is None:
            out['first_difference'] = out['events_a'] - 1


def readIds(path):
    """(N from <event num>, (C, I, G, K, M) from #lheid) per event of a file written by process()."""
    num, lheid = [], []
    with openText(path) as f:
        _, blocks, _ = readBlocks(f)
        for b in blocks:
            n = [line for line in b if line.strip().startswith('<event num>')]
            c = [line for line in b if line.startswith('#lheid')]
            num.append(int(n[0].split('>')[1].split('<')[0]) if n else -1)
            lheid.append([int(x) for x in c[0].split()[1:]] if c else [-1] * 5)
    return np.array(num), np.array(lheid).reshape(-1, 5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--chunk', type=int)
    ap.add_argument('--ptmin', type=float)
    ap.add_argument('--order', action='store_true')
    ap.add_argument('--provenance')
    ap.add_argument('--same', action='store_true')
    a = ap.parse_args()
    if a.order:
        for fn in a.files:
            print(fn, lineOrder(fn))
        return
    if a.same:
        r = sameEvents(*a.files)
        print(json.dumps(r))
        if not r['events_a'] == r['events_b'] == r['identical']:
            raise SystemExit(1)
        return
    src, out = a.files
    stem = out[:-len('.lhe.gz')] if out.endswith('.lhe.gz') else out
    prov = None
    if a.provenance:
        with open(a.provenance) as f:
            prov = dict(line.rstrip('\n').split(' ', 1) for line in f if line.strip())
    with openText(src) as fin, gzip.open(out, 'wt', compresslevel=6) as fout:
        counts, ids = process(fin, fout.write, a.chunk, a.ptmin, prov)
    with open(stem + '_lhe.json', 'w') as f:
        json.dump(counts, f, indent=1)
    np.savez_compressed(stem + '_ids.npz', **ids)
    print(json.dumps(counts))


if __name__ == '__main__':
    main()
