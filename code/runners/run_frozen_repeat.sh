#!/usr/bin/env bash
set -uo pipefail
P="$HOME/research/projects/v2x-multiuav-trust"; cd "$P"
bash frozen_v2/verify_frozen.sh || exit 1
set -a; . frozen_v2/frozen.env; set +a
d="$P/results_v2/grid_cold/frozen_repeat_tau1.3_OFF"; mkdir -p "$d"
MODE=OFF SEED=1 NCARS=10 ATTACK_RATE=50 ATTACK_TYPE=5 SIMTIME=40 PKT_DROP_RATE=1 CUSUM_MU0=0.2 ATTACK_CROSSING_OFFSET_SEC=-1.5 ATTACK_CROSSING_DURATION_SEC=2.6 OUTDIR="$d" bash scripts/run_crossing_relative_stress.sh > "$d/OFF_seed1.stdout" 2>&1
echo "repeat rc=$? $(date +%T)"
