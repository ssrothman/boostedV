// Particle-level output of the shower production (plan Vpol_shower_production_plan.md 4.3), shared by vpolgen
// (Pythia, Vincia) and vpolhepmc (Herwig via HepMC): the MiniAOD packing of the particles, the LHE reader that gives
// each shower event its hard process and LHE event id, the ROOT writer of the schema below, and a per-event time limit.
// Schema (TTree "Events", NanoAOD-style counters; per-file TTree "Meta"): planning/shower_production/pilot_shower.md.
// Reader: analysis/studies/vpol/showerio.py.
#ifndef VPOLSHOWER_H
#define VPOLSHOWER_H

#include <zlib.h>
#include <unistd.h>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <functional>
#include <limits>
#include <mutex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

#include "TFile.h"
#include "TTree.h"

namespace vpol {
namespace shower {

constexpr int SCHEMA_VERSION = 2;  // 2: Meta conventions, weightSumDefinition, labelDefinition
constexpr double VTX_MIN_MM = 1e-3;     // production vertices farther than this from the origin are stored
constexpr double MOM_FLAG_GEV = 1.0;    // momentum-conservation flag: |sum final - sum beams| above this in any component

// ---- MiniAOD packing, to the bit. Tables: CMSSW DataFormats/Math/src/libminifloat.cc:20-82 (filltables);
// float32to16round and float16to32: DataFormats/Math/interface/libminifloat.h:13-36; pack: DataFormats/PatCandidates/
// src/PackedCandidate.cc:17-22; unpack: same file, 60-70 (CMSSW_15_0_22).
struct HalfTables {
  uint32_t mantissa[2048], exponent[64];
  uint16_t offset[64], base[512];
  uint8_t shift[512];
  HalfTables() {
    mantissa[0] = 0;
    for (unsigned i = 1; i <= 1023; ++i) {
      unsigned m = i << 13, e = 0;
      while (!(m & 0x00800000)) {
        e -= 0x00800000;
        m <<= 1;
      }
      m &= ~0x00800000;
      e += 0x38800000;
      mantissa[i] = m | e;
    }
    for (unsigned i = 1024; i <= 2047; ++i) mantissa[i] = 0x38000000 + ((i - 1024) << 13);
    exponent[0] = 0;
    for (unsigned i = 1; i <= 30; ++i) exponent[i] = i << 23;
    exponent[31] = 0x47800000;
    exponent[32] = 0x80000000u;
    for (unsigned i = 33; i <= 62; ++i) exponent[i] = 0x80000000u | ((i - 32) << 23);
    exponent[63] = 0xC7800000;
    for (unsigned i = 0; i <= 63; ++i) offset[i] = (i == 0 || i == 32) ? 0 : 1024;
    for (unsigned i = 0; i < 256; ++i) {
      int e = int(i) - 127;
      if (e < -24) {
        base[i] = 0x0000, base[i | 0x100] = 0x8000, shift[i] = 24, shift[i | 0x100] = 24;
      } else if (e < -14) {
        base[i] = 0x0400 >> (-e - 14), base[i | 0x100] = (0x0400 >> (-e - 14)) | 0x8000;
        shift[i] = -e - 1, shift[i | 0x100] = -e - 1;
      } else if (e <= 15) {
        base[i] = (e + 15) << 10, base[i | 0x100] = ((e + 15) << 10) | 0x8000, shift[i] = 13, shift[i | 0x100] = 13;
      } else if (e < 128) {
        base[i] = 0x7C00, base[i | 0x100] = 0xFC00, shift[i] = 24, shift[i | 0x100] = 24;
      } else {
        base[i] = 0x7C00, base[i | 0x100] = 0xFC00, shift[i] = 13, shift[i | 0x100] = 13;
      }
    }
  }
};

inline const HalfTables &tables() {
  static const HalfTables t;
  return t;
}

inline uint32_t bits(float x) {
  uint32_t i;
  std::memcpy(&i, &x, 4);
  return i;
}

inline float fromBits(uint32_t i) {
  float x;
  std::memcpy(&x, &i, 4);
  return x;
}

// Half up on the float32 mantissa, without the carry at mantissa 1023 (MiniFloatConverter::float32to16round).
inline uint16_t float32to16round(float x) {
  const HalfTables &t = tables();
  uint32_t i32 = bits(x);
  uint8_t sh = t.shift[(i32 >> 23) & 0x1ff];
  if (sh == 13) {
    uint16_t base2 = (i32 & 0x007fffff) >> 12;
    uint16_t b = base2 >> 1;
    if (((base2 & 1) != 0) && (b < 1023)) b++;
    return t.base[(i32 >> 23) & 0x1ff] + b;
  }
  return t.base[(i32 >> 23) & 0x1ff] + ((i32 & 0x007fffff) >> sh);
}

inline float float16to32(uint16_t h) {
  const HalfTables &t = tables();
  return fromBits(t.mantissa[t.offset[h >> 10] + (h & 0x3ff)] + t.exponent[h >> 10]);
}

constexpr float FLOAT16_MAX = 65504.f;  // MiniFloatConverter::max(), bits 0x477fe000
constexpr int16_t I16MAX = std::numeric_limits<int16_t>::max();

inline uint16_t packPt(double pt) { return float32to16round(std::min<float>(pt, FLOAT16_MAX)); }
inline uint16_t packMass(double m) { return float32to16round(float(m)); }
inline int16_t packEta(double eta) { return int16_t(std::round(eta / 6.0f * I16MAX)); }
inline int16_t packPhi(double phi) { return int16_t(std::round(phi / 3.2f * I16MAX)); }
// Particles whose eta does not fit the int16 range go to the unpacked forward list.
inline bool packable(double eta) { return std::isfinite(eta) && std::abs(std::round(eta / 6.0 * I16MAX)) <= I16MAX; }

struct Unpacked {
  double pt, eta, phi, m;
};

// MiniAOD's unpack, including its deterministic phi shift that breaks degenerate angular separations.
inline Unpacked unpack(uint16_t pt16, int16_t eta16, int16_t phi16, uint16_t m16) {
  float pt = float16to32(pt16);
  double shift = (pt < 1. ? 0.1 * pt : 0.1 / pt);
  double sign = ((int(pt * 10) % 2 == 0) ? 1 : -1);
  double phi = int16_t(phi16) * 3.2f / I16MAX + sign * shift * 3.2 / I16MAX;
  float eta = int16_t(eta16) * 6.0f / I16MAX;
  return {pt, eta, phi, float16to32(m16)};
}

// ---- flags, roles and labels
enum Flag : uint8_t { FROM_B = 1, FROM_C = 2, FROM_TAU = 4, HAS_VERTEX = 8 };
// Truth level (ii) roles; Truth_top: 0 the top (pdgId 6), 1 the antitop.
enum Role : uint8_t { TOP = 0, W_LAST = 1, B_DECAY = 2, W_DECAY = 3, FERMION = 4, ANTIFERMION = 5, B_LAST = 6 };
// Parton-system bits of a particle: the OR over the partons of its string or cluster (a hadron), or its own (else).
enum System : uint8_t { SYS_HADW = 1, SYS_LEPW = 2, SYS_BTOP = 4, SYS_TOP = 8, SYS_ISR = 16, SYS_MPI = 32,
                        SYS_REMNANT = 64, SYS_OTHER = 128 };

inline bool isCHadron(int pid) {
  int a = std::abs(pid) % 100000;
  if (std::abs(pid) < 100 || (a / 10) % 10 == 0) return false;
  return (a / 100) % 10 == 4 || (a / 1000) % 10 == 4;
}

// ---- LHE input: the hard process of each shower event and its id, read from the LHE file, never counted.
struct LheParticle {
  int id, status, mother1;  // mother1: index in the event (-1 for none)
  double px, py, pz, e, m;
};

struct LheEvent {
  long filePos = -1;  // ordinal of the event in its file
  long chunk = -1, index = -1, group = -1, copyK = 0, copyM = 1;
  bool idFromFile = false;
  double weight = 0;
  std::vector<LheParticle> parts;
};

class LheReader {
 public:
  LheReader(const std::string &path, long chunk) : chunk_(chunk) {
    f_ = gzopen(path.c_str(), "rb");
    if (!f_) throw std::runtime_error("cannot open " + path);
  }
  ~LheReader() {
    if (f_) gzclose(f_);
  }
  // Next <event> block; false at the end of the file.
  bool next(LheEvent &ev) {
    std::string line;
    bool found = false;
    while (!found && getline(line)) {
      size_t s = line.find_first_not_of(" \t");
      found = s != std::string::npos && line.compare(s, 6, "<event") == 0;
    }
    if (!found) return false;
    std::vector<std::string> block;
    while (getline(line) && line.find("</event>") == std::string::npos) block.push_back(line);
    ev = LheEvent();
    ev.filePos = ++pos_;
    ev.chunk = chunk_;
    ev.index = ev.filePos;
    size_t k = 0;
    while (k < block.size() && (block[k].find_first_not_of(" \t") == std::string::npos)) ++k;
    if (k == block.size()) throw std::runtime_error("empty LHE event");
    std::istringstream head(block[k]);
    int nup, idprup;
    head >> nup >> idprup >> ev.weight;
    for (int i = 0; i < nup; ++i) {
      std::istringstream s(block[k + 1 + i]);
      LheParticle p;
      int m2, c1, c2;
      s >> p.id >> p.status >> p.mother1 >> m2 >> c1 >> c2 >> p.px >> p.py >> p.pz >> p.e >> p.m;
      p.mother1 -= 1;
      ev.parts.push_back(p);
    }
    for (size_t j = k + 1 + nup; j < block.size(); ++j) parseId(block[j], ev);
    return true;
  }
  long position() const { return pos_; }

