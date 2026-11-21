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
sys.path.insert(0, os.path.join(HERE, '..', '..', 'analysis'))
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
    """Efficiency against the generator pT(ll); the denominator is the generator Z in the reco acceptance (`reco`) or in the loose acceptance."""
    d, t = ('denReco', 'trueReco') if reco else ('den', 'true')
    s = lambda key: combined(res, xs, samples, lambda x: x['binned']['summary'][variant][key])
    den, true = s(d), s(t)
    den2 = sum(scale(res, xs, x) ** 2 * np.asarray(res[x]['binned']['summary'][variant]['denReco2' if reco else 'den2']) for x in samples if x in res)
    with np.errstate(divide='ignore', invalid='ignore'):
        eff = true / den
        err = np.sqrt(np.maximum(eff * (1 - eff), 0) * den2) / den
    return eff, err


def fakeCurve(res, xs, samples, variant):
    """Yield of fake pairs (wrong + not lepton) per fb^-1 per bin of the reco pair pt."""
    return combined(res, xs, samples, lambda d: np.asarray(d['binned']['summary'][variant]['wrong']) +
                    np.asarray(d['binned']['summary'][variant]['notLepton']))


def plainTicks(ax):
    ax.set_xticks([0, 50, 100, 200, 400, 1000])
    ax.set_xticklabels(['0', '50', '100', '200', '400', '1000'])
    ax.minorticks_off()


def style(ax):
    ax.grid(color=GRID, lw=0.5)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=7)


