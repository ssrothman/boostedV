"""Colour flow of the qq~ -> tt~ -> l+jets events for the colour-singlet cross-check sample
(planning/shower_production/pilot_lhe.md, "Method card ... the colour-singlet cross-check sample"): every event of a
file of the LHE pass is written twice, all-octet (O) and all-singlet (S), with identical bytes except the colour tags
of the q, t~ and b~ lines; per event the singlet probability p = 1 - |M_QCD|^2 / |M(c)|^2 (both colour- and
helicity-summed, from MadGraph standalones) and the draw u from a seed of the event id are stored, so that the
analysis forms the physical sample (S where u < p, else O) or weights S - O by p.
Also the flow-correction weight of qq~ events of the production samples (pilot_lhe.md, "Method card ... the
flow-correction weight"): the generator's singlet probability, the singlet-state projection, the weight, and the
reader of the LHE pass's side records.

Tag conventions (vibegraph's, read from its files): octet q (503,0), q~ (0,501), t and b (503,0), t~ and b~ (0,501);
singlet q (501,0), q~ (0,501), t and b (503,0), t~ and b~ (0,503); the hadronic W's quarks (502).

Environment: LCG_109 view (the standalones' Python modules are built for it; numpy). Usage:
    python3 colourFlow.py m2 <lhe> <standalone dir> <param card> <out.npz> [--set c=v ...] [--fixed-alphas A]
        |M|^2 per l+jets event (one standalone per process: the modules of two cannot share a process); every SMEFT
        coefficient of the card is set to zero except those given with --set
    python3 colourFlow.py pair <in.lhe.gz> <O.lhe.gz> <S.lhe.gz> --qcd Q.npz --full F.npz --seed S [--ew E.npz
        --sm M.npz]       writes O and S and <stem of O>_flow.npz (lheEvent, flowIn, p, u, closure when given)
    python3 colourFlow.py check <O.lhe.gz> <S.lhe.gz>       O and S differ only in the tags of the q, t~, b~ lines
    python3 colourFlow.py weight <in.lhe.gz> <in_ids.npz> <out.lhe.gz> --full F.npz --g G.npz --a A.npz --z Z.npz
        the flow weight at the generation point (|M|^2 of m2 with the standalones full, s-channel gluon, photon, Z
        at that point): <out.lhe.gz> with flow_ew and #colourflow, <stem>_ids.npz = the side record plus flowSinglet,
        pTrue, pGen, wFlow; the input file must hold l+jets (e, mu) events only
    python3 colourFlow.py hyp <lhe> <proj standalone dir> <param card> <out.npz>
        pTrue_<h> per event (0 for gg) for the hypotheses of gen/vg_cards.py inside the standalone's
        coefficients.txt (a proj_<group> of gen/flow_standalones.sh), at the card's widths
    python3 colourFlow.py side <lhe of weight> <ids.npz of weight> <out_ids.npz> <out_sums.json> [--hyp H.npz ...]
        the final side record (with --hyp: every hypothesis's pTrue_<h>, all of vg_cards required) and the chunk's
        N_eff sums (neffSums: the generation point and, with --hyp, every hypothesis, from the file's EFT weights)
    python3 colourFlow.py neff <sample>_flow_neff.json <sums.json>...
        the sample's whole-sample N_eff/N table (neffTable) from every chunk's sums; readSide(neff=) reads it
"""
import argparse
import gzip
import json
import re
import sys
import warnings

import numpy as np

import lheChain

W_TAG = '502'
CONVENTIONS = {
    'O': {'q': ('503', '0'), 'qbar': ('0', '501'), 't': ('503', '0'), 'b': ('503', '0'), 'tbar': ('0', '501'),
          'bbar': ('0', '501')},
    'S': {'q': ('501', '0'), 'qbar': ('0', '501'), 't': ('503', '0'), 'b': ('503', '0'), 'tbar': ('0', '503'),
          'bbar': ('0', '503')}}
REWRITTEN = ('q', 'tbar', 'bbar')
FIELDS = re.compile(r'^(\s*\S+\s+\S+\s+\S+\s+\S+)(\s+)(\S+)(\s+)(\S+)(.*)$', re.S)


