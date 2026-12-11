// Converts HepMC2-ASCII events (e.g. Herwig 7 showering an LHE file) into the Vpol generator-level ntuple
// (vpolntuple.h): truth W/Z (last copy, with its two decay products as Herwig moved them: movedPair) and tops (with
// the moved b and W), and the jets of all visible final-state
// particles with their subjet labels, every visible final-state particle, the weakly decaying B hadrons and the AK4 jets
// (as vpolgen). Hard photons and other hard partons are not identified (kind 2 and 4 are absent).
// Environment: LCG_109 view (build.sh). Usage: vpolhepmc <in.hepmc> <out.root> <sigma_pb>
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

#include "HepMC3/GenEvent.h"
#include "HepMC3/GenParticle.h"
#include "HepMC3/GenVertex.h"
#include "HepMC3/ReaderAsciiHepMC2.h"
#include "Pythia8/Pythia.h"
#include "TFile.h"
#include "TTree.h"
#include "vpolntuple.h"

namespace {

vpol::P4 p4(const HepMC3::ConstGenParticlePtr &p) {
  const auto &m = p->momentum();
  return {m.px(), m.py(), m.pz(), m.e()};
}

bool isQuark(int id) { return std::abs(id) >= 1 && std::abs(id) <= 5; }

// True if p decays into a particle of its own id (not its last copy).
bool hasSelfChild(const HepMC3::ConstGenParticlePtr &p) {
  auto v = p->end_vertex();
  if (!v) return false;
  for (const auto &c : v->particles_out())
    if (c->pid() == p->pid()) return true;
  return false;
}

// Herwig writes a resonance's decay products with their hard-process momenta at its end vertex and the momenta it
// actually uses (moved with the recoiled resonance) on their next copy of the same id. movedPair sets pa, pb to those
// copies and returns true when both exist and sum to the mother (else a later copy may be a showered one).
bool movedPair(const vpol::P4 &mother, const HepMC3::ConstGenParticlePtr &a, const HepMC3::ConstGenParticlePtr &b,
               vpol::P4 &pa, vpol::P4 &pb) {
  auto next = [](const HepMC3::ConstGenParticlePtr &p) {
    HepMC3::ConstGenParticlePtr c1;
    int n = 0;
    if (p->end_vertex())
      for (const auto &c : p->end_vertex()->particles_out())
        if (c->pid() == p->pid()) c1 = c, ++n;
    return n == 1 ? c1 : HepMC3::ConstGenParticlePtr();
  };
  auto ma = next(a), mb = next(b);
  if (!ma || !mb) return false;
  pa = p4(ma), pb = p4(mb);
  double d = std::max({std::abs(pa.px + pb.px - mother.px), std::abs(pa.py + pb.py - mother.py),
                       std::abs(pa.pz + pb.pz - mother.pz), std::abs(pa.e + pb.e - mother.e)});
  return d < 1e-4 * mother.e;
}

// Fallback without moved copies: the single boost that takes the pair's sum onto the boson.
void followMother(const vpol::P4 &mother, vpol::P4 &a, vpol::P4 &b) {
  Pythia8::Vec4 va(a.px, a.py, a.pz, a.e), vb(b.px, b.py, b.pz, b.e), m(mother.px, mother.py, mother.pz, mother.e);
  Pythia8::RotBstMatrix M;
  M.bst(va + vb, m);
  va.rotbst(M);
  vb.rotbst(M);
  a = {va.px(), va.py(), va.pz(), va.e()};
  b = {vb.px(), vb.py(), vb.pz(), vb.e()};
}

void fillTruth(const HepMC3::GenEvent &ev, vpol::Truth &t) {
  for (const auto &p : ev.particles()) {
    int a = std::abs(p->pid());
    if (!(a == 23 || a == 24 || a == 6) || hasSelfChild(p) || !p->end_vertex()) continue;
    std::vector<HepMC3::ConstGenParticlePtr> kids(p->end_vertex()->particles_out().begin(),
                                                  p->end_vertex()->particles_out().end());
    if (a == 6) {
      HepMC3::ConstGenParticlePtr b, w;
      for (const auto &k : kids) {
        if (std::abs(k->pid()) == 5) b = k;
        if (std::abs(k->pid()) == 24) w = k;
      }
      vpol::P4 pb, pw;
      if (b && w && movedPair(p4(p), b, w, pb, pw))
        t.add(p->pid(), 3, p4(p), b->pid(), pb, w->pid(), pw);
      else if (b && w)
        t.add(p->pid(), 3, p4(p), b->pid(), p4(b), w->pid(), p4(w));
      else
        t.add(p->pid(), 3, p4(p), 0, {}, 0, {});
      continue;
    }
    if (kids.size() != 2 || kids[0]->pid() * kids[1]->pid() >= 0) continue;
    const auto &f = kids[0]->pid() > 0 ? kids[0] : kids[1];
    const auto &fb = kids[0]->pid() > 0 ? kids[1] : kids[0];
    vpol::P4 pf, pfb;
    if (!movedPair(p4(p), f, fb, pf, pfb)) {
      pf = p4(f), pfb = p4(fb);
      followMother(p4(p), pf, pfb);
    }
    t.add(p->pid(), isQuark(f->pid()) ? 0 : 1, p4(p), f->pid(), pf, fb->pid(), pfb);
  }
}

}  // namespace