 private:
  // The id line of the LHE pass (lheChain.py): "#lheid C I G K M" (chunk, index, first index of the copy group, copy
  // number, copies). Files without it keep the ordinal in the file as index (idFromFile false).
  static void parseId(const std::string &line, LheEvent &ev) {
    size_t s = line.find("#lheid");
    if (s == std::string::npos) return;
    std::istringstream in(line.substr(s + 6));
    long c, i, g, k, m;
    if (!(in >> c >> i >> g >> k >> m)) throw std::runtime_error("malformed #lheid line: " + line);
    ev.chunk = c, ev.index = i, ev.group = g, ev.copyK = k, ev.copyM = m, ev.idFromFile = true;
  }
  bool getline(std::string &out) {
    out.clear();
    char buf[4096];
    while (gzgets(f_, buf, sizeof buf)) {
      out += buf;
      if (!out.empty() && out.back() == '\n') {
        out.pop_back();
        return true;
      }
    }
    return !out.empty();
  }
  gzFile f_ = nullptr;
  long chunk_, pos_ = -1;
};

// Pairs each shower event with its LHE event by the 3-momenta of the hard-process tops (unchanged by every program's
// handling of the record); LHE events without a shower event (dropped or skipped by the program) are passed over and
// counted.
class LheMatcher {
 public:
  LheMatcher(const std::string &path, long chunk) : reader_(path, chunk) {}
  // tops: (px, py, pz) of the top and the antitop; returns the next matching event (one call per shower event: the
  // copies of an overweight LHE event are identical and pair in order) or nullptr after maxAhead events.
  const LheEvent *match(const double top[3], const double antitop[3], int maxAhead = 1000) {
    for (int k = 0; k < maxAhead; ++k) {
      if (!reader_.next(cur_)) {
        have_ = false;
        return nullptr;
      }
      have_ = true;
      if (same(cur_, top, antitop)) return &cur_;
      ++passed_;
    }
    return nullptr;
  }
  const LheEvent *current() const { return have_ ? &cur_ : nullptr; }
  long passed() const { return passed_; }      // LHE events passed over without a shower event
  long position() const { return reader_.position(); }

