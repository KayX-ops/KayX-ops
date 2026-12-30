#!/usr/bin/env bash
# A private namespace per endpoint. Never touch the host route table.
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID == 0 ]] || { echo "Use sudo on a disposable Linux VM."; exit 1; }
for t in ip nft bird birdc dnsmasq python3 ping; do command -v "$t" >/dev/null || { echo "Missing $t"; exit 1; }; done
tmp=$(mktemp -d)
export LAB="pta-$$" OUT="$tmp/evidence"
mkdir "$OUT"
ns(){ local name=$1; shift; ip netns exec "$LAB-$name" "$@"; }
created=()
cleanup(){
 set +e
 for n in "${created[@]}"; do ip netns pids "$n" | xargs -r kill; done
 for n in "${created[@]}"; do ip netns del "$n"; done
 cp "$tmp"/*.log "$OUT/" 2>/dev/null
 dest="run-$(date -u +%Y%m%dT%H%M%SZ)-$$"
 mv -T "$OUT" "$dest"
 echo "Evidence: $dest"
 rm -rf "$tmp"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
for n in till edge provider; do
 ip netns add "$LAB-$n"; created+=("$LAB-$n"); ns "$n" ip link set lo up
done
link(){
 ns "$1" ip link add "$2" type veth peer name "$5"
 ns "$1" ip link set "$5" netns "$LAB-$4"
 ns "$1" ip addr add "$3" dev "$2"; ns "$1" ip link set "$2" up
 ns "$4" ip addr add "$6" dev "$5"; ns "$4" ip link set "$5" up
}
link till eth0 10.20.0.10/24 edge lan 10.20.0.1/24
link edge primary 192.0.2.1/30 provider uplink 192.0.2.2/30
link edge backup 198.51.100.1/30 provider standby 198.51.100.2/30
for i in 11 12; do ns till ip addr add 10.20.0.$i/24 dev eth0; done
ns till ip route add default via 10.20.0.1
ns provider ip addr add 203.0.113.10/32 dev lo
ns edge sysctl -qw net.ipv4.ip_forward=1
for i in all backup primary; do ns edge sysctl -qw net.ipv4.conf.$i.rp_filter=2; done
# Probes have independent paths. Do not leak failed probes onto the other WAN.
for spec in '11 primary 192.0.2.2' '12 backup 198.51.100.2' '10 primary 192.0.2.2'; do
 read -r i dev via <<<"$spec"
 ns edge ip route add table 1$i 203.0.113.10/32 via "$via" dev "$dev" onlink
 ns edge ip rule add pref 1$i from 10.20.0.$i to 203.0.113.10 lookup 1$i
 ns edge ip rule add pref 2$i from 10.20.0.$i to 203.0.113.10 unreachable
done
ns edge nft -f - <<'NFT'
table ip branch {
 chain forward {
  type filter hook forward priority filter; policy drop;
  ct state established,related accept
  iifname "lan" ip saddr 10.20.0.0/24 ip daddr 203.0.113.10 udp dport 53 accept
  iifname "lan" ip saddr 10.20.0.0/24 ip daddr 203.0.113.10 tcp dport 8080 accept
 }
 chain post {
  type nat hook postrouting priority srcnat; policy accept;
  oifname "primary" ip saddr 10.20.0.0/24 counter masquerade
  oifname "backup" ip saddr 10.20.0.0/24 counter masquerade
 }
}
NFT
ns provider nft 'add table ip faults'
ns provider nft 'add chain ip faults input { type filter hook input priority filter; policy accept; }'
for n in edge provider; do
 if [[ $n == edge ]]; then
  id=1; dev=primary; export_rule=none
  extra='protocol static reserve { ipv4 { preference 50; }; route 203.0.113.0/24 via 198.51.100.2; }'
 else
  id=2; dev=uplink; export_rule='where net = 203.0.113.0/24'
  extra='protocol static service_net { ipv4; route 203.0.113.0/24 blackhole; }'
 fi
 cat > "$tmp/$n.conf" <<BIRD
router id 10.255.0.$id;
protocol device { scan time 1; }
protocol kernel { ipv4 { import none; export all; }; scan time 1; }
$extra
protocol ospf v2 backbone {
 ipv4 { import all; export $export_rule; };
 area 0 { interface "$dev" { type pointopoint; hello 1; dead 4; }; };
}
BIRD
 ns "$n" bird -d -c "$tmp/$n.conf" -s "$tmp/$n.sock" -P "$tmp/$n.pid" > "$tmp/$n.log" 2>&1 &
done
ns provider dnsmasq --no-daemon --no-resolv --no-hosts --conf-file=/dev/null --address=/orders.test/203.0.113.10 > "$tmp/dns.log" 2>&1 &
ns provider python3 -u service.py >"$tmp/http.log" 2>&1 &
for i in {1..40}; do
 if ns edge ip route get 203.0.113.10 | grep -q 'via 192.0.2.2' && ns edge birdc -s "$tmp/edge.sock" show ospf neighbors | grep -qi full; then break; fi
 sleep 1
done
ns edge birdc -s "$tmp/edge.sock" show ospf neighbors | tee "$OUT/ospf.txt" | grep -i full
ns edge ip route get 203.0.113.10 | grep 'via 192.0.2.2'
ns edge ip rule show > "$OUT/rules.txt"
ns edge nft list ruleset > "$OUT/firewall.txt"
echo "Lab $LAB ready"
python3 -u controller.py "$@"
