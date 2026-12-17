"""Helicity fractions of the leptonic W of tt l+jets before and after the parton shower, paired event by event.

cos theta = the charged lepton in the W rest frame against the W direction in the top rest frame (spin.helicityAnglesP4,
the top frame of singleW.py). Level (i): the LHE top, W and lepton (lheTruth); level (ii): the last copies of the top
and the W and the lepton from the W decay before QED radiation (vpolio.ttRecords of the showered sample), paired with
lheTruth.join. Estimators: rho_00 = F0 = 2 - 5<c^2>, F+ (wrong helicity: rho_++ of the W+, rho_-- of the W-) =
(1 - F0 + 2<c>)/2, and 2<cos> = F- - F+ = -2<c> (dominant helicity positive, as singleW.py); LO = ttspin.wHelicityFractions
at each event's LHE masses (b = top - W).

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<repo>/analysis/studies/vpol). Usage:
    python3 showerHelicity.py events <out.npz> <sample> [<lhe record>]   per-event columns of one sample (records.py)
    python3 showerHelicity.py events <out.npz> --files <tt.npz> <lhe.npz>  the same from local record files
    python3 showerHelicity.py report <events.npz> [...] [--label NAME]     paired differences, pooled over the inputs
The events output holds, per matched event: c1, c2 (cos theta at levels i, ii), cFirst (level ii with the first copy of
the W and the lepton carried back to it by the inverse of the single boost from the first to the last W copy), mt, mW,
mb (LHE), mbX (mass of top minus W at level ii), ptWl, ptWh (LHE), dW (angle between the first and last W copies in the
last-top rest frame), wMinus, event. The report prints levels i and ii, ii - i with the per-event and the per-input
scatter error (inputs pooled; a single input is split into 10 interleaved groups), ii - LO and i - LO, per W charge, in
bins of mbX and for pT(W) > 180 GeV (LHE; leptonic and hadronic W).
"""
import argparse
import sys

import numpy as np

import lheTruth
from bvana import spin, ttspin

TT_COLS = ['event', 'Wh_mass', 'Wh_pt'] + ['%s_%s' % (p, k) for p in ('Wl', 'tl') for k in
                       ('pt', 'eta', 'phi', 'mass', 'id', 'd1Id', 'd1Pt', 'd1Eta', 'd1Phi', 'd1Mass', 'd2Id', 'd2Pt',
                        'd2Eta', 'd2Phi', 'd2Mass')]
MBX_EDGES = (0.0, 5.5, 10.0, 20.0, 40.0, np.inf)
PT_BOOST = 180.0


def mass(P):
    return np.sqrt(np.maximum(P[0] ** 2 - np.sum(P[1:] ** 2, axis=0), 0))


def carry(P, frm, to):
    """P (4, n) moved by the single boost that takes frm onto to (rest frame of frm, then out along to: Pythia's
    RotBstMatrix::bst(frm, to), the convention by which resonance decay products follow a recoiling mother)."""
    return spin.boost(spin.boost(P, frm[1:] / frm[0]), -to[1:] / to[0])


def cosTheta(top, W, lep):
    return np.cos(spin.helicityAnglesP4(W, lep, top)[0])


def levelOneCos(lhe, iL):
    """cos theta of the charged lepton of the leptonic W at the hard process (level i), top frame, for the LHE rows iL;
    the fermion (pdgId > 0) is the charged lepton of the W-, the neutrino of the W+."""
    top1, W1, f1 = (lheTruth.p4(lhe, k)[:, iL] for k in ('tl', 'Wl', 'Wl_f'))
    return cosTheta(top1, W1, np.where(lhe['Wl_id'][iL] < 0, f1, W1 - f1))


