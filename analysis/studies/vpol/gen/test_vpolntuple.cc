// Tests of vpolntuple.h: B-hadron identification, the removal of the prompt lepton from the AK4 inputs, and the
// exclusive-kT subjet labels of the AK8 constituents. Build and run: bash build.sh test.
#include <cassert>
#include <cmath>
#include <iostream>
#include <set>

#include "vpolntuple.h"

namespace {

vpol::P4 ptEtaPhi(double pt, double eta, double phi, double m = 0) {
  double px = pt * std::cos(phi), py = pt * std::sin(phi), pz = pt * std::sinh(eta);
  return {px, py, pz, std::sqrt(px * px + py * py + pz * pz + m * m)};
}

void testBHadron() {
  for (int id : {511, -521, 531, 541, 5122, -5232, 10511, 5332})
    assert(vpol::isBHadron(id));
  for (int id : {5, -5, 5101, 5503, 553, 10551, 100553, 21, 411, 4122, 211, 22, 2212})
    assert(!vpol::isBHadron(id));
}

void testAK4LeptonRemoval() {
  vpol::Truth t;
  vpol::P4 W = ptEtaPhi(100, 0, 0, 80.4), mu = ptEtaPhi(50, 0.0, 0.0), nu = ptEtaPhi(50, 0.0, 0.5);
  t.add(-24, 1, W, 13, mu, -14, nu);
  std::vector<vpol::Part> parts = {
      {ptEtaPhi(45, 0.2, 0.0), -3, 13},     // the prompt muon after radiation, 0.2 from the truth direction
      {ptEtaPhi(5, 0.25, 0.0), 0, 22},      // its photon, 0.05 from it
      {ptEtaPhi(30, 0.0, 2.0), 3, 211},     // a hadron elsewhere
      {ptEtaPhi(25, 0.1, 2.05), 0, 22},     // a photon in the hadron's jet (not near the lepton)
      {ptEtaPhi(3, 0.05, 0.0), 3, 211}};    // a hadron closer to the truth lepton than the muon: not the lepton
  vpol::Jets4 j4;
  std::vector<bool> drop = vpol::fillAK4(parts, t, j4);
  assert(drop[0] && drop[1] && !drop[2] && !drop[3] && !drop[4]);
  assert(j4.pt.size() == 1);
  assert(std::abs(j4.phi[0] - 2.0) < 0.1 && j4.pt[0] > 50);
}

void testSubjetLabels() {
  // three well-separated prongs inside one AK8 jet: the 3-subjet labels follow the prongs
  std::vector<vpol::Part> parts;
  double prong[3][2] = {{0.0, 0.0}, {0.35, 0.1}, {-0.1, 0.4}};
  for (int p = 0; p < 3; ++p)
    for (int k = 0; k < 4; ++k)
      parts.push_back({ptEtaPhi(60 + 5 * k, prong[p][0] + 0.01 * k, prong[p][1] - 0.01 * k), 0, 22});
  vpol::Jets j;
  vpol::fillJets(parts, j);
  assert(j.pt.size() == 1 && j.cSub3.size() == 12 && j.cSub2.size() == 12);
  std::set<std::pair<int, int>> pairs;   // (prong, label): a bijection iff 3 pairs with 3 distinct labels
  std::set<int> labels;
  for (size_t c = 0; c < j.cSub3.size(); ++c) {
    // constituents are stored in pT order; recover the prong from the eta/phi of the stored constituent
    int p = -1;
    for (int q = 0; q < 3; ++q)
      if (std::hypot(j.cEta[c] - prong[q][0], j.cPhi[c] - prong[q][1]) < 0.06) p = q;
    assert(p >= 0);
    pairs.insert({p, j.cSub3[c]});
    labels.insert(j.cSub3[c]);
  }
  assert(pairs.size() == 3 && labels.size() == 3);
  for (int l : j.cSub2) assert(l == 0 || l == 1);
}

}  // namespace

int main() {
  testBHadron();
  testAK4LeptonRemoval();
  testSubjetLabels();
  std::cout << "test_vpolntuple: OK\n";
  return 0;
}