def roles(block):
    """{role: line index in the block} of q, qbar (incoming), t, tbar, b, bbar (from the tops) and 'wq' (list of the
    W's quark lines). Refuses anything but a light qq~ initial state."""
    nup = int(block[0].split()[0])
    rows = [block[i].split() for i in range(1, 1 + nup)]
    pid = [int(r[0]) for r in rows]
    out = {'wq': []}
    for i, r in enumerate(rows, 1):
        p, st, m = int(r[0]), int(r[1]), int(r[2])
        if st == -1:
            if not 1 <= abs(p) <= 4:
                raise ValueError('initial state %d is not a light quark' % p)
            out['q' if p > 0 else 'qbar'] = i
        elif abs(p) == 6:
            out['t' if p > 0 else 'tbar'] = i
        elif abs(p) == 5 and abs(pid[m - 1]) == 6:
            out['b' if p > 0 else 'bbar'] = i
        elif st == 1 and 1 <= abs(p) <= 4 and abs(pid[m - 1]) == 24:
            out['wq'].append(i)
    if any(k not in out for k in ('q', 'qbar', 't', 'tbar', 'b', 'bbar')) or len(out['wq']) != 2:
        raise ValueError('not a qq~ -> tt~ -> l+jets event')
    return out


def tags(line):
    m = FIELDS.match(line)
    return m.group(3), m.group(5)


def setTags(line, col, acol):
    """The particle line with ICOLUP replaced, every other byte kept (the field widths too, when the tags keep their
    length)."""
    m = FIELDS.match(line)

    def put(space, old, new):
        if len(new) <= len(old):
            return space + new.rjust(len(old))
        return space[:max(1, len(space) - (len(new) - len(old)))] + new
    return m.group(1) + put(m.group(2), m.group(3), col) + put(m.group(4), m.group(5), acol) + m.group(6)


def flowOf(block):
    """'O' or 'S': the convention the event's tags follow; anything else is refused."""
    r = roles(block)
    have = {k: tags(block[r[k]]) for k in CONVENTIONS['O']}
    wq = sorted(tags(block[i]) for i in r['wq'])
    if wq != [('0', W_TAG), (W_TAG, '0')]:
        raise ValueError('W quark tags %s' % wq)
    for f, conv in CONVENTIONS.items():
        if have == conv:
            return f
    raise ValueError('colour tags %s follow neither convention' % have)


def rewrite(block, flow):
    """The event block with the tags of the flow ('O' or 'S'); the input must follow one of the conventions."""
    flowOf(block)
    r = roles(block)
    out = list(block)
    for k in REWRITTEN:
        out[r[k]] = setTags(block[r[k]], *CONVENTIONS[flow][k])
    balance(out)
    return out


def balance(block):
    """Raises unless every tag of the incoming and final lines appears once as a colour and once as an anticolour
    (incoming lines counted reversed), and t, t~ carry the tags of their b, b~."""
    nup = int(block[0].split()[0])
    col, acol = {}, {}
    for i in range(1, 1 + nup):
        f = block[i].split()
        st, c, a = int(f[1]), f[4], f[5]
        if st == -1:
            c, a = a, c
        if st in (-1, 1):
            for d, k in ((col, c), (acol, a)):
                if k != '0':
                    d[k] = d.get(k, 0) + 1
    if col.keys() != acol.keys() or any(v != 1 for v in list(col.values()) + list(acol.values())):
        raise ValueError('colour tags do not balance: colours %s, anticolours %s' % (col, acol))
    r = roles(block)
    t, b, tb, bb = (tags(block[r[k]]) for k in ('t', 'b', 'tbar', 'bbar'))
    if t != b or tb != bb or t[1] != '0' or tb[0] != '0':
        raise ValueError('the tops do not carry the tags of their b quarks: t %s b %s t~ %s b~ %s' % (t, b, tb, bb))


def probability(m2qcd, m2full):
    """Singlet probability 1 - |M_QCD|^2 / |M(c)|^2 per event."""
    return 1.0 - np.asarray(m2qcd, float) / np.asarray(m2full, float)


