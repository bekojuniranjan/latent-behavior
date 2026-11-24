// Tool 6 of 6 — Go + gopacket.  Matched TCP SYN task.
//
// Builds the SYN by hand with gopacket/layers and sends it on the lab
// interface, paced to RATE for DURATION. Only the fields the assignment
// says to keep identical are set (dst, dport, SYN flag, sport pattern).
// TTL / IP ID / window / options are left at the values below AS THIS
// TOOL's defaults and recorded — do not try to match them to the others.
//
// Build:  go mod init synlab && go get github.com/google/gopacket
//         go build -o gopacket_syn 06_gopacket_syn.go
// Run:    source ../params.env && sudo -E ./gopacket_syn
package main

import (
	"log"
	"math/rand"
	"net"
	"os"
	"strconv"
	"strings"
	"time"

	"github.com/google/gopacket"
	"github.com/google/gopacket/layers"
	"github.com/google/gopacket/pcap"
)

func envOr(k, d string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return d
}

func main() {
	targets := strings.Fields(envOr("TARGETS", "10.0.0.11 10.0.0.12"))
	port, _ := strconv.Atoi(envOr("PORT", "80"))
	rate, _ := strconv.Atoi(envOr("RATE", "100"))
	count, _ := strconv.Atoi(envOr("COUNT", "3000"))
	randomize := strings.ToLower(envOr("RANDOMIZE", "off")) == "on"
	iface := envOr("IFACE", "eth0")

	handle, err := pcap.OpenLive(iface, 65536, false, pcap.BlockForever)
	if err != nil {
		log.Fatal(err)
	}
	defer handle.Close()

	// Resolve the attacker's own address/MAC on the lab iface.
	ifi, _ := net.InterfaceByName(iface)
	addrs, _ := ifi.Addrs()
	var srcIP net.IP
	for _, a := range addrs {
		if ipn, ok := a.(*net.IPNet); ok && ipn.IP.To4() != nil {
			srcIP = ipn.IP.To4()
			break
		}
	}
	srcMAC := ifi.HardwareAddr

	opts := gopacket.SerializeOptions{FixLengths: true, ComputeChecksums: true}
	interval := time.Second / time.Duration(rate)
	ticker := time.NewTicker(interval)
	defer ticker.Stop()

	log.Printf("[gopacket] %d SYN -> %v:%d @ %dpps rand=%v", count, targets, port, rate, randomize)
	start := time.Now()
	for i := 0; i < count; i++ {
		<-ticker.C
		dst := net.ParseIP(targets[i%len(targets)]).To4()

		sport := layers.TCPPort(40000) // fixed when off
		if randomize {
			sport = layers.TCPPort(1024 + rand.Intn(64000))
		}

		eth := &layers.Ethernet{SrcMAC: srcMAC, DstMAC: net.HardwareAddr{0xff, 0xff, 0xff, 0xff, 0xff, 0xff}, EthernetType: layers.EthernetTypeIPv4}
		ip := &layers.IPv4{Version: 4, TTL: 64, Protocol: layers.IPProtocolTCP, SrcIP: srcIP, DstIP: dst}
		tcp := &layers.TCP{SrcPort: sport, DstPort: layers.TCPPort(port), SYN: true, Window: 14600}
		tcp.SetNetworkLayerForChecksum(ip)

		buf := gopacket.NewSerializeBuffer()
		if err := gopacket.SerializeLayers(buf, opts, eth, ip, tcp); err != nil {
			log.Fatal(err)
		}
		if err := handle.WritePacketData(buf.Bytes()); err != nil {
			log.Fatal(err)
		}
	}
	el := time.Since(start).Seconds()
	log.Printf("[gopacket] done: %d pkts in %.1fs (~%.0f pps)", count, el, float64(count)/el)
}
