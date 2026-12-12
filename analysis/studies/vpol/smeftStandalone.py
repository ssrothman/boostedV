"""SMEFT weight ratios |M(c)|^2 / |M(SM)|^2 of the events of an LHE file (tt l+jets decay chain, l = e, mu) from the
MadGraph standalone output of the SMEFTsim topU3l chain (allmatrix2py), for every launch of a MadGraph reweight card:
the independent reference of the EFT weights of the production (planning/Vpol_shower_production_plan.md 4.5; from
the prototype of planning/shower_production/answers_hardprocess.md section 6, which reproduced vibegraph's 86 exact
weights to 6e-8). The standalone must run with the top width at (near) zero: it keeps the width of space-like top
propagators, which MadEvent and vibegraph zero (1.2e-3 at the physical width).

Environment: LCG_109 view (the standalone's Python modules are built for its Python); the standalone's directory is
$SMEFT_STANDALONE if set (a copy on a batch node), else the one on /uscms_data. Usage:
    python3 smeftStandalone.py <lhe> <reweight card> <out.npz> [--n N] [--every K] [--point c=v,...] [--wt WT]
        [--standalone DIR] [--basecard CARD]
Writes <out.npz>: 'ids' (hypotheses), 'ratio' (events x hypotheses: |M(hyp)|^2 / |M(base)|^2, the base point being
--point, default the SM), 'stored' (the file's <wgt> ratios to XWGTUP for the same ids, nan when absent), 'lheEvent'
(the #lheid index of each event, -1 without), 'cpu' (CPU s per hypothesis pass). Momenta are boosted to the partonic
rest frame; alpha_s is the event's AQCDUP.
"""
import argparse
import gzip
import os
import re
import sys
import time

import numpy as np

STANDALONE = os.environ.get('SMEFT_STANDALONE', '/uscms_data/d3/srothman/vpolgen/standalone/TTsemi_smeftsim')
BASECARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen', 'cards', 'smeft_base_card.dat')
COEF = re.compile(r'^(\s+\d+\s+)(\S+)(\s+#\s*(c\w+))')
WGT = re.compile(r"<wgt id=['\"]([^'\"]+)['\"]>\s*(\S+)\s*</wgt>")


def readCard(path):
    """Hypotheses of a MadGraph reweight card: [(id, {parameter: value})]."""
    hyps = []
    for line in open(path):
        s = line.split()
        if not s or s[0].startswith('#'):
            continue
        if s[0] == 'launch':
            name = [x.split('=', 1)[1] for x in s if x.startswith('--rwgt_name=')]
            hyps.append((name[0] if name else 'rw%d' % len(hyps), {}))
        elif s[0] == 'set' and hyps:
            hyps[-1][1][s[1]] = float(s[2])
    return hyps


def paramCard(base, values, wt=None):
    """Text of the base card with every SMEFT coefficient zero except `values`, and the top width set to wt."""
    lines, block = [], ''
    for line in open(base):
        if line.lower().startswith(('block', 'decay')):
            block = line.split()[1].lower() if line.lower().startswith('block') else ''
        m = COEF.match(line) if block in ('smeft', 'smeftcpv') else None
        if m:
            line = '%s%e%s\n' % (m.group(1), values.get(m.group(4), 0.0), line[m.end(2):].rstrip('\n'))
        if wt is not None and re.match(r'^DECAY\s+(6|9000007)\s', line):
            line = re.sub(r'^(DECAY\s+\d+\s+)\S+', r'\g<1>%e' % wt, line)
        lines.append(line)
    return ''.join(lines)


def processOrder(rows):
    """PDG codes and momenta (4, 8) in the order of the standalone's process (incoming quark or first gluon, the
    other incoming, the W+ daughters, b, the W- daughters, b~), boosted along z to the partonic rest frame."""
    pid = [int(r[0]) for r in rows]
    mom = [int(r[2]) - 1 for r in rows]
    p = [[float(r[9]), float(r[6]), float(r[7]), float(r[8])] for r in rows]
    kids = lambda i: [j for j in range(len(pid)) if mom[j] == i]
    iw = {np.sign(pid[i]): i for i in range(len(pid)) if abs(pid[i]) == 24}
    ib = {np.sign(pid[i]): i for i in range(len(pid)) if abs(pid[i]) == 5 and abs(pid[mom[i]]) == 6}
    first = [1, 0] if pid[0] < 0 < pid[1] else [0, 1]
    order = first + kids(iw[1]) + [ib[1]] + kids(iw[-1]) + [ib[-1]]
    P = np.array([p[i] for i in order]).T
    b = (P[3, 0] + P[3, 1]) / (P[0, 0] + P[0, 1])
    g = 1 / np.sqrt(1 - b * b)
    P = np.array([g * (P[0] - b * P[3]), P[1], P[2], g * (P[3] - b * P[0])])
    return [pid[i] for i in order], P