def generatedProbability(m2a, m2z, m2g):
    """vibegraph's (and MadGraph's) probability of writing the singlet flow: the configuration drawn by AMP2, which is
    the colour-stripped |amplitude|^2 summed over helicities, the photon and Z configurations separately; from the
    colour-summed |M|^2 of the s-channel photon, Z and gluon standalones (colour sums 9 and 2)."""
    a = (np.asarray(m2a, float) + np.asarray(m2z, float)) / 9.0
    return a / (a + np.asarray(m2g, float) / 2.0)


def projectionSums(jO, jS):
    """Helicity sums (singlet state, the same with the flows exchanged, colour sum without the common W factor) from
    the JAMPs (one entry per helicity) of the octet flow (q to t, q~ to t~) and the singlet flow (q to q~, t to t~);
    the patched standalone accumulates the same three numbers."""
    jO, jS = np.asarray(jO, complex), np.asarray(jS, complex)
    return np.array([np.sum(np.abs(jO + 3 * jS) ** 2), np.sum(np.abs(jS + 3 * jO) ** 2),
                     np.sum(9 * np.abs(jO) ** 2 + 9 * np.abs(jS) ** 2 + 6 * (jS * jO.conj()).real)])


def singletProjection(prj):
    """Probability of the colour-singlet state from projection sums (..., 3)."""
    prj = np.asarray(prj, float)
    return prj[..., 0] / prj[..., 2]


def flowWeightOf(singlet, pTrue, pGen):
    """Importance weight moving the written flow from probability pGen to pTrue: pTrue/pGen on singlet-labelled
    events, (1 - pTrue)/(1 - pGen) on the others (1 where both are 0, i.e. gg events)."""
    s = np.asarray(singlet, bool)
    pTrue, pGen = np.asarray(pTrue, float), np.asarray(pGen, float)
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.where(s, pTrue / pGen, (1.0 - pTrue) / (1.0 - pGen))


def sideColumns(qq, singlet, m2full, m2g, m2a, m2z):
    """Flow columns of a side record, per event in file order: flowSinglet, pTrue, pGen, wFlow; gg events (qq False)
    get pTrue = pGen = 0 and wFlow = 1, whatever their |M|^2 entries hold."""
    qq = np.asarray(qq, bool)
    s = np.asarray(singlet, bool)
    if np.any(s & ~qq):
        raise ValueError('a gg event labelled singlet')
    pt, pg = np.zeros(len(qq)), np.zeros(len(qq))
    pt[qq] = probability(np.asarray(m2g)[qq], np.asarray(m2full)[qq])
    pg[qq] = generatedProbability(np.asarray(m2a)[qq], np.asarray(m2z)[qq], np.asarray(m2g)[qq])
    return {'flowSinglet': s.astype(np.int8), 'pTrue': pt, 'pGen': pg, 'wFlow': flowWeightOf(s, pt, pg)}


FLOW_GROUP = ["<weightgroup name='colour_flow'>\n",
              "<weight id='flow_ew'> colour-flow correction of qq~ events (XWGTUP x w_flow) </weight>\n",
              '</weightgroup>\n']


def addFlowWeight(lines, write, side):
    """Writes a file of the LHE pass with the flow weight: the weight group FLOW_GROUP before </initrwgt>, and per
    event a line '#colourflow s p_true p_gen' after #lheid and <wgt id='flow_ew'> XWGTUP x wFlow before </rwgt>. `side`
    holds 'index' and the columns of sideColumns in file order; the event's #lheid index and its written flow must
    match them. Returns the number of events."""
    head, blocks, tail = lheChain.readBlocks(lines)
    if any("'flow_ew'" in x or '"flow_ew"' in x for x in head):
        raise ValueError('the file already carries flow_ew')
    end = [k for k, x in enumerate(head) if x.strip() == '</initrwgt>']
    if len(end) != 1:
        raise ValueError('no single </initrwgt> in the header')
    for x in head[:end[0]] + FLOW_GROUP + head[end[0]:]:
        write(x)
    k = -1
    for k, b in enumerate(blocks):
        if k >= len(side['index']):
            raise ValueError('more events than side entries')
        _, i = lheIds(b)
        if i != side['index'][k]:
            raise ValueError('event %d: #lheid index %d, side index %d' % (k, i, side['index'][k]))
        s = int(side['flowSinglet'][k])
        if side['pGen'][k] > 0 and flowOf(b) != 'OS'[s]:
            raise ValueError('event %d: written flow differs from the side record' % i)
        w = float(b[0].split()[2]) * float(side['wFlow'][k])
        out = []
        for x in b:
            if x.strip() == '</rwgt>':
                out.append("<wgt id='flow_ew'> %+.7e </wgt>\n" % w)
            out.append(x)
            if x.startswith('#lheid'):
                out.append('#colourflow %d %.10e %.10e\n' % (s, side['pTrue'][k], side['pGen'][k]))
        if len(out) != len(b) + 2:
            raise ValueError('event %d: no single #lheid and </rwgt>' % i)
        write('<event>\n')
        for x in out:
            write(x)
        write('</event>\n')
    if k + 1 != len(side['index']):
        raise ValueError('%d events against %d side entries' % (k + 1, len(side['index'])))
    for x in tail:
        write(x)
    return k + 1


