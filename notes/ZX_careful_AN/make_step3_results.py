"""Figures and tables of the jet appendix (appendix_jets.tex) from the `analysis/studies/jetStudyCondor.py collect` output.

    source mambaforge dev; python3 make_step3_results.py [--results ../../analysis/work/step3_results]

Writes figures/jet*.pdf and appendix_jets_table_*.tex. Efficiency = SB1/D1 (selected jet is the boson jet, over the events with the
reco dilepton selection and a generator boson); purity = SB1/S1; weighted binomial errors. Gen-level rows use D0.
"""
import argparse
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = [  # (stem, label, tex label, group)
    ('ZZto2L2Q_powheg', '$ZZ$', '$ZZ\\to2\\ell2q$', 'VV'), ('WZto2L2Q_powheg', '$WZ$', '$WZ\\to2\\ell2q$', 'VV'),
    ('ZH_Hto2B_Zto2L_powheg', '$ZH$, $b\\bar b$', '$ZH$, $H\\to b\\bar b$', 'ZH'),
    ('ZH_Hto2C_Zto2L_powheg', '$ZH$, $c\\bar c$', '$ZH$, $H\\to c\\bar c$', 'ZH'),
    ('ZH_Hto2Glu_Zto2L_minlo', '$ZH$, $gg$', '$ZH$, $H\\to gg$', 'ZH'),
    ('ggZH_Hto2B_Zto2L_powheg', '$ggZH$, $b\\bar b$', '$ggZH$, $H\\to b\\bar b$', 'ggZH'),
    ('ggZH_Hto2C_Zto2L_powheg', '$ggZH$, $c\\bar c$', '$ggZH$, $H\\to c\\bar c$', 'ggZH'),
    ('ggZH_Hto2Glu_Zto2L_powheg', '$ggZH$, $gg$', '$ggZH$, $H\\to gg$', 'ggZH')]
GROUPS = {'VV': 'ZZ, WZ', 'ZH': 'ZH', 'ggZH': 'ggZH'}
COLORS = ['#2a78d6', '#eb6834', '#2a9d62', '#7a4cc2', '#c2a32a', '#555555', '#d6389a', '#2ab5c2']
FIELDS = ['D0', 'D1', 'D2', 'S1', 'SB1', 'S2', 'SB2'] + ['cat%d' % k for k in range(1, 8)]
CATS = ['no jet near $V$', '$V$ not contained', 'fails jet cuts', 'removed by cleaning', 'other jet selected', 'fails b2b/veto/kin.', 'selected (correct)']
PTBINS = [0, 100, 170, 200, 250, 300, 400, 600, 1000, 1e9]
EEDGES = {'bosonPt': PTBINS, 'bosonAbsEta': [0, 0.5, 1.0, 1.5, 2.0, 2.5, 1e9], 'dRqq': [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.5, 1e9],
          'ptll': [0, 200, 250, 300, 400, 600, 1e9], 'nPV': [0, 20, 30, 40, 50, 60, 1e9]}
XLAB = {'bosonPt': r'generator boson $\pt$ [GeV]', 'bosonAbsEta': r'generator boson $|\eta|$', 'dRqq': r'$\Delta R(q\bar q)$',
        'ptll': r'$\ptll$ [GeV]', 'nPV': 'good PVs'}
R = {}


def load(resDir):
    for stem, *_ in SAMPLES:
        p = os.path.join(resDir, stem + '_counts.npz')
        if os.path.exists(p):
            c = np.load(p)
            R[stem] = dict(counts={k: c[k] for k in c.files}, cols=dict(np.load(os.path.join(resDir, stem + '_cols.npz'))),
                           info=json.load(open(os.path.join(resDir, stem + '_sample.json'))))


def get(stem, level, variant, binvar='all', ch=None):
    a = R[stem]['counts']['%s|%s|%s' % (level, variant, binvar)]
    return a.sum(axis=0) if ch is None else a[ch]


def field(a, name):
    return a[FIELDS.index(name)]


def ratio(num, den):
    """(value, error) per bin of the weighted binomial ratio; num is a subset of den; arrays [..., (sumw, sumw2, n)]."""
    d = np.where(den[..., 0] != 0, den[..., 0], np.nan)
    e = num[..., 0] / d
    var = ((1 - 2 * e) * num[..., 1] + e ** 2 * den[..., 1]) / d ** 2
    return e, np.sqrt(np.clip(var, 0, None))


