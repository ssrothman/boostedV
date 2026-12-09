// Generator-level ntuple for the Vpol study: showers and hadronises an LHE file with Pythia 8 (CMS CP5 settings),
// clusters anti-kT R = 0.8 jets of all visible final-state particles with FastJet, and writes per event the truth
// bosons (with their first decay products), hard leptons, photons and tops, and the leading jets with constituents and
// their exclusive-kT 2- and 3-subjet labels; also every visible final-state particle (Part_*, Part_lep: the prompt
// lepton and its photons), the weakly decaying B hadrons (BHad_*) and anti-kT R = 0.4 jets without the prompt lepton
// (AK4_*; vpolntuple.h).
// Environment: LCG_109 view (build.sh).
// Usage: vpolgen <in.lhe[.gz]> <out.root> [nEvents] [seed] [nHadV] [nLepV] [settings]: with nHadV/nLepV >= 0, events
// whose hard process does not have exactly that many W/Z decaying to quarks / to leptons are vetoed before the shower;
// `settings` is a Pythia settings file read after the defaults (model variations).
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

#include "Pythia8/Pythia.h"
#include "vpolntuple.h"
#include "TFile.h"
#include "TTree.h"

using namespace Pythia8;

namespace {

bool isQuark(int id) { return std::abs(id) >= 1 && std::abs(id) <= 5; }

vpol::P4 p4(const Particle &p) { return {p.px(), p.py(), p.pz(), p.e()}; }

// First-copy two-body decay products of the bottom copy of event[i], fermion first; false if not two-body.
bool decayPair(const Event &ev, int iBot, int &iF, int &iFbar) {
  std::vector<int> d = ev[iBot].daughterList();
  if (d.size() != 2) return false;
  iF = ev[d[0]].id() > 0 ? d[0] : d[1];
  iFbar = ev[d[0]].id() > 0 ? d[1] : d[0];
  return ev[iF].id() > 0 && ev[iFbar].id() < 0;
}

void fillTruth(const Event &ev, vpol::Truth &t) {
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
    if (pair)
      t.add(p.id(), kind, p4(ev[iBot]), ev[iF].id(), p4(ev[iF]), ev[iFbar].id(), p4(ev[iFbar]));
    else
      t.add(p.id(), kind, p4(ev[iBot]), 0, {}, 0, {});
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
  if (argc > 7) pythia.readFile(argv[7]);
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
  vpol::Truth t;
  vpol::Jets j;
  vpol::Event v;
  vpol::Jets4 j4;
  tree.Branch("weight", &weight);
  tree.Branch("PSWeight", &psWeight);
  vpol::book(tree, t, j);
  vpol::bookEvent(tree, v, j4);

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

    std::vector<vpol::Part> parts;
    for (int i = 0; i < ev.size(); ++i) {
      const Particle &p = ev[i];
      if (!p.isFinal() || !p.isVisible()) continue;  // neutrinos are invisible
      parts.push_back({p4(p), p.chargeType(), p.id()});
    }
    vpol::fillJets(parts, j);
    j4.clear();
    v.clear();
    vpol::fillEvent(parts, vpol::fillAK4(parts, t, j4), v);
    for (int i = 0; i < ev.size(); ++i) {
      if (!ev[i].isHadron() || !vpol::isBHadron(ev[i].id())) continue;
      bool last = true;
      for (int d : ev[i].daughterList()) last = last && !(ev[d].isHadron() && vpol::isBHadron(ev[d].id()));
      if (last) v.addB(p4(ev[i]));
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
