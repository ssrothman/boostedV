"""Tables of the lepton-selection appendix (inventory, all-variant scan) from the `leptonStudy.py --json` results (one json.gz per sample
in step2_results/). Writes appendix_leptons_table_{inventory,scan_*}.tex; the binned figures and tables are written by make_step2_binned.py.

    source mambaforge dev; python3 make_step2_results.py
"""
import glob
import gzip
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import yaml  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = [  # (file stem, label, group)
    ('DYto2L-4Jets_MLL-50_LHEVpt0to200_MLM', 'DY, LHE $V\\,\\pt < 200$', 'DY'),
    ('DYto2L-4Jets_MLL-50_PTLL-200to400_MLM', 'DY, $\\ptll$ 200--400', 'DY'),
    ('DYto2L-4Jets_MLL-50_PTLL-400to600_MLM', 'DY, $\\ptll$ 400--600', 'DY'),
    ('DYto2L-4Jets_MLL-50_PTLL-600_MLM', 'DY, $\\ptll > 600$', 'DY'),
    ('ZZto2L2Q_powheg', '$ZZ\\to2\\ell2q$', 'ZV'), ('WZto2L2Q_powheg', '$WZ\\to2\\ell2q$', 'ZV'),
    ('ZH_Hto2B_Zto2L_powheg', '$ZH$, $H\\to b\\bar b$', 'ZH'), ('ZH_Hto2C_Zto2L_powheg', '$ZH$, $H\\to c\\bar c$', 'ZH'),
    ('ZH_Hto2Glu_Zto2L_minlo', '$ZH$, $H\\to gg$', 'ZH'), ('ggZH_Hto2B_Zto2L_powheg', '$ggZH$, $H\\to b\\bar b$', 'ZH'),
    ('ggZH_Hto2C_Zto2L_powheg', '$ggZH$, $H\\to c\\bar c$', 'ZH'), ('ggZH_Hto2Glu_Zto2L_powheg', '$ggZH$, $H\\to gg$', 'ZH'),
    ('ZZto4L_powheg', '$ZZ\\to4\\ell$', 'bkg'), ('WZto3LNu_powheg', '$WZ\\to3\\ell\\nu$', 'bkg'), ('WWto2L2Nu_powheg', '$WW$', 'bkg'),
    ('TTto2L2Nu_powheg', '$t\\bar t$', 'bkg'), ('TWminusto2L2Nu_powheg', '$tW^-$', 'bkg'), ('TbarWplusto2L2Nu_powheg', '$\\bar tW^+$', 'bkg')]
BLUE, ORANGE, INK, GRID = '#2a78d6', '#eb6834', '#0b0b0b', '#d9d8d4'


def tex(name):
    return '\\code{%s}' % name.replace('_', '\\_')


def load():
    out = {}
    for stem, label, group in SAMPLES:
        path = os.path.join(HERE, 'step2_results', stem + '.json.gz')
        if os.path.exists(path):
            d = json.load(gzip.open(path, 'rt'))
            d['byVariant'] = {r['variant']: r for r in d['rows']}
            out[stem] = d
    return out


def inventoryTable():
    """Jobs merged of the CRAB task, and the events of the sample processed (generator count) and written, from step2_results/jobs.csv."""
    import csv
    jobs = {r['sample']: r for r in csv.DictReader(open(os.path.join(HERE, 'step2_results', 'jobs.csv')))}
    with open(os.path.join(HERE, 'appendix_leptons_table_inventory.tex'), 'w') as f:
        f.write('\\begin{tabular}{lrrr}\n\\toprule\nSample & Jobs merged / submitted & Events processed & Events written \\\\\n\\midrule\n')
        for k, label, _ in SAMPLES:
            r = jobs[k]
            f.write('%s & %s / %s & %s & %s \\\\\n' % (label, r['jobsMerged'], r['jobsTotal'],
                                                  format(int(r['genEventCount']), ',').replace(',', '\\,'),
                                                  format(int(r['eventsWritten']), ',').replace(',', '\\,')))
        f.write('\\bottomrule\n\\end{tabular}\n')


SCAN_COLS = [('ZZto2L2Q_powheg', '$ZZ$'), ('ZH_Hto2B_Zto2L_powheg', '$ZH\\to b\\bar b$'),
             ('DYto2L-4Jets_MLL-50_PTLL-400to600_MLM', 'DY 400--600'), ('DYto2L-4Jets_MLL-50_PTLL-600_MLM', 'DY $>$ 600')]
SCAN_BKG = ['WWto2L2Nu_powheg', 'TTto2L2Nu_powheg', 'TWminusto2L2Nu_powheg', 'TbarWplusto2L2Nu_powheg']


def scanTables(res):
    """One longtable per flavour for every variant: efficiency in four samples, and the yield per fb^-1 of selected fake pairs of the
    processes without a Z (sum of sigma x wrong / notLepton rate over WW, ttbar, tW)."""
    xs = {k: v['xsec'] for k, v in yaml.safe_load(open(os.path.join(HERE, '..', '..', 'analysis', 'xsec.yaml'))).items()
          if v and v.get('xsec')}
    names = [r['variant'] for r in res[SCAN_COLS[0][0]]['rows'] if '+' not in r['variant']]   # the 95 production variants, not the derived selections
    rows = []
    for n in names:
        eff = [res[k]['byVariant'][n]['eff'] for k, _ in SCAN_COLS]
        wrong = sum(xs[b] * 1000 * res[b]['byVariant'][n]['wrongRate'] for b in SCAN_BKG)       # pb -> fb
        notlep = sum(xs[b] * 1000 * res[b]['byVariant'][n]['notLeptonRate'] for b in SCAN_BKG)
        rows.append((n, eff, wrong, notlep))
    with open(os.path.join(HERE, 'step2_results', 'variant_scan.csv'), 'w') as f:
        f.write('variant,' + ','.join('eff_' + k for k, _ in SCAN_COLS) + ',nonZ_wrong_per_fb,nonZ_notLepton_per_fb\n')
        for n, eff, w, nl in rows:
            f.write('%s,%s,%.6g,%.6g\n' % (n, ','.join('%.5f' % e for e in eff), w, nl))
    for flav, prefix in (('mu', 'mu_'), ('el', 'el_')):
        with open(os.path.join(HERE, 'appendix_leptons_table_scan_%s.tex' % flav), 'w') as f:
            f.write('\\begin{longtable}{l' + 'c' * len(SCAN_COLS) + 'rr}\n\\toprule\nVariant & ' + ' & '.join(l for _, l in SCAN_COLS) +
                    ' & wrong & not lepton \\\\\n\\midrule\n\\endhead\n')
            for n, eff, w, nl in rows:
                if n.startswith(prefix):
                    f.write('%s & %s & %.0f & %.1f \\\\\n' % (tex(n), ' & '.join('%.3f' % e for e in eff), w, nl))
            f.write('\\bottomrule\n\\end{longtable}\n')


if __name__ == '__main__':
    res = load()
    print('samples:', len(res), 'of', len(SAMPLES))
    scanTables(res)
    inventoryTable()