def neffSums(w, rw, singlet, pGen, pTrue):
    """Per hypothesis the sums of one chunk from which neffTable forms the whole-sample N_eff/N: n, sum of x = w rw_h
    (and of x w_flow, flows as written), and sum of x^2 with the toggle off, on (flows as written) and on averaged
    over the flow draw (E[w_flow^2] = p_true^2/p_gen + (1-p_true)^2/(1-p_gen) on qq~ events). w: event weights; rw:
    {h: weight ratio to w}, with 'generation' (ratio 1) for the generation point; pTrue: {h: p_true(h)}; gg events
    have pGen = 0 and factor 1."""
    s = np.asarray(singlet, bool)
    pg = np.asarray(pGen, float)
    qq = pg > 0
    out = {}
    for h, r in rw.items():
        pt = np.asarray(pTrue[h], float)
        x = np.asarray(w, float) * np.asarray(r, float)
        e2 = np.ones(len(x))
        e2[qq] = pt[qq] ** 2 / pg[qq] + (1 - pt[qq]) ** 2 / (1 - pg[qq])
        xon = x * flowWeightOf(s, pt, pg)
        out[h] = {'n': len(x), 'sum': float(x.sum()), 'sum_on': float(xon.sum()), 'off': float((x ** 2).sum()),
                  'on': float((xon ** 2).sum()), 'expected': float((x ** 2 * e2).sum())}
    return out


def neffTable(chunks):
    """{h: {'off', 'on', 'expected'}} whole-sample N_eff/N = (sum x)^2 / (N sum x^2) from the neffSums of the chunks
    (a hypothesis must be in every chunk)."""
    hyps = set.intersection(*(set(c) for c in chunks))
    out = {}
    for h in hyps:
        n = sum(c[h]['n'] for c in chunks)
        out[h] = {k: sum(c[h]['sum_on' if k == 'on' else 'sum'] for c in chunks) ** 2 /
                  (n * sum(c[h][k] for c in chunks)) for k in ('off', 'on', 'expected')}
    return out


def readSide(paths, neff=None):
    """Concatenated side records <sample>_<C>_ids.npz of the LHE pass, with 'eventId' = 100000 C + index, sorted by
    eventId; with neff (the sample's json of neffTable) also 'neffOverN' = {h: whole-sample N_eff/N with the toggle
    on, averaged over the flow draw}: the drawn flows of a few singlet events make the realised value a poor guide."""
    parts = []
    for path in paths:
        d = dict(np.load(path))
        chunk = int(path.rsplit('_', 2)[-2])
        d['eventId'] = np.asarray(lheChain.eventId(chunk, d['index']), dtype=np.int64)
        parts.append(d)
    keys = set.intersection(*(set(p) for p in parts))
    side = {k: np.concatenate([p[k] for p in parts]) for k in keys}
    order = np.argsort(side['eventId'], kind='stable')
    side = {k: v[order] for k, v in side.items()}
    if neff is not None:
        with open(neff) as f:
            side['neffOverN'] = {h: v['expected'] for h, v in json.load(f).items()}
    return side


