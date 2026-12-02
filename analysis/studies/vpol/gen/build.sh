#!/bin/bash
# Builds vpolgen in the LCG_109 view (the same view runs it on condor workers).
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
cd "$(dirname "$0")"
g++ -O2 -std=c++17 -o vpolgen vpolgen.cc $(pythia8-config --cxxflags --libs) $(fastjet-config --cxxflags --libs --plugins) -L/cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/lib -lRecursiveTools \
  $(root-config --cflags --libs) -ldl