 private:
  static bool same(const LheEvent &ev, const double top[3], const double antitop[3]) {
    bool t = false, tb = false;
    for (const auto &p : ev.parts) {
      if (std::abs(p.id) != 6) continue;
      const double *q = p.id > 0 ? top : antitop;
      double d = std::max({std::abs(p.px - q[0]), std::abs(p.py - q[1]), std::abs(p.pz - q[2])});
      bool ok = d < 1e-3 + 1e-6 * std::abs(p.e);
      (p.id > 0 ? t : tb) = ok;
    }
    return t && tb;
  }
  LheReader reader_;
  LheEvent cur_;
  bool have_ = false;
  long passed_ = 0;
};

// ---- the event content
struct Particle {
  double px, py, pz, e, m;
  int id;
  uint8_t flags = 0, system = 0;
  int16_t string = -1;
  double vx = 0, vy = 0, vz = 0;
};

struct Object {  // Hard: a = LHE status, b = mother index; Truth: a = role, b = 0 top / 1 antitop; BHad: a = b = 0
  int id;
  int a, b;
  double px, py, pz, m;  // the mass is stored, not the energy: float32 energies leave masses of light objects as noise
};

struct Parton {
  int id, status, col, acol;
  uint8_t system;
  double px, py, pz, m;
};

struct Junction {
  int kind, col0, col1, col2;
};

struct EventData {
  const LheEvent *lhe = nullptr;
  double genWeight = 1;
  std::vector<float> psWeights;  // ratio to genWeight, names in Meta psWeightNames
  double momImbalance = 0;       // max |component| of sum(final) - sum(beams), GeV, before the packing
  std::vector<Particle> parts;
  std::vector<Object> truth, bhad;
  std::vector<Parton> partons;
  std::vector<Junction> junctions;
  void clear() {
    lhe = nullptr, genWeight = 1, momImbalance = 0;
    psWeights.clear(), parts.clear(), truth.clear(), bhad.clear(), partons.clear(), junctions.clear();
  }
};

// Seed of the per-event reseeding (vpolgen --seed-replica r): 1 + 10^7 r + N for the LHE event id
// N = 100000 chunk + index; injective for N < 10^7 and r < 90, and inside Pythia's range 1 .. 900000000.
inline long eventSeed(long chunk, long index, long replica) {
  long n = 100000 * chunk + index;
  if (chunk < 0 || index < 0 || index >= 100000 || n >= 10000000 || replica < 0 || replica >= 90)
    throw std::runtime_error("eventSeed: id or replica out of range");
  return 1 + 10000000 * replica + n;
}

struct MetaData {
  std::string program, codeVersion, settingsFiles, settingsText, lheFile, truthDefinition;
  long seed = 0, lheChunk = -1, nEvents = 0, nFailed = 0, lheFirstPos = -1, lheLastPos = -1, lhePassed = 0;
  int timeout = 0, seedPerEvent = 0, seedReplica = -1;
  long timeoutLhePos = -1;
  long nIdChecked = 0, nIdMismatch = 0;  // HepMC event numbers (Herwig, EventNumbering LHE) against the LHE id
  double maxEventSeconds = 0, sigmaGen_mb = 0, sigmaErr_mb = 0, weightSum = 0;
  std::vector<std::string> psWeightNames;
  std::string weightSumDefinition, labelDefinition;  // per program: what weightSum sums; how the labels are found
};

// Units and codes of the files, written to every Meta (the files must be readable without this header).
inline const char *CONVENTIONS =
    "units: momenta and masses GeV, vertices mm, sigmaGen_mb mb. "
    "Truth_role: 0 top (after the shower, last copy), 1 W last, 2 b at the decay, 3 W at the decay, 4 fermion, "
    "5 antifermion (of the W last), 6 b last; Truth_top: 0 the top (pdgId 6) side, 1 the antitop side. "
    "Part_flags bits: 1 from a b hadron (weakly decaying, onium excluded), 2 from a c hadron, 4 from a tau, 8 production "
    "vertex stored (farther than vertexMinMm from the origin). "
    "Part_system bits (OR over the partons of the particle's string or cluster, see labelDefinition): 1 hadronic-W "
    "decay products, 2 leptonic-W decay products, 4 b of a top decay, 8 radiation off a top before its decay, 16 ISR "
    "of the hard process, 32 MPI, 64 beam remnant, 128 other; 0 not labelled. "
    "Part_string: index of the string (Pythia) or cluster (Herwig) within the event, -1 none. "
    "Junction_kind: Pythia's Event::kindJunction (1 colourless to three colours, 2 to three anticolours, 3-6 with "
    "incoming colour lines; odd +1, even -1 baryon number); Junction_col0-2 its colour tags. "
    "Packed particles: unpack as MiniAOD (see packing), including its phi shift sign*(pt<1 ? 0.1*pt : 0.1/pt)*3.2/32767, "
    "sign +1 for even int(pt*10). genWeight: the generator's event weight; PSWeight: weight of each shower group over "
    "genWeight (names in psWeightNames); lheWeight: XWGTUP of the LHE event.";

inline std::string fnv1a64(const std::string &s) {
  uint64_t h = 1469598103934665603ull;
  for (unsigned char c : s) h = (h ^ c) * 1099511628211ull;
  char buf[17];
  std::snprintf(buf, sizeof buf, "%016llx", (unsigned long long)h);
  return buf;
}

// Column buffers of a jagged NanoAOD-style branch group: one counter, leaf arrays of fixed type.
template <typename T>
struct Col {
  std::vector<T> v;
  void book(TTree &t, const std::string &name, const std::string &counter, const char *type) {
    name_ = name, leaf_ = name + "[" + counter + "]/" + type;
    v.reserve(1 << 14);
    t.Branch(name.c_str(), v.data(), leaf_.c_str());
  }
  void bind(TTree &t) { t.SetBranchAddress(name_.c_str(), v.data()); }
  std::string name_, leaf_;
};

class Writer {
 public:
  Writer(const std::string &path, bool partons, bool raw) : partons_(partons), raw_(raw) {
    file_ = TFile::Open(path.c_str(), "RECREATE", "", 505);  // ZSTD level 5
    if (!file_ || file_->IsZombie()) throw std::runtime_error("cannot write " + path);
    tree_ = new TTree("Events", "vpol shower particles, schema " + TString::Itoa(SCHEMA_VERSION, 10));
    tree_->Branch("lheChunk", &lheChunk_, "lheChunk/I");
    tree_->Branch("lheIndex", &lheIndex_, "lheIndex/I");
    tree_->Branch("lheGroup", &lheGroup_, "lheGroup/I");
    tree_->Branch("lheCopyK", &lheCopyK_, "lheCopyK/S");
    tree_->Branch("lheCopyM", &lheCopyM_, "lheCopyM/S");
    tree_->Branch("lheWeight", &lheWeight_, "lheWeight/F");
    tree_->Branch("genWeight", &genWeight_, "genWeight/F");
    tree_->Branch("momImbalance", &momImbalance_, "momImbalance/F");
    tree_->Branch("nPSWeight", &nPSWeight_, "nPSWeight/I");
    psWeight_.book(*tree_, "PSWeight", "nPSWeight", "F");
    tree_->Branch("nPart", &nPart_, "nPart/I");
    ptP_.book(*tree_, "Part_pt", "nPart", "s");
    etaP_.book(*tree_, "Part_eta", "nPart", "S");
    phiP_.book(*tree_, "Part_phi", "nPart", "S");
    massP_.book(*tree_, "Part_mass", "nPart", "s");
    idP_.book(*tree_, "Part_pdgId", "nPart", "I");
    flagsP_.book(*tree_, "Part_flags", "nPart", "b");
    stringP_.book(*tree_, "Part_string", "nPart", "S");
    systemP_.book(*tree_, "Part_system", "nPart", "b");
    tree_->Branch("nFwd", &nFwd_, "nFwd/I");
    for (auto *c : {&pxF_, &pyF_, &pzF_, &mF_}) c->v.reserve(1 << 10);
    pxF_.book(*tree_, "Fwd_px", "nFwd", "F");
    pyF_.book(*tree_, "Fwd_py", "nFwd", "F");
    pzF_.book(*tree_, "Fwd_pz", "nFwd", "F");
    mF_.book(*tree_, "Fwd_mass", "nFwd", "F");
    idF_.book(*tree_, "Fwd_pdgId", "nFwd", "I");
    flagsF_.book(*tree_, "Fwd_flags", "nFwd", "b");
    stringF_.book(*tree_, "Fwd_string", "nFwd", "S");
    systemF_.book(*tree_, "Fwd_system", "nFwd", "b");
    tree_->Branch("nVtx", &nVtx_, "nVtx/I");
    idxV_.book(*tree_, "Vtx_idx", "nVtx", "I");
    xV_.book(*tree_, "Vtx_x", "nVtx", "F");
    yV_.book(*tree_, "Vtx_y", "nVtx", "F");
    zV_.book(*tree_, "Vtx_z", "nVtx", "F");
    hard_.book(*tree_, "Hard", true);
    truth_.book(*tree_, "Truth", true);
    bhad_.book(*tree_, "BHad", false);
    if (partons_) {
      tree_->Branch("nParton", &nParton_, "nParton/I");
      idQ_.book(*tree_, "Parton_pdgId", "nParton", "I");
      stQ_.book(*tree_, "Parton_status", "nParton", "S");
      colQ_.book(*tree_, "Parton_col", "nParton", "I");
      acolQ_.book(*tree_, "Parton_acol", "nParton", "I");
      sysQ_.book(*tree_, "Parton_system", "nParton", "b");
      pxQ_.book(*tree_, "Parton_px", "nParton", "F");
      pyQ_.book(*tree_, "Parton_py", "nParton", "F");
      pzQ_.book(*tree_, "Parton_pz", "nParton", "F");
      eQ_.book(*tree_, "Parton_mass", "nParton", "F");
      tree_->Branch("nJunction", &nJunction_, "nJunction/I");
      kindJ_.book(*tree_, "Junction_kind", "nJunction", "I");
      col0J_.book(*tree_, "Junction_col0", "nJunction", "I");
      col1J_.book(*tree_, "Junction_col1", "nJunction", "I");
      col2J_.book(*tree_, "Junction_col2", "nJunction", "I");
    }
    if (raw_) {  // validation only: every final-state particle in double precision, filled by fillRaw
      rawTree_ = new TTree("Raw", "unpacked final-state particles (validation)");
      rawTree_->Branch("nRaw", &nRaw_, "nRaw/I");
      for (auto *c : {&pxR_, &pyR_, &pzR_, &eR_, &mR_}) c->v.reserve(1 << 14);
      pxR_.book(*rawTree_, "Raw_px", "nRaw", "D");
      pyR_.book(*rawTree_, "Raw_py", "nRaw", "D");
      pzR_.book(*rawTree_, "Raw_pz", "nRaw", "D");
      eR_.book(*rawTree_, "Raw_e", "nRaw", "D");
      mR_.book(*rawTree_, "Raw_mass", "nRaw", "D");
      idR_.book(*rawTree_, "Raw_pdgId", "nRaw", "I");
    }
  }

