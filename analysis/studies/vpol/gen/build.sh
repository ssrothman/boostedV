#!/bin/bash
# Builds vpolgen, vpolhepmc and vpolrecluster in the LCG_109 view (the same view runs them on condor workers), into
# this directory or into $1 when given; 'bash build.sh [dir] test' also builds and runs test_vpolntuple and
# test_vpolshower. VPOL_CODE_VERSION in the binaries is the hash of their sources.
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
cd "$(dirname "$0")"
OUT=.
[ -n "$1" ] && [ "$1" != test ] && { OUT=$1; shift; }
L=/cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt
VER=$(cat vpolgen.cc vpolhepmc.cc vpolrecluster.cc vpolshower.h vpolntuple.h | sha256sum | cut -c1-16)
DEF="-DVPOL_CODE_VERSION=\"$VER\""
FJ="$(fastjet-config --cxxflags --libs --plugins) -L$L/lib -lRecursiveTools"
g++ -O2 -std=c++17 $DEF -o $OUT/vpolgen vpolgen.cc $(pythia8-config --cxxflags --libs) $FJ $(root-config --cflags --libs) -lz -ldl -pthread
g++ -O2 -std=c++17 $DEF -o $OUT/vpolhepmc vpolhepmc.cc $FJ -L$L/lib64 -lHepMC3 $(root-config --cflags --libs) -lz -ldl -pthread
g++ -O2 -std=c++17 $DEF -o $OUT/vpolrecluster vpolrecluster.cc $(pythia8-config --cxxflags --libs) $FJ $(root-config --cflags --libs) -lTreePlayer -lz -ldl -pthread
if [ "$1" = test ]; then
  g++ -O0 -std=c++17 -o $OUT/test_vpolntuple test_vpolntuple.cc $FJ $(root-config --cflags --libs)
  $OUT/test_vpolntuple
  g++ -O0 -std=c++17 -o $OUT/test_vpolshower test_vpolshower.cc $(root-config --cflags --libs) -lz -pthread
  $OUT/test_vpolshower $OUT
fi
