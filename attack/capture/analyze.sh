#!/usr/bin/env bash
# Verify one capture and dump the fingerprint fields.
# Usage:  ./analyze.sh scapy.pcap
# Checks: right protocol (all SYN, no ACK), right targets, right port,
# observed rate; then prints the per-tool default fields you are
# measuring (TTL, IP ID behaviour, window, TCP options, source port).
set -euo pipefail
pcap="${1:?usage: analyze.sh <file.pcap>}"

echo "=== $pcap ==="
total=$(tshark -r "$pcap" 2>/dev/null | wc -l)
echo "packets:            $total"

# 1. Protocol check — every packet must be SYN-only (flags == 0x002)
nonsyn=$(tshark -r "$pcap" -Y 'tcp.flags != 0x002' 2>/dev/null | wc -l)
echo "non-SYN packets:    $nonsyn   (must be 0)"

# 2. Targets and port actually hit
echo -n "target IPs:         "; tshark -r "$pcap" -T fields -e ip.dst 2>/dev/null | sort -u | paste -sd' '
echo -n "target ports:       "; tshark -r "$pcap" -T fields -e tcp.dstport 2>/dev/null | sort -un | paste -sd' '

# 3. Observed rate from first/last timestamp
read -r first last < <(tshark -r "$pcap" -T fields -e frame.time_epoch 2>/dev/null | awk 'NR==1{f=$1} {l=$1} END{print f, l}')
span=$(awk "BEGIN{print $last-$first}")
awk "BEGIN{ if ($span>0) printf \"observed rate:      %.0f pps (%d pkts / %.1fs)\n\", $total/$span, $total, $span }"

echo "--- fingerprint fields (tool defaults — record these) ---"
echo -n "TTL values:         "; tshark -r "$pcap" -T fields -e ip.ttl 2>/dev/null | sort -un | paste -sd' '
echo -n "IP ID (first 5):    "; tshark -r "$pcap" -T fields -e ip.id 2>/dev/null | head -5 | paste -sd' '
echo -n "TCP window (uniq):  "; tshark -r "$pcap" -T fields -e tcp.window_size_value 2>/dev/null | sort -un | paste -sd' '
echo -n "src ports (uniq n): "; tshark -r "$pcap" -T fields -e tcp.srcport 2>/dev/null | sort -u | wc -l
echo -n "TCP options (1st):  "; tshark -r "$pcap" -T fields -e tcp.options 2>/dev/null | head -1
echo
