"""Tables and figures of the lepton-selection appendix from the production results of `leptonStudy.py --json` (one JSON per sample in
step2_results/). Writes appendix_leptons_table_*.tex and figures/lepton*.pdf.

    source mambaforge dev; python3 make_step2_results.py
"""
import glob
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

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
KEY = ['mu_id_none', 'mu_id_loose', 'mu_id_medium', 'mu_id_tight', 'mu_id_highpt', 'mu_highpt_TkIsoLoose',
       'el_id_none', 'el_id_veto', 'el_id_medium', 'el_id_tight', 'el_id_mvaIsoWP80', 'el_id_mvaNoIsoWP80', 'el_id_mvaNoIsoWP80Stored']
NOMINAL = ['mu_highpt_TkIsoLoose', 'el_id_tight']
BLUE, ORANGE, INK, GRID = '#2a78d6', '#eb6834', '#0b0b0b', '#d9d8d4'


def tex(name):
    return '\\code{%s}' % name.replace('_', '\\_')


def load():
    out = {}
    for stem, label, group in SAMPLES:
        path = os.path.join(HERE, 'step2_results', stem + '.json')
        if os.path.exists(path):
            d = json.load(open(path))
            d['byVariant'] = {r['variant']: r for r in d['rows']}
            out[stem] = d
    return out


def efficiencyTable(res):
    cols = [s for s in SAMPLES if s[2] in ('DY', 'ZV', 'ZH') and s[0] in res]
    with open(os.path.join(HERE, 'appendix_leptons_table_eff.tex'), 'w') as f:
        f.write('\\begin{tabular}{l' + 'c' * len(cols) + '}\n\\toprule\nVariant & ' + ' & '.join(l for _, l, _ in cols) + ' \\\\\n\\midrule\n')
        for v in KEY:
            cells = []
            for k, _, _ in cols:
                r = res[k]['byVariant'][v]
                cells.append('%.3f' % r['eff'] if r['den'] > 0 else '---')
            f.write('%s & %s \\\\\n' % (tex(v), ' & '.join(cells)))
        f.write('\\bottomrule\n\\end{tabular}\n')


def fakeTable(res):
    with open(os.path.join(HERE, 'appendix_leptons_table_fakes.tex'), 'w') as f:
        f.write('\\begin{tabular}{l' + 'cc' * len(NOMINAL) + '}\n\\toprule\n& ' + ' & '.join(
            '\\multicolumn{2}{c}{%s}' % tex(v) for v in NOMINAL) + ' \\\\\nSample & ' + ' & '.join(['wrong', 'not lepton'] * len(NOMINAL)) +
                ' \\\\\n\\midrule\n')
        for k, label, _ in SAMPLES:
            if k in res:
                cells = []
                for v in NOMINAL:
                    r = res[k]['byVariant'][v]
                    cells += ['%.1e' % r['wrongRate'], '%.1e' % r['notLeptonRate']]
                f.write('%s & %s \\\\\n' % (label, ' & '.join(cells)))
        f.write('\\bottomrule\n\\end{tabular}\n')


def resolutionTable(res):
    with open(os.path.join(HERE, 'appendix_leptons_table_res.tex'), 'w') as f:
        f.write('\\begin{tabular}{llccc}\n\\toprule\nSample & Variant & $n$ & $m_{\\ell\\ell}$ median / width & $\\pt^{\\ell\\ell}$ median / width \\\\\n\\midrule\n')
        for k, label, group in SAMPLES:
            if group == 'DY' and k in res:
                for v in NOMINAL:
                    r = res[k]['resolution'][v]
                    f.write('%s & %s & %d & %+.4f / %.4f & %+.4f / %.4f \\\\\n' % (
                        label, tex(v), r['n'], r['mass'][0], r['mass'][1], r['pt'][0], r['pt'][1]))
        f.write('\\bottomrule\n\\end{tabular}\n')


def style(ax):
    ax.grid(axis='x', color=GRID, lw=0.6)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=8)


def idFigure(res):
    ids = [v for v in KEY if not v.endswith('Stored')]
    keys = [k for k in ('DYto2L-4Jets_MLL-50_LHEVpt0to200_MLM', 'DYto2L-4Jets_MLL-50_PTLL-400to600_MLM') if k in res]
    labels = {k: l for k, l, _ in SAMPLES}
    fig, axes = plt.subplots(1, len(keys), figsize=(9.0, 4.2), sharey=True, squeeze=False)
    for ax, key in zip(axes[0], keys):
        y = np.arange(len(ids))[::-1]
        for yi, v in zip(y, ids):
            r = res[key]['byVariant'][v]
            ax.errorbar(r['eff'], yi, xerr=r['effErr'], fmt='o', color=BLUE if v.startswith('mu_') else ORANGE, ms=5, lw=1.2, capsize=0)
        ax.set_yticks(y)
        ax.set_yticklabels([v.replace('_', ' ') for v in ids], fontsize=8)
        ax.set_xlim(0, 1.05)
        ax.set_xlabel('efficiency (true $Z$ pair / gen $Z\\to\\ell\\ell$ in acceptance)', fontsize=8)
        ax.set_title(labels[key].replace('$', '').replace('\\ptll', 'pT(ll)').replace('\\,\\pt', ' pT').replace('\\', ''), fontsize=9)
        style(ax)
    fig.tight_layout()
    os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
    fig.savefig(os.path.join(HERE, 'figures', 'leptonID_eff.pdf'))


def triggerFigure(res):
    """Efficiency of the trigger sets against the leading dressed gen lepton pt; muons (left) and electrons (right), one sample each."""
    key = 'ZZto2L2Q_powheg' if 'ZZto2L2Q_powheg' in res else None
    if key is None:
        return
    edges = np.array(res[key]['ptEdges'], dtype=float)
    centers = 0.5 * (edges[1:] + edges[:-1])
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.8), sharey=True)
    palette = ['#2a78d6', '#eb6834', '#1baa6e', '#8a5cd0', '#b3830b', '#0b0b0b']
    for ax, (flav, title) in zip(axes, (('13', 'muons'), ('11', 'electrons'))):
        t = res[key]['trigger'][flav]
        den, den2 = np.array(t['den']), np.array(t['den2'])
        for c, (name, num) in zip(palette, t['num'].items()):
            with np.errstate(divide='ignore', invalid='ignore'):
                eff = np.array(num) / den
                err = np.sqrt(np.maximum(eff * (1 - eff), 0) * den2) / den
            ax.errorbar(np.arange(len(centers)) + 0.0, eff, yerr=err, marker='o', ms=4, lw=1.2, color=c, label=name)
        ax.set_xticks(range(len(centers)))
        ax.set_xticklabels(['%g-%g' % (a, b) for a, b in zip(edges[:-1], edges[1:])], fontsize=7)
        ax.set_xlabel('leading dressed gen lepton $p_T$ [GeV]', fontsize=8)
        ax.set_title(title, fontsize=9)
        ax.set_ylim(0, 1.05)
        ax.legend(fontsize=6, loc='lower right', frameon=False)
        ax.grid(axis='y', color=GRID, lw=0.6)
        ax.tick_params(labelsize=8)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel('trigger efficiency', fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', 'leptonTrigger_eff.pdf'))


if __name__ == '__main__':
    res = load()
    print('samples:', len(res), 'of', len(SAMPLES))
    efficiencyTable(res)
    fakeTable(res)
    resolutionTable(res)
    idFigure(res)
    triggerFigure(res)
