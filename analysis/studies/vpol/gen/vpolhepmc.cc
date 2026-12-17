// Converts HepMC2-ASCII events (Herwig 7 showering an LHE file) into the particle-level file of the shower production
// (vpolshower.h, as vpolgen): packed final-state particles with labels, the hard process and LHE event id read from
// the LHE file (paired by the hard-process tops; events Herwig drops are passed over), the truth after the shower as
// Herwig moved it (TRUTH_DEF), B hadrons, the event weights with their names. The jets and records are made from it
// by vpolrecluster.
// Environment: LCG_109 view (build.sh).
// Usage: vpolhepmc --hepmc <in.hepmc> --lhe <in.lhe[.gz]> --out <out.root> --sigma <pb> [--chunk N] [--seed N]
//        [--settings <card>]... [--program NAME] [--raw] [--max-event-seconds T] [--lhe-numbering]
// --seed and --settings are recorded (Herwig's own seed and input card); --max-event-seconds: no event within that
// time (Herwig stuck) ends the file cleanly (Meta timeout = 1, lheLastPos = the last LHE event written) and the
// program exits with code 3. --lhe-numbering (card with LesHouchesHandler:EventNumbering LHE): the HepMC event number
// is checked against the LHE id (Meta nIdChecked, nIdMismatch).
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#include "HepMC3/GenEvent.h"
#include "HepMC3/GenParticle.h"
#include "HepMC3/GenRunInfo.h"
#include "HepMC3/GenVertex.h"
#include "HepMC3/ReaderAsciiHepMC2.h"
#include "vpolntuple.h"
#include "vpolshower.h"

#ifndef VPOL_CODE_VERSION
#define VPOL_CODE_VERSION "unknown"
#endif

namespace sh = vpol::shower;
using Ptr = HepMC3::ConstGenParticlePtr;

