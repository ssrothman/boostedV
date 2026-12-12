// Showers and hadronises an LHE file with Pythia 8 (CMS CP5 and common settings, then the settings files in order) and
// writes the particle-level file of the shower production (vpolshower.h): packed final-state particles with labels,
// the hard process and the LHE event id read from the LHE file, the truth after the shower, B hadrons, weights and,
// with --partons, the partons entering hadronisation. The jets and records are made from it by vpolrecluster.
// Environment: LCG_109 view (build.sh).
// Usage: vpolgen --lhe <in.lhe[.gz]> --out <out.root> [--chunk N] [--seed N] [--settings <file>]... [--nevents N]
//        [--nhad N --nlep N] [--partons] [--raw] [--max-event-seconds T] [--seed-replica R]
// --nhad/--nlep: events whose hard process does not have exactly that many W/Z decaying to quarks / leptons are vetoed
// before the shower; --raw adds the Raw tree (double-precision final state, for the format validation);
// --max-event-seconds: an event taking longer ends the file cleanly (Meta timeout = 1, timeoutLhePos = the LHE event)
// and the program exits with code 3 (submit_shower.py restarts after that event);
// --seed-replica R (0..89): the random engine (the one Pythia, its showers, Vincia, MPI, hadronisation and decays
// share) is reseeded after the process level of every event with vpolshower.h eventSeed(chunk, index, R) of its LHE id,
// so that an event's shower does not depend on the events before it (Meta seedPerEvent = 1, seedReplica = R). It still
// depends on --seed, which seeds the initialisation (MPI is initialised by Monte Carlo integration): a pair to be
// showered identically needs the same --seed as well.
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <map>
#include <string>
#include <vector>

#include "Pythia8/Pythia.h"
#include "vpolntuple.h"
#include "vpolshower.h"

#ifndef VPOL_CODE_VERSION
#define VPOL_CODE_VERSION "unknown"
#endif

using namespace Pythia8;
namespace sh = vpol::shower;

