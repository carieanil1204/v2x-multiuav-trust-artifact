#!/usr/bin/env bash
# Timing units for the cost gate (docs/RERUN_PLAN.md step 1). One seed each, frozen config.
set -uo pipefail
P="$HOME/research/projects/v2x-multiuav-trust"; cd "$P"
bash frozen_v2/verify_frozen.sh || exit 1
set -a; . frozen_v2/frozen.env; set +a
T="$P/results_v2/timing"; mkdir -p "$T/u1_std" "$T/u2_n50" "$T/u3_cross"

t0() { date +%s; }
report() { echo "=== $(date +%T) END $1 rc=$2 elapsed=$(( $(date +%s) - $3 ))s"; }

# U1: standard run, AT5, 20% loss, 10 cars, SIMTIME 36
echo "=== $(date +%T) START u1_std"; s=$(t0)
ATTACK_TYPE=5 PKT_DROP_RATE=20 SEED=1 OUTDIR="$T/u1_std" bash scripts/run_handover_tunable.sh > "$T/u1_std.stdout" 2>&1
report u1_std $? $s

# U2: heaviest scalability cell, N=50, AT5 default, 0% loss
echo "=== $(date +%T) START u2_n50"; s=$(t0)
NCARS=50 ATTACK_TYPE=5 PKT_DROP_RATE=0 SEED=1 OUTDIR="$T/u2_n50" bash scripts/run_handover_tunable.sh > "$T/u2_n50.stdout" 2>&1
report u2_n50 $? $s

# U3: handover sweep unit: tau=1.5 (duration 3.0), offset -1.5, frozen detector settings, loss 0
echo "=== $(date +%T) START u3_cross"; s=$(t0)
MODE=ON SEED=1 NCARS=10 ATTACK_RATE=50 ATTACK_TYPE=5 SIMTIME=40 PKT_DROP_RATE=0 \
  VEREMI_MODE=hard_only VEREMI_GATE=0.12 CUSUM_INPUT_MODE=veremi CUSUM_H=0.8 CUSUM_MIN_OBS=3 CUSUM_EDGE_MAX=0.50 CUSUM_WARMUP=5 CUSUM_MU0=0.2 \
  ATTACK_CROSSING_OFFSET_SEC=-1.5 ATTACK_CROSSING_DURATION_SEC=3.0 OUTDIR="$T/u3_cross" \
  bash scripts/run_crossing_relative_stress.sh > "$T/u3_cross.stdout" 2>&1
report u3_cross $? $s
echo TIMING_DONE
