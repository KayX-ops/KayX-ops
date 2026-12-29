#!/usr/bin/env bash
# Run on a clean Ubuntu VM with bird2, nftables, curl and Python.
set -euo pipefail
cd "$(dirname "$0")"
source ../netlab.sh
nodes customer edge isp
cable customer eth0 edge lan0
cable edge primary isp upstream
cable edge backup isp standby
port customer eth0 10.20.0.10/24
port edge lan0 10.20.0.1/24
port edge primary 192.0.2.1/30
port isp upstream 192.0.2.2/30
port edge backup 198.51.100.1/30
port isp standby 198.51.100.2/30
ns isp ip addr add 203.0.113.10/24 dev lo
ns customer ip route add default via 10.20.0.1
ns edge sysctl -qw net.ipv4.ip_forward=1
for n in edge isp; do
 if [[ "$n" == edge ]]; then
  id=1; dev=primary
  extra='protocol static fallback { ipv4 { preference 50; }; route 203.0.113.0/24 via 198.51.100.2; route 0.0.0.0/0 via 198.51.100.2; }'
  export_rule='none'
 else
  id=2; dev=upstream
  extra='protocol static service_net { ipv4; route 203.0.113.0/24 blackhole; }'
  export_rule='where net = 203.0.113.0/24'
 fi
 cat >"$tmp/$n.conf" <<BIRD
router id 10.255.0.$id;
protocol device { scan time 1; }
protocol kernel { ipv4 { import none; export all; }; scan time 1; }
$extra
protocol ospf v2 backbone {
 ipv4 { import all; export $export_rule; };
 area 0 {
   interface "$dev" { type pointopoint; hello 1; dead 4; };
 };
}
BIRD
 ip netns exec "mk-$$-$n" bird -d -c "$tmp/$n.conf" -s "$tmp/$n.sock" -P "$tmp/$n.pid" >"$tmp/$n.log" 2>&1 &
done
mkdir "$tmp/site"
echo 'Pretoria customer online' >"$tmp/site/index.html"
ip netns exec "mk-$$-isp" python3 -u -m http.server 8080 --bind 203.0.113.10 --directory "$tmp/site" >"$tmp/access" 2>&1 &
path(){
 for i in {1..35}; do
   if ns edge ip route get 203.0.113.10 | grep "via $1 "; then return 0; fi
   sleep 1
 done
 cat "$tmp/"*.log
 return 1
}
nat(){
 ns edge nft -f - <<RULES
table ip pat {
 chain post {
  type nat hook postrouting priority srcnat; policy accept;
  oifname "$1" ip saddr 10.20.0.0/24 counter masquerade
 }
}
RULES
}
fetch(){ ns customer curl --noproxy '*' -fsS --max-time 3 http://203.0.113.10:8080/; }
nat primary
path 192.0.2.2
ns edge birdc -s "$tmp/edge.sock" show ospf neighbors | grep -i full
fetch
grep '192.0.2.1 ' "$tmp/access"
echo 'PASS primary OSPF and translated HTTP'
ns edge ip link set primary down
path 198.51.100.2
ns edge ping -c1 -W2 203.0.113.10
if fetch; then exit 1; else [[ $? == 28 ]]; fi
echo 'PASS router reachable but customer TCP timeout reproduced'
ns edge nft delete table ip pat
nat backup
fetch
grep '198.51.100.1 ' "$tmp/access"
echo 'PASS manual PAT recovery via backup'
ns edge ip link set primary up
path 192.0.2.2
ns edge nft delete table ip pat
nat primary
fetch
echo 'PASS primary restored'
