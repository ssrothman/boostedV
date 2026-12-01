"""Figures and tables of the lepton-selection appendix that come from the Drell-Yan production with every candidate stored (CRAB tag
20261122_zxcareful-step2b2; `leptonStudy.py --variants ZX_careful_step2b.yaml --json`, one json.gz per sample in step2b_results/):
per-lepton reconstruction, identification and misidentification (A.5.2), the pair-level variants around the nominal selections (A.5.3) and the
resolution with the dressing schemes (A.5.4). Writes figures/lepton*.pdf and appendix_leptons_table_b_*.tex, and step2b_results/numbers.json.

    mambaforge dev python; python3 make_step2b.py
"""
import glob
import gzip
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'analysis', 'studies'))
import make_step2_binned as mb  # noqa: E402
import leptonStudy as ls  # noqa: E402

DY, PALETTE, EDGES, CENTERS = mb.DY, mb.PALETTE, mb.EDGES, mb.CENTERS
PTL = ls.PTL_EDGES
PTL_CENTERS = np.sqrt(PTL[1:] * PTL[:-1])


def loadB(directory):
    out = {}
    for path in glob.glob(os.path.join(HERE, directory, '*.json.gz')):
        d = json.load(gzip.open(path, 'rt'))
        out[d['sample']] = d
    return out


# ---- per-lepton ----
def lep(res, xs, kind, flav, sel):
    """Weighted (value, sum of squared weighted errors) of perLepton[flav][kind][sel(+2)] summed over the DY slices, in bins of PTL."""
    v = sum(mb.scale(res, xs, s) * np.asarray(res[s]['binned']['perLepton'][flav][kind][sel]) for s in DY if s in res)
    v2 = sum(mb.scale(res, xs, s) ** 2 * np.asarray(res[s]['binned']['perLepton'][flav][kind][sel + '2']) for s in DY if s in res)
    return v, v2


def genChain(res, xs, flav, sel):
    """Fraction of the generator leptons (dressed pT bins, in the acceptance) that have a candidate passing `sel`; binomial error (counts of the
    weighted sums, sum w^2 not stored for these: the error uses the effective entries of the denominator)."""
    num = sum(mb.scale(res, xs, s) * np.asarray(res[s]['binned']['perLepton'][flav]['gen'][sel]) for s in DY if s in res)
    den = sum(mb.scale(res, xs, s) * np.asarray(res[s]['binned']['perLepton'][flav]['gen']['den']) for s in DY if s in res)
    raw = sum(np.asarray(res[s]['binned']['perLepton'][flav]['gen']['den']) for s in DY if s in res)
    with np.errstate(divide='ignore', invalid='ignore'):
        eff = num / den
        return eff, np.sqrt(np.maximum(eff * (1 - eff), 0) / np.maximum(raw, 1))


def passFraction(res, xs, flav, kind, sel):
    """Fraction of the prompt (or non-prompt) candidates that pass `sel`, with the weighted binomial error."""
    n, n2 = lep(res, xs, kind, flav, 'candidate')
    k, k2 = lep(res, xs, kind, flav, sel)
    with np.errstate(divide='ignore', invalid='ignore'):
        f = k / n
        return f, np.sqrt(np.maximum(f * (1 - f), 0) * n2) / n