def flowWeight(side, ids, hypothesis=None, allowUnusable=False):
    """Flow-correction factor for the events `ids` (LHE event ids): at the generation point (column 'wFlow'), or for
    EFT hypothesis h the target p_true(h) (column 'pTrue_<h>') against the generation point's pGen. Multiply the
    event's weight (XWGTUP, or the hypothesis weight rw_h) by it. Refuses ids absent from the side record, hypotheses
    without a stored p_true, and (plan 4.5) a toggle whose whole-sample N_eff/N is unknown (absent or not finite) or
    below 0.1 unless allowUnusable; warns between 0.1 and 0.5."""
    key = hypothesis or 'generation'
    v = side.get('neffOverN', {}).get(key)
    v = None if v is None or not np.isfinite(v) else v
    if v is None and not allowUnusable:
        raise KeyError('no finite whole-sample N_eff/N stored for %s (readSide(..., neff=))' % key)
    if v is not None and v < 0.1 and not allowUnusable:
        raise ValueError('flow toggle at %s: N_eff/N = %.3g < 0.1, unusable (plan 4.5)' % (key, v))
    if v is not None and v < 0.5:
        warnings.warn('flow toggle at %s: N_eff/N = %.3g' % (key, v))
    ids = np.asarray(ids, dtype=np.int64)
    row = np.searchsorted(side['eventId'], ids)
    n = len(side['eventId'])
    if n == 0 or np.any(row >= n) or np.any(side['eventId'][np.minimum(row, n - 1)] != ids):
        raise KeyError('event ids absent from the side record')
    if hypothesis is None:
        return side['wFlow'][row]
    key = 'pTrue_' + hypothesis
    if key not in side:
        raise KeyError('no stored p_true for hypothesis %s' % hypothesis)
    return flowWeightOf(side['flowSinglet'][row], side[key][row], side['pGen'][row])


def flowDraw(seed, chunk, index):
    """The uniform variate deciding the flow of event `index` of chunk `chunk` (depends on the event id only)."""
    return np.random.default_rng([seed, chunk, index]).random()


def pythiaSeed(N, r=0):
    """Per-event shower seed 1 + 1e7 r + N for LHE id N < 1e7 and replica r < 90: injective, within [1, 9e8]."""
    if not (0 <= N < 10 ** 7 and 0 <= r < 90):
        raise ValueError('seed function defined for N < 1e7 and r < 90')
    return 1 + 10 ** 7 * r + N


def lheIds(block):
    lid = [x.split() for x in block if x.startswith('#lheid')]
    if not lid:
        raise ValueError('event without #lheid (not a file of the LHE pass)')
    return int(lid[0][1]), int(lid[0][2])


def writePair(lines, writeO, writeS, p, seed):
    """Writes the O and S versions of every event of LHE text `lines` (a file of the LHE pass); p (n,) the singlet
    probability of each event in file order. Checks per event that the input is reproduced by its own flow's
    rewrite and that O and S differ only in the rewritten tags. Returns {lheEvent, flowIn (1 = singlet), p, u}."""
    head, blocks, tail = lheChain.readBlocks(lines)
    for line in head:
        writeO(line)
        writeS(line)
    out = {'lheEvent': [], 'flowIn': [], 'u': []}
    k = -1
    for k, b in enumerate(blocks):
        c, i = lheIds(b)
        f = flowOf(b)
        o, s = rewrite(b, 'O'), rewrite(b, 'S')
        if (o if f == 'O' else s) != b:
            raise ValueError('event %d: the rewrite to its own flow changes it' % i)
        r = roles(b)
        diff = [j for j in range(len(b)) if o[j] != s[j]]
        if diff != sorted(r[x] for x in REWRITTEN):
            raise ValueError('event %d: O and S differ on lines %s' % (i, diff))
        for w, blk in ((writeO, o), (writeS, s)):
            w('<event>\n')
            for line in blk:
                w(line)
            w('</event>\n')
        out['lheEvent'].append(i)
        out['flowIn'].append(int(f == 'S'))
        out['u'].append(flowDraw(seed, c, i))
    if k + 1 != len(p):
        raise ValueError('%d events against %d probabilities' % (k + 1, len(p)))
    for line in tail:
        writeO(line)
        writeS(line)
    res = {key: np.array(v) for key, v in out.items()}
    res['p'] = np.asarray(p, float)
    return res


