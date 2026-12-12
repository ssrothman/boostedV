"""Validations of plan 4.5 on files of the shower production (showerval.py); prints JSON.

Environment: mambaforge dev, coffea container or LCG view (PYTHONPATH with analysis and analysis/studies/vpol).
Usage:
    python3 validate_shower.py integers <shower.root>                 format (a): stored integers vs independent packing
    python3 validate_shower.py indep-copy <shower.root> <out.root>    the copy with the independent packing (jobs)
    python3 validate_shower.py records <dirA> <dirB> [--kinds jets,tt] [--ref <dirR>]
                                         format: records of the same events, A vs B; with --ref the rms residual of
                                         each column over that of R vs B (criterion (b): below 3)
    python3 validate_shower.py truth <shower.root> [--hepmc <hepmcTruth.npz>] [--dipole]
                                         sums, soft events (or with --dipole the W turn and top - (b + W)), lepton,
                                         system labels, momentum flag, species; with --hepmc the guard against the
                                         independent reader
    python3 validate_shower.py species <a.root> <b.root>              species seen at >= 1e-3 per event in each
    python3 validate_shower.py ids <shower.root> <stamped.lhe.gz>     stored ids against the LHE file; lost events
                                         (<stamped.lhe.gz>: the LHE input of the job, its part with --parts/--nevents)
    python3 validate_shower.py colour <shower.root | events.hepmc>   V5 debug, per LHE id: Pythia files written with
                                         --partons, the colour chain of each top-decay b (oneChain: b and b-bar on one
                                         string; remnant: a beam remnant on the chain); Herwig HepMC2 files (--guard),
                                         the colour partner of the top and antitop at the hard vertex (pair, initial)
<dirA>, <dirB>: directories with one group's records (g<k>_<kind>.npz, from the job's records tars).
"""
import argparse
import glob
import json
import os

import numpy as np

import showerio as sio
import showerval as sv


def loadRecords(d, kind):
    f = glob.glob(os.path.join(d, 'g*_%s.npz' % kind))
    if len(f) != 1:
        raise SystemExit('%s: expected one g*_%s.npz' % (d, kind))
    return dict(np.load(f[0]))


def quantiles(x):
    return {'n': int(x.size), 'median': float(np.median(x)) if x.size else None,
            'q90': float(np.quantile(x, 0.9)) if x.size else None, 'q99': float(np.quantile(x, 0.99)) if x.size else None,
            'max': float(x.max()) if x.size else None}


def truth(a):
    ev = sio.events(a.file)
    out = {'events': len(ev)}
    sums = sv.truthSums(ev)
    for k, v in sums.items():
        out[k] = quantiles(v)
    if a.dipole:
        for k, v in sv.wTurn(ev).items():
            out['Wturn_' + k] = quantiles(v)
        out['dipoleCheck'] = sv.dipoleCheck(sums)
    else:
        soft = sv.softEvents(ev)
        for s in (0, 1):
            out['soft%d' % s] = dict(quantiles(soft['dcos%d' % s]), fraction=soft['softFraction%d' % s],
                                     over1e4=int((soft['dcos%d' % s] > 1e-4).sum()))
            for k, m in (('lep', ~soft['had%d' % s]), ('had', soft['had%d' % s])):
                x = soft['dcos%d' % s][m]
                out['soft%d_%s' % (s, k)] = dict(quantiles(x), over1e4=int((x > 1e-4).sum()),
                                                 fractionOver1e4=float((x > 1e-4).mean()) if x.size else None)
    out['lepton'] = sv.leptonMatch(ev)
    out['labels'] = sv.labelChecks(ev)
    out['momentumFlag'] = sv.momentumFlag(ev)
    out['species'] = sv.species(ev)
    if a.hepmc:
        out['guard'] = sv.guard(ev, dict(np.load(a.hepmc)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what', choices=('integers', 'indep-copy', 'records', 'truth', 'species', 'ids', 'colour'))
    ap.add_argument('file')
    ap.add_argument('other', nargs='?')
    ap.add_argument('--kinds', default='jets,variants,tt')
    ap.add_argument('--ref', help='records: the in-memory nominal packing, for criterion (b) against <dirB>')
    ap.add_argument('--hepmc')
    ap.add_argument('--dipole', action='store_true')
    a = ap.parse_args()
    if a.what == 'indep-copy':
        return sv.independentCopy(a.file, a.other)
    if a.what == 'integers':
        out = sv.compareIntegers(a.file)
    elif a.what == 'records':
        out = {}
        for kind in a.kinds.split(','):
            keys = ('event', 'jetIdx') if kind != 'tt' else ('event',)
            b = loadRecords(a.other, kind)
            cols, onlyA, onlyB = sv.recordColumns(loadRecords(a.file, kind), b, keys)
            out[kind] = {'onlyA': onlyA, 'onlyB': onlyB}
            if a.ref:
                ref, _, _ = sv.recordColumns(loadRecords(a.ref, kind), b, keys)
                out[kind]['criterionB'] = sv.residualRatios(cols, ref)
            out[kind]['columns'] = cols
    elif a.what == 'ids':
        import lheTruth
        ev = sio.events(a.file, ['lheChunk', 'lheIndex', 'Hard_*'])
        lhe = lheTruth.read([a.other])
        out = {'ids': sv.idCheck(ev, lhe), 'lost': sv.lostCheck(sio.meta(a.file), len(lhe['lheIndex']))}
    elif a.what == 'truth':
        out = truth(a)
    elif a.what == 'colour':
        if a.file.endswith('.root'):
            ev = sio.events(a.file)
            found, other, remnant = sv.bChains(ev)
            out = {str(i): {'found': found[k].tolist(), 'oneChain': bool(other[k].all()),
                            'remnant': remnant[k].tolist()} for k, i in enumerate(sio.eventIds(ev))}
        else:
            out = {str(k): v for k, v in sv.hardColourPartners(a.file).items()}
    else:
        sa, sb = sv.species(sio.events(a.file, ['Part_pdgId', 'Fwd_pdgId'])), \
            sv.species(sio.events(a.other, ['Part_pdgId', 'Fwd_pdgId']))
        out = {'onlyA': {k: sa[k] for k in sorted(set(sa) - set(sb))},
               'onlyB': {k: sb[k] for k in sorted(set(sb) - set(sa))}, 'common': len(set(sa) & set(sb))}
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
