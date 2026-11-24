#!/usr/bin/env python3
"""
Tool 1 of 6 — Scapy.  Matched TCP SYN task.
Reads matched params from the environment (source ../params.env first).
Sends COUNT SYN packets, round-robin across TARGETS, paced to RATE pps.
Leaves TTL / IP ID / window / options at Scapy defaults (that is the
signal being measured — do NOT set them here).
"""
import os, time, itertools
from scapy.all import IP, TCP, RandShort, send

targets   = os.environ.get("TARGETS", "10.0.0.11 10.0.0.12").split()
port      = int(os.environ.get("PORT", 80))
rate      = float(os.environ.get("RATE", 100))
count     = int(os.environ.get("COUNT", 3000))
randomize = os.environ.get("RANDOMIZE", "off").lower() == "on"

interval = 1.0 / rate
rr = itertools.cycle(targets)
print(f"[scapy] {count} SYN -> {targets}:{port} @ {rate}pps rand={randomize}")

start = time.perf_counter()
for i in range(count):
    dst  = next(rr)
    sport = RandShort() if randomize else 40000          # fixed sport when off
    pkt  = IP(dst=dst) / TCP(sport=sport, dport=port, flags="S")
    send(pkt, verbose=0)
    # pace: sleep until the i-th packet's scheduled time
    target_t = start + (i + 1) * interval
    now = time.perf_counter()
    if target_t > now:
        time.sleep(target_t - now)

elapsed = time.perf_counter() - start
print(f"[scapy] done: {count} pkts in {elapsed:.1f}s "
      f"(~{count/elapsed:.0f} pps)")
