// Known-answer tests of vpolshower.h: MiniAOD's float16 rounding (half up, no carry at mantissa 1023, against IEEE's
// half to even), the eta and phi packing and the forward list, MiniAOD's unpack, the LHE reader and matcher, the
// writer round trip and the time limit. Build and run: bash build.sh [dir] test.
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <thread>

#include "TTreeReader.h"
#include "TTreeReaderArray.h"
#include "TTreeReaderValue.h"
#include "vpolshower.h"

namespace sh = vpol::shower;

namespace {

void testHalf() {
  assert(sh::float32to16round(1.0f) == 0x3C00);
  assert(sh::float32to16round(0.5f) == 0x3800);
  assert(sh::float32to16round(65504.f) == 0x7BFF);
  assert(sh::float32to16round(-2.0f) == 0xC000);
  assert(sh::float32to16round(std::ldexp(1.0f, -14)) == 0x0400);  // smallest normal half
  // exactly half way between 1 and 1 + 2^-10: MiniAOD rounds up (IEEE: to even, 0x3C00)
  assert(sh::float32to16round(1.00048828125f) == 0x3C01);
  // 2 - 2^-11 lies half way below 2: no carry out of mantissa 1023 (IEEE gives 0x4000 = 2)
  assert(sh::float32to16round(1.99951171875f) == 0x3FFF);
  assert(sh::float16to32(0x3C00) == 1.0f);
  assert(sh::float16to32(0x0001) == std::ldexp(1.0f, -24));
  assert(sh::float16to32(0x7BFF) == 65504.f);
  assert(sh::packPt(1e6) == 0x7BFF);  // clipped at the largest half, as MiniAOD
}

void testAngles() {
  assert(sh::packEta(6.0) == 32767 && sh::packEta(-6.0) == -32767);
  assert(sh::packEta(2.5) == 13653);
  assert(sh::packPhi(M_PI) == 32169 && sh::packPhi(-1.0) == -10240);
  assert(sh::packable(6.00009) && !sh::packable(6.0001) && !sh::packable(-7.0));
  // unpack: the phi shift of MiniAOD, 0.1 pT (pT < 1) with the sign of the parity of int(10 pT)
  uint16_t p05 = sh::packPt(0.05), p15 = sh::packPt(0.15);
  double s05 = 0.1 * sh::float16to32(p05) * 3.2 / 32767, s15 = 0.1 * sh::float16to32(p15) * 3.2 / 32767;
  assert(std::abs(sh::unpack(p05, 0, 0, 0).phi - s05) < 1e-15);
  assert(std::abs(sh::unpack(p15, 0, 0, 0).phi + s15) < 1e-15);
  assert(sh::unpack(sh::packPt(50.), 13653, 0, 0).eta == float(13653 * 6.0f / 32767));
}

const char *LHE = R"(<LesHouchesEvents version="3.0">
<init>
2212 2212 6.8e3 6.8e3 0 0 0 0 -4 1
1.0 0.1 1.0 1
</init>
<event>
4 1 +2.5e+00 2.0e+02 7.5e-03 1.12e-01
21 -1 0 0 501 502 0.0 0.0 300.0 300.0 0.0 0. 1.
21 -1 0 0 502 503 0.0 0.0 -300.0 300.0 0.0 0. 1.
6 1 1 2 501 0 10.0 20.0 30.0 200.0 172.5 0. 1.
-6 1 1 2 0 503 -10.0 -20.0 -30.0 200.0 172.5 0. 1.
</event>
<event>
4 1 -1.5e+00 2.0e+02 7.5e-03 1.12e-01
21 -1 0 0 501 502 0.0 0.0 300.0 300.0 0.0 0. 1.
21 -1 0 0 502 503 0.0 0.0 -300.0 300.0 0.0 0. 1.
6 1 1 2 501 0 11.0 22.0 33.0 200.0 172.5 0. 1.
-6 1 1 2 0 503 -11.0 -22.0 -33.0 200.0 172.5 0. 1.
<event num> 1200345 </event num>
#lheid 12 345 344 2 3
#vibegraph copy 2 of 3
</event>
</LesHouchesEvents>
)";

