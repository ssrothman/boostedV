#!/bin/bash
# Recipes of the checks of the production LHE chain (pilot_lhe.md, "Checks so far" and the production recipe).
# Environment: LCG_109 view (set up here); cards of vg_cards.py (the production samples and the planted VARIANTS
# E<k>_np0, E<k>_half, boosted_cutdecays_np0, each integrated with submit_vg.py --integrate), the vibegraph binary
# $VG, the MadGraph standalone of smeftStandalone.py. Outputs go to the directories given.
# Usage:
#   lhe_validation.sh local <grid> <reweight card> <n> <seed> <out.lhe> [systematics.txt]
#       a small vibegraph generation on this node (minutes)
#   lhe_validation.sh planted-e <cards dir> <out dir>
#       product check (checkLheWeights.py eft --point) on 50 events of each grid E<k>, E<k>_np0, E<k>_half
#   lhe_validation.sh cutdecays <cards dir> <out dir>
#       400 events of boosted_cutdecays_np0 through the pass; lhePilotReport summary's W-quark checks must show no
#       quark below pT 20 GeV or Delta R 0.4
#   lhe_validation.sh physics <records dir> <tag> <out dir>
#       singleW (against LO) and cpoddNull on the per-chunk records of a sample
#   lhe_validation.sh weights <outdir of the production> <tag> <reweight card> <first chunk> <last chunk> <out.jsonl>
#       [--point c=v]
#       plan 4.5's per-chunk weight checks: each chunk copied to a temporary directory, checkLheWeights.py eft --n 5
#       and (nominal samples) syst --n 5, one JSON line per check
#   lhe_validation.sh same <new.lhe.gz> <old.lhe.gz>
#       a regenerated chunk against the earlier file of the same seed and grid: every event identical (lheChain --same)
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
V=$(cd "$(dirname "$0")/.." && pwd)
export PYTHONPATH=$(cd "$V/../.." && pwd):$V:$V/gen:$PYTHONPATH
VG=${VG:-/uscms_data/d3/srothman/vpolgen/tools/bin/vibegraph}
PY="python3 -B"
generate() {
  local sys=(); [ -n "$6" ] && sys=(--systematics "$(cat "$6")")
  /usr/bin/time -f 'generate %U s user %e s wall %M kB' $VG generate "$1" --nevents "$3" --seed "$4" -o "$5" --force \
    --no-network --no-tui -y -j 1 --reweight-card "$2" --reweight-exact "${sys[@]}" > "$5.log" 2>&1
}
mode=$1; shift
case $mode in
local)
  generate "$@"; grep -E "sampling:|generate .* user" "$5.log" ;;
planted-e)
  C=$(realpath "$1"); O=$2; mkdir -p "$O"
  for e in E1:ctGRe E2:cQj11 E3:ctWRe; do
    E=${e%%:*}; c=${e##*:}
    for g in $E ${E}_np0 ${E}_half; do
      [ -s "$O/$g.lhe" ] || generate $C/$g/grid/grid.bin.zst $C/$E/reweight_card.dat 50 11 "$O/$g.lhe"
      echo "== $g (point $c=1)"
      $PY $V/checkLheWeights.py eft "$O/$g.lhe" $C/$E/reweight_card.dat --point $c=1
    done
  done ;;
cutdecays)
  C=$(realpath "$1"); O=$2; mkdir -p "$O"
  generate $C/boosted_cutdecays_np0/grid/grid.bin.zst $C/boosted/reweight_card.dat 400 13 "$O/ev.lhe"
  $PY $V/lheChain.py "$O/ev.lhe" "$O/cut_0.lhe.gz" --chunk 0 --ptmin 180
  $PY $V/lheTruth.py "$O/cut_0_lhe.npz" "$O/cut_0.lhe.gz"
  rm "$O/ev.lhe"
  $PY $V/lhePilotReport.py summary "$O" cut --ptmin 180 --sigma-int 1 0 | $PY -c \
    "import json, sys; print(json.dumps(json.load(sys.stdin)['quarks']))" ;;
physics)
  D=$1; T=$2; O=$3; mkdir -p "$O"
  files=$(ls $D/${T}_*_lhe.npz)
  $PY $V/singleW.py $O/${T}_singleW.npz $files
  $PY $V/singleW.py --report $O/${T}_singleW.npz --group "$T=^${T}_" > $O/${T}_singleW.txt
  $PY $V/cpoddNull.py $O/${T}_cpodd.npz $files
  $PY $V/cpoddNull.py --report $O/${T}_cpodd.npz --group "$T=^${T}_" > $O/${T}_cpodd.txt ;;
weights)
  E=$1; T=$2; R=$(realpath "$3"); first=$4; last=$5; out=$(realpath -m "$6"); shift 6
  tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT; cd "$tmp"
  for c in $(seq $first $last); do
    xrdcp -s "$E/${T}_$c.lhe.gz" "$tmp/x.lhe.gz"
    $PY $V/checkLheWeights.py eft "$tmp/x.lhe.gz" "$R" --n 5 "$@" | sed "s/^/{\"chunk\": $c, \"check\": \"eft\", \"out\": /; s/$/}/" >> "$out"
    if [ $# -eq 0 ]; then
      $PY $V/checkLheWeights.py syst "$tmp/x.lhe.gz" --n 5 | sed "s/^/{\"chunk\": $c, \"check\": \"syst\", \"out\": /; s/$/}/" >> "$out"
    fi
    rm "$tmp/x.lhe.gz"
  done ;;
same)
  $PY $V/lheChain.py --same "$1" "$2" ;;
*)
  sed -n '2,/^set -e/p' "$0" | sed '$d'; exit 1 ;;
esac