namespace {

const char *TRUTH_DEF =
    "HepMC (Herwig): t = the top copy without a same-id child; b and W at the decay = the t's end-vertex b and W "
    "taken along their same-id lineages (step k + 1 = the total momentum out of the end vertex of the step-k copy) "
    "at the first step k >= 1 where both sum to the t (angular-ordered: moved momenta; dipole: k = 1 where the "
    "pair's own shower conserves its momentum, so a W's quarks after their first branching), else at k = 0; W last "
    "= the end of the W's same-id chain; fermions = the W last's end-vertex pair, moved the same way; b last = the "
    "end of the b's same-id chain";

sh::Object object(const Ptr &p, int role, int top) {
  const auto &m = p->momentum();
  return {p->pid(), role, top, m.px(), m.py(), m.pz(), p->generated_mass()};
}

Ptr sameIdChild(const Ptr &p) {
  Ptr c1;
  int n = 0;
  if (p->end_vertex())
    for (const auto &c : p->end_vertex()->particles_out())
      if (c->pid() == p->pid()) c1 = c, ++n;
  return n == 1 ? c1 : Ptr();
}

// The particle a line continues from: at a vertex with several incoming particles (the dipole shower's recoil
// vertices, e.g. t W b -> W' b', W l nu -> l' nu') the incoming one of the same id, else the first incoming.
Ptr parent(const Ptr &p) {
  auto v = p->production_vertex();
  if (!v || v->particles_in().empty()) return Ptr();
  for (const auto &q : v->particles_in())
    if (q->pid() == p->pid()) return q;
  return v->particles_in().front();
}

// parent(), and for a particle without production vertex the resonance it came from: the dipole shower lists a
// top's (W's) decay products as incoming particles of the recoil vertex t W b -> W' b' (W f f' -> f f'), without a
// production vertex of their own.
Ptr mother(const Ptr &p) {
  if (Ptr m = parent(p)) return m;
  if (!p->end_vertex()) return Ptr();
  Ptr w;
  for (const auto &q : p->end_vertex()->particles_in()) {
    int a = std::abs(q->pid());
    if (q == p || a == std::abs(p->pid())) continue;
    if (a == 6) return q;  // t W b: the top, also for the b
    if (a == 24) w = q;
  }
  return w;
}

// Whether a particle of the same id enters its production vertex (dipole-shower vertices have several incoming).
bool fromSameId(const Ptr &p) {
  auto v = p->production_vertex();
  if (!v) return false;
  for (const auto &q : v->particles_in())
    if (q->pid() == p->pid()) return true;
  return false;
}

Ptr lastCopy(Ptr p) {
  for (Ptr c = sameIdChild(p); c; c = sameIdChild(p)) p = c;
  return p;
}

// A step of a decay product's same-id lineage: step 0 the particle itself; step k + 1 the total momentum out of the
// end vertex of the step-k particle, whose single same-id particle there is the next one.
struct Step {
  Ptr p;
  double e[4];  // px, py, pz, E
};

std::vector<Step> lineage(Ptr p) {
  std::vector<Step> out;
  const auto &m = p->momentum();
  out.push_back({p, {m.px(), m.py(), m.pz(), m.e()}});
  while (p && p->end_vertex() && out.size() < 100) {
    Step s{sameIdChild(p), {0, 0, 0, 0}};
    for (const auto &q : p->end_vertex()->particles_out()) {
      const auto &v = q->momentum();
      s.e[0] += v.px(), s.e[1] += v.py(), s.e[2] += v.pz(), s.e[3] += v.e();
    }
    out.push_back(s);
    p = s.p;
  }
  return out;
}

// Herwig's angular-ordered shower writes a resonance's decay products with their hard-process momenta at its end
// vertex and the momenta it uses (moved with the recoiled resonance, once per move) on later same-id copies, or
// directly as the sum of the products of the first branching. The dipole shower writes the moved ones at the end
// vertex; where the pair's own shower conserves its momentum (a W's quarks) k = 1 matches: the pair after its first
// branching. Taken: the first step k >= 1 at which both sum to the mother (1e-4 of its energy), else k = 0.
void moved(const Ptr &mother, const Ptr &a, const Ptr &b, Step &sa, Step &sb) {
  std::vector<Step> la = lineage(a), lb = lineage(b);
  const auto &m = mother->momentum();
  double mm[4] = {m.px(), m.py(), m.pz(), m.e()};
  sa = la[0], sb = lb[0];
  for (size_t k = 1; k < std::min(la.size(), lb.size()); ++k) {
    double d = 0;
    for (int c = 0; c < 4; ++c) d = std::max(d, std::abs(la[k].e[c] + lb[k].e[c] - mm[c]));
    if (d < 1e-4 * m.e()) {
      sa = la[k], sb = lb[k];
      return;
    }
    if (!la[k].p || !lb[k].p) return;
  }
}

sh::Object object(const Step &s, int pid, int role, int top) {
  double m2 = s.e[3] * s.e[3] - s.e[0] * s.e[0] - s.e[1] * s.e[1] - s.e[2] * s.e[2];
  return {pid, role, top, s.e[0], s.e[1], s.e[2], std::sqrt(std::max(m2, 0.0))};
}

void fillTruth(const HepMC3::GenEvent &ev, std::vector<sh::Object> &truth) {
  for (const auto &p : ev.particles()) {
    if (std::abs(p->pid()) != 6 || sameIdChild(p) || !p->end_vertex()) continue;
    int top = p->pid() > 0 ? 0 : 1;
    Ptr b, w;
    for (const auto &k : p->end_vertex()->particles_out()) {
      if (std::abs(k->pid()) == 5) b = k;
      if (std::abs(k->pid()) == 24) w = k;
    }
    truth.push_back(object(p, sh::TOP, top));
    if (!b || !w) continue;
    Step sb, sw;
    moved(p, b, w, sb, sw);
    truth.push_back(object(sb, b->pid(), sh::B_DECAY, top));
    truth.push_back(object(sw, w->pid(), sh::W_DECAY, top));
    Ptr wl = lastCopy(sw.p ? sw.p : w);
    truth.push_back(object(wl, sh::W_LAST, top));
    if (wl->end_vertex()) {
      const auto &kids = wl->end_vertex()->particles_out();
      if (kids.size() == 2 && kids[0]->pid() * kids[1]->pid() < 0) {
        Ptr f = kids[0]->pid() > 0 ? kids[0] : kids[1], fb = kids[0]->pid() > 0 ? kids[1] : kids[0];
        Step sf, sfb;
        moved(wl, f, fb, sf, sfb);
        truth.push_back(object(sf, f->pid(), sh::FERMION, top));
        truth.push_back(object(sfb, fb->pid(), sh::ANTIFERMION, top));
      }
    }
    truth.push_back(object(lastCopy(sb.p ? sb.p : b), sh::B_LAST, top));
  }
}

// Names of the shower weights the card asks Herwig for (ShowerHandler:AddVariation <name> ...); every other HepMC
// weight after the nominal is an LHE weight that ThePEG passes on, which the shower files do not copy (plan 4.3).
std::set<std::string> variationNames(const std::string &text) {
  std::set<std::string> out;
  std::istringstream in(text);
  std::string line;
  while (std::getline(in, line)) {
    std::istringstream w(line.substr(0, line.find('#')));
    std::string tok, prev;
    while (w >> tok) {
      if (prev.size() >= 12 && prev.compare(prev.size() - 12, 12, "AddVariation") == 0) out.insert(tok);
      prev = tok;
    }
  }
  return out;
}

const char *LABEL_DEF =
    "Herwig: a parton's system from its mother chain (at a vertex with several incoming particles the incoming one "
    "of the same id, else the first; for a particle without production vertex, the top or W entering its end vertex "
    "with it): the first ancestor that is in the initial-state chain of the hard process (the "
    "partons entering the top pair's production vertex and all their ancestors below the beam) 16, a decay product "
    "of a W 1 or 2 by flavour, of a top 4 (b) or 8, a remnant (82) 64, a beam 32 (MPI); 128 otherwise; a hadron's "
    "the OR over the partons entering its cluster (81), or the cluster it came from by fission; flags from its decay "
    "chain";

// Labels from Herwig's history: decay-ancestry flags, the cluster (pid 81) a hadron comes from, and the parton
// systems of that cluster's partons, found by walking mothers (mother()) up to a W, top, the initial-state chain of
// the hard process (its incoming partons and all their ancestors below the beam: ISR), a remnant (pid 82) or a beam
// (MPI).
class Labeller {
 public:
  explicit Labeller(const HepMC3::GenEvent &ev) {
    std::vector<Ptr> todo;
    for (const auto &p : ev.particles())
      if (std::abs(p->pid()) == 6 && !sameIdChildParent(p) && p->production_vertex())
        for (const auto &q : p->production_vertex()->particles_in()) todo.push_back(q);
    while (!todo.empty()) {
      Ptr q = todo.back();
      todo.pop_back();
      if (std::abs(q->pid()) == 2212 || !isr_.insert(q->id()).second) continue;
      if (q->production_vertex())
        for (const auto &r : q->production_vertex()->particles_in()) todo.push_back(r);
    }
  }
  void label(const Ptr &p, sh::Particle &q) {
    Ptr c = p, hadron;
    for (Ptr m = parent(c); m; m = parent(c)) {
      int a = std::abs(m->pid());
      if (a == 81) break;
      if (!(a > 100 || a == 15)) break;
      if (vpol::isBHadron(m->pid())) q.flags |= sh::FROM_B;
      if (sh::isCHadron(m->pid())) q.flags |= sh::FROM_C;
      if (a == 15) q.flags |= sh::FROM_TAU;
      c = m;
    }
    Ptr m = parent(c);
    if (m && std::abs(m->pid()) == 81) {
      auto it = clusters_.find(m->id());
      if (it == clusters_.end()) it = clusters_.insert({m->id(), int16_t(clusters_.size())}).first;
      q.string = it->second;
      // a cluster from fission (81 -> 81 81) takes the partons of the cluster it came from, as a Pythia string
      for (Ptr r = m; r && r->production_vertex();) {
        Ptr up;
        for (const auto &x : r->production_vertex()->particles_in())
          if (x->pid() == 81) up = x;
        if (!up) break;
        m = r = up;
      }
      uint8_t s = 0;
      if (m->production_vertex())
        for (const auto &x : m->production_vertex()->particles_in()) s |= system(x);
      q.system = s;
    } else {
      q.system = system(c);
    }
  }

