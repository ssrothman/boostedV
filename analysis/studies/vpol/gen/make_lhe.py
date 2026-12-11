"""LO MadGraph5_aMC LHE samples for the Vpol generator-level study (13.6 TeV; decays by MadSpin with full spin
correlations, or a decay chain for polarized samples).

Environment: LCG_109 view (mg5_aMC). Usage: python3 make_lhe.py <sample> [--nevents N] [--seed S] [--cores C]
[--out DIR]; writes DIR/<sample>/Events/run_01*/unweighted_events.lhe.gz (DIR default /uscms_data/d3/srothman/vpolgen).
Samples with a user cut (4th SAMPLES field) are written by MG5, get the cut in SubProcesses/dummy_fct.f, then launched.
vpolgen's nHadV/nLepV arguments are listed per sample in FILTER (MadSpin cannot decay two same-type bosons differently,
so mixed decays are generated and filtered).
"""
import argparse
import os
import subprocess

DEFINES = ['define q = u c d s b u~ c~ d~ s~ b~', 'define l+ = e+ mu+', 'define l- = e- mu-', 'define vl = ve vm',
           'define vl~ = ve~ vm~', 'define wq = u c d s u~ c~ d~ s~']
CUT_V = {'pt_min_pdg': '{23: 180, 24: 180}'}

# Fortran body for dummy_cuts in SubProcesses/dummy_fct.f: pT of the sum of the light-jet partons (in the tt
# l+jets decay chains exactly the two hadronic-W quarks) above a threshold; decay-chain resonances cannot carry a cut.
WHAD_PT_CUT_TMPL = '''      double precision pw(0:3)
      integer i, k
      do k = 0, 3
        pw(k) = 0d0
      enddo
      do i = nincoming + 1, nexternal
        if (is_a_j(i)) then
          do k = 0, 3
            pw(k) = pw(k) + p(k, i)
          enddo
        endif
      enddo
      dummy_cuts = dsqrt(pw(1)**2 + pw(2)**2) .gt. %s
'''
WHAD_PT_CUT = WHAD_PT_CUT_TMPL % '180d0'
TT_CHAIN = '(t > w+%s b, w+ > wq wq), (t~ > w- b~, w- > l- vl~)'
TT_CHAIN_CC = '(t > w+ b, w+ > l+ vl), (t~ > w-%s b~, w- > wq wq)'


def ttChain(pol):
    return ['p p > t t~, ' + TT_CHAIN % pol, 'p p > t t~, ' + TT_CHAIN_CC % pol]


