"""MiniAOD -> small NANO for the ZX_careful lepton study (step 2): many dilepton selection variants evaluated per event,
the selected leptons and pairs, the generator Z -> ll, event weights and the bits of the studied HLT paths.

cmsRun leptonStudy_cfg.py config=ZX_careful_step2.yaml globalTag=<GT> inputFiles=file:in.root outputFile=nano.root \\
    isMC=1 maxEvents=-1

The configuration (written by make_step2_config.py) has the sections inputs, particleLevel, muonCorrections,
electronCorrections, sources, muonVariables, electronVariables, variants, triggers and output. The argument lheVptMax (MC: only
events with LHE V pT below it are written; genEventSumw still counts every event) makes an inclusive sample exclusive. Events with a variant pair, or with a
generator Z -> e e / mu mu, are written. Results: AN Appendix A.
"""
import inspect
import os
import sys

import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from SRothman.EventSelection.eventSelection_cff import addGenCommon, processModifiers
from SRothman.EventSelection.muonHighPtRun3_cff import highPtPSet

HERE = os.path.dirname(os.path.abspath(inspect.currentframe().f_code.co_filename))

sys.path.insert(0, HERE)
import leptonStudyConfig  # noqa: E402

opts = VarParsing('analysis')
opts.register('config', 'ZX_careful_step2.yaml', VarParsing.multiplicity.singleton, VarParsing.varType.string,
              'lepton-study configuration YAML')
opts.register('isMC', 1, VarParsing.multiplicity.singleton, VarParsing.varType.int, 'MC (1) or data (0)')
opts.register('histFile', 'hists.root', VarParsing.multiplicity.singleton, VarParsing.varType.string,
              'TFileService output (empty: only the production tooling needs the file)')
opts.register('globalTag', '', VarParsing.multiplicity.singleton, VarParsing.varType.string,
              'conditions GlobalTag (required)')
opts.register('lheVptMax', 0.0, VarParsing.multiplicity.singleton, VarParsing.varType.float,
              'write only events with LHE V pT below this (GeV; 0: no filter), to make an inclusive sample exclusive')
opts.parseArguments()
isMC = bool(opts.isMC)
if not isMC:
    raise ValueError('leptonStudy_cfg.py is for MC only (no electron data scale, no generator truth in data)')
if not opts.globalTag:
    raise ValueError('globalTag is required')
cfgPath = opts.config if os.path.exists(opts.config) else os.path.join(HERE, opts.config)
cfg = leptonStudyConfig.load(cfgPath)
inputs = cfg['inputs']

process = cms.Process('LEPSTUDY', *processModifiers(inputs['eras']))
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 1000
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles))
process.maxEvents.input = opts.maxEvents
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag  # noqa: E402
process.GlobalTag = GlobalTag(process.GlobalTag, opts.globalTag, '')
process.TFileService = cms.Service('TFileService', fileName=cms.string(opts.histFile))
task = cms.Task()


def add(label, module):
    setattr(process, label, module)
    task.add(module)
    return label


# ---- electron IDs recomputed with the release's Run-3 MVA configurations ----
# The noIso MVA decisions stored in Run-3 MiniAOD (v3, v4) include isolation in the barrel (EGM POG, Run3_EleMvaID); the VID
# modules of this release (>= 13_3_0) are the fixed ones. The decisions are embedded as userInt mvaIso_WP80 ... mvaNoIso_WP90.
from PhysicsTools.SelectorUtils.tools.vid_id_tools import (DataFormat, setupAllVIDIdsInModule,  # noqa: E402
                                                          setupVIDElectronSelection, switchOnVIDElectronIdProducer)
switchOnVIDElectronIdProducer(process, DataFormat.MiniAOD)
process.egmGsfElectronIDs.physicsObjectSrc = cms.InputTag(inputs['electrons'])
process.electronMVAValueMapProducer.src = cms.InputTag(inputs['electrons'])
for module in ('RecoEgamma.ElectronIdentification.Identification.mvaElectronID_RunIIIWinter22_iso_V1_cff',
               'RecoEgamma.ElectronIdentification.Identification.mvaElectronID_RunIIIWinter22_noIso_V1_cff'):
    setupAllVIDIdsInModule(process, module, setupVIDElectronSelection)
process.electronsWithIDs = cms.EDProducer(
    'PATElectronUserDataEmbedder', src=cms.InputTag(inputs['electrons']),
    userFloats=cms.PSet(),
    userInts=cms.PSet(),
    userIntFromBools=cms.PSet(**{
        'mva%s_WP%s' % (kind, wp): cms.InputTag('egmGsfElectronIDs:mvaEleID-RunIIIWinter22-%s-V1-wp%s' % (name, wp))
        for kind, name in (('Iso', 'iso'), ('NoIso', 'noIso')) for wp in ('80', '90')}),
    userCands=cms.PSet())
process.electronIDPath = cms.Path(process.egmGsfElectronIDSequence * process.electronsWithIDs)

