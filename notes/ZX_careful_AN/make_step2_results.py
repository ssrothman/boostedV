"""First-draft numbers of the lepton-selection appendix from the small local runs (300 input events each, one file per process; not
the production). Writes appendix_leptons_table_*.tex and figures/leptonID_eff.pdf.

    source mambaforge dev; python3 make_step2_results.py [DEVDIR]
"""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import yaml  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'analysis'))
import leptonStudy as ls  # noqa: E402

DEV = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/nobackup/boostedV/testdata/step2_dev')
SAMPLES = [('DY400', 'DY, $\\ptll$ 400--600'), ('DYincl', 'DY, LHE $V\\,\\pt < 200$'), ('ZZ4L', '$ZZ\\to4\\ell$'),
           ('WZ2L2Q', '$WZ\\to2\\ell2q$'), ('ZH', '$ZH$, $H\\to b\\bar b$'), ('ttbar', '$t\\bar t$'), ('WW', '$WW$')]
KEY = ['mu_id_none', 'mu_id_loose', 'mu_id_medium', 'mu_id_tight', 'mu_id_highpt', 'mu_highpt_TkIsoLoose',
       'el_id_none', 'el_id_veto', 'el_id_medium', 'el_id_tight', 'el_id_mvaIsoWP80', 'el_id_mvaNoIsoWP80', 'el_id_mvaNoIsoWP80Stored']
NOMINAL = ['mu_highpt_TkIsoLoose', 'el_id_tight']
variants = yaml.safe_load(open(os.path.join(ROOT, 'simulation/configs/ZX_careful_step2.yaml')))['variants']
names = [v['name'] for v in variants]
flav = [0 if n.startswith('mu_') else 1 for n in names]


def tex(name):
    return '\\code{%s}' % name.replace('_', '\\_')


results = {}
for key, label in SAMPLES:
    events, sumw = ls.load([os.path.join(DEV, key + '.root')])
    accept = {13: ls.inAcceptance(events['GenZ'], 13, (5, 5), 2.5), 11: ls.inAcceptance(events['GenZ'], 11, (5, 5), 2.5)}
    results[key] = dict(rows={r['variant']: r for r in ls.summarize(events, sumw, names, accept, flav)},
                        res={r['variant']: r for r in ls.resolution(events, names, flav)}, n=len(events['weight']), sumw=sumw)

# efficiency table: key variants x samples with a Z
with open(os.path.join(HERE, 'appendix_leptons_table_eff.tex'), 'w') as f:
    cols = [s for s in SAMPLES if s[0] not in ('ttbar', 'WW')]
    f.write('\\begin{tabular}{l' + 'c' * len(cols) + '}\n\\toprule\nVariant & ' + ' & '.join(l for _, l in cols) + ' \\\\\n\\midrule\n')
    for v in KEY:
        cells = []
        for k, _ in cols:
            r = results[k]['rows'][v]
            cells.append('%.2f $\\pm$ %.2f' % (r['eff'], r['effErr']) if r['den'] > 0 else '---')
        f.write('%s & %s \\\\\n' % (tex(v), ' & '.join(cells)))
    f.write('\\bottomrule\n\\end{tabular}\n')

# fake-rate table: nominal variants, per sample
with open(os.path.join(HERE, 'appendix_leptons_table_fakes.tex'), 'w') as f:
    f.write('\\begin{tabular}{l' + 'cc' * len(NOMINAL) + '}\n\\toprule\n& ' + ' & '.join(
        '\\multicolumn{2}{c}{%s}' % tex(v) for v in NOMINAL) + ' \\\\\nSample & ' + ' & '.join(['wrong', 'not lepton'] * len(NOMINAL)) +
            ' \\\\\n\\midrule\n')
    for k, label in SAMPLES:
        cells = []
        for v in NOMINAL:
            r = results[k]['rows'][v]
            cells += ['%.1e' % r['wrongRate'], '%.1e' % r['notLeptonRate']]
        f.write('%s & %s \\\\\n' % (label, ' & '.join(cells)))
    f.write('\\bottomrule\n\\end{tabular}\n')

# resolution table: nominal variants in the DY samples
with open(os.path.join(HERE, 'appendix_leptons_table_res.tex'), 'w') as f:
    f.write('\\begin{tabular}{llccc}\n\\toprule\nSample & Variant & $n$ & $m_{\\ell\\ell}$ median / width & $\\pt^{\\ell\\ell}$ median / width \\\\\n\\midrule\n')
    for k in ('DY400', 'DYincl'):
        for v in NOMINAL:
            r = results[k]['res'][v]
            f.write('%s & %s & %d & %+.4f / %.4f & %+.4f / %.4f \\\\\n' % (dict(SAMPLES)[k], tex(v), r['n'], r['massMedian'],
                                                                    r['massWidth'], r['ptMedian'], r['ptWidth']))
    f.write('\\bottomrule\n\\end{tabular}\n')

# figure: efficiency of the ID variants, DY inclusive and DY 400-600 as two panels of one row
BLUE, ORANGE, INK, GRID = '#2a78d6', '#eb6834', '#0b0b0b', '#d9d8d4'
ids = [v for v in KEY if not v.endswith('Stored')]
fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.2), sharey=True)
for ax, (key, label) in zip(axes, [s for s in SAMPLES if s[0] in ('DYincl', 'DY400')]):
    y = np.arange(len(ids))[::-1]
    for yi, v in zip(y, ids):
        r = results[key]['rows'][v]
        c = BLUE if v.startswith('mu_') else ORANGE
        ax.errorbar(r['eff'], yi, xerr=r['effErr'], fmt='o', color=c, ms=5, lw=1.2, capsize=0)
    ax.set_yticks(y)
    ax.set_yticklabels([v.replace('_', ' ') for v in ids], fontsize=8)
    ax.set_xlim(0, 1.05)
    ax.set_xlabel('efficiency (true $Z$ pair / gen $Z\\to\\ell\\ell$ in acceptance)', fontsize=8)
    ax.set_title(label.replace('$', '').replace('\\ptll', 'pT(ll)').replace('\\,\\pt', ' pT').replace('\\', ''), fontsize=9)
    ax.grid(axis='x', color=GRID, lw=0.6)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=8)
fig.text(0.01, 0.98, 'muon variants: blue; electron variants: orange; first-draft numbers (300 events per process)', fontsize=8,
         va='top', color='#52514e')
fig.tight_layout(rect=(0, 0, 1, 0.95))
os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
fig.savefig(os.path.join(HERE, 'figures', 'leptonID_eff.pdf'))
print({k: (v['n'], round(v['sumw'], 1)) for k, v in results.items()})