void testLhe(const std::string &dir) {
  std::string path = dir + "/test_vpolshower.lhe.gz";
  gzFile f = gzopen(path.c_str(), "wb");
  gzputs(f, LHE);
  gzclose(f);
  sh::LheReader r(path, 7);
  sh::LheEvent ev;
  assert(r.next(ev) && ev.parts.size() == 4 && ev.chunk == 7 && ev.filePos == 0 && ev.weight == 2.5);
  assert(ev.parts[2].id == 6 && ev.parts[2].mother1 == 0 && ev.parts[0].mother1 == -1 && ev.parts[3].pz == -30.0);
  assert(!ev.idFromFile && ev.index == 0);
  assert(r.next(ev) && ev.filePos == 1 && ev.weight == -1.5 && !r.next(ev));
  assert(ev.idFromFile && ev.chunk == 12 && ev.index == 345 && ev.group == 344 && ev.copyK == 2 && ev.copyM == 3);
  sh::LheMatcher m(path, 7);
  double t[3] = {11.0, 22.0, 33.0}, tb[3] = {-11.0, -22.0, -33.0};
  const sh::LheEvent *e = m.match(t, tb);
  assert(e && e->filePos == 1 && m.passed() == 1 && e->index == 345 && !m.match(t, tb));
  std::remove(path.c_str());
}

void testWriter(const std::string &dir) {
  std::string path = dir + "/test_vpolshower.root";
  sh::LheEvent l;
  l.chunk = 3, l.index = 42, l.weight = 0.5;
  l.parts.push_back({6, 2, -1, 1., 2., 3., 200., 172.5});
  {
    sh::Writer w(path, false, true);
    sh::EventData d;
    d.lhe = &l;
    sh::Particle central{3.0, 4.0, 0.0, 5.0, 0.0, 22}, fwd{0.01, 0.0, 300.0, 300.0, 0.0, 2112}, displaced = central;
    displaced.id = 211, displaced.m = 0.13957, displaced.vx = 0.5, displaced.flags = sh::FROM_B, displaced.string = 4;
    d.parts = {central, fwd, displaced};
    d.truth.push_back({24, sh::W_LAST, 0, 1., 2., 3., 90.});
    w.fillRaw(d.parts);
    w.fill(d);
    sh::MetaData m;
    m.program = "test", m.settingsText = "a = 1\n";
    w.close(m);
  }
  TFile f(path.c_str());
  TTreeReader r("Events", &f);
  TTreeReaderValue<int> chunk(r, "lheChunk"), index(r, "lheIndex"), nPart(r, "nPart"), nFwd(r, "nFwd"), nVtx(r, "nVtx");
  TTreeReaderArray<unsigned short> pt(r, "Part_pt");
  TTreeReaderArray<int> id(r, "Part_pdgId"), fid(r, "Fwd_pdgId"), vidx(r, "Vtx_idx");
  TTreeReaderArray<unsigned char> flags(r, "Part_flags");
  TTreeReaderArray<float> fpz(r, "Fwd_pz"), vx(r, "Vtx_x");
  TTreeReaderArray<short> role(r, "Truth_role");
  assert(r.Next());
  assert(*chunk == 3 && *index == 42 && *nPart == 2 && *nFwd == 1 && *nVtx == 1);
  assert(pt[0] == sh::packPt(5.0) && id[0] == 22 && id[1] == 211 && fid[0] == 2112 && fpz[0] == 300.f);
  assert(vidx[0] == 1 && vx[0] == 0.5f && flags[1] == (sh::FROM_B | sh::HAS_VERTEX) && flags[0] == 0);
  assert(role[0] == sh::W_LAST && !r.Next());
  TTree *raw = f.Get<TTree>("Raw"), *meta = f.Get<TTree>("Meta");
  assert(raw && raw->GetEntries() == 1 && meta && meta->GetEntries() == 1);
  std::remove(path.c_str());
}

void testWatchdog() {
  std::atomic<int> fired{0};
  {
    sh::Watchdog w(0.3, 0.3, [&] { fired = 1; });
    for (int k = 0; k < 5; ++k) {  // kicked every 0.1 s: never fires
      std::this_thread::sleep_for(std::chrono::milliseconds(100));
      w.kick();
    }
    assert(fired == 0);
    std::this_thread::sleep_for(std::chrono::milliseconds(800));
    assert(fired == 1);
  }
}

void testEventSeed() {
  assert(sh::eventSeed(0, 0, 0) == 1);
  assert(sh::eventSeed(3, 12, 0) == 300013);
  assert(sh::eventSeed(99, 99999, 89) == 900000000);  // the largest: Pythia's upper limit
  for (auto bad : {std::array<long, 3>{100, 0, 0}, {0, 100000, 0}, {0, 0, 90}, {0, 0, -1}, {-1, 0, 0}}) {
    bool threw = false;
    try {
      sh::eventSeed(bad[0], bad[1], bad[2]);
    } catch (const std::runtime_error &) {
      threw = true;
    }
    assert(threw);
  }
}

}  // namespace

int main(int argc, char **argv) {
  std::string dir = argc > 1 ? argv[1] : ".";
  testEventSeed();
  testHalf();
  testAngles();
  testLhe(dir);
  testWriter(dir);
  testWatchdog();
  std::cout << "test_vpolshower: all passed\n";
  return 0;
}