 private:
  static bool sameIdChildParent(const Ptr &p) {
    Ptr m = parent(p);
    return m && m->pid() == p->pid();
  }
  uint8_t system(Ptr p) {
    std::vector<int> path;
    uint8_t res = sh::SYS_OTHER;
    for (int k = 0; p && k < 2000; ++k) {
      auto it = memo_.find(p->id());
      if (it != memo_.end()) {
        res = it->second;
        break;
      }
      path.push_back(p->id());
      if (isr_.count(p->id())) {
        res = sh::SYS_ISR;
        break;
      }
      Ptr m = mother(p);
      if (!m) break;
      int a = std::abs(m->pid()), id = std::abs(p->pid());
      if (a == 24 && id != 24) {
        res = id <= 5 ? sh::SYS_HADW : sh::SYS_LEPW;
        break;
      }
      if (a == 6 && id != 6) {
        res = id == 5 ? sh::SYS_BTOP : (id == 24 ? sh::SYS_OTHER : sh::SYS_TOP);
        break;
      }
      if (a == 82) {
        res = sh::SYS_REMNANT;
        break;
      }
      if (a == 2212) {
        res = sh::SYS_MPI;
        break;
      }
      p = m;
    }
    for (int id : path) memo_[id] = res;
    return res;
  }
  std::set<int> isr_;
  std::map<int, uint8_t> memo_;
  std::map<int, int16_t> clusters_;
};

}  // namespace

