"""LO MadGraph5_aMC LHE samples for the Vpol generator-level study (13.6 TeV; decays by MadSpin with full spin
correlations, or a decay chain for polarized samples).

Environment: LCG_109 view (mg5_aMC). Usage: python3 make_lhe.py <sample> [--nevents N] [--seed S] [--cores C]
[--out DIR]; writes DIR/<sample>/Events/run_01*/unweighted_events.lhe.gz (DIR default /uscms_data/d3/srothman/vpolgen).
vpolgen's nHadV/nLepV arguments are listed per sample in FILTER (MadSpin cannot decay two same-type bosons differently,
so mixed decays are generated and filtered).
"""
import argparse
import os
import subprocess

DEFINES = ['define q = u c d s b u~ c~ d~ s~ b~', 'define l+ = e+ mu+', 'define l- = e- mu-', 'define vl = ve vm',
           'define vl~ = ve~ vm~']
CUT_V = {'pt_min_pdg': '{23: 180, 24: 180}'}

# name: (process lines, MadSpin decay lines or None for a decay chain, run_card settings)
SAMPLES = {
    # signal, by final state
    'ZllVqq_ZZ': (['p p > z z'], ['z > l+ l-', 'z > q q'], CUT_V),
    'ZllVqq_WZ': (['p p > w+ z', 'p p > w- z'], ['w+ > q q', 'w- > q q', 'z > l+ l-'], CUT_V),
    'WlnVqq_WZ': (['p p > w+ z', 'p p > w- z'], ['w+ > l+ vl', 'w- > l- vl~', 'z > q q'], CUT_V),
    'WlnVqq_WW': (['p p > w+ w-'], ['w+ > l+ vl', 'w+ > q q', 'w- > l- vl~', 'w- > q q'], CUT_V),
    'AVqq': (['p p > a z', 'p p > a w+', 'p p > a w-'], ['z > q q', 'w+ > q q', 'w- > q q'],
             dict(CUT_V, ptgmin='150')),
    'JVqq': (['p p > z j', 'p p > w+ j', 'p p > w- j'], ['z > q q', 'w+ > q q', 'w- > q q'], CUT_V),
    'TTsemi': (['p p > t t~'], ['t > w+ b, w+ > l+ vl', 't > w+ b, w+ > q q', 't~ > w- b~, w- > l- vl~',
                                't~ > w- b~, w- > q q'], {'pt_min_pdg': '{6: 200}'}),
    'TThad': (['p p > t t~'], ['t > w+ b, w+ > q q', 't~ > w- b~, w- > q q'], {'pt_min_pdg': '{6: 300}'}),
    # vector-boson scattering, electroweak only (QCD=0), m_jj > 500 GeV
    'VBS_ZllVqq_ZZ': (['p p > z z j j QCD=0'], ['z > l+ l-', 'z > q q'], dict(CUT_V, mmjj='500')),
    'VBS_ZllVqq_WZ': (['p p > w+ z j j QCD=0', 'p p > w- z j j QCD=0'], ['w+ > q q', 'w- > q q', 'z > l+ l-'],
                      dict(CUT_V, mmjj='500')),
    'VBS_WlnVqq_WZ': (['p p > w+ z j j QCD=0', 'p p > w- z j j QCD=0'], ['w+ > l+ vl', 'w- > l- vl~', 'z > q q'],
                      dict(CUT_V, mmjj='500')),
    'VBS_WlnVqq_WW': (['p p > w+ w- j j QCD=0'], ['w+ > l+ vl', 'w+ > q q', 'w- > l- vl~', 'w- > q q'],
                      dict(CUT_V, mmjj='500')),
    # backgrounds
    'DYj': (['p p > z j'], ['z > l+ l-'], CUT_V),
    'Wj': (['p p > w+ j', 'p p > w- j'], ['w+ > l+ vl', 'w- > l- vl~'], CUT_V),
    'Aj': (['p p > a j'], [], {'ptgmin': '180'}),
    'QCDjj': (['p p > j j'], [], {'ptj': '250'}),
    # polarized closure (decay chain; the recoil jet carries the cut, decays are not cut)
    'Zj_chain': (['p p > z j, z > q q'], None, {'ptj': '180'}),
    'Zj_pol0': (['p p > z{0} j, z > q q'], None, {'ptj': '180'}),
    'Zj_polT': (['p p > z{T} j, z > q q'], None, {'ptj': '180'}),
}
FILTER = {'ZllVqq_ZZ': (1, 1), 'WlnVqq_WW': (1, 1), 'TTsemi': (1, 1), 'VBS_ZllVqq_ZZ': (1, 1), 'VBS_WlnVqq_WW': (1, 1)}


def script(name, nevents, seed, cores, out):
    procs, decays, cuts = SAMPLES[name]
    lines = ['set automatic_html_opening False', 'set nb_core %d' % cores, 'import model sm'] + DEFINES
    lines.append('generate ' + procs[0])
    lines += ['add process ' + p for p in procs[1:]]
    lines += ['output %s -f' % os.path.join(out, name), 'launch %s' % os.path.join(out, name)]
    lines.append('madspin=ON' if decays else 'madspin=OFF')
    lines += ['set nevents %d' % nevents, 'set iseed %d' % seed, 'set ebeam1 6800', 'set ebeam2 6800',
              'set use_syst False']
    lines += ['set %s %s' % kv for kv in cuts.items()]
    if decays:
        card = os.path.join(out, name + '_madspin_card.dat')
        with open(card, 'w') as f:
            f.write('\n'.join(['set spinmode full', 'set seed %d' % seed] + DEFINES +
                              ['decay ' + d for d in decays] + ['launch']) + '\n')
        lines.append(card)
    lines.append('done')
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sample', choices=sorted(SAMPLES))
    ap.add_argument('--nevents', type=int, default=10000)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--cores', type=int, default=4)
    ap.add_argument('--out', default='/uscms_data/d3/srothman/vpolgen')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, a.sample + '.mg5')
    with open(path, 'w') as f:
        f.write(script(a.sample, a.nevents, a.seed, a.cores, a.out))
    with open(os.path.join(a.out, a.sample + '.log'), 'w') as log:
        subprocess.run(['mg5_aMC', path], stdout=log, stderr=subprocess.STDOUT, check=True, cwd=a.out)


if __name__ == '__main__':
    main()