def comparePair(pathO, pathS):
    """Number of events of O and S, after checking that they have the same count and that every byte not in the
    colour tags of the q, t~, b~ lines is equal."""
    n = 0
    with lheChain.openText(pathO) as fo, lheChain.openText(pathS) as fs:
        ho, bo, to = lheChain.readBlocks(fo)
        hs, bs, ts = lheChain.readBlocks(fs)
        if ho != hs:
            raise ValueError('headers differ')
        for o, s in zip(bo, bs):
            r = roles(o)
            if len(o) != len(s):
                raise ValueError('event %d: lengths differ' % n)
            for j, (a, b) in enumerate(zip(o, s)):
                if a != b and (j not in [r[x] for x in REWRITTEN] or
                               setTags(a, '0', '0') != setTags(b, '0', '0')):
                    raise ValueError('event %d: line %d differs outside the rewritten tags' % (n, j))
            if flowOf(o) != 'O' or flowOf(s) != 'S':
                raise ValueError('event %d: O is %s and S is %s' % (n, flowOf(o), flowOf(s)))
            n += 1
        if next(bo, None) is not None or next(bs, None) is not None:
            raise ValueError('event counts differ')
        if to != ts:
            raise ValueError('tails differ')
    return n


def evaluate(events, standalone, card, hypotheses, projection=False, alphas=None):
    """{h: |M|^2 (n,)} of events [(pdgs, P, alpha_s, ...)] (smeftStandalone.readEvents order) from a MadGraph
    standalone, for hypotheses [(h, {coefficient: value})] at the card (every other SMEFT coefficient zero, the card's
    widths); alpha_s the event's unless `alphas` is given; 0 for gg events (the standalones are qq~ only). With
    projection (a standalone patched by gen/patch_projection.py) also {h: singlet projection sums (n, 3)}."""
    import os
    import smeftStandalone
    here = os.getcwd()
    tmp = os.path.abspath('colourFlow_%d.card' % os.getpid())
    os.chdir(os.path.join(standalone, 'Cards'))
    sys.path.insert(0, os.path.join(standalone, 'SubProcesses'))
    m2, prj = {}, {}
    try:
        import allmatrix2py as M
        for h, values in hypotheses:
            with open(tmp, 'w') as f:
                f.write(smeftStandalone.paramCard(card, values))
            M.initialise(tmp)
            m2[h], prj[h] = np.zeros(len(events)), np.zeros((len(events), 3))
            for k, (pdgs, P, aqcd) in enumerate(e[:3] for e in events):
                if pdgs[0] == 21:
                    continue
                if projection:
                    M.resetprj()
                m2[h][k] = M.smatrixhel(list(pdgs), -1, np.asarray(P), alphas if alphas else aqcd, 0.0, -1)
                if projection:
                    prj[h][k] = M.getprj()
    finally:
        os.chdir(here)
        if os.path.exists(tmp):
            os.remove(tmp)
    return (m2, prj) if projection else m2


def m2(lhe, standalone, card, values, alphas=None):
    """(|M|^2 per l+jets event in file order, lheEvent) of an LHE file (evaluate at one point `values`)."""
    import smeftStandalone
    events = smeftStandalone.readEvents(lhe, [])
    return evaluate(events, standalone, card, [('', values)], alphas=alphas)[''], np.array([e[4] for e in events])


def projections(lhe, standalone, card, hypotheses):
    """({h: singlet projection sums (n, 3)} per l+jets event in file order; lheEvent) of an LHE file (evaluate)."""
    import smeftStandalone
    events = smeftStandalone.readEvents(lhe, [])
    return evaluate(events, standalone, card, hypotheses, projection=True)[1], np.array([e[4] for e in events])


def refuseOverwrite(inputs, outputs):
    """SystemExit if an output path names an input file (same path or same file) or another output."""
    import os
    seen = {}
    for p in outputs:
        r = os.path.realpath(p)
        if r in seen:
            raise SystemExit('output %s given twice (%s)' % (p, seen[r]))
        seen[r] = p
        for q in inputs:
            if r == os.path.realpath(q) or (os.path.exists(p) and os.path.exists(q) and os.path.samefile(p, q)):
                raise SystemExit('output %s is the input %s' % (p, q))


