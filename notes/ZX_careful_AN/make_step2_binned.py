"""Figures of the lepton-selection appendix (A.5.1 - A.5.4) from the binned counts of `leptonStudy.py --json X.json.gz`
(step2_results/*.json.gz). Writes figures/lepton*.pdf and step2_results/binned_numbers.json (the numbers quoted in the text).

    mambaforge dev python; python3 make_step2_binned.py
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
import yaml  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'analysis', 'studies'))
import leptonStudy as ls  # noqa: E402

DY = ['DYto2L-4Jets_MLL-50_LHEVpt0to200_MLM', 'DYto2L-4Jets_MLL-50_PTLL-200to400_MLM', 'DYto2L-4Jets_MLL-50_PTLL-400to600_MLM',
      'DYto2L-4Jets_MLL-50_PTLL-600_MLM']
BKG = ['WWto2L2Nu_powheg', 'TTto2L2Nu_powheg', 'TWminusto2L2Nu_powheg', 'TbarWplusto2L2Nu_powheg']
GROUPS = {'DY (all slices)': DY, 'ZH, H$\\to b\\bar b$': ['ZH_Hto2B_Zto2L_powheg'], '$ZZ\\to2\\ell2q$': ['ZZto2L2Q_powheg'],
          '$WZ\\to2\\ell2q$': ['WZto2L2Q_powheg']}
PALETTE = ['#2a78d6', '#eb6834', '#1baa6e', '#8a5cd0', '#b3830b', '#0b0b0b', '#c43c8a', '#5c8a2e', '#7a7a7a']
GRID = '#d9d8d4'
EDGES = ls.PTLL_EDGES
CENTERS = 0.5 * (EDGES[1:] + EDGES[:-1])


def load():
    out = {}
    for path in glob.glob(os.path.join(HERE, 'step2_results', '*.json.gz')):
        d = json.load(gzip.open(path, 'rt'))
        if 'wrongReco' not in next(iter(d['binned']['summary'].values())):
            print('skipping %s: written by an older leptonStudy.py (rerun it)' % d['sample'])
            continue
        out[d['sample']] = d
    return out


def xsecs():
    return {k: v['xsec'] for k, v in yaml.safe_load(open(os.path.join(HERE, '..', '..', 'analysis', 'xsec.yaml'))).items()
            if v and v.get('xsec')}


def scale(res, xs, sample):
    """fb of the sample per unit of generator weight: sigma [fb] / sum of weights, so a weighted count times it is events per fb^-1."""
    return xs[sample] * 1000.0 / res[sample]['sumw']


def combined(res, xs, samples, getter):
    """Sum over `samples` of scale x getter(sample record) (numpy arrays); missing samples are skipped."""
    tot = 0
    for s in samples:
        if s in res:
            tot = tot + scale(res, xs, s) * np.asarray(getter(res[s]), dtype=float)
    return tot


def effCurve(res, xs, samples, variant, reco=False):
    """Efficiency against the generator pT(ll); the denominator is the generator Z in the reco acceptance (`reco`) or in the loose acceptance.
    The error is the weighted binomial one, sqrt(eff (1 - eff) sum w^2) / sum w."""
    d, t = ('denReco', 'trueReco') if reco else ('den', 'true')
    s = lambda key: combined(res, xs, samples, lambda x: x['binned']['summary'][variant][key])
    den, true = s(d), s(t)
    den2 = sum(scale(res, xs, x) ** 2 * np.asarray(res[x]['binned']['summary'][variant]['denReco2' if reco else 'den2']) for x in samples if x in res)
    with np.errstate(divide='ignore', invalid='ignore'):
        eff = true / den
        err = np.sqrt(np.maximum(eff * (1 - eff), 0) * den2) / den
    return eff, err


def fakeCurve(res, xs, samples, variant, reco=False, kinds=('wrong', 'notLepton')):
    """(yield, error) of fake pairs per fb^-1 per bin of the reco pair pt, summed over `kinds` ('wrong', 'notLepton'); `reco`: the pairs that pass
    the nominal thresholds and window (wrongReco, notLeptonReco). The error is sqrt(sum of (sigma/sum w * w)^2)."""
    keys = [k + ('Reco' if reco else '') for k in kinds]
    y = sum(combined(res, xs, samples, lambda d, k=k: d['binned']['summary'][variant][k]) for k in keys)
    var = sum(sum(scale(res, xs, x) ** 2 * np.asarray(res[x]['binned']['summary'][variant][k + '2']) for x in samples if x in res) for k in keys)
    return y, np.sqrt(var)


def plainTicks(ax):
    ax.set_xticks([0, 50, 100, 200, 400, 1000])
    ax.set_xticklabels(['0', '50', '100', '200', '400', '1000'])
    ax.minorticks_off()


def style(ax):
    ax.grid(color=GRID, lw=0.5)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=7)


def stepErr(ax, x, y, err, color, ls='-', marker='o', label=None, log=False):
    """Points with error bars (clipped to the axis on a log scale)."""
    err = np.asarray(err, dtype=float)
    y = np.asarray(y, dtype=float)
    lo = np.minimum(err, np.maximum(y, 0) * 0.999) if log else err
    ax.errorbar(x, y, yerr=[lo, err], marker=marker, ms=3, lw=1.0, ls=ls, color=color, elinewidth=0.8, capsize=1.5, label=label)


def variantFigure(res, xs, groups, name, reco, effSamples=DY, fakeSamples=BKG, split=True, ratioTo=None):
    """One column per group of variants. Rows: efficiency against the generator pT(ll) (the reco-level acceptance if `reco`, else the loose one),
    and the fake yield per fb^-1 against the reco pT(ll): with `split` the two classes in separate rows (genuine prompt leptons that are not
    the Z pair, and pairs with at least one lepton that is not a prompt lepton), else their sum. `ratioTo` adds a row with the total
    fake yield relative to that variant. A group is (title, variants) or (title, variants, line styles)."""
    nrow = 1 + (2 if split else 1) + (1 if ratioTo else 0)
    fig, axes = plt.subplots(nrow, len(groups), figsize=(3.7 * len(groups), 2.6 * nrow + 0.6), sharex=True, squeeze=False)
    for col, group in enumerate(groups):
        title, variants = group[0], group[1]
        styles = group[2] if len(group) > 2 else {}
        for i, v in enumerate(variants):
            c, ls = styles.get(v, (PALETTE[i % len(PALETTE)], '-'))
            x = CENTERS * (1 + 0.012 * i)
            eff, err = effCurve(res, xs, effSamples, v, reco)
            stepErr(axes[0][col], x, eff, err, c, ls, label=v)
            if split:
                for r, kind in ((1, 'wrong'), (2, 'notLepton')):
                    y, e = fakeCurve(res, xs, fakeSamples, v, reco, (kind,))
                    stepErr(axes[r][col], x, y, e, c, ls, log=True)
            else:
                y, e = fakeCurve(res, xs, fakeSamples, v, reco)
                stepErr(axes[1][col], x, y, e, c, ls, log=True)
            if ratioTo:
                y, e = fakeCurve(res, xs, fakeSamples, v, reco)
                y0, e0 = fakeCurve(res, xs, fakeSamples, ratioTo, reco)
                with np.errstate(divide='ignore', invalid='ignore'):
                    ratio = y / y0
                    rerr = ratio * np.sqrt((e / y) ** 2 + (e0 / y0) ** 2)   # independent errors: conservative, the samples are the same
                stepErr(axes[-1][col], x, ratio, rerr, c, ls)
        axes[0][col].set_title(title, fontsize=8)
        axes[0][col].legend(fontsize=5.5, frameon=False, loc='lower left')
        for r in range(1, nrow - (1 if ratioTo else 0)):
            axes[r][col].set_yscale('log')
        axes[-1][col].set_xlabel('$p_T^{\\ell\\ell}$ [GeV]', fontsize=8)
        for r in range(nrow):
            axes[r][col].set_xscale('symlog', linthresh=100)
            style(axes[r][col])
            plainTicks(axes[r][col])
    ylab = ['efficiency (DY, all slices; %s acceptance)' % ('reco' if reco else 'loose')]
    ylab += ['prompt, not the $Z$ pair\n[pairs per fb$^{-1}$ per bin]', 'with a non-prompt lepton\n[pairs per fb$^{-1}$ per bin]'] if split else \
        ['fake pairs per fb$^{-1}$ per bin']
    if ratioTo:
        ylab.append('total fakes / %s' % ratioTo)
    for r, lab in enumerate(ylab):
        axes[r][0].set_ylabel(lab, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', name))
    plt.close(fig)


MU_ID = ['mu_id_none', 'mu_id_loose', 'mu_id_medium', 'mu_id_tight', 'mu_id_highpt', 'mu_id_trkhighpt']
MU_ISO = ['mu_id_loose', 'mu_loose_PFIsoLoose', 'mu_loose_MiniIsoLoose', 'mu_tight_PFIsoTight', 'mu_highpt_TkIsoLoose',
          'mu_highpt_MiniIsoLoose', 'mu_trkhighpt_TkIsoLoose']
# impact-parameter cut: each baseline without (solid) and with (dashed) the cut
MU_IP_BASE = ['mu_id_loose', 'mu_id_medium', 'mu_loose_MiniIsoLoose', 'mu_highpt_MiniIsoLoose']
MU_IP = [v for b in MU_IP_BASE for v in (b, b + '+ip')]
MU_IP_STYLE = {v: (PALETTE[i // 2], '-' if i % 2 == 0 else '--') for i, v in enumerate(MU_IP)}
PART = [('', ''), ('+pfIso25', '$I<0.25$'), ('+pfIso25NP', '$I<0.25$, no partner'), ('+pfIso15', '$I<0.15$'), ('+pfIso15NP', '$I<0.15$, no partner')]
MU_PART_LOOSE = ['mu_id_loose+ip'] + ['mu_id_loose+ip' + a for a, _ in PART[1:]] + ['mu_loose_PFIsoLoose', 'mu_loose_MiniIsoLoose+ip']
MU_PART_HIGHPT = ['mu_id_highpt'] + ['mu_id_highpt+ip' + a for a, _ in PART[1:]] + ['mu_highpt_MiniIsoLoose']
EL_ID = ['el_id_none', 'el_id_veto', 'el_id_loose', 'el_id_medium', 'el_id_tight', 'el_id_mvaIsoWP80', 'el_id_mvaNoIsoWP80',
         'el_id_mvaNoIsoWP80Stored']
WIN_HALF = (10, 15, 20, 25, 30)
WIN_BASE = {'mu_A': 'mu_loose_MiniIsoLoose+ip', 'mu_B': 'mu_highpt_MiniIsoLoose', 'el': 'el_id_medium'}
WIN = {k: ['%s+win%d' % (b, h) for h in WIN_HALF] for k, b in WIN_BASE.items()}
SRC = {'mu': ['mu_source_mu_hybrid', 'mu_source_mu_pf', 'mu_source_mu_tunep', 'mu_source_mu_hybrid_nocorr'],
       'el': ['el_source_el_smeared', 'el_source_el_raw']}


def selectionFigures(res, xs):
    variantFigure(res, xs, [('muon identification', MU_ID), ('muon isolation', MU_ISO)], 'leptonSel_mu.pdf', True)
    variantFigure(res, xs, [('impact parameter: without (solid), with (dashed)', MU_IP, MU_IP_STYLE),
                            ('PF isolation, loose ID: with / without the partner', MU_PART_LOOSE),
                            ('PF isolation, high-$p_T$ ID: with / without the partner', MU_PART_HIGHPT)], 'leptonSelIP_mu.pdf', True)
    variantFigure(res, xs, [('electron identification', EL_ID)], 'leptonSel_el.pdf', True, ratioTo='el_id_medium')
    variantFigure(res, xs, [('muons: loose ID + mini-isolation + $d_{xy}$, $d_z$', WIN['mu_A']),
                            ('muons: high-$p_T$ ID + mini-isolation', WIN['mu_B'])], 'leptonPair_mu.pdf', False, split=False)
    variantFigure(res, xs, [('electrons: medium ID', WIN['el'])], 'leptonPair_el.pdf', False, split=False)


# ---- tables in coarse bins of pT(ll) ----
COARSE = [(0, 4, '0--100'), (4, 6, '100--200'), (6, 8, '200--400'), (8, 9, '400--600'), (9, 10, '600--1000')]


def tex(name):
    return '\\code{%s}' % name.replace('_', '\\_')


def selectionTable(res, xs, variants, fname, reco, notes=None):
    """Efficiency (DY, all slices; against the generator pT(ll)) and yield of fake pairs per fb^-1 (WW, ttbar, tW; against the reco pT(ll)) in
    coarse bins of pT(ll) for `variants`; `reco`: the reco-level acceptance and the pairs that pass the nominal cuts. The largest binomial
    uncertainty of the efficiencies goes to notes['maxEffErr'][fname]."""
    worst = 0.0
    with open(os.path.join(HERE, fname), 'w') as f:
        f.write('\\begin{tabular}{l' + 'c' * len(COARSE) + 'r' * len(COARSE) + '}\n\\toprule\n')
        f.write('& \\multicolumn{%d}{c}{efficiency} & \\multicolumn{%d}{c}{fake pairs per fb$^{-1}$} \\\\\n' % (len(COARSE), len(COARSE)))
        f.write('Variant & ' + ' & '.join(c[2] for c in COARSE) + ' & ' + ' & '.join(c[2] for c in COARSE) + ' \\\\\n\\midrule\n')
        for v in variants:
            den = combined(res, xs, DY, lambda d: d['binned']['summary'][v]['denReco' if reco else 'den'])
            true = combined(res, xs, DY, lambda d: d['binned']['summary'][v]['trueReco' if reco else 'true'])
            den2 = sum(scale(res, xs, x) ** 2 * np.asarray(res[x]['binned']['summary'][v]['denReco2' if reco else 'den2']) for x in DY if x in res)
            fake = fakeCurve(res, xs, BKG, v, reco)[0]
            eff = ['%.3f' % (true[a:b].sum() / den[a:b].sum()) for a, b, _ in COARSE]
            for a, b, _ in COARSE:
                e = true[a:b].sum() / den[a:b].sum()
                worst = max(worst, np.sqrt(max(e * (1 - e), 0) * den2[a:b].sum()) / den[a:b].sum())
            fk = [('%.0f' % fake[a:b].sum()) if fake[a:b].sum() >= 10 else '%.1f' % fake[a:b].sum() for a, b, _ in COARSE]
            f.write('%s & %s & %s \\\\\n' % (tex(v), ' & '.join(eff), ' & '.join(fk)))
        f.write('\\bottomrule\n\\end{tabular}\n')
    if notes is not None:
        notes.setdefault('maxEffErr', {})[fname] = float(worst)


def triggerTable(res, xs, flav, rows, fname):
    """Efficiency in coarse bins of the dressed generator pT(ll) of the paths / sets in `rows` (name -> list of path names or a set name)."""
    recs = [res[s]['binned']['trigger'][flav] for s in DY if s in res]
    w = [scale(res, xs, s) for s in DY if s in res]
    den = sum(k * np.asarray(r['den']) for k, r in zip(w, recs))
    paths = recs[0]['paths']
    joint = sum(k * np.asarray(r['joint']) for k, r in zip(w, recs))
    with open(os.path.join(HERE, fname), 'w') as f:
        f.write('\\begin{tabular}{l' + 'c' * len(COARSE) + '}\n\\toprule\nPath or set & ' + ' & '.join(c[2] for c in COARSE) + ' \\\\\n\\midrule\n')
        for label, key in rows:
            if key in paths:
                num = joint[:, paths.index(key), paths.index(key)]
            else:
                num = sum(k * np.asarray(r['sets'][key]) for k, r in zip(w, recs))
            f.write('%s & %s \\\\\n' % (label, ' & '.join('%.3f' % (num[a:b].sum() / den[a:b].sum()) for a, b, _ in COARSE)))
        f.write('\\bottomrule\n\\end{tabular}\n')


def tables(res, xs, notes):
    for name, variants, reco in (('muid', MU_ID, True), ('muiso', MU_ISO, True), ('muip', MU_IP, True),
                                 ('mupart', MU_PART_LOOSE + MU_PART_HIGHPT, True), ('elid', EL_ID, True),
                                 ('win_mu', WIN['mu_A'] + WIN['mu_B'], False), ('win_el', WIN['el'], False),
                                 ('src_mu', SRC['mu'], False), ('src_el', SRC['el'], False)):
        selectionTable(res, xs, variants, 'appendix_leptons_table_pt_%s.tex' % name, reco, notes)
    P = lambda *n: n
    triggerTable(res, xs, '13', [('\\code{IsoMu24}', 'HLT_IsoMu24'), ('\\code{Mu50}', 'HLT_Mu50'), ('\\code{CascadeMu100}', 'HLT_CascadeMu100'),
                                 ('\\code{HighPtTkMu100}', 'HLT_HighPtTkMu100'), ('OR of the four', 'IsoMu24|Mu50|Cascade100|TkMu100')],
                 'appendix_leptons_table_trig_mu.tex')
    triggerTable(res, xs, '11', [('\\code{Ele30}', 'HLT_Ele30_WPTight_Gsf'), ('\\code{Ele32}', 'HLT_Ele32_WPTight_Gsf'),
                                 ('\\code{Ele35}', 'HLT_Ele35_WPTight_Gsf'), ('\\code{Photon200}', 'HLT_Photon200'),
                                 ('\\code{Ele115}', 'HLT_Ele115_CaloIdVT_GsfTrkIdT'), ('\\code{Ele135}', 'HLT_Ele135_CaloIdVT_GsfTrkIdT'),
                                 ('\\code{Ele50\\_PFJet165}', 'HLT_Ele50_CaloIdVT_GsfTrkIdT_PFJet165'),
                                 ('\\code{Ele23\\_Ele12}', 'HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL'),
                                 ('\\code{DoubleEle33}', 'HLT_DoubleEle33_CaloIdL_MW'),
                                 ('lowest thresholds: \\code{Ele30|Photon200|Ele115|Ele50\\_PFJet165|Ele23\\_Ele12|DoubleEle33}', '+Ele23_Ele12|DoubleEle33'),
                                 ('all unprescaled paths', 'all unprescaled')], 'appendix_leptons_table_trig_el.tex')


# ---- trigger ----
SHORT = lambda p: p.replace('HLT_', '').replace('_WPTight_Gsf', '').replace('_CaloIdVT_GsfTrkIdT', '').replace('_CaloIdL_TrackIdL_IsoVL', '') \
    .replace('_CaloIdL_MW', '')


def triggerFigures(res, xs, notes):
    """Efficiency of each path and of the OR of the unprescaled ones against the dressed generator pT(ll), DY (all slices), per flavour."""
    for flav, title in (('13', 'muons'), ('11', 'electrons')):
        recs = [res[s]['binned']['trigger'][flav] for s in DY if s in res]
        paths = recs[0]['paths']
        w = [scale(res, xs, s) for s in DY if s in res]
        den = sum(k * np.asarray(r['den']) for k, r in zip(w, recs))
        den2 = sum(k * k * np.asarray(r['den2']) for k, r in zip(w, recs))
        joint = sum(k * np.asarray(r['joint']) for k, r in zip(w, recs))
        orName = 'all unprescaled' if flav == '11' else 'IsoMu24|Mu50|Cascade100|TkMu100'
        orNum = sum(k * np.asarray(r['sets'][orName]) for k, r in zip(w, recs))
        fig, ax = plt.subplots(figsize=(6.4, 4.2))
        with np.errstate(divide='ignore', invalid='ignore'):
            for i, p in enumerate(paths):
                if p == 'HLT_Photon175':
                    continue
                e = joint[:, i, i] / den
                stepErr(ax, CENTERS, e, np.sqrt(np.maximum(e * (1 - e), 0) * den2) / den, PALETTE[i % len(PALETTE)],
                        '-' if i < len(PALETTE) else '--', label=SHORT(p))
            eff = orNum / den
            ax.errorbar(CENTERS, eff, yerr=np.sqrt(np.maximum(eff * (1 - eff), 0) * den2) / den, color='k', lw=2.2, marker='s', ms=4,
                        label='OR of the unprescaled paths')
        ax.set_xscale('symlog', linthresh=100)
        ax.set_ylim(0, 1.05)
        ax.set_xlabel('dressed generator $p_T^{\\ell\\ell}$ [GeV]', fontsize=8)
        ax.set_ylabel('trigger efficiency, %s (DY, all slices)' % title, fontsize=8)
        ax.legend(fontsize=5.5, frameon=False, ncol=2, loc='lower right')
        style(ax)
        plainTicks(ax)
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, 'figures', 'leptonTriggerPaths_%s.pdf' % ('mu' if flav == '13' else 'el')))
        plt.close(fig)
    # the OR in different samples
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6), sharey=True)
    for ax, (flav, title, orName) in zip(axes, (('13', 'muons', 'IsoMu24|Mu50|Cascade100|TkMu100'), ('11', 'electrons', 'all unprescaled'))):
        for i, (g, samples) in enumerate(GROUPS.items()):
            have = [s for s in samples if s in res]
            if not have:
                continue
            w = [scale(res, xs, s) for s in have]
            den = sum(k * np.asarray(res[s]['binned']['trigger'][flav]['den']) for k, s in zip(w, have))
            den2 = sum(k * k * np.asarray(res[s]['binned']['trigger'][flav]['den2']) for k, s in zip(w, have))
            num = sum(k * np.asarray(res[s]['binned']['trigger'][flav]['sets'][orName]) for k, s in zip(w, have))
            with np.errstate(divide='ignore', invalid='ignore'):
                eff = num / den
                ax.errorbar(CENTERS * (1 + 0.02 * i), eff, yerr=np.sqrt(np.maximum(eff * (1 - eff), 0) * den2) / den, marker='o', ms=3, lw=1,
                            color=PALETTE[i], label=g)
        ax.set_xscale('symlog', linthresh=100)
        ax.set_ylim(0.5, 1.02)
        ax.set_title('OR of the unprescaled paths, %s' % title, fontsize=8)
        ax.set_xlabel('dressed generator $p_T^{\\ell\\ell}$ [GeV]', fontsize=8)
        ax.legend(fontsize=6, frameon=False, loc='lower right')
        style(ax)
        plainTicks(ax)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', 'leptonTriggerOR.pdf'))
    plt.close(fig)
    # overlap: fraction of the events in which path B fired (row) in which path A (column) did not, over all samples (raw counts)
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 5.2), gridspec_kw={'width_ratios': [4, 11]})
    for ax, (flav, title) in zip(axes, (('13', 'muons'), ('11', 'electrons'))):
        tot = 0
        for s in res:
            tot = tot + np.asarray(res[s]['binned']['trigger'][flav]['jointRaw']).sum(axis=0)
        paths = [p for p in res[next(iter(res))]['binned']['trigger'][flav]['paths'] if p != 'HLT_Photon175']
        idx = [res[next(iter(res))]['binned']['trigger'][flav]['paths'].index(p) for p in paths]
        n = tot[np.ix_(idx, idx)]
        frac = np.array([[(n[b, b] - n[a, b]) / n[b, b] if n[b, b] else np.nan for a in range(len(paths))] for b in range(len(paths))])
        ax.imshow(frac, vmin=0, vmax=1, cmap='Blues')
        for b in range(len(paths)):
            for a in range(len(paths)):
                if not np.isnan(frac[b, a]):
                    ax.text(a, b, '%.3f' % frac[b, a] if frac[b, a] < 0.1 else '%.2f' % frac[b, a], ha='center', va='center', fontsize=5)
        ax.set_xticks(range(len(paths)))
        ax.set_xticklabels([SHORT(p) for p in paths], rotation=90, fontsize=6)
        ax.set_yticks(range(len(paths)))
        ax.set_yticklabels([SHORT(p) for p in paths], fontsize=6)
        ax.set_xlabel('path A that did not fire', fontsize=8)
        ax.set_ylabel('path B that fired', fontsize=8)
        ax.set_title('%s: fraction of the events with B in which A did not fire' % title, fontsize=7)
        notes['overlap_' + title] = {'paths': [SHORT(p) for p in paths], 'fired': [int(n[b, b]) for b in range(len(paths))],
                                     'firedWithoutA': {SHORT(paths[b]): {SHORT(paths[a]): int(n[b, b] - n[a, b]) for a in range(len(paths))}
                                                       for b in range(len(paths))}}
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', 'leptonTriggerOverlap.pdf'))
    plt.close(fig)


def triggerFineFigure(res, xs, notes):
    """Efficiency against the leading dressed generator lepton pT in fine bins (DY, all slices): the nominal pair acceptance except the leading threshold,
    which is lowered to 10 GeV; the nominal thresholds (27 GeV muons, 33 GeV electrons) are the vertical lines."""
    sets = {'13': [('IsoMu24 alone', 'HLT_IsoMu24'), ('OR of the four muon paths', 'IsoMu24|Mu50|Cascade100|TkMu100')],
            '11': [('Ele30 alone', 'HLT_Ele30_WPTight_Gsf'), ('OR of the six lowest-threshold paths', '+Ele23_Ele12|DoubleEle33'),
                   ('OR of all unprescaled paths', 'all unprescaled')]}
    thresholds = {'13': 27.0, '11': 33.0}
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.9), sharey=True)
    for ax, (flav, title) in zip(axes, (('13', 'muons'), ('11', 'electrons'))):
        edges = np.asarray(res[next(s for s in DY if s in res)]['binned']['fineEdges'])
        centers, half = 0.5 * (edges[1:] + edges[:-1]), 0.5 * (edges[1:] - edges[:-1])
        recs = [(scale(res, xs, s), res[s]['binned']['triggerFine'][flav]) for s in DY if s in res]
        den = sum(k * np.asarray(r['den']) for k, r in recs)
        den2 = sum(k * k * np.asarray(r['den2']) for k, r in recs)
        for i, (label, key) in enumerate(sets[flav]):
            num = sum(k * np.asarray(r['num'][key] if key in r['num'] else r['sets'][key]) for k, r in recs)
            with np.errstate(divide='ignore', invalid='ignore'):
                eff = num / den
                err = np.sqrt(np.maximum(eff * (1 - eff), 0) * den2) / den
            ax.errorbar(centers, eff, yerr=err, xerr=half, fmt='o', ms=2.5, lw=0.8, elinewidth=0.8, capsize=0, color=PALETTE[i], label=label)
            notes.setdefault('triggerFine', {}).setdefault(flav, {})[label] = {'edges': edges, 'eff': eff, 'err': err}
        ax.axvline(thresholds[flav], color='k', ls=':', lw=1.0)
        ax.text(thresholds[flav] + 0.5, 0.05, 'nominal %g GeV' % thresholds[flav], fontsize=7, rotation=90, va='bottom')
        ax.set_xlim(10, 60)
        ax.set_ylim(0, 1.05)
        ax.set_title(title, fontsize=9)
        ax.set_xlabel('leading dressed generator lepton $p_T$ [GeV]', fontsize=8)
        ax.legend(fontsize=6.5, frameon=False, loc='upper left')
        style(ax)
    axes[0].set_ylabel('trigger efficiency (DY, all slices)', fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', 'leptonTriggerFine.pdf'))
    plt.close(fig)


# ---- resolutions ----
LABEL = {'lepPt': ('lepton $p_T$', '$(p_T^\\mathrm{reco}-p_T^\\mathrm{gen})/p_T^\\mathrm{gen}$'), 'lepDR': ('lepton $\\Delta R$', '$\\Delta R$(reco, gen)'),
         'pairPt': ('dilepton $p_T$', '$(p_T-p_T^\\mathrm{gen})/p_T^\\mathrm{gen}$'), 'pairMass': ('dilepton mass', '$(m-m^\\mathrm{gen})/m^\\mathrm{gen}$'),
         'pairDR': ('dilepton axis $\\Delta R$', '$\\Delta R$(axes)'), 'pairAngle': ('opening angle', '$\\alpha^\\mathrm{reco}-\\alpha^\\mathrm{gen}$ [rad]')}
LEVEL_STYLE = {'hard': ('-', 'hard-process'), 'post': ('--', 'undressed'), 'dress': (':', 'dressed')}


def quantiles(counts, edges, kind):
    """(median, width): width is half the 16-84% interval, or for the positive Delta R the 68% quantile."""
    if counts.sum() == 0:
        return np.nan, np.nan
    if kind.endswith('DR'):
        cdf = np.concatenate([[0.0], np.cumsum(counts)]) / counts.sum()
        return float(np.interp(0.5, cdf, edges)), float(np.interp(0.6827, cdf, edges))
    return ls.histQuantiles(counts, edges)


SLICE_MIN = {DY[1]: 200.0, DY[2]: 400.0, DY[3]: 600.0}   # lower edge of the generator pT(ll) of the slices


def usable(sample, binEdges, q):
    """Per bin: whether `sample` is used. A slice is not used in the dilepton-pT bins below its edge: its events there are the ones whose
    pT(ll) fell below the edge after the shower, and their hard-process leptons are far from the final state."""
    if q.startswith('lep') or sample not in SLICE_MIN:
        return np.ones(len(binEdges) - 1, dtype=bool)
    return binEdges[:-1] >= SLICE_MIN[sample]


SCHEME_LABEL = {'mu_source_mu_hybrid': 'hybrid, corrected', 'mu_source_mu_tunep': 'tune-P, corrected', 'mu_source_mu_hybrid_nocorr': 'hybrid, uncorrected',
                'mu_source_mu_pf': 'PF, uncorrected', 'el_source_el_smeared': 'smeared (EGM)', 'el_source_el_raw': 'not smeared'}
NOMINAL_SCHEME = {'mu': 'mu_source_mu_hybrid', 'el': 'el_source_el_smeared'}
RNG = np.random.default_rng(12345)


def resolutionCurve(res, xs, samples, scheme, level, q, what, nBoot=100):
    """(value, error) per bin of the median (`what` 'median') or the width ('width') of quantity q: the counts of the DY slices weighted by
    sigma / sum w (a slice only above its generator edge), bins with fewer than 100 entries empty. The error is the standard deviation of
    nBoot multinomial resamplings of the weighted histogram with its effective number of entries (sum w)^2 / sum w^2."""
    edges = ls.QUANTITY_EDGES[q]
    binEdges = ls.PTL_EDGES if q.startswith('lep') else EDGES
    nb = len(binEdges) - 1
    counts = sum(scale(res, xs, s) * usable(s, binEdges, q)[:, None] * np.asarray(res[s]['binned']['resolution'][scheme][level][q]) for s in samples)
    counts2 = sum(scale(res, xs, s) ** 2 * usable(s, binEdges, q)[:, None] * np.asarray(res[s]['binned']['resolution'][scheme][level][q]) for s in samples)
    raw = sum(np.asarray(res[s]['binned']['resolution'][scheme][level][q]) * usable(s, binEdges, q)[:, None] for s in samples)
    i = 1 if what == 'width' else 0
    y, e = np.full(nb, np.nan), np.full(nb, np.nan)
    for b in range(nb):
        if raw[b].sum() < 100:
            continue
        y[b] = quantiles(counts[b], edges, q)[i]
        neff = counts[b].sum() ** 2 / counts2[b].sum()
        draws = RNG.multinomial(int(round(neff)), counts[b] / counts[b].sum(), size=nBoot)
        e[b] = np.std([quantiles(d.astype(float), edges, q)[i] for d in draws])
    return y, e


def resolutionFigure(res, xs, notes, flav, curves, name, what, title):
    """One panel per quantity; `curves` is a list of (label, scheme, level, color, line style, marker)."""
    samples = [s for s in DY if s in res]
    quantities = ['lepPt', 'lepDR', 'pairPt', 'pairMass', 'pairDR', 'pairAngle']
    if what == 'median':
        quantities = [q for q in quantities if not q.endswith('DR')]
    ncol = 3 if what == 'width' else 2
    fig, axes = plt.subplots(2, ncol, figsize=(3.6 * ncol, 6.0), squeeze=False)
    for ax, q in zip(axes.flat, quantities):
        binEdges = ls.PTL_EDGES if q.startswith('lep') else EDGES
        centers = 0.5 * (binEdges[1:] + binEdges[:-1])
        for ci, (label, scheme, level, color, line, marker) in enumerate(curves):
            y, e = resolutionCurve(res, xs, samples, scheme, level, q, what)
            ax.errorbar(centers * (1 + 0.02 * ci), y, yerr=e, ls=line, marker=marker, ms=3, lw=1.1, color=color, elinewidth=0.8, capsize=1.5,
                        mfc='none' if marker in ('D', 'x') else color, label=label if q == quantities[0] else None)
            notes.setdefault('resolution', {}).setdefault(scheme, {}).setdefault(level, {}).setdefault(q, {})[what] = {'value': y, 'err': e}
        ax.set_xscale('log')
        ax.set_xticks(binEdges[1:-1])
        ax.set_xticklabels(['%g' % x for x in binEdges[1:-1]], fontsize=6, rotation=60)
        ax.minorticks_off()
        ax.set_xlabel(('lepton' if q.startswith('lep') else 'dilepton') + ' $p_T$ (dressed generator) [GeV]', fontsize=7)
        ax.set_title('%s: %s' % (what, LABEL[q][0]), fontsize=8)
        style(ax)
    axes.flat[0].legend(fontsize=6, frameon=False, title=title, title_fontsize=6)
    for ax in list(axes.flat)[len(quantities):]:
        ax.axis('off')
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', name))
    plt.close(fig)


def resolutionFigures(res, xs, notes):
    """Per flavour: the reconstruction schemes against the dressed generator leptons, and the three generator references for the nominal scheme;
    widths and medians."""
    for flav in ('mu', 'el'):
        schemes = SRC[flav]
        for what in ('width', 'median'):
            curves = [(SCHEME_LABEL[sc], sc, 'dress', PALETTE[i], ('-', '--', '-.', ':')[i], ('o', 's', '^', 'D')[i] if sc != 'mu_source_mu_pf' else 'x')
                      for i, sc in enumerate(schemes)]
            resolutionFigure(res, xs, notes, flav, curves, 'leptonRes_%s_schemes_%s.pdf' % (flav, what), what, 'reconstruction scheme (dressed reference)')
            nom = NOMINAL_SCHEME[flav]
            curves = [(lname, nom, level, PALETTE[i], '-', 'os^'[i]) for i, (level, (ls_, lname)) in enumerate(LEVEL_STYLE.items())]
            resolutionFigure(res, xs, notes, flav, curves, 'leptonRes_%s_levels_%s.pdf' % (flav, what), what,
                             'generator reference (%s)' % SCHEME_LABEL[nom])


if __name__ == '__main__':
    res, xs = load(), xsecs()
    print('samples:', len(res))
    os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
    notes = {}
    selectionFigures(res, xs)
    tables(res, xs, notes)
    triggerFigures(res, xs, notes)
    triggerFineFigure(res, xs, notes)
    resolutionFigures(res, xs, notes)
    json.dump(notes, open(os.path.join(HERE, 'step2_results', 'binned_numbers.json'), 'w'), default=lambda x: x.tolist() if hasattr(x, 'tolist') else float(x))
