#!/usr/bin/env bash
# Runway sweep, cold-start arm (continuity OFF). Usage: run_cold_keep.sh KEEP "TAUS" "SEEDS" OUTNAME   KEEP=0 -> equivalence check vs frozen; KEEP=1 -> CUSUM kept after cold start.
set -uo pipefail
P="$HOME/research/projects/v2x-multiuav-trust"; cd "$P"
bash frozen_v2/verify_frozen.sh || exit 1
set -a; . frozen_v2/frozen.env; set +a
KEEP="$1"; TAUS="$2"; SEEDS="$3"; NAME="$4"
done_ok() { local f="$1"; [ -s "$f" ] && grep -q "SIMULATION COMPLETE" "$f" && [ "$(grep -c "\[PAYOFF\]" "$f")" -ge 10 ]; }
for tau in $TAUS; do
  d="$P/results_v2/grid_cold/${NAME}_tau${tau}_OFF"; mkdir -p "$d"
  for s in $SEEDS; do
    log="$d/OFF_seed${s}_crossrel.log"
    if done_ok "$log"; then echo "[skip] $log"; continue; fi
    rm -f "$log"; dur=$(python3 -c "print(2*$tau)"); t=$(date +%s)
    COLD_KEEP_CUSUM=$KEEP MODE=OFF SEED=$s NCARS=10 ATTACK_RATE=50 ATTACK_TYPE=5 SIMTIME=40 PKT_DROP_RATE=1 CUSUM_MU0=0.2 \
      ATTACK_CROSSING_OFFSET_SEC=-1.5 ATTACK_CROSSING_DURATION_SEC=$dur OUTDIR="$d" \
      bash scripts/run_crossing_cusumcold.sh > "$d/OFF_seed${s}.stdout" 2>&1
    echo "$(date +%T) $NAME tau=$tau seed=$s rc=$? $(( $(date +%s)-t ))s complete=$(done_ok "$log" && echo yes || echo NO)"
  done
done
echo COLD_DONE
