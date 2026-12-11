"""Exactness of MadGraph's polarized matrix elements: at fixed production kinematics, the matrix element averaged over the
azimuth of the hadronic-W decay in frame F (the partonic rest frame) is a quadratic A + B c + C c^2 in c = cos theta;
a transverse W requires A = C (no sin^2 theta admixture), a longitudinal one A = -C (only sin^2 theta).

Environment: LCG_109 view (the standalone outputs of me_weights.py build, with their f2py modules). Usage:
    python3 me_purity.py [--dir DIR]
Scans u ubar -> tt and g g -> tt with the W+ hadronic, three production configurations each, W masses 78.0, 80.399 and
83.0 GeV; each polarization in its own process. Output: DIR/records/me_purity.json with the largest |A - C|/A
(transverse) and |A + C|/A (longitudinal).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

MT, MB = 172.5, 4.7
CONFIGS = [(700, 0.7, 0.5, 1.0), (500, 1.3, 2.0, -0.5), (1500, 0.3, 1.0, 2.5)]
MWS = [78.0, 80.399, 83.0]
INITIAL = [(2, -2), (21, 21)]


def boost(v, P):
    """v (E, p) from the rest frame of P into the frame where P has momentum P."""
    b = P[1:] / P[0]
    b2 = b @ b
    g = 1 / np.sqrt(1 - b2)
    bp = b @ v[1:]
    return np.r_[g * (v[0] + bp), v[1:] + ((g - 1) * bp / b2 + g * v[0]) * b]


def two(M, m1, m2, n):
    p = np.sqrt((M ** 2 - (m1 + m2) ** 2) * (M ** 2 - (m1 - m2) ** 2)) / (2 * M)
    return np.r_[np.hypot(m1, p), p * n], np.r_[np.hypot(m2, p), -p * n]


def unit(th, ph):
    return np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])


def event(sqrts, Th, alpha, beta, c, phi, MW):
    """Momenta (4, 8) in the order of the process definition, in the partonic rest frame (frame F): incoming, the W+
    decay quarks, b, the W- decay leptons, bbar; the fermion of the W+ at (c, phi) in its helicity frame."""
    pin = sqrts / 2
    u1, u2 = np.r_[pin, 0, 0, pin], np.r_[pin, 0, 0, -pin]
    t, tb = two(sqrts, MT, MT, unit(Th, 0.3))
    w, b = two(MT, MW, MB, unit(alpha, beta))
    w, b = boost(w, t), boost(b, t)
    z = w[1:] / np.linalg.norm(w[1:])
    x = np.cross([0, 1.0, 0], z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    s = np.sqrt(1 - c * c)
    q, qb = two(MW, 0, 0, s * np.cos(phi) * x + s * np.sin(phi) * y + c * z)
    q, qb = boost(q, w), boost(qb, w)
    wm, bb = two(MT, 80.399, MB, unit(1.1, 2.0))
    wm, bb = boost(wm, tb), boost(bb, tb)
    e, nu = two(80.399, 0, 0, unit(0.4, -1.0))
    e, nu = boost(e, wm), boost(nu, wm)
    return np.array([u1, u2, q, qb, b, e, nu, bb]).T


def scan(sa):
    sys.path.insert(0, os.path.join(sa, 'SubProcesses'))
    import allmatrix2py as M
    M.initialise(os.path.join(sa, 'Cards', 'param_card.dat'))
    cs = np.linspace(-0.95, 0.95, 9)
    phis = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    out = []
    for i1, i2 in INITIAL:
        pdgs = [i1, i2, 2, -1, 5, 11, -12, -5]
        for conf in CONFIGS:
            for MW in MWS:
                I = [np.mean([M.smatrixhel(pdgs, -1, event(*conf, c, p, MW), 0.118, 0.0, -1) for p in phis])
                     for c in cs]
                C, B, A = np.polyfit(cs, I, 2)
                out.append((A, C))
    return out


def main():
    if len(sys.argv) > 2 and sys.argv[1] == '_one':
        np.save('scan.npy', np.array(scan(sys.argv[2])))
        return
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='/uscms_data/d3/srothman/vpolgen')
    a = ap.parse_args()
    res = {}
    for kind in ('T', 'L'):
        sa = os.path.join(a.dir, 'standalone', 'TTsemi_' + kind)
        subprocess.run([sys.executable, __file__, '_one', sa], check=True, capture_output=True, cwd=os.path.join(sa, 'Cards'))
        AC = np.load(os.path.join(sa, 'Cards', 'scan.npy'))
        res[kind] = float(np.max(np.abs(AC[:, 0] - AC[:, 1] if kind == 'T' else AC[:, 0] + AC[:, 1]) / AC[:, 0]))
        res[kind + '_points'] = len(AC)
    with open(os.path.join(a.dir, 'records', 'me_purity.json'), 'w') as f:
        json.dump(res, f, indent=1)
    print(res)


if __name__ == '__main__':
    main()
