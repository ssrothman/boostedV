"""Writes ZX_careful_step2.yaml: the lepton-study configuration of leptonStudy_cfg.py, with the selection variants of the
ZX_careful plan (ZX_careful_step2_plan.md) expanded from compact tables. The inputs, muon corrections and particle-level
settings are copied from ZX_test.yaml so that they stay in sync.

    python3 make_step2_config.py [ZX_test.yaml] [ZX_careful_step2.yaml]
python3 make_step2_config.py --set=nominal    -> ZX_careful_step2b.yaml: the nominal selections of the review (muon loose + mini-isolation + impact
    parameter, or high-pT + mini-isolation; electron medium; 27/15 and 33/15 GeV, window mZ +- 20 GeV) with the bare, PF-photon-cone and
    FSR-dressed sources, the ID scan at the nominal thresholds, every candidate stored per lepton, and more per-lepton variables.

Variants are one-at-a-time scans around a nominal point per flavour, plus a few combinations. The muon IDs and isolations
are PAT selector names (MUO POG), the electron IDs are the Run-3 Winter22 cut-based and MVA IDs of slimmedElectrons.
"""
import os
import sys

import yaml

here = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
SET = 'nominal' if '--set=nominal' in sys.argv else 'scan'
src = args[0] if len(args) > 0 else os.path.join(here, 'ZX_test.yaml')
dst = args[1] if len(args) > 1 else os.path.join(here, 'ZX_careful_step2%s.yaml' % ('b' if SET == 'nominal' else ''))
base = yaml.safe_load(open(src))

MZ = 91.1876
MZ_WINDOW = (61.1876, 121.1876)
GAP = '(abs(superCluster().eta()) < 1.4442 || abs(superCluster().eta()) > 1.566)'
MU_KIN = 'pt > 5 && abs(eta) < 2.4'
EL_KIN = 'pt > 5 && abs(superCluster().eta()) < 2.5 && ' + GAP


def mu(*names):
    return ' && '.join("passed('%s')" % n for n in names)


def el(name):
    return "electronID('%s') > 0.5" % name


def cutBased(wp):
    return el('cutBasedElectronID-RunIIIWinter22-V1-' + wp)


def mva(kind, wp):
    """The MVA decision recomputed in-job (userInt, see leptonStudy_cfg.py); the MiniAOD noIso barrel decisions are buggy."""
    return "userInt('mva%s_WP%s') > 0" % ('Iso' if kind == 'iso' else 'NoIso', wp[2:])


def mvaStored(kind, wp):
    return el('mvaEleID-RunIIIWinter22-%s-V1-%s' % (kind, wp))


def join(*cuts):
    return ' && '.join(c for c in cuts if c)


variants = []
MUON_SF_FILE = '/cvmfs/cms-griddata.cern.ch/cat/metadata/MUO/Run3-22EFGSep23-Summer22EE-NanoAODv12/2026-06-18/muon_Z.json.gz'
ELECTRON_SF_FILE = '/cvmfs/cms-griddata.cern.ch/cat/metadata/EGM/Run3-22EFGSep23-Summer22EE-NanoAODv12/latest/electron.json.gz'
EGM_YEAR = '2022Re-recoE+PromptFG'
MUON_ID_KEY = {'loose': 'Loose', 'medium': 'Medium', 'tight': 'Tight', 'highpt': 'HighPt', 'trkhighpt': 'TrkHighPt'}
MUON_ISO_KEY = {'PFIsoLoose': 'LoosePFIso', 'PFIsoTight': 'TightPFIso', 'TkIsoLoose': 'LooseRelTkIso',
                'TkIsoTight': 'TightRelTkIso', 'MiniIsoLoose': 'LooseMiniIso', 'MiniIsoMedium': 'MediumMiniIso'}
EL_ID_WP = {'veto': 'Veto', 'loose': 'Loose', 'medium': 'Medium', 'tight': 'Tight', 'mvaIsoWP80': 'wp80iso',
            'mvaIsoWP90': 'wp90iso', 'mvaNoIsoWP80': 'wp80noiso', 'mvaNoIsoWP90': 'wp90noiso', 'mvaNoIsoWP80Stored': 'wp80noiso',
            'mvaNoIsoWP90Stored': 'wp90noiso'}


def muonKeys():
    import gzip
    import json
    return {c['name'] for c in json.load(gzip.open(MUON_SF_FILE))['corrections']}


MUON_KEYS = muonKeys()
missingSF = []


