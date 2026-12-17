"""The recoil maps of the Herwig showers (Section "Model dependence", paragraph on the recoil maps, and item HW13 of the
issues appendix): the numbers of the Herwig dipole study (planning/shower_production/herwig_dipole.md, sections 2.1-2.3
and 2.6) from its result file. The analysis step is that study's own script (analysis/studies/vpol/
herwigDipoleSummary.py), which wrote result_herwigdipole_v2.json; this script has only the report step and reads only
that file.

Quantities: the share of W whose polar decay angle a shower keeps (H0 in the top frame; H1, leptonic, follows the
dipole map D in the laboratory helicity frame, and its decay azimuth turns by minus the W's azimuth change); the share
of hadronic H1 decays whose truth pair (the pair after the first branching of the W decay's own shower) is turned in
the W rest frame; the leptonic top-frame change (ii) - (i) of H1 and of the round-four dipole template, its decay part
and the decay part on the floor events (the constituent reshuffle); H1 reweighted to the template's (pT(W_l), tilt,
cos^2 theta(i)), and to two of the three, with the gap H1 - template before and after; the tilt (the angle, in the
W_i rest frame, between t_i and the new top carried back by the W's own map) rms of H1 and the template, and H1's
change and tilt rms in the lowest and the 180-300 GeV bin of pT(W_l), and the range over the bins of the excess of
H1's tilt rms over the template's; the production parts of P0 and H0 as shares of H1's (the same map on their
kinematics); the pulls of the gap, of the remaining gap and of the control fold (pT, cos^2 theta(i)), from unrounded
values, errors in quadrature (the study quotes 2.9, 1.0 and 3.3 sigma); the decomposition of the estimator shift
H1 - P0 (selection, decay angles, response); the b-side floor masses of H1 and
of the template.

Known-answer check (asserted, to one unit of the recorded last digit): herwig_dipole.md:362-364 (full samples: H0
keeps cos theta* in 0.9849 of the leptonic and 0.9743 of the hadronic W in the pT window; H1's level (ii) keeps the
hadronic lab angle in 0.8398), :375-376 and :459-460 (production parts -0.00919 +- 0.00016 and -0.00855 +- 0.00017,
decay parts -0.00018 +- 0.00004 and -0.00016 +- 0.00004), :478 (H1's tilt rms 4-5% above the template's in every
pT(W_l) bin), :202 (H1 -0.00937 +- 0.00016, template -0.00871 +- 0.00017), :261 (H1 - P0:
selection +0.0384 +- 0.0030, decay angles -0.0013 +- 0.0011, response -0.0949 +- 0.0029), :470-472 (H1 reweighted to the
template's (pT, tilt): -0.00877 +- 0.00015; (pT, cos^2 theta*(i)): -0.00945 +- 0.00016; all three: -0.00893 +-
0.00015). The 97.46% of :99 is from the quick tenth of the
sample, not this file. Not covered by a recorded value: the swap shares, the
reshuffle on floor events (only bounded, below 1e-4 by :227 and below 1e-6 for H1 as the text says; the study's :75
gives +0.00001 +- 0.00001 for the template, the file +0.000023 +- 0.000004) and the per-bin changes. The tilt
rms is asserted against :412-417 for the template overall (0.166) and for H1 in the 0-50 and 180-300 GeV bins (0.427,
0.066); H1's overall 0.174 there is not reproduced (the file gives 0.1735). The control pull (:471, 3.3) is not asserted: it is
recomputed here from unrounded values (3.2).

One step (report): python3 make_herwigdipole.py
Environment: mambaforge dev (PYTHONPATH=<repo>:<repo>/analysis:<repo>/analysis/studies/vpol:<this directory>).
Inputs: result_herwigdipole_v2.json (anResults.readResult). Outputs: numbers_herwigdipole.tex (macros \\hwd<Quantity>).
"""
import math
import os

import anNumbers
import anResults

