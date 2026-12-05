#!/usr/bin/env bash
# Run before every batch: live code must equal the frozen copy.
P="$HOME/research/projects/v2x-multiuav-trust"; F="$P/frozen_v2"; bad=0
chk(){ cmp -s "$1" "$2" || { echo "DIFF $1"; bad=1; }; }
chk "$P/ns-allinone-3.41/ns-3.41/scratch/unified_v91_multiuav_handover_defense.cc" "$F/sim/unified_v91_multiuav_handover_defense.cc"
chk "$P/ns-allinone-3.41/ns-3.41/build/scratch/ns3.41-unified_v91_multiuav_handover_defense-optimized" "$F/sim/ns3.41-unified_v91_multiuav_handover_defense-optimized"
for d in edge bridge cloud coordinator configs; do for f in "$F/pipeline/$d"/*; do [ -f "$f" ] && chk "$P/pipeline/$d/$(basename $f)" "$f"; done; done
for f in "$F"/scripts/*; do chk "$P/scripts/$(basename $f)" "$f"; done
[ $bad = 0 ] && echo "FROZEN OK" || { echo "FROZEN MISMATCH"; exit 1; }
