#!/usr/bin/env bash
# Tool 2 of 6 — hping3.  Matched TCP SYN task.
# hping3 handles one target per process, so to keep the COMBINED rate
# at RATE across N targets we launch one process per target at RATE/N
# and split COUNT evenly. TTL / IP ID / window / options stay default.
set -euo pipefail
source "$(dirname "$0")/../params.env"

read -ra T <<< "$TARGETS"
n=${#T[@]}
per_rate=$(( RATE / n ))            # pps per target
per_count=$(( COUNT / n ))          # packets per target
interval_us=$(( 1000000 / per_rate ))  # -i uX is microseconds between packets

rand_flag=""
[ "$RANDOMIZE" = "on" ] && rand_flag="--rand-source"   # lab subnet only

echo "[hping3] $per_count SYN/target -> ${T[*]}:$PORT @ ${per_rate}pps/target rand=$RANDOMIZE"

pids=()
for tgt in "${T[@]}"; do
  # -S SYN flag, -p dest port, -i uN inter-packet gap, -c count
  hping3 -S -p "$PORT" -i "u${interval_us}" -c "$per_count" $rand_flag "$tgt" &
  pids+=($!)
done
wait "${pids[@]}"
echo "[hping3] done"