  ~Writer() {
    if (file_) {
      file_->Close();
      delete file_;
    }
  }

  std::mutex &mutex() { return mutex_; }

  // Raw tree entry of the event about to be filled (validation runs).
  void fillRaw(const std::vector<Particle> &all) {
    if (!raw_) return;
    for (auto *c : {&pxR_, &pyR_, &pzR_, &eR_, &mR_}) c->v.clear();
    idR_.v.clear();
    for (const auto &p : all) {
      pxR_.v.push_back(p.px), pyR_.v.push_back(p.py), pzR_.v.push_back(p.pz), eR_.v.push_back(p.e);
      mR_.v.push_back(p.m), idR_.v.push_back(p.id);
    }
    nRaw_ = all.size();
    for (auto *c : {&pxR_, &pyR_, &pzR_, &eR_, &mR_}) c->bind(*rawTree_);
    idR_.bind(*rawTree_);
    rawTree_->Fill();
  }

  void fill(const EventData &ev) {
    std::lock_guard<std::mutex> lock(mutex_);
    const LheEvent &l = *ev.lhe;
    lheChunk_ = l.chunk, lheIndex_ = l.index, lheGroup_ = l.group, lheCopyK_ = l.copyK, lheCopyM_ = l.copyM;
    lheWeight_ = l.weight, genWeight_ = ev.genWeight, momImbalance_ = ev.momImbalance;
    psWeight_.v.assign(ev.psWeights.begin(), ev.psWeights.end());
    nPSWeight_ = psWeight_.v.size();
    for (auto *c : {&ptP_, &massP_}) c->v.clear();
    for (auto *c : {&etaP_, &phiP_, &stringP_, &stringF_}) c->v.clear();
    for (auto *c : {&idP_, &idF_, &idxV_}) c->v.clear();
    for (auto *c : {&flagsP_, &systemP_, &flagsF_, &systemF_}) c->v.clear();
    for (auto *c : {&pxF_, &pyF_, &pzF_, &mF_, &xV_, &yV_, &zV_}) c->v.clear();
    std::vector<const Particle *> fwd;
    std::vector<int> order;  // position of each input particle in the stored list (Part first, then Fwd)
    for (const auto &p : ev.parts) {
      double pt = std::hypot(p.px, p.py);
      double eta = pt > 0 ? std::asinh(p.pz / pt) : std::copysign(1e9, p.pz);
      if (!packable(eta)) {
        fwd.push_back(&p);
        continue;
      }
      ptP_.v.push_back(packPt(pt));
      etaP_.v.push_back(packEta(eta));
      phiP_.v.push_back(packPhi(std::atan2(p.py, p.px)));
      massP_.v.push_back(packMass(p.m));
      push(p, idP_, flagsP_, stringP_, systemP_);
      vertex(p, ptP_.v.size() - 1);
    }
    nPart_ = ptP_.v.size();
    for (const Particle *p : fwd) {
      pxF_.v.push_back(p->px), pyF_.v.push_back(p->py), pzF_.v.push_back(p->pz), mF_.v.push_back(p->m);
      push(*p, idF_, flagsF_, stringF_, systemF_);
      vertex(*p, nPart_ + pxF_.v.size() - 1);
    }
    nFwd_ = fwd.size();
    nVtx_ = idxV_.v.size();
    std::vector<Object> hard;
    for (size_t i = 0; i < l.parts.size(); ++i) {
      const LheParticle &q = l.parts[i];
      hard.push_back({q.id, q.status, q.mother1, q.px, q.py, q.pz, q.m});
    }
    hard_.fill(hard);
    truth_.fill(ev.truth);
    bhad_.fill(ev.bhad);
    if (partons_) {
      for (auto *c : {&idQ_, &colQ_, &acolQ_, &kindJ_, &col0J_, &col1J_, &col2J_}) c->v.clear();
      stQ_.v.clear(), sysQ_.v.clear();
      for (auto *c : {&pxQ_, &pyQ_, &pzQ_, &eQ_}) c->v.clear();
      for (const auto &q : ev.partons) {
        idQ_.v.push_back(q.id), stQ_.v.push_back(q.status), colQ_.v.push_back(q.col), acolQ_.v.push_back(q.acol);
        sysQ_.v.push_back(q.system);
        pxQ_.v.push_back(q.px), pyQ_.v.push_back(q.py), pzQ_.v.push_back(q.pz), eQ_.v.push_back(q.m);
      }
      for (const auto &j : ev.junctions)
        kindJ_.v.push_back(j.kind), col0J_.v.push_back(j.col0), col1J_.v.push_back(j.col1), col2J_.v.push_back(j.col2);
      nParton_ = ev.partons.size(), nJunction_ = ev.junctions.size();
    }
    bindAll();
    tree_->Fill();
    ++n_;
  }

