// Generator-level ntuple for the Vpol study: showers and hadronises an LHE file with Pythia 8 (CMS CP5 settings),
// clusters anti-kT R = 0.8 jets of all visible final-state particles with FastJet, and writes per event the truth
// bosons (with their first decay products), hard leptons, photons and tops, and the leading jets with constituents.
// Environment: LCG_109 view (build.sh).
// Usage: vpolgen <in.lhe[.gz]> <out.root> [nEvents] [seed] [nHadV] [nLepV]: with nHadV/nLepV >= 0, events whose hard
// process does not have exactly that many W/Z decaying to quarks / to leptons are vetoed before the shower.
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <set>
#include <string>
#include <vector>

#include "Pythia8/Pythia.h"
#include "fastjet/ClusterSequence.hh"
#include "fastjet/contrib/SoftDrop.hh"
#include "TFile.h"
#include "TTree.h"

using namespace Pythia8;

namespace {

// Truth objects: bosons (W, Z, gamma from the hard process, top) and their decay products.
struct Truth {
  std::vector<int> id, kind;  // kind: 0 hadronic V, 1 leptonic V, 2 hard photon, 3 top, 4 other hard parton
  std::vector<float> pt, eta, phi, m;
  std::vector<int> d1Id, d2Id;  // V: d1 = fermion (pdgId > 0), d2 = antifermion; top: d1 = b, d2 = W; else 0
  std::vector<float> d1Pt, d1Eta, d1Phi, d1M, d2Pt, d2Eta, d2Phi, d2M;
  void clear() {
    for (auto *v : {&id, &kind, &d1Id, &d2Id}) v->clear();
    for (auto *v : {&pt, &eta, &phi, &m, &d1Pt, &d1Eta, &d1Phi, &d1M, &d2Pt, &d2Eta, &d2Phi, &d2M}) v->clear();
  }
};

struct Jets {
  std::vector<float> pt, eta, phi, m;
  std::vector<int> nConst;
  std::vector<float> sdPt, sdEta, sdPhi, sdM, wtaEta, wtaPhi;  // soft drop (beta 0, z_cut 0.1); C/A WTA axis
  // constituents, flattened in jet order
  std::vector<float> cPt, cEta, cPhi, cE;
  std::vector<int> cCharge3, cId, cInSD;
  void clear() {
    for (auto *v : {&pt, &eta, &phi, &m, &cPt, &cEta, &cPhi, &cE, &sdPt, &sdEta, &sdPhi, &sdM, &wtaEta, &wtaPhi})
      v->clear();
    for (auto *v : {&nConst, &cCharge3, &cId, &cInSD}) v->clear();
  }
};

bool isQuark(int id) { return std::abs(id) >= 1 && std::abs(id) <= 5; }

void addP4(std::vector<float> &pt, std::vector<float> &eta, std::vector<float> &phi, std::vector<float> &m,
           const Particle &p) {
  pt.push_back(p.pT());
  eta.push_back(p.pT() > 0 ? p.eta() : (p.pz() > 0 ? 1e4 : -1e4));
  phi.push_back(p.phi());
  m.push_back(p.m());
}

// First-copy two-body decay products of the bottom copy of event[i], fermion first; false if not two-body.
bool decayPair(const Event &ev, int iBot, int &iF, int &iFbar) {
  std::vector<int> d = ev[iBot].daughterList();
  if (d.size() != 2) return false;
  iF = ev[d[0]].id() > 0 ? d[0] : d[1];
  iFbar = ev[d[0]].id() > 0 ? d[1] : d[0];
  return ev[iF].id() > 0 && ev[iFbar].id() < 0;
}

void fillTruth(const Event &ev, Truth &t) {
  for (int i = 0; i < ev.size(); ++i) {
    const Particle &p = ev[i];
    int a = p.idAbs();
    bool boson = (a == 23 || a == 24) && p.iTopCopyId() == i;  // one entry per boson: its top copy
    bool photon = a == 22 && p.statusAbs() == 23 && p.iTopCopyId() == i;  // outgoing hard-process photon
    bool top = a == 6 && p.iTopCopyId() == i;
    bool parton = (isQuark(p.id()) || a == 21) && p.statusAbs() == 23 && ev[p.mother1()].idAbs() != 23 &&
                  ev[p.mother1()].idAbs() != 24 && ev[p.mother1()].idAbs() != 6;
    if (!(boson || photon || top || parton)) continue;
    int iBot = p.iBotCopyId();
    const Particle &b = ev[iBot];
    int iF = -1, iFbar = -1;
    bool pair = boson ? decayPair(ev, iBot, iF, iFbar) : false;
    if (top) {  // d1 = the b quark, d2 = the W (both top copies)
      for (int d : ev[iBot].daughterList()) {
        if (ev[d].idAbs() == 5) iF = d;
        if (ev[d].idAbs() == 24) iFbar = d;
      }
      pair = iF >= 0 && iFbar >= 0;
    }
    int kind = 4;
    if (boson) kind = (pair && isQuark(ev[iF].id())) ? 0 : 1;
    if (photon) kind = 2;
    if (top) kind = 3;
    t.id.push_back(p.id());
    t.kind.push_back(kind);
    addP4(t.pt, t.eta, t.phi, t.m, b);
    if (pair) {
      t.d1Id.push_back(ev[iF].id());
      t.d2Id.push_back(ev[iFbar].id());
      addP4(t.d1Pt, t.d1Eta, t.d1Phi, t.d1M, ev[iF]);
      addP4(t.d2Pt, t.d2Eta, t.d2Phi, t.d2M, ev[iFbar]);
    } else {
      t.d1Id.push_back(0);
      t.d2Id.push_back(0);
      for (auto *v : {&t.d1Pt, &t.d1Eta, &t.d1Phi, &t.d1M, &t.d2Pt, &t.d2Eta, &t.d2Phi, &t.d2M}) v->push_back(0.f);
    }
  }
}

// Vetoes hard processes without exactly nHad hadronic and nLep leptonic W/Z decays (negative: no requirement).
class DecayFilter : public UserHooks {
 public:
  DecayFilter(int nHad, int nLep) : nHad_(nHad), nLep_(nLep) {}
  bool canVetoProcessLevel() override { return nHad_ >= 0 || nLep_ >= 0; }
  bool doVetoProcessLevel(Event &process) override {
    int had = 0, lep = 0;
    for (int i = 0; i < process.size(); ++i) {
      int a = process[i].idAbs();
      if (a != 23 && a != 24) continue;
      std::vector<int> d = process[i].daughterList();
      if (d.size() != 2) continue;
      if (isQuark(process[d[0]].id())) ++had;
      else if (process[d[0]].idAbs() >= 11 && process[d[0]].idAbs() <= 16) ++lep;
    }
    return (nHad_ >= 0 && had != nHad_) || (nLep_ >= 0 && lep != nLep_);
  }