namespace {

// CMS CP5 tune (Configuration/Generator/python/MCTunesRun3ECM13p6TeV/PythiaCP5Settings_cfi.py), common settings
// (Pythia8CommonSettings_cfi.py; its ParticleDecays:allowPhotonRadiation of Pythia 8.311 is HadronLevel:QED in 8.317,
// which refuses the old name) and CMS's tt-bar mMaxGamma (processParameters of the RunIII2024Summer24 TTtoLNu2Q
// samples, edmProvDump; the release's generic Hadronizer_TuneCP5_13TeV_powhegEmissionVeto2p file has 1.0).
const std::vector<std::string> BASE = {
    "Tune:pp 14", "Tune:ee 7", "MultipartonInteractions:ecmPow=0.03344", "MultipartonInteractions:bProfile=2",
    "MultipartonInteractions:pT0Ref=1.41", "MultipartonInteractions:coreRadius=0.7634",
    "MultipartonInteractions:coreFraction=0.63", "ColourReconnection:range=5.176", "SigmaTotal:zeroAXB=off",
    "SpaceShower:alphaSorder=2", "SpaceShower:alphaSvalue=0.118", "SigmaProcess:alphaSvalue=0.118",
    "SigmaProcess:alphaSorder=2", "MultipartonInteractions:alphaSvalue=0.118",
    "MultipartonInteractions:alphaSorder=2", "TimeShower:alphaSorder=2", "TimeShower:alphaSvalue=0.118",
    "SigmaTotal:mode = 0", "SigmaTotal:sigmaEl = 22.08", "SigmaTotal:sigmaTot = 101.037",
    "PDF:pSet=LHAPDF6:NNPDF31_nnlo_as_0118",
    "Tune:preferLHAPDF = 2", "Main:timesAllowErrors = 10000", "Check:epTolErr = 0.01",
    "Beams:setProductionScalesFromLHEF = off", "SLHA:minMassSM = 1000.", "ParticleDecays:limitTau0 = on",
    "ParticleDecays:tau0Max = 10", "HadronLevel:QED = on", "TimeShower:mMaxGamma = 4.0", "Next:numberCount = 0",
    "Next:numberShowEvent = 0"};

const char *TRUTH_DEF =
    "Pythia: t = iBotCopyId of the top; b and W at the decay = daughters of that top; W last = iBotCopyId of the W; "
    "fermions = daughters of the last W; b last = same-id daughter chain of the b while |status| < 71";

bool isQuark(int id) { return std::abs(id) >= 1 && std::abs(id) <= 5; }

// Pairs the process record with its LHE event (by the hard-process tops) before the shower, kicks the time limit,
// and vetoes hard processes without exactly nHad hadronic and nLep leptonic W/Z decays (negative: no requirement).
class ProcessHook : public UserHooks {
 public:
  ProcessHook(sh::LheMatcher &m, int nHad, int nLep, long replica)
      : matcher_(m), nHad_(nHad), nLep_(nLep), replica_(replica) {}
  bool canVetoProcessLevel() override { return true; }
  bool doVetoProcessLevel(Event &process) override {
    double t[3] = {0, 0, 0}, tb[3] = {0, 0, 0};
    for (int i = 0; i < process.size(); ++i) {
      if (process[i].id() == 6) t[0] = process[i].px(), t[1] = process[i].py(), t[2] = process[i].pz();
      if (process[i].id() == -6) tb[0] = process[i].px(), tb[1] = process[i].py(), tb[2] = process[i].pz();
    }
    current = matcher_.match(t, tb);
    if (!current) {
      std::cerr << "vpolgen: no LHE event matches the hard process after LHE position " << matcher_.position() << "\n";
      std::exit(4);
    }
    if (watchdog) watchdog->kick();
    // the process level of an LHE event draws no random numbers: everything after it is reseeded
    if (replica_ >= 0) rndmPtr->init(sh::eventSeed(current->chunk, current->index, replica_));
    int had = 0, lep = 0;
    for (int i = 0; i < process.size(); ++i) {
      int a = process[i].idAbs();
      if (a != 23 && a != 24) continue;
      std::vector<int> d = process[i].daughterList();
      if (d.size() != 2) continue;
      if (isQuark(process[d[0]].id())) ++had;
      else if (process[d[0]].idAbs() >= 11 && process[d[0]].idAbs() <= 16) ++lep;
    }
    bool veto = (nHad_ >= 0 && had != nHad_) || (nLep_ >= 0 && lep != nLep_);
    nFiltered += veto;
    return veto;
  }
  const sh::LheEvent *current = nullptr;
  sh::Watchdog *watchdog = nullptr;
  long nFiltered = 0;