  // Writes the per-file metadata and closes the file (also from the time-limit thread).
  void close(const MetaData &m) {
    if (!file_) return;
    file_->cd();
    tree_->Write();
    if (rawTree_) rawTree_->Write();
    TTree meta("Meta", "per-file provenance");
    int schema = SCHEMA_VERSION;
    std::string program = m.program, code = m.codeVersion, files = m.settingsFiles, text = m.settingsText,
                hash = fnv1a64(m.settingsText), lhe = m.lheFile, truthDef = m.truthDefinition,
                packing = "MiniAOD PackedCandidate (CMSSW_15_0_22): pt, mass float32to16round of the float32 value; "
                          "eta int16 round(eta/6*32767), phi int16 round(phi/3.2*32767); |eta| beyond the int16 range "
                          "in Fwd_* (float32)";
    long seed = m.seed, chunk = m.lheChunk, nEv = n_, nFailed = m.nFailed, first = m.lheFirstPos,
         last = m.lheLastPos, passed = m.lhePassed, toPos = m.timeoutLhePos, idChecked = m.nIdChecked,
         idMismatch = m.nIdMismatch;
    int timeout = m.timeout, seedPerEvent = m.seedPerEvent, seedReplica = m.seedReplica;
    double maxSec = m.maxEventSeconds, sigma = m.sigmaGen_mb, sigmaErr = m.sigmaErr_mb, sumW = m.weightSum,
           vtxMin = VTX_MIN_MM, momFlag = MOM_FLAG_GEV;
    std::vector<std::string> names = m.psWeightNames;
    meta.Branch("schemaVersion", &schema);
    meta.Branch("program", &program);
    meta.Branch("codeVersion", &code);
    meta.Branch("settingsFiles", &files);
    meta.Branch("settingsText", &text);
    meta.Branch("settingsHash", &hash);
    meta.Branch("seed", &seed);
    meta.Branch("seedPerEvent", &seedPerEvent);
    meta.Branch("seedReplica", &seedReplica);
    meta.Branch("lheFile", &lhe);
    meta.Branch("lheChunk", &chunk);
    meta.Branch("lheFirstPos", &first);
    meta.Branch("lheLastPos", &last);
    meta.Branch("lhePassed", &passed);
    meta.Branch("nEvents", &nEv);
    meta.Branch("nFailed", &nFailed);
    meta.Branch("timeout", &timeout);
    meta.Branch("timeoutLhePos", &toPos);
    meta.Branch("nIdChecked", &idChecked);
    meta.Branch("nIdMismatch", &idMismatch);
    meta.Branch("maxEventSeconds", &maxSec);
    meta.Branch("sigmaGen_mb", &sigma);
    meta.Branch("sigmaErr_mb", &sigmaErr);
    meta.Branch("weightSum", &sumW);
    meta.Branch("psWeightNames", &names);
    std::string conv = CONVENTIONS, wsDef = m.weightSumDefinition, labDef = m.labelDefinition;
    meta.Branch("conventions", &conv);
    meta.Branch("weightSumDefinition", &wsDef);
    meta.Branch("labelDefinition", &labDef);
    meta.Branch("truthDefinition", &truthDef);
    meta.Branch("packing", &packing);
    meta.Branch("vertexMinMm", &vtxMin);
    meta.Branch("momFlagGeV", &momFlag);
    meta.Fill();
    meta.Write();
    file_->Close();
    delete file_;
    file_ = nullptr;
  }

