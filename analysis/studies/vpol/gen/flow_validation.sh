#!/bin/bash
# Recipes of the colour-flow chain (pilot_lhe.md: the colour-singlet cross-check and the flow-correction weight):
# the production weight of one chunk, the O/S pair of one qqS chunk, the inputs of the checks of colourFlowCheck.py.
# Environment: LCG_109 view (set up here); the standalones of flow_standalones.sh in $SA (default below); cards of
# vg_cards.py in <cards dir> (boosted, E1, E3, qqS). Outputs go to new files only (colourFlow.py refuses its inputs).
# Usage:
#   flow_validation.sh weight <in.lhe.gz> <ids.npz> <out dir> <point: boosted|E1|E3> <param card>
#       |M|^2 of flow_<point>_{full,g,a,z} at the point, then colourFlow.py weight -> <out dir>/<in name> and its
#       _ids.npz
#   flow_validation.sh price <weighted.lhe.gz> <its _ids.npz> <out dir> <param card>
#       the toggle's price on one weighted chunk (of weight): colourFlow.py hyp with the five proj_<group>
#       standalones, side and neff -> <out dir>/<name>_ids.npz, <name>_sums.json, <sample>_flow_neff.json
#   flow_validation.sh pair <in.lhe.gz> <out dir> <seed> <qqS param card>
#       |M|^2 of qqS_{qcd,full (C_Qj11 = 1),ew} and qqS_full at C_Qj11 = 0, colourFlow.py pair and check ->
#       <out dir>/<tag>{O,S}_<chunk>.lhe.gz, m2{qcd,full,ew,sm}_<chunk>.npz
#   flow_validation.sh planted <qqS chunk 0 .lhe.gz> <pair dir> <planted dir> <qqS param card>
#       V1's planted |M|^2 (full at C_Qj11 = 2, QCD at fixed alpha_s 0.118) and V4's rerun (seed 7001, compared
#       byte for byte with the pair) and other seed (7002) -> <planted dir>; then colourFlowCheck.py singlet
#   flow_validation.sh set <set dir> <point> <param card> <gg: 0|1> <lhe.gz>...
#       one set of the criterion: colourFlowCheck.py events, m2 of flow_<point>_{full,g,a,z,ew} (and with gg = 1 the
#       gg-as-u u~ planted defect of the first four); then colourFlowCheck.py criterion
#   flow_validation.sh projection <set dir> <cards dir> <n> <n groups>
#       item 7 on the first n qq~ events of the set: the projection standalone proj_top_full at SM, E1, E3, C_Qj11,
#       C_Qj18, C_tu1, C_td1 = 1, the flow standalones of boosted, E1, E3 and qqS_qcd as references, each group
#       standalone proj_<group> over its hypotheses on the first <n groups>; then colourFlowCheck.py projection
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
V=$(cd "$(dirname "$0")/.." && pwd)
export PYTHONPATH=$(cd "$V/../.." && pwd):$V:$PYTHONPATH
SA=${SA:-/uscms_data/d3/srothman/vpolgen/standalone}
CF="python3 -B $V/colourFlow.py"
CC="python3 -B $V/colourFlowCheck.py"
point() { case $1 in E1) echo "--set ctGRe=1";; E3) echo "--set ctWRe=1";; boosted) echo "";; *) exit 1;; esac; }
mode=$1; shift
case $mode in
weight)
  in=$(realpath "$1"); ids=$(realpath "$2"); out=$3; set=$(point "$4"); card=$(realpath "$5")
  mkdir -p "$out"; cd "$out"; n=$(basename "$in" .lhe.gz)
  for k in full g a z; do
    [ -f m2${k}_$n.npz ] || $CF m2 "$in" $SA/flow_$4_$k "$card" m2${k}_$n.npz $set
  done
  $CF weight "$in" "$ids" $n.lhe.gz --full m2full_$n.npz --g m2g_$n.npz --a m2a_$n.npz --z m2z_$n.npz ;;
price)
  in=$(realpath "$1"); ids=$(realpath "$2"); out=$3; card=$(realpath "$4")
  mkdir -p "$out"; cd "$out"; n=$(basename "$in" .lhe.gz)
  for g in ctWG fourq cbW cHtb cHQ3; do
    [ -f hyp_${g}_$n.npz ] || $CF hyp "$in" $SA/proj_$g "$card" hyp_${g}_$n.npz &
  done
  wait
  $CF side "$in" "$ids" ${n}_ids.npz ${n}_sums.json --hyp hyp_{ctWG,fourq,cbW,cHtb,cHQ3}_$n.npz
  $CF neff ${n%_*}_flow_neff.json ${n}_sums.json ;;
