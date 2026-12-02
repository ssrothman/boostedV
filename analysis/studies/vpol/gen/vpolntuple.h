// Ntuple format of the Vpol generator-level programs (vpolgen: Pythia; vpolhepmc: HepMC3 from any generator):
// truth bosons with their decay products, and the leading anti-kT R = 0.8 jets of all visible final-state particles
// with soft drop (beta 0, z_cut 0.1), the C/A winner-take-all axis and their constituents.
#ifndef VPOLNTUPLE_H
#define VPOLNTUPLE_H

#include <cmath>
#include <set>
#include <vector>

#include "fastjet/ClusterSequence.hh"
#include "fastjet/contrib/SoftDrop.hh"
#include "TTree.h"

namespace vpol {

struct P4 {
  double px, py, pz, e;
  double pt() const { return std::hypot(px, py); }
  double eta() const {
    double t = pt();
    return t > 0 ? std::asinh(pz / t) : (pz > 0 ? 1e4 : -1e4);
  }
  double phi() const { return std::atan2(py, px); }
  double m() const {
    double m2 = e * e - px * px - py * py - pz * pz;
    return m2 > 0 ? std::sqrt(m2) : 0.;
  }
};

// One visible final-state particle; charge3 = 3 x electric charge.
struct Part {
  P4 p;
  int charge3, id;
};

// Truth objects. kind: 0 hadronic V, 1 leptonic V, 2 hard photon, 3 top, 4 other hard parton.
// V: d1 = fermion (pdgId > 0), d2 = antifermion; top: d1 = b, d2 = W; otherwise ids 0.
struct Truth {
  std::vector<int> id, kind, d1Id, d2Id;
  std::vector<float> pt, eta, phi, m, d1Pt, d1Eta, d1Phi, d1M, d2Pt, d2Eta, d2Phi, d2M;
  void clear() {
    for (auto *v : {&id, &kind, &d1Id, &d2Id}) v->clear();
    for (auto *v : {&pt, &eta, &phi, &m, &d1Pt, &d1Eta, &d1Phi, &d1M, &d2Pt, &d2Eta, &d2Phi, &d2M}) v->clear();
  }
  void add(int pid, int k, const P4 &b, int id1, const P4 &p1, int id2, const P4 &p2) {
    id.push_back(pid);
    kind.push_back(k);
    pt.push_back(b.pt()), eta.push_back(b.eta()), phi.push_back(b.phi()), m.push_back(b.m());
    d1Id.push_back(id1), d2Id.push_back(id2);
    if (id1 == 0 && id2 == 0) {  // no decay pair: zeros
      for (auto *v : {&d1Pt, &d1Eta, &d1Phi, &d1M, &d2Pt, &d2Eta, &d2Phi, &d2M}) v->push_back(0.f);
      return;
    }
    d1Pt.push_back(p1.pt()), d1Eta.push_back(p1.eta()), d1Phi.push_back(p1.phi()), d1M.push_back(p1.m());
    d2Pt.push_back(p2.pt()), d2Eta.push_back(p2.eta()), d2Phi.push_back(p2.phi()), d2M.push_back(p2.m());
  }
};

struct Jets {
  std::vector<float> pt, eta, phi, m, sdPt, sdEta, sdPhi, sdM, wtaEta, wtaPhi;
  std::vector<int> nConst;
  std::vector<float> cPt, cEta, cPhi, cE;  // constituents, flattened in jet order
  std::vector<int> cCharge3, cId, cInSD;
  void clear() {
    for (auto *v : {&pt, &eta, &phi, &m, &cPt, &cEta, &cPhi, &cE, &sdPt, &sdEta, &sdPhi, &sdM, &wtaEta, &wtaPhi})
      v->clear();
    for (auto *v : {&nConst, &cCharge3, &cId, &cInSD}) v->clear();
  }
};

inline void book(TTree &tree, Truth &t, Jets &j) {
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
}

// Clusters the visible final-state particles and fills the leading jets (pT > 150 GeV, |eta| < 3, at most 4).
inline void fillJets(const std::vector<Part> &parts, Jets &j) {
  const double jetPtMin = 150., jetAbsEtaMax = 3.0, R = 0.8;
  const size_t maxJets = 4;
  static const fastjet::JetDefinition jetDef(fastjet::antikt_algorithm, R);
  static const fastjet::JetDefinition wtaDef(fastjet::cambridge_algorithm, fastjet::JetDefinition::max_allowable_R,
                                             fastjet::WTA_pt_scheme);
  static const fastjet::contrib::SoftDrop softDrop(0.0, 0.1, R);
  std::vector<fastjet::PseudoJet> inputs;
  for (size_t i = 0; i < parts.size(); ++i) {
    fastjet::PseudoJet pj(parts[i].p.px, parts[i].p.py, parts[i].p.pz, parts[i].p.e);
    pj.set_user_index(i);
    inputs.push_back(pj);
  }
  fastjet::ClusterSequence cs(inputs, jetDef);
  for (const auto &jet : fastjet::sorted_by_pt(cs.inclusive_jets(jetPtMin))) {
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
      const Part &p = parts[c.user_index()];
      j.cPt.push_back(p.p.pt());
      j.cEta.push_back(p.p.eta());
      j.cPhi.push_back(p.p.phi());
      j.cE.push_back(p.p.e);
      j.cCharge3.push_back(p.charge3);
      j.cId.push_back(p.id);
      j.cInSD.push_back(inSD.count(c.user_index()));
    }
  }
}

}  // namespace vpol

#endif