def eventColumns(tt, lhe):
    iL, iT = lheTruth.join(lhe, tt)
    g = lambda k: tt[k][iT].astype(np.float64)
    P = lambda pre: spin.p4(g(pre + 'Pt'), g(pre + 'Eta'), g(pre + 'Phi'), g(pre + 'Mass'))
    top2, W2 = spin.p4(g('tl_pt'), g('tl_eta'), g('tl_phi'), g('tl_mass')), \
        spin.p4(g('Wl_pt'), g('Wl_eta'), g('Wl_phi'), g('Wl_mass'))
    d1IsLep = np.isin(np.abs(g('Wl_d1Id')), (11, 13, 15))
    lep2 = np.where(d1IsLep, P('Wl_d1'), P('Wl_d2'))
    Wfirst = P('tl_d2')
    if not np.all(np.abs(g('tl_d2Id')) == 24):
        raise ValueError('tl_d2 is not the W')
    top1, W1 = (lheTruth.p4(lhe, k)[:, iL] for k in ('tl', 'Wl'))
    wMinus = lhe['Wl_id'][iL] < 0
    if not np.array_equal(wMinus, g('Wl_id') < 0):
        raise ValueError('LHE and shower records disagree on the W charge')
    # the lepton carried back with the first W copy (the planted-defect check of the shower's W recoil)
    cFirst = cosTheta(top2, Wfirst, carry(lep2, W2, Wfirst))
    tr = lambda P, frame: spin.boost(P, frame[1:] / frame[0])[1:]
    a, b = tr(Wfirst, top2), tr(W2, top2)
    dW = np.arccos(np.clip(np.sum(a * b, axis=0) / np.linalg.norm(a, axis=0) / np.linalg.norm(b, axis=0), -1, 1))
    Wh = lheTruth.p4(lhe, 'Wh')[:, iL]
    return dict(c1=levelOneCos(lhe, iL), c2=cosTheta(top2, W2, lep2), cFirst=cFirst, mt=mass(top1), mW=mass(W1), mb=mass(top1 - W1),
                mbX=mass(top2 - W2), ptWl=np.hypot(W1[1], W1[2]), ptWh=np.hypot(Wh[1], Wh[2]), dW=dW,
                wMinus=wMinus, event=tt['event'][iT])


def estimators(c):
    """Per-event (rho_00, F+, 2<cos>) estimators (3, n) of the charged-lepton cos theta c."""
    f0 = 2 - 5 * c ** 2
    return np.stack([f0, (1 - f0 + 2 * c) / 2, -2 * c])


def loPerEvent(d):
    F = ttspin.wHelicityFractions(d['mt'], d['mW'], d['mb'])    # (F+, F0, F-) of the W+; the W- mirrors them
    return np.stack([F[1], F[0], F[2] - F[0]])


NAMES = ('rho_00', 'F+', '2<cos>')


def summary(d, sel, groups):
    """Rows of (name, level i, err, level ii, err, ii - i, per-event err, scatter err, ii - LO, err, i - LO, err)."""
    e1, e2, lo = estimators(d['c1'][sel]), estimators(d['c2'][sel]), loPerEvent({k: d[k][sel] for k in ('mt', 'mW', 'mb')})
    n = sel.sum()
    grp = groups[sel]
    out = []
    for k, name in enumerate(NAMES):
        diff = e2[k] - e1[k]
        ug = np.unique(grp)
        per = np.array([diff[grp == u].mean() for u in ug])
        cnt = np.array([(grp == u).sum() for u in ug])
        mean = diff.mean()
        sc = np.sqrt(np.sum(cnt * (per - mean) ** 2) / (len(ug) - 1) / n) if len(ug) > 2 else np.nan
        se = lambda x: x.std() / np.sqrt(n)
        out.append((name, e1[k].mean(), se(e1[k]), e2[k].mean(), se(e2[k]), mean, se(diff), sc,
                    (e2[k] - lo[k]).mean(), se(e2[k] - lo[k]), (e1[k] - lo[k]).mean(), se(e1[k] - lo[k])))
    return n, out


