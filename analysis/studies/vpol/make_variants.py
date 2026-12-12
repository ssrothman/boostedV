"""Estimator variants for the review study of the E1C estimator design (AN Section "Estimators"): the per-jet
estimators of bvana.polar about the jet axis for other particle weights (E, pT, E^k), angles (3D, (eta, phi)), particle
pT thresholds, core cuts, the finite-boost forms, charge-weight exponents, and azimuthal moments of the jet periphery.

Environment: mambaforge dev (PYTHONPATH=analysis). Usage: python make_variants.py [samples...] [--dir DIR]
Inputs DIR/ntuples/<sample>/*.root and DIR/records/<sample>_jets.npz (row order checked: same rows as vpolio.records);
output DIR/records/<sample>_variants.npz, float32 columns <variant>__<estimator>, row-aligned with _jets.npz;
jet_mOverE and the finite-boost forms are NaN for a jet whose mass the stored constituents do not resolve
(bvana.polar.massOverE).
"""
import argparse
import glob
import os

import awkward as ak
import numpy as np
import uproot

from bvana import polar

import vpolio

THRESHOLDS = (0.5, 1.0, 2.0, 4.0)       # particle pT > X GeV
EXPONENTS = (0.5, 2.0)                  # weights E^k
CORES = (1.5, 2.0, 3.0)                 # theta < k sqrt(M2) of the nominal estimator
KAPPAS = (0.0, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5)
EVEN = ('P2', 'cos2phi', 'sin2phi', 'D_cos', 'D_sin', 'sDcos', 'sDsin')
EXACT = ('P2x', 'Dx_cos', 'Dx_sin', 'sDx_cos', 'sDx_sin')


def jetConstituents(files, maxJets=2):
    """Rows as vpolio.records (leading maxJets jets with pT > PT_MIN) and their constituents as flat arrays."""
    ev = uproot.concatenate([f + ':Events' for f in files], ['Jet_pt', 'Jet_eta', 'Jet_phi', 'Jet_nConst'] +
                            ['Const_' + k for k in ('pt', 'eta', 'phi', 'e', 'charge3')], library='ak')
    jpt = ev.Jet_pt
    jidx = ak.local_index(jpt)
    keep = (jpt > vpolio.PT_MIN) & (jidx < maxJets)
    evIdx = ak.broadcast_arrays(np.arange(len(ev)), jpt)[0]
    flat = lambda a: ak.to_numpy(ak.flatten(a[keep]))
    rows = {'event': flat(evIdx), 'jetIdx': flat(jidx), 'eta': flat(ev.Jet_eta), 'phi': flat(ev.Jet_phi),
            'pt': flat(jpt)}
    per = {k: ak.unflatten(ev['Const_' + k], ak.flatten(ev.Jet_nConst), axis=1)[keep]
           for k in ('pt', 'eta', 'phi', 'e', 'charge3')}
    nC = ak.to_numpy(ak.flatten(ak.num(per['pt'], axis=2)))
    c = {k: ak.to_numpy(ak.flatten(v, axis=None)).astype(float) for k, v in per.items()}
    c['owner'] = np.repeat(np.arange(len(rows['event'])), nC)
    c['q'] = c.pop('charge3') / 3.0
    c['px'], c['py'] = c['pt'] * np.cos(c['phi']), c['pt'] * np.sin(c['phi'])
    c['pz'] = c['pt'] * np.sinh(c['eta'])
    return rows, c


def estimators(c, n, mask, w, theta, phi, charge=None, kappa=1.0, mOverE=None, beta=None):
    off = np.concatenate([[0], np.cumsum(np.bincount(c['owner'][mask], minlength=n))])
    nonEmpty = np.diff(off) > 0
    idx = np.flatnonzero(nonEmpty)
    off2 = np.concatenate([[0], np.cumsum(np.diff(off)[nonEmpty])])
    sub = lambda a: None if a is None else a[idx]
    g = polar.jetEstimators(w[mask], theta[mask], phi[mask], None if charge is None else charge[mask], kappa=kappa,
                            offsets=off2, mOverE=sub(mOverE), beta=sub(beta))
    out = {}
    for k, v in g.items():
        full = np.full(n, np.nan)
        full[idx] = v
        out[k] = full
    return out


