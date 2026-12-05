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
cell clean_loss1 10 "1 2 3"   ATTACK_RATE=0 PKT_DROP_RATE=1
cell cusumoff_loss0 10 "1 2 3 4 5" DISABLE_CUSUM=true PKT_DROP_RATE=0
cell delta10_loss0 10 "1 2 3 4 5" HTD_DISCOUNT=1.0 PKT_DROP_RATE=0
for ar in 20 70 80; do cell ar${ar}_loss0 10 "1 2 3" ATTACK_RATE=$ar PKT_DROP_RATE=0; done
cell loss5 10 "1 2 3 4 5" PKT_DROP_RATE=5
cell loss10 10 "1 2 3 4 5" PKT_DROP_RATE=10
cell n20_loss0 20 "1 2" PKT_DROP_RATE=0
echo SCOUT_PART1_DONE