def printSummary(title, d, sel, groups):
    n, rows = summary(d, sel, groups)
    print('-- %s: %d events (%.4f of all)' % (title, n, n / len(sel)))
    print('   %-7s %18s %18s %32s %18s %18s' % ('', 'level i', 'level ii', 'ii - i (event / scatter err)', 'ii - LO',
                                                 'i - LO'))
    for r in rows:
        print('   %-7s %9.5f +- %.5f %9.5f +- %.5f %+9.5f +- %.5f / %.5f %+9.5f +- %.5f %+9.5f +- %.5f' % r)


def report(files, label):
    parts = [dict(np.load(f)) for f in files]
    d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    groups = np.concatenate([np.full(len(p['c1']), i) for i, p in enumerate(parts)])
    if len(parts) < 3:     # split a single input into 10 interleaved groups for the scatter error
        groups = np.arange(len(d['c1'])) % 10
    print('===== %s: %d inputs, %d events' % (label, len(parts), len(d['c1'])))
    dc = np.abs(d['c2'] - d['c1'])
    soft = d['mbX'] < MBX_EDGES[1]
    print('|c2 - c1|: mean %.2e; for mbX < %g GeV max %.2e, fraction above 1e-4 %.2e; |c1 - cFirst| mean %.2e, '
          'max %.2e' % (dc.mean(), MBX_EDGES[1], dc[soft].max() if soft.any() else np.nan,
                        (dc[soft] > 1e-4).mean() if soft.any() else np.nan, np.abs(d['c1'] - d['cFirst']).mean(),
                        np.abs(d['c1'] - d['cFirst']).max()))
    allSel = np.ones(len(d['c1']), bool)
    printSummary('all', d, allSel, groups)
    # the planted defect: the first copy of the W, the lepton carried back with it
    dd = dict(d, c2=d['cFirst'])
    printSummary('first W copy (lepton carried back) instead of the last', dd, allSel, groups)
    for q in ('W+', 'W-'):
        printSummary(q, d, d['wMinus'] == (q == 'W-'), groups)
    for lo, hi in zip(MBX_EDGES[:-1], MBX_EDGES[1:]):
        sel = (d['mbX'] >= lo) & (d['mbX'] < hi)
        if sel.sum() > 100:
            printSummary('mbX in [%g, %g) GeV, mean dW %.4f rad' % (lo, hi, d['dW'][sel].mean()), d, sel, groups)
    for w in ('ptWl', 'ptWh'):
        printSummary('LHE %s > %g GeV' % (w, PT_BOOST), d, d[w] > PT_BOOST, groups)
    # decorrelation model: the lepton keeps its direction while the axis turns by dW
    p2 = (3 * np.cos(d['dW']) ** 2 - 1) / 2
    e1 = estimators(d['c1'])[0]
    print('axis-turn model: (rho_00(i) - 1/3) (<P2(cos dW)> - 1) = %+.5f; <cos dW> %.5f' % (
        (e1.mean() - 1 / 3) * (p2.mean() - 1), np.cos(d['dW']).mean()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('events', 'report'))
    ap.add_argument('args', nargs='+')
    ap.add_argument('--files', action='store_true', help='events: <out> <tt.npz> <lhe.npz> instead of a sample name')
    ap.add_argument('--label', default='')
    a = ap.parse_intermixed_args()
    if a.mode == 'report':
        return report(a.args, a.label)
    out = a.args[0]
    if a.files:
        tt = dict(np.load(a.args[1]))
        lhe = dict(np.load(a.args[2]))
    else:
        import records
        lhe = records.loadLHE(a.args[2] if len(a.args) > 2 else a.args[1])
        # production records carry the LHE id on both sides
        tt = records.readNpz(a.args[1] + '_tt.npz', TT_COLS + (['lheId'] if 'lheChunk' in lhe else []))
    cols = eventColumns(tt, lhe)
    print('%s: %d of %d shower events matched to %d LHE events' % (a.args[1], len(cols['c1']), len(tt['event']),
                                                                    len(lhe['weight'])), file=sys.stderr)
    np.savez_compressed(out, **{k: (v.astype(np.float32) if v.dtype == np.float64 and k not in ('c1', 'c2', 'cFirst')
                                    else v) for k, v in cols.items()})


if __name__ == '__main__':
    main()
