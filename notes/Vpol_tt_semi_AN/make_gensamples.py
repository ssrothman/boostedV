"""Table of the generator-level samples (Section "Simulation", Samples): production mode, generation requirement, LHE
events (showered, from the records), the LO MadGraph cross section (sigma_pb of the metadata), MadGraph seeds, and
use in the note.

Environment: mambaforge dev (PYTHONPATH=<this directory>; VPOL_EOS for the records only on EOS). Inputs: the records'
<name>_meta.json (showered events), the seeds in /uscms_data/d3/srothman/vpolgen/<sample>/Events/run_*/*_banner.txt.
Outputs: gensamples_table.tex, numbers_gensamples.tex.
"""
import glob
import os

import numpy as np

import anNumbers
import vpolcommon as vc

GEN = '/uscms_data/d3/srothman/vpolgen'
TMPL = ['TTsemi_tmpl%d' % k for k in range(10)]
INCL = ['TTsemi_incl%d' % k for k in range(10)]
# (name, LHE samples, records of the showered sample(s), production, requirement, use)
SAMPLES = [
    ('TTsemi\\_tmpl0--9 (4M set)', TMPL, [s + '_r4' for s in TMPL], 'decay chain', r'$\pt^{W_h}>180\GeV$',
     r'templates, pseudo-data, variations (Sections~\ref{sec:method}--\ref{sec:syst}); \code{tmpl2} has the events of \code{TTsemi\_chain}'),
    ('TTsemi\\_incl0--9', INCL, [s + '_r4' for s in INCL], 'decay chain', 'none', r'below $\ptW=180\GeV$ (Sections~\ref{sec:sel:cat} and~\ref{sec:resolved})'),
    ('TTsemi\\_chain', ['TTsemi_chain'], ['TTsemi_chain'], 'decay chain', r'$\pt^{W_h}>180\GeV$',
     r'truth, selection and response studies (Sections~\ref{sec:method}, \ref{sec:truthrho} and~\ref{sec:sel})'),
    ('TTsemi\\_W0', ['TTsemi_W0'], ['TTsemi_W0'], r'decay chain, $W_h$ \{0\}', r'$\pt^{W_h}>180\GeV$',
     'direct longitudinal sample'),
    ('TTsemi\\_WT', ['TTsemi_WT'], ['TTsemi_WT'], r'decay chain, $W_h$ \{T\}', r'$\pt^{W_h}>180\GeV$',
     'direct transverse sample'),
    ('TTsemi\\_W0/WT\\_notrunc', ['TTsemi_W0_notrunc', 'TTsemi_WT_notrunc'],
     ['TTsemi_W0_notrunc_r4', 'TTsemi_WT_notrunc_r4'], r'as above, no weight truncation', r'$\pt^{W_h}>180\GeV$',
     r'polarized-sample tests (Section~\ref{sec:sim:pol})'),
    ('TTsemi\\_chain\\_notrunc', ['TTsemi_chain_notrunc'], ['TTsemi_chain_notrunc'], r'as above, no weight truncation',
     r'$\pt^{W_h}>180\GeV$', r'LHE only: the truncation test of the unpolarized chain (Section~\ref{sec:sim:pol})'),
    ('TTsemi', ['TTsemi'], ['TTsemi'], 'MadSpin', r'$\pt^t>200\GeV$', 'earlier studies, superseded by the 4M set'),
    ('TTsemi\\_ext1', ['TTsemi_ext1'], ['TTsemi_ext1'], 'MadSpin', r'$\pt^t>200\GeV$', r'leptonic--hadronic comparison (Section~\ref{sec:truthrho}), training of the learned observables'),
    ('TTsemi\\_pt450', ['TTsemi_pt450'], ['TTsemi_pt450'], 'MadSpin', r'$\pt^t>450\GeV$', 'merged regime'),
]


def seed(sample):
    for banner in glob.glob(os.path.join(GEN, sample, 'Events', 'run_*', '*_banner.txt')):
        for line in open(banner):
            if '= iseed' in line:
                return line.split('=')[0].strip()
    return '--'


def nEvents(records):
    """Showered events summed over the records' metadata (vpolcommon.meta, also for records only on EOS), and the LO
    cross section in pb (MadGraph's; 'various' if the records differ by more than 1%); None where a record's metadata is missing."""
    n, xs = 0, []
    for r in records:
        try:
            m = vc.meta(r)
            n += m['nEvents']
            xs.append(m['sigma_pb'])
        except (OSError, KeyError):
            return None, None
    return n, (np.mean(xs) if np.ptp(xs) < 0.01 * np.mean(xs) else 'various')


def seeds(samples):
    s = sorted(int(x) for x in (seed(smp) for smp in samples) if x != '--')
    if not s:
        return '--'
    return str(s[0]) if len(s) == 1 else ('%d--%d' % (s[0], s[-1]) if s == list(range(s[0], s[-1] + 1)) else
                                          ', '.join(map(str, s)))


def main():
    rows, numbers = [], {}
    for name, lheSamples, records, mode, cut, use in SAMPLES:
        n, xs = nEvents(records)
        if lheSamples == INCL and xs is not None:
            numbers['gsXsecIncl'] = '%.1f' % xs
        rows.append('\\code{%s} & %s & %s & %s & %s & %s & %s \\\\' % (
            name, mode, cut, '--' if n is None else '{:,}'.format(n), '--' if xs is None else (xs if isinstance(xs, str) else '%.2f' % xs),
            seeds(lheSamples), use))
    anNumbers.writeNumbers('numbers_gensamples.tex', numbers, __file__)
    anNumbers.writeTable('gensamples_table.tex', 'lllrrrl',
                         'Sample & production & requirement & events & $\\sigma_{\\mathrm{LO}}$ [pb] & seed & use \\\\', rows,
                         __file__)


if __name__ == '__main__':
    main()