pair)
  in=$(realpath "$1"); out=$2; seed=$3; card=$(realpath "$4")
  mkdir -p "$out"; cd "$out"; n=$(basename "$in" .lhe.gz); tag=${n%_*}; c=${n##*_}
  [ -f m2qcd_$c.npz ] || $CF m2 "$in" $SA/qqS_qcd "$card" m2qcd_$c.npz
  [ -f m2full_$c.npz ] || $CF m2 "$in" $SA/qqS_full "$card" m2full_$c.npz --set cQj11=1
  [ -f m2ew_$c.npz ] || $CF m2 "$in" $SA/qqS_ew "$card" m2ew_$c.npz
  [ -f m2sm_$c.npz ] || $CF m2 "$in" $SA/qqS_full "$card" m2sm_$c.npz --set cQj11=0
  $CF pair "$in" ${tag}O_$c.lhe.gz ${tag}S_$c.lhe.gz --qcd m2qcd_$c.npz --full m2full_$c.npz --seed $seed \
    --ew m2ew_$c.npz --sm m2sm_$c.npz
  $CF check ${tag}O_$c.lhe.gz ${tag}S_$c.lhe.gz ;;
planted)
  in=$(realpath "$1"); P=$(realpath "$2"); out=$3; card=$(realpath "$4")
  mkdir -p "$out"; cd "$out"; tag=$(basename "$in" _0.lhe.gz)
  [ -f full_c2.npz ] || $CF m2 "$in" $SA/qqS_full "$card" full_c2.npz --set cQj11=2
  [ -f qcd_fixed.npz ] || $CF m2 "$in" $SA/qqS_qcd "$card" qcd_fixed.npz --fixed-alphas 0.118
  $CF pair "$in" rerunO_0.lhe.gz rerunS_0.lhe.gz --qcd $P/m2qcd_0.npz --full $P/m2full_0.npz --seed 7001
  $CF pair "$in" seedO_0.lhe.gz seedS_0.lhe.gz --qcd $P/m2qcd_0.npz --full $P/m2full_0.npz --seed 7002
  for f in O S; do
    cmp <(zcat rerun${f}_0.lhe.gz) <(zcat $P/${tag}${f}_0.lhe.gz) && echo "V4 rerun $f identical" || echo "V4 rerun $f DIFFERS"
  done ;;
set)
  D=$1; pt=$2; card=$(realpath "$3"); gg=$4; shift 4; set=$(point $pt)
  [ -f $D/events.npz ] || $CC events $D "$@"
  for k in full g a z ew; do
    [ -f $D/m2_$k.npz ] || $CC m2 $D $SA/flow_${pt}_$k "$card" $k $set
    if [ $gg = 1 ] && [ $k != ew ]; then
      [ -f $D/gg_m2_$k.npz ] || $CC m2 $D $SA/flow_${pt}_$k "$card" $k $set --gg
    fi
  done ;;
projection)
  D=$1; C=$(realpath "$2"); n=$3; ng=$4; B=$C/boosted/param_card.dat
  p() { [ -f $D/m2_prj_$1.npz ] || $CC m2 $D $SA/proj_top_full "$2" prj_$1 --projection --n $n "${@:3}"; }
  p sm $B; p E1 $B --set ctGRe=1; p E3 $C/E3/param_card.dat --set ctWRe=1; p Qj11 $B --set cQj11=1
  p Qj18 $B --set cQj18=1; p tu1 $B --set ctu1=1; p td1 $B --set ctd1=1
  for k in full g ew; do
    for pt in boosted E1 E3; do
      cd=$C/$pt/param_card.dat
      [ -f $D/m2_ref_${pt}_$k.npz ] || $CC m2 $D $SA/flow_${pt}_$k $cd ref_${pt}_$k --n $n $(point $pt)
    done
  done
  [ -f $D/m2_ref_pairqcd.npz ] || $CC m2 $D $SA/qqS_qcd $C/qqS/param_card.dat ref_pairqcd --n $n
  for g in ctWG fourq cbW cHtb cHQ3; do
    [ -f $D/hyp_$g.npz ] || $CC m2 $D $SA/proj_$g $B $g --n $ng --group $(cat $SA/proj_$g/coefficients.txt) &
  done
  wait ;;
*)
  sed -n '2,/^set -e/p' "$0" | sed '$d'; exit 1 ;;
esac
