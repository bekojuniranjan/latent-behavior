# SYN-task tool comparison lab

Six tools — **Scapy, hping3, Metasploit/Rex(PacketFu), masscan, ZMap, Go/gopacket** —
run the *same* matched TCP SYN task against the *same* lab targets, so you can
capture each and compare the packet-construction fields they leave behind.

> **Scope.** Everything is lab-internal: private `10.0.0.0/24` targets on an
> isolated network with no route out. These scripts only stay legitimate
> against containers you own inside this emulator. Do not repoint them at any
> host you don't control — the same SYN task becomes a denial-of-service attack.

## What is matched vs. what is measured

| Kept identical (set in `params.env`) | Left at each tool's default (recorded, not matched) |
|---|---|
| Attack = TCP SYN (SYN set, no handshake) | TTL |
| Target IPs / port | IP ID pattern |
| Send rate (100 pps, Scapy's ceiling) | TCP window size |
| Length (30 s = 3000 pkts) | TCP options |
| Randomization on/off | Source-port pattern |

Change any matched value in **`params.env` only** so all six stay in step.

## Setup — Docker (simplest)

```bash
cd synlab
docker compose build          # builds the attacker image with all six tools
docker compose up -d          # starts attacker + two targets on isolated net
docker exec -it synlab-attacker bash
```

## Setup — Kathara

```bash
cd synlab
docker build -f Dockerfile.attacker -t synlab-attacker .   # build attacker image
kathara lstart                # reads lab.conf, starts all three nodes
kathara connect attacker
```

## Run one tool (same pattern for all six)

Two shells on the attacker. **Shell A — start the capture first:**

```bash
source params.env
./capture/capture.sh scapy         # writes scapy.pcap, stops at 3000 pkts / 30 s
```

**Shell B — launch the tool:**

```bash
source params.env
python3 tools/01_scapy_syn.py
```

Then the remaining five, each with its own capture name:

```bash
./capture/capture.sh hping3   &   sudo -E bash    tools/02_hping3_syn.sh
./capture/capture.sh msf      &   ruby            tools/03_msf_syn.rb
./capture/capture.sh masscan  &   sudo -E bash    tools/04_masscan_syn.sh
./capture/capture.sh zmap     &   sudo -E bash    tools/05_zmap_syn.sh
./capture/capture.sh gopacket &   sudo -E ./tools/gopacket_syn
```

```
./capture/capture.sh scapy  & python3 tools/01_scapy_syn.py

./capture/capture.sh hping3   &   bash    tools/02_hping3_syn.sh
./capture/capture.sh msf      &   ruby            tools/03_msf_syn.rb
./capture/capture.sh masscan  &   bash    tools/04_masscan_syn.sh
./capture/capture.sh zmap     &   bash    tools/05_zmap_syn.sh
./capture/capture.sh gopacket &   ./tools/gopacket_syn
```

## Verify every capture

```bash
for f in scapy hping3 msf masscan zmap gopacket; do
  ./capture/analyze.sh "$f.pcap"
done
```

`analyze.sh` confirms the run is right (all SYN, no ACK; correct targets/port;
observed ~100 pps) and prints the fingerprint fields to record.

## Scanner note (masscan / ZMap)

Both are stateless single-packet scanners: one SYN per target, then done. A
2-host list yields 2 packets, not a stream. To get a sustained, rate-matched
run for the field comparison they scan the lab `/24` (`TARGET_CIDR`) at `RATE`.
They still never complete a handshake, so the SYN task holds.

## Odd behaviours to record (checklist item)

- **Metasploit** `auxiliary/dos/tcp/synflood` has **no pps control** — it sends
  flat-out, so it can't be rate-matched. `03_msf_syn.rb` uses the same
  PacketFu/Rex layer but paces it. Keep `03_msf_syn.rc` only to show the
  module's stock behaviour.
- **masscan** randomizes its source port by default with no clean "off" — log
  it as randomization-always-on for that field.
- **Scapy** is the rate ceiling; if `analyze.sh` shows under 100 pps for it,
  lower `RATE` in `params.env` for *all* tools so they stay matched.
- **hping3** is one-target-per-process, so the script splits `RATE`/`COUNT`
  across targets and runs them in parallel.

## Files

```
params.env              matched parameters (edit here only)
lab.conf                Kathara topology
attacker.startup        Kathara node addressing
target1.startup
target2.startup
Dockerfile.attacker     attacker image (all six tools + tshark/tcpdump)
docker-compose.yml      Docker alternative, isolated internal network
tools/01_scapy_syn.py
tools/02_hping3_syn.sh
tools/03_msf_syn.rb      matched (PacketFu, paced)
tools/03_msf_syn.rc      stock module, reference only
tools/04_masscan_syn.sh
tools/05_zmap_syn.sh
tools/06_gopacket_syn.go
capture/capture.sh      short-run capture (same length for all)
capture/analyze.sh      verify + dump fingerprint fields
```
