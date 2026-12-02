"""Figures and tables of the background-rejection appendix (appendix_bkg.tex) from `analysis/studies/bkgScan.py` summaries.

    source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
    python3 make_step4_results.py [--results ../../analysis/work/step4_results]

Reads summary_{both,Zmumu,Zee}.json (and the per-sample _meta/_sample json) and writes plots/ZX_careful_AN/figures/bkg*.pdf and appendix_bkg_table_*.tex.
Signal = the selected jet is the generator-boson jet; yields at 300 fb^-1 (a projection).
"""
import argparse
import glob
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
from anPaths import FIGURES  # noqa: E402
COLORS = ['#2a78d6', '#eb6834', '#2a9d62', '#7a4cc2']
FAMILIES = [('ptll', r'$p_T(\ell\ell)$ threshold'), ('massWindow', r'$|m_{\ell\ell}-m_Z|$ window'), ('dPhi', r'$\Delta\phi$ (jet, $Z$)'),
            ('asym', 'asymmetry'), ('alpha', r'extra-jet $\alpha$'), ('met', 'MET'), ('metSig', 'MET significance'), ('extraLepton', 'extra-lepton veto')]
TEXFAM = {'ptll': '$\\ptll \\geq$', 'massWindow': '$|m_{\\ell\\ell}-m_Z| <$', 'dPhi': '$\\Delta\\phi >$', 'asym': 'asym $<$', 'alpha': '$\\alpha$',
          'met': 'MET $<$', 'metSig': 'MET sig. $<$', 'extraLepton': 'extra-lepton veto'}
BANDTEX = {'all': 'all', '200-300': '200--300', '300-400': '300--400', '>400': '$>400$'}
S = {}


def style(ax, xl, yl):
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.grid(color='#d9d8d4', lw=0.5)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES, name))
    plt.close(fig)


def frontier(pts):
    """Non-dominated (sigEff, bkgEff) points, ascending, with the origin and (1, 1)."""
    best, out = np.inf, []
    for s, b in sorted(set(pts) | {(0.0, 0.0), (1.0, 1.0)}, reverse=True):
        if b < best:
            out.append((s, b))
            best = b
    return sorted(out)


def rocFigure(ch='both', band='all', name='bkg_roc.pdf'):
    """Background efficiency vs signal efficiency of every scan point, two panels of four families, with the random-cut diagonal."""
    d = S[ch]
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 4.4), sharey=True)
    for k, ax in enumerate(axs):
        for i, (fam, lab) in enumerate(FAMILIES[4 * k:4 * k + 4]):
            pts = [(p['sigEff'], p['bkgEff']) for p in d['scans'][band][fam]]
            fr = frontier(pts)
            ax.plot([p[0] for p in fr], [p[1] for p in fr], color=COLORS[i], lw=1.2, label=lab)
            ax.plot(*zip(*pts), color=COLORS[i], marker='o', ms=3, ls='none', alpha=0.8)
        ax.plot([0, 1], [0, 1], color='#999999', lw=0.8, ls='--')
        style(ax, 'signal efficiency', 'background efficiency' if k == 0 else '')
        ax.set_xlim(0, 1.02)
        ax.set_ylim(0, 1.02)
        ax.legend(fontsize=8, loc='upper left')
    save(fig, name)


def sigFigure(ch='both', name='bkg_sob.pdf'):
    """S/sqrt(B) relative to the baseline for the one-dimensional families, pT(ll) bands as panels."""
    d = S[ch]
    bands = [b for b in d['bands'] if b != 'all']
    fig, axs = plt.subplots(1, len(bands), figsize=(3.4 * len(bands), 3.8), sharey=True)
    for ax, band in zip(np.atleast_1d(axs), bands):
        base = d['baseline'][band]['sOverSqrtB']
        for i, fam in enumerate(['dPhi', 'alpha', 'met', 'metSig']):
            pts = d['scans'][band][fam]
            x = [p['sigEff'] for p in pts]
            ax.plot(x, [p['sOverSqrtB'] / base for p in pts], color=COLORS[i], marker='o', ms=3, lw=1, label=dict(FAMILIES)[fam])
        ax.axhline(1, color='#999999', lw=0.8, ls='--')
        ax.set_title(r'$p_T(\ell\ell)$ %s GeV' % band.replace('>', '>'), fontsize=9)
        style(ax, 'signal efficiency', r'$S/\sqrt{B}$ / baseline' if ax is np.atleast_1d(axs)[0] else '')
        ax.set_ylim(0.5, 1.1)
    np.atleast_1d(axs)[0].legend(fontsize=7, loc='lower right')
    save(fig, name)