def eff(stem, level, variant, binvar='all', ch=None, tier='D1', what='SB1'):
    a = get(stem, level, variant, binvar, ch)
    return ratio(field(a, what if tier == 'D1' else what.replace('1', '2')), field(a, tier))


def purity(stem, level, variant, binvar='all', ch=None):
    a = get(stem, level, variant, binvar, ch)
    return ratio(field(a, 'SB1'), field(a, 'S1'))


def center(edges):
    e = np.array(edges, float)
    hi = np.where(np.isfinite(e[1:]) & (e[1:] < 1e8), e[1:], e[:-1] * 1.4 if e[0] > 0 else e[:-1] + 1)
    return 0.5 * (e[:-1] + hi), 0.5 * (hi - e[:-1])


def mt(s):
    return s.replace('\\ptll', 'p_{T}^{\\ell\\ell}').replace('\\ptj', 'p_{T}^{jet}').replace('\\pt', 'p_{T}')


def style(ax, xl, yl):
    ax.set_xlabel(mt(xl))
    ax.set_ylabel(mt(yl))
    ax.grid(color='#d9d8d4', lw=0.5)


def fmt(v, e=None, d=3):
    if not np.isfinite(v):
        return '--'
    return ('%.*f' % (d, v)) if e is None else ('%.*f $\\pm$ %.*f' % (d, v, d, e))


def tex(name):
    return '\\code{%s}' % name.replace('_', '\\_')


def present(group=None):
    return [s for s in SAMPLES if s[0] in R and (group is None or s[3] == group)]


