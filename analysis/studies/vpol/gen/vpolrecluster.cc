// Makes the generator-level ntuple of the record chain (vpolntuple.h: truth bosons and tops, AK8 jets with
// constituents and subjet labels, all visible particles, B hadrons, AK4 jets) from a particle-level file of the shower
// production (vpolshower.h), so that slim_records.py and vpolio.py read it unchanged. The particles are unpacked with
// MiniAOD's rule (vpolshower.h unpack); the truth is level (ii) of the file. Extra branches: lheChunk, lheIndex,
// lheGroup, lheCopyK, lheCopyM, momImbalance. The event weight 'weight' is the LHE event weight (lheWeight, the
// same in every program; Herwig normalises its own), Meta weightSum their sum and eventWeights = 1 (records.weights).
// Environment: LCG_109 view (build.sh).
// Usage: vpolrecluster --in <shower.root> --out <ntuple.root> [--source packed|raw] [--step S]
// --source raw: the Raw tree (double precision, files written with --raw) instead of the packed particles; with
// --step S as well, eta and phi rounded to multiples of S and pT and mass packed as nominal (the step scan of the
// format validation).
#include <algorithm>
#include <cmath>
#include <iostream>
#include <string>
#include <vector>

#include "Pythia8/Pythia.h"
#include "TTreeReader.h"
#include "TTreeReaderArray.h"
#include "TTreeReaderValue.h"
#include "vpolntuple.h"
#include "vpolshower.h"

namespace sh = vpol::shower;

namespace {

vpol::P4 ptEtaPhiM(double pt, double eta, double phi, double m) {
  double px = pt * std::cos(phi), py = pt * std::sin(phi), pz = pt * std::sinh(eta);
  return {px, py, pz, std::sqrt(px * px + py * py + pz * pz + m * m)};
}

vpol::P4 cart(double px, double py, double pz, double m) {
  return {px, py, pz, std::sqrt(px * px + py * py + pz * pz + m * m)};
}

bool visible(int id) {
  int a = std::abs(id);
  return a != 12 && a != 14 && a != 16;
}

}  // namespace