int main(int argc, char **argv) {
  sh::Args a(argc, argv, {"raw", "lhe-numbering"},
            {"hepmc", "lhe", "out", "sigma", "max-event-seconds", "program", "seed", "chunk", "settings"});
  const std::string hepmc = a.get("hepmc"), lhe = a.get("lhe"), out = a.get("out");
  if (hepmc.empty() || lhe.empty() || out.empty() || !(std::atof(a.get("sigma").c_str()) > 0)) {
    std::cerr << "usage: vpolhepmc --hepmc <in> --lhe <in.lhe[.gz]> --out <out.root> --sigma <pb> [options]\n";
    return 1;
  }
  const double maxSec = std::atof(a.get("max-event-seconds", "0").c_str());
  sh::MetaData meta;
  meta.program = a.get("program", "Herwig (HepMC2)");
  meta.codeVersion = VPOL_CODE_VERSION;
  meta.seed = std::atol(a.get("seed", "0").c_str());
  meta.lheChunk = std::atol(a.get("chunk", "-1").c_str());
  meta.lheFile = lhe, meta.truthDefinition = TRUTH_DEF, meta.maxEventSeconds = maxSec;
  for (const auto &f : a.all("settings")) {
    meta.settingsText += "# " + f + "\n" + sh::readText(f);
    meta.settingsFiles += (meta.settingsFiles.empty() ? "" : ",") + f;
  }
  meta.sigmaGen_mb = std::atof(a.get("sigma").c_str()) * 1e-9;
  meta.weightSumDefinition = "sum of the nominal HepMC weight (genWeight, Herwig's units) over the written events";
  meta.labelDefinition = LABEL_DEF;
  const std::set<std::string> variations = variationNames(meta.settingsText);
  std::vector<size_t> kept;  // HepMC weight indices written to PSWeight
  sh::LheMatcher matcher(lhe, meta.lheChunk);
  sh::Writer writer(out, false, a.has("raw"));
  const sh::LheEvent *current = nullptr;
  auto finish = [&](int timeout) {
    meta.timeout = timeout, meta.lhePassed = matcher.passed();
    meta.lheLastPos = current ? current->filePos : -1;
    meta.timeoutLhePos = -1;
    writer.close(meta);
  };
  sh::Watchdog watchdog(maxSec > 0 ? std::max(1800.0, maxSec) : 0, maxSec, [&] {
    if (!writer.mutex().try_lock()) return;  // kept locked: the file is closed below
    std::cerr << "vpolhepmc: no event within the time limit after LHE position " << (current ? current->filePos : -1)
              << "\n";
    finish(1);
    std::_Exit(3);
  });

  HepMC3::ReaderAsciiHepMC2 reader(hepmc);
  HepMC3::GenEvent ev;
  sh::EventData data;
  bool named = false;
  while (reader.read_event(ev) && !reader.failed()) {
    watchdog.kick();
    ev.set_units(HepMC3::Units::GEV, HepMC3::Units::MM);
    if (!named) {
      const std::vector<std::string> names = ev.run_info() ? ev.run_info()->weight_names() : std::vector<std::string>();
      for (size_t k = 1; k < names.size(); ++k)
        if (variations.count(names[k])) meta.psWeightNames.push_back(names[k]), kept.push_back(k);
      if (kept.size() != variations.size()) {
        std::cerr << "vpolhepmc: " << variations.size() << " shower variations in the card, " << kept.size()
                  << " found among the HepMC weights\n";
        return 5;
      }
      named = true;
    }
    double t[3] = {0, 0, 0}, tb[3] = {0, 0, 0};
    bool seen[2] = {false, false};
    for (const auto &p : ev.particles()) {  // the first top of each sign not made from a top: the hard process
      if (std::abs(p->pid()) != 6 || seen[p->pid() < 0] || fromSameId(p)) continue;
      seen[p->pid() < 0] = true;
      double *q = p->pid() > 0 ? t : tb;
      q[0] = p->momentum().px(), q[1] = p->momentum().py(), q[2] = p->momentum().pz();
    }
    current = matcher.match(t, tb);
    if (!current) {
      std::cerr << "vpolhepmc: no LHE event matches HepMC event " << ev.event_number() << " after LHE position "
                << matcher.position() << "\n";
      return 4;
    }
    if (meta.lheFirstPos < 0) meta.lheFirstPos = current->filePos;
    if (current->idFromFile && a.has("lhe-numbering")) {
      ++meta.nIdChecked;
      meta.nIdMismatch += ev.event_number() != 100000 * current->chunk + current->index;
    }
    data.clear();
    data.lhe = current;
    const auto &w = ev.weights();
    data.genWeight = w.empty() ? 1.0 : w[0];
    for (size_t k : kept) data.psWeights.push_back(w[k] / w[0]);
    meta.weightSum += data.genWeight;
    fillTruth(ev, data.truth);
    Labeller lab(ev);
    double sum[4] = {0, 0, 0, 0}, beam[4] = {0, 0, 0, 0};
    for (const auto &p : ev.particles()) {
      const auto &m = p->momentum();
      if (p->status() == 4) beam[0] += m.px(), beam[1] += m.py(), beam[2] += m.pz(), beam[3] += m.e();
      if (vpol::isBHadron(p->pid())) {
        bool last = true;
        if (p->end_vertex())
          for (const auto &d : p->end_vertex()->particles_out()) last = last && !vpol::isBHadron(d->pid());
        if (last) data.bhad.push_back(object(p, 0, 0));
      }
      if (p->status() != 1) continue;
      sh::Particle q;
      q.px = m.px(), q.py = m.py(), q.pz = m.pz(), q.e = m.e(), q.id = p->pid();
      q.m = p->generated_mass();
      if (auto v = p->production_vertex()) q.vx = v->position().x(), q.vy = v->position().y(), q.vz = v->position().z();
      lab.label(p, q);
      data.parts.push_back(q);
      sum[0] += m.px(), sum[1] += m.py(), sum[2] += m.pz(), sum[3] += m.e();
    }
    if (beam[3] == 0) beam[3] = 13600.;
    for (int k = 0; k < 4; ++k) data.momImbalance = std::max(data.momImbalance, std::abs(sum[k] - beam[k]));
    writer.fillRaw(data.parts);
    writer.fill(data);
  }
  meta.nEvents = writer.nEvents();
  finish(0);
  std::cout << "vpolhepmc: wrote " << writer.nEvents() << " events to " << out << " (" << matcher.passed()
            << " LHE events passed over)\n";
  return 0;
}