def effFigure(binvar, name, variant='nominal'):
    """Efficiency and purity of the nominal selection vs `binvar`, one panel row per sample group; reco (solid) and gen (dashed)."""
    gs = [g for g in GROUPS if present(g)]
    fig, axs = plt.subplots(2, len(gs), figsize=(4.3 * len(gs), 6.4), squeeze=False, sharex=True)
    x, hw = center(EEDGES[binvar])
    for j, g in enumerate(gs):
        for i, (stem, lab, *_rest) in enumerate(present(g)):
            for lv, ls in (('reco', '-'), ('gen', '--')):
                for r, fn in enumerate((eff, purity)):
                    v, e = fn(stem, lv, variant, binvar)
                    axs[r, j].errorbar(x, v, e, xerr=None, color=COLORS[i], ls=ls, marker='o' if lv == 'reco' else 's', ms=3, lw=1,
                                       label=lab if lv == 'reco' else None)
        axs[0, j].set_title(GROUPS[g])
        style(axs[0, j], '', 'efficiency')
        style(axs[1, j], XLAB[binvar], 'purity')
        axs[0, j].legend(fontsize=8)
        for r in (0, 1):
            axs[r, j].set_ylim(0, 1)
            if binvar in ('bosonPt', 'ptll'):
                axs[r, j].set_xscale('symlog', linthresh=100) if False else None
    fig.suptitle('solid: reco jets, dashed: gen jets (%s selection)' % ('nominal' if variant == 'nominal' else 'settled'), fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', name))
    plt.close(fig)


def catFigure(binvar, name):
    gs = [s for s in SAMPLES if s[0] in R]
    n = len(gs)
    fig, axs = plt.subplots(2, (n + 1) // 2, figsize=(3.6 * ((n + 1) // 2), 6.6), squeeze=False, sharey=True)
    cols = ['#d9d8d4', '#a9a8a2', '#eb6834', '#f2a65a', '#7a4cc2', '#2a78d6', '#2a9d62']
    for k, (stem, lab, *_r) in enumerate(gs):
        ax = axs[k % 2, k // 2]
        a = get(stem, 'reco', 'nominal', binvar)
        d = np.where(field(a, 'D1')[:, 0] > 0, field(a, 'D1')[:, 0], np.nan)
        bottom = np.zeros(a.shape[1])
        for c in range(7):
            f = np.nan_to_num(field(a, 'cat%d' % (c + 1))[:, 0] / d)
            ax.bar(range(a.shape[1]), f, bottom=bottom, color=cols[c], label=CATS[c] if k == 0 else None, width=0.9)
            bottom += f
        ax.set_title(lab, fontsize=9)
        ax.set_xticks(range(a.shape[1]))
        ax.set_xticklabels(['%g' % e for e in EEDGES[binvar][:-1]], rotation=60, fontsize=7)
        ax.set_ylim(0, 1)
        if k // 2 == 0:
            ax.set_ylabel('fraction of D1')
        ax.set_xlabel(mt(XLAB[binvar]), fontsize=8)
    axs[0, 0].legend(fontsize=6, loc='lower left')
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', name))
    plt.close(fig)


FIGSAMPLES = ('ZZto2L2Q_powheg', 'WZto2L2Q_powheg', 'ZH_Hto2B_Zto2L_powheg', 'ggZH_Hto2B_Zto2L_powheg')
BANDS = [(200, 300, (3, 4)), (300, 400, (5,)), (400, 600, (6,)), (600, None, (7, 8))]


def variantFigure(variants, name, title=None):
    """Efficiency (top) and purity (bottom) vs generator boson pT, one column per representative sample, one curve per (variant, label)."""
    stems = [s for s in FIGSAMPLES if s in R]
    lab = {s[0]: s[1] for s in SAMPLES}
    fig, axs = plt.subplots(2, len(stems), figsize=(3.6 * len(stems), 5.6), squeeze=False, sharex=True, sharey='row')
    x, _ = center(PTBINS[2:])
    for j, stem in enumerate(stems):
        for i, (v, vlab, *dash) in enumerate(variants):
            for r, fn in enumerate((eff, purity)):
                val, err = fn(stem, 'reco', v, 'bosonPt')
                axs[r, j].errorbar(x * (1 + 0.012 * (i - len(variants) / 2)), val[2:], err[2:], color=COLORS[i % len(COLORS)], marker='o', ms=2.5, lw=0.9, ls='--' if dash else '-',
                                   elinewidth=0.7, label=mt(vlab) if (r, j) == (0, 0) else None)
        axs[0, j].set_title(lab[stem], fontsize=9)
        style(axs[0, j], '', 'efficiency' if j == 0 else '')
        style(axs[1, j], r'generator boson $\pt$ [GeV]', 'purity' if j == 0 else '')
        axs[0, j].set_xscale('log')
        axs[1, j].set_xscale('log')
        axs[1, j].set_xticks([200, 300, 400, 600, 1000])
        axs[1, j].set_xticklabels(['200', '300', '400', '600', '1000'])
        axs[1, j].minorticks_off()
        for r in (0, 1):
            axs[r, j].set_ylim(0, 1.02)
    axs[0, 0].legend(fontsize=6, loc='upper left')
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', name))
    plt.close(fig)


def merged(stem, level, variant, bins=BANDS, binvar='bosonPt'):
    """Counts [field][band][3] with the generator-pT bins summed into `bins`."""
    a = get(stem, level, variant, binvar)
    return np.stack([a[:, list(idx)].sum(axis=1) for _, _, idx in bins], axis=1)


def table(rows, header, fname, colfmt, caption=None, label=None):
    """A longtable; with `caption` it carries its own caption and must not be put in a float."""
    with open(os.path.join(HERE, fname), 'w') as f:
        f.write('\\begin{longtable}{%s}\n' % colfmt)
        head = '\\toprule\n%s \\\\\n\\midrule\n' % ' & '.join(header)
        if caption:
            f.write('\\caption{%s}\\label{%s}\\\\\n%s\\endfirsthead\n' % (caption, label, head))
        f.write(head + '\\endhead\n')
        for r in rows:
            f.write(' & '.join(r) + ' \\\\\n')
        f.write('\\bottomrule\n\\end{longtable}\n')


def cell(a, p=True):
    """'eff (purity)' per band from merged counts."""
    e, ee = ratio(field(a, 'SB1'), field(a, 'D1'))
    pu, _ = ratio(field(a, 'SB1'), field(a, 'S1'))
    return [fmt(e[k], d=3) + (' (%s)' % fmt(pu[k], d=2) if p else '') for k in range(a.shape[1])]


def bandLabels():
    return ['%d--%d' % (lo, hi) if hi else '$>%d$' % lo for lo, hi, _ in BANDS]


def settledTable(variant='cf4_clean'):
    rows = []
    for stem, lab, *_ in present():
        rows.append([lab] + cell(merged(stem, 'reco', variant)) + cell(merged(stem, 'gen', variant), False))
    table(rows, ['Sample'] + ['reco ' + b for b in bandLabels()] + ['gen ' + b for b in bandLabels()], 'appendix_jets_table_settled_eff.tex', 'l' + 'c' * 8)


def tables(variants):
    ss = present()
    names = [s[1] for s in ss]
    rows = []
    for stem, lab, *_ in ss:
        rows.append([lab] + cell(merged(stem, 'reco', 'nominal')) + cell(merged(stem, 'gen', 'nominal'), False))
    table(rows, ['Sample'] + ['reco ' + b for b in bandLabels()] + ['gen ' + b for b in bandLabels()], 'appendix_jets_table_nominal.tex', 'l' + 'c' * 8)
    for what, fname in (('SB1', 'scan_eff'), ('pur', 'scan_pur')):
        band = [(300, 600, (5, 6))]
        rows = []
        for v in variants:
            row = [tex(v)]
            for s in ss:
                a = merged(s[0], 'reco', v, band)
                row.append(fmt(ratio(field(a, 'SB1'), field(a, 'D1' if what == 'SB1' else 'S1'))[0][0], d=3))
            rows.append(row)
        table(rows, ['Variant'] + names, 'appendix_jets_table_%s.tex' % fname, 'l' + 'c' * len(ss),
              ('Reco-level %s for generator boson $300 \\leq \\pt < 600\\GeV$ of all variants.' % ('efficiency' if what == 'SB1' else 'purity')), 'tab:jetscan' + fname[5:])
    rows = []
    for v in variants:
        if 'gen|%s|all' % v not in R[ss[0][0]]['counts']:
            continue
        row = [tex(v)]
        for s in ss:
            a = merged(s[0], 'gen', v, [(300, 600, (5, 6))])
            row.append(fmt(ratio(field(a, 'SB1'), field(a, 'D1'))[0][0], d=3))
        rows.append(row)
    table(rows, ['Variant'] + names, 'appendix_jets_table_scan_gen.tex', 'l' + 'c' * len(ss),
          'Efficiency (gen jets, generator-accepted events) for generator boson $300 \\leq \\pt < 600\\GeV$ of the variants that apply at gen level.', 'tab:jetscan_gen')


# resolution
RES_BINS = [170, 200, 250, 300, 400, 600, 1000]


def wquant(x, w, q):
    o = np.argsort(x)
    c = np.cumsum(w[o])
    return np.interp(np.asarray(q) * c[-1], c, x[o])


def resolution(x, w, nBoot=60, seed=1):
    """(median, half-width of the central 68%, tail fraction beyond 0.3 absolute) of the residual `x`, with bootstrap errors."""
    rng = np.random.default_rng(seed)
    w = np.abs(w)

    def stats(ix):
        q = wquant(x[ix], w[ix], [0.16, 0.5, 0.84])
        return q[1], 0.5 * (q[2] - q[0]), np.sum(w[ix][np.abs(x[ix]) > 0.3]) / np.sum(w[ix])
    if len(x) < 30:
        return None
    s = np.array(stats(np.arange(len(x))))
    boots = np.array([stats(rng.integers(0, len(x), len(x))) for _ in range(nBoot)])
    return s, boots.std(axis=0)


def xsecs():
    import yaml
    return {k: v['xsec'] for k, v in yaml.safe_load(open(os.path.join(HERE, '..', '..', 'analysis', 'xsec.yaml'))).items()}


def pooled(stems):
    """Columns of the samples concatenated, the weights scaled by xsec / genEventSumw so that pooled samples keep their relative yields."""
    xs = xsecs()
    cols = {}
    for s in stems:
        scale = xs[s] / R[s]['info']['genEventSumw']
        for k, v in R[s]['cols'].items():
            cols.setdefault(k, []).append(v * scale if k == 'w' else v)
    return {k: np.concatenate(v) for k, v in cols.items()}


def residualCurves(stems, defs, edges=RES_BINS, mask=None):
    """{name: [(x, median, err, halfwidth, err, tail)]} vs generator boson pT for relative residuals defs[name] = fn(cols) -> residual."""
    c = pooled(stems)
    keep = np.ones(len(c['w']), bool) if mask is None else mask(c)
    out = {}
    for name, fn in defs.items():
        res = fn(c)
        pts = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = (c['genPt'] >= lo) & (c['genPt'] < hi) & np.isfinite(res) & keep
            r = resolution(res[m], c['w'][m]) if m.sum() else None
            if r is not None:
                pts.append((np.sqrt(lo * min(hi, 1500)), r[0][0], r[1][0], r[0][1], r[1][1], r[0][2]))
        out[name] = np.array(pts)
    return out


def rel(est, ref='genPt'):
    return lambda c: (c[est] - c[ref]) / c[ref]


def resFigure(groupStems, defs, name, ylabel='relative residual', labels=None, mask=None):
    fig, axs = plt.subplots(2, len(groupStems), figsize=(4.3 * len(groupStems), 6), squeeze=False, sharex=True)
    for j, (title, stems) in enumerate(groupStems.items()):
        curves = residualCurves(stems, defs, mask=mask)
        for i, (k, p) in enumerate(curves.items()):
            if len(p) == 0:
                continue
            axs[0, j].errorbar(p[:, 0], p[:, 1], p[:, 2], color=COLORS[i % len(COLORS)], marker='o', ms=3, lw=1, label=(labels or {}).get(k, k))
            axs[1, j].errorbar(p[:, 0], p[:, 3], p[:, 4], color=COLORS[i % len(COLORS)], marker='o', ms=3, lw=1)
        axs[0, j].set_title(title)
        axs[0, j].axhline(0, color='#999', lw=0.7)
        style(axs[0, j], '', 'median ' + ylabel)
        style(axs[1, j], r'generator boson $\pt$ [GeV]', 'half-width of central 68\\%')
        axs[0, j].set_xscale('log')
        axs[1, j].set_xscale('log')
        axs[0, j].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'figures', name))
    plt.close(fig)


def dirRes(axis):
    def f(c):
        if axis == 'jet':
            eta, phi = c['jetEta'], c['jetPhi']
        elif axis == 'recoil':
            eta, phi = c['jetEta'], c['phill'] + np.pi
        else:
            eta, phi = c['ax%sEta' % axis], c['ax%sPhi' % axis]
        dphi = (phi - c['genPhi'] + np.pi) % (2 * np.pi) - np.pi
        return np.hypot(eta - c['genEta'], dphi)
    return f


def resolutionTables(groupStems, defs, fname, edges=(200, 300, 400, 600), mask=None):
    rows = []
    for title, stems in groupStems.items():
        curves = residualCurves(stems, defs, list(edges), mask=mask)
        for k, p in curves.items():
            if len(p):
                rows.append([title, k] + [('%.3f / %.3f' % (q[1], q[3])) for q in p] + ['--'] * (len(edges) - 1 - len(p)))
    table(rows, ['Sample', 'Estimator'] + ['%d--%d' % (a, b) for a, b in zip(edges[:-1], edges[1:])], fname, 'll' + 'c' * (len(edges) - 1))


def combined(mask, edges=RES_BINS):
    """Inverse-variance mean of the jet and Z(ll) pT with the half-widths of the two residuals measured in the same generator-pT bin."""
    def hw(r, w):
        q = wquant(r, np.abs(w), [0.16, 0.84])
        return 0.5 * (q[1] - q[0])

    def f(c):
        res = np.full(len(c['w']), np.nan)
        keep = mask(c)
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = keep & (c['genPt'] >= lo) & (c['genPt'] < hi)
            if m.sum() < 30:
                continue
            sj = hw((c['ptJet'][m] - c['genPt'][m]) / c['genPt'][m], c['w'][m])
            sz = hw((c['ptll'][m] - c['genPt'][m]) / c['genPt'][m], c['w'][m])
            wj = sz ** 2 / (sj ** 2 + sz ** 2)
            res[m] = (wj * c['ptJet'][m] + (1 - wj) * c['ptll'][m] - c['genPt'][m]) / c['genPt'][m]
        return res
    return f


def selectedMask(c):
    return c['selBoson'].astype(bool)


def baselineMask(c):
    """The selection of the baseline of ptResolution_20261119c: boson jet selected with the in-job back-to-back values."""
    dphi = np.abs((c['jetPhi'] - c['phill'] + np.pi) % (2 * np.pi) - np.pi)
    return c['selBoson'].astype(bool) & (dphi > 2.8) & (np.abs(c['jetEta']) < 2.0) & (c['ptll'] >= 200)


# (median, half-width) of r = (pT_true - pT_reco)/pT_true from ptResolution_20261119c/resolution.md; the residual here is -r
BASELINE = {('$ZZ$, $WZ$', 'jet'): [(-0.035, 0.105), (-0.024, 0.093), (-0.020, 0.081)], ('$ZZ$, $WZ$', 'Z(ll)'): [(-0.004, 0.119), (0.024, 0.134), (0.029, 0.141)],
            ('$ZH$', 'jet'): [(0.017, 0.146), (0.039, 0.120), (0.027, 0.097)], ('$ZH$', 'Z(ll)'): [(-0.008, 0.142), (0.015, 0.112), (0.015, 0.109)]}


def closureTable(groups):
    rows = []
    for (title, est), base in BASELINE.items():
        curves = residualCurves(groups[title], {est: rel('ptJet' if est == 'jet' else 'ptll')}, [200, 300, 400, 600], mask=baselineMask)[est]
        for i, (lo, hi) in enumerate(((200, 300), (300, 400), (400, 600))):
            if i < len(curves):
                rows.append([title, est, '%d--%d' % (lo, hi), '%.3f / %.3f' % (-base[i][0], base[i][1]), '%.3f / %.3f' % (curves[i][1], curves[i][3])])
    table(rows, ['Sample', 'Estimator', r'$\pt^V$ [GeV]', 'baseline (3b)', 'this study'], 'appendix_jets_table_closure.tex', 'llccc')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', default=os.path.join(HERE, '..', '..', 'analysis', 'work', 'step3_results'))
    ap.add_argument('--only', nargs='*', default=None, help='subset of: eff cat scan tables res')
    args = ap.parse_args()
    load(args.results)
    do = lambda k: args.only is None or k in args.only
    variants = list(json.load(open(os.path.join(args.results, [s for s in SAMPLES if s[0] in R][0][0] + '_variants.json')))['variants'])
    os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
    if do('eff'):
        for b in EEDGES:
            effFigure(b, 'jetEff_%s.pdf' % b)
    if do('cat'):
        for b in ('bosonPt', 'dRqq'):
            catFigure(b, 'jetCat_%s.pdf' % b)
    if do('settled'):
        effFigure('bosonPt', 'jetEffSettled_bosonPt.pdf', 'cf4_clean')
        variantFigure([('cf0_floor', 'leading jet'), ('cf1_pt', r'+ $\ptj>200$'), ('cf2_eta', r'+ $|\eta|<2.4$'), ('cf3_id', '+ TightLepVeto'),
                       ('cf4_clean', '+ cleaning (settled)'), ('cf5_dphi', r'+ $\Delta\phi>2.0$ (not applied)', 1),
                       ('cf6_asym', '+ asym. $<0.3$ (not applied)', 1), ('cf7_veto', r'+ veto $\alpha=0$ (not applied)', 1)], 'jetCutflowSettled.pdf')
    if do('scan'):
        V = lambda *names: [(n, l) for n, l in names]
        variantFigure(V(('cf0_floor', 'leading jet'), ('cf1_pt', r'+ $\ptj>200$'), ('cf2_eta', r'+ $|\eta|<2.4$'), ('cf3_id', '+ TightLepVeto'),
                        ('cf4_clean', r'+ cleaning'), ('cf5_dphi', r'+ $\Delta\phi>2.0$'), ('cf6_asym', '+ asym. $<0.3$ (nominal)'),
                        ('cf7_veto', r'+ veto $\alpha=0$')), 'jetCutflow_seq.pdf')
        variantFigure(V(('nominal', 'nominal'), ('ex_pt', r'no $\ptj$ cut'), ('ex_eta', r'$|\eta|<2.5$'), ('ex_id', 'no ID'), ('ex_clean', 'no cleaning'),
                        ('ex_dphi', r'no $\Delta\phi$'), ('ex_asym', 'no asymmetry')), 'jetCutflow_excl.pdf')
        variantFigure(V(('ptMin170', '170'), ('ptMin185', '185'), ('nominal', '200 (nominal)'), ('ptMin250', '250'), ('ptMin300', '300'), ('ptMin350', '350'),
                        ('ptMin400', '400')), 'jetScan_pt.pdf')
        variantFigure(V(('dphi-1', 'none'), ('nominal', '2.0 (nominal)'), ('dphi2.4', '2.4'), ('dphi2.8', '2.8'), ('dphi3', '3.0')), 'jetScan_dphi.pdf')
        variantFigure(V(('asym0.2', '0.2'), ('nominal', '0.3 (nominal)'), ('asym0.5', '0.5'), ('asym0.8', '0.8'), ('asymnone', 'none')), 'jetScan_asym.pdf')
        variantFigure(V(('nominal', 'none (nominal)'), ('alpha0', '0'), ('alpha0.1', '0.1'), ('alpha0.2', '0.2'), ('alpha0.3', '0.3'), ('alpha0.5', '0.5')),
                      'jetScan_alpha.pdf')
        variantFigure(V(('nominal', 'none (nominal)'), ('mass_axisSD_30', r'$\pm30$'), ('mass_axisSD_20', r'$\pm20$'), ('mass_axisSD_15', r'$\pm15$'),
                        ('mass_axisSD_10', r'$\pm10$')), 'jetScan_mass.pdf')
        variantFigure(V(('nominal', 'none (nominal)'), ('tau21_0.6', r'$\tau_{21}<0.6$'), ('tau21_0.5', '0.5'), ('tau21_0.4', '0.4'), ('tau21_0.3', '0.3'),
                        ('n2_0.3', r'$N_2<0.3$'), ('n2_0.25', '0.25'), ('n2_0.2', '0.2')), 'jetScan_substructure.pdf')
    if do('tables'):
        tables(variants)
        settledTable()
    if do('res'):
        groups = {'$ZZ$, $WZ$': [s[0] for s in present('VV')], '$ZH$': [s[0] for s in present('ZH')], '$ggZH$': [s[0] for s in present('ggZH')]}
        pt = {'jet': rel('ptJet'), 'jet, JEC only': rel('ptJEC'), 'jet, uncorrected': rel('ptRaw'), 'Z(ll)': rel('ptll')}
        resFigure(groups, dict(pt, **{'jet + ISR': rel('ptJetISR')}), 'jetRes_pt.pdf', 'residual $(\\pt^{R} - \\pt^{V})/\\pt^{V}$')
        mass = {'msd': rel('msd', 'genMass'), 'corrected SD': rel('mAxisSD', 'genMass'), 'jet mass': rel('jetMass', 'genMass')}
        resFigure(groups, mass, 'jetRes_mass.pdf', 'mass residual')
        dirs = {a: dirRes(a) for a in ('jet', 'SoftDrop', 'WtaCA', 'recoil')}
        resFigure(groups, dirs, 'jetRes_dir.pdf', '$\\Delta R$ to the boson')
        allp = dict(pt, **{'jet + ISR': rel('ptJetISR')})
        resolutionTables(groups, allp, 'appendix_jets_table_res_pt.tex')
        allp_sel = dict(allp, combined=combined(selectedMask))
        resolutionTables(groups, allp_sel, 'appendix_jets_table_res_pt_sel.tex', mask=selectedMask)
        resFigure(groups, dict(pt, **{'jet + ISR': rel('ptJetISR')}, combined=combined(selectedMask)), 'jetRes_pt_sel.pdf', 'residual $(\\pt^{R} - \\pt^{V})/\\pt^{V}$', mask=selectedMask)
        closureTable(groups)
        resolutionTables(groups, mass, 'appendix_jets_table_res_mass.tex')
        resolutionTables(groups, {a: dirRes(a) for a in ['jet', 'recoil'] + ['SoftDrop', 'SoftDropB1', 'SoftDropZ005', 'Trim', 'WtaCA', 'WtaKT', 'Truth']},
                         'appendix_jets_table_res_dir.tex')


if __name__ == '__main__':
    main()
