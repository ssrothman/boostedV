#!/bin/bash
# MadGraph 3.6.4 standalones (allmatrix2py, LCG_109 view) of the qq~-initiated part of the production chain
# qq~ -> tt~ -> l+jets (e, mu), for the colour-flow weight (colourFlow.py; pilot_lhe.md, flow-correction card).
# Usage:
#   flow_standalones.sh <out dir> <model dir> flow <point> [sm]
#       <out dir>/flow_<point>_{full,g,a,z,ew}: full, s-channel gluon, photon, Z only, and QCD=0, in the model
#       restriction <model dir> (e.g. .../SMEFTsim_topU3l_MwScheme_UFO-E1); with 'sm' NP=0 (enough at the SM point)
#   flow_standalones.sh <out dir> <model dir> proj <group> <coefficient>...
#       <out dir>/proj_<group>: the full NP<=1 chain in restrict_top.dat with every coefficient but the given ones
#       zeroed, patched by patch_projection.py (singlet projection sums), and <out dir>/proj_<group>/coefficients.txt
#       naming the coefficients (colourFlow.py hyp evaluates the hypotheses inside them)
# Work files go to <out dir>/work. NPprop is not an order MadGraph knows in these restrictions.
set -e
source /cvmfs/sft.cern.ch/lcg/views/LCG_109/x86_64-el9-gcc13-opt/setup.sh
MG=/cvmfs/sft.cern.ch/lcg/releases/MCGenerators/madgraph5amc/3.6.4.atlas2-cbb84/x86_64-el9-gcc13-opt
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=$(realpath "$1"); MODEL=$(realpath "$2"); mode=$3; shift 3
W=$OUT/work; mkdir -p $W; cd $W
build() {  # name, core process, decay order, model
  [ -f $OUT/$1/SubProcesses/allmatrix2py.py ] && { echo "$1 exists"; return; }
  cat > $1.mg5 <<EOF
set automatic_html_opening False
import model $4
define qq = u c d s u~ c~ d~ s~
define wq = u c d s u~ c~ d~ s~
define l+ = e+ mu+
define l- = e- mu-
define vl = ve vm
define vl~ = ve~ vm~
generate $2, (t > w+ b $3, w+ > wq wq NP=0), (t~ > w- b~ $3, w- > l- vl~ NP=0)
add process $2, (t > w+ b $3, w+ > l+ vl NP=0), (t~ > w- b~ $3, w- > wq wq NP=0)
output standalone $OUT/$1 --prefix=int -f
EOF
  python3 $MG/bin/mg5_aMC $1.mg5 > $1.log 2>&1
  [ "$5" = patch ] && python3 $HERE/patch_projection.py $OUT/$1 > $1.patch.log
  (cd $OUT/$1/SubProcesses && make allmatrix2py.so > $W/$1.make.log 2>&1)
  echo "$1 built: $(grep -h 'NGRAPHS=' $OUT/$1/SubProcesses/P*/matrix.f | sort -u | tr -s ' ' | tr '\n' ' ')"
}
if [ $mode = flow ]; then
  p=$1; O="NP<=1 SMHLOOP=0"; D="NP<=1"
  [ "$2" = sm ] && { O="NP=0 SMHLOOP=0"; D="NP=0"; }
  build flow_${p}_full "qq qq > t t~ $O" "$D" $MODEL
  build flow_${p}_g "qq qq > g > t t~ $O" "$D" $MODEL
  build flow_${p}_a "qq qq > a > t t~ $O" "$D" $MODEL
  build flow_${p}_z "qq qq > z > t t~ $O" "$D" $MODEL
  build flow_${p}_ew "qq qq > t t~ QCD=0 $O" "$D" $MODEL
elif [ $mode = proj ]; then
  g=$1; shift
  base=$(dirname $MODEL)/$(basename $MODEL | sed 's/-.*//')
  M=$W/$(basename $base)
  [ -d $M ] || cp -r $base $M
  python3 - $M/restrict_top.dat $M/restrict_g$g.dat "$@" <<'PY'
import re, sys
src, dst, keep = sys.argv[1], sys.argv[2], set(sys.argv[3:])
out, block, seen = [], '', set()
for line in open(src):
    if line.lower().startswith('block'):
        block = line.split()[1].lower()
    m = re.match(r'^(\s*\d+\s+)(\S+)(\s*#\s*(\S+).*)$', line, re.S)
    if m and block in ('smeft', 'smeftcpv'):
        seen.add(m.group(4))
        if m.group(4) not in keep:
            line = m.group(1) + '0.000000e+00' + m.group(3)
    out.append(line)
if keep - seen:
    sys.exit('coefficients not in restrict_top.dat: %s' % sorted(keep - seen))
open(dst, 'w').writelines(out)
PY
  build proj_$g "qq qq > t t~ NP<=1 SMHLOOP=0" "NP<=1" $M-g$g patch
  echo "$@" > $OUT/proj_$g/coefficients.txt
fi
