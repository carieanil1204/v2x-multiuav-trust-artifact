#!/usr/bin/env bash
# Scout (capped, not results): few seeds of each mismatched cell under frozen config F. Resumable.
set -uo pipefail
P="$HOME/research/projects/v2x-multiuav-trust"; cd "$P"
bash frozen_v2/verify_frozen.sh || exit 1
set -a; . frozen_v2/frozen.env; set +a
S="${OUT:-$P/results_v2/grid_at}"; mkdir -p "$S"
CODE=$(sha256sum frozen_v2/sim/*optimized pipeline/edge/edge_ai_server_v91_handover_defense_hybrid_veremi.py | cut -c1-12 | tr '\n' ' ')

done_ok() { # strict: SIMULATION COMPLETE and PAYOFF lines for every car
  local f="$1" n="$2"; [ -s "$f" ] && grep -q "SIMULATION COMPLETE" "$f" && [ "$(grep -c '\[PAYOFF\]' "$f")" -ge "$n" ]
}
# cell NAME NCARS "SEEDS" [VAR=val ...]
cell() {
  local name="$1" n="$2" seeds="$3"; shift 3
  local d="$S/$name"; mkdir -p "$d"
  ( env "$@" NCARS="$n" bash -c 'echo "code: '"$CODE"'"; echo "cell '"$name"' $(date -Is)"; env | grep -E "^(AT=|ATTACK_|NCARS|SIMTIME|PKT_DROP|HTD_|CUSUM_|VEREMI_|EDGE_OVERLAP|DISABLE|MODE|LATE_FLIP)" | sort' ) > "$d/env.txt"
  for s in $seeds; do
    local log="$d/ON_seed${s}_x560_720_t${SIMTIME}.log"
    if done_ok "$log" "$n"; then echo "[skip] $name seed $s"; continue; fi
    rm -f "$log"; t=$(date +%s)
    env "$@" NCARS="$n" SEED="$s" OUTDIR="$d" ATTACK_TYPE="${AT:-5}" bash scripts/run_handover_tunable.sh > "$d/seed${s}.stdout" 2>&1
    echo "$(date +%T) $name seed=$s rc=$? $(( $(date +%s)-t ))s complete=$(done_ok "$log" "$n" && echo yes || echo NO)"
  done
}
SEEDS="${SEEDS:-1 2 3 4 5 6 7 8 9 10 11 12 13 14 15}"
# attack variants AT0-AT4 x loss 0/10/20 (AT5 = pilot_cusumON_loss0/20 and pl_DROP10, reused, same frozen config)
for at in ${ATS:-0 1 2 3 4}; do for dr in 0 10 20; do
  d="$S/at${at}_DROP${dr}"; AT=$at cell at${at}_DROP${dr} 10 "$SEEDS" PKT_DROP_RATE=$dr
done; done
# overlap guard OFF arm, AT5 loss 20 (guard ON arm = pilot_cusumON_loss20)
if [ -z "${SKIP_OVL:-}" ]; then cell ovl_OFF_DROP20 10 "$SEEDS" EDGE_OVERLAP_BAN_GUARD=0 PKT_DROP_RATE=20; fi
echo AT_GRID_DONE