# ---- lepton sources ----
mc, ec = cfg['muonCorrections'], cfg['electronCorrections']
hp = mc['highPt']
sources = []
dressing = cfg.get('dressing', {})
if any(s.get('dressing') and dressing[s['dressing']]['mode'] == 'fsr' for s in cfg['sources']):
    f = next(d for d in dressing.values() if d['mode'] == 'fsr')
    add('leptonFSRphotons', cms.EDProducer('LeptonFSRProducer', packedPFCandidates=cms.InputTag(inputs['pfCandidates']),
                                           slimmedElectrons=cms.InputTag(inputs['electrons']), muons=cms.InputTag(inputs['muons']),
                                           electrons=cms.InputTag(inputs['electrons']), muonPtMin=cms.double(f['muonPtMin']),
                                           muonEtaMax=cms.double(f['muonEtaMax']), elePtMin=cms.double(f['elePtMin']),
                                           eleEtaMax=cms.double(f['eleEtaMax']), photonPtMin=cms.double(f['photonPtMin']),
                                           deltaROverEt2Max=cms.double(f['deltaROverEt2Max']), isolation=cms.double(f['isolation'])))
for s in cfg['sources']:
    label = 'src' + s.get('base', s['name']).replace('_', '')
    dressedLabel = ''
    if s.get('base'):
        # the same lepton collection as the base source with photons added (DressedLeptonProducer keeps the order)
        d = dressing[s['dressing']]
        muon = s['flavour'] == 'muon'
        if d['mode'] == 'cone':
            dressed = cms.EDProducer('DressedLeptonProducer', src=cms.InputTag(label), mode=cms.string('cone'),
                                     pfCandidates=cms.InputTag(inputs['pfCandidates']),
                                     footprintElectrons=cms.InputTag(inputs['electrons']), coneSize=cms.double(d['coneSize']),
                                     photonPtMin=cms.double(d['photonPtMin']), applyPuppiWeights=cms.bool(d['applyPuppiWeights']))
        else:
            dressed = cms.EDProducer('DressedLeptonProducer', src=cms.InputTag(label), mode=cms.string('fsr'),
                                     fsrPhotons=cms.InputTag('leptonFSRphotons'),
                                     fsrIndex=cms.InputTag('leptonFSRphotons', 'muFsrIndex' if muon else 'eleFsrIndex'),
                                     originals=cms.InputTag(inputs['muons'] if muon else inputs['electrons']),
                                     matchByIndex=cms.bool(True))
        dressedLabel = add('dress' + s['name'].replace('_', ''), dressed)
    elif s['flavour'] == 'muon':
        add(label, cms.EDProducer('MuonCorrectionProducer', src=cms.InputTag(inputs['muons']), isData=cms.bool(False),
                                  momentum=cms.string(s['momentum']), regimeThreshold=cms.double(mc['regimeThreshold']),
                                  applyCorrections=cms.bool(s['corrections']), correctionFile=cms.string(mc['correctionFile']),
                                  lowPtThreshold=cms.double(mc['lowPtThreshold']),
                                  highPtThreshold=cms.double(mc['highPtThreshold']),
                                  resolutionVariationK=cms.string(mc['resolutionVariationK']),
                                  variation=cms.string(mc['variation']),
                                  highPt=highPtPSet(hp['era'], hp['ptMin'], hp['kappaTarget'])))
    else:
        # ptMin above any pt: the electrons are copied unchanged (with userFloat originalPt)
        add(label, cms.EDProducer('ElectronCorrectionProducer', src=cms.InputTag('electronsWithIDs'),
                                  isData=cms.bool(False), correctionFile=cms.string(ec['correctionFile']),
                                  ptMin=cms.double(ec['ptMin'] if s['corrections'] else 1.0e9),
                                  variation=cms.string(ec['variation'])))
    sources.append(cms.PSet(name=cms.string(s['name']), flavour=cms.string(s['flavour']), src=cms.InputTag(label),
                            candidateCut=cms.string(s['candidateCut']), storeAll=cms.bool(s.get('storeAll', False)),
                            dressedSrc=cms.InputTag(dressedLabel)))


def variables(vs):
    return cms.VPSet(*[cms.PSet(name=cms.string(v['name']), expr=cms.string(v['expr']), doc=cms.string(v.get('doc', '')),
                                precision=cms.int32(v.get('precision', -1))) for v in vs])


def sfTerms(terms):
    return cms.VPSet(*[cms.PSet(
        name=cms.string(t['name']), file=cms.string(t['file']), key=cms.string(t['key']),
        convention=cms.string(t['convention']), year=cms.string(t.get('year', '')),
        workingPoints=cms.VPSet(*[cms.PSet(ptMin=cms.double(w['ptMin']), ptMax=cms.double(w['ptMax']), name=cms.string(w['name']))
                                  for w in t.get('workingPoints', [])])) for t in terms])