 private:
  sh::LheMatcher &matcher_;
  int nHad_, nLep_;
  long replica_;  // --seed-replica, else -1
};

sh::Particle particle(const Particle &p) {
  sh::Particle q;
  q.px = p.px(), q.py = p.py(), q.pz = p.pz(), q.e = p.e(), q.m = p.m(), q.id = p.id();
  q.vx = p.xProd(), q.vy = p.yProd(), q.vz = p.zProd();
  return q;
}

sh::Object object(const Particle &p, int role, int top) {
  return {p.id(), role, top, p.px(), p.py(), p.pz(), p.m()};
}

const char *LABEL_DEF =
    "Pythia: a parton's system from its mother1 chain: the first ancestor that is a hard-process entry (status "
    "21-29: a top 8, a W decay product 1 or 2 by flavour, the b of a top decay 4, an incoming parton 16, a W 128), an "
    "MPI entry (31-39) 32, an ISR branching off a beam (41-49 with mother1 <= 2, or 43) or a beam 16, a remnant (63) "
    "64; a hadron's the OR over the partons of its string (status 81-89 mothers); flags from its decay chain";

// Origin of a parton-level entry: walk mother1 up to the first hard-process, MPI (31-39), ISR (41-49 off a beam,
// or a beam) or remnant (63) ancestor.
uint8_t partonOrigin(const Event &ev, int i, std::vector<int> &memo) {
  std::vector<int> path;
  int j = i;
  uint8_t res = sh::SYS_OTHER;
  while (true) {
    if (memo[j] >= 0) {
      res = memo[j];
      break;
    }
    path.push_back(j);
    int s = ev[j].statusAbs();
    if (j <= 2 || s == 63) {
      res = s == 63 ? sh::SYS_REMNANT : sh::SYS_ISR;
      break;
    }
    if (s >= 31 && s <= 39) {
      res = sh::SYS_MPI;
      break;
    }
    if (s == 43 || (s >= 41 && s <= 49 && ev[j].mother1() <= 2)) {
      res = sh::SYS_ISR;
      break;
    }
    if (s >= 21 && s <= 29) {
      int a = ev[j].idAbs(), mo = ev[ev[j].mother1()].idAbs();
      if (a == 6) res = sh::SYS_TOP;
      else if (a == 24) res = sh::SYS_OTHER;
      else if (mo == 24) res = a <= 5 ? sh::SYS_HADW : sh::SYS_LEPW;
      else if (mo == 6 && a == 5) res = sh::SYS_BTOP;
      else if (s == 21) res = sh::SYS_ISR;
      break;
    }
    if (ev[j].mother1() <= 0) break;
    j = ev[j].mother1();
  }
  for (int k : path) memo[k] = res;
  return res;
}

// Parton-system bits, string index and decay-ancestry flags of every entry (final-state particles use them).
void labels(const Event &ev, std::vector<uint8_t> &sys, std::vector<int16_t> &str, std::vector<uint8_t> &flags) {
  int n = ev.size();
  std::vector<int> memo(n, -1);
  sys.assign(n, 0), str.assign(n, -1), flags.assign(n, 0);
  std::map<int, int16_t> strings;
  for (int i = 0; i < n; ++i) {
    int s = ev[i].statusAbs();
    if (s < 80 && (s >= 21 || i <= 2)) sys[i] = partonOrigin(ev, i, memo);
  }
  for (int i = 0; i < n; ++i) {
    int s = ev[i].statusAbs(), m1 = ev[i].mother1();
    if (s >= 81 && s <= 89) {
      uint8_t v = 0;
      for (int k = m1; k <= std::max(ev[i].mother2(), m1); ++k)
        if (ev[k].statusAbs() < 80) v |= sys[k];
      sys[i] = v;
      auto it = strings.find(m1);
      if (it == strings.end()) it = strings.insert({m1, int16_t(strings.size())}).first;
      str[i] = it->second;
    } else if (s >= 91 && s <= 99) {
      const Particle &mo = ev[m1];
      sys[i] = sys[m1], str[i] = str[m1];
      flags[i] = flags[m1];
      if (mo.isHadron() && vpol::isBHadron(mo.id())) flags[i] |= sh::FROM_B;
      if (mo.isHadron() && sh::isCHadron(mo.id())) flags[i] |= sh::FROM_C;
      if (mo.idAbs() == 15) flags[i] |= sh::FROM_TAU;
    }
  }
}

// Truth level (ii), TRUTH_DEF.
void fillTruth(const Event &ev, std::vector<sh::Object> &truth) {
  for (int i = 0; i < ev.size(); ++i) {
    if (ev[i].idAbs() != 6 || ev[i].iTopCopyId() != i) continue;
    int top = ev[i].id() > 0 ? 0 : 1, iT = ev[i].iBotCopyId(), iB = -1, iW = -1;
    truth.push_back(object(ev[iT], sh::TOP, top));
    for (int d : ev[iT].daughterList()) {
      if (ev[d].idAbs() == 5) iB = d;
      if (ev[d].idAbs() == 24) iW = d;
    }
    if (iB < 0 || iW < 0) continue;
    truth.push_back(object(ev[iB], sh::B_DECAY, top));
    truth.push_back(object(ev[iW], sh::W_DECAY, top));
    int iWl = ev[iW].iBotCopyId();
    truth.push_back(object(ev[iWl], sh::W_LAST, top));
    std::vector<int> d = ev[iWl].daughterList();
    if (d.size() == 2) {
      int f = ev[d[0]].id() > 0 ? d[0] : d[1], fb = ev[d[0]].id() > 0 ? d[1] : d[0];
      truth.push_back(object(ev[f], sh::FERMION, top));
      truth.push_back(object(ev[fb], sh::ANTIFERMION, top));
    }
    int b = iB;
    for (bool more = true; more;) {
      more = false;
      for (int k : ev[b].daughterList())
        if (ev[k].id() == ev[b].id() && ev[k].statusAbs() < 71) {
          b = k, more = true;
          break;
        }
    }
    truth.push_back(object(ev[b], sh::B_LAST, top));
  }
}

// Parents of the hadronisation entries (|status| 71-89) and the parton-level particles decayed at hadron level
// (tau, onia), which reproduce a HadronLevel:all = off run (answers_pythia.md, section 15).
void fillPartons(const Event &ev, const std::vector<uint8_t> &sys, std::vector<sh::Parton> &out,
                 std::vector<sh::Junction> &junctions) {
  std::vector<bool> keep(ev.size(), false);
  for (int i = 0; i < ev.size(); ++i) {
    int s = ev[i].statusAbs();
    if (s >= 71 && s <= 89)
      for (int m : ev[i].motherList())
        if (ev[m].statusAbs() < 71) keep[m] = true;
    if (s < 71 && ev[i].status() < 0 && ev[i].daughter1() > 0 && ev[ev[i].daughter1()].statusAbs() >= 91 &&
        ev[ev[i].daughter1()].statusAbs() <= 99)
      keep[i] = true;
  }
  for (int i = 0; i < ev.size(); ++i)
    if (keep[i]) {
      const Particle &p = ev[i];
      out.push_back({p.id(), p.status(), p.col(), p.acol(), sys[i], p.px(), p.py(), p.pz(), p.m()});
    }
  for (int j = 0; j < ev.sizeJunction(); ++j)
    junctions.push_back({ev.kindJunction(j), ev.colJunction(j, 0), ev.colJunction(j, 1), ev.colJunction(j, 2)});
}

}  // namespace