 private:
  int nHad_, nLep_;
};

}  // namespace

int main(int argc, char **argv) {
  if (argc < 3) {
    std::cerr << "usage: vpolgen <in.lhe[.gz]> <out.root> [nEvents] [seed]\n";
    return 1;
  }
  const std::string in = argv[1], out = argv[2];
  const long nMax = argc > 3 ? std::atol(argv[3]) : -1;
  const int seed = argc > 4 ? std::atoi(argv[4]) : 1;
  const int nHadV = argc > 5 ? std::atoi(argv[5]) : -1, nLepV = argc > 6 ? std::atoi(argv[6]) : -1;
  const double jetPtMin = 150., jetAbsEtaMax = 3.0, R = 0.8;
  const size_t maxJets = 4;

  Pythia pythia;
  for (const char *s : {
           // CMS CP5 tune (Configuration/Generator/python/MCTunesRun3ECM13p6TeV/PythiaCP5Settings_cfi.py)
           "Tune:pp 14", "Tune:ee 7", "MultipartonInteractions:ecmPow=0.03344", "MultipartonInteractions:bProfile=2",
           "MultipartonInteractions:pT0Ref=1.41", "MultipartonInteractions:coreRadius=0.7634",
           "MultipartonInteractions:coreFraction=0.63", "ColourReconnection:range=5.176", "SigmaTotal:zeroAXB=off",
           "SpaceShower:alphaSorder=2", "SpaceShower:alphaSvalue=0.118", "SigmaProcess:alphaSvalue=0.118",
           "SigmaProcess:alphaSorder=2", "MultipartonInteractions:alphaSvalue=0.118",
           "MultipartonInteractions:alphaSorder=2", "TimeShower:alphaSorder=2", "TimeShower:alphaSvalue=0.118",
           "SigmaTotal:mode = 0", "SigmaTotal:sigmaEl = 22.08", "SigmaTotal:sigmaTot = 101.037",
           "PDF:pSet=LHAPDF6:NNPDF31_nnlo_as_0118",
           // CMS common settings
           "Tune:preferLHAPDF = 2", "Main:timesAllowErrors = 10000", "Check:epTolErr = 0.01",
           "Beams:setProductionScalesFromLHEF = off", "SLHA:minMassSM = 1000.", "ParticleDecays:limitTau0 = on",
           "ParticleDecays:tau0Max = 10",
           "Next:numberCount = 0", "Next:numberShowEvent = 0"}) {
    pythia.readString(s);
  }
  // ISR and FSR renormalisation-scale variations (factor 2 and sqrt 2), as event weights.
  pythia.readString("UncertaintyBands:doVariations = on");
  pythia.readString("UncertaintyBands:List = {isrDefHi isr:muRfac=0.5, fsrDefHi fsr:muRfac=0.5, "
                    "isrDefLo isr:muRfac=2.0, fsrDefLo fsr:muRfac=2.0, isrRedHi isr:muRfac=0.707, "
                    "fsrRedHi fsr:muRfac=0.707, isrRedLo isr:muRfac=1.414, fsrRedLo fsr:muRfac=1.414}");
  pythia.readString("Beams:frameType = 4");
  pythia.readString("Beams:LHEF = " + in);
  pythia.readString("Random:setSeed = on");
  pythia.readString("Random:seed = " + std::to_string(seed));
  auto filter = std::make_shared<DecayFilter>(nHadV, nLepV);
  pythia.setUserHooksPtr(filter);
  if (!pythia.init()) {
    std::cerr << "Pythia init failed\n";
    return 2;
  }

  TFile f(out.c_str(), "RECREATE");
  TTree tree("Events", "Vpol generator-level ntuple");
  float weight = 0;
  std::vector<float> psWeight;  // shower-variation weight / nominal, in the order of Meta's psWeightNames
  Truth t;
  Jets j;
  tree.Branch("weight", &weight);
  tree.Branch("PSWeight", &psWeight);
  tree.Branch("Truth_id", &t.id);
  tree.Branch("Truth_kind", &t.kind);
  tree.Branch("Truth_pt", &t.pt);
  tree.Branch("Truth_eta", &t.eta);
  tree.Branch("Truth_phi", &t.phi);
  tree.Branch("Truth_mass", &t.m);
  tree.Branch("Truth_d1Id", &t.d1Id);
  tree.Branch("Truth_d2Id", &t.d2Id);
  tree.Branch("Truth_d1Pt", &t.d1Pt);
  tree.Branch("Truth_d1Eta", &t.d1Eta);
  tree.Branch("Truth_d1Phi", &t.d1Phi);
  tree.Branch("Truth_d1Mass", &t.d1M);
  tree.Branch("Truth_d2Pt", &t.d2Pt);
  tree.Branch("Truth_d2Eta", &t.d2Eta);
  tree.Branch("Truth_d2Phi", &t.d2Phi);
  tree.Branch("Truth_d2Mass", &t.d2M);
  tree.Branch("Jet_pt", &j.pt);
  tree.Branch("Jet_eta", &j.eta);
  tree.Branch("Jet_phi", &j.phi);
  tree.Branch("Jet_mass", &j.m);
  tree.Branch("Jet_nConst", &j.nConst);
  tree.Branch("Jet_sdPt", &j.sdPt);
  tree.Branch("Jet_sdEta", &j.sdEta);
  tree.Branch("Jet_sdPhi", &j.sdPhi);
  tree.Branch("Jet_sdMass", &j.sdM);
  tree.Branch("Jet_wtaEta", &j.wtaEta);
  tree.Branch("Jet_wtaPhi", &j.wtaPhi);
  tree.Branch("Const_pt", &j.cPt);
  tree.Branch("Const_eta", &j.cEta);
  tree.Branch("Const_phi", &j.cPhi);
  tree.Branch("Const_e", &j.cE);
  tree.Branch("Const_charge3", &j.cCharge3);
  tree.Branch("Const_pdgId", &j.cId);
  tree.Branch("Const_inSD", &j.cInSD);

  fastjet::JetDefinition jetDef(fastjet::antikt_algorithm, R);
  fastjet::JetDefinition wtaDef(fastjet::cambridge_algorithm, fastjet::JetDefinition::max_allowable_R,
                                fastjet::WTA_pt_scheme);
  fastjet::contrib::SoftDrop softDrop(0.0, 0.1, R);
  long nDone = 0, nFail = 0;
  while (nMax < 0 || nDone < nMax) {
    if (!pythia.next()) {
      if (pythia.info.atEndOfFile()) break;
      if (++nFail > 1000) break;
      continue;
    }
    const Event &ev = pythia.event;
    t.clear();
    j.clear();
    weight = pythia.info.weight();
    psWeight.clear();
    for (int k = 1; k < pythia.info.numberOfWeights(); ++k)
      psWeight.push_back(pythia.info.weightValueByIndex(k) / pythia.info.weightValueByIndex(0));
    fillTruth(ev, t);

    std::vector<fastjet::PseudoJet> inputs;
    for (int i = 0; i < ev.size(); ++i) {
      const Particle &p = ev[i];
      if (!p.isFinal() || !p.isVisible()) continue;  // neutrinos are invisible
      fastjet::PseudoJet pj(p.px(), p.py(), p.pz(), p.e());
      pj.set_user_index(i);
      inputs.push_back(pj);
    }
    fastjet::ClusterSequence cs(inputs, jetDef);
    std::vector<fastjet::PseudoJet> jets = fastjet::sorted_by_pt(cs.inclusive_jets(jetPtMin));
    for (const auto &jet : jets) {
      if (std::abs(jet.eta()) > jetAbsEtaMax) continue;
      if (j.pt.size() >= maxJets) break;
      j.pt.push_back(jet.pt());
      j.eta.push_back(jet.eta());
      j.phi.push_back(jet.phi_std());
      j.m.push_back(jet.m());
      std::vector<fastjet::PseudoJet> cons = fastjet::sorted_by_pt(jet.constituents());
      j.nConst.push_back(cons.size());
      fastjet::PseudoJet sd = softDrop(jet);
      j.sdPt.push_back(sd.pt());
      j.sdEta.push_back(sd.eta());
      j.sdPhi.push_back(sd.phi_std());
      j.sdM.push_back(sd.m());
      std::set<int> inSD;
      for (const auto &c : sd.constituents()) inSD.insert(c.user_index());
      fastjet::ClusterSequence wtaCs(cons, wtaDef);
      fastjet::PseudoJet wta = wtaCs.exclusive_jets(1)[0];
      j.wtaEta.push_back(wta.eta());
      j.wtaPhi.push_back(wta.phi_std());
      for (const auto &c : cons) {
        const Particle &p = ev[c.user_index()];
        j.cPt.push_back(p.pT());
        j.cEta.push_back(p.eta());
        j.cPhi.push_back(p.phi());
        j.cE.push_back(p.e());
        j.cCharge3.push_back(p.chargeType());
        j.cId.push_back(p.id());
        j.cInSD.push_back(inSD.count(c.user_index()));
      }
    }
    tree.Fill();
    ++nDone;
  }
  pythia.stat();
  f.cd();
  tree.Write();
  TTree meta("Meta", "run information");
  double sigma = pythia.info.sigmaGen(), sigmaErr = pythia.info.sigmaErr(), sumW = pythia.info.weightSum();
  long n = nDone;
  meta.Branch("sigmaGen_mb", &sigma);
  meta.Branch("sigmaErr_mb", &sigmaErr);
  meta.Branch("weightSum", &sumW);
  meta.Branch("nEvents", &n);
  std::vector<std::string> psNames;
  for (int k = 1; k < pythia.info.numberOfWeights(); ++k) psNames.push_back(pythia.info.weightNameByIndex(k));
  meta.Branch("psWeightNames", &psNames);
  meta.Fill();
  meta.Write();
  f.Close();
  std::cout << "vpolgen: wrote " << nDone << " events to " << out << " (" << nFail << " failures)\n";
  return 0;
}
