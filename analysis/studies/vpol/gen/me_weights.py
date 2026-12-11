"""Exact polarized samples by matrix-element reweighting: |M|^2 of every event of an unpolarized tt l+jets decay-chain
sample for the unpolarized, transverse ({T}) and longitudinal ({0}) hadronic W, with MadGraph standalone outputs of the
same processes. The weights |M_T|^2/|M|^2 and |M_0|^2/|M|^2 turn the unpolarized sample into exactly transverse and
longitudinal samples (in MadGraph's helicity frame, the partonic rest frame), with the production of a polarized W.

Environment: LCG_109 view (mg5_aMC, f2py). Usage:
    python3 me_weights.py build [--dir DIR]                      # standalone outputs in DIR/standalone/, once
    python3 me_weights.py eval <sample> [--dir DIR]              # one process per polarization
Inputs: DIR/<sample>/chunks/chunk_<k>.lhe.gz, read in k order (as lheTruth via submit_lheTruth.py). Output:
DIR/records/<sample>_me.npz: 'all', 'T', 'L' (|M|^2 summed over helicities, alpha_s = 0.118: the ratios do not depend on
it), 'Wh_mass', 'Wl_mass' (to verify the alignment with <sample>_lhe.npz), one entry per tt l+jets event.
"""
import argparse
import glob
import gzip
import os
import subprocess
import sys

import numpy as np

KINDS = {'all': '', 'T': '{T}', 'L': '{0}'}
PROC = '''set automatic_html_opening False
import model sm
define p = g u c d s u~ c~ d~ s~
define wq = u c d s u~ c~ d~ s~
define l+ = e+ mu+
define l- = e- mu-
define vl = ve vm
define vl~ = ve~ vm~
generate p p > t t~, (t > w+%(p)s b, w+ > wq wq), (t~ > w- b~, w- > l- vl~)
add process p p > t t~, (t > w+ b, w+ > l+ vl), (t~ > w-%(p)s b~, w- > wq wq)
output standalone %(out)s --prefix=int -f
'''


def build(a):
    base = os.path.join(a.dir, 'standalone')
    os.makedirs(base, exist_ok=True)
    for kind, pol in KINDS.items():
        out = os.path.join(base, 'TTsemi_' + kind)
        card = out + '.mg5'
        with open(card, 'w') as f:
            f.write(PROC % {'p': pol, 'out': out})
        subprocess.run(['mg5_aMC', card], check=True, cwd=base, stdout=subprocess.DEVNULL)
        subprocess.run(['make', 'allmatrix2py.so'], check=True, cwd=os.path.join(out, 'SubProcesses'),
                       stdout=subprocess.DEVNULL)


def order(rows):
    """PDG codes and momenta (4, 8) in the order of the process definition, in the partonic rest frame."""
    pid = [int(r[0]) for r in rows]
    mom = [int(r[2]) - 1 for r in rows]
    p = [[float(r[9]), float(r[6]), float(r[7]), float(r[8])] for r in rows]
    kids = lambda i: [j for j in range(len(pid)) if mom[j] == i]
    iw = {np.sign(pid[i]): i for i in range(len(pid)) if abs(pid[i]) == 24}
    ib = {np.sign(pid[i]): i for i in range(len(pid)) if abs(pid[i]) == 5 and abs(pid[mom[i]]) == 6}
    # the standalone output defines q qbar but not its mirror: swap the incoming partons (labels and momenta together)
    first = [1, 0] if pid[0] < 0 < pid[1] else [0, 1]
    out = first + kids(iw[1]) + [ib[1]] + kids(iw[-1]) + [ib[-1]]
    P = np.array([p[i] for i in out]).T
    # polarized amplitudes are frame dependent: MadEvent evaluates them in the partonic rest frame (me_frame [1,2])
    b = (P[3, 0] + P[3, 1]) / (P[0, 0] + P[0, 1])
    g = 1 / np.sqrt(1 - b * b)
    P = np.array([g * (P[0] - b * P[3]), P[1], P[2], g * (P[3] - b * P[0])])
    had = 2 if abs(pid[out[2]]) <= 5 else 5
    lep = 5 if had == 2 else 2
    W, Wl = P[:, had] + P[:, had + 1], P[:, lep] + P[:, lep + 1]
    mass = lambda v: np.sqrt(max(v[0] ** 2 - v[1] ** 2 - v[2] ** 2 - v[3] ** 2, 0.0))
    return [pid[i] for i in out], P, mass(W), mass(Wl)


def evaluate(a):
    chunks = sorted(glob.glob(os.path.join(a.dir, a.sample, 'chunks', 'chunk_*.lhe.gz')),
                    key=lambda c: int(c.split('_')[-1].split('.')[0]))
    out = {}
    for kind in KINDS:
        sa = os.path.join(a.dir, 'standalone', 'TTsemi_' + kind)
        res = subprocess.run([sys.executable, __file__, '_one', sa] + chunks, check=True, capture_output=True,
                             cwd=os.path.join(sa, 'Cards'))
        arr = np.load(os.path.join(sa, 'Cards', 'me.npy'))
        out[kind] = arr[0]
        out['Wh_mass'], out['Wl_mass'] = arr[1], arr[2]
    np.savez_compressed(os.path.join(a.dir, 'records', a.sample + '_me.npz'), **out)
    print('%s: %d events, <T/all> = %.4f, <L/all> = %.4f' % (a.sample, len(out['all']), np.mean(out['T'] / out['all']),
                                                         np.mean(out['L'] / out['all'])))


def one(sa, chunks):
    """Runs in its own process (one f2py module per process), from <sa>/Cards (MadGraph reads ident_card.dat there)."""
    sys.path.insert(0, os.path.join(sa, 'SubProcesses'))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    import allmatrix2py as M
    import lheTruth
    M.initialise(os.path.join(sa, 'Cards', 'param_card.dat'))
    res = []
    for fn in chunks:
        blk = None
        for line in gzip.open(fn, 'rt'):
            if line.startswith('<event'):
                blk = []
                continue
            if line.startswith('</event>'):
                # the events lheTruth.read keeps, in its order
                if lheTruth.parseEvent([x for x in blk if x.strip() and not x.lstrip().startswith(('#', '<'))]):
                    pdgs, P, mh, ml = order([x.split() for x in blk if len(x.split()) == 13])
                    res.append((M.smatrixhel(pdgs, -1, P, 0.118, 0.0, -1), mh, ml))
                blk = None
                continue
            if blk is not None:
                blk.append(line)
    np.save('me.npy', np.array(res).T)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == '_one':
        return one(sys.argv[2], sys.argv[3:])
    ap = argparse.ArgumentParser()
    ap.add_argument('step', choices=['build', 'eval'])
    ap.add_argument('sample', nargs='?')
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    a = ap.parse_args()
    build(a) if a.step == 'build' else evaluate(a)


if __name__ == '__main__':
    main()