def vetoFigure(ch='both', name='bkg_veto.pdf'):
    """Signal and background efficiency of the extra-lepton veto grid (pT threshold x ID level), IP cut off (left) and on (right)."""
    d = S[ch]
    pts = {p['label']: p for p in d['scans']['all']['extraLepton']}
    thr, lv = [5, 7, 10, 15, 20], range(5)
    fig, axs = plt.subplots(2, 2, figsize=(7.6, 6.2), sharex=True, sharey=True)
    for r, key in enumerate(('sigEff', 'bkgEff')):
        for ip in (0, 1):
            m = np.array([[pts['nx_pt%d_L%d_ip%d==0' % (t, l, ip)][key] for t in thr] for l in lv])
            ax = axs[r, ip]
            ax.imshow(m, origin='lower', cmap='Blues', vmin=0.3, vmax=1.0, aspect='auto')
            for i in range(m.shape[0]):
                for j in range(m.shape[1]):
                    ax.text(j, i, '%.3f' % m[i, j], ha='center', va='center', fontsize=7, color='white' if m[i, j] > 0.75 else 'black')
            ax.set_xticks(range(len(thr)))
            ax.set_xticklabels(thr)
            ax.set_yticks(range(5))
            ax.set_yticklabels(['none', 'loose', 'loose+iso', 'medium', 'tight'])
            ax.set_title('%s, IP cut %s' % ('signal' if r == 0 else 'background', 'on' if ip else 'off'), fontsize=9)
            if r == 1:
                ax.set_xlabel(r'veto lepton $p_T$ threshold [GeV]')
    save(fig, name)


def fmt(v, d=3):
    return '--' if v is None or not np.isfinite(v) else ('%.*f' % (d, v))


def table(rows, header, fname, colfmt, caption=None, label=None):
    with open(os.path.join(HERE, fname), 'w') as f:
        f.write('\\begin{longtable}{%s}\n' % colfmt)
        head = '\\toprule\n%s \\\\\n\\midrule\n' % ' & '.join(header)
        if caption:
            f.write('\\caption{%s}\\label{%s}\\\\\n%s\\endfirsthead\n' % (caption, label, head))
        f.write(head + '\\endhead\n')
        for r in rows:
            f.write(' & '.join(r) + ' \\\\\n')
        f.write('\\bottomrule\n\\end{longtable}\n')


def yieldTable():
    d = S['both']
    rows = []
    for g in d['signalGroups']:
        rows.append(['signal', g.replace('->', '$\\to$').replace('2l2q', '2$\\ell$2$q$')] + [fmt(d['baseline'][b]['sig'][g], 1) for b in d['bands']])
    for g in d['backgroundGroups']:
        rows.append(['background', g.replace('->', '$\\to$').replace('2l2q', '2$\\ell$2$q$').replace('4l', '4$\\ell$').replace('3lnu', '3$\\ell\\nu$')] +
                    [fmt(d['baseline'][b]['bkg'][g], 1) for b in d['bands']])
    rows.append(['', '$S/\\sqrt{B}$ both'] + [fmt(d['baseline'][b]['sOverSqrtB'], 2) for b in d['bands']])
    for ch in ('Zmumu', 'Zee'):
        rows.append(['', '$S/\\sqrt{B}$ %s' % ch] + [fmt(S[ch]['baseline'][b]['sOverSqrtB'], 2) for b in d['bands']])
    table(rows, ['', 'Process'] + ['$\\ptll$ %s' % BANDTEX[b] for b in d['bands']], 'appendix_bkg_table_yield.tex', 'llcccc')