  long nEvents() const { return n_; }

 private:
  // Fixed-size objects (hard process, truth, B hadrons): pdgId, two small integers, float32 four-momentum.
  struct Objects {
    void book(TTree &t, const std::string &name, bool withAB) {
      name_ = name;
      t.Branch(("n" + name).c_str(), &n, ("n" + name + "/I").c_str());
      std::string c = "n" + name;
      id.book(t, name + "_pdgId", c, "I");
      if (withAB) {
        a.book(t, name + (name == "Hard" ? "_status" : "_role"), c, "S");
        b.book(t, name + (name == "Hard" ? "_mother" : "_top"), c, "S");
      }
      px.book(t, name + "_px", c, "F");
      py.book(t, name + "_py", c, "F");
      pz.book(t, name + "_pz", c, "F");
      e.book(t, name + "_mass", c, "F");
      hasAB = withAB;
    }
    void fill(const std::vector<Object> &v) {
      id.v.clear(), a.v.clear(), b.v.clear(), px.v.clear(), py.v.clear(), pz.v.clear(), e.v.clear();
      for (const auto &o : v) {
        id.v.push_back(o.id), a.v.push_back(o.a), b.v.push_back(o.b);
        px.v.push_back(o.px), py.v.push_back(o.py), pz.v.push_back(o.pz), e.v.push_back(o.m);
      }
      n = v.size();
    }
    void bind(TTree &t) {
      id.bind(t), px.bind(t), py.bind(t), pz.bind(t), e.bind(t);
      if (hasAB) a.bind(t), b.bind(t);
    }
    std::string name_;
    int n = 0;
    bool hasAB = false;
    Col<int> id;
    Col<int16_t> a, b;
    Col<float> px, py, pz, e;
  };

