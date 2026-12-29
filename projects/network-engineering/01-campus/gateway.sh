#!/usr/bin/env bash
# Linux VRRP analogue. Deliberately separate from the Cisco HSRP design.
set -euo pipefail
cd "$(dirname "$0")"
source ../netlab.sh
nodes sw one two pc
ns sw ip link add lan type bridge
ns sw ip link set lan up
for n in one two pc; do
 cable "$n" eth0 sw "to$n"
 ns sw ip link set "to$n" master lan
 ns sw ip link set "to$n" up
done
port pc eth0 10.10.20.100/24
ns pc ip route add default via 10.10.20.1
for n in one two; do
 if [[ "$n" == one ]]; then host=2; priority=120; else host=3; priority=100; fi
 port "$n" eth0 "10.10.20.$host/24"
 ns "$n" ip addr add 10.10.60.10/32 dev lo
 cat >"$tmp/$n.conf" <<CFG
global_defs {
 router_id DIST$host
}
vrrp_instance FINANCE {
 state BACKUP
 interface eth0
 virtual_router_id 20
 priority $priority
 advert_int 1
 virtual_ipaddress {
  10.10.20.1/24 dev eth0
 }
}
CFG
 ip netns exec "mk-$$-$n" keepalived -n -l -P -f "$tmp/$n.conf" -p "$tmp/$n.pid" -r "$tmp/$n.vrrp.pid" >"$tmp/$n.log" 2>&1 &
done
check(){
 for i in {1..18}; do
   if ns "$1" ip -4 addr show dev eth0 | grep -q '10.10.20.1/24' &&
      ! ns "$2" ip -4 addr show dev eth0 | grep -q '10.10.20.1/24'; then
      ns pc ping -W1 -c2 10.10.60.10
      echo "PASS sole VRRP owner $1 and remote loopback reachable"
      return
   fi
   sleep 1
 done
 cat "$tmp/"*.log
 return 1
}
sleep 6
check one two
ns one ip link set eth0 down
sleep 5
check two one
ns one ip link set eth0 up
sleep 7
check one two