# (macro, recorded value, decimals): herwig_dipole.md line in the docstring
KNOWN = [('HzeroKeepLepPct', 98.49, 2), ('HzeroKeepHadPct', 97.43, 2), ('HoneHadTurnedPct', 16.02, 2),
         ('ProdHone', -0.00919, 5), ('ProdHoneErr', 0.00016, 5), ('ProdTmpl', -0.00855, 5), ('ProdTmplErr', 0.00017, 5),
         ('TiltWiderMinPct', 4, 0), ('TiltWiderMaxPct', 5, 0), ('HoneDecay', -0.00018, 5), ('HoneDecayErr', 0.00004, 5),
         ('TmplDecay', -0.00016, 5), ('TmplDecayErr', 0.00004, 5),
         ('HoneTop', -0.00937, 5), ('HoneTopErr', 0.00016, 5), ('TmplTop', -0.00871, 5), ('TmplTopErr', 0.00017, 5),
         ('Sel', 0.0384, 4), ('SelErr', 0.0030, 4), ('DecAng', -0.0013, 4), ('DecAngErr', 0.0011, 4),
         ('Resp', -0.0949, 4), ('RespErr', 0.0029, 4), ('Fold', -0.00893, 5), ('FoldErr', 0.00015, 5),
         ('FoldPtTilt', -0.00877, 5), ('FoldPtTiltErr', 0.00015, 5), ('FoldPtCos', -0.00945, 5),
         ('FoldPtCosErr', 0.00016, 5), ('TiltRmsTmpl', 0.166, 3), ('TiltLowHone', 0.427, 3),
         ('TiltHighHone', 0.066, 3)]


def values(R):
    """The quantities of the docstring, unrounded."""
    M = R['maps']
    lep = {s: M[s]['lep'] for s in ('H1', 'H0', 'P0', 'TMPL')}
    v = {'HzeroKeepLepPct': 100 * lep['H0']['keepsCosTheta'], 'HzeroKeepHadPct': 100 * M['H0']['had']['keepsCosTheta'],
         'HoneLepEvents': lep['H1']['events'], 'HoneFollowsPct': 100 * lep['H1']['followsD'],
         'HoneAzimuthPct': 100 * lep['H1']['azimuthOnD'], 'HoneHadTurnedPct': 100 * (1 - M['H1']['had']['keepsLabAngle']),
         'ChunkEvents': R['idCheck']['events'],
         'ReshuffleTmpl': lep['TMPL']['floor']['decay'][0], 'ReshuffleTmplErr': lep['TMPL']['floor']['decay'][1],
         'ReshuffleHone': abs(lep['H1']['floor']['decay'][0]),
         'SwapPzeroPct': 100 * lep['P0']['topFrame']['production'][0] / lep['H1']['topFrame']['production'][0],
         'SwapHzeroPct': 100 * lep['H0']['topFrame']['production'][0] / lep['H1']['topFrame']['production'][0]}
    for key, s in (('HoneTop', 'H1'), ('TmplTop', 'TMPL')):
        v[key], v[key + 'Err'] = lep[s]['topFrame']['actual']
    for key, s in (('HoneDecay', 'H1'), ('TmplDecay', 'TMPL')):
        v[key], v[key + 'Err'] = lep[s]['topFrame']['decay']
    v['Fold'], v['FoldErr'] = R['folds']['H1 to TMPL']['pT, tilt, cos2(i)']['total']
    v['FoldPtTilt'], v['FoldPtTiltErr'] = R['folds']['H1 to TMPL']['pT, tilt']['total']
    v['FoldPtCos'], v['FoldPtCosErr'] = R['folds']['H1 to TMPL']['pT, cos2(i)']['total']
    # the H1 and template samples are independent: errors of differences in quadrature
    v['Gap'], v['GapErr'] = v['HoneTop'] - v['TmplTop'], math.hypot(v['HoneTopErr'], v['TmplTopErr'])
    v['Resid'], v['ResidErr'] = v['Fold'] - v['TmplTop'], math.hypot(v['FoldErr'], v['TmplTopErr'])
    ratios = [100 * (h['tiltRms'] / t['tiltRms'] - 1) for h, t in zip(lep['H1']['bins'], lep['TMPL']['bins'])]
    v['TiltWiderMinPct'], v['TiltWiderMaxPct'] = min(ratios), max(ratios)
    for key in ('Hone', 'Tmpl'):
        L = lep['H1' if key == 'Hone' else 'TMPL']
        v['TiltRms' + key] = L['tiltRms']
        v['Prod' + key], v['Prod' + key + 'Err'] = L['topFrame']['production']
        v['BinLow' + key] = L['bins'][0]['total'][0]
        v['BinHigh' + key] = L['bins'][3]['total'][0]
        v['TiltLow' + key], v['TiltHigh' + key] = L['bins'][0]['tiltRms'], L['bins'][3]['tiltRms']
    terms = R['decomposition']['H1']['terms']
    for key, t in (('Sel', 'selection'), ('DecAng', 'decayAngles'), ('Resp', 'response'), ('Tot', 'total')):
        v[key], v[key + 'Err'] = terms[t]
    return v