  void push(const Particle &p, Col<int> &id, Col<uint8_t> &flags, Col<int16_t> &str, Col<uint8_t> &sys) {
    bool v = std::sqrt(p.vx * p.vx + p.vy * p.vy + p.vz * p.vz) > VTX_MIN_MM;
    id.v.push_back(p.id), flags.v.push_back(p.flags | (v ? HAS_VERTEX : 0)), str.v.push_back(p.string);
    sys.v.push_back(p.system);
  }
  void vertex(const Particle &p, int idx) {
    if (std::sqrt(p.vx * p.vx + p.vy * p.vy + p.vz * p.vz) <= VTX_MIN_MM) return;
    idxV_.v.push_back(idx), xV_.v.push_back(p.vx), yV_.v.push_back(p.vy), zV_.v.push_back(p.vz);
  }
  void bindAll() {
    psWeight_.bind(*tree_);
    ptP_.bind(*tree_), etaP_.bind(*tree_), phiP_.bind(*tree_), massP_.bind(*tree_), idP_.bind(*tree_);
    flagsP_.bind(*tree_), stringP_.bind(*tree_), systemP_.bind(*tree_);
    pxF_.bind(*tree_), pyF_.bind(*tree_), pzF_.bind(*tree_), mF_.bind(*tree_), idF_.bind(*tree_);
    flagsF_.bind(*tree_), stringF_.bind(*tree_), systemF_.bind(*tree_);
    idxV_.bind(*tree_), xV_.bind(*tree_), yV_.bind(*tree_), zV_.bind(*tree_);
    hard_.bind(*tree_), truth_.bind(*tree_), bhad_.bind(*tree_);
    if (partons_) {
      idQ_.bind(*tree_), stQ_.bind(*tree_), colQ_.bind(*tree_), acolQ_.bind(*tree_), sysQ_.bind(*tree_);
      pxQ_.bind(*tree_), pyQ_.bind(*tree_), pzQ_.bind(*tree_), eQ_.bind(*tree_);
      kindJ_.bind(*tree_), col0J_.bind(*tree_), col1J_.bind(*tree_), col2J_.bind(*tree_);
    }
  }