variants = cms.VPSet(*[cms.PSet(
    name=cms.string(v['name']), source=cms.string(v['source']), objectCut=cms.string(v['objectCut']),
    leadPtMin=cms.double(v['leadPtMin']), subleadPtMin=cms.double(v['subleadPtMin']), massMin=cms.double(v['massMin']),
    massMax=cms.double(v['massMax']), oppositeCharge=cms.bool(v.get('oppositeCharge', True)),
    pairPtMin=cms.double(v.get('pairPtMin', 0.0)), dRMin=cms.double(v.get('dRMin', 0.0)),
    pairChoice=cms.string(v.get('pairChoice', 'closestToZ')), sfTerms=sfTerms(v.get('sfTerms', []))) for v in cfg['variants']])

add('LepStudy', cms.EDProducer('LeptonStudyProducer', name=cms.string('LepStudy'),
                               packedGenParticles=cms.InputTag(inputs['packedGenParticles']),
                               pfCandidates=cms.InputTag(inputs['pfCandidates']),
                               genMatchDeltaR=cms.double(0.1), sources=cms.VPSet(*sources),
                               muonVariables=variables(cfg['muonVariables']),
                               electronVariables=variables(cfg['electronVariables']), variants=variants))

add('HLTBits', cms.EDProducer('TriggerBitsTableProducer', src=cms.InputTag('TriggerResults', '', inputs['hltProcess']),
                              paths=cms.vstring(*cfg['triggers']), name=cms.string('HLTBits'), allowMissing=cms.bool(False)))

# ---- generator truth ----
addGenCommon(process, dict(particleLevel=cfg['particleLevel'], objects={}), inputs, task)
add('GenZ', cms.EDProducer('GenZllProducer', prunedGenParticles=cms.InputTag(inputs['prunedGenParticles']),
                           dressedLeptons=cms.InputTag('genParticleLevel', 'leptons'), name=cms.string('GenZ'),
                           dressMatchDeltaR=cms.double(0.3)))

# ---- event tables ----
from PhysicsTools.NanoAOD.genWeightsTable_cfi import genWeightsTable  # noqa: E402
from PhysicsTools.NanoAOD.globals_cff import genTable, puTable, rhoTable  # noqa: E402
from PhysicsTools.NanoAOD.vertices_cff import vertexTable  # noqa: E402
process.genWeightsTable = genWeightsTable.clone()
process.genWeightsPath = cms.Path(process.genWeightsTable)   # its own path: the sums of weights count every event
add('genTable', genTable.clone())
add('puTable', puTable.clone())
add('vertexTable', vertexTable.clone(pvSrc=cms.InputTag(inputs['vertices']), pfcSrc=cms.InputTag(inputs['pfCandidates']),
                                     svSrc=cms.InputTag(inputs['secondaryVertices'])))
rho = cfg['output']['rho']
process.rhoTable = rhoTable.clone()
for r in process.rhoTable.variables.parameterNames_():
    if r != rho:
        delattr(process.rhoTable.variables, r)
task.add(process.rhoTable)
add('lheInfoTable', cms.EDProducer('LHETablesProducer', lheInfo=cms.VInputTag(*inputs['lheInfo']), precision=cms.int32(14),
                                   storeLHEParticles=cms.bool(False)))
pu = cfg['output']['pileupWeights']
add('pileupWeightTable', cms.EDProducer('PileupWeightTableProducer', src=cms.InputTag(inputs['pileupInfo']),
                                        file=cms.string(pu['file']), key=cms.string(pu['key']), name=cms.string('Pileup'),
                                        extension=cms.bool(True)))

# ---- event selection and output ----
process.anyFilter = cms.EDFilter('EventFlagFilter', srcs=cms.VInputTag('LepStudy', 'GenZ'), mode=cms.string('or'))
if opts.lheVptMax < 0:
    raise ValueError('lheVptMax must be > 0, or 0 for no filter')
if opts.lheVptMax > 0:
    process.lheVptFilter = cms.EDFilter('LHEVptFilter', lheInfo=cms.VInputTag(*inputs['lheInfo']),
                                        vptMax=cms.double(opts.lheVptMax))
    process.selectedPath = cms.Path(process.lheVptFilter + process.anyFilter, task)
else:
    process.selectedPath = cms.Path(process.anyFilter, task)
keep = ['drop *', 'keep nanoaodFlatTable_*_*_*', 'keep nanoaodMergeableCounterTable_*Table_*_*',
        'keep nanoaodUniqueString_nanoMetadata_*_*',
        'drop nanoaodFlatTable_genWeightsTable_*_*', 'drop nanoaodFlatTable_svCandidateTable_*_*']
process.out = cms.OutputModule('NanoAODOutputModule', fileName=cms.untracked.string(opts.outputFile),
                               SelectEvents=cms.untracked.PSet(SelectEvents=cms.vstring('selectedPath')),
                               outputCommands=cms.untracked.vstring(*keep))
process.outPath = cms.EndPath(process.out, task)
