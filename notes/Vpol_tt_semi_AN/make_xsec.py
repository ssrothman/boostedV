"""The cross sections needed to normalise the full-simulation samples of the measurement (Appendix "Cross sections"):
every sample of the pilot manifest with its dataset and the cross section of analysis/xsec.yaml, or 'missing'.

Environment: mambaforge dev or system python3 with PyYAML. Inputs: simulation/production/samples_Vpol_tt_semi_pilot.yaml,
analysis/xsec.yaml, XSEC_KEY (the xsec.yaml key of each manifest sample; None: no key yet).
Outputs: xsec_table.tex, numbers_xsec.tex (number of samples with and without a cross section).
"""
import os

import yaml

import anNumbers

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, '..', '..', 'simulation', 'production', 'samples_Vpol_tt_semi_pilot.yaml')
XSEC = os.path.join(HERE, '..', '..', 'analysis', 'xsec.yaml')
XSEC_KEY = {'TTtoLNu2Q': 'TTtoLNu2Q_powheg', 'TTto2L2Nu': 'TTto2L2Nu_powheg', 'TTto4Q': 'TTto4Q_powheg',
            'TTtoLNu2Q_Mtt-700to1000': 'TTtoLNu2Q_Bin-Mtt-700to1000_powheg', 'TWminustoLNu2Q': 'TWminustoLNu2Q_powheg',
            'TbarWplustoLNu2Q': 'TbarWplustoLNu2Q_powheg', 'TWminusto2L2Nu': 'TWminusto2L2Nu_powheg',
            'TbarWplusto2L2Nu': 'TbarWplusto2L2Nu_powheg', 'TBbarQtoLNu-tchannel': 'TBbarQtoLNu-t-channel-4FS_powheg',
            'TbarBQtoLNu-tchannel': 'TbarBQtoLNu-t-channel-4FS_powheg', 'WWtoLNu2Q': 'WWtoLNu2Q_powheg',
            'WZtoLNu2Q': 'WZtoLNu2Q_powheg', 'WZto2L2Q': 'WZto2L2Q_powheg',
            **{k: v for k, v in {'WtoLNu-2Jets_PTLNu-100': 'WtoLNu-2Jets_Bin-PTLNu-100_amcatnloFXFX', 'WtoLNu-2Jets_PTLNu-200': 'WtoLNu-2Jets_Bin-PTLNu-200_amcatnloFXFX', 'WtoLNu-2Jets_PTLNu-400': 'WtoLNu-2Jets_Bin-PTLNu-400_amcatnloFXFX', 'WtoLNu-2Jets_PTLNu-600': 'WtoLNu-2Jets_Bin-PTLNu-600_amcatnloFXFX', 'DYto2L-2Jets_PTLL-200': 'DYto2L-2Jets_Bin-MLL-50-PTLL-200_amcatnloFXFX', 'DYto2L-2Jets_PTLL-400': 'DYto2L-2Jets_Bin-MLL-50-PTLL-400_amcatnloFXFX', 'DYto2L-2Jets_PTLL-600': 'DYto2L-2Jets_Bin-MLL-50-PTLL-600_amcatnloFXFX', 'TTtoLNu2Q_Mtt-700to1000': 'TTtoLNu2Q_Bin-Mtt-700to1000_powheg'}.items() if not k.startswith('TT')}}


def tex(s):
    return s.replace('_', '\\_')


def main():
    man = yaml.safe_load(open(MANIFEST))['samples']
    xs = yaml.safe_load(open(XSEC))
    rows, have, miss = [], 0, 0
    for name, s in man.items():
        key = XSEC_KEY.get(name)
        ds = s['input']['dataset'].split('/')[1]
        if key is not None and xs.get(key, {}).get('xsec') is not None:
            cell = '%.4g' % xs[key]['xsec']
            have += 1
        else:
            cell = '\\textbf{missing}'
            miss += 1
        rows.append('\\code{%s} & \\code{%s} & %s \\\\' % (tex(name), tex(ds), cell))
    anNumbers.writeTable('xsec_table.tex', 'llr', 'Sample & dataset (RunIII2024Summer24 MiniAODv6) & $\\sigma$ [pb] \\\\',
                         rows, __file__)
    anNumbers.writeNumbers('numbers_xsec.tex', {'xsecHave': '%d' % have, 'xsecMissing': '%d' % miss}, __file__)


if __name__ == '__main__':
    main()