  bool partons_, raw_;
  TFile *file_ = nullptr;
  TTree *tree_ = nullptr, *rawTree_ = nullptr;
  std::mutex mutex_;
  long n_ = 0;
  int lheChunk_ = 0, lheIndex_ = 0, lheGroup_ = 0, nPSWeight_ = 0, nPart_ = 0, nFwd_ = 0, nVtx_ = 0, nParton_ = 0, nJunction_ = 0,
      nRaw_ = 0;
  int16_t lheCopyK_ = 0, lheCopyM_ = 1;
  float lheWeight_ = 0, genWeight_ = 0, momImbalance_ = 0;
  Col<float> psWeight_, pxF_, pyF_, pzF_, mF_, xV_, yV_, zV_, pxQ_, pyQ_, pzQ_, eQ_;
  Col<uint16_t> ptP_, massP_;
  Col<int16_t> etaP_, phiP_, stringP_, stringF_, stQ_;
  Col<int> idP_, idF_, idxV_, idQ_, colQ_, acolQ_, kindJ_, col0J_, col1J_, col2J_, idR_;
  Col<uint8_t> flagsP_, systemP_, flagsF_, systemF_, sysQ_;
  Col<double> pxR_, pyR_, pzR_, eR_, mR_;
  Objects hard_, truth_, bhad_;
};

// ---- per-event time limit: a thread that calls onTimeout (which must not return) when the time since the last kick
// exceeds the limit. The first limit covers the program's initialisation.
class Watchdog {
 public:
  Watchdog(double firstLimit, double limit, std::function<void()> onTimeout)
      : limit_(firstLimit), next_(limit), onTimeout_(std::move(onTimeout)) {
    if (limit <= 0) return;
    last_ = now();
    thread_ = std::thread([this] {
      while (!stop_) {
        std::this_thread::sleep_for(std::chrono::milliseconds(200));
        if (!stop_ && now() - last_.load() > limit_.load()) onTimeout_();
      }
    });
  }
  ~Watchdog() {
    stop_ = true;
    if (thread_.joinable()) thread_.join();
  }
  void kick() {
    last_ = now();
    limit_ = next_;
  }

 private:
  static double now() {
    return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
  }
  std::atomic<double> last_{0}, limit_;
  double next_;
  std::function<void()> onTimeout_;
  std::atomic<bool> stop_{false};
  std::thread thread_;
};

// ---- command line: --key value pairs (repeatable keys collect)
// Command line of --key value and --flag; an unknown key, a flag given a value or a key without its value throws.
struct Args {
  std::vector<std::pair<std::string, std::string>> kv;
  Args(int argc, char **argv, const std::vector<std::string> &flags, const std::vector<std::string> &keys) {
    auto in = [](const std::vector<std::string> &v, const std::string &s) {
      return std::find(v.begin(), v.end(), s) != v.end();
    };
    for (int i = 1; i < argc; ++i) {
      std::string k = argv[i];
      if (k.compare(0, 2, "--") != 0) throw std::runtime_error("unexpected argument " + k);
      k = k.substr(2);
      if (in(flags, k)) {
        kv.push_back({k, "1"});
      } else if (in(keys, k)) {
        if (i + 1 >= argc || std::string(argv[i + 1]).compare(0, 2, "--") == 0 || argv[i + 1][0] == '\0')
          throw std::runtime_error("option --" + k + " needs a value");
        kv.push_back({k, argv[++i]});
      } else {
        throw std::runtime_error("unknown option --" + k);
      }
    }
  }
  std::string get(const std::string &k, const std::string &dflt = "") const {
    for (const auto &p : kv)
      if (p.first == k) return p.second;
    return dflt;
  }
  std::vector<std::string> all(const std::string &k) const {
    std::vector<std::string> out;
    for (const auto &p : kv)
      if (p.first == k) out.push_back(p.second);
    return out;
  }
  bool has(const std::string &k) const { return !get(k).empty(); }
};

inline std::string readText(const std::string &path) {
  FILE *f = std::fopen(path.c_str(), "rb");
  if (!f) throw std::runtime_error("cannot read " + path);
  std::string s;
  char buf[4096];
  size_t n;
  while ((n = std::fread(buf, 1, sizeof buf, f)) > 0) s.append(buf, n);
  std::fclose(f);
  return s;
}

}  // namespace shower
}  // namespace vpol

#endif
