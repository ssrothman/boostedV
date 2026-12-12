"""Checks of the weights of the production LHE files (planning/Vpol_shower_production_plan.md 4.5 "Weights"):
the scale, PDF and alpha_s weights recomputed from the parton densities (systematicsRatio), the PDF+alpha_s
uncertainty of a cross section from member weights by the Hessian formula in LHAPDF's convention of separate up and
down errors (hessianUncertainty), the EFT ratios against an independent matrix element (compareRatios; the MadGraph
standalone is smeftStandalone.py), and N_eff of the copy groups.

Environment: any Python with numpy; the PDF objects passed in are LHAPDF's (LCG view) or anything with xfxQ(pid, x, Q)
and alphasQ(Q). Inputs: LHE files as written by vibegraph with --systematics and a reweight card, optionally through
lheChain.py.
"""
import gzip
import re

import numpy as np

WGT = re.compile(r"<wgt id=['\"]([^'\"]+)['\"]>\s*(\S+)\s*</wgt>")
WEIGHT = re.compile(r'<weight\s+id=["\']([^"\']+)["\']([^>]*)>')
RSCALE = re.compile(r'<rscale>\s*(\d+)\s+(\S+)\s*</rscale>')
PDFRWT = re.compile(r'<pdfrwt beam="(\d)">\s*\d+\s+(-?\d+)\s+(\S+)\s+(\S+)\s*</pdfrwt>')


def headerWeights(head):
    """{weight id: {attribute: value}} of the <weight> declarations of an LHE header (MUR, MUF, PDF, DYN_SCALE for
    the systematics weights; none for reweighting hypotheses)."""
    return {m.group(1): dict(re.findall(r'(\w+)=["\']([^"\']*)["\']', m.group(2))) for m in WEIGHT.finditer(head)}


def readFile(path, nmax=None, every=1):
    """(header text up to </init>, beam energy, generation PDF id, [event dict]) for every `every`-th event (at most
    nmax). Event dict: xwgtup, aqcd, rows (NUP x 13 strings), n (QCD power) and muR from <rscale>, pdfrwt
    {beam: (pid, x, muF)}, xmom {beam: (pid, x = E / E_beam)} from the incoming momenta (beam 1 along +z), w {id: value}."""
    op = gzip.open if path.endswith('.gz') else open
    text = op(path, 'rt').read()
    head, body = text.split('</init>', 1)
    init = head[head.index('<init>') + 6:].strip().split('\n')[0].split()
    ebeam, lhaid = float(init[2]), int(init[6])
    out = []
    for k, ev in enumerate(re.finditer(r'<event>(.*?)</event>', body, re.S)):
        if k % every:
            continue
        lines = ev.group(1).strip().split('\n')
        h = lines[0].split()
        rows = [x.split() for x in lines[1:1 + int(h[0])]]
        rs = RSCALE.search(ev.group(1))
        inc = [(int(r[0]), float(r[8]), float(r[9])) for r in rows if r[1] == '-1']
        out.append(dict(xwgtup=float(h[2]), aqcd=float(h[5]), rows=rows,
                        n=int(rs.group(1)) if rs else None, muR=float(rs.group(2)) if rs else None,
                        pdfrwt={int(b): (int(i), float(x), float(q)) for b, i, x, q in PDFRWT.findall(ev.group(1))},
                        xmom={1 if pz > 0 else 2: (pid, e / ebeam) for pid, pz, e in inc},
                        w={i: float(v) for i, v in WGT.findall(ev.group(1))}))
        if nmax and len(out) >= nmax:
            break
    return head, ebeam, lhaid, out


def systematicsRatio(ev, member, central, kR=1.0, kF=1.0, alphasOf=None, xFrom='pdfrwt'):
    """The scale/PDF weight over XWGTUP of event ev for PDF `member` at scale factors kR, kF:
        prod_beams f_m(x, kF muF) / f_0(x, muF) * [alpha_s(kR muR) / alpha_s,0(muR)]^n,
    alpha_s taken from `alphasOf` (default the member itself, as MadGraph does), f_0 and alpha_s,0 from `central`;
    x from <pdfrwt> (what vibegraph and MadGraph evaluate) or 'momenta'."""
    a = member if alphasOf is None else alphasOf
    f = 1.0
    for b in (1, 2):
        pid, x, muF = ev['pdfrwt'][b]
        if xFrom == 'momenta':
            x = ev['xmom'][b][1]
        pid = 0 if pid == 21 else pid
        f *= member.xfxQ(pid, x, kF * muF) / central.xfxQ(pid, x, muF)
    return f * (a.alphasQ(kR * ev['muR']) / central.alphasQ(ev['muR'])) ** ev['n']


def hessianUncertainty(values, nAlphas=2):
    """PDF+alpha_s uncertainty of a quantity from its values for the members of a symmetric Hessian set with
    `nAlphas` alpha_s members last (LHAPDF's 'symmhessian+as'), in LHAPDF's convention:
    pdf = sqrt(sum_k (X_k - X_0)^2) over the eigenvector members; alpha_s up = max(X_a - X_0, 0) and down =
    max(X_0 - X_a, 0) over the alpha_s members a; up = hypot(pdf, alpha_s up), down = hypot(pdf, alpha_s down).
    Returns dict(central, up, down, pdf, as_up, as_down) in the units of the values."""
    v = np.asarray(values, float)
    x0, eig, als = v[0], v[1:len(v) - nAlphas], v[len(v) - nAlphas:]
    pdf = np.sqrt(np.sum((eig - x0) ** 2))
    up = max(np.max(als - x0, initial=0.0), 0.0)
    dn = max(np.max(x0 - als, initial=0.0), 0.0)
    return dict(central=x0, up=float(np.hypot(pdf, up)), down=float(np.hypot(pdf, dn)), pdf=float(pdf),
                as_up=float(up), as_down=float(dn))


def replicaUncertainty(values):
    """Standard deviation over the members 1..N (the formula of a replica set; wrong for a Hessian set)."""
    return float(np.std(np.asarray(values, float)[1:], ddof=1))


def setMembers(meta, lhaid, size, kR=1.0, kF=1.0):
    """Weight ids of the members 0..size-1 of the set starting at LHAPDF id `lhaid` at scale factors (kR, kF) and
    no dynamical-scale change, in member order; None for a member without a weight (the generation set's central
    member at kR = kF = 1 is the event weight itself)."""
    out = [None] * size
    for i, a in meta.items():
        if 'PDF' in a and a.get('DYN_SCALE', '-1') == '-1' and float(a.get('MUR', 1)) == kR and \
                float(a.get('MUF', 1)) == kF and lhaid <= int(a['PDF']) < lhaid + size:
            out[int(a['PDF']) - lhaid] = i
    return out


def compareRatios(stored, reference):
    """Largest |stored / reference - 1| per hypothesis (columns) and overall, of two (events, hypotheses) arrays."""
    d = np.abs(np.asarray(stored, float) / np.asarray(reference, float) - 1)
    return d.max(axis=0), float(d.max())


def neffOverN(ncopies):
    """N_eff / N of records written as copy groups: (sum m)^2 / sum m^2 over the groups, divided by the records;
    ncopies holds M for every record (each group appears M times)."""
    m = np.asarray(ncopies, float)
    return float(len(m) / np.sum(m))
