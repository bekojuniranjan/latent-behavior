#!/usr/bin/env bash
# Tool 5 of 6 — ZMap.  Matched TCP SYN task.
# ZMap is also a stateless single-packet scanner. Two isolated-lab fixes:
#   -G <mac>      supply the next-hop MAC (no gateway to auto-detect)
#   -b /dev/null  empty blacklist — ZMap's default blacklist excludes all
#                 private ranges (10/8, 192.168/16), which would exclude
#                 our whole target range.
# TTL / IP ID / window / options stay at ZMap defaults — the signal.
set -euo pipefail
source "$(dirname "$0")/../params.env"

FIRST="${TARGETS%% *}"
ping -c1 -W1 "$FIRST" >/dev/null 2>&1
GMAC=$(awk -v ip="$FIRST" '$1==ip{print $4}' /proc/net/arp)

sport_flag="--source-port=40000"
[ "$RANDOMIZE" = "on" ] && sport_flag=""     # let ZMap vary it

echo "[zmap] SYN scan $TARGET_CIDR:$PORT @ ${RATE}pps for ${DURATION}s (gateway-mac $GMAC)"
timeout "${DURATION}s" \
  zmap -p "$PORT" -r "$RATE" -i "$IFACE" \
    -G "$GMAC" \
    -b /dev/null \
    $sport_flag \
    -o zmap_results.csv "$TARGET_CIDR" || true
echo "[zmap] done (results in zmap_results.csv)"
