"""Caches the level-(i) truth of the WP4 LHE pass (wp4Data.truthColumns) per LHE job: reads
wp4Data.LHE/<sample>/lhe_<j>.npz over xrootd and writes wp4Data.TRUTH/<sample>/truth_<j>.npz (refuses existing files).

Environment: mambaforge dev (PYTHONPATH=analysis:analysis/studies/vpol), the grid proxy.
Usage: python3 wp4Truth.py [<sample> ...]   (default: TTtoLNu2Q and its m(tt) slice, every job)
"""
import os
import sys

import numpy as np

import wp4Data


def main():
    for sample in sys.argv[1:] or (wp4Data.TT, wp4Data.SLICE):
        os.makedirs(os.path.join(wp4Data.TRUTH, sample), exist_ok=True)
        for j in range(wp4Data.NFILES[sample]):
            out = os.path.join(wp4Data.TRUTH, sample, 'truth_%d.npz' % j)
            if os.path.exists(out):
                raise FileExistsError(out)
            L = wp4Data.lheRecord(sample, j)
            cols = wp4Data.truthColumns(L)
            np.savez(out, **cols)
            print(sample, j, len(L['n']), 'events', len(cols['event']), 'kept', flush=True)


if __name__ == '__main__':
    main()