def muonSF(idn, iso):
    """MUO ID and isolation SF terms of a muon variant; a key missing from the file is recorded and not applied (SF 1)."""
    terms = []
    if idn in MUON_ID_KEY:
        keys = [('id', 'NUM_%sID_DEN_TrackerMuons' % MUON_ID_KEY[idn])]
        if iso in MUON_ISO_KEY:
            keys.append(('iso', 'NUM_%s_DEN_%sID' % (MUON_ISO_KEY[iso], MUON_ID_KEY[idn])))
        for name, key in keys:
            if key in MUON_KEYS:
                terms.append(dict(name=name, file=MUON_SF_FILE, key=key, convention='muon'))
            else:
                missingSF.append(key)
    return terms


def electronSF(idn):
    """EGM reco SF (pt-dependent working point) and ID SF terms of an electron variant."""
    reco = dict(name='reco', file=ELECTRON_SF_FILE, key='Electron-ID-SF', convention='electron', year=EGM_YEAR,
                workingPoints=[dict(ptMin=0.0, ptMax=20.0, name='RecoBelow20'), dict(ptMin=20.0, ptMax=75.0, name='Reco20to75'),
                               dict(ptMin=75.0, ptMax=1.0e9, name='RecoAbove75')])
    terms = [reco]
    if idn in EL_ID_WP:
        terms.append(dict(name='id', file=ELECTRON_SF_FILE, key='Electron-ID-SF', convention='electron', year=EGM_YEAR,
                          workingPoints=[dict(ptMin=0.0, ptMax=1.0e9, name=EL_ID_WP[idn])]))
    return terms


def add(name, source, cut, lead, sub, window=MZ_WINDOW, sf=(), **kw):
    variants.append(dict(name=name, source=source, objectCut=cut, leadPtMin=float(lead), subleadPtMin=float(sub),
                         massMin=float(window[0]), massMax=float(window[1]), sfTerms=list(sf), **kw))


# ---- muons: nominal = hybrid momentum with corrections, HighPt ID + loose tracker isolation, 26/15 GeV ----
NOM_MU = join(MU_KIN, mu('CutBasedIdGlobalHighPt', 'TkIsoLoose'))
NOM_MU_SF = muonSF('highpt', 'TkIsoLoose')
mids = {'none': '', 'loose': mu('CutBasedIdLoose'), 'medium': mu('CutBasedIdMedium'), 'tight': mu('CutBasedIdTight'),
        'highpt': mu('CutBasedIdGlobalHighPt'), 'trkhighpt': mu('CutBasedIdTrkHighPt')}
for k, c in mids.items():
    add('mu_id_%s' % k, 'mu_hybrid', join(MU_KIN, c), 26, 15, sf=muonSF(k, None))
for idn in ('loose', 'medium', 'tight'):
    for iso in ('PFIsoLoose', 'PFIsoTight', 'MiniIsoLoose', 'MiniIsoMedium'):
        add('mu_%s_%s' % (idn, iso), 'mu_hybrid', join(MU_KIN, mids[idn], mu(iso)), 26, 15, sf=muonSF(idn, iso))
for idn in ('highpt', 'trkhighpt'):
    for iso in ('TkIsoLoose', 'TkIsoTight', 'MiniIsoLoose'):
        add('mu_%s_%s' % (idn, iso), 'mu_hybrid', join(MU_KIN, mids[idn], mu(iso)), 26, 15, sf=muonSF(idn, iso))
for lead in (20, 26, 30, 40):
    for sub in (10, 15, 20, 25):
        if sub <= lead:
            add('mu_pt_%d_%d' % (lead, sub), 'mu_hybrid', NOM_MU, lead, sub, sf=NOM_MU_SF)
for lo, hi in ((81, 101), (71, 111), (61.1876, 121.1876), (50, 130), (40, 150), (20, 1000)):
    add('mu_window_%g_%g' % (lo, hi), 'mu_hybrid', NOM_MU, 26, 15, (lo, hi), sf=NOM_MU_SF)
for src_ in ('mu_pf', 'mu_hybrid', 'mu_tunep', 'mu_hybrid_nocorr'):
    add('mu_source_%s' % src_, src_, NOM_MU, 26, 15, sf=NOM_MU_SF)
add('mu_choice_scalarSum', 'mu_hybrid', NOM_MU, 26, 15, pairChoice='scalarSum', sf=NOM_MU_SF)
add('mu_samesign', 'mu_hybrid', NOM_MU, 26, 15, oppositeCharge=False, sf=NOM_MU_SF)
for ptll in (100.0, 200.0):
    add('mu_pairPt_%d' % ptll, 'mu_hybrid', NOM_MU, 26, 15, pairPtMin=ptll, sf=NOM_MU_SF)