int main(int argc, char **argv) {
  if (argc < 4) {
    std::cerr << "usage: vpolhepmc <in.hepmc> <out.root> <sigma_pb>\n";
    return 1;
  }
  Pythia8::Pythia pdt("", false);  // particle data only (charges)
  HepMC3::ReaderAsciiHepMC2 reader(argv[1]);
  TFile f(argv[2], "RECREATE");
  TTree tree("Events", "Vpol generator-level ntuple");
  float weight = 0;
  std::vector<float> psWeight;  // no shower variations
  vpol::Truth t;
  vpol::Jets j;
  vpol::Event v;
  vpol::Jets4 j4;
  tree.Branch("weight", &weight);
  tree.Branch("PSWeight", &psWeight);
  vpol::book(tree, t, j);
  vpol::bookEvent(tree, v, j4);
  long n = 0;
  double sumW = 0;
  HepMC3::GenEvent ev;
  while (reader.read_event(ev) && !reader.failed()) {
    ev.set_units(HepMC3::Units::GEV, HepMC3::Units::MM);
    t.clear();
    j.clear();
    weight = ev.weights().empty() ? 1.f : ev.weights()[0];
    sumW += weight;
    fillTruth(ev, t);
    std::vector<vpol::Part> parts;
    for (const auto &p : ev.particles()) {
      int a = std::abs(p->pid());
      if (p->status() != 1 || a == 12 || a == 14 || a == 16) continue;
      parts.push_back({p4(p), pdt.particleData.chargeType(p->pid()), p->pid()});
    }
    vpol::fillJets(parts, j);
    j4.clear();
    v.clear();
    vpol::fillEvent(parts, vpol::fillAK4(parts, t, j4), v);
    for (const auto &p : ev.particles()) {
      if (!vpol::isBHadron(p->pid())) continue;
      bool last = true;
      if (p->end_vertex())
        for (const auto &d : p->end_vertex()->particles_out()) last = last && !vpol::isBHadron(d->pid());
      if (last) v.addB(p4(p));
    }
    tree.Fill();
    ++n;
  }
  f.cd();
  tree.Write();
  TTree meta("Meta", "run information");
  double sigma = std::atof(argv[3]) * 1e-9, sigmaErr = 0;  // pb -> mb, as vpolgen
  std::vector<std::string> psNames;
  meta.Branch("sigmaGen_mb", &sigma);
  meta.Branch("sigmaErr_mb", &sigmaErr);
  meta.Branch("weightSum", &sumW);
  meta.Branch("nEvents", &n);
  meta.Branch("psWeightNames", &psNames);
  meta.Fill();
  meta.Write();
  f.Close();
  std::cout << "vpolhepmc: wrote " << n << " events to " << argv[2] << "\n";
  return 0;
}
