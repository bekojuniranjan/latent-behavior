#!/usr/bin/env bash
# Tool 4 of 6 — masscan.  Matched TCP SYN task.
# masscan is a STATELESS SYN SCANNER: it emits one SYN per target:port
# across a range and never completes a handshake. On an ISOLATED lab
# (no gateway) masscan refuses to send unless given a next-hop MAC, so
# we resolve target1's MAC and pass it with --router-mac.
# TTL / IP ID / window / options stay at masscan defaults — the signal.
set -euo pipefail

TARGETS="10.0.0.11 10.0.0.12"
TARGET_CIDR="10.0.0.0/24"
PORT=80
RATE=100
DURATION=30
COUNT=3000
RANDOMIZE=off
IFACE=eth0

FIRST="${TARGETS%% *}"                       # first target IP
ping -c1 -W1 "$FIRST" >/dev/null 2>&1        # populate ARP cache
RMAC=$(awk -v ip="$FIRST" '$1==ip{print $4}' /proc/net/arp)

echo "[masscan] SYN scan $TARGET_CIDR:$PORT @ ${RATE}pps for ${DURATION}s (router-mac $RMAC)"
timeout "${DURATION}s" \
  masscan -p"$PORT" "$TARGET_CIDR" \
    --rate "$RATE" \
    -e "$IFACE" \
    --router-mac "$RMAC" \
    --wait 0 \
    -oL masscan_results.txt || true
echo "[masscan] done (results in masscan_results.txt)"