def variantFigure(res, xs, groups, name, reco, effSamples=DY, fakeSamples=BKG):
    """One column per group of variants: efficiency against the generator pT(ll) (top), fake yield per fb^-1 against the reco pT(ll) (bottom)."""
    fig, axes = plt.subplots(2, len(groups), figsize=(3.6 * len(groups), 5.4), sharex=True, squeeze=False)
    for col, (title, variants) in enumerate(groups):
        for i, v in enumerate(variants):
            c = PALETTE[i % len(PALETTE)]
            eff, err = effCurve(res, xs, effSamples, v, reco)
            axes[0][col].errorbar(CENTERS * (1 + 0.012 * i), eff, yerr=err, marker='o', ms=3, lw=1.0, color=c, label=v)
            axes[1][col].step(EDGES, np.append(fakeCurve(res, xs, fakeSamples, v), 0), where='post', color=c, lw=1.1)
        axes[0][col].set_title(title, fontsize=8)
        axes[0][col].set_ylim(0, 1.0)
        axes[0][col].legend(fontsize=5.5, frameon=False, loc='lower left')
        axes[1][col].set_yscale('log')
        axes[1][col].set_xscale('symlog', linthresh=100)
        axes[0][col].set_xscale('symlog', linthresh=100)
        axes[1][col].set_xlabel('$p_T^{\\ell\\ell}$ [GeV]', fontsize=8)
        for r in (0, 1):
            style(axes[r][col])
            plainTicks(axes[r][col])
    axes[0][0].set_ylabel('efficiency (DY, all slices; %s acceptance)' % ('reco' if reco else 'loose'), fontsize=8)
    axes[1][0].set_ylabel('fake pairs per fb$^{-1}$ per bin ($WW$, $t\\bar t$, $tW$)', fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', name))
    plt.close(fig)


MU_ID = ['mu_id_none', 'mu_id_loose', 'mu_id_medium', 'mu_id_tight', 'mu_id_highpt', 'mu_id_trkhighpt']
MU_ISO = ['mu_id_highpt', 'mu_medium_PFIsoLoose', 'mu_tight_PFIsoTight', 'mu_tight_MiniIsoLoose', 'mu_highpt_TkIsoLoose',
          'mu_highpt_TkIsoTight', 'mu_highpt_MiniIsoLoose', 'mu_trkhighpt_TkIsoLoose']
MU_IP = ['mu_pt_26_15', 'mu_dxydz']
EL_ID = ['el_id_none', 'el_id_veto', 'el_id_loose', 'el_id_medium', 'el_id_tight', 'el_id_mvaIsoWP80', 'el_id_mvaNoIsoWP80',
         'el_id_mvaNoIsoWP80Stored']
THR = {'mu': ['mu_pt_20_10', 'mu_pt_26_15', 'mu_pt_30_20', 'mu_pt_40_25'], 'el': ['el_pt_25_10', 'el_pt_35_15', 'el_pt_35_25', 'el_pt_40_25']}
WIN = {'mu': ['mu_window_81_101', 'mu_window_71_111', 'mu_window_61.1876_121.188', 'mu_window_50_130', 'mu_window_20_1000'],
       'el': ['el_window_81_101', 'el_window_71_111', 'el_window_61.1876_121.188', 'el_window_50_130', 'el_window_20_1000']}
OTH = {'mu': ['mu_pt_26_15', 'mu_choice_scalarSum', 'mu_samesign', 'mu_pairPt_100', 'mu_dR_0p1'],
       'el': ['el_pt_35_15', 'el_choice_scalarSum', 'el_samesign', 'el_pairPt_100', 'el_dR_0p1']}
SRC = {'mu': ['mu_source_mu_hybrid', 'mu_source_mu_pf', 'mu_source_mu_tunep', 'mu_source_mu_hybrid_nocorr'],
       'el': ['el_source_el_smeared', 'el_source_el_raw']}


def selectionFigures(res, xs):
    variantFigure(res, xs, [('muon identification', MU_ID), ('muon isolation', MU_ISO), ('muon impact parameter', MU_IP)],
                  'leptonSel_mu.pdf', True)
    variantFigure(res, xs, [('electron identification', EL_ID)], 'leptonSel_el.pdf', True)
    for f in ('mu', 'el'):
        variantFigure(res, xs, [('thresholds', THR[f]), ('mass window', WIN[f]), ('pair choice, charge, pair pt, $\\Delta R$', OTH[f]),
                                ('momentum collection / smearing', SRC[f])], 'leptonPair_%s.pdf' % f, False)


# ---- tables in coarse bins of pT(ll) ----
COARSE = [(0, 4, '0--100'), (4, 6, '100--200'), (6, 8, '200--400'), (8, 9, '400--600'), (9, 10, '600--1000')]


def tex(name):
    return '\\code{%s}' % name.replace('_', '\\_')


def selectionTable(res, xs, variants, fname, reco):
    """Efficiency (DY, all slices; against the generator pT(ll)) and yield of fake pairs per fb^-1 (WW, ttbar, tW; against the reco pT(ll)) in
    coarse bins of pT(ll) for `variants`."""
    with open(os.path.join(HERE, fname), 'w') as f:
        f.write('\\begin{tabular}{l' + 'c' * len(COARSE) + 'r' * len(COARSE) + '}\n\\toprule\n')
        f.write('& \\multicolumn{%d}{c}{efficiency} & \\multicolumn{%d}{c}{fake pairs per fb$^{-1}$} \\\\\n' % (len(COARSE), len(COARSE)))
        f.write('Variant & ' + ' & '.join(c[2] for c in COARSE) + ' & ' + ' & '.join(c[2] for c in COARSE) + ' \\\\\n\\midrule\n')
        for v in variants:
            den = combined(res, xs, DY, lambda d: d['binned']['summary'][v]['denReco' if reco else 'den'])
            true = combined(res, xs, DY, lambda d: d['binned']['summary'][v]['trueReco' if reco else 'true'])
            fake = fakeCurve(res, xs, BKG, v)
            eff = ['%.3f' % (true[a:b].sum() / den[a:b].sum()) for a, b, _ in COARSE]
            fk = [('%.0f' % fake[a:b].sum()) if fake[a:b].sum() >= 10 else '%.1f' % fake[a:b].sum() for a, b, _ in COARSE]
            f.write('%s & %s & %s \\\\\n' % (tex(v), ' & '.join(eff), ' & '.join(fk)))
        f.write('\\bottomrule\n\\end{tabular}\n')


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


def tables(res, xs):
    for name, variants in (('muid', MU_ID), ('muiso', MU_ISO), ('muip', MU_IP), ('elid', EL_ID), ('thr_mu', THR['mu']), ('thr_el', THR['el']),
                           ('win_mu', WIN['mu']), ('win_el', WIN['el']), ('oth_mu', OTH['mu']), ('oth_el', OTH['el']),
                           ('src_mu', SRC['mu']), ('src_el', SRC['el'])):
        selectionTable(res, xs, variants, 'appendix_leptons_table_pt_%s.tex' % name, name in ('muid', 'muiso', 'muip', 'elid'))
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
                ax.plot(CENTERS, joint[:, i, i] / den, marker='o', ms=3, lw=1.0, color=PALETTE[i % len(PALETTE)],
                        ls='-' if i < len(PALETTE) else '--', label=SHORT(p))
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


def resolutionFigures(res, xs, notes):
    samples = [s for s in DY if s in res]
    for flav, schemes in (('mu', SRC['mu']), ('el', SRC['el'])):
        for what, i in (('width', 1), ('median', 0)):
            quantities = ['lepPt', 'lepDR', 'pairPt', 'pairMass', 'pairDR', 'pairAngle']
            if what == 'median':
                quantities = [q for q in quantities if not q.endswith('DR')]
            ncol = 3 if what == 'width' else 2
            fig, axes = plt.subplots(2, ncol, figsize=(3.6 * ncol, 6.0), squeeze=False)
            for ax, q in zip(axes.flat, quantities):
                edges = ls.QUANTITY_EDGES[q]
                binEdges = ls.PTL_EDGES if q.startswith('lep') else EDGES
                centers = 0.5 * (binEdges[1:] + binEdges[:-1])
                for ci, scheme in enumerate(schemes):
                    for level, (ls_, lname) in LEVEL_STYLE.items():
                        counts = sum(scale(res, xs, s) * usable(s, binEdges, q)[:, None] *
                                     np.asarray(res[s]['binned']['resolution'][scheme][level][q]) for s in samples)
                        raw = sum(np.asarray(res[s]['binned']['resolution'][scheme][level][q]) for s in samples)
                        y = [quantiles(counts[b], edges, q)[i] if raw[b].sum() >= 100 else np.nan for b in range(len(binEdges) - 1)]
                        ax.plot(centers, y, ls=ls_, marker='o', ms=2.5, lw=1.1, color=PALETTE[ci],
                                label='%s, %s' % (scheme.split('_source_')[1], lname) if q == quantities[0] else None)
                        notes.setdefault('resolution', {}).setdefault(scheme, {}).setdefault(level, {}).setdefault(q, {})[what] = y
                ax.set_xscale('log')
                ax.set_xticks(binEdges[1:-1])
                ax.set_xticklabels(['%g' % e for e in binEdges[1:-1]], fontsize=6, rotation=60)
                ax.minorticks_off()
                ax.set_xlabel(('lepton' if q.startswith('lep') else 'dilepton') + ' $p_T$ (dressed generator) [GeV]', fontsize=7)
                ax.set_title('%s: %s' % (what, LABEL[q][0]), fontsize=8)
                style(ax)
            axes.flat[0].legend(fontsize=5, frameon=False)
            for ax in list(axes.flat)[len(quantities):]:
                ax.axis('off')
            fig.tight_layout()
            fig.savefig(os.path.join(HERE, 'figures', 'leptonRes_%s_%s.pdf' % (flav, what)))
            plt.close(fig)


if __name__ == '__main__':
    res, xs = load(), xsecs()
    print('samples:', len(res))
    os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
    notes = {}
    selectionFigures(res, xs)
    tables(res, xs)
    triggerFigures(res, xs, notes)
    resolutionFigures(res, xs, notes)
    json.dump(notes, open(os.path.join(HERE, 'step2_results', 'binned_numbers.json'), 'w'), default=lambda x: x.tolist() if hasattr(x, 'tolist') else float(x))