add('mu_dR_0p1', 'mu_hybrid', NOM_MU, 26, 15, dRMin=0.1, sf=NOM_MU_SF)
add('mu_dxydz', 'mu_hybrid', join(NOM_MU, 'abs(dB(\'PV2D\')) < 0.2 && abs(dB(\'PVDZ\')) < 0.5'), 26, 15, sf=NOM_MU_SF)

# ---- electrons: nominal = smeared, cut-based tight, 35/15 GeV ----
NOM_EL = join(EL_KIN, cutBased('tight'))
NOM_EL_SF = electronSF('tight')
eids = {'none': '', 'veto': cutBased('veto'), 'loose': cutBased('loose'), 'medium': cutBased('medium'),
        'tight': cutBased('tight'), 'mvaIsoWP80': mva('iso', 'wp80'), 'mvaIsoWP90': mva('iso', 'wp90'),
        'mvaNoIsoWP80': mva('noIso', 'wp80'), 'mvaNoIsoWP90': mva('noIso', 'wp90'),
        'mvaNoIsoWP80Stored': mvaStored('noIso', 'wp80'), 'mvaNoIsoWP90Stored': mvaStored('noIso', 'wp90')}
for k, c in eids.items():
    add('el_id_%s' % k, 'el_smeared', join(EL_KIN, c), 35, 15, sf=electronSF(k))
for lead in (25, 32, 35, 40):
    for sub in (10, 15, 20, 25):
        if sub <= lead:
            add('el_pt_%d_%d' % (lead, sub), 'el_smeared', NOM_EL, lead, sub, sf=NOM_EL_SF)
for lo, hi in ((81, 101), (71, 111), (61.1876, 121.1876), (50, 130), (40, 150), (20, 1000)):
    add('el_window_%g_%g' % (lo, hi), 'el_smeared', NOM_EL, 35, 15, (lo, hi), sf=NOM_EL_SF)
for src_ in ('el_raw', 'el_smeared'):
    add('el_source_%s' % src_, src_, NOM_EL, 35, 15, sf=NOM_EL_SF)
add('el_choice_scalarSum', 'el_smeared', NOM_EL, 35, 15, pairChoice='scalarSum', sf=NOM_EL_SF)
add('el_samesign', 'el_smeared', NOM_EL, 35, 15, oppositeCharge=False, sf=NOM_EL_SF)
for ptll in (100.0, 200.0):
    add('el_pairPt_%d' % ptll, 'el_smeared', NOM_EL, 35, 15, pairPtMin=ptll, sf=NOM_EL_SF)
add('el_dR_0p1', 'el_smeared', NOM_EL, 35, 15, dRMin=0.1, sf=NOM_EL_SF)

if SET == 'nominal':
    variants.clear()
    MU_IP = "abs(dB('PV2D')) < 0.2 && abs(dB('PVDZ')) < 0.5"
    NOM_WINDOW = (MZ - 20.0, MZ + 20.0)
    NOM_A = join(MU_KIN, mu('CutBasedIdLoose', 'MiniIsoLoose'), MU_IP)     # loose ID + mini-isolation + impact parameter
    NOM_B = join(MU_KIN, mu('CutBasedIdGlobalHighPt', 'MiniIsoLoose'))     # high-pT ID (contains the impact-parameter cuts) + mini-isolation
    for src_ in ('mu_hybrid', 'mu_hybrid_nocorr', 'mu_tunep', 'mu_hybrid_dress01', 'mu_hybrid_dress03', 'mu_hybrid_dressFsr'):
        add('mu_source_A_%s' % src_[3:], src_, NOM_A, 27, 15, NOM_WINDOW, sf=muonSF('loose', 'MiniIsoLoose'))
    for src_ in ('mu_hybrid', 'mu_hybrid_dress01', 'mu_hybrid_dress03', 'mu_hybrid_dressFsr'):
        add('mu_source_B_%s' % src_[3:], src_, NOM_B, 27, 15, NOM_WINDOW, sf=muonSF('highpt', 'MiniIsoLoose'))
    for k, c in mids.items():
        add('mu_id27_%s' % k, 'mu_hybrid', join(MU_KIN, c), 27, 15, NOM_WINDOW, sf=muonSF(k, None))
    NOM_E = join(EL_KIN, cutBased('medium'))
    for src_ in ('el_smeared', 'el_raw', 'el_smeared_dress01', 'el_smeared_dress03', 'el_smeared_dressFsr'):
        add('el_source_M_%s' % src_[3:], src_, NOM_E, 33, 15, NOM_WINDOW, sf=electronSF('medium'))
    for k, c in eids.items():
        add('el_id33_%s' % k, 'el_smeared', join(EL_KIN, c), 33, 15, NOM_WINDOW, sf=electronSF(k))
    # pair-level choices around the nominal selection of each flavour (pair choice, charge requirement, pair pt, minimum deltaR)
    for flavour, source_, cut, lead_ in (('mu', 'mu_hybrid', NOM_A, 27), ('el', 'el_smeared', NOM_E, 33)):
        sf_ = muonSF('loose', 'MiniIsoLoose') if flavour == 'mu' else electronSF('medium')
        add('%s_pair_scalarSum' % flavour, source_, cut, lead_, 15, NOM_WINDOW, sf=sf_, pairChoice='scalarSum')
        add('%s_pair_samesign' % flavour, source_, cut, lead_, 15, NOM_WINDOW, sf=sf_, oppositeCharge=False)
        add('%s_pair_pairPt100' % flavour, source_, cut, lead_, 15, NOM_WINDOW, sf=sf_, pairPtMin=100.0)
        add('%s_pair_dR0p1' % flavour, source_, cut, lead_, 15, NOM_WINDOW, sf=sf_, dRMin=0.1)

