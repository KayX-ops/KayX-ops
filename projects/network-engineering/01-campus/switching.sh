#!/usr/bin/env bash
# Two Linux switches, tagged LACP uplink and an isolated DHCP server.
set -euo pipefail
cd "$(dirname "$0")"
source ../netlab.sh
nodes access dist finance sales dhcp
cable access a1 dist d1
cable access a2 dist d2
cable access finance0 finance eth0
cable access sales0 sales eth0
cable dist server0 dhcp eth0
for n in access dist; do
 ns "$n" ip link add po1 type bond mode 802.3ad miimon 100 lacp_rate fast
 for port in "${n:0:1}1" "${n:0:1}2"; do
   ns "$n" ip link set "$port" master po1
   ns "$n" ip link set "$port" up
 done
 ns "$n" ip link set po1 up
 for v in 10 20; do
   ns "$n" ip link add link po1 name vlan$v type vlan id "$v"
   ns "$n" ip link set vlan$v up
 done
done
for spec in '10 sales0' '20 finance0'; do
 read -r v iface <<<"$spec"
 ns access ip link add br$v type bridge
 ns access ip link set br$v up
 for p in "$iface" vlan$v; do
   ns access ip link set "$p" master br$v
   ns access ip link set "$p" up
 done
 port dist vlan$v 10.10.$v.1/24
done
ns dist sysctl -qw net.ipv4.ip_forward=1
port sales eth0 10.10.10.100/24
ns sales ip route add default via 10.10.10.1
port dist server0 10.10.60.1/24
port dhcp eth0 10.10.60.10/24
ns dhcp ip route add default via 10.10.60.1
ns finance ip link set eth0 up
dns=(dnsmasq --no-daemon --conf-file=/dev/null --port=0 --user=root --group=root --log-dhcp)
ip netns exec "mk-$$-dhcp" "${dns[@]}" --dhcp-leasefile="$tmp/leases" --dhcp-range=10.10.20.100,10.10.20.100,255.255.255.0,1h --no-ping >"$tmp/server.log" 2>&1 &
ip netns exec "mk-$$-dist" "${dns[@]}" --dhcp-relay=10.10.20.1,10.10.60.10,server0 >"$tmp/relay.log" 2>&1 &
sleep 6
ns access cat /proc/net/bonding/po1 | grep -E 'Bonding Mode|Number of ports|Slave Interface'
ns access cat /proc/net/bonding/po1 | grep -q 'Number of ports: 2'
lease(){
 ns finance busybox udhcpc -n -q -t 4 -i eth0 -s /bin/true || { cat "$tmp/"*.log; exit 1; }
 grep '10.10.20.100' "$tmp/leases"
 port finance eth0 10.10.20.100/24
 ns finance ip route add default via 10.10.20.1
 ns finance ping -c2 -W2 10.10.10.100
 ns finance ping -c1 -W2 10.10.60.10
}
lease
echo 'PASS relay and inter-VLAN routing'
ns access ip link set a1 down
sleep 4
ns access cat /proc/net/bonding/po1 | grep 'Number of ports: 1'
ns finance ip addr flush dev eth0
lease
echo 'PASS fresh DHCP exchange after one LACP member failure'
ns access ip link set a1 up
sleep 6
ns access cat /proc/net/bonding/po1 | grep 'Number of ports: 2'
echo 'PASS bundle restored'
