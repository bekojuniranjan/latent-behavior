require 'packetfu'
require 'socket'
targets   = (ENV['TARGETS'] || '10.0.0.11 10.0.0.12').split
port      = (ENV['PORT']  || 80).to_i
rate      = (ENV['RATE']  || 30).to_f
count     = (ENV['COUNT'] || 900).to_i
randomize = (ENV['RANDOMIZE'] || 'off').downcase == 'on'
iface     = ENV['IFACE'] || 'eth0'
src_mac = File.read("/sys/class/net/#{iface}/address").strip
src_ip  = Socket.getifaddrs.find { |i| i.name == iface && i.addr && i.addr.ipv4? }.addr.ip_address
def mac_for(ip)
  system("ping -c1 -W1 #{ip} >/dev/null 2>&1")
  File.readlines("/proc/net/arp").each do |l|
    f = l.split
    return f[3] if f[0] == ip && f[3] =~ /:/ && f[3] != "00:00:00:00:00:00"
  end
  "ff:ff:ff:ff:ff:ff"
end
dmac = {}
targets.each { |t| dmac[t] = mac_for(t) }
interval = 1.0 / rate
puts "[msf/packetfu] #{count} SYN -> #{targets}:#{port} @ #{rate}pps rand=#{randomize}"
start = Time.now
count.times do |i|
  dst = targets[i % targets.length]
  pkt = PacketFu::TCPPacket.new
  pkt.eth_saddr     = src_mac
  pkt.eth_daddr     = dmac[dst]
  pkt.ip_saddr      = src_ip
  pkt.ip_daddr      = dst
  pkt.tcp_dst       = port
  pkt.tcp_src       = randomize ? rand(1024..65535) : 40000
  pkt.tcp_flags.syn = 1
  pkt.tcp_flags.ack = 0
  pkt.recalc
  pkt.to_w(iface)
  t = start + (i + 1) * interval
  now = Time.now
  sleep(t - now) if t > now
end
el = Time.now - start
puts "[msf/packetfu] done: #{count} pkts in #{el.round(1)}s (~#{(count / el).round} pps)"