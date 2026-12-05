#!/usr/bin/env bash
# Scout (capped, not results): few seeds of each mismatched cell under frozen config F. Resumable.
set -uo pipefail
P="$HOME/research/projects/v2x-multiuav-trust"; cd "$P"
bash frozen_v2/verify_frozen.sh || exit 1
set -a; . frozen_v2/frozen.env; set +a
S="$P/results_v2/scout"; mkdir -p "$S"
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
# handover sweep scout: tau 1.0/1.5, ON/OFF, 3 seeds, frozen detector settings, all attackers scored by label
cross() { # tau mode seed
  local tau="$1" mode="$2" s="$3" d="$S/cross_tau${1}_${2}"; mkdir -p "$d"
  local log="$d/${mode}_seed${s}_crossrel.log"
  if [ -s "$log" ] && grep -q "SIMULATION COMPLETE" "$log" && [ "$(grep -c "\[PAYOFF\]" "$log")" -ge 10 ]; then echo "[skip] $log"; return; fi
  local dur; dur=$(python3 -c "print(2*$tau)"); t=$(date +%s)
  MODE=$mode SEED=$s NCARS=10 ATTACK_RATE=50 ATTACK_TYPE=5 SIMTIME=40 PKT_DROP_RATE=0 CUSUM_MU0=0.2 \
    ATTACK_CROSSING_OFFSET_SEC=-1.5 ATTACK_CROSSING_DURATION_SEC=$dur OUTDIR="$d" \
    bash scripts/run_crossing_relative_stress.sh > "$d/${mode}_seed${s}.stdout" 2>&1
  echo "$(date +%T) cross tau=$tau $mode seed=$s rc=$? $(( $(date +%s)-t ))s"
}
for tau in 1.0 1.5; do for mode in ON OFF; do for s in 1 2 3; do cross $tau $mode $s; done; done; done
# 15-seed CUSUM pilot, AT5, loss 0 and loss 20
for L in 0 20; do
  cell pilot_cusumON_loss$L 10 "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15" PKT_DROP_RATE=$L
  cell pilot_cusumOFF_loss$L 10 "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15" DISABLE_CUSUM=true PKT_DROP_RATE=$L
done
echo SCOUT_PART2_DONE
