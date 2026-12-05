#!/usr/bin/env bash
# Scout (capped, not results): few seeds of each mismatched cell under frozen config F. Resumable.
set -uo pipefail
P="$HOME/research/projects/v2x-multiuav-trust"; cd "$P"
bash frozen_v2/verify_frozen.sh || exit 1
set -a; . frozen_v2/frozen.env; set +a
S="$P/results_v2/grid"; mkdir -p "$S"
CODE=$(sha256sum frozen_v2/sim/*optimized pipeline/edge/edge_ai_server_v91_handover_defense_hybrid_veremi.py | cut -c1-12 | tr '\n' ' ')

done_ok() { # strict: SIMULATION COMPLETE and PAYOFF lines for every car
  local f="$1" n="$2"; [ -s "$f" ] && grep -q "SIMULATION COMPLETE" "$f" && [ "$(grep -c '\[PAYOFF\]' "$f")" -ge "$n" ]
}
# cell NAME NCARS "SEEDS" [VAR=val ...]
cell() {
  local name="$1" n="$2" seeds="$3"; shift 3
  local d="$S/$name"; mkdir -p "$d"
  ( env "$@" NCARS="$n" bash -c 'echo "code: '"$CODE"'"; echo "cell '"$name"' $(date -Is)"; env | grep -E "^(ATTACK_|NCARS|SIMTIME|PKT_DROP|HTD_|CUSUM_|VEREMI_|EDGE_OVERLAP|DISABLE|MODE|LATE_FLIP)" | sort' ) > "$d/env.txt"
  for s in $seeds; do
    local log="$d/ON_seed${s}_x560_720_t${SIMTIME}.log"
    if done_ok "$log" "$n"; then echo "[skip] $name seed $s"; continue; fi
    rm -f "$log"; t=$(date +%s)
    env "$@" NCARS="$n" SEED="$s" OUTDIR="$d" ATTACK_TYPE=5 bash scripts/run_handover_tunable.sh > "$d/seed${s}.stdout" 2>&1
    echo "$(date +%T) $name seed=$s rc=$? $(( $(date +%s)-t ))s complete=$(done_ok "$log" "$n" && echo yes || echo NO)"
  done
}
SEEDS="1 2 3 4 5 6 7 8 9 10 11 12 13 14 15"
cross() { # tau mode seed ; loss 1% = old default of these runners
  local tau="$1" mode="$2" s="$3" d="$S/cross_tau${1}_${2}"; mkdir -p "$d"
  local log="$d/${mode}_seed${s}_crossrel.log"
  if done_ok "$log" 10; then echo "[skip] $log"; return; fi
  rm -f "$log"; local dur; dur=$(python3 -c "print(2*$tau)"); t=$(date +%s)
  MODE=$mode SEED=$s NCARS=10 ATTACK_RATE=50 ATTACK_TYPE=5 SIMTIME=40 PKT_DROP_RATE=1 CUSUM_MU0=0.2 \
    ATTACK_CROSSING_OFFSET_SEC=-1.5 ATTACK_CROSSING_DURATION_SEC=$dur OUTDIR="$d" \
    bash scripts/run_crossing_relative_stress.sh > "$d/${mode}_seed${s}.stdout" 2>&1
  echo "$(date +%T) cross tau=$tau $mode seed=$s rc=$? $(( $(date +%s)-t ))s complete=$(done_ok "$log" 10 && echo yes || echo NO)"
}
# 1 packet loss (DROP0 and DROP20 = scout pilot_cusumON_loss0/20, same runner and config, reused)
cell pl_DROP5  10 "$SEEDS" PKT_DROP_RATE=5
cell pl_DROP10 10 "$SEEDS" PKT_DROP_RATE=10
# 2 clean safety (attackRate 0, 1% default loss)
cell clean_loss1 10 "$SEEDS" ATTACK_RATE=0 PKT_DROP_RATE=1
# 3 delta sensitivity at the 1% default loss of the old runs (0.3 cell doubles as attack-rate 50)
for dl in 0.1 0.3 0.5 0.7 1.0; do cell delta_$dl 10 "$SEEDS" HTD_DISCOUNT=$dl PKT_DROP_RATE=1; done
# 4 attack rate (malicious-vehicle percentage), 1% default loss
for ar in 20 70 80; do cell ar${ar} 10 "$SEEDS" ATTACK_RATE=$ar PKT_DROP_RATE=1; done
# 5 handover runway sweep
for tau in 1.0 1.1 1.2 1.3 1.4 1.5; do for mode in ON OFF; do for s in $SEEDS; do cross $tau $mode $s; done; done; done
# 6 scalability, 0% loss, last (long runs)
for n in 20 30 50; do cell scal_N$n $n "$SEEDS" PKT_DROP_RATE=0; done
echo GRID_DONE