def scanTable(band='all'):
    d = S['both']
    base = d['baseline'][band]['sOverSqrtB']
    rows = []
    for fam, _ in FAMILIES:
        pts = d['scans'][band][fam]
        if fam == 'extraLepton':
            keep = {'nx_pt10_L1_ip0==0', 'nx_pt10_L2_ip0==0', 'nx_pt10_L3_ip1==0', 'nx_pt15_L4_ip1==0', 'nx_pt5_L0_ip0==0', 'nx_pt20_L1_ip1==0'}
            pts = [p for p in pts if p['label'] in keep]
        for p in pts:
            lab = p['label'].replace('<', '$<$').replace('>', '$>$').replace('|mll-mZ|', '$|m_{\\ell\\ell}-m_Z|$').replace('==', '$=$').replace('_', '\\_')
            lab = lab.replace('ptll$>$=', '$\\ptll\\geq$').replace('dPhi', '$\\Delta\\phi$').replace('metSig', 'MET sig.').replace('met$', 'MET$').replace('asym', 'asym.')
            rows.append([lab, '%.3f $\\pm$ %.3f' % (p['sigEff'], p['sigErr']), '%.3f $\\pm$ %.3f' % (p['bkgEff'], p['bkgErr']),
                         fmt(p['sOverSqrtB'] / base, 3), fmt(p['nEffBkg'], 0)] + [fmt(p['sigGroups'][g], 2) for g in d['signalGroups']] +
                        [fmt(p['bkgGroups'][g], 2) for g in ('DY', 'ttbar')])
    table(rows, ['Requirement', 'sig. eff.', 'bkg. eff.', '$(S/\\sqrt{B})/$base', '$n_\\mathrm{eff}^B$'] + ['%s' % g.replace('->2l2q', '').replace('->', '') for g in d['signalGroups']] + ['DY', '$t\\bar t$'],
          'appendix_bkg_table_scan.tex', 'lcccrcccccc',
          'Single requirements on top of the settled selection, $\\ptll > 150\\GeV$, both channels. Efficiencies are relative to the baseline (selected jet, all $\\ptll \\geq 150\\GeV$); $S$ is the boson-jet signal; '
          'the last six columns are efficiencies of the signal groups $ZZ$, $WZ$, $ZH$, $ggZH$ and of the DY and $t\\bar t$ background.', 'tab:bkgscan')


def rejTable():
    d = S['both']
    rows = []
    for fam, _ in FAMILIES:
        row = [TEXFAM[fam].replace('$\\ptll \\geq$', '$\\ptll$ threshold')]
        for band in d['bands']:
            r = d['rejection'][band].get(fam, {})
            row.append(' / '.join(fmt(r.get(t), 2) for t in ('0.5', '0.7', '0.9')))
        rows.append(row)
    table(rows, ['Family'] + ['%s' % BANDTEX[b] for b in d['bands']], 'appendix_bkg_table_rej.tex', 'lcccc')


def lostTable(prod):
    rows = []
    for p in sorted(glob.glob(os.path.join(prod, '*', 'merged', 'sample.json'))):
        j = json.load(open(p))
        nu, nm = len(j['jobs']), len(j['missing'])
        if nm:
            rows.append([j['sample'].replace('_', '\\_'), str(nu), str(nm), '%.0f\\%%' % (100. * nu / (nu + nm))])
    table(rows, ['Sample', 'jobs used', 'jobs lost', 'used'], 'appendix_bkg_table_lost.tex', 'lccc')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', default=os.path.join(HERE, '..', '..', 'analysis', 'work', 'step4_results'))
    ap.add_argument('--production', default=os.path.join(HERE, '..', '..', 'simulation', 'production', 'work', '20261124_zxcareful-step4'))
    a = ap.parse_args()
    for ch in ('both', 'Zmumu', 'Zee'):
        S[ch] = json.load(open(os.path.join(a.results, 'summary_%s.json' % ch)))
    os.makedirs(FIGURES, exist_ok=True)
    rocFigure()
    sigFigure()
    vetoFigure()
    yieldTable()
    scanTable()
    rejTable()
    lostTable(a.production)


if __name__ == '__main__':
    main()
