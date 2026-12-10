"""Generator-level event selection mirroring the detector-level one (records.genSelection), tt l+jets: yields per
records.LUMI, the share of contained W jets, uncontained W jets, top jets and other jets among the candidates, for the
leading candidate jet and for the leading jet without a b quark inside, without and with the soft-drop mass window.

Environment: mambaforge dev (PYTHONPATH=<repo>/analysis:<this directory>). Input: records.RECORDS/TTsemi_ext1_{jets,
tt}.npz (top pT > 200 GeV at generation, no requirement on the W).
Outputs: genselection_table.tex, numbers_genselection.tex.
"""
import numpy as np

import anNumbers
import records as rec

SAMPLE = 'TTsemi_ext1'


def main():
    numbers, rows = {}, []
    d = rec.loadAllJets(SAMPLE, variants=False)
    w = d['w']
    W = d['matched'] & (d['dRb'] > 0.8)
    cats = {'contained': W & d['contained'], 'uncontained': W & ~d['contained'],
            'top': d['matched'] & (d['dRb'] <= 0.8), 'other': ~d['matched']}
    for choice, cname in (('leading', 'leading jet'), ('bveto', 'leading jet without $b$')):
        for window in (False, True):
            s = rec.genSelection(d, choice, window)
            tot = w[s].sum()
            share = {c: 100 * w[s & m].sum() / tot for c, m in cats.items()}
            rows.append('%s & %s & %.0f & %.0f\\%% & %.0f\\%% & %.0f\\%% & %.0f\\%% \\\\' % (
                cname, 'yes' if window else 'no', tot, share['contained'], share['uncontained'], share['top'],
                share['other']))
            key = ('Lead' if choice == 'leading' else 'Veto') + ('Win' if window else 'All')
            numbers['gsYield' + key] = '%.0f' % tot
            numbers['gsContained' + key] = '%.0f' % share['contained']
            numbers['gsUncontained' + key] = '%.0f' % share['uncontained']
            numbers['gsContainedYield' + key] = '%.0f' % w[s & cats['contained']].sum()
    anNumbers.writeTable('genselection_table.tex', 'llccccc',
                         'Candidate & $m_{\\mathrm{SD}}$ window & events per $100\\fbinv$ & contained $W$ & uncontained $W$ & '
                         'top jet & other \\\\', rows, __file__)
    anNumbers.writeNumbers('numbers_genselection.tex', numbers, __file__)


if __name__ == '__main__':
    main()