def readEvents(path, ids, nmax=None, every=1, blocks=False):
    """[(pdgs, P, alpha_s, stored ratios for ids, lheEvent)] of the l+jets (e, mu) events, every `every`-th; with
    blocks, each tuple ends with the event's lines (without the <event> tags)."""
    events, blk, k = [], None, -1
    op = gzip.open if path.endswith('.gz') else open
    for line in op(path, 'rt'):
        if blk is None and line.startswith('<event'):
            blk = []
            continue
        if blk is not None and line.startswith('</event>'):
            k += 1
            b, blk = blk, None
            if k % every:
                continue
            head = b[0].split()
            rows = [x.split() for x in b[1:1 + int(head[0])]]
            fin = sorted(abs(int(r[0])) for r in rows if r[1] == '1')
            if sum(f in (11, 13) for f in fin) != 1 or any(f in (15, 16) for f in fin) or len(fin) != 6:
                continue
            w = dict(WGT.findall(''.join(b)))
            xw = float(head[2])
            lid = [int(x.split()[2]) for x in b if x.startswith('#lheid')]
            pdgs, P = processOrder(rows)
            events.append((pdgs, P, float(head[5]), [float(w[i]) / xw if i in w else np.nan for i in ids],
                           lid[0] if lid else -1) + ((b,) if blocks else ()))
            if nmax and len(events) >= nmax:
                break
            continue
        if blk is not None:
            blk.append(line)
    return events


def ratios(events, hyps, base=None, wt=1e-6, standalone=STANDALONE, basecard=BASECARD, scratch='.'):
    """(ratio (events x hypotheses) = |M(hyp)|^2 / |M(base)|^2, CPU s per pass) from the standalone. A hypothesis
    sets its coefficients on top of `base` ({coefficient: value}, default the SM)."""
    here = os.getcwd()
    card = os.path.abspath(os.path.join(scratch, 'smeftStandalone_%d.card' % os.getpid()))
    os.chdir(os.path.join(standalone, 'Cards'))
    sys.path.insert(0, os.path.join(standalone, 'SubProcesses'))
    try:
        import allmatrix2py as M
        m2 = np.zeros((len(hyps) + 1, len(events)))
        cpu = []
        for k, values in enumerate([dict(base or {})] + [{**(base or {}), **v} for _, v in hyps]):
            open(card, 'w').write(paramCard(basecard, values, wt))
            M.initialise(card)
            t0 = time.process_time()
            for i, (pdgs, P, aqcd) in enumerate((e[0], e[1], e[2]) for e in events):
                m2[k, i] = M.smatrixhel(pdgs, -1, P, aqcd, 0.0, -1)
            cpu.append(time.process_time() - t0)
    finally:
        os.chdir(here)
        if os.path.exists(card):
            os.remove(card)
    return (m2[1:] / m2[0]).T, np.array(cpu)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('lhe')
    ap.add_argument('card')
    ap.add_argument('out')
    ap.add_argument('--n', type=int)
    ap.add_argument('--every', type=int, default=1)
    ap.add_argument('--point', default='')
    ap.add_argument('--wt', type=float, default=1e-6)
    ap.add_argument('--standalone', default=STANDALONE)
    ap.add_argument('--basecard', default=BASECARD)
    a = ap.parse_args()
    hyps = readCard(a.card)
    ids = [h[0] for h in hyps]
    base = {kv.split('=')[0]: float(kv.split('=')[1]) for kv in a.point.split(',') if kv}
    events = readEvents(a.lhe, ids, a.n, a.every)
    r, cpu = ratios(events, hyps, base, a.wt, a.standalone, a.basecard, os.path.dirname(os.path.abspath(a.out)))
    np.savez(a.out, ids=np.array(ids), ratio=r, stored=np.array([e[3] for e in events]),
             lheEvent=np.array([e[4] for e in events]), cpu=cpu)
    print('%d events, %d hypotheses, %.2f ms per event per hypothesis' % (len(events), len(hyps),
                                                                          1e3 * np.mean(cpu[1:]) / max(len(events), 1)))


if __name__ == '__main__':
    main()
