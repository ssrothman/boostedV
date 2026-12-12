"""Part_system labels of shower files against a Pythia reference file (showerval.labelChecks) with fixed criteria:
the truth lepton's match carries lepW in >= 97% of events; the fraction of b-hadron decay products with bTop is
within 0.03 of 2 / (b hadrons per event), the share of the two top-decay b quarks;
hadW and lepW particles per event within 30% of the reference; ISR, MPI, remnant and bTop particles per event above
20% of the reference (Pythia ORs the bits over a whole string, Herwig over a cluster and its fission parent); 'other' below 1
and unlabelled 0 per event. Prints JSON with a pass flag per file.

Environment: mambaforge dev (PYTHONPATH with analysis and analysis/studies/vpol).
Usage: python3 labelCheck.py <reference.root> <shower.root> ...
"""
import json
import sys

import showerio as sio
import showerval as sv


def verdict(c, ref):
    r, p = ref['perEvent'], c['perEvent']
    tests = {
        'leptonLepW': (c['leptonLepW'] or 0) >= 0.97,
        'fromBbTop': abs((c['fromBbTop'] or 0) - c['fromBbTopExpected']) <= 0.03,
        'hadW,lepW': all(abs(p[k] / r[k] - 1) <= 0.30 for k in ('hadW', 'lepW')),
        'ISR,MPI,remnant,bTop': all(p[k] > 0.2 * r[k] for k in ('ISR', 'MPI', 'remnant', 'bTop')),
        'other,none': p['other'] < 1 and c['noneperEvent'] == 0,
    }
    return {'tests': tests, 'pass': all(tests.values())}


def main():
    ref = sv.labelChecks(sio.events(sys.argv[1]))
    out = {sys.argv[1]: ref}
    for f in sys.argv[2:]:
        c = sv.labelChecks(sio.events(f))
        out[f] = dict(c, **verdict(c, ref))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