# name: (process lines, MadSpin decay lines or None for a decay chain, run_card settings[, dummy_cuts body])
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
    # tt l+jets: more statistics (same as TTsemi), the merged-top regime, and polarized hadronic-W closure samples
    'TTsemi_ext1': (['p p > t t~'], ['t > w+ b, w+ > l+ vl', 't > w+ b, w+ > q q', 't~ > w- b~, w- > l- vl~',
                                     't~ > w- b~, w- > q q'], {'pt_min_pdg': '{6: 200}'}),
    'TTsemi_pt450': (['p p > t t~'], ['t > w+ b, w+ > l+ vl', 't > w+ b, w+ > q q', 't~ > w- b~, w- > l- vl~',
                                      't~ > w- b~, w- > q q'], {'pt_min_pdg': '{6: 450}'}),
    'TTsemi_chain': (ttChain(''), None, {}, WHAD_PT_CUT),
    'TTsemi_W0': (ttChain('{0}'), None, {}, WHAD_PT_CUT),
    'TTsemi_WT': (ttChain('{T}'), None, {}, WHAD_PT_CUT),
    # generation tests of the transverse sample's purity: phase-space strategy, W pT threshold
    # template production: unpolarized decay chain in independent 400k-event runs (polarized by ME weights, me_weights.py)
    **{'TTsemi_tmpl%d' % i: (ttChain(''), None, {}, WHAD_PT_CUT) for i in range(10)},
    'TTsemi_WT_rep': (ttChain('{T}'), None, {}, WHAD_PT_CUT),
    'TTsemi_WT_sde2': (ttChain('{T}'), None, {'sde_strategy': '2'}, WHAD_PT_CUT),
    'TTsemi_WT_cut120': (ttChain('{T}'), None, {}, WHAD_PT_CUT_TMPL % '120d0'),
    # generation tests of the transverse sample's purity: helicity recycling off; Monte Carlo over helicities
    'TTsemi_WT_nohr': (ttChain('{T}'), None, {}, WHAD_PT_CUT),
    'TTsemi_WT_nhel1': (ttChain('{T}'), None, {'nhel': '1'}, WHAD_PT_CUT),
    'TTsemi_W0_nohr': (ttChain('{0}'), None, {}, WHAD_PT_CUT),
    # inclusive l+jets decay chain (no W pT requirement): the resolved category and the category boundaries
    **{'TTsemi_incl%d' % i: (ttChain(''), None, {}) for i in range(10)},
    # MadGraph without weight truncation in the unweighting (submit_lhe.py patches a copy for *_notrunc*)
    'TTsemi_WT_notrunc': (ttChain('{T}'), None, {}, WHAD_PT_CUT),
    'TTsemi_W0_notrunc': (ttChain('{0}'), None, {}, WHAD_PT_CUT),
    'TTsemi_chain_notrunc': (ttChain(''), None, {}, WHAD_PT_CUT),
    **{'TTsemi_incl_notrunc%d' % i: (ttChain(''), None, {}) for i in range(5)},
    # diagnostics of the W decay angle of the inclusive sample: no helicity recycling, massless b
    'TTsemi_incl_nohr': (ttChain(''), None, {}),
    'TTsemi_incl_mb0': (ttChain(''), None, {'mass 5': '0'}),
    # the same without cuts, decayed by MadSpin instead of the decay chain of MadEvent
    **{'TTsemi_incl_ms%d' % i: (['p p > t t~'], ['t > w+ b, w+ > l+ vl', 't > w+ b, w+ > q q', 't~ > w- b~, w- > l- vl~',
                                                  't~ > w- b~, w- > q q'], {}) for i in range(40)},
}
OUTPUT_OPTIONS = {k: ' --hel_recycling=False' for k in ('TTsemi_WT_nohr', 'TTsemi_W0_nohr', 'TTsemi_incl_nohr')}
FILTER = {'ZllVqq_ZZ': (1, 1), 'WlnVqq_WW': (1, 1), 'TTsemi': (1, 1), 'TTsemi_ext1': (1, 1), 'TTsemi_pt450': (1, 1), 'VBS_ZllVqq_ZZ': (1, 1), 'VBS_WlnVqq_WW': (1, 1)}


def script(name, nevents, seed, cores, out, stage='all'):
    """MG5 script; stage 'output' stops after writing the process directory, 'launch' only generates."""
    procs, decays, cuts = SAMPLES[name][:3]
    lines = ['set automatic_html_opening False', 'set nb_core %d' % cores]
    if stage != 'launch':
        lines += ['import model sm'] + DEFINES
        lines.append('generate ' + procs[0])
        lines += ['add process ' + p for p in procs[1:]]
        lines.append('output %s -f%s' % (os.path.join(out, name), OUTPUT_OPTIONS.get(name, '')))
    if stage == 'output':
        return '\n'.join(lines) + '\n'
    lines.append('launch %s' % os.path.join(out, name))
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
    userCut = SAMPLES[a.sample][3] if len(SAMPLES[a.sample]) > 3 else None
    stages = ['output', 'launch'] if userCut else ['all']
    with open(os.path.join(a.out, a.sample + '.log'), 'w') as log:
        for stage in stages:
            path = os.path.join(a.out, '%s%s.mg5' % (a.sample, '' if stage == 'all' else '_' + stage))
            with open(path, 'w') as f:
                f.write(script(a.sample, a.nevents, a.seed, a.cores, a.out, stage))
            subprocess.run(['mg5_aMC', path], stdout=log, stderr=subprocess.STDOUT, check=True, cwd=a.out)
            if stage == 'output':
                insertUserCut(os.path.join(a.out, a.sample, 'SubProcesses', 'dummy_fct.f'), userCut)


def insertUserCut(path, body):
    """Replaces the 'dummy_cuts=.true.' of MG5's template with `body`; fails if the template changed."""
    s = open(path).read()
    anchor = '      dummy_cuts=.true.\n'
    if s.count(anchor) != 1:
        raise SystemExit('unexpected dummy_fct.f template: ' + path)
    head, tail = s.split(anchor)
    # Fortran declarations must precede executable statements: put ours before the first statement after the includes.
    decl = '      COMMON /TO_SPECISA/'
    i = head.index(decl)
    i = head.index('\n', head.index('do_cuts', i)) + 1
    decls = ''.join(l + '\n' for l in body.splitlines() if l.strip().startswith(('double precision', 'integer')))
    stmts = ''.join(l + '\n' for l in body.splitlines() if not l.strip().startswith(('double precision', 'integer')))
    open(path, 'w').write(head[:i] + decls + head[i:] + stmts + tail)


if __name__ == '__main__':
    main()