int main(int argc, char **argv) {
  sh::Args a(argc, argv, {}, {"in", "out", "source", "step"});
  const std::string in = a.get("in"), out = a.get("out"), source = a.get("source", "packed");
  const double step = std::atof(a.get("step", "0").c_str());
  if (in.empty() || out.empty() || (source != "packed" && source != "raw") || (step > 0 && source != "raw")) {
    std::cerr << "usage: vpolrecluster --in <shower.root> --out <ntuple.root> [--source packed|raw] [--step S]\n";
    return 1;
  }
  Pythia8::Pythia pdt("", false);  // particle data only (charges)
  TFile fin(in.c_str());
  TTreeReader r("Events", &fin);
  TTreeReaderValue<int> chunk(r, "lheChunk"), index(r, "lheIndex");
  TTreeReaderValue<short> copyK(r, "lheCopyK"), copyM(r, "lheCopyM");
  TTreeReaderValue<int> group(r, "lheGroup");
  TTreeReaderValue<float> lheWeight(r, "lheWeight"), momImb(r, "momImbalance");
  TTreeReaderArray<float> psw(r, "PSWeight");
  TTreeReaderArray<unsigned short> pt(r, "Part_pt"), mass(r, "Part_mass");
  TTreeReaderArray<short> eta(r, "Part_eta"), phi(r, "Part_phi");
  TTreeReaderArray<int> pid(r, "Part_pdgId"), fid(r, "Fwd_pdgId");
  TTreeReaderArray<float> fpx(r, "Fwd_px"), fpy(r, "Fwd_py"), fpz(r, "Fwd_pz"), fm(r, "Fwd_mass");
  TTreeReaderArray<int> tid(r, "Truth_pdgId"), bid(r, "BHad_pdgId"), hid(r, "Hard_pdgId");
  TTreeReaderArray<short> role(r, "Truth_role"), side(r, "Truth_top");
  TTreeReaderArray<float> tpx(r, "Truth_px"), tpy(r, "Truth_py"), tpz(r, "Truth_pz"), tm(r, "Truth_mass");
  TTreeReaderArray<float> bpx(r, "BHad_px"), bpy(r, "BHad_py"), bpz(r, "BHad_pz"), bm(r, "BHad_mass");
  TTree *rawTree = source == "raw" ? fin.Get<TTree>("Raw") : nullptr;
  if (source == "raw" && !rawTree) {
    std::cerr << "vpolrecluster: no Raw tree in " << in << "\n";
    return 2;
  }
  TTreeReader rr(rawTree);
  TTreeReaderArray<double> rpx(rr, "Raw_px"), rpy(rr, "Raw_py"), rpz(rr, "Raw_pz"), rm(rr, "Raw_mass");
  TTreeReaderArray<int> rid(rr, "Raw_pdgId");

  TFile fout(out.c_str(), "RECREATE");
  TTree tree("Events", "Vpol generator-level ntuple (vpolrecluster)");
  float weight = 0, imbalance = 0;
  int lheChunk = 0, lheIndex = 0, lheGroup = 0, lheCopyK = 0, lheCopyM = 1;
  std::vector<float> psWeight;
  vpol::Truth t;
  vpol::Jets j;
  vpol::Event v;
  vpol::Jets4 j4;
  tree.Branch("weight", &weight);
  tree.Branch("PSWeight", &psWeight);
  tree.Branch("lheChunk", &lheChunk);
  tree.Branch("lheIndex", &lheIndex);
  tree.Branch("lheGroup", &lheGroup);
  tree.Branch("lheCopyK", &lheCopyK);
  tree.Branch("lheCopyM", &lheCopyM);
  tree.Branch("momImbalance", &imbalance);
  vpol::book(tree, t, j);
  vpol::bookEvent(tree, v, j4);
  long n = 0;
  double sumLhe = 0;
  while (r.Next()) {
    if (rawTree && !rr.Next()) {
      std::cerr << "vpolrecluster: Raw tree shorter than Events\n";
      return 2;
    }
    weight = *lheWeight, imbalance = *momImb, lheChunk = *chunk, lheIndex = *index;
    lheGroup = *group, lheCopyK = *copyK, lheCopyM = *copyM;
    psWeight.assign(psw.begin(), psw.end());
    t.clear(), j.clear(), j4.clear(), v.clear();
    // truth: the tops (d1 = b, d2 = W at the decay), then the W bosons (last copy, fermion first), each in the order
    // of their lines in the hard process (as the earlier vpolgen)
    struct Entry {
      long order;
      int id, kind, id1, id2;
      vpol::P4 p, p1, p2;
    };
    std::vector<Entry> entries;
    auto line = [&](int id) {
      for (size_t k = 0; k < hid.GetSize(); ++k)
        if (hid[k] == id) return long(k);
      return long(hid.GetSize());
    };
    auto P = [&](int k) { return cart(tpx[k], tpy[k], tpz[k], tm[k]); };
    for (int s = 0; s < 2; ++s) {
      int iT = -1, iB = -1, iW = -1, iWl = -1, iF = -1, iFb = -1;
      for (size_t k = 0; k < tid.GetSize(); ++k) {
        if (side[k] != s) continue;
        switch (role[k]) {
          case sh::TOP: iT = k; break;
          case sh::B_DECAY: iB = k; break;
          case sh::W_DECAY: iW = k; break;
          case sh::W_LAST: iWl = k; break;
          case sh::FERMION: iF = k; break;
          case sh::ANTIFERMION: iFb = k; break;
          default: break;
        }
      }
      if (iT >= 0 && iB >= 0 && iW >= 0)
        entries.push_back({line(tid[iT]), tid[iT], 3, tid[iB], tid[iW], P(iT), P(iB), P(iW)});
      if (iWl >= 0 && iF >= 0 && iFb >= 0)
        entries.push_back({1000 + line(tid[iWl]), tid[iWl], std::abs(tid[iF]) <= 5 ? 0 : 1, tid[iF], tid[iFb], P(iWl), P(iF),
                           P(iFb)});
    }
    std::stable_sort(entries.begin(), entries.end(), [](const Entry &x, const Entry &y) { return x.order < y.order; });
    for (const auto &e : entries) t.add(e.id, e.kind, e.p, e.id1, e.p1, e.id2, e.p2);
    std::vector<vpol::Part> parts;
    auto add = [&](const vpol::P4 &p, int id) {
      if (visible(id)) parts.push_back({p, pdt.particleData.chargeType(id), id});
    };
    if (source == "packed") {
      for (size_t k = 0; k < pt.GetSize(); ++k) {
        sh::Unpacked u = sh::unpack(pt[k], eta[k], phi[k], mass[k]);
        add(ptEtaPhiM(u.pt, u.eta, u.phi, u.m), pid[k]);
      }
      for (size_t k = 0; k < fpx.GetSize(); ++k) add(cart(fpx[k], fpy[k], fpz[k], fm[k]), fid[k]);
    } else {
      for (size_t k = 0; k < rpx.GetSize(); ++k) {
        if (step <= 0) {
          add(cart(rpx[k], rpy[k], rpz[k], rm[k]), rid[k]);
          continue;
        }
        double ptk = std::hypot(rpx[k], rpy[k]), etak = ptk > 0 ? std::asinh(rpz[k] / ptk) : 1e9;
        if (!sh::packable(etak)) {
          add(cart(rpx[k], rpy[k], rpz[k], rm[k]), rid[k]);
          continue;
        }
        double phik = std::atan2(rpy[k], rpx[k]);
        add(ptEtaPhiM(sh::float16to32(sh::packPt(ptk)), std::round(etak / step) * step,
                      std::round(phik / step) * step, sh::float16to32(sh::packMass(rm[k]))),
            rid[k]);
      }
    }
    vpol::fillJets(parts, j);
    vpol::fillEvent(parts, vpol::fillAK4(parts, t, j4), v);
    for (size_t k = 0; k < bid.GetSize(); ++k) v.addB(cart(bpx[k], bpy[k], bpz[k], bm[k]));
    tree.Fill();
    ++n;
    sumLhe += weight;
  }
  // per-file metadata of the record chain, summed over the input's Meta entries (one per generator segment)
  double sigma = 0, sigmaErr = 0, sumW = 0;
  long nEv = 0;
  std::vector<std::string> names, *pn = nullptr;
  TTree *mi = fin.Get<TTree>("Meta");
  double s1 = 0, s2 = 0;
  long ne = 0;
  mi->SetBranchAddress("sigmaGen_mb", &s1);
  mi->SetBranchAddress("sigmaErr_mb", &s2);
  mi->SetBranchAddress("nEvents", &ne);
  mi->SetBranchAddress("psWeightNames", &pn);
  for (Long64_t k = 0; k < mi->GetEntries(); ++k) {
    mi->GetEntry(k);
    sigma += s1 * ne, sigmaErr += s2 * s2 * ne * ne, nEv += ne;
    if (k == 0 && pn) names = *pn;
  }
  sigma = nEv ? sigma / nEv : 0, sigmaErr = nEv ? std::sqrt(sigmaErr) / nEv : 0;
  if (nEv != n) {
    std::cerr << "vpolrecluster: Meta counts " << nEv << " events, Events has " << n << "\n";
    return 2;
  }
  fout.cd();
  tree.Write();
  TTree meta("Meta", "run information");
  meta.Branch("sigmaGen_mb", &sigma);
  meta.Branch("sigmaErr_mb", &sigmaErr);
  sumW = sumLhe;
  int eventWeights = 1;
  meta.Branch("weightSum", &sumW);
  meta.Branch("eventWeights", &eventWeights);
  meta.Branch("nEvents", &nEv);
  meta.Branch("psWeightNames", &names);
  meta.Fill();
  meta.Write();
  fout.Close();
  std::cout << "vpolrecluster: " << n << " events from " << in << " (" << source << ") to " << out << "\n";
  return 0;
}