def report(R):
    v = values(R)
    for name, want, d in KNOWN:
        if abs(v[name] - want) > 10 ** -d * 1.0001:
            raise ValueError('known-answer check failed: %s = %r, recorded %r' % (name, v[name], want))
    if v['HoneFollowsPct'] != 100:
        raise ValueError('the text says that every leptonic H1 decay follows the dipole map')
    N = {}
    put = lambda k, fmt, x: N.__setitem__('hwd' + k, fmt % x)
    put('HzeroKeepLepPct', '%.1f', v['HzeroKeepLepPct'])
    put('HzeroKeepHadPct', '%.1f', v['HzeroKeepHadPct'])
    put('HoneLepEventsM', '%.1f', v['HoneLepEvents'] / 1e6)
    put('HoneAzimuthPct', '%.2f', v['HoneAzimuthPct'])
    put('HoneHadTurnedPct', '%.0f', v['HoneHadTurnedPct'])
    put('ChunkEvents', '%d', v['ChunkEvents'])
    put('FloorHone', '%.2f', R['maps']['H1']['lep']['floor']['mass'])
    put('FloorTmpl', '%.2f', R['maps']['TMPL']['lep']['floor']['mass'])
    put('SwapPzeroPct', '%.0f', v['SwapPzeroPct'])
    put('SwapHzeroPct', '%.0f', v['SwapHzeroPct'])
    if v['ReshuffleHone'] >= 1e-6:
        raise ValueError('the text says that the reshuffle moves H1 by less than 1e-6')
    if abs(v['ReshuffleTmpl']) >= 1e-4:
        raise ValueError('the study (herwig_dipole.md:227) finds the reshuffle below 1e-4 in both samples')
    N['hwdReshuffleTmpl'] = '(%+.1f\\pm%.1f)\\times10^{-5}' % (1e5 * v['ReshuffleTmpl'], 1e5 * v['ReshuffleTmplErr'])
    put('ControlPull', '%.1f', abs(v['FoldPtCos'] - v['TmplTop']) / math.hypot(v['FoldPtCosErr'], v['TmplTopErr']))
    for key in ('Gap', 'Resid'):
        put(key + 'Pull', '%.1f', abs(v[key] / v[key + 'Err']))
    for key in ('TiltRmsHone', 'TiltRmsTmpl'):
        put(key, '%.3f', v[key])
    for key in ('TiltWiderMinPct', 'TiltWiderMaxPct'):
        put(key, '%.1f', v[key])
    for key in ('TiltLowHone', 'TiltHighHone'):
        put(key, '%.2f', v[key])
    for key in ('BinLowHone', 'BinHighHone'):
        put(key, '%+.4f', v[key])
    # HoneTop and TmplTop are srHelHone and srHelTmpl of make_showerread: checked here, not written
    for key in ('HoneDecay', 'TmplDecay', 'Fold', 'FoldPtTilt', 'FoldPtCos', 'Gap', 'Resid',
                'ProdHone', 'ProdTmpl'):
        put(key, '%+.5f', v[key])
        put(key + 'Err', '%.5f', v[key + 'Err'])
    for key, d in (('Sel', 3), ('Resp', 3), ('Tot', 3), ('DecAng', 4)):
        put(key, '%+.' + str(d) + 'f', v[key])
        put(key + 'Err', '%.' + str(d) + 'f', v[key + 'Err'])
    anNumbers.writeNumbers(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'numbers_herwigdipole.tex'), N,
                           __file__)


if __name__ == '__main__':
    report(anResults.readResult('herwigdipole_v2'))