int main(int argc, char **argv) {
  sh::Args a(argc, argv, {"raw", "partons"},
            {"lhe", "out", "nevents", "seed", "chunk", "max-event-seconds", "seed-replica", "settings", "nhad", "nlep"});
  const std::string in = a.get("lhe"), out = a.get("out");
  if (in.empty() || out.empty()) {
    std::cerr << "usage: vpolgen --lhe <in.lhe[.gz]> --out <out.root> [options] (see the source header)\n";
    return 1;
  }
  const long nMax = std::atol(a.get("nevents", "-1").c_str());
  const long seed = std::atol(a.get("seed", "1").c_str()), chunk = std::atol(a.get("chunk", "-1").c_str());
  const double maxSec = std::atof(a.get("max-event-seconds", "0").c_str());
  const long replica = std::atol(a.get("seed-replica", "-1").c_str());
  if (a.has("seed-replica")) sh::eventSeed(0, 0, replica);  // refuses a replica out of range before the run

  Pythia pythia;
  std::string text;
  for (const auto &s : BASE) {
    if (!pythia.readString(s)) {
      std::cerr << "vpolgen: Pythia refuses " << s << "\n";
      return 2;
    }
    text += s + "\n";
  }
  std::string files;
  for (const auto &f : a.all("settings")) {
    if (!pythia.readFile(f)) {
      std::cerr << "vpolgen: cannot read " << f << "\n";
      return 2;
    }
    text += "# " + f + "\n" + sh::readText(f);
    files += (files.empty() ? "" : ",") + f;
  }
  pythia.readString("Beams:frameType = 4");
  pythia.readString("Beams:LHEF = " + in);
  pythia.readString("Random:setSeed = on");
  pythia.readString("Random:seed = " + std::to_string(seed));
  sh::LheMatcher matcher(in, chunk);
  auto hook = std::make_shared<ProcessHook>(matcher, std::atoi(a.get("nhad", "-1").c_str()),
                                            std::atoi(a.get("nlep", "-1").c_str()), replica);
  pythia.setUserHooksPtr(hook);
  if (!pythia.init()) {
    std::cerr << "Pythia init failed\n";
    return 2;
  }

  sh::Writer writer(out, a.has("partons"), a.has("raw"));
  sh::MetaData meta;
  char version[32];
  std::snprintf(version, sizeof version, "Pythia %.3f", pythia.settings.parm("Pythia:versionNumber"));
  meta.program = version;
  // the weight groups of the cards (UncertaintyBands:List, VariationFrag:List), by their names there
  for (int k = 0; k < pythia.info.nWeightGroups(); ++k) meta.psWeightNames.push_back(pythia.info.getGroupName(k));
  meta.codeVersion = VPOL_CODE_VERSION;
  meta.settingsFiles = files, meta.settingsText = text, meta.seed = seed, meta.seedPerEvent = replica >= 0, meta.seedReplica = replica, meta.lheFile = in, meta.lheChunk = chunk;
  meta.truthDefinition = TRUTH_DEF, meta.maxEventSeconds = maxSec;
  meta.weightSumDefinition = "Pythia Info::weightSum() at the end of the run: the sum of Info::weight() (genWeight) "
                             "over the events next() returned, in Pythia's units for the LHE weight strategy";
  meta.labelDefinition = LABEL_DEF;
  long nFail = 0;
  auto finish = [&](int timeout) {
    meta.nFailed = nFail, meta.timeout = timeout, meta.lhePassed = matcher.passed();
    meta.lheLastPos = matcher.position();
    meta.timeoutLhePos = timeout && hook->current ? hook->current->filePos : -1;
    meta.sigmaGen_mb = pythia.info.sigmaGen(), meta.sigmaErr_mb = pythia.info.sigmaErr();
    meta.weightSum = pythia.info.weightSum();
    writer.close(meta);
  };
  sh::Watchdog watchdog(maxSec > 0 ? std::max(600.0, maxSec) : 0, maxSec, [&] {
    if (!writer.mutex().try_lock()) return;  // the main thread is filling: not stuck in the shower; kept locked
    std::cerr << "vpolgen: event time limit exceeded at LHE position "
              << (hook->current ? hook->current->filePos : -1) << "\n";
    finish(1);
    std::_Exit(3);
  });
  hook->watchdog = &watchdog;

  sh::EventData ev;
  std::vector<uint8_t> sys, flags;
  std::vector<int16_t> str;
  while (nMax < 0 || writer.nEvents() < nMax) {
    if (!pythia.next()) {
      if (pythia.info.atEndOfFile()) break;
      ++nFail;
      continue;
    }
    const Event &e = pythia.event;
    ev.clear();
    ev.lhe = hook->current;
    if (meta.lheFirstPos < 0) meta.lheFirstPos = ev.lhe->filePos;
    ev.genWeight = pythia.info.weight();
    for (int k = 0; k < pythia.info.nWeightGroups(); ++k)
      ev.psWeights.push_back(pythia.info.getGroupWeight(k) / pythia.info.weightValueByIndex(0));
    fillTruth(e, ev.truth);
    labels(e, sys, str, flags);
    std::vector<sh::Particle> raw;
    Vec4 sum;
    for (int i = 0; i < e.size(); ++i) {
      const Particle &p = e[i];
      if (p.isFinal()) {
        sh::Particle q = particle(p);
        q.flags = flags[i], q.system = sys[i], q.string = str[i];
        ev.parts.push_back(q);
        raw.push_back(q);
        sum += p.p();
      }
      if (p.isHadron() && vpol::isBHadron(p.id())) {
        bool last = true;
        for (int d : p.daughterList()) last = last && !(e[d].isHadron() && vpol::isBHadron(e[d].id()));
        if (last) ev.bhad.push_back(object(p, 0, 0));
      }
    }
    Vec4 d = sum - e[0].p();
    ev.momImbalance = std::max({std::abs(d.px()), std::abs(d.py()), std::abs(d.pz()), std::abs(d.e())});
    if (a.has("partons")) fillPartons(e, sys, ev.partons, ev.junctions);
    writer.fillRaw(raw);
    writer.fill(ev);
  }
  pythia.stat();
  finish(0);
  std::cout << "vpolgen: wrote " << writer.nEvents() << " events to " << out << " (" << nFail << " failures, "
            << hook->nFiltered << " filtered, " << matcher.passed() << " LHE events passed over)\n";
  return 0;
}