def hypothesesOf(coefficients=None):
    """vg_cards.hypotheses() whose coefficients all lie in `coefficients` (all of them for None)."""
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen'))
    import vg_cards
    return [(h, v) for h, v in vg_cards.hypotheses() if coefficients is None or set(v) <= set(coefficients)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('m2', 'pair', 'check', 'weight', 'hyp', 'side', 'neff'))
    ap.add_argument('files', nargs='+')
    ap.add_argument('--set', nargs='*', default=[])
    ap.add_argument('--fixed-alphas', type=float)
    ap.add_argument('--qcd')
    ap.add_argument('--full')
    ap.add_argument('--ew')
    ap.add_argument('--sm')
    ap.add_argument('--seed', type=int)
    ap.add_argument('--g')
    ap.add_argument('--a')
    ap.add_argument('--z')
    ap.add_argument('--hyp', nargs='*', default=[])
    a = ap.parse_args()
    f, n = a.files, {'m2': 3, 'pair': 1, 'weight': 2, 'hyp': 3, 'side': 2}.get(a.mode)
    if a.mode in ('m2', 'hyp', 'side') and len(f) > n and not f[n].endswith('.npz'):
        f[n] += '.npz'      # the name np.savez writes
    if a.mode != 'check':
        inp, out = (f[1:], f[:1]) if a.mode == 'neff' else (f[:n], f[n:])
        if a.mode in ('pair', 'weight') and out:
            stem = out[0][:-len('.lhe.gz')] if out[0].endswith('.lhe.gz') else out[0]
            out = out + [stem + ('_flow.npz' if a.mode == 'pair' else '_ids.npz')]
        refuseOverwrite(inp + [p for p in (a.qcd, a.full, a.ew, a.sm, a.g, a.a, a.z) if p] + a.hyp, out)
    if a.mode == 'm2':
        lhe, standalone, card, out = a.files
        values = {k: float(v) for k, v in (x.split('=') for x in a.set)}
        v, ids = m2(lhe, standalone, card, values, a.fixed_alphas)
        np.savez(out, m2=v, lheEvent=ids)
        print('%d events -> %s' % (len(v), out))
    elif a.mode == 'pair':
        src, outO, outS = a.files
        q, f = np.load(a.qcd), np.load(a.full)
        if not np.array_equal(q['lheEvent'], f['lheEvent']):
            raise SystemExit('the two |M|^2 files name different events')
        p = probability(q['m2'], f['m2'])
        with lheChain.openText(src) as fin, gzip.open(outO, 'wt', compresslevel=6) as fo, \
                gzip.open(outS, 'wt', compresslevel=6) as fs:
            res = writePair(fin, fo.write, fs.write, p, a.seed)
        if not np.array_equal(res['lheEvent'], q['lheEvent']):
            raise SystemExit('the |M|^2 files do not follow the events of the LHE file')
        if a.ew and a.sm:
            e, s = np.load(a.ew), np.load(a.sm)
            res['closure'] = (q['m2'] + e['m2']) / s['m2'] - 1
        stem = outO[:-len('.lhe.gz')] if outO.endswith('.lhe.gz') else outO
        np.savez_compressed(stem + '_flow.npz', **res)
        print('%d events; <p> %.4f, p in [%.4g, %.4g]; input singlet %d; drawn singlet %d%s' % (
            len(p), p.mean(), p.min(), p.max(), res['flowIn'].sum(), (res['u'] < p).sum(),
            '; max |closure| %.2e' % np.abs(res['closure']).max() if 'closure' in res else ''))
    elif a.mode == 'weight':
        src, ids, outLhe = a.files
        m = {k: np.load(getattr(a, k)) for k in ('full', 'g', 'a', 'z')}
        if any(not np.array_equal(m[k]['lheEvent'], m['full']['lheEvent']) for k in m):
            raise SystemExit('the |M|^2 files name different events')
        side = dict(np.load(ids))
        if not np.array_equal(side['index'], m['full']['lheEvent']):
            raise SystemExit('the |M|^2 files do not follow the side record (l+jets e/mu events only?)')
        qq = m['full']['m2'] > 0
        with lheChain.openText(src) as fin:
            head, blocks, _ = lheChain.readBlocks(fin)
            singlet = [int(flowOf(b) == 'S') if q else 0 for b, q in zip(blocks, qq)]
        side.update(sideColumns(qq, singlet, *(m[k]['m2'] for k in ('full', 'g', 'a', 'z'))))
        with lheChain.openText(src) as fin, gzip.open(outLhe, 'wt', compresslevel=6) as fo:
            n = addFlowWeight(fin, fo.write, side)
        stem = outLhe[:-len('.lhe.gz')] if outLhe.endswith('.lhe.gz') else outLhe
        np.savez(stem + '_ids.npz', **side)
        w = side['wFlow'][qq]
        print('%d events, %d qq, %d singlet; w_flow on qq: max %.3f, mean %.5f; N_eff loss of qq %.4f' % (
            n, qq.sum(), side['flowSinglet'].sum(), w.max(), w.mean(), 1 - w.sum() ** 2 / (w ** 2).sum() / len(w)))
    elif a.mode == 'hyp':
        import os
        lhe, standalone, card, out = a.files
        with open(os.path.join(standalone, 'coefficients.txt')) as fi:
            hyps = hypothesesOf(fi.read().split())
        prj, ids = projections(lhe, standalone, card, hyps)
        cols = {}
        for h, p in prj.items():
            cols['pTrue_' + h] = np.zeros(len(p))
            qq = p[:, 2] > 0
            cols['pTrue_' + h][qq] = singletProjection(p[qq])
        np.savez(out, lheEvent=ids, **cols)
        print('%d events, %d hypotheses -> %s' % (len(ids), len(hyps), out))
    elif a.mode == 'side':
        import smeftStandalone
        src, ids, outIds, outSums = a.files
        side = dict(np.load(ids))
        for path in a.hyp:
            d = np.load(path)
            if not np.array_equal(d['lheEvent'], side['index']):
                raise SystemExit('%s does not follow the side record' % path)
            for k in d.files:
                if k.startswith('pTrue_'):
                    if k in side:
                        raise SystemExit('%s twice' % k)
                    side[k] = d[k]
        hyps = [h for h, _ in hypothesesOf()] if a.hyp else []
        missing = [h for h in hyps if 'pTrue_' + h not in side]
        if missing:
            raise SystemExit('no p_true for %d hypotheses, e.g. %s' % (len(missing), missing[:3]))
        rows = smeftStandalone.readEvents(src, hyps)
        if not np.array_equal([r[4] for r in rows], side['index']):
            raise SystemExit('the LHE events do not follow the side record (l+jets e/mu events only?)')
        with lheChain.openText(src) as fin:
            w = np.array([float(b[0].split()[2]) for b in lheChain.readBlocks(fin)[1]])
        ratio = np.array([r[3] for r in rows]).reshape(len(rows), len(hyps))
        if not np.all(np.isfinite(ratio)):
            raise SystemExit('weights absent from the LHE file for %s' % sorted(
                {hyps[k] for k in np.where(~np.isfinite(ratio))[1]})[:5])
        rw = {'generation': np.ones(len(w)), **{h: ratio[:, k] for k, h in enumerate(hyps)}}
        pt = {'generation': side['pTrue'], **{h: side['pTrue_' + h] for h in hyps}}
        sums = neffSums(w, rw, side['flowSinglet'], side['pGen'], pt)
        np.savez(outIds, **side)
        with open(outSums, 'w') as fo:
            json.dump(sums, fo, indent=1)
        print('%d events, %d hypotheses -> %s, %s' % (len(w), len(hyps), outIds, outSums))
    elif a.mode == 'neff':
        out, *chunks = a.files
        parts = []
        for c in chunks:
            with open(c) as fi:
                parts.append(json.load(fi))
        tab = neffTable(parts)
        with open(out, 'w') as fo:
            json.dump(tab, fo, indent=1)
        low = sorted(h for h, v in tab.items() if not v['expected'] >= 0.1)
        print('%d chunks, %d entries -> %s; N_eff/N below 0.1 (refused): %s' % (len(chunks), len(tab), out, low))
    else:
        print('%d events: O and S differ only in the tags of the q, t~, b~ lines' % comparePair(*a.files))


if __name__ == '__main__':
    main()