def leptonFigure(res, xs, flav, groups, name):
    """Rows: the chain from the generator lepton (reconstructed, then passing the selection; dressed pT), the identification efficiency of the prompt
    candidates (generator pT) and the fraction of the non-prompt candidates that pass (reco pT). One column per group of selections."""
    fig, axes = plt.subplots(3, len(groups), figsize=(3.7 * len(groups), 8.0), sharex=True, squeeze=False)
    for col, (title, sels) in enumerate(groups):
        for i, sel in enumerate(sels):
            c = PALETTE[i % len(PALETTE)]
            x = PTL_CENTERS * (1 + 0.015 * i)
            e, err = genChain(res, xs, flav, sel)
            axes[0][col].errorbar(x, e, yerr=err, marker='o', ms=3, lw=1.0, color=c, elinewidth=0.8, capsize=1.5, label=sel)
            f, ferr = passFraction(res, xs, flav, 'prompt', sel)
            axes[1][col].errorbar(x, f, yerr=ferr, marker='o', ms=3, lw=1.0, color=c, elinewidth=0.8, capsize=1.5)
            f, ferr = passFraction(res, xs, flav, 'nonprompt', sel)
            mb.stepErr(axes[2][col], x, f, ferr, c, log=True)
        axes[0][col].set_title(title, fontsize=8)
        axes[0][col].legend(fontsize=5.5, frameon=False, loc='lower left')
        axes[2][col].set_yscale('log')
        axes[2][col].set_xlabel('lepton $p_T$ [GeV]', fontsize=8)
        for r in range(3):
            axes[r][col].set_xscale('log')
            axes[r][col].set_xticks(PTL[1:-1])
            axes[r][col].set_xticklabels(['%g' % e for e in PTL[1:-1]], fontsize=6)
            axes[r][col].minorticks_off()
            mb.style(axes[r][col])
    axes[0][0].set_ylabel('generator leptons with a candidate\nthat passes (dressed $p_T$)', fontsize=7)
    axes[1][0].set_ylabel('prompt candidates that pass\n(generator $p_T$)', fontsize=7)
    axes[2][0].set_ylabel('non-prompt candidates that pass\n(reco $p_T$)', fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', name))
    plt.close(fig)


MU_GROUPS = [('muon identification', ['candidate', 'loose', 'medium', 'tight', 'highpt', 'trkhighpt']),
             ('muon isolation and impact parameter', ['loose', 'loose+ip', 'loose+ip+pfLoose', 'loose+ip+miniLoose', 'highpt', 'highpt+miniLoose',
                                                      'highpt+tkLoose'])]
EL_GROUPS = [('electron identification', ['candidate', 'veto', 'loose', 'medium', 'tight', 'mvaIso80', 'mvaNoIso80']),
             ('electron impact parameter', ['loose', 'loose+ip', 'medium', 'medium+ip'])]


def leptonTable(res, xs, flav, sels, fname):
    """Coarse pT(l) bins (5-20, 20-50, 50-200, 200-1000): the three rows of leptonFigure as numbers."""
    bins = [(0, 2, '5--20'), (2, 4, '20--50'), (4, 6, '50--200'), (6, 8, '200--1000')]
    with open(os.path.join(HERE, fname), 'w') as f:
        f.write('\\begin{tabular}{l' + 'c' * (3 * len(bins)) + '}\n\\toprule\n')
        f.write('& ' + ' & '.join('\\multicolumn{%d}{c}{%s}' % (len(bins), t) for t in ('generator lepton: candidate passes', 'prompt candidate passes',
                                                                                      'non-prompt candidate passes')) + ' \\\\\n')
        f.write('Selection & ' + ' & '.join(' & '.join(b[2] for b in bins) for _ in range(3)) + ' \\\\\n\\midrule\n')
        for sel in sels:
            cells = []
            for kind in ('gen', 'prompt', 'nonprompt'):
                if kind == 'gen':
                    num = sum(mb.scale(res, xs, s) * np.asarray(res[s]['binned']['perLepton'][flav]['gen'][sel]) for s in DY if s in res)
                    den = sum(mb.scale(res, xs, s) * np.asarray(res[s]['binned']['perLepton'][flav]['gen']['den']) for s in DY if s in res)
                else:
                    num = lep(res, xs, kind, flav, sel)[0]
                    den = lep(res, xs, kind, flav, 'candidate')[0]
                for a, b, _ in bins:
                    cells.append('%.3f' % (num[a:b].sum() / den[a:b].sum()) if den[a:b].sum() > 0 else '--')
            f.write('%s & %s \\\\\n' % (mb.tex(sel), ' & '.join(cells)))
        f.write('\\bottomrule\n\\end{tabular}\n')


# ---- pair-level variants of the production ----
def pairTable(res, xs, rows, fname):
    """Efficiency in the reco-level acceptance of the nominal selection (DY, all slices; generator pT(ll)) and the DY pairs with a non-prompt or
    wrong lepton per fb^-1 (all DY slices; reco pT(ll)), in the coarse bins of pT(ll)."""
    with open(os.path.join(HERE, fname), 'w') as f:
        f.write('\\begin{tabular}{l' + 'c' * len(mb.COARSE) + 'r' * len(mb.COARSE) + '}\n\\toprule\n')
        f.write('& \\multicolumn{%d}{c}{efficiency} & \\multicolumn{%d}{c}{DY pairs without a true $Z$, per fb$^{-1}$} \\\\\n' % (len(mb.COARSE), len(mb.COARSE)))
        f.write('Variant & ' + ' & '.join(c[2] for c in mb.COARSE) + ' & ' + ' & '.join(c[2] for c in mb.COARSE) + ' \\\\\n\\midrule\n')
        for v in rows:
            den = mb.combined(res, xs, DY, lambda d: d['binned']['summary'][v]['denReco'])
            true = mb.combined(res, xs, DY, lambda d: d['binned']['summary'][v]['trueReco'])
            fake = mb.fakeCurve(res, xs, DY, v, reco=True)[0]
            eff = [('%.3f' % (true[a:b].sum() / den[a:b].sum())) if true[a:b].sum() > 5e-4 * den[a:b].sum() else '--' for a, b, _ in mb.COARSE]
            fk = [('%.0f' % fake[a:b].sum()) if fake[a:b].sum() >= 10 else '%.1f' % fake[a:b].sum() for a, b, _ in mb.COARSE]
            f.write('%s & %s & %s \\\\\n' % (mb.tex(v), ' & '.join(eff), ' & '.join(fk)))
        f.write('\\bottomrule\n\\end{tabular}\n')


# ---- resolution with the dressing schemes ----
DRESS = {'mu': [('bare', 'mu_source_A_hybrid'), ('cone 0.1', 'mu_source_A_hybrid_dress01'), ('cone 0.3', 'mu_source_A_hybrid_dress03'),
                ('FSR', 'mu_source_A_hybrid_dressFsr')],
         'el': [('bare', 'el_source_M_smeared'), ('cone 0.1', 'el_source_M_smeared_dress01'), ('cone 0.3', 'el_source_M_smeared_dress03'),
                ('FSR', 'el_source_M_smeared_dressFsr')]}


def dressingFigure(res, xs, notes, flav):
    """Rows: width and median of the pair mass and of the pair pT; columns: the generator reference (hard-process, undressed, dressed); curves: the dressing
    of the reco leptons."""
    quantities = [('pairMass', 'median'), ('pairMass', 'width'), ('pairPt', 'median'), ('pairPt', 'width')]
    fig, axes = plt.subplots(len(quantities), 3, figsize=(10.5, 2.7 * len(quantities)), squeeze=False)
    samples = [s for s in DY if s in res]
    for col, level in enumerate(('hard', 'post', 'dress')):
        for row, (q, what) in enumerate(quantities):
            ax = axes[row][col]
            for i, (label, scheme) in enumerate(DRESS[flav]):
                y, e = mb.resolutionCurve(res, xs, samples, scheme, level, q, what)
                ax.errorbar(CENTERS * (1 + 0.02 * i), y, yerr=e, marker=('o', 's', '^', 'D')[i], ms=3, lw=1.0, color=PALETTE[i], elinewidth=0.8, capsize=1.5,
                            label=label if (row, col) == (0, 0) else None)
                notes.setdefault('dressing', {}).setdefault(flav, {}).setdefault(level, {}).setdefault('%s_%s' % (q, what), {})[label] = {'value': y, 'err': e}
            ax.set_xscale('log')
            ax.set_xticks(EDGES[1:-1])
            ax.set_xticklabels(['%g' % x for x in EDGES[1:-1]], fontsize=6, rotation=60)
            ax.minorticks_off()
            ax.set_title('%s of %s, vs %s' % (what, mb.LABEL[q][0], {'hard': 'hard-process', 'post': 'undressed', 'dress': 'dressed'}[level]), fontsize=7)
            if row == len(quantities) - 1:
                ax.set_xlabel('dilepton $p_T$ (dressed generator) [GeV]', fontsize=7)
            mb.style(ax)
    axes[0][0].legend(fontsize=6, frameon=False, title='reco dressing', title_fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', 'leptonRes_%s_dressing.pdf' % flav))
    plt.close(fig)


def dressingTable(res, xs, flav, fname):
    """Efficiency (loose acceptance, generator pT(ll)) and the pair-mass and pair-pT widths and medians against the dressed generator pair, per scheme."""
    samples = [s for s in DY if s in res]
    with open(os.path.join(HERE, fname), 'w') as f:
        f.write('\\begin{tabular}{lcccccc}\n\\toprule\nreco dressing & eff.\\ 0--100 & eff.\\ 200--400 & $m$ median [\\%] & $m$ width [\\%] & '
                '$p_T$ median [\\%] & $p_T$ width [\\%] \\\\\n\\midrule\n')
        for label, scheme in DRESS[flav]:
            den = mb.combined(res, xs, DY, lambda d: d['binned']['summary'][scheme]['den'])
            true = mb.combined(res, xs, DY, lambda d: d['binned']['summary'][scheme]['true'])
            e = lambda a, b: true[a:b].sum() / den[a:b].sum()
            cells = ['%.3f' % e(0, 4), '%.3f' % e(6, 8)]
            for q in ('pairMass', 'pairPt'):
                for what in ('median', 'width'):
                    # the 100--150 GeV bin of pT(ll)
                    y, _ = mb.resolutionCurve(res, xs, samples, scheme, 'dress', q, what, nBoot=1)
                    cells.append('%.2f' % (100 * y[4]))
            f.write('%s & %s \\\\\n' % (label, ' & '.join(cells)))
        f.write('\\bottomrule\n\\end{tabular}\n')


def inventory(workDir, fname):
    """Jobs merged and missing and events processed per sample, from the merge.py sample.json of a production; no table if the work directory is absent."""
    rows = []
    for sample in DY:
        path = os.path.join(workDir, sample, 'merged', 'sample.json')
        if os.path.exists(path):
            d = json.load(open(path))
            rows.append((sample, len(d['jobs']), len(d['jobs']) + len(d['missing']), d['genEventCount'], d['eventsWritten']))
    if not rows:
        return
    with open(os.path.join(HERE, fname), 'w') as f:
        f.write('\\begin{tabular}{lrrrr}\n\\toprule\nSample & jobs merged & jobs submitted & events processed [$10^6$] & events written [$10^6$] \\\\\n\\midrule\n')
        for r in rows:
            f.write('\\code{%s} & %d & %d & %.1f & %.1f \\\\\n' % (r[0].replace('_', '\\_'), r[1], r[2], r[3] / 1e6, r[4] / 1e6))
        f.write('\\bottomrule\n\\end{tabular}\n')


if __name__ == '__main__':
    directory = sys.argv[1] if len(sys.argv) > 1 else 'step2b_results'
    res, xs = loadB(directory), mb.xsecs()
    print('samples:', sorted(res))
    notes = {}
    for flav, label, groups in (('13', 'mu', MU_GROUPS), ('11', 'el', EL_GROUPS)):
        leptonFigure(res, xs, flav, groups, 'leptonPerLepton_%s.pdf' % label)
        ordered = list(dict.fromkeys(x for g in groups for x in g[1]))        # unique, in the order of the figure
        leptonTable(res, xs, flav, ordered, 'appendix_leptons_table_b_perlepton_%s.tex' % label)
    for flav in ('mu', 'el'):
        dressingFigure(res, xs, notes, flav)
        dressingTable(res, xs, flav, 'appendix_leptons_table_b_dressing_%s.tex' % flav)
    pairTable(res, xs, ['mu_source_A_hybrid', 'mu_source_A_tunep', 'mu_source_A_hybrid_nocorr', 'mu_source_B_hybrid', 'mu_pair_scalarSum', 'mu_pair_samesign', 'mu_pair_pairPt100', 'mu_pair_dR0p1'], 'appendix_leptons_table_b_pair_mu.tex')
    pairTable(res, xs, ['el_source_M_smeared', 'el_source_M_raw', 'el_pair_scalarSum', 'el_pair_samesign', 'el_pair_pairPt100', 'el_pair_dR0p1'], 'appendix_leptons_table_b_pair_el.tex')
    pairTable(res, xs, ['el_id33_none', 'el_id33_veto', 'el_id33_loose', 'el_id33_medium', 'el_id33_tight', 'el_id33_mvaIsoWP80', 'el_id33_mvaIsoWP90',
                        'el_id33_mvaNoIsoWP80', 'el_id33_mvaNoIsoWP90', 'el_id33_mvaNoIsoWP80Stored', 'el_id33_mvaNoIsoWP90Stored'], 'appendix_leptons_table_b_elid33.tex')
    inventory(os.path.join(HERE, '..', '..', 'simulation', 'production', 'work', '20261122_zxcareful-step2b2'), 'appendix_leptons_table_b_inventory.tex')
    os.makedirs(os.path.join(HERE, 'step2b_results'), exist_ok=True)
    json.dump(notes, open(os.path.join(HERE, 'step2b_results', 'numbers.json'), 'w'), default=lambda x: x.tolist() if hasattr(x, 'tolist') else float(x))
