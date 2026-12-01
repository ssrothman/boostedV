"""Writes ZX_careful_step3.yaml from ZX_careful_step1.yaml, so that the two stay in sync.

    python3 make_step3_config.py [ZX_careful_step1.yaml] [ZX_careful_step3.yaml]
Changes with respect to step 1:
  leptons   the settled step-2 selection (AN Table finalsel): high-pT muon ID + loose mini-isolation on hybrid corrected muons,
            medium electrons with |dxy| < 0.2, |dz| < 0.5 (smeared), POG FSR dressing, 27/33 and 15 GeV, mZ +- 20 GeV, the
            trigger ORs of the table; pT(ll) >= 150 GeV; extra-lepton veto off
  jets      no recoil axis (offline: phi of the Z + pi, eta of the jet); reco AK8 from 100 GeV and gen AK8 from 120 GeV, |eta| < 2.5, no identification and no constituent requirement (the
            selections are scanned offline); back-to-back and extra-jet veto disabled, their variables (dPhi, asym, alpha per channel) stored for every jet; no EEC observables
  output    AK4 jets with the JER of the extra-jet veto, gen AK4 jets, the generator hadronic boson; no GenPart
"""
import argparse
import copy
import os

import yaml

here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('src', nargs='?', default=os.path.join(here, 'ZX_careful_step1.yaml'))
ap.add_argument('dst', nargs='?', default=os.path.join(here, 'ZX_careful_step3.yaml'))
ap.add_argument('--step2b', default=os.path.join(here, 'ZX_careful_step2b.yaml'), help='source of the dressing and electron settings')
ap.add_argument('--in-job-alpha', type=float, default=None,
                help='validation variant: the production jet cuts (reco 200 GeV, gen 150 GeV, |eta| < 2.4, ID, 2 constituents) and the '
                     'in-job back-to-back selection with this extraJetAlphaMax, to compare with the offline selection of the relaxed run')
args = ap.parse_args()
src, dst = args.src, args.dst
cfg = yaml.safe_load(open(src))
step2b = yaml.safe_load(open(args.step2b))

MZ, WINDOW = 91.1876, 20.0
PAIR_PT_MIN = 150.0
RECO_AK8_PT_MIN, GEN_AK8_PT_MIN, AK8_ETA_MAX = 100.0, 120.0, 2.5
MU_TRIGGERS = ['HLT_IsoMu24_v*', 'HLT_Mu50_v*', 'HLT_CascadeMu100_v*', 'HLT_HighPtTkMu100_v*']
EL_TRIGGERS = ['HLT_Ele30_WPTight_Gsf_v*', 'HLT_Photon200_v*', 'HLT_Ele115_CaloIdVT_GsfTrkIdT_v*',
               'HLT_Ele50_CaloIdVT_GsfTrkIdT_PFJet165_v*', 'HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL_v*',
               'HLT_DoubleEle33_CaloIdL_MW_v*']
EL_ACCEPT = "abs(superCluster().eta()) < 2.5 && (abs(superCluster().eta()) < 1.4442 || abs(superCluster().eta()) > 1.566)"

reco = cfg['selection']['reco']
reco['dressing']['mode'] = 'fsr'
reco['dressing']['fsr'] = {k: v for k, v in step2b['dressing']['fsr'].items() if k != 'mode'}
reco['electronCorrections'] = copy.deepcopy(step2b['electronCorrections'], ) | {'apply': True}
reco['objects']['looseMuons']['cut'] = "pt > 15 && abs(eta) < 2.4 && passed('CutBasedIdGlobalHighPt') && passed('MiniIsoLoose')"
reco['objects']['looseElectrons']['cut'] = (
    "pt > 15 && %s && electronID('cutBasedElectronID-RunIIIWinter22-V1-medium') > 0.5 && abs(dB('PV2D')) < 0.2 && "
    "abs(dB('PVDZ')) < 0.5" % EL_ACCEPT)
gen = cfg['selection']['gen']
b2bOff = {'enabled': False, 'dPhiMin': 2.8, 'asymmetryMax': 0.3, 'extraJetAlphaMax': -1.0, 'storeVariables': True}
for level, lead in ((reco, {'Zmumu': 27.0, 'Zee': 33.0}), (gen, {'Zmumu': 27.0, 'Zee': 33.0})):
    for ch, spec in level['channels'].items():
        spec.update(leadPtMin=lead[ch], subleadPtMin=15.0, massMin=MZ - WINDOW, massMax=MZ + WINDOW, pairPtMin=PAIR_PT_MIN,
                    vetoes=[], backToBack=dict(b2bOff))
if args.in_job_alpha is not None:
    for level in (reco, gen):
        for spec in level['channels'].values():
            spec['backToBack'] = {'enabled': True, 'dPhiMin': 2.8, 'asymmetryMax': 0.3, 'extraJetAlphaMax': args.in_job_alpha}
for ch, trig in (('Zmumu', MU_TRIGGERS), ('Zee', EL_TRIGGERS)):
    reco['channels'][ch]['triggers'] = list(trig)

for name, c in cfg['jets']['collections'].items():
    gen_ = c['level'] == 'gen'
    if args.in_job_alpha is None:
        c['jetCuts'] = {'ptMin': GEN_AK8_PT_MIN if gen_ else RECO_AK8_PT_MIN, 'absEtaMax': AK8_ETA_MAX, 'idMask': 0,
                        'minConstituents': 0}
    else:
        c['jetCuts'] = {'ptMin': 150.0 if gen_ else 200.0, 'absEtaMax': 2.4, 'idMask': 0 if gen_ else 3, 'minConstituents': 2}
    c['translator']['ptMin'] = min(c['jetCuts']['ptMin'], c['translator']['ptMin']) if args.in_job_alpha is not None else c['jetCuts']['ptMin']
for c in cfg['jets']['collections'].values():
    if 'axes' in c:   # the recoil axis needs the back-to-back channels; offline it is the Z phi + pi with the jet eta
        c['axes']['definitions'] = [d for d in c['axes']['definitions'] if d['type'] != 'recoil']
cfg['observables'] = {n: spec for n, spec in cfg['observables'].items() if spec.get('axis') != 'axisRecoil'}
for spec in cfg['observables'].values():
    spec['collections'] = []

out = cfg['output']
out['genParticles'] = False
out['ak4Jets']['jer'] = True
out['ak4Jets']['jec']['uncKey'] = ''
out['genAK4Jets'] = {'enabled': True, 'name': 'GenAK4Jet', 'src': 'slimmedGenJets', 'cut': 'pt > 20 && abs(eta) < 4.7'}
out['genHadBoson'] = {'enabled': True, 'name': 'GenHadV'}

with open(dst, 'w') as f:
    f.write('# GENERATED by simulation/configs/make_step3_config.py from %s; do not edit.\n'
            % os.path.relpath(src, os.path.dirname(dst)))
    yaml.safe_dump(cfg, f, sort_keys=False, width=120)
