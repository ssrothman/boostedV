"""Writes samples_table.tex: the longtable of all ZX_careful samples with the number of events (DAS), the cross section and its source.

    python3 make_samples_table.py

Samples: simulation/production/samples_ZX_careful_step1.yaml (dataset names); events: planning/das_cache.json or dasgoclient; cross
sections and their provenance: analysis/xsec.yaml. The source column is a short description of the entry's `source` there.
"""
import json
import os
import re
import subprocess

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
man = yaml.safe_load(open(os.path.join(ROOT, 'simulation/production/samples_ZX_careful_step1.yaml')))['samples']
step2 = yaml.safe_load(open(os.path.join(ROOT, 'simulation/production/samples_ZX_careful_step2.yaml')))['samples']
xsec = yaml.safe_load(open(os.path.join(ROOT, 'analysis/xsec.yaml')))
cache = json.load(open(os.path.join(ROOT, 'planning/das_cache.json')))
DAS = '/cvmfs/cms.cern.ch/common/dasgoclient'


def events(dataset):
    k = 'summary dataset=' + dataset
    if k in cache and cache[k].get('nevents'):
        return cache[k]['nevents']
    out = subprocess.run([DAS, '-query=summary dataset=' + dataset, '-json'], capture_output=True, text=True, check=True).stdout
    return json.loads(out)[0]['summary'][0]['nevents']


def tex(s):
    return s.replace('_', '\\_')


BR = {'2B': '$\\mathcal{B}(H\\to b\\bar b)$', '2C': '$\\mathcal{B}(H\\to c\\bar c)$', '2Glu': '$\\mathcal{B}(H\\to gg)$'}


def source(name):
    if name.startswith('DYto2L') and 'LHEVpt' in name:
        return ('FEWZ 3.1 (NNLO QCD + NLO EW, $m_{\\ell\\ell} > 50\\GeV$, 13.6\\TeV; GEN wiki) for the inclusive sample; the restriction to LHE $V\\,\\pt < 200\\GeV$ is '
                'applied at production and the sum of weights counts every event')
    if name.startswith('DYto2L'):
        return 'FEWZ inclusive $\\times$ LO(bin)/LO(inclusive) (generator LO cross sections, XSDB)'
    if re.match(r'(ZZ|WZ|WW)to', name):
        return 'generator (powheg+pythia8, NLO), user-given 2026-11-16; not a higher-order value'
    if name.startswith('TTto2L2Nu'):
        return 'NNLO+NNLL $t\\bar t$ 923.6\\,pb $\\times\\,(3\\times0.1086)^2$ (GEN wiki, top group)'
    if name.startswith(('TW', 'TbarW')):
        return 'NNLO $tW$ 87.9\\,pb/2 $\\times$ $W$ branching fractions (GEN wiki, top group)'
    if 't-channel' in name:
        return 'NNLO $t$-channel (top 145.0\\,pb, antitop 87.2\\,pb) $\\times$ $W$ branching fraction (GEN wiki, top group)'
    if 's-channel' in name:
        return 'NNLO $s$-channel (top 7.244\\,pb, antitop 4.534\\,pb) $\\times$ $W$ branching fraction (GEN wiki, top group)'
    m = re.match(r'(gg)?ZH_Hto(\w+?)_Zto2L', name)
    if m:
        proc = 'gg$\\to ZH$ 0.1360\\,pb' if m.group(1) else '$q\\bar q\\to ZH$ 0.8079\\,pb'
        return '%s $\\times\\,\\mathcal{B}(Z\\to\\ell\\ell)$ %s (Higgs group, GEN wiki)' % (proc, BR[m.group(2)])
    raise ValueError(name)


GROUPS = [
    ('Drell--Yan', lambda n: n.startswith('DYto2L')),
    ('$ZV$ signal', lambda n: n in ('ZZto2L2Q_powheg', 'WZto2L2Q_powheg')),
    ('$ZH$ signal', lambda n: 'ZH_' in n),
]
isBackground = lambda n: not any(f(n) for _, f in GROUPS)


def row(name, mark=''):
    e = events(man[name]['input']['dataset'])
    key = name
    xs = xsec[key]['xsec']
    return '\\code{%s}%s & %s & %s & %s \\\\\n' % (tex(name), mark, '{:,}'.format(e).replace(',', '\\,'), '%.4g' % xs, source(name))


with open(os.path.join(HERE, 'samples_table.tex'), 'w') as f:
    f.write('\\small\n\\begin{longtable}{>{\\raggedright\\arraybackslash}p{6.9cm}rr>{\\raggedright\\arraybackslash}p{9.8cm}}\n')
    f.write('\\caption{Samples of the \\code{ZX\\_careful} study (Run3Summer22EE MiniAODv4, 13.6\\TeV): number of events (DAS), cross section $\\sigma$ and its source '
            '(\\code{analysis/xsec.yaml}). $\\dagger$: in the step-1 sample list but not in the step-2 production (single-top modes without two generator leptons). '
            'The \\code{PTLL} and LHE $V\\,\\pt$ bins are on the LHE $V$ $\\pt$. The diboson samples include $\\tau$ decays and low-mass $\\gamma^*$. Branching fractions: $\\mathcal{B}(W\\to\\ell\\nu) = 3\\times0.1086$, $\\mathcal{B}(W\\to q\\bar q\') = 0.6741$, $\\mathcal{B}(Z\\to\\ell\\ell) = 3\\times0.0336$.}\n')
    f.write('\\label{tab:samples}\\\\\n\\toprule\nSample (manifest key) & Events & $\\sigma$ [pb] & Source \\\\\n\\midrule\n\\endfirsthead\n')
    f.write('\\toprule\nSample (manifest key) & Events & $\\sigma$ [pb] & Source \\\\\n\\midrule\n\\endhead\n\\bottomrule\n\\endfoot\n')
    names = [n for n in man]
    for title, sel in GROUPS:
        f.write('\\multicolumn{4}{l}{\\emph{%s}} \\\\\n' % title)
        for n in names:
            if sel(n):
                f.write(row(n))
        f.write('\\midrule\n')
    f.write('\\multicolumn{4}{l}{\\emph{Background}} \\\\\n')
    for n in names:
        if isBackground(n):
            f.write(row(n, '' if n in step2 else '$^\\dagger$'))
    f.write('\\end{longtable}\n')
print('rows written')
