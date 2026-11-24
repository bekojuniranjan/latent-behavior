#!/usr/bin/env bash
# Short-run capture wrapper. Run this on the TARGET (or a tap node) in
# one shell, then launch the matching tool on the attacker in another.
# Usage:  ./capture.sh <toolname>       e.g.  ./capture.sh scapy
# Writes <toolname>.pcap. Stops at COUNT packets or DURATION seconds,
# whichever comes first — same length for every tool.
set -euo pipefail
source "$(dirname "$0")/../params.env"

name="${1:?usage: capture.sh <toolname>}"
# out="${name}.pcap"
out="/shared/${name}.pcap"

# BPF: SYN set AND ACK clear  == a pure SYN, no handshake.
BPF='tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'

echo "[capture] $out  filter='$BPF'  stop at ${COUNT} pkts / ${DURATION}s"
timeout "${DURATION}s" \
  tcpdump -i "$IFACE" -w "$out" -c "$COUNT" "$BPF" || true

echo "[capture] wrote $out ($(tcpdump -r "$out" 2>/dev/null | wc -l) packets)"