names = [v['name'] for v in variants]
assert len(names) == len(set(names)), 'duplicate variant names'

mc = base['selection']['reco']['muonCorrections']
cfg = dict(
    inputs=base['inputs'],
    particleLevel=base['selection']['gen']['particleLevel'],
    muonCorrections=mc,
    electronCorrections=dict(
        correctionFile='/cvmfs/cms-griddata.cern.ch/cat/metadata/EGM/Run3-22EFGSep23-Summer22EE-NanoAODv12/latest/'
                       'electronSS_EtDependent.json.gz', ptMin=10.0, variation='nominal'),
    sources=[
        dict(name='mu_pf', flavour='muon', momentum='pf', corrections=False, candidateCut=MU_KIN),
        dict(name='mu_hybrid', flavour='muon', momentum='hybrid', corrections=True, candidateCut=MU_KIN),
        dict(name='mu_tunep', flavour='muon', momentum='tuneP', corrections=True, candidateCut=MU_KIN),
        dict(name='mu_hybrid_nocorr', flavour='muon', momentum='hybrid', corrections=False, candidateCut=MU_KIN),
        dict(name='el_raw', flavour='electron', corrections=False, candidateCut=EL_KIN),
        dict(name='el_smeared', flavour='electron', corrections=True, candidateCut=EL_KIN),
    ],
    muonVariables=[
        dict(name='originalPt', expr="userFloat('originalPt')", doc='pt of the input MiniAOD muon'),
        dict(name='tunePPt', expr='tunePMuonBestTrack().pt()', doc='TuneP pt (uncorrected)'),
        dict(name='dxy', expr="dB('PV2D')", doc='transverse impact parameter w.r.t. the first PV (cm)'),
        dict(name='dz', expr="dB('PVDZ')", doc='longitudinal impact parameter w.r.t. the first PV (cm)'),
        dict(name='tkRelIso', expr='isolationR03().sumPt/pt', doc='tracker isolation, dR 0.3'),
        dict(name='pfRelIso04', expr='(pfIsolationR04().sumChargedHadronPt + max(0., pfIsolationR04().sumNeutralHadronEt + pfIsolationR04().sumPhotonEt - 0.5*pfIsolationR04().sumPUPt))/pt',
             doc='PF isolation with deltaBeta, dR 0.4'),
    ] + [dict(name='id' + n, expr="?passed('CutBasedId%s')?1:0" % n, doc='passes CutBasedId%s' % n)
         for n in ('Loose', 'Medium', 'Tight', 'GlobalHighPt', 'TrkHighPt')],
    electronVariables=[
        dict(name='originalPt', expr="userFloat('originalPt')", doc='pt of the input MiniAOD electron'),
        dict(name='scEta', expr='superCluster().eta()', doc='supercluster eta'),
        dict(name='r9', expr='full5x5_r9()', doc='R9 (full 5x5)'),
        dict(name='sieie', expr='full5x5_sigmaIetaIeta()', doc='sigma ieta ieta (full 5x5)'),
        dict(name='hoe', expr='hadronicOverEm()', doc='H/E'),
    ] + [dict(name='cb' + n, expr="?electronID('cutBasedElectronID-RunIIIWinter22-V1-%s')>0.5?1:0" % n.lower(),
              doc='passes the cut-based %s ID' % n.lower()) for n in ('Veto', 'Loose', 'Medium', 'Tight')],
    triggers=['HLT_IsoMu24_v*', 'HLT_Mu50_v*', 'HLT_CascadeMu100_v*', 'HLT_HighPtTkMu100_v*',
              'HLT_Ele30_WPTight_Gsf_v*', 'HLT_Ele32_WPTight_Gsf_v*', 'HLT_Ele35_WPTight_Gsf_v*', 'HLT_Ele115_CaloIdVT_GsfTrkIdT_v*',
              'HLT_Ele135_CaloIdVT_GsfTrkIdT_v*', 'HLT_Ele50_CaloIdVT_GsfTrkIdT_PFJet165_v*', 'HLT_Photon175_v*', 'HLT_Photon200_v*', 'HLT_DoubleEle33_CaloIdL_MW_v*',
              'HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL_v*', 'HLT_Ele23_Ele12_CaloIdL_TrackIdL_IsoVL_DZ_v*'],
    variants=variants,
    output=dict(rho='fixedGridRhoFastjetAll',
                pileupWeights=dict(file='/cvmfs/cms-griddata.cern.ch/cat/metadata/LUM/Run3-22EFGSep23-Summer22EE-NanoAODv12/'
                                        '2024-01-31/puWeights.json.gz', key='Collisions2022_359022_362760_eraEFG_GoldenJson')),
)
if SET == 'nominal':
    cfg['sources'] = [x for x in cfg['sources'] if x['name'] != 'mu_pf']
    for x in cfg['sources']:
        x['storeAll'] = x['name'] in ('mu_hybrid', 'el_smeared')
    dressing = base['selection']['reco']['dressing']
    cfg['dressing'] = dict(
        cone01=dict(dressing['cone'], mode='cone', coneSize=0.1), cone03=dict(dressing['cone'], mode='cone', coneSize=0.3),
        fsr=dict(dressing['fsr'], mode='fsr'))
    for flavour, root, cut in (('muon', 'mu_hybrid', MU_KIN), ('electron', 'el_smeared', EL_KIN)):
        for tag, scheme in (('dress01', 'cone01'), ('dress03', 'cone03'), ('dressFsr', 'fsr')):
            cfg['sources'].append(dict(name='%s_%s' % (root, tag), flavour=flavour, base=root, dressing=scheme, candidateCut=cut))
    cfg['muonVariables'] += [dict(name='iso' + n, expr="?passed('%sIso%s')?1:0" % (k, w), doc='passes %sIso%s' % (k, w))
                             for n, (k, w) in {'MiniLoose': ('Mini', 'Loose'), 'MiniMedium': ('Mini', 'Medium'), 'PFLoose': ('PF', 'Loose'),
                                               'PFTight': ('PF', 'Tight'), 'TkLoose': ('Tk', 'Loose'), 'TkTight': ('Tk', 'Tight')}.items()]
    cfg['electronVariables'] += [
        dict(name='dxy', expr="dB('PV2D')", doc='transverse impact parameter w.r.t. the first PV (cm)'),
        dict(name='dz', expr="dB('PVDZ')", doc='longitudinal impact parameter w.r.t. the first PV (cm)'),
        dict(name='isoPF03', expr='(pfIsolationVariables().sumChargedHadronPt + max(0., pfIsolationVariables().sumNeutralHadronEt + '
                                  'pfIsolationVariables().sumPhotonEt - 0.5*pfIsolationVariables().sumPUPt))/pt',
             doc='PF isolation with deltaBeta, dR 0.3')] + [
        dict(name='mva%s%s' % (k, wp), expr="userInt('mva%s_WP%s')" % (k, wp), doc='MVA ID decision, recomputed in-job')
        for k in ('Iso', 'NoIso') for wp in ('80', '90')]
with open(dst, 'w') as f:
    f.write('# GENERATED by make_step2_config.py from %s; do not edit.\n' % os.path.relpath(src, os.path.dirname(dst)))
    yaml.safe_dump(cfg, f, sort_keys=False, width=140)
lowpt = dict(cfg, lheVptMax=200.0)
with open(dst.replace('.yaml', '_lowpt.yaml'), 'w') as f:
    f.write('# GENERATED by make_step2_config.py: ZX_careful_step2.yaml plus the LHE Vpt < 200 filter (inclusive Drell-Yan); do not edit.\n')
    yaml.safe_dump(lowpt, f, sort_keys=False, width=140)
print('SF keys not in the muon file (no SF applied): %s' % sorted(set(missingSF)))
print('%d variants (%d muon, %d electron)' % (len(variants), sum(n.startswith('mu_') for n in names),
                                                sum(n.startswith('el_') for n in names)))