def variants(rows, c):
    n = len(rows['event'])
    o = c['owner']
    s = lambda v: np.bincount(o, weights=v, minlength=n)
    E, P = s(c['e']), np.sqrt(s(c['px']) ** 2 + s(c['py']) ** 2 + s(c['pz']) ** 2)
    mOverE = polar.massOverE(E ** 2 - P ** 2, E)
    beta = P / E
    th3, ph3 = polar.labCoordinates(rows['pt'][o], rows['eta'][o], rows['phi'][o], c['px'], c['py'], c['pz'])
    thep, phep = polar.etaPhiCoordinates(rows['eta'][o], rows['phi'][o], c['eta'], c['phi'])
    every = np.ones(len(o), bool)
    out = {}

    def put(name, g, keys):
        for k in keys:
            out['%s__%s' % (name, k)] = g[k].astype(np.float32)

    nom = estimators(c, n, every, c['e'], th3, ph3, mOverE=mOverE, beta=beta)
    put('E3d', nom, EVEN + EXACT)
    put('pt3d', estimators(c, n, every, c['pt'], th3, ph3), EVEN)
    put('Eetaphi', estimators(c, n, every, c['e'], thep, phep), EVEN)
    put('ptetaphi', estimators(c, n, every, c['pt'], thep, phep), EVEN)
    put('E3dch', estimators(c, n, c['q'] != 0, c['e'], th3, ph3), EVEN)
    for t in THRESHOLDS:
        put('E3dpt%g' % t, estimators(c, n, c['pt'] > t, c['e'], th3, ph3), EVEN)
    for k in EXPONENTS:
        put('E3dk%g' % k, estimators(c, n, every, c['e'] ** k, th3, ph3), EVEN)
    rcore = np.sqrt(nom['M2'])[o]
    for k in CORES:
        put('E3dcore%g' % k, estimators(c, n, th3 < k * rcore, c['e'], th3, ph3), EVEN)
    # periphery (theta > 2 sqrt(M2)): energy-weighted mean of e^{i phi} and e^{2 i phi}, a control of the azimuthal
    # energy flow that is not from the decay partons
    halo = th3 > 2 * rcore
    sw = np.bincount(o[halo], weights=c['e'][halo], minlength=n)
    for name, h in (('cosphi', 1), ('cos2phi', 2)):
        for part, f in (('', np.cos), ('sin', np.sin)):
            v = np.bincount(o[halo], weights=c['e'][halo] * f(h * ph3[halo]), minlength=n)
            key = 'halo__' + (name if not part else name.replace('cos', 'sin'))
            out[key] = np.divide(v, sw, out=np.full(n, np.nan), where=sw > 0).astype(np.float32)
    out['halo__zsum'] = (sw / E).astype(np.float32)
    for kap in KAPPAS:
        put('Qk%g' % kap, estimators(c, n, every, c['e'], th3, ph3, charge=c['q'], kappa=kap), polar.CHARGE_ESTIMATORS)
    for t in THRESHOLDS:
        put('Qk0.5pt%g' % t, estimators(c, n, c['pt'] > t, c['e'], th3, ph3, charge=c['q'], kappa=0.5),
            polar.CHARGE_ESTIMATORS)
    # unweighted charges above a track threshold (the DELPHI one-point charge correlator, arXiv:2608.15357)
    for t in THRESHOLDS[1:]:
        put('Qk0pt%g' % t, estimators(c, n, c['pt'] > t, c['e'], th3, ph3, charge=c['q'], kappa=0.0),
            polar.CHARGE_ESTIMATORS)
    put('Qk0.5ptw', estimators(c, n, every, c['pt'], th3, ph3, charge=c['q'], kappa=0.5), polar.CHARGE_ESTIMATORS)
    out['jet_mOverE'] = mOverE.astype(np.float32)
    out['jet_beta'] = beta.astype(np.float32)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('samples', nargs='+')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    a = ap.parse_args()
    for smp in a.samples:
        files = sorted(glob.glob(os.path.join(a.dir, 'ntuples', smp, '*.root')))
        rows, c = jetConstituents(files)
        ref = os.path.join(a.dir, 'records', smp + '_jets.npz')
        if os.path.exists(ref):
            with np.load(ref) as f:
                if not (np.array_equal(f['event'], rows['event']) and np.array_equal(f['jetIdx'], rows['jetIdx'])):
                    raise SystemExit('%s: rows differ from %s' % (smp, ref))
        out = variants(rows, c)
        out['event'], out['jetIdx'] = rows['event'], rows['jetIdx']
        np.savez_compressed(os.path.join(a.dir, 'records', smp + '_variants.npz'), **out)
        print(smp, len(rows['event']), 'rows,', len(out), 'columns', flush=True)


if __name__ == '__main__':
    main()
