#!/usr/bin/env bash
# Run on a disposable Linux host. All generated packets stay on a private veth.
set -euo pipefail
[[ $EUID == 0 ]] || { echo 'Run as root inside the disposable Linux VM'; exit 1; }
for tool in ip dnsmasq busybox tshark tcpdump python3 ping curl dig nft; do command -v "$tool" >/dev/null; done
a=pta-client-$$
b=pta-server-$$
tmp=$(mktemp -d)
created=()
cleanup(){
  for ns in "${created[@]}"; do
    ip netns pids "$ns" | xargs -r kill 2>/dev/null || true
    ip netns del "$ns"
  done
  rm -rf "$tmp"
}
trap cleanup EXIT
for ns in "$a" "$b"; do
 ip netns add "$ns"
 created+=("$ns")
 ip -n "$ns" link set lo up
done
client(){ ip netns exec "$a" "$@"; }
server(){ ip netns exec "$b" "$@"; }
ip -n "$a" link add lan0 type veth peer name peer0 netns "$b"
ip -n "$a" link set lan0 up
ip -n "$b" link set peer0 up
ip -n "$b" addr add 192.0.2.1/24 dev peer0
# Do not modify the host resolver, routes, firewall or DHCP lease files.
server dnsmasq --no-daemon --conf-file=/dev/null --no-resolv --no-hosts --bind-interfaces --interface=peer0 --user=root --group=root --local=/test/ --address=/portal.test/192.0.2.1 --dhcp-range=192.0.2.25,192.0.2.25,255.255.255.0,1h --dhcp-leasefile="$tmp/leases" --no-ping >"$tmp/dns.log" 2>&1 &
printf 'Pretoria lab portal\n' >"$tmp/index.html"
server python3 -m http.server 8080 --directory "$tmp" --bind 192.0.2.1 >"$tmp/web.log" 2>&1 &
ip netns exec "$a" tcpdump -Z root -i lan0 -U -w "$tmp/wire.pcap" 'arp or ip' &
cap=$!
sleep 1
client busybox udhcpc -n -q -t 4 -i lan0 -s /bin/true
grep -q '192.0.2.25' "$tmp/leases"
ip -n "$a" addr add 192.0.2.25/24 dev lan0
client ping -c 2 192.0.2.1
client dig @192.0.2.1 missing.test A +noedns | grep 'status: NXDOMAIN'
client dig @192.0.2.1 portal.test A +short | grep '192.0.2.1'
# Drop echoes in the server namespace and one initial SYN to demonstrate retry.
server nft -f - <<'NFT'
table ip exercise {
 chain local_in {
  type filter hook input priority 0; policy accept;
  icmp type echo-request counter drop
  tcp dport 8080 tcp flags syn limit rate 1/minute burst 1 packets counter drop
 }
}
NFT
if client ping -c 1 -W 1 192.0.2.1; then exit 1; fi
client curl --noproxy '*' --max-time 8 -fsS http://192.0.2.1:8080/ | grep 'Pretoria lab portal'
server nft list table ip exercise
server nft delete table ip exercise
client ping -c 1 192.0.2.1
sleep 2
kill -INT "$cap"
wait "$cap" || true
out=$(mktemp -d ./capture-XXXXXXXX)
cp "$tmp/wire.pcap" "$out/wire.pcap"
tshark -n -r "$out/wire.pcap" >"$out/frames.txt"
cat "$out/frames.txt"
for filter in 'dhcp.option.dhcp == 1' 'dhcp.option.dhcp == 2' 'dhcp.option.dhcp == 3' 'dhcp.option.dhcp == 5' 'arp.opcode == 2' 'dns.flags.rcode == 3' 'icmp.type == 0' 'tcp.flags.syn == 1 && tcp.flags.ack == 1' 'tcp.analysis.retransmission' 'http.response.code == 200'; do
  test -n "$(tshark -n -r "$out/wire.pcap" -Y "$filter" -T fields -e frame.number)"
  echo "PASS $filter"
done
echo "$out"
if [[ -n ${SUDO_UID:-} ]]; then chown -R "$SUDO_UID:$SUDO_GID" "$out"; fi
